import streamlit as st
import os
from multilingual_helper import get_multilingual_response, LANGUAGES, translate_text

st.set_page_config(
    page_title="Multilingual Customer Chatbot",
    page_icon="🌐",
    layout="wide"
)

# Custom premium styling
st.markdown("""
<style>
    .multi-title {
        font-family: 'Outfit', 'Inter', sans-serif;
        background: linear-gradient(45deg, #10B981, #06B6D4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.8rem;
        margin-bottom: 0.5rem;
    }
    .multi-subtitle {
        color: #4B5563;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .lang-badge {
        background-color: #ECFDF5;
        border: 1px solid #10B981;
        color: #065F46;
        padding: 6px 12px;
        border-radius: 8px;
        font-weight: bold;
        font-size: 14px;
        display: inline-block;
        margin-bottom: 1rem;
    }
    .translation-card {
        background-color: #F8FAFC;
        border-left: 4px solid #94A3B8;
        padding: 10px 15px;
        margin-bottom: 1.5rem;
        border-radius: 4px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="multi-title">Multilingual Customer Chatbot 🌐</div>', unsafe_allow_html=True)
st.markdown('<div class="multi-subtitle">Detects language automatically and responds in the detected language (supports English, Spanish, French, German, and Hindi).</div>', unsafe_allow_html=True)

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
    st.markdown("### 💡 Supported Languages")
    for lang, details in LANGUAGES.items():
        st.markdown(f"{details['flag']} **{lang}**")

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("💬 Start Chatting")
    user_query = st.text_input("Type your question in any supported language:", placeholder="e.g., ¿Tienen cursos de javascript? / Do you offer internships?")
    
    # Prompt samples helper
    st.markdown("**Try copying these examples:**")
    st.markdown("- **Spanish**: *¿Tienen cursos de javascript?* (Do you have JavaScript courses?)")
    st.markdown("- **French**: *Proposez-vous des stages?* (Do you offer internships?)")
    st.markdown("- **Hindi**: *क्या आपके पास एक्सेल कोर्स है?* (Do you have Excel course?)")
    st.markdown("- **German**: *Kann ich Power BI auf dem Mac nutzen?* (Can I use Power BI on Mac?)")

    if user_query:
        with st.spinner("Processing multilingual query..."):
            response = get_multilingual_response(user_query, api_key=api_key)
            
        st.markdown("---")
        
        # Display Detected Language
        st.markdown(
            f'<div class="lang-badge">Detected Language: {response["flag"]} {response["detected_language"]}</div>', 
            unsafe_allow_html=True
        )
        
        # Display Translation Debug Info
        if response["detected_language"] != "English":
            st.markdown(
                f"""
                <div class="translation-card">
                    <span style="color: #64748B; font-size: 12px; font-weight: bold; text-transform: uppercase;">Query translated to English:</span><br>
                    <span style="color: #334155; font-style: italic;">"{response['translated_query']}"</span>
                </div>
                """, 
                unsafe_allow_html=True
            )
            
        st.markdown("#### 🤖 Chatbot Response:")
        st.info(response["answer"])

with col2:
    st.subheader("❓ FAQ Translation Tool")
    st.markdown("Instantly translate any text from the FAQ into a chosen language.")
    
    source_text = st.text_area("Source Text (in English):", value="Yes, we offer flexible EMI options for all data science and analytics courses. You can contact support for details.")
    target_lang = st.selectbox("Translate to:", list(LANGUAGES.keys()), index=1)
    
    if st.button("Translate Text"):
        with st.spinner("Translating..."):
            lang_code = LANGUAGES[target_lang]["code"]
            translated_result = translate_text(source_text, lang_code)
            st.success("Translation Complete!")
            st.write(translated_result)
