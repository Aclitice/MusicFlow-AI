# MusicFlow AI

An open-source AI music orchestration platform. Create songs from scratch or transform existing music with AI-powered tools.

## Features

- **Create from Scratch**: Generate lyrics, compose music segment by segment, iterate and stitch into a full song
- **Transform Existing Music**: Upload a song, separate stems, change vocals or restyle accompaniment
- **Local-First**: Ships with free local models (Ollama, MusicGen, RVC, Demucs) — works out of the box
- **BYOK Upgrade**: Optionally add your own API keys for cloud services (OpenAI, Claude, Suno, Udio)
- **Segmented Processing**: Songs are processed in segments (verse, chorus, bridge...) with per-segment version control
- **Smart Prompts**: Built-in prompt engineering with music theory RAG knowledge base

## Quick Start

```bash
# 1. Clone the repository
git clone <repo-url>
cd "MusicFlow AI"

# 2. Copy environment config
cp .env.example .env

# 3. Start the full stack (frontend + backend + worker + db + redis + ollama)
docker compose up -d

# Optional: preload Ollama model (first run, large download)
docker compose --profile models up ollama-init
```

The backend will be available at `http://localhost:8000` and the frontend at `http://localhost:3000`.

On first start, Ollama and MusicGen may download model weights. The app includes runtime fallbacks for missing heavy local AI runtimes, so core create/transform workflows still run end-to-end in development environments.

## First-Run Verification

```bash
# Backend health
curl http://localhost:8000/api/health

# Frontend
curl -I http://localhost:3000
```

## Local Frontend (optional)

If you prefer running frontend on host instead of Docker:

```bash
cd frontend
npm install
npm run dev
```

## Architecture

```
Frontend (Next.js)  →  Backend (FastAPI)  →  Celery Worker
                           ↓                      ↓
                    PostgreSQL / Redis     AI Models (local or cloud)
                           ↓
                    Ollama (Local LLM)
```

## AI Agent Core (Context + MCP + RAG)

MusicFlow now includes an agent-oriented AI core:

- **Context Protocol (`musicflow.context.v1`)**
  - Standardized context payload injected into prompt calls.
  - Includes objective, constraints, memory, RAG snippets, optional web grounding.
- **RAG Knowledge Engine**
  - ChromaDB-backed retrieval over built-in music knowledge JSON.
  - Used in lyrics generation, arrangement advising, music prompt construction, and restyle workflow.
- **MCP Bridge API**
  - Tool discovery: `GET /api/mcp/tools`
  - Tool invocation: `POST /api/mcp/invoke`
  - Exposes tools for RAG retrieval, prompt building, planning, tracing, and evaluation.

Key MCP tools:

- `agent.plan_song`
- `agent.eval_lyrics`
- `agent.trace_event`
- `rag.search_music_knowledge`
- `context.build`

Example:

```bash
curl http://localhost:8000/api/mcp/tools
curl -X POST http://localhost:8000/api/mcp/invoke \
  -H "Content-Type: application/json" \
  -d '{"tool":"rag.search_music_knowledge","arguments":{"query":"pop chorus chord progression","category":"chord_progressions"}}'
```

## Tech Stack

- **Backend**: Python, FastAPI, Celery, Redis, PostgreSQL
- **Frontend**: Next.js 14, React 18, TypeScript, Tailwind CSS
- **AI (Local defaults)**: Ollama (Qwen2.5), MusicGen, RVC v2, Demucs
- **AI (Cloud options)**: OpenAI, Claude, DeepSeek, Suno, Udio

## Project Structure

```
backend/         # FastAPI + Celery backend
  app/
    api/         # REST API routes
    models/      # SQLAlchemy ORM models
    providers/   # AI provider adapters (LLM, Music, Voice, Audio, Search)
    prompts/     # System prompt templates
    knowledge/   # RAG knowledge base (music theory)
    services/    # Business logic
    tasks/       # Celery async tasks
frontend/        # Next.js frontend
  src/
    app/         # Pages (create, transform, settings, projects)
    components/  # Reusable UI components
data/            # Runtime data (gitignored)
```

## License

MIT
