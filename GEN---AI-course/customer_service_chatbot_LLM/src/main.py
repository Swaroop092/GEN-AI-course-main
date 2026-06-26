import streamlit as st
import os
from langchain_helper import create_vector_db, get_bot_response

# 1. Page Configuration & Custom CSS for Premium Design
st.set_page_config(
    page_title="Nullclass Customer Service Chatbot",
    page_icon="🤖",
    layout="wide"
)

# Premium UI styling
st.markdown("""
<style>
    .main-title {
        font-family: 'Outfit', 'Inter', sans-serif;
        background: linear-gradient(45deg, #1E3A8A, #3B82F6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.8rem;
        margin-bottom: 0.5rem;
    }
    .subtitle {
        font-family: 'Inter', sans-serif;
        color: #4B5563;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .support-card {
        background-color: #FFFBEB;
        border: 1px solid #FCD34D;
        border-radius: 8px;
        padding: 1.5rem;
        margin-top: 1.5rem;
    }
</style>
""", unsafe_allow_html=True)

# 2. Sidebar Layout
with st.sidebar:
    st.image("https://img.icons8.com/clouds/200/robot-2.png", width=120)
    st.markdown("### 🛠️ Chatbot Settings")
    st.markdown("Configure the Google Palm LLM connection below. If you don't have a key, the app will run in **offline/keyword fallback** mode automatically.")
    
    # API Key Input
    api_key_input = st.text_input(
        "Google API Key:", 
        type="password", 
        placeholder="Enter your GOOGLE_API_KEY here...",
        help="Acquire an API Key from Google Makersuite / AI Studio"
    )
    
    # Save key in environment or session state
    if api_key_input:
        os.environ["GOOGLE_API_KEY"] = api_key_input
        st.success("API Key applied successfully!")
    else:
        # Fallback to check process env
        if "GOOGLE_API_KEY" in os.environ and os.environ["GOOGLE_API_KEY"] != "your API key":
            st.info("Using API Key from environment.")
        else:
            st.warning("Running in Offline/Mock mode.")

    st.markdown("---")
    st.markdown("### 📚 Knowledgebase Manager")
    st.markdown("Rebuild the FAQs vector database from `dataset.csv`:")
    if st.button("Create Knowledgebase", use_container_width=True):
        with st.spinner("Processing documents & building FAISS index... Please wait."):
            try:
                create_vector_db()
                st.success("Knowledgebase created successfully!")
            except Exception as e:
                st.error(f"Error building index: {str(e)}")

    st.markdown("---")
    st.markdown("### 🎓 About Nullclass")
    st.info(
        "Nullclass is an e-learning platform offering real-time data-related courses and virtual internships. "
        "This assistant helps automate student query resolutions."
    )

# 3. Main Chatbot Interface
st.markdown('<div class="main-title">Nullclass Customer Chatbot 🤖</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Equipped with Sentiment Analysis to adapt responses to customer emotions.</div>', unsafe_allow_html=True)

# Sample questions helper expander
with st.expander("💡 Click to see sample questions to ask"):
    st.markdown("""
    - **General Q&A**: *Do you guys provide internship and also do you offer EMI payments?*
    - **Course Queries**: *Do you have javascript course?*
    - **Technical support**: *I don't see power pivot, how can I enable it?*
    - **Angry/Negative Emotion**: *I am so angry! The video is not loading and I want a refund right now!*
    - **Happy/Positive Emotion**: *Thank you so much! This chatbot is incredibly helpful and fast!*
    """)

# User Query input
question = st.text_input("💬 Ask your question below:", placeholder="Type your query here and press Enter...")

# Handle user query
if question:
    # Use key from session state if configured
    api_key_to_use = api_key_input if api_key_input else os.environ.get("GOOGLE_API_KEY")
    
    with st.spinner("Analyzing message and generating response..."):
        # Retrieve answer and sentiment details
        response = get_bot_response(question, api_key=api_key_to_use)
        sentiment_info = response["sentiment"]
        answer = response["result"]
        is_mock = response["is_mock"]

    # Divider
    st.markdown("---")

    # 4. Display Sentiment Card
    sentiment = sentiment_info["sentiment"]
    score = sentiment_info["score"]
    emoji = sentiment_info["emoji"]
    pos = sentiment_info["pos"] * 100
    neg = sentiment_info["neg"] * 100
    neu = sentiment_info["neu"] * 100
    
    if sentiment == "Positive":
        bg_color = "#E8F5E9"
        border_color = "#2E7D32"
        text_color = "#1B5E20"
    elif sentiment == "Negative":
        bg_color = "#FFEBEE"
        border_color = "#C62828"
        text_color = "#7F0000"
    else:
        bg_color = "#F0F9FF"
        border_color = "#0284C7"
        text_color = "#0C4A6E"
        
    st.markdown(
        f"""
        <div style="background-color: {bg_color}; border-left: 5px solid {border_color}; padding: 15px; border-radius: 8px; margin-bottom: 20px;">
            <h4 style="margin: 0; color: {text_color}; font-family: 'Inter', sans-serif;">{emoji} Emotion Detected: <strong>{sentiment}</strong></h4>
            <p style="margin: 5px 0 0 0; font-size: 14px; color: #4B5563;">
                <strong>Sentiment Polarity Score:</strong> <code>{score:.4f}</code> &nbsp;|&nbsp; 
                😊 Positive: <code>{pos:.1f}%</code> &nbsp;|&nbsp; 
                😐 Neutral: <code>{neu:.1f}%</code> &nbsp;|&nbsp; 
                😢 Negative: <code>{neg:.1f}%</code>
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Status Banner for offline/fallback mode
    if is_mock:
        st.info("ℹ️ Running in **Offline/Keyword Matching mode**. Answers are matched directly from local FAQs.")

    # 5. Display Answer
    st.subheader("🤖 Chatbot Answer")
    st.markdown(answer)

    # 6. Additional Support Context Card for Negative Sentiment
    if sentiment == "Negative":
        st.markdown(
            """
            <div class="support-card">
                <h4 style="color: #92400E; margin-top: 0;">🔧 Priority Support Request Created</h4>
                <p style="color: #78350F; margin-bottom: 0;">
                    We noticed you might be facing difficulties. A support ticket has been flagged. 
                    If the answer above did not help, you can click here to:
                    <br>📧 Email: <a href="mailto:support@nullclass.com">support@nullclass.com</a> 
                    &nbsp;|&nbsp; 💬 Join: <a href="https://discord.gg/nullclass" target="_blank">Nullclass Discord Server</a>
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
