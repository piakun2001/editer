@echo off
REM TextEditor launcher script
REM Usage: texteditor.bat [filename]
REM Example: texteditor.bat document.txt

set EDITOR_PATH=c:\git\editer\dist\TextEditor.exe

if "%~1"=="" (
    REM No arguments - start editor without opening a file
    start "" "%EDITOR_PATH%"
) else (
    REM Arguments provided - open the specified file(s)
    for %%F in (%*) do (
        if exist "%%~F" (
            start "" "%EDITOR_PATH%" "%%~F"
        ) else (
            echo Error: File not found - %%~F
        )
    )
)
