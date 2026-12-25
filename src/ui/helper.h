/* Open-UV5R-Mini: text and icon drawing. */
#ifndef UI_HELPER_H
#define UI_HELPER_H

#include <stdbool.h>
#include <stdint.h>
#include "ui/icons.h"

/* Draw `str` at pixel (x, y), each font pixel `scale` x `scale` screen pixels; returns the next x. */
uint8_t UI_PrintString(const char *str, uint8_t x, uint8_t y, uint16_t fg, uint16_t bg, uint8_t scale);
/* The same, after the menu language table (ui/lang.c) has translated the string. */
uint8_t UI_PrintStringT(const char *str, uint8_t x, uint8_t y, uint16_t fg, uint16_t bg, uint8_t scale);
/* Width of `str` in pixels at `scale`, without drawing it; translated or raw. */
uint16_t UI_TextWidth(const char *str, uint8_t scale);
uint16_t UI_TextWidthT(const char *str, uint8_t scale);
/* true when `str` has a non-ASCII character (drawn with the 11 x 11 CJK font). */
bool     UI_TextHasCjk(const char *str);
/* `str` at scale 1, then spaces to `width` characters, so older, longer text is covered without a clear. */
uint8_t UI_PrintPadded(const char *str, uint8_t x, uint8_t y, uint16_t fg, uint16_t bg, uint8_t width);
/* A 1-bit icon (src/ui/icons.h, made from assets/icons/): lit pixels in fg, the rest in bg. */
void    UI_DrawIcon(const Icon_t *icon, uint8_t x, uint8_t y, uint16_t fg, uint16_t bg);
/* Format a number as `digits` decimal digits (zero padded) or hex into buf; returns buf. */
char   *UI_FormatDec(char *buf, uint32_t value, uint8_t digits);
char   *UI_FormatHex(char *buf, uint32_t value, uint8_t digits);

#endif
