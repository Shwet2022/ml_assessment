# Machine Learning Assessment

This project is a submission for the Machine Learning Assessment Task.

It contains two parts:

1. Scraping the first 100 PICO-8 game entries from the provided Lexaloffle listing
2. Building a simple RAG-style search interface using Streamlit for querying the dataset and retrieving relevant examples for Pico-8 fantasy console code generation

---

## Project Files

- `scrape.py` → scrapes the first 100 game entries and saves them in CSV format
- `games.csv` → scraped dataset
- `app.py` → Streamlit-based RAG search interface
- `requirements.txt` → required Python packages
- `README.md` → project documentation

Optional generated files after running the app:
- `games.index` → FAISS vector index
- `docs.pkl` → stored text documents for retrieval

---

## Dataset Fields

The CSV contains the following fields:

- `name`
- `author`
- `artwork`
- `game_code`
- `license`
- `like_count`
- `description`
- `top_5_comments`
- `url`

---

## Tech Stack

- Python
- Requests
- BeautifulSoup
- Pandas
- Sentence Transformers
- FAISS
- Streamlit

---

## Installation

Create and activate a virtual environment if needed, then install dependencies:

```bash
pip install -r requirements.txt