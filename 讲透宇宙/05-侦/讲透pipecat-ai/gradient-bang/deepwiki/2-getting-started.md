<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gradient-bang · page 2 Getting Started · fetched 2026-11-25 -->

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

