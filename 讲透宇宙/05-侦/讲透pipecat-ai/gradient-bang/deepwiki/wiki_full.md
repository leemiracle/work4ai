# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [client/app/package.json](client/app/package.json)
- [client/package.json](client/package.json)
- [client/pnpm-lock.yaml](client/pnpm-lock.yaml)
- [client/starfield/package.json](client/starfield/package.json)
- [deployment/supabase/functions/_shared/version.ts](deployment/supabase/functions/_shared/version.ts)
- [pyproject.toml](pyproject.toml)
- [src/gradientbang/__init__.py](src/gradientbang/__init__.py)
- [src/gradientbang/pipecat_server/bot.py](src/gradientbang/pipecat_server/bot.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides a high-level overview of Gradient Bang: its purpose, architecture, major subsystems, and technology stack. It is intended for developers who want to understand the overall system design before diving into specific components.

For detailed information about specific subsystems, see:
- Getting started with local development: **Getting Started**
- Detailed architecture patterns: **Architecture Overview**
- Backend implementation: **Backend (Game Server)**
- AI agent system: **AI Agent System**
- Frontend implementation: **Frontend (Web Client)**

---

## What is Gradient Bang?

Gradient Bang is an **AI-driven multiplayer space trading game** where players explore a procedurally-generated universe, trade commodities, engage in combat, and form corporations. The game is designed with AI agents as first-class citizens—both as autonomous NPCs and as the primary interface for human players through voice interaction.

Key characteristics:
- **Voice-first gameplay**: Players interact primarily through natural language via a voice bot powered by LLMs, Deepgram STT, and Cartesia TTS [README.md:5-10]().
- **Autonomous task execution**: Players can delegate multi-step tasks to AI agents that execute independently [CHANGELOG.md:23-24]().
- **Real-time multiplayer**: Event-driven architecture enables concurrent players and AI agents in a shared universe [README.md:5-7]().
- **Procedurally generated universe**: Large-scale universe generation with ports, warp lanes, and dynamic economy [README.md:79-88]().

**Sources:** [README.md:1-10](), [README.md:79-88](), [CHANGELOG.md:23-25]()

---

## System Architecture

Gradient Bang follows a **three-tier architecture** with clear separation between presentation (client), application logic (backend), and AI capabilities (agents).

### High-Level System Diagram

```mermaid
graph TB
    subgraph "Client_Layer"
        WebClient["@gradient-bang/app"]
        GameStore["Zustand_State_Store"]
        SectorMapFX["SectorMapFX_Canvas_Renderer"]
    end
    
    subgraph "Real-Time_Transport"
        PipecatClient["Pipecat_Client_JS"]
    end
    
    subgraph "AI_Agent_Layer"
        MainBot["bot.py_Runner"]
        VoiceTaskManager["VoiceTaskManager"]
        TaskAgent["TaskAgent"]
        EventRelay["EventRelay"]
    end
    
    subgraph "Backend_Layer"
        EdgeFunctions["Supabase_Edge_Functions"]
        PostgreSQL[("PostgreSQL_Database")]
    end
    
    WebClient --> GameStore
    WebClient <-->|"RTVI_Events_/_Audio"| PipecatClient
    PipecatClient <-->|"WebRTC_/_WebSocket"| MainBot
    
    MainBot --> VoiceTaskManager
    VoiceTaskManager --> TaskAgent
    EventRelay --> VoiceTaskManager
    
    VoiceTaskManager -->|"HTTP_RPC"| EdgeFunctions
    TaskAgent -->|"HTTP_RPC_/_Direct_SQL"| EdgeFunctions
    WebClient -->|"HTTP_RPC"| EdgeFunctions
    
    EdgeFunctions <-->|"SQL"| PostgreSQL
    EventRelay -.->|"Poll_Events"| PostgreSQL
```

**Sources:** [README.md:32-40](), [client/app/package.json:14-55](), [src/gradientbang/pipecat_server/bot.py:36-102]()

---

## Communication Patterns

The system uses **dual communication channels** for different data types:

### Communication Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "React_Web_Client"
    participant Pipecat as "Pipecat_Client_JS"
    participant Bot as "bot.py_(Python)"
    participant Edge as "Supabase_Edge_Functions"
    participant DB as "PostgreSQL"
    
    Note over Client,Pipecat: Voice + Control Channel
    Client->>Pipecat: Audio + RTVI Messages
    Pipecat->>Bot: STT -> LLM
    
    Note over Bot,Edge: Game Action (RPC)
    Bot->>Edge: POST /functions/v1/move
    Edge->>DB: UPDATE characters...
    Edge->>DB: INSERT INTO events...
    Edge-->>Bot: 200 OK
    
    Note over Client,Edge: State Sync (Polling)
    Client->>Edge: GET /functions/v1/events_since
    Edge->>DB: SELECT from events_recipients
    Edge-->>Client: New Events (JSON)
    Client->>Client: Update Zustand Store
```

**Key patterns:**

1. **RPC-style Actions**: Direct HTTP POST to edge functions for game actions like `move`, `trade`, and `combat_action` [README.md:142-144]().
2. **Event Polling**: Clients and agents poll for updates. The bot uses an `EventRelay` to track and distribute incoming game events [CHANGELOG.md:23-25]().
3. **Local Pooler Mode**: For low latency, agents can bypass edge functions and run logic directly against Postgres via a connection string defined in `LOCAL_API_POSTGRES_URL` [README.md:142-144]().
4. **RTVI Protocol**: Used for bidirectional messaging and control frames between the React client and the Pipecat bot [src/gradientbang/pipecat_server/bot.py:52-55]().

**Sources:** [README.md:142-144](), [src/gradientbang/pipecat_server/bot.py:27-102](), [CHANGELOG.md:23-30]()

---

## Core Subsystems

### 1. Web Client (React)

The client provides the game interface and handles real-time state updates.

**Key components:**
- **App**: The main entry point using React 19 and Vite [client/app/package.json:45-69]().
- **Zustand Store**: Manages client-side state across multiple slices [client/app/package.json:55]().
- **SectorMapFX**: A canvas-based renderer for the hex-grid sector map [CHANGELOG.md:29-30]().
- **@gradient-bang/starfield**: A standalone Three.js package for high-performance background rendering [client/starfield/package.json:2-38]().

**Sources:** [client/app/package.json:14-55](), [client/starfield/package.json:30-41](), [CHANGELOG.md:28-30]()

### 2. Backend (Supabase & Edge Functions)

The backend handles game logic, state persistence, and event distribution.

**Key components:**
- **Edge Functions**: TypeScript functions deployed to Supabase that implement the game's RPC API [README.md:36-37]().
- **Database Schema**: PostgreSQL tables including `characters`, `ship_instances`, `universe_structure`, `events`, and `corporations` [CHANGELOG.md:13-18]().
- **Universe Generation**: The `universe-bang` script generates the procedural world data [pyproject.toml:46]().
- **Combat Resolution**: A cron system ensures combat rounds resolve automatically [README.md:73-77]().

**Sources:** [README.md:36-37](), [README.md:73-88](), [pyproject.toml:46](), [CHANGELOG.md:13-22]()

### 3. AI Agent System (Pipecat)

The AI layer enables voice interaction and autonomous task execution using the Pipecat framework.

**Key components:**
- **bot.py**: The main entry point for the voice bot, configuring STT (Deepgram), TTS (Cartesia), and LLM services [src/gradientbang/pipecat_server/bot.py:58-76]().
- **VoiceTaskManager**: Manages the interaction between the user's voice and the game world [CHANGELOG.md:23-25]().
- **TaskAgent**: Executes autonomous, multi-step game tasks [CHANGELOG.md:23-24]().
- **Inference Gate**: Manages LLM context and tool execution flow [src/gradientbang/pipecat_server/bot.py:89-93]().
- **NPC Runner**: A standalone script (`npc-run`) for running autonomous agents without a voice pipeline [pyproject.toml:43]().

**Sources:** [src/gradientbang/pipecat_server/bot.py:1-102](), [pyproject.toml:24-31](), [pyproject.toml:43](), [CHANGELOG.md:23-25]()

---

## Technology Stack

### Frontend
| Layer | Technology | Purpose |
|-------|-----------|---------|
| Framework | React 19 + Vite | UI framework and build system [client/app/package.json:45-69]() |
| State | Zustand | Client-side state management [client/app/package.json:55]() |
| Rendering | Three.js + R3F | 3D starfield background [client/starfield/package.json:33-38]() |
| Real-time | Pipecat Client JS | WebRTC/WebSocket transport [client/app/package.json:17-20]() |

### Backend
| Layer | Technology | Purpose |
|-------|-----------|---------|
| Platform | Supabase | Auth, Database, and Edge Functions [README.md:36-37]() |
| Database | PostgreSQL | Relational data persistence [README.md:36-37]() |
| Logic | TypeScript | Edge Function implementation [deployment/supabase/functions/_shared/version.ts:1]() |

### AI Agents
| Layer | Technology | Purpose |
|-------|-----------|---------|
| Framework | Pipecat AI | Real-time agentic pipelines [pyproject.toml:25]() |
| Language | Python 3.12+ | Core agent logic [pyproject.toml:6]() |
| STT | Deepgram | Speech-to-text transcription [src/gradientbang/pipecat_server/bot.py:59]() |
| TTS | Cartesia | Text-to-speech synthesis [src/gradientbang/pipecat_server/bot.py:58]() |
| LLM | Multiple Providers | Google Gemini, OpenAI, Anthropic [src/gradientbang/pipecat_server/bot.py:71-76]() |

**Sources:** [client/app/package.json:1-80](), [client/starfield/package.json:1-55](), [pyproject.toml:1-100](), [README.md:32-48]()

---

## Development Model

Gradient Bang uses a **monorepo structure** managed by `pnpm` for the frontend and `uv` for the Python backend.

```mermaid
graph LR
    subgraph "Frontend_Workspace_(pnpm)"
        App["@gradient-bang/app"]
        Starfield["@gradient-bang/starfield"]
    end
    
    subgraph "Python_Workspace_(uv)"
        Bot["gradientbang.pipecat_server"]
        Scripts["gradientbang.scripts"]
        NPCs["gradientbang.npc"]
    end
    
    subgraph "Backend_Deployment"
        Functions["Supabase_Functions"]
    end
    
    App --> Starfield
    Bot --> Functions
    Scripts --> Functions
```

**Key tools:**
- **pnpm**: Manages the React client workspace [client/package.json:6]().
- **uv**: Manages Python dependencies and script execution [pyproject.toml:71-78]().
- **Turbo**: Orchestrates build tasks across the monorepo [client/package.json:39]().
- **Claude Code**: Provides automation skills defined in `.claude/skills/` for common tasks like releases [README.md:11-21](), [.claude/skills/release/SKILL.md:1-86]().

**Sources:** [client/package.json:1-56](), [pyproject.toml:1-100](), [README.md:11-21](), [.claude/skills/release/SKILL.md:1-86]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [client/README.md](client/README.md)
- [client/app/env.example](client/app/env.example)
- [client/app/package.json](client/app/package.json)
- [client/app/src/components/primitives/DropdownMenu.tsx](client/app/src/components/primitives/DropdownMenu.tsx)
- [client/app/src/components/views/ViewContainer.tsx](client/app/src/components/views/ViewContainer.tsx)
- [client/app/src/main.tsx](client/app/src/main.tsx)
- [client/app/vite.config.ts](client/app/vite.config.ts)
- [client/package.json](client/package.json)
- [client/pnpm-lock.yaml](client/pnpm-lock.yaml)
- [client/starfield/package.json](client/starfield/package.json)
- [env.bot.example](env.bot.example)
- [src/gradientbang/utils/llm_factory.py](src/gradientbang/utils/llm_factory.py)
- [src/gradientbang/utils/openai_responses_llm.py](src/gradientbang/utils/openai_responses_llm.py)
- [tests/unit/test_llm_factory_minimax.py](tests/unit/test_llm_factory_minimax.py)

</details>



**Purpose**: This page provides step-by-step instructions for setting up the Gradient Bang development environment on your local machine, from installing prerequisites through running all components (Supabase backend, AI agents, web client) together for the first time.

**Scope**: Covers local development setup only. For production deployment, see [Deployment](#8.5). For architecture overview, see [Architecture Overview](#3). For detailed testing procedures, see [Testing Infrastructure](#8.3).

---

## Overview

Gradient Bang uses a three-tier architecture that requires multiple services to run concurrently. The typical development workflow involves:

1. Starting the Supabase stack (PostgreSQL + Edge Functions)
2. Generating and loading universe data
3. Running the Pipecat bot server (optional, for voice interaction)
4. Starting the web client (React + Vite)

The following diagram shows the complete local setup flow:

**Diagram: Local Development Setup Sequence**

```mermaid
flowchart TD
    Start["Developer Machine"]
    
    subgraph Prerequisites["Prerequisites Installation"]
        Docker["Docker Desktop<br/>Running"]
        Node["Node.js 18+<br/>pnpm"]
        UV["uv<br/>Python Package Manager"]
        SupabaseCLI["Supabase CLI<br/>(via npx)"]
    end
    
    subgraph BackendSetup["Backend Setup (deployment/)"]
        SupabaseStart["npx supabase start<br/>--workdir deployment/"]
        EnvFile[".env.supabase<br/>API Keys + DB URL"]
        CombatCron["scripts/supabase-reset-with-cron.sh<br/>Auto-resolve combat"]
    end
    
    subgraph WorldGen["World Generation (src/gradientbang/scripts/)"]
        UniverseBang["uv run universe-bang 5000 1234<br/>Generate world-data/universe.json"]
        LoadUniverse["uv run -m gradientbang.scripts.load_universe_to_supabase<br/>--from-json world-data/"]
    end
    
    subgraph CharCreate["Character Creation"]
        EdgeFuncs["npx supabase functions serve<br/>--workdir deployment"]
        CreateUser["curl POST /functions/v1/register<br/>or Supabase Studio"]
        CreateChar["curl POST /functions/v1/user_character_create<br/>or Web Client"]
    end
    
    subgraph AgentSetup["AI Agent Setup (src/gradientbang/pipecat_server/)"]
        BotEnv[".env.bot<br/>API Keys: Deepgram, Cartesia, LLM"]
        BotRun["uv run bot"]
    end
    
    subgraph ClientSetup["Web Client Setup (client/app/)"]
        PnpmInstall["pnpm i"]
        ClientEnv["client/app/.env.local<br/>VITE_SERVER_URL"]
        ViteDev["pnpm run dev"]
    end
    
    Start --> Prerequisites
    Prerequisites --> BackendSetup
    
    SupabaseStart --> EnvFile
    EnvFile --> CombatCron
    CombatCron --> WorldGen
    
    UniverseBang --> LoadUniverse
    LoadUniverse --> CharCreate
    
    EdgeFuncs --> CreateUser
    CreateUser --> CreateChar
    CharCreate --> AgentSetup
    CharCreate --> ClientSetup
    
    BotEnv --> BotRun
    PnpmInstall --> ClientEnv
    ClientEnv --> ViteDev
    
    BotRun --> Ready["Ready to Play"]
    ViteDev --> Ready
```

**Sources**: [CLAUDE.md:34-42](), [client/README.md:18-31]()

---

## Prerequisites

The following tools and accounts are required before starting local development:

| Tool | Purpose | Installation |
|------|---------|--------------|
| **uv** | Python package and project manager | [CLAUDE.md:41-41]() |
| **Node.js 18+** | JavaScript runtime for client and edge functions | [client/package.json:53-54]() |
| **pnpm** | Package manager for client monorepo | [client/package.json:6-6]() |
| **Docker** | Required for local Supabase stack | [CLAUDE.md:36-37]() |
| **Supabase CLI** | Local development stack management | [CLAUDE.md:47-47]() |

**Note**: Docker must be running before executing any Supabase commands.

**Sources**: [CLAUDE.md:34-51](), [client/package.json:53-56](), [client/README.md:13-28]()

---

## Local Backend Setup

### 1. Start Supabase Stack

The Supabase stack includes PostgreSQL database, Auth, and the Edge Runtime.

```bash
npx supabase start --workdir deployment/
```

This command starts the PostgreSQL container and the Edge Runtime. Locally, edge functions are served from the `deployment/supabase/functions/` directory [CLAUDE.md:17-17]().

**Sources**: [CLAUDE.md:36-37](), [CLAUDE.md:47-47]()

---

### 2. Running Edge Functions

Edge functions provide the RPC API for game actions. Start the local server to listen for requests:

```bash
npx supabase functions serve --workdir deployment --no-verify-jwt --env-file .env.supabase
```

**Sources**: [CLAUDE.md:38-39](), [CLAUDE.md:48-48]()

---

## Running AI Agents

The Pipecat bot handles voice interaction and autonomous task execution. It uses `bot.py` as the entry point [CLAUDE.md:15-15]().

### 1. Configure Bot Environment

Copy `env.bot.example` to `.env.bot` and fill in your API keys for LLM providers (OpenAI, Anthropic, or Google) and voice services (Deepgram, Cartesia).

| Provider Variable | Description |
|-------------------|-------------|
| `VOICE_LLM_PROVIDER` | Provider for voice pipeline (e.g., `openai`, `google`) [src/gradientbang/utils/llm_factory.py:8-8]() |
| `TASK_LLM_PROVIDER` | Provider for autonomous task agents [src/gradientbang/utils/llm_factory.py:14-14]() |
| `LOCAL_API_POSTGRES_URL` | Optional: Connect bot directly to DB to bypass HTTP overhead [env.bot.example:15-15]() |

**Sources**: [env.bot.example:1-42](), [src/gradientbang/utils/llm_factory.py:1-29]()

### 2. Start Bot Server

```bash
# Set environment and run the bot process
set -a && source .env.supabase && set +a && uv run bot --host 0.0.0.0
```

**Sources**: [CLAUDE.md:40-41](), [CLAUDE.md:49-49]()

---

## Running the Web Client

The client is a React application located in the `client/` directory, managed as a monorepo workspace containing `@gradient-bang/app` and `@gradient-bang/starfield` [client/README.md:1-11]().

```bash
cd client/
pnpm i
pnpm run dev
```

### Configuration
You can customize the client by creating a `.env` in `client/app/`.

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_SERVER_URL` | `http://localhost:54321/functions/v1` | Supabase edge functions URL [client/app/env.example:3-3]() |
| `VITE_BOT_URL` | `http://localhost:7860` | Dev-only override to talk to local bot directly [client/app/env.example:5-5]() |
| `VITE_PIPECAT_TRANSPORT` | `smallwebrtc` | WebRTC transport type [client/app/env.example:4-4]() |

**Sources**: [client/app/package.json:7-13](), [client/README.md:18-28](), [client/app/env.example:1-8]()

---

## Detailed Guides

For more specific details on each component, refer to the child pages:

- **[Installation & Prerequisites](#2.1)**: Deep dive into tool versions and environment variables.
- **[Running the Backend](#2.2)**: Starting the Supabase stack, edge functions, and game server locally.
- **[Running the Frontend](#2.3)**: Starting the web client, Ladle storybook, and connecting to the backend.
- **[Running the AI Bots](#2.4)**: Starting voice bots and task agents locally for testing.

**Sources**: [CLAUDE.md:5-32](), [client/README.md:72-83]()

---

# Page: Installation & Prerequisites

# Installation & Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [client/app/package.json](client/app/package.json)
- [client/package.json](client/package.json)
- [client/pnpm-lock.yaml](client/pnpm-lock.yaml)
- [client/starfield/package.json](client/starfield/package.json)
- [deployment/supabase/config.toml](deployment/supabase/config.toml)
- [env.bot.example](env.bot.example)
- [src/gradientbang/scripts/character_lookup.py](src/gradientbang/scripts/character_lookup.py)
- [src/gradientbang/scripts/load_universe_to_supabase.py](src/gradientbang/scripts/load_universe_to_supabase.py)
- [src/gradientbang/utils/llm_factory.py](src/gradientbang/utils/llm_factory.py)
- [src/gradientbang/utils/openai_responses_llm.py](src/gradientbang/utils/openai_responses_llm.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/unit/test_llm_factory_minimax.py](tests/unit/test_llm_factory_minimax.py)

</details>



This page covers the tools, accounts, and initial setup steps required to run Gradient Bang locally. It focuses on installing dependencies and configuring your development environment before starting any services.

For instructions on starting the backend services, see **2.2 Running the Backend**. For frontend setup, see **2.3 Running the Frontend**. For AI bot configuration, see **2.4 Running the AI Bots**.

---

## Purpose and Scope

This document provides a complete inventory of required tools and external accounts needed to develop and run Gradient Bang locally. It covers:

- **System requirements** for running the full stack (backend, frontend, AI agents).
- **Package managers** and build tools for Python and Node.js environments.
- **External service accounts** (Supabase, LLM providers).
- **Environment file structure** and configuration patterns.
- **Initial setup verification** steps.

---

## System Requirements Overview

Gradient Bang is a **monorepo** with three distinct runtime environments that must be configured independently:

| Environment | Primary Language | Package Manager | Purpose |
|------------|------------------|-----------------|---------|
| **Backend** (Supabase Edge Functions) | TypeScript/Deno | N/A (Deno runtime) | Game server, database migrations, edge functions [CLAUDE.md:7-17]() |
| **Backend** (Python Services) | Python 3.12+ | `uv` | Universe generation, AI agents, integration tests [CLAUDE.md:8-55]() |
| **Frontend** (Web Client) | TypeScript | `pnpm` | React application, Vite build system, Ladle storybook [client/package.json:6-55]() |

**Diagram: Development Environment Architecture**

```mermaid
graph TB
    Dev["Developer Machine"]
    
    subgraph "Required_Tools"
        Docker["Docker Desktop<br/>(Supabase stack)"]
        UV["uv (Python 3.12+)<br/>(Python package manager)"]
        PNPM["pnpm 10+<br/>(Node.js package manager)"]
        Node["Node.js 18+<br/>(Runtime for Supabase CLI)"]
    end
    
    subgraph "Local_Services"
        SupabaseLocal["Supabase Docker Stack<br/>(gb-world-server)"]
        EdgeFuncs["Edge Functions<br/>(Deno runtime)"]
        BotServer["Pipecat Bot Server<br/>(Python uvicorn)"]
        WebClient["Vite Dev Server<br/>(@gradient-bang/app)"]
    end
    
    subgraph "External_Dependencies"
        SupabaseCloud["Supabase Cloud<br/>(Production deployment)"]
        APIs["LLM APIs<br/>(Gemini, Deepgram, Cartesia)"]
    end
    
    Dev --> Docker
    Dev --> UV
    Dev --> PNPM
    Dev --> Node
    
    Docker --> SupabaseLocal
    Node --> EdgeFuncs
    UV --> BotServer
    PNPM --> WebClient
    
    SupabaseLocal -.->|Deploy| SupabaseCloud
    BotServer --> APIs
    
    EdgeFuncs --> SupabaseLocal
    WebClient --> EdgeFuncs
    BotServer --> EdgeFuncs
```
**Sources:** [CLAUDE.md:5-10](), [client/package.json:53-56](), [deployment/supabase/config.toml:5](), [client/package.json:6]()

---

## Required Tools

### 1. Docker Desktop

**Purpose:** Runs the local Supabase stack (PostgreSQL 17 database, PostgREST API, Auth, Studio).

**Installation:**
- **macOS/Windows:** Download from [docker.com](https://www.docker.com/products/docker-desktop)
- **Linux:** Install via package manager (e.g., `apt install docker.io`)

**Usage in Gradient Bang:**
- Runs PostgreSQL 17 with game schema [deployment/supabase/config.toml:31-38]()
- Hosts local Supabase Studio on port 54323 [deployment/supabase/config.toml:79-82]()

**Sources:** [deployment/supabase/config.toml:31-82](), [CLAUDE.md:36-37]()

---

### 2. uv (Python Package Manager)

**Purpose:** Fast Python package installer and virtual environment manager. It manages the `gradientbang` package and its CLI scripts.

**Installation:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Usage in Gradient Bang:**
- Installs dependencies for the bot and world generation scripts [CLAUDE.md:41-49]()
- Runs the `bot` and universe management tools [src/gradientbang/scripts/load_universe_to_supabase.py:1-20]()

**Key Commands:**
```bash
uv run bot --host 0.0.0.0                               # Start the Pipecat bot server
uv run scripts/load_universe_to_supabase.py --from-json # Seed the DB
```

**Sources:** [CLAUDE.md:41-49](), [src/gradientbang/scripts/load_universe_to_supabase.py:1-20]()

---

### 3. pnpm (Node.js Package Manager)

**Purpose:** Manages the frontend monorepo workspaces and coordinates builds.

**Installation:**
```bash
npm install -g pnpm@10.14.0
```

**Usage in Gradient Bang:**
- Manages workspaces: `@gradient-bang/app` [client/app/package.json:2]() and `@gradient-bang/starfield` [client/starfield/package.json:2]()
- Orchestrates dev tasks via Turbo [client/package.json:14-22]()

**Sources:** [client/package.json:2-6](), [client/app/package.json:2](), [client/starfield/package.json:2]()

---

## External Service Accounts & API Keys

The bot requires several API keys to function, configured in `env.bot`.

| Service | Purpose | Config Variable |
|---------|---------|-----------------|
| **OpenAI** | LLM for voice/tasks | `OPENAI_API_KEY` [env.bot.example:5]() |
| **Anthropic** | LLM (Alternative) | `ANTHROPIC_API_KEY` [env.bot.example:3]() |
| **Google** | LLM (Alternative) | `GOOGLE_API_KEY` [env.bot.example:4]() |
| **Deepgram** | Speech-to-Text | `DEEPGRAM_API_KEY` [env.bot.example:1]() |
| **Cartesia** | Text-to-Speech | `CARTESIA_API_KEY` [env.bot.example:2]() |

**Sources:** [env.bot.example:1-6](), [src/gradientbang/utils/llm_factory.py:122-153]()

---

## Environment File Structure

Gradient Bang uses separate environment files for different runtime contexts.

**Diagram: Environment Variable Resolution**

```mermaid
graph LR
    subgraph "Files"
        EnvBot[".env.bot"]
        EnvSupabase[".env.supabase"]
    end
    
    subgraph "Python_Runtime"
        LLMFac["llm_factory.py"]
        BotPy["bot.py"]
    end
    
    subgraph "Deno_Runtime"
        EdgeFuncs["Supabase Edge Functions"]
    end

    EnvBot -->|Provider Keys| LLMFac
    EnvBot -->|Bot Settings| BotPy
    EnvSupabase -->|DB Credentials| BotPy
    EnvSupabase -->|API Tokens| EdgeFuncs
```
**Sources:** [env.bot.example:1-55](), [src/gradientbang/utils/llm_factory.py:7-29](), [CLAUDE.md:38-41]()

### Key Configuration Variables

- **LLM Selection**: `VOICE_LLM_PROVIDER` and `TASK_LLM_PROVIDER` default to `google` but can be set to `openai`, `anthropic`, or `minimax` [src/gradientbang/utils/llm_factory.py:7-17](), [env.bot.example:32-35]().
- **Database Access**: `LOCAL_API_POSTGRES_URL` can be set to a Supabase pooler string to bypass Edge Function overhead for the bot [env.bot.example:15]().
- **Context Management**: `CONTEXT_SUMMARIZATION_MESSAGE_LIMIT` controls when the AI agent auto-summarizes history [env.bot.example:55]().

---

## Initial Setup Walkthrough

### 1. Supabase Initialization
Start the local stack. This creates the PostgreSQL instance and runs migrations.
```bash
npx supabase start --workdir deployment/
```
**Sources:** [CLAUDE.md:37](), [deployment/supabase/config.toml:1-5]()

### 2. Universe Data Loading
Generate or provide a `universe.json`, then use the loader script to populate the database tables like `universe_structure`, `ports`, and `sector_contents`.
```bash
uv run scripts/load_universe_to_supabase.py --from-json world-data/
```
The `UniverseLoader` class handles batch inserts into the Supabase client [src/gradientbang/scripts/load_universe_to_supabase.py:37-47]().

### 3. Frontend Dependency Sync
Install dependencies for the React app and the 3D starfield engine.
```bash
cd client/
pnpm install
```
**Sources:** [client/package.json:1-56]()

### 4. Integration Test Verification
To verify the environment is set up correctly, run the integration test suite. This script spins up an isolated Supabase instance on port `54421` to avoid polluting your dev DB [CLAUDE.md:58-59](), [tests/conftest.py:20-30]().
```bash
bash scripts/run-integration-tests.sh
```
**Sources:** [CLAUDE.md:54-59](), [tests/conftest.py:1-40]()

---

## Verification Checklist

- [ ] **Docker**: `docker ps` shows `supabase_db_gb-world-server` and other stack components.
- [ ] **Python**: `uv run pytest -m unit` passes.
- [ ] **Node**: `pnpm -r exec node --version` returns `>=18.0.0`.
- [ ] **Database**: Accessing `http://127.0.0.1:54323` (Supabase Studio) shows tables like `characters` and `universe_structure` populated [deployment/supabase/config.toml:82](), [src/gradientbang/scripts/load_universe_to_supabase.py:5-10]().
- [ ] **API Keys**: `.env.bot` is populated with at least one LLM provider key and STT/TTS keys [env.bot.example:1-6]().

**Sources:** [CLAUDE.md:34-59](), [deployment/supabase/config.toml:79-82](), [env.bot.example:1-6]()

---

# Page: Running the Backend

# Running the Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/config.toml](deployment/supabase/config.toml)
- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/functions/server.ts](deployment/supabase/functions/server.ts)
- [deployment/supabase/functions/start/index.ts](deployment/supabase/functions/start/index.ts)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)
- [src/gradientbang/scripts/character_lookup.py](src/gradientbang/scripts/character_lookup.py)
- [src/gradientbang/scripts/load_universe_to_supabase.py](src/gradientbang/scripts/load_universe_to_supabase.py)
- [src/gradientbang/utils/local_api_server.py](src/gradientbang/utils/local_api_server.py)
- [tests/conftest.py](tests/conftest.py)

</details>



This page covers starting the local Supabase backend stack, generating universe data, configuring combat resolution, and running edge functions. For deploying to production, see [Deployment](#8.5). For frontend setup, see [Running the Frontend](#2.3).

---

## Backend Architecture Overview

The Gradient Bang backend runs on Supabase, providing both database and serverless edge functions. In local development, all services run in Docker containers.

```mermaid
graph TB
    subgraph "Local Development Stack"
        Docker["Docker Desktop<br/>(Required)"]
        
        subgraph "Supabase Services"
            Kong["Kong Gateway<br/>:54321<br/>API Router"]
            PostgREST["PostgREST<br/>:54322<br/>REST API"]
            Postgres["PostgreSQL<br/>:54322<br/>Game Database"]
            Studio["Supabase Studio<br/>:54323<br/>Admin UI"]
            Inbucket["Inbucket<br/>:54324<br/>Email Testing"]
            EdgeRuntime["Edge Runtime<br/>Deno Functions"]
        end
        
        subgraph "Game Data"
            WorldData["world-data/<br/>universe.json"]
            Migrations["deployment/supabase/<br/>migrations/"]
        end
        
        subgraph "Python Scripts"
            UniverseBang["universe-bang<br/>Generate Sectors"]
            LoadScript["load_universe_to_supabase<br/>Populate Database"]
        end
    end
    
    Docker --> Kong
    Kong --> PostgREST
    Kong --> EdgeRuntime
    PostgREST --> Postgres
    
    UniverseBang --> WorldData
    WorldData --> LoadScript
    LoadScript --> Postgres
    Migrations --> Postgres
    
    EdgeRuntime --> Postgres
```

**Key Components:**
- **Kong Gateway** (`:54321`): Routes all API requests to PostgREST or edge functions [deployment/supabase/config.toml:14-14]().
- **PostgreSQL** (`:54322`): Stores characters, ships, universe structure, events [deployment/supabase/config.toml:33-33]().
- **Edge Runtime**: Executes TypeScript/Deno edge functions for game logic.
- **Supabase Studio** (`:54323`): Web UI for database inspection and user management [deployment/supabase/config.toml:82-82]().

Sources: [deployment/supabase/config.toml:11-104]()

---

## Starting Supabase Locally

### Prerequisites Check

Ensure Docker is running as it is required for the local Supabase stack.

### Start the Supabase Stack

```bash
npx supabase start --workdir deployment/
```

This command downloads and runs various Docker images. It also applies all SQL migrations found in the `deployment/` directory [deployment/supabase/config.toml:57-57]().

### Create Environment Configuration

Generate `.env.supabase` with API keys and connection strings to configure the local stack:

```bash
tok=$(openssl rand -hex 32)
npx supabase status -o env --workdir deployment | awk -F= -v tok="$tok" '
  $1=="API_URL"           {v=$2; gsub(/"/,"",v); print "SUPABASE_URL=" v}
  $1=="ANON_KEY"          {v=$2; gsub(/"/,"",v); print "SUPABASE_ANON_KEY=" v}
  $1=="SERVICE_ROLE_KEY"  {v=$2; gsub(/"/,"",v); print "SUPABASE_SERVICE_ROLE_KEY=" v}
  END {
    print "POSTGRES_POOLER_URL=postgresql://postgres:postgres@db:5432/postgres"
    print "EDGE_API_TOKEN=" tok
  }
'  > .env.supabase
```

This creates a file with:
- `SUPABASE_URL`: Base URL for API requests [deployment/supabase/config.toml:84-84]().
- `SUPABASE_ANON_KEY`: Public key for client authentication.
- `SUPABASE_SERVICE_ROLE_KEY`: Admin key for edge functions.
- `POSTGRES_POOLER_URL`: Internal Docker connection string [deployment/supabase/config.toml:43-43]().
- `EDGE_API_TOKEN`: Custom authentication token used by `validateApiToken` [deployment/supabase/functions/move/index.ts:76-78]().

### Access Points

| Service | URL | Purpose |
|---------|-----|---------|
| Kong Gateway | `http://127.0.0.1:54321` | API endpoint for functions and PostgREST [deployment/supabase/config.toml:14-14]() |
| Supabase Studio | `http://127.0.0.1:54323` | Database browser, auth management, logs [deployment/supabase/config.toml:82-82]() |
| Inbucket | `http://127.0.0.1:54324` | Email capture for auth flows [deployment/supabase/config.toml:93-93]() |
| PostgreSQL | `postgresql://postgres:postgres@127.0.0.1:54322/postgres` | Direct DB access [deployment/supabase/config.toml:33-33]() |

---

## Setting Up Combat Resolution

Combat rounds must be auto-resolved by a cron job. In local development, the `scripts/setup-local-combat-tick.sql` script is used to seed the `app_runtime_config` table with the local `supabase_url` and `edge_api_token` [deployment/supabase/config.toml:7-9]().

---

## Generating Universe Data

### Create Universe Structure

Generate a universe with a random seed using the `universe-bang` command. This populates the `world-data/` directory with `universe.json`.

### Load Universe to Database

The `UniverseLoader` class in `load_universe_to_supabase.py` handles populating the PostgreSQL schema [src/gradientbang/scripts/load_universe_to_supabase.py:37-40]().

```bash
# Load .env.supabase to env
set -a && source .env.supabase && set +a

uv run -m gradientbang.scripts.load_universe_to_supabase --from-json world-data/
```

This script performs the following:
1. **Validation**: Checks `universe.json` structure [src/gradientbang/scripts/load_universe_to_supabase.py:57-72]().
2. **Truncation**: Clears existing game tables using `CASCADE` to handle foreign key dependencies [src/gradientbang/scripts/load_universe_to_supabase.py:127-149]().
3. **Data Conversion**: Maps port codes (S/B/N) and stocks from JSON to database format [src/gradientbang/scripts/load_universe_to_supabase.py:92-120]().

Sources: [src/gradientbang/scripts/load_universe_to_supabase.py:21-120]()

---

## Running Edge Functions

Edge functions provide the game API. They can be served using the Supabase CLI or a unified Deno server for better performance.

### Standard Serve (Supabase CLI)

```bash
npx supabase functions serve --workdir deployment --no-verify-jwt --env-file .env.supabase
```

### Unified Local API Server

For lower latency during development, the project includes a `LocalApiServer` class [src/gradientbang/utils/local_api_server.py:48-52]() that runs a unified Deno HTTP server defined in `server.ts` [deployment/supabase/functions/server.ts:2-14]().

```mermaid
graph LR
    subgraph "Local API Runner [LocalApiServer]"
        Runner["LocalApiServer.py"]
        DenoProcess["Deno Subprocess<br/>server.ts"]
    end
    
    subgraph "Function Discovery"
        Discover["Deno.readDirSync"]
        Patch["Monkey-patch<br/>Deno.serve"]
        Import["Dynamic Import<br/>index.ts"]
    end

    Runner --> DenoProcess
    DenoProcess --> Discover
    Discover --> Patch
    Patch --> Import
```

The unified server discovers all edge functions in `deployment/supabase/functions/` [deployment/supabase/functions/server.ts:16-31]() and captures their handlers by monkey-patching `Deno.serve` [deployment/supabase/functions/server.ts:46-62](). This allows all 50+ functions to be served from a single Deno process on port `54380` [deployment/supabase/functions/server.ts:93-95]().

Sources: [src/gradientbang/utils/local_api_server.py:48-102](), [deployment/supabase/functions/server.ts:1-148]()

---

## Troubleshooting

### Port Conflicts
- **Kong Gateway**: `54321` [deployment/supabase/config.toml:14-14]()
- **PostgreSQL**: `54322` [deployment/supabase/config.toml:33-33]()
- **Unified API**: `54380` [src/gradientbang/utils/local_api_server.py:12-12]()

### Character Lookup
If you need to find a specific character's ID or corporation affiliation for testing, use the `character_lookup.py` script.

### Integration Testing
Integration tests require a running Supabase instance. The `tests/conftest.py` fixture expects `SUPABASE_URL` to point to port `54421` (the test instance port) [tests/conftest.py:20-30]().

Sources: [tests/conftest.py:1-40](), [deployment/supabase/config.toml:11-104]()

---

# Page: Running the Frontend

# Running the Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/README.md](client/README.md)
- [client/app/env.example](client/app/env.example)
- [client/app/package.json](client/app/package.json)
- [client/app/src/assets/images/splash-1.png](client/app/src/assets/images/splash-1.png)
- [client/app/src/components/CharacterSelect.tsx](client/app/src/components/CharacterSelect.tsx)
- [client/app/src/components/dialogs/BaseDialog.tsx](client/app/src/components/dialogs/BaseDialog.tsx)
- [client/app/src/components/dialogs/CharacterSelect.tsx](client/app/src/components/dialogs/CharacterSelect.tsx)
- [client/app/src/components/dialogs/IntroTutorial.tsx](client/app/src/components/dialogs/IntroTutorial.tsx)
- [client/app/src/components/dialogs/Leaderboard.tsx](client/app/src/components/dialogs/Leaderboard.tsx)
- [client/app/src/components/primitives/AlertDialog.tsx](client/app/src/components/primitives/AlertDialog.tsx)
- [client/app/src/components/primitives/DropdownMenu.tsx](client/app/src/components/primitives/DropdownMenu.tsx)
- [client/app/src/components/primitives/Input.tsx](client/app/src/components/primitives/Input.tsx)
- [client/app/src/components/svg/InfoIconMD.tsx](client/app/src/components/svg/InfoIconMD.tsx)
- [client/app/src/components/views/JoinStatus.tsx](client/app/src/components/views/JoinStatus.tsx)
- [client/app/src/components/views/Title.tsx](client/app/src/components/views/Title.tsx)
- [client/app/src/components/views/ViewContainer.tsx](client/app/src/components/views/ViewContainer.tsx)
- [client/app/src/main.tsx](client/app/src/main.tsx)
- [client/app/src/stories/dialogs.stories.tsx](client/app/src/stories/dialogs.stories.tsx)
- [client/app/vite.config.ts](client/app/vite.config.ts)
- [client/package.json](client/package.json)
- [client/pnpm-lock.yaml](client/pnpm-lock.yaml)
- [client/starfield/package.json](client/starfield/package.json)

</details>



This guide covers starting the Gradient Bang web client in development mode, including both the main application and the component development environment (Ladle storybook). For backend setup, see [Running the Backend](). For AI bot setup, see [Running the AI Bots](). For installation prerequisites, see [Installation & Prerequisites]().

---

## Overview

The frontend consists of two main packages managed as a pnpm workspace:
- **`@gradient-bang/app`**: Main React application (Vite + React 19) [[client/app/package.json:2-9]()]
- **`@gradient-bang/starfield`**: Three.js-based starfield background package [[client/starfield/package.json:2-5]()]

The development workflow supports three modes:
1. **Full application mode**: Run the complete game UI connected to backend.
2. **Component storybook mode**: Develop and test components in isolation using Ladle.
3. **Combined mode**: Run both simultaneously for parallel development.

---

## Development Server Modes

### Full Application Development

The primary development command starts the Vite dev server for the main application:

```bash
# From workspace root
pnpm dev

# Or explicitly target the app
pnpm run dev --filter=@gradient-bang/app
```

This command executes `vite --host` in the app directory [[client/app/package.json:8]()] via Turbo [[client/package.json:14]()]. The application initializes by selecting a WebRTC transport (defaulting to `smallwebrtc`) and configuring the Pipecat bot endpoint based on environment variables or query parameters [[client/app/src/main.tsx:42-82]()].

**Sources:** [client/package.json:14](), [client/app/package.json:8](), [client/app/src/main.tsx:42-82]()

---

### Component Development with Ladle

Ladle provides an isolated environment for developing and testing individual components:

```bash
# From workspace root
pnpm dev:stories

# Or from app directory
cd client/app
pnpm stories
```

This starts Ladle on `http://localhost:61000` using the `ladle serve` command [[client/app/package.json:10]()].

**Key Ladle Features:**
- **Isolated component testing**: Test components like `BaseDialog` or `CharacterSelect` without full application context [[client/app/src/components/dialogs/BaseDialog.tsx:61](), [client/app/src/components/dialogs/CharacterSelect.tsx:8]()].
- **Live controls**: Adjust component props using the Leva controls panel [[client/app/package.json:66]()].
- **Mock data generation**: Uses `@faker-js/faker` for realistic test data [[client/app/package.json:58]()].

**Sources:** [client/app/package.json:10](), [client/app/package.json:58-66](), [client/app/src/components/dialogs/BaseDialog.tsx:61]()

---

### Combined Development Mode

Run both the main app and storybook simultaneously:

```bash
pnpm dev:all
```

This executes `turbo run dev stories` to start both servers in parallel using Turbo's task orchestration [[client/package.json:15]()].

**Sources:** [client/package.json:15]()

---

## Startup Process Flow

The startup process initializes the React 19 environment, checks for cached assets via `checkAssetsAreCached`, and sets up the rendering pipeline [[client/app/src/components/views/ViewContainer.tsx:20-29]()].

### System Entity Mapping: Startup to UI
The following diagram maps high-level startup concepts to specific code entities and components.

```mermaid
graph TB
    subgraph "Entry & Config"
        ["main.tsx"]
        ["VitePWA"]
        ["useGameStore"]
    end
    
    subgraph "View Orchestration"
        ["ViewContainer"]
        ["Title View"]
        ["Preload View"]
        ["Game View"]
    end
    
    subgraph "Modals & Dialogs"
        ["BaseDialog"]
        ["CharacterSelectDialog"]
        ["IntroTutorial"]
    end

    ["main.tsx"] -- "renders" --> ["ViewContainer"]
    ["ViewContainer"] -- "checks" --> ["checkAssetsAreCached()"]
    ["ViewContainer"] -- "state: preload" --> ["Preload View"]
    ["ViewContainer"] -- "state: title" --> ["Title View"]
    ["Title View"] -- "triggers" --> ["CharacterSelectDialog"]
    ["CharacterSelectDialog"] -- "uses" --> ["BaseDialog"]
    ["CharacterSelectDialog"] -- "calls" --> ["handleCharacterSelect"]
    ["handleCharacterSelect"] -- "sets" --> ["useGameStore.setCharacterId"]
    ["ViewContainer"] -- "state: game" --> ["Game View"]
```

**Sources:** [client/app/src/main.tsx:145](), [client/app/src/components/views/ViewContainer.tsx:20-90](), [client/app/src/components/views/Title.tsx:83-96](), [client/app/src/components/dialogs/CharacterSelect.tsx:21]()

---

## Connection Architecture

The frontend connects to the backend via Supabase Edge Functions for game logic and Pipecat for AI voice interactions.

### Code Entity Communication Map
This diagram associates communication patterns with the specific classes and environment variables used in the code.

```mermaid
graph LR
    subgraph "Client Logic"
        ["PipecatClient"]
        ["PipecatClientProvider"]
        ["GameProvider"]
    end
    
    subgraph "Transports"
        ["SmallWebRTCTransport"]
        ["DailyTransport"]
    end
    
    subgraph "Endpoints"
        ["VITE_SERVER_URL<br/>(Edge Functions)"]
        ["VITE_BOT_URL<br/>(Local Bot Override)"]
    end
    
    ["PipecatClientProvider"] -- "wraps" --> ["GameProvider"]
    ["PipecatClient"] -- "uses" --> ["SmallWebRTCTransport"]
    ["PipecatClient"] -- "uses" --> ["DailyTransport"]
    ["SmallWebRTCTransport"] -- "fetches offer from" --> ["offerUrlTemplate"]
    ["offerUrlTemplate"] -- "resolves via" --> ["VITE_BOT_URL"]
    ["GameProvider"] -- "calls login via" --> ["VITE_SERVER_URL"]
```

**Sources:** [client/app/src/main.tsx:74-107](), [client/app/src/components/views/Title.tsx:54-62](), [client/app/src/main.tsx:134-138]()

---

## Build and PWA Configuration

### Production Build
Production builds execute:
1. TypeScript type checking (`tsc --noEmit`) [[client/app/package.json:9]()]
2. Vite bundling with optimizations.
3. PWA manifest generation and asset caching [[client/app/vite.config.ts:48-129]()].

### Asset Caching Strategy
The application is configured as a Progressive Web App (PWA) using `vite-plugin-pwa` [[client/app/vite.config.ts:5]()]. It uses a `CacheFirst` strategy for heavy assets:

| Asset Type | Pattern | Cache Name | Expiration |
|------------|---------|------------|------------|
| JavaScript | `/\.js$/i` | `gb-js` | 30 Days / 50 Entries |
| Images | `/\.(?:png|jpg|jpeg|svg)$/i` | `gb-images` | 30 Days / 100 Entries |
| Audio | `/\.(?:wav|mp3)$/i` | `gb-audio` | 30 Days / 50 Entries |
| Video | `/\.(?:mp4)$/i` | `gb-video` | 30 Days / 10 Entries |

**Sources:** [client/app/vite.config.ts:66-99]()

---

## Environment Variables

Configure these in `client/app/.env`. All are optional for local development [[client/app/env.example:1]()].

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_SERVER_URL` | `http://localhost:54321/functions/v1` | Supabase edge functions base URL [[client/app/src/main.tsx:68]()] |
| `VITE_PIPECAT_TRANSPORT` | `smallwebrtc` | WebRTC transport choice [[client/app/src/main.tsx:43]()] |
| `VITE_BOT_URL` | Unset | **Dev-only**. Bypasses Supabase `/start` shim to talk to a local bot directly [[client/app/src/main.tsx:54-57]()] |
| `VITE_MAINTENANCE_MODE` | `0` | If set to `1`, displays a maintenance screen [[client/app/src/main.tsx:21-22]()] |

**Sources:** [client/app/env.example:1-8](), [client/app/src/main.tsx:21-70]()

---

## Troubleshooting

### Firefox Compatibility
Firefox is explicitly checked for in `main.tsx`. It is not recommended due to WebRTC compatibility issues; users are shown a warning dialog [[client/app/src/main.tsx:19-175]()].

### Local Bot Connection
If the client cannot connect to the voice bot, verify `VITE_BOT_URL`. In development, if this is set, the client attempts to fetch the WebRTC offer from `${VITE_BOT_URL}/sessions/:sessionId/api/offer` instead of the Supabase edge function [[client/app/src/main.tsx:74-75]()].

### Maintenance Mode
If the app shows a black screen with "Maintenance Mode", check if `VITE_MAINTENANCE_MODE` is set in your `.env` file [[client/app/src/main.tsx:147-167]()].

**Sources:** [client/app/src/main.tsx:19-175](), [client/app/src/main.tsx:74-75](), [client/app/src/main.tsx:147-167]()

---

# Page: Running the AI Bots

# Running the AI Bots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [.claude/skills/migrate/SKILL.md](.claude/skills/migrate/SKILL.md)
- [.dockerignore](.dockerignore)
- [.github/workflows/deploy-bot.yml](.github/workflows/deploy-bot.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [deployment/Dockerfile.bot](deployment/Dockerfile.bot)
- [deployment/pcc-deploy.example.toml](deployment/pcc-deploy.example.toml)
- [deployment/supabase/functions/tests/quest_rewards_test.ts](deployment/supabase/functions/tests/quest_rewards_test.ts)
- [env.bot.example](env.bot.example)
- [pyproject.toml](pyproject.toml)
- [src/gradientbang/pipecat_server/bot.py](src/gradientbang/pipecat_server/bot.py)
- [src/gradientbang/utils/llm_factory.py](src/gradientbang/utils/llm_factory.py)
- [src/gradientbang/utils/openai_responses_llm.py](src/gradientbang/utils/openai_responses_llm.py)
- [src/gradientbang/utils/weave_tracing.py](src/gradientbang/utils/weave_tracing.py)
- [tests/unit/test_llm_factory_minimax.py](tests/unit/test_llm_factory_minimax.py)
- [uv.lock](uv.lock)

</details>



This guide covers starting the AI agent processes locally for development and testing. Gradient Bang features a multi-agent system where a **Voice Agent** provides a conversational interface for the player, while **Task Agents** handle autonomous execution for both player and corporation ships.

---

## Overview of AI Bot Components

The AI system is built on [Pipecat](https://pipecat.ai), a framework for real-time conversational AI. The bot process orchestrates several specialized agents that communicate over an internal `AgentBus` [src/gradientbang/pipecat_server/bot.py:228-280]().

**Key Code Entities:**

| Component | Role | File Path |
|-----------|------|-----------|
| **MainAgent** | Owns the primary Pipecat pipeline (STT/TTS) and transport. | [src/gradientbang/pipecat_server/bot.py:228-280]() |
| **VoiceAgent** | Handles player conversation, request tracking, and task steering. | [src/gradientbang/pipecat_server/subagents/voice_agent.py:78-137]() |
| **TaskAgent** | Autonomous agent that executes multi-step plans using game tools. | [src/gradientbang/pipecat_server/subagents/task_agent.py:45-98]() |
| **EventRelay** | Subscribes to Supabase events and routes them to agents. | [src/gradientbang/pipecat_server/subagents/event_relay.py:12-25]() |
| **UIAgent** | Parallel branch for autonomous UI control (client-side assistance). | [src/gradientbang/pipecat_server/subagents/ui_agent.py:64-100]() |
| **LocalApiServer** | Runs Supabase edge functions locally inside the bot process to reduce latency. | [src/gradientbang/utils/local_api_server.py:15-40]() |

### AI System Architecture

This diagram bridges the "Natural Language Space" (user voice) to the "Code Entity Space" (pipeline processors and agent classes).

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserVoice["User Audio Input"]
        BotVoice["Bot Audio Output"]
    end

    subgraph "Code Entity Space: bot.py Pipeline"
        Transport["DailyTransport / SmallWebRTCTransport"]
        STT["DeepgramSTTService"]
        TTS["CartesiaTTSService"]
        BusBridge["BusBridgeProcessor"]
        MainAgent["MainAgent (BaseAgent)"]
    end

    subgraph "Code Entity Space: Agent Subsystem"
        VoiceAgent["VoiceAgent (LLMAgent)"]
        TaskAgent["TaskAgent (LLMAgent)"]
        EventRelay["EventRelay"]
        AgentBus["AgentBus"]
    end

    UserVoice --> Transport
    Transport --> STT
    STT --> MainAgent
    MainAgent --> BusBridge
    BusBridge <--> AgentBus
    AgentBus <--> VoiceAgent
    AgentBus <--> TaskAgent
    EventRelay -- "Game Events" --> AgentBus
    VoiceAgent --> TTS
    TTS --> Transport
    Transport --> BotVoice
```

**Sources:** [src/gradientbang/pipecat_server/bot.py:228-350](), [CLAUDE.md:20-32](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:78-137]()

---

## Prerequisites & Configuration

### Required API Keys
The bots require several external services. Configure these in `.env.bot` [env.bot.example:1-30]().

| Variable | Service | Purpose |
|----------|---------|---------|
| `DEEPGRAM_API_KEY` | Deepgram | Speech-to-Text (STT) [src/gradientbang/pipecat_server/bot.py:59-59]() |
| `CARTESIA_API_KEY` | Cartesia | Text-to-Speech (TTS) [src/gradientbang/pipecat_server/bot.py:58-58]() |
| `ANTHROPIC_API_KEY` | Anthropic | LLM (Claude) [src/gradientbang/utils/llm_factory.py:122-154]() |
| `GOOGLE_API_KEY` | Google | LLM (Gemini) [src/gradientbang/utils/llm_factory.py:122-154]() |
| `OPENAI_API_KEY` | OpenAI | LLM (GPT-4o) [src/gradientbang/utils/llm_factory.py:122-154]() |

### Local API Mode (Performance)
By default, the bot calls Supabase Edge Functions over HTTP. You can eliminate network latency (500ms+) by setting `LOCAL_API_POSTGRES_URL` in `.env.bot` to a Supabase session pooler connection string [README.md:142-145]().

When this is set, the bot uses `LocalApiServer` to run the equivalent function logic locally against Postgres directly, bypassing the edge function network hop [src/gradientbang/pipecat_server/bot.py:179-191]().

**Sources:** [env.bot.example:1-15](), [README.md:142-145](), [src/gradientbang/pipecat_server/bot.py:179-191]()

---

## Running the Voice Bot

The Voice Bot is the primary entry point for player interaction. It manages the conversational state and dispatches tasks to `TaskAgent` instances.

### 1. Setup Environment
Install Python dependencies using `uv` [README.md:121-123]():
```bash
uv sync --all-groups
```

Copy the example file and populate your keys [README.md:129-131]():
```bash
cp env.bot.example .env.bot
```

### 2. Launch the Bot
Use the `uv` runner to start the bot process [README.md:133-140]():
```bash
# Basic local dev (SmallWebRTCTransport)
uv run bot

# Daily transport (for use with Tailscale or production-like environments)
uv run bot -t daily --host 0.0.0.0
```

### Bot Initialization Flow
The `bot_startup` function in `bot.py` initializes the entire agent stack, including the `RTVIProcessor` for client communication [src/gradientbang/pipecat_server/bot.py:194-225]().

```mermaid
sequenceDiagram
    participant Runner as pipecat.runner
    participant Bot as bot.py:bot_startup
    participant Relay as event_relay.py:EventRelay
    participant Bus as bus.py:AgentBus
    participant VA as voice_agent.py:VoiceAgent

    Runner->>Bot: Start
    Bot->>Relay: Init (game_client)
    Bot->>Bus: Init AgentBus
    Bot->>VA: Init VoiceAgent(bus, relay)
    VA->>Bus: Register as Participant
    Bot->>Runner: Return PipelineTask
```

**Sources:** [src/gradientbang/pipecat_server/bot.py:194-225](), [pyproject.toml:40-40](), [README.md:133-140]()

---

## Running Task Agents (NPCs)

Autonomous `TaskAgent` instances can be run independently of the voice pipeline using the `npc-run` CLI script [pyproject.toml:43-43](). This is used for simulating NPC behavior or testing specific task logic without a voice session.

### NPC Execution
To run an autonomous agent for a specific character [pyproject.toml:43-43]():
```bash
# Syntax: uv run npc-run <character_id> "<instruction>"
uv run npc-run "char-uuid-here" "Explore nearby sectors and find a port buying Quantum Foam"
```

### LLM Factory & Thinking Mode
The `TaskAgent` is typically configured via `llm_factory.py` to use "thinking" models (e.g., models with a thinking budget) to improve reasoning for complex multi-step game plans [src/gradientbang/utils/llm_factory.py:13-17]().

| Setting | Default Value | Purpose |
|---------|---------------|---------|
| `TASK_LLM_PROVIDER` | `google` | Provider for task reasoning |
| `TASK_LLM_THINKING_BUDGET` | `4096` | Token budget for internal reasoning |
| `TASK_AGENT_TIMEOUT` | `1800` | Max lifetime in seconds before cancellation |

**Sources:** [pyproject.toml:43-43](), [src/gradientbang/utils/llm_factory.py:13-29](), [env.bot.example:34-44]()

---

## Observability with Weave

The bot supports optional tracing via Weights & Biases (W&B) Weave [src/gradientbang/utils/weave_tracing.py:1-16](). When enabled, it traces LLM calls and tool execution.

### Enabling Traces
1. Set `WANDB_API_KEY` in `.env.bot` [env.bot.example:59-59]().
2. Set `WEAVE_PROJECT` (e.g., `my-team/gradientbang`) [env.bot.example:60-60]().

The bot initializes weave early in the lifecycle to capture startup events [src/gradientbang/pipecat_server/bot.py:103-105]().

**Sources:** [src/gradientbang/utils/weave_tracing.py:1-16](), [src/gradientbang/pipecat_server/bot.py:103-105](), [env.bot.example:57-60]()

---

## Testing the AI Subsystem

### Python Integration Tests
The project includes an integration test suite that requires a running Supabase instance. Use the provided script to run these in an isolated environment [CLAUDE.md:54-59]():
```bash
bash scripts/run-integration-tests.sh
```
This script handles starting a test Supabase instance, seeding world data, and running `pytest -m integration` [CLAUDE.md:58-59]().

### Deno Edge Function Tests
Since the bot relies heavily on edge functions (either via HTTP or Local Pooler Mode), you should also verify the backend logic [CLAUDE.md:56-56]():
```bash
bash deployment/supabase/functions/tests/run_tests.sh
```

**Sources:** [CLAUDE.md:52-59](), [pyproject.toml:81-94]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/app/src/GameContext.tsx](client/app/src/GameContext.tsx)
- [client/app/src/stores/game.ts](client/app/src/stores/game.ts)
- [client/app/src/stories/panels.stories.tsx](client/app/src/stories/panels.stories.tsx)
- [client/app/src/types/actions.ts](client/app/src/types/actions.ts)
- [client/app/src/types/global.d.ts](client/app/src/types/global.d.ts)
- [client/app/src/types/messages.ts](client/app/src/types/messages.ts)
- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)
- [pyproject.toml](pyproject.toml)
- [src/gradientbang/pipecat_server/bot.py](src/gradientbang/pipecat_server/bot.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides a high-level architectural overview of Gradient Bang, describing how the major system components are organized and how they interact. The architecture follows a three-tier design with clear separation between presentation (web client), business logic (edge functions), and AI agents (voice bots and task automation).

For detailed breakdowns of individual components, see [System Components](#3.1). For specifics on how components communicate, see [Communication Patterns](#3.2). For the event-driven architecture that enables real-time multiplayer, see [Event-Driven Architecture](#3.3).

## System Layers

Gradient Bang is organized into three primary layers, each with distinct responsibilities and technology stacks:

### Client Layer (React + TypeScript)

The client layer runs in the browser and provides the user interface for human players. It is built as a monorepo using pnpm workspaces.

**Location**: [client/app/]()

**Key Components**:
- `GameProvider` ([client/app/src/GameContext.tsx:33-127]()) - Central event processing hub that handles 30+ server event types via `useRTVIClientEvent`.
- Zustand stores organized into slices: `GameSlice`, `ChatSlice`, `CombatSlice`, `HistorySlice`, `TaskSlice`, `UISlice`, `SettingsSlice` ([client/app/src/stores/game.ts:9-16]()).
- Canvas-based map renderer `SectorMapFX`.
- `@gradient-bang/starfield` package for WebGL 3D background effects ([client/app/src/GameContext.tsx:81-98]()).

**Responsibilities**:
- Render game state (sector map, ship status, cargo, combat).
- Handle user input and voice interaction via `PipecatClient` ([client/app/src/GameContext.tsx:34-63]()).
- Maintain local UI state and settings.
- Process incoming server messages ([client/app/src/GameContext.tsx:132-213]()) and update displays.
- Manage WebSocket connection to voice bot.

### Backend Layer (Supabase Edge Functions + PostgreSQL)

The backend layer implements game rules, manages persistent state, and provides RESTful endpoints for game actions. It runs on Supabase infrastructure using Deno edge functions.

**Location**: [deployment/supabase/functions/]()

**Key Components**:
- Edge function endpoints (e.g., `move` [deployment/supabase/functions/move/index.ts](), `join` [deployment/supabase/functions/join/index.ts]()).
- Shared modules for common operations:
  - `pg_queries.ts` ([deployment/supabase/functions/_shared/pg_queries.ts]()) - Direct PostgreSQL queries for performance-critical paths.
  - `events.ts` - Event emission and recipient calculation.
  - `status.ts` - Character and ship state loading.
  - `map.ts` - Map knowledge and pathfinding.

**Database Tables**:
- `characters` - Player accounts and map knowledge ([deployment/supabase/functions/_shared/pg_queries.ts:180-209]()).
- `ship_instances` - All ships (player-owned, corporation, unowned) ([deployment/supabase/functions/_shared/pg_queries.ts:211-236]()).
- `universe_structure` - Sector topology and warp connections.
- `ports` - Trading stations with dynamic stock and pricing.
- `events` / `event_recipients` - Event log and fanout table.
- `corporations` / `corporation_members` - Multi-player organizations.

**Responsibilities**:
- Validate and execute game actions.
- Enforce rate limits and authorization ([deployment/supabase/functions/_shared/pg_queries.ts:154-174]()).
- Calculate game mechanics (trading, combat, movement).
- Emit events to notify affected players.
- Store and query game state.

### AI Agent Layer (Python + Pipecat)

The AI agent layer provides voice-controlled and autonomous gameplay using LLMs. It integrates with the backend via HTTP or direct Postgres access.

**Location**: [src/gradientbang/pipecat_server/]()

**Key Components**:
- `bot.py` ([src/gradientbang/pipecat_server/bot.py]()) - Entry point for the Pipecat bot, managing the transport pipeline (STT/TTS) and subagents.
- `VoiceTaskManager` - Manages tasks for player ship + up to 3 corporation ships concurrently.
- `TaskAgent` - Autonomous task execution for multi-step plans.
- `ClientMessageHandler` ([src/gradientbang/pipecat_server/bot.py:88]()) - Handles incoming messages from the client.

**Responsibilities**:
- Convert voice input to game actions.
- Execute multi-step autonomous tasks.
- Manage up to 4 concurrent ship tasks (1 player + 3 corporation ships).
- Poll for events and correlate with pending tool calls.
- Provide natural language feedback via TTS.

Sources: [README.md:32-116](), [client/app/src/GameContext.tsx:1-127](), [deployment/supabase/functions/_shared/pg_queries.ts:1-236](), [src/gradientbang/pipecat_server/bot.py:1-101]()

---

## Technology Stack by Layer

| Layer | Runtime | Language | Key Frameworks | Database Access |
|-------|---------|----------|---------------|-----------------|
| **Client** | Browser | TypeScript | React, Zustand, Vite | None (receives state via events) |
| **Backend** | Deno (Edge Functions) | TypeScript | Deno stdlib | Direct SQL or Supabase Client |
| **AI Agents** | Python 3.12+ | Python | Pipecat, RTVI, httpx | HTTP or Direct Postgres (Local Pooler) |
| **Database** | PostgreSQL 15+ | SQL | Supabase (hosted) | - |

**Build Tools**:
- Client: pnpm (workspaces), Vite (bundler), Turbo (task orchestration) ([README.md:38]()).
- Backend: Supabase CLI for deployment ([README.md:36]()).
- AI Agents: uv (package manager), Docker (deployment) ([README.md:43-45]()).

Sources: [README.md:32-49](), [pyproject.toml:1-15](), [client/app/src/stores/game.ts:1-16]()

---

## Component Deployment Diagram

```mermaid
graph TB
    subgraph Browser["Browser (Client)"]
        App["@gradient-bang/app<br/>client/app/"]
        GameProvider["GameProvider<br/>GameContext.tsx"]
        ZustandStore["Zustand Store<br/>game.ts (7 slices)"]
    end
    
    subgraph SupabaseCloud["Supabase Backend"]
        EdgeFunctions["Edge Functions (Deno)<br/>deployment/supabase/functions/"]
        
        SharedModules["Shared Modules<br/>_shared/"]
        PgQueries["pg_queries.ts<br/>Direct SQL Access"]
        
        PostgresDB[("PostgreSQL<br/>characters<br/>ship_instances<br/>events")]
    end
    
    subgraph PipecatStack["AI Agent Runner"]
        BotServer["bot.py<br/>pipecat_server/bot.py"]
        VoiceAgent["VoiceAgent<br/>subagents/voice_agent.py"]
        TaskAgent["TaskAgent<br/>subagents/task_agent.py"]
    end
    
    App --> GameProvider
    GameProvider --> ZustandStore
    
    GameProvider <-->|"WebSocket<br/>(RTVI Protocol)"| BotServer
    GameProvider -->|"HTTP POST<br/>(Game Actions)"| EdgeFunctions
    
    EdgeFunctions --> SharedModules
    SharedModules --> PgQueries
    PgQueries <-->|"SQL"| PostgresDB
    
    BotServer --> VoiceAgent
    VoiceAgent --> TaskAgent
    
    VoiceAgent -->|"HTTP/Postgres"| EdgeFunctions
    
    style GameProvider fill:#f9f9f9
    style PostgresDB fill:#f9f9f9
```

Sources: [README.md:32-40](), [client/app/src/GameContext.tsx:33-127](), [src/gradientbang/pipecat_server/bot.py:1-101]()

---

## Database Access Patterns

Gradient Bang uses **two distinct patterns** for database access, chosen based on performance requirements:

### Pattern 1: Direct SQL via `pg_queries.ts`

Used for **latency-sensitive operations** where every millisecond counts (movement, join, combat).

**Implementation**: [deployment/supabase/functions/_shared/pg_queries.ts]()

**Characteristics**:
- Uses Deno's `postgres` client directly ([deployment/supabase/functions/_shared/pg_queries.ts:6]()).
- Hand-written SQL queries with explicit connection management.
- Connection pooling via `POSTGRES_POOLER_URL` ([README.md:67]()).

### Pattern 2: Supabase Client API

Used for **non-critical operations** where developer ergonomics and type safety are more important.

**Characteristics**:
- Uses `@supabase/supabase-js` client library.
- Automatic connection management.
- Builder pattern for queries.

### Local Pooler Mode (AI Agents)

AI agents can bypass the Edge Function HTTP layer by setting `LOCAL_API_POSTGRES_URL` in `.env.bot`. This allows the Python agent to run equivalent logic locally against Postgres directly, bypassing the edge function network hop entirely ([README.md:142-145]()).

Sources: [README.md:142-145](), [deployment/supabase/functions/_shared/pg_queries.ts:1-50]()

---

## Event-Driven State Synchronization

All state changes in Gradient Bang are communicated via **server-sent events** that flow from edge functions to clients.

### Event Delivery Modes

1.  **WebSocket (Web Client)**: Real-time push via WebRTC data channel using the RTVI protocol ([client/app/src/GameContext.tsx:132-133]()).
2.  **HTTP Polling (AI Agents)**: Agents poll for events using an `events_since` cursor pattern to ensure no events are missed.

### Event Types and State Updates

The `GameProvider` processes various `ServerMessage` types ([client/app/src/types/messages.ts:9-16]()) to keep the local `Zustand` store in sync:

| Message Type | Data Structure | Impact |
| :--- | :--- | :--- |
| `StatusMessage` | [client/app/src/types/messages.ts:93-98]() | Updates full player/ship/sector state |
| `MovementCompleteMessage` | [client/app/src/types/messages.ts:105-109]() | Updates ship position and player state |
| `TradeExecutedMessage` | [client/app/src/types/messages.ts:176-189]() | Updates credits, cargo, and port prices |
| `TaskStart/Finish` | [client/app/src/types/messages.ts:44-90]() | Updates active task tracking |

Sources: [client/app/src/GameContext.tsx:132-213](), [client/app/src/types/messages.ts:1-213](), [client/app/src/stores/game.ts:53-94]()

---

## AI Agent Integration Architecture

AI agents (voice bots and task automation) interact with the game via the same edge function APIs used by the web client, but with an **async tool call pattern**.

```mermaid
sequenceDiagram
    participant LLM as Agent (LLM)
    participant Tool as Tool Dispatcher
    participant API as Edge Functions
    participant DB as Postgres
    participant Poller as Event Poller

    LLM->>Tool: call move(sector: 100)
    Tool->>API: POST /move (request_id: "abc")
    API->>DB: UPDATE ship state
    API-->>Tool: HTTP 200 (Accepted)
    Tool-->>LLM: Action initiated...
    
    Note over API, DB: Hyperspace transit (seconds)
    
    DB->>API: Movement Complete
    API->>DB: INSERT INTO events (request_id: "abc")
    
    Poller->>API: GET /events_since
    API-->>Poller: [movement.complete event]
    Poller->>LLM: Movement confirmed (req: "abc")
```

**Key Principles**:
- **Tool Correlation**: Every tool call includes a `request_id` ([client/app/src/types/messages.ts:21]()) to match completion events back to the original prompt.
- **Event-Driven Confirmation**: The agent does not assume success upon HTTP 200; it waits for the authoritative event from the event stream.

Sources: [client/app/src/types/messages.ts:18-24](), [src/gradientbang/pipecat_server/bot.py:1-101]()

For detailed component breakdowns, continue to [System Components](#3.1).

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/app/package.json](client/app/package.json)
- [client/package.json](client/package.json)
- [client/pnpm-lock.yaml](client/pnpm-lock.yaml)
- [client/starfield/package.json](client/starfield/package.json)
- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)
- [pyproject.toml](pyproject.toml)
- [src/gradientbang/pipecat_server/bot.py](src/gradientbang/pipecat_server/bot.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides a detailed breakdown of the major subsystems that comprise Gradient Bang. It identifies the key software components, their primary responsibilities, and how they interact. For information about how these components communicate (protocols, message formats, event flows), see **3.2 Communication Patterns**. For details on the event-driven architecture that ties these components together, see **3.3 Event-Driven Architecture**.

---

## System Architecture Overview

Gradient Bang consists of five major layers, each implemented as distinct subsystems with clear boundaries and well-defined interfaces.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "Client Tier"
        WebApp["@gradient-bang/app<br/>(React 19 + Vite)"]
        StarfieldPkg["@gradient-bang/starfield<br/>(Three.js)"]
        ZustandStore["Zustand Store<br/>(7 slices)"]
    end
    
    subgraph "AI Agent Tier"
        PipecatBot["bot.py<br/>(Runner Process)"]
        VoiceTaskManager["VoiceTaskManager<br/>(Multi-Ship Controller)"]
        TaskAgent["TaskAgent<br/>(Autonomous Logic)"]
        GoogleLLM["GoogleLLMService<br/>(Gemini 2.0 Flash)"]
        DeepgramSTT["DeepgramSTTService<br/>(Speech-to-text)"]
        CartesiaTTS["CartesiaTTSService<br/>(Text-to-speech)"]
    end
    
    subgraph "Game Server Tier"
        EdgeFunctions["Supabase Edge Functions<br/>deployment/supabase/functions/"]
        PgQueries["pg_queries.ts<br/>Direct SQL Logic"]
    end
    
    subgraph "Data Tier"
        PostgreSQL[("PostgreSQL<br/>(Supabase)")]
        UniverseData["Universe Data<br/>(JSON)<br/>world-data/"]
    end
    
    subgraph "Client API Layer"
        AsyncGameClient["AsyncGameClient<br/>(Abstract Interface)"]
        SupabaseClient["SupabaseAsyncGameClient<br/>(Implementation)"]
    end
    
    WebApp -->|HTTP/REST| EdgeFunctions
    WebApp -->|WebRTC/RTVI| PipecatBot
    StarfieldPkg -.->|renders in| WebApp
    ZustandStore -.->|state for| WebApp
    
    PipecatBot -->|manages| VoiceTaskManager
    VoiceTaskManager -->|spawns| TaskAgent
    PipecatBot --> GoogleLLM
    PipecatBot --> DeepgramSTT
    PipecatBot --> CartesiaTTS
    
    VoiceTaskManager -->|uses| AsyncGameClient
    TaskAgent -->|uses| AsyncGameClient
    AsyncGameClient -->|HTTP polling| SupabaseClient
    SupabaseClient -->|REST| EdgeFunctions
    
    EdgeFunctions -->|SQL| PostgreSQL
    EdgeFunctions -->|uses| PgQueries
    
    UniverseData -.->|loaded by| PostgreSQL
```

**Sources:** [README.md:32-40](), [src/gradientbang/pipecat_server/bot.py:88-101](), [client/app/package.json:1-56]()

---

## Web Client Components

The web client is a React 19 application built with Vite and TypeScript, organized as a monorepo using `pnpm` workspaces.

### Client Package Structure

| Package | Path | Purpose | Key Technologies |
|---------|------|---------|------------------|
| `@gradient-bang/app` | `client/app/` | Main game application | React 19, Vite, Zustand, Tailwind CSS [client/app/package.json:1-56]() |
| `@gradient-bang/starfield` | `client/starfield/` | 3D background effects | Three.js, React Three Fiber [client/starfield/package.json:30-41]() |

### State Management Architecture

The client uses Zustand with specialized slices to manage application state. Each slice is responsible for a specific domain:

- **GameSlice**: Current player state, ship status, sector location, map knowledge.
- **ChatSlice**: Conversation history with AI agents.
- **CombatSlice**: Active combat encounters and round state.
- **TaskSlice**: Running tasks (local + corp ships) and task outputs.
- **UISlice**: Panel visibility and modal state.

**Sources:** [client/app/package.json:55-55](), [client/starfield/package.json:40-40]()

---

## AI Agent System Components

The AI agent system is implemented in Python using the Pipecat framework. It utilizes a hierarchical agent structure to manage voice interactions and autonomous tasks.

### Agent Component Hierarchy

```mermaid
graph TB
    BotEntry["bot.py::main<br/>(Runner)"]
    
    subgraph "Pipecat Pipeline"
        Transport["create_transport<br/>(Daily/SmallWebRTC)"]
        STTService["DeepgramSTTService"]
        RTVIProc["RTVIProcessor"]
        LLMService["create_llm_service"]
        TTSService["CartesiaTTSService"]
    end
    
    ClientHandler["ClientMessageHandler<br/>(Event Dispatcher)"]
    InferenceGate["Pre/PostLLMInferenceGate<br/>(Context Control)"]
    UIAgent["UIAgent<br/>(Visual Updates)"]
    
    BotEntry -->|configures| Transport
    BotEntry -->|wires| ClientHandler
    BotEntry -->|wraps LLM| InferenceGate
    ClientHandler -->|manages| UIAgent
```

**Sources:** [src/gradientbang/pipecat_server/bot.py:52-101](), [src/gradientbang/pipecat_server/bot.py:179-180]()

### Inference Gating and Tool Execution
The bot utilizes specialized processors to manage LLM behavior:
- **InferenceGate**: Controls when the LLM is allowed to generate text, preventing interruptions or ensuring context is ready [src/gradientbang/pipecat_server/bot.py:89-93]().
- **UIAgent**: A sub-agent dedicated to collecting visual state changes to send back to the web client via RTVI messages [src/gradientbang/pipecat_server/bot.py:94-97]().

**Tool Execution Pattern:**
All tools follow an **Async Tool Pattern**:
1. Agent calls a tool (e.g., `move`).
2. Tool returns a status immediately to the LLM to prevent hallucinations.
3. The server processes the action and emits an event (e.g., `character.moved`).
4. `ClientMessageHandler` receives the event and routes it back to the agent's context [src/gradientbang/pipecat_server/bot.py:88-88]().

**Sources:** [src/gradientbang/pipecat_server/bot.py:88-101](), [pyproject.toml:24-31]()

---

## Game Server Tier (Supabase)

The backend is entirely serverless, implemented via Supabase Edge Functions and a PostgreSQL database.

### Supabase Edge Functions

Edge functions handle all game logic. Key functions include:

| Function | Path | Purpose |
|----------|------|---------|
| `join` | `deployment/supabase/functions/join/` | Character authentication and sector spawning [deployment/supabase/functions/join/index.ts:57-110](). |
| `move` | `deployment/supabase/functions/move/` | Validates movement and updates ship location [deployment/supabase/functions/move/index.ts:75-162](). |
| `list_user_ships` | `deployment/supabase/functions/list_user_ships/` | Retrieves ships owned by the user or their corporation. |

**Sources:** [deployment/supabase/functions/move/index.ts:1-74](), [deployment/supabase/functions/join/index.ts:1-56]()

### Database Access (pg_queries.ts)

To minimize latency, Edge Functions use direct PostgreSQL queries via the `deno-postgres` client. The `pg_queries.ts` module [deployment/supabase/functions/_shared/pg_queries.ts]() contains highly optimized SQL logic:

- **pgLoadCharacterContext**: Fetches character, ship, and ship definition in a single query [deployment/supabase/functions/_shared/pg_queries.ts:180-209]().
- **pgEnforceRateLimit**: Enforces per-endpoint rate limits using the `check_and_increment_rate_limit` PL/pgSQL function [deployment/supabase/functions/_shared/pg_queries.ts:154-174]().
- **pgLoadUniverseMeta**: Loads global universe configuration with a local cache TTL [deployment/supabase/functions/_shared/pg_queries.ts:108-118]().

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:1-179](), [deployment/supabase/functions/move/index.ts:44-63]()

---

## Data Tier Components

### Database Schema
The system relies on several core tables:
- `characters`: Stores player identity, credits, and map knowledge [deployment/supabase/functions/_shared/pg_queries.ts:185-197]().
- `ship_instances`: Tracks current sector, cargo, shields, and warp power [deployment/supabase/functions/_shared/pg_queries.ts:213-233]().
- `universe_structure`: Defines the graph of sectors and their regions [deployment/supabase/functions/_shared/pg_queries.ts:137-140]().
- `universe_config`: Stores global metadata like Fedspace boundaries [deployment/supabase/functions/_shared/pg_queries.ts:113-114]().

### Event Observers
The system uses an observer pattern to notify players of nearby activity:
- **listSectorObservers**: Identifies all characters currently in a specific sector [deployment/supabase/functions/_shared/observers.ts:35-68]().
- **emitCharacterMovedEvents**: Records movement events for all observers in the source and destination sectors [deployment/supabase/functions/_shared/observers.ts:111-149]().

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:56-141](), [deployment/supabase/functions/_shared/observers.ts:1-150]()

---

## Client API Layer

### SupabaseAsyncGameClient

The `AsyncGameClient` [src/gradientbang/pipecat_server/bot.py:99-99]() acts as the bridge between Python agents and the Supabase backend.

**Key Responsibilities:**
- **Request Correlation**: Injects a `request_id` into every payload to allow agents to correlate server events with their own actions [deployment/supabase/functions/move/index.ts:108-108]().
- **Local Pooler Mode**: If `LOCAL_API_POSTGRES_URL` is set, the bot can bypass HTTP edge functions and run logic directly against the database using the `LocalApiServer` to reduce latency [README.md:142-145](), [src/gradientbang/pipecat_server/bot.py:179-180]().

**Sources:** [README.md:142-145](), [src/gradientbang/pipecat_server/bot.py:120-139]()

---

# Page: Communication Patterns

# Communication Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/src/GameContext.tsx](client/app/src/GameContext.tsx)
- [client/app/src/stores/game.ts](client/app/src/stores/game.ts)
- [client/app/src/stories/panels.stories.tsx](client/app/src/stories/panels.stories.tsx)
- [client/app/src/types/actions.ts](client/app/src/types/actions.ts)
- [client/app/src/types/global.d.ts](client/app/src/types/global.d.ts)
- [client/app/src/types/messages.ts](client/app/src/types/messages.ts)
- [deployment/supabase/functions/event_query/index.ts](deployment/supabase/functions/event_query/index.ts)
- [deployment/supabase/functions/events_since/index.ts](deployment/supabase/functions/events_since/index.ts)
- [deployment/supabase/functions/trade/index.ts](deployment/supabase/functions/trade/index.ts)
- [src/gradientbang/pipecat_server/subagents/event_relay.py](src/gradientbang/pipecat_server/subagents/event_relay.py)
- [tests/unit/test_event_relay.py](tests/unit/test_event_relay.py)
- [tests/unit/test_voice_relay_integration.py](tests/unit/test_voice_relay_integration.py)

</details>



This page documents the communication protocols and message flow patterns between Gradient Bang's three main architectural layers: the web client, AI agents, and game server. It covers RPC methods for client-initiated actions, event streaming for server-initiated updates, and the request correlation mechanisms that tie them together.

---

## Overview: Three Communication Channels

Gradient Bang uses three distinct communication patterns depending on the direction and type of data flow:

| Pattern | Direction | Purpose | Transport | Initiator |
|---------|-----------|---------|-----------|-----------|
| **RPC Calls** | Client → Server | Game actions (move, trade, combat) | HTTP POST to edge functions | Client or AI agent |
| **Event Streaming** | Server → Client | State updates, notifications | HTTP polling (`events_since`) | Server |
| **RTVI Messages** | Bidirectional | Voice bot control, text input | WebSocket via Pipecat | Either |

**Diagram: Communication Channels**

```mermaid
graph TB
    subgraph "Client_Browser" ["Client (Browser)"]
        UI["React UI Components"]
        GameContext["GameContext.tsx<br/>(Event Handler)"]
        PipecatClient["usePipecatClient<br/>(WebSocket)"]
        DispatchAction["dispatchAction()<br/>(RPC Dispatcher)"]
    end
    
    subgraph "Server_Supabase_Pipecat" ["Server (Supabase + Pipecat)"]
        EdgeFunctions["Supabase Edge Functions<br/>(trade, move, join, etc.)"]
        EventsTable["events + event_recipients<br/>(PostgreSQL)"]
        VoiceBot["VoiceAgent<br/>(Python)"]
        EventRelay["EventRelay<br/>(Python)"]
    end
    
    UI -->|"1. User action"| DispatchAction
    DispatchAction -->|"2. RPC call<br/>(HTTP POST)"| EdgeFunctions
    EdgeFunctions -->|"3. Write events"| EventsTable
    EventsTable -->|"4. Poll<br/>events_since"| GameContext
    GameContext -->|"5. Update state"| UI
    
    PipecatClient <---|"RTVI Protocol<br/>(WebSocket)"---> VoiceBot
    VoiceBot -->|"Tool calls<br/>(HTTP POST)"| EdgeFunctions
    EventRelay -->|"RTVI Server Message"| PipecatClient
```
Sources: [client/app/src/GameContext.tsx:34-60](), [client/app/src/stores/game.ts:187-200](), [src/gradientbang/pipecat_server/subagents/event_relay.py:27-30]()

---

## Client-to-Server: RPC Pattern

Client-initiated game actions use an RPC-style pattern where the client sends a request to an edge function and receives an immediate response. However, the actual game state change is communicated asynchronously via events.

### Request Flow

1.  **Action Dispatch**: User interaction triggers `dispatchAction()` in `game.ts` [client/app/src/stores/game.ts:187-187]().
2.  **Message Send**: Client sends message via `client.sendClientMessage(type, payload)` [client/app/src/stores/game.ts:213-213]().
3.  **Edge Function**: Server receives HTTP POST, validates auth via `validateApiToken()` [deployment/supabase/functions/trade/index.ts:74-76](), and executes game logic.
4.  **Immediate Response**: Edge function returns `successResponse()` or `errorResponse()` [deployment/supabase/functions/trade/index.ts:92-95]().
5.  **Event Emission**: Edge function emits event(s) to affected characters using `pgEmitCharacterEvent()` [deployment/supabase/functions/trade/index.ts:19-19]().

**Diagram: RPC Request Flow (Trade Action)**

```mermaid
sequenceDiagram
    participant User
    participant GameStore [client/app/src/stores/game.ts]
    participant Client [Pipecat RTVI Client]
    participant EdgeFunc [deployment/supabase/functions/trade/index.ts]
    participant DB [PostgreSQL]
    participant EventEmit [pgEmitCharacterEvent]
    participant EventPoll [events_since polling]
    participant GameCtx [client/app/src/GameContext.tsx]
    
    User->>GameStore: Buy commodity
    GameStore->>Client: dispatchAction({type: 'trade', commodity: 'NS'})
    Client->>EdgeFunc: POST with {character_id, commodity, request_id}
    EdgeFunc->>DB: pgEnforceRateLimit()
    EdgeFunc->>DB: pgExecuteTradeTransaction()
    EdgeFunc->>EventEmit: Emit trade.executed event
    EdgeFunc-->>Client: {success: true}
    
    EventPoll->>DB: SELECT FROM event_recipients
    DB-->>EventPoll: [{event: 'trade.executed'}]
    EventPoll->>GameCtx: useRTVIClientEvent(RTVIEvent.ServerMessage)
    GameCtx->>GameStore: setShip(data.ship)
    GameStore-->>User: UI updates
```
Sources: [client/app/src/stores/game.ts:187-215](), [deployment/supabase/functions/trade/index.ts:148-162](), [client/app/src/GameContext.tsx:132-135]()

### Async Promise Pattern
The client uses a `fetchPromises` map to handle actions that require waiting for a specific server event before resolving [client/app/src/stores/game.ts:81-81]().

```typescript
// Create a promise for an action type
const promise = createFetchPromise("get-my-ships");

// In GameContext event handler:
case "ships.list":
  resolveFetchPromise("get-my-ships");
  break;
```
Sources: [client/app/src/stores/game.ts:139-141](), [client/app/src/GameContext.tsx:132-135]()

---

## Server-to-Client: Event Pattern

Server-initiated updates use an event-driven pattern where the server emits events to specific recipients.

### Event Delivery: Polling (Python AI Agents)
The `AsyncGameClient` in Python implements a polling loop to fetch events from the `events_since` endpoint.

1.  **Scope**: Polling can be scoped to specific `character_ids`, `ship_ids`, or `corp_id` [deployment/supabase/functions/events_since/index.ts:187-207]().
2.  **Cursor Management**: The server tracks `since_event_id` and returns a `last_event_id` to the client for the next poll [deployment/supabase/functions/events_since/index.ts:162-166]().
3.  **Batching**: Events are returned in batches, with a `has_more` flag indicating if the client should poll again immediately [deployment/supabase/functions/events_since/index.ts:159-161]().

### Event Processing in GameContext
The React `GameProvider` listens for `RTVIEvent.ServerMessage` [client/app/src/GameContext.tsx:132-133](). It performs complex logic to determine if an event belongs to the player or their corporation ships [client/app/src/GameContext.tsx:183-204]().

**Key Event Handlers:**
*   **`status.update`**: Updates the global player and ship state [client/app/src/types/messages.ts:93-98]().
*   **`movement.complete`**: Updates ship position and player state [client/app/src/types/messages.ts:105-109]().
*   **`task.start` / `task.finish`**: Manages the UI state for autonomous tasks [client/app/src/types/messages.ts:44-90]().

Sources: [client/app/src/GameContext.tsx:132-204](), [deployment/supabase/functions/events_since/index.ts:120-167]()

---

## Request-Response Correlation

Since game actions are asynchronous, the system uses a `request_id` to correlate RPC calls with the resulting events [client/app/src/types/messages.ts:21-21]().

**Correlation Logic:**
1.  **Client** generates or resolves a `requestId` from the payload [deployment/supabase/functions/trade/index.ts:98-98]().
2.  **Edge Function** includes this `requestId` in the `source` metadata of emitted events [deployment/supabase/functions/trade/index.ts:221-221]().
3.  **Events** table stores the source metadata [client/app/src/types/messages.ts:18-24]().
4.  **AI Agents** use `is_recent_request_id` to filter events triggered by their own actions [src/gradientbang/pipecat_server/subagents/event_relay.py:54-55]().

**Diagram: Request ID Correlation**

```mermaid
graph LR
    subgraph "Request_Phase" ["Request Phase"]
        A["Client: dispatchAction()"] -- "request_id: 'req-123'" --> B["Edge Function"]
    end
    
    subgraph "Processing_Phase" ["Processing Phase"]
        B -- "Process Logic" --> C["pgEmitCharacterEvent()"]
        C -- "Store source: {request_id: 'req-123'}" --> D[("PostgreSQL events")]
    end
    
    subgraph "Delivery_Phase" ["Delivery Phase"]
        D -- "Poll/WS" --> E["GameContext / EventRelay"]
        E -- "Match 'req-123'" --> F["Resolve UI/Tool State"]
    end
```
Sources: [client/app/src/types/messages.ts:18-24](), [deployment/supabase/functions/trade/index.ts:98-98](), [src/gradientbang/pipecat_server/subagents/event_relay.py:54-55]()

---

## Transport Layer Details

### HTTP Edge Functions
All game logic endpoints are served via Deno [deployment/supabase/functions/trade/index.ts:1-1](). They share a common authorization and request parsing utility set [deployment/supabase/functions/trade/index.ts:4-10]().

### Rate Limiting
The server enforces rate limits per character/endpoint using `pgEnforceRateLimit()` [deployment/supabase/functions/trade/index.ts:128-128]().
*   **Implementation**: Uses a database function to check and increment the limit for a specific method (e.g., "trade") [deployment/supabase/functions/trade/index.ts:128-128]().
*   **Error Handling**: Returns a 429 status and emits an error event if the limit is exceeded [deployment/supabase/functions/trade/index.ts:133-141]().

### Event Routing (EventRelay)
The Python `EventRelay` defines declarative routing rules for events [src/gradientbang/pipecat_server/subagents/event_relay.py:100-128]().
*   **`AppendRule`**: Decides if an event is added to LLM context (e.g., `PARTICIPANT`, `LOCAL`, `DIRECT`) [src/gradientbang/pipecat_server/subagents/event_relay.py:52-59]().
*   **`InferenceRule`**: Decides if an event should trigger an immediate LLM response [src/gradientbang/pipecat_server/subagents/event_relay.py:62-70]().
*   **`Priority`**: Marks events as `HIGH` (combat) or `LOW` to guide the voice agent's attention [src/gradientbang/pipecat_server/subagents/event_relay.py:72-78]().

Sources: [deployment/supabase/functions/trade/index.ts:128-141](), [src/gradientbang/pipecat_server/subagents/event_relay.py:52-128]()

---

# Page: Event-Driven Architecture

# Event-Driven Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/src/GameContext.tsx](client/app/src/GameContext.tsx)
- [client/app/src/stores/game.ts](client/app/src/stores/game.ts)
- [client/app/src/stories/panels.stories.tsx](client/app/src/stories/panels.stories.tsx)
- [client/app/src/types/actions.ts](client/app/src/types/actions.ts)
- [client/app/src/types/global.d.ts](client/app/src/types/global.d.ts)
- [client/app/src/types/messages.ts](client/app/src/types/messages.ts)
- [deployment/supabase/functions/_shared/events.ts](deployment/supabase/functions/_shared/events.ts)
- [deployment/supabase/functions/_shared/map.ts](deployment/supabase/functions/_shared/map.ts)
- [deployment/supabase/functions/_shared/status.ts](deployment/supabase/functions/_shared/status.ts)
- [deployment/supabase/functions/list_known_ports/index.ts](deployment/supabase/functions/list_known_ports/index.ts)
- [deployment/supabase/functions/local_map_region/index.ts](deployment/supabase/functions/local_map_region/index.ts)
- [deployment/supabase/functions/path_with_region/index.ts](deployment/supabase/functions/path_with_region/index.ts)
- [deployment/supabase/functions/plot_course/index.ts](deployment/supabase/functions/plot_course/index.ts)
- [src/gradientbang/pipecat_server/subagents/event_relay.py](src/gradientbang/pipecat_server/subagents/event_relay.py)
- [tests/unit/test_event_relay.py](tests/unit/test_event_relay.py)
- [tests/unit/test_voice_relay_integration.py](tests/unit/test_voice_relay_integration.py)

</details>



## Purpose and Scope

This document describes the event-driven architecture that powers real-time state synchronization in Gradient Bang. All meaningful game state changes—movement, combat, trading, corporation actions—emit events that are stored, distributed to relevant recipients, and consumed by clients (web UI, voice bots, task agents).

The system relies on a denormalized event storage strategy in PostgreSQL to ensure efficient delivery across different visibility scopes (Individual, Sector, and Corporation) while preventing duplicate delivery to clients that poll using multiple identity filters.

---

## Core Concepts

### Events as State Change Notifications

Every state-mutating operation in Gradient Bang produces one or more **events** that notify interested parties of the change. Rather than clients querying for state updates, the server pushes events that clients process to update their local state.

**Key principles:**
- **Single Source of Truth**: The database is authoritative; events reflect committed changes [deployment/supabase/functions/_shared/events.ts:47-49]().
- **Recipient-Based Fanout**: Events are addressed to specific recipients (character, sector occupants, corp members) [deployment/supabase/functions/_shared/events.ts:11-19]().
- **Asynchronous Delivery**: Clients poll for events; no persistent WebSocket connections are required for the core game loop.
- **Deduplicated Delivery**: Logic in the database ensures that if a player is both a "direct" recipient and a "corporation" recipient, they receive only one row.

### Event Envelope Structure

All events share a common envelope structure defined in the client types:

```typescript
export interface ServerMessage {
  event: string                    // Event type (e.g., "movement.complete")
  payload: ServerMessagePayload    // Event-specific data
  summary?: string                 // Optional LLM-friendly summary
  tool_name?: string               // Tool that generated this event
  task_id?: string                 // Task ID for agent correlation
  task_short_id?: string           // Shortened ID for voice UI
}

export interface ServerMessagePayload {
  source?: {
    type: string        // "rpc" for API calls
    method: string      // Endpoint name (e.g., "move")
    request_id: string  // Correlation ID
    timestamp: string   // ISO-8601 timestamp
  }
  [key: string]: unknown
}
```

**Sources:**
- [client/app/src/types/messages.ts:9-28]()

---

## Event Emission (Server-Side)

### Emission Functions

Edge functions emit events using helper functions from the `_shared/events.ts` module. These functions handle the complexity of determining who should see an event.

| Function | Purpose | Recipient Scope |
|----------|---------|-----------------|
| `emitCharacterEvent` | Single character | Direct (1 recipient) |
| `emitSectorEvent` | Specific recipients in a sector | Sector occupants (N recipients) |
| `emitSectorEnvelope` | All visible in sector | Sector occupants (Auto-calculated) |
| `emitErrorEvent` | Error notification | Direct (1 recipient) |

**Sources:**
- [deployment/supabase/functions/_shared/events.ts:142-144]() (emitCharacterEvent)
- [deployment/supabase/functions/_shared/events.ts:222-224]() (emitSectorEvent)
- [deployment/supabase/functions/_shared/events.ts:263-265]() (emitSectorEnvelope)

### Recipient Calculation Logic

The system maps "Natural Language" game events to specific "Code Entities" (Characters and Corporations) to determine delivery.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Action["Player moves to Sector 42"]
        Trade["Corp Ship sells Cargo"]
    end

    subgraph "Code Entity Space"
        P_Char["character_id (UUID)"]
        S_ID["sector_id (Int)"]
        C_ID["corp_id (UUID)"]
        
        RecordFunc["record_event_with_recipients()"]
    end

    Action -->|Triggers| P_Char
    Action -->|Visible in| S_ID
    Trade -->|Owned by| C_ID

    P_Char --> RecordFunc
    S_ID --> RecordFunc
    C_ID --> RecordFunc

    RecordFunc -->|"INSERT INTO"| EventsTable["public.events"]
```

**Sources:**
- [deployment/supabase/functions/_shared/events.ts:47-49]()

---

## AI Event Routing (EventRelay)

The `EventRelay` class in the Python backend acts as a bridge between the game server's event stream and the AI agent's LLM context. It uses declarative `EventConfig` objects to decide how to route each event [src/gradientbang/pipecat_server/subagents/event_relay.py:100-128]().

### Routing Rules

| Rule Type | Logic | Code Entity |
|-----------|-------|-------------|
| `AppendRule` | Decides if event is added to LLM history | `AppendRule.DIRECT`, `AppendRule.LOCAL` [src/gradientbang/pipecat_server/subagents/event_relay.py:52-60]() |
| `InferenceRule` | Decides if the bot should immediately respond | `InferenceRule.ALWAYS`, `InferenceRule.OWNED` [src/gradientbang/pipecat_server/subagents/event_relay.py:62-70]() |
| `Priority` | Metadata for the VoiceAgent (e.g. Combat) | `Priority.HIGH`, `Priority.NORMAL` [src/gradientbang/pipecat_server/subagents/event_relay.py:72-78]() |

### XML Enveloping
To help the LLM parse game state changes, `EventRelay` wraps events in XML tags. For example, combat encounters use `_xml_attrs_combat_encounter` to provide the model with `ship_id` and `garrison_id` context [tests/unit/test_event_relay.py:21-23]().

**Sources:**
- [src/gradientbang/pipecat_server/subagents/event_relay.py:1-43]()
- [tests/unit/test_voice_relay_integration.py:15-17]()

---

## Event Processing (Client-Side)

### GameProvider and Zustand Integration

The React client uses `GameProvider` to listen for `RTVIEvent.ServerMessage` from the Pipecat/RTVI connection [client/app/src/GameContext.tsx:132-137]().

```mermaid
sequenceDiagram
    participant S as Server (Postgres)
    participant B as Bot (VoiceTaskManager)
    participant C as Client (React)
    participant Z as Zustand Store (useGameStore)

    S->>B: Polled Event (movement.complete)
    B->>C: RTVI ServerMessage
    C->>C: useRTVIClientEvent(ServerMessage)
    C->>C: switch(e.event)
    C->>Z: updateShip() / setSector()
    Z->>C: UI Re-render (SectorMapFX)
```

**Sources:**
- [client/app/src/GameContext.tsx:132-137]()
- [client/app/src/stores/game.ts:107-113]()

### State Update Patterns

When an event is received, the client performs specific state mutations:

| Event Type | Logic Snippet | Store Action |
|------------|---------------|--------------|
| `character.moved` | Check if `movement` is "depart" or "arrive" | `removeSectorPlayer` / `addSectorPlayer` [client/app/src/types/messages.ts:145-153]() |
| `trade.executed` | Extract `new_credits` and `new_cargo` | `updateShip` / `setPlayer` [client/app/src/types/messages.ts:176-189]() |
| `status.update` | Full sync of player/ship/sector | `setState` [client/app/src/types/messages.ts:93-98]() |
| `task.start` | Track autonomous agent progress | `addTask` [client/app/src/types/messages.ts:44-54]() |

**Sources:**
- [client/app/src/GameContext.tsx:140-160]()
- [client/app/src/stores/game.ts:107-113]()

---

## Correlation and Async Patterns

### Request ID Tracking
Most events include a `source` object containing a `request_id` [client/app/src/types/messages.ts:18-24](). This allows the client and AI agents to correlate an asynchronous event (like `movement.complete`) with the original command (like `move` RPC).

### Task State Correlation
The `EventRelay` uses `is_our_task` and `is_recent_request_id` to filter events specifically relevant to the current agent's execution context, preventing "hallucinations" where the agent responds to events meant for other ships [tests/unit/test_event_relay.py:48-55]().

**Sources:**
- [src/gradientbang/pipecat_server/subagents/event_relay.py:57-58]()
- [tests/unit/test_event_relay.py:48-55]()

---

# Page: Backend (Game Server)

# Backend (Game Server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/functions/_shared/auth.ts](deployment/supabase/functions/_shared/auth.ts)
- [deployment/supabase/functions/_shared/email_validation.ts](deployment/supabase/functions/_shared/email_validation.ts)
- [deployment/supabase/functions/_shared/events.ts](deployment/supabase/functions/_shared/events.ts)
- [deployment/supabase/functions/_shared/map.ts](deployment/supabase/functions/_shared/map.ts)
- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/name_validation.ts](deployment/supabase/functions/_shared/name_validation.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/_shared/rate_limiting.ts](deployment/supabase/functions/_shared/rate_limiting.ts)
- [deployment/supabase/functions/_shared/status.ts](deployment/supabase/functions/_shared/status.ts)
- [deployment/supabase/functions/corporation_rename/index.ts](deployment/supabase/functions/corporation_rename/index.ts)
- [deployment/supabase/functions/deno.json](deployment/supabase/functions/deno.json)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_known_ports/index.ts](deployment/supabase/functions/list_known_ports/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/local_map_region/index.ts](deployment/supabase/functions/local_map_region/index.ts)
- [deployment/supabase/functions/login/index.ts](deployment/supabase/functions/login/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/functions/path_with_region/index.ts](deployment/supabase/functions/path_with_region/index.ts)
- [deployment/supabase/functions/plot_course/index.ts](deployment/supabase/functions/plot_course/index.ts)
- [deployment/supabase/functions/register/index.ts](deployment/supabase/functions/register/index.ts)
- [deployment/supabase/functions/tests/name_validation_test.ts](deployment/supabase/functions/tests/name_validation_test.ts)
- [deployment/supabase/functions/user_character_list/index.ts](deployment/supabase/functions/user_character_list/index.ts)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)

</details>



## Purpose and Scope

This page provides an overview of the Gradient Bang backend architecture, which is built on Supabase Edge Functions and PostgreSQL. The backend handles all game logic, state management, and real-time event distribution. 

For frontend architecture, see [Frontend (Web Client)](#6). For AI agent integration, see [AI Agent System](#5). For detailed database schema documentation, see [Database Schema](#4.3).

---

## Technology Stack

The backend runs on the following technologies:

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Runtime** | Deno | Serverless edge function execution |
| **Language** | TypeScript | Type-safe edge function logic |
| **Database** | PostgreSQL 15+ | Game state storage and queries |
| **Platform** | Supabase | Managed database, edge functions, auth |
| **HTTP Framework** | Deno Standard Library | Request handling in edge functions |
| **Database Client** | deno-postgres (`v0.17.0`) | Direct SQL connection pooling |

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:1-6](), [deployment/supabase/functions/move/index.ts:1-5](), [deployment/supabase/functions/deno.json:1-10]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        WebClient["Web Client<br/>(React)"]
        VoiceBot["Voice Bot<br/>(Python)"]
        TaskAgent["Task Agent<br/>(Python)"]
    end
    
    subgraph "Supabase Edge Functions"
        Gateway["Gateway<br/>validateApiToken()"]
        
        subgraph "Core Endpoints"
            MoveFunc["move/index.ts"]
            JoinFunc["join/index.ts"]
            TradeFunc["trade/index.ts"]
            LocalMapFunc["local_map_region/index.ts"]
            ListPortsFunc["list_known_ports/index.ts"]
        end
        
        subgraph "Shared Modules (_shared/)"
            PgQueries["pg_queries.ts<br/>Direct SQL queries"]
            Events["events.ts<br/>recordEventWithRecipients()"]
            Auth["auth.ts<br/>Token validation"]
            Status["status.ts<br/>loadCharacter(), loadShip()"]
            MapShared["map.ts<br/>buildSectorSnapshot()"]
            Trading["trading.ts<br/>getPortPrices()"]
        end
    end
    
    subgraph "PostgreSQL Database"
        CharTable["characters"]
        ShipTable["ship_instances"]
        UniverseTable["universe_structure"]
        PortsTable["ports"]
        EventsTable["events"]
        EventRecipients["event_recipients"]
    end
    
    subgraph "Event Distribution"
        HTTPPolling["events_since<br/>Cursor-based polling"]
    end
    
    WebClient -->|"POST /functions/v1/move<br/>X-API-Token"| Gateway
    VoiceBot -->|"POST /functions/v1/trade<br/>X-API-Token"| Gateway
    TaskAgent -->|"POST /functions/v1/local_map_region<br/>X-API-Token"| Gateway
    
    Gateway --> MoveFunc
    Gateway --> JoinFunc
    Gateway --> LocalMapFunc
    Gateway --> ListPortsFunc
    
    MoveFunc --> PgQueries
    JoinFunc --> PgQueries
    LocalMapFunc --> MapShared
    ListPortsFunc --> Trading
    
    PgQueries -->|"Direct SQL<br/>pg.queryObject()"| CharTable
    PgQueries -->|"Direct SQL"| ShipTable
    PgQueries -->|"Direct SQL"| UniverseTable
    Status -->|"Supabase REST"| PortsTable
    
    Events -->|"record_event_with_recipients RPC"| EventsTable
    Events --> EventRecipients
    
    MoveFunc --> Events
    JoinFunc --> Events
    
    EventsTable --> HTTPPolling
    EventRecipients --> HTTPPolling
    HTTPPolling -->|"since_event_id param"| WebClient
    HTTPPolling --> VoiceBot
```

**Supabase Backend Architecture**

The backend consists of serverless edge functions deployed to Supabase, each handling a specific game action (move, trade, combat, etc.). All functions share common modules for database access, event emission, and authorization.

**Sources:** [deployment/supabase/functions/move/index.ts:75-162](), [deployment/supabase/functions/_shared/pg_queries.ts:1-50]()

---

## Edge Functions Structure

Edge functions are organized into individual endpoint directories and shared modules:

```
deployment/supabase/functions/
├── _shared/                          # Shared utilities (imported by all endpoints)
│   ├── pg_queries.ts                 # Direct PostgreSQL queries (performance critical)
│   ├── events.ts                     # Event emission logic
│   ├── auth.ts                       # validateApiToken(), token checking
│   ├── status.ts                     # CharacterRow, ShipRow types and loading
│   ├── map.ts                        # SectorSnapshot, MapKnowledge types
│   ├── trading.ts                    # Port prices and trade validation
│   ├── request.ts                    # parseJsonRequest(), type validators
│   ├── client.ts                     # createServiceRoleClient()
│   └── pg.ts                         # acquirePgClient(), connection pooling
│
├── move/index.ts                      # Movement between sectors
├── join/index.ts                      # Character initialization and spawn
├── local_map_region/index.ts          # Spatial map queries
├── list_known_ports/index.ts          # Trading discovery
├── login/index.ts                     # Public auth endpoint
└── ...                                # 35+ more endpoints
```

### Common Endpoint Pattern

All edge functions follow a consistent structure:

1. **Request validation** - `validateApiToken(req)` checks `X-API-Token` header [deployment/supabase/functions/move/index.ts:76-78]().
2. **Payload parsing** - `parseJsonRequest(req)` extracts JSON body [deployment/supabase/functions/move/index.ts:91]().
3. **Rate limiting** - `pgEnforceRateLimit(pg, characterId, endpoint)` enforces per-character limits [deployment/supabase/functions/_shared/pg_queries.ts:154-174]().
4. **Authorization** - `pgEnsureActorAuthorization()` or `pgEnsureActorCanControlShip()` verifies ship ownership [deployment/supabase/functions/join/index.ts:149-154](), [deployment/supabase/functions/move/index.ts:46]().
5. **Business logic** - Core game logic using `pg_queries.ts` or shared modules.
6. **Event emission** - `pgEmitCharacterEvent()` or `recordEventWithRecipients()` publishes state changes [deployment/supabase/functions/_shared/events.ts:47-108]().
7. **Response** - `successResponse()` or `errorResponse()` with JSON payload [deployment/supabase/functions/move/index.ts:7-8]().

**Sources:** [deployment/supabase/functions/move/index.ts:75-162](), [deployment/supabase/functions/join/index.ts:57-110](), [deployment/supabase/functions/_shared/auth.ts:1-10]()

---

## Dual Database Access Pattern

The backend uses two database access methods depending on performance requirements:

| Access Method | Use Case | Example Functions | Latency |
|--------------|----------|-------------------|---------|
| **Direct SQL** (`pg_queries.ts`) | High-frequency, latency-sensitive operations | `pgLoadCharacter()`, `pgEnforceRateLimit()`, `pgUpdateShipState()` | ~5-20ms |
| **Supabase Client** (`_shared/client.ts`) | Complex REST-based operations or legacy logic | `recordEventWithRecipients()` | ~20-100ms |

### Direct SQL (pg_queries.ts)

Performance-critical paths use direct PostgreSQL connections via `deno-postgres`. This module handles type conversion for `BigInt` [deployment/supabase/functions/_shared/pg_queries.ts:29-50]() and provides optimized context loading [deployment/supabase/functions/_shared/pg_queries.ts:180-209]().

The `move` and `join` endpoints use direct SQL to minimize latency. For instance, `join` parallelizes ship state updates, character links, and map knowledge updates [deployment/supabase/functions/join/index.ts:168-182]().

### Supabase Client (REST API)

Lower-frequency operations or those requiring the Supabase Auth context use the standard client [deployment/supabase/functions/_shared/client.ts:1-10]().

For detailed performance analysis and connection pooling, see [Database Access Patterns](#4.2).

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:180-209](), [deployment/supabase/functions/join/index.ts:113-114](), [deployment/supabase/functions/move/index.ts:80-81]()

---

## Event System Overview

All state changes emit events that clients poll via HTTP. Events are stored in the `events` table with recipient fanout to `event_recipients`:

```mermaid
graph LR
    subgraph "Event Emission"
        MoveFunc["move/index.ts<br/>handleMove()"]
        JoinFunc["join/index.ts"]
    end
    
    subgraph "Event Recording"
        EmitFunc["events.ts<br/>recordEventWithRecipients()"]
        RPC["record_event_with_recipients<br/>PostgreSQL RPC"]
    end
    
    subgraph "Database"
        EventsTable["events table<br/>p_event_type, p_payload"]
        RecipientsTable["event_recipients<br/>p_recipients, p_reasons"]
    end
    
    subgraph "Event Delivery"
        PollEndpoint["events_since endpoint"]
        Cursor["Cursor-based<br/>since_event_id param"]
    end
    
    subgraph "Clients"
        WebClient["Web Client<br/>GameProvider polls"]
        VoiceBot["Voice Bot<br/>AsyncGameClient polls"]
    end
    
    MoveFunc -->|"character.moved"| EmitFunc
    JoinFunc -->|"status.snapshot"| EmitFunc
    
    EmitFunc --> RPC
    RPC --> EventsTable
    RPC --> RecipientsTable
    
    EventsTable --> PollEndpoint
    RecipientsTable -->|"Filter by character_id"| PollEndpoint
    PollEndpoint --> Cursor
    
    Cursor --> WebClient
    Cursor --> VoiceBot
```

**Event Distribution Flow**

### Event Types and Scopes

Events have one of several scopes determining recipient calculation:

| Scope | Recipients | Example Event Types |
|-------|-----------|---------------------|
| `direct` | Single character | `status.snapshot`, `error.occurred` |
| `sector` | All characters in sector | `character.moved`, `garrison.character_moved` |
| `corp` | All corporation members | `corporation.created`, `ship.purchased` |

**Sources:** [deployment/supabase/functions/_shared/events.ts:11-19](), [deployment/supabase/functions/_shared/observers.ts:111-149]()

### Recipient Calculation

The `recordEventWithRecipients()` function handles fanout. For sector-wide events, `listSectorObservers()` identifies all characters currently in the sector to populate the recipient list [deployment/supabase/functions/_shared/observers.ts:35-68]().

For detailed event emission patterns, see [Event Emission & Distribution](#4.4).

**Sources:** [deployment/supabase/functions/_shared/observers.ts:111-149](), [deployment/supabase/functions/_shared/events.ts:47-108]()

---

## Request-Response Flow

```mermaid
sequenceDiagram
    participant Client
    participant Gateway["Gateway<br/>validateApiToken()"]
    participant MoveFunc["move/index.ts"]
    participant PgQueries["pg_queries.ts"]
    participant PostgreSQL
    participant Events["events.ts"]
    
    Client->>Gateway: POST /functions/v1/move<br/>X-API-Token + JSON payload
    Gateway->>Gateway: Validate token
    Gateway->>MoveFunc: parseJsonRequest(req)
    
    MoveFunc->>PgQueries: pgEnforceRateLimit(pg, characterId, "move")
    PgQueries->>PostgreSQL: check_and_increment_rate_limit(...)
    PostgreSQL-->>PgQueries: allowed = true
    
    MoveFunc->>PgQueries: pgLoadCharacterContext(pg, characterId)
    PgQueries->>PostgreSQL: SELECT FROM characters, ship_instances, etc.
    PostgreSQL-->>PgQueries: Context Data
    
    MoveFunc->>PgQueries: pgStartHyperspace(pg, params)
    PgQueries->>PostgreSQL: UPDATE ship_instances SET in_hyperspace = true
    
    MoveFunc->>Events: recordEventWithRecipients(character.moved)
    Events->>PostgreSQL: record_event_with_recipients RPC
    
    MoveFunc-->>Client: {success: true, request_id: "..."}
```

**Typical Request-Response Cycle**

Key observations:
1. **Connection pooling**: `acquirePgClient()` provides a connection from the pool [deployment/supabase/functions/move/index.ts:81]().
2. **Contextual Loading**: `pgLoadCharacterContext` fetches character, ship, and ship definition in a single optimized query [deployment/supabase/functions/move/index.ts:199]().

**Sources:** [deployment/supabase/functions/move/index.ts:75-162](), [deployment/supabase/functions/_shared/pg_queries.ts:154-174](), [deployment/supabase/functions/_shared/events.ts:47-108]()

---

## Rate Limiting and Concurrency

### Rate Limiting

Rate limits are enforced per-endpoint using the `check_and_increment_rate_limit` PostgreSQL function. If the limit is exceeded, a `RateLimitError` is thrown, returning a `429 Too Many Requests` status [deployment/supabase/functions/_shared/pg_queries.ts:154-174]().

### Actor Authorization

Authorization checks ensure only the authorized actor can command a ship, supporting both personal and corporation ownership [deployment/supabase/functions/join/index.ts:149-154]().

For detailed concurrency patterns, see [Rate Limiting & Concurrency](#4.5).

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:147-174](), [deployment/supabase/functions/join/index.ts:149-154]()

---

## Next Steps

- For edge function endpoint details, see [Supabase Edge Functions](#4.1)
- For database access optimization, see [Database Access Patterns](#4.2)
- For complete table schemas, see [Database Schema](#4.3)
- For event recipient calculation, see [Event Emission & Distribution](#4.4)
- For rate limiting configuration, see [Rate Limiting & Concurrency](#4.5)
- For the quest engine logic, see [Quest System](#4.6)

---

# Page: Supabase Edge Functions

# Supabase Edge Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/functions/_shared/auth.ts](deployment/supabase/functions/_shared/auth.ts)
- [deployment/supabase/functions/_shared/email_validation.ts](deployment/supabase/functions/_shared/email_validation.ts)
- [deployment/supabase/functions/_shared/events.ts](deployment/supabase/functions/_shared/events.ts)
- [deployment/supabase/functions/_shared/map.ts](deployment/supabase/functions/_shared/map.ts)
- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/name_validation.ts](deployment/supabase/functions/_shared/name_validation.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/_shared/rate_limiting.ts](deployment/supabase/functions/_shared/rate_limiting.ts)
- [deployment/supabase/functions/_shared/status.ts](deployment/supabase/functions/_shared/status.ts)
- [deployment/supabase/functions/corporation_rename/index.ts](deployment/supabase/functions/corporation_rename/index.ts)
- [deployment/supabase/functions/deno.json](deployment/supabase/functions/deno.json)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_known_ports/index.ts](deployment/supabase/functions/list_known_ports/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/local_map_region/index.ts](deployment/supabase/functions/local_map_region/index.ts)
- [deployment/supabase/functions/login/index.ts](deployment/supabase/functions/login/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/functions/path_with_region/index.ts](deployment/supabase/functions/path_with_region/index.ts)
- [deployment/supabase/functions/plot_course/index.ts](deployment/supabase/functions/plot_course/index.ts)
- [deployment/supabase/functions/register/index.ts](deployment/supabase/functions/register/index.ts)
- [deployment/supabase/functions/tests/name_validation_test.ts](deployment/supabase/functions/tests/name_validation_test.ts)
- [deployment/supabase/functions/user_character_list/index.ts](deployment/supabase/functions/user_character_list/index.ts)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)

</details>



**Purpose**: This document describes the Supabase Edge Functions layer, which implements the game server's HTTP API endpoints. These serverless TypeScript functions handle character operations, movement, trading, combat, and other game mechanics. For AI agent integration with these endpoints, see [Tool Calling & Event Correlation](#5.4). For database schema details, see [Database Schema](#4.3).

---

## Overview

Supabase Edge Functions provide 45+ HTTP endpoints that implement all game server functionality. Each function is a standalone TypeScript module deployed to Supabase's Deno runtime, executed on-demand when clients make RPC calls.

**Key Characteristics**:
- **Serverless**: No persistent server process; functions instantiate per-request.
- **Deno Runtime**: TypeScript execution using the Deno runtime [deployment/supabase/functions/deno.json:1-10]().
- **Stateless**: No in-memory state between requests; all state is persisted in PostgreSQL.
- **Event-Driven**: All state changes emit events to clients via the event system [deployment/supabase/functions/_shared/events.ts:1-7]().
- **Rate-Limited**: Per-endpoint rate limits prevent abuse [deployment/supabase/functions/_shared/pg_queries.ts:154-174]().
- **Dual Database Access**: Direct PostgreSQL for performance, Supabase client for convenience [deployment/supabase/functions/_shared/pg_queries.ts:1-6]().

**Sources**: [deployment/supabase/functions/move/index.ts:1-158](), [deployment/supabase/functions/deno.json:1-10](), [deployment/supabase/functions/_shared/pg_queries.ts:1-174]()

---

## Function Categories

Edge functions are organized by game system. Each function follows a consistent pattern: authenticate request, validate payload, execute business logic, emit events, and return a response.

### Diagram: Edge Function Categories

```mermaid
graph TB
    subgraph "Character Lifecycle"
        register["register/index.ts"]
        login["login/index.ts"]
        join["join/index.ts"]
        user_character_list["user_character_list/index.ts"]
    end
    
    subgraph "Movement & Navigation"
        move["move/index.ts"]
        plot_course["plot_course/index.ts"]
        local_map_region["local_map_region/index.ts"]
    end
    
    subgraph "Trading & Economy"
        trade["trade/index.ts"]
        list_known_ports["list_known_ports/index.ts"]
    end
    
    subgraph "Combat System"
        combat_initiate["combat_initiate/index.ts"]
        combat_action["combat_action/index.ts"]
    end
    
    subgraph "Corporation Management"
        corporation_rename["corporation_rename/index.ts"]
        corporation_join["corporation_join/index.ts"]
    end
```

**Function Examples**:

| Category | Function | Implementation |
|----------|----------|----------------|
| Character Lifecycle | `join` | Handles initial sector placement and map knowledge [deployment/supabase/functions/join/index.ts:57-160]() |
| Movement | `move` | Executes hyperspace transit and arrival [deployment/supabase/functions/move/index.ts:71-158]() |
| Trading | `list_known_ports` | Filters discovered ports by commodity and proximity [deployment/supabase/functions/list_known_ports/index.ts:163-225]() |
| Navigation | `plot_course` | Calculates shortest path between sectors [deployment/supabase/functions/plot_course/index.ts:49-130]() |
| Authentication | `login` | Validates credentials and returns JWT session [deployment/supabase/functions/login/index.ts:50-215]() |

**Sources**: [deployment/supabase/functions/move/index.ts:1-158](), [deployment/supabase/functions/join/index.ts:1-160](), [deployment/supabase/functions/list_known_ports/index.ts:1-225](), [deployment/supabase/functions/plot_course/index.ts:1-165]()

---

## Shared Module Architecture

Edge functions share common code through modules in `_shared/`. This eliminates duplication and ensures consistent behavior across endpoints.

### Diagram: Shared Module Dependencies

```mermaid
graph LR
    subgraph "Core Modules"
        auth["auth.ts<br/>validateApiToken"]
        client["client.ts<br/>createServiceRoleClient"]
        request["request.ts<br/>parseJsonRequest"]
        ids["ids.ts<br/>canonicalizeCharacterId"]
    end
    
    subgraph "Database Access"
        pg["pg.ts<br/>acquirePgClient"]
        pg_queries["pg_queries.ts<br/>pgLoadCharacter<br/>pgLoadShip"]
        status["status.ts<br/>loadCharacter"]
    end
    
    subgraph "Game Systems"
        map["map.ts<br/>normalizeMapKnowledge"]
        events["events.ts<br/>emitCharacterEvent"]
        trading["trading.ts<br/>getPortPrices"]
        observers["observers.ts<br/>emitCharacterMovedEvents"]
    end
    
    subgraph "Authorization"
        actors["actors.ts<br/>ensureActorAuthorization"]
        rate_limiting["rate_limiting.ts<br/>enforceRateLimit"]
    end
    
    auth --> client
    request --> ids
    pg --> pg_queries
    pg_queries --> status
    pg_queries --> map
    pg_queries --> trading
    observers --> events
    actors --> status
```

**Key Shared Modules**:

| Module | Primary Responsibility | Key Exports |
|--------|------------------------|-------------|
| `auth.ts` | API token validation | `validateApiToken`, `unauthorizedResponse` [deployment/supabase/functions/_shared/auth.ts]() |
| `pg_queries.ts` | Direct PostgreSQL queries | `pgLoadCharacter`, `pgEnforceRateLimit`, `pgBuildStatusPayload` [deployment/supabase/functions/_shared/pg_queries.ts:1-50]() |
| `map.ts` | Map logic & knowledge | `normalizeMapKnowledge`, `parseWarpEdges`, `hexDistance` [deployment/supabase/functions/_shared/map.ts:1-241]() |
| `events.ts` | Event emission | `recordEventWithRecipients`, `buildEventSource` [deployment/supabase/functions/_shared/events.ts:47-243]() |
| `observers.ts` | Movement notifications | `emitCharacterMovedEvents`, `listSectorObservers` [deployment/supabase/functions/_shared/observers.ts:35-120]() |
| `status.ts` | State loading | `loadCharacter`, `loadShip`, `buildPlayerSnapshot` [deployment/supabase/functions/_shared/status.ts:53-169]() |

**Sources**: [deployment/supabase/functions/_shared/pg_queries.ts:1-209](), [deployment/supabase/functions/_shared/map.ts:1-241](), [deployment/supabase/functions/_shared/observers.ts:1-120](), [deployment/supabase/functions/_shared/status.ts:1-215]()

---

## Request Handling Pattern

All edge functions follow a consistent request processing pipeline, often wrapped in the `traced()` utility for observability [deployment/supabase/functions/move/index.ts:71]().

### Diagram: Request Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant EdgeFunction["Edge Function<br/>(e.g., move/index.ts)"]
    participant validateApiToken["validateApiToken()"]
    participant pgEnforceRateLimit["pgEnforceRateLimit()"]
    participant pgClient["PostgreSQL Client"]
    participant BusinessLogic["Business Logic"]
    participant pgEmitEvent["pgEmitCharacterEvent()"]
    
    Client->>EdgeFunction: POST /functions/v1/move
    EdgeFunction->>validateApiToken: Check X-API-Token header
    alt Invalid token
        validateApiToken-->>Client: 401 Unauthorized
    end
    
    EdgeFunction->>pgEnforceRateLimit: Check rate limit
    alt Rate limit exceeded
        pgEnforceRateLimit-->>Client: 429 Too Many Requests
    end
    
    EdgeFunction->>pgClient: acquirePgClient()
    EdgeFunction->>BusinessLogic: Execute game logic (SQL)
    BusinessLogic->>pgEmitEvent: Record state change
    pgEmitEvent->>pgClient: INSERT INTO events
    BusinessLogic-->>EdgeFunction: Return result
    EdgeFunction->>pgClient: pgClient.release()
    EdgeFunction-->>Client: 200 OK {request_id}
```

**Standard Request Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `character_id` | `string` | Target character UUID [deployment/supabase/functions/move/index.ts:105-106]() |
| `actor_character_id` | `string` | Authorizing actor (for corp ship control) [deployment/supabase/functions/move/index.ts:107-110]() |
| `request_id` | `string` | Client correlation ID [deployment/supabase/functions/move/index.ts:104]() |
| `task_id` | `string` | Associated AI task ID [deployment/supabase/functions/move/index.ts:112]() |

**Sources**: [deployment/supabase/functions/move/index.ts:71-158](), [deployment/supabase/functions/_shared/request.ts:1-56]()

---

## Dual Database Access Pattern

Edge functions optimize database access by choosing between raw SQL and the Supabase REST client based on performance requirements.

### Pattern 1: Direct PostgreSQL (`pg_queries.ts`)

Used for high-frequency gameplay operations like `move`, `join`, and `trade`. It uses the Deno `postgres` client for efficient, low-latency access [deployment/supabase/functions/_shared/pg_queries.ts:1-6]().

**Key Features**:
- **Connection Pooling**: Reuses connections via `acquirePgClient` [deployment/supabase/functions/move/index.ts:77]().
- **Adjacency Cache**: Warmup mechanism for map topology data [deployment/supabase/functions/move/index.ts:62-63]().
- **BigInt Handling**: Automatically converts PostgreSQL `int8` to JS `number` [deployment/supabase/functions/_shared/pg_queries.ts:29-50]().

### Pattern 2: Supabase Client

Used for convenience in non-critical paths or when interacting with Supabase-specific features like Auth [deployment/supabase/functions/login/index.ts:115-119]().

**Sources**: [deployment/supabase/functions/_shared/pg_queries.ts:1-50](), [deployment/supabase/functions/move/index.ts:77-158](), [deployment/supabase/functions/login/index.ts:115-119]()

---

## Trading Logic & Port Codes

The `list_known_ports` function calculates dynamic prices based on port stock and capacity.

### Diagram: Price Calculation Logic

```mermaid
graph TD
    subgraph "Port Configuration"
        PortCode["port_code (e.g. BSS)"]
        Decode["decodePortCode()"]
    end
    
    subgraph "Price Formulas"
        SellToPlayer["calculatePriceSellToPlayer()"]
        BuyFromPlayer["calculatePriceBuyFromPlayer()"]
    end
    
    PortCode --> Decode
    Decode -->|'S' = Sell to Player| SellToPlayer
    Decode -->|'B' = Buy from Player| BuyFromPlayer
    
    Stock["Current Stock"] --> SellToPlayer
    Stock --> BuyFromPlayer
    MaxCap["Max Capacity"] --> SellToPlayer
    MaxCap --> BuyFromPlayer
```

**Implementation Details**:
- **Port Codes**: Position 0=QF, 1=RO, 2=NS. 'B' means port buys, 'S' means port sells [deployment/supabase/functions/list_known_ports/index.ts:91-110]().
- **Price Curve**: Uses `Math.sqrt()` on scarcity/need to create a non-linear price curve [deployment/supabase/functions/list_known_ports/index.ts:62-89]().
- **Base Prices**: QF=25, RO=10, NS=40 [deployment/supabase/functions/list_known_ports/index.ts:47-51]().

**Sources**: [deployment/supabase/functions/list_known_ports/index.ts:40-161]()

---

## Movement & Hyperspace Flow

The `move` function involves timed delays and complex state transitions.

### Diagram: Hyperspace State Machine

```mermaid
sequenceDiagram
    participant Client
    participant MoveFunc["move/index.ts"]
    participant DB[("PostgreSQL")]
    
    Client->>MoveFunc: POST /move (to_sector=5)
    MoveFunc->>DB: pgLoadCharacterContext()
    MoveFunc->>DB: pgStartHyperspace()
    Note over DB: ship.in_hyperspace = true
    MoveFunc->>DB: pgEmitCharacterEvent(movement.start)
    MoveFunc-->>Client: 200 OK (Request Accepted)
    
    Note over MoveFunc: Wait for MOVE_DELAY_SECONDS
    
    MoveFunc->>DB: pgFinishHyperspace()
    Note over DB: ship.current_sector = 5
    MoveFunc->>DB: pgMarkSectorVisited()
    MoveFunc->>DB: pgEmitCharacterEvent(movement.complete)
    MoveFunc->>DB: pgEmitMovementObservers()
```

**Key Move Constants**:
- **Base Delay**: `MOVE_DELAY_SECONDS_PER_TURN` (default 0.66s) [deployment/supabase/functions/move/index.ts:64-66]().
- **Local Map Radius**: Returns map data up to 4 hops away [deployment/supabase/functions/move/index.ts:68]().

**Sources**: [deployment/supabase/functions/move/index.ts:1-158](), [deployment/supabase/functions/_shared/pg_queries.ts:40-59]()

---

## Rate Limiting

Limits are enforced using the `check_and_increment_rate_limit` PostgreSQL function via `pgEnforceRateLimit` [deployment/supabase/functions/_shared/pg_queries.ts:154-174]().

**Common Limits**:
- **Default**: Configured in `RATE_LIMITS` constant [deployment/supabase/functions/_shared/pg_queries.ts:163]().
- **Public**: `enforcePublicRateLimit` uses the requester's IP address for unauthenticated endpoints like `login` [deployment/supabase/functions/login/index.ts:70-71]().

**Sources**: [deployment/supabase/functions/_shared/pg_queries.ts:147-174](), [deployment/supabase/functions/login/index.ts:68-90]()

---

# Page: Database Access Patterns

# Database Access Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg.ts](deployment/supabase/functions/_shared/pg.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/_shared/weave.ts](deployment/supabase/functions/_shared/weave.ts)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/migrations/20251201000100_runtime_config_and_combat_fn.sql](deployment/supabase/migrations/20251201000100_runtime_config_and_combat_fn.sql)
- [deployment/supabase/migrations/20251201000200_combat_fn_add_auth_headers.sql](deployment/supabase/migrations/20251201000200_combat_fn_add_auth_headers.sql)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)
- [src/gradientbang/utils/api_client.py](src/gradientbang/utils/api_client.py)
- [src/gradientbang/utils/summary_formatters.py](src/gradientbang/utils/summary_formatters.py)
- [src/gradientbang/utils/supabase_client.py](src/gradientbang/utils/supabase_client.py)

</details>



This document describes the database access patterns used in Gradient Bang's backend edge functions. It covers the dual-client architecture, connection management strategies, performance optimization techniques, and common query patterns.

For information about the database schema itself, see **4.3 Database Schema**. For event emission patterns that interact with the database, see **4.4 Event Emission & Distribution**.

---

## Overview: Dual Database Access Architecture

Gradient Bang uses **two distinct database access patterns** within the same Supabase PostgreSQL backend:

1.  **Direct SQL via Deno Postgres Client** - Used for latency-critical operations and complex joins. This uses the `deno-postgres` library to communicate directly with the database via a connection pooler.
2.  **Supabase Client (REST API)** - Used for standard CRUD, convenience, and type safety in non-critical paths or where existing PostgREST logic is required (like combat).

This hybrid approach optimizes for performance where it matters most while maintaining developer productivity elsewhere.

**Sources:**
- [deployment/supabase/functions/_shared/pg_queries.ts:1-6]()
- [deployment/supabase/functions/move/index.ts:80-81]()
- [deployment/supabase/functions/_shared/pg.ts:1-7]()

---

## Access Pattern Decision Matrix

The choice between direct SQL and Supabase client follows these guidelines:

| Operation Type | Access Method | Reason |
| :--- | :--- | :--- |
| Movement (`move`) | Direct SQL | Latency-sensitive, requires pooling during hyperspace delays [deployment/supabase/functions/move/index.ts:81-82]() |
| Character join (`join`) | Direct SQL | Performance-critical; parallelizes ship, link, and knowledge writes [deployment/supabase/functions/join/index.ts:114-115]() |
| Combat operations | Supabase Client | Reuses complex shared REST-based logic and participant loaders [deployment/supabase/functions/join/index.ts:113-114]() |
| Ship Listing | Supabase Client | Standard multi-table lookup (`characters`, `corporation_ships`, `ship_instances`) [deployment/supabase/functions/list_user_ships/index.ts:122-180]() |
| Rate Limiting | Direct SQL | Atomic check-and-increment via `check_and_increment_rate_limit` function [deployment/supabase/functions/_shared/pg_queries.ts:165-168]() |

Title: Dual Database Access Architecture
```mermaid
graph TB
    EdgeFunction["Edge Function Entry Point"]
    DecisionPoint{"Latency Critical?"}
    PgClient["Direct SQL<br/>(pg_queries.ts)"]
    SupabaseClient["Supabase Client<br/>(REST API)"]
    
    EdgeFunction --> DecisionPoint
    DecisionPoint -->|"Yes:<br/>move, join"| PgClient
    DecisionPoint -->|"No:<br/>combat, list_user_ships"| SupabaseClient
    
    PgClient --> PgPool["PostgreSQL<br/>Connection Pool"]
    SupabaseClient --> PostgREST["PostgREST<br/>REST API Layer"]
    
    PgPool --> Database[("PostgreSQL<br/>Database")]
    PostgREST --> Database
```
**Sources:**
- [deployment/supabase/functions/move/index.ts:80-81]()
- [deployment/supabase/functions/join/index.ts:113-114]()
- [deployment/supabase/functions/list_user_ships/index.ts:122-126]()

---

## Direct SQL Access (pg_queries.ts)

### Connection Management and Pooling

Direct SQL access uses the `deno-postgres` client. To optimize resource usage, the system implements a global connection pool with a size of 3 [deployment/supabase/functions/_shared/pg.ts:7-9](). The `acquirePgClient` function is the primary entry point for obtaining a connection [deployment/supabase/functions/_shared/pg.ts:29-31]().

Title: Direct SQL Connection Lifecycle
```mermaid
sequenceDiagram
    participant EdgeFunction
    participant acquirePgClient
    participant Pool
    participant PostgreSQL
    
    EdgeFunction->>acquirePgClient: acquirePgClient()
    acquirePgClient->>Pool: connect()
    Pool->>PostgreSQL: Acquire physical connection
    PostgreSQL-->>Pool: Connection handle
    Pool-->>EdgeFunction: PoolClient instance
    
    Note over EdgeFunction,PostgreSQL: Perform queries (queryObject, queryArray)
    
    EdgeFunction->>PostgreSQL: SELECT/UPDATE/INSERT
    PostgreSQL-->>EdgeFunction: Result rows
    
    EdgeFunction->>Pool: client.release()
    Note over Pool: Connection returned to pool
```
**Sources:**
- [deployment/supabase/functions/_shared/pg.ts:21-31]()
- [deployment/supabase/functions/move/index.ts:160-161]()

### Key Functions in pg_queries.ts

The `pg_queries.ts` module provides optimized query functions for performance-critical operations:

| Function | Purpose |
| :--- | :--- |
| `pgLoadCharacterContext` | Loads character, ship, definition, and rate limit status in a single query [deployment/supabase/functions/_shared/pg_queries.ts:311-325]() |
| `pgUpdateShipState` | Updates ship coordinates and credits atomically [deployment/supabase/functions/join/index.ts:169-173]() |
| `pgEnforceRateLimit` | Executes the `check_and_increment_rate_limit` DB function [deployment/supabase/functions/_shared/pg_queries.ts:165-168]() |
| `pgBuildStatusPayload` | Aggregates ship and character data for client synchronization [deployment/supabase/functions/join/index.ts:199-204]() |

### BigInt Type Conversion

`deno-postgres` returns `int8` columns as JavaScript `BigInt` objects. Since `BigInt` cannot be natively serialized to JSON, the `convertBigInts` helper recursively converts them to Numbers [deployment/supabase/functions/_shared/pg_queries.ts:29-50]().

---

## Optimized Query Patterns

### Single-Query Context Loading

The `pgLoadCharacterContext` function fetches multiple related entities (Character, Ship, ShipDefinition) in a single database round trip using subqueries or joins [deployment/supabase/functions/_shared/pg_queries.ts:311-350]().

Title: Context Loading Data Flow
```mermaid
graph LR
    Input["character_id"]
    Query["pgLoadCharacterContext()"]
    subgraph "PostgreSQL"
        Table1[("characters")]
        Table2[("ship_instances")]
        Table3[("ship_definitions")]
    end
    Output["Context Object<br/>{character, ship, shipDefinition}"]

    Input --> Query
    Query --> Table1
    Query --> Table2
    Query --> Table3
    Table1 --> Output
    Table2 --> Output
    Table3 --> Output
```
**Sources:**
- [deployment/supabase/functions/_shared/pg_queries.ts:311-350]()
- [deployment/supabase/functions/move/index.ts:199-201]()

### Global Adjacency Caching

To optimize pathfinding, the system maintains a global adjacency cache in memory [deployment/supabase/functions/_shared/pg.ts:52-54](). This cache is warmed up on cold starts via `warmupAdjacencyCache` to ensure sector connectivity checks are non-blocking [deployment/supabase/functions/move/index.ts:66-66]().

**Sources:**
- [deployment/supabase/functions/_shared/pg.ts:61-77]()
- [deployment/supabase/functions/_shared/pg.ts:83-100]()

---

## Performance Optimization Techniques

### 1. Metadata Caching
Universe configuration (mega-port locations, fedspace regions) is cached with a 30-second TTL (`META_CACHE_TTL_MS`) to avoid repeated reads from the `universe_config` table [deployment/supabase/functions/_shared/pg_queries.ts:63-65]().

### 2. Trace-Driven Observability
All database operations are wrapped in `WeaveSpan` tracing to monitor query latency and identify bottlenecks [deployment/supabase/functions/_shared/weave.ts:19-23]().

Title: Trace-Instrumented Join Operation
```mermaid
sequenceDiagram
    participant join as join/index.ts
    participant trace as weave.ts
    participant pg as pg_queries.ts

    join->>trace: span("load_character_context")
    join->>pg: pgLoadCharacterContext()
    pg-->>join: context
    join->>trace: end()

    join->>trace: span("update_ship_state")
    join->>pg: pgUpdateShipState()
    pg-->>join: void
    join->>trace: end()
```
**Sources:**
- [deployment/supabase/functions/join/index.ts:120-131]()
- [deployment/supabase/functions/join/index.ts:163-173]()
- [deployment/supabase/functions/_shared/weave.ts:69-97]()

### 3. Parallelized Writes
The `join` function parallelizes three independent database writes—ship state, character-ship link, and map knowledge—using `Promise.all` to reduce overall latency [deployment/supabase/functions/join/index.ts:168-182]().

---

## Connection Lifecycle Patterns

### Pattern 1: Connection Release During Delays
In the `move` function, the database connection is released before the "hyperspace delay" (simulated travel time) and re-acquired afterward [deployment/supabase/functions/move/index.ts:160-161](). This prevents long-running travel tasks from exhausting the connection pool.

### Pattern 2: Bulk Recipient Insertion
The `record_event_with_recipients` SQL function handles bulk insertion of event recipients. It excludes corp members from individual recipient rows if a `corp_id` is provided, preventing duplicate delivery for players who match both direct and corporation broadcast rules [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql:47-76]().

**Sources:**
- [deployment/supabase/functions/move/index.ts:160-161]()
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql:47-76]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/functions/_shared/fedspace.ts](deployment/supabase/functions/_shared/fedspace.ts)
- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/character_create/index.ts](deployment/supabase/functions/character_create/index.ts)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/functions/user_character_create/index.ts](deployment/supabase/functions/user_character_create/index.ts)
- [deployment/supabase/migrations/20260220000000_quest_system.sql](deployment/supabase/migrations/20260220000000_quest_system.sql)
- [deployment/supabase/migrations/20260221000000_sparrow_starter_ship.sql](deployment/supabase/migrations/20260221000000_sparrow_starter_ship.sql)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)
- [deployment/supabase/migrations/20260326000000_add_parhelion_seeker.sql](deployment/supabase/migrations/20260326000000_add_parhelion_seeker.sql)
- [deployment/supabase/migrations/20260327000000_ship_descriptions.sql](deployment/supabase/migrations/20260327000000_ship_descriptions.sql)
- [deployment/supabase/migrations/20260327010000_ship_balance_adjustments.sql](deployment/supabase/migrations/20260327010000_ship_balance_adjustments.sql)
- [docs/ship-descriptions.md](docs/ship-descriptions.md)

</details>



This document describes the PostgreSQL database schema used by Gradient Bang. The schema consists of core tables that store game state including characters, ships, universe structure, trading ports, corporations, and event history.

For information about database access patterns and query optimization, see [Database Access Patterns](4.2). For event emission logic, see [Event Emission & Distribution](4.4).

---

## Overview

Gradient Bang uses PostgreSQL (via Supabase) as its primary data store. The schema is designed to support:

- **Persistent Game State**: Character progression, ship inventory, sector exploration.
- **Real-Time Multiplayer**: Corporation membership, sector occupancy, garrison ownership.
- **Event Sourcing**: Complete audit trail of all game actions via the `events` table.
- **Dynamic Universe**: 5000+ sectors with ports, warps, and player-generated content.

The schema uses a mix of normalized relational tables and denormalized JSONB columns for flexibility. Critical paths (like `move` and `join`) use direct SQL queries via the Deno Postgres client for performance, while other operations use the Supabase REST client.

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:1-50](), [deployment/supabase/functions/_shared/pg.ts:1-20]()

---

## Core Entity Tables

### Characters Table

The `characters` table stores player and NPC character state. Each character is linked to exactly one ship via `current_ship_id`.

**Key Columns:**

| Column | Type | Description |
|--------|------|-------------|
| `character_id` | UUID | Primary key. |
| `name` | TEXT | Display name. |
| `current_ship_id` | UUID | Foreign key to `ship_instances`. |
| `credits_in_megabank` | BIGINT | Credits stored in mega-port bank. |
| `map_knowledge` | JSONB | Personal exploration data. |
| `player_metadata` | JSONB | Player type, display name, bot config. |
| `first_visit` | TIMESTAMPTZ | Registration timestamp. |
| `last_active` | TIMESTAMPTZ | Last action timestamp. |
| `corporation_id` | UUID | Foreign key to `corporations` (nullable). |
| `corporation_joined_at` | TIMESTAMPTZ | Corp membership timestamp. |

**JSONB Schema for `map_knowledge`:**

```json
{
  "total_sectors_visited": 42,
  "sectors_visited": {
    "0": {
      "adjacent_sectors": [1, 2, 3],
      "last_visited": "2025-01-15T12:00:00Z",
      "position": [0, 0],
      "port": {"code": "BSS", "mega": true},
      "source": "player"
    }
  },
  "current_sector": 0,
  "last_update": "2025-01-15T12:00:00Z"
}
```

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:180-209](), [deployment/supabase/functions/_shared/map.ts:83-88](), [deployment/supabase/functions/_shared/status.ts:10-21]()

---

### Ship Instances Table

The `ship_instances` table stores individual ship state. Ships can be owned by characters, corporations, or be unowned (derelict).

**Key Columns:**

| Column | Type | Description |
|--------|------|-------------|
| `ship_id` | UUID | Primary key. |
| `owner_id` | UUID | Generic owner ID (character or corp). |
| `owner_type` | TEXT | `"character"`, `"corporation"`, or `"unowned"`. |
| `owner_character_id` | UUID | Denormalized character ID for fast lookups. |
| `owner_corporation_id` | UUID | Denormalized corporation ID for fast lookups. |
| `ship_type` | TEXT | Foreign key to `ship_definitions`. |
| `ship_name` | TEXT | Custom name (nullable). |
| `current_sector` | INTEGER | Current location. |
| `in_hyperspace` | BOOLEAN | Movement lock flag. |
| `credits` | BIGINT | Ship's credit balance. |
| `cargo_qf` | INTEGER | Quantum foam cargo. |
| `cargo_ro` | INTEGER | Retro organics cargo. |
| `cargo_ns` | INTEGER | Neuro symbolics cargo. |
| `current_warp_power` | INTEGER | Remaining movement power. |
| `current_shields` | INTEGER | Current shield strength. |
| `current_fighters` | INTEGER | Current fighter count. |

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:211-236](), [deployment/supabase/functions/_shared/status.ts:23-43]()

---

### Ship Definitions Table

The `ship_definitions` table stores ship type templates defining base stats and balance adjustments.

**Key Columns:**

| Column | Type | Description |
|--------|------|-------------|
| `ship_type` | TEXT | Primary key (e.g., `"sparrow_scout"`). |
| `warp_power_capacity` | INTEGER | Maximum warp power. |
| `shields` | INTEGER | Maximum shield strength. |
| `fighters` | INTEGER | Maximum fighter capacity. |
| `base_value` | BIGINT | Ship cost for trade-ins. |
| `turns_per_warp` | INTEGER | Movement agility (turns required to jump). |

**Sources:** [deployment/supabase/functions/user_character_create/index.ts:65-70](), [deployment/supabase/functions/character_create/index.ts:33-38](), [deployment/supabase/migrations/20260327010000_ship_balance_adjustments.sql:3-19]()

---

## Universe Structure Tables

### Universe Structure Table

The `universe_structure` table defines the game map. Each row represents one sector in the 5000-sector universe.

**Key Columns:**

| Column | Type | Description |
|--------|------|-------------|
| `sector_id` | INTEGER | Primary key. |
| `region` | TEXT | Named region (e.g., "Federation Space"). |
| `warps` | JSONB | Array of warp connections. |

**JSONB Schema for `warps`:**
```json
[
  {"to": 1, "two_way": true, "hyperlane": false}
]
```

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:136-140](), [deployment/supabase/functions/_shared/map.ts:20-24]()

---

### Ports Table

The `ports` table stores trading port data. Prices are calculated dynamically based on stock.

**Key Columns:**

| Column | Type | Description |
|--------|------|-------------|
| `port_id` | INTEGER | Primary key. |
| `port_code` | TEXT | Three-letter code (e.g., "BSS") indicating buy/sell behavior. |
| `stock_qf` | INTEGER | Current quantum foam stock. |
| `stock_ro` | INTEGER | Current retro organics stock. |
| `stock_ns` | INTEGER | Current neuro symbolics stock. |

**Sources:** [deployment/supabase/functions/trade/index.ts:28-30](), [deployment/supabase/functions/_shared/trading.ts:23-25]()

---

## Quest System Tables

The quest system uses a set of tables to track progress through multi-step objectives.

### Quest Definitions
- `quest_definitions`: Top-level quest info (`code`, `name`, `assign_on_creation`, `is_repeatable`).
- `quest_step_definitions`: Sequential steps within a quest (`eval_type`, `event_types`, `target_value`, `payload_filter`).
- `quest_event_subscriptions`: Maps event types to steps for O(1) trigger lookups during event processing.

### Player Progress
- `player_quests`: Tracks which quests a player has started and overall status (`active`, `completed`, `claimed`).
- `player_quest_steps`: Progress on individual steps (`current_value`, `unique_values` for `unique_count` evaluations).
- `quest_progress_events`: Idempotency tracking to prevent double-counting events toward quest progress.

**Sources:** [deployment/supabase/migrations/20260220000000_quest_system.sql:12-96]()

---

## Event System Tables

### Events Table

Stores the audit trail of all game actions.

**Key Columns:**

| Column | Type | Description |
|--------|------|-------------|
| `event_id` | BIGINT | Primary key. |
| `event_type` | TEXT | Type (e.g., `"character.moved"`, `"trade.executed"`). |
| `scope` | TEXT | Distribution scope (`"direct"`, `"sector"`, `"corp"`, `"broadcast"`). |
| `actor_character_id` | UUID | Who initiated the action. |
| `payload` | JSONB | Event data. |
| `request_id` | UUID | Correlation ID for RPCs. |

**Sources:** [deployment/supabase/functions/_shared/events.ts:9-17](), [deployment/supabase/functions/_shared/observers.ts:138-148]()

---

### Event Recipients Table

Implements the fanout pattern for event delivery.

**Key Columns:**

| Column | Type | Description |
|--------|------|-------------|
| `event_id` | BIGINT | Foreign key to `events`. |
| `character_id` | UUID | Recipient character. |
| `reason` | TEXT | Why they received it (e.g., `"sector_snapshot"`, `"garrison_owner"`). |

**Sources:** [deployment/supabase/functions/_shared/observers.ts:128-133](), [deployment/supabase/functions/_shared/observers.ts:200-208](), [deployment/supabase/functions/_shared/events.ts:45-97]()

---

## Entity Relationship Diagram

```mermaid
erDiagram
    "characters" ||--o{ "ship_instances" : "current_ship_id"
    "characters" ||--o{ "player_quests" : "player_id"
    "ship_instances" ||--|| "ship_definitions" : "ship_type"
    "ship_instances" }o--|| "universe_structure" : "current_sector"
    "universe_structure" ||--o| "ports" : "sector_id"
    "player_quests" ||--o{ "player_quest_steps" : "player_quest_id"
    "quest_definitions" ||--o{ "quest_step_definitions" : "quest_id"
    "events" ||--o{ "event_recipients" : "event_id"
    "event_recipients" }o--|| "characters" : "character_id"
```

**Sources:** [deployment/supabase/migrations/20260220000000_quest_system.sql:12-81](), [deployment/supabase/functions/_shared/pg_queries.ts:180-236]()

---

## Code Entity Mapping

This diagram maps system concepts to specific database access code and table identifiers.

```mermaid
graph TB
    subgraph "Code Entity Space"
        pgLoadCharacter["pgLoadCharacter()"]
        pgLoadShip["pgLoadShip()"]
        pgEmitCharacterEvent["pgEmitCharacterEvent()"]
        pgBuildSectorSnapshot["pgBuildSectorSnapshot()"]
        pgLoadCharacterContext["pgLoadCharacterContext()"]
    end

    subgraph "Database Table Space"
        T_CHAR["Table: characters"]
        T_SHIP["Table: ship_instances"]
        T_EVENT["Table: events"]
        T_RECP["Table: event_recipients"]
        T_UNIV["Table: universe_structure"]
        T_SDEF["Table: ship_definitions"]
    end

    pgLoadCharacter --> T_CHAR
    pgLoadShip --> T_SHIP
    pgEmitCharacterEvent --> T_EVENT
    pgEmitCharacterEvent --> T_RECP
    pgBuildSectorSnapshot --> T_UNIV
    pgBuildSectorSnapshot --> T_SHIP
    pgLoadCharacterContext --> T_CHAR
    pgLoadCharacterContext --> T_SHIP
    pgLoadCharacterContext --> T_SDEF
```

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:180-211](), [deployment/supabase/functions/_shared/pg_queries.ts:51-54](), [deployment/supabase/functions/_shared/pg_queries.ts:719-750](), [deployment/supabase/functions/move/index.ts:199-207]()

---

## Data Flow: Character Creation

When a new character is created, several tables are populated atomically to establish the initial state, including spawning the character in a designated Fedspace sector.

```mermaid
sequenceDiagram
    participant EF as "user_character_create"
    participant T_CHAR as "characters"
    participant T_SHIP as "ship_instances"
    participant T_LINK as "user_characters"
    participant T_UNIV as "universe_config"
    
    EF->>EF: validateDisplayName()
    EF->>T_UNIV: loadUniverseMeta()
    EF->>EF: pickSpawnSector()
    EF->>T_CHAR: INSERT (name, map_knowledge)
    EF->>T_SHIP: INSERT (owner_id, ship_type, start_sector)
    EF->>T_CHAR: UPDATE (current_ship_id)
    EF->>T_LINK: INSERT (user_id, character_id)
```

**Sources:** [deployment/supabase/functions/user_character_create/index.ts:155-250](), [deployment/supabase/functions/character_create/index.ts:105-230](), [deployment/supabase/functions/_shared/fedspace.ts:224-240]()

---

## Technical Access Patterns

### BigInt Handling
PostgreSQL `int8` columns are returned as `BigInt` in Deno. The `convertBigInts` helper recursively converts these to `number` for JSON serialization.
**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:29-50]()

### Rate Limiting
The system uses a database function `check_and_increment_rate_limit` to atomically manage per-character request quotas for endpoints like `move` and `join`.
**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:154-174](), [deployment/supabase/functions/move/index.ts:210-218]()

### Map Knowledge Merging
Map knowledge is stored as JSONB. When a player is in a corporation, `mergeMapKnowledge` combines personal exploration with the corporation's shared data during sector updates.
**Sources:** [deployment/supabase/functions/_shared/map.ts:151-211]()

---

# Page: Event Emission & Distribution

# Event Emission & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/functions/_shared/events.ts](deployment/supabase/functions/_shared/events.ts)
- [deployment/supabase/functions/_shared/map.ts](deployment/supabase/functions/_shared/map.ts)
- [deployment/supabase/functions/_shared/status.ts](deployment/supabase/functions/_shared/status.ts)
- [deployment/supabase/functions/event_query/index.ts](deployment/supabase/functions/event_query/index.ts)
- [deployment/supabase/functions/events_since/index.ts](deployment/supabase/functions/events_since/index.ts)
- [deployment/supabase/functions/list_known_ports/index.ts](deployment/supabase/functions/list_known_ports/index.ts)
- [deployment/supabase/functions/local_map_region/index.ts](deployment/supabase/functions/local_map_region/index.ts)
- [deployment/supabase/functions/path_with_region/index.ts](deployment/supabase/functions/path_with_region/index.ts)
- [deployment/supabase/functions/plot_course/index.ts](deployment/supabase/functions/plot_course/index.ts)
- [deployment/supabase/functions/tests/event_deduplication_test.ts](deployment/supabase/functions/tests/event_deduplication_test.ts)
- [deployment/supabase/functions/trade/index.ts](deployment/supabase/functions/trade/index.ts)
- [deployment/supabase/migrations/20260302000000_fix_event_deduplication.sql](deployment/supabase/migrations/20260302000000_fix_event_deduplication.sql)
- [deployment/supabase/migrations/20260414000000_record_event_exclude_corp_ship_pseudo_chars.sql](deployment/supabase/migrations/20260414000000_record_event_exclude_corp_ship_pseudo_chars.sql)

</details>



This document describes how the game server emits state change events and distributes them to connected clients. All gameplay actions (movement, trading, combat, etc.) generate events that are written to the database with calculated recipient lists, then delivered to clients via HTTP polling.

**Scope**: This page covers event emission, recipient calculation, storage, and delivery mechanisms.

---

## System Architecture

The event system operates on a **write-once, fan-out distribution** model. When an edge function performs a state change (e.g., moving a ship, executing a trade), it emits one or more events. Each event is written to the database with a calculated list of recipients, then clients poll to retrieve their pending events.

### Architecture Overview: Logic to Implementation
The following diagram maps high-level event concepts to specific code entities in the Supabase edge functions and database schema.

```mermaid
graph TB
    subgraph "Edge Functions [deployment/supabase/functions/]"
        MoveFunc["move/index.ts"]
        TradeFunc["trade/index.ts"]
        JoinFunc["join/index.ts"]
    end
    
    subgraph "Emission Layer [_shared/events.ts]"
        PgEmitChar["pgEmitCharacterEvent"]
        EmitChar["emitCharacterEvent"]
        EmitSector["emitSectorEvent"]
        RecordEvent["recordEventWithRecipients"]
    end
    
    subgraph "Recipient Calc [_shared/pg_queries.ts & _shared/visibility.ts]"
        ComputeSector["computeSectorVisibilityRecipients"]
        ComputeCorp["pgComputeCorpMemberRecipients"]
        EmitObservers["pgEmitMovementObservers"]
    end
    
    subgraph "Storage [PostgreSQL]"
        EventsTable["public.events"]
        RPCFunc["public.record_event_with_recipients()"]
    end
    
    subgraph "Delivery"
        EventsSince["events_since/index.ts"]
        EventQuery["event_query/index.ts"]
    end
    
    MoveFunc -->|"emits movement.start"| PgEmitChar
    TradeFunc -->|"emits trade.executed"| EmitChar
    JoinFunc -->|"emits status.snapshot"| PgEmitChar
    
    PgEmitChar --> RecordEvent
    EmitChar --> RecordEvent
    EmitSector --> ComputeSector
    
    ComputeSector --> RecordEvent
    ComputeCorp --> RecordEvent
    EmitObservers --> PgEmitChar
    
    RecordEvent --> RPCFunc
    RPCFunc --> EventsTable
    
    EventsTable --> EventsSince
    EventsTable --> EventQuery
```
**Sources:** [deployment/supabase/functions/_shared/events.ts:1-206](), [deployment/supabase/functions/_shared/pg_queries.ts:1258-1320](), [deployment/supabase/functions/trade/index.ts:19-25]()

---

## Event Emission Functions

### Core Emission API

All event emission goes through these primary functions. The system favors `pg`-prefixed functions for performance as they use direct PostgreSQL clients rather than the Supabase REST API.

| Function | Location | Purpose |
|----------|----------|---------|
| `recordEventWithRecipients` | [_shared/events.ts:47-108]() | Core wrapper that calls the `record_event_with_recipients` SQL RPC. |
| `recordBroadcastByCorp` | [_shared/events.ts:179-241]() | Emits multi-recipient events partitioned by corp affiliation to ensure correct merging. |
| `emitCharacterEvent` | [_shared/events.ts:142-206]() | Higher-level helper to emit an event to a character and optional additional recipients. |
| `pgEmitCharacterEvent` | [_shared/pg_queries.ts:1258-1320]() | PG-client version of `emitCharacterEvent` for high-performance direct SQL access. |

**Sources:** [deployment/supabase/functions/_shared/events.ts:47-241](), [deployment/supabase/functions/_shared/pg_queries.ts:1258-1320]()

---

### Event Emission Flow

When an edge function needs to emit an event, it follows this sequence to ensure atomicity and correct recipient targeting.

```mermaid
sequenceDiagram
    participant EdgeFunc as "Edge Function (move, trade, etc)"
    participant EmitFunc as "pgEmitCharacterEvent"
    participant RecipCalc as "pgComputeCorpMemberRecipients"
    participant RecordFunc as "recordEventWithRecipients"
    participant RPC as "record_event_with_recipients (SQL RPC)"
    participant DB as "PostgreSQL (events table)"
    
    EdgeFunc->>RecipCalc: "Get corp members if applicable"
    RecipCalc-->>EdgeFunc: "Return recipient list"
    EdgeFunc->>EmitFunc: "Call with event_type, payload"
    EmitFunc->>RecordFunc: "Pass recipients + payload"
    RecordFunc->>RPC: "Execute RPC call"
    RPC->>DB: "INSERT INTO events (multiple rows)"
    DB-->>EdgeFunc: "Complete"
```
**Sources:** [deployment/supabase/functions/_shared/events.ts:47-108](), [deployment/supabase/functions/_shared/pg_queries.ts:1258-1320](), [deployment/supabase/migrations/20260414000000_record_event_exclude_corp_ship_pseudo_chars.sql:28-152]()

---

## Recipient Calculation

Events use **denormalized fanout**: a single logical event is written as multiple rows in the `events` table—one for each recipient. This allows simple, high-performance polling indexed by `recipient_character_id`.

### Recipient Rules

| Recipient Type | Logic | Source |
|----------------|-------|--------|
| **Direct** | The primary actor or subject of the event. | [deployment/supabase/functions/_shared/events.ts:89-89]() |
| **Corporation** | All active members of the actor's corporation. | [deployment/supabase/functions/_shared/events.ts:117-148]() |
| **Sector Observers** | Calculated via visibility rules (e.g., same sector, non-stealthed). | [deployment/supabase/functions/_shared/events.ts:4-7]() |

### The "Corp-Ship" Pseudo-Character Fix
Corporation-owned ships are registered as pseudo-characters where `character_id = ship_id`. To prevent duplicate delivery when a poller (like a bot) requests events for both its character and its corporation, the `record_event_with_recipients` RPC merges individual and corporation delivery into a single row.

**Sources:** [deployment/supabase/migrations/20260414000000_record_event_exclude_corp_ship_pseudo_chars.sql:5-19](), [deployment/supabase/functions/events_since/index.ts:197-204]()

---

## Event Storage & SQL RPC

The `record_event_with_recipients` SQL function is the central point of truth for event persistence. It handles the complexity of fan-out while ensuring recipients don't get duplicates.

### SQL Implementation Details
- **Individual Rows**: Inserted for recipients who are NOT part of the corporation delivery set. [deployment/supabase/migrations/20260414000000_record_event_exclude_corp_ship_pseudo_chars.sql:95-112]()
- **Corporation Row**: A single row is inserted with `corp_id` set. If the event subject is a corp member, their `character_id` is added to this row's `recipient_character_id` to allow unified polling. [deployment/supabase/migrations/20260414000000_record_event_exclude_corp_ship_pseudo_chars.sql:119-133]()
- **Broadcast Row**: A single row with `is_broadcast = TRUE` for global events. [deployment/supabase/migrations/20260414000000_record_event_exclude_corp_ship_pseudo_chars.sql:136-150]()

**Sources:** [deployment/supabase/migrations/20260414000000_record_event_exclude_corp_ship_pseudo_chars.sql:28-152]()

---

## Event Delivery via Polling

Clients retrieve events by polling the `events_since` edge function.

### Server-Side: `events_since`
The function `handleEventsSinceRequest` processes the poll:
1. **Resolve IDs**: Collects character IDs, ship IDs (pseudo-characters), and corp IDs to filter by. [deployment/supabase/functions/events_since/index.ts:128-136]()
2. **Fetch Events**: Queries the `events` table for rows matching any of the IDs where `id > since_event_id`. [deployment/supabase/functions/events_since/index.ts:151-157]()
3. **Normalization**: Returns a list of events and a `last_event_id` to be used as the cursor for the next poll. [deployment/supabase/functions/events_since/index.ts:161-166]()

### Async Tool Pattern: `event_query`
For complex historical searches (used by AI agents), the `event_query` function allows searching events by timestamp range, type, or metadata. It returns results directly and also emits an `event.query` event to the caller's character ID to notify connected WebSocket clients. [deployment/supabase/functions/event_query/index.ts:113-161]()

**Sources:** [deployment/supabase/functions/events_since/index.ts:120-167](), [deployment/supabase/functions/event_query/index.ts:179-187]()

---

## Summary of Key Entities

| Code Entity | Type | Role |
|-------------|------|------|
| `public.events` | Table | Denormalized storage of all events for all recipients. |
| `record_event_with_recipients` | SQL Function | Atomically handles fan-out and corp-member deduplication. |
| `events_since` | Edge Function | Endpoint for cursor-based event retrieval. |
| `event_query` | Edge Function | Endpoint for searching historical events. |
| `pgEmitCharacterEvent` | TS Function | Primary server-side entry point for recording new events. |

**Sources:** [deployment/supabase/migrations/20260414000000_record_event_exclude_corp_ship_pseudo_chars.sql:28-50](), [deployment/supabase/functions/events_since/index.ts:52-52](), [deployment/supabase/functions/event_query/index.ts:73-73](), [deployment/supabase/functions/_shared/pg_queries.ts:1258-1258]()

---

# Page: Rate Limiting & Concurrency

# Rate Limiting & Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/functions/_shared/auth.ts](deployment/supabase/functions/_shared/auth.ts)
- [deployment/supabase/functions/_shared/combat_events.ts](deployment/supabase/functions/_shared/combat_events.ts)
- [deployment/supabase/functions/_shared/combat_finalization.ts](deployment/supabase/functions/_shared/combat_finalization.ts)
- [deployment/supabase/functions/_shared/combat_resolution.ts](deployment/supabase/functions/_shared/combat_resolution.ts)
- [deployment/supabase/functions/_shared/combat_state.ts](deployment/supabase/functions/_shared/combat_state.ts)
- [deployment/supabase/functions/_shared/combat_types.ts](deployment/supabase/functions/_shared/combat_types.ts)
- [deployment/supabase/functions/_shared/email_validation.ts](deployment/supabase/functions/_shared/email_validation.ts)
- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/name_validation.ts](deployment/supabase/functions/_shared/name_validation.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/_shared/rate_limiting.ts](deployment/supabase/functions/_shared/rate_limiting.ts)
- [deployment/supabase/functions/combat_action/index.ts](deployment/supabase/functions/combat_action/index.ts)
- [deployment/supabase/functions/corporation_rename/index.ts](deployment/supabase/functions/corporation_rename/index.ts)
- [deployment/supabase/functions/deno.json](deployment/supabase/functions/deno.json)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/login/index.ts](deployment/supabase/functions/login/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/functions/register/index.ts](deployment/supabase/functions/register/index.ts)
- [deployment/supabase/functions/tests/combat_test.ts](deployment/supabase/functions/tests/combat_test.ts)
- [deployment/supabase/functions/tests/name_validation_test.ts](deployment/supabase/functions/tests/name_validation_test.ts)
- [deployment/supabase/functions/user_character_list/index.ts](deployment/supabase/functions/user_character_list/index.ts)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)

</details>



## Purpose and Scope

This page documents the rate limiting and concurrency control mechanisms in Gradient Bang's backend. The system is designed to prevent race conditions in a distributed environment using Supabase Edge Functions and PostgreSQL. It covers:

1.  **Rate Limiting System** - Per-character request throttling implemented at the database level.
2.  **Combat Concurrency (OCC)** - Optimistic Concurrency Control using "resolving locks" and version fencing.
3.  **Resource Locking** - Mechanisms for handling parallel trades, movements, and ship destruction.
4.  **Transaction Management** - Ensuring atomicity in complex operations like trading and combat finalization.

---

## Rate Limiting System

### Overview

Gradient Bang enforces rate limits to prevent API abuse and ensure fair gameplay. Limits are defined per endpoint and enforced within the PostgreSQL database using a dedicated function `check_and_increment_rate_limit`.

### Rate Limiting Architecture

**Diagram: Rate Limiting Flow**

```mermaid
graph TD
    subgraph "Edge_Function_Layer"
        EF["Edge Function (e.g., move/index.ts)"]
        PCRL["pgEnforceRateLimit"]
    end
    
    subgraph "Database_Layer_(PostgreSQL)"
        DBF["check_and_increment_rate_limit()"]
        RLT["rate_limits table"]
    end

    EF -->|"calls"| PCRL
    PCRL -->|"SQL Query"| DBF
    DBF -->|"checks/updates"| RLT
    DBF -->|"returns boolean"| PCRL
    PCRL -->|"throws RateLimitError if false"| EF
```
Sources: [deployment/supabase/functions/_shared/pg_queries.ts:154-174](), [deployment/supabase/functions/move/index.ts:195-215]()

### Implementation Details

Rate limits are configured in `constants.ts` and enforced via `pgEnforceRateLimit` in `pg_queries.ts`.

| Endpoint | Max Requests | Window (Seconds) | Source |
| :--- | :--- | :--- | :--- |
| `move` | 10 | 1 | [deployment/supabase/functions/_shared/pg_queries.ts:163-164]() |
| `combat_action` | 10 | 1 | [deployment/supabase/functions/combat_action/index.ts:103-104]() |
| `join` | 2 | 5 | [deployment/supabase/functions/join/index.ts:134-136]() |
| `default` | 10 | 1 | [deployment/supabase/functions/_shared/pg_queries.ts:163-164]() |

The `pgEnforceRateLimit` function [deployment/supabase/functions/_shared/pg_queries.ts:154-174]() calls the Postgres function with the character ID, endpoint name, and the rule's `max` and `window` parameters. If the limit is exceeded, it throws a `RateLimitError` [deployment/supabase/functions/_shared/pg_queries.ts:147-152]() which results in a `429 Too Many Requests` response [deployment/supabase/functions/move/index.ts:210-218]().

---

## Combat Concurrency & State Locking

Combat requires strict concurrency control because multiple players can submit actions simultaneously, and a "tick" runner resolves rounds independently.

### Optimistic Concurrency Control (OCC)
The system uses an `expected_last_updated` fence to prevent clobbering. When loading combat state via `loadCombatById` [deployment/supabase/functions/_shared/combat_state.ts:125-146](), the `last_updated` timestamp is captured. Any subsequent write via `persistCombatState` [deployment/supabase/functions/_shared/combat_state.ts:162-206]() uses the PostgreSQL RPC `cas_update_combat` to ensure the timestamp hasn't changed.

### The Resolving Lock
To prevent actions from being submitted while a round is being resolved, the system implements a "Resolving Lock" via the `resolving_started_at` field [deployment/supabase/functions/_shared/combat_types.ts:109]().

**Diagram: Combat Action vs. Resolution Lock**

```mermaid
sequenceDiagram
    participant TICK as combat_tick (Runner)
    participant DB as PostgreSQL (sector_contents)
    participant ACT as combat_action (Player)

    TICK->>DB: Load Combat (last_updated=T1)
    TICK->>TICK: Set resolving_started_at = Now
    TICK->>DB: persistCombatState (CAS T1)
    Note over DB: Lock Held
    
    ACT->>DB: Load Combat
    ACT->>ACT: isResolvingLockHeld() check
    ACT-->>ACT: THROW 409 Conflict
    
    TICK->>TICK: Resolve Round logic
    TICK->>DB: Clear resolving_started_at, update T2
    Note over DB: Lock Released
```
Sources: [deployment/supabase/functions/_shared/combat_resolution.ts:86-103](), [deployment/supabase/functions/combat_action/index.ts:225-231](), [deployment/supabase/functions/_shared/combat_state.ts:69-77]()

---

## Resource Locking & Safety

### Trade Serialization (Pessimistic Locking)
Trading involves updating port inventory and ship cargo. To prevent stock corruption (e.g., two players buying the last item simultaneously), the system uses database transactions with row-level locks (`FOR UPDATE`).

**Diagram: Trade Concurrency Control**

```mermaid
sequenceDiagram
    participant EF as trade/index.ts
    participant PG as PostgreSQL
    participant Port as "ports" table
    
    EF->>PG: BEGIN TRANSACTION
    EF->>PG: SELECT ... FROM ports WHERE sector_id = X FOR UPDATE
    Note over PG,Port: Port row is locked for this transaction
    EF->>EF: Validate Buy/Sell
    EF->>PG: UPDATE ports SET stock = stock - N
    EF->>PG: UPDATE ship_instances SET cargo = cargo + N
    EF->>PG: COMMIT
    Note over PG,Port: Lock released
```
Sources: [deployment/supabase/functions/trade/index.ts:70-71](), [deployment/supabase/functions/trade/index.ts:254-280]()

### Ship Destruction Safety
When a ship is destroyed mid-combat, the system must ensure salvage is captured exactly once and the ship is converted to an escape pod without race conditions.
1.  **Salvage Capture**: `captureSalvageForDefeatedShip` sets `salvage_captured = true` [deployment/supabase/functions/_shared/combat_finalization.ts:158-163]().
2.  **State Persistence**: The combat blob is persisted immediately after capture to ensure the flag is durable [deployment/supabase/functions/_shared/combat_finalization.ts:177-180]().
3.  **Canonical Update**: Only then is the ship converted to an escape pod in the `ship_instances` table [deployment/supabase/functions/_shared/combat_finalization.ts:187]().

---

## Data Consistency Patterns

### Parallel Writes in Join
The `join` endpoint optimizes performance by parallelizing non-dependent writes using `Promise.all`:
1.  Update ship state (sector/credits).
2.  Ensure character-ship link.
3.  Upsert map knowledge.

Sources: [deployment/supabase/functions/join/index.ts:168-182]()

### Actor Authorization
When a player (or AI agent) attempts to control a ship, the system validates the relationship between the `actor_character_id` and the target `character_id`.
*   **Self-Control**: Actor matches Character.
*   **Corp Control**: Actor is a member of the corporation that owns the ship [deployment/supabase/functions/move/index.ts:231-236]().
*   **Admin Override**: Bypasses checks for debugging [deployment/supabase/functions/move/index.ts:115]().

---

## Error Handling & Race Prevention

### Common Concurrency Errors

| Error Class | Status | Cause | Source |
| :--- | :--- | :--- | :--- |
| `RateLimitError` | 429 | Exceeded requests per window | [deployment/supabase/functions/_shared/pg_queries.ts:147-152]() |
| `CombatStateConflictError` | 409 | OCC CAS failure on combat state | [deployment/supabase/functions/_shared/combat_state.ts:153-160]() |
| `ActorAuthorizationError` | 403 | Unauthorized ship control attempt | [deployment/supabase/functions/_shared/pg_queries.ts:22]() |
| `JoinError` | 404 | Character not found during join | [deployment/supabase/functions/join/index.ts:25]() |

### Maintenance Mode
The system includes a global "Maintenance Mode" toggle. When `MAINTENANCE_MODE` is active, the `login` endpoint returns a `503 Service Unavailable` response [deployment/supabase/functions/login/index.ts:56-64](), preventing new sessions from being established during database migrations.

Sources:
- [deployment/supabase/functions/_shared/pg_queries.ts]()
- [deployment/supabase/functions/_shared/combat_state.ts]()
- [deployment/supabase/functions/_shared/combat_resolution.ts]()
- [deployment/supabase/functions/combat_action/index.ts]()
- [deployment/supabase/functions/join/index.ts]()
- [deployment/supabase/functions/login/index.ts]()

---

# Page: Quest System

# Quest System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/.ladle/useQuestControls.tsx](client/app/.ladle/useQuestControls.tsx)
- [client/app/src/components/QuestCompleteNotification.tsx](client/app/src/components/QuestCompleteNotification.tsx)
- [client/app/src/components/dialogs/QuestCodec.tsx](client/app/src/components/dialogs/QuestCodec.tsx)
- [client/app/src/components/panels/PlayerPanel.tsx](client/app/src/components/panels/PlayerPanel.tsx)
- [client/app/src/mocks/quest.mock.ts](client/app/src/mocks/quest.mock.ts)
- [client/app/src/stores/questSlice.ts](client/app/src/stores/questSlice.ts)
- [deployment/supabase/functions/_shared/fedspace.ts](deployment/supabase/functions/_shared/fedspace.ts)
- [deployment/supabase/functions/character_create/index.ts](deployment/supabase/functions/character_create/index.ts)
- [deployment/supabase/functions/quest_assign/index.ts](deployment/supabase/functions/quest_assign/index.ts)
- [deployment/supabase/functions/quest_status/index.ts](deployment/supabase/functions/quest_status/index.ts)
- [deployment/supabase/functions/user_character_create/index.ts](deployment/supabase/functions/user_character_create/index.ts)
- [deployment/supabase/migrations/20260220000000_quest_system.sql](deployment/supabase/migrations/20260220000000_quest_system.sql)
- [deployment/supabase/migrations/20260221000000_sparrow_starter_ship.sql](deployment/supabase/migrations/20260221000000_sparrow_starter_ship.sql)
- [deployment/supabase/migrations/20260306000000_quest_step_rewards.sql](deployment/supabase/migrations/20260306000000_quest_step_rewards.sql)
- [quest-data/tutorial-1.json](quest-data/tutorial-1.json)
- [quest-data/tutorial-2.json](quest-data/tutorial-2.json)

</details>



The Quest System in Gradient Bang is an event-driven framework that tracks player progress through sequential multi-step missions. It is deeply integrated with the game's event-distribution engine, allowing any game action (movement, trading, combat) to trigger quest advancement through Postgres-native evaluation.

## System Architecture

The quest system operates across three layers:
1.  **Database (Postgres):** Stores definitions, tracks player state, and executes the evaluation logic via triggers on the `events` table.
2.  **Edge Functions:** Handle manual actions like quest assignment (`quest_assign`), status fetching (`quest_status`), and reward claiming (`claim_quest_step_reward`).
3.  **Client (React/Zustand):** Provides the UI for tracking objectives, viewing narrative "Codecs," and displaying completion notifications.

### Data Flow: Event to Progress

```mermaid
graph TD
    subgraph "Game Logic"
        A["Edge Function (e.g., move)"] -- "Inserts" --> B["events Table"]
    end

    subgraph "Database Layer"
        B -- "Trigger: on_event_inserted" --> C["evaluate_quest_progress()"]
        C -- "Lookup" --> D["quest_event_subscriptions"]
        D -- "Match" --> E["quest_step_definitions"]
        E -- "Update" --> F["player_quest_steps"]
        F -- "Emit" --> G["quest.progress / quest.step_completed"]
    end

    subgraph "Client Layer"
        G -- "WebSocket / Polling" --> H["GameProvider"]
        H -- "Update Store" --> I["questSlice.ts"]
        I -- "UI Update" --> J["QuestCompleteNotification"]
    end
```
Sources: [deployment/supabase/migrations/20260220000000_quest_system.sql:1-5](), [deployment/supabase/migrations/20260306000000_quest_step_rewards.sql:37-61](), [client/app/src/stores/questSlice.ts:60-100]()

## Quest Definitions

Quests are defined as a series of sequential steps. Each step specifies an `eval_type` and a set of `event_types` it listens for. Quests can be automatically assigned on character creation via the `assign_on_creation` flag [deployment/supabase/migrations/20260220000000_quest_system.sql:17-17]().

### Evaluation Types
| Type | Description | Implementation |
| :--- | :--- | :--- |
| `count` | Increments progress by 1 for every matching event. | [deployment/supabase/migrations/20260306000000_quest_step_rewards.sql:116-117]() |
| `count_filtered` | Increments by 1 if the event payload matches a `payload_filter`. | [deployment/supabase/migrations/20260306000000_quest_step_rewards.sql:116-117]() |
| `aggregate` | Sums a specific numeric field from the event payload (e.g., trading profit). | [deployment/supabase/migrations/20260306000000_quest_step_rewards.sql:119-122]() |
| `unique_count` | Counts unique occurrences of a field (e.g., visiting different sectors). | [deployment/supabase/migrations/20260306000000_quest_step_rewards.sql:124-136]() |

### Example Definition (`tutorial-1.json`)
A quest step to earn trading profit uses the `aggregate` type to watch `trade.executed` events and sum the `profit` field.
[quest-data/tutorial-1.json:80-99]()

## Database Implementation

The core logic resides in `evaluate_quest_progress()`. This function is triggered whenever a new record is added to the `events` table.

### Subscription Routing
To maintain performance, the system uses a junction table `quest_event_subscriptions`. When an event occurs, the system only evaluates quest steps that have explicitly subscribed to that `event_type` [deployment/supabase/migrations/20260220000000_quest_system.sql:49-55]().

### Idempotency
To prevent double-counting progress (e.g., if a trigger runs twice or an event is re-processed), the system logs applied events in `quest_progress_events` using a unique constraint on `(event_id, player_id, step_id)` [deployment/supabase/migrations/20260220000000_quest_system.sql:86-94]().

### Code Entity Mapping: Database to Logic

```mermaid
classDiagram
    class quest_definitions {
        +UUID id
        +TEXT code
        +BOOLEAN assign_on_creation
    }
    class quest_step_definitions {
        +UUID id
        +INT step_index
        +TEXT eval_type
        +JSONB payload_filter
        +INT reward_credits
    }
    class player_quests {
        +UUID player_id
        +TEXT status
        +INT current_step_index
    }
    class player_quest_steps {
        +NUMERIC current_value
        +TIMESTAMPTZ completed_at
    }
    class evaluate_quest_progress {
        <<function>>
        +evaluate_payload_filter()
        +record_event_with_recipients()
    }

    quest_definitions "1" -- "*" quest_step_definitions
    player_quests "1" -- "*" player_quest_steps
    quest_step_definitions "1" -- "*" player_quest_steps
    evaluate_quest_progress ..> player_quest_steps : updates
```
Sources: [deployment/supabase/migrations/20260220000000_quest_system.sql:12-84](), [deployment/supabase/migrations/20260306000000_quest_step_rewards.sql:37-61]()

## Reward Claiming

Rewards in Gradient Bang are not automatically granted upon step completion. Instead:
1.  `evaluate_quest_progress` marks the step as completed in `player_quest_steps` [deployment/supabase/migrations/20260306000000_quest_step_rewards.sql:164-168]().
2.  An event `quest.step_completed` is emitted to the client, containing the `reward_credits` defined in the step [deployment/supabase/migrations/20260306000000_quest_step_rewards.sql:187-200]().
3.  The player must manually claim the reward. The `questSlice` tracks `reward_claimed` status per step [client/app/src/stores/questSlice.ts:129-139]().
4.  The backend verifies the step is complete and unclaimed before updating the character's credits via `reward_claimed_at` [deployment/supabase/migrations/20260306000000_quest_step_rewards.sql:28-31]().

## Client-Side State & UI

The frontend manages quest state via the `questSlice` in the Zustand store.

### State Management
The `questSlice` handles:
*   `setQuests`: Hydrates the store with quest data, often triggered by the `quest_status` edge function [client/app/src/stores/questSlice.ts:40-58]().
*   `updateQuestStepProgress`: Locally updates progress values when `quest.progress` events arrive [client/app/src/stores/questSlice.ts:60-69]().
*   `updateQuestStepCompleted`: Moves the quest to the next step, marks the previous as completed, and checks for "Codec" (narrative) metadata [client/app/src/stores/questSlice.ts:71-100]().

### Components
*   **QuestCompleteNotification:** A full-screen overlay that triggers when a quest or step is finished. It uses `questCompletionData` to display rewards and transition to the next objective [client/app/src/components/QuestCompleteNotification.tsx:14-88]().
*   **QuestCodec:** A narrative dialog briefing (e.g., from "Feddy the Support Bot"). It uses `say-text` actions to trigger Text-to-Speech (TTS) for the briefing pages [client/app/src/components/dialogs/QuestCodec.tsx:51-63]().
*   **PlayerPanel:** Displays high-level stats like `sectors_visited` which often correlate with exploration-based quests [client/app/src/components/panels/PlayerPanel.tsx:55-63]().

Sources: [client/app/src/stores/questSlice.ts:21-35](), [deployment/supabase/functions/quest_status/index.ts:112-254](), [client/app/src/components/QuestCompleteNotification.tsx:14-82]()

---

# Page: AI Agent System

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/gradientbang/pipecat_server/bot.py](src/gradientbang/pipecat_server/bot.py)
- [src/gradientbang/pipecat_server/subagents/task_agent.py](src/gradientbang/pipecat_server/subagents/task_agent.py)
- [src/gradientbang/pipecat_server/subagents/voice_agent.py](src/gradientbang/pipecat_server/subagents/voice_agent.py)
- [src/gradientbang/prompts/agents/voice_agent.md](src/gradientbang/prompts/agents/voice_agent.md)
- [src/gradientbang/prompts/base/how_to_load_info.md](src/gradientbang/prompts/base/how_to_load_info.md)
- [src/gradientbang/prompts/fragments/map_legend.md](src/gradientbang/prompts/fragments/map_legend.md)
- [src/gradientbang/tools/__init__.py](src/gradientbang/tools/__init__.py)
- [src/gradientbang/tools/schemas.py](src/gradientbang/tools/schemas.py)
- [src/gradientbang/utils/prompt_loader.py](src/gradientbang/utils/prompt_loader.py)
- [tests/integration/test_task_e2e.py](tests/integration/test_task_e2e.py)
- [tests/unit/test_summary_formatters.py](tests/unit/test_summary_formatters.py)
- [tests/unit/test_task_agent.py](tests/unit/test_task_agent.py)
- [tests/unit/test_voice_agent.py](tests/unit/test_voice_agent.py)
- [uv.lock](uv.lock)

</details>



This document provides a high-level overview of the AI agent architecture in Gradient Bang. The system facilitates real-time voice interaction between players and their ship's AI, alongside autonomous "Task Agents" capable of executing complex, multi-step operations across multiple ships.

For detailed technical specifications, refer to the child pages:
- [Voice Bot (VoiceTaskManager)](#5.1)
- [Task Agent](#5.2)
- [Multi-Ship Task Management](#5.3)
- [Tool Calling & Event Correlation](#5.4)
- [Pipecat Pipeline Configuration](#5.5)
- [NPC & Standalone Agent Runner](#5.6)

---

## Overview

Gradient Bang leverages the [Pipecat](https://github.com/pipecat-ai/pipecat) framework to build a low-latency, multimodal AI experience. The system is designed around an **Event-Driven Async Tool Pattern**, ensuring the AI never "hallucinates" game state by waiting for authoritative server events before confirming actions to the player [src/gradientbang/pipecat_server/subagents/task_agent.py:7-17]().

### Core Components

| Component | Class/Entity | Responsibility |
|-----------|--------------|----------------|
| **Voice Bot** | `VoiceAgent` | Manages the primary LLM pipeline for voice conversation, STT/TTS integration, and high-level task orchestration [src/gradientbang/pipecat_server/subagents/voice_agent.py:90-108](). |
| **Task Agent** | `TaskAgent` | Autonomous sub-agents that execute specific missions (e.g., "Explore 10 sectors") using a specialized toolset and state machine [src/gradientbang/pipecat_server/subagents/task_agent.py:1-6](). |
| **Event Relay** | `EventRelay` | A declarative routing engine that subscribes to game events and determines which should be summarized for the LLM or pushed to the UI [src/gradientbang/pipecat_server/subagents/voice_agent.py:107-108](). |
| **Agent Bus** | `AgentBus` | The internal communication backbone allowing the Voice Agent to "steer" or receive updates from multiple background Task Agents [src/gradientbang/subagents/bus.py:1-15](). |

**Sources:** [src/gradientbang/pipecat_server/subagents/voice_agent.py:90-108](), [src/gradientbang/pipecat_server/subagents/task_agent.py:1-6](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:42-54]()

---

## System Architecture

The following diagram illustrates how natural language voice input is transformed into game world actions and how the resulting game events are fed back into the AI's context.

### Natural Language to Code Entity Mapping
This diagram bridges the gap between user intent and the specific code entities responsible for execution.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserVoice["'Computer, take my corp ship to explore'"]
        BotVoice["'Affirmative, Commander. Prober-1 is moving.'"]
    end

    subgraph "Pipecat Pipeline (Code Entity Space)"
        STT["DeepgramSTTService"]
        TTS["CartesiaTTSService"]
        Main["VoiceAgent"]
        Bus["AgentBus"]
    end

    subgraph "Autonomous Execution"
        TA["TaskAgent (Corp Ship)"]
        Client["AsyncGameClient"]
    end

    subgraph "Game Server (Supabase)"
        RPC["Edge Functions (e.g. /move)"]
        DB[(PostgreSQL)]
    end

    UserVoice --> STT
    STT --> Main
    Main --> Bus
    Bus --> TA
    TA --> Client
    Client --> RPC
    RPC --> DB
    DB -.->|"event.emitted"| Client
    Client -.->|"BusTaskUpdateMessage"| Bus
    Bus -.-> Main
    Main --> TTS
    TTS --> BotVoice
```

**Sources:** [src/gradientbang/pipecat_server/bot.py:52-64](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:90-114](), [src/gradientbang/pipecat_server/subagents/task_agent.py:52-64]()

---

## Voice Interaction (VoiceAgent)

The `VoiceAgent` is the primary interface for the player. It uses a custom prompt [src/gradientbang/prompts/agents/voice_agent.md:1-20]() that defines its personality as a "Decommissioned Federation military AI" [src/gradientbang/pipecat_server/bot.py:109-114]().

- **Tool Dispatch:** It has access to high-level tools defined in `VOICE_TOOLS` [src/gradientbang/pipecat_server/subagents/voice_agent.py:55](), including `start_task` for delegating work [src/gradientbang/prompts/agents/voice_agent.md:88-97]().
- **Inference Gating:** To prevent the LLM from speaking over itself or reacting too quickly to rapid-fire events, it uses `PreLLMInferenceGate` and `PostLLMInferenceGate` [src/gradientbang/pipecat_server/bot.py:89-93]().
- **Context Management:** It supports automated context summarization to handle long-running sessions [src/gradientbang/pipecat_server/bot.py:65-68]().

For details, see [Voice Bot (VoiceTaskManager)](#5.1).

---

## Autonomous Task Execution (TaskAgent)

While the `VoiceAgent` handles the "front-end" conversation, the `TaskAgent` handles the "back-end" labor. It is a specialized `LLMAgent` that runs a tighter loop focused on goal completion [src/gradientbang/pipecat_server/subagents/task_agent.py:1-6]().

- **State Tracking:** Uses `_ResponseStateTracker` to monitor LLM response frames and control inference scheduling [src/gradientbang/pipecat_server/subagents/task_agent.py:140-160]().
- **Event Batching:** It uses `EVENT_BATCH_INFERENCE_DELAY` (1.0s) to coalesce multiple incoming events before triggering a new inference cycle [src/gradientbang/pipecat_server/subagents/task_agent.py:82]().
- **Hallucination Prevention:** It uses `ASYNC_TOOL_COMPLETIONS` to defer inference until a matching game event (e.g., `movement.complete`) arrives [src/gradientbang/pipecat_server/subagents/task_agent.py:96-120]().

For details, see [Task Agent](#5.2).

---

## Event Routing & Correlation

The system ensures that game events are routed to the correct agent and correlated with the tool calls that triggered them.

### Tool Call Correlation Diagram
This diagram shows how the system associates code-level tool calls with their resulting world events using `request_id`.

```mermaid
sequenceDiagram
    participant LLM as "VoiceAgent/TaskAgent"
    participant Tool as "tools/schemas.py"
    participant Client as "AsyncGameClient"
    participant Server as "Supabase Edge Functions"
    participant Relay as "EventRelay"

    LLM->>Tool: Call move(to_sector=42)
    Tool->>Client: rpc("move", payload)
    Note over Client: Generates request_id: "uuid-123"
    Client->>Server: POST /move {request_id: "uuid-123"}
    Server-->>Client: HTTP 200 {"status": "Executed"}
    Client-->>LLM: Returns immediate success
    Note over LLM: LLM waits for real event...
    
    Server->>Relay: Event: movement.complete {req_id: "uuid-123"}
    Relay->>Relay: Match req_id to pending tool
    Relay->>LLM: AppendFrame: "You arrived at sector 42"
    Note over LLM: LLM now narrates success
```

**Sources:** [src/gradientbang/pipecat_server/subagents/task_agent.py:96-120](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:122-125](), [src/gradientbang/tools/schemas.py:11-21]()

For details on how tools and events are linked, see [Tool Calling & Event Correlation](#5.4).

---

## Multi-Ship Management

The system allows a single player to control their own ship and up to three corporation ships concurrently [src/gradientbang/prompts/agents/voice_agent.md:109-114]().

- **Personal Ship:** Restricted to 1 active task slot [src/gradientbang/pipecat_server/subagents/voice_agent.py:67]().
- **Corp Ships:** Up to 3 concurrent task slots available across the corporation fleet [src/gradientbang/pipecat_server/subagents/voice_agent.py:66]().
- **Task Delegation:** The `VoiceAgent` uses `start_task` to spawn child `TaskAgent` instances [src/gradientbang/pipecat_server/subagents/voice_agent.py:119-121](). It tracks these children and counts active tasks to enforce limits [src/gradientbang/pipecat_server/subagents/voice_agent.py:173-182]().

For details, see [Multi-Ship Task Management](#5.3).

---

# Page: Voice Bot (VoiceTaskManager)

# Voice Bot (VoiceTaskManager)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/gradientbang/pipecat_server/bot.py](src/gradientbang/pipecat_server/bot.py)
- [src/gradientbang/pipecat_server/subagents/event_relay.py](src/gradientbang/pipecat_server/subagents/event_relay.py)
- [src/gradientbang/pipecat_server/subagents/voice_agent.py](src/gradientbang/pipecat_server/subagents/voice_agent.py)
- [src/gradientbang/prompts/agents/voice_agent.md](src/gradientbang/prompts/agents/voice_agent.md)
- [src/gradientbang/tools/__init__.py](src/gradientbang/tools/__init__.py)
- [src/gradientbang/tools/schemas.py](src/gradientbang/tools/schemas.py)
- [tests/unit/test_event_relay.py](tests/unit/test_event_relay.py)
- [tests/unit/test_voice_agent.py](tests/unit/test_voice_agent.py)
- [tests/unit/test_voice_relay_integration.py](tests/unit/test_voice_relay_integration.py)
- [uv.lock](uv.lock)

</details>



**Purpose**: `VoiceAgent` (orchestrated via the `VoiceTaskManager` system) is the central coordination entity that enables voice-driven gameplay. It bridges the Pipecat voice pipeline with the game server, handling bidirectional event relay via `EventRelay`, tool dispatch from LLM function calls, and multi-ship task orchestration.

## Architecture Overview

The voice bot architecture centers on `VoiceAgent`, which manages the player's conversation and ship operations. It utilizes an `AgentBus` for internal communication and an `EventRelay` to map game events into the LLM's context.

### System Position

```mermaid
graph TB
    subgraph "Pipecat Pipeline (bot.py)"
        STT["DeepgramSTTService"]
        RTVI["RTVIProcessor"]
        LLM_Service["LLMService"]
        TTS["CartesiaTTSService"]
    end
    
    subgraph "VoiceAgent Entity"
        VA["VoiceAgent<br/>subagents/voice_agent.py"]
        Relay["EventRelay<br/>subagents/event_relay.py"]
        Bus["AgentBus<br/>subagents/bus.py"]
    end
    
    subgraph "Game Server & Client"
        Client["AsyncGameClient<br/>utils/supabase_client.py"]
        Edge["Supabase Edge Functions"]
    end
    
    subgraph "Task Execution"
        TA_Player["TaskAgent<br/>(Personal Ship)"]
        TA_Corp["TaskAgent<br/>(Corp Ships 1-3)"]
    end
    
    STT --> RTVI
    RTVI <--> VA
    VA <--> LLM_Service
    LLM_Service --> TTS
    
    VA --> Relay
    Relay --> Client
    Client <--> Edge
    
    VA --> Bus
    Bus <--> TA_Player
    Bus <--> TA_Corp
    
    TA_Player --> Client
    TA_Corp --> Client
```

Sources: [src/gradientbang/pipecat_server/bot.py:194-265](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:90-108](), [src/gradientbang/pipecat_server/subagents/event_relay.py:10-29]()

## VoiceAgent Implementation

`VoiceAgent` inherits from `LLMAgent` and implements the `TaskStateProvider` protocol [src/gradientbang/pipecat_server/subagents/voice_agent.py:90-97](). It is responsible for the lifecycle of the player's voice session, including request ID tracking to correlate tool calls with resulting game events.

### Key Responsibilities
- **Request Tracking**: Maintains a cache of `request_id` values in `_voice_agent_request_ids` to identify which game events were triggered by the bot's own actions [src/gradientbang/pipecat_server/subagents/voice_agent.py:122-124]().
- **Task Management**: Orchestrates `TaskAgent` instances for the player ship and up to 3 corporation ships, enforcing `MAX_CORP_SHIP_TASKS` and `MAX_PERSONAL_SHIP_TASKS` [src/gradientbang/pipecat_server/subagents/voice_agent.py:66-67]().
- **Speaking State**: Tracks `_bot_speaking` and `_user_speaking` to implement cooldowns and gate deferred updates so task completions don't interrupt the bot's direct reply to the user [src/gradientbang/pipecat_server/subagents/voice_agent.py:133-140]().
- **Deferred Updates**: Batches non-critical updates (like task progress) using `_deferred_updates` to prevent flooding the LLM context during active speech [src/gradientbang/pipecat_server/subagents/voice_agent.py:152-160]().

### Lifecycle and Frames
The agent registers watchers for Pipecat frames to sync its internal state with the audio pipeline:
- `LLMFullResponseStartFrame` / `LLMFullResponseEndFrame`: Tracks when the LLM is generating text to manage `_llm_response_inflight` [src/gradientbang/pipecat_server/subagents/voice_agent.py:177-179]().
- `BotStartedSpeakingFrame` / `BotStoppedSpeakingFrame`: Tracks actual audio output to the user to manage `_bot_speaking` [src/gradientbang/pipecat_server/subagents/voice_agent.py:180-184]().

Sources: [src/gradientbang/pipecat_server/subagents/voice_agent.py:90-185](), [tests/unit/test_voice_agent.py:94-115]()

## Event Relay System

`EventRelay` is the bridge between the `AsyncGameClient` (which polls the server) and the `VoiceAgent`. It uses a declarative `EventConfig` to determine how every game event should be handled.

### Routing Rules
Each event type is mapped via `EVENT_CONFIGS` using the following logic:
- **AppendRule**: Determines if the event enters the LLM context (e.g., `DIRECT` for personal events, `LOCAL` for sector updates) [src/gradientbang/pipecat_server/subagents/event_relay.py:52-60]().
- **InferenceRule**: Determines if the event should trigger a new LLM response (e.g., `ALWAYS` for critical updates, `VOICE_AGENT` for the bot's own tool results) [src/gradientbang/pipecat_server/subagents/event_relay.py:62-70]().
- **Priority**: Metadata used to handle high-priority interruptions, such as combat starts (`Priority.HIGH`) [src/gradientbang/pipecat_server/subagents/event_relay.py:72-78]().

### Voice Summaries
To keep the conversation natural and context windows small, `EventRelay` transforms verbose JSON payloads into concise string summaries:
- `_summarize_chat`: Formats broadcasts and direct messages with embedded ID shortening [src/gradientbang/pipecat_server/subagents/event_relay.py:174-181]().
- `_summarize_ships_list`: Condenses fleet status into a few lines using `format_ship_summary_line` [src/gradientbang/pipecat_server/subagents/event_relay.py:194-213]().
- `_summarize_event_query`: Summarizes historical log lookups, indicating counts and filters used [src/gradientbang/pipecat_server/subagents/event_relay.py:135-151]().

Sources: [src/gradientbang/pipecat_server/subagents/event_relay.py:49-130](), [src/gradientbang/pipecat_server/subagents/event_relay.py:135-213](), [tests/unit/test_event_relay.py:158-172]()

## Tool Dispatch and Schemas

The voice bot uses a shared set of `FunctionSchema` definitions located in `src/gradientbang/tools/schemas.py`. These schemas are used by both the `VoiceAgent` (for direct actions) and `TaskAgent` (for autonomous steps).

### Tool Categories
- **Navigation**: `move`, `plot_course`, `local_map_region`, `path_with_region` [src/gradientbang/tools/schemas.py:11-101]().
- **Trading**: `trade`, `list_known_ports`, `salvage_collect`, `dump_cargo` [src/gradientbang/tools/schemas.py:105-199]().
- **Combat**: `combat_initiate`, `combat_action`, `ship_strategy` [src/gradientbang/tools/schemas.py:302-358]().
- **Task Control**: `start_task`, `stop_task`, `steer_task`, `query_task_progress` [src/gradientbang/tools/schemas.py:360-438]().

### Prompt Constraints
The `voice_agent.md` system prompt enforces strict "Tool Call Commitment." If the LLM says it will do something (e.g., "I'll start a task"), it **must** include the tool call in the same response [src/gradientbang/prompts/agents/voice_agent.md:36-46]().

### Confirmation Flow
Certain sensitive actions (like `leave_corporation`) utilize the `confirm_action` tool. The LLM is instructed to relay a warning, wait for verbal confirmation, and only then call `confirm_action` [src/gradientbang/prompts/agents/voice_agent.md:47-55]().

Sources: [src/gradientbang/tools/schemas.py:1-438](), [src/gradientbang/prompts/agents/voice_agent.md:1-135]()

## Multi-Ship Management

The `VoiceAgent` coordinates tasks across the player's personal ship and corporation ships. It maintains a strict sequential limit for the personal ship (1 task) but allows up to 3 concurrent tasks for corp ships [src/gradientbang/pipecat_server/subagents/voice_agent.py:66-67]().

```mermaid
graph LR
    subgraph "VoiceAgent (Orchestrator)"
        VA_Main["VoiceAgent<br/>subagents/voice_agent.py"]
        Lock["_locked_ships (Set)"]
    end
    
    subgraph "Task Slots"
        SlotP["Personal Ship Slot<br/>(MAX_PERSONAL_SHIP_TASKS=1)"]
        SlotC["Corp Ship Slots<br/>(MAX_CORP_SHIP_TASKS=3)"]
    end
    
    VA_Main --> SlotP
    VA_Main --> SlotC
    
    SlotP --> TA1["TaskAgent<br/>(Personal)"]
    SlotC --> TA2["TaskAgent<br/>(Corp A)"]
    SlotC --> TA3["TaskAgent<br/>(Corp B)"]
    SlotC --> TA4["TaskAgent<br/>(Corp C)"]
```

### Task Correlation
`VoiceAgent` provides a `TaskStateProvider` implementation that allows `EventRelay` to determine if an incoming `task.finished` event belongs to one of the bot's active sub-agents. It supports both full UUIDs and short prefixes via `_find_task_agent_by_task_id` [src/gradientbang/pipecat_server/subagents/voice_agent.py:417-450]().

Sources: [src/gradientbang/pipecat_server/subagents/voice_agent.py:66-67](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:146-147](), [tests/unit/test_voice_agent.py:120-172]()

## LLM Configuration

The system uses a flexible `llm_factory` to instantiate services for different providers (Google, Anthropic, OpenAI).

| Component | Default Provider | Default Model | Config Function |
|-----------|------------------|---------------|-----------------|
| Voice LLM | Google | gemini-2.0-flash | `get_voice_llm_config` |
| Task LLM  | Google | gemini-2.0-flash | `get_task_llm_config` |
| UI Agent  | Google | gemini-2.0-flash | `get_ui_agent_llm_config` |

The `VoiceAgent` typically uses a low-latency configuration to ensure fast response times for voice interaction [src/gradientbang/utils/llm_factory.py:71-75]().

Sources: [src/gradientbang/utils/llm_factory.py:1-120](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:57]()

---

# Page: Task Agent

# Task Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gradientbang/pipecat_server/subagents/task_agent.py](src/gradientbang/pipecat_server/subagents/task_agent.py)
- [src/gradientbang/prompts/agents/task_agent.md](src/gradientbang/prompts/agents/task_agent.md)
- [src/gradientbang/prompts/base/game_overview.md](src/gradientbang/prompts/base/game_overview.md)
- [src/gradientbang/prompts/base/how_to_load_info.md](src/gradientbang/prompts/base/how_to_load_info.md)
- [src/gradientbang/prompts/fragments/combat.md](src/gradientbang/prompts/fragments/combat.md)
- [src/gradientbang/prompts/fragments/combat_strategy.md](src/gradientbang/prompts/fragments/combat_strategy.md)
- [src/gradientbang/prompts/fragments/event_logs.md](src/gradientbang/prompts/fragments/event_logs.md)
- [src/gradientbang/prompts/fragments/lore.md](src/gradientbang/prompts/fragments/lore.md)
- [src/gradientbang/prompts/fragments/map_legend.md](src/gradientbang/prompts/fragments/map_legend.md)
- [src/gradientbang/prompts/fragments/onboarding.md](src/gradientbang/prompts/fragments/onboarding.md)
- [src/gradientbang/utils/api_client.py](src/gradientbang/utils/api_client.py)
- [src/gradientbang/utils/prompt_loader.py](src/gradientbang/utils/prompt_loader.py)
- [src/gradientbang/utils/summary_formatters.py](src/gradientbang/utils/summary_formatters.py)
- [src/gradientbang/utils/supabase_client.py](src/gradientbang/utils/supabase_client.py)
- [tests/integration/test_task_e2e.py](tests/integration/test_task_e2e.py)
- [tests/unit/test_summary_formatters.py](tests/unit/test_summary_formatters.py)
- [tests/unit/test_task_agent.py](tests/unit/test_task_agent.py)

</details>



The Task Agent provides autonomous multi-step task execution for complex game actions that require planning, sequential decision-making, and event-driven state management. Unlike the Voice Bot (see [Voice Bot (VoiceTaskManager)](#5.1)), which handles conversational interaction, the Task Agent operates in a headless mode to execute specific missions like multi-sector navigation, trading sequences, or exploration campaigns.

**Key capabilities:**
- Multi-step planning with LLM-driven decision loops. [src/gradientbang/prompts/agents/task_agent.md:1-16]()
- Async tool pattern with event-driven completion to prevent hallucinations. [src/gradientbang/pipecat_server/subagents/task_agent.py:7-18]()
- Event batching to reduce LLM inference frequency and balance responsiveness with cost. [src/gradientbang/pipecat_server/subagents/task_agent.py:82-82]()
- State machine-controlled execution flow via Pipecat frame processors. [src/gradientbang/pipecat_server/subagents/task_agent.py:140-158]()
- Support for both personal and corporation ship control with actor authorization. [src/gradientbang/pipecat_server/subagents/task_agent.py:89-94]()

**Sources:** [src/gradientbang/pipecat_server/subagents/task_agent.py:1-18](), [src/gradientbang/prompts/agents/task_agent.md:1-16]()

---

## System Architecture

The Task Agent is built on the Pipecat framework and constructs a fresh pipeline for each task execution. This ensures isolated state and clean resource management.

### Task Execution Pipeline

Title: TaskAgent Data Flow and Pipeline Architecture
```mermaid
graph TB
    subgraph "TaskAgent_Instance [task_agent.py]"
        Config["LLMConfig<br/>(get_task_agent_llm_config)"]
        GameClient["AsyncGameClient<br/>(character_id, transport)"]
    end
    
    subgraph "Pipecat_Pipeline [pipeline.py]"
        LLMService["GoogleLLMService<br/>(create_llm_service)"]
        ContextAgg["LLMContextAggregatorPair<br/>(manages message history)"]
        ResponseTracker["_ResponseStateTracker<br/>(monitors frames)"]
    end
    
    subgraph "State_Management [task_agent.py]"
        StateMachine["Inference Control<br/>(_llm_inflight, _tool_call_in_progress)"]
        EventBatcher["Event Accumulator<br/>(EVENT_BATCH_INFERENCE_DELAY = 1.0s)"]
        CompletionWaiter["Async Completion<br/>(_awaiting_completion_request_id)"]
    end
    
    subgraph "Tool_Execution [tools.py]"
        ToolDispatch["Tool Registry<br/>(TASK_TOOLS)"]
        ToolExecutor["_get_tool_handler<br/>(schema.name)"]
        GameAPI["AsyncGameClient RPC<br/>(move, trade, status, etc)"]
    end
    
    Config --> LLMService
    GameClient --> GameAPI
    
    LLMService --> ContextAgg
    ContextAgg --> ResponseTracker
    ResponseTracker --> StateMachine
    
    StateMachine --> EventBatcher
    EventBatcher -.->|accumulates events| CompletionWaiter
    CompletionWaiter -->|triggers inference| LLMService
    
    LLMService -->|function_call| ToolDispatch
    ToolDispatch --> ToolExecutor
    ToolExecutor --> GameAPI
    
    GameAPI -->|emits events| GameClient
    GameClient -->|_handle_event| EventBatcher
```

**Sources:** [src/gradientbang/pipecat_server/subagents/task_agent.py:252-412](), [src/gradientbang/pipecat_server/subagents/task_agent.py:80-84](), [src/gradientbang/utils/llm_factory.py:66-66](), [src/gradientbang/tools.py:65-65]()

---

## Core Components

### TaskAgent Class

The main agent class manages task execution, tool dispatch, and event processing. It inherits from `LLMAgent`. [src/gradientbang/pipecat_server/subagents/task_agent.py:252-252]()

| Component | Purpose |
|-----------|---------|
| `_character_id` | The ID of the ship being controlled. [src/gradientbang/pipecat_server/subagents/task_agent.py:265-265]() |
| `_game_client` | `AsyncGameClient` for server communication. [src/gradientbang/pipecat_server/subagents/task_agent.py:263-263]() |
| `_is_corp_ship` | Boolean flag indicating if the agent is controlling a corporation vessel. [src/gradientbang/pipecat_server/subagents/task_agent.py:267-267]() |
| `_active_task_id` | UUID of the currently executing task. [src/gradientbang/pipecat_server/subagents/task_agent.py:276-276]() |
| `_awaiting_completion_request_id` | Tracks the `request_id` of a tool call to correlate with the completion event. [src/gradientbang/pipecat_server/subagents/task_agent.py:284-284]() |

### _ResponseStateTracker

A Pipecat `FrameProcessor` that monitors LLM response frames. It accumulates thinking tokens for the client and detects when a response ends without a tool call. [src/gradientbang/pipecat_server/subagents/task_agent.py:140-158]()

Title: LLM Response Frame State Machine
```mermaid
graph LR
    Start["LLMFullResponseStartFrame"] --> ResetState["_reset_state()"]
    ResetState --> Monitor["Monitor Frames"]
    
    Monitor --> TextFrame["LLMTextFrame<br/>(accumulate text)"]
    Monitor --> ThoughtFrame["LLMThoughtTextFrame<br/>(flush thinking tokens)"]
    Monitor --> FunctionFrame["FunctionCallsStartedFrame<br/>(set _has_function_calls)"]
    
    TextFrame --> EndFrame["LLMFullResponseEndFrame"]
    ThoughtFrame --> EndFrame
    FunctionFrame --> EndFrame
    
    EndFrame --> HasFunctions{Has Function<br/>Calls?}
    
    HasFunctions -->|Yes| QueueRun["_inference_response_ended()<br/>(execute tools)"]
    HasFunctions -->|No| HandleNoTool["_handle_no_tool_response()<br/>(nudge or finish)"]
```

**Sources:** [src/gradientbang/pipecat_server/subagents/task_agent.py:175-235]()

---

## Async Tool Pattern

All tools in the Task Agent use an **async event-based pattern** to prevent hallucination. [src/gradientbang/pipecat_server/subagents/task_agent.py:7-18]()

### Why Async Tools?

If a tool returns data directly in the RPC response, the LLM only sees `{"status": "Executed."}`. The actual result (e.g., new coordinates after a move) arrives via a separate game event. To prevent the LLM from guessing the result, the agent defers inference until the specific completion event arrives. [src/gradientbang/pipecat_server/subagents/task_agent.py:16-18]()

### Async Tool Completions Map

The `ASYNC_TOOL_COMPLETIONS` dictionary defines which event type signals the completion of a specific tool call. [src/gradientbang/pipecat_server/subagents/task_agent.py:98-120]()

| Tool | Completion Event |
|------|------------------|
| `move` | `movement.complete` |
| `trade` | `trade.executed` |
| `my_status` | `status.snapshot` |
| `combat_initiate` | `combat.round_waiting` |
| `combat_action` | `combat.action_accepted` |
| `recharge_warp_power` | `warp.purchase` |
| `salvage_collect` | `salvage.collected` |

### Sync Tool Events

Some tools are synchronous or their data is already fully contained in the tool result. Their events are suppressed from the LLM context to avoid duplicate information. [src/gradientbang/pipecat_server/subagents/task_agent.py:130-134]()

- `local_map_region` (`map.region`)
- `plot_course` (`course.plot`)
- `list_known_ports` (`ports.list`)

---

## Event Batching and Inference Control

The Task Agent uses a batching delay (`EVENT_BATCH_INFERENCE_DELAY = 1.0s`) to avoid triggering expensive LLM inference for every single event. [src/gradientbang/pipecat_server/subagents/task_agent.py:82-82]()

### Inference Scheduling Logic

1. **Event Arrives**: `_handle_event` is called via the `AgentBus`. [src/gradientbang/pipecat_server/subagents/task_agent.py:449-449]()
2. **Context Addition**: The event is summarized using `summary_formatters.py` and added to the LLM context. [src/gradientbang/pipecat_server/subagents/task_agent.py:476-483]()
3. **Correlation Check**: If the event's `request_id` matches `_awaiting_completion_request_id`, the completion wait is cleared. [src/gradientbang/pipecat_server/subagents/task_agent.py:487-493]()
4. **Watchdog**: If no inference is currently running (`_llm_inflight` is false), a watchdog timer is started to trigger inference after the batch delay. [src/gradientbang/pipecat_server/subagents/task_agent.py:889-905]()

**Sources:** [src/gradientbang/pipecat_server/subagents/task_agent.py:449-545](), [src/gradientbang/pipecat_server/subagents/task_agent.py:889-905](), [src/gradientbang/utils/summary_formatters.py:1-5]()

---

## Response Tracking and No-Tool Nudges

If the LLM responds without calling a tool, the agent enters a "no-tool" watchdog state. [src/gradientbang/pipecat_server/subagents/task_agent.py:907-951]()

- **Watchdog Delay**: `NO_TOOL_WATCHDOG_DELAY = 5.0s`. [src/gradientbang/pipecat_server/subagents/task_agent.py:86-86]()
- **Nudge**: If 5 seconds pass without a new game event, the agent sends a nudge message to the LLM. [src/gradientbang/pipecat_server/subagents/task_agent.py:925-930]()
- **Max Nudges**: After `MAX_NO_TOOL_NUDGES = 3`, the task is force-finished. [src/gradientbang/pipecat_server/subagents/task_agent.py:84-84]()

---

## Corporation Ship Support

The Task Agent filters available tools based on the ship type. Corporation ships are restricted from player-only actions. [src/gradientbang/pipecat_server/subagents/task_agent.py:89-94]()

### Restricted Tools for Corp Ships
- `sell_ship`
- `bank_withdraw`

**Sources:** [src/gradientbang/pipecat_server/subagents/task_agent.py:89-94](), [src/gradientbang/pipecat_server/subagents/task_agent.py:330-335]()

---

## Tool Execution and Request Correlation

When the LLM calls a tool, the agent generates a unique `request_id` and attaches it to the API call. [src/gradientbang/pipecat_server/subagents/task_agent.py:1145-1153]()

Title: Async Tool Completion and Event Correlation
```mermaid
sequenceDiagram
    participant LLM as GoogleLLMService
    participant TA as TaskAgent
    participant GC as AsyncGameClient
    participant Srv as Supabase Edge Functions
    
    LLM->>TA: call move(to_sector=50)
    TA->>TA: Generate request_id: "req_123"
    TA->>GC: move(to_sector=50, request_id="req_123")
    GC->>Srv: POST /functions/v1/move
    Srv-->>GC: {"status": "Executed."}
    GC-->>TA: {"status": "Executed."}
    TA->>TA: Set _awaiting_completion_request_id = "req_123"
    TA-->>LLM: Result: "Executed."
    
    Note over Srv: Processing move...
    
    Srv->>TA: BusGameEvent: movement.complete {request_id: "req_123", ...}
    TA->>TA: Match "req_123" in _handle_event
    TA->>TA: Clear _awaiting_completion_request_id
    TA->>LLM: Trigger next LLMRunFrame
```

**Sources:** [src/gradientbang/pipecat_server/subagents/task_agent.py:1133-1224](), [src/gradientbang/utils/api_client.py:178-185](), [src/gradientbang/utils/supabase_client.py:182-185]()

---

## Summary Formatters

To keep the LLM context concise, the Task Agent uses summary formatters to convert large JSON payloads into human-readable strings. [src/gradientbang/utils/summary_formatters.py:1-5]()

- **Compact IDs**: UUIDs are shortened to 6-character prefixes (e.g., `_short_id`). [src/gradientbang/utils/summary_formatters.py:27-34]()
- **Cargo Representation**: Formatted as `X QF | Y RO | Z NS`. [src/gradientbang/utils/summary_formatters.py:176-181]()
- **Port Markers**: Every port is explicitly prefixed with `MEGA` or `STD`. [src/gradientbang/utils/summary_formatters.py:199-210]()
- **Event Query Truncation**: Limits historical logs to the most relevant events. [src/gradientbang/utils/summary_formatters.py:22-24]()

**Sources:** [src/gradientbang/utils/summary_formatters.py:1-210](), [src/gradientbang/utils/api_client.py:13-47]()

---

# Page: Multi-Ship Task Management

# Multi-Ship Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/functions/tests/transfer_test.ts](deployment/supabase/functions/tests/transfer_test.ts)
- [src/gradientbang/pipecat_server/subagents/bus_messages.py](src/gradientbang/pipecat_server/subagents/bus_messages.py)
- [src/gradientbang/pipecat_server/subagents/voice_agent.py](src/gradientbang/pipecat_server/subagents/voice_agent.py)
- [src/gradientbang/prompts/agents/voice_agent.md](src/gradientbang/prompts/agents/voice_agent.md)
- [src/gradientbang/prompts/fragments/corporations.md](src/gradientbang/prompts/fragments/corporations.md)
- [src/gradientbang/prompts/fragments/ships.md](src/gradientbang/prompts/fragments/ships.md)
- [src/gradientbang/prompts/fragments/transfers.md](src/gradientbang/prompts/fragments/transfers.md)
- [src/gradientbang/subagents/agents/__init__.py](src/gradientbang/subagents/agents/__init__.py)
- [src/gradientbang/subagents/agents/base_agent.py](src/gradientbang/subagents/agents/base_agent.py)
- [src/gradientbang/subagents/agents/flows_agent.py](src/gradientbang/subagents/agents/flows_agent.py)
- [src/gradientbang/subagents/agents/proxy/websocket/client.py](src/gradientbang/subagents/agents/proxy/websocket/client.py)
- [src/gradientbang/subagents/agents/proxy/websocket/server.py](src/gradientbang/subagents/agents/proxy/websocket/server.py)
- [src/gradientbang/subagents/agents/task_group.py](src/gradientbang/subagents/agents/task_group.py)
- [src/gradientbang/subagents/bus/bus.py](src/gradientbang/subagents/bus/bus.py)
- [src/gradientbang/subagents/bus/messages.py](src/gradientbang/subagents/bus/messages.py)
- [src/gradientbang/subagents/types.py](src/gradientbang/subagents/types.py)
- [src/gradientbang/tools/__init__.py](src/gradientbang/tools/__init__.py)
- [src/gradientbang/tools/schemas.py](src/gradientbang/tools/schemas.py)
- [tests/integration/test_corp_garrison_ship_e2e.py](tests/integration/test_corp_garrison_ship_e2e.py)
- [tests/unit/test_voice_agent.py](tests/unit/test_voice_agent.py)

</details>



## Purpose and Scope

This document describes how the AI Agent system manages concurrent autonomous tasks across multiple ships: the player's personal ship plus up to three corporation ships. This system enables a single human player to issue commands like "Task the probe with exploring sector 500" and have corporation ships execute tasks independently while the player continues normal operations or conversation.

The core logic resides in `VoiceAgent` and its coordination with multiple `TaskAgent` instances via an `AgentBus`.

---

## Architectural Overview

The multi-ship task management system uses a **slot-based concurrency model** enforced by `VoiceAgent`. Each slot tracks one active task.

| Slot Type | Count | Ship Type | Purpose |
|-----------|-------|-----------|---------|
| Local Slot | 1 | Player Ship | Tasks controlling the player's current ship |
| Corp Slots | 3 | Corporation Ships | Tasks controlling autonomous corporation vessels |

Each slot can have at most one active task. When a task starts, it occupies a slot until completion or cancellation. The system creates a dedicated `TaskAgent` instance for each task, allowing true concurrent execution.

**Concurrency Limits**:
- `MAX_PERSONAL_SHIP_TASKS = 1` [src/gradientbang/pipecat_server/subagents/voice_agent.py:67]()
- `MAX_CORP_SHIP_TASKS = 3` [src/gradientbang/pipecat_server/subagents/voice_agent.py:66]()

Sources: [src/gradientbang/pipecat_server/subagents/voice_agent.py:66-67](), [src/gradientbang/prompts/agents/voice_agent.md:111-113]()

---

## Task Entity Mapping

The following diagram bridges the natural language commands issued by the user to the code entities that manage the resulting tasks.

Title: Natural Language to Task Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCmd["'Send my probe to explore sector 500'"]
    end

    subgraph "Code Entity Space"
        VA["VoiceAgent"]
        Bus["AgentBus"]
        TA["TaskAgent"]
        GC["AsyncGameClient"]
    end

    subgraph "State & Storage"
        TS["task_instances (DB Table)"]
        ActiveTasks["VoiceAgent._children (List)"]
    end

    UserCmd -->|"start_task tool call"| VA
    VA -->|"_handle_start_task()"| VA
    VA -->|"BusTaskRequestMessage"| Bus
    VA -->|"instantiates"| TA
    TA -->|"uses"| GC
    TA -->|"reports via"| Bus
    VA -->|"tracks in"| ActiveTasks
    
    Bus -.->|"persists state"| TS
```

Sources: [src/gradientbang/pipecat_server/subagents/voice_agent.py:975-1012](), [src/gradientbang/pipecat_server/subagents/task_agent.py:56-64](), [src/gradientbang/subagents/bus/bus.py:44-56]()

---

## Task Lifecycle Flow

### 1. Task Initiation

When the `VoiceAgent` LLM decides to start a task, it calls the `start_task` tool. The `VoiceAgent` then performs the following steps:

1.  **Ship Resolution**: Determines if the `ship_id` belongs to the player or a corporation. If no `ship_id` is provided, it defaults to the player's ship [src/gradientbang/pipecat_server/subagents/voice_agent.py:981-987]().
2.  **Slot Validation**: Checks if the target ship already has an active task using `_count_active_corp_tasks()` or checking `_locked_ships` [src/gradientbang/pipecat_server/subagents/voice_agent.py:145-146]().
3.  **Agent Creation**: Creates a new `TaskAgent` instance. If it's a corporation ship, it sets `_is_corp_ship = True` and configures the client to act on behalf of that ship [src/gradientbang/pipecat_server/subagents/voice_agent.py:1001-1008]().
4.  **Bus Registration**: The new agent is added as a child of the `VoiceAgent` and registered on the `AgentBus` [src/gradientbang/pipecat_server/subagents/voice_agent.py:1010-1012]().

Sources: [src/gradientbang/pipecat_server/subagents/voice_agent.py:975-1015](), [tests/unit/test_voice_agent.py:173-182]()

---

### 2. Concurrent Execution & Communication

TaskAgents communicate with the `VoiceAgent` and the client via the `AgentBus` using specific message types.

Title: Task Communication Sequence
```mermaid
sequenceDiagram
    participant VA as "VoiceAgent"
    participant Bus as "AgentBus"
    participant TA as "TaskAgent"
    participant RTVI as "RTVIProcessor"

    VA->>Bus: "BusTaskRequestMessage"
    Bus->>TA: "on_task_request()"
    
    loop Execution
        TA->>Bus: "BusTaskUpdateMessage"
        Bus->>VA: "on_task_update()"
        VA->>RTVI: "TaskActivityFrame"
    end

    TA->>Bus: "BusTaskResponseMessage"
    Bus->>VA: "on_task_response()"
    VA->>VA: "_handle_task_completion()"
```

- **BusTaskUpdateMessage**: Used for streaming status updates (e.g., "Moving to sector 5") from the `TaskAgent` back to the `VoiceAgent` [src/gradientbang/pipecat_server/subagents/voice_agent.py:440-454]().
- **TaskActivityFrame**: A specialized Pipecat frame used to carry task updates through the pipeline to the `RTVIProcessor` for frontend display [src/gradientbang/pipecat_server/subagents/voice_agent.py:41-45]().

Sources: [src/gradientbang/pipecat_server/subagents/voice_agent.py:440-478](), [src/gradientbang/pipecat_server/subagents/task_agent.py:170-174]()

---

### 3. Task Completion and Cleanup

The `VoiceAgent` manages the cleanup of `TaskAgent` instances to free up slots:

1.  **Response Handling**: Upon receiving `BusTaskResponseMessage`, the `VoiceAgent` queues the update in `_deferred_updates` to avoid interrupting the bot if it is currently speaking [src/gradientbang/pipecat_server/subagents/voice_agent.py:456-478]().
2.  **Resource Release**: The `VoiceAgent` calls `remove_child(agent)` which stops the `TaskAgent`'s internal loops and triggers cleanup [src/gradientbang/pipecat_server/subagents/voice_agent.py:535-540]().
3.  **Slot Unlock**: The ship ID is removed from `_locked_ships`, allowing a new task to be assigned to that vessel [src/gradientbang/pipecat_server/subagents/voice_agent.py:539]().

Sources: [src/gradientbang/pipecat_server/subagents/voice_agent.py:456-478](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:526-540]()

---

## Corporation Ship Authorization

When controlling a corporation ship, the `TaskAgent` operates with the identity of the specific ship rather than the player's personal ship. This is established during initialization where the `TaskAgent` is passed the `ship_id` of the corporation vessel [src/gradientbang/pipecat_server/subagents/voice_agent.py:1001-1008]().

Permissions are handled by the game server, which verifies that the `actor_character_id` (the human player) has the authority to command the target corporation ship [src/gradientbang/prompts/fragments/corporations.md:58-62]().

Sources: [src/gradientbang/pipecat_server/subagents/voice_agent.py:1001-1008](), [src/gradientbang/prompts/fragments/corporations.md:58-73]()

---

## Summary of Task Constraints

The system enforces several constraints to maintain game balance and technical stability:

1.  **Sequential Player Tasks**: The player's ship can only execute one task at a time. The `VoiceAgent` prompt instructs the LLM to use `start_task` for the personal ship without a `ship_id` [src/gradientbang/prompts/agents/voice_agent.md:111]().
2.  **Concurrent Corp Tasks**: Up to 3 corporation ships can work in parallel [src/gradientbang/pipecat_server/subagents/voice_agent.py:66]().
3.  **Ship-to-Ship Transfers**: Transfers between ships (warp power or credits) require both ships to be in the same sector. If a corp ship is the source, the task must be run on that specific `ship_id` [src/gradientbang/prompts/fragments/transfers.md:47-54]().
4.  **Tool Restrictions**: Some tools like `bank_withdraw` are restricted to personal ships and cannot be used by corporation ships [src/gradientbang/prompts/fragments/transfers.md:159-160]().

Sources: [src/gradientbang/pipecat_server/subagents/voice_agent.py:66-67](), [src/gradientbang/prompts/agents/voice_agent.md:111-120](), [src/gradientbang/prompts/fragments/transfers.md:47-54]()

---

# Page: Tool Calling & Event Correlation

# Tool Calling & Event Correlation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gradientbang/pipecat_server/subagents/event_relay.py](src/gradientbang/pipecat_server/subagents/event_relay.py)
- [src/gradientbang/pipecat_server/subagents/voice_agent.py](src/gradientbang/pipecat_server/subagents/voice_agent.py)
- [src/gradientbang/prompts/agents/voice_agent.md](src/gradientbang/prompts/agents/voice_agent.md)
- [src/gradientbang/tools/__init__.py](src/gradientbang/tools/__init__.py)
- [src/gradientbang/tools/schemas.py](src/gradientbang/tools/schemas.py)
- [src/gradientbang/utils/api_client.py](src/gradientbang/utils/api_client.py)
- [src/gradientbang/utils/summary_formatters.py](src/gradientbang/utils/summary_formatters.py)
- [src/gradientbang/utils/supabase_client.py](src/gradientbang/utils/supabase_client.py)
- [tests/unit/test_event_relay.py](tests/unit/test_event_relay.py)
- [tests/unit/test_voice_agent.py](tests/unit/test_voice_agent.py)
- [tests/unit/test_voice_relay_integration.py](tests/unit/test_voice_relay_integration.py)

</details>



## Purpose and Scope

This document explains how AI agents dispatch tool calls to game server endpoints and correlate the resulting events with the original requests. This correlation mechanism is critical for ensuring LLM inference occurs only after actual server state changes arrive, preventing hallucination and maintaining consistency between agent context and game state.

For the overall pipeline architecture, see [Pipecat Pipeline Configuration](). For task-specific agent behavior, see [Task Agent]([src/gradientbang/pipecat_server/subagents/task_agent.py:1-18]()) and [Voice Bot (VoiceTaskManager)]([src/gradientbang/pipecat_server/subagents/voice_agent.py:1-10]()).

---

## Tool Call Flow Overview

When an LLM generates a function call, the system follows this sequence:

Title: Tool Call Correlation Sequence
```mermaid
sequenceDiagram
    participant LLM as "LLM Service"
    participant Agent as "VoiceAgent / TaskAgent"
    participant GameClient as "AsyncGameClient"
    participant EdgeFn as "Supabase Edge Function"
    participant DB as "PostgreSQL"
    participant EventSys as "Event System"
    
    LLM->>Agent: "FunctionCallFrame(name='trade', args={...})"
    Agent->>Agent: "Generate request_id (UUID)"
    Agent->>GameClient: "_request('trade', {request_id, ...})"
    GameClient->>EdgeFn: "POST /functions/v1/trade"
    EdgeFn->>DB: "UPDATE ship_instances SET cargo=..."
    EdgeFn->>EventSys: "emitCharacterEvent('trade.executed', request_id)"
    EdgeFn-->>GameClient: "{success: true, request_id}"
    Note over Agent: "Tool returns 'Executed.' to LLM<br/>Agent sets _awaiting_completion_event"
    EventSys->>GameClient: "event: {event_name: 'trade.executed', request_id, payload}"
    GameClient->>Agent: "_relay_event(event)"
    Agent->>Agent: "Match request_id/event_name → trigger inference"
    Agent->>LLM: "LLMMessagesAppendFrame(event summary, run_llm=true)"
```

**Key Insight**: The tool returns `{"status": "Executed."}` immediately to the LLM's tool-output history, but inference (`run_llm=true`) only proceeds after the corresponding event arrives with matching `request_id`.

Sources: [src/gradientbang/pipecat_server/subagents/task_agent.py:7-18](), [src/gradientbang/utils/api_client.py:182-186](), [src/gradientbang/pipecat_server/subagents/event_relay.py:1-7]()

---

## Request ID Correlation System

### Request ID Generation and Propagation

Each tool call generates a unique `request_id` (UUID) that flows through the entire request-response cycle. This ensures that even if multiple actions are happening simultaneously, the agent knows exactly which event belongs to which tool call.

Title: Request ID Propagation Data Flow
```mermaid
graph LR
    subgraph "Agent Layer [voice_agent.py / task_agent.py]"
        ToolCall["Tool Call<br/>start_task(...)"]
        GenReqID["Generate request_id<br/>uuid.uuid4()"]
        TrackReqID["track_request_id(req_id)"]
    end
    
    subgraph "Client Layer [api_client.py / supabase_client.py]"
        RPCCall["_request() method<br/>adds request_id to payload"]
        HTTPReq["POST with request_id<br/>in JSON body"]
    end
    
    subgraph "Server Layer [Supabase Edge Functions]"
        EdgeFn["Edge Function Handler"]
        EmitEvent["emitCharacterEvent<br/>(eventType, payload, requestId)"]
    end
    
    subgraph "Event Flow [Supabase]"
        EventTable["events table<br/>request_id column"]
        PollResp["HTTP Polling response<br/>includes request_id"]
    end
    
    ToolCall-->GenReqID
    GenReqID-->TrackReqID
    GenReqID-->RPCCall
    RPCCall-->HTTPReq
    HTTPReq-->EdgeFn
    EdgeFn-->EmitEvent
    EmitEvent-->EventTable
    EventTable-->PollResp
    PollResp-->TrackReqID
```

Sources: [src/gradientbang/utils/supabase_client.py:182-185](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:122-124](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:734-740]()

### Request ID Tracking in Agents

#### TaskAgent and VoiceAgent Tracking

Agents maintain internal caches to track recent `request_id` values. This allows the `EventRelay` to determine if an incoming event was caused by the agent's own action or an external source (like another player).

| Class | Method | Purpose |
|-----------|------|---------|
| `VoiceAgent` | `track_request_id` | Stores ID in `_voice_agent_request_ids` with TTL. [src/gradientbang/pipecat_server/subagents/voice_agent.py:734-740]() |
| `VoiceAgent` | `is_recent_request_id` | Checks if an event's `request_id` matches a local call. [src/gradientbang/pipecat_server/subagents/voice_agent.py:742-747]() |
| `TaskAgent` | `_awaiting_completion_request_id` | Stores the specific ID the agent is waiting for before continuing. [src/gradientbang/pipecat_server/subagents/task_agent.py:81-81]() |

Sources: [src/gradientbang/pipecat_server/subagents/voice_agent.py:122-124](), [src/gradientbang/pipecat_server/subagents/task_agent.py:79-81]()

---

## Async Tool Completion Pattern

### Why Async Completion?

The async pattern is **mandatory** for all game-modifying tools to ensure the LLM context remains synchronized with the server's ground truth.

1. **Hallucination Prevention**: If a tool returned data directly, the LLM might assume the action succeeded before the server-side validation and event emission are complete.
2. **State Consistency**: Ensures the agent "observes" the world through the same event stream as the player client.
3. **Event Batching**: Allows multiple related events (e.g., a move that triggers a sector update and a combat alert) to be batched before the LLM responds. [src/gradientbang/pipecat_server/subagents/voice_agent.py:148-160]()

### Async vs Sync Tool Classification

| Tool Type | Example | Returns | Event Emitted | Inference Trigger |
|-----------|---------|---------|---------------|-----------------|
| **Async** | `move`, `trade` | `{"status": "Executed."}` | `movement.complete`, `trade.executed` | Deferred until event arrival |
| **Sync** | `list_known_ports` | Full port payload | `ports.list` | Immediate (event suppressed in context) |

Sources: [src/gradientbang/pipecat_server/subagents/task_agent.py:98-120](), [src/gradientbang/pipecat_server/subagents/task_agent.py:130-134]()

### Event-Driven Inference Control in TaskAgent

Title: TaskAgent Async Completion Logic
```mermaid
graph TB
    subgraph "Tool Execution [_execute_tool_call_async]"
        Call["Tool Call: purchase_ship(...)"]
        SetAwaiting["_awaiting_completion_event = 'status.update'"]
        SetReqID["_awaiting_completion_request_id = request_id"]
    end
    
    subgraph "Event Arrival [AgentBus]"
        EventBus["BusGameEventMessage arrives"]
        Match{"request_id == _awaiting_completion_request_id?"}
        ClearAwaiting["Clear awaiting state"]
        TriggerLLM["Queue LLMRunFrame (run_llm=true)"]
    end
    
    Call-->SetAwaiting
    SetAwaiting-->SetReqID
    SetReqID-->EventBus
    EventBus-->Match
    Match-->|"Yes"|ClearAwaiting
    Match-->|"No"|Ignore["Ignore/Relay only"]
    ClearAwaiting-->TriggerLLM
```

Sources: [src/gradientbang/pipecat_server/subagents/task_agent.py:188-200](), [src/gradientbang/pipecat_server/subagents/task_agent.py:814-830]()

---

## Tool Dispatch Mechanisms

### VoiceAgent Tool Dispatch
`VoiceAgent` registers tools from `VOICE_TOOLS` in `build_llm()`. [src/gradientbang/pipecat_server/subagents/voice_agent.py:228-234](). It uses `VOICE_TOOLS` which includes conversational meta-tools like `start_task` and `stop_task`. [src/gradientbang/tools/__init__.py:71-102]().

### TaskAgent Tool Dispatch
`TaskAgent` registers tools from `TASK_TOOLS`, which are limited to autonomous game actions (no conversational tools). [src/gradientbang/tools/__init__.py:105-150]().

### Confirmation Flow
Some tools (e.g., `leave_corporation`) return `awaiting_confirmation`. The `VoiceAgent` handles this by prompting the user verbally and waiting for a follow-up `confirm_action` call. [src/gradientbang/prompts/agents/voice_agent.md:47-55]().

Sources: [src/gradientbang/pipecat_server/subagents/voice_agent.py:228-234](), [src/gradientbang/tools/__init__.py:71-102](), [src/gradientbang/tools/__init__.py:105-150]()

---

## Hallucination Prevention

### Summarization for Token Efficiency
To prevent the LLM context from being flooded with large JSON payloads, `AsyncGameClient` uses **Summary Formatters**. These extract concise, human-readable strings from raw server responses. [src/gradientbang/utils/summary_formatters.py:1-5]().

Example formatters:
- `_format_cargo`: Converts cargo dict to "QF | RO | NS" format. [src/gradientbang/utils/summary_formatters.py:176-181]()
- `_format_relative_time`: Converts ISO timestamps to "5 minutes ago". [src/gradientbang/utils/summary_formatters.py:113-157]()

### Event Routing Rules
The `EventRelay` uses declarative `EventConfig` to decide which events enter the LLM context.
- `AppendRule.DIRECT`: Only events explicitly for the player. [src/gradientbang/pipecat_server/subagents/event_relay.py:58-58]()
- `InferenceRule.VOICE_AGENT`: Only trigger bot speech if the event resulted from its own tool call. [src/gradientbang/pipecat_server/subagents/event_relay.py:67-67]()

Sources: [src/gradientbang/pipecat_server/subagents/event_relay.py:52-71](), [src/gradientbang/utils/api_client.py:145-149]()

---

## Integration Testing

The correlation system is verified using the `RelayVoiceHarness` in integration tests, ensuring events flow from the `EventRelay` to the `VoiceAgent` and trigger the correct LLM frames. [tests/unit/test_voice_relay_integration.py:22-85]().

| Test Case | Purpose |
|-----------|---------|
| `test_new_player_gets_onboarding_prompt` | Verifies that a `ports.list` event with a specific `request_id` triggers the onboarding flow. [tests/unit/test_voice_relay_integration.py:117-153]() |
| `test_track_and_check` | Verifies the `VoiceAgent` request ID cache logic. [tests/unit/test_voice_agent.py:95-98]() |

Sources: [tests/unit/test_voice_relay_integration.py:22-85](), [tests/unit/test_voice_agent.py:93-115]()

---

# Page: Pipecat Pipeline Configuration

# Pipecat Pipeline Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [env.bot.example](env.bot.example)
- [pyproject.toml](pyproject.toml)
- [src/gradientbang/pipecat_server/bot.py](src/gradientbang/pipecat_server/bot.py)
- [src/gradientbang/pipecat_server/inference_gate.py](src/gradientbang/pipecat_server/inference_gate.py)
- [src/gradientbang/utils/llm_factory.py](src/gradientbang/utils/llm_factory.py)
- [src/gradientbang/utils/openai_responses_llm.py](src/gradientbang/utils/openai_responses_llm.py)
- [tests/unit/test_inference_gate.py](tests/unit/test_inference_gate.py)
- [tests/unit/test_llm_factory_minimax.py](tests/unit/test_llm_factory_minimax.py)
- [uv.lock](uv.lock)

</details>



This document describes how the Pipecat framework is configured and integrated into Gradient Bang's AI agent system. Pipecat is a Python framework for building real-time voice and multimodal AI applications, providing the infrastructure for audio I/O, speech recognition (STT), LLM orchestration, and speech synthesis (TTS).

For information about voice interaction features and tool dispatch, see [Voice Bot (VoiceTaskManager)](5.1). For autonomous task execution details, see [Task Agent](5.2).

## Overview

Gradient Bang uses Pipecat to create two primary types of AI agents:
- **Voice Bot (`bot.py`)**: A real-time conversational agent with an STT→LLM→TTS pipeline using the `VoiceAgent` class [src/gradientbang/pipecat_server/bot.py:194-206]().
- **Task Agent (`TaskAgent`)**: An autonomous execution agent that runs multi-step plans using LLM inference and event processing [src/gradientbang/pipecat_server/subagents/task_agent.py:1-50]().

Both agents share core Pipecat concepts but differ in their transport and processor configurations.

Sources: [src/gradientbang/pipecat_server/bot.py:1-72](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:78-101]()

## Pipeline Architecture

### Component Overview

The voice bot pipeline integrates several specialized processors to manage the bridge between game events and voice conversation.

```mermaid
graph TB
    subgraph "Transport Layer"
        Transport["SmallWebRTCTransport<br/>or DailyTransport"]
        AudioIn["transport.input()"]
        AudioOut["transport.output()"]
    end
    
    subgraph "Speech Processing"
        STT["DeepgramSTTService<br/>Speech-to-Text"]
        TTS["CartesiaTTSService<br/>Text-to-Speech"]
    end
    
    subgraph "RTVI Processor"
        RTVI["RTVIProcessor<br/>Bidirectional Messaging"]
    end
    
    subgraph "LLM Service"
        LLM["GoogleLLMService / OpenAIResponsesLLMService"]
        ThinkingConfig["UnifiedThinkingConfig"]
    end
    
    subgraph "Context Management"
        ContextAgg["LLMContextAggregatorPair"]
        LLMContext["LLMContext"]
        UserAgg["context_aggregator.user()"]
        AssistantAgg["context_aggregator.assistant()"]
    end
    
    subgraph "Custom Processors"
        EventRelay["EventRelay<br/>Game -> LLM Context"]
        TokenMetrics["TokenUsageMetricsProcessor"]
        InferenceGate["PreLLMInferenceGate<br/>PostLLMInferenceGate"]
    end
    
    Transport -->|audio frames| AudioIn
    AudioIn --> STT
    STT -->|TranscriptionFrame| RTVI
    RTVI --> InferenceGate
    InferenceGate --> UserAgg
    UserAgg --> LLM
    LLM -->|LLMTextFrame| TokenMetrics
    TokenMetrics --> TTS
    TTS --> AssistantAgg
    AssistantAgg --> AudioOut
    AudioOut -->|audio frames| Transport
    
    EventRelay -.->|LLMMessagesAppendFrame| UserAgg
    
    style Transport fill:#ffffff
    style LLM fill:#ffffff
    style RTVI fill:#ffffff
```

Sources: [src/gradientbang/pipecat_server/bot.py:240-264](), [src/gradientbang/pipecat_server/subagents/event_relay.py:1-12]()

## Transport Layer Configuration

The transport layer manages audio I/O and network connectivity. Gradient Bang primarily uses `DailyTransport` or `SmallWebRTCTransport` [src/gradientbang/pipecat_server/bot.py:626-630](). 

To ensure stability over constrained network paths (like Tailscale or VPNs), the bot clamps the `aiortc` SCTP payload size to 1100 bytes to avoid MTU-related stalls [src/gradientbang/pipecat_server/bot.py:27-34]().

### Transport Parameters

Both transports share common configuration for voice activity and turn detection:

| Parameter | Configuration | Source |
|-----------|---------------|--------|
| **VAD** | `SileroVADAnalyzer` | [src/gradientbang/pipecat_server/bot.py:39]() |
| **Turn Analyzer** | `S3SmartTurnAnalyzerV3` | [src/gradientbang/pipecat_server/bot.py:70]() |
| **Noise Filter** | `KrispVivaFilter` (optional via `BOT_USE_KRISP`) | [src/gradientbang/pipecat_server/bot.py:116-117]() |

Key configuration points:
1. **VAD (Voice Activity Detection)**: Detects when a user starts and stops speaking.
2. **Turn Analysis**: `S3SmartTurnAnalyzerV3` determines when the bot should respond based on semantic completeness of the user's speech.
3. **Mute Strategy**: `TextInputBypassFirstBotMuteStrategy` allows text input to bypass initial bot muting logic [src/gradientbang/pipecat_server/user_mute.py:98]().

Sources: [src/gradientbang/pipecat_server/bot.py:8-34](), [src/gradientbang/pipecat_server/bot.py:626-646]()

## LLM Service Configuration

The `llm_factory.py` provides a flexible way to create LLM services for different roles (Voice, Task, UI) using Google (Gemini), Anthropic (Claude), OpenAI, or MiniMax [src/gradientbang/utils/llm_factory.py:1-28]().

### LLM Providers and Thinking

| Role | Default Provider | Default Thinking Budget | Source |
|------|------------------|-------------------------|--------|
| **Voice LLM** | Google | 0 (None) | [src/gradientbang/utils/llm_factory.py:8-11]() |
| **Task LLM** | Google | 4096 tokens | [src/gradientbang/utils/llm_factory.py:14-17]() |
| **UI Agent LLM**| Google | 0 (None) | [src/gradientbang/utils/llm_factory.py:19-22]() |

### OpenAI Responses API Integration

For OpenAI models, the system uses `OpenAIResponsesLLMService` to support streaming reasoning summaries as `LLMThoughtTextFrame` [src/gradientbang/utils/openai_responses_llm.py:34-43](). This service converts Chat Completions-format messages into the OpenAI Responses API input format [src/gradientbang/utils/openai_responses_llm.py:61-127]().

### MiniMax Provider Support
The factory includes specific support for MiniMax models, routing them through `OpenAILLMService` with a custom `base_url` (default: `https://api.minimax.io/v1`) and ensuring temperature defaults to 1.0 as MiniMax does not support 0.0 [src/gradientbang/utils/llm_factory.py:192-197](), [tests/unit/test_llm_factory_minimax.py:83-87]().

Sources: [src/gradientbang/utils/llm_factory.py:72-120](), [src/gradientbang/utils/openai_responses_llm.py:34-127](), [tests/unit/test_llm_factory_minimax.py:1-131]()

## Event Routing and Context Injection

The `EventRelay` bridges the game server's event stream to the Pipecat LLM context [src/gradientbang/pipecat_server/subagents/event_relay.py:1-8]().

### Routing Rules

Events are routed based on `EventConfig` objects which define how an event affects the LLM context and whether it triggers an inference run [src/gradientbang/pipecat_server/subagents/event_relay.py:80-106]().

```mermaid
graph LR
    GameEvent["Game Event"]
    Relay["EventRelay._relay_event()"]
    Config["EventConfig"]
    LLMContext["LLM Context"]
    RTVI["RTVI Processor"]
    
    GameEvent --> Relay
    Relay --> Config
    Config -->|AppendRule| LLMContext
    Config -->|InferenceRule| LLMContext
    Relay -->|Push Frame| RTVI
```

- **AppendRule**: Determines if the event is added to the LLM's history (e.g., `PARTICIPANT`, `LOCAL`, `DIRECT`) [src/gradientbang/pipecat_server/subagents/event_relay.py:47-55]().
- **InferenceRule**: Determines if the bot should immediately speak in response to the event (e.g., `ALWAYS`, `OWNED`, `ON_PARTICIPANT`) [src/gradientbang/pipecat_server/subagents/event_relay.py:57-65]().

Sources: [src/gradientbang/pipecat_server/subagents/event_relay.py:47-106]()

## Inference Gating

To prevent the LLM from "hallucinating" or speaking too frequently during rapid game events, the pipeline uses `PreLLMInferenceGate` and `PostLLMInferenceGate` [src/gradientbang/pipecat_server/inference_gate.py:89-93]().

### Reason Priority and Combat POV
The `InferenceGateState` manages a priority queue for inference requests. Combat events are prioritized to ensure the bot responds to critical gameplay changes [src/gradientbang/pipecat_server/inference_gate.py:51-60]().

- **`combat_event` (Priority 4)**: Direct combat events where the player is a primary participant. These bypass standard cooldowns [src/gradientbang/pipecat_server/inference_gate.py:173-178]().
- **`event` (Priority 3)**: Standard game events or observed combat (e.g., via a corporation ship or garrison) [tests/unit/test_inference_gate.py:32-48]().
- **`tool_result` (Priority 2)**: Completion of an LLM tool call.
- **`llm_run` (Priority 1)**: Standard user-initiated inference.

```mermaid
graph TD
    subgraph "InferenceGateState Priority"
        CBT["combat_event (Direct)"] -- Priority 4 --> Gate["InferenceGateState"]
        EVT["event (Observed/Other)"] -- Priority 3 --> Gate
        TL["tool_result"] -- Priority 2 --> Gate
        RUN["llm_run"] -- Priority 1 --> Gate
    end
    
    Gate -->|Wait for Bot/User Idle| Trigger["_emit_run()"]
    Trigger --> LLM["LLMService"]
```

Sources: [src/gradientbang/pipecat_server/inference_gate.py:26-195](), [tests/unit/test_inference_gate.py:20-88]()

## Tool Schemas

All tools available to the Pipecat pipeline are defined using `FunctionSchema` in a shared module to ensure consistency between the Voice Agent and autonomous Task Agents [src/gradientbang/tools/schemas.py:1-8]().

### Common Tools

| Tool Name | Purpose | Source |
|-----------|---------|--------|
| `move` | Move ship to adjacent sector | [src/gradientbang/tools/schemas.py:11-21]() |
| `trade` | Execute commodity trade at port | [src/gradientbang/tools/schemas.py:105-136]() |
| `start_task` | Launch an autonomous TaskAgent | [src/gradientbang/tools/schemas.py:231-255]() |
| `plot_course` | Calculate path between sectors | [src/gradientbang/tools/schemas.py:23-42]() |

Sources: [src/gradientbang/tools/schemas.py:11-255]()

---

# Page: NPC & Standalone Agent Runner

# NPC & Standalone Agent Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gradientbang/pipecat_server/idle_report.py](src/gradientbang/pipecat_server/idle_report.py)
- [src/gradientbang/pipecat_server/subagents/bus_messages.py](src/gradientbang/pipecat_server/subagents/bus_messages.py)
- [src/gradientbang/pipecat_server/subagents/task_agent.py](src/gradientbang/pipecat_server/subagents/task_agent.py)
- [src/gradientbang/prompts/base/how_to_load_info.md](src/gradientbang/prompts/base/how_to_load_info.md)
- [src/gradientbang/prompts/fragments/map_legend.md](src/gradientbang/prompts/fragments/map_legend.md)
- [src/gradientbang/prompts/fragments/trading.md](src/gradientbang/prompts/fragments/trading.md)
- [src/gradientbang/subagents/agents/__init__.py](src/gradientbang/subagents/agents/__init__.py)
- [src/gradientbang/subagents/agents/base_agent.py](src/gradientbang/subagents/agents/base_agent.py)
- [src/gradientbang/subagents/agents/flows_agent.py](src/gradientbang/subagents/agents/flows_agent.py)
- [src/gradientbang/subagents/agents/proxy/websocket/client.py](src/gradientbang/subagents/agents/proxy/websocket/client.py)
- [src/gradientbang/subagents/agents/proxy/websocket/server.py](src/gradientbang/subagents/agents/proxy/websocket/server.py)
- [src/gradientbang/subagents/agents/task_group.py](src/gradientbang/subagents/agents/task_group.py)
- [src/gradientbang/subagents/bus/bus.py](src/gradientbang/subagents/bus/bus.py)
- [src/gradientbang/subagents/bus/messages.py](src/gradientbang/subagents/bus/messages.py)
- [src/gradientbang/subagents/types.py](src/gradientbang/subagents/types.py)
- [src/gradientbang/utils/prompt_loader.py](src/gradientbang/utils/prompt_loader.py)
- [tests/integration/test_corp_garrison_ship_e2e.py](tests/integration/test_corp_garrison_ship_e2e.py)
- [tests/integration/test_task_e2e.py](tests/integration/test_task_e2e.py)
- [tests/unit/test_idle_report.py](tests/unit/test_idle_report.py)
- [tests/unit/test_summary_formatters.py](tests/unit/test_summary_formatters.py)
- [tests/unit/test_task_agent.py](tests/unit/test_task_agent.py)

</details>



The NPC & Standalone Agent Runner provides the infrastructure to execute autonomous `TaskAgent` instances outside of the primary voice-driven pipeline. This allows for background NPCs, automated corporation ship logistics, and CLI-driven testing of agent capabilities. It utilizes a local session locking mechanism to ensure ship/character state consistency and an idle reporting system to maintain conversational context during long-running tasks.

## npc-run CLI

The `npc-run.py` script serves as the primary entry point for launching standalone agents. It allows a user to assign a natural language task to either a standard character or a corporation ship.

### Execution Flow
1.  **Argument Parsing**: Accepts `actor_id` (the character issuing the command) and the `task` string. Optional `--ship-id` allows the actor to control a separate corporation ship [src/gradientbang/npc/run_npc.py:155-178]().
2.  **Session Locking**: Before connecting, it attempts to acquire a local filesystem lock to prevent multiple agents from controlling the same ship simultaneously [src/gradientbang/npc/run_npc.py:47-91]().
3.  **Game Client Initialization**: An `AsyncGameClient` is created with the target ship's ID and the actor's ID [src/gradientbang/npc/run_npc.py:202-207]().
4.  **Agent Runner**: An `AgentRunner` is started, hosting a `TaskAgent` child. The runner sends a `BusTaskRequestMessage` to the `TaskAgent` to begin execution [src/gradientbang/npc/run_npc.py:228-245]().
5.  **Shutdown**: The runner shuts down and releases the lock once the task reaches a terminal state (`COMPLETED`, `FAILED`, or `CANCELLED`) [src/gradientbang/npc/run_npc.py:247-260]().

### Session Locking Implementation
The locking system uses the `logs/ship-sessions` directory to store JSON metadata about active PIDs. If a lock exists, the runner checks if the PID is still active via `os.kill(pid, 0)` before denying access [src/gradientbang/npc/run_npc.py:39-45]().

Sources: `[src/gradientbang/npc/run_npc.py:39-91]()`, `[src/gradientbang/npc/run_npc.py:202-260]()`

## Idle Reporting & Activity Monitoring

The `IdleReportProcessor` is a Pipecat `FrameProcessor` designed to keep the player informed when the bot is silent but a `TaskAgent` is still working. It replaces standard idle controllers by integrating activity detection and cooldown logic.

### Activity Detection Logic
-   **Timer Start**: The idle timer starts only after the bot *finishes* speaking (`BotStoppedSpeakingFrame`) [src/gradientbang/pipecat_server/idle_report.py:27-30]().
-   **Cancellation**: Any user activity (`UserStartedSpeakingFrame`, `UserTextInputFrame`) or bot starting to speak (`BotStartedSpeakingFrame`, `LLMFullResponseStartFrame`) cancels the active timer [src/gradientbang/pipecat_server/idle_report.py:84-101]().
-   **Cooldown**: After an idle report is fired, a 30-second cooldown is added to the next idle period to prevent repetitive "I'm still working" messages [src/gradientbang/pipecat_server/idle_report.py:93]().

### Idle Report Data Flow
The processor triggers an `on_idle` callback. If the callback returns `True` (indicating a report was actually generated/spoken), the processor sets a `_report_in_flight` flag to prevent the report's own speech from resetting the cooldown prematurely [src/gradientbang/pipecat_server/idle_report.py:154-161]().

**Diagram: Idle Activity State Machine**
```mermaid
stateDiagram-v2
    [*] --> "WAITING_FOR_USER"
    "WAITING_FOR_USER" --> "SILENCE_MONITORING" : "UserTextInputFrame"
    "SILENCE_MONITORING" --> "IDLE_TIMER_RUNNING" : "BotStoppedSpeakingFrame"
    "IDLE_TIMER_RUNNING" --> "SILENCE_MONITORING" : "BotStartedSpeakingFrame"
    "IDLE_TIMER_RUNNING" --> "REPORT_IN_FLIGHT" : "Timer_Expired"
    "REPORT_IN_FLIGHT" --> "IDLE_TIMER_RUNNING" : "BotStoppedSpeakingFrame (with cooldown)"
    "REPORT_IN_FLIGHT" --> "SILENCE_MONITORING" : "UserStartedSpeakingFrame (Interruption)"
```
Sources: `[src/gradientbang/pipecat_server/idle_report.py:20-112]()`, `[src/gradientbang/pipecat_server/idle_report.py:143-166]()`, `[tests/unit/test_idle_report.py:47-191]()`

## Corporation Ship Control

Standalone agents can be launched to control corporation ships. This involves a specific "Actor vs Target" relationship where the `actor_id` (a corp member) provides the authorization, but the `target_id` (the ship) provides the context and location.

### Implementation Details
-   **RPC Authorization**: The `game_client.join()` call includes both IDs. The game server verifies that the actor has permission to control the ship [src/gradientbang/npc/run_npc.py:216-217]().
-   **Event Filtering**: `TaskAgent` instances receive game events via `BusGameEventMessage`. They filter these events to ensure they only react to events where the `character_id` matches the ship they are controlling [src/gradientbang/pipecat_server/subagents/bus_messages.py:9-27]().
-   **Isolation**: In a multi-agent setup (like the voice pipeline), corp ship events are broadcast to the `AgentBus` but are suppressed from the primary `VoiceAgent` LLM context to prevent "hallucinating" that the player moved when only the corp ship moved [tests/integration/test_corp_garrison_ship_e2e.py:65-118]().
-   **Tool Restrictions**: Certain tools, such as `sell_ship` or `bank_withdraw`, are restricted to player ships only and are excluded from the `TaskAgent` toolset when controlling a corp ship [src/gradientbang/pipecat_server/subagents/task_agent.py:88-94](), [tests/unit/test_task_agent.py:128-144]().

**Diagram: Standalone Runner Entity Mapping**
```mermaid
graph TD
    subgraph "CLI Space"
        "CLI_Args"["argparse.Namespace"]
    end

    subgraph "Code Entity Space"
        "CLI_Args" --> "npc_run.py"
        "npc_run.py" --> "SessionLock"["_acquire_ship_session_lock()"]
        "npc_run.py" --> "Client"["AsyncGameClient"]
        "npc_run.py" --> "Runner"["AgentRunner"]
        "Runner" --> "Bus"["AgentBus"]
        "Bus" --> "TaskAgent"["TaskAgent Class"]
        "TaskAgent" --> "ToolFiltering"["PLAYER_ONLY_TOOLS check"]
    end

    subgraph "Game Server Space"
        "Client" -- "RPC: join(target, actor)" --> "Supabase_Edge"["Edge Functions"]
    end
```
Sources: `[src/gradientbang/npc/run_npc.py:188-220]()`, `[src/gradientbang/pipecat_server/subagents/bus_messages.py:9-27]()`, `[tests/integration/test_corp_garrison_ship_e2e.py:65-118]()`, `[src/gradientbang/pipecat_server/subagents/task_agent.py:88-94]()`

## Task Groups and Concurrency

The runner infrastructure supports structured concurrent execution through `TaskGroup` and `TaskGroupContext`. This allows a parent agent (or the runner) to manage multiple sub-tasks and stream their progress.

### Task Management Classes
| Class | Role |
| :--- | :--- |
| `TaskGroup` | Tracks a set of `agent_names` and their `TaskStatus` [src/gradientbang/subagents/agents/task_group.py:73-91](). |
| `TaskGroupContext` | Async context manager that sends `BusTaskRequestMessage` on enter and waits for responses on exit [src/gradientbang/subagents/agents/task_group.py:128-148](). |
| `TaskStatus` | Enum for `COMPLETED`, `CANCELLED`, `FAILED`, `ERROR` [src/gradientbang/subagents/agents/task_group.py:14-30](). |

### Communication Pattern
1.  **Request**: Parent sends `BusTaskRequestMessage` via the bus [src/gradientbang/subagents/bus/messages.py:237-247]().
2.  **Updates**: Sub-agents send `BusTaskUpdateMessage` or `BusTaskStreamDataMessage` for partial progress [src/gradientbang/subagents/bus/messages.py:273-294]().
3.  **Response**: Sub-agents send `BusTaskResponseMessage` upon completion [src/gradientbang/subagents/bus/messages.py:250-261]().

**Diagram: Task Lifecycle Messaging**
```mermaid
sequenceDiagram
    participant Parent as "Agent (Parent)"
    participant Bus as "AgentBus"
    participant Sub as "TaskAgent (Sub)"

    Parent->>Bus: "BusTaskRequestMessage"
    Bus->>Sub: "dispatch task"
    Note over Sub: "Autonomous Execution"
    Sub->>Bus: "BusTaskUpdateMessage (STEP/ACTION)"
    Bus->>Parent: "relay update"
    Sub->>Bus: "BusTaskResponseMessage (TaskStatus)"
    Bus->>Parent: "relay response"
```

Sources: `[src/gradientbang/subagents/agents/task_group.py:1-212]()`, `[src/gradientbang/subagents/bus/messages.py:237-294]()`, `[src/gradientbang/pipecat_server/subagents/task_agent.py:1-18]()`

---

# Page: Frontend (Web Client)

# Frontend (Web Client)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/.ladle/LevaControls.tsx](client/app/.ladle/LevaControls.tsx)
- [client/app/package.json](client/app/package.json)
- [client/app/src/GameContext.tsx](client/app/src/GameContext.tsx)
- [client/app/src/components/panels/PlayerShipPanel.tsx](client/app/src/components/panels/PlayerShipPanel.tsx)
- [client/app/src/components/panels/RHSPanelContainer.tsx](client/app/src/components/panels/RHSPanelContainer.tsx)
- [client/app/src/components/panels/RHSPanelNav.tsx](client/app/src/components/panels/RHSPanelNav.tsx)
- [client/app/src/components/views/Game.tsx](client/app/src/components/views/Game.tsx)
- [client/app/src/css/index.css](client/app/src/css/index.css)
- [client/app/src/stores/game.ts](client/app/src/stores/game.ts)
- [client/app/src/stores/uiSlice.ts](client/app/src/stores/uiSlice.ts)
- [client/app/src/stories/panels.stories.tsx](client/app/src/stories/panels.stories.tsx)
- [client/app/src/types/actions.ts](client/app/src/types/actions.ts)
- [client/app/src/types/global.d.ts](client/app/src/types/global.d.ts)
- [client/app/src/types/messages.ts](client/app/src/types/messages.ts)
- [client/app/src/utils/tailwind.ts](client/app/src/utils/tailwind.ts)
- [client/package.json](client/package.json)
- [client/pnpm-lock.yaml](client/pnpm-lock.yaml)
- [client/starfield/package.json](client/starfield/package.json)

</details>



The Frontend is a React-based single-page application that provides the visual interface for Gradient Bang. It handles real-time communication with AI agents via the Pipecat framework, renders interactive 2D/3D visualizations, and manages complex game state through a modular architecture.

For backend game server details, see [Backend (Game Server)](#4). For AI agent systems, see [AI Agent System](#5).

---

## Tech Stack

The frontend is built as a **pnpm monorepo** workspace with two core packages:

| Package | Purpose | Key Technologies |
|---------|---------|------------------|
| `@gradient-bang/app` | Main web application | React 19, Vite, Zustand, Radix UI, Pipecat |
| `@gradient-bang/starfield` | 3D background effects | Three.js, React Three Fiber, React Spring |

**Core Dependencies:**

- **Framework:** React 19.1.0 with TypeScript 5.9.3 [client/app/package.json:45-46]()
- **Build Tool:** Vite 7.0.4 with `@vitejs/plugin-react` [client/app/package.json:64-69]()
- **State Management:** Zustand 5.0.8 with Immer 10.1.3 [client/app/package.json:40-55]()
- **Real-Time Communication:** `@pipecat-ai/client-js` 1.7.0, `@pipecat-ai/client-react` 1.3.0 [client/app/package.json:17-18]()
- **UI Components:** Radix UI primitives (Dialog, Dropdown, Select, etc.) [client/app/package.json:21-33]()
- **Styling:** Tailwind CSS 4.1.11, `tw-animate-css`, Framer Motion (via `motion`) [client/app/package.json:42-51]()
- **Graphics:** Three.js 0.181.2 (via starfield package), Canvas 2D (map rendering) [client/starfield/package.json:38]()
- **Layout:** `react-resizable-panels` for dynamic UI sizing [client/app/package.json:48]()
- **Dev Tools:** Ladle 5.0.3 (component storybook), Leva (controls) [client/app/package.json:59-66]()

Sources: [client/app/package.json:1-80](), [client/starfield/package.json:1-55](), [client/package.json:1-56]()

---

## Architecture Overview

The following diagram maps high-level frontend concepts to their specific code entities.

```mermaid
graph TB
    subgraph "Entry & Transport"
        Main["main.tsx<br/>App Entry"]
        PipecatProvider["RTVIClientProvider<br/>@pipecat-ai/client-react"]
        GameProvider["GameProvider<br/>GameContext.tsx"]
    end
    
    subgraph "State Management (Zustand)"
        GameStore["useGameStore<br/>stores/game.ts"]
        subgraph "Slices"
            GameSlice["createGameSlice"]
            CombatSlice["createCombatSlice"]
            TaskSlice["createTaskSlice"]
            UISlice["createUISlice"]
        end
    end
    
    subgraph "UI Component Space"
        GameView["Game.tsx<br/>Main Layout"]
        TopBar["TopBar.tsx<br/>Status HUD"]
        ShipPanel["PlayerShipPanel.tsx<br/>Inventory & Stats"]
        TaskEngines["TaskEnginesPanel.tsx<br/>AI Agent Status"]
    end
    
    subgraph "Graphics Space"
        MapFX["SectorMapFX.tsx<br/>Canvas 2D Controller"]
        Starfield["Starfield.tsx<br/>Three.js / R3F Wrapper"]
    end
    
    Main --> PipecatProvider
    PipecatProvider --> GameProvider
    GameProvider --> GameStore
    GameStore --> GameSlice & CombatSlice & TaskSlice & UISlice
    
    GameProvider --> GameView
    GameView --> TopBar & ShipPanel & TaskEngines
    
    GameView --> MapFX
    GameView --> Starfield
```

**Key Architectural Patterns:**

1. **Event-Driven Hub:** The `GameProvider` component uses `useRTVIClientEvent` to listen for `RTVIEvent.ServerMessage` and update the global store [client/app/src/GameContext.tsx:132-135]().
2. **Modular Store:** The `useGameStore` is composed of multiple slices (Game, Combat, History, Map, Quest, Settings, Task, UI) to keep state logic manageable [client/app/src/stores/game.ts:9-16]().
3. **Canvas Rendering:** The map system uses a direct Canvas 2D API for performance, while the starfield uses WebGL via Three.js [client/app/src/components/views/Game.tsx:27]().
4. **Selector Pattern:** Components use generated selectors (e.g., `useGameStore.use.uiState()`) to minimize re-renders [client/app/src/stores/game.ts:23-31]().

Sources: [client/app/src/GameContext.tsx:33-127](), [client/app/src/stores/game.ts:1-143](), [client/app/src/components/views/Game.tsx:42-105]()

---

## GameContext & Event Processing

The `GameProvider` is the brain of the frontend, bridging the network layer and the application state.

### Event Processing Flow

```mermaid
sequenceDiagram
    participant Server as Game Server
    participant Pipecat as Pipecat Client
    participant Context as GameProvider
    participant Store as useGameStore
    
    Server->>Pipecat: WebSocket Message (JSON)
    Pipecat->>Context: RTVIEvent.ServerMessage
    Context->>Context: Identify event type
    
    alt Movement Event
        Context->>Store: setSector()
        Context->>Store: setUIState("moving")
    end
    
    alt Task Event
        Context->>Store: addActiveTask()
        Context->>Store: addTaskOutput()
    end
    
    alt Status Update
        Context->>Store: setPlayer()
        Context->>Store: setShip()
    end
```

**Key Responsibilities:**
- **Initialization:** Manages the lifecycle of connecting to the bot, including checking for `starfieldReady` before setting the game to a `ready` state [client/app/src/GameContext.tsx:68-127]().
- **Event Routing:** Parses incoming `ServerMessage` objects and routes them to appropriate store actions like `updateShip`, `setSector`, or `addActiveTask` [client/app/src/GameContext.tsx:132-215]().
- **State Normalization:** Handles complex payload extraction for player IDs, ship IDs, and sector IDs to ensure store consistency [client/app/src/GameContext.tsx:140-173]().

For details, see [GameContext & Event Processing](#6.2).

Sources: [client/app/src/GameContext.tsx:1-135](), [client/app/src/types/messages.ts:9-16]()

---

## State Management (Zustand)

The frontend utilizes **Zustand** with the `subscribeWithSelector` and `immer` middlewares for robust, reactive state management.

### Store Slices

| Slice | Responsibility | Key Entities |
|-------|----------------|--------------|
| **Game** | Core game entities | `player`, `ship`, `ships`, `sector` [client/app/src/stores/game.ts:54-67]() |
| **Combat** | Active combat sessions | `activeCombatSession`, `combatRounds` [client/app/src/stores/game.ts:9]() |
| **Task** | AI agent task tracking | `activeTasks`, `taskOutputs` [client/app/src/types/messages.ts:35-54]() |
| **UI** | View state and navigation | `uiState`, `activePanel`, `activeModal`, `toasts` [client/app/src/stores/uiSlice.ts:24-30]() |
| **Settings** | Client & Bot configuration | `renderStarfield`, `botModel` [client/app/src/GameContext.tsx:81]() |

**Action Dispatching:** The store provides a `dispatchAction` method that handles sending messages to the server (e.g., `user-text-input`) and managing `fetchPromises` for asynchronous actions [client/app/src/stores/game.ts:187-199]().

For details, see [State Management (Zustand)](#6.3).

Sources: [client/app/src/stores/game.ts:1-143](), [client/app/src/stores/uiSlice.ts:1-86](), [client/app/src/types/global.d.ts:283-298]()

---

## Component Architecture

The UI is built using a panel-based architecture, allowing for a flexible and resizable interface.

- **Main View:** Uses `react-resizable-panels` to split the screen between the main game area and side panels [client/app/src/components/views/Game.tsx:105-115]().
- **Panel System:** Components like `PlayerShipPanel` and `TaskEnginesPanel` are modular and read state directly from the store [client/app/src/components/panels/PlayerShipPanel.tsx:156-160]().
- **HUD:** The `TopBar` provides a persistent HUD, while `PlayerShipPanel` shows detailed ship vitals like warp power and fighters [client/app/src/components/panels/PlayerShipPanel.tsx:69-138]().

For details, see [Component Architecture](#6.4).

Sources: [client/app/src/components/views/Game.tsx:1-161](), [client/app/src/components/panels/PlayerShipPanel.tsx:1-140]()

---

## Graphics & Rendering

### Map Rendering System
The map system (managed via `MapSlice`) handles the logic for the hex grid, warp lanes, and course plotting. The rendering is typically performed on a Canvas 2D surface for high-performance updates as the player moves through sectors [client/app/src/types/global.d.ts:245-257]().

For details, see [Map Rendering System](#6.5).

### Starfield 3D Background
The `@gradient-bang/starfield` package provides a Three.js-based background. It integrates with the main app via React Three Fiber and React Spring for smooth animations [client/starfield/package.json:31-33](). It is initialized as a singleton during the game startup sequence [client/app/src/GameContext.tsx:81-98]().

For details, see [Starfield 3D Background](#6.8).

Sources: [client/starfield/package.json:1-41](), [client/app/src/GameContext.tsx:81-98]()

---

## Child Pages

- [Application Structure](#6.1) — Monorepo organization and build setup.
- [GameContext & Event Processing](#6.2) — Server event handling and state updates.
- [State Management (Zustand)](#6.3) — Store architecture and action dispatching.
- [Component Architecture](#6.4) — UI structure and resizable panels.
- [Map Rendering System](#6.5) — Hex grid and canvas rendering.
- [Task Management UI](#6.6) — AI agent task monitoring.
- [Player & Ship UI](#6.7) — HUD and inventory management.
- [Starfield 3D Background](#6.8) — Three.js rendering.
- [UI Styling System](#6.9) — Tailwind and design tokens.

---

# Page: Application Structure

# Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/README.md](client/README.md)
- [client/app/env.example](client/app/env.example)
- [client/app/eslint.config.js](client/app/eslint.config.js)
- [client/app/package.json](client/app/package.json)
- [client/app/src/components/DottedTitle.tsx](client/app/src/components/DottedTitle.tsx)
- [client/app/src/components/panels/ShipEquipmentPanel.tsx](client/app/src/components/panels/ShipEquipmentPanel.tsx)
- [client/app/src/components/primitives/Badge.tsx](client/app/src/components/primitives/Badge.tsx)
- [client/app/src/components/primitives/DropdownMenu.tsx](client/app/src/components/primitives/DropdownMenu.tsx)
- [client/app/src/components/views/ViewContainer.tsx](client/app/src/components/views/ViewContainer.tsx)
- [client/app/src/icons.ts](client/app/src/icons.ts)
- [client/app/src/main.tsx](client/app/src/main.tsx)
- [client/app/src/mocks/ship.mock.ts](client/app/src/mocks/ship.mock.ts)
- [client/app/src/mocks/task.mock.ts](client/app/src/mocks/task.mock.ts)
- [client/app/src/sw-update.ts](client/app/src/sw-update.ts)
- [client/app/tsconfig.app.json](client/app/tsconfig.app.json)
- [client/app/vite.config.ts](client/app/vite.config.ts)
- [client/package.json](client/package.json)
- [client/pnpm-lock.yaml](client/pnpm-lock.yaml)
- [client/starfield/package.json](client/starfield/package.json)

</details>



## Purpose and Scope

This document describes the structural organization of the Gradient Bang web client codebase, including the monorepo layout, package architecture, build system configuration, and development tooling. It covers how the two main packages (`@gradient-bang/app` and `@gradient-bang/starfield`) are organized and how the build pipeline operates.

For information about React component organization, see [Component Architecture (6.4)](). For state management patterns, see [State Management (Zustand) (6.3)](). For the build and deployment process, see [Build System (8.2)]() and [Deployment (8.5)]().

---

## Monorepo Architecture

The web client is organized as a **pnpm workspace monorepo** containing two primary packages. This structure allows the main application to depend on the starfield package as a local workspace dependency while maintaining independent build configurations and development cycles.

### Directory Structure

```
client/
├── package.json           # Workspace root configuration [client/package.json:1-57]()
├── pnpm-lock.yaml        # Dependency lockfile [client/pnpm-lock.yaml:1-185]()
├── pnpm-workspace.yaml   # Workspace member definitions
├── turbo.json            # Turbo task pipeline configuration
├── app/                  # Main web application package [client/app/package.json:1-81]()
│   ├── package.json
│   ├── vite.config.ts    # [client/app/vite.config.ts:1-173]()
│   ├── tsconfig.json     # [client/app/tsconfig.app.json:1-66]()
│   ├── src/
│   │   ├── main.tsx      # Entry point [client/app/src/main.tsx:1-186]()
│   │   └── GameContext.tsx
│   └── public/
└── starfield/            # 3D background effects package [client/starfield/package.json:1-56]()
    ├── package.json
    ├── vite.config.ts
    ├── tsconfig.json
    └── src/
```

**Sources:** [client/package.json:1-40](), [client/app/package.json:1-13](), [client/starfield/package.json:1-24](), [client/README.md:1-12]()

### Workspace Configuration

The workspace root [client/package.json:1-57]() defines:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `packageManager` | `pnpm@10.14.0` | Enforces consistent package manager version [client/package.json:6]() |
| `type` | `"module"` | Enables ES module syntax throughout workspace [client/package.json:5]() |
| `engines.node` | `>=18.0.0` | Minimum Node.js version requirement [client/package.json:53-56]() |
| `turbo` | `^2.6.1` | Orchestrates builds and caching [client/package.json:39]() |

The workspace uses **Turbo** for task orchestration, enabling parallel builds and intelligent caching across packages. Build order is handled automatically based on dependency graphs [client/README.md:123]().

**Sources:** [client/package.json:1-57](), [client/README.md:1-12]()

---

## Package Relationships

The following diagram bridges the Natural Language concepts of the application with the specific Code Entities that implement them.

### Application Entity Map

```mermaid
graph TB
    subgraph "Workspace Root [@gradient-bang/workspace]"
        Root["package.json"]
        TurboConfig["turbo.json"]
        PnpmLock["pnpm-lock.yaml"]
    end
    
    subgraph "Package: app [@gradient-bang/app]"
        AppPkg["package.json"]
        MainEntry["src/main.tsx"]
        AppVite["vite.config.ts"]
        GameStore["src/stores/game.ts"]
        PipecatStore["src/stores/client.ts"]
    end
    
    subgraph "Package: starfield [@gradient-bang/starfield]"
        StarPkg["package.json"]
        StarSrc["src/index.ts"]
        StarVite["vite.config.ts"]
    end
    
    subgraph "External Dependencies"
        React["react@19.1.0"]
        Zustand["zustand@5.0.8"]
        Pipecat["@pipecat-ai/client-js"]
        Three["three@0.181.2"]
    end
    
    Root -->|"manages"| AppPkg
    Root -->|"manages"| StarPkg
    
    AppPkg -->|"workspace:*"| StarPkg
    AppPkg -->|"depends on"| React
    AppPkg -->|"depends on"| Zustand
    AppPkg -->|"depends on"| Pipecat
    
    StarPkg -->|"depends on"| React
    StarPkg -->|"depends on"| Three
    StarPkg -->|"depends on"| Zustand
    
    MainEntry -.->|"imports"| GameStore
    MainEntry -.->|"imports"| PipecatStore
    AppPkg -.->|"imports"| StarSrc
```

**Key Relationships:**

- `@gradient-bang/app` depends on `@gradient-bang/starfield` via the `workspace:*` protocol [client/app/package.json:15]().
- Both packages share common dependencies like `react`, `zustand`, and `immer` [client/app/package.json:40,45,55](), [client/starfield/package.json:34,36,40]().
- The `app` entry point `main.tsx` initializes the `PipecatClient` and `GameProvider` [client/app/src/main.tsx:118-139]().
- The `app` package excludes `starfield` from its dependency optimization to ensure the local workspace version is used [client/app/vite.config.ts:161-163]().

**Sources:** [client/app/package.json:1-80](), [client/starfield/package.json:1-55](), [client/app/src/main.tsx:1-186](), [client/app/vite.config.ts:161-163]()

---

## Package: @gradient-bang/app

The main application package contains the React-based web client. It handles the core game UI, state management, and communication with the Pipecat AI bots and Supabase backend.

### Core Dependencies

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Framework** | `react@^19.1.0`, `react-dom@^19.1.0` | React 19 core [client/app/package.json:45-46]() |
| **State Management** | `zustand@^5.0.8`, `immer@^10.1.3` | Store and immutable updates [client/app/package.json:40,55]() |
| **Voice Integration** | `@pipecat-ai/client-js`, `@pipecat-ai/client-react`, `@pipecat-ai/small-webrtc-transport` | WebRTC voice bot communication [client/app/package.json:17-20]() |
| **UI Components** | `@radix-ui/react-*` (e.g., dialog, progress, slider) | Headless UI primitives [client/app/package.json:21-33]() |
| **Styling** | `tailwindcss@^4.1.11`, `motion@^12.23.24` | Styling and animations [client/app/package.json:42,50]() |
| **3D Graphics** | `@gradient-bang/starfield@workspace:*` | Three.js background effects [client/app/package.json:15]() |

**Sources:** [client/app/package.json:14-56]()

### Build Scripts

- **`dev`**: `vite --host` - Starts Vite dev server [client/app/package.json:8]().
- **`build`**: `tsc --noEmit && vite build` - Type-checks and builds production bundle [client/app/package.json:9]().
- **`stories`**: `pnpm exec ladle serve` - Launches Ladle component storybook [client/app/package.json:10]().

**Sources:** [client/app/package.json:7-13]()

---

## Package: @gradient-bang/starfield

A standalone package providing WebGL-based starfield background effects using Three.js and React Three Fiber. It is consumed by the main app as an ES module.

### Package Configuration

```json
{
  "name": "@gradient-bang/starfield",
  "version": "0.7.0",
  "type": "module",
  "main": "./dist/index.js",
  "types": "./dist/index.d.ts"
}
```

**Sources:** [client/starfield/package.json:1-8]()

### Core Dependencies

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `three` | `^0.181.2` | Core Three.js engine [client/starfield/package.json:38]() |
| `@react-three/fiber` | `^9.4.0` | React renderer for Three.js [client/starfield/package.json:33]() |
| `@react-three/drei` | `^10.7.7` | Helper components for R3F [client/starfield/package.json:32]() |
| `postprocessing` | `^6.38.0` | Post-processing effects [client/starfield/package.json:37]() |
| `zustand` | `^5.0.8` | State management [client/starfield/package.json:40]() |

**Sources:** [client/starfield/package.json:30-41]()

---

## Build System Architecture

The build system coordinates the compilation of the starfield library and the main application using Vite and Turbo.

### Build Pipeline Flow

```mermaid
graph LR
    subgraph "Source"
        StarSrc["starfield/src/"]
        AppSrc["app/src/"]
    end
    
    subgraph "Build: Starfield"
        StarVite["vite build --watch"]
        StarDts["vite-plugin-dts"]
    end
    
    subgraph "Build: App"
        AppTsc["tsc --noEmit"]
        AppVite["vite build"]
        AppPWA["vite-plugin-pwa"]
    end
    
    subgraph "Output"
        StarDist["starfield/dist/"]
        AppDist["app/dist/"]
    end
    
    StarSrc --> StarVite
    StarVite --> StarDts
    StarDts --> StarDist
    
    StarDist -->|"workspace dependency"| AppVite
    AppSrc --> AppTsc
    AppTsc --> AppVite
    AppVite --> AppPWA
    AppPWA --> AppDist
```

### Vite Configuration (`@gradient-bang/app`)

The application's `vite.config.ts` includes several critical plugins and configurations:
- `react()`: For React support [client/app/vite.config.ts:46]().
- `tailwindcss()`: For Tailwind CSS v4 [client/app/vite.config.ts:47]().
- `VitePWA()`: Configures a Progressive Web App with complex runtime caching for `.js`, `.png`, `.wav`, and `.mp4` assets [client/app/vite.config.ts:48-129]().
- `visualizer()`: Generates `bundle-analysis.html` for bundle size optimization [client/app/vite.config.ts:130-135]().
- **Maintenance Mode**: Can be toggled via `VITE_MAINTENANCE_MODE` env var [client/app/vite.config.ts:12-13]().

**Sources:** [client/app/vite.config.ts:1-173]()

---

## Initialization and Entry Point

The application initializes through `main.tsx`, which sets up the environment and top-level providers.

### Initialization Sequence

| Step | File:Line | Description |
|------|-----------|-------------|
| **Transport Selection** | [client/app/src/main.tsx:42-44]() | Determines `smallwebrtc` or `daily` transport from URL or Env. |
| **Bot Configuration** | [client/app/src/main.tsx:77-82]() | Configures the bot endpoint in the `GameStore`. |
| **Transport Creation** | [client/app/src/main.tsx:96-107]() | Lazily imports and instantiates `SmallWebRTCTransport` or `DailyTransport`. |
| **Client Instantiation** | [client/app/src/main.tsx:118-123]() | Creates the `PipecatClient` instance and stores it in `usePipecatClientStore`. |
| **Provider Wrapping** | [client/app/src/main.tsx:134-138]() | Wraps the app in `PipecatClientProvider`, `GameProvider`, and `ViewContainer`. |

### View Management

The `ViewContainer` manages high-level transitions using `AnimatePresence` [client/app/src/components/views/ViewContainer.tsx:55]():
1. **Preload**: Checks if assets are cached via `checkAssetsAreCached()` [client/app/src/components/views/ViewContainer.tsx:20-29]().
2. **Title**: Shows the title screen [client/app/src/components/views/ViewContainer.tsx:65]().
3. **Game**: Loads the main `Game` view lazily [client/app/src/components/views/ViewContainer.tsx:15,66]().

**Sources:** [client/app/src/main.tsx:1-186](), [client/app/src/components/views/ViewContainer.tsx:1-97]()

---

## TypeScript and Linting Configuration

- **TypeScript**: The workspace uses `typescript@^5.9.3` [client/package.json:40](). The app package uses `ES2023` target and `bundler` module resolution [client/app/tsconfig.app.json:4,14]().
- **Linting**: Uses `eslint` with `typescript-eslint` and `prettier` [client/package.json:29-41](). Pre-commit hooks via `husky` and `lint-staged` enforce these rules [client/package.json:43-52]().
- **Path Aliases**: The app uses `@/` as a prefix for the `src/` directory, with specific aliases for `assets`, `fx`, `views`, and `stores` [client/app/vite.config.ts:147-154](), [client/app/tsconfig.app.json:22-47]().

**Sources:** [client/package.json:28-52](), [client/app/vite.config.ts:146-160](), [client/app/tsconfig.app.json:1-66]()

---

# Page: GameContext & Event Processing

# GameContext & Event Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/src/GameContext.tsx](client/app/src/GameContext.tsx)
- [client/app/src/assets/images/splash-1.png](client/app/src/assets/images/splash-1.png)
- [client/app/src/components/CharacterSelect.tsx](client/app/src/components/CharacterSelect.tsx)
- [client/app/src/components/dialogs/BaseDialog.tsx](client/app/src/components/dialogs/BaseDialog.tsx)
- [client/app/src/components/dialogs/CharacterSelect.tsx](client/app/src/components/dialogs/CharacterSelect.tsx)
- [client/app/src/components/dialogs/IntroTutorial.tsx](client/app/src/components/dialogs/IntroTutorial.tsx)
- [client/app/src/components/dialogs/Leaderboard.tsx](client/app/src/components/dialogs/Leaderboard.tsx)
- [client/app/src/components/primitives/AlertDialog.tsx](client/app/src/components/primitives/AlertDialog.tsx)
- [client/app/src/components/primitives/Input.tsx](client/app/src/components/primitives/Input.tsx)
- [client/app/src/components/svg/InfoIconMD.tsx](client/app/src/components/svg/InfoIconMD.tsx)
- [client/app/src/components/views/JoinStatus.tsx](client/app/src/components/views/JoinStatus.tsx)
- [client/app/src/components/views/Title.tsx](client/app/src/components/views/Title.tsx)
- [client/app/src/stores/game.ts](client/app/src/stores/game.ts)
- [client/app/src/stories/dialogs.stories.tsx](client/app/src/stories/dialogs.stories.tsx)
- [client/app/src/stories/panels.stories.tsx](client/app/src/stories/panels.stories.tsx)
- [client/app/src/types/actions.ts](client/app/src/types/actions.ts)
- [client/app/src/types/global.d.ts](client/app/src/types/global.d.ts)
- [client/app/src/types/messages.ts](client/app/src/types/messages.ts)

</details>



**Purpose**: This document describes the client-side event processing system that handles real-time server messages and synchronizes game state. The `GameProvider` component acts as the central event hub, receiving WebSocket messages from the AI agent and dispatching state updates to the Zustand store.

**Scope**: This covers the React context layer, server message handling, and state synchronization. For the underlying Zustand store architecture, see [State Management (Zustand)](#6.3). For the Pipecat client that manages the WebSocket connection, see [Pipecat Pipeline Configuration](#5.5).

---

## Architecture Overview

The event processing system follows a unidirectional data flow pattern where server events arrive via the RTVI protocol, get processed by the `GameProvider`, and trigger Zustand store updates that cascade to React components.

Title: Client Event Data Flow
```mermaid
graph TB
    Server["Game Server<br/>(Supabase Edge Functions)"]
    PipecatBot["AI Voice Bot<br/>(Python/Pipecat)"]
    RTVITransport["RTVIProcessor<br/>(WebSocket/WebRTC)"]
    
    subgraph "Client Application"
        PipecatClient["PipecatClient<br/>@pipecat-ai/client-react"]
        GameProvider["GameProvider<br/>client/app/src/GameContext.tsx"]
        EventHandler["Event Handler<br/>switch(e.event)"]
        ZustandStore["Zustand Store<br/>useGameStore"]
        
        subgraph "Store Slices"
            GameSlice["GameSlice"]
            ChatSlice["ChatSlice"]
            CombatSlice["CombatSlice"]
            HistorySlice["HistorySlice"]
            TaskSlice["TaskSlice"]
            UISlice["UISlice"]
        end
        
        ReactComponents["React Components<br/>(SectorMap, Panels, etc)"]
    end
    
    Server -->|"HTTP/Events"| PipecatBot
    PipecatBot -->|"RTVI Messages"| RTVITransport
    RTVITransport -->|"WebSocket"| PipecatClient
    
    PipecatClient -->|"RTVIEvent.ServerMessage"| GameProvider
    GameProvider --> EventHandler
    EventHandler -->|"setState calls"| ZustandStore
    
    ZustandStore --> GameSlice
    ZustandStore --> ChatSlice
    ZustandStore --> CombatSlice
    ZustandStore --> HistorySlice
    ZustandStore --> TaskSlice
    ZustandStore --> UISlice
    
    ZustandStore -->|"useGameStore hooks"| ReactComponents
    
    ReactComponents -->|"dispatchAction"| GameProvider
    GameProvider -->|"sendClientMessage"| PipecatClient
```

Sources: [client/app/src/GameContext.tsx:30-132](), [client/app/src/stores/game.ts:9-15]()

---

## GameProvider Component

The `GameProvider` component wraps the application and provides three core methods via React context:

| Method | Purpose | Implementation |
|--------|---------|----------|
| `sendUserTextInput(text)` | Send text messages to AI agent (bypassing voice input) | [client/app/src/GameContext.tsx:49-63]() |
| `dispatchAction(action)` | Send RPC-style commands to game server | [client/app/src/stores/game.ts:187-218]() |
| `initialize()` | Bootstrap the game client connection and renderer | [client/app/src/GameContext.tsx:68-127]() |

### Component Structure

Title: GameProvider Internals
```mermaid
graph LR
    GameProvider["GameProvider Component"]
    
    subgraph "Hooks"
        useGameStore["useGameStore()<br/>Zustand store access"]
        usePipecatClient["usePipecatClient()<br/>WebSocket client"]
        useRTVIClientEvent["useRTVIClientEvent()<br/>RTVIEvent.ServerMessage"]
    end
    
    subgraph "Context Methods"
        sendUserTextInput["sendUserTextInput()"]
        dispatchAction["dispatchAction()"]
        initialize["initialize()"]
    end
    
    subgraph "Event Handler"
        ServerMessageCallback["useCallback handler<br/>switch(e.event)"]
    end
    
    GameProvider --> useGameStore
    GameProvider --> usePipecatClient
    GameProvider --> useRTVIClientEvent
    
    GameProvider --> sendUserTextInput
    GameProvider --> dispatchAction
    GameProvider --> initialize
    
    useRTVIClientEvent --> ServerMessageCallback
```

Sources: [client/app/src/GameContext.tsx:33-132]()

---

## Event Handler Architecture

The event handler is a single `useCallback` triggered by the `RTVIEvent.ServerMessage` event. It uses a `switch` statement to route incoming JSON payloads to appropriate store methods and utility functions.

Title: Event Routing to State
```mermaid
graph TB
    RTVIEvent["RTVIEvent.ServerMessage"]
    Callback["useRTVIClientEvent callback"]
    
    subgraph "Event Router"
        Switch["switch(e.event)"]
        
        StatusCase["case 'status.snapshot'<br/>case 'status.update'"]
        MovementCase["case 'movement.start'<br/>case 'movement.complete'"]
        CharacterCase["case 'character.moved'"]
        CombatCase["case 'combat.round_waiting'<br/>case 'combat.round_resolved'"]
        TradeCase["case 'trade.executed'<br/>case 'port.update'"]
        TaskCase["case 'task.start'<br/>case 'task.finish'<br/>case 'task_output'"]
        MapCase["case 'map.local'<br/>case 'course.plot'"]
    end
    
    subgraph "Store Updates"
        GameStoreUpdate["gameStore.setState()"]
        ActivityLog["gameStore.addActivityLogEntry()"]
        CombatUpdate["gameStore.setActiveCombatSession()"]
        TaskUpdate["gameStore.addActiveTask()"]
        MapUpdate["gameStore.setLocalMapData()"]
    end
    
    RTVIEvent --> Callback
    Callback --> Switch
    
    Switch --> StatusCase
    Switch --> MovementCase
    Switch --> CharacterCase
    Switch --> CombatCase
    Switch --> TradeCase
    Switch --> TaskCase
    Switch --> MapCase
    
    StatusCase --> GameStoreUpdate
    MovementCase --> GameStoreUpdate
    MovementCase --> ActivityLog
    CombatCase --> CombatUpdate
    CombatCase --> ActivityLog
    TradeCase --> ActivityLog
    TaskCase --> TaskUpdate
    MapCase --> MapUpdate
```

Sources: [client/app/src/GameContext.tsx:132-136](), [client/app/src/types/messages.ts:9-16]()

---

## Event Processing Flow

This sequence diagram shows how a typical server event propagates through the system, using `movement.complete` as an example.

Title: Movement Event Sequence
```mermaid
sequenceDiagram
    participant Server as "Game Server"
    participant Bot as "AI Voice Bot"
    participant WS as "WebSocket Transport"
    participant Client as "PipecatClient"
    participant Provider as "GameProvider"
    participant Store as "useGameStore"
    participant Component as "React Component"
    
    Server->>Bot: POST /functions/v1/move
    Note over Server,Bot: Player warp completes
    Server->>Bot: Event: movement.complete
    Bot->>WS: RTVI message
    WS->>Client: RTVIEvent.ServerMessage
    Client->>Provider: useRTVIClientEvent callback
    
    Provider->>Provider: switch(e.event)
    Provider->>Provider: case 'movement.complete'
    
    Provider->>Store: setState({ ship, player })
    Provider->>Store: addMovementHistory()
    Provider->>Store: setSector(sectorBuffer)
    Provider->>Store: setUIState('idle')
    
    Store->>Store: Update state
    Store-->>Component: Re-render via hooks
    Component->>Component: Display new sector
```

Sources: [client/app/src/GameContext.tsx:132-136](), [client/app/src/types/messages.ts:105-109]()

---

## Event Type Coverage

The `GameProvider` processes 30+ server event types. The system differentiates between player-owned ships and corporation ships to update the correct slice of state.

### Status & Player Events

| Event Type | Purpose | Key Payload Interface |
|------------|---------|----------------------|
| `status.snapshot` | Initial full state dump | `StatusMessage` [client/app/src/types/messages.ts:93-98]() |
| `status.update` | Incremental state update | `StatusMessage` [client/app/src/types/messages.ts:93-98]() |
| `character.moved` | Notification of other players moving | `CharacterMovedMessage` [client/app/src/types/messages.ts:145-153]() |

### Movement & Map Events

| Event Type | Purpose | Key Payload Interface |
|------------|---------|----------------------|
| `movement.start` | Begins hyperspace countdown | `MovementStartMessage` [client/app/src/types/messages.ts:100-103]() |
| `movement.complete`| Finalizes arrival in sector | `MovementCompleteMessage` [client/app/src/types/messages.ts:105-109]() |
| `course.plot` | Visual pathfinding result | `CoursePlotMessage` [client/app/src/types/messages.ts:122-127]() |
| `map.local` | Updates local sector data | `MapLocalMessage` [client/app/src/types/messages.ts:111-120]() |

### Combat Events

| Event Type | Purpose | Key Payload Interface |
|------------|---------|----------------------|
| `combat.round_waiting` | Waiting for player input | `CombatRoundWaitingMessage` [client/app/src/types/messages.ts:281-286]() |
| `combat.round_resolved`| Results of a combat turn | `CombatRoundResolvedMessage` [client/app/src/types/messages.ts:288-293]() |
| `combat.ended` | Finalization of combat | `CombatEndedMessage` [client/app/src/types/messages.ts:295-300]() |

### Trading & Task Events

| Event Type | Purpose | Key Payload Interface |
|------------|---------|----------------------|
| `trade.executed` | Successful commodity trade | `TradeExecutedMessage` [client/app/src/types/messages.ts:176-189]() |
| `task.start` | Agent begins autonomous task | `TaskStartMessage` [client/app/src/types/messages.ts:44-54]() |
| `task.finish` | Agent completes/cancels task | `TaskFinishMessage` [client/app/src/types/messages.ts:56-66]() |
| `task_output` | Real-time agent status text | `TaskOutputMessage` [client/app/src/types/messages.ts:35-38]() |

Sources: [client/app/src/types/messages.ts:1-317]()

---

## Event Correlation via Source Metadata

Many events include a `source` object that correlates server responses to client requests using `request_id`. This allows the UI to show loading states for specific actions.

### Request ID Tracking

The `dispatchAction` method creates async promises that resolve when matching events arrive:

Title: Async Action Correlation
```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant Provider as "GameProvider"
    participant Store as "useGameStore"
    participant Client as "PipecatClient"
    participant Server as "Game Server"
    
    Component->>Provider: dispatchAction({ type: 'get-my-ships', async: true })
    Provider->>Store: createFetchPromise('get-my-ships')
    Store-->>Provider: Promise<void>
    Provider->>Client: sendClientMessage('get-my-ships', {})
    Provider-->>Component: return Promise<void>
    
    Note over Component: Component awaits promise
    
    Server->>Client: Event: ships.list
    Client->>Provider: RTVIEvent.ServerMessage
    Provider->>Provider: case 'ships.list'
    Provider->>Store: setShips(data.ships)
    Provider->>Store: resolveFetchPromise('get-my-ships')
    Store->>Store: promise.resolve()
    
    Note over Component: Promise resolves, component continues
```

Sources: [client/app/src/stores/game.ts:139-141](), [client/app/src/stores/game.ts:187-218]()

---

## Initialization Flow

The `initialize()` method bootstraps the client application by coordinating the 3D renderer and the AI agent connection.

Title: Client Initialization State Machine
```mermaid
stateDiagram-v2
    [*] --> INIT: Call initialize()
    INIT --> INITIALIZING: setGameState('initializing')
    
    INITIALIZING --> CONNECTING: setGameStateMessage('Connecting to server...')
    
    CONNECTING --> READY: client.startBotAndConnect()
    CONNECTING --> ERROR: Connection fails
    
    READY --> GAME_LOOP: setGameState('ready')
    ERROR --> [*]: Display error
    GAME_LOOP --> [*]
    
    note right of CONNECTING
        Params:
        - character_id
        - access_token
        - bot start parameters
    end note
```

### Initialization Steps

1. **Set initial state** ([client/app/src/GameContext.tsx:76-78]()):
   - `setGameStateMessage(GameInitStateMessage.INIT)`
   - `setGameState('initializing')`

2. **Await Starfield renderer** ([client/app/src/GameContext.tsx:81-98]()):
   - If `renderStarfield` is enabled, the client subscribes to `starfieldReady` in the store before proceeding.

3. **Connect to bot** ([client/app/src/GameContext.tsx:103-115]()):
   - Retrieve `character_id` and `access_token` from the store.
   - Call `client.startBotAndConnect(botStartParams)` via the Pipecat client.

4. **Set ready state** ([client/app/src/GameContext.tsx:125-126]()):
   - `setGameStateMessage(GameInitStateMessage.READY)`
   - `setGameState('ready')`

Sources: [client/app/src/GameContext.tsx:68-127](), [client/app/src/stores/game.ts:36-41]()

---

## Event Buffering for Animations

Movement events use a sector buffer to decouple state updates from UI animations. This ensures that the 3D starfield and map transitions align with the hyperspace travel time.

Title: Movement State Transitions
```mermaid
graph LR
    MovementStart["movement.start event"]
    SetBuffer["setSectorBuffer(newSector)"]
    SetUIState["setUIState('moving')"]
    Animation["UI Animation<br/>(hyperspace_time)"]
    MovementComplete["movement.complete event"]
    SwapSector["setSector(sectorBuffer)"]
    
    MovementStart --> SetBuffer
    SetBuffer --> SetUIState
    SetUIState --> Animation
    Animation --> MovementComplete
    MovementComplete --> SwapSector
```

Sources: [client/app/src/types/messages.ts:100-109](), [client/app/src/stores/game.ts:119]()

---

# Page: State Management (Zustand)

# State Management (Zustand)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/.ladle/LevaControls.tsx](client/app/.ladle/LevaControls.tsx)
- [client/app/src/GameContext.tsx](client/app/src/GameContext.tsx)
- [client/app/src/components/SettingsPanel.tsx](client/app/src/components/SettingsPanel.tsx)
- [client/app/src/components/panels/PlayerShipPanel.tsx](client/app/src/components/panels/PlayerShipPanel.tsx)
- [client/app/src/components/panels/RHSPanelContainer.tsx](client/app/src/components/panels/RHSPanelContainer.tsx)
- [client/app/src/components/panels/RHSPanelNav.tsx](client/app/src/components/panels/RHSPanelNav.tsx)
- [client/app/src/components/primitives/Select.tsx](client/app/src/components/primitives/Select.tsx)
- [client/app/src/components/views/Game.tsx](client/app/src/components/views/Game.tsx)
- [client/app/src/css/index.css](client/app/src/css/index.css)
- [client/app/src/stores/game.ts](client/app/src/stores/game.ts)
- [client/app/src/stores/settingsSlice.ts](client/app/src/stores/settingsSlice.ts)
- [client/app/src/stores/uiSlice.ts](client/app/src/stores/uiSlice.ts)
- [client/app/src/stories/panels.stories.tsx](client/app/src/stories/panels.stories.tsx)
- [client/app/src/types/actions.ts](client/app/src/types/actions.ts)
- [client/app/src/types/global.d.ts](client/app/src/types/global.d.ts)
- [client/app/src/types/messages.ts](client/app/src/types/messages.ts)
- [client/app/src/utils/tailwind.ts](client/app/src/utils/tailwind.ts)
- [src/gradientbang/pipecat_server/client_message_handler.py](src/gradientbang/pipecat_server/client_message_handler.py)
- [src/gradientbang/pipecat_server/voices.py](src/gradientbang/pipecat_server/voices.py)

</details>



This document describes the Zustand-based state management architecture used in the Gradient Bang web client. It covers the modular slice pattern, custom selector utilities, state update patterns, and integration with the event system and React components.

For server event handling that updates the store, see [GameContext & Event Processing](client/app/src/GameContext.tsx). For UI component structure, see [Component Architecture](client/app/src/components/views/Game.tsx).

## Purpose and Architecture

The client uses Zustand as a lightweight state management solution, organized into **7 specialized slices** that handle different domains of application state. This modular approach avoids monolithic state management while maintaining type safety and developer ergonomics.

The store is the single source of truth for:
- **Game State**: Player attributes, current ship vitals, sector data, and fleet lists. [client/app/src/stores/game.ts:54-95]()
- **Chat & Conversation**: Message history and active speech transcription. [client/app/src/stores/game.ts:66-68]()
- **Combat**: Active sessions, participant snapshots, and round results. [client/app/src/stores/combatSlice.ts:9-15]()
- **History**: Movement logs and activity streams. [client/app/src/stores/historySlice.ts:10-14]()
- **Quests**: Active contracts, briefings (codecs), and step progress. [client/app/src/stores/questSlice.ts:21-35]()
- **Tasks**: Agent task execution, output streams, and status badges. [client/app/src/stores/taskSlice.ts:15-25]()
- **UI & Settings**: Panel visibility, modals, notifications, and audio preferences. [client/app/src/stores/uiSlice.ts:23-86](), [client/app/src/stores/settingsSlice.ts:12-41]()

**Sources:** [client/app/src/stores/game.ts:1-143](), [client/app/src/stores/questSlice.ts:21-35]()

## Store Architecture

### State Slice Distribution

```mermaid
graph TB
    subgraph "Zustand Store (useGameStore)"
        Store["useGameStore<br/>Combined Store<br/>subscribeWithSelector"]
        
        subgraph "State Slices"
            GameSlice["GameSlice<br/>player, ship, sector,<br/>ships, shipDefinitions"]
            QuestSlice["QuestSlice<br/>quests, completionData"]
            CombatSlice["CombatSlice<br/>activeCombatSession,<br/>combatHistory"]
            HistorySlice["HistorySlice<br/>movementHistory,<br/>activityLog"]
            TaskSlice["TaskSlice<br/>activeTasks, taskOutputs"]
            UISlice["UISlice<br/>uiState, panels, modals,<br/>toasts, tutorialStep"]
            SettingsSlice["SettingsSlice<br/>audio, botConfig, voice"]
        end
    end
    
    subgraph "React Components"
        GameProvider["GameProvider<br/>Event Processing"]
        GameView["Game View<br/>Layout & Panels"]
        Panels["Panel Components<br/>PlayerShipPanel, TaskEnginesPanel"]
    end
    
    subgraph "Store Utilities"
        Selectors["createSelectors()<br/>Auto-generated hooks<br/>useGameStore.use.player()"]
        Immer["Immer Producer<br/>Immutable Updates<br/>produce()"]
    end
    
    Store --> GameSlice
    Store --> QuestSlice
    Store --> CombatSlice
    Store --> HistorySlice
    Store --> TaskSlice
    Store --> UISlice
    Store --> SettingsSlice
    
    Selectors --> Store
    Immer --> Store
    
    GameProvider -->|"reads/writes"| Store
    GameView -->|"reads"| Store
    Panels -->|"reads/writes"| Store
    
    GameProvider -->|"processes 30+ event types"| GameSlice
```

**Sources:** [client/app/src/stores/game.ts:9-16](), [client/app/src/GameContext.tsx:132-135]()

## Store Creation Pattern

The store is created using Zustand's `create` function with `subscribeWithSelector` middleware, which enables granular subscriptions to specific state slices. Each slice is created by a `StateCreator` function and combined into the final store.

### Slice Composition

The `useGameStore` is composed by passing the `set`, `get`, and `store` arguments to individual slice creators:

| Slice Creator | Key Responsibility | File Reference |
|---------------|-------------------|----------------|
| `createGameSlice` | Player/Ship/Sector data | [client/app/src/stores/game.ts:146]() |
| `createUISlice` | Modals, Toasts, Panels | [client/app/src/stores/uiSlice.ts:88]() |
| `createSettingsSlice` | Audio, Bot Params, Voice | [client/app/src/stores/settingsSlice.ts:64]() |
| `createCombatSlice` | Combat Rounds & Actions | [client/app/src/stores/combatSlice.ts:17]() |
| `createTaskSlice` | AI Agent Task Management | [client/app/src/stores/taskSlice.ts:27]() |

**Sources:** [client/app/src/stores/game.ts:9-17](), [client/app/src/stores/game.ts:146-185]()

## Custom Selector Pattern

The store uses a custom selector utility that auto-generates typed hooks for every state property. This eliminates boilerplate and ensures that components only re-render when specific keys change.

### Selector Logic

```typescript
// From game.ts:23-31
const createSelectors = <S extends UseBoundStore<StoreApi<object>>>(_store: S) => {
  const store = _store as WithSelectors<typeof _store>
  store.use = {}
  for (const k of Object.keys(store.getState())) {
    ;(store.use as Record<string, () => unknown>)[k] = () => store((s) => s[k as keyof typeof s])
  }

  return store
}
```

Usage in components:
- `const uiState = useGameStore.use.uiState()` [client/app/src/components/views/Game.tsx:43]()
- `const uiMode = useGameStore.use.uiMode()` [client/app/src/components/views/Game.tsx:44]()
- `const shipsState = useGameStore.use.ships()` [client/app/src/components/panels/PlayerShipPanel.tsx:156]()

**Sources:** [client/app/src/stores/game.ts:23-31](), [client/app/src/components/views/Game.tsx:43-50]()

## GameSlice: Core Game State

The `GameSlice` manages core gameplay data including player status, ship state, and sector information.

### State Structure

```mermaid
graph TB
    subgraph "GameSlice (Core State)"
        Player["player: PlayerSelf<br/>credits_in_bank, sectors_visited"]
        Ship["ship: ShipSelf<br/>cargo, warp_power, credits"]
        Ships["ships: ActiveProperty&lt;ShipSelf[]&gt;<br/>Fleet (personal + corp)"]
        Sector["sector: Sector<br/>current location, players, port"]
        Definitions["shipDefinitions: ShipDefinition[]<br/>Ship yard data"]
    end
    
    subgraph "Actions"
        SetPlayer["setPlayer(Partial&lt;PlayerSelf&gt;)"]
        SetShip["setShip(Partial&lt;ShipSelf&gt;)"]
        UpdateShip["updateShip(Partial&lt;ShipSelf&gt; & {ship_id})"]
        Dispatch["dispatchAction(GameAction)"]
    end
    
    GameSlice --> Player
    GameSlice --> Ship
    GameSlice --> Ships
    GameSlice --> Sector
    GameSlice --> Definitions
```

**Sources:** [client/app/src/stores/game.ts:54-95](), [client/app/src/types/global.d.ts:12-20](), [client/app/src/types/global.d.ts:97-105]()

## UISlice: Interaction & Tutorial

The `UISlice` manages the complex layout states and the interactive tutorial system.

### Panel & Modal Management
The UI uses `activePanel` and `activeSubPanel` to control the Right-Hand Side (RHS) container. [client/app/src/stores/uiSlice.ts:49-50]()
- **Active Panels**: `logs`, `sector`, `player`, `trade`, `task_history`, `contracts`, `task_stream`. [client/app/src/components/panels/RHSPanelContainer.tsx:113-119]()
- **UI Modes**: `tasks` (Task Engine view) or `map` (Big Map view). [client/app/src/stores/uiSlice.ts:30-31]()

### Tutorial System
The slice tracks `tutorialActive`, `tutorialStep`, and `tutorialRevealed` elements. It includes a `handleTutorialStep` action that triggers specific UI highlights or panel switches based on the tutorial target (e.g., "contracts", "ship.vitals"). [client/app/src/stores/uiSlice.ts:146-176]()

**Sources:** [client/app/src/stores/uiSlice.ts:23-86](), [client/app/src/components/panels/RHSPanelContainer.tsx:81-120]()

## SettingsSlice: Preferences & Bot Connection

The `SettingsSlice` handles persistent user preferences and the configuration used to spawn AI agents.

### Bot Start Parameters
The `getBotStartParams` function constructs the `APIRequest` required by the Pipecat client to connect to the backend. It merges character authentication with UI settings like voice and personality.

```typescript
// From settingsSlice.ts:97-132
getBotStartParams: (characterId?: string, accessToken?: string): APIRequest => {
  // ...
  const requestData = {
    body: {
      ...(characterId && { character_id: characterId }),
      ...(get().settings.voice !== DEFAULT_VOICE && { voice: get().settings.voice }),
      ...(getPersonalityTone(get().settings.personality) && {
        personality_tone: getPersonalityTone(get().settings.personality),
      }),
      bypass_tutorial: get().bypassTutorial,
    },
  }
  // ...
}
```

**Sources:** [client/app/src/stores/settingsSlice.ts:12-41](), [client/app/src/stores/settingsSlice.ts:97-132]()

## Integration with Event System

The store is updated by the `GameProvider` component, which listens for `RTVIEvent.ServerMessage` from the Pipecat client.

### Event Processing Flow

```mermaid
sequenceDiagram
    participant Server
    participant Pipecat as RTVI Client
    participant Context as GameProvider
    participant Store as useGameStore
    
    Server->>Pipecat: Event (e.g. "status.snapshot")
    Pipecat->>Context: RTVIEvent.ServerMessage
    Context->>Context: getPayloadPlayerId(), getPayloadShipId()
    
    alt Event: status.snapshot
        Context->>Store: setPlayer(payload.player)
        Context->>Store: setShip(payload.ship)
        Context->>Store: setSector(payload.sector)
    else Event: ship.destroyed
        Context->>Store: updateShip({ship_id, destroyed_at})
    else Event: task.output
        Context->>Store: addTaskOutput(task_id, text)
    end
```

**Sources:** [client/app/src/GameContext.tsx:132-204](), [client/app/src/GameContext.tsx:300-350]()

## State Persistence

The `SettingsSlice` utilizes a utility `getLocalSettings()` and `setLocalSettings()` to persist user preferences (volume, quality presets, UI mode) to `localStorage`. [client/app/src/stores/settingsSlice.ts:6-76]()

**Sources:** [client/app/src/stores/settingsSlice.ts:43-79](), [client/app/src/stores/uiSlice.ts:224-237]()

---

# Page: Component Architecture

# Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/.ladle/LevaControls.tsx](client/app/.ladle/LevaControls.tsx)
- [client/app/src/components/PipecatClientAudio.tsx](client/app/src/components/PipecatClientAudio.tsx)
- [client/app/src/components/TextInputControl.tsx](client/app/src/components/TextInputControl.tsx)
- [client/app/src/components/TopBar.tsx](client/app/src/components/TopBar.tsx)
- [client/app/src/components/TopBarCreditBalance.tsx](client/app/src/components/TopBarCreditBalance.tsx)
- [client/app/src/components/UserMicControl.tsx](client/app/src/components/UserMicControl.tsx)
- [client/app/src/components/conversation/ConversationPanel.tsx](client/app/src/components/conversation/ConversationPanel.tsx)
- [client/app/src/components/mobile/Map.tsx](client/app/src/components/mobile/Map.tsx)
- [client/app/src/components/mobile/TopBar.tsx](client/app/src/components/mobile/TopBar.tsx)
- [client/app/src/components/mobile/index.tsx](client/app/src/components/mobile/index.tsx)
- [client/app/src/components/panels/PlayerShipPanel.tsx](client/app/src/components/panels/PlayerShipPanel.tsx)
- [client/app/src/components/panels/RHSPanelContainer.tsx](client/app/src/components/panels/RHSPanelContainer.tsx)
- [client/app/src/components/panels/RHSPanelNav.tsx](client/app/src/components/panels/RHSPanelNav.tsx)
- [client/app/src/components/primitives/Button.tsx](client/app/src/components/primitives/Button.tsx)
- [client/app/src/components/primitives/Card.tsx](client/app/src/components/primitives/Card.tsx)
- [client/app/src/components/primitives/index.ts](client/app/src/components/primitives/index.ts)
- [client/app/src/components/views/Game.tsx](client/app/src/components/views/Game.tsx)
- [client/app/src/css/index.css](client/app/src/css/index.css)
- [client/app/src/css/utilities.css](client/app/src/css/utilities.css)
- [client/app/src/mocks/player.mock.ts](client/app/src/mocks/player.mock.ts)
- [client/app/src/stores/uiSlice.ts](client/app/src/stores/uiSlice.ts)
- [client/app/src/utils/formatting.ts](client/app/src/utils/formatting.ts)
- [client/app/src/utils/tailwind.ts](client/app/src/utils/tailwind.ts)

</details>



## Purpose and Scope

This document describes the client-side component architecture of the Gradient Bang web application. It covers the React component hierarchy, layout system, panel organization, and UI state management. For information about state management stores, see **6.3 State Management (Zustand)**. For rendering systems like maps and starfield, see **6.5 Map Rendering System** and **6.8 Starfield 3D Background**.

---

## Overview

The Gradient Bang web client uses a modular component architecture built on React 19 with TypeScript. The design emphasizes:

- **Resizable layout** using `react-resizable-panels` for user-customizable panel sizes [client/app/src/components/views/Game.tsx:4-61]().
- **Panel-based navigation** where content switches based on UI state and user interaction [client/app/src/components/panels/RHSPanelNav.tsx:78-114]().
- **Primitive component library** for consistent UI elements like buttons, cards, and inputs [client/app/src/components/primitives/Button.tsx:1-10]().
- **Animation support** via Framer Motion (and `motion/react`) for smooth transitions between game states [client/app/src/components/views/Game.tsx:3-158]().
- **Container queries** for responsive panel content using Tailwind's `@container` directive [client/app/src/components/views/Game.tsx:116-116]().

---

## Main Layout Structure

### Top-Level Component Hierarchy

The `Game` component serves as the root layout container, organizing all major UI sections. It manages the high-level `uiState` (e.g., "combat") and `uiMode` (e.g., "tasks" vs "map") [client/app/src/components/views/Game.tsx:43-160]().

```mermaid
graph TB
    Game["Game Component<br/>(views/Game.tsx)"]
    
    Group["react-resizable-panels<br/>Group (horizontal)"]
    MainPanel["Main Panel<br/>(Panel)"]
    AsidePanel["Aside Panel<br/>(Panel)"]
    
    TopBar["TopBar"]
    ActivityStream["ActivityStream"]
    TaskEngines["TaskEnginesPanel"]
    BigMap["BigMapPanel"]
    ConvPanel["ConversationPanel"]
    
    PlayerShip["PlayerShipPanel"]
    RHSContainer["RHSPanelContainer"]
    RHSNav["RHSPanelNav"]
    
    Overlays["Overlay Components"]
    ScreenContainer["ScreenContainer"]
    ToastContainer["ToastContainer"]
    Starfield["Starfield"]
    PipecatAudio["PipecatClientAudio"]
    
    Game --> Group
    Game --> Overlays
    
    Group --> MainPanel
    Group --> AsidePanel
    
    MainPanel --> TopBar
    MainPanel --> ActivityStream
    MainPanel --> TaskEngines
    MainPanel --> BigMap
    MainPanel --> ConvPanel
    
    AsidePanel --> PlayerShip
    AsidePanel --> RHSContainer
    AsidePanel --> RHSNav
    
    Overlays --> ScreenContainer
    Overlays --> ToastContainer
    Overlays --> Starfield
    Overlays --> PipecatAudio
```

**Sources:** [client/app/src/components/views/Game.tsx:43-160]()

### Panel Layout Configuration

The layout uses a horizontal split. The `Main` panel contains the primary viewport (Map or Task Engines), while the `Aside` panel contains ship vitals and auxiliary information [client/app/src/components/views/Game.tsx:106-160]().

| Panel | Role | Content |
|-------|------|---------|
| Main (Left) | Primary Viewport | `TopBar`, `BigMapPanel` or `TaskEnginesPanel`, `ActivityStream`, `ConversationPanel`, `UIModeToggle` |
| Aside (Right) | Auxiliary | `PlayerShipPanel`, `RHSPanelContainer` (Tabs), `RHSPanelNav` |

The `Aside` panel is collapsible and its state is tracked via `isCollapsed` to adjust the UI accordingly [client/app/src/components/views/Game.tsx:52-61]().

**Sources:** [client/app/src/components/views/Game.tsx:106-160]()

---

## Right-Hand Side (RHS) Panel System

### Panel Navigation and State

The RHS panel system uses a tab-based navigation pattern. The `activePanel` property in `UISlice` determines which content is displayed in the `RHSPanelContainer` [client/app/src/components/panels/RHSPanelContainer.tsx:81-120]().

```mermaid
graph LR
    UISlice["UISlice<br/>(stores/uiSlice.ts)"]
    RHSNav["RHSPanelNav<br/>(Tab Navigation)"]
    RHSContainer["RHSPanelContainer<br/>(Content Switcher)"]
    
    SectorPanel["SectorPanel"]
    PlayerPanel["PlayerPanel"]
    TradePanel["TradePanel"]
    TaskPanel["TaskPanel (History)"]
    ContractsPanel["ContractsPanel"]
    LogsPanel["LogsPanel (Waves)"]
    
    UISlice -->|"activePanel"| RHSNav
    UISlice -->|"activePanel"| RHSContainer
    RHSNav -->|"setActivePanel()"| UISlice
    
    RHSContainer -.->|"sector"| SectorPanel
    RHSContainer -.->|"player"| PlayerPanel
    RHSContainer -.->|"trade"| TradePanel
    RHSContainer -.->|"task_history"| TaskPanel
    RHSContainer -.->|"contracts"| ContractsPanel
    RHSContainer -.->|"logs"| LogsPanel
```

**Sources:** [client/app/src/components/panels/RHSPanelNav.tsx:78-135](), [client/app/src/components/panels/RHSPanelContainer.tsx:81-120]()

### Tab Definitions and Hotkeys

The RHS navigation supports global hotkeys for quick switching between panels. If a user is in combat, certain panels are disabled to focus the UI on tactical information [client/app/src/components/panels/RHSPanelNav.tsx:84-114]().

| Tab ID | Label | Hotkey | Combat Availability |
|--------|-------|--------|---------------------|
| `sector` | Sector | `S` | Available (Crosshair Icon) |
| `player` | Player | `P` | Disabled |
| `trade` | Trade | `T` | Disabled |
| `task_history`| History| `H` | Disabled |
| `contracts` | Contracts| `C` | Disabled |
| `logs` | Waves | `W` | Available |

**Sources:** [client/app/src/components/panels/RHSPanelNav.tsx:84-135]()

### Sub-Panel System

The `RHSSubPanel` provides a slide-in layer for detailed views (e.g., viewing a specific task's details). It uses `AnimatePresence` for smooth entry/exit and dims the main RHS content [client/app/src/components/panels/RHSPanelContainer.tsx:13-56]().

**Sources:** [client/app/src/components/panels/RHSPanelContainer.tsx:13-56]()

---

## Core UI Components

### TopBar

The `TopBar` is the persistent header providing global status and navigation. It includes:
- **CharacterBadge**: Displays player identity and rank [client/app/src/components/TopBar.tsx:39-39]().
- **TopBarCreditBalance**: An animated currency display that handles credit updates with sound effects and "delta bubbles" [client/app/src/components/TopBarCreditBalance.tsx:40-150]().
- **Corporation Access**: A clickable button to view corporation details if the player is in one [client/app/src/components/TopBar.tsx:41-50]().
- **Action Buttons**: Quick access to Leaderboard, Settings, and Disconnect [client/app/src/components/TopBar.tsx:55-108]().

**Sources:** [client/app/src/components/TopBar.tsx:30-111](), [client/app/src/components/TopBarCreditBalance.tsx:1-131]()

### Player Ship Panel

The `PlayerShipPanel` displays the status of the player's primary ship and any corporation ships. It includes specialized badges for fuel, shields, and fighters [client/app/src/components/panels/PlayerShipPanel.tsx:16-24]().

- **ShipCard**: Represents an individual ship with its vitals and current task status [client/app/src/components/panels/PlayerShipPanel.tsx:51-139]().
- **Combat Visuals**: Animates with a `PlayerShipCombatMarker` when a ship enters combat [client/app/src/components/panels/PlayerShipPanel.tsx:70-74]().

**Sources:** [client/app/src/components/panels/PlayerShipPanel.tsx:1-155]()

---

## UI State and Styling

### UISlice Store

The `UISlice` manages transient UI states that aren't strictly part of the game engine's logic but are critical for the user experience [client/app/src/stores/uiSlice.ts:23-86]().

- **Look Mode**: A state where the UI is hidden, allowing the user to pan the 3D starfield [client/app/src/stores/uiSlice.ts:64-67]().
- **Tutorial System**: Tracks `tutorialActive`, `tutorialStep`, and `tutorialRevealed` elements to guide new players [client/app/src/stores/uiSlice.ts:71-78]().
- **Highlighting**: Allows the system (or tutorial) to highlight specific UI elements by ID [client/app/src/stores/uiSlice.ts:60-62]().

**Sources:** [client/app/src/stores/uiSlice.ts:1-86]()

### Styling and Visual Effects

The application uses a custom Tailwind configuration with specialized utilities for a "high-tech" sci-fi aesthetic [client/app/src/css/index.css:10-75]().

- **Elbows**: Decorative corner borders applied via the `elbow` utility [client/app/src/css/utilities.css:1-37]().
- **Brackets**: Vertical caps used for framing UI elements like the minimap container [client/app/src/css/utilities.css:105-138]().
- **Dither Masks**: Used in `RHSPanelContainer` to create a faded transparency effect [client/app/src/components/panels/RHSPanelContainer.tsx:90-104]().
- **Theme Variables**: Defines a terminal-inspired palette including `oklch` colors for `success`, `warning`, and `fuel` [client/app/src/css/index.css:11-52]().

**Sources:** [client/app/src/css/index.css:10-75](), [client/app/src/css/utilities.css:1-166](), [client/app/src/components/panels/RHSPanelContainer.tsx:90-104]()

---

## Development and Mocking

### Ladle and Leva Controls

For rapid component development, the project uses **Ladle** combined with **Leva** to provide a GUI for manipulating game state and triggering mock events [client/app/.ladle/LevaControls.tsx:33-53]().

```mermaid
graph TB
    Ladle["Ladle Environment"]
    Leva["LevaControls.tsx"]
    GameStore["useGameStore"]
    
    Leva -->|"dispatchAction()"| GameStore
    Leva -->|"setSector()"| GameStore
    Leva -->|"addToast()"| GameStore
    
    subgraph MockControls ["Mock Folders"]
        Ships["Ships (Destroy/Target/Combat)"]
        Map["Map (Set Sector/ID)"]
        Onboarding["Onboarding Flow"]
        Trade["Trade Actions"]
    end
    
    Leva --> MockControls
```

**Sources:** [client/app/.ladle/LevaControls.tsx:33-178]()

---

# Page: Map Rendering System

# Map Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/.ladle/components.tsx](client/app/.ladle/components.tsx)
- [client/app/.ladle/useMapControls.tsx](client/app/.ladle/useMapControls.tsx)
- [client/app/src/components/FullScreenLoader.tsx](client/app/src/components/FullScreenLoader.tsx)
- [client/app/src/components/MapLegends.tsx](client/app/src/components/MapLegends.tsx)
- [client/app/src/components/MapZoomControls.tsx](client/app/src/components/MapZoomControls.tsx)
- [client/app/src/components/SectorMap.tsx](client/app/src/components/SectorMap.tsx)
- [client/app/src/components/panels/BigMapPanel.tsx](client/app/src/components/panels/BigMapPanel.tsx)
- [client/app/src/components/panels/MiniMapPanel.tsx](client/app/src/components/panels/MiniMapPanel.tsx)
- [client/app/src/components/screens/ScreenContainer.tsx](client/app/src/components/screens/ScreenContainer.tsx)
- [client/app/src/fx/map/MapIcons.ts](client/app/src/fx/map/MapIcons.ts)
- [client/app/src/fx/map/SectorMapFX.tsx](client/app/src/fx/map/SectorMapFX.tsx)
- [client/app/src/mocks/map.mock.ts](client/app/src/mocks/map.mock.ts)
- [client/app/src/stores/mapSlice.ts](client/app/src/stores/mapSlice.ts)
- [client/app/src/stories/game.stories.tsx](client/app/src/stories/game.stories.tsx)
- [client/app/src/stories/map.stories.tsx](client/app/src/stories/map.stories.tsx)
- [client/app/src/types/constants.ts](client/app/src/types/constants.ts)
- [client/app/src/utils/map.ts](client/app/src/utils/map.ts)

</details>



## Purpose and Scope

The Map Rendering System provides high-performance HTML Canvas-based rendering of the game's universe map. It displays sectors as hexagons on a hex-grid layout, connected by lanes (edges), with support for spatial filtering, camera controls, course plot visualization, and interactive elements. The system is optimized for rendering hundreds of sectors at 60 FPS with smooth animations.

For information about how map data is fetched from the backend, see [Database Access Patterns](#4.2). For details on movement mechanics that utilize the map, see [Movement System](#7.1).

---

## Architecture Overview

The map rendering system consists of three layers: a low-level canvas controller (`SectorMapFX`), a React wrapper component (`SectorMap`), and consumer components that instantiate maps with specific configurations.

### System Architecture Diagram

Title: Map Rendering Component Hierarchy
```mermaid
graph TB
    subgraph "Consumer Layer"
        BigMapPanel["BigMapPanel<br/>client/app/src/components/panels/BigMapPanel.tsx<br/>Full screen universe map"]
        MiniMapPanel["MiniMapPanel<br/>client/app/src/components/panels/MiniMapPanel.tsx<br/>Compact overview"]
        MiniMapStory["MiniMapStory<br/>client/app/src/stories/map.stories.tsx<br/>Ladle component dev"]
    end
    
    subgraph "React Wrapper Layer"
        SectorMap["SectorMap Component<br/>client/app/src/components/SectorMap.tsx<br/>React.memo + lifecycle management"]
    end
    
    subgraph "Canvas Controller Layer"
        SectorMapFX["SectorMapFX Controller<br/>client/app/src/fx/map/SectorMapFX.tsx<br/>Pure canvas rendering logic"]
    end
    
    subgraph "State Management"
        GameStore["useGameStore<br/>client/app/src/stores/game.ts<br/>Zustand store"]
        MapSlice["MapSlice<br/>client/app/src/stores/mapSlice.ts<br/>Map-specific state"]
    end
    
    subgraph "Type Definitions"
        GlobalTypes["global.d.ts<br/>MapSectorNode, MapLane,<br/>CoursePlot, MapData"]
    end
    
    BigMapPanel --> SectorMap
    MiniMapPanel --> SectorMap
    MiniMapStory --> SectorMap
    
    SectorMap --> SectorMapFX
    SectorMap --> GameStore
    
    GameStore --> MapSlice
    MapSlice --> MapData["regional_map_data: MapData<br/>local_map_data: MapData<br/>course_plot: CoursePlot"]
    MapData --> GlobalTypes
    
    SectorMapFX --> GlobalTypes
```

**Sources:** [client/app/src/components/SectorMap.tsx:1-11](), [client/app/src/fx/map/SectorMapFX.tsx:24-69](), [client/app/src/components/panels/BigMapPanel.tsx:131-167](), [client/app/src/components/panels/MiniMapPanel.tsx:39-126]()

---

## Data Model

The map operates on a graph structure where sectors are nodes and lanes are directed edges. The data model is designed for efficient spatial queries and rendering.

Title: Map Entity Relationships
```mermaid
graph LR
    MapData["MapData<br/>type: MapSectorNode[]"]
    MapSectorNode["MapSectorNode"]
    MapLane["MapLane"]
    CoursePlot["CoursePlot<br/>(optional overlay)"]
    
    MapData --> MapSectorNode
    MapSectorNode --> MapLane
    MapSectorNode --> Position["position: [hexX, hexY]"]
    MapSectorNode --> Metadata["visited: boolean<br/>source: 'player'|'corp'|'both'<br/>port?: PortBase<br/>garrison?: GarrisonInfo"]
    
    MapLane --> Target["to: sector_id"]
    MapLane --> Attributes["two_way: boolean"]
    
    CoursePlot --> Path["path: number[]<br/>from_sector: number<br/>to_sector: number"]
```

### MapSectorNode Structure

| Field | Type | Description |
|-------|------|-------------|
| `id` | `number` | Unique sector identifier [client/app/src/mocks/map.mock.ts:10]() |
| `position` | `[number, number]` | Hex grid coordinates `[hexX, hexY]` [client/app/src/mocks/map.mock.ts:33]() |
| `lanes` | `MapLane[]` | Outgoing connections to other sectors [client/app/src/mocks/map.mock.ts:12-29]() |
| `visited` | `boolean` | Whether player has visited this sector [client/app/src/mocks/map.mock.ts:32]() |
| `source` | `"player" \| "corp" \| "both"` | Source of map knowledge [client/app/src/mocks/map.mock.ts:31]() |
| `port` | `PortBase \| null` | Port object containing code and mega-status [client/app/src/mocks/map.mock.ts:102-105]() |
| `garrison` | `GarrisonInfo?` | Information about corporation control [client/app/src/mocks/map.mock.ts:142-145]() |
| `hops_from_center` | `number` | Pathfinding distance from center sector [client/app/src/mocks/map.mock.ts:41]() |

**Sources:** [client/app/src/mocks/map.mock.ts:8-342](), [client/app/src/utils/map.ts:14-50]()

---

## Core Components

### SectorMapFX Controller

The `SectorMapFX` controller is a stateful class that manages canvas rendering. It is instantiated once per map instance and persists across React re-renders.

Title: SectorMapFX Internal Data Flow
```mermaid
graph TB
    subgraph "SectorMapFX Controller"
        createController["createSectorMapController()<br/>client/app/src/fx/map/SectorMapFX.tsx:1635<br/>Factory function"]
        Controller["SectorMapController<br/>Stateful instance"]
        
        createController --> Controller
        
        Controller --> updateProps["updateProps(props)<br/>Updates configuration"]
        Controller --> moveToSector["moveToSector(sectorId, data)<br/>Animates camera"]
        Controller --> render["render()<br/>Triggers redraw"]
        Controller --> setOnNodeClick["setOnNodeClick(callback)<br/>Sets click handler"]
        
        Controller --> InternalState["Internal State<br/>canvas, ctx, cameraState,<br/>animationState, config"]
        Controller --> RenderLoop["Render Loop<br/>requestAnimationFrame"]
    end
```

**Key Methods:**

- **`createSectorMapController(canvas, props)`**: Factory function that initializes the controller [client/app/src/fx/map/SectorMapFX.tsx:1635]().
- **`updateProps(props)`**: Updates width, height, data, config, maxDistance, coursePlot, ships, and `combatSectors` [client/app/src/fx/map/SectorMapFX.tsx:1638]().
- **`moveToSector(sectorId, data?)`**: Animates camera to center on specified sector [client/app/src/fx/map/SectorMapFX.tsx:1642]().
- **`render()`**: Triggers immediate re-render without animation [client/app/src/fx/map/SectorMapFX.tsx:1644]().

**Sources:** [client/app/src/fx/map/SectorMapFX.tsx:1630-1650]()

### SectorMap React Wrapper

The `SectorMap` component is a memoized React wrapper that handles lifecycle and optimization. It creates the controller once and updates it efficiently using change detection.

Title: SectorMap Lifecycle and Optimization
```mermaid
graph TB
    subgraph "SectorMap Component Lifecycle"
        Props["Props<br/>center_sector_id, current_sector_id,<br/>map_data, config, maxDistance,<br/>coursePlot, ships, onNodeClick"]
        
        Memo["React.memo<br/>areMapPropsEqual()<br/>client/app/src/components/SectorMap.tsx:497"]
        
        Props --> Memo
        
        Memo --> Effects["useEffect Hooks"]
        
        Effects --> InitEffect["Init Effect<br/>Create controller once"]
        Effects --> UpdateEffect["Update Effect<br/>Detect changes, call updateProps"]
        
        UpdateEffect --> ChangeDetection["Change Detection<br/>mapTopologyChanged()<br/>courseplotsEqual()"]
        
        ChangeDetection --> UpdateController["Update Controller<br/>controller.updateProps()<br/>controller.moveToSector()"]
    end
```

**Performance Strategy:**

1. **Memo Comparator**: `areMapPropsEqual` [client/app/src/components/SectorMap.tsx:497-530]() performs cheap reference equality checks.
2. **Heavy Diffing**: `mapTopologyChanged` [client/app/src/components/SectorMap.tsx:91-112]() and `courseplotsEqual` [client/app/src/components/SectorMap.tsx:114-126]() detect structural changes.
3. **Early Exit**: The update effect [client/app/src/components/SectorMap.tsx:271-281]() skips rendering if no meaningful changes are detected.
4. **Combat Overlays**: Toggling `combatSectors` triggers a cheap `controller.render()` without altering topology or camera state [client/app/src/components/SectorMap.tsx:64-67]().

**Sources:** [client/app/src/components/SectorMap.tsx:1-535]()

---

## Camera and Spatial Filtering

The camera system supports pan, zoom, and automatic framing. Spatial filtering culls distant sectors to improve performance.

**Spatial Filtering Algorithm:**
The system filters sectors based on their world-space distance from the center sector.
1. Calculates `maxWorldDistance` based on `maxDistance` prop [client/app/src/fx/map/SectorMapFX.tsx:496]().
2. Iterates through map data to find sectors within that radius [client/app/src/fx/map/SectorMapFX.tsx:499-509]().

**Camera Framing:**
- **`calculateCameraTransform()`**: Computes optimal zoom and offsets to fit filtered sectors in the viewport [client/app/src/fx/map/SectorMapFX.tsx:534-554]().
- **`interpolateCameraState()`**: Handles smooth transitions between camera states [client/app/src/fx/map/SectorMapFX.tsx:443-461]().
- **`mapFitEpoch`**: A monotonic counter used to force re-renders when a map fit (zoom-to-bounds) resolution occurs [client/app/src/components/SectorMap.tsx:77-78]().

**Sources:** [client/app/src/fx/map/SectorMapFX.tsx:427-554](), [client/app/src/components/SectorMap.tsx:77-78]()

---

## Visual Styling System

The styling system uses a tiered configuration for nodes, lanes, and UI elements.

### Node Style Variants
| Style Key | Description |
|-----------|-------------|
| `current` | Player's current sector (blue glow) [client/app/src/fx/map/SectorMapFX.tsx:131-148]() |
| `visited` | Previously visited by player [client/app/src/fx/map/SectorMapFX.tsx:149-156]() |
| `visited_corp` | Visited by corporation member (dotted border) [client/app/src/fx/map/SectorMapFX.tsx:157-164]() |
| `megaPort` | Mega-port indicator (gold glow) [client/app/src/fx/map/SectorMapFX.tsx:181-193]() |
| `garrison` | Corporation-controlled garrison (red glow) [client/app/src/fx/map/SectorMapFX.tsx:194-206]() |
| `coursePlotCurrent` | Current segment of active path [client/app/src/fx/map/SectorMapFX.tsx:207-219]() |

### Lane Styles
- **`normal`**: Bidirectional lanes [client/app/src/fx/map/SectorMapFX.tsx:241-248]().
- **`oneWay`**: Unidirectional lanes with arrows [client/app/src/fx/map/SectorMapFX.tsx:249-256]().
- **`coursePlot`**: Highlighted active navigation path [client/app/src/fx/map/SectorMapFX.tsx:265-272]().

**Sources:** [client/app/src/fx/map/SectorMapFX.tsx:63-394]()

---

## Usage Patterns

### Big Map Panel
The `BigMapPanel` [client/app/src/components/panels/BigMapPanel.tsx:131]() provides the primary exploration interface.
- **Config**: Enables `clickable`, `draggable`, and `scrollZoom` [client/app/src/components/panels/BigMapPanel.tsx:27-29]().
- **Combat Tracking**: Subscribes to `combat_sectors` in the store and passes them as a `Set` to `SectorMap` [client/app/src/components/panels/BigMapPanel.tsx:136, 169-173]().
- **Details**: Displays a `MapNodeDetails` aside [client/app/src/components/panels/BigMapPanel.tsx:73-129]() when a sector is hovered, showing region, port codes, and commodity states (Quantum Foam, Retro Organics, Neuro Symbolics) [client/app/src/components/panels/BigMapPanel.tsx:121-123]().

### MiniMap Panel
The `MiniMapPanel` [client/app/src/components/panels/MiniMapPanel.tsx:39]() provides a compact tactical view.
- **Config**: Uses `viewport_rect` camera mode and limits `maxDistance` to 4 [client/app/src/components/panels/MiniMapPanel.tsx:16-37]().
- **Route Tracking**: Displays "Hops Remain" badge when a course plot is active [client/app/src/components/panels/MiniMapPanel.tsx:94-103]().

### Zoom Controls
The `MapZoomControls` [client/app/src/components/MapZoomControls.tsx:24]() provides a UI for the map's discrete zoom levels.
- **Discrete Levels**: Uses a log-scaled array of zoom levels from `DEFAULT_MAX_BOUNDS` (10) to `MAX_BOUNDS` (50) [client/app/src/types/constants.ts:45-48]().
- **Settings**: Includes a popover to toggle `coursePlotZoomEnabled` behavior [client/app/src/components/MapZoomControls.tsx:155-168]().

**Sources:** [client/app/src/components/panels/BigMapPanel.tsx:1-167](), [client/app/src/components/panels/MiniMapPanel.tsx:1-126](), [client/app/src/components/MapZoomControls.tsx:1-173](), [client/app/src/types/constants.ts:45-50]()

---

# Page: Task Management UI

# Task Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/src/components/TaskOutputStream.tsx](client/app/src/components/TaskOutputStream.tsx)
- [client/app/src/components/TaskStatusBadge.tsx](client/app/src/components/TaskStatusBadge.tsx)
- [client/app/src/components/UIModeToggle.tsx](client/app/src/components/UIModeToggle.tsx)
- [client/app/src/components/conversation/Conversation.tsx](client/app/src/components/conversation/Conversation.tsx)
- [client/app/src/components/conversation/ConversationProvider.tsx](client/app/src/components/conversation/ConversationProvider.tsx)
- [client/app/src/components/panels/MiniTaskEngines.tsx](client/app/src/components/panels/MiniTaskEngines.tsx)
- [client/app/src/components/panels/TaskEnginesPanel.tsx](client/app/src/components/panels/TaskEnginesPanel.tsx)
- [client/app/src/components/panels/TaskPanel.tsx](client/app/src/components/panels/TaskPanel.tsx)
- [client/app/src/stores/conversation.ts](client/app/src/stores/conversation.ts)
- [client/app/src/stores/taskSlice.ts](client/app/src/stores/taskSlice.ts)
- [client/app/src/stories/task.stories.tsx](client/app/src/stories/task.stories.tsx)
- [client/app/src/utils/conversation.ts](client/app/src/utils/conversation.ts)

</details>



## Purpose and Scope

This document describes the frontend UI components responsible for displaying and managing autonomous task execution in Gradient Bang. Task engines are AI agents that can execute multi-step instructions on behalf of the player, either on their personal ship or on corporation-owned ships.

The task management UI consists of several integrated areas:
1.  **TaskEnginesPanel**: The primary grid view showing up to 4 concurrent task slots (1 local + 3 corp) [client/app/src/components/panels/TaskEnginesPanel.tsx:1-211]().
2.  **MiniTaskEngines**: A compact vertical list version of the task slots used in the bottom UI bar [client/app/src/components/panels/MiniTaskEngines.tsx:194-201]().
3.  **TaskOutputStream**: Real-time streaming display of task execution steps with auto-scroll capabilities [client/app/src/components/TaskOutputStream.tsx:86-137]().
4.  **TaskPanel (History)**: A right-hand side (RHS) panel for reviewing active tasks and historical task summaries [client/app/src/components/panels/TaskPanel.tsx:193-198]().

---

## Component Architecture

The following diagram bridges the visual UI entities to the underlying React components and Zustand state slices.

```mermaid
graph TB
    subgraph "UI Entity Space"
        MainGrid["Task Grid (2x2)"]
        MiniList["Mini Task List"]
        LogStream["Output Stream"]
        StatusBadge["Status Badge"]
    end

    subgraph "Code Entity Space (React)"
        GameView["Game.tsx"]
        TEPanel["TaskEnginesPanel.tsx"]
        MiniTE["MiniTaskEngines.tsx"]
        TOStream["TaskOutputStream.tsx"]
        TSBadge["TaskStatusBadge.tsx"]
    end

    subgraph "State Management (Zustand)"
        TaskSlice["taskSlice.ts"]
        UISlice["uiSlice.ts"]
        ConvStore["conversation.ts"]
    end

    GameView -- "renders" --> TEPanel
    GameView -- "renders" --> MiniTE
    TEPanel -- "uses" --> TOStream
    TEPanel -- "uses" --> TSBadge
    MiniTE -- "uses" --> TSBadge

    TEPanel -- "reads" --> TaskSlice
    TOStream -- "reads" --> TaskSlice
    TSBadge -- "reads" --> TaskSlice
    
    TaskSlice -- "updates" --> UISlice
    ConvStore -- "manages thinking state" --> TSBadge
```

**Sources:** [client/app/src/components/panels/TaskEnginesPanel.tsx:128-211](), [client/app/src/components/panels/MiniTaskEngines.tsx:194-201](), [client/app/src/components/TaskOutputStream.tsx:86-137](), [client/app/src/stores/taskSlice.ts:39-46](), [client/app/src/stores/conversation.ts:12-18]()

---

## Task Engine Slots

The system supports one "Local" task engine (player ship) and up to three "Corporation" task engines.

### Slot Assignment Logic
The `taskSlice` manages the mapping of `task_id` to UI slots.
*   **Local Slot**: Tracked via `localTaskId` [client/app/src/stores/taskSlice.ts:45]().
*   **Corp Slots**: Managed via `corpSlotAssignments`, an array of 3 strings or nulls [client/app/src/stores/taskSlice.ts:44]().
*   **Assignment Algorithm**: `assignTaskToCorpSlot` finds the first `null` slot or overwrites the oldest completed task summary to ensure active tasks are always visible [client/app/src/stores/taskSlice.ts:153-193]().

### Task Engine Component
The `TaskEngine` component [client/app/src/components/panels/TaskEnginesPanel.tsx:128-211]() resolves its display state by checking:
1.  `activeTasks`: For currently running tasks [client/app/src/components/panels/TaskEnginesPanel.tsx:145]().
2.  `taskSummaries`: For recently completed tasks, allowing the UI to persist the result [client/app/src/components/panels/TaskEnginesPanel.tsx:146]().
3.  `steeringExpiresAt`: A transient state that triggers a "Steering" label when the player redirects a running task [client/app/src/components/panels/TaskEnginesPanel.tsx:154-155]().

**Sources:** [client/app/src/stores/taskSlice.ts:153-193](), [client/app/src/components/panels/TaskEnginesPanel.tsx:156-179]()

---

## Task Status and Badges

Tasks transition through a state machine reflected in the `TaskStatusBadge` [client/app/src/components/TaskStatusBadge.tsx:50-90]().

| State | Label | Visual Treatment |
| :--- | :--- | :--- |
| `idle` | Idle | Muted background, subtle brackets [client/app/src/components/TaskStatusBadge.tsx:14]() |
| `active` | Working | Success colors, animated stripes, tracing border [client/app/src/components/TaskStatusBadge.tsx:15-16]() |
| `steering` | Steering | Fuel (blue/cyan) colors, animated stripes [client/app/src/components/TaskStatusBadge.tsx:17-18]() |
| `cancelling`| Cancelling | Destructive (red) colors, pulse animation [client/app/src/components/TaskStatusBadge.tsx:20-21]() |
| `completed` | Completed | Static success colors, persistent bracket [client/app/src/components/TaskStatusBadge.tsx:19]() |

### Steering Flash
When a voice agent routes a new instruction into a running task, the `markTaskSteering` action [client/app/src/stores/taskSlice.ts:36]() is triggered. This sets a timestamp in `steeringExpiresAt`, causing the badge to briefly display "Steering" for 3 seconds before reverting to "Working" [client/app/src/stores/taskSlice.ts:11-23]().

### LLM Thinking State
The `Conversation` component and its associated store track the `isThinking` state [client/app/src/stores/conversation.ts:16](). When `llmIsWorking` is true, a chime sound is played via `useAudioStore` [client/app/src/components/conversation/Conversation.tsx:158-165]().

**Sources:** [client/app/src/components/TaskStatusBadge.tsx:11-31](), [client/app/src/stores/taskSlice.ts:11-23](), [client/app/src/components/conversation/Conversation.tsx:158-165]()

---

## Task Output Stream

The `TaskOutputStream` [client/app/src/components/TaskOutputStream.tsx:86-137]() provides the primary feedback loop for AI autonomy.

### Data Flow and Formatting
1.  **Subscription**: Subscribes to `taskOutputs[taskId]` in the `taskSlice` [client/app/src/components/TaskOutputStream.tsx:95-97]().
2.  **Merging**: Consecutive `THINKING` messages are merged into a single entry in the store to prevent UI flicker [client/app/src/stores/taskSlice.ts:51-62]().
3.  **Formatting**: The `formatTaskSummary` function strips numeric prefixes and highlights internal tool calls (e.g., `ship.move:`) in terminal green [client/app/src/components/TaskOutputStream.tsx:40-55]().
4.  **Badges**: Individual rows are categorized by `TaskTypeBadge`, which uses specific color schemes for `ACTION`, `THINKING`, `STEP`, `ERROR`, etc [client/app/src/components/TaskOutputStream.tsx:13-38]().

### Auto-Scroll Logic
The stream uses a custom `useAutoScroll` hook [client/app/src/components/TaskOutputStream.tsx:99-100]().
*   **Engagement**: New items trigger a track call [client/app/src/components/TaskOutputStream.tsx:102-104]().
*   **Manual Override**: If the user scrolls up, a "New Items" button appears via `ScrollNewItemsButton` [client/app/src/components/TaskOutputStream.tsx:133]().
*   **Snap-to-Bottom**: When switching between tasks, the view automatically snaps to the bottom [client/app/src/components/TaskOutputStream.tsx:107-109]().

**Sources:** [client/app/src/components/TaskOutputStream.tsx:40-84](), [client/app/src/stores/taskSlice.ts:47-71]()

---

## Task Management Interactions

The following diagram illustrates how user and agent actions flow through the UI components to the backend.

```mermaid
sequenceDiagram
    participant User
    participant UIModeToggle
    participant TaskSlice
    participant UIStore
    participant Agent as Task Agent (Backend)

    User->>UIModeToggle: Click Toggle Mode
    UIModeToggle->>UIStore: setUIMode("tasks")
    UIStore-->>UIModeToggle: Render TaskEnginesPanel

    Agent->>TaskSlice: addTaskOutput(type: "STEERING")
    TaskSlice->>TaskSlice: markTaskSteering(taskId)
    TaskSlice-->>TaskSlice: Update steeringExpiresAt

    User->>TaskEnginesPanel: Click "Cancel" on Slot
    TaskEnginesPanel->>TaskSlice: dispatchAction("cancel-task")
    TaskSlice->>Agent: RPC: cancel_task
```

### Key UI Functions
*   **`UIModeToggle`**: Toggles between the primary `map` view and the `tasks` engine grid [client/app/src/components/UIModeToggle.tsx:14-17]().
*   **`CopyTaskContextButton`**: Dispatches a `dump-task-context` action to retrieve the full LLM context for debugging [client/app/src/components/panels/TaskPanel.tsx:61-70]().
*   **`TaskHistoryRow`**: Displays historical task data with status-based coloring (success/warning/destructive) [client/app/src/components/panels/TaskPanel.tsx:103-152]().

**Sources:** [client/app/src/components/UIModeToggle.tsx:8-34](), [client/app/src/components/panels/TaskPanel.tsx:193-198](), [client/app/src/components/TaskOutputStream.tsx:116-120](), [client/app/src/stores/taskSlice.ts:119-133]()

---

# Page: Player & Ship UI

# Player & Ship UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/.ladle/LevaControls.tsx](client/app/.ladle/LevaControls.tsx)
- [client/app/src/components/PlayerShipCargo.tsx](client/app/src/components/PlayerShipCargo.tsx)
- [client/app/src/components/ResourceTitle.tsx](client/app/src/components/ResourceTitle.tsx)
- [client/app/src/components/TopBar.tsx](client/app/src/components/TopBar.tsx)
- [client/app/src/components/TopBarCreditBalance.tsx](client/app/src/components/TopBarCreditBalance.tsx)
- [client/app/src/components/panels/PlayerShipPanel.tsx](client/app/src/components/panels/PlayerShipPanel.tsx)
- [client/app/src/components/panels/RHSPanelContainer.tsx](client/app/src/components/panels/RHSPanelContainer.tsx)
- [client/app/src/components/panels/RHSPanelNav.tsx](client/app/src/components/panels/RHSPanelNav.tsx)
- [client/app/src/components/primitives/Card.tsx](client/app/src/components/primitives/Card.tsx)
- [client/app/src/components/primitives/Tabs.tsx](client/app/src/components/primitives/Tabs.tsx)
- [client/app/src/components/views/Game.tsx](client/app/src/components/views/Game.tsx)
- [client/app/src/css/index.css](client/app/src/css/index.css)
- [client/app/src/css/utilities.css](client/app/src/css/utilities.css)
- [client/app/src/mocks/player.mock.ts](client/app/src/mocks/player.mock.ts)
- [client/app/src/stores/uiSlice.ts](client/app/src/stores/uiSlice.ts)
- [client/app/src/utils/formatting.ts](client/app/src/utils/formatting.ts)
- [client/app/src/utils/tailwind.ts](client/app/src/utils/tailwind.ts)

</details>



This document describes the UI components that display player character information and ship status in the web client. These components provide real-time visibility into the player's ship capabilities (warp power, shields, fighters, cargo), credits, corporation membership, and allow basic ship management operations.

For task-related UI elements, see [Task Management UI](#6.6). For the overall application layout, see [Component Architecture](#6.4).

---

## Purpose and Scope

The Player & Ship UI system comprises:
- **PlayerShipPanel**: Primary ship status display with tabbed interface for cargo and equipment.
- **TopBar**: Global player identity, corporation affiliation, and animated credit balances.
- **PlayerPanel**: Detailed character stats, movement history, and ship upgrade catalog.
- **Status Badges**: Real-time numerical displays for ship resources (fuel, shields, fighters).
- **Corporation Ships**: Tracking of shared corporation assets and their active task states.

These components read from the `GameSlice` and `UISlice` in Zustand state, rendering live updates as events are received from the game server.

---

## Component Hierarchy

```mermaid
graph TB
    subgraph "Main Layout"
        Game["Game.tsx"]
        TopBar["TopBar.tsx"]
        RHS["RHSPanelContainer.tsx"]
    end

    subgraph "Player & Ship Components"
        PlayerShipPanel["PlayerShipPanel.tsx"]
        TopBarCreditBalance["TopBarCreditBalance.tsx"]
        CharacterBadge["CharacterBadge.tsx"]
        PlayerShipCargo["PlayerShipCargo.tsx"]
        ShipEquipment["ShipEquipmentPanel.tsx"]
    end

    subgraph "State Layer"
        GameStore["useGameStore (Zustand)"]
        AudioStore["useAudioStore (Zustand)"]
    end

    Game --> TopBar
    Game --> RHS
    TopBar --> CharacterBadge
    TopBar --> TopBarCreditBalance
    
    RHS -->|ActivePanel='player'| PlayerPanel["PlayerPanel"]
    RHS -->|Header Content| PlayerShipPanel

    PlayerShipPanel -->|Tab: Cargo| PlayerShipCargo
    PlayerShipPanel -->|Tab: Modules| ShipEquipment
    
    TopBarCreditBalance -.->|Reads| GameStore
    TopBarCreditBalance -.->|Triggers| AudioStore
    PlayerShipPanel -.->|Reads| GameStore
```

**Sources:** [client/app/src/components/views/Game.tsx:115-116](), [client/app/src/components/TopBar.tsx:30-54](), [client/app/src/components/panels/RHSPanelContainer.tsx:113-120](), [client/app/src/components/panels/PlayerShipPanel.tsx:155-232]()

---

## TopBar: Identity & Economy

The `TopBar` is a persistent header that anchors the player's identity and financial status.

### Player Identity
The left section renders the `CharacterBadge` and the player's corporation name if they are a member [client/app/src/components/TopBar.tsx:38-42](). It uses `TopBarTextItem` for consistent label/value formatting [client/app/src/components/TopBar.tsx:13-28](). Clicking the corporation name triggers the `corporation_details` modal [client/app/src/components/TopBar.tsx:44-49]().

### TopBarCreditBalance
This component handles the complex animation of the player's financial state. It tracks two distinct values:
1.  **Ship Credits**: Credits currently held on the active ship [client/app/src/components/TopBarCreditBalance.tsx:214]().
2.  **Bank Balance**: Credits stored in the character's bank account [client/app/src/components/TopBarCreditBalance.tsx:238]().

**Animation Logic:**
- **Counter**: Uses `useMotionValue` and `animate` from `motion/react` to smoothly transition numbers over a duration calculated based on the magnitude of the change [client/app/src/components/TopBarCreditBalance.tsx:41-110]().
- **Delta Bubbles**: When a balance changes, a `DeltaBubble` is spawned showing the `+` or `-` amount, which floats and fades out [client/app/src/components/TopBarCreditBalance.tsx:133-150]().
- **Audio Feedback**: Triggers a looping `currency` sound during the animation, managed by `useAudioStore` [client/app/src/components/TopBarCreditBalance.tsx:19-38]().

**Sources:** [client/app/src/components/TopBar.tsx:3-54](), [client/app/src/components/TopBarCreditBalance.tsx:1-250](), [client/app/src/utils/formatting.ts:5-16]()

---

## PlayerShipPanel: Ship Operations

The `PlayerShipPanel` is a multi-functional component typically hosted in the right-hand sidebar.

### Status Display (`ShipCard`)
The `ShipCard` sub-component displays a ship's name, type, and vital stats (Warp Power, Fighters, Shields) [client/app/src/components/panels/PlayerShipPanel.tsx:51-139](). It utilizes specialized stat displays:
- `FuelIcon`: Displays `warp_power` [client/app/src/components/panels/PlayerShipPanel.tsx:133]().
- `FighterIcon`: Displays current fighter count [client/app/src/components/panels/PlayerShipPanel.tsx:134]().
- `ShieldIcon`: Displays shield integrity [client/app/src/components/panels/PlayerShipPanel.tsx:135]().

### Tabbed Interface
The panel uses a `Tabs` system to organize ship management [client/app/src/components/panels/PlayerShipPanel.tsx:192-221]():
- **Ships**: Lists corporation ships and their current status.
- **Cargo**: Displays current cargo hold contents via `PlayerShipCargo` [client/app/src/components/panels/PlayerShipPanel.tsx:210]().
- **Modules**: Manages ship equipment via `ShipEquipmentPanel` [client/app/src/components/panels/PlayerShipPanel.tsx:213]().
- **Strategies**: Configures ship behavior via `ShipStrategiesPanel` [client/app/src/components/panels/PlayerShipPanel.tsx:216]().

### Corporation Ships
The "Ships" tab renders cards for every ship owned by the player's corporation [client/app/src/components/panels/PlayerShipPanel.tsx:162-171]().
- **Task Correlation**: Each `ShipCard` searches the `activeTasks` store to see if a bot or player is currently operating that specific ship [client/app/src/components/panels/PlayerShipPanel.tsx:52-55]().
- **Combat Markers**: Ships currently in combat are highlighted with a `PlayerShipCombatMarker` and an "In Combat" badge [client/app/src/components/panels/PlayerShipPanel.tsx:71-74](), [client/app/src/components/panels/PlayerShipPanel.tsx:97-105]().
- **Destruction Animation**: If a ship is destroyed, it triggers a "blink" animation before being removed from the active list [client/app/src/components/panels/PlayerShipPanel.tsx:141-148]().

**Sources:** [client/app/src/components/panels/PlayerShipPanel.tsx:51-139](), [client/app/src/components/panels/PlayerShipPanel.tsx:155-232](), [client/app/src/stores/uiSlice.ts:52-54]()

---

## Visual Styling & Utilities

The UI uses a custom styling system to achieve a "high-tech terminal" aesthetic.

### Custom Utilities
- **Elbows**: Decorative corner frames (e.g., `elbow-offset-6`) defined in `utilities.css` [client/app/src/css/utilities.css:1-37]().
- **Brackets**: Used to frame UI elements like the minimap or badges [client/app/src/css/utilities.css:105-138]().
- **Dither Masks**: Used for transparency effects and transitions [client/app/src/components/panels/RHSPanelContainer.tsx:90]().

### Design Tokens
The system relies on CSS variables defined in `index.css` for semantic coloring (e.g., `--terminal`, `--fuel`, `--success`) [client/app/src/css/index.css:44-53]().

**Sources:** [client/app/src/css/index.css:10-75](), [client/app/src/css/utilities.css:1-138]()

---

## State & Data Flow

```mermaid
graph TD
    subgraph "Natural Language / User Intent"
        UserTrade["'Buy 10 Fuel'"]
        UserMove["'Move to Sector 10'"]
    end

    subgraph "Code Entity Space (Frontend)"
        GameStore["useGameStore.ts<br/>(Zustand State)"]
        UISlice["uiSlice.ts<br/>(UI State)"]
        TopBarUI["TopBarCreditBalance.tsx"]
        ShipUI["PlayerShipPanel.tsx"]
    end

    subgraph "Server Events"
        EventCredits["'ship.credits_updated'"]
        EventVitals["'ship.vitals_updated'"]
    end

    UserTrade -->|Action| GameStore
    EventCredits -->|Update| GameStore
    EventVitals -->|Update| GameStore
    
    GameStore -.->|Selector: ship.credits| TopBarUI
    GameStore -.->|Selector: ship.warp_power| ShipUI
    UISlice -.->|Selector: activePanel| ShipUI
    
    TopBarUI -->|Animate| "Visual Credits Count"
    ShipUI -->|Render| "ShipCardStat"
```

### UI State Management
The `UISlice` manages active panels, modals, and highlighting [client/app/src/stores/uiSlice.ts:23-86]().
- **Active Panel**: Tracks which RHS panel is open (e.g., `player`, `sector`, `trade`) [client/app/src/stores/uiSlice.ts:49]().
- **Tutorial Integration**: Components like `PlayerShipPanel` use `data-tutorial` attributes to allow the tutorial system to highlight specific UI elements [client/app/src/components/panels/PlayerShipPanel.tsx:186]().

**Sources:** [client/app/src/stores/uiSlice.ts:88-130](), [client/app/src/components/panels/RHSPanelContainer.tsx:81-128](), [client/app/src/components/panels/PlayerShipPanel.tsx:52-57]()

---

# Page: Starfield 3D Background

# Starfield 3D Background

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/src/components/Starfield.tsx](client/app/src/components/Starfield.tsx)
- [client/app/src/components/StarfieldLazy.tsx](client/app/src/components/StarfieldLazy.tsx)
- [client/starfield/src/Starfield.tsx](client/starfield/src/Starfield.tsx)
- [client/starfield/src/animations/hyperspaceAnim.ts](client/starfield/src/animations/hyperspaceAnim.ts)
- [client/starfield/src/controllers/AnimationController.tsx](client/starfield/src/controllers/AnimationController.tsx)
- [client/starfield/src/controllers/CameraController.tsx](client/starfield/src/controllers/CameraController.tsx)
- [client/starfield/src/controllers/PostProcessingController.tsx](client/starfield/src/controllers/PostProcessingController.tsx)
- [client/starfield/src/controllers/SceneController.tsx](client/starfield/src/controllers/SceneController.tsx)
- [client/starfield/src/hooks/useStarfieldEvent.ts](client/starfield/src/hooks/useStarfieldEvent.ts)
- [client/starfield/src/main.tsx](client/starfield/src/main.tsx)
- [client/starfield/src/objects/GameObjects.tsx](client/starfield/src/objects/GameObjects.tsx)
- [client/starfield/src/profiles.ts](client/starfield/src/profiles.ts)
- [client/starfield/src/useAnimationStore.ts](client/starfield/src/useAnimationStore.ts)
- [client/starfield/src/useCallbackStore.ts](client/starfield/src/useCallbackStore.ts)
- [client/starfield/src/useGameStore.ts](client/starfield/src/useGameStore.ts)
- [client/starfield/vite.config.ts](client/starfield/vite.config.ts)

</details>



## Purpose and Scope

The Starfield 3D Background system provides an animated WebGL-powered background for the Gradient Bang web client. Built as a separate package using Three.js and React Three Fiber (R3F), it renders a dynamic 3D starfield effect including nebulae, galaxies, planets, and space stations. This system is independent of the game's canvas-based map rendering (see [6.5]()) and uses a sophisticated scene management system to handle hyperspace transitions and visual feedback for game events like combat damage.

---

## Package Architecture

The starfield is implemented as a separate workspace package (`@gradient-bang/starfield`) within the monorepo. It is lazy-loaded by the main application to keep Three.js dependencies out of the initial bundle [client/app/src/components/Starfield.tsx:13-14]().

### Core Components and Controllers

The system follows a controller-based architecture within the R3F `Canvas` [client/starfield/src/Starfield.tsx:153-201]():

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `SceneController` | Manages the scene queue and transition timing. | [client/starfield/src/controllers/SceneController.tsx:21]() |
| `AnimationController` | Orchestrates all scene animations (shake, dim, hyperspace). | [client/starfield/src/controllers/AnimationController.tsx:35]() |
| `CameraController` | Handles camera positioning, FOV, and target tracking. | [client/starfield/src/controllers/CameraController.tsx:27]() |
| `GameObjectsController` | Manages 3D representations of ships and ports. | [client/starfield/src/controllers/GameObjectsController.tsx]() |
| `PostProcessingController` | Manages the effect composer (bloom, dithering, exposure). | [client/starfield/src/controllers/PostProcessingController.tsx:86]() |

**Sources:** [client/starfield/src/Starfield.tsx:11-38](), [client/starfield/src/controllers/SceneController.tsx:9-20](), [client/starfield/src/controllers/PostProcessingController.tsx:13-85]()

---

## Scene Management & Transitions

The `SceneController` manages a queue of scenes. When a player moves between sectors, the system triggers a "Hyperspace" transition [client/starfield/src/controllers/SceneController.tsx:162-181]().

### Hyperspace Flow

```mermaid
sequenceDiagram
    participant App as "useGameStore (App)"
    participant SC as "SceneController"
    participant AC as "AnimationController"
    participant HA as "useHyperspaceAnimation"

    App->>SC: changeScene(newSector)
    SC->>SC: Enqueue Scene via addSceneToQueue()
    SC->>App: setIsSceneChanging(true)
    App->>AC: (Zustand Subscribe to isSceneChanging)
    AC->>HA: start("enter")
    Note over HA: Camera FOV (target 150), Tunnel Opacity 1.0
    SC->>SC: Wait hyperspaceEnterTime
    SC->>SC: applyScene() (Swap Config & Assets)
    SC->>SC: Wait hyperspaceDuration
    SC->>App: setIsSceneChanging(false)
    AC->>HA: start("exit")
    Note over HA: Shockwave triggers, Tunnel fades
```

**Sources:** [client/starfield/src/controllers/SceneController.tsx:112-197](), [client/starfield/src/animations/hyperspaceAnim.ts:193-214](), [client/starfield/src/controllers/AnimationController.tsx:90-118]()

---

## Visual Objects and Post-Processing

The background is composed of several specialized layers and objects utilizing custom GLSL shaders and a post-processing stack.

### Key Objects
The `StarfieldComponent` mounts several visual objects inside the `Canvas` [client/starfield/src/Starfield.tsx:180-194]():
- **Galaxy**: Renders distant galactic structures [client/starfield/src/objects/index.ts]().
- **Nebula**: Volumetric gas effects.
- **Stars & Dust**: Particle-based depth elements.
- **Planet & Sun**: Focal points for the current sector.
- **Tunnel**: The visual effect used during hyperspace [client/starfield/src/animations/hyperspaceAnim.ts:35-70]().

### Post-Processing Stack
Managed by `PostProcessingManager` and `PostProcessingController`, the stack includes:
- **Sharpening**: High-pass filter for clarity [client/starfield/src/controllers/PostProcessingController.tsx:18-20]().
- **Dithering**: Grid-based retro effect [client/starfield/src/controllers/PostProcessingController.tsx:22-27]().
- **Color Grading**: Brightness, contrast, and saturation based on the current `palette` [client/starfield/src/controllers/PostProcessingController.tsx:29-37]().
- **Shockwave**: Distortion effect triggered during hyperspace exit or combat [client/starfield/src/controllers/PostProcessingController.tsx:41-47]().

**Sources:** [client/starfield/src/Starfield.tsx:180-194](), [client/starfield/src/controllers/PostProcessingController.tsx:16-47](), [client/starfield/src/profiles.ts:16-70]()

---

## Integration with Game State

The `StarfieldLazy` component in the main app acts as the bridge between the game's logic and the 3D renderer.

### Event Bridging

| Game Event / State | Starfield Reaction | Implementation |
| :--- | :--- | :--- |
| `character.moved` | Add/Remove ship objects | [client/app/src/components/StarfieldLazy.tsx:60-71]() |
| `tookDamageThisRound` | Trigger Impact Shake | [client/app/src/components/StarfieldLazy.tsx:122-135]() |
| `uiState === "combat"` | Trigger Impact Shake | [client/app/src/components/StarfieldLazy.tsx:108-118]() |
| `activePanel === "trade"` | Look at Port | [client/app/src/components/Starfield.tsx:83-87]() |

### Code Entity Association

```mermaid
graph LR
    subgraph "App Space (Zustand)"
        GS["useGameStore (App)"]
        GS_Sector["state.sector.id"]
        GS_Damage["state.tookDamageThisRound"]
    end

    subgraph "Starfield Package"
        SFL["StarfieldLazy"]
        SC["SceneController"]
        AC["AnimationController"]
        AST["useAnimationStore"]
        HPA["useHyperspaceAnimation"]
    end

    GS_Sector -->|Subscribe| SFL
    SFL -->|changeScene| SC
    GS_Damage -->|Subscribe| SFL
    SFL -->|animateImpact| AST
    AST -->|start| AC
    SC -->|setIsSceneChanging| GS
    GS -->|Subscribe| AC
    AC -->|start| HPA
```

**Sources:** [client/app/src/components/StarfieldLazy.tsx:86-103](), [client/app/src/components/StarfieldLazy.tsx:122-135](), [client/app/src/components/Starfield.tsx:80-91](), [client/starfield/src/useAnimationStore.ts:81-118]()

---

## Animation System

Animations are managed via `useAnimationStore` and powered by `@react-spring/three`.

### Animation Types

1.  **Hyperspace**: Manages Camera FOV (target 150), Tunnel Opacity, and Post-processing Exposure [client/starfield/src/animations/hyperspaceAnim.ts:24-80]().
2.  **Shake**: Provides "circular" camera vibration for impacts and transitions. A specific `TRANSITION_SHAKE_CONFIG` is used during scene changes [client/starfield/src/controllers/AnimationController.tsx:17-24]().
3.  **Dim**: Gradually reduces background intensity when the player focuses on a specific target (like a port during trading) [client/starfield/src/controllers/AnimationController.tsx:128-146]().

### Performance Profiles
The system supports multiple performance profiles defined in `profiles.ts` [client/starfield/src/profiles.ts:130-136]():
- **Low**: Disables nebula, volumetric clouds, shockwaves, and sun [client/starfield/src/profiles.ts:97-124]().
- **Mid**: Disables volumetric clouds and shockwaves, reduces star count [client/starfield/src/profiles.ts:72-95]().
- **High/Auto/Extreme**: Enables all visual features including volumetric clouds [client/starfield/src/profiles.ts:16-70]().

**Sources:** [client/starfield/src/animations/hyperspaceAnim.ts:24-80](), [client/starfield/src/controllers/AnimationController.tsx:128-146](), [client/starfield/src/profiles.ts:1-137]()

---

# Page: UI Styling System

# UI Styling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/.ladle/LevaControls.tsx](client/app/.ladle/LevaControls.tsx)
- [client/app/src/components/CombatActionTimeline.tsx](client/app/src/components/CombatActionTimeline.tsx)
- [client/app/src/components/CombatRoundTimer.tsx](client/app/src/components/CombatRoundTimer.tsx)
- [client/app/src/components/CombatTiles.tsx](client/app/src/components/CombatTiles.tsx)
- [client/app/src/components/TopBar.tsx](client/app/src/components/TopBar.tsx)
- [client/app/src/components/TopBarCreditBalance.tsx](client/app/src/components/TopBarCreditBalance.tsx)
- [client/app/src/components/panels/CombatActionOptions.tsx](client/app/src/components/panels/CombatActionOptions.tsx)
- [client/app/src/components/panels/CombatRoundResults.tsx](client/app/src/components/panels/CombatRoundResults.tsx)
- [client/app/src/components/panels/PlayerShipPanel.tsx](client/app/src/components/panels/PlayerShipPanel.tsx)
- [client/app/src/components/panels/RHSPanelContainer.tsx](client/app/src/components/panels/RHSPanelContainer.tsx)
- [client/app/src/components/panels/RHSPanelNav.tsx](client/app/src/components/panels/RHSPanelNav.tsx)
- [client/app/src/components/primitives/Card.tsx](client/app/src/components/primitives/Card.tsx)
- [client/app/src/components/svg/AttackActionLG.tsx](client/app/src/components/svg/AttackActionLG.tsx)
- [client/app/src/components/svg/FleeActionLG.tsx](client/app/src/components/svg/FleeActionLG.tsx)
- [client/app/src/components/svg/ShieldActionLG.tsx](client/app/src/components/svg/ShieldActionLG.tsx)
- [client/app/src/components/views/Game.tsx](client/app/src/components/views/Game.tsx)
- [client/app/src/css/components.css](client/app/src/css/components.css)
- [client/app/src/css/index.css](client/app/src/css/index.css)
- [client/app/src/css/utilities.css](client/app/src/css/utilities.css)
- [client/app/src/hooks/useCombatTimeline.ts](client/app/src/hooks/useCombatTimeline.ts)
- [client/app/src/mocks/player.mock.ts](client/app/src/mocks/player.mock.ts)
- [client/app/src/stores/uiSlice.ts](client/app/src/stores/uiSlice.ts)
- [client/app/src/utils/formatting.ts](client/app/src/utils/formatting.ts)
- [client/app/src/utils/tailwind.ts](client/app/src/utils/tailwind.ts)

</details>



This document describes the CSS architecture, design tokens, custom utilities, and styling patterns used in the Gradient Bang web client. The system combines Tailwind CSS v4 with extensive custom utilities to create a retro sci-fi aesthetic characterized by corner decorations ("elbows"), bracketed containers, and dynamic glitch effects.

---

## Foundation: Tailwind CSS v4

The styling system is built on **Tailwind CSS v4**, configured to support the game's custom design language while maintaining a utility-first approach.

### Core Configuration
The main stylesheet imports Tailwind and a specialized animation library:
[client/app/src/css/index.css:1-2]()

```css
@import "tailwindcss";
@import "tw-animate-css";
```

The `@theme inline` block defines design tokens as CSS custom properties. This enables both Tailwind utilities and custom CSS to share the same design system.
[client/app/src/css/index.css:77-214]()

### Build Integration
Tailwind is integrated via the Vite plugin. The project uses `tailwind-merge` and `clsx` to handle complex class logic, encapsulated in a `cn` utility.
[client/app/src/utils/tailwind.ts:1-5]()

---

## Design Token System

Design values are defined as CSS custom properties in `:root`, creating a single source of truth for the entire application.

### Color Tokens
Colors are defined using the **OKLCH color space** for perceptual uniformity.
[client/app/src/css/index.css:10-52]()

| Variable | Purpose | OKLCH Value |
|----------|---------|-------------|
| `--background` | Main background | `oklch(0.145 0 0)` |
| `--foreground` | Main text | `oklch(0.985 0 0)` |
| `--destructive` | Error/Combat states | `oklch(63.7% 0.237 25.331)` |
| `--success` | Completion/Positive states | `oklch(76.5% 0.177 163.223)` |
| `--warning` | Warning/Caution states | `oklch(82.8% 0.189 84.429)` |
| `--terminal` | High-visibility green | `#dcfd38` |
| `--fuel` | Energy/Warp indicators | `oklch(86.5% 0.127 207.078)` |

### Spacing and Layout Tokens
The system uses a custom spacing scale for UI elements to maintain a consistent "panelized" feel.
[client/app/src/css/index.css:138-151]()

- `--spacing-ui-xs`: `calc(var(--spacing) * 2)`
- `--spacing-ui-sm`: `calc(var(--spacing) * 3)`
- `--spacing-ui-md`: `calc(var(--spacing) * 5)`
- `--height-ui-bottom`: `330px` (Used for the minimap and conversation footer) [client/app/src/css/index.css:57]()
- `--width-ui-minimap`: `330px` [client/app/src/css/index.css:58]()

### Typography
The system uses the custom **TX-02** font as the primary typeface:
[client/app/src/css/index.css:4-8]()

```css
@font-face {
  font-family: "TX-02";
  src: url("../assets/fonts/tx-02.woff2") format("woff2");
  font-display: swap;
}
```

**Sources:** [client/app/src/css/index.css:10-151](), [client/app/src/components/views/Game.tsx:162]()

---

## Custom Utility System

The styling system extends Tailwind with custom `@utility` declarations in `utilities.css` to create the retro-tech aesthetic.

### Corner Decorations: Elbow Utility
The `elbow` utility creates L-shaped corner decorations using CSS gradients. It is heavily used in components like `Badge` and `PlayerShipPanel`.
[client/app/src/css/utilities.css:1-37]()

**Implementation Detail:**
It uses a `::before` pseudo-element with 8 linear gradients (2 per corner) to draw the lines. Parameters like `--elbow-size` and `--elbow-offset` are configurable via utility modifiers.
[client/app/src/css/utilities.css:87-103]()

### Side Decorations: Bracket Utility
The `bracket` utility creates bracket-style decorations on the sides of elements.
[client/app/src/css/utilities.css:105-138]()

- `bracket`: Full brackets on both sides.
- `bracket-left`: Bracket only on the left side.
- `bracket-right`: Bracket only on the right side.

**Usage in UI:**
The minimap container uses `bracket-left` and `bracket-input` to visually separate it from the conversation panel.
[client/app/src/components/views/Game.tsx:166]()

### Pattern Backgrounds
The system includes utilities for various textures:
- `dotted-bg-*`: Uses SVG masks to create dot grids [client/app/src/css/utilities.css:138-177]().
- `dashed-bg-*`: Uses repeating linear gradients for dashed lines [client/app/src/css/utilities.css:179-214]().
- `dither-mask-*`: Creates a fading "dithered" transparency effect at the edges of panels using a mask image [client/app/src/css/components.css:8-34]().

**Sources:** [client/app/src/css/utilities.css:1-262](), [client/app/src/css/components.css:8-34](), [client/app/src/components/views/Game.tsx:166]()

---

## Component Styling Patterns

### Class Merging with `cn()`
The project uses a `cn` utility (combining `clsx` and `tailwind-merge`) to handle conditional classes and override default styles.
[client/app/src/utils/tailwind.ts:1-5]()

### State-Driven Styling
UI components often change appearance based on the `uiState` (e.g., "idle" vs "combat") or `uiMode` (e.g., "map" vs "tasks").

**Example: Combat Damage Vignette**
When `uiState === "combat"`, the `CombatDamageVignette` is rendered, applying a radial gradient that pulses with destructive colors.
[client/app/src/components/views/Game.tsx:117](), [client/app/src/css/components.css:186-193]()

### Navigation and Tabs
The `RHSPanelNav` uses a custom `variant="tab"` and `size="tab"` on buttons, applying a `cross-lines` utility when active to signify selection.
[client/app/src/components/panels/RHSPanelNav.tsx:49-68]()

**System Entity Mapping: UI Navigation**
Title: "UI Navigation State to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User clicks 'Trade' tab"]
        HotKey["User presses 'T' key"]
    end

    subgraph "Code Entity Space"
        Store["useGameStore (Zustand)"]
        Nav["RHSPanelNav.tsx"]
        NavItem["RHSPanelNavItem"]
        Action["setActivePanel('trade')"]
        
        Nav -- "useEffect keydown" --> HotKey
        Nav -- "onClick" --> UserAction
        HotKey --> Action
        UserAction --> Action
        Action --> Store
        Store -- "activePanel state" --> NavItem
        NavItem -- "variant='tab' active={true}" --> UI["Visual Highlight"]
    end
```
**Sources:** [client/app/src/components/panels/RHSPanelNav.tsx:33-114](), [client/app/src/stores/uiSlice.ts:89-125]()

---

## Animation and Effects

### Credit Balance Animation
The `TopBarCreditBalance` uses `motion/react` (formerly Framer Motion) to animate numerical changes.
[client/app/src/components/TopBarCreditBalance.tsx:40-131]()

- **Logic:** It calculates the delta between previous and new balances.
- **Visuals:** It spawns `DeltaBubble` components that float and fade.
- **Audio:** It triggers the `currency` sound loop via `useAudioStore` while the animation is active [client/app/src/components/TopBarCreditBalance.tsx:19-38]().

### Glitch Effects
Defined in `index.css`, glitch effects are used for errors or high-intensity UI moments. They use `::before` and `::after` pseudo-elements with chromatic aberration (cyan/magenta offsets) and rapid keyframe transforms.
[client/app/src/css/index.css:305-506]()

### Global Z-Index Layering
Layering is strictly controlled via tokens to prevent UI overlap issues:
[client/app/src/css/index.css:71-75]()

- `--z-starfield`: 1 (Background)
- `--z-ui`: 2 (Main Interface)
- `--z-visor`: 3 (Overlay effects)
- `--z-toasts`: 50 (Notifications)

**System Entity Mapping: Visual Layering**
Title: "Visual Layering Architecture"
```mermaid
graph TD
    subgraph "Layer Hierarchy"
        L50["Z-Index 50: ToastContainer.tsx"]
        L3["Z-Index 3: TutorialOverlay.tsx"]
        L2["Z-Index 2: Game.tsx (Main UI)"]
        L1["Z-Index 1: Starfield.tsx"]
    end

    subgraph "Code References"
        GameGroup["Group className='z-(--z-ui)'"]
        StarfieldComp["Starfield.tsx"]
        ToastComp["ToastContainer.tsx"]
        
        GameGroup --> L2
        StarfieldComp --> L1
        ToastComp --> L50
    end
```
**Sources:** [client/app/src/css/index.css:71-75](), [client/app/src/components/views/Game.tsx:108-112](), [client/app/src/components/TopBarCreditBalance.tsx:133-150]()

---

## Audio-Visual Synchronization

Styling is often coupled with audio feedback via `useAudioStore`.

- **UI Mode Change:** Changing the `uiMode` triggers the `chime4` sound. [client/app/src/components/views/Game.tsx:77-85]()
- **Combat Entry:** Entering combat triggers `enterCombat` sound and resets the `lookMode`. [client/app/src/components/views/Game.tsx:63-75]()
- **Interaction Tracking:** The `markPanelInteraction` function in `UISlice` updates `lastPanelInteractionAt`, which can be used to drive UI "resting" states. [client/app/src/stores/uiSlice.ts:111-117]()

**Sources:** [client/app/src/components/views/Game.tsx:63-85](), [client/app/src/stores/uiSlice.ts:111-117]()

---

# Page: Game Systems

# Game Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/functions/_shared/combat_events.ts](deployment/supabase/functions/_shared/combat_events.ts)
- [deployment/supabase/functions/_shared/combat_finalization.ts](deployment/supabase/functions/_shared/combat_finalization.ts)
- [deployment/supabase/functions/_shared/combat_resolution.ts](deployment/supabase/functions/_shared/combat_resolution.ts)
- [deployment/supabase/functions/_shared/combat_state.ts](deployment/supabase/functions/_shared/combat_state.ts)
- [deployment/supabase/functions/_shared/combat_types.ts](deployment/supabase/functions/_shared/combat_types.ts)
- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/combat_action/index.ts](deployment/supabase/functions/combat_action/index.ts)
- [deployment/supabase/functions/event_query/index.ts](deployment/supabase/functions/event_query/index.ts)
- [deployment/supabase/functions/events_since/index.ts](deployment/supabase/functions/events_since/index.ts)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/functions/tests/combat_test.ts](deployment/supabase/functions/tests/combat_test.ts)
- [deployment/supabase/functions/trade/index.ts](deployment/supabase/functions/trade/index.ts)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)

</details>



This document provides an overview of the core gameplay mechanics in Gradient Bang, including movement, combat, trading, corporations, map knowledge, economy, and salvage. Each system is implemented as a collection of Supabase Edge Functions that manipulate database state and emit events to notify clients of changes.

For detailed implementation of the AI voice bot and task agents that interact with these systems, see [AI Agent System](#5). For the database schema underlying these systems, see [Database Schema](#4.3). For how events are distributed to players, see [Event Emission & Distribution](#4.4).

---

## Resource Model

All gameplay revolves around managing ship resources, character progression, and territorial control. The core resources are stored in database tables and manipulated through RPC endpoints.

| Resource | Storage Location | Purpose | Constraints |
|----------|-----------------|---------|-------------|
| **Credits** | `ship_instances.credits` | Currency for trading, ship purchases, fighter purchases | Non-negative integer |
| **Bank Credits** | `characters.credits_in_megabank` | Secure storage at mega-ports | Only accessible at Federation Space mega-ports |
| **Warp Power** | `ship_instances.current_warp_power` | Fuel for hyperspace jumps | 0 to `ship_definitions.warp_power_capacity` |
| **Fighters** | `ship_instances.current_fighters` | Combat units, can be deployed as garrisons | 0 to `ship_definitions.fighters` |
| **Shields** | `ship_instances.current_shields` | Damage absorption in combat | 0 to `ship_definitions.shields` |
| **Cargo** | `ship_instances.cargo_qf/ro/ns` | Trade commodities (QF, RO, NS) | Total ≤ `ship_definitions.cargo_holds` |
| **Map Knowledge** | `characters.map_knowledge` | Sectors visited, ports discovered | JSONB structure with sector entries |

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:180-235](), [deployment/supabase/functions/_shared/status.ts:10-54]()

---

## System Architecture Overview

The game systems are organized as independent modules that communicate through database state changes and event emissions. Each system has dedicated Edge Functions for player actions and shared modules for common operations.

### System Mapping (Code to Logic)

The following diagram bridges the high-level system names with their specific code entities in the backend.

```mermaid
graph TB
    subgraph "Movement System"
        MoveFunc["move/index.ts"]
        HyperspaceLogic["pgStartHyperspace<br/>pgFinishHyperspace"]
        AdjacencyCache["warmupAdjacencyCache<br/>getCachedAdjacencies"]
    end
    
    subgraph "Trading System"
        TradeFunc["trade/index.ts"]
        PricingLogic["calculatePriceSellToPlayer<br/>calculatePriceBuyFromPlayer"]
        PortData["buildPortData<br/>getPortPrices"]
        Transaction["pgExecuteTradeTransaction"]
    end
    
    subgraph "Combat System"
        CombatAction["combat_action/index.ts"]
        Resolution["resolveEncounterRound"]
        Finalization["finalizeCombat"]
        StateLock["isResolvingLockHeld"]
    end
    
    subgraph "Event Delivery"
        Emitter["pgEmitCharacterEvent<br/>recordEventWithRecipients"]
        Poller["events_since/index.ts"]
    end

    MoveFunc --> HyperspaceLogic
    TradeFunc --> PricingLogic
    TradeFunc --> Transaction
    CombatAction --> StateLock
    StateLock --> Resolution
    Resolution --> Finalization
    Emitter --> Poller
```

**Sources:** [deployment/supabase/functions/move/index.ts:43-63](), [deployment/supabase/functions/trade/index.ts:11-46](), [deployment/supabase/functions/combat_action/index.ts:25-50](), [deployment/supabase/functions/_shared/combat_resolution.ts:61-120]()

---

## Event-Driven Communication

All game systems communicate state changes through events. Events are stored in the `events` and `event_recipients` tables and delivered to clients via HTTP polling.

### Event Recipient Logic

Events are distributed based on scope and visibility rules. For example, `character.moved` events are sent to sector observers and corporation members.

```mermaid
graph LR
    subgraph "Event Source"
        RPC["Edge Function<br/>(move, trade, combat_action)"]
    end
    
    subgraph "Recipient Logic"
        Recalc["pgComputeCorpMemberRecipients<br/>listSectorObservers"]
        GarrisonRecalc["emitGarrisonCharacterMovedEvents"]
        CombatRecalc["computeEventRecipients"]
    end
    
    subgraph "Database"
        EvTable["events"]
        RecTable["event_recipients"]
    end
    
    RPC --> Recalc
    RPC --> GarrisonRecalc
    RPC --> CombatRecalc
    Recalc --> RecTable
    GarrisonRecalc --> RecTable
    CombatRecalc --> RecTable
    RPC --> EvTable
```

**Sources:** [deployment/supabase/functions/_shared/observers.ts:35-68](), [deployment/supabase/functions/_shared/observers.ts:151-228](), [deployment/supabase/functions/_shared/combat_resolution.ts:33-37]()

---

## Movement System

The movement system handles navigation between sectors via hyperspace jumps. Players plot courses, consume warp power, and update their map knowledge.

- **Hyperspace Transit:** Moving is not instantaneous. `pgStartHyperspace` marks the ship as in-transit, and `pgFinishHyperspace` completes the move after a delay defined by `MOVE_DELAY_SECONDS_PER_TURN` [deployment/supabase/functions/move/index.ts:68-71]().
- **Warp Power:** Each jump consumes power based on ship definitions.
- **Observers:** Ships in the source and destination sectors receive `character.moved` events (depart/arrive) via `pgEmitMovementObservers` [deployment/supabase/functions/move/index.ts:57-57]().

For details, see [Movement System](#7.1).

**Sources:** [deployment/supabase/functions/move/index.ts:43-71](), [deployment/supabase/functions/_shared/observers.ts:70-109]()

---

## Map Knowledge & Exploration

Map knowledge tracks which sectors a player has visited. Personal knowledge is stored in `characters.map_knowledge`.

- **Personal vs Corp:** When a player moves, `pgMarkSectorVisited` updates their personal map [deployment/supabase/functions/move/index.ts:53-53](). Corporation ships contribute to corporation visibility.
- **Knowledge Merging:** Map knowledge is normalized and merged during join or move operations using `normalizeMapKnowledge` [deployment/supabase/functions/join/index.ts:47-47]().
- **BFS Search:** The system uses adjacency caches to calculate routes and nearby points of interest.

For details, see [Map Knowledge & Exploration](#7.5).

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:16-20](), [deployment/supabase/functions/join/index.ts:162-185]()

---

## Trading System

The trading system implements dynamic pricing based on supply and demand. Each port has a 3-character code (e.g. "BBS") indicating if they buy (B) or sell (S) Quantum Foam (QF), Retro Organics (RO), or Neuro Symbolics (NS).

- **Pricing:** Prices follow a square-root curve implemented in `calculatePriceSellToPlayer` and `calculatePriceBuyFromPlayer` [deployment/supabase/functions/_shared/trading.ts:34-35]().
- **Mega-Ports:** Specialized sectors identified by `pgIsMegaPortSector` [deployment/supabase/functions/_shared/pg_queries.ts:93-106]() that offer banking and advanced resources.
- **Transactions:** `pgExecuteTradeTransaction` ensures atomicity between ship credits and port inventory [deployment/supabase/functions/trade/index.ts:24-24]().

For details, see [Trading System](#7.3).

**Sources:** [deployment/supabase/functions/trade/index.ts:221-250](), [deployment/supabase/functions/_shared/trading.ts:31-46]()

---

## Combat System

Combat is turn-based and uses an Optimistic Concurrency Control (OCC) lock mechanism to prevent race conditions during round resolution.

- **Actions:** Participants submit `attack`, `brace`, `flee`, or `pay` actions via the `combat_action` endpoint [deployment/supabase/functions/combat_action/index.ts:37-41]().
- **Resolution:** `resolveEncounterRound` handles the logic of applying damage, processing flees, and checking for terminal states like `stalemate` or `no_hostiles` [deployment/supabase/functions/_shared/combat_resolution.ts:134-156]().
- **Finalization:** When combat ends, `finalizeCombat` handles salvage drops, corp ship deletions, and cleanup of the `sector_contents` combat blob [deployment/supabase/functions/_shared/combat_finalization.ts:20-22]().

For details, see [Combat System](#7.2).

**Sources:** [deployment/supabase/functions/combat_action/index.ts:206-231](), [deployment/supabase/functions/_shared/combat_resolution.ts:61-120](), [deployment/supabase/functions/_shared/combat_types.ts:3-7]()

---

## Corporation System

Corporations allow multiple players to share ships and coordinate actions.

- **Shared Ships:** Members can control corp-owned ships. Authorization is checked via `pgEnsureActorCanControlShip` [deployment/supabase/functions/move/index.ts:46-46]().
- **Visibility:** Events like `character.moved` are distributed to corp members using `pgComputeCorpMemberRecipients` [deployment/supabase/functions/move/index.ts:56-56]().
- **Member Management:** Member lists are used to calculate event recipients for corporation-wide broadcasts [deployment/supabase/functions/_shared/events.ts:7-8]().

For details, see [Corporation System](#7.4).

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:194-195](), [deployment/supabase/functions/_shared/observers.ts:180-187]()

---

## Economy & Resources

The economy revolves around Credits, Warp Power, and Fighters.

- **Banking:** `credits_in_megabank` provides safe storage away from ship-local credit risks [deployment/supabase/functions/_shared/pg_queries.ts:189-189]().
- **Ship Limits:** `pgLoadShipDefinition` retrieves the structural limits (max fighters, max shields) for a given ship type [deployment/supabase/functions/trade/index.ts:16-16]().
- **Resource Transfers:** Credits and cargo are updated atomically during trade or combat resolution.

For details, see [Economy & Resources](#7.6).

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:211-235](), [deployment/supabase/functions/_shared/status.ts:37-42]()

---

## Salvage System

Salvage containers are created when ships are destroyed or cargo is dumped.

- **Creation:** Ships destroyed in combat have their salvage captured into `pending_salvage_entries` on the combat encounter state [deployment/supabase/functions/_shared/combat_types.ts:119-119]().
- **Deployment:** Salvage is dropped into the sector once combat is finalized via `finalizeCombat` [deployment/supabase/functions/_shared/combat_finalization.ts:82-84]().
- **Collection:** Players can collect salvage, transferring the contents to their ship's cargo holds.

For details, see [Salvage System](#7.7).

**Sources:** [deployment/supabase/functions/_shared/combat_finalization.ts:10-13](), [deployment/supabase/functions/_shared/combat_types.ts:29-36]()

---

# Page: Movement System

# Movement System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/src/GameContext.tsx](client/app/src/GameContext.tsx)
- [client/app/src/stores/game.ts](client/app/src/stores/game.ts)
- [client/app/src/stories/panels.stories.tsx](client/app/src/stories/panels.stories.tsx)
- [client/app/src/types/actions.ts](client/app/src/types/actions.ts)
- [client/app/src/types/global.d.ts](client/app/src/types/global.d.ts)
- [client/app/src/types/messages.ts](client/app/src/types/messages.ts)
- [deployment/supabase/functions/_shared/events.ts](deployment/supabase/functions/_shared/events.ts)
- [deployment/supabase/functions/_shared/map.ts](deployment/supabase/functions/_shared/map.ts)
- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/_shared/status.ts](deployment/supabase/functions/_shared/status.ts)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_known_ports/index.ts](deployment/supabase/functions/list_known_ports/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/local_map_region/index.ts](deployment/supabase/functions/local_map_region/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/functions/path_with_region/index.ts](deployment/supabase/functions/path_with_region/index.ts)
- [deployment/supabase/functions/plot_course/index.ts](deployment/supabase/functions/plot_course/index.ts)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)

</details>



## Purpose and Scope

The Movement System handles character navigation through the game universe, including immediate hyperspace entry, delayed arrival, pathfinding, and map knowledge updates. This system manages the core gameplay loop of traveling between sectors, updating exploration data, and notifying other players of movement via the `character.moved` event.

For information about the sector data structures and map rendering, see [Map Rendering System](6.5). For combat-related movement restrictions, see [Combat System](7.2).

---

## Core Concepts

### Hyperspace Transit

Movement in Gradient Bang uses a two-phase hyperspace model:

1. **Immediate Entry** - Ship enters hyperspace instantly, warp power is deducted, and other players are notified of departure.
2. **Delayed Arrival** - After a configurable delay, the ship exits hyperspace at the destination.

**Hyperspace Duration Formula:**
The delay is calculated based on ship stats and environment variables:
[deployment/supabase/functions/move/index.ts:68-71]()
```
delay_seconds = ship.turns_per_warp × BASE_MOVE_DELAY × MOVE_DELAY_SCALE
```

Where:
- `BASE_MOVE_DELAY` = 2/3 second (default) [deployment/supabase/functions/move/index.ts:68-70]()
- `MOVE_DELAY_SCALE` = 1.0 (default) [deployment/supabase/functions/move/index.ts:71-71]()
- `turns_per_warp` is defined in the `ship_definitions` table [deployment/supabase/functions/_shared/pg_queries.ts:251-251]()

### Adjacency and Warp Edges

Movement is restricted to adjacent sectors connected by **warp edges**. Each sector in `universe_structure` contains connections defining its lanes:

```typescript
export interface WarpEdge {
  to: number;
  two_way?: boolean;
  hyperlane?: boolean;
}
```
**Sources:** [deployment/supabase/functions/_shared/map.ts:20-24]()

### Warp Power Cost

Each movement consumes warp power equal to the ship's `turns_per_warp` value. Insufficient warp power prevents movement [deployment/supabase/functions/move/index.ts:356-370]().

---

## Movement Request Flow

The following diagram bridges the Natural Language request to the internal Edge Function logic and database entities.

```mermaid
sequenceDiagram
    participant Client as "Web Client / Bot"
    participant MoveEdge as "move/index.ts (Edge Function)"
    participant PG as "PostgreSQL (ship_instances)"
    participant Events as "pg_queries.ts (pgEmitCharacterEvent)"
    
    Client->>MoveEdge: POST /move {to_sector, character_id}
    MoveEdge->>MoveEdge: pgLoadCharacterContext()
    
    Note over MoveEdge: Phase 1: Hyperspace Entry
    MoveEdge->>PG: pgStartHyperspace() [UPDATE in_hyperspace=true]
    MoveEdge->>Events: Emit "movement.start"
    MoveEdge->>Events: Emit "character.moved" (depart)
    
    MoveEdge-->>Client: HTTP 200 {request_id}
    
    Note over MoveEdge: Connection Released & Sleep (hyperspace_eta)
    
    Note over MoveEdge: Phase 2: Hyperspace Exit
    MoveEdge->>PG: pgFinishHyperspace() [UPDATE current_sector]
    MoveEdge->>MoveEdge: pgMarkSectorVisited()
    MoveEdge->>Events: Emit "movement.complete"
    MoveEdge->>Events: Emit "character.moved" (arrive)
```
**Sources:** [deployment/supabase/functions/move/index.ts:75-162](), [deployment/supabase/functions/move/index.ts:164-229](), [deployment/supabase/functions/move/index.ts:453-504]()

---

## Database Operations

### Hyperspace State Management

**pgStartHyperspace** updates the ship to a hyperspace state with optimistic locking. It ensures the ship isn't already in transit or moved.
[deployment/supabase/functions/_shared/pg_queries.ts:453-482]()

**pgFinishHyperspace** finalizes the move by updating the `current_sector` and clearing hyperspace flags.
[deployment/supabase/functions/_shared/pg_queries.ts:484-507]()

### Stuck Hyperspace Recovery

Ships can become stuck in hyperspace due to execution failures. The `move` endpoint includes recovery logic that checks if the current time exceeds the `hyperspace_eta` plus a threshold.
[deployment/supabase/functions/move/index.ts:257-302]()

---

## Movement Events

### character.moved Event (Observer Notification)

This event is broadcast to all characters in the affected sector (excluding the mover).

**Departure variant**:
[deployment/supabase/functions/_shared/observers.ts:70-101]()
```typescript
{
  player: { id: "char-uuid", name: "Explorer", player_type: "human" },
  ship: { ship_id: "ship-uuid", ship_name: "Voyager", ship_type: "kestrel" },
  movement: "depart",
  timestamp: "..."
}
```

**Arrival variant**:
[deployment/supabase/functions/_shared/observers.ts:102-109]()
Identical structure but with `movement: "arrive"`.

**Sources:** [deployment/supabase/functions/_shared/observers.ts:35-68](), [deployment/supabase/functions/_shared/observers.ts:111-149]()

---

## Pathfinding and Navigation

### Shortest Path Algorithm

The system uses a Breadth-First Search (BFS) to find routes. This is used by `plot_course` and `list_known_ports`.

```mermaid
graph TB
    Start["findShortestPath()"]
    Queue["Queue [start_sector]"]
    Cache["getCachedAdjacencies()"]
    Check{"Destination reached?"}
    
    Start --> Queue
    Queue --> Cache
    Cache --> Check
    Check -- No --> Queue
    Check -- Yes --> Return["Return Path Array"]
```
**Sources:** [deployment/supabase/functions/_shared/map.ts:611-780](), [deployment/supabase/functions/_shared/pg.ts:112-117]()

### Course Plotting

The `plot_course` endpoint calculates paths between sectors and emits a `course.plot` event. It validates that the starting sector is known to the player or corporation.
[deployment/supabase/functions/plot_course/index.ts:49-165](), [deployment/supabase/functions/plot_course/index.ts:215-230]()

---

## Map Knowledge Updates

### Personal vs Corporation Knowledge

Characters maintain two layers of map knowledge. When a ship moves, the system updates the appropriate knowledge layer based on ship ownership:
[deployment/supabase/functions/move/index.ts:657-696]()

1. **Personal knowledge**: `characters.map_knowledge` JSONB column. [deployment/supabase/functions/_shared/pg_queries.ts:190-191]()
2. **Corporation knowledge**: Updated if the ship is a corporation ship. [deployment/supabase/functions/move/index.ts:672-675]()

### Local Map Region Updates

After every successful move, the system emits a `map.local` event containing a radius (default 4 hops) around the arrival sector.
[deployment/supabase/functions/move/index.ts:699-754]()

**Sources:** [deployment/supabase/functions/_shared/map.ts:151-211](), [deployment/supabase/functions/local_map_region/index.ts:162-238]()

---

## Movement Restrictions

### Combat Restriction

Characters cannot move while participating in active combat. The `move` endpoint checks for active combat records in the current sector.
[deployment/supabase/functions/move/index.ts:310-334]()

### Actor Authorization

Requests can specify an `actor_character_id` for controlling corporation ships. The system ensures the actor is a member of the corporation owning the ship.
[deployment/supabase/functions/move/index.ts:507-582]()

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:285-325](), [deployment/supabase/functions/_shared/actors.ts:27-71]()

---

## Performance Optimizations

### Connection Release During Delay

To prevent connection pool exhaustion, the `move` function releases the database connection during the hyperspace delay and re-acquires it for Phase 2.
[deployment/supabase/functions/move/index.ts:619-629]()

### Adjacency Caching

Adjacency data is cached in memory to speed up pathfinding and movement validation.
[deployment/supabase/functions/_shared/pg.ts:112-117]()
[deployment/supabase/functions/move/index.ts:65-66]()

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:108-118](), [deployment/supabase/functions/_shared/pg.ts:86-110]()

---

# Page: Combat System

# Combat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/functions/_shared/combat_events.ts](deployment/supabase/functions/_shared/combat_events.ts)
- [deployment/supabase/functions/_shared/combat_finalization.ts](deployment/supabase/functions/_shared/combat_finalization.ts)
- [deployment/supabase/functions/_shared/combat_participants.ts](deployment/supabase/functions/_shared/combat_participants.ts)
- [deployment/supabase/functions/_shared/combat_resolution.ts](deployment/supabase/functions/_shared/combat_resolution.ts)
- [deployment/supabase/functions/_shared/combat_state.ts](deployment/supabase/functions/_shared/combat_state.ts)
- [deployment/supabase/functions/_shared/combat_types.ts](deployment/supabase/functions/_shared/combat_types.ts)
- [deployment/supabase/functions/_shared/garrison_combat.ts](deployment/supabase/functions/_shared/garrison_combat.ts)
- [deployment/supabase/functions/_shared/garrison_transactions.test.ts](deployment/supabase/functions/_shared/garrison_transactions.test.ts)
- [deployment/supabase/functions/_shared/garrison_transactions.ts](deployment/supabase/functions/_shared/garrison_transactions.ts)
- [deployment/supabase/functions/combat_action/index.ts](deployment/supabase/functions/combat_action/index.ts)
- [deployment/supabase/functions/combat_collect_fighters/index.ts](deployment/supabase/functions/combat_collect_fighters/index.ts)
- [deployment/supabase/functions/combat_initiate/index.ts](deployment/supabase/functions/combat_initiate/index.ts)
- [deployment/supabase/functions/combat_leave_fighters/index.ts](deployment/supabase/functions/combat_leave_fighters/index.ts)
- [deployment/supabase/functions/combat_set_garrison_mode/index.ts](deployment/supabase/functions/combat_set_garrison_mode/index.ts)
- [deployment/supabase/functions/tests/combat_join_mid_encounter_test.ts](deployment/supabase/functions/tests/combat_join_mid_encounter_test.ts)
- [deployment/supabase/functions/tests/combat_test.ts](deployment/supabase/functions/tests/combat_test.ts)
- [deployment/supabase/migrations/20260427131818_garrison_fighter_cap.sql](deployment/supabase/migrations/20260427131818_garrison_fighter_cap.sql)
- [deployment/supabase/migrations/20260429000000_combat_state_cas.sql](deployment/supabase/migrations/20260429000000_combat_state_cas.sql)

</details>



## Purpose and Scope

This document describes the turn-based combat system in Gradient Bang. It covers combat initiation, round-based action submission, round resolution logic, combat termination, and the garrison mechanics. For information about salvage collection after combat, see [Salvage System](#7.7). For movement restrictions during combat, see [Movement System](#7.1).

---

## Overview

The combat system is a **turn-based, multi-participant** engagement system where characters submit actions during timed rounds. Combat occurs in sectors and involves ships with **fighters** (offensive units) and **shields** (defensive units). 

**Key Characteristics:**
- **Asynchronous rounds**: All participants have a deadline to submit actions (configured by `COMBAT_ROUND_TIMEOUT`, typically 30 seconds) [deployment/supabase/functions/_shared/combat_resolution.ts:51-53]().
- **Simultaneous resolution**: All submitted actions resolve at once when the round deadline expires or all participants have acted [deployment/supabase/functions/combat_action/index.ts:225-231]().
- **Mid-Encounter Joins**: Hostile ships arriving in a sector with active combat are added to the encounter as participants [deployment/supabase/functions/tests/combat_join_mid_encounter_test.ts:1-20]().
- **Auto-engagement**: Entering a sector with an "offensive" or "toll" garrison automatically triggers combat [deployment/supabase/functions/_shared/garrison_combat.ts:4-6]().
- **Salvage on destruction**: Defeated ships create salvage entries containing cargo and scrap [deployment/supabase/functions/_shared/combat_finalization.ts:152-163]().

---

## Combat State Structure

Combat state is managed as a `CombatEncounterState` object, persisted as JSON in the `sector_contents` table.

```mermaid
classDiagram
    class CombatEncounterState {
        +string combat_id
        +number sector_id
        +number round
        +string deadline
        +Record participants
        +Record pending_actions
        +boolean awaiting_resolution
        +boolean ended
        +string resolving_started_at
    }
    class CombatantState {
        +string combatant_id
        +string combatant_type
        +number fighters
        +number shields
        +number joined_round
        +boolean destruction_handled
    }
    class RoundActionState {
        +string action
        +number commit
        +string target_id
        +number destination_sector
    }
    CombatEncounterState "1" *-- "n" CombatantState : participants
    CombatEncounterState "1" *-- "n" RoundActionState : pending_actions
```

**Sources:** 
- [deployment/supabase/functions/_shared/combat_types.ts:9-120]()
- [deployment/supabase/functions/_shared/combat_state.ts:16-56]()

---

## Combat Lifecycle

### Phase 1: Initiation and Joining

Combat is initiated via the `combat_initiate` endpoint or automatically by `checkGarrisonAutoEngage` [deployment/supabase/functions/_shared/garrison_combat.ts:62-70](). 

**Concurrency Control:**
The system uses an **Optimistic Concurrency Control (OCC)** pattern. Every write to the combat state must pass the `expectedLastUpdated` timestamp to the `cas_update_combat` RPC to prevent race conditions between concurrent actions or ticks [deployment/supabase/functions/_shared/combat_state.ts:191-205]().

```mermaid
sequenceDiagram
    participant Client
    participant EF as combat_initiate / combat_action
    participant DB as Supabase (PostgreSQL)
    participant Resolution as combat_resolution.ts

    EF->>DB: loadCombatById() / loadCombatForSector()
    Note over EF,DB: Capture last_updated for OCC
    
    alt Resolution in Progress
        EF-->>Client: 409 Conflict (resolving_started_at set)
    else Submit Action
        EF->>DB: rpc("cas_update_combat")
        DB-->>EF: success/failure
    end
```

**Sources:**
- [deployment/supabase/functions/combat_action/index.ts:218-231]()
- [deployment/supabase/functions/_shared/combat_state.ts:162-206]()
- [deployment/supabase/functions/_shared/garrison_combat.ts:93-99]()

### Phase 2: Round Resolution

Resolution is triggered by a `combat_tick` (when the deadline expires) or when the final participant submits an action. The function `resolveEncounterRound` handles the logic [deployment/supabase/functions/_shared/combat_resolution.ts:62-67]().

1. **Locking**: Sets `resolving_started_at` to prevent other writers from interfering [deployment/supabase/functions/_shared/combat_resolution.ts:86-90]().
2. **Action Collection**: Combines `pending_actions`, `timeoutActions` (for those who didn't act), and `garrisonActions` [deployment/supabase/functions/_shared/combat_resolution.ts:111-118]().
3. **Engine Calculation**: Calls `resolveRound` to calculate hits and losses [deployment/supabase/functions/_shared/combat_resolution.ts:120]().
4. **Destruction Handling**: Mid-round destructions are processed via `emitNewlyDefeatedDestructions` and `ejectDestroyedFromCombat` [deployment/supabase/functions/_shared/combat_resolution.ts:183-189]().
5. **State Update**: Fighters and shields are updated for all participants [deployment/supabase/functions/_shared/combat_resolution.ts:191-195]().

**Sources:**
- [deployment/supabase/functions/_shared/combat_resolution.ts:62-200]()
- [deployment/supabase/functions/_shared/combat_finalization.ts:98-106]()

### Phase 3: Combat Termination and Finalization

Combat ends when an end state like `no_hostiles`, `stalemate`, or `defeated` is reached [deployment/supabase/functions/_shared/combat_resolution.ts:149-156]().

**Finalization Logic (`finalizeCombat`):**
- **Salvage Creation**: Converts destroyed ships' cargo and ship value into salvage entries [deployment/supabase/functions/_shared/combat_finalization.ts:158-163]().
- **Ship Conversion**: Player ships are converted to `escape_pod` types [deployment/supabase/functions/_shared/combat_finalization.ts:182-187]().
- **Cleanup**: Corporation ships (pseudo-characters) are deleted from the database [deployment/supabase/functions/_shared/combat_finalization.ts:189-192]().

**Sources:**
- [deployment/supabase/functions/_shared/combat_resolution.ts:122-147]()
- [deployment/supabase/functions/_shared/combat_finalization.ts:1-97]()

---

## Garrison System

Garrisons are automated sector defenses that can initiate and participate in combat [deployment/supabase/functions/_shared/garrison_combat.ts:1-6]().

### Garrison Modes and Behavior
| Mode | Combat Behavior |
| :--- | :--- |
| `offensive` | Automatically initiates combat with any non-friendly ship entering the sector [deployment/supabase/functions/_shared/garrison_combat.ts:159-162](). |
| `defensive` | Participates in combat only if another entity initiates it. |
| `toll` | Demands a `toll_amount`. Initiates combat if the arrival does not pay [deployment/supabase/functions/_shared/garrison_combat.ts:161](). |

### Garrison Actions
The resolution engine generates automated actions for garrisons based on their mode:
- **Toll Escalation**: If a toll is unpaid, the garrison escalates from "stalemate" to "attack" in subsequent rounds [deployment/supabase/functions/_shared/combat_resolution.ts:130-142]().
- **Payment Check**: If a participant submits a `pay` action, the engine checks `checkTollStanddown` to potentially end the encounter [deployment/supabase/functions/_shared/combat_resolution.ts:145-147]().

**Sources:**
- [deployment/supabase/functions/_shared/garrison_combat.ts:158-166]()
- [deployment/supabase/functions/_shared/combat_resolution.ts:113-118]()
- [deployment/supabase/functions/combat_leave_fighters/index.ts:94-98]()

---

## Implementation Reference

### Backend Components

| Entity | Role | File |
| :--- | :--- | :--- |
| `combat_action` | Endpoint for submitting player moves | [deployment/supabase/functions/combat_action/index.ts]() |
| `combat_resolution` | Core logic for resolving rounds and timing | [deployment/supabase/functions/_shared/combat_resolution.ts]() |
| `combat_engine` | Mathematical damage and hit calculation | [deployment/supabase/functions/_shared/combat_engine.ts]() |
| `combat_state` | Persistence and OCC locking logic | [deployment/supabase/functions/_shared/combat_state.ts]() |
| `combat_events` | Builder for round events (waiting/resolved) | [deployment/supabase/functions/_shared/combat_events.ts]() |

### Event Payloads
- **`combat.round_waiting`**: Sent at the start of a round. Includes `deadline` and `participants` [deployment/supabase/functions/_shared/combat_events.ts:175-183]().
- **`combat.round_resolved`**: Sent after resolution. Includes `hits`, `fighter_loss`, and `shield_loss` [deployment/supabase/functions/_shared/combat_events.ts:221-230]().
- **`combat.ended`**: Final event sent to participants when combat concludes [deployment/supabase/functions/_shared/combat_resolution.ts:245-251]().

**Sources:**
- [deployment/supabase/functions/_shared/combat_events.ts:175-230]()
- [deployment/supabase/functions/_shared/combat_resolution.ts:176-182]()
- [deployment/supabase/functions/tests/combat_test.ts:81-142]()

---

# Page: Trading System

# Trading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/src/components/DataTable.tsx](client/app/src/components/DataTable.tsx)
- [client/app/src/components/PortCodeString.tsx](client/app/src/components/PortCodeString.tsx)
- [client/app/src/components/panels/DataTablePanels.tsx](client/app/src/components/panels/DataTablePanels.tsx)
- [client/app/src/components/panels/RHSPanelList.tsx](client/app/src/components/panels/RHSPanelList.tsx)
- [client/app/src/components/panels/TradePanel.tsx](client/app/src/components/panels/TradePanel.tsx)
- [client/app/src/components/primitives/SliderControl.tsx](client/app/src/components/primitives/SliderControl.tsx)
- [client/app/src/stores/historySlice.ts](client/app/src/stores/historySlice.ts)
- [client/app/src/stories/ui.stories.tsx](client/app/src/stories/ui.stories.tsx)
- [client/app/src/utils/date.ts](client/app/src/utils/date.ts)
- [deployment/supabase/functions/event_query/index.ts](deployment/supabase/functions/event_query/index.ts)
- [deployment/supabase/functions/events_since/index.ts](deployment/supabase/functions/events_since/index.ts)
- [deployment/supabase/functions/tests/corporation_test.ts](deployment/supabase/functions/tests/corporation_test.ts)
- [deployment/supabase/functions/tests/megaport_services_test.ts](deployment/supabase/functions/tests/megaport_services_test.ts)
- [deployment/supabase/functions/tests/messaging_test.ts](deployment/supabase/functions/tests/messaging_test.ts)
- [deployment/supabase/functions/tests/movement_test.ts](deployment/supabase/functions/tests/movement_test.ts)
- [deployment/supabase/functions/tests/salvage_economy_test.ts](deployment/supabase/functions/tests/salvage_economy_test.ts)
- [deployment/supabase/functions/tests/task_lifecycle_test.ts](deployment/supabase/functions/tests/task_lifecycle_test.ts)
- [deployment/supabase/functions/tests/trade_test.ts](deployment/supabase/functions/tests/trade_test.ts)
- [deployment/supabase/functions/trade/index.ts](deployment/supabase/functions/trade/index.ts)

</details>



## Purpose and Scope

The trading system enables players to buy and sell commodities at ports throughout the universe. This page covers port mechanics, dynamic pricing algorithms (square-root curve), trade execution, and port discovery tools. For resource management (credits, cargo capacity), see [Economy & Resources](). For movement between ports, see [Movement System](). For map exploration mechanics that reveal ports, see [Map Knowledge & Exploration]().

---

## Port Infrastructure

### Port Types and Mega-Ports

Ports are stationary locations in sectors that trade three commodities: **Quantum Foam (QF)**, **Retro Organics (RO)**, and **Neuro Symbolics (NS)**. Each port has a three-character code (e.g., `BSB`, `SBB`) where each position corresponds to a commodity:

| Position | Commodity | `B` = Port Buys (player sells) | `S` = Port Sells (player buys) |
|----------|-----------|--------------------------------|--------------------------------|
| 0 | Quantum Foam | Player can sell QF to port | Player can buy QF from port |
| 1 | Retro Organics | Player can sell RO to port | Player can buy RO from port |
| 2 | Neuro Symbolics | Player can sell NS to port | Player can buy NS from port |

**Mega-ports** exist in Federation Space sectors and offer additional services:
- **Fighter purchases**: Capped to ship capacity, requires credits [deployment/supabase/functions/tests/megaport_services_test.ts:89-158]().
- **Warp power recharge**: Replenishes ship fuel [deployment/supabase/functions/tests/megaport_services_test.ts:177-220]().
- **Ship management**: Renaming, purchasing, and selling corporation ships [deployment/supabase/functions/tests/megaport_services_test.ts:2-12]().

**Sources:**
- [deployment/supabase/functions/trade/index.ts:22-23]()
- [deployment/supabase/functions/tests/megaport_services_test.ts:1-13]()
- [client/app/src/utils/port.ts:12-12]()

---

### Port Data Model

```mermaid
graph TB
    subgraph "Code Entity Space"
        PortRow["type PortRow"]
        PortData["type PortData"]
        PortInterface["interface Port"]
    end
    
    subgraph "Database Schema"
        PortsTable["ports table"]
        UniverseConfig["universe_config table"]
    end
    
    subgraph "Port Record Fields"
        PortID["port_id (PK)"]
        PortCode["port_code: 'BSB', 'SBS', etc."]
        MaxCapacity["max_qf, max_ro, max_ns"]
        CurrentStock["stock_qf, stock_ro, stock_ns"]
    end
    
    subgraph "Functions & Hooks"
        GetPortPrices["getPortPrices()"]
        GetPortStock["getPortStock()"]
        IsMegaPort["pgIsMegaPortSector()"]
        TradePanel["TradePanelPortExchange"]
    end
    
    PortsTable --> PortID
    PortsTable --> PortCode
    PortsTable --> MaxCapacity
    PortsTable --> CurrentStock
    
    PortRow -.->|"maps to"| PortsTable
    PortData -.->|"derived via"| GetPortPrices
    PortInterface -.->|"rendered by"| TradePanel
    UniverseConfig -.->|"checked by"| IsMegaPort
```

**Sources:**
- [deployment/supabase/functions/_shared/pg_queries.ts:28-30]()
- [deployment/supabase/functions/_shared/trading.ts:33-46]()
- [client/app/src/components/panels/TradePanel.tsx:39-45]()

---

## Dynamic Pricing System

### Price Calculation Logic

Port prices adjust dynamically based on inventory levels. The system uses square-root curves to ensure that prices respond to scarcity and abundance.

- **Selling to Players**: Prices are higher when port stock is low [deployment/supabase/functions/_shared/trading.ts:34-34]().
- **Buying from Players**: Prices are higher when the port has little of that commodity and needs to restock [deployment/supabase/functions/_shared/trading.ts:35-35]().

The frontend visualizes these price changes by comparing current prices against historical sector data, displaying percentage shifts (e.g., +5%) [client/app/src/components/panels/TradePanel.tsx:50-55]().

**Sources:**
- [deployment/supabase/functions/trade/index.ts:34-37]()
- [client/app/src/components/panels/TradePanel.tsx:113-124]()

---

## Trade Execution Flow

### Trade RPC Endpoint

The `trade` endpoint handles the exchange of commodities for credits. It employs optimistic concurrency control with retries to handle high-frequency inventory updates [deployment/supabase/functions/trade/index.ts:70-71]().

```mermaid
sequenceDiagram
    participant Client as Web/Agent Client
    participant Trade as trade/index.ts
    participant PG as pg_queries.ts
    participant DB as PostgreSQL
    
    Client->>Trade: POST /trade {commodity, units, character_id}
    Trade->>PG: pgEnforceRateLimit()
    Trade->>PG: pgLoadCharacter() & pgLoadShip()
    Trade->>PG: pgEnsureActorAuthorization()
    
    Note over Trade: Validate Stock, Credits, and Location
    
    Trade->>PG: pgExecuteTradeTransaction()
    activate PG
    PG->>DB: BEGIN;
    PG->>DB: UPDATE ports (stock_x = stock_x +/- units)
    PG->>DB: UPDATE ship_instances (credits, cargo_x)
    PG->>DB: COMMIT;
    deactivate PG
    
    Trade->>PG: pgRecordPortTransaction()
    Trade->>PG: pgEmitCharacterEvent("trade.executed")
    
    Trade-->>Client: successResponse()
```

**Sources:**
- [deployment/supabase/functions/trade/index.ts:73-162]()
- [deployment/supabase/functions/trade/index.ts:198-236]()
- [deployment/supabase/functions/trade/index.ts:224-228]()

---

### Trade Validation Rules

The trade endpoint enforces strict constraints before any database modifications occur:

| Constraint | Code Implementation | Error Status |
|------------|---------------------|--------------|
| **Hyperspace** | `ship.in_hyperspace` check | `409 Conflict` |
| **Authorization** | `pgEnsureActorAuthorization` | `403 Forbidden` |
| **Commodity Type** | `normalizeCommodityValue` | `400 Bad Request` |
| **Port Support** | `portSupportsTrade` | `400 Bad Request` |
| **Transaction** | `validateBuyTransaction` / `validateSellTransaction` | `400 Bad Request` |

**Sources:**
- [deployment/supabase/functions/trade/index.ts:230-249]()
- [deployment/supabase/functions/trade/index.ts:41-42]()

---

## Frontend UI and History

### Trade Panel
The `TradePanelPortExchange` component renders the current port's buy/sell opportunities. It includes:
- **Commodity Icons**: Visual representation of QF, RO, and NS [client/app/src/components/panels/TradePanel.tsx:33-37]().
- **Order Form**: A slider-based interface for selecting quantities, capped by ship cargo or port stock [client/app/src/components/panels/TradePanel.tsx:144-160]().
- **Price Indicators**: Real-time pricing with color-coded "BUYS" (success) and "SELLS" (warning) labels [client/app/src/components/panels/TradePanel.tsx:95-104]().

### History Tracking
The client maintains two types of trade-related history in the `historySlice`:
1.  **Activity Log**: General log of `character.moved` and trade events [client/app/src/components/panels/DataTablePanels.tsx:114-120]().
2.  **Trade History**: Specific log of transactions, capped at 100 entries [client/app/src/stores/historySlice.ts:9-9]().
3.  **Known Ports**: A cached list of ports discovered during exploration [client/app/src/stores/historySlice.ts:18-19]().

**Sources:**
- [client/app/src/components/panels/TradePanel.tsx:39-81]()
- [client/app/src/stores/historySlice.ts:63-78]()
- [client/app/src/components/panels/DataTablePanels.tsx:110-120]()

---

## Synchronization and Events

### Event Polling
The system relies on the `events_since` endpoint for synchronizing trade state across clients.
- **Recipient Filtering**: Events are filtered by `character_id`, `ship_ids`, or `corp_id` [deployment/supabase/functions/events_since/index.ts:128-136]().
- **Task Correlation**: AI-driven trades include a `task_id` in the payload, allowing agents to correlate trade completion events with specific autonomous tasks [deployment/supabase/functions/trade/index.ts:106-114]().

### Event Querying
For auditing or complex agent logic, the `event_query` endpoint allows searching through historical trade and movement events using filters like `filter_sector` or `filter_event_type` [deployment/supabase/functions/event_query/index.ts:100-110]().

**Sources:**
- [deployment/supabase/functions/events_since/index.ts:120-150]()
- [deployment/supabase/functions/event_query/index.ts:73-109]()
- [deployment/supabase/functions/trade/index.ts:19-25]()

---

# Page: Corporation System

# Corporation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/src/components/dialogs/KickConfirmDialog.tsx](client/app/src/components/dialogs/KickConfirmDialog.tsx)
- [client/app/src/components/dialogs/LeaveConfirmDialog.tsx](client/app/src/components/dialogs/LeaveConfirmDialog.tsx)
- [deployment/supabase/functions/_shared/corporations.ts](deployment/supabase/functions/_shared/corporations.ts)
- [deployment/supabase/functions/_shared/visibility.ts](deployment/supabase/functions/_shared/visibility.ts)
- [deployment/supabase/functions/corporation_create/index.ts](deployment/supabase/functions/corporation_create/index.ts)
- [deployment/supabase/functions/corporation_info/index.ts](deployment/supabase/functions/corporation_info/index.ts)
- [deployment/supabase/functions/corporation_join/index.ts](deployment/supabase/functions/corporation_join/index.ts)
- [deployment/supabase/functions/corporation_kick/index.ts](deployment/supabase/functions/corporation_kick/index.ts)
- [deployment/supabase/functions/corporation_leave/index.ts](deployment/supabase/functions/corporation_leave/index.ts)
- [deployment/supabase/functions/my_corporation/index.ts](deployment/supabase/functions/my_corporation/index.ts)
- [deployment/supabase/functions/tests/transfer_test.ts](deployment/supabase/functions/tests/transfer_test.ts)
- [src/gradientbang/prompts/fragments/corporations.md](src/gradientbang/prompts/fragments/corporations.md)
- [src/gradientbang/prompts/fragments/ships.md](src/gradientbang/prompts/fragments/ships.md)
- [src/gradientbang/prompts/fragments/transfers.md](src/gradientbang/prompts/fragments/transfers.md)

</details>



**Purpose:** This document describes the corporation system in Gradient Bang, covering multi-player organization membership, shared map knowledge, corporation-owned ships, and event visibility rules. Corporations allow players to pool resources, share exploration data, and control multiple ships collectively.

---

## Overview

Corporations are multi-player organizations that provide:
- **Shared map knowledge** populated by exploration from any member or corporation ship.
- **Corporation-owned ships** controllable by any member (up to 3 concurrent corp ships per player in voice sessions).
- **Event visibility** to all members for corporation-relevant activities.
- **Member management** with join/leave/kick tracking and voice-friendly invite code security.
- **Financial infrastructure** via corporate credits, bank deposits, and ship sales.

**Sources:** [src/gradientbang/prompts/fragments/corporations.md:3-47](), [deployment/supabase/functions/_shared/corporations.ts:28-57](), [deployment/supabase/functions/tests/transfer_test.ts:185-215]()

---

## Data Model

### Database Tables

Corporations are stored across several primary tables. The system uses soft-deletion for corporations to maintain the integrity of historical events.

| Table | Key Fields | Purpose |
|-------|-----------|---------|
| `corporations` | `corp_id`, `name`, `disbanded_at`, `invite_code` | Corporation registry (Soft-delete via `disbanded_at`). |
| `corporation_members` | `corp_id`, `character_id`, `left_at` | Active and historical membership. |
| `characters` | `corporation_id`, `corporation_joined_at` | Member link on character records. |
| `ship_instances` | `owner_type`, `owner_corporation_id` | Ship ownership (can be `player` or `corporation`). |

**Sources:** [deployment/supabase/functions/_shared/corporations.ts:11-26](), [deployment/supabase/functions/corporation_leave/index.ts:159-163](), [deployment/supabase/functions/corporation_create/index.ts:169-177]()

---

## Corporation Membership

### Lifecycle Management
1. **Creation:** Costs 10,000 credits. Generates a unique two-word space-themed passphrase (e.g., `nebula-drift`). [deployment/supabase/functions/corporation_create/index.ts:35-45](), [deployment/supabase/functions/_shared/corporations.ts:63-112]()
2. **Joining:** Requires a valid `corp_id` and the current `invite_code`. [src/gradientbang/prompts/fragments/corporations.md:25-29]()
3. **Leaving:** Members can leave at any time. If the founder or last member leaves, the corporation disbands. [deployment/supabase/functions/corporation_leave/index.ts:160-164]()
4. **Kicking:** Founders can remove members. This triggers a confirmation dialog on the kicker's client. [deployment/supabase/functions/corporation_kick/index.ts:186-204]()

### Security and Invite Codes
Invite codes are normalized to handle voice-to-text variations (e.g., "nebula drift" vs "nebula-drift"). Founders can regenerate the code to rotate access.

**Sources:** [deployment/supabase/functions/_shared/corporations.ts:124-127](), [src/gradientbang/prompts/fragments/corporations.md:124-130]()

### Authorization Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        Voice["'Task the probe to explore'"]
        Tool["start_task(ship_id='probe_uuid')"]
    end

    subgraph "Code Entity Space"
        Edge["corporation_info / start_task"]
        Auth["isActiveCorporationMember()"]
        SI["ship_instances table"]
        CM["corporation_members table"]
    end

    Voice --> Tool
    Tool --> Edge
    Edge --> Auth
    Auth -- "Verify actor_id" --> CM
    Edge -- "Verify ship ownership" --> SI
    CM -- "left_at IS NULL" --> Allowed["Action Permitted"]
```

**Sources:** [deployment/supabase/functions/_shared/corporations.ts:179-196](), [src/gradientbang/prompts/fragments/corporations.md:56-62]()

---

## Shared Map Knowledge

Corporation map knowledge allows members to see sectors explored by any other member or autonomous ship.

### Visibility Rules
Recipients for sector-based events include ship observers and garrison owners. If a garrison is owned by a corporation member, all active members of that corporation are added as recipients.

**Sources:** [deployment/supabase/functions/_shared/visibility.ts:85-95](), [deployment/supabase/functions/_shared/visibility.ts:209-213]()

---

## Corporation Ship Management

### Acquisition and Disposal
- **Autonomous Ships:** `autonomous_probe` and `autonomous_light_hauler` can *only* be purchased for corporations. [src/gradientbang/prompts/fragments/corporations.md:79-84]()
- **Purchase:** Uses the buyer's ship credits. [src/gradientbang/prompts/fragments/ships.md:46-49]()
- **Selling:** Only the player who purchased a corporation ship can sell it. Selling must occur at a mega-port. [src/gradientbang/prompts/fragments/ships.md:51-61]()

### Financial Operations
Corporation ships can deposit credits into a member's bank account at Federation mega-ports, but they cannot withdraw credits.

**Sources:** [src/gradientbang/prompts/fragments/corporations.md:131-146](), [deployment/supabase/functions/tests/transfer_test.ts:8-10]()

---

## Event Visibility and Routing

Corporation events use a fan-out mechanism to notify all active members.

```mermaid
sequenceDiagram
    participant S as Server (Edge Function)
    participant E as emitCorporationEvent
    participant V as computeCorpMemberRecipients
    participant DB as event_recipients table

    S->>E: event_type: "corporation.member_joined"
    E->>V: Fetch active corp members
    V-->>E: List of character_ids
    E->>DB: INSERT recipients (reason: "corp_member")
```

### Key Corporation Events
- **`corporation.leave_pending`**: Emitted to the character when a destructive action (leave/disband) requires UI confirmation. [deployment/supabase/functions/corporation_leave/index.ts:179-194]()
- **`corporation.kick_pending`**: Emitted to the kicker to trigger the `KickConfirmDialog`. [deployment/supabase/functions/corporation_kick/index.ts:190-204]()
- **`warp.transfer` / `credits.transfer`**: Shared when resources move between corp ships. [deployment/supabase/functions/tests/transfer_test.ts:168-180]()

**Sources:** [client/app/src/components/dialogs/KickConfirmDialog.tsx:12-18](), [client/app/src/components/dialogs/LeaveConfirmDialog.tsx:12-20](), [deployment/supabase/functions/_shared/visibility.ts:209-240]()

---

## Implementation Reference

### Key Functions

| Function | File | Description |
|----------|------|-------------|
| `generateUniqueInviteCode` | `_shared/corporations.ts` | Generates a non-colliding two-word passphrase. |
| `isActiveCorporationMember` | `_shared/corporations.ts` | Validates membership (checks `left_at IS NULL`). |
| `fetchCorporationShipSummaries` | `_shared/corporations.ts` | Returns detailed status for all ships in a fleet. |
| `computeCorpMemberRecipients` | `_shared/visibility.ts` | Resolves all characters who should receive a corp event. |
| `markCorporationMembershipLeft` | `_shared/corporations.ts` | Updates membership record with a `left_at` timestamp. |

**Sources:** [deployment/supabase/functions/_shared/corporations.ts:134-155](), [deployment/supabase/functions/_shared/corporations.ts:179-196](), [deployment/supabase/functions/_shared/visibility.ts:209-213](), [deployment/supabase/functions/corporation_leave/index.ts:220-221]()

---

# Page: Map Knowledge & Exploration

# Map Knowledge & Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/.ladle/components.tsx](client/app/.ladle/components.tsx)
- [client/app/src/components/MapZoomControls.tsx](client/app/src/components/MapZoomControls.tsx)
- [client/app/src/components/SectorMap.tsx](client/app/src/components/SectorMap.tsx)
- [client/app/src/components/panels/BigMapPanel.tsx](client/app/src/components/panels/BigMapPanel.tsx)
- [client/app/src/components/panels/MiniMapPanel.tsx](client/app/src/components/panels/MiniMapPanel.tsx)
- [client/app/src/components/screens/ScreenContainer.tsx](client/app/src/components/screens/ScreenContainer.tsx)
- [client/app/src/fx/map/SectorMapFX.tsx](client/app/src/fx/map/SectorMapFX.tsx)
- [client/app/src/stores/mapSlice.ts](client/app/src/stores/mapSlice.ts)
- [client/app/src/stories/game.stories.tsx](client/app/src/stories/game.stories.tsx)
- [client/app/src/stories/map.stories.tsx](client/app/src/stories/map.stories.tsx)
- [client/app/src/types/constants.ts](client/app/src/types/constants.ts)
- [client/app/src/utils/map.ts](client/app/src/utils/map.ts)
- [deployment/supabase/functions/_shared/events.ts](deployment/supabase/functions/_shared/events.ts)
- [deployment/supabase/functions/_shared/map.ts](deployment/supabase/functions/_shared/map.ts)
- [deployment/supabase/functions/_shared/status.ts](deployment/supabase/functions/_shared/status.ts)
- [deployment/supabase/functions/list_known_ports/index.ts](deployment/supabase/functions/list_known_ports/index.ts)
- [deployment/supabase/functions/local_map_region/index.ts](deployment/supabase/functions/local_map_region/index.ts)
- [deployment/supabase/functions/path_with_region/index.ts](deployment/supabase/functions/path_with_region/index.ts)
- [deployment/supabase/functions/plot_course/index.ts](deployment/supabase/functions/plot_course/index.ts)
- [deployment/supabase/functions/tests/corporation_test.ts](deployment/supabase/functions/tests/corporation_test.ts)
- [deployment/supabase/functions/tests/megaport_services_test.ts](deployment/supabase/functions/tests/megaport_services_test.ts)
- [deployment/supabase/functions/tests/messaging_test.ts](deployment/supabase/functions/tests/messaging_test.ts)
- [deployment/supabase/functions/tests/movement_test.ts](deployment/supabase/functions/tests/movement_test.ts)
- [deployment/supabase/functions/tests/salvage_economy_test.ts](deployment/supabase/functions/tests/salvage_economy_test.ts)
- [deployment/supabase/functions/tests/task_lifecycle_test.ts](deployment/supabase/functions/tests/task_lifecycle_test.ts)
- [deployment/supabase/functions/tests/trade_test.ts](deployment/supabase/functions/tests/trade_test.ts)

</details>



This page documents the **map knowledge system**, which tracks which sectors each player and corporation have explored. Map knowledge determines what information players can access about the universe, including sector positions, warp lanes, ports, and last visit timestamps. The system supports both personal and corporation-level knowledge that are merged for display.

For information about map rendering and visualization, see [6.5 Map Rendering System](). For movement mechanics and sector transitions, see [7.1 Movement System]().

---

## Purpose and Scope

The map knowledge system serves three core functions:

1. **Tracking Exploration Progress** - Records which sectors a character or corporation has visited.
2. **Information Visibility** - Determines what map data is available to AI agents via tools and to human players via the UI.
3. **Corporation Knowledge Sharing** - Allows corporation members to benefit from collective exploration, where a sector visited by one member or a corp ship becomes visible to all members.

Map knowledge is **sparse and player-specific**. A new player starts with only the starting sector (usually sector 0) in their knowledge. As they explore, their knowledge graph expands to include adjacent sectors, warp lanes, port locations, and visit timestamps.

---

## Knowledge Data Model

### Data Structures

Map knowledge is represented as a structured object containing visited sectors and metadata.

**MapKnowledge Object**
[deployment/supabase/functions/_shared/map.ts:83-88]()

```typescript
export interface MapKnowledge {
  total_sectors_visited: number;
  sectors_visited: Record<string, MapKnowledgeEntry>;
  current_sector?: number | null;
  last_update?: string | null;
}

export interface MapKnowledgeEntry {
  adjacent_sectors?: number[];
  last_visited?: string;
  position?: [number, number];
  port?: Record<string, unknown> | null;
  source?: "player" | "corp" | "both";
}
```

### Normalization Logic
The system uses `normalizeMapKnowledge` to safely parse raw database JSONB data into typed structures, ensuring that adjacent sector lists are numeric and positions are valid 2D tuples.
[deployment/supabase/functions/_shared/map.ts:151-211]()

**Sources:** [deployment/supabase/functions/_shared/map.ts:75-88](), [deployment/supabase/functions/_shared/map.ts:151-211]()

---

## Personal vs Corporation Knowledge

The system distinguishes between personal exploration and shared corporation exploration.

### Knowledge Provenance (`source` field)
The `source` field in a `MapKnowledgeEntry` indicates how the information was acquired:
- `"player"`: Sector visited by this character personally.
- `"corp"`: Sector visited by a corporation ship or another member, but not by this character.
- `"both"`: Sector visited by both the character and the corporation.

**Sources:** [deployment/supabase/functions/_shared/map.ts:80](), [deployment/supabase/functions/_shared/map.ts:198-203]()

### Natural Language to Code Mapping: Visibility
The following diagram illustrates how visibility rules in the game's "Natural Language Space" map to the underlying code entities.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["'I know this sector'"]
        B["'My corp knows this'"]
        C["'I can see a path'"]
    end

    subgraph "Code Entities Space"
        E1["characters.map_knowledge"]
        E2["corporation_map_knowledge"]
        F1["normalizeMapKnowledge()"]
        F2["loadMapKnowledge()"]
        F3["local_map_region"]
    end

    A --> E1
    B --> E2
    A & B --> F1
    F2 --> F1
    F1 --> F3
    C --> F3
```
**Sources:** [deployment/supabase/functions/_shared/map.ts:17-17](), [deployment/supabase/functions/_shared/map.ts:151-151](), [deployment/supabase/functions/local_map_region/index.ts:1-50]()

---

## Map Exploration & BFS Search

When the system needs to provide map data (for the UI or AI tools), it performs a Breadth-First Search (BFS) starting from a center sector (usually the player's current location) using the player's merged map knowledge.

### Key Functions
- `loadMapKnowledge`: Fetches and merges personal and corporation knowledge. [deployment/supabase/functions/_shared/map.ts:17-17]()
- `local_map_region`: An edge function that returns a region of sectors based on hops from a center point. [deployment/supabase/functions/local_map_region/index.ts:1-50]()
- `list_known_ports`: Uses map knowledge to filter and return tradeable ports within a specific range. [deployment/supabase/functions/list_known_ports/index.ts:163-223]()

### Sector Visibility Logic
1. **Visited Sectors**: Sectors present in `MapKnowledge.sectors_visited`. Full data (ports, lanes) is visible.
2. **Unvisited (Visible) Sectors**: Sectors that are adjacent to a visited sector. These appear on the map so the player knows where they *can* go, but specific port stocks or garrison details are hidden until visited.
3. **Muted Sectors**: Known sectors that fall outside the current `maxDistance` or viewport bounds.

**Sources:** [client/app/src/fx/map/SectorMapFX.tsx:149-180](), [deployment/supabase/functions/list_known_ports/index.ts:163-223]()

---

## Map Snapshots & UI Integration

A `SectorSnapshot` is a detailed view of a single sector's current state, including transient entities like players and salvage.

```typescript
export interface SectorSnapshot {
  id: number;
  region?: string | null;
  adjacent_sectors: Record<string, AdjacentSectorInfo>;
  position: [number, number];
  port: Record<string, unknown> | null;
  players: Array<Record<string, unknown>>;
  garrison: Record<string, unknown> | null;
  salvage: Array<Record<string, unknown>>;
  unowned_ships: Array<Record<string, unknown>>;
  scene_config: unknown;
}
```
**Sources:** [deployment/supabase/functions/_shared/map.ts:40-51]()

### Data Flow: Exploration to Knowledge
The following diagram shows the flow of data from exploration to persistent map knowledge storage.

```mermaid
sequenceDiagram
    participant P as Player/Ship
    participant M as move/index.ts
    participant MK as _shared/map.ts
    participant DB as PostgreSQL (JSONB)

    P->>M: call move(to_sector)
    M->>MK: loadMapKnowledge()
    MK->>DB: SELECT map_knowledge FROM characters
    Note over DB: characters.map_knowledge updated via triggers/RPC
    alt if corporation member
        MK->>DB: SELECT map_knowledge FROM corporation_map_knowledge
    end
    MK->>M: return MapKnowledge
    M->>P: emit map.local (LocalMapRegionPayload)
```
**Sources:** [deployment/supabase/functions/_shared/map.ts:17-17](), [deployment/supabase/functions/local_map_region/index.ts:1-50]()

---

## Map Discovery Tools

### Known Ports Discovery
The `list_known_ports` edge function allows players (and AI agents) to query their knowledge for specific trading opportunities. It calculates real-time prices based on the port's `port_code` and current stock levels.
[deployment/supabase/functions/list_known_ports/index.ts:116-161]()

| Logic Component | Implementation |
| :--- | :--- |
| **Price Calculation** | Uses `sqrt` curve based on stock fullness/scarcity. |
| **Port Codes** | `BBB` (Buys all), `SSS` (Sells all), `BSS` (Buy QF, Sell RO/NS). |
| **Range Filtering** | Filters by `max_hops` from the player's current position. |

**Sources:** [deployment/supabase/functions/list_known_ports/index.ts:47-89](), [deployment/supabase/functions/list_known_ports/index.ts:96-110]()

### Client-Side State
The `mapSlice.ts` in the Zustand store manages the local cache of map data.
- `local_map_data`: Data for the immediate vicinity (MiniMap). [client/app/src/stores/mapSlice.ts:51-51]()
- `regional_map_data`: Larger dataset for the Big Map view. [client/app/src/stores/mapSlice.ts:52-52]()
- `updateMapSectors`: Updates specific nodes when events (like port updates) arrive. [client/app/src/stores/mapSlice.ts:75-75]()

**Sources:** [client/app/src/stores/mapSlice.ts:48-98](), [client/app/src/components/SectorMap.tsx:128-148]()

---

# Page: Economy & Resources

# Economy & Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/functions/_shared/combat_engine.ts](deployment/supabase/functions/_shared/combat_engine.ts)
- [deployment/supabase/functions/bank_transfer/index.ts](deployment/supabase/functions/bank_transfer/index.ts)
- [deployment/supabase/functions/dump_cargo/index.ts](deployment/supabase/functions/dump_cargo/index.ts)
- [deployment/supabase/functions/my_status/index.ts](deployment/supabase/functions/my_status/index.ts)
- [deployment/supabase/functions/purchase_fighters/index.ts](deployment/supabase/functions/purchase_fighters/index.ts)
- [deployment/supabase/functions/recharge_warp_power/index.ts](deployment/supabase/functions/recharge_warp_power/index.ts)
- [deployment/supabase/functions/salvage_collect/index.ts](deployment/supabase/functions/salvage_collect/index.ts)
- [deployment/supabase/functions/ship_purchase/index.ts](deployment/supabase/functions/ship_purchase/index.ts)
- [deployment/supabase/functions/ship_rename/index.ts](deployment/supabase/functions/ship_rename/index.ts)
- [deployment/supabase/functions/task_lifecycle/index.ts](deployment/supabase/functions/task_lifecycle/index.ts)
- [deployment/supabase/functions/tests/corp_ship_status_test.ts](deployment/supabase/functions/tests/corp_ship_status_test.ts)
- [deployment/supabase/functions/tests/transfer_test.ts](deployment/supabase/functions/tests/transfer_test.ts)
- [deployment/supabase/functions/transfer_credits/index.ts](deployment/supabase/functions/transfer_credits/index.ts)
- [deployment/supabase/functions/transfer_warp_power/index.ts](deployment/supabase/functions/transfer_warp_power/index.ts)
- [src/gradientbang/prompts/fragments/corporations.md](src/gradientbang/prompts/fragments/corporations.md)
- [src/gradientbang/prompts/fragments/ships.md](src/gradientbang/prompts/fragments/ships.md)
- [src/gradientbang/prompts/fragments/transfers.md](src/gradientbang/prompts/fragments/transfers.md)

</details>



This document describes the economic system and resource management in Gradient Bang. It covers the primary resources (credits, warp power, fighters, cargo, shields), their storage, acquisition, and transfer mechanics.

For trading mechanics and port systems, see [7.3 Trading System](). For ship acquisition and upgrades, see [7.1 Movement System]().

---

## Resource Types

Gradient Bang uses five primary resource types that constrain and enable player actions:

| Resource | Storage Location | Usage | Replenishment |
|----------|-----------------|-------|---------------|
| **Credits (Ship)** | `ship_instances.credits` | Trading, purchasing | Trading, salvage, transfers |
| **Credits (Bank)** | `characters.credits_in_megabank` | Long-term storage | Bank deposits at mega-ports |
| **Warp Power** | `ship_instances.current_warp_power` | Movement between sectors | Recharge at mega-ports, transfers |
| **Fighters** | `ship_instances.current_fighters` | Combat, garrisons | Purchase at mega-ports |
| **Cargo** | `ship_instances.cargo_qf/ro/ns` | Trading inventory | Trading at ports |
| **Shields** | `ship_instances.current_shields` | Combat defense | Automatic (per ship class) |

**Sources:** [deployment/supabase/functions/_shared/status.ts:23-43](), [deployment/supabase/functions/purchase_fighters/index.ts:16-16](), [deployment/supabase/functions/recharge_warp_power/index.ts:53-53]()

---

## Credits System

Credits are the primary currency, used for trading, purchasing fighters and warp power, and player-to-player transfers. Liquid credits are stored on the ship record rather than the character.

### Ship Credits vs Bank Credits

```mermaid
graph TB
    ShipCredits["ship_instances.credits<br/>(Liquid, at-risk)"]
    BankCredits["characters.credits_in_megabank<br/>(Secured storage)"]
    
    Trading["Trade Endpoint<br/>buy/sell cargo"]
    Purchase["Purchase Endpoints<br/>fighters, warp power"]
    Transfer["Transfer Endpoint<br/>player-to-player"]
    BankDeposit["bank_transfer (deposit)<br/>at mega-ports"]
    BankWithdraw["bank_transfer (withdraw)<br/>at mega-ports"]
    
    Trading -->|"deduct/add"| ShipCredits
    Purchase -->|"deduct"| ShipCredits
    Transfer -->|"deduct/add"| ShipCredits
    ShipCredits -->|"deposit"| BankDeposit
    BankDeposit -->|"add"| BankCredits
    BankCredits -->|"withdraw"| BankWithdraw
    BankWithdraw -->|"add"| ShipCredits
    
    Combat["Combat Loss"]
    Salvage["salvage_collect"]
    
    Combat -.->|"risk"| ShipCredits
    Salvage -->|"add"| ShipCredits
```

**Sources:** [deployment/supabase/functions/bank_transfer/index.ts:205-235](), [deployment/supabase/functions/transfer_credits/index.ts:212-230](), [deployment/supabase/functions/salvage_collect/index.ts:253-270]()

### Credit Transfers

Players can transfer credits to each other via the `transfer_credits` endpoint. Both sender and receiver get a `credits.transfer` event with their respective `transfer_direction` field.

**Validation:**
- Amount must be a positive integer [deployment/supabase/functions/transfer_credits/index.ts:212-214]().
- Both ships must be in the same sector [deployment/supabase/functions/tests/transfer_test.ts:93-100]().
- Source ship must have sufficient credits [deployment/supabase/functions/transfer_credits/index.ts:311-316]().
- Actor must be authorized to control the source ship [deployment/supabase/functions/transfer_credits/index.ts:219-225]().

**Sources:** [deployment/supabase/functions/transfer_credits/index.ts:1-250](), [deployment/supabase/functions/tests/transfer_test.ts:65-130](), [src/gradientbang/prompts/fragments/transfers.md:78-108]()

### Bank Transactions

Bank deposits and withdrawals are available only at Federation Space mega-ports via the `bank_transfer` endpoint [deployment/supabase/functions/bank_transfer/index.ts:59-135]().

**Key Logic:**
- **Deposit:** Moves credits from `ship_instances.credits` to `characters.credits_in_megabank` [deployment/supabase/functions/bank_transfer/index.ts:205-340]().
- **Withdraw:** Moves credits from bank to ship [deployment/supabase/functions/bank_transfer/index.ts:342-450]().
- **Authorization:** For corporation ships, the actor must have appropriate authorization. Corporation ships can deposit credits to member bank accounts but **cannot** withdraw from them [src/gradientbang/prompts/fragments/corporations.md:131-147]().
- **Location:** Both operations require the ship to be in a mega-port sector [deployment/supabase/functions/bank_transfer/index.ts:281-294]().

**Sources:** [deployment/supabase/functions/bank_transfer/index.ts:1-450](), [src/gradientbang/prompts/fragments/transfers.md:130-170](), [src/gradientbang/prompts/fragments/corporations.md:131-147]()

---

## Warp Power System

Warp power is consumed for movement between sectors. Each ship class has a `warp_power_capacity` and `turns_per_warp` cost.

### Warp Power Recharging

Warp power can be purchased at mega-ports via the `recharge_warp_power` endpoint. The price is fixed at **2 credits per unit** [deployment/supabase/functions/recharge_warp_power/index.ts:53-53]().

**Validation:**
- Must be at a mega-port sector [deployment/supabase/functions/recharge_warp_power/index.ts:205-214]().
- Must not be in hyperspace [deployment/supabase/functions/recharge_warp_power/index.ts:199-204]().
- Cannot exceed `warp_power_capacity` [deployment/supabase/functions/recharge_warp_power/index.ts:216-223]().
- Must have sufficient credits [deployment/supabase/functions/recharge_warp_power/index.ts:227-233]().

**Sources:** [deployment/supabase/functions/recharge_warp_power/index.ts:1-250](), [src/gradientbang/prompts/fragments/transfers.md:109-129]()

### Warp Power Transfers

Players can transfer warp power when in the same sector via the `transfer_warp_power` endpoint [deployment/supabase/functions/transfer_warp_power/index.ts:83-142](). Partial transfers are considered successful if the recipient hits capacity [src/gradientbang/prompts/fragments/transfers.md:58-76]().

**Sources:** [deployment/supabase/functions/transfer_warp_power/index.ts:1-250](), [deployment/supabase/functions/tests/transfer_test.ts:136-180](), [src/gradientbang/prompts/fragments/transfers.md:3-76]()

---

## Fighter System

Fighters are used for combat and can be deployed as garrisons. Each ship has a maximum fighter capacity defined in `ship_definitions.fighters`.

### Fighter Purchasing

Fighters can be purchased at mega-ports via the `purchase_fighters` endpoint. The price is fixed at **50 credits per fighter** [deployment/supabase/functions/purchase_fighters/index.ts:16-16]().

**Validation:**
- Must be at a mega-port [deployment/supabase/functions/purchase_fighters/index.ts:211-220]().
- Cannot exceed ship's `max_fighters` capacity [deployment/supabase/functions/purchase_fighters/index.ts:222-228]().
- Escape pods cannot carry fighters [deployment/supabase/functions/purchase_fighters/index.ts:231-235]().

**Sources:** [deployment/supabase/functions/purchase_fighters/index.ts:1-250]()

---

## Cargo System

Cargo consists of three commodities: quantum foam (QF), retro organics (RO), and neuro symbolics (NS) [deployment/supabase/functions/dump_cargo/index.ts:42-46]().

### Cargo Operations

| Operation | Endpoint | Effect |
|-----------|----------|--------|
| **Dump Cargo** | `dump_cargo` | Removes items from ship and creates a `salvage` entry in `sector_contents` [deployment/supabase/functions/dump_cargo/index.ts:220-350](). |
| **Collect Salvage** | `salvage_collect` | Transfers items from a salvage entry to ship cargo holds [deployment/supabase/functions/salvage_collect/index.ts:160-350](). |

**Validation for `dump_cargo`:**
- Commodity must be valid (QF, RO, NS) [deployment/supabase/functions/dump_cargo/index.ts:188-194]().
- Ship must actually possess the units [deployment/supabase/functions/dump_cargo/index.ts:250-265]().
- Ship cannot be in hyperspace [deployment/supabase/functions/dump_cargo/index.ts:231-236]().

**Sources:** [deployment/supabase/functions/dump_cargo/index.ts:1-350](), [deployment/supabase/functions/salvage_collect/index.ts:1-350]()

---

## Data Flow: Resource State to Code

This diagram bridges the conceptual resource state with the specific functions and database interactions used in the codebase.

```mermaid
graph TB
    subgraph "API Endpoints (Deno.serve)"
        BT["bank_transfer"]
        TC["transfer_credits"]
        PF["purchase_fighters"]
        DC["dump_cargo"]
        SP["ship_purchase"]
    end

    subgraph "Shared Logic (_shared/)"
        Auth["ensureActorAuthorization"]
        Status["loadCharacter / loadShip"]
        PG["acquirePgClient / pgBuildStatusPayload"]
        Ships["calculateTradeInValue / isAutonomousShipType"]
    end

    subgraph "Database (PostgreSQL)"
        ShipTable["ship_instances<br/>(credits, cargo_*, warp_power)"]
        CharTable["characters<br/>(credits_in_megabank)"]
        SectTable["sector_contents<br/>(salvage)"]
        DefTable["ship_definitions"]
    end

    BT --> Status
    BT --> PG
    PG --> ShipTable
    PG --> CharTable

    DC --> Auth
    DC --> SectTable
    
    PF --> ShipTable
    TC --> ShipTable

    SP --> Ships
    SP --> DefTable
    SP --> ShipTable
```

**Sources:** [deployment/supabase/functions/bank_transfer/index.ts:59-64](), [deployment/supabase/functions/dump_cargo/index.ts:221-230](), [deployment/supabase/functions/ship_purchase/index.ts:68-103](), [deployment/supabase/functions/_shared/status.ts:15-22](), [deployment/supabase/functions/_shared/pg_queries.ts:30-34]()

---

## Status and Recovery

The `my_status` endpoint provides a comprehensive snapshot of a player's resources. It also includes logic to recover ships "stuck" in hyperspace if they are past their ETA [deployment/supabase/functions/my_status/index.ts:128-143]().

**Stuck Recovery Logic:**
- Threshold: 20 seconds past ETA [deployment/supabase/functions/my_status/index.ts:39-39]().
- Action: Calls `pgFinishHyperspace` and `pgMarkSectorVisited` to force arrival at the destination [deployment/supabase/functions/my_status/index.ts:147-162]().

**Sources:** [deployment/supabase/functions/my_status/index.ts:1-220]()

---

# Page: Salvage System

# Salvage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/functions/_shared/combat_engine.ts](deployment/supabase/functions/_shared/combat_engine.ts)
- [deployment/supabase/functions/_shared/combat_events.ts](deployment/supabase/functions/_shared/combat_events.ts)
- [deployment/supabase/functions/_shared/combat_finalization.ts](deployment/supabase/functions/_shared/combat_finalization.ts)
- [deployment/supabase/functions/_shared/combat_resolution.ts](deployment/supabase/functions/_shared/combat_resolution.ts)
- [deployment/supabase/functions/_shared/combat_state.ts](deployment/supabase/functions/_shared/combat_state.ts)
- [deployment/supabase/functions/_shared/combat_types.ts](deployment/supabase/functions/_shared/combat_types.ts)
- [deployment/supabase/functions/bank_transfer/index.ts](deployment/supabase/functions/bank_transfer/index.ts)
- [deployment/supabase/functions/combat_action/index.ts](deployment/supabase/functions/combat_action/index.ts)
- [deployment/supabase/functions/dump_cargo/index.ts](deployment/supabase/functions/dump_cargo/index.ts)
- [deployment/supabase/functions/tests/combat_test.ts](deployment/supabase/functions/tests/combat_test.ts)
- [deployment/supabase/functions/tests/corporation_test.ts](deployment/supabase/functions/tests/corporation_test.ts)
- [deployment/supabase/functions/tests/megaport_services_test.ts](deployment/supabase/functions/tests/megaport_services_test.ts)
- [deployment/supabase/functions/tests/messaging_test.ts](deployment/supabase/functions/tests/messaging_test.ts)
- [deployment/supabase/functions/tests/movement_test.ts](deployment/supabase/functions/tests/movement_test.ts)
- [deployment/supabase/functions/tests/salvage_economy_test.ts](deployment/supabase/functions/tests/salvage_economy_test.ts)
- [deployment/supabase/functions/tests/task_lifecycle_test.ts](deployment/supabase/functions/tests/task_lifecycle_test.ts)
- [deployment/supabase/functions/tests/trade_test.ts](deployment/supabase/functions/tests/trade_test.ts)
- [deployment/supabase/functions/transfer_credits/index.ts](deployment/supabase/functions/transfer_credits/index.ts)

</details>



## Overview

The Salvage System manages ephemeral resources—abandoned cargo, credits, and scrap—generated from ship destruction (combat) or voluntary cargo dumps. Salvage objects are stored as a JSONB array within a sector's state in the `sector_contents` table. This system facilitates a scavenging economy where tactical decisions, such as dumping cargo to gain speed or looting combat wreckage, create dynamic gameplay opportunities.

**Sources:** [deployment/supabase/functions/dump_cargo/index.ts:39-40](), [deployment/supabase/functions/_shared/combat_finalization.ts:10-13]()

---

## Salvage Creation

Salvage is created through two primary pathways: the finalization of a combat encounter and manual dumping by a player.

### Combat Salvage
When a ship is destroyed during combat, the resolution logic calculates a salvage payload.
- **Cargo and Credits**: All commodities (Quantum Foam, Retro Organics, Neuro Symbolics) and credits held by the destroyed ship are captured [deployment/supabase/functions/_shared/combat_finalization.ts:26-35]().
- **Mid-Combat Capture**: For ships destroyed before the encounter ends, salvage is held in a `pending_salvage_entries` array on the `CombatEncounterState` [deployment/supabase/functions/_shared/combat_types.ts:115-120](). This prevents bystanders from looting wreckage while combat is still active.
- **Finalization**: Upon combat termination, `finalizeCombat` drains these pending entries into the `sector_contents.salvage` column [deployment/supabase/functions/_shared/combat_finalization.ts:77-80]().

### Voluntary Cargo Dump
Players can discard cargo using the `dump_cargo` endpoint.
- **Validation**: The ship must not be in hyperspace [deployment/supabase/functions/dump_cargo/index.ts:231-236]().
- **Atomic Transfer**: The system uses a Postgres transaction via `acquirePgClient` to decrement ship cargo and increment sector salvage simultaneously [deployment/supabase/functions/dump_cargo/index.ts:26-27]().
- **Commodity Mapping**: Only valid commodities (`quantum_foam`, `retro_organics`, `neuro_symbolics`) can be dumped [deployment/supabase/functions/dump_cargo/index.ts:42-46]().

**Sources:** [deployment/supabase/functions/_shared/combat_finalization.ts:83-97](), [deployment/supabase/functions/dump_cargo/index.ts:211-230]()

---

## Salvage Collection

### Collection Logic (`salvage_collect`)
The `salvage_collect` Edge Function handles the transfer of salvage from a sector to a ship.

1. **Authorization**: Validates the character and ensures the actor has permission to control the ship via `ensureActorAuthorization` [deployment/supabase/functions/salvage_collect/index.ts:180-188]().
2. **Restriction**: Escape pods are prohibited from collecting salvage [deployment/supabase/functions/salvage_collect/index.ts:191-197]().
3. **Atomic Claim**: The function identifies the target `salvage_id` in the `sector_contents` JSONB array. It marks the entry as `claimed` to prevent race conditions [deployment/supabase/functions/salvage_collect/index.ts:226-253]().
4. **Capacity Handling**: It calculates available space using the ship's `cargo_holds` definition. If the ship is partially full, it collects as much as possible, leaving the remainder in the sector [deployment/supabase/functions/salvage_collect/index.ts:260-280]().

### Data Flow: Collection Process

```mermaid
sequenceDiagram
    participant Client
    participant EF as "salvage_collect<br/>(Edge Function)"
    participant DB_SC as "sector_contents<br/>(Table)"
    participant DB_SI as "ship_instances<br/>(Table)"
    participant Events as "Event System"

    Client->>EF: POST /salvage_collect {salvage_id}
    EF->>DB_SC: SELECT salvage FROM sector_contents WHERE sector_id
    Note over EF: Filter expired entries<br/>Check if salvage_id is claimed
    EF->>DB_SI: SELECT current_cargo, cargo_holds FROM ship_instances
    Note over EF: Calculate capacity (qf, ro, ns)
    EF->>DB_SI: UPDATE credits, cargo columns
    EF->>DB_SC: UPDATE salvage (remove or update remaining)
    EF->>Events: emitCharacterEvent("salvage.collected")
    EF->>Events: emitSectorEnvelope("sector.update")
    EF-->>Client: 200 OK {success: true}
```

**Sources:** [deployment/supabase/functions/salvage_collect/index.ts:160-280](), [deployment/supabase/functions/salvage_collect/index.ts:49-53]()

---

## Persistence and Expiry

### Storage
Salvage is stored as a JSONB array in the `sector_contents` table. This structure allows sectors to hold multiple wreckage sites or cargo dumps simultaneously without requiring a dedicated table for every item.

### Expiry and Cleanup
Salvage is ephemeral to prevent database bloat and encourage active gameplay.
- **TTL**: Every container has an `expires_at` timestamp, typically set to 15 minutes after creation.
- **Lazy Filtering**: When a sector is queried (e.g., via `buildSectorSnapshot`), the system filters out expired salvage from the returned payload [deployment/supabase/functions/_shared/map.ts:602-607]().
- **Active Cleanup**: During `salvage_collect` or `dump_cargo`, the logic explicitly removes expired items from the `sector_contents` row before saving [deployment/supabase/functions/salvage_collect/index.ts:226-232]().

**Sources:** [deployment/supabase/functions/_shared/combat_types.ts:115-120](), [deployment/supabase/functions/dump_cargo/index.ts:39-40]()

---

## Technical Entities and Implementation

### Key Functions and Entities
| Entity | File Path | Role |
| :--- | :--- | :--- |
| `handleSalvageCollect` | [deployment/supabase/functions/salvage_collect/index.ts:160]() | Orchestrates collection, capacity checks, and DB updates. |
| `handleDumpCargo` | [deployment/supabase/functions/dump_cargo/index.ts:211]() | Validates cargo and creates new salvage entries via PG client. |
| `captureSalvageForDefeatedShip` | [deployment/supabase/functions/_shared/combat_finalization.ts:158]() | Extracts cargo/credits from a destroyed ship into the combat state. |
| `buildSalvageEntry` | [deployment/supabase/functions/_shared/salvage.ts:11]() | Utility to construct the standard salvage JSON object. |
| `appendSalvageEntry` | [deployment/supabase/functions/_shared/salvage.ts:20]() | Appends a new entry to the sector's JSONB array. |

### System Mapping (Natural Language to Code)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Loot Wreckage'"]
        B["'Jettison Cargo'"]
        C["'Salvage Disappears'"]
    end

    subgraph "Code Entity Space"
        A1["salvage_collect/index.ts"]
        B1["dump_cargo/index.ts"]
        C1["_shared/map.ts (filtering)"]
        D1["sector_contents.salvage (JSONB)"]
        E1["combat_finalization.ts"]
    end

    A --> A1
    B --> B1
    C --> C1
    A1 --> D1
    B1 --> D1
    E1 --> D1
```

**Sources:** [deployment/supabase/functions/salvage_collect/index.ts:1-20](), [deployment/supabase/functions/dump_cargo/index.ts:1-20](), [deployment/supabase/functions/_shared/combat_finalization.ts:1-25]()

---

## Privacy and Visibility

- **Visibility**: Salvage is visible to any character in the same sector. It is included in `sector.update` and `movement.complete` event payloads.
- **Combat Attribution**: While the salvage source (ship name/type) is visible for combat wreckage, voluntary dumps do not expose the identity of the dumper to other players; only the resulting container appears.
- **Sector Snapshots**: Salvage is not part of "long-term" map knowledge. If a player leaves a sector and returns, they only see salvage currently present in the `sector_contents` table, not what was there previously [deployment/supabase/functions/_shared/visibility.ts:34-37]().

**Sources:** [deployment/supabase/functions/salvage_collect/index.ts:10-15](), [deployment/supabase/functions/dump_cargo/index.ts:10-15]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [client/app/package.json](client/app/package.json)
- [client/package.json](client/package.json)
- [client/pnpm-lock.yaml](client/pnpm-lock.yaml)
- [client/starfield/package.json](client/starfield/package.json)
- [deployment/supabase/functions/_shared/version.ts](deployment/supabase/functions/_shared/version.ts)
- [deployment/supabase/functions/ship_sell/index.ts](deployment/supabase/functions/ship_sell/index.ts)
- [deployment/supabase/functions/test_reset/fixtures/universe_structure.json](deployment/supabase/functions/test_reset/fixtures/universe_structure.json)
- [deployment/supabase/functions/test_reset/index.ts](deployment/supabase/functions/test_reset/index.ts)
- [deployment/supabase/functions/tests/combat_destruction_test.ts](deployment/supabase/functions/tests/combat_destruction_test.ts)
- [deployment/supabase/functions/tests/combat_tick_test.ts](deployment/supabase/functions/tests/combat_tick_test.ts)
- [deployment/supabase/functions/tests/helpers.ts](deployment/supabase/functions/tests/helpers.ts)
- [deployment/supabase/functions/tests/map_knowledge_coverage_test.ts](deployment/supabase/functions/tests/map_knowledge_coverage_test.ts)
- [deployment/supabase/functions/tests/query_endpoints_test.ts](deployment/supabase/functions/tests/query_endpoints_test.ts)
- [deployment/supabase/functions/tests/ship_test.ts](deployment/supabase/functions/tests/ship_test.ts)
- [src/gradientbang/__init__.py](src/gradientbang/__init__.py)

</details>



This page covers the development environment, build system, testing infrastructure, component development workflow, and deployment pipelines for Gradient Bang. It provides practical guidance for setting up a local development environment, running tests, building the application, and deploying to production.

**Related Pages:**
- For installation prerequisites and initial setup, see [Installation & Prerequisites](#2.1)
- For running individual components locally, see [Running the Backend](#2.2), [Running the Frontend](#2.3), and [Running the AI Bots](#2.4)
- For production deployment details, see [Deployment](#8.5)

## Development Environment Architecture

The Gradient Bang codebase is organized as a hybrid monorepo with two distinct package management systems: **pnpm workspaces** for the TypeScript/React client and **uv** for the Python backend and AI agents.

**Development Environment Components**

```mermaid
graph TB
    subgraph "Client Development"
        PNPM["pnpm Workspaces<br/>client/package.json"]
        AppPkg["@gradient-bang/app<br/>client/app/"]
        StarfieldPkg["@gradient-bang/starfield<br/>client/starfield/"]
        Vite["Vite Dev Server<br/>:5173"]
        Ladle["Ladle Storybook<br/>:61000"]
    end
    
    subgraph "Backend Development"
        UV["uv Package Manager<br/>pyproject.toml"]
        GameServer["Supabase Edge Functions<br/>deployment/supabase/functions/"]
        BotServer["Pipecat Bot Server<br/>src/gradientbang/pipecat_server/"]
        Scripts["CLI Scripts<br/>universe-bang, npc-run"]
    end
    
    subgraph "Database Development"
        SupabaseLocal["Supabase Local Stack<br/>Docker"]
        PostgreSQL["PostgreSQL Database<br/>:5432"]
        EdgeFunctions["Edge Functions Server<br/>:54321"]
        Studio["Supabase Studio<br/>:54323"]
    end
    
    subgraph "Build Tools"
        Turbo["Turbo Task Runner<br/>client/turbo.json"]
        TypeScript["TypeScript Compiler<br/>tsc --noEmit"]
        ESLint["ESLint + Prettier"]
        Pytest["pytest Test Suite<br/>tests/"]
    end
    
    PNPM -->|manages| AppPkg
    PNPM -->|manages| StarfieldPkg
    AppPkg -->|runs| Vite
    AppPkg -->|runs| Ladle
    
    UV -->|installs| BotServer
    UV -->|installs| Scripts
    
    SupabaseLocal -->|runs| PostgreSQL
    SupabaseLocal -->|runs| EdgeFunctions
    SupabaseLocal -->|runs| Studio
    
    Turbo -->|orchestrates| Vite
    Turbo -->|orchestrates| TypeScript
    Turbo -->|orchestrates| ESLint
    
    UV -->|runs| Pytest
```

**Sources:** [client/package.json:6-14](), [client/app/package.json:1-9](), [client/starfield/package.json:1-19]()

## Monorepo Structure

The repository is divided into two distinct package ecosystems that share a common root but use different package managers and build systems. For details, see [Monorepo Structure](#8.1).

### Directory Layout

| Path | Purpose | Package Manager | Build Tool |
|------|---------|----------------|------------|
| `client/` | React web application monorepo | pnpm | Vite |
| `client/app/` | Main web client package | pnpm | Vite + React |
| `client/starfield/` | 3D starfield background package | pnpm | Vite + Three.js |
| `deployment/` | Deployment configurations | - | Docker, Supabase CLI |
| `deployment/supabase/functions/` | Deno-based Edge Functions | - | Deno |
| `src/gradientbang/` | Python package root | uv | Python setuptools |

### Workspace Configuration

The client workspace uses `pnpm` to manage internal dependencies, such as the `@gradient-bang/app` depending on the `@gradient-bang/starfield` package [client/app/package.json:15-15](). Task orchestration across these packages is handled by `Turbo` [client/package.json:39-39]().

**Sources:** [client/package.json:1-42](), [client/app/package.json:1-15](), [client/starfield/package.json:1-10]()

## Build System

The build system orchestrates compilation and bundling for both client and server components. For details, see [Build System](#8.2).

### Client Build Pipeline

The client uses Vite for bundling and TypeScript for type safety. The main application entry point is built using `tsc --noEmit && vite build` [client/app/package.json:9-9](). The starfield package follows a similar pattern, generating type definitions and bundled ESM output [client/starfield/package.json:18-21]().

**Build Commands:**

| Command | Action |
|---------|--------|
| `pnpm run build` | Production build for the client packages [client/package.json:19-19]() |
| `pnpm run dev` | Local development server for the app [client/package.json:14-14]() |
| `pnpm run lint` | Linting via ESLint across the workspace [client/package.json:23-23]() |

**Sources:** [client/app/package.json:7-13](), [client/starfield/package.json:18-24](), [client/package.json:12-27]()

## Testing Infrastructure

Gradient Bang utilizes a robust integration testing suite designed to run against isolated Supabase instances. For details, see [Testing Infrastructure](#8.3).

### Integration Test Suite

The backend integration tests are written in TypeScript/Deno and reside within the Supabase functions directory [deployment/supabase/functions/tests/ship_test.ts:1-18](). These tests utilize a `test_reset` function to establish a clean state using fixtures for characters, universe structure, and sector contents [deployment/supabase/functions/test_reset/index.ts:4-6]().

**Test Utilities:**

The `helpers.ts` file provides a specialized `apiOk` wrapper that asserts successful responses from the Edge Functions [deployment/supabase/functions/tests/helpers.ts:104-116](). It also includes logic for polling the `events_since` endpoint to verify that the correct game events were emitted following an action [deployment/supabase/functions/tests/helpers.ts:153-177]().

**Sources:** [deployment/supabase/functions/tests/helpers.ts:1-220](), [deployment/supabase/functions/test_reset/index.ts:1-163](), [deployment/supabase/functions/tests/ship_test.ts:1-213]()

## Component Development (Ladle)

Ladle is used for component isolation and storybook-style development. It allows for testing UI components with mock data and interactive controls. For details, see [Component Development (Ladle)](#8.4).

**Starting Ladle:**
```bash
cd client/
pnpm run dev:stories
```
This command triggers `turbo run stories` which launches the Ladle serve process [client/package.json:16-16](), [client/app/package.json:10-10]().

**Sources:** [client/app/package.json:10-10](), [client/package.json:16-16]()

## Deployment

The project is deployed across Supabase (backend), Vercel/Static hosting (client), and Pipecat Cloud (AI bots). For details, see [Deployment](#8.5).

**Version Management:**
Releases are coordinated by updating the version in `deployment/supabase/functions/_shared/version.ts` [deployment/supabase/functions/_shared/version.ts:1-1]() and using the `pnpm version` scripts to bump package manifests [client/package.json:24-26]().

**Sources:** [deployment/supabase/functions/_shared/version.ts:1-1](), [client/package.json:24-26](), [CHANGELOG.md:1-62]()

## Claude Code Skills

Custom slash commands are defined in `.claude/skills/` to automate common development workflows. For details, see [Claude Code Skills](#8.6).

| Command | Action |
|---------|--------|
| `/release` | Bumps versions, updates CHANGELOG.md, and tags the release [.claude/skills/release/SKILL.md:3-3]() |
| `/init` | Setup environment and dependencies |
| `/deploy` | Triggers deployment pipelines [.claude/skills/release/SKILL.md:80-81]() |

**Sources:** [.claude/skills/release/SKILL.md:1-86]()

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/README.md](client/README.md)
- [client/app/env.example](client/app/env.example)
- [client/app/package.json](client/app/package.json)
- [client/app/src/components/primitives/DropdownMenu.tsx](client/app/src/components/primitives/DropdownMenu.tsx)
- [client/app/src/components/views/ViewContainer.tsx](client/app/src/components/views/ViewContainer.tsx)
- [client/app/src/main.tsx](client/app/src/main.tsx)
- [client/app/vite.config.ts](client/app/vite.config.ts)
- [client/package.json](client/package.json)
- [client/pnpm-lock.yaml](client/pnpm-lock.yaml)
- [client/starfield/package.json](client/starfield/package.json)

</details>



## Purpose and Scope

This document describes the organization of the Gradient Bang monorepo, covering the workspace configuration for the client-side packages, Python project structure for the backend and AI agents, and task orchestration tooling. For information about the build system and compilation details, see [Build System](#8.2). For deployment procedures, see [Deployment](#8.5).

---

## Overview

Gradient Bang uses a **hybrid monorepo structure** that separates client-side JavaScript/TypeScript packages from Python backend code while maintaining unified task orchestration. The client uses **pnpm workspaces** for package management, the backend uses **uv** for Python dependency management, and **Turbo** coordinates build tasks across the frontend ecosystem.

**High-Level Structure:**

```mermaid
graph TB
    subgraph Root["Repository Root"]
        subgraph Client["client/ (pnpm workspace)"]
            App["@gradient-bang/app<br/>Main React application"]
            Starfield["@gradient-bang/starfield<br/>Three.js package"]
        end
        
        subgraph Python["Python (uv project)"]
            Src["src/gradientbang/<br/>Python source"]
            PyProject["pyproject.toml<br/>Project config"]
            UVLock["uv.lock<br/>Dependency lock"]
        end
        
        subgraph Deploy["deployment/"]
            DockerBot["Dockerfile.bot"]
            PCCConfig["pcc-deploy.toml"]
            Supabase["supabase/<br/>Edge functions"]
        end
        
        RootPkg["client/package.json<br/>Workspace root"]
        Turbo["turbo.json<br/>Task orchestrator"]
    end
    
    RootPkg -->|manages| App
    RootPkg -->|manages| Starfield
    App -->|depends on| Starfield
    
    PyProject -->|defines| Src
    
    Turbo -.->|orchestrates| Client
    
    DockerBot -->|packages| Src
    PCCConfig -->|deploys| DockerBot
```

**Sources:** [client/package.json:1-40](), [client/README.md:5-11]()

---

## Client Workspace (pnpm)

The client uses **pnpm workspaces** to manage two related packages as a cohesive unit. Workspace configuration is defined in the root `client/package.json`.

### Workspace Configuration

```mermaid
graph LR
    subgraph Workspace["@gradient-bang/workspace"]
        Root["client/package.json<br/>(root)"]
        
        subgraph Packages["Packages"]
            App["client/app/<br/>@gradient-bang/app"]
            Star["client/starfield/<br/>@gradient-bang/starfield"]
        end
        
        Lock["client/pnpm-lock.yaml<br/>Unified lockfile"]
    end
    
    Root -->|defines workspace| Packages
    App -->|"workspace:*"| Star
    Packages -.->|lockfile| Lock
```

**Sources:** [client/package.json:1-6](), [client/pnpm-lock.yaml:1-10](), [client/app/package.json:15-15]()

### Package Definitions

| Package | Path | Purpose | Key Dependencies |
|---------|------|---------|------------------|
| `@gradient-bang/app` | `client/app/` | Main React application, UI components, state management | React 19, Zustand, Vite, Pipecat client libraries |
| `@gradient-bang/starfield` | `client/starfield/` | Three.js-based 3D starfield background renderer | Three.js, React Three Fiber, PostProcessing |

**Workspace dependency syntax:**
- `@gradient-bang/app` depends on `@gradient-bang/starfield` using workspace protocol: `"@gradient-bang/starfield": "workspace:*"` [client/app/package.json:15-15]().
- The `starfield` package is bundled as an ES module and consumed as a local dependency [client/README.md:52-52]().

**Sources:** [client/app/package.json:1-56](), [client/starfield/package.json:1-41](), [client/README.md:40-58]()

### Root Package Scripts

The root `client/package.json` provides workspace-wide task aliases that delegate to Turbo:

| Script | Command | Description |
|--------|---------|-------------|
| `dev` | `turbo run dev --filter=@gradient-bang/app` | Start app development server |
| `dev:all` | `turbo run dev stories` | Start all dev servers and Ladle |
| `build` | `turbo run build` | Build all packages |
| `lint` | `turbo run lint` | Lint all packages |
| `bump:patch` | `pnpm version patch` (recursive) | Increment version across all packages |

**Sources:** [client/package.json:12-26]()

---

## Python Project (uv)

The backend uses **uv** as the Python package manager. The project is configured as a single package `gradient-bang` with multiple optional dependency groups.

### Script Entry Points

The `[project.scripts]` section defines CLI commands installed by uv:

```mermaid
graph LR
    subgraph CLI["CLI Commands"]
        GB["gb<br/>Main CLI"]
        Bot["bot<br/>Voice bot server"]
        NPCRun["npc-run<br/>Task agent runner"]
        UniverseBang["universe-bang<br/>Generate universe"]
        CharLookup["character-lookup<br/>ID search"]
    end
    
    GB -->|app| CLI_Module["gradientbang.cli:app"]
    Bot -->|main| PipecatMain["gradientbang.pipecat_server.__main__:main"]
    NPCRun -->|main| NPCRunMain["gradientbang.npc.run_npc:main"]
    UniverseBang -->|main| UniverseScript["gradientbang.scripts.universe_bang:main"]
```

**Sources:** [client/README.md:63-70]()

---

## Directory Layout

### Complete Repository Structure

```
gradient-bang/
├── client/                          # Frontend workspace
│   ├── package.json                 # Workspace root config
│   ├── pnpm-lock.yaml              # Unified dependency lockfile
│   ├── app/                        # Main React application
│   │   ├── src/                    # Components, stores, icons
│   │   │   ├── components/         # ViewContainer, HUD, etc.
│   │   │   ├── stores/             # Zustand state slices
│   │   │   └── main.tsx            # Entry point & transport init
│   │   └── package.json            # @gradient-bang/app
│   └── starfield/                  # Three.js background package
│       ├── src/                    # 3D rendering logic
│       └── package.json            # @gradient-bang/starfield
│
├── src/                            # Python source code
│   └── gradientbang/
│       ├── pipecat_server/         # AI voice bot & subagents
│       ├── npc/                    # Autonomous agent runner
│       └── scripts/                # Database loading & worldgen
│
├── deployment/                     # Deployment configs
│   ├── supabase/                   # Supabase configuration
│   │   └── functions/              # Edge function source (Deno)
│   └── Dockerfile.bot              # Bot container image
│
├── world-data/                     # Generated universe JSON
└── pyproject.toml                  # Python project config
```

**Key observations:**
- **Entry Point:** The React application entry point `client/app/src/main.tsx` handles transport initialization (SmallWebRTC or Daily) and environment configuration [client/app/src/main.tsx:95-143]().
- **Routing:** The `ViewContainer` component manages high-level application states: `preload`, `title`, and `game` [client/app/src/components/views/ViewContainer.tsx:20-29]().
- **PWA Support:** `vite-plugin-pwa` is configured in `client/app/vite.config.ts` for asset caching and offline capabilities [client/app/vite.config.ts:48-129]().

**Sources:** [client/README.md:5-11](), [client/README.md:89-107](), [client/app/src/main.tsx:1-143](), [client/app/src/components/views/ViewContainer.tsx:1-94]()

---

## Environment Configuration

The monorepo uses `.env` files and environment variables to route traffic between the client, Supabase edge functions, and the AI bot.

| Variable | Default | Purpose |
|----------|---------|---------|
| `VITE_SERVER_URL` | `http://localhost:54321/functions/v1` | Base URL for Supabase Edge Functions [client/app/src/main.tsx:67-68]() |
| `VITE_BOT_URL` | unset | Dev-only override to bypass Supabase shim and talk directly to local bot [client/app/src/main.tsx:54-57]() |
| `VITE_PIPECAT_TRANSPORT` | `smallwebrtc` | Selects between `SmallWebRTCTransport` and `DailyTransport` [client/app/src/main.tsx:42-43]() |

**Sources:** [client/app/src/main.tsx:40-75](), [client/app/env.example:1-8]()

---

## Common Development Workflows

### Starting Development Environment

```bash
# 1. Install dependencies
cd client && pnpm install

# 2. Configure environment
cp app/env.example app/.env

# 3. Start development servers
# This uses Turbo to run the app dev server
pnpm run dev
```

**Sources:** [client/README.md:18-28](), [client/package.json:14-14]()

### Component Development

The project uses **Ladle** as a component sandbox for isolated UI development.

```bash
# Start Ladle for component testing
pnpm run dev:stories
```

**Sources:** [client/package.json:16-16](), [client/README.md:74-83]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/README.md](client/README.md)
- [client/app/env.example](client/app/env.example)
- [client/app/package.json](client/app/package.json)
- [client/app/src/components/primitives/DropdownMenu.tsx](client/app/src/components/primitives/DropdownMenu.tsx)
- [client/app/src/components/views/ViewContainer.tsx](client/app/src/components/views/ViewContainer.tsx)
- [client/app/src/main.tsx](client/app/src/main.tsx)
- [client/app/vite.config.ts](client/app/vite.config.ts)
- [client/package.json](client/package.json)
- [client/pnpm-lock.yaml](client/pnpm-lock.yaml)
- [client/starfield/package.json](client/starfield/package.json)
- [client/starfield/src/Starfield.tsx](client/starfield/src/Starfield.tsx)
- [client/starfield/src/controllers/SceneController.tsx](client/starfield/src/controllers/SceneController.tsx)
- [client/starfield/src/main.tsx](client/starfield/src/main.tsx)
- [client/starfield/src/useCallbackStore.ts](client/starfield/src/useCallbackStore.ts)
- [client/starfield/src/useGameStore.ts](client/starfield/src/useGameStore.ts)

</details>



## Purpose and Scope

This document covers the build system for the Gradient Bang web client, including Vite configuration, TypeScript compilation, production builds, and asset optimization. The build system transforms TypeScript/React source code and 3D assets into optimized production bundles for browser deployment.

The project utilizes a monorepo structure where the main application (`app`) and the 3D engine (`starfield`) are managed as distinct packages with specific build requirements.

---

## Build Tool Architecture

The client uses **Vite 7.x** as its primary build tool, configured for both development and production environments [client/app/package.json:69](). Vite provides fast Hot Module Replacement (HMR) during development and uses Rollup for highly optimized production bundling.

### Build Pipeline Flow

The following diagram illustrates how source code transitions through different stages of the build process.

**Build Process Data Flow**
```mermaid
graph TB
    subgraph "Source Space"
        AppSrc["client/app/src/"]
        StarfieldSrc["client/starfield/src/"]
        PublicAssets["client/app/public/"]
    end
    
    subgraph "Compilation & Transformation"
        TSC["tsc (TypeScript Compiler)"]
        ViteDev["Vite Dev Server"]
        ViteBuild["Vite Production Builder"]
        Tailwind["@tailwindcss/vite"]
    end
    
    subgraph "Code Entities"
        TSConfig["tsconfig.json"]
        ViteConfig["vite.config.ts"]
        PackageJson["package.json"]
    end

    AppSrc --> TSC
    StarfieldSrc --> TSC
    TSC -.-> TSConfig
    
    AppSrc --> ViteDev
    AppSrc --> ViteBuild
    ViteBuild -.-> ViteConfig
    ViteBuild -.-> Tailwind
    
    ViteBuild --> Dist["client/app/dist/"]
    PublicAssets --> Dist
    
    StarfieldSrc --> StarfieldBuild["Starfield Build (Lib Mode)"]
    StarfieldBuild --> StarfieldDist["client/starfield/dist/"]
    StarfieldDist --> AppSrc
    
    style TSC fill:none
    style ViteDev fill:none
    style ViteBuild fill:none
```
**Sources:** [client/app/package.json:1-13](), [client/starfield/package.json:18-24](), [client/app/vite.config.ts:1-10]()

---

## Build Scripts and Task Orchestration

The monorepo uses **Turbo** to orchestrate build tasks across packages. This ensures that dependencies (like `@gradient-bang/starfield`) are built before the consumer (`@gradient-bang/app`).

### Root Workspace Scripts
Defined in the root `client/package.json`, these commands trigger pipeline execution:
- `build`: Runs `turbo run build` for all packages [client/package.json:19]().
- `dev`: Runs the development server for the main app [client/package.json:14]().
- `build:starfield`: Specifically builds the 3D library [client/package.json:21]().

### Package-Level Scripts

| Package | Command | Action |
| :--- | :--- | :--- |
| `@gradient-bang/app` | `tsc --noEmit && vite build` | Type-checks code then executes production bundling [client/app/package.json:9](). |
| `@gradient-bang/starfield` | `tsc -b && vite build` | Performs incremental TS build and library bundling [client/starfield/package.json:21](). |
| `@gradient-bang/app` | `vite --host` | Starts dev server accessible over local network [client/app/package.json:8](). |

**Sources:** [client/package.json:12-26](), [client/app/package.json:7-13](), [client/starfield/package.json:18-24]()

---

## Vite Configuration

The application's build behavior is defined in `client/app/vite.config.ts`. It includes specific optimizations for PWA support, asset caching, and dependency handling.

### Key Configuration Entities

| Function/Plugin | File Path | Role |
| :--- | :--- | :--- |
| `defineConfig` | [client/app/vite.config.ts:12]() | Main configuration wrapper. |
| `VitePWA` | [client/app/vite.config.ts:5]() | Configures Service Worker and Web App Manifest. |
| `tailwindcss` | [client/app/vite.config.ts:6]() | Integrates the Tailwind v4 build engine. |
| `visualizer` | [client/app/vite.config.ts:130]() | Generates `bundle-analysis.html` for size auditing. |
| `resolve.alias` | [client/app/vite.config.ts:147-159]() | Maps `@/` to the `src` directory for cleaner imports. |

### PWA and Asset Optimization
The `VitePWA` plugin is configured with a custom `workbox` strategy to balance update speed and offline capability:
- **Precache:** Only CSS and fonts (`.woff`, `.woff2`) are precached for near-instant installation [client/app/vite.config.ts:56]().
- **Runtime Caching:** JS, images, audio (`.wav`, `.mp3`), and video (`.mp4`) use a `CacheFirst` strategy with a 30-day expiration [client/app/vite.config.ts:66-99]().
- **Cache Busting:** Vite adds content hashes to filenames, making `CacheFirst` safe for long-term storage [client/app/vite.config.ts:64-65]().
- **Navigation Safety:** `navigateFallbackDenylist` ensures a normal refresh always fetches fresh HTML from the network to pick up new deploys [client/app/vite.config.ts:62]().

**Sources:** [client/app/vite.config.ts:12-142]()

---

## TypeScript Compilation

TypeScript is used for type safety but is decoupled from the actual bundling process for speed.

### Compilation Workflow
1. **Validation:** `tsc --noEmit` runs during the build script to ensure type correctness without generating `.js` files [client/app/package.json:9]().
2. **Transpilation:** Vite uses `esbuild` to strip types and convert TS to JS instantly during development.
3. **Library Types:** For the `starfield` package, `vite-plugin-dts` generates the actual `.d.ts` declaration files needed by the app [client/starfield/package.json:53]().

### Starfield Library Build
The `starfield` package is built as an ES module library [client/starfield/package.json:5-14](). It marks `react`, `react-dom`, and `leva` as peer dependencies to avoid bundling multiple versions of these heavy libraries [client/starfield/package.json:25-29]().

**Sources:** [client/app/package.json:9](), [client/starfield/package.json:5-54]()

---

## Performance and Environment Management

The build system handles environment-specific logic and safety checks.

### Environment Variable Safety
Vite includes a check to prevent leaking dev-only overrides into production. Specifically, `VITE_BOT_URL` is a dev-only override for routing Pipecat sessions to a local bot [client/app/vite.config.ts:15-26](). In production builds, `import.meta.env.DEV` is inlined to `false`, causing the bot URL logic in `main.tsx` to be dead-code eliminated [client/app/src/main.tsx:51-57]().

### Build-to-Runtime Configuration
The version from `package.json` is injected at build time via the `define` property [client/app/vite.config.ts:41-43]().

**Build-to-Runtime Version Flow**
```mermaid
graph LR
    subgraph "Build Entities"
        ViteConfig["vite.config.ts"]
        PkgJson["package.json version"]
    end

    subgraph "Runtime Code"
        MainTsx["client/app/src/main.tsx"]
        EnvVar["import.meta.env.VITE_APP_VERSION"]
    end

    PkgJson --> ViteConfig
    ViteConfig -->|define| EnvVar
    EnvVar -->|console.debug| MainTsx
```
**Sources:** [client/app/vite.config.ts:41-43](), [client/app/src/main.tsx:84-87]()

### Asset Processing
- **Preprocessor Directives:** `unplugin-preprocessor-directives` allows for conditional code inclusion based on environment variables [client/app/vite.config.ts:45]().
- **Bundle Analysis:** The `visualizer` plugin produces a report to identify large dependencies like `three` or `@pipecat-ai/client-js` [client/app/vite.config.ts:130-135]().
- **Dependency Optimization:** `@gradient-bang/starfield` is excluded from dependency optimization to ensure Vite watches the workspace package for changes during development [client/app/vite.config.ts:161-163]().

**Sources:** [client/app/vite.config.ts:12-172](), [client/app/src/main.tsx:1-185]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/newspaper/SKILL.md](.claude/skills/newspaper/SKILL.md)
- [.claude/skills/reset-world/SKILL.md](.claude/skills/reset-world/SKILL.md)
- [deployment/supabase/config.toml](deployment/supabase/config.toml)
- [deployment/supabase/functions/ship_sell/index.ts](deployment/supabase/functions/ship_sell/index.ts)
- [deployment/supabase/functions/test_reset/fixtures/universe_structure.json](deployment/supabase/functions/test_reset/fixtures/universe_structure.json)
- [deployment/supabase/functions/test_reset/index.ts](deployment/supabase/functions/test_reset/index.ts)
- [deployment/supabase/functions/tests/combat_destruction_test.ts](deployment/supabase/functions/tests/combat_destruction_test.ts)
- [deployment/supabase/functions/tests/combat_tick_test.ts](deployment/supabase/functions/tests/combat_tick_test.ts)
- [deployment/supabase/functions/tests/harness.ts](deployment/supabase/functions/tests/harness.ts)
- [deployment/supabase/functions/tests/helpers.ts](deployment/supabase/functions/tests/helpers.ts)
- [deployment/supabase/functions/tests/join_lifecycle_test.ts](deployment/supabase/functions/tests/join_lifecycle_test.ts)
- [deployment/supabase/functions/tests/map_knowledge_coverage_test.ts](deployment/supabase/functions/tests/map_knowledge_coverage_test.ts)
- [deployment/supabase/functions/tests/query_endpoints_test.ts](deployment/supabase/functions/tests/query_endpoints_test.ts)
- [deployment/supabase/functions/tests/run_tests.sh](deployment/supabase/functions/tests/run_tests.sh)
- [deployment/supabase/functions/tests/ship_test.ts](deployment/supabase/functions/tests/ship_test.ts)
- [scripts/reset-world.sh](scripts/reset-world.sh)
- [scripts/setup-production-combat-tick.sh](scripts/setup-production-combat-tick.sh)
- [scripts/supabase-reset-with-cron.sh](scripts/supabase-reset-with-cron.sh)
- [shell.nix](shell.nix)
- [src/gradientbang/newspaper/scripts/banner_image.py](src/gradientbang/newspaper/scripts/banner_image.py)
- [src/gradientbang/scripts/character_lookup.py](src/gradientbang/scripts/character_lookup.py)
- [src/gradientbang/scripts/load_universe_to_supabase.py](src/gradientbang/scripts/load_universe_to_supabase.py)
- [tests/conftest.py](tests/conftest.py)

</details>



This document describes the comprehensive integration test suite for Gradient Bang, including the Deno-based Supabase edge function tests, database reset mechanisms, event polling utilities, and async testing patterns. The infrastructure is designed to provide high code coverage for game logic, concurrency, and event-driven systems.

## Overview

The testing infrastructure consists of:

*   **Integrated Deno Test Suite**: A collection of TypeScript integration tests located in `deployment/supabase/functions/tests/` that run against an isolated Supabase instance. [deployment/supabase/functions/tests/run_tests.sh:1-10]()
*   **In-Process Server Startup**: The unified `server.ts` is started within the test process to enable `deno test --coverage` for all edge function code. [deployment/supabase/functions/tests/harness.ts:132-146]()
*   **Comprehensive Database Reset**: A multi-stage reset process using `TRUNCATE CASCADE` and a specialized `test_reset` edge function to re-seed universe fixtures and characters. [deployment/supabase/functions/tests/harness.ts:64-76]()
*   **Event Polling & Validation**: Utilities to poll the `events_since` endpoint and assert on event types, payloads, and recipients. [deployment/supabase/functions/tests/helpers.ts:153-177]()
*   **Character Setup System**: Automated character and ship creation based on legacy name-to-UUID derivation (v5 UUID). [deployment/supabase/functions/tests/helpers.ts:17-34]()

Sources: [deployment/supabase/functions/tests/run_tests.sh:1-10](), [deployment/supabase/functions/tests/harness.ts:1-168](), [deployment/supabase/functions/tests/helpers.ts:1-220]()

---

## Test Organization & Execution

### Isolated Test Environment
The `run_tests.sh` script creates a temporary, isolated Supabase project. It uses a unique `project_id` and non-conflicting ports (offset from the default 54321) to allow tests to run while a development instance is active. [deployment/supabase/functions/tests/run_tests.sh:30-41]()

**Diagram: Test Environment Bootstrapping**

```mermaid
graph TD
    "run_tests.sh" --> ["mktemp -d"]
    ["mktemp -d"] --> "TEST_WORKDIR"
    "TEST_WORKDIR" --> ["sed config.toml"]
    ["sed config.toml"] --> ["supabase start --workdir"]
    ["supabase start --workdir"] --> ["Apply Migrations"]
    ["Apply Migrations"] --> ["Extract Credentials"]
    ["Extract Credentials"] --> ["deno test --coverage"]
    ["deno test --coverage"] --> ["cleanup() trap"]
```
Sources: [deployment/supabase/functions/tests/run_tests.sh:12-60]()

### Test Categories
Tests are organized by functional area within the `tests/` directory:

| Test File | Focus Area | Key Entities Tested |
| :--- | :--- | :--- |
| `join_lifecycle_test.ts` | Connection & Initial State | `join`, `status.snapshot`, `map.local` |
| `query_endpoints_test.ts` | Read-only APIs | `list_user_ships`, `local_map_region`, `plot_course` |
| `combat_tick_test.ts` | Turn-based Resolution | `combat_tick`, `combat.round_resolved`, `combat.ended` |
| `ship_test.ts` | Ship Management | `ship_purchase`, `ship_rename`, `ship_definitions` |
| `combat_destruction_test.ts` | Finalization | `ship_instances`, `salvage`, `combat_finalization.ts` |

Sources: [deployment/supabase/functions/tests/join_lifecycle_test.ts:1-14](), [deployment/supabase/functions/tests/query_endpoints_test.ts:1-11](), [deployment/supabase/functions/tests/combat_tick_test.ts:1-13](), [deployment/supabase/functions/tests/ship_test.ts:1-18]()

---

## Database Reset & Seeding

The infrastructure ensures a clean state for every test group using a two-tier reset strategy.

### Tier 1: Direct SQL Truncate
The `harness.ts` utility connects directly to Postgres to truncate dynamic tables. It uses `RESTART IDENTITY CASCADE` to handle foreign key dependencies and clear sequences. [deployment/supabase/functions/tests/harness.ts:15-41]()

### Tier 2: `test_reset` Edge Function
After truncation, the `resetDatabase` helper calls the `/test_reset` edge function. This function:
1.  **Seeds Reference Data**: Re-inserts universe structure, ports, and sector contents from JSON fixtures. [deployment/supabase/functions/test_reset/index.ts:4-6]()
2.  **Derives IDs**: Converts string names (e.g., "test_p1") into deterministic UUIDs using the `LEGACY_NAMESPACE` (`5a53c4f5-8f16-4be6-8d3d-2620f4c41b3b`). [deployment/supabase/functions/test_reset/index.ts:30-32]()
3.  **Creates Entities**: Inserts `characters` and `ship_instances` with default test stats (1000 credits, 300 fighters, etc.). [deployment/supabase/functions/test_reset/index.ts:55-70]()
4.  **Pins Sectors**: Places characters in specific sectors (e.g., sector 0 for movement tests, sector 3 for combat) based on their name prefix. [deployment/supabase/functions/test_reset/index.ts:71-166]()

Sources: [deployment/supabase/functions/tests/harness.ts:64-115](), [deployment/supabase/functions/test_reset/index.ts:1-166]()

---

## Event Listener & Polling

Because the backend is asynchronous and event-driven, tests do not rely solely on HTTP responses. They use an `EventListener` pattern implemented via polling.

**Diagram: Natural Language Space to Code Entity Space (Events)**

```mermaid
graph LR
    subgraph "Natural Language (Test Intent)"
        "Wait for Ship to Move" --> "Poll for Events"
        "Poll for Events" --> "Verify Arrival"
    end

    subgraph "Code Entity Space"
        "Poll for Events" -- calls --> "apiOk('events_since')"
        "apiOk('events_since')" -- uses --> "characterIdFor(name)"
        "events_since" -- returns --> "EventRow[]"
        "EventRow[]" -- filter --> "eventsOfType(charId, 'movement.complete')"
    end
```
Sources: [deployment/supabase/functions/tests/helpers.ts:153-204](), [deployment/supabase/functions/tests/join_lifecycle_test.ts:92-100]()

### Key Helper Functions
*   `getEventCursor(characterId)`: Gets the latest event ID without fetching data, used to establish a baseline before an action. [deployment/supabase/functions/tests/helpers.ts:183-189]()
*   `eventsSince(characterId, sinceEventId)`: Fetches all events visible to the character since the cursor. [deployment/supabase/functions/tests/helpers.ts:160-177]()
*   `eventsOfType(characterId, eventType, sinceEventId)`: A convenience wrapper to find specific events (e.g., `status.snapshot`) in the stream. [deployment/supabase/functions/tests/helpers.ts:195-203]()

---

## World Management Scripts

For non-automated testing and development, several scripts manage the global database state.

### `reset-world.sh`
This script is used to wipe and recreate the entire game universe. It truncates game tables while preserving `auth.users` and `app_runtime_config`. [scripts/reset-world.sh:7-9]() It supports both local Docker environments and cloud Supabase instances. [scripts/reset-world.sh:79-81]()

### `setup-production-combat-tick.sh`
This script upserts the necessary configuration into `app_runtime_config` to allow the combat cron job to authenticate with the edge functions. [scripts/setup-production-combat-tick.sh:7-12]() It includes strict production guards requiring interactive confirmation. [scripts/setup-production-combat-tick.sh:140-158]()

Sources: [scripts/reset-world.sh:1-123](), [scripts/setup-production-combat-tick.sh:1-197]()

---

## Concurrency & Async Test Patterns

Tests utilize Deno's `t.step` for hierarchical organization and handle async behavior through polling loops and explicit delays.

### Combat Tick Simulation
Testing the `combat_tick` requires manipulating time. The `expireCombatDeadline` helper directly updates the `expires_at` column in the `combat_encounters` table via SQL to simulate a timeout, allowing the `combat_tick` endpoint to process the round. [deployment/supabase/functions/tests/combat_tick_test.ts:130-131]()

### Code Coverage Integration
By using `startServerInProcess()`, the test runner imports `server.ts` directly. This allows the Deno runtime to track which lines of code in `_shared/` (like `combat_engine.ts` or `visibility.ts`) are executed during integration tests. [deployment/supabase/functions/tests/harness.ts:147-168]()

**Diagram: Code Coverage Data Flow**

```mermaid
graph TD
    ["deno test --coverage"] --> "Test Process"
    "Test Process" -- "import" --> "server.ts"
    "server.ts" -- "import" --> ["_shared/combat_engine.ts"]
    "Test Process" -- "POST /combat_tick" --> "server.ts"
    "server.ts" -- "executes" --> ["_shared/combat_engine.ts"]
    ["_shared/combat_engine.ts"] -- "V8 Profiler" --> "Coverage Dir"
    "Coverage Dir" -- "deno coverage" --> ["Summary Report"]
```
Sources: [deployment/supabase/functions/tests/run_tests.sh:160-193](), [deployment/supabase/functions/tests/harness.ts:132-154]()

### Summary of Testing Tools

| Tool | Purpose | Source Reference |
| :--- | :--- | :--- |
| `postgres` Client | Direct DB manipulation for setup/assertions | [deployment/supabase/functions/tests/helpers.ts:8-13]() |
| `v5 UUID` | Deriving deterministic IDs for test characters | [deployment/supabase/functions/tests/helpers.ts:19-34]() |
| `fetch` | Calling edge function endpoints | [deployment/supabase/functions/tests/helpers.ts:47-63]() |
| `deno coverage` | Generating V8 coverage reports | [deployment/supabase/functions/tests/run_tests.sh:185-193]() |

Sources: [deployment/supabase/functions/tests/helpers.ts:1-220](), [deployment/supabase/functions/tests/run_tests.sh:1-196]()

---

# Page: Component Development (Ladle)

# Component Development (Ladle)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/.ladle/LevaControls.tsx](client/app/.ladle/LevaControls.tsx)
- [client/app/.ladle/combat/useCombatControls.tsx](client/app/.ladle/combat/useCombatControls.tsx)
- [client/app/.ladle/components.tsx](client/app/.ladle/components.tsx)
- [client/app/src/components/MapZoomControls.tsx](client/app/src/components/MapZoomControls.tsx)
- [client/app/src/components/SectorMap.tsx](client/app/src/components/SectorMap.tsx)
- [client/app/src/components/panels/BigMapPanel.tsx](client/app/src/components/panels/BigMapPanel.tsx)
- [client/app/src/components/panels/CombatActionPanel.tsx](client/app/src/components/panels/CombatActionPanel.tsx)
- [client/app/src/components/panels/CombatAsidePanel.tsx](client/app/src/components/panels/CombatAsidePanel.tsx)
- [client/app/src/components/panels/MiniMapPanel.tsx](client/app/src/components/panels/MiniMapPanel.tsx)
- [client/app/src/components/panels/PlayerShipPanel.tsx](client/app/src/components/panels/PlayerShipPanel.tsx)
- [client/app/src/components/panels/RHSPanelContainer.tsx](client/app/src/components/panels/RHSPanelContainer.tsx)
- [client/app/src/components/panels/RHSPanelNav.tsx](client/app/src/components/panels/RHSPanelNav.tsx)
- [client/app/src/components/screens/CombatResultsScreen.tsx](client/app/src/components/screens/CombatResultsScreen.tsx)
- [client/app/src/components/screens/ScreenContainer.tsx](client/app/src/components/screens/ScreenContainer.tsx)
- [client/app/src/components/views/Game.tsx](client/app/src/components/views/Game.tsx)
- [client/app/src/css/index.css](client/app/src/css/index.css)
- [client/app/src/fx/map/SectorMapFX.tsx](client/app/src/fx/map/SectorMapFX.tsx)
- [client/app/src/mocks/combat.mock.ts](client/app/src/mocks/combat.mock.ts)
- [client/app/src/stores/combatSlice.ts](client/app/src/stores/combatSlice.ts)
- [client/app/src/stores/mapSlice.ts](client/app/src/stores/mapSlice.ts)
- [client/app/src/stores/uiSlice.ts](client/app/src/stores/uiSlice.ts)
- [client/app/src/stories/combat.stories.tsx](client/app/src/stories/combat.stories.tsx)
- [client/app/src/stories/game.stories.tsx](client/app/src/stories/game.stories.tsx)
- [client/app/src/stories/map.stories.tsx](client/app/src/stories/map.stories.tsx)
- [client/app/src/types/constants.ts](client/app/src/types/constants.ts)
- [client/app/src/utils/combat.ts](client/app/src/utils/combat.ts)
- [client/app/src/utils/map.ts](client/app/src/utils/map.ts)
- [client/app/src/utils/tailwind.ts](client/app/src/utils/tailwind.ts)

</details>



This document describes the component development workflow using Ladle, a fast and lightweight storybook alternative for React components. Ladle provides isolated component testing with hot reload, interactive controls, and integration with the game's providers and stores.

For information about the overall build system and monorepo structure, see [Build System (8.2)](). For testing infrastructure including integration tests, see [Testing Infrastructure (8.3)]().

---

## Overview

Ladle serves as the primary tool for developing and testing React components in isolation. The configuration provides automatic integration with game state stores, Pipecat client, and development utilities without requiring component authors to manually set up context providers.

**Key Features:**
- **Component Isolation:** Stories are isolated from the main app entry point but retain access to global styles and themes defined in `client/app/src/css/index.css` [[client/app/src/css/index.css:1-75]]().
- **Interactive Controls:** Integration with `leva` via `LevaControls` allows real-time manipulation of game state, such as mocking ship destruction or combat sessions [[client/app/.ladle/LevaControls.tsx:33-178]]().
- **Mock Data Generation:** Extensive use of `@faker-js/faker` and pre-defined mock objects like `SECTOR_FULL_MOCK` or `PLAYER_FULL_MOCK` [[client/app/.ladle/LevaControls.tsx:20-31]]().
- **Metadata-Driven Configuration:** Stories can toggle developer tools, microphone access, and audio output via the `Story.meta` object [[client/app/src/stories/map.stories.tsx:14-20]]().

**Location:** The `client/app/.ladle/` directory contains all Ladle configuration and global control components.

---

## Configuration Architecture

Ladle initializes the environment by wrapping stories in a global provider that manages the `PipecatClient` and the game's Zustand stores.

**Ladle Initialization and Data Flow**

```mermaid
graph TB
    subgraph "Ladle Environment"
        LadleConfig[".ladle/config.mjs"]
        GlobalProvider[".ladle/components.tsx: GlobalProvider"]
        LevaControls[".ladle/LevaControls.tsx"]
    end
    
    subgraph "Game Entity Space"
        useGameStore["stores/game.ts"]
        PipecatClient["@pipecat-ai/client-js"]
    end
    
    subgraph "Component Space"
        SectorMap["components/SectorMap.tsx"]
        MiniMapPanel["components/panels/MiniMapPanel.tsx"]
        BigMapPanel["components/panels/BigMapPanel.tsx"]
    end

    LadleConfig --> GlobalProvider
    GlobalProvider --> PipecatClient
    GlobalProvider --> useGameStore
    GlobalProvider --> LevaControls
    
    LevaControls -- "dispatchAction()" --> useGameStore
    LevaControls -- "setSector()" --> useGameStore
    
    useGameStore -- "local_map_data" --> MiniMapPanel
    useGameStore -- "regional_map_data" --> BigMapPanel
    
    MiniMapPanel --> SectorMap
    BigMapPanel --> SectorMap
```

**Sources:** [client/app/.ladle/LevaControls.tsx:42-50](), [client/app/src/components/panels/MiniMapPanel.tsx:41-44](), [client/app/src/components/panels/BigMapPanel.tsx:132-140]()

---

## Interactive Controls (Leva)

The `LevaControls` component provides a comprehensive debugging interface for component development. It allows developers to trigger complex game events that would otherwise require specific backend states.

### Key Control Groups
- **Connection:** Buttons to manually `startBotAndConnect` or `disconnect` the Pipecat client [[client/app/.ladle/LevaControls.tsx:54-64]]().
- **Sector Mocking:** Options to set specific sectors (e.g., Sector 0 with a Mega Port) or load a full mock sector to test map rendering [[client/app/.ladle/LevaControls.tsx:66-87]]().
- **Ship & Combat:** Controls to target specific ships, mock ship destruction, or force a ship into a combat session [[client/app/.ladle/LevaControls.tsx:110-191]]().
- **LLM Context:** A "Dump LLM Context" button to inspect the current state being sent to the AI agents [[client/app/.ladle/LevaControls.tsx:103]]().

### Specialized Hooks
Ladle uses specialized hooks to organize controls for different subsystems:
- `useMapControls`: For grid spacing, hex size, and camera modes [[client/app/.ladle/LevaControls.tsx:12]]().
- `useCombatControls`: For simulating combat rounds and damage [[client/app/.ladle/LevaControls.tsx:10]]().
- `useTaskControls`: For managing task engine states and logs [[client/app/.ladle/LevaControls.tsx:13]]().

**Sources:** [client/app/.ladle/LevaControls.tsx:1-191]()

---

## Component Isolation: SectorMap

The `SectorMap` component is the most complex UI entity, utilizing a custom canvas-based renderer (`SectorMapFX`). Ladle is used to verify its performance strategy and configuration overrides.

### Map Rendering Isolation
The `MiniMapStory` demonstrates how to test the `MiniMapPanel` in a fixed-size container, verifying that the `MINIMAP_CONFIG` correctly applies constraints like `viewport_rect` and `edgeFeather` [[client/app/src/stories/map.stories.tsx:5-13]](), [[client/app/src/components/panels/MiniMapPanel.tsx:15-35]]().

**Map Component Bridge**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Map["Tactical Map"]
        Icons["Map Icons"]
        Styles["Node Styles"]
    end
    
    subgraph "Code Entity Space"
        SectorMap["SectorMap.tsx"]
        SectorMapFX["fx/map/SectorMapFX.tsx"]
        DEFAULT_NODE_STYLES["DEFAULT_NODE_STYLES"]
        portPath["portPath (Path2D)"]
    end
    
    Map --> SectorMap
    SectorMap --> SectorMapFX
    Icons --> portPath
    Styles --> DEFAULT_NODE_STYLES
```

**Key Implementation Details:**
- **Memoization:** `SectorMap` uses a memo comparator for cheap primitive checks and a `useEffect` for heavy topology diffing [[client/app/src/components/SectorMap.tsx:6-11]]().
- **Config Stabilization:** Configuration objects are stabilized via JSON to prevent unnecessary re-renders when inline objects are passed as props [[client/app/src/components/SectorMap.tsx:10]]().
- **Layering:** The map renders base topology, then course plots, and finally additive overlays like `combatSectors` [[client/app/src/components/SectorMap.tsx:63-68]]().

**Sources:** [client/app/src/components/SectorMap.tsx:1-83](), [client/app/src/fx/map/SectorMapFX.tsx:1-128](), [client/app/src/components/panels/MiniMapPanel.tsx:107-116]()

---

## UI Styling and Design Tokens

Component development in Ladle relies on the Tailwind CSS theme defined in `index.css`. This file defines the visual language of Gradient Bang, including custom utility classes and animations used across all components.

### Design Tokens
| Category | Token Example | Code Reference |
|----------|---------------|----------------|
| **Colors** | `--terminal`, `--fuel`, `--success` | [[client/app/src/css/index.css:44-52]]() |
| **Spacing** | `--spacing-ui-md`, `--spacing-panel-gap` | [[client/app/src/css/index.css:141-148]]() |
| **Z-Index** | `--z-ui`, `--z-visor`, `--z-toasts` | [[client/app/src/css/index.css:133-136]]() |
| **Animations** | `outline-pulse`, `blink`, `scroll` | [[client/app/src/css/index.css:182-215]]() |

### Custom Utilities
Components utilize custom "elbow" and "bracket" borders, which are configured via CSS variables to allow dynamic coloring (e.g., changing a border to `var(--warning)` during combat) [[client/app/src/css/index.css:63-67]](), [[client/app/src/components/panels/PlayerShipPanel.tsx:102]]().

**Sources:** [client/app/src/css/index.css:10-215](), [client/app/src/components/panels/PlayerShipPanel.tsx:69-137]()

---

## Summary of Development Tools

| Tool | File / Path | Purpose |
|------|-------------|---------|
| **Ladle Config** | `.ladle/config.mjs` | Storybook environment settings |
| **Global Providers** | `.ladle/components.tsx` | Context injection for all stories |
| **Leva Controls** | `.ladle/LevaControls.tsx` | Real-time state manipulation GUI |
| **Mock Sectors** | `src/mocks/sector.mock.ts` | Static data for UI testing |
| **Map Stories** | `src/stories/map.stories.tsx` | Tactical UI isolation |
| **Game Stories** | `src/stories/game.stories.tsx` | Full-screen view testing |

**Sources:** [client/app/.ladle/LevaControls.tsx:1-178](), [client/app/src/stories/map.stories.tsx:1-21](), [client/app/src/components/SectorMap.tsx:12-83]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [.claude/skills/deploy-bot/SKILL.md](.claude/skills/deploy-bot/SKILL.md)
- [.claude/skills/deploy-functions/SKILL.md](.claude/skills/deploy-functions/SKILL.md)
- [.claude/skills/deploy/SKILL.md](.claude/skills/deploy/SKILL.md)
- [.claude/skills/migrate/SKILL.md](.claude/skills/migrate/SKILL.md)
- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy-bot.yml](.github/workflows/deploy-bot.yml)
- [.github/workflows/deploy-functions.yml](.github/workflows/deploy-functions.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [client/.husky/pre-commit](client/.husky/pre-commit)
- [deployment/Dockerfile.bot](deployment/Dockerfile.bot)
- [deployment/pcc-deploy.example.toml](deployment/pcc-deploy.example.toml)
- [deployment/supabase/functions/tests/quest_rewards_test.ts](deployment/supabase/functions/tests/quest_rewards_test.ts)
- [src/gradientbang/utils/weave_tracing.py](src/gradientbang/utils/weave_tracing.py)

</details>



This document covers deploying Gradient Bang to production environments. It explains how to deploy the game server (Supabase backend), AI voice bots (Pipecat Cloud), and configure the system for cloud operation.

---

## Deployment Architecture

Gradient Bang uses a distributed cloud deployment model with three independent infrastructure components:

```mermaid
graph TB
    subgraph "Production_Environment"
        [client/app] -- "HTTPS REST API" --> [EdgeFunctions]
        [client/app] -- "WebRTC + Events" --> [BotRuntime]
        
        subgraph "Supabase_Cloud"
            [EdgeFunctions] -- "SQL Queries" --> [PostgreSQL]
            [EdgeFunctions] -- "Emit Events" --> [PostgreSQL]
            
            subgraph "Components"
                [EdgeFunctions] ["Edge Functions<br/>(Deno Runtime)"]
                [PostgreSQL] [("PostgreSQL Database<br/>(Tables: characters, events)")]
            end
        end
        
        subgraph "Pipecat_Cloud"
            [BotRuntime] ["Bot Runtime<br/>(bot.py)"]
            [BotSecrets] ["Secret Set<br/>(gb-bot-secrets)"]
            [BotImage] ["Docker Image<br/>(Dockerfile.bot)"]
        end
        
        subgraph "External_Services"
            [Deepgram] ["Deepgram STT"]
            [Cartesia] ["Cartesia TTS"]
            [Gemini] ["Google Gemini LLM"]
            [W&B_Weave] ["Weights & Biases Tracing"]
        end
    end
    
    [BotRuntime] -- "Tool Calls" --> [EdgeFunctions]
    [BotRuntime] -- "Poll /events_since" --> [EdgeFunctions]
    [BotRuntime] -.-> [BotSecrets]
    [BotRuntime] --> [Deepgram]
    [BotRuntime] --> [Cartesia]
    [BotRuntime] --> [Gemini]
    [BotRuntime] -- "weave.init()" --> [W&B_Weave]
    [BotImage] -- "Build Source" --> [BotRuntime]
```

**Deployment Responsibilities:**
- **Supabase Cloud**: Game state persistence, business logic (edge functions), and event distribution via Postgres.
- **Pipecat Cloud**: Voice bot hosting using the Pipecat framework, WebRTC audio transport, and agent lifecycle management.
- **Vercel**: Static hosting for the React web client.
- **Weights & Biases**: Observability and tracing for AI agent decision-making.

Sources: [deployment/Dockerfile.bot:1-53](), [.github/workflows/deploy-bot.yml:15-65](), [.github/workflows/deploy.yml:1-91](), [src/gradientbang/utils/weave_tracing.py:1-16]()

---

## CI/CD Workflows

The repository includes automated GitHub Actions for deploying different parts of the stack.

### Client Deployment (Vercel)
The `Deploy Client` workflow triggers on pushes to `main` or `dev` branches that modify the `client/` directory. It handles:
1. Setting up Node.js and `pnpm` [ .github/workflows/deploy.yml:26-36]().
2. Fetching game assets (like the `tx-02.woff2` font) from Supabase Storage using the service role key [ .github/workflows/deploy.yml:41-46]().
3. Building the production bundle and deploying to Vercel [ .github/workflows/deploy.yml:59-74]().

### Bot Deployment (Pipecat Cloud)
The `Deploy Bot (Dev)` workflow automates the deployment of the AI agents to Pipecat Cloud.
1. **Environment Setup**: Installs `pipecat-ai-cli` and `pipecatcloud` [ .github/workflows/deploy-bot.yml:34-35]().
2. **Config Generation**: Creates `pcc-deploy.dev.toml` dynamically, specifying the agent name (`gb-bot-dev`), profile (`agent-2x`), and the Dockerfile path (`deployment/Dockerfile.bot`) [ .github/workflows/deploy-bot.yml:45-62]().
3. **Cloud Build**: Executes `pipecat cloud deploy` which triggers a remote build using the local context [ .github/workflows/deploy-bot.yml:64-65]().

### Edge Functions Deployment
The `Deploy Edge Functions` workflow uses the Supabase CLI to push functions to the specified environment (`dev` or `eval`) [ .github/workflows/deploy-functions.yml:20-38](). It uses the `--no-verify-jwt` flag to allow the bot and client to call endpoints without standard Supabase JWTs where required [ .github/workflows/deploy-functions.yml:34]().

Sources: [.github/workflows/deploy.yml:1-91](), [.github/workflows/deploy-bot.yml:1-66](), [.github/workflows/deploy-functions.yml:1-38]()

---

## Bot Containerization

The AI agents are packaged using a specialized Dockerfile designed for the Pipecat framework.

### Dockerfile.bot Implementation
The build process [deployment/Dockerfile.bot:1-53]() follows these steps:
1. **Base Image**: Uses `dailyco/pipecat-base:latest` [deployment/Dockerfile.bot:1]().
2. **Deno Integration**: Installs Deno inside the container to allow the bot to run edge functions locally for lower latency tool execution [deployment/Dockerfile.bot:14-20]().
3. **Dependency Management**: Uses `uv sync` with `--group bot` and `--group tracing` to install Python dependencies [deployment/Dockerfile.bot:22-25]().
4. **Code Layering**: Copies core modules including `utils/`, `prompts/`, `tools/`, `subagents/`, and the main `bot.py` entry point [deployment/Dockerfile.bot:34-43]().
5. **JIT Optimization**: Pre-compiles edge functions using `deno cache` at build time to eliminate first-request latency in the production environment [deployment/Dockerfile.bot:48-53]().

### Build Context Management
The `.dockerignore` file ensures that unnecessary files (like `client/`, `tests/`, and local `.env` files) are not sent to the Pipecat Cloud build server, keeping image sizes small and preventing secret leakage [ .dockerignore:32-47]().

Sources: [deployment/Dockerfile.bot:1-53](), [ .dockerignore:1-51]()

---

## Deployment Skills (Claude Automation)

The codebase includes custom Claude "skills" in `.claude/skills/` to automate deployment tasks via a natural language interface.

| Skill | Command | Purpose |
|-------|---------|---------|
| **Migrate** | `/migrate <env>` | Applies pending Supabase migrations using `--db-url` to ensure the correct target environment [ .claude/skills/migrate/SKILL.md:1-4](). |
| **Deploy Functions** | `/deploy-functions <env>` | Deploys all edge functions to Supabase Cloud, extracting the project ref from `SUPABASE_URL` [ .claude/skills/deploy-functions/SKILL.md:1-18](). |
| **Deploy Bot** | `/deploy-bot <env>` | Deploys the bot to Pipecat Cloud using the environment's `.toml` config [ .claude/skills/deploy-bot/SKILL.md:1-20](). |
| **Full Deploy** | `/deploy <env>` | Orchestrates a sequential deployment: checks version, offers `/release`, then runs functions and bot deploys [ .claude/skills/deploy/SKILL.md:1-28](). |

### Migration Safety
The `/migrate` skill enforces strict safety rules to prevent data loss:
- It **never** runs `db reset` or destructive SQL like `DROP TABLE` [ .claude/skills/migrate/SKILL.md:9-11]().
- It lists pending migrations before applying them [ .claude/skills/migrate/SKILL.md:34-50]().
- It requires explicit user confirmation for production environments and uses `POSTGRES_POOLER_URL` for direct database access [ .claude/skills/migrate/SKILL.md:63-70]().

Sources: [.claude/skills/migrate/SKILL.md:1-94](), [.claude/skills/deploy-bot/SKILL.md:1-37](), [.claude/skills/deploy-functions/SKILL.md:1-40](), [.claude/skills/deploy/SKILL.md:1-29]()

---

## Observability and Tracing

Deployment includes optional integration with **Weights & Biases (W&B) Weave** for tracing AI agent performance.

### Weave Configuration
- **Initialization**: `init_weave()` checks for the `WANDB_API_KEY` and initializes the project (defaulting to "gradientbang") [src/gradientbang/utils/weave_tracing.py:46-76]().
- **Decorators**: The `@traced` decorator wraps functions to capture inputs and outputs in the Weave dashboard [src/gradientbang/utils/weave_tracing.py:79-92]().
- **Session Attributes**: The system tracks different session types: `voice_session`, `player_task`, and `corp_ship_task` [src/gradientbang/utils/weave_tracing.py:7-10]().
- **Contextual Metadata**: `trace_attributes` allows attaching `character_id`, `ship_id`, and `task_description` to traces for easier debugging [src/gradientbang/utils/weave_tracing.py:95-169]().

Sources: [src/gradientbang/utils/weave_tracing.py:1-170]()

---

## Environment Configuration Summary

| Environment | Config File / Path | Purpose |
|-------------|--------------------|---------|
| **Local** | `.env.supabase` | Local Supabase stack and local bot runner. |
| **Dev** | `.env.cloud.dev` / `pcc-deploy.dev.toml` | Development cloud environment [ .claude/skills/migrate/SKILL.md:23](). |
| **Eval** | `.env.cloud.eval` / `pcc-deploy.eval.toml` | Evaluation environment for testing agents [ .claude/skills/deploy-functions/SKILL.md:10](). |
| **Prod** | `.env.cloud` / `pcc-deploy.prod.toml` | Production cloud environment [ .claude/skills/migrate/SKILL.md:24](). |

### Bot Deployment Config (`pcc-deploy.toml`)
Key parameters for Pipecat Cloud deployments [deployment/pcc-deploy.example.toml:1-15]():
- `agent_profile`: Resource size (e.g., `agent-2x`) [deployment/pcc-deploy.example.toml:3]().
- `scaling`: Defines `min_agents` (warm instances) and `max_agents` [deployment/pcc-deploy.example.toml:8-10]().
- `krisp_viva`: Configuration for noise cancellation filters (`audio_filter = "tel"`) [deployment/pcc-deploy.example.toml:5-6]().

Sources: [deployment/pcc-deploy.example.toml:1-15](), [.claude/skills/migrate/SKILL.md:19-25](), [.claude/skills/deploy-bot/SKILL.md:9-11]()

---

# Page: Claude Code Skills

# Claude Code Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/deploy-bot/SKILL.md](.claude/skills/deploy-bot/SKILL.md)
- [.claude/skills/deploy-functions/SKILL.md](.claude/skills/deploy-functions/SKILL.md)
- [.claude/skills/deploy/SKILL.md](.claude/skills/deploy/SKILL.md)
- [.claude/skills/maintenance/SKILL.md](.claude/skills/maintenance/SKILL.md)
- [.claude/skills/newspaper/SKILL.md](.claude/skills/newspaper/SKILL.md)
- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.claude/skills/reset-world/SKILL.md](.claude/skills/reset-world/SKILL.md)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [deployment/supabase/functions/_shared/version.ts](deployment/supabase/functions/_shared/version.ts)
- [scripts/reset-world.sh](scripts/reset-world.sh)
- [scripts/setup-production-combat-tick.sh](scripts/setup-production-combat-tick.sh)
- [scripts/supabase-reset-with-cron.sh](scripts/supabase-reset-with-cron.sh)
- [src/gradientbang/__init__.py](src/gradientbang/__init__.py)
- [src/gradientbang/newspaper/scripts/banner_image.py](src/gradientbang/newspaper/scripts/banner_image.py)

</details>



Claude Code Skills are custom slash commands and development shortcuts defined within the `.claude/skills/` directory. These skills automate complex development workflows, including environment initialization, database management, and multi-service deployment. They bridge the gap between natural language instructions and the underlying CLI tools (Supabase, Pipecat, uv, pnpm) used by the Gradient Bang ecosystem [.claude/skills/deploy/SKILL.md:1-29]().

## Overview of Development Automation

The development environment for Gradient Bang involves multiple disparate stacks: a PostgreSQL database, Deno-based Edge Functions, a Python-based AI bot, and a React frontend [README.md:34-39](). Claude Code Skills provide a unified interface to manage these components.

### Natural Language to Code Entity Mapping

The following diagram illustrates how Claude Code slash commands map to specific scripts and system entities within the codebase.

**Command to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CMD_RESET["/reset-world"]
        CMD_DEPLOY["/deploy [env]"]
        CMD_RELEASE["/release [level]"]
        CMD_MAINT["/maintenance [env]"]
    end

    subgraph "Code Entity Space"
        SCR_RESET["scripts/reset-world.sh"]
        SCR_CRON["scripts/setup-production-combat-tick.sh"]
        PCC_CLI["pipecat cloud deploy"]
        EF_CLI["supabase functions deploy"]
        PY_PROJ["pyproject.toml (version)"]
        CHAN_LOG["CHANGELOG.md"]
        SCR_BUMP["pnpm run bump"]
    end

    CMD_RESET --> SCR_RESET
    CMD_RESET --> SCR_CRON
    CMD_DEPLOY --> PCC_CLI
    CMD_DEPLOY --> EF_CLI
    CMD_RELEASE --> PY_PROJ
    CMD_RELEASE --> CHAN_LOG
    CMD_RELEASE --> SCR_BUMP
    CMD_MAINT --> SUPA_SEC["supabase secrets set MAINTENANCE_MODE"]

    SCR_RESET --> DB[("PostgreSQL Database")]
    SCR_CRON --> DB
    EF_CLI --> EDGE["Supabase Edge Functions"]
    PCC_CLI --> BOT["Pipecat Bot Container"]
```
**Sources:** [.claude/skills/reset-world/SKILL.md:48-83](), [.claude/skills/release/SKILL.md:29-73](), [.claude/skills/maintenance/SKILL.md:32-44]()

---

## Core Development Skills

### `/reset-world` (Universe Regeneration)
This command wipes the current game state and regenerates the universe. It is a multi-step process that ensures the database and runtime configuration are in sync.

1.  **Environment Selection**: Supports `local` (targets `.env.supabase`) or `dev` (targets `.env.cloud.dev`) [.claude/skills/reset-world/SKILL.md:19-22]().
2.  **World Reset**: Executes `scripts/reset-world.sh`. This script truncates game data tables (preserving `auth.users` and `app_runtime_config`), generates a fresh universe, and loads quest definitions [scripts/reset-world.sh:5-9]().
3.  **Project Ref Derivation**: For cloud environments, it extracts the project reference from the `SUPABASE_URL` to ensure non-interactive confirmation [.claude/skills/reset-world/SKILL.md:30-35]().
4.  **Combat Cron Setup**: Seeds the `app_runtime_config` table with critical environment variables (`supabase_url`, `edge_api_token`, `supabase_anon_key`) required for the combat tick edge function to authenticate back to the database [.claude/skills/reset-world/SKILL.md:64-78]().

**Sources:** [scripts/reset-world.sh:1-17](), [.claude/skills/reset-world/SKILL.md:1-99]()

### `/release` (Version Management)
Automates the semantic versioning of the entire monorepo.

*   **Version Sourcing**: Reads the current version from `pyproject.toml` [src/gradientbang/__init__.py:13-18]() and computes the next `major`, `minor`, or `patch` [.claude/skills/release/SKILL.md:16-27]().
*   **Multi-file Sync**: Updates `pyproject.toml` and `deployment/supabase/functions/_shared/version.ts` [deployment/supabase/functions/_shared/version.ts:1]() to ensure backend and AI agent versions match [.claude/skills/release/SKILL.md:29-35]().
*   **Changelog Management**: Moves entries from the `## [Unreleased]` section of `CHANGELOG.md` into a new dated version heading [CHANGELOG.md:8-10](), [.claude/skills/release/SKILL.md:44-54]().
*   **Client Bumping**: Navigates to the `client/` directory and executes `pnpm run bump:<type>` to update frontend package versions [.claude/skills/release/SKILL.md:55-63]().
*   **Git Automation**: Commits changes, creates a git tag (e.g., `v0.3.0`), and pushes to origin to trigger GitHub Actions [.claude/skills/release/SKILL.md:65-73]().

**Sources:** [.claude/skills/release/SKILL.md:1-86](), [CHANGELOG.md:1-12]()

---

## Deployment & Maintenance

### `/deploy` (Full Stack Deployment)
A meta-skill that orchestrates the deployment of both the backend logic and the AI voice agents [.claude/skills/deploy/SKILL.md:1-3]().

1.  **Pre-flight Check**: Compares the local `pyproject.toml` version against the latest git tag and offers to run `/release` if they are out of sync [.claude/skills/deploy/SKILL.md:11-20]().
2.  **Edge Functions**: Invokes `/deploy-functions` to push all Deno code to Supabase using the project reference derived from the environment file [.claude/skills/deploy-functions/SKILL.md:15-28]().
3.  **AI Bot**: Invokes `/deploy-bot`, which uses the Pipecat Cloud CLI to perform a remote Docker build based on environment-specific configs (e.g., `deployment/pcc-deploy.dev.toml`) [.claude/skills/deploy-bot/SKILL.md:15-21]().

**Sources:** [.claude/skills/deploy/SKILL.md:1-29](), [.claude/skills/deploy-functions/SKILL.md:1-40](), [.claude/skills/deploy-bot/SKILL.md:1-38]()

### `/maintenance` (Login Killswitch)
Provides a server-side "killswitch" to block new player logins during sensitive updates.

*   **Mechanism**: Sets a `MAINTENANCE_MODE` secret on the Supabase project [.claude/skills/maintenance/SKILL.md:34-37]().
*   **Behavior**: The `login` edge function reads this secret via `Deno.env.get()` and returns an HTTP 503 if enabled, short-circuiting DB and rate-limiting logic [.claude/skills/maintenance/SKILL.md:6-8]().
*   **Customization**: Allows setting a `MAINTENANCE_MESSAGE` secret to provide players with an ETA (e.g., "back in 10 min") [.claude/skills/maintenance/SKILL.md:54-59]().

**Sources:** [.claude/skills/maintenance/SKILL.md:1-70]()

---

## Implementation Details

### Data Flow for Skill Execution
The following diagram describes how Claude Code interacts with the repository structure to execute a complex skill like `/reset-world`.

**Skill Execution Data Flow**
```mermaid
sequenceDiagram
    participant User
    participant Claude as Claude Code
    participant FS as File System
    participant Env as Environment Variables
    participant Script as Bash Script
    participant DB as Supabase DB

    User->>Claude: "/reset-world dev"
    Claude->>FS: Read .env.cloud.dev
    FS-->>Claude: Extract PROJECT_REF
    Claude->>Script: scripts/reset-world.sh --env .env.cloud.dev --confirm-ref [REF]
    Script->>DB: TRUNCATE characters, ship_instances, etc.
    Script->>Script: uv run universe-bang
    Script->>DB: COPY universe data
    Claude->>Script: scripts/setup-production-combat-tick.sh
    Script->>DB: INSERT INTO app_runtime_config
    Claude->>User: "World reset and cron config complete."
```
**Sources:** [.claude/skills/reset-world/SKILL.md:30-83](), [scripts/reset-world.sh:129-137](), [scripts/setup-production-combat-tick.sh:186-193]()

### Production Safety
Skills implement strict safety guards for production environments (`.env.cloud`):
*   **Refusal**: `/reset-world` will explicitly refuse to run against production, requiring the developer to run the script manually to ensure interactive confirmation [.claude/skills/reset-world/SKILL.md:7-15]().
*   **Interactive Confirmation**: The underlying scripts (e.g., `reset-world.sh`) require typing "DESTROY PRODUCTION" if the `--allow-production` flag is detected [scripts/reset-world.sh:195-199]().
*   **Manual Override**: Production resets never honor the `--yes` or `--confirm-ref` flags [scripts/reset-world.sh:191-193]().

**Sources:** [.claude/skills/reset-world/SKILL.md:5-15](), [scripts/reset-world.sh:103-123](), [scripts/setup-production-combat-tick.sh:71-90]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/src/GameContext.tsx](client/app/src/GameContext.tsx)
- [client/app/src/stores/game.ts](client/app/src/stores/game.ts)
- [client/app/src/stories/panels.stories.tsx](client/app/src/stories/panels.stories.tsx)
- [client/app/src/types/actions.ts](client/app/src/types/actions.ts)
- [client/app/src/types/global.d.ts](client/app/src/types/global.d.ts)
- [client/app/src/types/messages.ts](client/app/src/types/messages.ts)
- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)
- [src/gradientbang/pipecat_server/subagents/voice_agent.py](src/gradientbang/pipecat_server/subagents/voice_agent.py)
- [src/gradientbang/prompts/agents/voice_agent.md](src/gradientbang/prompts/agents/voice_agent.md)
- [src/gradientbang/tools/__init__.py](src/gradientbang/tools/__init__.py)
- [src/gradientbang/tools/schemas.py](src/gradientbang/tools/schemas.py)
- [tests/unit/test_voice_agent.py](tests/unit/test_voice_agent.py)

</details>



This section provides detailed technical reference documentation for Gradient Bang's APIs, data structures, events, database schema, and configuration. It is intended as a lookup resource for developers working with the codebase, AI agents integrating with the API, or anyone debugging system behavior.

## Scope and Organization

This reference covers five major areas:

- **Event Catalog** ([Event Catalog](#9.1)): Complete listing of all WebSocket/HTTP event types with payloads and recipient rules
- **RPC Methods** ([RPC Methods Reference](#9.2)): API endpoints exposed by Supabase Edge Functions, including parameters and responses
- **Database Schema** ([Database Tables Reference](#9.3)): Table structures, column types, indexes, and relationships
- **Configuration** ([Configuration & Environment Variables](#9.4)): Environment variables, deployment settings, and runtime configuration
- **AI Tool Schema** ([AI Tool Schema](#9.5)): Tool definitions available to LLM agents with parameter specifications

For architectural context about how these components fit together, see [Architecture Overview](#3). For development workflows and testing, see [Development](#8).

---

## Event System Reference

The event system is the primary mechanism for state changes and real-time updates. All game actions emit events that are delivered to relevant characters based on visibility rules.

### Event Flow Architecture

```mermaid
graph TB
    subgraph "Edge Functions"
        [move/index.ts]
        [trade/index.ts]
        [combat_action/index.ts]
        [join/index.ts]
    end
    
    subgraph "Event Emission Layer"
        ["record_event_with_recipients()"]
        ["pgEmitCharacterEvent()"]
        ["pgEmitMovementObservers()"]
        ["buildEventSource()"]
    end
    
    subgraph "Visibility & Recipients"
        ["pgComputeCorpMemberRecipients()"]
        ["dedupeRecipientSnapshots()"]
        ["visibility.ts"]
    end
    
    subgraph "Database Storage"
        ["events table"]
        ["event_recipients table"]
        ["record_event_with_recipients RPC"]
    end
    
    subgraph "Event Delivery"
        ["events_since/index.ts"]
        ["AsyncGameClient._poll_events()"]
        ["Web/Bot Clients"]
    end
    
    [move/index.ts] -->|"builds source"| ["buildEventSource()"]
    [trade/index.ts] -->|"builds source"| ["buildEventSource()"]
    [combat_action/index.ts] -->|"builds source"| ["buildEventSource()"]
    [join/index.ts] -->|"builds source"| ["buildEventSource()"]
    
    ["buildEventSource()"] --> ["pgEmitCharacterEvent()"]
    ["buildEventSource()"] --> ["pgEmitMovementObservers()"]
    
    ["pgEmitCharacterEvent()"] --> ["record_event_with_recipients()"]
    ["pgEmitMovementObservers()"] -->|"computes recipients"| ["pgComputeCorpMemberRecipients()"]
    ["pgComputeCorpMemberRecipients()"] --> ["dedupeRecipientSnapshots()"]
    ["dedupeRecipientSnapshots()"] --> ["record_event_with_recipients()"]
    
    ["visibility.ts"] -->|"used by"| ["pgComputeCorpMemberRecipients()"]
    
    ["record_event_with_recipients()"] -->|"calls"| ["record_event_with_recipients RPC"]
    ["record_event_with_recipients RPC"] -->|"inserts"| ["events table"]
    ["record_event_with_recipients RPC"] -->|"inserts rows"| ["event_recipients table"]
    
    ["event_recipients table"] -->|"queried by"| ["events_since/index.ts"]
    ["events table"] -->|"queried by"| ["events_since/index.ts"]
    
    ["events_since/index.ts"] -->|"delivers to"| ["AsyncGameClient._poll_events()"]
    ["AsyncGameClient._poll_events()"] --> ["Web/Bot Clients"]
```

**Sources:** [deployment/supabase/functions/_shared/events.ts:1-329](), [deployment/supabase/functions/_shared/pg_queries.ts:400-415](), [deployment/supabase/functions/move/index.ts:185-235](), [deployment/supabase/functions/join/index.ts:190-210]()

### Event Metadata Structure

All events include a standard `source` object that tracks the originating RPC call, defined in `ServerMessagePayload`:

```typescript
interface EventSource {
  type: string;          // e.g., "rpc"
  method: string;        // e.g., "move", "trade"
  request_id: string;    // Unique request identifier
  timestamp: string;     // ISO-8601 timestamp
}
```

**Sources:** [client/app/src/types/messages.ts:18-24](), [deployment/supabase/functions/_shared/events.ts:19-24]()

### Event Scopes

Events are categorized by visibility scope:

| Scope | Recipients | Use Case |
|-------|-----------|----------|
| `direct` | Single character | Private confirmations, tool responses |
| `sector` | All in sector | Movement arrivals/departures, port updates |
| `corp` | Corporation members | Corp ship actions, shared discoveries |
| `broadcast` | All connected clients | Server announcements |

**Sources:** [deployment/supabase/functions/_shared/events.ts:9-17](), [deployment/supabase/functions/_shared/observers.ts:111-149]()

---

## RPC Method Mapping

Edge functions are deployed as serverless endpoints under `/functions/v1/`. Each function corresponds to a TypeScript file in `deployment/supabase/functions/`.

### Core Gameplay Endpoints

```mermaid
graph LR
    subgraph "Movement"
        ["/functions/v1/move"]
        ["/functions/v1/join"]
    end
    
    subgraph "Trading"
        ["/functions/v1/trade"]
        ["/functions/v1/list_user_ships"]
    end
    
    subgraph "Event System"
        ["/functions/v1/events_since"]
    end
    
    subgraph "Implementation Files"
        ["move/index.ts"]
        ["join/index.ts"]
        ["trade/index.ts"]
        ["list_user_ships/index.ts"]
        ["events_since/index.ts"]
    end
    
    ["/functions/v1/move"] -.->|"implemented in"| ["move/index.ts"]
    ["/functions/v1/join"] -.->|"implemented in"| ["join/index.ts"]
    ["/functions/v1/trade"] -.->|"implemented in"| ["trade/index.ts"]
    ["/functions/v1/list_user_ships"] -.->|"implemented in"| ["list_user_ships/index.ts"]
    ["/functions/v1/events_since"] -.->|"implemented in"| ["events_since/index.ts"]
```

**Sources:** [deployment/supabase/functions/move/index.ts:75](), [deployment/supabase/functions/join/index.ts:57](), [deployment/supabase/functions/list_user_ships/index.ts:1]()

### Request/Response Pattern

All RPC endpoints follow a standard pattern:

1. **Token Validation**: `validateApiToken(req)` checks `EDGE_API_TOKEN`. [deployment/supabase/functions/move/index.ts:76-78]()
2. **Request Parsing**: `parseJsonRequest(req)` extracts parameters. [deployment/supabase/functions/move/index.ts:91]()
3. **Rate Limiting**: `pgEnforceRateLimit()` enforces per-endpoint limits. [deployment/supabase/functions/_shared/pg_queries.ts:154-174]()
4. **Actor Authorization**: `pgEnsureActorAuthorization()` validates control permissions. [deployment/supabase/functions/join/index.ts:149-154]()
5. **Business Logic**: Implementation in endpoint `handleX` functions. [deployment/supabase/functions/move/index.ts:164]()
6. **Event Emission**: `pgEmitCharacterEvent()` or `recordEventWithRecipients()`. [deployment/supabase/functions/_shared/pg_queries.ts:400-415]()
7. **Response**: Returns `successResponse` with `request_id`. [deployment/supabase/functions/move/index.ts:157]()

---

## Database Schema Reference

The database uses PostgreSQL via Supabase. Core logic is increasingly moving to direct PG queries for performance.

### Primary Data Entities

The game state is primarily defined by `characters`, `ship_instances`, and `universe_structure`.

| Entity | Interface | Source |
|--------|-----------|--------|
| **Character** | `CharacterRow` | [deployment/supabase/functions/_shared/pg_queries.ts:180-209]() |
| **Ship** | `ShipRow` | [deployment/supabase/functions/_shared/pg_queries.ts:211-236]() |
| **Sector** | `Sector` | [client/app/src/types/global.d.ts:151-165]() |
| **Port** | `PortData` | [deployment/supabase/functions/_shared/trading.ts:13-19]() |

### Data Access Patterns

The codebase uses two database access patterns:

1. **Direct PostgreSQL** (`pg_queries.ts`): Uses `QueryClient` from `deno-postgres` for high-performance operations like movement and trading. [deployment/supabase/functions/_shared/pg_queries.ts:1-4]()
2. **Supabase Client**: Used for administrative tasks and complex joins where SQL overhead is acceptable. [deployment/supabase/functions/move/index.ts:80]()

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:180-236](), [deployment/supabase/functions/_shared/pg.ts:1-30]()

---

## Configuration Reference

### Environment Variables

| Variable | Purpose | Default | Source |
|----------|---------|---------|--------|
| `EDGE_API_TOKEN` | API authentication token | - | [deployment/supabase/functions/move/index.ts:104]() |
| `MOVE_DELAY_SECONDS_PER_TURN` | Base hyperspace time | `0.67` | [deployment/supabase/functions/move/index.ts:68-70]() |
| `TASK_AGENT_TIMEOUT` | Timeout for task agent lifecycle | `0` (None) | [src/gradientbang/pipecat_server/subagents/voice_agent.py:116-117]() |

### Rate Limiting

Limits are enforced per-endpoint to prevent bot flooding using the `check_and_increment_rate_limit` Postgres function.

```typescript
// Shared logic for checking limits in PostgreSQL
const allowed = result.rows[0]?.[0]; 
if (allowed !== true) {
  throw new RateLimitError();
}
```

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:154-174]()

---

## Data Structures Reference

### Core Types

The following TypeScript definitions represent the system's "Source of Truth" for game objects:

#### Player and Corporation
```typescript
type PlayerType = "human" | "npc" | "corporation_ship"

interface PlayerSelf extends PlayerBase {
  credits_in_bank: number
  total_sectors_known: number
  universe_size: number
}
```
**Sources:** [client/app/src/types/global.d.ts:4-20]()

#### Ship and Cargo
```typescript
interface ShipSelf extends Ship {
  cargo: Record<Resource, number>
  warp_power: number
  warp_power_capacity: number
  turns_per_warp: number
}
```
**Sources:** [client/app/src/types/global.d.ts:97-105]()

---

## AI Tool Integration

AI agents (VoiceAgent and TaskAgent) use a tool calling pattern to interact with the Supabase backend.

### Request Correlation

AI agents track async operations using `request_id`. When a tool like `move` is called, the agent tracks the request to correlate future events.

```mermaid
sequenceDiagram
    participant Agent as "VoiceAgent/TaskAgent"
    participant Client as "AsyncGameClient"
    participant Edge as "Supabase Move"
    
    Agent->>Client: move(to_sector=42)
    Client->>Edge: POST /move {request_id: "uuid-1"}
    Edge-->>Client: 200 OK {request_id: "uuid-1"}
    Client-->>Agent: Tool Success
    
    Note over Agent,Edge: Hyperspace Travel...
    
    Client->>Edge: Poll /events_since
    Edge-->>Client: [CharacterMovedEvent {source: {request_id: "uuid-1"}}]
    Client->>Agent: Dispatch event via AgentBus
    Note over Agent: Task Progresses
```

**Sources:** [src/gradientbang/pipecat_server/subagents/voice_agent.py:122-124](), [client/app/src/types/messages.ts:18-24](), [src/gradientbang/tools/schemas.py:11-21]()

---

## Further Reading

For detailed listings of individual events, endpoints, and schema definitions, see the child pages:

- [Event Catalog](#9.1): Full event payload specifications and recipient logic.
- [RPC Methods Reference](#9.2): Parameter and response details for all Edge Functions.
- [Database Tables Reference](#9.3): Complete schema with constraints and triggers.
- [Configuration & Environment Variables](#9.4): Detailed setup guide for all components.
- [AI Tool Schema](#9.5): Tool definitions for LLM function calling.

---

# Page: Event Catalog

# Event Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/src/GameContext.tsx](client/app/src/GameContext.tsx)
- [client/app/src/stores/game.ts](client/app/src/stores/game.ts)
- [client/app/src/stories/panels.stories.tsx](client/app/src/stories/panels.stories.tsx)
- [client/app/src/types/actions.ts](client/app/src/types/actions.ts)
- [client/app/src/types/global.d.ts](client/app/src/types/global.d.ts)
- [client/app/src/types/messages.ts](client/app/src/types/messages.ts)
- [deployment/supabase/functions/_shared/events.ts](deployment/supabase/functions/_shared/events.ts)
- [deployment/supabase/functions/_shared/map.ts](deployment/supabase/functions/_shared/map.ts)
- [deployment/supabase/functions/_shared/status.ts](deployment/supabase/functions/_shared/status.ts)
- [deployment/supabase/functions/list_known_ports/index.ts](deployment/supabase/functions/list_known_ports/index.ts)
- [deployment/supabase/functions/local_map_region/index.ts](deployment/supabase/functions/local_map_region/index.ts)
- [deployment/supabase/functions/path_with_region/index.ts](deployment/supabase/functions/path_with_region/index.ts)
- [deployment/supabase/functions/plot_course/index.ts](deployment/supabase/functions/plot_course/index.ts)
- [src/gradientbang/pipecat_server/subagents/event_relay.py](src/gradientbang/pipecat_server/subagents/event_relay.py)
- [tests/unit/test_event_relay.py](tests/unit/test_event_relay.py)
- [tests/unit/test_voice_relay_integration.py](tests/unit/test_voice_relay_integration.py)

</details>



This page provides a comprehensive reference of all event types emitted by the Gradient Bang game server. Events are the primary mechanism for communicating state changes to clients (web UI, voice bots, task agents). Every game action that modifies state emits one or more events that are stored in the database and delivered to relevant recipients.

## Event Structure

All events share a common envelope structure with metadata fields. In the client-side code, these are defined in the `ServerMessage` and `ServerMessagePayload` interfaces [client/app/src/types/messages.ts:9-28]().

**Core Fields:**
- `event`: String identifier for the event (e.g., `"movement.complete"`, `"trade.executed"`) [client/app/src/types/messages.ts:10]().
- `timestamp`: ISO 8601 timestamp when the event was created [client/app/src/types/messages.ts:22]().
- `payload`: Event-specific data [client/app/src/types/messages.ts:11]().
- `summary`: Optional human-readable summary of the event [client/app/src/types/messages.ts:12]().

**Metadata Fields (within payload):**
- `source`: Correlation data linking the event to an RPC request [client/app/src/types/messages.ts:19-24]().
- `player`: Identity of the character associated with the event [client/app/src/types/messages.ts:25]().
- `ship_id`: Ship involved in the event [client/app/src/types/messages.ts:26]().
- `task_id`: Optional task identifier for AI agent operations [client/app/src/types/messages.ts:14]().

**Event Scopes:**
The backend categorizes events into several scopes to determine distribution [deployment/supabase/functions/_shared/events.ts:11-19]():
- `direct`: Only the target character.
- `sector`: All characters in the same sector.
- `corp`: All members of a corporation.
- `broadcast`: Every active character in the universe.
- `self`: Specifically for the actor only.

Sources: [client/app/src/types/messages.ts:1-28](), [deployment/supabase/functions/_shared/events.ts:11-45]()

## Event Emission & Distribution

The system uses a fan-out pattern where a single event is recorded in the `events` table, and then entries are created in the `event_recipients` table. The `emitCharacterEvent` function handles the initial creation and fan-out logic [deployment/supabase/functions/_shared/events.ts:142-206]().

### Code Entity Space to System Flow

The following diagram maps the backend TypeScript/SQL entities to the event distribution flow.

**Event Distribution Logic**
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        EF["emitCharacterEvent()<br/>(events.ts)"]
        RW["record_event_with_recipients()<br/>(Postgres RPC)"]
        ET["public.events<br/>(Table)"]
        ER["public.event_recipients<br/>(Table)"]
    end

    subgraph "SystemAction"
        Action["Game Action<br/>(e.g. Move/Trade)"]
        Payload["Inject Identity<br/>(event_identity.ts)"]
        Dedupe["Dedupe Recipients<br/>(visibility.ts)"]
    end

    Action --> EF
    EF --> Payload
    Payload --> Dedupe
    Dedupe --> RW
    RW --> ET
    RW --> ER
    ET -- "Polling" --> Client["Web Client / Bot"]
```
Sources: [deployment/supabase/functions/_shared/events.ts:142-206](), [deployment/supabase/migrations/20260227000000_fix_corp_event_duplicates.sql:17-111]()

## Event Routing Rules (AI Agents)

For AI agents (Voice Bots and Task Agents), the `EventRelay` class defines declarative routing rules via `EventConfig` [src/gradientbang/pipecat_server/subagents/event_relay.py:100-128](). These rules determine if an event is appended to the LLM context and if it triggers immediate inference.

- **Append Rules**: `NEVER`, `PARTICIPANT`, `OWNED_TASK`, `DIRECT`, `LOCAL` [src/gradientbang/pipecat_server/subagents/event_relay.py:52-59]().
- **Inference Rules**: `NEVER`, `ALWAYS`, `VOICE_AGENT`, `ON_PARTICIPANT`, `OWNED` [src/gradientbang/pipecat_server/subagents/event_relay.py:62-70]().

Sources: [src/gradientbang/pipecat_server/subagents/event_relay.py:49-128]()

## Event Categories

### System & Error Events

#### `error`
Emitted when an RPC request fails.
- **Recipients**: `direct` (the actor).
- **Payload**: Contains `error` string and `endpoint` [client/app/src/types/messages.ts:30-33]().

### Combat Events

Combat events drive the state of the `combatSlice` in the Zustand store [client/app/src/stores/game.ts:9]().

| Event Type | Emitted When | Payload Highlights |
| :--- | :--- | :--- |
| `combat.round_waiting` | A round begins; waiting for input | `deadline`, `participants`, `garrison` [client/app/src/types/messages.ts:245-265]() |
| `combat.round_resolved` | Actions processed; damage applied | `hits`, `logs`, `participants` [client/app/src/types/messages.ts:276-285]() |
| `combat.action_accepted` | Server received valid action | `action`, `round`, `target_id` [client/app/src/types/messages.ts:266-275]() |
| `combat.ended` | Combat concludes (win/loss/flee) | `result`, `salvage`, `fled_to_sector` [client/app/src/types/messages.ts:286-300]() |

Sources: [client/app/src/types/messages.ts:235-300](), [client/app/src/utils/combat.ts:11-16]()

### Movement & Exploration

#### `movement.start`
Emitted when a ship begins a jump. Triggers the UI "moving" state [client/app/src/types/messages.ts:100-103]().

#### `movement.complete`
Emitted when the ship arrives.
- **Payload**: Updated `ship`, `player`, and `first_visit` flag [client/app/src/types/messages.ts:105-109]().

#### `character.moved`
Emitted to observers in the sector when a character enters or leaves.
- **Payload**: `movement` ("arrive" or "depart") and `move_type` [client/app/src/types/messages.ts:145-153]().

### Trading & Economy

#### `trade.executed`
Emitted after a successful port transaction.
- **Payload**: `trade_type` (buy/sell), `commodity`, `units`, `price_per_unit`, and `new_credits` [client/app/src/types/messages.ts:176-189]().

#### `bank.transaction`
Emitted during mega-port banking.
- **Payload**: `direction` (deposit/withdraw), `amount`, and bank/hand balances [client/app/src/types/messages.ts:162-174]().

### Task & AI Agent Events

These events coordinate autonomous `TaskAgent` execution.

**Task State Transitions**
```mermaid
stateDiagram-v2
    [*] --> task.start : "Agent/Player initiates"
    task.start --> task.output : "Ongoing logs"
    task.output --> task.output
    task.output --> task.finish : "Success/Failure"
    task.output --> task.complete : "Cleanup"
    task.finish --> [*]
```
- `task.start`: Contains `task_description` and `task_scope` (player vs corp ship) [client/app/src/types/messages.ts:44-54]().
- `task.output`: Contains the raw `text` stream from the agent [client/app/src/types/messages.ts:35-38]().
- `task.finish`: Final summary and status [client/app/src/types/messages.ts:56-66]().

Sources: [client/app/src/types/messages.ts:35-90]()

## Client-Side Event Handling

The `GameProvider` component is the central hub for event ingestion [client/app/src/GameContext.tsx:33](). It uses the `useRTVIClientEvent` hook to listen for `RTVIEvent.ServerMessage` [client/app/src/GameContext.tsx:132-135]().

**Event Processing Flow**
1. **Receive**: `useRTVIClientEvent` captures the message [client/app/src/GameContext.tsx:135]().
2. **Identify**: Extract `ship_id`, `player_id`, and `sector_id` using helper functions [client/app/src/GameContext.tsx:140-174]().
3. **Route**: Switch on `e.event` string.
4. **Dispatch**: Update Zustand store via `dispatchAction` or specific slice setters [client/app/src/GameContext.tsx:36]().

### Mapping Code Entities to UI Updates

This diagram shows how specific backend event types map to client-side store actions and UI components.

**Event-to-UI Mapping**
```mermaid
graph LR
    subgraph "BackendEvents"
        E_Move["movement.complete"]
        E_Trade["trade.executed"]
        E_Combat["combat.round_resolved"]
        E_Task["task.output"]
    end

    subgraph "ClientStore"
        S_Game["GameSlice<br/>(setShip, setSector)"]
        S_Combat["CombatSlice<br/>(applyRoundResolved)"]
        S_Task["TaskSlice<br/>(addTaskOutput)"]
    end

    subgraph "UIComponents"
        UI_Map["SectorMapFX"]
        UI_Ship["PlayerShipPanel"]
        UI_Combat["CombatResultsScreen"]
        UI_Log["TaskOutputStream"]
    end

    E_Move --> S_Game
    E_Trade --> S_Game
    E_Combat --> S_Combat
    E_Task --> S_Task

    S_Game --> UI_Map
    S_Game --> UI_Ship
    S_Combat --> UI_Combat
    S_Task --> UI_Log
```
Sources: [client/app/src/GameContext.tsx:132-210](), [client/app/src/stores/game.ts:9-15](), [client/app/src/types/actions.ts:8-135]()

## Event Summary Reference Table

| Event | Payload Type | Typical Recipient | Key Usage |
| :--- | :--- | :--- | :--- |
| `status.snapshot` | `StatusMessage` | Actor | Full state hydration [client/app/src/types/messages.ts:93-98]() |
| `port.update` | `PortUpdateMessage` | Sector | Update local market prices [client/app/src/types/messages.ts:141-143]() |
| `salvage.created` | `SalvageCreatedMessage` | Sector | Show wreckage in UI [client/app/src/types/messages.ts:193-207]() |
| `warp.purchase` | `WarpPurchaseMessage` | Actor | Update warp fuel levels [client/app/src/types/messages.ts:129-139]() |
| `map.local` | `MapLocalMessage` | Actor | Partial map knowledge update [client/app/src/types/messages.ts:111-120]() |

Sources: [client/app/src/types/messages.ts:1-310](), [deployment/supabase/functions/_shared/events.ts:142-257]()

---

# Page: RPC Methods Reference

# RPC Methods Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/event_query/index.ts](deployment/supabase/functions/event_query/index.ts)
- [deployment/supabase/functions/events_since/index.ts](deployment/supabase/functions/events_since/index.ts)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/functions/my_status/index.ts](deployment/supabase/functions/my_status/index.ts)
- [deployment/supabase/functions/purchase_fighters/index.ts](deployment/supabase/functions/purchase_fighters/index.ts)
- [deployment/supabase/functions/recharge_warp_power/index.ts](deployment/supabase/functions/recharge_warp_power/index.ts)
- [deployment/supabase/functions/salvage_collect/index.ts](deployment/supabase/functions/salvage_collect/index.ts)
- [deployment/supabase/functions/ship_purchase/index.ts](deployment/supabase/functions/ship_purchase/index.ts)
- [deployment/supabase/functions/ship_rename/index.ts](deployment/supabase/functions/ship_rename/index.ts)
- [deployment/supabase/functions/task_lifecycle/index.ts](deployment/supabase/functions/task_lifecycle/index.ts)
- [deployment/supabase/functions/tests/corp_ship_status_test.ts](deployment/supabase/functions/tests/corp_ship_status_test.ts)
- [deployment/supabase/functions/trade/index.ts](deployment/supabase/functions/trade/index.ts)
- [deployment/supabase/functions/transfer_warp_power/index.ts](deployment/supabase/functions/transfer_warp_power/index.ts)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)

</details>



This page documents all Remote Procedure Call (RPC) endpoints available in the Gradient Bang game server. These endpoints are implemented as Supabase Edge Functions and are the primary interface for game clients (web UI, voice bots, task agents) to execute game actions.

For information about events emitted by these methods, see [Event Catalog](#9.1). For database schema details, see [Database Tables Reference](#9.3). For AI agent-specific tool schemas, see [AI Tool Schema](#9.5).

---

## Overview

RPC methods in Gradient Bang are HTTP POST endpoints that accept JSON payloads and return JSON responses. All game actions—movement, trading, combat, corporation management—are executed through these methods. The system uses an asynchronous event-based pattern where RPC calls return immediately with confirmation, and actual state changes are communicated via events polled by clients.

### Key Characteristics

- **Stateless Edge Functions**: Each endpoint is a serverless TypeScript function deployed on Supabase.
- **Token Authentication**: All requests require an `Authorization: Bearer <token>` header, validated against the `EDGE_API_TOKEN` environment variable [deployment/supabase/functions/_shared/auth.ts:5-9]().
- **Rate Limiting**: Per-endpoint, per-character rate limits enforced via PostgreSQL `check_and_increment_rate_limit` [deployment/supabase/functions/_shared/pg_queries.ts:154-174]().
- **Actor Pattern**: Corporation ship actions require `actor_character_id` to identify which character initiated the action [deployment/supabase/functions/_shared/pg_queries.ts:240-256]().
- **Event-Driven Results**: RPC returns immediate success, while events deliver actual outcomes to prevent blocking on long-running processes like hyperspace jumps [deployment/supabase/functions/move/index.ts:152-157]().
- **Request ID Correlation**: Every request includes a `request_id` to match events to the initiating RPC call [deployment/supabase/functions/_shared/request.ts:135-145]().

---

## RPC Request/Response Pattern

The following diagram illustrates the lifecycle of an RPC call, from the client request to the eventual event delivery.

### Data Flow: Natural Language Space to Code Entity Space

```mermaid
sequenceDiagram
    participant Client ["Client (Web/Bot)"]
    participant EdgeFunction ["Edge Function<br/>(e.g. move/index.ts)"]
    participant PG ["PostgreSQL<br/>(via pg_queries.ts)"]
    participant EventSystem ["Event System<br/>(events.ts)"]
    
    Note over Client: User says "Move to sector 42"
    Client->>EdgeFunction: POST /move {to_sector: 42, request_id: "uuid"}
    EdgeFunction->>PG: pgLoadCharacterContext()
    EdgeFunction->>PG: pgStartHyperspace()
    EdgeFunction->>EventSystem: pgEmitCharacterEvent("movement.start")
    EdgeFunction-->>Client: {success: true, request_id: "uuid"}
    
    Note over EdgeFunction: Wait for BASE_MOVE_DELAY
    
    EdgeFunction->>PG: pgFinishHyperspace()
    EdgeFunction->>EventSystem: pgEmitMovementObservers("movement.complete")
    
    Client->>EdgeFunction: POST /events_since (Polling)
    EdgeFunction-->>Client: [ {event: "movement.complete", request_id: "uuid"} ]
    Note over Client: Update UI: "Arrived at Sector 42"
```

**Sources:** [deployment/supabase/functions/move/index.ts:75-162](), [deployment/supabase/functions/events_since/index.ts:120-167](), [deployment/supabase/functions/_shared/pg_queries.ts:44-63]()

---

## Common Request Parameters

All RPC methods accept the following standard parameters in their JSON payload, parsed by `parseJsonRequest` [deployment/supabase/functions/_shared/request.ts:50-70]().

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `character_id` | `string` | Yes | Character UUID executing the action. |
| `request_id` | `string` | No | Client-generated UUID for correlating events. Auto-generated if omitted [deployment/supabase/functions/_shared/request.ts:135-145](). |
| `actor_character_id` | `string` | No | For corporation ships: character initiating the action. Required for corp ships [deployment/supabase/functions/move/index.ts:111-114](). |
| `admin_override` | `boolean` | No | Bypass authorization checks (dev/testing only). Default: `false`. |
| `task_id` | `string` | No | AI task identifier for event tagging. Used by AI TaskAgents [deployment/supabase/functions/task_lifecycle/index.ts:58-62](). |
| `healthcheck` | `boolean` | No | If `true`, returns `{status: "ok"}` without executing action [deployment/supabase/functions/move/index.ts:101-106](). |

**Sources:** [deployment/supabase/functions/_shared/request.ts:1-150](), [deployment/supabase/functions/move/index.ts:108-137]()

---

## Authentication & Authorization

The system enforces a strict multi-layer check before executing any game logic.

### Authorization Logic Flow

```mermaid
flowchart TD
    Request["HTTP Request"]
    TokenCheck{"validateApiToken()"}
    RateLimit{"pgEnforceRateLimit()"}
    LoadCtx["pgLoadCharacterContext()"]
    ActorCheck{"pgEnsureActorAuthorization()"}
    Execute["Execute Logic"]
    
    Request-->TokenCheck
    TokenCheck-->|"Invalid"|Unauthorized["401 Unauthorized"]
    TokenCheck-->|"Valid"|RateLimit
    RateLimit-->|"Exceeded"|TooMany["429 Too Many Requests"]
    RateLimit-->|"OK"|LoadCtx
    LoadCtx-->ActorCheck
    ActorCheck-->|"Denied"|Forbidden["403 Forbidden"]
    ActorCheck-->|"Authorized"|Execute
```

**Sources:** [deployment/supabase/functions/_shared/auth.ts:14-25](), [deployment/supabase/functions/_shared/pg_queries.ts:154-174](), [deployment/supabase/functions/move/index.ts:231-245]()

### Actor Authorization Pattern

For corporation-owned ships, the `actor_character_id` parameter identifies which corporation member is executing the action. This is enforced in `pgEnsureActorAuthorization` [deployment/supabase/functions/_shared/pg_queries.ts:240-256]():

1. **Personal Ships**: `actor_character_id` must match `character_id`.
2. **Corporation Ships**: `actor_character_id` must be a member of the owning corporation.
3. **Admin Override**: Set `admin_override: true` to bypass checks (dev/testing).

---

## Core RPC Methods

### `move`
Moves a ship to an adjacent sector.
- **Endpoint:** `POST /functions/v1/move`
- **Behavior:** Validates destination, deducts warp power, and initiates hyperspace. After `BASE_MOVE_DELAY`, it updates the sector and emits arrival events [deployment/supabase/functions/move/index.ts:280-350]().

### `join`
Initializes a character session.
- **Endpoint:** `POST /functions/v1/join`
- **Behavior:** Loads character context, sets initial ship location (if new), and returns a full `status.snapshot` and `map.local` payload [deployment/supabase/functions/join/index.ts:198-210]().

### `trade`
Executes commodity transactions at ports.
- **Endpoint:** `POST /functions/v1/trade`
- **Behavior:** Calculates prices based on current port stock, updates ship cargo/credits, and records the transaction [deployment/supabase/functions/trade/index.ts:254-280]().

### `my_status`
Retrieves current ship and character state.
- **Endpoint:** `POST /functions/v1/my_status`
- **Behavior:** Returns a comprehensive snapshot of ship health, cargo, location, and character credits. Includes recovery logic for "stuck" hyperspace jumps [deployment/supabase/functions/my_status/index.ts:130-160]().

### `events_since`
Polls for new game events.
- **Endpoint:** `POST /functions/v1/events_since`
- **Behavior:** Returns events filtered by `character_id` or `corp_id` occurring after a specific `since_event_id` [deployment/supabase/functions/events_since/index.ts:151-167]().

### `list_user_ships`
Lists all ships accessible to a user.
- **Endpoint:** `POST /functions/v1/list_user_ships`
- **Behavior:** Returns personal ships and all corporation-owned ships the user is authorized to control [deployment/supabase/functions/list_user_ships/index.ts:115-166]().

---

## Performance Optimization: Direct SQL Access

High-frequency endpoints (Move, Join, Trade) bypass the standard Supabase REST API and use a direct PostgreSQL connection via the Deno Postgres client for lower latency [deployment/supabase/functions/_shared/pg_queries.ts:1-10]().

```mermaid
graph LR
    subgraph "Direct SQL Path (pg_queries.ts)"
        MoveEndpoint["move/index.ts"]
        JoinEndpoint["join/index.ts"]
        TradeEndpoint["trade/index.ts"]
        PgQueries["pg_queries.ts"]
        DB[("PostgreSQL")]
    end
    
    subgraph "REST API Path"
        OtherEndpoints["ship_purchase/etc."]
        SupaClient["SupabaseClient"]
        PostgREST["PostgREST API"]
    end
    
    MoveEndpoint --> PgQueries
    JoinEndpoint --> PgQueries
    TradeEndpoint --> PgQueries
    PgQueries --> DB
    
    OtherEndpoints --> SupaClient
    SupaClient --> PostgREST
    PostgREST --> DB
```

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:1-50](), [deployment/supabase/functions/move/index.ts:81-85](), [deployment/supabase/functions/trade/index.ts:116-120]()

---

## Rate Limiting Configuration

Rate limits are defined in `constants.ts` and enforced per-character per-endpoint [deployment/supabase/functions/_shared/pg_queries.ts:154-174]().

| Endpoint | Max Requests | Window (Seconds) |
|----------|--------------|------------------|
| `move` | 60 | 60 |
| `join` | 10 | 60 |
| `trade` | 30 | 60 |
| `my_status` | 30 | 60 |
| Default | 30 | 60 |

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:154-174](), [deployment/supabase/functions/_shared/constants.ts:8-10]()

---

# Page: Database Tables Reference

# Database Tables Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/functions/_shared/fedspace.ts](deployment/supabase/functions/_shared/fedspace.ts)
- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/character_create/index.ts](deployment/supabase/functions/character_create/index.ts)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/functions/user_character_create/index.ts](deployment/supabase/functions/user_character_create/index.ts)
- [deployment/supabase/migrations/20260220000000_quest_system.sql](deployment/supabase/migrations/20260220000000_quest_system.sql)
- [deployment/supabase/migrations/20260221000000_sparrow_starter_ship.sql](deployment/supabase/migrations/20260221000000_sparrow_starter_ship.sql)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)
- [deployment/supabase/migrations/20260326000000_add_parhelion_seeker.sql](deployment/supabase/migrations/20260326000000_add_parhelion_seeker.sql)
- [deployment/supabase/migrations/20260327000000_ship_descriptions.sql](deployment/supabase/migrations/20260327000000_ship_descriptions.sql)
- [deployment/supabase/migrations/20260327010000_ship_balance_adjustments.sql](deployment/supabase/migrations/20260327010000_ship_balance_adjustments.sql)
- [docs/ship-descriptions.md](docs/ship-descriptions.md)

</details>



This page documents the PostgreSQL database schema used by Gradient Bang. The schema is organized into core gameplay tables, trading/combat tables, corporation tables, and the event-driven quest and distribution systems.

## Database Architecture Overview

Gradient Bang uses PostgreSQL as its primary data store, accessed via two patterns:
- **Direct SQL** via `pg_queries.ts` for latency-sensitive operations like movement and joining.
- **Supabase Client API** for most other high-level operations.

```mermaid
graph TB
    [EdgeFunctions] --> [PgQueries]
    [EdgeFunctions] --> [SupabaseClient]
    
    subgraph "Code Entity Space"
        [EdgeFunctions]
        [PgQueries]
        [SupabaseClient]
    end

    subgraph "Database Space (PostgreSQL)"
        [PostgreSQL] --> [CoreTables]
        [PostgreSQL] --> [GameplayTables]
        [PostgreSQL] --> [CorpTables]
        [PostgreSQL] --> [EventTables]
    end
    
    [PgQueries] -->|"Direct SQL (Deno Postgres)"| [PostgreSQL]
    [SupabaseClient] -->|"PostgREST API"| [PostgreSQL]
    
    [CoreTables]:::table
    [GameplayTables]:::table
    [CorpTables]:::table
    [EventTables]:::table

    classDef table font-family:monospace;
```

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:1-7](), [deployment/supabase/functions/move/index.ts:75-84]()

---

## Core Gameplay Tables

### `characters` Table
Stores player character data, including credentials, map knowledge, and current ship assignment.

| Column | Type | Description |
|--------|------|-------------|
| `character_id` | UUID | Primary key (linked to `auth.users`) |
| `name` | TEXT | Unique character display name |
| `current_ship_id` | UUID | FK → `ship_instances.ship_id` |
| `credits_in_megabank` | BIGINT | Banked credits (safe from ship destruction) |
| `map_knowledge` | JSONB | Personal sector visit history and snapshots |
| `player_metadata` | JSONB | Metadata like `player_type` (human/bot) |
| `corporation_id` | UUID | FK → `corporations.id` |
| `last_active` | TIMESTAMPTZ | Updated on every RPC call |

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:180-209](), [deployment/supabase/functions/user_character_create/index.ts:195-208]()

### `ship_instances` Table
Individual ship instances with ownership tracking, location, and resource state.

| Column | Type | Description |
|--------|------|-------------|
| `ship_id` | UUID | Primary key |
| `owner_type` | TEXT | `character`, `corporation`, or `unowned` |
| `owner_character_id` | UUID | FK → `characters` (if personal ship) |
| `owner_corporation_id` | UUID | FK → `corporations` (if corp ship) |
| `ship_type` | TEXT | FK → `ship_definitions` |
| `current_sector` | INTEGER | Current sector ID in the universe |
| `in_hyperspace` | BOOLEAN | True during movement delay |
| `credits` | BIGINT | Credits stored in the ship's hold |
| `cargo_qf` | INTEGER | Quantum Foam (QF) inventory |
| `cargo_ro` | INTEGER | Retro Organics (RO) inventory |
| `cargo_ns` | INTEGER | Neuro Symbolics (NS) inventory |
| `current_warp_power`| INTEGER | Movement fuel/energy |

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:211-236](), [deployment/supabase/functions/character_create/index.ts:223-247]()

### `ship_definitions` Table
Static data for ship classes, defining base stats and costs.

| Column | Type | Description |
|--------|------|-------------|
| `ship_type` | TEXT | Primary key (e.g., `sparrow_scout`) |
| `display_name` | TEXT | Human-readable name |
| `warp_power_capacity`| INTEGER | Max fuel |
| `cargo_holds` | INTEGER | Total cargo capacity |
| `shields` | INTEGER | Max shield capacity |
| `fighters` | INTEGER | Max fighter capacity |
| `purchase_price` | INTEGER | Cost at Mega-Ports |

**Sources:** [deployment/supabase/functions/user_character_create/index.ts:65-70](), [deployment/supabase/migrations/20260327010000_ship_balance_adjustments.sql:1-20]()

### `universe_structure` Table
Static universe topology defining sectors and warp connections.

| Column | Type | Description |
|--------|------|-------------|
| `sector_id` | INTEGER | Primary key |
| `region` | TEXT | Region name (e.g., "Federation Space") |
| `warps` | JSONB | Array of `WarpEdge` objects (to, two_way, hyperlane) |

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:136-141](), [deployment/supabase/functions/_shared/map.ts:126-149]()

---

## Quest System Tables
The quest system uses a Postgres-native trigger to evaluate player progress against emitted events.

### `quest_definitions` and `quest_step_definitions`
| Table | Column | Description |
|-------|--------|-------------|
| `quest_definitions` | `code` | Unique string ID (e.g., "tutorial_1") |
| `quest_step_definitions`| `eval_type` | `count`, `count_filtered`, `aggregate`, `unique_count` |
| `quest_step_definitions`| `event_types`| Array of events that trigger this step |
| `quest_step_definitions`| `target_value`| Numerical goal for step completion |

**Sources:** [deployment/supabase/migrations/20260220000000_quest_system.sql:12-43]()

### `player_quests` and `player_quest_steps`
Tracks the actual progress of a specific character through a quest.
- `player_quest_steps` stores `current_value` and `unique_values` (used for "Discover X unique sectors" quests).
- `quest_progress_events` acts as an idempotency log to prevent double-counting events during high-concurrency processing.

**Sources:** [deployment/supabase/migrations/20260220000000_quest_system.sql:58-96]()

---

## Gameplay & Trading Tables

### `ports` Table
Trading ports with dynamic pricing parameters.

| Column | Type | Description |
|--------|------|-------------|
| `port_id` | INTEGER | Primary key |
| `port_code` | TEXT | 3-char code (e.g., "BBB", "SSB") |
| `stock_qf/ro/ns` | INTEGER | Current inventory levels |
| `max_qf/ro/ns` | INTEGER | Inventory capacity limits |

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:23-23](), [deployment/supabase/functions/list_user_ships/index.ts:203-207]()

### `events` and `event_recipients`
The backbone of the event-driven architecture.
- `events`: Stores the `payload`, `event_type`, and `request_id`.
- `event_recipients`: Maps an event to a `character_id` with a `reason` (e.g., `sector_snapshot`, `garrison_owner`).

```mermaid
graph LR
    subgraph "Natural Language Space"
        [PlayerAction] --> [GameEvent]
    end

    subgraph "Code Entity Space"
        [PlayerAction] --> [pgEmitCharacterEvent]
        [pgEmitCharacterEvent] --> [events_table]
        [pgEmitCharacterEvent] --> [event_recipients_table]
        [AsyncGameClient] -->|"Polls"| [event_recipients_table]
    end

    [events_table]:::table
    [event_recipients_table]:::table
    classDef table font-family:monospace;
```

**Sources:** [deployment/supabase/functions/_shared/events.ts:45-105](), [deployment/supabase/functions/_shared/observers.ts:138-148]()

---

## Data Flow: Movement & Observation
When a character moves, the database is updated and multiple events are generated for observers.

```mermaid
sequenceDiagram
    participant C as [move/index.ts]
    participant DB as PostgreSQL
    participant OBS as [_shared/observers.ts]
    
    C->>DB: pgLoadCharacterContext()
    C->>DB: pgStartHyperspace()
    C->>OBS: emitMovementObservers()
    Note over OBS: Calls listSectorObservers()
    OBS->>DB: INSERT INTO events (character.moved)
    OBS->>DB: INSERT INTO event_recipients (for occupants)
    C->>DB: pgFinishHyperspace()
    C->>DB: pgMarkSectorVisited()
```

**Sources:** [deployment/supabase/functions/move/index.ts:188-203](), [deployment/supabase/functions/_shared/movement.ts:30-101](), [deployment/supabase/functions/_shared/observers.ts:111-149]()

---

## Implementation Details

### BigInt Conversion
Deno Postgres returns `BigInt` for `int8` columns. The `convertBigInts` helper recursively converts these to standard numbers for JSON compatibility before returning data to the client.
**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:29-50]()

### Universe Configuration
The `universe_config` table (ID 1) stores global metadata like `mega_port_sectors` and `fedspace_sectors`. This is cached in memory for 30 seconds (`META_CACHE_TTL_MS`) to reduce DB load during high-frequency operations.
**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:63-65](), [deployment/supabase/functions/_shared/pg_queries.ts:108-118]()

### Rate Limiting
Rate limits are enforced via the `check_and_increment_rate_limit` SQL function, which tracks attempts per `character_id` and `endpoint` over a sliding time window defined in `RATE_LIMITS`.
**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:154-174]()

---

# Page: Configuration & Environment Variables

# Configuration & Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [client/README.md](client/README.md)
- [client/app/env.example](client/app/env.example)
- [client/app/src/components/primitives/DropdownMenu.tsx](client/app/src/components/primitives/DropdownMenu.tsx)
- [client/app/src/components/views/ViewContainer.tsx](client/app/src/components/views/ViewContainer.tsx)
- [client/app/src/main.tsx](client/app/src/main.tsx)
- [client/app/vite.config.ts](client/app/vite.config.ts)
- [deployment/supabase/functions/eval_webhook/index.ts](deployment/supabase/functions/eval_webhook/index.ts)
- [deployment/supabase/functions/eval_webhook/seeds/_shared_players.ts](deployment/supabase/functions/eval_webhook/seeds/_shared_players.ts)
- [deployment/supabase/functions/eval_webhook/seeds/alpha_sparrow.ts](deployment/supabase/functions/eval_webhook/seeds/alpha_sparrow.ts)
- [deployment/supabase/functions/eval_webhook/seeds/beta_kestrel.ts](deployment/supabase/functions/eval_webhook/seeds/beta_kestrel.ts)
- [deployment/supabase/functions/eval_webhook/seeds/delta_fleet.ts](deployment/supabase/functions/eval_webhook/seeds/delta_fleet.ts)
- [deployment/supabase/functions/eval_webhook/seeds/epsilon_corp.ts](deployment/supabase/functions/eval_webhook/seeds/epsilon_corp.ts)
- [deployment/supabase/functions/eval_webhook/seeds/gamma_explorer.ts](deployment/supabase/functions/eval_webhook/seeds/gamma_explorer.ts)
- [deployment/supabase/functions/eval_webhook/seeds/orion_vale.ts](deployment/supabase/functions/eval_webhook/seeds/orion_vale.ts)
- [deployment/supabase/functions/eval_webhook/seeds/phi_trader.ts](deployment/supabase/functions/eval_webhook/seeds/phi_trader.ts)
- [env.bot.example](env.bot.example)
- [env.supabase.example](env.supabase.example)
- [src/gradientbang/utils/llm_factory.py](src/gradientbang/utils/llm_factory.py)
- [src/gradientbang/utils/openai_responses_llm.py](src/gradientbang/utils/openai_responses_llm.py)
- [tests/unit/test_llm_factory_minimax.py](tests/unit/test_llm_factory_minimax.py)

</details>



This page documents all configuration files, environment variables, and startup parameters used across the Gradient Bang system. Configuration is divided into three primary contexts: **Backend (Supabase)**, **AI Bots (Pipecat)**, and **Frontend (React)**.

For deployment procedures and infrastructure setup, see [Deployment](#8.5). For bot-specific pipeline configuration, see [Pipecat Pipeline Configuration](#5.5).

---

## Configuration File Overview

Gradient Bang uses multiple `.env` files to separate concerns across development and production environments:

| File | Purpose | Used By | Created During |
|------|---------|---------|----------------|
| `.env.supabase` | Local Supabase stack configuration | Backend development | [env.supabase.example:1-22]() |
| `.env.bot` | Bot service configuration (API keys, LLM models) | Pipecat agent | [env.bot.example:1-60]() |
| `client/app/.env` | Frontend build configuration | Vite build process | [client/app/env.example:1-8]() |
| `client/app/src/settings.json` | Hardcoded runtime overrides | Frontend client | [client/README.md:87-87]() |

**Sources:** [env.supabase.example:1-22](), [env.bot.example:1-60](), [client/app/env.example:1-8](), [client/README.md:87-87]()

---

## Environment Variable Categories

### Backend Configuration (Supabase)

#### Title: Backend Environment Variable Resolution

```mermaid
flowchart TB
    subgraph "Local Development"
        LocalEnv[".env.supabase"]
        LocalSupabase["supabase start"]
        LocalFunctions["supabase functions serve"]
    end
    
    subgraph "Production"
        CloudEnv[".env.cloud"]
        SupabaseSecrets["supabase secrets set"]
        EdgeFunctions["Deployed Edge Functions"]
    end
    
    subgraph "Required Variables"
        SUPABASE_URL["SUPABASE_URL"]
        ANON_KEY["SUPABASE_ANON_KEY"]
        SERVICE_KEY["SUPABASE_SERVICE_ROLE_KEY"]
        POOLER["POSTGRES_POOLER_URL"]
        EDGE_TOKEN["EDGE_API_TOKEN"]
    end
    
    LocalEnv --> LocalSupabase
    LocalEnv --> LocalFunctions
    CloudEnv --> SupabaseSecrets
    SupabaseSecrets --> EdgeFunctions
    
    LocalFunctions --> SUPABASE_URL
    LocalFunctions --> ANON_KEY
    LocalFunctions --> SERVICE_KEY
    LocalFunctions --> POOLER
    LocalFunctions --> EDGE_TOKEN
    
    EdgeFunctions --> SUPABASE_URL
    EdgeFunctions --> ANON_KEY
    EdgeFunctions --> SERVICE_KEY
    EdgeFunctions --> POOLER
    EdgeFunctions --> EDGE_TOKEN
```

**Sources:** [CLAUDE.md:36-41](), [env.supabase.example:1-5]()

#### Core Backend Variables

| Variable | Purpose | Required | Default | Example |
|----------|---------|----------|---------|---------|
| `SUPABASE_URL` | Supabase project base URL | Yes | None | `http://127.0.0.1:54321` |
| `SUPABASE_ANON_KEY` | Public anonymous key for client auth | Yes | None | Generated by Supabase |
| `SUPABASE_SERVICE_ROLE_KEY` | Admin key for database access | Yes | None | Generated by Supabase |
| `POSTGRES_POOLER_URL` | PostgreSQL connection string | Yes | None | `postgresql://postgres:postgres@db:5432/postgres` |
| `EDGE_API_TOKEN` | Custom token for RPC authorization | Yes | None | Shared secret for edge functions |

The backend resolves these variables at edge function startup. Local development uses `npx supabase functions serve` with the `--env-file .env.supabase` flag [CLAUDE.md:39-39]().

**Sources:** [env.supabase.example:1-5](), [CLAUDE.md:39-39]()

#### Gameplay Tuning Variables

The backend environment also controls core game mechanics and balance:

| Variable | Purpose | Default |
|----------|---------|---------|
| `MOVE_DELAY_SCALE` | Multiplier for movement cooldowns | `0.25` |
| `CHARACTER_SPAWN_MP_DISTANCE` | Distance from Mega-Ports for new spawns | `8` |
| `CHARACTER_STARTING_CREDITS` | Initial balance for new players | `12000` |
| `CHARACTER_SKIP_AUTO_QUESTS` | If "true", skips tutorial/auto-quests | Unset |
| `EVAL_WEBHOOK_ENABLED` | Enables the `eval_webhook` endpoint | Unset |

**Sources:** [env.supabase.example:11-17]()

---

### Bot Configuration (Pipecat Agent)

#### Title: Bot Configuration & LLM Factory Resolution

```mermaid
flowchart TB
    subgraph "Configuration Sources"
        EnvBot[".env.bot"]
        EnvVars["System Environment"]
    end
    
    subgraph "LLM Factory (llm_factory.py)"
        LLM_Config["LLMServiceConfig"]
        Provider_Res["LLMProvider Enum"]
        API_Key_Res["_get_api_key()"]
    end
    
    subgraph "Code Entities"
        BotClass["bot.py:MainAgent"]
        VoiceAgent["VoiceAgent"]
        TaskAgent["TaskAgent"]
        UIAgent["UIAgent"]
    end
    
    EnvBot --> LLM_Config
    EnvVars --> LLM_Config
    
    LLM_Config --> Provider_Res
    LLM_Config --> API_Key_Res
    
    Provider_Res --> VoiceAgent
    Provider_Res --> TaskAgent
    Provider_Res --> UIAgent
    
    VoiceAgent --> BotClass
```

**Sources:** [src/gradientbang/utils/llm_factory.py:72-121](), [env.bot.example:1-60](), [CLAUDE.md:20-29]()

#### Required Bot API Keys

| Variable | Purpose | Used By |
|----------|---------|---------|
| `DEEPGRAM_API_KEY` | Speech-to-text service | STT Pipeline |
| `CARTESIA_API_KEY` | Text-to-speech service | TTS Pipeline |
| `ANTHROPIC_API_KEY` | Claude LLM access | `LLMProvider.ANTHROPIC` |
| `GOOGLE_API_KEY` | Gemini LLM access | `LLMProvider.GOOGLE` |
| `OPENAI_API_KEY` | GPT LLM access | `LLMProvider.OPENAI` |
| `MINIMAX_API_KEY` | MiniMax LLM access | `LLMProvider.MINIMAX` |

**Sources:** [env.bot.example:1-6](), [src/gradientbang/utils/llm_factory.py:138-143]()

#### LLM Provider Configuration

The bot uses a factory pattern to configure different models for specific roles via `LLMServiceConfig` [src/gradientbang/utils/llm_factory.py:97-121]():

| Variable | Role | Default |
|----------|------|---------|
| `VOICE_LLM_PROVIDER` | VoiceAgent (pipeline) | `openai` |
| `VOICE_LLM_MODEL` | VoiceAgent | `gpt-4.1-2025-04-14` |
| `TASK_LLM_PROVIDER` | TaskAgent (thinking) | `openai` |
| `TASK_LLM_MODEL` | TaskAgent | `gpt-5.2-2025-12-11` |
| `TASK_LLM_THINKING_BUDGET` | TaskAgent reasoning budget | `2048` |
| `UI_AGENT_LLM_PROVIDER` | UIAgent (UI control) | `google` |
| `UI_AGENT_LLM_MODEL` | UIAgent | `gemini-2.5-flash` |

**Sources:** [env.bot.example:32-49](), [src/gradientbang/utils/llm_factory.py:7-23]()

#### Bot Operational Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `LOCAL_API_POSTGRES_URL` | Supabase pooler URL for direct DB access | Unset (uses HTTP) |
| `TASK_AGENT_TIMEOUT` | Max task lifetime in seconds | `1800` |
| `CONTEXT_SUMMARIZATION_MESSAGE_LIMIT` | Messages before auto-summarization | `200` |
| `BOT_IDLE_REPORT_ENABLED` | Toggle idle task status reports | `1` |
| `TOKEN_USAGE_LOG` | CSV path for token metrics | `logs/token_usage.csv` |

**Sources:** [env.bot.example:15-55]()

---

### Frontend Configuration (React Client)

#### Title: Client Runtime Configuration

```mermaid
flowchart LR
    subgraph "Build Time (Vite)"
        EnvLocal[".env"]
        ViteConfig["vite.config.ts"]
    end
    
    subgraph "Runtime (Browser)"
        QueryStrings["URLSearchParams"]
        LocalStorage["LocalStorage"]
        MainTSX["main.tsx"]
    end
    
    subgraph "Application State"
        BotConfig["useGameStore: botConfig"]
        Transport["Transport Instance"]
    end
    
    EnvLocal --> ViteConfig
    ViteConfig --> MainTSX
    QueryStrings --> MainTSX
    LocalStorage --> MainTSX
    
    MainTSX --> BotConfig
    MainTSX --> Transport
```

**Sources:** [client/app/src/main.tsx:41-82](), [client/app/vite.config.ts:12-43]()

#### Client Build Variables (`.env`)

| Variable | Purpose | Default |
|----------|---------|---------|
| `VITE_SERVER_URL` | Supabase edge functions base URL | `http://localhost:54321/functions/v1` |
| `VITE_PIPECAT_TRANSPORT` | Default WebRTC transport | `smallwebrtc` |
| `VITE_BOT_URL` | Dev-only. Local bot base URL | Unset |
| `VITE_MAINTENANCE_MODE` | Toggle maintenance screen | `0` |
| `VITE_SERVER_LEADERBOARD_ENDPOINT` | Path to leaderboard function | `/leaderboard_resources` |

**Sources:** [client/app/env.example:1-8](), [client/app/src/main.tsx:21-22]()

#### Dynamic Startup Parameters

The client can override configuration via URL query strings:
- `?transport=smallwebrtc|daily`: Overrides `VITE_PIPECAT_TRANSPORT` [client/app/src/main.tsx:42-43]().
- `?server=...`: Overrides `VITE_SERVER_URL` [client/app/src/main.tsx:45-48]().

---

## Technical Implementation

### Maintenance Mode
The client implements a `maintenanceMode` check using `import.meta.env.VITE_MAINTENANCE_MODE`. If enabled, it renders a full-screen maintenance message and blocks application initialization [client/app/src/main.tsx:21-22](), [client/app/src/main.tsx:147-167]().

### Local Pooler Mode
If `LOCAL_API_POSTGRES_URL` is set in the bot environment, the bot is configured to run edge functions locally inside the bot container to eliminate network overhead between the agent and the Supabase API [env.bot.example:12-15]().

### Weave Observability
Both the bot and Supabase edge functions support Weights & Biases (W&B) Weave for span-based tracing. This is enabled by setting `WANDB_API_KEY` and `WEAVE_PROJECT` [env.bot.example:57-60](), [env.supabase.example:20-22]().

**Sources:** [env.bot.example:12-60](), [env.supabase.example:20-22](), [client/app/src/main.tsx:21-167]()

---

# Page: AI Tool Schema

# AI Tool Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gradientbang/pipecat_server/subagents/task_agent.py](src/gradientbang/pipecat_server/subagents/task_agent.py)
- [src/gradientbang/pipecat_server/subagents/voice_agent.py](src/gradientbang/pipecat_server/subagents/voice_agent.py)
- [src/gradientbang/prompts/agents/voice_agent.md](src/gradientbang/prompts/agents/voice_agent.md)
- [src/gradientbang/prompts/base/how_to_load_info.md](src/gradientbang/prompts/base/how_to_load_info.md)
- [src/gradientbang/prompts/fragments/map_legend.md](src/gradientbang/prompts/fragments/map_legend.md)
- [src/gradientbang/tools/__init__.py](src/gradientbang/tools/__init__.py)
- [src/gradientbang/tools/schemas.py](src/gradientbang/tools/schemas.py)
- [src/gradientbang/utils/api_client.py](src/gradientbang/utils/api_client.py)
- [src/gradientbang/utils/prompt_loader.py](src/gradientbang/utils/prompt_loader.py)
- [src/gradientbang/utils/summary_formatters.py](src/gradientbang/utils/summary_formatters.py)
- [src/gradientbang/utils/supabase_client.py](src/gradientbang/utils/supabase_client.py)
- [tests/integration/test_task_e2e.py](tests/integration/test_task_e2e.py)
- [tests/unit/test_summary_formatters.py](tests/unit/test_summary_formatters.py)
- [tests/unit/test_task_agent.py](tests/unit/test_task_agent.py)
- [tests/unit/test_voice_agent.py](tests/unit/test_voice_agent.py)

</details>



This page documents the complete list of tools available to AI agents in Gradient Bang. These tools enable both the voice bot (`VoiceAgent`) and task agents (`TaskAgent`) to interact with the game world through function calling. Each tool corresponds to a game action and follows specific execution patterns for async event-driven gameplay.

---

## Tool Execution Patterns

### Async vs Sync Tools

All tools in Gradient Bang follow one of two execution patterns:

**Async Pattern** (majority of tools):
1. Tool function is called and returns `{"status": "Executed."}` immediately [src/gradientbang/pipecat_server/subagents/task_agent.py:9-12]().
2. The server processes the request and emits a game event (e.g., `movement.complete`) [src/gradientbang/pipecat_server/subagents/task_agent.py:11-12]().
3. The agent receives the event via WebSocket or Bus [src/gradientbang/pipecat_server/subagents/task_agent.py:12-13]().
4. Event data is added to the LLM context to inform the next inference [src/gradientbang/pipecat_server/subagents/task_agent.py:13-14]().

**Sync Pattern** (informational queries):
1. The tool result contains the actual data (e.g., `plot_course` returns the path) [src/gradientbang/pipecat_server/subagents/task_agent.py:130-134]().
2. These events are often skipped in the LLM context append phase to avoid duplication [src/gradientbang/pipecat_server/subagents/task_agent.py:130-134]().

### Async Completion Event Mapping

The following diagram bridges "Natural Language Space" (the agent's intent) to "Code Entity Space" (the `FunctionSchema` and the resulting `event_name`).

```mermaid
graph TB
    subgraph "Natural Language Intent"
        move_intent["'Move to sector 42'"]
        trade_intent["'Buy 10 Quantum Foam'"]
        status_intent["'Check my ship status'"]
    end

    subgraph "Code Entity: FunctionSchema"
        MOVE_SCHEMA["MOVE [src/gradientbang/tools/schemas.py:11-21]"]
        TRADE_SCHEMA["TRADE [src/gradientbang/tools/schemas.py:105-136]"]
        MY_STATUS_SCHEMA["MY_STATUS [src/gradientbang/tools/schemas.py:202-206]"]
    end

    subgraph "Code Entity: ASYNC_TOOL_COMPLETIONS"
        MOVE_EV["movement.complete [src/gradientbang/pipecat_server/subagents/task_agent.py:99]"]
        TRADE_EV["trade.executed [src/gradientbang/pipecat_server/subagents/task_agent.py:102]"]
        STATUS_EV["status.snapshot [src/gradientbang/pipecat_server/subagents/task_agent.py:101]"]
    end

    move_intent --> MOVE_SCHEMA
    trade_intent --> TRADE_SCHEMA
    status_intent --> MY_STATUS_SCHEMA

    MOVE_SCHEMA -- "Emits" --> MOVE_EV
    TRADE_SCHEMA -- "Emits" --> TRADE_EV
    MY_STATUS_SCHEMA -- "Emits" --> STATUS_EV
```

Sources: [src/gradientbang/pipecat_server/subagents/task_agent.py:98-120](), [src/gradientbang/tools/schemas.py:11-206]()

---

## Tool Categories & Schemas

### Navigation Tools

| Tool Name | Parameters | Description |
|-----------|------------|-------------|
| `move` | `to_sector` (int) | Move ship to an adjacent sector [src/gradientbang/tools/schemas.py:11-21](). |
| `plot_course` | `to_sector` (int), `from_sector?` (int) | Calculate shortest path [src/gradientbang/tools/schemas.py:23-42](). |
| `local_map_region`| `center_sector?`, `max_hops?`, `max_sectors?` | Get local awareness/visited sectors [src/gradientbang/tools/schemas.py:51-75](). |
| `path_with_region`| `to_sector`, `region_hops?` | Get path plus surrounding context [src/gradientbang/tools/schemas.py:77-101](). |

### Trading & Economy Tools

| Tool Name | Parameters | Description |
|-----------|------------|-------------|
| `trade` | `commodity`, `quantity`, `trade_type` | Buy/sell commodities at a port [src/gradientbang/tools/schemas.py:105-136](). |
| `list_known_ports`| `max_hops?`, `port_type?`, `commodity?` | Find ports for trading [src/gradientbang/tools/schemas.py:138-173](). |
| `bank_deposit` | `amount` | Move credits to bank [src/gradientbang/tools/schemas.py:348-356](). |
| `bank_withdraw` | `amount` | Move credits from bank [src/gradientbang/tools/schemas.py:358-366](). |
| `transfer_credits`| `to_ship_id`, `amount` | Send credits to another ship [src/gradientbang/tools/schemas.py:368-380](). |

### Combat & Defense Tools

| Tool Name | Parameters | Description |
|-----------|------------|-------------|
| `combat_initiate` | `target_ship_id?`, `target_garrison_id?` | Start a combat encounter [src/gradientbang/tools/schemas.py:440-455](). |
| `combat_action` | `combat_id`, `action`, `target_id?` | Submit action (attack, flee, etc.) [src/gradientbang/tools/schemas.py:457-511](). |
| `place_fighters` | `amount`, `mode?`, `toll_amount?` | Deploy a garrison [src/gradientbang/tools/schemas.py:270-302](). |

Sources: [src/gradientbang/tools/schemas.py:11-511]()

---

## Tool Calling Flow

The following diagram illustrates the data flow from a tool call to its async completion, specifically highlighting how `VoiceAgent` and `TaskAgent` coordinate.

```mermaid
sequenceDiagram
    participant LLM as "LLM (Gemini/Claude)"
    participant VA as "VoiceAgent [src/gradientbang/pipecat_server/subagents/voice_agent.py]"
    participant Bus as "AgentBus [src/gradientbang/subagents/bus.py]"
    participant TA as "TaskAgent [src/gradientbang/pipecat_server/subagents/task_agent.py]"
    participant GC as "AsyncGameClient [src/gradientbang/utils/api_client.py]"

    LLM->>VA: Tool Call: start_task("Trade at BBS")
    VA->>Bus: BusTaskRequestMessage
    Bus->>TA: on_task_request
    TA->>LLM: (Internal) Planning
    LLM->>TA: Tool Call: trade(commodity="QF", quantity=10)
    TA->>GC: trade(...)
    GC-->>TA: {"status": "Executed.", "request_id": "req-123"}
    Note over TA: Defer inference [src/gradientbang/pipecat_server/subagents/task_agent.py:15-18]
    GC->>Bus: BusGameEventMessage (trade.executed, request_id="req-123")
    Bus->>TA: process_frame(BusGameEventMessage)
    TA->>LLM: Append trade result to context
    TA->>LLM: LLMRunFrame
```

Sources: [src/gradientbang/pipecat_server/subagents/task_agent.py:1-18](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:53-54](), [src/gradientbang/subagents/bus.py:1-50]()

---

## Agent-Specific Tool Restrictions

Not all agents have access to all tools. Access is controlled during tool registration.

### TaskAgent Restrictions
* **Player-Only Tools**: Tools like `sell_ship` and `bank_withdraw` are restricted to player-controlled ships only; corporation-owned ships (automated by a `TaskAgent`) cannot execute these [src/gradientbang/pipecat_server/subagents/task_agent.py:88-94]().
* **Meta Tools**: `TaskAgent` does not have access to `start_task`, `stop_task`, or `steer_task` [tests/unit/test_task_agent.py:104-108]().
* **Corporation Tools**: `join_corporation` and `kick_corporation_member` are voice-only because they require a UI confirmation flow [src/gradientbang/tools/__init__.py:133-135]().

### VoiceAgent Capabilities
* **Task Management**: `VoiceAgent` is the primary interface for `start_task`, `stop_task`, `steer_task`, and `query_task_progress` [tests/unit/test_voice_agent.py:48-58]().
* **Direct UI Control**: Can call tools to change client UI state (e.g., `load_game_info`) [src/gradientbang/prompts/agents/voice_agent.md:62]().
* **Confirmation Flow**: `VoiceAgent` handles `confirm_action` for high-stakes operations [src/gradientbang/prompts/agents/voice_agent.md:47-54]().

Sources: [src/gradientbang/pipecat_server/subagents/task_agent.py:88-94](), [tests/unit/test_task_agent.py:104-108](), [tests/unit/test_voice_agent.py:48-58](), [src/gradientbang/tools/__init__.py:133-135]()

---

## Event Correlation & Hallucination Prevention

To prevent agents from hallucinating results before the server has finished processing an action, the system uses the **Async Tool Pattern**.

1. **Inference Gate**: `TaskAgent` uses `ASYNC_TOOL_COMPLETIONS` to identify which tools require waiting for an event [src/gradientbang/pipecat_server/subagents/task_agent.py:98-120]().
2. **Request ID Tracking**: When a tool is called, the `request_id` returned by the `AsyncGameClient` is tracked [src/gradientbang/pipecat_server/subagents/voice_agent.py:123-124]().
3. **Deferred Inference**: If a tool is in the async list, the agent suppresses the next `LLMRunFrame` until a `BusGameEventMessage` with a matching `request_id` arrives [src/gradientbang/pipecat_server/subagents/task_agent.py:16-18]().
4. **Timeouts**: If the expected event does not arrive within `ASYNC_COMPLETION_TIMEOUT` (default 5.0s), the agent proceeds to avoid getting stuck [src/gradientbang/pipecat_server/subagents/task_agent.py:83]().

Sources: [src/gradientbang/pipecat_server/subagents/task_agent.py:15-120](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:123-124]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [client/app/.ladle/components.tsx](client/app/.ladle/components.tsx)
- [client/app/src/GameContext.tsx](client/app/src/GameContext.tsx)
- [client/app/src/components/MapZoomControls.tsx](client/app/src/components/MapZoomControls.tsx)
- [client/app/src/components/SectorMap.tsx](client/app/src/components/SectorMap.tsx)
- [client/app/src/components/panels/BigMapPanel.tsx](client/app/src/components/panels/BigMapPanel.tsx)
- [client/app/src/components/panels/MiniMapPanel.tsx](client/app/src/components/panels/MiniMapPanel.tsx)
- [client/app/src/components/screens/ScreenContainer.tsx](client/app/src/components/screens/ScreenContainer.tsx)
- [client/app/src/fx/map/SectorMapFX.tsx](client/app/src/fx/map/SectorMapFX.tsx)
- [client/app/src/stores/game.ts](client/app/src/stores/game.ts)
- [client/app/src/stores/mapSlice.ts](client/app/src/stores/mapSlice.ts)
- [client/app/src/stories/game.stories.tsx](client/app/src/stories/game.stories.tsx)
- [client/app/src/stories/map.stories.tsx](client/app/src/stories/map.stories.tsx)
- [client/app/src/stories/panels.stories.tsx](client/app/src/stories/panels.stories.tsx)
- [client/app/src/types/actions.ts](client/app/src/types/actions.ts)
- [client/app/src/types/constants.ts](client/app/src/types/constants.ts)
- [client/app/src/types/global.d.ts](client/app/src/types/global.d.ts)
- [client/app/src/types/messages.ts](client/app/src/types/messages.ts)
- [client/app/src/utils/map.ts](client/app/src/utils/map.ts)
- [deployment/supabase/functions/_shared/combat_events.ts](deployment/supabase/functions/_shared/combat_events.ts)
- [deployment/supabase/functions/_shared/combat_finalization.ts](deployment/supabase/functions/_shared/combat_finalization.ts)
- [deployment/supabase/functions/_shared/combat_resolution.ts](deployment/supabase/functions/_shared/combat_resolution.ts)
- [deployment/supabase/functions/_shared/combat_state.ts](deployment/supabase/functions/_shared/combat_state.ts)
- [deployment/supabase/functions/_shared/combat_types.ts](deployment/supabase/functions/_shared/combat_types.ts)
- [deployment/supabase/functions/_shared/version.ts](deployment/supabase/functions/_shared/version.ts)
- [deployment/supabase/functions/combat_action/index.ts](deployment/supabase/functions/combat_action/index.ts)
- [deployment/supabase/functions/tests/combat_test.ts](deployment/supabase/functions/tests/combat_test.ts)
- [pyproject.toml](pyproject.toml)
- [src/gradientbang/__init__.py](src/gradientbang/__init__.py)
- [src/gradientbang/pipecat_server/bot.py](src/gradientbang/pipecat_server/bot.py)
- [src/gradientbang/pipecat_server/subagents/voice_agent.py](src/gradientbang/pipecat_server/subagents/voice_agent.py)
- [src/gradientbang/prompts/agents/voice_agent.md](src/gradientbang/prompts/agents/voice_agent.md)
- [src/gradientbang/tools/__init__.py](src/gradientbang/tools/__init__.py)
- [src/gradientbang/tools/schemas.py](src/gradientbang/tools/schemas.py)
- [tests/unit/test_voice_agent.py](tests/unit/test_voice_agent.py)
- [uv.lock](uv.lock)

</details>



This glossary provides definitions for the domain-specific language, technical architecture terms, and UI concepts used throughout the Gradient Bang codebase.

## Game Concepts

Core mechanics and entities within the Gradient Bang universe.

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **Sector** | A discrete location in the hex-grid universe. Contains coordinates, regions, and potential objects (Ports, Garrisons, Salvage). | `Sector` interface in [client/app/src/types/global.d.ts:151-165]() |
| **Warp Power** | The resource required for ship movement between sectors. Recharged at Mega-Ports or transferred between ships. | `ShipSelf.warp_power` in [client/app/src/types/global.d.ts:102-103]() |
| **Garrison** | A player-deployed defensive unit in a sector. Modes include `offensive`, `defensive`, and `toll`. | `Garrison` interface in [client/app/src/types/global.d.ts:128-138]() |
| **Fedspace** | Federation Space. High-security sectors where specific combat rules apply and Mega-Ports are located. | `isBorderSector` usage in [client/app/src/fx/map/SectorMapFX.tsx:1-1]() |
| **Mega-Port** | Specialized ports (usually central hubs) that offer services like ship purchasing and warp power sales. | `megaPort` style in [client/app/src/fx/map/SectorMapFX.tsx:119-119]() |
| **Port Code** | A 3-character string representing the trade configuration (Buying/Selling) of commodities at a port. | `PortBase.code` in [client/app/src/types/global.d.ts:210-210]() |
| **Salvage** | Remains of destroyed ships or dumped cargo. Can be collected for credits, scrap, or resources. | `Salvage` interface in [client/app/src/types/global.d.ts:180-205]() |
| **Hyperspace** | The state of a ship during transit between sectors. Movement events track start and completion. | `MovementStartMessage` in [client/app/src/types/messages.ts:100-103]() |
| **Toll** | A credit fee extracted from ships passing through a sector containing a Garrison in `toll` mode. | `Garrison.toll_amount` in [client/app/src/types/global.d.ts:136-136]() |

**Sources:** [client/app/src/types/global.d.ts](), [client/app/src/types/messages.ts](), [client/app/src/fx/map/SectorMapFX.tsx]()

---

## Technical Terms

Infrastructure and AI-specific terminology for the Pipecat-based agent system.

### RTVI (Real-Time Voice Interface)
The protocol used for communication between the web client and the Pipecat bot. It handles audio streaming and JSON control messages.
*   **Implementation:** `RTVIProcessor` handles message framing.
*   **Code:** [src/gradientbang/pipecat_server/bot.py:52-55](), [client/app/src/GameContext.tsx:3-4]()

### AgentBus
An internal message bus used by the `MainAgent` to coordinate between the `VoiceAgent` (handling player speech) and multiple `TaskAgent` instances.
*   **Code:** `AgentBus` in [src/gradientbang/pipecat_server/subagents/voice_agent.py:49-54]()

### EventRelay
A service that routes game events to either the UI (via RTVI) or the LLM context (via message injection).
*   **Code:** `EventRelay` class in [src/gradientbang/pipecat_server/subagents/voice_agent.py:46-46]()

### Local Pooler Mode
A performance optimization where the bot connects directly to the PostgreSQL database via a session pooler, bypassing Edge Function HTTP overhead.
*   **Code:** Enabled via `LOCAL_API_POSTGRES_URL` in [README.md:142-145]()

### Inference Gate
Logic that prevents the LLM from generating a response while it is still waiting for tool outputs or while the bot is currently speaking.
*   **Code:** `PreLLMInferenceGate` and `PostLLMInferenceGate` in [src/gradientbang/pipecat_server/bot.py:89-93]()

### Async Tool Pattern
A pattern where a tool call (like `start_task`) returns immediately to the LLM, but the actual game logic continues in a background `TaskAgent`.
*   **Code:** `start_task` tool in [src/gradientbang/pipecat_server/subagents/voice_agent.py:57-57]()

### Context Summarization
The process of condensing LLM conversation history to fit within token limits while retaining key game state information.
*   **Code:** `LLMAutoContextSummarizationConfig` in [src/gradientbang/pipecat_server/bot.py:65-68]()

**Sources:** [src/gradientbang/pipecat_server/bot.py](), [src/gradientbang/pipecat_server/subagents/voice_agent.py](), [README.md]()

---

## UI & Visual Terms

Frontend terminology for the React/Three.js client.

*   **UIMode:** Switches the main view between the `tasks` interface and the `map` interface. [client/app/src/types/global.d.ts:285-285]()
*   **SectorMapFX:** The canvas-based renderer for the 2D tactical map, handling hex grids and lanes. [client/app/src/fx/map/SectorMapFX.tsx:24-69]()
*   **Dither Mask:** A visual effect used in the starfield or UI to create transparency patterns.
*   **Elbow / Visor:** Design tokens for the sci-fi "bracketed" UI layout used in panel styling. [client/app/src/types/global.d.ts:287-287]()
*   **DiamondFX:** Visual controller for UI frame animations. [client/app/src/stores/game.ts:5-5]()
*   **Ladle:** The component development environment used for isolated UI testing. [README.md:151-153]()

**Sources:** [client/app/src/types/global.d.ts](), [client/app/src/fx/map/SectorMapFX.tsx](), [README.md]()

---

## Gameplay & Logic Terms

Terms relating to the simulation and player progression.

*   **Steering:** Adjusting the parameters of a currently running task using `steer_task`. [src/gradientbang/prompts/agents/voice_agent.md:125-128]()
*   **Corp Ship:** A ship owned by a corporation. A player can manage up to 3 concurrent tasks for corp ships. [src/gradientbang/pipecat_server/subagents/voice_agent.py:66-67]()
*   **Combat Tick:** A round in turn-based combat. Rounds resolve and emit `combat.round_resolved`. [client/app/src/types/messages.ts:276-281]()
*   **Contracts:** Implicit agreements, such as paying a toll to a garrison to ensure safe passage. [CHANGELOG.md:52-52]()
*   **Commodities:** The three primary resources traded at ports:
    *   **QF:** `quantum_foam`
    *   **RO:** `retro_organics`
    *   **NS:** `neuro_symbolics`
    *   **Code:** [client/app/src/types/global.d.ts:77-77]()

**Sources:** [src/gradientbang/pipecat_server/subagents/voice_agent.py](), [src/gradientbang/prompts/agents/voice_agent.md](), [client/app/src/types/global.d.ts]()

---

## Architecture Diagrams

### From Natural Language to Code Entities (Voice Pipeline)

The following diagram bridges the user's spoken intent to the internal classes and files that process it.

```mermaid
graph TD
    UserSpeech["'Move to Sector 5'"] -- "STT (Deepgram)" --> TranscribedText["Text Frame"]
    
    subgraph "Voice Bot Pipeline (src/gradientbang/pipecat_server/bot.py)"
        TranscribedText --> RTVI["RTVIProcessor"]
        RTVI -- "User Message" --> LLM["LLMService"]
        LLM -- "start_task tool call" --> VoiceAgent["VoiceAgent (subagents/voice_agent.py)"]
    end

    subgraph "Execution Layer"
        VoiceAgent -- "spawn_agent" --> TaskAgent["TaskAgent (subagents/task_agent.py)"]
        TaskAgent -- "RPC call" --> DB["Supabase/Postgres"]
    end

    DB -- "event.emitted" --> Relay["EventRelay"]
    Relay -- "Appends to context" --> LLM
    Relay -- "ServerMessage" --> RTVI
    RTVI -- "JSON Frame" --> WebClient["GameProvider (client/app/src/GameContext.tsx)"]
```
**Sources:** [src/gradientbang/pipecat_server/bot.py](), [src/gradientbang/pipecat_server/subagents/voice_agent.py](), [client/app/src/GameContext.tsx]()

### Game State Management (Frontend)

This diagram shows how inbound server messages are mapped to specific store logic.

```mermaid
graph LR
    subgraph "Inbound Message (client/app/src/types/messages.ts)"
        Msg["ServerMessage"]
    end

    subgraph "GameProvider (client/app/src/GameContext.tsx)"
        Handler["useRTVIClientEvent(ServerMessage)"]
    end

    subgraph "State Updates"
        Handler -- "applyCombatRoundResolvedState" --> Combat["Combat Utils (utils/combat.ts)"]
        Handler -- "dispatchAction" --> Store["useGameStore (stores/game.ts)"]
    end

    Store -- "Render" --> MapFX["SectorMapFX (fx/map/SectorMapFX.tsx)"]
```
**Sources:** [client/app/src/GameContext.tsx](), [client/app/src/types/messages.ts](), [client/app/src/stores/game.ts]()