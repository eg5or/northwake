# Data flow and limits

Northwake is a client. Your chosen provider operates the VPN. The project does not supply access accounts or proxy servers. A working connection indicator cannot prove an exit location, a privacy guarantee or the absence of DNS leaks.

- Treat subscription URLs, QR codes and profiles as credentials. The app contacts your subscription endpoint to import and refresh servers. Requests can carry the user agent and, depending on settings, a device identifier. A provider may redirect updates.
- On Mac, iPhone, iPad, Android and Android TV, each client starting with 0.1.2 asks before sending a subscription URL to a different HTTPS origin. It stores approved origins per subscription in local app data. A URL may contain a private key in its path or query. Approval allows that destination to receive it again during future updates. Revoke permissions in Sources or in the subscription menu. The first request to a manually supplied HTTP URL still uses plain HTTP.
- Since 0.1.3, the Mac app uses the local interface name, addresses, gateway and resolver information to detect a network change. This comparison is in memory. The physical interface name may appear separately in diagnostics. An HTTP subscription starts without device headers, HWID or custom User-Agent. Its URL is still visible on the network.
- The optional Mac setting to wait for TUN applies to automatic subscription updates. Split routing can still send traffic directly. Manual updates, community lists, geodata and app checks are separate.
- The Mac app uses the login Keychain for subscription URLs where available. Its local store still contains server credentials. Protect local files and backups. Removing an app does not guarantee removal of every profile or Keychain item.
- Latency checks contact network endpoints. Optional Mac wake checks contact Apple and Cloudflare. Those services can see the source address. Routing rules affect where a request travels. Optional list downloads and update checks contact the configured sources.
- Starting with iOS 0.1.1, the app’s Copy buttons request a local pasteboard item with a one-minute expiry. The system Share sheet and manual text selection are separate. Treat copied links as credentials even while on your own device.
- Since iOS 0.1.2, local preferences contain approved HTTPS origins and a digest of the source URL for each approval. The log export filter can miss secrets in unstructured text. Review reports before sharing. Raw logs are visible in the app.
- Since 0.1.2, Android saves approvals with the local subscription. Refreshing a community list stops on a change of origin. The log viewer filters common credentials, but unusual secrets can survive filtering. Check the exported text.
- On iOS 0.1.4 the app and extension share configuration files containing credentials. A staged change and the last confirmed profile can coexist. Successful removal of the system profile triggers cleanup of generated tunnel files and the engine log. Stored subscriptions remain. IPv4 host exclusions for referenced exits and LAN bypass rules apply across apps. Verify routing before relying on it.
- On Android and Android TV 0.1.4 the only extra in each `ACTION_START` and `ACTION_RELOAD` intent is a one-time request ID. The VPN service retrieves the configuration, including credentials, from the app process. If the process ends or a pending start expires, connect again. This change concerns delivery to the service. Saved subscriptions and profiles can still contain credentials. A failed switch can interrupt traffic during recovery. Check the actual route before sending sensitive traffic.
- Android TV pairing sends profile data over HTTP on the local network. Redirect approvals stay on the original device. Only pair on a trusted network. Developer and debug builds should use test credentials.
- GitHub hosts the source and downloads and can log requests. GitHub download counters count requests, including automation. They do not measure installed devices or active users.

If a subscription link becomes public, ask your provider to revoke or rotate it. Never send live credentials to project maintainers.

<a name="ru"></a>

## Что важно знать о версии 0.1.4

Ссылка подписки, QR-код и профиль могут давать доступ к VPN. Используй тестовые данные и HTTPS. При переходе на другой адрес HTTPS или порт проверь получателя у провайдера. Разрешение действует и для следующих обновлений. Его можно отозвать в «Источниках» или меню подписки. Передача с телефона на Android TV идёт по HTTP в локальной сети. Используй только доверенную сеть.

- На **Android и Android TV** команды запуска и смены профиля (`ACTION_START` и `ACTION_RELOAD`) содержат единственный параметр — одноразовый идентификатор запроса. Служба VPN получает конфигурацию с ключами из памяти процесса приложения. Если процесс завершился или срок запроса истёк до запуска, подключись снова. Это изменение касается передачи данных службе. В сохранённых подписках и профилях по-прежнему могут быть ключи. При восстановлении после ошибки возможен перерыв связи.
- На **iPhone и iPad** у приложения и расширения есть общие файлы настроек с ключами. Новый и предыдущий профили могут временно храниться одновременно. Удаление системного VPN-профиля не удаляет подписки.
- На **Mac** при включённой проверке после сна запросы уходят в Apple и Cloudflare. Эти сервисы видят исходный адрес. Ожидание TUN перед автообновлением подписок оставляет в силе правила прямого доступа.

Подтверждение от приложения или службы не гарантирует, что трафик пошёл нужным маршрутом. Проверь его отдельно. Перед публикацией отчёта удали ссылки, адреса и ключи. Если ссылка стала общедоступной, попроси провайдера отозвать её или заменить.
