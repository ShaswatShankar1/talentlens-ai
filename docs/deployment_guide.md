# TalentLens AI — Production Deployment Guide

This guide details the step-by-step process for deploying the TalentLens AI platform to a production cloud environment.

---

## 1. Database Setup: Supabase PostgreSQL (pgvector)

Supabase offers a managed PostgreSQL database with native `pgvector` support out-of-the-box.

1. **Create a Supabase Project**:
   - Sign in to [Supabase](https://supabase.com) and create a new project.
   - Note your database password and save the **Connection String** (URI format).

2. **Enable pgvector and Create Tables**:
   - Navigate to the **SQL Editor** inside your Supabase dashboard.
   - Execute the schema initialization commands located in `database/init.sql` (or allow the FastAPI backend to auto-create them on startup by providing the connection string).
   - Alternatively, enable the extension manually in the SQL editor:
     ```sql
     CREATE EXTENSION IF NOT EXISTS vector;
     ```

3. **Secure DB Access**:
   - Limit database connections to your backend server IP or use Supabase's built-in connection pooler (transaction mode) for serverless deployments.

---

## 2. File Storage: AWS S3

For production environments, candidate resumes should be stored in a secure object storage service like AWS S3 rather than the local filesystem.

1. **Create an S3 Bucket**:
   - Log in to your AWS Console and navigate to **S3**.
   - Create a private bucket (e.g., `talentlens-resumes-prod`).
   - Disable public access.

2. **Configure IAM Permissions**:
   - Create an IAM User for the FastAPI backend.
   - Assign a policy granting `s3:PutObject`, `s3:GetObject`, and `s3:DeleteObject` permissions:
     ```json
     {
       "Version": "2012-10-17",
       "Statement": [
         {
           "Effect": "Allow",
           "Action": [
             "s3:PutObject",
             "s3:GetObject",
             "s3:DeleteObject"
           ],
           "Resource": "arn:aws:s3:::talentlens-resumes-prod/*"
         }
       ]
     }
     ```
   - Save the **AWS Access Key ID** and **AWS Secret Access Key**.

---

## 3. Backend Deployment: Render or Railway

FastAPI and Celery workers are easily deployed using Docker containers on platforms like Render or Railway.

### Option A: Railway (Recommended for simple setups)
1. **Connect Repository**:
   - Log in to [Railway](https://railway.app) and link your GitHub repository.
2. **Add a Redis Service**:
   - Click "New Service" -> "Database" -> "Redis". Note the Redis Connection URL.
3. **Deploy Backend**:
   - Add a new service from your repository, directing it to the `backend/` folder.
   - Railway will automatically detect the `Dockerfile` inside `backend/` and build it.
   - Configure the **Environment Variables**:
     ```env
     DATABASE_URL=postgresql://postgres:[password]@db.supabase.co:5432/postgres
     REDIS_URL=redis://[redis-connection-url]
     SECRET_KEY=[generate-a-strong-random-key]
     PORT=8000
     ```
4. **Deploy Celery Worker**:
   - Add another service from the same repository.
   - Set the build start command to: `celery -A backend.app.core.celery worker --loglevel=info`
   - Bind the same environment variables.

---

## 4. Frontend Deployment: Vercel

Vercel is the native platform for Next.js, offering automatic deployments and fast global CDN delivery.

1. **Create Vercel Project**:
   - Sign in to [Vercel](https://vercel.com) and click "Add New" -> "Project".
   - Import your GitHub repository, selecting the `frontend/` directory as the root.
2. **Configure Build Settings**:
   - **Framework Preset**: Next.js
   - **Build Command**: `npm run build`
   - **Output Directory**: `.next`
3. **Configure Environment Variables**:
   - Add the following variable:
     - `NEXT_PUBLIC_API_URL`: Set this to the production domain of your FastAPI backend (e.g., `https://api.talentlens.com`).
4. **Deploy**:
   - Click "Deploy". Vercel will build and host your Next.js App Router on an SSL-secured domain.
