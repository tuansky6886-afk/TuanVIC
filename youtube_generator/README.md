# 🎬 YouTube Video Generator

Pipeline Python tự động tạo video YouTube hoàn chỉnh từ một topic text.

```
Topic → Script (Claude) → TTS → Slides → Video → Upload YouTube
```

---

## ⚡ Quick Start

### 1. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### 2. Cấu hình API Keys

Chỉnh sửa `config.py` hoặc set environment variables:

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
# Nếu dùng ElevenLabs (tùy chọn):
export ELEVENLABS_API_KEY="..."
```

### 3. Cấu hình YouTube Upload

1. Vào [Google Cloud Console](https://console.cloud.google.com)
2. Tạo project → Enable **YouTube Data API v3**
3. Tạo **OAuth 2.0 Client ID** (Desktop app)
4. Download file JSON → đặt tên `client_secrets.json` vào thư mục project

### 4. (Tùy chọn) Thêm font

Đặt 2 file font vào `assets/fonts/`:
- `Roboto-Bold.ttf`
- `Roboto-Regular.ttf`

Download: https://fonts.google.com/specimen/Roboto

Pipeline sẽ fallback sang DejaVu / system font nếu không tìm thấy.

---

## 🚀 Chạy pipeline

```bash
# Tạo video + upload (private)
python main.py "Học Python cho người mới bắt đầu"

# Chọn thời lượng và ngôn ngữ
python main.py "Machine Learning là gì?" --duration 15 --lang vi

# Không upload (chỉ tạo file local)
python main.py "Deep Learning" --no-upload --output ./my_video

# Upload public ngay
python main.py "Topic" --privacy public
```

---

## 📁 Cấu trúc project

```
youtube_generator/
├── main.py                  # Entry point
├── config.py                # Tất cả cấu hình
├── requirements.txt
├── client_secrets.json      # ← Bạn tự thêm (YouTube OAuth)
├── modules/
│   ├── script_gen.py        # Claude API → JSON scenes
│   ├── tts.py               # edge-tts / ElevenLabs
│   ├── slide.py             # Pillow → PNG slides
│   ├── video_assembly.py    # MoviePy → MP4
│   ├── subtitle.py          # SRT generator
│   ├── thumbnail.py         # Pillow → thumbnail
│   └── uploader.py          # YouTube Data API v3
├── assets/
│   ├── fonts/               # Roboto-Bold.ttf, Roboto-Regular.ttf
│   └── bg_templates/        # (tùy chọn) ảnh nền custom
└── output/                  # File output tạm
```

---

## ⚙️ Cấu hình nâng cao (`config.py`)

| Tham số | Mặc định | Mô tả |
|---|---|---|
| `TTS_PROVIDER` | `"edge"` | `"edge"` (miễn phí) hoặc `"elevenlabs"` |
| `CLAUDE_MODEL` | `claude-opus-4-5` | Model Claude sử dụng |
| `VIDEO_FPS` | `24` | FPS video output |
| `VIDEO_PRESET` | `"fast"` | FFmpeg preset (fast/medium/slow) |
| `SLIDE_FADE_DURATION` | `0.3` | Fade in/out giữa slides (giây) |

---

## 🔧 TTS Voices

### edge-tts (mặc định, miễn phí)
- **Tiếng Việt**: `vi-VN-HoaiMyNeural` (nữ)
- **Tiếng Anh**: `en-US-JennyNeural` (nữ)

Xem danh sách đầy đủ:
```bash
python -c "import asyncio, edge_tts; asyncio.run(edge_tts.list_voices())"
```

### ElevenLabs (chất lượng cao)
1. Uncomment `# elevenlabs>=1.0.0` trong `requirements.txt`
2. Set `TTS_PROVIDER = "elevenlabs"` trong `config.py`
3. Set `ELEVENLABS_API_KEY` và `ELEVENLABS_VOICE_ID`

---

## 📋 Output files

Sau mỗi lần chạy, thư mục work sẽ có:

```
/tmp/yt_XXXXX/
├── audio/
│   ├── scene_001.mp3
│   ├── scene_002.mp3
│   └── ...
├── slides/
│   ├── slide_001.png
│   ├── slide_002.png
│   └── ...
├── output.mp4        ← Video cuối
├── subtitle.srt      ← Subtitle
└── thumbnail.jpg     ← Thumbnail 1280×720
```

---

## 🐛 Troubleshooting

**`moviepy` lỗi ffmpeg**
```bash
# Ubuntu/Debian
sudo apt install ffmpeg
# macOS
brew install ffmpeg
```

**`edge-tts` lỗi network**
```bash
pip install --upgrade edge-tts
```

**YouTube upload lỗi quota**
- YouTube API có quota ~10,000 units/ngày
- Upload 1 video ≈ 1,600 units
- Tăng quota: Google Cloud Console → Quotas

---

## 📄 License

MIT License — tự do sử dụng, chỉnh sửa.
