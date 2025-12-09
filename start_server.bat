@echo off
echo Starting FastAPI Backend Server...
echo.
echo Server will be available at: http://127.0.0.1:8000
echo API Documentation at: http://127.0.0.1:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.
py -m uvicorn app:app --reload

