<!-- source: DeepWiki mcp.deepwiki.com · repo invoke-ai/InvokeAI · page 1 InvokeAI Overview · fetched 2026-11-19 -->

# InvokeAI Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/coordination.md](.agents/coordination.md)
- [.agents/evaluation.md](.agents/evaluation.md)
- [AGENTS.md](AGENTS.md)
- [docs/src/content/docs/configuration/Optimization/patchmatch.mdx](docs/src/content/docs/configuration/Optimization/patchmatch.mdx)
- [docs/src/content/docs/start-here/system-requirements.mdx](docs/src/content/docs/start-here/system-requirements.mdx)
- [invokeai/app/AGENTS.md](invokeai/app/AGENTS.md)
- [invokeai/frontend/webv2/AGENTS.md](invokeai/frontend/webv2/AGENTS.md)
- [invokeai/frontend/webv2/ARCHITECTURE.md](invokeai/frontend/webv2/ARCHITECTURE.md)
- [invokeai/frontend/webv2/VERIFICATION.md](invokeai/frontend/webv2/VERIFICATION.md)
- [invokeai/frontend/webv2/package.json](invokeai/frontend/webv2/package.json)
- [invokeai/frontend/webv2/performance/README.md](invokeai/frontend/webv2/performance/README.md)
- [invokeai/frontend/webv2/scripts/guidance-links.test.mjs](invokeai/frontend/webv2/scripts/guidance-links.test.mjs)
- [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts](invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts)
- [invokeai/version/invokeai_version.py](invokeai/version/invokeai_version.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

InvokeAI is a generative media platform designed for AI-assisted image, video, and creative content generation (`[pyproject.toml:5-7]()`). This document provides a high-level overview of the platform's core architectural pillars: the FastAPI backend service, the invocation graph execution engine, the model management system, and the `webv2` React workbench frontend (`[invokeai/frontend/webv2/ARCHITECTURE.md:1-9]()`). 

As a parent page, this guide outlines the major subsystems and their relationships. For deeper technical details, consult the child pages:
- **Installation & Setup**: Project configuration via `pyproject.toml`/`uv`, hardware requirements, and entrypoints (`[pyproject.toml:1-108]()`, `[docs/src/content/docs/start-here/system-requirements.mdx:1-24]`). See [Installation & Setup](#1.1).
- **System Architecture**: High-level map of backend services, API routers, and communication layers (`[invokeai/frontend/webv2/ARCHITECTURE.md:1-43]()`). See [System Architecture](#1.2).
- **Development Environment & Agent Conventions**: Developer workflows, dependency constraints, and repo-wide rules (`[invokeai/frontend/webv2/AGENTS.md:1-64]()`, `[invokeai/app/AGENTS.md:1-36]`). See [Development Environment & Agent Conventions](#1.3).

Sources: `[pyproject.toml:5-7]()`, `[invokeai/frontend/webv2/ARCHITECTURE.md:1-9]()`, `[docs/src/content/docs/start-here/system-requirements.mdx:1-24]()`

---

## Core Subsystems and Architecture Map

The InvokeAI platform bridges natural language creative interfaces with specialized Python generation pipelines and database-backed workflow orchestration.

### System Components to Code Entities

```mermaid
graph TB
    subgraph "Frontend Space (React 19)"
        UI["Workbench UI app/main.tsx"] --> Router["TanStack Router app/router.tsx"]
        Router --> Canvas["Canvas Engine workbench/canvas-engine/api.ts"]
        Router --> Queue["Queue Feature features/queue/"]
    end

    subgraph "Transport Layer"
        UI --> API["FastAPI Application app/api_app.py"]
        API --> SIO["Socket.IO Server platform/transport"]
    end

    subgraph "Backend & Execution Space"
        API --> Routers["API Routers invokeai/app/routers/"]
        Routers --> Invoker["Session Processor services/"]
        Invoker --> Graph["Graph Execution Engine BaseInvocation"]
        Graph --> Models["Model Manager ModelLoaderRegistry"]
    end

    subgraph "Persistence Layer"
        Models --> DB["SQLAlchemy Core Database services/shared/database/"]
        Invoker --> Storage["File System Storage"]
    end
```

**Sources:** `[invokeai/frontend/webv2/package.json:53-84]`, `[invokeai/frontend/webv2/ARCHITECTURE.md:5-17]`, `[invokeai/app/AGENTS.md:5-14]`

---

## Subsystem Summary

### 1. Frontend Workbench (`webv2`)
Built on React 19, Vite, and Chakra UI 3, the `webv2` frontend (`[invokeai/frontend/webv2/package.json:1-108]()`) implements a strict modular architecture divided into `app/`, `platform/`, `workbench/`, and `features/` (`[invokeai/frontend/webv2/ARCHITECTURE.md:3-9]()`). It communicates with the backend via REST endpoints and real-time Socket.IO streams (`[invokeai/frontend/webv2/ARCHITECTURE.md:25-26]()`).

Sources: `[invokeai/frontend/webv2/package.json:53-108]()`, `[invokeai/frontend/webv2/ARCHITECTURE.md:3-9]()`

### 2. FastAPI Backend & Invocation Engine
The Python backend uses FastAPI (`[pyproject.toml:96-96]()`) to expose REST APIs and manage asynchronous generation tasks. The invocation engine processes directed acyclic graphs (DAGs) built from subclasses of `BaseInvocation`, coordinating prompt encoding, diffusion pipelines, and image post-processing.

Sources: `[pyproject.toml:96-96]()`, `[invokeai/app/AGENTS.md:5-35]()`

### 3. Model Management
InvokeAI features a modular model manager responsible for automatic configuration discovery, format probing (`ModelOnDisk`), secure loading, and VRAM/RAM cache management (`ModelLoaderRegistry`). It supports various architectures including SD1/SDXL, FLUX, and modern quantized formats like GGUF and NVFP4.

Sources: `[docs/src/content/docs/start-here/system-requirements.mdx:27-43]()`

---

## Execution Flow Map

```mermaid
sequenceDiagram
    participant UI as "React Client app/main.tsx"
    participant API as "FastAPI app/api_app.py"
    participant Q as "Session Queue"
    participant Inv as "BaseInvocation Graph"
    participant MM as "ModelLoaderRegistry"

    UI->>API: "POST /api/v1/queue/enqueue"
    API->>Q: "Enqueue Session"
    Q->>Inv: "Execute Graph Nodes"
    Inv->>MM: "Load Weights (ModelCache)"
    MM-->>Inv: "Tensor Output"
    Inv-->>Q: "Generation Complete"
    Q-->>API: "Emit Socket.IO Event"
    API-->>UI: "Real-time State Update"
```

**Sources:** `[invokeai/frontend/webv2/ARCHITECTURE.md:25-39]`, `[invokeai/app/AGENTS.md:5-10]`

---

## Child Pages & Detailed Documentation

- **[Installation & Setup](#1.1)**: Review `pyproject.toml` dependencies, package configuration via `uv` (`[pyproject.toml:1-108]()`), and system requirements (`[docs/src/content/docs/start-here/system-requirements.mdx:1-24]()`).
- **[System Architecture](#1.2)**: Explore API routing layers, HTTP/Socket.IO communication rules, and runtime state management (`[invokeai/frontend/webv2/ARCHITECTURE.md:1-43]()`).
- **[Development Environment & Agent Conventions](#1.3)**: Understand repository guardrails, architecture check scripts (`[invokeai/frontend/webv2/package.json:10-15]()`), and agent operational guidelines (`[invokeai/frontend/webv2/AGENTS.md:1-64]()`, `[invokeai/app/AGENTS.md:1-35]()`).

---

