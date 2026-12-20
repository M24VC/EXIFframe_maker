"""Generate the Android icon and splash screen from code.

Usage: python mobile/tools/make_assets.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONT_BOLD = ASSETS / "fonts" / "SairaSemiCondensed-Bold.ttf"
FONT_REGULAR = ASSETS / "fonts" / "SairaSemiCondensed-Regular.ttf"
ORANGE = (242, 98, 39, 255)
DARK = (45, 37, 31, 255)
CREAM = (248, 245, 237, 255)
BLUE = (79, 145, 177, 255)


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


def rounded(draw: ImageDraw.ImageDraw, box, radius, fill, outline=None, width=0) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_mark(size: int = 1600) -> Image.Image:
    canvas = Image.new("RGBA", (size, size), CREAM)
    draw = ImageDraw.Draw(canvas)
    scale = size / 1024

    margin = int(92 * scale)
    rounded(
        draw,
        (margin, margin, size - margin, size - margin),
        int(205 * scale),
        ORANGE,
    )

    photo_box = (
        int(210 * scale),
        int(205 * scale),
        int(814 * scale),
        int(720 * scale),
    )
    rounded(draw, photo_box, int(46 * scale), (255, 255, 255, 255))
    inner = (
        photo_box[0] + int(28 * scale),
        photo_box[1] + int(28 * scale),
        photo_box[2] - int(28 * scale),
        photo_box[3] - int(28 * scale),
    )
    rounded(draw, inner, int(28 * scale), (204, 229, 231, 255))
    draw.ellipse(
        (
            int(585 * scale),
            int(280 * scale),
            int(705 * scale),
            int(400 * scale),
        ),
        fill=ORANGE,
    )
    draw.polygon(
        [
            (inner[0], inner[3]),
            (inner[0], int(580 * scale)),
            (int(390 * scale), int(390 * scale)),
            (int(505 * scale), int(510 * scale)),
            (int(610 * scale), int(420 * scale)),
            (inner[2], int(620 * scale)),
            (inner[2], inner[3]),
        ],
        fill=BLUE,
    )
    draw.rectangle(
        (photo_box[0], int(722 * scale), photo_box[2], int(792 * scale)),
        fill=(255, 255, 255, 255),
    )
    for index, color in enumerate((ORANGE, (115, 115, 115, 255), (178, 178, 178, 255))):
        x1 = int((238 + index * 224) * scale)
        draw.rounded_rectangle(
            (x1, int(742 * scale), x1 + int(170 * scale), int(766 * scale)),
            radius=int(12 * scale),
            fill=color,
        )

    text_font = font(FONT_BOLD, int(108 * scale))
    label = "EXIF FRAME"
    bbox = draw.textbbox((0, 0), label, font=text_font)
    draw.text(
        ((size - (bbox[2] - bbox[0])) / 2, int(843 * scale)),
        label,
        fill=DARK,
        font=text_font,
    )
    return canvas.resize((512, 512), Image.Resampling.LANCZOS)


def draw_splash(width: int = 1080, height: int = 1920) -> Image.Image:
    scale = min(width / 1080, height / 1920)
    canvas = Image.new("RGB", (width, height), CREAM)
    draw = ImageDraw.Draw(canvas)
    mark = draw_mark(1600).resize((int(360 * scale), int(360 * scale)), Image.Resampling.LANCZOS)
    canvas.paste(mark, ((width - mark.width) // 2, int(560 * scale)), mark)

    title_font = font(FONT_BOLD, int(74 * scale))
    subtitle_font = font(FONT_REGULAR, int(34 * scale))
    title = "EXIF FRAME MAKER"
    subtitle = "Keep the story behind every photo"
    title_box = draw.textbbox((0, 0), title, font=title_font)
    subtitle_box = draw.textbbox((0, 0), subtitle, font=subtitle_font)
    title_y = int(1000 * scale)
    draw.text(
        ((width - (title_box[2] - title_box[0])) / 2, title_y),
        title,
        fill=DARK,
        font=title_font,
    )
    draw.text(
        ((width - (subtitle_box[2] - subtitle_box[0])) / 2, title_y + int(104 * scale)),
        subtitle,
        fill=(95, 88, 80),
        font=subtitle_font,
    )
    draw.rounded_rectangle(
        (
            int((width - 180 * scale) / 2),
            int(1240 * scale),
            int((width + 180 * scale) / 2),
            int(1264 * scale),
        ),
        radius=int(12 * scale),
        fill=ORANGE,
    )
    return canvas


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    draw_mark().save(ASSETS / "icon.png", optimize=True)
    draw_splash().save(ASSETS / "presplash.png", optimize=True)
    print(f"Created {ASSETS / 'icon.png'}")
    print(f"Created {ASSETS / 'presplash.png'}")


if __name__ == "__main__":
    main()
