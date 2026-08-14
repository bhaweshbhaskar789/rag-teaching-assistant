import subprocess
from pathlib import Path


# ==================================================
# PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

VIDEOS_DIR = BASE_DIR / "data" / "videos"
AUDIOS_DIR = BASE_DIR / "data" / "audios"


AUDIOS_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


# ==================================================
# CONVERT ONE VIDEO
# ==================================================

def convert_video(
    video_path: Path,
):

    if not video_path.exists():

        raise FileNotFoundError(
            f"Video not found: {video_path}"
        )


    if (
        video_path.suffix.lower()
        not in {
            ".mp4",
            ".mkv",
            ".mov",
            ".avi",
            ".webm",
        }
    ):

        raise ValueError(
            "Unsupported video format."
        )


    # IMPORTANT:
    # Keep exactly the same filename stem.
    #
    # Example:
    # 05) AdaBoost (Intuition).mp4
    #
    # becomes:
    # 05) AdaBoost (Intuition).mp3

    output_file = (
        AUDIOS_DIR
        / f"{video_path.stem}.mp3"
    )


    print()
    print(
        "========================================"
    )

    print(
        f"Converting: {video_path.name}"
    )

    print(
        f"Output: {output_file.name}"
    )

    print(
        "========================================"
    )


    result = subprocess.run(
        [
            "ffmpeg",
            "-y",

            "-i",
            str(video_path),

            "-vn",

            "-acodec",
            "libmp3lame",

            "-b:a",
            "128k",

            str(output_file),
        ],

        capture_output=True,

        text=True,
    )


    if result.returncode != 0:

        print(
            result.stderr
        )

        raise RuntimeError(
            f"FFmpeg failed for "
            f"{video_path.name}"
        )


    if not output_file.exists():

        raise FileNotFoundError(
            "FFmpeg completed but "
            f"MP3 was not created: "
            f"{output_file}"
        )


    print(
        "SUCCESS"
    )

    print(
        f"Created: {output_file}"
    )


    return output_file


# ==================================================
# CLI MODE
# ==================================================

if __name__ == "__main__":

    import sys


    # New pipeline:
    #
    # python video_to_mp3.py "lecture.mp4"
    #
    # Only that video is processed.

    if len(sys.argv) == 2:

        video_filename = sys.argv[1]

        video_path = (
            VIDEOS_DIR
            / video_filename
        )

        convert_video(
            video_path
        )

    else:

        # Backward-compatible mode:
        # process all videos if no filename
        # is supplied.

        print(
            "No specific video supplied."
        )

        print(
            "Processing all videos..."
        )


        for video_file in (
            VIDEOS_DIR.iterdir()
        ):

            if not video_file.is_file():
                continue


            if (
                video_file.suffix.lower()
                not in {
                    ".mp4",
                    ".mkv",
                    ".mov",
                    ".avi",
                    ".webm",
                }
            ):
                continue


            try:

                convert_video(
                    video_file
                )

            except Exception as error:

                print(
                    f"FAILED: "
                    f"{video_file.name}"
                )

                print(
                    error
                )