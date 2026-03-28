"""
uploader.py — Upload video lên YouTube (Data API v3)
Lần đầu chạy sẽ mở browser để xác thực OAuth2.
"""

import os
import pickle

from config import config

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def get_credentials():
    """
    Lấy OAuth2 credentials, refresh nếu hết hạn.
    Lưu token vào file để tái sử dụng.
    """
    from google.auth.transport.requests import Request
    from google_auth_oauthlib.flow import InstalledAppFlow

    creds = None

    if os.path.exists(config.YOUTUBE_TOKEN_PATH):
        with open(config.YOUTUBE_TOKEN_PATH, "rb") as f:
            creds = pickle.load(f)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(config.YOUTUBE_CLIENT_SECRETS):
                raise FileNotFoundError(
                    f"Không tìm thấy {config.YOUTUBE_CLIENT_SECRETS}!\n"
                    "Tải về từ: Google Cloud Console → APIs & Services → Credentials"
                )
            flow = InstalledAppFlow.from_client_secrets_file(
                config.YOUTUBE_CLIENT_SECRETS, SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open(config.YOUTUBE_TOKEN_PATH, "wb") as f:
            pickle.dump(creds, f)

    return creds


def upload_video(
    video_path: str,
    title: str,
    description: str,
    tags: list,
    thumbnail_path: str = None,
    privacy: str = "private",
    language: str = "vi",
) -> str:
    """
    Upload video lên YouTube.

    Args:
        video_path: Đường dẫn file .mp4
        title: Tiêu đề video (tối đa 100 ký tự)
        description: Mô tả (tối đa 5000 ký tự)
        tags: Danh sách tags
        thumbnail_path: Đường dẫn ảnh thumbnail JPEG (tùy chọn)
        privacy: "private" | "unlisted" | "public"
        language: Ngôn ngữ chính của video

    Returns:
        str: YouTube video ID
    """
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    creds = get_credentials()
    youtube = build("youtube", "v3", credentials=creds)

    body = {
        "snippet": {
            "title": title[:100],
            "description": description[:5000],
            "tags": tags[:500],
            "categoryId": config.YOUTUBE_CATEGORY_ID,
            "defaultLanguage": language,
            "defaultAudioLanguage": language,
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(
        video_path,
        mimetype="video/mp4",
        chunksize=256 * 1024,  # 256KB chunks
        resumable=True,
    )

    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
    )

    # Resumable upload với progress
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            pct = int(status.progress() * 100)
            print(f"      Upload: {pct}%", end="\r")

    video_id = response["id"]
    print(f"      Upload: 100% — video ID: {video_id}")

    # Set thumbnail
    if thumbnail_path and os.path.exists(thumbnail_path):
        youtube.thumbnails().set(
            videoId=video_id,
            media_body=MediaFileUpload(thumbnail_path),
        ).execute()
        print("      Thumbnail set ✓")

    return video_id
