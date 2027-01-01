# winlatorCN

Winlator 的**非官方简体中文修改版**，基于 [brunodev85/winlator](https://github.com/brunodev85/winlator)
与 [brunodev85/winlator-app](https://github.com/brunodev85/winlator-app)（基线：Winlator 11.3，
`winlator-app` 提交 `d8a1a25084afa1530e76cf2739b8aa730624b7f3`）。

> 本项目与原作者 brunodev85（BrunoSX）**没有隶属、合作或背书关系**，不是官方版本。
> 所有修改均以源码形式公开在本仓库，沿用 LGPL-2.1 许可。

## 下载安装

- 最新安装包见 [Releases](https://github.com/ARNFN/winlatorCN/releases/latest)（当前 `v43`）：
  - `winlatorCN_11.3-zh_v43.apk`
  - 包名 `com.winlator`，`arm64-v8a`，minSdk 26（Android 8.0+）
  - SHA-256：`cec97985c01311a166c4b864a1142b7e244c83f8588feb56706eeb8b42bc2131`
- 本 APK 使用 **debug 签名**，与官方 Winlator 签名不同：如果设备上已经安装官方版，需要先卸载再安装本包。
- 安装后首次启动请允许存储权限，等待系统文件解压完成。

## 本仓库的改动（相对上游 11.3）

### 简体中文界面
- 新增 `res/values-zh/strings.xml` 简体中文文案，`LocaleHelper` 支持 `zh_CN`，设置页语言列表新增「简体中文」
- 系统语言为中文时，容器环境使用 `LC_ALL=zh_CN.UTF-8`

### 中文字体与容器环境
- `app/src/main/assets/rootfs_patches.tzst` 内置：
  - 文泉驿微米黑（`wqy-microhei.ttc`）
  - `zh_CN.utf8` 编译版 locale（glibc 2.39）
  - X11 locale 数据（含 `zh_CN.UTF-8`）
  - fontconfig 配置 `69-wqy.conf`
  - 重新编译的中文版 `wfm.exe`
- `CJKUtils` 在每次容器启动前写入/修正：
  - 代码页 `ACP/OEMCP=936`、`MACCP=10008`
  - 文泉驿字体注册、`FontSubstitutes`、`Tahoma/Microsoft Sans Serif` 的 SystemLink 回退
  - `WindowMetrics` 系统字体（默认文泉驿）
  - `Software\Wine\Fonts\Codepages/LogPixels` 预写，避免 Wine 首次启动重写字体重置新建容器的中文回退
- 修复**新建容器首次启动中文显示为方框**的问题
- 「系统字体」下拉新增 **文泉驿**：可选择文泉驿或原有英文字体；选择英文字体时保留其拉丁字体，中文自动通过 SystemLink 回退到文泉驿（`HKCU\Software\WinlatorCN\SystemFont` 记录选择）

### 中文输入
- 新增 `ImeInputView`：接管 Android 输入法（拼音等）的 `InputConnection`，将上屏文本、删除、回车等提交给 Wine
- `Keyboard.sendText()`：将 Unicode 字符按 X11 Unicode keysym 注入；支持中文、日文、英文与符号
- Wine 侧设置 `HKCU\Software\Wine\X11 Driver\UseXIM=N`，避开 Wine 本地 XIC 对 Unicode keysym 的转换错误

### 文件管理器（WFM）与 Wine 界面中文化
- Winlator File Manager（`wfm.exe`，上游 MIT）新增 `strings_zh.h`，菜单/工具栏/对话框/右键菜单中文化，使用 w64devkit 重编
- Wine `explorer.exe` 中文资源中的任务栏/开始菜单「起点」修正为「开始」
- 修改与构建说明见 [`third_party/wfm/`](third_party/wfm/)

### 其它功能与修复
- 设置页新增「**应用启动管理**」「**电池优化**」两个快捷按钮（Honor 机型直达对应系统页面，其它机型回退到应用信息页）
- 容器设置新增 **2560x1440 (1440p)** 分辨率选项
- 修复中文界面下容器「原生」分辨率解析崩溃
- 应用名称改为 **winlatorCN**（当前 versionCode 43 / versionName `11.3-zh`）
- 上游 `app`、`gladio`、`vortek` 子模块已直接并入本仓库，克隆无需 `--recursive`

## 构建

环境：JDK 21、Android SDK（platform `android-35`、build-tools `34.0.0`、NDK `24.0.8215888`、CMake `3.22.1`）。

```bash
# 在 app/local.properties 写入 sdk.dir=<Android SDK 路径>
cd app
./gradlew -Dorg.gradle.java.home=<JDK21 路径> assembleDebug
# 产物: app/build/outputs/apk/debug/app-debug.apk
```

rootfs_patches 注入、WFM 重编与 explorer 修改脚本见 [`tools/README.md`](tools/README.md)。

## 已知限制
- 日文仅有字形显示支持（文泉驿覆盖假名与汉字），**没有**日文界面、`ja_JP` locale 与 CP932 代码页支持
- 「DPI (字号)」滑块对 WFM 菜单/列表等固定 -11px 像素字号影响有限
- 当前安装包为 debug 签名

## 致谢

- **brunodev85（BrunoSX）**：[Winlator](https://github.com/brunodev85/winlator)、
  [winlator-app](https://github.com/brunodev85/winlator-app)、
  [gladio](https://github.com/brunodev85/gladio)、[vortek](https://github.com/brunodev85/vortek)、
  [WFM](https://github.com/brunodev85/wfm)（MIT）
- **[xingyu22333/winlator-zh](https://github.com/xingyu22333/winlator-zh)**（LGPL-2.1）：中文译文底稿、zh_CN locale/X11/字体集成方案、Wine 注册表处理思路
- **[zooluis/winlator-app](https://github.com/zooluis/winlator-app)**、**[mikezhao0217-droid/winlator-cn](https://github.com/mikezhao0217-droid/winlator-cn)**：社区中文译文与字体来源
- **文泉驿微米黑**：Copyright (c) 2007 Google Corp.; Copyright (c) 2008, 2009 WenQuanYi Board of Trustees and Qianqian Fang（Apache-2.0 / GPLv3+字体嵌入例外）
- **Ubuntu / glibc / libX11**：`zh_CN.utf8` locale 与 X11 locale 数据来源
- **Wine**（LGPL-2.1+）、**Box64**（ptitSeb，MIT）、**Mesa/Turnip/Zink/VirGL**、**DXVK/D8VK**、**VKD3D**、**CNC DDraw**、**libcdio** 等随包组件
- AndroidX / Material Components、Apache Commons Compress、zstd-jni、XZ for Java 等依赖

完整署名与第三方许可见 [`NOTICE.md`](NOTICE.md) 与 [`licenses/`](licenses/)。

## 许可

本仓库的修改部分沿用 **GNU Lesser General Public License v2.1（LGPL-2.1）**，见根目录 [`LICENSE`](LICENSE)。
上游代码与随包第三方组件保留各自原始许可；WFM 的修改基于 MIT 许可（见 [`licenses/WFM-MIT.txt`](licenses/WFM-MIT.txt)）。
