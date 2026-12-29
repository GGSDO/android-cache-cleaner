"""Command-line interface for android-cache-cleaner (cachetrim)."""

from __future__ import annotations

import argparse
import sys

from . import __version__
from .adb import Adb, AdbError, find_adb, format_size, parse_size

MESSAGES = {
    "en": {
        "connected": "Connected: {label}",
        "before": "Storage before: {available} free of {size} ({use_percent} used)",
        "after": "Storage after:  {available} free of {size} ({use_percent} used)",
        "freed": "Freed approximately {amount}.",
        "dry_run": "Dry run only. No caches were trimmed.",
        "confirm": "Trim all app caches? App data and accounts are not touched. [y/N] ",
        "cancelled": "Cancelled. Nothing was changed.",
        "done": "Done. Apps may open a little slower the first time while caches rebuild.",
        "reminder": "Tip: turn USB debugging off again when you are finished.",
    },
    "zh-TW": {
        "connected": "已連上：{label}",
        "before": "清理前空間：總容量 {size}，可用 {available}（已用 {use_percent}）",
        "after": "清理後空間：總容量 {size}，可用 {available}（已用 {use_percent}）",
        "freed": "大約釋放了 {amount}。",
        "dry_run": "這是預覽模式，沒有真的清理任何快取。",
        "confirm": "確定要清掉全部 App 快取嗎？App 資料和帳號都不會動到。[y/N] ",
        "cancelled": "已取消，什麼都沒改。",
        "done": "完成。App 第一次開啟會慢一點，因為要重建快取，正常現象。",
        "reminder": "提醒：用完記得回手機把「USB 偵錯」關掉。",
    },
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cachetrim",
        description=(
            "Trim every Android app cache in one go over USB debugging. "
            "Cache only: app data and signed-in accounts are never touched."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--adb", help="Full path to the adb executable.")
    parser.add_argument("--serial", help="Device serial, when several phones are connected.")
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Report storage only; do not trim any caches.",
    )
    parser.add_argument(
        "--yes", action="store_true", help="Skip the confirmation prompt."
    )
    parser.add_argument(
        "--lang", choices=sorted(MESSAGES), default="en",
        help="Interface language (default: en).",
    )
    return parser


def main(argv=None, runner=None, input_fn=input, out=print) -> int:
    args = build_parser().parse_args(argv)
    text = MESSAGES[args.lang]
    try:
        adb = Adb(find_adb(args.adb), serial=args.serial, runner=runner)
        adb.ensure_device()
        out(text["connected"].format(label=adb.device_label()))
        before = adb.storage()
        out(text["before"].format(
            available=before.available, size=before.size,
            use_percent=before.use_percent,
        ))
        if args.dry_run:
            out(text["dry_run"])
            return 0
        if not args.yes:
            answer = input_fn(text["confirm"]).strip().lower()
            if answer not in ("y", "yes"):
                out(text["cancelled"])
                return 0
        adb.trim_caches()
        after = adb.storage()
        out(text["after"].format(
            available=after.available, size=after.size,
            use_percent=after.use_percent,
        ))
        try:
            freed = parse_size(after.available) - parse_size(before.available)
        except ValueError:
            freed = 0
        if freed > 0:
            out(text["freed"].format(amount=format_size(freed)))
        out(text["done"])
        out(text["reminder"])
        return 0
    except AdbError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
