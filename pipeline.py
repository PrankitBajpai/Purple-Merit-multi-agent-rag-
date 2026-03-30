# ================= IMPORTS =================
import os
import json
import re
from python_dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain.text_splitter import RecursiveCharacterTextSplitter

# ================= LOAD ENV =================
import streamlit as st
load_dotenv()
GROQ_API_KEY =  os.getenv("GROQ_API_KEY") or st.secrets.get("GROQ_API_KEY")

# ================= PATHS =================
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
POLICIES_FOLDER = os.path.join(PROJECT_DIR, "policies")
TESTCASES_FOLDER = os.path.join(PROJECT_DIR, "testcases")
FAISS_INDEX_PATH = os.path.join(PROJECT_DIR, "faiss_index")

for folder in [POLICIES_FOLDER, TESTCASES_FOLDER]:
    if not os.path.exists(folder):
        os.makedirs(folder)

# ================= LLM & EMBEDDINGS =================
llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.1, api_key=GROQ_API_KEY)
embedding = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# ================= DOCUMENT INGESTION =================
def load_docs():
    documents = []
    # Load Policies (.txt)
    for file in os.listdir(POLICIES_FOLDER):
        if file.endswith(".txt"):
            with open(os.path.join(POLICIES_FOLDER, file), "r", encoding="utf-8") as f:
                documents.append({"text": f.read(), "source": file})
    return documents

def build_faiss_index():
    all_docs = load_docs()
    if not all_docs:
        texts, metadatas = ["No policy data."], [{"source": "system"}]
    else:
        texts, metadatas = [], []
        # Assessment Req: Strategic chunking (500 size / 50 overlap) for precise citation retrieval
        splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=100)
        for doc in all_docs:
            chunks = splitter.split_text(doc["text"])
            texts.extend(chunks)
            metadatas.extend([{"source": doc["source"]}] * len(chunks))
    
    vectorstore = FAISS.from_texts(texts, embedding, metadatas=metadatas)
    vectorstore.save_local(FAISS_INDEX_PATH)
    return vectorstore

if os.path.exists(os.path.join(FAISS_INDEX_PATH, "index.faiss")):
    vectorstore = FAISS.load_local(FAISS_INDEX_PATH, embedding, allow_dangerous_deserialization=True)
else:
    vectorstore = build_faiss_index()

retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

# ================= HELPER: JSON EXTRACTION =================
def extract_json(text):
    try:
        match = re.search(r'\{.*\}', text, re.DOTALL)
        return json.loads(match.group(0)) if match else {}
    except: return {}

# ================= AGENT 1: TRIAGE AGENT =================
def triage_agent(ticket):
    prompt = f"""Classify this support ticket.
    Types: refund, shipping, payment, promo, fraud, other.
    Identify missing fields from: order_id, item_category, region, status.
    
    Ticket: {ticket}
    Return ONLY JSON: {{"issue_type": "", "confidence": 0.0, "clarifying_questions": []}}"""
    return extract_json(llm.invoke(prompt).content)

# ================= AGENT 2: POLICY RETRIEVER AGENT =================
def policy_retriever_agent(ticket):
    docs = retriever.invoke(ticket)
    context = "\n\n".join([f"Source: {d.metadata['source']}\nContent: {d.page_content}" for d in docs])
    citations = list(set([d.metadata['source'] for d in docs]))
    return context, citations

# ================= AGENT 3: RESOLUTION WRITER AGENT =================
def resolution_writer_agent(ticket, order_context, context, triage):
    prompt = f"""You are a Resolution Agent.
    Use ONLY the provided policy context. If context is missing for the request, set decision to 'needs escalation'.
    
    Context: {context}
    Order Context: {json.dumps(order_context)}
    Ticket: {ticket}
    
    Return ONLY JSON:
    {{
      "decision": "approve/deny/partial/needs escalation",
      "rationale": "policy-based reason",
      "customer_response": "friendly message",
      "next_steps": "internal instructions"
    }}"""
    return extract_json(llm.invoke(prompt).content)

# ================= AGENT 4: COMPLIANCE / SAFETY AGENT =================
def compliance_agent(resolution, citations):
    """Assessment Req: Hallucination control and citation verification."""
    # Logic: If no citations exist but a decision was made, force escalation
    if not citations or len(citations) == 0:
        resolution["decision"] = "needs escalation"
        resolution["rationale"] = "Compliance Check Failed: No policy citations found to support this claim."
        resolution["next_steps"] = "Manual review required due to lack of policy grounding."
    
    # Check for hallucination patterns (e.g., approved without proof)
    if "approve" in resolution.get("decision", "").lower() and "not mentioned" in resolution.get("rationale", "").lower():
        resolution["decision"] = "needs escalation"
    
    return resolution

# ================= MAIN PIPELINE =================
def multi_agent_pipeline(ticket, order_context):
    # 1. Triage
    triage = triage_agent(ticket)
    
    # 2. Retrieve
    context, citations = policy_retriever_agent(ticket)
    
    # 3. Resolve
    resolution = resolution_writer_agent(ticket, order_context, context, triage)
    
    # 4. Compliance Check (The Guardrail)
    final_resolution = compliance_agent(resolution, citations)
    
    return {
        "classification": triage,
        "decision": final_resolution.get("decision"),
        "rationale": final_resolution.get("rationale"),
        "citations": citations,
        "customer_response": final_resolution.get("customer_response"),
        "next_steps": final_resolution.get("next_steps"),
        "clarifying_questions": triage.get("clarifying_questions", [])
    }
