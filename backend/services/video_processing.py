import subprocess
from pathlib import Path


# ==================================================
# PATHS
# ==================================================

BASE_DIR = (
    Path(__file__).resolve().parents[2]
)


VIDEOS_DIR = (
    BASE_DIR / "data" / "videos"
)

AUDIOS_DIR = (
    BASE_DIR / "data" / "audios"
)

JSONS_DIR = (
    BASE_DIR / "data" / "jsons"
)


VIDEO_SCRIPT = (
    BASE_DIR / "video_to_mp3.py"
)

JSON_SCRIPT = (
    BASE_DIR / "mp3_to_json.py"
)

EMBEDDING_SCRIPT = (
    BASE_DIR / "preprocess_json.py"
)


PYTHON_EXE = (
    BASE_DIR
    / ".venv311"
    / "Scripts"
    / "python.exe"
)


# ==================================================
# RUN SCRIPT
# ==================================================

def run_script(
    script_path: Path,
    *args,
):

    print()
    print(
        "================================"
    )

    print(
        f"Running: {script_path.name}"
    )

    if args:

        print(
            f"Arguments: {args}"
        )

    print(
        "================================"
    )


    if not PYTHON_EXE.exists():

        raise FileNotFoundError(
            f"Python environment not found:\n"
            f"{PYTHON_EXE}"
        )


    if not script_path.exists():

        raise FileNotFoundError(
            f"Script not found:\n"
            f"{script_path}"
        )


    command = [
        str(PYTHON_EXE),
        str(script_path),
        *args,
    ]


    result = subprocess.run(
        command,
        cwd=str(BASE_DIR),
        capture_output=True,
        text=True,
    )


    if result.stdout:

        print(
            result.stdout
        )


    if result.stderr:

        print(
            result.stderr
        )


    if result.returncode != 0:

        raise RuntimeError(
            f"{script_path.name} failed.\n\n"
            f"{result.stderr}"
        )


    print(
        f"{script_path.name} completed successfully."
    )


    return result.stdout


# ==================================================
# FIND GENERATED MP3
# ==================================================

def find_generated_mp3(
    video_path: Path,
):

    exact_mp3 = (
        AUDIOS_DIR
        / f"{video_path.stem}.mp3"
    )


    # ----------------------------------------------
    # First try exact expected filename
    # ----------------------------------------------

    if exact_mp3.exists():

        return exact_mp3


    # ----------------------------------------------
    # Fallback: find MP3s beginning with same stem
    # ----------------------------------------------

    candidates = list(
        AUDIOS_DIR.glob(
            f"{video_path.stem}*.mp3"
        )
    )


    if candidates:

        # Latest modified candidate
        candidates.sort(
            key=lambda path:
                path.stat().st_mtime,
            reverse=True,
        )

        return candidates[0]


    # ----------------------------------------------
    # Nothing found
    # ----------------------------------------------

    existing_mp3s = [
        path.name
        for path in AUDIOS_DIR.glob(
            "*.mp3"
        )
    ]


    raise FileNotFoundError(
        "FFmpeg completed, but no matching "
        f"MP3 was found for:\n"
        f"{video_path.name}\n\n"
        f"Available MP3 files:\n"
        f"{existing_mp3s}"
    )


# ==================================================
# RELOAD RAG
# ==================================================

def reload_rag():

    print()
    print(
        "Reloading latest embeddings..."
    )


    from services.rag_service import (
        load_embeddings,
    )


    load_embeddings()


    print(
        "Latest embeddings loaded into RAG."
    )


# ==================================================
# CREATE SUMMARY
# ==================================================

def create_summary(
    json_filename: str,
):

    print()
    print(
        f"Creating AI summary for:"
    )

    print(
        json_filename
    )


    from services.summary_service import (
        create_summary_from_json,
    )


    create_summary_from_json(
        json_filename
    )


    print(
        "Lecture summary created."
    )


# ==================================================
# PROCESS ONE LOCAL VIDEO
# ==================================================

def process_video(
    video_filename: str,
):

    print()
    print(
        "========================================"
    )

    print(
        "PROCESSING ONE VIDEO"
    )

    print(
        "========================================"
    )

    print(
        f"Video: {video_filename}"
    )


    video_path = (
        VIDEOS_DIR
        / video_filename
    )


    if not video_path.exists():

        raise FileNotFoundError(
            f"Video not found:\n"
            f"{video_path}"
        )


    # ==================================================
    # STEP 1
    # ==================================================

    print()
    print(
        "STEP 1/4"
    )

    print(
        "Video -> MP3"
    )


    run_script(
        VIDEO_SCRIPT,
        video_filename,
    )


    # ----------------------------------------------
    # IMPORTANT:
    # Do NOT manually construct _mp4.mp3
    # ----------------------------------------------

    audio_path = find_generated_mp3(
        video_path
    )


    audio_filename = (
        audio_path.name
    )


    print()
    print(
        "Actual MP3 found:"
    )

    print(
        audio_filename
    )


    # ==================================================
    # STEP 2
    # ==================================================

    print()
    print(
        "STEP 2/4"
    )

    print(
        "MP3 -> JSON"
    )


    run_script(
        JSON_SCRIPT,
        audio_filename,
    )


    json_filename = (
        f"{audio_path.stem}.json"
    )


    json_path = (
        JSONS_DIR
        / json_filename
    )


    if not json_path.exists():

        raise FileNotFoundError(
            f"JSON was not created:\n"
            f"{json_path}"
        )


    print()
    print(
        "JSON created:"
    )

    print(
        json_filename
    )


    # ==================================================
    # STEP 3
    # ==================================================

    print()
    print(
        "STEP 3/4"
    )

    print(
        "Creating AI summary"
    )


    create_summary(
        json_filename
    )


    # ==================================================
    # STEP 4
    # ==================================================

    print()
    print(
        "STEP 4/4"
    )

    print(
        "JSON -> Embeddings"
    )


    run_script(
        EMBEDDING_SCRIPT,
        json_filename,
    )


    # ==================================================
    # RELOAD
    # ==================================================

    reload_rag()


    print()
    print(
        "========================================"
    )

    print(
        "VIDEO PROCESSING COMPLETE"
    )

    print(
        "========================================"
    )


# ==================================================
# PROCESS ONE YOUTUBE AUDIO
# ==================================================

def process_youtube_audio(
    audio_filename: str,
):

    print()
    print(
        "========================================"
    )

    print(
        "PROCESSING ONE YOUTUBE VIDEO"
    )

    print(
        "========================================"
    )


    audio_path = (
        AUDIOS_DIR
        / audio_filename
    )


    if not audio_path.exists():

        raise FileNotFoundError(
            f"YouTube MP3 not found:\n"
            f"{audio_path}"
        )


    # ==================================================
    # STEP 1
    # ==================================================

    print()
    print(
        "STEP 1/3"
    )

    print(
        "MP3 -> JSON"
    )


    run_script(
        JSON_SCRIPT,
        audio_filename,
    )


    json_filename = (
        f"{audio_path.stem}.json"
    )


    # ==================================================
    # STEP 2
    # ==================================================

    print()
    print(
        "STEP 2/3"
    )

    print(
        "Creating AI summary"
    )


    create_summary(
        json_filename
    )


    # ==================================================
    # STEP 3
    # ==================================================

    print()
    print(
        "STEP 3/3"
    )

    print(
        "JSON -> Embeddings"
    )


    run_script(
        EMBEDDING_SCRIPT,
        json_filename,
    )


    reload_rag()


    print()
    print(
        "========================================"
    )

    print(
        "YOUTUBE PROCESSING COMPLETE"
    )

    print(
        "========================================"
    )