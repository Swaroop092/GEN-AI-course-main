import os
import csv
import re

# Resolve file paths relative to this helper
current_dir = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(current_dir, "medquad_subset.csv")

# Medical terminology lists for Entity Recognition
SYMPTOMS_KEYWORDS = [
    "cough", "fever", "fatigue", "pain", "headache", "shortness of breath", 
    "nausea", "blurred vision", "increased thirst", "frequent urination", 
    "wheezing", "lump", "swelling", "chills", "sore throat", "stuffy nose",
    "runny nose", "body aches", "vomiting", "diarrhea"
]

DISEASES_KEYWORDS = [
    "diabetes", "asthma", "hypertension", "high blood pressure", "breast cancer", 
    "cancer", "influenza", "flu", "covid-19", "covid", "heart disease"
]

TREATMENTS_KEYWORDS = [
    "insulin", "metformin", "inhaler", "albuterol", "chemotherapy", "radiation", 
    "mastectomy", "lumpectomy", "beta-blockers", "lifestyle modifications", 
    "vaccine", "rest", "fluids", "antiviral", "diuretics", "ace inhibitors"
]

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^\w\s]', '', text)
    return text

def extract_medical_entities(text: str) -> dict:
    """
    Scans the query for known medical symptoms, diseases, and treatments.
    Returns a dictionary of matched entities.
    """
    cleaned = clean_text(text)
    matched_symptoms = []
    matched_diseases = []
    matched_treatments = []

    # Find symptoms
    for sym in SYMPTOMS_KEYWORDS:
        if sym in cleaned:
            matched_symptoms.append(sym.title())
            
    # Find diseases
    for dis in DISEASES_KEYWORDS:
        if dis in cleaned:
            # Format high blood pressure nicely
            if dis == "high blood pressure":
                matched_diseases.append("Hypertension")
            else:
                matched_diseases.append(dis.title())
                
    # Find treatments
    for treat in TREATMENTS_KEYWORDS:
        if treat in cleaned:
            matched_treatments.append(treat.title())

    # De-duplicate
    return {
        "Symptoms": list(set(matched_symptoms)),
        "Diseases": list(set(matched_diseases)),
        "Treatments": list(set(matched_treatments))
    }

def get_medical_answer(query: str) -> dict:
    """
    Performs word-overlap matching to retrieve the most relevant answer from the MedQuAD dataset.
    """
    if not os.path.exists(CSV_PATH):
        return {
            "question": "N/A",
            "answer": "MedQuAD dataset file not found locally. Please build the CSV.",
            "entities": {"Symptoms": [], "Diseases": [], "Treatments": []}
        }
        
    entities = extract_medical_entities(query)
    
    # Process query words
    query_cleaned = clean_text(query)
    query_words = set(query_cleaned.split())
    if not query_words:
        return {
            "question": "N/A",
            "answer": "Please ask a specific medical question.",
            "entities": entities
        }

    best_question = None
    best_answer = None
    best_score = 0

    with open(CSV_PATH, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            q_clean = clean_text(row['question'])
            q_words = set(q_clean.split())
            overlap = len(query_words.intersection(q_words))
            
            # Simple weighting: if a disease matches, give it extra score weight
            for dis in DISEASES_KEYWORDS:
                if dis in q_clean and dis in query_cleaned:
                    overlap += 2
                    
            if overlap > best_score:
                best_score = overlap
                best_question = row['question']
                best_answer = row['answer']

    if best_score > 0:
        return {
            "question": best_question,
            "answer": best_answer,
            "entities": entities
        }
        
    return {
        "question": "N/A",
        "answer": "I don't have this specific information in my MedQuAD subset. Please ask about Diabetes, Hypertension, Breast Cancer, Asthma, or the Flu.",
        "entities": entities
    }

if __name__ == "__main__":
    test_query = "What are the symptoms and treatments of Diabetes?"
    print(get_medical_answer(test_query))
