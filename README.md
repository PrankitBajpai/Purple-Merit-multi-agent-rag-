# Purple-Merit-multi-agent-rag Assessment – 2
# 🧠 Multi-Agent RAG for E-commerce Support Resolution

An intelligent **multi-agent Retrieval-Augmented Generation (RAG)** system that automates customer support decisions using policy documents—while enforcing strict **anti-hallucination, citation grounding, and compliance checks**.

---

## 🚀 Overview

This project implements a **4-agent pipeline** that processes customer support tickets and generates:

* ✅ Policy-grounded decisions
* 📚 Citation-backed reasoning
* 🛡️ Safety-checked outputs
* 💬 Customer-ready responses

It is designed to handle **real-world ambiguity, exceptions, and policy conflicts** in e-commerce support workflows.

---

## 🏗️ Architecture

```mermaid
flowchart TD
    A[Customer Ticket + Order Context] --> B[Triage Agent]
    B --> C[Policy Retriever Agent]
    C --> D[Resolution Writer Agent]
    D --> E[Compliance / Safety Agent]
    E --> F[Final Structured Output]

    C -->|FAISS Vector DB| G[(Policy Embeddings)]
```

---

## 🤖 Agents

### 1. 🧭 Triage Agent

* Classifies issue type:

  * refund / shipping / payment / promo / fraud / other
* Identifies missing fields
* Generates clarifying questions

---

### 2. 📚 Policy Retriever Agent

* Uses **FAISS vector database**
* Retrieves top-k relevant policy chunks
* Returns:

  * Context
  * Citations (source documents)

---

### 3. ✍️ Resolution Writer Agent

* Generates structured response:

  * Decision
  * Rationale
  * Customer message
* Strict rule:

  > ❗ Uses ONLY retrieved policy context

---

### 4. 🛡️ Compliance / Safety Agent

* Prevents hallucinations
* Enforces:

  * Citation presence
  * Policy grounding
* Can:

  * Override decision → `needs escalation`

---

## 📂 Project Structure

```
.
├── app.py
├── pipeline.py
├── policies/              # 📚 Policy documents (12 files)
├── testcase/              # 🧪 20 test cases (JSON)
├── faiss_index/           # ⚠️ Generated (ignored in git)
├── .env                   # ⚠️ API keys (ignored)
├── .gitignore
└── README.md
```

---

## 📊 Dataset

### 📚 Policy Corpus (`/policies`)

* 12 documents (~25,000+ words)
* Covers:

  * Returns & refunds (incl. exceptions)
  * Cancellations
  * Shipping & delivery
  * Promotions & coupons
  * Disputes (damaged, missing items)
  * Special categories:

    * Perishables
    * Hygiene
    * Final sale
    * Marketplace vs first-party

---

### 🧪 Test Cases (`/testcase/testcases.json`)

Total: **20 tickets**

| Type            | Count |
| --------------- | ----- |
| Standard cases  | 8     |
| Exception-heavy | 6     |
| Conflict cases  | 3     |
| Not-in-policy   | 3     |

Each test includes:

* Ticket text
* Order context JSON

---

## ⚙️ Tech Stack

* **LLM**: Groq (LLaMA 3.1 8B Instant)
* **Embeddings**: all-MiniLM-L6-v2
* **Vector DB**: FAISS
* **Framework**: LangChain
* **Language**: Python

---

## 🔧 Setup Instructions

### 1. Clone repo

```bash
https://github.com/PrankitBajpai/Purple-Merit-multi-agent-rag-
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Add environment variables

Create `.env` file:

```
GROQ_API_KEY=your_api_key_here
```

---

### 4. Run pipeline

```bash
python app.py
```

---

## 🧠 RAG Design Choices

### 🔹 Chunking Strategy

* Size: **600 tokens**
* Overlap: **100 tokens**
* Reason:

  * Ensures semantic completeness
  * Improves citation accuracy

---

### 🔹 Retriever Settings

* Top-K: `4`
* Metadata: source file tracking
* Goal:

  * High precision
  * Avoid noisy retrieval

---

### 🔹 Anti-Hallucination Controls

✅ Evidence-only prompting
✅ Mandatory citation requirement
✅ Compliance agent guardrail
✅ Escalation fallback

---

## 📤 Output Format

```json
{
  "classification": {
    "issue_type": "refund",
    "confidence": 0.92
  },
  "clarifying_questions": [],
  "decision": "approve",
  "rationale": "Based on perishable goods policy...",
  "citations": ["perishable.txt"],
  "customer_response": "We understand your concern...",
  "next_steps": "Process refund"
}
```

---

## 📈 Evaluation

### Metrics

* ✅ Citation Coverage Rate: % responses with valid citations
* ❌ Unsupported Claim Rate: manual audit
* ⚠️ Escalation Accuracy: correct handling of edge cases

---

### Example Scenarios

#### ✅ Exception Case

* Perishable item → partial refund

#### ⚠️ Conflict Case

* Marketplace vs regional policy → escalation

#### ❓ Ambiguous Case

* Missing order info → clarifying questions

---

## 🔒 Safety & Compliance

* No response without policy grounding
* Automatic escalation if:

  * No citations found
  * Weak or conflicting evidence
* Prevents:

  * Hallucinated policies
  * Unsafe approvals

---

## 🚧 Limitations

* Depends on policy coverage
* No real-time API integration (mock context)
* Basic compliance heuristics

---

## 🔮 Future Improvements

* Add LangGraph / CrewAI orchestration
* Fine-tuned domain-specific LLM
* UI dashboard for support agents
* Advanced citation validation
* Multi-language support

---

## 📜 License

MIT License

---

## 👨‍💻 Author

**Prankit Bajpai**

---

## ⭐ If you like this project

Give it a star on GitHub!

