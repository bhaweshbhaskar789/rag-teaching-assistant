import json
from pathlib import Path

import requests


# ==================================================
# PATHS
# ==================================================

BASE_DIR = Path(
    __file__
).resolve().parents[2]


JSONS_DIR = (
    BASE_DIR / "data" / "jsons"
)


SUMMARIES_DIR = (
    BASE_DIR / "data" / "summaries"
)


SUMMARIES_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


OLLAMA_URL = (
    "http://localhost:11434/api/generate"
)


OLLAMA_MODEL = "llama3.2"


# ==================================================
# READ JSON
# ==================================================

def load_transcript(
    json_path: Path,
):

    if not json_path.exists():

        raise FileNotFoundError(
            f"Transcript not found: "
            f"{json_path}"
        )


    with open(
        json_path,
        "r",
        encoding="utf-8",
    ) as file:

        return json.load(file)


# ==================================================
# BUILD TRANSCRIPT
# ==================================================

def build_transcript(
    data,
):

    chunks = data.get(
        "chunks",
        [],
    )


    if not chunks:
        return ""


    parts = []


    for chunk in chunks:

        start = chunk.get(
            "start",
            0,
        )

        text = str(
            chunk.get(
                "text",
                "",
            )
        ).strip()


        if not text:
            continue


        parts.append(
            f"[{start:.1f}s] {text}"
        )


    return "\n".join(
        parts
    )


# ==================================================
# OLLAMA REQUEST
# ==================================================

def ask_ollama(
    prompt: str,
):

    response = requests.post(
        OLLAMA_URL,

        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
        },

        timeout=600,
    )


    response.raise_for_status()


    data = response.json()


    answer = data.get(
        "response",
        "",
    ).strip()


    if not answer:

        raise RuntimeError(
            "Ollama returned an empty response."
        )


    return answer


# ==================================================
# SUMMARIZE ONE SECTION
# ==================================================

def summarize_section(
    transcript: str,
):

    prompt = f"""
You are an AI teaching assistant for a DSA course.

Summarize the following lecture transcript section.

TRANSCRIPT
==========

{transcript}


INSTRUCTIONS
============

1. Identify the important concepts taught.

2. Explain the concepts briefly and clearly.

3. Preserve the terminology used in the lecture.

4. Do not invent information.

5. Do not mention this prompt.

6. Return only the useful educational summary.
"""


    return ask_ollama(
        prompt
    )


# ==================================================
# FINAL SUMMARY
# ==================================================

def create_final_summary(
    title: str,
    section_summaries,
):

    combined = "\n\n".join(
        [
            f"SECTION {index + 1}\n{summary}"
            for index, summary
            in enumerate(
                section_summaries
            )
        ]
    )


    prompt = f"""
You are an AI Teaching Assistant for a DSA course.

Create a comprehensive but easy-to-read summary
of the lecture below.

LECTURE TITLE
=============

{title}


SECTION SUMMARIES
=================

{combined}


OUTPUT FORMAT
=============

Overview:
Write a concise overview of what the lecture teaches.

Topics Covered:
Give a numbered list of the major topics.

Key Concepts:
Give the important concepts and ideas.

Important Takeaways:
Give the most useful points a student should remember.

INSTRUCTIONS
============

1. Use only the supplied lecture information.

2. Do not invent topics.

3. Combine repeated concepts.

4. Keep the topics in approximate teaching order.

5. Make the summary useful for revision.

6. Do not mention sections, chunks, embeddings,
   retrieval, or this prompt.

7. Do not make the answer unnecessarily long.
"""


    return ask_ollama(
        prompt
    )


# ==================================================
# CREATE SUMMARY FOR ONE JSON
# ==================================================

def create_summary_from_json(
    json_filename: str,
):

    json_path = (
        JSONS_DIR /
        json_filename
    )


    if not json_path.exists():

        raise FileNotFoundError(
            f"JSON file not found: "
            f"{json_path}"
        )


    data = load_transcript(
        json_path
    )


    title = data.get(
        "title",
        json_path.stem,
    )


    transcript = build_transcript(
        data
    )


    if not transcript.strip():

        raise ValueError(
            "Transcript is empty. "
            "Cannot create summary."
        )


    print()
    print(
        "========================================"
    )

    print(
        "CREATING LECTURE SUMMARY"
    )

    print(
        f"Title: {title}"
    )

    print(
        "========================================"
    )


    # ----------------------------------------------
    # Split long transcripts into sections
    # ----------------------------------------------

    max_chars = 12000


    sections = [

        transcript[i:i + max_chars]

        for i in range(
            0,
            len(transcript),
            max_chars,
        )

    ]


    print(
        f"Transcript sections: "
        f"{len(sections)}"
    )


    section_summaries = []


    for index, section in enumerate(
        sections
    ):

        print(
            f"Summarizing section "
            f"{index + 1}/{len(sections)}..."
        )


        summary = summarize_section(
            section
        )


        section_summaries.append(
            summary
        )


    # ----------------------------------------------
    # Final summary
    # ----------------------------------------------

    print(
        "Creating final summary..."
    )


    final_summary = create_final_summary(
        title,
        section_summaries,
    )


    # ----------------------------------------------
    # Save
    # ----------------------------------------------

    output_data = {

        "title": title,

        "summary": final_summary,

        "source_json": json_filename,

    }


    output_file = (
        SUMMARIES_DIR /
        f"{json_path.stem}.json"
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
        f"Summary saved: "
        f"{output_file}"
    )


    return output_data


# ==================================================
# MAIN
# ==================================================

if __name__ == "__main__":

    import sys


    if len(sys.argv) != 2:

        print(
            "Usage:"
        )

        print(
            "python summary_service.py "
            "<json_filename>"
        )

        raise SystemExit(1)


    create_summary_from_json(
        sys.argv[1]
    )