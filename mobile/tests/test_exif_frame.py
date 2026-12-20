from __future__ import annotations

from fractions import Fraction
from pathlib import Path
import sys

from PIL import Image, ImageDraw, TiffImagePlugin

MOBILE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MOBILE_ROOT))

from exif_frame import (  # noqa: E402
    build_output_name,
    read_metadata,
    render_photo,
    render_preview,
    sanitize_suffix,
    scan_images,
    unique_output_path,
)


LOGO = MOBILE_ROOT / "assets" / "logo" / "Nikon_yellow.png"


def make_photo(path: Path, size=(900, 600), include_exif=True) -> None:
    image = Image.new("RGB", size, (88, 154, 181))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, int(size[1] * 0.62), size[0], size[1]), fill=(54, 114, 82))
    draw.ellipse((size[0] - 210, 80, size[0] - 90, 200), fill=(247, 173, 63))
    draw.polygon(
        [(0, int(size[1] * 0.72)), (size[0] // 3, int(size[1] * 0.28)), (size[0] * 2 // 3, int(size[1] * 0.72))],
        fill=(70, 93, 77),
    )
    exif = None
    if include_exif:
        exif = Image.Exif()
        exif[0x010F] = "NIKON CORPORATION"
        exif[0x0110] = "NIKON Z 6"
        exif[0x829A] = TiffImagePlugin.IFDRational(1, 250)
        exif[0x829D] = TiffImagePlugin.IFDRational(28, 10)
        exif[0x8827] = 200
        exif[0x9003] = "2026:12:20 10:30:00"
        exif[0x920A] = TiffImagePlugin.IFDRational(85, 1)
        exif[0xA434] = "NIKKOR Z 85mm f/1.8 S"
    save_options = {"quality": 94}
    if exif is not None:
        save_options["exif"] = exif
    image.save(path, **save_options)
    image.close()

def test_metadata_and_render(tmp_path: Path) -> None:
    source = tmp_path / "sample.jpg"
    make_photo(source)

    with Image.open(source) as image:
        metadata = read_metadata(image)
    assert metadata.model == "NIKON Z 6"
    assert metadata.exposure == "1/250"
    assert metadata.aperture == "2.8"
    assert metadata.focal_length == "85"
    assert metadata.shot_summary == "85mm  ISO200  f2.8  1/250s"

    rendered = render_photo(source, LOGO, max_dimension=1600)
    try:
        assert rendered.image.width == 900
        assert rendered.image.height > 600
        assert rendered.image.mode == "RGB"
        assert rendered.metadata.lens == "NIKKOR Z 85mm f/1.8 S"
    finally:
        rendered.close()


def test_render_respects_mobile_max_dimension(tmp_path: Path) -> None:
    source = tmp_path / "large.jpg"
    make_photo(source, size=(2400, 1200), include_exif=False)
    rendered = render_photo(source, LOGO, max_dimension=1200)
    try:
        assert rendered.image.width == 1200
        assert rendered.image.height == 600 + max(70, int(600 * 0.14))
        assert rendered.metadata.shot_summary == "EXIF data unavailable"
    finally:
        rendered.close()


def test_preview_writes_jpeg(tmp_path: Path) -> None:
    source = tmp_path / "preview-source.jpg"
    preview = tmp_path / "preview.jpg"
    make_photo(source)
    result_path, metadata = render_preview(source, LOGO, preview, max_dimension=600)
    assert result_path == preview
    assert preview.exists()
    assert metadata.model == "NIKON Z 6"
    with Image.open(preview) as image:
        assert image.format == "JPEG"
        assert max(image.size) <= 600


def test_filename_safety_and_collisions(tmp_path: Path) -> None:
    source = tmp_path / "DSC 001.JPG"
    make_photo(source)
    assert sanitize_suffix(' <>:"/\\|?*. ') == "_with_frame"
    assert build_output_name(source, "-framed") == "DSC 001-framed.jpg"
    first = unique_output_path(tmp_path, source, "_with_frame")
    first.write_bytes(b"test")
    second = unique_output_path(tmp_path, source, "_with_frame")
    assert second.name == "DSC 001_with_frame_2.jpg"
    assert first != source


def test_scan_images_is_ordered_and_filtered(tmp_path: Path) -> None:
    make_photo(tmp_path / "b.jpg")
    make_photo(tmp_path / "A.PNG")
    (tmp_path / "notes.txt").write_text("not an image", encoding="utf-8")
    found = scan_images(tmp_path)
    assert [path.name for path in found] == ["A.PNG", "b.jpg"]
