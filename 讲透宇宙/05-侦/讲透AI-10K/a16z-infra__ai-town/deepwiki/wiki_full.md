# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



AI Town is a virtual town where AI characters live, chat, and socialize. It serves as a deployable starter kit for easily building and customizing simulated environments where AI agents interact autonomously with each other and with human players. This document provides a high-level introduction to the AI Town system, its purpose, key features, and overall architecture.

Sources: [README.md:9-20]()

## Purpose and Goals

AI Town was inspired by the research paper [_Generative Agents: Interactive Simulacra of Human Behavior_](https://arxiv.org/pdf/2304.03442.pdf) and aims to:

1. Provide a platform with a strong foundation that is meant to be extended
2. Support shared global state, transactions, and a simulation engine
3. Be scalable from simple projects to multiplayer games
4. Make a JavaScript/TypeScript framework available for simulators (as most in this space are written in Python)

Sources: [README.md:11-20]()

## Key Features

AI Town includes the following key features:

- **Autonomous AI Agents**: Characters with unique personalities, memories, and behaviors
- **Interactive Environment**: A game world where agents and players can move around and interact
- **Conversation System**: Natural language interactions between agents and players
- **Memory System**: Agents remember past interactions and use them to inform future decisions
- **Customizable World**: Easily modify characters, map layouts, and agent behaviors

Sources: [README.md:9-20](), [README.md:260-310]()

## System Architecture

AI Town is built using the following technology stack:

| Component | Technology |
|-----------|------------|
| Game Engine, Database, Vector Search | [Convex](https://convex.dev/) |
| Auth (Optional) | [Clerk](https://clerk.com/) |
| Default Chat Model | `llama3` |
| Default Embeddings Model | `mxbai-embed-large` |
| Local Inference | [Ollama](https://github.com/jmorganca/ollama) |
| Cloud LLM Options | [Together.ai](https://together.ai/), [OpenAI](https://platform.openai.com/) |
| Background Music Generation | [Replicate](https://replicate.com/) using [MusicGen](https://huggingface.co/spaces/facebook/MusicGen) |
| Frontend Rendering | [PixiJS](https://pixijs.com/) |

Sources: [README.md:32-42]()

### High-Level Architecture Diagram

```mermaid
flowchart TD
    subgraph "Frontend"
        UI["UI Components
        (React)"]
        GameRender["Game Rendering
        (PixiJS)"]
        ClientState["Client State"]
    end

    subgraph "Backend (Convex)"
        GameEngine["Game Engine"]
        DB["Database"]
        VectorDB["Vector Search"]
        SimulationEngine["Simulation Engine"]
    end

    subgraph "Agent System"
        AgentBehavior["Agent Behavior System"]
        MemorySystem["Agent Memory System"]
        ConvoSystem["Conversation System"]
    end

    subgraph "LLM Integration"
        LLMConfig["LLM Configuration
        (Ollama/OpenAI/Together.ai)"]
        Embeddings["Embeddings"]
    end

    UI <--> ClientState
    GameRender <--> ClientState
    ClientState <--> GameEngine
    GameEngine <--> DB
    GameEngine <--> SimulationEngine
    SimulationEngine <--> AgentBehavior
    AgentBehavior <--> MemorySystem
    MemorySystem <--> VectorDB
    AgentBehavior <--> ConvoSystem
    MemorySystem <--> Embeddings
    ConvoSystem <--> LLMConfig
    Embeddings <--> LLMConfig
```

Sources: [README.md:32-42](), [package.json:1-65]()

### Detailed Component Relationships

```mermaid
flowchart LR
    subgraph "Game System"
        direction TB
        GameEngine["convex/game.ts:
        Game Engine"]
        WorldState["convex/schema.ts:
        World State"]
        InputProc["convex/input.ts:
        Input Processing"]
    end

    subgraph "Agent System"
        direction TB
        AgentLogic["convex/agent.ts:
        Agent Logic"]
        Memory["convex/memory.ts:
        Memory System"]
        Conversation["convex/conversation.ts:
        Conversation System"]
    end

    subgraph "LLM Integration"
        direction TB
        LLMUtil["convex/util/llm.ts:
        LLM Configuration"]
        EmbeddingGen["convex/embedding.ts:
        Embedding Generation"]
    end

    subgraph "Frontend"
        direction TB
        GameComp["src/components/Game.tsx:
        Game Component"]
        UIComps["src/components/UI/:
        UI Components"]
        FrontendState["src/state/:
        Frontend State"]
    end

    GameEngine <--> WorldState
    WorldState <--> InputProc
    AgentLogic --> Memory
    AgentLogic --> Conversation
    Memory <--> EmbeddingGen
    Conversation <--> LLMUtil
    EmbeddingGen <--> LLMUtil
    GameComp <--> FrontendState
    UIComps <--> FrontendState
    FrontendState <--> GameEngine
    AgentLogic <--> GameEngine
```

Sources: [README.md:32-42](), [package.json:1-65]()

## Deployment Options

AI Town offers several deployment options:

1. **Standard Convex Setup**: Develop locally or in the cloud with a Convex account (free)
2. **Docker Compose**: Self-contained setup using Docker Compose
3. **Pinokio**: One-click install via a community fork
4. **Fly.io**: Deployment to Fly.io cloud platform

Sources: [README.md:58-77](), [docker-compose.yml:1-54](), [Dockerfile:1-49]()

## LLM Configuration Options

AI Town supports multiple LLM providers:

1. **Ollama (Default)**: Run models locally
   - Default chat model: `llama3`
   - Default embedding model: `mxbai-embed-large`

2. **OpenAI**: Cloud-based LLM access
   - Requires `OPENAI_API_KEY`
   - Configurable models via `OPENAI_CHAT_MODEL` and `OPENAI_EMBEDDING_MODEL`

3. **Together.ai**: Alternative cloud LLM provider
   - Requires `TOGETHER_API_KEY`
   - Configurable models via `TOGETHER_CHAT_MODEL` and `TOGETHER_EMBEDDING_MODEL`

4. **Other OpenAI-compatible APIs**: Support for Anthropic, Groq, Azure, etc.
   - Configurable via environment variables

Sources: [README.md:170-258]()

## Customization Options

AI Town can be customized in various ways:

1. **Characters and Stories**: Modify character descriptions and attributes in `data/characters.ts`
2. **Spritesheets**: Update character appearances and animations
3. **Background Environment**: Modify the game map using Tiled and the conversion script
4. **Background Music**: Generate music with Replicate by adjusting prompts in `convex/music.ts`

Sources: [README.md:260-323]()

## How to Use This Documentation

This overview provides a general introduction to AI Town. For more detailed information on specific components, refer to the following documentation pages:

- For system architecture details, see [System Architecture](#1.1)
- For installation and setup instructions, see [Installation and Setup](#1.2)
- For backend system details, see [Backend System](#2)
- For agent system details, see [Agent System](#3)
- For LLM integration details, see [LLM Integration](#4)
- For frontend system details, see [Frontend System](#5)

Sources: [README.md:22-31]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [convex/_generated/api.d.ts](convex/_generated/api.d.ts)
- [convex/_generated/api.js](convex/_generated/api.js)
- [convex/_generated/dataModel.d.ts](convex/_generated/dataModel.d.ts)
- [convex/_generated/server.d.ts](convex/_generated/server.d.ts)
- [convex/_generated/server.js](convex/_generated/server.js)
- [convex/init.ts](convex/init.ts)
- [convex/schema.ts](convex/schema.ts)
- [docker-compose.yml](docker-compose.yml)

</details>



This document outlines the core architecture of AI Town, explaining how the different components interact to create a virtual town where AI characters live, chat, and socialize. It covers the backend infrastructure, frontend rendering, LLM integration, and the simulation system.

For installation details, see [Installation and Setup](#1.2). For backend system specifics, see [Backend System](#2).

## High-Level Architecture Overview

AI Town is built on a modern tech stack with distinct layers that handle different aspects of the simulation:

```mermaid
flowchart TB
    subgraph "Client Side"
        Frontend["React Frontend\n(PixiJS Rendering)"]
    end
    
    subgraph "Server Side"
        Backend["Convex Backend"]
        subgraph "Backend Components"
            Database[("Database\n(Document Storage)")]
            GameEngine["Game Engine"]
            AgentSystem["Agent System"]
            VectorSearch["Vector Search\n(Memory Embeddings)"]
        end
    end
    
    subgraph "External Services"
        LLMProviders["LLM Providers\n(Ollama/OpenAI/Together.ai)"]
        MusicGeneration["Music Generation\n(Replicate/MusicGen)"]
    end
    
    Frontend <---> Backend
    Backend --- Database
    Backend --- GameEngine
    Backend --- AgentSystem
    Backend --- VectorSearch
    AgentSystem <---> LLMProviders
    Backend <---> MusicGeneration
```

The architecture follows a client-server model where:

1. The **Convex Backend** handles all server-side logic including the database, game engine, and agent system
2. The **React Frontend** renders the game world and provides a user interface
3. **External Services** provide AI capabilities through LLM APIs and additional features like music generation

Sources: [README.md:32-42](), [convex/schema.ts](), [convex/_generated/api.d.ts:1-59]()

## Backend Architecture

The backend is powered by Convex, which provides a document database, serverless functions, and vector search capabilities.

### Database Schema

The database schema is defined in `convex/schema.ts` and is organized into several table groups:

```mermaid
erDiagram
    worlds ||--o{ agents : contains
    worlds ||--o{ conversations : contains
    worlds ||--o{ players : contains
    worlds ||--|| maps : has
    agents ||--o{ memories : has
    agents }|--o{ conversations : participates
    players }|--o{ conversations : participates
    
    engines ||--o{ inputs : processes
    worldStatus ||--|| worlds : references
    worldStatus ||--|| engines : references
    
    music {
        string storageId
        string type
    }
    
    messages {
        id conversationId
        string messageUuid
        id author
        string text
        id worldId
    }
```

The schema is modular and consists of:
- Core world data (worlds, agents, conversations, players)
- Engine-related tables (engines, inputs)
- Support tables (music, messages)

Sources: [convex/schema.ts:1-27](), [convex/_generated/dataModel.d.ts]()

### Game Engine

The game engine is the core simulation system that drives the AI Town world:

```mermaid
flowchart TB
    subgraph "Game Engine System"
        CreateEngine["createEngine()"]
        RunStep["runStep()"]
        HandleInputs["handleInputs()"]
        UpdateAgents["updateAgents()"]
    end
    
    subgraph "Input System"
        InputQueue["Input Queue"]
        ProcessInput["processInput()"]
    end
    
    subgraph "Agent System"
        AgentMemory["Agent Memory"]
        AgentBehavior["Agent Behavior"]
        Conversations["Conversations"]
    end
    
    CreateEngine --> RunStep
    RunStep --> HandleInputs
    HandleInputs --> ProcessInput
    ProcessInput --> InputQueue
    RunStep --> UpdateAgents
    UpdateAgents --> AgentBehavior
    AgentBehavior --> AgentMemory
    AgentBehavior --> Conversations
```

The engine:
1. Initializes through `createEngine()` function
2. Runs simulation steps via `runStep()`
3. Processes inputs from players and agents
4. Updates agent states and behaviors
5. Manages conversations and interactions

Sources: [convex/init.ts:42-88](), [convex/_generated/api.d.ts:69-88]()

### System Initialization Flow

When AI Town starts up, it follows this initialization flow:

```mermaid
sequenceDiagram
    participant Client
    participant Backend as Convex Backend
    participant Engine as Game Engine
    participant Database
    participant LLM as LLM Provider
    
    Client->>Backend: Initialize application
    Backend->>Backend: init() function
    Backend->>Database: Check for existing world
    
    alt No existing world
        Backend->>Database: Create new world
        Backend->>Engine: createEngine()
        Backend->>Database: Create worldStatus
        Backend->>Database: Create map
        Backend->>Engine: Schedule first step
    end
    
    alt Should create agents
        Backend->>Database: Insert createAgent inputs
        Engine->>Database: Process inputs
        Engine->>LLM: Generate agent descriptions
        Engine->>Database: Create agent records
    end
    
    Backend->>Client: Return initialization status
```

This process is managed by the `init.ts` file, which checks for an existing world or creates a new one, then populates it with agents.

Sources: [convex/init.ts:1-113]()

## Integration with LLM Providers

AI Town can connect to different LLM providers to power agent intelligence:

```mermaid
flowchart LR
    subgraph "AI Town"
        AgentSystem["Agent System"]
        Memory["Memory System"]
        Conversations["Conversation System"]
    end
    
    subgraph "LLM Configuration"
        LLMConfig["LLM Config\ngetLLMConfig()"]
    end
    
    subgraph "LLM Providers"
        Ollama["Ollama\n(Local Inference)"]
        OpenAI["OpenAI API"]
        Together["Together.ai"]
        OtherAPI["Other OpenAI-compatible APIs"]
    end
    
    AgentSystem --> LLMConfig
    Memory --> LLMConfig
    Conversations --> LLMConfig
    
    LLMConfig --> Ollama
    LLMConfig --> OpenAI
    LLMConfig --> Together
    LLMConfig --> OtherAPI
```

The system uses environment variables to configure the LLM provider, with Ollama as the default for local inference.

Sources: [README.md:170-251](), [convex/util/llm.ts]()

## Deployment Architecture

AI Town supports multiple deployment configurations:

```mermaid
flowchart TB
    subgraph "Development Options"
        LocalDev["Local Development\nnpm run dev"]
        DockerCompose["Docker Compose\ndocker compose up"]
    end
    
    subgraph "Production Options"
        CloudConvex["Convex Cloud + Vercel"]
        SelfHosted["Self-Hosted Convex\n(Docker)"]
        FlyIo["Fly.io Deployment"]
    end
    
    subgraph "Components"
        Frontend["Frontend\n(React/Vite)"]
        Backend["Backend\n(Convex)"]
        Database["Database\n(Convex)"]
        LLMService["LLM Service"]
    end
    
    LocalDev --> Frontend
    LocalDev --> Backend
    DockerCompose --> Frontend
    DockerCompose --> Backend
    
    CloudConvex --> Frontend
    CloudConvex --> Backend
    SelfHosted --> Frontend
    SelfHosted --> Backend
    FlyIo --> Frontend
    FlyIo --> Backend
    
    Backend --> Database
    Backend --> LLMService
```

The deployment architecture gives flexibility in how AI Town is hosted, from local development to production deployment options.

Sources: [README.md:58-152](), [docker-compose.yml](), [Dockerfile]()

## Communication and Data Flow

This diagram illustrates how data flows through the system:

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant ConvexBackend
    participant Database
    participant GameEngine
    participant LLM
    
    User->>Frontend: Interact with UI
    Frontend->>ConvexBackend: Send input action
    ConvexBackend->>Database: Store input
    
    loop Game Simulation
        GameEngine->>Database: Query current state
        GameEngine->>Database: Process inputs
        
        alt Agent Decision Required
            GameEngine->>LLM: Request decision
            LLM->>GameEngine: Return decision
            GameEngine->>Database: Update agent state
        end
        
        GameEngine->>Database: Update world state
    end
    
    Frontend->>ConvexBackend: Subscribe to changes
    ConvexBackend->>Frontend: Push state updates
    Frontend->>User: Render updated world
```

This shows the reactive nature of AI Town, where:
1. Frontend code subscribes to Convex queries
2. The backend runs the game engine and simulates the world
3. LLMs power agent decisions
4. State changes are automatically pushed to connected clients

Sources: [convex/init.ts](), [README.md:647-669]()

## Technical Components Summary

| Component | Technology | Purpose |
|-----------|------------|---------|
| Backend | Convex | Database, serverless functions, vector search |
| Frontend | React + PixiJS | UI rendering, game visualization |
| Game Engine | JavaScript (Convex) | World simulation, agent management |
| Agent Intelligence | LLMs (various providers) | Decision making, conversation, memory |
| Rendering | PixiJS | 2D game rendering |
| Background Music | Replicate (MusicGen) | Dynamic music generation |
| Deployment | Docker, Vercel, Fly.io | Various hosting options |

Sources: [README.md:32-57]()

## Conclusion

AI Town's architecture is built around the Convex backend platform, which provides the database, serverless functions, and real-time capabilities needed for a virtual town simulation. The modular design allows for flexibility in LLM providers and deployment options while maintaining a consistent experience.

The system balances client-side rendering with server-side simulation to create a persistent world where AI agents can live, socialize, and interact with players.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This page provides detailed instructions for setting up and installing AI Town for local development. It covers different installation methods, prerequisites, environment configuration, and connecting to Language Learning Models (LLMs). For deployment to production environments, see [Deployment](#7).

## Installation Options

AI Town can be installed and run through several methods, each with different requirements and use cases.

```mermaid
flowchart TD
    start["Installation Options"]
    standard["Standard Setup\n(Convex Cloud)"]
    docker["Docker Compose\n(Self-hosted Convex)"]
    flyio["Fly.io Deployment"]
    pinokio["Pinokio\n(One-click Install)"]
    
    start --> standard
    start --> docker
    start --> flyio
    start --> pinokio
    
    standard --> dev["Local Development"]
    standard --> cloud["Cloud Deployment"]
    
    subgraph "Most Common Options"
        standard
        docker
    end
```

Sources: [README.md:58-76]()

## Prerequisites

Before installing AI Town, ensure your system meets the following requirements:

### General Requirements

- Node.js 18 (recommended for stability)
- npm (included with Node.js)
- Git

### Windows-Specific Requirements

Windows users need to set up WSL2 (Windows Subsystem for Linux) before installation:

1. Install WSL2 with Ubuntu
2. Update packages: `sudo apt update`
3. Install Node.js via NVM:
   ```bash
   curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.2/install.sh | bash
   export NVM_DIR="$([ -z "${XDG_CONFIG_HOME-}" ] && printf %s "${HOME}/.nvm" || printf %s "${XDG_CONFIG_HOME}/nvm")"
   [ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
   source ~/.bashrc
   nvm install 18
   nvm use 18
   ```
4. Install Python and Pip:
   ```bash
   sudo apt-get install python3 python3-pip
   sudo ln -s /usr/bin/python3 /usr/bin/python
   ```

Sources: [README.md:371-413]()

## Standard Setup

The standard setup uses Convex's cloud offering for the backend while running the frontend locally.

### Step 1: Clone the Repository

```bash
git clone https://github.com/a16z-infra/ai-town.git
cd ai-town
npm install
```

### Step 2: Run the Application

Run both frontend and backend simultaneously:

```bash
npm run dev
```

This command executes both the frontend and backend processes defined in the package.json scripts:

```mermaid
flowchart LR
    dev["npm run dev"] --> |"npm-run-all --parallel"| frontend["dev:frontend\n(vite)"]
    dev --> |"npm-run-all --parallel"| backend["dev:backend\n(convex dev --tail-logs)"]
```

Alternatively, run the frontend and backend separately in different terminals:

```bash
npm run dev:frontend  # Runs Vite development server
npm run dev:backend   # Runs Convex development server with logs
```

After running these commands, you can access the application at http://localhost:5173.

Sources: [README.md:78-107](), [package.json:5-16]()

## Docker Compose Setup

The Docker Compose setup allows you to run AI Town with a self-hosted Convex backend.

```mermaid
flowchart TD
    user["User Browser"] --> |"http://localhost:5173"| frontend["Frontend\n(Port 5173)"]
    user --> |"http://localhost:6791"| dashboard["Convex Dashboard\n(Port 6791)"]
    frontend --> |"Internal Network"| backend["Convex Backend\n(Ports 3210/3211)"]
    dashboard --> |"Internal Network"| backend
    backend --> |"Persistent Storage"| data[("Volume: data")]
```

### Step 1: Start the Containers

```bash
docker compose up --build -d
```

This command builds and starts three services in detached mode:
- Frontend (accessible at http://localhost:5173)
- Backend (running on port 3210, with HTTP API on port 3211)
- Dashboard (accessible at http://localhost:6791)

### Step 2: Generate Admin Key

To access the dashboard and deploy functions, generate an admin key:

```bash
docker compose exec backend ./generate_admin_key.sh
```

Add the key to a `.env.local` file:

```
CONVEX_SELF_HOSTED_ADMIN_KEY="<admin-key>"
CONVEX_SELF_HOSTED_URL="http://127.0.0.1:3210"
```

### Step 3: Setup the Convex Backend

Initialize the backend (one-time setup):

```bash
npm run predev
```

To continuously deploy code changes to the backend:

```bash
npm run dev:backend
```

Sources: [README.md:108-151](), [docker-compose.yml:1-53]()

## Connecting an LLM

AI Town requires a Language Learning Model (LLM) to function. You can choose from several options:

```mermaid
flowchart TD
    llm["LLM Options"]
    llm --> ollama["Ollama\n(Default, Local)"]
    llm --> openai["OpenAI\n(Cloud API)"]
    llm --> together["Together.ai\n(Cloud API)"]
    llm --> custom["Other OpenAI\nCompatible APIs"]
    
    ollama --> |"Edit in"| config["convex/util/llm.ts"]
    openai --> |"Edit in"| config
    together --> |"Edit in"| config
    custom --> |"Edit in"| config
    
    ollama --> |"Set via"| env1["Environment Variables\n(OLLAMA_MODEL, OLLAMA_HOST)"]
    openai --> |"Set via"| env2["Environment Variables\n(OPENAI_API_KEY)"]
    together --> |"Set via"| env3["Environment Variables\n(TOGETHER_API_KEY)"]
    custom --> |"Set via"| env4["Environment Variables\n(LLM_API_URL, LLM_API_KEY)"]
```

### Ollama (Default)

By default, AI Town uses Ollama for local inference:

1. Download and install [Ollama](https://ollama.com/)
2. Start Ollama: `ollama serve`
3. Download the default model: `ollama pull llama3`
4. Test it: `ollama run llama3`

Configure Ollama in your environment:

```bash
npx convex env set OLLAMA_HOST http://localhost:11434
npx convex env set OLLAMA_MODEL llama3  # Optional
```

If using Docker, configure Ollama access:
```bash
npx convex env set OLLAMA_HOST http://host.docker.internal:11434
```

### OpenAI

To use OpenAI:

1. Modify the embedding dimension in `convex/util/llm.ts`:
   ```typescript
   export const EMBEDDING_DIMENSION = OPENAI_EMBEDDING_DIMENSION;
   ```

2. Set your API key:
   ```bash
   npx convex env set OPENAI_API_KEY 'your-key'
   ```

3. Optionally set specific models:
   ```bash
   npx convex env set OPENAI_CHAT_MODEL 'gpt-4'
   npx convex env set OPENAI_EMBEDDING_MODEL 'text-embedding-ada-002'
   ```

### Together.ai

To use Together.ai:

1. Modify the embedding dimension in `convex/util/llm.ts`:
   ```typescript
   export const EMBEDDING_DIMENSION = TOGETHER_EMBEDDING_DIMENSION;
   ```

2. Set your API key:
   ```bash
   npx convex env set TOGETHER_API_KEY 'your-key'
   ```

3. Optionally set specific models:
   ```bash
   npx convex env set TOGETHER_CHAT_MODEL 'your-model'
   npx convex env set TOGETHER_EMBEDDING_MODEL 'your-embedding-model'
   ```

### Other OpenAI-compatible APIs

You can use any OpenAI-compatible API by configuring:

```bash
npx convex env set LLM_API_URL 'your-url'
npx convex env set LLM_API_KEY 'your-key'
npx convex env set LLM_MODEL 'your-chat-model'
npx convex env set LLM_EMBEDDING_MODEL 'your-embedding-model'
```

Also update the `EMBEDDING_DIMENSION` in `convex/util/llm.ts` to match your chosen embedding model's dimensions.

Sources: [README.md:170-256]()

## Using Local LLM with Cloud Deployment

If your backend is deployed in the cloud but you want to use a local LLM (like Ollama), you can create a tunnel:

### Using Tunnelmole

1. Install Tunnelmole:
   ```bash
   npm install -g tunnelmole
   ```

2. Create a tunnel to your local Ollama instance:
   ```bash
   tmole 11434
   ```

3. Set the Ollama host to your tunnel URL:
   ```bash
   npx convex env set OLLAMA_HOST 'https://your-tunnel-url'
   ```

### Using Ngrok

1. Install and set up Ngrok
2. Create a tunnel:
   ```bash
   ngrok http http://localhost:11434
   ```
3. Set the Ollama host to your Ngrok URL:
   ```bash
   npx convex env set OLLAMA_HOST 'https://your-ngrok-url'
   ```

Sources: [README.md:464-513]()

## Troubleshooting

### Wiping the Database

If you need to start over or after changing LLM providers:

```bash
npx convex run testing:wipeAllTables
npx convex run init
```

### Checking Ollama Connection

If you're having trouble connecting to Ollama:

#### Standard Setup
```bash
npx convex env set OLLAMA_HOST http://localhost:11434
# Or try with 127.0.0.1 instead
npx convex env set OLLAMA_HOST http://127.0.0.1:11434
```

#### Docker Setup
Test the connection from inside the container:
```bash
docker compose exec backend /bin/bash curl http://host.docker.internal:11434
```

If it fails, you may need to set up port forwarding with `socat`:
```bash
docker compose exec backend /bin/bash
HOST_IP=YOUR-HOST-IP
socat TCP-LISTEN:11434,fork TCP:$HOST_IP:11434
```

### Windows-Specific Ollama Issues

For Windows systems using WSL2, set up port forwarding:
```bash
sudo apt install socat
socat TCP-LISTEN:11434,fork TCP:$(cat /etc/resolv.conf | grep nameserver | awk '{print $2}'):11434 &
```

Test the connection:
```bash
curl http://127.0.0.1:11434
```

Sources: [README.md:515-646]()

## Useful Commands

| Command | Description |
|---------|-------------|
| `npm run dev` | Run both frontend and backend |
| `npm run dev:frontend` | Run only the frontend |
| `npm run dev:backend` | Run only the backend with live logs |
| `npx convex dashboard` | Open the Convex dashboard |
| `npx convex run init` | Initialize a new world |
| `npx convex run testing:stop` | Stop the engine and agents |
| `npx convex run testing:resume` | Resume after stopping |
| `npx convex run testing:kick` | Restart the game engine |
| `npx convex run testing:archive` | Archive the current world |
| `npx convex run testing:wipeAllTables` | Delete all data |

Sources: [README.md:324-368](), [package.json:5-16]()

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convex/_generated/api.d.ts](convex/_generated/api.d.ts)
- [convex/_generated/api.js](convex/_generated/api.js)
- [convex/_generated/dataModel.d.ts](convex/_generated/dataModel.d.ts)
- [convex/_generated/server.d.ts](convex/_generated/server.d.ts)
- [convex/_generated/server.js](convex/_generated/server.js)
- [convex/crons.ts](convex/crons.ts)
- [convex/init.ts](convex/init.ts)
- [convex/schema.ts](convex/schema.ts)

</details>



This document provides an overview of the Convex backend system that powers AI Town and its core components. For more detailed information about the database schema, see [Database Schema](#2.1), and for details about the game engine, see [Game Engine](#2.2).

## Overview of Convex Backend

AI Town's backend is built on Convex, a backend-as-a-service platform that provides real-time database capabilities, serverless functions, and automatic API generation. The Convex backend powers all the server-side logic including world management, agent behaviors, conversation handling, and player interactions.

```mermaid
flowchart TD
    subgraph "AI Town Backend System"
        Convex["Convex Backend Service"]
        DB[("Database Tables")]
        Functions["Server Functions"]
        Scheduler["Scheduler"]
        
        Functions -->|"reads/writes"| DB
        Functions -->|"schedules"| Scheduler
        Scheduler -->|"invokes"| Functions
    end
    
    Client["Frontend Client"] -->|"queries/mutations"| Functions
    Functions -->|"external calls"| LLM["LLM Services"]
```

Sources: [convex/schema.ts:1-27](), [convex/_generated/server.d.ts:1-142]()

## Core Components

### Database

The database stores all persistent data for the application, including worlds, agents, conversations, memories, maps, and more. The schema is defined in `schema.ts` which combines tables from multiple domains:

```mermaid
flowchart LR
    schema["schema.ts"] -->|"defines"| Tables
    
    subgraph Tables
        music["music table"]
        messages["messages table"]
        agentTables["agent tables"]
        aiTownTables["aiTown tables"]
        engineTables["engine tables"]
    end
```

Sources: [convex/schema.ts:1-27]()

### Server Functions

Convex provides several types of server functions to interact with the database and external services:

| Function Type | Access | Purpose |
|---------------|--------|---------|
| `query` | Public | Read-only access to data, callable from client |
| `internalQuery` | Internal | Read-only access to data, callable only from server |
| `mutation` | Public | Modify data, callable from client |
| `internalMutation` | Internal | Modify data, callable only from server |
| `action` | Public | Call external services, callable from client |
| `internalAction` | Internal | Call external services, callable only from server |
| `httpAction` | Public | Handle HTTP requests |

Sources: [convex/_generated/server.d.ts:32-95](), [convex/_generated/server.js:29-89]()

### World Management

The backend manages game worlds, which are the primary containers for all game entities and state. Each world has an associated engine that drives the simulation forward.

```mermaid
flowchart TD
    init["init.ts"] -->|"creates"| World["World"]
    init -->|"creates"| Engine["Engine"]
    
    subgraph "World Management"
        World -->|"contains"| Agents["Agents"]
        World -->|"contains"| Conversations["Conversations"]
        World -->|"contains"| Players["Players"]
        World -->|"has"| Map["Map"]
        Engine -->|"processes"| Inputs["Inputs"]
        Engine -->|"updates"| World
    end
```

Sources: [convex/init.ts:42-88]()

### Initialization Process

When AI Town starts, the backend initializes a default world if one doesn't exist already:

1. Check for an existing default world
2. If no default world exists:
   - Create a new engine
   - Create a new world
   - Set up the world status
   - Load map data
   - Schedule the first engine step
3. Optionally create initial agents

Sources: [convex/init.ts:12-40](), [convex/init.ts:42-88]()

### Scheduled Tasks

The backend uses cron jobs to perform regular maintenance:

```mermaid
flowchart LR
    crons["crons.ts"] -->|"defines"| Tasks
    
    subgraph Tasks
        stopInactive["Stop inactive worlds"]
        restartDead["Restart dead worlds"]
        vacuum["Vacuum old entries"]
    end
    
    stopInactive -->|"every IDLE_WORLD_TIMEOUT"| Worlds["World status"]
    restartDead -->|"every 60 seconds"| Worlds
    vacuum -->|"daily"| Database["Database tables"]
```

Sources: [convex/crons.ts:1-89]()

## API and Data Access

The Convex backend automatically generates a type-safe API for frontend access. The generated API provides:

1. Type definitions for database tables (`dataModel.d.ts`)
2. Server function definitions (`server.d.ts` and `server.js`)
3. Client API functions (`api.d.ts` and `api.js`)

```mermaid
flowchart TD
    schema["schema.ts"] -->|"generates"| dataModel["dataModel.d.ts"]
    serverFunctions["Server Functions"] -->|"generates"| apiTypes["api.d.ts"]
    apiTypes -->|"used by"| Client["Frontend Client"]
```

Sources: [convex/_generated/dataModel.d.ts:1-61](), [convex/_generated/api.d.ts:1-121](), [convex/_generated/api.js:1-23]()

## Database Maintenance

The backend includes processes to manage database growth:

1. Old entries are automatically removed from specific tables
2. Tables that are vacuumed include:
   - `inputs` - Action inputs that are no longer needed
   - `memories` - Old agent memories
   - `memoryEmbeddings` - Vector embeddings that could cause performance issues

The vacuum process operates in batches to prevent overwhelming the database.

Sources: [convex/crons.ts:22-89]()

## Initialization and Setup

When AI Town is deployed, the `init` mutation is called to set up the world:

```mermaid
sequenceDiagram
    participant Client
    participant Convex
    participant Database
    
    Client->>Convex: Call init mutation
    Convex->>Database: Check for existing world
    alt No existing world
        Convex->>Database: Create new engine
        Convex->>Database: Create new world
        Convex->>Database: Create map data
        Convex->>Convex: Schedule first engine step
    end
    Convex->>Database: Check if agents should be created
    alt Should create agents
        Convex->>Database: Insert agent creation inputs
    end
    Convex->>Client: Return
```

Sources: [convex/init.ts:12-40]()

## Integration with Game Engine

The backend system provides the infrastructure for the game engine, which is responsible for the actual simulation logic. The engine:

1. Processes inputs from players and agents
2. Updates the world state
3. Manages agent behaviors and interactions
4. Handles conversations and memory

For more details on the game engine's operation, see [Game Engine](#2.2).

Sources: [convex/init.ts:8-8](), [convex/init.ts:82-86]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convex/agent/conversation.ts](convex/agent/conversation.ts)
- [convex/agent/memory.ts](convex/agent/memory.ts)
- [convex/engine/schema.ts](convex/engine/schema.ts)
- [convex/init.ts](convex/init.ts)
- [convex/schema.ts](convex/schema.ts)

</details>



This document provides a detailed explanation of the database schema used in AI Town. It outlines the core data models, their relationships, and how they are used within the system. For information about how the game engine uses this data, see [Game Engine](#2.2).

## Overview

AI Town uses Convex as its backend database system. Convex provides a document-based database model with support for tables, indexes, and vector search capabilities. The schema is defined in TypeScript using Convex's schema definition system, which provides type safety throughout the application.

The database schema is organized into several logical groups:
- World data (worlds, maps, etc.)
- Agent data (agents, agent descriptions)
- Conversation data (messages, conversations)
- Memory system (memories, embeddings)
- Engine system (engine state, inputs)

Sources: [convex/schema.ts:1-27]()

## Core Tables Structure

### World-related Tables

The world tables store the state of the AI Town simulation world.

```mermaid
classDiagram
    class "worlds" {
        _id: Id~'worlds'~
        nextId: number
        agents: Agent[]
        conversations: Conversation[]
        players: Player[]
    }
    
    class "worldStatus" {
        _id: Id~'worldStatus'~
        engineId: Id~'engines'~
        isDefault: boolean
        lastViewed: number
        status: string
        worldId: Id~'worlds'~
    }
    
    class "maps" {
        _id: Id~'maps'~
        worldId: Id~'worlds'~
        width: number
        height: number
        tileSetUrl: string
        tileSetDimX: number
        tileSetDimY: number
        tileDim: number
        bgTiles: any
        objectTiles: any
        animatedSprites: any
    }
    
    "worldStatus" --> "worlds": worldId
    "maps" --> "worlds": worldId
```

Sources: [convex/init.ts:56-81]()

### Agent-related Tables

The agent tables store information about AI agents in the world.

```mermaid
classDiagram
    class "agents" {
        _id: Id~'agents'~
        playerId: GameId~'players'~
    }
    
    class "agentDescriptions" {
        _id: Id~'agentDescriptions'~
        worldId: Id~'worlds'~
        agentId: GameId~'agents'~
        identity: string
        plan: string
    }
    
    class "playerDescriptions" {
        _id: Id~'playerDescriptions'~
        worldId: Id~'worlds'~
        playerId: GameId~'players'~
        name: string
    }
    
    "agentDescriptions" --> "agents": agentId
    "playerDescriptions" --> "worlds": worldId
```

Sources: [convex/agent/conversation.ts:291-307]()

### Conversation System Tables

```mermaid
classDiagram
    class "messages" {
        _id: Id~'messages'~
        conversationId: GameId~'conversations'~
        messageUuid: string
        author: GameId~'players'~
        text: string
        worldId: Id~'worlds'~
    }
    
    class "archivedConversations" {
        _id: Id~'archivedConversations'~
        worldId: Id~'worlds'~
        id: GameId~'conversations'~
        created: number
    }
    
    class "participatedTogether" {
        _id: Id~'participatedTogether'~
        worldId: Id~'worlds'~
        player1: GameId~'players'~
        player2: GameId~'players'~
        conversationId: GameId~'conversations'~
    }
    
    "messages" --> "worlds": worldId
    "archivedConversations" --> "worlds": worldId
    "participatedTogether" --> "archivedConversations": conversationId
```

The `messages` table stores all conversation messages with indexes for efficient querying by conversation.

Sources: [convex/schema.ts:14-22](), [convex/agent/conversation.ts:235-247](), [convex/agent/conversation.ts:309-333]()

### Engine Tables

```mermaid
classDiagram
    class "engines" {
        _id: Id~'engines'~
        currentTime: number
        lastStepTs: number
        processedInputNumber: number
        running: boolean
        generationNumber: number
    }
    
    class "inputs" {
        _id: Id~'inputs'~
        engineId: Id~'engines'~
        number: number
        name: string
        args: any
        returnValue: optional
        received: number
    }
    
    "inputs" --> "engines": engineId
```

The engine tables manage the simulation's state and process inputs to the system.

Sources: [convex/engine/schema.ts:1-56]()

### Memory System Tables

```mermaid
classDiagram
    class "memories" {
        _id: Id~'memories'~
        playerId: GameId~'players'~
        description: string
        importance: number
        lastAccess: number
        data: MemoryData
        embeddingId: Id~'memoryEmbeddings'~
    }
    
    class "memoryEmbeddings" {
        _id: Id~'memoryEmbeddings'~
        playerId: GameId~'players'~
        embedding: number[]
    }
    
    "memories" --> "memoryEmbeddings": embeddingId
```

The memory system stores agent memories along with vector embeddings for semantic search.

Sources: [convex/agent/memory.ts:18-22](), [convex/agent/memory.ts:272-288]()

## Data Types and Relationships

### Game IDs vs Database IDs

AI Town uses two types of identifiers:

1. **Database IDs** (`Id<'tableName'>`): Convex-generated unique identifiers for database documents
2. **Game IDs** (`GameId<'entityType'>`): Application-level identifiers for game entities

This dual ID system allows for more flexibility in referencing entities within the game logic.

```mermaid
flowchart TB
    subgraph "Database Layer"
        direction LR
        convexId["Convex ID (Id<'tableName'>)"]
    end
    
    subgraph "Application Layer"
        direction LR
        gameId["Game ID (GameId<'entityType'>)"]
    end
    
    gameId --> convexId
```

Sources: [convex/aiTown/ids.ts]() (inferred from references), [convex/agent/memory.ts:7-9]()

### Memory Data Types

The memory system supports different types of memories, each with its own data structure:

```mermaid
classDiagram
    class "MemoryData" {
        <<interface>>
        type: string
    }
    
    class "ConversationMemory" {
        type: "conversation"
        conversationId: GameId~'conversations'~
        playerIds: GameId~'players'~[]
    }
    
    class "ReflectionMemory" {
        type: "reflection"
        relatedMemoryIds: Id~'memories'~[]
    }
    
    MemoryData <|-- ConversationMemory
    MemoryData <|-- ReflectionMemory
```

Sources: [convex/agent/memory.ts:18-22](), [convex/agent/memory.ts:306-321]()

## Key Database Operations

### Memory Search with Vector Embeddings

The memory system uses vector embeddings to perform semantic search for relevant memories:

```mermaid
sequenceDiagram
    participant Agent
    participant SearchFunction as searchMemories()
    participant VectorSearch as vectorSearch()
    participant MemoryRanking as rankAndTouchMemories()
    participant DB as Database
    
    Agent->>SearchFunction: Search for relevant memories
    SearchFunction->>VectorSearch: Search with embedding vector
    VectorSearch->>DB: Query memoryEmbeddings table
    DB-->>VectorSearch: Return candidate embeddings
    VectorSearch-->>SearchFunction: Return candidates
    SearchFunction->>MemoryRanking: Rank memories by relevance, recency, importance
    MemoryRanking->>DB: Update lastAccess time
    MemoryRanking-->>SearchFunction: Return ranked memories
    SearchFunction-->>Agent: Return relevant memories
```

Sources: [convex/agent/memory.ts:158-175](), [convex/agent/memory.ts:187-227]()

### Memory Creation Process

When agents have conversations, the system automatically creates memories:

```mermaid
flowchart TD
    A["Conversation Ends"] --> B["rememberConversation()"]
    B --> C["Load Conversation Data"]
    C --> D["Generate Summary with LLM"]
    D --> E["Calculate Importance"]
    E --> F["Create Vector Embedding"]
    F --> G["Insert Memory"]
    G --> H["Reflect on Memories"]
```

Sources: [convex/agent/memory.ts:24-86]()

## Indexes and Query Patterns

The database schema includes several indexes to optimize common query patterns:

### Message Indexes

```
messages.index('conversationId', ['worldId', 'conversationId'])
messages.index('messageUuid', ['conversationId', 'messageUuid'])
```

These indexes allow for efficient querying of messages by conversation.

Sources: [convex/schema.ts:21-22]()

### Input Queue Index

```
inputs.index('byInputNumber', ['engineId', 'number'])
```

This index allows for efficient querying of inputs in order of their input number.

Sources: [convex/engine/schema.ts:54]()

### Memory System Indexes

Several indexes support the memory system:

- `memories.index('playerId', ...)`: Query memories by player
- `memories.index('playerId_type', ...)`: Query memories by player and type
- `memories.index('embeddingId', ...)`: Query memories by embedding

Sources: [convex/agent/memory.ts:417-427](), [convex/agent/memory.ts:443-446]()

## Database Initialization

When AI Town starts up, it initializes the database with default world and engine data:

```mermaid
flowchart TB
    A["init() mutation"] --> B["getOrCreateDefaultWorld()"]
    B -->|"World exists"| C["Return existing world"]
    B -->|"No world"| D["Create new engine"]
    D --> E["Create new world"]
    E --> F["Create world status"]
    F --> G["Create map data"]
    G --> H["Schedule first engine step"]
```

Sources: [convex/init.ts:42-88]()

---

# Page: Game Engine

# Game Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [convex/aiTown/conversation.ts](convex/aiTown/conversation.ts)
- [convex/aiTown/game.ts](convex/aiTown/game.ts)
- [convex/aiTown/location.ts](convex/aiTown/location.ts)
- [convex/aiTown/main.ts](convex/aiTown/main.ts)
- [convex/aiTown/world.ts](convex/aiTown/world.ts)
- [convex/engine/abstractGame.ts](convex/engine/abstractGame.ts)
- [convex/engine/historicalObject.ts](convex/engine/historicalObject.ts)
- [convex/world.ts](convex/world.ts)
- [src/components/Character.tsx](src/components/Character.tsx)
- [src/components/PixiGame.tsx](src/components/PixiGame.tsx)
- [src/components/Player.tsx](src/components/Player.tsx)
- [src/hooks/useHistoricalValue.ts](src/hooks/useHistoricalValue.ts)

</details>



The Game Engine in AI Town is responsible for simulating the virtual world, managing game state, processing player inputs, and coordinating agent behaviors. It provides a tick-based simulation system that advances time in discrete steps while ensuring consistent state management. This page explains how the engine works, its architecture, and how it manages the simulation lifecycle.

For information about how inputs from players and agents are processed, see [Input Processing](#2.3). For details on agent behavior within the engine, see [Agent System](#3).

## Engine Architecture

The Game Engine is built on a layered architecture, with abstract components defining the core functionality and game-specific implementations providing the actual game logic.

```mermaid
graph TD
    subgraph "Game Engine Components"
        AG["AbstractGame"] -- "extends" --> G["Game"]
        G -- "manages" --> W["World"]
        W -- "contains" --> P["Players"]
        W -- "contains" --> A["Agents"]
        W -- "contains" --> C["Conversations"]
        G -- "manages" --> WM["WorldMap"]
        G -- "tracks" --> HO["HistoricalObjects"]
        G -- "processes" --> I["Inputs"]
    end

    subgraph "Engine Runtime"
        RS["runStep"] -- "executes" --> TK["tick()"]
        RS -- "processes" --> HI["handleInput()"]
        RS -- "calls" --> BS["beginStep()"]
        RS -- "calls" --> SS["saveStep()"] 
    end
```

Key components include:

- **AbstractGame**: Base class defining the game engine interface
- **Game**: AI Town-specific implementation of the game engine
- **World**: Container for all game entities and state
- **HistoricalObject**: Tracks changes to continuous values like position

Sources: [convex/engine/abstractGame.ts](), [convex/aiTown/game.ts]()

## Simulation Model

The Game Engine uses a tick-based simulation model with a two-level timing system:

1. **Ticks**: Small time increments (16ms, about 60 ticks per second) where game state is updated
2. **Steps**: Larger time intervals (1 second) where multiple ticks are batched together for efficiency

```mermaid
sequenceDiagram
    participant Engine
    participant World
    participant Database

    Engine->>Engine: runStep()
    Engine->>Database: Load world state
    Engine->>Engine: beginStep()
    
    loop For each tick in step
        Engine->>Engine: Process inputs for current tick
        Engine->>World: tick() - update player positions
        Engine->>World: tick() - update conversations
        Engine->>World: tick() - update agents
        Engine->>Engine: Record historical state
        Engine->>Engine: Advance time by tickDuration
    end
    
    Engine->>Engine: Compute state diff
    Engine->>Database: Save world state diff
    Engine->>Database: Complete inputs
    Engine->>Engine: Schedule next step
```

During each tick, the engine:
1. Processes any inputs that were received before the current tick time
2. Updates all game entities (players, agents, conversations) 
3. Records historical state for continuous values like position
4. Advances the simulation time by the tick duration

Sources: [convex/aiTown/game.ts:157-204](), [convex/engine/abstractGame.ts:22-88]()

## Input Processing System

Inputs are the primary way for players and agents to interact with the game world. The engine handles inputs during the simulation loop.

```mermaid
graph TD
    subgraph "Input Processing"
        I["Input Submission"] --> DB["Database (inputs table)"]
        DB --> LP["Load Inputs"]
        LP --> HI["handleInput()"]
        HI --> RV["Return Value/Error"]
        RV --> CI["Update Input Status"]
    end

    subgraph "Input Types"
        MT["moveTo"] 
        SC["startConversation"]
        AI["acceptInvite"]
        LC["leaveConversation"]
        J["join"]
        L["leave"]
    end
```

The input processing flow:

1. Players/agents submit inputs that are stored in the `inputs` table with a timestamp
2. The engine loads unprocessed inputs at the beginning of a step
3. During each tick, the engine processes inputs received before the current tick time
4. Input results or errors are stored back in the `inputs` table
5. Clients can subscribe to input status to know when their input has been processed

The Game class implements the `handleInput` method to process game-specific inputs like player movement, conversation management, and agent actions.

Sources: [convex/engine/abstractGame.ts:134-171](), [convex/aiTown/inputs.ts]()

## State Management

The Game Engine is the exclusive owner of the game state, and it follows a specific pattern for loading, modifying, and saving state.

```mermaid
graph LR
    subgraph "Game State Lifecycle"
        LS["Load State"] --> DS["Deserialize"]
        DS --> MS["Modify State"]
        MS --> SS["Serialize"]
        SS --> SD["Save Diff"]
    end

    subgraph "Game State Components"
        W["World"] 
        P["Players"] 
        A["Agents"]
        C["Conversations"]
        WM["WorldMap"]
        PD["PlayerDescriptions"]
        AD["AgentDescriptions"]
    end
```

State management involves:

1. **Loading**: Game state is loaded from the database at the beginning of a step
2. **Deserialization**: JSON data is converted to JavaScript objects with methods
3. **Modification**: Game state is modified during simulation ticks
4. **Serialization**: Modified objects are serialized back to a database-friendly format
5. **Diffing**: Only changed parts of the state are identified and saved
6. **Saving**: The diff is applied to the database tables

The `Game.load` method handles loading state from multiple tables, while `Game.saveDiff` applies changes back to the database, including archiving deleted objects.

Sources: [convex/aiTown/game.ts:89-145](), [convex/aiTown/game.ts:206-248](), [convex/aiTown/game.ts:250-347]()

## Historical State Tracking

To enable smooth animation on the client side, the engine tracks the history of continuous values like player positions during each step.

```mermaid
flowchart TD
    subgraph "Server Side"
        PL["Player Location"] --> HO["HistoricalObject"]
        HO --> T["tick()"]
        T --> UP["update()"]
        UP --> PK["pack()"]
        PK --> SP["Save to Database"]
    end
    
    subgraph "Client Side"
        DB["Load from Database"] --> UH["useHistoricalValue"]
        UH --> RC["Render Character"]
    end
```

The historical tracking system:

1. Creates a `HistoricalObject` for each player's location at the beginning of a step
2. Updates the historical object with new values at the end of each tick
3. Compresses the history using quantization, delta encoding, and run-length encoding
4. Sends the compressed history to the client
5. The client uses `useHistoricalValue` to interpolate between historical values for smooth rendering

The `HistoricalObject` class efficiently tracks changes and applies multiple compression techniques to minimize network bandwidth.

Sources: [convex/aiTown/game.ts:165-203](), [convex/engine/historicalObject.ts](), [src/hooks/useHistoricalValue.ts]()

## Engine Lifecycle Management

The Game Engine includes mechanisms for starting, stopping, restarting, and maintaining the engine over time.

```mermaid
stateDiagram-v2
    [*] --> Running: startEngine()
    Running --> Inactive: stopInactiveWorlds()
    Inactive --> Running: heartbeatWorld()
    Running --> [*]: stopEngine()
    Running --> Running: kickEngine()
    Running --> Running: restartDeadWorlds()
```

Lifecycle operations include:

- **Starting**: `startEngine` initializes the engine and schedules the first step
- **Stopping**: `stopEngine` marks the engine as stopped
- **Restarting**: `kickEngine` increments the generation number and schedules a new step
- **Heartbeat**: `heartbeatWorld` restarts inactive worlds when viewed
- **Maintenance**: `stopInactiveWorlds` and `restartDeadWorlds` ensure proper engine functioning

Each world has a status (running, inactive, stoppedByDeveloper) that controls its lifecycle.

Sources: [convex/world.ts:25-95](), [convex/aiTown/main.ts:10-154]()

## Integration with Frontend

The Game Engine state is rendered on the client side using React and PixiJS. The frontend components query the game state and render it visually.

```mermaid
graph TD
    subgraph "Backend"
        GE["Game Engine"]
        DB["Convex Database"]
    end
    
    subgraph "Frontend"
        GQ["Game Queries"]
        PG["PixiGame Component"]
        PC["Player Component"]
        CC["Character Component"]
    end
    
    GE --> DB
    DB --> GQ
    GQ --> PG
    PG --> PC
    PC --> CC
    
    subgraph "User Input"
        UI["User Interactions"] --> SI["sendInput Mutation"]
        SI --> DB
    end
```

Key frontend integrations:

1. The `worldState` query loads the current game state
2. The `useHistoricalValue` hook smoothly interpolates between historical values
3. The `sendWorldInput` mutation sends player inputs to the engine
4. PixiJS renders the game world, characters, and animations

The frontend uses Convex's real-time sync to automatically update when the game state changes.

Sources: [src/components/PixiGame.tsx](), [src/components/Player.tsx](), [src/components/Character.tsx]()

## Technical Considerations

The Game Engine has some important technical characteristics and limitations:

| Characteristic | Value | Notes |
|----------------|-------|-------|
| Tick Duration | 16ms | ~60 ticks per second |
| Step Duration | 1000ms | 1 step per second |
| Max Ticks Per Step | 600 | Prevents runaway loops |
| Max Inputs Per Step | 32 | Limits input processing |
| Input Latency | ~1-1.5s | Due to step batching |
| State Size | Should be <100KB | Loaded into memory each step |

Additional considerations:

- The engine is "single-threaded" per world to avoid race conditions
- Historical data is compressed to minimize network bandwidth
- The generation number system prevents concurrent engine runs
- The engine exclusively owns game tables; other components must use inputs to modify game state

Sources: [convex/aiTown/game.ts:47-50](), [ARCHITECTURE.md:283-302]()

## Engine Debugging

The Game Engine includes several mechanisms for debugging and monitoring:

1. **Debug Path Visualization**: Shows planned paths for players
2. **Position Indicators**: Displays where players are moving to
3. **Heartbeat Monitoring**: Detects and restarts dead engines
4. **Logging**: Console output for key engine events

For more detailed information on debugging and testing the engine, see [Testing and Debugging](#6).

Sources: [src/components/PixiGame.tsx:110-116](), [convex/world.ts:74-95]()

---

# Page: Input Processing

# Input Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convex/aiTown/conversation.ts](convex/aiTown/conversation.ts)
- [convex/aiTown/game.ts](convex/aiTown/game.ts)
- [convex/aiTown/main.ts](convex/aiTown/main.ts)
- [convex/aiTown/world.ts](convex/aiTown/world.ts)
- [convex/world.ts](convex/world.ts)
- [src/components/Character.tsx](src/components/Character.tsx)
- [src/components/PixiGame.tsx](src/components/PixiGame.tsx)
- [src/components/Player.tsx](src/components/Player.tsx)

</details>



This document explains how AI Town processes inputs from both human players and AI agents within the game simulation. It covers the flow of inputs from the user interface through to execution by the game engine. For information about the Game Engine itself, see [Game Engine](#2.2).

## Overview of Input Processing

In AI Town, "inputs" are commands that cause changes to the game state, such as player movement, conversation interactions, or joining/leaving the world. The input processing system forms the bridge between frontend user actions, agent AI decisions, and the actual execution of these commands within the game engine.

```mermaid
flowchart TD
    A["Frontend Interactions"] --> |"sendWorldInput/sendInput"| B["Convex Mutations"]
    C["Agent Operations"] --> B
    B --> |"insertInput"| D["Input Queue"]
    D --> E["Game Engine"]
    E --> |"handleInput"| F["Input Handlers"]
    F --> G["Game State Updates"]
```

Sources: [convex/world.ts:167-180](), [convex/aiTown/main.ts:132-141](), [convex/aiTown/game.ts:157-163]()

## Input Types

AI Town supports various types of inputs that can be categorized as follows:

| Input Category | Examples | Description |
|----------------|----------|-------------|
| World Inputs | `join`, `leave` | For entering/exiting the world |
| Movement Inputs | `moveTo` | For navigating around the map |
| Conversation Inputs | `startConversation`, `acceptInvite`, `leaveConversation` | For initiating and managing conversations |
| Agent-specific Inputs | Various agent operations | Generated by AI agents during simulation |

Sources: [convex/world.ts:111-164](), [convex/aiTown/conversation.ts:249-395]()

## Input Flow

The following sequence diagram illustrates how a user input (e.g., clicking to move) flows through the system:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend (PixiGame)"
    participant Backend as "Convex Backend"
    participant Engine as "Game Engine"
    participant Handler as "Input Handler"
    
    User->>Frontend: Click on map
    Frontend->>Backend: sendWorldInput({engineId, name: "moveTo", args})
    Backend->>Backend: engineInsertInput()
    Backend->>Engine: Queue input for processing
    Note right of Engine: During next engine step
    Engine->>Handler: handleInput("moveTo", args)
    Handler->>Engine: Update player path and position
    Engine->>Backend: Save updated game state
    Backend->>Frontend: Updated state streamed to client
    Frontend->>User: Character begins moving
```

Sources: [src/components/PixiGame.tsx:74-81](), [convex/world.ts:167-180](), [convex/aiTown/game.ts:157-163]()

## Frontend Input Processing

The frontend captures user interactions through the PixiJS-based game interface. When a user interacts with the game (clicking on the map or other players), these actions are converted to input commands and sent to the backend.

### Map Movement Example

```mermaid
flowchart TD
    A["User clicks map"] --> B["onMapPointerUp handler"]
    B --> C["Convert screen coordinates to game tiles"]
    C --> D["useSendInput hook"]
    D --> E["sendWorldInput mutation"]
    E --> F["Backend processes input"]
```

When a user clicks on the map to move their character, the following steps occur:

1. The `onMapPointerUp` event handler captures the click
2. The click position is converted from screen coordinates to game tile coordinates
3. The frontend sends a `moveTo` input with the destination using the `useSendInput` hook
4. The backend receives and queues this input for processing

Sources: [src/components/PixiGame.tsx:36-81]()

## Backend Input Handling

On the backend, inputs go through several processing stages:

### 1. Input Insertion

Inputs are inserted into the system via the `sendWorldInput` mutation or the `sendInput` mutation which both call `insertInput` internally. These functions handle the initial validation and queueing of inputs.

### 2. Input Dispatching

The `Game` class has a `handleInput` method that directs inputs to their appropriate handlers based on the input name:

```typescript
handleInput<Name extends InputNames>(now: number, name: Name, args: InputArgs<Name>) {
  const handler = inputs[name]?.handler;
  if (!handler) {
    throw new Error(`Invalid input: ${name}`);
  }
  return handler(this, now, args as any);
}
```

Sources: [convex/aiTown/game.ts:157-163]()

### 3. Input Execution

The game engine processes queued inputs during each simulation step, which is triggered by the `runStep` action. The engine:

1. Loads the current game state
2. Processes any pending inputs
3. Updates the game state based on the input handlers' effects
4. Saves the updated state back to the database

Sources: [convex/aiTown/main.ts:89-130](), [convex/aiTown/game.ts:89-130]()

## Conversation Input Example

Conversation inputs provide a good example of how input handlers work in practice. For instance, when a player starts a conversation:

1. The frontend sends a `startConversation` input with the player ID and invitee ID
2. The input handler validates that both players exist and aren't already in conversations
3. A new `Conversation` instance is created with both participants
4. The game state is updated to include this new conversation

The conversation system then handles subsequent inputs like accepting invites, sending messages, and leaving conversations.

Sources: [convex/aiTown/conversation.ts:253-277]()

## Human Player vs. AI Agent Inputs

While human players generate inputs through UI interactions, AI agents generate inputs through their decision-making processes:

| Human Player Inputs | AI Agent Inputs |
|---------------------|-----------------|
| Triggered by UI interactions | Generated by agent operations |
| Processed immediately | Often scheduled as part of agent behavior cycles |
| Directly inserted via mutations | Added through the agent operation system |
| Examples: clicking map to move, clicking to start conversation | Examples: deciding to approach another agent, scheduling activities |

Both types of inputs ultimately flow through the same input processing system, ensuring consistent game state updates regardless of the source.

Sources: [convex/aiTown/game.ts:147-163](), [convex/aiTown/agent.ts]()

## Conclusion

The input processing system in AI Town provides a unified approach to handling both user interactions and agent behaviors. This architecture allows for:

1. Clear separation between input sources (frontend, agents) and execution
2. Consistent validation and processing of all inputs
3. Traceable flow from user action to game state update
4. Extensibility through the addition of new input types and handlers

This system ensures that all changes to the game state follow a predictable path, making the system more maintainable and easier to debug.

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convex/agent/schema.ts](convex/agent/schema.ts)
- [convex/aiTown/agent.ts](convex/aiTown/agent.ts)
- [convex/aiTown/agentOperations.ts](convex/aiTown/agentOperations.ts)
- [convex/constants.ts](convex/constants.ts)
- [convex/init.ts](convex/init.ts)
- [convex/messages.ts](convex/messages.ts)
- [convex/schema.ts](convex/schema.ts)

</details>



The Agent System is the core intelligence component of AI Town, responsible for powering the autonomous AI characters that inhabit the virtual environment. This system handles agent decision-making, behavior selection, memory storage and retrieval, and conversation management. This page provides a technical overview of how the Agent System works and how it interacts with other components of AI Town.

For more detailed information about specific sub-components, see [Agent Behavior and Decision Making](#3.1), [Memory System](#3.2), and [Conversation System](#3.3).

## High-Level Architecture

The Agent System consists of several interconnected components that work together to create intelligent, autonomous agents.

**Agent System Architecture**
```mermaid
graph TD
    AgentCore["Agent Class"]
    AgentBehavior["Agent Behavior System"]
    AgentMemory["Agent Memory System"]
    AgentConversation["Agent Conversation System"]
    AgentOperations["Agent Operations"]
    LLM["LLM Integration"]
    
    AgentCore --> AgentBehavior
    AgentCore --> AgentOperations
    AgentOperations --> LLM
    AgentOperations --> AgentMemory
    AgentOperations --> AgentConversation
```

Sources: [convex/aiTown/agent.ts](), [convex/aiTown/agentOperations.ts](), [convex/agent/schema.ts]()

## Agent Model

Each agent in AI Town is represented by the `Agent` class, which maintains the agent's state and decision-making logic.

**Agent Class Structure**
```mermaid
classDiagram
    class Agent {
        id: GameId<'agents'>
        playerId: GameId<'players'>
        toRemember?: GameId<'conversations'>
        lastConversation?: number
        lastInviteAttempt?: number
        inProgressOperation?: Object
        tick(game, now)
        startOperation(game, now, name, args)
        serialize()
    }
```

Key properties:
- `id`: Unique identifier for the agent
- `playerId`: ID of the player entity this agent controls in the game world
- `toRemember`: Reference to a conversation that needs to be stored in memory
- `lastConversation`: Timestamp of the last conversation the agent participated in
- `lastInviteAttempt`: Timestamp of the last time the agent tried to invite someone to a conversation
- `inProgressOperation`: Details of any operation the agent is currently executing

The agent's behavior is primarily driven by the `tick` method, which is called periodically by the game engine.

Sources: [convex/aiTown/agent.ts:26-269]()

## Agent Behavior Decision Process

The core of agent behavior is implemented in the `tick` method of the `Agent` class. This method evaluates the agent's current state and context, then makes decisions about what action to take next.

**Agent Decision Flow**
```mermaid
flowchart TD
    StartTick["Agent Tick"]
    CheckOperation["Check if operation in progress"]
    CheckConversation["Check if in conversation"]
    CheckRemember["Check if has conversation to remember"]
    DoSomething["Do Something (activity/wander/invite)"]
    WaitOperation["Wait for operation to complete"]
    HandleConversation["Handle Conversation"]
    RememberConversation["Remember Conversation"]
    
    StartTick --> CheckOperation
    CheckOperation -->|"In Progress"| WaitOperation
    CheckOperation -->|"Completed"| CheckConversation
    CheckConversation -->|"In Conversation"| HandleConversation
    CheckConversation -->|"Not in Conversation"| CheckRemember
    CheckRemember -->|"Has Memory to Store"| RememberConversation
    CheckRemember -->|"No Memory to Store"| DoSomething
```

The agent decision process follows these basic steps:

1. Check if an operation is in progress (e.g., generating a message)
   - If yes, wait for it to complete
2. Check if the agent is in a conversation
   - If yes, handle the conversation based on its state
3. Check if the agent has a conversation to remember
   - If yes, store it in memory
4. If none of the above, decide what to do next
   - Perform an activity (reading, gardening, etc.)
   - Wander to a random location
   - Invite another player to a conversation

This decision flow is constrained by various timing constants defined in `constants.ts`:

| Constant | Purpose | Value |
|----------|---------|-------|
| `CONVERSATION_COOLDOWN` | Time before starting a new conversation after ending one | 15000ms |
| `ACTIVITY_COOLDOWN` | Time before starting a new activity after finishing one | 10000ms |
| `PLAYER_CONVERSATION_COOLDOWN` | Time before talking to the same player again | 60000ms |
| `INVITE_TIMEOUT` | How long to wait for an invite to be accepted | 60000ms |
| `AWKWARD_CONVERSATION_TIMEOUT` | How long to wait in silence before speaking | 60000ms |
| `MAX_CONVERSATION_DURATION` | Maximum duration of a conversation | 600000ms |
| `MAX_CONVERSATION_MESSAGES` | Maximum number of messages in a conversation | 8 |

Sources: [convex/aiTown/agent.ts:52-236](), [convex/constants.ts:13-45]()

## Agent Operations

Agent operations are asynchronous tasks that agents execute, often involving LLM calls or other computationally intensive operations.

**Agent Operations System**
```mermaid
graph TD
    AgentTickMethod["Agent.tick()"]
    StartOperationMethod["startOperation()"]
    RunAgentOperationFn["runAgentOperation()"]
    
    AgentDoSomethingOp["agentDoSomething"]
    AgentRememberConvOp["agentRememberConversation"]
    AgentGenerateMsgOp["agentGenerateMessage"]
    
    AgentTickMethod --> StartOperationMethod
    StartOperationMethod --> RunAgentOperationFn
    RunAgentOperationFn --> AgentDoSomethingOp
    RunAgentOperationFn --> AgentRememberConvOp
    RunAgentOperationFn --> AgentGenerateMsgOp
    
    AgentDoSomethingOp --> LLMSystem["LLM Integration"]
    AgentRememberConvOp --> MemorySystem["Memory System"]
    AgentGenerateMsgOp --> LLMSystem
```

The main operations are:

1. `agentDoSomething`: Decides what the agent should do when idle (activity, wandering, or inviting someone to a conversation)
   - Implemented as an internal action in `agentOperations.ts`
   - Uses LLM to make decisions about activities (future enhancement)
   - Currently uses randomization for activity selection

2. `agentRememberConversation`: Stores a conversation in the agent's memory
   - Implemented as an internal action in `agentOperations.ts`
   - Calls the `rememberConversation` function to store the memory

3. `agentGenerateMessage`: Generates a message for a conversation
   - Implemented as an internal action in `agentOperations.ts`
   - Uses LLM to generate conversation messages
   - Supports different message types: start, continue, and leave

Operations are scheduled and executed asynchronously using the Convex backend, allowing agents to perform complex actions without blocking the game loop.

Sources: [convex/aiTown/agent.ts:238-305](), [convex/aiTown/agentOperations.ts:18-178]()

## Memory System

The agent memory system allows agents to remember past interactions and use them to inform future decisions.

**Memory System Architecture**
```mermaid
graph TD
    AgentEntity["Agent"]
    MemoriesTable["memories Table"]
    EmbeddingsTable["memoryEmbeddings Table"]
    RelationshipMem["Relationship Memory"]
    ConversationMem["Conversation Memory"]
    ReflectionMem["Reflection Memory"]
    
    AgentEntity --> MemoriesTable
    MemoriesTable --> RelationshipMem
    MemoriesTable --> ConversationMem
    MemoriesTable --> ReflectionMem
    MemoriesTable --> EmbeddingsTable
```

Memory is stored in the `memories` table with these primary types:
- **Relationship Memory**: Information about relationships with other players
- **Conversation Memory**: Records of past conversations
- **Reflection Memory**: Insights derived from other memories

Each memory has:
- A text description
- An importance score
- A last access timestamp
- An embedding for semantic search
- Type-specific data

Memory retrieval uses vector embeddings for semantic search, allowing agents to find relevant past experiences based on context similarity, not just exact matching.

The database schema for memories is defined in `agent/schema.ts`:

```
memories
  ├── playerId
  ├── description
  ├── embeddingId
  ├── importance
  ├── lastAccess
  └── data
      ├── type: "relationship" | "conversation" | "reflection"
      └── [type-specific fields]
```

Sources: [convex/agent/schema.ts:6-46](), [convex/aiTown/agentOperations.ts:18-44]()

## Conversation System

The conversation system enables agents to communicate with other agents and human players.

**Conversation Flow**
```mermaid
flowchart TD
    ConversationCheck["Check Conversation State"]
    HandleState["Handle State"]
    
    InvitedStateNode["Invited State"]
    WalkingStateNode["Walking Over State"]
    ParticipatingStateNode["Participating State"]
    
    AcceptRejectAction["Accept/Reject Invitation"]
    WalkTowardsAction["Walk Towards Partner"]
    CheckMessagingAction["Check Messaging Logic"]
    
    GenerateMessageAction["Generate Message via LLM"]
    SendMessageAction["Send Message"]
    
    ConversationCheck --> HandleState
    HandleState --> InvitedStateNode
    HandleState --> WalkingStateNode
    HandleState --> ParticipatingStateNode
    
    InvitedStateNode --> AcceptRejectAction
    WalkingStateNode --> WalkTowardsAction
    ParticipatingStateNode --> CheckMessagingAction
    
    CheckMessagingAction --> GenerateMessageAction
    GenerateMessageAction --> SendMessageAction
```

The conversation flow follows these states:

1. **Invited**: An agent receives an invitation to converse
   - Agents accept invitations from humans 100% of the time
   - Agents accept invitations from other agents with probability `INVITE_ACCEPT_PROBABILITY` (0.8)

2. **Walking Over**: After accepting an invitation, agents walk to a meeting point
   - Uses pathfinding to move towards the other player
   - Considered "close enough" when within `CONVERSATION_DISTANCE` (1.3)

3. **Participating**: Exchanging messages in the conversation
   - Agents take turns generating and sending messages
   - Messages are generated using the LLM via `agentGenerateMessage` operation
   - Conversations end when:
     - An agent decides to leave
     - The conversation reaches `MAX_CONVERSATION_DURATION` (10 minutes)
     - The conversation reaches `MAX_CONVERSATION_MESSAGES` (8 messages)

Messages are stored in the `messages` table and are associated with a conversation ID. After a conversation ends, it's stored in the agent's memory for future reference.

Sources: [convex/aiTown/agent.ts:106-234](), [convex/aiTown/agentOperations.ts:46-91](), [convex/messages.ts:1-54]()

## Agent Creation and Initialization

When AI Town is initialized, a set of agents is automatically created based on character descriptions defined in `data/characters.ts`.

The initialization process:
1. The `init.ts` mutation is called to set up the default world
2. It checks if agents should be created (no existing agents and no pending agent creation inputs)
3. If needed, it creates agents using the `createAgent` input type
4. Character descriptions are rotated through if more agents are requested than available descriptions

Sources: [convex/init.ts:12-113]()

## Integration with Other Systems

The Agent System integrates with several other systems in AI Town:

**System Integration**
```mermaid
graph TD
    AgentSystemModule["Agent System"]
    GameEngineModule["Game Engine (#2.2)"]
    LLMIntegrationModule["LLM Integration (#4)"]
    MemorySystemModule["Memory System (#3.2)"]
    ConversationSystemModule["Conversation System (#3.3)"]
    InputProcessingModule["Input Processing (#2.3)"]
    
    AgentSystemModule --> GameEngineModule
    AgentSystemModule --> LLMIntegrationModule
    AgentSystemModule --> MemorySystemModule
    AgentSystemModule --> ConversationSystemModule
    InputProcessingModule --> AgentSystemModule
```

- **Game Engine**: Calls the agent's `tick` method during each game step and processes agent inputs
- **LLM Integration**: Generates text for messages and decisions, providing the "intelligence" for agents
- **Memory System**: Stores and retrieves agent memories, allowing for persistent knowledge
- **Conversation System**: Manages conversations between agents and players
- **Input Processing**: Handles inputs for agent creation and actions

Sources: [convex/aiTown/agent.ts](), [convex/aiTown/agentOperations.ts](), [convex/init.ts]()

## Database Schema

The Agent System uses several database tables to track agent state and history:

| Table | Purpose |
|-------|---------|
| `memories` | Stores agent memories with semantic embeddings |
| `memoryEmbeddings` | Stores vector embeddings for semantic memory search |
| `embeddingsCache` | Caches text embeddings to reduce redundant LLM calls |
| `messages` | Stores conversation messages |

The schema includes indexes for efficient querying:
- `memories` table has indexes for `embeddingId`, `playerId_type`, and `playerId`
- `memoryEmbeddings` has a vector index for semantic search
- `messages` table has indexes for `conversationId` and `messageUuid`

Sources: [convex/schema.ts:1-27](), [convex/agent/schema.ts:6-53]()

## Configuration Constants

The Agent System's behavior is controlled by numerous constants defined in `constants.ts`:

| Category | Constants |
|----------|-----------|
| Timing | `ACTION_TIMEOUT`, `AGENT_WAKEUP_THRESHOLD` |
| Conversations | `CONVERSATION_DISTANCE`, `CONVERSATION_COOLDOWN`, `PLAYER_CONVERSATION_COOLDOWN` |
| Message Generation | `MESSAGE_COOLDOWN`, `TYPING_TIMEOUT` |
| Activities | `ACTIVITY_COOLDOWN`, `ACTIVITIES` |
| Memory | `NUM_MEMORIES_TO_SEARCH`, `VACUUM_MAX_AGE` |

These constants can be adjusted to tune agent behavior for different gameplay experiences.

Sources: [convex/constants.ts:1-78]()

---

# Page: Agent Behavior and Decision Making

# Agent Behavior and Decision Making

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convex/agent/schema.ts](convex/agent/schema.ts)
- [convex/aiTown/agent.ts](convex/aiTown/agent.ts)
- [convex/aiTown/agentOperations.ts](convex/aiTown/agentOperations.ts)
- [convex/aiTown/conversation.ts](convex/aiTown/conversation.ts)
- [convex/aiTown/game.ts](convex/aiTown/game.ts)
- [convex/aiTown/main.ts](convex/aiTown/main.ts)
- [convex/aiTown/world.ts](convex/aiTown/world.ts)
- [convex/constants.ts](convex/constants.ts)
- [convex/messages.ts](convex/messages.ts)

</details>



## Purpose and Scope

This document explains how AI agents in AI Town make decisions, select activities, and interact with the world and other players. It focuses on the core decision-making loop, activity selection process, and conversation handling. For detailed information about the agent memory system, see [Memory System](#3.2), and for in-depth coverage of conversations, see [Conversation System](#3.3).

## Agent Architecture Overview

Agents in AI Town are autonomous entities that control non-player characters in the virtual world. Each agent makes independent decisions about movement, activities, and social interactions without requiring human input.

```mermaid
flowchart TB
    subgraph "Agent System"
        Agent["Agent Class"]
        AgentOperations["Agent Operations"]
        DecisionMaking["Decision Making Loop"]
        Memory["Memory System"]
    end
    
    Game["Game Engine"] --> |"tick() calls"| Agent
    Agent --> |"schedules"| AgentOperations
    Agent --> |"uses"| DecisionMaking
    Agent <--> |"stores/retrieves"| Memory
    AgentOperations --> |"executes actions"| World["World State"]
    World --> |"provides context"| Agent
```

Sources: [convex/aiTown/agent.ts:26-269](), [convex/aiTown/agentOperations.ts:1-178](), [convex/aiTown/game.ts:46-248]()

## Agent Core Structure

The `Agent` class is the central component responsible for agent behavior. Each agent is associated with a player entity (which represents its physical presence in the world) and maintains several key state properties:

```mermaid
classDiagram
    class Agent {
        id: GameId~'agents'~
        playerId: GameId~'players'~
        toRemember?: GameId~'conversations'~
        lastConversation?: number
        lastInviteAttempt?: number
        inProgressOperation?: Operation
        tick(game, now)
        startOperation(game, now, name, args)
        serialize()
    }
```

Sources: [convex/aiTown/agent.ts:26-42]()

## Agent Decision Loop

The agent decision-making process is implemented in the `tick` method of the `Agent` class, which is called by the game engine on each game step. This method forms the core of agent behavior.

```mermaid
flowchart TD
    Start["tick() called"] --> InProgress{"Has in-progress\noperation?"}
    InProgress -->|"Yes"| CheckTimeout{"Timed out?"}
    CheckTimeout -->|"No"| End["Wait for completion"]
    CheckTimeout -->|"Yes"| ClearOperation["Clear operation"]

    InProgress -->|"No"| InConversation{"In conversation?"}
    ClearOperation --> InConversation
    
    InConversation -->|"Yes"| HandleConversation["Handle conversation\n(accept/reject, message, leave)"]
    
    InConversation -->|"No"| HasMemory{"Has conversation\nto remember?"}
    HasMemory -->|"Yes"| RememberConversation["Start rememberConversation\noperation"]
    
    HasMemory -->|"No"| ActivityCheck{"Doing activity or\npathfinding?"}
    ActivityCheck -->|"No"| DoSomething["Start agentDoSomething\noperation"]
    ActivityCheck -->|"Yes"| ContinueActivity["Continue current\nactivity"]
    
    HandleConversation --> End
    RememberConversation --> End
    DoSomething --> End
    ContinueActivity --> End
```

Sources: [convex/aiTown/agent.ts:52-235]()

## Activity Selection and Behavior

When an agent is not in a conversation or performing another task, it decides what to do next using the `agentDoSomething` operation. The agent can choose to:

1. Perform an activity (like reading, daydreaming, gardening)
2. Wander to a new location
3. Initiate a conversation with another player or agent

The selection process takes into account cooldown periods and recent activities:

```mermaid
flowchart TD
    Start["agentDoSomething called"] --> RecentCheck{"Recently in conversation\nor activity?"}
    RecentCheck -->|"Yes"| Wander["Wander to random location"]
    RecentCheck -->|"No"| RandomActivity["Choose random activity"]
    
    RandomActivity --> ChooseFromList["Select from: reading, daydreaming, gardening"]
    ChooseFromList --> SetActivity["Set activity with emoji and duration"]
    
    Wander --> End["Return to game engine"]
    SetActivity --> End
```

Sources: [convex/aiTown/agentOperations.ts:93-178](), [convex/constants.ts:67-71]()

### Available Activities

The activities available to agents are defined in the constants file:

| Activity Description | Emoji | Duration |
|-----------------|-------|----------|
| Reading a book  | 📖    | 60,000ms |
| Daydreaming     | 🤔    | 60,000ms |
| Gardening       | 🥕    | 60,000ms |

Sources: [convex/constants.ts:67-71]()

## Conversation Management

Agents have sophisticated logic for handling conversations, including initiating, participating in, and ending them.

### Conversation Invitation and Acceptance

When deciding to start a conversation, an agent:

1. Looks for potential candidates who are free
2. Checks if they've recently talked to this person (avoids talking to the same person repeatedly)
3. Decides whether to invite them
4. Has different probability thresholds for accepting invitations from humans vs. other agents

```mermaid
flowchart TD
    Start["Find conversation candidate"] --> Filter["Filter out recently\ntalked-to players"]
    Filter --> Sort["Sort candidates by distance"]
    Sort --> Invite{"Invite player?"}
    
    Invite -->|"Yes"| SendInvite["Send conversation invite"]
    Invite -->|"No"| End["Do something else"]
    
    ReceiveInvite["Receive invite"] --> IsHuman{"Is inviter human?"}
    IsHuman -->|"Yes"| Accept["Accept invitation (100%)"]
    IsHuman -->|"No"| ProbabilityCheck["Random check against\nINVITE_ACCEPT_PROBABILITY (80%)"]
    
    ProbabilityCheck -->|"Pass"| Accept
    ProbabilityCheck -->|"Fail"| Reject["Reject invitation"]
    
    Accept --> WalkOver["Walk towards conversation partner"]
    WalkOver --> StartConversation["Start participating when close enough"]
```

Sources: [convex/aiTown/agent.ts:106-159](), [convex/constants.ts:30-31](), [convex/aiTown/agentOperations.ts:146-168]()

### Message Generation

Once in a conversation, agents generate messages using LLM operations:

1. For starting conversations: `startConversationMessage`
2. For continuing conversations: `continueConversationMessage`
3. For leaving conversations: `leaveConversationMessage`

These operations use the agent's memory and the conversation context to generate appropriate responses.

Sources: [convex/aiTown/agentOperations.ts:46-91](), [convex/aiTown/agent.ts:161-234]()

### Conversation Termination

Agents decide to leave conversations based on several factors:

1. `MAX_CONVERSATION_DURATION` (10 minutes by default)
2. `MAX_CONVERSATION_MESSAGES` (8 messages by default)
3. `AWKWARD_CONVERSATION_TIMEOUT` (if nobody speaks for 60 seconds)

When leaving, the agent may generate a farewell message before departing.

Sources: [convex/aiTown/agent.ts:192-206](), [convex/constants.ts:40-45](), [convex/aiTown/conversation.ts:202-211]()

## Agent Operations System

Agent operations are asynchronous processes that allow agents to perform complex actions like generating messages or analyzing memories. The operation system consists of:

```mermaid
sequenceDiagram
    participant Agent
    participant Game
    participant Scheduler
    participant Operation as "Agent Operation"
    participant World
    
    Agent->>Agent: Make decision in tick()
    Agent->>Game: scheduleOperation(name, args)
    Game->>Scheduler: Add to pendingOperations
    Note over Agent: Set inProgressOperation state
    
    Scheduler->>Operation: Execute operation (agentDoSomething, etc.)
    Operation->>World: Update world state
    Operation->>Agent: Send input via finishDoSomething, etc.
    Agent->>Agent: Clear inProgressOperation
```

Sources: [convex/aiTown/agent.ts:238-257](), [convex/aiTown/agentOperations.ts:1-178](), [convex/aiTown/game.ts:153-156]()

## Configurable Behavior Parameters

Agent behavior can be tuned through various constants defined in the codebase:

| Constant | Value | Description |
|----------|-------|-------------|
| `CONVERSATION_COOLDOWN` | 15,000ms | Time an agent waits after a conversation before starting another |
| `ACTIVITY_COOLDOWN` | 10,000ms | Time an agent waits after an activity before starting another |
| `PLAYER_CONVERSATION_COOLDOWN` | 60,000ms | Time before an agent will talk to the same player again |
| `INVITE_ACCEPT_PROBABILITY` | 0.8 | Probability of accepting invites from other agents |
| `INVITE_TIMEOUT` | 60,000ms | How long an agent will wait for an invite response |
| `AWKWARD_CONVERSATION_TIMEOUT` | 60,000ms | How long to wait if nobody is speaking |
| `MAX_CONVERSATION_DURATION` | 10 minutes | Maximum time in a conversation before leaving |
| `MAX_CONVERSATION_MESSAGES` | 8 | Maximum messages in a conversation before leaving |

Sources: [convex/constants.ts:21-45]()

## Integration with Game Engine

Agents are integrated into the game engine through the Game class, which calls the `tick` method of each agent during each game step:

```mermaid
flowchart LR
    Game["Game Engine"] -->|"beginStep()"| Setup["Initialize step"]
    Setup --> Tick["tick(now)"]
    Tick -->|"For each agent"| AgentTick["agent.tick(game, now)"]
    AgentTick -->|"May schedule"| Operations["Agent Operations"]
    Operations --> SaveStep["saveStep()"]
    SaveStep -->|"Includes"| PendingOps["pendingOperations"]
    PendingOps -->|"Execute after step"| RunOperations["Run scheduled operations"]
```

Sources: [convex/aiTown/game.ts:177-191](), [convex/aiTown/game.ts:206-248]()

## Conclusion

The agent behavior system in AI Town provides autonomous, realistic behavior for non-player characters through a combination of:

1. A decision-making loop that evaluates current state and context
2. Activity selection based on cooldowns and randomization
3. Conversation handling with natural initiation, participation, and termination
4. Integration with the memory system for context-aware responses
5. Asynchronous operations for complex actions

The system is highly configurable through constants that control timing, probabilities, and thresholds, allowing for fine-tuning of agent behavior.

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convex/agent/conversation.ts](convex/agent/conversation.ts)
- [convex/agent/memory.ts](convex/agent/memory.ts)
- [convex/testing.ts](convex/testing.ts)

</details>



The Memory System is a core component of AI Town that enables agents to store, retrieve, and learn from experiences. This system gives agents the ability to remember past conversations, form insights from these memories, and use them to guide future interactions. This document explains how memories are structured, stored, retrieved, and ranked within the Memory System.

For information about how agents make decisions using these memories, see [Agent Behavior and Decision Making](#3.1). For conversations between agents, see [Conversation System](#3.3).

## Memory System Overview

The Memory System provides agents with the ability to form and recall memories, as well as derive insights from them. Memories are stored with vector embeddings for semantic search and ranked based on relevance, importance, and recency.

**Memory System Diagram**

```mermaid
flowchart TD
    subgraph "Memory Creation"
        Conv["Conversation Memory"] --> |"rememberConversation()"| MemStore["Memory Storage"]
        Refl["Reflection Memory"] --> |"reflectOnMemories()"| MemStore
    end
    
    subgraph "Memory Retrieval"
        Search["searchMemories()"] --> |"Vector Search"| VecSearch["memoryEmbeddings Table"]
        VecSearch --> |"Results"| Ranking["rankAndTouchMemories()"]
        Ranking --> |"Top Memories"| Agent["Agent Actions/Conversations"]
    end
    
    MemStore --> |"Store with Embedding"| VecSearch
    Agent --> |"New Experiences"| Conv
    Agent --> |"Periodic Analysis"| Refl
```

Sources: [convex/agent/memory.ts:24-86](), [convex/agent/memory.ts:158-174](), [convex/agent/memory.ts:325-397]()

## Memory Structure and Types

### Memory Database Schema

Memories in AI Town are stored in the `memories` table with associated embeddings in the `memoryEmbeddings` table. Each memory belongs to a specific player/agent and contains metadata about its importance and usage.

```mermaid
erDiagram
    memories ||--|| memoryEmbeddings : "references"
    memories {
        string playerId "GameId<'players'>"
        string description "Text content of memory"
        number importance "Scale of 0-9"
        number lastAccess "Timestamp"
        id embeddingId "References memoryEmbeddings"
        object data "Type-specific data"
    }
    memoryEmbeddings {
        string playerId "GameId<'players'>"
        array embedding "Vector representation"
    }
```

Sources: [convex/agent/memory.ts:18-22](), [convex/agent/memory.ts:272-289]()

### Memory Types

The Memory System supports different types of memories with specialized structures:

1. **Conversation Memories**: Records of past conversations with other players/agents
   - Stores references to the conversation and participants
   - Includes a summary of the conversation

2. **Reflection Memories**: Higher-level insights derived from analyzing multiple memories
   - Contains references to related memories that contributed to the insight
   - Generated through periodic reflection processes

```typescript
export type MemoryType = Memory['data']['type'];
export type MemoryOfType<T extends MemoryType> = Omit<Memory, 'data'> & {
  data: Extract<Memory['data'], { type: T }>;
};
```

Sources: [convex/agent/memory.ts:18-22](), [convex/agent/memory.ts:438-450]()

## Memory Creation Process

### Conversation Memory Creation

When a conversation between agents ends, the system creates a memory of that interaction:

1. The system loads the conversation history and participant data
2. An LLM generates a first-person summary of the conversation
3. The system calculates an importance score for the memory (0-9)
4. The memory is stored with its vector embedding for future retrieval
5. The memory creation may trigger a reflection process

```mermaid
sequenceDiagram
    participant C as "Conversation System"
    participant M as "Memory System"
    participant L as "LLM Service"
    participant DB as "Database"
    
    C->>M: rememberConversation()
    M->>DB: loadConversation()
    M->>DB: loadMessages()
    M->>L: Generate summary
    L-->>M: Conversation summary
    M->>L: Calculate importance
    L-->>M: Importance score
    M->>L: Generate embedding
    L-->>M: Vector embedding
    M->>DB: Insert memory
    M->>M: reflectOnMemories()
```

Sources: [convex/agent/memory.ts:24-86](), [convex/agent/memory.ts:246-269]()

### Memory Importance Calculation

Each memory is assigned an importance score from 0-9, where:
- 0 represents mundane activities (e.g., brushing teeth)
- 9 represents extremely significant events (e.g., a breakup)

The importance is calculated by prompting an LLM with:

```
On the scale of 0 to 9, where 0 is purely mundane (e.g., brushing teeth, making bed) 
and 9 is extremely poignant (e.g., a break up, college acceptance), 
rate the likely poignancy of the following piece of memory.
```

Sources: [convex/agent/memory.ts:246-269]()

## Memory Retrieval and Ranking

### Memory Search Process

Memories are retrieved through a sophisticated process that combines semantic search with recency and importance:

1. Vector search finds semantically relevant memories
2. Results are ranked by a combined score of:
   - Relevance (semantic similarity)
   - Importance (0-9 score)
   - Recency (time since last access)
3. The top memories are returned and their last access time is updated

```mermaid
flowchart TB
    Search["searchMemories()"] --> VecSearch["Vector Search"]
    VecSearch --> |"Candidates (n×MEMORY_OVERFETCH)"| Rank["rankAndTouchMemories()"]
    
    subgraph "Ranking Process"
        Norm["Calculate normalized scores"]
        Combine["Combine scores:\nrelevance + importance + recency"]
        Sort["Sort by overall score"]
        Update["Update lastAccess for retrieved memories"]
    end
    
    Rank --> Norm
    Norm --> Combine
    Combine --> Sort
    Sort --> Update
    Update --> Result["Return top N memories"]
```

Sources: [convex/agent/memory.ts:158-174](), [convex/agent/memory.ts:187-228]()

### Memory Ranking Algorithm

The memory ranking system uses a weighted approach that normalizes and combines multiple factors:

1. **Relevance score**: From vector search similarity
2. **Importance score**: The 0-9 importance value assigned to the memory
3. **Recency score**: Calculated as `0.99^(hoursSinceAccess)`

These scores are normalized to a 0-1 range and combined to create a final score:

```
overallScore = normalizedRelevance + normalizedImportance + normalizedRecency
```

The system also throttles updates to the `lastAccess` time using `MEMORY_ACCESS_THROTTLE` (300,000ms) to prevent excessive database writes.

Sources: [convex/agent/memory.ts:187-228](), [convex/agent/memory.ts:12-15]()

## Memory Reflection System

The Memory Reflection System allows agents to periodically analyze their memories and form higher-level insights:

1. The system checks if enough important memories have accumulated since the last reflection
2. If the sum of importance scores exceeds a threshold (500), reflection is triggered
3. An LLM analyzes the memories to generate 3 high-level insights
4. These insights are stored as new reflection memories with their own importance scores

```mermaid
flowchart TD
    Trigger["Check reflection threshold:\nSum of importance > 500?"]
    Trigger -->|"Yes"| Analyze["Analyze memories with LLM"]
    Trigger -->|"No"| End["Skip reflection"]
    
    Analyze --> Extract["Extract 3 insights"]
    Extract --> Create["Create reflection memories"]
    Create --> Store["Store with embeddings"]
    
    subgraph "Reflection Memory"
        Insight["Insight text"]
        RelatedMem["Related memory IDs"]
        Importance["Calculated importance"]
        Embedding["Vector embedding"]
    end
    
    Store --> Insight
    Store --> RelatedMem
    Store --> Importance
    Store --> Embedding
```

Sources: [convex/agent/memory.ts:325-397](), [convex/agent/memory.ts:291-323]()

## Integration with Conversation System

The Memory System is tightly integrated with the Conversation System, enhancing agent interactions by:

1. **Retrieving relevant memories** before starting a conversation
2. **Using memories in conversation prompts** to inform responses
3. **Referencing previous interactions** to create continuity
4. **Creating new memories** from completed conversations

### Memory Usage in Conversations

When an agent starts or continues a conversation, the system:

1. Creates a search query based on the conversation context
2. Retrieves relevant memories about the other participant
3. Includes these memories in the LLM prompt to inform the agent's response
4. Particularly emphasizes any previous conversations with the same person

```mermaid
sequenceDiagram
    participant A as "Agent System"
    participant C as "Conversation System"
    participant M as "Memory System"
    participant L as "LLM Service"
    
    A->>C: startConversationMessage()
    C->>M: searchMemories()
    M-->>C: Relevant memories
    C->>C: Build prompt with memories
    C->>L: Generate response
    L-->>C: Conversation response
    C-->>A: Return response
    
    Note over C,M: At conversation end
    C->>M: rememberConversation()
    M->>M: Create memory
    M->>M: Maybe trigger reflection
```

Sources: [convex/agent/conversation.ts:13-69](), [convex/agent/conversation.ts:218-227]()

## Memory System Constants and Configuration

The Memory System uses several configuration values that control its behavior:

| Constant | Value | Description |
|----------|-------|-------------|
| `MEMORY_ACCESS_THROTTLE` | 300,000ms | Minimum time between updates to a memory's last access timestamp |
| `MEMORY_OVERFETCH` | 10 | Multiplier for number of memories to fetch before ranking |
| `NUM_MEMORIES_TO_SEARCH` | Configurable | Number of memories to retrieve for a conversation |

Sources: [convex/agent/memory.ts:12-15](), [convex/agent/conversation.ts:9]()

## Key Functions Reference

### Memory Creation and Storage

- `rememberConversation`: Creates a memory from a completed conversation
- `calculateImportance`: Determines the importance score of a memory
- `insertMemory`: Stores a new memory in the database
- `insertReflectionMemories`: Stores reflection memories in the database

### Memory Retrieval and Ranking

- `searchMemories`: Searches for relevant memories using vector embeddings
- `rankAndTouchMemories`: Ranks memory candidates by combined score
- `latestMemoryOfType`: Retrieves the most recent memory of a specific type

### Memory Reflection

- `reflectOnMemories`: Analyzes memories to generate reflective insights
- `getReflectionMemories`: Retrieves memories for reflection analysis

Sources: [convex/agent/memory.ts]()

---

# Page: Conversation System

# Conversation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convex/agent/conversation.ts](convex/agent/conversation.ts)
- [convex/agent/memory.ts](convex/agent/memory.ts)
- [convex/agent/schema.ts](convex/agent/schema.ts)
- [convex/messages.ts](convex/messages.ts)
- [convex/world.ts](convex/world.ts)
- [src/components/Character.tsx](src/components/Character.tsx)
- [src/components/PixiGame.tsx](src/components/PixiGame.tsx)
- [src/components/Player.tsx](src/components/Player.tsx)

</details>



This document covers how conversations between agents and players work in AI Town, from initiation to completion. The conversation system is a core component that enables natural interactions between AI agents and human players, as well as between AI agents themselves.

For information about agent memory, which is closely related to conversations, see [Memory System](#3.2).

## Overview

The conversation system in AI Town manages the full lifecycle of conversations between entities in the virtual town. It handles:

1. Starting conversations
2. Generating appropriate responses
3. Ending conversations gracefully
4. Storing conversation memories
5. Retrieving and using past conversations to inform future interactions

The system leverages LLMs to generate contextually appropriate dialogue based on agent identities, past interactions, and relevant memories.

Sources: [convex/agent/conversation.ts:13-183]()

## Conversation Architecture

```mermaid
graph TD
    A["Conversation Request"] --> B["Context Collection"]
    B --> C["Prompt Construction"]
    C --> D["LLM Message Generation"]
    D --> E["Message Storage"]
    E --> F["UI Display"]
    G["Agent Memory"] --> B
    H["Previous Messages"] --> B
    I["End of Conversation"] --> J["Memory Creation"]
    J --> K["Future Interactions"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The conversation system consists of several interrelated components that work together to enable natural dialogue. The system is primarily implemented in the `convex/agent/conversation.ts` file, with supporting functionality in `convex/agent/memory.ts` and `convex/messages.ts`.

Sources: [convex/agent/conversation.ts:1-353](), [convex/agent/memory.ts:24-86](), [convex/messages.ts:1-53]()

## Conversation States and Flow

Conversations in AI Town have three main phases, each handled by a specific function:

```mermaid
stateDiagram-v2
    [*] --> Starting
    Starting --> InProgress: "startConversationMessage()"
    InProgress --> InProgress: "continueConversationMessage()"
    InProgress --> Ending: "leaveConversationMessage()" 
    Ending --> [*]: "rememberConversation()"
    
    note right of Starting: "Fetch relevant memories"
    note right of InProgress: "Retrieve past messages"
    note right of Ending: "Store in agent memory"
```

1. **Starting**: Using `startConversationMessage()` to generate an initial greeting
2. **In Progress**: Using `continueConversationMessage()` for ongoing dialogue
3. **Ending**: Using `leaveConversationMessage()` to gracefully conclude the conversation

After a conversation ends, it's stored in the agent's memory using `rememberConversation()` from the memory system.

Sources: [convex/agent/conversation.ts:13-183](), [convex/agent/memory.ts:24-86]()

## Conversation Initiation

When a conversation begins, the system performs these steps:

1. Gather context information (player/agent identities, relationships)
2. Retrieve relevant memories about the participants
3. Construct a tailored prompt for the LLM
4. Generate an appropriate greeting message

```typescript
// Key function for starting conversations
export async function startConversationMessage(
  ctx: ActionCtx,
  worldId: Id<'worlds'>,
  conversationId: GameId<'conversations'>,
  playerId: GameId<'players'>,
  otherPlayerId: GameId<'players'>,
): Promise<string> { ... }
```

If the participants have previously interacted, the system retrieves that context to make the conversation more natural.

Sources: [convex/agent/conversation.ts:13-69]()

## Message Generation

The core of the conversation system is the message generation process:

1. **Prompt Construction**:
   - Includes agent identity and goals
   - Incorporates relevant memories
   - References previous conversation history
   - Adds appropriate instructions based on conversation phase

2. **LLM Interaction**:
   - Messages are sent to the LLM with carefully constructed prompts
   - The LLM generates contextually appropriate responses
   - Responses are trimmed and formatted before being returned

```typescript
// Example of the prompt elements that inform message generation
function agentPrompts(
  otherPlayer: { name: string },
  agent: { identity: string; plan: string } | null,
  otherAgent: { identity: string; plan: string } | null,
): string[] { ... }

function relatedMemoriesPrompt(memories: memory.Memory[]): string[] { ... }
```

These helper functions build sections of the LLM prompt that give necessary context for generating appropriate messages.

Sources: [convex/agent/conversation.ts:71-183](), [convex/agent/conversation.ts:185-227]()

## Message Storage and Retrieval

Messages in conversations are stored in the database and can be retrieved for display and for contextualizing future messages.

```typescript
// Retrieve messages for a conversation
export const listMessages = query({
  args: {
    worldId: v.id('worlds'),
    conversationId,
  },
  handler: async (ctx, args) => { ... }
});

// Store a new message
export const writeMessage = mutation({
  args: {
    worldId: v.id('worlds'),
    conversationId,
    messageUuid: v.string(),
    playerId,
    text: v.string(),
  },
  handler: async (ctx, args) => { ... }
});
```

For ongoing conversations, previous messages are retrieved and included in the prompt to the LLM so it can maintain context and generate appropriate responses.

Sources: [convex/messages.ts:6-53](), [convex/agent/conversation.ts:229-247]()

## Conversation Memory

After a conversation ends, it's processed and stored in the agent's memory:

1. The conversation is summarized from the agent's perspective
2. An importance score is calculated for the memory
3. The memory is stored with an embedding for future retrieval
4. The system may trigger a reflection on memories if enough significant memories have accumulated

This memory system allows agents to remember past interactions and reference them in future conversations, creating a sense of persistent relationships between characters.

```typescript
export async function rememberConversation(
  ctx: ActionCtx,
  worldId: Id<'worlds'>,
  agentId: GameId<'agents'>,
  playerId: GameId<'players'>,
  conversationId: GameId<'conversations'>,
) { ... }
```

The function uses the LLM to generate a first-person summary of the conversation from the agent's perspective, including their subjective assessment of the interaction.

Sources: [convex/agent/memory.ts:24-86](), [convex/agent/memory.ts:231-244]()

## Conversation Data Schema

Conversations and their memories are stored in the database according to these schemas:

```mermaid
erDiagram
    MEMORIES ||--o{ MEMORY_EMBEDDINGS : has
    MEMORIES {
        string playerId
        string description
        id embeddingId
        number importance
        number lastAccess
        union data
    }
    MEMORY_EMBEDDINGS {
        string playerId
        float64[] embedding
    }
    MESSAGES {
        string worldId
        string conversationId
        string author
        string messageUuid
        string text
    }
    CONVERSATIONS {
        string id
        number created
        number numMessages
    }
```

Conversation memories specifically use this schema structure:

```typescript
v.object({
  type: v.literal('conversation'),
  conversationId,
  // The other player(s) in the conversation.
  playerIds: v.array(playerId),
})
```

This schema connects conversations to the players/agents involved and enables semantic search for retrieving relevant past conversations.

Sources: [convex/agent/schema.ts:12-31](), [convex/world.ts:230-256]()

## UI Representation

Conversations are represented in the UI through several components:

1. **Speech Indicators**: Characters have speech bubbles when they're actively in a conversation
2. **Typing Indicators**: Visual cues show when a character is thinking or formulating a response
3. **Message Display**: The actual conversation text is displayed in a UI element

The `Player` component checks if a player is in a conversation and displays appropriate indicators:

```typescript
const isSpeaking = !![...game.world.conversations.values()].find(
  (c) => c.isTyping?.playerId === player.id,
);
```

And the `Character` component renders speech bubbles when appropriate:

```typescript
{isSpeaking && (
  <Text x={18} y={-10} scale={0.8} text={'💬'} anchor={{ x: 0.5, y: 0.5 }} />
)}
```

Sources: [src/components/Player.tsx:57-64](), [src/components/Character.tsx:92-95]()

## Previous Conversation Retrieval

The system can retrieve previous conversations between players to inform new interactions:

```typescript
export const previousConversation = query({
  args: {
    worldId: v.id('worlds'),
    playerId,
  },
  handler: async (ctx, args) => {
    // Walks the player's history looking for a nonempty conversation
    // ...
  },
});
```

This functionality helps agents maintain continuity in their relationships with other characters, referencing past interactions in new conversations.

Sources: [convex/world.ts:230-256]()

## Conclusion

The conversation system in AI Town creates natural, contextually appropriate dialogue between agents and players. By integrating with the memory system, it enables persistent relationships to form over time through meaningful interactions. The system's architecture ensures that conversations feel natural and that characters remember important past conversations, contributing to the overall immersive experience of the virtual town.

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.prettierrc](.prettierrc)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [convex/agent/conversation.ts](convex/agent/conversation.ts)
- [convex/agent/memory.ts](convex/agent/memory.ts)
- [convex/util/llm.ts](convex/util/llm.ts)
- [docker-compose.yml](docker-compose.yml)

</details>



This document explains how AI Town integrates with Large Language Models (LLMs) to power agent intelligence. It covers the configuration of different LLM providers, core integration functions, and how LLMs are used for agent conversations and memory retrieval.

For information on LLM configuration options for different providers, see [LLM Configuration](#4.1). For details on how embeddings work in memory search, see [Embeddings and Semantic Search](#4.2).

## LLM Provider Architecture

AI Town is designed to work with multiple LLM providers through a unified interface. The system supports:

1. **Ollama** (default) - For local inference
2. **OpenAI** - Cloud-based API
3. **Together.ai** - Alternative cloud provider
4. **Custom providers** - Any OpenAI-compatible API

Each provider has specific configuration requirements and embedding dimensions.

```mermaid
flowchart TB
    subgraph "LLM Integration Layer"
        LLMConfig["LLMConfig Interface"]
        getLLMConfig["getLLMConfig()"]
        chatCompletion["chatCompletion()"]
        fetchEmbedding["fetchEmbedding()"]
    end

    subgraph "LLM Providers"
        Ollama["Ollama\n(local inference)"]
        OpenAI["OpenAI API"]
        Together["Together.ai"]
        Custom["Custom API\n(OpenAI-compatible)"]
    end

    Agent["Agent System"] --> LLMConfig
    Memory["Memory System"] --> fetchEmbedding
    Conversation["Conversation System"] --> chatCompletion
    
    LLMConfig --> getLLMConfig
    getLLMConfig --> Ollama
    getLLMConfig --> OpenAI
    getLLMConfig --> Together
    getLLMConfig --> Custom
    
    style Agent fill:white
    style Memory fill:white
    style Conversation fill:white
```

Sources: [convex/util/llm.ts:37-110](). [README.md:170-251]()

## Core LLM Functions

The LLM integration layer provides several core functions that abstract the interaction with different LLM providers:

### Chat Completion

The `chatCompletion()` function is the primary method for generating text responses from LLMs. It handles:

- Formatting messages in the expected format for each provider
- Managing temperature and max token settings
- Processing stop words to control response length
- Supporting both streaming and non-streaming responses
- Error handling and retries

### Embedding Generation

The `fetchEmbedding()` function converts text into vector embeddings, which are numerical representations that capture semantic meaning. The embedding dimensions vary by provider:

| Provider    | Embedding Dimension | Default Model               |
|-------------|---------------------|----------------------------|
| OpenAI      | 1536                | text-embedding-ada-002     |
| Together.ai | 768                 | m2-bert-80M-8k-retrieval   |
| Ollama      | 1024                | mxbai-embed-large          |

### Error Handling and Retries

The system implements a robust retry mechanism with exponential backoff to handle API failures:

```mermaid
sequenceDiagram
    participant App as "AI Town"
    participant Retry as "retryWithBackoff()"
    participant LLM as "LLM Provider"
    
    App->>Retry: Request completion/embedding
    Retry->>LLM: API request
    
    alt Success
        LLM-->>Retry: Response
        Retry-->>App: Result
    else Rate limit (429) or Server error (5xx)
        LLM-->>Retry: Error response
        Note over Retry: Wait with backoff
        Retry->>LLM: Retry API request
    else Permanent failure
        LLM-->>Retry: Error response
        Retry-->>App: Error
    end
```

Sources: [convex/util/llm.ts:120-187](), [convex/util/llm.ts:204-258](), [convex/util/llm.ts:289-318]()

## Agent Intelligence Integration

AI Town uses LLMs to power two primary aspects of agent intelligence:

1. **Conversation generation** - Generating realistic dialogue between agents
2. **Memory system** - Creating, retrieving, and reflecting on memories

### Conversation Flow

When agents interact, the conversation system uses LLMs to generate contextually appropriate responses:

```mermaid
flowchart TD
    subgraph "Conversation Generation"
        Start["startConversationMessage()"]
        Continue["continueConversationMessage()"]
        Leave["leaveConversationMessage()"]
    end
    
    subgraph "Context Building"
        QueryData["queryPromptData()"]
        FetchMemories["memory.searchMemories()"]
        FormatPrompt["Format prompt with context"]
    end
    
    subgraph "LLM Integration"
        Embedding["fetchEmbedding()"]
        Chat["chatCompletion()"]
    end
    
    Start --> QueryData
    Continue --> QueryData
    Leave --> QueryData
    
    QueryData --> FetchMemories
    FetchMemories --> Embedding
    
    FetchMemories --> FormatPrompt
    FormatPrompt --> Chat
    
    Chat --> Response["Agent Response"]
    
    style Start fill:white
    style Continue fill:white
    style Leave fill:white
```

The conversation system:
1. Fetches agent details, relationship context, and conversation history
2. Retrieves relevant memories using embedding-based semantic search
3. Constructs a detailed prompt with context information
4. Generates appropriate responses using the LLM

Sources: [convex/agent/conversation.ts:13-183](), [convex/agent/conversation.ts:249-346]()

### Memory System

The memory system uses LLMs for several crucial functions:

1. **Memory creation** - Summarizing conversations into memories
2. **Importance calculation** - Rating memory significance (0-9 scale)
3. **Memory retrieval** - Finding relevant memories using semantic similarity
4. **Reflection** - Generating higher-level insights from multiple memories

```mermaid
flowchart TB
    subgraph "Memory Creation"
        RememberConv["rememberConversation()"]
        CalcImportance["calculateImportance()"]
    end
    
    subgraph "Memory Retrieval"
        SearchMem["searchMemories()"]
        RankMem["rankAndTouchMemories()"]
    end
    
    subgraph "Memory Reflection"
        Reflect["reflectOnMemories()"]
        InsertReflect["insertReflectionMemories()"]
    end
    
    subgraph "LLM Integration"
        ChatCompletion["chatCompletion()"]
        VectorSearch["ctx.vectorSearch()"]
        Embedding["fetchEmbedding()"]
    end
    
    RememberConv --> ChatCompletion
    RememberConv --> Embedding
    CalcImportance --> ChatCompletion
    
    SearchMem --> VectorSearch
    RankMem --> MemoryRanked["Ranked Memories"]
    
    Reflect --> ChatCompletion
    Reflect --> Embedding
    Reflect --> InsertReflect
    
    style RememberConv fill:white
    style SearchMem fill:white
    style Reflect fill:white
```

Sources: [convex/agent/memory.ts:24-86](), [convex/agent/memory.ts:158-227](), [convex/agent/memory.ts:325-397]()

## Configuration Process

Setting up an LLM provider requires configuration in both code and environment variables.

### Default Configuration (Ollama)

By default, AI Town is configured to use Ollama for local inference:

```mermaid
flowchart LR
    subgraph "Default Configuration"
        OLLAMA["Ollama Provider"]
        LLama3["Chat: llama3"]
        Embed["Embeddings: mxbai-embed-large"]
    end
    
    subgraph "Environment Variables"
        OLLAMA_HOST["OLLAMA_HOST"]
        OLLAMA_MODEL["OLLAMA_MODEL"]
        OLLAMA_EMBEDDING_MODEL["OLLAMA_EMBEDDING_MODEL"]
    end
    
    User["User/Developer"] -->|"1. Install Ollama"| Ollama["Ollama App"]
    User -->|"2. Pull model"| Models["ollama pull llama3"]
    User -->|"3. Configure (optional)"| OLLAMA_HOST
    User -->|"3. Configure (optional)"| OLLAMA_MODEL
    User -->|"3. Configure (optional)"| OLLAMA_EMBEDDING_MODEL
    
    OLLAMA_HOST --> OLLAMA
    OLLAMA_MODEL --> LLama3
    OLLAMA_EMBEDDING_MODEL --> Embed
    
    style User fill:white
    style Ollama fill:white
    style Models fill:white
```

### Switching to Cloud Providers

To use cloud providers like OpenAI or Together.ai, you need to:

1. Modify the `EMBEDDING_DIMENSION` in `convex/util/llm.ts` to match the provider
2. Set appropriate environment variables using `npx convex env set`

```mermaid
flowchart TB
    subgraph "Code Change"
        EMBEDDING_DIM["Set EMBEDDING_DIMENSION"]
    end
    
    subgraph "Environment Variables"
        API_KEY["Set API_KEY"]
        MODELS["Set models (optional)"]
    end
    
    subgraph "Provider Selection"
        OpenAI["OpenAI\n1536 dimensions"]
        Together["Together.ai\n768 dimensions"]
    end
    
    EMBEDDING_DIM -->|"OpenAI"| OpenAI
    EMBEDDING_DIM -->|"Together.ai"| Together
    
    API_KEY -->|"OPENAI_API_KEY"| OpenAI
    API_KEY -->|"TOGETHER_API_KEY"| Together
    
    MODELS -->|"OPENAI_CHAT_MODEL\nOPENAI_EMBEDDING_MODEL"| OpenAI
    MODELS -->|"TOGETHER_CHAT_MODEL\nTOGETHER_EMBEDDING_MODEL"| Together
    
    style EMBEDDING_DIM fill:white
    style API_KEY fill:white
    style MODELS fill:white
```

Sources: [convex/util/llm.ts:1-110](), [README.md:175-235]()

## Docker Deployment Considerations

When deploying with Docker, additional configuration is needed to connect to Ollama:

1. Configure Docker to connect to the host machine where Ollama is running
2. Set the `OLLAMA_HOST` environment variable to point to the host

```mermaid
flowchart LR
    subgraph "Docker Container"
        Backend["AI Town Backend"]
        EnvVar["OLLAMA_HOST=\nhttp://host.docker.internal:11434"]
    end
    
    subgraph "Host Machine"
        Ollama["Ollama Service\n(port 11434)"]
    end
    
    Backend -->|"LLM API Requests"| EnvVar
    EnvVar -->|"Forward to host"| Ollama
    
    style Backend fill:white
    style Ollama fill:white
```

Sources: [README.md:153-168](), [docker-compose.yml:1-54]()

## Debugging and Troubleshooting

When working with LLM integration, common issues include:

1. **Connectivity problems** - Especially when using Docker with Ollama
2. **Model availability** - Missing models that need to be pulled
3. **Dimension mismatches** - When changing providers without updating embeddings
4. **API rate limits** - Especially with cloud providers

For Ollama connectivity issues, the system will attempt to automatically pull missing models:

```typescript
// When a model is not found, the system attempts to pull it
if (result.status === 404 && config.provider === 'ollama') {
  await tryPullOllama(body.model!, error);
}
```

For dimension mismatches, the system includes validation:

```typescript
if (EMBEDDING_DIMENSION !== OPENAI_EMBEDDING_DIMENSION) {
  throw new Error('EMBEDDING_DIMENSION must be 1536 for OpenAI');
}
```

Sources: [convex/util/llm.ts:161-168](), [convex/util/llm.ts:47-52](), [README.md:514-631]()

## Conclusion

The LLM integration in AI Town provides a flexible system for working with different LLM providers, supporting both local inference with Ollama and cloud providers like OpenAI and Together.ai. This architecture powers the intelligent behaviors of agents, including realistic conversations and a memory system with semantic search capabilities.

The system is designed to be configurable and extensible, allowing developers to choose the most appropriate LLM solution for their deployment scenario.

---

# Page: LLM Configuration

# LLM Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.prettierrc](.prettierrc)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [convex/util/llm.ts](convex/util/llm.ts)
- [docker-compose.yml](docker-compose.yml)

</details>



This document explains how to configure different Language Model (LLM) providers in AI Town. AI Town supports multiple LLM providers including Ollama (local inference), OpenAI, Together.ai, and custom OpenAI-compatible APIs. This page covers provider-specific configuration, embedding dimensions, environment variables, and containerization considerations.

For information about how embeddings are generated and used for semantic search, see [Embeddings and Semantic Search](#4.2).

## Configuration Overview

AI Town's LLM integration utilizes two main types of LLM features:
1. **Chat completion** - For generating agent responses and decision-making
2. **Embeddings** - For vectorizing memories and text to enable semantic search

The configuration system automatically detects which LLM provider to use based on environment variables and handles the appropriate API calls for each provider.

```mermaid
flowchart TD
    A["Application Code"] --> B["getLLMConfig()"]
    B --> C{"Detect Provider"}
    C -->|"OPENAI_API_KEY set"| D["OpenAI Config"]
    C -->|"TOGETHER_API_KEY set"| E["Together.ai Config"]
    C -->|"LLM_API_URL set"| F["Custom API Config"]
    C -->|"No specific keys set"| G["Ollama Config (Default)"]
    D --> H["LLM Operations"]
    E --> H
    F --> H
    G --> H
    H --> I["Chat Completions"]
    H --> J["Embeddings"]
```

Sources: [convex/util/llm.ts:36-110]()

## LLM Provider Configuration

### Embedding Dimensions

Each LLM provider uses different vector dimensions for embeddings. This must be configured correctly:

| Provider | Embedding Dimension | Default Embedding Model |
|----------|---------------------|-------------------------|
| OpenAI | 1536 | text-embedding-ada-002 |
| Together.ai | 768 | togethercomputer/m2-bert-80M-8k-retrieval |
| Ollama | 1024 | mxbai-embed-large |

You must set the appropriate dimension in the code:

```mermaid
flowchart LR
    A["Set EMBEDDING_DIMENSION in llm.ts"] --> B["Match dimension to your provider"]
    B --> C["OpenAI: 1536"]
    B --> D["Together.ai: 768"]
    B --> E["Ollama: 1024"]
    C & D & E --> F["System validates dimension matches provider"]
```

Sources: [convex/util/llm.ts:3-7](), [convex/util/llm.ts:48-98]()

### Ollama (Default)

Ollama is the default LLM provider for local inference. No API key is required, but Ollama must be installed and running locally.

To configure:
1. Install [Ollama](https://ollama.com/)
2. Run `ollama serve` (or open the Ollama app)
3. Pull the required models: `ollama pull llama3` and `ollama pull mxbai-embed-large`

You can customize the Ollama configuration with these environment variables:

| Environment Variable | Purpose | Default |
|----------------------|---------|---------|
| OLLAMA_HOST | URL to Ollama API | http://127.0.0.1:11434 |
| OLLAMA_MODEL | Chat completion model | llama3 |
| OLLAMA_EMBEDDING_MODEL | Embedding model | mxbai-embed-large |

To set these variables:
```
npx convex env set OLLAMA_HOST http://localhost:11434
npx convex env set OLLAMA_MODEL llama3
npx convex env set OLLAMA_EMBEDDING_MODEL mxbai-embed-large
```

Sources: [convex/util/llm.ts:91-109](), [README.md:176-186]()

### OpenAI

To use OpenAI, you need to:

1. Set the embedding dimension in `convex/util/llm.ts`:
   ```javascript
   export const EMBEDDING_DIMENSION = OPENAI_EMBEDDING_DIMENSION;
   ```

2. Set your OpenAI API key:
   ```
   npx convex env set OPENAI_API_KEY 'your-key'
   ```

3. (Optional) Configure specific models:
   ```
   npx convex env set OPENAI_CHAT_MODEL 'gpt-4o-mini'
   npx convex env set OPENAI_EMBEDDING_MODEL 'text-embedding-ada-002'
   ```

Sources: [convex/util/llm.ts:48-60](), [README.md:198-216]()

### Together.ai

To use Together.ai:

1. Set the embedding dimension in `convex/util/llm.ts`:
   ```javascript
   export const EMBEDDING_DIMENSION = TOGETHER_EMBEDDING_DIMENSION;
   ```

2. Set your Together.ai API key:
   ```
   npx convex env set TOGETHER_API_KEY 'your-key'
   ```

3. (Optional) Configure specific models:
   ```
   npx convex env set TOGETHER_CHAT_MODEL 'meta-llama/Llama-3-8b-chat-hf'
   npx convex env set TOGETHER_EMBEDDING_MODEL 'togethercomputer/m2-bert-80M-8k-retrieval'
   ```

Sources: [convex/util/llm.ts:61-74](), [README.md:216-234]()

### Custom OpenAI-compatible API

You can use any OpenAI-compatible API by setting these environment variables:

```
npx convex env set LLM_API_URL 'your-url'
npx convex env set LLM_API_KEY 'your-key'  # Optional if not required
npx convex env set LLM_MODEL 'your-chat-model'
npx convex env set LLM_EMBEDDING_MODEL 'your-embedding-model'
```

You must also make sure to set the correct `EMBEDDING_DIMENSION` in `convex/util/llm.ts` to match your embedding model's output size.

Sources: [convex/util/llm.ts:75-90](), [README.md:235-251]()

## LLM Integration Architecture

The LLM system consists of several key components that work together to provide chat completion and embedding functionality:

```mermaid
flowchart TD
    subgraph "LLM Configuration System"
        A["getLLMConfig()"] --> B["LLMConfig Interface"]
        B --> |"Configuration for"| C["Chat Completion"]
        B --> |"Configuration for"| D["Embeddings"]
    end
    
    subgraph "API Interaction"
        C --> E["chatCompletion()"]
        D --> F["fetchEmbedding()"]
        D --> G["fetchEmbeddingBatch()"]
        E & F & G --> H["retryWithBackoff()"]
    end
    
    subgraph "Provider-specific Handling"
        H --> I["OpenAI API"]
        H --> J["Together.ai API"]
        H --> K["Ollama API"]
        H --> L["Custom API"]
        K --> M["ollamaFetchEmbedding()"]
        K --> N["tryPullOllama()"]
    end
```

Sources: [convex/util/llm.ts:37-110](), [convex/util/llm.ts:120-258](), [convex/util/llm.ts:688-706]()

## Docker Integration

When running AI Town with Docker, additional configuration is needed for Ollama to work correctly:

```mermaid
flowchart TD
    A["Docker Container"] --> B{"Connect to Ollama"}
    B -->|"Direct Connection"| C["Set OLLAMA_HOST"]
    C -->|"For Docker"| D["http://host.docker.internal:11434"]
    B -->|"Connection Issues"| E["Use socat to bridge"]
    E --> F["socat TCP-LISTEN:11434,fork TCP:$HOST_IP:11434"]
```

To configure Docker to connect to Ollama on the host machine:

```
npx convex env set OLLAMA_HOST http://host.docker.internal:11434
```

You can test the connection with:

```
docker compose exec backend /bin/bash curl http://host.docker.internal:11434
```

Sources: [README.md:157-165](), [docker-compose.yml:1-54]()

## Changing LLM Providers

When switching between LLM providers or changing embedding models, you should reset your database as the embedding dimensions will change:

1. Wipe the database:
   ```
   npx convex run testing:wipeAllTables
   ```

2. Reinitialize:
   ```
   npx convex run init
   ```

This is necessary because the vector database's dimension must match the embedding model's output dimension.

Sources: [README.md:252-258](), [README.md:517-530]()

## Error Handling and Retries

The LLM configuration system includes robust error handling and retry mechanisms:

```mermaid
flowchart TD
    A["LLM API Request"] --> B["retryWithBackoff()"]
    B --> C{"Success?"}
    C -->|"Yes"| D["Return Result"]
    C -->|"No"| E{"Retriable Error?"}
    E -->|"Yes"| F["Wait with Backoff"]
    F --> B
    E -->|"No"| G["Throw Error"]
    
    subgraph "Retry Backoff Strategy"
        H["1st Retry: 1000ms"]
        I["2nd Retry: 10000ms"]
        J["3rd Retry: 20000ms"]
    end
```

The system uses a retry backoff strategy with increasing wait times between retries and handles provider-specific errors appropriately.

Sources: [convex/util/llm.ts:285-318]()

## Validation and Error Detection

The system validates configuration consistency and provides helpful error messages:

```mermaid
flowchart TD
    A["Application Startup"] --> B["detectMismatchedLLMProvider()"]
    B --> C{"Check EMBEDDING_DIMENSION"}
    C -->|"OpenAI: 1536"| D["Validate OPENAI_API_KEY exists"]
    C -->|"Together: 768"| E["Validate TOGETHER_API_KEY exists"]
    C -->|"Ollama: 1024"| F["No validation needed"]
    C -->|"Other"| G["Validate LLM_API_URL exists"]
    D & E & F & G -->|"Missing Configuration"| H["Throw Helpful Error"]
    D & E & F & G -->|"Valid"| I["Continue"]
```

Sources: [convex/util/llm.ts:9-35]()

---

# Page: Embeddings and Semantic Search

# Embeddings and Semantic Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierrc](.prettierrc)
- [convex/agent/conversation.ts](convex/agent/conversation.ts)
- [convex/agent/memory.ts](convex/agent/memory.ts)
- [convex/util/llm.ts](convex/util/llm.ts)

</details>



This document explains how AI Town generates and utilizes embeddings for semantic memory search. Embeddings are vector representations of text that enable the system to find semantically similar content, which is crucial for the agent memory system. 

For information about the memory system architecture, see [Memory System](#3.2).

## Overview

The embedding system in AI Town allows agents to:

1. Store memories with associated vector embeddings
2. Search for relevant memories based on semantic similarity
3. Rank memories by relevance, importance, and recency
4. Utilize memories during conversations and decision-making

```mermaid
flowchart TD
    A["Natural Language Text"] --> B["Embedding Generation"]
    B --> C["Vector Representation"]
    C --> D["Vector Database Storage"]
    E["Query Text"] --> F["Query Embedding"]
    F --> G["Vector Similarity Search"]
    D --> G
    G --> H["Memory Ranking"]
    H --> I["Relevant Memories"]
```

Sources: [convex/agent/memory.ts:158-174](), [convex/util/llm.ts:255-258]()

## Embedding Generation Architecture

AI Town supports multiple LLM providers for generating embeddings, each with different embedding dimensions:

| Provider    | Embedding Dimension | Default Model               | Environment Variable    |
|-------------|---------------------|-----------------------------|-----------------------|
| OpenAI      | 1536                | text-embedding-ada-002      | OPENAI_API_KEY        |
| Together.ai | 768                 | m2-bert-80M-8k-retrieval    | TOGETHER_API_KEY      |
| Ollama      | 1024                | mxbai-embed-large           | OLLAMA_HOST           |
| Custom      | Configurable        | Specified in env variable   | LLM_API_URL           |

The system detects which provider to use based on environment variables and ensures the embedding dimension constant matches the selected provider.

```mermaid
flowchart TD
    A["Text Input"] --> B{"LLM Provider"}
    B -->|OpenAI| C["fetchEmbedding\n(OpenAI API)"]
    B -->|Together.ai| D["fetchEmbedding\n(Together.ai API)"]
    B -->|Ollama| E["ollamaFetchEmbedding"]
    B -->|Custom| F["fetchEmbedding\n(Custom API)"]
    C --> G["Vector Embedding"]
    D --> G
    E --> G
    F --> G
```

Sources: [convex/util/llm.ts:3-109](), [convex/util/llm.ts:255-258](), [convex/util/llm.ts:688-706]()

## Memory Storage With Embeddings

When a new memory is created, an embedding is generated for its description and stored in the database. The memory system uses a two-table approach:

```mermaid
erDiagram
    memories ||--|| memoryEmbeddings : "references"
    memories {
        id id
        string playerId
        id embeddingId
        string description
        number importance
        number lastAccess
        object data
    }
    memoryEmbeddings {
        id id
        string playerId
        array embedding
    }
```

The `insertMemory` mutation follows this process:

1. Generate an embedding for the memory description
2. Insert the embedding into the `memoryEmbeddings` table
3. Insert the memory with a reference to the embedding

Sources: [convex/agent/memory.ts:273-289](), [convex/agent/memory.ts:69-70]()

## Semantic Search Implementation

Semantic search is implemented using Convex's vector search capability. The `searchMemories` function:

1. Takes a search embedding vector
2. Queries the database for similar vectors using `ctx.vectorSearch`
3. Ranks the results by combining relevance, importance, and recency
4. Returns the top N most relevant memories

```mermaid
sequenceDiagram
    participant Client
    participant searchMemories
    participant vectorSearch as "Convex Vector Search"
    participant rankAndTouchMemories
    participant DB as "Database"
    
    Client->>searchMemories: query(searchEmbedding, n)
    searchMemories->>vectorSearch: search(embedding, limit=n×OVERFETCH)
    vectorSearch->>DB: query with vector similarity
    DB->>vectorSearch: candidate memories with scores
    vectorSearch->>searchMemories: candidates
    searchMemories->>rankAndTouchMemories: rank(candidates, n)
    rankAndTouchMemories->>DB: get full memory objects
    DB->>rankAndTouchMemories: memory objects
    rankAndTouchMemories->>rankAndTouchMemories: calculate scores
    rankAndTouchMemories->>DB: update lastAccess time
    rankAndTouchMemories->>searchMemories: ranked memories
    searchMemories->>Client: top n memories
```

Sources: [convex/agent/memory.ts:158-174](), [convex/agent/memory.ts:187-227]()

### Memory Ranking Algorithm

The `rankAndTouchMemories` function ranks memories using a sophisticated algorithm that considers:

1. **Relevance**: The vector similarity score from the search
2. **Importance**: A value (0-9) assigned to the memory when created
3. **Recency**: How recently the memory was accessed

Each factor is normalized to a range of [0,1], and the overall score is the sum of all three normalized values. This ensures a balance between finding semantically relevant memories, important memories, and recently accessed ones.

```mermaid
flowchart LR
    A["Vector Similarity Score"] --> D["Normalize"]
    B["Memory Importance"] --> E["Normalize"]
    C["Recency Score"] --> F["Normalize"]
    D --> G["Combined Score"]
    E --> G
    F --> G
    G --> H["Sort by Score"]
    H --> I["Return Top N"]
```

Sources: [convex/agent/memory.ts:187-227](), [convex/agent/memory.ts:176-185]()

## Embeddings in Agent Conversations

The agent system heavily relies on embeddings to enhance conversations with contextually relevant memories:

```mermaid
flowchart TD
    A["Conversation Context\n(e.g., 'X is talking to Y')"] --> B["Generate Embedding"]
    B --> C["Search Memories"]
    C --> D["Rank by\nRelevance, Importance, Recency"]
    D --> E["Top N Memories"]
    E --> F["Include in LLM Prompt"]
    F --> G["Generate Response"]
```

The conversation system uses this process in three key functions:

1. **startConversationMessage**: Finds relevant memories when starting a conversation
2. **continueConversationMessage**: Retrieves context-appropriate memories during ongoing conversations
3. **leaveConversationMessage**: Uses memories to craft appropriate conversation endings

The system also stores conversations as memories, enabling future reference:

```mermaid
sequenceDiagram
    participant Agent
    participant Memory
    participant LLM
    
    Agent->>Memory: Search for relevant memories
    Memory->>Agent: Return related memories
    Agent->>LLM: Generate message with memory context
    LLM->>Agent: Return response
    Agent->>Memory: Store conversation as new memory
    Memory->>Memory: Generate embedding for conversation
    Memory->>Memory: Calculate importance
```

Sources: [convex/agent/conversation.ts:13-69](), [convex/agent/memory.ts:24-86]()

## Memory Importance Calculation

When storing memories, the system calculates an "importance" value (0-9) using the LLM itself. This helps prioritize significant memories during retrieval:

```mermaid
flowchart TD
    A["Memory Description"] --> B["LLM Request\n(Rate importance 0-9)"]
    B --> C["Parse Importance Value"]
    C --> D["Store with Memory"]
```

The importance rating ranges from 0 (mundane events like brushing teeth) to 9 (highly significant events like a breakup). This value helps surface important memories even if they aren't the most recent or semantically relevant.

Sources: [convex/agent/memory.ts:246-269]()

## Memory Reflection System

AI Town also includes a reflection system that periodically processes memories to generate higher-level insights:

1. When enough important memories accumulate (importance sum > 500)
2. The system asks the LLM to generate insights based on recent memories
3. These insights are stored as new "reflection" memories with their own embeddings
4. Reflections reference the original memories that informed them

This creates a more human-like memory hierarchy where specific memories inform general insights.

Sources: [convex/agent/memory.ts:325-397](), [convex/agent/memory.ts:291-323]()

## Conclusion

The embedding and semantic search system forms the foundation of AI Town's memory capabilities. By converting text to vector embeddings and using similarity search, agents can access contextually relevant past experiences during interactions, creating more coherent and contextually aware conversations.

---

# Page: Frontend System

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/convex-bg.webp](assets/convex-bg.webp)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/App.tsx](src/App.tsx)
- [src/components/ConvexClientProvider.tsx](src/components/ConvexClientProvider.tsx)
- [src/components/FreezeButton.tsx](src/components/FreezeButton.tsx)
- [src/components/PoweredByConvex.tsx](src/components/PoweredByConvex.tsx)
- [src/components/buttons/Button.tsx](src/components/buttons/Button.tsx)
- [src/components/buttons/MusicButton.tsx](src/components/buttons/MusicButton.tsx)
- [src/index.css](src/index.css)

</details>



The Frontend System of AI Town provides the user interface and interactive elements for the virtual town simulation. Built using React, Tailwind CSS, and PixiJS, it renders the game world, handles user interactions, displays UI elements, and communicates with the Convex backend.

For details on game rendering specifically, see [Game Rendering](#5.1), and for information about UI components, see [User Interface Components](#5.2).

## Architecture Overview

The frontend follows a component-based architecture with React as the foundation. The main application (`App.tsx`) contains the game component and UI elements, while the Convex client provider establishes connection with the backend.

```mermaid
graph TD
    A["ConvexClientProvider"] --> B["App Component"]
    B --> C["Game Component"]
    B --> D["UI Components"]
    B --> E["Modals & Notifications"]
    C <--> F["Convex Backend"]
    D <--> F
    
    subgraph "Frontend Components"
        C
        D --> D1["Buttons (Freeze, Music, Interact)"]
        D --> D2["Help Modal"]
        D --> D3["Conversations UI"]
        E --> E1["ToastContainer"]
    end
```

Sources: [src/App.tsx:1-114](), [src/components/ConvexClientProvider.tsx:1-30]()

## Core Components

### App Component

The main `App` component serves as the entry point for the frontend application. It:
- Contains the overall layout of the game
- Includes the main Game component
- Provides interactive UI elements like modals and buttons
- Sets up notification handling with ToastContainer

```mermaid
flowchart TD
    A["App Component"] --> B["Game Component"]
    A --> C["ReactModal (Help)"]
    A --> D["Footer with Buttons"]
    D --> D1["FreezeButton"]
    D --> D2["MusicButton"]
    D --> D3["InteractButton"]
    D --> D4["Help Button"]
    A --> E["ToastContainer"]
```

Sources: [src/App.tsx:1-114]()

### ConvexClientProvider

This component establishes the connection to the Convex backend service:

```mermaid
flowchart TD
    A["ConvexClientProvider"] --> B["ConvexReactClient"]
    B -- "initialization" --> C["convexUrl() function"]
    A --> D["ConvexProvider"]
    D --> E["Children Components"]
```

The ConvexClientProvider determines the Convex deployment URL and initializes a client that provides backend connectivity to all child components.

Sources: [src/components/ConvexClientProvider.tsx:1-30]()

## UI Component System

AI Town implements a consistent UI system with reusable components that maintain a pixel-art aesthetic.

### Button Component

The `Button` component serves as the base for all interactive buttons in the UI:

```mermaid
flowchart TD
    A["Button Component"] --> B["Props"]
    B --> B1["className"]
    B --> B2["href"]
    B --> B3["imgUrl"]
    B --> B4["onClick"]
    B --> B5["title"]
    B --> B6["children"]
    A --> C["Rendered Button"]
    C --> C1["Image"]
    C --> C2["Text Content"]
```

Sources: [src/components/buttons/Button.tsx:1-32]()

### Specialized Buttons

The application includes specialized buttons that extend the base Button functionality:

1. **FreezeButton**: Controls the simulation state (freeze/unfreeze)
2. **MusicButton**: Toggles background music using @pixi/sound
3. **InteractButton**: Enables player interaction with the game world

Example usage in FreezeButton:

```typescript
const stopAllowed = useQuery(api.testing.stopAllowed) ?? false;
const defaultWorld = useQuery(api.world.defaultWorldStatus);
const unfreeze = useMutation(api.testing.resume);
const freeze = useMutation(api.testing.stop);
```

Sources: [src/components/FreezeButton.tsx:1-36](), [src/components/buttons/MusicButton.tsx:1-53]()

## Styling System

AI Town uses a combination of Tailwind CSS utilities and custom styling to achieve its distinctive pixel-art aesthetic:

```mermaid
flowchart TD
    A["Styling System"] --> B["Tailwind CSS"]
    A --> C["Custom CSS (index.css)"]
    A --> D["Custom Fonts"]
    
    C --> C1["Game Elements"]
    C1 --> C1a[".game-background"]
    C1 --> C1b[".game-title"]
    C1 --> C1c[".game-frame"]
    
    C --> C2["UI Elements"]
    C2 --> C2a[".button"]
    C2 --> C2b[".bubble"]
    C2 --> C2c[".box"]
    C2 --> C2d[".chats"]
    
    D --> D1["Upheaval Pro (Display)"]
    D --> D2["VCR OSD Mono (Body)"]
```

The CSS includes custom border image techniques to create the pixel-art UI elements with proper border styling.

Sources: [src/index.css:1-186]()

## Convex Integration

The frontend integrates with the Convex backend through React hooks provided by the Convex React library:

```mermaid
flowchart LR
    A["Frontend Components"] --> B["Convex Hooks"]
    B --> B1["useQuery"]
    B --> B2["useMutation"]
    
    B1 --> C["Convex Backend"]
    B2 --> C
    
    subgraph "Example Usages"
        D1["FreezeButton: api.testing.stopAllowed"]
        D2["MusicButton: api.music.getBackgroundMusic"]
    end
    
    B1 --> D1
    B1 --> D2
```

This integration enables real-time data synchronization and state management across the application.

Sources: [src/components/FreezeButton.tsx:1-36](), [src/components/buttons/MusicButton.tsx:1-53](), [src/components/ConvexClientProvider.tsx:1-30]()

## Game Component

The Game component is the core of the frontend that:
- Creates and manages the PixiJS application
- Renders the game world, characters and environment
- Handles user input and interaction
- Communicates with the Convex backend for game state

For more details on the game rendering system, see [Game Rendering](#5.1).

## Asset Management

The frontend manages various assets to create the game's visual and auditory experience:

1. **Fonts**: Custom pixel fonts loaded via CSS
   - "Upheaval Pro" for headings and display text
   - "VCR OSD Mono" for body text

2. **Images**: 
   - UI elements (buttons, frames, bubbles)
   - Game assets (characters, backgrounds)
   - Icons for buttons and UI elements

3. **Audio**:
   - Background music managed by the MusicButton component
   - Sound effects using @pixi/sound library

All these assets combine to create AI Town's distinctive pixel art aesthetic and atmosphere.

Sources: [src/index.css:1-186](), [src/components/buttons/MusicButton.tsx:1-53]()

## Frontend-Backend Communication

The frontend communicates with the Convex backend in two primary ways:

1. **Data Queries** (using `useQuery`):
   - Fetch game state, world status, music URLs
   - Retrieve character information and positions
   - Get conversation history and messages

2. **Mutations** (using `useMutation`):
   - Update game state (freeze/unfreeze)
   - Send player actions and movements
   - Manage player interactions with agents

This two-way communication enables the real-time, interactive nature of the AI Town simulation.

For more details on how the frontend and backend integrate, see [Frontend-Backend Integration](#5.3).

Sources: [src/components/FreezeButton.tsx:1-36](), [src/components/ConvexClientProvider.tsx:1-30]()

---

# Page: Game Rendering

# Game Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convex/world.ts](convex/world.ts)
- [src/components/Character.tsx](src/components/Character.tsx)
- [src/components/Game.tsx](src/components/Game.tsx)
- [src/components/Messages.tsx](src/components/Messages.tsx)
- [src/components/PixiGame.tsx](src/components/PixiGame.tsx)
- [src/components/PixiStaticMap.tsx](src/components/PixiStaticMap.tsx)
- [src/components/PixiViewport.tsx](src/components/PixiViewport.tsx)
- [src/components/Player.tsx](src/components/Player.tsx)
- [src/components/PlayerDetails.tsx](src/components/PlayerDetails.tsx)

</details>



This document explains how the game world in AI Town is rendered using PixiJS, a WebGL-based rendering library. It covers the components and systems responsible for displaying the map, characters, animations, and handling user interactions within the game world.

For information about the game engine and state management that provides the data being rendered, see [Game Engine](#2.2). For details about the UI components surrounding the game area, see [User Interface Components](#5.2).

## Rendering Architecture Overview

The game rendering system follows a component-based approach with a clear hierarchy of rendering components. The system takes game state data from the Convex backend and translates it into visual elements displayed in the browser.

### Component Hierarchy Diagram

```mermaid
flowchart TD
    Game["Game Component"]
    Stage["PIXI Stage"]
    PixiGame["PixiGame Component"]
    PixiViewport["Viewport"]
    PixiStaticMap["PixiStaticMap"]
    Player["Player Components"]
    Character["Character Components"]
    ServerGame["ServerGame"]
    
    Game -->|"Creates"| Stage
    Stage -->|"Contains"| PixiGame
    PixiGame -->|"Uses"| PixiViewport
    PixiViewport -->|"Contains"| PixiStaticMap
    PixiViewport -->|"Contains"| Player
    Player -->|"Renders"| Character
    PixiGame -->|"Reads from"| ServerGame
```

Sources: [src/components/Game.tsx:1-85](), [src/components/PixiGame.tsx:1-132]()

### Key Components

| Component | Purpose |
|-----------|---------|
| `Game` | Top-level component that creates the game container and PIXI Stage |
| `PixiGame` | Manages game rendering, player interactions, and viewport control |
| `PixiViewport` | Provides panning, zooming, and navigation of the game world |
| `PixiStaticMap` | Renders the static map tiles and animated map elements |
| `Player` | Renders player entities with appropriate animations and states |
| `Character` | Handles character sprite rendering, animations, and indicators |

Sources: [src/components/Game.tsx:17-85](), [src/components/PixiGame.tsx:18-131]()

## Map Rendering

The game world map is rendered as a series of tiled layers with static and animated elements.

### Static Map Rendering Process

```mermaid
flowchart TD
    WorldMap["WorldMap Data"]
    Tileset["Tileset Texture"]
    TileTextures["Individual Tile Textures"]
    MapLayers["Background & Object Layers"]
    Container["PIXI Container"]
    
    WorldMap -->|"Contains"| Tileset
    WorldMap -->|"Defines"| MapLayers
    Tileset -->|"Split into"| TileTextures
    MapLayers -->|"Combined with"| TileTextures
    TileTextures -->|"Added to"| Container
```

Sources: [src/components/PixiStaticMap.tsx:25-126]()

The `PixiStaticMap` component handles the rendering of the static map elements:

1. Loads the tileset texture specified by `tileSetUrl` in the WorldMap data
2. Creates individual tile textures by dividing the tileset into a grid
3. Renders multiple layers of background and object tiles
4. Creates a PIXI container with all the map elements

The map data structure contains:
- Tileset dimensions (`tileSetDimX`, `tileSetDimY`)
- Tile dimensions (`tileDim`)
- Multiple layers of background tiles (`bgTiles`) 
- Multiple layers of object tiles (`objectTiles`)

### Animated Map Elements

The map also supports animated elements such as campfires, waterfalls, and windmills. These are implemented through animated sprites with predefined animations:

```javascript
const animations = {
  'campfire.json': { spritesheet: campfire, url: '/ai-town/assets/spritesheets/campfire.png' },
  'gentlesparkle.json': { spritesheet: gentlesparkle, url: '/ai-town/assets/spritesheets/gentlesparkle32.png' },
  'gentlewaterfall.json': { spritesheet: gentlewaterfall, url: '/ai-town/assets/spritesheets/gentlewaterfall32.png' },
  'windmill.json': { spritesheet: windmill, url: '/ai-town/assets/spritesheets/windmill.png' },
  'gentlesplash.json': { spritesheet: gentlesplash, url: '/ai-town/assets/spritesheets/gentlewaterfall32.png' },
};
```

Sources: [src/components/PixiStaticMap.tsx:10-23](), [src/components/PixiStaticMap.tsx:69-106]()

## Character Rendering

Characters are the dynamic elements in the game world, representing both AI agents and human players.

### Character Rendering Flow

```mermaid
flowchart TD
    ServerPlayer["ServerPlayer Data"]
    PlayerComponent["Player Component"]
    CharacterData["Character Configuration"]
    CharacterComponent["Character Component"]
    SpriteSheet["Character SpriteSheet"]
    AnimatedSprite["Animated Sprite"]
    VisualIndicators["Visual Indicators"]
    
    ServerPlayer -->|"Provides state to"| PlayerComponent
    PlayerComponent -->|"Extracts"| CharacterData
    CharacterData -->|"Configures"| CharacterComponent
    CharacterComponent -->|"Loads"| SpriteSheet
    SpriteSheet -->|"Creates"| AnimatedSprite
    CharacterComponent -->|"Adds"| VisualIndicators
```

Sources: [src/components/Player.tsx:18-91](), [src/components/Character.tsx:6-109]()

### Character Animation System

Each character has a spritesheet with animations for different directions of movement:
- `right`: Character facing right
- `down`: Character facing down
- `left`: Character facing left
- `up`: Character facing up

The appropriate animation is selected based on the character's orientation angle:

```javascript
const roundedOrientation = Math.floor(orientation / 90);
const direction = ['right', 'down', 'left', 'up'][roundedOrientation];
```

Sources: [src/components/Character.tsx:55-58]()

### Character State Indicators

Characters display visual indicators for different states:

| State | Visual Indicator | Implementation |
|-------|------------------|----------------|
| Thinking | 💭 emoji | Displayed when agent is processing |
| Speaking | 💬 emoji | Displayed when in active conversation |
| Activity | Custom emoji | Displayed when performing an activity |
| Viewer | Yellow indicator | Highlights the player's own character |

Sources: [src/components/Character.tsx:87-106](), [src/components/Character.tsx:111-120]()

## Viewport and Camera System

The viewport controls the player's view into the game world, providing functionality for panning, zooming, and focusing on characters.

### Viewport Features

The `PixiViewport` component wraps the `pixi-viewport` library and implements:

```mermaid
flowchart TD
    ViewportProps["Viewport Props"]
    ViewportInstance["Viewport Instance"]
    PluginSystem["Viewport Plugins"]
    Plugins["Enabled Plugins"]
    
    ViewportProps -->|"Creates"| ViewportInstance
    ViewportInstance -->|"Configures"| PluginSystem
    PluginSystem -->|"Enables"| Plugins
    
    subgraph Plugins
        direction TB
        Drag["drag()"]
        Pinch["pinch()"]
        Wheel["wheel()"]
        Decelerate["decelerate()"]
        Clamp["clamp()"]
        ClampZoom["clampZoom()"]
    end
```

Sources: [src/components/PixiViewport.tsx:1-57]()

The viewport setup includes:
- Drag navigation: Allows players to move around the map by dragging
- Pinch zoom: For touch devices to zoom in/out
- Mouse wheel zoom: For mouse users to zoom in/out
- Decelerated movement: Provides smooth movement with inertia
- Boundary clamping: Prevents viewing outside the world boundaries
- Zoom limits: Sets minimum and maximum zoom levels

### Camera Control

The camera automatically focuses on the player's character when they join the game:

```javascript
useEffect(() => {
  if (!viewportRef.current || humanPlayerId === undefined) return;

  const humanPlayer = props.game.world.players.get(humanPlayerId)!;
  viewportRef.current.animate({
    position: new PIXI.Point(humanPlayer.position.x * tileDim, humanPlayer.position.y * tileDim),
    scale: 1.5,
  });
}, [humanPlayerId]);
```

Sources: [src/components/PixiGame.tsx:86-94]()

## Player Interaction

The game provides interactive elements that allow players to navigate the world and interact with characters.

### Movement System

Players can click on the map to move their character:

```mermaid
sequenceDiagram
    participant User
    participant PixiGame
    participant ServerGame
    participant Backend
    
    User->>PixiGame: Click on map
    PixiGame->>PixiGame: Convert screen coordinates to world coordinates
    PixiGame->>PixiGame: Display position indicator
    PixiGame->>ServerGame: Send moveTo input
    ServerGame->>Backend: Update player position
    Backend->>PixiGame: Updated game state
    PixiGame->>User: Render character movement
```

Sources: [src/components/PixiGame.tsx:40-81]()

The movement interaction is implemented in the `onMapPointerUp` function in `PixiGame.tsx`:

1. Converts screen coordinates to world coordinates
2. Calculates the tile-based destination
3. Displays a visual indicator at the destination
4. Sends the movement command to the server

### Character Selection

Players can click on characters to view details and interact with them:

1. Clicking a character calls the `onClick` handler
2. This calls `setSelectedElement` with the character's ID
3. The UI updates to show the character's details and conversation options in the sidebar

Sources: [src/components/Player.tsx:85-87](), [src/components/PlayerDetails.tsx:13-263]()

## Integration with Game State

The rendering system integrates with the game state from the server to ensure accurate visual representation.

### Historical Time and Animation

The game supports rendering historical state through the `useHistoricalTime` and `useHistoricalValue` hooks:

```javascript
const { historicalTime, timeManager } = useHistoricalTime(worldState?.engine);

// In the Player component
const historicalLocation = useHistoricalValue<Location>(
  locationFields,
  historicalTime,
  playerLocation(player),
  locationBuffer,
);
```

This allows the game to:
- Render the game state at any point in time
- Support replay and debugging tools
- Smooth animations between state updates

Sources: [src/components/Game.tsx:35](), [src/components/Player.tsx:39-44]()

### Server Game State

The game state is provided through the `useServerGame` hook:

```javascript
const game = useServerGame(worldId);
```

This state includes:
- World state (players, conversations, agents)
- World map data
- Player descriptions

The rendering components use this state to visualize the game world.

Sources: [src/components/Game.tsx:29](), [src/components/PixiGame.tsx:30-33]()

## Debugging Features

The rendering system includes optional debugging features that can be enabled:

- Path visualization: Shows the planned path for character movement
- Position indicators: Displays the target destination when clicking
- Debug UI: Additional controls for time manipulation and state inspection

These features are controlled by the `SHOW_DEBUG_UI` constant:

```javascript
export const SHOW_DEBUG_UI = !!import.meta.env.VITE_SHOW_DEBUG_UI;
```

Sources: [src/components/Game.tsx:15](), [src/components/PixiGame.tsx:113-115]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/background.webp](assets/background.webp)
- [assets/convex-bg.webp](assets/convex-bg.webp)
- [assets/ui/frame.svg](assets/ui/frame.svg)
- [convex/aiTown/player.ts](convex/aiTown/player.ts)
- [src/App.tsx](src/App.tsx)
- [src/components/FreezeButton.tsx](src/components/FreezeButton.tsx)
- [src/components/MessageInput.tsx](src/components/MessageInput.tsx)
- [src/components/PoweredByConvex.tsx](src/components/PoweredByConvex.tsx)
- [src/components/buttons/Button.tsx](src/components/buttons/Button.tsx)
- [src/components/buttons/InteractButton.tsx](src/components/buttons/InteractButton.tsx)
- [src/components/buttons/MusicButton.tsx](src/components/buttons/MusicButton.tsx)
- [src/hooks/sendInput.ts](src/hooks/sendInput.ts)
- [src/index.css](src/index.css)

</details>



This page documents the key user interface components used in AI Town's frontend system. These components enable player interaction, facilitate conversations between players and AI agents, and provide game controls. For information about how the game world is rendered, see [Game Rendering](#5.1), and for details on how the frontend integrates with the backend, see [Frontend-Backend Integration](#5.3).

## Component Overview

AI Town's UI is built with React and consists of several key components that provide the interactive elements of the game. The main application interface combines pixel art styling with functional components that allow users to interact with the virtual town and its AI inhabitants.

```mermaid
flowchart TD
    subgraph "Main UI Components"
        App["App Component"]
        Game["Game Component"]
        Buttons["Button Components"]
        Conversation["Conversation UI"]
        Modal["Modal System"]
    end
    
    App --> Game
    App --> Buttons
    App --> Modal
    Game --> Conversation
    
    subgraph "Button Components"
        Base["Base Button"]
        Music["Music Button"]
        Freeze["Freeze Button"]
        Interact["Interact Button"]
    end
    
    Buttons --> Base
    Buttons --> Music
    Buttons --> Freeze
    Buttons --> Interact
    
    subgraph "Conversation UI"
        MsgInput["Message Input"]
        ChatHistory["Chat History"]
    end
    
    Conversation --> MsgInput
    Conversation --> ChatHistory
```

Sources: [src/App.tsx:1-136](), [src/components/buttons/Button.tsx:1-33](), [src/components/MessageInput.tsx:1-95]()

## Main Application UI

The main application UI is defined in `App.tsx` and provides the overall structure for the game interface. It includes:

1. A header with the game title
2. The main game canvas area
3. A footer with control buttons
4. Modals for help and other information
5. Toast notifications for system messages

The application layout is responsive and adapts to different screen sizes using Tailwind CSS classes.

```mermaid
classDiagram
    class App {
        +state: helpModalOpen
        +render()
    }
    class Game {
        +render()
    }
    class Footer {
        +buttons[]
    }
    class HelpModal {
        +isOpen
        +content
        +onClose()
    }
    
    App --> Game: contains
    App --> Footer: contains
    App --> HelpModal: renders
    App --> ToastContainer: renders
    Footer --> "many" Button: contains
```

The App component includes a help modal that provides game instructions to users. This modal explains the difference between spectating and interactivity modes, and describes the controls for movement and conversation.

Sources: [src/App.tsx:20-114]()

## Button Components

Buttons are the primary way users interact with the game controls. All buttons extend the base `Button` component, which provides consistent styling and behavior.

### Base Button

The base Button component accepts props including:
- `className`: Additional CSS classes
- `href`: Optional URL for links
- `imgUrl`: Icon image URL
- `onClick`: Click handler function
- `title`: Tooltip text
- `children`: Button text content

```jsx
// Button component structure
<a className="button text-white shadow-solid text-xl">
  <div className="inline-block bg-clay-700">
    <span>
      <div className="inline-flex items-center gap-4">
        <img src={props.imgUrl} />
        {props.children}
      </div>
    </span>
  </div>
</a>
```

Sources: [src/components/buttons/Button.tsx:1-33]()

### Interactive Buttons

Several specialized buttons extend the base Button component:

1. **Interact Button**: Allows users to join or leave the simulation
   - When clicked, it calls the `joinWorld` or `leaveWorld` mutation
   - Button text toggles between "Interact" and "Leave"

2. **Music Button**: Toggles background music on and off
   - Uses Pixi sound library to play/stop music
   - Can be triggered with 'M' key

3. **Freeze Button**: Allows developers to pause the simulation
   - Only visible when the `stopAllowed` flag is true
   - Toggles between freezing and unfreezing the world

```mermaid
flowchart TD
    subgraph "Button Hierarchy"
        BaseButton["Base Button Component"]
        
        InteractBtn["InteractButton"]
        MusicBtn["MusicButton"]
        FreezeBtn["FreezeButton"]
        HelpBtn["Help Button"]
        
        BaseButton --> InteractBtn
        BaseButton --> MusicBtn
        BaseButton --> FreezeBtn
        BaseButton --> HelpBtn
    end
    
    subgraph "Backend Interactions"
        JoinWorld["joinWorld mutation"]
        LeaveWorld["leaveWorld mutation"]
        PlayMusic["sound.play()"]
        StopMusic["sound.stop()"]
        FreezeWorld["testing.stop()"]
        UnfreezeWorld["testing.resume()"]
    end
    
    InteractBtn --> JoinWorld
    InteractBtn --> LeaveWorld
    MusicBtn --> PlayMusic
    MusicBtn --> StopMusic
    FreezeBtn --> FreezeWorld
    FreezeBtn --> UnfreezeWorld
```

Sources: [src/components/buttons/InteractButton.tsx:1-76](), [src/components/buttons/MusicButton.tsx:1-54](), [src/components/FreezeButton.tsx:1-37]()

## Conversation UI Components

The conversation system allows players to communicate with AI agents in the game. It consists of several key components:

### Message Input

The `MessageInput` component provides a text input area for users to type messages during conversations. It handles:

1. Text input and submission
2. Typing indicators
3. Message sending to the backend

When a user starts typing, it triggers a `startTyping` event. When the Enter key is pressed, it submits the message using the `writeMessage` mutation.

```jsx
// Message input structure
<div className="bubble bubble-mine">
  <p
    contentEditable
    placeholder="Type here"
    onKeyDown={onKeyDown}
  />
</div>
```

Sources: [src/components/MessageInput.tsx:1-95]()

### Chat Bubbles

Messages in conversations are displayed as chat bubbles with different styles for the user's messages versus AI agent messages. The styling is defined in the CSS:

```css
.bubble {
  border-width: 30px;
  border-image-source: url(../assets/ui/bubble-left.svg);
  border-image-repeat: stretch;
  border-image-slice: 20%;
}

.bubble-mine {
  border-image-source: url(../assets/ui/bubble-right.svg);
}
```

This creates a pixelated speech bubble appearance consistent with the game's retro aesthetic.

Sources: [src/index.css:99-108]()

## Modal System

AI Town uses React Modal for dialog windows like the help screen. The modal system includes:

1. A modal container with customized styling
2. Open/close state management
3. Content sections with game instructions

The help modal explains game controls, the difference between spectating and interacting, and how to talk to AI agents.

```mermaid
sequenceDiagram
    participant User
    participant HelpButton as "Help Button"
    participant Modal as "React Modal"
    participant App as "App Component"
    
    User->>HelpButton: Clicks
    HelpButton->>App: setHelpModalOpen(true)
    App->>Modal: isOpen={true}
    Modal->>User: Displays help content
    User->>Modal: Clicks close
    Modal->>App: onRequestClose()
    App->>Modal: setHelpModalOpen(false)
    Modal->>User: Closes
```

The modal styles are defined with a dark theme that matches the game's aesthetic:

```javascript
const modalStyles = {
  overlay: {
    backgroundColor: 'rgb(0, 0, 0, 75%)',
    zIndex: 12,
  },
  content: {
    // Position and appearance settings
    border: '10px solid rgb(23, 20, 33)',
    borderRadius: '0',
    background: 'rgb(35, 38, 58)',
    color: 'white',
    fontFamily: '"Upheaval Pro", "sans-serif"',
  },
};
```

Sources: [src/App.tsx:26-64](), [src/App.tsx:116-136]()

## Notification System

For transient notifications, AI Town uses the react-toastify library. The `ToastContainer` component displays notifications in the bottom-right corner of the screen for events such as:

- Connection status updates
- Error messages
- Action confirmations

```jsx
<ToastContainer position="bottom-right" autoClose={2000} closeOnClick theme="dark" />
```

Toasts are triggered throughout the application when needed, such as when the user attempts to join a full game or encounters an error.

Sources: [src/App.tsx:110]()

## UI Styling

AI Town uses a combination of Tailwind CSS and custom CSS classes to create its distinctive pixel art style. Key styling components include:

### Custom Fonts

The application uses custom pixel fonts:
- "Upheaval Pro" for headings and display text
- "VCR OSD Mono" for body text

```css
@font-face {
  font-family: 'Upheaval Pro';
  src: url(/assets/fonts/upheaval_pro.ttf);
}

@font-face {
  font-family: 'VCR OSD Mono';
  src: url(/assets/fonts/vcr_osd_mono.ttf);
}
```

Sources: [src/index.css:5-13]()

### Button Styling

Buttons have a pixelated appearance using CSS border-image:

```css
.button {
  border-width: 1em;
  border-image-source: url(../assets/ui/button.svg);
  border-image-repeat: stretch;
  border-image-slice: 25%;
  cursor: pointer;
}

.button:hover {
  opacity: 0.8;
}
```

The buttons change appearance on hover and active states to provide visual feedback.

Sources: [src/index.css:138-176]()

### Decorative Elements

UI frames and containers use decorative border images:

```css
.game-frame {
  border-width: 36px;
  border-image-source: url(../assets/ui/frame.svg);
  border-image-repeat: stretch;
  border-image-slice: 25%;
}
```

Other custom UI elements include chat bubbles, description boxes, and login prompts, each with their own border image styling.

Sources: [src/index.css:65-136]()

## Human Player Interaction Flow

When a human player interacts with the game, the UI components work together to facilitate the experience. This diagram illustrates the interaction flow from UI input to backend processing:

```mermaid
sequenceDiagram
    participant Player
    participant InteractBtn as "Interact Button"
    participant JoinMutation as "join Mutation"
    participant Backend as "Convex Backend"
    participant Frontend as "Game Frontend"
    
    Player->>InteractBtn: Clicks "Interact"
    InteractBtn->>JoinMutation: joinInput(worldId)
    Note over JoinMutation: useSendInput hook
    JoinMutation->>Backend: sendWorldInput
    Backend->>Backend: Create player
    Backend->>Frontend: Update game state
    Frontend->>Player: Adds player avatar
    
    Player->>Frontend: Clicks to move
    Frontend->>Backend: moveTo mutation
    Backend->>Backend: Update position
    Backend->>Frontend: Update positions
    
    Player->>Frontend: Clicks on agent
    Frontend->>Player: Shows conversation UI
    Player->>Frontend: Types message
    Frontend->>Backend: writeMessage mutation
    Backend->>Backend: Process message
    Backend->>Frontend: Update conversations
    Frontend->>Player: Shows response
```

The `InteractButton` component manages the player's entry and exit from the game world. When clicked, it calls either the `joinWorld` or `leaveWorld` mutation depending on the current state.

Sources: [src/components/buttons/InteractButton.tsx:1-76](), [src/hooks/sendInput.ts:1-52](), [convex/aiTown/player.ts:168-238]()

## Additional UI Features

### Powered by Convex Banner

A decorative banner in the top-left corner of the screen indicates that the application is powered by Convex:

```jsx
<a href="https://convex.dev/c/ai-town" className="group absolute top-0 left-0 w-64 h-64 z-10 hidden md:block shape-top-left-corner overflow-hidden">
  {/* Banner content */}
</a>
```

This component includes the Convex logo and styling for hover effects.

Sources: [src/components/PoweredByConvex.tsx:1-50]()

### Responsive Design

The UI components are designed to be responsive across different screen sizes:

- On small screens, buttons and text are smaller
- Some elements are hidden on mobile
- Layouts adjust to fit available space

```css
@media (max-width: 640px) {
  .button {
    height: 40px;
    border-width: 0.75em;
    font-size: 16px;
  }
}
```

Sources: [src/index.css:151-163]()

## Human Idle Management

The UI tracks player activity and will automatically remove players who are idle for too long (5 minutes as defined in `HUMAN_IDLE_TOO_LONG`).

```javascript
// In the player.ts file
if (this.human && this.lastInput < now - HUMAN_IDLE_TOO_LONG) {
  this.leave(game, now);
}
```

This ensures that inactive players don't consume limited slots in the game, as there's a maximum number of human players allowed (`MAX_HUMAN_PLAYERS`).

Sources: [convex/aiTown/player.ts:85-88](), [convex/aiTown/player.ts:186-188]()

---

# Page: Frontend-Backend Integration

# Frontend-Backend Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [convex/aiTown/location.ts](convex/aiTown/location.ts)
- [convex/engine/abstractGame.ts](convex/engine/abstractGame.ts)
- [convex/engine/historicalObject.ts](convex/engine/historicalObject.ts)
- [src/components/ConvexClientProvider.tsx](src/components/ConvexClientProvider.tsx)
- [src/components/Game.tsx](src/components/Game.tsx)
- [src/components/Messages.tsx](src/components/Messages.tsx)
- [src/components/PlayerDetails.tsx](src/components/PlayerDetails.tsx)
- [src/hooks/useHistoricalValue.ts](src/hooks/useHistoricalValue.ts)

</details>



This document explains how the AI Town frontend interfaces with the Convex backend, covering the data flow, state synchronization mechanisms, and the key components that enable real-time communication between the browser client and server. For specific details about the UI components themselves, see [User Interface Components](#5.2), and for details about the backend game engine, see [Game Engine](#2.2).

## Integration Architecture Overview

The frontend-backend integration in AI Town is built around Convex's real-time data synchronization capabilities. The core architecture follows a pattern where the React frontend subscribes to backend data and sends inputs that are processed by the game engine.

**Integration Architecture Diagram**

```mermaid
flowchart TD
    Frontend["Frontend React App"] --> ConvexProvider["ConvexProvider"]
    ConvexProvider <--> ConvexClient["Convex React Client"]
    ConvexClient <--> ConvexBackend["Convex Backend"]
    
    Frontend --> Game["Game Component"]
    Game --> PixiGame["PixiGame Renderer"]
    Game --> PlayerDetails["Player Details Panel"]
    
    Game --> Hooks["Key Integration Hooks"]
    Hooks --> useServerGame["useServerGame"]
    Hooks --> useWorldHeartbeat["useWorldHeartbeat"]
    Hooks --> useHistoricalTime["useHistoricalTime"]
    
    PlayerDetails --> Messages["Messages Component"]
    Messages --> MessageInput["Message Input"]
    
    MessageInput --> SendInput["useSendInput"]
    PixiGame --> SendInput
    
    SendInput --> ConvexBackend
    ConvexBackend --> GameEngine["Game Engine"]
    GameEngine --> GameState["Game State"]
```

Sources: [src/components/ConvexClientProvider.tsx:20-30](), [src/components/Game.tsx:17-84](), [ARCHITECTURE.md:11-37]()

## Convex Client Setup

The connection to the Convex backend is established through the `ConvexClientProvider` component, which initializes the Convex client and makes it available throughout the application:

```mermaid
flowchart LR
    A["ConvexClientProvider"] --> B["new ConvexReactClient()"]
    B --> C["ConvexProvider"]
    C --> D["Application Components"]
```

The Convex client is initialized with the deployment URL and wrapped around the application:

Sources: [src/components/ConvexClientProvider.tsx:1-30]()

## Game State Management

### Core Data Flow

The Game component forms the central hub for frontend-backend integration, coordinating data fetching, user input, and rendering:

```mermaid
flowchart TD
    Game["Game Component"] --> WorldStatus["useQuery(api.world.defaultWorldStatus)"]
    Game --> ServerGame["useServerGame(worldId)"]
    Game --> Heartbeat["useWorldHeartbeat()"]
    Game --> WorldState["useQuery(api.world.worldState)"]
    Game --> HistoricalTime["useHistoricalTime(worldState?.engine)"]
    
    WorldStatus --> Ids["worldId & engineId"]
    ServerGame --> GameData["game (players, conversations, etc)"]
    WorldState --> EngineState["engine state data"]
    HistoricalTime --> TimeData["historicalTime & timeManager"]
    
    Ids --> PixiGame["<PixiGame />"]
    GameData --> PixiGame
    TimeData --> PixiGame
    
    Ids --> PlayerDetails["<PlayerDetails />"]
    GameData --> PlayerDetails
```

Sources: [src/components/Game.tsx:17-41](), [src/components/Game.tsx:42-84]()

### Key Data Fetching Patterns

The frontend uses several Convex hooks to fetch and subscribe to backend data:

1. **useQuery** - Retrieves data and subscribes to changes
2. **useServerGame** - Custom hook that manages the game state from the backend
3. **useWorldHeartbeat** - Keeps the world alive by sending periodic heartbeats
4. **useHistoricalTime** - Manages time synchronization for smooth animations

When data changes on the backend, Convex automatically pushes updates to subscribed clients, allowing for real-time user experience.

Sources: [src/components/Game.tsx:25-35](), [ARCHITECTURE.md:217-226]()

## Historical Data System

The historical data system enables smooth animations by tracking changes to numeric values like position and orientation over time.

```mermaid
flowchart LR
    Backend["Backend Game Engine"] --> HistoricalObject["HistoricalObject tracking"]
    HistoricalObject --> PackHistory["pack() serialized buffer"]
    PackHistory --> WorldState["worldState query returns buffer"]
    WorldState --> UseHistoricalValue["useHistoricalValue hook"]
    UseHistoricalValue --> UnpackedData["Unpacked historical data"]
    UnpackedData --> SmoothAnimation["Smooth UI animations"]
```

The process works as follows:

1. The backend tracks changes to properties like player positions using `HistoricalObject`
2. These changes are efficiently serialized with compression techniques
3. The frontend receives both current values and historical buffers
4. The `useHistoricalValue` hook replays history for smooth transitions

Sources: [src/hooks/useHistoricalValue.ts:1-78](), [convex/engine/historicalObject.ts:67-78](), [ARCHITECTURE.md:196-215]()

## User Input Processing

User interactions with the game (like movement or starting conversations) follow this flow:

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant ConvexClient
    participant GameEngine
    
    User->>Frontend: Click to move character
    Frontend->>Frontend: useSendInput hook
    Frontend->>ConvexClient: Send input (e.g., "moveTo")
    ConvexClient->>GameEngine: Insert into inputs table
    GameEngine->>GameEngine: Process in next engine step
    GameEngine->>ConvexClient: Return result
    ConvexClient->>Frontend: Update UI with result
```

The input flow includes:

1. UI event triggers `useSendInput` hook with the desired input type
2. Input is sent to the backend and added to the inputs table
3. Game engine processes the input during its next step
4. Result is returned and UI updates accordingly

Sources: [src/components/PlayerDetails.tsx:51-54](), [src/components/PlayerDetails.tsx:90-129](), [ARCHITECTURE.md:128-136]()

## Conversation System Integration

The conversation system demonstrates a complete integration loop between frontend and backend:

```mermaid
flowchart TD
    PlayerDetails["PlayerDetails Component"] --> Messages["Messages Component"]
    PlayerDetails --> ConversationButtons["Conversation Control Buttons"]
    Messages --> MessageInput["MessageInput Component"]
    
    ConversationButtons --> UseSendInput["useSendInput (conversation controls)"]
    MessageInput --> UseSendInput2["useSendInput (message sending)"]
    
    UseSendInput --> InputsTable["Convex Inputs Table"]
    UseSendInput2 --> InputsTable
    
    InputsTable --> GameEngine["Game Engine"]
    GameEngine --> ConversationState["Conversation State"]
    ConversationState --> MessagesTable["Messages Table"]
    
    MessagesTable --> MessageQuery["useQuery(api.messages.listMessages)"]
    MessageQuery --> Messages
    
    ConversationState --> ConversationQuery["useQuery(api.world.previousConversation)"]
    ConversationQuery --> PlayerDetails
```

Key conversation integration points:

1. `PlayerDetails` component manages conversation state and controls
2. `Messages` component displays messages and typing indicators
3. Messages are fetched with `useQuery(api.messages.listMessages)`
4. User input handling is performed with `useSendInput` for actions like:
   - Starting conversations
   - Accepting/rejecting invites
   - Sending messages
   - Leaving conversations

Sources: [src/components/Messages.tsx:10-167](), [src/components/PlayerDetails.tsx:13-263](), [ARCHITECTURE.md:95-113]()

## Time Synchronization

For smooth animations, AI Town synchronizes time between frontend and backend:

1. Backend tracks game time with precise ticks (60 per second)
2. Historical data is packaged with timestamps
3. Frontend `useHistoricalTime` hook manages time progression
4. UI components render based on the synchronized time

This time synchronization allows for consistent animations across different clients, creating a coherent shared world experience.

Sources: [src/hooks/useHistoricalValue.ts:25-31](), [ARCHITECTURE.md:221-226]()

## Summary of Key Integration Points

| Component/Hook | Purpose | Communication Direction |
|----------------|---------|-------------------------|
| `ConvexClientProvider` | Initializes Convex client | Frontend → Backend |
| `useQuery` | Fetches and subscribes to data | Backend → Frontend |
| `useServerGame` | Manages game state | Backend → Frontend |
| `useWorldHeartbeat` | Keeps world alive | Frontend → Backend |
| `useHistoricalTime` | Manages time synchronization | Backend → Frontend |
| `useHistoricalValue` | Replays historical data | Backend → Frontend |
| `useSendInput` | Sends user inputs | Frontend → Backend |
| `Messages` component | Displays conversation data | Backend → Frontend |
| `MessageInput` component | Sends message inputs | Frontend → Backend |

This integration architecture creates a responsive, real-time virtual town where multiple users and AI agents can interact seamlessly.

Sources: [src/components/Game.tsx:17-84](), [ARCHITECTURE.md:216-229]()

---

# Page: Testing and Debugging

# Testing and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [convex/crons.ts](convex/crons.ts)
- [convex/testing.ts](convex/testing.ts)
- [docker-compose.yml](docker-compose.yml)

</details>



This page documents the testing and debugging tools and processes available in AI Town. It covers commands for controlling the game engine, resetting the database, testing LLM integration, and resolving common issues. For information about deployment options, see [Deployment](#7).

## Overview of Testing and Debugging Capabilities

AI Town provides several built-in functions for testing, debugging, and maintaining the application. These tools allow developers to:

1. Control the game engine (stop, resume, kick)
2. Reset or archive game worlds
3. Test LLM functionality 
4. Diagnose and troubleshoot common issues
5. Perform maintenance via cron jobs

The diagram below illustrates the main testing and debugging components and their relationships:

```mermaid
flowchart TD
    subgraph "Testing Commands"
        A["wipeAllTables"] --> B["deletePage"]
        C["kick"] --> D["kickEngine"]
        E["stop"] --> F["stopEngine"]
        G["resume"] --> H["startEngine"]
        I["archive"]
    end
    
    subgraph "LLM Testing"
        J["testEmbedding"] --> K["fetchEmbedding"]
        L["testCompletion"] --> M["chatCompletion"]
        N["testConvo"] --> O["startConversationMessage"]
    end
    
    subgraph "Maintenance"
        P["vacuumOldEntries"] --> Q["vacuumTable"]
    end
    
    R["Developer"] --> Testing["Testing Commands"]
    R --> LLM["LLM Testing"]
    R --> Maintenance
```

Sources: [convex/testing.ts:1-202](), [convex/crons.ts:1-89]()

## Engine Control Commands

AI Town provides several commands to control the game engine's execution, which are essential for testing and debugging scenarios.

### Basic Engine Commands

| Command | Purpose | Function |
|---------|---------|----------|
| `kick` | Restart the game engine if it's stalled | `npx convex run testing:kick` |
| `stop` | Stop the game engine | `npx convex run testing:stop` |
| `resume` | Resume a stopped game engine | `npx convex run testing:resume` |
| `archive` | Archive the current world | `npx convex run testing:archive` |

Here's a diagram showing the state transitions of the game engine:

```mermaid
stateDiagram-v2
    [*] --> Running: init
    Running --> Stalled: Engine stalls
    Stalled --> Running: kick
    Running --> Stopped: stop
    Stopped --> Running: resume
    Running --> Archived: archive
    Archived --> [*]
```

The engine control commands work by modifying the world status in the database and triggering engine state changes:

```mermaid
sequenceDiagram
    participant D as "Developer"
    participant T as "testing.ts"
    participant DB as "Database"
    participant E as "Game Engine"
    
    D->>T: npx convex run testing:stop
    T->>DB: Query worldStatus
    DB-->>T: Return world and engine data
    T->>DB: Patch worldStatus.status = 'stoppedByDeveloper'
    T->>E: stopEngine(ctx, worldId)
    E-->>T: Engine stopped
    
    D->>T: npx convex run testing:resume
    T->>DB: Query worldStatus
    DB-->>T: Return world and engine data
    T->>DB: Patch worldStatus.status = 'running'
    T->>E: startEngine(ctx, worldId)
    E-->>T: Engine started
```

Sources: [convex/testing.ts:55-127](), [README.md:325-362]()

## Database Operations

AI Town provides utilities to reset or manipulate the database for testing purposes.

### Wiping the Database

To completely reset your database and start over:

```
npx convex run testing:wipeAllTables
```

This will delete all data except for the embeddings cache. After wiping the tables, you should reinitialize the world:

```
npx convex run init
```

This operation is particularly useful when:
- Changing LLM providers or embedding models
- Updating character data
- Starting a fresh simulation

### Database Wiping Implementation

The table deletion process works in batches to avoid overwhelming the system:

```mermaid
flowchart TD
    A["wipeAllTables"] --> B["For each table"]
    B --> C{"Is table in excludedTables?"}
    C -->|Yes| B
    C -->|No| D["Schedule deletePage"]
    D --> E["deletePage"]
    E --> F["Paginate through table rows"]
    F --> G["Delete rows"]
    G --> H{"More rows?"}
    H -->|Yes| I["Schedule next deletePage"]
    H -->|No| J["Done"]
```

Sources: [convex/testing.ts:20-53](), [README.md:517-529]()

## Testing LLM Integration

AI Town provides specialized functions to test the LLM integration directly, which is useful when verifying API connections or troubleshooting issues with the language model.

### Testing Embeddings

To test embedding generation:

```
npx convex run testing:testEmbedding '{"input": "Your test text here"}'
```

This function calls `fetchEmbedding` which connects to your configured LLM provider (Ollama, OpenAI, or Together.ai) and returns the generated embedding vector.

### Testing Completions

To test chat completions:

```
npx convex run testing:testCompletion
```

This function makes a simple request to your LLM provider with a test prompt and returns the completion result.

### Testing Conversations

To test the conversation system:

```
npx convex run testing:testConvo
```

This invokes the `startConversationMessage` function with test parameters to simulate the beginning of a conversation between agents.

Sources: [convex/testing.ts:171-202]()

## Debugging with Docker

AI Town includes Docker support for local development and testing, which can be useful for ensuring a consistent environment.

### Running with Docker Compose

To start AI Town with Docker Compose:

```
docker compose up --build -d
```

This starts three services:
- `frontend`: The React frontend on port 5173
- `backend`: The Convex backend on port 3210/3211
- `dashboard`: The Convex dashboard on port 6791

### Debugging in Docker

To launch an interactive terminal for debugging:

```
docker compose exec [service] /bin/bash
```

Where `[service]` is one of `frontend`, `backend`, or `dashboard`.

To test connections from inside the Docker container:

```
docker compose exec backend curl http://host.docker.internal:11434
```

This is particularly useful for testing connectivity to Ollama or other services.

Sources: [docker-compose.yml:1-54](), [Dockerfile:1-49](), [README.md:108-127]()

## Troubleshooting Common Issues

### Ollama Connection Issues

If you're having trouble connecting to Ollama, check the following:

1. Ensure Ollama is running: `curl http://localhost:11434`
2. Configure the correct host:
   ```
   npx convex env set OLLAMA_HOST http://localhost:11434
   ```
   or
   ```
   npx convex env set OLLAMA_HOST http://127.0.0.1:11434
   ```

#### Docker-specific Ollama Issues

For Docker setups:
1. Set the correct Docker host: 
   ```
   npx convex env set OLLAMA_HOST http://host.docker.internal:11434
   ```
2. Test the connection from inside the container:
   ```
   docker compose exec backend /bin/bash curl http://host.docker.internal:11434
   ```

If needed, use `socat` to bridge traffic:
```
docker compose exec backend /bin/bash
HOST_IP=YOUR-HOST-IP
socat TCP-LISTEN:11434,fork TCP:$HOST_IP:11434
```

### Windows-specific Issues

For Windows with WSL2:
1. Install `socat`: `sudo apt install socat`
2. Bridge ports for Ollama:
   ```
   socat TCP-LISTEN:11434,fork TCP:$(cat /etc/resolv.conf | grep nameserver | awk '{print $2}'):11434 &
   ```
3. Test the connection: `curl http://127.0.0.1:11434`

Sources: [README.md:531-626]()

## Maintenance and Cron Jobs

AI Town includes scheduled cron jobs for maintaining the system:

| Cron Job | Schedule | Purpose |
|----------|----------|---------|
| `stop inactive worlds` | Every `IDLE_WORLD_TIMEOUT` seconds | Stops worlds that are inactive |
| `restart dead worlds` | Every 60 seconds | Restarts worlds that have crashed |
| `vacuum old entries` | Daily at 4:20 UTC | Cleans up old database entries |

### Vacuuming Process

The vacuuming process removes old data to prevent the database from growing too large:

```mermaid
flowchart TD
    A["vacuumOldEntries"] --> B["For each table in TablesToVacuum"]
    B --> C["Check for old entries"]
    C --> D{"Old entries exist?"}
    D -->|Yes| E["Schedule vacuumTable"]
    D -->|No| B
    E --> F["vacuumTable"]
    F --> G["Paginate through old entries"]
    G --> H["Delete entries"]
    H --> I{"More entries?"}
    I -->|Yes| J["Schedule next vacuumTable"]
    I -->|No| K["Log completion"]
```

Tables that get vacuumed include:
- `inputs`: Input events
- `memories`: Agent memories
- `memoryEmbeddings`: Vector embeddings of memories

The vacuum process only removes entries older than `VACUUM_MAX_AGE` (defined in constants.ts).

Sources: [convex/crons.ts:1-89]()

## Debugging Player Actions

For testing with simulated players:

```
npx convex run testing:debugCreatePlayers '{"numPlayers": 5}'
```

This creates robot players with random positions that can interact with the world.

To randomize player positions:

```
npx convex run testing:randomPositions
```

Sources: [convex/testing.ts:129-169]()

## Environment Configuration

For testing with different configurations:

1. You can prevent the engine from being stopped:
   ```
   npx convex env set STOP_NOT_ALLOWED true
   ```

2. Configure LLM providers for testing:
   ```
   npx convex env set OLLAMA_MODEL llama3
   npx convex env set OPENAI_API_KEY your-key
   npx convex env set TOGETHER_API_KEY your-key
   ```

Sources: [README.md:176-234](), [convex/testing.ts:62-66]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [.vercelignore](.vercelignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [fly/README.md](fly/README.md)
- [fly/backend/fly.toml](fly/backend/fly.toml)
- [fly/dashboard/fly.toml](fly/dashboard/fly.toml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [vite.config.ts](vite.config.ts)

</details>



This page describes the various deployment options for AI Town, covering both cloud-based and self-hosted solutions. You'll learn how to deploy the application using Convex cloud, Docker, Fly.io, or Vercel, with step-by-step instructions for each method.

## Deployment Overview

AI Town supports multiple deployment options to suit different needs, from local development to full production environments.

```mermaid
flowchart TD
    A["AI Town Deployment Options"]
    A --> B["Standard Convex Setup"]
    A --> C["Docker with Self-hosted Convex"]
    A --> D["Fly.io Deployment"]
    A --> E["Vercel Frontend Deployment"]
    
    B --> B1["Convex Cloud (Backend)"]
    B --> B2["Local/Vercel (Frontend)"]
    
    C --> C1["Self-hosted Convex (Backend)"]
    C --> C2["Containerized Frontend"]
    C --> C3["Convex Dashboard"]
    
    D --> D1["Fly.io with Convex Cloud"]
    D --> D2["Fly.io with Self-hosted Convex"]
    
    E --> E1["Vercel (Frontend)"]
    E --> B1
```

Sources: [README.md:58-76](), [README.md:456-462]()

## Prerequisites

Before deploying AI Town, ensure you have:

1. Node.js version 18 (recommended for stability)
2. Git installed
3. An LLM provider configured (see [LLM Integration](#4))

For Windows users, additional setup is required using WSL2. See the [Windows Installation section in the README](README.md:376-416).

## Standard Convex Cloud Deployment

This is the easiest way to deploy AI Town and requires a Convex account (free tier available).

### Steps:

1. Clone the repository and install dependencies:
```bash
git clone https://github.com/a16z-infra/ai-town.git
cd ai-town
npm install
```

2. Deploy the Convex backend:
```bash
npx convex deploy
```

3. Initialize the world:
```bash
npx convex run init --prod
```

4. Run the frontend locally:
```bash
npm run dev:frontend
```

5. For production deployment of the frontend to Vercel:
```bash
vercel --prod
```

Sources: [README.md:58-106](), [README.md:456-462]()

## Docker Deployment

Docker Compose provides a self-contained environment with the frontend, backend, and dashboard all running in containers.

### Steps:

1. Start the Docker containers:
```bash
docker compose up --build -d
```

2. Generate an admin key for the Convex backend:
```bash
docker compose exec backend ./generate_admin_key.sh
```

3. Add the admin key to your `.env.local` file:
```
CONVEX_SELF_HOSTED_ADMIN_KEY="<admin-key>" 
CONVEX_SELF_HOSTED_URL="http://127.0.0.1:3210"
```

4. Set up the Convex backend:
```bash
npm run predev
```

5. Deploy code to the backend:
```bash
npm run dev:backend
```

6. Access the application and dashboard:
   - Frontend: http://localhost:5173
   - Backend: http://localhost:3210
   - Dashboard: http://localhost:6791

```mermaid
flowchart TD
    A["Docker Compose Architecture"]
    A --> B["Frontend Container (Port 5173)"]
    A --> C["Backend Container (Ports 3210/3211)"]
    A --> D["Dashboard Container (Port 6791)"]
    
    B <-->|"VITE_CONVEX_URL"| C
    D <-->|"NEXT_PUBLIC_DEPLOYMENT_URL"| C
    
    C --- E[("Docker Volume: data")]
    
    F["Local Machine"] -->|"npm run dev:backend"| C
    F -.->|"Browser Access"| B
    F -.->|"Browser Access"| D
    
    subgraph "Docker Network"
    B
    C
    D
    E
    end
```

Sources: [README.md:108-152](), [docker-compose.yml:1-53]()

### Configuring Ollama with Docker

If using Ollama for local inference with Docker:

1. Set the Ollama host:
```bash
npx convex env set OLLAMA_HOST http://host.docker.internal:11434
```

2. Test the connection:
```bash
docker compose exec backend /bin/bash curl http://host.docker.internal:11434
```

Sources: [README.md:153-167](), [README.md:539-547]()

## Fly.io Deployment

Fly.io provides an easy way to deploy containerized applications to the cloud.

### Prerequisites

- Fly.io account: Sign up at [fly.io](https://fly.io)
- Fly CLI installed: `brew install flyctl` (or appropriate method for your OS)
- A configured LLM provider

### Option 1: Deploying with Convex Cloud Backend

1. Deploy a Convex backend:
```bash
npm i
npx convex deploy
```

2. Deploy the AI Town frontend to Fly.io:
```bash
fly launch
fly secrets set VITE_CONVEX_URL=<convex-url>
```

3. Update `vite.config.ts` to include your Fly.io app domain:
```typescript
server: {
  allowedHosts: ['your-fly-app-name.fly.dev', 'localhost', '127.0.0.1'],
},
```

4. Redeploy the frontend:
```bash
fly deploy
```

Sources: [fly/README.md:1-54](), [vite.config.ts:1-12]()

### Option 2: Self-hosting Convex on Fly.io

This option deploys both the Convex backend and frontend to Fly.io.

1. Deploy a self-hosted Convex instance:
```bash
cd fly/backend
fly launch
```

2. Set environment variables for the backend:
```bash
fly secrets set CONVEX_CLOUD_ORIGIN="<fly-backend-url>" CONVEX_SITE_ORIGIN="<fly-backend-url>/http"
```

3. Generate an admin key:
```bash
fly ssh console --command "./generate_admin_key.sh"
```

4. Create a `.env.local` file with:
```
CONVEX_SELF_HOSTED_URL="<fly-backend-url>"
CONVEX_SELF_HOSTED_ADMIN_KEY="<your-admin-key>"
```

5. Deploy your Convex functions:
```bash
npx convex dev --run init --once
```

6. Deploy the frontend app:
```bash
fly launch -e VITE_CONVEX_URL=<fly-backend-url>
```

7. (Optional) Deploy the Convex dashboard:
```bash
cd fly/dashboard
fly launch -e NEXT_PUBLIC_DEPLOYMENT_URL=<fly-backend-url>
fly scale count 1
```

```mermaid
flowchart TD
    A["Fly.io Deployment Architecture"]
    
    subgraph "Option 1: With Convex Cloud"
        B1["Convex Cloud (Backend)"]
        B2["Fly.io (Frontend App)"]
        B2 -->|"VITE_CONVEX_URL"| B1
    end
    
    subgraph "Option 2: Self-hosted Convex"
        C1["Fly.io (Convex Backend)"]
        C2["Fly.io (Frontend App)"]
        C3["Fly.io (Dashboard) (Optional)"]
        
        C2 -->|"VITE_CONVEX_URL"| C1
        C3 -->|"NEXT_PUBLIC_DEPLOYMENT_URL"| C1
        C1 --- D[("Fly Volume: convex_data")]
    end
    
    E["Local Machine"] -->|"Deploy Code"| C1
    E -->|"LLM Connection"| F["LLM Provider"]
    C1 -.->|"Optional LLM Connection"| F
```

Sources: [fly/README.md:55-146](), [fly/backend/fly.toml:1-39](), [fly/dashboard/fly.toml:1-29]()

## Vercel Deployment

For deploying the frontend to Vercel while using the Convex cloud backend:

1. Deploy the Convex backend functions:
```bash
npx convex deploy
npx convex run init --prod
```

2. Register on Vercel and install the Vercel CLI:
```bash
npm install -g vercel
```

3. Deploy to Vercel:
```bash
vercel --prod
```

4. Configure the `VITE_CONVEX_URL` environment variable in your Vercel project settings.

Sources: [README.md:456-462](), [.vercelignore:1-3]()

## Environment Variables

Different deployment methods require different environment variables:

| Deployment Method | Required Variables | Description |
|-------------------|-------------------|-------------|
| Standard Convex | None for development | For production, deploy with `npx convex deploy` |
| Docker Compose | `CONVEX_SELF_HOSTED_ADMIN_KEY`<br>`CONVEX_SELF_HOSTED_URL` | Admin key from backend container<br>URL for self-hosted Convex |
| Fly.io (with Convex cloud) | `VITE_CONVEX_URL` | URL of your Convex cloud backend |
| Fly.io (self-hosted) | `CONVEX_CLOUD_ORIGIN`<br>`CONVEX_SITE_ORIGIN`<br>`VITE_CONVEX_URL` | URL of the backend<br>URL for HTTP endpoints<br>Frontend config for backend URL |
| Vercel | `VITE_CONVEX_URL` | URL of your Convex backend |

Sources: [README.md:418-434](), [docker-compose.yml:11-30](), [fly/README.md:97-103]()

## LLM Integration for Deployment

All deployments require configuring an LLM provider:

### Ollama (Default - Local Inference)

1. Download and install [Ollama](https://ollama.com/)
2. Run `ollama pull llama3` to download the model
3. For Docker, set `OLLAMA_HOST` to `http://host.docker.internal:11434`
4. For cloud deployments with local Ollama, use tunneling (see [Troubleshooting in README](README.md:464-513))

### OpenAI

1. Update `convex/util/llm.ts` to use OpenAI dimensions:
   ```typescript
   export const EMBEDDING_DIMENSION = OPENAI_EMBEDDING_DIMENSION;
   ```
2. Set the `OPENAI_API_KEY` environment variable
3. Optional: customize models with `OPENAI_CHAT_MODEL` and `OPENAI_EMBEDDING_MODEL`

### Together.ai

1. Update `convex/util/llm.ts` to use Together dimensions:
   ```typescript
   export const EMBEDDING_DIMENSION = TOGETHER_EMBEDDING_DIMENSION;
   ```
2. Set the `TOGETHER_API_KEY` environment variable
3. Optional: customize models with `TOGETHER_CHAT_MODEL` and `TOGETHER_EMBEDDING_MODEL`

Sources: [README.md:170-254]()

## Deployment Troubleshooting

If you encounter issues with your deployment:

### Wiping the Database and Starting Over

```bash
npx convex run testing:wipeAllTables
npx convex run init
```

### Stopping or Resuming the Backend

```bash
# To stop the backend
npx convex run testing:stop

# To resume
npx convex run testing:resume

# To kick the engine if it's not running
npx convex run testing:kick
```

### Docker to Ollama Connection Issues

If Docker can't connect to Ollama:

1. Ensure Docker is at least version 18.03
2. Verify Ollama is running with `curl http://localhost:11434`
3. Test from inside the container: `docker compose exec backend curl http://host.docker.internal:11434`

Sources: [README.md:323-369](), [README.md:515-646]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page explains how to deploy AI Town using Docker and Docker Compose, providing a self-contained environment that includes the frontend, backend, and dashboard components. Docker deployment allows you to run the entire application stack locally without needing a Convex account, making it ideal for development, testing, or self-hosted production deployments.

For cloud-based deployment options, see [Fly.io Deployment](#7.2) or for details specifically about self-hosting just the Convex backend, see [Self-Hosting Convex](#7.3).

## Overview of Docker Deployment Architecture

Docker Deployment of AI Town consists of three main services running in containers, all connected through a Docker network.

**Docker Deployment Architecture**

```mermaid
graph TD
    subgraph "Docker Environment"
        Frontend["Frontend Service<br>(port 5173)"]
        Backend["Convex Backend<br>(ports 3210/3211)"]
        Dashboard["Convex Dashboard<br>(port 6791)"]
        DataVolume["Docker Volume: data"]
        
        Frontend -->|"API Calls"| Backend
        Dashboard -->|"Admin Interface"| Backend
        Backend -->|"Persistent Storage"| DataVolume
    end
    
    User["User Browser"] -->|"http://localhost:5173"| Frontend
    Admin["Admin Browser"] -->|"http://localhost:6791"| Dashboard
    LLM["Ollama (optional)<br>on host machine"] <-.->|"http://host.docker.internal:11434"| Backend
```

Sources: [docker-compose.yml:1-53](), [README.md:108-128]()

## Prerequisites

Before deploying AI Town with Docker, ensure you have:

1. Docker and Docker Compose installed (Docker Desktop includes both for Windows/Mac users)
2. Git installed to clone the repository
3. At least 4GB of free RAM for running the containers
4. If using local LLM inference: Ollama installed on your host machine

Sources: [README.md:108-128](), [Dockerfile:1-49]()

## Deployment Steps

Follow these steps to deploy AI Town using Docker:

### 1. Clone the Repository

```bash
git clone https://github.com/a16z-infra/ai-town.git
cd ai-town
```

### 2. Start the Docker Containers

```bash
docker compose up --build -d
```

The `-d` flag runs the containers in detached mode (background). After running this command:

- The frontend will be available at http://localhost:5173
- The backend will be running at http://localhost:3210 (3211 for HTTP API)
- The dashboard will be available at http://localhost:6791

Sources: [README.md:113-122](), [docker-compose.yml:1-53]()

### 3. Generate an Admin Key

To access the dashboard and deploy from the Convex CLI, generate an admin key:

```bash
docker compose exec backend ./generate_admin_key.sh
```

Add the generated key to your `.env.local` file:

```
CONVEX_SELF_HOSTED_ADMIN_KEY="<admin-key>"
CONVEX_SELF_HOSTED_URL="http://127.0.0.1:3210"
```

Sources: [README.md:124-137]()

### 4. Set Up the Convex Backend

Initialize the backend with:

```bash
npm run predev
```

To continuously deploy new code to the backend and view logs:

```bash
npm run dev:backend
```

Sources: [README.md:138-148](), [package.json:9-11]()

### 5. Access the Dashboard

Visit http://localhost:6791 and enter the admin key generated earlier to access the Convex dashboard.

Sources: [README.md:147-148](), [docker-compose.yml:38-46]()

## Connecting to Ollama for Local LLM Inference

**LLM Connection Diagram**

```mermaid
sequenceDiagram
    participant FE as "Frontend Container"
    participant BE as "Backend Container"
    participant Host as "Host Machine"
    participant Ollama as "Ollama on Host"
    
    FE->>BE: Request LLM completion
    BE->>Host: Forward to host.docker.internal:11434
    Host->>Ollama: Process request
    Ollama->>Host: Return completion
    Host->>BE: Forward response
    BE->>FE: Return completion to client
```

To configure Docker to connect to Ollama running on your host machine:

1. Configure the backend to use Ollama:

```bash
npx convex env set OLLAMA_HOST http://host.docker.internal:11434
```

2. Test the connection:

```bash
docker compose exec backend /bin/bash -c "curl http://host.docker.internal:11434"
```

If the response is "Ollama is running", the connection is working correctly.

Sources: [README.md:153-169](), [docker-compose.yml:17-36]()

## Docker Service Configuration

The Docker Compose setup includes three services:

**Docker Compose Services**

| Service | Image | Purpose | Ports |
|---------|-------|---------|-------|
| frontend | Custom built | Serves the React application | 5173 |
| backend | ghcr.io/get-convex/convex-backend:latest | Runs the Convex backend database and functions | 3210, 3211 |
| dashboard | ghcr.io/get-convex/convex-dashboard:latest | Provides admin interface to Convex | 6791 |

**Service Configuration Details:**

```mermaid
graph TD
    subgraph "frontend"
        FEConfig["Configuration:"]
        FEVols["Volumes: <br>- Current directory → /usr/src/app<br>- node_modules volume"]
        FEEnv["Environment:<br>- VITE_CONVEX_URL=http://127.0.0.1:3210"]
    end
    
    subgraph "backend"
        BEConfig["Configuration:"]
        BEVols["Volumes: <br>- data volume → /convex/data"]
        BEEnv["Environment:<br>- CONVEX_CLOUD_ORIGIN<br>- CONVEX_SITE_ORIGIN"]
        BEHealth["Healthcheck: <br>curl -f http://localhost:3210/version"]
    end
    
    subgraph "dashboard"
        DEConfig["Configuration:"]
        DEEnv["Environment:<br>- NEXT_PUBLIC_DEPLOYMENT_URL"]
        DEDeps["Depends on: <br>backend (healthy)"]
    end
```

Sources: [docker-compose.yml:1-53](), [Dockerfile:1-49]()

## Docker Volume and Network Configuration

The Docker Compose setup creates:

1. A named volume `data` for persisting Convex backend data
2. A bridge network `ai-town-network` for communication between containers

Sources: [docker-compose.yml:48-53]()

## Dockerfile Details

The frontend is built using a custom Dockerfile:

1. Uses Ubuntu 22.04 as the base image
2. Installs system dependencies and Node.js 18
3. Sets up the working directory and installs npm dependencies
4. Exposes port 5173 and runs the Vite development server

Source files excluded by `.dockerignore` include:
- Node modules and dependencies
- Environment files and build artifacts
- Local Convex data

Sources: [Dockerfile:1-49](), [.dockerignore:1-47]()

## Debugging Docker Deployment

### Viewing Container Logs

To view logs from a specific service:

```bash
docker compose logs frontend
docker compose logs backend
docker compose logs dashboard
```

### Interactive Terminal

To launch an interactive terminal in a container:

```bash
docker compose exec frontend /bin/bash
docker compose exec backend /bin/bash
```

Sources: [README.md:632-639]()

### Updating Browser List

If you encounter browser compatibility issues:

```bash
docker compose exec frontend npx update-browserslist-db@latest
```

Sources: [README.md:643-645](), [Dockerfile:40]()

### Ollama Connection Issues

If the backend cannot connect to Ollama:

1. Ensure Docker is at least version 18.03 (required for `host.docker.internal`)
2. Verify Ollama is running with `curl http://localhost:11434` from the host
3. Test connection from inside the container with:
   ```bash
   docker compose exec backend curl http://host.docker.internal:11434
   ```

4. If needed, use `socat` to bridge traffic:
   ```bash
   docker compose exec backend /bin/bash
   HOST_IP=YOUR-HOST-IP
   socat TCP-LISTEN:11434,fork TCP:$HOST_IP:11434
   ```

Sources: [README.md:589-631]()

## Stopping and Restarting

To stop all services but keep volumes:

```bash
docker compose stop
```

To restart services:

```bash
docker compose start
```

To stop and remove containers, networks, but keep volumes:

```bash
docker compose down
```

To completely remove everything including volumes:

```bash
docker compose down -v
```

Sources: [README.md:113-122]()

## Docker Deployment Workflow

**Complete Deployment Workflow**

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Start Docker Containers<br>docker compose up --build -d"]
    B --> C["Generate Admin Key<br>docker compose exec backend ./generate_admin_key.sh"]
    C --> D["Update .env.local with Admin Key"]
    D --> E["Initialize Backend<br>npm run predev"]
    E --> F["Deploy Backend Code<br>npm run dev:backend"]
    
    subgraph "Optional: Configure LLM"
        G["Install Ollama on host"]
        H["Configure OLLAMA_HOST<br>npx convex env set OLLAMA_HOST http://host.docker.internal:11434"]
        I["Test connection<br>docker compose exec backend curl http://host.docker.internal:11434"]
    end
    
    F --> G
    G --> H
    H --> I
    
    F --> J["Access Frontend<br>http://localhost:5173"]
    F --> K["Access Dashboard<br>http://localhost:6791"]
```

Sources: [README.md:108-169](), [package.json:5-15]()

## Comparing Docker Deployment with Other Methods

Docker deployment offers several advantages over other deployment methods:

| Feature | Docker Deployment | Standard Convex Setup | Fly.io Deployment |
|---------|------------------|----------------------|-------------------|
| Convex Account Required | No | Yes | Yes |
| Self-contained | Yes | No | No |
| Persistence | Docker volume | Cloud-hosted | Fly.io volumes |
| Local Development | Yes | Yes | No |
| Production Ready | Yes (self-hosted) | Yes (cloud) | Yes (cloud) |
| Setup Complexity | Medium | Low | High |

Sources: [README.md:59-76]()

## Conclusion

Docker deployment provides a self-contained way to run AI Town entirely on your local machine without requiring a Convex account. This approach is ideal for development, testing, or self-hosting in environments where cloud solutions aren't preferred.

For more complex deployment scenarios or to deploy to the cloud, consider the other deployment options covered in [Fly.io Deployment](#7.2) or standard cloud deployment.

---

# Page: Fly.io Deployment

# Fly.io Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [.vercelignore](.vercelignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [fly/README.md](fly/README.md)
- [fly/backend/fly.toml](fly/backend/fly.toml)
- [fly/dashboard/fly.toml](fly/dashboard/fly.toml)
- [vite.config.ts](vite.config.ts)

</details>



This document provides comprehensive instructions for deploying AI Town to [Fly.io](https://fly.io), a platform that makes it easy to deploy containers to the cloud. There are two main approaches covered: standard deployment using Convex cloud for the backend, and self-hosting the entire stack including the Convex backend on Fly.io. For Docker deployment, see [Docker Deployment](#7.1); for self-hosting Convex outside of Fly.io, see [Self-Hosting Convex](#7.3).

## Deployment Architecture Overview

The AI Town deployment on Fly.io can follow two main patterns:

### Standard Deployment Architecture

```mermaid
flowchart TD
    subgraph "Fly.io"
        FE["AI Town Frontend"]
    end
    
    subgraph "Convex Cloud"
        CB["Convex Backend"]
        DB[(Database)]
    end
    
    subgraph "LLM Provider"
        LLM["LLM Service<br>(OpenAI, Together.ai, etc.)"]
    end
    
    FE <--> CB
    CB <--> DB
    CB <--> LLM
    
    User["User"] --> FE
```

### Self-hosted Deployment Architecture

```mermaid
flowchart TD
    subgraph "Fly.io"
        FE["AI Town Frontend"]
        CB["Self-hosted Convex Backend"]
        DB[(Convex Database)]
        CD["Convex Dashboard (Optional)"]
    end
    
    subgraph "LLM Provider"
        LLM["LLM Service<br>(OpenAI, Together.ai, etc.)"]
    end
    
    FE <--> CB
    CB <--> DB
    CB <--> LLM
    CD --> CB
    
    User["User"] --> FE
```

Sources: [fly/README.md:1-147](), [README.md:1-711]()

## Prerequisites

Before you begin deploying AI Town to Fly.io, ensure you have the following:

1. **Fly.io account**: Sign up at [fly.io](https://fly.io)
2. **Fly.io CLI installed**: 
   - For Mac: `brew install flyctl`
   - For other platforms: See Fly.io documentation
3. **LLM Configuration**: Have your LLM provider credentials ready:
   - Ollama (local)
   - OpenAI API key
   - Together.ai API key
   - Or any other OpenAI-compatible API
4. **Git**: To clone the repository

Sources: [fly/README.md:5-9](), [README.md:172-250]()

## Standard Deployment (with Convex Cloud)

This approach uses Fly.io to host the frontend while using Convex's cloud service for the backend.

### Step 1: Clone the Repository

```bash
git clone https://github.com/a16z-infra/ai-town.git
cd ai-town
```

### Step 2: Deploy the Convex Backend

Install dependencies and deploy the Convex functions to Convex's cloud:

```bash
npm install
npx convex deploy
```

After deployment, initialize the backend:

```bash
npx convex run init --prod
```

### Step 3: Deploy the Frontend to Fly.io

Run the Fly.io launch command to initialize your app:

```bash
fly launch
```

During the launch process, Fly.io will guide you through setting up your application. When prompted:
- Create a new app with a generated name or provide your own
- Choose a region close to your users
- Say yes to setting up PostgreSQL or Redis if asked (though they're not required)

### Step 4: Configure Environment Variables

Set your Convex URL as a secret in your Fly.io application:

```bash
fly secrets set VITE_CONVEX_URL=<convex-url>
```

The Convex URL can be found in the output of `npx convex deploy` or in the [Convex dashboard](https://dashboard.convex.dev/deployment/settings) listed as "Deployment URL".

### Step 5: Update the Allowed Hosts

Update the `vite.config.ts` file to include your Fly.io app's hostname in the allowed hosts list:

```typescript
server: {
  allowedHosts: ['your-app-name.fly.dev', 'localhost', '127.0.0.1'],
},
```

### Step 6: Deploy the Updated Configuration

```bash
fly deploy
```

Your AI Town application should now be accessible at `https://your-app-name.fly.dev`.

Sources: [fly/README.md:12-54](), [vite.config.ts:1-12]()

## Self-hosting Convex on Fly.io

If you prefer to host the entire stack on Fly.io, including the Convex backend, follow these steps:

```mermaid
sequenceDiagram
    participant User
    participant Terminal as "Local Terminal"
    participant FlyBackend as "Fly.io Backend"
    participant FlyFrontend as "Fly.io Frontend"
    participant FlyDashboard as "Convex Dashboard"
    
    User->>Terminal: Clone repository
    User->>Terminal: cd fly/backend
    Terminal->>FlyBackend: fly launch
    Note over FlyBackend: Self-hosted Convex backend deployed
    
    User->>Terminal: Set environment variables
    Terminal->>FlyBackend: fly secrets set CONVEX_CLOUD_ORIGIN, CONVEX_SITE_ORIGIN
    
    User->>Terminal: Generate admin key
    Terminal->>FlyBackend: fly ssh console --command "./generate_admin_key.sh"
    FlyBackend-->>Terminal: Admin key returned
    
    User->>Terminal: Configure local .env.local
    User->>Terminal: Deploy Convex functions
    Terminal->>FlyBackend: npx convex dev --run init --once
    
    User->>Terminal: cd to project root
    Terminal->>FlyFrontend: fly launch -e VITE_CONVEX_URL=<backend-url>
    Note over FlyFrontend: Frontend deployed pointing to backend
    
    User->>Terminal: cd fly/dashboard
    Terminal->>FlyDashboard: fly launch -e NEXT_PUBLIC_DEPLOYMENT_URL=<backend-url>
    Note over FlyDashboard: Optional dashboard deployed
```

### Step 1: Deploy the Convex Backend

```bash
cd fly/backend
fly launch
```

When prompted, choose to copy the configuration and accept the defaults. Note the URL of your deployed backend (e.g., `https://ai-town-convex-backend-1234567890.fly.dev`).

### Step 2: Configure Backend Environment Variables

Set the environment variables for your backend:

```bash
fly secrets set CONVEX_CLOUD_ORIGIN="<fly-backend-url>" CONVEX_SITE_ORIGIN="<fly-backend-url>/http"
```

These variables tell the backend its own URL so it can generate proper URLs for webhooks and callbacks.

### Step 3: Generate an Admin Key

```bash
fly ssh console --command "./generate_admin_key.sh"
```

This command will output an admin key that you'll need to authenticate with the backend.

### Step 4: Configure Local Environment

Navigate back to the root of the repository and create a `.env.local` file with:

```
CONVEX_SELF_HOSTED_URL="<fly-backend-url>"
CONVEX_SELF_HOSTED_ADMIN_KEY="<your-admin-key>"
```

### Step 5: Deploy Convex Functions to the Backend

```bash
npx convex dev --run init --once
```

This command will deploy your functions and initialize the game engine. For continuous development:

```bash
npx convex dev
```

### Step 6: Deploy the Frontend

```bash
fly launch -e VITE_CONVEX_URL=<fly-backend-url>
```

Update the `vite.config.ts` with your app's hostname and redeploy:

```bash
fly deploy
```

### Step 7: (Optional) Deploy the Convex Dashboard

The dashboard allows you to monitor and manage your Convex backend:

```bash
cd fly/dashboard
fly launch -e NEXT_PUBLIC_DEPLOYMENT_URL=<fly-backend-url>
fly scale count 1
```

Sources: [fly/README.md:55-147](), [fly/backend/fly.toml:1-39](), [fly/dashboard/fly.toml:1-29]()

## Configuration Files

### Backend Configuration (`fly.toml`)

The backend deployment uses a configuration file located at `fly/backend/fly.toml`. Key settings include:

| Setting | Value | Description |
|---------|-------|-------------|
| image | `ghcr.io/get-convex/convex-backend:...` | Docker image for the Convex backend |
| TMPDIR | `/convex/data/tmp` | Temporary directory path |
| destination | `/convex/data` | Data storage location |
| internal_port | 3210 | Internal port for the HTTP service |
| memory | 1gb | VM memory allocation |
| cpus | 1 | CPU allocation |

### Dashboard Configuration (`fly.toml`)

The dashboard uses a configuration at `fly/dashboard/fly.toml` with these key settings:

| Setting | Value | Description |
|---------|-------|-------------|
| image | `ghcr.io/get-convex/convex-dashboard:...` | Docker image for Convex dashboard |
| internal_port | 6791 | Internal port for the dashboard |
| memory | 1gb | VM memory allocation |
| cpus | 1 | CPU allocation |

Sources: [fly/backend/fly.toml:1-39](), [fly/dashboard/fly.toml:1-29]()

## LLM Configuration

When deploying to Fly.io, you'll need to configure your LLM provider. The most straightforward approach is to use a cloud LLM provider like OpenAI or Together.ai:

1. For OpenAI:
   ```bash
   fly secrets set OPENAI_API_KEY='your-key'
   ```

2. For Together.ai:
   ```bash
   fly secrets set TOGETHER_API_KEY='your-key'
   ```

3. For other OpenAI-compatible APIs:
   ```bash
   fly secrets set LLM_API_URL='your-url'
   fly secrets set LLM_API_KEY='your-key'
   fly secrets set LLM_MODEL='your-chat-model'
   fly secrets set LLM_EMBEDDING_MODEL='your-embedding-model'
   ```

Note: When changing LLM providers, you should update the `EMBEDDING_DIMENSION` in `convex/util/llm.ts` to match your chosen embedding model.

Sources: [README.md:198-250]()

## Troubleshooting

### Frontend Cannot Connect to Backend

If your frontend deployed on Fly.io cannot connect to the Convex backend:

1. Verify that the `VITE_CONVEX_URL` environment variable is set correctly:
   ```bash
   fly secrets list
   ```

2. Ensure the backend URL is accessible from your browser.

3. Check that your `vite.config.ts` includes the correct hostname in `allowedHosts`.

### Self-hosted Convex Issues

For issues with the self-hosted Convex backend:

1. Check if the backend is running:
   ```bash
   fly status -a your-backend-app-name
   ```

2. View logs for errors:
   ```bash
   fly logs -a your-backend-app-name
   ```

3. Verify the admin key is correct by accessing the dashboard with it.

4. Check that environment variables are set correctly:
   ```bash
   fly secrets list -a your-backend-app-name
   ```

Sources: [fly/README.md:65-147](), [README.md:515-621]()

---

# Page: Self-Hosting Convex

# Self-Hosting Convex

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [.vercelignore](.vercelignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [fly/README.md](fly/README.md)
- [fly/backend/fly.toml](fly/backend/fly.toml)
- [fly/dashboard/fly.toml](fly/dashboard/fly.toml)
- [vite.config.ts](vite.config.ts)

</details>



This document provides detailed instructions for self-hosting the Convex backend for AI Town. Self-hosting gives you full control over the backend infrastructure, which can be useful for development, testing, or deployment scenarios where you prefer not to use the Convex cloud service. For information about deploying to Fly.io, see [Fly.io Deployment](#7.2).

## Overview of Self-Hosting Options

AI Town's backend runs on Convex, which can be self-hosted in different ways:

1. **Docker Compose**: Run the entire stack locally with containers
2. **Self-hosting on Fly.io**: Deploy the Convex backend as a Fly.io application

### Self-Hosting Architecture

```mermaid
flowchart TD
    subgraph "Self-Hosted Convex"
        B["Convex Backend\n(Port 3210)"]
        H["HTTP API\n(Port 3211)"]
        D["Dashboard\n(Port 6791)"]
        DS[("Data Storage\n(Volume)")]
    end
    
    subgraph "AI Town Application"
        F["Frontend"]
        LLM["LLM Provider\n(Ollama, OpenAI, etc.)"]
    end
    
    F -->|"Connects to"| B
    B <-->|"Reads/Writes"| DS
    B -->|"Exposes"| H
    D -->|"Monitors"| B
    B -->|"Makes requests to"| LLM
```

Sources: [README.md:108-122](), [docker-compose.yml:14-46]()

## Docker Compose Setup

Docker Compose is the simplest way to self-host Convex, providing a containerized environment with all necessary components.

### Prerequisites

- Docker and Docker Compose installed
- Git repository cloned
- Basic familiarity with terminal commands

### Setup Steps

1. **Start the containers**:

```bash
docker compose up --build -d
```

This command starts three services:
- Frontend: Available at http://localhost:5173
- Backend: Available at http://localhost:3210 (API) and http://localhost:3211 (HTTP API)
- Dashboard: Available at http://localhost:6791

2. **Generate an admin key**:

```bash
docker compose exec backend ./generate_admin_key.sh
```

3. **Configure environment variables**:
   
Create or update `.env.local` file in the project root with:

```
CONVEX_SELF_HOSTED_ADMIN_KEY="<admin-key>" # Include the quotes
CONVEX_SELF_HOSTED_URL="http://127.0.0.1:3210"
```

4. **Initialize the backend**:

```bash
npm run predev
```

5. **Deploy code to the backend**:

```bash
npm run dev:backend
```

Sources: [README.md:108-122](), [README.md:125-151]()

### Docker Compose Architecture

```mermaid
flowchart TD
    subgraph "Docker Network"
        FE["frontend\nContainer\n(Vite app)"]
        BE["backend\nContainer\n(Convex)"]
        DE["dashboard\nContainer\n(Convex UI)"]
        VOL[("data\nVolume")]
    end
    
    USER["Browser User"]
    
    USER -->|"5173"| FE
    USER -->|"6791"| DE
    USER -->|"3210/3211"| BE
    
    FE -->|"Connects to backend\nVITE_CONVEX_URL"| BE
    BE <-->|"Stores data"| VOL
    DE -->|"Monitors backend\nNEXT_PUBLIC_DEPLOYMENT_URL"| BE
```

Sources: [docker-compose.yml:4-46]()

## Self-Hosting on Fly.io

Fly.io provides a platform for deploying applications to the cloud, allowing you to self-host Convex in a production environment.

### Prerequisites

- Fly.io account
- Fly CLI installed (`brew install flyctl`)
- AI Town repository cloned

### Deployment Steps

1. **Deploy the backend**:

```bash
cd fly/backend
fly launch
```

2. **Configure backend environment variables**:

```bash
fly secrets set CONVEX_CLOUD_ORIGIN="<fly-backend-url>" CONVEX_SITE_ORIGIN="<fly-backend-url>/http"
```

3. **Generate an admin key**:

```bash
fly ssh console --command "./generate_admin_key.sh"
```

4. **Configure local environment**:

Create a `.env.local` file in the project root:

```
CONVEX_SELF_HOSTED_URL="<fly-backend-url>"
CONVEX_SELF_HOSTED_ADMIN_KEY="<your-admin-key>"
```

5. **Deploy your Convex functions**:

```bash
npx convex dev --run init --once
```

6. **Deploy the dashboard (optional)**:

```bash
cd fly/dashboard
fly launch -e NEXT_PUBLIC_DEPLOYMENT_URL=<fly-backend-url>
fly scale count 1
```

Sources: [fly/README.md:55-146]()

## Configuration and Environment Variables

### Backend Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `CONVEX_CLOUD_ORIGIN` | The base URL for the Convex API | `http://127.0.0.1:3210` |
| `CONVEX_SITE_ORIGIN` | The base URL for the HTTP API | `http://127.0.0.1:3211` |
| `INSTANCE_NAME` | Name for your Convex instance | - |
| `INSTANCE_SECRET` | Secret key for your instance | - |
| `DATABASE_URL` | Custom database URL (optional) | - |

### Frontend Environment Variables

| Variable | Description |
|----------|-------------|
| `VITE_CONVEX_URL` | URL of the Convex backend API |
| `CONVEX_SELF_HOSTED_URL` | URL of the self-hosted Convex backend |
| `CONVEX_SELF_HOSTED_ADMIN_KEY` | Admin key for authorization |

### Dashboard Environment Variables

| Variable | Description |
|----------|-------------|
| `NEXT_PUBLIC_DEPLOYMENT_URL` | URL of the Convex backend |

Sources: [docker-compose.yml:14-46](), [README.md:134-137](), [fly/README.md:98-103]()

## Using the Admin Dashboard

The admin dashboard provides a web interface for managing your self-hosted Convex instance.

### Accessing the Dashboard

- Local Docker setup: http://localhost:6791
- Fly.io deployment: The URL provided by Fly.io after deployment

### Dashboard Capabilities

- Monitor function execution
- Browse and query database tables
- View logs
- Run functions manually
- Configure deployment settings

### Authentication

When accessing the dashboard, you'll need to authenticate using the admin key generated during setup.

Sources: [README.md:144-151](), [fly/README.md:125-146]()

## Connecting to LLM Services

When self-hosting Convex, you need to configure your LLM provider. The backend needs to be able to reach your chosen LLM service.

### Using Local Ollama with Docker

1. Set the Ollama host to point to the Docker host machine:

```bash
npx convex env set OLLAMA_HOST http://host.docker.internal:11434
```

2. Test the connection:

```bash
docker compose exec backend /bin/bash curl http://host.docker.internal:11434
```

### Using Cloud LLM Providers

Follow the instructions in the main README to configure OpenAI, Together.ai, or other providers, making sure the environment variables are set in your self-hosted Convex environment.

Sources: [README.md:154-166](), [README.md:198-250]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Cannot connect to Ollama from Docker | Try using `socat` to bridge traffic or ensure host.docker.internal is working |
| Dashboard authentication fails | Regenerate the admin key and update environment variables |
| Backend not starting | Check Docker logs with `docker compose logs backend` |
| Database errors | The database may need to be wiped and reinitialized |

### Debugging Docker Containers

Launch an interactive shell in a container:

```bash
docker compose exec backend /bin/bash
```

### Wiping the Database

If you need to start fresh:

```bash
npx convex run testing:wipeAllTables
npx convex run init
```

Sources: [README.md:515-529](), [README.md:631-641]()

## Data Persistence

When self-hosting with Docker Compose, data is stored in a Docker volume named `data`. This ensures your database persists across container restarts.

When hosting on Fly.io, the backend uses a mounted volume named `convex_data` as specified in the `fly.toml` configuration.

```mermaid
flowchart TD
    subgraph "Docker Compose Setup"
        BE1["backend\nContainer"]
        DV["data\nVolume"]
    end
    
    subgraph "Fly.io Setup"
        BE2["backend\nService"]
        CV["convex_data\nVolume"]
    end
    
    BE1 <-->|"Stores data"| DV
    BE2 <-->|"Stores data"| CV
```

Sources: [docker-compose.yml:48-49](), [fly/backend/fly.toml:15-17]()

## Security Considerations

When self-hosting Convex, consider these security aspects:

1. **Admin Key Protection**: Store the admin key securely and don't commit it to your repository
2. **Network Exposure**: Limit access to the backend and dashboard ports
3. **Environment Variables**: Use proper secret management for environment variables
4. **LLM API Keys**: Securely manage any API keys for external LLM services

Sources: [README.md:134-137](), [fly/README.md:98-103]()