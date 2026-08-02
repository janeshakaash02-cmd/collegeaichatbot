from scripts.generate_1200_faqs import build_1200_faqs
from app.ingest import ingest_faqs

if __name__ == "__main__":
    print("Step 1: Generating full 1,500+ FAQ file into data/college_faq.md...")
    build_1200_faqs()
    print("Step 2: Ingesting 1,500+ FAQs into ChromaDB with CHUNK_SIZE=1500...")
    ingest_faqs(reset=True)
    print("✅ Complete! All questions indexed into vector store successfully.")
