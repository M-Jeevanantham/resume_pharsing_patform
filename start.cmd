@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
set "check="
if /i "%~1"=="--check" set "check=1"
for %%T in (node.exe npm.cmd wsl.exe) do (
    where.exe %%T >nul 2>&1
    if errorlevel 1 (
        echo Missing %%T. See the setup steps in README.md.
        goto failed
    )
)
for %%F in (backend\wsl.sh frontend\vite.wsl.config.ts frontend\node_modules\.bin\vite.cmd) do (
    if not exist "%%F" (
        echo Missing %%F. See the setup steps in README.md.
        goto failed
    )
)
set "backend=wsl.exe -d Ubuntu-26.04 --exec bash backend/wsl.sh serve"
set "frontend=npm.cmd --prefix frontend run dev -- --config vite.wsl.config.ts"
echo Resume Intelligence
echo Open http://localhost:5176 after both servers are ready.
echo Keep the server windows open. Press Ctrl+C in each to stop.
echo.
call :port 8016
if errorlevel 2 goto failed
if not errorlevel 1 (
    echo Backend: %backend%
    if not defined check start "Resume Intelligence - Backend" "%ComSpec%" /d /k %backend%
    if errorlevel 1 goto failed
)
call :port 5176
if errorlevel 2 goto failed
if errorlevel 1 goto skipped
echo Frontend: %frontend%
if defined check goto done
title Resume Intelligence - Frontend - http://localhost:5176
call %frontend%
if errorlevel 1 goto failed
goto done

:port
node.exe -e "const server=require('node:net').createServer();server.on('error',e=>{console.log('Port %1: '+e.code);process.exitCode=e.code==='EADDRINUSE'?1:2});server.listen(%1,'127.0.0.1',()=>server.close())"
if errorlevel 2 exit /b 2
if errorlevel 1 (
    echo Skipping port %1 because it is occupied. Check the existing server.
    exit /b 1
)
exit /b 0

:skipped
if not defined check pause
:done
popd
exit /b 0

:failed
echo Startup check or launch failed. See the message above.
if not defined check pause
popd
exit /b 1
