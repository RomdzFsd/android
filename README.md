# LocalControl Auto Edge — prototype 0.2 (Windows build helper)

Proyek ini masih prototype. Android Studio dan kabel USB tidak diperlukan untuk proses build/install, tetapi Windows perlu internet satu kali untuk mengunduh JDK/Android SDK command-line tools/Gradle serta dependency Gradle.

## 1. Build APK tanpa Android Studio

1. Ekstrak ZIP ini.
2. Pastikan Java JDK 17 tersedia. Jika belum, buka CMD dan jalankan:
   `winget install EclipseAdoptium.Temurin.17.JDK`
   Setelah instalasi, tutup dan buka CMD lagi.
3. Double-click `BUILD_APK.bat`.
4. Tunggu unduhan Android command-line tools, Gradle, Android SDK Platform 35, dan Build Tools. Build pertama bisa cukup lama.
5. APK hasil build ada di:
   `android-helper\app\build\outputs\apk\debug\app-debug.apk`

Script menyimpan SDK dan Gradle di folder proyek (`.android-sdk` dan `.gradle-8.9`). Tidak memasang Android Studio.

## 2. Install lewat Wireless Debugging

Di HP: Developer options > Wireless debugging, aktifkan dan pastikan HP serta laptop ada di jaringan Wi-Fi yang sama.

Di CMD Windows, gunakan adb yang sudah ada. Contoh sesuai setup sebelumnya (sesuaikan port dari layar Wireless debugging):

```bat
"E:\Downlaods\android_dex_win\android_dex_win\Build_copy\adb-windows\adb.exe" devices
"E:\Downlaods\android_dex_win\android_dex_win\Build_copy\adb-windows\adb.exe" install "android-helper\app\build\outputs\apk\debug\app-debug.apk"
```

Buka aplikasi **LocalControl Helper** di HP lalu tekan **Start helper**. Izinkan notifikasi jika diminta.

## Status dan batasan penting

- APK ini hanya helper pelapor posisi/edge melalui TCP port 27184.
- Prototype Windows masih memakai `adb shell input` untuk input Android; gerakan mouse masih berupa swipe pendek, belum native pointer dan mungkin terasa patah-patah.
- Helper harus dijalankan manual setelah instalasi. Auto-start belum dibuat.
- Koneksi helper menggunakan IP Wi-Fi HP dan port 27184; ADB Wireless Debugging memakai port berbeda.
- Ini belum setara InputShare/Universal Control. Tujuan tahap ini adalah memvalidasi build, instalasi, koneksi helper, dan perpindahan edge dasar.

## Windows controller

Install Python 3.10+ lalu:

```powershell
py -m pip install -r requirements.txt
```

Lihat opsi:

```powershell
py windows\localcontrol.py --help
```

Jangan jalankan script sebagai Administrator kecuali memang diperlukan; capture input di desktop UAC mungkin tidak berfungsi.

## 3. Build APK di cloud (tanpa Android SDK di laptop)

1. Buat repository GitHub baru (boleh Private).
2. Ekstrak isi ZIP ini, lalu upload **isi folder proyek** ke root repository. Pastikan folder `android-helper` dan `.github` berada di root repository.
3. Buka tab **Actions** di repository.
4. Pilih workflow **Build LocalControl Helper APK**.
5. Klik **Run workflow** lalu konfirmasi **Run workflow**.
6. Tunggu job selesai dengan tanda hijau.
7. Buka hasil run, cari bagian **Artifacts**, lalu unduh `LocalControl-Helper-debug`.
8. Ekstrak ZIP artifact; di dalamnya ada `app-debug.apk`.

Build dijalankan di runner GitHub, sehingga SDK/Gradle diunduh di cloud, bukan di laptop. GitHub mungkin meminta verifikasi akun atau mengaktifkan Actions.

