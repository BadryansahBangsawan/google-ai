# ePlus AI Toolkit — 简体中文

<!-- Source README.md git-blob: 9b187dc0004800a081d742991759567a6a0e8dcf -->

[English](README.md) · [Tiếng Việt](README.vi.md) · **简体中文** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Bahasa Indonesia](README.id.md) · [Filipino](README.fil.md) · [Русский](README.ru.md)

> **原始文档：**[英文 README](README.md)。中文版采用更易理解的表述，同时保留原文中的命令、技术要求和安全警告。如文档与实际运行情况不一致，请以源代码及英文原文为准。

**ePlus AI Toolkit** 用于查看 Android 设备上的 Google One 和 Google Play 提供的 Google AI Pro 优惠。它支持 **Windows、macOS 和 Linux**：Windows 用户通过 PowerShell 启动，Mac 用户则使用 Terminal（zsh/bash）。Textual 图形化终端界面与命令行模式共用 Python、ADB 和 Frida 执行引擎。

![ePlus AI Toolkit 界面](images/terminal-ui-overview.png)

*由 CI 生成的最新界面。[查看全部终端截图](https://github.com/hoangsvit/google-ai/pull/123#issuecomment-7405691121)。账户、优惠和结账结果均为模拟数据，未进行真实支付。*

> [!CAUTION]
> **非官方工具，可能产生实际费用。** 界面的 Step 2–4 会打开 Google Play 结账页面，由用户手动确认。旧版 Pro CLI 的 Step 2–5 在完成收银台校验后可能自动点击 **Subscribe**。请在 Google Play 核对账号、今日应付金额、续费价格和日期。优惠列表或结账消息本身无法确认订阅已生效。

> [!NOTE]
> **初始总费用——含税可能低至 US$3.08。** 据项目维护者报告，如果后续订阅变更不产生额外费用，整个流程的初始支出可能仅为 **US$3.08**。初始 **30 GB + Gmail Professional Add-on** 订阅凭证显示：每月 US$0.89 + US$2.00，另加 US$0.14 州销售税和 US$0.05 地方销售税，初始套餐合计 **US$3.08/月**。这是真实订阅费用，而非银行卡验证预授权或 Google AI Ultra 的续费价格。凭证仅记录初始套餐，不能证明后续变更的费用或结果。税费、资格、额外收费及续费价格可能不同。确认前请核对每次 Google Play 结账页面。不保证持续访问或退款。

## 免责声明

本项目与 **Google、Google One、Google Play、NetEase、MuMuPlayer 没有从属或官方合作关系**。软件按**现状**提供，不保证优惠可用、订阅结果或设备兼容性。仅在您拥有或获授权使用的设备、账户上运行，并遵守法律及平台条款。详情参见[完整免责声明（英文）](DISCLAIMER.md)和[安全说明](SECURITY.md)。

## 1. 使用前的准备工作

**请按照自己的操作系统进行设置。** Mac 用户无需安装 PowerShell。

| 项目 | Windows | macOS | Linux |
| --- | --- | --- | --- |
| 终端 | **PowerShell 5.1 或更高版本** | 系统自带的 **Terminal**（zsh/bash） | **Terminal (sh/bash)**，无需 PowerShell |
| Python | **3.10 或更高版本**，使用 `python` 命令 | **3.10 或更高版本**，使用 `python3`；启动时创建本地 `.venv` 环境 | **3.10+**（`python3`），创建 `.venv` |
| Git | Git for Windows | 通过 Xcode Command Line Tools 或 Homebrew 安装 | 通过包管理器安装 Git |
| Android 环境 | 已开启 root 和 ADB 的设备或模拟器；项目提供 **Windows 版 MuMuPlayer** 的操作流程 | 已 root 的 Android 设备或兼容模拟器；**Mac 版 MuMuPlayer Pro** 适用于 Apple Silicon，不支持 Intel Mac | USB 连接已 root 的 Android 手机，仅允许一台 ADB 设备 |
| Android 应用 | Google Play Store 和 Google One，并登录要检查的账户 | 所选 Android 设备上同样需要安装这两个应用 | 手机须安装 Google Play Store 与 Google One |
| ADB | 工具可按需查找或下载 Android SDK Platform-Tools | 需单独安装，例如 `brew install android-platform-tools`；使用 `adb devices` 检查连接 | 单独安装 Platform-Tools，配置 `PATH` 或 `ADB_PATH` |
| Frida | **16.5.9**，可由 Windows 配置程序准备 | 在 `.venv` 中安装 **16.5.9**，仍需核实与 Android 的兼容性 | **16.5.9**，不支持 Android 16+ |
| 启动命令 | `.\run-all.ps1` | `sh run-macos.sh` 或 `ePlus-AI-Toolkit.command` | `sh run-linux.sh` |

无论使用哪种系统，都需要一个已经正确配置、且你有权访问的 Android 环境。虽然 macOS 版本已实现 Steps 0–4，**但尚未在真实 Mac/MuMu 环境中验证支付流程**。另请参考 [Windows 指南](docs/INSTALLATION.md)和 [macOS 指南](docs/MACOS-PREVIEW.md)。

### Windows 环境要求

- Windows，已安装 **PowerShell 5.1 或更高版本**及 **Python 3.10 或更高版本**。
- 自行安装 MuMuPlayer，并为 Android 实例启用 root 和 ADB 调试。
- 在 Android 中安装 Google Play Store 和 Google One，使用要检查优惠的 Google 账户登录。
- 准备可连接的 ADB 和兼容的 **Frida 16.5.9**。本工具可协助配置，但**不会代为安装 MuMuPlayer**。

### 第一步 — 安装 MuMuPlayer

从 [MuMuPlayer 官方网站（NetEase）](https://www.mumuplayer.com/download/)下载 Windows 版本。请勿使用来源不明的下载站点。

启动模拟器后，启用 root 权限和 ADB 调试。确保 Google Play Store 和 Google One 可用，并登录正确的 Google 账户。

需要图文步骤时，可参阅 [GitHub Wiki 安装指南](https://github.com/hoangsvit/google-ai/wiki/Install)。

## 2. 获取并启动

在 PowerShell 中运行：

```powershell
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
.\run-all.ps1
```

已克隆仓库时：

```powershell
git fetch origin
git switch main
git pull --ff-only origin main
.\run-all.ps1
```

**不带参数**会打开 Textual 交互界面，而非立即执行结账。首次启动或检查时可能自动配置 Textual、ADB、Frida；通常不需要预先执行 `setup_env.py`。环境准备可能修改模拟器、代理或网络配置。

如 ADB 已在 PATH 中，检查设备：

```powershell
adb devices
```

设备应显示为 `device`，不能是 `offline` 或 `unauthorized`。有问题请参考[详细故障排查](docs/DETAILED-GUIDE.md)。

### 最新版本无法使用时，尝试已发布版本

如果运行仓库最新代码遇到错误，可以尝试 [GitHub Releases](https://github.com/hoangsvit/google-ai/releases) 中**已发布的版本**。先阅读版本说明；若附带 Windows 安装包，可下载相应文件。若页面只有 GitHub 自动提供的 **Source code (zip)**，请下载 ZIP 并解压，在解压后的文件夹打开 PowerShell，然后运行：

```powershell
.\run-all.ps1
```

**Source code (zip) 不是预编译的 `.exe` 或安装程序。** 建议将发布版本放在**独立文件夹**，不要覆盖当前仓库。旧版本可能缺少最新修复；仍需 Windows、Python、MuMuPlayer、ADB/Frida，并遵守相同的支付安全注意事项。如果问题仍在，请参考[故障排查](docs/DETAILED-GUIDE.md)或[提交 Issue](https://github.com/hoangsvit/google-ai/issues)。

## macOS — 安装和启动

macOS 需安装 **Git**、**Python 3.10+** 与 **Android SDK Platform-Tools (ADB)**（Homebrew：`brew install android-platform-tools`）。连接已 root、具有 Google Play Store 和 Google One 的 Android 设备或兼容模拟器。Mac 版 **MuMuPlayer Pro 支持 Apple Silicon**，Intel Mac 需要其他兼容 Android 环境。

在 **Terminal** 中执行：

```sh
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
adb devices
sh run-macos.sh
```

`sh run-macos.sh` 打开包含 **步骤 0–4** 的 Textual 界面。`--check` 检查环境（可能改变配置）；`--list` 仅查询优惠；`--step 2` 只预选该步骤，**不会自动付款**。步骤 2–4 可能产生真实费用，必须逐步确认。**真实 Mac/MuMu 上的支付尚未验证。** 参阅 [Mac 详细指南](docs/MACOS-PREVIEW.md)。

## Linux — 安装和启动

在 Ubuntu x86_64 上安装 Git、带有 `venv` 和 `pip` 的 Python 3.10 或更高版本，以及 Android SDK Platform-Tools。将 `adb` 加入 `PATH`，或用 `ADB_PATH` 指定可执行文件。用 USB 连接已取得 root 权限且装有 Google Play 商店和 Google One 的 Android 手机。打开 USB 调试，解锁手机并确认授权。ADB 应只显示一台状态为 `device` 的设备。

```sh
git clone --branch main --single-branch https://github.com/hoangsvit/google-ai.git
cd google-ai
"${ADB_PATH:-adb}" devices
sh run-linux.sh
```

**使用 `main` 分支：** Linux 功能合并后，请按上述命令直接克隆 `main`，无需切换到实验分支或 PR 分支。

请选择包含 `run-linux.sh` 的版本。启动脚本会打开界面，并在本地 `.venv` 中安装固定版本的 Textual 和 Frida 16.5.9。如果 Ubuntu 无法创建虚拟环境，请安装 `python3-venv` 或与当前 Python 版本对应的 venv 软件包。

- `sh run-linux.sh --check` 运行第 0 步，可能更改 Android、Frida 或网络设置。
- `sh run-linux.sh --list` 运行第 1 步以查看优惠，不会发起结账，但仍可能配置 Android 环境。
- `sh run-linux.sh --step 3` 打开高级设置并预选第 3 步。 `sh run-linux.sh --sequence` 打开从第 2 步开始的引导设置。两个命令都只打开界面，不会执行步骤。

**Android 16 及更高版本：** 固定使用的 Frida 16.5.9 尚不支持 Android 16，因此 Linux 启动脚本会在配置设备前停止。仍可通过 **Diagnose Android connection** 检查 USB 连接。

**第 2–4 步可能产生真实的 Google Play 费用。** 每一步都须单独确认、核实当前 Play 账号，并找到匹配的优惠。继续引导流程前，请在 Google Play 中核实订阅和续订日期。Linux 结账仅通过模拟测试，真机端到端验证尚未完成。 [Linux 安装、USB 故障排查和验证](docs/LINUX.md).

## 3. Textual 界面

在某个步骤运行期间，**Check Device & Offers**、**Run** 以及模式和步骤选择功能会暂时锁定，避免重复执行。Step 0 可能修改电脑上的设置；Step 1 虽不会主动付款，但在准备过程中可能调整 ADB/Frida。请先到 Google Play 核实结果，再进入下一步。**点击 Stop 或 Exit 并不能撤销已提交的交易。**

点击 **Check Device & Offers** 执行 **Step 1 — Available offers**：查询优惠，**不会发起订阅结账**。可通过 **Live Status** 和 **Debug** 查看进度。如果 30 秒内没有新日志，程序会给出提醒，但这**不一定表示程序卡住了**。

在 控制台中，**Check Device & Offers** 只读查询一次 `g1.30gb`、`g1.workspace_addon` 和 `g1.ai.pro`。结果显示 Google Play 返回的单一计费阶段付费月订阅，可滚动列表查看。使用 **Stop check** 或 Exit 可请求取消。列出订阅方案并不代表已验证资格或已授权付款。参阅 [SKU 查询](docs/SKU-EXPLORER.md)。

界面空闲时，工具约每 5 秒检查一次现有 ADB 连接。找不到 ADB 或 Android 设备时，会弹窗说明处理方法；工具会继续检查并更新设备状态。重新连接本身不会解锁付款步骤。执行步骤或显示其他对话框时，监测会暂停。工具不会在后台安装或连接设备，但 `adb devices` 可能启动电脑上的本地 ADB 服务。

在 Windows 上，运行 **Check Device & Offers** 时，工具会查找 ADB，必要时尝试下载官方 Android SDK Platform-Tools。下载或安装可能失败，请通过 **Debug** 查看详情。macOS 请按 Mac 指南安装 Platform-Tools。MuMu 需要自行安装和启动，并启用 root、ADB 调试，登录 Google Play 与 Google One。

### 选择方案：Ultra 还是 Pro

界面包含 **Settings**、**Ultra** 和 **Pro** 三个标签页。默认情况下，**Ultra** 使用下拉框（`Ultra 30 TB · g1.ai.pro` 或 `Ultra 20 TB · g1.20tb.v2`）与 **Run this step** 执行一次性组合扫描和付费结账，而点击 **Legacy steps  +** 可展开原有的三步 Plan A 受控流程（参阅 [Ultra 组合结账说明](docs/ultra-bundle-checkout.md)）。**Pro** 标签页（**Scan and review Pro offers**）扫描零元 Pro 试用优惠并展示筛选控件；Continue 会请求在 Android 上打开结账，但不保证成功。

> [!WARNING]
> **Antigravity 兼容性警告：** 社区报告称，15 个月 Pro 试用（`g1.2tb.ai.15months_eft`）可能限制高级 Antigravity 模型的访问。Google 尚未确认此 SKU 存在特定限制。其他试用也不保证兼容，请通过 Google 官方服务核实权益。

在 **Ultra**（默认一次性组合流程）中选择 `Ultra 30 TB · g1.ai.pro` 或 `Ultra 20 TB · g1.20tb.v2`，点击 **Run this step** 会校验当前激活的 Google Play 账号并查询 17 个 Pro 试用候选及所选 Ultra SKU（排除 15 个月和 18 个月试用）。首期 `$0` 试用按时长由短到长排序，末尾附上按月付费的 Ultra 方案，确认后再打开一次 Google Play 结账（按钮显示 **Opening...**）。在 **Pro** 中点击 **Scan and review Pro offers** 旁的 **Run this step** 扫描优惠，然后选择 **All Offers**（默认）、**Exclude 15-Month Offer** 或 **Custom Selection**。筛选会改变查看选择。选择行为已通过离线测试，尚未在真实 Android 设备上验证结账。显示优惠不代表符合资格。通过 **Continue** 在官方服务中查看并订阅符合资格的优惠。

状态从 **Ready** 变为 **Scanning**，然后是 **Review**。Continue 会请求在 Android 上打开结账页面，但不保证成功。扫描或打开结账失败显示 **Failed**；Pro 扫描成功但无优惠时显示 **Completed**。按 Cancel 或 Esc 取消并返回 **Ready**，不会开始结账。未选择任何优惠时 Continue 不可用。Completed 表示 Pro 扫描成功但无优惠，或系统报告已打开结账页面。两者均不表示订阅已激活。结果未知时，请先检查 Google Play 再重试。

| | **Ultra** | **Pro** |
|---|---|---|
| 界面标签页 | **Ultra**：默认一次性组合（`30 TB` `g1.ai.pro` 或 `20 TB` `g1.20tb.v2`），另有 **Legacy steps  +**（CLI/历史为 Step 2–4） | **Pro**：一步，**Run this step** |
| 功能 | 一次性组合将 `$0` Pro 试用与所选付费 Ultra 放在同一结账；**Legacy steps  +** 从 **30 GB + Gmail Add-on** 开始，换为 **Ultra** 再移除 **30 GB** | 扫描 Pro 试用优惠信息并显示选择界面 |
| 所需资金 | 真实的订阅费用。一次性组合会按当地月价计费；文档记载的 Plan A 初始组合为 US$3.08，详见本 README 开头 | 价格和银行卡验证要求由 Google 决定，请查看官方结账页面 |
| 结账之前 | 每次打开结账都需要单独确认（列出项目、价格和警告） | 显示优惠以及 Continue 和 Cancel；Android 上的 Google One 和 Google Pay 可能被关闭 |
| 最终确认 | 由你在 Google Play 中确认 | Continue 请求在 Android 上打开结账；确认前请检查实际条款。工具不会自动确认订阅 |
| 账号 | 读取当前激活的 Play 账号；Plan A 第 3–4 步需要匹配的已有购买记录 | 资格由 Google 决定 |
| 续费 | 以 Google Play 为准 | 在 Google One / Google Play 查看条款 |
| 结果 | 请在 Google Play 中核实 | 在 Google One 或 Google Play 订阅中核实；不保证符合资格 |

两个标签页都不保证符合资格、免费订阅或退款。一次性 Ultra 组合与 Pro 流程尚未在真实的 Windows、macOS、Linux 设备或线上 Google Play 上验证。

在 **Settings** 中检查设备和优惠，在 **Ultra** / **Pro** 中查看并操作方案。**Ultra** 展开 **Legacy steps  +** 后的进度栏会突出显示正在运行的步骤，只有在你确认 Google Play 上的结果后才会显示 **Verified**。工具名称旁显示当前版本号或简短的提交 ID。可在 [GitHub 发布页面](https://github.com/hoangsvit/google-ai/releases) 对照版本号。顶部还会显示本地日期、时间和 UTC 偏移。底栏左侧有 **Debug**、**Run** 和 **Quit**。右侧的 **Support** 提供两个 Telegram 链接：**Announcements** 用于查看公告，**Group Chat** 用于加入交流群。启动时，**Settings** 会将 Git 工作副本与 GitHub 上的 `main` 分支对照，将发布版 ZIP 与最新稳定版对照。检查会提示可用更新或分支历史分叉，不会修改本地文件。带标签的发布版显示准确的版本号。`main` 分支在发布之后的提交会在上一稳定版本号后附上提交 ID。其他无标签的工作副本使用 `dev-` 前缀。

在 **Ultra** 标签页，默认可在下拉框选择 `Ultra 30 TB · g1.ai.pro` 或 `Ultra 20 TB · g1.20tb.v2` 并点击 **Run this step** 执行一次性组合结账（参阅 [Ultra 组合结账说明](docs/ultra-bundle-checkout.md)）；如需旧版三步 Plan A，可展开 **Legacy steps  +**（第 1–3 步对应命令行和历史记录中的步骤 2–4）。**Check Device & Offers** 为可选操作。确认窗口会显示当前 Play 账号。如需指定其他账号，请使用 **Choose account**。工具会在打开付款页面前核对设备、当前 Play 账号和优惠。

Step 2、3、4 可以分别运行。Step 3 需要在所选 Play 账号下找到 **30 GB + Gmail 附加服务** 的购买记录。Step 4 需要已有 **30 GB + Ultra**，移除 30 GB 可能在续费日生效。即使套餐是在工具之外购买的，也可通过所选账号的 Google Play 购买记录进行匹配。

请分别查看 **Due today**、**Upcoming charges** 以及生效日期。在 Google Play 手动确认后，点击 **Check subscription** 核实结果。如果交易正在处理，请先查看订单状态再重试。

在 **Ultra** 中，可选择：

**Run this step** 仅运行所选步骤。如果通过启动命令以引导模式打开面板，**Start sequence** 会从所选的 Ultra 步骤开始。

| 步骤 | 用途 | 风险 |
| --- | --- | --- |
| **0 — Environment** | 准备/诊断 Android、ADB、Frida | 不结账，但可能修改本地/模拟器设置 |
| **1 — Available offers** | 查询 Google Play 优惠 | 不结账，但预检查可能修改环境 |
| **2 — Initial** | 订阅 30 GB 和 Gmail 附加服务。 | **可能扣费** |
| **3 — Add Ultra** | 保留 30 GB，将 Gmail 附加服务替换为 Ultra。 | **可能扣费** |
| **4 — Strip base** | 移除 30 GB，保留 Ultra。 | **可能扣费** |

TUI 中**每个结账步骤均需单独批准**。当工具提示已尝试提交结账时，请到 [Google Play Subscriptions](https://play.google.com/store/account/subscriptions) 亲自确认实际套餐、收费与续订日期。只有确认订阅确实改变后才能选择 **Verified in Google Play → Next**；工具本身**无法独立证明激活成功**。

**停止与退出：**Step 0–1 的 **Stop check** 会请求终止本地检查。Ultra/Pro 扫描期间的 **Stop scan** 会立即结束只读扫描进程（在 **Ultra** 中，**Stop scan** 替换方案行上的 **Run this step**，切换标签页时显示在 **Live Status**；在 **Pro** 中显示在 **Live Status**）；确认审查后按钮会显示 **Opening...**，此阶段无法强制中止打开结账。Step 2–4 的 **Stop after this step** 只阻止后续步骤，**不会强制中断正在进行的支付**。**Q / Exit** 在打开 Ultra/Pro 结账或 Step 2–4 支付期间会等当前步骤结束；**D** 切换技术日志，**R** 执行当前选择。

### 设备、账号与历史记录

Device 卡片显示读取到的 Android 版本、SDK、ABI 和 ADB 连接信息，悬停可查看完整内容。Account 旁的 **Choose account** 会列出 Android 已登录的账号。请在 Play Store 和 Google One 中选择目标账号，然后重试所选步骤。若 Play Store 明确提供当前个人资料的邮箱，工具会据此识别正在使用的账号。

**Live Status** 显示运行状态和用时。通过 **Debug** 查看日志，通过 **Run this step** 执行所选步骤。

在 Windows 上，仅通过 ADB 连接要操作的 MuMu 实例，然后打开 **Choose account** 后，点击 **Remove account in Android**。在 Android 设置中选择账号并确认**移除账号**。此操作会从该实例移除账号及其同步数据。订阅请在 Google Play 中单独管理。返回仪表板，点击 **Done managing**，再为要使用的账号运行 Step 1。若使用 PowerShell，请等当前步骤结束，关闭仪表板，再用 `adb devices` 查到的设备序列号运行 `.\run-all.ps1 -ManageAndroidAccounts -Serial <exact-adb-serial>`。

**Activity history** 将启动、结果和 **Verified in Google Play → Next** 操作保存到 `logs/stage-history/`。启动后显示最近记录，选择账号可查看对应的记录。**↺** 表示以前尝试过的步骤。请在 Google Play 核实订阅变化。

启动工具时若没有连接 Android 设备，或空闲期间连接断开，工具会显示提示。关闭提示后，连接状态发生变化时才会再次提示。

断开连接的弹窗提供 **Retry connection**，处理时显示 **Retrying…** 和已用秒数；**Got it** 关闭弹窗。Windows 会尝试重新连接本地模拟器，启动步骤时找不到在线 ADB 设备也会尝试连接。只读查询期间，应用启动失败会重启一次。若仍失败，请关闭并重新打开 MuMu，等待 Android 启动完成后重跑 Step 1。在 Windows 的 界面中，Step 1–4 会重新打开 Google Play Store 和 Google One，然后再查询优惠或开始更改订阅。空闲时，在 **Settings** 中点击 **Reload** 可使用本地代码重新打开界面并开始新会话。

## 4. 旧版命令行

请使用当前 界面。旧命令行脚本可能自动发起实际交易，不适合作为当前 订阅指南。

## 5. 查看结果与排查问题

- **检测不到 MuMu/ADB：**检查模拟器运行状态、root、ADB 授权及设备连接。
- **Frida 错误：**查看技术日志，核对 **16.5.9** 及 Android 兼容性。
- **没有优惠：**启动 Google One/Play Store，重新执行 **Step 1**。
- **账户不匹配：**在 Play Store 检查登录账号，不要跳过验证。
- **已尝试提交结账：**不等于成功续订；重新操作前必须在 Google Play 上确认。
- **支付安全错误（如 OR-REH-04）：**停止付费步骤，按官方流程处理账号安全问题。

日志位于 `logs/`，报告位于 `ultra0-report/`。**不要公开包含账户、token 或支付信息的原始文件。** CI 仅执行静态检查和模拟测试，**不会进行或验证真实的 Google Play 交易**。

如果工具提示缺少 Android 应用，请点击 **Open Google Play**，在设备上打开 Google One 的商店页面。在 Google Play 中选择**安装**或**启用**，打开 Google One 一次，然后重新运行 Step 1。如果 Google Play 商店已停用，请在 Android 设置中启用；如果模拟器镜像未包含商店，请使用内置 Google Play 的镜像。

## 社区支持及相关项目

安装或使用 ePlus AI Toolkit 时遇到问题，可通过 [ePlus Telegram 支持/讨论帖](https://t.me/eplus_news/29) 与社区联系、交流排错经验。可复现的软件问题也可以[提交 GitHub Issue](https://github.com/hoangsvit/google-ai/issues)。**请勿公开密码、OTP/2FA 验证码、优惠或购买 token、未经脱敏的日志以及银行卡信息。** 此渠道是社区交流，不属于 Google 官方支持。

**通过 Telegram Boost 支持项目：** 如果 ePlus AI Toolkit 对您有帮助，且您拥有 Telegram Premium，欢迎使用已有的助力次数[为 @eplus_news 频道助力](https://t.me/eplus_news?boost)，帮助频道解锁更多社区功能。助力完全自愿，不影响工具的使用、功能或社区支持。

**无法参与 Google AI Pro 优惠？** 可另行了解 ePlus.DEV 的 [Muse Invite Hub](https://github.com/ePlus-DEV/muse-invite-hub)，在[网站上查找或分享 Muse 邀请码](https://muse.eplus.dev/)。**Muse 是独立服务**，Muse 邀请码**不能激活或替代** Google AI Pro 订阅，也不保证邀请码可用；资格可能受地区或账户限制。

## 项目文件结构

为保证现有使用说明仍然有效，启动脚本和主要 Python 模块保留在仓库根目录。Windows 使用 `run-all.ps1`，macOS 使用 `run-macos.sh`。

| 文件或目录 | 用途 |
| --- | --- |
| `run-all.ps1` | 在 Windows 上打开 Textual 界面或命令行模式 |
| `run-macos.sh`、`ePlus-AI-Toolkit.command`、`macos_runner.py` | 在 Mac 上启动、运行 Steps 0–4；尚未验证真实支付 |
| `tui.py`、`tui_core.py`、`ultra0.py`、`setup_env.py`、`device_selector.py`、`query_sku.py` | 工具当前使用的 Python 组件 |
| [`tools/windows/`](tools/windows/README.md) | 按需使用的 Windows 手动配置工具 |
| [`legacy/windows/`](legacy/windows/README.md) | 旧版 .bat 脚本；部分脚本使用 `--force` 跳过账户检查，**可能产生实际费用** |
| `scripts/`、`assets/` | 辅助脚本及 Android/Frida 资源 |
| `tests/`、`.github/workflows/`、`docs/` | 自动测试、GitHub Actions 与文档 |

## 文档与参与贡献

[英文 README](README.md) · [安装 Wiki](https://github.com/hoangsvit/google-ai/wiki/Install) · [详细指南](docs/DETAILED-GUIDE.md) · [原始步骤说明](docs/ORIGINAL-STEPS.md) · [免责声明](DISCLAIMER.md) · [安全说明](SECURITY.md) · [贡献](CONTRIBUTING.md) · [第三方版权声明](THIRD_PARTY_NOTICES.md)

另请参阅[项目结构](docs/PROJECT.md)、[控制台/CLI 用法](docs/USAGE.md)、[Ultra 组合结账](docs/ultra-bundle-checkout.md)、[Pro 试用详情](docs/PRO-TRIALS.md)、[支付安全](docs/SAFETY.md)、[原作者备注](docs/AUTHOR-NOTES.md)及 [AI 代理规则](AGENTS.md)。GitHub Actions 仅测试 Python、PowerShell、Textual 及模拟的 Frida/Billing 行为，**不会执行真实 Google Play 交易**。CI 测试通过并不代表工具一定能在你的设备上运行，也不能证明账户符合优惠条件。

## 致谢

感谢原作者、维护者及所有贡献者。详情请见[贡献者与致谢名单](CONTRIBUTORS.md)。原始 MIT 声明保留在 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 中；该声明并不自动为无关的新贡献授予许可。

[文档主页](docs/README.md) · [历史中文参考指南](docs/i18n/README.zh-CN.md) · [付款安全](docs/SAFETY.md)
