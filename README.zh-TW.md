# android-cache-cleaner（一鍵清全部 App 快取）

[English README](README.md)

透過 USB 偵錯，一次清掉 Android 手機上**全部** App 的快取。

有些手機（例如近年的 Samsung）在「設定」裡已經沒有「清除全部 App
快取」的按鈕，一個一個 App 點進去清，幾百個 App 根本清不完。這個
工具讓 Android 自己一次修剪全部快取，並回報釋放了多少空間。它只清
快取，**不清 App 資料**：帳號不會登出，設定和下載的檔案都還在。

## 原理

工具呼叫官方的 Android Debug Bridge（`adb`）執行：

```text
adb shell pm trim-caches 999G
```

`pm trim-caches` 是 Android 內建的快取修剪指令，只刪快取檔。它不是
`pm clear`，不會清掉 App 資料。

清理前後工具會讀取 `df -h /data`，讓你看到實際釋放了多少空間。

## 需要準備

- Python 3.11 以上
- 電腦上有 Android
  [platform-tools](https://developer.android.com/tools/releases/platform-tools)
  （`adb`）
- USB 線，手機開啟「USB 偵錯」
  （設定 → 開發人員選項 → USB 偵錯）

## 用法

Windows 直接雙擊 `一鍵清快取.bat` 就是繁體中文介面。

先預覽、不真的清：

```bash
python -m cachetrim --lang zh-TW --dry-run
```

正式清理（會先問你確認）：

```bash
python -m cachetrim --lang zh-TW
```

同時接了好幾支手機時，用序號指定：

```bash
python -m cachetrim --lang zh-TW --serial R5CX123456A
```

`adb` 不在 PATH 裡時，直接指定完整路徑：

```bash
python -m cachetrim --lang zh-TW --adb "C:\platform-tools\adb.exe"
```

## 安裝

```bash
pip install .
cachetrim --lang zh-TW --dry-run
```

不想安裝也可以直接在專案資料夾執行：

```bash
set PYTHONPATH=src
python -m cachetrim --lang zh-TW --dry-run
```

## 安全說明

- 只清快取。App 資料、帳號、照片、下載檔案都不會動到。
- 清理前會先確認（加 `--yes` 可跳過）。
- `--dry-run` 預覽模式絕對不會真的清。
- 清完後 App 第一次開啟會慢一點，因為要重建快取，正常現象。
- 用完記得回手機把「USB 偵錯」關掉。

## 開發

```bash
python -m unittest discover -s tests -v
```

測試用假的 adb 執行器，不需要接手機。

## 授權

[MIT](LICENSE)
