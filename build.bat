@echo off
:: ============================================================
:: ComfyUI-DiscordBot  --  Windows EXE builder
:: Requirements: Python 3.10+ and pip installed, added to PATH
:: ============================================================

echo [1/3] Installing / updating dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: pip install failed. Make sure Python and pip are in your PATH.
    pause
    exit /b 1
)

echo.
echo [2/3] Building executable with PyInstaller...
pyinstaller bot.spec --noconfirm
if errorlevel 1 (
    echo ERROR: PyInstaller build failed.
    pause
    exit /b 1
)

echo.
echo [3/3] Build complete!
echo.
echo Output folder: dist\ComfyUI-DiscordBot\
echo.
echo Before running the bot:
echo   1. Copy your config.properties into dist\ComfyUI-DiscordBot\
echo      (one will be auto-generated with placeholder values on first run)
echo   2. Make sure your ComfyUI workflow JSON files are referenced correctly
echo      in config.properties (they are bundled under comfyUI-workflows\)
echo   3. Double-click dist\ComfyUI-DiscordBot\ComfyUI-DiscordBot.exe  -- or --
echo      run it from a terminal so you can see log output.
echo.
pause
