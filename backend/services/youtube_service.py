from pathlib import Path
from urllib.parse import urlparse

import yt_dlp



# ==================================================
# PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[2]

AUDIOS_DIR = BASE_DIR / "data" / "audios"

AUDIOS_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


# ==================================================
# VALIDATE YOUTUBE URL
# ==================================================

def is_youtube_url(url: str) -> bool:

    try:

        parsed = urlparse(url)

        hostname = (
            parsed.hostname or ""
        ).lower()

        return (
            hostname == "youtube.com"
            or hostname.endswith(".youtube.com")
            or hostname == "youtu.be"
            or hostname.endswith(".youtu.be")
        )

    except Exception:

        return False


# ==================================================
# DOWNLOAD YOUTUBE AUDIO
# ==================================================

def download_youtube_audio(url: str):

    url = url.strip()

    if not url:
        raise ValueError(
            "YouTube URL is required."
        )

    if not is_youtube_url(url):
        raise ValueError(
            "Please provide a valid YouTube URL."
        )


    # Download audio and convert to MP3.
    #
    # The filename is based on the YouTube title,
    # which will later be used as the lecture title.

    ydl_opts = {

        "format": "bestaudio/best",

        "outtmpl": str(
            AUDIOS_DIR / "%(title)s.%(ext)s"
        ),

        "noplaylist": True,

        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "128",
            }
        ],

        "quiet": False,

        "noprogress": False,
    }


    print()
    print(
        "================================"
    )
    print(
        "Downloading YouTube video..."
    )
    print(
        "================================"
    )

    print(
        f"URL: {url}"
    )


    with yt_dlp.YoutubeDL(
        ydl_opts
    ) as ydl:

        info = ydl.extract_info(
            url,
            download=True
        )


    title = info.get(
        "title",
        "YouTube Lecture"
    )


    video_id = info.get(
        "id",
        ""
    )


    # yt-dlp's prepared filename before
    # post-processing.
    prepared_path = Path(
        ydl.prepare_filename(info)
    )


    # FFmpeg postprocessor changes the
    # extension to .mp3.
    audio_path = prepared_path.with_suffix(
        ".mp3"
    )


    if not audio_path.exists():

        # Fallback: find the newest MP3.
        mp3_files = list(
            AUDIOS_DIR.glob("*.mp3")
        )

        if not mp3_files:

            raise FileNotFoundError(
                "YouTube audio was downloaded "
                "but the MP3 file could not be found."
            )

        audio_path = max(
            mp3_files,
            key=lambda path: path.stat().st_mtime
        )


    print()
    print(
        "YouTube download completed."
    )

    print(
        f"Title: {title}"
    )

    print(
        f"Audio: {audio_path.name}"
    )


    return {
        "title": title,
        "video_id": video_id,
        "url": url,
        "audio_path": str(audio_path),
    }