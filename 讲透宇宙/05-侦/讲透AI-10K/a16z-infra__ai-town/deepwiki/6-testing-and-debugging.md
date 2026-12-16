<!-- source: DeepWiki mcp.deepwiki.com · repo a16z-infra/ai-town · page 6 Testing and Debugging · fetched 2026-11-19 -->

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

