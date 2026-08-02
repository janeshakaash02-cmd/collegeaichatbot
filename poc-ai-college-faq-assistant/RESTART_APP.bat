@echo off
echo ====================================
echo  KILLING all Streamlit processes...
echo ====================================
taskkill /f /im python.exe /t 2>nul
taskkill /f /im streamlit.exe /t 2>nul
timeout /t 3 /nobreak >nul

echo ====================================
echo  Deleting broken database...
echo ====================================
rmdir /s /q "e:\poc-ai-college-faq-assistant\chroma_db" 2>nul
echo Done!

echo ====================================
echo  Starting fresh Streamlit on port 8502
echo ====================================
cd /d "e:\poc-ai-college-faq-assistant"
start cmd /k "streamlit run app.py --server.port 8502"
echo.
echo App is rebuilding... open http://localhost:8502 in 30-40 seconds
pause

