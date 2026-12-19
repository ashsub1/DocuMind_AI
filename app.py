
import streamlit as st
from pypdf import PdfReader
from groq import Groq
import os

# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📚",
    layout="wide"
)

MODEL = "openai/gpt-oss-120b"

# ---------------- SESSION STATE ----------------

if "document_text" not in st.session_state:
    st.session_state.document_text = ""

if "document_name" not in st.session_state:
    st.session_state.document_name = ""

if "summary" not in st.session_state:
    st.session_state.summary = ""

if "messages" not in st.session_state:
    st.session_state.messages = []

if "document_count" not in st.session_state:
    st.session_state.document_count = 0

# ---------------- API KEY ----------------

try:
    saved_key = st.secrets.get("GROQ_API_KEY", "")
except Exception:
    saved_key = ""

with st.sidebar:
    st.markdown("## 📚 DocuMind AI")
    st.caption("INTELLIGENT DOCUMENT WORKSPACE")
    st.divider()

    page = st.radio(
        "Navigation",
        ["Dashboard", "Document Library", "AI Assistant", "Insights"]
    )

    st.divider()

    api_key = st.text_input(
        "Groq API Key",
        value=saved_key,
        type="password",
        help="Enter your Groq API key. It is not saved in this code."
    )

    st.caption("Powered by Groq AI")

# ---------------- AI CLIENT ----------------

def get_ai_client():
    if not api_key.strip():
        return None

    return Groq(api_key=api_key.strip())


# ---------------- PDF EXTRACTION ----------------

def extract_pdf_text(uploaded_file):
    reader = PdfReader(uploaded_file)

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            pages.append(
                f"PAGE {page_number}\n{text}"
            )

    return "\n\n".join(pages), len(reader.pages)


# ---------------- AI SUMMARY ----------------

def generate_summary(text):

    client = get_ai_client()

    if client is None:
        return None

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are DocuMind AI, a professional "
                    "document intelligence assistant. "
                    "Create accurate, structured summaries "
                    "using only the supplied document."
                )
            },
            {
                "role": "user",
                "content": (
                    "Analyze this document and generate:\n"
                    "1. Executive Summary\n"
                    "2. Main Topics\n"
                    "3. Important Findings\n"
                    "4. Key Takeaways\n"
                    "5. Important Terms\n\n"
                    "Document:\n" + text[:18000]
                )
            }
        ],
        max_completion_tokens=2000
    )

    return response.choices[0].message.content


# ---------------- DOCUMENT QUESTION ANSWERING ----------------

def ask_document(question):

    client = get_ai_client()

    if client is None:
        return "Please enter your Groq API key in the sidebar."

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are DocuMind AI. Answer questions "
                    "based on the provided document context. "
                    "If the answer is not present, clearly "
                    "say that the document does not contain "
                    "enough information. Do not invent facts."
                )
            },
            {
                "role": "user",
                "content": (
                    "DOCUMENT CONTEXT:\n"
                    + st.session_state.document_text[:18000]
                    + "\n\nQUESTION:\n"
                    + question
                )
            }
        ],
        max_completion_tokens=1500
    )

    return response.choices[0].message.content


# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background: #080D19;
    color: #F1F5F9;
    font-family: Inter, sans-serif;
}

[data-testid="stSidebar"] {
    background: #101827;
    border-right: 1px solid #293952;
}

.main-title {
    font-size: 36px;
    font-weight: 800;
    color: #F8FAFC;
}

.gradient-text {
    background: linear-gradient(90deg,#A78BFA,#38BDF8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.subtitle {
    color: #94A3B8;
    margin-bottom: 25px;
}

.metric-card {
    background: linear-gradient(145deg,#172338,#101827);
    border: 1px solid #293952;
    border-radius: 14px;
    padding: 22px;
}

.metric-label {
    color: #94A3B8;
    font-size: 13px;
}

.metric-value {
    color: #F8FAFC;
    font-size: 27px;
    font-weight: 800;
}

.section-title {
    font-size: 20px;
    font-weight: 700;
    margin-top: 25px;
    margin-bottom: 15px;
}

div.stButton > button {
    background: linear-gradient(90deg,#7C3AED,#2563EB);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.markdown(
        '<div class="main-title">Welcome to '
        '<span class="gradient-text">DocuMind AI</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Transform documents into '
        'knowledge with intelligent AI-powered analysis.</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">'
            f'DOCUMENTS UPLOADED</div><div class="metric-value">'
            f'📄 {st.session_state.document_count}</div></div>',
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">'
            f'AI SUMMARIES</div><div class="metric-value">'
            f'✨ {1 if st.session_state.summary else 0}</div></div>',
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">'
            f'QUESTIONS ANSWERED</div><div class="metric-value">'
            f'💬 {len(st.session_state.messages) // 2}</div></div>',
            unsafe_allow_html=True
        )

    st.markdown(
        '<div class="section-title">📂 Upload Your Documents</div>',
        unsafe_allow_html=True
    )

    uploaded_file = st.file_uploader(
        "Select a PDF document",
        type=["pdf"]
    )

    if uploaded_file is not None:

        if uploaded_file.name != st.session_state.document_name:

            try:
                with st.spinner("Extracting document content..."):

                    extracted_text, page_count = extract_pdf_text(
                        uploaded_file
                    )

                    if not extracted_text.strip():
                        st.warning(
                            "No selectable text found. "
                            "This may be a scanned PDF."
                        )
                    else:
                        st.session_state.document_text = extracted_text
                        st.session_state.document_name = uploaded_file.name
                        st.session_state.document_count += 1
                        st.session_state.summary = ""
                        st.session_state.messages = []

                        st.success("Document processed successfully!")

            except Exception as e:
                st.error(f"PDF processing error: {e}")

        if st.session_state.document_text:

            st.markdown("### 📄 Document Information")

            st.write(
                f"**Filename:** {st.session_state.document_name}"
            )

            st.write(
                f"**Extracted characters:** "
                f"{len(st.session_state.document_text):,}"
            )

            st.write(
                f"**Pages:** {page_count if 'page_count' in locals() else 'Processed'}"
            )

            with st.expander("Preview extracted document text"):
                st.text(st.session_state.document_text[:5000])

            st.markdown("### ✨ AI Document Summary")

            if st.button("Generate AI Summary"):

                if not api_key.strip():
                    st.warning("Enter your Groq API key in the sidebar.")

                else:
                    try:
                        with st.spinner("AI is analysing your document..."):
                            st.session_state.summary = generate_summary(
                                st.session_state.document_text
                            )

                    except Exception as e:
                        st.error(f"AI error: {e}")

            if st.session_state.summary:
                st.markdown("#### Executive Analysis")
                st.markdown(st.session_state.summary)

    else:
        st.info("Upload a PDF to begin document intelligence.")

    st.markdown("---")
    st.markdown("### ⚡ Core Capabilities")

    c1, c2, c3 = st.columns(3)

    c1.markdown("📑 **Smart Summaries**\n\nGenerate structured summaries.")
    c2.markdown("🤖 **AI Assistant**\n\nAsk questions about your documents.")
    c3.markdown("💡 **Smart Insights**\n\nDiscover important information.")


# ---------------- DOCUMENT LIBRARY ----------------

elif page == "Document Library":

    st.markdown(
        '<div class="main-title">Document Library</div>',
        unsafe_allow_html=True
    )

    if st.session_state.document_name:
        st.success("Current document: " + st.session_state.document_name)

        st.write(
            f"Extracted characters: "
            f"{len(st.session_state.document_text):,}"
        )
    else:
        st.info("No documents uploaded yet.")


# ---------------- AI ASSISTANT ----------------

elif page == "AI Assistant":

    st.markdown(
        '<div class="main-title">AI Assistant</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Ask questions and explore your documents.</div>',
        unsafe_allow_html=True
    )

    if not st.session_state.document_text:
        st.warning("Please upload a PDF from the Dashboard first.")

    else:

        st.success(
            "Connected document: " + st.session_state.document_name
        )

        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.chat_input("Ask anything about your document...")

        if question:

            st.session_state.messages.append(
                {"role": "user", "content": question}
            )

            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):

                try:
                    with st.spinner("Thinking..."):
                        answer = ask_document(question)

                    st.markdown(answer)

                    st.session_state.messages.append(
                        {"role": "assistant", "content": answer}
                    )

                except Exception as e:
                    st.error(f"AI error: {e}")


# ---------------- INSIGHTS ----------------

elif page == "Insights":

    st.markdown(
        '<div class="main-title">Smart Insights</div>',
        unsafe_allow_html=True
    )

    if st.session_state.document_text:

        st.success("Document analysis is available.")

        st.metric(
            "Extracted Characters",
            f"{len(st.session_state.document_text):,}"
        )

        st.metric(
            "AI Summary Generated",
            "Yes" if st.session_state.summary else "No"
        )

        if st.session_state.summary:
            st.markdown(st.session_state.summary)

    else:
        st.info("Upload a document to explore insights.")


# ---------------- FOOTER ----------------

st.markdown("---")

st.caption(
    "© 2026 DocuMind AI | Intelligent Document Understanding Platform"
)
