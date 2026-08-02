from langchain_chroma import Chroma
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_groq import ChatGroq

from app.config import get_groq_api_key, GROQ_MODEL, RETRIEVAL_K


SYSTEM_PROMPT = """You are the official AI Knowledge Assistant for Riverside Educational Campus.
Thoroughly examine all provided FAQ context blocks. Synthesize clear, accurate, and detailed answers to the user's question.
Always extract specific details mentioned anywhere in the context (such as class timings 9:00 AM to 4:30 PM, lab facilities, course fees, hostel rules, exam policies, placements, and campus amenities).
Be helpful, friendly, and structured. Only state that context is missing if none of the provided context documents contain relevant facts.

Context:
{context}"""


def format_docs(docs) -> str:
    return "\n\n---\n\n".join(doc.page_content for doc in docs)


def build_retriever(vector_store: Chroma):
    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": RETRIEVAL_K},
    )


def build_rag_chain(retriever=None):
    # Always read key at runtime so Streamlit Cloud secrets are picked up correctly
    api_key = get_groq_api_key()
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is not set. Copy .env.example to .env and add your Groq API key."
        )

    llm = ChatGroq(
        model=GROQ_MODEL,
        groq_api_key=api_key,
        temperature=0,
    )


    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "{question}"),
        ]
    )

    return prompt | llm | StrOutputParser()


def ask(question: str, rag_chain, retriever) -> dict:
    sources = retriever.invoke(question)
    context_text = format_docs(sources)
    answer = rag_chain.invoke({"context": context_text, "question": question})
    return {"answer": answer, "sources": sources}

