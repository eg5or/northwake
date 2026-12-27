# Northwake preview downloads

[Выбрать устройство на русском](https://eg5or.github.io/northwake/ru/#builds) · [English device guide](https://eg5or.github.io/northwake/#builds)

Bring a disposable test subscription. These independent previews receive updates on different schedules. Each link opens the relevant release and its source archives.

| Platform | Version | File | Test constraints |
|---|---|---|---|
| macOS 14+ · Apple Silicon | [0.1.3](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.3) | `Northwake.app.zip` | Ad hoc signature. No Apple notarization. TUN requires administrator approval. |
| macOS 14+ · Intel | [0.1.3](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.3) | `Northwake-x86_64.app.zip` | Same signing limits. Cross-compiled. |
| Android and TV 7+ | [0.1.2](https://github.com/eg5or/northwake-android/releases/tag/v0.1.2) | `Northwake-0.1.2-android-debug.apk` | Development key. A change of key can prevent an in-place update. |
| iOS Simulator | [0.1.3](https://github.com/eg5or/northwake-ios/releases/tag/v0.1.3) | `Northwake-0.1.3-iOS-Simulator.app.zip` | Interface preview only. |
| iPhone and iPad 17+ | [0.1.3](https://github.com/eg5or/northwake-ios/tree/v0.1.3#signing-for-an-iphone-or-ipad) | Build and sign both targets in Xcode | The unsigned device archive is for inspection only. |

[Current SHA-256 checksums](SHA256SUMS) · [0.1.2 snapshot](0.1.2/) · [0.1.1 snapshot](0.1.1/)

On macOS run `shasum -a 256 Northwake.app.zip` with the exact file name you downloaded. Compare the full value against the corresponding line above. Stop if it differs. A checksum verifies the bytes against a published list. It does not establish an independent security audit.

### Mac

[Preview 0.1.3](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.3) waits for the physical network after wake, handles a changed address on the same interface and lets you cancel a pending login connection. It checks explicit routing targets before replacing a live profile. The release includes two builds, core source and checksums. [Test a wake or network handoff](../TESTING.md#after-sleep).

### iPhone and iPad

[Version 0.1.3](https://github.com/eg5or/northwake-ios/releases/tag/v0.1.3) waits for the tunnel extension to confirm each profile switch, narrows IPv4 route exclusions to referenced exits and adds cancellation for individual subscription updates. A signed device build is required to exercise the tunnel.

### Android and TV

[Version 0.1.2](https://github.com/eg5or/northwake-android/releases/tag/v0.1.2) adds explicit redirect approval and revocation for each subscription. Permissions stay on the device. When importing from a phone the TV asks separately. Use the debug APK on a test device, with disposable profiles.

## Что изменилось на Mac в версии 0.1.3

Клиент ждёт появления сети после сна, замечает смену адреса и не перезапускает туннель из-за результата проверки прежней сети. Ожидание автоподключения при входе можно отменить в меню или виджете. Если в правиле указан пропавший сервер, приложение предупреждает до замены работающей конфигурации.

## Что изменилось на iPhone и iPad в версии 0.1.3

Расширение подтверждает смену сервера после запуска ядра с новыми настройками. Можно отменить обновление одной подписки. Для теста VPN на устройстве нужна подпись приложения и расширения в Xcode. [Проверка смены сервера](https://github.com/eg5or/northwake-ios/blob/v0.1.3/README.md#смена-сервера-и-восстановление).

## Что изменилось в версии 0.1.2

Версия 0.1.2 спрашивает разрешение, когда провайдер перенаправляет ссылку подписки на другой адрес HTTPS или порт. Нажмите на предупреждение у подписки. Разрешение можно отозвать в «Источниках». На Mac при необходимости включите ожидание TUN перед автообновлением в настройках подписок. Действующие правила маршрутизации сохраняются.

На iPhone и iPad при потере выбранного сервера в ручной группе выберите другой узел. При копировании и отправке журнала приложение скрывает известные форматы секретов. Перед публикацией проверьте результат. [Подробности для iOS](https://github.com/eg5or/northwake-ios/blob/v0.1.2/README.md#обновление-подписки-на-iphone-и-ipad)

На Android и ТВ откройте меню подписки, чтобы проверить новый адрес или отозвать разрешение. При передаче ссылки с телефона на телевизор разрешения на перенаправления не переносятся. [Подробности для Android и ТВ](https://github.com/eg5or/northwake-android/blob/v0.1.2/README.ru.md#если-подписка-меняет-адрес)

Перед установкой на Mac сохраните запасной способ доступа к интернету. Для замены системного помощника может понадобиться пароль администратора. Архивы для iOS и Android предназначены для тестирования. [Подробности для Mac](https://github.com/eg5or/northwake-macos/blob/v0.1.3/README.ru.md)
