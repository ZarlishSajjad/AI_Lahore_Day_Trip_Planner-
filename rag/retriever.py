
import os
import glob
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(BASE_DIR, "rag", "documents")

documents = []

for filepath in glob.glob(os.path.join(DOCS_DIR, "*.txt")):
    with open(filepath, "r", encoding="utf-8") as file:
        documents.append({
            "source": os.path.basename(filepath),
            "content": file.read()
        })

if not documents:
    raise ValueError("No RAG documents found!")

vectorizer = TfidfVectorizer(stop_words="english")
document_vectors = vectorizer.fit_transform(
    [doc["content"] for doc in documents]
)


def retrieve_documents(query, top_k=3):
    query_vector = vectorizer.transform([query])
    scores = cosine_similarity(
        query_vector, document_vectors
    )[0]

    ranked_indices = scores.argsort()[::-1][:top_k]

    return [
        {
            "source": documents[i]["source"],
            "content": documents[i]["content"],
            "score": float(scores[i])
        }
        for i in ranked_indices
    ]
