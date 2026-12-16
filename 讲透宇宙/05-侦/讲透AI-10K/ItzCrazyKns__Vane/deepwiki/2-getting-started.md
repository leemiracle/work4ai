<!-- source: DeepWiki mcp.deepwiki.com · repo ItzCrazyKns/Vane · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.assets/sponsers/exa.png](.assets/sponsers/exa.png)
- [README.md](README.md)
- [docker-compose.yaml](docker-compose.yaml)
- [docs/installation/UPDATING.md](docs/installation/UPDATING.md)

</details>



This page provides an introduction to Vane and guides you through initial setup and first-time usage. It covers what Vane is, how to get it running quickly, and how to perform your first search query. For detailed installation options, configuration settings, and deployment strategies, see the linked child pages.

**Related pages:**
- For detailed installation instructions (Docker, source builds, platform-specific notes), see [Installation](#2.1)
- For comprehensive configuration options (model providers, search sources, preferences), see [Configuration](#2.2)
- For production deployment guidance (full vs slim images, networking, volumes), see [Docker Deployment](#2.3)
- For understanding Vane's internal architecture, see [Architecture](#3)

---

## What is Vane?

Vane is a privacy-focused AI answering engine that combines web search with large language models to provide accurate, cited answers. It runs entirely on your own infrastructure, supports both local LLMs (via Ollama) and cloud providers (OpenAI, Anthropic, Google Gemini, Groq), and uses SearXNG for private web searches.

**Key components:**

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Frontend** | React-based chat interface | Next.js app with `useChat` hook |
| **API Layer** | REST endpoints for chat, search, config | Next.js route handlers in `/api/*` |
| **Search Agent** | Orchestrates research pipeline | `SearchAgent` class in `src/lib/agents/` |
| **Model Registry** | Abstracts LLM provider access | `ModelRegistry` in `src/lib/providers/` |
| **Data Store** | Persists chats and settings | SQLite (`db.sqlite`) + JSON config |
| **Search Engine** | Private web search | SearXNG (bundled or external) |

Sources: [README.md:11-11](), [README.md:17-41]()

---

## Prerequisites

Before installing Vane, ensure you have:

- **Docker** (recommended) or **Node.js 24.5.0+** (as specified in Dockerfile) for non-Docker installation.
- **8GB RAM minimum** (16GB recommended for local LLMs).
- **API keys** for at least one LLM provider (OpenAI, Anthropic, etc.) OR a local Ollama instance.
- **Port 3000** available for the web UI and **Port 8080** if using the bundled SearXNG instance.

Sources: [README.md:78-163](), [Dockerfile:1-18](), [Dockerfile:73-73]()

---

## Quick Start (5 Minutes)

### Option 1: Docker with Bundled SearXNG (Recommended)

```bash
# Pull and run Vane with bundled SearxNG
docker run -d -p 3000:3000 -v vane-data:/home/vane/data --name vane itzcrazykns1337/vane:latest
```

The `vane-data` volume persists your configuration and chat history across container restarts. The container entrypoint handles starting both SearXNG and the Vane Node.js server.

### Option 2: Docker with External SearXNG

```bash
# Run slim version (requires your own SearxNG)
docker run -d -p 3000:3000 \
  -e SEARXNG_API_URL=http://your-searxng-url:8080 \
  -v vane-data:/home/vane/data \
  --name vane itzcrazykns1337/vane:slim-latest
```

### Option 3: Build from Source

```bash
# Clone and build
git clone https://github.com/ItzCrazyKns/Vane.git
cd Vane
npm i
npm run build
npm run start
```

For complete installation instructions including troubleshooting, see [Installation](#2.1).

Sources: [README.md:84-91](), [README.md:96-106](), [README.md:132-163](), [entrypoint.sh:1-32]()

---

## First-Time Setup Flow

After starting Vane, you must configure at least one model provider before making queries. The setup flow follows this sequence:

```mermaid
flowchart TD
    Start["User navigates to<br/>http://localhost:3000"]
    CheckConfig{"config.json<br/>exists?"}
    SetupScreen["Setup Screen<br/>Configure providers"]
    AddProvider["User adds provider<br/>(OpenAI, Ollama, etc.)"]
    SaveConfig["ConfigManager writes<br/>to config.json"]
    LoadRegistry["ModelRegistry loads<br/>provider instances"]
    ChatReady["Chat interface ready<br/>User can query"]
    
    Start --> CheckConfig
    CheckConfig -->|No| SetupScreen
    CheckConfig -->|Yes| LoadRegistry
    SetupScreen --> AddProvider
    AddProvider --> SaveConfig
    SaveConfig --> LoadRegistry
    LoadRegistry --> ChatReady
```

**Setup Screen (First Launch):**

1. Navigate to `http://localhost:3000`.
2. If `config.json` does not exist in the data directory, you see the setup screen.
3. Click "Add Provider" to configure your first model provider.
4. Enter credentials (API key, base URL, model name).
5. Save configuration - this writes to `config.json`.
6. `ModelRegistry` initializes provider instances.
7. Chat interface becomes available.

**Configuration Storage:**

| File | Location | Purpose |
|------|----------|---------|
| `config.json` | `/home/vane/data/config.json` (Docker)<br/>`./data/config.json` (source) | Model providers, SearXNG URL, preferences |
| `db.sqlite` | `/home/vane/data/db.sqlite` | Chat history, messages, and schema metadata |
| Uploads | `/home/vane/uploads/` | User-uploaded document files |

Sources: [README.md:89-89](), [README.md:160-160](), [drizzle.config.ts:8-8](), [Dockerfile:35-35]()

---

## System Architecture Overview

Vane uses a three-tier architecture with clear separation between client, API, and backend logic.

### Bridging Natural Language to Code Space

The following diagram maps the high-level system concepts to the specific code entities responsible for them.

```mermaid
graph TB
    subgraph Browser["Client Layer (Browser)"]
        UI["React Components<br/>(src/components/*)"]
        Hook["useChat Hook<br/>(src/lib/hooks/useChat.ts)"]
    end
    
    subgraph NextJS["API Layer (Next.js Routes)"]
        ChatAPI["POST /api/chat<br/>(src/app/api/chat/route.ts)"]
        ConfigAPI["GET/POST /api/config<br/>(src/app/api/config/route.ts)"]
    end
    
    subgraph Backend["Core Backend Logic (src/lib)"]
        Agent["SearchAgent<br/>(src/lib/agents/SearchAgent.ts)"]
        Res["Researcher<br/>(src/lib/agents/Researcher.ts)"]
        ModelReg["ModelRegistry<br/>(src/lib/providers/index.ts)"]
        DBMigrate["migrate.ts<br/>(src/lib/db/migrate.ts)"]
    end
    
    subgraph Storage["Data Layer"]
        DB[("db.sqlite<br/>(Drizzle ORM)")]
        Config[("config.json<br/>(ConfigManager)")]
    end
    
    UI --> Hook
    Hook --> ChatAPI
    ChatAPI --> Agent
    Agent --> Res
    Agent --> ModelReg
    Agent --> DB
    ConfigAPI --> Config
    DBMigrate --> DB
```

**Data Flow:**

1. User submits query via the UI.
2. `useChat` hook sends request to `/api/chat`.
3. Route handler invokes `SearchAgent.searchAsync()`.
4. `SearchAgent` orchestrates classification, research (via `Researcher`), and writing.
5. Final message is saved to `db.sqlite` using `drizzle-orm`.

Sources: [src/lib/db/index.ts:1-12](), [src/instrumentation.ts:1-13](), [drizzle.config.ts:1-10]()

---

## Basic Usage Patterns

### Making Your First Query

1. Open `http://localhost:3000`.
2. Type a question in the input box.
3. Press Enter or click Send.
4. Watch the pipeline execute: research findings appear, followed by a streamed answer with citations.

### Using Different Search Modes

Vane provides three research modes with different speed/quality tradeoffs:

| Mode | Use Case |
|------|----------|
| **Speed** | Quick lookups with minimal research iterations. |
| **Balanced** | Standard research (default). |
| **Quality** | Deep research with maximum thoroughness and iterations. |

Sources: [README.md:21-21]()

### Uploading Documents

Vane can answer questions about uploaded files. The system uses `playwright` for web scraping and `sharp` (via dependencies) for processing images.

1. Click the upload icon in the chat input.
2. Select PDF, text file, or image.
3. Ask questions; the system will use the file content as context.

Sources: [README.md:31-31](), [Dockerfile:37-38]()

---

## Understanding the Query Pipeline

When you submit a query, it flows through a sophisticated three-phase pipeline.

```mermaid
sequenceDiagram
    participant User
    participant ChatAPI as "POST /api/chat"
    participant Agent as "SearchAgent"
    participant Res as "Researcher"
    participant LLM as "ModelRegistry"
    participant SearX as "SearXNG"
    
    User->>ChatAPI: Submit Query
    ChatAPI->>Agent: searchAsync()
    
    Note over Agent: Phase 1: Classification
    Agent->>LLM: Identify intent
    
    Note over Agent,Res: Phase 2: Research
    Agent->>Res: gatherContext()
    Res->>SearX: Fetch results
    SearX-->>Res: Search findings
    
    Note over Agent: Phase 3: Writing
    Agent->>LLM: Generate response
    LLM-->>ChatAPI: Stream chunks
    ChatAPI-->>User: SSE Events
    
    Agent->>ChatAPI: Save to db.sqlite
```

**Phase Breakdown:**

1. **Classification Phase:** Analyzes query intent and determines if web search is needed.
2. **Research Phase:** `Researcher` gathers information from SearXNG or other configured sources.
3. **Writing Phase:** Generates a cited answer using the gathered context.

Sources: [README.md:21-27](), [entrypoint.sh:6-6]()

---

## Connecting to Local LLMs (Ollama)

Vane fully supports local LLM execution via Ollama:

1. Install Ollama.
2. Pull a model (e.g., `ollama pull llama3`).
3. In Vane setup, add an Ollama provider.
4. Set the Base URL to `http://host.docker.internal:11434` (for Docker Desktop) or the host's IP.

Sources: [README.md:19-19](), [README.md:176-194]()

---

## Next Steps

Now that you have Vane running, explore these topics:

1. **[Installation](#2.1)** - Platform-specific installation, updates, and troubleshooting.
2. **[Configuration](#2.2)** - Model providers, search sources, optimization settings.
3. **[Docker Deployment](#2.3)** - Production deployment, networking, security.
4. **[Architecture](#3)** - Deep dive into internal systems and design patterns.

Sources: [README.md:164-164](), [README.md:224-227]()

---

