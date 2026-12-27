# Field testing

Follow the [setup guide for your device](START.md) with a test subscription. Keep a second way to reach the internet. Verify the installer against the published archive checksum before use. Do not disable system security features. If macOS blocks an archive, build the published source with Xcode.

From a trusted checkout, `python3 scripts/check-releases.py` checks the current release tables, both website languages and the list of archive names. Use `--file PATH --inspect` to verify your local archive and inspect the package without installing it. For a previous common release add `--snapshot 0.1.3`, replacing the version as needed. [More examples](releases/README.md).

The [release checks](.github/workflows/release-checks.yml) run offline tests on pushes and pull requests. A manual run also compares the current lists with the public GitHub release metadata. Neither check installs an app.

### Website checks

With Node.js, Playwright and its Chromium browser already installed, run `node scripts/test-website.cjs`. The test serves both languages from the local `docs` directory in an offline context. It checks release cards, the setup guide link, keyboard navigation, FAQ focus after language changes and layout at 12 viewport widths. Sharing and copying use simulated APIs. Screen readers and native device share sheets still need manual testing.

## A reproducible report

- Client version, OS, CPU family and number of configured nodes
- TUN or system proxy, active filters, visible windows, traffic counter setting
- Trigger and elapsed seconds until recovery, or the exact point where recovery stalled
- Expected and observed result, with private data removed

### Mac server switching

In [Mac 0.1.4](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.4), use two fixed servers A and B with distinguishable exits. Repeat in System Proxy and TUN where available. Use a client that respects the system proxy for proxy tests.

1. Connect to A. Highlight B with the arrow keys without pressing Return. Check that traffic stays on A and that quitting and relaunching the app still shows A as the saved choice.
2. Enable auto-connect and pin A for login. Connect to A if needed. Switch to B and wait for confirmation. Verify the saved and active choices are B, the login pin remains A and a request to your test service exits through B. A local core check alone cannot verify the route.
3. Return to A. Without editing any rules, click B and immediately click A again. Verify the saved choice, active server and route all settle on A. Then switch once with a routing change that requires a restart. Watch for an old proxy process blocking the replacement.
4. With A active, create an enabled rule targeting a separate test server C. Remove C from the test feed and refresh. Verify the rule still references C, then try B. Expect a warning before replacement. Confirm A remains saved and carries traffic. Restore the rule before the next test.

If the core fails after a full restart begins, record the saved server and whether you had to reconnect manually. Automatic rollback is not guaranteed.

### After sleep

Start with a working connection. Put the device to sleep for one minute. Change networks or let Wi-Fi reconnect slowly. After waking, time the first successful HTTPS request to a service you control. Check a routed and an intentionally bypassed destination. Repeat with manual disconnect before sleep. The tunnel should stay down after a deliberate disconnect.

On Mac, try two passes, first with external wake checks disabled, then with them enabled if you consent to requests to Apple and Cloudflare. Let Wi-Fi take longer than 15 seconds to rejoin. Record when the interface returns, when requests work again, whether the server changes and whether manual intervention was needed. Repeat while switching to another network during wake. Leave addresses and provider details out of the report.

### CPU

To measure the Mac window in isolation, follow the [0.1.0 and 0.1.4 benchmark](https://github.com/eg5or/northwake-macos/blob/main/PERFORMANCE.md). It exercises 196 synthetic servers, with no VPN session. Report the two versions, per-run results and medians together. For a live test use the separate procedure below.

Measure in the same room and on the same connection. Keep the provider, server, route rules, window size and workload constant. Wait for launch and probes to settle. Record at least three intervals of 30 seconds with the window open, hidden and open with live counters paused. Measure the main process, core and helper separately. Record both directions of background traffic. State whether 100% is one logical core. Compare like-for-like runs and report variation.

### Subscription refresh

Use a synthetic profile. On a test server under your control, change its response to a redirect to a new HTTPS address. Decline the redirect first. Verify that the list and selection still work, and that the second host received nothing. Approve once, refresh again and then revoke approval in Sources. Check that the next refresh pauses. Keep test URLs and request logs private.

On Mac, if you enable the option to wait for TUN, start without a tunnel. Time the first automatic subscription request after the connection becomes ready. Repeat after manually disconnecting. Manual updates remain available in either case.

### iPhone and iPad

For iOS 0.1.4, [sign both targets](https://github.com/eg5or/northwake-ios/tree/v0.1.4#signing-for-an-iphone-or-ipad) and use a test device. The simulator covers the interface only. VPN testing with a signed build on a device is still pending.

1. With VPN off, tap A and verify the choice is saved immediately. Use **Connect** in B’s menu. Check that B is saved only after confirmation. Compare the active server with the route to a test service you control.
2. Switch back to A, then try a profile with a missing route or DNS target. Check that the warning leaves A selected and traffic on A. Repeat with a manual group. Switch members, refresh a reordered list and remove the selected member. Check that the next launch does not choose another member silently.
3. Hold the shield to cancel as a connection attempt ends. Verify no new connection starts. Try a slow Wi-Fi to cellular handoff and a switch requiring new routes. Record time to recovery and any need to reconnect manually. After disconnecting, check that wake leaves VPN off.
4. Use synthetic log entries with a disposable address and token. Check both Copy and Share previews for missed details. Keep the original logs private.

### Android and TV

In [Android 0.1.4](https://github.com/eg5or/northwake-android/releases/tag/v0.1.4), use two fixed test profiles A and B with distinguishable exits. Keep a second way to get online. Record the saved choice, the active server and the result of a request to a service you control separately.

In the Android repository, use the synthetic service tests in `Scripts/service-tests` to inspect the startup request. Check that `ACTION_START` carries only a one-time UUID. Simulate a missing, expired or reused ID. Verify that none of those IDs starts a tunnel and that a fresh request still works.

1. With the VPN off, connect to A and check the route. If the startup request expired, open the app and connect again. Switch to B. Reopen the app and check that B is selected. Repeat near a network change. Once B is active, watch for a delayed return to A.
2. Pause the VPN, choose A and verify it stays paused. Resume it explicitly and check the route through A.
3. If you have a test profile that the engine rejects at startup, try switching to it from A. Check whether the app keeps A selected and whether the service restores traffic through A. Record any failure to restore. An unreachable server can still pass local startup, so a failed web request alone does not exercise this case.

Use disposable profiles on a trusted local network. Send two test subscription links from the phone to the TV. Point both at the same new HTTPS host and choose Cancel for the first one. Verify that only the second profile is imported after explicit approval and that the TV did not inherit approvals from the phone. Check that Back dismisses a question and that a remote can reach the Cancel button. Revoke approval from the subscription menu and retry.

On a phone, change the redirect port and trigger an automatic refresh. The existing list should remain usable until you manually review the destination. Repeat with an empty reply, then with the network offline. Check that the selected node stays unchanged.

### Login

Use a disposable local account or a test device. Pin a working server and turn on start in menu bar and launch at login. Test once with Wi-Fi initially unavailable, then with the pinned node missing. A different node must never silently replace the pin. On Mac, try cancelling the wait in the menu or widget before Wi-Fi returns. Check that the client stays disconnected and that a window you deliberately opened remains visible.

[Share a redacted result](https://github.com/eg5or/northwake/discussions). Do not upload a profile, QR code, hostnames, addresses, subscription link, unedited screenshots or raw logs.

<a name="ru"></a>

## Как проверить тестовые сборки

Из доверенной копии репозитория запусти `python3 scripts/check-releases.py --file ПУТЬ --inspect`. Для предыдущего общего выпуска добавь параметр с его версией, например `--snapshot 0.1.3`. Это важно для Mac, где разные сборки имеют одинаковые имена файлов. [Примеры проверки](releases/README.md#как-проверить-один-архив).

Для [первого подключения](START.ru.md) используй тестовую подписку и оставь запасной способ выйти в интернет. Сравни три вещи — сохранённый выбор, активный сервер и фактический маршрут запроса до своего тестового сервиса.

- На **Android и Android TV** проверь запуск версии 0.1.4 при выключенном VPN. Если служба не успела получить конфигурацию до завершения процесса или истечения срока запроса, открой приложение и подключись заново. В тестах `Scripts/service-tests` репозитория Android проверь, что просроченный и повторно предъявленный идентификаторы не запускают туннель.
- Подключись к A, выбери B и проверь, что после смены сети клиент не вернулся к A. На паузе выбери A. Ядро должно запуститься только после возобновления VPN. Если есть профиль, который ядро отклоняет при запуске, попробуй переключиться на него. Запиши отдельно, остался ли выбран A и восстановился ли через него трафик. Недоступность сайта сама по себе не означает ошибку запуска.
- Для **iPhone или iPad** [подпиши приложение и расширение версии 0.1.4](https://github.com/eg5or/northwake-ios/tree/v0.1.4#signing-for-an-iphone-or-ipad). При отключённом VPN нажми на A. Выбор должен сохраниться сразу. Подключись к B через меню. Проверь, что B сохранён только после подтверждения. Сверь маршрут. Повтори со сменой участника активной ручной группы.
- При активном A попробуй применить правило или DNS с пропавшим сервером. Проверь, что выбран A и трафик идёт через него. Смени сеть и замерь время восстановления. Удерживай щит для отмены в момент завершения подключения. Убедись, что новая попытка не началась и после отключения VPN не включился при пробуждении.
- Проверь копирование и отправку синтетического журнала с вымышленным адресом и ключом. Фильтр может пропустить данные. Не отправляй исходный журнал.
- На **Mac 0.1.4** подключись к A. Выдели B стрелками без нажатия Return. Проверь, что после повторного запуска выбран A. Включи автоподключение, закрепи A для входа в систему, переключись с A на B и проверь маршрут через B. Для входа должен остаться A.
- Вернись на A. Нажми B и сразу снова A. Проверь, что сохранён и активен A и запрос идёт через него. Повтори в TUN и через системный прокси с приложением, которое его использует. Затем измени правило, чтобы потребовался перезапуск ядра, и смени сервер. При сбое автоматический возврат не гарантирован. Запиши, пришлось ли подключаться вручную.
- Пока работает A, добавь активное правило с выходом через тестовый сервер C. Удали C из тестовой подписки, обнови список и убедись, что правило всё ещё ссылается на него. Попробуй подключиться к B. Ожидается предупреждение до замены конфигурации. Проверь, что A остался выбран и через него идёт трафик. Восстанови правило.
- На **Mac** после сна дай Wi-Fi подключиться с задержкой. Замерь время с появления сети до первого успешного запроса. При следующем входе отмени ожидание автоподключения в меню и проверь, что при появлении сети VPN остался выключен.

Нагрузку окна на Mac можно [измерить без подключения к VPN](https://github.com/eg5or/northwake-macos/blob/main/PERFORMANCE.md). Для проверки с трафиком сохрани один и тот же сервер, правила и размер окна. Проведи по три замера по 30 секунд с открытым окном, со скрытым и с приостановленными счётчиками. Запиши отдельно нагрузку клиента, ядра, помощника и WindowServer.

В [обсуждениях](https://github.com/eg5or/northwake/discussions) укажи версии клиента и ОС, тип устройства, последовательность действий и результат. Замени имена серверов на A и B. Не публикуй адреса, данные профиля, ссылки, QR-коды и журналы.
