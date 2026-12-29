@echo off
title SmartPark VR Executable Build Compiler
echo ==================================================
echo   COMPILING SMARTPARK VR EXECUTABLE (SmartParkVR.exe) 
echo ==================================================
echo.

set CSC="C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"

if not exist %CSC% (
    echo [ERROR] Could not locate Windows C# Compiler at %CSC%
    pause
    exit /b 1
)

echo [+] Compiling Standalone VR 3D Engine to native Windows Executable...

%CSC% /nologo /target:winexe /out:SmartParkVR.exe /r:System.Windows.Forms.dll /r:System.Drawing.dll /r:System.Web.Extensions.dll Program.cs Models\*.cs Services\*.cs Views\*.cs

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ==================================================
    echo [SUCCESS] SmartParkVR.exe compiled successfully!
    echo Target Executable: consumer\vr\SmartParkVR.exe
    echo ==================================================
) else (
    echo.
    echo [ERROR] Compilation failed with error code %ERRORLEVEL%
)

echo.
pause
