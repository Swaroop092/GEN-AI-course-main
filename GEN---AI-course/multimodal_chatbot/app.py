import streamlit as st
import os
import requests
from PIL import Image
from multimodal_helper import describe_image, get_generated_image_url

st.set_page_config(
    page_title="Multi-modal AI Chatbot",
    page_icon="🖼️",
    layout="wide"
)

# Custom premium styling
st.markdown("""
<style>
    .multi-title {
        font-family: 'Outfit', 'Inter', sans-serif;
        background: linear-gradient(45deg, #EC4899, #3B82F6);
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
    .img-container {
        border: 2px dashed #CBD5E1;
        border-radius: 8px;
        padding: 10px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="multi-title">Multi-modal AI Chatbot 🖼️</div>', unsafe_allow_html=True)
st.markdown('<div class="multi-subtitle">Analyze visual context with Google Gemini and generate beautiful images using Pollinations AI.</div>', unsafe_allow_html=True)

# Sidebar settings
with st.sidebar:
    st.markdown("### ⚙️ API Configuration")
    api_key = st.text_input("Google API Key:", type="password", placeholder="Enter GOOGLE_API_KEY...")
    if api_key:
        os.environ["GOOGLE_API_KEY"] = api_key
        st.success("API Key applied!")
    else:
        st.warning("Google API Key needed for image analysis.")

    st.markdown("---")
    st.info(
        "Upload images to get analysis, or generate images from text descriptions. "
        "No keys are needed for image generation."
    )

tab1, tab2 = st.tabs(["👁️ Analyze Uploaded Image", "🎨 Text to Image Generation"])

with tab1:
    st.subheader("Image Analysis & Chat")
    st.markdown("Upload a photo and ask a question about what is in it.")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        uploaded_image = st.file_uploader("Upload an image:", type=["png", "jpg", "jpeg"])
        if uploaded_image:
            st.markdown('<div class="img-container">', unsafe_allow_html=True)
            st.image(uploaded_image, caption="Uploaded Image Preview", use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
    with col2:
        image_prompt = st.text_input(
            "What would you like to ask about this image?", 
            value="Describe what you see in this image in detail.",
            key="img_prompt"
        )
        
        if st.button("Analyze Image", use_container_width=True):
            if not uploaded_image:
                st.error("Please upload an image first!")
            else:
                with st.spinner("Gemini is reading the image context..."):
                    result = describe_image(uploaded_image, image_prompt, api_key=api_key)
                st.markdown("#### 🤖 Analysis Result:")
                st.info(result)

with tab2:
    st.subheader("Generate Image from Text Prompt")
    st.markdown("Describe what you want to see, and the AI will build it.")
    
    gen_prompt = st.text_input(
        "Describe your image:", 
        placeholder="e.g., A cute robot painting on a canvas in a sunny garden, digital art style..."
    )
    
    if st.button("Generate Image", use_container_width=True):
        if not gen_prompt.strip():
            st.error("Please enter a description.")
        else:
            with st.spinner("AI is generating your image..."):
                img_url = get_generated_image_url(gen_prompt)
                
                # Fetch image to confirm availability and allow download
                try:
                    img_data = requests.get(img_url).content
                    
                    st.success("Image generated successfully!")
                    st.image(img_data, caption=gen_prompt, use_container_width=True)
                    
                    st.download_button(
                        label="💾 Download Generated Image",
                        data=img_data,
                        file_name="generated_image.png",
                        mime="image/png",
                        use_container_width=True
                    )
                except Exception as e:
                    st.error(f"Failed to generate/load image: {str(e)}")
