# XxKOCMOCxX Web PWA

The mobile web companion is served by the Windows host at `/app`.

## Features
- Installable home-screen style shell on supported mobile browsers when served from a secure context (HTTPS).
- Send files to the Windows host using the existing temporary six-digit PIN.
- Open the existing remote screen/control page.
- Service worker caches only the app shell; file uploads and remote-control traffic remain online-only.

## Run
Start the Windows host as usual, then open `http://<Windows-host>:8765/app` on the same trusted network. For iPhone Add to Home Screen and service-worker support, use a trusted HTTPS URL, for example Tailscale Serve configured on the Windows PC. Do not expose port 8765 directly to the public internet.

## Security and limitations
This is a beta convenience UI, not a security upgrade. The existing server still uses a process-wide PIN and process-wide control enable switch; it does not yet implement per-user owner approval, account roles, or audited sessions. Keep the server reachable only through a private network, share the PIN only with intended users, and disable control when finished. Test with non-sensitive files first.
