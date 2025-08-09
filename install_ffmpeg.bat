@echo off
echo Installing FFmpeg using winget...
echo.

REM Try to install FFmpeg using winget
winget install FFmpeg

if %errorlevel% neq 0 (
    echo.
    echo FFmpeg installation failed or winget is not available.
    echo Please install FFmpeg manually:
    echo 1. Download from https://ffmpeg.org/download.html
    echo 2. Extract to a folder (e.g., C:\ffmpeg)
    echo 3. Add C:\ffmpeg\bin to your PATH environment variable
    echo.
    pause
) else (
    echo.
    echo FFmpeg installed successfully!
    echo You may need to restart your command prompt for PATH changes to take effect.
    echo.
    pause
)