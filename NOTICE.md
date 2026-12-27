# Notice

This repository is an **unofficial Chinese menu localization** of
[Open-UV5R-Mini](https://github.com/MegaTheLEGEND/Open-UV5R-Mini).

Open-UV5R-Mini source and documentation are Copyright (c) 2026 MegaTheLEGEND and the
Open-UV5R-Mini contributors and are licensed under the MIT License with the Commons Clause
and credit condition. See [LICENSE.md](LICENSE.md). The credit condition requires a visible
credit and a link to the original repository wherever this software or a work made from it is
shared; that credit is given in [README.md](README.md) and
[docs/zh/README.md](docs/zh/README.md).

The Chinese menu localization changes in this repository were made by **BG8LNG** on 2026-12-26
and are released under the same upstream license.

The 11×11 bitmap glyphs in `src/ui/lang.c` and `src/ui/gbkfont.c` were generated from **Noto Sans SC**:

> Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'
>
> Noto Sans SC is licensed under the SIL Open Font License, Version 1.1. The full text is in
> [LICENSES/OFL-NotoSansSC.txt](LICENSES/OFL-NotoSansSC.txt).

Only a raster subset is included (266 menu glyphs, 3760 GB2312 level-1 cells and one level-2
character); the font file itself is not redistributed. The generators are `tools/zh/gen_lang.py`
and `tools/zh/gen_gbk.py`.

Third-party code (JieLi libraries, MM9PDY patches, etc.) keeps its own license; see
[docs/THIRD-PARTY.md](docs/THIRD-PARTY.md). No Baofeng stock firmware, `.ufw` image, or other
project's app binaries are committed to this repository.
