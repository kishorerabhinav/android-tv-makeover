@echo off
title Remove the pet screensaver
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0files\install.ps1" -Uninstall
pause
