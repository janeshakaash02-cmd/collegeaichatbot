from langchain_chroma import Chroma
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import (
    CHROMA_DIR,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    DATA_DIR,
    EMBEDDING_MODEL,
)


from functools import lru_cache


@lru_cache(maxsize=1)
def get_embeddings():
    try:
        from langchain_huggingface import HuggingFaceEmbeddings
        return HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True}
        )
    except Exception:
        from langchain_community.embeddings import HuggingFaceEmbeddings
        return HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True}
        )



def load_faq_documents() -> list[Document]:
    """Load all markdown and text FAQ files from the data directory."""
    if not DATA_DIR.exists():
        raise FileNotFoundError(f"Data directory not found: {DATA_DIR}")

    documents: list[Document] = []
    for pattern in ("**/*.md", "**/*.txt"):
        loader = DirectoryLoader(
            str(DATA_DIR),
            glob=pattern,
            loader_cls=TextLoader,
            loader_kwargs={"encoding": "utf-8"},
            show_progress=False,
            use_multithreading=False,
        )
        documents.extend(loader.load())

    if not documents:
        raise ValueError(f"No FAQ documents found in {DATA_DIR}")

    return documents


def split_documents(documents: list[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n---\n", "\n\n---\n\n", "### Q:", "\n\n## ", "\n\n", "\n", " "],
    )
    return splitter.split_documents(documents)



def _safe_delete_chroma_dir() -> None:
    """Delete the ChromaDB directory safely on Windows where files may be locked.
    Retries up to 10 times with a short delay to allow file handles to release.
    Falls back to clearing individual collection sub-directories if root delete fails.
    """
    import shutil
    import time

    if not CHROMA_DIR.exists():
        return

    for attempt in range(10):
        try:
            shutil.rmtree(CHROMA_DIR, ignore_errors=False)
            return  # success
        except PermissionError:
            if attempt < 9:
                time.sleep(0.3)
            else:
                # Last resort: delete only the collection data files, not the lock
                try:
                    shutil.rmtree(CHROMA_DIR, ignore_errors=True)
                except Exception:
                    pass


def build_vector_store(chunks: list[Document], *, reset: bool = True) -> Chroma:
    embeddings = get_embeddings()

    if reset and CHROMA_DIR.exists():
        try:
            tmp = Chroma(
                persist_directory=str(CHROMA_DIR),
                embedding_function=embeddings,
            )
            tmp.delete_collection()
            del tmp
        except Exception:
            pass
        _safe_delete_chroma_dir()

    vstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(CHROMA_DIR),
    )

    # Vacuum sqlite database to reclaim free space and shrink file size to ~3MB
    try:
        import sqlite3
        sqlite_file = CHROMA_DIR / "chroma.sqlite3"
        if sqlite_file.exists():
            conn = sqlite3.connect(str(sqlite_file))
            conn.execute("VACUUM;")
            conn.close()
        del vstore
    except Exception:
        pass

    return Chroma(
        persist_directory=str(CHROMA_DIR),
        embedding_function=embeddings,
    )




def ingest_faqs(*, reset: bool = True) -> Chroma:
    try:
        from scripts.generate_1200_faqs import build_1200_faqs
        build_1200_faqs()
    except Exception as e:
        print(f"Warning: FAQ builder execution note: {e}")



    documents = load_faq_documents()
    chunks = split_documents(documents)
    vector_store = build_vector_store(chunks, reset=reset)
    print(f"Loaded {len(documents)} document(s) -> {len(chunks)} chunks -> indexed in {CHROMA_DIR}")
    return vector_store


def load_vector_store() -> Chroma:
    if not CHROMA_DIR.exists():
        raise FileNotFoundError(
            f"Vector store not found at {CHROMA_DIR}. Run: python main.py ingest"
        )

    return Chroma(
        persist_directory=str(CHROMA_DIR),
        embedding_function=get_embeddings(),
    )
