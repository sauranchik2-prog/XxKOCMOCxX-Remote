# iOS companion apps (prototype source)

This folder contains two independent SwiftUI app entry points intended for separate Xcode app targets:

- **Send** — opens the existing Windows file-transfer page at `/`.
- **Control** — opens the existing Windows remote-view page at `/remote`.

## Device target

The intended hardware range is iPhone 11 through iPhone 16 Pro Max. The source uses SwiftUI and WKWebView with an iOS 13 deployment target as a starting point. This is a device-family target, not a promise that every iOS release/device combination has been tested.

## Create the Xcode projects

On a Mac with Xcode:

1. Create a new iOS App project named `XxKOCMOCxXSend`, Interface **SwiftUI**, Language **Swift**. Set iOS Deployment Target to **13.0**.
2. Replace the generated app source with `Send/XxKOCMOCxXSendApp.swift`.
3. Create a second iOS App project named `XxKOCMOCxXControl`, also SwiftUI/Swift, deployment target **13.0**, and use `Control/XxKOCMOCxXControlApp.swift`.
4. Build and test on physical iPhones across the intended range. WKWebView file-picker behavior and remote-screen performance need device testing.
5. For distribution, configure signing with the owner's Apple Developer account and use TestFlight or App Store Connect.

## Important limitations

- These are source prototypes, not signed IPA files. IPA compilation/signing requires macOS, Xcode, and the developer's signing credentials.
- Both apps are clients for the existing Windows host; they do not replace or install the Windows server.
- Connect through a private encrypted VPN such as Tailscale. Do not expose the Windows host port directly to the public internet.
- The current Windows beta uses a shared temporary PIN and does **not** yet implement owner-side approval for each remote user. The Control app must not be distributed as a secure multi-user service until that server-side approval/session system is implemented and tested.
- The existing Windows host serves plain HTTP on its local interface. The VPN tunnel protects traffic only while devices are connected through that private network.
