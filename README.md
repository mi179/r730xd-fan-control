# R730xd Thermal Control Console

**English** | [简体中文](README.zh.md)

An iDRAC fan-control GUI for the Dell PowerEdge R730xd. The desktop build and the mobile web build share one
design language: **a near-black monochrome UI where color is used only for alarms** — amber = warning, red = critical,
no saturated colors anywhere else (D-014). Anomalous sensors pin to a top banner and take zero space when all is well.

## Safety design

- The Windows desktop build keeps the password in the current GUI process's memory only; it is never written to project files.
- Invocations use `ipmitool -E`, so the password never appears in process arguments or logs.
- Setting a fixed speed requires first clearing the safety interlock and successfully disabling automatic thermal control.
- "Restore automatic thermal control" is always available.
- All commands run on background threads, so the UI never freezes.
- `SENSORS` uses the read-only command `sdr elist all` and shows temperatures, fan RPM,
  power draw, voltages, and other SDR states in a separate scrolling window; the long raw output never floods the main log.
- The left control column supports mouse-wheel scrolling, so every button stays reachable even at a reduced window height.

> Pinning fans to a low speed weakens the server's automatic protection. Keep monitoring CPU, memory, and disk temperatures.

## WRT mobile web build

`webapp/` is a standalone OpenWrt Docker edition: visitors can view temperatures, power draw, fan RPM,
per-sensor detail readings, and trends (5 min / 1 h / 6 h / 24 h) without a password; only speed changes and
management operations require the same iDRAC credentials. Telemetry history is stored in SQLite and survives
container restarts (D-015). Deployment, security boundaries, Docker secrets, and rollback are covered in
[webapp/README.md](webapp/README.md).

### Offline Docker one-click install

Download the following from [GitHub Releases](https://github.com/mi179/r730xd-fan-control/releases) into the same directory:

- `R730xdFan-Web-Docker-v<version>.tar.gz`
- `R730xdFan-Web-Docker-v<version>.tar.gz.sha256`
- `Install-R730xdFan-Web.ps1`

> **The only public release at the moment is `web-v0.3.1`.** The repository code and `webapp/installer/VERSION`
> are already at v0.4.1, but the v0.4.0 / v0.4.1 offline bundles exist only as local build artifacts (hashes in
> `EVIDENCE.md`, entries E-030 / E-033) and have not been published yet (T-018). To use the latest version, build
> it yourself per the "Versioning and releases" section.

Then run in Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\Install-R730xdFan-Web.ps1
```

The installer verifies SHA-256, loads the prebuilt `linux/amd64` image, configures a dedicated OpenWrt
firewall zone, and waits for the container to become healthy. A first install collects the physical NIC MAC and
prompts for the iDRAC password with masked input; upgrades keep the existing password by default. Neither
installation nor verification issues any fan-speed commands.

## VS Code + WSL development

This project follows a "develop in WSL, run the GUI on Windows" workflow: code, tests, and Git happen in Ubuntu WSL,
while the CustomTkinter GUI launches through Windows Python and calls Dell's Windows `ipmitool.exe` directly.

From an Ubuntu terminal:

```bash
cd /mnt/c/path/to/r730xd_fan
code .
```

Once VS Code is open, use `Terminal -> Run Task` for:

1. `Setup: Windows GUI venv`
2. `Tests: WSL`
3. `Run: Windows GUI`

If you only want to run the Python source without packaging, pick option 3. You can also run from Windows PowerShell:

```powershell
.\.venv-win\Scripts\python.exe .\main.py
```

To regenerate a double-clickable Windows program, run the task `Build: Windows EXE`. Output path:

```text
dist\R730xdFanConsole-AllInOne-v0.4.1.exe
```

Or directly:

```bash
bash scripts/setup-windows-from-wsl.sh
bash scripts/run-windows-from-wsl.sh
```

## Running on Windows directly

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup_windows.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\run_windows.ps1
```

Build a single-file EXE:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build_windows.ps1
```

## All-in-one automatic dependency install

> For the full end-user guide (connecting, changing speeds, sensors, troubleshooting, uninstalling), see
> [docs/DESKTOP-USAGE.md](docs/DESKTOP-USAGE.md). This section only explains how dependencies get installed.

`R730xdFanConsole-AllInOne-v0.4.1.exe` is itself the complete fan-control program and embeds Dell's officially
signed `BMC.msi`:

1. On each launch it first checks for `ipmitool.exe`.
2. If already installed, it goes straight into the fan-control GUI without requesting administrator rights.
3. If missing, it shows a first-run progress window, triggers one Windows UAC prompt, and installs silently.
4. After a successful install it enters the same fan-control GUI automatically — no second program to run.

Auto-install logs live at:

```text
C:\ProgramData\R730xdFanConsole-<random id>\install-bmc.log
```

That directory is created only when the tool is missing and the auto-install runs; the install payload is verified
by SHA-256 first, then copied by the elevated process into an admin-only random staging directory.

The source repository does not include the Dell installer. Before building the Windows all-in-one yourself, obtain a
`BMC.msi` from a legitimate source that matches the version the scripts expect and carries a valid signature, and place
it at `C:\OpenManage\BMC.msi`. Until Dell's redistribution terms are confirmed, public releases ship source and Docker
bundles only — no EXE with the embedded MSI.

Default configuration:

- iDRAC address: **left blank**. A hard-coded address becomes wrong as soon as DHCP moves it, and the UI would show
  "configured" and then time out; leaving it blank surfaces "configuration required" instead, and the connection
  settings offer a **LAN scan for the iDRAC** — it sends credential-free IPMI probes and, once found, remembers the
  MAC as a stable identity (D-028).
- User: `root`
- ipmitool: `D:\Program Files (x86)\Dell\SysMgt\bmc\ipmitool.exe`

The password is entered in the GUI, or provided to the current process via the `IPMI_PASSWORD` environment variable;
the address can likewise be preset with `IDRAC_HOST`.

End-user documentation: [docs/DESKTOP-USAGE.md](docs/DESKTOP-USAGE.md).

## Tests

```bash
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s webapp/tests -p 'test_*.py' -v
```

## Versioning and releases

The desktop and web builds are two product lines with **independently evolving version numbers** (D-013) — no forced alignment:

- The desktop line's single source of truth is `version` in `pyproject.toml` (kept in sync with
  `r730xd_fan/__init__.py`); `build_windows.ps1` reads it, so artifacts automatically carry the right version.
- The web line's single source of truth is `webapp/installer/VERSION`. The hard-coded copies in `install.sh`,
  `verify.sh`, `compose.offline.yaml`, and `README.txt` are asserted for consistency one by one by
  `build_openwrt_bundle.ps1` before packaging — any drift fails the build.
- Releases are Git tags: `desktop-vX.Y.Z` for desktop, `web-vX.Y.Z` for web; release notes must state the product line.
- Before releasing: both test suites green + `python3 scripts/verify_governance.py` passing +
  artifact SHA-256 recorded in `EVIDENCE.md`.
