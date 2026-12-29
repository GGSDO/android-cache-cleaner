# Changelog

## 1.0.0

- Trim all Android app caches in one go via `adb shell pm trim-caches`.
- Storage report before and after trimming, with freed-space estimate.
- `--dry-run` preview mode and a confirmation prompt by default.
- English and Traditional Chinese (`--lang zh-TW`) interfaces.
- Automatic adb discovery, `--adb` override, and `--serial` device
  selection for multi-phone setups.
- Windows double-click launcher (`一鍵清快取.bat`).
