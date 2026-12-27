### Which server gets your subscription key?

A provider may redirect an update to a different host. That request can carry the key inside the URL. Northwake 0.1.2 lets you review the new HTTPS host and port first. Check with the provider before approving it. The previous list stays available while you decide.

**Choose a test build**

| Platform | What to try | Before you start |
|---|---|---|
| [Mac · 14+](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.2) | Review redirects and optionally defer background updates until TUN connects. | Ad hoc builds for Apple Silicon and Intel. No Apple notarization. The TUN helper needs administrator approval. |
| [iPhone and iPad · 17+](https://github.com/eg5or/northwake-ios/releases/tag/v0.1.2) | Test a manual group losing its selected member. Check an unavailable DNS or route destination. | Simulator preview. The unsigned device build requires your own signing and provisioning. |
| [Android and TV · 7+](https://github.com/eg5or/northwake-android/releases/tag/v0.1.2) | Check approvals on a second device and revoke them from the subscription menu. | Debug APK. Use a disposable profile on a test device. TV pairing uses HTTP on your local network. |

These are independent Veil forks. Bring your own test subscription. Real-world recovery and mobile VPN behaviour still need testing. For a useful report, share the client version, device and outcome. Leave out links, QR codes, hostnames and logs.

[Testing guide](https://github.com/eg5or/northwake/blob/v0.1.2/TESTING.md) · [Checksums](https://github.com/eg5or/northwake/blob/v0.1.2/releases/SHA256SUMS) · [Join the existing discussion](https://github.com/eg5or/northwake/discussions/1)

### Что проверить в версии 0.1.2

Теперь все три клиента спрашивают разрешение перед отправкой ссылки подписки на новый адрес HTTPS или порт. Сверьте адрес с провайдером, прежде чем отправить ключ. В меню подписки или в «Источниках» разрешение можно отозвать. Для проверки используйте тестовый профиль. Сборка для iPhone требует подписи, Android APK предназначен для отладки, а приложения для Mac пока не прошли нотариальное заверение Apple.

[Выбрать устройство и узнать ограничения](https://eg5or.github.io/northwake/ru/#builds)
