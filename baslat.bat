@echo off
title Digi Vincent - Backend server 1 (bu pencereyi KAPATMA)
set "PYTHONUTF8=1"
set "HF_HUB_DISABLE_XET=1"
cd /d "%~dp0"
rem 1) Bu klasorde venv varsa onu, yoksa Mini Project 3'un venv'ini kullan (torch/diffusers zaten kurulu)
set "PY="
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
if "%PY%"=="" if exist "%USERPROFILE%\Desktop\EE471\MiniProject3\.venv\Scripts\python.exe" set "PY=%USERPROFILE%\Desktop\EE471\MiniProject3\.venv\Scripts\python.exe"
if "%PY%"=="" if exist "%USERPROFILE%\Desktop\EE471\MiniProject3\venv\Scripts\python.exe" set "PY=%USERPROFILE%\Desktop\EE471\MiniProject3\venv\Scripts\python.exe"
if "%PY%"=="" if exist "C:\dev\duyanla\ml_service\.venv\Scripts\python.exe" set "PY=C:\dev\duyanla\ml_service\.venv\Scripts\python.exe"
if "%PY%"=="" (
  echo Hazir Python ortami bulunamadi, yenisi kuruluyor - PyTorch ~3 GB iner ...
  py -3.12 -m venv .venv || goto :hata
  set "PY=.venv\Scripts\python.exe"
  ".venv\Scripts\python.exe" -m pip install torch --index-url https://download.pytorch.org/whl/cu128 || goto :hata
)
echo Python: %PY%
"%PY%" -m pip install -q -r requirements.txt || goto :hata
"%PY%" app.py
pause
exit /b
:hata
echo *** HATA. Ekran goruntusunu Claude'a gonder.
pause
