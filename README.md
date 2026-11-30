# XxKOCMOCxX Remote — LAN file transfer starter

This project is a consent-based local-network file transfer starter for a Windows PC and Android phone.

## What this milestone does
- Windows host serves a small web page on the local Wi-Fi network.
- Android can open the page in Chrome and upload files to the Windows host.
- Files are saved in a dedicated `Received` folder.
- The host displays a one-time pairing PIN in its console; uploads require that PIN.
- The server binds to the local network only when explicitly started.
- No background service, stealth, remote shell, screen capture, or unattended control.

This is a file-transfer milestone, not a full remote desktop implementation.

## Requirements
- Windows 10/11
- Python 3.11+
- Both devices on the same trusted Wi-Fi network

## Run from source
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python host.py
```

The console prints the host's LAN address and a temporary PIN. On Android, open
`http://HOST-IP:8765`, enter the PIN, choose files, and upload.

Stop the host with Ctrl+C. Do not expose port 8765 to the internet or use public Wi-Fi.

## Build a Windows EXE
```powershell
pip install pyinstaller
pyinstaller --onefile --name XxKOCMOCxX-Remote host.py
```
The EXE is written to `dist\XxKOCMOCxX-Remote.exe`.

## Android
An Android Studio project is in `android/`. Open that folder in Android Studio, allow
Gradle sync, then choose Build > Build Bundle(s) / APK(s) > Build APK(s).
The APK will be at `android/app/build/outputs/apk/debug/app-debug.apk`.
Enter the Windows host URL shown in its console (for example `http://192.168.1.10:8765`).
The Android app opens the same LAN transfer page and supports selecting multiple files.

## Security notes
- Use only with devices and files whose owners have authorized the transfer.
- The PIN is temporary and printed only on the host console.
- The service is intended for a trusted private Wi-Fi network.
- Received filenames are sanitized; uploads are size-limited.
