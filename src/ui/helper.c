/* Open-UV5R-Mini: text drawing. */
#include "ui/helper.h"
#include "driver/gpio.h"
#include "driver/st7735s.h"
#include "board.h"
#include "ui/font.h"
#if !CORE_BUILD
#include "ui/userfont.h"          /* the system font: the core image has the built-in one only */
#include "ui/lang.h"              /* menu translation table and the CJK bitmap font */
#include "ui/gbkfont.h"           /* GB2312 level-1 glyphs for channel names */
#endif
#include "app/monitor.h"

static void draw_char(char c, uint8_t x, uint8_t y, uint16_t fg, uint16_t bg, uint8_t scale)
{
	if (c >= 'a' && c <= 'z')
		c -= 'a' - 'A';
	if (c < FONT_FIRST || c > FONT_LAST)
		c = '?';
#if !CORE_BUILD
	uint8_t  sw, sh;
	const uint8_t *sg = UFONT_SysGlyph(c, &sw, &sh);   /* a slot used as the system font, if any */
#endif
	const uint8_t *glyph = gFont5x7[c - FONT_FIRST];
#if MON_ENABLE
	MON_Char(c, x, y, scale);            /* what the screen says, for the PC (!screen) */
#endif

#if !CORE_BUILD
	/* The system font puts its glyph in the top left of the same 6 x 8 cell: the columns and rows it does not cover
	 * are background, and each of its pixels is scale x scale, as the built-in font's are. */
	if (sg) {
		ST7735S_SetWindow(x, y, 6 * scale, 8 * scale);
		for (uint8_t row = 0; row < 8 * scale; row++) {
			for (uint8_t col = 0; col < 6 * scale; col++) {
				uint8_t gc = col / scale, gr = row / scale;
				int on = gc < sw && gr < sh && (sg[gc] >> gr) & 1;
				ST7735S_PushPixel(on ? fg : bg);
			}
		}
		ST7735S_End();
		return;
	}
#endif

	/* 6 columns (5 + 1 spacing) by 8 rows, row-major as the panel expects */
	ST7735S_SetWindow(x, y, 6 * scale, 8 * scale);
	for (uint8_t row = 0; row < 8 * scale; row++) {
		for (uint8_t col = 0; col < 6 * scale; col++) {
			uint8_t gc = col / scale, gr = row / scale;
			int on = gc < 5 && (glyph[gc] >> gr) & 1;
			ST7735S_PushPixel(on ? fg : bg);
		}
	}
	ST7735S_End();
}

#if !CORE_BUILD
/* UTF-8: one ASCII byte, or two to four bytes of one code point. The menu strings are UTF-8. */
static uint32_t utf8_next(const char **ps)
{
	const uint8_t *s = (const uint8_t *)*ps;
	uint32_t cp;

	if (s[0] < 0x80) {
		*ps += 1;
		return s[0];
	}
	if ((s[0] & 0xE0u) == 0xC0u && (s[1] & 0xC0u) == 0x80u) {
		cp = ((uint32_t)(s[0] & 0x1Fu) << 6) | (s[1] & 0x3Fu);
		*ps += 2;
		return cp;
	}
	if ((s[0] & 0xF0u) == 0xE0u && (s[1] & 0xC0u) == 0x80u && (s[2] & 0xC0u) == 0x80u) {
		cp = ((uint32_t)(s[0] & 0x0Fu) << 12) | ((uint32_t)(s[1] & 0x3Fu) << 6) | (s[2] & 0x3Fu);
		*ps += 3;
		return cp;
	}
	if ((s[0] & 0xF8u) == 0xF0u && (s[1] & 0xC0u) == 0x80u
	    && (s[2] & 0xC0u) == 0x80u && (s[3] & 0xC0u) == 0x80u) {
		cp = ((uint32_t)(s[0] & 0x07u) << 18) | ((uint32_t)(s[1] & 0x3Fu) << 12)
		     | ((uint32_t)(s[2] & 0x3Fu) << 6) | (s[3] & 0x3Fu);
		*ps += 4;
		return cp;
	}
	*ps += 1;
	return 0xFFFDu;
}

/* 11 x 11 CJK glyph, drawn two pixels above the 6 x 8 ASCII cell so that an 11-pixel character fits the menu's
 * 11-pixel row (and the 11-pixel title bar) without moving any existing layout. One blank column follows each
 * glyph: the advance is 12 pixels. */
static void draw_cjk(uint32_t cp, uint8_t x, uint8_t y, uint16_t fg, uint16_t bg, uint8_t scale)
{
	const uint8_t *g = LANG_CjkGlyph(cp);
	int yy = (int)y - 2 * (int)scale;

	if (yy < 0)
		yy = 0;
	if (!g)
		return;
	if ((unsigned)x + (unsigned)LANG_CJK_W * scale > LCD_WIDTH
	    || (unsigned)yy + (unsigned)LANG_CJK_H * scale > LCD_HEIGHT)
		return;
	ST7735S_SetWindow(x, (uint8_t)yy, LANG_CJK_W * scale, LANG_CJK_H * scale);
	for (uint8_t row = 0; row < LANG_CJK_H * scale; row++) {
		for (uint8_t col = 0; col < LANG_CJK_W * scale; col++) {
			uint8_t gc = col / scale, gr = row / scale;
			int on = (g[gc * 2u + (gr >> 3)] >> (gr & 7u)) & 1;
			ST7735S_PushPixel(on ? fg : bg);
		}
	}
	ST7735S_End();
}

static bool text_has_high(const char *s)
{
	for (; *s; s++)
		if ((uint8_t)*s >= 0x80u)
			return true;
	return false;
}

/* True when every non-ASCII code point is one of the menu glyphs. A menu string is UTF-8 and uses that font; a raw
 * GB2312 channel name is either not valid UTF-8 at all or decodes to code points outside it. */
static bool utf8_uses_lang(const char *s)
{
	const char *p = s;
	bool any = false;

	while (*p) {
		uint32_t cp = utf8_next(&p);

		if (cp == 0xFFFDu)
			return false;
		if (cp >= 0x80u) {
			if (!LANG_CjkGlyph(cp))
				return false;
			any = true;
		}
	}
	return any;
}

static bool text_is_gbk(const char *s)
{
	return text_has_high(s) && !utf8_uses_lang(s);
}

/* 11 x 11 glyph from src/ui/gbkfont.c. It is packed row-major in 16 bytes: bit (row * 11 + col). */
static void draw_gbk_glyph(const uint8_t *g, uint8_t x, uint8_t y, uint16_t fg, uint16_t bg, uint8_t scale)
{
	int yy = (int)y - 2 * (int)scale;

	if (yy < 0)
		yy = 0;
	if ((unsigned)x + (unsigned)GBK_FONT_W * scale > LCD_WIDTH
	    || (unsigned)yy + (unsigned)GBK_FONT_H * scale > LCD_HEIGHT)
		return;
	ST7735S_SetWindow(x, (uint8_t)yy, GBK_FONT_W * scale, GBK_FONT_H * scale);
	for (uint8_t row = 0; row < GBK_FONT_H * scale; row++) {
		for (uint8_t col = 0; col < GBK_FONT_W * scale; col++) {
			int n = (int)(row / scale) * 11 + (int)(col / scale);
			int on = (g[n >> 3] >> (n & 7)) & 1;
			ST7735S_PushPixel(on ? fg : bg);
		}
	}
	ST7735S_End();
}

static uint16_t gbk_width(const char *str, uint8_t scale)
{
	unsigned w = 0;

	while (*str) {
		if ((uint8_t)*str < 0x80u) {
			w += 6u * scale;
			str++;
		} else {
			uint16_t code = (uint16_t)((uint8_t)str[0] << 8);
			bool two = str[1] != 0;

			if (two)
				code |= (uint8_t)str[1];
			(void)code;
			w += (two ? 12u : 6u) * scale;
			str += two ? 2 : 1;
		}
	}
	return (uint16_t)(w > 0xFFFFu ? 0xFFFFu : w);
}
#endif

uint8_t UI_PrintString(const char *str, uint8_t x, uint8_t y, uint16_t fg, uint16_t bg, uint8_t scale)
{
	while (*str) {
#if !CORE_BUILD
		if (text_is_gbk(str)) {
			while (*str) {
				if ((uint8_t)*str < 0x80u) {
					if ((unsigned)x + 6u * scale > LCD_WIDTH)
						break;
					draw_char(*str++, x, y, fg, bg, scale);
					x += (uint8_t)(6u * scale);
					continue;
				}
				uint8_t lo = (uint8_t)str[1];
				const uint8_t *g = lo ? GBK_Glyph((uint16_t)((uint8_t)str[0] << 8 | lo)) : 0;

				if (g) {
					if ((unsigned)x + (unsigned)GBK_FONT_W * scale > LCD_WIDTH)
						break;
					draw_gbk_glyph(g, x, y, fg, bg, scale);
					x += (uint8_t)(GBK_FONT_ADV * scale);
					str += 2;
				} else {
					if ((unsigned)x + 6u * scale > LCD_WIDTH)
						break;
					draw_char('?', x, y, fg, bg, scale);
					x += (uint8_t)(12u * scale);
					str += lo ? 2 : 1;
				}
			}
			return x;
		}
		const char *p = str;
		uint32_t cp = utf8_next(&p);

		if (cp >= 0x80u) {
			if (LANG_CjkGlyph(cp)) {
				if ((unsigned)x + (unsigned)LANG_CJK_W * scale > LCD_WIDTH)
					break;
				draw_cjk(cp, x, y, fg, bg, scale);
				x += (uint8_t)(LANG_CJK_ADV * scale);
				str = p;
				continue;
			}
			if ((unsigned)x + 6u * scale > LCD_WIDTH)
				break;
			draw_char('?', x, y, fg, bg, scale);
			x += (uint8_t)(6u * scale);
			str = p;
			continue;
		}
		if ((unsigned)x + 6u * scale > LCD_WIDTH)
			break;
		draw_char((char)cp, x, y, fg, bg, scale);
		x += (uint8_t)(6u * scale);
		str = p;
#else
		if ((unsigned)x + 6u * scale > LCD_WIDTH)
			break;
		draw_char(*str++, x, y, fg, bg, scale);
		x += (uint8_t)(6u * scale);
#endif
	}
	return x;
}

uint8_t UI_PrintStringT(const char *str, uint8_t x, uint8_t y, uint16_t fg, uint16_t bg, uint8_t scale)
{
#if !CORE_BUILD
	return UI_PrintString(LANG_Tr(str), x, y, fg, bg, scale);
#else
	return UI_PrintString(str, x, y, fg, bg, scale);
#endif
}

uint16_t UI_TextWidth(const char *str, uint8_t scale)
{
	unsigned w = 0;

	while (*str) {
#if !CORE_BUILD
		if (text_is_gbk(str))
			return gbk_width(str, scale);
		const char *p = str;
		uint32_t cp = utf8_next(&p);

		if (cp >= 0x80u && LANG_CjkGlyph(cp))
			w += LANG_CJK_ADV * scale;
		else
			w += 6u * scale;
		str = p;
#else
		w += 6u * scale;
		str++;
#endif
	}
	return (uint16_t)(w > 0xFFFFu ? 0xFFFFu : w);
}

uint16_t UI_TextWidthT(const char *str, uint8_t scale)
{
#if !CORE_BUILD
	return UI_TextWidth(LANG_Tr(str), scale);
#else
	return UI_TextWidth(str, scale);
#endif
}

bool UI_TextHasCjk(const char *str)
{
#if !CORE_BUILD
	return text_has_high(str);
#else
	while (*str) {
		str++;
	}
	return false;
#endif
}

void UI_DrawIcon(const Icon_t *icon, uint8_t x, uint8_t y, uint16_t fg, uint16_t bg)
{
	uint8_t stride = (uint8_t)((icon->w + 7u) / 8u);

	if (x + icon->w > LCD_WIDTH || y + icon->h > LCD_HEIGHT)
		return;
	ST7735S_SetWindow(x, y, icon->w, icon->h);
	for (uint8_t row = 0; row < icon->h; row++)
		for (uint8_t col = 0; col < icon->w; col++)
			ST7735S_PushPixel((icon->bits[row * stride + col / 8u] >> (7u - col % 8u)) & 1u ? fg : bg);
	ST7735S_End();
}

uint8_t UI_PrintPadded(const char *str, uint8_t x, uint8_t y, uint16_t fg, uint16_t bg, uint8_t width)
{
	char p[22];
	uint8_t i = 0;

#if !CORE_BUILD
	for (; i < width && i < sizeof p - 1 && str[i];) {
		if ((uint8_t)str[i] >= 0x80u) {
			if (i + 2u > width || !str[i + 1])
				break;
			p[i] = str[i];
			p[i + 1] = str[i + 1];
			i = (uint8_t)(i + 2u);
		} else {
			p[i] = str[i];
			i++;
		}
	}
#else
	for (; i < width && i < sizeof p - 1 && str[i]; i++)
		p[i] = str[i];
#endif
	for (; i < width && i < sizeof p - 1; i++)
		p[i] = ' ';
	p[i] = 0;
	return UI_PrintString(p, x, y, fg, bg, 1);
}

char *UI_FormatDec(char *buf, uint32_t value, uint8_t digits)
{
	buf[digits] = 0;
	while (digits--) {
		buf[digits] = '0' + value % 10;
		value /= 10;
	}
	return buf;
}

char *UI_FormatHex(char *buf, uint32_t value, uint8_t digits)
{
	buf[digits] = 0;
	while (digits--) {
		buf[digits] = "0123456789ABCDEF"[value & 15];
		value >>= 4;
	}
	return buf;
}
