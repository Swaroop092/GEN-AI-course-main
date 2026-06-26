import os
from dotenv import load_dotenv

project_root = os.path.dirname(os.path.abspath(__file__))
load_dotenv(dotenv_path=os.path.join(project_root, ".env"))

_llm = None

def get_llm(api_key=None):
    global _llm
    key = api_key or os.environ.get("GOOGLE_API_KEY")
    if not key or key == "your_api_key_here" or not key.strip():
        return None
    from langchain.llms import GooglePalm
    try:
        _llm = GooglePalm(google_api_key=key.strip(), temperature=0.1)
    except Exception:
        return None
    return _llm

# Language mapping
LANGUAGES = {
    "English": {"code": "en", "flag": "🇺🇸"},
    "Spanish": {"code": "es", "flag": "🇪🇸"},
    "French": {"code": "fr", "flag": "🇫🇷"},
    "German": {"code": "de", "flag": "🇩🇪"},
    "Hindi": {"code": "hi", "flag": "🇮🇳"}
}

def detect_language_with_llm(text: str, api_key: str = None) -> tuple:
    """
    Detects the language of the text using Google Palm/Gemini.
    Returns (Language Name, Flag Emoji).
    """
    llm = get_llm(api_key)
    if llm:
        prompt = f"""Identify the language of this text. Respond with only one word from this list: English, Spanish, French, German, Hindi.
        If it's none of these, respond with 'English'.
        
        TEXT: {text}"""
        try:
            detected = llm(prompt).strip()
            # Clean up response
            for lang in LANGUAGES:
                if lang.lower() in detected.lower():
                    return lang, LANGUAGES[lang]["flag"]
        except Exception:
            pass
            
    # Simple keyword-based fallback for language detection if LLM is offline
    text_lower = text.lower()
    if any(w in text_lower for w in ["hola", "buenos", "gracias", "como", "esta", "curso"]):
        return "Spanish", "🇪🇸"
    if any(w in text_lower for w in ["bonjour", "merci", "s'il", "cours", "ordinateur"]):
        return "French", "🇫🇷"
    if any(w in text_lower for w in ["hallo", "danke", "bitte", "kurs", "computer"]):
        return "German", "🇩🇪"
    if any(w in text_lower for w in ["नमस्ते", "धन्यवाद", "क्या", "कोर्स", "मदद"]):
        return "Hindi", "🇮🇳"
        
    return "English", "🇺🇸"

def translate_text(text: str, target_lang_code: str) -> str:
    """
    Translates text to the target language code using deep-translator.
    """
    from deep_translator import GoogleTranslator
    try:
        return GoogleTranslator(source='auto', target=target_lang_code).translate(text)
    except Exception as e:
        return f"Translation Error: {str(e)}\n\nOriginal Text: {text}"

def get_multilingual_response(question: str, api_key: str = None) -> dict:
    """
    Detects user language, translates query to English, gets answer,
    and translates the answer back to the user's language.
    """
    # 1. Detect language
    lang_name, flag = detect_language_with_llm(question, api_key)
    lang_code = LANGUAGES[lang_name]["code"]
    
    # 2. Translate query to English if not already English
    if lang_code != "en":
        english_question = translate_text(question, "en")
    else:
        english_question = question
        
    # 3. Retrieve answer (using local Q&A knowledge search fallback)
    from langchain_helper import get_bot_response
    bot_res = get_bot_response(english_question, api_key)
    english_answer = bot_res["result"]
    
    # 4. Translate answer back to user's language
    if lang_code != "en":
        final_answer = translate_text(english_answer, lang_code)
    else:
        final_answer = english_answer
        
    return {
        "detected_language": lang_name,
        "flag": flag,
        "translated_query": english_question,
        "answer": final_answer
    }
