from pathlib import Path
import json
import re

from fastapi import (
    APIRouter,
    BackgroundTasks,
    File,
    HTTPException,
    UploadFile,
)

from pydantic import BaseModel

import joblib


from services.video_processing import (
    process_video,
    process_youtube_audio,
)

from services.youtube_service import (
    download_youtube_audio,
)


router = APIRouter(
    prefix="/api/videos",
    tags=["Videos"],
)


# ==================================================
# PATHS
# ==================================================

BASE_DIR = Path(
    __file__
).resolve().parents[2]


VIDEOS_DIR = (
    BASE_DIR / "data" / "videos"
)

AUDIOS_DIR = (
    BASE_DIR / "data" / "audios"
)

JSONS_DIR = (
    BASE_DIR / "data" / "jsons"
)

SUMMARIES_DIR = (
    BASE_DIR / "data" / "summaries"
)

EMBEDDINGS_FILE = (
    BASE_DIR / "data" / "embeddings.joblib"
)


VIDEOS_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

AUDIOS_DIR.mkdir(
    parents=True,
    exist_ok=True,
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
# CONSTANTS
# ==================================================

LOCAL_VIDEO_EXTENSIONS = {
    ".mp4",
    ".mkv",
    ".mov",
    ".avi",
    ".webm",
}


# ==================================================
# PROCESSING STATUS
# ==================================================

processing_status = {
    "status": "idle",
    "message": "No processing job",
    "filename": None,
    "source": None,
}


# ==================================================
# YOUTUBE REQUEST
# ==================================================

class YouTubeRequest(BaseModel):
    url: str


# ==================================================
# BASIC HELPERS
# ==================================================

def read_json(
    json_file: Path,
):

    try:

        with open(
            json_file,
            "r",
            encoding="utf-8",
        ) as file:

            return json.load(file)

    except Exception as error:

        print(
            f"Could not read JSON "
            f"{json_file}: {error}"
        )

        return {}


def normalize_text(
    value: str,
):

    """
    Makes comparison safer for filenames/titles.

    Example:
    '05) AdaBoost (Intuition)'
    '05)  AdaBoost   (Intuition)'
    become comparable.
    """

    value = str(
        value or ""
    ).strip().lower()

    value = re.sub(
        r"\s+",
        " ",
        value,
    )

    return value


def get_stem(
    value: str,
):

    """
    Safely remove a file extension.
    """

    try:

        return Path(
            str(value)
        ).stem

    except Exception:

        return str(value)


# ==================================================
# FIND LECTURE
# ==================================================

def find_lecture_files(
    requested_id: str,
):
    """
    Resolve a lecture using:
    1. exact JSON stem
    2. JSON title
    3. JSON prefix
    4. local video stem
    5. audio stem
    6. summary stem
    7. normalized title
    """

    requested_id = str(
        requested_id or ""
    ).strip()


    requested_stem = get_stem(
        requested_id
    )


    requested_normalized = normalize_text(
        requested_stem
    )


    # --------------------------------------------------
    # Search all known files
    # --------------------------------------------------

    json_files = list(
        JSONS_DIR.glob("*.json")
    )

    video_files = []

    for extension in LOCAL_VIDEO_EXTENSIONS:

        video_files.extend(
            VIDEOS_DIR.glob(
                f"*{extension}"
            )
        )


    audio_files = list(
        AUDIOS_DIR.glob(
            "*.mp3"
        )
    )


    summary_files = list(
        SUMMARIES_DIR.glob(
            "*.json"
        )
    )


    # --------------------------------------------------
    # Candidate information
    # --------------------------------------------------

    best_json = None
    best_title = ""
    best_score = -1


    # ==================================================
    # JSON SEARCH
    # ==================================================

    for json_file in json_files:

        stem = json_file.stem

        data = read_json(
            json_file
        )

        title = str(
            data.get(
                "title",
                "",
            )
        ).strip()


        normalized_stem = normalize_text(
            stem
        )

        normalized_title = normalize_text(
            title
        )


        score = -1


        # Exact stem
        if normalized_stem == requested_normalized:

            score = 100


        # Exact title
        elif normalized_title == requested_normalized:

            score = 95


        # Stem starts with requested value
        elif normalized_stem.startswith(
            requested_normalized
        ):

            score = 80


        # Title starts with requested value
        elif normalized_title.startswith(
            requested_normalized
        ):

            score = 75


        # Requested value appears in stem
        elif requested_normalized in normalized_stem:

            score = 60


        # Requested value appears in title
        elif requested_normalized in normalized_title:

            score = 55


        if score > best_score:

            best_score = score

            best_json = json_file

            best_title = (
                title or stem
            )


    # ==================================================
    # IF JSON FOUND
    # ==================================================

    if best_json is not None:

        lecture_stem = (
            best_json.stem
        )


        return {
            "json_file": best_json,
            "title": best_title,
            "stem": lecture_stem,
        }


    # ==================================================
    # NO JSON FOUND
    # FALLBACK TO VIDEO/AUDIO/SUMMARY
    # ==================================================

    all_files = []

    all_files.extend(
        video_files
    )

    all_files.extend(
        audio_files
    )

    all_files.extend(
        summary_files
    )


    for file in all_files:

        stem = file.stem

        normalized_stem = normalize_text(
            stem
        )


        if (
            normalized_stem
            == requested_normalized
        ):

            return {
                "json_file": None,
                "title": stem,
                "stem": stem,
            }


    # Prefix fallback

    for file in all_files:

        stem = file.stem

        normalized_stem = normalize_text(
            stem
        )


        if normalized_stem.startswith(
            requested_normalized
        ):

            return {
                "json_file": None,
                "title": stem,
                "stem": stem,
            }


    # Nothing found

    return None


# ==================================================
# DELETE EMBEDDINGS
# ==================================================

def remove_embeddings_for_title(
    title: str,
):

    if not EMBEDDINGS_FILE.exists():

        print(
            "No embeddings.joblib found."
        )

        return


    try:

        df = joblib.load(
            EMBEDDINGS_FILE
        )


        if df is None:

            return


        if df.empty:

            print(
                "Embeddings dataframe is empty."
            )

            return


        if "title" not in df.columns:

            print(
                "'title' column not found "
                "in embeddings."
            )

            return


        target = normalize_text(
            title
        )


        titles = (
            df["title"]
            .astype(str)
            .apply(normalize_text)
        )


        mask_to_remove = (
            titles == target
        )


        removed_count = int(
            mask_to_remove.sum()
        )


        if removed_count == 0:

            print(
                f"No embeddings matched "
                f"title: {title}"
            )

            return


        df = df[
            ~mask_to_remove
        ].copy()


        # Recreate chunk IDs
        if not df.empty:

            df["chunk_id"] = range(
                len(df)
            )


        joblib.dump(
            df,
            EMBEDDINGS_FILE,
        )


        print(
            f"Removed {removed_count} "
            f"embedding chunks for:"
        )

        print(
            f"  {title}"
        )


    except Exception as error:

        raise RuntimeError(
            "Could not update embeddings: "
            f"{error}"
        )


# ==================================================
# RELOAD RAG
# ==================================================

def reload_rag():

    try:

        from services.rag_service import (
            load_embeddings,
        )

        load_embeddings()

        print(
            "RAG embeddings reloaded."
        )

    except Exception as error:

        print(
            "RAG reload failed:",
            error,
        )


# ==================================================
# LOCAL VIDEO PROCESSING
# ==================================================

def process_uploaded_video(
    filename: str,
):

    global processing_status


    try:

        processing_status = {

            "status": "processing",

            "message":
                "Processing uploaded video...",

            "filename": filename,

            "source": "upload",

        }


        process_video(
            filename
        )


        processing_status = {

            "status": "completed",

            "message":
                "Video processed successfully.",

            "filename": filename,

            "source": "upload",

        }


    except Exception as error:

        print(
            "VIDEO PROCESSING ERROR:"
        )

        print(
            error
        )


        processing_status = {

            "status": "error",

            "message": str(error),

            "filename": filename,

            "source": "upload",

        }


# ==================================================
# YOUTUBE PROCESSING
# ==================================================

def process_uploaded_youtube(
    url: str,
):

    global processing_status


    try:

        processing_status = {

            "status": "processing",

            "message":
                "Downloading YouTube video...",

            "filename": url,

            "source": "youtube",

        }


        result = (
            download_youtube_audio(
                url
            )
        )


        title = result[
            "title"
        ]


        audio_path = Path(
            result[
                "audio_path"
            ]
        )


        audio_filename = (
            audio_path.name
        )


        processing_status = {

            "status": "processing",

            "message":
                "Transcribing and indexing YouTube video...",

            "filename": title,

            "source": "youtube",

        }


        process_youtube_audio(
            audio_filename
        )


        processing_status = {

            "status": "completed",

            "message":
                "YouTube video processed successfully.",

            "filename": title,

            "source": "youtube",

        }


    except Exception as error:

        print(
            "YOUTUBE PROCESSING ERROR:"
        )

        print(
            error
        )


        processing_status = {

            "status": "error",

            "message": str(error),

            "filename": url,

            "source": "youtube",

        }


# ==================================================
# UPLOAD VIDEO
# ==================================================

@router.post("/upload")
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
):

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="No file selected.",
        )


    extension = (
        Path(file.filename)
        .suffix
        .lower()
    )


    if (
        extension
        not in LOCAL_VIDEO_EXTENSIONS
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported video format. "
                "Allowed: mp4, mkv, mov, avi, webm."
            ),
        )


    filename = Path(
        file.filename
    ).name


    output_path = (
        VIDEOS_DIR / filename
    )


    try:

        with open(
            output_path,
            "wb",
        ) as output_file:

            while True:

                chunk = await file.read(
                    1024 * 1024
                )


                if not chunk:
                    break


                output_file.write(
                    chunk
                )


    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=(
                f"Could not save video: "
                f"{error}"
            ),
        )


    processing_status.update({

        "status":
            "queued",

        "message":
            "Video uploaded. Processing started.",

        "filename":
            filename,

        "source":
            "upload",

    })


    background_tasks.add_task(
        process_uploaded_video,
        filename,
    )


    return {

        "message":
            "Video uploaded successfully.",

        "filename":
            filename,

        "status":
            "queued",

    }


# ==================================================
# YOUTUBE
# ==================================================

@router.post("/youtube")
async def process_youtube(
    request: YouTubeRequest,
    background_tasks: BackgroundTasks,
):

    url = request.url.strip()


    if not url:

        raise HTTPException(
            status_code=400,
            detail="YouTube URL is required.",
        )


    processing_status.update({

        "status":
            "queued",

        "message":
            "YouTube processing started.",

        "filename":
            url,

        "source":
            "youtube",

    })


    background_tasks.add_task(
        process_uploaded_youtube,
        url,
    )


    return {

        "message":
            "YouTube video processing started.",

        "url":
            url,

        "status":
            "queued",

    }


# ==================================================
# STATUS
# ==================================================

@router.get("/status")
def get_video_status():

    return processing_status


# ==================================================
# LIST VIDEOS
# ==================================================

@router.get("")
def get_videos():

    videos = []

    local_video_stems = set()


    # --------------------------------------------------
    # LOCAL VIDEOS
    # --------------------------------------------------

    for video_file in (
        VIDEOS_DIR.iterdir()
    ):

        if not video_file.is_file():
            continue


        if (
            video_file.suffix.lower()
            not in LOCAL_VIDEO_EXTENSIONS
        ):

            continue


        local_video_stems.add(
            video_file.stem
        )


        matching_jsons = list(
            JSONS_DIR.glob(
                f"{video_file.stem}*.json"
            )
        )


        chunks = []

        document_data = {}


        for json_file in matching_jsons:

            data = read_json(
                json_file
            )


            if data:

                document_data = data

                chunks.extend(
                    data.get(
                        "chunks",
                        [],
                    )
                )


        title = (
            document_data.get(
                "title",
                video_file.stem,
            )
        )


        if matching_jsons:

            status = "Ready"

        elif (

            processing_status.get(
                "filename"
            )
            == video_file.name

            and processing_status.get(
                "status"
            )
            in {
                "queued",
                "processing",
            }

        ):

            status = "Processing"

        else:

            status = "Uploaded"


        videos.append({

            "id":
                video_file.stem,

            "filename":
                video_file.name,

            "title":
                title,

            "status":
                status,

            "source":
                "upload",

            "size_mb":
                round(
                    video_file.stat().st_size
                    / (1024 * 1024),
                    2,
                ),

            "modified":
                video_file.stat().st_mtime,

            "chunks":
                len(chunks),

        })


    # --------------------------------------------------
    # YOUTUBE / AUDIO-ONLY
    # --------------------------------------------------

    for json_file in (
        JSONS_DIR.glob("*.json")
    ):

        if json_file.stem in local_video_stems:

            continue


        data = read_json(
            json_file
        )


        if not data:

            continue


        chunks = data.get(
            "chunks",
            [],
        )


        title = data.get(
            "title",
            json_file.stem,
        )


        status = "Ready"


        videos.append({

            "id":
                json_file.stem,

            "filename":
                json_file.name,

            "title":
                title,

            "status":
                status,

            "source":
                "youtube",

            "size_mb":
                0,

            "modified":
                json_file.stat().st_mtime,

            "chunks":
                len(chunks),

        })


    # --------------------------------------------------
    # SORT
    # --------------------------------------------------

    videos.sort(
        key=lambda item:
            item["modified"],
        reverse=True,
    )


    return {

        "videos":
            videos,

        "total":
            len(videos),

    }


# ==================================================
# STATS
# ==================================================

@router.get("/stats")
def get_video_stats():

    data = get_videos()


    videos = data.get(
        "videos",
        []
    )


    total_videos = len(
        videos
    )


    processed_videos = sum(

        1

        for video in videos

        if video.get(
            "status"
        ) == "Ready"

    )


    total_chunks = 0


    if EMBEDDINGS_FILE.exists():

        try:

            df = joblib.load(
                EMBEDDINGS_FILE
            )


            if df is not None:

                total_chunks = len(
                    df
                )

        except Exception as error:

            print(
                "Could not load embeddings:",
                error,
            )


    return {

        "total_videos":
            total_videos,

        "processed_videos":
            processed_videos,

        "knowledge_chunks":
            total_chunks,

    }


# ==================================================
# DELETE LECTURE
# ==================================================

@router.delete("/{lecture_id:path}")
def delete_lecture(
    lecture_id: str,
):

    """
    Very robust delete endpoint.

    The incoming ID can be:
        05) AdaBoost (Intuition)
        05) AdaBoost (Intuition).json
        YouTube Title
        JSON stem
        local video stem

    We resolve the actual lecture first and then
    remove every associated file.
    """

    print()
    print(
        "========================================"
    )

    print(
        "DELETE LECTURE REQUEST"
    )

    print(
        f"Raw lecture_id: {lecture_id}"
    )

    print(
        "========================================"
    )


    lecture = find_lecture_files(
        lecture_id
    )


    if lecture is None:

        print(
            "No lecture could be resolved."
        )


        # Show useful diagnostics
        print(
            "Available JSON files:"
        )


        for file in (
            JSONS_DIR.glob("*.json")
        ):

            print(
                f"  - {file.name}"
            )


        raise HTTPException(
            status_code=404,
            detail=(
                f"Lecture not found: "
                f"{lecture_id}"
            ),
        )


    json_file = (
        lecture["json_file"]
    )

    title = (
        lecture["title"]
    )

    lecture_stem = (
        lecture["stem"]
    )


    print(
        f"Resolved title: {title}"
    )

    print(
        f"Resolved stem: {lecture_stem}"
    )


    deleted_files = []


    # ==================================================
    # FIND ALL RELATED FILES BEFORE DELETING
    # ==================================================

    files_to_delete = []


    # --------------------------------------------------
    # JSON
    # --------------------------------------------------

    if json_file is not None:

        files_to_delete.append(
            json_file
        )


    # --------------------------------------------------
    # All JSON prefix matches
    # --------------------------------------------------

    files_to_delete.extend(
        JSONS_DIR.glob(
            f"{lecture_stem}*.json"
        )
    )


    # --------------------------------------------------
    # Audio
    # --------------------------------------------------

    files_to_delete.extend(
        AUDIOS_DIR.glob(
            f"{lecture_stem}*.mp3"
        )
    )


    # Requested ID as prefix too
    files_to_delete.extend(
        AUDIOS_DIR.glob(
            f"{lecture_id}*.mp3"
        )
    )


    # --------------------------------------------------
    # Local videos
    # --------------------------------------------------

    for extension in (
        ".mp4",
        ".mkv",
        ".mov",
        ".avi",
        ".webm",
    ):

        files_to_delete.extend(

            VIDEOS_DIR.glob(
                f"{lecture_stem}*{extension}"
            )

        )


        files_to_delete.extend(

            VIDEOS_DIR.glob(
                f"{lecture_id}*{extension}"
            )

        )


    # --------------------------------------------------
    # Summaries
    # --------------------------------------------------

    files_to_delete.extend(
        SUMMARIES_DIR.glob(
            f"{lecture_stem}*.json"
        )
    )


    files_to_delete.extend(
        SUMMARIES_DIR.glob(
            f"{lecture_id}*.json"
        )
    )


    # ==================================================
    # REMOVE DUPLICATES
    # ==================================================

    unique_files = []

    seen_paths = set()


    for file_path in files_to_delete:

        file_path = Path(
            file_path
        )


        if file_path in seen_paths:

            continue


        seen_paths.add(
            file_path
        )


        unique_files.append(
            file_path
        )


    # ==================================================
    # DELETE FILES
    # ==================================================

    for file_path in unique_files:

        try:

            if file_path.exists():

                file_path.unlink()

                deleted_files.append(
                    file_path.name
                )


        except Exception as error:

            print(
                f"Could not delete "
                f"{file_path}: "
                f"{error}"
            )


    # ==================================================
    # REMOVE EMBEDDINGS
    # ==================================================

    remove_embeddings_for_title(
        title
    )


    # ==================================================
    # RELOAD RAG
    # ==================================================

    reload_rag()


    # ==================================================
    # RESPONSE
    # ==================================================

    print()
    print(
        "DELETE COMPLETE"
    )

    print(
        f"Lecture: {title}"
    )

    print(
        f"Deleted files: "
        f"{len(deleted_files)}"
    )


    for deleted_file in (
        deleted_files
    ):

        print(
            f"  - {deleted_file}"
        )


    return {

        "success":
            True,

        "message":
            "Lecture deleted successfully.",

        "lecture_id":
            lecture_id,

        "title":
            title,

        "deleted_files":
            deleted_files,

    }