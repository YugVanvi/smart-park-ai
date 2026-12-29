@echo off
title SmartPark Windows Desktop Build Compiler
echo ==================================================
echo   COMPILING SMARTPARK WINDOWS DESKTOP EXECUTABLE  
echo ==================================================
echo.

set CSC="C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"

if not exist %CSC% (
    echo [ERROR] Could not locate Windows C# Compiler at %CSC%
    pause
    exit /b 1
)

echo [+] Compiling C# source code to native Windows Executable (SmartParkDesktop.exe)...

%CSC% /nologo /target:winexe /out:SmartParkDesktop.exe /r:System.Windows.Forms.dll /r:System.Drawing.dll /r:System.Web.Extensions.dll /r:Microsoft.VisualBasic.dll /recurse:*.cs

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ==================================================
    echo [SUCCESS] SmartParkDesktop.exe compiled successfully!
    echo Target Executable: consumer\windows\SmartParkDesktop.exe
    echo ==================================================
) else (
    echo.
    echo [ERROR] Compilation failed with error code %ERRORLEVEL%
)

echo.
pause
