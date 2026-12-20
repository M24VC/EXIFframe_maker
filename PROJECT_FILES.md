# EXIF Frame Maker - Project Files

## Desktop (Windows)

- `EXIFFrame.exe` - standalone Windows executable
- `mainApp.py` - CustomTkinter UI
- `EXIFframe.py` - desktop EXIF and watermark pipeline
- `nikon_lens.py` - Nikon lens database
- `lang.py` - desktop translations
- `logo/` - camera-brand logos
- `Saira_Semi_Condensed/` - frame typography
- `build.spec`, `build.bat` - PyInstaller configuration
- `requirements.txt` - desktop dependencies

## Mobile (Android)

- `mobile/main.py` - KivyMD interface
- `mobile/exif_frame.py` - pure-Pillow renderer and EXIF parser
- `mobile/android_gallery.py` - MediaStore/legacy gallery export
- `mobile/buildozer.spec` - Android package configuration
- `mobile/assets/icon.png` - app icon
- `mobile/assets/presplash.png` - launch screen
- `mobile/assets/logo/` - logos bundled into the APK
- `mobile/assets/fonts/` - Saira and Noto Sans TC fonts
- `mobile/tests/` - desktop-runnable rendering tests
- `mobile/tools/make_assets.py` - regenerates icon and splash screen
- `mobile/tools/prepare_android_sdk.sh` - installs stable Android API 34 tools
- `mobile/README.md` - mobile usage and build documentation

## Automation

- `.github/workflows/android-build.yml` - Buildozer debug APK artifact
- `.github/workflows/mobile-core-tests.yml` - Pillow rendering tests

## Documentation

- `README.md` - project overview and changelog
- `MOBILE_VERSION.md` - mobile completion summary
- `mobile/QUICKSTART.md` - short setup guide
- `mobile/DEVELOPMENT_GUIDE.md` - architecture and troubleshooting
- `BUILD_REPORT.md` - desktop executable build report
- `REFACTORING.md` - desktop refactoring notes

## Distribution

### Windows

Distribute `EXIFFrame.exe`, `README.md`, `logo/`, and
`Saira_Semi_Condensed/`.

### Android

Use the `EXIF-Frame-Maker-Android` artifact from the latest successful
**Android APK** GitHub Actions run. The artifact is a debug APK for testing, not
a store-signed release.
