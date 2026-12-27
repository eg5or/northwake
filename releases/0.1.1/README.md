# Northwake 0.1.1 · Device guide

[На русском](#на-русском) · [SHA-256](SHA256SUMS) · [Test checklist](../../TESTING.md) · [Report a result](https://github.com/eg5or/northwake/discussions/1)

Preview builds for test devices and disposable profiles. Keep another way to get online. The apps do not include a VPN provider. The links below open the release notes and files for the exact version.

| Your device | Pick this file | What to expect |
|---|---|---|
| [Mac with M-series chip](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.1) | `Northwake.app.zip` | macOS 14+. Ad hoc signature, no notarization. |
| [Mac with Intel chip](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.1) | `Northwake-x86_64.app.zip` | macOS 14+. Cross-compiled. Intel hardware testing pending. |
| [Android or Android TV](https://github.com/eg5or/northwake-android/releases/tag/v0.1.1) | `Northwake-0.1.1-android-debug.apk` | Android 7+. Debug key. An older installation signed with another key may block updates. Removing it can delete local profiles. |
| [iPhone or iPad](https://github.com/eg5or/northwake-ios/tree/v0.1.1#signing-for-an-iphone-or-ipad) | Source with submodules | iOS 17+. Sign both targets in Xcode. The unsigned device archive is for inspection only. |
| [iOS Simulator](https://github.com/eg5or/northwake-ios/releases/tag/v0.1.1) | `Northwake-0.1.1-iOS-Simulator.app.zip` | Interface preview for Apple Silicon or Intel. System VPN unavailable. |

## Three changes worth testing

- **Mac** · Leave speeds visible. [Reproduce the CPU comparison](https://github.com/eg5or/northwake-macos/blob/02221d3557af64909ad5171e16c87fe9d2800c0d/PERFORMANCE.md) or test a login with delayed Wi-Fi. TUN requires administrator approval for a helper that may need replacement on update. If macOS blocks launch, [build from source](https://github.com/eg5or/northwake-macos/tree/v0.1.1#build-and-verify).
- **Android** · Refresh a test subscription after removing a manually selected exit. The app and widget should ask you to select again. [Build and CI checks](https://github.com/eg5or/northwake-android/actions/runs/52035731149).
- **iOS** · Open the log. It now shares one status loop. The app’s Copy buttons ask iOS to expire copied text locally after a minute. Text selection and sharing have their own behavior. [Implementation and limits](https://github.com/eg5or/northwake-ios/tree/v0.1.1#clipboard-and-live-logs).

## Check a download

On macOS, use `shasum -a 256 Northwake.app.zip` in the download directory. Substitute the exact file name from your device row. Compare all 64 characters with the corresponding line in [SHA256SUMS](SHA256SUMS). A mismatch means you should stop. A match checks the file against the published list. It cannot certify the publisher or audit the software.

## На русском

Эти сборки предназначены для проверки с временными профилями. Сохраните запасной способ доступа к сети.

- [Mac](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.1) · В меню Apple откройте «Об этом Mac». Для чипов серии M выберите `Northwake.app.zip`, для Intel — архив с `x86_64`. Подпись ad hoc, нотариального заверения Apple нет. При обновлении помощника TUN macOS может запросить пароль администратора.
- [Android и ТВ](https://github.com/eg5or/northwake-android/releases/tag/v0.1.1) · Отладочный APK. Если старый клиент подписан другим ключом, обновление поверх него может не пройти. Удаление приложения может стереть профили.
- [iPhone и iPad](https://github.com/eg5or/northwake-ios/tree/v0.1.1#signing-for-an-iphone-or-ipad) · Для телефона или планшета нужна сборка из исходников с подписью приложения и расширения в Xcode. Архив Simulator показывает интерфейс. Установить Unsigned напрямую на телефон нельзя.

Сверьте все 64 символа SHA-256 своего файла со [списком](SHA256SUMS). При несовпадении не открывайте файл. Не отправляйте в отчётах ссылки подписок, адреса серверов, QR-коды и журналы.
