@echo off
setlocal
cd /d "%~dp0"

where java >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Java JDK 17 belum terpasang.
  echo Install JDK 17 dulu, misalnya:
  echo   winget install EclipseAdoptium.Temurin.17.JDK
  echo Tutup CMD, buka lagi, lalu jalankan BUILD_APK.bat.
  pause
  exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0build_apk.ps1"
if errorlevel 1 (
  echo.
  echo BUILD GAGAL. Baca pesan error di atas.
  pause
  exit /b 1
)
echo.
echo APK berhasil dibuat: android-helper\app\build\outputs\apk\debug\app-debug.apk
pause
