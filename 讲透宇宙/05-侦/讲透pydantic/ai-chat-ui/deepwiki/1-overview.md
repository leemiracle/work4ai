<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/ai-chat-ui · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [agent/README.md](agent/README.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This page provides a high-level introduction to the Pydantic AI Chat UI repository, explaining its purpose, architecture, and key technologies. This overview serves as an entry point to understand the system before diving into specific implementation details.

For detailed setup instructions, see [Getting Started](#2). For architectural deep-dives, see [Frontend Architecture](#3.1) and [Backend Architecture](#3.2). For development workflows, see [Development Workflow](#6).

## What is Pydantic AI Chat UI

The `@pydantic/ai-chat-ui` package is a React-based chat interface designed to work with Pydantic AI's streaming chat API. It serves as the documentation assistant at [ai.pydantic.dev/web/](https://ai.pydantic.dev/web/), enabling users to query Pydantic AI documentation through a conversational interface.

The repository contains both:
- **Frontend**: A React/TypeScript application built with Vite, distributed as an npm package
- **Backend**: A Python application using Pydantic AI and Starlette, providing the AI agent and API endpoints

**Sources:** [README.md:1-5](), [package.json:1-13]()

## Repository Structure

The repository is organized into frontend source code at the root and backend code in the `agent/` directory:

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> SrcDir["src/<br/>(Frontend Source)"]
    Root --> AgentDir["agent/<br/>(Backend Source)"]
    Root --> ConfigFiles["Configuration Files"]
    Root --> DistDir["dist/<br/>(Build Output)"]
    
    SrcDir --> Components["components/<br/>(React Components)"]
    SrcDir --> AppTsx["App.tsx<br/>(Root Component)"]
    SrcDir --> MainTsx["main.tsx<br/>(Entry Point)"]
    SrcDir --> IndexCss["index.css<br/>(Tailwind Styles)"]
    
    Components --> ChatTsx["Chat.tsx"]
    Components --> AppSidebar["AppSidebar.tsx"]
    Components --> PromptInput["PromptInput.tsx"]
    Components --> UIComponents["ui/<br/>(Reusable Components)"]
    
    AgentDir --> ChatbotPkg["chatbot/<br/>(Python Package)"]
    ChatbotPkg --> ServerPy["server.py<br/>(Starlette App)"]
    ChatbotPkg --> AgentPy["agent.py<br/>(Documentation Agent)"]
    ChatbotPkg --> ToolsPy["tools.py<br/>(Search & Retrieval)"]
    
    ConfigFiles --> PackageJson["package.json<br/>(npm Package)"]
    ConfigFiles --> PyprojectToml["agent/pyproject.toml<br/>(Python Package)"]
    ConfigFiles --> ViteConfig["vite.config.ts<br/>(Build Config)"]
    ConfigFiles --> TsConfig["tsconfig.json<br/>(TypeScript Config)"]
```

**Sources:** [package.json:1-96](), [README.md:1-27](), [agent/README.md:1-26]()

## Technology Stack

The project leverages modern web and AI technologies across its frontend and backend components:

| Layer | Technology | Purpose | Key Package/Version |
|-------|------------|---------|---------------------|
| **Frontend Framework** | React | UI component library | `react@19.2.1` |
| **Frontend Build** | Vite | Development server and bundler | `vite@7.2.6` |
| **AI Integration** | Vercel AI SDK | Streaming chat interface | `@ai-sdk/react@2.0.106` |
| **UI Components** | Radix UI | Accessible primitives | Multiple `@radix-ui/*` packages |
| **Styling** | TailwindCSS | Utility-first CSS framework | `tailwindcss@4.1.17` |
| **State Management** | React Query | Server state and caching | `@tanstack/react-query@5.90.11` |
| **Backend Framework** | Starlette/FastAPI | ASGI web server | Python package in `agent/` |
| **AI Agent** | Pydantic AI | Agent orchestration | `pydantic-ai-slim` |
| **Vector DB** | LanceDB | Documentation search | Python package in `agent/` |
| **Observability** | Logfire | Monitoring and telemetry | Python package in `agent/` |
| **Package Management** | pnpm | Frontend dependencies | `pnpm@10.27.0` |
| **Package Management** | uv | Backend dependencies | Python tool |

**Sources:** [package.json:29-95](), [README.md:3-5]()

## Core Components and Data Flow

The system operates as a client-server architecture where the React frontend communicates with the Python backend through HTTP/WebSocket APIs:

```mermaid
graph LR
    subgraph "Browser"
        ChatTsx["Chat.tsx"]
        UseChat["useChat<br/>(AI SDK Hook)"]
        LocalStorage[("localStorage<br/>(Conversations)")]
    end
    
    subgraph "Vite Dev Server<br/>(Development)"
        ViteProxy["Proxy<br/>/api/* → :38001"]
    end
    
    subgraph "Python Backend<br/>(Port 38001)"
        ServerPy["server.py<br/>(Starlette)"]
        AgentToWeb["agent.to_web()<br/>(Web Interface)"]
        PydanticAgent["Agent<br/>(Documentation Q&A)"]
        AgentPy["agent.py<br/>(Tools)"]
        LanceDB[("LanceDB<br/>(Vector Store)")]
    end
    
    subgraph "External Services"
        LLMs["OpenAI/Anthropic/Gemini<br/>(LLM Providers)"]
    end
    
    ChatTsx --> UseChat
    UseChat -->|"POST /api/chat"| ViteProxy
    ViteProxy --> ServerPy
    
    ServerPy --> AgentToWeb
    AgentToWeb --> PydanticAgent
    PydanticAgent --> AgentPy
    AgentPy --> LanceDB
    
    PydanticAgent --> LLMs
    
    LLMs -.->|"Streaming Response"| PydanticAgent
    PydanticAgent -.->|"Stream"| ServerPy
    ServerPy -.->|"Stream"| ViteProxy
    ViteProxy -.->|"Stream"| UseChat
    UseChat -.-> ChatTsx
    
    ChatTsx <--> LocalStorage
```

**Key request flow:**
1. `Chat.tsx` captures user input and uses the `useChat` hook from AI SDK
2. In development, Vite proxies `/api/*` requests to the backend on port 38001
3. `server.py` receives requests via the Starlette app
4. `agent.to_web()` exposes the Pydantic AI agent as web endpoints
5. The agent uses tools from `agent.py` to query LanceDB for documentation
6. The agent streams responses from LLM providers back through the chain
7. `Chat.tsx` updates the UI in real-time and persists to `localStorage`

**Sources:** [package.json:21-22](), [README.md:5](), [agent/README.md:7-13]()

## Development and Deployment Model

The project supports both development and production workflows:

```mermaid
graph TB
    subgraph "Development"
        DevFrontend["pnpm run dev<br/>(Vite :5173)"]
        DevBackend["pnpm run dev:server<br/>(Uvicorn :38001)"]
        
        DevFrontend -->|"Proxy /api"| DevBackend
    end
    
    subgraph "Build"
        BuildCmd["pnpm run build"]
        TscBuild["tsc -b<br/>(Type Check)"]
        ViteBuild["vite build<br/>(Bundle)"]
        DistFolder["dist/<br/>(Static Assets)"]
        
        BuildCmd --> TscBuild
        BuildCmd --> ViteBuild
        ViteBuild --> DistFolder
    end
    
    subgraph "CI/CD"
        GHA["GitHub Actions<br/>(.github/workflows)"]
        SemanticRelease["semantic-release<br/>(Auto Versioning)"]
        NpmPublish["npm Registry<br/>(@pydantic/ai-chat-ui)"]
        
        GHA --> SemanticRelease
        SemanticRelease --> NpmPublish
    end
    
    subgraph "Production Usage"
        NpmPackage["npm install<br/>@pydantic/ai-chat-ui"]
        JsDelivrCDN["jsDelivr CDN<br/>(dist/ assets)"]
        ProdBackend["Python Backend<br/>(Serves frontend)"]
        
        NpmPublish --> NpmPackage
        NpmPublish --> JsDelivrCDN
        NpmPackage --> ProdBackend
    end
```

**Development mode:**
- Frontend runs on Vite dev server at port 5173 with hot module replacement
- Backend runs on Uvicorn at port 38001
- Vite proxies `/api/*` requests to the backend (configured via `BACKEND_PORT` environment variable)

**Production deployment:**
- Frontend is built to static assets in `dist/` directory
- Package is published to npm as `@pydantic/ai-chat-ui`
- Assets are available via jsDelivr CDN
- Backend serves the pre-built frontend or consumers use the npm package directly

**Sources:** [package.json:15-24](), [package.json:26-28](), [agent/README.md:7-26]()

## Key Features

The chat interface provides several capabilities for interacting with Pydantic AI documentation:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Streaming Responses** | Real-time message display as LLM generates text | `useChat` hook with streaming API |
| **Reasoning Display** | Shows AI's thought process before final answer | Custom `Reasoning` component |
| **Tool Visualization** | Collapsible display of tool inputs/outputs | `ToolVisualization` component |
| **Conversation Persistence** | Saves chat history across sessions | `localStorage` with throttled writes |
| **Model Selection** | Switch between Claude, GPT, and Gemini | Dynamic model configuration |
| **Tool Selection** | Enable/disable web search, code execution, image generation | Configuration endpoint `/api/configure` |
| **Theme Support** | Dark/light mode toggle | `next-themes` library |
| **Mobile Responsive** | Sidebar collapses on mobile devices | Radix UI responsive primitives |

**Sources:** [README.md:7-14](), [package.json:30-62]()

## Environment Configuration

Both frontend and backend require environment variables for operation:

**Backend requirements:**
- `OPENAI_API_KEY`: OpenAI API access
- `ANTHROPIC_API_KEY`: Anthropic Claude API access  
- `GEMINI_API_KEY`: Google Gemini API access

**Development configuration:**
- `BACKEND_PORT`: Backend port (default: 38001)

The backend must have all three API keys configured to enable model switching in the UI. The frontend proxies API requests to the backend port during development.

**Sources:** [package.json:21](), [agent/README.md:5]()

## Package Distribution

The repository is configured for dual distribution:

**npm package:**
- Name: `@pydantic/ai-chat-ui`
- Visibility: Public (`publishConfig.access: "public"`)
- Provenance: Enabled for supply chain security
- Contents: `dist/` directory with built frontend assets
- Repository: `git+https://github.com/pydantic/ai-chat-ui.git`

**Backend:**
- Not published as a standalone package
- Intended to be run from source in the `agent/` directory
- Uses `pyproject.toml` for dependency management

**Sources:** [package.json:2-12](), [package.json:26-28]()

---

