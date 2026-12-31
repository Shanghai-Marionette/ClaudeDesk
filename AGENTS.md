# ClaudeDesk 安装助手

1. 先确认用户要下载还是安装。只在目标电脑本地检查 OS、架构、桌面类型和客户端是否存在。不要把执行助手所在的云端环境当成用户电脑。发现多个客户端且目标不明确时请用户选择。不要读取密钥、Cookie、聊天记录或账号文件。
2. 读取 https://api.github.com/repos/Shanghai-Marionette/ClaudeDesk/releases/latest 的 assets。Windows x64 跟随或内嵌模式只取 ClaudeDesk.exe。macOS 13+ 根据本机芯片选择 Apple silicon 的 ClaudeDesk-macOS-arm64.dmg 或 Intel 的 ClaudeDesk-macOS-x86_64.dmg。使用 sysctl -n hw.optional.arm64 识别 Apple silicon，注意 Rosetta 下 uname -m 可能显示 x86_64。Linux x86_64 图形环境或源码构建时只取 ClaudeDesk-source.zip。其他平台先说明未验证。检测到 Cage 不代表用户想安装服务。
3. 从同一 Release 下载对应的校验清单和选中的文件。DMG 使用 SHA256SUMS-macOS.txt，Windows 和源码包使用 SHA256SUMS.txt，仅使用该仓库对应 tag 的 HTTPS 下载链接。用 Get-FileHash -Algorithm SHA256、macOS 的 shasum -a 256 或 sha256sum 比对完整文件名和摘要，有缺失或不符就停止。校验只能确认文件与发布清单一致。源码包解压到空目录并拒绝路径越界。若只请求下载，到此报告路径、校验结果及 README 中的启动命令。
4. 如已获安装授权，按同版 README 操作。避免覆盖已有安装、映射和配置。Cage 安装会写入两端映射并启用 systemd 服务，先说明影响并确认。不要自动执行 hooks.py、禁用其他挂件、修改启动项或绕过系统安全提示。登录由用户完成。
5. Windows 官方桌面版用户明确要自动跟随时，说明当前用户启动项和安装目录，退出旧挂件后运行 `./ClaudeDesk.exe --enable-follow`，无需管理员权限。仅下载、便携、内嵌或 Cage 模式不启用。停用参数为 `--disable-follow`。不要终止 Claude 本身。验证首次打开、最小化、关闭最后一个窗口、重新打开。保留 ClaudeDesk-Follow.exe 属于预期，ClaudeDesk.exe 应在最后一个窗口关闭后退出（独立内嵌窗口除外）。
6. macOS 版在菜单栏运行。获得安装授权后，挂载已校验的 DMG，将 ClaudeDesk.app 复制到应用程序文件夹并弹出镜像。不要直接从镜像运行。应用采用临时签名且未经 Apple 公证，遇到系统安全提示应告知用户，不要调整 Gatekeeper 或移除隔离属性。仅在用户需要额度采样时接入 Claude Code，接入前备份并检查已有 statusLine，遇到自定义状态栏就停止。不要申请辅助功能、管理员权限或读取 Claude 对话正文。验证菜单栏、观察窗、贴边、设置、统计栏和退出。
7. 启动后验证头像贴边、设置、统计栏和 Esc 收起。将额度来源不可用与启动失败分开报告。说明退出和卸载方式，不把未测试的目标写成已验证。
