# AI Architecture Wiki

> A self-maintaining architecture wiki that reads any public GitHub repository, generates documentation automatically, and keeps it synchronized as new commits land.

---

## Overview

Traditional software documentation becomes outdated almost immediately after it is written.

This project solves that problem by continuously generating and maintaining an architecture wiki directly from a repository's source code.

Given any public GitHub repository, the system:

- clones the repository
- builds its dependency graph through static analysis
- generates plain-language documentation using an LLM
- creates an interactive architecture wiki
- continuously monitors the repository for new commits
- updates only the affected documentation instead of regenerating everything

The entire system is designed to run using free-tier infrastructure.

---

## Goals

The project explores the intersection of:

- Software Architecture
- Static Program Analysis
- Agentic AI Workflows
- Incremental Documentation Generation
- Full-stack System Design

It is intentionally built as a production-style system rather than a proof-of-concept script.

---

# Key Features

## Repository Onboarding

- Accept any public GitHub repository
- No GitHub webhook configuration
- No admin permissions required

---

## Static Dependency Analysis

The repository is parsed using language-specific AST parsers.

This phase extracts:

- imports
- dependency edges
- module relationships

No LLM is used during this stage.

---

## AI Documentation

Once the dependency graph exists, an LLM generates:

- module summaries
- architecture overview
- documentation pages
- change summaries

The graph is used as additional context so summaries understand how modules relate to each other.

---

## Incremental Updates

Instead of rebuilding documentation after every commit:

1. Compare latest Git SHA
2. Detect changed files
3. Traverse dependency graph
4. Find affected modules
5. Regenerate only impacted documentation

This keeps indexing inexpensive and scalable.

---

## Interactive Wiki

The frontend provides:

- Architecture Overview
- Module Pages
- Folder Navigation
- Dependency Graph
- Blast Radius Visualization
- Change History

---

# System Architecture

```
                GitHub Repository
                        │
                        ▼
               Static AST Parser
                        │
              Dependency Graph
                        │
          ┌─────────────┴─────────────┐
          ▼                           ▼
   Module Summaries          Architecture Summary
          │                           │
          └─────────────┬─────────────┘
                        ▼
                  PostgreSQL
                        │
                  FastAPI API
                        │
                    React UI
```

---

# Technology Stack

## Backend

- FastAPI
- SQLAlchemy
- PostgreSQL
- Redis
- ARQ
- Pydantic

---

## Frontend

- React
- TypeScript
- TailwindCSS
- React Query
- React Flow
- Dagre

---

## AI

- Free-tier LLM provider
- Agentic summarization pipeline

---

## Infrastructure

- Docker
- Docker Compose
- GitHub REST API

---

# Repository Structure

```
.
├── backend/
│   ├── routers/
│   ├── services/
│   ├── repositories/
│   ├── jobs/
│   ├── models/
│   ├── schemas/
│   └── ...
│
├── frontend/
│   ├── features/
│   ├── components/
│   ├── hooks/
│   └── ...
│
├── docs/
│
├── AGENTS.md
├── README.md
└── docker-compose.yml
```

---

# Development Philosophy

The project follows:

- SOLID
- Clean Architecture
- Dependency Injection
- Repository Pattern
- Test Driven Development
- Production-quality engineering practices

Repository-wide AI coding instructions are defined in:

- `/AGENTS.md`
- `/frontend/AGENTS.md`
- `/backend/AGENTS.md`

These files are treated as part of the project specification.

---

# Development Roadmap

Phase 1

- Static parser
- Dependency graph
- Module summaries

Phase 2

- FastAPI backend
- PostgreSQL storage
- Background workers

Phase 3

- React frontend
- Interactive graph
- Wiki browsing

Phase 4

- Incremental updates
- Polling
- Change log
- Blast radius visualization

Phase 5

- Deployment
- Docker
- Performance improvements

---

# Running the Project

## Docker (backend services)

Copy `.env.example` to `.env` at the repo root (optional for milestone 0 — defaults work for local Docker):

```
cp .env.example .env
```

Start backend services (postgres, redis, backend, worker):

```
docker compose up --build
```

| Service   | URL |
|-----------|-----|
| Backend   | http://localhost:8000 |
| Health    | http://localhost:8000/health → `{"status":"ok"}` |
| Healthcheck | http://localhost:8000/healthcheck → `{"status":"ok"}` (Docker probe) |
| Postgres  | localhost:5432 (user/pass/db: `wiki`) |
| Redis     | localhost:6379 |

Run the frontend on the host (see **Local development** below) — it is not containerized for dev.

Run backend unit tests inside Docker:

```
docker compose --profile test run --rm backend-test
```

Stop and remove containers:

```
docker compose down
```

## Local development (without Docker)

**Backend** (from `backend/`):

```
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Health check: `GET http://localhost:8000/health` → `{"status":"ok"}`

Tests: `pytest -v`

**Frontend** (from `frontend/`):

```
npm install
npm run dev
```

Open `http://localhost:5173` for the placeholder wiki UI. API requests to `/api/*` are proxied to `http://localhost:8000`.

Copy `.env.example` to `.env` at the repo root when you add Postgres/Redis-backed features later.

---

# Documentation

Additional documentation lives in:

```
docs/
```

Examples include:

- architecture.md
- api.md
- roadmap.md
- database.md

---

# Contributing

Before making changes:

1. Read `README.md`
2. Read the relevant `AGENTS.md`
3. Understand the architecture
4. Discuss major architectural changes before implementation

Production-quality code, tests, and documentation are expected for every contribution.

---

