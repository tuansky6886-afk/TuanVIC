"""
subtitle.py — Tạo file SRT subtitle từ scenes + audio durations
"""


def _srt_time(seconds: float) -> str:
    """Chuyển seconds → HH:MM:SS,mmm (SRT format)."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int(round((seconds - int(seconds)) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def generate_srt(
    scenes: list,
    audio_paths: list,
    output_path: str,
) -> str:
    """
    Tạo file SRT subtitle dựa trên độ dài audio mỗi scene.

    Args:
        scenes: Danh sách scene dicts (dùng heading làm subtitle text)
        audio_paths: Danh sách đường dẫn MP3 tương ứng
        output_path: Đường dẫn lưu .srt

    Returns:
        str: output_path
    """
    from moviepy.editor import AudioFileClip

    lines = []
    cursor = 0.0

    for i, (scene, audio_path) in enumerate(zip(scenes, audio_paths), start=1):
        audio = AudioFileClip(audio_path)
        duration = audio.duration
        audio.close()

        start = cursor
        end = cursor + duration

        lines.append(str(i))
        lines.append(f"{_srt_time(start)} --> {_srt_time(end)}")
        lines.append(scene.get("heading", f"Scene {i}"))
        lines.append("")  # blank line between entries

        cursor = end

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return output_path
