# NOTICE

本仓库（WinlatorCN）是基于 [brunodev85/winlator](https://github.com/brunodev85/winlator) 及其 `app` 子模块
[brunodev85/winlator-app](https://github.com/brunodev85/winlator-app) 的修改版，上游基线为官方
Winlator 11.3（`winlator-app` 提交 `d8a1a25084afa1530e76cf2739b8aa730624b7f3`，versionCode 34）。
本仓库的修改部分沿用上游许可证 **GNU Lesser General Public License v2.1（LGPL-2.1）** 发布，
许可证全文见仓库根目录 [`LICENSE`](LICENSE)。

本文件与 `licenses/` 目录用于说明来源、署名与第三方许可；完整第三方清单见
[`licenses/THIRD-PARTY-COMPONENTS.md`](licenses/THIRD-PARTY-COMPONENTS.md)。本仓库不提供任何担保。

## 1. 上游项目与许可

| 项目 | 位置 | 许可 |
|---|---|---|
| Winlator（主仓库） | https://github.com/brunodev85/winlator | LGPL-2.1 |
| Winlator App（`app` 子模块） | https://github.com/brunodev85/winlator-app | LGPL-2.1 |
| Gladio（`gladio` 子模块） | https://github.com/brunodev85/gladio | LGPL-2.1 |
| Vortek（`vortek` 子模块） | https://github.com/brunodev85/vortek | LGPL-2.1 |
| Winlator File Manager（WFM） | https://github.com/brunodev85/wfm | MIT（Copyright (c) 2023 BrunoSX） |

本仓库包含/依赖的上游代码与预编译资产（`assets/rootfs.tzst`、`assets/container_pattern.tzst`、
`assets/rootfs_patches.tzst`、`assets/graphics_driver/*`、`assets/dxwrapper/*`、`assets/wincomponents/*`、
`jniLibs/*` 等）仍受其各自上游许可证约束，原始版权与许可声明属于各自作者。

## 2. 本仓库的修改（LGPL-2.1）

主要修改（对应源码在本仓库 `app` 子模块、`third_party/wfm/`、`tools/`）：

- 简体中文界面：新增 `res/values-zh/strings.xml`、语言列表与 `LocaleHelper` 的 `zh_CN` 支持、
  容器环境 `LC_ALL=zh_CN.UTF-8`（`LocaleHelper`、`GuestProgramLauncherComponent`）。
- 中文字体与容器环境：`app/src/main/java/com/winlator/core/CJKUtils.java`（容器内复制文泉驿字体、
  写 Wine 代码页 936、字体替换、SystemLink 与 `WindowMetrics` 系统字体）、
  `WineRegistryEditor.setMultiStringValue`、`XServerDisplayActivity` 启动时应用补丁。
- `app/src/main/assets/rootfs_patches.tzst`：新增 zh_CN locale、X11 zh_CN.UTF-8 locale 数据、
  `69-wqy.conf`、文泉驿微米黑字体与重编译的中文版 `wfm.exe`。
- WFM 中文化：`third_party/wfm/` 中的 `strings_zh.h` 与 `resource.h`/`file_node.c` 小改动，
  使用 w64devkit 重新编译 `wfm.exe`（补丁 `third_party/wfm/wfm-zh.patch`）。
- 其它：设置页新增「应用启动管理 / 电池优化」跳转按钮、新增 2560x1440 分辨率、
  修复中文界面下原生分辨率解析崩溃；覆盖 rootfs 中的 Wine `explorer.exe`（LGPL-2.1），
  将其中文资源字符串「起点」改为「开始」（见 `tools/patch_wine_explorer_zh.py`）；
  中文输入（`ImeInputView` + `Keyboard.sendText` 的 Unicode keysym 注入；Wine 侧设
  `HKCU\Software\Wine\X11 Driver\UseXIM=N` 走 XLookupString 路径）；
  系统字体设置（新增「文泉驿」选项；用户选择经 `HKCU\Software\WinlatorCN\SystemFont` 记录，
  `CJKUtils` 尊重选择并为所选字体注册 SystemLink 到文泉驿回退）；
  `versionCode` 43 / `versionName` `11.3-zh`。

上述修改的完整对应源码即本仓库及 `app` 子模块当前代码；构建步骤见 [`tools/README.md`](tools/README.md)。

## 3. 中文资源、字体与社区致谢

- 中文译文底稿来自社区公开中文资源（[zooluis/winlator-app](https://github.com/zooluis/winlator-app)、
  [mikezhao0217-droid/winlator-cn](https://github.com/mikezhao0217-droid/winlator-cn)），并参考
  [xingyu22333/winlator-zh](https://github.com/xingyu22333/winlator-zh) 的校对版本与构建方案。
- `xingyu22333/winlator-zh` 以 LGPL-2.1 发布：本仓库的中文 locale/X11 数据集成方式、字体集成方式、
  以及 `CJKUtils.java` 所依据的 `ZhFix.java` 注册表处理方案均源自/参考该项目，在此致谢并沿用 LGPL-2.1。
  其原始说明见 https://github.com/xingyu22333/winlator-zh/blob/main/NOTICE.md 。
- `zh_CN.utf8` 编译版 locale 数据：取自 Ubuntu 24.04 `locales-all_2.39-0ubuntu8.14_amd64.deb`，
  glibc 许可为 **LGPL-2.1-or-later**。
- X11 locale 数据（`usr/share/X11/locale/**`）：取自 Ubuntu `libx11-data_1.8.7-1ubuntu0.1_all.deb`，
  libX11 采用 **MIT/X11 类许可**。
- 字体 `wqy-microhei.ttc`：**文泉驿微米黑（WenQuanYi Micro Hei）**
  Copyright (c) 2007 Google Corp.; Copyright (c) 2008, 2009 WenQuanYi Board of Trustees and Qianqian Fang；
  双许可 **Apache-2.0 或 GPLv3（含字体嵌入例外）**，本项目按 Apache-2.0 使用：
  见 [`licenses/Apache-2.0.txt`](licenses/Apache-2.0.txt) 与
  [`licenses/wqy-microhei-NOTICE.txt`](licenses/wqy-microhei-NOTICE.txt)。
  字体文件取自社区 `mikezhao0217-droid/winlator-cn`（SHA-256
  `2420e8078af796b19a3f6ef13de527a1a91c1e7171eea115926c614ced1009b3`）。
- 本仓库与 APK 不包含微软雅黑、宋体等 Windows 专有字体。

## 4. 第三方组件与依赖

详见 [`licenses/THIRD-PARTY-COMPONENTS.md`](licenses/THIRD-PARTY-COMPONENTS.md)，包括 Wine、Box64、
Mesa/Turnip/Zink/VirGL、DXVK、VKD3D、CNC-DDraw、glibc、libcdio、AndroidX/Material、
commons-compress、zstd-jni、xz 等。APK 内同时随包附带 `assets/licenses/` 下的声明文本。

## 5. 二进制分发说明

在分发 APK/EXE 等二进制时，请同时提供：

1. 本仓库的完整源码（含 `app` 子模块与你的 fork 提交点）；
2. 根目录 `LICENSE`、`NOTICE.md` 与 `licenses/` 下的全部声明；
3. WFM 中文版源码改动（`third_party/wfm/wfm-zh.patch` / 完整源码）及 WFM 的 MIT 声明；
4. 文泉驿字体与 locale/X11 数据的来源/许可声明；
5. 随包第三方运行时组件（Wine、Box64、Mesa、DXVK、VKD3D、glibc 等）的原始许可与版权提示。
