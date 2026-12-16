<!-- source: DeepWiki mcp.deepwiki.com · repo AsyncFuncAI/deepwiki-open · page 1 DeepWiki-Open Overview · fetched 2026-11-19 -->

# DeepWiki-Open Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.kr.md](README.kr.md)
- [README.md](README.md)
- [README.vi.md](README.vi.md)
- [README.zh.md](README.zh.md)
- [api/README.md](api/README.md)
- [api/main.py](api/main.py)
- [docker-compose.yml](docker-compose.yml)

</details>



DeepWiki-Open is an automated documentation engine that transforms software repositories into interactive, structured wikis [README.md:5-10](). By leveraging Retrieval-Augmented Generation (RAG) and Large Language Models (LLMs), it analyzes codebases to generate comprehensive explanations, visual architecture diagrams, and a searchable knowledge base [README.md:5-11]().

This page serves as a high-level introduction to DeepWiki-Open, its architecture, key components, and how the frontend and backend interact. 

For detailed setup, deployment, and operational procedures, refer to the child sections:
- [Getting Started](#1.1) — Step-by-step setup for local development, Docker deployment, and local models.
- [Docker & CI/CD Deployment](#1.2) — Multi-stage builds, `docker-compose.yml` orchestration, and GitHub Actions.
- [Kubernetes Helm Chart](#1.3) — Helm chart deployments, values configuration, and Kubernetes manifests.

---

## System Capabilities

The platform supports a wide range of repository sources and AI providers to ensure flexibility across different development environments:

| Feature | Supported Providers / Platforms |
|:---|:---|
| **Repository Sources** | GitHub, GitLab, Bitbucket (Public & Private), and Local Paths [README.md:5-5]() |
| **LLM Providers** | Google Gemini, OpenAI, OpenRouter, Azure OpenAI, Ollama, Bedrock, DashScope, LiteLLM [api/README.md:62-67]() |
| **Output Formats** | Interactive Wiki, Mermaid Diagrams, Deep Research, Codemaps, Workshops, Slides [README.md:7-11]() |
| **Internationalization** | Support for 10 languages including English, Chinese, Japanese, and Russian [README.md:18]() |

Sources: [README.md:5-18](), [api/README.md:62-67]()

---

## High-Level Architecture

DeepWiki-Open uses a decoupled architecture consisting of a Next.js frontend (port `3000`) and a FastAPI backend (port `8001`) [api/main.py:50-54](), [docker-compose.yml:6-8](). The frontend manages user interactions and repository visualization, while the backend handles the heavy lifting of cloning, indexing, and documentation generation.

### Request Lifecycle & Data Flow

The following diagram bridges natural language subsystem descriptions to actual backend modules (`api/main.py`, `api/routers/`) and frontend components.

Title: "System Data Flow"
```mermaid
graph TD
    subgraph FrontendSpace["Frontend Space"]
        HomeSrc["src/app/page.tsx"] --> WikiUtil["utils/wikiTask.ts"]
        RepoPage["src/app/[owner]/[repo]/page.tsx"] --> WikiUtil
        AskComp["src/components/Ask.tsx"] --> WSClient["utils/websocketClient.ts"]
    end

    subgraph FastAPIBackendSpace["FastAPI Backend Space"]
        MainPy["api/main.py"] --> Routers["api/routers/"]
        Routers --> WikiRouter["api/routers/wiki.py"]
        Routers --> ChatRouter["api/routers/chat.py"]
        Routers --> CodemapRouter["api/routers/codemap.py"]
        
        WikiRouter --> WikiServices["api/services/research.py"]
        ChatRouter --> ResearchServices["api/services/research.py"]
        
        WikiServices --> LocalRepo["Local Repository Storage"]
        WikiServices --> VectorDB["LocalDB FAISS"]
    end

    subgraph ExternalServices["External Services"]
        LLMClients["api/clients/"]
        EmbedProviders["Embedding Providers"]
        GitHosting["GitHub/GitLab/Bitbucket"]
    end

    WikiUtil -- "POST /wiki/tasks" --> MainPy
    LocalRepo --> ResearchServices
    ResearchServices --> VectorDB
    ResearchServices --> LLMClients
    WikiServices --> EmbedProviders
    GitHosting --> WikiServices
```
Sources: [api/main.py:50-73](), [docker-compose.yml:1-29]()

---

## Key Components

### 1. Task-Based Wiki Generation
The system uses a task-based generation model. Users submit a wiki generation task which the backend processes asynchronously. Progress is tracked via a Server-Sent Events (SSE) stream, allowing the UI to display real-time updates on page generation and indexing. The backend manages these via the `api/routers/wiki.py` module [api/main.py:68](). The frontend component `RepoWikiPage` [src/app/[owner]/[repo]/page.tsx:101-101]() handles the submission and subscription to these tasks [src/app/[owner]/[repo]/page.tsx:149-171]().

Sources: [api/main.py:68](), [src/app/[owner]/[repo]/page.tsx:101-171]()

### 2. RAG & Chat Engine
The core intelligence resides in the Retrieval-Augmented Generation subsystem. The backend components retrieve relevant code snippets and construct context-rich prompts [README.md:7-11](). The system supports:
*   **Fast**: Quick and responsive answers using direct LLM calls.
*   **Deep Research**: Iterative agentic loop for thorough investigation.
*   **Codemap**: Structured explanations grounded in code citations using WebSocket connections.
The `Ask` component [src/components/Ask.tsx:110-110]() in the frontend manages the chat interface and different modes of interaction [src/components/Ask.tsx:35-41]().

Sources: [README.md:7-11](), [src/components/Ask.tsx:35-110]()

### 3. Frontend Visualization & i18n
The frontend features a robust UI for exploring codebases, including tree navigation and Mermaid for rendering architectural diagrams. The system implements a full internationalization system supporting dynamic locale switching across 10 languages [README.md:18](). The `Home` component [src/app/page.tsx:45-45]() and `RepoWikiPage` [src/app/[owner]/[repo]/page.tsx:101-101]() are key entry points for user interaction.

Title: "Code Entity Mapping: Frontend to Backend Interaction"
```mermaid
graph LR
    subgraph FrontendSpace["Frontend Space"]
        HomeTsx["src/app/page.tsx"]
        RepoWikiTsx["src/app/[owner]/[repo]/page.tsx"]
        AskTsx["src/components/Ask.tsx"]
    end

    subgraph FastAPISpace["FastAPI Space"]
        RouterSystem["api/routers/system.py"]
        RouterWiki["api/routers/wiki.py"]
        RouterChat["api/routers/chat.py"]
        RouterCodemap["api/routers/codemap.py"]
    end

    HomeTsx -- "GET /models/config" --> RouterSystem
    RepoWikiTsx -- "POST /wiki/tasks" --> RouterWiki
    RepoWikiTsx -- "GET /wiki/tasks/{id}/stream" --> RouterWiki
    AskTsx -- "WS /ws/chat" --> RouterChat
    AskTsx -- "WS /ws/codemap" --> RouterCodemap
```
Sources: [api/main.py:65-71](), [src/app/page.tsx:154-174](), [src/app/[owner]/[repo]/page.tsx:149-171](), [src/components/Ask.tsx:20-21]()

---

## Deployment & Setup

DeepWiki-Open is designed to be portable, supporting both manual installation and containerized deployment.

*   **Docker & Docker Compose**: The project includes a multi-stage build process and orchestrates services with persistence for repository and embedding data via volumes at `~/.adalflow` [docker-compose.yml:1-29]().
*   **Environment Configuration**: The system relies on a `.env` file for API keys, port settings, and model selections [docker-compose.yml:9-10](). The `api/README.md` provides detailed instructions on setting up environment variables for various LLM providers [api/README.md:23-105]().
*   **Modular Routers**: The API is structured into functional domains (`auth`, `chat`, `codemap`, `repo`, `system`, `wiki`) registered in the main application [api/main.py:65-71]().

For detailed setup, containerization, and orchestration instructions, see the child pages:
- [Getting Started](#1.1)
- [Docker & CI/CD Deployment](#1.2)
- [Kubernetes Helm Chart](#1.3)

Sources: [api/main.py:1-118](), [docker-compose.yml:1-29](), [api/README.md:23-105]()

---

