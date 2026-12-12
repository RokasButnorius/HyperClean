@echo off
cd /d "%~dp0"
title HyperClean (debug console)
python app.py
if errorlevel 1 pause
