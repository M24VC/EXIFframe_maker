# EXIF Frame Maker - Mobile

![EXIF Frame Maker icon](assets/icon.png)

A Kivy/KivyMD photo-framing app for Android, with a desktop test mode. It reads
camera EXIF metadata and renders a clean footer containing focal length, ISO,
aperture, shutter speed, date, camera body, lens, and a selected brand logo.

## Features

- Pure-Pillow EXIF reader: no `pyexiv2` native dependency on Android.
- JPEG, JPG, and PNG input.
- Batch selection, duplicate filtering, and a configurable filename suffix.
- Live framed preview using the first selected photo.
- 10 bundled camera-brand logos.
- Traditional Chinese, English, and Simplified Chinese UI.
- Background processing with progress feedback.
- Android 10+ saves directly to `Pictures/EXIFframe` through MediaStore.
- Output compression capped at a 4096 px long edge to avoid mobile memory spikes.
- Non-destructive filenames with collision handling on desktop/iOS destinations.

## Get the Android APK

The repository includes an Android APK workflow. After code is pushed to `main`:

1. Open the repository's **Actions** tab.
2. Open the latest **Android APK** workflow run.
3. Download the **EXIF-Frame-Maker-Android** artifact.
4. Extract and install the debug APK on a device.

The workflow runs automatically when files under `mobile/` change. It can also
be started manually with **Run workflow**.

## Run on a desktop for development

Python 3.10 is recommended.

```bash
cd mobile
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python main.py
```

On desktop, use **Output folder** to choose where generated photos are written.
On Android, output is stored in the system gallery under `Pictures/EXIFframe`.

## Test the rendering core

```bash
pip install -r requirements-dev.txt
pytest -q tests
```

The five tests cover EXIF parsing, frame rendering, downscaling limits, preview
generation, filename sanitization/collisions, and image scanning. GitHub Actions
runs them against both the minimum supported Pillow and the Android build version.

## Build locally with Buildozer

Buildozer requires Linux or WSL2. The GitHub workflow is the easiest supported
route on Windows. The workflow uses the system `ant` package so Buildozer does
not need to download the retired Apache Ant archive.

```bash
cd mobile
python -m pip install "git+https://github.com/kivy/buildozer.git" "cython==3.0.12"
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
bash tools/prepare_android_sdk.sh
buildozer -v android debug
```

The APK is written to `mobile/bin/`.

## Project layout

| Path | Purpose |
|---|---|
| `main.py` | KivyMD UI, picking flow, preview, and background export |
| `exif_frame.py` | Pure-Pillow EXIF parsing and frame renderer |
| `android_gallery.py` | Android MediaStore gallery export |
| `assets/logo/` | Bundled camera logos |
| `assets/fonts/` | Interface and frame fonts plus their licenses |
| `tests/` | Desktop-runnable core tests |
| `buildozer.spec` | Android package and dependency configuration |
| `tools/make_assets.py` | Regenerates the app icon and splash screen |

## Platform notes

- Android 7.0/API 24 or newer on a 64-bit `arm64-v8a` device is required.
- Android 10+ uses MediaStore; older Android versions use external storage with
  the legacy permissions declared in `buildozer.spec`.
- The CI artifact targets `arm64-v8a` only. This is required by current Android
  distribution rules and avoids Python 3.14 issues on the deprecated 32-bit build.
- API 24 is the minimum needed by the current python-for-android Python 3.14
  recipe (`preadv`/`pwritev` declarations).
- iOS packaging is not produced by this repository's CI. Kivy may support it,
  but it still needs a macOS/Xcode build and device verification.
- Photos with no readable EXIF values still render and show
  `EXIF data unavailable` instead of failing.

## Fonts

The UI uses [Noto Sans TC](https://github.com/google/fonts/tree/main/ofl/notosanstc)
under the SIL Open Font License. The frame uses Saira Semi Condensed under the
SIL Open Font License. License files are included next to the font files.
