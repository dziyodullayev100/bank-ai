# Bank AI Onboarding Coach

A full-stack MVP that helps new bank employees and customers go through onboarding with the help of an AI assistant. The assistant answers questions based on the bank's internal documents using Retrieval-Augmented Generation (RAG) and the Claude API.

## Features

- **RAG-based AI assistant**: answers questions using documents from the `documents/` folder instead of guessing
- **Admin panel** (HEMIS-style): user management and onboarding control
- **Audit log**: all important user actions are tracked
- **Security hardening**: 7-module security audit completed, 74 deprecation and runtime warnings fixed
- **Uzbek UI** with dark/light mode (Obsidian Glass design)

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | FastAPI (Python 3.10+), SQLAlchemy, SQLite |
| AI service | Claude API, RAG |
| DevOps | Docker, Docker Compose |

## How the RAG assistant works

1. Documents in `documents/` are split into chunks: [TODO: chunk size, e.g. 500 tokens, overlap 50]
2. Chunks are indexed for search: [TODO: embeddings or keyword search? which library?]
3. For each question, the most relevant chunks are retrieved: [TODO: top-k]
4. The question and the retrieved chunks are sent to the Claude API with a prompt that tells the model to answer only from the given context.
5. The answer is returned to the user.

## Architecture

    frontend/     React + Vite UI
    backend/      FastAPI: auth, users, database, audit log
    ai_service/   RAG pipeline and Claude API calls
    documents/    Sample documents for the assistant

## Getting started

### Docker (recommended)

    cp .env.example .env      # add your ANTHROPIC_API_KEY
    docker-compose up --build

### Windows without Docker

Run `start.bat` (or `start.ps1`).

## Demo login

> Demo account for local testing only. Change the password on first login.

- User ID: `admin`
- Password: `ChangeMe123!`

## Screenshots

[TODO: add 2-3 screenshots: login, admin panel, AI chat]

## Author

Doston Ziyodullayev: [LinkedIn](https://linkedin.com/in/doston-ziyodullayev) | [GitHub](https://github.com/dziyodullayev100)
