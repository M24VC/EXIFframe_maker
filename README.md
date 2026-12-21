# EXIF Frame Maker - Desktop

Turn camera EXIF data into a clean, shareable photo frame.

![Desktop screenshot](screenshot.png)

The Android mobile application is developed separately in
[M24VC/EXIFframe_maker_mobile](https://github.com/M24VC/EXIFframe_maker_mobile).

## Desktop version (Windows)

1. Click **Browse Image** and select one or more photos.
2. Choose a camera-brand logo.
3. Select an output folder and filename suffix.
4. Click **Run** to create the framed photos.

The standalone Windows build is available as `EXIFFrame.exe`.

## Run from source

Python 3.10 is recommended.

```bash
pip install -r requirements.txt
python mainApp.py
```

## Rebuild the Windows executable

```bash
pip install -r requirements.txt
pyinstaller build.spec
```

`build.bat` is also available on Windows and copies the rebuilt executable to
the repository root after PyInstaller finishes.

## Project layout

| Path | Purpose |
|---|---|
| `mainApp.py`, `EXIFframe.py` | Desktop CustomTkinter UI and image/EXIF core |
| `lang.py` | Traditional Chinese, English, and Simplified Chinese UI text |
| `nikon_lens.py` | Nikon lens metadata lookup data |
| `logo/` | Camera-brand logo images |
| `Saira_Semi_Condensed/` | Frame typography and font license |
| `build.spec`, `build.bat` | Reproducible PyInstaller build configuration |
| `EXIFFrame.exe` | Standalone Windows executable |

## Customize logos

Add or remove PNG files in `logo/`. The filename without `.png` appears in the
desktop logo selector.

## Requirements

- Windows 10/11
- Python 3.10 when running or building from source
- `Pillow`, `pyexiv2`, `customtkinter`, and `pyinstaller` (see `requirements.txt`)

## Changelog

### 2026-12-21 - Split desktop and mobile repositories

- Moved the Android/Kivy application to its own repository with its original
  mobile commit history preserved.
- Kept desktop source, resources, build files, and documentation in this
  repository.

### 2026-03-01 - Desktop update

- Added Traditional Chinese, English, and Simplified Chinese UI.
- Fixed EXIF reader resource leaks and cross-platform path handling.
- Improved preview sizing and error handling.
- Added a reproducible PyInstaller build.
