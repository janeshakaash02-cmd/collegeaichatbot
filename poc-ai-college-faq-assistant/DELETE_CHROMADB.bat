@echo off
echo Deleting chroma_db (150MB database - rebuilds automatically on app start)...
rmdir /s /q "e:\poc-ai-college-faq-assistant\chroma_db"
echo.
echo DONE! chroma_db is deleted.
echo.
echo Now drag ALL remaining files in e:\poc-ai-college-faq-assistant to GitHub.
echo Every file is now under 1MB.
echo.
pause
