<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gemini-multimodal-live-demo · page 6 Getting Started · fetched 2026-11-25 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/sesame.py](server/sesame.py)

</details>



This page provides technical instructions for setting up and running the Gemini Multimodal Live Demo. It covers prerequisites, environment setup, server and client configuration, and launching procedures. For a deeper understanding of the system architecture, see [System Architecture](#2).

## Prerequisites

Before setting up the application, you need:

### Required API Keys

| API Key | Purpose | Requirement |
|---------|---------|-------------|
| Gemini API Key | Powers all LLM and multimodal capabilities | Required |
| Daily API Key | Enables WebRTC voice, camera, and screenshare | Optional |

### Software Requirements

* Python 3.10, 3.11, or 3.12 (due to dependency constraints)
* Node.js and npm (for client application)
* Git (for cloning the repository)

Sources: [README.md:20-22]()

## Setup Flow

The following diagram illustrates the complete setup process:

```mermaid
flowchart TD
    subgraph "Setup Process"
        Clone["Clone Repository"] --> ServerSetup
        
        subgraph ServerSetup["Server Setup"]
            Python["Create Python venv"] --> 
            PythonDeps["pip install requirements"] -->
            SesameInit["sesame.py init"] -->
            APIKeys["Configure API Keys"] -->
            DBInit["Database Initialization"]
        end
        
        subgraph ClientSetup["Client Setup"]
            ClientOption{{"Setup Method"}}
            CLIOption["sesame.py init-client"]
            ManualOption["Manual .env.local creation"]
            ClientOption -->|"Option 1: CLI"| CLIOption
            ClientOption -->|"Option 2: Manual"| ManualOption
            CLIOption --> NPMInstall
            ManualOption --> NPMInstall
            NPMInstall["npm install"]
        end
        
        subgraph Startup["Application Startup"]
            ServerRun["sesame.py run"] --> ClientRun["npm run dev"]
            ClientRun --> Access["Access application in browser"]
        end
        
        ServerSetup --> ClientSetup
        ClientSetup --> Startup
    end
```

Sources: [README.md:18-72](), [server/sesame.py:183-407]()

## Server Setup

The server component requires Python and several initialization steps:

1. **Create Python virtual environment**:
   ```bash
   cd server
   python3.12 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Initialize the server configuration**:
   ```bash
   python sesame.py init
   ```
   
   This command will:
   - Prompt for Gemini API key (required)
   - Ask if you want to enable WebRTC features with Daily API key (optional)
   - Create a `.env` file with these configurations
   - Optionally test and initialize the SQLite database

3. **Verify database setup** (if not done during initialization):
   ```bash
   python sesame.py test_db
   ```

Sources: [README.md:24-39](), [server/sesame.py:183-259](), [server/sesame.py:264-311]()

## Server Components Initialization Flow

The following diagram shows how the server components are initialized during setup:

```mermaid
graph TD
    subgraph "Sesame CLI Tool"
        init["init() function"] -->|"Configure API keys"| env_update["handle_env_updates()"]
        init -->|"Optional"| test_db["test_db() function"]
        test_db -->|"Initialize schema"| db_init["default_session_factory.initialize_schema()"]
        run["run() function"] -->|"Start FastAPI"| uvicorn["uvicorn webapp.main:app"]
    end
    
    subgraph "Configuration Files"
        env[".env file"] 
        db["sesame.db (SQLite)"]
    end
    
    env_update --> env
    db_init --> db
    env --> uvicorn
    db --> uvicorn
```

Sources: [server/sesame.py:183-259](), [server/sesame.py:264-311](), [server/sesame.py:319-363]()

## Client Setup

The client application needs to be configured to connect to your server instance.

### Option 1: Using the Sesame CLI (Recommended)

From the server directory with your virtual environment activated:
```bash
python sesame.py init-client
```

This command will:
- Locate the client directory (default: `../client`)
- Create a `.env.local` file with the correct server URL
- Configure the client to connect to your server

### Option 2: Manual Configuration

1. Create the `.env.local` file:
   ```bash
   cd client
   cp env.example .env.local
   ```

2. Edit `.env.local` to set the server URL:
   ```
   VITE_SERVER_URL=http://127.0.0.1:7860/api
   ```
   
   Note: Ensure the port matches your server (default: 7860)

Sources: [README.md:42-61](), [server/sesame.py:366-407]()

## Running the Application

### Start the Server

```bash
cd server
source venv/bin/activate  # If not already activated
python sesame.py run
```

The server will start on port 7860 by default. Look for the log message:
```
Uvicorn running on http://127.0.0.1:7860 (Press CTRL+C to quit)
```

### Start the Client

In a new terminal window:
```bash
cd client
npm install  # Only needed first time
npm run dev
```

Visit the URL displayed in the terminal (typically http://localhost:5173) to access the application.

Sources: [README.md:63-73](), [server/sesame.py:319-363]()

## Application Components and Communication Flow

This diagram shows how client and server components interact:

```mermaid
graph TD
    subgraph "Client Components"
        RTVIClient["RTVIClient (ClientPage.tsx)"]
        ChatControls["ChatControls.tsx"]
        ChatMessages["ChatMessages.tsx"]
        LiveMessages["LiveMessages.tsx"]
    end
    
    subgraph "Server Endpoints"
        API["bots.py API Endpoints"]
        ActionEP["/action endpoint"]
        ConnectEP["/connect endpoint"]
    end
    
    subgraph "Server Pipelines"
        HTTPPipeline["HTTP Pipeline (bot_pipeline.py)"]
        WebRTCPipeline["WebRTC Pipeline (bot_pipeline.py)"]
        PersistentContext["persistent_context.py"]
        DB["sesame.db (SQLite)"]
    end
    
    ChatControls -->|"client.action()"| ActionEP
    ChatControls -->|"client.connect()"| ConnectEP
    ActionEP --> HTTPPipeline
    ConnectEP --> WebRTCPipeline
    HTTPPipeline --> PersistentContext
    WebRTCPipeline --> PersistentContext
    PersistentContext --> DB
    HTTPPipeline -->|"RTVI events"| RTVIClient
    WebRTCPipeline -->|"RTVI events"| RTVIClient
    RTVIClient --> ChatMessages
    RTVIClient --> LiveMessages
```

Sources: [README.md:87-117](), [README.md:118-166]()

## Communication Modes

The application supports three communication modes:

```mermaid
graph LR
    User(["User"]) --> Modes
    
    subgraph "Communication Modes"
        HTTPMode["HTTP Text & Image Mode<br>(bots/http/bot_pipeline.py)"]
        WSMode["WebSocket Voice Mode<br>(Ephemeral)"]
        WebRTCMode["WebRTC Mode<br>(bots/webrtc/bot_pipeline.py)"]
    end
    
    subgraph "API Endpoints"
        ActionEP["/api/bot/action"]
        ConnectEP["/api/bot/connect"]
    end
    
    HTTPMode --> ActionEP
    WSMode --> ConnectEP
    WebRTCMode --> ConnectEP
    
    ActionEP --> Gemini["Gemini Multimodal Live API"]
    ConnectEP --> Gemini
    ConnectEP --> Daily["Daily WebRTC API"]
```

Sources: [README.md:7-12](), [README.md:91-102]()

## Verification and Troubleshooting

After setup, verify:

1. Server starts without errors
2. Client connects to server successfully
3. You can send and receive messages in text mode
4. If configured, you can use voice mode (requires Daily API key)

### Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Server won't start | Python version mismatch | Ensure Python 3.10-3.12 is used |
| API key errors | Missing or invalid keys | Run `python sesame.py init` again |
| Database errors | Permissions or corruption | Delete `sesame.db` and run `test_db` |
| Client connection failure | Server URL mismatch | Check port in `.env.local` |
| Voice mode unavailable | Missing Daily API key | Configure Daily API key |

## Next Steps

After successful setup:

- Explore the different conversation modes in the UI
- Read [HTTP Pipeline](#3.1) for details on text and image conversations
- See [WebRTC Pipeline](#3.2) for information about voice and video features
- Check [Client Components](#4.1) to understand the frontend architecture
- Refer to [Server Configuration](#5.1) for advanced configuration options

Sources: [README.md:74-86]()

---

