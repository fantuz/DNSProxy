; DNSProxy setup: Japanese texts for the pages and messages that dnsproxy.iss
; adds to the wizard. Inno Setup's own wizard texts come from the compiler.
; Keep the entries of every file in this folder the same;
; tests/test_windows_installer_i18n.py checks them.
[CustomMessages]
TypeFull=デスクトップインターフェイスとリゾルバ
TypeCompact=リゾルバのみ
TypeCustom=カスタムインストール
ComponentCore=DNSProxy リゾルバとサービス用ユーティリティ
ComponentGui=専用の Python/GTK ランタイムを含むデスクトップインターフェイス
RunDesktop=DNSProxy デスクトップインターフェイスを開く
GuiRuntimeInUse=続行する前に、DNSProxy デスクトップインターフェイスと、その専用ランタイムを使用しているユーティリティを閉じてください。
GuiHelpersInUse=専用の GTK バックグラウンドヘルパーを閉じてから、もう一度お試しください。
GuiRuntimeUnknown=専用のデスクトップランタイムが使用中かどうかを確認できませんでした。デスクトッププロセスを閉じてから、もう一度お試しください。
SwitchValue=/%1 には 0 または 1 を指定してください。
OptionsNotWritten=セットアップのオプションを書き込めません。
PowerShellNotStarted=Windows PowerShell を起動できませんでした。
ServiceSetupFailed=サービスのセットアップに失敗しました。セットアップログと Windows のサービスを確認してください。
ServicePageCaption=Windows サービス
ServicePageDescription=DNSProxy の実行方法を選択してください。
ServicePageText=アプリケーションとスタートメニューのショートカットは常にインストールされます。オプションのサービスはバックグラウンドで実行されます。アダプターの DNS 設定は変更されません。Windows の参照先にする前に、リゾルバをテストしてください。
ServiceRegister=DNSProxy を Windows サービスとして登録する
ServiceRetained=既存のサービスとその構成は保持されます。
OptionsPageCaption=サービスのオプション
OptionsPageDescription=ローカル DNS サーバーを構成します。
OptionsPageText=リスナーはローカル専用です。ブートストラップ IP は、選択した HTTPS プロバイダーのものである必要があります。
OptionPort=DNS ポート:
OptionUpstream=HTTPS アップストリーム URL:
OptionBootstrap=数値のブートストラップ IP:
OptionIPv6=IPv6 ループバック (::1) でも待ち受ける
OptionAutoStart=Windows の起動時に自動的に開始する
OptionStartNow=インストール後にサービスを開始する
MetricsPageCaption=ローカルトラフィックの監視
MetricsPageDescription=デスクトップの監視でこのサービスを読み取れるようにするかを選択します。
MetricsPageText=メトリクスは読み取り専用で、127.0.0.1 でのみ待ち受けます。監視を無効にするには 0 を指定します。既存のサービスの設定はアップグレード時に保持されます。
MetricsPort=ループバックのメトリクスポート (0 で無効):
DefaultFolderRequired=DNSProxy は、保護された既定の Program Files フォルダーにインストールしてください。
GuiSetupRequired=このインストールにはデスクトップインターフェイスが含まれています。デスクトップコンポーネントを選択した GUI セットアップを使用するか、先に Windows の「アプリ」からアンインストールしてください。
ServiceSetupFailedFinish=DNSProxy のプログラムファイルはインストールされましたが、Windows サービスのセットアップに失敗しました。エラーとセットアップログを確認してから、セットアップを再実行するか、Windows の「アプリ」から DNSProxy を削除してください。
