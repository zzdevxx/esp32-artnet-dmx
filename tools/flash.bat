@echo off
setlocal
pwsh -NoProfile -ExecutionPolicy Bypass -File "%~dp0flash.ps1" %*
set "FLASH_EXIT=%ERRORLEVEL%"
endlocal & exit /b %FLASH_EXIT%
