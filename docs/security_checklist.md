# TalentLens AI — Enterprise Security Checklist

This document details the security controls, authentication standards, and file-handling safety mechanisms implemented across the TalentLens AI platform to guarantee enterprise-grade data protection.

---

## 1. Authentication & Session Security

- [x] **Secure Cryptographic Hashing**:
  - Passwords are never stored in plaintext. We use **bcrypt** (via `passlib`) to generate salted, cryptographic hashes. Bcrypt is resistant to brute-force and hardware-accelerated cracking attacks due to its adaptive work factor.
- [x] **Robust JWT Signature Verification**:
  - We issue JSON Web Tokens (JWT) signed using the **HS256 (HMAC with SHA-256)** algorithm.
  - Access tokens contain the user's unique UUID (`sub`), their session expiration date (`exp`), and their authorized workspace role (`role`).
- [x] **Short-Lived Expirations**:
  - Access tokens are configured to expire automatically after a set period, forcing re-authentication and protecting against session hijack attacks.
- [x] **Secure Secrets Management**:
  - The JWT signature key is read from an environment variable (`SECRET_KEY`). If none is specified, it defaults to a secure fallback in local environments, but enforces a strict manual set requirement in production.

---

## 2. Role-Based Access Control (RBAC)

We implement strict role-based route protection at the API layer. Restricting actions at the backend guarantees that even if a client-side layout is bypassed, data remains secure.

- [x] **Admin Role**:
  - Full system override permissions. Can view all audit trails, manage recruiters, and inspect platform analytics.
- [x] **Recruiter Role**:
  - Authorized to create job postings, fetch applicant lists, trigger semantic matching pipelines, and view full **Resume Intelligence Reports** (including fraud audits and custom interview questions).
- [x] **Candidate Role**:
  - Restrained to uploading their personal resume, viewing their personal matching scores, checking their ATS optimization health report, and reading rewrite suggestions.
- [x] **API Route Guarding**:
  - We implement the `require_role(["recruiter", "admin"])` FastAPI dependency on all job creation and candidate leaderboard endpoints, returning `403 Forbidden` if an unauthorized candidate tries to call them.

---

## 3. Secure File Upload Pipeline

Allowing users to upload files is a major security risk (e.g., remote code execution, denial of service). We mitigate these risks using a multi-phase validation pipeline:

- [x] **Strict File Extension Validation**:
  - The server explicitly checks the file extension during upload. Only `.pdf`, `.docx`, `.doc`, and `.txt` files are allowed. Any executable files, scripts, or binary payloads are immediately rejected.
- [x] **Secure Filename Generation**:
  - To prevent Directory Traversal attacks (e.g. uploading to `../../etc/cron`), we discard the original filename completely. We generate a randomized **UUID** (e.g. `d3b07384d113.pdf`) and rename the file on disk.
- [x] **File Size Capping**:
  - Restrict the upload payload sizes (typically capped at 10MB) at both the reverse proxy layer (Nginx `client_max_body_size`) and the FastAPI gateway to prevent Denial of Service (DoS) disk exhaustion attacks.
- [x] **Storage Isolation**:
  - Uploaded files are saved in an isolated `/uploads` volume or secure Amazon S3 bucket. They are never placed in a directory where the web server can execute them as scripts.
- [x] **Virus Scanning Integration (Production)**:
  - In production Docker networks, configure a sidecar container running **ClamAV**. Before the Celery worker parses the file, it passes it to ClamAV via a stream to check for signatures, deleting any infected files immediately.

---

## 4. Input Validation & API Protection

- [x] **Pydantic Contract Enforcement**:
  - All incoming request bodies are automatically validated against Pydantic models. This filters out malformed payloads, SQL injection parameters, and unexpected schema types before they reach the controller layer.
- [x] **CORS Constraints**:
  - Cross-Origin Resource Sharing (CORS) is explicitly configured to prevent malicious third-party websites from making cross-site requests on behalf of authenticated users.
- [x] **Rate Limiting (Production)**:
  - Use Redis to rate-limit auth and upload endpoints (e.g. limiting registration calls to 5 per minute per IP, and uploads to 20 per hour) to prevent dictionary attacks and service exhaustion.
