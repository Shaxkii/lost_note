@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=py -3.12
py -3.12 --version >nul 2>nul
if errorlevel 1 (
  set PY=py -3.13
  py -3.13 --version >nul 2>nul
  if errorlevel 1 (
    echo [안내] EXE 제작을 위해 Python 3.12 또는 3.13 설치가 필요합니다.
    echo 다운로드: https://www.python.org/downloads/
    echo Python 3.15 설치 여부와는 별개입니다.
    pause
    exit /b 1
  )
)
%PY% -m pip install --upgrade pip
%PY% -m pip install -r requirements.txt "pyinstaller>=6,<7"
if errorlevel 1 (
  echo [오류] 패키지 설치에 실패했습니다.
  pause
  exit /b 1
)
%PY% -m PyInstaller --noconfirm --clean --onefile --windowed --name LostNote --add-data "assets;assets" main.py
if errorlevel 1 (
  echo [오류] EXE 빌드에 실패했습니다.
  pause
  exit /b 1
)
echo.
echo EXE 제작 완료: dist\LostNote.exe
echo 다른 Windows PC에 EXE를 복사해 직접 실행해보세요.
pause
