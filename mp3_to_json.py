import json
import re
import sys
from pathlib import Path

import torch
import whisper


# ==================================================
# PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

AUDIOS_DIR = BASE_DIR / "data" / "audios"

JSONS_DIR = BASE_DIR / "data" / "jsons"

JSONS_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


# ==================================================
# WHISPER DEVICE
# ==================================================

device = (
    "cuda"
    if torch.cuda.is_available()
    else "cpu"
)

print(
    f"Using device: {device}"
)


# ==================================================
# LOAD WHISPER
# ==================================================

print(
    "Loading Whisper model..."
)

model = whisper.load_model(
    "small",
    device=device,
)

print(
    "Whisper model loaded."
)


# ==================================================
# PARSE TITLE
# ==================================================

def parse_audio_name(
    audio_file: Path,
):

    stem = audio_file.stem.strip()

    # Example:
    # 01_Arrays.mp3
    # 1-Binary_Search.mp3

    match = re.match(
        r"^(\d+)[_\-](.+)$",
        stem,
    )

    if match:

        number = match.group(1)

        title = match.group(2).strip()

        return number, title

    # YouTube / arbitrary filename

    return "", stem


# ==================================================
# PROCESS ONE MP3
# ==================================================

def process_one_audio(
    audio_path: Path,
):

    if not audio_path.exists():

        raise FileNotFoundError(
            f"Audio file not found: "
            f"{audio_path}"
        )

    if audio_path.suffix.lower() != ".mp3":

        raise ValueError(
            "Only MP3 files are supported."
        )


    print()
    print(
        "========================================"
    )

    print(
        f"Processing: {audio_path.name}"
    )

    print(
        "========================================"
    )


    number, title = parse_audio_name(
        audio_path
    )


    print(
        f"Number: {number or 'N/A'}"
    )

    print(
        f"Title: {title}"
    )


    # ----------------------------------------------
    # Whisper
    # ----------------------------------------------

    print(
        "Transcribing..."
    )


    result = model.transcribe(

        str(audio_path),

        language="hi",

        task="translate",

        word_timestamps=False,

    )


    chunks = []


    for segment in result["segments"]:

        text = (
            segment.get(
                "text",
                "",
            )
            .strip()
        )


        if not text:
            continue


        chunks.append({

            "number": number,

            "title": title,

            "start": segment.get(
                "start",
                0,
            ),

            "end": segment.get(
                "end",
                0,
            ),

            "text": text,

        })


    # ----------------------------------------------
    # JSON
    # ----------------------------------------------

    output_data = {

        "number": number,

        "title": title,

        "text": result.get(
            "text",
            "",
        ).strip(),

        "chunks": chunks,

    }


    output_file = (
        JSONS_DIR
        / f"{audio_path.stem}.json"
    )


    with open(

        output_file,

        "w",

        encoding="utf-8",

    ) as file:

        json.dump(

            output_data,

            file,

            ensure_ascii=False,

            indent=2,

        )


    print()
    print(
        f"JSON created: "
        f"{output_file}"
    )

    print(
        f"Chunks created: "
        f"{len(chunks)}"
    )


    return output_file


# ==================================================
# MAIN
# ==================================================

if __name__ == "__main__":

    if len(sys.argv) != 2:

        print(
            "Usage:"
        )

        print(
            "python mp3_to_json.py "
            "<mp3_filename>"
        )

        print()
        print(
            "Example:"
        )

        print(
            "python mp3_to_json.py "
            "Welcome_to_Sigma.mp3"
        )

        raise SystemExit(1)


    mp3_filename = sys.argv[1]

    audio_path = (
        AUDIOS_DIR
        / mp3_filename
    )


    process_one_audio(
        audio_path
    )


    print()
    print(
        "MP3 -> JSON COMPLETE"
    )