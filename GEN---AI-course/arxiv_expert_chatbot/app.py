import streamlit as st
import os
from arxiv_helper import search_arxiv, summarize_abstract, generate_concept_graph

st.set_page_config(
    page_title="arXiv Scientific Expert Chatbot",
    page_icon="🔬",
    layout="wide"
)

# Custom premium styling
st.markdown("""
<style>
    .arxiv-title {
        font-family: 'Outfit', 'Inter', sans-serif;
        background: linear-gradient(45deg, #1E40AF, #10B981);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.8rem;
        margin-bottom: 0.5rem;
    }
    .arxiv-subtitle {
        color: #4B5563;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .paper-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
    }
    .pdf-button {
        background-color: #EF4444;
        color: white;
        padding: 6px 12px;
        border-radius: 4px;
        font-size: 13px;
        text-decoration: none;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="arxiv-title">arXiv Scientific Expert Chatbot 🔬</div>', unsafe_allow_html=True)
st.markdown('<div class="arxiv-subtitle">Search computer science research papers, get simplified AI summaries, and visualize citation concepts.</div>', unsafe_allow_html=True)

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
    st.info(
        "This chatbot queries the official live arXiv API for the latest scientific papers in Computer Science, "
        "and uses the Gemini/Palm LLM to generate plain-English explanations of complex academic research."
    )

# Main Query input
search_query = st.text_input("🔍 Search arXiv Papers (e.g. Attention, LLM, Convolutional):", placeholder="Enter topic...")

if search_query:
    with st.spinner("Fetching papers from arXiv..."):
        papers = search_arxiv(search_query, max_results=6)
        
    if not papers:
        st.error("No papers found for this search query. Please try different keywords.")
    else:
        # Layout Tabs
        tab1, tab2 = st.tabs(["📄 Found Papers & Explanations", "🕸️ Concept Relationship Graph"])
        
        with tab1:
            st.subheader(f"Search Results for '{search_query}'")
            for i, paper in enumerate(papers):
                st.markdown(f"""
                <div class="paper-card">
                    <h3 style="margin-top: 0; color: #1E3A8A;">{i+1}. {paper['title']}</h3>
                    <p style="color: #6B7280; font-size: 14px;">
                        <strong>Authors:</strong> {', '.join(paper['authors'])} &nbsp;|&nbsp; 
                        <strong>Published:</strong> {paper['published']}
                    </p>
                    <a href="{paper['link']}" target="_blank" class="pdf-button">📕 View PDF</a>
                </div>
                """, unsafe_allow_html=True)
                
                # Abstract & Explanation Expander
                with st.expander("✨ View Original Abstract & AI Summary"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("**Original Abstract:**")
                        st.write(paper['summary'])
                    with col2:
                        st.markdown("**🤖 AI Simplified Explanation:**")
                        with st.spinner("Summarizing abstract..."):
                            summary_explanation = summarize_abstract(paper['summary'], api_key=api_key)
                            st.write(summary_explanation)
                st.markdown("<br>", unsafe_allow_html=True)
                
        with tab2:
            st.subheader("Paper-Author Citation Connections")
            st.markdown("This visualization maps how the found papers link to different authors, highlighting the main researchers on this topic.")
            
            with st.spinner("Rendering concept graph..."):
                graph_buf = generate_concept_graph(papers)
                if graph_buf:
                    st.image(graph_buf, use_container_width=True)
                else:
                    st.warning("Could not generate concept graph.")
else:
    st.info("Enter a scientific topic above to begin searching.")
