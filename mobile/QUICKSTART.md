# 快速開始

## 直接取得 Android APK

1. 進入 GitHub 專案的 **Actions**。
2. 選擇最新的 **Android APK**。
3. 下載 **EXIF-Frame-Maker-Android** 建置產物。
4. 解壓縮後安裝 `.apk`。

APK 目前支援 Android 7.0 以上、64 位元 `arm64-v8a` 裝置。Android 10
以上會把成品存到「圖片 / EXIFframe」。第一次使用時，系統可能會詢問照片權限。

## 在 Windows 測試介面

```powershell
cd D:\AI\EXIFframe_maker\mobile
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Windows 上可在介面中指定輸出資料夾；Android 版直接輸出到相簿。

## 執行測試

```powershell
pip install -r requirements-dev.txt
python -m pytest -q tests
```

## 本機打包 Android

建議使用 WSL2 Ubuntu：

```bash
sudo apt update
sudo apt install -y git zip unzip openjdk-17-jdk autoconf automake libtool \
  pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 \
  cmake libffi-dev libssl-dev python3-pip
python3 -m pip install "git+https://github.com/kivy/buildozer.git" "cython==3.0.12"
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
cd /mnt/d/AI/EXIFframe_maker/mobile
bash tools/prepare_android_sdk.sh
buildozer -v android debug
```

APK 會輸出到 `mobile/bin/`。若 Windows 本機環境不完整，直接使用 GitHub
Actions 的建置結果即可。

## 常見問題

**一開啟就沒有 Logo**

確認 `mobile/assets/logo/` 已隨程式打包；不要在封裝後才外掛 Logo。

**大量照片處理很慢**

手機版會把長邊限制在 4096 px，並在背景執行緒處理。一次加入 100 張以上時
請分批操作，避免裝置記憶體不足。

**成品在哪裡？**

- Android：系統相簿的 `Pictures/EXIFframe`
- Windows：介面中選定的輸出資料夾
- iOS（未經 CI 驗證）：應用程式資料夾內的 `EXIFframe_output`
