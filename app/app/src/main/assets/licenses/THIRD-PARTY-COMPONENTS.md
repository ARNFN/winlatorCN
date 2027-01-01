# 第三方组件与许可清单

本清单覆盖本仓库中直接包含或被 APK 打包（`assets/`、`jniLibs/`、`rootfs*.tzst`、
`graphics_driver/*`、`dxwrapper/*`、`wincomponents/*` 等）的第三方内容；具体版权以各上游项目的
LICENSE/COPYING 原文为准。

## 随 APK 打包的上游运行时/资产

| 组件 | 来源 | 许可 |
|---|---|---|
| Wine（定制版 10.10，Winlator 内置） | https://www.winehq.org/（Winlator 定制版本） | LGPL-2.1-or-later |
| Box64 | https://github.com/ptitSeb/box64 | MIT |
| Mesa（Turnip / Zink / VirGL / freedreno 等） | https://mesa3d.org/ | MIT |
| DXVK | https://github.com/doitsujin/dxvk | zlib |
| D8VK | https://github.com/AlpyneDreams/d8vk | zlib |
| VKD3D | https://gitlab.winehq.org/wine/vkd3d | LGPL-2.1-or-later |
| CNC DDraw | https://github.com/FunkyFr3sh/cnc-ddraw | zlib/MIT（详见上游 LICENSE） |
| libcdio（`libcdio.dll`，WFM 依赖） | https://www.gnu.org/software/libcdio/ | GPL-2.0-or-later（详见 libcdio COPYING） |
| glibc / bionic 兼容运行库与 locale 数据 | https://www.gnu.org/software/libc/ | LGPL-2.1-or-later |
| X11 locale 数据（`usr/share/X11/locale/**`） | Ubuntu `libx11-data 1.8.7-1ubuntu0.1` | MIT/X11 |
| AndroidX AppCompat / Preference / Lifecycle、Material Components | Google / Android | Apache-2.0 |
| Apache Commons Compress | https://commons.apache.org/proper/commons-compress/ | Apache-2.0 |
| zstd-jni | https://github.com/luben/zstd-jni | BSD-2-Clause（详见上游 LICENSE） |
| XZ for Java (`org.tukaani:xz`) | https://tukaani.org/xz/java.html | Public Domain |

> 说明：`assets/rootfs.tzst`、`assets/graphics_driver/*.tzst`、`assets/dxwrapper/*.tzst`、
> `assets/wincomponents/*` 等为上游 Winlator 发布内容或其修改版，内含的二进制组件保留各自上游许可；
> 版权与许可原文请参见各项目发布页或源码包。

## 本仓库修改/重编的第三方组件

| 组件 | 修改 | 许可与声明 |
|---|---|---|
| Winlator File Manager (WFM) `wfm.exe` | 新增中文 `strings_zh.h`、`resource.h` 中 `zh` 分支、`file_node.c` 的 `wcstok` 适配；w64devkit 重编 | MIT，Copyright (c) 2023 BrunoSX，见 `licenses/WFM-MIT.txt`；修改源码见 `third_party/wfm/` |
| 文泉驿微米黑 `wqy-microhei.ttc` | 未修改原字体，随 rootfs_patches 打包 | Apache-2.0 或 GPLv3+字体嵌入例外（按 Apache-2.0 分发）；见 `licenses/Apache-2.0.txt`、`licenses/wqy-microhei-NOTICE.txt` |
| zh_CN.utf8 locale 数据 | 从 Ubuntu 24.04 `locales-all` 提取 | LGPL-2.1-or-later（glibc） |
| X11 locale 数据 | 从 Ubuntu `libx11-data` 提取 | MIT/X11 |
| fontconfig 配置 `69-wqy.conf` | 本项目/社区编写 | LGPL-2.1 |

## 参考的社区项目

- `xingyu22333/winlator-zh`（LGPL-2.1）：中文译文校对、locale/X11/字体集成方案、`ZhFix.java`
  注册表处理思路（本仓库 `CJKUtils.java` 参考实现）。
- `mikezhao0217-droid/winlator-cn`、`zooluis/winlator-app`：中文译文与字体来源。
- 详见根目录 `NOTICE.md` 第 3 节。
