<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gradient-bang · page 1 Overview · fetched 2026-11-25 -->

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

