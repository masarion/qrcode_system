@echo off
chcp 65001 > nul
cd /d "%~dp0"
python qr_generator.py
pause
