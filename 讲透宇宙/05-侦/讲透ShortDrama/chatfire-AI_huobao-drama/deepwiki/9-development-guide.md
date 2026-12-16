<!-- source: DeepWiki mcp.deepwiki.com · repo chatfire-AI/huobao-drama · page 9 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/src/agents/tools/voice-tools.ts
- backend/src/db/schema.ts
- backend/src/index.ts
- backend/src/routes/compose.ts
- backend/src/routes/merge.ts
- backend/src/services/ai.ts
- backend/src/services/ffmpeg-compose.ts
- backend/src/services/ffmpeg-merge.ts

</details>



This guide provides an overview of the development environment, workflow, and best practices for contributing to or extending the Huobao Drama system. It covers environment setup, project structure, development tools, and common development tasks.

For specific topics, see:
- **[Frontend Development](#9.1)** — Setup and development workflow for both the Vue3 web app and Nuxt3 frontend, including dependencies, build scripts, and hot reload.
- **[Backend Development](#9.2)** — TypeScript/Hono backend development setup, routing patterns, database schema evolution, and service implementation guidelines.
- **[Adding New AI Providers](#9.3)** — Guide for integrating new AI providers into the system, including adapter implementation, registry registration, and configuration.

---

## Development Environment Overview

The Huobao Drama system uses a **dual-server development mode** with separate frontend and backend processes, enabling hot reload for both layers. The frontend (Nuxt3/Vite) dev server proxies API requests to the backend (Hono/Node) server.

### Development Architecture

```mermaid
graph LR
    Dev["Developer<br/>Workstation"]
    
    subgraph "Frontend Process"
        ViteDev["Vite Dev Server<br/>:3013<br/>npm run dev"]
        HMR["Hot Module<br/>Replacement"]
    end
    
    subgraph "Backend Process"
        HonoServer["Hono Server<br/>:5679<br/>npm run dev"]
        TSNode["tsx / watch mode"]
    end
    
    subgraph "Data Layer"
        SQLite["huobao_drama.db"]
        LocalFiles["./data/storage"]
    end
    
    Dev -->|Edit .vue files| ViteDev
    Dev -->|Edit .ts files| HonoServer
    
    ViteDev -->|Proxy /api/*| HonoServer
    ViteDev -->|Live reload| HMR
    HonoServer -->|Auto-reload| TSNode
    
    HonoServer --> SQLite
    HonoServer --> LocalFiles
```

**Development Ports:**
- Frontend: `http://localhost:3013` (Nuxt3 dev server) [backend/src/index.ts:34]()
- Backend: `http://localhost:5679` (Hono Node server) [backend/src/index.ts:76-78]()
- API Base: `/api/v1/*` [backend/src/index.ts:63]()

**Sources:** [README.md:205-217](), [backend/src/index.ts:30-78]()

---

## Prerequisites

### Required Software

| Software | Version | Purpose |
|----------|---------|---------|
| **Node.js** | 20+ | Full-stack runtime [README.md:119]() |
| **npm** | 9+ | Package management [README.md:120]() |
| **FFmpeg** | 4.0+ | Video/Audio processing (**Required**) [README.md:121]() |
| **SQLite** | 3.x | Database (via `better-sqlite3`) [README.md:367]() |

**Sources:** [README.md:115-123]()

---

## Project Structure

### Repository Layout

```mermaid
graph TB
    Root["huobao-drama/"]
    
    subgraph "Backend - TypeScript"
        B_Src["backend/src/"]
        B_Routes["routes/<br/>Hono Controllers"]
        B_Services["services/<br/>Business Logic"]
        B_Agents["agents/<br/>Mastra AI Agents"]
        B_DB["db/<br/>Drizzle Schema"]
    end
    
    subgraph "Frontend - Nuxt3"
        F_Dir["frontend/"]
        F_Pages["pages/<br/>Views"]
        F_Comp["components/"]
        F_Assets["assets/"]
    end
    
    subgraph "Data & Config"
        Config["configs/config.yaml"]
        Skills["skills/*.md"]
        Data["data/huobao_drama.db"]
        Storage["data/static/"]
    end
    
    Root --> B_Src
    Root --> F_Dir
    Root --> Config
    Root --> Skills
    Root --> Data
    
    B_Src --> B_Routes
    B_Src --> B_Services
    B_Src --> B_Agents
    B_Src --> B_DB
    
    F_Dir --> F_Pages
    F_Dir --> F_Comp
```

**Key Directories:**

| Path | Purpose |
|------|---------|
| `backend/src/routes/` | API endpoint definitions [backend/src/index.ts:8-24]() |
| `backend/src/services/` | Core logic (FFmpeg, AI, Tasks) [backend/src/services/ffmpeg-compose.ts:1]() |
| `backend/src/db/schema.ts` | Drizzle ORM table definitions [backend/src/db/schema.ts:7]() |
| `skills/` | Markdown-based Agent skill definitions [README.md:38]() |
| `frontend/pages/` | Nuxt3 application routes |

**Sources:** [README.md:31-39](), [backend/src/index.ts:8-25]()

---

## Initial Setup

### 1. Install Dependencies

```bash
# Backend
cd backend && npm install

# Frontend
cd ../frontend && npm install
```

### 2. Configuration

```bash
cp configs/config.example.yaml configs/config.yaml
```

**Development Configuration:**
Ensure `server.cors_origins` includes the frontend dev port (`3013`) and `database.path` points to your local SQLite file. [README.md:162-171]()

### 3. Database Initialization
The system uses **Drizzle ORM**. Tables are automatically created or migrated upon backend startup. [README.md:233-239]()

**Sources:** [README.md:185-198](), [backend/src/db/schema.ts:1-5]()

---

## Development Workflow

### Starting Development Servers

#### Backend
```bash
cd backend
npm run dev
```
Runs the Hono server with `tsx` watch mode on port `5679`. [backend/src/index.ts:76-78]()

#### Frontend
```bash
cd frontend
npm run dev
```
Runs the Nuxt3/Vite server on port `3013`. [README.md:215]()

---

## Code Organization Principles

### Backend: Service-Oriented Architecture

The backend utilizes Hono for routing and specialized services for heavy lifting (AI, FFmpeg).

```mermaid
graph TD
    subgraph "API Layer (Hono)"
        R_Drama["routes/dramas.ts"]
        R_Compose["routes/compose.ts"]
        R_Agent["routes/agent.ts"]
    end
    
    subgraph "Service Layer"
        S_AI["services/ai.ts"]
        S_FF_C["services/ffmpeg-compose.ts"]
        S_FF_M["services/ffmpeg-merge.ts"]
    end
    
    subgraph "Data Layer (Drizzle)"
        DB_S["db/schema.ts"]
        DB_I["db/index.ts"]
    end
    
    R_Compose --> S_FF_C
    R_Agent --> S_AI
    S_FF_C --> DB_S
    S_FF_M --> DB_S
```

**Key Services:**
- `AIService`: Manages provider selection and API keys from `ai_service_configs`. [backend/src/services/ai.ts:36-63]()
- `FFmpegCompose`: Handles single-shot synthesis (Video + TTS + Subtitles). [backend/src/services/ffmpeg-compose.ts:53]()
- `FFmpegMerge`: Concatenates individual shots into a full episode. [backend/src/services/ffmpeg-merge.ts:27]()

**Sources:** [backend/src/index.ts:8-25](), [backend/src/services/ai.ts:1-9](), [backend/src/services/ffmpeg-compose.ts:1-4]()

---

## Common Development Tasks

### Adding a New API Endpoint
1. Define the route in `backend/src/routes/`.
2. Register the route in `backend/src/index.ts` using `api.route()`. [backend/src/index.ts:44-61]()
3. Implement business logic in `backend/src/services/`.

### Extending Agent Capabilities
The system uses a filesystem-based **Skills** system.
1. Add a new `.md` file to the `skills/` directory. [README.md:38]()
2. Use the `skills` route to manage or reload definitions. [backend/src/index.ts:60]()
3. Reference the skill in the relevant Mastra Agent. [README.md:93-101]()

### Modifying the Database Schema
1. Update `backend/src/db/schema.ts`. [backend/src/db/schema.ts:7-190]()
2. The backend will attempt to sync changes on next startup.

---

## Code Style and Conventions

### Backend (TypeScript)
- Use **Drizzle ORM** for all database interactions. [backend/src/db/schema.ts:5]()
- Follow the `success`/`badRequest` utility pattern for API responses. [backend/src/routes/compose.ts:4]()
- Log task progress using `logTaskStart`, `logTaskProgress`, and `logTaskSuccess`. [backend/src/services/ffmpeg-compose.ts:14]()

### AI Provider Integration
- All AI calls must go through the `ai.ts` abstraction layer to support dynamic provider switching. [backend/src/services/ai.ts:36]()
- Configs are fetched by `serviceType` ('text', 'image', 'video', 'audio'). [backend/src/services/ai.ts:9]()

**Sources:** [backend/src/services/ai.ts:9-16](), [backend/src/utils/task-logger.js]() (referenced in compose.ts)

---

## Next Steps

- **[Frontend Development](#9.1)** — Detailed Nuxt3 workflow and component structure.
- **[Backend Development](#9.2)** — Deep dive into Hono, Drizzle, and FFmpeg services.
- **[Adding New AI Providers](#9.3)** — How to implement new adapters for LLMs or Video models.

---

