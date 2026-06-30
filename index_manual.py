import chromadb
from sentence_transformers import SentenceTransformer
from pdf_extract import extract_pages, chunk_pages

print("Loading embedding model...")
model= SentenceTransformer('all-MiniLM-L6-v2')

print("Loading PDF and extracting pages...")
pages=extract_pages('cessna172.pdf')
print(f"Extracted {len(pages)} pages")
chunks=chunk_pages(pages)
print(f"Total chunks to index:{len(chunks)}")

print("Connecting to ChromaDB...")
client=chromadb.PersistentClient(path='./chroma_db')
collection=client.get_or_create_collection(name='manual')
print("Embedding and storing chunks...")
texts=[c['text'] for c in chunks]
embeddings=model.encode(texts, show_progress_bar= True)
print("Converting embeddings...")
embeddings_list = embeddings.tolist()
print(f"First embedding length: {len(embeddings_list[0])}")

print("Adding to ChromaDB...")
try:
    collection.add(
        ids=[str(c['chunk_id']) for c in chunks],
        embeddings=embeddings_list,
        documents=texts,
        metadatas=[{'page': c['page']} for c in chunks]
    )
    print(f"Done! {len(chunks)} chunks stored.")
except Exception as e:
    print(f"ERROR TYPE: {type(e)}")
    print(f"ERROR: {e}")

"""collection: The variable holding our opened database spreadsheet table named 'manual'.

.add(...): The specialized command built by ChromaDB to input records. It strictly demands that all columns passed into it have the exact same length."""