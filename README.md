<div align="center">

# KeyWhisper

简体中文 | [English](#english-version)

一个轻量、易打包、支持命令行与图形界面的口令派生加密工具。<br/>
Lightweight password‑derived encryption tool with both CLI & GUI.

</div>

---

## 🚀 特性 (Features)

- 口令派生密钥：PBKDF2-HMAC-SHA256 (可扩展为 scrypt/argon2)
- 对称加密：Fernet (AES128 + HMAC, 自带随机 IV 与时间戳)
- 随机盐 (16 字节) 确保同一明文多次加密结果不同
- 命令行 (CLI) 与 GUI 双入口
- 支持文本、以及（当前实现版本）UTF-8 文本文件加/解密
- 可非交互使用：参数 `-p` / 环境变量 `KEYWHISPER_PASSWORD`
- 一键构建脚本：`build.ps1` / `self_build.py`
- 可直接 PyInstaller 打包为独立 exe

> 注意：当前文件加密实现假设文件为 UTF-8 文本；若需任意二进制文件（图片/压缩包等）支持，请参见“路线图 / Roadmap”。

## 🔐 密文格式 (Cipher Format)

```
KW1:<Base64URL(salt)>:<FernetToken>
```
示例 (Example):
```
KW1:c29tZXNhbHQtYmFzZTY0:gAAAAABo......
```
`KW1` = 版本头 (version header)，便于后续兼容升级。

## 📂 目录结构 (Project Structure)

```
KeyWhispering-Tool/
├─ keywhisper/
│  └─ crypto_utils.py      # 核心加密逻辑 / core crypto helpers
├─ main.py                 # CLI 入口 / CLI entry
├─ gui.py                  # GUI 入口 (Tkinter)
├─ build.ps1               # PowerShell 一键构建脚本
├─ self_build.py           # 纯 Python 自包含构建脚本
├─ requirements.txt        # 依赖 / dependencies
└─ README.md
```

## 🛠 安装 (Install)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

验证 (Verify):
```powershell
python -c "import cryptography;print('cryptography OK')"
```

## 💻 命令行使用 (CLI Usage)

```powershell
# 加密文本 (交互输入口令)
python main.py encrypt -t "hello"

# 解密文本
python main.py decrypt -t "KW1:..."

# 非交互（直接提供口令）
python main.py encrypt -t "hello" -p MySecret123
python main.py decrypt -t "KW1:..." -p MySecret123

# 使用环境变量
$env:KEYWHISPER_PASSWORD="MySecret123"; python main.py encrypt -t "hello"

# 加密 / 解密文件（UTF-8 文本）
python main.py encrypt -f input.txt -o output.kw -p MySecret123
python main.py decrypt -f output.kw -o plain.txt -p MySecret123
```

## 🖱 GUI 使用 (GUI Usage)

```powershell
python gui.py
```
选择 加密/解密 + 文本/文件，输入口令后执行。

## 📦 打包 (Build Executables)

### 方式 A：手动 PyInstaller
```powershell
pip install pyinstaller
pyinstaller --onefile main.py -n keywhisper-cli
pyinstaller --onefile --windowed gui.py -n KeyWhisperGUI
```
产物位于 `dist/`。

### 方式 B：PowerShell 一键脚本
```powershell
./build.ps1              # 默认构建 CLI + GUI
./build.ps1 -Clean       # 清理后重建
./build.ps1 -Version 1.0.0
./build.ps1 -NoGUI       # 仅 CLI
```

### 方式 C：纯 Python 脚本（无需执行策略权限）
```powershell
python self_build.py
python self_build.py --version 1.0.0 --no-gui
```

## ✅ 快速开始 (Quick Start)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py encrypt -t "hello" -p Pass123
python main.py decrypt -t "<上一步输出的密文>" -p Pass123
```

## 🔒 安全说明 (Security Notes)

- 使用 PBKDF2-HMAC-SHA256 派生密钥（迭代 200000）
- 每次加密随机盐 + Fernet 内部随机 IV → 相同明文结果不同
- Fernet token 内含 HMAC 保障完整性
- 忘记口令无法恢复（无后门）
- 建议口令长度 ≥ 12 且包含大小写/数字/符号
- 当前文件加密假设 UTF-8 文本；二进制需升级实现（见路线图）

## ⚠️ 限制 (Current Limitations)

- 文件加密不支持保留任意二进制字节（会按 UTF-8 解码，非文本会损失）
- 无内置口令强度检测
- 无多语言 GUI（目前中文界面）
- 无进度条/拖拽/剪贴板按钮（可扩展）

## 🗺 路线图 (Roadmap)

- [ ] 支持二进制文件（字节级加密，不再 decode）
- [ ] 增加 scrypt / Argon2 KDF 选项
- [ ] GUI：复制、清空、拖拽、深色主题
- [ ] CLI：支持 stdin / stdout 流模式
- [ ] 国际化（i18n）
- [ ] 单元测试 + CI
- [ ] 版本号写入 -- 显示到 about 对话框

## ❓ 常见问题 (FAQ)

**Q: 为什么解密失败?**  
A: 口令不匹配或密文被截断/修改。

**Q: 同样内容每次加密结果不同?**  
A: 正常。因为随机盐 + Fernet 内部随机 IV。

**Q: 可以找回忘记的口令吗?**  
A: 不行。需自行管理好口令。

**Q: 支持图片/zip 吗?**  
A: 当前版本不支持，需实现二进制加密（见路线图）。

## 🤝 贡献 (Contributing)

欢迎提交 Issue / PR：
1. Fork 仓库
2. 创建特性分支：`git checkout -b feature/xxx`
3. 提交并推送
4. 发起 Pull Request

## 📄 许可 (License)

MIT License – 可在根目录添加 `LICENSE` 文件。

---

## English Version

### 🚀 Features
- Password-based key derivation: PBKDF2-HMAC-SHA256 (200k iterations)
- Symmetric encryption: Fernet (AES128 + HMAC, random IV & timestamp)
- Random per-encryption salt (16 bytes)
- Dual interface: CLI + Tkinter GUI
- Text & (currently) UTF-8 text file encryption
- Non-interactive mode via `-p` or `KEYWHISPER_PASSWORD`
- One-shot build scripts: `build.ps1`, `self_build.py`
- Easy PyInstaller packaging

### 🔐 Cipher Format
```
KW1:<Base64URL(salt)>:<FernetToken>
```
`KW1` is a version header for future compatibility.

### 📂 Structure
See earlier Chinese section (same layout).

### 🛠 Install
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 💻 CLI Usage
```powershell
python main.py encrypt -t "hello"
python main.py decrypt -t "KW1:..."
python main.py encrypt -t "hello" -p MySecret123
python main.py decrypt -t "KW1:..." -p MySecret123
$env:KEYWHISPER_PASSWORD="MySecret123"; python main.py encrypt -t "hello"
python main.py encrypt -f input.txt -o output.kw -p MySecret123
python main.py decrypt -f output.kw -o plain.txt -p MySecret123
```

### 🖱 GUI
```powershell
python gui.py
```

### 📦 Build Executables
Manual:
```powershell
pip install pyinstaller
pyinstaller --onefile main.py -n keywhisper-cli
pyinstaller --onefile --windowed gui.py -n KeyWhisperGUI
```
PowerShell script:
```powershell
./build.ps1 -Clean -Version 1.0.0
```
Pure Python:
```powershell
python self_build.py --version 1.0.0
```

### ✅ Quick Start
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py encrypt -t "hello" -p Pass123
python main.py decrypt -t "<cipher>" -p Pass123
```

### 🔒 Security Notes
- PBKDF2-HMAC-SHA256 (200k iterations)
- Salt + Fernet internal randomness ensure non-deterministic outputs
- Integrity protected by HMAC
- No password recovery / no backdoor
- Use strong passwords (≥12 mixed chars)
- Current file mode assumes UTF-8 text only

### ⚠️ Limitations
- No true binary file encryption yet
- No password strength meter
- No i18n yet
- No progress bar / drag & drop

### 🗺 Roadmap
See Chinese section (same list).

### ❓ FAQ
Q: Why decryption fails?  
A: Wrong password or altered/truncated ciphertext.

Q: Same plaintext, different ciphertext?  
A: Expected (salt + IV randomness).

Q: Recover lost password?  
A: Impossible.

Q: Binary files?  
A: Not yet; planned.

### 🤝 Contributing
Fork → branch → commit → PR.

### 📄 License
MIT License (add a LICENSE file in the repo root).

---

Made with focus on simplicity & clarity.

