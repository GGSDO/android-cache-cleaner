# android-cache-cleaner

[繁體中文說明](README.zh-TW.md)

Trim **every** Android app cache in one go, over USB debugging.

Some phones — notably recent Samsung models — no longer offer a
"clear all app caches" button in Settings. Clearing caches app by app
for hundreds of installed apps is miserable. This tool asks Android
itself to trim all caches at once, reports how much space came back,
and never touches app data: accounts stay signed in, settings and
downloads stay put.

## How it works

The tool drives the official Android Debug Bridge (`adb`) and runs:

```text
adb shell pm trim-caches 999G
```

`pm trim-caches` is Android's own cache-trimming command. It removes
cache files only. It is **not** `pm clear`, which would wipe app data.

Before and after trimming, the tool reads `df -h /data` so you can see
exactly how much space was freed.

## Requirements

- Python 3.11 or newer
- Android [platform-tools](https://developer.android.com/tools/releases/platform-tools)
  (`adb`) on your computer
- A USB cable, and USB debugging enabled on the phone
  (Settings → Developer options → USB debugging)

## Usage

Preview only — report storage, change nothing:

```bash
python -m cachetrim --dry-run
```

Trim all caches (asks for confirmation first):

```bash
python -m cachetrim
```

Traditional Chinese interface, no confirmation prompt:

```bash
python -m cachetrim --lang zh-TW --yes
```

Several phones connected? Pick one by serial:

```bash
python -m cachetrim --serial R5CX123456A
```

adb not on your `PATH`? Point at it directly:

```bash
python -m cachetrim --adb "C:\platform-tools\adb.exe"
```

On Windows you can also double-click `一鍵清快取.bat`, which launches
the Traditional Chinese interface.

## Install

```bash
pip install .
cachetrim --dry-run
```

Or run it straight from a checkout without installing:

```bash
PYTHONPATH=src python -m cachetrim --dry-run
```

## Safety

- Cache only. App data, accounts, photos and downloads are untouched.
- Confirmation prompt before anything is trimmed (`--yes` skips it).
- `--dry-run` never trims.
- Apps may open a little slower the first time afterwards while their
  caches rebuild. That is normal.
- Turn USB debugging off again when you are done.

## Development

```bash
python -m unittest discover -s tests -v
```

The test suite uses a fake adb runner, so no phone is needed.

## License

[MIT](LICENSE)
