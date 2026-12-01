@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=py
where py >nul 2>nul
if errorlevel 1 (
  set PY=python
) else (
  py -3.13 --version >nul 2>nul
  if not errorlevel 1 set PY=py -3.13
  py -3.12 --version >nul 2>nul
  if not errorlevel 1 set PY=py -3.12
)
%PY% -c "import pygame" >nul 2>nul
if errorlevel 1 (
  echo [설치] pygame-ce 라이브러리를 설치합니다.
  %PY% -m pip install -r requirements.txt
  if errorlevel 1 (
    echo [오류] pygame-ce 설치에 실패했습니다. README.md를 확인하세요.
    pause
    exit /b 1
  )
)
%PY% main.py
if errorlevel 1 pause
