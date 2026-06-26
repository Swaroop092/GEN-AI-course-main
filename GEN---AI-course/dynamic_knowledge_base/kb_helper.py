import os
import re
from dotenv import load_dotenv

# Resolve paths
project_root = os.path.dirname(os.path.abspath(__file__))
vectordb_file_path = os.path.join(project_root, "faiss_index_dynamic")
load_dotenv(dotenv_path=os.path.join(project_root, ".env"))

_embeddings = None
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

def get_embeddings():
    global _embeddings
    if _embeddings is not None:
        return _embeddings
    from langchain.embeddings import HuggingFaceEmbeddings
    _embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    return _embeddings

def add_text_to_kb(text: str, source_name: str):
    """
    Splits text into chunks and merges it into the FAISS vector database.
    """
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from langchain.vectorstores import FAISS
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    # Prepare documents with metadata
    docs = text_splitter.create_documents([text], metadatas=[{"source": source_name}])
    
    embeddings = get_embeddings()
    
    if os.path.exists(vectordb_file_path):
        # Load existing FAISS index and add new docs
        try:
            db = FAISS.load_local(vectordb_file_path, embeddings, allow_dangerous_deserialization=True)
        except TypeError:
            db = FAISS.load_local(vectordb_file_path, embeddings)
        db.add_documents(docs)
        db.save_local(vectordb_file_path)
    else:
        # Create new FAISS index
        db = FAISS.from_documents(docs, embeddings)
        db.save_local(vectordb_file_path)

def query_kb(question: str, api_key: str = None) -> dict:
    """
    Queries the dynamic database. Falls back to keyword matching if LLM is not available.
    """
    from langchain.vectorstores import FAISS
    from langchain.prompts import PromptTemplate
    from langchain.chains import RetrievalQA

    if not os.path.exists(vectordb_file_path):
        return {
            "answer": "Knowledge base is empty. Please add some files or text first!",
            "source": "System"
        }

    embeddings = get_embeddings()
    try:
        db = FAISS.load_local(vectordb_file_path, embeddings, allow_dangerous_deserialization=True)
    except TypeError:
        db = FAISS.load_local(vectordb_file_path, embeddings)
        
    llm = get_llm(api_key)
    
    if llm:
        # Use LLM QA Chain
        retriever = db.as_retriever(search_kwargs={"k": 3})
        prompt_template = """Given the following context and a question, generate an answer based on this context.
        If you don't know, kindly say "I don't know." Don't try to make up an answer.
        
        CONTEXT: {context}
        
        QUESTION: {question}"""
        
        PROMPT = PromptTemplate(template=prompt_template, input_variables=["context", "question"])
        
        chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=True,
            chain_type_kwargs={"prompt": PROMPT}
        )
        
        try:
            res = chain({"query": question})
            answer = res["result"]
            sources = list(set([doc.metadata.get("source", "Unknown") for doc in res["source_documents"]]))
            return {"answer": answer, "sources": sources}
        except Exception as e:
            # Fallback to local raw chunk return on API failure
            docs = db.similarity_search(question, k=1)
            return {
                "answer": f"*(Offline fallback due to API error: {str(e)})*\n\nClosest matched content:\n{docs[0].page_content}",
                "sources": [docs[0].metadata.get("source", "Unknown")]
            }
    else:
        # Fallback to local raw chunk return
        docs = db.similarity_search(question, k=1)
        if docs:
            return {
                "answer": f"*(Offline/Mock Mode)*\n\nClosest matched content in knowledge base:\n\n{docs[0].page_content}",
                "sources": [docs[0].metadata.get("source", "Unknown")]
            }
        return {"answer": "No matching information found.", "sources": []}
