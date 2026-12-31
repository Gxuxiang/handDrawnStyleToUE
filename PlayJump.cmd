@echo off
setlocal
if not defined UEBIN set "UEBIN=D:\EPIC\UE_5.9\Engine\Binaries\Win64"
if not exist "%UEBIN%\UnrealEditor.exe" (
  echo Set UEBIN to the UE 5.9 Engine\Binaries\Win64 folder.
  pause
  exit /b 1
)
if not exist "%~dp0Content\StylizedCreaturesBundle\Meshes\Cat\SK_Cat.uasset" (
  echo Missing cat assets. See README.md and Tools\CheckCatAssets.ps1.
  pause
  exit /b 1
)
start "Windbell Jump" "%UEBIN%\UnrealEditor.exe" "%~dp0TestGame.uproject" /Game/Leap/L_HopGarden -game -ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False -NoSplash -windowed -ResX=1600 -ResY=900 %*
