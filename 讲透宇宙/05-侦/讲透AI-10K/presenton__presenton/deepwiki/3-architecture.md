<!-- source: DeepWiki mcp.deepwiki.com · repo presenton/presenton · page 3 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)

</details>



This document provides a comprehensive overview of Presenton's system architecture, describing how major components interact to deliver AI-powered presentation generation. It covers the deployment structure, application layers, inter-component communication patterns, and key architectural decisions.

For detailed information about specific subsystems, see:
- [System Overview](#3.1) — High-level architecture showing Docker container, service layers, and external dependencies.
- [Docker Container Architecture](#3.2) — Explain the Docker setup, start.js orchestration, Nginx routing, and deployment modes.
- [Backend Services (FastAPI)](#3.3) — Document FastAPI service architecture, routers, middleware, and service layer.
- [Frontend Application (Next.js)](#3.4) — Explain Next.js application structure, component hierarchy, routing, and state management.
- [Database Architecture](#3.5) — Document SQLModel schemas, database tables, and ChromaDB integration.
- [Configuration Management System](#3.6) — Explain environment variables, user_config.json, and UserConfigEnvUpdateMiddleware.

---

## System Overview

Presenton is architected as a single Docker container running a multi-service stack. The system follows a three-tier pattern with clear separation between presentation (Next.js), application logic (FastAPI), and data (SQL + ChromaDB).

### System Component Relationship
```mermaid
graph TB
    subgraph Docker["Docker Container (Port 80)"]
        subgraph EntryLayer["Entry Layer"]
            Nginx["Nginx<br/>/etc/nginx/nginx.conf"]
        end
        
        subgraph ApplicationLayer["Application Layer"]
            NextJS["Next.js<br/>servers/nextjs/"]
            FastAPI["FastAPI<br/>servers/fastapi/"]
            MCP["MCP Server<br/>mcp_server.py"]
        end
        
        subgraph ServiceLayer["Service Layer"]
            LLMClient["LLMClient<br/>services/llm_client.py"]
            ImageGenService["ImageGenerationService<br/>services/image_generation_service.py"]
            DocLoader["DocumentsLoader<br/>services/documents_loader.py"]
            Mem0["Mem0OSSMemory<br/>services/mem0_oss_memory.py"]
        end
        
        subgraph DataLayer["Data Layer"]
            SQLModel["SQLModel<br/>SQLite/Postgres"]
            ChromaDB["ChromaDB<br/>Vector Store"]
            AppData["/app_data<br/>File Storage"]
        end
        
        StartJS["start.js<br/>Orchestrator"]
        Ollama["Ollama<br/>Local LLM"]
    end
    
    subgraph External["External Services"]
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
        Google["Google GenAI"]
        ImageProviders["Image Providers<br/>DALL-E/Pexels/ComfyUI"]
    end
    
    User["Client Browser"] --> Nginx
    
    Nginx -->|"/"| NextJS
    Nginx -->|"/api/v1/"| FastAPI
    Nginx -->|"/mcp/"| MCP
    
    NextJS -->|"REST API"| FastAPI
    
    FastAPI --> LLMClient
    FastAPI --> ImageGenService
    FastAPI --> DocLoader
    FastAPI --> Mem0
    
    FastAPI --> SQLModel
    FastAPI --> ChromaDB
    FastAPI --> AppData
    
    LLMClient -.->|"Provider Selection"| OpenAI
    LLMClient -.->|"Provider Selection"| Anthropic
    LLMClient -.->|"Provider Selection"| Google
    LLMClient --> Ollama
    
    ImageGenService -.-> ImageProviders
    
    StartJS -.->|"spawn()"| FastAPI
    StartJS -.->|"spawn()"| NextJS
    StartJS -.->|"spawn()"| Nginx
    StartJS -.->|"spawn()"| Ollama
    StartJS -.->|"spawn()"| MCP
```

**Sources:** [Dockerfile:72-131](), [docker-compose.yml:1-163](), [nginx.conf:1-100]()

---

## Component Layers

### Entry Layer: Nginx Reverse Proxy

Nginx acts as the primary entry point at port 80, routing traffic to internal services based on path prefixes. It handles proxying for the frontend, backend, and specialized MCP services.

| URL Pattern | Target Service | Port | Purpose |
|-------------|---------------|------|---------|
| `/api/v1/*` | FastAPI | 8000 | Core Backend API |
| `/mcp/*` | MCP Server | 8001 | Model Context Protocol API |
| `/app_data/*`| File System | N/A | Persistent user assets (images, exports) |
| `/*` | Next.js | 3000 | Frontend Application |

**Sources:** [nginx.conf:1-100](), [Dockerfile:130-131]()

### Application Layer: Frontend and Backend

#### FastAPI Backend
The FastAPI application serves as the core business logic layer. It manages the generation pipeline, document processing, and the memory layer.
- **Service Integration**: Orchestrates communication between LLM providers and internal data services.
- **Memory Layer**: Integrates with `mem0` for long-term memory and context management [docker-compose.yml:64-70]().
- **Document Extraction**: Utilizes `liteparse` and `tesseract-ocr` for processing user-uploaded documents [Dockerfile:79-106]().

#### Next.js Frontend
The Next.js application provides the interactive editor and dashboard.
- **Standalone Build**: The production image uses the Next.js standalone output for minimal footprint [Dockerfile:122-124]().
- **Environment**: Configured via `NEXT_PUBLIC_FAST_API` and `NEXT_PUBLIC_URL` [.github/workflows/test-all.yml:89-90]().

**Sources:** [Dockerfile:122-124](), [docker-compose.yml:1-163](), [.github/workflows/test-all.yml:89-90]()

### Service Layer: Business Logic Components

The backend orchestrates several specialized services to handle the presentation lifecycle.

| Service | Responsibility |
|---------|----------------|
| `LLMClient` | Unified interface for providers like OpenAI, Anthropic, Google, and Ollama [docker-compose.yml:17-46](). |
| `ImageGenerationService` | Strategy-based image generation including DALL-E 3, Pexels, and ComfyUI [docker-compose.yml:49-60](). |
| `DocumentsLoader` | Extraction of content using LiteParse and OCR [Dockerfile:79-106](). |
| `Mem0 Service` | Vector-based memory for context-aware generation [docker-compose.yml:61-70](). |

**Sources:** [docker-compose.yml:17-70](), [Dockerfile:79-106]()

### Data Layer: Persistence and Storage

Presenton manages data across three main categories, primarily residing in the `/app_data` volume.

| Storage Type | Location | Purpose |
|--------------|----------|---------|
| **SQL DB** | `/app_data/` | Stores presentation metadata, slide content, and chat history. |
| **Vector DB**| `/app_data/mem0` | Stores document embeddings and conversation context [docker-compose.yml:65](). |
| **File System**| `/app_data/` | Stores `user_config.json`, generated images, and exports [Dockerfile:109-110](). |

**Sources:** [docker-compose.yml:12-13](), [docker-compose.yml:65](), [Dockerfile:109-110]()

---

## Deployment Architecture

### Orchestration: start.js

The `start.js` script acts as the system supervisor within the Docker container.
1. **Service Spawning**: Launches FastAPI, Next.js, Nginx, and optionally Ollama [Dockerfile:131]().
2. **GPU Support**: The `production-gpu` profile enables NVIDIA driver reservations for local LLM acceleration [docker-compose.yml:80-91]().
3. **Local LLM**: If `START_OLLAMA` is true, the orchestrator manages the local Ollama instance [docker-compose.yml:43]().

**Sources:** [start.js:1-212](), [Dockerfile:131](), [docker-compose.yml:80-91]()

### Configuration Flow

The system uses a hybrid configuration model where environment variables are merged with a persistent JSON file.

```mermaid
graph LR
    Env["Environment Variables<br/>(Docker/Compose)"]
    JSON["user_config.json<br/>(/app_data/)"]
    FastAPI["FastAPI Context"]
    NextJS["Next.js Context"]

    Env -->|Initialization| JSON
    JSON -->|Dynamic Update| FastAPI
    Env -->|Build Time| NextJS
```

**Sources:** [docker-compose.yml:14-78](), [Dockerfile:80-90]()

---

## Development vs Production

Presenton supports two primary deployment modes:

- **Standard Production**: Optimized for resource efficiency using pre-built standalone components [Dockerfile:72-131]().
- **GPU Production**: Includes NVIDIA container toolkit reservations for high-performance local inference via Ollama [docker-compose.yml:80-91]().
- **CI/CD Testing**: Automated workflows validate both the FastAPI backend and Next.js frontend across Python 3.11 and Node 20 environments [.github/workflows/test-all.yml:1-104]().

**Sources:** [Dockerfile:1-131](), [docker-compose.yml:1-163](), [.github/workflows/test-all.yml:1-104]()

---

