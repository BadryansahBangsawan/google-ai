# ePlus AI Toolkit — Bahasa Indonesia

<!-- Source README.md git-blob: 9b187dc0004800a081d742991759567a6a0e8dcf -->

[English](README.md) · [Tiếng Việt](README.vi.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · **Bahasa Indonesia** · [Filipino](README.fil.md) · [Русский](README.ru.md)

Toolkit terminal untuk **Windows, macOS dan Linux** guna memeriksa penawaran Google One serta meninjau perubahan langganan Google AI melalui Android, ADB, Frida dan Google Play. Windows memakai peluncur PowerShell/Python; macOS dan Linux memakai shell asli dengan adaptor Python bersama.

![Dasbor awal ePlus AI Toolkit](images/terminal-ui-overview.png)

*Dasbor terbaru dari CI. [Semua pratinjau terminal](https://github.com/hoangsvit/google-ai/pull/123#issuecomment-7405691121). Semua akun, penawaran dan hasil pembayaran merupakan simulasi; tidak ada pembayaran nyata.*

> [!CAUTION]
> **Proyek tidak resmi; pembayaran nyata mungkin terjadi.** Langkah dasbor **2–4** dapat membuka halaman pembayaran Google Play untuk konfirmasi manual. Skrip CLI lama mungkin memulai pembelian otomatis; gunakan dasbor yang dipelihara. Periksa akun, tagihan hari ini, harga berikutnya dan tanggal perpanjangan di Google Play. Daftar penawaran dan pesan pembayaran saja tidak membuktikan kelayakan atau aktivasi.

> [!NOTE]
> **Biaya awal berpotensi serendah US$3.08 termasuk pajak.** Menurut pengelola, total biaya awal perubahan langganan bisa sebesar itu apabila perubahan berikutnya tidak dikenai biaya tambahan. Langganan awal **30 GB + Gmail Professional Add-on** terdiri dari US$0.89/bulan + US$2.00/bulan, pajak negara bagian US$0.14 dan pajak lokal US$0.05, total US$3.08/bulan untuk paket awal. Ini biaya langganan nyata, bukan penahanan dana verifikasi kartu atau harga berulang Google AI Ultra. Bukti pembayaran awal tidak menetapkan biaya atau keberhasilan perubahan berikutnya. Pajak, kelayakan, biaya tambahan dan harga perpanjangan dapat berbeda. Tinjau setiap pembayaran sebelum mengonfirmasi; akses lanjutan dan pengembalian dana tidak dijamin.

## 1. Penafian

**ePlus AI Toolkit adalah proyek independen dan tidak resmi**, tidak berafiliasi dengan, didukung atau disahkan oleh Google, Google Play, Google One, NetEase maupun MuMuPlayer.

Perangkat lunak diberikan sebagaimana adanya, tanpa jaminan kelayakan, harga, akses berkelanjutan, hasil pembayaran, keamanan akun atau kompatibilitas emulator. Langkah 2–4 dapat menimbulkan tagihan nyata dan persiapan bisa mengubah pengaturan Android, Frida atau jaringan. Gunakan hanya akun dan perangkat yang diizinkan, patuhi hukum dan ketentuan, serta verifikasi pembayaran dan perpanjangan di Google Play. Stop/Exit tidak membatalkan transaksi yang telah dikirim.

Baca [penafian lengkap](DISCLAIMER.md) dan [langkah keamanan](SECURITY.md). Pemberitahuan ini tidak menghapus tanggung jawab yang tidak dapat dikecualikan secara hukum.

## 2. Instalasi dan persiapan

Pilih sistem operasi Anda. Windows menggunakan PowerShell; macOS dan Linux menggunakan Terminal (zsh/bash atau sh), tanpa PowerShell.

| Perangkat lunak / konfigurasi | Windows | macOS | Linux |
| --- | --- | --- | --- |
| Shell | PowerShell 5.1+ | Terminal zsh/bash | Terminal sh/bash |
| Python | 3.10+ (`python`) | 3.10+ (`python3`), `.venv` lokal | 3.10+ (`python3`), `.venv` lokal |
| Git | Git for Windows | Xcode Command Line Tools atau Homebrew | Manajer paket |
| Android | Android dengan root dan ADB; MuMuPlayer Windows | Perangkat/emulator ber-root; MuMuPlayer Pro untuk Apple Silicon, bukan Intel | Ponsel USB ber-root, satu koneksi ADB sah |
| Aplikasi | Google Play Store dan Google One, masuk ke akun tujuan | Sama | Kedua aplikasi di ponsel |
| ADB | Peluncur dapat menemukan/mengunduh ADB | Instal terpisah: `brew install android-platform-tools`; cek `adb devices` | Platform-Tools terpisah; `PATH` atau `ADB_PATH` |
| Frida | 16.5.9, disiapkan jika perlu | 16.5.9 di `.venv`; cek kompatibilitas Android | 16.5.9; Android 16+ diblokir |
| Mulai | `.\run-all.ps1` | `sh run-macos.sh` atau `ePlus-AI-Toolkit.command` | `sh run-linux.sh` |

Ketiga platform membutuhkan Android yang dikonfigurasi dengan benar dan diizinkan. Dasbor menampilkan langkah 0–4. Pembayaran Mac/MuMu dan pengujian Linux pada perangkat root nyata belum diverifikasi. Lihat [Windows](docs/INSTALLATION.md), [macOS](docs/MACOS-PREVIEW.md), [Linux](docs/LINUX.md).

### Persyaratan Windows

- Windows, PowerShell 5.1+ dan Python 3.10+.
- MuMuPlayer dipasang terpisah, dengan instance Android yang mengizinkan root dan ADB.
- Google Play Store serta Google One terpasang dan masuk ke akun yang dimaksud.
- ADB terhubung. Toolkit dapat mencari atau mengunduh Android SDK Platform-Tools, tetapi tidak memasang emulator.
- Lingkungan host/perangkat yang kompatibel dengan Frida 16.5.9; kompatibilitas bergantung pada emulator dan versi Android.

### Langkah 1 — Pasang MuMuPlayer

MuMuPlayer tidak disertakan dan tidak diunduh otomatis. Unduh edisi Windows dari [situs resmi NetEase](https://www.mumuplayer.com/download/), bukan situs cermin pihak ketiga. Jalankan, aktifkan root dan debugging ADB, pastikan Play Store dan Google One tersedia, dan masuk ke akun tujuan. Lihat [panduan instalasi bergambar di Wiki](https://github.com/hoangsvit/google-ai/wiki/Install).

### Langkah 2 — Unduh toolkit

Buka PowerShell di folder instalasi:

```powershell
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
.\run-all.ps1
```

Jika sudah dikloning, perbarui dahulu:

```powershell
git fetch origin
git switch main
git pull --ff-only origin main
.\run-all.ps1
```

Tanpa argumen, perintah membuka dasbor Textual dan memasang dependensi versi tetap saat diperlukan. Pemeriksaan dapat mencari/memasang ADB dan Frida. Umumnya tidak perlu menjalankan `setup_env.py` secara manual. Persiapan bisa memasang alat atau mengubah pengaturan Android/Frida/emulator.

Jika ADB bermasalah, pastikan MuMu aktif dan debugging diizinkan. Bila ADB ada di PATH, jalankan:

```powershell
adb devices
```

Status harus `device`, bukan `offline` atau `unauthorized`. Jika ADB belum di PATH, gunakan bantuan toolkit atau [panduan teknis](docs/DETAILED-GUIDE.md).

### Alternatif rilis terdahulu

Jika versi terbaru bermasalah, buka [GitHub Releases](https://github.com/hoangsvit/google-ai/releases), baca catatan rilis dan unduh paket Windows jika tersedia. Bila hanya tersedia Source code (zip), ekstrak dan jalankan `.\run-all.ps1` dari PowerShell di folder tersebut. ZIP sumber bukan installer atau `.exe` siap pakai. Gunakan folder terpisah untuk membandingkan dan kembali ke versi lama. Rilis lama mungkin belum memuat perbaikan; tetap perlu Windows, Python, MuMuPlayer, ADB/Frida dan tindakan pencegahan pembayaran. [Laporkan masalah](https://github.com/hoangsvit/google-ai/issues) jika berlanjut.

## macOS — Instal dan jalankan

Gunakan Terminal (zsh/bash), bukan PowerShell. Jangan jalankan `.ps1`, `.bat` atau `setup_env.py` khusus Windows. [Peluncur macOS](docs/MACOS-PREVIEW.md) membuka dasbor bersama langkah 0–4. Langkah 2–4 dapat menimbulkan biaya nyata dan masing-masing memerlukan konfirmasi, akun Play yang teridentifikasi, serta penawaran yang cocok. Adaptor menolak `--force`.

Diperlukan Git, Python 3.10+, ADB (misalnya `brew install android-platform-tools`) dan Android ber-root dengan Play Store serta Google One. MuMuPlayer Pro for Mac mendukung Apple Silicon; Intel memerlukan perangkat/emulator lain yang kompatibel.

```sh
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
adb devices
sh run-macos.sh
```

Peluncur memasang Textual dan Frida 16.5.9 di `.venv`. Pilihan: `sh run-macos.sh --check` (dapat mengubah pengaturan), `sh run-macos.sh --list` (daftar penawaran), `sh run-macos.sh --step 2` (memilih langkah, tidak membayar otomatis). `ePlus-AI-Toolkit.command` adalah peluncur Terminal dari Finder, bukan aplikasi .app bertanda tangan/notaris. Konfirmasi tiap langkah 2–4 secara eksplisit. Pembayaran dan aktivasi nyata belum diverifikasi. [Panduan lengkap](docs/MACOS-PREVIEW.md).

## Linux — Instal dan jalankan

Pada Ubuntu x86_64, instal Git, Python 3.10+ dengan venv/pip, serta Android SDK Platform-Tools. Letakkan adb di PATH atau tetapkan ADB_PATH. Hubungkan ponsel Android ber-root melalui USB dengan Play Store dan Google One. Aktifkan debugging USB, buka kunci ponsel, setujui izin; pastikan tepat satu perangkat berstatus device.

```sh
git clone --branch main --single-branch https://github.com/hoangsvit/google-ai.git
cd google-ai
"${ADB_PATH:-adb}" devices
sh run-linux.sh
```

Main adalah cabang stabil. Peluncur memasang Textual dan Frida 16.5.9 di .venv. Jika gagal membuat lingkungan, instal python3-venv atau paket venv yang sesuai.

- `sh run-linux.sh --check`: langkah 0, dapat mengubah pengaturan Android/Frida/jaringan.
- `sh run-linux.sh --list`: langkah 1, daftar penawaran tanpa meminta pembayaran; dapat menyiapkan Android.
- `sh run-linux.sh --step 3` memilih langkah 3; `sh run-linux.sh --sequence` membuka mode terpandu dari langkah 2. Tidak langsung menjalankan langkah.

Android 16 dan lebih baru diblokir sebelum persiapan karena Frida 16.5.9 belum mendukungnya. **Diagnose Android connection** tetap tersedia. Langkah 2–4 bisa menimbulkan biaya nyata; setiap langkah memerlukan persetujuan terpisah, akun Play terverifikasi dan penawaran sesuai. Verifikasi langganan dan tanggal perpanjangan sebelum lanjut. CI memakai simulasi; pengujian perangkat nyata belum selesai. [Panduan Linux](docs/LINUX.md).

## 3. Pilih paket — Ultra atau Pro

Dasbor memiliki tiga tab: **Settings**, **Ultra**, dan **Pro**. Secara bawaan, **Ultra** menyediakan pemindaian dan checkout paket satu kali lewat dropdown (`Ultra 30 TB · g1.ai.pro` atau `Ultra 20 TB · g1.20tb.v2`) dan **Run this step**, sementara **Legacy steps  +** membuka alur tiga langkah Plan A yang terlindungi ([panduan paket Ultra satu kali](docs/ultra-bundle-checkout.md)). **Pro** (Google AI Pro, **Scan and review Pro offers**) memindai penawaran uji coba Pro `$0` dan menampilkan kontrol pilihan; Continue meminta halaman pembayaran Android tanpa menjamin keberhasilan.

> [!WARNING]
> Laporan komunitas mengaitkan penawaran Pro 15 bulan (`g1.2tb.ai.15months_eft`) dengan pembatasan model Antigravity lanjutan. Google belum mengonfirmasi pembatasan per SKU. Penawaran lain pun tidak menjamin Antigravity; verifikasi manfaat melalui layanan resmi.

Di **Ultra** (alur satu kali bawaan), pilih `Ultra 30 TB · g1.ai.pro` atau `Ultra 20 TB · g1.20tb.v2` lalu klik **Run this step** untuk memverifikasi akun Google Play aktif dan menanyakan 17 kandidat uji coba Pro ditambah SKU Ultra terpilih (mengecualikan uji coba 15 dan 18 bulan). Uji coba fase pertama `$0` diurutkan dari durasi terpendek dengan penawaran Ultra bulanan berbayar di akhir sebelum dialog tinjauan; setelah **Continue**, tombol berubah menjadi **Opening...** saat membuka satu checkout Google Play. Pada Pro, pilih **Run this step** di samping **Scan and review Pro offers** untuk memindai. Pilih **All Offers** (bawaan), **Exclude 15-Month Offer**, atau **Custom Selection**. Filter hanya mengubah pilihan untuk ditinjau. Pemilihan diuji secara offline, bukan pembayaran Android nyata. Penawaran yang ditampilkan bukan bukti kelayakan. Continue meminta pembayaran untuk penawaran yang sesuai.

Status Ready → Scanning → Review. Continue meminta pembukaan pembayaran; pembukaan mungkin gagal. Failed berarti pemindaian/pembukaan gagal. Pemindaian Pro sukses tanpa hasil menampilkan Completed. Cancel atau Esc kembali ke Ready tanpa pembayaran. Jika tidak ada baris terpilih, Continue tidak aktif. Completed tidak membuktikan aktivasi; bila hasil tidak diketahui, periksa Google Play sebelum mencoba lagi.

| | Ultra | Pro |
| --- | --- | --- |
| Tab | **Ultra** — paket satu kali bawaan (`30 TB` `g1.ai.pro` atau `20 TB` `g1.20tb.v2`), plus **Legacy steps  +** (CLI/riwayat 2–4) | Pro, satu langkah, **Run this step** |
| Fungsi | Menggabungkan uji coba Pro `$0` + Ultra berbayar terpilih di akhir; **Legacy steps  +** meninjau perubahan 30 GB + Gmail Add-on, Ultra, lalu 30 GB | Memindai metadata penawaran Pro |
| Biaya | Biaya nyata; alur satu kali menagih tarif bulanan lokal Ultra hari ini; paket awal Plan A terdokumentasi US$3.08 | Harga dan verifikasi kartu ditentukan Google |
| Sebelum pembayaran | Dialog persetujuan terpisah (item, harga, peringatan) tiap pembayaran | Continue/Cancel; Google One dan Google Pay dapat tertutup di Android |
| Konfirmasi | Manual di Google Play | Tinjau syarat resmi; toolkit tidak otomatis mengonfirmasi |
| Akun | Membaca akun Play aktif; langkah 3–4 Plan A butuh pembelian sebelumnya yang sesuai | Google menentukan kelayakan |
| Perpanjangan / hasil | Periksa di Google Play | Periksa di Google One atau Google Play |

Kedua tab tidak menjamin kelayakan, langganan gratis atau pengembalian dana. Alur gabungan Ultra satu kali dan Pro belum diuji pada perangkat nyata Windows, macOS atau Linux maupun Google Play langsung.

## 4. Gunakan dasbor (disarankan)

### Pemeriksaan awal

1. Buka **Settings** dan pilih **Check Device & Offers** (langkah 1, daftar penawaran, bukan permintaan pembayaran).
2. Pantau **Live Status** untuk langkah, waktu berlalu, aktivitas dan hasil. **Debug** menampilkan keluaran. Peringatan setelah 30 detik tanpa keluaran baru bukan bukti macet.
3. Periksa akun dan informasi penawaran pada layar Android; daftar tidak menjamin kelayakan atau keberhasilan.
4. Buka **Ultra** (dropdown `30 TB` / `20 TB` satu kali atau **Legacy steps  +**) atau **Pro** (**Scan and review Pro offers**); keduanya menggunakan **Run this step**.

Pemeriksaan menjalankan satu kueri hanya-baca untuk `g1.30gb`, `g1.workspace_addon` dan `g1.ai.pro`; daftar berisi paket bulanan berbayar fase tunggal yang dikembalikan Google Play. Gulir untuk melihat. Stop check atau Exit meminta pembatalan; daftar tidak mengizinkan pembayaran. [Pemeriksaan SKU](docs/SKU-EXPLORER.md).

Saat dasbor menganggur, koneksi ADB diperiksa sekitar lima detik sekali. Jika ADB/Android tidak tersedia, muncul pemberitahuan; status diperbarui otomatis. Menghubungkan kembali tidak membuka langkah berbayar. Pemantauan berhenti selama langkah/dialog aktif. Dasbor tidak memasang atau menghubungkan perangkat di latar belakang, walaupun adb devices dapat memulai server lokal.

Di Windows, pemeriksaan dapat mengunduh Platform-Tools resmi; lihat Debug bila gagal. Di Mac, pasang sesuai panduan. Pasang dan jalankan MuMu terpisah, aktifkan root dan debugging, masuk ke Play Store dan Google One.

### Menjalankan atau memverifikasi perubahan

Di **Ultra**, pilih `Ultra 30 TB · g1.ai.pro` atau `Ultra 20 TB · g1.20tb.v2` lalu **Run this step** untuk menyiapkan paket satu kali ([panduan paket Ultra](docs/ultra-bundle-checkout.md)). Untuk alur tiga langkah Plan A, buka **Legacy steps  +**, tempat langkah Ultra 1–3 sesuai CLI/riwayat 2–4. Pemeriksaan Settings bersifat opsional; perangkat serta akun Play aktif diperiksa. **Choose account** untuk memilih akun.

- Step 2 — Initial: paket awal 30 GB + Gmail Add-on, hanya jika belum aktif atau tertunda.
- Step 3 — Add Ultra: perubahan paket membutuhkan pembelian 30 GB + Gmail Add-on yang sesuai pada akun terpilih.
- Step 4 — Strip base: perubahan berikutnya membutuhkan pembelian 30 GB + Ultra yang sesuai; Google Play dapat menjadwalkan penghapusan pada perpanjangan.

Dasbor bisa mengenali pembelian di luar toolkit melalui catatan Google Play akun tersebut. Periksa item, **Due today**, **Upcoming charges** dan tanggal efektif; Google Play menunjukkan biaya dan harga perpanjangan nyata.

Setiap langkah berbayar memiliki persetujuan terpisah. Konfirmasi manual di Google Play, periksa langganan, lalu pilih **Check subscription**. Jika transaksi tertunda atau toolkit berhenti setelah pengiriman, periksa pesanan sebelum mencoba kembali. Pilih **Verified in Google Play → Next** hanya setelah verifikasi nyata. [Penggunaan](docs/USAGE.md) · [Langganan](https://play.google.com/store/account/subscriptions) · [Riwayat pesanan](https://support.google.com/googleplay/answer/2850369?hl=en).

Langkah 1 tidak memulai pembelian, tetapi persiapan dapat memasang/memperbaiki ADB/Frida dan mengubah emulator/jaringan. Langkah 0 adalah diagnostik/persiapan, bukan jaminan tanpa efek lokal.

Baris Ultra menyoroti langkah berjalan; Verified muncul setelah konfirmasi. Kartu perangkat/akun diperbarui dari keluaran dan menyamarkan identitas akun. Di sebelah nama alat tertera versi rilis yang terpasang atau ID komit singkat. Bandingkan versi rilis dengan daftar [rilis di GitHub](https://github.com/hoangsvit/google-ai/releases). Bagian atas juga menampilkan tanggal dan waktu setempat beserta selisihnya dari UTC. Di kiri bawah terdapat **Debug**, **Run**, dan **Quit**. Di kanan bawah, **Support** menyediakan dua tautan Telegram: **Announcements** untuk pengumuman dan **Group Chat** untuk grup obrolan. Saat dimulai, **Settings** memeriksa salinan Git terhadap cabang `main` di GitHub dan ZIP rilis terhadap rilis stabil terbaru. Pemeriksaan menampilkan pembaruan yang tersedia atau riwayat yang bercabang tanpa mengubah berkas lokal. Rilis bertag menampilkan nomor versinya. Komit di `main` setelah rilis menampilkan versi stabil sebelumnya diikuti ID komit. Salinan lain yang tidak bertag memakai awalan `dev-`.

Kartu Device menunjukkan versi Android, SDK, ABI CPU dan transport ADB; arahkan penunjuk untuk detail. Choose account menampilkan akun Android. Pilih profil yang dimaksud di Play Store dan Google One sebelum mencoba ulang; akun Play aktif diverifikasi terpisah.

Di Windows, dengan hanya instance MuMu tujuan terhubung, pilih Choose account → **Remove account in Android**, lalu konfirmasi Remove account pada pengaturan Android. Ini menghapus akun dan data sinkronisasi dari instance, bukan langganan Google Play. Kembali, pilih **Done managing**, dan jalankan langkah 1 untuk akun tujuan. Untuk PowerShell, tutup dasbor setelah langkah selesai; gunakan serial dari adb devices pada `.\run-all.ps1 -ManageAndroidAccounts -Serial <exact-adb-serial>`.

Panel tindakan memuat kontrol; Live Status menampilkan aktivitas terbaru, langkah dan waktu. Debug mengikuti log baru. **Activity history** mencatat awal, hasil, dan Verified in Google Play → Next di `logs/stage-history/`; riwayat terbaru dipulihkan saat mulai dan riwayat per akun dimuat saat dipilih. **↺** menandai langkah yang pernah dicoba. Verifikasi setiap perubahan di Google Play.

Pemberitahuan koneksi muncul jika Android tidak tersedia saat mulai atau terputus saat menganggur; setelah ditutup, muncul lagi hanya bila status berubah. **Retry connection** menampilkan **Retrying…** serta detik berlalu. Windows mencoba koneksi emulator lokal yang ada, termasuk saat langkah tidak menemukan perangkat ADB online. Got it menutup popup. Pemeriksaan hanya-baca mencoba satu kali memulai ulang aplikasi bila gagal. Jika tetap gagal, buka ulang MuMu, tunggu Android siap, ulangi langkah 1. Windows langkah 1–4 membuka ulang Play Store dan Google One sebelum membaca penawaran atau perubahan. **Reload** di **Settings** memulai ulang dasbor yang menganggur dengan kode lokal dan sesi baru.

### Opsi tambahan

Run this step hanya menjalankan langkah terpilih; **Start sequence** memulai mode terpandu dari langkah Ultra terpilih. Persetujuan eksplisit per langkah tetap wajib. Setelah laporan percobaan pembayaran, periksa langganan dan perpanjangan nyata. Toolkit tidak dapat memastikan aktivasi/perpanjangan secara independen. Verified in Google Play → Next hanya jika terverifikasi, dan langkah berikut tetap memerlukan persetujuan. Hasil gagal atau ambigu tidak mengizinkan lanjut.

| Langkah | Tujuan | Risiko |
| --- | --- | --- |
| 0 — Environment | Persiapan/diagnostik Android, ADB, Frida | Tidak meminta pembayaran, perubahan lokal mungkin |
| 1 — Available offers | Daftar akun Play aktif | Tidak meminta pembayaran, persiapan mungkin mengubah konfigurasi |
| 2 — Initial | Paket awal | Biaya nyata mungkin |
| 3 — Add Ultra | Perubahan paket | Biaya nyata mungkin |
| 4 — Strip base | Perubahan paket | Biaya nyata mungkin |

Jika paket yang diperlukan telah ada di Google Play, pilih tahap perubahan yang cocok; periksa harga dan perpanjangan sebelum konfirmasi.

### Kontrol, Stop dan Exit

Saat langkah berjalan, Check Device & Offers, Run, Run mode dan Step terkunci; log **Debug** tetap dapat dibuka. **Stop check** (0–1) meminta pembatalan proses lokal; bisa gagal jika proses macet. **Stop scan** (tab Ultra dan Pro) menghentikan proses pemindaian hanya-baca (di **Ultra**, menggantikan **Run this step** atau muncul di **Live Status** saat pindah tab; di **Pro**, muncul di **Live Status**). Setelah tinjauan disetujui, tombol menampilkan **Opening...** dan pembukaan pembayaran tidak dapat dihentikan. Stop after this step (2–4) mencegah langkah berikut dan membiarkan transaksi saat ini selesai. Exit toolkit/Q keluar saat menganggur, meminta pembatalan 0–1 atau pemindaian Ultra/Pro, menunggu saat checkout Ultra/Pro sedang dibuka, atau antre keluar setelah langkah berbayar 2–4. D membuka detail teknis, R memakai mode terpilih; Next hanya tersedia untuk hasil yang dapat ditinjau dalam urutan terpandu. Stop atau penutupan terminal tidak membatalkan transaksi Google Play yang sudah terjadi.

## 5. Diagnostik baris perintah (Windows)

Gunakan dasbor yang dipelihara untuk perubahan langganan. CLI dan batch lama hanya untuk kompatibilitas historis dan mungkin memulai tagihan nyata otomatis. Jangan gunakan sebagai panduan langganan saat ini. Samarkan data akun dan pembelian dari log sebelum berbagi.

## Pemecahan masalah dan hasil

| Masalah | Pemeriksaan |
| --- | --- |
| MuMu/ADB tidak terdeteksi | Instal/jalankan MuMu, aktifkan root/ADB, periksa instance dan otorisasi |
| Frida gagal | Lihat detail teknis; versi 16.5.9 harus cocok dengan host dan perangkat |
| Tidak ada penawaran / offer_query_failed | Buka Google One dan Play pada Android tujuan, ulangi langkah 1 |
| Akun tidak terverifikasi/salah | Periksa profil Play aktif; jangan lewati verifikasi |
| Checkout submitted | Toolkit mencoba mengirim pembayaran, belum memverifikasi langganan |
| already_subscribed / ineligible | Hentikan; jangan ulangi berdasarkan klaim perpanjangan yang belum diverifikasi |
| OR-REH-04 / keamanan | Ikuti petunjuk keamanan Google, jangan berulang kali mencoba |
| Unicode | Perbarui repo; peluncur Windows mengatur UTF-8 untuk keluaran Python |

Periksa biaya, mata uang, langganan dan perpanjangan di [Google Play Subscriptions](https://play.google.com/store/account/subscriptions). [Diagnostik teknis](docs/DETAILED-GUIDE.md). Windows, macOS dan Linux punya peluncur terpisah; pengujian nyata Mac/MuMu dan Linux masih tertunda. Bila aplikasi Android tidak ada, pilih **Open Google Play**, instal/aktifkan Google One, buka sekali, ulangi langkah 1. Aktifkan Play Store jika dinonaktifkan; jika tidak ada, gunakan Android dengan Play Store.

## Dukungan komunitas dan proyek terkait

[Diskusi Telegram ePlus](https://t.me/eplus_news/29) untuk bantuan instalasi dan pemecahan masalah; [GitHub Issues](https://github.com/hoangsvit/google-ai/issues) untuk bug yang bisa direproduksi. Jangan pernah membagikan kata sandi, kode 2FA, token pembelian/penawaran, log tanpa penyamaran atau detail kartu. Komunitas bukan dukungan resmi Google.

Pengguna Telegram Premium dapat secara opsional [boost @eplus_news](https://t.me/eplus_news?boost) untuk membantu fitur komunitas; tidak memengaruhi akses atau dukungan toolkit.

[Muse Invite Hub](https://github.com/ePlus-DEV/muse-invite-hub) ([lihat/bagikan kode](https://muse.eplus.dev/)) adalah proyek ePlus.DEV untuk layanan terpisah; kode Muse tidak menggantikan atau menjamin akses Google AI. Ketersediaan/kelayakan berbeda.

## Struktur repositori

| Lokasi | Fungsi |
| --- | --- |
| run-all.ps1 | Peluncur Windows, Textual dan CLI |
| run-macos.sh, ePlus-AI-Toolkit.command, macos_runner.py | Peluncur Mac dan adaptor bersama; pembayaran belum diuji nyata |
| run-linux.sh | Ubuntu x86_64, Android USB ber-root, uji nyata tertunda |
| tui.py, tui_core.py, ultra0.py, setup_env.py, device_selector.py, query_sku.py | Modul Python aktif, tetap di root demi kompatibilitas |
| [tools/windows/](tools/windows/README.md) | Pintasan persiapan Windows opsional |
| [legacy/windows/](legacy/windows/README.md) | Batch historis, beberapa memakai --force dan bisa menagih; gunakan peluncur aktif |
| scripts/, assets/ | Alat bantu dan aset Android/Frida |
| tests/, .github/workflows/, docs/ | Pengujian offline, CI, referensi |

## Dokumentasi dan kontribusi

- [Pusat dokumentasi](docs/README.md), [struktur dan pemeliharaan](docs/PROJECT.md), [penggunaan](docs/USAGE.md), [paket Ultra satu kali](docs/ultra-bundle-checkout.md), [uji coba Pro](docs/PRO-TRIALS.md), [Linux](docs/LINUX.md), [keamanan pembayaran](docs/SAFETY.md).
- [Wiki](https://github.com/hoangsvit/google-ai/wiki/Install), [panduan teknis](docs/DETAILED-GUIDE.md), [referensi historis](docs/ORIGINAL-STEPS.md), [catatan penulis](docs/AUTHOR-NOTES.md).
- [Penafian](DISCLAIMER.md), [keamanan](SECURITY.md), [kontribusi](CONTRIBUTING.md), [pedoman agen](AGENTS.md), [pemberitahuan pihak ketiga](THIRD_PARTY_NOTICES.md).

CI memeriksa Python, PowerShell, Textual dan simulasi Frida/Billing tanpa transaksi Google Play nyata. CI lulus bukan bukti kompatibilitas perangkat atau kelayakan.

## Kredit

Terima kasih kepada penulis asli, pengelola dan kontributor. Lihat [kontributor](CONTRIBUTORS.md). Pemberitahuan MIT upstream dipertahankan dalam [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md); tidak otomatis melisensikan kontribusi baru yang tidak terkait.
