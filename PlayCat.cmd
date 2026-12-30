@echo off
setlocal
if not defined UEBIN set "UEBIN=D:\EPIC\UE_5.9\Engine\Binaries\Win64"
start "" "%UEBIN%\UnrealEditor.exe" "%~dp0TestGame.uproject" /Game/Trail/Maps/L_ButterflyTrail -game -ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False -NoSplash -windowed -ResX=1600 -ResY=900 %*
