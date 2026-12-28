# ClaudeDesk 安装助手

1. 先确认用户要下载还是安装。只在目标电脑本地检查 OS、架构、桌面类型和客户端是否存在。不要把执行助手所在的云端环境当成用户电脑。发现多个客户端且目标不明确时请用户选择。不要读取密钥、Cookie、聊天记录或账号文件。
2. 读取 https://api.github.com/repos/Shanghai-Marionette/ClaudeDesk/releases/latest 的 assets。Windows x64 跟随或内嵌模式只取 ClaudeDesk.exe。Linux x86_64 图形环境、明确要求 Cage 或源码构建时只取 ClaudeDesk-source.zip。其他平台先说明未验证。检测到 Cage 不代表用户想安装服务。
3. 从同一 Release 下载 SHA256SUMS.txt 和选中的文件，仅使用该仓库对应 tag 的 HTTPS 下载链接。用 Get-FileHash -Algorithm SHA256 或 sha256sum 比对完整文件名和摘要，有缺失或不符就停止。校验只能确认文件与发布清单一致。解压到空目录并拒绝路径越界。若只请求下载，到此报告路径、校验结果及 README 中的启动命令。
4. 如已获安装授权，按同版 README 操作。避免覆盖已有安装、映射和配置。Cage 安装会写入两端映射并启用 systemd 服务，先说明影响并确认。不要自动执行 hooks.py、禁用其他挂件、修改启动项或绕过系统安全提示。登录由用户完成。
5. 启动后验证头像贴边、设置、统计栏和 Esc 收起。将额度来源不可用与启动失败分开报告。说明退出和卸载方式，不把未测试的目标写成已验证。
