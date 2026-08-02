from app.ingest import ingest_faqs

if __name__ == "__main__":
    print("Rebuilding ChromaDB index with CHUNK_SIZE=1500 smart section chunking...")
    ingest_faqs(reset=True)
    print("✅ Indexing complete!")
