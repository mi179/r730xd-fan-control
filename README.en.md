# R730xd Fan Console

[简体中文](README.md)

Fan control and temperature monitoring for a Dell PowerEdge R730xd through iDRAC (IPMI / Redfish): see temperatures, fan RPM and power draw, set a fixed fan speed when you need to, and hand control back to iDRAC's automatic mode at any time. For people running an R730xd at home or in a lab who find the fans too loud. Two forms: a Windows desktop app, and a web app you open in a browser (phone included) on your LAN. The interface is in Chinese.

![Web app (local preview with demo data, not connected to a real server): sensor alert banner at the top, then max temperature, average fan speed, live power and trend chart](docs/images/screenshot.png)

> ⚠️ **Read this first:** a fixed fan speed turns off iDRAC's automatic thermal control. Set it too low and the server can overheat. Keep watching CPU, memory and disk temperatures. When in doubt, click **恢复自动温控** (Restore automatic control; on the web app **恢复 iDRAC 自动温控**). It is not blocked by the safety interlock (on the web app you must first unlock with your iDRAC account). **Closing the app or the web page does not restore it**: your speed stays in iDRAC until you restore automatic control or the server loses power / reboots.

## Download and install

**OpenWrt routers (x86_64) have a ready-made offline package.** From [release web-v0.4.1](https://github.com/mi179/r730xd-fan-control/releases/tag/web-v0.4.1) download `R730xdFan-Web-Docker-v0.4.1.tar.gz`, its `.sha256` file and `Install-R730xdFan-Web.ps1`, then follow [webapp/README.md](webapp/README.md) (Chinese). This package was rebuilt on 2026-12-18 and includes overheat protection. It was only checked to start in a local VM; it has not been installed on a real router yet.

The desktop app and other systems have no package. Install them from source as described below.

### Supported systems

| Form | Runs on | Status |
| --- | --- | --- |
| Desktop | Windows | Partly tested: only "scan the LAN for iDRAC" was verified on real hardware; there is no real-hardware record for readings or manual fan speed |
| Desktop | macOS / Linux | No desktop version; use the web app |
| Web (Docker) | OpenWrt router (x86_64) | Tested: deployed with the repo's installer, health check and real readings passed (without overheat protection, which came later) |
| Web (Docker) | Debian / Armbian arm64 mini PC | Tested: real iDRAC readings, manual fan speed and simulated-overheat handback all passed |
| Web (Docker) | Plain x86_64 Linux | Only the image build was verified; not run against a real iDRAC |
| Web (Docker) | Docker Desktop on Mac / Windows | Not tested; per the docs, finding iDRAC by MAC will not work there |
| Hardware | Dell servers other than R730xd (iDRAC8) | Not tested |

### Before you start

- The iDRAC port and the machine running this tool are on the same LAN.
- **IPMI over LAN** is enabled in iDRAC (iDRAC Settings → Network → IPMI Settings).
- An iDRAC account with enough rights (usually `root`).
- Your iDRAC's address and NIC MAC. **Addresses in the example config and script defaults are examples only. Change them to your own iDRAC address and MAC.**

### Desktop (Windows, from source)

Needs Python 3.10+ on Windows and Dell's BMC tools (which provide `ipmitool.exe`; running from source does not install them for you). In PowerShell at the repository root:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup_windows.ps1   # creates .venv-win and installs dependencies
powershell -ExecutionPolicy Bypass -File .\scripts\run_windows.ps1     # starts the app
```

To build a single-file EXE use `scripts\build_windows.ps1`. It needs a Dell-signed `BMC.msi` from a legitimate source at the location the script expects, or it stops with an error. Usage guide: [desktop usage](docs/DESKTOP-USAGE.md) (Chinese).

### Web app (Docker)

The image is not on a public registry; build it yourself from the repository root. The command below is for plain Linux; Debian / Armbian arm64 uses a different image tag, so build with the command in its own guide.

```bash
docker build -f webapp/Dockerfile -t r730xd-fan-web:0.4.1 .
```

Then follow the guide for your host (all in Chinese):

- **Plain Linux host / NAS / VM:** [Docker on generic Linux](docs/DOCKER-GENERIC.md). Watch out: the default `IDRAC_ARP_INTERFACE` is OpenWrt-specific; on plain Linux set it in `.env` to your real NIC name (e.g. `enp3s0`). Leaving it empty falls back to the OpenWrt value and discovery silently fails. Compose also expects an external Docker network named `r730xd-fan-control`; create it first with the command in [webapp/README.md](webapp/README.md).
- **Debian / Armbian arm64 mini PC:** [Debian / Armbian deployment](webapp/deploy/debian/README.md).
- **OpenWrt router:** [webapp/README.md](webapp/README.md). The installer only runs on OpenWrt and sets up a separate firewall zone. The one-command deploy from Windows, `scripts/deploy_wrt.ps1`, targets an example address by default; pass `-WrtHost <router address>`. That one-command script has only been checked statically, not run end to end on real hardware.

Then open `http://<host address>:8088` (change the port with `WEB_PORT` in `.env`).

## Features

**Both versions**

- Temperatures, fan RPM, power and other sensor readings; color appears only when iDRAC itself reports a problem
- Manual speed requires **releasing the safety interlock** and taking over the fans first; range 5–100%
- "Restore automatic control" ignores the interlock (the web app still requires signing in first)
- Full read-only sensor scan (`ipmitool sdr elist all`)
- Identifies iDRAC by MAC, so it can find it again after a DHCP address change; discovery probes carry no password

**Desktop**

- Password lives only in process memory, never written to a file, and is not passed on the `ipmitool` command line
- "Scan the LAN for iDRAC" fills in the address
- No trend chart, current readings only

**Web**

- Readings, sensor details and trends (5 min / 1 h / 6 h / 24 h) are visible without logging in, phone-friendly
- Fan control and connection settings unlock with the iDRAC username and password; there is no separate web password
- Trend history is stored in SQLite, survives container restarts, kept 30 days by default
- **Overheat protection:** if any CPU is above 75 °C for 2 consecutive samples (defaults, configurable via `OVERTEMP_CPU_LIMIT_C` / `OVERTEMP_SAMPLES` in `.env`), fans go back to iDRAC automatic control and manual speed is locked until you click **我已检查，允许再次手动** (I've checked, allow manual again) on the page. The lock survives container restarts. Tested on real hardware with simulated high temperatures, never with a real overheat. The desktop app has no overheat protection.

## FAQ

**How do I give the fans back to automatic control?**
Desktop: click 恢复自动温控. Web: unlock, then click 恢复 iDRAC 自动温控. If you are not sure which mode it is in (after a restart the app shows "unknown"), click restore once to get to a known state.

**What should I do before upgrading or restarting the web app?**
Restore automatic control first. Replacing the container does not change the real fan mode, and the app shows "unknown" after a restart.

**Is the web login safe?**
By default it is plain HTTP on the LAN, so your iDRAC password crosses the LAN in clear text when you log in. Use it only on a trusted network. For anything else, set up the HTTPS reverse proxy and iDRAC certificate pinning in [webapp/README.md](webapp/README.md) first. Do not expose it to the internet.

**Stuck on "needs configuration" or timing out?**
Usually iDRAC changed address, or IPMI over LAN is off. Desktop: use "scan the LAN for iDRAC". Web: check `IDRAC_MAC` and the network range in `.env`.

**Full scan only returns partial results?**
On some iDRAC8 firmware, `ipmitool` crashes partway through the full sensor list; the app keeps what it read and marks it as partial. Do not keep refreshing, or you may temporarily use up iDRAC's sessions.

## Development notes

- Tests (install dependencies in a virtual environment first; desktop tests need Windows / Linux): `python3 -m unittest discover -s tests -v`, `python3 -m unittest discover -s webapp/tests -p 'test_*.py' -v`; governance check: `python3 scripts/verify_governance.py`
- [Live-hardware scripts and local preview](tools/live/README.md)
- Status [STATUS.md](STATUS.md) · Evidence [EVIDENCE.md](EVIDENCE.md) · Decisions [DECISIONS.md](DECISIONS.md) · Tasks [TASKS.md](TASKS.md) · Plan [PLAN.md](PLAN.md) · Spec [SPEC.md](SPEC.md) · Audit [AUDIT-FINDINGS.md](AUDIT-FINDINGS.md) · Handoff [HANDOFF.md](HANDOFF.md)
- License: [MIT](LICENSE)
