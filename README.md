# Enterprise AI Operations Platform

An AI-powered enterprise operations platform built with **FastAPI, LangGraph, PostgreSQL, RAG, MCP and Docker**. The platform combines an intelligent AI agent with secure backend APIs to automate customer support and enterprise operations.

## Overview

The platform provides an AI assistant that can understand customer queries, retrieve business information, search company policies and perform support operations through specialized tools.

It uses LangGraph to orchestrate agent workflows, Retrieval-Augmented Generation (RAG) for policy-based responses, and an MCP server to expose reusable business tools.

## Key Features

### AI Agent & RAG
- LangGraph-based agent orchestration.
- Tool calling for enterprise operations.
- Hybrid document retrieval for company policies.
- Cross-encoder reranking for improved retrieval relevance.
- Context-aware responses grounded in available business data.
- MCP server for reusable business tools.

### Backend Engineering
- REST APIs built with FastAPI.
- PostgreSQL database integration.
- SQLAlchemy ORM for database operations.
- Alembic database migrations.
- JWT-based authentication.
- Password hashing with bcrypt.
- Request validation using Pydantic.
- Rate limiting for authentication and chat endpoints.
- Centralized application logging.
- Health and database readiness endpoints.

### Deployment & Testing
- Docker containerization.
- Environment-based configuration.
- Automated API tests using pytest.
- Dependency version pinning.

## Architecture

```text
                 Client
                   |
          Streamlit / API Client
                   |
                FastAPI
                   |
          Authentication (JWT)
                   |
             Chat Endpoint
                   |
             LangGraph Agent
                   |
          Agent / Tool Execution
                   |
       +-----------+-----------+
       |           |           |
   Order Tools  Customer    Policy RAG
                Tools
       |           |           |
       +-----------+-----------+
                   |
               PostgreSQL
            MCP Server
       Reusable Business Tools
```

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python |
| Backend | FastAPI, Uvicorn |
| AI Orchestration | LangGraph, LangChain |
| LLM | GPT-OSS through Groq API |
| Retrieval | Hybrid RAG, BM25, Scikit-learn |
| Reranking | Sentence Transformers |
| Tool Integration | MCP |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Authentication | JWT, Passlib, bcrypt |
| Validation | Pydantic |
| Rate Limiting | SlowAPI |
| Testing | Pytest |
| Deployment | Docker |
| UI | Streamlit |

## Project Structure

```text
enterprise-ai-operations-platform/
│
├── backend/
│   ├── routes/
│   │   ├── auth.py
│   │   └── chat.py
│   ├── auth.py
│   ├── database.py
│   ├── dependencies.py
│   ├── logging_config.py
│   ├── main.py
│   ├── models.py
│   ├── rate_limiter.py
│   └── schemas.py
│
├── src/
│   ├── config.py
│   ├── graph.py
│   ├── retriever.py
│   ├── services.py
│   └── tools.py
│
├── tests/
│   ├── test_auth.py
│   └── test_chat.py
│
├── alembic/
│   └── versions/
│
├── data/
├── assets/
├── evals/
├── scripts/
│
├── app.py
├── mcp_server.py
├── alembic.ini
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Samba2606/agentic-enterprise-platform.git
cd enterprise-ai-operations-platform
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Create your local `.env` file using `.env.example` as a template.

Configure the following variables:

```env
GROQ_API_KEY=your_groq_api_key
MODEL_NAME=your_model_name
DATABASE_URL=your_postgresql_connection_url
JWT_SECRET_KEY=your_secure_secret
```

Use your own credentials locally. Never commit `.env` or `.env.docker` to GitHub.

### 5. Configure PostgreSQL

Create a PostgreSQL database and configure `DATABASE_URL` in `.env`.

Run database migrations:

```powershell
alembic upgrade head
```

### 6. Start the FastAPI server

```powershell
uvicorn backend.main:app --reload
```

Open the interactive API documentation:

http://localhost:8000/docs

## Docker Deployment

Build the Docker image:

```powershell
docker build -t enterprise-ai-operations-platform .
```

Run the container:

```powershell
docker run -d `
  --name enterprise-ai-ops `
  --env-file .env.docker `
  -p 8000:8000 `
  --restart unless-stopped `
  enterprise-ai-operations-platform
```

The PostgreSQL database must be reachable from the container. For a PostgreSQL instance running on the Windows host, configure the Docker database connection using `host.docker.internal` where appropriate.

Check application health:

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Check database readiness:

```powershell
Invoke-RestMethod http://localhost:8000/ready
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application health check |
| GET | `/ready` | Database readiness check |
| POST | `/api/auth/register` | Register a user |
| POST | `/api/auth/login` | Authenticate and receive JWT |
| POST | `/api/chat` | Submit an authenticated AI chat request |

The chat endpoint requires a valid Bearer token.

## Database Migrations

Alembic manages database schema changes.

View migration history:

```powershell
alembic history
```

Check the current migration:

```powershell
alembic current
```

Apply migrations:

```powershell
alembic upgrade head
```

## Running Tests

Run the automated test suite:

```powershell
python -m pytest -v
```

The current test suite covers:

- User registration.
- Successful and unsuccessful authentication.
- JWT-protected API access.
- Chat endpoint validation.
- Login rate limiting.
- Chat rate limiting.

**Current test result: 8 passed.**

## Security Considerations

- Passwords are hashed rather than stored as plaintext.
- JWT tokens protect authenticated endpoints.
- Login and chat requests have rate limits.
- Environment variables are used for sensitive configuration.
- Local secrets and database files are excluded from Git and Docker build contexts.
- Database operations use SQLAlchemy and managed migrations.

For a public production deployment, add HTTPS, secure secret management, database backups and trusted client-IP configuration behind any reverse proxy.

## Future Improvements

- Role-based access control.
- More comprehensive agent evaluation.
- Distributed rate limiting.
- Observability and performance monitoring.
- CI/CD automation.
- Production cloud deployment.

## Author

**Tankala Samba Siva Mani**

Computer Science Student | AI Engineer | Backend Development

- GitHub: https://github.com/Samba2606
