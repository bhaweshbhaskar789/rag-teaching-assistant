from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.chat import router as chat_router
from api.videos import router as videos_router
from api.knowledge import router as knowledge_router
from api.settings import router as settings_router


app = FastAPI(
    title="RAG Teaching Assistant"
)


app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173"
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


@app.get("/")
def root():

    return {
        "message":
        "RAG Teaching Assistant backend is running"
    }


@app.get("/api/health")
def health():

    return {
        "status": "ok"
    }


app.include_router(
    chat_router
)

app.include_router(
    videos_router
)

app.include_router(
    knowledge_router
)

app.include_router(
    settings_router
)