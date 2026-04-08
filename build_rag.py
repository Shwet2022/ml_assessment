import pandas as pd
import pickle
from sentence_transformers import SentenceTransformer
import faiss

df = pd.read_csv("games.csv").fillna("")

docs = []
for _, row in df.iterrows():
    text = f"""
Name: {row['name']}
Author: {row['author']}
Game Code: {row['game_code']}
License: {row['license']}
Description: {row['description']}
Comments: {row['top_5_comments']}
"""
    docs.append(text.strip())

model = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = model.encode(docs, convert_to_numpy=True)

index = faiss.IndexFlatL2(embeddings.shape[1])
index.add(embeddings)

faiss.write_index(index, "games.index")

with open("docs.pkl", "wb") as f:
    pickle.dump(docs, f)

print("RAG database built successfully.")