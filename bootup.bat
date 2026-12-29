@echo off
title SmartPark Launcher
echo ==================================================
echo             SMARTPARK SYSTEM BOOTUP
echo ==================================================
echo.

echo [+] Starting Flask Web Server in a new window...
start "SmartPark Web Server" cmd /k "set PYTHONIOENCODING=utf-8 && .venv\Scripts\python.exe app.py"

echo.
echo [+] Starting ALPR Detection Engine in a new window...
start "SmartPark ALPR Engine" cmd /k "set PYTHONIOENCODING=utf-8 && .venv\Scripts\python.exe -u alpr_system.py"

echo.
echo [+] Waiting 3 seconds for Web Server to initialize...
ping -n 4 127.0.0.1 >nul

echo.
echo [+] Launching all SmartPark Web Portals...
start http://localhost:5000/
start http://localhost:5000/consumer
start http://localhost:5000/admin
start http://localhost:5000/camera-master

echo.
echo ==================================================
echo All services and webpages have been launched!
echo - Web server runs on: http://localhost:5000/
echo - ALPR window: interact via console keys (c=scan, x=exit, q=quit)
echo ==================================================
echo.
pause
