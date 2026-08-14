import requests

from fastapi import APIRouter


router = APIRouter(
    prefix="/api/settings",
    tags=["Settings"],
)


@router.get("")
def get_settings():

    ollama_status = "Offline"

    try:

        response = requests.get(
            "http://localhost:11434/api/tags",
            timeout=5,
        )

        if response.ok:
            ollama_status = "Online"

    except Exception:
        ollama_status = "Offline"


    return {

        "backend": {
            "status": "Online"
        },

        "ollama": {
            "status": ollama_status
        },

        "embedding_model": "bge-m3",

        "llm_model": "llama3.2",

        "vector_store": "embeddings.joblib",

        "transcription_model": "whisper-small",

    }