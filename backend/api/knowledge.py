import json
from pathlib import Path

from fastapi import (
    APIRouter,
    HTTPException,
)


router = APIRouter(
    prefix="/api/knowledge",
    tags=["Knowledge Base"],
)


# ==================================================
# PATHS
# ==================================================

BASE_DIR = (
    Path(__file__).resolve().parents[2]
)


JSONS_DIR = (
    BASE_DIR / "data" / "jsons"
)


SUMMARIES_DIR = (
    BASE_DIR / "data" / "summaries"
)


JSONS_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


SUMMARIES_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


# ==================================================
# HELPERS
# ==================================================

def read_json(
    path: Path,
):

    try:

        with open(
            path,
            "r",
            encoding="utf-8",
        ) as file:

            return json.load(file)

    except Exception as error:

        print(
            f"Could not read {path}: "
            f"{error}"
        )

        return {}


# ==================================================
# KNOWLEDGE BASE
# ==================================================

@router.get("")
def get_knowledge_base():

    documents = []


    for json_file in JSONS_DIR.glob(
        "*.json"
    ):

        data = read_json(
            json_file
        )


        if not data:
            continue


        chunks = data.get(
            "chunks",
            []
        )


        title = data.get(
            "title",
            json_file.stem,
        )


        summary_file = (
            SUMMARIES_DIR /
            f"{json_file.stem}.json"
        )


        has_summary = (
            summary_file.exists()
        )


        documents.append({

            "id":
                json_file.stem,

            "title":
                title,

            "filename":
                json_file.name,

            "total_chunks":
                len(chunks),

            "duration":
                (
                    chunks[-1].get(
                        "end",
                        0,
                    )
                    if chunks
                    else 0
                ),

            "has_summary":
                has_summary,

            "summary":
                (
                    read_json(
                        summary_file
                    ).get(
                        "summary",
                        "",
                    )
                    if has_summary
                    else ""
                ),

        })


    documents.sort(
        key=lambda item:
            item["title"].lower()
    )


    return {

        "documents":
            documents,

        "total_documents":
            len(documents),

    }


# ==================================================
# INDIVIDUAL LECTURE
# ==================================================

@router.get("/{document_id}")
def get_document(
    document_id: str,
):

    json_file = (
        JSONS_DIR /
        f"{document_id}.json"
    )


    if not json_file.exists():

        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )


    data = read_json(
        json_file
    )


    if not data:

        raise HTTPException(
            status_code=500,
            detail="Could not read document.",
        )


    # ----------------------------------------------
    # Summary
    # ----------------------------------------------

    summary_file = (
        SUMMARIES_DIR /
        f"{document_id}.json"
    )


    summary_data = {}


    if summary_file.exists():

        summary_data = (
            read_json(
                summary_file
            )
        )


    return {

        **data,

        "summary":
            summary_data.get(
                "summary",
                "",
            ),

        "has_summary":
            bool(
                summary_data.get(
                    "summary",
                    "",
                )
            ),

    }