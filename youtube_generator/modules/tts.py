"""
tts.py — Text-to-Speech voiceover
Hỗ trợ: edge-tts (miễn phí) và ElevenLabs (chất lượng cao)
"""

import asyncio
import os
from pathlib import Path
from config import config


# ── edge-tts ──────────────────────────────────────────────────────────────────

async def _edge_synthesize(text: str, output_path: str, lang: str = "vi"):
    import edge_tts

    voice = config.EDGE_TTS_VOICES.get(lang, config.EDGE_TTS_VOICES["vi"])
    communicate = edge_tts.Communicate(text, voice, rate=config.EDGE_TTS_RATE)
    await communicate.save(output_path)


def _tts_edge(text: str, output_path: str, lang: str = "vi"):
    asyncio.run(_edge_synthesize(text, output_path, lang))


# ── ElevenLabs ────────────────────────────────────────────────────────────────

def _tts_elevenlabs(text: str, output_path: str):
    """Yêu cầu: pip install elevenlabs"""
    try:
        from elevenlabs.client import ElevenLabs
        from elevenlabs import save
    except ImportError:
        raise ImportError("Cài elevenlabs: pip install elevenlabs")

    client = ElevenLabs(api_key=config.ELEVENLABS_API_KEY)
    audio = client.generate(
        text=text,
        voice=config.ELEVENLABS_VOICE_ID,
        model="eleven_multilingual_v2",
    )
    save(audio, output_path)


# ── Public API ────────────────────────────────────────────────────────────────

def tts_scene(text: str, output_path: str, lang: str = "vi"):
    """
    Tổng hợp giọng đọc cho một đoạn text.
    
    Args:
        text: Nội dung narration
        output_path: Đường dẫn lưu file MP3
        lang: Ngôn ngữ ("vi" / "en")
    """
    provider = config.TTS_PROVIDER

    if provider == "elevenlabs":
        if not config.ELEVENLABS_API_KEY:
            raise ValueError("ELEVENLABS_API_KEY chưa được cấu hình trong config.py")
        _tts_elevenlabs(text, output_path)
    else:
        _tts_edge(text, output_path, lang)


def tts_all_scenes(
    scenes: list,
    output_dir: str,
    lang: str = "vi",
) -> list:
    """
    Tạo voiceover cho tất cả scenes.
    
    Returns:
        list[str]: Danh sách đường dẫn audio theo thứ tự scene.
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    audio_paths = []

    for scene in scenes:
        path = os.path.join(output_dir, f"scene_{scene['id']:03d}.mp3")
        print(f"      TTS scene {scene['id']}: {scene['heading'][:40]}...")
        tts_scene(scene["narration"], path, lang)
        audio_paths.append(path)

    # Outro
    outro = scenes[0].get("outro") if scenes else None
    return audio_paths
