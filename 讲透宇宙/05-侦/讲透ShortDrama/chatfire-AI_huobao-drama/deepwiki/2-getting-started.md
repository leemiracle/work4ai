<!-- source: DeepWiki mcp.deepwiki.com · repo chatfire-AI/huobao-drama · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- CLAUDE.md
- Dockerfile
- backend/.gitignore
- backend/src/db/index.ts
- backend/src/routes/skills.ts
- configs/config.example.yaml
- data/.gitkeep
- docker-compose.yml

</details>



This page provides a high-level guide to installing, configuring, and running the Huobao Drama system for the first time. It covers system prerequisites, deployment options, and basic verification steps to ensure the system is operational.

For detailed installation procedures, see [Installation](#2.1). For comprehensive configuration reference, see [Configuration](#2.2).

---

## Prerequisites

The following software dependencies are required before deploying Huobao Drama:

| Dependency | Version | Purpose | Required For |
|------------|---------|---------|--------------|
| **FFmpeg** | 4.0+ | Video processing, merging, and composition | All deployments |
| **Node.js** | 20+ | Runtime for Hono (backend) and Nuxt (frontend) | All deployments |
| **npm** | 10+ | Package management | All deployments |
| **Docker** | 20.10+ | Container runtime (optional) | Docker deployment |
| **SQLite** | 3.x | Database engine (handled via `better-sqlite3`) | All deployments |

### FFmpeg Installation

FFmpeg is the **only mandatory external binary dependency** for video merging and composition functionality. The backend utilizes it for merging TTS audio, subtitles, and video frames.

**Verification command:**
```bash
ffmpeg -version
```

**Installation by platform:**
- macOS: `brew install ffmpeg`
- Ubuntu/Debian: `sudo apt update && sudo apt install ffmpeg`
- Windows: Download from [https://ffmpeg.org/download.html](https://ffmpeg.org/download.html)

Sources: [Dockerfile:27-29](), [CLAUDE.md:19-21]()

---

## Deployment Architecture Overview

The system is built on a TypeScript stack featuring a Hono backend and a Vue/Nuxt frontend. It supports two primary deployment modes:

### Deployment Mode Selection

```mermaid
graph TB
    subgraph "Deployment Mode Selection"
        DevMode["Development Mode<br/>(Separate Processes)"]
        DockerMode["Docker Deployment<br/>(Recommended for Prod)"]
    end
    
    subgraph "Development Mode Details"
        DevFrontend["Frontend Dev Server<br/>vite dev :3013<br/>frontend/"]
        DevBackend["Backend Process<br/>tsx watch :5679<br/>backend/src/index.ts"]
        DevProxy["API Proxy<br/>/api → :5679"]
        
        DevFrontend -->|"proxies"| DevProxy
        DevProxy --> DevBackend
    end
    
    subgraph "Docker Mode Details"
        DockerImage["Multi-stage Build<br/>Dockerfile"]
        DockerContainer["Container Runtime<br/>huobao-drama:5679"]
        DockerVolume["Bind Mount<br/>./data:/app/data"]
        
        DockerImage --> DockerContainer
        DockerContainer --> DockerVolume
    end
    
    DevMode --> DevFrontend
    DockerMode --> DockerImage
```

**Mode Selection Criteria:**

| Aspect | Development Mode | Docker Mode |
|--------|-----------------|-------------|
| **Use Case** | Active development, hot reload | Production, quick evaluation |
| **Setup Time** | 5-10 minutes | 2 minutes |
| **Dependencies** | Node.js, FFmpeg | Docker only |
| **Port Usage** | :3013 (frontend), :5679 (backend) | :5679 (unified) |

Sources: [Dockerfile:1-58](), [docker-compose.yml:1-13](), [CLAUDE.md:19-26]()

---

## Quick Start Workflow

### System Bootstrap and Initialization Sequence

```mermaid
stateDiagram-v2
    [*] --> ChooseDeployment: "User decides deployment mode"
    
    ChooseDeployment --> DockerSetup: "Docker (Recommended)"
    ChooseDeployment --> DevSetup: "Development"
    
    state DockerSetup {
        [*] --> BuildImage: "docker compose build"
        BuildImage --> DockerRun: "docker compose up -d"
        DockerRun --> DockerBootstrap
    }
    
    state DevSetup {
        [*] --> CloneRepo: "git clone"
        CloneRepo --> InstallDeps: "npm install (root, frontend, backend)"
        InstallDeps --> DevConfig: "cp configs/config.example.yaml configs/config.yaml"
        DevConfig --> DevBackendStart: "cd backend && npm run dev"
        DevBackendStart --> DevFrontendStart: "cd frontend && npm run dev"
        DevFrontendStart --> DevBootstrap
    }
    
    DockerBootstrap --> DatabaseInit: "better-sqlite3 init"
    DevBootstrap --> DatabaseInit
    
    DatabaseInit --> CreateTables: "Executes DDL for dramas, episodes, storyboards, etc."
    CreateTables --> ServerReady: "Hono listening on :5679"
    
    ServerReady --> WebUIAccess: "Access http://localhost:5679 (Docker) or :3013 (Dev)"
    WebUIAccess --> ConfigureAI: "Settings -> AI Config"
    ConfigureAI --> [*]: "System ready"
```

### Minimal Docker Quickstart

The fastest way to run Huobao Drama:

```bash
# 1. Clone the repository
git clone https://github.com/chatfire-AI/huobao-drama.git
cd huobao-drama

# 2. Prepare config (optional, Dockerfile copies example by default)
cp configs/config.example.yaml configs/config.yaml

# 3. Start with Docker Compose
docker compose up -d

# 4. Verify logs
docker compose logs -f
```

Access the web interface at `http://localhost:5679`.

Sources: [docker-compose.yml:1-13](), [Dockerfile:48-58](), [backend/src/index.ts:1-20]()

---

## Configuration Initialization

### Default Configuration Loading

The system initializes by reading a YAML configuration file and setting up the SQLite database environment.

```mermaid
graph TB
    subgraph "Configuration & Storage"
        ConfigFile["configs/config.yaml"]
        DBFile["data/huobao_drama.db"]
        StaticDir["data/static/"]
        SkillsDir["skills/"]
    end
    
    subgraph "Backend Entity Mapping"
        ConfigLoader["Config Parser<br/>backend/src/index.ts"]
        DBInstance["SQLite Instance<br/>backend/src/db/index.ts"]
        SkillLoader["Skill Registry<br/>backend/src/routes/skills.ts"]
    end
    
    ConfigFile --> ConfigLoader
    DBFile --> DBInstance
    SkillsDir --> SkillLoader
    
    ConfigLoader --> Server["Hono Server"]
    DBInstance --> Schema["Tables: dramas, episodes, storyboards"]
```

### First-Time Configuration Steps

1. **Copy configuration template:**
   ```bash
   cp configs/config.example.yaml configs/config.yaml
   ```

2. **Edit critical settings** in `configs/config.yaml`:
   - `server.port`: Default is `5678` (Docker uses `5679`) [configs/config.example.yaml:8]()
   - `database.path`: Path to SQLite file [configs/config.example.yaml:17]()
   - `storage.local_path`: Where images/videos are saved [configs/config.example.yaml:23]()
   - `ai.default_*_provider`: Initial AI provider selections [configs/config.example.yaml:27-29]()

3. **Database auto-initialization**: On startup, `backend/src/db/index.ts` automatically creates the data directory and executes DDL statements to create core tables like `dramas`, `episodes`, `characters`, `scenes`, and `storyboards` [backend/src/db/index.ts:9-199]().

Sources: [configs/config.example.yaml:1-30](), [backend/src/db/index.ts:9-15]()

---

## Verification and Health Checks

### System Health Verification

**1. Backend API Availability:**
```bash
curl http://localhost:5679/api/v1/skills
```
Expected: `200 OK` with a JSON list of available AI skills from the `skills/` directory [backend/src/routes/skills.ts:11-38]().

**2. Frontend UI Access:**
- Open browser: `http://localhost:5679` (Docker) or `http://localhost:3013` (Dev)
- Header should show the application name and navigation links.

**3. Database Verification:**
Check if the SQLite file was created: `ls -l data/huobao_drama.db`.

### Common Startup Issues

| Issue | Symptom | Resolution |
|-------|---------|------------|
| **Port conflict** | `EADDRINUSE` | Change `server.port` in `config.yaml` or `PORT` env var [Dockerfile:53]() |
| **FFmpeg missing** | Video generation tasks fail | Ensure `ffmpeg` is in system PATH [Dockerfile:27]() |
| **DB Locked** | `database is locked` | Ensure only one process is accessing the SQLite file (WAL mode is enabled by default) [backend/src/db/index.ts:14]() |

Sources: [backend/src/db/index.ts:14-15](), [Dockerfile:53-55]()

---

## Initial AI Provider Setup

The system requires external AI providers for text, image, and video generation. These are configured in the `ai_service_configs` table.

1. **Access Settings**: Navigate to the AI Configuration section in the UI.
2. **Add Provider**: Input your API Key and Base URL for providers like OpenAI, DeepSeek, or Doubao.
3. **Set Defaults**: The system uses `is_default` and `priority` columns in the `ai_service_configs` table to select which provider to use for specific tasks [backend/src/db/index.ts:159-175]().

For details on provider configuration, see [Configuration](#2.2).

Sources: [backend/src/db/index.ts:159-175](), [configs/config.example.yaml:26-30]()

---

## Next Steps

1. **Install the System**: Follow the detailed guide in [Installation](#2.1).
2. **Configure AI Providers**: Set up your API keys in [Configuration](#2.2).
3. **Start Production**: Learn the workflow in [Drama Production Workflow](#4).

---

