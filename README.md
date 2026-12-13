# Enterprise AI Operations Platform

An AI-powered enterprise operations platform built with **FastAPI, LangGraph, PostgreSQL, RAG, MCP and Docker**. The platform combines an intelligent AI agent with secure backend APIs to automate customer support and enterprise operations.

## Live Deployment

- **Production API:** https://agentic-enterprise-platform.onrender.com
- **Interactive API Documentation:** https://agentic-enterprise-platform.onrender.com/docs
- **Health Check:** https://agentic-enterprise-platform.onrender.com/health
- **Database Readiness:** https://agentic-enterprise-platform.onrender.com/ready

## Overview

The platform provides an AI assistant that understands customer queries, retrieves business information, searches company policies and supports enterprise operations through specialized tools.

It uses LangGraph to orchestrate agent workflows, Retrieval-Augmented Generation (RAG) for policy-based responses, and an MCP server to expose reusable business tools.

The backend also implements an explicit approval workflow for support-ticket creation. Ticket requests require authenticated user approval before a ticket can be created.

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

### Explicit Ticket Approval Workflow
- Authenticated users can submit support-ticket approval requests.
- Approval requests are stored in PostgreSQL.
- Tickets are created only after explicit approval.
- Users can reject pending approval requests.
- Already-processed approval requests cannot be processed again.
- Approval records are associated with authenticated users.
- AI tools cannot directly create support tickets.

### Deployment & Testing
- Docker containerization.
- Render production deployment.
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
             Authentication
                  (JWT)
                    |
          +---------+----------+
          |                    |
      Chat API             Approval API
          |                    |
    LangGraph Agent       Approval Workflow
          |                    |
    Agent / Tools          Pending Request
          |                    |
    +-----+------+          User Decision
    |     |      |          /          \
  Order Customer Policy  Approve      Reject
  Tools  Tools   RAG       |             |
    |     |      |     Create Ticket  Update Status
    +-----+------+          |             |
          |                 +------+------+
          |                        |
          +------------------------+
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
| Deployment | Docker, Render |
| UI | Streamlit |

## Project Structure

```text
enterprise-ai-operations-platform/
│
├── backend/
│   ├── routes/
│   │   ├── auth.py
│   │   ├── chat.py
│   │   └── approvals.py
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
cd agentic-enterprise-platform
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

Configure:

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

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application health check |
| GET | `/ready` | Database readiness check |
| POST | `/api/auth/register` | Register a user |
| POST | `/api/auth/login` | Authenticate and receive JWT |
| POST | `/api/chat` | Submit an authenticated AI chat request |
| POST | `/api/approvals` | Create a ticket approval request |
| POST | `/api/approvals/{approval_id}/approve` | Approve a request and create a ticket |
| POST | `/api/approvals/{approval_id}/reject` | Reject a pending approval request |

### Approval Workflow

1. An authenticated user submits a ticket approval request.
2. The system stores the request with `pending` status.
3. The user explicitly approves or rejects the request.
4. On approval, a support ticket is created and linked to the approval record.
5. On rejection, the request is marked as rejected without creating a ticket.
6. Already-processed requests return `409 Conflict`.

The approval endpoints require a valid Bearer JWT token.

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

The existing automated test suite covers:

- User registration.
- Successful and unsuccessful authentication.
- JWT-protected API access.
- Chat endpoint validation.
- Login rate limiting.
- Chat rate limiting.

**Latest reported automated test result: 8 passed.**

The approval workflow was also manually verified through the API:

- Approval request creation: 201.
- Successful approval and ticket creation: 200.
- Duplicate approval prevention: 409.
- Rejection: 200.
- Duplicate rejection prevention: 409.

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

## Security Considerations

- Passwords are hashed rather than stored as plaintext.
- JWT tokens protect authenticated endpoints.
- Login and chat requests have rate limits.
- Environment variables are used for sensitive configuration.
- Local secrets and database files are excluded from Git and Docker build contexts.
- Database operations use SQLAlchemy and managed migrations.
- Ticket creation requires explicit approval through authenticated API endpoints.

For production deployments, use HTTPS, secure secret management, database backups and trusted client-IP configuration behind any reverse proxy.

## Future Improvements

- Role-based access control.
- More comprehensive agent evaluation.
- Distributed rate limiting.
- Observability and performance monitoring.
- CI/CD automation.
- Expanded approval workflow test coverage.

## Author

**Tankala Samba Siva Mani**

Computer Science Student | AI Engineer | Backend Development

- GitHub: https://github.com/Samba2606
- Project Repository: https://github.com/Samba2606/agentic-enterprise-platform
