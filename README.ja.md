# ePlus AI Toolkit — 日本語

<!-- Source README.md git-blob: 9b187dc0004800a081d742991759567a6a0e8dcf -->

[English](README.md) · [Tiếng Việt](README.vi.md) · [简体中文](README.zh-CN.md) · **日本語** · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Bahasa Indonesia](README.id.md) · [Filipino](README.fil.md) · [Русский](README.ru.md)

> **原文：** [英語版 README](README.md)。この日本語版では、操作方法と注意点を分かりやすく説明しています。コマンドや技術的な条件は原文に合わせていますが、記載と実際の動作が異なる場合はコードと英語版をご確認ください。

**ePlus AI Toolkit** は、Android 端末上の Google One / Google Play で表示される Google AI Pro の特典を確認するためのツールです。**Windows** では PowerShell、**macOS** と **Linux** では Terminal（zsh/bash）から起動します。画面操作用の Textual UI とコマンドライン操作には、共通の Python・ADB・Frida エンジンを使用しています。

![ePlus AI Toolkit の画面](images/terminal-ui-overview.png)

*CI で生成した最新の画面です。[すべてのターミナル画面を見る](https://github.com/hoangsvit/google-ai/pull/123#issuecomment-7405691121)。アカウント、オファー、決済結果はすべて模擬データで、実際の支払いは行っていません。*

> [!CAUTION]
> **非公式のツールです。実際に請求される場合があります。** ダッシュボードの Step 2〜4 では Google Play の決済画面が開き、ユーザーが手動で確認します。旧 Pro CLI の Step 2–5 は所定の確認後に **Subscribe** を自動で押す場合があります。Google Play でアカウント、本日の請求額、更新料金、更新日を確認してください。オファー一覧や決済メッセージだけでは契約の成立を確認できません。

> [!NOTE]
> **初期費用の合計 — 税込みで US$3.08 に抑えられる可能性があります。** メンテナーによると、その後の契約変更で追加料金が発生しなければ、一連の手続きの初期費用は **US$3.08** となる可能性があります。最初の **30 GB + Gmail Professional Add-on** の明細は月額 US$0.89 + US$2.00、州売上税 US$0.14、地方売上税 US$0.05 で、初期プランの合計は **月額 US$3.08** です。これは実際の契約料金であり、カード確認の仮承認や Google AI Ultra の更新料金ではありません。明細は初期プランのみを示し、後続の変更の費用や結果を証明するものではありません。税金、利用資格、追加料金、更新料金は異なる場合があります。確定前に毎回 Google Play の決済画面を確認してください。継続利用や返金は保証されません。

## 免責事項

本プロジェクトは **Google・Google One・Google Play・NetEase・MuMuPlayer と提携・後援・承認関係にない独立した非公式ソフトウェア**です。ソフトウェアは**現状有姿**で提供され、オファーの適用、契約結果や互換性を保証しません。所有または使用権限のある端末・アカウントでのみ使用し、適用法令およびサービス規約を遵守してください。[免責事項全文（英語）](DISCLAIMER.md)と[セキュリティ注意事項](SECURITY.md)を参照してください。

## 1. 利用前の準備

**お使いの OS に合わせて準備してください。** macOS に PowerShell をインストールする必要はありません。

| 項目 | Windows | macOS | Linux |
| --- | --- | --- | --- |
| ターミナル | **PowerShell 5.1 以降** | 標準の **Terminal**（zsh / bash） | **Terminal (sh/bash)**。PowerShell 不要 |
| Python | **3.10 以降**（`python` コマンド） | **3.10 以降**（`python3` コマンド）。起動時に `.venv` を作成 | **3.10 以降**（`python3`）、`.venv` を作成 |
| Git | Git for Windows | Xcode Command Line Tools または Homebrew などで導入 | パッケージ管理で Git を導入 |
| Android 環境 | root と ADB を有効にした端末・エミュレーター。**Windows 版 MuMuPlayer** を使う手順を用意 | root 化した端末・互換エミュレーター。**Mac 版 MuMuPlayer Pro** は Apple Silicon 向けで、Intel Mac には対応していません | root 済み Android を USB 接続し、ADB で 1 台のみ認証 |
| Android アプリ | 使用するアカウントでログインした Google Play Store と Google One | 接続先の Android に同じアプリが必要 | 端末に Google Play Store と Google One が必要 |
| ADB | 必要に応じて Android SDK Platform-Tools を検索・ダウンロード | 別途インストール。例：`brew install android-platform-tools`。`adb devices` で接続を確認 | Platform-Tools を別途導入。`PATH` / `ADB_PATH` |
| Frida | **16.5.9**。Windows 用のセットアップ処理で準備可能 | `.venv` に **16.5.9** を導入。Android 側との互換性を確認 | **16.5.9**。Android 16 以降はブロック |
| 起動コマンド | `.\run-all.ps1` | `sh run-macos.sh` または `ePlus-AI-Toolkit.command` | `sh run-linux.sh` |

どちらの OS でも、**使用権限があり、正しく設定された Android 環境**が必要です。macOS 向けのコードには Steps 0–4 が実装されていますが、**実際の Mac / MuMuPlayer での決済動作は検証されていません**。[Windows 向け手順](docs/INSTALLATION.md)と[macOS 向け手順](docs/MACOS-PREVIEW.md)もご覧ください。

### Windows で必要なもの

- **PowerShell 5.1 以降**と **Python 3.10 以降**が動く Windows。
- 別途インストールした MuMuPlayer。Android インスタンスで root と ADB を有効にしてください。
- Google Play Store と Google One。特典を確認したい Google アカウントでログインしてください。
- 接続可能な ADB と、Android に対応した **Frida 16.5.9**。必要に応じてツールが準備を補助しますが、**MuMuPlayer 自体はインストールしません**。

### 手順 1 — MuMuPlayer をインストールする

[MuMuPlayer の公式サイト（NetEase）](https://www.mumuplayer.com/download/)から Windows 版を入手してください。非公式の配布サイトは避けてください。

起動後、Android インスタンスの root と ADB デバッグを有効にします。Google Play Store と Google One が使えることを確認し、対象のアカウントでログインしてください。

画像付きの説明は [GitHub Wiki のインストールガイド](https://github.com/hoangsvit/google-ai/wiki/Install)にもあります。

## 2. インストールと起動

PowerShell で次を実行します。

```powershell
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
.\run-all.ps1
```

既にクローン済みの場合：

```powershell
git fetch origin
git switch main
git pull --ff-only origin main
.\run-all.ps1
```

**引数なし**では Textual ダッシュボードが開き、購入処理は自動開始されません。必要に応じて Textual / ADB / Frida の準備が行われます。通常、事前の `setup_env.py` 実行は不要です。環境設定によりエミュレーター・プロキシ・ネットワーク設定が変更される場合があります。

ADB が PATH にある場合は接続を確認できます。

```powershell
adb devices
```

状態は `device` である必要があります。`offline` や `unauthorized` の場合は設定を確認してください。[詳細トラブルシューティング](docs/DETAILED-GUIDE.md)。

### 最新版で動かない場合は、公開済みのリリースを試す

最新のソースコードの実行でエラーが起きたら、[GitHub Releases](https://github.com/hoangsvit/google-ai/releases) の**公開済みリリース**を試せます。リリースノートを読み、Windows 向けの添付ファイルがあればダウンロードしてください。GitHub が自動生成する **Source code (zip)** しかない場合は ZIP をダウンロードして展開し、展開先で PowerShell を開いて次を実行します。

```powershell
.\run-all.ps1
```

**Source code (zip) はビルド済み `.exe` やインストーラーではありません。** 現在の作業フォルダーを上書きせず、**別のフォルダー**に保存してください。古いリリースには最近の修正が含まれない場合があります。Windows、Python、MuMuPlayer、ADB/Frida および決済に関する注意事項は変わりません。解決しない場合は[トラブルシューティング](docs/DETAILED-GUIDE.md)や [Issues](https://github.com/hoangsvit/google-ai/issues) を参照してください。

## macOS — インストールと起動

macOS では **Git**、**Python 3.10+**、**Android SDK Platform-Tools (ADB)** をインストールします（Homebrew: `brew install android-platform-tools`）。root 対応で Google Play Store と Google One が利用できる Android 端末または互換エミュレーターが必要です。Mac の **MuMuPlayer Pro は Apple Silicon 向け**で、Intel Mac は別の Android 環境が必要です。

**Terminal** で実行：

```sh
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
adb devices
sh run-macos.sh
```

`sh run-macos.sh` は **ステップ 0–4** を含む Textual 画面を開きます。`--check` は環境を確認し設定を変更する場合があり、`--list` はオファー照会のみです。`--step 2` は画面の初期選択だけで、**自動決済しません**。ステップ 2–4 は実際に請求される可能性があり、毎回確認が必要です。**Mac/MuMu 実機での決済は未検証です。** [Mac 詳細ガイド](docs/MACOS-PREVIEW.md) を参照。

## Linux — インストールと起動

Ubuntu x86_64 では Git、`venv` と `pip` が使える Python 3.10 以降、Android SDK Platform-Tools を用意します。`adb` を `PATH` に追加するか、実行ファイルを `ADB_PATH` で指定してください。Google Play ストアと Google One が入った root 化済みの Android 端末を USB で接続します。USB デバッグを有効にし、端末のロックを解除して接続を許可します。ADB に `device` と表示される端末が 1 台であることを確認してください。

```sh
git clone --branch main --single-branch https://github.com/hoangsvit/google-ai.git
cd google-ai
"${ADB_PATH:-adb}" devices
sh run-linux.sh
```

**`main` ブランチを使用：** Linux 対応がマージされたら、上記のコマンドで `main` を直接取得してください。開発用ブランチや PR ブランチへの切り替えは不要です。

`run-linux.sh` を含むバージョンを使用してください。起動スクリプトはダッシュボードを開き、指定バージョンの Textual と Frida 16.5.9 をローカルの `.venv` にインストールします。Ubuntu で仮想環境を作成できない場合は、`python3-venv` または使用中の Python に対応する venv パッケージをインストールしてください。

- `sh run-linux.sh --check` は Step 0 を実行します。Android、Frida、ネットワークの設定が変わる場合があります。
- `sh run-linux.sh --list` は Step 1 を実行して特典を一覧表示します。決済は開始しませんが、Android 環境の準備が行われる場合があります。
- `sh run-linux.sh --step 3` は Step 3 を選択した状態で詳細設定を開きます。`sh run-linux.sh --sequence` は Step 2 からのガイド付き設定を開きます。どちらもステップを自動実行しません。

**Android 16 以降:** 指定バージョンの Frida 16.5.9 は Android 16 に対応していないため、Linux の起動スクリプトは端末のセットアップを開始せずに停止します。USB 接続は **Diagnose Android connection** で確認できます。

**Steps 2–4 では、Google Play で実際に請求が発生することがあります。** 各ステップで個別に承認し、現在の Play アカウントと対象のオファーを確認します。次のステップに進む前に、Google Play で登録状況と更新日を確認してください。Linux の決済は模擬テストで検証しており、実機での一連の動作確認は未完了です。 [Linux の設定、USB のトラブル対処と検証](docs/LINUX.md).

## 3. ダッシュボードの使い方

ステップの実行中は、**Check Device & Offers**、**Run**、実行モードやステップの切り替えを一時的に無効にし、複数の処理が同時に始まらないようにします。Step 0 ではローカル設定が変更される場合があります。Step 1 は購入を開始しませんが、事前準備で ADB / Frida の設定が変わることがあります。次に進む前に Google Play で結果を確認してください。**Stop や Exit では、送信済みの決済を取り消せません。**

**Check Device & Offers** を押すと **Step 1 — Available offers** が実行され、オファーを照会します。**購入処理は開始しません**。**Live Status** と **Debug** で進行状況を確認します。ログ更新が 30 秒ない場合の警告は、フリーズの確定ではありません。

ダッシュボードで **Check Device & Offers** を選ぶと、`g1.30gb`、`g1.workspace_addon`、`g1.ai.pro` を読み取り専用で一度だけ照会します。Google Play が返した、料金設定が 1 段階の有料月額プランを一覧で確認できます。一覧はスクロールできます。中止を要求するには **Stop check** または Exit を選んでください。一覧表示は利用資格の確認や決済の許可を意味しません。[SKU 照会](docs/SKU-EXPLORER.md)を参照してください。

画面が待機中は、既存の ADB 接続を約5秒ごとに確認します。ADB または Android 端末が見つからない場合は、対処方法をポップアップで案内します。確認は自動的に続き、端末の状態が更新されますが、再接続だけで決済ステップは解除されません。ステップ実行中や別のダイアログ表示中は監視を一時停止します。バックグラウンドでのインストールや端末への接続は行いませんが、`adb devices` により PC 上の ADB サーバーが起動する場合があります。

Windows で **Check Device & Offers** を実行すると ADB を探し、必要に応じて公式の Android SDK Platform-Tools のダウンロードを試みます。ダウンロードやインストールに失敗した場合は **Debug** を確認してください。macOS では Mac 向けの手順で Platform-Tools をインストールします。MuMu は別途インストールして起動し、root と ADB デバッグを有効にして、Google Play と Google One にログインしてください。

### プランの選び方：Ultra と Pro

ダッシュボードには **Settings**、**Ultra**、**Pro** タブがあります。既定では **Ultra** はプラン選択ドロップダウン（`Ultra 30 TB · g1.ai.pro` または `Ultra 20 TB · g1.20tb.v2`）と **Run this step** によるワンショット一括チェックアウトを提供し、**Legacy steps  +** を開くと保護された 3 段階の Plan A 手順を利用できます（[Ultra 一括チェックアウト案内](docs/ultra-bundle-checkout.md)）。**Pro** タブ（**Scan and review Pro offers**）は `$0` の Pro トライアルを検索して選択画面を表示し、Continue は Android で決済画面を開く要求を出しますが成功は保証されません。

> [!WARNING]
> **Antigravity の互換性に関する警告：** 15 か月の Pro トライアル（`g1.2tb.ai.15months_eft`）では Antigravity の高度なモデルへのアクセスが制限される可能性があるとコミュニティで報告されています。Google はこの SKU 固有の制限を確認していません。他のトライアルでも互換性は保証されないため、Google の公式サービスで特典を確認してください。

**Ultra**（既定のワンショット構成）では `Ultra 30 TB · g1.ai.pro` または `Ultra 20 TB · g1.20tb.v2` を選んで **Run this step** を押すと、現在の Google Play アカウントを確認し、17 件の Pro トライアル候補と選択中の Ultra SKU（15 か月・18 か月を除く）を照会します。初回 `$0` トライアルを期間の短い順に並べて有料の月額 Ultra を最後に追加した一覧を確認画面に表示し、**Continue** で Google Play の決済画面を開きます（ボタン表示は **Opening...**）。**Pro** で **Scan and review Pro offers** の横にある **Run this step** を選択して検索し、**All Offers**（既定）、**Exclude 15-Month Offer**、または **Custom Selection** を選びます。フィルターは確認対象を変更します。選択の動作はオフラインテストで検証されていますが、実際の Android 端末での決済は未検証です。表示されたオファーは利用資格を保証しません。**Continue** から公式サービスで利用可能なオファーを確認し、契約してください。

状態は **Ready** から **Scanning**、**Review** へ移行します。Continue は Android 上で決済画面の起動を要求しますが、成功は保証されません。検索または決済起動の失敗は **Failed**、Pro 検索が成功してもオファーがない場合は **Completed** になります。Cancel または Esc でキャンセルして **Ready** に戻り、決済は開始しません。選択が空の場合は Continue を無効にします。Completed は Pro 検索成功でオファーがなかった場合、または決済画面が開いたと報告された場合を示します。どちらも契約の有効化を意味しません。結果が不明な場合は再試行前に Google Play を確認してください。

| | **Ultra** | **Pro** |
|---|---|---|
| ダッシュボードのタブ | **Ultra**：既定のワンショット一括（`30 TB` `g1.ai.pro` / `20 TB` `g1.20tb.v2`）＋ **Legacy steps  +**（CLI と履歴では Step 2–4） | **Pro**：1 ステップ、**Run this step** |
| できること | `$0` Pro トライアル＋選択した有料 Ultra を末尾に含む一括チェックアウト；**Legacy steps  +** は **30 GB + Gmail Add-on** から Gmail Add-on を **Ultra** に置換し **30 GB** を削除 | Pro トライアル情報を検索し選択画面を表示 |
| 必要な金額 | 実際のサブスクリプション料金が発生します。一括チェックアウトは月額 Ultra 料金が当日請求される場合があり、文書上の Plan A 初回バンドルは US$3.08 です（冒頭参照） | 料金やカード確認の要件は Google が決定します。公式決済画面で確認してください |
| チェックアウトの前 | チェックアウトごとに項目・金額・警告を含む個別の確認画面を表示 | 検索結果と Continue、Cancel を表示；Android の Google One と Google Pay が閉じられる場合があります |
| 最終確認 | Google Play で確認します | Continue は Android 上で決済画面の起動を要求します。確認前に実際の条件を確認してください。ツールは契約を自動で確定しません |
| アカウント | アクティブな Play アカウントを読み取ります；Plan A Step 3–4 には一致する既存購入が必要 | 利用資格は Google が決定します |
| 更新 | Google Play の規定に従います | Google One / Google Play で条件を確認してください |
| 結果 | Google Play で確認してください | Google One または Google Play の定期購入で確認してください。利用資格は保証されません |

どちらのタブも、利用資格、無料での登録、返金を保証するものではありません。Ultra ワンショット一括フローと Pro の手順は、実際の Windows・macOS・Linux 端末や本番の Google Play ではまだ検証されていません。

**Settings** では端末とオファーを、**Ultra** / **Pro** ではオファー照会や契約確認を行います。**Ultra** で **Legacy steps  +** を開いた際の進捗欄では実行中のステップが強調され、Google Play で結果を確認した後に **Verified** が表示されます。ツール名の横には、使用中のリリースのバージョンか短いコミット ID が表示されます。リリースのバージョンは [GitHub Releases](https://github.com/hoangsvit/google-ai/releases) と比較できます。上部には現地の日付と時刻、UTC との時差も表示されます。下部の左側には **Debug**、**Run**、**Quit** が並びます。右側の **Support** には、Telegram のお知らせ用リンク **Announcements** と会話グループ用リンク **Group Chat** があります。起動時に **Settings** で、Git の作業コピーは GitHub の `main` ブランチと、リリース ZIP は最新の安定版と照合されます。更新の有無や履歴の分岐を表示するだけで、ローカルファイルは変更しません。タグ付きのリリースには、そのバージョンが表示されます。リリース後の `main` では直近の安定版にコミット ID が付き、それ以外のタグなし作業コピーでは `dev-` が付きます。

**Ultra** タブでは、既定でドロップダウンから `Ultra 30 TB · g1.ai.pro` または `Ultra 20 TB · g1.20tb.v2` を選んで **Run this step** を押します（[Ultra 一括チェックアウト案内](docs/ultra-bundle-checkout.md)）。従来の 3 段階 Plan A を使う場合は **Legacy steps  +** を展開し、Step 1、2、3 のいずれか（コマンドラインと履歴では Step 2–4）を選んで **Run this step** を押します。**Check Device & Offers** は任意です。確認画面には現在の Play アカウントが表示されます。別のアカウントを指定する場合は **Choose account** を使います。ツールは決済画面を開く前に、端末、現在の Play アカウント、対象プランを確認します。

Step 2、3、4 は個別に実行できます。Step 3 には選択した Play アカウントの **30 GB + Gmail アドオン**、Step 4 には **30 GB + Ultra** の購入が必要です。30 GB の削除が更新日まで延期される場合があります。ツール外で購入したプランも、選択したアカウントの Google Play 購入記録と一致すれば利用できます。

**Due today**、**Upcoming charges** と適用日をそれぞれ確認してください。Google Play で手動で確定した後、**Check subscription** で結果を確認します。処理中の支払いがある場合は、再試行する前に注文の状況を確認してください。

**Ultra** のモード：

**Run this step** は選択したステップだけを実行します。ランチャーからガイド付きモードで開いた場合は、**Start sequence** で選択中の Ultra ステップから開始します。

| Step | 内容 | リスク |
| --- | --- | --- |
| **0 — Environment** | Android / ADB / Frida の診断・準備 | 購入は行わないが環境設定を変更し得る |
| **1 — Available offers** | Google Play のオファー照会 | 購入は行わないが事前準備は環境を変更し得る |
| **2 — Initial** | 30 GB と Gmail アドオンを申し込みます。 | **実際に請求される可能性あり** |
| **3 — Add Ultra** | 30 GB を維持し、Gmail アドオンを Ultra に変更します。 | **実際に請求される可能性あり** |
| **4 — Strip base** | 30 GB を削除し、Ultra を維持します。 | **実際に請求される可能性あり** |

TUI では**購入ステップごとに明示的な承認**が必要です。チェックアウトを送信した旨が表示されても、[Google Play の定期購入](https://play.google.com/store/account/subscriptions)で現在の契約、料金、更新日を確認してください。実際に変更を確認した場合のみ **Verified in Google Play → Next** を選びます。ツール単体では契約成立を証明できません。

**Stop / Exit：**Step 0〜1 の **Stop check** はローカル処理の中止を要求します。Ultra/Pro の読み取り専用スキャン中は **Stop scan** でスキャンプロセスを終了できます（**Ultra** ではプラン行の **Run this step** が **Stop scan** に変わり、別タブへ移ると **Live Status** に表示されます。**Pro** では **Live Status** に表示されます）。承認後に決済画面を開く段階ではボタンが **Opening...** に変わり、途中停止できません。Step 2〜4 の **Stop after this step** は後続ステップを止めますが、**処理中の決済を強制終了しません**。Ultra/Pro の決済起動中や Step 2〜4 の決済中の **Q / Exit** は現在の処理終了後に終了します。**D** は詳細ログ、**R** は選択中のモード実行です。

### 端末情報、アカウント、履歴

Device 欄には、取得できた Android のバージョン、SDK、ABI、ADB 接続情報が表示されます。マウスを重ねると詳細を確認できます。Account 欄の横にある **Choose account** は Android にログイン済みのアカウントを一覧表示します。Play Store と Google One の両方で目的のアカウントを選び、実行したいステップを再試行してください。Play Store が使用中のプロフィールのメールアドレスを明示している場合、その情報で識別します。

**Live Status** に進行状況と経過時間が表示されます。**Debug** でログを開き、**Run this step** で選択したステップを実行します。

Windows では、操作する MuMu インスタンスだけを ADB で接続し、**Choose account** を開き、**Remove account in Android** を選びます。Android の設定画面で対象のアカウントを選び、**アカウントを削除**を確定します。そのインスタンスからアカウントと同期済みのデータが削除されます。定期購入は Google Play で別途管理します。ダッシュボードに戻り、**Done managing** を選んでから、使用するアカウントで Step 1 を実行してください。PowerShell を使う場合は、実行中のステップが完了してからダッシュボードを閉じ、`adb devices` で確認したシリアル番号を指定して `.\run-all.ps1 -ManageAndroidAccounts -Serial <exact-adb-serial>` を実行します。

**Activity history** は実行開始、結果、**Verified in Google Play → Next** の操作を `logs/stage-history/` に保存します。起動時に最新の履歴が表示されます。アカウントを選ぶと、そのアカウントの履歴を確認できます。**↺** は実行を試みたステップです。契約内容は Google Play で確認してください。

起動時に Android 端末が未接続の場合や、待機中に接続が切れた場合に通知が表示されます。閉じた通知は、接続状態が変わるまで再表示されません。

接続切れの画面には **Retry connection** があり、処理中は **Retrying…** と経過秒数を表示します。**Got it** で閉じられます。Windows ではローカルのエミュレーターへの再接続を試みます。ステップ開始時に ADB 端末が見つからない場合も同様です。参照処理でアプリが起動しない場合は一度だけ再起動を試みます。失敗した場合は MuMu を閉じて開き直し、Android の起動完了後に Step 1 を再実行してください。Windows の ダッシュボードでは、Step 1〜4 で Google Play Store と Google One を開き直してから、特典の照会や契約変更を始めます。**Settings** の **Reload** は処理待機中の画面をローカルのコードで再起動し、新しいセッションを開始します。

## 4. 旧コマンドライン

現在の ダッシュボードを使用してください。旧 CLI は実際の決済を自動で開始する場合があります。

## 5. よくある問題と結果

- **MuMu/ADB が見つからない：**エミュレーターの起動、root、ADB 許可、接続を確認。
- **Frida エラー：**ログと **16.5.9** / Android の互換性を確認。
- **オファーがない：**Google One / Play Store を起動し、**Step 1** を再実行。
- **アカウントが異なる：**Play Store のログイン先を確認し、チェックを回避しない。
- **チェックアウト送信表示：**契約成立とは限りません。再試行前に Google Play で確認。
- **セキュリティエラー（例：OR-REH-04）：**課金ステップを止めて正規のアカウント保護手順に従う。

ログは `logs/`、レポートは `ultra0-report/` に保存されます。**アカウント情報、トークン、決済情報を含む生データを共有しないでください。** CI では静的テストや模擬環境での検証のみを行い、実際の購入が成功するかどうかは確認していません。

Android アプリが見つからない場合は、**Open Google Play** を選ぶと端末に Google One のストアページが開きます。Google Play でアプリをインストールまたは有効化し、Google One を一度開いてから Step 1 を再実行してください。Google Play ストアが無効なら Android の設定で有効化します。ストアが入っていないエミュレーターでは、Google Play 付きのイメージを使用してください。

## コミュニティサポートと関連プロジェクト

ePlus AI Toolkit のインストールや使用に問題があれば、[ePlus の Telegram サポート・交流投稿](https://t.me/eplus_news/29)で相談したり、トラブルシューティング情報を交換したりできます。再現可能な不具合は [GitHub Issue](https://github.com/hoangsvit/google-ai/issues) で報告してください。**パスワード、OTP/2FA コード、オファー・購入トークン、個人情報を含むログ、カード情報を公開しないでください。** Google の公式サポートではありません。

**Telegram Boost でプロジェクトを応援：** ePlus AI Toolkit が役に立ち、Telegram Premium をご利用の場合は、お持ちのブーストを使って [@eplus_news をブースト](https://t.me/eplus_news?boost) していただけると幸いです。チャンネルのコミュニティ機能の拡充につながります。ブーストは任意であり、ツールの利用、機能、サポートには影響しません。

**Google AI Pro の特典に参加できない場合：**別の ePlus.DEV プロジェクト [Muse Invite Hub](https://github.com/ePlus-DEV/muse-invite-hub) で [Muse の招待コードを探す／共有する](https://muse.eplus.dev/) こともできます。**Muse は別サービス**であり、その招待コードは **Google AI Pro のサブスクリプションの代わりにならず、利用権を付与しません**。コードの有効性や地域・アカウント条件は保証されません。

## リポジトリの構成

これまでの手順との互換性を保つため、起動スクリプトと主要な Python モジュールはリポジトリのルートに配置しています。Windows では `run-all.ps1`、Mac では `run-macos.sh` を使ってください。

| ファイル・フォルダー | 内容 |
| --- | --- |
| `run-all.ps1` | Windows 用。Textual ダッシュボードと CLI を起動 |
| `run-macos.sh`、`ePlus-AI-Toolkit.command`、`macos_runner.py` | Mac 用。Steps 0–4 の起動・制御を担当。実機での決済は未検証 |
| `tui.py`、`tui_core.py`、`ultra0.py`、`setup_env.py`、`device_selector.py`、`query_sku.py` | 現在使用している Python の処理と補助ツール |
| [`tools/windows/`](tools/windows/README.md) | 必要な場合に使う Windows の手動セットアップ |
| [`legacy/windows/`](legacy/windows/README.md) | 以前の .bat ファイル。一部は `--force` でアカウント確認を省略するため、**実際の課金につながる可能性**があります |
| `scripts/`、`assets/` | 補助スクリプトと Android / Frida 用ファイル |
| `tests/`、`.github/workflows/`、`docs/` | テスト、GitHub Actions、ドキュメント |

## ドキュメントと開発への参加

[英語版 README](README.md) · [Install Wiki](https://github.com/hoangsvit/google-ai/wiki/Install) · [詳細ガイド](docs/DETAILED-GUIDE.md) · [原作者のステップ](docs/ORIGINAL-STEPS.md) · [免責事項](DISCLAIMER.md) · [セキュリティ](SECURITY.md) · [貢献](CONTRIBUTING.md) · [著作権表示](THIRD_PARTY_NOTICES.md)

[プロジェクト構成](docs/PROJECT.md)、[ダッシュボード／CLI](docs/USAGE.md)、[Ultra 一括チェックアウト](docs/ultra-bundle-checkout.md)、[Pro トライアル詳細](docs/PRO-TRIALS.md)、[決済の安全](docs/SAFETY.md)、[作者のメモ](docs/AUTHOR-NOTES.md)、[AI エージェント規約](AGENTS.md)も参照してください。GitHub Actions は Python、PowerShell、Textual、模擬 Frida/Billing を検証しますが、**実際の Google Play 決済は行いません**。CI のテストに成功しても、実機で動作することやアカウントの利用資格は保証されません。

## クレジット

原作者、メンテナー、すべての貢献者に感謝します。詳細は[貢献者一覧とクレジット](CONTRIBUTORS.md)をご覧ください。元の MIT 著作権表示は [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) に保持されており、無関係な新規の貢献に自動的にライセンスを付与するものではありません。

[ドキュメント一覧](docs/README.md) · [旧版の日本語参考資料](docs/i18n/README.ja.md) · [決済の注意事項](docs/SAFETY.md)
