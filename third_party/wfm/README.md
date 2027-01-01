# WFM 中文化（Winlator File Manager）

上游：https://github.com/brunodev85/wfm （MIT，Copyright (c) 2023 BrunoSX）
许可证文本见仓库根目录 [`licenses/WFM-MIT.txt`](../../licenses/WFM-MIT.txt)。

本目录包含将 WFM 界面中文化的全部修改，用于重新生成 APK 内
`assets/rootfs_patches.tzst` 中的 `home/xuser/.wine/drive_c/windows/wfm.exe`：

- `wfm-zh.patch`：相对上游 `main` 的完整改动，包含：
  - 新增 `include/locale/strings_zh.h`（简体中文文案；`loadStrings_zh()`）
  - `include/resource.h`：包含 `locale/strings_zh.h`，`loadLCStrings()` 增加 `zh` 前缀分支
  - `src/file_node.c`：`wcstok` 改为 C11 三参数写法，适配 w64devkit 2.12 / GCC 16 头文件
- `strings_zh.h`：新增文件的单独副本，便于审阅
- `build_wfm_zh.sh`：克隆上游、应用补丁并用 w64devkit 重新编译的脚本

##  BUILD

需要 [w64devkit](https://github.com/skeeto/w64devkit)（测试版本 2.12.1）以及 Python 3（仅用于替换 tzst，见 `tools/`）。

```bash
W64DEVKIT_BIN=/path/to/w64devkit/bin ./build_wfm_zh.sh ./wfm-src ./wfm_zh.exe
```

脚本等价于上游 `Makefile` 的编译参数：

```text
gcc -O2 -std=c99 -DUNICODE -D_UNICODE -DCOBJMACROS -DWINVER=0x0600 -Wall -Iinclude -Iinclude/libcdio -c src/*.c
windres -Iinclude -Ires -i res/resource.rc -o obj/resource.o
gcc -o wfm.exe obj/*.o -s -lcomctl32 -lgdi32 -lole32 -luuid ./libcdio.dll -Wl,--subsystem,windows
```

生成 `wfm_zh.exe` 后，用 `tools/replace_tzst_member.py` 替换 `assets/rootfs_patches.tzst` 里的成员：

```bash
python tools/replace_tzst_member.py \
  app/app/src/main/assets/rootfs_patches.tzst \
  "./home/xuser/.wine/drive_c/windows/wfm.exe" \
  ./wfm_zh.exe \
  ./rootfs_patches.wfm.tzst
```

行为：WFM 用 `GetSystemDefaultLocaleName()` 选择语言，在容器环境 `LC_ALL=zh_CN.UTF-8`
（中文系统语言时由 App 设置）下加载 `strings_zh.h`；英文等其它语言仍回退上游英文串。
