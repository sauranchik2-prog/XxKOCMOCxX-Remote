# XxKOCMOCxX Remote Beta

**БЕТА-ВЕРСИЯ**

XxKOCMOCxX Remote Beta is a consent-based remote access and file-transfer prototype for a Windows PC and an Android phone over a trusted local Wi-Fi network.

## Project status and testing

**The current beta has been practically tested by the developer on a Windows PC and an Android phone.** The following functions were confirmed working in that test setup:

- Connecting the Android phone to the Windows host over the local network.
- Viewing the Windows screen from the phone.
- Sending mouse and keyboard input when remote control is explicitly enabled.
- Enabling and disabling remote input from the phone.
- Uploading files from Android to the Windows computer.

These results apply to the tested setup only. Compatibility and stability on other devices, operating-system versions, and network configurations have not been independently verified.

## Features

- Temporary six-digit pairing PIN displayed in the Windows console.
- File transfer page: `http://HOST-IP:8765`.
- Remote screen and controls: `http://HOST-IP:8765/remote`.
- Remote mouse and keyboard input with a separate enable/disable control.
- Multiple file uploads to the Windows `XxKOCMOCxX-Received` folder.
- Upload limit: 100 MB per file.

## Requirements

- Windows PC
- Android phone
- Python 3.11+
- Both devices on the same trusted private Wi-Fi network

## Run from source

Open PowerShell in the project folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python host.py
```

The console displays the host's local network address and temporary PIN.

On Android, open the file-transfer URL or add `/remote` to view and control the Windows screen. Enter the temporary PIN. Remote input remains disabled until you explicitly enable it from the remote page.

Stop the server with `Ctrl+C`.

## Build the Windows executable

Run the included PowerShell build script:

```powershell
.\build_windows.ps1
```

The executable is created in the `dist` folder.

## Android app

The Android Studio project is in `app/`. Open the repository in Android Studio, allow Gradle sync, then select **Build > Build Bundle(s) / APK(s) > Build APK(s)**.

The APK is a lightweight WebView client for the Windows host. It is not a standalone native remote-desktop protocol implementation.

## Security and limitations

- Use only on devices you own or are explicitly authorized to administer.
- Keep both devices on a trusted private Wi-Fi network.
- Do not expose port 8765 directly to the public internet.
- The temporary PIN is an access check, not a substitute for encrypted transport or hardened authentication.
- This is a beta prototype, not a security-audited remote-access product.
