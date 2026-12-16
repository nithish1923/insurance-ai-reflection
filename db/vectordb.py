import hashlib
import os

import numpy as np
import streamlit as st
from openai import OpenAI

_client = None


def _get_client():
    """Create the OpenAI client only when an embedding operation is requested."""
    global _client
    if _client is None:
        _client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    return _client


def _session_store():
    """Return an isolated in-memory vector store for the current Streamlit session."""
    defaults = {
        "policy_documents": [],
        "policy_embeddings": [],
        "indexed_policy_hashes": set(),
    }
    for key, default in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default.copy() if isinstance(default, (list, set)) else default
    return (
        st.session_state["policy_documents"],
        st.session_state["policy_embeddings"],
        st.session_state["indexed_policy_hashes"],
    )


def split_text(text, chunk_size=300):
    words = text.split()
    return [" ".join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)]


def store_policy(text, doc_id):
    """Embed a policy once per Streamlit session, without partial writes on API failure."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Policy text must be a non-empty string")

    documents, embeddings, indexed_hashes = _session_store()
    content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
    if content_hash in indexed_hashes:
        return

    chunks = split_text(text)
    client = _get_client()
    new_embeddings = [
        client.embeddings.create(
            model="text-embedding-3-small",
            input=chunk,
        ).data[0].embedding
        for chunk in chunks
    ]

    # Commit to session state only after every embedding call succeeds.
    documents.extend(chunks)
    embeddings.extend(new_embeddings)
    indexed_hashes.add(content_hash)


def cosine_similarity(a, b):
    denominator = np.linalg.norm(a) * np.linalg.norm(b)
    if denominator == 0:
        return 0.0
    return float(np.dot(a, b) / denominator)


def retrieve_policy(query, top_k=5):
    documents, embeddings, _ = _session_store()
    if not documents:
        return "No policy data available"
    if top_k <= 0:
        return ""

    query_emb = _get_client().embeddings.create(
        model="text-embedding-3-small",
        input=query,
    ).data[0].embedding

    scores = [
        (cosine_similarity(query_emb, embedding), document)
        for document, embedding in zip(documents, embeddings)
    ]
    scores.sort(key=lambda item: item[0], reverse=True)
    return "\n".join(document for _, document in scores[:top_k])
