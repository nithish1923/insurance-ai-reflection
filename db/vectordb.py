from openai import OpenAI
import hashlib
import numpy as np
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

documents = []
embeddings = []
indexed_policy_hashes = set()

# -------- Split text --------
def split_text(text, chunk_size=300):
    words = text.split()
    return [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]

# -------- Store ALL chunks (NO FILTER) --------
def store_policy(text, doc_id):
    # Streamlit reruns the script after UI interactions. Avoid re-embedding
    # identical policy content on every rerun.
    content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
    if content_hash in indexed_policy_hashes:
        return

    chunks = split_text(text)

    for chunk in chunks:
        emb = client.embeddings.create(
            model="text-embedding-3-small",
            input=chunk
        ).data[0].embedding

        documents.append(chunk)
        embeddings.append(emb)

    indexed_policy_hashes.add(content_hash)

# -------- Similarity --------
def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

# -------- Retrieve --------
def retrieve_policy(query, top_k=5):

    if not documents:
        return "No policy data available"

    query_emb = client.embeddings.create(
        model="text-embedding-3-small",
        input=query
    ).data[0].embedding

    scores = []

    for i, emb in enumerate(embeddings):
        score = cosine_similarity(query_emb, emb)
        scores.append((score, documents[i]))

    scores.sort(reverse=True)

    return "\n".join([doc for _, doc in scores[:top_k]])
