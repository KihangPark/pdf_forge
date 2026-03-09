# PDF Forge 📄

드래그 앤 드롭을 지원하는 직관적인 PDF 유틸리티 도구입니다. 깔끔한 인터페이스를 통해 여러 PDF 문서를 손쉽게 병합, 재정렬 및 압축할 수 있습니다.

[日本語](README_ja.md) | [English](README.md) | [한국어](README_ko.md)

## 🌟 주요 기능 (Features)

- **드래그 앤 드롭 통합**: 파일 탐색기에서 직접 PDF를 추가하여 즉시 작업을 시작할 수 있습니다.
- **시각적 재정렬**: 간단한 UI 컨트롤을 사용하여 파일 결합 순서를 자유롭게 조정할 수 있습니다.
- **병합 및 내보내기**: 품질 저하 없이 여러 PDF를 하나의 문서로 매끄럽게 통합합니다.
- **파일 압축**: 이메일 전송이나 웹 공유에 최적화된 크기로 PDF 용량을 줄일 수 있습니다.
- **가볍고 빠름**: Python 표준 라이브러리 기반으로 설계되어 부드럽고 빠른 실행 속도를 제공합니다.

## 🏗️ 아키텍처 (Architecture)

문서 처리 중에도 인터페이스가 멈추지 않도록 비동기 작업자 스레드를 사용하여 백그라운드에서 작업을 수행합니다.

```mermaid
graph TD
    UI[UI 스레드] -->|이벤트| Q(작업 큐)
    Q -->|처리| W[작업자 스레드]
    W -->|병합| R1[병합 엔진]
    W -->|압축| R2[압축 엔진]
    R1 -->|결과 알림| UI
    R2 -->|결과 알림| UI
```

## 🛠️ 설치 및 설정 (Installation & Setup)

### 1. 사전 준비
- **Python 3.9+**: [다운로드 바로가기](https://www.python.org/downloads/)

### 2. 설치 가이드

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

### 💡 고품질 압축 안내 (선택 사항)
해상도를 최적화하는 고급 압축 프리셋(Screen/eBook/Printer)을 사용하려면 **Ghostscript**를 설치하십시오:
- **Windows**: [Windows용 gs9.x](https://ghostscript.com/releases/gsdnld.html)
- **Linux**: `sudo apt install ghostscript`
- *참고: Ghostscript가 감지되지 않으면 자동으로 표준 무손실 압축이 사용됩니다.*

## 📦 디렉토리 구조 (Directory Structure)

```text
.
├── assets/          # 샘플 파일 및 미디어
├── docs/            # 추가 문서
├── scripts/         # 유틸리티 스크립트
├── src/             # 소스 코드
│   └── pdf_forge.py
├── test_env/        # 로컬 가상 환경
├── run.sh           # 실행 스크립트 (Linux/macOS)
├── run.bat          # 실행 스크립트 (Windows)
└── requirements.txt # 의존성 리스트
```
