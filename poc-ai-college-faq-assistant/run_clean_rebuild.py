from app.ingest import ingest_faqs
import time

if __name__ == "__main__":
    print("Re-indexing ChromaDB vector database with updated Q&A sections...")
    t0 = time.time()
    ingest_faqs(reset=True)
    print(f"✅ Clean vector index rebuilt in {time.time() - t0:.2f}s!")
