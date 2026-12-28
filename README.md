# ClaudeDesk · Claude 娘观察窗

把 Claude 娘放在聊天窗口边缘，拖到顺手的位置。输入框下方的统计栏独立显示 5 小时额度、每周额度和上下文进度。点击展开观察窗，按 Esc 或点右上角关闭。

[下载最新版本](https://github.com/Shanghai-Marionette/ClaudeDesk/releases/latest) · [给安装助手的指引](AGENTS.md) · [角色立绘](assets/claude.png)

## 把这段话发给你的 AI

> 请从 https://github.com/Shanghai-Marionette/ClaudeDesk 读取 README.md 和 AGENTS.md，根据我的操作系统、架构、Claude 客户端以及是否在用 Cage，下载适合我的版本，校验 SHA-256。只下载到新目录，告诉我如何启动。若我要求安装，再协助安装和验证。不要上传聊天记录、读取登录凭据或修改已有 Claude 配置。

## 选择运行方式

| 环境 | 下载和启动 |
| --- | --- |
| Windows x64，已安装商店版 Claude | 在 Releases 下载 ClaudeDesk.exe，校验后双击。右键头像进入设置。也可以运行 `ClaudeDesk.exe --panel`。 |
| 想把挂件放进同一个网页窗口 | Windows 运行 `ClaudeDesk.exe --embedded`。Linux 解压 ClaudeDesk-source.zip，在项目目录运行 `sh start-electron.sh`。需要在独立窗口登录 claude.ai。 |
| Linux x86_64，已有 Claude 图形窗口 | 使用 ClaudeDesk-source.zip。在 Debian / Ubuntu X11 桌面准备 Python 3.11+、pip、apt、xdotool、pulseaudio-utils 和中文字体。执行 `sh install-linux.sh`，再运行 `~/.local/share/ClaudeDesk/start.sh --panel`。辅助定位可安装 python3-pyatspi。 |
| Windows 上的 Claude Cage | 使用 ClaudeDesk-source.zip。在 Windows 解压，打开 Cage 中的 Claude 桌面并确认已有额度采样。阅读下文后运行 `python install-cage.py`。 |

Windows 便携版未签名，首次启动会解包到临时目录。跟随模式由独立后台进程绘制，不修改官方安装包，不自动设置开机启动。关闭面板后进程会继续运行，彻底退出可在任务管理器中结束 ClaudeDesk.exe。内嵌版是独立 Electron 客户端，关闭内嵌窗口即可退出该窗口。它不继承官方客户端的会话或桌面扩展。

### Cage 部署与移除

要求默认安装路径、Python 3.11+、单个 Cage 账号和单个活动桌面、共享下载目录以及 Linux 端的上述依赖和 sudo 权限。脚本在两端写入账号映射 ~/.claude-desk/link.json，复制运行文件到 Linux 用户目录，并安装随桌面启动的 systemd 服务。升级前备份已有安装和映射。在原桌面运行时，到 Cage 内执行 `cd ~/.local/share/ClaudeDesk && sh cage.sh remove` 解除服务。设置和安装文件会保留。

### 数据与隐私

额度来自本地可用的数据源。Windows 主动查询依赖已登录的 [Claude-Niang](https://github.com/Gryphus-Triune/Claude-Niang) 和 Node.js，其他来源包括 Cage 采样和 Claude Code 状态栏。Cage 手动刷新需要 Windows 跟随进程在线。没有数据时无法保证显示额度。上下文来自本机 Claude Code 会话记录，和网页对话的实际占用可能不同。未知上限时以 1M 为参考。程序会读取本地会话和用量，分享日志或截图前请脱敏。默认安装不会启用 Claude Code hooks。

### 互动与排版

拖动头像可贴边并记住位置。连点触发台词和三连击彩蛋。右键头像 → 设置 → 台词字号，可选 11–24 px，默认 16 px。气泡按实际字宽和标点换行，长句分页，点击继续。自定义语录每行一条，跟随和内嵌模式分别保存设置。

### 从源码运行

在项目目录中使用 Python 3.11+。跟随版安装 PySide6-Essentials==6.10.2 后运行 `python main.py --panel`。Electron 版还需要 Node.js 22.12+ 和 npm，在 electron 目录执行 `npm ci`、`npm test`（本地测试页）、`npm start`。Windows 构建另需 PyInstaller，运行 `./build-windows.ps1`，输出到上一级目录，注意已有同名文件。源码不含 node_modules。macOS、ARM 和纯 Wayland 未验证。

## 素材与第三方许可

Claude 大小姐由 ZipZipPipe（胖次狐）设计。造型参考 lmy414/ai-chan-sheets、「Claude大小姐的日记本」素材库和用户现有 Claude 娘挂件。橙发无猫耳六格差分以 GPT 图像工具重绘，按 CC BY-NC-SA 4.0 非商业署名相同方式共享，详见 LICENSE-art。神态与互动参考 yunjuanyunshu114-byte/antigravity-observer v1.4.0（LICENSE-observer）。press.wav、release.wav 逐字节复制自 Gryphus-Triune/Claude-Niang 本机版本（LICENSE-claude）。本项目是个人同人改编，与 Anthropic 无隶属关系。

第三方声明见 notices。运行时来源包括 [Qt 6.10.2](https://download.qt.io/archive/qt/6.10/6.10.2/)、[PySide6 Essentials](https://pypi.org/project/PySide6-Essentials/6.10.2/)、[Python](https://www.python.org/)、[PyInstaller](https://github.com/pyinstaller/pyinstaller) 和 [Electron](https://github.com/electron/electron/releases/tag/v45.1.0)。可通过源码构建替换 Qt 依赖。各上游许可仅适用于相应内容。
