"""Regression test for install.sh preflight order (T-031)."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
INSTALL_SH = REPO_ROOT / "webapp" / "installer" / "install.sh"
OPENWRT_GUARD = '[ -f /etc/openwrt_release ] || die'


@unittest.skipIf(os.name == "nt", "install.sh is POSIX sh; run this on POSIX")
class InstallerPreflightOrderTests(unittest.TestCase):
    def _run(self, script: Path, workdir: Path) -> subprocess.CompletedProcess[str]:
        bin_dir = Path(tempfile.mkdtemp(prefix="bin-", dir=workdir))
        for name in ("sh", "dirname"):
            target = shutil.which(name)
            self.assertIsNotNone(target, f"{name} not found on PATH")
            os.symlink(target, bin_dir / name)
        env = os.environ.copy()
        env["PATH"] = str(bin_dir)
        return subprocess.run(
            ["sh", str(script)],
            cwd=workdir,
            env=env,
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )

    def test_openwrt_guard_precedes_tool_checks(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            workdir = Path(temp)
            completed = self._run(INSTALL_SH, workdir)
            output = completed.stdout + completed.stderr
            self.assertNotEqual(completed.returncode, 0, output)
            self.assertIn("only supports OpenWrt/ImmortalWrt", output)
            self.assertNotIn("uci is required", output)
            self.assertNotIn("flock is required", output)

            # Negative control: a copy with the guard back after the tool loop
            # must hit a tool check first and therefore not print the guard.
            lines = INSTALL_SH.read_text(encoding="utf-8").splitlines()
            guard = next(line for line in lines if OPENWRT_GUARD in line)
            lines.remove(guard)
            loop_start = next(
                index for index, line in enumerate(lines) if line.startswith("for command_name in")
            )
            loop_end = lines.index("done", loop_start)
            lines.insert(loop_end + 1, guard)
            reversed_script = workdir / "reversed-install.sh"
            reversed_script.write_text("\n".join(lines) + "\n", encoding="utf-8")
            reversed_completed = self._run(reversed_script, workdir)
            reversed_output = reversed_completed.stdout + reversed_completed.stderr
            self.assertNotEqual(reversed_completed.returncode, 0, reversed_output)
            self.assertNotIn("only supports OpenWrt/ImmortalWrt", reversed_output)
            self.assertIn("is required", reversed_output)


if __name__ == "__main__":
    unittest.main()
