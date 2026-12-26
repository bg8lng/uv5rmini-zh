# UV-5R Mini 中文菜单汉化（Open-UV5R-Mini v1.0.26）

这是 [Open-UV5R-Mini](https://github.com/MegaTheLEGEND/Open-UV5R-Mini) v1.0.26 的**非官方中文菜单版**，
在源码层把菜单、设置项、选项值、确认/错误提示、ABOUT 页面、隐藏 SYSTEM 项以及当前已安装 app 的名称
汉化，并在项目自带的 **AC695N 模拟器**中验证。代码已在一台 **NRF、Hardware V1.0** 电台上实际刷入并运行。

上游项目仍保留完整源码、历史和许可证；本仓库只在 v1.0.26 上增加汉化改动和相应文档。
**本仓库不是官方项目，也不包含任何 Baofeng 原厂固件、`.ufw` 或第三方 app 二进制。**

![中文菜单总览](screenshots/contact-sheet.png)

## 已汉化

- 一级菜单：`菜单 / 信道 / 扫描 / 发射 / 应用 / 蓝牙 / 系统 / 关于`
- CHANNEL / SCAN / TRANSMIT / SYSTEM 的所有页面、设置项名称和选项值：
  `关/开`、`高/低`、`宽/窄`、`双守听`、`时间/载波/搜索`、`5 秒`、`电池显示`、`话筒增益` 等
- APPS 列表：内置 `FM 广播`、`气象`、`接收记录`，以及作者电台上安装的 13 个 app 名称：
  `增强频谱`、`信号表`、`信道`、`频率复制`、`分区`、`频率表`、`业余参考`、`计时器`、
  `蓝牙串口`、`蓝牙写频`、`蓝牙信息`、`主题`、`简易主屏`
- BLUETOOTH 列表：`蓝牙`、`蓝牙串口`、`蓝牙写频`、`蓝牙信息`
- 确认/结果提示：`重置?`、`删除?`、`MENU 确认  EXIT 取消`、`设为主屏?`、`请在电台按 MENU`、
  应用加载/存储错误等
- ABOUT：`关于 / 版本 / 构建 / 机型 / 救援 / 系统信息 / 任意键返回`，机型字符串
  （`NRF V0.27 硬件 V1.0` 等）

### 不在范围

- 主屏操作标签和状态栏（`VFO`、`DW`、`FM W H`、`SQ3`、`SAVED` 等）
- 帮助页正文（长按 LAMP）、外部 app 内部界面、系统更新界面
- 信道名/分区名中的 GBK 中文（本机 5 个信道名已改为 ASCII）
- 未安装的其他外部 app 名称
- 没有中英切换，构建出来就是中文版

## 实现

| 文件 | 改动 |
|---|---|
| `src/ui/lang.c` / `lang.h` | 244 条英文→中文翻译，266 个 11×11 点阵字形；英文原字符串二分查找，字形按 Unicode code point 查找 |
| `src/ui/helper.c` / `.h` | `UI_PrintString` 支持 UTF-8 和 CJK 字形；新增 `UI_PrintStringT`、`UI_TextWidth`、`UI_TextWidthT`、`UI_TextHasCjk` |
| `src/ui/screen_menu.c` | 行名、右侧文字、value、note 都过翻译表；按实际像素宽度居中；含中文的 value 保持 1× 并按像素宽度定位 |
| `src/ui/status.c` | 标题栏标题和右侧文字过翻译表，按像素宽度给右侧文字留空间 |
| `src/app/app.c` | 栏目计数 `项`、动态值（`已用`、`新`、`确定?`、`满电 8.2V`）、ABOUT 和 `SET AS HOME?` 用翻译绘制 |
| `sources.mk` | 把 `src/ui/lang.c` 加入系统镜像 |

字形由 `tools/zh/gen_lang.py` 从 `NotoSansSC-VF.ttf` 在 11 px 下栅格化、裁剪并居中到 11×11。
每个中文绘制宽度 12 px（右侧留 1 px），垂直方向比 6×8 ASCII 单元格向上 2 px，正好适配现有的
11 px 行高、11 px 标题栏和 12 px 行距，不需要重新排版菜单。系统镜像增加约 12 KB，仍在
`0x01E06000–0x01E52000` 的 304 KB 范围内。

## 构建

仓库本身不包含原厂文件、工具链和 JieLi SDK 库；请按上游
[BUILDING.md](../BUILDING.md) 准备：

1. 从上游 README 的链接下载自己的 NRF stock 文件到 `firmware/`，执行 `python3 tools/setup.py`；
2. 把 `pi32v2-isa` 放在仓库同级目录，准备 `pi32v2-llvm-23.1.8-5-linux-x64` 工具链；
3. 按上游 `tools/sdk/fm_libs.sh` 把 JieLi `cpu.a`/`media.a`/`btctrler.a` 放入 `build/sdk/`；
4. 构建（本机使用 `ENABLE_SWAP_PTT=1`；你的硬件若不同，请用上游默认值或相应配置）：

```bash
make ufw TOOLCHAIN=/path/to/pi32v2-llvm/bin ENABLE_SWAP_PTT=1 -j4
```

产物是 `build/open-uv5r-mini.ufw` 和 `build/fw/firmware.bin`。`.ufw` 会用到**你自己的**原厂 stock 文件，
所以没有随仓库发布。

想把这套改动应用到自己的 v1.0.26 树，可以使用
[docs/zh/zh-menu.patch](zh-menu.patch)（在干净 v1.0.26 上 `git apply`）。

### 重新生成字库

只有修改翻译表或添加新字符串时才需要：

```bash
# 字体文件不随仓库分发；可从 Noto Sans SC 官方仓库取得
python3 tools/zh/gen_lang.py /path/to/NotoSansSC-VF.ttf
```

脚本默认读取 `$NOTO_SANS_SC` 或 `third_party/NotoSansSC-VF.ttf`。

## 已验证

- **模拟器**：`emu/boot_chain.py --serve --lcd`，CPU 由 `pi32v2-isa` 模拟；使用 `ui_sim.Emu` 驱动，
  构造了含 13 个已装 app 的 2 MB 外部 Flash 镜像，逐页验证了 20 个屏幕：
  一级菜单、信道（两屏）、扫描、发射、应用（三屏）、蓝牙、系统（三屏）、关于、隐藏 SYSTEM、主屏。
- **实机**：2026-12-26 在作者的一台 NRF Hardware V1.0 电台上通过 Open-UV5R-Mini 更新模式
  （关机后按住 PTT-A + = 开机）刷入，刷写约 7 分 09 秒，100% 完成；重启后 `!ping` 返回
  `v1.0.26-zh-cbcbdbf`。
- 刷入后 13 个外部 app 仍保留（shelf `free=D5`，213/255），CHIRP 回读确认频道区
  `0x0000–0x7FFF` 未变；只有当前 VFO、A/B 侧选择和工作模式的 9 个字节变化。
- 这些结果只证明这一台机器和这次构建；别的电台、别的硬件批次和环境仍需自行验证。

截图都在 [screenshots/](screenshots/)；下面是一级菜单和应用列表：

![一级菜单](screenshots/01_top.png)
![应用列表](screenshots/09_apps_page1.png)

## 许可证与署名

本仓库是 Open-UV5R-Mini 的衍生作品，沿用上游的
**MIT + Commons Clause + Credit condition**（见 [LICENSE.md](../../LICENSE.md)）：

- 必须保留 `LICENSE.md`，并在 README、下载页或文档中显著注明 **Open UV-5R Mini** 并链接到
  <https://github.com/MegaTheLEGEND/Open-UV5R-Mini>；
- 不能销售本软件或主要基于它的产品/服务；
- 本仓库中的汉化修改由 **BG8LNG** 于 2026-12-26 完成，按同一许可证发布。

中文字形来自 **Noto Sans SC**：
Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'；
SIL Open Font License 1.1，全文见 [LICENSES/OFL-NotoSansSC.txt](../../LICENSES/OFL-NotoSansSC.txt)。
本仓库只包含 266 个 11×11 光栅字形，不包含字体文件本身。

第三方 JieLi 库保持其 Apache-2.0 许可证；详见 [docs/THIRD-PARTY.md](../THIRD-PARTY.md)。
本仓库不提交 Baofeng 原厂固件或其衍生文件。

## English summary

Unofficial Chinese menu localization for Open-UV5R-Mini v1.0.26 (NRF). The menu, settings,
option values, About page, hidden System items and the names of the built-in/installed apps are
translated at source level using a 244-entry table and a 266-glyph 11×11 bitmap subset generated
from Noto Sans SC. Verified in the project's emulator and on one NRF V1.0 radio. The main-screen
labels, help text, app interiors and update screens remain English. No Baofeng stock firmware,
`.ufw`, or third-party app binaries are included. Licensed under the upstream MIT + Commons Clause
+ credit condition; Noto Sans SC glyphs are under SIL OFL 1.1.
