"""
YouTube Video Generator Pipeline
=================================
Entry point — chạy: python main.py
"""

import os
import tempfile
import argparse
from pathlib import Path

from modules import script_gen, tts, slide, video_assembly, subtitle, thumbnail, uploader
from config import Config


def run_pipeline(
    topic: str,
    duration_min: int = 10,
    lang: str = "vi",
    privacy: str = "private",
    upload: bool = True,
    work_dir: str = None,
):
    if work_dir is None:
        work_dir = tempfile.mkdtemp(prefix="yt_")
    else:
        Path(work_dir).mkdir(parents=True, exist_ok=True)

    print(f"\n{'='*60}")
    print(f"  YouTube Video Generator")
    print(f"  Topic   : {topic}")
    print(f"  Duration: ~{duration_min} phút | Lang: {lang}")
    print(f"  Work dir: {work_dir}")
    print(f"{'='*60}\n")

    # ── 1. Script ────────────────────────────────────────────────
    print("[1/7] 📝 Generating script...")
    script = script_gen.generate_script(topic, duration_min, lang)
    scenes = script["scenes"]
    print(f"      → {len(scenes)} scenes, title: {script['title']}")

    # ── 2. TTS ───────────────────────────────────────────────────
    print("[2/7] 🎙️  TTS voiceover...")
    audio_dir = os.path.join(work_dir, "audio")
    audio_paths = tts.tts_all_scenes(scenes, audio_dir, lang)
    print(f"      → {len(audio_paths)} audio files")

    # ── 3. Slides ────────────────────────────────────────────────
    print("[3/7] 🖼️  Rendering slides...")
    slide_dir = os.path.join(work_dir, "slides")
    slide_paths = slide.render_all_slides(scenes, slide_dir)
    print(f"      → {len(slide_paths)} slide PNGs")

    # ── 4. Video assembly ────────────────────────────────────────
    print("[4/7] 🎬 Assembling video...")
    video_path = os.path.join(work_dir, "output.mp4")
    video_assembly.assemble_video(slide_paths, audio_paths, video_path)
    size_mb = os.path.getsize(video_path) / 1024 / 1024
    print(f"      → {video_path} ({size_mb:.1f} MB)")

    # ── 5. Subtitle ──────────────────────────────────────────────
    print("[5/7] 📄 Generating subtitle (SRT)...")
    srt_path = os.path.join(work_dir, "subtitle.srt")
    subtitle.generate_srt(scenes, audio_paths, srt_path)
    print(f"      → {srt_path}")

    # ── 6. Thumbnail ─────────────────────────────────────────────
    print("[6/7] 🖼️  Generating thumbnail...")
    thumb_path = os.path.join(work_dir, "thumbnail.jpg")
    thumbnail.generate_thumbnail(script["title"], thumb_path)
    print(f"      → {thumb_path}")

    # ── 7. Upload ────────────────────────────────────────────────
    if upload:
        print("[7/7] 🚀 Uploading to YouTube...")
        description = _build_description(scenes)
        video_id = uploader.upload_video(
            video_path=video_path,
            title=script["title"],
            description=description,
            tags=script.get("tags", []),
            thumbnail_path=thumb_path,
            privacy=privacy,
        )
        print(f"\n✅ Done! https://youtu.be/{video_id}")
    else:
        print("[7/7] ⏭️  Upload skipped (--no-upload)")
        print(f"\n✅ Done! Files saved to: {work_dir}")

    return work_dir


def _build_description(scenes: list) -> str:
    chapters = "\n".join(
        [f"⏱ {s['id']:02d}. {s['heading']}" for s in scenes]
    )
    return f"Nội dung video:\n\n{chapters}\n\n#youtube #education #python"


def main():
    parser = argparse.ArgumentParser(description="YouTube Video Generator")
    parser.add_argument("topic", help="Chủ đề video")
    parser.add_argument("--duration", type=int, default=10, help="Thời lượng (phút)")
    parser.add_argument("--lang", default="vi", choices=["vi", "en"], help="Ngôn ngữ")
    parser.add_argument("--privacy", default="private",
                        choices=["private", "unlisted", "public"])
    parser.add_argument("--no-upload", action="store_true", help="Không upload YouTube")
    parser.add_argument("--output", default=None, help="Thư mục output")
    args = parser.parse_args()

    run_pipeline(
        topic=args.topic,
        duration_min=args.duration,
        lang=args.lang,
        privacy=args.privacy,
        upload=not args.no_upload,
        work_dir=args.output,
    )


if __name__ == "__main__":
    main()
