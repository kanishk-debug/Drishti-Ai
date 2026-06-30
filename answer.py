import chromadb
from sentence_transformers import SentenceTransformer
from groq import Groq
import os
from dotenv import load_dotenv



model=SentenceTransformer('all-MiniLM-L6-v2')
client_db=chromadb.PersistentClient(path="./chroma_db")
collection=client_db.get_or_create_collection(name="manual")
load_dotenv() 
groq_client=Groq(api_key=os.getenv("GROQ_API_KEY"))

def retrieve(question, k=5):
    q_embedding=model.encode(question).tolist()

    results=collection.query(
        query_embeddings=[q_embedding],
        n_results=k,
        include=["documents", "metadatas"]
    )
    chunks=[]
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        chunks.append({
            "text":doc, "page": meta["page"]
        })
    return chunks
    
def build_prompt(question, chunks):
    context=""
    for c in chunks:
        context+= f"[Page {c['page']}]\n{c['text']}\n\n"
    prompt = f"""You are a maintenance manual assistant.
Answer the question using ONLY the manual excerpts below.
 Always cite the page number in your answer.
If the answer is not in the excerpts, say "This information was not found in the manual."
MANUAL EXCERPTS:
{context}

QUESTION: {question}

ANSWER:"""
    return prompt

def ask(question):
    chunks=retrieve(question)
    prompt= build_prompt(question,chunks)
    response=groq_client.chat.completions.create(
        model="llama-3.1-8b-instant",
        temperature=0,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# Test
question = "What are the torque specifications for engine mount bolts?"
print(ask(question))

    
