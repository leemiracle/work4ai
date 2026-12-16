<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gemini-multimodal-live-demo · page 5 Environment Setup · fetched 2026-11-25 -->

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/env.example](client/env.example)
- [server/sesame.py](server/sesame.py)

</details>



This page provides instructions for setting up and configuring the Gemini Multimodal Live Demo application environment. It covers both server and client configuration necessary to run the application successfully.

For detailed instructions on running the server and client applications after setup, see [Running the Server](#6.1) and [Running the Client](#6.2).

## Environment Setup Overview

The Gemini Multimodal Live Demo uses a CLI tool called `sesame.py` to simplify environment configuration. This tool manages API keys, database setup, and application configuration through a series of interactive commands.

```mermaid
flowchart TD
    Start([Begin Setup]) --> InitServer["Initialize Server\nsesame.py init"]
    InitServer --> ConfigAPI["Configure API Keys\n- Gemini API Key (required)\n- Daily API Key (optional)"]
    ConfigAPI --> TestDB["Test Database\nsesame.py test_db"]
    TestDB --> InitClient["Initialize Client\nsesame.py init-client"]
    InitClient --> RunServer["Run Server\nsesame.py run"]
    RunServer --> RunClient["Run Client Application\n(See client documentation)"]
```

**Diagram: Environment Setup Process Flow**

Sources: [server/sesame.py:183-258](), [server/sesame.py:264-311](), [server/sesame.py:319-363](), [server/sesame.py:367-407]()

## Server Configuration

The server component requires configuration of API keys and database settings through an environment file (`.env`).

### Required API Keys

The application requires the following API keys:

| API Service | Environment Variable | Required? | Purpose |
|-------------|---------------------|-----------|---------|
| Google Gemini | `GEMINI_API_KEY` | Required | Powers the multimodal language model capabilities |
| Daily.co | `DAILY_API_KEY` | Optional | Enables WebRTC for voice, camera, and screen sharing |

### Setting Up the Server Environment

The server environment is set up using the `init` command in the `sesame.py` CLI:

```mermaid
flowchart TD
    Init["sesame.py init"] --> CheckEnv{"Existing .env?"}
    CheckEnv -- Yes --> Backup["Backup existing .env"]
    CheckEnv -- No --> GetGeminiKey["Get Gemini API Key"]
    Backup --> GetGeminiKey
    GetGeminiKey --> DailyPrompt{"Enable Daily.co?"}
    DailyPrompt -- Yes --> GetDailyKey["Get Daily API Key"]
    DailyPrompt -- No --> SkipDaily["Set empty Daily API Key"]
    GetDailyKey --> SaveKeys["Save to .env file"]
    SkipDaily --> SaveKeys
    SaveKeys --> DBPrompt{"Test database now?"}
    DBPrompt -- Yes --> TestDB["Run database tests"]
    DBPrompt -- No --> Skip["Skip (will be created on first run)"]
    TestDB --> Complete([Setup Complete])
    Skip --> Complete
```

**Diagram: Server Environment Setup Process**

Sources: [server/sesame.py:183-258]()

### Database Configuration

The application uses SQLite for persistent storage. The database URL is configured in the `.env` file as `DATABASE_URL`. By default, it's set to `sqlite+aiosqlite:///./sesame.db`, creating a database file in the server directory.

You can test the database connection and initialize the schema with:

```
python sesame.py test_db
```

This command:
1. Initializes the database schema
2. Tests the database connection
3. Displays the SQLite version
4. Shows the absolute path to the database file

Sources: [server/sesame.py:264-311]()

## Client Configuration

The client application needs to know the URL of the server API to communicate with it.

### Setting Up the Client Environment

The client is configured using the `init-client` command, which creates a `.env.local` file in the client directory:

```mermaid
flowchart TD
    InitClient["sesame.py init-client"] --> CheckDir{"Client directory exists?"}
    CheckDir -- Yes --> GetPort["Get server port\n(default: 7860)"]
    CheckDir -- No --> AskPath["Ask for client directory path"]
    AskPath --> ValidPath{"Path valid?"}
    ValidPath -- Yes --> GetPort
    ValidPath -- No --> RetryPath["Try again"]
    RetryPath --> AskPath
    GetPort --> BuildURL["Build server URL\nhttp://127.0.0.1:{port}/api"]
    BuildURL --> Confirm{"Confirm configuration"}
    Confirm -- Yes --> WriteEnv["Write .env.local file\nVITE_SERVER_URL={url}"]
    Confirm -- No --> Exit([Exit])
    WriteEnv --> Complete([Setup Complete])
```

**Diagram: Client Environment Setup Process**

Sources: [server/sesame.py:367-407](), [client/env.example:1]()

The client `.env.local` file contains the `VITE_SERVER_URL` variable that points to the server's API endpoint:

```
VITE_SERVER_URL=http://127.0.0.1:7860/api
```

Sources: [client/env.example:1]()

## Environment Components and Interactions

The following diagram shows how different components in the application environment interact with each other:

```mermaid
graph TD
    subgraph "Server Environment"
        EnvFile[".env file"]
        SQLiteDB["SQLite Database\n(sesame.db)"]
        API["API Keys\n- GEMINI_API_KEY\n- DAILY_API_KEY"]
        ServerConfig["Server Configuration\n- WEBAPP_PORT\n- DATABASE_URL"]
        
        EnvFile --> API
        EnvFile --> ServerConfig
        ServerConfig --> SQLiteDB
    end
    
    subgraph "Client Environment"
        ClientEnv[".env.local file"]
        ServerURL["VITE_SERVER_URL"]
        
        ClientEnv --> ServerURL
    end
    
    subgraph "CLI Tool"
        InitCmd["init command"]
        TestDBCmd["test_db command"]
        RunCmd["run command"]
        InitClientCmd["init-client command"]
    end
    
    InitCmd --> EnvFile
    TestDBCmd --> SQLiteDB
    RunCmd -.-> EnvFile
    RunCmd --> ServerInstance["FastAPI Server Instance"]
    InitClientCmd --> ClientEnv
    
    ServerConfig --> ServerInstance
    ServerURL --> ServerInstance
```

**Diagram: Environment Configuration Components**

Sources: [server/sesame.py:30-63](), [server/sesame.py:183-258](), [server/sesame.py:319-363](), [server/sesame.py:367-407]()

## Command Reference

The `sesame.py` CLI tool provides the following commands for environment setup and management:

| Command | Description | Usage |
|---------|-------------|-------|
| `init` | Initialize a new project environment, creating a `.env` file with necessary API keys | `python sesame.py init` |
| `test_db` | Test database connection and schema initialization | `python sesame.py test_db` |
| `run` | Start the FastAPI server | `python sesame.py run [--host HOST] [--port PORT] [--reload/--no-reload]` |
| `init-client` | Initialize the client `.env.local` file with the correct server URL | `python sesame.py init-client` |

Sources: [server/sesame.py:183-258](), [server/sesame.py:264-311](), [server/sesame.py:319-363](), [server/sesame.py:367-407]()

## Environment Variables Summary

The following table summarizes all environment variables used in the application:

| Environment Variable | Component | Required | Default | Description |
|----------------------|-----------|----------|---------|-------------|
| `GEMINI_API_KEY` | Server | Yes | None | Google Gemini API key for multimodal capabilities |
| `DAILY_API_KEY` | Server | No | Empty string | Daily.co API key for WebRTC features |
| `DATABASE_URL` | Server | Yes | `sqlite+aiosqlite:///./sesame.db` | Database connection URL |
| `WEBAPP_PORT` | Server | No | 7860 | Port for the FastAPI server |
| `VITE_SERVER_URL` | Client | Yes | `http://127.0.0.1:7860/api` | URL pointing to the server API |

Sources: [server/sesame.py:30-63](), [server/sesame.py:183-258](), [client/env.example:1]()

This environment setup forms the foundation for the application, ensuring that the server and client components can communicate properly and that the necessary external services are configured correctly.

---

