import os
import csv
import re
from dotenv import load_dotenv

# Resolve project root dynamically (parent of src/)
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
vectordb_file_path = os.path.join(project_root, "faiss_index")

load_dotenv(dotenv_path=os.path.join(project_root, ".env"))

# Global variables for lazy loading
_llm = None
_embeddings = None

def get_llm(api_key=None):
    global _llm
    key = api_key or os.environ.get("GOOGLE_API_KEY")
    if not key or key == "your_api_key_here" or not key.strip():
        return None
    
    # Lazy import to avoid loading weights/classes unnecessarily on startup
    from langchain.llms import GooglePalm
    try:
        _llm = GooglePalm(google_api_key=key.strip(), temperature=0.1)
    except Exception:
        return None
    return _llm

def get_embeddings():
    global _embeddings
    if _embeddings is not None:
        return _embeddings
    
    # Lazy import HuggingFace embeddings
    from langchain.embeddings import HuggingFaceEmbeddings
    _embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    return _embeddings

def get_csv_path():
    # Resolve CSV file path relative to project root
    return os.path.join(project_root, "dataset", "dataset.csv")

def create_vector_db():
    from langchain.document_loaders.csv_loader import CSVLoader
    from langchain.vectorstores import FAISS

    csv_file = get_csv_path()
    if not os.path.exists(csv_file):
        raise FileNotFoundError(f"Could not find dataset.csv at: {csv_file}")

    # Load data from FAQ sheet
    loader = CSVLoader(file_path=csv_file, source_column="prompt", encoding="latin-1")
    data = loader.load()

    # Create a FAISS instance for vector database from 'data'
    vectordb = FAISS.from_documents(documents=data, embedding=get_embeddings())

    # Save vector database locally
    vectordb.save_local(vectordb_file_path)

def get_qa_chain(api_key=None):
    from langchain.vectorstores import FAISS
    from langchain.prompts import PromptTemplate
    from langchain.chains import RetrievalQA

    if not os.path.exists(vectordb_file_path):
        raise FileNotFoundError("Knowledgebase index not found. Please click 'Create Knowledgebase' first.")

    # Load the vector database from the local folder with compatibility for deserialization flags
    try:
        vectordb = FAISS.load_local(
            vectordb_file_path, 
            get_embeddings(), 
            allow_dangerous_deserialization=True
        )
    except TypeError:
        vectordb = FAISS.load_local(vectordb_file_path, get_embeddings())

    # Create a retriever for querying the vector database
    retriever = vectordb.as_retriever(score_threshold=0.7)

    prompt_template = """Given the following context and a question, generate an answer based on this context only.
    In the answer try to provide as much text as possible from "response" section in the source document context without making much changes.
    If the answer is not found in the context, kindly state "I don't know." Don't try to make up an answer.

    CONTEXT: {context}

    QUESTION: {question}"""

    PROMPT = PromptTemplate(
        template=prompt_template, input_variables=["context", "question"]
    )

    llm = get_llm(api_key)
    if not llm:
        raise ValueError("Google API key is not configured or is invalid.")

    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        input_key="query",
        return_source_documents=True,
        chain_type_kwargs={"prompt": PROMPT},
    )

    return chain

def analyze_sentiment(text: str) -> dict:
    """
    Analyzes the sentiment of a text using vaderSentiment.
    Returns a dictionary with sentiment category, compound score, and a representative emoji.
    """
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    analyzer = SentimentIntensityAnalyzer()
    scores = analyzer.polarity_scores(text)
    compound = scores['compound']
    
    if compound >= 0.05:
        sentiment = "Positive"
        emoji = "😊"
    elif compound <= -0.05:
        sentiment = "Negative"
        emoji = "😢"
    else:
        sentiment = "Neutral"
        emoji = "😐"
        
    return {
        "sentiment": sentiment,
        "score": compound,
        "emoji": emoji,
        "pos": scores['pos'],
        "neg": scores['neg'],
        "neu": scores['neu']
    }

def clean_words(text):
    text = text.lower()
    text = re.sub(r'[^\w\s]', '', text)
    return set(text.split())

def mock_search(query: str) -> str:
    """
    A fast keyword-based fallback search on dataset.csv when the LLM is not available.
    """
    csv_file = get_csv_path()
    if not os.path.exists(csv_file):
        return f"Dataset not found at: {csv_file}. Please verify project structure."

    query_words = clean_words(query)
    if not query_words:
        return "I didn't understand the query. Could you please rephrase?"

    best_match = None
    best_score = 0

    with open(csv_file, mode='r', encoding='latin-1') as f:
        reader = csv.DictReader(f)
        for row in reader:
            prompt_words = clean_words(row['prompt'])
            overlap = len(query_words.intersection(prompt_words))
            if overlap > best_score:
                best_score = overlap
                best_match = row['response']

    if best_score > 0:
        return best_match
    return "I don't know. (Please check our FAQ or contact our support team at support@nullclass.com)"

def get_bot_response(question: str, api_key: str = None) -> dict:
    """
    Gets the conversational chatbot response by performing sentiment analysis,
    retrieving the answer (using LLM or local mock fallback), and tailoring the output.
    """
    # 1. Detect sentiment
    sentiment = analyze_sentiment(question)
    
    # 2. Get answer based on API Key availability
    llm = get_llm(api_key)
    is_mock = False
    
    if llm:
        try:
            chain = get_qa_chain(api_key=api_key)
            raw_response = chain(question)
            answer = raw_response["result"]
        except Exception as e:
            is_mock = True
            answer = f"*(Note: Running in offline/fallback mode due to LLM error: {str(e)})*\n\n" + mock_search(question)
    else:
        is_mock = True
        answer = mock_search(question)

    # 3. Tailor response according to sentiment
    if sentiment["sentiment"] == "Positive":
        custom_answer = f"Thank you for the positive feedback! {sentiment['emoji']} We are so glad to help.\n\n{answer}"
    elif sentiment["sentiment"] == "Negative":
        custom_answer = (
            f"We are sorry to hear that. {sentiment['emoji']} Let us help you with this:\n\n{answer}\n\n"
            f"---\n"
            f"💬 **Need more help?** Please reach out to our team at **support@nullclass.com** or join our **Discord** server for quick assistance."
        )
    else:
        custom_answer = answer

    return {
        "result": custom_answer,
        "sentiment": sentiment,
        "is_mock": is_mock
    }

if __name__ == "__main__":
    # Quick CLI test
    res = get_bot_response("I love your javascript course, it is awesome!")
    print(res)
