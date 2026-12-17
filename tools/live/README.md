# `tools/live/` 脚本使用说明

这里放的是**不随 `unittest discover` 运行**的本地/真机脚本。前三个面向已部署的真实
Web 实例或 iDRAC，最后一个是不接触硬件的本地预览。**它们都不进 CI**，原因见各节。

## `live_smoke.py`

- **用途**：对已部署的 Web 面板做无损冒烟测试，验证匿名监控、iDRAC 认证与 API 权限
  接线。按文件头注释，脚本**故意不发送任何风扇调速命令**。
- **会不会连真机**：会。它通过 HTTP 访问真实的 Web 部署实例，并用真实 iDRAC 凭据
  登录；不直接连接 iDRAC。
- **是不是只读**：非破坏性，不发送调速命令。它会验证匿名页面与受保护接口、
  登录/登出，并对 `/api/control/interlock` 发一次未登录请求，断言返回 401。
- **参数与环境变量**：没有命令行参数。从仓库的 `webapp/.env` 读取 `WEB_PORT`
  （默认 `8088`）、`IDRAC_USER`（默认 `root`）与 `IDRAC_HOST`。可用环境变量
  `R730XD_WEB_URL` 覆盖面板地址；未设置时按脚本内置主机和 `WEB_PORT` 拼出地址。
- **密码怎么传**：脚本读取 `webapp/secrets/idrac_password` 文件（去掉行尾换行），
  文件为空会直接报错；密码不进命令行参数、不落盘新增副本、不出现在输出中。
- **怎么运行**：
  ```bash
  python3 tools/live/live_smoke.py
  # 或显式指向部署实例
  R730XD_WEB_URL=http://<部署地址>:<端口> python3 tools/live/live_smoke.py
  ```
- **为什么不能放进 CI**：需要已部署的真实 Web 实例、可达网络和真实 iDRAC 凭据；
  放在 `tools/live/` 且命名为非 `test_*.py`，避免被测试发现与真机误执行。

## `live_idrac_readonly.py`

- **用途**：通过已部署的 Web API 做只读真机验证：登录、连接测试、读取遥测摘要，
  最后登出。
- **会不会连真机**：会。它访问真实的 Web 部署实例，由面板再去访问真实 iDRAC。
- **是不是只读**：按文件头契约是只读；不调用任何控制接口，只调用
  `/api/connection/test`、读取 `/api/telemetry/summary`、登录和登出。
- **参数与环境变量**：没有命令行参数。从 `webapp/.env` 读取 `WEB_PORT`
  （默认 `8088`）和 `IDRAC_USER`（默认 `root`）；可用 `R730XD_WEB_URL` 覆盖面板
  地址。若设置 `IDRAC_PASSWORD_FILE`，脚本从该文件读取密码（去掉行尾换行）；
  否则用隐藏输入交互式询问。
- **密码怎么传**：交互式 `getpass` 或 `IDRAC_PASSWORD_FILE` 指向的文件；按文件头
  注释，密码不写入磁盘、不放入进程参数。
- **怎么运行**：
  ```bash
  python3 tools/live/live_idrac_readonly.py
  # 或从文件读密码
  IDRAC_PASSWORD_FILE=<密码文件路径> python3 tools/live/live_idrac_readonly.py
  ```
- **为什么不能放进 CI**：需要真实部署实例、真实 iDRAC 连接和凭据，且等待遥测最长
  约 35 秒；CI 无此环境。

## `inspect_idrac_network.py`

- **用途**：通过 Redfish 只读查看 iDRAC 的管理器信息、HTTPS/IPMI/SSH 协议开关与端口、
  网口与 IPv4 地址，以及名称含 `iprange` / `ipblock` / `filter` / `lockout` 的属性。
- **会不会连真机**：会。脚本直接以 HTTPS 访问 iDRAC。
- **是不是只读**：只读；只发 HTTP GET 读取 Redfish 资源，不修改任何设置。
- **参数与环境变量**：
  - `--host`：iDRAC 主机名或 IPv4 地址；未给时取环境变量 `IDRAC_HOST`，再否则用
    脚本内置默认值。
  - `--username`：用户名；未给时取环境变量 `IDRAC_USER`，再否则 `root`。
  - 脚本不读取 `.env`，校验 `--host` 不含 `/?#@`。
- **密码怎么传**：始终用隐藏输入的 `getpass` 交互式询问；不接受命令行密码参数，
  不落盘。
- **怎么运行**：
  ```bash
  python3 tools/live/inspect_idrac_network.py --host <iDRAC 地址> --username root
  ```
- **为什么不能放进 CI**：必须连真实 iDRAC，且密码只能交互输入；脚本的 Redfish
  请求使用 `verify=False` 并忽略 `InsecureRequestWarning`，不适合自动化环境。

## `dev_preview.py`

- **用途**：用进程内的假 iDRAC 在本机跑整套 Web 界面，便于修改模板和静态资源时
  预览。所有 `ipmitool` 调用与 Redfish GET 由合成数据回答，风扇调速类 `raw`
  命令只记录不执行。
- **会不会连真机**：不会。脚本文件头明确写着不接触任何硬件，控制命令会被吞掉。
- **是不是只读**：本地预览不存在真机只读问题；假后端不会发出真实写操作。
- **参数与环境变量**：支持 `--port`（默认 `18671`）和 `--alerts`（让 `Exhaust Temp`
  报 Warning 以检查告警横幅）。不需要预先设置环境变量。脚本强制覆盖继承来的
  `IDRAC_HOST` / `IDRAC_USER` / `IDRAC_PASSWORD` / `IDRAC_MAC` 和
  `TELEMETRY_DB_PATH`；其余变量（`FLASK_SECRET_KEY`、`AUTH_MODE`、
  `REQUIRE_ORIGIN`、`TELEMETRY_*` 采样与落盘参数、`HISTORY_MAX_SAMPLES`）只是
  `setdefault`，shell 里已有同名变量时会沿用外部值。
  - 预览只注入本地管理的单播假 MAC `02:00:5e:00:53:01` 与假地址
    `192.168.56.10`，通过 `create_app(mac_discovery=...)` 传入一个
    `MacAddressDiscovery`：每次运行用 `mkdtemp` 新建一个 0700 私有临时目录，
    假 ARP 文件（独占创建、0600）和遥测库都放在里面，scanner 是返回假地址
    的纯本地桩，**不打开任何 socket、不读宿主 ARP 表、不发 RMCP 探测**，但身份
    校验仍走 `resolve()` 的真实精确 MAC 匹配路径。
  - `webapp/app.py` 的正式 `IDRAC_MAC` 门禁未改动。
  默认还会复现 iDRAC8 firmware 2.70 的两个缺陷：
  `PowerMetrics` 全零而实时功耗正常（E-032），以及 `sdr elist all` 中途崩溃
  （E-031），用于检查降级显示。
- **密码怎么传**：不需要真实密码；打开页面后控制区用脚本内置的演示账号
  `root` / `devpassword` 解锁。这些值只用于本机假后端。
- **怎么运行**：
  ```bash
  python3 tools/live/dev_preview.py --alerts
  ```
  然后打开 `http://127.0.0.1:18671`。端口被占用时用 `--port` 换一个。
- **为什么不能放进 CI**：它是交互式本地预览，会启动常驻 Flask 开发服务器等待人工
  查看，没有断言和退出条件；不是自动化测试。
