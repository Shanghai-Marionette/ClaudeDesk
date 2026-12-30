param([switch]$ReuseHelper, [string]$OutputDir="$PSScriptRoot/..")
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
python -c "import PySide6.QtWidgets, PySide6.QtTest, main, follow_windows"
if($LASTEXITCODE){throw "Missing Windows build dependencies"}
$build=Join-Path $env:TEMP 'ClaudeDesk-Build'
New-Item -ItemType Directory -Force $build | Out-Null
if(!(Test-Path 'electron/node_modules/electron/dist/electron.exe')){
 Push-Location electron
 npm ci --no-audit --no-fund
 node -p "require('electron')"
 Pop-Location
}
if(!$ReuseHelper -or !(Test-Path "$build/desk-data.exe")){
 python -m PyInstaller --noconfirm --onefile --console --name desk-data --distpath "$build" --workpath "$build/tmp" --specpath "$build" --paths "$PWD" --log-level WARN electron/bridge.py
 if($LASTEXITCODE){throw "Helper build failed"}
}
& "$env:WINDIR/Microsoft.NET/Framework64/v4.0.30319/csc.exe" /nologo /target:winexe /optimize+ "/out:$build/ClaudeDesk-Follow.exe" Follow.cs
if($LASTEXITCODE){throw "Watcher build failed"}
$files=@("$build/ClaudeDesk-Follow.exe:.",'assets:assets','composer.ps1:.','electron/node_modules/electron/dist:runtime',"$build/desk-data.exe:electron")
foreach($file in @('preload.js','index.js','package.json','fixture.html')){$files+="electron/${file}:electron"}
$ad=@()
foreach($f in $files){$ad+='--add-data';$ad+=($f -replace '^(?![A-Za-z]:)', "$PWD/")}
python -m PyInstaller --noconfirm --onefile --windowed --name ClaudeDesk --distpath "$OutputDir" --workpath "$build/tmp" --specpath "$build" --paths "$PWD" --log-level WARN @ad main.py
if($LASTEXITCODE){throw "Desktop build failed"}

