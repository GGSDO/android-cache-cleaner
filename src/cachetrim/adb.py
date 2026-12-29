"""Thin, testable wrapper around the Android Debug Bridge (adb)."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from dataclasses import dataclass


class AdbError(RuntimeError):
    """Raised when adb is missing or a command fails."""


@dataclass
class StorageInfo:
    filesystem: str
    size: str
    used: str
    available: str
    use_percent: str
    mount: str


_SIZE_RE = re.compile(r"^([\d.]+)\s*([KMGT]?)$", re.IGNORECASE)
_MULTIPLIERS = {"": 1, "K": 1024, "M": 1024**2, "G": 1024**3, "T": 1024**4}


def parse_size(value: str) -> int:
    """Convert a human-readable size such as ``12G`` or ``3.4M`` to bytes."""
    match = _SIZE_RE.match(value.strip())
    if not match:
        raise ValueError(f"Unrecognised size: {value!r}")
    number, suffix = match.groups()
    return int(float(number) * _MULTIPLIERS[suffix.upper()])


def format_size(num_bytes: int) -> str:
    """Format bytes as a short human-readable string."""
    value = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(value) < 1024 or unit == "TB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{value:.1f} TB"  # pragma: no cover


def parse_df(output: str) -> StorageInfo:
    """Parse ``df -h /data`` output into a :class:`StorageInfo`."""
    lines = [line.split() for line in output.strip().splitlines() if line.strip()]
    # Drop the header row when present.
    if lines and lines[0] and lines[0][0].lower() == "filesystem":
        lines = lines[1:]
    if not lines:
        raise AdbError("adb returned no storage information.")
    fields = lines[-1]
    if len(fields) < 6:
        raise AdbError(f"Unexpected df output: {output!r}")
    filesystem, size, used, available, use_percent, mount = fields[:6]
    return StorageInfo(filesystem, size, used, available, use_percent, mount)


def find_adb(explicit: str | None = None) -> str:
    """Locate the adb executable, or raise :class:`AdbError`."""
    candidates = []
    if explicit:
        candidates.append(explicit)
    env_path = os.environ.get("ADB_PATH")
    if env_path:
        candidates.append(env_path)
    on_path = shutil.which("adb") or shutil.which("adb.exe")
    if on_path:
        candidates.append(on_path)
    home = os.path.expanduser("~")
    for folder in ("platform-tools", os.path.join("Desktop", "platform-tools"),
                   os.path.join("Downloads", "platform-tools")):
        candidates.append(os.path.join(home, folder, "adb.exe"))
        candidates.append(os.path.join(home, folder, "adb"))
    candidates.extend([r"C:\platform-tools\adb.exe", r"C:\adb\adb.exe"])
    for candidate in candidates:
        if candidate and os.path.isfile(candidate):
            return candidate
    raise AdbError(
        "Could not find adb. Install Android platform-tools from "
        "https://developer.android.com/tools/releases/platform-tools "
        "or pass --adb with the full path to adb."
    )


class Adb:
    """Runs adb commands against one device."""

    def __init__(self, adb_path: str, serial: str | None = None, runner=None):
        self.adb_path = adb_path
        self.serial = serial
        self._runner = runner or subprocess.run

    def _command(self, args: list[str]) -> list[str]:
        command = [self.adb_path]
        if self.serial:
            command += ["-s", self.serial]
        return command + args

    def run(self, args: list[str]) -> str:
        result = self._runner(
            self._command(args), capture_output=True, text=True, timeout=120
        )
        if result.returncode != 0:
            detail = (result.stderr or result.stdout or "").strip()
            raise AdbError(f"adb {' '.join(args)} failed: {detail}")
        return result.stdout

    def shell(self, args: list[str]) -> str:
        return self.run(["shell"] + args)

    def ensure_device(self) -> None:
        state = self.run(["get-state"]).strip()
        if state != "device":
            raise AdbError(
                f"Device is not ready (state: {state or 'unknown'}). "
                "Connect the phone by USB, unlock it, enable USB debugging, "
                "and accept the authorisation prompt on the phone."
            )

    def device_label(self) -> str:
        manufacturer = self.shell(["getprop", "ro.product.manufacturer"]).strip()
        model = self.shell(["getprop", "ro.product.model"]).strip()
        return " ".join(part for part in (manufacturer, model) if part) or "Android device"

    def storage(self) -> StorageInfo:
        return parse_df(self.shell(["df", "-h", "/data"]))

    def trim_caches(self, desired_free_space: str = "999G") -> str:
        """Ask Android to trim app caches.

        ``pm trim-caches`` only removes cache files. It never clears app
        data, so accounts stay signed in.
        """
        return self.shell(["pm", "trim-caches", desired_free_space])
