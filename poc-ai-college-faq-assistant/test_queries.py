"""Verification script to test RAG retrieval accuracy and speed."""

from app.ingest import ingest_faqs, load_vector_store
from app.rag import ask, build_rag_chain, build_retriever
import time

if __name__ == "__main__":
    print("Step 1: Rebuilding ChromaDB vector store with CHUNK_SIZE=1500...")
    t0 = time.time()
    vector_store = ingest_faqs(reset=True)
    print(f"Vector store rebuilt in {time.time() - t0:.2f}s!")

    print("\nStep 2: Testing RAG queries...")
    retriever = build_retriever(vector_store)
    rag_chain = build_rag_chain(retriever)

    test_questions = [
        "What are the general college working hours and daily class timings?",
        "What sports complex facilities, gym timings, and annual fest options exist?",
        "What specialized laboratory and research infrastructure exist on campus?",
        "What is the average placement package for Computer Science and IT branches?",
        "What is the formula to convert CGPA to Percentage?"
    ]

    for q in test_questions:
        t_start = time.time()
        res = ask(q, rag_chain, retriever)
        t_dur = time.time() - t_start
        print(f"\n❓ Question: {q}")
        print(f"⏱️ Time taken: {t_dur:.2f}s")
        print(f"🤖 Answer: {res['answer'][:300]}...")
        print(f"📚 Sources count: {len(res['sources'])}")
