# tools

开源发布相关的辅助脚本（LGPL-2.1，参见仓库根目录 `LICENSE`）。本目录脚本不包含任何签名私钥。

## 文件说明

### `patch_rootfs_cjk.py`

把中文 locale / X11 locale / fontconfig / 文泉驿字体注入上游 `rootfs_patches.tzst`：

```bash
python tools/patch_rootfs_cjk.py \
  <上游原始 rootfs_patches.tzst> \
  <cjk-assets 目录> \
  app/app/src/main/assets/rootfs_patches.tzst
```

- `<上游原始 rootfs_patches.tzst>`：取官方 `winlator` 仓库该提交中的文件，不含中文字体/locale 的版本；
  若输入已经含这些文件会报 "already present"，需换回原始文件。
- `<cjk-assets 目录>`：需包含以下结构（与 `winlator-zh` 仓库 `assets/cjk/` 一致）：
  - `zh_CN.utf8/**`：Ubuntu 24.04 `locales-all_2.39-0ubuntu8.14_amd64.deb` 提取的编译版 locale
    （glibc，LGPL-2.1-or-later）
  - `x11/**`：Ubuntu `libx11-data_1.8.7-1ubuntu0.1_all.deb` 提取的 X11 locale 数据（MIT/X11）
  - `wqy-microhei.ttc`：文泉驿微米黑（Apache-2.0 或 GPLv3+字体嵌入例外，按 Apache-2.0 分发）
  - `69-wqy.conf`：fontconfig 配置
  - `NOTICE-font.txt`：字体声明
  可直接从社区仓库获取：`git clone --depth 1 https://github.com/xingyu22333/winlator-zh.git`
  后使用其 `assets/cjk/`。
- 脚本会补齐缺失的父目录条目（Winlator 的 `TarCompressorUtils.extract()` 不会为文件自动创建父目录），
  并用 zstd（level 19）重新打包。
- 依赖：Python 3 + `pip install zstandard`。

### `replace_tzst_member.py`

替换 `rootfs_patches.tzst` 中的单个文件成员（用于更新中文版 `wfm.exe`）：

```bash
python tools/replace_tzst_member.py \
  <输入 .tzst> \
  "./home/xuser/.wine/drive_c/windows/wfm.exe" \
  <新的 wfm.exe> \
  <输出 .tzst>
```

WFM 中文版源码与补丁见 [`third_party/wfm/`](../third_party/wfm/README.md)。

## 构建 APK

环境：JDK 17/21（本次使用 Temurin JDK 21；JDK 26 与 AGP 8.4.2/Gradle 8.14.5 不兼容）、
Android SDK（platforms;android-35、build-tools;34.0.0、ndk;24.0.8215888、cmake;3.22.1，可由 AGP 自动下载）。
环境变量不改动的情况下：

1. 在 `app/local.properties` 写 `sdk.dir=<Android SDK 路径>`（该文件已被 `.gitignore` 忽略）；
2. 构建：

```bash
cd app
./gradlew -Dorg.gradle.java.home=<JDK21 路径> assembleDebug
```

产物：`app/app/build/outputs/apk/debug/app-debug.apk`（包名 `com.winlator`，debug 仅 `arm64-v8a`）。
调试签名仅用于本地安装；公开发布请使用你自己的发布密钥，并且不要提交密钥库/密码。

## 修改的源码位置

- App 全部改动：`app/` 子模块当前工作树（`git diff` 可查看；核心为
  `app/src/main/java/com/winlator/core/CJKUtils.java`、`XServerDisplayActivity.java`、
  `WineRegistryEditor.java`、`LocaleHelper.java`、
  `xenvironment/components/GuestProgramLauncherComponent.java`、
  `ContainerDetailFragment.java`、`SettingsFragment.java`、
  `res/values-zh/strings.xml`、`res/values*/strings.xml`、`res/values/arrays.xml`、
  `res/layout/settings_fragment.xml`、`assets/rootfs_patches.tzst`）。
- WFM 中文改动：`third_party/wfm/wfm-zh.patch`。
- 许可与署名：根目录 `LICENSE`、`NOTICE.md`、`licenses/`。

### `inject_files_tzst.py`

向 `rootfs_patches.tzst` 追加/覆盖任意文件（自动补齐父目录条目）：

```bash
python tools/inject_files_tzst.py <input.tzst> <output.tzst> <local> <archive-path> [...]
```

### `patch_wine_explorer_zh.py`

Wine 的 `explorer.exe`（LGPL-2.1）中文资源把任务栏开始按钮译为「起点」，此脚本从
`rootfs.tzst` 提取 i386/x86_64 两份 `explorer.exe`，将 UTF-16LE 字符串「起点」原位替换为「开始」
（等长替换），再通过 `inject_files_tzst.py` 放入 `rootfs_patches.tzst` 覆盖 rootfs 中的副本：

```bash
python tools/patch_wine_explorer_zh.py <rootfs.tzst> <rootfs_patches.tzst> [<output.tzst>]
```
