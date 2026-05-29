<p align="center">
  <img src="assets/logo.png" alt="SnapText-CLI Logo" width="200">
</p>

<p align="center">
  <strong>📸 SnapText-CLI - Lightweight Terminal Screenshot OCR Text Extraction Engine</strong>
</p>

<p align="center">
  <a href="#english">English</a> | 
  <a href="#简体中文">简体中文</a> | 
  <a href="#繁體中文">繁體中文</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-blue.svg" alt="Version">
  <img src="https://img.shields.io/badge/python-3.8+-green.svg" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License">
  <img src="https://img.shields.io/badge/zero--dependency-core-brightgreen.svg" alt="Zero Dependency">
</p>

---

<a name="english"></a>
## 🇬🇧 English

### 🎉 Introduction

**SnapText-CLI** is a lightweight terminal screenshot OCR text extraction engine designed for developers. It extracts editable text from screenshots, terminal captures, and code images with intelligent code detection and formatting.

**Why SnapText-CLI?**
- 📸 Extract text from any screenshot instantly
- 🔍 **Intelligent code detection** - Automatically detects 10+ programming languages
- ⚡ **Zero-dependency core** - Works out of the box, OCR engines are optional
- 🎨 **Multiple output formats** - Text, Markdown, JSON, Code
- 📋 **Clipboard integration** - Extract directly from clipboard
- 🚀 **Batch processing** - Process multiple images at once

### ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🔍 **Multi-Engine OCR** | Support Tesseract, EasyOCR, RapidOCR backends |
| 🧠 **Code Detection** | Auto-detect Python, JS, Go, Rust, Java, C++, SQL, etc. |
| 📝 **Format Preservation** | Preserve indentation and code structure |
| 📊 **TUI Dashboard** | Interactive terminal UI for easy operation |
| 📦 **Batch Mode** | Process entire directories of screenshots |
| 🔐 **Privacy First** | All processing happens locally, no cloud required |

### 🚀 Quick Start

#### Requirements
- Python 3.8+
- (Optional) Tesseract OCR for better accuracy

#### Installation

```bash
# Basic installation (zero external dependencies)
pip install snaptext-cli

# With Tesseract support
pip install snaptext-cli[tesseract]

# With all OCR engines
pip install snaptext-cli[all]
```

#### Usage

```bash
# Extract text from a screenshot
snaptext extract screenshot.png

# Extract with markdown output
snaptext extract screenshot.png --format markdown --output result.md

# Extract and copy to clipboard
snaptext extract screenshot.png --copy

# Extract from clipboard
snaptext clipboard

# Batch process directory
snaptext batch ./screenshots/ --output ./results/

# List available OCR engines
snaptext engines

# Launch TUI dashboard
snaptext tui
```

### 📖 Detailed Usage

#### Output Formats

| Format | Description | Use Case |
|--------|-------------|----------|
| `text` | Plain text output | Quick copy-paste |
| `markdown` | Markdown formatted | Documentation |
| `json` | Structured JSON data | API integration |
| `code` | Syntax highlighted code | Code extraction |

#### Supported Languages

- 🇺🇸 English (en)
- 🇨🇳 Chinese Simplified (zh-CN)
- 🇹🇼 Chinese Traditional (zh-TW)
- 🇯🇵 Japanese (ja)
- 🇰🇷 Korean (ko)

#### Code Language Detection

Automatically detects and formats:
- 🐍 Python
- 📜 JavaScript / TypeScript
- ☕ Java
- 🐹 Go
- 🦀 Rust
- ⚙️ C / C++
- 🐚 Bash / Shell
- 🗃️ SQL

### 💡 Design Philosophy

**Why build SnapText-CLI?**

As developers, we often encounter situations where we need to extract text from screenshots:
- Error messages from terminal screenshots
- Code snippets from documentation images
- Text from PDFs or videos that can't be copied

Existing tools are either GUI-heavy, require cloud services, or lack code-awareness. SnapText-CLI fills this gap with:
- **Terminal-first design** - Works in your workflow
- **Privacy-focused** - Everything runs locally
- **Code-aware** - Understands programming syntax

### 📦 Build & Deploy

```bash
# Clone repository
git clone https://github.com/gitstq/SnapText-CLI.git
cd SnapText-CLI

# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Build package
python -m build

# Build executable (requires PyInstaller)
pyinstaller snaptext/cli.py --name snaptext --onefile
```

### 🤝 Contributing

We welcome contributions! Please see our contributing guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'feat: add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<a name="简体中文"></a>
## 🇨🇳 简体中文

### 🎉 项目介绍

**SnapText-CLI** 是一款轻量级终端截图OCR文本提取引擎，专为开发者设计。它能从截图、终端捕获和代码图片中提取可编辑文本，并智能检测和格式化代码。

**为什么选择 SnapText-CLI？**
- 📸 瞬间从任何截图中提取文本
- 🔍 **智能代码检测** - 自动识别10+种编程语言
- ⚡ **零依赖核心** - 开箱即用，OCR引擎可选
- 🎨 **多种输出格式** - 文本、Markdown、JSON、代码
- 📋 **剪贴板集成** - 直接从剪贴板提取
- 🚀 **批量处理** - 一次处理多张图片

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **多引擎OCR** | 支持 Tesseract、EasyOCR、RapidOCR 后端 |
| 🧠 **代码检测** | 自动检测 Python、JS、Go、Rust、Java、C++、SQL 等 |
| 📝 **格式保留** | 保留缩进和代码结构 |
| 📊 **TUI仪表盘** | 交互式终端界面，操作简便 |
| 📦 **批量模式** | 处理整个截图目录 |
| 🔐 **隐私优先** | 所有处理均在本地完成，无需云端 |

### 🚀 快速开始

#### 环境要求
- Python 3.8+
- （可选）Tesseract OCR 以获得更高精度

#### 安装

```bash
# 基础安装（零外部依赖）
pip install snaptext-cli

# 安装 Tesseract 支持
pip install snaptext-cli[tesseract]

# 安装所有 OCR 引擎
pip install snaptext-cli[all]
```

#### 使用方法

```bash
# 从截图提取文本
snaptext extract screenshot.png

# 提取并输出为 Markdown
snaptext extract screenshot.png --format markdown --output result.md

# 提取并复制到剪贴板
snaptext extract screenshot.png --copy

# 从剪贴板提取
snaptext clipboard

# 批量处理目录
snaptext batch ./screenshots/ --output ./results/

# 列出可用的 OCR 引擎
snaptext engines

# 启动 TUI 仪表盘
snaptext tui
```

### 📖 详细使用指南

#### 输出格式

| 格式 | 描述 | 使用场景 |
|------|------|----------|
| `text` | 纯文本输出 | 快速复制粘贴 |
| `markdown` | Markdown 格式 | 文档编写 |
| `json` | 结构化 JSON 数据 | API 集成 |
| `code` | 语法高亮代码 | 代码提取 |

#### 支持的语言

- 🇺🇸 英语 (en)
- 🇨🇳 简体中文 (zh-CN)
- 🇹🇼 繁体中文 (zh-TW)
- 🇯🇵 日语 (ja)
- 🇰🇷 韩语 (ko)

#### 代码语言检测

自动检测并格式化：
- 🐍 Python
- 📜 JavaScript / TypeScript
- ☕ Java
- 🐹 Go
- 🦀 Rust
- ⚙️ C / C++
- 🐚 Bash / Shell
- 🗃️ SQL

### 💡 设计思路

**为什么要开发 SnapText-CLI？**

作为开发者，我们经常遇到需要从截图中提取文本的场景：
- 终端截图中的错误信息
- 文档图片中的代码片段
- PDF 或视频中无法复制的文本

现有工具要么依赖 GUI，要么需要云端服务，要么缺乏代码感知能力。SnapText-CLI 填补了这一空白：
- **终端优先设计** - 融入你的工作流
- **隐私优先** - 所有处理均在本地运行
- **代码感知** - 理解编程语法

### 📦 打包与部署

```bash
# 克隆仓库
git clone https://github.com/gitstq/SnapText-CLI.git
cd SnapText-CLI

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest tests/ -v

# 构建包
python -m build

# 构建可执行文件（需要 PyInstaller）
pyinstaller snaptext/cli.py --name snaptext --onefile
```

### 🤝 贡献指南

欢迎参与贡献！请遵循以下步骤：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: 添加某个功能'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 提交 Pull Request

### 📄 开源协议

本项目采用 MIT 协议开源 - 详见 [LICENSE](LICENSE) 文件。

---

<a name="繁體中文"></a>
## 🇹🇼 繁體中文

### 🎉 專案介紹

**SnapText-CLI** 是一款輕量級終端截圖 OCR 文字提取引擎，專為開發者設計。它能從截圖、終端擷取和程式碼圖片中提取可編輯文字，並智慧偵測和格式化程式碼。

**為什麼選擇 SnapText-CLI？**
- 📸 瞬間從任何截圖中提取文字
- 🔍 **智慧程式碼偵測** - 自動識別 10+ 種程式語言
- ⚡ **零依賴核心** - 開箱即用，OCR 引擎可選
- 🎨 **多種輸出格式** - 文字、Markdown、JSON、程式碼
- 📋 **剪貼簿整合** - 直接從剪貼簿提取
- 🚀 **批次處理** - 一次處理多張圖片

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **多引擎 OCR** | 支援 Tesseract、EasyOCR、RapidOCR 後端 |
| 🧠 **程式碼偵測** | 自動偵測 Python、JS、Go、Rust、Java、C++、SQL 等 |
| 📝 **格式保留** | 保留縮排和程式碼結構 |
| 📊 **TUI 儀表板** | 互動式終端介面，操作簡便 |
| 📦 **批次模式** | 處理整個截圖目錄 |
| 🔐 **隱私優先** | 所有處理均在本地完成，無需雲端 |

### 🚀 快速開始

#### 環境需求
- Python 3.8+
- （選用）Tesseract OCR 以獲得更高精確度

#### 安裝

```bash
# 基礎安裝（零外部依賴）
pip install snaptext-cli

# 安裝 Tesseract 支援
pip install snaptext-cli[tesseract]

# 安裝所有 OCR 引擎
pip install snaptext-cli[all]
```

#### 使用方法

```bash
# 從截圖提取文字
snaptext extract screenshot.png

# 提取並輸出為 Markdown
snaptext extract screenshot.png --format markdown --output result.md

# 提取並複製到剪貼簿
snaptext extract screenshot.png --copy

# 從剪貼簿提取
snaptext clipboard

# 批次處理目錄
snaptext batch ./screenshots/ --output ./results/

# 列出可用的 OCR 引擎
snaptext engines

# 啟動 TUI 儀表板
snaptext tui
```

### 📖 詳細使用指南

#### 輸出格式

| 格式 | 描述 | 使用場景 |
|------|------|----------|
| `text` | 純文字輸出 | 快速複製貼上 |
| `markdown` | Markdown 格式 | 文件編寫 |
| `json` | 結構化 JSON 資料 | API 整合 |
| `code` | 語法高亮程式碼 | 程式碼提取 |

#### 支援的語言

- 🇺🇸 英語 (en)
- 🇨🇳 簡體中文 (zh-CN)
- 🇹🇼 繁體中文 (zh-TW)
- 🇯🇵 日語 (ja)
- 🇰🇷 韓語 (ko)

#### 程式語言偵測

自動偵測並格式化：
- 🐍 Python
- 📜 JavaScript / TypeScript
- ☕ Java
- 🐹 Go
- 🦀 Rust
- ⚙️ C / C++
- 🐚 Bash / Shell
- 🗃️ SQL

### 💡 設計思路

**為什麼要開發 SnapText-CLI？**

作為開發者，我們經常遇到需要從截圖中提取文字的場景：
- 終端截圖中的錯誤訊息
- 文件圖片中的程式碼片段
- PDF 或影片中無法複製的文字

現有工具要麼依賴 GUI，要麼需要雲端服務，要麼缺乏程式碼感知能力。SnapText-CLI 填補了這一空白：
- **終端優先設計** - 融入你的工作流程
- **隱私優先** - 所有處理均在本地執行
- **程式碼感知** - 理解程式語法

### 📦 打包與部署

```bash
# 複製儲存庫
git clone https://github.com/gitstq/SnapText-CLI.git
cd SnapText-CLI

# 安裝開發相依套件
pip install -e ".[dev]"

# 執行測試
pytest tests/ -v

# 建置套件
python -m build

# 建置可執行檔（需要 PyInstaller）
pyinstaller snaptext/cli.py --name snaptext --onefile
```

### 🤝 貢獻指南

歡迎參與貢獻！請遵循以下步驟：

1. Fork 本儲存庫
2. 建立功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交變更 (`git commit -m 'feat: 新增某個功能'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 提交 Pull Request

### 📄 開源授權

本專案採用 MIT 授權條款開源 - 詳見 [LICENSE](LICENSE) 檔案。

---

<p align="center">
  Made with ❤️ by SnapText Team
</p>
