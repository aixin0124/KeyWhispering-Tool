<#!
.SYNOPSIS
  一键构建 keywhisper CLI 与 GUI 可执行文件
.DESCRIPTION
  自动(可选)创建虚拟环境、安装依赖、安装 PyInstaller、执行打包。
.PARAMETER Clean
  若指定则清理 dist/ build/ *.spec
.PARAMETER Venv
  指定虚拟环境目录名 (默认 .venv)
.PARAMETER Version
  指定版本号作为 exe 元数据与文件名后缀 (例如 1.0.0)
.PARAMETER NoGUI
  只打包 CLI，不打包 GUI
.EXAMPLE
  ./build.ps1
.EXAMPLE
  ./build.ps1 -Clean -Version 1.0.0
.EXAMPLE
  ./build.ps1 -Venv venv -NoGUI
#>
param(
    [switch]$Clean,
    [string]$Venv = '.venv',
    [string]$Version = '',
    [switch]$NoGUI
)

$ErrorActionPreference = 'Stop'

function Write-Info($msg){ Write-Host "[*] $msg" -ForegroundColor Cyan }
function Write-Ok($msg){ Write-Host "[+] $msg" -ForegroundColor Green }
function Write-Warn($msg){ Write-Host "[!] $msg" -ForegroundColor Yellow }

# 1. Clean
if($Clean){
    Write-Info '清理旧构建...'
    Remove-Item -Recurse -Force dist,build -ErrorAction SilentlyContinue | Out-Null
    Get-ChildItem -Filter '*.spec' | Remove-Item -Force -ErrorAction SilentlyContinue
}

# 2. Ensure venv
if(!(Test-Path $Venv)){
    Write-Info "创建虚拟环境 $Venv"
    python -m venv $Venv
}

$python = Join-Path $Venv 'Scripts/python.exe'
$pipExe = Join-Path $Venv 'Scripts/pip.exe'
if(!(Test-Path $python)){ throw "虚拟环境无效: $python" }

# 3. Upgrade pip & install deps
Write-Info '升级 pip'
& $python -m pip install --upgrade pip | Out-Null

Write-Info '安装运行依赖'
& $python -m pip install -r requirements.txt | Out-Null

Write-Info '安装 PyInstaller'
& $python -m pip install pyinstaller | Out-Null

# 4. Version suffix handling
$cliName = 'keywhisper-cli'
$guiName = 'KeyWhisperGUI'
if($Version){
    $cliName = "$cliName-$Version"
    $guiName = "$guiName-$Version"
}

# 5. Build CLI
Write-Info "打包 CLI -> $cliName.exe"
& $python -m PyInstaller --onefile main.py -n $cliName
if(!$?){ throw 'CLI 打包失败' }

# 6. Build GUI
if(-not $NoGUI){
  Write-Info "打包 GUI -> $guiName.exe"
  & $python -m PyInstaller --onefile --windowed gui.py -n $guiName
  if(!$?){ throw 'GUI 打包失败' }
} else {
    Write-Info '跳过 GUI 打包'
}

Write-Ok '构建完成'
Write-Info '输出目录: dist/'
Get-ChildItem dist | Format-Table -AutoSize
