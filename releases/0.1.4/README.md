## Northwake 0.1.4 · Starting and switching servers

Use a disposable subscription and keep another way to get online. Compare the saved selection, the server shown as active and the route to a test service you control. A local confirmation alone cannot verify the route.

| Test build | What to try |
|---|---|
| [Mac · macOS 14+](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.4) | Switch A → B → A quickly. The app checks the core’s selection before saving it. The server pinned for login stays independent. |
| [iPhone and iPad · 17+](https://github.com/eg5or/northwake-ios/releases/tag/v0.1.4) | Try Connect or change the member of an active manual group. The app waits for the extension to confirm the server and profile revision. Tapping a row while disconnected still selects immediately. |
| [Android and Android TV · 7+](https://github.com/eg5or/northwake-android/releases/tag/v0.1.4) | Start with the VPN off. The VPN service uses a one-time ID to retrieve the configuration from app memory. If the process ends or the request expires before delivery, connect again. |

Mac builds use ad hoc signatures without Apple notarization. TUN needs administrator approval. The iOS simulator previews the interface. For a device, [sign the app and tunnel extension](https://github.com/eg5or/northwake-ios/tree/v0.1.4#signing-for-an-iphone-or-ipad). Android uses a debug APK. Recovery can interrupt traffic or require manual reconnection. These previews still need testing on physical devices.

[Testing guide](https://github.com/eg5or/northwake/blob/v0.1.4/TESTING.md) · [SHA-256](https://github.com/eg5or/northwake/blob/v0.1.4/releases/SHA256SUMS) · [Report a result without credentials or raw logs](https://github.com/eg5or/northwake/discussions)

## Northwake 0.1.4 · Запуск VPN и смена сервера

Используй тестовую подписку и оставь запасной способ выйти в интернет. Сравни сохранённый выбор, активный сервер и маршрут запроса до своего тестового сервиса.

- На **[Mac](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.4)** быстро переключись A → B → A. Клиент сверяет выбор с ядром перед сохранением. Сервер для входа в систему закрепляется отдельно.
- На **[iPhone и iPad](https://github.com/eg5or/northwake-ios/releases/tag/v0.1.4)** подключись через меню или смени участника активной ручной группы. Клиент сохранит выбор после подтверждения сервера и версии профиля от расширения. При отключённом VPN нажатие на строку сразу сохраняет выбор.
- На **[Android и Android TV](https://github.com/eg5or/northwake-android/releases/tag/v0.1.4)** начни с выключенного VPN. Служба забирает конфигурацию из памяти приложения по одноразовому идентификатору. Если процесс завершился или срок запроса истёк до получения конфигурации, подключись снова.

Сборки для Mac подписаны ad hoc без нотариального заверения Apple. Для TUN нужно подтверждение администратора. Симулятор iOS показывает только интерфейс. Для установки на устройство [подпиши приложение и расширение](https://github.com/eg5or/northwake-ios/tree/v0.1.4#signing-for-an-iphone-or-ipad). Для Android доступен отладочный APK. При восстановлении возможен перерыв связи, иногда нужно подключиться вручную. Сборкам ещё нужны проверки на устройствах.

[Сценарии проверки](https://github.com/eg5or/northwake/blob/v0.1.4/TESTING.md#ru) · [Контрольные суммы](https://github.com/eg5or/northwake/blob/v0.1.4/releases/SHA256SUMS) · [Обсуждения](https://github.com/eg5or/northwake/discussions). Не публикуй адреса, QR-коды, ссылки подписок и журналы.
