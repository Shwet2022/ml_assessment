import pickle
import faiss
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
index = faiss.read_index("games.index")

with open("docs.pkl", "rb") as f:
    docs = pickle.load(f)

def search(query, top_k=3):
    q = model.encode([query], convert_to_numpy=True)
    distances, indices = index.search(q, top_k)
    return [docs[i] for i in indices[0]]

if __name__ == "__main__":
    user_query = input("Enter query: ")
    results = search(user_query)

    print("\nRetrieved examples:\n")
    for i, r in enumerate(results, 1):
        print(f"--- Result {i} ---")
        print(r)

    print("\nUse these retrieved examples to generate Pico-8 fantasy console code for the query above.")