@echo off
cd /d "%~dp0electron"
if not exist "node_modules\electron\dist\electron.exe" (
  call npm ci --no-audit --no-fund || goto failed
  call node -p "require('electron')" || goto failed
)
start "" "node_modules\electron\dist\electron.exe" "%CD%"
exit /b
:failed
echo Setup failed. Check Node.js, npm and the network.
pause
