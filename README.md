# PDF Forge 📄

Efficient, drag-and-drop enabled PDF utility tool. Merge, reorder, and compress PDF documents through a clean, intuitive interface.

[日本語](README_ja.md) | [English](README.md) | [한국어](README_ko.md)

## 🌟 Features

- **Drag & Drop Integration**: Instantly add multiple PDFs directly from your file browser.
- **Visual Reordering**: Easily organize file sequences with simple UI controls.
- **Merge & Export**: Combine multiple PDFs into a single document without quality loss.
- **Compression**: Optimize file sizes for easier sharing via email or web.
- **Lightweight & Fast**: Built with Python and minimal dependencies for a smooth experience.

## 🏗️ Architecture

The application uses asynchronous worker threads to ensure the UI remains responsive during document processing.

```mermaid
graph TD
    UI[UI Thread] -->|Events| Q(Task Queue)
    Q -->|Process| W[Worker Thread]
    W -->|Merge| R1[Merging Engine]
    W -->|Compress| R2[Compression Engine]
    R1 -->|Results| UI
    R2 -->|Results| UI
```

## 🛠️ Installation & Setup

### 1. Prerequisites
- **Python 3.9+**: [Download here](https://www.python.org/downloads/)

### 2. Setup Guide

#### 🐧 Linux / macOS
```bash
git clone <repo-url> pdf_forge
cd pdf_forge
python3 -m venv test_env
source test_env/bin/activate
pip install -r requirements.txt
./run.sh
```

#### 🪟 Windows
```powershell
git clone <repo-url> pdf_forge
cd pdf_forge
python -m venv test_env
.\test_env\Scripts\activate
pip install -r requirements.txt
.\run.bat
```

### 💡 High-Quality Compression (Optional)
For advanced image-resampling presets (Screen/eBook/Printer), install **Ghostscript**:
- **Windows**: [gs9.x for Windows](https://ghostscript.com/releases/gsdnld.html)
- **Linux**: `sudo apt install ghostscript`
- *Note: If not found, PDF Forge automatically falls back to native lossless compression.*

## 📦 Directory Structure

```text
.
├── assets/          # Sample files and media
├── docs/            # Additional documentation
├── scripts/         # Utility scripts (e.g., demo capture tool)
├── src/             # Source code
│   └── pdf_forge.py
├── test_env/        # Local virtual environment (ignored in VC)
├── run.sh           # Launch script (Linux/macOS)
├── run.bat          # Launch script (Windows)
└── requirements.txt # Dependency manifest
```
