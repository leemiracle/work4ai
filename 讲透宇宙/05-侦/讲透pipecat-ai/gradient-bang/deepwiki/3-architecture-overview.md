<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gradient-bang · page 3 Architecture Overview · fetched 2026-11-25 -->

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

