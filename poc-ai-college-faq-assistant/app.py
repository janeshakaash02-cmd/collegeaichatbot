"""Riverside Educational Campus — AI FAQ Assistant (Streamlit Web Interface).

Supports running via:
  $ streamlit run app.py
  $ streamlit run main.py
Fully compatible with local execution and Streamlit Cloud hosting!
"""

from pathlib import Path
import streamlit as st

# One-time cleanup of duplicated file bloat
_faq_path = Path(__file__).resolve().parent / "data" / "college_faq.md"
if _faq_path.exists():
    _raw_lines = _faq_path.read_text(encoding="utf-8").splitlines()
    if len(_raw_lines) > 20000:
        _clean = "\n".join(_raw_lines[:15500])
        _faq_path.write_text(_clean, encoding="utf-8")

from app.config import CHROMA_DIR, EMBEDDING_MODEL, GROQ_MODEL, get_groq_api_key
from app.ingest import ingest_faqs, load_vector_store
from app.rag import ask, build_rag_chain, build_retriever





# 1. Page Configuration
st.set_page_config(
    page_title="Riverside College — AI FAQ Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 2. Custom CSS — fixes white bars, grey text, red input border, typing blocked
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    /* ── Kill ALL white areas: root, body, app, view container ── */
    html, body {
        background-color: #090d16 !important;
        color: #f8fafc !important;
    }
    .stApp,
    [data-testid="stApp"],
    [data-testid="stAppViewContainer"],
    [data-testid="stMainBlockContainer"] {
        background-color: #090d16 !important;
        font-family: 'Plus Jakarta Sans', -apple-system, sans-serif !important;
    }

    /* ── Top header bar ── */
    [data-testid="stHeader"] {
        background-color: #090d16 !important;
        border-bottom: none !important;
    }

    /* ── Bottom toolbar / footer bar ── */
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    footer, [data-testid="stFooter"] {
        background-color: #090d16 !important;
        border-top: 1px solid rgba(255, 255, 255, 0.06) !important;
    }

    /* ── Force ALL text to white ── */
    p, span, label, div, li, h1, h2, h3, h4, h5, h6, code, pre, small, strong, em {
        color: #f8fafc !important;
    }

    /* ── Kill white background on inline code (backtick text) ── */
    code {
        background-color: rgba(99, 102, 241, 0.15) !important;
        color: #a5b4fc !important;
        padding: 0.15rem 0.4rem !important;
        border-radius: 5px !important;
        font-size: 0.82rem !important;
        border: 1px solid rgba(99, 102, 241, 0.2) !important;
    }
    pre, pre code {
        background-color: #1e293b !important;
        color: #f8fafc !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: 8px !important;
    }
    /* Streamlit's own markdown code wrapper */
    .stMarkdown code, [data-testid="stMarkdownContainer"] code {
        background-color: rgba(99, 102, 241, 0.15) !important;
        color: #a5b4fc !important;
        border: 1px solid rgba(99, 102, 241, 0.2) !important;
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div {
        background-color: #111827 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
    }

    /* ── Chat message bubbles ── */
    [data-testid="stChatMessage"] {
        background-color: rgba(30, 41, 59, 0.6) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 14px !important;
        padding: 1rem !important;
        margin-bottom: 0.75rem !important;
        backdrop-filter: blur(8px) !important;
    }

    /* ── Chat input — fix red border + enable typing ── */
    [data-testid="stChatInput"] {
        background-color: #1e293b !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        border-radius: 12px !important;
        pointer-events: auto !important;
        z-index: 999 !important;
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: rgba(99, 102, 241, 0.6) !important;
        box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2) !important;
    }
    [data-testid="stChatInput"] textarea,
    [data-testid="stChatInput"] input {
        color: #f8fafc !important;
        background-color: transparent !important;
        caret-color: #6366f1 !important;
        pointer-events: auto !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
    }
    [data-testid="stChatInput"] textarea:focus,
    [data-testid="stChatInput"] input:focus {
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
    }

    /* ── Status badge ── */
    .status-badge-container {
        background: rgba(16, 185, 129, 0.1);
        border: 1px solid rgba(16, 185, 129, 0.25);
        color: #34d399 !important;
        padding: 0.45rem 0.75rem;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 1rem;
    }

    /* ── Brand card ── */
    .brand-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.85) 100%);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(12px);
    }
    .brand-title {
        font-size: 1.5rem;
        font-weight: 700;
        color: #f8fafc !important;
        margin: 0;
        display: flex;
        align-items: center;
        gap: 0.6rem;
    }
    .brand-subtitle {
        font-size: 0.85rem;
        color: #94a3b8 !important;
        margin-top: 0.2rem;
    }

    /* ── Buttons ── */
    .stButton > button {
        width: 100%;
        background: rgba(255, 255, 255, 0.04) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        color: #94a3b8 !important;
        border-radius: 10px !important;
        padding: 0.55rem 0.85rem !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        text-align: left !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover {
        background: rgba(99, 102, 241, 0.15) !important;
        border-color: rgba(99, 102, 241, 0.35) !important;
        color: #f8fafc !important;
    }
    .stButton > button:focus {
        box-shadow: none !important;
        outline: none !important;
        border-color: rgba(99, 102, 241, 0.5) !important;
    }

    /* ── Mobile ── */
    @media (max-width: 768px) {
        .brand-title { font-size: 1.2rem; }
        .brand-card  { padding: 1rem; }
        [data-testid="stChatMessage"] { padding: 0.75rem !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# 3. Load RAG Pipeline — build once, then load instantly from disk
@st.cache_resource(show_spinner=False)
def load_rag_pipeline():
    db_file = CHROMA_DIR / "chroma.sqlite3"

    if not db_file.exists() or db_file.stat().st_size < 10000:
        # First time only — build takes ~30 sec, never again
        with st.spinner("⚡ First-time setup: building FAQ database..."):
            vector_store = ingest_faqs(reset=True)
    else:
        # DB already exists — loads in under 1 second
        try:
            vector_store = load_vector_store()
        except Exception:
            with st.spinner("⚡ Rebuilding FAQ database..."):
                vector_store = ingest_faqs(reset=True)

    retriever = build_retriever(vector_store)
    rag_chain = build_rag_chain(retriever)
    return retriever, rag_chain


# Load backend pipeline
try:
    retriever, rag_chain = load_rag_pipeline()
    pipeline_ready = True
    pipeline_error = None
except Exception as exc:
    st.cache_resource.clear()
    pipeline_ready = False
    pipeline_error = str(exc)



# 4. Session State Initialization
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_query" not in st.session_state:
    st.session_state.pending_query = None


# 5. Sidebar Layout
with st.sidebar:
    st.markdown("### 🎓 Riverside College")
    st.markdown(
        '<span style="background:rgba(99,102,241,0.15);color:#a5b4fc;padding:0.2rem 0.55rem;border-radius:6px;font-size:0.82rem;font-weight:600;border:1px solid rgba(99,102,241,0.25);">AI Campus FAQ Assistant</span>',
        unsafe_allow_html=True,
    )

    if pipeline_ready:
        st.markdown(
            '<div class="status-badge-container">🟢 Knowledge Base Ingested • RAG Ready</div>',
            unsafe_allow_html=True,
        )
    else:
        st.error(f"⚠️ RAG Setup Notice: {pipeline_error}")

    st.markdown("---")
    st.markdown("#### 📌 Explore Popular Topics")

    categories = [
        ("📋 Admissions & Cutoff Ranks", "What are the B.Tech admission requirements and KCET/COMEDK cutoff rank eligibility?"),
        ("💳 Tuition Fees & Installments", "What is the tuition fee structure for B.Tech CSE and installment payment dates?"),
        ("🏠 Hostel Living & Mess Rules", "What hostel room options, mess dining rules, and night curfew timings exist?"),
        ("💼 Placements & Recruiters", "Which top recruiters visit campus and what is the highest salary package offered?"),
        ("📚 Library & IEEE Journals", "What are the central library opening hours and digital IEEE journal access rules?"),
        ("📐 CGPA to Percentage Formula", "What is the official formula for CGPA to Percentage conversion at Riverside College?"),
        ("📜 Attendance & 75% Rule", "What are the attendance regulations, 75% rule, and medical leave condonation?"),
        ("⚽ Sports, Gym & Fests", "What sports complex facilities, gym timings, and annual fest options exist?"),
        ("🎨 Arts & Humanities Degrees", "What Arts and Humanities degrees are offered? (Journalism, Psychology, Literature, Fine Arts)"),
    ]

    for label, query in categories:
        if st.button(label, key=f"cat_{label}"):
            st.session_state.pending_query = query

    st.markdown("---")

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🔄 Re-ingest FAQs"):
            with st.spinner("Re-indexing FAQ Knowledge Base..."):
                st.cache_resource.clear()
                ingest_faqs(reset=True)
                st.success("Ingested!")
                st.rerun()

    with col_b:
        if st.button("🗑️ Clear Chat"):
            st.session_state.messages = []
            st.rerun()

    st.markdown("---")
    st.markdown(
        f'<p style="color:#94a3b8;font-size:0.82rem;margin:0.2rem 0;"><strong style="color:#f8fafc;">Model:</strong> <span style="background:rgba(99,102,241,0.15);color:#a5b4fc;padding:0.15rem 0.45rem;border-radius:5px;border:1px solid rgba(99,102,241,0.2);">{GROQ_MODEL}</span></p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<p style="color:#94a3b8;font-size:0.82rem;margin:0.2rem 0;"><strong style="color:#f8fafc;">Embeddings:</strong> <span style="background:rgba(99,102,241,0.15);color:#a5b4fc;padding:0.15rem 0.45rem;border-radius:5px;border:1px solid rgba(99,102,241,0.2);">{EMBEDDING_MODEL}</span></p>',
        unsafe_allow_html=True,
    )


# 6. Main App Body
st.markdown(
    """
    <div class="brand-card">
        <h1 class="brand-title">🎓 Riverside College AI FAQ Assistant</h1>
        <p class="brand-subtitle">Instant verified answers from official college knowledge base (Engineering, Arts, Admissions, Fees, Hostels, Sports & Placements)</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# API Key Warning if missing (read at runtime so Streamlit Cloud secrets work)
if not get_groq_api_key():
    st.warning(
        "⚠️ **Groq API Key Required**: Please add `GROQ_API_KEY` to your `.env` file locally "
        "or in **Streamlit Cloud Secrets** (`st.secrets[\"GROQ_API_KEY\"]`) to enable AI answers."
    )

# Render Chat History
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="🎓" if msg["role"] == "assistant" else "👤"):
        st.markdown(msg["content"])


# Handle Pending Category Click Query
query_to_process = None
if st.session_state.pending_query:
    query_to_process = st.session_state.pending_query
    st.session_state.pending_query = None

# Input Bar
chat_input_val = st.chat_input("Ask a question about admissions, fees, hostel, exams, placements...")
if chat_input_val:
    query_to_process = chat_input_val

# Process Query
if query_to_process:
    # Append User Message
    st.session_state.messages.append({"role": "user", "content": query_to_process})

    with st.chat_message("user", avatar="👤"):
        st.markdown(query_to_process)

    # Generate Assistant Response
    with st.chat_message("assistant", avatar="🎓"):
        if not pipeline_ready:
            err_msg = f"⚠️ RAG pipeline is not ready: {pipeline_error}"
            st.error(err_msg)
            st.session_state.messages.append({"role": "assistant", "content": err_msg})
        else:
            with st.spinner("Searching FAQ vector store & generating verified response..."):
                try:
                    result = ask(query_to_process, rag_chain, retriever)
                    answer_text = result.get("answer", "")

                    st.markdown(answer_text)

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": answer_text,
                        }
                    )
                except Exception as exc:
                    err_msg = f"⚠️ Error generating answer: {str(exc)}"
                    st.error(err_msg)
                    st.session_state.messages.append({"role": "assistant", "content": err_msg})
