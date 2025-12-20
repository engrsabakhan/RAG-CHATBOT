# 📄 RAG-Based Document Search System

<!-- Front Image Placeholder -->

<p align="center">
  <img width="955" height="443" alt="image" src="https://github.com/user-attachments/assets/ef2ee48a-85d0-48ec-90ed-8872362c7c49" />

</p>

<p align="center">
  <b>A production-ready Retrieval-Augmented Generation (RAG) system using FastAPI, FAISS, and Transformer-based embeddings.</b>
</p>

---

## 📑 Table of Contents

1. <a href="#overview">Overview</a>
2. <a href="#features">Key Features</a>
3. <a href="#tech-stack">Technology Stack</a>
4. <a href="#project-structure">Project Structure</a>
5. <a href="#installation">Installation & Setup</a>
6. <a href="#running">Running the Application</a>
7. <a href="#api">API Overview</a>
8. <a href="#frontend">Frontend</a>
9. <a href="#docker">Docker Support</a>
10. <a href="#future">Future Improvements</a>

---

<h2 id="overview">📌 Overview</h2>

This system implements a **Retrieval-Augmented Generation (RAG)** pipeline that allows users to upload PDF documents and perform **semantic search** using transformer-based embeddings. The backend is powered by **FastAPI**, while the frontend provides a clean and simple interface for interaction.

---

<h2 id="features">✨ Key Features</h2>

* 📄 PDF document ingestion
* 🔍 Semantic search using sentence embeddings
* 🧠 Transformer-based embedding models (CPU-safe)
* ⚡ FastAPI-based REST backend
* 🗂️ FAISS vector database for fast similarity search
* 🌐 Lightweight HTML/CSS/JS frontend
* 🐳 Docker-ready backend

---

<h2 id="tech-stack">🛠️ Technology Stack</h2>

### Backend

* FastAPI
* Uvicorn
* Pydantic v2
* Python-dotenv
* PyPDF2
* Sentence-Transformers
* Transformers
* Torch (CPU only)
* FAISS (CPU)

### Frontend

* HTML5
* CSS3
* JavaScript (Vanilla)

---

<h2 id="project-structure">📂 Project Structure</h2>

```text
rag-chatbot/
│
├── backend/
│   ├── data/                 # FAISS index & uploads (gitignored)
│   │   ├── faiss_index/
│   │   └── uploads/
│   │
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── embeddings.py
│   │   ├── llm.py
│   │   ├── loader.py
│   │   ├── pipeline.py
│   │   ├── retriever.py
│   │   ├── splitter.py
│   │   └── vectordb.py
│   │
│   ├── config.py
│   ├── main.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .dockerignore
│   └── test.pdf              # Sample PDF (optional)
│
├── frontend/
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   └── .hintrc
│
├── .gitignore
├── .gitattributes
├── LICENSE
├── README.md
└── venv/                     # Local virtual env (not committed)
```

> **Note:** `venv/`, `backend/data/`, `__pycache__/`, and environment files are intentionally excluded via `.gitignore`.

---

<h2 id="installation">⚙️ Installation & Setup</h2>

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

---

<h2 id="running">▶️ Running the Application</h2>

### Start Backend Server

```bash
uvicorn main:app --reload
```

Backend will be available at:

```
http://127.0.0.1:8000
```

Swagger UI:

```
http://127.0.0.1:8000/docs
```

---

<h2 id="api">🔗 API Overview</h2>

| Method | Endpoint | Description           |
| ------ | -------- | --------------------- |
| POST   | /upload  | Upload PDF document   |
| POST   | /query   | Semantic search query |
| GET    | /health  | Health check          |

---

<h2 id="frontend">🖥️ Frontend</h2>

The frontend is a simple static interface built with HTML, CSS, and JavaScript. It communicates with the FastAPI backend via REST APIs.

To run the frontend:

* Open `frontend/index.html` in a browser
* Ensure backend is running

---

<h2 id="docker">🐳 Docker Support</h2>

Build and run the backend using Docker:

```bash
docker build -t rag-backend .
docker run -p 8000:8000 rag-backend
```

---

<h2 id="future">🚀 Future Improvements</h2>

* 🔐 Authentication & role-based access
* 🧠 LLM-based answer generation
* ☁️ Cloud deployment (AWS / Azure)
* 📊 UI enhancements & analytics
* 📁 Multi-document management

---

<p align="center">
  <b>Developed for research and production-ready RAG applications</b>
</p>

