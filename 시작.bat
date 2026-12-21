@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (py -3 server.py) else (python server.py)
if errorlevel 1 (
  echo.
  echo Python 3를 찾을 수 없습니다. Python이 설치된 PC에서 다시 실행해 주세요.
  pause
)
