import streamlit as st
from medical_bot_helper import get_medical_answer

st.set_page_config(
    page_title="MedQuAD Medical Q&A Bot",
    page_icon="🩺",
    layout="wide"
)

# Custom Styling for Medical Theme
st.markdown("""
<style>
    .medical-title {
        font-family: 'Outfit', 'Inter', sans-serif;
        background: linear-gradient(45deg, #0D9488, #0284C7);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.8rem;
        margin-bottom: 0.5rem;
    }
    .medical-subtitle {
        color: #4B5563;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .entity-container {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
    }
    .badge-symptom {
        background-color: #FEE2E2;
        color: #991B1B;
        padding: 4px 10px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 12px;
        margin-right: 5px;
        display: inline-block;
    }
    .badge-disease {
        background-color: #FEF3C7;
        color: #92400E;
        padding: 4px 10px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 12px;
        margin-right: 5px;
        display: inline-block;
    }
    .badge-treatment {
        background-color: #CCFBF1;
        color: #115E59;
        padding: 4px 10px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 12px;
        margin-right: 5px;
        display: inline-block;
    }
</style>
""", unsafe_allow_html=True)

# Layout
st.markdown('<div class="medical-title">MedQuAD Medical Q&A Chatbot 🩺</div>', unsafe_allow_html=True)
st.markdown('<div class="medical-subtitle">Ask questions about symptoms, diagnosis, and treatments for common medical conditions.</div>', unsafe_allow_html=True)

col1, col2 = st.columns([3, 2])

with col1:
    st.subheader("💬 Ask the Medical Assistant")
    question = st.text_input("Enter your medical question:", placeholder="e.g., What are the symptoms of Diabetes?")
    
    if question:
        with st.spinner("Analyzing query and extracting entities..."):
            response = get_medical_answer(question)
            
        st.markdown("---")
        st.markdown(f"**Matched FAQ Question:** *{response['question']}*")
        st.markdown("#### 🤖 Answer:")
        st.info(response["answer"])

with col2:
    st.subheader("🧬 Recognized Medical Entities")
    st.markdown("The system extracts key clinical entities from your question:")
    
    if question:
        entities = response["entities"]
        
        # Symptoms Card
        st.markdown('<div class="entity-container">', unsafe_allow_html=True)
        st.markdown("##### 🤒 Extracted Symptoms")
        if entities["Symptoms"]:
            for sym in entities["Symptoms"]:
                st.markdown(f'<span class="badge-symptom">{sym}</span>', unsafe_allow_html=True)
        else:
            st.write("*No symptoms detected.*")
        st.markdown('</div>', unsafe_allow_html=True)

        # Diseases Card
        st.markdown('<div class="entity-container">', unsafe_allow_html=True)
        st.markdown("##### 🏥 Extracted Diseases / Conditions")
        if entities["Diseases"]:
            for dis in entities["Diseases"]:
                st.markdown(f'<span class="badge-disease">{dis}</span>', unsafe_allow_html=True)
        else:
            st.write("*No diseases detected.*")
        st.markdown('</div>', unsafe_allow_html=True)

        # Treatments Card
        st.markdown('<div class="entity-container">', unsafe_allow_html=True)
        st.markdown("##### 💊 Extracted Treatments")
        if entities["Treatments"]:
            for treat in entities["Treatments"]:
                st.markdown(f'<span class="badge-treatment">{treat}</span>', unsafe_allow_html=True)
        else:
            st.write("*No treatments detected.*")
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("Ask a question to see entity extraction in action.")

st.markdown("---")
st.warning(
    "⚠️ **Disclaimer:** This is an AI-powered educational research tool based on the MedQuAD dataset. "
    "It is NOT a substitute for professional medical advice, diagnosis, or treatment. "
    "Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition."
)
