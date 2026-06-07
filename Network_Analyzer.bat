@echo off
:: --- AUTOMATED PRIVILEGE ELEVATION ---
:: Checks if the current terminal has administrative rights
net session >nul 2>&1
if %errorLevel% == 0 (
    goto :admin_tasks
) else (
    goto :elevate_privileges
)

:elevate_privileges
echo [*] Requesting Administrator elevation to initialize Scapy hardware sockets...
powershell -Command "Start-Process '%~f0' -Verb RunAs"
exit /b

:admin_tasks
title Local Network Packet Analyzer - SOC Console
cls
echo ====================================================================
echo             SECURE NETWORK ANALYZER INDUSTRIAL LAUNCHER
echo ====================================================================
echo.

:: Change directory to your exact local development repository workspace
echo [*] Navigating to project workspace...
cd /d "C:\Users\aridh\Documents\vscode\Local Network Packet Analyzer"

:: Initialize the default system web browser to point to the Flask host portal
echo [*] Spawning web browser instance at local host port 5000...
start http://127.0.0.1:5000

:: Execute the multi-threaded backend server pipeline
echo [*] Initializing multi-threaded ingestion engine and Flask application...
echo [!] Keep this window open. Close terminal to terminate active packet capture.
echo.
python app.py

pause