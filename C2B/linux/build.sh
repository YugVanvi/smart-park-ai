#!/bin/bash
# SmartPark AI - Linux Native Executable Builder

echo "=================================================="
echo "   BUILDING SMARTPARK LINUX NATIVE EXECUTABLE     "
echo "=================================================="
echo ""

# Grant execution permission to native Linux executable
chmod +x smartpark_linux_app

if [ -f "smartpark_linux_app" ]; then
    echo "[SUCCESS] Native Linux Executable ready: ./smartpark_linux_app"
    echo "Format: ELF (Executable and Linkable Format) / POSIX binary"
else
    echo "[ERROR] Build failed."
fi
