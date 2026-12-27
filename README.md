<p align="center"><img src="assets/northwake.png" width="116" alt="Northwake"></p>
<h1 align="center">Northwake</h1>
<p align="center"><strong>One subscription. Your choice of client.</strong></p>
<p align="center"><a href="README.ru.md">По-русски</a> · <a href="https://eg5or.github.io/northwake/">Download guide</a> · <a href="releases/">Files and checksums</a> · <a href="https://github.com/eg5or/northwake/discussions">Discuss</a> · <a href="TESTING.md">Help test</a> · <a href="PRIVACY.md">Privacy</a></p>

Open-source VPN clients for a Mac that sleeps, a phone that switches networks and a TV that rarely gets a keyboard. Import a whole provider subscription and choose a server. Northwake has no built-in accounts or VPN servers.

**[Developer previews 0.1.3](releases/0.1.3/)** focus on switching servers and recovering after network changes. Use disposable test profiles. Each app has its own storage and can be installed alongside Veil. Only use one full-device VPN at a time.

## Pick a device

| Device | Try it | Source | Current limits |
|---|---|---|---|
| Mac · macOS 14+ | [0.1.3 · Apple Silicon and Intel](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.3) | [SwiftUI + Rust](https://github.com/eg5or/northwake-macos) | Ad hoc signatures. No Apple notarization. TUN requires an administrator-approved helper. |
| iPhone and iPad · 17+ | [0.1.3 · Simulator and build artifacts](https://github.com/eg5or/northwake-ios/releases/tag/v0.1.3) | [SwiftUI + Xray](https://github.com/eg5or/northwake-ios) | The unsigned archive cannot install directly on a phone. [Sign both targets](https://github.com/eg5or/northwake-ios/tree/v0.1.3#signing-for-an-iphone-or-ipad) for real VPN use. |
| Android and Android TV · 7+ | [0.1.3 · Preview APK](https://github.com/eg5or/northwake-android/releases/tag/v0.1.3) | [Kotlin + Rust](https://github.com/eg5or/northwake-android) | Debug builds for test devices. ARM64, ARMv7 and x86_64. |

## What to try in 0.1.3

- **[Android and TV](TESTING.md#android-and-tv)** · Switch servers with VPN active. The app saves the choice once the service applies the change. A switch cancels pending recovery of the old server. If the new profile fails to start, the service tries to restore the previous one. Choosing a profile while paused leaves the engine off.
- **[iPhone and iPad](TESTING.md#iphone-and-ipad)** · The app matches each switch to the tunnel extension’s reply. Check the active server after a Wi-Fi to cellular handoff. You can also cancel an individual subscription update.
- **[Mac](TESTING.md#after-sleep)** · Let Wi-Fi return slowly after sleep. Northwake waits for the physical interface and discards results from the previous network. An optional TUN check tests two HTTPS endpoints. After two failed rounds Northwake tries one reconnect.

## Where does my subscription key go?

Each client starting with [preview 0.1.2](releases/0.1.2/) pauses when a provider redirects your subscription to a different HTTPS host or port. You can check the address with your provider while the previous list remains available. Review the [data flow](PRIVACY.md) and try the [redirect test](TESTING.md#subscription-refresh) with a disposable profile.

## Start quietly on Mac

Select a node, enable auto-connect, then choose *Pin selected server*. The next launch uses your pin even if you try another exit for a session. If the pinned ID disappears, the client leaves the VPN disconnected. You can cancel the wait for Wi-Fi from the menu or widget.

Use *Settings → Northwake* to launch in the menu bar and pause live counters. Enable *Launch at login* in General separately.

## Test in public, keep credentials private

[Start a discussion](https://github.com/eg5or/northwake/discussions) with your client version, device, what changed and what you expected. For a useful comparison include connection mode, time interval, visible windows and approximate traffic volume. Leave out links, QR codes, hostnames, identifiers, private rules and raw logs.

These independent forks build on the [Veil project](https://github.com/The-Veil-Foundation). The authors of Veil and its dependencies retain their copyrights. See the app repositories for source, build scripts, changes and engine licensing. This hub is distributed under [AGPL-3.0](LICENSE).
