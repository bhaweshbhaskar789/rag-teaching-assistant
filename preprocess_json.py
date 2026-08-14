import json
import sys
from pathlib import Path

import joblib
import pandas as pd
import requests


# ==================================================
# PATHS
# ==================================================

BASE_DIR = (
    Path(__file__).resolve().parent
)

JSONS_DIR = (
    BASE_DIR / "data" / "jsons"
)

EMBEDDINGS_FILE = (
    BASE_DIR / "data" / "embeddings.joblib"
)


# ==================================================
# OLLAMA EMBEDDING
# ==================================================

def create_embeddings(
    text_list,
):

    response = requests.post(

        "http://localhost:11434/api/embed",

        json={
            "model": "bge-m3",
            "input": text_list,
        },

        timeout=300,

    )


    response.raise_for_status()


    data = response.json()


    return data["embeddings"]


# ==================================================
# LOAD EXISTING DATA
# ==================================================

def load_existing_dataframe():

    if not EMBEDDINGS_FILE.exists():

        return pd.DataFrame()


    return joblib.load(
        EMBEDDINGS_FILE
    )


# ==================================================
# PROCESS ONE JSON
# ==================================================

def process_one_json(
    json_path: Path,
):

    if not json_path.exists():

        raise FileNotFoundError(
            f"JSON not found: "
            f"{json_path}"
        )


    print()
    print(
        "========================================"
    )

    print(
        f"Processing JSON: "
        f"{json_path.name}"
    )

    print(
        "========================================"
    )


    with open(

        json_path,

        "r",

        encoding="utf-8",

    ) as file:

        content = json.load(
            file
        )


    chunks = content.get(
        "chunks",
        [],
    )


    if not chunks:

        print(
            "No chunks found."
        )

        return


    texts = [

        chunk.get(
            "text",
            "",
        )

        for chunk in chunks

    ]


    print(
        f"Creating embeddings for "
        f"{len(texts)} chunks..."
    )


    embeddings = create_embeddings(
        texts
    )


    new_records = []


    for index, chunk in enumerate(
        chunks
    ):

        record = dict(
            chunk
        )


        record["embedding"] = (
            embeddings[index]
        )


        new_records.append(
            record
        )


    new_df = pd.DataFrame.from_records(
        new_records
    )


    # ==================================================
    # EXISTING DATA
    # ==================================================

    old_df = (
        load_existing_dataframe()
    )


    if not old_df.empty:

        # Remove old version of the same
        # lecture if it already exists.

        lecture_title = content.get(
            "title",
            json_path.stem,
        )


        if "title" in old_df.columns:

            old_df = old_df[
                old_df["title"].astype(str)
                != str(lecture_title)
            ]


        final_df = pd.concat(

            [
                old_df,
                new_df,
            ],

            ignore_index=True,

        )

    else:

        final_df = new_df


    # ==================================================
    # CHUNK IDS
    # ==================================================

    final_df["chunk_id"] = range(
        len(final_df)
    )


    # ==================================================
    # SAVE
    # ==================================================

    joblib.dump(

        final_df,

        EMBEDDINGS_FILE,

    )


    print()
    print(
        f"Embeddings updated."
    )

    print(
        f"Total chunks now: "
        f"{len(final_df)}"
    )

    print(
        f"Saved to: "
        f"{EMBEDDINGS_FILE}"
    )


# ==================================================
# MAIN
# ==================================================

if __name__ == "__main__":

    if len(sys.argv) != 2:

        print(
            "Usage:"
        )

        print(
            "python preprocess_json.py "
            "<json_filename>"
        )

        print()
        print(
            "Example:"
        )

        print(
            "python preprocess_json.py "
            "Welcome_to_Sigma.json"
        )

        raise SystemExit(1)


    json_filename = sys.argv[1]

    json_path = (
        JSONS_DIR
        / json_filename
    )


    process_one_json(
        json_path
    )


    print()
    print(
        "JSON -> EMBEDDINGS COMPLETE"
    )