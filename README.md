# XxKOCMOCxX Remote Beta

**Beta release · Windows host · Mobile web panel: Send / Control**

XxKOCMOCxX Remote is a project for transferring files to your own Windows PC, viewing its screen, and remotely controlling it from a phone. Use it only on devices you own or with the owner's explicit permission.

## Features

- A temporary six-digit PIN is generated on every server start and displayed in the Windows console.
- **Send:** transfer files from a phone to a Windows PC.
- **Control:** view the Windows screen and send mouse/keyboard input.
- Remote input can be enabled and disabled on the Control page.
- Received files are saved to the `XxKOCMOCxX-Received` folder in the Windows user's home directory.
- Maximum file size: 100 MB per file.
- The mobile panel is available at `/app`.

## Requirements

- Windows 10/11 PC.
- Python 3.11 or newer.
- Android phone or iPhone with a modern browser.
- To connect from outside the same Wi-Fi network: Tailscale installed on both the PC and phone.

## Install on Windows

1. Install Python 3.11+ from [python.org](https://www.python.org/downloads/). During setup, enable **Add Python to PATH**.
2. Download the project: click **Code → Download ZIP** on the [repository page](https://github.com/sauranchik2-prog/XxKOCMOCxX-Remote) and extract the archive. Or clone the repository:

   ```powershell
   git clone https://github.com/sauranchik2-prog/XxKOCMOCxX-Remote.git
   cd XxKOCMOCxX-Remote
   ```

3. Open PowerShell in the project folder and run:

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

   If PowerShell blocks script activation, use Command Prompt (CMD) instead:

   ```bat
   .venv\Scripts\activate.bat
   py -m pip install -r requirements.txt
   ```

4. Start the server:

   ```powershell
   python host.py
   ```

5. Keep the console window open while using the app. It displays the local address, temporary PIN, and file storage path. Stop the server with **Ctrl+C**.

## Connect a phone on the same Wi-Fi network

1. Connect the PC and phone to the same trusted private Wi-Fi network.
2. Start `host.py` on the PC.
3. On the phone, open the address printed in the Windows console, using port `:8765` and adding `/app`. For example: `http://192.168.1.25:8765/app`. Use the actual IP address shown by your PC.
4. To send files, open the **Send** tab, enter the six-digit PIN from the console, choose files, and tap Send.
5. To view the screen, open **Control**, then tap **Open Control**. Enter the PIN on the remote-control page. Enable remote input only with the PC owner's permission.

If Windows Firewall asks for access, allow it only on private networks you trust.

## Connect from another network using Tailscale

To connect when the phone and PC are not on the same Wi-Fi network, use a private Tailscale VPN:

1. Install [Tailscale](https://tailscale.com/download) on the Windows PC and phone.
2. Sign in to the same Tailscale account on both devices (or add both devices to the same tailnet).
3. Make sure both devices appear as connected in Tailscale.
4. On Windows, find the PC's Tailscale IPv4 address in the Tailscale app (it usually starts with `100.`).
5. On the phone, open `http://TAILSCALE-IP:8765/app`, replacing `TAILSCALE-IP` with the PC's address. Example: `http://100.x.y.z:8765/app`.
6. Enter the temporary PIN displayed in the Windows console.

Tailscale provides a private network tunnel between your devices. The project server itself uses HTTP, not HTTPS. The PWA service worker is registered only over HTTPS, so PWA installation features and offline caching may not work through a Tailscale HTTP address. You can still open the web panel in your phone's browser.

## How to use it

- **Send files:** open `/app` or the root page `/`, enter the current PIN, and select files.
- **View and control the PC:** open `/remote` or choose the Control tab in `/app`.
- Received files are stored in `XxKOCMOCxX-Received` inside the Windows user's home directory.
- The PIN changes every time the server restarts.

## Build the Windows executable

In PowerShell, from the project folder, run:

```powershell
.\build_windows.ps1
```

The executable will be created in the `dist` folder.

## Android app

The Android project source is in `app/`. Open the repository in Android Studio, wait for Gradle Sync, then select **Build → Build Bundle(s) / APK(s) → Build APK(s)**. The APK is a WebView client for the Windows server; it is not a standalone remote-desktop protocol implementation.

On iPhone, you can open the web panel in Safari. Full PWA installation with a service worker requires HTTPS; this repository does not provide a native iOS app.

## Security and limitations

- Use the software only on devices you own or with the owner's explicit consent.
- Do not expose port **8765** directly to the internet or configure router port forwarding.
- For remote access, use a private VPN such as Tailscale.
- Do not share the PIN with strangers.
- The PIN is a basic access check, not a replacement for secure authentication.
- In this beta, remote-input permission is a process-wide toggle, not a separate owner approval for each session. Share access only with trusted people.
- The project has not undergone an independent security audit. Compatibility with all devices and network configurations is not guaranteed.

## Testing status

The developer tested the basic workflow on a Windows PC and Android phone: local-network connection, screen viewing, remote input when enabled, and file transfer. This does not guarantee that the project will work on every device or network configuration.
