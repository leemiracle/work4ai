# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.assets/sponsers/exa.png](.assets/sponsers/exa.png)
- [README.md](README.md)
- [docker-compose.yaml](docker-compose.yaml)
- [docs/architecture/README.md](docs/architecture/README.md)
- [docs/architecture/WORKING.md](docs/architecture/WORKING.md)
- [docs/installation/UPDATING.md](docs/installation/UPDATING.md)
- [package.json](package.json)
- [src/lib/utils/computeSimilarity.ts](src/lib/utils/computeSimilarity.ts)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



This document provides a high-level introduction to Vane, describing its purpose, core features, architecture, and key components. For detailed information about specific subsystems, refer to the following pages:

- For setup and deployment instructions, see **Getting Started**
- For technical architecture details, see **Architecture**
- For API endpoint documentation, see **API Reference**
- For frontend implementation, see **Frontend Components**
- For backend systems and agents, see **Backend Systems**

## What is Vane

Vane is a privacy-focused AI answering engine built on Next.js that runs entirely on self-hosted infrastructure. It combines web search capabilities with large language models to generate cited, researched answers to user queries. The system supports both local LLMs (via Ollama) and cloud providers (OpenAI, Anthropic Claude, Google Gemini, Groq), allowing users to balance privacy, cost, and performance based on their needs.

Unlike traditional search engines that return ranked links, Vane researches questions using multiple sources, synthesizes information, and provides direct answers with citations. The architecture integrates SearXNG for privacy-preserving web search, maintains conversation history in SQLite, and streams results in real-time via Server-Sent Events.

**Sources:** [README.md:11-11](), [README.md:19-19]()

## Core Features

Vane provides the following functionality:

| Feature | Description |
|---------|-------------|
| **Multi-Provider LLM Support** | Use local LLMs (Ollama) or cloud providers (OpenAI, Claude, Gemini, Groq). |
| **Smart Search Modes** | Speed, Balanced, and Quality optimization modes for different research depths. |
| **Source Selection** | Search the web, discussions, or academic papers via SearXNG. |
| **Widgets** | Contextual UI cards for weather, stocks, calculations, and news. |
| **Media Search** | Image and video search capabilities alongside text results. |
| **File Uploads** | Semantic search over uploaded documents (PDFs, text, images). |
| **Domain Filtering** | Limit searches to specific websites for technical or academic research. |
| **Smart Suggestions** | Intelligent search suggestions as you type. |
| **Discover** | Browse trending articles and content without searching. |
| **Search History** | Persistent local storage of conversations and research. |

**Sources:** [README.md:17-41](), [docs/architecture/WORKING.md:49-54]()

## System Architecture Overview

The following diagram maps Vane's high-level architecture to actual code entities in the repository:

**Vane System Entity Map**
```mermaid
graph TB
    subgraph "Client Layer"
        UI["React Components<br/>/src/components"]
        ChatPage["Chat Page<br/>/src/app/c/[chatId]/page.tsx"]
        useChat["useChat Hook<br/>/src/app/c/[chatId]/hooks/useChat.ts"]
        LocalStorage["localStorage<br/>Model preferences"]
    end
    
    subgraph "API Layer - Next.js Route Handlers"
        ChatAPI["/api/chat<br/>/src/app/api/chat/route.ts"]
        SearchAPI["/api/search<br/>/src/app/api/search/route.ts"]
        ConfigAPI["/api/config<br/>/src/app/api/config/route.ts"]
        ProvidersAPI["/api/providers<br/>/src/app/api/providers"]
        UploadsAPI["/api/uploads<br/>/src/app/api/uploads/route.ts"]
    end
    
    subgraph "Core Backend - /src/lib"
        SearchAgent["SearchAgent<br/>/src/lib/agents/search/index.ts"]
        Classifier["classify()<br/>/src/lib/agents/search/classifier.ts"]
        Researcher["Researcher<br/>/src/lib/agents/search/researcher/index.ts"]
        WidgetExecutor["WidgetExecutor<br/>/src/lib/agents/search/widgets/index.ts"]
        Writer["Writer<br/>/src/lib/agents/search/writer/index.ts"]
        ModelRegistry["ModelRegistry<br/>/src/lib/models/registry.ts"]
        ConfigManager["ConfigManager<br/>/src/lib/config.ts"]
        SessionManager["SessionManager<br/>/src/lib/session/index.ts"]
    end
    
    subgraph "Data Layer"
        DB["SQLite<br/>/data/db.sqlite<br/>chats, messages tables"]
        ConfigJSON["config.json<br/>/data/config.json"]
        Uploads["Uploads Storage<br/>/uploads/ directory"]
    end
    
    subgraph "External Services"
        SearXNG["SearXNG Backend<br/>:8080"]
        LLMs["LLM Providers<br/>Ollama/OpenAI/Claude"]
        EmbeddingAPI["Embedding Models<br/>Transformers/Local/Cloud"]
    end
    
    ChatPage --> useChat
    useChat --> ChatAPI
    useChat --> LocalStorage
    
    ChatAPI --> SearchAgent
    SearchAPI --> SearchAgent
    
    SearchAgent --> Classifier
    SearchAgent --> Researcher
    SearchAgent --> WidgetExecutor
    SearchAgent --> Writer
    SearchAgent --> SessionManager
    
    Researcher --> SearXNG
    Writer --> LLMs
    Classifier --> LLMs
    
    ModelRegistry --> LLMs
    ModelRegistry --> EmbeddingAPI
    
    ConfigAPI --> ConfigManager
    ProvidersAPI --> ConfigManager
    
    ConfigManager --> ConfigJSON
    SearchAgent --> DB
    
    SessionManager -.SSE Stream.-> useChat
    
    UploadsAPI --> Uploads
    UploadsAPI --> EmbeddingAPI
```

**Architecture Description:**

Vane implements a three-tier architecture:

1.  **Client Layer:** Built with React and Next.js. The UI state and streaming communication are managed by the `useChat` hook [src/app/c/[chatId]/hooks/useChat.ts]().
2.  **API Layer:** Next.js route handlers in `src/app/api` manage requests. The `POST /api/chat` route [src/app/api/chat/route.ts]() is the entry point for the main search pipeline.
3.  **Backend Layer:** Core logic is contained in `src/lib`. The `SearchAgent` [src/lib/agents/search/index.ts]() orchestrates the flow between classification, research, and final answer generation.

**Sources:** [docs/architecture/README.md:1-38](), [docs/architecture/WORKING.md:9-17]()

## Request Processing Pipeline

The following sequence diagram illustrates the flow of a user query through the system components:

**Query Execution Pipeline**
```mermaid
sequenceDiagram
    participant User
    participant useChat["useChat Hook"]
    participant ChatRoute["/api/chat/route.ts"]
    participant SearchAgent["SearchAgent.searchAsync()"]
    participant Classifier["classify()"]
    participant Researcher["Researcher.research()"]
    participant Widgets["WidgetExecutor"]
    participant Writer["Writer.generate()"]
    participant SessionMgr["SessionManager"]
    participant DB["SQLite (Drizzle ORM)"]
    
    User->>useChat: "Submit Query"
    useChat->>ChatRoute: "POST /api/chat"
    ChatRoute->>SearchAgent: "searchAsync(session, input)"
    
    SearchAgent->>Classifier: "classify(query, history)"
    Classifier-->>SearchAgent: "{skipSearch, sources, standaloneQuery}"
    
    par "Parallel Execution"
        SearchAgent->>Researcher: "research(query, classification)"
        Researcher-->>SearchAgent: "searchFindings[]"
    and
        SearchAgent->>Widgets: "execute(query)"
        Widgets-->>SearchAgent: "widgetOutputs[]"
    end
    
    SearchAgent->>SessionMgr: "emitBlock(ResearchBlock)"
    SessionMgr-->>useChat: "SSE: Research Event"
    
    SearchAgent->>Writer: "generate(context, history)"
    
    loop "Stream chunks"
        Writer->>SessionMgr: "updateBlock(TextBlock)"
        SessionMgr-->>useChat: "SSE: Text Chunk"
    end
    
    Writer-->>SearchAgent: "Generation Complete"
    SearchAgent->>DB: "Persist Chat & Messages"
    SearchAgent->>SessionMgr: "emit('end')"
    SessionMgr-->>useChat: "SSE: Done"
```

**Pipeline Phases:**

1.  **Classification Phase:** The `classify` function [src/lib/agents/search/classifier.ts]() determines if the query requires research, identifies relevant widgets, and rewrites the query into a standalone form.
2.  **Parallel Execution:** The `Researcher` [src/lib/agents/search/researcher/index.ts]() and `WidgetExecutor` [src/lib/agents/search/widgets/index.ts]() run concurrently. Research involves fetching web, academic, or social data via SearXNG.
3.  **Writing Phase:** The `Writer` [src/lib/agents/search/writer/index.ts]() takes the collected context and history to generate a response with citations.
4.  **Streaming & Persistence:** The `SessionManager` [src/lib/session/index.ts]() handles real-time delivery of "blocks" (research data, text chunks) via Server-Sent Events (SSE). Final state is saved to the database using Drizzle ORM [src/lib/db/index.ts]().

**Sources:** [docs/architecture/WORKING.md:19-58](), [src/app/api/chat/route.ts]()

## Technology Stack

Vane leverages a modern TypeScript stack with specialized libraries for AI and data processing:

| Component | Technology |
|-----------|-----------|
| **Framework** | Next.js 16.0.7 [package.json:38-38]() |
| **Language** | TypeScript 5.9.3 [package.json:75-75]() |
| **Database** | SQLite via `better-sqlite3` [package.json:26-26]() and `drizzle-orm` [package.json:28-28]() |
| **AI Providers** | Ollama [package.json:41-41](), OpenAI [package.json:42-42](), Anthropic, Gemini [package.json:14-14](), Groq |
| **Search** | SearXNG (Meta-search engine) |
| **UI/UX** | React 18 [package.json:46-47](), Tailwind CSS [package.json:74-74](), Framer Motion [package.json:37-37](), Lucide Icons [package.json:33-33]() |
| **Parsing** | `pdf-parse` [package.json:45-45](), `mammoth` [package.json:34-34]() (DOCX), `officeparser` [package.json:40-40](), `jsdom` [package.json:30-30]() |
| **Math/Charts** | `mathjs` [package.json:36-36](), `lightweight-charts` [package.json:32-32]() |

**Sources:** [package.json:13-57](), [package.json:58-76]()

## Deployment Options

Vane is designed for easy deployment, primarily via Docker:

-   **Docker (Recommended):** The standard image `itzcrazykns1337/vane:latest` includes both Vane and a bundled SearXNG instance [README.md:69-74]().
-   **Docker Slim:** A lightweight version `itzcrazykns1337/vane:slim-latest` for users who already have a SearXNG instance running [README.md:80-83]().
-   **Docker Compose:** Orchestrates the Vane container with persistent volumes for data and uploads [docker-compose.yaml:1-14]().
-   **Manual Installation:** For non-Docker environments, requiring manual setup of SearXNG and Node.js [README.md:117-145]().

**Sources:** [README.md:77-163](), [docker-compose.yaml:1-14]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.assets/sponsers/exa.png](.assets/sponsers/exa.png)
- [README.md](README.md)
- [docker-compose.yaml](docker-compose.yaml)
- [docs/installation/UPDATING.md](docs/installation/UPDATING.md)
- [package.json](package.json)
- [src/lib/utils/computeSimilarity.ts](src/lib/utils/computeSimilarity.ts)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>





This document provides detailed instructions for installing Vane on your system. It covers all supported installation methods, including Docker deployment (recommended) and building from source.

## Purpose and Scope

This page covers:
- System prerequisites and requirements.
- Docker-based installation (full and slim images).
- Building from source with Docker.
- Non-Docker installation from source.
- Database initialization and migration flow.
- Post-installation verification.

## Installation Methods Overview

Vane supports three primary installation methods:

| Method | Complexity | Use Case | SearXNG Included |
|--------|-----------|----------|------------------|
| Docker (pre-built full image) | Low | Production deployment, quick start | ✓ Yes (bundled) |
| Docker (pre-built slim image) | Low-Medium | Existing SearXNG setup | ✗ No (external required) |
| Docker (build from source) | Medium | Development, customization | ✓ Yes (bundled) |
| Non-Docker (npm) | High | Development, restricted environments | ✗ No (external required) |

Sources: [README.md:77-163]()

## Prerequisites

### Docker Installation (All Docker Methods)
- **Docker Engine**: 20.10 or later.
- **Docker Compose**: 2.0 or later (for `docker-compose.yaml` usage).
- **Resources**: Minimum 2GB RAM, 5GB disk space.

### Non-Docker Installation
- **Node.js**: Version 24.5.0 is used in the official environment [Dockerfile:1]().
- **Package Manager**: `npm` or `yarn`.
- **SearXNG**: Must be installed separately.

### SearXNG Requirements (Slim Image and Non-Docker Only)
If using an external SearXNG instance, ensure:
- JSON format is enabled in settings.
- Wolfram Alpha search engine is enabled.
- The instance is accessible via a URL (e.g., `http://your-searxng-url:8080`).

Sources: [README.md:94-106](), [README.md:132-134]()

## Docker Installation (Pre-built Images)

### Full Image (Recommended)
The full image includes both Vane and a bundled SearXNG instance.

**Quick Start**:
```bash
docker run -d -p 3000:3000 -v vane-data:/home/vane/data --name vane itzcrazykns1337/vane:latest
```

**Using Docker Compose**:
The `docker-compose.yaml` simplifies management of the container and persistent volumes.
```bash
docker compose up -d
```
The [docker-compose.yaml:1-14]() defines the service using the `latest` image, maps port 3000, and creates a named volume `vane-data` mapped to `/home/vane/data`.

### Slim Image (External SearXNG)
Use this if you have a separate SearXNG instance running.
```bash
docker run -d -p 3000:3000 -e SEARXNG_API_URL=http://your-searxng-url:8080 -v vane-data:/home/vane/data --name vane itzcrazykns1337/vane:slim-latest
```

Sources: [README.md:84-99](), [docker-compose.yaml:1-14]()

## Building from Source (Docker)

This method builds the application using the multi-stage `Dockerfile`.

1. **Clone the repository**:
   ```bash
   git clone https://github.com/ItzCrazyKns/Vane.git
   cd Vane
   ```
2. **Build the image**:
   ```bash
   docker build -t vane .
   ```
   The [Dockerfile:1-77]() performs a multi-stage build:
   - **Stage 1 (builder)**: Installs dependencies via `yarn install --frozen-lockfile` [Dockerfile:8](), copies source code, and runs `yarn build` [Dockerfile:16]().
   - **Stage 2 (final)**: Installs system dependencies (Python, uWSGI, git) [Dockerfile:20-25](), installs Playwright for web scraping [Dockerfile:37-38](), and clones/configures SearXNG [Dockerfile:56-62]().
3. **Run the container**:
   ```bash
   docker run -d -p 3000:3000 -v vane-data:/home/vane/data --name vane vane
   ```

Sources: [README.md:108-131](), [Dockerfile:1-77]()

## Non-Docker Installation

1. **Clone and Install**:
   ```bash
   git clone https://github.com/ItzCrazyKns/Vane.git
   cd Vane
   npm i
   ```
   The `npm i` command installs all dependencies listed in [package.json:13-56]() and development dependencies in [package.json:58-76](). The `yarn.lock` file [yarn.lock:1-6264]() ensures consistent dependency versions.
2. **Build and Start**:
   ```bash
   npm run build
   npm run start
   ```
   The `npm run build` command executes `next build --webpack` [package.json:8](), which compiles the Next.js application. The `npm run start` command executes `next start` [package.json:9](), which starts the compiled application.
   Vane will be available at `http://localhost:3000`.

Sources: [README.md:132-161](), [package.json:1-80](), [yarn.lock:1-6264]()

## System Startup and Data Flow

When the application starts, it initializes the environment and ensures the database is ready.

### Startup Sequence Diagram
This diagram shows the relationship between the `entrypoint.sh` script, the Node.js runtime, and the database initialization.

```mermaid
sequenceDiagram
    participant OS as "Host OS / Docker"
    participant EP as "entrypoint.sh"
    participant SX as "SearXNG (Flask)"
    participant JS as "node server.js"
    participant INST as "src/instrumentation.ts"
    participant MIG as "src/lib/db/migrate.ts"
    participant DB as "SQLite (db.sqlite)"

    OS->>EP: Execute Entrypoint
    EP->>SX: Start SearXNG (Background) [entrypoint.sh:6]
    loop Health Check
        EP->>SX: curl http://localhost:8080 [entrypoint.sh:14]
    end
    EP->>JS: exec node server.js [entrypoint.sh:32]
    JS->>INST: register() [src/instrumentation.ts:1]
    INST->>MIG: Import migrate.ts [src/instrumentation.ts:5]
    MIG->>DB: Apply Drizzle Migrations
    INST->>JS: Initialization Complete
```

Sources: [entrypoint.sh:1-32](), [src/instrumentation.ts:1-13](), [src/lib/db/index.ts:1-12]()

### Data Persistence Architecture
Vane uses SQLite for persistence. The location of the database is determined by the `DATA_DIR` environment variable.

```mermaid
graph TD
    subgraph "Storage Layer"
        ENV["process.env.DATA_DIR"]
        DB_FILE["data/db.sqlite"]
    end

    subgraph "Code Entities"
        CONFIG["drizzle.config.ts"]
        DB_CLIENT["src/lib/db/index.ts"]
        SCHEMA["src/lib/db/schema.ts"]
    end

    DB_CLIENT -- "Initializes" --> DB_FILE
    ENV -- "Defaults to process.cwd()" --> DB_CLIENT
    CONFIG -- "Defines dialect: sqlite" --> SCHEMA
    CONFIG -- "Output path: ./drizzle" --> DB_FILE
```

Sources: [src/lib/db/index.ts:6-10](), [drizzle.config.ts:1-10]()

## Updating Vane

To update Vane, the general flow is to pull changes, rebuild (if applicable), and restart.

- **Docker (Pre-built)**:
  ```bash
  docker pull itzcrazykns1337/vane:latest
  docker stop vane && docker rm vane
  docker run -d -p 3000:3000 -v vane-data:/home/vane/data --name vane itzcrazykns1337/vane:latest
  ```
- **From Source**:
  ```bash
  git pull origin master
  npm i
  npm run build
  npm run start
  ```

Sources: [docs/installation/UPDATING.md:1-81]()

## Post-Installation Verification

1. **Web Access**: Open `http://localhost:3000`. You should see the setup wizard.
2. **Database**: Check that `data/db.sqlite` has been created.
3. **Logs**: 
   - For Docker: `docker logs vane`.
   - You should see "Running database migrations..." followed by "Database migrations completed successfully" [src/instrumentation.ts:4-6]().

Sources: [src/instrumentation.ts:4-6](), [README.md:89]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/api/config/setup-complete/route.ts](src/app/api/config/setup-complete/route.ts)
- [src/app/layout.tsx](src/app/layout.tsx)
- [src/components/Setup/SetupConfig.tsx](src/components/Setup/SetupConfig.tsx)
- [src/components/Setup/SetupWizard.tsx](src/components/Setup/SetupWizard.tsx)
- [src/lib/config/clientRegistry.ts](src/lib/config/clientRegistry.ts)
- [src/lib/config/index.ts](src/lib/config/index.ts)
- [src/lib/config/serverRegistry.ts](src/lib/config/serverRegistry.ts)
- [src/lib/config/types.ts](src/lib/config/types.ts)
- [src/lib/searxng.ts](src/lib/searxng.ts)
- [src/lib/uploads/store.ts](src/lib/uploads/store.ts)
- [src/lib/utils/hash.ts](src/lib/utils/hash.ts)
- [tailwind.config.ts](tailwind.config.ts)

</details>



## Purpose and Scope

This document explains how to configure Vane after installation. It covers the configuration system architecture, storage mechanisms, and the various settings available for customizing model providers, search sources, user preferences, and personalization options.

For installation instructions, see [Installation](#2.1). For Docker-specific deployment configuration, see [Docker Deployment](#2.3). For API-level configuration management, see [Configuration API](#4.3).

---

## Configuration Architecture

Vane uses a multi-layered configuration system that combines persistent storage, runtime management, and client-side preferences.

### System Overview

```mermaid
graph TB
    subgraph "Storage Layer"
        ConfigJSON["config.json<br/>/data/config.json"]
        LocalStorage["localStorage<br/>Browser storage"]
        EnvVars["Environment Variables<br/>SEARXNG_API_URL, etc."]
    end
    
    subgraph "Runtime Management"
        ConfigManager["ConfigManager<br/>src/lib/config/index.ts"]
        ModelRegistry["ModelRegistry<br/>src/lib/models/registry.ts"]
    end
    
    subgraph "API Layer"
        ConfigAPI["GET/POST /api/config<br/>src/app/api/config/route.ts"]
        SetupAPI["POST /api/config/setup-complete<br/>src/app/api/config/setup-complete/route.ts"]
    end
    
    subgraph "UI Layer"
        SetupWizard["SetupWizard<br/>src/components/Setup/SetupWizard.tsx"]
        SetupConfig["SetupConfig<br/>src/components/Setup/SetupConfig.tsx"]
        SettingsUI["Settings Interface<br/>src/components/Settings/"]
    end
    
    EnvVars -->|"Initialize on startup"| ConfigManager
    ConfigManager <-->|"Read/Write"| ConfigJSON
    
    ConfigAPI -->|"Uses"| ConfigManager
    ConfigAPI -->|"Uses"| ModelRegistry
    SetupAPI -->|"Uses"| ConfigManager
    
    SettingsUI -->|"HTTP requests"| ConfigAPI
    SetupConfig -->|"HTTP requests"| ConfigAPI
    SetupConfig -->|"HTTP requests"| SetupAPI
    
    ConfigManager -->|"Loads at init"| ConfigManager
```

**Sources:** [src/lib/config/index.ts:7-126](), [src/app/api/config/route.ts:1-43](), [src/app/api/config/setup-complete/route.ts:1-23](), [src/components/Setup/SetupWizard.tsx:8-124]()

The `ConfigManager` class [src/lib/config/index.ts:7-126]() serves as the central configuration controller. It manages persistent storage in `config.json`, initializes configuration from environment variables, and provides getter/setter methods for configuration values.

---

## Configuration Storage

### Three-Layer Storage Model

| Storage Type | Location | Scope | Access Method | Use Case |
|-------------|----------|-------|---------------|----------|
| **config.json** | `/data/config.json` | Server | `ConfigManager` | Model providers, SearXNG URL, setup state |
| **localStorage** | Browser | Client | `localStorage.getItem` | Theme, widget visibility, measurement units |
| **Environment Variables** | Container/Process | Server | `process.env` | Initial provider credentials, URLs |

**Sources:** [src/lib/config/index.ts:7-11](), [src/lib/config/index.ts:175-238]()

### config.json Structure

The configuration file follows this schema [src/lib/config/index.ts:13-22]():

```json
{
  "version": 1,
  "setupComplete": false,
  "preferences": {},
  "personalization": {},
  "modelProviders": [],
  "search": {
    "searxngURL": ""
  }
}
```

The file is automatically created at `DATA_DIR/data/config.json` on first run [src/lib/config/index.ts:8-11](). The `DATA_DIR` environment variable defaults to the current working directory if not specified.

**Sources:** [src/lib/config/index.ts:13-22](), [src/lib/config/index.ts:135-141]()

---

## Configuration Sections

Vane's configuration is organized into four main sections, defined in `UIConfigSections` [src/lib/config/types.ts:91-96]():

| Section | Purpose | Example Settings |
|---------|---------|------------------|
| **preferences** | UI and behavior preferences | Theme, measurement units, widget visibility [src/lib/config/index.ts:24-90]() |
| **personalization** | AI behavior customization | System instructions [src/lib/config/index.ts:91-102]() |
| **modelProviders** | AI model provider credentials | OpenAI API key, Ollama URL [src/lib/config/index.ts:103]() |
| **search** | Search engine configuration | SearXNG URL [src/lib/config/index.ts:104-116]() |

### Preferences and Personalization

These sections contain fields that define how the application looks and how the AI behaves. Most fields in these sections are marked with `scope: 'client'` [src/lib/config/index.ts:42](), indicating they are intended for client-side persistence or session-based overrides.

- **Theme**: Light/Dark toggle [src/lib/config/index.ts:26-43]().
- **Measurement Unit**: Imperial/Metric toggle [src/lib/config/index.ts:45-62]().
- **Auto Media Search**: Toggle for image/video search [src/lib/config/index.ts:64-71]().
- **System Instructions**: Custom instructions for the LLM [src/lib/config/index.ts:93-101]().

**Sources:** [src/lib/config/index.ts:23-117]()

### Model Provider Configuration Structure

Each model provider in the `modelProviders` array [src/lib/config/types.ts:53-61]() follows this structure:

```typescript
type ConfigModelProvider = {
  id: string;              // UUID
  name: string;            // Provider name (e.g., "Ollama")
  type: string;            // Provider type key
  chatModels: Model[];     // List of supported chat models
  embeddingModels: Model[]; // List of supported embedding models
  config: { [key: string]: any }; // API keys, URLs
  hash: string;            // Config hash for deduplication
};
```

**Sources:** [src/lib/config/types.ts:53-61]()

---

## Configuration Methods

### Setup Wizard (First Run)

On the first run, Vane detects that `setupComplete` is false [src/app/layout.tsx:31-32]() and renders the `SetupWizard` [src/app/layout.tsx:52]().

```mermaid
sequenceDiagram
    participant User
    participant Wizard as "SetupWizard<br/>src/components/Setup/SetupWizard.tsx"
    participant ConfigComp as "SetupConfig<br/>src/components/Setup/SetupConfig.tsx"
    participant API as "API (/api/config)"
    
    User->>Wizard: Access Vane
    Wizard->>ConfigComp: Step 2: Manage Connections
    ConfigComp->>API: GET /api/providers
    API-->>ConfigComp: Return available providers
    User->>ConfigComp: Add OpenAI/Ollama credentials
    ConfigComp->>Wizard: Step 3: Select Models
    User->>Wizard: Choose default Chat/Embedding models
    Wizard->>API: POST /api/config/setup-complete
    API-->>Wizard: Success
    Wizard->>User: Reload page to Chat Interface
```

**Sources:** [src/app/layout.tsx:31-53](), [src/components/Setup/SetupWizard.tsx:13-30](), [src/components/Setup/SetupConfig.tsx:49-64]()

The setup process involves:
1. **Manage Connections**: Users add providers via the `AddProvider` dialog [src/components/Setup/SetupConfig.tsx:94-97]().
2. **Select Models**: Users select which specific models to use for chat and embedding via `ModelSelect` [src/components/Setup/SetupConfig.tsx:158-159]().
3. **Completion**: A POST request to `/api/config/setup-complete` [src/components/Setup/SetupConfig.tsx:52-54]() marks the system as ready.

### Environment Variables

Environment variables allow for "headless" configuration of providers and search settings.

```mermaid
graph TD
    subgraph "Environment Loading Logic"
        InitEnv["initializeFromEnv()<br/>src/lib/config/index.ts:175"]
        GetUI["getModelProvidersUIConfigSection()<br/>src/lib/models/providers.ts"]
        Loop["For each Provider Field"]
        CheckEnv["process.env[field.env]"]
        Hash["hashObj(config)<br/>src/lib/utils/hash.ts:3"]
        Dedupe["Check if hash exists"]
        Save["saveConfig()<br/>src/lib/config/index.ts:128"]
    end
    
    InitEnv --> GetUI
    GetUI --> Loop
    Loop --> CheckEnv
    CheckEnv --> Hash
    Hash --> Dedupe
    Dedupe -->|New| Save
```

**Sources:** [src/lib/config/index.ts:175-238]()

The `ConfigManager` iterates through all registered model providers and checks if their required environment variables are set [src/lib/config/index.ts:183-202](). If a provider's configuration is complete via environment variables, it is automatically added to the `modelProviders` list, using a hash of the config object to prevent duplicate entries [src/lib/config/index.ts:213-227]().

### Configuration API

The system provides a RESTful interface for runtime configuration updates.

- **GET `/api/config`**: Returns the current configuration values and the UI field definitions [src/app/api/config/route.ts:11-35](). It also hydrates the model list from the `ModelRegistry` [src/app/api/config/route.ts:16-30]().
- **POST `/api/config`**: Updates a specific configuration key with a new value [src/app/api/config/route.ts:45-77]().

**Sources:** [src/app/api/config/route.ts:1-77]()

---

## Search Configuration

The search section primarily configures the connection to the SearXNG instance.

| Field | Key | Type | Env Var |
|-------|-----|------|---------|
| SearXNG URL | `searxngURL` | `string` | `SEARXNG_API_URL` |

**Sources:** [src/lib/config/index.ts:104-116]()

If `SEARXNG_API_URL` is provided as an environment variable and no URL is currently saved in the config, the system will automatically populate the search configuration on startup [src/lib/config/index.ts:230-235](). The `getSearxngURL` function [src/lib/searxng.ts:25]() retrieves this configured URL for use in search operations.

**Sources:** [src/lib/config/index.ts:230-235](), [src/lib/searxng.ts:25]()

---

## Technical Implementation Details

### ConfigManager Key Functions

| Function | Purpose |
|----------|---------|
| `initializeConfig()` | Loads `config.json` from disk or creates a default one if missing [src/lib/config/index.ts:135-168](). |
| `initializeFromEnv()` | Scans environment variables to auto-configure providers and search [src/lib/config/index.ts:175-238](). |
| `getConfig(key, default)` | Retrieves a value using dot-notation (e.g., `search.searxngURL`) [src/lib/config/index.ts:240-252](). |
| `updateConfig(key, val)` | Updates a value and persists the change to `config.json` [src/lib/config/index.ts:254-272](). |
| `saveConfig()` | Synchronously writes the current state to the filesystem [src/lib/config/index.ts:128-133](). |

**Sources:** [src/lib/config/index.ts:128-272]()

### Configuration Deduplication

To prevent multiple identical provider entries (e.g., when restarting a container with the same environment variables), Vane uses a hashing mechanism.

The `hashObj` utility [src/lib/utils/hash.ts:3-7]() creates a SHA-256 hash of a JSON-stringified object with sorted keys. `ConfigManager` uses this hash to check if a provider with the same credentials already exists in `currentConfig.modelProviders` [src/lib/config/index.ts:213-224]().

**Sources:** [src/lib/utils/hash.ts:1-7](), [src/lib/config/index.ts:213-224]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.assets/vane-screenshot.png](.assets/vane-screenshot.png)
- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [Dockerfile](Dockerfile)
- [Dockerfile.slim](Dockerfile.slim)
- [drizzle.config.ts](drizzle.config.ts)
- [entrypoint.sh](entrypoint.sh)
- [searxng/limiter.toml](searxng/limiter.toml)
- [searxng/settings.yml](searxng/settings.yml)
- [searxng/uwsgi.ini](searxng/uwsgi.ini)
- [src/instrumentation.ts](src/instrumentation.ts)
- [src/lib/db/index.ts](src/lib/db/index.ts)

</details>



This document provides detailed information about deploying Vane using Docker, including image variants, volume management, networking configuration, and multi-architecture support. For general installation instructions, see [Installation](#2.1). For post-deployment configuration, see [Configuration](#2.2). For the CI/CD pipeline that builds these images, see [CI/CD Pipeline](#7.4).

## Image Variants

Vane is distributed as two Docker image variants to accommodate different deployment scenarios.

### Full Image

The full image (`itzcrazykns1337/vane:latest`) bundles both the Next.js application and a SearXNG search engine instance within a single container. This is the recommended variant for most users as it requires no additional setup.

**Image Name**: `itzcrazykns1337/vane:latest`  
**Included Components**:
- Next.js application (port 3000) [Dockerfile:73]()
- SearXNG search engine (port 8080, internal) [Dockerfile:73-75]()
- SQLite database [Dockerfile:3]()
- Configuration management

**Deployment Command**:
```bash
docker run -d -p 3000:3000 -v vane-data:/home/vane/data --name vane itzcrazykns1337/vane:latest
```

Sources: [Dockerfile:1-77]()

### Slim Image

The slim image (`itzcrazykns1337/vane:slim-latest`) contains only the Next.js application and requires an external SearXNG instance. This variant is suitable for users who already have SearXNG deployed or want to manage search infrastructure separately.

**Image Name**: `itzcrazykns1337/vane:slim-latest`  
**Requirements**:
- External SearXNG instance with JSON format enabled
- Wolfram Alpha search engine enabled in SearXNG
- Network connectivity to SearXNG API

**Deployment Command**:
```bash
docker run -d -p 3000:3000 \
  -e SEARXNG_API_URL=http://your-searxng-url:8080 \
  -v vane-data:/home/vane/data \
  --name vane \
  itzcrazykns1337/vane:slim-latest
```

Sources: [.github/workflows/docker-build.yaml:19-20](), [Dockerfile.slim:1-38]()

### Image Variant Comparison

| Feature | Full Image | Slim Image |
|---------|-----------|------------|
| SearXNG Included | ✓ | ✗ |
| External SearXNG Required | ✗ | ✓ |
| Entrypoint | `entrypoint.sh` [Dockerfile:77]() | `node server.js` [Dockerfile.slim:38]() |
| Internal Search Port | 8080 [Dockerfile:73]() | N/A |
| Container Size | Larger | Smaller |

```mermaid
graph TB
    subgraph FullImage["Full Image: itzcrazykns1337/vane:latest"]
        NextJS_Full["Next.js Application<br/>server.js"]
        SearXNG_Bundled["SearXNG Instance<br/>flask run :8080"]
        Entrypoint["entrypoint.sh"]
        Data_Full["Volume: /home/vane/data<br/>- db.sqlite"]
        
        Entrypoint --> SearXNG_Bundled
        Entrypoint --> NextJS_Full
        NextJS_Full --> Data_Full
    end
    
    subgraph SlimImage["Slim Image: itzcrazykns1337/vane:slim-latest"]
        NextJS_Slim["Next.js Application<br/>server.js"]
        Data_Slim["Volume: /home/vane/data<br/>- db.sqlite"]
        EnvVar["ENV: SEARXNG_API_URL"]
        
        NextJS_Slim --> Data_Slim
        EnvVar --> NextJS_Slim
    end
    
    External["External SearXNG<br/>User-managed instance"]
    
    NextJS_Slim -.HTTP API calls.-> External
```

**Docker Image Variants Architecture**: This diagram shows the structural differences. The full image uses `entrypoint.sh` to orchestrate both `SearXNG` and the Vane `server.js`.

Sources: [Dockerfile:77](), [Dockerfile.slim:36-38](), [entrypoint.sh:1-32]()

## Volume Management

Vane requires persistent storage for application data, chat history, and user uploads. Docker volumes ensure data persistence across container restarts and updates.

### Data Volume Structure

The primary data volume mounts to `/home/vane/data` within the container and contains the SQLite database.

```
/home/vane/data/
├── db.sqlite           # SQLite database (chats and messages)
└── uploads/            # User-uploaded files (created at /home/vane/uploads)
```

The application looks for the database at `/home/vane/data/db.sqlite` [drizzle.config.ts:8](). The `DATA_DIR` environment variable defaults to the current working directory [src/lib/db/index.ts:6]().

**Volume Mount Configuration**:
```bash
-v vane-data:/home/vane/data
```

Sources: [drizzle.config.ts:8](), [src/lib/db/index.ts:6-7]()

### Database Migrations

Vane automatically handles database schema updates on container startup. The `instrumentation.ts` file calls the migration script when the Node.js runtime starts [src/instrumentation.ts:1-6]().

```mermaid
graph LR
    Container["vane container"]
    Volume["vane-data volume<br/>/home/vane/data"]
    
    subgraph VolumeContents["Volume Contents"]
        DB["db.sqlite"]
        Uploads["/home/vane/uploads"]
    end
    
    Container -->|"mount: -v vane-data:/home/vane/data"| Volume
    Volume --> DB
    Container -->|"mkdir"| Uploads
```

Sources: [src/instrumentation.ts:1-6](), [Dockerfile:35](), [Dockerfile.slim:31]()

## Port Configuration and Networking

### Port Mapping

**Full Image Ports**:
- **3000** (TCP): Next.js application HTTP server (exposed) [Dockerfile:73]()
- **8080** (TCP): SearXNG API (internal, exposed for flexibility) [Dockerfile:73]()

**Slim Image Ports**:
- **3000** (TCP): Next.js application HTTP server (exposed) [Dockerfile.slim:36]()

### Full Image Entrypoint Logic

The `entrypoint.sh` script manages the startup sequence for the full image:
1. Starts **SearXNG** using `flask` on port 8080 [entrypoint.sh:6]().
2. Performs a health check loop until `http://localhost:8080` responds [entrypoint.sh:14-21]().
3. Executes `node server.js` to start the Vane application [entrypoint.sh:32]().

Sources: [entrypoint.sh:1-32](), [Dockerfile:77]()

## Multi-Architecture Support

Vane Docker images support both AMD64 and ARM64 architectures. The CI/CD pipeline uses GitHub Actions to build and push these images.

### Build Pipeline Architecture

The workflow `docker-build.yaml` handles the multi-arch process:
1. **AMD64 Build**: Runs on `ubuntu-latest` for both full and slim variants [.github/workflows/docker-build.yaml:12-20]().
2. **ARM64 Build**: Runs on `ubuntu-24.04-arm` for both variants [.github/workflows/docker-build.yaml:80-88]().
3. **Manifest Creation**: Combines the architecture-specific images into a single tag (e.g., `latest` or `slim-latest`) [.github/workflows/docker-build.yaml:148-173]().

```mermaid
graph TB
    subgraph CI_Pipeline["GitHub Actions: .github/workflows/docker-build.yaml"]
        AMD["build-amd64 job"]
        ARM["build-arm64 job"]
        Manifest["manifest job"]
    end
    
    AMD -->|"push itzcrazykns1337/vane:full-amd64"| Hub["Docker Hub"]
    ARM -->|"push itzcrazykns1337/vane:full-arm64"| Hub
    
    Hub --> Manifest
    Manifest -->|"push multi-arch manifest"| Hub
```

Sources: [.github/workflows/docker-build.yaml:12-173]()

## Docker Compose Deployment

The `docker-compose.yaml` file provides a standard way to deploy the full image.

```yaml
services:
  vane:
    image: itzcrazykns1337/vane:latest
    build:
      context: .
    ports:
      - '3000:3000'
    volumes:
      - data:/home/vane/data
    restart: unless-stopped

volumes:
  data:
    name: 'vane-data'
```

**Key Directives**:
- `build.context`: Points to the current directory to use the local `Dockerfile` if building from source.
- `restart: unless-stopped`: Ensures high availability.
- `volumes`: Defines a named volume `vane-data` for persistence.

Sources: []()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/README.md](docs/architecture/README.md)
- [docs/architecture/WORKING.md](docs/architecture/WORKING.md)

</details>



This document provides a comprehensive overview of Vane's internal architecture, design patterns, and how major components interact. It serves as a technical reference for developers seeking to understand the system's structure and component relationships.

For detailed information about specific architectural subsystems, refer to:
- [System Overview](#3.1) - Three-tier architecture and component interactions
- [Search and Chat Pipeline](#3.2) - Classification, research, and answer generation phases
- [Model Provider System](#3.3) - Model registry and provider abstraction
- [Data Persistence](#3.4) - State management across client, server, and storage layers
- [Session Management](#3.5) - Real-time event streaming and block updates

## Architectural Overview

Vane is a Next.js-based application that implements a three-tier architecture combining web frontend, API layer, and backend search/AI logic. The system orchestrates multiple external services (LLM providers, search engines, embedding models) through a unified interface while maintaining conversation state and streaming real-time updates to clients.

The architecture emphasizes:
- **Separation of concerns** through layered design
- **Provider abstraction** via registry and factory patterns
- **Real-time communication** using Server-Sent Events (SSE) via `SessionManager` [src/lib/session.ts:11-103]()
- **Parallel execution** for research and widget gathering [docs/architecture/WORKING.md:13-17]()
- **Pluggable components** for models, research actions, and widgets

**Sources:** [docs/architecture/README.md:1-38](), [docs/architecture/WORKING.md:1-72]()

## Core Architecture Layers

```mermaid
graph TB
    subgraph "Layer 1: Client (Browser)"
        UI["React Components<br/>(src/components)"]
        AppRoutes["Next.js App Routes<br/>(src/app)"]
        ChatHook["useChat Hook<br/>(src/components/chat.tsx)"]
        LocalStore["localStorage<br/>(preferences, model selections)"]
    end
    
    subgraph "Layer 2: API (Next.js Route Handlers)"
        ChatAPI["POST /api/chat<br/>(src/app/api/chat/route.ts)"]
        SearchAPI["POST /api/search<br/>(src/app/api/search/route.ts)"]
        ConfigAPI["GET/POST /api/config<br/>(src/app/api/config)"]
        ProvidersAPI["/api/providers/*<br/>(src/app/api/providers)"]
        MediaAPI["/api/images, /api/videos<br/>(src/app/api/images, videos)"]
        UploadsAPI["POST /api/uploads<br/>(src/app/api/uploads)"]
    end
    
    subgraph "Layer 3: Backend Logic (src/lib)"
        SearchAgentMain["SearchAgent<br/>(src/lib/agents/search/index.ts)"]
        ClassifierModule["Classifier<br/>(src/lib/agents/search/classifier.ts)"]
        ResearcherModule["Researcher<br/>(src/lib/agents/search/researcher)"]
        WidgetsModule["Widgets<br/>(src/lib/agents/search/widgets)"]
        WriterModule["Writer<br/>(src/lib/agents/search/writer.ts)"]
        
        ModelRegistryClass["ModelRegistry<br/>(src/lib/models/registry.ts)"]
        ConfigManagerClass["ConfigManager<br/>(src/lib/config.ts)"]
        SessionManagerClass["SessionManager<br/>(src/lib/session.ts)"]
        DBModule["Database<br/>(src/lib/db)"]
    end
    
    subgraph "Layer 4: Data & External"
        SQLiteDB["SQLite Database<br/>(data/db.sqlite)"]
        ConfigJSON["config.json<br/>(data/config.json)"]
        UploadsDir["Uploads Directory<br/>(uploads/)"]
        
        SearXNGService["SearXNG<br/>(src/lib/searxng.ts)"]
        LLMProviders["LLM Providers<br/>(src/lib/models/providers)"]
        EmbeddingProviders["Embedding Models<br/>(src/lib/models/providers)"]
    end
    
    UI --> ChatHook
    ChatHook --> ChatAPI
    ChatHook --> LocalStore
    AppRoutes --> ConfigAPI
    AppRoutes --> ProvidersAPI
    AppRoutes --> MediaAPI
    AppRoutes --> UploadsAPI
    
    ChatAPI --> SearchAgentMain
    SearchAPI --> SearchAgentMain
    
    SearchAgentMain --> ClassifierModule
    SearchAgentMain --> ResearcherModule
    SearchAgentMain --> WidgetsModule
    SearchAgentMain --> WriterModule
    SearchAgentMain --> SessionManagerClass
    
    ClassifierModule --> ModelRegistryClass
    WriterModule --> ModelRegistryClass
    ResearcherModule --> SearXNGService
    
    ConfigAPI --> ConfigManagerClass
    ProvidersAPI --> ConfigManagerClass
    
    ModelRegistryClass --> LLMProviders
    ModelRegistryClass --> EmbeddingProviders
    
    UploadsAPI --> EmbeddingProviders
    
    SearchAgentMain --> DBModule
    DBModule --> SQLiteDB
    
    ConfigManagerClass --> ConfigJSON
    
    SessionManagerClass -.SSE Stream.-> ChatAPI
    ChatAPI -.Streaming Response.-> ChatHook
```

**Architecture Diagram: Core Component Relationships**

This diagram maps Vane's four architectural layers to their concrete implementations in the codebase. Each layer has distinct responsibilities and communicates through well-defined interfaces.

**Sources:** [docs/architecture/README.md:1-38](), [docs/architecture/WORKING.md:1-72]()

## Layer Responsibilities

### Layer 1: Client Layer

| Component | Path | Responsibility |
|-----------|------|----------------|
| React Components | `src/components` | Reusable UI elements (MessageBox, Settings, etc.) |
| App Routes | `src/app` | Next.js page routing (/, /c, /discover, /library) |
| useChat Hook | `src/components/chat.tsx` | Centralized chat state management and SSE consumption |
| localStorage | Browser API | Persists user preferences and model selections |

The client layer manages UI state through React Context. The `useChat` hook subscribes to Server-Sent Events from the API layer and maintains the current conversation state, including messages, streaming blocks, and loading states.

**Sources:** [docs/architecture/README.md:9-11]()

### Layer 2: API Layer

| Endpoint | Path | Purpose |
|----------|------|---------|
| POST /api/chat | `src/app/api/chat/route.ts` | Main chat interface with streaming |
| POST /api/search | `src/app/api/search/route.ts` | Programmatic search API |
| /api/config | `src/app/api/config` | System configuration CRUD |
| /api/providers/* | `src/app/api/providers` | Model provider management |
| /api/images, /api/videos | `src/app/api/images`, `src/app/api/videos` | Media search endpoints |
| POST /api/uploads | `src/app/api/uploads` | File upload and processing |

API routes serve as the interface between frontend and backend, delegating business logic to the backend layer while handling HTTP concerns (request parsing, response streaming, error handling).

**Sources:** [docs/architecture/README.md:13-17](), [docs/architecture/WORKING.md:11-12]()

### Layer 3: Backend Logic Layer

| Module | Path | Responsibility |
|--------|------|----------------|
| SearchAgent | `src/lib/agents/search/index.ts` | Orchestrates classification → research → writing pipeline |
| Classifier | `src/lib/agents/search/classifier.ts` | Determines search strategy and query rewriting |
| Researcher | `src/lib/agents/search/researcher` | Executes research actions (web, academic, social, files) |
| Widgets | `src/lib/agents/search/widgets` | Contextual data retrieval (weather, stocks, etc.) |
| Writer | `src/lib/agents/search/writer.ts` | Generates cited answers from context |
| ModelRegistry | `src/lib/models/registry.ts` | Factory for loading chat/embedding models |
| ConfigManager | `src/lib/config.ts` | Configuration persistence and validation |
| SessionManager | `src/lib/session.ts` | Real-time event streaming and block patching |
| Database | `src/lib/db` | SQLite schema and queries |

The backend layer implements the core search and chat logic. The `SearchAgent` orchestrates a three-phase pipeline detailed in [Search and Chat Pipeline](#3.2). The `ModelRegistry` abstracts provider differences (see [Model Provider System](#3.3)).

**Sources:** [docs/architecture/README.md:19-35](), [src/lib/session.ts:11-103]()

### Layer 4: Data & External Services

| Resource | Location | Type |
|----------|----------|------|
| SQLite Database | `data/db.sqlite` | Persistent storage for chats and messages |
| Configuration File | `data/config.json` | System settings and provider credentials |
| Uploads Directory | `uploads/` | User-uploaded files with embeddings |
| SearXNG | External service | Meta-search engine integration |
| LLM Providers | External APIs | OpenAI, Anthropic, Gemini, Groq, Ollama, etc. |
| Embedding Models | External APIs | Semantic search over documents |

External dependencies are abstracted through provider interfaces. SearXNG integration is implemented in `src/lib/searxng.ts`, while model providers reside in `src/lib/models/providers/`.

**Sources:** [docs/architecture/README.md:25-38]()

## Request Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant ChatHook as "useChat Hook"
    participant ChatRoute as "/api/chat"
    participant SearchAgent as "SearchAgent"
    participant SessionMgr as "SessionManager"
    participant Classifier as "Classifier"
    participant Researcher as "Researcher"
    participant Widgets as "Widgets"
    participant Writer as "Writer"
    
    User->>ChatHook: "Send message"
    ChatHook->>ChatRoute: "POST request + history"
    ChatRoute->>SearchAgent: "searchAsync(session, query)"
    
    Note over SearchAgent: "Phase 1: Classification"
    SearchAgent->>Classifier: "classify(query, history)"
    Classifier-->>SearchAgent: "{skipSearch, sources, standaloneQuery}"
    
    par "Parallel Execution"
        SearchAgent->>Researcher: "research(query, classification)"
        Researcher-->>SearchAgent: "searchFindings[]"
    and
        SearchAgent->>Widgets: "executeAll(query)"
        Widgets-->>SearchAgent: "widgetOutputs[]"
    end
    
    SearchAgent->>SessionMgr: "emitBlock(ResearchBlock)"
    SessionMgr-->>ChatHook: "SSE: research progress"
    
    Note over SearchAgent: "Phase 2: Answer Generation"
    SearchAgent->>Writer: "generate(context, history)"
    
    loop "Streaming chunks"
        Writer->>SessionMgr: "updateBlock(TextBlock, patch)"
        SessionMgr-->>ChatHook: "SSE: RFC6902 patch"
        SessionMgr-->>User: "Display chunk"
    end
    
    SearchAgent->>SessionMgr: "emit('end')"
    SessionMgr-->>ChatHook: "SSE: complete"
    ChatHook-->>User: "Final display"
```

**Request Flow Diagram: Chat Message Processing**

This sequence shows how a user message flows through the system from UI to completion, highlighting the three-phase pipeline (classification, parallel research/widgets, answer generation) and real-time streaming via `SessionManager`.

**Sources:** [docs/architecture/WORKING.md:9-58](), [src/lib/session.ts:50-74]()

## Design Patterns

### Registry Pattern

The `ModelRegistry` class implements a registry pattern to manage provider instances and model loading. Each provider extends `BaseModelProvider` and implements standardized methods. The registry loads provider configurations and instantiates them on demand. See [Model Provider System](#3.3) for details.

**Sources:** [docs/architecture/README.md:29-35]()

### Action Registry Pattern

The research system uses an action registry to manage research tools. Each research action (e.g., `web_search`, `scrape_url`) implements a standardized interface. The `ActionRegistry` exposes these tools to the LLM, which decides which actions to invoke based on research needs.

**Sources:** [docs/architecture/WORKING.md:39-44]()

### Event Emitter Pattern

The `SessionManager` class ([src/lib/session.ts:11-103]()) uses Node.js `EventEmitter` [src/lib/session.ts:1]() for real-time streaming:

| Event Type | Purpose | Emitted By |
|------------|---------|------------|
| `data` | Stream message blocks or patches | Writer, Researcher, Widgets |
| `end` | Signal completion | SearchAgent |
| `error` | Report failures | Any component |

The client subscribes via Server-Sent Events, receiving `Block` [src/lib/types.ts:118-123]() updates or RFC6902 patches [src/lib/session.ts:62-74]() as they occur. See [Session Management](#3.5) for details.

**Sources:** [src/lib/session.ts:1-103](), [src/lib/types.ts:118-123]()

## Technology Stack

| Layer | Technologies |
|-------|-------------|
| **Frontend** | Next.js 14 (App Router), React, TypeScript, TailwindCSS |
| **API** | Next.js Route Handlers, Server-Sent Events (SSE) |
| **Backend** | Node.js, TypeScript |
| **Database** | SQLite (via Drizzle ORM) |
| **Search** | SearXNG (meta-search engine) |
| **AI Providers** | OpenAI, Anthropic, Google Gemini, Groq, Ollama, etc. |
| **Persistence** | RFC6902 JSON Patching for real-time block updates |

The application runs as a single Next.js server process that handles both frontend rendering and backend API requests.

**Sources:** [docs/architecture/README.md:1-38](), [src/lib/session.ts:2]()

## Summary

Vane's architecture achieves modularity through clear layering, extensibility through registry patterns, and responsiveness through event-driven streaming. The three-tier design separates UI concerns from business logic, while the provider abstraction allows seamless integration of multiple AI services. Real-time updates via SSE provide immediate feedback during long-running operations, and persistent storage ensures conversation continuity.

For deeper exploration of specific subsystems, refer to the child pages under this Architecture section ([System Overview](#3.1) through [Session Management](#3.5)).

**Sources:** [docs/architecture/README.md:1-38](), [docs/architecture/WORKING.md:1-72]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.assets/manifest.json](.assets/manifest.json)
- [docs/architecture/README.md](docs/architecture/README.md)
- [docs/architecture/WORKING.md](docs/architecture/WORKING.md)
- [next.config.mjs](next.config.mjs)
- [src/app/manifest.ts](src/app/manifest.ts)
- [src/components/Widgets/Calculation.tsx](src/components/Widgets/Calculation.tsx)
- [src/components/Widgets/Renderer.tsx](src/components/Widgets/Renderer.tsx)
- [src/components/Widgets/Stock.tsx](src/components/Widgets/Stock.tsx)
- [src/components/Widgets/Weather.tsx](src/components/Widgets/Weather.tsx)

</details>



## Purpose and Scope

This document describes Vane's three-tier architecture and explains how the major components—client, API layer, and backend logic—interact to deliver an AI-powered search and chat experience. It covers the overall system structure, data flow between layers, and the role of key subsystems.

Vane is built as a Next.js application that combines an AI chat experience with search, utilizing Large Language Models (LLMs) for reasoning and Embedding models for semantic search over user data [docs/architecture/README.md:3-36]().

**Sources:** [docs/architecture/README.md:1-38](), [docs/architecture/WORKING.md:1-72](), [package.json:38-38]()

## Architectural Tiers

Vane implements a three-tier architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "Tier 1: Client Layer"
        UI["React Components<br/>(src/components)"]
        Pages["Next.js Pages<br/>(src/app)"]
        ChatHook["useChat Hook<br/>(src/components/Chat.tsx)"]
    end
    
    subgraph "Tier 2: API Layer"
        ChatRoute["POST /api/chat<br/>(src/app/api/chat/route.ts)"]
        SearchRoute["POST /api/search<br/>(src/app/api/search/route.ts)"]
        ConfigRoute["GET/POST /api/config<br/>(src/app/api/config/route.ts)"]
        ProvidersRoute["GET /api/providers<br/>(src/app/api/providers/route.ts)"]
        UploadsRoute["POST /api/uploads<br/>(src/app/api/uploads/route.ts)"]
        ImagesRoute["POST /api/images<br/>(src/app/api/images/route.ts)"]
        VideosRoute["POST /api/videos<br/>(src/app/api/videos/route.ts)"]
    end
    
    subgraph "Tier 3: Backend Logic Layer"
        SearchAgent["SearchAgent<br/>(src/lib/agents/search/index.ts)"]
        Classifier["classify<br/>(src/lib/agents/search/classifier.ts)"]
        Researcher["Researcher<br/>(src/lib/agents/search/researcher)"]
        WidgetExecutor["WidgetExecutor<br/>(src/lib/agents/search/widgets/index.ts)"]
        Writer["Writer<br/>(src/lib/agents/search/writer.ts)"]
        ModelRegistry["ModelRegistry<br/>(src/lib/models/registry.ts)"]
        SessionManager["SessionManager<br/>(src/lib/session.ts)"]
    end
    
    subgraph "Data Layer"
        SQLite[("db.sqlite<br/>(chats, messages)")]
        ConfigJSON["config.json"]
        UploadsDir["uploads/"]
    end
    
    subgraph "External Services"
        SearXNG["SearXNG Instance"]
        LLMProviders["LLM APIs<br/>(OpenAI, Anthropic, etc.)"]
    end
    
    UI --> ChatHook
    ChatHook --> ChatRoute
    ChatHook --> SearchRoute
    
    ChatRoute --> SearchAgent
    SearchRoute --> SearchAgent
    ImagesRoute --> SearchAgent
    VideosRoute --> SearchAgent
    
    SearchAgent --> Classifier
    SearchAgent --> Researcher
    SearchAgent --> WidgetExecutor
    SearchAgent --> Writer
    SearchAgent --> SessionManager
    
    Researcher --> SearXNG
    ModelRegistry --> LLMProviders
```

**Architecture Overview**

The system is divided into distinct tiers. The client layer handles presentation and streaming consumption. The API layer exposes HTTP endpoints and manages request validation. The backend logic layer orchestrates AI operations, search, and data processing. The data layer provides persistence via SQLite and local files [docs/architecture/README.md:7-38]().

**Sources:** [docs/architecture/README.md:7-38](), [docs/architecture/WORKING.md:9-72](), [src/lib/session.ts:11-103]()

## Tier 1: Client Layer

The client layer runs in the browser and is built with React and Next.js [next.config.mjs:4-5]().

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `useChat` Hook | `src/components/Chat.tsx` | State management for chat sessions and streaming consumption. |
| React Components | `src/components/` | Reusable UI elements like `MessageBox` and `Settings`. |
| Pages | `src/app/` | Next.js route pages defining the application structure. |
| Widgets | `src/components/Widgets/` | Client-side rendering for dynamic content like `Weather`, `Stock`, and `Calculation` [src/components/Widgets/Renderer.tsx:1-76](). |

### State Management Flow

The UI uses a streaming model. When a user sends a message, the client initiates a request to the API. The response is processed as a stream of blocks (text, sources, research, widgets) [src/lib/types.ts:118-123]().

**Sources:** [docs/architecture/README.md:9-11](), [src/lib/types.ts:39-123](), [src/components/Widgets/Renderer.tsx:1-76](), [src/components/Widgets/Weather.tsx:1-162](), [src/components/Widgets/Stock.tsx:1-211](), [src/components/Widgets/Calculation.tsx:1-46]()

## Tier 2: API Layer

The API layer consists of Next.js route handlers located in `src/app/api/`.

### Core API Routes

| Route | Method | Purpose |
|-------|--------|---------|
| `/api/chat` | POST | Main chat endpoint providing SSE streaming for the UI [docs/architecture/README.md:15-15](). |
| `/api/search` | POST | Programmatic search API returning answers and sources [docs/architecture/WORKING.md:61-65](). |
| `/api/config` | GET, POST | System configuration and settings management. |
| `/api/providers` | GET | Lists available model providers and keys [docs/architecture/README.md:17-17](). |
| `/api/images` | POST | Focused image search using chat model query generation [docs/architecture/WORKING.md:70-72](). |
| `/api/videos` | POST | Focused video search using chat model query generation [docs/architecture/WORKING.md:70-72](). |

**Sources:** [docs/architecture/README.md:13-17](), [docs/architecture/WORKING.md:61-72]()

## Tier 3: Backend Logic Layer

The backend logic layer contains the orchestration agents and model abstractions.

### Search Orchestration

The `SearchAgent` orchestrates the flow through three main phases [docs/architecture/WORKING.md:13-18]():

1.  **Classification**: Decides if research is needed and identifies relevant widgets [docs/architecture/WORKING.md:21-28]().
2.  **Research & Widgets**: Runs `Researcher` (web/file lookup) and `WidgetExecutor` (weather, stocks, etc.) in parallel [docs/architecture/WORKING.md:29-44]().
3.  **Answer Generation**: The `Writer` generates the final response with citations [docs/architecture/WORKING.md:45-58]().

### Session and Event Management

The `SessionManager` (`src/lib/session.ts`) is critical for real-time communication. It uses an `EventEmitter` to handle the pub/sub model for block updates [src/lib/session.ts:1-16]().

- **Blocks**: Data is encapsulated in `Block` types (e.g., `TextBlock`, `ResearchBlock`) [src/lib/session.ts:50-56]().
- **Patching**: Updates to blocks (like streaming text) use RFC6902 JSON patching via `applyPatch` [src/lib/session.ts:62-74]().
- **TTL**: Sessions have a 30-minute Time-To-Live (TTL) before cleanup [src/lib/session.ts:17-25]().

```mermaid
sequenceDiagram
    participant Agent as SearchAgent
    participant SM as SessionManager
    participant Route as /api/chat
    participant Client as Browser
    
    Agent->>SM: emitBlock(newBlock)
    SM->>SM: Store block in Map
    SM->>Route: emit('data', block)
    Route->>Client: SSE Event (block)
    
    loop Streaming Text
        Agent->>SM: updateBlock(id, patch)
        SM->>SM: applyPatch(block, patch)
        SM->>Route: emit('data', update)
        Route->>Client: SSE Event (patch)
    end
```

**Sources:** [src/lib/session.ts:11-103](), [src/lib/types.ts:118-123](), [docs/architecture/WORKING.md:13-18]()

## Data Layer

Vane persists state and configuration using local storage and a relational database.

### Persistence Systems

| Storage | Location | Content |
|---------|----------|---------|
| SQLite DB | `data/db.sqlite` | Stores chat history and message blocks [docs/architecture/README.md:37-38](). |
| Config | `data/config.json` | Stores provider API keys and model preferences. |
| Uploads | `data/uploads/` | Stores user-uploaded documents for RAG. |

### Data Flow: Query to Response

```mermaid
graph TD
    UserQuery["User Query"] --> Classify["Classifier<br/>(decide tools/research)"]
    Classify --> Parallel["Parallel Execution"]
    
    subgraph Parallel
        Researcher["Researcher<br/>(SearXNG / Scraper)"]
        Widgets["WidgetExecutor<br/>(Weather / Stocks / Calculation)"]
    end
    
    Researcher --> Context["Context Assembly<br/>(XML tags)"]
    Widgets --> Context
    
    Context --> Writer["Writer<br/>(LLM Generation)"]
    Writer --> Stream["SessionManager<br/>(SSE Stream)"]
    Stream --> DB["SQLite<br/>(Message Persistence)"]
```

**Sources:** [docs/architecture/README.md:37-38](), [docs/architecture/WORKING.md:9-58](), [src/lib/session.ts:45-56]()

## Component Interaction Patterns

### Model Abstraction
The system uses a provider plugin pattern. The `ModelRegistry` abstracts different LLM providers (OpenAI, Anthropic, Ollama, etc.) through common interfaces like `BaseLLM` and `BaseEmbedding` [docs/architecture/README.md:29-36]().

### History Formatting
Before generating responses, chat history is processed using `formatChatHistoryAsString` to convert the `ChatTurnMessage[]` array into a flat string format suitable for LLM prompts [src/lib/utils/formatHistory.ts:3-10]().

### Semantic Search
For uploaded files, Vane uses embedding models and a cosine similarity calculation implemented in `computeSimilarity` to find relevant document chunks [src/lib/utils/computeSimilarity.ts:1-22]().

**Sources:** [src/lib/utils/formatHistory.ts:1-12](), [src/lib/utils/computeSimilarity.ts:1-22](), [docs/architecture/README.md:29-36]()

---

# Page: Search and Chat Pipeline

# Search and Chat Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/api/chat/route.ts](src/app/api/chat/route.ts)
- [src/lib/agents/search/classifier.ts](src/lib/agents/search/classifier.ts)
- [src/lib/agents/search/index.ts](src/lib/agents/search/index.ts)
- [src/lib/agents/search/researcher/actions/registry.ts](src/lib/agents/search/researcher/actions/registry.ts)
- [src/lib/agents/search/researcher/index.ts](src/lib/agents/search/researcher/index.ts)
- [src/lib/agents/search/types.ts](src/lib/agents/search/types.ts)
- [src/lib/prompts/search/classifier.ts](src/lib/prompts/search/classifier.ts)
- [src/lib/prompts/search/writer.ts](src/lib/prompts/search/writer.ts)

</details>



## Purpose and Scope

This document describes the three-phase pipeline that processes user queries in Vane: classification, research/widgets, and answer generation. It covers the orchestration logic, agentic research system, and streaming response mechanism.

For overall system architecture, see [System Overview](#3.1). For model abstraction details, see [Model Provider System](#3.3). For session management and real-time streaming, see [Session Management](#3.5). For implementation of specific research tools, see [Researcher and Research Actions](#6.2).

## Overview

When a user sends a message through the chat interface, the request flows through `/api/chat` to the `SearchAgent`, which orchestrates a three-phase pipeline:

1.  **Classification**: Analyze the query to determine search strategy, extract a standalone question, and identify which widgets to show.
2.  **Research & Widgets** (parallel): Gather information from external sources and execute contextual widgets.
3.  **Answer Generation**: Stream a comprehensive response with inline citations.

The pipeline supports three optimization modes (`speed`, `balanced`, `quality`) that control iteration limits, prompt strategies, and research depth.

Sources: [src/app/api/chat/route.ts:1-254](), [src/lib/agents/search/index.ts:1-192]()

## Pipeline Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        ChatAPI["POST /api/chat<br/>route.ts"]
        Validation["Request Validation<br/>bodySchema"]
    end
    
    subgraph "SearchAgent Orchestration"
        SearchAgent["SearchAgent.searchAsync()<br/>src/lib/agents/search/index.ts:14"]
        DBInit["Initialize Message Record<br/>messages table"]
    end
    
    subgraph "Phase 1: Classification"
        Classifier["classify()<br/>classifier.ts:37"]
        ClassOutput["ClassifierOutput<br/>{skipSearch, standaloneFollowUp, widgets}"]
    end
    
    subgraph "Phase 2: Parallel Execution"
        ResearchPromise["Researcher.research()<br/>researcher/index.ts:10"]
        WidgetPromise["WidgetExecutor.executeAll()<br/>widgets/index.ts"]
    end
    
    subgraph "Phase 3: Answer Generation"
        ContextAssembly["Assemble Context<br/>searchFindings + widgetOutputs"]
        WriterPrompt["getWriterPrompt()<br/>prompts/search/writer.ts:1"]
        StreamAnswer["llm.streamText()<br/>Stream with citations"]
    end
    
    subgraph "Output"
        SessionManager["SessionManager<br/>Real-time event emission"]
        DBUpdate["Update Message Status<br/>responseBlocks[]"]
    end
    
    ChatAPI --> Validation
    Validation --> SearchAgent
    SearchAgent --> DBInit
    DBInit --> Classifier
    Classifier --> ClassOutput
    ClassOutput --> ResearchPromise
    ClassOutput --> WidgetPromise
    ResearchPromise --> ContextAssembly
    WidgetPromise --> ContextAssembly
    ContextAssembly --> WriterPrompt
    WriterPrompt --> StreamAnswer
    StreamAnswer --> SessionManager
    StreamAnswer --> DBUpdate
    
    SessionManager -.SSE Stream.-> ChatAPI
```

**Pipeline Entry and Orchestration**

The pipeline begins at the `POST` handler in [src/app/api/chat/route.ts:103-254](), which validates the request body using `bodySchema` and loads models via `ModelRegistry`. It creates a `SessionManager` instance for real-time event streaming and invokes `SearchAgent.searchAsync()`.

Sources: [src/app/api/chat/route.ts:103-254](), [src/lib/agents/search/index.ts:14-192]()

## Phase 1: Classification

```mermaid
sequenceDiagram
    participant Agent as "SearchAgent"
    participant Classifier as "classify()<br/>classifier.ts"
    participant LLM as "BaseLLM"
    
    Agent->>Agent: "Load message from DB<br/>or initialize new"
    Agent->>Classifier: "classify(query, history, sources, llm)"
    Classifier->>LLM: "Analyze query intent<br/>System prompt + query"
    LLM-->>Classifier: "Classification JSON"
    Classifier->>Classifier: "Parse classification<br/>Extract flags"
    Classifier-->>Agent: "ClassifierOutput"
    
    Note over Agent: "Classification fields:<br/>skipSearch, personalSearch,<br/>academicSearch, discussionSearch,<br/>showWeatherWidget, showStockWidget,<br/>showCalculationWidget,<br/>standaloneFollowUp"
```

**Classification Logic**

The `classify()` function analyzes the query against chat history to determine the search strategy. It returns a `ClassifierOutput` object defined in [src/lib/agents/search/types.ts:52-63]():

| Field | Type | Description |
|-------|------|-------------|
| `classification.skipSearch` | `boolean` | If `true`, skip research phase entirely (e.g., for greetings) [src/lib/prompts/search/classifier.ts:9-14]() |
| `classification.personalSearch` | `boolean` | Search user-uploaded files [src/lib/prompts/search/classifier.ts:15-18]() |
| `classification.academicSearch` | `boolean` | Enable academic/paper search [src/lib/prompts/search/classifier.ts:19-21]() |
| `classification.discussionSearch` | `boolean` | Enable social/Reddit search [src/lib/prompts/search/classifier.ts:22-25]() |
| `classification.showWeatherWidget` | `boolean` | Display weather information [src/lib/prompts/search/classifier.ts:26-29]() |
| `classification.showStockWidget` | `boolean` | Display stock data [src/lib/prompts/search/classifier.ts:30-33]() |
| `classification.showCalculationWidget` | `boolean` | Perform calculations [src/lib/prompts/search/classifier.ts:34-37]() |
| `standaloneFollowUp` | `string` | Rewritten query without conversational context [src/lib/prompts/search/classifier.ts:41-47]() |

**Conditional Research Execution**

In [src/lib/agents/search/index.ts:83-91](), the `SearchAgent` checks `classification.classification.skipSearch`. If `false`, it instantiates a `Researcher` and calls `researcher.research()`. If `true`, the research phase is skipped entirely.

Sources: [src/lib/agents/search/index.ts:55-91](), [src/lib/agents/search/classifier.ts:37-53](), [src/lib/prompts/search/classifier.ts:1-64]()

## Phase 2: Research and Widgets

### Parallel Execution

The research and widget phases execute concurrently using `Promise.all()` in [src/lib/agents/search/index.ts:93-96]().

```mermaid
graph LR
    subgraph "Parallel Promises"
        WidgetPromise["widgetPromise<br/>WidgetExecutor.executeAll()"]
        SearchPromise["searchPromise<br/>Researcher.research()"]
    end
    
    subgraph "Widget System"
        WeatherWidget["Weather Widget"]
        StockWidget["Stock Widget"]
        CalcWidget["Calculation Widget"]
    end
    
    subgraph "Research System"
        ActionRegistry["ActionRegistry<br/>registry.ts:11"]
        WebSearch["web_search"]
        AcademicSearch["academic_search"]
        SocialSearch["social_search"]
        UploadsSearch["uploads_search"]
        ScrapeURL["scrape_url"]
        Reasoning["__reasoning_preamble"]
        Done["done"]
    end
    
    WidgetPromise --> WeatherWidget
    WidgetPromise --> StockWidget
    WidgetPromise --> CalcWidget
    
    SearchPromise --> ActionRegistry
    ActionRegistry --> WebSearch
    ActionRegistry --> AcademicSearch
    ActionRegistry --> SocialSearch
    ActionRegistry --> UploadsSearch
    ActionRegistry --> ScrapeURL
    ActionRegistry --> Reasoning
    ActionRegistry --> Done
```

**Widget Outputs**

Each widget returns a `WidgetOutput` [src/lib/agents/search/types.ts:39-43]() containing textual context for the LLM and structured data for the UI. Widgets emit blocks to the `SessionManager` in [src/lib/agents/search/index.ts:68-77]().

Sources: [src/lib/agents/search/index.ts:62-96](), [src/lib/agents/search/types.ts:39-43]()

### Research System Architecture

```mermaid
graph TB
    subgraph "Researcher Class"
        Research["Researcher.research()<br/>src/lib/agents/search/researcher/index.ts:10"]
        IterationLoop["Iteration Loop<br/>maxIteration based on mode"]
        ToolSelection["LLM Tool Selection<br/>llm.streamText() with tools"]
    end
    
    subgraph "ActionRegistry"
        Registry["ActionRegistry<br/>src/lib/agents/search/researcher/actions/registry.ts"]
        GetTools["getAvailableActionTools()<br/>Filter by enabled()"]
        Execute["executeAll()<br/>Parallel execution"]
    end
    
    subgraph "Research Actions"
        WebAction["web_search"]
        AcademicAction["academic_search"]
        SocialAction["social_search"]
        UploadsAction["uploads_search"]
        ScrapeAction["scrape_url"]
        PlanAction["__reasoning_preamble"]
        DoneAction["done"]
    end
    
    Research --> IterationLoop
    IterationLoop --> ToolSelection
    ToolSelection --> Registry
    Registry --> GetTools
    GetTools --> WebAction
    GetTools --> AcademicAction
    GetTools --> SocialAction
    GetTools --> UploadsAction
    GetTools --> ScrapeAction
    GetTools --> PlanAction
    GetTools --> DoneAction
    
    ToolSelection --> Execute
    Execute --> WebAction
    Execute --> ScrapeAction
    Execute --> UploadsAction
```

**Agentic Research Loop**

The `Researcher` class [src/lib/agents/search/researcher/index.ts:9-223]() implements an agentic loop where the LLM decides which tools to invoke. The iteration limit is controlled by the optimization mode:

| Mode | `maxIteration` | Strategy |
|------|----------------|----------|
| `speed` | 2 | Single tool call, targeted queries [src/lib/agents/search/researcher/index.ts:16-17]() |
| `balanced` | 6 | 2-3 information calls + reasoning [src/lib/agents/search/researcher/index.ts:18-19]() |
| `quality` | 25 | Deep research, multiple angles [src/lib/agents/search/researcher/index.ts:20]() |

**Tool Selection and Execution**

On each iteration [src/lib/agents/search/researcher/index.ts:59-183]():
1.  **Get Available Tools**: `ActionRegistry.getAvailableActionTools()` filters actions by calling their `enabled()` predicate [src/lib/agents/search/researcher/actions/registry.ts:33-46]().
2.  **Stream LLM Response**: Call `llm.streamText()` with mode-specific prompt and available tools [src/lib/agents/search/researcher/index.ts:68-77]().
3.  **Execute Actions**: `ActionRegistry.executeAll()` runs tool calls in parallel [src/lib/agents/search/researcher/actions/registry.ts:82-104]().

**Research Block Updates**

The `Researcher` emits a research block [src/lib/agents/search/researcher/index.ts:39-45]() and updates it with `reasoning` substeps derived from the `__reasoning_preamble` tool call arguments [src/lib/agents/search/researcher/index.ts:87-135]().

Sources: [src/lib/agents/search/researcher/index.ts:9-223](), [src/lib/agents/search/researcher/actions/registry.ts:11-107]()

## Phase 3: Answer Generation

**Context Assembly**

After research and widgets complete, the agent assembles the final context [src/lib/agents/search/index.ts:102-120]():
1.  **Search Findings**: Formats `searchResults.searchFindings` as XML `<result>` tags.
2.  **Widget Context**: Formats widget `llmContext` as XML `<result>` tags.
3.  **Combined Context**: Wraps findings in `<search_results>` and `<widgets_result>` blocks with specific instructions for the LLM regarding citations.

**Writer Prompt**

`getWriterPrompt()` [src/lib/prompts/search/writer.ts:1-54]() constructs a system prompt that mandates [number] notation citations for every fact [src/lib/prompts/search/writer.ts:25-27](). In quality mode, it enforces a 2000-word minimum [src/lib/prompts/search/writer.ts:36]() and instructs the LLM to generate very deep, detailed, and comprehensive responses.

**Streaming Response**

The agent calls `llm.streamText()` [src/lib/agents/search/index.ts:128-140]() and iterates over the `answerStream`. It creates a `TextBlock` for the first chunk and updates it for subsequent chunks using JSON Patch operations via `session.updateBlock()` [src/lib/agents/search/index.ts:144-172]().

Sources: [src/lib/agents/search/index.ts:102-189](), [src/lib/prompts/search/writer.ts:1-54]()

## Request Flow and Session Management

```mermaid
sequenceDiagram
    participant Client as "Client (useChat hook)"
    participant API as "POST /api/chat"
    participant Agent as "SearchAgent"
    participant Session as "SessionManager"
    participant DB as "SQLite (messages)"
    
    Client->>API: "POST {message, history, models, mode}"
    API->>API: "Validate bodySchema"
    API->>API: "Load chat + embedding models"
    API->>Session: "SessionManager.createSession()"
    Session-->>API: "session instance"
    
    API->>API: "Setup TransformStream + writer"
    API->>Session: "session.subscribe(callback)"
    
    API->>Agent: "searchAsync(session, input)"
    Note over Agent: "Async - does not block"
    
    loop "Real-time Events"
        Agent->>Session: "emitBlock() / updateBlock()"
        Session->>Session: "emit('data', payload)"
        Session->>API: "callback('data', payload)"
        API->>API: "writer.write(encoded JSON)"
        API-->>Client: "SSE stream chunk"
    end
    
    Agent->>Session: "emit('end', {})"
    Session->>API: "callback('end', {})"
    API->>API: "writer.close()"
    
    Agent->>DB: "UPDATE messages SET responseBlocks"
    API-->>Client: "Stream complete"
```

**Entry Point: POST /api/chat**

The route handler [src/app/api/chat/route.ts:103-254]() manages the SSE lifecycle:
-   **Event Subscription**: Subscribes to session events (`block`, `updateBlock`, `researchComplete`, `messageEnd`) and writes them to the `responseStream` [src/app/api/chat/route.ts:159-211]().
-   **Agent Invocation**: Calls `agent.searchAsync()` without awaiting it, allowing the streaming response to begin immediately [src/app/api/chat/route.ts:213-226]().
-   **Persistence**: Updates the message record status and blocks in the database upon completion [src/lib/agents/search/index.ts:176-188]().

Sources: [src/app/api/chat/route.ts:103-254](), [src/lib/agents/search/index.ts:14-189]()

## Block Types and Lifecycle

Vane uses typed blocks to represent content [src/lib/agents/search/index.ts:144-154]():
-   `text`: Streamed Markdown content.
-   `source`: List of research findings [src/lib/agents/search/researcher/index.ts:210-214]().
-   `research`: Progress steps and reasoning from the agent loop [src/lib/agents/search/researcher/index.ts:39-45]().
-   `widget`: Structured data from external tools [src/lib/agents/search/index.ts:69-77]().

The `Researcher` deduplicates search findings by URL before emitting the `source` block [src/lib/agents/search/researcher/index.ts:185-208]().

Sources: [src/lib/agents/search/index.ts:68-172](), [src/lib/agents/search/researcher/index.ts:39-214]()

---

# Page: Model Provider System

# Model Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/models/base/embedding.ts](src/lib/models/base/embedding.ts)
- [src/lib/models/base/provider.ts](src/lib/models/base/provider.ts)
- [src/lib/models/providers/anthropic/anthropicLLM.ts](src/lib/models/providers/anthropic/anthropicLLM.ts)
- [src/lib/models/providers/anthropic/index.ts](src/lib/models/providers/anthropic/index.ts)
- [src/lib/models/providers/index.ts](src/lib/models/providers/index.ts)
- [src/lib/models/providers/lemonade/index.ts](src/lib/models/providers/lemonade/index.ts)
- [src/lib/models/providers/lemonade/lemonadeEmbedding.ts](src/lib/models/providers/lemonade/lemonadeEmbedding.ts)
- [src/lib/models/providers/lemonade/lemonadeLLM.ts](src/lib/models/providers/lemonade/lemonadeLLM.ts)
- [src/lib/models/providers/ollama/ollamaEmbedding.ts](src/lib/models/providers/ollama/ollamaEmbedding.ts)
- [src/lib/models/providers/openai/openaiEmbedding.ts](src/lib/models/providers/openai/openaiEmbedding.ts)
- [src/lib/models/registry.ts](src/lib/models/registry.ts)
- [src/lib/models/types.ts](src/lib/models/types.ts)

</details>



## Purpose and Scope

The Model Provider System abstracts interaction with multiple AI model providers (OpenAI, Anthropic, Ollama, etc.) behind a unified interface. This system enables Vane to support chat and embedding models from diverse sources without requiring the rest of the codebase to handle provider-specific details. The system consists of three abstraction layers (`BaseModelProvider`, `BaseLLM`, `BaseEmbedding`), concrete provider implementations, and a central `ModelRegistry` that manages provider lifecycle and model loading.

For information about how models are used in the search pipeline, see [Search and Chat Pipeline](#3.2). For details on configuration management, see [Configuration API](#4.3).

## Architecture Overview

The model provider system follows a **factory pattern** with polymorphic provider implementations. The `ModelRegistry` serves as the central factory, creating and managing provider instances based on configuration.

### System Class Diagram

Title: Model Provider Hierarchy and Registry
```mermaid
classDiagram
    class ModelRegistry {
        +activeProviders: ConfigModelProvider[]
        +initializeActiveProviders()
        +loadChatModel(providerId, modelName)
        +loadEmbeddingModel(providerId, modelName)
        +addProvider(type, name, config)
    }

    class BaseModelProvider {
        <<abstract>>
        #id: string
        #name: string
        #config: CONFIG
        +getDefaultModels()*
        +getModelList()*
        +loadChatModel(modelName)*
        +loadEmbeddingModel(modelName)*
    }

    class BaseLLM {
        <<abstract>>
        #config: CONFIG
        +generateText(input)*
        +streamText(input)*
        +generateObject(input)*
    }

    class BaseEmbedding {
        <<abstract>>
        +embedText(texts)*
        +embedChunks(chunks)*
    }

    ModelRegistry o-- BaseModelProvider : manages
    BaseModelProvider ..> BaseLLM : creates
    BaseModelProvider ..> BaseEmbedding : creates
    
    class OpenAILLM {
        +openAIClient: OpenAI
    }
    class OllamaLLM {
        +ollamaClient: Ollama
    }

    BaseLLM <|-- OpenAILLM
    BaseLLM <|-- OllamaLLM
    OpenAILLM <|-- AnthropicLLM
    OpenAILLM <|-- LemonadeLLM
```
Sources: [src/lib/models/registry.ts:8-11](), [src/lib/models/base/provider.ts:6-26](), [src/lib/models/providers/index.ts:12-21]()

## Core Abstractions

### BaseModelProvider

`BaseModelProvider<CONFIG>` is the abstract base class that all provider implementations must extend. It defines the contract for provider behavior.

**Key Methods**:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `getDefaultModels()` | `Promise<ModelList>` | Fetch models available from the provider's API |
| `getModelList()` | `Promise<ModelList>` | Merge default models with user-configured models |
| `loadChatModel(modelName)` | `Promise<BaseLLM<any>>` | Instantiate a chat model by name |
| `loadEmbeddingModel(modelName)` | `Promise<BaseEmbedding<any>>` | Instantiate an embedding model by name |

**Static Methods**:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `parseAndValidate(raw)` | `CONFIG` | Validate and parse raw configuration |
| `getProviderConfigFields()` | `UIConfigField[]` | Return UI schema for provider configuration |
| `getProviderMetadata()` | `ProviderMetadata` | Return provider name and key |

The generic `CONFIG` type parameter allows each provider to define its own configuration schema (e.g., `OpenAIConfig` requires `apiKey`, while `OllamaConfig` requires `baseURL`).
Sources: [src/lib/models/base/provider.ts:6-26](), [src/lib/models/providers/lemonade/index.ts:10-13]()

### BaseLLM

`BaseLLM<CONFIG>` abstracts large language model interactions. All provider-specific LLM implementations extend this class.

**Key Methods**:

| Method | Input | Output | Purpose |
|--------|-------|--------|---------|
| `generateText` | `GenerateTextInput` | `Promise<GenerateTextOutput>` | Generate text completion (non-streaming) |
| `streamText` | `GenerateTextInput` | `AsyncGenerator<StreamTextOutput>` | Stream text completion |
| `generateObject` | `GenerateObjectInput` | `Promise<T>` | Generate structured JSON object |
| `streamObject` | `GenerateObjectInput` | `AsyncGenerator<T>` | Stream structured JSON object |

The `GenerateTextInput` type includes messages, optional tools (for function calling), and generation options (temperature, maxTokens, etc.). This unified interface allows the rest of the codebase to use any LLM provider interchangeably.
Sources: [src/lib/models/types.ts:52-56]()

### BaseEmbedding

`BaseEmbedding<CONFIG>` abstracts embedding model interactions for semantic search.

**Key Methods**:

| Method | Input | Output | Purpose |
|--------|-------|--------|---------|
| `embedText` | `string[]` | `Promise<number[][]>` | Generate embeddings for raw text |
| `embedChunks` | `Chunk[]` | `Promise<number[][]>` | Generate embeddings for document chunks |
Sources: [src/lib/models/base/embedding.ts:1-9]()

## ModelRegistry

`ModelRegistry` is the central component that manages the lifecycle of all model providers. It is instantiated once at application startup and maintains a list of active provider instances.

### Provider Management Flow

Title: ModelRegistry Data Flow
```mermaid
flowchart TD
    subgraph "Registry State"
        ActiveProviders["activeProviders[]"]
    end

    subgraph "Lifecycle Methods"
        Init["initializeActiveProviders()"]
        Add["addProvider()"]
        Update["updateProvider()"]
        Remove["removeProvider()"]
    end

    subgraph "Model Loading"
        LoadChat["loadChatModel(providerId, modelName)"]
        LoadEmbed["loadEmbeddingModel(providerId, modelName)"]
    end

    Init -->|Fetch Config| ConfigSrv["getConfiguredModelProviders()"]
    ConfigSrv -->|Create Instances| ActiveProviders
    Add -->|Save to Disk| ConfigMgr["configManager.addModelProvider()"]
    ConfigMgr -->|Push to State| ActiveProviders
    LoadChat -->|Lookup| ActiveProviders
    LoadEmbed -->|Lookup| ActiveProviders
```

**Initialization Flow**:

1. `ModelRegistry` constructor calls `initializeActiveProviders()` [src/lib/models/registry.ts:14]().
2. Retrieves configured providers from `ConfigManager` via `getConfiguredModelProviders()` [src/lib/models/registry.ts:18]().
3. For each configured provider:
   - Looks up provider constructor in `providers` registry [src/lib/models/registry.ts:22]().
   - Calls `createProviderInstance()` to validate config and instantiate provider [src/lib/models/registry.ts:27]().
   - Adds to `activeProviders` array [src/lib/models/registry.ts:25-28]().
4. Logs errors for providers that fail initialization [src/lib/models/registry.ts:30-33]().

**Model Loading Process**:

When `loadChatModel(providerId, modelName)` is called:

1. Finds provider by `providerId` in `activeProviders` [src/lib/models/registry.ts:75]().
2. Throws error if provider not found [src/lib/models/registry.ts:77]().
3. Delegates to provider's `loadChatModel(modelName)` method [src/lib/models/registry.ts:79]().
4. Returns configured `BaseLLM` instance [src/lib/models/registry.ts:81]().
Sources: [src/lib/models/registry.ts:8-221]()

## Supported Providers

The system includes eight provider implementations, registered in the `providers` object [src/lib/models/providers/index.ts:12-21]():

| Provider | Config Requirements | Chat Support | Embedding Support | Notes |
|----------|---------------------|--------------|-------------------|-------|
| **openai** | `apiKey`, optional `baseURL` | ✓ | ✓ | Default base URL: `https://api.openai.com/v1` |
| **ollama** | `baseURL` | ✓ | ✓ | Local models, default: `http://localhost:11434` |
| **anthropic** | `apiKey` | ✓ | ✗ | Extends `OpenAILLM` [src/lib/models/providers/anthropic/anthropicLLM.ts:3]() |
| **gemini** | `apiKey` | ✓ | ✓ | Google AI SDK |
| **groq** | `apiKey` | ✓ | ✗ | High-speed inference |
| **lemonade** | `baseURL`, `apiKey` | ✓ | ✓ | Extends `OpenAILLM` [src/lib/models/providers/lemonade/lemonadeLLM.ts:3]() |
| **transformers** | N/A | ✓ | ✓ | Local browser-based inference |
| **lmstudio** | `baseURL` | ✓ | ✓ | LM Studio local server |

### Provider Inheritance

Some providers leverage OpenAI's interface compatibility:

- `AnthropicLLM` extends `OpenAILLM` [src/lib/models/providers/anthropic/anthropicLLM.ts:3]().
- `LemonadeLLM` extends `OpenAILLM` [src/lib/models/providers/lemonade/lemonadeLLM.ts:3]().
- `LemonadeEmbedding` extends `OpenAIEmbedding` [src/lib/models/providers/lemonade/lemonadeEmbedding.ts:3]().
Sources: [src/lib/models/providers/index.ts:12-21](), [src/lib/models/providers/lemonade/index.ts:38-41]()

## Message and Tool Handling

### Message Conversion

Each provider implements message format conversion to its API's format.

**OpenAI**:
- Converts internal `Message` objects to `ChatCompletionMessageParam`.
- Handles `role: 'tool'` by mapping `msg.id` to `tool_call_id`.
- Maps `assistant` tool calls to OpenAI's specific `tool_calls` structure.

**Ollama**:
- Converts to `OllamaMessage` format.
- Maps tool calls to Ollama's `function` structure.

### Tool Schema Conversion

Providers convert Zod schemas to their API's tool format using `z.toJSONSchema()`.

**OpenAI Tool Conversion**:
```typescript
openaiTools.push({
  type: 'function',
  function: {
    name: tool.name,
    description: tool.description,
    parameters: z.toJSONSchema(tool.schema),
  },
});
```

**Ollama Tool Conversion**:
Ollama specifically requires the `.properties` of the JSON schema.
Sources: [src/lib/models/types.ts:40-44]()

## Streaming and Object Generation

### Streaming Text

Both `streamText()` methods return `AsyncGenerator<StreamTextOutput>`.

**OpenAI Streaming**:
- Accumulates tool call chunks in `recievedToolCalls`.
- Uses `partial-json` to parse streaming tool arguments.

**Ollama Streaming**:
- Generates a synthetic tool call ID using `crypto.createHash('sha256')` because Ollama does not natively return IDs.
- Returns reasoning content in `additionalInfo.reasoning` for supported models.

### Object Generation

`generateObject<T>()` enforces structured output:

**OpenAI**:
- Uses OpenAI's native `.parse()` helper.
- Implements `repairJson` as a fallback.

**Ollama**:
- Passes the JSON schema to the `format` parameter in the Ollama API.
- Uses `repairJson` with `extractJson: true` to clean the response.
Sources: [src/lib/models/types.ts:64-69](), [src/lib/models/types.ts:71-75]()

## Provider-Specific Features

### Reasoning Models (Ollama)

Ollama implementation includes a list of `reasoningModels` (e.g., `deepseek-r1`, `qwen3`). When these models are detected:
- The `think` parameter is set to `false` in the request.
- Reasoning content is extracted from `res.message.thinking`.

### Lemonade Model Discovery

The `LemonadeProvider` dynamically fetches models from its base URL [src/lib/models/providers/lemonade/index.ts:43-79](). It filters the response to only include models where `recipe === 'llamacpp'` [src/lib/models/providers/lemonade/index.ts:58]().
Sources: [src/lib/models/providers/lemonade/index.ts:43-79]()

## UI Configuration Integration

The system exposes provider configuration to the UI via `getModelProvidersUIConfigSection()` [src/lib/models/providers/index.ts:23-35](). This function iterates through all registered providers and collects their configuration schemas via `getProviderConfigFields()` [src/lib/models/providers/index.ts:26]().

Example UI fields for Lemonade [src/lib/models/providers/lemonade/index.ts:15-36]():
- `baseURL`: String, required, maps to `LEMONADE_BASE_URL`.
- `apiKey`: Password, optional, maps to `LEMONADE_API_KEY`.
Sources: [src/lib/models/providers/index.ts:23-35](), [src/lib/models/providers/lemonade/index.ts:15-36]()

---

# Page: Data Persistence

# Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [data/.gitignore](data/.gitignore)
- [drizzle/0000_fuzzy_randall.sql](drizzle/0000_fuzzy_randall.sql)
- [drizzle/0002_daffy_wrecker.sql](drizzle/0002_daffy_wrecker.sql)
- [drizzle/meta/0000_snapshot.json](drizzle/meta/0000_snapshot.json)
- [drizzle/meta/0001_snapshot.json](drizzle/meta/0001_snapshot.json)
- [drizzle/meta/_journal.json](drizzle/meta/_journal.json)
- [src/lib/db/migrate.ts](src/lib/db/migrate.ts)
- [src/lib/db/schema.ts](src/lib/db/schema.ts)

</details>



## Purpose and Scope

This document describes how Vane manages state and data persistence across three distinct layers: client-side browser storage, server-side runtime state, and persistent disk storage. This architecture enables real-time interactive chat while maintaining data durability across application restarts.

For information about real-time event streaming and session lifecycle, see [Session Management (3.5)](). For details about the search pipeline that generates the data being persisted, see [Search and Chat Pipeline (3.2)]().

## Overview

Vane employs a multi-tier persistence strategy with three distinct layers:

1.  **Client-side persistence**: User preferences and model selections stored in browser `localStorage`.
2.  **Server-side runtime state**: Active sessions, loaded models, and configuration cache held in memory.
3.  **Persistent disk storage**: SQLite database for chat history, JSON file for system configuration, and directory for uploaded files.

This separation allows fast interactive responses (runtime state) while maintaining data durability (disk storage), with client preferences synchronized independently.

**Persistence Architecture Diagram**

```mermaid
graph TB
    subgraph Browser["Browser Layer"]
        LocalStorage["localStorage<br/>- chatModelKey<br/>- chatModelProviderId<br/>- embeddingModelKey<br/>- embeddingModelProviderId<br/>- systemInstructions"]
        UseChat["useChat Hook<br/>React Context Provider"]
    end
    
    subgraph ServerRuntime["Server Runtime (In-Memory)"]
        SessionManager["SessionManager<br/>- Active chat sessions<br/>- EventEmitter instances<br/>- Block collections<br/>- TTL: 30 minutes"]
        ModelRegistry["ModelRegistry<br/>- Loaded model instances<br/>- Provider cache"]
        ConfigManager["ConfigManager<br/>- Configuration cache"]
    end
    
    subgraph DiskStorage["Persistent Disk Storage"]
        SQLite["SQLite Database<br/>data/db.sqlite"]
        ConfigJSON["config.json<br/>data/config.json"]
        UploadsDir["uploads/<br/>User file storage"]
    end
    
    subgraph DBTables["Database Tables"]
        ChatsTable["chats<br/>- id (TEXT)<br/>- title (TEXT)<br/>- createdAt (TEXT)<br/>- sources (JSON)<br/>- files (JSON)"]
        MessagesTable["messages<br/>- id (INTEGER)<br/>- messageId (TEXT)<br/>- chatId (TEXT)<br/>- backendId (TEXT)<br/>- query (TEXT)<br/>- createdAt (TEXT)<br/>- responseBlocks (JSON)<br/>- status (ENUM)"]
    end
    
    UseChat -->|"Read/Write"| LocalStorage
    UseChat -->|"Subscribe to events"| SessionManager
    UseChat -->|"Load/Save"| MessagesTable
    UseChat -->|"Create/Update"| ChatsTable
    
    ConfigManager -->|"Read/Write"| ConfigJSON
    ModelRegistry -.->|"Read config"| ConfigJSON
    
    SQLite --> ChatsTable
    SQLite --> MessagesTable
    
    SessionManager -.->|"Auto-cleanup after TTL"| SessionManager
```

**Sources**: [src/lib/db/schema.ts:1-38](), [src/lib/db/migrate.ts:5-10](), [drizzle.config.ts:1-10]()

## Client-Side Persistence

The client persists user preferences in browser `localStorage` to maintain selections across page reloads. This storage is managed primarily by the `useChat` hook (found in `src/lib/hooks/useChat.tsx`).

### Model Selection Persistence

When users select models through the UI, the selections are immediately persisted to `localStorage`. This ensures that model preferences persist across browser sessions without requiring server-side storage.

**Sources**: [src/lib/hooks/useChat.tsx:1-847]()

## Server-Side Runtime State

### SessionManager

The `SessionManager` class (found in `src/lib/session.ts`) maintains active chat sessions in memory with an automatic 30-minute time-to-live (TTL). Each session stores:

*   **Blocks**: A `Map<string, Block>` containing all emitted response blocks.
*   **Events**: An array of all events emitted during the session.
*   **EventEmitter**: Node.js `EventEmitter` for real-time updates.

The `SessionManager` uses a global singleton pattern to persist across Next.js hot reloads during development.

### Block Storage and Event Replay

Blocks are updated using JSON Patch (RFC 6902) for efficient incremental updates. When clients reconnect to an ongoing session, they receive all previously emitted events, enabling seamless reconnection if a client temporarily loses connection.

**Sources**: [src/lib/db/schema.ts:3-4](), [src/lib/db/schema.ts:13-15]()

## Persistent Disk Storage

### SQLite Database Schema

Vane uses SQLite with the Drizzle ORM to persist chat history. The database is located at `data/db.sqlite` (configurable via `DATA_DIR` environment variable [src/lib/db/migrate.ts:5-6]()).

#### chats Table

Stores metadata about individual chat conversations.

```typescript
export const chats = sqliteTable('chats', {
  id: text('id').primaryKey(),
  title: text('title').notNull(),
  createdAt: text('createdAt').notNull(),
  sources: text('sources', {
    mode: 'json',
  })
    .$type<SearchSources[]>()
    .default(sql`'[]'`),
  files: text('files', { mode: 'json' })
    .$type<DBFile[]>()
    .default(sql`'[]'`),
});
```

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | TEXT PRIMARY KEY | Unique chat identifier |
| `title` | TEXT NOT NULL | Chat title |
| `createdAt` | TEXT NOT NULL | ISO timestamp of creation |
| `sources` | TEXT (JSON) | Array of enabled search sources |
| `files` | TEXT (JSON) | Array of uploaded file metadata `{name, fileId}` |

**Sources**: [src/lib/db/schema.ts:26-38]()

#### messages Table

Stores individual messages and their structured response data.

```typescript
export const messages = sqliteTable('messages', {
  id: integer('id').primaryKey(),
  messageId: text('messageId').notNull(),
  chatId: text('chatId').notNull(),
  backendId: text('backendId').notNull(),
  query: text('query').notNull(),
  createdAt: text('createdAt').notNull(),
  responseBlocks: text('responseBlocks', { mode: 'json' })
    .$type<Block[]>()
    .default(sql`'[]'`),
  status: text({ enum: ['answering', 'completed', 'error'] }).default(
    'answering',
  ),
});
```

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER PRIMARY KEY | Auto-increment database ID |
| `messageId` | TEXT NOT NULL | Client-side message identifier |
| `chatId` | TEXT NOT NULL | Foreign key to chats table |
| `backendId` | TEXT NOT NULL | Server session identifier |
| `query` | TEXT NOT NULL | User's query text |
| `createdAt` | TEXT NOT NULL | ISO timestamp of message creation |
| `responseBlocks` | TEXT (JSON) | Array of structured Block objects |
| `status` | TEXT (ENUM) | Message status: `answering`, `completed`, or `error` |

**Sources**: [src/lib/db/schema.ts:6-19]()

### Data Directory Layout

Vane organizes its persistent data within a specific directory structure, typically mapped to a volume in Docker.

```mermaid
graph TD
    DataDir["DATA_DIR (default: /home/vane/data)"]
    DataDir --> DB["db.sqlite (SQLite Database)"]
    DataDir --> Config["config.json (System Config)"]
    
    VaneHome["/home/vane"]
    VaneHome --> Uploads["uploads/ (User File Storage)"]
    VaneHome --> Drizzle["drizzle/ (Migration SQL Files)"]
```

**Sources**: [src/lib/db/migrate.ts:5-10](), [Dockerfile:15-35](), [drizzle.config.ts:8]()

## Database Migrations

### Migration System

Vane uses Drizzle for schema management with custom migration logic in `src/lib/db/migrate.ts`. The system is automatically triggered on application startup via the Next.js `instrumentation` hook [src/instrumentation.ts:1-13]().

The migration runner:
1.  Creates a `ran_migrations` table to track applied migrations [src/lib/db/migrate.ts:12-18]().
2.  Reads SQL migration files from the `drizzle/` directory [src/lib/db/migrate.ts:10-11]().
3.  Sanitizes SQL statements by handling `--> statement-breakpoint` markers [src/lib/db/migrate.ts:20-33]().
4.  Applies migrations in order, skipping already-applied ones [src/lib/db/migrate.ts:35-52]().

### Migration History

The system tracks several significant schema evolutions:

| Migration | Tag | Purpose |
| :--- | :--- | :--- |
| `0000` | `fuzzy_randall` | Initial schema creation with `chats` and `messages` [drizzle/0000_fuzzy_randall.sql:1-16]() |
| `0001` | `wise_rockslide` | Migrates messages to `messages_with_sources` format [src/lib/db/migrate.ts:55-116]() |
| `0002` | `daffy_wrecker` | Major restructuring to the current `responseBlocks` and `backendId` format [src/lib/db/migrate.ts:117-270]() |

**Migration 0002 Logic**:
This migration performs a complex data transformation. It creates `chats_new` and `messages_new` tables, iterates through existing records, parses JSON strings, and maps old message types (`user`, `source`, `assistant`) into the unified `responseBlocks` JSON structure [src/lib/db/migrate.ts:158-270]().

**Sources**: [src/lib/db/migrate.ts:1-288](), [drizzle/meta/_journal.json:1-27]()

## Data Flow: Code Entity Space

The following diagram maps high-level persistence concepts to the specific code entities that implement them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Migration["Schema Migration"]
        Storage["Persistent Storage"]
        Schema["Data Models"]
    end

    subgraph "Code Entity Space"
        migrate_ts["src/lib/db/migrate.ts"]
        schema_ts["src/lib/db/schema.ts"]
        db_index["src/lib/db/index.ts"]
        drizzle_config["drizzle.config.ts"]
        instrumentation["src/instrumentation.ts"]
    end

    Migration --- migrate_ts
    Migration --- instrumentation
    Storage --- db_index
    Storage --- drizzle_config
    Schema --- schema_ts

    migrate_ts -->|"Executes"| SQL["drizzle/*.sql"]
    instrumentation -->|"Calls"| migrate_ts
    schema_ts -->|"Defines"| chats_table["chats (sqliteTable)"]
    schema_ts -->|"Defines"| messages_table["messages (sqliteTable)"]
```

**Sources**: [src/lib/db/migrate.ts:1-11](), [src/lib/db/schema.ts:6-26](), [src/instrumentation.ts:1-5](), [drizzle.config.ts:1-10]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/api/reconnect/[id]/route.ts](src/app/api/reconnect/[id]/route.ts)
- [src/lib/session.ts](src/lib/session.ts)
- [src/lib/types.ts](src/lib/types.ts)
- [src/lib/utils/formatHistory.ts](src/lib/utils/formatHistory.ts)

</details>



## Purpose and Scope

The Session Management system provides real-time event streaming and state synchronization between the backend search/chat pipeline and connected clients. The `SessionManager` class acts as an in-memory event bus that manages blocks of structured data (text, sources, research steps, widgets) and streams updates to the frontend via Server-Sent Events (SSE).

This document covers the `SessionManager` implementation, event handling, block management, and integration with the chat pipeline. For information about the overall search pipeline orchestration, see [3.2 Search and Chat Pipeline](). For data persistence to the database, see [3.4 Data Persistence]().

**Sources:** [src/lib/session.ts:1-105]()

---

## SessionManager Architecture

The `SessionManager` class maintains in-memory session state for active chat requests. Each session has a unique ID, stores a collection of blocks, manages an event history, and uses Node.js `EventEmitter` for pub/sub communication.

### Class Structure

```mermaid
classDiagram
    class SessionManager {
        -static sessions: Map~string, SessionManager~
        +readonly id: string
        -blocks: Map~string, Block~
        -events: Array~EventData~
        -emitter: EventEmitter
        -TTL_MS: number
        +constructor(id?: string)
        +static getSession(id: string) SessionManager
        +static getAllSessions() SessionManager[]
        +static createSession() SessionManager
        +emit(event: string, data: any) void
        +emitBlock(block: Block) void
        +getBlock(blockId: string) Block
        +updateBlock(blockId: string, patch: any[]) void
        +getAllBlocks() Block[]
        +subscribe(listener: Function) Function
        +removeAllListeners() void
    }
    
    class EventEmitter {
        +on(event: string, handler: Function)
        +emit(event: string, data: any)
        +off(event: string, handler: Function)
        +removeAllListeners()
    }
    
    class Block {
        <<interface>>
        +id: string
        +type: string
    }
    
    SessionManager --> EventEmitter : uses
    SessionManager --> Block : manages
```
**SessionManager Class Diagram**

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `sessions` | `Map<string, SessionManager>` | Global registry of active sessions [src/lib/session.ts:5]() |
| `id` | `string` | Unique session identifier (UUID) [src/lib/session.ts:20]() |
| `blocks` | `Map<string, Block>` | Stores all blocks emitted during session [src/lib/session.ts:14]() |
| `events` | `Array<{event, data}>` | Event history for late subscribers [src/lib/session.ts:15]() |
| `emitter` | `EventEmitter` | Pub/sub event bus [src/lib/session.ts:16]() |
| `TTL_MS` | `number` | Time-to-live: 30 minutes (1,800,000 ms) [src/lib/session.ts:17]() |

The class uses a static `sessions` Map to maintain a global registry, with hot-reload support in development mode via global variable caching [src/lib/session.ts:5-9]().

**Sources:** [src/lib/session.ts:11-43]()

---

## Session Lifecycle

### Creation and Registration

Sessions are created using the static factory method `SessionManager.createSession()`, which generates a UUID, instantiates the session, registers it in the global map, and sets a TTL-based cleanup timer:

```mermaid
sequenceDiagram
    participant API as "POST /api/chat"
    participant SM as "SessionManager (class)"
    participant S as "session: SessionManager (instance)"
    participant Timer as "setTimeout"
    
    API->>SM: createSession()
    SM->>S: new SessionManager()
    S->>S: id = crypto.randomUUID()
    S->>Timer: setTimeout(cleanup, 30min)
    SM->>SM: sessions.set(id, session)
    SM-->>API: session instance
    
    Note over Timer: After 30 minutes...
    Timer->>SM: sessions.delete(id)
```
**Session Creation Flow**

The 30-minute TTL ensures sessions are automatically cleaned up even if the client disconnects without proper cleanup [src/lib/session.ts:22-24]().

**Sources:** [src/lib/session.ts:35-39]()

### Reconnection Support

Vane supports resuming interrupted streams via the `/api/reconnect/[id]` endpoint. This endpoint retrieves the existing session by ID and re-subscribes to its event stream.

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant API as "POST /api/reconnect/[id]"
    participant SM as "SessionManager.getSession(id)"
    participant S as "Session Instance"
    
    Client->>API: Request with Session ID
    API->>SM: getSession(id)
    SM-->>API: session instance
    API->>S: subscribe(listener)
    S-->>API: Replay historical events
    API-->>Client: Stream events via SSE
```
**Session Reconnection Flow**

**Sources:** [src/app/api/reconnect/[id]/route.ts:3-14](), [src/app/api/reconnect/[id]/route.ts:20-72]()

---

## Event System

The `SessionManager` implements a pub/sub pattern using Node.js `EventEmitter`. It emits three primary event types: `'data'`, `'end'`, and `'error'`.

### Event Types

| Event | Payload | Purpose |
|-------|---------|---------|
| `'data'` | `{type: 'block', block: Block}` | New block emitted [src/lib/session.ts:52-55]() |
| `'data'` | `{type: 'updateBlock', blockId, patch}` | Existing block updated [src/lib/session.ts:68-72]() |
| `'data'` | `{type: 'researchComplete'}` | Research phase completed |
| `'end'` | `{}` | Session processing complete |
| `'error'` | `{data: any}` | Error occurred during processing |

### Event Flow

```mermaid
sequenceDiagram
    participant Agent as "SearchAgent.searchAsync"
    participant Session as "SessionManager"
    participant Emitter as "EventEmitter"
    participant API as "api/chat/route.ts"
    participant Client as "Frontend"
    
    API->>Session: subscribe(listener)
    Session->>API: Replay event history
    API->>Client: Send historical events (SSE)
    
    loop Processing
        Agent->>Session: emitBlock(block)
        Session->>Session: blocks.set(block.id, block)
        Session->>Emitter: emit("data", {type:"block", block})
        Emitter->>API: listener("data", data)
        API->>Client: Send event (SSE)
        
        Agent->>Session: updateBlock(id, patch)
        Session->>Session: applyPatch(block, patch)
        Session->>Emitter: emit("data", {type:"updateBlock"...})
        Emitter->>API: listener("data", data)
        API->>Client: Send update (SSE)
    end
    
    Agent->>Session: emit("end", {})
    Emitter->>API: listener("end", {})
    API->>Client: Close SSE stream
    Session->>Session: removeAllListeners()
```
**Event Streaming Flow**

**Sources:** [src/lib/session.ts:45-74](), [src/lib/session.ts:80-102]()

### Event History and Late Subscribers

The `events` array maintains a complete history of all emitted events. When a client subscribes (including during reconnection), it immediately receives all historical events before listening for new ones. This ensures clients don't miss events if they subscribe mid-processing [src/lib/session.ts:92-95]().

**Sources:** [src/lib/session.ts:80-102](), [src/lib/session.ts:15]()

---

## Block Management

Blocks are typed data structures representing different kinds of content in a chat response. The `SessionManager` stores blocks in a `Map<string, Block>` and provides methods for creation, retrieval, and updates.

### Block Types

The system supports multiple block types defined in `src/lib/types.ts`:

| Block Type | Data Structure | Purpose |
|------------|----------------|---------|
| `TextBlock` | `{id, type: 'text', data: string}` | Streaming answer text [src/lib/types.ts:39-43]() |
| `SourceBlock` | `{id, type: 'source', data: Chunk[]}` | Search result sources [src/lib/types.ts:45-49]() |
| `SuggestionBlock` | `{id, type: 'suggestion', data: string[]}` | Follow-up suggestions [src/lib/types.ts:51-55]() |
| `WidgetBlock` | `{id, type: 'widget', data: {widgetType, params}}` | Weather, news, etc. [src/lib/types.ts:57-64]() |
| `ResearchBlock` | `{id, type: 'research', data: {subSteps}}` | Research progress steps [src/lib/types.ts:110-116]() |

**Sources:** [src/lib/types.ts:39-123]()

### Block Updates with RFC 6902 JSON Patch

Existing blocks are updated using RFC 6902 JSON Patch operations via `updateBlock()`. This allows efficient partial updates, such as appending text to an existing response block, without re-transmitting the entire content [src/lib/session.ts:62-74]().

Example patch operation for replacing text in the `SearchAgent`:
```typescript
// From src/lib/agents/search/index.ts:164-170
session.updateBlock(block.id, [
  {
    op: 'replace',
    path: '/data',
    value: block.data,
  },
]);
```

**Sources:** [src/lib/session.ts:62-74](), [src/lib/session.ts:2]()

---

## Integration with Chat API

The chat API route (`POST /api/chat`) bridges the `SessionManager` with the client via Server-Sent Events (SSE).

### SSE Stream Setup

```mermaid
graph TD
    A[Client Request: POST /api/chat] --> B{api/chat/route.ts}
    B --> C[SessionManager.createSession()]
    B --> D[TransformStream]
    D --> E[responseStream.writable.getWriter()]
    C --> F[session.subscribe(listener)]
    F --> G[writer.write(encodedData)]
    B --> H[agent.searchAsync(session, input)]
    D --> I[Response(responseStream.readable, SSE headers)]
    I --> J[Client SSE connection]
```
**Chat API SSE Stream Setup**

**Sources:** [src/app/api/reconnect/[id]/route.ts:16-85]()

### Abort Signal Handling

The API route listens for client disconnections (e.g., user closing the tab) to clean up resources immediately:

```typescript
// From src/app/api/reconnect/[id]/route.ts:74-77
req.signal.addEventListener('abort', () => {
  disconnect();
  writer.close();
});
```

**Sources:** [src/app/api/reconnect/[id]/route.ts:74-77]()

---

## Persistence and Database Synchronization

While `SessionManager` handles in-memory real-time state, the `SearchAgent` synchronizes session blocks to the database at key points to ensure the chat history is preserved.

### Initial Message Record

When processing begins, a message record is created with `status: 'answering'` and `backendId` set to the session ID:

```typescript
// From src/lib/utils/formatHistory.ts:1-10
const formatChatHistoryAsString = (history: ChatTurnMessage[]) => {
  return history
    .map(
      (message) =>
        `${message.role === 'assistant' ? 'AI' : 'User'}: ${message.content}`,
    )
    .join('\n');
};
```

**Sources:** [src/lib/utils/formatHistory.ts:1-10]()

### Final State Persistence

After the session emits `'end'`, all blocks currently in the session are persisted to the database:

```typescript
// From src/lib/utils/formatHistory.ts:1-10
const formatChatHistoryAsString = (history: ChatTurnMessage[]) => {
  return history
    .map(
      (message) =>
        `${message.role === 'assistant' ? 'AI' : 'User'}: ${message.content}`,
    )
    .join('\n');
};
```

**Sources:** [src/lib/utils/formatHistory.ts:1-10]()

---

## Summary

The `SessionManager` system provides:

- **In-memory state management** for active chat sessions with automatic 30-minute TTL cleanup [src/lib/session.ts:17-24]().
- **Event-driven architecture** using Node.js `EventEmitter` for pub/sub communication [src/lib/session.ts:16]().
- **Block-based content model** supporting text, sources, research steps, and widgets [src/lib/types.ts:118-123]().
- **Real-time streaming** to clients via Server-Sent Events (SSE) with reconnection support [src/app/api/reconnect/[id]/route.ts:79-85]().
- **Efficient updates** using RFC 6902 JSON Patch operations [src/lib/session.ts:66]().
- **Database synchronization** at completion for long-term storage.

**Sources:** [src/lib/session.ts:1-105](), [src/app/api/reconnect/[id]/route.ts:1-93]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/API/SEARCH.md](docs/API/SEARCH.md)
- [src/app/api/search/route.ts](src/app/api/search/route.ts)

</details>





This document provides a comprehensive overview of Vane's REST API architecture and common patterns. The API layer consists of Next.js route handlers that expose search, chat, configuration, and utility endpoints for programmatic interaction with Vane's search engine.

For detailed documentation of specific endpoints, see:
- [Chat API](#4.1) — Interactive chat with streaming responses and block-based updates.
- [Search API](#4.2) — Programmatic search interface with synchronous and SSE streaming modes.
- [Configuration API](#4.3) — System configuration and model provider management.
- [Media and Utility APIs](#4.4) — Specialized search (images/videos), suggestions, and file uploads.

For information about the backend systems these APIs invoke, see [Backend Systems](#6).

---

## API Architecture

Vane's API layer is implemented as Next.js route handlers that serve as the interface between client applications and the backend search engine. All API endpoints follow REST conventions and return JSON responses, with optional Server-Sent Events (SSE) streaming for real-time updates.

### API Request Flow

```mermaid
graph TB
    Client["Client Application"]
    RouteHandler["Next.js Route Handler<br/>/api/chat or /api/search"]
    Validation["Zod Schema Validation<br/>bodySchema.safeParse()"]
    Registry["ModelRegistry<br/>loadChatModel()<br/>loadEmbeddingModel()"]
    SessionMgr["SessionManager<br/>createSession()"]
    Agent["SearchAgent or APISearchAgent<br/>searchAsync()"]
    Stream["SSE Response Stream<br/>ReadableStream / TransformStream"]
    
    Client -->|"POST JSON body"| RouteHandler
    RouteHandler --> Validation
    Validation -->|"Valid"| Registry
    Validation -->|"Invalid"| Error400["400 Bad Request"]
    Registry --> SessionMgr
    SessionMgr --> Agent
    Agent -->|"session.subscribe()"| SessionMgr
    SessionMgr -->|"Events: data, end, error"| Stream
    Stream -->|"Content-Type: text/event-stream"| Client
    
    style RouteHandler fill:#f9f9f9
    style Validation fill:#f9f9f9
    style SessionMgr fill:#f9f9f9
```

**Diagram: API Request Processing Pipeline**

Sources: [src/app/api/chat/route.ts:103-254](), [src/app/api/search/route.ts:19-208]()

### Core Components

| Component | File Path | Responsibility |
|-----------|-----------|----------------|
| Route Handlers | `src/app/api/*/route.ts` | HTTP request handling, validation, response formatting |
| `ModelRegistry` | `src/lib/models/registry.ts` | Loading chat and embedding models from providers |
| `SessionManager` | `src/lib/session.ts` | Managing ephemeral sessions and event streaming |
| `SearchAgent` | `src/lib/agents/search/index.ts` | Orchestrating search pipeline for the UI chat endpoint |
| `APISearchAgent` | `src/lib/agents/search/api.ts` | Simplified search orchestration for the programmatic search endpoint |

Sources: [src/app/api/chat/route.ts:1-153](), [src/app/api/search/route.ts:1-52]()

---

## Common Request Patterns

### Model Selection

All search and chat endpoints require specification of both a chat model and an embedding model using the `ModelWithProvider` type:

```typescript
// Type definition from src/lib/models/types.ts
interface ModelWithProvider {
  providerId: string;  // UUID of the provider
  key: string;         // Model identifier (e.g., "gpt-4o-mini")
}
```

**Example:**
```json
{
  "chatModel": {
    "providerId": "550e8400-e29b-41d4-a716-446655440000",
    "key": "gpt-4o-mini"
  },
  "embeddingModel": {
    "providerId": "550e8400-e29b-41d4-a716-446655440000",
    "key": "text-embedding-3-large"
  }
}
```

To obtain valid provider IDs and model keys, query `GET /api/providers` (see [Configuration API](#4.3)).

Sources: [src/app/api/chat/route.ts:22-32](), [src/app/api/search/route.ts:8-17](), [docs/API/SEARCH.md:9-48]()

### Request Validation

All API endpoints use Zod schemas for request validation. Invalid requests return a `400` status with detailed error information. The chat endpoint uses `safeValidateBody` to handle this logic.

```typescript
// Validation logic from src/app/api/chat/route.ts
const result = bodySchema.safeParse(data);
if (!result.success) {
  return {
    success: false,
    error: result.error.issues.map((e: any) => ({
      path: e.path.join('.'),
      message: e.message,
    })),
  };
}
```

Sources: [src/app/api/chat/route.ts:52-69](), [src/app/api/chat/route.ts:109-114]()

### Conversation History

Both chat and search endpoints accept an optional `history` parameter for multi-turn conversations. This is an array of tuples where the first element is the role (`human` or `assistant`) and the second is the content.

```json
{
  "history": [
    ["human", "What is Vane?"],
    ["assistant", "Vane is an AI-powered search engine..."],
    ["human", "How does it work?"]
  ]
}
```

The history is transformed into `ChatTurnMessage[]` internally:

```typescript
const history: ChatTurnMessage[] = body.history.map((msg) => {
  return msg[0] === 'human'
    ? { role: 'user', content: msg[1] }
    : { role: 'assistant', content: msg[1] };
});
```

Sources: [src/app/api/chat/route.ts:138-150](), [src/app/api/search/route.ts:44-48]()

### Optimization Modes

The `optimizationMode` parameter controls the balance between speed and quality. This is passed to the `SearchAgent` and ultimately affects the prompt generation and research depth.

| Mode | Characteristics | Code Behavior |
|------|-----------------|---------------|
| `speed` | Prioritize speed | Fastest answer generation |
| `balanced` | Balanced quality | Standard research depth |
| `quality` | Maximum quality | Triggers "Quality Mode" instructions for comprehensive (2000+ words) responses |

Sources: [src/app/api/chat/route.ts:36-38](), [src/lib/prompts/search/writer.ts:36](), [docs/API/SEARCH.md:104-108]()

---

## Response Formats

### Server-Sent Events (SSE) Streaming

Both chat and search endpoints support real-time streaming via Server-Sent Events. The response stream sends newline-delimited JSON objects. The chat endpoint uses a `TransformStream` to pipe events from the `SessionManager` to the client.

```mermaid
sequenceDiagram
    participant Client
    participant RouteHandler as "Route Handler"
    participant Session as "SessionManager"
    participant Agent as "SearchAgent"
    
    Client->>RouteHandler: POST request
    RouteHandler->>Session: createSession()
    RouteHandler->>Agent: searchAsync(session, input)
    
    Note over RouteHandler: Create TransformStream/ReadableStream
    RouteHandler-->>Client: Response with Content-Type: text/event-stream
    
    loop For each event
        Agent->>Session: emitBlock() or updateBlock()
        Session->>RouteHandler: session.subscribe callback
        RouteHandler->>Client: JSON object + newline
    end
    
    Agent->>Session: emit('end')
    Session->>RouteHandler: end event
    RouteHandler->>Client: messageEnd or done
    RouteHandler->>Client: Close stream
```

**Diagram: SSE Streaming Event Flow**

Sources: [src/app/api/chat/route.ts:155-211](), [src/app/api/search/route.ts:118-192]()

### Chat Endpoint Event Types

The `/api/chat` endpoint streams these specific event types used by the frontend:

- `block`: New content block (text, source, research, or widget).
- `updateBlock`: Incremental update to an existing block using JSON Patch.
- `researchComplete`: Indicates the research phase has finished.
- `messageEnd`: Final event indicating the stream is closed.
- `error`: Sent if an exception occurs during the search pipeline.

Sources: [src/app/api/chat/route.ts:161-210]()

### Search Endpoint Event Types

The `/api/search` endpoint (when `stream: true`) uses a simplified event structure:

- `init`: Initial connection message.
- `sources`: Array of all search results used.
- `response`: Individual chunks of the generated text.
- `done`: Completion indicator.

Sources: [src/app/api/search/route.ts:122-180](), [docs/API/SEARCH.md:154-174]()

---

## Session and Block Management

### SessionManager Role

The `SessionManager` handles real-time communication and state during a search turn. It maintains an in-memory map of `blocks` which are updated via `session.updateBlock()` using RFC 6902 JSON patches.

```mermaid
graph TB
    subgraph "Session Lifecycle"
        Create["SessionManager.createSession()<br/>Returns Session instance"]
        Subscribe["session.subscribe(callback)<br/>Register event listener"]
        Emit["session.emit(event, data)<br/>or session.emitBlock(block)"]
        Update["session.updateBlock(id, patch)<br/>JSON Patch operations"]
    end
    
    subgraph "Block Storage"
        Blocks["blocks: Map<string, Block>"]
        GetAllBlocks["session.getAllBlocks()"]
    end
    
    Create --> Subscribe
    Subscribe --> Emit
    Emit --> Blocks
    Update --> Blocks
    Blocks --> GetAllBlocks
    GetAllBlocks --> Database["Update db.messages.responseBlocks"]
    
    style Create fill:#f9f9f9
    style Blocks fill:#f9f9f9
```

**Diagram: Session and Block Life-cycle**

Sources: [src/lib/session.ts](), [src/lib/agents/search/index.ts:142-188](), [src/app/api/chat/route.ts:153-159]()

### Block Types

The system uses specific block types to structure the UI response:

| Block Type | Usage | Data |
|------------|-------|------|
| `text` | Main AI response | `string` (incremental updates) |
| `widget` | UI components (Weather, etc.) | `widgetType`, `params` |
| `source` | Search citations | Metadata and snippet |
| `research` | Agent reasoning/steps | Tool calls and progress |

Sources: [src/lib/agents/search/index.ts:146-172](), [src/lib/types.ts]()

---

## Error Handling

Vane uses standard HTTP status codes and JSON error bodies.

### HTTP Status Codes

| Status | Condition |
|--------|-----------|
| `200` | Success (Standard or Streaming) |
| `400` | Validation error (Missing fields, invalid schema, empty content) |
| `500` | Internal error (Model failure, search timeout, database error) |

### Error Response Structure

```json
{
  "message": "Error description",
  "error": { /* Optional details like Zod issues */ }
}
```

Sources: [src/app/api/chat/route.ts:109-126](), [src/app/api/search/route.ts:23-28](), [src/app/api/search/route.ts:201-207]()

---

## Endpoint Summary

| Endpoint | Method | Purpose | Sub-page |
|----------|--------|---------|----------|
| `/api/chat` | POST | Main chat interface with full agent blocks | [Chat API](#4.1) |
| `/api/search` | POST | Programmatic search (sync or simple stream) | [Search API](#4.2) |
| `/api/config` | GET/POST | System-wide configuration | [Configuration API](#4.3) |
| `/api/providers` | GET/POST | Model provider and model management | [Configuration API](#4.3) |
| `/api/images` | POST | Image search using SearXNG | [Media and Utility APIs](#4.4) |
| `/api/videos` | POST | Video search using SearXNG | [Media and Utility APIs](#4.4) |
| `/api/uploads` | POST | File upload for RAG | [Media and Utility APIs](#4.4) |

Sources: [src/app/api/chat/route.ts](), [src/app/api/search/route.ts](), [docs/API/SEARCH.md:8-54]()

---

# Page: Chat API

# Chat API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/api/chat/route.ts](src/app/api/chat/route.ts)
- [src/app/api/reconnect/[id]/route.ts](src/app/api/reconnect/[id]/route.ts)
- [src/lib/agents/search/index.ts](src/lib/agents/search/index.ts)
- [src/lib/prompts/search/writer.ts](src/lib/prompts/search/writer.ts)

</details>



## Purpose and Scope

The Chat API is the primary endpoint for processing user queries in Vane. It accepts a chat message along with configuration parameters and returns a streaming response containing research findings, widget outputs, citations, and the final answer. This endpoint orchestrates the entire search-and-answer pipeline, delegating to the `SearchAgent` for query processing and using the `SessionManager` for real-time event streaming.

For information about the programmatic search endpoint without chat formatting, see [Search API](4.2). For client-side integration with this endpoint, see [Chat Interface](5.1). For details on the underlying search pipeline, see [Search Agent](6.1).

## Endpoint Details

**Route**: `POST /api/chat`  
**Location**: [src/app/api/chat/route.ts:103-254]()  
**Runtime**: Node.js (`nodejs`)  
**Dynamic**: Force dynamic rendering  
**Response Type**: Server-Sent Events (SSE) with JSON-encoded messages

Sources: [src/app/api/chat/route.ts:13-14](), [src/app/api/chat/route.ts:103-254]()

## Request Format

### Request Schema

The endpoint validates incoming requests using Zod schemas. The complete request body structure:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `message` | `MessageObject` | Yes | Container for message metadata and content |
| `message.messageId` | `string` | Yes | Unique identifier for this message |
| `message.chatId` | `string` | Yes | Unique identifier for the conversation |
| `message.content` | `string` | Yes | The user's query text |
| `optimizationMode` | `"speed" \| "balanced" \| "quality"` | Yes | Research depth configuration |
| `sources` | `string[]` | No | Array of enabled search sources (default: `[]`) |
| `history` | `[string, string][]` | No | Conversation history as role-content tuples (default: `[]`) |
| `files` | `string[]` | No | Array of uploaded file IDs (default: `[]`) |
| `chatModel` | `ModelWithProvider` | Yes | Chat model configuration |
| `chatModel.providerId` | `string` | Yes | Provider identifier (e.g., `"openai"`) |
| `chatModel.key` | `string` | Yes | Model key (e.g., `"gpt-4"`) |
| `embeddingModel` | `ModelWithProvider` | Yes | Embedding model configuration |
| `embeddingModel.providerId` | `string` | Yes | Provider identifier |
| `embeddingModel.key` | `string` | Yes | Model key |
| `systemInstructions` | `string \| null` | No | Custom instructions for the LLM (default: `""`) |

### Request Schema Definition

```mermaid
graph TB
    subgraph "Request Body Schema"
        Body["bodySchema"]
        Message["messageSchema"]
        ChatModel["chatModelSchema"]
        EmbedModel["embeddingModelSchema"]
    end
    
    Body --> Message
    Body --> ChatModel
    Body --> EmbedModel
    
    Message --> MessageId["messageId: string (min 1)"]
    Message --> ChatId["chatId: string (min 1)"]
    Message --> Content["content: string (min 1)"]
    
    Body --> OptMode["optimizationMode: enum"]
    Body --> Sources["sources: string[] (optional)"]
    Body --> History["history: [string, string][] (optional)"]
    Body --> Files["files: string[] (optional)"]
    Body --> SysInst["systemInstructions: string | null (optional)"]
    
    ChatModel --> ChatProviderId["providerId: string"]
    ChatModel --> ChatKey["key: string"]
    
    EmbedModel --> EmbedProviderId["providerId: string"]
    EmbedModel --> EmbedKey["key: string"]
```

Sources: [src/app/api/chat/route.ts:16-48]()

## Request Validation

### Validation Process

The endpoint uses `safeValidateBody()` for comprehensive request validation:

```mermaid
graph TB
    Request["Incoming Request"] --> Parse["Parse JSON Body"]
    Parse --> Validate["safeValidateBody()"]
    
    Validate --> Check{"Valid?"}
    
    Check -->|No| FormatErrors["Format Error Messages"]
    FormatErrors --> Return400["Return 400 with error details"]
    
    Check -->|Yes| EmptyCheck{"message.content !== ''"}
    EmptyCheck -->|No| Return400Empty["Return 400: 'Please provide a message'"]
    EmptyCheck -->|Yes| ProcessRequest["Process Request"]
    
    Return400 --> End["End"]
    Return400Empty --> End
    ProcessRequest --> Continue["Continue Processing"]
```

The `safeValidateBody()` function [src/app/api/chat/route.ts:52-69]() transforms Zod validation errors into a structured format:

```typescript
{
  success: false,
  error: [
    { path: "message.content", message: "Message content is required" },
    { path: "optimizationMode", message: "Must be one of: speed, balanced, quality" }
  ]
}
```

Sources: [src/app/api/chat/route.ts:52-114]()

## Response Format and Streaming

### Streaming Architecture

The Chat API uses Server-Sent Events (SSE) for real-time streaming. Messages are newline-delimited JSON objects sent as `text/event-stream`.

```mermaid
graph LR
    subgraph "Server Components"
        SessionManager["SessionManager"]
        Agent["SearchAgent.searchAsync()"]
        TS["TransformStream"]
        Writer["writable.getWriter()"]
    end
    
    subgraph "Event Flow"
        SessionSub["session.subscribe()"]
        EventEmit["session.emit()"]
    end
    
    subgraph "Client"
        Readable["responseStream.readable"]
        Client["HTTP Client"]
    end
    
    Agent --> EventEmit
    EventEmit --> SessionSub
    SessionSub --> Encode["TextEncoder.encode()"]
    Encode --> Writer
    Writer --> TS
    TS --> Readable
    Readable --> Client
```

### Message Types

The response stream emits several types of JSON messages based on events from the `SessionManager` [src/lib/session.ts:45-56]().

#### 1. Block Message
Emitted when a new block is created (research, source, text, widget).
```json
{
  "type": "block",
  "block": { "id": "...", "type": "text", "data": "..." }
}
```
**Trigger**: `session.emitBlock(block)` [src/app/api/chat/route.ts:161-169]()

#### 2. Update Block Message
Emitted to incrementally update an existing block using JSON Patch (RFC 6902).
```json
{
  "type": "updateBlock",
  "blockId": "...",
  "patch": [{ "op": "replace", "path": "/data", "value": "..." }]
}
```
**Trigger**: `session.updateBlock(blockId, patch)` [src/app/api/chat/route.ts:170-179]()

#### 3. Research Complete Message
Signals that the research phase has finished.
```json
{ "type": "researchComplete" }
```
**Trigger**: `session.emit('data', { type: 'researchComplete' })` [src/app/api/chat/route.ts:180-188]()

Sources: [src/app/api/chat/route.ts:159-211](), [src/lib/session.ts:45-74]()

## Reconnection Endpoint

Vane supports resuming interrupted streams via the `/api/reconnect/[id]` endpoint.

**Route**: `POST /api/reconnect/[id]`  
**Location**: [src/app/api/reconnect/[id]/route.ts:3-93]()

This endpoint retrieves an existing `SessionManager` by its ID and re-subscribes to its event stream. If the session has expired (TTL of 30 minutes) or does not exist, it returns a 404 [src/app/api/reconnect/[id]/route.ts:10-14]().

### Reconnection Flow
1. Client loses connection.
2. Client sends POST to `/api/reconnect/[sessionId]`.
3. Server looks up `SessionManager` in global session map [src/lib/session.ts:5-6]().
4. Server calls `session.subscribe()`.
5. `session.subscribe()` replays all historical events from `this.events` to the new listener before attaching for new events [src/lib/session.ts:80-102]().

Sources: [src/app/api/reconnect/[id]/route.ts:1-93](), [src/lib/session.ts:80-102]()

## Processing Flow

### End-to-End Request Processing

```mermaid
sequenceDiagram
    participant Client
    participant Route as "/api/chat POST Handler"
    participant Registry as "ModelRegistry"
    participant Session as "SessionManager.createSession()"
    participant Agent as "SearchAgent"
    participant DB as "db (Drizzle ORM)"
    
    Client->>Route: POST /api/chat
    Route->>Route: Validate Body (Zod)
    
    Route->>Registry: loadChatModel()
    Route->>Registry: loadEmbeddingModel()
    
    Route->>Session: createSession()
    Note over Route, Session: Session ID generated
    
    Route->>Route: session.subscribe()
    
    Route->>Agent: searchAsync(session, input)
    Note over Agent: Non-blocking async execution
    
    Route->>DB: ensureChatExists()
    
    Route-->>Client: 200 Response (SSE Stream)
    
    loop Agent Execution
        Agent->>Session: emitBlock() / updateBlock()
        Session->>Route: Subscriber callback
        Route->>Client: SSE JSON Chunk
    end
```

Sources: [src/app/api/chat/route.ts:103-246](), [src/lib/agents/search/index.ts:14-189]()

### Database Integration

The API ensures persistence in two steps:
1. **Chat Creation**: `ensureChatExists` [src/app/api/chat/route.ts:71-101]() checks the `chats` table. If the `chatId` is missing, it inserts a new record with the initial query as the title and metadata for any uploaded files.
2. **Message Tracking**: `SearchAgent.searchAsync` [src/lib/agents/search/index.ts:14-53]() inserts or updates the `messages` table. It associates the message with the `backendId` (the session ID) and sets the status to `answering`. Upon completion, it updates the status to `completed` and saves all `responseBlocks` from the session [src/lib/agents/search/index.ts:176-188]().

Sources: [src/app/api/chat/route.ts:71-101](), [src/lib/agents/search/index.ts:14-53](), [src/lib/agents/search/index.ts:176-188]()

---

# Page: Search API

# Search API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/API/SEARCH.md](docs/API/SEARCH.md)
- [src/app/api/search/route.ts](src/app/api/search/route.ts)
- [src/lib/agents/search/api.ts](src/lib/agents/search/api.ts)

</details>





The Search API provides programmatic access to Vane's AI-powered search capabilities. This endpoint allows external applications and scripts to perform searches using the same underlying search pipeline that powers the web interface. 

For information about the interactive chat endpoint used by the web UI, see [Chat API](4.1). For details on configuring model providers, see [Configuration API](4.3).

## Purpose and Scope

The Search API (`POST /api/search`) enables developers to integrate Vane's search functionality into their own applications. Unlike the Chat API which is optimized for interactive sessions with persistent chat history, the Search API is designed for one-off search queries or integration into automated workflows. It supports both streaming and non-streaming response modes, multiple search sources, and configurable optimization strategies.

Sources: [src/app/api/search/route.ts:1-208](), [docs/API/SEARCH.md:1-5]()

## Endpoint Overview

The Search API is implemented as a Next.js API route handler that orchestrates the complete search pipeline. The endpoint accepts search queries with model configurations and returns AI-generated answers with cited sources.

**Endpoint Details:**
- **Method:** `POST`
- **Path:** `/api/search`
- **Default URL:** `http://localhost:3000/api/search`
- **Content-Type:** `application/json` (request)
- **Response Type:** `application/json` (non-streaming) or `text/event-stream` (streaming)

Sources: [src/app/api/search/route.ts:19-208](), [docs/API/SEARCH.md:52-56]()

## Request Flow Architecture

```mermaid
sequenceDiagram
    participant Client as "External Client"
    participant Route as "/api/search Route Handler"
    participant Registry as "ModelRegistry"
    participant Session as "SessionManager"
    participant Agent as "APISearchAgent"
    participant Pipeline as "Search Pipeline<br/>(Classification→Research→Writing)"

    Client->>Route: POST /api/search<br/>{query, models, sources}
    
    Note over Route: Validate request body
    Route->>Route: Parse ChatRequestBody
    
    par Load Models
        Route->>Registry: loadChatModel(providerId, key)
        Registry-->>Route: BaseLLM instance
    and
        Route->>Registry: loadEmbeddingModel(providerId, key)
        Registry-->>Route: BaseEmbedding instance
    end
    
    Route->>Session: createSession()
    Session-->>Route: Session instance
    
    Route->>Agent: new APISearchAgent()
    Route->>Agent: searchAsync(session, config)
    
    Agent->>Pipeline: Execute search pipeline
    
    alt Non-Streaming Mode
        Pipeline->>Session: emit('data', {type: 'response'})
        Pipeline->>Session: emit('data', {type: 'searchResults'})
        Pipeline->>Session: emit('end')
        Session-->>Route: Accumulate all events
        Route-->>Client: JSON {message, sources}
    else Streaming Mode
        loop For each event
            Pipeline->>Session: emit('data', event)
            Session-->>Route: Event data
            Route-->>Client: SSE line {type, data}
        end
        Pipeline->>Session: emit('end')
        Session-->>Route: End event
        Route-->>Client: SSE line {type: 'done'}
    end
```

**Diagram: Search API Request Flow**

This diagram shows how the Search API processes requests through the model registry, session management, and search pipeline layers. The route handler coordinates between multiple systems to execute the search.

Sources: [src/app/api/search/route.ts:19-208]()

## Request Format

### ChatRequestBody Interface

The API expects a JSON request body conforming to the `ChatRequestBody` interface defined in [src/app/api/search/route.ts:8-17]():

```typescript
interface ChatRequestBody {
  optimizationMode: 'speed' | 'balanced' | 'quality';
  sources: SearchSources[];
  chatModel: ModelWithProvider;
  embeddingModel: ModelWithProvider;
  query: string;
  history: Array<[string, string]>;
  stream?: boolean;
  systemInstructions?: string;
}
```

### Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `query` | `string` | Yes | The search query or question to be answered |
| `sources` | `SearchSources[]` | Yes | Array of search sources: `'web'`, `'academic'`, `'discussions'` |
| `chatModel` | `ModelWithProvider` | Yes | Chat model configuration with `providerId` (UUID) and `key` (model identifier) |
| `embeddingModel` | `ModelWithProvider` | Yes | Embedding model configuration with `providerId` (UUID) and `key` (model identifier) |
| `optimizationMode` | `'speed' \| 'balanced' \| 'quality'` | No | Search mode (default: `'speed'`) |
| `history` | `Array<[string, string]>` | No | Conversation history as `[role, content]` tuples where role is `'human'` or `'assistant'` |
| `stream` | `boolean` | No | Enable streaming responses (default: `false`) |
| `systemInstructions` | `string` | No | Custom instructions to guide the AI's response behavior |

### Model Configuration

Before making search requests, clients must obtain valid `providerId` and model `key` values by querying the `GET /api/providers` endpoint. The `providerId` is a UUID that identifies the configured provider, and the `key` is the model's identifier string (e.g., `'gpt-4o-mini'`, `'llama3.1:latest'`).

Sources: [src/app/api/search/route.ts:8-17](), [docs/API/SEARCH.md:62-124]()

## Request Validation and Processing

The route handler performs validation and processing in [src/app/api/search/route.ts:19-67]():

```mermaid
flowchart TD
    A["POST request received"] --> B["Parse JSON body"]
    B --> C{"Validate sources<br/>and query present?"}
    C -->|No| D["Return 400<br/>'Missing sources or query'"]
    C -->|Yes| E["Set defaults:<br/>history=[], mode='speed', stream=false"]
    
    E --> F["new ModelRegistry()"]
    F --> G["Promise.all: Load models"]
    
    G --> H["loadChatModel(providerId, key)"]
    G --> I["loadEmbeddingModel(providerId, key)"]
    
    H --> J["Models loaded"]
    I --> J
    
    J --> K["Transform history to ChatTurnMessage[]"]
    K --> L["SessionManager.createSession()"]
    L --> M["new APISearchAgent()"]
    M --> N["agent.searchAsync(session, config)"]
    
    N --> O{"stream === true?"}
    O -->|No| P["Return Promise wrapping<br/>session event accumulation"]
    O -->|Yes| Q["Return ReadableStream<br/>with SSE formatting"]
```

**Diagram: Request Validation and Processing Flow**

The handler validates required fields, loads the specified models through `ModelRegistry`, creates a new session, and initiates the search pipeline through `APISearchAgent`.

Sources: [src/app/api/search/route.ts:19-67]()

## Response Formats

### Non-Streaming Response

When `stream` is `false` or omitted, the API accumulates all events from the session and returns a complete JSON response once the search completes [src/app/api/search/route.ts:69-111]():

```json
{
  "message": "Quantum computing is a type of computation that harnesses quantum mechanical phenomena...",
  "sources": [
    {
      "content": "Quantum computers use qubits instead of classical bits...",
      "metadata": {
        "title": "Introduction to Quantum Computing",
        "url": "https://example.com/quantum-intro"
      }
    }
  ]
}
```

The implementation uses a Promise-based pattern that subscribes to session events:
- `'data'` events with `type: 'response'` accumulate into the `message` string [src/app/api/search/route.ts:81-82]()
- `'data'` events with `type: 'searchResults'` populate the `sources` array [src/app/api/search/route.ts:83-85]()
- `'end'` event resolves the Promise with the complete response [src/app/api/search/route.ts:96-98]()
- `'error'` event rejects the Promise [src/app/api/search/route.ts:100-107]()

### Streaming Response

When `stream` is `true`, the API returns a `ReadableStream` with `Content-Type: text/event-stream` [src/app/api/search/route.ts:113-200](). Each line contains a newline-delimited JSON object.

**Stream Event Types:**

| Type | Description | Data |
|------|-------------|------|
| `init` | Connection established | `"Stream connected"` |
| `sources` | All search sources found | Array of source objects with `content` and `metadata` |
| `response` | Chunk of generated answer | String fragment of the answer text |
| `done` | Stream complete | No data field |

Sources: [src/app/api/search/route.ts:69-200](), [docs/API/SEARCH.md:129-175]()

## Integration with Core Systems

```mermaid
graph TB
    subgraph "API Layer"
        SearchRoute["/api/search<br/>route.ts:19-208"]
    end
    
    subgraph "Model Management"
        Registry["ModelRegistry<br/>registry.ts"]
        ChatModel["BaseLLM instance"]
        EmbedModel["BaseEmbedding instance"]
    end
    
    subgraph "Session Layer"
        SessionMgr["SessionManager<br/>session.ts"]
        SessionInst["Session instance<br/>(EventEmitter)"]
    end
    
    subgraph "Agent Layer"
        APIAgent["APISearchAgent<br/>api.ts"]
    end
    
    subgraph "Execution Pipeline"
        Classifier["classify() function"]
        Researcher["Researcher class"]
        Writer["llm.streamText()"]
        Widgets["WidgetExecutor.executeAll()"]
    end
    
    SearchRoute -->|"loadChatModel()"| Registry
    SearchRoute -->|"loadEmbeddingModel()"| Registry
    Registry -->|returns| ChatModel
    Registry -->|returns| EmbedModel
    
    SearchRoute -->|"createSession()"| SessionMgr
    SessionMgr -->|creates| SessionInst
    
    SearchRoute -->|"new APISearchAgent()"| APIAgent
    SearchRoute -->|"searchAsync(session, config)"| APIAgent
    
    APIAgent -->|"classify()"| Classifier
    APIAgent -->|"new Researcher()"| Researcher
    APIAgent -->|"executeAll()"| Widgets
    APIAgent -->|"streamText()"| Writer
    
    Classifier -->|uses| ChatModel
    Researcher -->|uses| ChatModel
    Researcher -->|uses| EmbedModel
    Writer -->|uses| ChatModel
    
    APIAgent -->|emits events| SessionInst
    
    SessionInst -->|"subscribe(callback)"| SearchRoute
    
    style SearchRoute fill:#f9f9f9
    style APIAgent fill:#f9f9f9
    style SessionInst fill:#f9f9f9
```

**Diagram: Search API System Integration**

This diagram illustrates how the Search API route handler integrates with the model registry, session management, and the `APISearchAgent`. The agent orchestrates the classification, widget execution, research, and writing phases.

Sources: [src/app/api/search/route.ts:34-67](), [src/lib/agents/search/api.ts:8-102]()

## APISearchAgent Implementation

The `APISearchAgent` in [src/lib/agents/search/api.ts]() orchestrates the search logic for the API endpoint. Unlike the standard `SearchAgent`, it focuses on providing a direct interface for programmatic search.

### Execution Pipeline
1.  **Classification**: Calls `classify` to determine if a search is needed and which sources to use [src/lib/agents/search/api.ts:10-15]().
2.  **Parallel Execution**: Runs `WidgetExecutor.executeAll` and `Researcher.research` concurrently [src/lib/agents/search/api.ts:17-42]().
3.  **Context Assembly**: Combines search findings and widget outputs into XML-tagged context blocks (`<search_results>` and `<widgets_result>`) [src/lib/agents/search/api.ts:55-69]().
4.  **Answer Generation**: Uses `getWriterPrompt` to create a system prompt and streams the final answer using `input.config.llm.streamText` [src/lib/agents/search/api.ts:71-96]().

### Event Emission
The agent emits events to the provided `SessionManager` instance:
- `searchResults`: Emitted when research findings are available [src/lib/agents/search/api.ts:45-49]().
- `researchComplete`: Signal that the background research phase is finished [src/lib/agents/search/api.ts:51-53]().
- `response`: Emitted for each chunk of the generated text [src/lib/agents/search/api.ts:92-95]().
- `end`: Final event indicating completion [src/lib/agents/search/api.ts:98]().

Sources: [src/lib/agents/search/api.ts:8-102]()

## History Format and Conversion

The API accepts conversation history as an array of tuples where each tuple is `[role, content]` and role is either `'human'` or `'assistant'` [src/app/api/search/route.ts:14]().

The route handler transforms this format into `ChatTurnMessage[]` objects [src/app/api/search/route.ts:44-48]():

```typescript
const history: ChatTurnMessage[] = body.history.map((msg) => {
  return msg[0] === 'human'
    ? { role: 'user', content: msg[1] }
    : { role: 'assistant', content: msg[1] };
});
```

Sources: [src/app/api/search/route.ts:44-48](), [docs/API/SEARCH.md:114-121]()

## Error Handling

The Search API implements comprehensive error handling at multiple levels:

- **Request-Level Errors**: Missing `sources` or `query` returns a 400 status [src/app/api/search/route.ts:23-28]().
- **Processing Errors**: In non-streaming mode, session `'error'` events trigger a 500 response [src/app/api/search/route.ts:100-107](). In streaming mode, errors are propagated via `controller.error(data)` [src/app/api/search/route.ts:185]().
- **Top-Level Exception Handler**: All unhandled exceptions in the route handler return a generic 500 error message [src/app/api/search/route.ts:201-207]().

Sources: [src/app/api/search/route.ts:23-207]()

## Session Management and Cleanup

The Search API creates ephemeral sessions using `SessionManager.createSession()` [src/app/api/search/route.ts:50]().

### Streaming Session Lifecycle
Streaming sessions use an `AbortController` to handle client disconnections [src/app/api/search/route.ts:115-116](). When the signal is aborted:
1.  All listeners are removed from the session: `session.removeAllListeners()` [src/app/api/search/route.ts:132]().
2.  The stream controller is closed [src/app/api/search/route.ts:135]().

Sources: [src/app/api/search/route.ts:50](), [src/app/api/search/route.ts:115-192]()

---

# Page: Configuration API

# Configuration API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/api/config/route.ts](src/app/api/config/route.ts)
- [src/app/api/config/setup-complete/route.ts](src/app/api/config/setup-complete/route.ts)
- [src/app/api/providers/[id]/models/route.ts](src/app/api/providers/[id]/models/route.ts)
- [src/app/api/providers/[id]/route.ts](src/app/api/providers/[id]/route.ts)
- [src/app/api/providers/route.ts](src/app/api/providers/route.ts)
- [src/app/layout.tsx](src/app/layout.tsx)
- [src/components/Setup/SetupConfig.tsx](src/components/Setup/SetupConfig.tsx)
- [src/components/Setup/SetupWizard.tsx](src/components/Setup/SetupWizard.tsx)

</details>



## Purpose and Scope

The Configuration API provides REST endpoints for managing Vane's system configuration, including user preferences, model provider credentials, and search service configuration. This page documents the HTTP endpoints, request/response formats, and the interaction between the `ConfigManager` and `ModelRegistry` for persisting settings to disk and managing AI model availability.

---

## System Overview

The Configuration API exposes endpoints that interact with the `ConfigManager` singleton. Configuration is stored in `data/config.json`. The system supports both client-scoped settings (managed via browser `localStorage`) and server-scoped settings (managed via these API endpoints).

### Code Entity Mapping

The following diagram bridges the natural language concepts to the specific code entities responsible for configuration management.

```mermaid
graph TB
    subgraph "API Routes (src/app/api)"
        ConfigRoute["config/route.ts"]
        SetupRoute["config/setup-complete/route.ts"]
        ProviderRoute["providers/route.ts"]
        ProviderIDRoute["providers/[id]/route.ts"]
        ModelsRoute["providers/[id]/models/route.ts"]
    end
    
    subgraph "Core Logic (src/lib)"
        ConfigManager["config/index.ts (ConfigManager)"]
        ModelRegistry["models/registry.ts (ModelRegistry)"]
    end
    
    subgraph "Persistence"
        ConfigJSON["data/config.json"]
    end

    ConfigRoute -->|"calls updateConfig()"| ConfigManager
    SetupRoute -->|"calls markSetupComplete()"| ConfigManager
    ProviderRoute -->|"calls addProvider()"| ModelRegistry
    ProviderIDRoute -->|"calls removeProvider()"| ModelRegistry
    ModelsRoute -->|"calls addProviderModel()"| ModelRegistry
    
    ConfigManager -->|"reads/writes"| ConfigJSON
    ModelRegistry -->|"uses configManager"| ConfigManager
```

**Sources:** [src/app/api/config/route.ts:1-4](), [src/lib/config/index.ts:7-20](), [src/lib/models/registry.ts:1-10]()

---

## Configuration Management Endpoints

### GET /api/config
Retrieves the current configuration values and UI field definitions. It merges stored config with live model data from the `ModelRegistry`.

**Implementation:**
1. Fetches configuration via `configManager.getCurrentConfig()` [src/app/api/config/route.ts:13]().
2. Retrieves UI schema via `configManager.getUIConfigSections()` [src/app/api/config/route.ts:14]().
3. Instantiates `ModelRegistry` to fetch `activeProviders` [src/app/api/config/route.ts:16-17]().
4. Merges live `chatModels` and `embeddingModels` into the response object to ensure the UI has the latest model lists from active connections [src/app/api/config/route.ts:19-30]().

### POST /api/config
Updates a specific configuration key.

**Request Body:**
```typescript
{
  key: string;   // Dot-notation path, e.g., "search.searxngURL"
  value: string; // The value to persist
}
```
**Implementation:** Calls `configManager.updateConfig(body.key, body.value)` which persists the change to `config.json` [src/app/api/config/route.ts:60]().

### POST /api/config/setup-complete
Marks the initial onboarding wizard as finished.

**Implementation:** Calls `configManager.markSetupComplete()` [src/app/api/config/setup-complete/route.ts:6](). This changes the application root layout behavior to render the main chat interface instead of the `SetupWizard` [src/app/layout.tsx:31-53]().

**Sources:** [src/app/api/config/route.ts:11-77](), [src/app/api/config/setup-complete/route.ts:4-23](), [src/app/layout.tsx:31-53]()

---

## Model Provider CRUD Endpoints

These endpoints manage the AI backends (e.g., OpenAI, Ollama) and their specific model configurations.

### Provider Lifecycle

| Method | Endpoint | Description | Entity Method |
| :--- | :--- | :--- | :--- |
| **GET** | `/api/providers` | Lists all active providers | `registry.getActiveProviders()` |
| **POST** | `/api/providers` | Adds a new provider connection | `registry.addProvider(type, name, config)` |
| **PATCH** | `/api/providers/[id]` | Updates provider name/credentials | `registry.updateProvider(id, name, config)` |
| **DELETE** | `/api/providers/[id]` | Removes a provider | `registry.removeProvider(id)` |

**Sources:** [src/app/api/providers/route.ts:4-74](), [src/app/api/providers/[id]/route.ts:4-89]()

### Model Management
Specific models within a provider (especially for local providers like Ollama or LM Studio) can be managed via:
- **POST** `/api/providers/[id]/models`: Adds a model to a specific provider [src/app/api/providers/[id]/models/route.ts:5-49]().
- **DELETE** `/api/providers/[id]/models`: Removes a model from a provider [src/app/api/providers/[id]/models/route.ts:51-94]().

---

## Setup and Onboarding Flow

When `configManager.isSetupComplete()` returns `false`, the `RootLayout` renders the `SetupWizard` [src/app/layout.tsx:31-53]().

```mermaid
sequenceDiagram
    participant UI as SetupWizard (Frontend)
    participant API as Config API
    participant Reg as ModelRegistry
    participant CFG as ConfigManager

    UI->>API: GET /api/providers
    API->>Reg: getActiveProviders()
    Reg-->>UI: List of connections
    
    Note over UI: User adds OpenAI/Ollama
    UI->>API: POST /api/providers
    API->>Reg: addProvider(type, name, config)
    Reg->>CFG: addModelProvider()
    
    Note over UI: User selects default models
    UI->>API: POST /api/config (chatModel)
    UI->>API: POST /api/config (embeddingModel)
    
    Note over UI: User clicks "Finish"
    UI->>API: POST /api/config/setup-complete
    API->>CFG: markSetupComplete()
    UI->>UI: window.location.reload()
```

**Sources:** [src/components/Setup/SetupWizard.tsx:13-29](), [src/components/Setup/SetupConfig.tsx:49-64](), [src/app/layout.tsx:31-53]()

### Setup States
The `SetupWizard` progresses through multiple states:
1. **State 1**: Welcome animation and "Let us get Vane set up" message [src/components/Setup/SetupWizard.tsx:81-100]().
2. **State 2**: Provider Management. Users add AI connections. The "Next" button is disabled until at least one provider with chat models is configured [src/components/Setup/SetupConfig.tsx:167-183]().
3. **State 3**: Model Selection. Users select the default chat and embedding models to be used by the system [src/components/Setup/SetupConfig.tsx:135-162]().

**Sources:** [src/components/Setup/SetupWizard.tsx:13-118](), [src/components/Setup/SetupConfig.tsx:14-184]()

---

## Data Structures

### SaveConfigBody
Used in `POST /api/config` to update single key-value pairs.
```typescript
type SaveConfigBody = {
  key: string;   // Dot-notation path
  value: string; // New value
};
```
**Sources:** [src/app/api/config/route.ts:6-9]()

### Provider Request Body
Used in `POST /api/providers` and `PATCH /api/providers/[id]`.
```typescript
{
  type: string;   // e.g., "openai", "ollama"
  name: string;   // User-defined label
  config: Record<string, any>; // Provider-specific keys (apiKey, baseUrl, etc.)
}
```
**Sources:** [src/app/api/providers/route.ts:38](), [src/app/api/providers/[id]/route.ts:52]()

---

## Error Handling
All endpoints wrap logic in `try...catch` blocks. 
- **Validation Errors (400)**: Returned if required fields (like `key`, `value`, `type`, or `id`) are missing [src/app/api/config/route.ts:49-58](), [src/app/api/providers/route.ts:40-49]().
- **Server Errors (500)**: Returned if an exception occurs during disk I/O or model registry operations [src/app/api/config/route.ts:70-76](), [src/app/api/providers/route.ts:63-73]().

**Sources:** [src/app/api/config/route.ts:36-42](), [src/app/api/providers/route.ts:22-32]()

---

# Page: Media and Utility APIs

# Media and Utility APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/fonts/pp-ed-ul.otf](public/fonts/pp-ed-ul.otf)
- [src/app/api/discover/route.ts](src/app/api/discover/route.ts)
- [src/app/api/images/route.ts](src/app/api/images/route.ts)
- [src/app/api/suggestions/route.ts](src/app/api/suggestions/route.ts)
- [src/app/api/uploads/route.ts](src/app/api/uploads/route.ts)
- [src/app/api/videos/route.ts](src/app/api/videos/route.ts)
- [src/app/api/weather/route.ts](src/app/api/weather/route.ts)
- [src/app/discover/page.tsx](src/app/discover/page.tsx)
- [src/app/globals.css](src/app/globals.css)
- [src/components/Discover/MajorNewsCard.tsx](src/components/Discover/MajorNewsCard.tsx)
- [src/components/Discover/SmallNewsCard.tsx](src/components/Discover/SmallNewsCard.tsx)
- [src/components/MessageInputActions/Attach.tsx](src/components/MessageInputActions/Attach.tsx)
- [src/components/MessageInputActions/AttachSmall.tsx](src/components/MessageInputActions/AttachSmall.tsx)
- [src/components/NewsArticleWidget.tsx](src/components/NewsArticleWidget.tsx)
- [src/components/SearchImages.tsx](src/components/SearchImages.tsx)
- [src/components/SearchVideos.tsx](src/components/SearchVideos.tsx)
- [src/components/WeatherWidget.tsx](src/components/WeatherWidget.tsx)
- [src/lib/actions.ts](src/lib/actions.ts)
- [src/lib/agents/media/image.ts](src/lib/agents/media/image.ts)
- [src/lib/agents/media/video.ts](src/lib/agents/media/video.ts)
- [src/lib/agents/suggestions/index.ts](src/lib/agents/suggestions/index.ts)
- [src/lib/prompts/media/image.ts](src/lib/prompts/media/image.ts)
- [src/lib/prompts/media/videos.ts](src/lib/prompts/media/videos.ts)
- [src/lib/prompts/suggestions/index.ts](src/lib/prompts/suggestions/index.ts)
- [src/lib/serverActions.ts](src/lib/serverActions.ts)

</details>



This document covers the media search and utility API endpoints that provide auxiliary functionality beyond the core chat and search operations. These include image/video search, follow-up suggestion generation, weather retrieval, news discovery, and file upload processing.

## Overview

Vane exposes several utility endpoints that enhance the user experience with media retrieval, contextual suggestions, and real-time data:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/images` | POST | Search and retrieve relevant images based on query and chat context |
| `/api/videos` | POST | Search and retrieve relevant videos based on query and chat context |
| `/api/suggestions` | POST | Generate follow-up question suggestions based on conversation history |
| `/api/uploads` | POST | Process and embed uploaded document files for semantic search |
| `/api/weather` | POST | Fetch current weather data for specific coordinates |
| `/api/discover` | GET | Fetch curated news/blogs based on topics (tech, finance, etc.) |

**Sources:** [src/app/api/images/route.ts:11-41](), [src/app/api/videos/route.ts:11-41](), [src/app/api/suggestions/route.ts:10-39](), [src/app/api/uploads/route.ts:5-40](), [src/app/api/weather/route.ts:1-206](), [src/app/api/discover/route.ts:28-98]()

## Media Search APIs (Images & Videos)

The Image and Video search APIs follow a pattern of using an LLM to refine the user's query based on the conversation history before fetching results from SearXNG.

### Request Flow Pattern

```mermaid
sequenceDiagram
    participant Client as "React Component"
    participant Route as "API Route Handler"
    participant Registry as "ModelRegistry"
    participant Agent as "Media Agent (image/video)"
    participant SearXNG as "SearXNG Service"
    
    Client->>Route: "POST (query, chatHistory, chatModel)"
    Route->>Registry: "loadChatModel(providerId, key)"
    Registry-->>Route: "BaseLLM instance"
    Route->>Agent: "searchImages / handleVideoSearch"
    Agent->>SearXNG: "Execute refined search"
    SearXNG-->>Agent: "Raw results"
    Agent-->>Route: "Formatted Media[]"
    Route-->>Client: "JSON {images/videos}"
```

**Sources:** [src/app/api/images/route.ts:11-41](), [src/app/api/videos/route.ts:11-41]()

### Image Search Details
- **Route:** `POST /api/images`
- **Logic:** Calls `searchImages` from `src/lib/agents/media/image`.
- **Frontend:** Handled by the `SearchImages` component which displays a 2-column grid and a lightbox gallery.

**Sources:** [src/app/api/images/route.ts:22-31]()

### Video Search Details
- **Route:** `POST /api/videos`
- **Logic:** Calls `handleVideoSearch` from `src/lib/agents/media/video`.
- **Frontend:** Handled by the `SearchVideos` component which extracts `iframe_src` for embeddable playback in a lightbox.

**Sources:** [src/app/api/videos/route.ts:22-31]()

## Utility & Content APIs

### Suggestions API
**Route:** `POST /api/suggestions`
This endpoint generates contextually relevant follow-up questions. It transforms the frontend's `[role, content]` tuple format into the `user`/`assistant` format required by the LLM providers. The `generateSuggestions` function [src/lib/agents/suggestions/index.ts:18-36]() uses a system prompt (`suggestionGeneratorPrompt`) and the chat history to generate suggestions via the provided LLM.

**Sources:** [src/app/api/suggestions/route.ts:23-26](), [src/lib/actions.ts:1-22](), [src/lib/agents/suggestions/index.ts:18-36]()

### Weather API
**Route:** `POST /api/weather`
Fetches real-time weather from Open-Meteo. It maps Open-Meteo weather codes to Vane's internal icon set (e.g., `clear-day`, `cloudy-1-night`).

**Data Flow:**
1. **Frontend:** `WeatherWidget.tsx` attempts to get high-accuracy location via `navigator.geolocation`. If denied/prompted, it falls back to `getApproxLocation` (IP-based). [src/components/WeatherWidget.tsx:21-62]()
2. **Backend:** The route receives `lat`, `lng`, and `measureUnit`. [src/app/api/weather/route.ts:3-7]()
3. **External API:** Calls `api.open-meteo.com` with unit parameters. [src/app/api/weather/route.ts:18-21]()
4. **Mapping:** Converts `weather_code` to conditions like "Dense Drizzle" or "Thunderstorm" and assigns appropriate icons. [src/app/api/weather/route.ts:58-192]()

**Sources:** [src/app/api/weather/route.ts:18-192](), [src/components/WeatherWidget.tsx:21-95]()

### Discover API
**Route:** `GET /api/discover`
Provides a curated feed of news/blogs. It supports several topics: `tech`, `finance`, `art`, `sports`, and `entertainment`.

**Implementation Details:**
- **Topic Mapping:** Defines specific queries and authoritative domains for each topic (e.g., Tech uses `techcrunch.com`, `wired.com`). This mapping is stored in `websitesForTopic`. [src/app/api/discover/route.ts:3-24]()
- **Modes:** 
    - `normal`: Performs a broad search across all links/queries for a topic, deduplicates by URL, and shuffles results. [src/app/api/discover/route.ts:41-65]()
    - `preview`: Performs a single random search for quick loading. [src/app/api/discover/route.ts:66-77]()
- **Engine:** Uses `bing news` via `searchSearxng`. [src/app/api/discover/route.ts:48-50]()

**Sources:** [src/app/api/discover/route.ts:3-77]()

## File Upload API

The upload system handles document ingestion for RAG (Retrieval-Augmented Generation).

### Processing Flow

```mermaid
graph TD
    ClientUI["Client UI (Attach.tsx)"] --> FormDataCreation["Create FormData (files, embeddingModel)"]
    FormDataCreation --> APIRequest["POST /api/uploads"]

    subgraph Server
        APIRequest --> UploadsRoute["/api/uploads POST Handler"]
        UploadsRoute --> ModelRegistry["ModelRegistry.loadEmbeddingModel()"]
        ModelRegistry --> UploadManagerInit["UploadManager(embeddingModel)"]
        UploadManagerInit --> ProcessFiles["UploadManager.processFiles(files)"]
        ProcessFiles --> Response["Return processed file metadata"]
    end

    style ClientUI fill:#f9f,stroke:#333,stroke-width:2px
    style APIRequest fill:#bbf,stroke:#333,stroke-width:2px
    style UploadsRoute fill:#bbf,stroke:#333,stroke-width:2px
    style ModelRegistry fill:#ccf,stroke:#333,stroke-width:2px
    style UploadManagerInit fill:#ccf,stroke:#333,stroke-width:2px
    style ProcessFiles fill:#ccf,stroke:#333,stroke-width:2px
    style Response fill:#f9f,stroke:#333,stroke-width:2px
```

**Sources:** [src/app/api/uploads/route.ts:5-40](), [src/components/MessageInputActions/Attach.tsx:39-56]()

### Endpoint Details
- **Route:** `POST /api/uploads` [src/app/api/uploads/route.ts:5]()
- **Multipart Form:** Expects `files`, `embedding_model_key`, and `embedding_model_provider_id`. [src/app/api/uploads/route.ts:9-11]()
- **Backend:** Instantiates `UploadManager` with the selected embedding model and calls `processFiles`. [src/app/api/uploads/route.ts:22-28]()
- **Accepted Types:** `.pdf`, `.docx`, `.txt`. [src/components/MessageInputActions/Attach.tsx:126-127]()

**Sources:** [src/app/api/uploads/route.ts:5-40](), [src/components/MessageInputActions/Attach.tsx:122-132]()

### Frontend Integration
The `Attach` [src/components/MessageInputActions/Attach.tsx]() and `AttachSmall` [src/components/MessageInputActions/AttachSmall.tsx]() components manage the file upload state. They store `fileIds` and metadata in the `useChat` hook to be sent later with search/chat queries. The `handleChange` function in both components handles the file selection and initiates the upload process. [src/components/MessageInputActions/Attach.tsx:29-83](), [src/components/MessageInputActions/AttachSmall.tsx:20-74]()

**Sources:** [src/components/MessageInputActions/Attach.tsx:24-83](), [src/components/MessageInputActions/AttachSmall.tsx:15-74]()

## Location Services

Vane uses a tiered approach to geolocation to provide localized weather and search results:

1.  **Browser Geolocation:** `navigator.geolocation.getCurrentPosition` for high accuracy. [src/components/WeatherWidget.tsx:28-52]()
2.  **IP-based Fallback:** If browser access is denied or not available, `getApproxLocation` calls `free.freeipapi.com` to get an approximate location based on the user's IP address. [src/components/WeatherWidget.tsx:54-61](), [src/lib/actions.ts:24-36]()
3.  **Reverse Geocoding:** `api-bdc.io` is used to convert coordinates into a human-readable city name for the UI. [src/components/WeatherWidget.tsx:35-45]()

**Sources:** [src/components/WeatherWidget.tsx:21-62](), [src/lib/actions.ts:24-36]()

---

# Page: Frontend Components

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [next-env.d.ts](next-env.d.ts)
- [src/components/Chat.tsx](src/components/Chat.tsx)
- [src/components/MessageInput.tsx](src/components/MessageInput.tsx)

</details>



This document provides an overview of Vane's frontend architecture, focusing on the React component structure, state management patterns, and client-side data flow. The frontend is built with Next.js 14 using the App Router and implements real-time streaming updates through Server-Sent Events (SSE).

For detailed information about specific subsystems:
- Chat state management and message lifecycle: see [Chat Interface](#5.1)
- Message rendering with citations and blocks: see [Message Rendering](#5.2)
- Settings UI and model configuration: see [Settings and Configuration UI](#5.3)
- Widget components and empty states: see [Widgets and Empty States](#5.4)

## Architecture Overview

Vane's frontend follows a centralized state management pattern using React Context. The `useChat` hook provides a single source of truth for all chat-related state, while individual components handle presentation and user interaction. The architecture prioritizes real-time responsiveness through streaming updates and optimistic UI patterns.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Next.js Pages"
        HomePage["page.tsx<br/>Route: /"]
        ChatPage["c/[chatId]/page.tsx<br/>Route: /c/:chatId"]
    end
    
    subgraph "Context Provider"
        ChatProvider["ChatProvider<br/>Context boundary"]
        useChat["useChat()<br/>State hook"]
    end
    
    subgraph "Main Components"
        ChatWindow["ChatWindow<br/>Main container"]
        EmptyChat["EmptyChat<br/>Initial state"]
        Chat["Chat<br/>Conversation view"]
        Navbar["Navbar<br/>Top navigation"]
        Sidebar["Sidebar<br/>Navigation bar"]
    end
    
    subgraph "Message Components"
        MessageBox["MessageBox<br/>Individual message"]
        MessageBoxLoading["MessageBoxLoading<br/>Loading skeleton"]
        MessageInput["MessageInput<br/>Follow-up input"]
        EmptyChatMessageInput["EmptyChatMessageInput<br/>Initial input"]
    end
    
    subgraph "Input Actions"
        Optimization["Optimization<br/>Mode selector"]
        Sources["Sources<br/>Source selector"]
        Attach["Attach<br/>File upload"]
        ChatModelSelector["ChatModelSelector<br/>Model picker"]
    end
    
    HomePage --> Sidebar
    ChatPage --> Sidebar
    Sidebar --> ChatWindow
    
    ChatWindow --> ChatProvider
    ChatProvider --> useChat
    
    useChat --> ChatWindow
    ChatWindow --> EmptyChat
    ChatWindow --> Chat
    ChatWindow --> Navbar
    
    Chat --> MessageBox
    Chat --> MessageBoxLoading
    Chat --> MessageInput
    
    EmptyChat --> EmptyChatMessageInput
    
    MessageInput --> Attach
    EmptyChatMessageInput --> Optimization
    EmptyChatMessageInput --> Sources
    EmptyChatMessageInput --> ChatModelSelector
    EmptyChatMessageInput --> Attach
```

**Sources:**
- [src/components/Sidebar.tsx:29-134]()
- [src/components/ChatWindow.tsx:1-76]()
- [src/components/Chat.tsx:9-108]()
- [src/lib/hooks/useChat.tsx:270-842]()

## State Management with useChat

The `useChat` hook centralizes all chat-related state and provides a consistent interface for components to interact with chat functionality. It manages message history, streaming updates, model configuration, and file attachments. For details, see [Chat Interface](#5.1).

### ChatContext Interface

| State Property | Type | Purpose |
|----------------|------|---------|
| `messages` | `Message[]` | Raw message data from backend |
| `sections` | `Section[]` | Computed sections with parsed content |
| `chatHistory` | `[string, string][]` | Conversation history for LLM context |
| `files` | `File[]` | Attached files metadata |
| `sources` | `string[]` | Selected search sources (web, academic, etc.) |
| `optimizationMode` | `string` | Research mode (speed, balanced, quality) |
| `loading` | `boolean` | Message submission in progress |
| `messageAppeared` | `boolean` | First content block received |
| `isReady` | `boolean` | App initialized and ready |
| `chatModelProvider` | `ChatModelProvider` | Selected chat model |

**Sources:**
- [src/lib/hooks/useChat.tsx:31-62]()
- [src/lib/hooks/useChat.tsx:316-403]()

### Data Flow: User Input to UI Update

```mermaid
sequenceDiagram
    participant User
    participant Input["MessageInput"]
    participant Hook["useChat hook"]
    participant API["POST /api/chat"]
    participant SSE["SSE Stream"]
    participant Handler["getMessageHandler"]
    participant State["React State"]
    participant UI["MessageBox"]
    
    User->>Input: "Type message & submit"
    Input->>Hook: "sendMessage(content)"
    
    Note over Hook: "Create optimistic message"
    Hook->>State: "setMessages([...prev, newMsg])"
    State->>UI: "Render loading state"
    
    Hook->>API: "POST /api/chat"
    API-->>SSE: "Open SSE connection"
    
    loop "For each SSE event"
        SSE->>Handler: "data event"
        
        alt "type: 'block'"
            Handler->>State: "setMessages(add/update block)"
        else "type: 'updateBlock'"
            Handler->>State: "applyPatch(blockId, patch)"
        else "type: 'messageEnd'"
            Handler->>State: "setMessages(status='completed')"
            Handler->>State: "setLoading(false)"
        end
    end
    
    UI-->>User: "Display complete response"
```

**Sources:**
- [src/lib/hooks/useChat.tsx:714-806]()
- [src/lib/hooks/useChat.tsx:550-712]()
- [src/components/MessageInput.tsx:49-62]()

## Core Components

### ChatWindow

The root component that coordinates the overall chat interface. It handles three states: loading, error, and ready with conditional rendering based on message presence. It wraps the application logic in the `ChatProvider`.

**Sources:**
- [src/components/ChatWindow.tsx:36-76]()

### Chat Component

The `Chat` component, defined in [src/components/Chat.tsx](), is responsible for rendering the main conversation history. It iterates over the `sections` provided by the `useChat` hook to display individual `MessageBox` components. This component also manages the auto-scrolling behavior to keep the latest messages in view and dynamically adjusts the `MessageInput` width.

**Key Features:**
- Maps `sections` to `MessageBox` components [src/components/Chat.tsx:63-79]().
- Implements auto-scroll to the latest message via `messageEnd` ref [src/components/Chat.tsx:46-59]().
- Dynamically calculates `dividerWidth` to ensure the input field aligns with the chat content [src/components/Chat.tsx:17-44]().

**Sources:**
- [src/components/Chat.tsx:9-108]()

### MessageBox

The primary container for displaying an individual message and its associated metadata (sources, steps, answer, widgets). For details, see [Message Rendering](#5.2).

**Key Features:**
- **Markdown Rendering**: Uses `markdown-to-jsx` with custom overrides for `CodeBlock`, `Citation`, and `ThinkBox` [src/components/MessageBox.tsx:77-104]().
- **Source Display**: Renders source blocks at the top of the assistant's response [src/components/MessageBox.tsx:119-129]().
- **Research Steps**: Displays the internal thought process via `AssistantSteps` [src/components/MessageBox.tsx:131-144]().
- **Widget Dispatch**: Uses the `Renderer` component to display dynamic widgets (weather, stocks, etc.) [src/components/MessageBox.tsx:160]().

**Sources:**
- [src/components/MessageBox.tsx:42-234]()

### Message Input Components

Vane uses two distinct input components depending on context:

| Component | Usage | Features |
|-----------|-------|----------|
| `EmptyChatMessageInput` | Initial message in new chat | Multi-line textarea, all action buttons (Optimization, Sources, ModelSelector, Attach) |
| `MessageInput` | Follow-up messages | Adaptive single/multi-line mode, minimal UI (only Attach) [src/components/MessageInput.tsx:63-66]() |

The `MessageInput` component, located at [src/components/MessageInput.tsx](), handles user input for follow-up messages. It integrates with the `useChat` hook to send messages and manages its own internal state for the input field. It dynamically switches between single-line and multi-line modes based on content, and includes an `AttachSmall` component for file attachments.

**Sources:**
- [src/components/MessageInput.tsx:1-102]()

### Navbar and Sidebar

- **Sidebar**: Provides persistent navigation between Home, Discover, and Library [src/components/Sidebar.tsx:33-52](). It also contains the `SettingsButton` [src/components/Sidebar.tsx:104]().
- **Navbar**: Displays the current chat title and provides export options (Markdown, PDF) [src/components/Navbar.tsx:30-197]().

**Sources:**
- [src/components/Sidebar.tsx:29-134]()
- [src/components/Navbar.tsx:199-310]()

## Message State and Lifecycle

### Message and Section Types

The frontend distinguishes between raw message data and computed sections for rendering:

```typescript
// Raw message from backend
interface Message {
  messageId: string;
  chatId: string;
  backendId: string;
  query: string;
  responseBlocks: Block[];
  status: 'answering' | 'completed' | 'error';
  createdAt: Date;
}

// Computed section for rendering (derived via useMemo)
interface Section {
  message: Message;
  widgets: Widget[];
  parsedTextBlocks: string[];
  speechMessage: string;
  thinkingEnded: boolean;
}
```

**Sources:**
- [src/lib/hooks/useChat.tsx:22-29]()
- [src/lib/hooks/useChat.tsx:316-403]()

## Real-Time Streaming Updates

### SSE Event Handling

The `getMessageHandler` function processes SSE events. It uses RFC 6902 JSON patches for efficient partial updates to research blocks and message content.

| Event Type | Action |
|------------|--------|
| `block` | Appends a new data block to the message [src/lib/hooks/useChat.tsx:578-611](). |
| `updateBlock` | Applies a JSON patch to an existing block [src/lib/hooks/useChat.tsx:613-630](). |
| `messageEnd` | Finalizes the message and triggers follow-up suggestions [src/lib/hooks/useChat.tsx:645-699](). |

**Sources:**
- [src/lib/hooks/useChat.tsx:550-712]()

## Configuration Management

### Model Provider Selection

The frontend fetches available providers from the backend and manages user preferences in `localStorage`. For details, see [Settings and Configuration UI](#5.3).

- **Provider Sync**: `checkConfig` fetches active providers and validates stored selections [src/lib/hooks/useChat.tsx:80-172]().
- **Persistence**: Selections are saved to `localStorage` to persist across sessions [src/lib/hooks/useChat.tsx:463-471]().

**Sources:**
- [src/lib/hooks/useChat.tsx:80-172]()
- [src/lib/hooks/useChat.tsx:463-471]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [next-env.d.ts](next-env.d.ts)
- [src/app/c/[chatId]/page.tsx](src/app/c/[chatId]/page.tsx)
- [src/app/page.tsx](src/app/page.tsx)
- [src/components/Chat.tsx](src/components/Chat.tsx)
- [src/components/ChatWindow.tsx](src/components/ChatWindow.tsx)
- [src/components/EmptyChatMessageInput.tsx](src/components/EmptyChatMessageInput.tsx)
- [src/components/MessageInput.tsx](src/components/MessageInput.tsx)
- [src/components/MessageInputActions/ChatModelSelector.tsx](src/components/MessageInputActions/ChatModelSelector.tsx)
- [src/components/MessageInputActions/Optimization.tsx](src/components/MessageInputActions/Optimization.tsx)
- [src/components/ui/Loader.tsx](src/components/ui/Loader.tsx)
- [src/lib/hooks/useChat.tsx](src/lib/hooks/useChat.tsx)

</details>



This document describes the client-side chat interface system, focusing on the `useChat` hook, state management, and message lifecycle. The chat interface manages all client-side state for conversations, handles real-time streaming updates via Server-Sent Events (SSE), and coordinates user interactions with the backend. For information about how messages are rendered visually, see [5.2 Message Rendering](). For details about configuration UI components, see [5.3 Settings and Configuration UI]().

## Purpose and Scope

The chat interface is the primary state management layer for Vane's frontend, implemented as a React Context provider with a custom hook. It manages:

- Message history and chat state.
- Real-time streaming updates from the backend using Server-Sent Events.
- Model provider selection and persistence.
- Chat configuration including optimization mode, sources, and file attachments.
- Message send, rewrite, and resume operations.
- Reconnection to in-progress chats using backend session IDs.
- Local storage persistence for user preferences and model selections.

## Architecture Overview

### Component Hierarchy

The chat interface follows a provider-consumer pattern with centralized state management:

```mermaid
graph TB
    subgraph "React Application"
        App["App Root"]
        ChatProvider["ChatProvider (chatContext.Provider)"]
        ChatWindow["ChatWindow (src/components/ChatWindow.tsx)"]
        EmptyChat["EmptyChat (src/components/EmptyChat.tsx)"]
        Chat["Chat (src/components/Chat.tsx)"]
        MessageBox["MessageBox"]
        EmptyChatInput["EmptyChatMessageInput"]
        MessageInput["MessageInput"]
        Optimization["Optimization"]
        ModelSelector["ChatModelSelector"]
        Sources["Sources"]
        Attach["Attach"]
    end
    
    subgraph "State Management"
        useChat["useChat Hook (src/lib/hooks/useChat.tsx)"]
        chatContext["chatContext (React Context)"]
    end
    
    subgraph "Storage"
        LocalStorage["localStorage (chatModelKey, chatModelProviderId, embeddingModelKey, embeddingModelProviderId)"]
    end
    
    App --> ChatProvider
    ChatProvider --> ChatWindow
    ChatWindow --> EmptyChat
    ChatWindow --> Chat
    Chat --> MessageBox
    Chat --> MessageInput
    EmptyChat --> EmptyChatInput
    
    EmptyChatInput --> Optimization
    EmptyChatInput --> ModelSelector
    EmptyChatInput --> Sources
    EmptyChatInput --> Attach
    
    ChatProvider --> chatContext
    chatContext --> useChat
    
    EmptyChat -. "consumes" .-> useChat
    Chat -. "consumes" .-> useChat
    MessageInput -. "consumes" .-> useChat
    EmptyChatInput -. "consumes" .-> useChat
    Optimization -. "consumes" .-> useChat
    ModelSelector -. "consumes" .-> useChat
    
    useChat -. "reads/writes" .-> LocalStorage
    ChatProvider -. "reads/writes" .-> LocalStorage
```

**Sources:** [src/lib/hooks/useChat.tsx:241-268](), [src/components/ChatWindow.tsx:36-74](), [src/components/Chat.tsx:9-106](), [src/components/EmptyChatMessageInput.tsx:10-86](), [src/components/MessageInput.tsx:8-101]()

### Core State Structure

The `ChatContext` interface defines all state and operations available to components:

```mermaid
graph LR
    subgraph "ChatContext State"
        Messages["messages: Message[]"]
        Sections["sections: Section[]"]
        ChatHistory["chatHistory: [string, string][]"]
        Files["files: File[]"]
        FileIds["fileIds: string[]"]
        Sources["sources: string[]"]
        ChatId["chatId: string | undefined"]
        OptMode["optimizationMode: string"]
        Loading["loading: boolean"]
        MessageAppeared["messageAppeared: boolean"]
        ResearchEnded["researchEnded: boolean"]
        IsReady["isReady: boolean"]
        HasError["hasError: boolean"]
        NotFound["notFound: boolean"]
        ChatModel["chatModelProvider: ChatModelProvider"]
        EmbedModel["embeddingModelProvider: EmbeddingModelProvider"]
    end
    
    subgraph "ChatContext Operations"
        SendMessage["sendMessage(message, messageId?, rewrite?)"]
        Rewrite["rewrite(messageId)"]
        SetSources["setSources(sources)"]
        SetFiles["setFiles(files)"]
        SetOptMode["setOptimizationMode(mode)"]
        SetChatModel["setChatModelProvider(provider)"]
        SetEmbedModel["setEmbeddingModelProvider(provider)"]
    end
```

**Sources:** [src/lib/hooks/useChat.tsx:31-62]()

## State Management

### ChatProvider Implementation

The `ChatProvider` component manages all chat state and provides it via React Context:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `messages` | `Message[]` | Full message history with response blocks [src/components/ChatWindow.tsx:18-23](). |
| `sections` | `Section[]` | Derived from messages, includes parsed text and widgets [src/lib/hooks/useChat.tsx:22-29](). |
| `chatHistory` | `[string, string][]` | LLM-format history (human/assistant pairs) [src/lib/hooks/useChat.tsx:34](). |
| `files` | `File[]` | Attached file metadata [src/lib/hooks/useChat.tsx:64-68](). |
| `sources` | `string[]` | Selected search sources [src/lib/hooks/useChat.tsx:37](). |
| `optimizationMode` | `string` | Speed/balanced/quality selection [src/lib/hooks/useChat.tsx:39](). |
| `loading` | `boolean` | Whether a message is being processed [src/lib/hooks/useChat.tsx:41](). |
| `messageAppeared` | `boolean` | Whether response content has appeared [src/lib/hooks/useChat.tsx:43](). |
| `isReady` | `boolean` | Whether app is ready to send messages [src/lib/hooks/useChat.tsx:44](). |

**Sources:** [src/lib/hooks/useChat.tsx:270-313]()

### Section Derivation

The `sections` array is a memoized computation that transforms raw messages into renderable sections for the `MessageBox` component:

```mermaid
graph TD
    Messages["messages: Message[]"]
    UseMemo["useMemo(() => ...)"]
    
    subgraph "Processing Each Message"
        ExtractText["Extract text blocks (block.type === 'text')"]
        ProcessCitations["Process citations [1,2,3] -> &lt;citation&gt; tags"]
        ExtractWidgets["Extract widgets (block.type === 'widget')"]
        ExtractSuggestions["Extract suggestions (block.type === 'suggestion')"]
        ParseThinking["Parse &lt;think&gt; tags"]
    end
    
    Section["Section { message, parsedTextBlocks, speechMessage, thinkingEnded, suggestions, widgets }"]
    
    Messages --> UseMemo
    UseMemo --> ExtractText
    ExtractText --> ProcessCitations
    ProcessCitations --> ExtractWidgets
    ExtractWidgets --> ExtractSuggestions
    ExtractSuggestions --> ParseThinking
    ParseThinking --> Section
```

**Sources:** [src/lib/hooks/useChat.tsx:316-403]()

The citation processing converts numeric references in text blocks into HTML `<citation>` tags using regex matching against available sources.

**Sources:** [src/lib/hooks/useChat.tsx:333-391]()

## Configuration Management

### Provider Configuration Check

The `checkConfig` function initializes model providers on app load by checking `localStorage` and validating against the `/api/providers` endpoint:

```mermaid
sequenceDiagram
    participant App
    participant checkConfig
    participant LocalStorage
    participant API as "GET /api/providers"
    participant State
    
    App->>checkConfig: On mount
    checkConfig->>LocalStorage: Get saved provider IDs & model keys
    checkConfig->>API: Fetch available providers
    API-->>checkConfig: providers: MinimalProvider[]
    
    alt Providers available
        checkConfig->>checkConfig: Find chat model provider (saved or first available)
        checkConfig->>checkConfig: Find embedding model provider (saved or first available)
        checkConfig->>LocalStorage: Save validated keys
        checkConfig->>State: setChatModelProvider()
        checkConfig->>State: setEmbeddingModelProvider()
        checkConfig->>State: setIsConfigReady(true)
    else No providers
        checkConfig->>checkConfig: throw Error
        checkConfig->>State: setHasError(true)
    end
```

**Sources:** [src/lib/hooks/useChat.tsx:80-172]()

### Optimization Mode Selection

The optimization mode controls research depth and is selected via the `Optimization` component. Modes include `speed`, `balanced`, and `quality`.

**Sources:** [src/components/MessageInputActions/Optimization.tsx:13-37]()

## Message Lifecycle

### Sending a Message

The `sendMessage` function orchestrates the complete message send flow, including generating IDs, updating local state, and initiating the streaming request:

```mermaid
sequenceDiagram
    participant User
    participant sendMessage
    participant State
    participant API as "POST /api/chat"
    participant Reader as "ReadableStreamReader"
    participant Handler as "messageHandler"
    
    User->>sendMessage: sendMessage(message)
    sendMessage->>State: setLoading(true)
    sendMessage->>State: setResearchEnded(false)
    
    Note over sendMessage: Generate messageId & backendId
    sendMessage->>State: setMessages([...prev, newMessage])
    
    sendMessage->>API: POST with content, history, models, optimizationMode
    
    API-->>Reader: SSE stream
    
    loop For each SSE chunk
        Reader->>Reader: Decode UTF-8 & Parse JSON
        Reader->>Handler: messageHandler(json)
        Handler->>State: Update message blocks via RFC6902 Patch
    end
    
    Reader-->>sendMessage: Stream complete
```

**Sources:** [src/lib/hooks/useChat.tsx:714-806]()

### Message Status Flow

Messages transition through distinct status states defined in the `Message` interface:

| Status | Trigger |
|--------|---------|
| `answering` | `sendMessage` called and request initiated. |
| `completed` | `messageEnd` SSE event received. |
| `error` | `error` SSE event received or fetch failure. |

**Sources:** [src/components/ChatWindow.tsx:22-23](), [src/lib/hooks/useChat.tsx:560-689]()

## Real-Time Streaming

### SSE Event Handling

The `getMessageHandler` function creates a handler for various SSE event types:

- **`error`**: Sets message status to error and stops loading. [src/lib/hooks/useChat.tsx:560-569]()
- **`researchComplete`**: Updates `researchEnded` state. [src/lib/hooks/useChat.tsx:571-574]()
- **`block`**: Appends or replaces a specific content block. [src/lib/hooks/useChat.tsx:576-611]()
- **`updateBlock`**: Applies a JSON patch to an existing block using `rfc6902`. [src/lib/hooks/useChat.tsx:613-630]()
- **`messageEnd`**: Marks message as completed and triggers suggestions. [src/lib/hooks/useChat.tsx:632-706]()

### Reconnection to In-Progress Chats

When loading a chat where the last message is still in `answering` status, the client attempts to resume the stream via the `/api/reconnect/{backendId}` endpoint.

**Sources:** [src/lib/hooks/useChat.tsx:408-461]()

## Integration with UI Components

### ChatWindow Orchestration

The `ChatWindow` component acts as the primary layout controller, checking `isReady`, `hasError`, and `notFound` states from `useChat`:

```mermaid
graph TD
    ChatWindow["ChatWindow (src/components/ChatWindow.tsx)"]
    IsReady{"isReady?"}
    HasError{"hasError?"}
    NotFound{"notFound?"}
    MessagesExist{"messages.length > 0?"}
    
    ErrorState["Error UI"]
    NotFoundState["404 Error"]
    Loader["Loader Component"]
    EmptyChat["EmptyChat (src/components/EmptyChat.tsx)"]
    Chat["Chat (src/components/Chat.tsx)"]
    
    ChatWindow --> IsReady
    IsReady -->|false| Loader
    IsReady -->|true| HasError
    HasError -->|true| ErrorState
    HasError -->|false| NotFound
    NotFound -->|true| NotFoundState
    NotFound -->|false| MessagesExist
    MessagesExist -->|false| EmptyChat
    MessagesExist -->|true| Chat
```

**Sources:** [src/components/ChatWindow.tsx:36-74]()

### Input Handling

Vane uses two distinct input components:
1. **`EmptyChatMessageInput`**: Centered input for new chats, includes full configuration (Model, Optimization, Attachments). [src/components/EmptyChatMessageInput.tsx:10-88]()
2. **`MessageInput`**: Bottom-fixed input for active conversations, supports single/multi-line modes. [src/components/MessageInput.tsx:8-101]()

**Sources:** [src/components/EmptyChatMessageInput.tsx:10-88](), [src/components/MessageInput.tsx:8-101]()

---

# Page: Message Rendering

# Message Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/AssistantSteps.tsx](src/components/AssistantSteps.tsx)
- [src/components/MessageActions/Copy.tsx](src/components/MessageActions/Copy.tsx)
- [src/components/MessageActions/Rewrite.tsx](src/components/MessageActions/Rewrite.tsx)
- [src/components/MessageBox.tsx](src/components/MessageBox.tsx)
- [src/components/MessageRenderer/Citation.tsx](src/components/MessageRenderer/Citation.tsx)
- [src/components/MessageRenderer/CodeBlock/CodeBlockDarkTheme.ts](src/components/MessageRenderer/CodeBlock/CodeBlockDarkTheme.ts)
- [src/components/MessageRenderer/CodeBlock/CodeBlockLightTheme.ts](src/components/MessageRenderer/CodeBlock/CodeBlockLightTheme.ts)
- [src/components/MessageRenderer/CodeBlock/index.tsx](src/components/MessageRenderer/CodeBlock/index.tsx)
- [src/components/MessageSources.tsx](src/components/MessageSources.tsx)
- [src/components/Navbar.tsx](src/components/Navbar.tsx)
- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/components/ThinkBox.tsx](src/components/ThinkBox.tsx)

</details>





## Purpose and Scope

This document describes how Vane renders chat messages in the user interface, including the display of text content, citations, sources, research progress, widgets, and interactive elements. The message rendering system transforms structured block data from the backend into a rich, interactive UI.

For information about chat state management and message lifecycle, see [Chat Interface](5.1). For widget-specific implementation details, see [Widgets and Empty States](5.4).

---

## Block-Based Message Architecture

Vane uses a **block-based architecture** for message rendering. Each message consists of multiple typed blocks that are emitted by the backend and rendered by the frontend. This allows for incremental streaming updates and complex message structures.

### Block Type Hierarchy

```mermaid
graph TB
    Block["Block (Union Type)"]
    
    TextBlock["TextBlock"]
    SourceBlock["SourceBlock"]
    SuggestionBlock["SuggestionBlock"]
    WidgetBlock["WidgetBlock"]
    ResearchBlock["ResearchBlock"]
    
    Block --> TextBlock
    Block --> SourceBlock
    Block --> SuggestionBlock
    Block --> WidgetBlock
    Block --> ResearchBlock
    
    TextBlock --> TextData["data: string"]
    SourceBlock --> SourceData["data: Chunk[]"]
    SuggestionBlock --> SuggestionData["data: string[]"]
    WidgetBlock --> WidgetData["data: {widgetType, params}"]
    ResearchBlock --> ResearchData["data: {subSteps[]}"]
    
    ResearchData --> ReasoningStep["ReasoningResearchBlock"]
    ResearchData --> SearchingStep["SearchingResearchBlock"]
    ResearchData --> SearchResults["SearchResultsResearchBlock"]
    ResearchData --> ReadingStep["ReadingResearchBlock"]
    ResearchData --> UploadSearching["UploadSearchingResearchBlock"]
    ResearchData --> UploadResults["UploadSearchResultsResearchBlock"]
```

**Block Type Definitions**

| Block Type | Purpose | Data Structure |
|------------|---------|----------------|
| `TextBlock` | Contains markdown-formatted answer text | `{id: string, type: 'text', data: string}` |
| `SourceBlock` | Contains citation sources with metadata | `{id: string, type: 'source', data: Chunk[]}` |
| `SuggestionBlock` | Contains follow-up question suggestions | `{id: string, type: 'suggestion', data: string[]}` |
| `WidgetBlock` | Contains widget data (weather, stocks, etc.) | `{id: string, type: 'widget', data: {widgetType, params}}` |
| `ResearchBlock` | Contains research progress with sub-steps | `{id: string, type: 'research', data: {subSteps[]}}` |

Sources: [src/components/MessageBox.tsx:66-71](), [src/components/AssistantSteps.tsx:13-14]()

---

## MessageBox Component Structure

The `MessageBox` component is the primary container for rendering a message and all its associated blocks. It receives a `Section` object that contains the parsed message data.

### Component Layout

```mermaid
graph TB
    MessageBox["MessageBox Component<br/>src/components/MessageBox.tsx"]
    
    QueryHeader["Query Header<br/>(User Question)"]
    LeftColumn["Left Column<br/>(9/12 width)"]
    RightColumn["Right Column<br/>(3/12 width)"]
    
    MessageBox --> QueryHeader
    MessageBox --> LeftColumn
    MessageBox --> RightColumn
    
    LeftColumn --> SourcesSection["Sources Section<br/>(MessageSources)"]
    LeftColumn --> ResearchSection["Research Progress<br/>(AssistantSteps)"]
    LeftColumn --> WidgetsSection["Widgets Section<br/>(Renderer)"]
    LeftColumn --> AnswerSection["Answer Section<br/>(Markdown + Citations)"]
    LeftColumn --> ActionsSection["Actions<br/>(Copy, Rewrite, TTS)"]
    LeftColumn --> SuggestionsSection["Related Suggestions"]
    
    RightColumn --> ImageSearch["SearchImages"]
    RightColumn --> VideoSearch["SearchVideos"]
```

**Component Props**

```typescript
{
  section: Section;           // Contains message and parsed blocks
  sectionIndex: number;       // Index in chat history
  dividerRef?: MutableRefObject<HTMLDivElement | null>;
  isLast: boolean;           // Whether this is the most recent message
}
```

Sources: [src/components/MessageBox.tsx:42-52]()

### Section Data Structure

The `Section` object processed by `MessageBox` contains the message state and extracted block data:

| Property | Type | Description |
|----------|------|-------------|
| `message` | `Message` | Raw message with `responseBlocks` array |
| `parsedTextBlocks` | `string[]` | Extracted text blocks joined for display |
| `speechMessage` | `string` | Text prepared for text-to-speech |
| `thinkingEnded` | `boolean` | Whether reasoning has completed |
| `widgets` | `Widget[]` | Parsed widget data for rendering |
| `suggestions` | `string[]` | Follow-up question suggestions |

Sources: [src/components/MessageBox.tsx:23](), [src/components/MessageBox.tsx:62-64]()

---

## Text and Markdown Rendering

The answer text is rendered using the `markdown-to-jsx` library with custom overrides for citations and special tags.

### Markdown Processing Flow

```mermaid
graph LR
    TextBlocks["Text Blocks<br/>(from responseBlocks)"]
    JoinBlocks["Join blocks with \\n\\n"]
    MarkdownComponent["Markdown Component<br/>markdown-to-jsx"]
    CustomRules["Custom Render Rules"]
    OutputHTML["Rendered HTML"]
    
    TextBlocks --> JoinBlocks
    JoinBlocks --> MarkdownComponent
    MarkdownComponent --> CustomRules
    CustomRules --> OutputHTML
    
    CustomRules --> ThinkTag["&lt;think&gt; → ThinkTagProcessor<br/>(ThinkBox)"]
    CustomRules --> CitationTag["&lt;citation&gt; → Citation"]
    CustomRules --> CodeBlockRule["Code blocks → CodeBlock"]
```

### Custom Markdown Overrides

The `markdownOverrides` configuration defines how specific markdown nodes and custom HTML-like tags are handled:

**1. Render Rules** - Custom processing for code nodes:
```typescript
renderRule(next, node, renderChildren, state) {
  if (node.type === RuleType.codeInline) {
    return `\`${node.text}\``;
  }
  if (node.type === RuleType.codeBlock) {
    return <CodeBlock key={state.key} language={node.lang || ''}>{node.text}</CodeBlock>;
  }
  return next();
}
```

**2. Component Overrides** - Custom React components for special tags:

| Tag | Component | Purpose |
|-----|-----------|---------|
| `<think>` | `ThinkTagProcessor` | Displays reasoning content in a `ThinkBox` |
| `<citation>` | `Citation` | Renders inline citation references |

Sources: [src/components/MessageBox.tsx:77-104](), [src/components/MessageBox.tsx:30-40]()

### Code Block Rendering

The `CodeBlock` component provides syntax highlighting and a copy-to-clipboard feature:
- Uses `react-syntax-highlighter` for multi-language support [src/components/MessageRenderer/CodeBlock/index.tsx:6-11]().
- Dynamically switches between `darkTheme` [src/components/MessageRenderer/CodeBlock/CodeBlockDarkTheme.ts]() and `lightTheme` [src/components/MessageRenderer/CodeBlock/CodeBlockLightTheme.ts]() based on the user's system preference via `next-themes` [src/components/MessageRenderer/CodeBlock/index.tsx:20-32]().
- Includes a copy button that uses `navigator.clipboard.writeText` [src/components/MessageRenderer/CodeBlock/index.tsx:36-55]().

Sources: [src/components/MessageRenderer/CodeBlock/index.tsx:1-67](), [src/components/MessageRenderer/CodeBlock/CodeBlockDarkTheme.ts](), [src/components/MessageRenderer/CodeBlock/CodeBlockLightTheme.ts]()

---

## Citation System

Citations are rendered inline within the answer text using a custom `<citation>` tag that maps to the `Citation` component.

### Citation Component Integration

The `Citation` component renders as a small, superscript-style link:
```typescript
const Citation = ({ href, children }) => {
  return (
    <a href={href} target="_blank" className="bg-light-secondary dark:bg-dark-secondary px-1 rounded ml-1 no-underline text-xs text-black/70 dark:text-white/70 relative">
      {children}
    </a>
  );
};
```

Sources: [src/components/MessageRenderer/Citation.tsx:1-19](), [src/components/MessageBox.tsx:100-102]()

---

## Source Display

Sources are displayed as interactive cards using the `MessageSources` component. Sources come from `SourceBlock` entries in the message's `responseBlocks`.

### Source Extraction and Display

Sources are extracted from the `responseBlocks` of the message:
```typescript
const sourceBlocks = section.message.responseBlocks.filter(
  (block): block is typeof block & { type: 'source' } => block.type === 'source',
);
const sources = sourceBlocks.flatMap((block) => block.data);
```

### Source Card Structure

Each source card displays:
- **Favicon**: Fetched via Google's favicon service for URLs, or a local `File` icon for uploaded documents [src/components/MessageSources.tsx:40-52]().
- **Title**: The title of the source, truncated if too long [src/components/MessageSources.tsx:35-37]().
- **Domain/Label**: Extracted domain name or "Uploaded File" for file IDs [src/components/MessageSources.tsx:53-57]().
- **Index**: The numerical index of the source [src/components/MessageSources.tsx:59-62]().

If there are more than 3 sources, a "View more" button opens a modal dialog showing the full list [src/components/MessageSources.tsx:66-96]().

Sources: [src/components/MessageBox.tsx:66-71](), [src/components/MessageSources.tsx:1-146]()

---

## Research Progress Rendering

Research progress is displayed using the `AssistantSteps` component, which renders the sub-steps from a `ResearchBlock` in an expandable/collapsible format.

### Research Block Processing

```mermaid
graph TB
    FilterResearch["Filter responseBlocks<br/>type === 'research'"]
    CheckSubSteps["Check subSteps.length > 0"]
    RenderSteps["Render AssistantSteps<br/>component"]
    
    FilterResearch --> CheckSubSteps
    CheckSubSteps -->|Has steps| RenderSteps
    CheckSubSteps -->|No steps| SkipRender["Skip rendering"]
    
    RenderSteps --> Header["Collapsible Header<br/>'Research Progress (N steps)'"]
    RenderSteps --> StepsList["Sub-steps List<br/>(expandable)"]
```

### Research Sub-Step Types

The UI dynamically adjusts icons and titles based on the `step.type`:

| Sub-Step Type | Icon | Title Format |
|---------------|------|--------------|
| `reasoning` | Brain | "Thinking..." / "Thinking" |
| `searching` | Search | "Searching N queries" |
| `search_results` | FileText | "Found N results" |
| `reading` | BookSearch | "Reading N sources" |
| `upload_searching` | Search | "Scanning your uploaded documents" |
| `upload_search_results` | FileText | "Reading N documents" |

Sources: [src/components/AssistantSteps.tsx:16-53](), [src/components/AssistantSteps.tsx:109-169]()

---

## Reasoning and Thinking Process

Reasoning content (often produced by models like DeepSeek-R1 or O1) is handled by the `ThinkBox` component.

- **Auto-expansion**: The `ThinkBox` is automatically expanded while the model is thinking and collapses once `thinkingEnded` is true [src/components/ThinkBox.tsx:14-20]().
- **Styling**: Rendered in a distinct purple-themed box with a `BrainCircuit` icon to differentiate it from the final answer [src/components/ThinkBox.tsx:23-34]().
- **Markdown Integration**: The markdown processor converts `<think>` tags directly into `ThinkBox` instances [src/components/MessageBox.tsx:30-40]().

Sources: [src/components/ThinkBox.tsx:1-51](), [src/components/MessageBox.tsx:94-99]()

---

## Message Actions

Interactive actions are available for each message once rendering is complete.

### Copy Functionality

The `Copy` component allows users to copy the message text along with a formatted citations list:
1. Filters for `source` blocks [src/components/MessageActions/Copy.tsx:19-21]().
2. Formats the final string to include the answer followed by a numbered list of citation URLs or filenames [src/components/MessageActions/Copy.tsx:23-34]().
3. Uses `navigator.clipboard.writeText` to copy the content [src/components/MessageActions/Copy.tsx:36]().

### Rewrite and Speech

- **Rewrite**: Triggers the `rewrite` function from the chat hook for a specific `messageId` [src/components/MessageActions/Rewrite.tsx:12]().
- **Text-to-Speech (TTS)**: Uses `react-text-to-speech` to read the `speechMessage` (text content stripped of markdown metadata) [src/components/MessageBox.tsx:75](), [src/components/MessageBox.tsx:200-216]().

Sources: [src/components/MessageActions/Copy.tsx:7-45](), [src/components/MessageActions/Rewrite.tsx:3-20](), [src/components/MessageBox.tsx:191-218]()

---

## Export Functionality

Users can export the entire chat conversation from the `Navbar` component in Markdown or PDF formats.

### Markdown Export

The `exportAsMarkdown` function iterates through all chat `sections` and builds a structured document:
- Includes timestamps for each message [src/components/Navbar.tsx:41]().
- Uses block quotes (`>`) for user and assistant content [src/components/Navbar.tsx:42](), [src/components/Navbar.tsx:49-53]().
- Appends a "Citations" section at the end of each message if sources are present [src/components/Navbar.tsx:65-70]().

### PDF Export

The `exportAsPDF` function uses the `jsPDF` library to generate a paginated document:
- Configures fonts and colors for a professional layout [src/components/Navbar.tsx:83-93]().
- Handles multi-page text wrapping using `doc.splitTextToSize` [src/components/Navbar.tsx:109](), [src/components/Navbar.tsx:145-148]().
- Automatically adds new pages when the Y-coordinate exceeds the page height [src/components/Navbar.tsx:96-99]().

Sources: [src/components/Navbar.tsx:30-197]()

---

# Page: Settings and Configuration UI

# Settings and Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/MessageInputActions/Sources.tsx](src/components/MessageInputActions/Sources.tsx)
- [src/components/Settings/Sections/Models/AddModelDialog.tsx](src/components/Settings/Sections/Models/AddModelDialog.tsx)
- [src/components/Settings/Sections/Models/AddProviderDialog.tsx](src/components/Settings/Sections/Models/AddProviderDialog.tsx)
- [src/components/Settings/Sections/Models/DeleteProviderDialog.tsx](src/components/Settings/Sections/Models/DeleteProviderDialog.tsx)
- [src/components/Settings/Sections/Models/ModelProvider.tsx](src/components/Settings/Sections/Models/ModelProvider.tsx)
- [src/components/Settings/Sections/Models/ModelSelect.tsx](src/components/Settings/Sections/Models/ModelSelect.tsx)
- [src/components/Settings/Sections/Models/Section.tsx](src/components/Settings/Sections/Models/Section.tsx)
- [src/components/Settings/Sections/Models/UpdateProviderDialog.tsx](src/components/Settings/Sections/Models/UpdateProviderDialog.tsx)
- [src/components/Settings/Sections/Personalization.tsx](src/components/Settings/Sections/Personalization.tsx)
- [src/components/Settings/Sections/Preferences.tsx](src/components/Settings/Sections/Preferences.tsx)
- [src/components/Settings/Sections/Search.tsx](src/components/Settings/Sections/Search.tsx)
- [src/components/Settings/SettingsButton.tsx](src/components/Settings/SettingsButton.tsx)
- [src/components/Settings/SettingsDialogue.tsx](src/components/Settings/SettingsDialogue.tsx)
- [src/components/Settings/SettingsField.tsx](src/components/Settings/SettingsField.tsx)
- [src/components/ui/Select.tsx](src/components/ui/Select.tsx)

</details>





## Purpose and Scope

This page documents the Settings UI system, which provides the user interface for configuring Vane's behavior, managing AI model provider connections, and customizing preferences. The Settings interface is implemented as a modal dialog with multiple sections for different configuration categories.

For information about the backend configuration API endpoints, see [Configuration API](#4.3). For details on how model selections are used in chat sessions, see [Chat Interface](#5.1).

---

## Settings Dialog Architecture

The Settings UI is centered around the `SettingsDialogue` component [src/components/Settings/SettingsDialogue.tsx:57-222](), which implements a full-screen modal dialog with section-based navigation. The dialog structure consists of:

- **Desktop Navigation**: A left sidebar with section buttons [src/components/Settings/SettingsDialogue.tsx:119-166]()
- **Mobile Navigation**: A dropdown selector for section switching [src/components/Settings/SettingsDialogue.tsx:168-192]()
- **Content Area**: Dynamic section rendering with section-specific components [src/components/Settings/SettingsDialogue.tsx:193-211]()

### Component Hierarchy

```mermaid
graph TB
    SettingsButton["SettingsButton"]
    SettingsDialogue["SettingsDialogue<br/>(src/components/Settings/SettingsDialogue.tsx)"]
    
    subgraph "Section Components"
        Preferences["Preferences<br/>(src/components/Settings/Sections/Preferences.tsx)"]
        Personalization["Personalization<br/>(src/components/Settings/Sections/Personalization.tsx)"]
        ModelsSection["Models Section<br/>(src/components/Settings/Sections/Models/Section.tsx)"]
        SearchSection["Search Section<br/>(src/components/Settings/Sections/Search.tsx)"]
    end
    
    subgraph "Models Section Subcomponents"
        ModelSelect["ModelSelect<br/>(src/components/Settings/Sections/Models/ModelSelect.tsx)"]
        AddProvider["AddProviderDialog<br/>(src/components/Settings/Sections/Models/AddProviderDialog.tsx)"]
        ModelProvider["ModelProvider<br/>(src/components/Settings/Sections/Models/ModelProvider.tsx)"]
        UpdateProvider["UpdateProviderDialog<br/>(src/components/Settings/Sections/Models/UpdateProviderDialog.tsx)"]
        DeleteProvider["DeleteProviderDialog<br/>(src/components/Settings/Sections/Models/DeleteProviderDialog.tsx)"]
        AddModel["AddModelDialog<br/>(src/components/Settings/Sections/Models/AddModelDialog.tsx)"]
    end
    
    subgraph "UI Primitives"
        SettingsField["SettingsField<br/>(src/components/Settings/SettingsField.tsx)"]
        SelectComponent["Select<br/>(src/components/ui/Select.tsx)"]
        LoaderComponent["Loader<br/>(src/components/ui/Loader.tsx)"]
    end
    
    SettingsButton --> SettingsDialogue
    
    SettingsDialogue --> Preferences
    SettingsDialogue --> Personalization
    SettingsDialogue --> ModelsSection
    SettingsDialogue --> SearchSection
    
    Preferences --> SettingsField
    Personalization --> SettingsField
    
    ModelsSection --> ModelSelect
    ModelsSection --> AddProvider
    ModelsSection --> ModelProvider
    
    ModelProvider --> UpdateProvider
    ModelProvider --> DeleteProvider
    ModelProvider --> AddModel
    
    ModelSelect --> SelectComponent
    AddProvider --> SelectComponent
    SettingsDialogue --> LoaderComponent
```

**Sources:** [src/components/Settings/SettingsDialogue.tsx:1-222](), [src/components/Settings/Sections/Models/Section.tsx:1-91](), [src/components/Settings/SettingsField.tsx:1-378]()

### Settings Sections Configuration

The dialog supports four predefined sections, defined in [src/components/Settings/SettingsDialogue.tsx:22-55]():

| Section Key | Name | Icon | Component | Description |
|------------|------|------|-----------|-------------|
| `preferences` | Preferences | `Sliders` | `Preferences` | Application preferences and behavior settings |
| `personalization` | Personalization | `ToggleRight` | `Personalization` | Model behavior and tone customization |
| `models` | Models | `BrainCog` | `Models` | AI provider connections and model management |
| `search` | Search | `Search` | `SearchSection` | Search engine and research settings |

**Sources:** [src/components/Settings/SettingsDialogue.tsx:22-55]()

### Configuration Loading Flow

When the dialog opens, it fetches configuration from the server:

```mermaid
sequenceDiagram
    participant User
    participant SettingsDialogue
    participant ConfigAPI as "GET /api/config"
    
    User->>SettingsDialogue: "Click settings button"
    SettingsDialogue->>SettingsDialogue: "setIsOpen(true)"
    SettingsDialogue->>ConfigAPI: "Fetch config"
    
    Note over ConfigAPI: "Retrieves values and UI field definitions"
    
    ConfigAPI-->>SettingsDialogue: "{ values, fields }"
    SettingsDialogue->>SettingsDialogue: "setConfig(data)"
    SettingsDialogue->>SettingsDialogue: "setIsLoading(false)"
    SettingsDialogue-->>User: "Display settings UI"
```

**Sources:** [src/components/Settings/SettingsDialogue.tsx:74-96]()

---

## Model Provider Management

The Models section provides CRUD operations for managing AI provider connections. Each provider (OpenAI, Anthropic, Ollama, etc.) stores API credentials and configured models.

### Provider Data Structure

Each provider in the configuration has the following structure:

```typescript
type ConfigModelProvider = {
  id: string;              // Unique identifier
  type: string;            // Provider type (e.g., "openai", "anthropic")
  name: string;            // User-defined name
  config: Record<string, any>;  // Provider-specific configuration
  chatModels: Array<{ key: string; name: string }>;
  embeddingModels: Array<{ key: string; name: string }>;
}
```

**Sources:** [src/lib/config/types.ts]() (referenced in [src/components/Settings/Sections/Models/ModelProvider.tsx:1-2]())

### Add Provider Flow

The `AddProvider` component [src/components/Settings/Sections/Models/AddProviderDialog.tsx:19-216]() enables users to create new provider connections:

```mermaid
sequenceDiagram
    participant User
    participant AddProvider as "AddProviderDialog"
    participant ProvidersAPI as "POST /api/providers"
    participant State as "React State (setProviders)"
    
    User->>AddProvider: "Click 'Add Connection'"
    AddProvider->>AddProvider: "setOpen(true)"
    
    User->>AddProvider: "Select provider type"
    Note over AddProvider: "Dynamically loads fields from providerConfigMap"
    
    User->>AddProvider: "Fill connection name + config"
    User->>AddProvider: "Submit form"
    
    AddProvider->>ProvidersAPI: "POST { type, name, config }"
    ProvidersAPI-->>AddProvider: "{ provider: ConfigModelProvider }"
    
    AddProvider->>State: "setProviders([...prev, data])"
    AddProvider->>AddProvider: "toast.success()"
```

**Sources:** [src/components/Settings/Sections/Models/AddProviderDialog.tsx:61-93](), [src/components/Settings/Sections/Models/AddProviderDialog.tsx:164-189]()

### Update Provider Flow

The `UpdateProvider` component [src/components/Settings/Sections/Models/UpdateProviderDialog.tsx:12-188]() allows editing existing provider configurations. It initializes form fields with existing values [src/components/Settings/Sections/Models/UpdateProviderDialog.tsx:26-37]() and preserves unchanged fields during updates via a `PATCH` request [src/components/Settings/Sections/Models/UpdateProviderDialog.tsx:43-52]().

**Sources:** [src/components/Settings/Sections/Models/UpdateProviderDialog.tsx:26-78]()

### Delete Provider Flow

The `DeleteProvider` component [src/components/Settings/Sections/Models/DeleteProviderDialog.tsx:8-119]() handles provider removal with confirmation. It issues a `DELETE` request to `/api/providers/:id` [src/components/Settings/Sections/Models/DeleteProviderDialog.tsx:22-27]() and removes the provider from the local state [src/components/Settings/Sections/Models/DeleteProviderDialog.tsx:33-35]().

**Sources:** [src/components/Settings/Sections/Models/DeleteProviderDialog.tsx:18-44]()

### Model Provider Display Component

The `ModelProvider` component [src/components/Settings/Sections/Models/ModelProvider.tsx:11-224]() displays individual provider cards with model lists. It handles three display states for model lists:
1. **Error state**: Shows error message when `model.key === 'error'` [src/components/Settings/Sections/Models/ModelProvider.tsx:124-133]()
2. **Empty state**: Shows placeholder when no models are configured [src/components/Settings/Sections/Models/ModelProvider.tsx:134-140]()
3. **Populated state**: Shows model badges with delete buttons [src/components/Settings/Sections/Models/ModelProvider.tsx:141-161]()

**Sources:** [src/components/Settings/Sections/Models/ModelProvider.tsx:69-74](), [src/components/Settings/Sections/Models/ModelProvider.tsx:124-161]()

---

## Model Selection Interface

The `ModelSelect` component [src/components/Settings/Sections/Models/ModelSelect.tsx:7-98]() provides dropdown selectors for choosing active chat and embedding models. Model selections are stored in `localStorage` and synchronized with the `useChat` hook [src/components/Settings/Sections/Models/ModelSelect.tsx:20]().

### LocalStorage Keys for Model Selections

| Key | Purpose |
|-----|---------|
| `chatModelProviderId` | Active chat model provider ID [src/components/Settings/Sections/Models/ModelSelect.tsx:31]() |
| `chatModelKey` | Active chat model key [src/components/Settings/Sections/Models/ModelSelect.tsx:32]() |
| `embeddingModelProviderId` | Active embedding model provider ID [src/components/Settings/Sections/Models/ModelSelect.tsx:42]() |
| `embeddingModelKey` | Active embedding model key [src/components/Settings/Sections/Models/ModelSelect.tsx:43]() |

**Sources:** [src/components/Settings/Sections/Models/ModelSelect.tsx:14-56]()

---

## SettingsField Rendering System

The `SettingsField` component [src/components/Settings/SettingsField.tsx]() is a polymorphic component that renders different UI inputs based on the field type. It handles data persistence for both client-scoped and server-scoped settings.

### Field Types and Implementation

| Field Type | Component | Implementation |
|------------|-----------|----------------|
| `select` | `SettingsSelect` | Renders a `Select` component [src/components/Settings/SettingsField.tsx:21-95]() |
| `string` | `SettingsInput` | Renders a text input [src/components/Settings/SettingsField.tsx:97-172]() |
| `textarea` | `SettingsTextarea` | Renders a textarea [src/components/Settings/SettingsField.tsx:174-251]() |
| `switch` | `SettingsSwitch` | Renders a Headless UI `Switch` [src/components/Settings/SettingsField.tsx:253-333]() |

### Data Flow and Scope

When a value is changed in a `SettingsField`, the `handleSave` function is triggered:

```mermaid
graph TD
    UI["User Input"] --> HandleSave["handleSave(newValue)"]
    HandleSave --> ScopeCheck{"field.scope === 'client'?"}
    
    ScopeCheck -->|Yes| ClientPath["localStorage.setItem(field.key, newValue)"]
    ClientPath --> Emit["emitClientConfigChanged()"]
    
    ScopeCheck -->|No| ServerPath["POST /api/config"]
    ServerPath --> Payload["{ key: 'dataAdd.key', value: newValue }"]
```

**Sources:** [src/components/Settings/SettingsField.tsx:35-61](), [src/components/Settings/SettingsField.tsx:110-133](), [src/components/Settings/SettingsField.tsx:15-19]()

---

## UI Components Reference

### Select Component

The `Select` component [src/components/ui/Select.tsx:10-50]() is a styled HTML select wrapper used throughout the Settings UI. It supports a `loading` prop that replaces the dropdown chevron with a `Loader2` spinner [src/components/ui/Select.tsx:37-41]().

**Sources:** [src/components/ui/Select.tsx:1-50]()

### Responsive Design

The Settings UI adapts to different screen sizes:
- **Desktop (lg and above)**: Side navigation with visible section names [src/components/Settings/SettingsDialogue.tsx:119-166]().
- **Mobile**: Dropdown selector for section navigation [src/components/Settings/SettingsDialogue.tsx:178-191]().
- **Dialog Sizing**: Scales from `w-[calc(100vw-2%)]` on mobile to `lg:w-[calc(100vw-30%)]` on desktop [src/components/Settings/SettingsDialogue.tsx:112]().

**Sources:** [src/components/Settings/SettingsDialogue.tsx:112](), [src/components/Settings/SettingsDialogue.tsx:119-191]()

### Preferences and Personalization Sections

The `Preferences` [src/components/Settings/Sections/Preferences.tsx]() and `Personalization` [src/components/Settings/Sections/Personalization.tsx]() components are thin wrappers that map over a list of `fields` and render a `SettingsField` for each. They prioritize `localStorage` values for client-scoped fields [src/components/Settings/Sections/Preferences.tsx:18-20]().

**Sources:** [src/components/Settings/Sections/Preferences.tsx:1-29](), [src/components/Settings/Sections/Personalization.tsx:1-29]()

---

# Page: Widgets and Empty States

# Widgets and Empty States

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [next.config.mjs](next.config.mjs)
- [public/fonts/pp-ed-ul.otf](public/fonts/pp-ed-ul.otf)
- [src/app/api/discover/route.ts](src/app/api/discover/route.ts)
- [src/app/api/weather/route.ts](src/app/api/weather/route.ts)
- [src/app/discover/page.tsx](src/app/discover/page.tsx)
- [src/app/globals.css](src/app/globals.css)
- [src/app/library/page.tsx](src/app/library/page.tsx)
- [src/components/Discover/MajorNewsCard.tsx](src/components/Discover/MajorNewsCard.tsx)
- [src/components/Discover/SmallNewsCard.tsx](src/components/Discover/SmallNewsCard.tsx)
- [src/components/EmptyChat.tsx](src/components/EmptyChat.tsx)
- [src/components/NewsArticleWidget.tsx](src/components/NewsArticleWidget.tsx)
- [src/components/Settings/SettingsButtonMobile.tsx](src/components/Settings/SettingsButtonMobile.tsx)
- [src/components/WeatherWidget.tsx](src/components/WeatherWidget.tsx)
- [src/components/Widgets/Calculation.tsx](src/components/Widgets/Calculation.tsx)
- [src/components/Widgets/Renderer.tsx](src/components/Widgets/Renderer.tsx)
- [src/components/Widgets/Stock.tsx](src/components/Widgets/Stock.tsx)
- [src/components/Widgets/Weather.tsx](src/components/Widgets/Weather.tsx)
- [src/lib/actions.ts](src/lib/actions.ts)
- [src/lib/serverActions.ts](src/lib/serverActions.ts)

</details>



This page documents the frontend widget system and empty chat interface components. It covers two distinct widget systems: **UI widgets** displayed in the empty chat state (weather and news), and **search agent widgets** that provide contextual data during query processing.

## Overview

Vane implements widgets in two contexts:

1.  **Empty State Widgets**: Visual components (`WeatherWidget`, `NewsArticleWidget`) displayed when no chat is active.
2.  **Search Agent Widgets**: Backend data providers that inject contextual information (weather, stocks, calculations) into search responses.

## Empty Chat Interface

### Component Architecture

The `EmptyChat` component serves as the landing page when no chat session is active. It displays a message input field and optionally renders weather and news widgets based on user preferences.

**EmptyChat Component Structure**

```mermaid
graph TB
    EmptyChat["EmptyChat (src/components/EmptyChat.tsx)"]
    Input["EmptyChatMessageInput"]
    Settings["SettingsButtonMobile (src/components/Settings/SettingsButtonMobile.tsx)"]
    Weather["WeatherWidget (src/components/WeatherWidget.tsx)"]
    News["NewsArticleWidget (src/components/NewsArticleWidget.tsx)"]
    Config["getShowWeatherWidget()<br/>getShowNewsWidget()"]
    LocalStorage["localStorage<br/>client preferences"]
    
    EmptyChat --> Settings
    EmptyChat --> Input
    EmptyChat --> Config
    Config --> LocalStorage
    
    Config -- "showWeather: boolean" --> Weather
    Config -- "showNews: boolean" --> News
    
    EmptyChat -- "renders if enabled" --> Weather
    EmptyChat -- "renders if enabled" --> News
```

Sources: [src/components/EmptyChat.tsx:1-75]()

### Visibility Control and Configuration

The empty chat component manages widget visibility through client-side configuration. The configuration system uses event listeners to reactively update when settings change [src/components/EmptyChat.tsx:24-42]().

-   `getShowWeatherWidget()` and `getShowNewsWidget()` (from `clientRegistry`) retrieve configuration from `localStorage` [src/components/EmptyChat.tsx:12-22]().
-   The component listens for `client-config-changed` and `storage` events to trigger re-renders [src/components/EmptyChat.tsx:32-33]().

The layout adapts responsively:
-   Single column on mobile (`flex-col`).
-   Side-by-side on larger screens (`sm:flex-row sm:justify-center`) [src/components/EmptyChat.tsx:57]().

Sources: [src/components/EmptyChat.tsx:1-75]()

## Weather Widget

### Frontend Component

The `WeatherWidget` component displays current weather conditions based on the user's geolocation. It implements a fallback strategy for location detection and polls weather data every 30 seconds [src/components/WeatherWidget.tsx:97-101]().

**Weather Widget Data Flow**

```mermaid
sequenceDiagram
    participant Component as WeatherWidget (src/components/WeatherWidget.tsx)
    participant Navigator as navigator.geolocation
    participant Approx as getApproxLocation (src/lib/actions.ts)
    participant Backend as POST /api/weather (src/app/api/weather/route.ts)
    participant OpenMeteo as open-meteo.com API
    
    Component->>Navigator: Check permissions.query({name: 'geolocation'})
    
    alt Permission granted
        Navigator->>Component: getCurrentPosition()
        Component->>Component: Reverse geocode via api-bdc.io
    else Permission denied/unavailable
        Component->>Approx: fetch('https://free.freeipapi.com/api/json')
        Approx-->>Component: Lat, lng, city
    end
    
    Component->>Backend: POST {lat, lng, measureUnit}
    Backend->>OpenMeteo: Fetch forecast data
    OpenMeteo-->>Backend: Current weather code & temp
    Backend-->>Component: Mapped weather object
    Component->>Component: Render with /weather-ico/{icon}.svg
```

Sources: [src/components/WeatherWidget.tsx:1-161](), [src/lib/actions.ts:24-36](), [src/app/api/weather/route.ts:1-206]()

### Weather API Endpoint

The backend API at `/api/weather` fetches data from Open-Meteo. It maps Open-Meteo weather codes to specific SVG icons and descriptive strings [src/app/api/weather/route.ts:58-192]().

**Weather Code Mapping Examples**

| Code | Condition | Icon Logic |
| :--- | :--- | :--- |
| 0 | Clear | `clear-{day/night}` |
| 3 | Cloudy | `cloudy-1-{day/night}` |
| 61 | Slight Rain | `rainy-2-{day/night}` |
| 95 | Thunderstorm | `scattered-thunderstorms-{day/night}` |

Sources: [src/app/api/weather/route.ts:58-192]()

## News Article Widget

The `NewsArticleWidget` component displays a random news article from the discovery API, providing users with content to explore from the empty state [src/components/NewsArticleWidget.tsx:10-71]().

### Data Fetching and Interaction

-   **Fetching**: On mount, it calls `/api/discover?mode=preview` [src/components/NewsArticleWidget.tsx:16]().
-   **Filtering**: It filters for articles that contain a `thumbnail` [src/components/NewsArticleWidget.tsx:19]().
-   **Action**: Clicking the widget navigates to the search page with a pre-filled query: `/?q=Summary: ${article.url}` [src/components/NewsArticleWidget.tsx:43]().

Sources: [src/components/NewsArticleWidget.tsx:1-71]()

## Discover Page

The Discover page (`/discover`) provides a full-screen interface for browsing news across various topics.

**Discover Page Logic**

```mermaid
graph LR
    Page["Discover Page (src/app/discover/page.tsx)"]
    API["GET /api/discover (src/app/api/discover/route.ts)"]
    SearXNG["searchSearxng (src/lib/searxng.ts)"]
    Topics["WebsitesForTopic (tech, finance, art, sports, ent)"]
    
    Page -- "topic selection" --> API
    API -- "site:link query" --> SearXNG
    SearXNG -- "bing news engine" --> API
    API -- "JSON {blogs}" --> Page
```

Sources: [src/app/discover/page.tsx:1-75](), [src/app/api/discover/route.ts:1-98]()

-   **Topic Management**: Users can switch between Tech, Finance, Art, Sports, and Entertainment [src/app/discover/page.tsx:17-38]().
-   **Data Retrieval**: The backend uses `searchSearxng` with the `bing news` engine to find recent articles from curated domains (e.g., `techcrunch.com`, `bloomberg.com`) [src/app/api/discover/route.ts:4-24, 48-53]().
-   **Rendering**: The page uses `MajorNewsCard` and `SmallNewsCard` to create a magazine-style layout [src/app/discover/page.tsx:157-183]().

## Search Agent Widgets (Renderer System)

While the user is in a chat session, specific widgets (Weather, Stock, Calculation) are rendered inside the chat flow via the `Renderer` component [src/components/Widgets/Renderer.tsx]().

-   **Weather Widget**: A detailed version of the weather widget (`src/components/Widgets/Weather.tsx`) that shows hourly/daily forecasts and wind direction [src/components/Widgets/Weather.tsx:7-29]().
-   **Stock Widget**: Displays financial data including price, change, and market cap [src/components/Widgets/Stock.tsx]().
-   **Calculation Widget**: Shows mathematical steps and results for complex queries [src/components/Widgets/Calculation.tsx]().

These widgets are dispatched based on the `type` property in the message block data.

Sources: [src/components/Widgets/Renderer.tsx](), [src/components/Widgets/Weather.tsx:1-29]()

---

# Page: Backend Systems

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/agents/search/classifier.ts](src/lib/agents/search/classifier.ts)
- [src/lib/agents/search/researcher/actions/registry.ts](src/lib/agents/search/researcher/actions/registry.ts)
- [src/lib/agents/search/researcher/index.ts](src/lib/agents/search/researcher/index.ts)
- [src/lib/agents/search/types.ts](src/lib/agents/search/types.ts)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Vane's backend systems, which implement the core server-side logic for AI-powered search and chat. The backend systems reside primarily in `src/lib/` and handle query processing, research orchestration, model integration, and data persistence.

This page covers the overall backend architecture and key components. For specific subsystems, see:
- Search orchestration details: [Search Agent](#6.1)
- Research tools and actions: [Researcher and Research Actions](#6.2)
- LLM and embedding abstractions: [Model Abstractions](#6.3)
- Search engine integration: [SearXNG Integration](#6.4)
- Database schema and storage: [Database Schema and Migrations](#6.5)

For API endpoint specifications, see [API Reference](#4). For client-side components, see [Frontend Components](#5).

Sources: [src/app/api/chat/route.ts:4-11](), [src/lib/agents/search/index.ts:1-12]()

---

## Backend Directory Structure

The backend logic is organized under `src/lib/` with the following key directories:

| Directory | Purpose | Key Components |
|-----------|---------|----------------|
| `agents/search/` | Search agent orchestration | `SearchAgent`, `classify`, `Researcher`, `Writer` |
| `agents/search/researcher/actions/` | Research tools/actions | `ActionRegistry`, `ResearchAction` interface |
| `agents/search/widgets/` | Contextual data widgets | `WidgetExecutor`, Weather, Stocks |
| `models/` | Model abstractions | `BaseLLM`, `BaseEmbedding`, `ModelRegistry` |
| `db/` | Database operations | Schema, Drizzle ORM, Migrations |
| `session/` | Real-time event streaming | `SessionManager` |

Sources: [src/lib/agents/search/types.ts:1-123](), [src/app/api/chat/route.ts:1-11]()

---

## Backend System Architecture

The following diagram maps the backend components to their locations in the codebase:

```mermaid
graph TB
    subgraph "src/lib/agents/search/"
        SearchAgent["SearchAgent<br/>(index.ts)"]
        Classifier["classify<br/>(classifier.ts)"]
        Researcher["Researcher<br/>(researcher/index.ts)"]
    end
    
    subgraph "src/lib/agents/search/researcher/actions/"
        ActionRegistry["ActionRegistry<br/>(registry.ts)"]
    end
    
    subgraph "src/lib/agents/search/widgets/"
        WidgetExecutor["WidgetExecutor<br/>(index.ts)"]
    end
    
    subgraph "src/lib/models/"
        ModelRegistry["ModelRegistry<br/>(registry.ts)"]
        BaseLLM["BaseLLM<br/>(base/llm.ts)"]
        BaseEmbedding["BaseEmbedding<br/>(base/embedding.ts)"]
    end
    
    subgraph "src/lib/"
        SessionManager["SessionManager<br/>(session.ts)"]
        DB["Database<br/>(db/schema.ts)"]
    end
    
    SearchAgent --> Classifier
    SearchAgent --> Researcher
    SearchAgent --> WidgetExecutor
    SearchAgent --> SessionManager
    
    Researcher --> ActionRegistry
    
    Classifier --> BaseLLM
    Researcher --> BaseLLM
    WidgetExecutor --> BaseLLM
    
    ModelRegistry --> BaseLLM
    ModelRegistry --> BaseEmbedding
    
    SessionManager --> DB
```

**Backend Component Map**

This diagram shows the physical organization of backend components and their dependencies. `SearchAgent` orchestrates the overall pipeline, delegating to `classify`, `Researcher`, and `WidgetExecutor`. The `ActionRegistry` manages research tools. All components use `SessionManager` for real-time updates and `ModelRegistry` for LLM/embedding access.

Sources: [src/lib/agents/search/index.ts:1-13](), [src/lib/agents/search/types.ts:1-123]()

---

## Request Flow Through Backend Systems

When a chat request arrives at `POST /api/chat`, it flows through the backend in three distinct phases:

```mermaid
sequenceDiagram
    participant API as "POST /api/chat"
    participant SearchAgent as "SearchAgent.searchAsync()"
    participant Classifier as "classify()"
    participant Researcher as "Researcher.research()"
    participant ActionRegistry as "ActionRegistry"
    participant Session as "SessionManager"
    participant LLM as "BaseLLM"
    
    API->>SearchAgent: "searchAsync(session, input)"
    
    Note over SearchAgent,Classifier: Phase 1: Classification
    SearchAgent->>Classifier: "classify(query, history)"
    Classifier->>LLM: "generateObject() with schema"
    LLM-->>Classifier: "ClassifierOutput"
    Classifier-->>SearchAgent: "{skipSearch, standaloneFollowUp}"
    
    Note over SearchAgent,ActionRegistry: Phase 2: Research (if needed)
    SearchAgent->>Researcher: "research(session, input)"
    Researcher->>ActionRegistry: "getAvailableActionTools()"
    
    loop "Until done or maxIterations"
        Researcher->>LLM: "streamText() with tools"
        LLM-->>Researcher: "ToolCall[]"
        Researcher->>ActionRegistry: "executeAll(toolCalls)"
        ActionRegistry->>Session: "emitBlock() / updateBlock()"
        ActionRegistry-->>Researcher: "ActionOutput[]"
    end
    
    Researcher-->>SearchAgent: "ResearcherOutput"
    
    Note over SearchAgent,LLM: Phase 3: Answer Generation
    SearchAgent->>LLM: "streamText() with writerPrompt"
    
    loop "For each chunk"
        LLM-->>SearchAgent: "Content chunk"
        SearchAgent->>Session: "updateBlock(textBlock)"
    end
    
    SearchAgent->>Session: "emit('end')"
```

**Backend Request Processing Flow**

This sequence diagram illustrates the three-phase pipeline implemented in [src/lib/agents/search/index.ts:14-190](). The `SearchAgent.searchAsync()` method coordinates classification, research, and writing phases. The `Researcher` uses an iterative loop where an LLM calls research actions via `ActionRegistry.executeAll()`, with each action updating the `SessionManager` for real-time UI feedback.

Sources: [src/lib/agents/search/index.ts:14-190](), [src/lib/agents/search/researcher/index.ts:9-222]()

---

## Classification System

The `classify` function analyzes each query to determine the search strategy before any research begins. It produces a `ClassifierOutput` that controls the subsequent research phase.

### ClassifierOutput Structure

```typescript
// From src/lib/agents/search/types.ts:52-63
export type ClassifierOutput = {
  classification: {
    skipSearch: boolean;
    personalSearch: boolean;
    academicSearch: boolean;
    discussionSearch: boolean;
    showWeatherWidget: boolean;
    showStockWidget: boolean;
    showCalculationWidget: boolean;
  };
  standaloneFollowUp: string;
};
```

The classifier:
1. Determines if research is needed (`skipSearch` flag).
2. Identifies which search sources to enable.
3. Decides which widgets should execute (`showWeatherWidget`, etc.).
4. Rewrites the query into a `standaloneFollowUp` form.

Sources: [src/lib/agents/search/types.ts:52-63](), [src/lib/agents/search/classifier.ts:37-53]()

---

## Research System Architecture

The research system implements an agentic pattern where the `Researcher` orchestrates multiple research tools through the `ActionRegistry`.

### Optimization Modes and Iteration Limits

The `Researcher` adjusts its maximum iterations based on the `mode` provided in the configuration:

| Mode | Max Iterations | Strategy |
|------|----------------|----------|
| `speed` | 2 | Fast, single-shot research |
| `balanced` | 6 | Standard iterative research |
| `quality` | 25 | Deep, multi-step investigation |

Sources: [src/lib/agents/search/researcher/index.ts:15-20]()

### ActionRegistry Pattern

The `ActionRegistry` provides a plugin-like architecture for research tools. Each tool must implement the `ResearchAction` interface.

```typescript
// From src/lib/agents/search/types.ts:102-123
export interface ResearchAction<
  TSchema extends z.ZodObject<any> = z.ZodObject<any>,
> {
  name: string;
  schema: z.ZodObject<any>;
  getToolDescription: (config: { mode: SearchAgentConfig['mode'] }) => string;
  getDescription: (config: { mode: SearchAgentConfig['mode'] }) => string;
  enabled: (config: {
    classification: ClassifierOutput;
    fileIds: string[];
    mode: SearchAgentConfig['mode'];
    sources: SearchSources[];
  }) => boolean;
  execute: (
    params: z.infer<TSchema>,
    additionalConfig: AdditionalConfig & {
      researchBlockId: string;
      fileIds: string[];
      mode: SearchAgentConfig['mode'];
    },
  ) => Promise<ActionOutput>;
}
```

The registry handles:
- **Filtering**: Only returning tools `enabled` for the current classification [src/lib/agents/search/researcher/actions/registry.ts:22-31]().
- **Tool Conversion**: Converting actions to LLM tool definitions [src/lib/agents/search/researcher/actions/registry.ts:33-46]().
- **Execution**: Orchestrating parallel execution of tool calls [src/lib/agents/search/researcher/actions/registry.ts:82-104]().

Sources: [src/lib/agents/search/researcher/actions/registry.ts:11-105](), [src/lib/agents/search/types.ts:102-123]()

---

## Researcher Iteration Loop

The `Researcher.research()` method implements an iterative agentic loop. It continues until the LLM calls the `done` tool, no tool calls are returned, or the maximum iteration count is reached [src/lib/agents/search/researcher/index.ts:150-156]().

Key steps in the loop:
1. **Reasoning Preamble**: Captures the LLM's plan using the `__reasoning_preamble` tool call and updates the UI [src/lib/agents/search/researcher/index.ts:88-135]().
2. **Tool Execution**: Executes multiple tools in parallel via `ActionRegistry.executeAll` [src/lib/agents/search/researcher/index.ts:164-171]().
3. **Deduplication**: After the loop, search findings are filtered and merged by URL to ensure unique citations [src/lib/agents/search/researcher/index.ts:189-208]().

Sources: [src/lib/agents/search/researcher/index.ts:59-183](), [src/lib/agents/search/researcher/index.ts:189-208]()

---

## Session Management and Data Persistence

### SessionManager
The `SessionManager` handles real-time event streaming. It allows agents to "emit" blocks (research steps, sources, text) which are then streamed to the client via SSE [src/app/api/chat/route.ts:159-211]().

### Database Persistence
Vane uses SQLite with Drizzle ORM to persist chat history.
- **Chat Creation**: Ensures a chat record exists when a new message starts [src/app/api/chat/route.ts:71-101]().
- **Message Updates**: The `SearchAgent` updates message status and response blocks in the `messages` table upon completion [src/lib/agents/search/index.ts:176-188]().

Sources: [src/app/api/chat/route.ts:153-211](), [src/lib/agents/search/index.ts:14-53](), [src/lib/agents/search/index.ts:176-188]()

---

## Model Abstractions

The backend interacts with AI models through provider-agnostic base classes:
- **BaseLLM**: Handles text streaming and object generation [src/lib/agents/search/types.ts:12]().
- **BaseEmbedding**: Handles vector generation for search [src/lib/agents/search/types.ts:13]().
- **ModelRegistry**: Dynamically loads the correct provider implementation based on user configuration [src/app/api/chat/route.ts:128-136]().

For details, see [Model Abstractions](#6.3).

Sources: [src/lib/agents/search/types.ts:1-16](), [src/app/api/chat/route.ts:128-136]()

---

## Summary

The Vane backend is a structured, agentic system designed for high-quality information retrieval. It utilizes:
- **A 3-Phase Pipeline**: Classification -> Research -> Writing.
- **Agentic Loop**: Iterative tool use with reasoning preambles.
- **Streaming Architecture**: Real-time UI updates via `SessionManager`.
- **Abstracted Models**: Decoupling logic from specific AI providers.

For implementation details on specific subsystems, see the child pages in this section.

---

# Page: Search Agent

# Search Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drizzle/meta/0002_snapshot.json](drizzle/meta/0002_snapshot.json)
- [src/app/api/chat/route.ts](src/app/api/chat/route.ts)
- [src/lib/agents/search/index.ts](src/lib/agents/search/index.ts)
- [src/lib/agents/search/widgets/calculationWidget.ts](src/lib/agents/search/widgets/calculationWidget.ts)
- [src/lib/agents/search/widgets/executor.ts](src/lib/agents/search/widgets/executor.ts)
- [src/lib/agents/search/widgets/index.ts](src/lib/agents/search/widgets/index.ts)
- [src/lib/agents/search/widgets/stockWidget.ts](src/lib/agents/search/widgets/stockWidget.ts)
- [src/lib/agents/search/widgets/weatherWidget.ts](src/lib/agents/search/widgets/weatherWidget.ts)
- [src/lib/prompts/search/classifier.ts](src/lib/prompts/search/classifier.ts)
- [src/lib/prompts/search/writer.ts](src/lib/prompts/search/writer.ts)

</details>



## Purpose and Scope

The Search Agent is the primary orchestrator of Vane's search and chat pipeline. It coordinates the entire flow from query classification through research gathering to answer generation. This document covers the `SearchAgent` class's architecture, its three-phase execution model, database integration, and real-time event streaming.

For information about the Researcher component and research actions, see [Researcher and Research Actions](#6.2). For details on the model abstraction layer, see [Model Abstractions](#6.3). For the overall system architecture, see [System Overview](#3.1).

**Sources:** [src/lib/agents/search/index.ts:1-190](), [src/lib/agents/search/types.ts:1-123]()

---

## Overview

The `SearchAgent` class is implemented in [src/lib/agents/search/index.ts]() and provides a single public method `searchAsync()` that executes the complete search pipeline. It is invoked by the `/api/chat` endpoint when a user submits a query. [src/app/api/chat/route.ts:152-227]()

The agent operates in three sequential phases:

1. **Classification Phase**: Analyzes the query to determine search strategy.
2. **Research Phase**: Gathers information from web sources and executes contextual widgets (executed in parallel).
3. **Writing Phase**: Generates a cited answer using the gathered context.

**Sources:** [src/lib/agents/search/index.ts:13-189](), [src/app/api/chat/route.ts:152-227]()

---

## Class Structure and Entry Point

### SearchAgent Class

```typescript
class SearchAgent {
  async searchAsync(session: SessionManager, input: SearchAgentInput)
}
```

The `SearchAgent` has a single public method that accepts:
- `session`: A `SessionManager` instance for real-time event streaming.
- `input`: A `SearchAgentInput` object containing the query, chat history, configuration, and identifiers.

**Sources:** [src/lib/agents/search/index.ts:13-14](), [src/lib/agents/search/types.ts:18-24]()

### SearchAgentInput Type

| Field | Type | Description |
|-------|------|-------------|
| `chatHistory` | `ChatTurnMessage[]` | Previous conversation turns |
| `followUp` | `string` | The current user query |
| `config` | `SearchAgentConfig` | LLM, embedding model, sources, mode settings |
| `chatId` | `string` | Unique chat identifier |
| `messageId` | `string` | Unique message identifier |

**Sources:** [src/lib/agents/search/types.ts:18-24]()

### SearchAgentConfig Type

| Field | Type | Description |
|-------|------|-------------|
| `sources` | `SearchSources[]` | Enabled search sources: `'web'`, `'discussions'`, `'academic'` |
| `fileIds` | `string[]` | User-uploaded file identifiers |
| `llm` | `BaseLLM<any>` | Chat model for generation and research |
| `embedding` | `BaseEmbedding<any>` | Embedding model for semantic search |
| `mode` | `'speed' \| 'balanced' \| 'quality'` | Optimization mode affecting research depth |
| `systemInstructions` | `string` | User-provided custom instructions |

**Sources:** [src/lib/agents/search/types.ts:9-16]()

---

## Three-Phase Pipeline Architecture

### Pipeline Flow Diagram

```mermaid
flowchart TD
    Start["SearchAgent.searchAsync()"] --> DBSetup["Database initialization<br/>(messages table)"]
    DBSetup --> Phase1["Phase 1: Classification<br/>classify()"]
    
    Phase1 --> Phase2Start["Phase 2: Parallel Execution"]
    
    Phase2Start --> ParallelStart{" "}
    
    ParallelStart -->|Parallel| Widget["WidgetExecutor.executeAll()<br/>Weather, Stocks, etc."]
    ParallelStart -->|Parallel| Research["Researcher.research()<br/>Web/Academic/Social"]
    
    Widget --> ParallelEnd{" "}
    Research --> ParallelEnd
    
    ParallelEnd --> EmitBlocks["Emit widget blocks<br/>session.emitBlock()"]
    EmitBlocks --> EmitComplete["session.emit('researchComplete')"]
    
    EmitComplete --> BuildContext["Build context strings<br/>finalContext + widgetContext"]
    
    BuildContext --> Phase3["Phase 3: Answer Generation<br/>llm.streamText()"]
    
    Phase3 --> StreamLoop["Stream answer chunks<br/>session.updateBlock()"]
    StreamLoop --> EndEmit["session.emit('end')"]
    EndEmit --> DBUpdate["Update messages table<br/>status='completed'"]
    DBUpdate --> Return["Return"]
```

**Sources:** [src/lib/agents/search/index.ts:14-188]()

---

## Phase 1: Classification

The classification phase determines the search strategy by analyzing the user's query and conversation history using the `classify` function. [src/lib/agents/search/index.ts:55-60]()

```typescript
const classification = await classify({
  chatHistory: input.chatHistory,
  enabledSources: input.config.sources,
  query: input.followUp,
  llm: input.config.llm,
});
```

The `classify()` function uses the `classifierPrompt` [src/lib/prompts/search/classifier.ts:1-64]() and invokes `llm.generateObject` with a Zod schema to return a `ClassifierOutput`.

| Field | Description |
|-------|-------------|
| `classification.skipSearch` | Whether to skip web research entirely |
| `classification.personalSearch` | Whether to search user-uploaded files |
| `classification.academicSearch` | Whether to search academic sources |
| `classification.discussionSearch` | Whether to search social discussions |
| `classification.showWeatherWidget` | Whether to display weather information |
| `classification.showStockWidget` | Whether to display stock information |
| `classification.showCalculationWidget` | Whether to show calculation results |
| `standaloneFollowUp` | A reformulated standalone version of the query |

**Sources:** [src/lib/agents/search/index.ts:55-60](), [src/lib/prompts/search/classifier.ts:1-64]()

---

## Phase 2: Research and Widget Gathering

Phase 2 executes research and widget gathering **in parallel** to minimize latency. This phase is conditionally executed based on the classification results.

### Parallel Execution Pattern

```typescript
const widgetPromise = WidgetExecutor.executeAll({
  classification,
  chatHistory: input.chatHistory,
  followUp: input.followUp,
  llm: input.config.llm,
}).then((widgetOutputs) => {
  widgetOutputs.forEach((o) => {
    session.emitBlock({
      id: crypto.randomUUID(),
      type: 'widget',
      data: { widgetType: o.type, params: o.data },
    });
  });
  return widgetOutputs;
});

let searchPromise: Promise<ResearcherOutput> | null = null;

if (!classification.classification.skipSearch) {
  const researcher = new Researcher();
  searchPromise = researcher.research(session, {
    chatHistory: input.chatHistory,
    followUp: input.followUp,
    classification: classification,
    config: input.config,
  });
}

const [widgetOutputs, searchResults] = await Promise.all([
  widgetPromise,
  searchPromise,
]);
```

**Sources:** [src/lib/agents/search/index.ts:62-96]()

### WidgetExecutor

The `WidgetExecutor` [src/lib/agents/search/widgets/executor.ts:3-33]() is responsible for managing and executing various widgets. It maintains a static map of registered widgets [src/lib/agents/search/widgets/executor.ts:4]().

Widgets are registered at application startup [src/lib/agents/search/widgets/index.ts:6-8](). Each widget implements the `Widget` interface [src/lib/agents/search/types.ts:100-104]() which includes a `shouldExecute` method to determine if the widget is relevant based on the `ClassifierOutput` and an `execute` method to perform its specific task.

For example, the `weatherWidget` [src/lib/agents/search/widgets/weatherWidget.ts:53-174]() checks `classification.classification.showWeatherWidget` [src/lib/agents/search/widgets/weatherWidget.ts:56-57]() and the `calculationWidget` [src/lib/agents/search/widgets/calculationWidget.ts:36-38]() checks `classification.classification.showCalculationWidget`.

The `executeAll` method [src/lib/agents/search/widgets/executor.ts:14-33]() iterates through all registered widgets and executes them in parallel if their `shouldExecute` condition is met. The results are then emitted as blocks to the session [src/lib/agents/search/index.ts:68-76]().

### Component Interaction Diagram

```mermaid
graph TB
    SearchAgent["SearchAgent.searchAsync()"]
    
    subgraph "Phase 2: Parallel Execution"
        WidgetExecutor["WidgetExecutor.executeAll()"]
        Researcher["Researcher.research()"]
    end
    
    subgraph "Widget Outputs"
        WeatherWidget["weatherWidget<br/>(src/lib/agents/search/widgets/weatherWidget.ts)"]
        StockWidget["stockWidget<br/>(src/lib/agents/search/widgets/stockWidget.ts)"]
        CalcWidget["calculationWidget<br/>(src/lib/agents/search/widgets/calculationWidget.ts)"]
    end
    
    subgraph "Research Logic"
        ActionRegistry["ActionRegistry.executeAll()"]
        ToolCalls["LLM Tool Calls"]
    end
    
    SearchAgent -->|"widgetPromise"| WidgetExecutor
    SearchAgent -->|"searchPromise (conditional)"| Researcher
    
    WidgetExecutor --> WeatherWidget
    WidgetExecutor --> StockWidget
    WidgetExecutor --> CalcWidget
    
    Researcher --> ToolCalls
    ToolCalls --> ActionRegistry
    
    WidgetExecutor -->|"WidgetOutput[]"| SearchAgent
    Researcher -->|"ResearcherOutput"| SearchAgent
```

**Sources:** [src/lib/agents/search/index.ts:62-96](), [src/lib/agents/search/widgets/executor.ts:3-33](), [src/lib/agents/search/widgets/index.ts:1-8](), [src/lib/agents/search/widgets/weatherWidget.ts:53-174](), [src/lib/agents/search/widgets/calculationWidget.ts:36-38](), [src/lib/agents/search/widgets/stockWidget.ts:51-200]()

---

## Phase 3: Answer Generation

After research completes, the agent builds a context string using XML-like tags and streams the answer generation using the `Writer` prompt.

### Context Building

The `SearchAgent` constructs two context components:

1. **Search Results Context**: Formatted search findings wrapped in `<result>` tags with citation indices.
2. **Widget Context**: Widget outputs marked as non-citable in a `<widgets_result>` block.

```typescript
let finalContext = '<Query to be answered without searching; Search not made>';

if (searchResults) {
  finalContext = searchResults?.searchFindings
    .map((f, index) =>
        `<result index=${index + 1} title=${f.metadata.title}>${f.content}</result>`,
    )
    .join('\n');
}

const widgetContext = widgetOutputs
  .map((o) => {
    return `<result>${o.llmContext}</result>`;
  })
  .join('\n-------------\n');

const finalContextWithWidgets = `<search_results note="These are the search results and assistant can cite these">\n${finalContext}\n</search_results>\n<widgets_result noteForAssistant="Its output is already showed to the user, assistant can use this information to answer the query but do not CITE this as a souce">\n${widgetContext}\n</widgets_result>`;
```

**Sources:** [src/lib/agents/search/index.ts:102-120]()

### Answer Streaming

The agent uses the configured LLM to stream the answer, creating and updating a `TextBlock` in real-time via the `SessionManager`.

```typescript
const writerPrompt = getWriterPrompt(
  finalContextWithWidgets,
  input.config.systemInstructions,
  input.config.mode,
);

const answerStream = input.config.llm.streamText({
  messages: [
    { role: 'system', content: writerPrompt },
    ...input.chatHistory,
    { role: 'user', content: input.followUp },
  ],
});
```

The `getWriterPrompt` function [src/lib/prompts/search/writer.ts:1-54]() generates a detailed system prompt for the LLM, instructing it on how to structure, format, and cite the answer based on the provided context and user instructions. The `mode` parameter (`speed`, `balanced`, `quality`) can influence the prompt, for example, setting a minimum word count for "quality" mode [src/lib/prompts/search/writer.ts:36]().

The loop iterates through `answerStream`, emitting a new `TextBlock` for the first chunk and using `session.updateBlock` with JSON patches for subsequent chunks [src/lib/agents/search/index.ts:142-172]().

**Sources:** [src/lib/agents/search/index.ts:122-172](), [src/lib/prompts/search/writer.ts:1-54]()

---

## Database Integration

The `SearchAgent` manages the persistence lifecycle of messages in the SQLite database using Drizzle ORM.

### Message Lifecycle Diagram

```mermaid
sequenceDiagram
    participant Agent as SearchAgent
    participant DB as db (Drizzle ORM)
    participant MessagesTable as messages table (drizzle/meta/0002_snapshot.json)
    
    Agent->>DB: query.messages.findFirst()
    
    alt Message doesn't exist
        Agent->>DB: insert(messages).values({status: 'answering'})
    else Message exists (Regeneration)
        Agent->>DB: delete(messages).where(gt(id, exists.id))
        Agent->>DB: update(messages).set({status: 'answering'})
    end
    
    Note over Agent: Execute Pipeline
    
    Agent->>DB: update(messages).set({status: 'completed', responseBlocks})
```

The `chats` and `messages` tables are defined in the Drizzle schema [drizzle/meta/0002_snapshot.json:7-120]().
When a new chat message is received, `ensureChatExists` [src/app/api/chat/route.ts:71-101]() is called to create a new chat entry if it doesn't already exist [src/app/api/chat/route.ts:78-96]().
The `SearchAgent` first checks if a message with the given `chatId` and `messageId` already exists [src/lib/agents/search/index.ts:15-20](). If not, it inserts a new message with `status: 'answering'` [src/lib/agents/search/index.ts:23-31](). If it exists (e.g., during a regeneration), it deletes subsequent messages and updates the existing one [src/lib/agents/search/index.ts:32-52](). Finally, upon completion of the answer generation, the message status is updated to `'completed'` and the `responseBlocks` are stored [src/lib/agents/search/index.ts:176-188]().

**Sources:** [src/lib/agents/search/index.ts:15-53](), [src/lib/agents/search/index.ts:176-188](), [src/app/api/chat/route.ts:71-101](), [drizzle/meta/0002_snapshot.json:7-120]()

---

## Summary of Key Functions

| Function/Class | File Path | Role |
|----------------|-----------|------|
| `SearchAgent` | [src/lib/agents/search/index.ts]() | Main orchestrator class. |
| `classify` | [src/lib/agents/search/classifier.ts]() | Determines if search is needed and which widgets to show. |
| `WidgetExecutor` | [src/lib/agents/search/widgets/executor.ts]() | Executes weather, stock, and calculation widgets in parallel. |
| `Researcher` | [src/lib/agents/search/researcher/index.ts]() | Handles agentic tool-use loop for web/academic research. |
| `getWriterPrompt` | [src/lib/prompts/search/writer.ts]() | Generates the system prompt for the final answer generation. |

**Sources:** [src/lib/agents/search/index.ts:13-192](), [src/lib/prompts/search/classifier.ts:1-64](), [src/lib/agents/search/widgets/executor.ts:3-33](), [src/lib/prompts/search/writer.ts:1-54]()

---

# Page: Researcher and Research Actions

# Researcher and Research Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/agents/search/classifier.ts](src/lib/agents/search/classifier.ts)
- [src/lib/agents/search/researcher/actions/done.ts](src/lib/agents/search/researcher/actions/done.ts)
- [src/lib/agents/search/researcher/actions/index.ts](src/lib/agents/search/researcher/actions/index.ts)
- [src/lib/agents/search/researcher/actions/plan.ts](src/lib/agents/search/researcher/actions/plan.ts)
- [src/lib/agents/search/researcher/actions/registry.ts](src/lib/agents/search/researcher/actions/registry.ts)
- [src/lib/agents/search/researcher/actions/scrapeURL.ts](src/lib/agents/search/researcher/actions/scrapeURL.ts)
- [src/lib/agents/search/researcher/actions/search/academicSearch.ts](src/lib/agents/search/researcher/actions/search/academicSearch.ts)
- [src/lib/agents/search/researcher/actions/search/baseSearch.ts](src/lib/agents/search/researcher/actions/search/baseSearch.ts)
- [src/lib/agents/search/researcher/actions/search/socialSearch.ts](src/lib/agents/search/researcher/actions/search/socialSearch.ts)
- [src/lib/agents/search/researcher/actions/search/webSearch.ts](src/lib/agents/search/researcher/actions/search/webSearch.ts)
- [src/lib/agents/search/researcher/actions/uploadsSearch.ts](src/lib/agents/search/researcher/actions/uploadsSearch.ts)
- [src/lib/agents/search/researcher/index.ts](src/lib/agents/search/researcher/index.ts)
- [src/lib/agents/search/types.ts](src/lib/agents/search/types.ts)
- [src/lib/prompts/search/researcher.ts](src/lib/prompts/search/researcher.ts)
- [src/lib/scraper.ts](src/lib/scraper.ts)
- [src/lib/uploads/manager.ts](src/lib/uploads/manager.ts)
- [src/lib/utils/jaccardSim.ts](src/lib/utils/jaccardSim.ts)
- [src/lib/utils/splitText.ts](src/lib/utils/splitText.ts)

</details>



This document covers the research orchestration system in Vane, which uses an agentic architecture where an LLM selects and executes research tools iteratively. The `Researcher` class manages this process, delegating to the `ActionRegistry` to execute various research actions such as web search, academic search, URL scraping, and file search. For information about how the Researcher fits into the broader search pipeline, see [Search Agent](#6.1). For details on the underlying model abstractions, see [Model Abstractions](#6.3).

## System Overview

The research system operates as an autonomous agent that selects appropriate tools to gather information. The LLM receives a list of available research actions and decides which to invoke based on the user's query and conversation history. This process repeats iteratively until the LLM calls the `done` action or reaches the maximum iteration limit.

**Architecture Diagram: Researcher System Components**

```mermaid
graph TB
    SearchAgent["SearchAgent"]
    
    subgraph "Researcher Module"
        Researcher["Researcher class<br/>src/lib/agents/search/researcher/index.ts"]
        ResearchInput["ResearcherInput<br/>src/lib/agents/search/types.ts"]
        ResearchOutput["ResearcherOutput<br/>src/lib/agents/search/types.ts"]
    end
    
    subgraph "Action Registry"
        ActionRegistry["ActionRegistry<br/>src/lib/agents/search/researcher/actions/registry.ts"]
        RegisteredActions["Map&lt;string, ResearchAction&gt;"]
    end
    
    subgraph "Research Actions"
        WebSearch["web_search<br/>src/lib/agents/search/researcher/actions/search/webSearch.ts"]
        AcademicSearch["academic_search<br/>src/lib/agents/search/researcher/actions/search/academicSearch.ts"]
        SocialSearch["social_search<br/>src/lib/agents/search/researcher/actions/search/socialSearch.ts"]
        UploadsSearch["uploads_search<br/>src/lib/agents/search/researcher/actions/uploadsSearch.ts"]
        ScrapeURL["scrape_url<br/>src/lib/agents/search/researcher/actions/scrapeURL.ts"]
        Plan["__reasoning_preamble<br/>src/lib/agents/search/researcher/actions/plan.ts"]
        Done["done<br/>src/lib/agents/search/researcher/actions/done.ts"]
    end
    
    subgraph "External Dependencies"
        LLM["BaseLLM<br/>with tool calling"]
        SearXNG["searchSearxng()<br/>src/lib/searxng.ts"]
        UploadManager["UploadManager<br/>src/lib/uploads/manager.ts"]
        SessionManager["SessionManager<br/>src/lib/session.ts"]
        Scraper["Scraper<br/>src/lib/scraper.ts"]
    end
    
    SearchAgent -->|"calls research()"| Researcher
    Researcher -->|"receives"| ResearchInput
    Researcher -->|"returns"| ResearchOutput
    
    Researcher -->|"getAvailableActionTools()"| ActionRegistry
    Researcher -->|"executeAll()"| ActionRegistry
    
    ActionRegistry --> RegisteredActions
    
    RegisteredActions --> WebSearch
    RegisteredActions --> AcademicSearch
    RegisteredActions --> SocialSearch
    RegisteredActions --> UploadsSearch
    RegisteredActions --> ScrapeURL
    RegisteredActions --> Plan
    RegisteredActions --> Done
    
    Researcher -->|"streamText() with tools"| LLM
    
    WebSearch --> SearXNG
    AcademicSearch --> SearXNG
    SocialSearch --> SearXNG
    UploadsSearch --> UploadManager
    ScrapeURL --> Scraper
    
    Researcher -->|"emitBlock()/updateBlock()"| SessionManager
    WebSearch -->|"updateBlock()"| SessionManager
    AcademicSearch -->|"updateBlock()"| SessionManager
    SocialSearch -->|"updateBlock()"| SessionManager
    UploadsSearch -->|"updateBlock()"| SessionManager
    ScrapeURL -->|"updateBlock()"| SessionManager
```

Sources: [src/lib/agents/search/researcher/index.ts:9-221](), [src/lib/agents/search/researcher/actions/registry.ts:11-105](), [src/lib/agents/search/researcher/actions/index.ts:1-18]()

## Researcher Class

The `Researcher` class implements the core research loop. It is instantiated by the `SearchAgent` and executes a multi-iteration research process where an LLM with tool-calling capabilities decides which actions to invoke.

### Core Method: `research()`

The `research()` method orchestrates the entire research process:

[src/lib/agents/search/researcher/index.ts:10-220]()

**Key Parameters:**
- `session: SessionManager` - For real-time updates to the UI
- `input: ResearcherInput` - Contains chat history, follow-up query, classification, and configuration [src/lib/agents/search/types.ts:71-76]()

**Returns:** `ResearcherOutput` containing all action outputs and filtered search results [src/lib/agents/search/types.ts:78-81]()

### Iteration Limits by Mode

The maximum number of iterations varies by research mode:

| Mode | Max Iterations | Use Case |
|------|----------------|----------|
| `speed` | 2 | Fast responses, single search pass |
| `balanced` | 6 | Moderate depth, multiple focused searches |
| `quality` | 25 | Exhaustive research, comprehensive coverage |

[src/lib/agents/search/researcher/index.ts:15-20]()

### Research Loop Flow

**Research Loop Sequence Diagram**

```mermaid
sequenceDiagram
    participant R as Researcher
    participant AR as ActionRegistry
    participant LLM as BaseLLM
    participant A as ResearchAction
    participant SM as SessionManager
    
    R->>SM: emitBlock({type: 'research', id, subSteps: []})
    
    loop For each iteration (up to maxIteration)
        R->>R: Get prompt for current mode and iteration
        R->>LLM: streamText({messages, tools})
        
        loop Stream tool calls
            LLM-->>R: toolCallChunk[]
            alt Is __reasoning_preamble
                R->>SM: updateBlock() with reasoning sub-step
            end
        end
        
        LLM-->>R: finalToolCalls[]
        
        alt finalToolCalls is empty
            R->>R: break loop
        end
        
        alt Last tool is 'done'
            R->>R: break loop
        end
        
        R->>AR: executeAll(finalToolCalls, additionalConfig)
        
        par Execute actions in parallel
            AR->>A: execute(params, additionalConfig)
            A->>SM: updateBlock() with sub-step
            A-->>AR: ActionOutput
        end
        
        AR-->>R: ActionOutput[]
        R->>R: Add tool results to agentMessageHistory
    end
    
    R->>R: Filter duplicate search results by URL
    R->>SM: emitBlock({type: 'source', data: filteredResults})
    R-->>SearchAgent: ResearcherOutput
```

Sources: [src/lib/agents/search/researcher/index.ts:59-183]()

### Agent Message History

The researcher maintains a message history for the LLM agent, separate from the user's chat history:

1. **Initial user message** - Contains conversation context and standalone query [src/lib/agents/search/researcher/index.ts:47-57]()
2. **Assistant messages** - Tool calls made by the LLM [src/lib/agents/search/researcher/index.ts:158-162]()
3. **Tool messages** - Results from executed actions [src/lib/agents/search/researcher/index.ts:175-182]()

This builds a chain of reasoning where the LLM can see what information has been gathered and decide what to search next.

### Research Block Updates

The researcher creates a unique research block that gets updated throughout the process:

[src/lib/agents/search/researcher/index.ts:37-45]()

Sub-steps are added as the LLM calls tools:
- **Reasoning sub-steps** - When `__reasoning_preamble` is called, the plan is extracted from tool arguments and pushed to `subSteps` [src/lib/agents/search/researcher/index.ts:86-135]().
- **Action sub-steps** - Added by individual research actions during their `execute` phase.

Sources: [src/lib/agents/search/researcher/index.ts]()

## ActionRegistry

The `ActionRegistry` is a static registry class that manages all available research actions. It uses a registry pattern to decouple action implementations from the researcher loop.

### Registry Interface

**Core Methods:**

| Method | Purpose |
|--------|---------|
| `register(action: ResearchAction)` | Register a new action [src/lib/agents/search/researcher/actions/registry.ts:14-16]() |
| `get(name: string)` | Retrieve action by name [src/lib/agents/search/researcher/actions/registry.ts:18-20]() |
| `getAvailableActions(config)` | Get actions enabled for current context [src/lib/agents/search/researcher/actions/registry.ts:22-31]() |
| `getAvailableActionTools(config)` | Get LLM tool definitions for `streamText` [src/lib/agents/search/researcher/actions/registry.ts:33-46]() |
| `getAvailableActionsDescriptions(config)` | Get detailed descriptions for system prompts [src/lib/agents/search/researcher/actions/registry.ts:48-62]() |
| `execute(name, params, config)` | Execute a single action [src/lib/agents/search/researcher/actions/registry.ts:64-80]() |
| `executeAll(toolCalls, config)` | Execute multiple actions in parallel using `Promise.all` [src/lib/agents/search/researcher/actions/registry.ts:82-104]()

### Action Registration

Actions are registered at module initialization in the `actions/index.ts` file:

[src/lib/agents/search/researcher/actions/index.ts:10-16]()

### Action Enablement

Each action defines an `enabled()` function that determines whether it should be available based on:
- Classification results (e.g., `skipSearch`, `academicSearch`, `discussionSearch`)
- Available search sources (e.g., `web`, `academic`, `discussions`)
- Research mode (e.g., `__reasoning_preamble` is disabled in `speed` mode)

[src/lib/agents/search/researcher/actions/registry.ts:29](), [src/lib/agents/search/researcher/actions/plan.ts:31]()

Sources: [src/lib/agents/search/researcher/actions/registry.ts](), [src/lib/agents/search/researcher/actions/index.ts]()

## ResearchAction Interface

All research actions implement the `ResearchAction<TSchema>` interface:

[src/lib/agents/search/types.ts:102-123]()

**Required Properties:**

| Property | Type | Purpose |
|----------|------|---------|
| `name` | `string` | Unique identifier for the action |
| `schema` | `z.ZodObject<any>` | Zod schema for parameter validation |
| `getToolDescription(config)` | `(config) => string` | Short description for LLM tool definition |
| `getDescription(config)` | `(config) => string` | Full description for system prompt |
| `enabled(config)` | `(config) => boolean` | Logic to determine if action is available |
| `execute(params, config)` | `(params, config) => Promise<ActionOutput>` | Implementation logic |

Actions return an `ActionOutput` union:
- `SearchActionOutput`: Contains `Chunk[]` results [src/lib/agents/search/types.ts:83-86]()
- `DoneActionOutput`: Signals completion [src/lib/agents/search/types.ts:88-90]()
- `ReasoningResearchAction`: Contains reasoning text [src/lib/agents/search/types.ts:92-95]()

Sources: [src/lib/agents/search/types.ts]()

## Research Actions

### web_search

Performs general web searches using SearXNG.

**Schema:** An array of `queries` (max 3) [src/lib/agents/search/researcher/actions/search/webSearch.ts:6-11]().

**Enablement:** Enabled when `sources` includes `'web'` and `skipSearch` is `false` [src/lib/agents/search/researcher/actions/search/webSearch.ts:84-86]().

**Execution Flow:**
1. Truncates queries to 3 [src/lib/agents/search/researcher/actions/search/webSearch.ts:88-90]().
2. Calls `executeSearch` helper [src/lib/agents/search/researcher/actions/search/webSearch.ts:98-105]().
3. `executeSearch` adds a "searching" sub-step to the research block and updates the session [src/lib/agents/search/researcher/actions/search/baseSearch.ts:23-35]().
4. Results are processed, deduplicated via embedding similarity (if available), and added to the research block [src/lib/agents/search/researcher/actions/search/baseSearch.ts:132-171]().

Sources: [src/lib/agents/search/researcher/actions/search/webSearch.ts](), [src/lib/agents/search/researcher/actions/search/baseSearch.ts]()

### academic_search

Searches scholarly articles using engines like `arxiv`, `google scholar`, and `pubmed` [src/lib/agents/search/researcher/actions/search/academicSearch.ts:51]().

**Enablement:** Requires `academicSearch` classification to be `true` [src/lib/agents/search/researcher/actions/search/academicSearch.ts:31]().

Sources: [src/lib/agents/search/researcher/actions/search/academicSearch.ts]()

### social_search

Searches social media platforms, specifically `reddit` via SearXNG [src/lib/agents/search/researcher/actions/search/socialSearch.ts:51]().

**Enablement:** Requires `discussionSearch` classification to be `true` [src/lib/agents/search/researcher/actions/search/socialSearch.ts:31]().

Sources: [src/lib/agents/search/researcher/actions/search/socialSearch.ts]()

### scrape_url

Fetches content from up to 3 specific URLs [src/lib/agents/search/researcher/actions/scrapeURL.ts:68]().

**Prompt Constraint:** The LLM is explicitly instructed NEVER to call this unless instructed by the user [src/lib/agents/search/researcher/actions/scrapeURL.ts:54-58]().

**Execution Flow:**
1. Scrapes the URL using `Scraper.scrape` [src/lib/agents/search/researcher/actions/scrapeURL.ts:82]().
2. Emits a "reading" sub-step to the session [src/lib/agents/search/researcher/actions/scrapeURL.ts:90-113]().
3. Uses a secondary LLM call with `extractorPrompt` to distill factual bullet points from the scraped text [src/lib/agents/search/researcher/actions/scrapeURL.ts:7-39]().

Sources: [src/lib/agents/search/researcher/actions/scrapeURL.ts]()

### __reasoning_preamble (Plan)

Captures the LLM's research plan. It is mandatory before any other tool call in balanced and quality modes [src/lib/prompts/search/researcher.ts:147]().

**Execution:** Simply returns a `reasoning` type output which the `Researcher` loop uses to update the UI sub-steps [src/lib/agents/search/researcher/actions/plan.ts:32-37]().

Sources: [src/lib/agents/search/researcher/actions/plan.ts](), [src/lib/agents/search/researcher/index.ts:86-135]()

### done

Signals the end of the research loop [src/lib/agents/search/researcher/actions/done.ts:10-22]().

Sources: [src/lib/agents/search/researcher/actions/done.ts]()

### uploads_search

Searches through user-uploaded files.

**Enablement:** Only available if `fileIds` are present in the config [src/lib/agents/search/researcher/actions/uploadsSearch.ts:15-18]().

Sources: [src/lib/agents/search/researcher/actions/uploadsSearch.ts]()

## Result Deduplication

After the research loop concludes, the `Researcher` performs a final deduplication of all findings:

1. **URL-based Deduplication:** Results sharing the same URL are merged, appending content to the existing entry [src/lib/agents/search/researcher/index.ts:191-208]().
2. **Similarity-based Deduplication:** In `speed` and `balanced` modes, `executeSearch` uses embeddings to calculate cosine similarity between result chunks. If similarity exceeds `0.75`, the chunk is discarded as a duplicate [src/lib/agents/search/researcher/actions/search/baseSearch.ts:132-158]().

Finally, the deduplicated results are emitted as a `source` block to the session [src/lib/agents/search/researcher/index.ts:210-214]().

Sources: [src/lib/agents/search/researcher/index.ts:185-214](), [src/lib/agents/search/researcher/actions/search/baseSearch.ts:130-171]()

---

# Page: Model Abstractions

# Model Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/models/base/llm.ts](src/lib/models/base/llm.ts)
- [src/lib/models/providers/anthropic/anthropicLLM.ts](src/lib/models/providers/anthropic/anthropicLLM.ts)
- [src/lib/models/providers/anthropic/index.ts](src/lib/models/providers/anthropic/index.ts)
- [src/lib/models/providers/gemini/geminiEmbedding.ts](src/lib/models/providers/gemini/geminiEmbedding.ts)
- [src/lib/models/providers/gemini/geminiLLM.ts](src/lib/models/providers/gemini/geminiLLM.ts)
- [src/lib/models/providers/gemini/index.ts](src/lib/models/providers/gemini/index.ts)
- [src/lib/models/providers/groq/groqLLM.ts](src/lib/models/providers/groq/groqLLM.ts)
- [src/lib/models/providers/groq/index.ts](src/lib/models/providers/groq/index.ts)
- [src/lib/models/providers/index.ts](src/lib/models/providers/index.ts)
- [src/lib/models/providers/lemonade/index.ts](src/lib/models/providers/lemonade/index.ts)
- [src/lib/models/providers/lemonade/lemonadeEmbedding.ts](src/lib/models/providers/lemonade/lemonadeEmbedding.ts)
- [src/lib/models/providers/lemonade/lemonadeLLM.ts](src/lib/models/providers/lemonade/lemonadeLLM.ts)
- [src/lib/models/providers/lmstudio/index.ts](src/lib/models/providers/lmstudio/index.ts)
- [src/lib/models/providers/lmstudio/lmstudioEmbedding.ts](src/lib/models/providers/lmstudio/lmstudioEmbedding.ts)
- [src/lib/models/providers/lmstudio/lmstudioLLM.ts](src/lib/models/providers/lmstudio/lmstudioLLM.ts)
- [src/lib/models/providers/ollama/index.ts](src/lib/models/providers/ollama/index.ts)
- [src/lib/models/providers/ollama/ollamaEmbedding.ts](src/lib/models/providers/ollama/ollamaEmbedding.ts)
- [src/lib/models/providers/ollama/ollamaLLM.ts](src/lib/models/providers/ollama/ollamaLLM.ts)
- [src/lib/models/providers/openai/index.ts](src/lib/models/providers/openai/index.ts)
- [src/lib/models/providers/openai/openaiEmbedding.ts](src/lib/models/providers/openai/openaiEmbedding.ts)
- [src/lib/models/providers/openai/openaiLLM.ts](src/lib/models/providers/openai/openaiLLM.ts)
- [src/lib/models/providers/transformers/index.ts](src/lib/models/providers/transformers/index.ts)
- [src/lib/models/providers/transformers/transformerEmbedding.ts](src/lib/models/providers/transformers/transformerEmbedding.ts)
- [src/lib/models/registry.ts](src/lib/models/registry.ts)
- [src/lib/models/types.ts](src/lib/models/types.ts)

</details>





This page documents the model abstraction layer that provides a unified interface for interacting with different AI model providers. The abstraction enables Vane to work seamlessly with chat models and embedding models from various providers (OpenAI, Anthropic, Ollama, etc.) through a consistent API.

For information about how the model registry manages provider instances and model loading, see [Model Provider System](3.3). For details on how research actions use these models, see [Researcher and Research Actions](6.2).

## Architecture Overview

Vane's model abstraction system uses a three-layer architecture: base abstract classes define common interfaces, provider-specific implementations handle API calls, and a registry manages provider instances.

**Class Hierarchy and Relationships**

```mermaid
graph TB
    subgraph "Base Abstractions - src/lib/models/base/"
        BaseLLM["BaseLLM&lt;CONFIG&gt;<br/>llm.ts"]
        BaseEmbedding["BaseEmbedding&lt;CONFIG&gt;<br/>embedding.ts"]
        BaseModelProvider["BaseModelProvider&lt;CONFIG&gt;<br/>provider.ts"]
    end
    
    subgraph "LLM Implementations - src/lib/models/providers/"
        OpenAILLM["OpenAILLM<br/>openai/openaiLLM.ts"]
        OllamaLLM["OllamaLLM<br/>ollama/ollamaLLM.ts"]
        AnthropicLLM["AnthropicLLM<br/>anthropic/anthropicLLM.ts"]
        LemonadeLLM["LemonadeLLM<br/>lemonade/lemonadeLLM.ts"]
        GroqLLM["GroqLLM<br/>groq/groqLLM.ts"]
        LMStudioLLM["LMStudioLLM<br/>lmstudio/lmstudioLLM.ts"]
    end
    
    subgraph "Embedding Implementations"
        OpenAIEmbedding["OpenAIEmbedding<br/>openai/openaiEmbedding.ts"]
        OllamaEmbedding["OllamaEmbedding<br/>ollama/ollamaEmbedding.ts"]
        LemonadeEmbedding["LemonadeEmbedding<br/>lemonade/lemonadeEmbedding.ts"]
        TransformerEmbedding["TransformerEmbedding<br/>transformers/transformerEmbedding.ts"]
        GeminiEmbedding["GeminiEmbedding<br/>gemini/geminiEmbedding.ts"]
        LMStudioEmbedding["LMStudioEmbedding<br/>lmstudio/lmstudioEmbedding.ts"]
    end
    
    subgraph "Provider Implementations"
        OpenAIProvider["OpenAIProvider<br/>openai/index.ts"]
        OllamaProvider["OllamaProvider<br/>ollama/index.ts"]
        AnthropicProvider["AnthropicProvider<br/>anthropic/index.ts"]
        LemonadeProvider["LemonadeProvider<br/>lemonade/index.ts"]
        TransformersProvider["TransformersProvider<br/>transformers/index.ts"]
        GroqProvider["GroqProvider<br/>groq/index.ts"]
        GeminiProvider["GeminiProvider<br/>gemini/index.ts"]
        LMStudioProvider["LMStudioProvider<br/>lmstudio/index.ts"]
    end
    
    subgraph "Registry - src/lib/models/"
        ModelRegistry["ModelRegistry<br/>registry.ts"]
        ProvidersIndex["providers index<br/>providers/index.ts"]
    end
    
    BaseLLM -.extends.-> OpenAILLM
    BaseLLM -.extends.-> OllamaLLM
    OpenAILLM -.extends.-> AnthropicLLM
    OpenAILLM -.extends.-> LemonadeLLM
    OpenAILLM -.extends.-> GroqLLM
    OpenAILLM -.extends.-> LMStudioLLM
    
    BaseEmbedding -.extends.-> OpenAIEmbedding
    BaseEmbedding -.extends.-> OllamaEmbedding
    BaseEmbedding -.extends.-> TransformerEmbedding
    OpenAIEmbedding -.extends.-> LemonadeEmbedding
    OpenAIEmbedding -.extends.-> GeminiEmbedding
    OpenAIEmbedding -.extends.-> LMStudioEmbedding
    
    BaseModelProvider -.extends.-> OpenAIProvider
    BaseModelProvider -.extends.-> OllamaProvider
    BaseModelProvider -.extends.-> AnthropicProvider
    BaseModelProvider -.extends.-> LemonadeProvider
    BaseModelProvider -.extends.-> TransformersProvider
    BaseModelProvider -.extends.-> GroqProvider
    BaseModelProvider -.extends.-> GeminiProvider
    BaseModelProvider -.extends.-> LMStudioProvider
    
    OpenAIProvider -->|"loadChatModel()"| OpenAILLM
    OpenAIProvider -->|"loadEmbeddingModel()"| OpenAIEmbedding
    OllamaProvider -->|"loadChatModel()"| OllamaLLM
    OllamaProvider -->|"loadEmbeddingModel()"| OllamaEmbedding
    AnthropicProvider -->|"loadChatModel()"| AnthropicLLM
    LemonadeProvider -->|"loadChatModel()"| LemonadeLLM
    LemonadeProvider -->|"loadEmbeddingModel()"| LemonadeEmbedding
    TransformersProvider -->|"loadEmbeddingModel()"| TransformerEmbedding
    GroqProvider -->|"loadChatModel()"| GroqLLM
    GeminiProvider -->|"loadChatModel()"| OpenAILLM
    GeminiProvider -->|"loadEmbeddingModel()"| GeminiEmbedding
    LMStudioProvider -->|"loadChatModel()"| LMStudioLLM
    LMStudioProvider -->|"loadEmbeddingModel()"| LMStudioEmbedding
    
    ProvidersIndex -->|"exports providers"| ModelRegistry
    ModelRegistry -->|"createProviderInstance()"| OpenAIProvider
    ModelRegistry -->|"createProviderInstance()"| OllamaProvider
    ModelRegistry -->|"createProviderInstance()"| AnthropicProvider
    ModelRegistry -->|"createProviderInstance()"| LemonadeProvider
    ModelRegistry -->|"createProviderInstance()"| TransformersProvider
    ModelRegistry -->|"createProviderInstance()"| GroqProvider
    ModelRegistry -->|"createProviderInstance()"| GeminiProvider
    ModelRegistry -->|"createProviderInstance()"| LMStudioProvider
```

Sources: [src/lib/models/base/llm.ts:1-22](), [src/lib/models/base/provider.ts:1-45](), [src/lib/models/providers/index.ts:1-35](), [src/lib/models/providers/transformers/index.ts:28-88](), [src/lib/models/providers/ollama/ollamaLLM.ts:33-42]()

## Base Classes

### BaseLLM

`BaseLLM<CONFIG>` is the abstract base class for all chat/language models. It defines four core methods that all LLM implementations must provide.

**Interface Definition**

| Method | Return Type | Description |
|--------|-------------|-------------|
| `generateText(input)` | `Promise<GenerateTextOutput>` | Non-streaming text generation with optional tool calls |
| `streamText(input)` | `AsyncGenerator<StreamTextOutput>` | Streaming text generation with optional tool calls |
| `generateObject<T>(input)` | `Promise<z.infer<T>>` | Structured object generation using Zod schema |
| `streamObject<T>(input)` | `AsyncGenerator<Partial<z.infer<T>>>` | Streaming structured object generation |

The class is generic over `CONFIG`, allowing each provider to define its own configuration structure (e.g., API keys, base URLs, default options).

**Key Features**:
- **Tool Support**: Both `generateText` and `streamText` support tool calling via the `tools` parameter in `GenerateTextInput`.
- **Schema Validation**: Object generation methods use Zod schemas for type-safe structured outputs.
- **Options Cascading**: `GenerateOptions` can be provided at both config-level and request-level, with request-level taking precedence.

Sources: [src/lib/models/base/llm.ts:10-20](), [src/lib/models/providers/openai/openaiLLM.ts:72-125](), [src/lib/models/providers/ollama/ollamaLLM.ts:71-121]()

### BaseEmbedding

`BaseEmbedding<CONFIG>` is the abstract base class for embedding models. It provides methods for converting text into vector embeddings.

**Interface Definition**

| Method | Input | Return Type | Description |
|--------|-------|-------------|-------------|
| `embedText(texts)` | `string[]` | `Promise<number[][]>` | Generate embeddings for raw text strings |
| `embedChunks(chunks)` | `Chunk[]` | `Promise<number[][]>` | Generate embeddings for document chunks |

Sources: [src/lib/models/providers/transformers/transformerEmbedding.ts:9-39](), [src/lib/models/providers/openai/openaiEmbedding.ts:23-39]()

### BaseModelProvider

`BaseModelProvider<CONFIG>` is the abstract base class for all provider implementations. Providers are responsible for managing model lists and instantiating model objects.

**Required Instance Methods**

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getDefaultModels()` | `Promise<ModelList>` | Fetch available models from provider API |
| `getModelList()` | `Promise<ModelList>` | Merge default models with user-configured custom models |
| `loadChatModel(modelName)` | `Promise<BaseLLM<any>>` | Instantiate a chat model by name |
| `loadEmbeddingModel(modelName)` | `Promise<BaseEmbedding<any>>` | Instantiate an embedding model by name |

Sources: [src/lib/models/base/provider.ts:10-44](), [src/lib/models/providers/lemonade/index.ts:38-127](), [src/lib/models/providers/anthropic/index.ts:26-90]()

## Type System

The model abstraction layer defines a comprehensive type system for inputs, outputs, and metadata.

**Core Input/Output Types**

```mermaid
graph LR
    subgraph "Input Types"
        GenerateTextInput["GenerateTextInput<br/>messages, tools?, options?"]
        GenerateObjectInput["GenerateObjectInput<br/>messages, schema, options?"]
    end
    
    subgraph "Output Types"
        GenerateTextOutput["GenerateTextOutput<br/>content, toolCalls, additionalInfo?"]
        StreamTextOutput["StreamTextOutput<br/>contentChunk, toolCallChunk, done?"]
        GeneratedObject["T (Zod-validated)<br/>structured object"]
        PartialObject["Partial&lt;T&gt;<br/>partial object chunk"]
    end
    
    subgraph "Supporting Types"
        Message["Message<br/>role, content, tool_calls?, id?"]
        Tool["Tool<br/>name, description, schema"]
        ToolCall["ToolCall<br/>id, name, arguments"]
        GenerateOptions["GenerateOptions<br/>temperature, maxTokens, topP, etc."]
    end
    
    GenerateTextInput -->|"generateText()"| GenerateTextOutput
    GenerateTextInput -->|"streamText()"| StreamTextOutput
    GenerateObjectInput -->|"generateObject()"| GeneratedObject
    GenerateObjectInput -->|"streamObject()"| PartialObject
    
    GenerateTextInput -.uses.-> Message
    GenerateTextInput -.uses.-> Tool
    GenerateTextInput -.uses.-> GenerateOptions
    GenerateTextOutput -.contains.-> ToolCall
    StreamTextOutput -.contains.-> ToolCall
```

Sources: [src/lib/models/types.ts:1-103](), [src/lib/models/providers/openai/openaiLLM.ts:4-11](), [src/lib/models/providers/ollama/ollamaLLM.ts:3-9]()

## Provider Implementations

Vane includes multiple provider implementations, each adapting a specific AI service API to the `BaseModelProvider` interface.

### OpenAI Provider

The OpenAI provider supports both chat and embedding models through the official OpenAI SDK.

**Key Implementation Details**:
- **Message Conversion**: [src/lib/models/providers/openai/openaiLLM.ts:42-70]() converts Vane's `Message[]` to OpenAI's `ChatCompletionMessageParam[]`, handling tool call IDs and role mapping.
- **Tool Support**: Converts Zod schemas to OpenAI function definitions using `z.toJSONSchema()` [src/lib/models/providers/openai/openaiLLM.ts:75-84]().
- **Streaming**: Accumulates partial tool call arguments and parses them incrementally with `partial-json` [src/lib/models/providers/openai/openaiLLM.ts:161-194]().

Sources: [src/lib/models/providers/openai/openaiLLM.ts:1-210](), [src/lib/models/providers/openai/openaiEmbedding.ts:1-42]()

### Ollama Provider

The Ollama provider enables local model execution through the Ollama server.

**Key Implementation Details**:
- **Reasoning Models**: Explicitly handles models like `deepseek-r1` and `qwen3` by disabling internal thinking output if requested [src/lib/models/providers/ollama/ollamaLLM.ts:22-31](), [src/lib/models/providers/ollama/ollamaLLM.ts:89-91]().
- **Tool Call IDs**: Generates SHA-256 hashes for tool call IDs since Ollama's API does not provide persistent IDs for chunks [src/lib/models/providers/ollama/ollamaLLM.ts:167-174]().
- **JSON Repair**: Uses `@toolsycc/json-repair` to ensure structured outputs are valid JSON even if the model truncates the response [src/lib/models/providers/ollama/ollamaLLM.ts:211-216]().

Sources: [src/lib/models/providers/ollama/ollamaLLM.ts:1-223](), [src/lib/models/providers/ollama/index.ts:1-136]()

### Specialized Providers

- **Anthropic / Lemonade / LMStudio / Groq / Gemini**: These providers primarily extend `OpenAILLM` as they offer OpenAI-compatible API endpoints [src/lib/models/providers/anthropic/anthropicLLM.ts:1-5](), [src/lib/models/providers/lemonade/lemonadeLLM.ts:1-5](), [src/lib/models/providers/lmstudio/lmstudioLLM.ts:1-5](). Gemini's LLM implementation also extends `OpenAILLM` [src/lib/models/providers/gemini/geminiLLM.ts:1-5]().
- **Transformers**: A local-only provider for embedding models using `@huggingface/transformers`. It initializes a `FeatureExtractionPipeline` and performs mean pooling on text outputs [src/lib/models/providers/transformers/transformerEmbedding.ts:10-38]().

Sources: [src/lib/models/providers/transformers/index.ts:1-88](), [src/lib/models/providers/transformers/transformerEmbedding.ts:1-41]()

## Model Registry

`ModelRegistry` is the central service for managing provider instances and loading models. It uses the `providers` record from `src/lib/models/providers/index.ts` to instantiate specific implementations.

**Registry Lifecycle**

```mermaid
sequenceDiagram
    participant App as Application
    participant Registry as ModelRegistry
    participant ProvidersIndex as providers/index.ts
    participant Provider as BaseModelProvider
    participant Model as BaseLLM/BaseEmbedding
    
    App->>Registry: loadChatModel(providerId, modelKey)
    Registry->>ProvidersIndex: get provider constructor
    Registry->>Provider: loadChatModel(modelKey)
    Provider->>Model: instantiate(config)
    Model-->>App: BaseLLM instance
```

Sources: [src/lib/models/providers/index.ts:12-21](), [src/lib/models/providers/lemonade/index.ts:94-110](), [src/lib/models/providers/transformers/index.ts:57-70]()

## Provider Configuration Fields

Each provider defines its configuration schema through static methods, enabling dynamic UI generation.

**Example: Lemonade Provider Configuration**

```typescript
const providerConfigFields: UIConfigField[] = [
  {
    type: 'string',
    name: 'Base URL',
    key: 'baseURL',
    description: 'The base URL for Lemonade API',
    required: true,
    placeholder: 'https://api.lemonade.ai/v1',
    env: 'LEMONADE_BASE_URL',
    scope: 'server',
  },
  {
    type: 'password',
    name: 'API Key',
    key: 'apiKey',
    description: 'Your Lemonade API key (optional)',
    required: false,
    placeholder: 'Lemonade API Key',
    env: 'LEMONADE_API_KEY',
    scope: 'server',
  },
];
```

Sources: [src/lib/models/providers/lemonade/index.ts:15-36](), [src/lib/models/providers/anthropic/index.ts:13-24](), [src/lib/models/providers/index.ts:23-35]()

---

# Page: SearXNG Integration

# SearXNG Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [searxng/limiter.toml](searxng/limiter.toml)
- [searxng/settings.yml](searxng/settings.yml)
- [searxng/uwsgi.ini](searxng/uwsgi.ini)
- [src/app/api/suggestions/route.ts](src/app/api/suggestions/route.ts)
- [src/lib/agents/suggestions/index.ts](src/lib/agents/suggestions/index.ts)
- [src/lib/config/clientRegistry.ts](src/lib/config/clientRegistry.ts)
- [src/lib/config/serverRegistry.ts](src/lib/config/serverRegistry.ts)
- [src/lib/prompts/suggestions/index.ts](src/lib/prompts/suggestions/index.ts)
- [src/lib/searxng.ts](src/lib/searxng.ts)
- [tailwind.config.ts](tailwind.config.ts)

</details>



## Purpose and Scope

This document describes how Vane integrates with SearXNG, a metasearch engine that aggregates results from multiple search providers. SearXNG serves as Vane's primary interface for gathering information from web, academic, and social media sources. This page covers the core `searchSearxng` utility, the suggestions generator, and the bundled SearXNG configuration.

For information about the broader research system that utilizes SearXNG, see [Researcher and Research Actions](6.2). For details on how search results are processed and used in answer generation, see [Search Agent](6.1).

---

## Architecture Overview

SearXNG acts as a unified search gateway. It is utilized by the research pipeline for text-based information gathering and by specialized agents for query suggestions.

### Search and Suggestions Flow

```mermaid
graph TD
    subgraph "Client Layer"
        UI_Suggestions["Suggestions UI"]
    end
    
    subgraph "API Layer"
        API_Sugg["/api/suggestions"]
    end
    
    subgraph "Core Integration"
        Utility["searchSearxng()<br/>src/lib/searxng.ts"]
        SuggAgent["generateSuggestions()<br/>src/lib/agents/suggestions/index.ts"]
    end
    
    subgraph "SearXNG Instance"
        SearxngAPI["/search?format=json"]
        Config["searxng/settings.yml"]
    end
    
    UI_Suggestions --> API_Sugg
    
    API_Sugg --> SuggAgent
    
    SuggAgent -.-> Utility
    Utility --> SearxngAPI
```

**Sources:** [src/lib/searxng.ts:21-67](), [src/lib/agents/suggestions/index.ts:17-36]()

---

## Core Integration Module

The SearXNG integration is centralized in `src/lib/searxng.ts`. It provides a wrapper around the SearXNG JSON API with built-in timeout handling.

### Data Structures

**SearxngSearchOptions**
[src/lib/searxng.ts:3-8]()
Defines parameters for filtering searches by `categories`, `engines`, `language`, and `pageno`.

**SearxngSearchResult**
[src/lib/searxng.ts:10-19]()
Represents a single result from SearXNG, containing fields such as `title`, `url`, `content`, `img_src`, and `iframe_src`.

### The searchSearxng Function

The `searchSearxng` function executes the HTTP request to the SearXNG instance.

[src/lib/searxng.ts:21-67]()

1. **URL Construction**: It retrieves the base URL via `getSearxngURL()` [src/lib/config/serverRegistry.ts:14-15]() and appends `format=json` [src/lib/searxng.ts:25-27]().
2. **Timeout Handling**: It uses an `AbortController` with a hard-coded 10-second timeout [src/lib/searxng.ts:41-42](). If the request exceeds this limit, it throws a "SearXNG search timed out" error [src/lib/searxng.ts:60-62]().
3. **Parameter Mapping**: It iterates through `opts`, joining array values (like engines) into comma-separated strings for the URL search parameters [src/lib/searxng.ts:31-38]().
4. **Response**: Returns an object containing both the `results` array and a `suggestions` array provided by SearXNG [src/lib/searxng.ts:55-58]().

**Sources:** [src/lib/searxng.ts:1-67](), [src/lib/config/serverRegistry.ts:14-15]()

---

## Specialized Search Agents

Vane uses SearXNG for intelligent query suggestions.

### Suggestions Agent

The `generateSuggestions` agent creates 4-5 follow-up questions for the user. While SearXNG provides raw suggestions, Vane uses an LLM-based approach for higher relevance.

[src/lib/agents/suggestions/index.ts:17-36]()

1. **Prompting**: Uses the `suggestionGeneratorPrompt` which instructs the LLM to act as an AI suggestion generator [src/lib/prompts/suggestions/index.ts:1-17]().
2. **Context**: Passes the `<chat_history>` to the LLM [src/lib/agents/suggestions/index.ts:29](). The `chatHistory` is formatted into a string using `formatChatHistoryAsString` [src/lib/agents/suggestions/index.ts:29]().
3. **Structured Output**: Uses `llm.generateObject` with a Zod schema to ensure the response is a JSON array of strings [src/lib/agents/suggestions/index.ts:11-15, 21-33](). The `schema` defines an object with a `suggestions` array of strings [src/lib/agents/suggestions/index.ts:11-15]().

The `POST /api/suggestions` endpoint [src/app/api/suggestions/route.ts:10-39]() handles the API request for generating suggestions. It loads the appropriate chat model using `ModelRegistry` [src/app/api/suggestions/route.ts:16-19]() and then calls `generateSuggestions` [src/app/api/suggestions/route.ts:21-29]().

**Sources:** [src/lib/agents/suggestions/index.ts:1-38](), [src/app/api/suggestions/route.ts:1-39](), [src/lib/prompts/suggestions/index.ts:1-17]()

---

## SearXNG Configuration

Vane bundles a pre-configured SearXNG setup to ensure compatibility and privacy.

### Instance Settings (`searxng/settings.yml`)
The bundled configuration enables JSON output, which is required for the `searchSearxng` utility.
- **Formats**: Configured to support `html` and `json` [searxng/settings.yml:8-10]().
- **Autocomplete**: Uses Google's autocomplete service [searxng/settings.yml:7]().
- **Engines**: Includes specific engines like WolframAlpha [searxng/settings.yml:15-17]().

### Server Performance (`searxng/uwsgi.ini`)
The SearXNG instance is served via `uwsgi` with optimized settings:
- **Workers/Threads**: Uses a dynamic number of workers based on CPU count (`%k`) and 4 threads per worker [searxng/uwsgi.ini:8-12]().
- **Privacy**: Logging is disabled to maintain user privacy [searxng/uwsgi.ini:35]().
- **Static Files**: Serves static files with Gzip compression and 1-day expiration [searxng/uwsgi.ini:46-49]().

### Security and Rate Limiting (`searxng/limiter.toml`)
Vane enables `link_token` bot detection in the IP limit method to prevent automated abuse of the search instance [searxng/limiter.toml:1-3]().

**Sources:** [searxng/settings.yml:1-17](), [searxng/uwsgi.ini:1-50](), [searxng/limiter.toml:1-3]()

---

## Data Flow: Suggestions Generation

This diagram bridges the API request to the internal agent logic.

```mermaid
sequenceDiagram
    participant Client as "Frontend (Suggestions UI)"
    participant API as "POST /api/suggestions"
    participant ModelRegistry as "ModelRegistry"
    participant GenerateSuggestions as "generateSuggestions()"
    participant BaseLLM as "BaseLLM.generateObject()"

    Client->>API: "Request Suggestions { chatHistory, chatModel }"
    API->>ModelRegistry: "loadChatModel(providerId, key)"
    ModelRegistry-->>API: "LLM Instance"
    API->>GenerateSuggestions: "generateSuggestions(input, llm)"
    GenerateSuggestions->>BaseLLM: "generateObject({ messages, schema })"
    Note over BaseLLM: "Uses suggestionGeneratorPrompt<br/>and Zod schema for output"
    BaseLLM-->>GenerateSuggestions: "JSON Object { suggestions: string[] }"
    GenerateSuggestions-->>API: "suggestions: string[]"
    API-->>Client: "200 OK { suggestions }"
```

**Sources:** [src/app/api/suggestions/route.ts:10-39](), [src/lib/agents/suggestions/index.ts:17-36]()

---

## Summary of SearXNG Usage

| Feature | Category/Engine | Implementation File |
|---------|-----------------|---------------------|
| General Web Research | `general` | `src/lib/agents/search/researcher/actions` |
| Academic Search | `arxiv`, `google scholar`, `pubmed` | `src/lib/agents/search/researcher/actions/academicSearch.ts` |
| Social Search | `reddit` | `src/lib/agents/search/researcher/actions/socialSearch.ts` |
| Image Search | `images` | `src/lib/agents/media/image` |
| Video Search | `videos` | `src/lib/agents/media/video` |

**Sources:** [src/lib/searxng.ts:3-19]()

---

# Page: Database Schema and Migrations

# Database Schema and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [drizzle.config.ts](drizzle.config.ts)
- [drizzle/0000_fuzzy_randall.sql](drizzle/0000_fuzzy_randall.sql)
- [drizzle/0001_wise_rockslide.sql](drizzle/0001_wise_rockslide.sql)
- [drizzle/0002_daffy_wrecker.sql](drizzle/0002_daffy_wrecker.sql)
- [drizzle/meta/0000_snapshot.json](drizzle/meta/0000_snapshot.json)
- [drizzle/meta/0001_snapshot.json](drizzle/meta/0001_snapshot.json)
- [drizzle/meta/_journal.json](drizzle/meta/_journal.json)
- [entrypoint.sh](entrypoint.sh)
- [src/instrumentation.ts](src/instrumentation.ts)
- [src/lib/db/index.ts](src/lib/db/index.ts)
- [src/lib/db/migrate.ts](src/lib/db/migrate.ts)
- [src/lib/db/schema.ts](src/lib/db/schema.ts)

</details>



This document describes the SQLite database schema used by Vane for persistent storage of chat history and the custom migration system that manages schema evolution. The database stores structured chat conversations, including user queries, AI responses formatted as blocks, and associated metadata. For information about real-time session state management, see [Session Management](). For details on how the API layer interacts with the database, see [Chat API]().

## Database Overview

Vane uses SQLite as its persistent storage backend, with the database file located at `data/db.sqlite` within the data directory. The schema is defined using Drizzle ORM in [src/lib/db/schema.ts]() and consists of two primary tables: `chats` and `messages`. The database stores chat sessions, message history, and structured response blocks that enable rich rendering of AI-generated content with citations, sources, and research artifacts.

**Sources:** [src/lib/db/schema.ts:1-38](), [src/lib/db/migrate.ts:5-8]()

### Database Architecture Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        ChatAPI["POST /api/chat<br/>Route Handler"]
        SearchAgent["SearchAgent<br/>Orchestrates research"]
        SessionManager["SessionManager<br/>Real-time blocks"]
    end
    
    subgraph "ORM Layer"
        Schema["src/lib/db/schema.ts<br/>Drizzle Schema Definition"]
        Migrate["src/lib/db/migrate.ts<br/>Migration Runner"]
    end
    
    subgraph "SQLite Database - data/db.sqlite"
        ChatsTable["chats table"]
        MessagesTable["messages table"]
        RanMigrations["ran_migrations table"]
    end
    
    subgraph "Migration Files"
        Journal["drizzle/meta/_journal.json"]
        SQL0000["drizzle/0000_fuzzy_randall.sql"]
        SQL0001["drizzle/0001_wise_rockslide.sql"]
        SQL0002["drizzle/0002_daffy_wrecker.sql"]
        Snapshots["drizzle/meta/000X_snapshot.json"]
    end
    
    ChatAPI -->|"Create/update chats"| Schema
    ChatAPI -->|"Store messages with responseBlocks"| Schema
    SessionManager -->|"Streams blocks, then persists"| Schema
    
    Schema -->|"Table definitions"| ChatsTable
    Schema -->|"Table definitions"| MessagesTable
    
    Migrate -->|"Reads migration files"| Journal
    Migrate -->|"Executes SQL"| SQL0000
    Migrate -->|"Special migration logic"| SQL0001
    Migrate -->|"Special migration logic"| SQL0002
    Migrate -->|"Tracks applied migrations"| RanMigrations
    
    SQL0000 --> ChatsTable
    SQL0001 --> MessagesTable
    SQL0002 --> ChatsTable
    
    Journal --> Snapshots
```

**Sources:** [src/lib/db/schema.ts:1-38](), [src/lib/db/migrate.ts:1-212](), [drizzle/meta/_journal.json:1-27]()

## Schema Definition

The database schema is defined using Drizzle ORM in [src/lib/db/schema.ts](). Drizzle provides type-safe database access and allows storing complex JSON structures with TypeScript type annotations.

### Chats Table

The `chats` table stores chat session metadata:

| Column | Type | Description |
|--------|------|-------------|
| `id` | `TEXT` (PK) | Unique chat identifier (UUID) |
| `title` | `TEXT` | Chat title generated from first query |
| `createdAt` | `TEXT` | ISO timestamp of chat creation |
| `sources` | `TEXT` (JSON) | Array of `SearchSources` (e.g., `["web", "academic"]`) |
| `files` | `TEXT` (JSON) | Array of `DBFile` objects with uploaded file references |

The `sources` column stores which search engines are enabled for the chat (defined as `SearchSources[]` in [src/lib/agents/search/types.ts]()). The `files` column stores references to user-uploaded documents as an array of objects with `name` and `fileId` properties.

**Sources:** [src/lib/db/schema.ts:26-38]()

### Messages Table

The `messages` table stores individual user queries and AI responses:

| Column | Type | Description |
|--------|------|-------------|
| `id` | `INTEGER` (PK) | Auto-incrementing primary key |
| `messageId` | `TEXT` | Frontend message identifier (UUID) |
| `chatId` | `TEXT` | Foreign key reference to `chats.id` |
| `backendId` | `TEXT` | Backend session identifier for the message |
| `query` | `TEXT` | User's input query |
| `createdAt` | `TEXT` | ISO timestamp of message creation |
| `responseBlocks` | `TEXT` (JSON) | Array of `Block[]` objects containing AI response |
| `status` | `TEXT` | Message status: `"answering"`, `"completed"`, or `"error"` |

The `responseBlocks` column is the core storage mechanism for AI-generated content. It stores an array of typed `Block` objects that represent different types of content in the response (text, sources, research artifacts, widgets, suggestions). The type definition is specified using Drizzle's `.$type<Block[]>()` method to ensure type safety between the database and TypeScript code.

**Sources:** [src/lib/db/schema.ts:6-19]()

### Schema Type Definitions

```mermaid
erDiagram
    chats {
        TEXT id PK
        TEXT title
        TEXT createdAt
        TEXT sources "JSON array of SearchSources"
        TEXT files "JSON array of DBFile objects"
    }
    
    messages {
        INTEGER id PK
        TEXT messageId
        TEXT chatId FK
        TEXT backendId
        TEXT query
        TEXT createdAt
        TEXT responseBlocks "JSON array of Block objects"
        TEXT status "enum: answering|completed|error"
    }
    
    DBFile {
        TEXT name
        TEXT fileId
    }
    
    chats ||--o{ messages : "contains"
```

**Sources:** [src/lib/db/schema.ts:6-38]()

## Migration System

Vane implements a custom migration system in [src/lib/db/migrate.ts]() that executes SQL migrations from the `drizzle/` directory during application startup. This runner is invoked by the Next.js `instrumentation.ts` file when the `nodejs` runtime starts.

**Sources:** [src/instrumentation.ts:1-13](), [src/lib/db/migrate.ts:1-212]()

### Migration Execution Flow

```mermaid
sequenceDiagram
    participant App as "instrumentation.ts"
    participant Migrate as "src/lib/db/migrate.ts"
    participant DB as "better-sqlite3<br/>data/db.sqlite"
    participant Files as "drizzle/*.sql"
    
    App->>Migrate: import('./lib/db/migrate')
    Migrate->>DB: CREATE TABLE IF NOT EXISTS ran_migrations
    
    Migrate->>Files: fs.readdirSync(drizzle/)
    Files-->>Migrate: [0000_fuzzy_randall.sql, 0001_wise_rockslide.sql, ...]
    
    loop For each migration file (sorted)
        Migrate->>Migrate: Extract migrationName (e.g., "0001")
        Migrate->>DB: SELECT 1 FROM ran_migrations WHERE name = ?
        
        alt Migration not applied
            Migrate->>Files: fs.readFileSync(filePath)
            Migrate->>Migrate: sanitizeSql(content)
            
            alt migrationName === "0001"
                Note over Migrate: Special migration: messages table restructure
                Migrate->>DB: SELECT * FROM old messages table
                Migrate->>Migrate: Transform data structure
                Migrate->>DB: CREATE TABLE messages_with_sources
                Migrate->>DB: INSERT transformed data
                Migrate->>DB: DROP TABLE messages
                Migrate->>DB: ALTER TABLE messages_with_sources RENAME TO messages
            else migrationName === "0002"
                Note over Migrate: Special migration: Block structure upgrade
                Migrate->>DB: CREATE TABLE chats_new and messages_new
                Migrate->>Migrate: Transform old records to Block JSON
                Migrate->>DB: DROP/RENAME tables
            else Standard migration
                Migrate->>DB: db.exec(sqlStatement)
            end
            
            Migrate->>DB: INSERT INTO ran_migrations (name)
        else Migration already applied
            Migrate->>Migrate: console.log("Skipping already-applied...")
        end
    end
```

**Sources:** [src/lib/db/migrate.ts:10-212](), [src/instrumentation.ts:1-13]()

### Migration Tracking

The migration system maintains a `ran_migrations` table that tracks which migrations have been executed:

| Column | Type | Description |
|--------|------|-------------|
| `id` | `INTEGER` (PK, AUTO INCREMENT) | Migration record ID |
| `name` | `TEXT` (UNIQUE) | Migration name (e.g., "0001") |
| `run_on` | `DATETIME` | Timestamp when migration was applied |

This table is created automatically if it doesn't exist during the migration process [src/lib/db/migrate.ts:12-18](). The system extracts the migration name from the filename (the numeric prefix before the first underscore) and checks if it exists in the tracking table before execution [src/lib/db/migrate.ts:43-52]().

**Sources:** [src/lib/db/migrate.ts:12-18](), [src/lib/db/migrate.ts:43-52]()

### SQL Sanitization

The `sanitizeSql` function [src/lib/db/migrate.ts:20-33]() processes raw SQL migration files by:

1. Splitting on `--> statement-breakpoint` markers inserted by Drizzle.
2. Filtering out SQL comment lines starting with `-->`.
3. Trimming whitespace and removing empty statements.
4. Returning an array of executable SQL statements.

**Sources:** [src/lib/db/migrate.ts:20-33]()

### Custom Migration Logic

Migrations `0001` and `0002` contain special transformation logic embedded in the migration runner to handle structural changes that simple SQL cannot easily perform:

#### Migration 0001: Messages Table Restructure
This migration transformed the early message storage format from separate user/assistant records to a unified structure with sources embedded as metadata [src/lib/db/migrate.ts:55-116]().

#### Migration 0002: Block-Based Message Storage
This migration introduced the current `Block[]` structure for storing responses. It consolidated user queries, assistant responses, and sources into single records with a `responseBlocks` JSON column [src/lib/db/migrate.ts:117-212]().

**Sources:** [src/lib/db/migrate.ts:55-212]()

### Migration Journal

The `drizzle/meta/_journal.json` file tracks migration metadata for the Drizzle toolchain:

```json
{
  "version": "7",
  "dialect": "sqlite",
  "entries": [
    { "idx": 0, "version": "6", "when": 1748405503809, "tag": "0000_fuzzy_randall", "breakpoints": true },
    { "idx": 1, "version": "6", "when": 1758863991284, "tag": "0001_wise_rockslide", "breakpoints": true },
    { "idx": 2, "version": "6", "when": 1763732708332, "tag": "0002_daffy_wrecker", "breakpoints": true }
  ]
}
```

**Sources:** [drizzle/meta/_journal.json:1-27]()

## Drizzle Configuration

The Drizzle ORM is configured in `drizzle.config.ts`, specifying the SQLite dialect, the schema location, and the output directory for migrations [drizzle.config.ts:1-10](). The database connection is initialized in [src/lib/db/index.ts]() using `better-sqlite3` and the schema definitions [src/lib/db/index.ts:1-12]().

**Sources:** [drizzle.config.ts:1-10](), [src/lib/db/index.ts]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides comprehensive guidance for developers contributing to Vane, including environment setup, development workflow, coding practices, and architectural concepts. It serves as the primary reference for anyone extending Vane's functionality or fixing bugs.

For detailed information on specific development tasks, see:
- Project structure and module organization: [Project Structure](#7.1)
- Adding new AI model providers: [Adding Model Providers](#7.2)
- Creating custom research tools: [Creating Research Actions](#7.3)
- Understanding the build and deployment pipeline: [CI/CD Pipeline](#7.4)

For architectural context, see [Architecture](#3).

---

## Development Environment Setup

### Prerequisites

Vane requires Node.js and either npm or yarn for package management. The application is built on Next.js with TypeScript.

**Sources:** [package.json:1-76]()

### Initial Setup

Clone the repository and install dependencies:

```bash
git clone https://github.com/ItzCrazyKns/Vane.git
cd Vane
npm install
```

Start the development server:

```bash
npm run dev
```

The application starts at `http://localhost:3000`. On first launch, complete the setup wizard in the UI to configure:
- API keys for model providers (OpenAI, Anthropic, etc.)
- Chat and embedding model selections
- SearXNG backend URL
- Search preferences

**Sources:** [CONTRIBUTING.md:62-70](), [package.json:7]()

### Development vs Production

The development server (`npm run dev`) uses Next.js with hot reloading. Production builds (`npm run build` then `npm start`) generate optimized static assets. Docker configurations are available for setting up production environments, including a slim variant for external search backends.

**Sources:** [package.json:6-9](), [Dockerfile.slim:1-36](), [CONTRIBUTING.md:72]()

### Database Migrations

Database migrations are automatically applied on application startup. The system uses SQLite for persistent storage of chats and messages.

**Sources:** [CONTRIBUTING.md:68](), [Dockerfile.slim:15]()

---

## Development Workflow

### Development Environment Architecture

This diagram maps the local development process to the underlying code entities and external dependencies.

```mermaid
graph TB
    subgraph "Local Development - Port 3000"
        NextDev["npm run dev<br/>(next dev)"]
        HMR["Hot Module Reload<br/>React Fast Refresh"]
    end
    
    subgraph "File System Entities"
        SrcFiles["src/**/*.ts<br/>src/**/*.tsx"]
        ConfigFiles["config.json<br/>data/db.sqlite"]
        PublicAssets["public/*"]
    end
    
    subgraph "External Integration"
        SearXNG_Dev["SearXNG Backend<br/>src/lib/searxng.ts"]
        LLM_APIs["Model Providers<br/>src/lib/models/providers/"]
        Ollama_Dev["Ollama (Local LLM)<br/>Port 11434"]
    end
    
    subgraph "Build Pipeline"
        NextStatic[".next/static"]
        NextServer[".next/standalone"]
    end
    
    NextDev --> HMR
    NextDev --> SrcFiles
    NextDev --> ConfigFiles
    NextDev --> PublicAssets
    
    NextDev --> SearXNG_Dev
    NextDev --> LLM_APIs
    NextDev --> Ollama_Dev
    
    NextDev -.Build.-> NextStatic
    NextDev -.Build.-> NextServer
```

**Sources:** [package.json:7](), [Dockerfile.slim:24-25](), [CONTRIBUTING.md:66](), [src/lib/searxng.ts:1-10]()

### Code Organization and Module Map

The codebase follows a clear separation between frontend components and backend logic.

```mermaid
graph LR
    subgraph "src/app - Next.js Routes"
        AppRoutes["page.tsx<br/>c/[id]/page.tsx<br/>discover/page.tsx"]
        APIRoutes["api/chat/route.ts<br/>api/search/route.ts<br/>api/config/route.ts"]
    end
    
    subgraph "src/components - React UI"
        ChatUI["MessageBox.tsx<br/>useChat.tsx"]
        Settings["SettingsDialog.tsx"]
        Widgets["Weather.tsx<br/>NewsWidget.tsx"]
    end
    
    subgraph "src/lib - Backend Logic"
        SearchAgent["agents/search/index.ts<br/>SearchAgent"]
        Classifier["agents/search/classifier.ts<br/>classify()"]
        Researcher["agents/search/researcher/index.ts<br/>Researcher"]
        ResearchActions["agents/search/researcher/actions/*"]
        ModelRegistry["models/registry.ts<br/>ModelRegistry"]
        Providers["models/providers/*"]
        DBLayer["db/index.ts<br/>Drizzle ORM"]
        Uploads["uploads/index.ts<br/>UploadStore"]
    end
    
    AppRoutes --> ChatUI
    ChatUI --> APIRoutes
    APIRoutes --> SearchAgent
    
    SearchAgent --> Classifier
    SearchAgent --> Researcher
    
    Researcher --> ResearchActions
    
    SearchAgent --> ModelRegistry
    ModelRegistry --> Providers
    
    SearchAgent --> DBLayer
    Researcher --> Uploads
```

**Sources:** [CONTRIBUTING.md:11-24]()

### Making Changes by Use Case

#### Modifying Search Behavior
The search pipeline is orchestrated by `SearchAgent` in `src/lib/agents/search`. It handles the transition from classification to research and finally to answer generation.

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `SearchAgent` | [src/lib/agents/search/index.ts]() | Orchestrates the entire pipeline |
| `classify` | [src/lib/agents/search/classifier.ts]() | Decides if research is needed |
| `Researcher` | [src/lib/agents/search/researcher/index.ts]() | Gathers background information |

**Sources:** [CONTRIBUTING.md:29-34]()

#### Adding Research Capabilities
Research tools (web, academic, social, uploads, scraping) live in `src/lib/agents/search/researcher/actions`. New tools must be registered in the actions index.

**Sources:** [CONTRIBUTING.md:35-39](), [docs/architecture/WORKING.md:39-43]()

#### Implementing Widgets
Widgets are structured helpers (weather, stocks, calculations) that run in parallel with research. They live in `src/lib/agents/search/widgets`.

**Sources:** [CONTRIBUTING.md:40-44](), [docs/architecture/WORKING.md:29-37]()

#### Integrating Model Providers
Providers live in `src/lib/models/providers`. To add a new one, implement the provider logic and wire it into `src/lib/models/registry.ts`.

**Sources:** [CONTRIBUTING.md:45-49](), [docs/architecture/README.md:29-36]()

---

## Key Development Concepts

### The Search Pipeline

Every chat request follows a structured execution flow involving classification, parallel execution of research/widgets, and final answer generation.

```mermaid
sequenceDiagram
    participant Client as "Frontend (useChat)"
    participant API as "POST /api/chat"
    participant Agent as "SearchAgent"
    participant Class as "classifier.ts"
    participant Res as "researcher/"
    participant Wid as "widgets/"
    participant Writer as "Writer Agent"
    
    Client->>API: User Message
    API->>Agent: Initiate Search
    
    Note over Agent,Class: Phase 1: Classification
    Agent->>Class: classify(query)
    Class-->>Agent: {researchNeeded, widgetsToRun}
    
    par Research & Widgets
        Agent->>Res: research()
        Res-->>Agent: Search Results
    and Widgets
        Agent->>Wid: execute()
        Wid-->>Agent: Structured Data
    end
    
    Note over Agent,Writer: Phase 3: Answer Generation
    Agent->>Writer: generateAnswer(context)
    Writer-->>Client: Streamed Response with Citations
```

**Sources:** [docs/architecture/WORKING.md:10-58](), [CONTRIBUTING.md:29-34]()

### Model Registry Pattern

The `ModelRegistry` abstracts model provider differences, allowing the system to use various LLMs for classification, writing, and embeddings interchangeably.

**Sources:** [CONTRIBUTING.md:45-49](), [src/lib/models/registry.ts:1-20]()

---

## Code Style and Conventions

### Formatting

Before committing changes, always run the formatter to maintain consistency:

```bash
npm run format:write
```

**Sources:** [CONTRIBUTING.md:79](), [package.json:11]()

### TypeScript Standards

Vane uses TypeScript for type safety across the stack. Developers should ensure code functions correctly through thorough testing and maintain strict typing where possible.

**Sources:** [CONTRIBUTING.md:74-78](), [package.json:71]()

---

## Testing and Debugging

### Manual Testing

1. Start the development environment with `npm run dev`.
2. Use the UI at `http://localhost:3000` to verify changes in the chat or search flow.
3. Check the terminal output for server-side logs from the `SearchAgent` or `Researcher`.

**Sources:** [CONTRIBUTING.md:62-67]()

### Inspecting Data

The SQLite database stores conversation history. You can inspect `data/db.sqlite` using standard SQLite tools to verify data persistence for chats and messages.

**Sources:** [Dockerfile.slim:15](), [CONTRIBUTING.md:19]()

---

## Contribution Workflow

### Before Committing

1. Ensure your code functions correctly by thorough testing.
2. Run `npm run format:write` to format your code.
3. Verify that your changes follow the project structure outlined in `CONTRIBUTING.md`.

**Sources:** [CONTRIBUTING.md:74-82]()

### Pull Request Process

1. Fork the repository.
2. Create a feature branch for your changes.
3. Submit a pull request with a clear description of the problem solved or feature added.

**Sources:** [CONTRIBUTING.md:1-4]()

---

## Next Steps

For specific development tasks:

- **Understand codebase structure:** See [Project Structure](#7.1)
- **Add a new AI provider:** See [Adding Model Providers](#7.2)
- **Create custom research tools:** See [Creating Research Actions](#7.3)
- **Understand build/deployment:** See [CI/CD Pipeline](#7.4)

**Sources:** [CONTRIBUTING.md:1-82](), [docs/architecture/README.md:1-38](), [docs/architecture/WORKING.md:1-72]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [data/.gitignore](data/.gitignore)
- [package.json](package.json)
- [public/icon-100.png](public/icon-100.png)
- [public/icon-50.png](public/icon-50.png)
- [public/icon.png](public/icon.png)
- [public/screenshots/p1.png](public/screenshots/p1.png)
- [public/screenshots/p1_small.png](public/screenshots/p1_small.png)
- [public/screenshots/p2.png](public/screenshots/p2.png)
- [public/screenshots/p2_small.png](public/screenshots/p2_small.png)
- [src/lib/utils/computeSimilarity.ts](src/lib/utils/computeSimilarity.ts)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



This document explains how the Vane codebase is organized, including the purpose of each major directory and the responsibilities of key modules. Understanding this structure is essential for navigating the code and making contributions.

Vane is a Next.js application built with TypeScript, following the App Router convention with a clear separation between frontend components, API routes, and backend logic.

**Sources:** [CONTRIBUTING.md:7-24]()

---

## Repository Layout

The project follows a modular structure where the core logic resides in `src/lib`, UI components in `src/components`, and routing in `src/app`.

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> SrcDir["src/"]
    Root --> Public["public/"]
    Root --> Drizzle["drizzle/"]
    Root --> Docs["docs/"]
    Root --> ConfigFiles["Configuration Files"]
    Root --> DataDir["data/"]
    
    SrcDir --> App["app/<br/>Next.js App Router"]
    SrcDir --> Components["components/<br/>React UI Components"]
    SrcDir --> Lib["lib/<br/>Backend Logic"]
    
    App --> AppRoutes["Page Routes<br/>(/, /c, /discover, /library)"]
    App --> ApiRoutes["api/<br/>API Route Handlers"]
    
    Lib --> Agents["agents/<br/>AI Agents"]
    Lib --> Models["models/<br/>LLM & Embedding Providers"]
    Lib --> Db["db/<br/>Database Layer"]
    Lib --> Config["config/<br/>Config Management"]
    Lib --> Utils["utils/<br/>Shared Utilities"]
```

**Sources:** [CONTRIBUTING.md:9-24](), [package.json:1-76]()

---

## Directory Structure Reference

### Top-Level Directories

| Directory | Purpose | Key Contents |
|-----------|---------|--------------|
| `src/` | All application source code | `app/`, `components/`, `lib/` |
| `public/` | Static assets served directly | Images (`public/icon-100.png`, `public/icon-50.png`, `public/icon.png`, `public/screenshots/p1_small.png`, `public/screenshots/p2_small.png`), fonts, favicon |
| `drizzle/` | Database migrations | SQL migration files |
| `data/` | Runtime data (created at runtime) | `db.sqlite`, `config.json`, uploads |

**Sources:** [CONTRIBUTING.md:9-24](), [package.json:1-12](), [data/.gitignore:1-2](), [public/icon-100.png:1-5](), [public/icon-50.png:1-5](), [public/icon.png:1-30](), [public/screenshots/p1_small.png:1-42](), [public/screenshots/p2_small.png:1-19]()

---

## `src/app` - Next.js App Router

The `app/` directory contains all pages and API routes using Next.js 16's App Router convention.

### Page Routes Structure

```mermaid
graph LR
    AppDir["src/app/"]
    
    AppDir --> PageRoot["page.tsx<br/>(Home - /)"]
    AppDir --> ChatRoute["c/[chatId]/<br/>page.tsx<br/>(Chat Page)"]
    AppDir --> DiscoverRoute["discover/<br/>page.tsx<br/>(Discover Page)"]
    AppDir --> LibraryRoute["library/<br/>page.tsx<br/>(Library Page)"]
    AppDir --> LayoutRoot["layout.tsx<br/>(Root Layout)"]
```

**Sources:** [CONTRIBUTING.md:12-15]()

### API Routes Structure

The `src/app/api/` directory contains all server-side API endpoints implemented as Next.js Route Handlers.

| Endpoint | HTTP Method | Purpose | Implementation |
|----------|-------------|---------|----------------|
| `/api/chat` | POST | Main chat interface with streaming | Delegates to `SearchAgent` |
| `/api/search` | POST | Programmatic search API | Delegates to `SearchAgent` |
| `/api/config` | GET/POST | System configuration management | Uses `configManager` |
| `/api/providers` | GET/POST | Model provider CRUD | Uses `configManager` |
| `/api/uploads` | POST | File upload and embedding | Uses `src/lib/uploads` |

**Sources:** [CONTRIBUTING.md:15-24]()

---

## `src/lib` - Backend Logic

The `lib/` directory contains the core business logic, including AI agents, database interactions, and configuration management.

### `src/lib/config` - Configuration Management
Vane uses a dual configuration system. The `serverRegistry.ts` handles server-side settings like `searxngURL` and model providers, while `clientRegistry.ts` manages user preferences stored in `localStorage`.

- **Server Config:** `getConfiguredModelProviders` retrieves providers from the central `configManager`.
- **Client Config:** `getTheme`, `getAutoMediaSearch`, and `getMeasurementUnit` access client-side state.

### `src/lib/agents/search` - Search Agent Pipeline
This is the core of Vane's intelligence. It is split into:
- **Classifier:** Decides if research is needed [CONTRIBUTING.md:32]().
- **Researcher:** Background information gathering using tools in `researcher/actions` [CONTRIBUTING.md:33-37]().
- **Widgets:** Parallel execution of structured results (Weather, Stocks, etc.) [CONTRIBUTING.md:42-43]().

### `src/lib/models` - Model Provider System
Vane abstracts different AI providers (OpenAI, Anthropic, Ollama, Gemini, etc.) through a registry system.
- Providers are implemented in `src/lib/models/providers` [CONTRIBUTING.md:47]().
- Models are loaded via `src/lib/models/registry.ts` [CONTRIBUTING.md:20]().

### `src/lib/utils` - Shared Utilities
Contains helper functions used across the backend, such as `computeSimilarity` for vector math in search operations [src/lib/utils/computeSimilarity.ts:1-22]().

**Sources:** [CONTRIBUTING.md:16-24](), [src/lib/utils/computeSimilarity.ts:1-22]()

---

## Configuration and Tooling

### Project Configuration

```mermaid
graph TB
    subgraph ConfigFiles ["Project Config"]
        Pkg["package.json"]
        TS["tsconfig.json"]
        GitIgnore[".gitignore"]
    end

    Pkg --> Scripts["Scripts: dev, build, start"]
    TS --> Paths["Path Aliases: @/* -> src/*"]
    GitIgnore --> Exclusions["Ignored files/directories: node_modules/, .next/, .env*, db.sqlite, /searxng"]
```

**Key Configuration Details:**
- **Path Aliases:** The project uses `@/*` to refer to the `src/` directory for cleaner imports [tsconfig.json:20-22]().
- **Dependencies:** The project relies on `next` 16, `drizzle-orm` for database, and various AI SDKs like `openai` and `ollama` [package.json:13-56]().
- **Ignored Files:** The `.gitignore` file specifies files and directories that should not be tracked by Git, including build outputs, environment variables, and the SQLite database file [.gitignore:1-40]().

**Sources:** [package.json:1-80](), [tsconfig.json:1-33](), [.gitignore:1-40]()

---

## Development Workflow

### Key Scripts
| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `next dev` | Start development server [package.json:7]() |
| `build` | `next build --webpack` | Production build [package.json:8]() |
| `format:write` | `prettier . --write` | Format codebase [package.json:11]() |

### Local Setup
1. Run `npm install` to install dependencies [CONTRIBUTING.md:64]().
2. Use `npm run dev` to start the app [CONTRIBUTING.md:65]().
3. Database migrations are applied automatically on startup [CONTRIBUTING.md:68]().

**Sources:** [package.json:6-12](), [CONTRIBUTING.md:60-72]()

---

# Page: Adding Model Providers

# Adding Model Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/config/index.ts](src/lib/config/index.ts)
- [src/lib/config/types.ts](src/lib/config/types.ts)
- [src/lib/models/base/embedding.ts](src/lib/models/base/embedding.ts)
- [src/lib/models/base/provider.ts](src/lib/models/base/provider.ts)
- [src/lib/models/providers/anthropic/anthropicLLM.ts](src/lib/models/providers/anthropic/anthropicLLM.ts)
- [src/lib/models/providers/anthropic/index.ts](src/lib/models/providers/anthropic/index.ts)
- [src/lib/models/providers/index.ts](src/lib/models/providers/index.ts)
- [src/lib/models/providers/lemonade/index.ts](src/lib/models/providers/lemonade/index.ts)
- [src/lib/models/providers/lemonade/lemonadeEmbedding.ts](src/lib/models/providers/lemonade/lemonadeEmbedding.ts)
- [src/lib/models/providers/lemonade/lemonadeLLM.ts](src/lib/models/providers/lemonade/lemonadeLLM.ts)
- [src/lib/uploads/store.ts](src/lib/uploads/store.ts)
- [src/lib/utils/hash.ts](src/lib/utils/hash.ts)

</details>



This document provides a step-by-step guide for integrating new AI model providers into Vane. It covers the provider architecture, required interfaces, and the registration process.

For information about how the model provider system works at runtime, see [Model Provider System](#3.3). For details on the model abstraction interfaces, see [Model Abstractions](#6.3).

## Provider Architecture Overview

Vane's model provider system uses a polymorphic architecture where each provider implements a standard interface. The `ModelRegistry` loads providers at startup and uses them to instantiate chat and embedding models on demand.

### Provider System Component Diagram

```mermaid
graph TB
    subgraph "Registry Space"
    Registry["ModelRegistry<br/>(src/lib/models/registry.ts)"]
    ProviderIndex["providers Record<br/>(src/lib/models/providers/index.ts)"]
    end
    
    subgraph "Base Abstractions"
    BaseProvider["BaseModelProvider&lt;CONFIG&gt;<br/>(src/lib/models/base/provider.ts)"]
    BaseLLMClass["BaseLLM&lt;CONFIG&gt;<br/>(src/lib/models/base/llm.ts)"]
    BaseEmbedClass["BaseEmbedding&lt;CONFIG&gt;<br/>(src/lib/models/base/embedding.ts)"]
    end
    
    subgraph "Implementation Examples"
    OllamaProvider["OllamaProvider<br/>(src/lib/models/providers/ollama/index.ts)"]
    OllamaLLM["OllamaLLM<br/>(src/lib/models/providers/ollama/ollamaLLM.ts)"]
    
    OpenAIProvider["OpenAIProvider<br/>(src/lib/models/providers/openai/index.ts)"]
    OpenAILLM["OpenAILLM<br/>(src/lib/models/providers/openai/openaiLLM.ts)"]
    
    LemonadeProvider["LemonadeProvider<br/>(src/lib/models/providers/lemonade/index.ts)"]
    LemonadeLLM["LemonadeLLM<br/>extends OpenAILLM"]
    end
    
    Registry -->|"initializes using"| ProviderIndex
    ProviderIndex -->|"maps keys to"| OllamaProvider
    ProviderIndex -->|"maps keys to"| OpenAIProvider
    ProviderIndex -->|"maps keys to"| LemonadeProvider
    
    OllamaProvider --|> BaseProvider
    OpenAIProvider --|> BaseProvider
    LemonadeProvider --|> BaseProvider
    
    OllamaProvider -->|"instantiates"| OllamaLLM
    OpenAIProvider -->|"instantiates"| OpenAILLM
    LemonadeProvider -->|"instantiates"| LemonadeLLM
    
    OllamaLLM --|> BaseLLMClass
    OpenAILLM --|> BaseLLMClass
    LemonadeLLM --|> OpenAILLM
```

**Sources:** [src/lib/models/base/provider.ts:1-45](), [src/lib/models/providers/index.ts:1-35](), [src/lib/models/providers/lemonade/index.ts:153]()

## Required Components

Every model provider implementation requires three main components:

| Component | Purpose | Base Class | Required Methods |
|-----------|---------|------------|------------------|
| **Provider Class** | Manages provider lifecycle, configuration, and model instantiation | `BaseModelProvider<CONFIG>` | `getDefaultModels()`, `getModelList()`, `loadChatModel()`, `loadEmbeddingModel()` |
| **LLM Class** | Implements chat/completion model interface | `BaseLLM<CONFIG>` | `generateText()`, `streamText()`, `generateObject()`, `streamObject()` |
| **Embedding Class** | Implements text embedding interface | `BaseEmbedding<CONFIG>` | `embedText()`, `embedChunks()` |

Additionally, the provider class must implement three static methods required by the `ProviderConstructor` type:
- `parseAndValidate(raw: any): CONFIG` - Validates and parses configuration.
- `getProviderConfigFields(): UIConfigField[]` - Defines settings UI fields.
- `getProviderMetadata(): ProviderMetadata` - Provides provider display information.

**Sources:** [src/lib/models/base/provider.ts:6-33](), [src/lib/models/base/embedding.ts:1-9]()

## Step 1: Define Configuration Interface

Define the configuration interface for your provider. This should include all required credentials and connection details.

```typescript
type YourProviderConfig = {
  apiKey: string;
  baseURL?: string;
  model: string;
  options?: GenerateOptions;
};
```

Example configurations from existing providers:

| Provider | Required Fields | Optional Fields |
|----------|----------------|-----------------|
| `OpenAIConfig` | `apiKey`, `model` | `baseURL`, `options` |
| `OllamaConfig` | `baseURL`, `model` | `options` |
| `AnthropicConfig` | `apiKey` | - |
| `LemonadeConfig` | `baseURL` | `apiKey` |

**Sources:** [src/lib/models/providers/anthropic/index.ts:9-11](), [src/lib/models/providers/lemonade/index.ts:10-13]()

## Step 2: Implement the LLM Class

Create a class that extends `BaseLLM<CONFIG>` and implements all required methods. The LLM class handles communication with the model API.

### Core Method Signatures

The `BaseLLM` class defines four abstract methods that must be implemented:

```typescript
abstract generateText(input: GenerateTextInput): Promise<GenerateTextOutput>;
abstract streamText(input: GenerateTextInput): AsyncGenerator<StreamTextOutput>;
abstract generateObject<T>(input: GenerateObjectInput): Promise<z.infer<T>>;
abstract streamObject<T>(input: GenerateObjectInput): AsyncGenerator<Partial<z.infer<T>>>;
```

**Sources:** [src/lib/models/base/llm.ts:10-20]()

### Implementation Pattern: generateText

The `generateText` method performs a non-streaming completion. Key responsibilities:
- Convert Vane's `Message[]` format to provider-specific format via `convertToOllamaMessages` or `convertToOpenAIMessages`.
- Transform tool schemas to provider format.
- Map generation options (temperature, topP, maxTokens, etc.).
- Parse response and extract content and tool calls.

**Sources:** [src/lib/models/providers/ollama/ollamaLLM.ts:71-121]()

### Implementation Pattern: streamText

The `streamText` method returns an async generator for streaming completions.

Key points:
- Return `AsyncGenerator<StreamTextOutput>`.
- Yield chunks with `contentChunk`, `toolCallChunk`, and `done` fields.
- Handle partial tool call accumulation across chunks (see `OpenAILLM` for index-based tracking).

**Sources:** [src/lib/models/providers/ollama/ollamaLLM.ts:123-184]()

### Implementation Pattern: generateObject

The `generateObject` method enforces structured output using a Zod schema.

Key implementation details:
- Use `z.toJSONSchema(input.schema)` to communicate requirements to the provider.
- Use `repairJson` from `@toolsycc/json-repair` to handle potential syntax issues in the model output.

**Sources:** [src/lib/models/providers/ollama/ollamaLLM.ts:186-221]()

### Reusing Existing Implementations

If your provider uses an OpenAI-compatible API, you can extend `OpenAILLM` directly:
[src/lib/models/providers/anthropic/anthropicLLM.ts:1-5]()
[src/lib/models/providers/lemonade/lemonadeLLM.ts:1-5]()

**Sources:** [src/lib/models/providers/anthropic/anthropicLLM.ts:1-5](), [src/lib/models/providers/lemonade/lemonadeLLM.ts:1-5]()

## Step 3: Implement the Embedding Class

Create a class that extends `BaseEmbedding<CONFIG>` to handle text embeddings. Like with LLM classes, if your provider uses an OpenAI-compatible embedding API, extend `OpenAIEmbedding`:
[src/lib/models/providers/lemonade/lemonadeEmbedding.ts:1-5]()

**Sources:** [src/lib/models/base/embedding.ts:1-9](), [src/lib/models/providers/lemonade/lemonadeEmbedding.ts:1-5]()

## Step 4: Implement the Provider Class

The provider class manages the lifecycle and acts as a factory for model instances.

### Model Listing Implementation

Providers must implement `getDefaultModels` and `getModelList`. `getModelList` typically merges API-provided models with user-defined custom models:
[src/lib/models/providers/lemonade/index.ts:81-92]()

**Sources:** [src/lib/models/providers/lemonade/index.ts:81-92](), [src/lib/models/providers/anthropic/index.ts:60-68]()

### loadChatModel Implementation

This method instantiates an LLM instance for a specific model key:
[src/lib/models/providers/lemonade/index.ts:94-110]()

**Sources:** [src/lib/models/providers/lemonade/index.ts:94-110]()

### Configuration Field Definition

The static `getProviderConfigFields` method defines the UI for the settings page:
[src/lib/models/providers/lemonade/index.ts:15-36]()

Fields are defined as `UIConfigField` objects specifying `type` (string, password, etc.), `key`, `name`, and an optional `env` variable for automatic population.

**Sources:** [src/lib/models/providers/lemonade/index.ts:15-36]()

## Step 5: Register the Provider

Register your provider in `src/lib/models/providers/index.ts` to make it available to the `ModelRegistry` and the UI.

### Provider Registration Logic

```mermaid
graph LR
    subgraph "Registry Code Space"
    ProvidersIndex["providers Record<br/>(src/lib/models/providers/index.ts)"]
    ConfigManagerInitEnv["ConfigManager.initializeFromEnv()<br/>(src/lib/config/index.ts)"]
    GetModelProvidersUIConfigSection["getModelProvidersUIConfigSection()<br/>(src/lib/models/providers/index.ts)"]
    end
    
    subgraph "Provider Implementations"
    OpenAI["OpenAIProvider"]
    Ollama["OllamaProvider"]
    YourNew["YourNewProvider"]
    end
    
    ProvidersIndex -->|"key: 'openai'"| OpenAI
    ProvidersIndex -->|"key: 'ollama'"| Ollama
    ProvidersIndex -->|"key: 'yourprovider'"| YourNew
    
    ConfigManagerInitEnv --> GetModelProvidersUIConfigSection
    GetModelProvidersUIConfigSection --> ProvidersIndex
    GetModelProvidersUIConfigSection -- maps to --> "UIConfigSections.modelProviders"
```

The `providers` object in `src/lib/models/providers/index.ts` is a central registry mapping string keys to `ProviderConstructor` instances.
[src/lib/models/providers/index.ts:12-21]()

The `ConfigManager` uses `getModelProvidersUIConfigSection()` to dynamically populate the UI configuration for model providers. This function iterates through the `providers` record, calls `getProviderConfigFields()` and `getProviderMetadata()` on each registered provider, and constructs the `ModelProviderUISection` objects.
[src/lib/models/providers/index.ts:23-35]()
[src/lib/config/index.ts:177-179]()

This ensures that any new provider added to the `providers` object will automatically appear in the Vane UI for configuration.

**Sources:** [src/lib/models/providers/index.ts:12-21](), [src/lib/models/providers/index.ts:23-35](), [src/lib/config/index.ts:177-179]()

## Summary Checklist

1.  **Define Config**: Create a type for provider settings.
2.  **Implement LLM**: Extend `BaseLLM` (or `OpenAILLM`). Implement `generateText`, `streamText`, `generateObject`, and `streamObject`.
3.  **Implement Embedding**: Extend `BaseEmbedding` (or `OpenAIEmbedding`).
4.  **Implement Provider**: Extend `BaseModelProvider`. Implement `getDefaultModels`, `getModelList`, `loadChatModel`, and `loadEmbeddingModel`. Add static methods `getProviderConfigFields`, `getProviderMetadata`, and `parseAndValidate`.
5.  **Register**: Add the provider class to the `providers` object in `src/lib/models/providers/index.ts`.

**Sources:** [src/lib/models/base/provider.ts:28-33](), [src/lib/models/providers/index.ts:12-21]()

---

# Page: Creating Research Actions

# Creating Research Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/agents/search/classifier.ts](src/lib/agents/search/classifier.ts)
- [src/lib/agents/search/researcher/actions/index.ts](src/lib/agents/search/researcher/actions/index.ts)
- [src/lib/agents/search/researcher/actions/registry.ts](src/lib/agents/search/researcher/actions/registry.ts)
- [src/lib/agents/search/researcher/actions/search/academicSearch.ts](src/lib/agents/search/researcher/actions/search/academicSearch.ts)
- [src/lib/agents/search/researcher/actions/search/socialSearch.ts](src/lib/agents/search/researcher/actions/search/socialSearch.ts)
- [src/lib/agents/search/researcher/actions/search/webSearch.ts](src/lib/agents/search/researcher/actions/search/webSearch.ts)
- [src/lib/agents/search/researcher/actions/uploadsSearch.ts](src/lib/agents/search/researcher/actions/uploadsSearch.ts)
- [src/lib/agents/search/researcher/index.ts](src/lib/agents/search/researcher/index.ts)
- [src/lib/agents/search/types.ts](src/lib/agents/search/types.ts)

</details>



This document provides a comprehensive guide for creating new research actions (tools) that the Researcher agent can use to gather information. Research actions are the building blocks of Vane's agentic research system, allowing the LLM to perform web searches, scrape URLs, query uploaded files, and other information-gathering operations.

For information about the broader research system and how the Researcher orchestrates these actions, see [Researcher and Research Actions](6.2).

---

## Architecture Overview

Research actions are modular tools that extend the capabilities of Vane's Researcher agent. The system uses a registry pattern where actions are registered centrally and dynamically selected based on the current search context.

### Research Action System Architecture

```mermaid
graph TB
    subgraph "Researcher Agent"
        ResearcherMain["Researcher.research()"]
        ActionSelection["Action Selection Logic"]
    end
    
    subgraph "Action Registry"
        Registry["ActionRegistry<br/>Static Registry"]
        RegisterMethod["register(action)"]
        GetAvailable["getAvailableActions(config)"]
        GetTools["getAvailableActionTools(config)"]
        Execute["execute(name, params)"]
    end
    
    subgraph "ResearchAction Interface"
        Interface["ResearchAction&lt;TSchema&gt;<br/>name: string<br/>schema: ZodObject<br/>getToolDescription(config)<br/>getDescription(config)<br/>enabled(config)<br/>execute(params, additionalConfig)"]
    end
    
    subgraph "Action Implementations"
        WebSearch["webSearchAction<br/>src/.../webSearch.ts"]
        AcademicSearch["academicSearchAction<br/>src/.../academicSearch.ts"]
        SocialSearch["socialSearchAction<br/>src/.../socialSearch.ts"]
        UploadsSearch["uploadsSearchAction<br/>src/.../uploadsSearch.ts"]
        ScrapeURL["scrapeURLAction<br/>src/.../scrapeURL.ts"]
        Plan["planAction<br/>__reasoning_preamble"]
        Done["doneAction<br/>done"]
    end
    
    subgraph "External Services"
        SearXNG["searchSearxng()"]
        UploadStore["UploadStore"]
        HTTP["HTTP Fetch"]
    end
    
    subgraph "State Management"
        Session["SessionManager"]
        ResearchBlock["ResearchBlock<br/>subSteps[]"]
    end
    
    WebSearch -.implements.-> Interface
    AcademicSearch -.implements.-> Interface
    SocialSearch -.implements.-> Interface
    UploadsSearch -.implements.-> Interface
    ScrapeURL -.implements.-> Interface
    Plan -.implements.-> Interface
    Done -.implements.-> Interface
    
    RegisterMethod --> Registry
    Registry --> GetAvailable
    Registry --> GetTools
    Registry --> Execute
    
    WebSearch --> RegisterMethod
    AcademicSearch --> RegisterMethod
    SocialSearch --> RegisterMethod
    UploadsSearch --> RegisterMethod
    ScrapeURL --> RegisterMethod
    Plan --> RegisterMethod
    Done --> RegisterMethod
    
    ResearcherMain --> ActionSelection
    ActionSelection --> GetAvailable
    ActionSelection --> GetTools
    ActionSelection --> Execute
    
    WebSearch --> SearXNG
    AcademicSearch --> SearXNG
    SocialSearch --> SearXNG
    UploadsSearch --> UploadStore
    ScrapeURL --> HTTP
    
    Execute --> Session
    Session --> ResearchBlock
```

**Sources:**
- [src/lib/agents/search/types.ts:102-123]()
- [src/lib/agents/search/researcher/actions/registry.ts:11-105]()
- [src/lib/agents/search/researcher/actions/index.ts:1-18]()
- [src/lib/agents/search/researcher/index.ts:9-221]()

---

## ResearchAction Interface

All research actions must implement the `ResearchAction` interface defined in [src/lib/agents/search/types.ts:102-123](). This interface ensures consistency and provides the hooks needed for dynamic action selection and execution.

### Interface Definition

```typescript
export interface ResearchAction<
  TSchema extends z.ZodObject<any> = z.ZodObject<any>,
> {
  name: string;
  schema: z.ZodObject<any>;
  getToolDescription: (config: { mode: SearchAgentConfig['mode'] }) => string;
  getDescription: (config: { mode: SearchAgentConfig['mode'] }) => string;
  enabled: (config: {
    classification: ClassifierOutput;
    fileIds: string[];
    mode: SearchAgentConfig['mode'];
    sources: SearchSources[];
  }) => boolean;
  execute: (
    params: z.infer<TSchema>,
    additionalConfig: AdditionalConfig & {
      researchBlockId: string;
      fileIds: string[];
      mode: SearchAgentConfig['mode'];
    },
  ) => Promise<ActionOutput>;
}
```

### Interface Properties

| Property | Type | Purpose |
|----------|------|---------|
| `name` | `string` | Unique identifier for the action. Used by the LLM to call the tool. |
| `schema` | `z.ZodObject<any>` | Zod schema defining the action's parameters. Provides validation and type safety. |
| `getToolDescription(config)` | `(config) => string` | Short description shown to the LLM in the tool list. Should be concise. |
| `getDescription(config)` | `(config) => string` | Detailed description and usage guidelines included in the system prompt. |
| `enabled(config)` | `(config) => boolean` | Conditional logic determining if the action should be available based on context. |
| `execute(params, additionalConfig)` | `async (params, config) => Promise<ActionOutput>` | The action's implementation. Performs the actual work and returns results. |

**Sources:**
- [src/lib/agents/search/types.ts:102-123]()

---

## Action Lifecycle

Understanding the complete lifecycle of a research action helps in creating effective implementations.

### Action Registration and Execution Flow

```mermaid
sequenceDiagram
    participant Module as "Action Module<br/>(e.g., webSearch.ts)"
    participant Index as "index.ts<br/>Registration Point"
    participant Registry as "ActionRegistry"
    participant Researcher as "Researcher.research()"
    participant LLM as "LLM with Tools"
    participant Execute as "Action.execute()"
    participant Session as "SessionManager"
    
    Note over Module,Index: 1. Registration Phase (Startup)
    Module->>Index: Import webSearchAction
    Index->>Registry: ActionRegistry.register(webSearchAction)
    Registry->>Registry: Store in actions Map
    
    Note over Researcher,Registry: 2. Action Selection Phase
    Researcher->>Registry: getAvailableActions(config)
    Registry->>Registry: Filter by enabled(config)
    Registry-->>Researcher: Available actions list
    Researcher->>Registry: getAvailableActionTools(config)
    Registry-->>Researcher: Tool definitions for LLM
    
    Note over Researcher,LLM: 3. LLM Decision Phase
    Researcher->>LLM: streamText(messages, tools)
    LLM->>LLM: Decide which tools to call
    LLM-->>Researcher: ToolCall[] (name + arguments)
    
    Note over Researcher,Execute: 4. Execution Phase
    Researcher->>Registry: executeAll(toolCalls, additionalConfig)
    Registry->>Execute: execute(params, additionalConfig)
    
    par Action Execution
        Execute->>Execute: Validate params with schema
        Execute->>Session: Update research block (searching)
        Execute->>Execute: Perform action logic
        Execute->>Session: Update research block (results)
    end
    
    Execute-->>Registry: ActionOutput
    Registry-->>Researcher: ActionOutput[]
    Researcher->>Researcher: Add results to message history
```

**Sources:**
- [src/lib/agents/search/researcher/actions/index.ts:1-18]()
- [src/lib/agents/search/researcher/actions/registry.ts:11-105]()
- [src/lib/agents/search/researcher/index.ts:68-183]()

---

## Creating a New Research Action

This section provides a step-by-step guide for implementing a new research action.

### Step 1: Create the Action File

Create a new file in `src/lib/agents/search/researcher/actions/` with a descriptive name, such as `myAction.ts`.

### Step 2: Define the Parameter Schema

Define a Zod schema for the action's parameters:

```typescript
import z from 'zod';
import { ResearchAction } from '../../types';

const actionSchema = z.object({
  query: z.string().describe('The search query to process'),
  limit: z.number().optional().describe('Maximum number of results'),
});
```

Parameter schemas serve two purposes:
1. **Validation**: Ensures the LLM provides valid inputs
2. **LLM Guidance**: Descriptions help the LLM understand what to provide

**Sources:**
- [src/lib/agents/search/researcher/actions/search/webSearch.ts:6-11]()
- [src/lib/agents/search/researcher/actions/uploadsSearch.ts:5-11]()

### Step 3: Write Action Descriptions

Provide both short and detailed descriptions:

```typescript
const shortDescription = 'Brief one-line description for tool list';

const detailedDescription = `
Detailed description with:
- When to use this tool
- How to use it effectively
- Examples of good usage
- Warnings about misuse
`;
```

The detailed description is crucial as it guides the LLM's behavior. Study existing actions like [src/lib/agents/search/researcher/actions/search/webSearch.ts:13-57]() for mode-specific guidance patterns.

**Sources:**
- [src/lib/agents/search/researcher/actions/search/webSearch.ts:13-57]()
- [src/lib/agents/search/researcher/actions/uploadsSearch.ts:22-28]()

### Step 4: Implement the Action Object

Create the action object implementing the `ResearchAction` interface:

```typescript
const myAction: ResearchAction<typeof actionSchema> = {
  name: 'my_action',
  schema: actionSchema,
  
  getToolDescription: (config) => shortDescription,
  
  getDescription: (config) => {
    // Return mode-specific descriptions if needed
    switch (config.mode) {
      case 'speed': return speedModeDescription;
      case 'balanced': return balancedModeDescription;
      case 'quality': return qualityModeDescription;
      default: return detailedDescription;
    }
  },
  
  enabled: (config) => {
    // Define when this action should be available
    return config.sources.includes('web') && 
           !config.classification.classification.skipSearch;
  },
  
  execute: async (params, additionalConfig) => {
    // Implementation here
  },
};

export default myAction;
```

**Sources:**
- [src/lib/agents/search/researcher/actions/search/webSearch.ts:59-112]()
- [src/lib/agents/search/researcher/actions/search/academicSearch.ts:22-59]()

### Step 5: Implement the Execute Method

The `execute` method is where the actual work happens. Key considerations:

#### A. Update SessionManager Progress

Update the research block to show real-time progress. For example, in `uploadsSearch.ts`, a `upload_searching` block is emitted:

```typescript
execute: async (params, additionalConfig) => {
    const researchBlock = additionalConfig.session.getBlock(
      additionalConfig.researchBlockId,
    );

    if (researchBlock && researchBlock.type === 'research') {
      researchBlock.data.subSteps.push({
        id: crypto.randomUUID(),
        type: 'upload_searching',
        queries: input.queries,
      });

      additionalConfig.session.updateBlock(additionalConfig.researchBlockId, [
        {
          op: 'replace',
          path: '/data/subSteps',
          value: researchBlock.data.subSteps,
        },
      ]);
    }
}
```

**Sources:**
- [src/lib/agents/search/researcher/actions/search/webSearch.ts:92-105]()
- [src/lib/agents/search/researcher/actions/uploadsSearch.ts:33-50]()

#### B. Perform Core Logic

Execute the action's primary functionality, such as calling external APIs or processing data. For search actions, this usually involves calling `executeSearch` (for web/academic/social searches) or `UploadStore.query` (for uploaded files).

**Sources:**
- [src/lib/agents/search/researcher/actions/search/webSearch.ts:98-105]()
- [src/lib/agents/search/researcher/actions/uploadsSearch.ts:52-57]()

#### C. Return ActionOutput

Return the appropriate output type:

```typescript
return {
  type: 'search_results',
  results,
};
```

The `ActionOutput` type union includes:
- `SearchActionOutput`: For search results with `Chunk[]` [src/lib/agents/search/types.ts:83-86]()
- `DoneActionOutput`: To signal completion [src/lib/agents/search/types.ts:88-90]()
- `ReasoningResearchAction`: For reasoning steps [src/lib/agents/search/types.ts:92-95]()

**Sources:**
- [src/lib/agents/search/types.ts:97-100]()
- [src/lib/agents/search/researcher/actions/search/webSearch.ts:107-110]()
- [src/lib/agents/search/researcher/actions/uploadsSearch.ts:95-98]()

### Step 6: Register the Action

Add the action to the registry in [src/lib/agents/search/researcher/actions/index.ts]():

```typescript
import myAction from './myAction';

ActionRegistry.register(myAction);
```

**Sources:**
- [src/lib/agents/search/researcher/actions/index.ts:1-18]()

---

## Action Implementation Patterns

Study these patterns from existing actions to create robust implementations.

### Pattern 1: Mode-Specific Behavior

Actions can adapt their behavior based on the search mode (speed/balanced/quality):

```typescript
getDescription: (config) => {
    switch (config.mode) {
      case 'speed':
        prompt = speedModePrompt;
        break;
      case 'balanced':
        prompt = balancedModePrompt;
        break;
      case 'quality':
        prompt = qualityModePrompt;
        break;
      default:
        prompt = speedModePrompt;
        break;
    }
    return prompt;
}
```

Mode affects:
- **Iteration limits**: Speed mode allows 2 iterations, balanced allows 6, quality allows 25 [src/lib/agents/search/researcher/index.ts:15-20]()
- **Tool availability**: The `__reasoning_preamble` action is disabled in speed mode [src/lib/agents/search/researcher/actions/registry.ts:29]() (implicitly, as `planAction`'s `enabled` method handles this).

**Sources:**
- [src/lib/agents/search/researcher/actions/search/webSearch.ts:64-83]()
- [src/lib/agents/search/researcher/index.ts:15-20]()

### Pattern 2: Conditional Enablement

Use the `enabled` function to control when actions are available based on the `ClassifierOutput` and config. The `ClassifierOutput` type [src/lib/agents/search/types.ts:52-63]() contains boolean flags like `skipSearch`, `personalSearch`, `academicSearch`, and `discussionSearch` which are determined by the `Classifier` [src/lib/agents/search/classifier.ts:37-50]() based on the user's query.

For example, `webSearchAction` is enabled if `web` is an allowed source and `skipSearch` is false:
```typescript
enabled: (config) =>
    config.sources.includes('web') &&
    config.classification.classification.skipSearch === false,
```
Similarly, `academicSearchAction` is enabled if `academic` is an allowed source, `skipSearch` is false, and `academicSearch` is true:
```typescript
enabled: (config) =>
    config.sources.includes('academic') &&
    config.classification.classification.skipSearch === false &&
    config.classification.classification.academicSearch === true,
```
And `uploadsSearchAction` is enabled if `personalSearch` is true and there are `fileIds`, or if there are `fileIds` regardless of `personalSearch`:
```typescript
enabled: (config) =>
    (config.classification.classification.personalSearch &&
      config.fileIds.length > 0) ||
    config.fileIds.length > 0,
```

**Sources:**
- [src/lib/agents/search/researcher/actions/search/webSearch.ts:84-86]()
- [src/lib/agents/search/researcher/actions/search/academicSearch.ts:28-31]()
- [src/lib/agents/search/researcher/actions/search/socialSearch.ts:28-31]()
- [src/lib/agents/search/researcher/actions/uploadsSearch.ts:15-18]()
- [src/lib/agents/search/types.ts:52-63]()
- [src/lib/agents/search/classifier.ts:37-50]()

### Pattern 3: Result Deduplication

The `Researcher` class performs deduplication and merging of results by URL after all actions in an iteration are complete. This ensures that if multiple searches return the same URL, their content is combined rather than duplicated.

**Sources:**
- [src/lib/agents/search/researcher/index.ts:189-208]()

---

## Integration with SessionManager

Research actions communicate progress through the `SessionManager`, enabling real-time UI updates via Server-Sent Events.

### SessionManager Update Flow

```mermaid
graph LR
    subgraph "Action Execution"
        Start["Action.execute() begins"]
        GetBlock["getBlock(researchBlockId)"]
        AddSubStep["Add substep to subSteps[]"]
        UpdateBlock["updateBlock(blockId, patches)"]
    end
    
    subgraph "SessionManager"
        BlockStore["Block Storage<br/>Map&lt;blockId, Block&gt;"]
        EventEmitter["EventEmitter"]
        SSE["SSE Stream to Client"]
    end
    
    subgraph "Research Block Structure"
        ResearchBlock["ResearchBlock<br/>type: 'research'<br/>data.subSteps[]"]
        SubSteps["SubSteps:<br/>- searching<br/>- search_results<br/>- reading<br/>- reasoning<br/>- upload_searching<br/>- upload_search_results"]
    end
    
    Start --> GetBlock
    GetBlock --> BlockStore
    BlockStore --> ResearchBlock
    ResearchBlock --> SubSteps
    GetBlock --> AddSubStep
    AddSubStep --> UpdateBlock
    UpdateBlock --> BlockStore
    UpdateBlock --> EventEmitter
    EventEmitter --> SSE
```

### SubStep Types

Research actions can create various substep types within a research block:

| SubStep Type | Purpose | Created By |
|--------------|---------|------------|
| `reading` | Shows URLs being scraped | `scrape_url` action [src/lib/agents/search/researcher/actions/scrapeURL.ts:92]() |
| `reasoning` | Displays LLM's reasoning | `__reasoning_preamble` action [src/lib/agents/search/researcher/index.ts:98-101]() |
| `upload_searching` | Shows queries being run against uploaded files | `uploads_search` action [src/lib/agents/search/researcher/actions/uploadsSearch.ts:39-41]() |
| `upload_search_results` | Displays results from uploaded file search | `uploads_search` action [src/lib/agents/search/researcher/actions/uploadsSearch.ts:80-83]() |

**Sources:**
- [src/lib/agents/search/researcher/actions/scrapeURL.ts:90-113]()
- [src/lib/agents/search/researcher/index.ts:98-110]()
- [src/lib/agents/search/researcher/actions/uploadsSearch.ts:33-50]()
- [src/lib/agents/search/researcher/actions/uploadsSearch.ts:79-93]()

---

## Special Actions

Two actions have special behavior in the research system.

### The `__reasoning_preamble` Action

The `__reasoning_preamble` action (also called `planAction`) captures the LLM's reasoning before each tool call in balanced and quality modes:

- **Purpose**: Records research strategy and thought process.
- **Availability**: Enabled only in balanced and quality modes [src/lib/agents/search/researcher/actions/registry.ts:29]() (via `planAction`'s `enabled` method).
- **Requirement**: The system prompt instructs the LLM to call this before every tool call in these modes [src/lib/prompts/search/researcher.ts:112]().
- **Output Type**: `ReasoningResearchAction` [src/lib/agents/search/types.ts:92-95]().

**Sources:**
- [src/lib/agents/search/researcher/actions/registry.ts:29]()
- [src/lib/prompts/search/researcher.ts:112]()
- [src/lib/agents/search/types.ts:92-95]()
- [src/lib/agents/search/researcher/index.ts:90-135]()

### The `done` Action

The `done` action signals research completion:

- **Purpose**: Tells the Researcher to stop iterating and proceed to answer generation.
- **Schema**: Empty object (no parameters) [src/lib/agents/search/researcher/actions/done.ts:12]().
- **Output Type**: `DoneActionOutput` [src/lib/agents/search/types.ts:88-90]().

The Researcher checks for `done` in [src/lib/agents/search/researcher/index.ts:154-156]() and breaks the iteration loop when detected.

**Sources:**
- [src/lib/agents/search/researcher/actions/done.ts:1-24]()
- [src/lib/agents/search/researcher/index.ts:154-156]()
- [src/lib/agents/search/types.ts:88-90]()

---

## Summary

Creating a research action involves:

1. **Defining the schema** using Zod for parameter validation.
2. **Writing descriptions** that guide the LLM effectively, with mode-specific variants.
3. **Implementing enablement logic** based on classification and config.
4. **Building the execute method** to perform logic and update the session.
5. **Registering the action** in the `ActionRegistry`.

**Sources:**
- [src/lib/agents/search/types.ts:102-123]()
- [src/lib/agents/search/researcher/actions/registry.ts:11-105]()
- [src/lib/agents/search/researcher/actions/index.ts:1-18]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.assets/vane-screenshot.png](.assets/vane-screenshot.png)
- [.dockerignore](.dockerignore)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/custom.md](.github/ISSUE_TEMPLATE/custom.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [.prettierrc.js](.prettierrc.js)
- [Dockerfile.slim](Dockerfile.slim)

</details>



## Purpose and Scope

This document describes Vane's Continuous Integration and Continuous Deployment (CI/CD) pipeline, which automates the building and publishing of Docker images to DockerHub. The pipeline handles multi-architecture builds (AMD64 and ARM64), manages two image variants (full and slim), and implements a comprehensive tagging strategy for different release channels.

For information about deploying these images, see [Docker Deployment](#2.3). For updating existing deployments, refer to the update documentation at [docs/installation/UPDATING.md:1-81]().

---

## CI/CD Architecture Overview

The CI/CD pipeline is implemented as a single GitHub Actions workflow that orchestrates multi-architecture Docker image builds. The workflow runs parallel build jobs for AMD64 and ARM64 architectures, each building both full and slim image variants. After all builds complete, a manifest job creates multi-architecture manifests that allow Docker to automatically pull the correct image for the host platform.

### Build Orchestration Diagram

```mermaid
flowchart TB
    subgraph "Triggers"
        PushMaster["Push to master branch"]
        PushCanary["Push to canary branch"]
        Release["GitHub Release published"]
    end
    
    subgraph "GitHub Actions Workflow"
        Workflow["docker-build.yaml"]
    end
    
    subgraph "Build Jobs"
        BuildAMD64["build-amd64 job<br/>Runs on: ubuntu-latest"]
        BuildARM64["build-arm64 job<br/>Runs on: ubuntu-24.04-arm"]
    end
    
    subgraph "Build Matrix"
        FullVariant["variant: full<br/>Dockerfile: Dockerfile"]
        SlimVariant["variant: slim<br/>Dockerfile: Dockerfile.slim"]
    end
    
    subgraph "Manifest Job"
        ManifestJob["manifest job<br/>Combines arch-specific images"]
    end
    
    subgraph "DockerHub Registry"
        Registry["itzcrazykns1337/vane<br/>Docker Hub repository"]
    end
    
    PushMaster --> Workflow
    PushCanary --> Workflow
    Release --> Workflow
    
    Workflow --> BuildAMD64
    Workflow --> BuildARM64
    
    BuildAMD64 --> FullVariant
    BuildAMD64 --> SlimVariant
    BuildARM64 --> FullVariant
    BuildARM64 --> SlimVariant
    
    FullVariant --> ManifestJob
    SlimVariant --> ManifestJob
    
    ManifestJob --> Registry
    
    BuildAMD64 -.pushes.-> Registry
    BuildARM64 -.pushes.-> Registry
```

**Sources:** [.github/workflows/docker-build.yaml:1-217]()

---

## Workflow Triggers

The pipeline responds to three distinct trigger events, each producing differently-tagged images:

| Trigger Event | Condition | Image Tags Produced | Use Case |
|---------------|-----------|---------------------|----------|
| **Push to master** | `github.ref == 'refs/heads/master'` | `latest`, `main`, `full-latest`, `slim-latest` | Stable development builds |
| **Push to canary** | `github.ref == 'refs/heads/canary'` | `canary`, `full-canary`, `slim-canary` | Pre-release testing |
| **GitHub Release** | `github.event_name == 'release'` | `{version}`, `full-{version}`, `slim-{version}` | Production releases |

**Sources:** [.github/workflows/docker-build.yaml:3-9](), [.github/workflows/docker-build.yaml:36-78]()

The workflow is triggered by the following conditions defined in [.github/workflows/docker-build.yaml:3-9]():
- Pushes to `master` or `canary` branches.
- Publication of a GitHub release.

Version extraction for releases occurs at [.github/workflows/docker-build.yaml:36-39]() using the `GITHUB_REF` environment variable to parse the release tag into `RELEASE_VERSION`.

---

## Build Jobs Architecture

### AMD64 Build Job

The AMD64 build job executes on `ubuntu-latest` runners and processes both image variants through a matrix strategy defined at [.github/workflows/docker-build.yaml:14-20](). 

```mermaid
flowchart LR
    subgraph "build-amd64 Job"
        Checkout["actions/checkout@v3<br/>Clone repository"]
        Buildx["docker/setup-buildx-action@v2<br/>Configure buildx"]
        Login["docker/login-action@v2<br/>Authenticate to DockerHub"]
        Extract["Extract RELEASE_VERSION<br/>from GITHUB_REF"]
        Build["docker buildx build<br/>Platform: linux/amd64"]
    end
    
    subgraph "Environment"
        Secrets["GitHub Secrets<br/>DOCKER_USERNAME<br/>DOCKER_PASSWORD"]
    end
    
    subgraph "Outputs"
        AMD64Image["itzcrazykns1337/vane<br/>Architecture: amd64<br/>Tags: variant-specific"]
    end
    
    Checkout --> Buildx
    Buildx --> Login
    Secrets --> Login
    Login --> Extract
    Extract --> Build
    Build --> AMD64Image
```

**Sources:** [.github/workflows/docker-build.yaml:12-79]()

Build cache optimization is achieved through:
- `--cache-from=type=registry`: Pulls existing images as cache source [.github/workflows/docker-build.yaml:47]().
- `--cache-to=type=inline`: Stores cache layers within the image [.github/workflows/docker-build.yaml:48]().
- `--provenance false`: Disables provenance attestations to reduce image size [.github/workflows/docker-build.yaml:49]().

### ARM64 Build Job

The ARM64 build job mirrors the AMD64 job structure but executes on `ubuntu-24.04-arm` runners [.github/workflows/docker-build.yaml:81]() for native ARM64 compilation. This approach avoids QEMU emulation overhead and significantly reduces build times for ARM64 images.

The build process targets the `linux/arm64` platform [.github/workflows/docker-build.yaml:114]().

---

## Image Variants

Vane produces two distinct Docker image variants, each serving different deployment scenarios:

### Full Variant
- **Dockerfile:** `Dockerfile` [.github/workflows/docker-build.yaml:18]()
- **Image Tags:** `latest`, `full-latest`, `{version}`, `full-{version}`
- **Contents:** Bundles the Vane Next.js application with a local SearXNG instance.
- **Entrypoint:** Uses `entrypoint.sh` which starts both SearXNG and the Vane `node server.js` process [entrypoint.sh:6-32]().

### Slim Variant
- **Dockerfile:** `Dockerfile.slim` [.github/workflows/docker-build.yaml:20]()
- **Image Tags:** `slim-latest`, `slim-{version}`
- **Contents:** Contains only the Vane Next.js application. The `Dockerfile.slim` [Dockerfile.slim:1-38]() uses a multi-stage build process, starting with a `node:24.5.0-slim` base image for building, installing Python and SQLite, and then copying only the necessary build artifacts to a smaller runtime image. Playwright dependencies are installed at [Dockerfile.slim:33-34]().
- **Requirement:** Requires an external `SEARXNG_API_URL` environment variable [README.md:98]().

**Sources:** [Dockerfile.slim:1-38]()

---

## Manifest Creation Process

After architecture-specific builds complete, the `manifest` job creates multi-architecture manifests that enable transparent platform detection:

```mermaid
flowchart TB
    subgraph "Prerequisites"
        AMD64Done["build-amd64 job<br/>Status: complete"]
        ARM64Done["build-arm64 job<br/>Status: complete"]
    end
    
    subgraph "Manifest Job Steps"
        LoginM["Login to DockerHub"]
        ExtractM["Extract version if release"]
        CreateManifest["Create manifest<br/>docker manifest create"]
        AmendAMD64["Amend AMD64 image<br/>--amend variant-amd64"]
        AmendARM64["Amend ARM64 image<br/>--amend variant-arm64"]
        PushManifest["Push manifest<br/>docker manifest push"]
    end
    
    subgraph "Output Tags"
        VariantTag["variant-latest / variant-canary<br/>variant-version"]
        MainTag["latest / canary / version<br/>Only for full variant"]
    end
    
    AMD64Done --> LoginM
    ARM64Done --> LoginM
    LoginM --> ExtractM
    ExtractM --> CreateManifest
    CreateManifest --> AmendAMD64
    CreateManifest --> AmendARM64
    AmendAMD64 --> PushManifest
    AmendARM64 --> PushManifest
    PushManifest --> VariantTag
    PushManifest --> MainTag
```

**Sources:** [.github/workflows/docker-build.yaml:148-217]()

The manifest job depends on successful completion of both build jobs via the `needs` declaration [.github/workflows/docker-build.yaml:149](). It processes both variants through a matrix [.github/workflows/docker-build.yaml:151-153]().

### Special Tagging for Full Variant
The full variant receives additional convenience tags without the `full-` prefix:
- **Master:** `latest`, `main` [.github/workflows/docker-build.yaml:176-184]()
- **Canary:** `canary` [.github/workflows/docker-build.yaml:197-200]()
- **Release:** `${RELEASE_VERSION}` [.github/workflows/docker-build.yaml:213-216]()

---

## Deployment Artifacts

### DockerHub Repository
All images are published to `itzcrazykns1337/vane` [README.md:6](). The repository contains multi-architecture manifests, allowing users to run a single command regardless of hardware:

```bash
docker run -d -p 3000:3000 -v vane-data:/home/vane/data --name vane itzcrazykns1337/vane:latest
```

### Docker Compose Integration
The default `docker-compose.yaml` references the latest full image:
[docker-compose.yaml:3-4]()
```yaml
image: itzcrazykns1337/vane:latest
```

### Data Persistence
The pipeline ensures that images expect data at `/home/vane/data`. The `drizzle.config.ts` and `src/lib/db/index.ts` use this path for the SQLite database:
- [drizzle.config.ts:8]()
- [src/lib/db/index.ts:7-10]()

**Sources:** [docker-compose.yaml:1-14](), [.github/workflows/docker-build.yaml:1-217](), [README.md:85-91]()

---

## Issue Templates

Vane utilizes GitHub Issue Templates to streamline bug reporting and feature requests. These templates guide users in providing necessary information, ensuring that issues are well-documented and actionable.

### Available Templates

-   **Bug Report**: Located at [.github/ISSUE_TEMPLATE/bug_report.md:1-27](), this template prompts users for a clear description of the bug, steps to reproduce, expected behavior, screenshots, and additional context.
-   **Feature Request**: Located at [.github/ISSUE_TEMPLATE/feature_request.md:1-19](), this template encourages users to describe the problem their feature request addresses, the proposed solution, considered alternatives, and any additional context.
-   **Custom Issue Template**: A generic template at [.github/ISSUE_TEMPLATE/custom.md:1-7]() for other types of issues not covered by the specific bug or feature request templates.

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:1-27](), [.github/ISSUE_TEMPLATE/feature_request.md:1-19](), [.github/ISSUE_TEMPLATE/custom.md:1-7]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/agents/search/classifier.ts](src/lib/agents/search/classifier.ts)
- [src/lib/agents/search/researcher/actions/registry.ts](src/lib/agents/search/researcher/actions/registry.ts)
- [src/lib/agents/search/researcher/index.ts](src/lib/agents/search/researcher/index.ts)
- [src/lib/agents/search/types.ts](src/lib/agents/search/types.ts)
- [src/lib/config/index.ts](src/lib/config/index.ts)
- [src/lib/config/types.ts](src/lib/config/types.ts)
- [src/lib/models/providers/ollama/ollamaEmbedding.ts](src/lib/models/providers/ollama/ollamaEmbedding.ts)
- [src/lib/models/providers/openai/openaiEmbedding.ts](src/lib/models/providers/openai/openaiEmbedding.ts)
- [src/lib/models/registry.ts](src/lib/models/registry.ts)
- [src/lib/models/types.ts](src/lib/models/types.ts)
- [src/lib/session.ts](src/lib/session.ts)
- [src/lib/types.ts](src/lib/types.ts)
- [src/lib/uploads/store.ts](src/lib/uploads/store.ts)
- [src/lib/utils/formatHistory.ts](src/lib/utils/formatHistory.ts)
- [src/lib/utils/hash.ts](src/lib/utils/hash.ts)

</details>



This glossary defines technical terms, architectural patterns, and domain-specific jargon used within the Vane codebase. It serves as a reference for onboarding engineers to bridge the gap between conceptual features and their concrete implementations.

## Core Architectural Terms

### Session
A **Session** is a server-side transient object that manages the lifecycle of a single user request-response cycle. It acts as an event bus and state container for streaming data back to the client.
*   **Implementation**: Managed by the `SessionManager` class [src/lib/session.ts:11-25](). It uses an `EventEmitter` to broadcast updates.
*   **Data Flow**: The `POST /api/chat` route creates a session and subscribes to its events (`data`, `end`, `error`) to stream SSE (Server-Sent Events) to the frontend.
*   **Key Function**: `SessionManager.createSession()` [src/lib/session.ts:35-39]() and `session.emitBlock()` [src/lib/session.ts:50-56]().

### Block
A **Block** is the atomic unit of data in a Vane response. Instead of a single text stream, Vane sends structured blocks that the frontend renders as specific UI components (e.g., a search step, a widget, or a markdown text segment).
*   **Types**: Defined in the `Block` union type, including `text`, `source`, `suggestion`, `widget`, and `research`.
*   **Implementation**: [src/lib/types.ts:118-123]().
*   **Updates**: Blocks can be updated incrementally using JSON Patches (RFC6902) via the `updateBlock` event [src/lib/session.ts:61-74]().

### Search Agent
The high-level orchestrator that manages the flow from a user query to a final answer. It coordinates the **Classifier**, **Researcher**, **WidgetExecutor**, and **Writer**.
*   **Implementation**: `SearchAgent` class [src/lib/agents/search/index.ts:13-192]().
*   **Process**:
    1.  `classify()`: Determines if search is needed and which widgets to trigger.
    2.  `research()`: (Optional) Iteratively searches the web or files.
    3.  `WidgetExecutor`: Runs parallel tasks like weather or stock lookups.
    4.  `Writer`: Generates the final response using collected context.

### Researcher
An agentic loop that uses LLM tool-calling to perform multi-step information gathering.
*   **Implementation**: `Researcher` class [src/lib/agents/search/researcher/index.ts:9-221]().
*   **Iteration**: Controlled by `maxIteration` based on the `mode` (speed, balanced, or quality) [src/lib/agents/search/researcher/index.ts:15-20]().

Sources: [src/lib/session.ts](), [src/lib/types.ts](), [src/lib/agents/search/index.ts](), [src/lib/agents/search/researcher/index.ts]()

---

## Agent Logic & Pipeline Diagram

The following diagram maps the natural language pipeline phases to the specific classes and functions in the code.

### Pipeline: Query to Response
```mermaid
graph TD
    UserQuery["User Query (POST /api/chat)"] --> Route["POST Route (src/app/api/chat/route.ts)"]
    Route --> Session["SessionManager (src/lib/session.ts)"]
    Route --> Agent["SearchAgent.searchAsync (src/lib/agents/search/index.ts)"]
    
    subgraph "Orchestration Layer"
        Agent --> Classifier["classify (src/lib/agents/search/classifier.ts)"]
        Agent --> Researcher["Researcher.research (src/lib/agents/search/researcher/index.ts)"]
        Agent --> Widgets["WidgetExecutor (src/lib/agents/search/widgets/index.ts)"]
    end
    
    subgraph "Execution Layer"
        Researcher --> ActionReg["ActionRegistry (src/lib/agents/search/researcher/actions/registry.ts)"]
        ActionReg --> SearchAction["SearchAction (Web/Academic/Social)"]
        Widgets --> Weather["WeatherWidget (src/lib/agents/search/widgets/weather.ts)"]
    end
    
    Researcher --> Context["Context Assembly"]
    Widgets --> Context
    
    Context --> Writer["Writer Prompt (src/lib/prompts/search/writer.ts)"]
    Writer --> LLM["BaseLLM.streamText (src/lib/models/base/llm.ts)"]
    LLM --> SessionEmit["session.emitBlock"]
```
Sources: [src/lib/agents/search/index.ts](), [src/app/api/chat/route.ts](), [src/lib/agents/search/researcher/index.ts]()

---

## Model Abstraction Terms

### BaseLLM
An abstract class that defines a unified interface for all Large Language Model providers (Ollama, OpenAI, etc.). It ensures the rest of the system can call `generateText` or `streamObject` regardless of the underlying API.
*   **Implementation**: `BaseLLM` [src/lib/models/base/llm.ts]().
*   **Subclasses**: `OllamaLLM` [src/lib/models/providers/ollama/ollamaLLM.ts](), `OpenAILLM` [src/lib/models/providers/openai/openaiLLM.ts]().

### Model Registry
A central system that loads and instantiates model providers based on configuration.
*   **Implementation**: `ModelRegistry` [src/lib/models/registry.ts:8-14]().
*   **Usage**: Called in the API route to resolve `chatModel` and `embeddingModel` from request IDs [src/app/api/chat/route.ts:128-136]().

Sources: [src/lib/models/base/llm.ts](), [src/lib/models/providers/ollama/ollamaLLM.ts](), [src/lib/models/providers/openai/openaiLLM.ts](), [src/lib/models/registry.ts](), [src/app/api/chat/route.ts]()

---

## Data & State Terms

### Optimization Mode
A user-selectable setting that dictates the depth of research and the computational cost of a query.
*   **Options**: `speed`, `balanced`, `quality`.
*   **Impact**: Directly influences `maxIteration` in the Researcher [src/lib/agents/search/researcher/index.ts:15-20]() and the system prompts used by the Writer [src/lib/prompts/search/writer.ts]().

### JSON Repair
A utility used to handle malformed JSON strings returned by LLMs, especially when using models that do not strictly support "JSON Mode".
*   **Implementation**: Uses `@toolsycc/json-repair` in `OllamaLLM.generateObject` [src/lib/models/providers/ollama/ollamaLLM.ts:213-215]().

### ConfigManager
The central class responsible for managing Vane's configuration, including preferences, personalization, model providers, and search settings. It handles loading, saving, and migrating the `config.json` file, and also initializes settings from environment variables.
*   **Implementation**: `ConfigManager` class [src/lib/config/index.ts:7-117]().
*   **Initialization**: The `initialize()` method [src/lib/config/index.ts:123-126]() calls `initializeConfig()` [src/lib/config/index.ts:135-167]() to load from `config.json` and `initializeFromEnv()` [src/lib/config/index.ts:175-238]() to apply environment variables.
*   **Model Provider Configuration**: It dynamically loads UI configuration for model providers and integrates them into the overall configuration [src/lib/config/index.ts:177-225]().

Sources: [src/lib/agents/search/researcher/index.ts](), [src/lib/models/providers/ollama/ollamaLLM.ts](), [src/lib/config/index.ts]()

---

## Code Entity Mapping

This diagram bridges the conceptual "Features" to their "Code Entities" (files and classes).

### System Component Mapping
```mermaid
graph LR
    subgraph "Natural Language Concept"
        Search["Web Search"]
        LocalAI["Local AI Support"]
        Storage["History & Persistence"]
        Config["System Settings"]
        FileUpload["File Upload & Search"]
    end

    subgraph "Code Entity Space"
        Search --> SearxNG["searchSearxng (src/lib/utils/searxng.ts)"]
        LocalAI --> Ollama["OllamaLLM (src/lib/models/providers/ollama/ollamaLLM.ts)"]
        Storage --> Drizzle["Schema (src/lib/db/schema.ts)"]
        Config --> ConfigMgr["ConfigManager (src/lib/config/index.ts)"]
        FileUpload --> UploadStore["UploadStore (src/lib/uploads/store.ts)"]
    end

    SearxNG -.-> ActionReg["ActionRegistry"]
    Ollama -.-> BaseLLM["BaseLLM"]
    UploadStore -.-> BaseEmbedding["BaseEmbedding"]
```
Sources: [src/lib/config/index.ts](), [src/lib/models/providers/ollama/ollamaLLM.ts](), [src/lib/db/schema.ts](), [src/lib/uploads/store.ts]()

---

## Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events used for streaming blocks to the client. | [src/app/api/chat/route.ts:242]() |
| **ToolCall** | An LLM-generated request to execute a specific function/action. | [src/lib/models/types.ts:46-50]() |
| **Chunk** | A piece of retrieved content with associated metadata (URL, title). | [src/lib/types.ts:34-37]() |
| **Reasoning Preamble** | A specialized tool call (`__reasoning_preamble`) used by the Researcher to "think" before acting. | [src/lib/agents/search/researcher/index.ts:90-102]() |
| **Slim Image** | A Docker variant that excludes the bundled SearXNG instance. | [README.md:95-99]() |
| **ClassifierOutput** | The result of the classification phase, indicating which search sources and widgets should be enabled. | [src/lib/agents/search/types.ts:52-63]() |
| **ResearchAction** | An interface defining a callable tool for the Researcher, including its schema, description, and execution logic. | [src/lib/agents/search/types.ts:102-123]() |
| **ActionRegistry** | A static class that manages the registration and execution of `ResearchAction` instances. | [src/lib/agents/search/researcher/actions/registry.ts:11-15]() |
| **ConfigModelProvider** | A type representing a configured model provider, including its ID, name, type, and specific configuration. | [src/lib/config/types.ts:53-61]() |
| **UIConfigField** | A type defining the structure for UI elements used to configure Vane settings, such as text inputs, selects, or switches. | [src/lib/config/types.ts:46-51]() |
| **UploadStore** | A class responsible for managing and querying embeddings of uploaded files. It stores file chunks and performs similarity searches. | [src/lib/uploads/store.ts:19-23]() |

Sources: [src/lib/types.ts](), [src/lib/agents/search/researcher/index.ts](), [README.md](), [src/lib/agents/search/types.ts](), [src/lib/agents/search/researcher/actions/registry.ts](), [src/lib/config/types.ts](), [src/lib/uploads/store.ts]()