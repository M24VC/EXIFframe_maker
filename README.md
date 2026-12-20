# EXIF Frame Maker

Turn camera EXIF data into a clean, shareable photo frame.

## Desktop version (Windows)

![Desktop screenshot](screenshot.png)

1. Click **Browse Image** and select one or more photos.
2. Choose a camera-brand logo.
3. Select an output folder and filename suffix.
4. Click **Run** to create the framed photos.

The standalone Windows build is available as `EXIFFrame.exe`. To rebuild it:

```bash
pip install -r requirements.txt
pyinstaller build.spec
```

## Mobile version (Android)

![Mobile app icon](mobile/assets/icon.png)

The mobile app is a Kivy/KivyMD implementation with the same visual idea and a
new pure-Pillow rendering core:

- Live framed preview.
- Batch selection and configurable filename suffix.
- Ten bundled camera-brand logos.
- Traditional Chinese, English, and Simplified Chinese UI.
- Android gallery export to `Pictures/EXIFframe`.
- Background processing and progress feedback.
- Max 4096 px long edge for predictable phone memory usage.

See [`mobile/README.md`](mobile/README.md) for installation, testing, and APK
instructions.

### Get the Android APK

Open the **Actions** tab and select the latest **Android APK** workflow run. The
debug APK is published as the `EXIF-Frame-Maker-Android` artifact. CI builds it
with Buildozer whenever files under `mobile/` change.

### Test the mobile rendering core

```bash
pip install -r mobile/requirements-dev.txt
python -m pytest -q mobile/tests
```

## Project layout

| Path | Purpose |
|---|---|
| `mainApp.py`, `EXIFframe.py` | Desktop CustomTkinter UI and core |
| `mobile/` | Android/Kivy mobile app |
| `logo/` | Desktop and mobile camera logos |
| `Saira_Semi_Condensed/` | Frame typography |
| `mobile/assets/fonts/` | Mobile UI/frame fonts and licenses |
| `.github/workflows/` | Core tests and Android APK automation |

## Changelog

### 2026-12-20 - Mobile completion

- Replaced the unfinished mobile proof of concept with a working KivyMD flow.
- Added a testable, pure-Pillow EXIF renderer shared by preview and export.
- Added Android MediaStore gallery saving and modern permission handling.
- Bundled logos, fonts, icon, splash screen, and three-language UI.
- Fixed output suffix handling, folder selection, preview, and batch processing.
- Added five rendering tests and an automated Android APK workflow.

### 2026-03-01 - Desktop update

- Added Traditional Chinese, English, and Simplified Chinese UI.
- Fixed EXIF reader resource leaks and cross-platform path handling.
- Improved preview sizing and error handling.
- Added a reproducible PyInstaller build.

## Customize desktop logos

Add or remove PNG files in `logo/`. The filename without `.png` appears in the
desktop logo selector. Mobile logos are bundled from `mobile/assets/logo/`; copy
a new logo there and rebuild the APK to include it.

## Requirements

- Desktop: Windows 10/11; Python 3.10 when building from source.
- Mobile development: Python 3.10, Kivy 2.3.1, KivyMD 1.1.1, Pillow 11.3.
- Android packaging: Buildozer on Linux/WSL2, or the included GitHub workflow.
