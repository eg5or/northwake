# Northwake preview downloads

[Выбрать устройство на русском](https://eg5or.github.io/northwake/ru/#builds) · [English device guide](https://eg5or.github.io/northwake/#builds)

Bring a disposable test subscription. These independent previews receive updates on different schedules. Each link opens the relevant release and its source archives.

| Platform | Version | File | Test constraints |
|---|---|---|---|
| macOS 14+ · Apple Silicon | [0.1.2](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.2) | `Northwake.app.zip` | Ad hoc signature. No Apple notarization. TUN requires administrator approval. |
| macOS 14+ · Intel | [0.1.2](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.2) | `Northwake-x86_64.app.zip` | Same signing limits. Cross-compiled. |
| Android and TV 7+ | [0.1.1](https://github.com/eg5or/northwake-android/releases/tag/v0.1.1) | `Northwake-0.1.1-android-debug.apk` | Development key. A change of key can prevent an in-place update. |
| iOS Simulator | [0.1.2](https://github.com/eg5or/northwake-ios/releases/tag/v0.1.2) | `Northwake-0.1.2-iOS-Simulator.app.zip` | Interface preview only. |
| iPhone and iPad 17+ | [0.1.2](https://github.com/eg5or/northwake-ios/tree/v0.1.2#signing-for-an-iphone-or-ipad) | Build and sign both targets in Xcode | The unsigned device archive is for inspection only. |

[Current SHA-256 checksums](SHA256SUMS) · [Previous 0.1.1 snapshot](0.1.1/)

On macOS run `shasum -a 256 Northwake.app.zip` with the exact file name you downloaded. Compare the full value against the corresponding line above. Stop if it differs. A checksum verifies the bytes against a published list. It does not establish an independent security audit.

### iPhone and iPad

[Version 0.1.2](https://github.com/eg5or/northwake-ios/releases/tag/v0.1.2) asks before sending your subscription to a different HTTPS host or port, protects manual server choices and filters exported logs. Real-device VPN tests still require a signed build.

## Что изменилось на Mac, iPhone и iPad

Версия 0.1.2 спрашивает разрешение, когда провайдер перенаправляет ссылку подписки на другой адрес HTTPS или порт. Нажмите на предупреждение у подписки. Разрешение можно отозвать в «Источниках». На Mac при необходимости включите ожидание TUN перед автообновлением в настройках подписок. Действующие правила маршрутизации сохраняются.

На iPhone и iPad при потере выбранного сервера в ручной группе выберите другой узел. При копировании и отправке журнала приложение скрывает известные форматы секретов. Перед публикацией проверьте результат. [Подробности для iOS](https://github.com/eg5or/northwake-ios/blob/v0.1.2/README.md#обновление-подписки-на-iphone-и-ipad)

Перед установкой на Mac сохраните запасной способ доступа к интернету. Для замены системного помощника может понадобиться пароль администратора. Архивы для iOS и Android предназначены для тестирования. [Подробности для Mac](https://github.com/eg5or/northwake-macos/blob/v0.1.2/README.ru.md)
