@echo off
setlocal
if not defined UEBIN set "UEBIN=D:\EPIC\UE_5.9\Engine\Binaries\Win64"
start "" "%UEBIN%\UnrealEditor.exe" "%~dp0TestGame.uproject" -NoSplash
