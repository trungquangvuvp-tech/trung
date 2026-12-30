@echo off
chcp 65001 >nul
setlocal
set "ROOT=E:\KenhStory\kenh-story-roblox"
if not exist "%ROOT%" mkdir "%ROOT%"
cd /d "%ROOT%"
where gh >nul 2>nul || (echo Chua tim thay GitHub CLI. & pause & exit /b 1)
gh auth status || gh auth login
if not exist ".git" git init -b main
git add -A
git diff --cached --quiet || git commit -m "Cap nhat du an kenh story"
gh repo view trungquangvuvp-tech/kenh-story-roblox >nul 2>nul
if errorlevel 1 (
  gh repo create kenh-story-roblox --private --source=. --remote=origin --push
) else (
  git remote get-url origin >nul 2>nul || git remote add origin https://github.com/trungquangvuvp-tech/kenh-story-roblox.git
  git push -u origin main
)
echo.
echo Xong. Repository: https://github.com/trungquangvuvp-tech/kenh-story-roblox
pause
