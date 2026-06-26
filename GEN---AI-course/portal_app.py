import streamlit as st
import os
import sys
import requests

# Resolve imports for all sub-apps
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(BASE_DIR, "customer_service_chatbot_LLM", "src"))
sys.path.append(os.path.join(BASE_DIR, "medical_qa_chatbot"))
sys.path.append(os.path.join(BASE_DIR, "dynamic_knowledge_base"))
sys.path.append(os.path.join(BASE_DIR, "arxiv_expert_chatbot"))
sys.path.append(os.path.join(BASE_DIR, "multimodal_chatbot"))
sys.path.append(os.path.join(BASE_DIR, "multilingual_chatbot"))

# Page Setup
st.set_page_config(
    page_title="GenAI Chatbot Portal",
    page_icon="🤖",
    layout="wide"
)

# Custom Global CSS for Premium Aesthetics
st.markdown("""
<style>
    .portal-header {
        font-family: 'Outfit', 'Inter', sans-serif;
        background: linear-gradient(45deg, #4F46E5, #06B6D4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 3rem;
        margin-bottom: 0.2rem;
        text-align: center;
    }
    .portal-subheader {
        color: #4B5563;
        font-size: 1.2rem;
        margin-bottom: 2rem;
        text-align: center;
    }
    .section-title {
        font-weight: 700;
        font-size: 1.8rem;
        margin-bottom: 1rem;
        color: #1E3A8A;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SIDEBAR SELECTION -----------------
with st.sidebar:
    st.image("https://img.icons8.com/clouds/200/robot-2.png", width=120)
    st.markdown("## 🤖 Navigation Portal")
    st.markdown("Select which chatbot project option to run:")
    
    choice = st.selectbox(
        "Choose Chatbot Option:",
        [
            "🏠 Home Dashboard",
            "1️⃣ Option 1: Sentiment-Aware Bot",
            "2️⃣ Option 2: MedQuAD Medical Bot",
            "3️⃣ Option 3: Dynamic Knowledge Base",
            "4️⃣ Option 4: arXiv Scientific Expert",
            "5️⃣ Option 5: Multimodal (Image/Text) Bot",
            "6️⃣ Option 6: Multilingual Chatbot"
        ]
    )
    
    st.markdown("---")
    st.markdown("### 🔑 API Key Settings")
    api_key_input = st.text_input(
        "Google API Key (Optional):", 
        type="password", 
        placeholder="Enter your API Key here...",
        help="If not provided, apps will auto-switch to offline/mock mode."
    )
    if api_key_input:
        os.environ["GOOGLE_API_KEY"] = api_key_input
        st.success("API Key Applied!")
    else:
        st.warning("Running in Offline/Mock Mode.")

# ----------------- 🏠 HOME DASHBOARD -----------------
if choice == "🏠 Home Dashboard":
    st.markdown('<div class="portal-header">GenAI Multi-Chatbot Portal 🤖</div>', unsafe_allow_html=True)
    st.markdown('<div class="portal-subheader">Access all 6 developed chatbot assignments in a single unified interface.</div>', unsafe_allow_html=True)
    
    st.info("👈 Use the **sidebar dropdown** to switch between different chatbot options instantly!")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.subheader("😊 1. Sentiment-Aware Bot")
        st.markdown("Classifies user mood (Positive, Negative, Neutral) using VADER and customizes greetings and support escalations.")
        
        st.subheader("🩺 2. Medical Q&A Bot")
        st.markdown("Queries the MedQuAD dataset and performs clinical entity extraction (symptoms, conditions, treatments).")
        
    with col2:
        st.subheader("🔄 3. Dynamic KB expansion")
        st.markdown("Upload files or paste text to add knowledge in real-time, instantly vectorizing them into a FAISS index.")
        
        st.subheader("🔬 4. arXiv Scientific Expert")
        st.markdown("Queries arXiv CS papers, creates citation connection maps, and explains academic abstracts.")
        
    with col3:
        st.subheader("🖼️ 5. Multimodal Bot")
        st.markdown("Analyzes image inputs via Gemini and generates custom images from text descriptions using Pollinations AI.")
        
        st.subheader("🌐 6. Multilingual Bot")
        st.markdown("Auto-detects and translates Spanish, French, German, and Hindi queries to query the FAQ base.")

# ----------------- 1️⃣ OPTION 1 -----------------
elif choice == "1️⃣ Option 1: Sentiment-Aware Bot":
    st.markdown('<h1 class="section-title">Sentiment-Aware Customer Chatbot</h1>', unsafe_allow_html=True)
    from langchain_helper import create_vector_db, get_bot_response
    
    col1, col2 = st.columns([3, 1])
    with col2:
        st.markdown("### FAQs database")
        if st.button("Rebuild FAQs Vector DB"):
            with st.spinner("Processing..."):
                create_vector_db()
                st.success("FAQs DB created!")
                
    with col1:
        question = st.text_input("💬 Ask a question:")
        if question:
            response = get_bot_response(question, api_key=api_key_input)
            sentiment_info = response["sentiment"]
            is_mock = response["is_mock"]
            
            # Render custom sentiment badge
            sentiment = sentiment_info["sentiment"]
            score = sentiment_info["score"]
            emoji = sentiment_info["emoji"]
            
            bg = "#E8F5E9" if sentiment == "Positive" else "#FFEBEE" if sentiment == "Negative" else "#F0F9FF"
            border = "#2E7D32" if sentiment == "Positive" else "#C62828" if sentiment == "Negative" else "#0284C7"
            
            st.markdown(f'<div style="background-color: {bg}; border-left: 5px solid {border}; padding: 10px; border-radius: 5px; margin-bottom: 10px;">Detected: <b>{sentiment} {emoji}</b> (Score: {score:.3f})</div>', unsafe_allow_html=True)
            if is_mock:
                st.info("ℹ️ Running in Mock Mode.")
            st.markdown(response["result"])

# ----------------- 2️⃣ OPTION 2 -----------------
elif choice == "2️⃣ Option 2: MedQuAD Medical Bot":
    st.markdown('<h1 class="section-title">MedQuAD Medical Q&A Chatbot</h1>', unsafe_allow_html=True)
    from medical_bot_helper import get_medical_answer
    
    col1, col2 = st.columns([3, 2])
    with col1:
        question = st.text_input("🩺 Enter your medical question:", placeholder="e.g., What are the symptoms of Diabetes?")
        if question:
            res = get_medical_answer(question)
            st.markdown(f"**Matched FAQ Question:** *{res['question']}*")
            st.info(res["answer"])
            
    with col2:
        st.subheader("🧬 Extracted Entities")
        if question:
            for category, badge_class, color in [("Symptoms", "badge-symptom", "#FEE2E2"), ("Diseases", "badge-disease", "#FEF3C7"), ("Treatments", "badge-treatment", "#CCFBF1")]:
                st.markdown(f"**{category}:**")
                items = res["entities"][category]
                if items:
                    for item in items:
                        st.markdown(f'<span style="background-color: {color}; padding: 4px 8px; margin-right: 5px; border-radius: 4px;">{item}</span>', unsafe_allow_html=True)
                else:
                    st.write("*None*")
        else:
            st.info("Enter a question to extract clinical entities.")

# ----------------- 3️⃣ OPTION 3 -----------------
elif choice == "3️⃣ Option 3: Dynamic Knowledge Base":
    st.markdown('<h1 class="section-title">Dynamic Knowledge Base</h1>', unsafe_allow_html=True)
    from kb_helper import add_text_to_kb, query_kb
    
    tab1, tab2 = st.tabs(["💬 Ask Chatbot", "📥 Expand Knowledge"])
    with tab1:
        question = st.text_input("Ask a question:")
        if question:
            res = query_kb(question, api_key=api_key_input)
            st.info(res["answer"])
            if "sources" in res and res["sources"]:
                st.write("**Sources:** " + ", ".join([f"📄 {s}" for s in res["sources"]]))
                
    with tab2:
        src = st.text_input("Document Source Name:")
        text = st.text_area("Paste Content:")
        if st.button("Add to Knowledge Base"):
            if src and text:
                with st.spinner("Ingesting..."):
                    add_text_to_kb(text, src)
                    st.success("Knowledge Added!")

# ----------------- 4️⃣ OPTION 4 -----------------
elif choice == "4️⃣ Option 4: arXiv Scientific Expert":
    st.markdown('<h1 class="section-title">arXiv Scientific Expert Chatbot</h1>', unsafe_allow_html=True)
    from arxiv_helper import search_arxiv, summarize_abstract, generate_concept_graph
    
    query = st.text_input("🔬 Search Paper Topic (e.g. attention, GAN):")
    if query:
        papers = search_arxiv(query)
        tab1, tab2 = st.tabs(["📄 Papers & Summaries", "🕸️ Relationship Network"])
        
        with tab1:
            for i, p in enumerate(papers):
                st.markdown(f"### {i+1}. {p['title']}")
                st.write(f"**Authors:** {', '.join(p['authors'])}")
                st.write(p['summary'])
                with st.expander("🤖 Generate AI simplified summary"):
                    st.write(summarize_abstract(p['summary'], api_key=api_key_input))
                    
        with tab2:
            st.subheader("Concept Graph")
            buf = generate_concept_graph(papers)
            if buf:
                st.image(buf)

# ----------------- 5️⃣ OPTION 5 -----------------
elif choice == "5️⃣ Option 5: Multimodal (Image/Text) Bot":
    st.markdown('<h1 class="section-title">Multi-modal AI Chatbot</h1>', unsafe_allow_html=True)
    from multimodal_helper import describe_image, get_generated_image_url
    
    tab1, tab2 = st.tabs(["👁️ Analyze Uploaded Image", "🎨 Text to Image"])
    with tab1:
        img = st.file_uploader("Upload Image", type=["png", "jpg", "jpeg"])
        prompt = st.text_input("Ask about image:", "Describe this image.")
        if img and st.button("Analyze"):
            st.image(img, width=400)
            res = describe_image(img, prompt, api_key=api_key_input)
            st.info(res)
            
    with tab2:
        desc = st.text_input("Describe image to generate:")
        if desc and st.button("Generate"):
            url = get_generated_image_url(desc)
            st.image(url)

# ----------------- 6️⃣ OPTION 6 -----------------
elif choice == "6️⃣ Option 6: Multilingual Chatbot":
    st.markdown('<h1 class="section-title">Multilingual Customer Chatbot</h1>', unsafe_allow_html=True)
    from multilingual_helper import get_multilingual_response, LANGUAGES, translate_text
    
    col1, col2 = st.columns([2, 1])
    with col1:
        q = st.text_input("Type question (e.g. French, Spanish, Hindi):")
        if q:
            res = get_multilingual_response(q, api_key=api_key_input)
            st.markdown(f'**Language Detected:** {res["flag"]} {res["detected_language"]}')
            if res["detected_language"] != "English":
                st.write(f"*Translated to English:* \"{res['translated_query']}\"")
            st.info(res["answer"])
            
    with col2:
        st.subheader("Quick Translator")
        txt = st.text_area("Text to translate:")
        lang = st.selectbox("Target Lang:", list(LANGUAGES.keys()))
        if st.button("Translate"):
            st.write(translate_text(txt, LANGUAGES[lang]["code"]))
