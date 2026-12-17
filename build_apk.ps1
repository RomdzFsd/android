$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$sdkRoot = Join-Path $root '.android-sdk'
$toolsZip = Join-Path $env:TEMP 'localcontrol-commandlinetools.zip'
$gradleZip = Join-Path $env:TEMP 'localcontrol-gradle-8.9-bin.zip'
$toolsDir = Join-Path $sdkRoot 'cmdline-tools\latest'
$gradleHome = Join-Path $root '.gradle-8.9'

function Download($url, $out) {
  Write-Host "Download: $url"
  Invoke-WebRequest -Uri $url -OutFile $out
}

# Android command-line tools (no Android Studio required)
if (!(Test-Path (Join-Path $toolsDir 'bin\sdkmanager.bat'))) {
  New-Item -ItemType Directory -Force -Path $toolsDir | Out-Null
  Download 'https://dl.google.com/android/repository/commandlinetools-win-11076708_latest.zip' $toolsZip
  $tmp = Join-Path $env:TEMP 'localcontrol-cmdline-tools'
  if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
  Expand-Archive -Path $toolsZip -DestinationPath $tmp -Force
  Copy-Item (Join-Path $tmp 'cmdline-tools\*') $toolsDir -Recurse -Force
  Remove-Item $tmp -Recurse -Force
}

# Gradle 8.9 is compatible with Android Gradle Plugin 8.7.x
if (!(Test-Path (Join-Path $gradleHome 'bin\gradle.bat'))) {
  Download 'https://services.gradle.org/distributions/gradle-8.9-bin.zip' $gradleZip
  if (Test-Path $gradleHome) { Remove-Item $gradleHome -Recurse -Force }
  $tmpGradle = Join-Path $env:TEMP 'localcontrol-gradle-extract'
  if (Test-Path $tmpGradle) { Remove-Item $tmpGradle -Recurse -Force }
  New-Item -ItemType Directory -Force -Path $tmpGradle | Out-Null
  Expand-Archive -Path $gradleZip -DestinationPath $tmpGradle -Force
  Move-Item (Join-Path $tmpGradle 'gradle-8.9') $gradleHome
  Remove-Item $tmpGradle -Recurse -Force
}

$sdkManager = Join-Path $toolsDir 'bin\sdkmanager.bat'
$env:ANDROID_HOME = $sdkRoot
$env:ANDROID_SDK_ROOT = $sdkRoot
Write-Host 'Menyetujui lisensi Android SDK...'
1..30 | ForEach-Object { 'y' } | & $sdkManager --sdk_root=$sdkRoot --licenses | Out-Host
if ($LASTEXITCODE -ne 0) { throw 'Gagal memproses lisensi Android SDK.' }
Write-Host 'Memasang Android SDK Platform 35 dan Build Tools 35.0.0...'
& $sdkManager --sdk_root=$sdkRoot 'platform-tools' 'platforms;android-35' 'build-tools;35.0.0'
if ($LASTEXITCODE -ne 0) { throw 'Gagal memasang komponen Android SDK.' }

Write-Host 'Membangun APK debug...'
Push-Location (Join-Path $root 'android-helper')
try {
  & (Join-Path $gradleHome 'bin\gradle.bat') --no-daemon --stacktrace assembleDebug
  if ($LASTEXITCODE -ne 0) { throw 'Gradle gagal membangun APK.' }
} finally { Pop-Location }

$apk = Join-Path $root 'android-helper\app\build\outputs\apk\debug\app-debug.apk'
if (!(Test-Path $apk)) { throw 'Build selesai tetapi file APK tidak ditemukan.' }
Write-Host "`nSUKSES: $apk" -ForegroundColor Green
