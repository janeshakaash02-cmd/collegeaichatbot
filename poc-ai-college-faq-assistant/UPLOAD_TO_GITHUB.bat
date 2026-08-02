@echo off
echo ====================================
echo  GITHUB UPLOAD SETUP - ONE CLICK
echo ====================================
echo.

cd /d "e:\poc-ai-college-faq-assistant"

echo [1/4] Deleting large chroma_db folder (150MB)...
rmdir /s /q chroma_db
echo Done! chroma_db deleted.
echo.

echo [2/4] Setting up Git repository...
git init
git config user.email "user@example.com"
git config user.name "College FAQ Bot"
echo.

echo [3/4] Staging all files...
git add .
git status
echo.

echo [4/4] Creating initial commit...
git commit -m "College FAQ Assistant - initial commit"
echo.

echo ====================================
echo  ALL DONE! Now do this:
echo ====================================
echo.
echo 1. Go to: https://github.com/new
echo 2. Create a NEW repository (any name)
echo 3. Copy the repo URL (looks like: https://github.com/yourname/repo.git)
echo 4. Come back here and type the URL when asked:
echo.

set /p REPO_URL="Paste your GitHub repo URL here: "

git remote add origin %REPO_URL%
git branch -M main
git push -u origin main

echo.
echo ====================================
echo  SUCCESS! Project is on GitHub!
echo ====================================
pause
