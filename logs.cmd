@echo off
setlocal
pushd "%~dp0" || exit /b 1
title Resume Intelligence - Live backend logs
wsl.exe -d Ubuntu-26.04 --exec bash backend/wsl.sh logs
if errorlevel 1 pause
popd
