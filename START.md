# Connect for the first time with Northwake 0.1.4

[По-русски](START.ru.md)

This is a preview. Get a disposable test subscription from your VPN provider. Keep your existing client configured and make sure you have another way to reach the internet, such as a phone with mobile data.

## Get ready

1. Choose [a build for your device](releases/0.1.4/) and compare its SHA-256 with the [0.1.4 checksums](releases/0.1.4/SHA256SUMS). Stop if they differ. You can also [inspect the package offline](releases/README.md#inspect-a-download-without-installing-it).
2. Copy the **full HTTPS subscription URL** from your provider, including all parameters. You can refresh the server list with this link. A link starting with `vless://` or `ss://` adds a single profile.
3. Treat the URL and QR code like a password. Keep them out of public posts, screenshots and logs. If Northwake asks for permission to send a key to another address, confirm the destination host and port with your provider first.

## Add a subscription

### Mac running macOS 14 or later

Choose the [Apple Silicon or Intel archive](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.4). Both use ad hoc signatures and lack Apple notarization. If macOS blocks launch, you can [build from source](https://github.com/eg5or/northwake-macos/tree/v0.1.4#build-and-verify).

Choose **Add Server**, paste the link, check for the **Subscription** label and choose **Add**.

### iPhone or iPad running iOS or iPadOS 17 or later

The [simulator build](https://github.com/eg5or/northwake-ios/releases/tag/v0.1.4) shows only the interface. The unsigned device archive requires signing before installation. Use Xcode on a Mac to [sign the app and its tunnel extension](https://github.com/eg5or/northwake-ios/tree/v0.1.4#signing-for-an-iphone-or-ipad). Your team needs Network Extensions and App Groups capabilities.

Tap **Add subscription → Paste from clipboard**. Check for the **Subscription** label and tap **Add**.

### Android and Android TV 7 or later

Use the same [debug APK](https://github.com/eg5or/northwake-android/releases/tag/v0.1.4) on your phone or TV. Android may refuse an update if the signing key changes.

- **Phone** — Paste the link under **Add by URL** and tap **Add subscription**.
- **TV** — Choose **Enter a link**, paste the URL and choose **Add subscription**.

To transfer by QR code, choose **Receive from phone** on the TV. This sends data over unencrypted HTTP, so only use it on a trusted home network. On an Android phone with the subscription already added, open Northwake, tap **+ → Scan QR** and scan the TV code. Everything is selected by default. Deselect everything except the subscription you want to transfer, then tap **Send**.

## Connect and verify the route

Add each subscription separately and check the server lists against your provider’s account page. Copy any custom rules and DNS settings manually. Review the exceptions and target servers under **Routing** on Mac, iPhone, iPad, Android or TV.

**Disconnect your previous VPN** before starting the new tunnel. Select a server in Northwake.

- **Mac** — Choose **TUN → Connect**. An administrator must approve helper installation. Proxy mode only covers applications that use the system proxy.
- **iPhone and iPad** — Hold the shield until the ring fills and allow the system to add the VPN configuration.
- **Android and TV** — Make sure **Proxy-only mode** is off in Settings. Choose **Connect** and approve the VPN prompt.

Check that your exit IP matches the selected server using your provider’s test page. If you have exceptions, also try a site that should open directly.

**Lost internet access?** Disconnect Northwake, reconnect your previous VPN and check again. Northwake does not start your old client automatically.

## Optional Mac startup

After testing TUN manually, select the server you want at login. Under **Settings → Northwake**, turn on **Auto-connect on launch**, click **Pin selected server** and turn on **Start in menu bar**. Then enable **Launch at login** under **General**. Disable automatic startup in other VPN clients to avoid competing connections. If your pinned server disappears, auto-connect pauses until you choose another server and update or remove the pin.

[FAQ](https://eg5or.github.io/northwake/#faq) · [Test switching and recovery after sleep](TESTING.md) · [Privacy](PRIVACY.md)
