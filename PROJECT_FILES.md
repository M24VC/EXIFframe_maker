# Project Files

## Desktop Application

- `mainApp.py` - CustomTkinter interface and application workflow
- `EXIFframe.py` - EXIF extraction and frame rendering
- `lang.py` - Traditional Chinese, English, and Simplified Chinese UI strings
- `nikon_lens.py` - Nikon lens metadata lookup data
- `requirements.txt` - desktop Python dependencies

## Resources

- `logo/` - camera-brand logo images
- `Saira_Semi_Condensed/` - frame fonts and SIL Open Font License
- `screenshot.png` - desktop application screenshot

## Build and Distribution

- `build.spec` - PyInstaller configuration
- `build.bat` - Windows build helper
- `EXIFFrame.exe` - standalone Windows application
- `dist/EXIFFrame.exe` - PyInstaller output
- `build/` - PyInstaller build intermediates
- `BUILD_REPORT.md` - desktop executable build report

## Documentation

- `README.md` - project overview, usage, and changelog
- `PROJECT_FILES.md` - this file
- `REFACTORING.md` - desktop refactoring notes

## Separate Mobile Repository

The Android/Kivy mobile application is maintained in
[M24VC/EXIFframe_maker_mobile](https://github.com/M24VC/EXIFframe_maker_mobile).
Its source, tests, Buildozer configuration, and Android APK workflow are kept
there so desktop and mobile releases can be updated independently.
