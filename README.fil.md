# ePlus AI Toolkit — Filipino

<!-- Source README.md git-blob: 9b187dc0004800a081d742991759567a6a0e8dcf -->

[English](README.md) · [Tiếng Việt](README.vi.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Bahasa Indonesia](README.id.md) · **Filipino** · [Русский](README.ru.md)

Toolkit sa terminal para sa **Windows, macOS at Linux** upang suriin ang mga alok ng Google One at mga pagbabago sa subscription ng Google AI sa pamamagitan ng Android, ADB, Frida at Google Play. PowerShell/Python ang launcher sa Windows; katutubong shell at iisang Python adapter ang ginagamit sa macOS at Linux.

![Pinakabagong dashboard ng ePlus AI Toolkit](images/terminal-ui-overview.png)

*Dashboard mula sa CI. [Lahat ng terminal preview](https://github.com/hoangsvit/google-ai/pull/123#issuecomment-7405691121). Simulado ang mga account, alok at resulta; walang totoong pagbabayad.*

> [!CAUTION]
> **Hindi opisyal na proyekto; posibleng magkaroon ng totoong singil.** Maaaring magbukas ang dashboard Steps **2–4** ng Google Play checkout para sa manu-manong pagkumpirma. Maaaring awtomatikong magsimula ng pagbili ang lumang CLI scripts; gamitin ang kasalukuyang dashboard. Tiyakin sa Google Play ang account, singil ngayon, susunod na presyo at petsa ng renewal. Hindi patunay ng eligibility o aktibong subscription ang mga alok o mensahe ng checkout.

> [!NOTE]
> **Posibleng US$3.08 lamang ang unang gastos, kasama ang buwis.** Ayon sa maintainer, maaari itong maging kabuuang unang gastos kung walang karagdagang singil sa mga susunod na pagbabago. Ang nakatalang paunang subscription na **30 GB + Gmail Professional Add-on** ay US$0.89/buwan + US$2.00/buwan, US$0.14 na buwis ng estado at US$0.05 na lokal na buwis, kabuuang US$3.08/buwan para sa unang bundle. Totoong singil ito, hindi card verification hold o regular na presyo ng Google AI Ultra. Ang resibo ay para lamang sa unang bundle at hindi nagpapatunay ng presyo o tagumpay ng susunod na pagbabago. Maaaring mag-iba ang buwis, eligibility, karagdagang singil at renewal. Suriin ang bawat checkout bago kumpirmahin; walang garantiya ng tuloy-tuloy na access o refund.

## 1. Paunawa at limitasyon

**Independiyente at hindi opisyal ang ePlus AI Toolkit.** Hindi ito kaakibat, ineendorso o sinusuportahan ng Google, Google Play, Google One, NetEase o MuMuPlayer.

Ibinibigay ang software kung ano ito, walang garantiya sa eligibility, presyo, tuloy-tuloy na access, resulta ng pagbabayad, kaligtasan ng account o compatibility ng emulator. Maaaring maningil ang Steps 2–4 at makapagbago ng Android, Frida o network settings ang paghahanda. Gumamit lamang ng awtorisadong account at device, sundin ang mga tuntunin at batas, at beripikahin ang bawat singil at renewal sa Google Play. Hindi binabawi ng Stop/Exit ang naipadalang checkout.

Basahin ang [buong disclaimer](DISCLAIMER.md) at [mga pag-iingat sa seguridad](SECURITY.md). Hindi inaalis ng mga ito ang pananagutang hindi maaaring ibukod ayon sa batas.

## 2. Pag-install at paghahanda

Piliin ang gabay para sa iyong operating system. PowerShell sa Windows; Terminal (zsh/bash o sh) sa macOS at Linux, walang kailangang PowerShell.

| Software / configuration | Windows | macOS | Linux |
| --- | --- | --- | --- |
| Shell | PowerShell 5.1+ | Terminal zsh/bash | Terminal sh/bash |
| Python | 3.10+ (`python`) | 3.10+ (`python3`), lokal na `.venv` | 3.10+ (`python3`), lokal na `.venv` |
| Git | Git for Windows | Xcode Command Line Tools o Homebrew | Package manager |
| Android | Rooted, may ADB; MuMuPlayer para sa Windows | Rooted device/emulator; MuMuPlayer Pro for Mac sa Apple Silicon, hindi Intel | Rooted USB phone, isang awtorisadong ADB connection |
| Apps | Google Play Store at Google One, naka-sign in sa tamang account | Pareho | Parehong apps sa phone |
| ADB / Platform-Tools | Kayang hanapin/i-download ng launcher | I-install nang hiwalay: `brew install android-platform-tools`; `adb devices` | Hiwalay na install; PATH o ADB_PATH |
| Frida | 16.5.9, inihahanda kung kailangan | 16.5.9 sa lokal na .venv; suriin ang Android compatibility | 16.5.9; naka-block ang Android 16+ |
| Simula | `.\run-all.ps1` | `sh run-macos.sh` o `ePlus-AI-Toolkit.command` | `sh run-linux.sh` |

Kailangan sa tatlong platform ang maayos at awtorisadong Android environment. Steps 0–4 ang nasa dashboard. Hindi pa napatunayan ang aktuwal na checkout sa Mac/MuMu at end-to-end test ng rooted Linux device. [Windows](docs/INSTALLATION.md), [macOS](docs/MACOS-PREVIEW.md), [Linux](docs/LINUX.md).

### Mga kailangan sa Windows

- Windows na may PowerShell 5.1+ at Python 3.10+.
- Hiwalay na naka-install na MuMuPlayer; Android instance na nagpapahintulot ng root at ADB.
- Google Play Store at Google One na naka-sign in sa account na gagamitin.
- ADB connection; mahahanap o mada-download ng toolkit ang Android SDK Platform-Tools, ngunit hindi nito ini-install ang emulator.
- Compatible na Frida 16.5.9 sa host at device; depende sa emulator at Android version.

### Step 1 — I-install ang MuMuPlayer

Hindi kasama sa repository at hindi awtomatikong dina-download ang MuMuPlayer. Kunin ang Windows edition mula sa [opisyal na website ng NetEase](https://www.mumuplayer.com/download/); iwasan ang third-party mirrors. Buksan ito, paganahin ang root at ADB debugging, tiyaking may Google Play Store at Google One at mag-sign in sa account na susuriin. [Gabay na may mga larawan sa Wiki](https://github.com/hoangsvit/google-ai/wiki/Install).

### Step 2 — Kunin ang toolkit

Buksan ang PowerShell sa napiling folder:

```powershell
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
.\run-all.ps1
```

Kung naka-clone na, mag-update muna:

```powershell
git fetch origin
git switch main
git pull --ff-only origin main
.\run-all.ps1
```

Binubuksan ng command na walang argumento ang Textual dashboard at ini-install ang nakatakdang dependency kung kailangan. Sa pagsusuri, maaaring hanapin o i-install ang ADB at Frida. Karaniwang hindi kailangang patakbuhin muna ang `setup_env.py`. Maaaring baguhin ng paghahanda ang Android, Frida o emulator settings.

Kung may ADB error, tiyaking tumatakbo ang MuMu at pinagana ang debugging. Kung nasa PATH ang ADB:

```powershell
adb devices
```

Dapat `device` ang status, hindi `offline` o `unauthorized`. Kung wala sa PATH, hayaang hanapin ng toolkit ang Platform-Tools o sundin ang [detalyadong gabay](docs/DETAILED-GUIDE.md).

### Alternatibong naunang release

Kung may error sa bagong bersyon, tingnan ang [GitHub Releases](https://github.com/hoangsvit/google-ai/releases), basahin ang release notes at kunin ang Windows package kung mayroon. Kung Source code (zip) lang ang available, i-extract ito at patakbuhin ang `.\run-all.ps1` sa PowerShell sa folder. Hindi prebuilt `.exe` o installer ang source ZIP. Ilagay sa hiwalay na folder para maikumpara at maibalik ang dating bersyon. Maaaring wala sa lumang release ang bagong fixes; kailangan pa rin ang Windows, Python, MuMuPlayer, ADB/Frida at mga pag-iingat sa pagbabayad. [Mag-ulat ng isyu](https://github.com/hoangsvit/google-ai/issues) kung nagpapatuloy.

## macOS — I-install at patakbuhin

Gamitin ang Terminal (zsh/bash), hindi PowerShell. Huwag patakbuhin ang Windows-only `.ps1`, `.bat` o `setup_env.py`. Ang [macOS launcher](docs/MACOS-PREVIEW.md) ay nagbubukas ng shared Textual dashboard Steps 0–4. Posibleng maningil ang 2–4; kailangan ng hiwalay na kumpirmasyon, nakikilalang Play account at tugmang alok. Tinatanggihan ng adapter ang `--force`.

Kailangan ang Git, Python 3.10+, ADB (Homebrew: `brew install android-platform-tools`), at rooted Android device/emulator na may Google Play Store at Google One. Para sa Apple Silicon ang MuMuPlayer Pro for Mac; ibang compatible na rooted Android ang kailangan sa Intel.

```sh
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
adb devices
sh run-macos.sh
```

Inihahanda ng launcher ang Textual at Frida 16.5.9 sa lokal na .venv. Opsyon: `sh run-macos.sh --check` (maaaring magbago ng settings), `sh run-macos.sh --list` (alok lamang), `sh run-macos.sh --step 2` (pipili ng Step 2, hindi awtomatikong magbabayad). Ang ePlus-AI-Toolkit.command ay Terminal launcher mula sa Finder, hindi signed/notarized .app. Kailangan ng tahasang kumpirmasyon para sa Steps 2–4. Hindi pa napatunayan ang aktuwal na checkout at activation. [Buong gabay](docs/MACOS-PREVIEW.md).

## Linux — I-install at patakbuhin

Sa Ubuntu x86_64, i-install ang Git, Python 3.10+ na may venv/pip at Android SDK Platform-Tools. Ilagay ang adb sa PATH o itakda ang ADB_PATH. Ikonekta sa USB ang rooted Android phone na may Play Store at Google One. Paganahin ang USB debugging, i-unlock ang phone, tanggapin ang authorization at tiyaking isang device lamang ang may status na device.

```sh
git clone --branch main --single-branch https://github.com/hoangsvit/google-ai.git
cd google-ai
"${ADB_PATH:-adb}" devices
sh run-linux.sh
```

Main ang stable branch. Inihahanda ang Textual at Frida 16.5.9 sa lokal na .venv. Kung hindi ito malikha, i-install ang python3-venv o katumbas para sa iyong Python.

- `sh run-linux.sh --check`: Step 0, maaaring baguhin ang Android, Frida o network.
- `sh run-linux.sh --list`: Step 1, listahan ng alok nang walang checkout; maaaring maghanda ng Android.
- `sh run-linux.sh --step 3` pipili sa Step 3; `sh run-linux.sh --sequence` bubukas ng guided controls mula Step 2. Hindi awtomatikong tumatakbo ang step.

Sa Android 16 pataas, humihinto ang Linux launcher bago device setup dahil mas luma ang Frida 16.5.9. Available pa rin ang Diagnose Android connection. Posibleng maningil ang Steps 2–4; kailangan ng hiwalay na approval, verified Play account at tugmang alok. Suriin ang subscription at renewal bago magpatuloy. Mock tests lamang ang checkout; hindi pa tapos ang real-device validation. [Linux guide](docs/LINUX.md).

## 3. Piliin ang plan — Ultra o Pro

Tatlong tab ang nasa dashboard: **Settings**, **Ultra**, at **Pro**. Sa default, may one-shot bundle scan at bayad na checkout ang **Ultra** gamit ang dropdown (`Ultra 30 TB · g1.ai.pro` o `Ultra 20 TB · g1.20tb.v2`) at **Run this step**, habang ipinapakita ng **Legacy steps  +** ang tatlong-hakbang na Plan A flow ([gabay sa Ultra bundle checkout](docs/ultra-bundle-checkout.md)). Ipinapakita ng **Pro** (Google AI Pro, **Scan and review Pro offers**) ang mga `$0` na Pro trial at controls sa pagpili; humihiling ng Android checkout ang Continue, walang garantiya ng tagumpay.

> [!WARNING]
> May mga ulat sa komunidad na maaaring limitado ang advanced Antigravity models sa 15-buwang Pro trial (`g1.2tb.ai.15months_eft`). Hindi pa kinukumpirma ng Google ang restriction para sa SKU na iyon. Hindi rin garantisado ang Antigravity sa ibang trial; beripikahin ang benepisyo sa opisyal na serbisyo.

Sa **Ultra** (default one-shot flow), piliin ang `Ultra 30 TB · g1.ai.pro` o `Ultra 20 TB · g1.20tb.v2` at pindutin ang **Run this step** para suriin ang aktibong Google Play account at i-query ang 17 Pro trial candidates kasama ang napiling Ultra SKU (hindi kasama ang 15- at 18-buwang trial). Naka-sort mula pinakamaikli ang `$0` first-phase trials at nasa huli ang bayad na buwanang Ultra bago ipakita ang review dialog; matapos ang **Continue**, nagiging **Opening...** ang button habang nagbubukas ng iisang Google Play checkout. Sa Pro, pindutin ang **Run this step** katabi ng **Scan and review Pro offers** para mag-scan. Piliin ang All Offers (default), Exclude 15-Month Offer, o Custom Selection. Binabago ng filter ang pagpipilian para sa review. Offline lamang ang tests ng pagpili, hindi totoong Android checkout. Hindi patunay ng eligibility ang listahan. Continue ang humihiling ng checkout para sa eligible na alok.

Ready → Scanning → Review ang status. Maaaring mabigo ang pagbubukas ng checkout. Failed kung bigo ang scan/checkout; Completed kung matagumpay ang Pro scan ngunit walang alok. Cancel o Esc ay babalik sa Ready nang walang checkout. Disabled ang Continue kung walang napili. Hindi patunay ng activation ang Completed; kung hindi malinaw ang resulta, tingnan ang Google Play bago ulitin.

| | Ultra | Pro |
| --- | --- | --- |
| Tab | **Ultra** — default na one-shot bundle (`30 TB` `g1.ai.pro` o `20 TB` `g1.20tb.v2`), dagdag ang **Legacy steps  +** (CLI/history 2–4) | Pro, isang hakbang, **Run this step** |
| Gawain | Ibinubundol ang `$0` Pro trials + napiling bayad na Ultra sa dulo; sinusuri ng **Legacy steps  +** ang 30 GB + Gmail Add-on, Ultra at 30 GB | Scan ng Pro offer metadata |
| Gastos | Totoong singil; buwanang lokal na presyo ng Ultra ang sinisingil ngayon sa one-shot; US$3.08 ang nakatalang unang Plan A bundle | Google ang nagtatakda ng presyo at card verification |
| Bago ang checkout | Hiwalay na approval dialog (mga item, presyo, babala) bawat checkout | Continue/Cancel; maaaring magsara ang Google One at Google Pay sa Android |
| Kumpirmasyon | Manu-mano sa Google Play | Suriin ang terms; hindi awtomatikong kinukumpirma ng toolkit |
| Account | Binabasa ang aktibong Play account; kailangan ng tugmang naunang purchase para sa Plan A Steps 3–4 | Google ang nagtatakda ng eligibility |
| Renewal/resulta | Suriin sa Google Play | Suriin sa Google One o Google Play |

Walang garantiya ng eligibility, libreng subscription o refund. Hindi pa napatunayan ang one-shot Ultra bundle at Pro flow sa aktuwal na Windows, macOS, Linux device o live Google Play.

## 4. Paggamit ng dashboard (inirerekomenda)

### Simulang suriin ang device at mga alok

1. Sa **Settings**, piliin ang **Check Device & Offers** (Step 1, listahan lamang, hindi checkout).
2. Tingnan ang Live Status para sa step, oras, aktibidad at resulta. Debug ang execution output. Ang warning matapos ang 30 segundo na walang bagong output ay hindi patunay na nag-hang.
3. Suriin sa Android screen ang account at alok; hindi garantiya ng eligibility o subscription ang listahan.
4. Buksan ang **Ultra** (`30 TB` / `20 TB` dropdown o **Legacy steps  +**) o **Pro** (**Scan and review Pro offers**); parehong gumagamit ng **Run this step**.

Isang read-only query ang ginagawa para sa `g1.30gb`, `g1.workspace_addon` at `g1.ai.pro`. Mga single-phase paid monthly plan mula Google Play ang listahan; mag-scroll para suriin. Stop check o Exit ang humihiling ng cancellation. Hindi awtorisasyon sa pagbabayad ang listahan. [SKU inspection](docs/SKU-EXPLORER.md).

Kapag idle, sinusuri ang ADB connection halos kada limang segundo. May popup kung unavailable, at awtomatikong ina-update ang status. Hindi sapat ang reconnection upang ma-unlock ang paid steps. Hihinto ang monitoring habang may step o dialog. Hindi nag-i-install o nagkokonekta sa background, bagama't maaaring simulan ng adb devices ang lokal na ADB server.

Sa Windows, maaaring i-download ng Check Device & Offers ang opisyal na Platform-Tools; tingnan ang Debug kung bigo. Sa Mac, sundin ang hiwalay na install guide. I-install at buksan nang hiwalay ang MuMu, paganahin ang root/ADB debugging at mag-sign in sa Play Store at Google One.

### Patakbuhin o beripikahin ang pagbabago

Sa **Ultra**, piliin ang `Ultra 30 TB · g1.ai.pro` o `Ultra 20 TB · g1.20tb.v2` at **Run this step** para sa one-shot bundle checkout ([gabay sa Ultra bundle](docs/ultra-bundle-checkout.md)). Para sa lumang tatlong-hakbang na Plan A, buksan ang **Legacy steps  +**, kung saan ang Ultra Steps 1–3 ay CLI/history Steps 2–4. Opsyonal ang device/offer check sa Settings. Susuriin ang device at aktibong Play account; **Choose account** para pumili ng account.

- Step 2 — Initial: unang bundle na 30 GB + Gmail Add-on, kung hindi aktibo o pending.
- Step 3 — Add Ultra: kailangan ng tugmang purchase na 30 GB + Gmail Add-on sa napiling account.
- Step 4 — Strip base: kailangan ng tugmang 30 GB + Ultra; maaaring i-schedule ng Google Play ang pag-alis sa renewal.

Maaaring makita ng dashboard ang bundle na binili sa labas ng toolkit sa Google Play records. Suriin ang items, **Due today**, **Upcoming charges** at effective date. Google Play ang nagpapakita ng totoong singil at renewal price.

May hiwalay na approval bawat paid step. Kumpirmahin nang manu-mano sa Google Play, suriin ang subscription, at piliin ang **Check subscription**. Kung pending o huminto ang tool matapos ipadala ang checkout, tingnan ang order bago ulitin. Piliin lamang ang **Verified in Google Play → Next** kapag totoong napatunayan ang pagbabago. [Gabay sa paggamit](docs/USAGE.md) · [Subscriptions](https://play.google.com/store/account/subscriptions) · [Order history](https://support.google.com/googleplay/answer/2850369?hl=en).

Hindi bumibili ang Step 1, ngunit maaaring mag-install/mag-ayos ng ADB/Frida at magbago ng emulator/network ang paghahanda. Ang Step 0 ay setup/diagnostics, hindi garantiya ng kawalan ng lokal na epekto.

Ipinapakita sa Ultra progress row ang kasalukuyang step; Verified pagkatapos mong kumpirmahin sa Play. Ina-update ang device/account cards mula sa obserbasyon at tinatakpan ang account identifiers. Nasa tabi ng pangalan ng toolkit ang naka-install na bersiyon o maikling commit ID. Ihambing ang bersiyon sa [mga release sa GitHub](https://github.com/hoangsvit/google-ai/releases). Nasa itaas din ang lokal na petsa, oras at diperensiya sa UTC. Nasa kaliwa sa ibaba ang **Debug**, **Run** at **Quit**. Nasa kanan ang **Support**, na may dalawang link sa Telegram: **Announcements** para sa mga anunsiyo at **Group Chat** para sa talakayan ng grupo. Sa pagsisimula, inihahambing sa **Settings** ang Git checkout sa branch na `main` sa GitHub at ang release ZIP sa pinakabagong stable na release. Ipinapakita kung may update o kung naghiwalay ang kasaysayan ng mga branch, at hindi binabago ang mga lokal na file. Ipinapakita ng release na may tag ang eksaktong bersiyon nito. Sa `main`, idinaragdag ang commit ID sa nakaraang stable na bersiyon kapag may mas bagong commit. Ginagamit ng iba pang checkout na walang tag ang prefix na `dev-`.

Ipinapakita ng Device card ang Android release, SDK, CPU ABI at ADB transport; i-hover para sa detalye. Choose account ay naglilista ng Android accounts. Piliin ang target profile sa Play Store at Google One bago ulitin; hiwalay ang verification ng aktibong Play account.

Sa Windows, kung ang target MuMu instance lamang ang nakakonekta, Choose account → **Remove account in Android** at kumpirmahin ang Remove account sa Android Settings. Tatanggalin ang account at synced data sa instance, hindi ang Google Play subscriptions. Bumalik at piliin ang **Done managing**, saka Step 1 para sa target account. Sa PowerShell, isara ang dashboard matapos ang kasalukuyang step at gamitin ang serial mula sa adb devices sa `.\run-all.ps1 -ManageAndroidAccounts -Serial <exact-adb-serial>`.

Kasya sa action panel ang controls; pinakabagong aktibidad muna sa Live Status. Debug ay sumusunod sa log. Itinatala ng **Activity history** ang simula, resulta at Verified in Google Play → Next sa `logs/stage-history/`. Nire-restore ang huling history sa startup; bawat account ay may sariling history. **↺** ang markang nasubukan na ang step. Beripikahin pa rin sa Google Play ang pagbabago.

Lumalabas ang connection notice kung unavailable sa startup o nadiskonekta habang idle; pagkatapos isara, lilitaw lamang kapag nagbago ang state. **Retry connection** ay nagpapakita ng **Retrying…** at elapsed seconds. Sa Windows, sinusubukan ang kasalukuyang lokal na emulator connection; ganoon din kung walang online ADB device sa isang step. Got it ang pagsara. Sa read-only checks, minsan lamang ire-restart ang app kung bigo. Kung hindi gumana, buksan ulit ang MuMu, hintaying mag-boot ang Android at ulitin ang Step 1. Sa Windows Steps 1–4, binubuksan muli ang Play Store at Google One bago magbasa o magbago. Ang **Reload** sa **Settings** ay nagre-restart ng idle dashboard gamit ang lokal na code at bagong session.

### Karagdagang opsyon

Run this step ay para lamang sa napiling step. Sa guided mode, **Start sequence** ay magsisimula sa napiling Ultra step. Kailangan ng tahasang approval bawat checkout; matapos maiulat ang pagtatangkang mag-submit, suriin ang totoong subscription at renewal. Hindi kayang tiyakin ng tool ang activation/extension. Verified in Google Play → Next lamang kung verified; hiwalay pa rin ang approval ng kasunod. Hindi awtorisasyon ang failed o hindi tiyak na resulta.

| Step | Layunin | Panganib |
| --- | --- | --- |
| 0 — Environment | Android/ADB/Frida setup at diagnostics | Walang checkout; posibleng lokal na pagbabago |
| 1 — Available offers | Listahan para sa aktibong Play account | Walang checkout; posibleng setup changes |
| 2 — Initial | Paunang bundle | Posibleng totoong singil |
| 3 — Add Ultra | Pagbabago ng bundle | Posibleng totoong singil |
| 4 — Strip base | Pagbabago ng bundle | Posibleng totoong singil |

Kung nasa Google Play na ang kinakailangang bundle, piliin ang tugmang stage. Suriin ang aktuwal na presyo at renewal bago kumpirmahin.

### Controls, Stop at Exit

Habang tumatakbo ang step, naka-lock ang Check Device & Offers, Run, Run mode at Step; available pa rin ang log sa **Debug**. **Stop check** (0–1) ay humihiling ng cancellation sa lokal na process tree; maaaring mabigo kung stuck. Pinapatigil ng **Stop scan** (Ultra at Pro tabs) ang read-only scan process (sa **Ultra**, pinapalitan nito ang **Run this step** o lumalabas sa **Live Status** kapag lumipat ng tab; sa **Pro**, nasa **Live Status**). Kapag na-approve ang review, magiging **Opening...** ang button at hindi na maaaring itigil ang pagbukas ng checkout. Stop after this step (2–4) ay pumipigil sa kasunod na step at hinahayaang matapos ang kasalukuyan. Exit toolkit/Q ay lalabas kung idle, magre-request ng cancellation sa 0–1 o Ultra/Pro scan, maghihintay kapag nagbubukas ng Ultra/Pro checkout, o maghihintay matapos ang paid step (2–4). D para sa Debug, R para sa napiling advanced mode; Next lamang para sa reviewable outcome sa guided sequence. Hindi binabawi ng Stop o pagsara ng terminal ang transaksyon sa Google Play.

## 5. Command-line diagnostics (Windows)

Gamitin ang maintained dashboard para sa subscription changes. Historical compatibility lamang ang lumang CLI at batch scripts; maaaring awtomatikong magsimula ng totoong singil. Hindi ito ang kasalukuyang gabay sa subscription. Alisin ang sensitibong account/purchase data sa logs bago ibahagi.

## Pag-aayos ng problema at resulta

| Problema | Suriin |
| --- | --- |
| Hindi makita ang MuMu/ADB | Hiwalay na install/start, root/ADB, tamang instance at authorization |
| Bigo ang Frida | Debug; compatible dapat ang 16.5.9 sa host/device |
| Walang offer / offer_query_failed | Buksan ang Google One at Play sa target Android, ulitin Step 1 |
| Mali/hindi verified na account | Tingnan ang aktibong Play profile; huwag laktawan ang verification |
| Checkout submitted | Sinubukang isumite; hindi verified ang subscription |
| already_subscribed / ineligible | Huminto, huwag ulitin batay sa hindi verified na extension |
| OR-REH-04 / security | Sundin ang Google security instructions; huwag paulit-ulit |
| Unicode error | I-update ang repo; inaayos ng Windows launcher ang UTF-8 output |

Suriin ang subscription, singil, currency at renewal sa [Google Play Subscriptions](https://play.google.com/store/account/subscriptions). [Detalyadong troubleshooting](docs/DETAILED-GUIDE.md). Magkakaiba ang launchers; pending pa ang tunay na Mac/MuMu at Linux validation. Kung kulang ang Android app, piliin ang **Open Google Play**, i-install/paganahin ang Google One, buksan minsan, ulitin ang Step 1. Paganahin ang Play Store kung disabled; kung wala ito, gumamit ng image na may Play Store.

## Suporta ng komunidad at kaugnay na proyekto

[ePlus Telegram discussion](https://t.me/eplus_news/29) para sa installation at troubleshooting; [GitHub Issues](https://github.com/hoangsvit/google-ai/issues) para sa reproducible bugs. Huwag ibahagi ang password, 2FA codes, purchase/offer tokens, buong logs o card details. Hindi opisyal na Google support ang komunidad.

Opsyonal ang [pag-boost sa @eplus_news](https://t.me/eplus_news?boost) para sa Telegram Premium users. Nakakatulong ito sa community features at hindi nakakaapekto sa access o suporta ng toolkit.

Ang [Muse Invite Hub](https://github.com/ePlus-DEV/muse-invite-hub) ([tingnan/ibahagi ang code](https://muse.eplus.dev/)) ay hiwalay na serbisyo ng ePlus.DEV community. Hindi kapalit ng Google AI subscription ang Muse codes at hindi ginagarantiya ang Google AI access; maaaring mag-iba ang availability at eligibility.

## Istruktura ng repository

| Lokasyon | Gamit |
| --- | --- |
| run-all.ps1 | Windows entrypoint, Textual at CLI |
| run-macos.sh, ePlus-AI-Toolkit.command, macos_runner.py | Mac launcher at shared adapter, walang live checkout validation |
| run-linux.sh | Ubuntu x86_64, rooted USB Android, pending tests |
| tui.py, tui_core.py, ultra0.py, setup_env.py, device_selector.py, query_sku.py | Aktibong Python modules sa root para sa compatibility |
| [tools/windows/](tools/windows/README.md) | Opsyonal na Windows setup |
| [legacy/windows/](legacy/windows/README.md) | Lumang batch shortcuts, may --force at posibleng singil; gamitin ang maintained launcher |
| scripts/, assets/ | Helpers at Android/Frida assets |
| tests/, .github/workflows/, docs/ | Offline tests, CI at documentation |

## Dokumentasyon at pag-aambag

- [Documentation hub](docs/README.md), [structure at maintenance](docs/PROJECT.md), [dashboard/CLI](docs/USAGE.md), [Ultra one-shot bundle](docs/ultra-bundle-checkout.md), [Pro trials](docs/PRO-TRIALS.md), [Linux](docs/LINUX.md), [billing safety](docs/SAFETY.md).
- [Wiki](https://github.com/hoangsvit/google-ai/wiki/Install), [detalyadong setup](docs/DETAILED-GUIDE.md), [historical reference](docs/ORIGINAL-STEPS.md), [tala ng may-akda](docs/AUTHOR-NOTES.md).
- [Disclaimer](DISCLAIMER.md), [seguridad](SECURITY.md), [pag-aambag](CONTRIBUTING.md), [AI agent guidelines](AGENTS.md), [third-party notices](THIRD_PARTY_NOTICES.md).

Sinusuri ng GitHub Actions ang Python, PowerShell, Textual at mocked Frida/Billing nang walang totoong Google Play transaction. Hindi patunay ng hardware compatibility o eligibility ang passing CI.

## Mga pagkilala

Salamat sa orihinal na may-akda, maintainer at lahat ng nag-ambag. Tingnan ang [contributors at credits](CONTRIBUTORS.md). Nananatili ang upstream MIT notice sa [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md); hindi nito awtomatikong nililisensyahan ang hiwalay na mga bagong kontribusyon.
