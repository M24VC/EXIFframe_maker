# 開發指南

## 設計目標

手機版不直接重用桌面版的 `pyexiv2` 路徑，因為原生 Exiv2 對
python-for-android 的依賴與建置風險較高。行動版使用 Pillow 讀取常見 EXIF
欄位，保留可測試、可打包的單一處理核心。

## 模組

### `exif_frame.py`

純 Python/Pillow，不匯入 Kivy。

主要 API：

- `render_photo(source, logo, max_dimension=4096)`
  - 回傳 `RenderedPhoto(image, metadata, source_path, exif_bytes)`
  - 由呼叫端負責最後的 `close()`
- `save_photo(rendered, output_path)`
- `render_preview(source, logo, preview_path, max_dimension=1400)`
- `unique_output_path(directory, source, suffix)`
- `scan_images(directory, recursive=False)`

處理流程：

1. `ImageOps.exif_transpose()` 修正照片方向。
2. 讀取 Make、Model、曝光、光圈、ISO、日期、焦距與鏡頭。
3. 超過長邊上限的照片先以 Lanczos 縮放。
4. 在白色頁腳繪製雙欄資訊與品牌 Logo。
5. JPEG 輸出保留 EXIF，並把 Orientation 寫回 1，避免二次旋轉。

### `android_gallery.py`

只在 Android 延遲載入 `jnius`：

- Android 10/API 29+：MediaStore 寫入 `Pictures/EXIFframe`。
- Android 6–9：寫入外部儲存空間後觸發媒體掃描。

此模組在 Windows 只保留 `is_android()` 判斷，不會匯入 Android 專屬套件。

### `main.py`

UI 只處理狀態與流程：

- 圖片挑選：Android/iOS 優先使用 Plyer，桌面使用 KivyMD FileManager。
- 預覽：首張照片在背景執行緒渲染後回傳 UI。
- 輸出：背景執行緒逐張處理，使用 `Clock.schedule_once()` 更新 Kivy 元件。
- 語言：繁中、英文、簡中；共用 Noto Sans TC 字型。
- Android 成品預設進入系統相簿，不顯示無效的外部資料夾控制項。

## 依賴版本

`buildozer.spec` 固定：

```text
Kivy 2.3.1
KivyMD 1.1.1
Pillow 11.3.0
Plyer 2.1.0
Pygments
```

CI 使用 Buildozer master（固定 commit）、Cython 3.0.12 與固定
python-for-android commit。Buildozer 1.6 的 `cython<3` 限制與目前 p4a 的
Python 3.14 不相容。
Gradle 需要 Java 17；CI 透過 `JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64`
避免 runner 預設的 Java 11 被選中。

KivyMD 1.1.1 的部分元件與新版 API 不同，例如按鈕沒有 `radius` 屬性、對話框
圓角需要四個值。修改 UI 時請先用桌面測試環境實際建構元件。

## 測試

```bash
python -m pytest -q tests
```

測試不需要 Kivy，因此可在一般 CI 快速執行。Android workflow 另外會實際跑
Buildozer。若修改渲染版面，請同時執行測試並開啟桌面預覽檢查：

```bash
python main.py
```

## 更新 App 圖示與啟動畫面

```bash
python tools/make_assets.py
```

輸出：

- `assets/icon.png`
- `assets/presplash.png`

## Android 建置排查

### `ModuleNotFoundError`

檢查 `requirements` 是否缺少純 Python 套件，並確認模組沒有在頂層匯入
`android` 或 `jnius`。

### 建置卡在 Android SDK

第一次 Buildozer 建置會下載 SDK/NDK，通常需要 20 分鐘以上。Buildozer 1.6
目前會誤選 preview 版 `build-tools;38.0.0rc2`，因此專案先以
`tools/prepare_android_sdk.sh` 安裝穩定的 API 34 工具，並在 spec 設定
`android.skip_update = True`。本機與 CI 都必須在 Buildozer 前執行此腳本。
GitHub Actions 會快取 `~/.buildozer` 與 `mobile/.buildozer`，後續會快很多。

### 套件安裝後沒有照片

Android 10 以上由 MediaStore 儲存，不需要 `WRITE_EXTERNAL_STORAGE`；請確認
`android_gallery.py` 沒有退回直接寫入 `/storage/emulated/0` 的舊路徑，除非
裝置 API 小於 29。

### 中文字變成方框

確認建置時有包含：

```text
assets/fonts/NotoSansTC-Variable.ttf
```

且 `main.py` 已用 `LabelBase.register()` 註冊此字型。

## 發布流程

1. 推送變更到 `main`。
2. 等 **Mobile Core Tests** 與 **Android APK** 綠燈。
3. 從 Actions 下載 APK artifact。
4. 在實機測試挑圖、權限、預覽、批次輸出與相簿寫入。
5. 若要正式上架，再建立 release keystore 與簽署版 AAB/APK。
