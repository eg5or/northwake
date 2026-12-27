<p align="center"><img src="assets/northwake.png" width="116" alt="Northwake"></p>
<h1 align="center">Northwake</h1>
<p align="center"><a href="README.md">English</a> · <a href="https://eg5or.github.io/northwake/ru/">Выбрать сборку</a> · <a href="releases/0.1.1/">Сборки 0.1.1 и SHA-256</a> · <a href="https://github.com/eg5or/northwake/discussions">Обсуждения</a> · <a href="TESTING.md">Как тестировать</a> · <a href="PRIVACY.md">Приватность</a></p>

Открытые VPN-клиенты для ноутбука, телефона и телевизора. Вставь ссылку подписки целиком и выбери сервер. Подписку и доступ к сети предоставляет твой оператор VPN. Учётной записи Northwake нет.

**Пока это тестовые версии.** Используй отдельные тестовые профили. Данные хранятся отдельно от Veil. Перед подключением отключи другой полнотуннельный VPN.

| Устройство | Сборки и код | Что учесть |
|---|---|---|
| Mac с macOS 14+ | [Apple Silicon и Intel](https://github.com/eg5or/northwake-macos/releases) · [Код](https://github.com/eg5or/northwake-macos) | Подпись ad hoc без нотариального заверения Apple. Для TUN нужен системный помощник и подтверждение администратора. |
| iPhone и iPad с версией 17+ | [Симулятор и архив](https://github.com/eg5or/northwake-ios/releases) · [Код](https://github.com/eg5or/northwake-ios) | На устройство нужна [подпись приложения и VPN-расширения](https://github.com/eg5or/northwake-ios#signing-for-an-iphone-or-ipad). Архив Unsigned напрямую на телефон не устанавливается. |
| Android и Android TV с версии 7 | [Тестовый APK](https://github.com/eg5or/northwake-android/releases) · [Код](https://github.com/eg5or/northwake-android) | Отладочная сборка для ARM64, ARMv7 и x86_64. |

### Что попробовать на Mac

- **Закрепи сервер для входа.** Выбери узел, открой «Настройки → Northwake», включи автоподключение и нажми «Закрепить выбранный сервер». Теперь можно на время переключаться между узлами. Если закреплённый сервер исчезнет, автоматическое подключение остановится.
- **Проверь VPN после сна.** В режиме TUN можно включить проверку интернета по HTTPS. Если обе контрольные страницы дважды недоступны, клиент один раз попробует переподключиться.
- **Убери окно с рабочего стола.** Включи запуск в строке меню, а в разделе «Основные» включи «Запускать при входе». Обновление счётчиков можно поставить на паузу.

В [обсуждениях](https://github.com/eg5or/northwake/discussions) полезны сведения о модели устройства, версии ОС, режиме и условиях проверки. Не публикуй ссылки подписок, QR-коды, адреса серверов, идентификаторы устройств и полные журналы.

Northwake — независимые форки [Veil](https://github.com/The-Veil-Foundation). Авторы исходного кода сохраняют свои права. [Лицензия AGPL-3.0](LICENSE).
