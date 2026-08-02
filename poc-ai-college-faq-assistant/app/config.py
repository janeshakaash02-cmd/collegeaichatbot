from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CHROMA_DIR = BASE_DIR / "chroma_db2"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
RETRIEVAL_K = 4

GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

def _get_secret(key: str, default: str = "") -> str:
    """Read a secret — works on Streamlit Cloud (st.secrets) and locally (.env)."""
    # 1. Try Streamlit secrets (Streamlit Cloud)
    try:
        import streamlit as st
        val = st.secrets.get(key, None)
        if val:
            return str(val)
    except Exception:
        pass
    # 2. Fallback to environment variable / .env
    return os.getenv(key, default)

# Keep these for backward-compat imports — but values re-read at runtime via get_groq_api_key()
def get_groq_api_key() -> str:
    return _get_secret("GROQ_API_KEY")

def get_groq_model() -> str:
    return _get_secret("GROQ_MODEL", "llama-3.3-70b-versatile")

# Module-level aliases (used by some imports) — read once at import time
# On Streamlit Cloud these may be empty at import; use get_groq_api_key() for runtime reads
GROQ_API_KEY = _get_secret("GROQ_API_KEY")
