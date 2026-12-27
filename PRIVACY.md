# Data flow and limits

Northwake is a client. Your chosen provider operates the VPN. The project does not supply access accounts or proxy servers. A working connection indicator cannot prove an exit location, a privacy guarantee or the absence of DNS leaks.

- Treat subscription URLs, QR codes and profiles as credentials. The app contacts your subscription endpoint to import and refresh servers. Requests can carry the user agent and, depending on settings, a device identifier. A provider may redirect updates.
- On Mac, iPhone, iPad, Android and Android TV, each client starting with 0.1.2 asks before sending a subscription URL to a different HTTPS origin. It stores approved origins per subscription in local app data. A URL may contain a private key in its path or query. Approval allows that destination to receive it again during future updates. Revoke permissions in Sources or in the subscription menu. The first request to a manually supplied HTTP URL still uses plain HTTP.
- Mac 0.1.3 uses the local interface name, addresses, gateway and resolver information to detect a network change. This comparison is in memory. The physical interface name may appear separately in diagnostics. An HTTP subscription starts without device headers, HWID or custom User-Agent. Its URL is still visible on the network.
- The optional Mac setting to wait for TUN applies to automatic subscription updates. Split routing can still send traffic directly. Manual updates, community lists, geodata and app checks are separate.
- The Mac app uses the login Keychain for subscription URLs where available. Its local store still contains server credentials. Protect local files and backups. Removing an app does not guarantee removal of every profile or Keychain item.
- Latency checks contact network endpoints. Optional Mac wake checks contact Apple and Cloudflare. Those services can see the source address. Routing rules affect where a request travels. Optional list downloads and update checks contact the configured sources.
- Starting with iOS 0.1.1, the app’s Copy buttons request a local pasteboard item with a one-minute expiry. The system Share sheet and manual text selection are separate. Treat copied links as credentials even while on your own device.
- On iOS 0.1.2, local preferences contain approved HTTPS origins and a digest of the source URL for each approval. The log export filter can miss secrets in unstructured text. Review reports before sharing. Raw logs are visible in the app.
- Android 0.1.2 saves approvals with the local subscription. Refreshing a community list stops on a change of origin. The log viewer filters common credentials, but unusual secrets can survive filtering. Check the exported text.
- Android TV pairing sends profile data over HTTP on the local network. Redirect approvals stay on the original device. Only pair on a trusted network. Developer and debug builds should use test credentials.
- GitHub hosts the source and downloads and can log requests. GitHub download counters count requests, including automation. They do not measure installed devices or active users.

If a subscription link becomes public, ask your provider to revoke or rotate it. Never send live credentials to project maintainers.
