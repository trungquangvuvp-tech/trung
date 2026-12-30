@echo off
chcp 65001 >nul
setlocal
rem Dung video tap 1 ban 3 ngay tren PC cua Ha, toan bo tren o E
set "ROOT=E:\KenhStory\kenh-story-roblox"
set "PROJ=%ROOT%\tap01-v3"
if not exist "%PROJ%" (
  echo Khong thay %PROJ%
  echo Hay giai nen goi PC vao E:\KenhStory truoc.
  pause
  exit /b 1
)
where python >nul 2>nul || (echo Chua tim thay Python trong PATH. & pause & exit /b 1)
where ffmpeg >nul 2>nul || (echo Chua tim thay FFmpeg trong PATH. & pause & exit /b 1)
where ffprobe >nul 2>nul || (echo Chua tim thay FFprobe trong PATH. & pause & exit /b 1)
echo === Kiem tra ke hoach dung ===
python "%ROOT%\src\build_tap01_v3.py" --project-dir "%PROJ%" --dry-run
if errorlevel 1 (echo Kiem tra that bai. & pause & exit /b 1)
echo.
echo === Bat dau dung video tren PC (CPU i5-8400 + FFmpeg) ===
python "%ROOT%\src\build_tap01_v3.py" --project-dir "%PROJ%"
if errorlevel 1 (echo Dung video that bai. & pause & exit /b 1)
if not exist "E:\KenhStory\09_XuatBan" mkdir "E:\KenhStory\09_XuatBan"
copy /y "%PROJ%\output\tap-01-v3.mp4" "E:\KenhStory\09_XuatBan\tap-01-v3.mp4" >nul
echo.
echo Xong! Video nam tai: E:\KenhStory\09_XuatBan\tap-01-v3.mp4
start "" "E:\KenhStory\09_XuatBan"
pause
