# ePlus AI Toolkit — 한국어

<!-- Source README.md git-blob: 9b187dc0004800a081d742991759567a6a0e8dcf -->

[English](README.md) · [Tiếng Việt](README.vi.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · **한국어** · [Español](README.es.md) · [Français](README.fr.md) · [Bahasa Indonesia](README.id.md) · [Filipino](README.fil.md) · [Русский](README.ru.md)

> **원본 문서:** [영어 README](README.md). 한국어로 쉽게 읽을 수 있도록 설명을 다듬었으며, 명령어와 기술적 조건, 안전 경고는 원본에 맞추었습니다. 설명과 실제 동작이 다를 경우 소스 코드와 영어 문서를 확인하세요.

**ePlus AI Toolkit**은 Android 기기의 Google One과 Google Play에 표시되는 Google AI Pro 혜택을 확인하는 도구입니다. **Windows**에서는 PowerShell로, **macOS**와 **Linux**에서는 Terminal(zsh/bash)로 실행합니다. Textual 화면과 명령줄 방식은 모두 Python·ADB·Frida 기반의 동일한 실행 엔진을 사용합니다.

![ePlus AI Toolkit 화면](images/terminal-ui-overview.png)

*CI에서 생성한 최신 화면입니다. [전체 터미널 미리보기](https://github.com/hoangsvit/google-ai/pull/123#issuecomment-7405691121). 계정, 혜택, 결제 결과는 모두 모의 데이터이며 실제 결제는 수행하지 않았습니다.*

> [!CAUTION]
> **비공식 도구이며 실제 요금이 청구될 수 있습니다.** 대시보드의 Step 2–4에서는 Google Play 결제 화면이 열리며 사용자가 직접 확인합니다. 기존 Pro CLI의 Step 2–5는 확인 절차를 거친 뒤 **Subscribe**를 자동으로 누를 수 있습니다. Google Play에서 계정, 오늘 결제할 금액, 갱신 요금과 날짜를 확인하세요. 혜택 목록이나 결제 메시지만으로 구독을 확인할 수 없습니다.

> [!NOTE]
> **총 초기 비용 — 세금 포함 US$3.08까지 낮아질 수 있습니다.** 유지관리자에 따르면 이후 구독 변경에 추가 요금이 발생하지 않는다면 전체 절차의 초기 비용은 **US$3.08**에 그칠 수 있습니다. 초기 **30 GB + Gmail Professional Add-on** 구독 내역은 월 US$0.89 + US$2.00, 주 판매세 US$0.14 및 지방 판매세 US$0.05로 초기 요금제의 합계는 **월 US$3.08**입니다. 이는 실제 구독 요금이며 카드 확인용 승인 보류나 Google AI Ultra의 갱신 요금이 아닙니다. 영수증은 초기 요금제만 보여 주며 이후 변경 비용이나 성공 여부를 증명하지 않습니다. 세금, 자격, 추가 요금, 갱신 요금은 다를 수 있습니다. 확정 전 매번 Google Play 결제 화면을 확인하세요. 지속적인 이용이나 환불은 보장되지 않습니다.

## 면책 고지

이 프로젝트는 Google, Google One, Google Play, NetEase, MuMuPlayer와 **제휴·후원·승인 관계가 없는 독립 비공식 도구**입니다. 소프트웨어는 **있는 그대로** 제공되며 프로모션 자격, 결제 결과, 에뮬레이터 호환성을 보장하지 않습니다. 본인이 소유하거나 사용 권한이 있는 장치 및 계정에서만 사용하고, 법률과 플랫폼 약관을 준수하세요. [전체 면책 고지(영어)](DISCLAIMER.md)와 [보안 안내](SECURITY.md)를 참고하세요.

## 1. 사용 전 준비

**사용하는 운영체제에 맞춰 준비하세요.** macOS에서는 PowerShell을 설치할 필요가 없습니다.

| 항목 | Windows | macOS | Linux |
| --- | --- | --- | --- |
| 터미널 | **PowerShell 5.1 이상** | 기본 **Terminal**(zsh/bash) | **Terminal (sh/bash)**, PowerShell 불필요 |
| Python | **3.10 이상**(`python` 명령어) | **3.10 이상**(`python3`). 실행 시 로컬 `.venv` 생성 | **3.10 이상**(`python3`), `.venv` 생성 |
| Git | Git for Windows | Xcode Command Line Tools 또는 Homebrew | 패키지 관리자로 Git 설치 |
| Android 환경 | 루팅 및 ADB를 활성화한 기기나 에뮬레이터. **Windows용 MuMuPlayer** 사용 절차 지원 | 루팅된 Android 기기 또는 호환 에뮬레이터. **Mac용 MuMuPlayer Pro**는 Apple Silicon 기종용이며 Intel Mac에서는 사용할 수 없음 | 루팅한 Android 휴대전화를 USB로 연결, ADB 승인 기기 한 대 |
| Android 앱 | 확인할 계정으로 로그인한 Google Play Store 및 Google One | 연결할 Android 기기에 같은 앱 필요 | 휴대전화에 Google Play Store와 Google One 필요 |
| ADB | 필요한 경우 Android SDK Platform-Tools 검색·다운로드 가능 | 별도로 설치(예: `brew install android-platform-tools`). `adb devices`로 확인 | Platform-Tools 별도 설치, `PATH` 또는 `ADB_PATH` |
| Frida | **16.5.9**. Windows 설정 도구가 준비할 수 있음 | 로컬 `.venv`에 **16.5.9** 설치. Android 기기와의 호환성 확인 필요 | **16.5.9**, Android 16 이상 차단 |
| 실행 | `.\run-all.ps1` | `sh run-macos.sh` 또는 `ePlus-AI-Toolkit.command` | `sh run-linux.sh` |

두 운영체제 모두 사용할 권한이 있고 올바르게 설정된 Android 환경이 필요합니다. macOS용 코드에는 Steps 0–4가 포함되어 있지만, **실제 Mac/MuMu 환경에서 결제가 정상 동작하는지는 검증되지 않았습니다**. [Windows 안내](docs/INSTALLATION.md)와 [macOS 안내](docs/MACOS-PREVIEW.md)를 함께 확인하세요.

### Windows 요구 사항

- **PowerShell 5.1 이상**과 **Python 3.10 이상**이 설치된 Windows.
- 별도로 설치한 MuMuPlayer. Android 인스턴스에서 루팅과 ADB 디버깅을 켜야 합니다.
- 확인할 Google 계정으로 로그인한 Google Play Store와 Google One.
- 연결 가능한 ADB 및 호환되는 **Frida 16.5.9**. 도구가 설정을 도울 수 있지만 **MuMuPlayer 자체를 설치하지는 않습니다**.

### 1단계 — MuMuPlayer 설치

[MuMuPlayer 공식 웹사이트(NetEase)](https://www.mumuplayer.com/download/)에서 Windows 버전을 내려받으세요. 출처가 불분명한 다운로드 사이트는 사용하지 않는 것이 좋습니다.

에뮬레이터를 실행한 뒤 루팅과 ADB 디버깅을 활성화합니다. Google Play Store와 Google One을 사용할 수 있는지 확인하고, 혜택을 조회할 Google 계정으로 로그인하세요.

그림과 함께 설명한 [GitHub Wiki 설치 가이드](https://github.com/hoangsvit/google-ai/wiki/Install)도 참고할 수 있습니다.

## 2. 설치 및 실행

PowerShell에서 실행:

```powershell
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
.\run-all.ps1
```

이미 저장소를 다운로드했다면:

```powershell
git fetch origin
git switch main
git pull --ff-only origin main
.\run-all.ps1
```

**인자 없이 실행**하면 Textual 대시보드가 열리고 결제는 자동으로 시작되지 않습니다. 필요한 경우 Textual, ADB, Frida를 준비합니다. 일반적으로 `setup_env.py`를 미리 실행할 필요가 없습니다. 초기 준비 과정은 에뮬레이터, 프록시 또는 네트워크 설정을 변경할 수 있습니다.

ADB가 PATH에 있다면 연결 확인:

```powershell
adb devices
```

장치 상태가 `device`여야 하며 `offline`이나 `unauthorized`이면 안 됩니다. 문제 해결은 [상세 가이드](docs/DETAILED-GUIDE.md)를 참고하세요.

### 최신 버전이 작동하지 않으면 기존 릴리스 사용

최신 소스 코드 실행 중 오류가 발생한다면 [GitHub Releases](https://github.com/hoangsvit/google-ai/releases)에서 **공개된 릴리스 버전**을 사용해 볼 수 있습니다. 릴리스 노트를 확인하고 Windows용 첨부 파일이 있는 경우 해당 파일을 받으세요. GitHub에서 자동 제공하는 **Source code (zip)**만 있다면 ZIP을 다운로드하고 압축을 푼 다음, 해당 폴더에서 PowerShell을 열어 실행하세요.

```powershell
.\run-all.ps1
```

**Source code (zip)은 미리 빌드된 `.exe`나 설치 프로그램이 아닙니다.** 기존 소스 폴더를 덮어쓰지 말고 **별도 폴더**에 보관하세요. 이전 릴리스에는 최신 버그 수정이 빠져 있을 수 있습니다. Windows, Python, MuMuPlayer, ADB/Frida와 결제 관련 주의사항은 여전히 필요합니다. 문제가 계속되면 [문제 해결 가이드](docs/DETAILED-GUIDE.md) 또는 [Issues](https://github.com/hoangsvit/google-ai/issues)를 확인하세요.

## macOS — 설치 및 실행

macOS에서는 **Git**, **Python 3.10+**, **Android SDK Platform-Tools (ADB)**를 설치하세요(Homebrew: `brew install android-platform-tools`). Google Play Store/Google One이 있는 루팅 Android 기기 또는 호환 에뮬레이터가 필요합니다. Mac용 **MuMuPlayer Pro는 Apple Silicon 지원**, Intel Mac은 다른 Android 환경이 필요합니다.

**Terminal**에서 실행:

```sh
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
adb devices
sh run-macos.sh
```

`sh run-macos.sh`는 **0–4단계**가 포함된 Textual 대시보드를 엽니다. `--check`는 환경을 확인하며 설정을 바꿀 수 있고, `--list`는 혜택 조회만 수행합니다. `--step 2`는 화면에서 단계를 선택할 뿐 **자동 결제하지 않습니다**. 2–4단계는 실제 요금이 발생할 수 있어 단계별 승인이 필요합니다. **실제 Mac/MuMu에서 결제는 아직 검증되지 않았습니다.** [Mac 상세 안내](docs/MACOS-PREVIEW.md)를 참고하세요.

## Linux — 설치 및 실행

Ubuntu x86_64에서 Git, `venv`와 `pip`를 사용할 수 있는 Python 3.10 이상, Android SDK Platform-Tools를 설치하세요. `adb`를 `PATH`에 추가하거나 `ADB_PATH`로 실행 파일을 지정합니다. Google Play 스토어와 Google One이 설치된 루팅 Android 휴대전화를 USB로 연결하세요. USB 디버깅을 켜고 휴대전화의 잠금을 해제한 후 연결을 승인합니다. ADB에 상태가 `device`인 기기가 한 대만 표시되는지 확인하세요.

```sh
git clone --branch main --single-branch https://github.com/hoangsvit/google-ai.git
cd google-ai
"${ADB_PATH:-adb}" devices
sh run-linux.sh
```

**`main` 브랜치 사용:** Linux 기능이 병합된 후 위 명령으로 `main`을 직접 복제하세요. 개발 브랜치나 PR 브랜치로 전환할 필요가 없습니다.

`run-linux.sh`가 포함된 버전을 사용하세요. 실행 스크립트는 대시보드를 열고 지정된 버전의 Textual과 Frida 16.5.9를 로컬 `.venv`에 설치합니다. Ubuntu에서 가상 환경을 만들 수 없다면 `python3-venv` 또는 사용 중인 Python 버전에 맞는 venv 패키지를 설치하세요.

- `sh run-linux.sh --check`는 Step 0을 실행하며 Android, Frida 또는 네트워크 설정을 변경할 수 있습니다.
- `sh run-linux.sh --list`는 Step 1을 실행해 결제 요청 없이 혜택을 조회합니다. 이 과정에서 Android 환경 설정이 이루어질 수 있습니다.
- `sh run-linux.sh --step 3`은 Step 3이 선택된 고급 설정을 엽니다. `sh run-linux.sh --sequence`는 Step 2부터 시작하는 안내 설정을 엽니다. 두 명령 모두 단계를 자동으로 실행하지 않습니다.

**Android 16 이상:** 고정 버전인 Frida 16.5.9는 Android 16을 지원하지 않으므로 Linux 실행 스크립트는 기기를 설정하기 전에 중단됩니다. **Diagnose Android connection**으로 USB 연결은 확인할 수 있습니다.

**Steps 2–4에서는 Google Play에 실제 요금이 발생할 수 있습니다.** 각 단계에서 개별 승인과 활성 Play 계정 확인, 일치하는 혜택이 필요합니다. 다음 단계로 넘어가기 전에 Google Play에서 구독과 갱신일을 확인하세요. Linux 결제는 모의 테스트로 검증하며, 실기기 전체 검증은 아직 완료되지 않았습니다. [Linux 설치, USB 문제 해결 및 검증](docs/LINUX.md).

## 3. 대시보드 사용법

단계가 실행되는 동안에는 **Check Device & Offers**, **Run**, 실행 모드와 단계 선택을 잠가 다른 작업이 동시에 시작되지 않도록 합니다. Step 0은 컴퓨터의 설정을 변경할 수 있습니다. Step 1은 결제를 시작하지 않지만 사전 준비 과정에서 ADB/Frida 설정이 바뀔 수 있습니다. 다음 단계로 진행하기 전에 반드시 Google Play에서 결과를 확인하세요. **Stop이나 Exit를 눌러도 이미 제출한 결제는 취소되지 않습니다.**

**Check Device & Offers**는 **Step 1 — Available offers**를 실행하여 프로모션을 조회합니다. **구독 결제를 시작하지 않습니다**. **Live Status**와 **Debug**에서 진행 상황을 확인하세요. 30초 동안 로그가 없다는 경고는 반드시 프로그램이 멈췄다는 뜻이 아닙니다.

대시보드의 **Check Device & Offers**는 `g1.30gb`, `g1.workspace_addon`, `g1.ai.pro`를 읽기 전용으로 한 번 조회합니다. Google Play에서 반환된 단일 가격 단계의 유료 월간 요금제가 표시됩니다. 목록을 스크롤하여 확인하세요. 취소하려면 **Stop check** 또는 Exit를 사용하세요. 목록에 표시된 요금제가 자격을 입증하거나 결제를 승인하지는 않습니다. [SKU 조회](docs/SKU-EXPLORER.md)를 참고하세요.

화면이 대기 중일 때 도구는 기존 ADB 연결을 약 5초마다 확인합니다. ADB나 Android 기기를 찾지 못하면 팝업으로 조치 방법을 알려 줍니다. 이후에도 자동으로 확인하고 기기 상태를 갱신하지만, 다시 연결된 것만으로 결제 단계가 열리지는 않습니다. 단계가 실행 중이거나 다른 대화상자가 열려 있으면 모니터링을 잠시 멈춥니다. 백그라운드에서 기기를 설치하거나 연결하지 않으며, `adb devices` 실행 시 PC의 로컬 ADB 서버가 시작될 수 있습니다.

Windows에서 **Check Device & Offers**를 실행하면 ADB를 찾고, 필요한 경우 공식 Android SDK Platform-Tools 다운로드를 시도합니다. 다운로드나 설치가 실패할 수 있으므로 오류가 나면 **Debug**를 확인하세요. macOS에서는 Mac 안내에 따라 Platform-Tools를 설치합니다. MuMu는 별도로 설치하고 실행한 뒤 root와 ADB 디버깅을 켜고 Google Play와 Google One에 로그인해야 합니다.

### 플랜 선택: Ultra와 Pro

대시보드에는 **Settings**, **Ultra**, **Pro** 탭이 있습니다. **Ultra**의 기본 화면은 드롭다운(`Ultra 30 TB · g1.ai.pro` 또는 `Ultra 20 TB · g1.20tb.v2`)과 **Run this step**을 이용한 원샷 묶음 결제를 제공하며, **Legacy steps  +**를 펼치면 기존의 보호된 3단계 Plan A 흐름을 사용할 수 있습니다([Ultra 원샷 묶음 결제 안내](docs/ultra-bundle-checkout.md)). **Pro** 탭(**Scan and review Pro offers**)은 `$0` Pro 체험 혜택을 스캔해 선택 화면을 표시하며, Continue는 Android 결제 화면 열기를 요청하지만 성공은 보장되지 않습니다.

> [!WARNING]
> **Antigravity 호환성 경고:** 15개월 Pro 체험판(`g1.2tb.ai.15months_eft`)에서 고급 Antigravity 모델 접근이 제한될 수 있다는 커뮤니티 보고가 있습니다. Google은 이 SKU의 특정 제한을 확인하지 않았습니다. 다른 체험판도 호환성이 보장되지 않으므로 Google 공식 서비스에서 혜택을 확인하세요.

**Ultra**(기본 원샷 흐름)에서 `Ultra 30 TB · g1.ai.pro` 또는 `Ultra 20 TB · g1.20tb.v2`를 선택하고 **Run this step**을 누르면 활성 Google Play 계정을 확인한 뒤 17개의 Pro 체험 후보와 선택한 Ultra SKU(15개월·18개월 제외)를 조회합니다. 첫 단계 `$0` 체험은 기간이 짧은 순으로 정렬되고 유료 월간 Ultra가 마지막에 추가되어 검토 대화상자에 표시되며, **Continue**를 누르면 단일 Google Play 결제 화면이 열립니다(버튼은 **Opening...** 표시). **Pro**에서는 **Scan and review Pro offers** 옆의 **Run this step**을 선택해 검색한 뒤 **All Offers**(기본값), **Exclude 15-Month Offer**, 또는 **Custom Selection**을 선택하세요. 필터는 검토할 항목을 변경합니다. 선택 동작은 오프라인 테스트에서 검증되었으며 실제 Android 결제는 검증되지 않았습니다. 표시된 혜택이 자격을 보장하지 않습니다. **Continue**에서 공식 서비스의 자격에 맞는 혜택을 확인하고 구독하세요.

상태는 **Ready**에서 **Scanning**, **Review**로 바뀝니다. Continue는 Android에서 결제 화면 열기를 요청하지만 성공을 보장하지 않습니다. 검색 또는 결제 시작 실패 시 **Failed**, 성공했지만 혜택이 없으면 **Completed**가 표시됩니다. Cancel 또는 Esc를 누르면 취소하고 **Ready**로 돌아가며 결제는 시작되지 않습니다. 선택 항목이 없으면 Continue가 비활성화됩니다. Completed는 검색에 성공했지만 혜택이 없거나 결제 화면이 열렸다고 보고된 경우를 뜻합니다. 어느 경우도 구독 활성화를 확인하지 않습니다. 결과가 불명확하면 재시도 전에 Google Play를 확인하세요.

| | **Ultra** | **Pro** |
|---|---|---|
| 대시보드 탭 | **Ultra**: 기본 원샷 묶음(`30 TB` `g1.ai.pro` / `20 TB` `g1.20tb.v2`) + **Legacy steps  +**(CLI와 기록에서는 Step 2–4) | **Pro**: 한 단계, **Run this step** |
| 기능 | `$0` Pro 체험 + 선택한 유료 Ultra를 마지막에 묶어 결제 요청; **Legacy steps  +**는 **30 GB + Gmail Add-on**에서 **Ultra**로 바꾼 뒤 **30 GB** 제거 | Pro 체험 혜택 정보를 검색하고 선택 화면 표시 |
| 필요한 금액 | 실제 구독 요금이 청구됩니다. 원샷 묶음은 당일 월간 Ultra 금액이 청구될 수 있으며, 문서에 기록된 Plan A 초기 묶음은 US$3.08입니다(상단 참조) | 가격과 카드 확인 요건은 Google이 결정합니다. 공식 결제 화면을 확인하세요 |
| 결제 전 | 결제마다 항목·금액·경고가 포함된 별도 승인 대화상자 표시 | 검색 결과와 Continue 및 Cancel을 표시; Android의 Google One과 Google Pay가 종료될 수 있습니다 |
| 최종 확인 | Google Play에서 직접 확인합니다 | Continue는 Android 결제 화면 열기를 요청합니다. 확인 전에 실제 조건을 검토하세요. 도구는 구독을 자동으로 확인하지 않습니다 |
| 계정 | 활성 Play 계정을 읽습니다; Plan A Step 3–4는 일치하는 이전 구매 내역 필요 | 자격은 Google이 결정합니다 |
| 갱신 | Google Play 정책에 따릅니다 | Google One / Google Play에서 조건을 확인하세요 |
| 결과 | Google Play에서 확인하세요 | Google One 또는 Google Play 구독에서 확인하세요. 자격은 보장되지 않습니다 |

어느 탭도 자격, 무료 구독, 환불을 보장하지 않습니다. 원샷 Ultra 묶음과 Pro 절차는 실제 Windows·macOS·Linux 기기나 실제 Google Play에서 아직 검증되지 않았습니다.

**Settings**에서는 기기와 혜택을, **Pro**에서는 혜택 정보를 확인할 수 있습니다. **Ultra** 진행 줄은 현재 실행 중인 단계를 강조하며, 사용자가 Google Play에서 결과를 확인한 뒤 **Verified**를 표시합니다. 도구 이름 옆에는 설치된 릴리스의 버전 또는 짧은 커밋 ID가 표시됩니다. 버전 번호는 [GitHub 릴리스 목록](https://github.com/hoangsvit/google-ai/releases)과 비교할 수 있습니다. 상단에는 현지 날짜와 시간, UTC 오프셋도 표시됩니다. 하단 왼쪽에는 **Debug**, **Run**, **Quit**가 있습니다. 오른쪽의 **Support**에는 텔레그램 공지 채널인 **Announcements**와 대화방인 **Group Chat** 링크가 있습니다. 시작 시 **Settings**에서 Git 작업 복사본은 GitHub의 `main` 브랜치와, 릴리스 ZIP은 최신 안정 버전과 비교합니다. 업데이트가 있거나 브랜치 이력이 갈라졌을 때 알려 주며 로컬 파일은 변경하지 않습니다. 태그가 붙은 릴리스는 정확한 버전을 표시합니다. 릴리스 이후 `main`의 커밋은 직전 안정 버전에 커밋 ID를 덧붙이고, 다른 태그 없는 작업 복사본은 `dev-` 접두사를 사용합니다.

**Ultra** 탭에서는 기본적으로 드롭다운에서 `Ultra 30 TB · g1.ai.pro` 또는 `Ultra 20 TB · g1.20tb.v2`를 선택한 뒤 **Run this step**을 눌러 원샷 묶음 결제를 진행합니다([Ultra 원샷 묶음 결제 안내](docs/ultra-bundle-checkout.md)). 기존 3단계 Plan A를 쓰려면 **Legacy steps  +**를 펼쳐 Step 1, 2, 3 중 하나(명령줄과 기록에서는 Step 2–4)를 선택한 뒤 **Run this step**을 누르세요. **Check Device & Offers**는 선택 사항입니다. 확인 창에는 활성 Play 계정이 표시됩니다. 다른 계정을 지정하려면 **Choose account**를 사용하세요. 도구는 결제 화면을 열기 전에 기기, 활성 Play 계정, 혜택을 확인합니다.

Step 2, 3, 4는 개별적으로 실행할 수 있습니다. Step 3을 실행하려면 선택한 Play 계정에 **30 GB + Gmail 부가 기능** 구매 내역이 있어야 합니다. Step 4에는 **30 GB + Ultra** 구매가 필요하며, 30 GB 제거는 갱신일에 적용될 수 있습니다. 도구 밖에서 구입한 상품도 선택한 계정의 Google Play 구매 기록과 일치하면 사용할 수 있습니다.

**Due today**, **Upcoming charges**, 적용 날짜를 각각 확인하세요. Google Play에서 직접 확인한 뒤 **Check subscription**을 눌러 결과를 확인합니다. 결제가 보류 중이라면 다시 시도하기 전에 주문 상태를 확인하세요.

**Ultra** 모드:

**Run this step**은 선택한 단계만 실행합니다. 실행 명령에서 안내 모드로 대시보드를 열면 **Start sequence**가 선택한 Ultra 단계에서 연속 실행을 시작합니다.

| Step | 기능 | 위험 |
| --- | --- | --- |
| **0 — Environment** | Android / ADB / Frida 점검과 준비 | 결제 없음. 환경 설정은 변경될 수 있음 |
| **1 — Available offers** | Google Play 프로모션 조회 | 결제 없음. 사전 점검 중 환경 변경 가능 |
| **2 — Initial** | 30 GB 및 Gmail 부가 기능을 구독합니다. | **실제 결제 가능** |
| **3 — Add Ultra** | 30 GB를 유지하며 Gmail 부가 기능을 Ultra로 바꿉니다. | **실제 결제 가능** |
| **4 — Strip base** | 30 GB를 제거하고 Ultra를 유지합니다. | **실제 결제 가능** |

TUI에서 **각 결제 단계는 별도 승인이 필요합니다**. 도구가 결제 제출을 시도했다고 표시해도 [Google Play 구독 관리](https://play.google.com/store/account/subscriptions)에서 실제 구독, 요금과 갱신일을 확인하세요. 직접 변경 사항을 확인한 경우에만 **Verified in Google Play → Next**를 선택하세요. 도구는 구독 성공을 독립적으로 증명할 수 없습니다.

**중지/종료:** Step 0–1에서는 **Stop check**가 로컬 검사를 종료하도록 요청합니다. Ultra/Pro 읽기 전용 스캔 중에는 **Stop scan**으로 스캔 프로세스를 즉시 중단할 수 있습니다(**Ultra**에서는 플랜 행의 **Run this step** 자리에 나타나며 다른 탭으로 이동하면 **Live Status**에 표시되고, **Pro**에서는 **Live Status**에 표시됩니다). 검토 승인 후 결제를 여는 중에는 버튼이 **Opening...**으로 표시되며 중단할 수 없습니다. Step 2–4의 **Stop after this step**은 이후 단계를 막을 뿐 **진행 중인 결제를 강제 종료하지 않습니다**. Ultra/Pro 결제 열기나 Step 2–4 중 **Q / Exit**는 현재 단계 종료 후 종료합니다. **D**는 기술 로그, **R**은 선택한 모드 실행입니다.

### 기기 정보, 계정 및 기록

Device 카드에는 확인된 Android 버전, SDK, ABI 및 ADB 연결 정보가 표시됩니다. 마우스를 올리면 전체 정보를 볼 수 있습니다. Account 옆의 **Choose account**는 Android에 로그인된 계정을 나열합니다. Play Store와 Google One에서 원하는 계정을 선택한 뒤 선택한 단계를 다시 시도하세요. Play Store가 현재 사용 중인 프로필의 이메일을 명시하면 그 정보로 계정을 구분합니다.

**Live Status**에는 진행 상황과 경과 시간이 표시됩니다. **Debug**는 로그를 열고, **Run this step**은 선택한 단계를 실행합니다.

Windows에서 사용할 MuMu 인스턴스만 ADB로 연결한 뒤 **Choose account**를 열고 **Remove account in Android**를 누르세요. Android 설정에서 계정을 선택하고 **계정 삭제**를 확인하면 해당 인스턴스에서 계정과 동기화된 데이터가 삭제됩니다. 구독은 Google Play에서 별도로 관리합니다. 대시보드로 돌아와 **Done managing**을 누른 뒤 사용할 계정으로 Step 1을 실행하세요. PowerShell을 사용하려면 실행 중인 단계가 끝난 뒤 대시보드를 닫고 `adb devices`에서 확인한 일련번호를 지정해 `.\run-all.ps1 -ManageAndroidAccounts -Serial <exact-adb-serial>`를 실행하세요.

**Activity history**는 시작, 결과와 **Verified in Google Play → Next** 동작을 `logs/stage-history/`에 저장합니다. 시작 시 최근 기록이 표시되며, 계정을 선택하면 해당 기록이 열립니다. **↺**는 시도한 단계입니다. 구독 변경 결과는 Google Play에서 확인하세요.

툴킷을 열 때 Android 연결이 없거나 대기 중에 연결이 끊기면 알림이 표시됩니다. 알림을 닫으면 연결 상태가 바뀔 때까지 다시 표시되지 않습니다.

연결 끊김 창의 **Retry connection**은 처리 중 **Retrying…**와 경과 초를 표시합니다. **Got it**으로 창을 닫습니다. Windows에서는 로컬 에뮬레이터 재연결을 시도하며, 단계 시작 시 연결된 ADB 기기가 없을 때도 동일하게 처리합니다. 조회 중 앱이 시작되지 않으면 한 번 다시 시작합니다. 실패하면 MuMu를 닫았다가 다시 열고 Android 부팅이 끝난 뒤 Step 1을 실행하세요. Windows의 대시보드에서는 Step 1–4에서 Google Play Store와 Google One을 다시 연 뒤 혜택을 조회하거나 구독 변경을 시작합니다. **Settings**의 **Reload**는 대기 중인 화면을 로컬 코드로 다시 시작하고 새 세션을 엽니다.

## 4. 이전 명령줄

현재 대시보드를 사용하세요. 이전 CLI는 실제 거래를 자동으로 시작할 수 있습니다.

## 5. 결과와 문제 해결

- **MuMu/ADB가 감지되지 않음:** 에뮬레이터 실행, root/ADB 권한 및 장치 상태를 확인하세요.
- **Frida 오류:** 로그와 **16.5.9** / Android 호환성을 확인하세요.
- **프로모션이 없음:** Google One / Play Store를 열고 **Step 1**을 다시 실행하세요.
- **계정 불일치:** Play Store 프로필을 확인하고 검증을 우회하지 마세요.
- **결제 제출 시도:** 구독 성공과 다릅니다. 재시도 전에 Google Play에서 상태를 확인하세요.
- **결제 보안 오류(예: OR-REH-04):** 결제 단계를 중단하고 공식 보안 절차를 확인하세요.

로그는 `logs/`, 보고서는 `ultra0-report/`에 저장됩니다. **계정 정보, 토큰, 결제 정보를 포함한 원본 파일을 공유하지 마세요.** CI는 정적/모의 테스트만 수행하며 실제 결제 성공을 검증하지 않습니다. 

Android 앱을 찾을 수 없다는 메시지가 나오면 **Open Google Play**를 눌러 기기에서 Google One 페이지를 여세요. Google Play에서 앱을 설치하거나 활성화한 뒤 Google One을 한 번 열고 Step 1을 다시 실행하세요. Google Play 스토어가 꺼져 있으면 Android 설정에서 활성화하세요. 스토어가 없는 에뮬레이터는 Google Play가 포함된 이미지를 사용하세요.

## 커뮤니티 지원 및 관련 프로젝트

ePlus AI Toolkit 설치나 사용에 문제가 있다면 [ePlus Telegram 지원·토론 게시물](https://t.me/eplus_news/29)에서 커뮤니티와 연락하고 해결 방법을 공유할 수 있습니다. 재현 가능한 버그는 [GitHub Issue](https://github.com/hoangsvit/google-ai/issues)로도 제보해 주세요. **비밀번호, OTP/2FA 코드, 오퍼/구매 토큰, 개인정보가 포함된 원본 로그, 카드 정보를 공개하지 마세요.** Google 공식 지원 채널은 아닙니다.

**Telegram Boost로 프로젝트 응원하기:** ePlus AI Toolkit이 도움이 되었고 Telegram Premium을 이용 중이라면, 보유한 부스트로 [@eplus_news 채널을 부스트](https://t.me/eplus_news?boost)해 주세요. 채널의 더 많은 커뮤니티 기능을 활성화하는 데 도움이 됩니다. 부스트는 전적으로 자율이며 도구 이용, 기능 또는 지원에 영향을 주지 않습니다.

**Google AI Pro 프로모션에 참여할 수 없나요?** 별도의 ePlus.DEV 커뮤니티 프로젝트인 [Muse Invite Hub](https://github.com/ePlus-DEV/muse-invite-hub)에서 [Muse 초대 코드를 찾거나 공유](https://muse.eplus.dev/)할 수 있습니다. **Muse는 별도 서비스**이며 초대 코드로 **Google AI Pro 구독을 활성화하거나 대신할 수 없습니다**. 코드 이용 가능 여부 및 지역·계정 자격은 보장되지 않습니다.

## 저장소 구성

기존 설치 안내와의 호환성을 유지하기 위해 실행 스크립트와 주요 Python 모듈은 저장소 최상위 폴더에 있습니다. Windows에서는 `run-all.ps1`, Mac에서는 `run-macos.sh`를 사용하세요.

| 파일 또는 폴더 | 역할 |
| --- | --- |
| `run-all.ps1` | Windows에서 Textual 대시보드 또는 CLI 실행 |
| `run-macos.sh`, `ePlus-AI-Toolkit.command`, `macos_runner.py` | Mac에서 Steps 0–4 실행 및 제어. 실기기 결제는 미검증 |
| `tui.py`, `tui_core.py`, `ultra0.py`, `setup_env.py`, `device_selector.py`, `query_sku.py` | 현재 사용하는 Python 모듈과 보조 도구 |
| [`tools/windows/`](tools/windows/README.md) | 필요한 경우 사용하는 Windows 수동 설정 |
| [`legacy/windows/`](legacy/windows/README.md) | 이전 .bat 파일. 일부는 `--force`로 계정 확인을 건너뛰므로 **실제 요금이 발생할 수 있음** |
| `scripts/`, `assets/` | 보조 스크립트 및 Android/Frida 리소스 |
| `tests/`, `.github/workflows/`, `docs/` | 자동 테스트, GitHub Actions, 문서 |

## 문서 및 개발 참여

[영어 README](README.md) · [설치 Wiki](https://github.com/hoangsvit/google-ai/wiki/Install) · [상세 가이드](docs/DETAILED-GUIDE.md) · [원본 단계](docs/ORIGINAL-STEPS.md) · [면책 고지](DISCLAIMER.md) · [보안](SECURITY.md) · [기여](CONTRIBUTING.md) · [저작권 고지](THIRD_PARTY_NOTICES.md)

[프로젝트 구조](docs/PROJECT.md), [대시보드/CLI 사용법](docs/USAGE.md), [Ultra 원샷 묶음 결제](docs/ultra-bundle-checkout.md), [Pro 체험 안내](docs/PRO-TRIALS.md), [결제 안전](docs/SAFETY.md), [기존 작성자 참고](docs/AUTHOR-NOTES.md), [AI 에이전트 지침](AGENTS.md)도 확인하세요. GitHub Actions는 Python/PowerShell/Textual 및 모의 Frida/Billing을 검사하지만 **실제 Google Play 결제는 실행하지 않습니다**. CI 검사를 통과하더라도 실제 기기에서 정상 동작하거나 구독 혜택을 받을 수 있다는 뜻은 아닙니다.

## 제작 및 기여

원저자, 관리자 및 모든 기여자에게 감사드립니다. 자세한 내용은 [기여자 및 감사 목록](CONTRIBUTORS.md)을 확인하세요. 원본 MIT 고지는 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)에 보존되며, 관련 없는 새로운 기여에 자동으로 라이선스를 부여하지 않습니다.

[문서 모음](docs/README.md) · [이전 한국어 참고 안내](docs/i18n/README.ko.md) · [결제 안전](docs/SAFETY.md)
