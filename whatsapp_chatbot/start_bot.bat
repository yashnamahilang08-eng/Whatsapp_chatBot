@echo off
cd /d "%~dp0"
echo ====================================================
echo      WhatsApp AI Chatbot Automated Startup
echo ====================================================
echo.

:: 1. Check karo ki venv folder hai ya nahi, agar nahi hai toh banao
if not exist venv (
    echo [INFO] Virtual Environment nahi mila. Naya bana rahe hain...
    python -m venv venv
    echo [INFO] Packages install kar rahe hain (FastAPI, Uvicorn, Gemini)...
    call venv\Scripts\activate
    pip install fastapi uvicorn google-genai
) else (
    echo [INFO] Virtual Environment mil gaya. Activate kar rahe hain...
    call venv\Scripts\activate
)

echo.
echo [SUCCESS] Server shuru ho raha hai... http://127.0.0.1:8000
echo.

:: 2. Server ko chalao
uvicorn main:app --reload

:: Agar crash ho toh error dekhne ke liye rukega
echo.
echo [ERROR] Server me koi dikkat aayi hai. Terminal band nahi hoga taaki aap error padh sakein.
pause