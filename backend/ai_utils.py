import os
import re
from collections import Counter
from pathlib import Path
import numpy as np
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
load_dotenv(Path(__file__).parent / ".env")
load_dotenv(Path(__file__).parent.parent / ".env")

# Configure Gemini
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)


def get_embedding(text: str):
    """Fetch text embedding from Gemini."""
    try:
        if not api_key:
            return None
        response = genai.embed_content(
            model="models/gemini-embedding-001",
            content=text
        )
        return np.array(response["embedding"])
    except Exception as e:
        print(f"Error getting embedding: {e}")
        return None


def cosine_similarity(a, b) -> float:
    """Calculate cosine similarity between two vectors."""
    if a is None or b is None:
        return 0.0
    denom = float(np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0.0:
        return 0.0
    return float(np.dot(a, b) / denom)


def _tokenize(text: str):
    """Simple tokenization for local cosine fallback."""
    return re.findall(r"[a-zA-Z0-9]+", (text or "").lower())


def _local_text_cosine_similarity(text_a: str, text_b: str) -> float:
    """
    Local cosine similarity using bag-of-words vectors.
    Ensures we can always compute a score even without external APIs.
    """
    tokens_a = _tokenize(text_a)
    tokens_b = _tokenize(text_b)
    if not tokens_a or not tokens_b:
        return 0.0

    vec_a = Counter(tokens_a)
    vec_b = Counter(tokens_b)
    vocab = set(vec_a.keys()) | set(vec_b.keys())
    if not vocab:
        return 0.0

    arr_a = np.array([vec_a.get(term, 0) for term in vocab], dtype=float)
    arr_b = np.array([vec_b.get(term, 0) for term in vocab], dtype=float)
    return cosine_similarity(arr_a, arr_b)


def calculate_match_score(resume_text: str, job_text: str, allow_api: bool = True) -> float:
    """Calculate a match score (0-100) between a resume and a job description."""
    if not resume_text or not job_text:
        return 0.0

    similarity = None
    if allow_api and api_key:
        resume_vec = get_embedding(resume_text)
        job_vec = get_embedding(job_text)
        if resume_vec is not None and job_vec is not None:
            similarity = cosine_similarity(resume_vec, job_vec)

    if similarity is None:
        # Fallback cosine similarity on local token vectors when embeddings are unavailable.
        similarity = _local_text_cosine_similarity(resume_text, job_text)

    score = round(similarity * 100, 2)
    return max(0.0, min(100.0, score))
