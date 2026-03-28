"""
config.py — Cấu hình toàn bộ pipeline
Chỉnh sửa file này trước khi chạy.
"""

import os
from dataclasses import dataclass, field
from typing import Literal


@dataclass
class Config:
    # ── API Keys ──────────────────────────────────────────────────
    # Anthropic Claude
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "your-anthropic-api-key")

    # ElevenLabs (tùy chọn — thay edge-tts)
    ELEVENLABS_API_KEY: str = os.getenv("ELEVENLABS_API_KEY", "")
    ELEVENLABS_VOICE_ID: str = "EXAVITQu4vr4xnSDxMaL"  # Rachel

    # ── TTS Provider ──────────────────────────────────────────────
    # "edge" = edge-tts (miễn phí) | "elevenlabs" = chất lượng cao
    TTS_PROVIDER: Literal["edge", "elevenlabs"] = "edge"

    # ── Script Model ──────────────────────────────────────────────
    CLAUDE_MODEL: str = "claude-opus-4-5"
    MAX_TOKENS: int = 4096

    # ── Video Settings ────────────────────────────────────────────
    SLIDE_WIDTH: int = 1920
    SLIDE_HEIGHT: int = 1080
    VIDEO_FPS: int = 24
    VIDEO_CODEC: str = "libx264"
    AUDIO_CODEC: str = "aac"
    VIDEO_PRESET: str = "fast"      # ultrafast/fast/medium/slow
    VIDEO_THREADS: int = 4

    # ── Slide Design ──────────────────────────────────────────────
    SLIDE_BG_COLOR: tuple = (15, 15, 25)
    SLIDE_ACCENT_COLOR: tuple = (100, 180, 255)
    SLIDE_TEXT_COLOR: tuple = (240, 240, 240)
    SLIDE_BULLET_COLOR: tuple = (180, 180, 200)
    SLIDE_FADE_DURATION: float = 0.3

    # Font paths (fallback sang system font nếu không tìm thấy)
    FONT_BOLD: str = "assets/fonts/Roboto-Bold.ttf"
    FONT_REGULAR: str = "assets/fonts/Roboto-Regular.ttf"

    # ── Thumbnail ─────────────────────────────────────────────────
    THUMB_WIDTH: int = 1280
    THUMB_HEIGHT: int = 720
    THUMB_BG_COLOR: tuple = (10, 10, 40)

    # ── YouTube ───────────────────────────────────────────────────
    YOUTUBE_CLIENT_SECRETS: str = "client_secrets.json"
    YOUTUBE_TOKEN_PATH: str = "token.pkl"
    YOUTUBE_CATEGORY_ID: str = "27"   # 27 = Education

    # ── Paths ─────────────────────────────────────────────────────
    OUTPUT_DIR: str = "output"

    # ── TTS Voice map ─────────────────────────────────────────────
    EDGE_TTS_VOICES: dict = field(default_factory=lambda: {
        "vi": "vi-VN-HoaiMyNeural",
        "en": "en-US-JennyNeural",
    })
    EDGE_TTS_RATE: str = "+5%"


# Singleton
config = Config()
