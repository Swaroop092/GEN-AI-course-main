import streamlit as st
import os
from kb_helper import add_text_to_kb, query_kb, vectordb_file_path

st.set_page_config(
    page_title="Dynamic Knowledge Base Chatbot",
    page_icon="🔄",
    layout="wide"
)

# Custom premium styling
st.markdown("""
<style>
    .kb-title {
        font-family: 'Outfit', 'Inter', sans-serif;
        background: linear-gradient(45deg, #7C3AED, #EC4899);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.8rem;
        margin-bottom: 0.5rem;
    }
    .kb-subtitle {
        color: #4B5563;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .source-box {
        background-color: #F3F4F6;
        border-radius: 4px;
        padding: 5px 10px;
        font-size: 13px;
        display: inline-block;
        margin-right: 5px;
        border: 1px solid #D1D5DB;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="kb-title">Dynamic Knowledge Base Chatbot 🔄</div>', unsafe_allow_html=True)
st.markdown('<div class="kb-subtitle">Expand the chatbot\'s knowledge base in real-time by uploading files or pasting text.</div>', unsafe_allow_html=True)

# Sidebar settings
with st.sidebar:
    st.markdown("### ⚙️ API Configuration")
    api_key = st.text_input("Google API Key:", type="password", placeholder="Enter GOOGLE_API_KEY...")
    if api_key:
        os.environ["GOOGLE_API_KEY"] = api_key
        st.success("API Key applied!")
    else:
        st.warning("Running in Offline/Mock Mode.")

    st.markdown("---")
    st.markdown("### 📈 Database Status")
    if os.path.exists(vectordb_file_path):
        st.success("FAISS Database: **Active**")
    else:
        st.info("FAISS Database: **Not Created Yet**")

tab1, tab2 = st.tabs(["💬 Ask Chatbot", "📥 Expand Knowledge"])

with tab1:
    st.subheader("Query the Knowledge Base")
    question = st.text_input("Ask a question about the dynamic knowledge:")
    
    if question:
        with st.spinner("Searching knowledge base..."):
            res = query_kb(question, api_key=api_key)
            
        st.markdown("#### 🤖 Response:")
        st.info(res["answer"])
        
        # Display Sources
        if "sources" in res and res["sources"]:
            st.markdown("**Retrieved Sources:**")
            for src in res["sources"]:
                st.markdown(f'<span class="source-box">📄 {src}</span>', unsafe_allow_html=True)

with tab2:
    st.subheader("Add New Documents to Knowledge Base")
    
    source_name = st.text_input("Document Name/Source:", placeholder="e.g., Python Course Guide")
    
    upload_option = st.radio("Choose input method:", ["File Upload (TXT)", "Paste Raw Text"])
    
    raw_text = ""
    
    if upload_option == "File Upload (TXT)":
        uploaded_file = st.file_uploader("Upload a text file:", type=["txt"])
        if uploaded_file is not None:
            raw_text = uploaded_file.read().decode("utf-8", errors="ignore")
    else:
        raw_text = st.text_area("Paste text content here:", height=200)
        
    if st.button("Ingest Knowledge"):
        if not source_name:
            st.error("Please provide a Document Name/Source.")
        elif not raw_text.strip():
            st.error("Please provide text content or upload a file.")
        else:
            with st.spinner("Analyzing text, generating embeddings, and updating FAISS index..."):
                try:
                    add_text_to_kb(raw_text, source_name)
                    st.success(f"Successfully ingested and added '{source_name}' to the chatbot knowledge base!")
                except Exception as e:
                    st.error(f"Failed to ingest knowledge: {str(e)}")
