@echo off
title SmartPark Web Driver Desktop Build Compiler
echo ==================================================
echo   COMPILING SMARTPARK WEB DRIVER EXECUTABLE (.EXE) 
echo ==================================================
echo.

set CSC="C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"

if not exist %CSC% (
    echo [ERROR] Could not locate Windows C# Compiler at %CSC%
    pause
    exit /b 1
)

echo [+] Compiling Web Driver Host to native Windows Executable (SmartParkWebDriver.exe)...

%CSC% /nologo /target:winexe /out:SmartParkWebDriver.exe /r:System.Windows.Forms.dll /r:System.Drawing.dll /recurse:desktop_host\*.cs

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ==================================================
    echo [SUCCESS] SmartParkWebDriver.exe compiled successfully!
    echo Target Executable: consumer\web_page\SmartParkWebDriver.exe
    echo ==================================================
) else (
    echo.
    echo [ERROR] Compilation failed with error code %ERRORLEVEL%
)

echo.
pause
