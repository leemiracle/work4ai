<!-- source: DeepWiki mcp.deepwiki.com · repo a16z-infra/ai-town · page 2 Backend System · fetched 2026-11-19 -->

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

