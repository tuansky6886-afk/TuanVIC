"""
slide.py — Tạo slide PNG từ scene data (Pillow)
"""

import os
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from config import config


def _load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    """Load font với fallback sang DejaVu nếu không tìm thấy."""
    try:
        return ImageFont.truetype(path, size)
    except (IOError, OSError):
        # Fallback: tìm font hệ thống
        fallbacks = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "C:/Windows/Fonts/arial.ttf",
        ]
        for fb in fallbacks:
            try:
                return ImageFont.truetype(fb, size)
            except (IOError, OSError):
                continue
        return ImageFont.load_default()


def render_scene_slide(scene: dict, output_path: str):
    """
    Render một scene thành file PNG 1920×1080.
    
    Args:
        scene: dict với keys: id, heading, bullets
        output_path: Đường dẫn lưu PNG
    """
    W, H = config.SLIDE_WIDTH, config.SLIDE_HEIGHT

    img = Image.new("RGB", (W, H), config.SLIDE_BG_COLOR)
    draw = ImageDraw.Draw(img)

    # ── Background subtle gradient (horizontal bands) ─────────────
    for i in range(H):
        alpha = int(15 * (1 - i / H))
        r = config.SLIDE_ACCENT_COLOR[0] * alpha // 255
        g = config.SLIDE_ACCENT_COLOR[1] * alpha // 255
        b = config.SLIDE_ACCENT_COLOR[2] * alpha // 255
        band_color = (
            min(255, config.SLIDE_BG_COLOR[0] + r),
            min(255, config.SLIDE_BG_COLOR[1] + g),
            min(255, config.SLIDE_BG_COLOR[2] + b),
        )
        draw.line([(0, i), (W, i)], fill=band_color)

    # ── Accent bar (top) ──────────────────────────────────────────
    draw.rectangle([(0, 0), (W, 10)], fill=config.SLIDE_ACCENT_COLOR)

    # ── Heading ───────────────────────────────────────────────────
    fnt_heading = _load_font(config.FONT_BOLD, 72)
    heading_text = textwrap.fill(scene.get("heading", ""), width=42)
    draw.text(
        (100, 70),
        heading_text,
        font=fnt_heading,
        fill=config.SLIDE_ACCENT_COLOR,
    )

    # Heading divider
    heading_lines = heading_text.count("\n") + 1
    divider_y = 80 + heading_lines * 85
    draw.rectangle(
        [(100, divider_y), (100 + 200, divider_y + 4)],
        fill=config.SLIDE_ACCENT_COLOR,
    )

    # ── Bullets ───────────────────────────────────────────────────
    fnt_bullet = _load_font(config.FONT_REGULAR, 46)
    y = divider_y + 50
    for bullet in scene.get("bullets", []):
        wrapped = textwrap.wrap(f"▸  {bullet}", width=62)
        for line in wrapped:
            if y > H - 80:
                break
            draw.text((120, y), line, font=fnt_bullet, fill=config.SLIDE_BULLET_COLOR)
            y += 68

    # ── Scene number (bottom right) ───────────────────────────────
    fnt_num = _load_font(config.FONT_REGULAR, 30)
    scene_label = f"{scene['id']}"
    draw.text(
        (W - 80, H - 60),
        scene_label,
        font=fnt_num,
        fill=(50, 50, 70),
    )

    # ── Accent bar (bottom) ───────────────────────────────────────
    draw.rectangle([(0, H - 8), (W, H)], fill=(*config.SLIDE_ACCENT_COLOR[:3], 128))

    img.save(output_path, quality=95)


def render_all_slides(scenes: list, output_dir: str) -> list:
    """
    Render toàn bộ slides.
    
    Returns:
        list[str]: Danh sách đường dẫn PNG theo thứ tự scene.
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    paths = []

    for scene in scenes:
        path = os.path.join(output_dir, f"slide_{scene['id']:03d}.png")
        render_scene_slide(scene, path)
        paths.append(path)

    return paths
