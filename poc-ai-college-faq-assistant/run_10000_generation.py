from scripts.generate_10000_faqs import build_10000_faqs
from app.ingest import ingest_faqs
import time

if __name__ == "__main__":
    print("Step 1: Generating 10,000+ FAQ database into data/college_faq.md...")
    t0 = time.time()
    build_10000_faqs()
    print(f"Data generation complete in {time.time() - t0:.2f}s!")

    print("Step 2: Ingesting 10,000+ FAQs into ChromaDB...")
    t1 = time.time()
    ingest_faqs(reset=True)
    print(f"ChromaDB ingestion complete in {time.time() - t1:.2f}s!")
    print("✅ Success! 10,000+ questions indexed into vector store.")
