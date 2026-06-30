
import streamlit as st

import chromadb
from sentence_transformers import SentenceTransformer
from groq import Groq
from google import genai
from google.genai import types
from PIL import Image
import json
import io
from ecl import get_blank_ecl, update_ecl_from_vision
from dotenv import load_dotenv
import os
load_dotenv()


st.set_page_config(page_title="DRISHTI-AI", page_icon="✈️", layout="wide")
st.title("✈️ DRISHTI-AI — Aircraft Maintenance Assistant")
st.caption("AI-powered inspection and documentation for aviation maintenance.")

@st.cache_resource
def load_rag():
    model = SentenceTransformer('all-MiniLM-L6-v2')
    client_db = chromadb.PersistentClient(path='./chroma_db')
    collection = client_db.get_or_create_collection(name='manual')
    groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    return model, collection, groq_client

@st.cache_resource
def load_vision():
    return genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

model, collection, groq_client = load_rag()
vision_client = load_vision()

tab1, tab2 = st.tabs(["🔍 Visual Inspection", "📖 Manual Assistant"])

# ─── TAB 1: VISUAL INSPECTION ───
with tab1:
    st.header("Engine Visual Inspection")
    st.write("Upload a photo of any engine component. AI will inspect it and auto-fill the Equipment Check List.")

    uploaded_file = st.file_uploader(
        "Upload engine photo",
        type=['jpg', 'jpeg', 'png']
    )

    if uploaded_file:
        image = Image.open(uploaded_file)
        st.image(image, caption="Uploaded image", width=500)

        if st.button("🔍 Run Inspection"):
            with st.spinner("Analysing image with Gemini Vision..."):

                prompt = """You are a licensed aircraft maintenance engineer 
inspecting an engine compartment during routine maintenance.

Examine every visible detail carefully.

Respond in this exact JSON format only, no other text:
{
  "component_identified": "description",
  "condition": "Good/Fair/Poor",
  "protective_caps_present": false,
  "fluid_lines_condition": "description",
  "fasteners_condition": "description",
  "surface_condition": "description",
  "cleanliness": "description",
  "defects_found": ["defect 1", "defect 2"],
  "severity": 3,
  "ecl_status": "PASS or FLAG or FAIL",
  "recommended_action": "specific action"
}"""

                response = vision_client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=[image, prompt],
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json"
                    )
                )

                vision_data = json.loads(response.text)

            # Show vision summary
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Condition", vision_data['condition'])
            with col2:
                st.metric("Severity", f"{vision_data['severity']}/10")
            with col3:
                status = vision_data['ecl_status']
                color = "🟢" if status == "PASS" else "🟡" if status == "FLAG" else "🔴"
                st.metric("ECL Status", f"{color} {status}")

            st.subheader("Component Identified")
            st.write(vision_data['component_identified'])

            if vision_data['defects_found']:
                st.subheader("⚠️ Defects Found")
                for defect in vision_data['defects_found']:
                    st.warning(defect)

            st.subheader("Recommended Action")
            st.info(vision_data['recommended_action'])

            # Auto-fill ECL
            st.subheader("📋 Equipment Check List — Auto-filled")
            ecl = get_blank_ecl()
            ecl = update_ecl_from_vision(ecl, vision_data)

            for item in ecl['items']:
                status = item['status']
                if status == 'PASS':
                    icon = "✅"
                elif status == 'FLAG':
                    icon = "⚠️"
                elif status == 'FAIL':
                    icon = "❌"
                else:
                    icon = "⏳"

                st.write(f"{icon} **[{item['section']}]** {item['check']}")
                if item['findings']:
                    st.caption(f"Finding: {item['findings']}")

            st.success(f"ECL auto-filled at {ecl['inspection_date']}")

# ─── TAB 2: RAG MANUAL ASSISTANT ───
with tab2:
    st.header("Maintenance Manual Assistant")
    st.write("Ask any question about the aircraft maintenance manual.")

    def retrieve(question, k=5):
        q_embedding = model.encode(question).tolist()
        results = collection.query(
            query_embeddings=[q_embedding],
            n_results=k,
            include=['documents', 'metadatas']
        )
        chunks = []
        for doc, meta in zip(results['documents'][0],
                             results['metadatas'][0]):
            chunks.append({'text': doc, 'page': meta['page']})
        return chunks

    def ask(question):
        chunks = retrieve(question)
        context = ""
        for c in chunks:
            context += f"[Page {c['page']}]\n{c['text']}\n\n"

        prompt = f"""You are a maintenance manual assistant.
Answer the question using ONLY the manual excerpts below.
Always cite the page number in your answer.
If the answer is not in the excerpts, say 
"This information was not found in the manual."

MANUAL EXCERPTS:
{context}

QUESTION: {question}

ANSWER:"""

        response = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            temperature=0,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content, chunks

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if question := st.chat_input("Ask a question about the manual..."):
        st.session_state.messages.append({
            "role": "user",
            "content": question
        })
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Searching manual..."):
                answer, chunks = ask(question)
            st.markdown(answer)
            with st.expander("📄 Source pages used"):
                for c in chunks:
                    st.markdown(f"**Page {c['page']}**")
                    st.caption(c['text'][:300])

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })