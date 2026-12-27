# Field testing

Use a test subscription. Keep a second way to reach the internet. Verify the installer against the published archive checksum before use. Do not disable system security features. If macOS blocks an archive, build the published source with Xcode.

## A reproducible report

- Client version, OS, CPU family and number of configured nodes
- TUN or system proxy, active filters, visible windows, traffic counter setting
- Trigger and elapsed seconds until recovery, or the exact point where recovery stalled
- Expected and observed result, with private data removed

### After sleep

Start with a working connection. Put the device to sleep for one minute. Change networks or let Wi-Fi reconnect slowly. After waking, time the first successful HTTPS request to a service you control. Check a routed and an intentionally bypassed destination. Repeat with manual disconnect before sleep. The tunnel should stay down after a deliberate disconnect.

On [Mac 0.1.3](https://github.com/eg5or/northwake-macos/releases/tag/v0.1.3) try two passes, first with external wake checks disabled, then with them enabled if you consent to requests to Apple and Cloudflare. Let Wi-Fi take longer than 15 seconds to rejoin. Record when the interface returns, when requests work again, whether the server changes and whether manual intervention was needed. Repeat while switching to another network during wake. Leave addresses and provider details out of the report.

### CPU

Measure in the same room and on the same connection. Keep the provider, server, route rules, window size and workload constant. Wait for launch and probes to settle. Record at least three intervals of 30 seconds with the window open, hidden and open with live counters paused. Measure the main process, core and helper separately. Record both directions of background traffic. State whether 100% is one logical core. Compare like-for-like runs and report variation.

### Subscription refresh

Use a synthetic profile. On a test server under your control, change its response to a redirect to a new HTTPS address. Decline the redirect first. Verify that the list and selection still work, and that the second host received nothing. Approve once, refresh again and then revoke approval in Sources. Check that the next refresh pauses. Keep test URLs and request logs private.

On Mac, if you enable the option to wait for TUN, start without a tunnel. Time the first automatic subscription request after the connection becomes ready. Repeat after manually disconnecting. Manual updates remain available in either case.

### iPhone and iPad

Use a provisioned test device for VPN tests. The simulator is for the interface only. In a manual group, select a node other than the first one. Reorder the test list, refresh and check the same member is selected. Remove that member from the test feed. Check that the app does not connect through a different member on launch. A dynamic group is expected to change members.

Set an explicit route and a DNS resolver to use a test server. Remove the server and try applying the changes. Check for an error and verify the previous tunnel still carries the test traffic. Use a disposable marker in a synthetic log and inspect the copied text and shared output for the marker before sharing any findings.

For iOS 0.1.3, try a change that needs different routes. Compare the selected node, the server shown as active and the observed route to a test service you control. Try a rejected configuration, a slow Wi-Fi to cellular handoff and a deliberate disconnect during the switch. Confirm the next wake cannot select the cancelled profile. Time how long recovery takes. A running engine alone does not establish that traffic reached its intended destination.

### Android and TV

In 0.1.3, use two fixed test profiles A and B with distinguishable exits. Keep a second way to get online. Record the saved choice, the active server and the result of a request to a service you control separately.

1. Connect to A and switch to B. Reopen the app and check that B is selected. Repeat near a network change. Once B is active, watch for a delayed return to A.
2. Pause the VPN, choose A and verify it stays paused. Resume it explicitly and check the route through A.
3. If you have a test profile that the engine rejects at startup, try switching to it from A. Check whether the app keeps A selected and whether the service restores traffic through A. Record any failure to restore. An unreachable server can still pass local startup, so a failed web request alone does not exercise this case.

Use disposable profiles on a trusted local network. Send two test subscription links from the phone to the TV. Point both at the same new HTTPS host and choose Cancel for the first one. Verify that only the second profile is imported after explicit approval and that the TV did not inherit approvals from the phone. Check that Back dismisses a question and that a remote can reach the Cancel button. Revoke approval from the subscription menu and retry.

On a phone, change the redirect port and trigger an automatic refresh. The existing list should remain usable until you manually review the destination. Repeat with an empty reply, then with the network offline. Check that the selected node stays unchanged.

### Login

Use a disposable local account or a test device. Pin a working server and turn on start in menu bar and launch at login. Test once with Wi-Fi initially unavailable, then with the pinned node missing. A different node must never silently replace the pin. On Mac 0.1.3, try cancelling the wait in the menu or widget before Wi-Fi returns. Check that the client stays disconnected and that a window you deliberately opened remains visible.

[Share a redacted result](https://github.com/eg5or/northwake/discussions). Do not upload a profile, QR code, hostnames, addresses, subscription link, unedited screenshots or raw logs.

<a name="ru"></a>

## Как проверить версию 0.1.3

Используй тестовую подписку и оставь запасной способ выйти в интернет. Сравни три вещи — сохранённый выбор, активный сервер и фактический маршрут запроса до своего тестового сервиса.

- На **Android и Android TV** подключись к A, выбери B и проверь, что после смены сети клиент не вернулся к A. На паузе выбери A. Ядро должно запуститься только после возобновления VPN. Если есть профиль, который ядро отклоняет при запуске, попробуй переключиться на него. Запиши отдельно, остался ли выбран A и восстановился ли через него трафик. Недоступность сайта сама по себе не означает ошибку запуска.
- На **iPhone или iPad** с подписанным приложением и расширением смени сервер и перейди с Wi-Fi на мобильную сеть. Повтори проверку с ручным отключением в процессе переключения. Проверь, что отменённый профиль не включился после пробуждения.
- На **Mac** после сна дай Wi-Fi подключиться с задержкой. Замерь время с появления сети до первого успешного запроса. При следующем входе отмени ожидание автоподключения в меню и проверь, что при появлении сети VPN остался выключен.

В [обсуждениях](https://github.com/eg5or/northwake/discussions) укажи версии клиента и ОС, тип устройства, последовательность действий и результат. Замени имена серверов на A и B. Не публикуй адреса, данные профиля, ссылки, QR-коды и журналы.
