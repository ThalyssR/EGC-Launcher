@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -File "%~dp0Criar-MSIX.ps1"
pause
