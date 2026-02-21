@echo off
REM Fixed build script for creating a single-file Windows executable with PyInstaller
REM Usage: open cmd.exe, activate your venv if you have one, then run this script.
























		pause
echo If the app requires additional files (templates, static, etc.) add them with additional --add-data entries to this script.
echo Build finished. The executable (if successful) is in the dist folder.
REM --- Configuration ---
set "APP_NAME=Gestion De Deudores"
REM Path to an .ico file to use as application icon (optional). Place your icon at 'assets\app_icon.ico' or change the path below.
set "ICON_PATH=assets\app_icon.ico"

REM --- Install prerequisites ---
python -m pip install --upgrade pip
python -m pip install pyinstaller

REM --- Clean previous builds ---
if exist dist rmdir /S /Q dist
if exist build rmdir /S /Q build
if exist %~n0.spec del /Q %~n0.spec
if exist %~n0.exe del /Q %~n0.exe

REM --- Prepare add-data arguments ---
REM Include migrations folder and deudores.sql as data files so the exe can access them at runtime.
set DATA_ARGS=--add-data "migrations;migrations" --add-data "deudores.sql;."

REM --- Build command ---
echo Building %APP_NAME% ...
if exist "%ICON_PATH%" (
	echo Using icon: %ICON_PATH%
	pyinstaller --noconsole --onefile --name "%APP_NAME%" --icon "%ICON_PATH%" %DATA_ARGS% main.py
) else (
	echo Icon not found at %ICON_PATH% - building without icon
	pyinstaller --noconsole --onefile --name "%APP_NAME%" %DATA_ARGS% main.py
)

REM --- Completion message ---
echo.

echo Build finished. The executable (if successful) is in the dist folder.
echo If you want a different name or icon, edit the variables at the top of this script.
pause