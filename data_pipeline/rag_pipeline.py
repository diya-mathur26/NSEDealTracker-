from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import os
import pickle

DOC_FOLDER = "rag_documents/sun_pharma_ranbaxy"
CHUNK_SIZE = 500  # characters per chunk
CHUNK_OVERLAP = 100

print("Loading embedding model (first run downloads it, ~90MB)...")
model = SentenceTransformer("all-MiniLM-L6-v2")

def extract_text_from_pdf(filepath):
    reader = PdfReader(filepath)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def chunk_text(text, source_name, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append({"text": chunk, "source": source_name})
        start += chunk_size - overlap
    return chunks

# Step 1: Read all PDFs and chunk them
all_chunks = []
for filename in os.listdir(DOC_FOLDER):
    if filename.endswith(".pdf"):
        filepath = os.path.join(DOC_FOLDER, filename)
        print(f"\nReading {filename}...")
        text = extract_text_from_pdf(filepath)
        print(f"  Extracted {len(text)} characters")
        chunks = chunk_text(text, filename)
        print(f"  Split into {len(chunks)} chunks")
        all_chunks.extend(chunks)

print(f"\nTotal chunks across all documents: {len(all_chunks)}")

# Step 2: Embed all chunks
print("\nEmbedding all chunks...")
chunk_texts = [c["text"] for c in all_chunks]
embeddings = model.encode(chunk_texts, show_progress_bar=True)

# Save everything so we don't have to re-embed every time
with open("../cache/sun_pharma_rag_index.pkl", "wb") as f:
    pickle.dump({"chunks": all_chunks, "embeddings": embeddings}, f)

print("\nSaved index to cache/sun_pharma_rag_index.pkl")

# Step 3: Test retrieval with a real query
def retrieve(query, top_k=3):
    query_embedding = model.encode([query])
    similarities = cosine_similarity(query_embedding, embeddings)[0]
    top_indices = similarities.argsort()[-top_k:][::-1]
    print(f"\nQuery: '{query}'")
    print(f"Top {top_k} most relevant chunks:\n")
    for idx in top_indices:
        print(f"  [Score: {similarities[idx]:.3f}] Source: {all_chunks[idx]['source']}")
        print(f"  Text: {all_chunks[idx]['text'][:300]}...\n")

# Test it on the exact claim we're looking for
retrieve("What synergies did management expect from this merger?")