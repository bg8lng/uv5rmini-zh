#!/usr/bin/env python3
"""Generate the Chinese menu layer for Open-UV5R-Mini v1.0.26.

The menu code passes English strings to the language table; this script makes:
  * src/ui/lang.c : the English -> Chinese table and a small 11x11 CJK bitmap font
                    containing exactly the Chinese characters the table uses.
  * src/ui/lang.h : the two functions the firmware calls.

Usage (from the repository root):
  python3 tools/zh/gen_lang.py [path/to/NotoSansSC-VF.ttf]

The font file is not redistributed.  If no path is given, the script reads
$NOTO_SANS_SC, then third_party/NotoSansSC-VF.ttf.  The generated bitmaps are a
derivative of Noto Sans SC under the SIL Open Font License 1.1; see
LICENSES/OFL-NotoSansSC.txt.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FONT = sys.argv[1] if len(sys.argv) > 1 else os.environ.get(
    "NOTO_SANS_SC", os.path.join(ROOT, "third_party", "NotoSansSC-VF.ttf"))
OUT_C = os.path.join(ROOT, "src", "ui", "lang.c")
OUT_H = os.path.join(ROOT, "src", "ui", "lang.h")

# The English strings are exactly what the v1.0.26 menu passes to the UI.  Keeping
# the keys in English means the rest of the firmware (and the app ABI) is untouched.
T = {
    # ---- titles / sections -------------------------------------------------
    "MENU": "菜单",
    "CHANNEL": "信道",
    "SCAN": "扫描",
    "TRANSMIT": "发射",
    "APPS": "应用",
    "BLUETOOTH": "蓝牙",
    "SYSTEM": "系统",
    "BUTTON MAP": "按键映射",
    "ABOUT": "关于",
    "KEYS": "按键",
    # ---- menu item names ---------------------------------------------------
    "WATCH MODE": "守听模式",
    "MEMORY": "存储",
    "SCAN MODE": "扫描模式",
    "SQUELCH": "静噪",
    "VOLUME": "音量",
    "STEP": "步进",
    "BANDWIDTH": "带宽",
    "MODULATION": "调制",
    "RX TONE": "接收亚音",
    "TX TONE": "发射亚音",
    "SHIFT": "频差方向",
    "OFFSET": "频差",
    "TX POWER": "发射功率",
    "TONE SCAN": "亚音扫描",
    "TSCAN SAVE": "保存扫描",
    "SAVE CH": "保存信道",
    "DEL CH": "删除信道",
    "SCAN ADD": "加入扫描",
    "CH NAME": "信道名称",
    "FREQUENCY": "频率",
    "HOME APP": "主屏应用",
    "RADIO NAME": "电台名称",
    "ZONE": "分区",
    "SLEEP NOW": "立即休眠",
    "TASK MANAGER": "任务管理",
    "REGION": "区域",
    "TX LOCK": "发射锁",
    "PC INSTALL": "电脑安装",
    "BATT RESET": "电池复位",
    "KEY TEST": "按键测试",
    # ---- SET_ITEMS names ---------------------------------------------------
    "BACKLIGHT": "背光",
    "BEEP": "按键音",
    "TX TIMEOUT": "发射超时",
    "BUSY LOCK": "忙锁",
    "ROGER": "结束音",
    "TAIL ELIM": "尾音消除",
    "RPT TAIL": "中继尾音",
    "SIDETONE": "侧音",
    "VOX LEVEL": "VOX 电平",
    "VOX DELAY": "VOX 延时",
    "DTMF HOLD": "DTMF 保持",
    "AUTO LOCK": "自动锁键",
    "MENU EXIT": "菜单超时",
    "SHOW A AS": "A 显示",
    "SHOW B AS": "B 显示",
    "BATTERY": "电池显示",
    "SLEEP": "休眠",
    "BAT SAVE": "省电",
    "= PRESS": "= 短按",
    "= DOUBLE": "= 双击",
    "= HOLD": "= 长按",
    "LOCK PTT": "锁定 PTT",
    "LAMP PRESS": "灯光短按",
    "A/B HOLD": "A/B 长按",
    "V/M HOLD": "V/M 长按",
    "MENU HOLD": "MENU 长按",
    "AM FIX": "AM 修正",
    "CHG SLEEP": "充电休眠",
    "MIC GAIN": "话筒增益",
    "MIC METER": "话筒电平",
    "AWAKE LED": "唤醒灯",
    "SKIP TIME": "跳过时长",
    "BRIGHTNESS": "亮度",
    # ---- choices / values --------------------------------------------------
    "OFF": "关",
    "ON": "开",
    "SINGLE VFO": "单 VFO",
    "SINGLE WATCH": "单守听",
    "DUAL WATCH": "双守听",
    "SESSION": "本次",
    "1 MIN": "1 分",
    "5 MIN": "5 分",
    "10 MIN": "10 分",
    "15 MIN": "15 分",
    "30 MIN": "30 分",
    "1 HOUR": "1 小时",
    "2 HOURS": "2 小时",
    "ALWAYS": "常亮",
    "5S": "5 秒",
    "10S": "10 秒",
    "15S": "15 秒",
    "20S": "20 秒",
    "25S": "25 秒",
    "30S": "30 秒",
    "35S": "35 秒",
    "40S": "40 秒",
    "45S": "45 秒",
    "50S": "50 秒",
    "60S": "60 秒",
    "BOT": "起",
    "EOT": "止",
    "BOTH": "全部",
    "NAME": "名称",
    "FREQ": "频率",
    "NUMBER": "编号",
    "CHANNELS": "信道",
    "WIDE": "宽",
    "NARROW": "窄",
    "BROADCAST": "广播",
    "HIGH": "高",
    "LOW": "低",
    "AUTO": "自动",
    "RX+TX": "收发",
    "RX": "收",
    "TX": "发",
    "TIME": "时间",
    "CARRIER": "载波",
    "SEARCH": "搜索",
    "ICON": "图标",
    "PERCENT": "百分比",
    "VOLTS": "电压",
    "NONE": "无",
    "MONITOR": "监听",
    "POWER": "功率",
    "LAMP": "灯光",
    "KEY LOCK": "锁键",
    "SQUELCH +": "静噪 +",
    "SQUELCH -": "静噪 -",
    "REVERSE": "反转",
    "CH TO VFO": "信道转 VFO",
    "TEMP SKIP": "临时跳过",
    "VFO/MR": "VFO/信道",
    "W/N": "宽/窄",
    # ---- dynamic menu values ----------------------------------------------
    "START": "开始",
    "OPEN": "打开",
    "PICK": "选择",
    "NO FLASH": "无闪存",
    "NO SAVE": "无保存",
    "USED": "已用",
    "NEW": "新",
    "SURE?": "确定?",
    "ALL": "全部",
    "VFO: NONE": "VFO: 无",
    "NO NAME": "无名称",
    "NO ZONES": "无分区",
    "PRESS MENU": "按 MENU",
    "APPS+SYS": "应用+系统",
    "ASK": "询问",
    "RX ONLY": "仅接收",
    "NO SUCH APP": "无此应用",
    "NORMAL": "普通",
    "LOCKED": "锁定",
    "HAM": "业余",
    "ITU": "国际",
    "US": "美",
    "EU/UK": "欧/英",
    "AU": "澳",
    "UNLOCKED": "解锁",
    "HAM+GMRS": "业余+GMRS",
    "HAM+PMR446": "业余+PMR446",
    "HAM+UHF CB": "业余+UHF CB",
    # ---- confirmations / results / errors shown in menus -------------------
    "RESET?": "重置?",
    "DELETE?": "删除?",
    "MENU YES   EXIT NO": "MENU 确认  EXIT 取消",
    "PRESS IT ON THE RADIO": "请在电台按 MENU",
    "DELETED": "已删除",
    "RESET": "已重置",
    "NOT KEPT": "未保存",
    "12 letters at most": "最多 12 个字符",
    "6 letters and digits at most": "最多 6 位字母数字",
    "no channel there": "信道不存在",
    "the flash did not take it": "Flash 写入失败",
    "PART OF THE SYSTEM": "系统自带",
    "UPDATE UNDER WAY": "更新中",
    "BATTERY LOW": "电量低",
    "MEMORY ERROR": "存储错误",
    "MODE APP NOT THERE": "模式应用不存在",
    "MODE DID NOT START": "模式未启动",
    "UPDATE WAITING": "等待更新",
    "APP IS DAMAGED": "应用损坏",
    "APP TOO OLD": "应用过旧",
    "UPDATE THE SYSTEM": "请更新系统",
    "FLASH MAP": "闪存映射",
    "FLASH WRITE": "闪存写入",
    "memory in use": "内存占用",
    "memory erase": "擦除失败",
    "memory write": "写入失败",
    "no app there": "应用不存在",
    "no memory": "空间不足",
    "too many apps": "应用过多",
    "no room": "空间不足",
    "not in order": "顺序错误",
    "crc": "校验错误",
    "not for this system": "系统不兼容",
    "NO ROOM TO RUN": "运行空间不足",
    "APP NOT INSTALLED": "应用未安装",
    "name": "名称",
    "NOT IN THIS BUILD": "此版本不支持",
    "SET AS HOME?": "设为主屏?",
    "NOT SET": "未设置",
    # ---- ABOUT screen ------------------------------------------------------
    "VERSION": "版本",
    "BUILD": "构建",
    "RADIO": "机型",
    "RESCUE": "救援",
    "ANY KEY: BACK": "任意键返回",
    "NRF V0.27 HW V1.7": "NRF V0.27 硬件 V1.7",
    "NRF V0.27 HW V1.0": "NRF V0.27 硬件 V1.0",
    "NRF V0.26 HW V1.7": "NRF V0.26 硬件 V1.7",
    "NRF V0.26 HW V1.0": "NRF V0.26 硬件 V1.0",
    "NRFB V0.04 HW V1.7": "NRFB V0.04 硬件 V1.7",
    "NRFB V0.04 HW V1.0": "NRFB V0.04 硬件 V1.0",
    "NRFB V0.05 HW V1.7": "NRFB V0.05 硬件 V1.7",
    "NRFB V0.05 HW V1.0": "NRFB V0.05 硬件 V1.0",
    # ---- built-in app names ------------------------------------------------
    "FM RADIO": "FM 广播",
    "WEATHER": "气象",
    "HEARD": "接收记录",
    "SYSTEM INFO": "系统信息",
    # ---- the apps installed on this radio ---------------------------------
    "ENH SPECTRUM": "增强频谱",
    "SIGNAL METER": "信号表",
    "FREQ COPY": "频率复制",
    "ZONES": "分区",
    "FREQ LIST": "频率表",
    "HAM REF": "业余参考",
    "TIMER": "计时器",
    "BT SERIAL": "蓝牙串口",
    "BT CPS": "蓝牙写频",
    "BT INFO": "蓝牙信息",
    "THEME": "主题",
    "SIMPLE HOME": "简易主屏",
    # ---- a few common apps of the apps repository --------------------------
    "SPECTRUM": "频谱",
    "SNAKE": "贪吃蛇",
    "WATERFALL": "瀑布",
    "MORSE": "摩尔斯",
    "SUB-GHZ": "亚 GHz",
    "TEXT": "文本",
    "SAT": "卫星",
    "PAGER": "寻呼",
    "CALC": "计算器",
    "METRONOME": "节拍器",
    "MINES": "扫雷",
    "LOCKEE": "锁定模式",
    "NEAR RPTRS": "附近中继",
    "BT BEACON": "蓝牙信标",
    "BLE SCAN": "蓝牙扫描",
    "FIND HUB": "查找跟踪器",
}

# Chinese strings added directly in C code (must be in the bitmap font too).
EXTRA = " 项已用新确定满电"

def glyph_11x11(font, ch):
    # Render a whole string of one character on a roomy canvas, crop to the ink,
    # then centre it in an 11x11 cell.  Noto Sans SC at 11 px is the size that
    # stays readable in the 12-pixel menu row.
    canvas = Image.new("1", (32, 32), 0)
    d = ImageDraw.Draw(canvas)
    d.text((4, 4), ch, font=font, fill=1)
    bb = canvas.getbbox()
    cell = Image.new("1", (11, 11), 0)
    if bb:
        crop = canvas.crop(bb)
        x = max(0, (11 - crop.width) // 2)
        y = max(0, (11 - crop.height) // 2)
        cell.paste(crop, (x, y))
    cols = []
    for c in range(11):
        lo = hi = 0
        for r in range(11):
            if cell.getpixel((c, r)):
                if r < 8:
                    lo |= 1 << r
                else:
                    hi |= 1 << (r - 8)
        cols.append((lo, hi))
    return bytes(v for pair in cols for v in pair)

def main():
    # Validate the table.
    for en, zh in T.items():
        if not en or not zh:
            raise SystemExit("empty entry")
        if en.encode("utf-8") != en.encode("ascii", "ignore"):
            raise SystemExit("non-ASCII key: %r" % en)
        if "\\" in en or '"' in en:
            raise SystemExit("bad key: %r" % en)
    chars = sorted({c for s in list(T.values()) + [EXTRA] for c in s if ord(c) >= 0x80})
    print("Chinese characters:", len(chars))
    font = ImageFont.truetype(FONT, 11)
    glyphs = {c: glyph_11x11(font, c) for c in chars}
    pairs = sorted(T.items(), key=lambda kv: kv[0].encode())

    with open(OUT_H, "w", encoding="utf-8") as f:
        f.write("""/* Open-UV5R-Mini: Chinese menu layer (generated by tools/zh/gen_lang.py; do not edit).
 * The 11x11 glyph bitmaps are rasterized from Noto Sans SC (SIL OFL 1.1; see LICENSES/OFL-NotoSansSC.txt). */
#ifndef UI_LANG_H
#define UI_LANG_H
#include <stdint.h>
const char *LANG_Tr(const char *en);
#define LANG_CJK_W 11
#define LANG_CJK_H 11
#define LANG_CJK_ADV 12
const uint8_t *LANG_CjkGlyph(uint32_t cp);
#endif
""")
    with open(OUT_C, "w", encoding="utf-8") as f:
        f.write("/* Open-UV5R-Mini: Chinese menu layer (generated by tools/zh/gen_lang.py; do not edit).\n"
                " * The 11x11 glyph bitmaps are rasterized from Noto Sans SC (SIL OFL 1.1; see LICENSES/OFL-NotoSansSC.txt). */\n")
        f.write("#include <stdint.h>\n#include \"ui/lang.h\"\n\n")
        f.write("typedef struct { const char *en, *zh; } LangPair_t;\n")
        f.write("static const LangPair_t s_tr[] = {\n")
        for en, zh in pairs:
            f.write('    {"%s", "%s"},\n' % (en, zh))
        f.write("};\n\n")
        f.write("""static int lang_cmp(const char *a, const char *b)
{
    while (*a && *a == *b) {
        a++;
        b++;
    }
    return (int)(unsigned char)*a - (int)(unsigned char)*b;
}

const char *LANG_Tr(const char *en)
{
    int lo = 0, hi = (int)(sizeof s_tr / sizeof s_tr[0]) - 1;
    while (lo <= hi) {
        int mid = (lo + hi) >> 1;
        int c = lang_cmp(en, s_tr[mid].en);
        if (!c)
            return s_tr[mid].zh;
        if (c < 0)
            hi = mid - 1;
        else
            lo = mid + 1;
    }
    return en;
}

static const uint32_t s_cp[] = {
""")
        for i, c in enumerate(chars):
            f.write("    0x%04X,%s" % (ord(c), "\n" if (i + 1) % 8 == 0 else " "))
        f.write("\n};\n")
        f.write("static const uint8_t s_bits[][22] = {\n")
        for c in chars:
            g = glyphs[c]
            f.write("    {" + ",".join("0x%02X" % b for b in g) + "},\n")
        f.write("};\n\n")
        f.write("""const uint8_t *LANG_CjkGlyph(uint32_t cp)
{
    int lo = 0, hi = (int)(sizeof s_cp / sizeof s_cp[0]) - 1;
    while (lo <= hi) {
        int mid = (lo + hi) >> 1;
        if (s_cp[mid] == cp)
            return s_bits[mid];
        if (cp < s_cp[mid])
            hi = mid - 1;
        else
            lo = mid + 1;
    }
    return 0;
}
""")
    print("wrote", OUT_C, os.path.getsize(OUT_C), "bytes")
    print("wrote", OUT_H, os.path.getsize(OUT_H), "bytes")

if __name__ == "__main__":
    main()
