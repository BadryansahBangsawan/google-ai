# ePlus AI Toolkit — Tiếng Việt

<!-- Source README.md git-blob: 9b187dc0004800a081d742991759567a6a0e8dcf -->

[English](README.md) · **Tiếng Việt** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Bahasa Indonesia](README.id.md) · [Filipino](README.fil.md) · [Русский](README.ru.md)

> **Tài liệu gốc:** [README tiếng Anh](README.md). Nội dung bên dưới được diễn đạt bằng tiếng Việt để dễ theo dõi, đồng thời giữ nguyên các lệnh, điều kiện và lưu ý an toàn. Khi thông tin khác với chương trình thực tế, hãy ưu tiên kiểm tra mã nguồn và tài liệu gốc.

**ePlus AI Toolkit** giúp bạn kiểm tra các ưu đãi Google AI Pro được hiển thị qua Google One và Google Play trên thiết bị Android. Công cụ chạy trên **Windows, macOS và Linux**: Windows sử dụng PowerShell, còn macOS sử dụng Terminal (zsh/bash). Cả giao diện Textual lẫn chế độ dòng lệnh đều dùng chung bộ xử lý Python, ADB và Frida.

![Giao diện ePlus AI Toolkit](images/terminal-ui-overview.png)

*Giao diện mới nhất do CI tạo. [Xem toàn bộ ảnh giao diện](https://github.com/hoangsvit/google-ai/pull/123#issuecomment-7405691121). Tài khoản, ưu đãi và kết quả thanh toán đều là dữ liệu mô phỏng; không phát sinh thanh toán thật.*

> [!CAUTION]
> **Công cụ không chính thức. Có thể phát sinh phí.** Step 2–4 trong giao diện mở màn hình thanh toán để bạn tự xác nhận. CLI Pro cũ ở Step 2–5 có thể tự nhấn **Subscribe** sau các bước kiểm tra. Hãy đối chiếu tài khoản, khoản phải trả hôm nay, giá kỳ sau và ngày gia hạn trên Google Play. Danh sách ưu đãi và thông báo gửi giao dịch chưa xác nhận gói đã kích hoạt.

> [!NOTE]
> **Tổng chi phí ban đầu — có thể chỉ US$3.08 (đã gồm thuế).** Theo người duy trì dự án, toàn bộ quy trình thay đổi gói có thể chỉ tốn **US$3.08** ban đầu nếu các lần thay đổi tiếp theo không phát sinh phí. Gói ban đầu **30 GB + Gmail Professional Add-on** trên chứng từ có giá US$0.89/tháng + US$2.00/tháng, cộng US$0.14 thuế bang và US$0.05 thuế địa phương, tổng cộng **US$3.08/tháng** cho gói ban đầu. Đây là khoản thanh toán đăng ký thực tế, không phải khoản tạm giữ xác minh thẻ hay giá gia hạn Google AI Ultra. Chứng từ chỉ thể hiện gói ban đầu, không xác nhận chi phí hoặc kết quả của các lần thay đổi tiếp theo. Thuế, điều kiện tham gia, phí phát sinh và giá gia hạn có thể khác nhau. Kiểm tra từng màn hình thanh toán Google Play trước khi xác nhận. Không bảo đảm quyền truy cập hoặc hoàn tiền.

## Tuyên bố miễn trừ trách nhiệm

ePlus AI Toolkit là dự án độc lập, **không thuộc và không được Google, Google One, Google Play, NetEase hay MuMuPlayer tài trợ hoặc xác nhận**. Phần mềm được cung cấp theo hiện trạng, không bảo đảm bạn sẽ nhận được ưu đãi, đăng ký thành công hoặc chạy được trên mọi thiết bị. Việc chuẩn bị môi trường có thể thay đổi cấu hình Android, Frida hoặc mạng. Chỉ dùng với tài khoản và thiết bị bạn sở hữu hoặc được phép sử dụng, đồng thời tuân thủ điều khoản liên quan. Đọc thêm [tuyên bố miễn trừ trách nhiệm](DISCLAIMER.md) và [hướng dẫn an toàn](SECURITY.md).

## 1. Chuẩn bị

**Chọn hướng dẫn phù hợp với hệ điều hành đang dùng.** Trên Mac, bạn không cần cài hay chạy PowerShell.

| Thành phần | Windows | macOS | Linux |
| --- | --- | --- | --- |
| Terminal | **PowerShell 5.1 trở lên** | **Terminal** với zsh hoặc bash | **Terminal (sh/bash)**; không cần PowerShell |
| Python | **3.10 trở lên**, dùng lệnh `python` | **3.10 trở lên**, dùng `python3`; công cụ tự tạo môi trường `.venv` | **3.10+** (`python3`), tạo `.venv` |
| Git | Git for Windows | Git từ Xcode Command Line Tools hoặc Homebrew | Git từ trình quản lý gói |
| Android | Thiết bị hoặc máy ảo đã bật root và ADB; hướng dẫn của dự án hỗ trợ **MuMuPlayer cho Windows** | Thiết bị Android có root hoặc máy ảo tương thích; **MuMuPlayer Pro cho Mac** chỉ phù hợp với Apple Silicon, không hỗ trợ Intel Mac | Điện thoại Android đã root qua USB, một kết nối ADB được cấp quyền |
| Ứng dụng Android | Google Play Store và Google One, đã đăng nhập đúng tài khoản | Tương tự trên thiết bị Android bạn sử dụng | Google Play Store và Google One trên điện thoại |
| ADB | Công cụ có thể tìm hoặc tải Android SDK Platform-Tools | Cần cài riêng, chẳng hạn `brew install android-platform-tools`; kiểm tra bằng `adb devices` | Cài Platform-Tools riêng; dùng `PATH` hoặc `ADB_PATH` |
| Frida | **16.5.9**; trình thiết lập Windows có thể chuẩn bị khi cần | **16.5.9** trong `.venv`; vẫn phải kiểm tra khả năng tương thích với Android | **16.5.9**, chặn Android 16+ |
| Lệnh khởi chạy | `.\run-all.ps1` | `sh run-macos.sh` hoặc `ePlus-AI-Toolkit.command` | `sh run-linux.sh` |

Dù dùng Windows hay macOS, bạn vẫn cần một môi trường Android đã thiết lập đúng và có quyền truy cập. Mã nguồn hỗ trợ các bước 0–4 trên macOS, nhưng **chưa xác minh được quy trình thanh toán trên Mac/MuMu thực tế**. Xem hướng dẫn riêng cho [Windows](docs/INSTALLATION.md) và [macOS](docs/MACOS-PREVIEW.md).

### Yêu cầu trên Windows

- Cài Windows, PowerShell **5.1 trở lên** và Python **3.10 trở lên**.
- Tự cài MuMuPlayer, khởi động máy ảo Android và bật root cùng ADB.
- Cài Google Play Store và Google One trong Android, rồi đăng nhập tài khoản cần kiểm tra.
- Chuẩn bị kết nối ADB và Frida **16.5.9** tương thích. Công cụ có thể hỗ trợ tìm và cài các thành phần này, **nhưng không tự cài MuMuPlayer**.

### Bước 1 — Cài MuMuPlayer

Tải MuMuPlayer từ [trang chính thức của NetEase](https://www.mumuplayer.com/download/) và chọn phiên bản Windows. Không nên tải từ các trang chia sẻ không rõ nguồn gốc.

Sau khi cài đặt, hãy bật quyền root và ADB cho máy ảo. Kiểm tra Google Play Store và Google One đã có sẵn, sau đó đăng nhập đúng tài khoản bạn muốn kiểm tra ưu đãi.

Bạn có thể xem thêm [hướng dẫn cài đặt kèm hình ảnh trên GitHub Wiki](https://github.com/hoangsvit/google-ai/wiki/Install).

## 2. Cài và khởi động

**Bước 2 — Tải và chạy công cụ trên Windows.** Mở PowerShell trong thư mục dự định lưu mã nguồn.

Mở PowerShell:

```powershell
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
.\run-all.ps1
```

Nếu bạn đã tải mã nguồn về máy từ trước:

```powershell
git fetch origin
git switch main
git pull --ff-only origin main
.\run-all.ps1
```

Chạy lệnh **không kèm tham số** sẽ mở giao diện **Textual** thay vì tự bắt đầu thanh toán. Khi bắt đầu kiểm tra, chương trình có thể tự chuẩn bị Textual, ADB và Frida. Thường **không cần** chạy `setup_env.py` trước. Bước chuẩn bị có thể thay đổi công cụ, proxy/mạng và cấu hình máy ảo.

Nếu ADB có trong PATH, kiểm tra kết nối:

```powershell
adb devices
```

Thiết bị phải ở trạng thái `device`, không phải `offline` hoặc `unauthorized`. Nếu không tìm thấy ADB, xem [hướng dẫn xử lý lỗi](docs/DETAILED-GUIDE.md).

### Phương án thay thế: sử dụng bản phát hành khi gặp lỗi

Nếu phiên bản mới nhất chạy từ source gặp lỗi, bạn có thể thử **bản phát hành đã công bố** tại [GitHub Releases](https://github.com/hoangsvit/google-ai/releases). Chọn một phiên bản, đọc ghi chú phát hành và tải gói Windows **nếu có file đính kèm**. Nếu chỉ có **Source code (zip)** do GitHub cung cấp, hãy tải ZIP, giải nén, mở PowerShell ngay trong thư mục đã giải nén rồi chạy:

```powershell
.\run-all.ps1
```

**Source code (zip) chỉ là mã nguồn, không phải tệp `.exe` hoặc bộ cài đã dựng sẵn.** Nên giữ bản phát hành trong **thư mục riêng**, không chép đè lên bản source đang dùng. Bản phát hành cũ có thể chưa chứa những bản sửa lỗi mới và vẫn cần Windows, Python, MuMuPlayer, ADB/Frida cùng các lưu ý về thanh toán. Nếu lỗi vẫn xảy ra, xem [hướng dẫn khắc phục](docs/DETAILED-GUIDE.md) hoặc [tạo Issue](https://github.com/hoangsvit/google-ai/issues).

## macOS — Cài đặt và khởi chạy

Trên **macOS**, cài **Git**, **Python 3.10+** và **Android SDK Platform-Tools (ADB)** (Homebrew: `brew install android-platform-tools`). Kết nối thiết bị Android có root và Google Play Store/Google One, hoặc máy ảo Android tương thích. **MuMuPlayer Pro trên Mac hỗ trợ Apple Silicon**; Mac Intel cần thiết bị hoặc máy ảo khác.

Mở **Terminal** và chạy:

```sh
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
adb devices
sh run-macos.sh
```

Lệnh `sh run-macos.sh` mở cùng giao diện Textual với **Steps 0–4**. `--check` kiểm tra môi trường (có thể thay đổi cấu hình), `--list` chỉ liệt kê ưu đãi, và `--step 2` chỉ mở TUI với Step 2 được chọn — **không tự thanh toán**. Các Steps 2–4 có thể phát sinh phí thật và yêu cầu xác nhận riêng. **Chưa kiểm thử giao dịch trên Mac/MuMu thực tế.** Xem [hướng dẫn Mac chi tiết](docs/MACOS-PREVIEW.md).

## Linux — Cài đặt và khởi chạy

Trên Ubuntu x86_64, hãy cài Git, Python 3.10 trở lên kèm `venv` và `pip`, cùng Android SDK Platform-Tools. Thêm `adb` vào `PATH` hoặc đặt `ADB_PATH` trỏ tới tệp thực thi. Kết nối qua USB với điện thoại Android đã root và có Google Play Store, Google One. Bật gỡ lỗi USB, mở khóa điện thoại và chấp nhận yêu cầu cấp quyền. ADB phải hiển thị một thiết bị ở trạng thái `device`.

```sh
git clone --branch main --single-branch https://github.com/hoangsvit/google-ai.git
cd google-ai
"${ADB_PATH:-adb}" devices
sh run-linux.sh
```

**Dùng nhánh `main`:** Sau khi phần Linux được tích hợp, hãy clone trực tiếp `main` theo lệnh trên. Không cần chuyển sang nhánh nghiên cứu hay nhánh PR.

Dùng phiên bản có tệp `run-linux.sh`. Tập lệnh mở giao diện và cài các phiên bản Textual và Frida 16.5.9 đã định sẵn vào `.venv` cục bộ. Nếu Ubuntu không tạo được môi trường, hãy cài `python3-venv` hoặc gói venv dành cho phiên bản Python đang dùng.

- `sh run-linux.sh --check` chạy Bước 0 và có thể thay đổi cài đặt Android, Frida hoặc mạng.
- `sh run-linux.sh --list` chạy Bước 1 để xem ưu đãi mà không yêu cầu thanh toán. Lệnh vẫn có thể thiết lập môi trường Android.
- `sh run-linux.sh --step 3` mở phần nâng cao với Bước 3 đã chọn. `sh run-linux.sh --sequence` mở chế độ hướng dẫn từ Bước 2. Cả hai lệnh chỉ mở giao diện.

**Android 16 trở lên:** Tập lệnh Linux dừng trước khi thiết lập thiết bị vì Frida 16.5.9 chưa hỗ trợ Android 16. Bạn vẫn có thể kiểm tra USB bằng **Diagnose Android connection**.

**Các bước 2–4 có thể phát sinh khoản thanh toán thật trên Google Play.** Mỗi bước cần xác nhận riêng, tài khoản Play đã được xác minh và ưu đãi phù hợp. Trước khi tiếp tục chuỗi, hãy xác minh gói thuê bao và ngày gia hạn trong Google Play. Luồng thanh toán trên Linux được kiểm thử bằng mô phỏng. Kiểm tra trọn quy trình trên thiết bị thật vẫn chưa hoàn tất. [Cài đặt Linux, xử lý lỗi USB và kiểm tra](docs/LINUX.md).

## 3. Sử dụng giao diện

Nhấn **Check Device & Offers** để chạy **Step 1 — Available offers** và kiểm tra ưu đãi mà **không bắt đầu thanh toán**. Bạn có thể theo dõi tiến trình tại **Live Status**, chọn **Debug** để xem thông tin kỹ thuật và kiểm tra đúng tài khoản trong Google Play. Nếu 30 giây không có thông báo mới, công cụ sẽ cảnh báo; điều đó **chưa có nghĩa là chương trình đã bị treo**.

Trong giao diện, **Check Device & Offers** chạy một lượt truy vấn chỉ đọc cho `g1.30gb`, `g1.workspace_addon` và `g1.ai.pro`. Kết quả hiển thị các gói trả phí theo tháng có một kỳ giá do Google Play trả về. Cuộn danh sách để xem chi tiết. Dùng **Stop check** hoặc Exit để yêu cầu dừng. Việc gói xuất hiện trong danh sách không xác nhận tài khoản đủ điều kiện hay cho phép thanh toán. Xem [kiểm tra SKU](docs/SKU-EXPLORER.md).

Step 1 không mua hàng, nhưng quá trình chuẩn bị vẫn có thể tải hoặc sửa ADB/Frida và thay đổi cấu hình máy ảo hoặc mạng. **Step 0 — Environment cũng có thể thay đổi môi trường trên máy**, nên không được xem là thao tác hoàn toàn chỉ đọc. Thông tin thiết bị và tài khoản lấy từ kết quả thực tế và che bớt dữ liệu nhận dạng tài khoản. Những terminal có hỗ trợ liên kết sẽ cho phép mở trang của tác giả gốc và người duy trì.

Khi giao diện đang rảnh, công cụ kiểm tra các kết nối ADB hiện có khoảng 5 giây/lần. Nếu không tìm thấy ADB hoặc thiết bị Android, popup sẽ hướng dẫn cách xử lý. Công cụ tiếp tục kiểm tra và cập nhật trạng thái thiết bị; kết nối lại không tự mở khóa bước thanh toán. Việc theo dõi tạm dừng khi một bước đang chạy hoặc có hộp thoại khác. Công cụ không cài hay tự kết nối thiết bị ở chế độ nền, dù lệnh `adb devices` có thể khởi động máy chủ ADB trên máy tính.

Trên Windows, khi chạy **Check Device & Offers**, công cụ tìm ADB và thử tải Android SDK Platform-Tools chính thức nếu cần. Quá trình tải hoặc cài có thể thất bại; hãy xem **Debug** khi gặp lỗi. Trên macOS, cài Platform-Tools theo hướng dẫn dành cho Mac. Người dùng cần tự cài và mở MuMu, bật root và ADB debugging, rồi đăng nhập Google Play và Google One.

### Chọn gói — Ultra hay Pro

Giao diện có ba tab **Settings**, **Ultra** và **Pro**. Mặc định, **Ultra** dùng luồng gộp một lần (one-shot) qua menu thả xuống (`Ultra 30 TB · g1.ai.pro` hoặc `Ultra 20 TB · g1.20tb.v2`) và nút **Run this step**, còn **Legacy steps  +** mở rộng quy trình 3 bước Plan A có kiểm soát ([hướng dẫn gói gộp Ultra một lần](docs/ultra-bundle-checkout.md)). Tab **Pro** (**Scan and review Pro offers**) quét các ưu đãi dùng thử Pro giá $0 và hiển thị bộ lọc lựa chọn; Continue yêu cầu mở trang thanh toán trên Android, không bảo đảm thành công.

> [!WARNING]
> **Cảnh báo tương thích Antigravity:** Cộng đồng báo cáo trial Pro 15 tháng (`g1.2tb.ai.15months_eft`) có thể bị giới hạn quyền truy cập mô hình nâng cao của Antigravity. Google chưa xác nhận giới hạn riêng cho SKU này. Các trial khác cũng không được bảo đảm tương thích; hãy kiểm tra quyền lợi qua dịch vụ chính thức của Google.

Ở tab **Ultra** (luồng gộp mặc định), chọn `Ultra 30 TB · g1.ai.pro` hoặc `Ultra 20 TB · g1.20tb.v2` rồi nhấn **Run this step** để xác minh tài khoản Google Play đang hoạt động và truy vấn 17 ưu đãi dùng thử Pro cùng SKU Ultra đã chọn (loại bỏ các gói 15 và 18 tháng). Các gói dùng thử có kỳ đầu tiên `$0` được sắp xếp từ ngắn nhất đến dài nhất và đặt gói Ultra trả phí hằng tháng ở cuối, sau đó hiện hộp thoại xem lại trước khi **Continue** mở một phiên thanh toán Google Play (**Opening...**). Trong **Pro**, chọn **Run this step** cạnh **Scan and review Pro offers**, sau đó chọn **All Offers** (mặc định), **Exclude 15-Month Offer** hoặc **Custom Selection**. Bộ lọc thay đổi danh sách xem xét. Hành vi lựa chọn đã được kiểm tra bằng test offline, chưa kiểm thử thanh toán trên Android thực tế. Ưu đãi hiển thị không chứng minh đủ điều kiện. Chọn **Continue** để kiểm tra và đăng ký ưu đãi đủ điều kiện qua Google.

Trạng thái chuyển từ **Ready** sang **Scanning**, rồi **Review**. Continue yêu cầu mở thanh toán trên Android; không bảo đảm mở thành công. Quét hoặc mở thanh toán thất bại hiển thị **Failed**; quét Pro thành công nhưng không có ưu đãi hiển thị **Completed**. Nhấn Cancel hoặc Esc để hủy và trở về **Ready** mà không bắt đầu thanh toán. Continue bị vô hiệu hóa khi không chọn ưu đãi nào. Completed nghĩa là quét Pro thành công nhưng không có ưu đãi hoặc hệ thống báo đã mở trang thanh toán. Cả hai không xác nhận đăng ký đã kích hoạt. Nếu chưa rõ kết quả, hãy kiểm tra Google Play trước khi thử lại.

| | **Ultra** | **Pro** |
|---|---|---|
| Tab trong giao diện | **Ultra** — mặc định gộp một lần (`30 TB` `g1.ai.pro` hoặc `20 TB` `g1.20tb.v2`), kèm **Legacy steps  +** (Step 2–4 trong CLI/lịch sử) | **Pro** — một bước, **Run this step** |
| Chức năng | Luồng gộp đặt các trial Pro `$0` trước + SKU Ultra trả phí đã chọn ở cuối; **Legacy steps  +** bắt đầu từ **30 GB + Gmail Add-on**, đổi Gmail Add-on thành **Ultra**, rồi gỡ **30 GB** | Quét thông tin ưu đãi dùng thử Pro và hiển thị lựa chọn |
| Số tiền cần có | Phí đăng ký thật. Luồng gộp thu toàn bộ giá Ultra hằng tháng ngay hôm nay; gói Plan A ban đầu theo tài liệu là US$3.08, như nêu ở đầu README này | Google quyết định giá và yêu cầu xác minh thẻ; kiểm tra trang thanh toán chính thức |
| Trước khi thanh toán | Hộp thoại duyệt riêng (hiển thị các mục, giá và cảnh báo) cho mỗi lần thanh toán | Hiển thị ưu đãi với Continue và Cancel; Google One và Google Pay trên Android có thể bị đóng |
| Xác nhận cuối | Bạn xác nhận trong Google Play | Continue yêu cầu mở trang thanh toán trên Android; kiểm tra điều khoản thực tế trước khi xác nhận. Công cụ không tự xác nhận đăng ký |
| Tài khoản | Đọc tài khoản Play đang hoạt động; Plan A Step 3–4 cần giao dịch khớp trước đó | Google quyết định điều kiện ưu đãi |
| Gia hạn | Theo Google Play | Kiểm tra điều khoản trên Google One / Google Play |
| Kết quả | Kiểm tra trong Google Play | Kiểm tra trong Google One hoặc mục đăng ký Google Play; không đảm bảo đủ điều kiện |

Không tab nào đảm bảo đủ điều kiện, đăng ký miễn phí hay hoàn tiền. Luồng gộp Ultra một lần và quy trình Pro chưa được kiểm chứng trên thiết bị Windows, macOS, Linux thật hay Google Play thật.

Mở **Settings** để kiểm tra thiết bị và ưu đãi, hoặc **Ultra** / **Pro** để quét và mở thanh toán. Trong **Ultra**, hàng tiến trình **Legacy steps  +** làm nổi bật bước đang chạy và chỉ hiện **Verified** sau khi bạn xác nhận trên Google Play. Ngay sau tên công cụ là phiên bản đang chạy hoặc mã commit rút gọn. Bạn có thể đối chiếu số phiên bản với [các bản phát hành trên GitHub](https://github.com/hoangsvit/google-ai/releases). Đầu màn hình cũng hiển thị ngày, giờ địa phương và độ lệch UTC. Bên trái thanh dưới cùng là **Debug**, **Run** và **Quit**. Mục **Support** ở bên phải có hai liên kết Telegram: **Announcements** để xem thông báo và **Group Chat** để vào nhóm trao đổi. Khi mở công cụ, **Settings** đối chiếu bản clone Git với nhánh `main` trên GitHub và bản ZIP phát hành với bản ổn định mới nhất. Công cụ báo khi có bản cập nhật hoặc lịch sử hai nhánh đã tách, đồng thời giữ nguyên các tệp trên máy. Bản phát hành có tag hiển thị đúng số phiên bản. Với commit trên `main` sau bản phát hành, tiêu đề thêm mã commit sau số phiên bản ổn định gần nhất. Các checkout khác chưa có tag dùng tiền tố `dev-`.

Trên tab **Ultra**, mặc định bạn chọn `Ultra 30 TB · g1.ai.pro` hoặc `Ultra 20 TB · g1.20tb.v2` rồi bấm **Run this step** cho luồng gộp một lần ([hướng dẫn gói gộp Ultra](docs/ultra-bundle-checkout.md)). Nếu cần dùng quy trình 3 bước Plan A cũ, hãy mở **Legacy steps  +** (bước 1–3 tương ứng Step 2–4 trong dòng lệnh và lịch sử). **Check Device & Offers** là tùy chọn. Hộp xác nhận hiển thị hồ sơ Play đang hoạt động. Dùng **Choose account** nếu muốn chọn hồ sơ khác. Công cụ kiểm tra thiết bị, tài khoản Play đang hoạt động và ưu đãi trước khi mở thanh toán.

Chọn riêng Step 2, 3 hoặc 4 theo gói hiện có. Step 3 cần một giao dịch **30 GB + Gmail Add-on** trên đúng tài khoản Play. Step 4 cần **30 GB + Ultra** và có thể gỡ 30 GB vào ngày gia hạn. Toolkit có thể đối chiếu cả gói mua bên ngoài công cụ với bản ghi Google Play của tài khoản đã chọn.

Kiểm tra riêng **Due today**, **Upcoming charges** và ngày hiệu lực. Sau khi tự xác nhận trong Google Play, bấm **Check subscription** để kiểm tra kết quả. Nếu giao dịch đang chờ, hãy xem trạng thái đơn trước khi thử lại.

Mục **Ultra** gồm:

**Run this step** chỉ chạy bước đang chọn. Khi mở dashboard ở chế độ hướng dẫn từ trình khởi chạy, **Start sequence** bắt đầu chuỗi tại bước Ultra đang chọn.

| Bước | Vai trò | Rủi ro |
| --- | --- | --- |
| **0 — Environment** | Kiểm tra/chuẩn bị Android, ADB và Frida | Không checkout, nhưng có thể đổi cấu hình |
| **1 — Available offers** | Truy vấn ưu đãi | Không checkout, nhưng preflight có thể đổi môi trường |
| **2 — Initial** | Đăng ký 30 GB và Gmail Add-on. | **Có thể thanh toán thật** |
| **3 — Add Ultra** | Giữ 30 GB, thay Gmail Add-on bằng Ultra. | **Có thể thanh toán thật** |
| **4 — Strip base** | Gỡ 30 GB và giữ Ultra. | **Có thể thanh toán thật** |

Trước **mỗi bước thanh toán trên giao diện**, bạn phải xác nhận riêng. Nếu công cụ báo đã thử gửi yêu cầu thanh toán, hãy tự kiểm tra gói đang sử dụng, khoản tiền phải trả và ngày gia hạn tại [Google Play Subscriptions](https://play.google.com/store/account/subscriptions). Chỉ chọn **Verified in Google Play → Next** sau khi bạn đã tự xác minh trong Google Play. **Công cụ không thể tự xác nhận giao dịch đã thành công.**

Khi một bước đang chạy, các nút **Check Device & Offers**, **Run** và các tùy chọn chế độ hoặc bước sẽ tạm khóa để tránh chạy nhiều thao tác cùng lúc. Bạn vẫn có thể xem trợ giúp và nhật ký kỹ thuật. Nút **Next** chỉ xuất hiện khi kết quả thanh toán có thể được kiểm tra trước khi tiếp tục; nếu xảy ra lỗi hoặc chưa rõ kết quả, công cụ không cho chuyển sang bước kế tiếp.

**Dừng hoặc thoát:** Với Steps 0–1, dùng **Stop check** để yêu cầu dừng tiến trình trên máy. Với **Stop scan** (trên tab Ultra và Pro), khi đang quét chỉ đọc trước lúc duyệt, nút này sẽ dừng ngay tiến trình quét (trên tab **Ultra**, **Stop scan** thay vào vị trí **Run this step**, hoặc hiện ở **Live Status** nếu bạn chuyển tab; trên tab **Pro**, nút nằm ở **Live Status**). Sau khi đã xác nhận mở thanh toán, nút chuyển thành **Opening...** và không thể hủy giữa chừng. Với Steps 2–4, **Stop after this step** chỉ ngăn chạy tiếp bước sau, **không buộc dừng giao dịch đang xử lý**. Nếu nhấn **Q / Exit** trong lúc đang mở hoặc chờ thanh toán, công cụ sẽ đợi bước hiện tại kết thúc rồi mới thoát. Phím **D** bật/tắt nhật ký kỹ thuật, còn **R** chạy theo chế độ đã chọn.

### Thông tin thiết bị, tài khoản và lịch sử

Ô Device hiển thị phiên bản Android, SDK, ABI và kết nối ADB khi đọc được; rê chuột để xem đầy đủ. **Choose account** nằm cạnh ô Account và liệt kê tài khoản đã đăng nhập trên Android. Chọn đúng hồ sơ trong Play Store và Google One rồi thử lại bước cần chạy. Công cụ dùng email hồ sơ đang hoạt động khi Play Store cung cấp thông tin rõ ràng.

**Live Status** hiển thị trạng thái và thời gian chạy. **Debug** mở nhật ký, còn **Run this step** chạy bước bạn đã chọn.

Trên Windows, chỉ kết nối phiên MuMu cần dùng qua ADB rồi mở **Choose account** rồi bấm **Remove account in Android**. Trong phần cài đặt Android, chọn tài khoản rồi xác nhận **Xóa tài khoản**. Android sẽ gỡ tài khoản và dữ liệu đã đồng bộ khỏi phiên đó. Các gói đăng ký được quản lý riêng trong Google Play. Quay lại giao diện toolkit, bấm **Done managing** rồi chạy Step 1 cho tài khoản bạn muốn dùng. Nếu dùng PowerShell, hãy đợi bước đang chạy kết thúc, đóng giao diện rồi chạy `.\run-all.ps1 -ManageAndroidAccounts -Serial <exact-adb-serial>` với mã thiết bị từ `adb devices`.

**Activity history** lưu các lần bắt đầu, kết quả và thao tác **Verified in Google Play → Next** tại `logs/stage-history/`. Khi mở lại công cụ, lịch sử gần nhất sẽ hiện. Chọn tài khoản để xem lịch sử của tài khoản đó. **↺** đánh dấu bước từng được thử. Hãy xác nhận gói trên Google Play.

Khi mở toolkit mà chưa có thiết bị Android, hoặc khi kết nối bị mất lúc đang chờ, thông báo sẽ tự hiện. Sau khi bạn đóng, thông báo chỉ hiện lại khi trạng thái kết nối thay đổi.

Popup mất kết nối có **Retry connection**, hiển thị **Retrying…** cùng số giây; **Got it** đóng popup. Trên Windows, nút thử nối lại máy ảo cục bộ; khi bắt đầu bước mà ADB chưa có thiết bị, công cụ cũng thử nối lại. Trong lượt tra cứu, nếu ứng dụng chưa khởi động, công cụ thử mở lại một lần. Nếu vẫn lỗi, đóng MuMu, mở lại, đợi Android khởi động xong rồi chạy Step 1. Trên giao diện của Windows, Step 1–4 mở lại cả Google Play Store và Google One trước khi tra cứu ưu đãi hoặc bắt đầu thay đổi gói. Trong **Settings**, **Reload** nạp lại giao diện bằng code cục bộ khi rảnh và tạo phiên mới.

## 4. Dòng lệnh cũ

Sử dụng giao diện hiện tại. Các lệnh CLI cũ có thể tự khởi tạo giao dịch thật; không dùng chúng làm hướng dẫn đăng ký hiện tại.

## 5. Kết quả và xử lý lỗi

- **Không tìm thấy MuMu/ADB:** kiểm tra máy ảo, root, ADB và trạng thái kết nối.
- **Lỗi Frida:** mở log và kiểm tra phiên bản **16.5.9**/khả năng tương thích Android.
- **Không có ưu đãi:** mở Google One/Play Store, rồi chạy lại **Step 1**.
- **Sai tài khoản:** xác nhận đúng hồ sơ Google Play, không bỏ qua xác minh.
- **Checkout đã gửi nhưng chưa xác nhận:** không coi là gia hạn; kiểm tra trực tiếp Google Play trước khi thử lại.
- **`already_subscribed` hoặc `ineligible`:** dừng lại, không thử các bước thanh toán khác khi chưa xác minh.
- **Lỗi hiển thị ký tự trên Windows:** cập nhật mã nguồn mới nhất; trình khởi chạy đã được cấu hình dùng UTF-8 khi chuyển dữ liệu đầu ra.
- **Đã gửi yêu cầu checkout:** đó chỉ là thao tác cố gắng gửi, **không phải xác nhận đã kích hoạt hoặc gia hạn**.
- **Lỗi bảo mật thanh toán (ví dụ OR-REH-04):** dừng các bước thanh toán, kiểm tra thông báo bảo mật chính thức.

Nhật ký chạy được lưu trong `logs/`, còn báo cáo nằm trong `ultra0-report/`. **Không chia sẻ nhật ký hoặc báo cáo khi chưa che email, token và thông tin thanh toán**. CI chỉ thực hiện kiểm thử tĩnh và mô phỏng; không xác minh giao dịch mua hàng thật. **Quy trình thanh toán trên Mac/MuMu thực tế vẫn chưa được kiểm chứng**.

Nếu toolkit báo thiếu ứng dụng Android, bấm **Open Google Play** để mở trang Google One trên thiết bị. Trong CH Play, chọn **Cài đặt** hoặc **Bật**, rồi mở Google One một lần và chạy lại Step 1. Nếu CH Play đang tắt, hãy bật trong Cài đặt Android. Nếu phiên giả lập thiếu CH Play, hãy dùng ảnh Android có sẵn Google Play.

## Hỗ trợ cộng đồng và dự án liên quan

Nếu gặp vấn đề khi cài đặt hoặc sử dụng ePlus AI Toolkit, hãy truy cập [bài đăng hỗ trợ trên Telegram ePlus](https://t.me/eplus_news/29) để liên lạc, trao đổi kinh nghiệm và nhờ cộng đồng hỗ trợ. Với lỗi kỹ thuật có thể tái hiện, bạn cũng có thể [tạo GitHub Issue](https://github.com/hoangsvit/google-ai/issues). **Không chia sẻ mật khẩu, mã OTP/2FA, offer/purchase token, log chưa che thông tin cá nhân hoặc dữ liệu thẻ thanh toán.** Đây là hỗ trợ cộng đồng, không phải kênh hỗ trợ chính thức của Google.

**Ủng hộ dự án bằng Telegram Boost:** Nếu ePlus AI Toolkit hữu ích với bạn và bạn có Telegram Premium, hãy cân nhắc dùng lượt Boost sẵn có để [Boost kênh @eplus_news](https://t.me/eplus_news?boost). Sự ủng hộ của bạn giúp mở khóa thêm tính năng cộng đồng trên kênh Telegram. Việc Boost hoàn toàn tự nguyện, không ảnh hưởng đến quyền sử dụng công cụ, các tính năng hay việc nhận hỗ trợ.

**Không tham gia được chương trình Google AI Pro?** Bạn có thể tham khảo [Muse Invite Hub](https://github.com/ePlus-DEV/muse-invite-hub), một dự án khác của ePlus.DEV để [tìm kiếm hoặc chia sẻ mã mời Muse](https://muse.eplus.dev/). **Muse là dịch vụ riêng**, mã mời Muse **không kích hoạt và không thay thế** quyền đăng ký Google AI Pro. Mã mời có thể hết lượt hoặc bị giới hạn theo khu vực/tài khoản.

## Cấu trúc mã nguồn

Các tệp khởi chạy và mô-đun Python chính vẫn nằm tại thư mục gốc để bảo đảm tương thích với các hướng dẫn hiện có. Trên Windows dùng `run-all.ps1`, còn trên macOS dùng `run-macos.sh`.

| Đường dẫn | Vai trò |
| --- | --- |
| `run-all.ps1` | Khởi chạy giao diện Textual và chế độ CLI trên Windows |
| `run-macos.sh`, `ePlus-AI-Toolkit.command`, `macos_runner.py` | Khởi chạy và điều phối các bước 0–4 trên Mac; chưa xác minh thanh toán trên thiết bị thật |
| `tui.py`, `tui_core.py`, `ultra0.py`, `setup_env.py`, `device_selector.py`, `query_sku.py` | Các mô-đun Python đang được sử dụng |
| [`tools/windows/`](tools/windows/README.md) | Công cụ thiết lập Windows thủ công, chỉ dùng khi cần |
| [`legacy/windows/`](legacy/windows/README.md) | Các tệp .bat cũ; một số sử dụng `--force` để bỏ qua bước đối chiếu tài khoản, có thể **phát sinh phí thật**. Nên dùng launcher được duy trì |
| `scripts/`, `assets/` | Tiện ích hỗ trợ và tài nguyên Android/Frida |
| `tests/`, `.github/workflows/`, `docs/` | Bộ kiểm thử, GitHub Actions và tài liệu |

## Tài liệu và đóng góp

[README tiếng Anh](README.md) · [Wiki Install](https://github.com/hoangsvit/google-ai/wiki/Install) · [Hướng dẫn kỹ thuật](docs/DETAILED-GUIDE.md) · [Các bước gốc](docs/ORIGINAL-STEPS.md) · [Disclaimer](DISCLAIMER.md) · [Bảo mật](SECURITY.md) · [Đóng góp](CONTRIBUTING.md) · [Thông báo bản quyền](THIRD_PARTY_NOTICES.md)

Bạn cũng có thể tham khảo [cấu trúc dự án](docs/PROJECT.md), [cách dùng dashboard và CLI](docs/USAGE.md), [gói gộp Ultra một lần](docs/ultra-bundle-checkout.md), [ưu đãi dùng thử Pro](docs/PRO-TRIALS.md), [an toàn thanh toán](docs/SAFETY.md), [lưu ý tác giả](docs/AUTHOR-NOTES.md) và [hướng dẫn AI agent](AGENTS.md). GitHub Actions kiểm tra Python, PowerShell, Textual và các tình huống mô phỏng Frida/Billing; **không thực hiện giao dịch Google Play thật**. CI thành công không chứng minh thiết bị tương thích hoặc tài khoản đủ điều kiện.

## Ghi công

Xin cảm ơn tác giả gốc, người duy trì và tất cả những người đóng góp. Xem [danh sách ghi công và đóng góp](CONTRIBUTORS.md). Thông báo MIT của tác giả gốc được giữ nguyên trong [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md); thông báo này không mặc nhiên cấp phép cho các đóng góp mới không liên quan.

[Trung tâm tài liệu](docs/README.md) · [Tài liệu tham khảo cũ (tiếng Việt)](docs/i18n/README.vi.md) · [An toàn thanh toán](docs/SAFETY.md)
