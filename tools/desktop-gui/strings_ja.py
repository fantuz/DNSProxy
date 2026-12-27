"""DNSProxy desktop monitor: Japanese.

Blocks of two lines: the English text, then its translation. Edit the second
line only. tests/test_gui_i18n.py checks keys, placeholders, numbers and
technical terms.
"""

TEXT = r"""
System
システム

Light
ライト

Dark
ダーク

DISCONNECTED
切断

STALE
古いデータ

PAUSED
一時停止中

CONNECTING
接続中

DEMO
デモ

LIVE
ライブ

Connecting…
接続中…

Pause automatic sampling; Refresh now still takes one sample
自動サンプリングを一時停止します。「今すぐ更新」では引き続き 1 回サンプルを取得します

Start a separate resolver owned by this window
このウインドウが管理する別のリゾルバを起動

Detecting local DNSProxy
ローカルの DNSProxy を検出中

Automatic, or 9090
自動、または 9090

Read only 127.0.0.1:PORT/metrics. Enable loopback metrics on an existing service explicitly, or use Start resolver.
127.0.0.1:PORT/metrics のみを読み取ります。既存のサービスでループバックのメトリクスを明示的に有効にするか、「リゾルバを起動」を使用してください。

Recent interval · client replies and upstream attempts
直近の間隔 · クライアントへの応答とアップストリーム試行

Query activity
クエリのアクティビティ

Waiting for the first sample
最初のサンプルを待機中

Observed query rates against elapsed time. Gaps separate paused or failed sampling; no synthetic points are inserted.
経過時間に対する観測されたクエリレートです。空白は一時停止または失敗したサンプリングを示します。合成した点は挿入されません。

Waiting for activity history
アクティビティの履歴を待機中

Estimated p95 · recent sampling window
推定 p95 · 直近のサンプリング期間

p95 estimates from bounded histogram buckets over the recent sampling window. Missing data and pauses create gaps; these are not individual request traces.
直近のサンプリング期間における上限付きヒストグラムのバケットから推定した p95 です。データの欠落と一時停止は空白になります。個々のリクエストのトレースではありません。

Waiting for timing samples
所要時間のサンプルを待機中

This monitor reads available native process/service status and the existing loopback /metrics listener. It does not change a monitored service or system DNS. The Launch resolver tab can start a separate ordinary-user process.
このモニタは、利用可能なネイティブのプロセスとサービスの状態、および既存のループバック /metrics リスナーを読み取ります。監視対象のサービスやシステムの DNS は変更しません。「リゾルバの実行」タブでは、通常ユーザーとして別のプロセスを起動できます。

Incoming-query activity is inferred from counter changes between samples. This is not a packet capture: client addresses, query names and query contents are neither collected nor shown.
受信クエリのアクティビティは、サンプル間のカウンタの変化から推定します。パケットキャプチャではありません。クライアントのアドレス、クエリ名、クエリの内容は収集も表示もされません。

The HTTP version preference is a startup setting. Actual HTTP/1, HTTP/2 and HTTP/3 reply counters show what libcurl used; preferring HTTP/3 does not prove that HTTP/3 was negotiated.
HTTP バージョンの優先設定は起動時の設定です。実際の HTTP/1、HTTP/2、HTTP/3 の応答カウンタは libcurl が使用したものを示します。HTTP/3 を優先しても、HTTP/3 がネゴシエートされた証拠にはなりません。

Mean upstream time is the lifetime mean across completed attempts, including failures. Satisfied queries count complete NOERROR or NXDOMAIN replies written to client sockets; truncated replies, other DNS errors and local policy blocks are excluded. Attempts, client queries, coalesced queries and cache hits have different denominators.
平均アップストリーム時間は、失敗を含む完了した試行の稼働期間全体の平均です。処理済みクエリは、クライアントのソケットに書き込まれた完全な NOERROR または NXDOMAIN 応答を数えます。切り詰められた応答、その他の DNS エラー、ローカルポリシーによるブロックは除外されます。試行、クライアントクエリ、まとめたクエリ、キャッシュヒットは分母がそれぞれ異なります。

Traffic bytes and system interface throughput are not exposed by the daemon. They are not estimated from query counts. An unavailable metric is shown as a dash, rather than a zero.
トラフィックのバイト数とシステムインターフェイスのスループットはデーモンから提供されません。クエリ数から推定することもありません。利用できないメトリクスはゼロではなくダッシュで表示されます。

Pause switches to on-demand sampling with Refresh now. Automatic polling also stops while the window is unmapped. Closing the GUI stops its owned resolver; external daemons and services keep running.
一時停止すると、「今すぐ更新」によるオンデマンドのサンプリングに切り替わります。ウインドウが表示されていない間は自動ポーリングも停止します。GUI を閉じると GUI が起動したリゾルバは停止しますが、外部のデーモンとサービスは動作を続けます。

Use the instance selector when several resolvers run. Service state is read independently from the platform service manager and never changes the daemon. If process metadata is restricted, --metrics-port PORT offers traffic-only monitoring without root privileges or inferred startup settings.
複数のリゾルバが動作している場合はインスタンスセレクタを使用してください。サービスの状態はプラットフォームのサービスマネージャから独立して読み取られ、デーモンを変更することはありません。プロセスのメタデータが制限されている場合、--metrics-port PORT を使うと、root 権限や起動設定の推定なしにトラフィックのみを監視できます。

Percentiles are estimates interpolated from bounded histogram buckets over recent samples. Client timings include complete UDP/TCP replies, cache hits, policy blocks and DNS errors. Attempt timings include completed failures but exclude cancelled losing races. No query log is collected. A dash means insufficient samples or an older daemon without histograms; above range means the final unbounded bucket.
パーセンタイルは、最近のサンプルにおける上限付きヒストグラムのバケットから補間した推定値です。クライアントの所要時間には、完全な UDP/TCP 応答、キャッシュヒット、ポリシーによるブロック、DNS エラーが含まれます。試行の所要時間には完了した失敗が含まれますが、取り消された敗者側のレースは含まれません。クエリログは収集されません。ダッシュはサンプル不足、またはヒストグラムのない古いデーモンを意味します。「範囲超過」は上限のない最後のバケットを意味します。

Sampling every {0} s · Read only
{0} 秒ごとにサンプリング · 読み取り専用

Recent interval values use changes between consecutive successful samples. Idle ratios and unsupported metrics appear as a dash. Capacity and policy values describe the latest sample; overview totals describe daemon lifetime.
直近の間隔の値は、連続して成功した 2 つのサンプル間の変化を使用します。アイドル時の比率と未対応のメトリクスはダッシュで表示されます。容量とポリシーの値は最新のサンプルを、概要の合計はデーモンの稼働期間全体を表します。

Export DNSProxy monitoring snapshot
DNSProxy 監視スナップショットを書き出す

Save
保存

Cancel
キャンセル

System follows the GTK theme preference. GTK on Windows and macOS may not read the operating system's setting; choose Light or Dark there. The choice is saved for this user account.
「システム」は GTK のテーマ設定に従います。Windows と macOS では GTK がオペレーティングシステムの設定を読み取れないことがあります。その場合はライトまたはダークを選択してください。選択はこのユーザーアカウントに保存されます。

A timeout retains the last statistics and marks them as stale. Peak sampled values belong to the selected resolver in this GUI session; exact latency maxima belong to the daemon lifetime. Changing the refresh interval changes rate averaging and sampled peaks.
タイムアウトすると最後の統計を保持し、古いデータとして示します。サンプル中の最大値はこの GUI セッションで選択したリゾルバのもので、遅延の正確な最大値はデーモンの稼働期間全体のものです。更新間隔を変更すると、レートの平均化とサンプル中の最大値が変わります。

Start a separate resolver as your desktop user. Stop and close affect only the resolver started by this window. Existing services and system DNS are unchanged.
デスクトップユーザーとして別のリゾルバを起動します。停止と終了は、このウインドウが起動したリゾルバにのみ影響します。既存のサービスとシステムの DNS は変更されません。

Preview a validated command; URL credentials and query values are hidden
検証済みコマンドのプレビュー。URL の認証情報とクエリの値は非表示です

Options validated · Start launches a new GUI-owned resolver
オプションを検証しました · 「起動」で GUI が管理する新しいリゾルバを起動します

Resolver diagnostics
リゾルバの診断

Recent output from a resolver started by this window. The log is bounded; URL credentials and query values are hidden. External service logs retain their operating-system permissions.
このウインドウが起動したリゾルバの最近の出力です。ログには上限があり、URL の認証情報とクエリの値は非表示です。外部サービスのログはオペレーティングシステムの権限を保ちます。

Save aggregate metrics and resource readings as JSON. URLs, startup arguments, file paths and resolver logs are excluded.
集計メトリクスとリソースの値を JSON で保存します。URL、起動引数、ファイルパス、リゾルバのログは含まれません。

Aggregate metrics only
集計メトリクスのみ

No GUI-owned resolver has been started
GUI が管理するリゾルバは起動されていません

Starting the selected resolver…
選択したリゾルバを起動中…

Started PID {0} · waiting for readiness
PID {0} を起動しました · 準備完了を待機中

Stopping the GUI-owned resolver…
GUI が管理するリゾルバを停止中…

Disconnected · last values retained
切断 · 最後の値を保持

Connect to a loopback metrics port to resume monitoring
監視を再開するには、ループバックのメトリクスポートに接続してください

Reading the selected instance
選択したインスタンスを読み取り中

PID {0} · DNS port {1} · metrics {2}
PID {0} · DNS ポート {1} · メトリクス {2}

On demand
オンデマンド

Every {0} s
{0} 秒ごと

{0} · Last good traffic sample {1} s ago
{0} · 最後の有効なトラフィックサンプルは {1} 秒前

Read-only startup settings. Omitted flags use the current C defaults; these are not measurements of negotiated transport or dynamic policy state.
読み取り専用の起動設定です。省略されたフラグは C コードの現在のデフォルトを使用します。ネゴシエートされたトランスポートや動的なポリシー状態の測定値ではありません。

DNSProxy · Desktop monitor
DNSProxy · デスクトップモニタ

Pause
一時停止

Refresh now
今すぐ更新

Resolver options…
リゾルバのオプション…

Start resolver
リゾルバを起動

Stop launched resolver
起動したリゾルバを停止

Demo mode · resolver launch is disabled
デモモード · リゾルバの起動は無効です

Ready · options apply to the next GUI-owned resolver
準備完了 · オプションは GUI が管理する次のリゾルバに適用されます

Monitoring connection
監視の接続

Resolver instance
リゾルバのインスタンス

Automatic selection
自動選択

Reconnect
再接続

Local metrics port
ローカルのメトリクスポート

Connect
接続

Disconnect
接続を解除

DEMO · All values are synthetic. No DNS requests or listeners are created.
デモ · すべての値は合成データです。DNS リクエストもリスナーも作成されません。

All queries
すべてのクエリ

QUERIES / SECOND
クエリ / 秒

Latency history
遅延の履歴

Client reply p95
クライアント応答 p95

Upstream attempt p95
アップストリーム試行 p95

MILLISECONDS
ミリ秒

Estimated latency · last 60 sampling intervals
推定遅延 · 直近 60 回のサンプリング間隔

DNS traffic
DNS トラフィック

Cache and filtering
キャッシュとフィルタ

DoH upstream
DoH アップストリーム

Daemon load
デーモンの負荷

Overview
概要

Waiting for a readable DNSProxy process…
読み取り可能な DNSProxy プロセスを待機中…

Startup options
起動オプション

How to read this
このデータの読み方

Saved for this user account.
このユーザーアカウントに保存しました。

Could not save this choice; it applies to this session only.
この選択を保存できませんでした。このセッションにのみ適用されます。

Sample health
サンプルの状態

Completed upstream attempts · recent interval
完了したアップストリーム試行 · 直近の間隔

Client DNS replies · recent interval
クライアントへの DNS 応答 · 直近の間隔

Endpoints and transfer phases · recent interval
エンドポイントと転送フェーズ · 直近の間隔

Cache and policy
キャッシュとポリシー

Capacity and TCP
容量と TCP

Monitoring
監視

Collect a successful metrics sample before exporting
書き出す前に、メトリクスのサンプルを 1 回正常に取得してください

Monitor preferences · apply immediately
モニタの環境設定 · すぐに適用されます

Appearance
外観

Automatic refresh
自動更新

Show activity chart
アクティビティのグラフを表示

Preferences
環境設定

Preview command
コマンドをプレビュー

Launch resolver
リゾルバの実行

Stop this window's resolver before changing its startup options.
起動オプションを変更する前に、このウインドウのリゾルバを停止してください。

cache
キャッシュ

filtering
フィルタ

EDNS padding
EDNS パディング

HTTP/3 preference
HTTP/3 優先

backup upstream
バックアップアップストリーム

Stop the GUI-owned resolver before applying startup options
起動オプションを適用する前に、GUI が管理するリゾルバを停止してください

Validated invocation · URL credentials and query values are hidden
検証済みの呼び出し · URL の認証情報とクエリの値は非表示です

Export monitoring snapshot…
監視スナップショットを書き出す…

Diagnostics
診断

GUI-owned PID {0} · recent output retained
GUI が管理する PID {0} · 最近の出力を保持

Resolver exited with status {0}
リゾルバはステータス {0} で終了しました

{0}; see Diagnostics
{0}（「診断」を参照）

Choose a metrics port from 1 to 65535, or leave it blank for automatic selection
メトリクスポートを 1 から 65535 の範囲で選択するか、自動選択にする場合は空欄のままにしてください

Resume
再開

Traffic only · port {0}
トラフィックのみ · ポート {0}

Selected PID {0} · unavailable
選択した PID {0} · 利用不可

No fresh data · last values retained
新しいデータなし · 最後の値を保持

Disconnected · statistics held
切断 · 統計を保持中

Waiting for metrics
メトリクスを待機中

{0}. Enable loopback metrics on the service explicitly, or start a separate resolver from Launch resolver.
{0}。サービスでループバックのメトリクスを明示的に有効にするか、「リゾルバの実行」から別のリゾルバを起動してください。

No fresh metrics · last interval retained
新しいメトリクスなし · 最後の間隔を保持

Running PID {0} · metrics responding
PID {0} 実行中 · メトリクス応答あり

DEMO · Receiving metrics
デモ · メトリクスを受信中

Receiving metrics
メトリクスを受信中

Traffic unavailable — last history retained
トラフィックを利用できません — 最後の履歴を保持

p95 estimates from histogram deltas · pauses and missing timings create gaps
ヒストグラムの変化から推定した p95 · 一時停止と所要時間の欠落は空白になります

Invocation values
呼び出しの値

Disabled / unset
無効 / 未設定

{0} samples · {1} s recorded · scale 0–{2} queries/s
{0} サンプル · {1} 秒間を記録 · 目盛り 0–{2} クエリ/秒

Monitor
モニタ

GUI-owned resolver
GUI が管理するリゾルバ

Queries / second
クエリ / 秒

Peak sampled QPS
サンプル中の最大 QPS

Satisfied queries
処理済みクエリ

Mean upstream time
平均アップストリーム時間

NOERROR / NXDOMAIN
NOERROR / NXDOMAIN

SERVFAIL / REFUSED
SERVFAIL / REFUSED

Failed upstream attempts
失敗したアップストリーム試行

Cache hit ratio
キャッシュヒット率

Reused upstream attempts
再利用したアップストリーム試行

Collecting baseline
基準値を取得中

Live interval
ライブの間隔

Resolver counters reset · new baseline
リゾルバのカウンタがリセットされました · 新しい基準値

No fresh metrics · interval unavailable
新しいメトリクスなし · 間隔を利用できません

Refresh interval (seconds)
更新間隔（秒）

Metrics socket timeout (seconds)
メトリクスソケットのタイムアウト（秒）

Chart samples
グラフのサンプル数

No optional features selected
オプション機能は選択されていません

Could not start resolver: {0}
リゾルバを起動できませんでした：{0}

Resolver launch failed: {0}
リゾルバの起動に失敗しました：{0}

Traffic unavailable
トラフィックを利用できません

No fresh data · chart and statistics held
新しいデータなし · グラフと統計を保持中

Waiting for the first traffic sample
最初のトラフィックサンプルを待機中

Running PID {0} · traffic metrics unavailable
PID {0} 実行中 · トラフィックのメトリクスを利用できません

DNSProxy PID {0}
DNSProxy PID {0}

Process settings unavailable
プロセスの設定を利用できません

Collecting baseline…
基準値を取得中…

Startup options unavailable for this process. Traffic monitoring still works through loopback metrics.
このプロセスの起動オプションは利用できません。トラフィックの監視はループバックのメトリクスを通じて引き続き動作します。

Unrecognised arguments present: defaults may differ in this daemon version.
認識できない引数があります：このバージョンのデーモンではデフォルトが異なる可能性があります。

Client reply p50 / p95 / p99
クライアント応答 p50 / p95 / p99

Completed attempt p50 / p95 / p99
完了した試行 p50 / p95 / p99

UDP queries
UDP クエリ

TCP queries
TCP クエリ

In flight
処理中

TCP clients
TCP クライアント

Coalesced UDP queries
まとめた UDP クエリ

Invalid queries / responses
無効なクエリ / 応答

Overload rejections
過負荷による拒否

Truncated UDP replies
切り詰められた UDP 応答

Peak sampled in flight
サンプル中の最大処理中数

Max client reply · daemon lifetime
クライアント応答の最大 · デーモン稼働期間

Cache hits / misses
キャッシュヒット / ミス

Blocked queries / aliases
ブロックしたクエリ / エイリアス

Deny / allow entries
拒否 / 許可エントリ

Blocklist reload failures
ブロックリストの再読み込み失敗

Attempts
試行

Successful / failed attempts
成功 / 失敗した試行

Timeouts
タイムアウト

Max attempt · daemon lifetime
試行の最大 · デーモン稼働期間

Failed completed attempts
失敗した完了済み試行

Reused attempts / completed attempts
再利用した試行 / 完了した試行

HTTP/1 · HTTP/2 · HTTP/3 replies
HTTP/1 · HTTP/2 · HTTP/3 応答

Reused requests / new connections
再利用したリクエスト / 新規接続

Primary / backup attempts
プライマリ / バックアップの試行

Parallel backups / backup wins
並列バックアップ / バックアップの勝利

CPU (% of one core)
CPU（1 コアに対する %）

Peak sampled CPU
サンプル中の最大 CPU

Resident memory
常駐メモリ

Peak sampled memory
サンプル中の最大メモリ

Missed traffic samples · session
取り逃したトラフィックサンプル · セッション

Process uptime
プロセスの稼働時間

Process ID
プロセス ID

Packaged system service
インストール済みのシステムサービス

Daemon / libcurl version
デーモン / libcurl のバージョン

Built HTTP/2 · HTTP/3 support
ビルド時の HTTP/2 · HTTP/3 対応

Interval status
間隔の状態

Observed interval
観測した間隔

Last good sample age
最後の有効なサンプルからの経過

Collection duration
収集の所要時間

Detected resets · session
検出されたリセット · セッション

Completed attempts
完了した試行

Successful attempts
成功した試行

Failed attempts
失敗した試行

Timeouts / completed attempts
タイムアウト / 完了した試行

Reused / completed attempts
再利用 / 完了した試行

FORMERR / NOTIMP / BADVERS / Other
FORMERR / NOTIMP / BADVERS / その他

Primary attempts / replies / failures
プライマリの試行 / 応答 / 失敗

Backup attempts / replies / failures
バックアップの試行 / 応答 / 失敗

Primary / backup race wins
プライマリ / バックアップのレース勝利

Hedges started / suppressed / cancelled
並列リクエストの開始 / 抑制 / 取り消し

Mean queue time
平均キュー時間

Mean TLS time
平均 TLS 時間

Mean time to first byte
最初のバイトまでの平均時間

Cache hits / misses · interval
キャッシュヒット / ミス · 間隔

Cache hit ratio · interval
キャッシュヒット率 · 間隔

Live cache slots / capacity
使用中のキャッシュスロット / 容量

Blocked queries / aliases · interval
ブロックしたクエリ / エイリアス · 間隔

Coalesced UDP queries · interval
まとめた UDP クエリ · 間隔

Policy generation
ポリシーの世代

Policy age
ポリシーの経過時間

Policy memory
ポリシーのメモリ

Reload successes / failures · interval
再読み込みの成功 / 失敗 · 間隔

Active attempts / shared slots
実行中の試行 / 共有スロット

TCP clients / capacity
TCP クライアント / 容量

Overload rejections · interval
過負荷による拒否 · 間隔

TCP source / capacity rejections
TCP の送信元 / 容量による拒否

TCP idle / I/O timeouts
TCP のアイドル / I/O タイムアウト

Resolver uptime from metrics
メトリクスによるリゾルバの稼働時間

Monitoring snapshot exported
監視スナップショットを書き出しました

Export failed: {0}
書き出しに失敗しました：{0}

Monitor collection failed: {0}
モニタの収集に失敗しました：{0}

● {0} incoming queries since last sample
● 前回のサンプル以降の受信クエリ {0} 件

○ Idle · no incoming queries since last sample
○ アイドル · 前回のサンプル以降、受信クエリなし

On
オン

Off
オフ

Explicit
明示

Default
デフォルト

Choose a local file for the monitoring report
監視レポート用のローカルファイルを選択してください

DNS {0} · port {1}
DNS {0} · ポート {1}

metrics {0}
メトリクス {0}

metrics disabled
メトリクス無効

Leave the bootstrap IP empty for a numeric HTTPS endpoint
数値の HTTPS エンドポイントでは、ブートストラップ IP を空欄のままにしてください

Use 1..8 comma-separated unscoped numeric bootstrap IPs
スコープを含まない数値のブートストラップ IP を 1..8 個、カンマ区切りで指定してください

DNS port for a user process
ユーザープロセス用の DNS ポート

Choose the native resolver EXE, not a Windows command script
Windows のコマンドスクリプトではなく、リゾルバのネイティブ EXE を選択してください

Choose the dnsp-modern executable
dnsp-modern の実行ファイルを選択してください

Choose 1..8 numeric listen addresses, one per line or separated by commas
数値の待ち受けアドレスを 1..8 個、1 行に 1 つまたはカンマ区切りで指定してください

Metrics port
メトリクスポート

Primary deadline share
プライマリの制限時間の割合

Upstream connection limit
アップストリーム接続数の上限

TCP connections per source
送信元ごとの TCP 接続数

Request slots per source
送信元ごとのリクエストスロット

TCP idle timeout (ms)
TCP アイドルタイムアウト (ms)

TCP read/write deadline (ms)
TCP 読み書きの制限時間 (ms)

DoH connection deadline (ms)
DoH 接続の制限時間 (ms)

DoH total deadline (ms)
DoH 全体の制限時間 (ms)

UDP reply ceiling (bytes)
UDP 応答の上限（バイト）

DoH connection deadline must not exceed the total deadline
DoH 接続の制限時間は全体の制限時間を超えてはなりません

Hedge delay
並列リクエストの遅延

Choose at most 64 client networks
クライアントネットワークは 64 個まで選択できます

Blocklist reload interval (ms)
ブロックリストの再読み込み間隔 (ms)

{0} must be {1}..{2}
「{0}」は {1}..{2} の範囲で指定してください

Upstreams must be HTTPS URLs without whitespace or fragments
アップストリームは、空白やフラグメントを含まない HTTPS URL にしてください

DNS and metrics ports must differ
DNS ポートとメトリクスポートは別々にしてください

Cache entries
キャッシュエントリ

Serving stale answers requires the answer cache
期限切れの応答を返すには応答キャッシュが必要です

Stale answer window (s)
期限切れ応答の許容時間（秒）

Choose a different host or port for the backup upstream
バックアップアップストリームには別のホストまたはポートを選択してください

Delayed parallel requests require a backup upstream
遅延並列リクエストにはバックアップアップストリームが必要です

Hedge delay must be below the DoH total deadline
並列リクエストの遅延は DoH 全体の制限時間より短くしてください

Client networks are numeric ADDRESS or ADDRESS/PREFIX values
クライアントネットワークは数値の ADDRESS または ADDRESS/PREFIX で指定します

Choose an existing file for --blocklist
--blocklist には既存のファイルを選択してください

Blocklists and allowlists may use at most 64 files in total
ブロックリストと許可リストは合わせて 64 個までのファイルを使用できます

Block response must be refused, nxdomain, nodata or null
ブロック応答は refused、nxdomain、nodata、null のいずれかにしてください

Blocklist reload interval must be 0 or 100..86400000 ms
ブロックリストの再読み込み間隔は 0 または 100..86400000 ms にしてください

Choose an existing file for --ca-file
--ca-file には既存のファイルを選択してください

Policy validation timed out after 30 seconds
ポリシーの検証は 30 秒でタイムアウトしました

Policy validation exited with status {0}
ポリシーの検証はステータス {0} で終了しました

Choose an existing file for {0}
{0} には既存のファイルを選択してください

UDP and TCP listeners
UDP と TCP のリスナー

Metrics listener
メトリクスリスナー

In-memory DNS cache
メモリ内 DNS キャッシュ

Serve stale answers
期限切れの応答を返す

EDNS request padding
EDNS リクエストのパディング

DoH transaction ID normalization
DoH トランザクション ID の正規化

Forward client subnet (ECS)
クライアントサブネット (ECS) を転送

Client allow-list
クライアント許可リスト

Backup upstream
バックアップアップストリーム

Delayed parallel upstream
遅延並列アップストリーム

Primary bootstrap address
プライマリのブートストラップアドレス

Backup bootstrap address
バックアップのブートストラップアドレス

Prefer HTTP/3 (with fallback)
HTTP/3 を優先（フォールバックあり）

Custom CA bundle
カスタム CA バンドル

Domain blocklists
ドメインのブロックリスト

Allowlist exceptions
許可リストの例外

Periodic blocklist checks
ブロックリストの定期確認

Multiple DNSProxy processes found; select one with --pid PID
複数の DNSProxy プロセスが見つかりました。--pid PID で 1 つ選択してください

Service not installed
サービスはインストールされていません

Endpoint does not expose DNSProxy query counters
エンドポイントは DNSProxy のクエリカウンタを提供していません

Metrics port must be 1..65535
メトリクスポートは 1..65535 の範囲で指定してください

Unexpected metrics content type
メトリクスのコンテンツタイプが想定と異なります

Multiple DNSProxy instances found. Choose one in the instance selector.
複数の DNSProxy インスタンスが見つかりました。インスタンスセレクタで 1 つ選択してください。

Metrics disabled. Start dnsp-modern with -m PORT for live traffic.
メトリクスは無効です。ライブのトラフィックを見るには、-m PORT を付けて dnsp-modern を起動してください。

DNSProxy restarted during the sample; refresh to reconnect
サンプル取得中に DNSProxy が再起動しました。更新して再接続してください

Cannot verify this PID's metrics port; omit --pid for traffic-only monitoring
この PID のメトリクスポートを確認できません。トラフィックのみを監視する場合は --pid を省略してください

Selected process does not use that metrics port; omit --pid for traffic-only monitoring
選択したプロセスはそのメトリクスポートを使用していません。トラフィックのみを監視する場合は --pid を省略してください

No DNSProxy process found. Start dnsp-modern, then refresh.
DNSProxy のプロセスが見つかりません。dnsp-modern を起動してから更新してください。

Process settings are unavailable. Enter its loopback metrics port to monitor traffic.
プロセスの設定を利用できません。トラフィックを監視するには、ループバックのメトリクスポートを入力してください。

Selected PID was reused; reopen with the new PID
選択した PID は再利用されました。新しい PID で開き直してください

Local listeners
ローカルリスナー

Client access
クライアントアクセス

DoH upstreams
DoH アップストリーム

Connection limits and deadlines
接続の上限と制限時間

Resolver executable
リゾルバの実行ファイル

Listen addresses (up to 8)
待ち受けアドレス（最大 8 個）

DNS port
DNS ポート

Enable loopback traffic metrics
ループバックのトラフィックメトリクスを有効にする

Allowed client networks (empty serves every source)
許可するクライアントネットワーク（空欄の場合はすべての送信元に応答）

Request slots per source (1–128)
送信元ごとのリクエストスロット（1–128）

Primary HTTPS URL
プライマリ HTTPS URL

Primary bootstrap IPs
プライマリのブートストラップ IP

Backup HTTPS URL
バックアップ HTTPS URL

Backup bootstrap IPs
バックアップのブートストラップ IP

Primary deadline share (1–99%)
プライマリの制限時間の割合（1–99%）

Parallel request delay (ms)
並列リクエストの遅延 (ms)

Enable backup upstream
バックアップアップストリームを有効にする

Delay and race backup requests
バックアップリクエストを遅延させて並列で実行する

Prefer HTTP/3 with fallback
HTTP/3 を優先（フォールバックあり）

Pad EDNS requests
EDNS リクエストにパディングを追加

Forward client subnet (ECS) to the upstream
クライアントサブネット (ECS) をアップストリームに転送

Use transaction ID 0 for eligible DoH requests
対象の DoH リクエストにトランザクション ID 0 を使用

Stale answer window (1–259200 s)
期限切れ応答の許容時間（1–259200 秒）

Blocklist files (one per line)
ブロックリストのファイル（1 行に 1 つ）

Allowlist files (one per line)
許可リストのファイル（1 行に 1 つ）

Block response (refused / nxdomain / nodata / null)
ブロック応答（refused / nxdomain / nodata / null）

File check interval (ms; 0 disables)
ファイル確認の間隔（ms、0 で無効）

Enable DNS cache
DNS キャッシュを有効にする

Answer from expired cache entries when upstreams fail
アップストリームが失敗した場合は期限切れのキャッシュエントリから応答する

Enable domain filtering
ドメインフィルタを有効にする

Upstream connections (1–16)
アップストリーム接続数（1–16）

TCP connections per source (1–128)
送信元ごとの TCP 接続数（1–128）

UDP reply ceiling (512–4096 bytes)
UDP 応答の上限（512–4096 バイト）

Checking policy files with the resolver…
リゾルバでポリシーファイルを確認中…

Select {0}
選択：{0}

Select
選択

DNSProxy · Resolver options
DNSProxy · リゾルバのオプション

Settings apply to the next resolver started by this window. Existing services and adapter DNS are unchanged.
設定は、このウインドウが次に起動するリゾルバに適用されます。既存のサービスとアダプタの DNS は変更されません。

Reset changes
変更をリセット

Close
閉じる

Validate and apply
検証して適用

Saved credentials, query parameters and fragments are hidden. Leaving this field unchanged retains the original full URL; editing it replaces that URL.
保存された認証情報、クエリパラメータ、フラグメントは非表示です。この欄を変更しなければ元の完全な URL が保持され、編集するとその URL が置き換えられます。

One numeric ADDRESS or ADDRESS/PREFIX per line (up to 64). When set, loopback is not implied: add 127.0.0.0/8 and ::1 to keep local clients.
数値の ADDRESS または ADDRESS/PREFIX を 1 行に 1 つ指定します（最大 64 個）。設定するとループバックは自動では含まれません。ローカルクライアントを維持するには 127.0.0.0/8 と ::1 を追加してください。

Used only with a backup upstream. A larger percentage leaves less time for the backup after a slow primary attempt.
バックアップアップストリームがある場合にのみ使用されます。割合を大きくすると、プライマリの試行が遅いときにバックアップに残る時間が短くなります。

Enter up to eight numeric IPs separated by commas. Changing the provider hostname clears the previous list unless edited.
カンマ区切りの数値 IP を 8 個まで入力します。プロバイダのホスト名を変更すると、編集していない限り以前のリストは消去されます。

One complete file path per line. Spaces are part of the path; Browse appends a file.
完全なファイルパスを 1 行に 1 つ指定します。空白はパスの一部です。「参照」でファイルを追加します。

One numeric IPv4 or IPv6 address per line; commas are also accepted.
数値の IPv4 または IPv6 アドレスを 1 行に 1 つ指定します。カンマも使用できます。

Browse…
参照…
"""
