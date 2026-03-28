"""
script_gen.py — Tạo script YouTube từ Claude API
Output: dict với title, scenes[], tags[]
"""

import json
import anthropic
from config import config

SYSTEM_PROMPT = """Bạn là scriptwriter YouTube chuyên nghiệp. 
Trả về JSON theo ĐÚNG schema sau, KHÔNG markdown, KHÔNG giải thích:
{
  "title": "Tiêu đề video hấp dẫn dưới 100 ký tự",
  "scenes": [
    {
      "id": 1,
      "heading": "Tiêu đề section ngắn gọn",
      "narration": "Lời đọc voiceover đầy đủ, tự nhiên, khoảng 100-200 từ",
      "bullets": ["Bullet point 1", "Bullet point 2", "Bullet point 3"],
      "duration_hint": 30
    }
  ],
  "outro": "Lời kết kêu gọi subscribe",
  "tags": ["tag1", "tag2", "tag3"]
}
Mỗi scene là 1 slide video. Bullets: 3-5 điểm ngắn gọn.
Narration phải tự nhiên như người thuyết trình thực sự."""


def generate_script(
    topic: str,
    duration_min: int = 10,
    lang: str = "vi",
) -> dict:
    """
    Gọi Claude API để tạo script.
    
    Args:
        topic: Chủ đề video
        duration_min: Thời lượng mong muốn (phút)
        lang: Ngôn ngữ ("vi" hoặc "en")
    
    Returns:
        dict: { title, scenes, outro, tags }
    """
    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    lang_label = "Tiếng Việt" if lang == "vi" else "English"
    n_scenes = max(5, duration_min * 1)  # ~1 scene/phút

    user_prompt = (
        f"Tạo script YouTube khoảng {duration_min} phút về: {topic}\n"
        f"Ngôn ngữ: {lang_label}\n"
        f"Số scene: {n_scenes}\n"
        f"Yêu cầu: Nội dung giáo dục, dễ hiểu, có ví dụ thực tế."
    )

    message = client.messages.create(
        model=config.CLAUDE_MODEL,
        max_tokens=config.MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    raw = message.content[0].text.strip()

    # Strip markdown fence nếu model vẫn trả về
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        script = json.loads(raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"Script JSON parse error: {e}\nRaw response:\n{raw[:500]}")

    # Validate minimal structure
    assert "title" in script, "Missing 'title' in script"
    assert "scenes" in script, "Missing 'scenes' in script"
    assert len(script["scenes"]) > 0, "Empty scenes"

    return script
