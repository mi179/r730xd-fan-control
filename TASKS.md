# TASKS

| ID | 任务 | 状态 | 关联 |
|---|---|---|---|
| T-001 | 每次有意义的改动单独提交，提交信息带 D/E/T 编号 | 长期规则 | D-012 |
| T-002 | 补最小 CI workflow：桌面 + Web 两套 unittest，加 ruff | **Done 2026-07-28**（`.github/workflows/ci.yml`，含治理自检；首次运行三 job 全绿，含 windows runner 上的 GUI 测试，E-017） | E-002, E-016, E-017 |
| T-003 | 明确桌面版/Web 版版本号策略（统一还是各自独立），写进 README | **Done 2026-07-28**（独立版本 + 单一来源 + tag 规范，D-013；build 脚本已断言一致性，E-018） | E-003, E-018 |
| T-004 | 发布流程固化：发布前跑两套测试 + 记录产物 SHA-256 到 EVIDENCE.md | **Done 2026-08-16**（Web v0.4.0 首次完整走通：测试 → WRT 原生构建 → 离线包 → SHA-256 → installer → verify/live smoke，E-030） | E-004, E-030 |
| T-005 | 写 HTTPS 反向代理部署文档（Caddy/Nginx 前置 + `WEB_COOKIE_SECURE=true`） | **Done 2026-08-15**（`webapp/README.md`「凭据传输」节，含 Caddy/nginx 两版与 `TRUSTED_ORIGINS`） | D-011 |
| T-006 | 为 `tools/live/` 的 live 脚本（live_smoke / live_idrac_readonly / inspect_idrac_network）补一段使用说明 | **Done 2026-12-17**（E-058）：`tools/live/README.md` 覆盖 4 个脚本，`webapp/README.md` 已指向新位置 | E-016, E-058 |
| T-007 | 治理文件引入 | **Done 2026-07-28** | D-012 |
| T-008 | 两端前端统一为近黑单色设计语言，删除装饰性元素 | **Done 2026-08-15**（D-014，E-020） | D-014 |
| T-009 | Web 版遥测历史 SQLite 持久化 + 时间区间查询 | **Done 2026-08-15**（D-015，E-021..E-022） | D-015 |
| T-011 | 完整 SDR 对匿名开放 + 触发冷却；传感器中文注解；等宽字体收敛 | **Done 2026-08-16**（另补 iDRAC8 真机 `SIGSEGV` 部分结果兼容，D-022 / E-031） | D-016, D-017, D-022 |
| T-012 | 在 WRT 上取 iDRAC 证书指纹并填入 `.env` 的 `REDFISH_TLS_FINGERPRINT`（关闭 Redfish 凭据 MITM 路径） | Backlog（D-021 接受风险，不阻塞上线）—— 代价极低：一条 openssl 命令 + 重启 | D-018, D-021 |
| T-013 | 部署 HTTPS 反代并设 `WEB_COOKIE_SECURE=true` / `TRUSTED_ORIGINS`；同时处理反代后 `REMOTE_ADDR` 塌缩导致限速退化为全局桶的问题（ProxyFix 或共享网络命名空间） | Backlog（D-021 接受风险，不阻塞上线） | D-011, D-019, D-021 |
| T-010 | 部署 Web v0.4.0 到 WRT：镜像在 WRT 上原生构建（Windows 侧已无 Docker daemon），`docker save` 回传后仍走 `build_openwrt_bundle.ps1` + `install.sh` 正规流程，保留备份/哈希/回滚/verify | **Done 2026-08-16**（image `fd1db718…`, installer / verify / live smoke 全通过，E-030） | D-013, D-015, E-030 |
| T-014 | 找到不会触发 iDRAC8 session 泄漏的**完整** SDR 读取路径：评估不同 `ipmitool` 版本、FreeIPMI 或分段读取；真机验证前先设计会话回收与重试上限 | Open；当前 D-022 只保留 83 条部分结果，不能宣称完整扫描可用 | D-022, E-031 |
| T-016 | 功耗页不得把 iDRAC 的无效全零 `PowerMetrics` 显示为真实 0 W；改用本地历史样本统计并标明区间与样本数；完整扫描分类计数与 partial 缺项说明 | **Done 2026-08-16**（D-023, E-032）。注：提交 `b2e5618` 的信息里把本项误标为 T-014，实际 T-014 仍 Open | D-023, E-032 |
| T-015 | 将本地提交 push 到 `origin/main` | **Done 2026-08-16**（用户明确授权 push） | D-013, E-033 |
| T-018 | 创建 `web-v0.4.1` tag 与 GitHub Release，上传 E-033 的离线包和 `.sha256` | Open；用户 2026-08-16 明确本轮只 push、不对外发布。注：v0.4.0 已被 v0.4.1 取代，不单独发布。2026-08-18 已把 README「Docker 离线一键安装」一节改为如实说明「公开 Release 仅 web-v0.3.1」——在此之前 README 指名让用户下载 Releases 里并不存在的 v0.4.1 离线包 | D-013, E-033 |
| T-017 | WRT overlay 回收策略：`docker system df` 实测 130.7 MB（59%）可回收。需决定保留几个历史镜像（当前 0.4.1 / 0.4.0 / 0.3.1 三个不同 image），以及部署后是否清理构建拉取的基础镜像层。**方向已更正**：删 rollback 标签几乎不释放空间（E-035 更正 E-034），真正占用来自「在目标机构建」必然拉取的基础镜像 | Open | E-034, E-035 |
| T-019 | 防止桌面「源码已改、dist 里还是旧 EXE、版本号却相同」再次发生 | **Done 2026-08-20**（D-032, E-044）：`verify_governance.py` 比对 `dist/*.exe` 与桌面源码的时间戳。此前只记录未实现，问题因此在一天内复发一次 | D-013, D-024, E-036, D-032 |
| T-020 | 桌面版对齐 Web 外观 + 三温度一功耗读数卡，中文化，不做趋势图 | **Done 2026-08-19**（D-025, E-037；EXE 已重建） | D-025, E-037 |
| T-021 | 简化部署：维护者路径与发布路径分离（`deploy_wrt.ps1`）、升级免提问、自动 verify、`/tmp` 用完即删 | **Done 2026-08-19**（D-026, E-038）——但只做了静态验收 | D-026, E-038 |
| T-022 | 在真机 `192.168.10.2` 上跑一轮 `deploy_wrt.ps1` 验收：源码上传 → WRT 构建 → `--use-local-image` 安装 → 自动 verify → `/tmp` 已清空；再故意让 verify 失败一次，确认回滚真的触发 | Open；这是对生产路由器的写操作，需业主明确授权后执行 | D-026, E-038 |
| T-023 | 抽出 `r730xd_core/`：协议常量、SDR 解析分类、输出脱敏三块两端共用；不合并 runner | **Done 2026-08-19**（D-027, E-039） | D-027, E-039 |
| T-024 | 把 `webapp/tests/` 里的 4 个非测试脚本（`live_smoke` / `live_idrac_readonly` / `inspect_idrac_network` / `dev_preview`）挪到 `tools/live/`。现在拦着 `live_smoke.py` 不被 CI 对真机执行的只是一个 `-p "test_*.py"` 参数，一个文件名就能捅穿 | **Done 2026-12-17**（E-057）：4 个脚本已 `git mv` 到 `tools/live/`，`webapp/tests/` 不再含非测试脚本 | E-016, E-057 |
| T-025 | 桌面 `ui.py` 拆成 `view/cards.py` + `dialogs.py` + `window.py` | Open；纯文件分割，随时可做，刻意排在 core 抽取之后以免文件搬两次家 | D-025 |
| T-026 | 桌面版补 iDRAC 自动发现（扫描 + 按 MAC 重定位），消除与 Web 版的功能差 | **Done 2026-08-19**（D-028, E-040） | D-028, E-040 |
| T-027 | `HANDOFF.md:27` 与 `EVIDENCE.md:41` 里写有业主真实 iDRAC MAC，且已推送到公开仓库。MAC 不是凭据、且只在同网段有意义，风险低，但属于环境标识不该进仓库（`.env.example` 用占位符是对的）。D-028 之后任何人都能自己扫描发现，仓库里已无保留必要 | Open；改写历史代价高，建议只做"往后不再新增"，由业主决定是否清理 | D-028 |
| T-028 | 普通 Linux + Docker 部署文档，并把构建上下文改成仓库根让构建命令可照抄 | **Done 2026-08-19**（D-029, E-041；真机 docker build 验证） | D-029, E-041 |
| T-029 | 桌面界面自动折叠：窗口变窄先并读数卡、再堆叠两栏，变矮收起事件日志 | **Done 2026-08-19**（D-030, E-042） | D-030, E-042 |
| T-030 | 扫描范围读真实子网掩码，不再假设 /24；上限提到 512 让 /23 可完整扫描 | **Done 2026-08-19**（D-031, E-043） | D-031, E-043 |
| T-031 | `install.sh` 把 OpenWrt 判定挪到工具检查之前。现在普通 Linux 用户先撞到第 220 行的 `uci is required`，会以为自己少装了个包，而不是看到第 225 行那句"只支持 OpenWrt"。检查顺序反了，报错把人引向错误方向 | **Done 2026-12-17**（E-059）：OpenWrt 判定已移到全部工具检查之前，新增 `tests/test_installer_order.py` | D-029, E-059 |
| T-032 | 桌面默认 iDRAC 地址改为空，配合 D-028 的扫描；README 同步 | **Done 2026-08-20**（D-032, E-044） | D-028, D-032 |
| T-033 | 外部审计 F13：桌面扫描与按 MAC 重定位在 Tk 主线程跑阻塞命令 | **Done 2026-08-20**（E-045） | E-045 |
| T-034 | 外部审计 F14 / F6：`verify.sh` 补 `IDRAC_MAC` 检查；D-005 补限定条件 | **Done 2026-08-20**（E-045） | D-005, E-045 |
| T-035 | 外部审计 F4：RMCP 原语共用 + 跨线一致性测试 | **Done 2026-08-20**（D-033, E-045）；socket 循环按 D-033 刻意不合 | D-033, E-045 |
| T-036 | 合并审阅副本的 5 个提交（`6afd5c3`..`038cc69`，含 CPU 槽位修复与治理回填） | **Done 2026-08-20**（E-048）：实际冲突仅 `EVIDENCE.md` / `TASKS.md`，编号碰撞按 T-048 处理 | E-045, E-048 |
| T-037 | 外部审计 F3/F11 → `IDRAC_HOST` 统一留空 | **Done 2026-08-20**（D-034, E-046）：拆开 `_require_connection`，地址可发现时可空、凭据始终必需 | D-032, D-034, E-046 |
| T-040 | 外部审计 F5：SPEC 称"缺 MAC 则容器拒绝启动"，实际只由 compose 兜底 | **Done 2026-08-20**（D-034, E-046）：门禁下沉到 `create_app`，模块级 app 改惰性构造 | D-034, E-046 |
| T-041 | 外部审计 F12：`enforce_same_origin` 信任 Host 头 | Open；业主 2026-08-20 决定只记档不改——浏览器场景有 `Sec-Fetch-Site` 与 cookie 域兜底，能伪造 Host 的客户端已在局域网内，而 D-021 已接受"本网段可信" | D-021, E-045 |
| T-043 | 全量审计：发现落盘 `AUDIT-FINDINGS.md` + EVIDENCE E-045 | **Done 2026-08-20**（15 项发现：4 项当日修复，8 项转 T-038..T-041，1 项复核后撤回） | E-045 |
| T-044 | CPU 读数槽位兜底收紧：只借用处理器实体(3.x)的 `Temp` 传感器，DIMM/硬盘温度不再冒充 CPU | **Done 2026-08-20**（提交 `6afd5c3`；桌面测试 94→95 项） | D-025, E-045 |
| T-045 | 治理文档滞后回填：STATUS 风险节、PLAN `web-v0.4.0`→`0.4.1`、webapp/README「历史在内存中」旧句、DESKTOP-USAGE 默认地址表述 | **Done 2026-08-20** | E-045 |
| T-046 | 离线包 README.txt 步骤编号重复（两个 4.） | **Done 2026-08-20**（提交 `d9842d3`） | E-045 |
| T-047 | `deploy_wrt.ps1` 版本一致性断言补齐 README.txt，与 bundle 脚本对齐 | **Done 2026-08-20**（提交 `7b3deec`） | D-013, E-045 |
| T-048 | **编号碰撞记录**：审阅副本与本仓库并行工作，双方都分配了 T-033..T-042 与 E-045，指向不同内容。合并时保留本仓库编号，副本的已完成项改号为 T-043..T-047、其证据行改号为 E-047，原文与提交号均保留。副本的 T-038/T-039/T-040/T-041/T-042 在合并前已由本仓库的 T-037/T-035/T-040/T-033+T-041/T-036 覆盖，不重复建条 | **Done 2026-08-20**（合并 `6afd5c3`..`038cc69`） | E-045, E-047 |
| T-049 | **待业主决策**：桌面 exe 是否拆成独立产品，以及拆到什么程度。现状是同一仓库、目录分离（`r730xd_fan/` 桌面、`webapp/` Web、`r730xd_core/` 共用）。两次询问均未定。选项与代价：**同仓库分目录**（现状，`r730xd_core` 继续共用，改动为零）；**拆成两个 Git 仓库**（真正分家，但 `r730xd_core` 要么复制两份——回到 D-027 刚消灭的分叉——要么发成 pip 包，多养一条发布链路）。**已否决**：用 git 分支承载两个长期产品——分支是给会合并回去或被丢弃的工作用的，两个长期产品各占一条永久分支意味着每个公共修复都要手工做两遍 | Open | D-027 |
| T-050 | **待业主决策**：是否把桌面离线预览脚本收进仓库（拟为 `tests/dev_preview.py`，与 Web 侧 `tools/live/dev_preview.py` 对称）。它灌假数据把界面跑起来、不接触任何 BMC，本轮正是靠它发现了「读数卡挤掉左栏、连接设置掉到折叠线以下」这个测试断言发现不了的问题。目前只在会话临时目录，未入库 | Open | E-037 |
| T-051 | 例行轮换 iDRAC 凭据 | 例行 | D-021 |

关闭任务时把状态改为 Done + 日期，不删除行。
| T-052 | 补 LICENSE 并声明许可：本仓库此前**公开却无 LICENSE**，法律上默认保留所有权利，他人不能合法使用或修改。已加 MIT（`Copyright (c) 2026 mi179`，与 `campusnet-guard`、`3x-ui-shadowrocket-compatible` 一致），并在 `pyproject.toml` 声明 `license = { text = "MIT" }`。 | Done 2026-09-06 | D-035 |
| T-053 | Web 版迁到老家 arm64 小主机：部署、容器出站限制走 `DOCKER-USER` 链（只放行 iDRAC 的 TCP 443 / UDP 623）、趋势库放 tmpfs、密码由业主在目标机上输入 | 已部署，真实遥测及增量库重启恢复通过，验收见 T-054 和 E-054、E-055 | D-036 D-037 D-038 E-053 |
| T-054 | 实机验收：服务器关机时面板可打开且不崩；开机时读到温度/转速、手动下发生效、假数据触发过温保护后确认切回自动；核对 Redfish 的 CPU 传感器名能被识别（按已安装且探头有效的 CPU 数核对，实机为 1） | Done 2026-12-13，开机、关机均通过 | T-053 E-054 E-056 |
| T-055 | 过温保护是新功能，Web 版号要不要升到 0.5.0（`webapp/installer/VERSION` 及镜像标签），由业主定 | Open | D-013 D-036 |
| T-056 | 下次宿主获准启动时，按机主要求只把旧软路由虚拟机的 onboot 改为 0，核对前后差异。回滚值为 1。 | Open，关机验收通过时宿主已离线，不单独开机 | T-054 E-056 |
| T-057 | `dev_preview.py` 起不来——脚本清掉 `IDRAC_MAC`，`create_app()` 要求它 | **Done 2026-12-17**（D-039，E-061）：只在预览脚本注入本地管理的假 MAC 与本地假 ARP/scanner，通过 `mac_discovery` 注入让假后端通过真实身份校验；正式门禁未改 | D-039, E-060, E-061 |
