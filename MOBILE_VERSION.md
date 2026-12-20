# 手機版完成摘要

## 目前狀態

| 項目 | 狀態 |
|---|---|
| Android 原始碼 | 完成 |
| 純 Pillow EXIF 核心 | 完成，Pillow 9.5 測試通過 |
| 批次輸出 | 完成 |
| 即時預覽 | 完成 |
| 三語介面 | 完成（繁中／英文／簡中） |
| Android MediaStore 相簿輸出 | 完成 |
| App 圖示與啟動畫面 | 完成 |
| GitHub Actions APK 建置 | 已加入 |
| Windows 桌面預覽與端到端輸出 | 已驗證 |
| Android 實機 | 待 Actions 產物／實機驗收 |
| iOS 打包 | 尚不屬於本專案 CI 範圍 |

![Mobile app icon](mobile/assets/icon.png)

## 已完成內容

- 將 `mobile/main.py` 從不可用的骨架改為完整 KivyMD 流程。
- 新增 `mobile/exif_frame.py`，以 Pillow 讀取 EXIF 並繪製相框，移除手機版
  對 `pyexiv2` 的原生依賴。
- 新增 `mobile/android_gallery.py`，Android 10 以上透過 MediaStore 存到
  `Pictures/EXIFframe`。
- 打包 10 個品牌 Logo、Saira 字型與 Noto Sans TC 中文字型。
- 修正輸出路徑、檔名後綴、預覽、批次處理、重複選圖與 Android 權限流程。
- 加入背景執行緒、處理進度、完成/錯誤對話框，避免 UI 凍結。
- 補上核心單元測試與 GitHub Actions 工作流程。
- 加入 Buildozer 1.6 preview build-tools 問題的 API 34 SDK 預安裝修正。
- APK 首版聚焦 `arm64-v8a`，避開 Python 3.14 在舊 32-bit API 的相容性問題。
- 固定 Buildozer／Cython／Kivy／Pillow／python-for-android 建置鏈，避開
  Buildozer 1.6 與 Python 3.14 的 Cython 相容性問題。
- 產生 512×512 App 圖示與 1080×1920 啟動畫面。

## 版本定位

手機版處理尺寸上限為 4096 px 長邊，適合在手機上快速輸出社群分享照片。
桌面版仍保留完整解析度與 `pyexiv2` 的 Nikon 鏡頭資料庫能力。

## 建置成果取得方式

推送後，GitHub Actions 的 **Android APK** 工作流程會執行 Buildozer。完成後在
該次執行頁面下載 `EXIF-Frame-Maker-Android` artifact。

若 Actions 尚未完成，請勿宣稱已有 APK；以最新 workflow 結果為準。

## 下一步

1. 下載 Actions 產生的 debug APK。
2. 在 Android 10 以上與 Android 7–9 各找一台 64 位元實機測試。
3. 驗證照片權限、相簿輸出、大量照片與不同廠牌 EXIF。
4. 若要上架，建立 release keystore、簽署 release build，並依商店要求設定
   target SDK 與隱私聲明。
