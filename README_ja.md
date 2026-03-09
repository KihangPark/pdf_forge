# PDF Forge 📄

直感的な操作でPDFの結合、並べ替え、圧縮が行えるドラッグ＆ドロップ対応のユーティリティツールです。クリーンなインターフェースを通じて、複数のドキュメントを効率的に管理できます。

[日本語](README_ja.md) | [English](README.md) | [한국어](README_ko.md)

## 🌟 主な機能 (Features)

- **ドラッグ＆ドロップ連携**: ファイルブラウザから直接PDFを追加し、即座に作業を開始できます。
- **視覚的な並べ替え**: UI上のボタン操作で、結合するファイルの順番を簡単に整理できます。
- **結合と書き出し**: 画質を維持したまま、複数のPDFを一つのファイルにシームレスに結合します。
- **ファイル圧縮**: メール送信やウェブ共有に最適なサイズにPDFを最適化します。
- **軽量かつ高速**: Pythonの標準的なライブラリを活用し、軽快な動作を実現しています。

## 🏗️ アーキテクチャ (Architecture)

ドキュメントの処理中にUIがフリーズしないよう、非同期のワーカースレッドを使用してバックグラウンドで処理を行います。

```mermaid
graph TD
    UI[UIスレッド] -->|イベント| Q(タスクキュー)
    Q -->|処理開始| W[ワーカースレッド]
    W -->|結合処理| R1[マージエンジン]
    W -->|圧縮処理| R2[圧縮エンジン]
    R1 -->|完了通知| UI
    R2 -->|完了通知| UI
```

## 🛠️ インストールとセットアップ (Installation & Setup)

### 1. 前提条件
- **Python 3.9+**: [ダウンロードはこちら](https://www.python.org/downloads/)

### 2. セットアップガイド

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

### 💡 高品質な圧縮について (任意)
解像度を最適化する高度な圧縮プリセット（Screen/eBook/Printer）を利用したい場合は、**Ghostscript** をインストールしてください：
- **Windows**: [gs9.x for Windows](https://ghostscript.com/releases/gsdnld.html)
- **Linux**: `sudo apt install ghostscript`
- *注: Ghostscript が未検出の場合、自動的に標準のロスレス圧縮が使用されます。*

## 📦 ディレクトリ構成 (Directory Structure)

```text
.
├── assets/          # サンプルファイルとメディア
├── docs/            # 追加ドキュメント
├── scripts/         # ユーティリティスクリプト
├── src/             # ソースコード
│   └── pdf_forge.py
├── test_env/        # ローカルの仮想環境
├── run.sh           # 起動スクリプト (Linux/macOS)
├── run.bat          # 起動スクリプト (Windows)
└── requirements.txt # 依存関係リスト
```
