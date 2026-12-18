# R730xd 风扇控制台

[English](README.en.md)

给 Dell PowerEdge R730xd 用的风扇控制和温度监控工具：通过 iDRAC（IPMI / Redfish）看温度、风扇转速和功耗，需要时手动定一个风扇转速，随时一键交还 iDRAC 自动温控。适合家里或实验室放着 R730xd、嫌它风扇太吵的人。有两种形态：Windows 桌面版，和在局域网里用浏览器（含手机）访问的网页版。

![网页版界面（本地预览，演示数据，没有连真实服务器）：顶部是传感器告警横幅，下面是最高温度、平均风扇转速、实时功耗和趋势图](docs/images/screenshot.png)

> ⚠️ **先看风险**：手动固定风扇转速会关掉 iDRAC 的自动温控，转速设低了服务器可能过热。设完请一直盯着 CPU、内存和硬盘温度。不放心就点 **恢复自动温控**（网页版叫 **恢复 iDRAC 自动温控**），这个按钮不受安全联锁限制（网页版要先用 iDRAC 账号解锁）。**关掉程序或网页不会自动恢复**，你设的转速会一直留在 iDRAC 里，直到你点恢复或服务器断电重启。

## 下载和安装

**OpenWrt 路由器（x86_64）有现成的离线包**：到 [Releases 的 web-v0.4.1](https://github.com/mi179/r730xd-fan-control/releases/tag/web-v0.4.1) 下载 `R730xdFan-Web-Docker-v0.4.1.tar.gz`、同名 `.sha256` 和 `Install-R730xdFan-Web.ps1`，再按 [webapp/README.md](webapp/README.md) 安装。这个包是 2026-12-18 重新构建的，带过温保护，只在本地虚拟机里检查过能启动，还没在真路由器上装过。

桌面版和其他系统没有安装包，按下面的方式从源码安装。

### 支持哪些系统

| 形态 | 运行在哪 | 状态 |
| --- | --- | --- |
| 桌面版 | Windows | 部分测过：真机上只验证了“扫描局域网找 iDRAC”；读数和手动调速没有真机测试记录 |
| 桌面版 | macOS / Linux | 没有桌面版，请用网页版 |
| 网页版（Docker） | OpenWrt 路由器（x86_64） | 已测：用仓库里的安装脚本部署过，健康检查和真机读数通过（不含过温保护，那次部署早于该功能） |
| 网页版（Docker） | Debian / Armbian arm64 小主机 | 已测：部署后连真实 iDRAC 读数、手动调速、模拟过温自动交还都通过 |
| 网页版（Docker） | 普通 x86_64 Linux | 只验证过镜像能构建，没在真实 iDRAC 上跑过 |
| 网页版（Docker） | Mac / Windows 的 Docker Desktop | 没测过；按文档分析，“按 MAC 自动找 iDRAC”在这里会失效 |
| 机型 | R730xd（iDRAC8）以外的 Dell 服务器 | 没测过 |

### 开始前要准备

- iDRAC 网口和运行本工具的机器在同一个局域网。
- iDRAC 里开启 **IPMI over LAN**（iDRAC 设置 → 网络 → IPMI 设置）。
- 一个有权限的 iDRAC 账号（通常是 `root`）。
- 你自己 iDRAC 的地址和网口 MAC。**仓库示例配置和脚本默认值里的地址只是示例，一定要改成你自己的 iDRAC 地址和 MAC。**

### 桌面版（Windows，从源码运行）

需要 Windows 上的 Python 3.10 或更新版本，以及 Dell 的 BMC 工具（提供 `ipmitool.exe`，从源码运行时不会自动帮你装）。在仓库根目录打开 PowerShell：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup_windows.ps1   # 建 .venv-win 并装依赖
powershell -ExecutionPolicy Bypass -File .\scripts\run_windows.ps1     # 启动界面
```

自己打包成单文件 EXE 用 `scripts\build_windows.ps1`，但它要求你先从合法来源拿到 Dell 签名的 `BMC.msi` 放到脚本指定位置，否则会直接报错退出。使用说明见 [桌面版使用说明](docs/DESKTOP-USAGE.md)。

### 网页版（Docker）

镜像不在公开的镜像仓库里，要自己构建。构建上下文是仓库根目录（下面这条用于普通 Linux；Debian / Armbian arm64 用的镜像标签不同，按它自己文档里的命令构建）：

```bash
docker build -f webapp/Dockerfile -t r730xd-fan-web:0.4.1 .
```

然后按你的宿主选一份文档往下走：

- **普通 Linux 主机 / NAS / 虚拟机**：[在普通 Linux 上用 Docker 部署](docs/DOCKER-GENERIC.md)。注意文档里的坑：`IDRAC_ARP_INTERFACE` 默认值是 OpenWrt 专用的，普通 Linux 上要在 `.env` 里填你实际的网卡名（比如 `enp3s0`），留空会被当成 OpenWrt 的默认值，自动发现会悄悄失效。另外 Compose 用的是一个外部 Docker 网络 `r730xd-fan-control`，要先按 [webapp/README.md](webapp/README.md) 里的命令建好。
- **Debian / Armbian arm64 小主机**：[Debian / Armbian 主机部署](webapp/deploy/debian/README.md)。
- **OpenWrt 路由器**：[webapp/README.md](webapp/README.md)。仓库里的安装脚本只在 OpenWrt 上运行，会配好独立防火墙区；从 Windows 一条命令部署的 `scripts/deploy_wrt.ps1` 默认目标地址只是示例，用 `-WrtHost <路由器地址>` 改掉。这个一条命令部署的脚本目前只做过静态检查，没在真机上完整跑过。

装好后浏览器打开 `http://<宿主地址>:8088`（端口可在 `.env` 的 `WEB_PORT` 改）。

## 功能

**两个版本都有**

- 显示温度、风扇转速、功耗等传感器读数；只有 iDRAC 自己报异常时才用颜色提示
- 手动调速要先 **解除安全联锁**、再接管风扇，转速范围 5–100%
- “恢复自动温控”不受联锁限制（网页版同样要先登录解锁）
- 完整传感器扫描（`ipmitool sdr elist all`，只读）
- 按 MAC 识别 iDRAC：iDRAC 用 DHCP 换了地址也能重新找到，探测包里不带密码

**桌面版**

- 密码只放在程序内存里，不写进文件；调用 `ipmitool` 时不把密码放在命令行参数里
- “扫描局域网找 iDRAC”自动填地址
- 没有趋势图，只看当前读数

**网页版**

- 不登录就能看读数、传感器明细和趋势图（5 分钟 / 1 小时 / 6 小时 / 24 小时），手机也能打开
- 调速、改连接设置要用 iDRAC 的账号密码解锁，没有另一套网页密码
- 趋势历史存在 SQLite 里，容器重启不清零，默认保留 30 天
- **过温保护**：任一 CPU 连续 2 次采样超过 75 °C（默认值，`.env` 里 `OVERTEMP_CPU_LIMIT_C` / `OVERTEMP_SAMPLES` 可改），自动把风扇交还 iDRAC 自动温控，并锁住手动调速；要在页面上点 **我已检查，允许再次手动** 才能解锁，重启容器锁也还在。这个功能用模拟高温在真机上测过，没有遇到过真实过热。桌面版没有过温保护。

## 常见问题

**怎么把风扇交还自动控制？**
桌面版点“恢复自动温控”，网页版解锁后点“恢复 iDRAC 自动温控”。不确定现在是手动还是自动（程序重启后状态会显示“未知”），点一次恢复就回到确定状态。

**升级或重启网页版前要做什么？**
先在界面恢复自动温控。换容器不会改变风扇的实际模式，重启后软件这边会显示“未知”。

**网页版的密码安全吗？**
网页版默认是局域网 HTTP，登录时 iDRAC 密码会以明文经过局域网。只在可信的内网用；要跨网段或在不可信 Wi-Fi 下用，先按 [webapp/README.md](webapp/README.md) 配 HTTPS 反向代理和 iDRAC 证书指纹固定。别把它暴露到公网。

**一直显示“需要配置”或连接超时？**
多半是 iDRAC 换了地址，或者 IPMI over LAN 没开。桌面版点“扫描局域网找 iDRAC”；网页版检查 `.env` 里的 `IDRAC_MAC` 和网段。

**“完整扫描”只返回部分结果？**
iDRAC8 某些固件配合 `ipmitool` 遍历全部传感器时会中途崩溃，程序会把已读到的部分标成“部分结果”。看到后别连续刷新，否则可能暂时占满 iDRAC 的会话。

## 开发记录

- 测试（先在虚拟环境里装好依赖；桌面版测试要在 Windows / Linux 上跑）：`python3 -m unittest discover -s tests -v`、`python3 -m unittest discover -s webapp/tests -p 'test_*.py' -v`；治理检查：`python3 scripts/verify_governance.py`
- [真机脚本与本地预览](tools/live/README.md)
- 当前状态 [STATUS.md](STATUS.md) · 证据记录 [EVIDENCE.md](EVIDENCE.md) · 设计决策 [DECISIONS.md](DECISIONS.md) · 任务 [TASKS.md](TASKS.md) · 计划 [PLAN.md](PLAN.md) · 规格 [SPEC.md](SPEC.md) · 审计 [AUDIT-FINDINGS.md](AUDIT-FINDINGS.md) · 交接 [HANDOFF.md](HANDOFF.md)
- 许可证：[MIT](LICENSE)
