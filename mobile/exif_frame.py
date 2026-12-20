"""Pure-Pillow photo framing core used by the mobile application.

The module intentionally has no Kivy dependency so the rendering pipeline can be
unit-tested on a desktop and safely executed in a background thread on Android.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from io import BytesIO
from pathlib import Path
from typing import Iterable, Optional, Sequence, Union

from PIL import Image, ImageDraw, ImageFont, ImageOps


SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
DEFAULT_SUFFIX = "_with_frame"

_TAG_MAKE = 0x010F
_TAG_MODEL = 0x0110
_TAG_ORIENTATION = 0x0112
_TAG_EXIF_IFD = 0x8769
_TAG_EXPOSURE_TIME = 0x829A
_TAG_F_NUMBER = 0x829D
_TAG_ISO = 0x8827
_TAG_DATETIME_ORIGINAL = 0x9003
_TAG_FOCAL_LENGTH = 0x920A
_TAG_LENS_MODEL = 0xA434
_TAG_LENS_SPECIFICATION = 0xA432

_NUMBER = Union[int, float, str, Fraction, Sequence[object]]


@dataclass(frozen=True)
class PhotoMetadata:
    """The subset of EXIF values rendered on the frame footer."""

    make: str = ""
    model: str = ""
    exposure: str = ""
    aperture: str = ""
    iso: str = ""
    focal_length: str = ""
    lens: str = ""
    captured_at: str = ""

    @property
    def camera_label(self) -> str:
        return self.model or self.make or "Unknown camera"

    @property
    def shot_summary(self) -> str:
        parts = []
        if self.focal_length:
            parts.append(f"{self.focal_length}mm")
        if self.iso:
            parts.append(f"ISO{self.iso}")
        if self.aperture:
            parts.append(f"f{self.aperture}")
        if self.exposure:
            parts.append(f"{self.exposure}s")
        return "  ".join(parts) or "EXIF data unavailable"


@dataclass
class RenderedPhoto:
    """A rendered image plus the data needed to save it as a JPEG."""

    image: Image.Image
    metadata: PhotoMetadata
    source_path: Path
    exif_bytes: Optional[bytes] = None

    def close(self) -> None:
        self.image.close()


def is_supported_image(path: Union[str, Path]) -> bool:
    return Path(path).suffix.lower() in SUPPORTED_EXTENSIONS


def scan_images(directory: Union[str, Path], recursive: bool = False, limit: int = 500) -> list[Path]:
    """Return supported images from a directory in deterministic order."""

    root = Path(directory)
    if not root.is_dir():
        return []
    iterator: Iterable[Path] = root.rglob("*") if recursive else root.glob("*")
    images = [p.resolve() for p in iterator if p.is_file() and is_supported_image(p)]
    images.sort(key=lambda item: str(item).casefold())
    return images[:limit]


def sanitize_suffix(value: str) -> str:
    """Make a user supplied filename suffix safe on desktop and Android."""

    value = (value or "").strip()
    invalid = '<>:"/\\|?*'
    for char in invalid:
        value = value.replace(char, "_")
    value = "".join(char for char in value if ord(char) >= 32).strip(" .")
    if not value or not value.strip("._- "):
        return DEFAULT_SUFFIX
    return value


def build_output_name(
    source_path: Union[str, Path],
    suffix: str = DEFAULT_SUFFIX,
    extension: Optional[str] = None,
) -> str:
    source = Path(source_path)
    output_suffix = sanitize_suffix(suffix)
    output_extension = extension or source.suffix.lower()
    if not output_extension.startswith("."):
        output_extension = f".{output_extension}"
    return f"{source.stem}{output_suffix}{output_extension.lower()}"


def unique_output_path(
    directory: Union[str, Path],
    source_path: Union[str, Path],
    suffix: str = DEFAULT_SUFFIX,
    extension: Optional[str] = None,
) -> Path:
    """Build a non-destructive output path, never overwriting the source."""

    output_dir = Path(directory)
    source = Path(source_path).resolve()
    filename = build_output_name(source_path, suffix, extension)
    candidate = (output_dir / filename).resolve()
    if candidate == source:
        filename = f"{source.stem}{sanitize_suffix(suffix)}_framed{source.suffix.lower()}"
        candidate = (output_dir / filename).resolve()

    stem = Path(filename).stem
    extension_part = Path(filename).suffix
    counter = 2
    while candidate.exists():
        candidate = (output_dir / f"{stem}_{counter}{extension_part}").resolve()
        counter += 1
    return output_dir / candidate.name


def _tag_value(tags: object, tag: int) -> object:
    try:
        value = tags.get(tag)  # type: ignore[attr-defined]
    except (AttributeError, KeyError, TypeError):
        return None
    return value if value not in (None, "", b"") else None


def _first_tag(image: Image.Image, tag: int) -> object:
    try:
        exif = image.getexif()
        value = _tag_value(exif, tag)
        if value is not None:
            return value
        exif_ifd = exif.get_ifd(_TAG_EXIF_IFD)
        return _tag_value(exif_ifd, tag)
    except Exception:
        return None


def _clean_text(value: object) -> str:
    if value is None:
        return ""
    text = str(value).replace("\x00", " ").strip()
    return " ".join(text.split())


def _fraction(value: object) -> Optional[Fraction]:
    if value is None:
        return None
    try:
        if isinstance(value, (tuple, list)) and len(value) == 2:
            result = Fraction(int(value[0]), int(value[1]))
        elif hasattr(value, "numerator") and hasattr(value, "denominator"):
            result = Fraction(int(value.numerator), int(value.denominator))
        else:
            result = Fraction(str(value)).limit_denominator(100000)
        return result if result > 0 else None
    except (ValueError, ZeroDivisionError, TypeError):
        return None


def _format_number(value: object, decimals: int = 1) -> str:
    fraction = _fraction(value)
    if fraction is None:
        return ""
    number = float(fraction)
    if number.is_integer():
        return str(int(number))
    return f"{number:.{decimals}f}".rstrip("0").rstrip(".")


def _format_exposure(value: object) -> str:
    fraction = _fraction(value)
    if fraction is None:
        return ""
    if fraction < 1:
        denominator = max(1, round(1 / float(fraction)))
        return f"1/{denominator}"
    return _format_number(fraction, decimals=2)


def _format_lens_spec(value: object) -> str:
    try:
        values = list(value)  # type: ignore[arg-type]
    except TypeError:
        return ""
    if len(values) < 4:
        return ""
    focal_min = _format_number(values[0])
    focal_max = _format_number(values[1])
    aperture_min = _format_number(values[2])
    aperture_max = _format_number(values[3])
    focal = f"{focal_min}mm" if focal_min else ""
    if focal_min and focal_max and focal_min != focal_max:
        focal = f"{focal_min}-{focal_max}mm"
    aperture = f"f/{aperture_min}" if aperture_min else ""
    if aperture_min and aperture_max and aperture_min != aperture_max:
        aperture = f"f/{aperture_min}-{aperture_max}"
    return " ".join(part for part in (focal, aperture) if part)


def read_metadata(image: Image.Image) -> PhotoMetadata:
    """Read common camera metadata from a Pillow image."""

    iso_value = _first_tag(image, _TAG_ISO)
    try:
        iso = str(int(float(str(iso_value)))) if iso_value is not None else ""
    except (TypeError, ValueError):
        iso = _clean_text(iso_value)

    lens = _clean_text(_first_tag(image, _TAG_LENS_MODEL))
    if not lens:
        lens = _format_lens_spec(_first_tag(image, _TAG_LENS_SPECIFICATION))

    captured_at = _clean_text(_first_tag(image, _TAG_DATETIME_ORIGINAL))
    if len(captured_at) >= 10:
        captured_at = captured_at[:10].replace(":", "/")

    return PhotoMetadata(
        make=_clean_text(_first_tag(image, _TAG_MAKE)),
        model=_clean_text(_first_tag(image, _TAG_MODEL)),
        exposure=_format_exposure(_first_tag(image, _TAG_EXPOSURE_TIME)),
        aperture=_format_number(_first_tag(image, _TAG_F_NUMBER)),
        iso=iso,
        focal_length=_format_number(_first_tag(image, _TAG_FOCAL_LENGTH)),
        lens=lens,
        captured_at=captured_at,
    )


def _prepare_image(source: Union[str, Path, Image.Image], max_dimension: Optional[int]) -> tuple[Image.Image, Optional[bytes]]:
    if isinstance(source, Image.Image):
        working = source.copy()
        exif = None
    else:
        with Image.open(source) as opened:
            exif = _exportable_exif(opened)
            working = ImageOps.exif_transpose(opened)

    working = working.convert("RGB")
    if max_dimension and max(working.size) > max_dimension:
        working.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)
    return working, exif


def _exportable_exif(image: Image.Image) -> Optional[bytes]:
    try:
        exif = image.getexif()
        if not exif:
            return None
        exif[_TAG_ORIENTATION] = 1
        return exif.tobytes()
    except Exception:
        return None


def _font_path(bold: bool) -> Path:
    filename = "SairaSemiCondensed-Bold.ttf" if bold else "SairaSemiCondensed-Regular.ttf"
    return Path(__file__).resolve().parent / "assets" / "fonts" / filename


def _font(size: int, bold: bool, value: Optional[str] = None) -> ImageFont.ImageFont:
    path = Path(value) if value else _font_path(bold)
    try:
        return ImageFont.truetype(str(path), max(8, int(size)))
    except (OSError, TypeError, ValueError):
        return ImageFont.load_default()


def _text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> float:
    if not text:
        return 0
    box = draw.textbbox((0, 0), text, font=font)
    return float(box[2] - box[0])


def _fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    max_width: float,
    max_size: int,
    bold: bool,
) -> ImageFont.ImageFont:
    size = max(8, int(max_size))
    while size > 8:
        font = _font(size, bold)
        if _text_width(draw, text, font) <= max_width:
            return font
        size = max(8, size - max(1, max_size // 14))
    return _font(8, bold)


def _ellipsize(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.ImageFont,
    max_width: float,
) -> str:
    if _text_width(draw, text, font) <= max_width:
        return text
    ellipsis = "..."
    while text and _text_width(draw, text + ellipsis, font) > max_width:
        text = text[:-1]
    return (text + ellipsis) if text else ""


def _load_logo(logo_path: Optional[Union[str, Path]], target_height: int) -> Optional[Image.Image]:
    if not logo_path:
        return None
    try:
        with Image.open(logo_path) as opened:
            logo = ImageOps.exif_transpose(opened).convert("RGBA")
            width, height = logo.size
            if not width or not height:
                return None
            target_width = max(1, round(target_height * width / height))
            return logo.resize((target_width, target_height), Image.Resampling.LANCZOS)
    except (OSError, ValueError):
        return None


def _draw_footer(
    canvas: Image.Image,
    image_height: int,
    short_edge: int,
    metadata: PhotoMetadata,
    logo_path: Optional[Union[str, Path]],
) -> None:
    width = canvas.width
    footer_height = canvas.height - image_height
    padding = max(10, int(footer_height * 0.16))
    font_size = max(12, min(72, int(short_edge * 0.026)))
    draw = ImageDraw.Draw(canvas)

    divider_x = int(width * 0.57)
    left_x = padding
    right_x = divider_x + padding
    left_width = max(20, divider_x - left_x - padding)
    right_width = max(20, width - right_x - padding)

    logo = _load_logo(logo_path, max(16, int(footer_height * 0.52)))
    logo_width = logo.width if logo else 0
    logo_gap = max(8, int(padding * 0.60)) if logo else 0
    text_width = max(20, right_width - logo_width - logo_gap)

    left_primary = metadata.shot_summary
    left_secondary = metadata.captured_at
    right_primary = metadata.camera_label
    right_secondary = metadata.lens

    primary_bold = _fit_font(draw, left_primary, left_width, font_size, True)
    secondary_regular = _fit_font(draw, left_secondary, left_width, font_size, False)
    right_primary_font = _fit_font(draw, right_primary, text_width, font_size, True)
    right_secondary_font = _fit_font(draw, right_secondary, text_width, font_size, False)

    left_primary = _ellipsize(draw, left_primary, primary_bold, left_width)
    left_secondary = _ellipsize(draw, left_secondary, secondary_regular, left_width)
    right_primary = _ellipsize(draw, right_primary, right_primary_font, text_width)
    right_secondary = _ellipsize(draw, right_secondary, right_secondary_font, text_width)

    line_gap = max(2, int(padding * 0.20))
    top_y = image_height + padding
    bottom_y = canvas.height - padding
    left_primary_box = draw.textbbox((0, 0), left_primary or " ", font=primary_bold)
    left_secondary_box = draw.textbbox((0, 0), left_secondary or " ", font=secondary_regular)
    left_total = (left_primary_box[3] - left_primary_box[1]) + line_gap + (left_secondary_box[3] - left_secondary_box[1])
    left_y = top_y + max(0, (bottom_y - top_y - left_total) // 2)

    draw.text((left_x, left_y), left_primary, fill=(20, 20, 20), font=primary_bold)
    draw.text(
        (left_x, left_y + left_primary_box[3] - left_primary_box[1] + line_gap),
        left_secondary,
        fill=(108, 108, 108),
        font=secondary_regular,
    )

    right_primary_box = draw.textbbox((0, 0), right_primary or " ", font=right_primary_font)
    right_secondary_box = draw.textbbox((0, 0), right_secondary or " ", font=right_secondary_font)
    right_total = (right_primary_box[3] - right_primary_box[1]) + line_gap + (right_secondary_box[3] - right_secondary_box[1])
    right_y = top_y + max(0, (bottom_y - top_y - right_total) // 2)
    text_x = right_x + logo_width + logo_gap

    if logo:
        logo_y = image_height + (footer_height - logo.height) // 2
        canvas.paste(logo, (right_x, logo_y), logo)

    draw.text((text_x, right_y), right_primary, fill=(20, 20, 20), font=right_primary_font)
    draw.text(
        (text_x, right_y + right_primary_box[3] - right_primary_box[1] + line_gap),
        right_secondary,
        fill=(108, 108, 108),
        font=right_secondary_font,
    )

    line_color = (205, 205, 205)
    draw.line(
        [(divider_x, top_y), (divider_x, canvas.height - padding)],
        fill=line_color,
        width=max(1, footer_height // 120),
    )


def render_photo(
    source_path: Union[str, Path],
    logo_path: Optional[Union[str, Path]] = None,
    max_dimension: Optional[int] = 4096,
) -> RenderedPhoto:
    """Create a framed RGB image without writing it to disk."""

    source = Path(source_path)
    with Image.open(source) as opened:
        metadata = read_metadata(opened)

    image, exif_bytes = _prepare_image(source, max_dimension)
    short_edge = min(image.size)
    blank_height = max(70, int(short_edge * 0.14))
    canvas = Image.new("RGB", (image.width, image.height + blank_height), (255, 255, 255))
    canvas.paste(image, (0, 0))
    _draw_footer(canvas, image.height, short_edge, metadata, logo_path)
    image.close()
    return RenderedPhoto(canvas, metadata, source, exif_bytes)


def _image_bytes(image: Image.Image, exif_bytes: Optional[bytes] = None) -> BytesIO:
    buffer = BytesIO()
    image.save(buffer, format="JPEG", quality=95, subsampling=0, exif=exif_bytes or b"")
    buffer.seek(0)
    return buffer


def save_photo(rendered: RenderedPhoto, output_path: Union[str, Path]) -> Path:
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.suffix.lower() in {".jpg", ".jpeg"}:
        rendered.image.save(
            destination,
            format="JPEG",
            quality=95,
            subsampling=0,
            optimize=True,
            exif=rendered.exif_bytes or b"",
        )
    else:
        rendered.image.save(destination, format="PNG", optimize=True)
    return destination


def render_preview(
    source_path: Union[str, Path],
    logo_path: Optional[Union[str, Path]],
    preview_path: Union[str, Path],
    max_dimension: int = 1400,
) -> tuple[Path, PhotoMetadata]:
    rendered = render_photo(source_path, logo_path, max_dimension=max_dimension)
    destination = Path(preview_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        buffer = _image_bytes(rendered.image, None)
        destination.write_bytes(buffer.getvalue())
    finally:
        rendered.close()
    return destination, rendered.metadata
