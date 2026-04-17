@echo off
REM Setup script to add TextEditor to system PATH

setlocal enabledelayexpansion

set EDITOR_DIR=c:\git\editer\dist

REM Check if the directory exists
if not exist "%EDITOR_DIR%" (
    echo Error: Directory not found: %EDITOR_DIR%
    pause
    exit /b 1
)

REM Add to user PATH using setx (requires no admin privileges for user PATH)
echo Adding %EDITOR_DIR% to USER PATH...
setx PATH "!PATH!;%EDITOR_DIR%"

if %errorlevel% equ 0 (
    echo Success! Added TextEditor to PATH.
    echo You can now run "TextEditor.exe" from any command prompt.
    echo Note: You may need to restart your command prompt or IDE for the change to take effect.
) else (
    echo Error: Failed to add to PATH
    pause
    exit /b 1
)

pause
