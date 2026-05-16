import streamlit as st

from ingest import main as run_ingestion_pipeline

from app.retrieval.hybrid_retriever import HybridRetriever
from app.llm.ollama_client import OllamaClient
from app.memory.chat_memory import ChatMemory
from app.memory.user_profile import UserProfile
from app.utils.file_manager import FileManager

from pathlib import Path
import time


# =========================
# PAGE CONFIG
# =========================

st.set_page_config(

    page_title="KnowledgeForge AI",

    page_icon="🧠",

    layout="wide",

    initial_sidebar_state="expanded"
)


st.markdown(
    """
<style>

/* =========================
GLOBAL
========================= */

.stApp {

    background-color: #f5f7fb;

    color: #111827;
}

/* =========================
HIDE STREAMLIT DEFAULTS
========================= */

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header {
    visibility: hidden;
}

/* =========================
MAIN CONTAINER
========================= */

.block-container {

    max-width: 1250px;

    padding-top: 2rem;
}

/* =========================
SIDEBAR
========================= */

[data-testid="stSidebar"] {

    background-color: white;

    border-right:
    1px solid #e5e7eb;
}

/* =========================
TITLE
========================= */

.chat-title {

    font-size: 3rem;

    font-weight: 800;

    color: #2563eb;

    margin-bottom: 0.3rem;
}

.chat-subtitle {

    color: #6b7280;

    margin-bottom: 2rem;
}

/* =========================
CHAT MESSAGES
========================= */

.stChatMessage {

    background: white;

    border:
    1px solid #e5e7eb;

    border-radius: 18px;

    padding: 1rem;

    margin-bottom: 1rem;

    box-shadow:
    0 2px 8px rgba(
        0,
        0,
        0,
        0.04
    );
}

/* =========================
BUTTONS
========================= */

.stButton > button {

    width: 100%;

    border-radius: 12px;

    border: none;

    background: #2563eb;

    color: white;

    font-weight: 600;

    padding: 0.7rem;
}

.stButton > button:hover {

    background: #1d4ed8;
}

/* =========================
INPUT BOX
========================= */

textarea,
input {

    background: white !important;

    color: black !important;
}

/* =========================
CHAT INPUT
========================= */

[data-testid="stChatInput"] {

    background: white;

    border-top:
    1px solid #e5e7eb;
}

/* =========================
UPLOAD BOX
========================= */

[data-testid="stFileUploader"] {

    background: white;

    border:
    1px solid #d1d5db;

    border-radius: 14px;

    padding: 1rem;
}

/* =========================
CODE BLOCKS
========================= */

pre {

    background: #f3f4f6 !important;

    color: black !important;

    border-radius: 12px;

    padding: 1rem;
}

code {

    color: black !important;
}

/* =========================
SOURCE CARDS
========================= */

.source-card {

    background: white;

    border:
    1px solid #e5e7eb;

    border-radius: 14px;

    padding: 1rem;

    margin-bottom: 1rem;
}

/* =========================
SUCCESS BOX
========================= */

.stSuccess {

    border-radius: 12px;
}

</style>
""",
    unsafe_allow_html=True
)


# =========================
# SESSION STATE
# =========================

if "memory" not in st.session_state:

    st.session_state.memory = ChatMemory()

if "messages" not in st.session_state:

    st.session_state.messages = []


# =========================
# SIDEBAR
# =========================

with st.sidebar:

    st.markdown(
        """
# 🧠 KnowledgeForge AI
### Universal Local RAG Platform
"""
    )

    st.caption(
        "Offline AI Knowledge System"
    )

    st.divider()

    st.subheader("📂 Upload Documents")

    uploaded_files = st.file_uploader(

        "Drop files here",

        type=[
            "pdf",
            "txt",
            "docx",
            "md"
        ],

        accept_multiple_files=True,

        key=st.session_state.get(
            "uploader_key",
            "uploader_0"
        )
    )

    if uploaded_files:

        raw_dir = Path("data/raw")

        raw_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        for file in uploaded_files:

            save_path = raw_dir / file.name

            with open(
                save_path,
                "wb"
            ) as f:

                f.write(
                    file.getbuffer()
                )

        st.success(
            "Files uploaded successfully"
        )

        # =========================
        # RESET UPLOADER
        # =========================

        current_key = st.session_state.get(
            "uploader_key",
            "uploader_0"
        )

        new_index = int(
            current_key.split("_")[-1]
        ) + 1

        st.session_state.uploader_key = (
            f"uploader_{new_index}"
        )

        st.rerun()

    st.divider()

    if st.button(
        "🚀 Run Ingestion",
        use_container_width=True
    ):

        progress = st.progress(0)

        with st.spinner(
            "Building AI knowledge base..."
        ):

            run_ingestion_pipeline()

            st.cache_resource.clear()

        st.success(
            "Ingestion completed"
        )

    
    # =========================
    # FILE MANAGEMENT
    # =========================

    st.divider()

    st.subheader("📁 Uploaded Files")

    uploaded_existing_files = (

        FileManager.get_uploaded_files()
    )

    if uploaded_existing_files:

        for file_path in uploaded_existing_files:

            col1, col2 = st.columns([4, 1])

            with col1:

                st.caption(
                    file_path.name
                )

            with col2:

                if st.button(

                    "🗑",

                    key=str(file_path)
                ):

                    FileManager.delete_file(
                        file_path
                    )

                    # =========================
                    # CLEAR CACHE
                    # =========================

                    st.cache_resource.clear()

                    st.success(
                        f"Deleted: {file_path.name}"
                    )

                    st.rerun()

    else:

        st.caption(
            "No uploaded files found."
        )

    st.divider()

    st.subheader("⚡ System Info")

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "LLM",
            "Qwen 3B"
        )

    with col2:

        st.metric(
            "DB",
            "Chroma"
        )

    st.markdown(
        """
### 🔧 Current Stack

- Embeddings: BGE Small
- Reranker: MiniLM
- Vector Search: Hybrid
- Streaming: Enabled
- Offline Mode: Enabled
"""
    )

    st.divider()

    if st.button(
        "🗑️ Clear Chat",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.session_state.memory = ChatMemory()

        st.rerun()


# =========================
# TITLE
# =========================

st.markdown(
    '<div class="chat-title">KnowledgeForge AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="chat-subtitle">Universal AI Knowledge Assistant • Offline • Local • Private</div>',
    unsafe_allow_html=True
)


# =========================
# LOAD COMPONENTS
# =========================

@st.cache_resource
def load_components():

    retriever = HybridRetriever()

    return retriever


with st.spinner(
    "Loading AI models..."
):

    retriever = load_components()


# =========================
# CHAT HISTORY
# =========================

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )


# =========================
# USER INPUT
# =========================

query = st.chat_input(
    "Ask anything from your knowledge base..."
)


if query:

    st.session_state.messages.append({

        "role": "user",

        "content": query
    })

    with st.chat_message("user"):

        st.markdown(query)

    with st.chat_message("assistant"):

        thinking_box = st.empty()

        thinking_box.markdown(
            '<div class="thinking-box">⚡ Thinking...</div>',
            unsafe_allow_html=True
        )

        response_placeholder = st.empty()

        # =========================
        # PROFILE
        # =========================

        profile = (
            UserProfile
            .update_from_query(
                query
            )
        )

        # =========================
        # RETRIEVAL
        # =========================

        retrieval_start = time.time()

        results = retriever.retrieve(
            query
        )

        retrieval_time = (
            time.time() -
            retrieval_start
        )

        context = "\n\n".join([

            r["text"]

            for r in results
        ])

        if len(context) < 200:

            st.error(
                "Not enough relevant context found."
            )

            st.stop()

        # =========================
        # MEMORY
        # =========================

        memory = (
            st.session_state
            .memory
            .get_context()
        )

        # =========================
        # STREAM RESPONSE
        # =========================

        full_response = ""

        stream = (
            OllamaClient
            .generate_stream(

                query=query,

                context=context,

                memory=memory,

                profile=profile
            )
        )

        thinking_box.empty()

        for token in stream:

            full_response += token

            response_placeholder.markdown(
                full_response + "▌"
            )

        response_placeholder.markdown(
            full_response
        )

        # =========================
        # SAVE MEMORY
        # =========================

        st.session_state.memory.add_user_message(
            query
        )

        st.session_state.memory.add_assistant_message(
            full_response
        )

        st.session_state.messages.append({

            "role": "assistant",

            "content": full_response
        })

        # =========================
        # SOURCES
        # =========================

        st.divider()

        st.subheader("📚 Sources")

        for idx, result in enumerate(
            results,
            start=1
        ):

            metadata = result["metadata"]

            st.markdown(
                f"""
<div class="source-card">

### [{idx}] {metadata.get("file_name")}

📄 Page: {metadata.get("page")}

</div>
""",
                unsafe_allow_html=True
            )

        st.caption(
            f"⚡ Retrieval Time: {retrieval_time:.2f}s"
        )