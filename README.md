# 사라진 쪽지 — 도트 2D 추리 게임

**개발:** Python / Pygame Community Edition · **구성:** 도서관 맵 1개, 플레이어 1명, NPC 3명, 단서 5개, 수사 노트, 추리 판정 및 엔딩

이 프로젝트는 오픈소스SW 수업에 제출한 「사라진 쪽지」 기획설계에 맞춘 2D 추리 게임입니다. 인물과 대화하고 단서를 모아 누가 쪽지를 가져갔는지, 지금 어디에 있는지 찾습니다. 프로그램의 그림은 직접 생성한 픽셀 아트 PNG로 제공됩니다. 인터넷 연결, API 키, 유료 서비스는 필요 없습니다.

## Codex + GitHub로 이어서 개발하기

이 압축본은 **기존에 작동하던 게임 코드를 유지한 GitHub/Codex 이관용 저장소**입니다. 사용자 컴퓨터에서 확인되지 않은 GUI 및 EXE 동작을 완료된 것으로 주장하지 않습니다.

1. ZIP 압축 해제 후 프로젝트 폴더를 VS Code로 열기.
2. `docs/GITHUB_CODEX_START.md`를 따라 GitHub Desktop으로 GitHub 저장소에 게시하기(처음에는 Private 권장).
3. Codex에서 해당 저장소 또는 로컬 폴더를 열기.
4. `CODEX_FIRST_PROMPT.md`의 내용을 Codex에 전달하기.
5. Codex는 `AGENTS.md`와 `docs/DEVELOPMENT_PLAN.md`를 따라 기존 기능을 유지하면서 개선하도록 안내되어 있습니다.

**핵심 문서:** `AGENTS.md`(Codex 지침), `CODEX_FIRST_PROMPT.md`(첫 메시지), `docs/PROJECT_SPEC.md`(기획 및 정답), `docs/DEVELOPMENT_PLAN.md`(개선 우선순위), `docs/TEST_AND_DEMO.md`(테스트/발표), `docs/ARCHITECTURE.md`(코드 구조).

**라이선스:** MIT(`LICENSE`)를 예시 기본값으로 넣었습니다. 공개 저장소에 게시하기 전에 원하는 공개 조건과 저작권 표기를 확인하세요. 외부 패키지와 타사 리소스에는 각자의 라이선스가 적용됩니다.

## 가장 빠른 실행 방법 — 다른 컴퓨터에서 안전하게 시연하기

**`예비시연_단일파일.html`을 Edge/Chrome으로 열면 됩니다.** Python 설치 없이 동작하며, 캐릭터 이미지도 HTML 내부에 포함되어 있어서 **이 파일 하나만 다른 PC로 복사해도** 시연할 수 있습니다. `예비시연_브라우저.html`은 `assets/` 폴더를 사용하는 편집용 버전입니다. 키 조작과 사건의 정답은 Pygame 본편과 같습니다. 컴퓨터에 브라우저가 있으면 실행할 수 있으므로 발표 전 비상용으로 권장합니다.

## Pygame 본편 실행

1. Python 3.12 설치 권장. Windows에서 Python 3.15를 사용하다 설치 오류가 났다면 3.12를 추가 설치해도 됩니다.
2. VS Code에서 프로젝트 폴더를 열고 **터미널 → 새 터미널** 선택.
3. 아래 명령을 실행합니다.

```powershell
py -3.12 -m pip install -r requirements.txt
py -3.12 main.py
```

Python 3.12가 없는 환경이고 `pygame-ce`가 정상 설치되는 경우는 아래처럼 실행해도 됩니다.

```powershell
py -m pip install -r requirements.txt
py main.py
```

또는 `실행하기_Windows.bat`를 실행합니다. 파일은 Python/Pygame을 찾아 실행하려 시도하며, Pygame이 없으면 설치를 진행합니다.

**Pygame-ce가 설치되는지 확인:** `py -3.12 -c "import pygame; print(pygame.version.ver)"`. `import pygame`은 pygame-ce에서도 동일합니다.

## 조작

| 조작 | 기능 |
|---|---|
| WASD / 방향키 | 도서관에서 이동 |
| E | 가까운 인물과 대화, 물건 조사, 대화 넘기기 |
| Enter | 시작, 대화 넘기기, 추리 제출 |
| N | 수사 노트 열기/닫기 (위아래로 단서 선택) |
| Q | 최종 추리. 필요한 단서와 대화 확보 후 가능 |
| 1~3 | 용의자 선택 |
| 4~6 | 쪽지 위치 선택 |
| ESC | 일시정지/돌아가기 |
| H | 도움말 |
| M | 효과음 켜기/끄기 (Pygame 본편) |

## 게임을 끝까지 진행하는 방법

- 책상, 안내문, 분실물 접수 대장, B-2 보관함을 조사합니다.
- 휴지통은 선택 단서입니다. 보관함은 **접수 대장을 먼저 확인**해야 조사할 수 있습니다.
- 학생/조교/사서 중 **최소 두 명 이상**과 대화합니다.
- `N`으로 기록을 확인하고, `Q`로 추리합니다.
- **발표용 정답 및 사건 해설**: `docs/PROJECT_SPEC.md`에 별도로 정리했습니다.

## Windows EXE 만들기

`Windows_EXE_만들기.bat`를 더블클릭하세요. **Python 3.12 권장**이며, PyInstaller가 설치되고 아래 파일이 생성됩니다.

`dist\LostNote.exe`

이 EXE에 PNG 캐릭터 리소스를 포함하는 옵션을 넣었습니다. 생성 후 EXE를 **다른 Windows 컴퓨터**로 복사해 별도 Python 설치 없이 실행되는지 검증하세요. 이 작업은 Windows에서 해야 하며, 현재 개발 환경에서는 Windows EXE의 직접 실행을 검증하지 못했습니다.

GitHub 저장소를 사용하는 경우 `.github/workflows/windows-exe.yml`이 Windows 환경에서 자동으로 EXE를 빌드할 수 있도록 설정되어 있습니다. GitHub Actions의 Artifacts에서 `LostNote-Windows-EXE`를 다운로드합니다.

## 파일 구성

- `main.py` : Pygame 메인 루프, 캐릭터 이동·충돌·조사·입력·화면 전환
- `case_engine.py` : 단서 목록, 인물 대사, 수집 기록, 추리 조건과 정답 판정
- `pixel_theme.py` : 도트 스타일 도서관 맵, 인물 이미지, UI 렌더링
- `assets/` : 직접 제작한 캐릭터 스프라이트/초상화 PNG 8개
- `build_pixel_assets.py` : 픽셀 이미지를 다시 생성하는 선택적 소스 (**실행 시 Pillow 필요 없음**)
- `예비시연_단일파일.html` : **가장 권장하는 비상용 시연판. 이미지가 전부 포함된 1개 파일**
- `예비시연_브라우저.html` : `assets/` 폴더를 불러오는 개발용 브라우저 버전
- `requirements.txt` : Pygame-ce 의존성
- `실행하기_Windows.bat` / `Windows_EXE_만들기.bat` : 실행과 Windows EXE 빌드
- `tests/` : 사건 판정과 리소스 파일 검사
- `발표_대본_5분이내.md` : 발표 대본 및 시연 순서
- `발표전_체크리스트.md` : 다른 컴퓨터 실행 확인 목록

## 테스트 상태

- 사건 판정 및 이미지/설정 자동 테스트: **11개 통과**
- Python 파일 문법 검사: **통과**
- 예비 브라우저판: headless Chromium에서 이동·조사·대화·노트·오답 재시도·성공 엔딩까지 **실제 키 입력으로 검사 통과**
- Python/Pygame의 실제 창 실행 및 다른 Windows PC에서 생성한 EXE 실행: **미검증** (최종적으로 사용자의 PC에서 반드시 확인)

> 대사와 오브젝트, 이동 로직은 수업 발표용으로 읽기 쉽게 분리했습니다. `case_engine.py`의 `discover`, `speak`, `ready`, `deduce`를 이해하면 추리 판정을 설명하기 쉽습니다.

## 저장소에서 자동 확인되는 항목

- `.github/workflows/ci.yml`: GitHub push/PR 시 Python 문법 검사 및 11개 단위 테스트를 Linux/Windows에서 실행.
- `.github/workflows/windows-exe.yml`: Windows에서 exe를 빌드하고 Artifacts에 업로드. **성공한 빌드가 실제 다른 PC의 실행 성공을 보장하지는 않습니다.**
- `.github/ISSUE_TEMPLATE/`: GitHub 개선 요청/버그 신고 양식.
