## Northwake 0.1.3 · Which server is active?

Switch from server A to B, then change networks or wake the device. Does your traffic still use B?

| Test build | What changed |
|---|---|
| [Mac · macOS 14+](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.3) | After wake, Northwake waits for the physical network and discards checks from the old network. You can cancel a pending login connection. |
| [iPhone and iPad · 17+](https://github.com/eg5or/northwake-ios/releases/tag/v0.1.3) | The app matches each switch to the tunnel extension’s reply. You can also cancel one subscription update. |
| [Android and Android TV · 7+](https://github.com/eg5or/northwake-android/releases/tag/v0.1.3) | With VPN active, the app saves B after the service applies it. Switching cancels pending recovery of A. If B fails to start, the service tries to restore A. While paused, only the profile choice changes. |

Use a test subscription. Mac builds have ad hoc signatures without Apple notarization. TUN needs administrator approval. For VPN on iOS, [sign both targets](https://github.com/eg5or/northwake-ios/tree/v0.1.3#signing-for-an-iphone-or-ipad). The simulator previews the interface only. Android uses a debug APK.

Compare the saved choice, the active server and the route to your test service. [Testing guide](https://github.com/eg5or/northwake/blob/v0.1.3/TESTING.md) · [SHA-256](https://github.com/eg5or/northwake/blob/v0.1.3/releases/SHA256SUMS) · [Share a result without credentials or logs](https://github.com/eg5or/northwake/discussions)

## Northwake 0.1.3 · Какой сервер работает?

Переключись с сервера A на B, а затем смени сеть или разбуди устройство. Проверь, идёт ли трафик через B.

- **[Mac](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.3)** после сна ждёт появления сети и отбрасывает результаты проверок прежнего подключения. Ожидание автоподключения при входе можно отменить.
- **[iPhone и iPad](https://github.com/eg5or/northwake-ios/releases/tag/v0.1.3)** сверяют ответ VPN-расширения с конкретным запросом на смену сервера. Можно отменить обновление отдельной подписки.
- На **[Android и Android TV](https://github.com/eg5or/northwake-android/releases/tag/v0.1.3)** при активном VPN клиент сохраняет B после подтверждения от службы VPN. Переключение отменяет отложенное восстановление A. Если B не запустился, служба пробует вернуть A. На паузе меняется только профиль без запуска ядра.

Используй тестовую подписку. Сборки для Mac подписаны ad hoc и не прошли нотариальное заверение Apple. Для TUN нужно подтверждение администратора. На iPhone и iPad нужна [подпись приложения и расширения](https://github.com/eg5or/northwake-ios/tree/v0.1.3#signing-for-an-iphone-or-ipad). Симулятор показывает только интерфейс. Для Android доступен отладочный APK `Northwake-0.1.3-android-debug.apk`.

Сравни сохранённый выбор, активный сервер и маршрут до своего тестового сервиса. В [обсуждениях](https://github.com/eg5or/northwake/discussions) укажи версию ОС и результат. Не публикуй адреса, QR-коды, ссылки подписок и журналы. [Сценарии проверки](https://github.com/eg5or/northwake/blob/v0.1.3/TESTING.md#ru) · [Сборки и контрольные суммы](https://github.com/eg5or/northwake/tree/v0.1.3/releases)
