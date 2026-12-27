# Northwake preview downloads

[Выбрать устройство на русском](https://eg5or.github.io/northwake/ru/#builds) · [English device guide](https://eg5or.github.io/northwake/#builds)

These developer previews ship separately for each platform. Use a disposable test subscription. For iPhone or iPad, follow the signing guide below.

| Platform | Version | File | Test constraints |
|---|---|---|---|
| macOS 14+ · Apple Silicon | [0.1.4](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.4) | `Northwake.app.zip` | Ad hoc signature. No Apple notarization. TUN requires administrator approval. |
| macOS 14+ · Intel | [0.1.4](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.4) | `Northwake-x86_64.app.zip` | Same signing limits. Cross-compiled. |
| Android and TV 7+ | [0.1.3](https://github.com/eg5or/northwake-android/releases/tag/v0.1.3) | `Northwake-0.1.3-android-debug.apk` | Development key. A change of key can prevent an in-place update. |
| iOS Simulator | [0.1.4](https://github.com/eg5or/northwake-ios/releases/tag/v0.1.4) | `Northwake-0.1.4-iOS-Simulator.app.zip` | Interface preview only. |
| iPhone and iPad 17+ | [0.1.4](https://github.com/eg5or/northwake-ios/tree/v0.1.4#signing-for-an-iphone-or-ipad) | `Northwake-0.1.4-iOS-Unsigned.app.zip` | For inspection only. Build and sign both targets in Xcode to install on a device. |

[Current SHA-256 checksums](SHA256SUMS) · [0.1.3 snapshot](0.1.3/) · [0.1.2 snapshot](0.1.2/) · [0.1.1 snapshot](0.1.1/)

On macOS run `shasum -a 256 Northwake.app.zip` with the exact file name you downloaded. Compare the full value against the corresponding line above. Stop if it differs. A checksum verifies the bytes against a published list. It does not establish an independent security audit.

To compare a single archive offline from a trusted checkout of this repository, run `python3 scripts/check-releases.py --file ~/Downloads/Northwake.app.zip`. Use the original release filename. The check reads the archive locally without extracting or installing it. A match only confirms the bytes listed in this checkout.

### Mac

[Preview 0.1.4](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.4) checks the selected server through the core’s local `/health` endpoint after startup. For a live switch it reads the selector back before saving your choice. Switches run one at a time and only the latest queued choice is kept. Browsing with the arrow keys or trying a rejected profile leaves the saved server unchanged. The login pin stays independent.

Before replacing the local proxy, Northwake waits for the old process to exit. A failed restart can still interrupt traffic and require manual reconnection. [Test a server switch](../TESTING.md#mac-server-switching) or [a slow wake](../TESTING.md#after-sleep).

### iPhone and iPad

[Version 0.1.4](https://github.com/eg5or/northwake-ios/releases/tag/v0.1.4) saves your choice only after the extension confirms the requested server and profile revision. This applies when you choose **Connect**, switch servers while connected or change the member of an active manual group. A tap while disconnected still selects immediately. Holding the shield to cancel cannot turn into a new connection if the attempt ends during the hold.

On a fresh start the extension rechecks the profile before starting the engine. If restoring the previous routes fails, it retries once. You may still need to reconnect. Log filters can miss private details. Review exports before sharing. [Testing a signed build on a device](../TESTING.md#iphone-and-ipad) is still pending.

### Android and TV

[Version 0.1.3](https://github.com/eg5or/northwake-android/releases/tag/v0.1.3) waits for the VPN service to apply a switch before saving the new server. If startup fails, the service tries to restore the previous profile. A delayed reconnect for the old server is cancelled when switching. While paused, the service records the choice without starting the engine. [Test a switch](../TESTING.md#android-and-tv).

## Что изменилось на Android и Android TV в версии 0.1.3

При работающем VPN приложение сохраняет выбор сервера после подтверждения от службы VPN. Если новый профиль не запустился, служба пробует вернуть прежний. При переключении отменяется отложенная попытка восстановить старое соединение. На паузе меняется только профиль, ядро не запускается. Используй отладочный APK на тестовом устройстве.

## Как проверить один архив

Из корня доверенной копии этого репозитория запусти `python3 scripts/check-releases.py --file ~/Downloads/Northwake.app.zip`. Подставь нужный путь и сохрани исходное имя файла. Проверка сверит SHA-256 с локальным списком без сети, распаковки и установки. Если сумма отличается, остановись и сверь версию. Совпадение не заменяет проверку подписи разработчика.

## Что изменилось на Mac в версии 0.1.4

После запуска клиент сверяет выбранный сервер с ответом ядра на локальный запрос `/health`. При смене сервера без перезапуска он считывает выбор из ядра и только после подтверждения сохраняет его. Переключения выполняются по очереди. Из ожидающих запросов остаётся последний. Перемещение стрелками и отклонённый профиль не меняют сохранённый выбор. Сервер для входа в систему закрепляется отдельно.

Перед заменой локального прокси клиент ждёт завершения старого процесса. Если новое ядро не запустится, может понадобиться подключение вручную. [Как проверить переключение](../TESTING.md#ru).

Перед установкой на Mac сохрани запасной способ доступа к интернету. Для замены системного помощника может понадобиться пароль администратора. [Подробности для Mac](https://github.com/eg5or/northwake-macos/blob/v0.1.4/README.ru.md)

## Что изменилось на iPhone и iPad в версии 0.1.4

Клиент сохраняет выбор, когда расширение подтверждает нужный сервер и версию профиля. Это касается подключения через меню, смены сервера на ходу и выбора участника активной ручной группы. При выключенном VPN нажатие на строку сразу сохраняет выбор. Если попытка подключения завершится, пока ты удерживаешь щит для отмены, новое подключение не начнётся.

Перед запуском ядра расширение повторно проверяет профиль. Если вернуть прежние маршруты не удалось, оно повторяет попытку один раз. Иногда понадобится подключиться вручную. Фильтр журнала может пропустить личные данные, поэтому проверь текст перед отправкой. Подписанную сборку на устройстве ещё не проверяли. [Проверка смены сервера](https://github.com/eg5or/northwake-ios/blob/v0.1.4/README.md#смена-сервера-и-восстановление).

## Выпуск 0.1.2

В [версии 0.1.2](0.1.2/) все три клиента начали запрашивать разрешение на отправку ссылки подписки другому получателю по HTTPS. На Mac появилась возможность отложить автообновление до подключения TUN. [Инструкция для iOS 0.1.2](https://github.com/eg5or/northwake-ios/blob/v0.1.2/README.md#обновление-подписки-на-iphone-и-ipad) · [Инструкция для Android и ТВ 0.1.2](https://github.com/eg5or/northwake-android/blob/v0.1.2/README.ru.md#если-подписка-меняет-адрес)
