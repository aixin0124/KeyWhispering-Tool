"""一键本地打包脚本：python self_build.py [--no-gui] [--version 1.0.0]
无需手动安装 pyinstaller：脚本会自动尝试安装。
"""
from __future__ import annotations
import os
import subprocess
import sys
import shutil
from pathlib import Path

try:
    import PyInstaller  # type: ignore
except ImportError:  # noqa: E722
    print('[*] 未检测到 PyInstaller，正在安装...')
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pyinstaller'])

import argparse

def run(cmd: list[str]):
    print('[cmd]', ' '.join(cmd))
    subprocess.check_call(cmd)


def main():
    parser = argparse.ArgumentParser(description='自包含打包脚本')
    parser.add_argument('--no-gui', action='store_true', help='只打包 CLI')
    parser.add_argument('--version', help='附加版本号后缀，例如 1.0.0')
    args = parser.parse_args()

    root = Path(__file__).parent
    dist = root / 'dist'
    build = root / 'build'

    # 确保依赖（只需 cryptography）
    print('[*] 确认依赖 cryptography...')
    try:
        import cryptography  # noqa: F401
    except ImportError:
        run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])

    if not dist.exists():
        dist.mkdir()

    cli_name = 'keywhisper-cli'
    gui_name = 'KeyWhisperGUI'
    if args.version:
        cli_name += f'-{args.version}'
        gui_name += f'-{args.version}'

    # 清理旧的 spec，避免名称变化导致混乱
    for spec in root.glob('*.spec'):
        spec.unlink()

    print('[*] 打包 CLI ...')
    run([sys.executable, '-m', 'PyInstaller', '--onefile', 'main.py', '-n', cli_name])

    if not args.no_gui:
        print('[*] 打包 GUI ...')
        run([sys.executable, '-m', 'PyInstaller', '--onefile', '--windowed', 'gui.py', '-n', gui_name])
    else:
        print('[*] 跳过 GUI 打包 (--no-gui)')

    print('\n[+] 完成. 可执行文件位于 dist/ 目录:')
    for f in dist.iterdir():
        if f.is_file() and f.suffix.lower() == '.exe':
            size = f.stat().st_size / 1024 / 1024
            print(f'  - {f.name} ({size:.2f} MB)')


if __name__ == '__main__':
    try:
        main()
    except subprocess.CalledProcessError as e:
        print(f'[!] 命令执行失败: {e}', file=sys.stderr)
        sys.exit(e.returncode)
