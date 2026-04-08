import pickle
import pandas as pd
import streamlit as st
from sentence_transformers import SentenceTransformer
import faiss
import os

st.set_page_config(page_title="PICO-8 RAG Search", layout="wide")

st.title("PICO-8 Game RAG Explorer")
st.write("Search similar PICO-8 games and use the retrieved examples to guide fantasy console code generation.")

CSV_FILE = "games.csv"
INDEX_FILE = "games.index"
DOCS_FILE = "docs.pkl"

@st.cache_resource
def load_model():
    return SentenceTransformer("all-MiniLM-L6-v2")

def build_rag():
    df = pd.read_csv(CSV_FILE).fillna("")

    docs = []
    for _, row in df.iterrows():
        text = f"""
Name: {row['name']}
Author: {row['author']}
Game Code: {row['game_code']}
License: {row['license']}
Description: {row['description']}
Comments: {row['top_5_comments']}
Artwork: {row['artwork']}
URL: {row['url']}
"""
        docs.append(text.strip())

    model = load_model()
    embeddings = model.encode(docs, convert_to_numpy=True)

    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(embeddings)

    faiss.write_index(index, INDEX_FILE)

    with open(DOCS_FILE, "wb") as f:
        pickle.dump(docs, f)

    return len(docs)

@st.cache_resource
def load_rag():
    model = load_model()
    index = faiss.read_index(INDEX_FILE)

    with open(DOCS_FILE, "rb") as f:
        docs = pickle.load(f)

    return model, index, docs

if not os.path.exists(INDEX_FILE) or not os.path.exists(DOCS_FILE):
    st.info("RAG index not found. Building it from games.csv...")
    count = build_rag()
    st.success(f"Built RAG database with {count} entries.")

model, index, docs = load_rag()

query = st.text_input("Enter your query", placeholder="Generate a pico-8 platformer with enemies and coins")

top_k = st.slider("Number of retrieved examples", min_value=1, max_value=5, value=3)

if st.button("Search"):
    if query.strip():
        q_embedding = model.encode([query], convert_to_numpy=True)
        distances, indices = index.search(q_embedding, top_k)

        st.subheader("Retrieved Examples")
        for i, idx in enumerate(indices[0], 1):
            st.markdown(f"### Result {i}")
            st.text(docs[idx])

        st.subheader("Prompt for Code Generation")
        retrieved_text = "\n\n".join([docs[idx] for idx in indices[0]])
        final_prompt = f"""
Use the following retrieved PICO-8 game examples as context:

{retrieved_text}

Now generate compact and valid Pico-8 fantasy console code for this request:
{query}
"""
        st.code(final_prompt, language="text")
    else:
        st.warning("Please enter a query.")