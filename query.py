import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')
client = chromadb.PersistentClient(path='./chroma_db')
collection = client.get_or_create_collection(name='manual')

# --- 1. THE MACHINE BLUEPRINT ---
def retrieve(question, k=5):
    q_embedding = model.encode(question).tolist()
    results = collection.query(
        query_embeddings=[q_embedding],
        n_results=k
    )
    for i in range(len(results['documents'][0])):
        print(f"\n--- Result {i+1} | Page {results['metadatas'][0][i]['page']} ---")
        print(results['documents'][0][i][:300])

# --- 2. PULLING THE TRIGGER ---
# (Notice how these lines touch the left wall!)
question = "How do I check the fuel system?"
retrieve(question)