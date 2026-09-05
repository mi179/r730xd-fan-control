# R730xd Thermal Control Console

[English](README.md) | **简体中文**

一套面向 Dell PowerEdge R730xd 的 iDRAC 风扇控制 GUI，桌面版与手机 Web 版共用同一套
设计语言：**近黑单色界面，颜色只用来表示报警**——琥珀 = warning，红 = critical，其余
部分不使用饱和色（D-014）。异常传感器以横幅置顶，正常时完全不占位。

## 安全设计

- Windows 桌面版密码只保存在当前 GUI 进程内存，不写入项目文件。
- 调用 `ipmitool -E`，密码不会出现在进程参数或日志里。
- 固定转速前必须先解除安全联锁，并成功关闭自动温控。
- “恢复自动温控”始终可用。
- 所有命令在后台线程运行，不会卡死界面。
- `SENSORS` 使用只读命令 `sdr elist all`，在独立滚动窗口显示温度、风扇 RPM、
  功耗、电压及其他 SDR 状态；原始长输出不会写满主日志。
- 左侧控制栏支持鼠标滚轮，缩小窗口高度后仍能访问全部按钮。

> 固定低转速会削弱服务器自动保护能力。请持续监控 CPU、内存和硬盘温度。

## WRT 手机 Web 版

`webapp/` 是独立的 OpenWrt Docker 版本：访客无需密码即可查看温度、功耗、风扇 RPM、
每个传感器的明细读数和趋势（5 分钟 / 1 小时 / 6 小时 / 24 小时）；只有调速与管理操作
需要同一套 iDRAC 凭据。遥测历史落 SQLite，容器重启不清零（D-015）。部署、安全
边界、Docker secret 与回滚方法见 [webapp/README.md](webapp/README.md)。

### Docker 离线一键安装

从 [GitHub Releases](https://github.com/mi179/r730xd-fan-control/releases) 下载并放在同一目录：

- `R730xdFan-Web-Docker-v<版本>.tar.gz`
- `R730xdFan-Web-Docker-v<版本>.tar.gz.sha256`
- `Install-R730xdFan-Web.ps1`

> **当前公开 Release 只有 `web-v0.3.1`。** 仓库代码与 `webapp/installer/VERSION`
> 已经是 v0.4.1，但 v0.4.0 / v0.4.1 的离线包只存在于本地构建产物中（哈希见
> `EVIDENCE.md` 的 E-030 / E-033），尚未对外发布（T-018）。要用最新版请自行按
> 「版本与发布」一节构建。

在 Windows PowerShell 执行：

```powershell
powershell -ExecutionPolicy Bypass -File .\Install-R730xdFan-Web.ps1
```

安装器会校验 SHA-256、上传预构建的 `linux/amd64` 镜像、配置独立 OpenWrt
防火墙区并等待容器健康。首次安装会收集物理网卡 MAC，并隐藏输入 iDRAC 密码；升级
默认保留现有密码。安装及验证过程不会主动发送风扇调速命令。

## VS Code + WSL 开发

本项目采用“WSL 开发、Windows 运行 GUI”的方式：代码、测试和 Git 在 Ubuntu WSL 中完成，
CustomTkinter GUI 通过 Windows Python 启动，直接调用 Dell Windows 版 `ipmitool.exe`。

在 Ubuntu 终端执行：

```bash
cd /mnt/c/path/to/r730xd_fan
code .
```

首次进入 VS Code 后，可通过 `Terminal -> Run Task` 执行：

1. `Setup: Windows GUI venv`
2. `Tests: WSL`
3. `Run: Windows GUI`

只运行 Python 源码、不打包时，选择第 3 项即可。也可以在 Windows PowerShell 中执行：

```powershell
.\.venv-win\Scripts\python.exe .\main.py
```

如果需要重新生成可直接双击的 Windows 程序，运行任务 `Build: Windows EXE`。输出位置：

```text
dist\R730xdFanConsole-AllInOne-v0.4.1.exe
```

也可以直接执行：

```bash
bash scripts/setup-windows-from-wsl.sh
bash scripts/run-windows-from-wsl.sh
```

## Windows 直接运行

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup_windows.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\run_windows.ps1
```

打包单文件 EXE：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build_windows.ps1
```

## 一体版自动依赖安装

> 面向使用者的完整操作说明（连接、调速、传感器、故障排查、卸载）见
> [docs/DESKTOP-USAGE.md](docs/DESKTOP-USAGE.md)。本节只讲依赖是怎么装上的。

`R730xdFanConsole-AllInOne-v0.4.1.exe` 本身就是完整调速程序，并内嵌 Dell 官方签名的
`BMC.msi`：

1. 每次启动先检测 `ipmitool.exe`。
2. 已安装时直接进入调速 GUI，不请求管理员权限。
3. 未安装时显示首次运行进度窗口，触发一次 Windows 管理员权限请求并静默安装。
4. 安装成功后自动进入同一个调速 GUI，无需再运行第二个程序。

自动安装日志位于：

```text
C:\ProgramData\R730xdFanConsole-<随机标识>\install-bmc.log
```

该目录只在缺少工具并执行自动安装时创建；安装载荷会先校验 SHA-256，再由提升后的
进程复制到管理员专用的随机暂存目录。

源码仓库不包含 Dell 安装包。自行构建 Windows 一体版前，请从合法来源取得与脚本
预期版本一致且签名有效的 `BMC.msi`，放到 `C:\OpenManage\BMC.msi`。未确认 Dell
再分发许可前，公开 Release 只提供源码和 Docker 包，不提供内嵌该 MSI 的 EXE。

默认配置：

- iDRAC 地址：**留空**。写死一个地址在 DHCP 换址后就是错的，而界面会显示成"已配置"
  然后超时；留空则提示「需要配置」，并在连接设置里提供**扫描局域网找 iDRAC**——
  它发不含凭据的 IPMI 探测包，找到后记住 MAC 作为稳定身份（D-028）。
- 用户：`root`
- ipmitool：`D:\Program Files (x86)\Dell\SysMgt\bmc\ipmitool.exe`

密码需要在 GUI 中输入，也可通过当前进程的 `IPMI_PASSWORD` 环境变量提供；
地址同样可用 `IDRAC_HOST` 预置。

使用者文档见 [docs/DESKTOP-USAGE.md](docs/DESKTOP-USAGE.md)。

## 测试

```bash
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s webapp/tests -p 'test_*.py' -v
```

## 版本与发布

桌面版与 Web 版是两条产品线，**版本号各自独立演进**（D-013），不强行对齐：

- 桌面版单一事实来源是 `pyproject.toml` 的 `version`（`r730xd_fan/__init__.py`
  保持同步）；`build_windows.ps1` 从这里读取，产物自动带正确版本号。
- Web 版单一事实来源是 `webapp/installer/VERSION`。`install.sh`、`verify.sh`、
  `compose.offline.yaml`、`README.txt` 中的硬编码副本由 `build_openwrt_bundle.ps1`
  在打包前逐一断言一致，漂移即拒绝构建。
- 发布打 Git tag：桌面 `desktop-vX.Y.Z`，Web `web-vX.Y.Z`；发布说明必须写明产品线。
- 发布前：两套测试全绿 + `python3 scripts/verify_governance.py` 通过 +
  产物 SHA-256 记录进 `EVIDENCE.md`。
