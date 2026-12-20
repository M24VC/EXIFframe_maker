"""Android MediaStore integration for saving final photos to the gallery."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Optional

from PIL import Image


def is_android() -> bool:
    try:
        from kivy.utils import platform

        return platform == "android"
    except ImportError:
        return False


def _jpeg_bytes(image: Image.Image, exif_bytes: Optional[bytes]) -> bytes:
    buffer = BytesIO()
    image.save(buffer, format="JPEG", quality=95, subsampling=0, exif=exif_bytes or b"")
    return buffer.getvalue()


def save_to_gallery(
    image: Image.Image,
    display_name: str,
    exif_bytes: Optional[bytes] = None,
) -> str:
    """Save a JPEG through MediaStore and return a user-facing location label."""

    if not is_android():
        raise RuntimeError("Gallery saving is only available on Android")

    from jnius import autoclass

    data = _jpeg_bytes(image, exif_bytes)
    activity = autoclass("org.kivy.android.PythonActivity").mActivity
    build_version = autoclass("android.os.Build$VERSION")

    if build_version.SDK_INT >= 29:
        ContentValues = autoclass("android.content.ContentValues")
        MediaColumns = autoclass("android.provider.MediaStore$MediaColumns")
        MediaStoreImages = autoclass("android.provider.MediaStore$Images$Media")
        resolver = activity.getContentResolver()
        values = ContentValues()
        values.put(MediaColumns.DISPLAY_NAME, display_name)
        values.put(MediaColumns.MIME_TYPE, "image/jpeg")
        values.put(MediaColumns.RELATIVE_PATH, "Pictures/EXIFframe")
        values.put(MediaColumns.IS_PENDING, 1)
        uri = resolver.insert(MediaStoreImages.EXTERNAL_CONTENT_URI, values)
        if uri is None:
            raise OSError("Android MediaStore could not create an image entry")

        stream = resolver.openOutputStream(uri)
        if stream is None:
            raise OSError("Android MediaStore could not open the output stream")
        try:
            stream.write(data)
            stream.flush()
        finally:
            stream.close()

        pending = ContentValues()
        pending.put(MediaColumns.IS_PENDING, 0)
        resolver.update(uri, pending, None, None)
        return "Pictures/EXIFframe"

    from android.storage import primary_external_storage_path

    destination_dir = Path(primary_external_storage_path()) / "Pictures" / "EXIFframe"
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / display_name
    stem = destination.stem
    counter = 2
    while destination.exists():
        destination = destination_dir / f"{stem}_{counter}.jpg"
        counter += 1
    destination.write_bytes(data)

    try:
        Intent = autoclass("android.content.Intent")
        Uri = autoclass("android.net.Uri")
        JavaFile = autoclass("java.io.File")
        scan_intent = Intent(Intent.ACTION_MEDIA_SCANNER_SCAN_FILE)
        scan_intent.setData(Uri.fromFile(JavaFile(str(destination))))
        activity.sendBroadcast(scan_intent)
    except Exception:
        pass
    return "Pictures/EXIFframe"
