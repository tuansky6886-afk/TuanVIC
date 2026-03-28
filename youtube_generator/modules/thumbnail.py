"""
thumbnail.py — Tạo thumbnail YouTube 1280×720 (Pillow)
"""

import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from config import config


def _load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except (IOError, OSError):
        fallbacks = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "C:/Windows/Fonts/arialbd.ttf",
        ]
        for fb in fallbacks:
            try:
                return ImageFont.truetype(fb, size)
            except (IOError, OSError):
                continue
        return ImageFont.load_default()


def generate_thumbnail(
    title: str,
    output_path: str,
    subtitle: str = "",
) -> str:
    """
    Tạo thumbnail 1280×720 với title text.

    Args:
        title: Tiêu đề video (sẽ được wrap tự động)
        output_path: Đường dẫn lưu JPEG
        subtitle: Dòng phụ (tùy chọn)

    Returns:
        str: output_path
    """
    W, H = config.THUMB_WIDTH, config.THUMB_HEIGHT

    img = Image.new("RGB", (W, H), config.THUMB_BG_COLOR)
    draw = ImageDraw.Draw(img)

    # ── Background gradient (top-to-bottom) ───────────────────────
    for i in range(H):
        progress = i / H
        r = int(config.THUMB_BG_COLOR[0] + (40 - config.THUMB_BG_COLOR[0]) * progress)
        g = int(config.THUMB_BG_COLOR[1] + (20 - config.THUMB_BG_COLOR[1]) * progress)
        b = int(config.THUMB_BG_COLOR[2] + (60 - config.THUMB_BG_COLOR[2]) * progress)
        draw.line([(0, i), (W, i)], fill=(r, g, b))

    # ── Accent overlay strips ─────────────────────────────────────
    draw.rectangle([(0, 0), (W, 12)], fill=config.SLIDE_ACCENT_COLOR)
    draw.rectangle([(0, H - 12), (W, H)], fill=config.SLIDE_ACCENT_COLOR)

    # ── Left accent bar ───────────────────────────────────────────
    draw.rectangle([(60, 80), (68, H - 80)], fill=(*config.SLIDE_ACCENT_COLOR, 180))

    # ── Title text ────────────────────────────────────────────────
    fnt_title = _load_font(config.FONT_BOLD, 92)
    wrapped = textwrap.fill(title, width=22)
    lines = wrapped.split("\n")

    # Tính tổng height để vertically center
    line_h = 110
    total_h = len(lines) * line_h
    start_y = (H - total_h) // 2 - 20

    for i, line in enumerate(lines):
        y = start_y + i * line_h
        x = 100

        # Shadow
        draw.text((x + 5, y + 5), line, font=fnt_title, fill=(0, 0, 0))
        # Main text
        draw.text((x, y), line, font=fnt_title, fill=(255, 255, 255))

    # ── Subtitle ──────────────────────────────────────────────────
    if subtitle:
        fnt_sub = _load_font(config.FONT_REGULAR, 44)
        draw.text(
            (100, start_y + len(lines) * line_h + 20),
            subtitle,
            font=fnt_sub,
            fill=config.SLIDE_ACCENT_COLOR,
        )

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, "JPEG", quality=95)
    return output_path
