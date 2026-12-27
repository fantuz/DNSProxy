// DNSProxy native Mac app: Japanese.
// Blocks of two lines: the English text, then its translation. Edit the second line only.
// tests/test_macos_localization.py checks keys, placeholders, numbers and technical terms.
extension L10n {
    static let japanese = #"""
Other devices may reach your resolver. No client network restrictions are configured.
ほかのデバイスからこのリゾルバに到達できます。クライアントネットワークの制限は設定されていません。

Other devices on the allowed networks may reach your resolver.
許可されたネットワーク上のほかのデバイスからこのリゾルバに到達できます。

Forwarding ECS can disclose client subnet information to the provider.
ECS を転送すると、クライアントのサブネット情報がプロバイダに伝わる可能性があります。

Delayed parallel requests can send a slow query to both providers before the first attempt fails.
遅延並列リクエストでは、最初の試行が失敗する前に、遅いクエリが両方のプロバイダに送られることがあります。

Failover can send the same DNS query to both providers.
フェイルオーバーでは、同じ DNS クエリが両方のプロバイダに送られることがあります。

{0} must be between {1} and {2}.
「{0}」は {1} から {2} の範囲で指定してください。

Choose a readable file for each list and CA bundle.
各リストと CA バンドルには読み取り可能なファイルを選択してください。

Choose at least one blocklist and at most 64 list files in total.
ブロックリストを 1 つ以上、リストファイルは合計 64 個以下で選択してください。

Choose a block response.
ブロック応答を選択してください。

File check interval
ファイル確認の間隔

File checks need 0 or at least 100 ms.
ファイル確認の間隔は 0 または 100 ms 以上にしてください。

Use up to eight numeric bootstrap addresses.
数値のブートストラップアドレスは 8 個まで使用できます。

Check both HTTPS URLs.
両方の HTTPS URL を確認してください。

Choose a different host or port for the backup resolver.
バックアップリゾルバには別のホストまたはポートを選択してください。

Primary deadline share
プライマリの制限時間の割合

The client network list is too long.
クライアントネットワークのリストが長すぎます。

Use up to 64 client addresses or networks.
クライアントのアドレスまたはネットワークは 64 個まで使用できます。

Use numeric client addresses or networks such as 127.0.0.0/8.
127.0.0.0/8 のような数値のクライアントアドレスまたはネットワークを使用してください。

Check the client network prefix.
クライアントネットワークのプレフィックスを確認してください。

Network prefix
ネットワークプレフィックス

Choose one to eight numeric DNS listener addresses.
数値の DNS 待ち受けアドレスを 1〜8 個選択してください。

Use unique numeric IPv4 or IPv6 listener addresses without a scope.
スコープを含まない、重複のない数値の IPv4 または IPv6 待ち受けアドレスを使用してください。

Use a DNS port from 1024 to 65535.
DNS ポートは 1024〜65535 の範囲で指定してください。

Choose a separate metrics port from 1024 to 65535.
メトリクス用に 1024〜65535 の範囲で別のポートを選択してください。

Cache entries
キャッシュエントリ

Enable the cache to serve stale answers.
期限切れの応答を返すには、キャッシュを有効にしてください。

Stale window in seconds
期限切れ応答の許容時間（秒単位）

The HTTPS connection deadline must fit within the total deadline.
HTTPS 接続の制限時間は、全体の制限時間内に収めてください。

Parallel request delay
並列リクエストの遅延

Parallel requests require a backup and a delay below the total HTTPS deadline.
並列リクエストには、バックアッププロバイダと、HTTPS 全体の制限時間より短い遅延が必要です。

Resolver settings
リゾルバ設定

Changes apply the next time you start the bundled resolver. System DNS and running services stay unchanged.
変更は、次に同梱のリゾルバを起動したときに適用されます。システムの DNS と実行中のサービスは変更されません。

Settings section
設定セクション

Listeners
リスナー

Upstreams
アップストリーム

Cache & filtering
キャッシュとフィルタ

Limits
制限

Review network and privacy changes
ネットワークとプライバシーに関する変更を確認

Cancel
キャンセル

Apply settings
設定を適用

DNS listeners
DNS リスナー

Listen addresses
待ち受けアドレス

Enter up to eight IPv4 or IPv6 addresses, separated by commas or new lines. Use 127.0.0.1 or ::1 for this Mac only.
IPv4 または IPv6 アドレスを、カンマまたは改行で区切って 8 個まで入力します。この Mac だけで使う場合は 127.0.0.1 または ::1 を使用します。

DNS port
DNS ポート

Enable loopback metrics
ループバックのメトリクスを有効にする

Metrics port
メトリクスポート

Monitoring uses 127.0.0.1 and needs a separate port.
監視は 127.0.0.1 を使用し、別のポートが必要です。

The resolver can run without metrics. Query charts and traffic totals will be unavailable.
リゾルバはメトリクスなしでも動作します。クエリのグラフとトラフィックの合計は利用できなくなります。

Client access
クライアントアクセス

Allowed networks
許可するネットワーク

An empty list accepts every reachable client. Enter up to 64 addresses or CIDR networks. Include 127.0.0.0/8 and ::1 explicitly if local clients need access.
リストが空の場合、到達可能なすべてのクライアントを受け入れます。アドレスまたは CIDR ネットワークを 64 個まで入力します。ローカルクライアントにアクセスが必要な場合は、127.0.0.0/8 と ::1 を明示的に含めてください。

Primary DNS over HTTPS
プライマリ DNS over HTTPS

Primary HTTPS URL
プライマリ HTTPS URL

Primary bootstrap IPs
プライマリのブートストラップ IP

Use up to eight comma-separated bootstrap IPs per hostname. Changing the host clears its addresses. Leave this field empty for numeric HTTPS endpoints.
ホスト名ごとに、カンマ区切りのブートストラップ IP を 8 個まで使用できます。ホストを変更するとそのアドレスは消去されます。数値の HTTPS エンドポイントでは空欄のままにします。

Backup provider
バックアッププロバイダ

Enable failover
フェイルオーバーを有効にする

Backup HTTPS URL
バックアップ HTTPS URL

Backup bootstrap IPs
バックアップのブートストラップ IP

1–99% of the total HTTPS deadline
HTTPS 全体の制限時間の 1–99%

Race a delayed backup request
遅延させたバックアップリクエストを並列で実行する

Parallel request delay (ms)
並列リクエストの遅延 (ms)

Below the total HTTPS deadline
HTTPS 全体の制限時間未満

Both providers may receive the same query. Choose providers with compatible policies.
両方のプロバイダが同じクエリを受け取ることがあります。ポリシーに互換性のあるプロバイダを選択してください。

Transport and privacy
トランスポートとプライバシー

Prefer HTTP/3 with fallback
HTTP/3 を優先（フォールバックあり）

Not available: this Mac’s system libcurl has no HTTP/3 support. Requests use HTTP/2.
利用できません：この Mac のシステム libcurl は HTTP/3 に対応していません。リクエストは HTTP/2 を使用します。

Startup requires a libcurl build with HTTP/3 support.
起動には HTTP/3 対応の libcurl が必要です。

Pad EDNS requests
EDNS リクエストにパディングを追加

Use transaction ID 0 for eligible requests
対象のリクエストにトランザクション ID 0 を使用

Forward EDNS Client Subnet (ECS)
EDNS Client Subnet (ECS) を転送

This can reveal a client’s network to upstream providers.
クライアントのネットワークがアップストリームのプロバイダに伝わる可能性があります。

Custom CA bundle
カスタム CA バンドル

Remove
削除

Choose…
選択…

Choose a PEM CA bundle
PEM 形式の CA バンドルを選択

Choose a CA bundle
CA バンドルを選択

The selected certificate authorities apply to both providers. HTTPS hostname verification stays enabled.
選択した認証局は両方のプロバイダに適用されます。HTTPS のホスト名検証は有効のままです。

Optional
任意

Answer cache
応答キャッシュ

Enable cache
キャッシュを有効にする

Serve expired answers if upstreams fail
アップストリームが失敗した場合は期限切れの応答を返す

Stale answer window (s)
期限切れ応答の許容時間（秒）

Domain filtering
ドメインフィルタ

Enable filtering
フィルタを有効にする

Select at least one blocklist. Up to 64 files can be checked together before applying settings.
ブロックリストを 1 つ以上選択してください。設定を適用する前に、最大 64 個のファイルをまとめて確認できます。

Blocklists
ブロックリスト

Allowlist exceptions
許可リストの例外

Block response
ブロック応答

File check interval (ms)
ファイル確認の間隔 (ms)

100–86400000 or 0 to disable
100–86400000、無効にする場合は 0

Add files…
ファイルを追加…

Choose at most 64 policy files across both lists.
ポリシーファイルは両方のリストを合わせて 64 個まで選択できます。

Add files to {0}
「{0}」にファイルを追加

Remove {0}
{0} を削除

Connections, timeouts and reply size
接続、タイムアウト、応答サイズ

Per-source limits apply to each IPv4 address or IPv6 /64. The connection deadline must fit within the total HTTPS deadline.
送信元ごとの制限は、IPv4 アドレスごと、または IPv6 の /64 ごとに適用されます。接続の制限時間は HTTPS 全体の制限時間内に収めてください。

Restore default limits
制限をデフォルトに戻す

Checking settings…
設定を確認中…

Restore all defaults
すべてデフォルトに戻す

Defaults restored in this editor. Validate and apply to keep them.
このエディタでデフォルトに戻しました。保持するには検証して適用してください。

Put every resolver setting back to its built-in value. Nothing changes until you apply.
リゾルバのすべての設定を初期値に戻します。適用するまで何も変更されません。

Validate and apply
検証して適用

Background and startup
バックグラウンドと起動

Keep running in the menu bar when the window closes
ウインドウを閉じてもメニューバーで実行を続ける

Start the resolver when DNSProxy opens
DNSProxy を開いたときにリゾルバを起動

Open DNSProxy at login
ログイン時に DNSProxy を開く

Notify me if the resolver stops or fails over
リゾルバが停止またはフェイルオーバーしたら通知する

macOS did not change the login item. Move DNSProxy to Applications, or use System Settings › General › Login Items.
macOS はログイン項目を変更しませんでした。DNSProxy を「アプリケーション」フォルダに移動するか、システム設定 › 一般 › ログイン項目 を使用してください。

Allow notifications for DNSProxy in System Settings › Notifications first.
先に システム設定 › 通知 で DNSProxy の通知を許可してください。

DNS port {0}
DNS ポート {0}

Open DNSProxy
DNSProxy を開く

Stop resolver
リゾルバを停止

Disconnect
接続を解除

Start resolver
リゾルバを起動

Quit DNSProxy
DNSProxy を終了

HTTP/3 is not available with this Mac’s system libcurl. Turn off “Prefer HTTP/3”.
この Mac のシステム libcurl では HTTP/3 を利用できません。「HTTP/3 を優先」をオフにしてください。

Check the settings before starting.
起動する前に設定を確認してください。

Stop the session before editing.
編集する前にセッションを停止してください。

A session is already running.
セッションはすでに実行中です。

Check the listener and upstream settings.
リスナーとアップストリームの設定を確認してください。

DNSProxy is using the backup provider
DNSProxy はバックアッププロバイダを使用しています

The primary DNS provider did not answer in time.
プライマリ DNS プロバイダが時間内に応答しませんでした。

Collect a sample before exporting.
書き出す前にサンプルを取得してください。

The DNSProxy resolver stopped
DNSProxy のリゾルバが停止しました

It exited on its own. Open DNSProxy to check ports and settings.
リゾルバが自ら終了しました。DNSProxy を開いてポートと設定を確認してください。

Use port numbers from 1024 to 65535.
ポート番号は 1024〜65535 の範囲で指定してください。

Choose different ports for DNS and metrics.
DNS とメトリクスには別々のポートを選択してください。

Use an HTTPS address without credentials, escapes, a query or a fragment.
認証情報、エスケープ、クエリ、フラグメントを含まない HTTPS アドレスを使用してください。

Leave the bootstrap field empty for a numeric upstream.
数値のアップストリームでは、ブートストラップ欄を空のままにします。

Use up to eight comma-separated numeric IP addresses or leave bootstrap empty.
カンマ区切りの数値 IP アドレスを 8 個まで使用するか、ブートストラップを空のままにします。

Sampling and appearance
サンプリングと外観

Refresh every {0} s
{0} 秒ごとに更新

Timeout {0} s
タイムアウト {0} 秒

History · {0} samples
履歴 · {0} サンプル

Show charts
グラフを表示

Appearance
外観

System
システム

Light
ライト

Dark
ダーク

Last good sample
最後の有効なサンプル

{0} s ago
{0} 秒前

Collection
収集

Interval
間隔

Waiting for baseline
基準値を待機中

Detected resets
検出されたリセット

Start a resolver or connect to a local metrics port.
リゾルバを起動するか、ローカルのメトリクスポートに接続してください。

Sample health
サンプルの状態

No fresh interval. A snapshot will identify the last sample as retained.
新しい間隔データがありません。スナップショットでは最後のサンプルが保持値として記録されます。

Next launch · redacted preview
次回の起動 · 伏せ字プレビュー

Export monitoring snapshot…
監視スナップショットを書き出す…

Saves aggregate counters, rates, chart values and sample status as JSON. The log, command and paths stay out of the file.
集計カウンタ、レート、グラフの値、サンプルの状態を JSON で保存します。ログ、コマンド、パスはファイルに含まれません。

Session log
セッションログ

Clear
消去

No events yet.
イベントはまだありません。

Snapshot saved.
スナップショットを保存しました。

Could not export this snapshot. Check write access and retry.
このスナップショットを書き出せませんでした。書き込み権限を確認して、もう一度お試しください。

The bundled policy validator is unavailable.
同梱のポリシー検証ツールを利用できません。

The bundled resolver could not check these files.
同梱のリゾルバはこれらのファイルを確認できませんでした。

Policy validation timed out after 30 seconds.
ポリシーの検証は 30 秒でタイムアウトしました。

The resolver rejected these lists. Check file access and domain syntax. Settings are unchanged.
リゾルバがこれらのリストを拒否しました。ファイルへのアクセスとドメインの構文を確認してください。設定は変更されていません。

Last exit {0}
前回の終了コード {0}

Demo mode leaves local processes and services untouched.
デモモードはローカルのプロセスやサービスに影響しません。

Resolver instance
リゾルバのインスタンス

Choose a resolver
リゾルバを選択

Launched by this window
このウインドウから起動

PID {0} · Unavailable
PID {0} · 利用不可

Packaged system service
インストール済みのシステムサービス

Process unavailable. Check permissions or select a running resolver.
プロセスを利用できません。権限を確認するか、実行中のリゾルバを選択してください。

Select a readable resolver to inspect its resources and startup options.
リソースと起動オプションを調べるには、読み取り可能なリゾルバを選択してください。

Process inspection is read-only. Traffic readings follow the connected metrics port independently.
プロセスの検査は読み取り専用です。トラフィックの値は、接続中のメトリクスポートに独立して追従します。

Process ID
プロセス ID

Uptime
稼働時間

CPU · one core
CPU · 1 コア

Peak sampled CPU
サンプル中の最大 CPU

Resident memory
常駐メモリ

Peak sampled memory
サンプル中の最大メモリ

Threads
スレッド

Startup options
起動オプション

Loopback metrics port
ループバックのメトリクスポート

Off
オフ

Other argument values are hidden for privacy.
その他の引数の値はプライバシー保護のため非表示です。

Connect to loopback port {0}
ループバックポート {0} に接続

Startup arguments unavailable or unrecognized.
起動引数を利用できないか、認識できません。

View
表示

Queries
クエリ

Queries per second
1 秒あたりのクエリ数

queries per second
クエリ/秒

Latency
遅延

Latency (ms)
遅延 (ms)

milliseconds
ミリ秒

Local resolver
ローカルリゾルバ

Upstream HTTPS URL
アップストリーム HTTPS URL

HTTPS resolver URL
HTTPS リゾルバの URL

Enter an HTTPS URL without credentials, query parameters or a fragment.
認証情報、クエリパラメータ、フラグメントを含まない HTTPS URL を入力してください。

Bootstrap IP
ブートストラップ IP

Use up to eight comma-separated IP addresses for a hostname. Leave blank for numeric HTTPS hosts.
ホスト名には、カンマ区切りの IP アドレスを 8 個まで使用できます。数値の HTTPS ホストでは空欄のままにします。

Check settings. {0}
設定を確認してください。{0}

Synthetic data only
合成データのみ

Run the bundled resolver with these settings (⌘R)
この設定で同梱のリゾルバを実行 (⌘R)

Connect to existing resolver
既存のリゾルバに接続

Use the metrics port to monitor an existing resolver (⌘K)
メトリクスポートを使って既存のリゾルバを監視 (⌘K)

Close the demo and launch normally for live monitoring.
実際の監視を行うには、デモを閉じて通常どおり起動してください。

Only the metrics port applies here. Disconnect to edit settings.
ここではメトリクスポートのみ有効です。設定を編集するには接続を解除してください。

Stop to edit settings. Closing this window leaves the resolver running; use the menu bar item or Quit to stop it.
設定を編集するには停止してください。このウインドウを閉じてもリゾルバは動作を続けます。停止するにはメニューバーの項目または「終了」を使用してください。

Stop to edit settings. Closing this window also stops the resolver it started.
設定を編集するには停止してください。このウインドウを閉じると、ここから起動したリゾルバも停止します。

Start forwards eligible queries to your HTTPS provider. Connect uses only the metrics port.
「起動」は対象のクエリを HTTPS プロバイダに転送します。「接続」はメトリクスポートのみを使用します。

Totals cover the resolver’s lifetime. Cache entries and in-flight queries show the latest reading.
合計はリゾルバの稼働期間全体が対象です。キャッシュエントリと処理中のクエリは最新の値を示します。

Starting a resolver leaves system DNS unchanged. Send queries to its local DNS port to see traffic.
リゾルバを起動してもシステムの DNS は変更されません。トラフィックを確認するには、ローカルの DNS ポートにクエリを送信してください。

Resolver options…
リゾルバのオプション…

Resume
再開

Pause
一時停止

Sample now
今すぐサンプル取得

Resolver activity
リゾルバのアクティビティ

Monitor status
監視の状態

UDP and TCP queries received since this resolver started.
このリゾルバの起動以降に受信した UDP と TCP のクエリ。

Queries answered from the cache.
キャッシュから応答したクエリ。

Unexpired entries in the cache right now.
現在キャッシュにある期限内のエントリ。

DNS over HTTPS requests sent to the upstream provider.
アップストリームのプロバイダに送信した DNS over HTTPS リクエスト。

Failed upstream requests, including timeouts.
タイムアウトを含む、失敗したアップストリームリクエスト。

Queries currently waiting for an upstream reply.
現在アップストリームの応答を待っているクエリ。

Unavailable
利用不可

Latest {0}
最新 {0}

Waiting for interval data.
間隔データを待機中。

Intervals: {0}
間隔数：{0}

Latest
最新

Interval {0}
間隔 {0}

Idle
アイドル

Paused
一時停止中

Demo
デモ

Ready to start
起動可能

Invalid port
無効なポート

Connecting
接続中

Invalid settings
無効な設定

Starting
起動中

Launched
起動済み

Running
実行中

Connected
接続済み

Disconnected
接続解除

Stopping
停止中

Stopped
停止

Exited
終了

Start a local resolver or connect to an existing metrics listener.
ローカルのリゾルバを起動するか、既存のメトリクスリスナーに接続してください。

Synthetic data. No listener or DNS requests.
合成データです。リスナーも DNS リクエストもありません。

Options validated for the next local resolver.
次のローカルリゾルバ用にオプションを検証しました。

Use a metrics port from 1024 to 65535.
メトリクスポートは 1024〜65535 の範囲で指定してください。

Reading aggregate metrics from the local resolver.
ローカルリゾルバの集計メトリクスを読み取り中。

Reinstall the app with its matching resolver.
対応するリゾルバを含むアプリを再インストールしてください。

The resolver could not start. Check the app installation.
リゾルバを起動できませんでした。アプリのインストールを確認してください。

Waiting for the local resolver to open its listeners.
ローカルリゾルバがリスナーを開くのを待機中。

Metrics are disabled. Check process status in the inspector.
メトリクスは無効です。インスペクタでプロセスの状態を確認してください。

DNS on {0} · port {1}. System DNS unchanged.
DNS は {0} · ポート {1}。システムの DNS は変更されていません。

Read-only monitoring. Disconnecting leaves the resolver running.
読み取り専用の監視です。接続を解除してもリゾルバは動作を続けます。

No valid metrics. Try a manual refresh.
有効なメトリクスがありません。手動で更新してみてください。

No valid metrics. Check the local listener and port. Retrying.
有効なメトリクスがありません。ローカルのリスナーとポートを確認してください。再試行中。

Monitoring stopped. The existing resolver was left running.
監視を停止しました。既存のリゾルバは動作を続けています。

Waiting for the local resolver to exit.
ローカルリゾルバの終了を待機中。

The local resolver did not respond and was forced to quit.
ローカルリゾルバが応答しなかったため、強制終了しました。

The local resolver has stopped.
ローカルリゾルバは停止しました。

Resolver exit code {0}. Check ports and policy settings.
リゾルバの終了コード {0}。ポートとポリシーの設定を確認してください。

Cache hits
キャッシュヒット

Upstream
アップストリーム

Failures
失敗

In flight
処理中

Overview
概要

Monitoring
監視

Process
プロセス

Diagnostics
診断

All
すべて

Client p95
クライアント p95

Upstream p95
アップストリーム p95

Upstream connections
アップストリーム接続数

TCP connections per source
送信元ごとの TCP 接続数

Requests per source
送信元ごとのリクエスト数

TCP idle timeout (ms)
TCP アイドルタイムアウト (ms)

TCP read and write deadline (ms)
TCP 読み書きの制限時間 (ms)

HTTPS connection deadline (ms)
HTTPS 接続の制限時間 (ms)

Total HTTPS deadline (ms)
HTTPS 全体の制限時間 (ms)

UDP reply ceiling (bytes)
UDP 応答の上限（バイト）

Checking…
確認中…

Not loaded
未読み込み

Waiting
待機中

Scheduled
予定済み

Loaded
読み込み済み

Recent interval
直近の間隔

Estimated latency
推定遅延

Client DNS replies
クライアントへの DNS 応答

Upstream attempts
アップストリーム試行

Upstream endpoints
アップストリームのエンドポイント

Mean transfer durations
平均転送時間

Cache and filtering
キャッシュとフィルタ

Capacity and TCP
容量と TCP

Duration
所要時間

Resolver uptime
リゾルバの稼働時間

Reset
リセット済み

Live
ライブ

Baseline
基準値

All queries
すべてのクエリ

UDP queries
UDP クエリ

TCP queries
TCP クエリ

Cache hit rate
キャッシュヒット率

Upstream failure rate
アップストリーム失敗率

Connection reuse
接続の再利用

Client p50
クライアント p50

Client p99
クライアント p99

Upstream p50
アップストリーム p50

Upstream p99
アップストリーム p99

Started
開始

Completed
完了

Successful
成功

Failed
失敗

Timed out
タイムアウト

Reused connections
再利用した接続

New connections
新規接続

HTTP/1 replies
HTTP/1 応答

HTTP/2 replies
HTTP/2 応答

HTTP/3 replies
HTTP/3 応答

Primary attempts
プライマリの試行

Primary replies
プライマリの応答

Primary failures
プライマリの失敗

Primary race wins
プライマリのレース勝利

Backup attempts
バックアップの試行

Backup replies
バックアップの応答

Backup failures
バックアップの失敗

Backup race wins
バックアップのレース勝利

Hedges started
並列リクエスト開始

Hedges suppressed
並列リクエスト抑制

Hedges cancelled
並列リクエスト取り消し

Queue
キュー

First byte
最初のバイト

Cache misses
キャッシュミス

Stale replies
期限切れ応答

Satisfied queries
処理済みクエリ

Blocked queries
ブロックしたクエリ

Blocked aliases
ブロックしたエイリアス

Coalesced UDP queries
まとめた UDP クエリ

Deny entries
拒否エントリ

Allow entries
許可エントリ

Policy generation
ポリシーの世代

Policy age
ポリシーの経過時間

Policy memory
ポリシーのメモリ

Successful reloads
再読み込み成功

Failed reloads
再読み込み失敗

Active attempts
実行中の試行

TCP clients
TCP クライアント

Overload rejections
過負荷による拒否

Rejected by source limit
送信元制限による拒否

Rejected by capacity
容量による拒否

TCP accepted
TCP 受け入れ

TCP closed
TCP クローズ

Idle timeouts
アイドルタイムアウト

I/O timeouts
I/O タイムアウト

Invalid queries
無効なクエリ

Invalid replies
無効な応答

Truncated replies
切り詰められた応答
"""#
}
