"""
video_assembly.py — Ghép slides + audio thành video MP4 (MoviePy)
"""

from config import config


def assemble_video(
    slide_paths: list,
    audio_paths: list,
    output_path: str,
) -> str:
    """
    Ghép từng (slide, audio) thành clip rồi concatenate thành video cuối.

    Args:
        slide_paths: Danh sách đường dẫn PNG slide theo thứ tự
        audio_paths: Danh sách đường dẫn MP3 audio theo thứ tự
        output_path: Đường dẫn lưu .mp4

    Returns:
        str: output_path
    """
    from moviepy.editor import (
        ImageClip,
        AudioFileClip,
        concatenate_videoclips,
    )

    if len(slide_paths) != len(audio_paths):
        raise ValueError(
            f"Số slide ({len(slide_paths)}) ≠ số audio ({len(audio_paths)})"
        )

    clips = []

    for idx, (slide_path, audio_path) in enumerate(zip(slide_paths, audio_paths)):
        audio = AudioFileClip(audio_path)
        duration = audio.duration

        clip = (
            ImageClip(slide_path)
            .set_duration(duration)
            .set_audio(audio)
            .fadein(config.SLIDE_FADE_DURATION)
            .fadeout(config.SLIDE_FADE_DURATION)
        )
        clips.append(clip)
        print(f"      Scene {idx + 1:02d}/{len(slide_paths):02d} — {duration:.1f}s")

    print(f"      Concatenating {len(clips)} clips...")
    final = concatenate_videoclips(clips, method="compose")

    final.write_videofile(
        output_path,
        fps=config.VIDEO_FPS,
        codec=config.VIDEO_CODEC,
        audio_codec=config.AUDIO_CODEC,
        preset=config.VIDEO_PRESET,
        threads=config.VIDEO_THREADS,
        logger=None,           # Tắt moviepy progress bar verbose
    )

    final.close()
    for clip in clips:
        clip.close()

    return output_path
