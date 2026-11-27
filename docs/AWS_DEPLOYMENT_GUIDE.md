# AxonAI - AWS Production Deployment Guide

This guide describes deploying the **AxonAI Adaptive Education Intelligence System** to AWS using **ECS (Elastic Container Service) with AWS Fargate** or **EC2 with Docker Compose**, paired with **AWS RDS PostgreSQL (or Neon DB Serverless)** and **Pinecone Serverless**.

---

## 1. Architectural Overview

```
                      +-----------------------------+
                      |   AWS Route 53 (DNS / SSL)   |
                      +--------------+--------------+
                                     |
                                     v
                      +--------------+--------------+
                      |  Application Load Balancer  |
                      |            (ALB)            |
                      +-------+--------------+------+
                              |              |
                Path: /api/*  |              |  Path: /*
                              v              v
        +-------------------------+     +-------------------------+
        |   FastAPI Backend (ECS) |     |  React Client (S3/Cloud)|
        |    Python 3.11/LangGraph|     |    Front or ECS Nginx   |
        +------------+------------+     +-------------------------+
                     |
         +-----------+-----------+
         |                       |
         v                       v
+------------------+    +------------------+
|  AWS RDS / Neon  |    |  Pinecone Index  |
|  PostgreSQL 15+  |    |  (1536-dim RAG)  |
+------------------+    +------------------+
```

---

## 2. Prerequisites
1. **AWS CLI v2** configured with IAM credentials.
2. **Docker** and Docker Compose installed.
3. Access to Pinecone and Google Gemini API keys.
4. An active PostgreSQL instance (Neon PostgreSQL Serverless or AWS RDS Postgres).

---

## 3. Option A: Deployment via AWS EC2 + Docker Compose (Recommended for Quick Production)

### Step 1: Provision EC2 Instance
- Launch an `t3.large` or `t3.xlarge` instance running **Ubuntu 22.04 LTS** or **Amazon Linux 2023**.
- Security Group Inbound Rules:
  - `HTTP (80)` and `HTTPS (443)` from `0.0.0.0/0`.
  - `SSH (22)` from your trusted IP.

### Step 2: Configure Environment
SSH into your instance and clone the project:
```bash
git clone <your-repo-url> /opt/axonai
cd /opt/axonai
cp .env.example .env
nano .env
```
Fill in production credentials:
```env
APP_NAME="AxonAI - Adaptive Education Intelligence System"
DATABASE_URL="postgresql+psycopg2://user:pass@your-db-host:5432/axonai_db?sslmode=require"
SECRET_KEY="<strong-random-64-char-secret>"
GEMINI_API_KEY="<your-gemini-key>"
PINECONE_API_KEY="<your-pinecone-key>"
PINECONE_INDEX_NAME="axonai-index"
```

### Step 3: Launch with Docker Compose
```bash
docker compose up -d --build
```
Verify container health:
```bash
docker compose ps
curl http://localhost:8000/health
```

---

## 4. Option B: Serverless Deployment via AWS ECS (Fargate) & S3/CloudFront

### Backend (FastAPI on ECS Fargate):
1. Build and push image to AWS ECR:
   ```bash
   aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account_id>.dkr.ecr.us-east-1.amazonaws.com
   docker build -t axonai-backend ./backend
   docker tag axonai-backend:latest <account_id>.dkr.ecr.us-east-1.amazonaws.com/axonai-backend:latest
   docker push <account_id>.dkr.ecr.us-east-1.amazonaws.com/axonai-backend:latest
   ```
2. Create an **ECS Task Definition** referencing AWS Secrets Manager for `GEMINI_API_KEY`, `PINECONE_API_KEY`, and `DATABASE_URL`.
3. Create an ECS Service attached to an **Application Load Balancer (ALB)** with health check endpoint `/health`.

### Frontend (Static React SPA on S3 + CloudFront):
1. Build frontend:
   ```bash
   cd frontend
   npm ci
   npm run build
   ```
2. Sync to S3:
   ```bash
   aws s3 sync dist/ s3://axonai-app-bucket/ --delete
   ```
3. Set up **AWS CloudFront** with SSL certificate from AWS Certificate Manager (ACM).
   Route `/api/*` to the Backend ALB and default `/*` to S3 bucket.

---

## 5. Health Checks & Telemetry Verification
Once deployed, verify endpoints:
- **API Health:** `GET https://your-domain.com/health` -> `{"status": "ok", "project": "AxonAI"}`
- **RAG Status:** `GET https://your-domain.com/api/v1/tutor/knowledge-base/stats`
- **Admin Ingestion:** `GET https://your-domain.com/api/v1/admin/ingestion-status`
