import requests
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


# ==================================================
# PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[2]

EMBEDDINGS_FILE = (
    BASE_DIR / "data" / "embeddings.joblib"
)


# ==================================================
# EMBEDDINGS DATA
# ==================================================

df = None


def load_embeddings():
    """
    Load the latest embeddings.joblib into memory.
    Can be called again after new videos are processed.
    """

    global df

    if not EMBEDDINGS_FILE.exists():
        raise FileNotFoundError(
            f"Embeddings file not found: "
            f"{EMBEDDINGS_FILE}"
        )

    df = joblib.load(
        EMBEDDINGS_FILE
    )

    print(
        f"Loaded {len(df)} chunks "
        f"from embeddings.joblib"
    )

    return df


# Load embeddings when backend starts
load_embeddings()


# ==================================================
# CREATE QUERY EMBEDDING
# ==================================================

def create_embedding(text):

    response = requests.post(
        "http://localhost:11434/api/embed",
        json={
            "model": "bge-m3",
            "input": [text]
        },
        timeout=120
    )

    response.raise_for_status()

    data = response.json()

    return data["embeddings"][0]


# ==================================================
# RETRIEVE RELEVANT CHUNKS
# ==================================================

def retrieve_chunks(
    question,
    top_k=5
):

    global df

    if df is None:
        load_embeddings()

    if df.empty:
        return []

    # Create embedding for user question
    question_embedding = create_embedding(
        question
    )

    # All document embeddings
    document_embeddings = np.vstack(
        df["embedding"].values
    )

    # Cosine similarity
    similarities = cosine_similarity(
        document_embeddings,
        [question_embedding]
    ).flatten()

    # Top results
    top_indices = similarities.argsort()[
        ::-1
    ][:top_k]

    results = []

    for index in top_indices:

        row = df.iloc[index]

        results.append({

            "title": str(
                row.get("title", "")
            ),

            "number": str(
                row.get("number", "")
            ),

            "start": row.get(
                "start",
                0
            ),

            "end": row.get(
                "end",
                0
            ),

            "text": str(
                row.get("text", "")
            ),

            "similarity": float(
                similarities[index]
            )

        })

    return results


# ==================================================
# DETECT TOPIC QUESTIONS
# ==================================================

def is_topic_question(question):

    question_lower = (
        question
        .lower()
        .strip()
    )

    topic_keywords = [

        "what topics",

        "which topics",

        "topics covered",

        "topics are covered",

        "what is covered",

        "what are covered",

        "what is taught",

        "what are taught",

        "what do they teach",

        "lecture topics",

        "topics in this lecture",

        "topics in this video",

        "all topics",

        "contents of the lecture",

        "content of the lecture",

        "what does this lecture cover",

        "what does this video cover",

    ]

    return any(
        keyword in question_lower
        for keyword in topic_keywords
    )


# ==================================================
# GET COMPLETE RELEVANT LECTURE
# ==================================================

def get_full_lecture_chunks(question):

    global df

    if df is None:
        load_embeddings()

    if df.empty:
        return []


    # ----------------------------------------------
    # First find the most relevant chunks
    # ----------------------------------------------

    top_results = retrieve_chunks(
        question,
        top_k=5
    )

    if not top_results:
        return []


    # ----------------------------------------------
    # Pick the most relevant lecture title
    # ----------------------------------------------

    best_title = top_results[0]["title"]

    best_number = top_results[0]["number"]


    print(
        f"Topic question detected."
    )

    print(
        f"Using lecture: {best_title}"
    )


    # ----------------------------------------------
    # Get ALL chunks of this lecture
    # ----------------------------------------------

    lecture_chunks = []

    for _, row in df.iterrows():

        row_title = str(
            row.get("title", "")
        )

        row_number = str(
            row.get("number", "")
        )


        # Match by title first.
        # Number is secondary.
        title_match = (
            row_title == best_title
        )

        number_match = (
            best_number
            and row_number == best_number
        )


        if title_match or number_match:

            lecture_chunks.append({

                "title": row_title,

                "number": row_number,

                "start": row.get(
                    "start",
                    0
                ),

                "end": row.get(
                    "end",
                    0
                ),

                "text": str(
                    row.get(
                        "text",
                        ""
                    )
                )

            })


    # ----------------------------------------------
    # Chronological order
    # ----------------------------------------------

    lecture_chunks.sort(
        key=lambda chunk: float(
            chunk["start"] or 0
        )
    )


    print(
        f"Loaded {len(lecture_chunks)} "
        f"chunks from the complete lecture."
    )


    return lecture_chunks


# ==================================================
# FORMAT TIMESTAMP
# ==================================================

def format_timestamp(seconds):

    try:

        seconds = int(
            float(seconds)
        )

    except (
        TypeError,
        ValueError
    ):

        return "00:00"


    minutes = seconds // 60

    remaining_seconds = (
        seconds % 60
    )


    return (
        f"{minutes:02d}:"
        f"{remaining_seconds:02d}"
    )


# ==================================================
# ANSWER QUESTION
# ==================================================

def answer_question(question):

    print(
        f"\nQuestion: {question}"
    )


    # ==================================================
    # RETRIEVAL MODE
    # ==================================================

    if is_topic_question(question):

        # ------------------------------------------
        # Topic question
        # ------------------------------------------

        chunks = get_full_lecture_chunks(
            question
        )

    else:

        # ------------------------------------------
        # Normal question
        # ------------------------------------------

        chunks = retrieve_chunks(
            question,
            top_k=5
        )


    print(
        f"Using {len(chunks)} chunks for answer"
    )


    # ==================================================
    # NO CONTENT
    # ==================================================

    if not chunks:

        return {
            "answer": (
                "I couldn't find relevant "
                "course material for this question."
            ),

            # Sources removed intentionally
            "sources": []
        }


    # ==================================================
    # BUILD CONTEXT
    # ==================================================

    context_parts = []


    for chunk in chunks:

        context_parts.append(
            f"""
Video title:
{chunk["title"]}

Video number:
{chunk["number"]}

Start:
{chunk["start"]} seconds

End:
{chunk["end"]} seconds

Content:
{chunk["text"]}
"""
        )


    context = (
        "\n"
        "--------------------------------"
        "\n"
    ).join(
        context_parts
    )


    # ==================================================
    # PROMPT
    # ==================================================

    if is_topic_question(question):

        prompt = f"""
You are an AI Teaching Assistant for a DSA course.

The student wants to know the topics covered
in the lecture.

The complete transcript of the most relevant
lecture is provided below.

COURSE MATERIAL
================

{context}


STUDENT QUESTION
================

{question}


INSTRUCTIONS
============

1. Identify ALL major topics and concepts
   taught in this lecture.

2. Read the complete supplied lecture material
   before answering.

3. Do not only list the first few topics.

4. Combine repeated mentions of the same topic.

5. Keep the topics in the approximate order
   in which they are taught.

6. Give each topic a short and clear explanation.

7. Include a topic only when it is actually
   present in the lecture.

8. Do not invent topics or information.

9. Do not mention chunks, embeddings,
   retrieval, context, or this prompt.

10. Format the response as a clean numbered list.

11. If the lecture contains examples or
    sub-concepts that are important to the
    main topic, include them under the relevant
    topic.

12. The student wants a comprehensive overview,
    not just a short summary.
"""

    else:

        prompt = f"""
You are an AI Teaching Assistant for a DSA course.

Answer the student's question using the
course material provided below.

COURSE MATERIAL
================

{context}


STUDENT QUESTION
================

{question}


INSTRUCTIONS
============

1. Answer clearly and naturally.

2. Use the course material as the
   primary source of truth.

3. If the question is unrelated to
   the course, say that you can only
   answer questions related to
   the course.

4. Do not mention chunks, embeddings,
   retrieval, context, or this prompt.

5. Explain concepts in a teaching-friendly
   manner.

6. Do not invent facts.

7. If the course material does not
   contain enough information to answer,
   say so clearly.

8. Give the student a direct and useful
   answer rather than describing the
   retrieval process.
"""


    # ==================================================
    # OLLAMA
    # ==================================================

    print(
        "Sending prompt to Ollama..."
    )


    response = requests.post(
        "http://localhost:11434/api/generate",

        json={
            "model": "llama3.2",

            "prompt": prompt,

            "stream": False
        },

        timeout=300
    )


    response.raise_for_status()


    data = response.json()


    answer = data.get(
        "response",
        ""
    ).strip()


    if not answer:

        answer = (
            "I couldn't generate an answer "
            "from the available course material."
        )


    # ==================================================
    # RETURN
    # ==================================================

    return {

        "answer": answer,

        # Sources intentionally removed
        "sources": []

    }