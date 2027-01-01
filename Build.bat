@echo off
setlocal
cd /d "%~dp0"

where dotnet >nul 2>&1
if errorlevel 1 (
    echo ERROR: .NET SDK 10 is required to build this mod.
    set "BUILD_EXIT_CODE=1"
    goto :finish
)

dotnet --list-sdks | findstr /R "^10\." >nul
if errorlevel 1 (
    echo ERROR: .NET SDK 10 was not found.
    set "BUILD_EXIT_CODE=1"
    goto :finish
)

set "GAME_ROOT=..\.."
set "HARMONY_PATH=%GAME_ROOT%\..\..\workshop\content\294100\2009463077\1.7\Assemblies\0Harmony.dll"
set "LILLY_FRAMEWORK_PATH=%~dp0..\Lilly-Framework\Assemblies\Lilly.Framework.dll"
set "LILLY_APPAREL_LAYER_MANAGER_PATH=%~dp0..\Lilly-Apparel-Layer-Manager\Assemblies\Lilly.ApparelLayerManager.dll"

if not exist "%GAME_ROOT%\Assembly-CSharp.dll" (
    echo ERROR: Could not find "%GAME_ROOT%\Assembly-CSharp.dll".
    set "BUILD_EXIT_CODE=1"
    goto :finish
)
if not exist "%GAME_ROOT%\UnityStubs.dll" (
    echo ERROR: Could not find "%GAME_ROOT%\UnityStubs.dll".
    set "BUILD_EXIT_CODE=1"
    goto :finish
)
if not exist "%HARMONY_PATH%" (
    echo ERROR: Could not find "%HARMONY_PATH%".
    set "BUILD_EXIT_CODE=1"
    goto :finish
)
if not exist "%LILLY_FRAMEWORK_PATH%" (
    echo ERROR: Could not find "%LILLY_FRAMEWORK_PATH%".
    echo Check out Lilly-Framework next to Lilly-Clothes in the Mods folder.
    set "BUILD_EXIT_CODE=1"
    goto :finish
)
if not exist "%LILLY_APPAREL_LAYER_MANAGER_PATH%" (
    echo ERROR: Could not find "%LILLY_APPAREL_LAYER_MANAGER_PATH%".
    echo Check out Lilly-Apparel-Layer-Manager next to Lilly-Clothes in the Mods folder.
    set "BUILD_EXIT_CODE=1"
    goto :finish
)

dotnet build "Source\LillyClothes.csproj" --configuration Release --nologo "-p:LillyFrameworkPath=%LILLY_FRAMEWORK_PATH%" "-p:LillyApparelLayerManagerPath=%LILLY_APPAREL_LAYER_MANAGER_PATH%"
set "BUILD_EXIT_CODE=%ERRORLEVEL%"
if "%BUILD_EXIT_CODE%"=="0" echo Build succeeded: "Assemblies\Lilly.Clothes.dll"

:finish
if not "%BUILD_EXIT_CODE%"=="0" echo Build failed with exit code %BUILD_EXIT_CODE%.
exit /b %BUILD_EXIT_CODE%
