# TalentLens AI — Architectural Design & Scalability Roadmap

This document outlines the system architecture, NLP resume processing pipeline, database designs, vector search integration, and a future scalability roadmap for the TalentLens AI platform.

---

## 1. System Architecture

TalentLens AI is structured as a decoupled, multi-tier microservices application designed to handle high-throughput document screening, heavy vector embedding calculations, and high-performance semantic retrieval:

```mermaid
graph TD
    Client[Next.js 15 App Router Frontend] <-->|HTTP / REST APIs / JSON| API[FastAPI Web Server]
    API <-->|SQL / Vector Queries| DB[(PostgreSQL + pgvector)]
    API -->|Enqueue Heavy Screening Tasks| Broker[Redis Task Broker]
    Broker --> Worker[Celery Background Workers]
    Worker -->|Execute NLP & Embeddings| AI[Sentence Transformers Model]
    Worker -->|Write Evaluation Payload| DB
    Client -.->|Fetch Real-time Evaluation| API
```

### Components

1. **Frontend (Next.js 15 App Router)**:
   - Built on a glassmorphic design system using Tailwind CSS.
   - Leverages `Zustand` for state tracking and the **Blind Recruitment compliance mask**.
   - Communicates asynchronously with the backend, displaying live skeleton states while screening occurs in the background.

2. **Backend (FastAPI)**:
   - A high-performance ASGI Python framework using asynchronous database engines via SQLAlchemy.
   - Enforces **Role-Based Access Control (RBAC)** via JWT verification middleware.
   - Handles fast, non-blocking requests (e.g., job postings, leaderboard queries) and offloads intensive processing to the background worker.

3. **AI Engine Pipeline**:
   - Written in pure, modular Python to ensure easy deployment.
   - Integrates `sentence-transformers/all-MiniLM-L6-v2` to generate 384-dimensional dense vectors.
   - Implements custom heuristics for career timeline overlap verification (timeline integrity) and STAR rewrite suggest synthesis.

4. **Background Broker (Redis & Celery)**:
   - Manages asynchronous queues. When a resume is uploaded, it is saved in a secure storage layer (e.g., S3/Local), and an evaluation task is pushed to Redis.
   - Celery workers consume the task, run the full AI pipeline, and save the final structured scorecard back to PostgreSQL.

5. **Database (PostgreSQL + pgvector)**:
   - Acts as the relational store and vector index.
   - Enables fast, semantic search queries using native cosine similarity indexes on vector columns.

---

## 2. NLP Resume Processing Pipeline

Our resume intelligence pipeline transforms raw, unstructured document uploads into structured JSON profiles and dense match vectors:

```
Resume Upload (PDF/DOCX/TXT)
      |
      ↓
PDF/DOCX Parser (pdfplumber / python-docx)
      |
      ↓
Text Extraction & Normalization (strip control chars, uniform spaces)
      |
      ↓
Named Entity Recognition (regex-based heuristics & phrase mapping)
      |
      ↓
Embedding Generation (Sentence Transformers all-MiniLM-L6-v2)
      |
      ↓
pgvector Storage (candidate profiles and job requirements)
      |
      ↓
Semantic Match Engine (skills overlap, experience decay curves)
      |
      ↓
Diagnostic Auditing (fraud detection, gaps analysis, stability score)
      |
      ↓
Leaderboard Ranking & Explanations (selection reasons & STAR rewrites)
```

---

## 3. Vector Search & pgvector Integration

We utilize **PostgreSQL pgvector** to execute semantic search and ranking. 

### Why all-MiniLM-L6-v2?
- **Speed & Footprint**: The model is extremely fast, producing embeddings in milliseconds on standard CPUs.
- **Dimensionality**: Produces 384-dimensional vectors. This balances high retrieval precision with lower memory and storage footprints.
- **Cosine Distance Performance**: Because vectors are pre-normalized to unit length (L2 norm = 1) upon generation in `embedder.py`, calculating cosine similarity is simplified to a highly optimized dot-product operation in PostgreSQL:
  ```sql
  -- Dot product distance on normalized vectors
  SELECT id, title, (embedding <#> :query_embedding) * -1 AS similarity 
  FROM jobs 
  ORDER BY embedding <#> :query_embedding LIMIT 5;
  ```

---

## 4. Future Scalability Roadmap

To scale the platform from a local system to a global enterprise SaaS serving thousands of recruiters, we propose the following expansion roadmap:

### Phase 1: Distributed Vector Storage (Months 1-3)
- **Dedicated Vector DB**: Transition from pgvector to a distributed vector database like **Pinecone**, **Milvus**, or **Qdrant** if resume archives exceed 5 million candidates.
- **Hierarchical Navigable Small World (HNSW) Indexes**: Implement HNSW indexing on the vector columns in PostgreSQL to guarantee sub-10ms query times at scale.
  ```sql
  CREATE INDEX ON jobs USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64);
  ```

### Phase 2: Horizontal Scaling & Serverless AI (Months 4-6)
- **Model Server Separation**: Deploy the Sentence Transformer models on a dedicated serverless model hosting platform like **Hugging Face Inference Endpoints**, **Replicate**, or **Triton Inference Server**. This decouples CPU/GPU-heavy embedding generation from the Celery workers.
- **Kubernetes Pod Auto-scaling**: Deploy the FastAPI and Celery workers on Amazon EKS, setting up Horizontal Pod Autoscalers (HPA) that spin up new workers based on CPU load or queue lengths in Redis.

### Phase 3: Advanced Pipeline & Security (Months 6-12)
- **OCR Integration**: Integrate **Tesseract OCR** or **AWS Textract** into the parser to extract text from scanned PDF resumes or image uploads.
- **Soc2 & GDPR Compliance**: Implement automated data retention policies, absolute PII redaction for candidate privacy, and comprehensive encryption-at-rest across S3 buckets.
