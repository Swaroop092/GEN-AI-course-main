import os
import urllib.parse
from PIL import Image
from dotenv import load_dotenv

project_root = os.path.dirname(os.path.abspath(__file__))
load_dotenv(dotenv_path=os.path.join(project_root, ".env"))

def describe_image(image_file, user_prompt: str, api_key: str = None) -> str:
    """
    Uses Google Gemini 1.5 Flash (or Gemini Pro Vision) to analyze and answer questions about an image.
    """
    key = api_key or os.environ.get("GOOGLE_API_KEY")
    if not key or key == "your_api_key_here" or not key.strip():
        return "⚠️ Please configure your Google API Key in the sidebar to analyze images."
        
    import google.generativeai as genai
    genai.configure(api_key=key.strip())
    
    try:
        # Load image with PIL
        image = Image.open(image_file)
        
        # We use gemini-1.5-flash as it is the standard and support both text and image
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        # Generate description
        response = model.generate_content([user_prompt, image])
        return response.text
    except Exception as e:
        return f"❌ Error during image analysis: {str(e)}"

def get_generated_image_url(prompt: str) -> str:
    """
    Generates a high-quality keyless image URL using Pollinations AI based on user prompt.
    """
    safe_prompt = urllib.parse.quote(prompt.strip())
    # Return a high resolution image URL
    return f"https://image.pollinations.ai/prompt/{safe_prompt}?width=800&height=600&nologo=true"
