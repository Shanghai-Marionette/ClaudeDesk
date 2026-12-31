<div align="center">

# ClaudeDesk · Claude 娘观察窗

**打开 Claude，她就来。关掉最后一个窗口，她也下班。**

[下载最新版](https://github.com/Shanghai-Marionette/ClaudeDesk/releases/latest)　·　[AI 安装指引](AGENTS.md)　·　[反馈问题](https://github.com/Shanghai-Marionette/ClaudeDesk/issues)

<img src="dialogue.png" width="362" alt="气泡按标点自动换行"><br>
<img src="avatar.png" width="184" alt="带柔和投影的 Claude 娘">

[Windows 桌面跟随](#windows-官方桌面版)　 /　 [macOS 菜单栏](#macos)　 /　 [Electron 内嵌和 Linux X11](#其他运行方式)

</div>

ClaudeDesk 是一款非官方 Claude 桌面挂件。把头像拖到窗口边缘，位置会自动保存。输入框附近的统计栏独立定位，挪动头像不会把统计栏一起拖走。想知道额度还剩多少，点一下头像就能看。想检查最近会话占用了多少上下文，再展开观察窗。

<p align="center"><img src="overview.png" width="650" alt="观察窗样例：5 小时剩余 76%，每周剩余 51%，下方是六种表情"></p>
<p align="center"><sub>观察窗界面示例，使用样例额度。各版本的布局和可用数据有所不同。</sub></p>

本项目的原创代码全部由 **OpenAI Codex** 生成，未使用人类手写代码。角色、音效和第三方组件的来源见[鸣谢与许可](#开源参考与鸣谢)。

## 让 AI 帮你选版本

把下面这段话发给能操作你电脑的 AI。只想下载时，把“安装并验证”改成“只下载”。

> 请阅读 https://github.com/Shanghai-Marionette/ClaudeDesk 的 README.md 和 AGENTS.md，在我的电脑上判断系统、架构和 Claude 客户端，下载合适的正式版，核对 SHA-256，安装并验证。如果我使用 Windows 官方 Claude，请启用随窗口启动和退出。保留已有配置，不读取登录凭据，不上传聊天记录。

## Windows 官方桌面版

**首次开启自动跟随** 需要 Windows x64、.NET Framework 4.x 和已安装的官方 Claude Desktop。到 [Releases](https://github.com/Shanghai-Marionette/ClaudeDesk/releases/latest) 下载 `ClaudeDesk.exe` 和 `SHA256SUMS.txt`。在下载目录打开 PowerShell，先执行第一行并对照清单。确认一致后再执行第二行。

```powershell
Get-FileHash .\ClaudeDesk.exe -Algorithm SHA256
.\ClaudeDesk.exe --enable-follow
```

看到启用成功后，直接从开始菜单、任务栏或桌面打开原来的 **Claude**。无需再点 Claude Desk。第一次启动需要解包，可能稍等几秒。

| 对官方 Claude 的操作 | 挂件如何响应 |
| --- | --- |
| 打开第一个主窗口，或从托盘恢复 | 自动启动，Claude 在前台时显示 |
| 切到其他应用或最小化 | 隐藏，保留运行状态 |
| 关闭其中一个窗口 | 有其他主窗口时继续运行 |
| 关闭最后一个主窗口，包括关闭到托盘 | 等约两秒退出挂件，避免短暂切换窗口导致重启 |

**后台会留下什么？** 当前用户的启动文件夹中会添加 `Claude Desk.lnk`，指向 `%LOCALAPPDATA%\Programs\ClaudeDesk\ClaudeDesk-Follow.exe`。这个无托盘监听器每半秒检查窗口所属进程、窗口类、大小和可见状态，不读取聊天内容。它负责下次唤起挂件，无需管理员权限，也不会改写官方客户端。单独打开的内嵌窗口仍在用时，会等它关闭后再退出。

**升级和停用**　升级前先退出旧的 ClaudeDesk.exe。若此前已开启自动跟随，先用旧版执行以下命令，再运行新版启用命令。停用会撤销监听器登录启动项，保留程序和个人设置。要卸载，可在退出后删除上述安装目录中本项目的两个 exe。旧版手动配置的 hooks 需要另行移除。

```powershell
& "$env:LOCALAPPDATA\Programs\ClaudeDesk\ClaudeDesk.exe" --disable-follow
```

**便携使用**　只双击下载的 exe 会启动官方商店版 Claude 和挂件，不登记启动项。加 `--panel` 直接进入面板，加 `--embedded` 打开独立 Electron 版。手动启动的便携进程不受监听器管理。程序未签名，请自行核对下载来源和校验值。

## macOS

### 下载 Mac 版

支持 macOS 13 及以上。点屏幕左上角的苹果菜单 →「关于本机」，按显示的芯片或处理器选一个安装包。**无需安装 Python 或 Node.js。**

| 关于本机 | 下载 |
| --- | --- |
| 芯片为 Apple M 系列 | [Apple silicon · arm64](https://github.com/Shanghai-Marionette/ClaudeDesk/releases/latest/download/ClaudeDesk-macOS-arm64.dmg) |
| 处理器为 Intel | [Intel · x86_64](https://github.com/Shanghai-Marionette/ClaudeDesk/releases/latest/download/ClaudeDesk-macOS-x86_64.dmg) |

1. 下载同版 [SHA256SUMS-macOS.txt](https://github.com/Shanghai-Marionette/ClaudeDesk/releases/latest/download/SHA256SUMS-macOS.txt)。在下载目录运行 `shasum -a 256 ClaudeDesk-macOS-arm64.dmg`，Intel 版把文件名里的 `arm64` 改为 `x86_64`。核对相应行的校验值。
2. 打开 DMG，把 **ClaudeDesk.app** 拖到 **Applications（应用程序）**，再弹出磁盘映像。从「应用程序」打开 ClaudeDesk，菜单栏会出现头像。已有旧版时，请先退出，升级前保留原文件和设置。
3. 应用使用本地临时签名，尚未使用 Apple Developer ID 签名或通过 Apple 公证。首次打开时，macOS 可能阻止运行。请参考 [Apple 的安全说明](https://support.apple.com/zh-cn/102445)，不要关闭系统安全检查。

### 使用菜单栏

1. **跟随窗口**。把官方 Claude 窗口切到前台，头像会贴在窗口边缘。切走或关闭 Claude 后头像隐藏，菜单栏仍保留。要彻底关闭，请在菜单栏选择「退出 ClaudeDesk」。可自行将应用添加到 macOS 的登录项。
2. **接入额度**。在菜单栏选择「接入 Claude Code 额度…」，确认后会备份并更新 `~/.claude/settings.json` 中的 `statusLine`。若启动时设置了 `CLAUDE_CONFIG_DIR`，则使用该目录。已有自定义状态栏时会保留原设置。重启 Claude Code 并进行一次对话，等状态栏收到用量数据。仅登录官方桌面版无法提供这组数据。
3. **查看统计**。单击头像查看 5 小时和每周余量。状态栏采样只保存时间、会话标识、上下文和额度数值。详细统计还会解析本地 Claude Code 会话记录。Mac 版用 Quartz 获取窗口边界，统计栏固定在窗口底部中央，无需辅助功能权限。
4. **移除**。移动或删除应用前请先选择「断开额度采样…」，它只移除本次安装写入的命令。随后退出并移走应用。个人偏好与采样保存在 `~/.claude-desk`。

<details>
<summary>已经有自定义状态栏？</summary>

可备份原配置，在自己的状态栏脚本中把标准输入的同一份 JSON 另传给 `"/Applications/ClaudeDesk.app/Contents/MacOS/ClaudeDesk" --mac-status`，将其输出重定向到 `/dev/null`，保留原脚本的输出。路径需按实际安装位置修改。手动接入的命令也需手动移除。

</details>

v1.2.0 的两个架构均已在 GitHub 托管的 Mac 上完成 [macOS 15 构建和离线测试](https://github.com/Shanghai-Marionette/ClaudeDesk/actions/runs/52863746619) 与 [安装包验证](https://github.com/Shanghai-Marionette/ClaudeDesk/actions/runs/52872862055)。两份应用先在各自架构的 Mac 上运行。随后在 macOS 26 Intel 环境中分别挂载 DMG、复制应用、弹出镜像，逐项核对文件内容、权限、符号链接和签名。Intel 版还从安装目录再次启动。受 GitHub 运行器容量限制，Apple 芯片版未从 DMG 再次启动。自动测试使用模拟窗口和用量数据，未覆盖真实账户登录、多屏跟随和音效试听。

<details>
<summary>自己从源码构建 Mac 应用</summary>

下载发布页中的 `ClaudeDesk-source.zip` 和 `SHA256SUMS.txt`，核对 SHA-256 后解压到空目录。使用 Python 3.11–3.13，在含 `build-mac.command` 的目录中执行以下命令。

```bash
python3 --version
bash build-mac.command
open dist/ClaudeDesk.app
```

如有多个 Python 版本，可用 `PYTHON=python3.12 bash build-mac.command`。构建脚本创建临时环境并运行测试，输出 `dist/ClaudeDesk.app` 和当前架构的 ZIP。需长期使用时，先把应用移到固定位置，再接入额度。

</details>

## 戳一戳 Claude 娘

| 操作 | 效果 |
| --- | --- |
| 拖动头像 | 沿边调整位置，松开后记住位置 |
| 单击、连续点击 | 查看额度、切换台词，三连击有彩蛋 |
| 右键头像 | 打开快览，进入设置或刷新额度 |
| 点击统计栏 | 查看上下文。按 Esc、点关闭或再次点统计栏收起 |
| 设置 → 台词字号 | 11–24 px，默认 16 px。与头像和气泡尺寸分开调节 |

<p align="center"><img src="assets/claude.png" width="43%" alt="Claude 娘的六种表情">　<img src="easter-egg.png" width="43%" alt="三连点击彩蛋 You're absolutely right!"></p>

头像和对话气泡的暖灰色投影沿轮廓绘制。没有合成器的 Linux X11 会话会保留原来的形状遮罩，避免黑底。

跟随版可以自定义语录，每行一条。显示时按字体实际宽度排版，优先在标点处换行，长句自动分页。点击气泡继续。台词字号只影响挂件，不改变主聊天窗口的文字。

## 其他运行方式

| 需要什么 | 选哪个版本 | 如何启动 |
| --- | --- | --- |
| 网页和头像在同一个窗口 | Electron | Windows 运行 `ClaudeDesk.exe --embedded`。Linux 或 macOS 解压 `ClaudeDesk-source.zip` 后运行 `sh start-electron.sh`。需独立登录 claude.ai，不继承官方客户端扩展。 |
| 跟随 Linux 的 Claude 窗口 | Linux x86_64 X11 | 解压源码包。在 Debian / Ubuntu 准备 Python 3.11+、pip、apt、xdotool、pulseaudio-utils 和中文字体。运行 `sh install-linux.sh`，再运行 `~/.local/share/ClaudeDesk/start.sh --panel`。辅助定位可安装 python3-pyatspi。 |
| Windows 上的 Claude Cage | Cage 内的 Linux 服务 | 在 Windows 解压源码包。先在 Cage 内打开 Claude 桌面并确认已有额度采样，阅读下面说明后运行 `python install-cage.py`。 |

### Cage 部署与移除

要求默认安装路径、Python 3.11+、单个 Cage 账号和单个活动桌面、共享下载目录以及 Linux 端的上述依赖和 sudo 权限。脚本在两端写入账号映射 ~/.claude-desk/link.json，复制运行文件到 Linux 用户目录，并安装随桌面启动的 systemd 服务。升级前备份已有安装和映射。在原桌面运行时，到 Cage 内执行 `cd ~/.local/share/ClaudeDesk && sh cage.sh remove` 解除服务。设置和安装文件会保留。

### 数据与隐私

额度来自本地可用的数据源。Windows 主动查询依赖已登录的 [Claude-Niang](https://github.com/Gryphus-Triune/Claude-Niang) 和 Node.js，其他来源包括 Cage 采样和 Claude Code 状态栏。Cage 手动刷新需要 Windows 跟随进程在线。没有数据时无法保证显示额度。上下文来自本机 Claude Code 会话记录，和网页对话的实际占用可能不同。未知上限时以 1M 为参考。程序会读取本地会话和用量，分享日志或截图前请脱敏。默认安装不会启用 Claude Code hooks。

### 常见问题

- **Claude 已经打开，头像在哪里？** 先把官方桌面窗口切到前台，确认 Windows 启动应用中 Claude Desk 未被禁用。浏览器标签页和命令行 Claude Code 不会触发跟随。需要时重新执行启用命令。
- **关闭 Claude 后 Cage 还能用吗？** Cage 的 Linux 挂件由自己的服务管理。Windows 挂件退出后，跨端手动刷新暂停，原有采样仍可查看。
- **额度和上下文为何不同步？** 额度是时间窗口内的剩余比例，上下文是选中会话的已用比例。缺少数据源时，请先核对登录与采样时间。反馈问题时请附版本、系统、运行方式和复现步骤，隐藏账号、路径和聊天内容。

### 从源码运行

在项目目录中使用 Python 3.11+。跟随版安装 PySide6-Essentials==6.10.2 后运行 `python main.py --panel`。Electron 版还需要 Node.js 22.12+ 和 npm，在 electron 目录执行 `npm ci`、`npm test`（本地测试页）、`npm start`。Windows 构建另需 PyInstaller，运行 `./build-windows.ps1`，输出到上一级目录，注意已有同名文件。源码不含 node_modules。macOS 桌面跟随版请使用上面的专用构建脚本。纯 Wayland 仍未验证。


## 开源参考与鸣谢

**特别感谢 [yunjuanyunshu114-byte 的反重力观察窗](https://github.com/yunjuanyunshu114-byte/antigravity-observer)**。ClaudeDesk 的贴边头像、按压反馈、互动气泡、输入框下方统计栏和上下文观察窗主要参考该项目 v1.4.0，并针对 Claude 的数据源实现。[上游 MIT 许可](LICENSE-observer)

反重力项目还记录了这些设计的来历。在这里也向他们致谢。

- [dsh-gemini-kitten-widget](https://github.com/Void-LifeStream/dsh-gemini-kitten-widget) 的猫娘视觉、锚点定位和额度显示，以及 [DeepSeek-Balance-Whale-Widget](https://github.com/MeteorNOX/DeepSeek-Balance-Whale-Widget) 的按压反馈、气泡与四边吸附。
- [Akar1Sk 的每日统计](https://github.com/yunjuanyunshu114-byte/antigravity-observer/pull/7)、[a5307314 的连续摸头建议](https://github.com/yunjuanyunshu114-byte/antigravity-observer/issues/5)和 [lovely34016-boop 的气泡字号建议](https://github.com/yunjuanyunshu114-byte/antigravity-observer/issues/18)。

### 角色与素材许可

| 内容 | 出处与使用范围 |
| --- | --- |
| 角色原设 | Claude 大小姐由 [ZipZipPipe（胖次狐）](https://space.bilibili.com/4168597) 设计。造型参考 [ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets)、「Claude大小姐的日记本」和现有 Claude 娘挂件。原作权利归原作者。 |
| 角色立绘 | 本项目用 GPT 图像工具重绘橙发、无猫耳的六种表情。同人立绘按 [CC BY-NC-SA 4.0](LICENSE-art) 共享，需署名、禁止商用，改编后以相同方式共享。 |
| 点击音效 | `press.wav` 和 `release.wav` 来自本机安装的 [Claude-Niang](https://github.com/The-Scales-of-Themis/Claude-Niang)，保留其 [MIT 许可与署名](LICENSE-claude)。Windows 主动查询也使用该组件。 |

本仓库尚未为原创代码单独授予开源许可。以上许可各自适用于对应素材或上游项目。ClaudeDesk 是非官方同人项目，与 Anthropic、Google 和上述项目没有隶属关系。

第三方声明见 [notices](notices)。运行时来源包括 [Qt 6.10.2](https://download.qt.io/archive/qt/6.10/6.10.2/)、[PySide6 Essentials](https://pypi.org/project/PySide6-Essentials/6.10.2/)、[PyObjC](https://github.com/ronaldoussoren/pyobjc)、[Python](https://www.python.org/)、[PyInstaller](https://github.com/pyinstaller/pyinstaller) 和 [Electron](https://github.com/electron/electron/releases/tag/v45.1.0)。可通过源码构建替换 Qt 依赖。各上游许可仅适用于相应内容。
