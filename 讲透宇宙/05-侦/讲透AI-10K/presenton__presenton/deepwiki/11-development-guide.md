<!-- source: DeepWiki mcp.deepwiki.com · repo presenton/presenton · page 11 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This guide provides a comprehensive overview for developers contributing to Presenton. It covers system architecture from a development perspective, explains the distinction between development and production modes, identifies key extension points where functionality can be added, and documents common architectural patterns used throughout the codebase.

For specific development topics, see:
- **Development Environment**: Setup instructions for local development with Docker, hot reloading, and debugging. For details, see [Development Environment](#11.1).
- **Frontend Development**: Guide to Next.js development, component creation, Redux usage, and styling. For details, see [Frontend Development](#11.2).
- **Backend Development**: Guide to FastAPI development, adding endpoints, services, and database models. For details, see [Backend Development](#11.3).
- **Adding LLM Providers**: Step-by-step guide for integrating new LLM providers. For details, see [Adding LLM Providers](#11.4).
- **Adding Image Providers**: Step-by-step guide for integrating new image generation providers. For details, see [Adding Image Providers](#11.5).
- **Creating Custom Layouts**: Tutorial for creating custom slide layouts with HTML, Tailwind, and Zod schemas. For details, see [Creating Custom Layouts](#11.6).
- **Testing & Debugging**: Guide to testing strategies, debugging tools, and common issues. For details, see [Testing & Debugging](#11.7).

---

## Development Architecture Overview

Presenton uses a containerized architecture with distinct development and production modes. The system orchestrates multiple services within a single Docker container, enabling a microservices-like architecture without container sprawl. For local Electron development, the system uses `uv` for Python management and `npm` for Node.js [CONTRIBUTING.md:65-71]().

### Container Entry Points and Orchestration

### Diagram: System Orchestration Logic
This diagram bridges the high-level "Orchestration" concept to the specific `start.js` logic and process spawning.

```mermaid
graph TB
    subgraph "Docker Container Entry"
        DOCKERFILE["Dockerfile<br/>(Production)"]
        DOCKERFILE_DEV["Dockerfile.dev<br/>(Development)"]
    end
    
    subgraph "Orchestration Layer [start.js]"
        START["start.js<br/>Multi-server orchestrator"]
        DEV_FLAG["isDev = args.includes('--dev')"]
        USER_CONFIG_LOGIC["setupUserConfigFromEnv()"]
    end
    
    subgraph "Spawned Processes [child_process.spawn]"
        FASTAPI["FastAPI Server<br/>python server.py<br/>--port 8000"]
        NEXTJS["Next.js Server<br/>npm run dev/start<br/>-p 3000"]
        OLLAMA["Ollama Server<br/>ollama serve"]
        MCP["MCP Server<br/>python mcp_server.py<br/>--port 8001"]
        NGINX["Nginx Service<br/>service nginx start"]
    end
    
    DOCKERFILE -->|"CMD node start.js"| START
    DOCKERFILE_DEV -->|"CMD node start.js --dev"| START
    
    START --> DEV_FLAG
    DEV_FLAG -->|"true"| SETUP_MODULES["setupNodeModules()<br/>npm install"]
    SETUP_MODULES --> SPAWN
    DEV_FLAG -->|"false"| SPAWN["startServers()"]
    
    START --> USER_CONFIG_LOGIC
    USER_CONFIG_LOGIC -->|"Writes to"| CONFIG_FILE["userConfig.json"]
    
    SPAWN --> FASTAPI
    SPAWN --> NEXTJS
    SPAWN --> OLLAMA
    SPAWN --> MCP
    SPAWN --> NGINX
```
**Sources:** `README.md` [123-190](), `servers/nextjs/app/api/telemetry-status/route.ts` [5-9]()

---

## Development vs Production Modes

### Key Differences

| Aspect | Development | Production |
|--------|-------------|------------|
| **Next.js Build** | Runtime compilation | Pre-built static assets |
| **FastAPI Reload** | Hot-reload enabled | Static worker processes |
| **Volume Mounting** | Codebase mounted for live edits | Code bundled into image |
| **Telemetry** | Configurable via `DISABLE_ANONYMOUS_TRACKING` | Enabled by default |
| **Electron Setup** | `npm run setup:env` [CONTRIBUTING.md:78]() | Packaged executable |

**Telemetry and Tracking**:
Presenton includes an anonymous telemetry system using Mixpanel [servers/nextjs/utils/mixpanel.ts:7-54](). During development, this can be disabled by setting the `DISABLE_ANONYMOUS_TRACKING` environment variable to `true` [servers/nextjs/app/api/telemetry-status/route.ts:6-8]().

---

## Key Extension Points

### Extension Point Map
This diagram associates system extension points with the specific code entities and files that define them.

```mermaid
graph TB
    subgraph "Frontend State [servers/nextjs/utils/mixpanel.ts]"
        MIXPANEL["MixpanelEvent Enum"]
        TRACK_FUNC["trackEvent()"]
    end
    
    subgraph "Telemetry API [servers/nextjs/app/api/telemetry-status/route.ts]"
        GET_STATUS["GET /api/telemetry-status"]
        ENV_CHECK["process.env.DISABLE_ANONYMOUS_TRACKING"]
    end

    MIXPANEL -.->|"Add new UI interaction"| NEW_EVENT["New Event Type"]
    GET_STATUS -.->|"Configure tracking"| CONFIG["User Config"]
```
**Sources:** `servers/nextjs/utils/mixpanel.ts` [7-54](), `servers/nextjs/app/api/telemetry-status/route.ts` [5-9]()

### LLM and Image Provider Extension
New providers can be added to the backend. The system currently supports providers like OpenAI, Anthropic, Google, and Ollama [test-all.yml:48](). Image generation supports DALL-E 3, Gemini Flash, Pexels, and Pixabay [README.md:100](). For details, see [Adding LLM Providers](#11.4) and [Adding Image Providers](#11.5).

### Layout System Extension
Custom layouts are defined using HTML and Tailwind CSS [README.md:91](). For details, see [Creating Custom Layouts](#11.6).

---

## Testing & Quality Assurance

Presenton uses a multi-layered testing strategy automated via GitHub Actions [test-all.yml:1-103]().

### Local Testing Commands
| Component | Command | Purpose |
|-----------|---------|---------|
| **All** | `./test-local.sh` [README.md:16]() | Runs comprehensive local suite |
| **FastAPI** | `pytest tests/ -v` [README.md:35]() | Backend unit/integration tests |
| **Next.js** | `npm run lint` [README.md:42]() | Frontend code quality check |
| **Next.js** | `npx cypress run --component` [test-all.yml:99]() | Component-level UI testing |
| **Docker** | `docker build -f Dockerfile .` [README.md:48]() | Verifies production build |

### CI/CD Pipeline
The `test-all.yml` workflow ensures that every push to `main` passes:
1. **Python Environment**: Installs dependencies including `libreoffice`, `chromium`, and `imagemagick` for export/rendering [test-all.yml:31-37]().
2. **FastAPI Binary**: Verifies the backend can be compiled using `pyinstaller` [test-all.yml:63]().
3. **Next.js Build**: Ensures the frontend builds correctly with environment variables [test-all.yml:87-91]().

**Sources:** `.github/workflows/README.md` [3-51](), `.github/workflows/test-all.yml` [11-103]()

---

## Environment Variables Reference

| Variable | Purpose | Default / Example |
|----------|---------|---------|
| `DISABLE_ANONYMOUS_TRACKING` | Disables Mixpanel telemetry if set to `true` | `false` [servers/nextjs/app/api/telemetry-status/route.ts:6]() |
| `DATABASE_URL` | Database connection string | `sqlite+aiosqlite:///./test.db` [test-all.yml:56]() |
| `APP_DATA_DIRECTORY` | Storage for application data | `/tmp/app_data` [test-all.yml:53]() |
| `PUPPETEER_EXECUTABLE_PATH`| Path to browser for PDF/PPTX export | `/usr/bin/chromium` [test-all.yml:55]() |

**Sources:** `servers/nextjs/app/api/telemetry-status/route.ts` [6-8](), `.github/workflows/test-all.yml` [51-59]()

---

