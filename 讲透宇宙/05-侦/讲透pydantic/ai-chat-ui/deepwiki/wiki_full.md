# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [agent/README.md](agent/README.md)
- [agent/chatbot/server.py](agent/chatbot/server.py)
- [agent/pyproject.toml](agent/pyproject.toml)
- [package.json](package.json)

</details>



This guide covers the initial setup and configuration required to run the Pydantic AI Chat UI application locally for development. It provides an overview of prerequisites, project structure, and the basic development workflow. For detailed step-by-step installation instructions, see [Installation](#2.1). For information on running and configuring the development servers, see [Running the Application](#2.2).

## Overview

The Pydantic AI Chat UI is a dual-component application consisting of:

1. **Frontend**: A React-based chat interface built with Vite, TypeScript, and TailwindCSS
2. **Backend**: A Python-based Pydantic AI agent server using Starlette and LanceDB

Both components must be running simultaneously during development, with the Vite dev server proxying API requests to the Python backend.

**Sources**: [README.md:1-26](), [agent/README.md:1-26]()

## Prerequisites

Before setting up the application, ensure you have the following installed and configured:

| Requirement | Version | Purpose |
|------------|---------|---------|
| Node.js | 18+ | Frontend development and build tooling |
| pnpm | 10.27.0 | Frontend package management |
| Python | 3.12+ | Backend agent server |
| uv | Latest | Python package management for backend |

### API Keys

The backend requires API keys for LLM providers. At least one of the following must be configured as environment variables:

- `OPENAI_API_KEY` - For GPT models
- `ANTHROPIC_API_KEY` - For Claude models  
- `GEMINI_API_KEY` - For Google Gemini models

These are used by the Pydantic AI agent to communicate with the respective LLM providers as configured in [agent/chatbot/server.py:16-21]().

**Sources**: [agent/README.md:5-5](), [agent/pyproject.toml:4-4](), [package.json:3-3]()

## Project Structure

The repository is organized into distinct frontend and backend directories:

```mermaid
graph TB
    Root["Repository Root"]
    
    Frontend["Frontend (TypeScript/React)"]
    FrontendFiles["package.json<br/>vite.config.ts<br/>tsconfig.json"]
    SrcDir["src/<br/>React components"]
    PublicDir["public/<br/>Static assets"]
    
    Backend["Backend (Python)"]
    AgentDir["agent/<br/>Python package"]
    PyProject["pyproject.toml<br/>uv.lock"]
    ChatbotPkg["chatbot/<br/>server.py<br/>agent.py"]
    DocsDB["docs_db/<br/>LanceDB vector store"]
    
    Config["Configuration Files"]
    Lefthook["lefthook.yml<br/>Git hooks"]
    CommitLint["commitlint.config.js<br/>Commit standards"]
    ESLint["eslint.config.js<br/>Code quality"]
    
    Dist["Build Output"]
    DistDir["dist/<br/>Production build"]
    NodeMods["node_modules/<br/>Frontend dependencies"]
    Venv["agent/.venv/<br/>Python virtual env"]
    
    Root --> Frontend
    Root --> Backend
    Root --> Config
    Root --> Dist
    
    Frontend --> FrontendFiles
    Frontend --> SrcDir
    Frontend --> PublicDir
    
    Backend --> AgentDir
    AgentDir --> PyProject
    AgentDir --> ChatbotPkg
    AgentDir --> DocsDB
    
    Config --> Lefthook
    Config --> CommitLint
    Config --> ESLint
    
    Dist --> DistDir
    Dist --> NodeMods
    Dist --> Venv
```

### Key Directories and Files

| Path | Description |
|------|-------------|
| `src/` | React frontend source code, components, and hooks |
| `agent/` | Python backend package containing the Pydantic AI agent |
| `agent/chatbot/` | Core backend modules: `server.py` and `agent.py` |
| `agent/docs_db/` | LanceDB vector database for documentation search |
| `dist/` | Vite build output (created by `pnpm run build`) |
| `node_modules/` | Frontend dependencies (created by `pnpm install`) |
| `agent/.venv/` | Python virtual environment (created by `uv sync`) |

**Sources**: [.gitignore:1-31](), [package.json:26-28](), [agent/pyproject.toml:1-27]()

## Development Workflow

The typical development workflow involves running both frontend and backend servers concurrently:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant PNPM as "pnpm"
    participant UV as "uv (Python)"
    participant ViteDev as "Vite Dev Server<br/>:5173"
    participant Uvicorn as "Uvicorn Server<br/>:38001"
    participant Browser as "Browser"
    
    Dev->>PNPM: "pnpm install"
    PNPM->>PNPM: Install dependencies to node_modules
    
    Dev->>UV: "cd agent && uv sync"
    UV->>UV: Create .venv and install dependencies
    
    Dev->>UV: "pnpm run dev:server"
    UV->>Uvicorn: Start server on port 38001
    Note over Uvicorn: Runs agent/chatbot/server.py:app
    
    Dev->>PNPM: "pnpm run dev"
    PNPM->>ViteDev: Start dev server on port 5173
    Note over ViteDev: Proxies /api/* to :38001
    
    Browser->>ViteDev: "http://localhost:5173"
    ViteDev->>Browser: Serve React UI
    
    Browser->>ViteDev: "POST /api/chat"
    ViteDev->>Uvicorn: Proxy to :38001/api/chat
    Uvicorn->>ViteDev: Stream response
    ViteDev->>Browser: Stream response
```

### npm Scripts

The [package.json:15-24]() file defines the following development scripts:

| Script | Command | Description |
|--------|---------|-------------|
| `dev` | `BACKEND_PORT=38001 vite` | Start Vite dev server with API proxy configuration |
| `dev:server` | `cd agent && uv run uvicorn chatbot.server:app --port 38001` | Start Python backend server on port 38001 |
| `typecheck` | `tsc --noEmit` | Run TypeScript type checking without emitting files |
| `lint` | `eslint` | Run ESLint code linting |
| `build` | `tsc -b && vite build` | Create production build in `dist/` |

The backend server runs the Starlette application defined at [agent/chatbot/server.py:16-28](), which uses `agent.to_web()` to expose the Pydantic AI agent as a web API.

**Sources**: [package.json:15-24](), [agent/chatbot/server.py:1-29]()

## Quick Start

For a rapid setup to start development:

1. **Clone the repository**
   ```bash
   git clone https://github.com/pydantic/ai-chat-ui.git
   cd ai-chat-ui
   ```

2. **Install frontend dependencies** (see [Installation](#2.1) for details)
   ```bash
   pnpm install
   ```

3. **Set up backend** (see [Installation](#2.1) for details)
   ```bash
   cd agent
   uv sync
   ```

4. **Configure API keys** (see [Running the Application](#2.2) for details)
   ```bash
   export OPENAI_API_KEY="your-key-here"
   export ANTHROPIC_API_KEY="your-key-here"
   export GEMINI_API_KEY="your-key-here"
   ```

5. **Start backend server** (see [Running the Application](#2.2) for details)
   ```bash
   pnpm run dev:server
   ```

6. **Start frontend dev server** (in a new terminal)
   ```bash
   pnpm run dev
   ```

7. **Open browser** to `http://localhost:5173`

The Vite dev server automatically proxies requests to `/api/*` to the backend server running on port 38001, as configured by the `BACKEND_PORT` environment variable in [package.json:21]().

**Sources**: [README.md:16-22](), [agent/README.md:7-16]()

## Environment Configuration

### Frontend Environment Variables

The frontend Vite server uses the following environment variable:

| Variable | Default | Description |
|----------|---------|-------------|
| `BACKEND_PORT` | 38001 | Port where Python backend is running for API proxy |

This is set inline in the `dev` script: [package.json:21]()

### Backend Environment Variables

The Python backend requires LLM provider API keys. These are read by the Pydantic AI agent when making requests to the respective services:

| Variable | Required | Used For |
|----------|----------|----------|
| `OPENAI_API_KEY` | Optional* | GPT model requests via `openai-responses:gpt-5` |
| `ANTHROPIC_API_KEY` | Optional* | Claude model requests via `anthropic:claude-sonnet-4-5` |
| `GEMINI_API_KEY` | Optional* | Gemini model requests via `google-gla:gemini-2.5-pro` |

*At least one API key is required to enable model selection in the UI.

The backend also supports Logfire configuration for observability. The server is configured with `send_to_logfire='if-token-present'` at [agent/chatbot/server.py:13](), meaning telemetry is only sent if Logfire credentials are configured.

**Sources**: [agent/chatbot/server.py:13-28](), [agent/README.md:5-5]()

## Development Tools

The repository includes several development tools that run automatically via Git hooks (configured by Lefthook):

```mermaid
graph LR
    GitCommit["git commit"]
    Lefthook["lefthook<br/>(Git hooks)"]
    
    PreCommit["Pre-commit Checks"]
    Prettier["prettier --write<br/>(Auto-format)"]
    ESLintFix["eslint --fix<br/>(Auto-fix issues)"]
    TypeCheck["tsc --noEmit<br/>(Type check)"]
    
    CommitMsg["Commit Message"]
    CommitLint["commitlint<br/>(Enforce conventions)"]
    
    GitCommit --> Lefthook
    Lefthook --> PreCommit
    Lefthook --> CommitMsg
    
    PreCommit --> Prettier
    PreCommit --> ESLintFix
    PreCommit --> TypeCheck
    
    CommitMsg --> CommitLint
```

Lefthook is installed automatically when running `pnpm install` via the `prepare` script defined in [package.json:16](). For more information on these tools, see [Code Quality Tools](#6.1) and [Git Hooks & Commit Standards](#6.2).

**Sources**: [package.json:16-20](), [package.json:64-94]()

## Next Steps

Now that you understand the project structure and workflow:

1. Follow the detailed [Installation](#2.1) guide to set up dependencies
2. Refer to [Running the Application](#2.2) for server startup and configuration
3. Explore the [Frontend Architecture](#3.1) to understand the React component structure
4. Review the [Backend Architecture](#3.2) to understand the Pydantic AI agent implementation

For information on the overall system architecture and how components interact, see [Architecture](#3).

**Sources**: [README.md:1-27](), [package.json:1-96]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [agent/chatbot/server.py](agent/chatbot/server.py)
- [agent/pyproject.toml](agent/pyproject.toml)
- [agent/uv.lock](agent/uv.lock)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page provides step-by-step instructions for installing all dependencies required to develop and run the Pydantic AI Chat UI application. The installation process covers both the frontend (React/TypeScript) and backend (Python) components.

For instructions on running the application after installation, see [Running the Application](#2.2). For detailed information about how dependencies are managed and updated, see [Dependency Management](#6.3).

---

## Overview

The Pydantic AI Chat UI uses a dual package management system:

- **Frontend**: Managed by `pnpm` (version 10.27.0)
- **Backend**: Managed by `uv` (Python package manager)

```mermaid
graph TB
    subgraph "Installation Process"
        Prerequisites["Prerequisites<br/>Node.js + pnpm<br/>Python 3.12+ + uv"]
        
        FrontendInstall["Frontend Installation<br/>pnpm install"]
        BackendInstall["Backend Installation<br/>uv sync"]
        
        Prerequisites --> FrontendInstall
        Prerequisites --> BackendInstall
        
        FrontendInstall --> NodeModules["node_modules/<br/>Frontend Dependencies"]
        BackendInstall --> Venv["agent/.venv/<br/>Python Virtual Environment"]
        
        NodeModules --> Lefthook["lefthook install<br/>Git Hooks Setup"]
    end
    
    style Prerequisites fill:#f9f9f9
    style FrontendInstall fill:#f9f9f9
    style BackendInstall fill:#f9f9f9
```

**Installation Dependency Flow**

Sources: [package.json:1-96](), [agent/pyproject.toml:1-27]()

---

## Prerequisites

Before installing dependencies, ensure you have the following tools installed on your system:

| Tool | Minimum Version | Purpose | Verification Command |
|------|----------------|---------|---------------------|
| **Node.js** | 18.x or higher | JavaScript runtime for frontend | `node --version` |
| **pnpm** | 10.27.0 | Frontend package manager | `pnpm --version` |
| **Python** | 3.12 or higher | Backend runtime | `python --version` |
| **uv** | Latest stable | Python package manager | `uv --version` |

### Installing Prerequisites

**pnpm Installation:**
```bash
npm install -g pnpm@10.27.0
```

**uv Installation:**
```bash
# On macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Sources: [package.json:3](), [agent/pyproject.toml:4]()

---

## Frontend Installation

The frontend installation process installs all TypeScript/React dependencies and sets up development tooling.

### Installation Steps

1. **Navigate to the repository root** (if not already there):
   ```bash
   cd ai-chat-ui
   ```

2. **Install dependencies using pnpm**:
   ```bash
   pnpm install
   ```

This command performs the following actions:

```mermaid
graph LR
    PnpmInstall["pnpm install"]
    
    ReadPackageJson["Read package.json<br/>Dependencies"]
    ReadLockfile["Read pnpm-lock.yaml<br/>Locked Versions"]
    
    InstallDeps["Install to node_modules/"]
    
    RunPrepare["Run prepare script<br/>lefthook install"]
    
    PnpmInstall --> ReadPackageJson
    PnpmInstall --> ReadLockfile
    ReadPackageJson --> InstallDeps
    ReadLockfile --> InstallDeps
    InstallDeps --> RunPrepare
    
    style PnpmInstall fill:#f9f9f9
```

**Frontend Installation Flow**

### What Gets Installed

The installation will create a `node_modules/` directory containing:

| Dependency Category | Key Packages | Purpose |
|-------------------|--------------|---------|
| **React Framework** | `react@19.2.1`, `react-dom@19.2.1` | UI framework |
| **AI Integration** | `@ai-sdk/react@2.0.106`, `ai@5.0.106` | Streaming chat functionality |
| **UI Components** | `@radix-ui/*`, `lucide-react@0.542.0` | Component primitives and icons |
| **Styling** | `tailwindcss@4.1.17`, `@tailwindcss/vite@4.1.17` | CSS framework |
| **State Management** | `@tanstack/react-query@5.90.11` | Data fetching and caching |
| **Build Tools** | `vite@7.2.6`, `typescript@5.8.3` | Development and build tooling |
| **Code Quality** | `eslint@9.39.1`, `prettier@3.7.4` | Linting and formatting |
| **Git Hooks** | `lefthook@1.11.0` | Pre-commit automation |
| **Release Tools** | `semantic-release@25.0.2` | Automated versioning |

### Post-Install Hook

After dependencies are installed, the `prepare` script automatically runs:

```bash
lefthook install
```

This sets up git hooks for code quality enforcement. The hook is defined in [package.json:16]().

Sources: [package.json:1-96](), [pnpm-lock.yaml:1-201]()

---

## Backend Installation

The backend installation creates a Python virtual environment and installs all required packages for the Pydantic AI agent and FastAPI server.

### Installation Steps

1. **Navigate to the agent directory**:
   ```bash
   cd agent
   ```

2. **Install dependencies using uv**:
   ```bash
   uv sync
   ```

The `uv sync` command reads [agent/pyproject.toml:1-27]() and [agent/uv.lock:1-162]() to install exact versions.

```mermaid
graph TB
    UvSync["uv sync"]
    
    ReadPyproject["Read pyproject.toml<br/>Dependencies & Metadata"]
    ReadUvLock["Read uv.lock<br/>Locked Versions"]
    
    CreateVenv["Create .venv/<br/>Virtual Environment"]
    
    InstallCore["Install Core Dependencies"]
    InstallAI["Install AI SDK Dependencies"]
    InstallWeb["Install Web Framework"]
    InstallTools["Install Development Tools"]
    
    UvSync --> ReadPyproject
    UvSync --> ReadUvLock
    ReadPyproject --> CreateVenv
    ReadUvLock --> CreateVenv
    
    CreateVenv --> InstallCore
    CreateVenv --> InstallAI
    CreateVenv --> InstallWeb
    CreateVenv --> InstallTools
    
    style UvSync fill:#f9f9f9
```

**Backend Installation Flow**

### What Gets Installed

The installation creates an `agent/.venv/` directory (excluded from git via [.gitignore:27]()) containing:

| Dependency Category | Key Packages | Purpose |
|-------------------|--------------|---------|
| **AI Framework** | `pydantic-ai-slim[anthropic,cli,google,openai]@1.14.0` | Core AI agent framework |
| **Web Framework** | `fastapi@0.117.1`, `starlette@0.48.0`, `uvicorn@0.37.0` | HTTP server and ASGI runtime |
| **LLM Providers** | `anthropic`, `google-genai`, `openai` (via pydantic-ai extras) | LLM API clients |
| **Vector Database** | `lancedb@0.25.0`, `sentence-transformers@5.1.1` | Document search and embeddings |
| **Document Processing** | `bs4@0.0.2`, `markdown2@2.5.4`, `langchain-text-splitters@0.3.11` | HTML/Markdown parsing and chunking |
| **Observability** | `logfire[fastapi,starlette]@4.9.0` | Monitoring and tracing |
| **Utilities** | `python-frontmatter@1.1.0`, `watchfiles@1.1.0` | YAML parsing, file watching |
| **Type Checking** | `pyright@1.1.405` | Static type analysis |

### Virtual Environment Location

The virtual environment is created at `agent/.venv/` and contains:
- Python interpreter
- All installed packages
- Executable scripts (e.g., `uvicorn`, `pyright`)

Sources: [agent/pyproject.toml:1-27](), [agent/uv.lock:1-350](), [.gitignore:27]()

---

## Verification

After completing both frontend and backend installations, verify that everything is installed correctly.

### Frontend Verification

```bash
# Check that node_modules exists
ls -la node_modules/

# Verify key packages are installed
pnpm list react vite typescript

# Check that git hooks are installed
ls -la .git/hooks/
```

Expected output:
- `node_modules/` directory with hundreds of packages
- React, Vite, and TypeScript listed with their versions
- Git hooks directory containing `pre-commit`, `commit-msg`, etc.

### Backend Verification

```bash
# Navigate to agent directory
cd agent

# Verify virtual environment exists
ls -la .venv/

# Check installed packages
uv pip list

# Verify critical packages
uv pip show pydantic-ai-slim fastapi lancedb
```

Expected output:
- `.venv/` directory with Python virtual environment
- List of installed packages matching [agent/pyproject.toml:5-21]()
- Package information showing correct versions

### Verification Diagram

```mermaid
graph TB
    subgraph "Frontend Verification"
        CheckNodeModules["node_modules/ exists"]
        CheckPackages["Key packages present<br/>react, vite, typescript"]
        CheckHooks["Git hooks installed<br/>.git/hooks/"]
    end
    
    subgraph "Backend Verification"
        CheckVenv[".venv/ exists"]
        CheckPyPackages["Python packages present<br/>pydantic-ai-slim, fastapi"]
        CheckExecutables["Executables available<br/>uvicorn, pyright"]
    end
    
    InstallComplete["Installation Complete"]
    
    CheckNodeModules --> InstallComplete
    CheckPackages --> InstallComplete
    CheckHooks --> InstallComplete
    CheckVenv --> InstallComplete
    CheckPyPackages --> InstallComplete
    CheckExecutables --> InstallComplete
    
    style InstallComplete fill:#f9f9f9
```

**Installation Verification Checklist**

Sources: [package.json:1-96](), [agent/pyproject.toml:1-27](), [.gitignore:27]()

---

## Troubleshooting

### Common Issues

**Issue: `pnpm` not found**
- Solution: Install pnpm globally: `npm install -g pnpm@10.27.0`
- Verify with: `pnpm --version`

**Issue: `uv` not found**
- Solution: Install uv using the official installer (see Prerequisites section)
- Ensure `uv` is in your system PATH

**Issue: Python version mismatch**
- Required: Python 3.12 or higher (specified in [agent/pyproject.toml:4]())
- Check version: `python --version`
- Install correct version if needed

**Issue: `lefthook install` fails**
- This is a post-install script ([package.json:16]())
- Ensure git repository is initialized
- Check that `.git/hooks/` directory has write permissions

**Issue: Virtual environment conflicts**
- Delete existing `.venv`: `rm -rf agent/.venv`
- Re-run: `cd agent && uv sync`

Sources: [package.json:3,16](), [agent/pyproject.toml:4]()

---

## Next Steps

After successfully installing all dependencies:

1. **Configure environment variables** and **start the development servers** - see [Running the Application](#2.2)
2. **Learn about the build system** - see [Build System](#4.1)
3. **Understand dependency management** for updates and maintenance - see [Dependency Management](#6.3)

Sources: [package.json:21-22](), [agent/chatbot/server.py:1-29]()

---

# Page: Running the Application

# Running the Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/chatbot/server.py](agent/chatbot/server.py)
- [agent/pyproject.toml](agent/pyproject.toml)
- [vite.config.ts](vite.config.ts)

</details>



This page covers how to start the development servers for both the frontend and backend components of the Pydantic AI Chat UI application. It explains the required environment configuration, port settings, and how the two servers communicate during development.

For installation instructions, see [Installation](#2.1). For details on the architecture and how components interact, see [Architecture](#3) and [Communication & Data Flow](#3.3).

---

## Prerequisites

Before running the application, ensure you have completed the installation steps in [Installation](#2.1), which includes:
- Installing frontend dependencies via `pnpm install`
- Installing backend dependencies via `uv sync` in the `agent/` directory
- Setting up the LanceDB documentation database (if applicable)

---

## Starting the Backend Server

The backend is a Python application built with Starlette/FastAPI that serves the Pydantic AI agent via HTTP and WebSocket endpoints. 

### Running the Server

From the repository root, execute:

```bash
pnpm run dev:server
```

This command starts the backend server using Uvicorn with hot-reload enabled. The underlying command typically runs:

```bash
uvicorn chatbot.server:app --reload --port 38001
```

### Server Configuration

The backend server is configured in [agent/chatbot/server.py:1-29](). Key aspects:

| Configuration Aspect | Details |
|---------------------|---------|
| **ASGI Application** | `app` object created via `agent.to_web()` [agent/chatbot/server.py:16]() |
| **Default Port** | 38001 (to avoid conflicts with common backend ports like 8000) |
| **Observability** | Logfire instrumentation enabled for both Pydantic AI and Starlette [agent/chatbot/server.py:13-14,28]() |
| **Models Exposed** | Claude Sonnet 4.5, GPT 5, Gemini 2.5 Pro [agent/chatbot/server.py:17-21]() |
| **Built-in Tools** | WebSearchTool, CodeExecutionTool, ImageGenerationTool [agent/chatbot/server.py:22-26]() |

### Backend Startup Sequence

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Shell as "Terminal"
    participant Uvicorn as "Uvicorn Server"
    participant App as "chatbot.server:app"
    participant Logfire as "Logfire"
    participant Agent as "Pydantic AI Agent"
    
    Dev->>Shell: "pnpm run dev:server"
    Shell->>Uvicorn: "Start with --reload --port 38001"
    Uvicorn->>App: "Import and load application"
    
    App->>Logfire: "logfire.configure()"
    App->>Logfire: "logfire.instrument_pydantic_ai()"
    
    App->>Agent: "agent.to_web(models, builtin_tools)"
    Agent-->>App: "Return Starlette app"
    
    App->>Logfire: "logfire.instrument_starlette(app)"
    
    App-->>Uvicorn: "Application ready"
    Uvicorn-->>Shell: "Server running on port 38001"
    
    Note over Uvicorn: "Watching for file changes"
    Note over App: "API endpoints available at /api/*"
```

**Sources:** [agent/chatbot/server.py:1-29]()

---

## Starting the Frontend Development Server

The frontend is a React application built with Vite that provides the chat interface.

### Running the Frontend

From the repository root, execute:

```bash
pnpm run dev
```

This starts the Vite development server, which typically runs on port 5173.

### Frontend Server Configuration

The frontend server is configured in [vite.config.ts:1-26](). Key aspects:

| Configuration Aspect | Details |
|---------------------|---------|
| **Dev Server Port** | 5173 (default Vite port) |
| **API Proxy** | All `/api/*` requests proxied to backend [vite.config.ts:18-23]() |
| **Backend Target** | `http://localhost:${BACKEND_PORT}` [vite.config.ts:20]() |
| **Default Backend Port** | 38001 (configurable via `BACKEND_PORT` env var) [vite.config.ts:8]() |
| **Plugins** | React, TailwindCSS, TypeScript path resolution [vite.config.ts:12]() |

### Development Proxy Architecture

```mermaid
graph LR
    Browser["Browser<br/>(localhost:5173)"]
    Vite["Vite Dev Server<br/>Port 5173"]
    Backend["Python Backend<br/>Port 38001"]
    
    Browser -->|"UI Requests<br/>GET /"| Vite
    Browser -->|"API Requests<br/>POST /api/chat"| Vite
    
    Vite -->|"Serve React App"| Browser
    Vite -->|"Proxy /api/* requests<br/>changeOrigin: true"| Backend
    
    Backend -->|"Stream Response"| Vite
    Vite -->|"Stream to Browser"| Browser
    
    subgraph "Frontend (Vite)"
        Vite
    end
    
    subgraph "Backend (Uvicorn)"
        Backend
    end
```

The proxy configuration in [vite.config.ts:18-23]() ensures that:
- Frontend code can make requests to `/api/*` as if they're same-origin
- Requests are transparently forwarded to the backend on port 38001
- The `changeOrigin: true` option properly handles CORS headers

**Sources:** [vite.config.ts:1-26](), [README.md:18-22]()

---

## Environment Configuration

Both frontend and backend require environment variables for proper operation, particularly for LLM provider API access.

### Required Environment Variables

| Variable | Component | Purpose | Example |
|----------|-----------|---------|---------|
| `OPENAI_API_KEY` | Backend | OpenAI API access for GPT models | `sk-...` |
| `ANTHROPIC_API_KEY` | Backend | Anthropic API access for Claude models | `sk-ant-...` |
| `GOOGLE_API_KEY` | Backend | Google API access for Gemini models | `AIza...` |
| `LOGFIRE_TOKEN` | Backend | Logfire observability (optional) | `...` |
| `BACKEND_PORT` | Frontend | Override backend port for proxy (optional) | `38001` |

### Setting Up Environment Variables

Create a `.env` file in the `agent/` directory for backend configuration:

```bash
# agent/.env
OPENAI_API_KEY=sk-your-key-here
ANTHROPIC_API_KEY=sk-ant-your-key-here
GOOGLE_API_KEY=AIza-your-key-here
LOGFIRE_TOKEN=your-logfire-token  # optional
```

The backend automatically loads these variables when using `uv` or standard Python environment variable mechanisms.

### Logfire Configuration

The backend uses Logfire for observability [agent/chatbot/server.py:13](). The configuration mode `'if-token-present'` means:
- If `LOGFIRE_TOKEN` is set, telemetry data is sent to Logfire
- If not set, the application works normally without sending telemetry
- This allows development without requiring Logfire setup

### Environment Variable Flow

```mermaid
graph TB
    EnvFile[".env file<br/>(agent/.env)"]
    ShellEnv["Shell Environment"]
    UvicornProcess["Uvicorn Process"]
    ServerModule["chatbot.server module"]
    Logfire["Logfire SDK"]
    AIProviders["LLM Providers<br/>(OpenAI/Anthropic/Google)"]
    
    EnvFile -->|"Loaded by uv/python"| ShellEnv
    ShellEnv -->|"Environment inherited"| UvicornProcess
    UvicornProcess -->|"os.environ available"| ServerModule
    
    ServerModule -->|"logfire.configure()<br/>Uses LOGFIRE_TOKEN"| Logfire
    ServerModule -->|"API keys passed to<br/>agent.to_web()"| AIProviders
    
    subgraph "Configuration Sources"
        EnvFile
        ShellEnv
    end
    
    subgraph "Runtime Usage"
        Logfire
        AIProviders
    end
```

**Sources:** [agent/chatbot/server.py:13](), [vite.config.ts:8]()

---

## Development Workflow

### Standard Startup Sequence

A typical development workflow involves running both servers in separate terminal windows:

**Terminal 1 - Backend:**
```bash
cd /path/to/ai-chat-ui
pnpm run dev:server
```

**Terminal 2 - Frontend:**
```bash
cd /path/to/ai-chat-ui
pnpm run dev
```

### Port Configuration Reference

```mermaid
graph TB
    Dev["Developer Machine"]
    
    subgraph "Frontend Process"
        ViteServer["Vite Dev Server<br/>localhost:5173"]
        ProxyConfig["Proxy Config<br/>(vite.config.ts)"]
    end
    
    subgraph "Backend Process"
        UvicornServer["Uvicorn Server<br/>localhost:38001"]
        StarletteApp["Starlette App<br/>(chatbot.server:app)"]
    end
    
    Dev -->|"Open browser to"| ViteServer
    ViteServer -.->|"Reads proxy config"| ProxyConfig
    ProxyConfig -->|"Routes /api/* to"| UvicornServer
    UvicornServer -->|"Serves"| StarletteApp
    
    Note1["Default Ports:<br/>Frontend: 5173<br/>Backend: 38001"]
    Note2["Backend port<br/>configurable via<br/>BACKEND_PORT env var"]
```

### Hot Reload Features

Both servers support automatic reloading during development:

| Server | Reload Trigger | Configuration |
|--------|---------------|---------------|
| **Frontend** | Any file change in `src/` | Built into Vite [vite.config.ts:17-24]() |
| **Backend** | Python file changes in `agent/` | Uvicorn `--reload` flag (via `pnpm run dev:server`) |

**Sources:** [vite.config.ts:8,17-24](), [README.md:18-22]()

---

## Accessing the Application

Once both servers are running:

1. **Open Browser**: Navigate to `http://localhost:5173`
2. **Verify Connection**: The chat interface should load and display the sidebar
3. **Check Backend**: API requests to `/api/*` should proxy to the backend
4. **Test Functionality**: Try sending a message to verify end-to-end operation

### Port Customization

To change the backend port, set the `BACKEND_PORT` environment variable before starting the frontend:

```bash
# Use port 9000 for backend
export BACKEND_PORT=9000

# Start backend on custom port
cd agent
uv run uvicorn chatbot.server:app --reload --port 9000

# Start frontend (will automatically proxy to port 9000)
pnpm run dev
```

The Vite configuration reads this environment variable [vite.config.ts:8]() and configures the proxy accordingly [vite.config.ts:20]().

**Sources:** [vite.config.ts:8,20](), [README.md:1-27]()

---

## Verification and Troubleshooting

### Verifying Backend is Running

Check that the backend server is responding:

```bash
curl http://localhost:38001/api/configure
```

This should return a JSON response with available models and tools configuration.

### Verifying Frontend Proxy

With both servers running, check the browser console (DevTools):
- API requests to `/api/*` should show status 200
- WebSocket connections for streaming should establish successfully
- No CORS errors should appear

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **Port already in use** | Another process using 5173 or 38001 | Kill the conflicting process or use `BACKEND_PORT` to change ports |
| **API requests fail** | Backend not running | Start backend with `pnpm run dev:server` |
| **Proxy not working** | Port mismatch | Ensure `BACKEND_PORT` matches actual backend port |
| **Missing API keys** | Environment variables not set | Create `.env` file in `agent/` directory with required keys |
| **Module not found errors** | Dependencies not installed | Run `pnpm install` and `cd agent && uv sync` |

**Sources:** [vite.config.ts:8,18-23](), [agent/chatbot/server.py:1-29]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [agent/chatbot/server.py](agent/chatbot/server.py)
- [agent/pyproject.toml](agent/pyproject.toml)
- [package.json](package.json)
- [src/Chat.tsx](src/Chat.tsx)

</details>



This document provides a high-level overview of the system architecture for the Pydantic AI Chat UI, explaining how the major components are structured and how they interact. The system is composed of two main layers: a React-based frontend chat interface and a Python backend powered by Pydantic AI.

For detailed information about specific architectural layers, see:
- Frontend component structure and state management: [Frontend Architecture](#3.1)
- Backend server, agent configuration, and tools: [Backend Architecture](#3.2)
- API protocols, streaming, and data persistence: [Communication & Data Flow](#3.3)

## System Components

The system consists of two independent but coordinated applications:

| Component | Technology | Entry Point | Port |
|-----------|-----------|-------------|------|
| **Frontend** | React 19 + Vite 7 | `src/main.tsx` | 5173 (dev) |
| **Backend** | Python + Starlette | `agent/chatbot/server.py` | 38001 |

The frontend communicates with the backend exclusively through HTTP APIs under the `/api` path. During development, Vite proxies these requests to the backend server [vite.config.ts]().

**Sources:** [package.json:1-96](), [agent/pyproject.toml:1-27](), [agent/chatbot/server.py:1-29]()

## High-Level Architecture

```mermaid
graph TB
    subgraph Browser["Browser Environment"]
        MainTsx["main.tsx<br/>Application Entry"]
        AppTsx["App.tsx<br/>Root Component"]
        ChatTsx["Chat.tsx<br/>Main Chat Interface"]
        localStorage["localStorage<br/>Conversation Persistence"]
    end
    
    subgraph ViteDev["Vite Dev Server :5173"]
        ViteProxy["Proxy<br/>/api/* → :38001"]
        StaticAssets["Static Assets<br/>HTML/JS/CSS"]
    end
    
    subgraph PythonBackend["Python Backend :38001"]
        ServerPy["server.py<br/>Starlette App"]
        AgentPy["agent.py<br/>Pydantic AI Agent"]
        ToWeb["agent.to_web()<br/>API Generator"]
    end
    
    subgraph DataSources["Data Layer"]
        LanceDB["LanceDB<br/>Vector Store"]
        LLMProviders["LLM APIs<br/>Anthropic/OpenAI/Google"]
    end
    
    MainTsx --> AppTsx
    AppTsx --> ChatTsx
    ChatTsx --> localStorage
    
    ChatTsx -->|"POST /api/chat"| ViteProxy
    ChatTsx -->|"GET /api/configure"| ViteProxy
    
    ViteProxy --> ServerPy
    StaticAssets --> Browser
    
    ServerPy --> ToWeb
    ToWeb --> AgentPy
    
    AgentPy --> LanceDB
    AgentPy --> LLMProviders
```

**Sources:** [src/Chat.tsx:1-280](), [agent/chatbot/server.py:1-29](), [package.json:21-24]()

## Technology Stack

### Frontend Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Framework** | React 19 | UI component library |
| **Build Tool** | Vite 7 | Development server and bundler |
| **Chat SDK** | `@ai-sdk/react` | Streaming chat interface with `useChat` hook |
| **Data Fetching** | `@tanstack/react-query` | Server state management for `/api/configure` |
| **UI Components** | Radix UI | Accessible component primitives (Dialog, Select, Switch, etc.) |
| **Styling** | TailwindCSS 4 | Utility-first CSS framework |
| **Type Safety** | TypeScript 5.8 | Static type checking |
| **State Persistence** | `localStorage` | Browser-based conversation storage |

### Backend Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Web Framework** | Starlette | ASGI web server |
| **Server** | Uvicorn | ASGI server implementation |
| **Agent Framework** | `pydantic-ai-slim` | AI agent orchestration |
| **Vector Database** | LanceDB | Documentation search via embeddings |
| **Observability** | Logfire | Telemetry and instrumentation |
| **LLM Providers** | Anthropic, OpenAI, Google | Language model APIs |

**Sources:** [package.json:29-63](), [agent/pyproject.toml:5-21]()

## Core Application Flow

```mermaid
sequenceDiagram
    participant User
    participant ChatTsx as "Chat.tsx"
    participant useChat as "useChat hook<br/>@ai-sdk/react"
    participant ViteProxy as "Vite Proxy<br/>:5173/api/*"
    participant ServerPy as "server.py<br/>:38001"
    participant AgentToWeb as "agent.to_web()"
    participant LLM as "LLM Provider"
    
    User->>ChatTsx: "Type message + select model"
    ChatTsx->>ChatTsx: "setInput(value)"
    ChatTsx->>ChatTsx: "setModel(id)"
    
    User->>ChatTsx: "Submit form (handleSubmit)"
    ChatTsx->>ChatTsx: "Generate conversationId = nanoid()"
    ChatTsx->>localStorage: "Save conversation entry"
    
    ChatTsx->>useChat: "sendMessage({text, model, builtinTools})"
    useChat->>ViteProxy: "POST /api/chat"
    ViteProxy->>ServerPy: "Forward request to :38001"
    
    ServerPy->>AgentToWeb: "Handle chat request"
    AgentToWeb->>LLM: "Stream request"
    
    loop "Streaming Response"
        LLM-->>AgentToWeb: "Response chunk"
        AgentToWeb-->>ServerPy: "Stream chunk"
        ServerPy-->>ViteProxy: "Stream chunk"
        ViteProxy-->>useChat: "Stream chunk"
        useChat-->>ChatTsx: "Update messages state"
        ChatTsx->>ChatTsx: "Render new content"
    end
    
    ChatTsx->>localStorage: "Throttled save (500ms)<br/>throttledMessages"
```

**Sources:** [src/Chat.tsx:54-125](), [agent/chatbot/server.py:16-28]()

## Component Responsibilities

### Frontend Components

The frontend application is structured around the `Chat` component [src/Chat.tsx:54-258]() as the central orchestrator:

- **`Chat.tsx`** - Main chat interface that manages:
  - Message state via `useChat` hook [src/Chat.tsx:58]()
  - Model selection via `setModel` state [src/Chat.tsx:56]()
  - Tool configuration via `setEnabledTools` state [src/Chat.tsx:57]()
  - Conversation persistence to `localStorage` [src/Chat.tsx:114-118]()
  
- **`useChat` hook** - Provided by `@ai-sdk/react` [package.json:30](), handles:
  - Sending messages to `/api/chat` endpoint
  - Streaming response chunks
  - Message regeneration
  
- **`useQuery` hook** - Fetches configuration from `/api/configure` [src/Chat.tsx:63-66]()
  - Returns available models and builtin tools
  - Triggers on component mount

- **`localStorage`** - Persists two types of data:
  - Individual conversation messages keyed by `conversationId` [src/Chat.tsx:116]()
  - Conversation list metadata in `conversationIds` key [src/Chat.tsx:265]()

**Sources:** [src/Chat.tsx:1-280](), [package.json:30]()

### Backend Components

The backend is configured in `agent/chatbot/server.py` [agent/chatbot/server.py:1-29]():

- **`app`** - Starlette application generated by `agent.to_web()` [agent/chatbot/server.py:16]()
  - Maps model names to provider model IDs [agent/chatbot/server.py:17-21]()
  - Configures builtin tools: `WebSearchTool`, `CodeExecutionTool`, `ImageGenerationTool` [agent/chatbot/server.py:22-26]()
  
- **`agent`** - Imported from `agent.py` module [agent/chatbot/server.py:10]()
  - Implements documentation Q&A functionality
  - Accesses LanceDB vector store
  
- **Logfire instrumentation** - Configured with `if-token-present` [agent/chatbot/server.py:13]()
  - Instruments both Pydantic AI [agent/chatbot/server.py:14]()
  - Instruments Starlette app [agent/chatbot/server.py:28]()

**Sources:** [agent/chatbot/server.py:1-29]()

## Development Configuration

### Frontend Development

The development server is started with `pnpm run dev` [package.json:21](), which:
- Starts Vite on port 5173
- Sets `BACKEND_PORT=38001` environment variable
- Proxies `/api/*` requests to `http://localhost:38001` [vite.config.ts]()

### Backend Development

The backend server is started with `pnpm run dev:server` [package.json:22](), which:
- Changes to `agent/` directory
- Runs `uv run uvicorn chatbot.server:app --port 38001`
- Uses the `app` object exported from `chatbot.server` module

**Sources:** [package.json:15-24]()

## Data Persistence Strategy

```mermaid
graph LR
    subgraph Frontend["Frontend Persistence"]
        ConvState["Conversation State<br/>localStorage[conversationId]"]
        ConvList["Conversation List<br/>localStorage['conversationIds']"]
    end
    
    subgraph Backend["Backend Persistence"]
        VectorStore["LanceDB Vector Store<br/>Documentation Embeddings"]
    end
    
    ChatComponent["Chat.tsx<br/>Component State"] -->|"throttledMessages<br/>500ms delay"| ConvState
    ChatComponent -->|"saveConversationEntry<br/>on new conversation"| ConvList
    
    AgentPy["agent.py<br/>Documentation Agent"] -->|"search_docs()<br/>get_docs_file()"| VectorStore
```

The system uses a split persistence model:

- **Frontend persistence**: All conversation history is stored client-side in `localStorage` [src/Chat.tsx:116]()
  - Each conversation is keyed by its unique ID (generated with `nanoid()`)
  - Messages are throttled to 500ms before saving to reduce write overhead [src/Chat.tsx:59]()
  - No conversation data is stored on the backend

- **Backend persistence**: Only the documentation knowledge base is persisted
  - LanceDB vector store contains embeddings for documentation search
  - Accessed by the agent through search and retrieval tools

**Sources:** [src/Chat.tsx:59](), [src/Chat.tsx:114-118](), [src/Chat.tsx:264-279]()

## Model and Tool Configuration

The backend exposes a `/api/configure` endpoint that returns a `RemoteConfig` object [src/Chat.tsx:44-47]():

```typescript
interface RemoteConfig {
  models: ModelConfig[]        // Available LLM models
  builtinTools: BuiltinTool[]  // Available tools
}
```

This configuration determines:
- Which models appear in the model selector dropdown [src/Chat.tsx:232-250]()
- Which tools are available for each model [src/Chat.tsx:126-129]()
- Tool enablement UI in the settings dropdown [src/Chat.tsx:189-230]()

The backend configuration maps display names to model provider IDs:
- `'Claude Sonnet 4.5'` → `'anthropic:claude-sonnet-4-5'` [agent/chatbot/server.py:18]()
- `'GPT 5'` → `'openai-responses:gpt-5'` [agent/chatbot/server.py:19]()
- `'Gemini 2.5 Pro'` → `'google-gla:gemini-2.5-pro'` [agent/chatbot/server.py:20]()

**Sources:** [src/Chat.tsx:32-52](), [agent/chatbot/server.py:16-27]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.prettierrc.json](.prettierrc.json)
- [.zed/settings.json](.zed/settings.json)
- [index.html](index.html)
- [package.json](package.json)
- [src/App.tsx](src/App.tsx)
- [src/Chat.tsx](src/Chat.tsx)

</details>



This page documents the React-based frontend architecture of the Pydantic AI Chat UI. It covers the component hierarchy, state management strategies, data flow patterns, and the core libraries that power the user interface.

For information about the backend API and agent system, see [Backend Architecture](#3.2). For details on specific UI components and their implementation, see [UI Component Library](#4.3). For styling and theming details, see [Styling & Theming](#4.4).

---

## Overview

The frontend is a React 19 single-page application built with TypeScript and Vite. It provides a chat interface for interacting with Pydantic AI documentation agents, with support for multiple LLM models, tool selection, and persistent conversation history.

**Sources:** [package.json:1-96](), [src/App.tsx:1-34]()

---

## Application Entry Point

The application initializes through a standard HTML5 entry point that loads the React application module:

```mermaid
graph LR
    IndexHTML["index.html"] --> MainTSX["main.tsx"]
    MainTSX --> AppTSX["App.tsx"]
    AppTSX --> Root["React Root<br/>#root div"]
    
    IndexHTML -.->|"favicon assets"| Assets["Static Assets<br/>favicon.svg/png/ico"]
```

**Application Initialization Flow**

The `index.html` file defines a minimal HTML structure with a `#root` div element and includes the module script that bootstraps the React application. The main.tsx module (referenced but not shown in provided files) renders the `App` component into this root element.

**Sources:** [index.html:1-16]()

---

## Component Hierarchy

The application follows a hierarchical component structure with clear separation of concerns:

```mermaid
graph TB
    App["App.tsx<br/>Root Component"]
    
    subgraph "Context Providers"
        QueryProvider["QueryClientProvider<br/>@tanstack/react-query"]
        ThemeProvider["ThemeProvider<br/>next-themes"]
        SidebarProvider["SidebarProvider<br/>Radix UI"]
    end
    
    subgraph "Layout Components"
        AppSidebar["AppSidebar<br/>Conversation History"]
        ChatContainer["Chat Container<br/>max-w-4xl centered"]
    end
    
    subgraph "Main Interface"
        Chat["Chat.tsx<br/>Primary Chat Interface"]
    end
    
    subgraph "Chat Sub-Components"
        Conversation["Conversation<br/>Message Display"]
        PromptInput["PromptInput<br/>User Input System"]
        Sources["Sources<br/>Reference Links"]
        Part["Part.tsx<br/>Message Part Renderer"]
    end
    
    subgraph "Global UI"
        Toaster["Toaster<br/>sonner notifications"]
    end
    
    App --> QueryProvider
    QueryProvider --> ThemeProvider
    ThemeProvider --> SidebarProvider
    
    SidebarProvider --> AppSidebar
    SidebarProvider --> ChatContainer
    
    ChatContainer --> Chat
    
    Chat --> Conversation
    Chat --> PromptInput
    Chat --> Sources
    
    Conversation --> Part
    
    SidebarProvider --> Toaster
```

**Provider Setup**

The `App` component establishes three critical context providers in a specific nesting order:

1. **QueryClientProvider** - Manages server state caching and data fetching via React Query
2. **ThemeProvider** - Handles dark/light theme switching with system preference detection
3. **SidebarProvider** - Controls sidebar visibility state across the application

**Sources:** [src/App.tsx:1-34]()

---

## State Management Architecture

The frontend employs a multi-layered state management strategy, combining different approaches for different types of state:

```mermaid
graph TB
    subgraph "Server State"
        ReactQuery["@tanstack/react-query<br/>useQuery"]
        ConfigAPI["/api/configure<br/>Models & Tools"]
    end
    
    subgraph "Streaming Chat State"
        AISDK["@ai-sdk/react<br/>useChat"]
        Messages["messages array<br/>Message[]"]
        StreamAPI["/api/chat<br/>Streaming Endpoint"]
    end
    
    subgraph "Local UI State"
        UseState["React.useState<br/>Component State"]
        InputState["input: string"]
        ModelState["model: string"]
        ToolsState["enabledTools: string[]"]
    end
    
    subgraph "Persistent State"
        LocalStorage["Browser localStorage"]
        ConversationData["Conversation Messages<br/>by conversationId"]
        ConversationList["conversationIds<br/>Metadata Array"]
    end
    
    subgraph "URL State"
        URLHook["useConversationIdFromUrl"]
        PathState["conversationId<br/>from pathname"]
    end
    
    ReactQuery --> ConfigAPI
    ConfigAPI -.->|"cache"| ReactQuery
    
    AISDK --> StreamAPI
    StreamAPI -.->|"stream"| Messages
    
    Messages -->|"throttled"| LocalStorage
    LocalStorage -.->|"restore"| Messages
    
    UseState --> InputState
    UseState --> ModelState
    UseState --> ToolsState
    
    URLHook --> PathState
    PathState -.->|"trigger load"| LocalStorage
```

**State Management Layers**

| State Type | Technology | Purpose | Persistence |
|------------|-----------|---------|-------------|
| Server Configuration | `useQuery` | Model and tool configuration | React Query cache |
| Chat Messages | `useChat` | Streaming message state | localStorage (throttled) |
| UI Controls | `useState` | Input, model selection, enabled tools | None |
| Conversation Routing | URL pathname | Current conversation ID | Browser history |
| Conversation List | localStorage | Conversation metadata | Permanent (localStorage) |

**Sources:** [src/Chat.tsx:20-130]()

---

## Core Hooks and Data Flow

### useChat Hook Integration

The `useChat` hook from `@ai-sdk/react` provides the primary interface for streaming chat interactions:

```typescript
const { messages, sendMessage, status, setMessages, regenerate, error } = useChat()
```

**Key Capabilities:**
- **messages** - Array of message objects with streaming updates
- **sendMessage** - Initiates new chat request with custom body parameters
- **status** - Current request status (`'submitted'`, `'error'`, etc.)
- **setMessages** - Programmatically update messages (for localStorage restoration)
- **regenerate** - Retry generation for a specific message ID

**Sources:** [src/Chat.tsx:58-59]()

### useQuery for Configuration

The configuration query fetches available models and tools from the backend:

```typescript
const configQuery = useQuery({
  queryFn: getModels,
  queryKey: ['models'],
})
```

The `getModels` function calls `/api/configure` and returns a `RemoteConfig` structure containing:
- **models** - Array of `ModelConfig` objects with ID, name, and available builtin tools
- **builtinTools** - Array of `BuiltinTool` objects with name and ID

**Sources:** [src/Chat.tsx:49-72]()

### Throttled localStorage Persistence

Message persistence uses a throttling mechanism to prevent excessive writes during streaming:

```mermaid
graph LR
    Messages["messages<br/>real-time updates"] --> Throttle["useThrottle<br/>500ms delay"]
    Throttle --> ThrottledMessages["throttledMessages"]
    ThrottledMessages --> Effect["useEffect"]
    Effect --> LS["localStorage.setItem<br/>conversationId key"]
```

This pattern ensures that rapid message updates during streaming don't overwhelm localStorage with write operations.

**Sources:** [src/Chat.tsx:59](), [src/Chat.tsx:114-118]()

---

## Message Submission Flow

The complete flow from user input to persisted conversation:

```mermaid
sequenceDiagram
    participant User
    participant PromptInput
    participant handleSubmit
    participant URLManager
    participant localStorage
    participant useChat
    participant Backend
    
    User->>PromptInput: "Enter message"
    PromptInput->>handleSubmit: "onSubmit event"
    
    alt "New Conversation (pathname === '/')"
        handleSubmit->>URLManager: "nanoid() -> newConversationId"
        handleSubmit->>localStorage: "saveConversationEntryInLocalStorage"
        handleSubmit->>URLManager: "window.history.pushState"
    end
    
    handleSubmit->>useChat: "sendMessage({text}, {body: {model, builtinTools}})"
    useChat->>Backend: "POST /api/chat"
    Backend-->>useChat: "Stream response chunks"
    useChat-->>PromptInput: "Update messages array"
    
    Note over useChat,localStorage: "Throttled (500ms)"
    useChat->>localStorage: "setItem(conversationId, messages)"
    
    localStorage->>localStorage: "dispatchEvent('local-storage-change')"
```

**Key Steps:**

1. **Conversation Initialization** - If on root path (`/`), generate new conversation ID via `nanoid()` and update URL
2. **Metadata Storage** - Save conversation entry with first message preview to `conversationIds` array
3. **Message Transmission** - Call `sendMessage` with text, selected model, and enabled tools
4. **Streaming Updates** - Receive real-time message updates from backend
5. **Throttled Persistence** - Save complete message history every 500ms during streaming
6. **Sidebar Notification** - Dispatch custom event to notify sidebar of storage changes

**Sources:** [src/Chat.tsx:86-112](), [src/Chat.tsx:264-279]()

---

## UI Component Library Integration

The frontend leverages multiple UI libraries for different concerns:

### Radix UI Primitives

Provides accessible, unstyled component primitives that form the foundation of the UI:

| Component | Package | Usage |
|-----------|---------|-------|
| Dialog | `@radix-ui/react-dialog` | Modal overlays |
| Dropdown Menu | `@radix-ui/react-dropdown-menu` | Tool selection menu |
| Select | `@radix-ui/react-select` | Model selection |
| Switch | `@radix-ui/react-switch` | Tool enable/disable toggles |
| Tooltip | `@radix-ui/react-tooltip` | Contextual help |
| Collapsible | `@radix-ui/react-collapsible` | Expandable sections |
| Scroll Area | `@radix-ui/react-scroll-area` | Custom scrollbars |

**Sources:** [package.json:31-42](), [src/Chat.tsx:17-19]()

### Styling and Icon Libraries

- **TailwindCSS** - Utility-first CSS framework with custom configuration
- **lucide-react** - Icon library with consistent design language
- **sonner** - Toast notification system via `Toaster` component

**Sources:** [package.json:44-60](), [src/App.tsx:31]()

---

## Specialized AI Components

The chat interface uses custom components from the `ai-elements` directory:

```mermaid
graph TB
    subgraph "Conversation Display"
        Conversation["Conversation<br/>Container"]
        ConversationContent["ConversationContent<br/>Message List"]
        ConversationScrollButton["ConversationScrollButton<br/>Auto-scroll Control"]
    end
    
    subgraph "Input System"
        PromptInput["PromptInput<br/>Form Wrapper"]
        PromptInputTextarea["PromptInputTextarea<br/>Auto-resize Input"]
        PromptInputToolbar["PromptInputToolbar<br/>Controls Container"]
        PromptInputTools["PromptInputTools<br/>Tool Group"]
        PromptInputModelSelect["PromptInputModelSelect<br/>Model Picker"]
        PromptInputSubmit["PromptInputSubmit<br/>Send Button"]
    end
    
    subgraph "Content Rendering"
        Part["Part.tsx<br/>Message Part Router"]
        Reasoning["Reasoning Display<br/>AI Thought Process"]
        ToolViz["Tool Visualization<br/>Tool I/O Display"]
        Sources2["Sources<br/>Reference Display"]
        Loader["Loader<br/>Thinking Indicator"]
    end
    
    Conversation --> ConversationContent
    Conversation --> ConversationScrollButton
    
    PromptInput --> PromptInputTextarea
    PromptInput --> PromptInputToolbar
    PromptInputToolbar --> PromptInputTools
    PromptInputToolbar --> PromptInputSubmit
    PromptInputTools --> PromptInputModelSelect
    
    ConversationContent --> Part
    Part --> Reasoning
    Part --> ToolViz
    Part --> Sources2
    ConversationContent --> Loader
```

**Component Organization**

These components are imported from `@/components/ai-elements/` and provide specialized functionality for AI chat interfaces. Each sub-component is designed to be composable and follows the compound component pattern (e.g., `PromptInput` with `PromptInputTextarea`, `PromptInputToolbar`, etc.).

**Sources:** [src/Chat.tsx:1-15]()

---

## Conversation Persistence Model

The application implements a dual-storage approach for conversation data:

```mermaid
graph TB
    subgraph "Storage Keys"
        ConvIds["conversationIds<br/>Array&lt;ConversationEntry&gt;"]
        ConvData["/{conversationId}<br/>Message[]"]
    end
    
    subgraph "ConversationEntry Schema"
        EntryId["id: string<br/>e.g., '/abc123'"]
        FirstMsg["firstMessage: string<br/>Truncated preview"]
        Timestamp["timestamp: number<br/>Date.now()"]
    end
    
    subgraph "Message Storage"
        FullMessages["Complete message array<br/>from useChat"]
        Throttled["Throttled updates<br/>500ms delay"]
    end
    
    ConvIds --> EntryId
    ConvIds --> FirstMsg
    ConvIds --> Timestamp
    
    FullMessages --> Throttled
    Throttled --> ConvData
```

**Storage Structure:**

1. **`conversationIds` key** - Stores metadata for all conversations as an array
   - Each entry contains conversation ID, first message preview (max 30 chars), and timestamp
   - Used by sidebar to display conversation list
   
2. **Individual conversation keys** - Each conversation ID (e.g., `"/abc123"`) maps to full message array
   - Contains complete message history from `useChat`
   - Restored when user navigates to conversation URL

**Sources:** [src/Chat.tsx:114-118](), [src/Chat.tsx:264-279]()

---

## Model and Tool Selection

The UI provides dynamic model and tool selection based on backend configuration:

### Model Selection Flow

```mermaid
graph LR
    ConfigQuery["useQuery<br/>/api/configure"] --> RemoteConfig["RemoteConfig"]
    RemoteConfig --> Models["models: ModelConfig[]"]
    Models --> Select["PromptInputModelSelect"]
    Select --> ModelState["model: string"]
    ModelState --> SendMessage["sendMessage body"]
```

The available models are fetched once and cached by React Query. The first model in the array becomes the default selection.

**Sources:** [src/Chat.tsx:63-72](), [src/Chat.tsx:233-250]()

### Tool Availability Calculation

Tools are filtered based on the selected model's `builtinTools` array:

```typescript
const availableTools = useMemo(() => {
  const enabledToolIds = configQuery.data?.models.find((entry) => entry.id === model)?.builtinTools ?? []
  return configQuery.data?.builtinTools.filter((tool) => enabledToolIds.includes(tool.id)) ?? []
}, [configQuery.data, model])
```

This computed value determines which tools appear in the dropdown menu, ensuring users only see tools compatible with their selected model.

**Sources:** [src/Chat.tsx:126-129]()

### Tool Selection UI

Tools are displayed in a dropdown with toggle switches:

- **Icon Display** - Each tool has an associated icon from `getToolIcon` utility
- **Switch Control** - Users can enable/disable individual tools
- **State Management** - `enabledTools` array tracks which tools are active
- **Transmission** - Selected tools sent as `builtinTools` array in message body

**Sources:** [src/Chat.tsx:189-230]()

---

## Development and Build Configuration

The frontend build system is configured via Vite with specific development and production settings:

### Development Mode

| Aspect | Configuration |
|--------|---------------|
| Dev Server | `vite` (port 5173 by default) |
| Backend Proxy | `/api/*` requests proxied to port 38001 |
| Environment | `BACKEND_PORT=38001` environment variable |
| Hot Module Replacement | Enabled via `@vitejs/plugin-react` |

### Production Build

- **Build Command** - `tsc -b && vite build`
- **Output Directory** - `dist/`
- **Published Files** - Only `dist/` directory per npm package configuration
- **Deployment Target** - jsDelivr CDN as npm package

**Sources:** [package.json:15-24](), [package.json:26-28]()

---

## Type Safety and Code Quality

The frontend maintains type safety through several mechanisms:

### TypeScript Configuration

- **No Emit Mode** - `tsc --noEmit` for type checking without compilation
- **Build Info** - Uses `tsconfig.tsbuildinfo` for incremental compilation
- **Version** - TypeScript 5.8.3 with strict mode enabled

### Interface Definitions

Key interfaces defined in Chat component:

```typescript
interface ModelConfig {
  id: string
  name: string
  builtinTools: string[]
}

interface BuiltinTool {
  name: string
  id: string
}

interface RemoteConfig {
  models: ModelConfig[]
  builtinTools: BuiltinTool[]
}
```

These interfaces provide compile-time guarantees for API response structures and component props.

**Sources:** [src/Chat.tsx:32-47](), [package.json:17](), [package.json:89]()

---

## Key Dependencies Summary

| Category | Primary Libraries | Purpose |
|----------|------------------|---------|
| UI Framework | `react@19.2.1`, `react-dom@19.2.1` | Core React library |
| AI Integration | `@ai-sdk/react@2.0.106`, `ai@5.0.106` | Streaming chat interface |
| Data Fetching | `@tanstack/react-query@5.90.11` | Server state management |
| Component Primitives | `@radix-ui/*` (13 packages) | Accessible UI components |
| Styling | `tailwindcss@4.1.17`, `@tailwindcss/vite@4.1.17` | Utility-first CSS |
| Build Tool | `vite@7.2.6`, `@vitejs/plugin-react@5.1.1` | Development and bundling |
| Utilities | `nanoid@5.1.6`, `@uidotdev/usehooks@2.4.1` | ID generation, custom hooks |
| Markdown | `streamdown@1.6.10` | Streaming markdown rendering |
| Icons | `lucide-react@0.542.0` | Icon library |
| Notifications | `sonner@2.0.7` | Toast notifications |

**Sources:** [package.json:29-63]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/chatbot/agent.py](agent/chatbot/agent.py)
- [agent/chatbot/server.py](agent/chatbot/server.py)
- [agent/pyproject.toml](agent/pyproject.toml)
- [agent/uv.lock](agent/uv.lock)

</details>



## Purpose and Scope

This document describes the Python backend architecture that powers the AI chat interface. The backend is responsible for handling HTTP/WebSocket requests, orchestrating the Pydantic AI agent, executing tools, querying the documentation vector database, and streaming responses to the frontend. 

For information about the frontend React application, see [Frontend Architecture](#3.1). For details about API communication patterns and data flow between frontend and backend, see [Communication & Data Flow](#3.3).

---

## Architecture Overview

The backend is built on three primary layers: a **Web Server Layer** (Starlette/FastAPI), an **Agent Layer** (Pydantic AI), and a **Knowledge Base Layer** (LanceDB vector database). The web server exposes HTTP/WebSocket endpoints that the agent framework automatically generates. The agent orchestrates interactions with multiple LLM providers and executes both built-in tools and custom documentation search tools that query the vector database.

### Backend Layer Structure

```mermaid
graph TB
    subgraph "Web_Server_Layer"
        StarletteApp["Starlette Application<br/>chatbot.server:app"]
        ToWeb["agent.to_web()<br/>Web Interface Generator"]
        LogfireInstr["logfire.instrument_starlette()"]
    end
    
    subgraph "Agent_Layer"
        PydanticAgent["pydantic_ai.Agent<br/>chatbot.agent:agent"]
        ModelRouter["Model Router"]
        BuiltinTools["Builtin Tools"]
        CustomTools["Custom Tools"]
    end
    
    subgraph "Builtin_Tool_Implementations"
        WebSearch["WebSearchTool"]
        CodeExec["CodeExecutionTool"]
        ImageGen["ImageGenerationTool"]
    end
    
    subgraph "Custom_Tool_Implementations"
        SearchDocs["search_docs()<br/>Hybrid Search"]
        GetDocsFile["get_docs_file()<br/>Full Text Retrieval"]
        GetTOC["get_table_of_contents()"]
    end
    
    subgraph "Knowledge_Base_Layer"
        LanceTable["open_populated_table()<br/>LanceDB Table"]
        MarkdownFiles["Markdown Files<br/>get_markdown()"]
        TOCData["Table of Contents<br/>get_table_of_contents()"]
    end
    
    subgraph "External_Services"
        LLMProviders["LLM Providers<br/>Claude/GPT/Gemini"]
        LogfireService["Logfire Service"]
    end
    
    StarletteApp --> LogfireInstr
    ToWeb --> StarletteApp
    PydanticAgent --> ToWeb
    
    PydanticAgent --> ModelRouter
    PydanticAgent --> BuiltinTools
    PydanticAgent --> CustomTools
    
    BuiltinTools --> WebSearch
    BuiltinTools --> CodeExec
    BuiltinTools --> ImageGen
    
    CustomTools --> SearchDocs
    CustomTools --> GetDocsFile
    CustomTools --> GetTOC
    
    SearchDocs --> LanceTable
    GetDocsFile --> MarkdownFiles
    GetTOC --> TOCData
    
    ModelRouter --> LLMProviders
    LogfireInstr --> LogfireService
    PydanticAgent --> LogfireService
```

**Sources:** [agent/chatbot/server.py:1-29](), [agent/chatbot/agent.py:1-59]()

---

## Web Server Configuration

The backend uses **Starlette** as its ASGI web framework. The Starlette application is not manually constructed; instead, it is automatically generated by calling `agent.to_web()` on the Pydantic AI agent instance. This method generates all necessary HTTP and WebSocket endpoints for chat functionality.

### Server Initialization

The main server application is defined in [agent/chatbot/server.py:16-28](). The `to_web()` method creates a Starlette application with:

| Configuration Aspect | Implementation | Location |
|---------------------|----------------|----------|
| **Application Object** | `agent.to_web()` returns a Starlette app | [agent/chatbot/server.py:16]() |
| **Model Configuration** | Dictionary mapping display names to model identifiers | [agent/chatbot/server.py:17-21]() |
| **Built-in Tools** | List of tool instances passed to `to_web()` | [agent/chatbot/server.py:22-26]() |
| **Instrumentation** | `logfire.instrument_starlette(app)` | [agent/chatbot/server.py:28]() |

```mermaid
graph LR
    AgentInstance["agent<br/>(pydantic_ai.Agent)"]
    ToWebMethod["agent.to_web()"]
    StarletteApp["app<br/>(Starlette)"]
    ModelDict["models dict<br/>Claude/GPT/Gemini"]
    ToolsList["builtin_tools list<br/>WebSearch/CodeExec/ImageGen"]
    LogfireInstr["logfire.instrument_starlette()"]
    
    AgentInstance --> ToWebMethod
    ModelDict --> ToWebMethod
    ToolsList --> ToWebMethod
    ToWebMethod --> StarletteApp
    StarletteApp --> LogfireInstr
```

The model configuration maps user-friendly names to internal model identifiers:
- `'Claude Sonnet 4.5'` → `'anthropic:claude-sonnet-4-5'`
- `'GPT 5'` → `'openai-responses:gpt-5'`
- `'Gemini 2.5 Pro'` → `'google-gla:gemini-2.5-pro'`

**Sources:** [agent/chatbot/server.py:16-28]()

---

## Pydantic AI Agent Configuration

The core of the backend is a **Pydantic AI Agent** defined in [agent/chatbot/agent.py:9-11](). This agent handles all conversational logic, tool execution, and response generation.

### Agent Definition

```mermaid
graph TB
    AgentDef["pydantic_ai.Agent()<br/>chatbot.agent:agent"]
    Instructions["instructions parameter<br/>System prompt"]
    ToolRegistry["Tool Registry"]
    
    subgraph "Registered_Tools"
        PlainTool1["get_table_of_contents<br/>@agent.tool_plain"]
        PlainTool2["get_docs_file<br/>@agent.tool_plain"]
        PlainTool3["search_docs<br/>@agent.tool_plain"]
    end
    
    AgentDef --> Instructions
    AgentDef --> ToolRegistry
    ToolRegistry --> PlainTool1
    ToolRegistry --> PlainTool2
    ToolRegistry --> PlainTool3
```

The agent is initialized with detailed instructions that guide its behavior:

- Primary purpose: Answer questions about **Pydantic AI** and **Pydantic Logfire**
- Search strategy: Use `search_docs` tool with hybrid semantic/keyword search
- URL mapping rules: File paths to documentation URLs
- Tool usage limits: Maximum 2-3 searches per conversation
- Response requirements: Must summarize search results (user doesn't see raw results)

**Sources:** [agent/chatbot/agent.py:9-11]()

---

## Tool System Architecture

The backend implements two categories of tools: **built-in tools** provided by Pydantic AI and **custom documentation tools** specific to this application.

### Built-in Tools

Built-in tools are instantiated and passed to `agent.to_web()` in [agent/chatbot/server.py:22-26]():

| Tool Class | Purpose | Module |
|------------|---------|--------|
| `WebSearchTool` | Search the web for information | `pydantic_ai.builtin_tools` |
| `CodeExecutionTool` | Execute Python code in a sandboxed environment | `pydantic_ai.builtin_tools` |
| `ImageGenerationTool` | Generate images using AI models | `pydantic_ai.builtin_tools` |

### Custom Documentation Tools

Custom tools are registered using the `@agent.tool_plain` decorator. These tools provide specialized access to the documentation knowledge base:

```mermaid
graph TB
    subgraph "Tool_Registration"
        AgentInstance["agent<br/>(pydantic_ai.Agent)"]
        ToolPlainDecorator["@agent.tool_plain"]
    end
    
    subgraph "Documentation_Tools"
        GetTOC["get_table_of_contents()"]
        GetFile["get_docs_file(repo, filename)"]
        SearchDocs["search_docs(repo, query)"]
    end
    
    subgraph "Data_Layer_Functions"
        TOCFunc["get_table_of_contents()<br/>from chatbot.data"]
        MarkdownFunc["get_markdown(path)<br/>from chatbot.data"]
        LanceDBFunc["open_populated_table(repo)<br/>from chatbot.db"]
    end
    
    ToolPlainDecorator --> GetTOC
    ToolPlainDecorator --> GetFile
    ToolPlainDecorator --> SearchDocs
    
    AgentInstance --> ToolPlainDecorator
    
    GetTOC --> TOCFunc
    GetFile --> MarkdownFunc
    SearchDocs --> LanceDBFunc
```

#### Tool: `get_table_of_contents`

Registered in [agent/chatbot/agent.py:13](), this tool is imported directly from `chatbot.data` and provides an overview of available documentation files and their section structure. This helps the agent understand what files exist before using `get_docs_file`.

#### Tool: `get_docs_file`

Defined in [agent/chatbot/agent.py:16-24](), this tool retrieves the full text of a documentation markdown file:

- **Parameters**: `repo` (Repo enum), `filename` (str)
- **Behavior**: Appends `.md` if not present, validates file existence, returns full markdown content
- **Data source**: `get_markdown()` function from `chatbot.data`

#### Tool: `search_docs`

Defined in [agent/chatbot/agent.py:27-52](), this is the primary search tool implementing **hybrid search** (combining semantic vector search and keyword-based full-text search):

- **Parameters**: `repo` (Repo enum), `query` (str)
- **Search type**: `query_type='hybrid'` combining vector similarity and FTS
- **Vector column**: `'vector'` (embedding vectors)
- **FTS column**: `'text'` (full text)
- **Results limit**: 10 documents
- **Post-processing**: Filters out redundant results where one document is a parent section of another

The deduplication logic in [agent/chatbot/agent.py:42-50]() ensures that if both a parent section and its subsection are returned, only the more specific (longer) result is kept.

**Sources:** [agent/chatbot/agent.py:13-52](), [agent/chatbot/server.py:22-26]()

---

## Documentation Search System

The documentation search system uses **LanceDB**, a serverless vector database, to enable semantic search over documentation content.

### LanceDB Integration

```mermaid
graph TB
    SearchQuery["search_docs(repo, query)"]
    OpenTable["open_populated_table(repo)"]
    LanceTable["LanceDB Table"]
    
    subgraph "Search_Configuration"
        HybridSearch["search(query, query_type='hybrid')"]
        VectorCol["vector_column_name='vector'"]
        FTSCol["fts_columns='text'"]
        Limit["limit(10)"]
    end
    
    subgraph "Result_Processing"
        ToList["to_list()"]
        Dedup["Deduplication Filter"]
        JoinResults["Join with separator"]
    end
    
    SearchQuery --> OpenTable
    OpenTable --> LanceTable
    LanceTable --> HybridSearch
    HybridSearch --> VectorCol
    HybridSearch --> FTSCol
    HybridSearch --> Limit
    Limit --> ToList
    ToList --> Dedup
    Dedup --> JoinResults
```

### Search Process

The search process in [agent/chatbot/agent.py:28-52]() follows these steps:

1. **Table Access**: `open_populated_table(repo)` retrieves the pre-populated LanceDB table
2. **Hybrid Query**: `.search(query, query_type='hybrid')` executes both:
   - Semantic search on the `vector` column (embedding similarity)
   - Keyword search on the `text` column (full-text search)
3. **Limit Results**: `.limit(10)` restricts to top 10 matches
4. **Deduplication**: Custom filtering removes redundant parent/child sections
5. **Formatting**: Results joined with `'\n\n---------\n\n'` separator

### Result Schema

Each search result is a dictionary containing:
- `path`: File path of the source document (e.g., `'foo/bar.md'`)
- `text`: The matched text content
- `headers`: List of section headers forming the document hierarchy
- `vector`: Embedding vector (not returned to agent)

**Sources:** [agent/chatbot/agent.py:27-52]()

---

## LLM Integration and Model Routing

The backend supports multiple LLM providers through Pydantic AI's model routing system. Model selection is configured in [agent/chatbot/server.py:17-21]().

### Model Configuration

```mermaid
graph LR
    ModelsDict["models parameter<br/>to agent.to_web()"]
    
    subgraph "Model_Mappings"
        Claude["'Claude Sonnet 4.5'<br/>→ 'anthropic:claude-sonnet-4-5'"]
        GPT["'GPT 5'<br/>→ 'openai-responses:gpt-5'"]
        Gemini["'Gemini 2.5 Pro'<br/>→ 'google-gla:gemini-2.5-pro'"]
    end
    
    subgraph "Provider_Dependencies"
        AnthropicDep["anthropic>=0.75.0"]
        OpenAIDep["pydantic-ai-slim[openai]"]
        GoogleDep["google-genai>=1.57.0"]
    end
    
    ModelsDict --> Claude
    ModelsDict --> GPT
    ModelsDict --> Gemini
    
    Claude --> AnthropicDep
    GPT --> OpenAIDep
    Gemini --> GoogleDep
```

### Provider Dependencies

LLM provider support is declared in [agent/pyproject.toml:13]() through the `pydantic-ai-slim` package with extras:

| Provider | Package | Version Constraint |
|----------|---------|-------------------|
| **Anthropic** | `anthropic` | `>=0.75.0` (from [agent/uv.lock:24-40]()) |
| **OpenAI** | Included in `pydantic-ai-slim[openai]` | Via Pydantic AI |
| **Google** | `google-genai` | `>=1.57.0` (from [agent/uv.lock:289-307]()) |

### Model Identifier Format

Model identifiers follow the pattern `provider:model-name`:
- `anthropic:claude-sonnet-4-5` - Anthropic's Claude Sonnet 4.5
- `openai-responses:gpt-5` - OpenAI's GPT-5 (with responses endpoint)
- `google-gla:gemini-2.5-pro` - Google's Gemini 2.5 Pro (via GLA)

The user selects a model from the frontend using the display names, which are mapped to these identifiers for API calls.

**Sources:** [agent/chatbot/server.py:17-21](), [agent/pyproject.toml:13](), [agent/uv.lock:24-40](), [agent/uv.lock:289-307]()

---

## Observability with Logfire

The backend integrates **Logfire** for comprehensive observability, tracking both HTTP requests and AI agent operations.

### Logfire Configuration

Logfire is configured in [agent/chatbot/server.py:13-14]() and [agent/chatbot/server.py:28]():

```mermaid
graph TB
    LogfireConfigure["logfire.configure()<br/>send_to_logfire='if-token-present'"]
    InstrumentPydantic["logfire.instrument_pydantic_ai()"]
    InstrumentStarlette["logfire.instrument_starlette(app)"]
    
    subgraph "Instrumentation_Targets"
        PydanticAI["Pydantic AI Agent<br/>Tool calls, LLM requests"]
        StarletteApp["Starlette Application<br/>HTTP/WebSocket requests"]
    end
    
    subgraph "Logfire_Service"
        LogfireAPI["Logfire API"]
    end
    
    LogfireConfigure --> InstrumentPydantic
    LogfireConfigure --> InstrumentStarlette
    
    InstrumentPydantic --> PydanticAI
    InstrumentStarlette --> StarletteApp
    
    PydanticAI --> LogfireAPI
    StarletteApp --> LogfireAPI
```

### Instrumentation Layers

| Instrumentation Call | Target | What It Tracks |
|---------------------|--------|----------------|
| `logfire.configure(send_to_logfire='if-token-present')` | Global | Configures Logfire to only send data if API token is present |
| `logfire.instrument_pydantic_ai()` | Pydantic AI | Agent runs, tool calls, LLM requests/responses, token usage |
| `logfire.instrument_starlette(app)` | Starlette | HTTP requests, WebSocket connections, response times, errors |

The `send_to_logfire='if-token-present'` configuration in [agent/chatbot/server.py:13]() ensures the application works even without Logfire credentials—telemetry is simply not sent if no token is configured.

### Dependency Declaration

Logfire support with FastAPI and Starlette instrumentation is declared in [agent/pyproject.toml:10]():
```
logfire[fastapi,starlette]>=4.9.0
```

This includes the base Logfire package plus optional dependencies for instrumenting FastAPI and Starlette applications.

**Sources:** [agent/chatbot/server.py:13-14](), [agent/chatbot/server.py:28](), [agent/pyproject.toml:10]()

---

## Dependency Management

The backend uses **uv** for Python dependency management with precise version locking.

### Core Dependencies

Key dependencies from [agent/pyproject.toml:5-21]():

| Package | Version | Purpose |
|---------|---------|---------|
| `pydantic-ai-slim[anthropic,cli,google,openai]` | `>=1.14.0` | Core agent framework with LLM provider support |
| `fastapi` | `>=0.117.1` | Web framework (provides Starlette) |
| `starlette` | `>=0.48.0` | ASGI web framework |
| `uvicorn` | `>=0.37.0` | ASGI server for running the application |
| `lancedb` | `>=0.25.0` | Vector database for documentation search |
| `logfire[fastapi,starlette]` | `>=4.9.0` | Observability platform |
| `sentence-transformers` | `>=5.1.1` | Text embedding models for vector search |
| `bs4` | `>=0.0.2` | HTML/markdown parsing |
| `python-frontmatter` | `>=1.1.0` | Markdown frontmatter parsing |

### Version Locking

All dependencies are locked with exact versions in [agent/uv.lock:1-3](), ensuring reproducible builds. The lock file uses:
- **Version**: 1
- **Revision**: 3
- **Python requirement**: `>=3.12`

This guarantees that all developers and production deployments use identical dependency versions.

**Sources:** [agent/pyproject.toml:1-21](), [agent/uv.lock:1-3]()

---

## Request Flow Summary

```mermaid
sequenceDiagram
    participant Frontend
    participant StarletteApp as "Starlette App"
    participant LogfireInstr as "Logfire Instrumentation"
    participant Agent as "Pydantic AI Agent"
    participant Tools as "Documentation Tools"
    participant LanceDB as "LanceDB Table"
    participant LLM as "LLM Provider"
    
    Frontend->>StarletteApp: POST /api/chat
    StarletteApp->>LogfireInstr: Log request
    StarletteApp->>Agent: Process message
    
    Agent->>Tools: search_docs(repo, query)
    Tools->>LanceDB: hybrid search
    LanceDB-->>Tools: Top 10 results
    Tools->>Tools: Deduplicate results
    Tools-->>Agent: Formatted results
    
    Agent->>LLM: Stream request with context
    
    loop Streaming
        LLM-->>Agent: Response chunk
        Agent->>LogfireInstr: Log chunk
        Agent-->>StarletteApp: Stream chunk
        StarletteApp-->>Frontend: SSE chunk
    end
    
    Agent->>LogfireInstr: Log completion metrics
```

**Sources:** [agent/chatbot/server.py:1-29](), [agent/chatbot/agent.py:1-59]()

---

# Page: Communication & Data Flow

# Communication & Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/chatbot/server.py](agent/chatbot/server.py)
- [agent/pyproject.toml](agent/pyproject.toml)
- [src/Chat.tsx](src/Chat.tsx)
- [vite.config.ts](vite.config.ts)

</details>



This document describes how data flows between the frontend React application and the Python backend, including API request/response patterns, streaming mechanisms, and persistence strategies. For details on the frontend architecture itself, see [3.1](#3.1). For backend architecture details, see [3.2](#3.2).

## Overview

The Pydantic AI Chat UI uses a request-streaming-persistence pattern where:

1. The frontend sends chat requests with model and tool selections to the backend
2. The backend streams responses back in real-time using Server-Sent Events (SSE)
3. The frontend throttles saves to localStorage to persist conversation history
4. Configuration is fetched once at startup to populate model and tool selectors

During development, Vite acts as a proxy between the frontend and backend. In production, the frontend is served from a CDN and communicates directly with the backend server.

## Development vs Production Communication Paths

### Development Mode Architecture

```mermaid
graph LR
    Browser["Browser<br/>(localhost:5173)"]
    Vite["Vite Dev Server<br/>Port 5173"]
    Backend["Python Backend<br/>Port 38001"]
    
    Browser -->|"HTTP Request"| Vite
    Vite -->|"Proxy /api/*"| Backend
    Backend -->|"SSE Stream"| Vite
    Vite -->|"Forward Stream"| Browser
```

**Sources:** [vite.config.ts:17-24]()

In development mode, the Vite dev server runs on port 5173 and proxies all `/api` requests to the Python backend on port 38001. The `BACKEND_PORT` environment variable can override the default backend port.

| Component | Port | Purpose |
|-----------|------|---------|
| Vite Dev Server | 5173 | Serves React app, proxies API |
| Python Backend | 38001 (configurable) | Handles chat requests |

### Production Mode Architecture

```mermaid
graph LR
    Browser["Browser"]
    CDN["jsDelivr CDN<br/>@pydantic/ai-chat-ui"]
    Backend["Python Backend<br/>Custom Domain"]
    
    Browser -->|"Static Assets"| CDN
    Browser -->|"/api/* Requests"| Backend
    Backend -->|"SSE Stream"| Browser
```

**Sources:** [vite.config.ts:13]()

In production, static assets are served from the jsDelivr CDN (`https://cdn.jsdelivr.net/npm/@pydantic/ai-chat-ui/dist/`), while the browser communicates directly with the backend server at whatever domain it's hosted on.

## API Endpoints and Communication Patterns

### Endpoint Overview

```mermaid
graph TB
    Frontend["Frontend<br/>(Chat.tsx)"]
    
    subgraph "Backend Endpoints"
        Configure["/api/configure<br/>GET"]
        Chat["/api/chat<br/>POST"]
        WebInterface["agent.to_web()<br/>Generated Routes"]
    end
    
    Frontend -->|"useQuery"| Configure
    Frontend -->|"useChat hook"| Chat
    Chat -.->|"Delegates to"| WebInterface
```

**Sources:** [src/Chat.tsx:49-52](), [agent/chatbot/server.py:16-28]()

| Endpoint | Method | Purpose | Response Type |
|----------|--------|---------|---------------|
| `/api/configure` | GET | Fetch available models and tools | JSON |
| `/api/chat` | POST | Send chat message, receive streaming response | SSE Stream |

### Configuration Endpoint (`/api/configure`)

The `getModels()` function fetches configuration at startup:

```mermaid
sequenceDiagram
    participant Chat as "Chat.tsx"
    participant Query as "@tanstack/react-query"
    participant API as "/api/configure"
    participant Backend as "agent.to_web()"
    
    Chat->>Query: "useQuery({queryKey: ['models']})"
    Query->>API: "GET /api/configure"
    API->>Backend: "Request config"
    Backend-->>API: "RemoteConfig object"
    API-->>Query: "JSON response"
    Query-->>Chat: "configQuery.data"
    Chat->>Chat: "setModel(data.models[0].id)"
```

**Sources:** [src/Chat.tsx:49-72](), [agent/chatbot/server.py:16-27]()

The backend generates this endpoint via `agent.to_web()`, which creates a Starlette application with routes for configuration and chat. The `models` dictionary maps display names to model identifiers, while `builtin_tools` provides available tools.

**TypeScript Interface:**
```typescript
interface RemoteConfig {
  models: ModelConfig[]
  builtinTools: BuiltinTool[]
}

interface ModelConfig {
  id: string
  name: string
  builtinTools: string[]
}

interface BuiltinTool {
  name: string
  id: string
}
```

**Sources:** [src/Chat.tsx:32-47]()

## Chat Message Flow

### Request Structure

```mermaid
graph TB
    User["User Input"]
    
    subgraph "Chat.tsx State"
        Input["input<br/>(string)"]
        Model["model<br/>(string)"]
        Tools["enabledTools<br/>(string[])"]
    end
    
    subgraph "Request Body"
        Text["text: string"]
        ModelBody["model: string"]
        ToolsBody["builtinTools: string[]"]
    end
    
    User -->|"Types message"| Input
    User -->|"Selects"| Model
    User -->|"Toggles"| Tools
    
    Input -->|"handleSubmit"| Text
    Model --> ModelBody
    Tools --> ToolsBody
```

**Sources:** [src/Chat.tsx:86-112]()

When the user submits a message via `handleSubmit()`, the `useChat` hook sends a POST request to `/api/chat` with:
- `text`: The user's message
- `model`: Selected model ID (e.g., `"anthropic:claude-sonnet-4-5"`)
- `builtinTools`: Array of enabled tool IDs (e.g., `["web-search", "code-execution"]`)

### Streaming Response Flow

```mermaid
sequenceDiagram
    participant User
    participant Chat as "Chat.tsx"
    participant UseChat as "useChat hook<br/>(@ai-sdk/react)"
    participant API as "/api/chat"
    participant Agent as "Pydantic AI Agent"
    participant LLM as "LLM Provider"
    
    User->>Chat: "Submit message"
    Chat->>Chat: "handleSubmit(e)"
    Chat->>UseChat: "sendMessage({text}, {body: {...}})"
    UseChat->>API: "POST /api/chat"
    API->>Agent: "Process request"
    Agent->>LLM: "Stream request"
    
    loop "SSE Streaming"
        LLM-->>Agent: "Response chunk"
        Agent-->>API: "Stream chunk"
        API-->>UseChat: "SSE event"
        UseChat-->>Chat: "Update messages state"
        Chat-->>User: "Render partial response"
    end
    
    Agent->>Agent: "Execute tools (if needed)"
    Agent-->>Chat: "Tool execution results"
    Chat-->>User: "Display complete response"
```

**Sources:** [src/Chat.tsx:58-112](), [agent/chatbot/server.py:16-28]()

The `useChat` hook from `@ai-sdk/react` handles the streaming connection automatically. As chunks arrive via Server-Sent Events, the `messages` state updates incrementally, causing the UI to re-render with partial responses.

### Message State Structure

The `messages` array from `useChat` contains objects with this structure:

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique message identifier |
| `role` | `'user' \| 'assistant'` | Message sender |
| `parts` | Part[] | Array of message parts (text, tool calls, reasoning) |

Each `Part` can be:
- Text content
- Tool call invocation
- Tool result
- Reasoning steps
- Source URLs

**Sources:** [src/Chat.tsx:139-164](), [src/Part.tsx]()

## LocalStorage Persistence Strategy

### Conversation Storage Architecture

```mermaid
graph TB
    subgraph "Browser LocalStorage"
        ConvIds["conversationIds<br/>(ConversationEntry[])"]
        Conv1["/{nanoid}<br/>(Message[])"]
        Conv2["/{nanoid}<br/>(Message[])"]
        ConvN["/{nanoid}<br/>(Message[])"]
    end
    
    subgraph "Chat.tsx State"
        Messages["messages<br/>(from useChat)"]
        Throttled["throttledMessages<br/>(useThrottle 500ms)"]
        ConvId["conversationId<br/>(from URL)"]
    end
    
    Messages -->|"useThrottle"| Throttled
    Throttled -->|"useEffect save"| Conv1
    ConvId -->|"Key for storage"| Conv1
    
    ConvIds -.->|"Index"| Conv1
    ConvIds -.->|"Index"| Conv2
    ConvIds -.->|"Index"| ConvN
```

**Sources:** [src/Chat.tsx:59-118](), [src/Chat.tsx:264-279]()

### Throttled Save Mechanism

To prevent excessive localStorage writes during streaming, messages are throttled:

```typescript
const throttledMessages = useThrottle(messages, 500)

useEffect(() => {
  if (conversationId && throttledMessages.length > 0) {
    window.localStorage.setItem(conversationId, JSON.stringify(throttledMessages))
  }
}, [throttledMessages, conversationId])
```

**Sources:** [src/Chat.tsx:59](), [src/Chat.tsx:114-118]()

This ensures localStorage writes happen at most every 500ms during streaming, rather than on every message chunk.

### Conversation Index Storage

```mermaid
graph LR
    NewConv["New Conversation"]
    Save["saveConversationEntryInLocalStorage()"]
    Index["conversationIds localStorage"]
    Event["local-storage-change event"]
    Sidebar["AppSidebar"]
    
    NewConv -->|"nanoid()"| Save
    Save -->|"unshift"| Index
    Save -->|"dispatchEvent"| Event
    Event -->|"Triggers update"| Sidebar
```

**Sources:** [src/Chat.tsx:264-279]()

When starting a new conversation, the system:
1. Generates a unique ID using `nanoid()`
2. Stores a `ConversationEntry` in the `conversationIds` array with:
   - `id`: The conversation path (e.g., `/abc123`)
   - `firstMessage`: Truncated first message (max 30 chars)
   - `timestamp`: Creation time
3. Dispatches a custom `local-storage-change` event so the sidebar can update

| localStorage Key | Value Type | Purpose |
|------------------|------------|---------|
| `conversationIds` | `ConversationEntry[]` | Index of all conversations |
| `/{nanoid}` | `Message[]` | Individual conversation messages |

### Conversation Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Chat as "Chat.tsx"
    participant URL as "window.location"
    participant LS as "localStorage"
    participant Sidebar as "AppSidebar"
    
    Note over URL: "Initially at /"
    User->>Chat: "Submit first message"
    Chat->>Chat: "nanoid() -> /abc123"
    Chat->>LS: "Save to conversationIds"
    Chat->>URL: "pushState -> /abc123"
    Chat->>LS: "Dispatch local-storage-change"
    LS-->>Sidebar: "Event listener updates"
    Chat->>Chat: "sendMessage()"
    
    loop "Streaming"
        Chat->>LS: "Throttled save to /abc123"
    end
    
    Note over URL: "User navigates to /xyz789"
    Chat->>LS: "getItem('/xyz789')"
    LS-->>Chat: "Load previous messages"
    Chat->>Chat: "setMessages()"
```

**Sources:** [src/Chat.tsx:74-84](), [src/Chat.tsx:86-112](), [src/Chat.tsx:264-279]()

## Model and Tool Selection Flow

### Dynamic Tool Availability

```mermaid
graph TB
    Config["configQuery.data<br/>(RemoteConfig)"]
    SelectedModel["model state<br/>(string)"]
    ModelConfig["models.find(m => m.id === model)"]
    EnabledToolIds["builtinTools<br/>(string[])"]
    AvailableTools["availableTools<br/>(useMemo)"]
    UserSelection["enabledTools state"]
    
    Config --> ModelConfig
    SelectedModel --> ModelConfig
    ModelConfig -->|"Filter"| EnabledToolIds
    Config -->|"builtinTools"| AvailableTools
    EnabledToolIds -->|"Filter"| AvailableTools
    AvailableTools -->|"Display in UI"| UserSelection
    UserSelection -->|"Sent to backend"| API["POST /api/chat"]
```

**Sources:** [src/Chat.tsx:126-129](), [src/Chat.tsx:189-230]()

The `availableTools` memo filters the full list of builtin tools to only those enabled for the selected model:

```typescript
const availableTools = useMemo(() => {
  const enabledToolIds = configQuery.data?.models.find((entry) => entry.id === model)?.builtinTools ?? []
  return configQuery.data?.builtinTools.filter((tool) => enabledToolIds.includes(tool.id)) ?? []
}, [configQuery.data, model])
```

This ensures users can only enable tools that are compatible with their selected model.

### Tool Selection UI Flow

```mermaid
sequenceDiagram
    participant User
    participant Dropdown as "DropdownMenu"
    participant Switch as "Switch Component"
    participant State as "enabledTools state"
    participant Backend as "/api/chat"
    
    User->>Dropdown: "Click Settings2Icon"
    Dropdown->>Dropdown: "Show availableTools"
    User->>Switch: "Toggle tool"
    Switch->>State: "setEnabledTools(prev => ...)"
    Note over State: "Add or remove tool.id"
    User->>User: "Submit message"
    State->>Backend: "builtinTools: enabledTools"
```

**Sources:** [src/Chat.tsx:189-230]()

The tools dropdown renders a `Switch` for each available tool. Clicking either the row or the switch toggles the tool's inclusion in the `enabledTools` array, which is sent to the backend with each chat request.

## Error Handling and Status Display

### Request Status Flow

```mermaid
graph TB
    UseChat["useChat hook"]
    
    subgraph "Status Values"
        Idle["idle"]
        Submitted["submitted"]
        Streaming["streaming"]
        Error["error"]
    end
    
    subgraph "UI Components"
        Loader["Loader component"]
        ErrorMsg["Error message div"]
        DisableInput["Disable submit button"]
    end
    
    UseChat -->|"status state"| Submitted
    UseChat -->|"status state"| Streaming
    UseChat -->|"status state"| Error
    
    Submitted --> Loader
    Error --> ErrorMsg
    Submitted --> DisableInput
```

**Sources:** [src/Chat.tsx:58](), [src/Chat.tsx:167-172](), [src/Chat.tsx:252]()

The `useChat` hook provides a `status` that indicates the current request state. The UI responds by:
- Showing a `Loader` component when `status === 'submitted'`
- Displaying error messages when `status === 'error'`
- Disabling the submit button based on status and input state

## Summary

The communication architecture uses a layered approach:

1. **Configuration Layer**: One-time fetch of models and tools via React Query
2. **Chat Layer**: Streaming chat via `useChat` hook with custom request body
3. **Persistence Layer**: Throttled localStorage saves with event-based sidebar updates
4. **Proxy Layer**: Development-time Vite proxy for seamless local development

This design ensures real-time streaming responses, efficient state management, and a smooth development experience while maintaining production compatibility.

---

# Page: Frontend Development

# Frontend Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package.json](package.json)
- [src/Chat.tsx](src/Chat.tsx)
- [vite.config.ts](vite.config.ts)

</details>



## Purpose and Scope

This document provides a comprehensive guide to the frontend development aspects of the Pydantic AI Chat UI. It covers the React-based chat interface, including the build system, component architecture, styling approach, and state management patterns. The frontend is a single-page application (SPA) that provides an interactive chat interface for communicating with Pydantic AI agents.

For backend development topics, see [Backend Development](#5). For specific deployment and build process details, see [Build Process](#7.1).

## Technology Stack

The frontend is built using modern web technologies centered around React 19 and TypeScript. The following table summarizes the core technologies and their purposes:

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 19.2.1 | UI framework for component-based interface |
| TypeScript | ~5.8.3 | Type-safe development |
| Vite | 7.2.6 | Build tool and dev server |
| @ai-sdk/react | 2.0.106 | AI chat integration with streaming support |
| @tanstack/react-query | 5.90.11 | Data fetching and caching |
| Radix UI | Various | Accessible UI primitives |
| TailwindCSS | 4.1.17 | Utility-first CSS framework |
| Zod | 4.1.13 | Runtime type validation |

**Sources:** [package.json:1-96]()

## Development Environment

### Running the Development Server

The frontend development server is managed through pnpm scripts defined in [package.json:15-24](). The primary command is:

```bash
pnpm run dev
```

This starts Vite on port 5173 (default) with the `BACKEND_PORT` environment variable set to 38001. Vite automatically proxies all `/api/*` requests to the backend server running on that port.

To run the backend simultaneously:

```bash
pnpm run dev:server
```

### Build and Type Checking

| Command | Purpose |
|---------|---------|
| `pnpm run typecheck` | Run TypeScript compiler without emitting files |
| `pnpm run build` | Compile TypeScript and build production bundle |
| `pnpm run preview` | Preview production build locally |
| `pnpm run lint` | Run ESLint on codebase |
| `pnpm run format` | Format code with Prettier |

**Sources:** [package.json:15-24]()

## Frontend Architecture Overview

The following diagram shows how the frontend components and systems relate to each other:

```mermaid
graph TB
    subgraph "Entry Point"
        index_html["index.html"]
        main_tsx["src/main.tsx"]
    end
    
    subgraph "Root Component"
        App_tsx["App.tsx<br/>Root Component"]
        Providers["QueryClientProvider<br/>ThemeProvider<br/>SidebarProvider"]
    end
    
    subgraph "Main Layout"
        AppSidebar["AppSidebar.tsx<br/>Conversation History"]
        Chat_tsx["Chat.tsx<br/>Main Chat Interface"]
    end
    
    subgraph "Chat Sub-Components"
        PromptInput["PromptInput<br/>User Input System"]
        Conversation["Conversation<br/>Message Display"]
        Part_tsx["Part.tsx<br/>Message Part Renderer"]
    end
    
    subgraph "State & Data"
        useChat["useChat Hook<br/>@ai-sdk/react"]
        useQuery["useQuery Hook<br/>@tanstack/react-query"]
        localStorage["localStorage<br/>Persistence"]
        conversationIdHook["useConversationIdFromUrl<br/>URL-based routing"]
    end
    
    subgraph "API Layer"
        api_chat["/api/chat<br/>Streaming endpoint"]
        api_configure["/api/configure<br/>Models & Tools"]
    end
    
    index_html --> main_tsx
    main_tsx --> App_tsx
    App_tsx --> Providers
    Providers --> AppSidebar
    Providers --> Chat_tsx
    
    Chat_tsx --> PromptInput
    Chat_tsx --> Conversation
    Conversation --> Part_tsx
    
    Chat_tsx --> useChat
    Chat_tsx --> useQuery
    Chat_tsx --> conversationIdHook
    Chat_tsx --> localStorage
    
    useChat --> api_chat
    useQuery --> api_configure
    
    AppSidebar --> localStorage
```

**Sources:** [src/Chat.tsx:1-280]()

## Request Proxying and API Integration

During development, Vite proxies API requests to the backend server. The configuration is defined in [vite.config.ts:17-24]():

```mermaid
sequenceDiagram
    participant Browser
    participant ViteDev["Vite Dev Server<br/>localhost:5173"]
    participant Backend["Backend Server<br/>localhost:38001"]
    
    Browser->>ViteDev: "GET /api/configure"
    ViteDev->>Backend: "Proxy to localhost:38001/api/configure"
    Backend-->>ViteDev: "JSON response"
    ViteDev-->>Browser: "JSON response"
    
    Browser->>ViteDev: "POST /api/chat"
    ViteDev->>Backend: "Proxy to localhost:38001/api/chat"
    Backend-->>ViteDev: "Stream response chunks"
    ViteDev-->>Browser: "Stream response chunks"
```

The `BACKEND_PORT` environment variable (default 38001) configures the proxy target. In production, the frontend is served from a CDN and makes requests directly to the deployed backend.

**Sources:** [vite.config.ts:1-26](), [package.json:21]()

## Core Component Architecture

The frontend follows a component-based architecture with clear separation of concerns:

### Component Hierarchy

```mermaid
graph TD
    App["App.tsx"]
    
    App --> AppSidebar["AppSidebar<br/>components/AppSidebar.tsx"]
    App --> SidebarInset["SidebarInset<br/>Layout wrapper"]
    
    SidebarInset --> SidebarTrigger["SidebarTrigger<br/>Toggle button"]
    SidebarInset --> Chat["Chat.tsx<br/>Main interface"]
    
    Chat --> Conversation_comp["Conversation<br/>ai-elements/conversation"]
    Chat --> PromptInput_comp["PromptInput<br/>ai-elements/prompt-input"]
    
    Conversation_comp --> ConversationContent["ConversationContent<br/>Message container"]
    Conversation_comp --> ConversationScrollButton["ConversationScrollButton<br/>Auto-scroll control"]
    
    ConversationContent --> Part["Part.tsx<br/>Message renderer"]
    
    Part --> UserMessage["UserMessage<br/>ai-elements/user-message"]
    Part --> AssistantMessage["AssistantMessage<br/>ai-elements/assistant-message"]
    Part --> Reasoning_comp["Reasoning<br/>ai-elements/reasoning"]
    Part --> ToolCall["ToolCall<br/>ai-elements/tool-call"]
    
    PromptInput_comp --> PromptInputTextarea["Textarea<br/>Input field"]
    PromptInput_comp --> PromptInputToolbar["Toolbar<br/>Controls"]
    
    PromptInputToolbar --> PromptInputModelSelect["ModelSelect<br/>Model picker"]
    PromptInputToolbar --> PromptInputTools["Tools<br/>Tool toggles"]
    PromptInputToolbar --> PromptInputSubmit["Submit<br/>Send button"]
```

**Sources:** [src/Chat.tsx:1-280]()

## State Management Patterns

The frontend uses multiple state management approaches depending on the data type and lifecycle:

### State Management Overview

| State Type | Management Approach | Storage Location | Purpose |
|------------|---------------------|------------------|---------|
| Chat Messages | `useChat` hook | Memory + localStorage | Current conversation state |
| Remote Configuration | `useQuery` hook | React Query cache | Models and tools configuration |
| UI State | `useState` hooks | Component memory | Input values, selections, toggles |
| Conversation ID | Custom hook + URL | URL pathname | Active conversation routing |
| Conversation List | localStorage | Browser storage | Conversation history |

### Chat State Flow

```mermaid
graph LR
    subgraph "User Actions"
        UserInput["User types message"]
        UserSubmit["User submits form"]
    end
    
    subgraph "Chat Component State"
        input_state["input: string<br/>useState"]
        model_state["model: string<br/>useState"]
        tools_state["enabledTools: string[]<br/>useState"]
        messages_state["messages<br/>useChat"]
    end
    
    subgraph "Persistence Layer"
        throttled["throttledMessages<br/>useThrottle 500ms"]
        localStorage_save["localStorage.setItem<br/>conversationId"]
    end
    
    subgraph "API Communication"
        sendMessage["sendMessage()<br/>POST /api/chat"]
        streaming["Streaming response"]
    end
    
    UserInput --> input_state
    UserSubmit --> sendMessage
    
    input_state --> sendMessage
    model_state --> sendMessage
    tools_state --> sendMessage
    
    sendMessage --> streaming
    streaming --> messages_state
    
    messages_state --> throttled
    throttled --> localStorage_save
```

The `useChat` hook from `@ai-sdk/react` manages the core chat functionality including message streaming, error handling, and regeneration. Messages are throttled with a 500ms delay before persisting to localStorage to avoid excessive writes during streaming.

**Sources:** [src/Chat.tsx:54-124]()

## Component Communication Patterns

### Configuration Loading

The frontend fetches available models and tools from the backend at startup:

```mermaid
sequenceDiagram
    participant Chat["Chat.tsx"]
    participant useQuery["useQuery Hook"]
    participant API["/api/configure"]
    participant Backend["Backend Server"]
    
    Chat->>useQuery: "queryKey: ['models']"
    useQuery->>API: "GET /api/configure"
    API->>Backend: "Request config"
    Backend-->>API: "RemoteConfig JSON"
    API-->>useQuery: "Cache response"
    useQuery-->>Chat: "configQuery.data"
    
    Chat->>Chat: "Set default model<br/>from config.models[0]"
    Chat->>Chat: "Filter availableTools<br/>based on model"
```

The `RemoteConfig` interface defines the configuration structure:

- `models`: Array of `ModelConfig` with `id`, `name`, and `builtinTools`
- `builtinTools`: Array of `BuiltinTool` with `name` and `id`

**Sources:** [src/Chat.tsx:32-52](), [src/Chat.tsx:63-72]()

### Conversation Persistence

Conversations are stored in localStorage using two mechanisms:

1. **Message Storage**: Full message arrays stored by conversation ID
2. **Conversation Index**: List of conversations with metadata in `conversationIds` key

```mermaid
graph TB
    subgraph "localStorage Keys"
        conversationIds["conversationIds<br/>Array of ConversationEntry"]
        conv1["/{nanoid}<br/>Message array"]
        conv2["/{nanoid}<br/>Message array"]
        conv3["/{nanoid}<br/>Message array"]
    end
    
    subgraph "ConversationEntry Structure"
        entry_structure["id: string<br/>firstMessage: string<br/>timestamp: number"]
    end
    
    conversationIds --> entry_structure
    conversationIds -.->|"references"| conv1
    conversationIds -.->|"references"| conv2
    conversationIds -.->|"references"| conv3
```

When starting a new conversation, the system:
1. Generates a new conversation ID using `nanoid()`
2. Updates the URL to `/{conversationId}`
3. Saves a `ConversationEntry` to the `conversationIds` array
4. Dispatches a `local-storage-change` event for sidebar updates

**Sources:** [src/Chat.tsx:86-112](), [src/Chat.tsx:264-279]()

## Key Hooks and Utilities

### useChat Hook Integration

The `useChat` hook from `@ai-sdk/react` provides the core chat functionality:

```typescript
const { messages, sendMessage, status, setMessages, regenerate, error } = useChat()
```

Key methods and properties:
- `messages`: Array of message objects with `id`, `role`, and `parts`
- `sendMessage(text, options)`: Sends a message with custom body parameters
- `status`: Current state (`'idle'`, `'submitted'`, `'streaming'`, `'error'`)
- `setMessages()`: Directly set the message array (used for localStorage loading)
- `regenerate({ messageId })`: Regenerate a specific message
- `error`: Error object if request fails

**Sources:** [src/Chat.tsx:58]()

### useConversationIdFromUrl Hook

Custom hook that manages the conversation ID based on URL pathname:

```typescript
const [conversationId, setConversationId] = useConversationIdFromUrl()
```

This hook synchronizes the conversation state with the browser URL, enabling:
- Direct linking to conversations
- Browser back/forward navigation
- URL-based conversation loading

**Sources:** [src/Chat.tsx:60]()

## Component Structure Deep Dive

### Chat Component Responsibilities

The `Chat` component ([src/Chat.tsx:54-258]()) serves as the main orchestrator with these responsibilities:

1. **State Management**: Manages input, model selection, enabled tools, and messages
2. **Configuration Loading**: Fetches models and tools via `useQuery`
3. **Message Persistence**: Saves messages to localStorage with throttling
4. **Form Handling**: Processes user submissions and creates new conversations
5. **Rendering**: Composes UI from sub-components (`Conversation`, `PromptInput`, `Part`)

### Message Rendering with Part Component

The `Part` component handles rendering different message part types. Each message can contain multiple parts:

```mermaid
graph TD
    Message["Message Object"]
    
    Message --> UserPart["role: 'user'<br/>→ UserMessage"]
    Message --> AssistantPart["role: 'assistant'"]
    
    AssistantPart --> TextPart["type: 'text'<br/>→ AssistantMessage"]
    AssistantPart --> ToolCallPart["type: 'tool-call'<br/>→ ToolCall"]
    AssistantPart --> ToolResultPart["type: 'tool-result'<br/>→ ToolCall"]
    AssistantPart --> ReasoningPart["type: 'reasoning'<br/>→ Reasoning"]
    AssistantPart --> SourcePart["type: 'source-url'<br/>→ Sources"]
```

**Sources:** [src/Chat.tsx:139-164]()

## Subsection Overview

This document provides a high-level overview of frontend development. For detailed information on specific topics:

- **Build System Configuration**: See [Build System](#4.1) for Vite configuration, TypeScript setup, and build optimization
- **Main Chat Interface**: See [Main Chat Interface](#4.2) for detailed explanation of the Chat component implementation
- **UI Component Library**: See [UI Component Library](#4.3) for documentation of reusable components and patterns
- **Styling & Theming**: See [Styling & Theming](#4.4) for TailwindCSS configuration, theme system, and CSS utilities
- **State Management**: See [State Management](#4.5) for in-depth coverage of state management patterns and hooks

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package.json](package.json)
- [src/components/ai-elements/reasoning.tsx](src/components/ai-elements/reasoning.tsx)
- [tsconfig.json](tsconfig.json)
- [vite.config.ts](vite.config.ts)

</details>



This document covers the frontend build system configuration, including Vite setup, TypeScript configuration, and the development/production build workflows. For information about the CI/CD build process and deployment pipeline, see [Build Process](#7.1). For dependency management details, see [Dependency Management](#6.3).

---

## Overview

The frontend build system is built around **Vite 7**, a modern build tool that provides fast development server with hot module replacement (HMR) and optimized production builds. The system is configured to support React 19 with TypeScript, TailwindCSS integration, and automatic proxying of API requests to the backend during development.

### Key Technologies

| Technology | Version | Purpose |
|-----------|---------|---------|
| Vite | 7.2.6 | Build tool and development server |
| TypeScript | 5.8.3 | Type safety and IDE support |
| pnpm | 10.27.0 | Package manager |
| @vitejs/plugin-react | 5.1.1 | React Fast Refresh support |
| @tailwindcss/vite | 4.1.17 | TailwindCSS integration |
| vite-tsconfig-paths | 5.1.4 | TypeScript path mapping support |

**Sources:** [package.json:1-96](), [vite.config.ts:1-26]()

---

## Build System Architecture

```mermaid
graph TB
    subgraph "Source Files"
        TS["TypeScript Files<br/>src/**/*.tsx, *.ts"]
        CSS["CSS Files<br/>src/**/*.css"]
        Assets["Static Assets<br/>public/"]
    end
    
    subgraph "Build Configuration"
        ViteConfig["vite.config.ts<br/>Build & Dev Server"]
        TSConfig["tsconfig.json<br/>TypeScript Settings"]
        PackageJSON["package.json<br/>Scripts & Dependencies"]
    end
    
    subgraph "Vite Plugin Chain"
        ReactPlugin["@vitejs/plugin-react<br/>Fast Refresh"]
        TailwindPlugin["@tailwindcss/vite<br/>CSS Processing"]
        PathsPlugin["vite-tsconfig-paths<br/>Path Resolution"]
    end
    
    subgraph "Development Mode"
        DevServer["Vite Dev Server<br/>Port 5173"]
        APIProxy["API Proxy<br/>/api/* → localhost:38001"]
        HMR["Hot Module Replacement"]
    end
    
    subgraph "Production Mode"
        BuildCmd["vite build<br/>Command"]
        DistOutput["dist/<br/>Optimized Assets"]
        CDNBase["CDN Base URL<br/>cdn.jsdelivr.net"]
    end
    
    TS --> ViteConfig
    CSS --> ViteConfig
    Assets --> ViteConfig
    
    ViteConfig --> ReactPlugin
    ViteConfig --> TailwindPlugin
    ViteConfig --> PathsPlugin
    TSConfig --> ViteConfig
    
    ReactPlugin --> DevServer
    TailwindPlugin --> DevServer
    PathsPlugin --> DevServer
    
    DevServer --> APIProxy
    DevServer --> HMR
    
    ReactPlugin --> BuildCmd
    TailwindPlugin --> BuildCmd
    PathsPlugin --> BuildCmd
    
    BuildCmd --> DistOutput
    DistOutput --> CDNBase
```

**Sources:** [vite.config.ts:1-26](), [tsconfig.json:1-30](), [package.json:1-96]()

---

## Vite Configuration

The Vite configuration is defined in [vite.config.ts:1-26]() and varies between development and production builds based on the `command` parameter.

### Plugin Configuration

Three plugins are configured in the build pipeline [vite.config.ts:12]():

```mermaid
graph LR
    Input["Source Code"] --> React["react()<br/>JSX Transform & HMR"]
    React --> Tailwind["tailwindcss()<br/>CSS Processing"]
    Tailwind --> Paths["tsconfigPaths()<br/>Path Aliases"]
    Paths --> Output["Transformed Code"]
```

1. **`@vitejs/plugin-react`**: Enables React Fast Refresh for instant HMR and handles JSX transformation
2. **`@tailwindcss/vite`**: Integrates TailwindCSS v4 for utility-first styling
3. **`vite-tsconfig-paths`**: Resolves TypeScript path aliases (e.g., `@/*` → `./src/*`)

**Sources:** [vite.config.ts:12]()

### Base URL Configuration

The `base` configuration differs between development and production [vite.config.ts:13]():

| Mode | Base URL | Purpose |
|------|----------|---------|
| Development | `""` (empty) | Serves assets from dev server root |
| Production | `https://cdn.jsdelivr.net/npm/@pydantic/ai-chat-ui/dist/` | References assets from npm package via CDN |

This allows the built package to be published to npm and served via jsDelivr CDN without requiring separate hosting infrastructure.

**Sources:** [vite.config.ts:13]()

### Development Server Configuration

The dev server is configured with API request proxying [vite.config.ts:17-24]():

```mermaid
graph LR
    Browser["Browser<br/>localhost:5173"] -->|"/api/*"| Proxy["Vite Proxy"]
    Proxy -->|"Forward"| Backend["Python Backend<br/>localhost:38001"]
    Browser -->|"All other requests"| ViteDev["Vite Dev Server<br/>Serves React App"]
```

- **Backend Port**: Configurable via `BACKEND_PORT` environment variable, defaults to `38001` [vite.config.ts:8]()
- **Proxy Target**: All `/api` requests are forwarded to `http://localhost:${BACKEND_PORT}/` [vite.config.ts:19-20]()
- **Change Origin**: Set to `true` to modify the origin header for proper CORS handling [vite.config.ts:21]()

**Sources:** [vite.config.ts:8-24](), [package.json:21]()

### Build Output Configuration

Production builds are configured to output to specific directories [vite.config.ts:14-16]():

- **Assets Directory**: `dist/assets/` - Contains all static assets (JS, CSS, images)
- **Output Structure**: All compiled code and assets go into the `dist/` folder, which is the only directory published to npm [package.json:26-28]()

**Sources:** [vite.config.ts:14-16](), [package.json:26-28]()

---

## TypeScript Configuration

The TypeScript compiler is configured in [tsconfig.json:1-30]() with settings optimized for modern React development with Vite.

### Compiler Options

```mermaid
graph TB
    subgraph "Language & Module System"
        Target["target: ES2022"]
        Module["module: ESNext"]
        Lib["lib: ES2022, DOM"]
    end
    
    subgraph "Bundler Mode"
        Resolution["moduleResolution: bundler"]
        Verbatim["verbatimModuleSyntax: true"]
        NoEmit["noEmit: true"]
    end
    
    subgraph "Strict Type Checking"
        Strict["strict: true"]
        UnusedLocals["noUnusedLocals: true"]
        UnusedParams["noUnusedParameters: true"]
        NoFallthrough["noFallthroughCasesInSwitch: true"]
    end
    
    subgraph "React & Paths"
        JSX["jsx: react-jsx"]
        Paths["paths: @/* → ./src/*"]
    end
    
    Target --> Resolution
    Module --> Resolution
    Resolution --> NoEmit
    
    Strict --> UnusedLocals
    UnusedLocals --> UnusedParams
    
    JSX --> Paths
```

**Key Configuration Details:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `target` | `ES2022` | Compiles to modern JavaScript features |
| `module` | `ESNext` | Uses latest ES module syntax |
| `moduleResolution` | `bundler` | Optimized for Vite's bundler |
| `noEmit` | `true` | TypeScript doesn't emit files (Vite handles compilation) |
| `jsx` | `react-jsx` | Uses React 17+ JSX transform (no need to import React) |
| `strict` | `true` | Enables all strict type-checking options |
| `skipLibCheck` | `true` | Skips type checking of declaration files for faster builds |

**Sources:** [tsconfig.json:2-23]()

### Path Aliases

TypeScript path mapping is configured to support the `@/*` alias [tsconfig.json:24-26]():

```typescript
"paths": {
  "@/*": ["./src/*"]
}
```

This allows imports like:
- `import { Chat } from '@/components/chat'` instead of `import { Chat } from '../../../components/chat'`

The `vite-tsconfig-paths` plugin ensures these paths work at runtime [vite.config.ts:12]().

**Sources:** [tsconfig.json:24-26](), [vite.config.ts:4]()

### Included Files

The TypeScript project includes [tsconfig.json:28]():
- `src/` - All source files
- `eslint.config.ts` - ESLint configuration (for type checking)
- `vite.config.ts` - Vite configuration (for type checking)

**Sources:** [tsconfig.json:28]()

---

## Package Scripts

The build system is controlled through npm scripts defined in [package.json:15-25](). These scripts use pnpm as the package manager [package.json:3]().

### Script Reference

```mermaid
graph TB
    subgraph "Development Scripts"
        Dev["pnpm run dev<br/>Start Vite dev server"]
        DevServer["pnpm run dev:server<br/>Start Python backend"]
    end
    
    subgraph "Code Quality Scripts"
        TypeCheck["pnpm run typecheck<br/>TypeScript validation"]
        Lint["pnpm run lint<br/>ESLint check"]
        LintFix["pnpm run lint-fix<br/>ESLint auto-fix"]
        Format["pnpm run format<br/>Prettier formatting"]
    end
    
    subgraph "Build Scripts"
        Build["pnpm run build<br/>Production build"]
        Preview["pnpm run preview<br/>Preview production build"]
    end
    
    subgraph "Setup Scripts"
        Prepare["pnpm prepare<br/>Install git hooks"]
    end
    
    Dev -.->|"Proxies to"| DevServer
    Build --> TypeCheck
    Build --> Preview
```

**Sources:** [package.json:15-25]()

### Development Scripts

| Script | Command | Description |
|--------|---------|-------------|
| `dev` | `BACKEND_PORT=38001 vite` | Starts Vite dev server on port 5173 with backend port configured |
| `dev:server` | `cd agent && uv run uvicorn chatbot.server:app --port 38001` | Starts Python backend server on port 38001 |

Both servers must be running simultaneously for full functionality during development.

**Sources:** [package.json:21-22]()

### Build Scripts

| Script | Command | Description |
|--------|---------|-------------|
| `build` | `tsc -b && vite build` | Runs TypeScript build check, then Vite production build |
| `preview` | `vite preview` | Serves the production build locally for testing |

The build script performs two steps [package.json:23]():
1. **`tsc -b`**: Type checks the entire project (without emitting files)
2. **`vite build`**: Bundles and optimizes code for production

**Sources:** [package.json:23-24]()

### Code Quality Scripts

| Script | Command | Description |
|--------|---------|-------------|
| `typecheck` | `tsc --noEmit` | Type checks without building |
| `lint` | `eslint` | Runs ESLint on all files |
| `lint-fix` | `eslint --fix --quiet` | Auto-fixes ESLint issues |
| `format` | `prettier --write` | Formats files with Prettier |

**Sources:** [package.json:17-20]()

---

## Development vs Production Workflow

### Development Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Vite as Vite Dev Server
    participant TS as TypeScript
    participant React as React Plugin
    participant Backend as Python Backend
    
    Dev->>Vite: pnpm run dev
    Vite->>React: Load React plugin
    Vite->>TS: Configure path aliases
    Vite->>Vite: Start server on :5173
    
    Dev->>Vite: Edit source file
    Vite->>TS: Type check (background)
    Vite->>React: Transform JSX
    Vite->>Dev: HMR update (instant)
    
    Dev->>Vite: Browser request /api/chat
    Vite->>Backend: Proxy to :38001/api/chat
    Backend-->>Vite: Response
    Vite-->>Dev: Response
```

**Development Features:**
- **Instant HMR**: Changes reflect immediately without full page reload
- **API Proxying**: Seamless backend integration via proxy [vite.config.ts:18-23]()
- **Source Maps**: Full debugging support with original TypeScript source
- **Fast Startup**: Vite's on-demand compilation speeds up initial load

**Sources:** [vite.config.ts:1-26](), [package.json:21]()

### Production Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant TSC as TypeScript
    participant Vite as Vite Build
    participant Output as dist/
    participant npm as npm Registry
    participant CDN as jsDelivr CDN
    
    Dev->>TSC: pnpm run build (tsc -b)
    TSC->>TSC: Type check all files
    TSC-->>Dev: ✓ No errors
    
    Dev->>Vite: vite build
    Vite->>Vite: Bundle & optimize
    Vite->>Vite: Minify JS/CSS
    Vite->>Vite: Set base URL to CDN
    Vite->>Output: Write dist/assets/*
    
    Dev->>npm: Publish package
    npm->>CDN: Package available
    CDN-->>Dev: Hosted at cdn.jsdelivr.net
```

**Production Features:**
- **Type Safety**: Build fails if TypeScript errors exist [package.json:23]()
- **Optimized Bundles**: Code splitting, tree shaking, minification
- **CDN Integration**: Assets reference absolute CDN URLs [vite.config.ts:13]()
- **Asset Hashing**: All assets have content hashes for cache busting

**Sources:** [vite.config.ts:13-16](), [package.json:23]()

---

## Build Output Structure

The production build generates the following directory structure:

```
dist/
├── assets/
│   ├── index-[hash].js       # Main application bundle
│   ├── index-[hash].css      # Compiled styles
│   └── [asset]-[hash].[ext]  # Other static assets
├── index.html                # Entry HTML file
└── vite.svg                  # Favicon
```

**Key Points:**
- Only the `dist/` directory is published to npm [package.json:26-28]()
- All assets include content hashes for cache invalidation
- The `assets/` subdirectory is configured in [vite.config.ts:15]()
- HTML file imports reference the CDN base URL for all assets

**Sources:** [vite.config.ts:14-16](), [package.json:26-28](), [.gitignore:11]()

---

## Environment Variables

The build system uses environment variables for configuration:

| Variable | Default | Usage | Defined In |
|----------|---------|-------|------------|
| `BACKEND_PORT` | `38001` | Backend server port for API proxy | [vite.config.ts:8]() |

During development, this can be overridden:
```bash
BACKEND_PORT=8000 pnpm run dev
```

**Sources:** [vite.config.ts:8](), [package.json:21]()

---

## Integration Points

### TypeScript Path Resolution

```mermaid
graph LR
    Import["import from '@/components'"]
    TSConfig["tsconfig.json<br/>paths: @/* → ./src/*"]
    VitePlugin["vite-tsconfig-paths<br/>Runtime resolution"]
    Resolved["Resolved to<br/>./src/components"]
    
    Import --> TSConfig
    TSConfig --> VitePlugin
    VitePlugin --> Resolved
```

The path alias system requires coordination between:
1. **TypeScript**: Defines aliases in `tsconfig.json` [tsconfig.json:24-26]()
2. **Vite Plugin**: `vite-tsconfig-paths` makes aliases work at runtime [vite.config.ts:4]()
3. **Build Process**: Vite resolves aliases during bundling

**Sources:** [tsconfig.json:24-26](), [vite.config.ts:4]()

### CDN Deployment

The build system is configured for npm package deployment to jsDelivr CDN:

```mermaid
graph LR
    Build["vite build"] -->|"base URL set"| Output["dist/"]
    Output -->|"files field"| Package["npm package"]
    Package -->|"published"| Registry["npm registry"]
    Registry -->|"auto-synced"| CDN["jsDelivr CDN"]
    Browser["Browser"] -->|"loads"| CDN
```

1. **Build Time**: Base URL set to CDN path [vite.config.ts:13]()
2. **Package Time**: Only `dist/` included via files field [package.json:26-28]()
3. **Publish Time**: Package published with provenance [package.json:9-12]()
4. **Runtime**: Assets loaded from CDN

**Sources:** [vite.config.ts:13](), [package.json:9-12](), [package.json:26-28]()

---

# Page: Main Chat Interface

# Main Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package.json](package.json)
- [src/App.tsx](src/App.tsx)
- [src/Chat.tsx](src/Chat.tsx)

</details>



## Purpose and Scope

The Main Chat Interface is the core user-facing component of the application, implemented in the `Chat` component. This page documents how the chat interface manages user interactions, handles message streaming, persists conversations, and integrates with the backend AI agent.

For information about the UI component library used within the chat interface (dialogs, tooltips, etc.), see [UI Component Library](#4.3). For details on the overall state management patterns, see [State Management](#4.5). For backend integration details, see [Pydantic AI Agent](#5.2).

**Sources:** [src/Chat.tsx:1-280]()

---

## Component Overview

The `Chat` component serves as the central hub for user interaction with the AI agent. It orchestrates message display, user input, model selection, tool configuration, and conversation persistence.

```mermaid
graph TB
    Chat["Chat Component<br/>(src/Chat.tsx)"]
    
    subgraph "Core Hooks"
        useChat["useChat<br/>@ai-sdk/react"]
        useQuery["useQuery<br/>React Query"]
        useConversationId["useConversationIdFromUrl"]
    end
    
    subgraph "Local State"
        input["input: string"]
        model["model: string"]
        enabledTools["enabledTools: string[]"]
    end
    
    subgraph "Remote Data"
        configAPI["/api/configure<br/>RemoteConfig"]
        chatAPI["/api/chat<br/>Message Stream"]
    end
    
    subgraph "Persistence"
        localStorage["localStorage<br/>Conversation History"]
        urlState["URL pathname<br/>Conversation ID"]
    end
    
    subgraph "UI Components"
        Conversation["Conversation<br/>Message Display"]
        PromptInput["PromptInput<br/>User Input"]
        Part["Part<br/>Message Renderer"]
    end
    
    Chat --> useChat
    Chat --> useQuery
    Chat --> useConversationId
    
    Chat --> input
    Chat --> model
    Chat --> enabledTools
    
    useQuery --> configAPI
    useChat --> chatAPI
    
    Chat --> localStorage
    Chat --> urlState
    
    Chat --> Conversation
    Chat --> PromptInput
    Conversation --> Part
    
    useChat -.->|"messages[]"| Conversation
    PromptInput -.->|"submit"| useChat
```

**Sources:** [src/Chat.tsx:54-280](), [src/App.tsx:1-34]()

---

## Core State and Hooks

The `Chat` component manages state through a combination of React hooks and external libraries.

### State Variables

| Variable | Type | Purpose | Source |
|----------|------|---------|--------|
| `input` | `string` | Current textarea input value | `useState` |
| `model` | `string` | Selected LLM model ID | `useState` |
| `enabledTools` | `string[]` | Active builtin tool IDs | `useState` |
| `messages` | `Message[]` | Chat message history | `useChat` hook |
| `status` | `ChatStatus` | Current chat state | `useChat` hook |
| `conversationId` | `string` | Current conversation URL path | `useConversationIdFromUrl` |

**Sources:** [src/Chat.tsx:55-61]()

### Primary Hooks

```mermaid
graph LR
    subgraph "useChat Hook"
        useChatHook["useChat()"]
        messages["messages"]
        sendMessage["sendMessage()"]
        setMessages["setMessages()"]
        regenerate["regenerate()"]
        status["status"]
        error["error"]
    end
    
    subgraph "useQuery Hook"
        useQueryHook["useQuery()"]
        configData["configQuery.data"]
        queryFn["queryFn: getModels"]
        queryKey["queryKey: ['models']"]
    end
    
    subgraph "useConversationIdFromUrl"
        urlHook["useConversationIdFromUrl()"]
        conversationId["conversationId"]
        setConversationId["setConversationId()"]
    end
    
    useChatHook --> messages
    useChatHook --> sendMessage
    useChatHook --> setMessages
    useChatHook --> regenerate
    useChatHook --> status
    useChatHook --> error
    
    useQueryHook --> configData
    useQueryHook --> queryFn
    useQueryHook --> queryKey
    
    urlHook --> conversationId
    urlHook --> setConversationId
    
    queryFn -->|"GET /api/configure"| configData
```

**Sources:** [src/Chat.tsx:20](), [src/Chat.tsx:24-26](), [src/Chat.tsx:58-66]()

---

## Configuration and Setup

### Model and Tool Configuration

The component fetches available models and tools from the backend on mount via the `getModels` function and `useQuery` hook.

```mermaid
sequenceDiagram
    participant Chat as "Chat Component"
    participant RQ as "React Query"
    participant API as "/api/configure"
    
    Chat->>RQ: useQuery({queryKey: ['models']})
    RQ->>API: GET /api/configure
    API-->>RQ: RemoteConfig {models[], builtinTools[]}
    RQ-->>Chat: configQuery.data
    
    Chat->>Chat: setModel(data.models[0].id)
    Chat->>Chat: Compute availableTools
```

#### RemoteConfig Interface

The backend returns configuration in the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `models` | `ModelConfig[]` | Available LLM models |
| `builtinTools` | `BuiltinTool[]` | Available tools for agent |

**ModelConfig Structure:**
- `id: string` - Model identifier
- `name: string` - Display name
- `builtinTools: string[]` - Tool IDs available for this model

**BuiltinTool Structure:**
- `name: string` - Display name
- `id: string` - Tool identifier

**Sources:** [src/Chat.tsx:32-52](), [src/Chat.tsx:63-72](), [src/Chat.tsx:126-129]()

---

## Message Submission Flow

### Submit Handler

When a user submits a message, the `handleSubmit` function orchestrates conversation creation, URL management, and message sending.

```mermaid
flowchart TD
    Start["User submits form<br/>(handleSubmit)"] --> CheckInput{"input.trim()?"}
    CheckInput -->|No| End["Return"]
    CheckInput -->|Yes| CheckPath{"pathname === '/'?"}
    
    CheckPath -->|Yes| NewConv["Generate new conversation ID<br/>nanoid()"]
    NewConv --> SaveEntry["saveConversationEntryInLocalStorage<br/>(id, input)"]
    SaveEntry --> UpdateURL["window.history.pushState<br/>(new path)"]
    UpdateURL --> SetID["setConversationId(newId)"]
    
    CheckPath -->|No| SendMsg
    SetID --> SendMsg["sendMessage({text: input}, {body})"]
    
    SendMsg --> ClearInput["setInput('')"]
    ClearInput --> End
    
    subgraph "body payload"
        ModelParam["model: string"]
        ToolsParam["builtinTools: string[]"]
    end
    
    SendMsg -.->|includes| ModelParam
    SendMsg -.->|includes| ToolsParam
```

**Key Operations:**

1. **New Conversation Detection** - If pathname is `/`, generate a new conversation ID using `nanoid()`
2. **Conversation Entry Creation** - Save to `localStorage` with truncated first message (max 30 chars)
3. **URL Update** - Push new pathname to browser history
4. **Message Dispatch** - Call `sendMessage` with user input, selected model, and enabled tools
5. **Input Clear** - Reset textarea to empty string

**Sources:** [src/Chat.tsx:86-112](), [src/Chat.tsx:264-279]()

### Message Body Structure

The `sendMessage` function receives a body payload containing:

```typescript
{
  model: string,           // Selected model ID
  builtinTools: string[]   // Array of enabled tool IDs
}
```

**Sources:** [src/Chat.tsx:102-106]()

---

## Conversation Persistence

### localStorage Integration

The component implements a two-tier localStorage strategy for conversation management.

```mermaid
graph TB
    subgraph "localStorage Keys"
        ConvIds["conversationIds<br/>ConversationEntry[]"]
        ConvData["/{conversationId}<br/>Message[]"]
    end
    
    subgraph "ConversationEntry"
        EntryId["id: string"]
        FirstMsg["firstMessage: string"]
        Timestamp["timestamp: number"]
    end
    
    subgraph "Operations"
        Save["Throttled Save<br/>useThrottle(messages, 500)"]
        Load["Load on Mount<br/>useLayoutEffect"]
        NewConv["New Conversation<br/>saveConversationEntryInLocalStorage"]
    end
    
    Save -->|"setItem(conversationId)"| ConvData
    Load -->|"getItem(conversationId)"| ConvData
    NewConv -->|"unshift entry"| ConvIds
    
    ConvIds --> EntryId
    ConvIds --> FirstMsg
    ConvIds --> Timestamp
```

#### Throttled Message Persistence

Messages are saved to localStorage with a 500ms throttle to prevent excessive writes during rapid streaming updates:

**Sources:** [src/Chat.tsx:59](), [src/Chat.tsx:114-118]()

#### Conversation List Persistence

When a new conversation is created, an entry is added to the `conversationIds` list with:
- Full conversation ID
- First message truncated to 30 characters
- Unix timestamp

A custom `local-storage-change` event is dispatched to notify the sidebar to update.

**Sources:** [src/Chat.tsx:264-279]()

---

## URL-Based Conversation Routing

The component uses URL pathname as the conversation identifier.

### Conversation Loading Logic

```mermaid
flowchart TD
    Effect["useLayoutEffect<br/>(conversationId change)"] --> CheckRoot{"conversationId === '/'?"}
    
    CheckRoot -->|Yes| ClearMsgs["setMessages([])"]
    CheckRoot -->|No| GetStorage["localStorage.getItem<br/>(conversationId)"]
    
    GetStorage --> HasData{"Data exists?"}
    HasData -->|Yes| Parse["JSON.parse(data)"]
    Parse --> LoadMsgs["setMessages(parsed)"]
    HasData -->|No| NoOp["No operation"]
    
    ClearMsgs --> Focus
    LoadMsgs --> Focus
    NoOp --> Focus["textareaRef.current?.focus()"]
```

**Behavior:**
- **Root path (`/`)**: Displays empty state for new conversation
- **Conversation path (e.g., `/abc123`)**: Loads messages from localStorage
- **Missing data**: Renders nothing (early return) until data loads

**Sources:** [src/Chat.tsx:74-84](), [src/Chat.tsx:131-133]()

---

## Message Rendering and Regeneration

### Message Display Structure

The component maps through messages and renders each with its associated parts:

```mermaid
graph TB
    Messages["messages.map(message)"] --> CheckSources{"Has source-url parts?"}
    
    CheckSources -->|Yes| Sources["Sources Component<br/>SourcesTrigger + SourcesContent"]
    CheckSources -->|No| PartMap
    
    Sources --> PartMap["message.parts.map(part)"]
    
    PartMap --> Part["Part Component<br/>Renders individual message part"]
    
    Part -->|Props| PartProps["part, message, status,<br/>index, regen, lastMessage"]
    
    subgraph "Part Types"
        TextPart["text"]
        ToolCallPart["tool-call"]
        ToolResultPart["tool-result"]
        SourceURL["source-url"]
    end
    
    Part --> TextPart
    Part --> ToolCallPart
    Part --> ToolResultPart
    Part --> SourceURL
```

**Sources:** [src/Chat.tsx:139-166]()

### Regeneration Functionality

The `regen` function allows regenerating the last assistant message:

```typescript
function regen(messageId: string) {
  regenerate({ messageId }).catch((error: unknown) => {
    console.error('Error regenerating message:', error)
  })
}
```

This function is passed to `Part` components, which can trigger regeneration for the last message.

**Sources:** [src/Chat.tsx:120-124]()

---

## Component Layout Structure

The `Chat` component renders two main sections:

### Layout Hierarchy

```mermaid
graph TB
    Root["Fragment <>"]
    
    Root --> Conv["Conversation<br/>(scrollable container)"]
    Root --> InputArea["Sticky bottom input area"]
    
    Conv --> ConvContent["ConversationContent"]
    Conv --> ScrollBtn["ConversationScrollButton"]
    
    ConvContent --> MsgLoop["messages.map() loop"]
    ConvContent --> Loader["Loader<br/>(when status='submitted')"]
    ConvContent --> ErrorDisplay["Error display<br/>(when status='error')"]
    
    InputArea --> PromptInput["PromptInput<br/>(form wrapper)"]
    
    PromptInput --> Textarea["PromptInputTextarea"]
    PromptInput --> Toolbar["PromptInputToolbar"]
    
    Toolbar --> Tools["PromptInputTools"]
    Toolbar --> Submit["PromptInputSubmit"]
    
    Tools --> ToolDropdown["DropdownMenu<br/>(tool toggles)"]
    Tools --> ModelSelect["PromptInputModelSelect<br/>(model picker)"]
```

**Sources:** [src/Chat.tsx:136-257]()

### Tool Selection UI

Available tools are displayed in a dropdown menu with toggle switches:

**Key Features:**
- Only shows tools enabled for the selected model
- Computes `availableTools` by filtering `builtinTools` against model's `builtinTools` array
- Each tool has a switch that updates `enabledTools` state array
- Uses tool icon helper from `getToolIcon` utility

**Sources:** [src/Chat.tsx:126-129](), [src/Chat.tsx:189-230]()

### Model Selection UI

The model selector is rendered only when configuration data is loaded:

**Component Hierarchy:**
- `PromptInputModelSelect` - Container with value/onChange
- `PromptInputModelSelectTrigger` - Button trigger
- `PromptInputModelSelectValue` - Display current selection
- `PromptInputModelSelectContent` - Dropdown menu
- `PromptInputModelSelectItem` - Individual model options

**Sources:** [src/Chat.tsx:232-250]()

---

## Status Handling

The component responds to different chat statuses from the `useChat` hook:

| Status | UI Behavior |
|--------|-------------|
| `'submitted'` | Displays `Loader` component |
| `'error'` | Shows error message in destructive styled banner |
| Normal | Displays messages and input normally |

**Error Display Format:**
```tsx
<div className="px-4 py-3 mx-4 my-2 bg-destructive/10 border border-destructive/20 rounded-md text-destructive text-sm">
  <strong>Error:</strong> {error.message}
</div>
```

**Sources:** [src/Chat.tsx:167-172]()

---

## Integration with Parent Application

The `Chat` component is mounted within the `App` component, which provides necessary context providers:

```mermaid
graph TB
    App["App Component<br/>(src/App.tsx)"]
    
    App --> QueryProvider["QueryClientProvider<br/>React Query context"]
    App --> ThemeProvider["ThemeProvider<br/>Theme context"]
    App --> SidebarProvider["SidebarProvider<br/>Sidebar state"]
    
    QueryProvider --> Layout["Layout Container"]
    ThemeProvider --> Layout
    SidebarProvider --> Sidebar["AppSidebar"]
    SidebarProvider --> Layout
    
    Layout --> Chat["Chat Component"]
    
    Sidebar -.->|"Reads"| LocalStorage["localStorage<br/>conversationIds"]
    Chat -.->|"Writes"| LocalStorage
```

The `Chat` component receives:
- **React Query context** for API data fetching
- **Theme context** for dark/light mode
- **Sidebar context** for sidebar state management

**Sources:** [src/App.tsx:8-34]()

---

# Page: UI Component Library

# UI Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ai-elements/reasoning.tsx](src/components/ai-elements/reasoning.tsx)
- [src/components/ai-elements/tool.tsx](src/components/ai-elements/tool.tsx)
- [src/components/app-sidebar.tsx](src/components/app-sidebar.tsx)
- [src/components/ui/dialog.tsx](src/components/ui/dialog.tsx)
- [src/components/ui/sonner.tsx](src/components/ui/sonner.tsx)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document covers the reusable UI components used throughout the Pydantic AI Chat UI application. These components provide the foundational building blocks for the chat interface, including dialogs, notifications, AI reasoning displays, tool visualizations, and the conversation sidebar.

The components are built on top of [Radix UI](https://www.radix-ui.com/) primitives for accessibility and composability, styled with TailwindCSS. For information about the overall styling system, see [Styling & Theming](#4.4). For the main chat interface that uses these components, see [Main Chat Interface](#4.2).

---

## Component Architecture

The component library is organized into two main categories:

| Category | Path | Purpose |
|----------|------|---------|
| **UI Primitives** | `src/components/ui/` | Generic, reusable components based on Radix UI primitives |
| **AI Elements** | `src/components/ai-elements/` | Domain-specific components for AI interactions |
| **Application Components** | `src/components/` | Top-level application components |

### Component Hierarchy

```mermaid
graph TB
    subgraph "Radix UI Primitives"
        RadixDialog["@radix-ui/react-dialog"]
        RadixCollapsible["@radix-ui/react-collapsible"]
        RadixSidebar["@/components/ui/sidebar"]
    end
    
    subgraph "UI Primitives Layer"
        Dialog["Dialog"]
        Collapsible["Collapsible"]
        SidebarPrimitive["Sidebar"]
        Sonner["Toaster (Sonner)"]
    end
    
    subgraph "AI Elements Layer"
        Reasoning["Reasoning"]
        Tool["Tool"]
        ReasoningTrigger["ReasoningTrigger"]
        ReasoningContent["ReasoningContent"]
        ToolHeader["ToolHeader"]
        ToolContent["ToolContent"]
        ToolInput["ToolInput"]
        ToolOutput["ToolOutput"]
    end
    
    subgraph "Application Components"
        AppSidebar["AppSidebar"]
        Chat["Chat"]
    end
    
    RadixDialog --> Dialog
    RadixCollapsible --> Collapsible
    RadixSidebar --> SidebarPrimitive
    
    Dialog --> AppSidebar
    Collapsible --> Reasoning
    Collapsible --> Tool
    SidebarPrimitive --> AppSidebar
    
    Reasoning --> ReasoningTrigger
    Reasoning --> ReasoningContent
    Tool --> ToolHeader
    Tool --> ToolContent
    ToolContent --> ToolInput
    ToolContent --> ToolOutput
    
    Reasoning --> Chat
    Tool --> Chat
    AppSidebar --> Chat
    Sonner -.-> Chat
```

**Sources:** [src/components/ui/dialog.tsx](), [src/components/ui/collapsible.tsx](), [src/components/ai-elements/reasoning.tsx](), [src/components/ai-elements/tool.tsx](), [src/components/app-sidebar.tsx]()

---

## Dialog System

The Dialog component provides modal overlays for user interactions. It wraps `@radix-ui/react-dialog` with custom styling and behavior.

### Component Structure

```mermaid
graph LR
    Dialog["Dialog<br/>(Root)"] --> DialogTrigger["DialogTrigger"]
    Dialog --> DialogPortal["DialogPortal"]
    DialogPortal --> DialogOverlay["DialogOverlay"]
    DialogPortal --> DialogContent["DialogContent"]
    DialogContent --> DialogHeader["DialogHeader"]
    DialogContent --> DialogClose["DialogClose"]
    DialogContent --> DialogFooter["DialogFooter"]
    DialogHeader --> DialogTitle["DialogTitle"]
    DialogHeader --> DialogDescription["DialogDescription"]
```

### Key Components

| Component | Purpose | File Location |
|-----------|---------|---------------|
| `Dialog` | Root component managing dialog state | [src/components/ui/dialog.tsx:7-9]() |
| `DialogTrigger` | Element that opens the dialog | [src/components/ui/dialog.tsx:11-13]() |
| `DialogContent` | Main dialog content container with overlay | [src/components/ui/dialog.tsx:36-68]() |
| `DialogHeader` | Header section with title/description | [src/components/ui/dialog.tsx:70-78]() |
| `DialogFooter` | Footer section for actions | [src/components/ui/dialog.tsx:80-88]() |
| `DialogTitle` | Accessible dialog title | [src/components/ui/dialog.tsx:90-98]() |
| `DialogDescription` | Accessible dialog description | [src/components/ui/dialog.tsx:100-108]() |

### Usage Example

The AppSidebar uses Dialog for conversation deletion confirmation:

```mermaid
sequenceDiagram
    participant User
    participant DeleteButton
    participant Dialog
    participant Handler
    participant LocalStorage
    
    User->>DeleteButton: Click delete icon
    DeleteButton->>Handler: handleDeleteClick(conversation)
    Handler->>Dialog: setDeleteDialogOpen(true)
    Dialog->>User: Show confirmation modal
    User->>Dialog: Click "Delete" button
    Dialog->>Handler: handleConfirmDelete()
    Handler->>LocalStorage: deleteConversation()
    Handler->>Dialog: setDeleteDialogOpen(false)
```

The dialog implementation includes a `showCloseButton` prop (defaulting to `true`) that controls whether the X close button appears [src/components/ui/dialog.tsx:39]().

**Sources:** [src/components/ui/dialog.tsx](), [src/components/app-sidebar.tsx:195-224]()

---

## Toast Notifications (Toaster)

The Toaster component provides non-blocking notifications using the Sonner library, integrated with the application's theme system.

### Configuration

The `Toaster` component is configured with custom icons and CSS variables:

| Feature | Implementation | Location |
|---------|---------------|----------|
| **Theme Integration** | Uses `next-themes` for light/dark mode | [src/components/ui/sonner.tsx:7]() |
| **Custom Icons** | Lucide icons for success, info, warning, error, loading | [src/components/ui/sonner.tsx:13-19]() |
| **CSS Variables** | Maps to design system tokens | [src/components/ui/sonner.tsx:20-27]() |

### Icon Mapping

```mermaid
graph LR
    Success["success"] --> CircleCheckIcon["CircleCheckIcon"]
    Info["info"] --> InfoIcon["InfoIcon"]
    Warning["warning"] --> TriangleAlertIcon["TriangleAlertIcon"]
    Error["error"] --> OctagonXIcon["OctagonXIcon"]
    Loading["loading"] --> Loader2Icon["Loader2Icon<br/>(animated)"]
```

### CSS Variable Mapping

The Toaster component maps Sonner's CSS variables to the application's design system:

| Sonner Variable | Application Variable |
|-----------------|---------------------|
| `--normal-bg` | `var(--popover)` |
| `--normal-text` | `var(--popover-foreground)` |
| `--normal-border` | `var(--border)` |
| `--border-radius` | `var(--radius)` |

**Sources:** [src/components/ui/sonner.tsx]()

---

## Reasoning Display

The Reasoning component displays AI thought processes in a collapsible format, showing how long the AI spent "thinking" and the reasoning text.

### Component Composition

```mermaid
graph TB
    Reasoning["Reasoning<br/>(Collapsible wrapper)"] --> ReasoningContext["ReasoningContext<br/>(Context Provider)"]
    Reasoning --> ReasoningTrigger["ReasoningTrigger<br/>(Clickable header)"]
    Reasoning --> ReasoningContent["ReasoningContent<br/>(Collapsible content)"]
    ReasoningContent --> Response["Response<br/>(Markdown renderer)"]
    
    ReasoningTrigger --> BrainIcon["BrainIcon"]
    ReasoningTrigger --> ChevronDownIcon["ChevronDownIcon<br/>(rotates on toggle)"]
```

### Context and State Management

The `ReasoningContext` provides shared state across child components:

| Context Value | Type | Purpose |
|---------------|------|---------|
| `isStreaming` | `boolean` | Whether reasoning is currently streaming |
| `isOpen` | `boolean` | Whether the collapsible is expanded |
| `setIsOpen` | `(open: boolean) => void` | Function to control open state |
| `duration` | `number` | Time spent reasoning in seconds |

The component uses `@radix-ui/react-use-controllable-state` for controlled/uncontrolled state management [src/components/ai-elements/reasoning.tsx:49-57]().

### Auto-Close Behavior

```mermaid
stateDiagram-v2
    [*] --> Closed: Initial
    Closed --> Open: isStreaming=true
    Open --> Open: Streaming continues
    Open --> AutoClosing: isStreaming=false
    AutoClosing --> Closed: After 1000ms delay
    Closed --> ManualOpen: User clicks
    ManualOpen --> ManualOpen: No auto-close
```

The component implements auto-close logic:
- Opens automatically when streaming starts
- Closes automatically 1 second after streaming ends (only once)
- User can manually toggle afterwards without auto-closing [src/components/ai-elements/reasoning.tsx:74-87]()

### Duration Tracking

The component tracks reasoning duration by:
1. Recording `startTime` when streaming begins [src/components/ai-elements/reasoning.tsx:66]()
2. Calculating duration when streaming ends: `Math.ceil((Date.now() - startTime) / 1000)` [src/components/ai-elements/reasoning.tsx:69]()
3. Displaying "Thinking..." while streaming or "Thought for N second(s)" when complete [src/components/ai-elements/reasoning.tsx:118-124]()

**Sources:** [src/components/ai-elements/reasoning.tsx]()

---

## Tool Visualization

The Tool component displays AI tool executions, including input parameters and output results, with status indicators.

### Component Architecture

```mermaid
graph TB
    Tool["Tool<br/>(Collapsible wrapper)"] --> ToolHeader["ToolHeader<br/>(Status + trigger)"]
    Tool --> ToolContent["ToolContent<br/>(Collapsible content)"]
    ToolContent --> ToolInput["ToolInput<br/>(Parameters display)"]
    ToolContent --> ToolOutput["ToolOutput<br/>(Results/Errors)"]
    
    ToolHeader --> ToolIcon["getToolIcon()"]
    ToolHeader --> StatusBadge["getStatusBadge()"]
    ToolHeader --> ChevronDownIcon["ChevronDownIcon"]
    
    ToolInput --> CodeBlock["CodeBlock<br/>(JSON formatting)"]
```

### Tool States

The component visualizes four distinct states:

| State | Label | Icon | Meaning |
|-------|-------|------|---------|
| `input-streaming` | "Pending" | `CircleIcon` | Tool input is being received |
| `input-available` | "Running" | `ClockIcon` (pulsing) | Tool has input, executing |
| `output-available` | "Completed" | `CheckCircleIcon` (green) | Tool execution succeeded |
| `output-error` | "Error" | `XCircleIcon` (red) | Tool execution failed |

Implementation: [src/components/ai-elements/tool.tsx:22-42]()

### Tool Header

The `ToolHeader` component extracts the tool ID from the `type` prop (removing the `tool-` prefix) and retrieves the appropriate icon:

```mermaid
graph LR
    TypeProp["type prop<br/>(e.g., 'tool-web_search')"] --> Slice["toolId = type.slice(5)"]
    Slice --> ToolId["toolId<br/>(e.g., 'web_search')"]
    ToolId --> GetIcon["getToolIcon(toolId)"]
    GetIcon --> Icon["Tool-specific icon"]
```

**Sources:** [src/components/ai-elements/tool.tsx:45-47]()

### Input and Output Display

**ToolInput Component:**
- Displays tool parameters as formatted JSON
- Uses `CodeBlock` for syntax highlighting
- Shows "PARAMETERS" header in uppercase [src/components/ai-elements/tool.tsx:77-84]()

**ToolOutput Component:**
- Conditionally renders based on presence of `output` or `errorText`
- Uses destructive styling (red background) for errors
- Shows "ERROR" or "RESULT" header accordingly [src/components/ai-elements/tool.tsx:91-112]()

### Styling States

The component uses conditional styling based on output type:

| Condition | Background | Text Color | Classes |
|-----------|-----------|------------|---------|
| Error | `bg-destructive/10` | `text-destructive` | Destructive theme |
| Success | `bg-muted/50` | `text-foreground` | Muted background |

**Sources:** [src/components/ai-elements/tool.tsx]()

---

## Application Sidebar

The `AppSidebar` component provides conversation navigation and management functionality.

### Component Structure

```mermaid
graph TB
    AppSidebar["AppSidebar"] --> TooltipProvider["TooltipProvider"]
    TooltipProvider --> Sidebar["Sidebar<br/>(collapsible='icon')"]
    Sidebar --> SidebarHeader["SidebarHeader"]
    Sidebar --> SidebarContent["SidebarContent"]
    Sidebar --> SidebarFooter["SidebarFooter"]
    
    SidebarHeader --> SidebarTrigger["SidebarTrigger"]
    SidebarHeader --> Logo["Logo + Title"]
    
    SidebarContent --> SidebarGroup["SidebarGroup"]
    SidebarGroup --> NewConv["New Conversation Button"]
    SidebarGroup --> ConvList["Conversation List"]
    
    ConvList --> SidebarMenuItem["SidebarMenuItem"]
    SidebarMenuItem --> ConvLink["Conversation Link"]
    SidebarMenuItem --> DeleteButton["Delete Button"]
    
    SidebarFooter --> ModeToggle["ModeToggle<br/>(Theme switcher)"]
    
    AppSidebar --> DeleteDialog["Dialog<br/>(Delete confirmation)"]
```

### Local Storage Integration

The sidebar manages conversation history through localStorage:

```mermaid
sequenceDiagram
    participant LS as localStorage
    participant Hook as useConversations
    participant Sidebar as AppSidebar
    participant User
    
    LS->>Hook: Load 'conversationIds' on mount
    Hook->>Sidebar: Render conversation list
    User->>Sidebar: Click conversation link
    Sidebar->>Sidebar: doLocalNavigation()
    Note over Sidebar: Prevents full page reload
    User->>Sidebar: Click delete button
    Sidebar->>LS: Remove conversation
    LS->>Hook: Trigger 'local-storage-change' event
    Hook->>Sidebar: Re-render with updated list
```

### Custom Navigation System

The sidebar implements client-side navigation without full page reloads:

**doLocalNavigation Function:**
1. Checks for modifier keys (Cmd/Ctrl) - allows opening in new tab [src/components/app-sidebar.tsx:66-67]()
2. Extracts pathname from anchor href [src/components/app-sidebar.tsx:69]()
3. Uses `window.history.pushState()` to update URL [src/components/app-sidebar.tsx:70]()
4. Dispatches custom `history-state-changed` event [src/components/app-sidebar.tsx:72]()
5. Prevents default anchor behavior [src/components/app-sidebar.tsx:73]()

### Conversation Management

**Storage Structure:**

| Key | Value Type | Purpose |
|-----|------------|---------|
| `conversationIds` | `ConversationEntry[]` | List of all conversations |
| `{conversationId}` | Message data | Individual conversation messages |

**ConversationEntry Type:**
```typescript
interface ConversationEntry {
  id: string
  firstMessage: string
  timestamp: number
}
```

**Delete Flow:**
1. User clicks delete icon → opens confirmation dialog [src/components/app-sidebar.tsx:104-109]()
2. User confirms → `deleteConversation()` executes [src/components/app-sidebar.tsx:111-118]()
3. Removes conversation from `conversationIds` list [src/components/app-sidebar.tsx:78-85]()
4. Removes conversation messages [src/components/app-sidebar.tsx:88]()
5. Navigates to home if deleted conversation was active [src/components/app-sidebar.tsx:90-95]()
6. Shows success toast notification [src/components/app-sidebar.tsx:116]()

### Event-Driven Updates

The sidebar uses two event listeners for reactivity:

| Event | Trigger | Purpose |
|-------|---------|---------|
| `storage` | Cross-tab changes | Sync across browser tabs [src/components/app-sidebar.tsx:41-45]() |
| `local-storage-change` | Same-tab changes | Update within same tab [src/components/app-sidebar.tsx:47-50]() |

**Sources:** [src/components/app-sidebar.tsx]()

---

## Common Component Patterns

### Radix UI Integration

All UI primitives follow a consistent pattern:

```mermaid
graph LR
    RadixPrimitive["Radix Primitive<br/>(Headless component)"] --> Wrapper["Custom Wrapper<br/>(Styled component)"]
    Wrapper --> TailwindClasses["TailwindCSS classes<br/>+ cn() utility"]
    Wrapper --> DataSlots["data-slot attributes<br/>(for testing)"]
    Wrapper --> Animations["Animation classes<br/>(data-state based)"]
```

**Example Pattern** from Dialog component [src/components/ui/dialog.tsx:23-34]():
1. Import Radix primitive
2. Wrap with custom component function
3. Add `data-slot` attribute for identification
4. Apply Tailwind classes via `cn()` utility
5. Include animation classes based on `data-state`
6. Spread remaining props

### Controllable State Pattern

Components like `Reasoning` use `@radix-ui/react-use-controllable-state` for flexible state management:

```mermaid
stateDiagram-v2
    [*] --> CheckProp: Component renders
    CheckProp --> Controlled: prop provided
    CheckProp --> Uncontrolled: defaultProp used
    Controlled --> OnChange: User interaction
    Uncontrolled --> InternalState: User interaction
    OnChange --> Parent: Notify parent
    InternalState --> Component: Update internal state
```

This pattern allows components to work as both controlled (parent manages state) and uncontrolled (internal state) components [src/components/ai-elements/reasoning.tsx:49-53]().

### Animation and Transitions

Components use data-state-based animations:

| State | Entry Animation | Exit Animation |
|-------|----------------|----------------|
| Opening | `fade-in-0`, `slide-in-from-top-2` | - |
| Closing | - | `fade-out-0`, `slide-out-to-top-2` |

Example: [src/components/ai-elements/tool.tsx:65-67]()

### Context Pattern

AI elements use React Context for state sharing:

```mermaid
graph TB
    ParentComponent["Parent Component<br/>(e.g., Reasoning)"] --> Context["Context Provider<br/>(e.g., ReasoningContext)"]
    Context --> Child1["Child Component 1<br/>(e.g., ReasoningTrigger)"]
    Context --> Child2["Child Component 2<br/>(e.g., ReasoningContent)"]
    
    Child1 --> useContext["useContext hook"]
    Child2 --> useContext
    useContext --> ContextValue["Shared state<br/>(isOpen, duration, etc.)"]
```

This pattern ensures consistent state access across component hierarchy [src/components/ai-elements/reasoning.tsx:9-24]().

**Sources:** [src/components/ui/dialog.tsx](), [src/components/ui/collapsible.tsx](), [src/components/ai-elements/reasoning.tsx](), [src/components/ai-elements/tool.tsx]()

---

## TypeScript Configuration

All components benefit from strict TypeScript configuration:

| Setting | Value | Impact on Components |
|---------|-------|---------------------|
| `strict` | `true` | Enforces type safety [tsconfig.json:18]() |
| `noUnusedLocals` | `true` | Prevents unused variables [tsconfig.json:19]() |
| `paths` | `@/* → ./src/*` | Enables clean imports [tsconfig.json:24-26]() |

Components use explicit type definitions for props:
- `ComponentProps<typeof Component>` for extending existing components
- Custom interfaces for component-specific props
- Type exports for consumer usage

**Sources:** [tsconfig.json](), [src/components/ui/dialog.tsx](), [src/components/ai-elements/reasoning.tsx](), [src/components/ai-elements/tool.tsx]()

---

# Page: Styling & Theming

# Styling & Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.prettierrc.json](.prettierrc.json)
- [.zed/settings.json](.zed/settings.json)
- [index.html](index.html)
- [package.json](package.json)
- [src/components/ai-elements/response.tsx](src/components/ai-elements/response.tsx)
- [src/index.css](src/index.css)

</details>



## Purpose and Scope

This page documents the styling and theming system used in the Pydantic AI Chat UI frontend. It covers the TailwindCSS v4 configuration, light/dark theme implementation, color design tokens, custom utilities, and markdown rendering styles. For information about UI components that use these styles, see [UI Component Library](#4.3). For the build system that processes CSS, see [Build System](#4.1).

## TailwindCSS v4 Configuration

The application uses **TailwindCSS v4** as its primary styling framework, configured through the Vite plugin system and a CSS-first approach.

### Setup Architecture

```mermaid
graph TB
    subgraph "Vite Build System"
        ViteConfig["vite.config.ts"]
        TailwindPlugin["@tailwindcss/vite<br/>Plugin"]
    end
    
    subgraph "CSS Entry Point"
        IndexCSS["src/index.css"]
        TailwindImport["@import 'tailwindcss'"]
        AnimateImport["@import 'tw-animate-css'"]
        StreamdownSource["@source streamdown"]
    end
    
    subgraph "Theme Configuration"
        CustomVariant["@custom-variant dark"]
        ThemeInline["@theme inline<br/>Design Tokens"]
        RootVars[":root CSS Variables"]
        DarkVars[".dark CSS Variables"]
    end
    
    subgraph "Utility Layer"
        BaseLayer["@layer base<br/>Global Styles"]
        CustomUtilities["@utility custom-scrollbar"]
        MarkdownStyles["Markdown Content Styles"]
    end
    
    ViteConfig --> TailwindPlugin
    TailwindPlugin --> IndexCSS
    
    IndexCSS --> TailwindImport
    IndexCSS --> AnimateImport
    IndexCSS --> StreamdownSource
    
    TailwindImport --> CustomVariant
    TailwindImport --> ThemeInline
    TailwindImport --> BaseLayer
    TailwindImport --> CustomUtilities
    
    ThemeInline --> RootVars
    ThemeInline --> DarkVars
    
    style IndexCSS fill:#e1f5ff
    style TailwindPlugin fill:#e1ffe1
    style ThemeInline fill:#fff4e1
```

**Sources:** [src/index.css:1-6](), [package.json:44](), [package.json:60]()

### Key Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `tailwindcss` | ^4.1.17 | Core styling framework |
| `@tailwindcss/vite` | ^4.1.17 | Vite integration plugin |
| `tailwind-merge` | ^3.4.0 | Intelligent class name merging |
| `clsx` | ^2.1.1 | Conditional class name construction |
| `class-variance-authority` | ^0.7.1 | Component variant system |
| `tw-animate-css` | ^1.4.0 | Pre-built animation utilities |

**Sources:** [package.json:44](), [package.json:48-49](), [package.json:59-60](), [package.json:88]()

### CSS-First Configuration

TailwindCSS v4 uses a CSS-first configuration approach where theme customization happens directly in CSS files rather than JavaScript configuration files.

```mermaid
graph LR
    subgraph "Traditional Tailwind v3"
        ConfigJS["tailwind.config.js"]
        ThemeJS["theme: {...}"]
    end
    
    subgraph "Tailwind v4 Approach"
        IndexCSS2["src/index.css"]
        ThemeDirective["@theme inline {...}"]
        CSSVars["CSS Custom Properties"]
    end
    
    ConfigJS --> ThemeJS
    IndexCSS2 --> ThemeDirective
    ThemeDirective --> CSSVars
    
    style ThemeDirective fill:#e1f5ff
    style CSSVars fill:#fff4e1
```

The custom variant for dark mode is defined using `@custom-variant dark (&:is(.dark *))` which allows TailwindCSS to recognize the `dark:` prefix in utility classes.

**Sources:** [src/index.css:6]()

## Theme System

The application implements a comprehensive light/dark theme system using CSS custom properties and the `next-themes` library for theme persistence and switching.

### Theme Architecture

```mermaid
graph TB
    subgraph "Theme Provider"
        NextThemes["next-themes<br/>ThemeProvider"]
        LocalStorage["Browser localStorage<br/>theme preference"]
    end
    
    subgraph "CSS Variables"
        RootTheme[":root<br/>Light Mode Variables"]
        DarkClass[".dark<br/>Dark Mode Variables"]
    end
    
    subgraph "Design Tokens"
        BackgroundToken["--background"]
        ForegroundToken["--foreground"]
        PrimaryToken["--primary"]
        MutedToken["--muted"]
        OtherTokens["...40+ tokens"]
    end
    
    subgraph "Tailwind Classes"
        BgClass["bg-background"]
        TextClass["text-foreground"]
        BorderClass["border-border"]
        DarkVariant["dark:bg-card"]
    end
    
    NextThemes <--> LocalStorage
    NextThemes --> DarkClass
    
    RootTheme --> BackgroundToken
    RootTheme --> ForegroundToken
    RootTheme --> PrimaryToken
    RootTheme --> MutedToken
    RootTheme --> OtherTokens
    
    DarkClass --> BackgroundToken
    DarkClass --> ForegroundToken
    
    BackgroundToken --> BgClass
    ForegroundToken --> TextClass
    
    style NextThemes fill:#e1f5ff
    style DarkClass fill:#fff4e1
```

**Sources:** [package.json:53](), [src/index.css:6](), [src/index.css:49-120]()

### Design Token System

The theme system uses a comprehensive set of CSS custom properties that are mapped to TailwindCSS color utilities. Each token has both a CSS variable name and a corresponding Tailwind color class.

| Category | CSS Variable | Tailwind Class | Purpose |
|----------|--------------|----------------|---------|
| **Base** | `--background` | `bg-background` | Main background color |
| | `--foreground` | `text-foreground` | Main text color |
| **Card** | `--card` | `bg-card` | Card background |
| | `--card-foreground` | `text-card-foreground` | Card text |
| **Popover** | `--popover` | `bg-popover` | Popover background |
| | `--popover-foreground` | `text-popover-foreground` | Popover text |
| **Primary** | `--primary` | `bg-primary` | Primary brand color |
| | `--primary-foreground` | `text-primary-foreground` | Text on primary |
| **Secondary** | `--secondary` | `bg-secondary` | Secondary elements |
| | `--secondary-foreground` | `text-secondary-foreground` | Text on secondary |
| **Muted** | `--muted` | `bg-muted` | Muted backgrounds |
| | `--muted-foreground` | `text-muted-foreground` | Muted text |
| **Accent** | `--accent` | `bg-accent` | Accent highlights |
| | `--accent-foreground` | `text-accent-foreground` | Text on accent |
| **Destructive** | `--destructive` | `bg-destructive` | Destructive actions |
| **Borders** | `--border` | `border-border` | Border color |
| | `--input` | `border-input` | Input borders |
| | `--ring` | `ring-ring` | Focus rings |
| **Sidebar** | `--sidebar` | `bg-sidebar` | Sidebar background |
| | `--sidebar-foreground` | `text-sidebar-foreground` | Sidebar text |
| | `--sidebar-primary` | `bg-sidebar-primary` | Sidebar primary |
| | `--sidebar-accent` | `bg-sidebar-accent` | Sidebar accent |
| | `--sidebar-border` | `border-sidebar-border` | Sidebar borders |
| **Brand** | `--sugar` | `bg-sugar` | Custom brand color |
| | `--pydantic-brand` | `bg-pydantic-brand` | Pydantic brand pink |

The `@theme inline` directive maps these CSS variables to TailwindCSS color utilities:

**Sources:** [src/index.css:8-47](), [src/index.css:49-84](), [src/index.css:86-120]()

## Color System

The application uses the **OKLCH color space** for all color values, which provides better perceptual uniformity and more predictable color manipulation compared to traditional RGB or HSL.

### OKLCH Color Format

```mermaid
graph LR
    subgraph "OKLCH Components"
        L["L: Lightness<br/>0-1"]
        C["C: Chroma<br/>0-0.4"]
        H["H: Hue<br/>0-360"]
    end
    
    subgraph "Example Values"
        Primary["--primary:<br/>oklch(0.707 0.109 164.4)"]
        Background["--background:<br/>oklch(1 0 0)"]
        Destructive["--destructive:<br/>oklch(0.577 0.245 27.325)"]
    end
    
    L --> Primary
    C --> Primary
    H --> Primary
    
    L --> Background
    C --> Background
    H --> Background
    
    style Primary fill:#e1f5ff
    style Background fill:#fff4e1
```

The format is: `oklch(lightness chroma hue [/ alpha])`

**Sources:** [src/index.css:51-84](), [src/index.css:87-120]()

### Light vs Dark Mode Color Mapping

The same design tokens have different OKLCH values in light and dark modes:

| Token | Light Mode | Dark Mode |
|-------|------------|-----------|
| `--background` | `oklch(1 0 0)` (white) | `oklch(0.141 0.005 285.823)` (dark blue-gray) |
| `--foreground` | `oklch(0.141 0.005 285.823)` (dark) | `oklch(0.985 0 0)` (near white) |
| `--muted` | `oklch(0.967 0.001 286.375)` (light gray) | `oklch(0.274 0.006 286.033)` (dark gray) |
| `--border` | `oklch(0.92 0.004 286.32)` | `oklch(1 0 0 / 10%)` (white with alpha) |
| `--accent` | `oklch(0.956 0.048 115.7)` (light green) | `oklch(0.23 0.05 115.7)` (dark green) |

**Sources:** [src/index.css:51-84](), [src/index.css:87-120]()

### Border Radius System

Custom radius tokens allow consistent border radius across the application:

| Variable | Calculation | Purpose |
|----------|-------------|---------|
| `--radius` | `0.65rem` | Base radius value |
| `--radius-sm` | `calc(var(--radius) - 4px)` | Smaller radius |
| `--radius-md` | `calc(var(--radius) - 2px)` | Medium radius |
| `--radius-lg` | `var(--radius)` | Large radius (default) |
| `--radius-xl` | `calc(var(--radius) + 4px)` | Extra large radius |

These are mapped to TailwindCSS utilities through the `@theme inline` directive.

**Sources:** [src/index.css:9-12](), [src/index.css:50]()

## Custom Utilities

The application defines custom TailwindCSS utilities for specialized styling needs.

### Custom Scrollbar Utility

```mermaid
graph TB
    subgraph "Scrollbar Utility Definition"
        UtilityDef["@utility custom-scrollbar"]
        Track["scrollbar-track:<br/>transparent background"]
        Thumb["scrollbar-thumb:<br/>var(--accent) color"]
        Hover["scrollbar-thumb:hover:<br/>#c0a0b9 color"]
    end
    
    subgraph "Usage in Components"
        ScrollArea["ScrollArea component"]
        Sidebar["Sidebar component"]
        ChatArea["Chat message area"]
    end
    
    UtilityDef --> Track
    UtilityDef --> Thumb
    UtilityDef --> Hover
    
    Track --> ScrollArea
    Thumb --> ScrollArea
    ScrollArea --> Sidebar
    ScrollArea --> ChatArea
    
    style UtilityDef fill:#e1f5ff
    style ScrollArea fill:#fff4e1
```

The custom scrollbar utility styles the WebKit scrollbar with:
- Width: `0.5rem`
- Track: transparent with rounded corners
- Thumb: accent color with rounded corners
- Hover state: `#c0a0b9` color

**Sources:** [src/index.css:132-150]()

### Base Layer Styles

The `@layer base` directive defines global styles applied to all elements:

```mermaid
graph LR
    subgraph "Global Styles"
        AllElements["* (all elements)"]
        Body["body element"]
    end
    
    subgraph "Applied Classes"
        Border["border-border<br/>Default border color"]
        Outline["outline-ring/50<br/>Focus outline with 50% opacity"]
        BgBg["bg-background<br/>Background color"]
        TextFg["text-foreground<br/>Text color"]
    end
    
    AllElements --> Border
    AllElements --> Outline
    Body --> BgBg
    Body --> TextFg
    
    style AllElements fill:#e1f5ff
    style Body fill:#fff4e1
```

**Sources:** [src/index.css:122-130]()

### HTML Structure Utilities

```css
html, body, #root {
  height: 100%;
}
```

This ensures the application takes full viewport height, critical for the chat interface layout.

**Sources:** [src/index.css:161-165]()

## Utility Functions

The application uses several utility functions to manage class names dynamically and safely.

### Class Name Utility (`cn`)

```mermaid
graph LR
    subgraph "Utility Function Chain"
        Input["Multiple class inputs"]
        Clsx["clsx()<br/>Conditional classes"]
        TailwindMerge["tailwind-merge<br/>Conflict resolution"]
        Output["Merged class string"]
    end
    
    subgraph "Usage Example"
        Component["<Component />"]
        ClassName["className prop"]
        CnCall["cn('base-class', className)"]
    end
    
    Input --> Clsx
    Clsx --> TailwindMerge
    TailwindMerge --> Output
    
    Component --> ClassName
    ClassName --> CnCall
    CnCall --> Clsx
    
    style TailwindMerge fill:#e1f5ff
    style CnCall fill:#fff4e1
```

The `cn()` function (typically imported from `@/lib/utils`) combines `clsx` and `tailwind-merge`:
1. **clsx**: Handles conditional class name construction
2. **tailwind-merge**: Intelligently merges Tailwind classes, resolving conflicts (e.g., `bg-red-500` overrides `bg-blue-500`)

**Sources:** [package.json:48-49](), [package.json:59]()

### Class Variance Authority

The `class-variance-authority` package provides a type-safe way to define component variants:

```typescript
// Example pattern used in components
const buttonVariants = cva(
  "base-classes",
  {
    variants: {
      variant: {
        default: "bg-primary text-primary-foreground",
        secondary: "bg-secondary text-secondary-foreground",
      },
      size: {
        default: "h-10 px-4",
        sm: "h-8 px-3",
      },
    },
  }
)
```

**Sources:** [package.json:48]()

## Markdown Rendering

The application uses **Streamdown** for rendering markdown content in AI responses.

### Streamdown Integration

```mermaid
graph TB
    subgraph "Streamdown Setup"
        Source["@source directive<br/>streamdown/dist/index.js"]
        Package["streamdown package<br/>v1.6.10"]
    end
    
    subgraph "Component Usage"
        Response["Response component<br/>response.tsx"]
        StreamdownComp["<Streamdown /> component"]
        Classes["className:<br/>code-bg class"]
    end
    
    subgraph "Styling"
        CodeBg[".code-bg .bg-muted<br/>Custom background"]
        FirstChild["[&>*:first-child]:mt-0<br/>Remove first margin"]
        LastChild["[&>*:last-child]:mb-0<br/>Remove last margin"]
    end
    
    Source --> Package
    Package --> StreamdownComp
    Response --> StreamdownComp
    StreamdownComp --> Classes
    
    Classes --> CodeBg
    Classes --> FirstChild
    Classes --> LastChild
    
    style StreamdownComp fill:#e1f5ff
    style CodeBg fill:#fff4e1
```

**Sources:** [src/index.css:4](), [package.json:58](), [src/components/ai-elements/response.tsx:1-17]()

### Markdown Content Styles

The application applies special styling to markdown content within the `code-bg` class:

```css
.code-bg .bg-muted {
  background: #b0b8c442;
}
```

This provides a semi-transparent background for code blocks that works in both light and dark modes.

The `Response` component applies utility classes to handle spacing:
- `[&>*:first-child]:mt-0` - Removes top margin from first child
- `[&>*:last-child]:mb-0` - Removes bottom margin from last child
- `code-bg` - Applies custom code block background

**Sources:** [src/index.css:152-155](), [src/components/ai-elements/response.tsx:8-12]()

## Animation System

The application uses `tw-animate-css` for pre-built animation utilities integrated with TailwindCSS.

### Animation Setup

```mermaid
graph LR
    subgraph "Animation Package"
        TwAnimate["tw-animate-css<br/>v1.4.0"]
        Import["@import 'tw-animate-css'"]
    end
    
    subgraph "Available Animations"
        Fade["animate-fade-in<br/>animate-fade-out"]
        Slide["animate-slide-in<br/>animate-slide-out"]
        Bounce["animate-bounce"]
        Spin["animate-spin"]
        Others["...more animations"]
    end
    
    subgraph "Usage in Components"
        Dialog["Dialog transitions"]
        Tooltip["Tooltip animations"]
        Messages["Message appearance"]
    end
    
    TwAnimate --> Import
    Import --> Fade
    Import --> Slide
    Import --> Bounce
    Import --> Spin
    Import --> Others
    
    Fade --> Dialog
    Slide --> Tooltip
    
    style TwAnimate fill:#e1f5ff
    style Import fill:#fff4e1
```

The animations are imported globally in `src/index.css` and can be used as utility classes throughout the application.

**Sources:** [src/index.css:2](), [package.json:88]()

## Styling Architecture Summary

```mermaid
graph TB
    subgraph "Core Foundation"
        Tailwind["TailwindCSS v4<br/>CSS-first configuration"]
        CSSVars["CSS Custom Properties<br/>Design tokens"]
    end
    
    subgraph "Theme System"
        NextThemes["next-themes<br/>Theme switching"]
        LightMode["Light mode values"]
        DarkMode["Dark mode values"]
    end
    
    subgraph "Utilities & Helpers"
        ClsxLib["clsx<br/>Conditional classes"]
        TailwindMergeLib["tailwind-merge<br/>Class deduplication"]
        CVA["class-variance-authority<br/>Component variants"]
        CnFunction["cn() utility function"]
    end
    
    subgraph "Special Features"
        Streamdown2["streamdown<br/>Markdown rendering"]
        Animations["tw-animate-css<br/>Animations"]
        CustomUtils["Custom utilities<br/>scrollbar, etc"]
    end
    
    subgraph "Component Layer"
        RadixUI["Radix UI Components"]
        CustomComponents["Custom Components"]
    end
    
    Tailwind --> CSSVars
    CSSVars --> LightMode
    CSSVars --> DarkMode
    NextThemes --> DarkMode
    
    ClsxLib --> CnFunction
    TailwindMergeLib --> CnFunction
    CVA --> CustomComponents
    
    Tailwind --> CustomUtils
    Tailwind --> Animations
    
    CnFunction --> RadixUI
    CnFunction --> CustomComponents
    CSSVars --> RadixUI
    
    Streamdown2 --> CustomComponents
    
    style Tailwind fill:#e1f5ff
    style CSSVars fill:#fff4e1
    style CnFunction fill:#ffe1e1
```

**Sources:** [src/index.css:1-166](), [package.json:29-63]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package.json](package.json)
- [src/Chat.tsx](src/Chat.tsx)
- [src/components/app-sidebar.tsx](src/components/app-sidebar.tsx)

</details>



## Purpose and Scope

This document explains how state is managed in the frontend application, covering the different layers of state, the hooks and libraries used, and the patterns for state persistence and synchronization. State management in this application spans multiple domains: UI state, chat conversation state, server configuration, persistent storage, and URL-based routing.

For information about the overall frontend architecture, see [Frontend Architecture](#3.1). For details on the Chat component itself, see [Main Chat Interface](#4.2).

---

## State Management Layers

The application uses multiple layers of state management, each serving a distinct purpose:

| Layer | Technology | Purpose | Scope |
|-------|-----------|---------|-------|
| **Local Component State** | `useState`, `useRef` | Transient UI state (input values, UI toggles) | Single component |
| **Chat State** | `@ai-sdk/react` `useChat` | Message history, streaming, regeneration | Chat session |
| **Server State** | `@tanstack/react-query` `useQuery` | Remote configuration (models, tools) | Application-wide |
| **Persistent State** | `localStorage` | Conversation history, conversation list | Cross-session |
| **URL State** | Custom `useConversationIdFromUrl` | Current conversation routing | Navigation |
| **Event-Driven Sync** | Custom events | Cross-component state updates | Application-wide |

### State Layer Architecture

```mermaid
graph TB
    User["User Interaction"]
    
    subgraph "Component Layer"
        LocalState["Local State<br/>(useState)"]
        InputRef["Input Ref<br/>(useRef)"]
    end
    
    subgraph "Chat State Layer"
        UseChat["useChat Hook<br/>(@ai-sdk/react)"]
        Messages["messages[]"]
        Status["status"]
        SendMessage["sendMessage()"]
    end
    
    subgraph "Server State Layer"
        UseQuery["useQuery Hook<br/>(@tanstack/react-query)"]
        ConfigQuery["configQuery"]
        GetModels["getModels()"]
    end
    
    subgraph "Persistence Layer"
        LocalStorage["localStorage"]
        ConversationIds["conversationIds"]
        MessageData["/{conversationId}"]
    end
    
    subgraph "URL State Layer"
        URLHook["useConversationIdFromUrl"]
        ConvId["conversationId"]
        HistoryAPI["window.history API"]
    end
    
    subgraph "Event System"
        CustomEvents["Custom Events"]
        StorageEvent["storage event"]
        HistoryEvent["history-state-changed"]
    end
    
    User --> LocalState
    User --> InputRef
    LocalState --> SendMessage
    SendMessage --> UseChat
    UseChat --> Messages
    UseChat --> Status
    
    GetModels --> ConfigQuery
    ConfigQuery --> UseQuery
    
    Messages --> LocalStorage
    LocalStorage --> MessageData
    LocalStorage --> ConversationIds
    
    URLHook --> ConvId
    ConvId --> HistoryAPI
    HistoryAPI --> HistoryEvent
    
    LocalStorage --> StorageEvent
    LocalStorage --> CustomEvents
    CustomEvents --> UseChat
```

**Sources:** [src/Chat.tsx:20-60](), [package.json:30-46]()

---

## Local Component State

Local component state manages transient UI values that don't need to persist across sessions or components.

### Chat Component Local State

[src/Chat.tsx:55-61]() declares several pieces of local state:

```typescript
const [input, setInput] = useState('')
const [model, setModel] = useState<string>('')
const [enabledTools, setEnabledTools] = useState<string[]>([])
const textareaRef = useRef<HTMLTextAreaElement>(null)
```

| State Variable | Type | Purpose |
|---------------|------|---------|
| `input` | `string` | Current textarea input value |
| `model` | `string` | Currently selected model ID |
| `enabledTools` | `string[]` | IDs of enabled builtin tools |
| `textareaRef` | `Ref<HTMLTextAreaElement>` | Reference to textarea for focus management |

The `input` state is controlled via the textarea's `onChange` handler [src/Chat.tsx:181-183]() and cleared after submission [src/Chat.tsx:110]().

The `model` state is initialized from the remote configuration [src/Chat.tsx:68-72]() and updated via the model selector [src/Chat.tsx:234-236]().

The `enabledTools` state is toggled via the tools dropdown menu [src/Chat.tsx:206-210]() and [src/Chat.tsx:218-222]().

### Sidebar Component Local State

[src/components/app-sidebar.tsx:101-102]() manages dialog state:

```typescript
const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
const [conversationToDelete, setConversationToDelete] = useState<ConversationEntry | null>(null)
```

This state controls the delete confirmation dialog visibility and tracks which conversation is being deleted.

**Sources:** [src/Chat.tsx:55-61](), [src/components/app-sidebar.tsx:101-102]()

---

## Chat State with useChat Hook

The `useChat` hook from `@ai-sdk/react` manages the core chat conversation state, including message history, streaming status, and API communication.

### useChat Integration

[src/Chat.tsx:58]() initializes the hook:

```typescript
const { messages, sendMessage, status, setMessages, regenerate, error } = useChat()
```

### State Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Input["input (useState)"]
    participant HandleSubmit["handleSubmit()"]
    participant SendMessage["sendMessage()"]
    participant UseChat["useChat Hook"]
    participant API["/api/chat"]
    participant Messages["messages[]"]
    participant LocalStorage["localStorage"]
    
    User->>Input: Type message
    User->>HandleSubmit: Submit form
    HandleSubmit->>SendMessage: Call with text + body
    SendMessage->>API: POST request
    
    loop Streaming
        API-->>UseChat: Stream chunks
        UseChat-->>Messages: Append message parts
        Messages-->>User: Render updates
    end
    
    Messages->>LocalStorage: Save throttled messages
    
    Note over User,LocalStorage: Regeneration Flow
    User->>HandleSubmit: Click regenerate
    HandleSubmit->>UseChat: regenerate({messageId})
    UseChat->>API: POST with regenerate params
    API-->>Messages: Stream new response
```

**Sources:** [src/Chat.tsx:58](), [src/Chat.tsx:86-112]()

### Message Submission Flow

The message submission process [src/Chat.tsx:86-112]() involves:

1. **New Conversation Creation**: If on `/` path, generate a new conversation ID using `nanoid()` [src/Chat.tsx:92-99]()
2. **URL Update**: Push the new conversation ID to browser history [src/Chat.tsx:99]()
3. **Conversation Entry Saving**: Save conversation metadata to `localStorage` [src/Chat.tsx:96]()
4. **Message Sending**: Call `sendMessage()` with input and configuration [src/Chat.tsx:102-109]()
5. **Input Clearing**: Reset the input field [src/Chat.tsx:110]()

The `sendMessage()` function accepts a `body` parameter containing the selected `model` and `builtinTools` [src/Chat.tsx:105]().

### Message Regeneration

[src/Chat.tsx:120-124]() implements the regeneration function:

```typescript
function regen(messageId: string) {
  regenerate({ messageId }).catch((error: unknown) => {
    console.error('Error regenerating message:', error)
  })
}
```

This allows re-generating assistant responses by passing a `messageId` to the `regenerate()` method provided by `useChat`.

**Sources:** [src/Chat.tsx:58](), [src/Chat.tsx:86-112](), [src/Chat.tsx:120-124]()

---

## Server State with React Query

`@tanstack/react-query` manages server-side configuration data that rarely changes but needs to be fetched on application load.

### Configuration Query

[src/Chat.tsx:63-66]() sets up the query:

```typescript
const configQuery = useQuery({
  queryFn: getModels,
  queryKey: ['models'],
})
```

The `getModels()` function [src/Chat.tsx:49-52]() fetches from `/api/configure`:

```typescript
async function getModels() {
  const res = await fetch('/api/configure')
  return (await res.json()) as RemoteConfig
}
```

### RemoteConfig Interface

[src/Chat.tsx:32-47]() defines the configuration structure:

```typescript
interface ModelConfig {
  id: string
  name: string
  builtinTools: string[]
}

interface BuiltinTool {
  name: string
  id: string
}

interface RemoteConfig {
  models: ModelConfig[]
  builtinTools: BuiltinTool[]
}
```

### Configuration Usage

The configuration data is used to:

1. **Initialize Default Model**: [src/Chat.tsx:68-72]() sets the first model as default
2. **Populate Model Selector**: [src/Chat.tsx:243-247]() renders available models
3. **Determine Available Tools**: [src/Chat.tsx:126-129]() filters tools based on selected model

```typescript
const availableTools = useMemo(() => {
  const enabledToolIds = configQuery.data?.models.find((entry) => entry.id === model)?.builtinTools ?? []
  return configQuery.data?.builtinTools.filter((tool) => enabledToolIds.includes(tool.id)) ?? []
}, [configQuery.data, model])
```

**Sources:** [src/Chat.tsx:49-72](), [src/Chat.tsx:126-129]()

---

## Persistent State with localStorage

The application uses browser `localStorage` to persist conversation data across sessions. This enables users to close and reopen the browser without losing chat history.

### localStorage State Schema

```mermaid
graph LR
    subgraph "localStorage Keys"
        ConvIds["conversationIds<br/>(JSON Array)"]
        ConvData["/{conversationId}<br/>(JSON Array)"]
    end
    
    subgraph "conversationIds Structure"
        Entry1["ConversationEntry"]
        Entry2["ConversationEntry"]
        Entry3["ConversationEntry"]
    end
    
    subgraph "ConversationEntry Schema"
        Id["id: string"]
        FirstMsg["firstMessage: string"]
        Timestamp["timestamp: number"]
    end
    
    subgraph "/{conversationId} Structure"
        Msg1["Message Object"]
        Msg2["Message Object"]
        Msg3["Message Object"]
    end
    
    ConvIds --> Entry1
    ConvIds --> Entry2
    ConvIds --> Entry3
    
    Entry1 --> Id
    Entry1 --> FirstMsg
    Entry1 --> Timestamp
    
    ConvData --> Msg1
    ConvData --> Msg2
    ConvData --> Msg3
```

**Sources:** [src/types.ts](), [src/Chat.tsx:264-279](), [src/components/app-sidebar.tsx:34-63]()

### Conversation List Persistence

The `conversationIds` key stores an array of conversation metadata. Each entry contains:

- `id`: The conversation path (e.g., `/abc123`)
- `firstMessage`: Truncated preview of the first message (max 30 chars) [src/Chat.tsx:262-270]()
- `timestamp`: Creation time in milliseconds [src/Chat.tsx:274]()

[src/Chat.tsx:264-279]() handles saving new conversation entries:

```typescript
function saveConversationEntryInLocalStorage(newConversationId: string, firstMessage: string) {
  const currentConversations = window.localStorage.getItem('conversationIds') ?? '[]'
  const conversationIds = JSON.parse(currentConversations) as ConversationEntry[]
  const trimmedFirstMessage =
    firstMessage.length > MAX_FIRST_MESSAGE_LENGTH
      ? firstMessage.slice(0, MAX_FIRST_MESSAGE_LENGTH) + '...'
      : firstMessage
  conversationIds.unshift({
    id: newConversationId,
    firstMessage: trimmedFirstMessage,
    timestamp: Date.now(),
  })
  window.localStorage.setItem('conversationIds', JSON.stringify(conversationIds))
  window.dispatchEvent(new Event('local-storage-change'))
}
```

Note the custom event dispatch [src/Chat.tsx:278]() to trigger sidebar updates.

### Message Data Persistence

Individual conversation messages are stored under keys matching the conversation ID. [src/Chat.tsx:74-84]() loads messages on mount:

```typescript
useLayoutEffect(() => {
  if (conversationId === '/') {
    setMessages([])
  } else {
    const localStorageMessages = window.localStorage.getItem(conversationId)
    if (localStorageMessages) {
      setMessages(JSON.parse(localStorageMessages) as typeof messages)
    }
  }
  textareaRef.current?.focus()
}, [conversationId])
```

### Throttled Saves

To prevent excessive writes during streaming, messages are throttled before saving. [src/Chat.tsx:59]() creates a throttled version:

```typescript
const throttledMessages = useThrottle(messages, 500)
```

[src/Chat.tsx:114-118]() saves the throttled messages:

```typescript
useEffect(() => {
  if (conversationId && throttledMessages.length > 0) {
    window.localStorage.setItem(conversationId, JSON.stringify(throttledMessages))
  }
}, [throttledMessages, conversationId])
```

This ensures `localStorage` is updated at most every 500ms during active streaming.

### Conversation Deletion

[src/components/app-sidebar.tsx:76-96]() handles deletion:

```typescript
function deleteConversation(conversationId: string) {
  // Remove from conversationIds list
  const stored = window.localStorage.getItem('conversationIds')
  if (stored) {
    const conversations = JSON.parse(stored) as ConversationEntry[]
    const updated = conversations.filter((conv) => conv.id !== conversationId)
    window.localStorage.setItem('conversationIds', JSON.stringify(updated))
    window.dispatchEvent(new Event('local-storage-change'))
  }

  // Remove the conversation's messages
  window.localStorage.removeItem(conversationId)

  // If the deleted conversation was active, navigate to home
  const currentPath = window.location.pathname
  if (currentPath === conversationId) {
    window.history.pushState({}, '', '/')
    window.dispatchEvent(new Event('history-state-changed'))
  }
}
```

This function performs three operations:
1. Removes the conversation from the `conversationIds` list
2. Deletes the message data under the conversation ID key
3. Navigates to home if the deleted conversation was currently active

**Sources:** [src/Chat.tsx:59](), [src/Chat.tsx:74-84](), [src/Chat.tsx:114-118](), [src/Chat.tsx:264-279](), [src/components/app-sidebar.tsx:76-96]()

---

## URL State Management

The current conversation is tracked via the URL pathname, enabling shareable links and browser navigation (back/forward).

### useConversationIdFromUrl Hook

This custom hook [referenced at src/Chat.tsx:60]() manages bidirectional synchronization between the URL and component state. It provides:

- `conversationId`: The current conversation ID from the URL
- `setConversationId`: Function to update both state and URL

### URL State Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Component["Chat Component"]
    participant Hook["useConversationIdFromUrl"]
    participant History["window.history"]
    participant Event["Custom Events"]
    
    Note over User,Event: Page Load
    User->>Component: Navigate to /abc123
    Component->>Hook: Initialize
    Hook->>History: Read pathname
    History-->>Hook: "/abc123"
    Hook-->>Component: conversationId = "/abc123"
    
    Note over User,Event: New Conversation
    User->>Component: Submit first message
    Component->>Hook: setConversationId("/xyz789")
    Hook->>History: pushState("/xyz789")
    Hook->>Event: Dispatch history-state-changed
    Event-->>Component: Re-render with new ID
    
    Note over User,Event: Browser Navigation
    User->>History: Click back button
    History->>Event: popstate event
    Event->>Hook: Update state
    Hook-->>Component: conversationId = "/abc123"
```

**Sources:** [src/Chat.tsx:60](), [src/Chat.tsx:92-99]()

### Manual URL Updates

[src/Chat.tsx:92-99]() updates the URL when creating a new conversation:

```typescript
if (theCurrentUrl.pathname === '/') {
  const newConversationId = `/${nanoid()}`
  setConversationId(newConversationId)
  saveConversationEntryInLocalStorage(newConversationId, input)
  theCurrentUrl.pathname = newConversationId
  window.history.pushState({}, '', theCurrentUrl.toString())
}
```

### Client-Side Navigation

[src/components/app-sidebar.tsx:65-74]() implements client-side navigation without page reloads:

```typescript
function doLocalNavigation(e: React.MouseEvent) {
  if (e.button !== 0 || e.metaKey || e.ctrlKey) {
    return
  }
  const path = new URL((e.currentTarget as HTMLAnchorElement).href).pathname
  window.history.pushState({}, '', path)
  window.dispatchEvent(new Event('history-state-changed'))
  e.preventDefault()
}
```

This function:
1. Checks for modifier keys (allowing Cmd+Click to open in new tab)
2. Updates the history state with the new path
3. Dispatches a custom event to notify components
4. Prevents default link behavior

**Sources:** [src/Chat.tsx:60](), [src/Chat.tsx:92-99](), [src/components/app-sidebar.tsx:65-74]()

---

## Event-Driven State Synchronization

Since multiple components need to react to `localStorage` and URL changes, the application uses custom events for cross-component communication.

### Event Types and Purposes

| Event | Trigger | Listeners | Purpose |
|-------|---------|-----------|---------|
| `local-storage-change` | Manual dispatch after `localStorage` writes | Sidebar, Chat | Sync conversation list updates |
| `storage` | Browser's native storage event | Sidebar | Sync across tabs/windows |
| `history-state-changed` | Manual dispatch after URL changes | URL hook | Handle client-side navigation |

### localStorage Synchronization Pattern

```mermaid
graph TB
    subgraph "Tab 1"
        Chat1["Chat Component"]
        Sidebar1["Sidebar Component"]
    end
    
    subgraph "Tab 2"
        Chat2["Chat Component"]
        Sidebar2["Sidebar Component"]
    end
    
    subgraph "Storage Layer"
        LS["localStorage"]
    end
    
    subgraph "Event System"
        CustomEvent["local-storage-change<br/>(same tab)"]
        StorageEvent["storage event<br/>(cross-tab)"]
    end
    
    Chat1 -->|"setItem()"| LS
    Chat1 -->|"dispatchEvent()"| CustomEvent
    CustomEvent -->|"addEventListener()"| Sidebar1
    
    LS -->|"native event"| StorageEvent
    StorageEvent -->|"addEventListener()"| Sidebar2
    StorageEvent -->|"addEventListener()"| Chat2
```

**Sources:** [src/Chat.tsx:278](), [src/components/app-sidebar.tsx:40-60]()

### useConversations Hook Implementation

[src/components/app-sidebar.tsx:34-63]() demonstrates the event-driven pattern:

```typescript
function useConversations(): ConversationEntry[] {
  const [conversations, setConversations] = useState<ConversationEntry[]>(() => {
    const stored = window.localStorage.getItem('conversationIds')
    return stored ? (JSON.parse(stored) as ConversationEntry[]) : []
  })

  useEffect(() => {
    const handleStorageChange = (e: StorageEvent) => {
      if (e.key === 'conversationIds' && e.newValue) {
        setConversations(JSON.parse(e.newValue) as ConversationEntry[])
      }
    }

    const handleCustomStorageChange = () => {
      const stored = window.localStorage.getItem('conversationIds')
      setConversations(stored ? (JSON.parse(stored) as ConversationEntry[]) : [])
    }

    window.addEventListener('storage', handleStorageChange)
    window.addEventListener('local-storage-change', handleCustomStorageChange)

    return () => {
      window.removeEventListener('storage', handleStorageChange)
      window.removeEventListener('local-storage-change', handleCustomStorageChange)
    }
  }, [])

  return conversations
}
```

This hook:
1. Initializes state from `localStorage` [src/components/app-sidebar.tsx:35-38]()
2. Listens to native `storage` events for cross-tab updates [src/components/app-sidebar.tsx:40-45]()
3. Listens to custom `local-storage-change` events for same-tab updates [src/components/app-sidebar.tsx:47-50]()
4. Cleans up event listeners on unmount [src/components/app-sidebar.tsx:56-59]()

### Event Dispatch Locations

Custom events are dispatched at strategic points:

1. **After saving conversation entry**: [src/Chat.tsx:278]()
2. **After deleting conversation**: [src/components/app-sidebar.tsx:84]()
3. **After URL navigation**: [src/components/app-sidebar.tsx:72](), [src/components/app-sidebar.tsx:94]()

**Sources:** [src/components/app-sidebar.tsx:34-63](), [src/Chat.tsx:278](), [src/components/app-sidebar.tsx:84]()

---

## Complete State Flow Example

This diagram shows how all state layers interact during a typical user session:

```mermaid
sequenceDiagram
    participant User
    participant Input["useState(input)"]
    participant Model["useState(model)"]
    participant Tools["useState(enabledTools)"]
    participant UseChat["useChat()"]
    participant Query["useQuery(configQuery)"]
    participant URL["useConversationIdFromUrl"]
    participant LS["localStorage"]
    participant Events["Custom Events"]
    
    Note over User,Events: 1. Application Load
    User->>Query: Page loads
    Query->>Query: Fetch /api/configure
    Query-->>Model: Set default model
    URL->>URL: Read pathname
    URL->>LS: Load messages for conversationId
    LS-->>UseChat: Populate messages[]
    
    Note over User,Events: 2. User Interaction
    User->>Input: Type message
    User->>Tools: Enable web search tool
    User->>Model: Select different model
    
    Note over User,Events: 3. Message Submission
    User->>UseChat: Submit form
    URL->>URL: Generate nanoid() if new
    URL->>LS: Save conversation entry
    LS->>Events: Dispatch local-storage-change
    UseChat->>UseChat: sendMessage()
    
    Note over User,Events: 4. Streaming Response
    loop Every chunk
        UseChat->>UseChat: Update messages[]
    end
    
    Note over User,Events: 5. Persistence
    UseChat->>LS: Save throttled messages (500ms)
    
    Note over User,Events: 6. Sidebar Sync
    Events-->>Events: Trigger useConversations update
    Events-->>User: Sidebar shows new conversation
```

**Sources:** [src/Chat.tsx:20-118](), [src/components/app-sidebar.tsx:34-63]()

---

## Summary

The state management architecture uses a layered approach:

1. **Local State**: Manages transient UI values with `useState` and `useRef`
2. **Chat State**: Handles message streaming and conversation flow via `@ai-sdk/react`'s `useChat`
3. **Server State**: Fetches remote configuration via `@tanstack/react-query`
4. **Persistent State**: Stores conversations in `localStorage` with throttled writes
5. **URL State**: Tracks current conversation via pathname with custom hook
6. **Event System**: Synchronizes state across components and tabs via custom events

This multi-layered approach provides:
- **Persistence**: Conversations survive browser restarts
- **Real-time Updates**: Streaming messages update instantly
- **Cross-tab Sync**: Changes in one tab reflect in others
- **Shareable URLs**: Conversation links can be bookmarked and shared
- **Performance**: Throttled writes prevent excessive localStorage operations

**Sources:** [src/Chat.tsx:1-280](), [src/components/app-sidebar.tsx:1-229](), [package.json:30-62]()

---

# Page: Backend Development

# Backend Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/chatbot/agent.py](agent/chatbot/agent.py)
- [agent/chatbot/server.py](agent/chatbot/server.py)
- [agent/pyproject.toml](agent/pyproject.toml)
- [agent/uv.lock](agent/uv.lock)

</details>



## Purpose and Scope

This document covers the Python backend implementation of the Pydantic AI Chat UI, including server configuration, agent orchestration, LLM integration, and the documentation search system. The backend processes chat requests, manages multiple LLM providers, and provides specialized tools for documentation retrieval and general-purpose tasks.

For frontend architecture and UI components, see [Frontend Development](#4). For server configuration details specifically, see [Server Configuration](#5.1). For agent implementation details, see [Pydantic AI Agent](#5.2). For LLM provider integration, see [LLM Integration & Tools](#5.3).

---

## System Overview

The backend is a Python application built on Starlette that exposes a Pydantic AI agent through HTTP and WebSocket interfaces. The system is instrumented with Logfire for observability and uses LanceDB as a vector database for documentation search.

### Backend Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        ServerPy["server.py<br/>Application Entry"]
    end
    
    subgraph "Web Layer"
        StarletteApp["Starlette ASGI App"]
        AgentToWeb["agent.to_web()<br/>Web Interface Generator"]
        LogfireMiddleware["Logfire Instrumentation"]
    end
    
    subgraph "Agent Layer"
        AgentPy["agent.py<br/>Agent Definition"]
        Instructions["Agent Instructions"]
        ModelRouter["Model Router"]
    end
    
    subgraph "Tools System"
        BuiltinTools["Built-in Tools"]
        WebSearch["WebSearchTool"]
        CodeExec["CodeExecutionTool"]
        ImageGen["ImageGenerationTool"]
        
        DocsTools["Documentation Tools"]
        SearchDocs["search_docs()"]
        GetFile["get_docs_file()"]
        GetTOC["get_table_of_contents()"]
    end
    
    subgraph "Data Layer"
        LanceDB["LanceDB Vector Store"]
        DataModule["data.py<br/>File System Access"]
        DBModule["db.py<br/>Vector Operations"]
    end
    
    subgraph "External Services"
        Anthropic["Anthropic Claude"]
        OpenAI["OpenAI GPT"]
        Google["Google Gemini"]
        LogfireService["Logfire Platform"]
    end
    
    ServerPy --> AgentToWeb
    ServerPy --> LogfireMiddleware
    AgentToWeb --> StarletteApp
    AgentToWeb --> AgentPy
    
    AgentPy --> Instructions
    AgentPy --> ModelRouter
    AgentPy --> DocsTools
    AgentToWeb --> BuiltinTools
    
    BuiltinTools --> WebSearch
    BuiltinTools --> CodeExec
    BuiltinTools --> ImageGen
    
    DocsTools --> SearchDocs
    DocsTools --> GetFile
    DocsTools --> GetTOC
    
    SearchDocs --> DBModule
    GetFile --> DataModule
    GetTOC --> DataModule
    
    DBModule --> LanceDB
    
    ModelRouter --> Anthropic
    ModelRouter --> OpenAI
    ModelRouter --> Google
    
    LogfireMiddleware --> LogfireService
    AgentPy --> LogfireService
```

**Sources:** [agent/chatbot/server.py:1-29](), [agent/chatbot/agent.py:1-59]()

---

## Core Components

### Server Application

The server application is defined in `server.py` and serves as the entry point for the backend. It performs four key functions:

1. **Logfire Configuration** - Sets up observability with conditional sending
2. **Agent Instrumentation** - Instruments Pydantic AI operations
3. **Web Interface Creation** - Converts the agent to a web-accessible application
4. **Starlette Instrumentation** - Adds request/response tracking

```mermaid
graph LR
    Configure["logfire.configure()<br/>Line 13"]
    InstrumentAI["logfire.instrument_pydantic_ai()<br/>Line 14"]
    ToWeb["agent.to_web()<br/>Lines 16-27"]
    InstrumentWeb["logfire.instrument_starlette()<br/>Line 28"]
    
    Configure --> InstrumentAI
    InstrumentAI --> ToWeb
    ToWeb --> InstrumentWeb
```

The `agent.to_web()` call accepts two critical configuration parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `models` | `dict[str, str]` | Maps display names to model identifiers for LLM provider selection |
| `builtin_tools` | `list` | Provides general-purpose tools available to all conversations |

**Sources:** [agent/chatbot/server.py:13-28]()

### Agent Definition

The agent is defined in `agent.py` using the Pydantic AI framework. The agent includes detailed instructions and three specialized tools for documentation access.

#### Agent Instructions

The agent is configured with comprehensive instructions that define:
- **Supported Products**: Pydantic AI and Pydantic Logfire
- **Primary Tool**: `search_docs` for hybrid semantic/keyword search
- **URL Mapping**: File path to documentation URL conversion
- **Tool Strategy**: Limit of 2-3 searches before using direct file retrieval
- **Response Requirements**: Must summarize search results for the user

**Sources:** [agent/chatbot/agent.py:9-11]()

#### Agent Initialization

```mermaid
graph TB
    AgentInit["pydantic_ai.Agent()<br/>Line 9"]
    Instructions["instructions=<br/>Documentation Q&A Strategy"]
    
    ToolPlain1["@agent.tool_plain<br/>get_table_of_contents<br/>Line 13"]
    ToolPlain2["@agent.tool_plain<br/>get_docs_file<br/>Lines 16-24"]
    ToolPlain3["@agent.tool_plain<br/>search_docs<br/>Lines 27-52"]
    
    AgentInit --> Instructions
    AgentInit --> ToolPlain1
    AgentInit --> ToolPlain2
    AgentInit --> ToolPlain3
```

**Sources:** [agent/chatbot/agent.py:9-11](), [agent/chatbot/agent.py:13](), [agent/chatbot/agent.py:16-24](), [agent/chatbot/agent.py:27-52]()

---

## Model Configuration

The backend supports three LLM providers, configured via the `models` dictionary passed to `agent.to_web()`:

| Display Name | Model Identifier | Provider |
|--------------|------------------|----------|
| Claude Sonnet 4.5 | `anthropic:claude-sonnet-4-5` | Anthropic |
| GPT 5 | `openai-responses:gpt-5` | OpenAI |
| Gemini 2.5 Pro | `google-gla:gemini-2.5-pro` | Google |

The model identifier format follows Pydantic AI's provider prefix convention, where the prefix before the colon indicates the provider SDK to use.

**Sources:** [agent/chatbot/server.py:17-21]()

---

## Built-in Tools System

Three general-purpose tools are registered via the `builtin_tools` parameter:

### Tool Implementations

```mermaid
graph LR
    subgraph "Built-in Tools"
        WST["WebSearchTool()<br/>Line 23"]
        CET["CodeExecutionTool()<br/>Line 24"]
        IGT["ImageGenerationTool()<br/>Line 25"]
    end
    
    subgraph "Capabilities"
        Web["Web Search<br/>Internet queries"]
        Code["Code Execution<br/>Python sandbox"]
        Image["Image Generation<br/>DALL-E/Imagen"]
    end
    
    WST --> Web
    CET --> Code
    IGT --> Image
```

| Tool | Class | Purpose |
|------|-------|---------|
| Web Search | `WebSearchTool` | Performs internet searches for current information |
| Code Execution | `CodeExecutionTool` | Executes Python code in a sandboxed environment |
| Image Generation | `ImageGenerationTool` | Generates images using LLM provider's image models |

These tools are provided by the `pydantic_ai.builtin_tools` module and are automatically registered with the agent.

**Sources:** [agent/chatbot/server.py:22-26]()

---

## Documentation Tools System

The agent provides three specialized tools for accessing documentation, defined as `@agent.tool_plain` decorated functions in `agent.py`.

### Documentation Tool Flow

```mermaid
sequenceDiagram
    participant Agent
    participant search_docs
    participant get_docs_file
    participant get_table_of_contents
    participant db_module["db.py"]
    participant data_module["data.py"]
    participant LanceDB
    
    Note over Agent: User asks question
    
    Agent->>search_docs: search_docs(repo, query)
    search_docs->>db_module: open_populated_table(repo)
    db_module-->>search_docs: Table reference
    search_docs->>LanceDB: .search(query, query_type='hybrid')
    LanceDB-->>search_docs: 10 results
    search_docs->>search_docs: Deduplicate by path+headers
    search_docs-->>Agent: Formatted search results
    
    opt If search incomplete
        Agent->>get_table_of_contents: get_table_of_contents(repo)
        get_table_of_contents->>data_module: Read file system
        data_module-->>get_table_of_contents: File list + headers
        get_table_of_contents-->>Agent: Formatted TOC
    end
    
    opt If specific file needed
        Agent->>get_docs_file: get_docs_file(repo, filename)
        get_docs_file->>data_module: get_markdown(path)
        data_module-->>get_docs_file: Full file content
        get_docs_file-->>Agent: Markdown text
    end
```

**Sources:** [agent/chatbot/agent.py:16-52]()

### search_docs Tool

**Function Signature:** `search_docs(repo: Repo, query: str)`

**Purpose:** Performs hybrid semantic and keyword search across documentation

**Implementation Details:**
1. Opens the populated LanceDB table for the specified repository
2. Executes hybrid search combining vector similarity and full-text search
3. Limits results to 10 documents
4. Deduplicates results where one result is a parent section of another
5. Returns concatenated text with separators

**Key Code Points:**
- Line 32: `open_populated_table(repo)` - Accesses vector database
- Line 33: `.search(query, query_type='hybrid')` - Hybrid search execution
- Line 35: `vector_column_name='vector'` - Vector column specification
- Line 36: `fts_columns='text'` - Full-text search column
- Line 38: `.limit(10)` - Result limit
- Lines 42-49: Deduplication logic based on path and header hierarchy

**Sources:** [agent/chatbot/agent.py:27-52]()

### get_docs_file Tool

**Function Signature:** `get_docs_file(repo: Repo, filename: str)`

**Purpose:** Retrieves complete documentation file content by filename

**Implementation Details:**
1. Automatically appends `.md` extension if not provided
2. Resolves path using `get_docs_dir(repo)`
3. Returns file contents or error message if file doesn't exist

**Key Code Points:**
- Lines 19-20: Extension normalization
- Line 21: Path construction using `get_docs_dir(repo)`
- Lines 22-23: Existence check
- Line 24: Returns markdown via `get_markdown(path)`

**Sources:** [agent/chatbot/agent.py:16-24]()

### get_table_of_contents Tool

**Function Signature:** `get_table_of_contents(repo: Repo)`

**Purpose:** Provides overview of documentation structure including files and section previews

This tool is registered via `agent.tool_plain(get_table_of_contents)` and is imported from the `chatbot.data` module.

**Sources:** [agent/chatbot/agent.py:13]()

---

## Vector Database Integration

The documentation search system uses LanceDB, a vector database optimized for hybrid search. The database is accessed through the `db.py` module (not shown in provided files but referenced in `agent.py`).

### Hybrid Search Configuration

```mermaid
graph TB
    Query["User Query"]
    
    subgraph "Search Execution"
        VectorSearch["Vector Search<br/>Semantic Similarity"]
        FTSSearch["Full-Text Search<br/>Keyword Matching"]
        HybridMerge["Hybrid Merge<br/>Combined Ranking"]
    end
    
    subgraph "LanceDB Table"
        VectorCol["vector Column<br/>Embeddings"]
        TextCol["text Column<br/>Raw Text"]
        PathCol["path Column<br/>File Path"]
        HeadersCol["headers Column<br/>Section Hierarchy"]
    end
    
    Query --> VectorSearch
    Query --> FTSSearch
    
    VectorSearch --> VectorCol
    FTSSearch --> TextCol
    
    VectorCol --> HybridMerge
    TextCol --> HybridMerge
    
    HybridMerge --> Results["Top 10 Results"]
```

The hybrid search configuration uses:
- **Vector Column**: `'vector'` - Contains document embeddings for semantic search
- **FTS Column**: `'text'` - Contains raw text for keyword search
- **Query Type**: `'hybrid'` - Combines both search strategies

**Sources:** [agent/chatbot/agent.py:32-38]()

---

## Dependencies

The backend dependencies are specified in `pyproject.toml` and managed by `uv`. Key dependencies include:

### Core Framework Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `pydantic-ai-slim` | >=1.14.0 | Agent framework with LLM provider integrations |
| `fastapi` | >=0.117.1 | Web framework (used via Starlette) |
| `starlette` | >=0.48.0 | ASGI web server framework |
| `uvicorn` | >=0.37.0 | ASGI server implementation |

### LLM Provider Dependencies

Included via `pydantic-ai-slim[anthropic,google,openai]`:
- **anthropic**: Claude API client
- **google**: Gemini API client  
- **openai**: GPT API client

### Data & Storage Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `lancedb` | >=0.25.0 | Vector database for documentation search |
| `sentence-transformers` | >=5.1.1 | Text embedding models |

### Observability Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `logfire[fastapi,starlette]` | >=4.9.0 | Observability platform with web framework instrumentation |

### Utility Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `langchain-text-splitters` | >=0.3.11 | Document chunking for vector storage |
| `markdown2` | >=2.5.4 | Markdown processing |
| `python-frontmatter` | >=1.1.0 | YAML frontmatter parsing |
| `bs4` | >=0.0.2 | HTML parsing (BeautifulSoup) |
| `sse-starlette` | >=3.0.2 | Server-Sent Events for streaming |
| `watchfiles` | >=1.1.0 | File system watching for development |

**Sources:** [agent/pyproject.toml:5-21]()

---

## Request Processing Flow

When a chat request arrives, it flows through the following components:

```mermaid
graph TB
    Request["POST /api/chat<br/>HTTP Request"]
    
    subgraph "Starlette Layer"
        LogfireInbound["Logfire Inbound<br/>Request Logging"]
        Router["Starlette Router<br/>Route Matching"]
        LogfireOutbound["Logfire Outbound<br/>Response Logging"]
    end
    
    subgraph "Pydantic AI Layer"
        AgentToWebHandler["agent.to_web() Handler<br/>Request Processing"]
        AgentRun["agent.run()<br/>Execution"]
        ToolExecution["Tool Execution<br/>search_docs/builtin tools"]
        LLMCall["LLM Provider Call<br/>Streaming"]
    end
    
    subgraph "Data Access"
        VectorDB["LanceDB Query"]
        FileSystem["File System Read"]
    end
    
    Request --> LogfireInbound
    LogfireInbound --> Router
    Router --> AgentToWebHandler
    
    AgentToWebHandler --> AgentRun
    AgentRun --> ToolExecution
    ToolExecution --> VectorDB
    ToolExecution --> FileSystem
    
    ToolExecution --> LLMCall
    LLMCall --> AgentToWebHandler
    
    AgentToWebHandler --> LogfireOutbound
    LogfireOutbound --> Response["Streaming Response<br/>SSE"]
```

**Sources:** [agent/chatbot/server.py:16-28]()

---

## Observability Integration

Logfire provides comprehensive observability across all backend operations:

### Instrumentation Points

1. **Pydantic AI Instrumentation** (`line 14`)
   - Agent execution traces
   - Tool invocation tracking
   - LLM request/response logging
   - Token usage metrics

2. **Starlette Instrumentation** (`line 28`)
   - HTTP request/response logging
   - Request duration tracking
   - Error tracking
   - Route matching

3. **Configuration** (`line 13`)
   - `send_to_logfire='if-token-present'` enables conditional sending
   - No data sent if Logfire token not configured
   - Allows local development without Logfire account

**Sources:** [agent/chatbot/server.py:13-14](), [agent/chatbot/server.py:28]()

---

## Development Entry Points

The backend provides multiple entry points for development and testing:

### CLI Interface

The agent can be run as a command-line interface:

```python
if __name__ == '__main__':
    agent.to_cli_sync()
```

This is defined at the bottom of `agent.py` for testing agent behavior without running the full web server.

**Sources:** [agent/chatbot/agent.py:55-58]()

### Web Server

The web server is started via uvicorn, typically through the pnpm script `dev:server` which runs:
```bash
uvicorn chatbot.server:app --reload
```

The `app` variable exported from `server.py` is the Starlette application.

**Sources:** [agent/chatbot/server.py:16-27]()

---

# Page: Server Configuration

# Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/chatbot/server.py](agent/chatbot/server.py)
- [agent/pyproject.toml](agent/pyproject.toml)
- [agent/uv.lock](agent/uv.lock)

</details>



This page documents the backend server configuration, including the Starlette ASGI application setup, Logfire observability instrumentation, and the integration of the Pydantic AI agent with HTTP/WebSocket endpoints. The server is implemented in [agent/chatbot/server.py:1-29]() and serves as the entry point for all backend API requests.

For information about the Pydantic AI agent implementation and documentation tools, see [Pydantic AI Agent](#5.2). For details on LLM provider integration and builtin tools, see [LLM Integration & Tools](#5.3).

---

## Server Entry Point

The server is defined in a single compact module that creates a Starlette ASGI application. The application is exposed through the `app` variable, which is used by Uvicorn to serve HTTP and WebSocket requests.

**Key Components:**

| Component | Purpose | Configuration Location |
|-----------|---------|------------------------|
| `app` | Starlette ASGI application | [agent/chatbot/server.py:16-27]() |
| Logfire | Observability and monitoring | [agent/chatbot/server.py:13-14,28]() |
| `agent.to_web()` | Generates HTTP/WebSocket interface from Pydantic AI agent | [agent/chatbot/server.py:16]() |
| Builtin tools | Web search, code execution, image generation | [agent/chatbot/server.py:22-26]() |

### Server Initialization Flow

```mermaid
flowchart TD
    Start["server.py module load"] --> ConfigLogfire["logfire.configure()<br/>(send_to_logfire='if-token-present')"]
    ConfigLogfire --> InstrumentPydantic["logfire.instrument_pydantic_ai()"]
    InstrumentPydantic --> CreateApp["app = agent.to_web()"]
    CreateApp --> ConfigModels["Configure model mapping:<br/>Claude, GPT, Gemini"]
    ConfigModels --> ConfigTools["Configure builtin_tools:<br/>WebSearchTool, CodeExecutionTool,<br/>ImageGenerationTool"]
    ConfigTools --> InstrumentStarlette["logfire.instrument_starlette(app)"]
    InstrumentStarlette --> AppReady["app ready for Uvicorn"]
    
    style CreateApp fill:#f9f9f9
    style AppReady fill:#f9f9f9
```

**Diagram: Server initialization sequence from module import to ASGI app creation**

Sources: [agent/chatbot/server.py:1-29]()

---

## Logfire Configuration

Logfire provides observability for both the Pydantic AI agent operations and the Starlette HTTP/WebSocket server. The configuration uses conditional sending to ensure the application works without Logfire credentials.

### Instrumentation Strategy

```mermaid
graph TB
    subgraph "Logfire Instrumentation Points"
        Config["logfire.configure()<br/>send_to_logfire='if-token-present'"]
        PydanticInstr["logfire.instrument_pydantic_ai()"]
        StarletteInstr["logfire.instrument_starlette(app)"]
    end
    
    subgraph "Monitored Components"
        AgentOps["Pydantic AI Agent<br/>- LLM requests<br/>- Tool executions<br/>- Message flow"]
        HTTPOps["Starlette Server<br/>- HTTP requests<br/>- WebSocket connections<br/>- Response times"]
    end
    
    Config --> PydanticInstr
    Config --> StarletteInstr
    PydanticInstr --> AgentOps
    StarletteInstr --> HTTPOps
    
    style Config fill:#f9f9f9
    style AgentOps fill:#f9f9f9
    style HTTPOps fill:#f9f9f9
```

**Diagram: Logfire instrumentation architecture showing configuration and monitored components**

**Configuration Details:**

- **Conditional Sending** (`send_to_logfire='if-token-present'`): Only sends telemetry if a Logfire token is configured via environment variables. This allows the application to run without Logfire credentials during development.
- **Pydantic AI Instrumentation** (`instrument_pydantic_ai()`): Captures all agent interactions including LLM calls, tool executions, and reasoning steps.
- **Starlette Instrumentation** (`instrument_starlette(app)`): Monitors HTTP/WebSocket requests, response times, and error rates.

Sources: [agent/chatbot/server.py:13-14,28]()

---

## ASGI Application Creation

The core of the server is the `app` variable, which is created by calling `agent.to_web()`. This method is provided by Pydantic AI and generates a complete Starlette application with HTTP and WebSocket endpoints.

### Application Structure

```mermaid
graph TB
    AgentToWeb["agent.to_web()"] --> StarletteApp["Starlette ASGI Application"]
    
    StarletteApp --> HTTPEndpoints["HTTP Endpoints"]
    StarletteApp --> WSEndpoints["WebSocket Endpoints"]
    StarletteApp --> ConfigEndpoint["/api/configure"]
    
    HTTPEndpoints --> ChatEndpoint["/api/chat<br/>(POST)"]
    WSEndpoints --> ChatWS["/api/chat<br/>(WebSocket)"]
    
    ConfigEndpoint --> ModelsList["Returns available models"]
    ConfigEndpoint --> ToolsList["Returns available tools"]
    
    ChatEndpoint --> StreamingResp["Streaming SSE response"]
    ChatWS --> BidirectionalStream["Bidirectional streaming"]
    
    style AgentToWeb fill:#f9f9f9
    style StarletteApp fill:#f9f9f9
```

**Diagram: Application structure generated by agent.to_web() showing endpoint hierarchy**

The `agent.to_web()` method automatically generates:

1. **Configuration Endpoint** (`/api/configure`): Returns the list of available models and tools configured for the agent
2. **Chat HTTP Endpoint** (`/api/chat`): Handles POST requests and returns streaming Server-Sent Events (SSE) responses
3. **Chat WebSocket Endpoint** (`/api/chat`): Provides bidirectional streaming for real-time chat interactions

Sources: [agent/chatbot/server.py:16-27]()

---

## Model Configuration

The server configures multiple LLM models through the `models` parameter of `agent.to_web()`. Each model is mapped from a user-friendly display name to a Pydantic AI model identifier.

### Configured Models

| Display Name | Model Identifier | Provider |
|--------------|------------------|----------|
| Claude Sonnet 4.5 | `anthropic:claude-sonnet-4-5` | Anthropic |
| GPT 5 | `openai-responses:gpt-5` | OpenAI |
| Gemini 2.5 Pro | `google-gla:gemini-2.5-pro` | Google |

```mermaid
graph LR
    ModelConfig["models dictionary"] --> Claude["'Claude Sonnet 4.5':<br/>'anthropic:claude-sonnet-4-5'"]
    ModelConfig --> GPT["'GPT 5':<br/>'openai-responses:gpt-5'"]
    ModelConfig --> Gemini["'Gemini 2.5 Pro':<br/>'google-gla:gemini-2.5-pro'"]
    
    Claude --> AnthropicAPI["Anthropic API"]
    GPT --> OpenAIAPI["OpenAI API"]
    Gemini --> GoogleAPI["Google Gemini API"]
    
    style ModelConfig fill:#f9f9f9
```

**Diagram: Model configuration mapping from display names to provider-specific identifiers**

The model identifiers follow Pydantic AI's naming convention: `provider:model-name`. The frontend presents the display names to users, while the backend uses the model identifiers for API calls.

Sources: [agent/chatbot/server.py:17-21]()

---

## Builtin Tools Setup

The server configures three builtin tools that extend the agent's capabilities beyond text generation. These tools are provided by the `pydantic_ai.builtin_tools` module.

### Configured Tools

```mermaid
graph TB
    BuiltinTools["builtin_tools list"] --> WebSearch["WebSearchTool()"]
    BuiltinTools --> CodeExec["CodeExecutionTool()"]
    BuiltinTools --> ImageGen["ImageGenerationTool()"]
    
    WebSearch --> WebSearchDesc["Searches the web for<br/>current information"]
    CodeExec --> CodeExecDesc["Executes Python code<br/>in a sandbox"]
    ImageGen --> ImageGenDesc["Generates images using<br/>AI image models"]
    
    style BuiltinTools fill:#f9f9f9
```

**Diagram: Builtin tools configuration and their capabilities**

| Tool Class | Import | Purpose |
|------------|--------|---------|
| `WebSearchTool` | `pydantic_ai.builtin_tools` | Searches the web for current information and returns results |
| `CodeExecutionTool` | `pydantic_ai.builtin_tools` | Executes Python code in a sandboxed environment |
| `ImageGenerationTool` | `pydantic_ai.builtin_tools` | Generates images using AI image generation models |

The tools are instantiated and passed to `agent.to_web()` where they become available to the agent during chat interactions. The agent can decide when to use these tools based on user requests.

Sources: [agent/chatbot/server.py:4-8,22-26]()

---

## Dependencies and Package Management

The server's dependencies are defined in `pyproject.toml` and locked in `uv.lock`. The project uses `uv` for Python package management.

### Core Dependencies

```mermaid
graph TB
    Server["chatbot.server"] --> Starlette["starlette>=0.48.0"]
    Server --> FastAPI["fastapi>=0.117.1"]
    Server --> Logfire["logfire[fastapi,starlette]>=4.9.0"]
    Server --> PydanticAI["pydantic-ai-slim[anthropic,cli,google,openai]>=1.14.0"]
    Server --> Uvicorn["uvicorn>=0.37.0"]
    
    PydanticAI --> Anthropic["anthropic"]
    PydanticAI --> GoogleGenai["google-genai"]
    PydanticAI --> OpenAI["openai (via extras)"]
    
    Logfire --> LogfireSDK["Logfire observability SDK"]
    
    Uvicorn --> ASGI["ASGI server implementation"]
    
    style Server fill:#f9f9f9
    style PydanticAI fill:#f9f9f9
```

**Diagram: Server dependency graph showing core packages and their relationships**

### Key Package Details

| Package | Version | Purpose |
|---------|---------|---------|
| `starlette` | ≥0.48.0 | ASGI framework providing routing and middleware |
| `fastapi` | ≥0.117.1 | High-level web framework built on Starlette |
| `logfire` | ≥4.9.0 | Observability platform with FastAPI/Starlette instrumentation |
| `pydantic-ai-slim` | ≥1.14.0 | AI agent framework with LLM provider integrations |
| `uvicorn` | ≥0.37.0 | ASGI server for serving the Starlette application |

**Pydantic AI Extras:**

The `pydantic-ai-slim[anthropic,cli,google,openai]` specification includes:
- `anthropic`: Anthropic Claude API client
- `cli`: Command-line interface utilities
- `google`: Google Gemini API client
- `openai`: OpenAI API client (for GPT models)

### Running the Server

The server is typically started using Uvicorn:

```bash
uvicorn chatbot.server:app --host 0.0.0.0 --port 38001 --reload
```

Where:
- `chatbot.server:app` references the `app` variable in [agent/chatbot/server.py:16]()
- `--port 38001` matches the port configured in the frontend Vite proxy
- `--reload` enables auto-reload on code changes (development only)

Sources: [agent/pyproject.toml:1-27](), [agent/uv.lock:1-100]() (sample)

---

## Environment Variables

While not explicitly configured in `server.py`, the server relies on several environment variables for LLM API authentication and Logfire configuration:

| Variable | Purpose | Required |
|----------|---------|----------|
| `ANTHROPIC_API_KEY` | Anthropic Claude API authentication | When using Claude models |
| `OPENAI_API_KEY` | OpenAI API authentication | When using GPT models |
| `GOOGLE_API_KEY` | Google Gemini API authentication | When using Gemini models |
| `LOGFIRE_TOKEN` | Logfire platform authentication | Optional (see conditional sending) |

The `send_to_logfire='if-token-present'` configuration ensures the server runs without errors even when `LOGFIRE_TOKEN` is not set, making local development easier.

Sources: [agent/chatbot/server.py:13]()

---

# Page: Pydantic AI Agent

# Pydantic AI Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/chatbot/agent.py](agent/chatbot/agent.py)
- [agent/chatbot/server.py](agent/chatbot/server.py)
- [agent/pyproject.toml](agent/pyproject.toml)

</details>



## Purpose and Scope

This document describes the core Pydantic AI agent implementation used for documentation question-answering in the chat interface. The agent orchestrates interactions with LLM providers and provides specialized tools for searching and retrieving documentation from both Pydantic AI and Logfire repositories.

For information about how the agent is integrated into the web server and exposed as HTTP/WebSocket endpoints, see [Server Configuration](#5.1). For details on LLM provider integration and built-in tools (web search, code execution, image generation), see [LLM Integration & Tools](#5.3).

**Sources:** [agent/chatbot/agent.py:1-59](), [agent/chatbot/server.py:1-29]()

---

## Agent Architecture Overview

The Pydantic AI agent is defined in [agent/chatbot/agent.py:9-11]() as a single `pydantic_ai.Agent` instance that serves as the central orchestrator for documentation queries. The agent is configured with comprehensive system instructions and equipped with three specialized tools for accessing documentation.

### Agent Component Structure

```mermaid
graph TB
    AgentInstance["agent<br/>(pydantic_ai.Agent)"]
    Instructions["System Instructions<br/>(agent.instructions)"]
    ToolRegistry["Tool Registry"]
    
    subgraph "Documentation Tools"
        SearchDocs["search_docs()<br/>@agent.tool_plain"]
        GetDocsFile["get_docs_file()<br/>@agent.tool_plain"]
        GetTOC["get_table_of_contents()<br/>agent.tool_plain"]
    end
    
    subgraph "Data Access Layer"
        LanceDB["open_populated_table()<br/>LanceDB Connection"]
        Filesystem["get_docs_dir()<br/>get_markdown()"]
        TOCGenerator["get_table_of_contents()<br/>from chatbot.data"]
    end
    
    subgraph "External Systems"
        LLMProviders["LLM Providers<br/>(via server.py models)"]
        VectorStore["LanceDB Vector Store<br/>(chatbot/db.py)"]
        DocsFiles["Documentation Files<br/>(.md files)"]
    end
    
    AgentInstance --> Instructions
    AgentInstance --> ToolRegistry
    
    ToolRegistry --> SearchDocs
    ToolRegistry --> GetDocsFile
    ToolRegistry --> GetTOC
    
    SearchDocs --> LanceDB
    GetDocsFile --> Filesystem
    GetTOC --> TOCGenerator
    
    LanceDB --> VectorStore
    Filesystem --> DocsFiles
    TOCGenerator --> DocsFiles
    
    AgentInstance --> LLMProviders
```

**Sources:** [agent/chatbot/agent.py:9-59](), [agent/chatbot/server.py:16-27]()

---

## Agent Configuration

### System Instructions

The agent is configured with detailed system instructions [agent/chatbot/agent.py:10]() that define its behavior and capabilities:

| Aspect | Configuration |
|--------|---------------|
| **Primary Purpose** | Answer questions about Pydantic AI (agent framework) and Logfire (observability platform) |
| **Search Strategy** | Start with `search_docs` tool using hybrid semantic/keyword search |
| **Search Behavior** | Perform 1-2 searches maximum (not more than 3) |
| **URL Mapping** | `foo/bar.md` → `https://ai.pydantic.dev/foo/bar/` (Pydantic AI)<br/>`foo/bar.md` → `https://logfire.pydantic.dev/docs/foo/bar/` (Logfire) |
| **File Retrieval** | Use `get_docs_file` when search results incomplete |
| **Structure Discovery** | Use `get_table_of_contents` to see available files and sections |
| **Response Format** | Summarize search results with URLs (user doesn't see raw results) |

The instructions emphasize that the agent should not over-search and must provide summaries rather than raw search results to users.

**Sources:** [agent/chatbot/agent.py:10]()

### Repository Support

The agent supports two documentation repositories through the `Repo` enum:

```mermaid
graph LR
    Agent["agent (pydantic_ai.Agent)"]
    
    subgraph "Supported Repos"
        PydanticAI["Repo.PYDANTIC_AI<br/>'pydantic-ai'"]
        Logfire["Repo.LOGFIRE<br/>'logfire'"]
    end
    
    subgraph "Documentation Locations"
        PydanticDocs["Pydantic AI Docs<br/>ai.pydantic.dev"]
        LogfireDocs["Logfire Docs<br/>logfire.pydantic.dev/docs"]
    end
    
    Agent -->|query param| PydanticAI
    Agent -->|query param| Logfire
    
    PydanticAI --> PydanticDocs
    Logfire --> LogfireDocs
```

**Sources:** [agent/chatbot/agent.py:5](), [agent/chatbot/data.py]()

---

## Documentation Tools

The agent provides three tools decorated with `@agent.tool_plain` that enable comprehensive access to documentation content.

### Tool Overview

```mermaid
graph TB
    subgraph "Tool Functions"
        SearchTool["search_docs(repo, query)"]
        FileTool["get_docs_file(repo, filename)"]
        TOCTool["get_table_of_contents(repo)"]
    end
    
    subgraph "Tool Capabilities"
        SearchCap["Hybrid Search<br/>Semantic + Keyword<br/>Returns top 10 results<br/>Deduplicates chunks"]
        FileCap["Full File Retrieval<br/>Auto-appends .md<br/>Returns complete text<br/>Validates existence"]
        TOCCap["File Structure<br/>Lists all files<br/>Shows sections<br/>Provides preview"]
    end
    
    subgraph "Data Sources"
        VectorDB["LanceDB Table<br/>Vector + FTS columns"]
        FileSystem["Filesystem<br/>.md files"]
        MetadataFS["Filesystem + Parser<br/>Frontmatter + Headers"]
    end
    
    SearchTool --> SearchCap
    FileTool --> FileCap
    TOCTool --> TOCCap
    
    SearchCap --> VectorDB
    FileCap --> FileSystem
    TOCCap --> MetadataFS
```

**Sources:** [agent/chatbot/agent.py:13-53]()

### search_docs Tool

The `search_docs` function [agent/chatbot/agent.py:27-52]() performs hybrid search combining semantic vector search with full-text search:

**Function Signature:**
```python
@agent.tool_plain
def search_docs(repo: Repo, query: str)
```

**Search Implementation:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `query_type` | `'hybrid'` | Combines vector and keyword search |
| `vector_column_name` | `'vector'` | Column containing embeddings |
| `fts_columns` | `'text'` | Full-text search column |
| `limit` | `10` | Maximum results returned |

**Deduplication Logic:**

The tool implements sophisticated deduplication [agent/chatbot/agent.py:41-50]() to prevent returning multiple overlapping chunks from the same file section. A result is filtered out if:
- Another result exists from the same path (`r['path'] == r2['path']`)
- The headers are a prefix of another result's headers (`r['headers'][: len(r2['headers'])] == r2['headers']`)

This ensures that if both a parent section and child section match, only the more specific (child) result is returned.

**Output Format:** Results are joined with `'\n\n---------\n\n'` separator [agent/chatbot/agent.py:52]().

**Sources:** [agent/chatbot/agent.py:27-52]()

### get_docs_file Tool

The `get_docs_file` function [agent/chatbot/agent.py:16-24]() retrieves the complete text of a documentation file:

**Function Signature:**
```python
@agent.tool_plain
def get_docs_file(repo: Repo, filename: str)
```

**Behavior:**

| Step | Implementation | Line Reference |
|------|----------------|----------------|
| 1. Normalize filename | Auto-appends `.md` if missing | [agent/chatbot/agent.py:19-20]() |
| 2. Resolve path | `get_docs_dir(repo) / filename` | [agent/chatbot/agent.py:21]() |
| 3. Validate existence | Check `path.exists()` | [agent/chatbot/agent.py:22]() |
| 4. Return content | `get_markdown(path)` or error | [agent/chatbot/agent.py:23-24]() |

This tool is typically used when `search_docs` returns incomplete information or the agent needs the full context of a specific documentation file.

**Sources:** [agent/chatbot/agent.py:16-24]()

### get_table_of_contents Tool

The `get_table_of_contents` function is registered using `agent.tool_plain(get_table_of_contents)` [agent/chatbot/agent.py:13]() and imported from `chatbot.data` [agent/chatbot/agent.py:5](). This tool provides an overview of all available documentation files and their section structure, allowing the agent to discover what documentation exists before requesting specific files.

**Sources:** [agent/chatbot/agent.py:5](), [agent/chatbot/agent.py:13]()

---

## Web Integration

### Agent-to-Web Conversion

The agent is exposed as a web service using the `agent.to_web()` method [agent/chatbot/server.py:16-27]():

```mermaid
graph TB
    AgentDef["agent<br/>(pydantic_ai.Agent)"]
    ToWeb["agent.to_web()"]
    
    subgraph "Configuration Parameters"
        Models["models dict"]
        BuiltinTools["builtin_tools list"]
    end
    
    subgraph "Model Mappings"
        Claude["'Claude Sonnet 4.5'<br/>→ anthropic:claude-sonnet-4-5"]
        GPT["'GPT 5'<br/>→ openai-responses:gpt-5"]
        Gemini["'Gemini 2.5 Pro'<br/>→ google-gla:gemini-2.5-pro"]
    end
    
    subgraph "Built-in Tools"
        WebSearch["WebSearchTool()"]
        CodeExec["CodeExecutionTool()"]
        ImageGen["ImageGenerationTool()"]
    end
    
    subgraph "Output"
        StarletteApp["app<br/>(Starlette Application)"]
        HTTPEndpoints["/api/chat<br/>HTTP & WebSocket"]
    end
    
    AgentDef --> ToWeb
    ToWeb --> Models
    ToWeb --> BuiltinTools
    
    Models --> Claude
    Models --> GPT
    Models --> Gemini
    
    BuiltinTools --> WebSearch
    BuiltinTools --> CodeExec
    BuiltinTools --> ImageGen
    
    ToWeb --> StarletteApp
    StarletteApp --> HTTPEndpoints
```

**Sources:** [agent/chatbot/server.py:16-27]()

### Model Configuration

The `models` parameter [agent/chatbot/server.py:17-21]() defines available LLM providers with human-readable names mapped to provider-specific identifiers:

```python
models={
    'Claude Sonnet 4.5': 'anthropic:claude-sonnet-4-5',
    'GPT 5': 'openai-responses:gpt-5',
    'Gemini 2.5 Pro': 'google-gla:gemini-2.5-pro',
}
```

These names appear in the frontend's model selection dropdown, allowing users to choose which LLM processes their queries.

**Sources:** [agent/chatbot/server.py:17-21]()

### Built-in Tools

The `builtin_tools` parameter [agent/chatbot/server.py:22-26]() adds three general-purpose tools beyond the documentation-specific tools:

| Tool | Purpose |
|------|---------|
| `WebSearchTool()` | Searches the web for current information |
| `CodeExecutionTool()` | Executes code snippets safely |
| `ImageGenerationTool()` | Generates images from prompts |

These tools are available to the agent in addition to the three documentation tools (`search_docs`, `get_docs_file`, `get_table_of_contents`).

**Sources:** [agent/chatbot/server.py:22-26](), [agent/chatbot/server.py:4-8]()

---

## Search Mechanism Deep Dive

### Hybrid Search Architecture

The `search_docs` tool uses LanceDB's hybrid search capability to combine semantic vector search with traditional keyword search:

```mermaid
graph TB
    Query["User Query<br/>(text string)"]
    
    subgraph "Hybrid Search Process"
        VectorSearch["Vector Search<br/>(Semantic)"]
        FTSSearch["Full-Text Search<br/>(Keyword)"]
        Combine["Combine & Rank<br/>Results"]
    end
    
    subgraph "LanceDB Table"
        VectorCol["vector column<br/>(embeddings)"]
        TextCol["text column<br/>(FTS indexed)"]
        PathCol["path column<br/>(file path)"]
        HeadersCol["headers column<br/>(section hierarchy)"]
    end
    
    subgraph "Post-Processing"
        Limit["Limit to 10 results"]
        Dedupe["Deduplicate<br/>overlapping chunks"]
        Join["Join with separators"]
    end
    
    Results["Formatted Results<br/>(string)"]
    
    Query --> VectorSearch
    Query --> FTSSearch
    
    VectorSearch --> VectorCol
    FTSSearch --> TextCol
    
    VectorCol --> Combine
    TextCol --> Combine
    PathCol --> Dedupe
    HeadersCol --> Dedupe
    
    Combine --> Limit
    Limit --> Dedupe
    Dedupe --> Join
    Join --> Results
```

**Sources:** [agent/chatbot/agent.py:27-52]()

### Query Types and Strategy

The agent instructions [agent/chatbot/agent.py:10]() specify that the hybrid search works with both query types:

| Query Type | Example | Search Mode |
|------------|---------|-------------|
| **Keywords** | "errors debugging logs" | Emphasizes FTS |
| **Natural Language** | "How do I view error logs?" | Emphasizes vector similarity |
| **Hybrid** | Combination of both | Balanced ranking |

The hybrid approach ensures good results regardless of how users phrase their queries.

**Sources:** [agent/chatbot/agent.py:10](), [agent/chatbot/agent.py:33-34]()

### Deduplication Algorithm

The deduplication logic [agent/chatbot/agent.py:41-50]() prevents redundant results:

**Example scenario:**
- Result A: `path='installation.md', headers=['Prerequisites']`
- Result B: `path='installation.md', headers=['Prerequisites', 'Python Version']`

Result A would be filtered out because:
1. Same path as Result B
2. A's headers `['Prerequisites']` are a prefix of B's headers `['Prerequisites', 'Python Version']`

This keeps only the more specific subsection (Result B).

**Sources:** [agent/chatbot/agent.py:41-50]()

---

## Tool Execution Flow

### Complete Tool Interaction Sequence

```mermaid
sequenceDiagram
    participant LLM as "LLM Provider"
    participant Agent as "agent<br/>(pydantic_ai.Agent)"
    participant SearchTool as "search_docs()"
    participant FileTool as "get_docs_file()"
    participant TOCTool as "get_table_of_contents()"
    participant LanceDB as "LanceDB Table"
    participant FS as "Filesystem"
    
    LLM->>Agent: User query received
    Agent->>Agent: Analyze query
    
    alt Initial Search
        Agent->>SearchTool: search_docs(repo, query)
        SearchTool->>LanceDB: Hybrid search
        LanceDB-->>SearchTool: 10 results
        SearchTool->>SearchTool: Deduplicate
        SearchTool-->>Agent: Formatted results
    end
    
    alt Need Full File
        Agent->>FileTool: get_docs_file(repo, filename)
        FileTool->>FS: Read .md file
        FS-->>FileTool: Full markdown
        FileTool-->>Agent: Complete text
    end
    
    alt Discover Structure
        Agent->>TOCTool: get_table_of_contents(repo)
        TOCTool->>FS: Parse all files
        FS-->>TOCTool: File list + sections
        TOCTool-->>Agent: TOC structure
    end
    
    Agent->>Agent: Generate response
    Agent-->>LLM: Response with URLs
```

**Sources:** [agent/chatbot/agent.py:9-59]()

---

## Dependencies and Imports

### Core Dependencies

The agent implementation relies on several key dependencies defined in [agent/pyproject.toml:1-21]():

| Dependency | Version | Purpose |
|------------|---------|---------|
| `pydantic-ai-slim[anthropic,cli,google,openai]` | >=1.14.0 | Core agent framework with LLM provider support |
| `lancedb` | >=0.25.0 | Vector database for hybrid search |
| `sentence-transformers` | >=5.1.1 | Text embeddings for semantic search |
| `python-frontmatter` | >=1.1.0 | Parse markdown frontmatter |
| `markdown2` | >=2.5.4 | Markdown processing |
| `langchain-text-splitters` | >=0.3.11 | Document chunking |

**Sources:** [agent/pyproject.toml:5-21]()

### Import Structure

The agent module imports [agent/chatbot/agent.py:1-6]():

```python
from typing import Any, cast
import pydantic_ai
from chatbot.data import Repo, get_docs_dir, get_markdown, get_table_of_contents
from chatbot.db import open_populated_table
```

**Sources:** [agent/chatbot/agent.py:1-6]()

---

## CLI Testing Interface

The agent can be tested directly from the command line using `agent.to_cli_sync()` [agent/chatbot/agent.py:58](). This provides an interactive REPL for testing agent behavior without running the full web server:

```python
if __name__ == '__main__':
    agent.to_cli_sync()
```

This is useful for:
- Testing search queries
- Validating tool behavior
- Debugging agent instructions
- Experimenting with prompts

**Sources:** [agent/chatbot/agent.py:55-58]()

---

# Page: LLM Integration & Tools

# LLM Integration & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/chatbot/agent.py](agent/chatbot/agent.py)
- [agent/chatbot/server.py](agent/chatbot/server.py)
- [agent/pyproject.toml](agent/pyproject.toml)

</details>



## Purpose & Scope

This page documents how the backend integrates with multiple Large Language Model (LLM) providers and implements the tools system. It covers:

- Configuration and routing of LLM providers (Claude, GPT, Gemini)
- Registration and implementation of built-in tools (web search, code execution, image generation)
- The relationship between model/tool configuration and the web interface
- How tools are made available to both the agent and the frontend

For information about the Pydantic AI agent itself and its documentation-specific tools, see [Pydantic AI Agent](#5.2). For server configuration and routing, see [Server Configuration](#5.1).

---

## LLM Provider Integration

### Model Configuration

The system integrates with three LLM providers through the `agent.to_web()` configuration in [agent/chatbot/server.py:16-27](). This method creates a web interface for the agent and defines which models are available:

```python
models={
    'Claude Sonnet 4.5': 'anthropic:claude-sonnet-4-5',
    'GPT 5': 'openai-responses:gpt-5',
    'Gemini 2.5 Pro': 'google-gla:gemini-2.5-pro',
}
```

Each entry maps a human-readable display name to a Pydantic AI model identifier that specifies:
- **Provider prefix**: `anthropic:`, `openai-responses:`, or `google-gla:`
- **Model name**: The specific model version to use

### Provider Dependencies

The required LLM provider libraries are specified in [agent/pyproject.toml:13]():

```toml
pydantic-ai-slim[anthropic,cli,google,openai]>=1.14.0
```

The `pydantic-ai-slim` package with provider extras ensures all necessary API client libraries are installed without unnecessary dependencies.

### Model Routing Mechanism

```mermaid
graph TB
    Frontend["Frontend<br/>Model Selector"]
    ToWeb["agent.to_web()<br/>Web Interface Generator"]
    ModelConfig["models Dictionary<br/>{'Claude Sonnet 4.5': 'anthropic:...', ...}"]
    Router["Pydantic AI<br/>Model Router"]
    
    Anthropic["Anthropic API<br/>Claude Models"]
    OpenAI["OpenAI API<br/>GPT Models"]
    Google["Google API<br/>Gemini Models"]
    
    Frontend -->|"User selects model"| ToWeb
    ToWeb --> ModelConfig
    ModelConfig --> Router
    
    Router -->|"anthropic:*"| Anthropic
    Router -->|"openai-responses:*"| OpenAI
    Router -->|"google-gla:*"| Google
    
    ToWeb -.->|"Exposes config via<br/>/api/configure"| Frontend
```

**Sources:** [agent/chatbot/server.py:16-27]()

The model routing process works as follows:

1. **Configuration Phase**: The `models` dictionary defines available options
2. **Frontend Discovery**: The `/api/configure` endpoint exposes this configuration to the frontend
3. **User Selection**: Frontend displays model names for user selection
4. **Request Routing**: When a chat message is sent with a selected model, Pydantic AI routes to the appropriate provider based on the prefix

---

## Built-in Tools System

### Available Built-in Tools

The system provides three built-in tools that extend the agent's capabilities beyond documentation search. These are registered in [agent/chatbot/server.py:22-26]():

| Tool | Class | Purpose |
|------|-------|---------|
| Web Search | `WebSearchTool` | Performs internet searches to retrieve current information |
| Code Execution | `CodeExecutionTool` | Executes Python code snippets in a sandboxed environment |
| Image Generation | `ImageGenerationTool` | Generates images based on text prompts |

### Tool Registration

Tools are registered through the `builtin_tools` parameter of `agent.to_web()`:

```python
builtin_tools=[
    WebSearchTool(),
    CodeExecutionTool(),
    ImageGenerationTool(),
]
```

These tools are imported from `pydantic_ai.builtin_tools` ([agent/chatbot/server.py:4-8]()) and are instantiated with default configurations.

**Sources:** [agent/chatbot/server.py:4-8, 22-26]()

### Tool Architecture Diagram

```mermaid
graph TB
    subgraph "Server Configuration"
        ToWeb["agent.to_web()"]
        BuiltinParam["builtin_tools parameter"]
    end
    
    subgraph "Built-in Tools"
        WebSearch["WebSearchTool()"]
        CodeExec["CodeExecutionTool()"]
        ImageGen["ImageGenerationTool()"]
    end
    
    subgraph "Documentation Tools"
        SearchDocs["search_docs()<br/>@agent.tool_plain"]
        GetFile["get_docs_file()<br/>@agent.tool_plain"]
        GetTOC["get_table_of_contents<br/>agent.tool_plain()"]
    end
    
    subgraph "Runtime"
        AgentCore["Pydantic AI Agent"]
        ToolRegistry["Tool Registry"]
        LLM["LLM Provider"]
    end
    
    ToWeb --> BuiltinParam
    BuiltinParam --> WebSearch
    BuiltinParam --> CodeExec
    BuiltinParam --> ImageGen
    
    SearchDocs --> AgentCore
    GetFile --> AgentCore
    GetTOC --> AgentCore
    
    WebSearch --> ToolRegistry
    CodeExec --> ToolRegistry
    ImageGen --> ToolRegistry
    
    AgentCore --> ToolRegistry
    ToolRegistry <--> LLM
```

**Sources:** [agent/chatbot/server.py:16-27](), [agent/chatbot/agent.py:13, 16-28]()

---

## Tool Execution Flow

### Documentation Tools vs Built-in Tools

The agent has two types of tools:

1. **Documentation Tools** (defined in [agent/chatbot/agent.py]()):
   - `search_docs`: Hybrid search across documentation
   - `get_docs_file`: Retrieve full documentation files
   - `get_table_of_contents`: Get documentation structure
   - Registered using `@agent.tool_plain` decorator

2. **Built-in Tools** (from `pydantic_ai.builtin_tools`):
   - Registered via `builtin_tools` parameter in `agent.to_web()`
   - Available only when user explicitly enables them in the frontend

### Tool Availability Control

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant ToWeb as "agent.to_web()"
    participant Agent as "Pydantic AI Agent"
    participant LLM
    
    User->>Frontend: "Enable web search tool"
    Frontend->>ToWeb: "POST /api/chat<br/>{tools: ['web_search']}"
    
    Note over ToWeb: "Filters builtin_tools<br/>based on request"
    
    ToWeb->>Agent: "Process with enabled tools"
    
    Agent->>LLM: "Tool definitions included in prompt"
    
    opt "LLM decides to use tool"
        LLM-->>Agent: "Tool call: web_search"
        Agent->>Agent: "Execute WebSearchTool()"
        Agent-->>LLM: "Tool result"
    end
    
    Note over Agent: "Documentation tools<br/>always available"
```

**Sources:** [agent/chatbot/server.py:16-27]()

The `agent.to_web()` method handles tool availability:
- **Documentation tools**: Always available (part of the agent definition)
- **Built-in tools**: Only included in the LLM context when user enables them via frontend controls
- The web interface filters the `builtin_tools` list based on the incoming request's tool selections

---

## Configuration Exposure to Frontend

### Model and Tool Configuration Endpoint

The `/api/configure` endpoint (automatically created by `agent.to_web()`) exposes the available models and tools to the frontend:

```mermaid
graph LR
    ServerConfig["server.py Configuration"]
    ToWeb["agent.to_web()"]
    ConfigEndpoint["/api/configure endpoint"]
    Frontend["Frontend<br/>Model & Tool Selectors"]
    
    ServerConfig -->|"models={...}<br/>builtin_tools=[...]"| ToWeb
    ToWeb -->|"Auto-generates"| ConfigEndpoint
    ConfigEndpoint -->|"GET /api/configure<br/>{models: {...}, tools: [...]}"| Frontend
```

**Sources:** [agent/chatbot/server.py:16-27]()

### Configuration Response Structure

When the frontend calls `/api/configure`, it receives:

```json
{
  "models": {
    "Claude Sonnet 4.5": "anthropic:claude-sonnet-4-5",
    "GPT 5": "openai-responses:gpt-5",
    "Gemini 2.5 Pro": "google-gla:gemini-2.5-pro"
  },
  "tools": [
    {"id": "web_search", "name": "Web Search", ...},
    {"id": "code_execution", "name": "Code Execution", ...},
    {"id": "image_generation", "name": "Image Generation", ...}
  ]
}
```

This allows the frontend to:
- Dynamically populate model selection dropdown
- Display available tools with toggle controls
- Send tool selections back in chat requests

---

## Instrumentation and Observability

### Logfire Integration

The LLM interactions and tool executions are instrumented using Logfire ([agent/chatbot/server.py:13-14, 28]()):

```python
logfire.configure(send_to_logfire='if-token-present')
logfire.instrument_pydantic_ai()
logfire.instrument_starlette(app)
```

Key instrumentation points:

| Instrumentation | Purpose |
|-----------------|---------|
| `instrument_pydantic_ai()` | Traces agent runs, LLM calls, tool executions, and reasoning steps |
| `instrument_starlette(app)` | Traces HTTP requests, responses, and streaming events |
| `'if-token-present'` | Only sends telemetry if Logfire token is configured (allows running without setup) |

### Observable Metrics

The Logfire instrumentation captures:
- **Model Selection**: Which LLM provider/model was used for each request
- **Tool Execution**: When tools are called, their inputs, and outputs
- **Token Usage**: Token consumption per provider
- **Latency**: Response times for LLM calls and tool executions
- **Error Tracking**: Failed tool executions or API errors

**Sources:** [agent/chatbot/server.py:13-14, 28]()

---

## Summary

The LLM integration and tools system in this codebase:

1. **Supports Multiple Providers**: Claude (Anthropic), GPT (OpenAI), and Gemini (Google) via Pydantic AI's model router
2. **Two-Tier Tool System**: Documentation tools (always available) and built-in tools (user-controlled)
3. **Dynamic Configuration**: Models and tools are exposed to frontend via `/api/configure`
4. **Full Observability**: All LLM calls and tool executions are instrumented with Logfire
5. **Flexible Tool Control**: Users can enable/disable built-in tools per conversation while documentation tools remain constant

The configuration in [agent/chatbot/server.py]() serves as the single source of truth for both backend routing and frontend UI generation.

**Sources:** [agent/chatbot/server.py](), [agent/pyproject.toml]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [eslint.config.ts](eslint.config.ts)
- [lefthook.yml](lefthook.yml)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides an overview of the development workflow for the Pydantic AI Chat UI repository. It covers the daily development cycle, available scripts, and the automated quality enforcement systems that ensure code consistency and reliability.

For detailed information on specific aspects:
- Code quality tools configuration and usage: see [Code Quality Tools](#6.1)
- Git hooks and commit message conventions: see [Git Hooks & Commit Standards](#6.2)
- Dependency management with pnpm and uv: see [Dependency Management](#6.3)

For information about the build and deployment process, see [Deployment & Release](#7).

## Development Environment

The repository uses a dual-environment setup with separate package managers and toolchains for frontend and backend:

| Component | Package Manager | Configuration File | Virtual Environment |
|-----------|----------------|-------------------|---------------------|
| Frontend (React/TypeScript) | pnpm 10.27.0 | [package.json:1-96]() | node_modules/ |
| Backend (Python) | uv | agent/pyproject.toml | agent/.venv/ |

Both environments must be set up for full-stack development. See [Installation](#2.1) for setup instructions.

**Sources:** [package.json:1-96](), [.gitignore:10-28]()

## Development Cycle

### Daily Workflow Diagram

```mermaid
graph TB
    Start["Developer starts work"]
    Checkout["git checkout -b feature-branch"]
    Install["Install dependencies<br/>(pnpm install / uv sync)"]
    
    subgraph DevLoop["Development Loop"]
        Code["Write code<br/>(TypeScript/Python)"]
        DevServer["Run dev servers<br/>(pnpm run dev + dev:server)"]
        Test["Manual testing<br/>in browser"]
        Debug["Debug & iterate"]
    end
    
    subgraph QualityChecks["Pre-Commit Quality Checks"]
        Stage["git add files"]
        PreCommit["Lefthook pre-commit hook"]
        Lint["ESLint check<br/>(*.ts, *.tsx)"]
        Format["Prettier format<br/>(*.ts, *.tsx, *.json, *.md)"]
        TypeCheck["TypeScript typecheck<br/>(*.ts, *.tsx)"]
        YAML["yaml-lint<br/>(*.yaml, *.yml)"]
        TOML["taplo check<br/>(*.toml)"]
        Spell["cspell<br/>(code files, markdown)"]
    end
    
    subgraph CommitProcess["Commit Process"]
        Commit["git commit -m 'message'"]
        CommitMsg["Lefthook commit-msg hook"]
        CommitLint["Commitlint validation<br/>(conventional format)"]
    end
    
    Success["Commit successful"]
    Push["git push origin feature-branch"]
    PR["Create Pull Request"]
    CI["GitHub Actions CI runs"]
    
    Start --> Checkout
    Checkout --> Install
    Install --> Code
    Code --> DevServer
    DevServer --> Test
    Test --> Debug
    Debug --> Code
    
    Test --> Stage
    Stage --> PreCommit
    PreCommit --> Lint
    PreCommit --> Format
    PreCommit --> TypeCheck
    PreCommit --> YAML
    PreCommit --> TOML
    PreCommit --> Spell
    
    Lint --> Commit
    Format --> Commit
    TypeCheck --> Commit
    YAML --> Commit
    TOML --> Commit
    Spell --> Commit
    
    Commit --> CommitMsg
    CommitMsg --> CommitLint
    CommitLint --> Success
    Success --> Push
    Push --> PR
    PR --> CI
```

**Sources:** [lefthook.yml:1-28](), [package.json:15-24]()

## Available Scripts

### Frontend Scripts

The following scripts are defined in [package.json:15-24]() and executed via `pnpm run <script>`:

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `BACKEND_PORT=38001 vite` | Start Vite dev server on port 5173, proxy `/api` to port 38001 |
| `dev:server` | `cd agent && uv run uvicorn chatbot.server:app --port 38001` | Start Python backend server on port 38001 |
| `typecheck` | `tsc --noEmit` | Run TypeScript type checking without emitting files |
| `lint` | `eslint` | Run ESLint on TypeScript files |
| `lint-fix` | `eslint --fix --quiet` | Auto-fix ESLint issues and suppress warnings |
| `format` | `prettier --write` | Format files with Prettier |
| `build` | `tsc -b && vite build` | Type-check and build production bundle to `dist/` |
| `preview` | `vite preview` | Preview production build locally |
| `prepare` | `lefthook install` | Install git hooks (runs automatically after `pnpm install`) |

**Sources:** [package.json:15-24]()

### Running Development Servers

For full-stack development, run both servers in separate terminals:

**Terminal 1 - Frontend:**
```bash
pnpm run dev
```

**Terminal 2 - Backend:**
```bash
pnpm run dev:server
```

The Vite dev server will be available at `http://localhost:5173` and will proxy API requests to the backend at `http://localhost:38001`.

**Sources:** [package.json:21-22]()

## Quality Enforcement System

### Automated Quality Gates

```mermaid
graph LR
    subgraph PreInstall["Installation Phase"]
        PNPMInstall["pnpm install"]
        PrepareScript["prepare script"]
        LefthookInstall["lefthook install"]
    end
    
    subgraph PreCommitGate["Pre-Commit Gate"]
        GitAdd["git add"]
        LefthookPre["lefthook pre-commit"]
        
        subgraph Checks["Parallel Checks"]
            ESLint["eslint<br/>(*.ts, *.tsx)"]
            Prettier["prettier<br/>(auto-stages fixes)"]
            TSC["tsc --noEmit<br/>(*.ts, *.tsx)"]
            YAMLLint["yaml-lint<br/>(*.yaml, *.yml)"]
            TaploCheck["taplo check<br/>(*.toml)"]
            CSpell["cspell<br/>(spell check)"]
        end
        
        AllPass{"All checks<br/>pass?"}
    end
    
    subgraph CommitMsgGate["Commit Message Gate"]
        GitCommit["git commit"]
        LefthookMsg["lefthook commit-msg"]
        Commitlint["commitlint<br/>(conventional commits)"]
        MsgValid{"Message<br/>valid?"}
    end
    
    CommitSuccess["Commit Success"]
    CommitFail["Commit Blocked"]
    
    PNPMInstall --> PrepareScript
    PrepareScript --> LefthookInstall
    
    GitAdd --> LefthookPre
    LefthookPre --> Checks
    Checks --> AllPass
    AllPass -->|Yes| GitCommit
    AllPass -->|No| CommitFail
    
    GitCommit --> LefthookMsg
    LefthookMsg --> Commitlint
    Commitlint --> MsgValid
    MsgValid -->|Yes| CommitSuccess
    MsgValid -->|No| CommitFail
```

**Sources:** [lefthook.yml:1-28](), [package.json:16]()

### Git Hook Configuration

The repository uses Lefthook for managing git hooks, configured in [lefthook.yml:1-28](). Hooks are automatically installed when running `pnpm install` via the `prepare` script at [package.json:16]().

**Pre-commit hooks** ([lefthook.yml:6-28]()):
- Run in parallel to reduce wait time
- Check specific file globs to avoid unnecessary work
- Auto-stage fixes from Prettier via `stage_fixed: true`
- Block commit if any check fails

**Commit-msg hook** ([lefthook.yml:1-4]()):
- Validates commit message format using Commitlint
- Enforces conventional commit format (e.g., `feat:`, `fix:`, `docs:`)

**Sources:** [lefthook.yml:1-28]()

## File Patterns and Ignored Files

### Version Control Exclusions

The [.gitignore:1-31]() file excludes:

| Pattern | Purpose |
|---------|---------|
| `node_modules` | Frontend dependencies (installed via pnpm) |
| `dist`, `dist-ssr` | Build output directories |
| `/agent/.venv/` | Python virtual environment |
| `*.local`, `.env` | Local configuration and secrets |
| `/scratch/` | Temporary development files |
| `logs`, `*.log` | Log files |
| `tsconfig.tsbuildinfo` | TypeScript incremental build cache |
| `*.tgz` | Package tarballs |

**Sources:** [.gitignore:1-31]()

## Quick Reference

### Common Development Tasks

| Task | Command |
|------|---------|
| Install all dependencies | `pnpm install` |
| Start frontend dev server | `pnpm run dev` |
| Start backend dev server | `pnpm run dev:server` |
| Type check TypeScript | `pnpm run typecheck` |
| Lint code | `pnpm run lint` |
| Auto-fix linting issues | `pnpm run lint-fix` |
| Format all code | `pnpm run format .` |
| Build for production | `pnpm run build` |
| Preview production build | `pnpm run preview` |

**Sources:** [package.json:15-24]()

### File Type Handling

The quality enforcement system processes different file types:

```mermaid
graph LR
    subgraph FileTypes["File Types"]
        TS["TypeScript/JavaScript<br/>(*.ts, *.tsx, *.js, *.jsx)"]
        Markup["Markup/Data<br/>(*.json, *.md, *.css)"]
        Config["Config Files<br/>(*.yaml, *.yml, *.toml)"]
    end
    
    subgraph Tools["Quality Tools"]
        ESLint["ESLint"]
        Prettier["Prettier"]
        TSC["TypeScript Compiler"]
        YAMLLint["yaml-lint"]
        Taplo["@taplo/cli"]
        CSpell["cspell"]
    end
    
    TS --> ESLint
    TS --> Prettier
    TS --> TSC
    TS --> CSpell
    
    Markup --> Prettier
    Markup --> CSpell
    
    Config --> YAMLLint
    Config --> Taplo
```

**Sources:** [lefthook.yml:9-27](), [eslint.config.ts:22]()

## Next Steps

For detailed information on specific workflow aspects:

- **Code Quality Configuration**: See [Code Quality Tools](#6.1) for ESLint, Prettier, and TypeScript configuration details
- **Git Conventions**: See [Git Hooks & Commit Standards](#6.2) for commit message format and hook implementation
- **Package Management**: See [Dependency Management](#6.3) for pnpm and uv usage, lockfile management, and dependency updates
- **Build Process**: See [Build Process](#7.1) for production build configuration
- **CI/CD**: See [CI/CD Pipeline](#7.2) for automated testing and deployment

**Sources:** [package.json:1-96](), [lefthook.yml:1-28](), [eslint.config.ts:1-59]()

---

# Page: Code Quality Tools

# Code Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierrc.json](.prettierrc.json)
- [.zed/settings.json](.zed/settings.json)
- [cspell.json](cspell.json)
- [eslint.config.ts](eslint.config.ts)
- [index.html](index.html)
- [src/components/ai-elements/reasoning.tsx](src/components/ai-elements/reasoning.tsx)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document describes the code quality tools configured for the frontend TypeScript/React codebase, including linting, formatting, type checking, and spell checking. These tools enforce consistent code style, catch potential errors, and maintain code quality standards across the project.

For information about how these tools are integrated into the development workflow via git hooks, see [Git Hooks & Commit Standards](#6.2). For details on the CI/CD pipeline that runs these checks, see [CI/CD Pipeline](#7.2).

## Code Quality Tool Stack

The project uses a comprehensive suite of code quality tools that work together to maintain code standards:

```mermaid
graph TB
    subgraph "Configuration Files"
        ESLintConfig["eslint.config.ts<br/>ESLint Configuration"]
        PrettierConfig[".prettierrc.json<br/>Prettier Configuration"]
        TSConfig["tsconfig.json<br/>TypeScript Configuration"]
        CSpellConfig["cspell.json<br/>Spell Check Dictionary"]
    end
    
    subgraph "Code Quality Tools"
        ESLint["ESLint<br/>Linting & Error Detection"]
        Prettier["Prettier<br/>Code Formatting"]
        TSC["tsc<br/>TypeScript Compiler"]
        CSpell["CSpell<br/>Spell Checking"]
    end
    
    subgraph "Source Code"
        TSFiles["TypeScript Files<br/>src/**/*.ts(x)"]
    end
    
    subgraph "NPM Scripts"
        Lint["npm run lint<br/>Run ESLint"]
        Format["npm run format<br/>Run Prettier"]
        TypeCheck["npm run typecheck<br/>Run tsc"]
    end
    
    ESLintConfig --> ESLint
    PrettierConfig --> Prettier
    TSConfig --> TSC
    CSpellConfig --> CSpell
    
    ESLint --> TSFiles
    Prettier --> TSFiles
    TSC --> TSFiles
    CSpell --> TSFiles
    
    Lint --> ESLint
    Format --> Prettier
    TypeCheck --> TSC
    
    ESLint -.->|"Integrates with"| Prettier
```

**Sources:** [eslint.config.ts](), [.prettierrc.json](), [tsconfig.json](), [cspell.json]()

## Tool Overview

| Tool | Purpose | Configuration File | NPM Script |
|------|---------|-------------------|------------|
| ESLint | Linting and static analysis | `eslint.config.ts` | `npm run lint` |
| Prettier | Code formatting | `.prettierrc.json` | `npm run format` |
| TypeScript | Type checking | `tsconfig.json` | `npm run typecheck` |
| CSpell | Spell checking | `cspell.json` | (integrated with ESLint) |

## ESLint Configuration

ESLint is configured using the modern flat config format in [eslint.config.ts](). The configuration combines multiple preset configurations and custom rules.

### ESLint Configuration Stack

The ESLint configuration is built by layering multiple configuration presets:

```mermaid
graph TB
    Base["pluginJs.configs.recommended<br/>Base JavaScript Rules"]
    TSStrict["tseslint.configs.strictTypeChecked<br/>Strict TypeScript Rules"]
    TSStyle["tseslint.configs.stylisticTypeChecked<br/>TypeScript Style Rules"]
    Neo["neostandard<br/>Standard JavaScript Style"]
    PrettierPlugin["eslintPluginPrettierRecommended<br/>Prettier Integration"]
    PrettierConfig["eslintConfigPrettier<br/>Disable Conflicting Rules"]
    
    Base --> TSStrict
    TSStrict --> TSStyle
    TSStyle --> Neo
    Neo --> PrettierPlugin
    PrettierPlugin --> PrettierConfig
    
    PrettierConfig --> FinalConfig["Final ESLint Configuration"]
```

**Sources:** [eslint.config.ts:1-15]()

### Key Configuration Elements

#### Plugins and Presets

The configuration includes the following presets, applied in order:

1. **`@eslint/js` recommended** - Base JavaScript linting rules [eslint.config.ts:10]()
2. **`typescript-eslint` strict type-checked** - Strict TypeScript type checking rules [eslint.config.ts:11]()
3. **`typescript-eslint` stylistic type-checked** - TypeScript style enforcement [eslint.config.ts:12]()
4. **`neostandard`** - Modern JavaScript standard style (without JSX and style rules) [eslint.config.ts:13]()
5. **`eslint-plugin-prettier` recommended** - Integrates Prettier as an ESLint rule [eslint.config.ts:14]()
6. **`eslint-config-prettier`** - Disables ESLint rules that conflict with Prettier [eslint.config.ts:15]()

**Sources:** [eslint.config.ts:9-15]()

#### File Targeting

ESLint is configured to process TypeScript files in the `src` directory:

- **Included files**: `src/*.{js,mjs,cjs,ts}` [eslint.config.ts:16]()
- **Ignored paths**: `dist/**`, `server/**`, `node_modules/**`, `scratch/**`, `agent/**`, `commitlint.config.js` [eslint.config.ts:22]()

**Sources:** [eslint.config.ts:16](), [eslint.config.ts:22]()

#### Custom Rule Overrides

The configuration includes several custom rule overrides:

| Rule | Configuration | Purpose |
|------|--------------|---------|
| `@typescript-eslint/no-unused-vars` | Error with ignore patterns | Allows unused variables prefixed with `_`, ignores rest siblings [eslint.config.ts:25-35]() |
| `@typescript-eslint/restrict-template-expressions` | Allow specific types | Permits `Error`, `URL`, `URLSearchParams`, plus any, boolean, nullish, number, regexp [eslint.config.ts:36-46]() |
| `@typescript-eslint/no-non-null-assertion` | Off | Allows non-null assertions (`!`) [eslint.config.ts:47]() |

**Sources:** [eslint.config.ts:24-48]()

#### TypeScript Project Configuration

The configuration specifies how ESLint integrates with TypeScript's type system:

```typescript
languageOptions: {
  parserOptions: {
    projectService: true,
    tsconfigRootDir: import.meta.dirname,
  },
}
```

This enables type-aware linting rules by connecting ESLint to the TypeScript compiler via [tsconfig.json](). The `projectService: true` option uses TypeScript's project service for better performance [eslint.config.ts:51-57]().

**Sources:** [eslint.config.ts:50-57]()

### ESLint and Prettier Integration

```mermaid
graph LR
    Code["Source Code"]
    ESLint["ESLint<br/>eslint.config.ts"]
    Prettier["Prettier<br/>.prettierrc.json"]
    
    Code --> ESLint
    ESLint --> PrettierRule["eslint-plugin-prettier<br/>Runs Prettier as ESLint rule"]
    PrettierRule --> Prettier
    
    PrettierRule --> Errors["Format Violations<br/>Reported as ESLint Errors"]
    
    ESLintConfigPrettier["eslint-config-prettier<br/>Disables conflicting ESLint rules"]
    ESLintConfigPrettier -.->|"Prevents conflicts"| ESLint
```

The integration works in two ways:
1. **`eslint-plugin-prettier`** runs Prettier and reports formatting issues as ESLint errors
2. **`eslint-config-prettier`** disables ESLint formatting rules that would conflict with Prettier

**Sources:** [eslint.config.ts:14-15]()

## Prettier Configuration

Prettier is configured via [.prettierrc.json]() with the following settings:

| Setting | Value | Description |
|---------|-------|-------------|
| `singleQuote` | `true` | Use single quotes instead of double quotes |
| `semi` | `false` | Do not require semicolons at the end of statements |
| `trailingComma` | `"all"` | Add trailing commas wherever possible |
| `tabWidth` | `2` | Use 2 spaces for indentation |
| `printWidth` | `119` | Wrap lines at 119 characters |
| `bracketSpacing` | `true` | Add spaces inside object literal braces |

**Sources:** [.prettierrc.json:1-8]()

### Editor Integration Example

The project includes editor-specific configurations. For example, the Zed editor is configured to use Prettier via [.zed/settings.json:1-12]():

```json
{
  "languages": {
    "TSX": {
      "formatter": {
        "external": {
          "command": "npx",
          "arguments": ["prettier", "--stdin-filepath", "{buffer_path}"]
        }
      }
    }
  }
}
```

This ensures consistent formatting regardless of the editor used.

**Sources:** [.zed/settings.json]()

## TypeScript Configuration

TypeScript is configured via [tsconfig.json]() with strict type checking enabled.

### Compiler Options

```mermaid
graph TB
    subgraph "Target & Module"
        Target["target: ES2022<br/>Modern JavaScript output"]
        Module["module: ESNext<br/>Latest module system"]
        ModuleRes["moduleResolution: bundler<br/>Bundler-specific resolution"]
    end
    
    subgraph "Bundler Mode"
        AllowTS["allowImportingTsExtensions<br/>Import .ts files"]
        Verbatim["verbatimModuleSyntax<br/>Preserve import/export syntax"]
        NoEmit["noEmit: true<br/>No JS output (Vite handles compilation)"]
    end
    
    subgraph "Strict Type Checking"
        Strict["strict: true<br/>All strict checks enabled"]
        NoUnusedLocals["noUnusedLocals: true<br/>Error on unused variables"]
        NoUnusedParams["noUnusedParameters: true<br/>Error on unused parameters"]
        NoFallthrough["noFallthroughCasesInSwitch<br/>Error on fallthrough cases"]
        NoSideEffects["noUncheckedSideEffectImports<br/>Check side-effect imports"]
    end
    
    subgraph "Library Support"
        Lib["lib: ES2022, DOM, DOM.Iterable<br/>Available APIs"]
        JSX["jsx: react-jsx<br/>React JSX transform"]
    end
```

**Sources:** [tsconfig.json:2-26]()

### Key Configuration Details

#### Target and Module System

- **Target**: `ES2022` - Outputs modern JavaScript features [tsconfig.json:3]()
- **Module**: `ESNext` - Uses the latest ECMAScript module system [tsconfig.json:6]()
- **Module Resolution**: `bundler` - Optimized for bundler workflows (Vite) [tsconfig.json:10]()

**Sources:** [tsconfig.json:3-10]()

#### Bundler Mode Options

The configuration uses "bundler mode" which is optimized for tools like Vite:

- **`allowImportingTsExtensions`**: Allows importing `.ts` files directly [tsconfig.json:11]()
- **`verbatimModuleSyntax`**: Preserves exact import/export syntax [tsconfig.json:12]()
- **`moduleDetection: "force"`**: Treats all files as modules [tsconfig.json:13]()
- **`noEmit`**: TypeScript doesn't output files (Vite handles compilation) [tsconfig.json:14]()

**Sources:** [tsconfig.json:9-15]()

#### Strict Type Checking

All strict mode checks are enabled:

- **`strict: true`**: Enables all strict type checking options [tsconfig.json:18]()
- **`noUnusedLocals`**: Errors on unused local variables [tsconfig.json:19]()
- **`noUnusedParameters`**: Errors on unused function parameters [tsconfig.json:20]()
- **`noFallthroughCasesInSwitch`**: Errors on switch statement fallthrough [tsconfig.json:22]()
- **`noUncheckedSideEffectImports`**: Validates side-effect-only imports [tsconfig.json:23]()

**Sources:** [tsconfig.json:17-23]()

#### Path Aliases

The configuration defines path aliases for cleaner imports:

```json
"paths": {
  "@/*": ["./src/*"]
}
```

This allows imports like `import { cn } from '@/lib/utils'` instead of relative paths [tsconfig.json:24-26]().

**Sources:** [tsconfig.json:24-26]()

#### Included Files

TypeScript processes files matching: `src`, `eslint.config.ts`, `vite.config.ts` [tsconfig.json:28]()

**Sources:** [tsconfig.json:28]()

## Spell Checking

The project uses CSpell for spell checking, configured via [cspell.json]():

```json
{
  "version": "0.2",
  "language": "en",
  "words": ["Pydantic", "pydantic"]
}
```

The configuration:
- Uses version `0.2` of the CSpell configuration format
- Checks against English (`en`) language
- Includes custom dictionary words: `Pydantic`, `pydantic` (project-specific terms)

**Sources:** [cspell.json:1-5]()

## Code Quality Check Workflow

The following diagram shows how code flows through the quality checking pipeline:

```mermaid
graph TB
    Developer["Developer<br/>Writes/Edits Code"]
    
    subgraph "Manual Checks"
        ManualLint["npm run lint<br/>ESLint check"]
        ManualFormat["npm run format<br/>Prettier format"]
        ManualType["npm run typecheck<br/>TypeScript check"]
    end
    
    subgraph "Automated Checks"
        GitCommit["git commit"]
        Lefthook["Lefthook<br/>Pre-commit hook"]
        AutoLint["Run lint"]
        AutoFormat["Run format"]
        AutoType["Run typecheck"]
    end
    
    subgraph "Results"
        Success["Commit Succeeds"]
        Failure["Commit Blocked<br/>Fix errors and retry"]
    end
    
    Developer --> ManualLint
    Developer --> ManualFormat
    Developer --> ManualType
    
    Developer --> GitCommit
    GitCommit --> Lefthook
    Lefthook --> AutoLint
    Lefthook --> AutoFormat
    Lefthook --> AutoType
    
    AutoLint --> CheckPass{All Checks<br/>Pass?}
    AutoFormat --> CheckPass
    AutoType --> CheckPass
    
    CheckPass -->|Yes| Success
    CheckPass -->|No| Failure
    Failure --> Developer
```

**Note:** The automated checks via Lefthook are detailed in [Git Hooks & Commit Standards](#6.2).

**Sources:** [eslint.config.ts](), [.prettierrc.json](), [tsconfig.json]()

## NPM Scripts for Code Quality

The following NPM scripts are available for running code quality checks:

| Script | Command | Description |
|--------|---------|-------------|
| `lint` | ESLint check | Runs ESLint on the codebase and reports errors |
| `lint:fix` | ESLint auto-fix | Runs ESLint and automatically fixes fixable issues |
| `format` | Prettier format | Formats all files using Prettier |
| `format:check` | Prettier check | Checks if files are formatted without modifying them |
| `typecheck` | TypeScript check | Runs TypeScript compiler in type-check-only mode |

These scripts are defined in `package.json` and can be run individually during development.

## Tool Integration Summary

The code quality tools are designed to work together seamlessly:

```mermaid
graph TD
    Code["Source Code"]
    
    ESLintCheck["ESLint<br/>Syntax & Logic Errors"]
    PrettierCheck["Prettier via ESLint<br/>Format Violations"]
    TSCheck["TypeScript<br/>Type Errors"]
    SpellCheck["CSpell<br/>Spelling Errors"]
    
    Code --> ESLintCheck
    ESLintCheck --> PrettierCheck
    
    Code --> TSCheck
    Code --> SpellCheck
    
    ESLintCheck --> Report["Consolidated Error Report"]
    PrettierCheck --> Report
    TSCheck --> Report
    SpellCheck --> Report
    
    Report --> Developer["Developer Fixes Issues"]
    Developer --> Code
```

**Key integration points:**

1. **ESLint + Prettier**: Prettier runs as an ESLint plugin, so `npm run lint` checks both linting and formatting
2. **ESLint + TypeScript**: ESLint uses TypeScript's type information for type-aware linting rules via `typescript-eslint`
3. **TypeScript standalone**: The `typecheck` script runs TypeScript compiler separately for pure type checking
4. **CSpell**: Integrated into the linting workflow to catch spelling errors

This layered approach ensures comprehensive code quality checking while avoiding tool conflicts through proper configuration ordering and conflict resolution via `eslint-config-prettier`.

**Sources:** [eslint.config.ts](), [.prettierrc.json](), [tsconfig.json](), [cspell.json]()

---

# Page: Git Hooks & Commit Standards

# Git Hooks & Commit Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commitlint.config.js](commitlint.config.js)
- [lefthook.yml](lefthook.yml)

</details>



## Purpose and Scope

This page documents the automated code quality enforcement system that runs during Git operations. The system uses **Lefthook** to manage Git hooks and **Commitlint** to enforce commit message conventions. These tools automatically run checks before commits are finalized, ensuring code quality and consistent commit history.

For information about the underlying code quality tools (ESLint, Prettier, TypeScript), see [Code Quality Tools](#6.1). For information about dependency management and lockfiles, see [Dependency Management](#6.3).

---

## System Overview

The Git hooks system provides two main layers of enforcement:

1. **Pre-commit hooks** - Run automated checks on staged files before a commit is created
2. **Commit-msg hooks** - Validate commit message format according to Conventional Commits standard

```mermaid
graph TB
    Dev["Developer"]
    GitCommit["git commit"]
    Lefthook["Lefthook Hook Manager"]
    
    subgraph "Pre-commit Phase"
        Lint["pnpm run lint<br/>(ESLint)"]
        Format["pnpm run format<br/>(Prettier)"]
        TypeCheck["pnpm run typecheck<br/>(tsc)"]
        YAMLCheck["yaml-lint"]
        TOMLCheck["@taplo/cli check"]
        SpellCheck["cspell"]
    end
    
    subgraph "Commit-msg Phase"
        CommitLint["commitlint<br/>--edit"]
        ConventionalConfig["@commitlint/config-conventional"]
    end
    
    CommitSuccess["Commit Created"]
    CommitFail["Commit Rejected"]
    
    Dev --> GitCommit
    GitCommit --> Lefthook
    
    Lefthook -->|"pre-commit"| Lint
    Lefthook -->|"pre-commit"| Format
    Lefthook -->|"pre-commit"| TypeCheck
    Lefthook -->|"pre-commit"| YAMLCheck
    Lefthook -->|"pre-commit"| TOMLCheck
    Lefthook -->|"pre-commit"| SpellCheck
    
    Lefthook -->|"commit-msg"| CommitLint
    CommitLint --> ConventionalConfig
    
    Lint -->|"All Pass"| CommitSuccess
    Format -->|"All Pass"| CommitSuccess
    TypeCheck -->|"All Pass"| CommitSuccess
    YAMLCheck -->|"All Pass"| CommitSuccess
    TOMLCheck -->|"All Pass"| CommitSuccess
    SpellCheck -->|"All Pass"| CommitSuccess
    ConventionalConfig -->|"Valid Format"| CommitSuccess
    
    Lint -->|"Any Fail"| CommitFail
    Format -->|"Any Fail"| CommitFail
    TypeCheck -->|"Any Fail"| CommitFail
    YAMLCheck -->|"Any Fail"| CommitFail
    TOMLCheck -->|"Any Fail"| CommitFail
    SpellCheck -->|"Any Fail"| CommitFail
    ConventionalConfig -->|"Invalid Format"| CommitFail
```

**Sources:** [lefthook.yml:1-28](), [commitlint.config.js:1-2]()

---

## Lefthook Configuration

Lefthook is configured via [lefthook.yml:1-28]() in the project root. This file defines two hook stages: `commit-msg` and `pre-commit`.

### Hook Execution Strategy

The pre-commit hooks are configured to run in **parallel** ([lefthook.yml:7]()) to minimize execution time. Each hook targets specific file patterns using glob patterns and only runs when relevant files are staged.

```mermaid
graph LR
    StagedFiles["Staged Files<br/>(git add)"]
    
    subgraph "Parallel Execution"
        direction TB
        LintCheck["lint check"]
        FormatCheck["format check"]
        TypeCheckRun["typecheck"]
        YAMLCheckRun["yaml-lint"]
        TOMLCheckRun["taplo check"]
        SpellCheckRun["cspell"]
    end
    
    Result["Pass/Fail Result"]
    
    StagedFiles --> LintCheck
    StagedFiles --> FormatCheck
    StagedFiles --> TypeCheckRun
    StagedFiles --> YAMLCheckRun
    StagedFiles --> TOMLCheckRun
    StagedFiles --> SpellCheckRun
    
    LintCheck --> Result
    FormatCheck --> Result
    TypeCheckRun --> Result
    YAMLCheckRun --> Result
    TOMLCheckRun --> Result
    SpellCheckRun --> Result
```

**Sources:** [lefthook.yml:6-28]()

---

## Pre-commit Hooks

Pre-commit hooks run automatically when executing `git commit`. Each hook targets specific file types and performs different quality checks.

### Hook Commands

| Hook Name | Glob Pattern | Command | Auto-fix |
|-----------|-------------|---------|----------|
| `lint` | `*.{ts,tsx,js,jsx}` | `pnpm run lint --no-warn-ignored {staged_files}` | No |
| `format` | `*.{ts,tsx,js,jsx,json,md,css}` | `pnpm run format {staged_files}` | Yes (via `stage_fixed`) |
| `typecheck` | `*.{ts,tsx}` | `pnpm run typecheck` | No |
| `check-yaml` | `*.{yaml,yml}` | `npx yaml-lint {staged_files}` | No |
| `check-toml` | `*.toml` | `npx @taplo/cli check {staged_files}` | No |
| `codespell` | `*.{ts,tsx,js,jsx,md}` | `npx cspell --no-progress {staged_files}` | No |

**Sources:** [lefthook.yml:9-27]()

### Lint Hook

The `lint` command ([lefthook.yml:9-11]()) runs ESLint on JavaScript and TypeScript files:

```yaml
lint:
  glob: "*.{ts,tsx,js,jsx}"
  run: pnpm run lint --no-warn-ignored {staged_files}
```

- **Target:** Source files matching `*.{ts,tsx,js,jsx}`
- **Command:** Executes the `lint` script from `package.json`
- **Flag:** `--no-warn-ignored` suppresses warnings about ignored files
- **Variables:** `{staged_files}` is replaced by Lefthook with the list of staged files matching the glob

**Sources:** [lefthook.yml:9-11]()

### Format Hook

The `format` command ([lefthook.yml:12-15]()) runs Prettier to auto-format files:

```yaml
format:
  glob: "*.{ts,tsx,js,jsx,json,md,css}"
  run: pnpm run format {staged_files}
  stage_fixed: true
```

- **Target:** Multiple file types including source files, JSON, Markdown, and CSS
- **Auto-fix:** `stage_fixed: true` automatically stages files after formatting
- **Behavior:** If Prettier reformats any files, they are automatically re-staged for the commit

**Sources:** [lefthook.yml:12-15]()

### TypeCheck Hook

The `typecheck` command ([lefthook.yml:16-18]()) runs the TypeScript compiler:

```yaml
typecheck:
  glob: "*.{ts,tsx}"
  run: pnpm run typecheck
```

- **Target:** TypeScript files
- **Scope:** Runs on the entire project (not just staged files) because TypeScript type checking requires full project context
- **Purpose:** Ensures no type errors exist before committing

**Sources:** [lefthook.yml:16-18]()

### YAML Validation Hook

The `check-yaml` command ([lefthook.yml:19-21]()) validates YAML syntax:

```yaml
check-yaml:
  glob: "*.{yaml,yml}"
  run: npx yaml-lint {staged_files}
```

- **Tool:** `yaml-lint` (executed via `npx`)
- **Purpose:** Validates YAML files like `lefthook.yml` and GitHub workflow files

**Sources:** [lefthook.yml:19-21]()

### TOML Validation Hook

The `check-toml` command ([lefthook.yml:22-24]()) validates TOML syntax:

```yaml
check-toml:
  glob: "*.toml"
  run: npx @taplo/cli check {staged_files}
```

- **Tool:** `@taplo/cli` (Taplo TOML toolkit)
- **Purpose:** Validates TOML files like `agent/pyproject.toml`

**Sources:** [lefthook.yml:22-24]()

### Spell Check Hook

The `codespell` command ([lefthook.yml:25-27]()) checks spelling:

```yaml
codespell:
  glob: "*.{ts,tsx,js,jsx,md}"
  run: npx cspell --no-progress {staged_files}
```

- **Tool:** `cspell` (Code Spell Checker)
- **Flag:** `--no-progress` disables progress output
- **Scope:** Checks spelling in source code and documentation

**Sources:** [lefthook.yml:25-27]()

---

## Commit Message Hooks

The `commit-msg` hook validates commit message format using Commitlint.

### Commitlint Configuration

The configuration ([commitlint.config.js:1-2]()) extends the Conventional Commits standard:

```javascript
export default { extends: ['@commitlint/config-conventional'] }
```

This configures Commitlint to enforce the **Conventional Commits** specification.

**Sources:** [commitlint.config.js:1-2]()

### Hook Execution

The hook is defined in [lefthook.yml:1-4]():

```yaml
commit-msg:
  commands:
    commitlint:
      run: npx commitlint --edit
```

- **Command:** `npx commitlint --edit`
- **Flag:** `--edit` reads the commit message from the Git commit message editor
- **Timing:** Runs after the commit message is written but before the commit is finalized

**Sources:** [lefthook.yml:1-4]()

---

## Conventional Commits Standard

The project enforces the [Conventional Commits](https://www.conventionalcommits.org/) specification via `@commitlint/config-conventional`.

### Commit Message Format

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

### Valid Commit Types

The following types are accepted:

| Type | Purpose | Example |
|------|---------|---------|
| `feat` | New feature | `feat: add code execution tool` |
| `fix` | Bug fix | `fix: resolve streaming race condition` |
| `docs` | Documentation changes | `docs: update installation guide` |
| `style` | Code style changes (formatting) | `style: format with prettier` |
| `refactor` | Code refactoring | `refactor: simplify agent configuration` |
| `perf` | Performance improvements | `perf: optimize vector search query` |
| `test` | Adding/updating tests | `test: add unit tests for tools` |
| `build` | Build system changes | `build: update vite config` |
| `ci` | CI/CD changes | `ci: add release workflow` |
| `chore` | Maintenance tasks | `chore: update dependencies` |
| `revert` | Revert previous commit | `revert: revert "feat: add feature"` |

### Format Rules

```mermaid
graph TB
    CommitMsg["Commit Message"]
    
    TypeCheck{"Valid Type?<br/>(feat, fix, etc.)"}
    ScopeCheck{"Valid Scope?<br/>(optional)"}
    DescCheck{"Description Format?<br/>(lowercase, no period)"}
    
    Valid["✓ Valid Commit"]
    Invalid["✗ Invalid Commit"]
    
    CommitMsg --> TypeCheck
    TypeCheck -->|"Yes"| ScopeCheck
    TypeCheck -->|"No"| Invalid
    
    ScopeCheck -->|"Yes/None"| DescCheck
    ScopeCheck -->|"Invalid"| Invalid
    
    DescCheck -->|"Correct"| Valid
    DescCheck -->|"Incorrect"| Invalid
```

**Rules enforced by Commitlint:**

1. **Type must be present** and from the allowed list
2. **Description must be lowercase** (no uppercase first letter)
3. **Description must not end with a period**
4. **Scope is optional** but must be lowercase if present
5. **Subject line must not exceed 100 characters**
6. **Body lines must not exceed 100 characters**

### Example Valid Commits

```
feat: add image generation tool
```

```
fix(chat): resolve message duplication issue
```

```
docs: update git hooks documentation

Added comprehensive documentation about Lefthook configuration
and Conventional Commits standard.
```

### Example Invalid Commits

```
Add new feature  # Missing type
```

```
feat: Add New Feature  # Description not lowercase
```

```
feat: add feature.  # Description ends with period
```

**Sources:** [commitlint.config.js:1-2]()

---

## Bypassing Hooks

While not recommended, hooks can be bypassed in special circumstances:

### Skip Pre-commit Hooks

```bash
git commit --no-verify
# or
git commit -n
```

### Force Commit Without Hooks

```bash
LEFTHOOK=0 git commit
```

This sets the `LEFTHOOK` environment variable to `0`, which disables Lefthook entirely.

**Warning:** Bypassing hooks can introduce code quality issues and should only be done when absolutely necessary (e.g., emergency hotfixes).

**Sources:** [lefthook.yml:1-28]()

---

## Running Hooks Manually

Hooks can be executed manually outside of Git operations:

### Run All Pre-commit Hooks

```bash
npx lefthook run pre-commit
```

### Run Specific Hook

```bash
# Run only the lint hook
npx lefthook run pre-commit lint

# Run only the format hook
npx lefthook run pre-commit format
```

### Run Commitlint on Last Commit

```bash
npx commitlint --from HEAD~1 --to HEAD
```

### Validate Current Branch's Commits

```bash
npx commitlint --from main --to HEAD
```

This validates all commits on the current branch that are not in `main`.

**Sources:** [lefthook.yml:1-28](), [commitlint.config.js:1-2]()

---

## Installation and Setup

Lefthook hooks are automatically installed when running:

```bash
pnpm install
```

This is typically handled by a postinstall script or Lefthook's automatic installation mechanism.

To manually install/reinstall hooks:

```bash
npx lefthook install
```

To uninstall hooks:

```bash
npx lefthook uninstall
```

**Sources:** [lefthook.yml:1-28]()

---

## Integration with CI/CD

While Git hooks enforce quality locally, the same checks are also run in the CI/CD pipeline ([CI/CD Pipeline](#7.2)) to ensure that:

1. Commits pushed without hooks (or with bypassed hooks) are still validated
2. Pull requests from external contributors meet quality standards
3. The main branch maintains consistent quality

The GitHub Actions workflow runs equivalent checks to the pre-commit hooks, ensuring defense in depth for code quality.

**Sources:** [lefthook.yml:1-28]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.npmrc](.npmrc)
- [agent/uv.lock](agent/uv.lock)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/assets/logo.svg](src/assets/logo.svg)

</details>



## Purpose and Scope

This document explains how dependencies are managed in the ai-chat-ui repository using two distinct package managers: **pnpm** for the frontend (TypeScript/React) and **uv** for the backend (Python). It covers the structure of dependency declaration files, lockfile mechanics, key dependencies, and installation workflows.

For information about code quality tools that enforce standards on these dependencies, see [Code Quality Tools](#6.1). For Git hooks that validate dependency integrity, see [Git Hooks & Commit Standards](#6.2).

---

## Overview: Dual Package Management System

The repository maintains separate dependency management systems for frontend and backend code, ensuring reproducible builds and deterministic installations across environments.

```mermaid
graph TB
    subgraph Frontend["Frontend Dependencies"]
        PackageJSON["package.json<br/>Dependency Declarations"]
        PNPMLock["pnpm-lock.yaml<br/>Locked Versions"]
        NodeModules["node_modules/<br/>Installed Packages"]
        PNPM["pnpm Package Manager"]
    end
    
    subgraph Backend["Backend Dependencies"]
        Pyproject["agent/pyproject.toml<br/>Python Dependencies"]
        UVLock["agent/uv.lock<br/>Locked Versions"]
        Venv["agent/.venv/<br/>Virtual Environment"]
        UV["uv Package Manager"]
    end
    
    PackageJSON --> PNPMLock
    PNPMLock --> PNPM
    PNPM --> NodeModules
    
    Pyproject --> UVLock
    UVLock --> UV
    UV --> Venv
    
    style PackageJSON fill:#f9f9f9
    style Pyproject fill:#f9f9f9
    style PNPMLock fill:#fff4e1
    style UVLock fill:#fff4e1
```

**Sources:** [package.json:1-96](), [agent/uv.lock:1-100](), [.gitignore:27]()

---

## Frontend Dependency Management with pnpm

### Package Manager Configuration

The project uses **pnpm 10.27.0** as specified in the `packageManager` field. The pnpm configuration is defined in `.npmrc`.

**Package Manager Declaration:**
[package.json:3]()

**pnpm Configuration:**
```
shamefully-hoist=true
ignore-workspace=true
```

[.npmrc:1-2]()

The `shamefully-hoist` setting flattens the dependency tree, while `ignore-workspace` prevents workspace-related behavior (this is not a monorepo).

### Dependency Declaration Structure

The `package.json` file declares dependencies in two categories:

| Category | Purpose | Example Dependencies |
|----------|---------|---------------------|
| `dependencies` | Runtime dependencies for the built application | `react`, `@ai-sdk/react`, `@radix-ui/*`, `tailwindcss` |
| `devDependencies` | Development-time tools and build utilities | `vite`, `typescript`, `eslint`, `prettier`, `semantic-release` |

**Dependencies Declaration:**
[package.json:29-63]()

**DevDependencies Declaration:**
[package.json:64-95]()

### Key Frontend Dependencies

```mermaid
graph LR
    subgraph CoreFramework["Core Framework"]
        React["react@19.2.1"]
        ReactDOM["react-dom@19.2.1"]
    end
    
    subgraph AIIntegration["AI Integration"]
        AISDK["@ai-sdk/react@^2.0.106"]
        AI["ai@^5.0.106"]
    end
    
    subgraph UIComponents["UI Components"]
        RadixUI["@radix-ui/* (15 packages)"]
        Tailwind["tailwindcss@^4.1.17"]
        Lucide["lucide-react@^0.542.0"]
    end
    
    subgraph DataFetching["Data Fetching"]
        ReactQuery["@tanstack/react-query@^5.90.11"]
    end
    
    subgraph BuildTools["Build Tools"]
        Vite["vite@^7.2.6"]
        TypeScript["typescript@~5.8.3"]
        ViteReact["@vitejs/plugin-react@^5.1.1"]
    end
    
    subgraph CodeQuality["Code Quality"]
        ESLint["eslint@^9.39.1"]
        Prettier["prettier@^3.7.4"]
        Commitlint["@commitlint/cli@^20.3.1"]
    end
    
    React --> AISDK
    ReactDOM --> AISDK
    AISDK --> AI
    React --> RadixUI
    React --> ReactQuery
    Vite --> ViteReact
```

**Sources:** [package.json:29-63](), [package.json:64-95]()

#### Critical Runtime Dependencies

- **React Ecosystem**: `react@19.2.1` and `react-dom@19.2.1` provide the UI framework
- **AI SDK**: `@ai-sdk/react@^2.0.106` and `ai@^5.0.106` enable streaming chat functionality
- **Radix UI**: 15 packages (Avatar, Checkbox, Dialog, Dropdown Menu, etc.) provide accessible component primitives
- **TailwindCSS**: `tailwindcss@^4.1.17` and `@tailwindcss/vite@^4.1.17` handle styling
- **React Query**: `@tanstack/react-query@^5.90.11` manages server state and API interactions
- **Form Utilities**: `zod@^4.1.13` for schema validation, `class-variance-authority@^0.7.1` for component variants

### Lockfile: pnpm-lock.yaml

The `pnpm-lock.yaml` file locks all transitive dependencies to exact versions, ensuring reproducible installations.

**Lockfile Structure:**
```yaml
lockfileVersion: '9.0'

settings:
  autoInstallPeers: true
  excludeLinksFromLockfile: false

importers:
  .:
    dependencies:
      '@ai-sdk/react':
        specifier: ^2.0.106
        version: 2.0.106(react@19.2.3)(zod@4.1.13)
```

[pnpm-lock.yaml:1-13]()

The lockfile contains:
- **Exact version resolutions**: Each dependency maps its specifier (e.g., `^2.0.106`) to an exact installed version
- **Transitive dependency graph**: All sub-dependencies are resolved and locked
- **Integrity hashes**: Each package includes SHA-256 hashes for verification

**Package Resolution Example:**
[pnpm-lock.yaml:10-109]()

**Transitive Dependency Locks:**
[pnpm-lock.yaml:202-800]()

### Installation Process

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant PNPM as pnpm CLI
    participant Registry as npm Registry
    participant Lock as pnpm-lock.yaml
    participant Modules as node_modules/
    
    Dev->>PNPM: pnpm install
    PNPM->>Lock: Read locked versions
    Lock-->>PNPM: Return dependency graph
    
    loop For each package
        PNPM->>Registry: Fetch package tarball
        Registry-->>PNPM: Return tarball + integrity hash
        PNPM->>PNPM: Verify hash matches lockfile
    end
    
    PNPM->>Modules: Install packages
    PNPM->>Modules: Create symlinks (content-addressable store)
    PNPM-->>Dev: Installation complete
```

**Sources:** [package.json:3](), [pnpm-lock.yaml:1-6]()

---

## Backend Dependency Management with uv

### Package Manager: uv

The Python backend uses **uv**, a fast Python package manager written in Rust. Unlike pip, uv provides:
- Faster dependency resolution
- Built-in virtual environment management
- Deterministic lockfile generation

### Dependency Declaration: pyproject.toml

While `pyproject.toml` is not included in the provided files, it would contain the Python dependency specifications. The `uv.lock` file references the declarations from this file.

The lock file shows the project requires Python >= 3.12:
[agent/uv.lock:3]()

### Key Backend Dependencies

The `uv.lock` file reveals the backend's dependency tree:

```mermaid
graph TB
    subgraph WebFramework["Web Framework"]
        FastAPI["fastapi@0.128.0"]
        Starlette["starlette (via FastAPI)"]
        Uvicorn["uvicorn (ASGI server)"]
        Asgiref["asgiref@3.11.0"]
    end
    
    subgraph AIFramework["AI Framework"]
        PydanticAI["pydantic-ai-slim"]
        Anthropic["anthropic@0.75.0"]
        GoogleGenai["google-genai@1.57.0"]
    end
    
    subgraph DataValidation["Data & Validation"]
        Pydantic["pydantic"]
        AnnotatedTypes["annotated-types@0.7.0"]
    end
    
    subgraph VectorDB["Vector Database"]
        LanceDB["lancedb"]
    end
    
    subgraph HTTPClient["HTTP Client"]
        HTTPX["httpx"]
        Certifi["certifi@2026.1.4"]
    end
    
    subgraph Utilities["Utilities"]
        BeautifulSoup["beautifulsoup4@4.14.3"]
        BS4["bs4@0.0.2"]
        Click["click@8.3.1"]
    end
    
    FastAPI --> Pydantic
    FastAPI --> Starlette
    Anthropic --> HTTPX
    GoogleGenai --> HTTPX
    BeautifulSoup --> BS4
    HTTPX --> Certifi
```

**Sources:** [agent/uv.lock:1-300]()

#### Critical Backend Dependencies

- **FastAPI**: `fastapi@0.128.0` provides the web framework with automatic OpenAPI documentation
  [agent/uv.lock:225-237]()

- **Anthropic SDK**: `anthropic@0.75.0` enables Claude model integration
  [agent/uv.lock:24-40]()

- **Google Generative AI**: `google-genai@1.57.0` provides Gemini model access
  [agent/uv.lock:289-307]()

- **HTTP Client**: `httpx` with `anyio@4.12.1` for async HTTP requests
  [agent/uv.lock:43-53]()

- **Pydantic**: Core data validation library used by FastAPI and AI integrations
  [agent/uv.lock:15-21]()

- **Beautiful Soup**: `beautifulsoup4@4.14.3` and `bs4@0.0.2` for HTML parsing (likely for web search tool)
  [agent/uv.lock:74-96]()

### Lockfile: uv.lock

The `uv.lock` file uses a custom format designed for speed and determinism:

**Lockfile Header:**
```
version = 1
revision = 3
requires-python = ">=3.12"
```
[agent/uv.lock:1-3]()

**Package Entry Structure:**
Each package entry includes:
- Package name and version
- Source registry URL
- sdist (source distribution) with hash and size
- wheels (binary distributions) for multiple platforms with hashes and sizes

**Example Package Entry:**
```toml
[[package]]
name = "anthropic"
version = "0.75.0"
source = { registry = "https://pypi.org/simple" }
dependencies = [
    { name = "anyio" },
    { name = "distro" },
    { name = "httpx" },
    { name = "pydantic" },
]
sdist = { url = "...", hash = "sha256:...", size = 439565 }
wheels = [
    { url = "...", hash = "sha256:...", size = 388164 },
]
```
[agent/uv.lock:24-40]()

### Virtual Environment Isolation

The backend dependencies are installed in an isolated virtual environment at `agent/.venv/`:

[.gitignore:27]()

This directory is excluded from version control to avoid committing platform-specific binaries.

### Installation Process

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant UV as uv CLI
    participant PyPI as PyPI Registry
    participant Lock as uv.lock
    participant Venv as .venv/
    
    Dev->>UV: uv sync
    UV->>Lock: Parse locked dependency graph
    Lock-->>UV: Return all packages + hashes
    
    UV->>UV: Create/verify virtual environment
    
    loop For each package
        UV->>PyPI: Download wheel or sdist
        PyPI-->>UV: Return package file
        UV->>UV: Verify hash matches uv.lock
        UV->>Venv: Install into .venv/
    end
    
    UV-->>Dev: Installation complete
```

**Sources:** [agent/uv.lock:1-100](), [.gitignore:27]()

---

## Lockfile Management Best Practices

### Committing Lockfiles

Both lockfiles are committed to version control to ensure reproducibility:

```mermaid
graph LR
    PackageJSON["package.json"] --> Git["Git Repository"]
    PNPMLock["pnpm-lock.yaml"] --> Git
    Pyproject["pyproject.toml"] --> Git
    UVLock["uv.lock"] --> Git
    
    NodeModules["node_modules/"] -.->|excluded| Git
    Venv[".venv/"] -.->|excluded| Git
    
    style NodeModules stroke-dasharray: 5 5
    style Venv stroke-dasharray: 5 5
```

**Excluded from Git:**
```
node_modules
/agent/.venv/
```
[.gitignore:10](), [.gitignore:27]()

**Sources:** [.gitignore:1-31](), [package.json:1-96](), [agent/uv.lock:1-100]()

### Updating Dependencies

| Action | Frontend Command | Backend Command |
|--------|-----------------|-----------------|
| Install from lockfile | `pnpm install` | `uv sync` |
| Add new dependency | `pnpm add <package>` | `uv add <package>` |
| Update dependency | `pnpm update <package>` | `uv update <package>` |
| Update all dependencies | `pnpm update` | `uv update` |
| Remove dependency | `pnpm remove <package>` | `uv remove <package>` |

### Version Constraints

**Frontend Version Constraints:**
- Caret ranges (`^`): Allow minor and patch updates (e.g., `^2.0.106` allows `2.x.x`)
- Tilde ranges (`~`): Allow only patch updates (e.g., `~5.8.3` allows `5.8.x`)
- Exact versions: Pin to specific version (e.g., `19.2.1`)

**Example from package.json:**
```json
"react": "^19.2.1",           // Allows 19.x.x
"typescript": "~5.8.3",       // Allows 5.8.x
```
[package.json:54](), [package.json:89]()

**Backend Version Constraints:**
The Python backend primarily uses exact versions locked in `uv.lock`, with minimum version requirements in `pyproject.toml`.

**Sources:** [package.json:29-95](), [agent/uv.lock:1-400]()

---

## Dependency Categories

### Frontend Dependencies by Purpose

**UI Framework & Components:**
- `react`, `react-dom`: Core UI framework
- `@radix-ui/*`: 15 accessible component primitives
- `lucide-react`: Icon library
- `next-themes`: Theme management

[package.json:31-42](), [package.json:51-53]()

**Styling:**
- `tailwindcss`, `@tailwindcss/vite`: Utility-first CSS framework
- `tailwind-merge`: Merge Tailwind classes without conflicts
- `class-variance-authority`: Type-safe component variants

[package.json:44](), [package.json:48](), [package.json:59-60]()

**AI Integration:**
- `@ai-sdk/react`: React hooks for AI streaming
- `ai`: Vercel AI SDK core
- `streamdown`: Markdown streaming parser

[package.json:30](), [package.json:47](), [package.json:58]()

**State Management:**
- `@tanstack/react-query`: Server state management
- `@uidotdev/usehooks`: Custom React hooks
- `use-stick-to-bottom`: Auto-scroll hook

[package.json:45-46](), [package.json:61]()

**Build & Development:**
- `vite`: Build tool and dev server
- `typescript`: Type checking
- `@vitejs/plugin-react`: React support for Vite
- `vite-tsconfig-paths`: Path alias resolution

[package.json:76](), [package.json:89](), [package.json:91-93]()

**Code Quality:**
- `eslint`: JavaScript/TypeScript linting
- `prettier`: Code formatting
- `@commitlint/cli`: Commit message validation
- `lefthook`: Git hooks manager
- `semantic-release`: Automated versioning

[package.json:65-66](), [package.json:78-86](), [package.json:84](), [package.json:87]()

### Backend Dependencies by Purpose

**Web Framework:**
- `fastapi`: High-performance web framework
- `starlette`: ASGI framework (FastAPI dependency)
- `uvicorn`: ASGI server
- `asgiref`: ASGI utilities

[agent/uv.lock:225-237](), [agent/uv.lock:65-71]()

**AI Integration:**
- `anthropic`: Claude API client
- `google-genai`: Gemini API client
- `pydantic-ai-slim`: Pydantic AI framework

[agent/uv.lock:24-40](), [agent/uv.lock:289-307]()

**Data Validation:**
- `pydantic`: Data validation and serialization
- `annotated-types`: Type annotations for Pydantic

[agent/uv.lock:15-21]()

**HTTP & Networking:**
- `httpx`: Async HTTP client
- `certifi`: SSL certificates
- `requests`: Synchronous HTTP (for google-auth)

[agent/uv.lock:100-105]()

**Utilities:**
- `beautifulsoup4`, `bs4`: HTML parsing
- `click`: CLI framework
- `filelock`: File-based locks

[agent/uv.lock:74-96](), [agent/uv.lock:165-174](), [agent/uv.lock:240-246]()

**Sources:** [package.json:29-95](), [agent/uv.lock:1-500]()

---

## Security Considerations

### Package Integrity Verification

Both package managers verify package integrity using cryptographic hashes:

**pnpm**: Uses SHA-512 hashes stored in the lockfile
[pnpm-lock.yaml:202-800]()

**uv**: Uses SHA-256 hashes for both sdist and wheel files
[agent/uv.lock:10-11](), [agent/uv.lock:38-39]()

### CI/CD Integration

The CI/CD pipeline includes security checks:

**npm audit signatures:**
The GitHub Actions workflow runs `npm audit signatures` to verify package provenance.

[package.json:11]() (publishConfig provenance setting)

### Dependency Update Strategy

Dependencies should be updated regularly but cautiously:
1. Review changelog for breaking changes
2. Update lockfile via package manager commands
3. Run tests to verify compatibility
4. Commit both declaration file and lockfile together

**Sources:** [package.json:9-11](), [pnpm-lock.yaml:1-6](), [agent/uv.lock:1-3]()

---

## Development Workflow Integration

### Installation on Fresh Clone

```mermaid
flowchart LR
    Clone["git clone"] --> InstallFE["pnpm install"]
    InstallFE --> InstallBE["cd agent && uv sync"]
    InstallBE --> Ready["Ready for Development"]
    
    InstallFE -.-> NodeModules["node_modules/"]
    InstallBE -.-> Venv[".venv/"]
```

### Pre-commit Hooks

Lefthook verifies dependency integrity before commits:
[package.json:16]() defines the `prepare` script that installs Git hooks.

### Build Process

**Frontend Build:**
The `build` script compiles TypeScript and bundles assets:
```
tsc -b && vite build
```
[package.json:23]()

**Backend Execution:**
The `dev:server` script activates the virtual environment and runs the server:
```
cd agent && uv run uvicorn chatbot.server:app --port 38001
```
[package.json:22]()

**Sources:** [package.json:15-24](), [.gitignore:10](), [.gitignore:27]()

---

# Page: Deployment & Release

# Deployment & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.releaserc.json](.releaserc.json)
- [vite.config.ts](vite.config.ts)

</details>



This section covers the build, deployment, and release processes for the Pydantic AI Chat UI package. The system uses an automated CI/CD pipeline to build the frontend assets, publish them to npm, and deploy them to the jsDelivr CDN.

**Scope**: This documentation focuses on the frontend package deployment. The backend (`chatbot.server`) is not deployed as part of this package and must be self-hosted by users. For backend setup details, see [Backend Architecture](#3.2).

The deployment process consists of three main components:
- Production build generation using Vite
- Automated CI/CD pipeline via GitHub Actions
- Release automation using semantic-release

---

## Build Process

The production build transforms the TypeScript/React source code into optimized static assets ready for CDN deployment.

### Vite Build Configuration

The build process is configured in [vite.config.ts:1-26]() and optimized for delivery via the jsDelivr CDN. The key configuration settings are:

| Setting | Value | Purpose |
|---------|-------|---------|
| `base` | `https://cdn.jsdelivr.net/npm/@pydantic/ai-chat-ui/dist/` | CDN base path for asset loading in production |
| `assetsDir` | `assets` | Directory for compiled assets within the build output |
| Build command | `vite build` | Triggered via `pnpm run build` |

When running in build mode, the `base` path is set to the jsDelivr CDN URL [vite.config.ts:13](), ensuring all assets are loaded from the CDN in production. During development, the base path is empty, allowing local asset loading.

### Build Output Structure

The build process generates the following structure in the `dist/` directory:

```
dist/
├── index.html          # Entry HTML file
├── assets/             # Optimized JS, CSS, and other assets
│   ├── index-[hash].js
│   ├── index-[hash].css
│   └── ...
└── ...
```

### Asset Optimization

Vite applies the following optimizations during the build:

- **Code splitting**: Automatic chunking of vendor dependencies and application code
- **Minification**: JavaScript and CSS minification
- **Tree shaking**: Removal of unused code
- **Asset hashing**: Content-based hashing for cache busting
- **CSS extraction**: Separate CSS bundles for optimal loading

**Sources**: [vite.config.ts:1-26]()

---

## CI/CD Pipeline

The automated CI/CD pipeline is defined in GitHub Actions and runs on every push to the `main` branch.

### Release Workflow Overview

```mermaid
graph TB
    Trigger["Push to main branch"]
    Checkout["Checkout code<br/>actions/checkout@v6"]
    SetupPNPM["Setup pnpm<br/>pnpm/action-setup@v4"]
    SetupNode["Setup Node.js LTS<br/>actions/setup-node@v6"]
    Install["Install dependencies<br/>pnpm install --frozen-lockfile"]
    Build["Build production assets<br/>pnpm run build"]
    Verify["Verify npm signatures<br/>npm audit signatures"]
    Release["Run semantic-release<br/>npx semantic-release"]
    
    NPM["Publish to npm registry"]
    GitHub["Create GitHub release"]
    Changelog["Update CHANGELOG.md"]
    
    Trigger --> Checkout
    Checkout --> SetupPNPM
    SetupPNPM --> SetupNode
    SetupNode --> Install
    Install --> Build
    Build --> Verify
    Verify --> Release
    
    Release --> NPM
    Release --> GitHub
    Release --> Changelog
```

**Diagram**: GitHub Actions release workflow showing the sequential steps from code checkout to package publication

### Workflow Steps

The release workflow [.github/workflows/release.yml:1-46]() executes the following steps:

#### 1. Checkout Repository
- Uses `actions/checkout@v6` with full git history (`fetch-depth: 0`) [.github/workflows/release.yml:18-21]()
- Full history is required for semantic-release to analyze commits

#### 2. Setup Build Environment
- Installs pnpm package manager [.github/workflows/release.yml:23-24]()
- Configures Node.js LTS with pnpm cache [.github/workflows/release.yml:27-31]()
- Sets npm registry URL for publishing

#### 3. Install Dependencies
- Runs `pnpm install --frozen-lockfile` [.github/workflows/release.yml:33-34]()
- Ensures reproducible builds using exact versions from `pnpm-lock.yaml`

#### 4. Build Production Assets
- Executes `pnpm run build` [.github/workflows/release.yml:36-37]()
- Generates optimized production bundle in `dist/` directory

#### 5. Security Verification
- Runs `npm audit signatures` [.github/workflows/release.yml:39-40]()
- Verifies the cryptographic signatures of installed packages
- Ensures supply chain security before publishing

#### 6. Release
- Executes `npx semantic-release` [.github/workflows/release.yml:42-45]()
- Automated versioning, changelog generation, and publishing

### Required Permissions

The workflow requires the following GitHub token permissions [.github/workflows/release.yml:7-11]():

| Permission | Access | Purpose |
|------------|--------|---------|
| `contents` | write | Update repository files (CHANGELOG.md, package.json) |
| `issues` | write | Comment on issues referenced in commits |
| `pull-requests` | write | Comment on PRs referenced in commits |
| `id-token` | write | Generate OIDC tokens for authentication |

**Sources**: [.github/workflows/release.yml:1-46]()

---

## Release Automation

Release automation is handled by semantic-release, which analyzes commit messages to determine version bumps, generates changelogs, and publishes packages.

### Semantic Release Pipeline

```mermaid
graph LR
    Commits["Git commits<br/>on main branch"]
    Analyze["@semantic-release/commit-analyzer<br/>Parse commits"]
    Determine["Determine version bump<br/>major/minor/patch"]
    Notes["@semantic-release/release-notes-generator<br/>Generate notes"]
    Changelog["@semantic-release/changelog<br/>Update CHANGELOG.md"]
    Version["Update package.json<br/>version field"]
    NPMPublish["@semantic-release/npm<br/>Publish to npm"]
    GitHubRelease["@semantic-release/github<br/>Create GitHub release"]
    GitCommit["@semantic-release/git<br/>Commit CHANGELOG.md"]
    
    Commits --> Analyze
    Analyze --> Determine
    Determine --> Notes
    Notes --> Changelog
    Changelog --> Version
    Version --> NPMPublish
    NPMPublish --> GitHubRelease
    GitHubRelease --> GitCommit
```

**Diagram**: semantic-release plugin execution order and data flow

### Configuration

The semantic-release configuration is defined in [.releaserc.json:1-22]() and specifies the following plugins:

#### 1. Commit Analyzer
- Plugin: `@semantic-release/commit-analyzer` [.releaserc.json:4]()
- Analyzes commit messages following Conventional Commits specification
- Determines the version bump type:
  - `feat:` → minor version bump
  - `fix:` → patch version bump
  - `BREAKING CHANGE:` → major version bump

#### 2. Release Notes Generator
- Plugin: `@semantic-release/release-notes-generator` [.releaserc.json:5]()
- Generates release notes from analyzed commits
- Groups commits by type (Features, Bug Fixes, etc.)

#### 3. Changelog
- Plugin: `@semantic-release/changelog` [.releaserc.json:6-11]()
- Updates `CHANGELOG.md` with new release notes
- Configured to write to `CHANGELOG.md` file [.releaserc.json:9]()

#### 4. NPM Publisher
- Plugin: `@semantic-release/npm` [.releaserc.json:12]()
- Publishes package to npm registry
- Updates version in `package.json`
- Uses authentication token from npm registry configuration

#### 5. GitHub Release
- Plugin: `@semantic-release/github` [.releaserc.json:13]()
- Creates a GitHub release with generated notes
- Uploads build artifacts if configured
- Comments on issues/PRs referenced in the release

#### 6. Git Commit
- Plugin: `@semantic-release/git` [.releaserc.json:14-20]()
- Commits updated files back to the repository
- Assets committed: `CHANGELOG.md`, `package.json` [.releaserc.json:17]()
- Commit message format: `chore(release): ${nextRelease.version} [skip ci]` [.releaserc.json:18]()
- The `[skip ci]` tag prevents triggering another CI build

### Release Process Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant GHA as "GitHub Actions"
    participant SR as "semantic-release"
    participant NPM as "npm Registry"
    participant CDN as "jsDelivr CDN"
    participant GH as "GitHub Releases"
    
    Dev->>Git: "git push origin main<br/>(with conventional commits)"
    Git->>GHA: "Trigger release workflow"
    GHA->>GHA: "Checkout, setup, install, build"
    GHA->>SR: "npx semantic-release"
    
    SR->>SR: "Analyze commits"
    SR->>SR: "Determine version: X.Y.Z"
    SR->>SR: "Generate changelog"
    SR->>SR: "Update package.json & CHANGELOG.md"
    
    SR->>NPM: "npm publish @pydantic/ai-chat-ui@X.Y.Z"
    NPM-->>CDN: "Auto-sync to CDN"
    
    SR->>GH: "Create release X.Y.Z with notes"
    SR->>Git: "Commit updated files [skip ci]"
    
    Note over CDN: "Package available at<br/>cdn.jsdelivr.net/npm/@pydantic/ai-chat-ui@X.Y.Z/"
```

**Diagram**: Complete release flow from developer commit to production deployment

### Version Management

Semantic-release automatically determines the next version based on commit messages:

| Commit Type | Example | Version Impact |
|-------------|---------|----------------|
| `fix:` | `fix: resolve sidebar rendering bug` | Patch (0.0.x) |
| `feat:` | `feat: add new tool visualization` | Minor (0.x.0) |
| `BREAKING CHANGE:` | `feat!: redesign API interface` | Major (x.0.0) |
| Other types | `docs:`, `chore:`, `style:` | No release |

The version is updated in `package.json` and a corresponding git tag is created.

### CDN Deployment

After publishing to npm, the package is automatically available on jsDelivr CDN:

- **Latest version**: `https://cdn.jsdelivr.net/npm/@pydantic/ai-chat-ui/dist/`
- **Specific version**: `https://cdn.jsdelivr.net/npm/@pydantic/ai-chat-ui@1.2.3/dist/`

The CDN serves the optimized assets built by Vite, including all JavaScript, CSS, and other static files. Users can reference the latest version or pin to a specific version for stability.

**Sources**: [.releaserc.json:1-22](), [.github/workflows/release.yml:42-45]()

---

## Deployment Architecture

```mermaid
graph TB
    subgraph "Development"
        DevCommit["Developer commits<br/>with conventional messages"]
    end
    
    subgraph "GitHub"
        MainBranch["main branch"]
        ReleaseWorkflow[".github/workflows/release.yml<br/>GitHub Actions runner"]
    end
    
    subgraph "Build Process"
        ViteBuild["vite build<br/>vite.config.ts"]
        DistFolder["dist/ directory<br/>Optimized assets"]
    end
    
    subgraph "Release Tools"
        SemanticRelease[".releaserc.json<br/>semantic-release"]
        VersionCalc["Commit analysis<br/>Version calculation"]
    end
    
    subgraph "Publication Targets"
        NPMRegistry["npm Registry<br/>@pydantic/ai-chat-ui"]
        GitHubReleases["GitHub Releases<br/>Tags & notes"]
        Changelog["CHANGELOG.md<br/>Version history"]
    end
    
    subgraph "Distribution"
        JsDelivrCDN["jsDelivr CDN<br/>cdn.jsdelivr.net"]
        EndUsers["End Users<br/>Load via CDN"]
    end
    
    DevCommit --> MainBranch
    MainBranch -->|"Triggers on push"| ReleaseWorkflow
    ReleaseWorkflow --> ViteBuild
    ViteBuild --> DistFolder
    ReleaseWorkflow --> SemanticRelease
    SemanticRelease --> VersionCalc
    
    DistFolder --> NPMRegistry
    VersionCalc --> NPMRegistry
    VersionCalc --> GitHubReleases
    VersionCalc --> Changelog
    
    NPMRegistry -->|"Auto-sync"| JsDelivrCDN
    JsDelivrCDN --> EndUsers
```

**Diagram**: Complete deployment architecture showing code flow from development to end-user delivery

### Key Files in Deployment Process

| File | Purpose | Stage |
|------|---------|-------|
| `vite.config.ts` | Build configuration and CDN path setup | Build |
| `.github/workflows/release.yml` | CI/CD pipeline definition | CI/CD |
| `.releaserc.json` | Release automation configuration | Release |
| `package.json` | Package metadata and version | All stages |
| `pnpm-lock.yaml` | Dependency lockfile for reproducible builds | Build |
| `CHANGELOG.md` | Auto-generated version history | Release |

**Sources**: [vite.config.ts:1-26](), [.github/workflows/release.yml:1-46](), [.releaserc.json:1-22]()

---

## Manual Release Process

While the automated pipeline handles most releases, manual intervention may be required in certain scenarios.

### Triggering a Manual Release

1. Ensure all changes are committed with conventional commit messages
2. Push to the `main` branch: `git push origin main`
3. The GitHub Actions workflow automatically triggers
4. Monitor the workflow at `https://github.com/pydantic/ai-chat-ui/actions`

### Troubleshooting Failed Releases

If the release workflow fails:

1. **Build failures**: Check the "Build" step logs for compilation errors
2. **Security audit failures**: Review `npm audit signatures` output for compromised packages
3. **semantic-release failures**: Verify commit message format follows Conventional Commits
4. **npm publishing failures**: Check npm authentication and package permissions

### Local Build Testing

Before pushing, test the production build locally:

```bash
# Build production assets
pnpm run build

# Verify build output
ls -la dist/

# Preview production build locally
pnpm preview
```

This allows verification of the build process without triggering a release.

**Sources**: [.github/workflows/release.yml:1-46]()

---

# Page: Build Process

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package.json](package.json)
- [src/components/ai-elements/reasoning.tsx](src/components/ai-elements/reasoning.tsx)
- [tsconfig.json](tsconfig.json)
- [vite.config.ts](vite.config.ts)

</details>



This document explains how the production build is created for the `@pydantic/ai-chat-ui` package. It covers TypeScript compilation, Vite bundling, asset optimization, and the configuration for CDN deployment via jsDelivr.

For information about the CI/CD automation that triggers builds on push, see [CI/CD Pipeline](#7.2). For details about how releases are published to npm, see [Release Automation](#7.3). For development server configuration, see [Build System](#4.1).

---

## Overview

The build process transforms the TypeScript source code in `src/` into optimized JavaScript bundles suitable for distribution via npm and CDN. The process consists of two main steps executed sequentially:

1. **TypeScript compilation** via `tsc -b` to validate types and generate type declaration files
2. **Vite bundling** to create optimized production assets in the `dist/` directory

The build is configured to generate assets with a CDN base URL (`https://cdn.jsdelivr.net/npm/@pydantic/ai-chat-ui/dist/`) so that the package can be consumed directly from the jsDelivr CDN after publication to npm.

Sources: [package.json:23](), [vite.config.ts:13]()

---

## Build Command

The production build is triggered via the `build` script defined in `package.json`:

```json
"build": "tsc -b && vite build"
```

This command:
1. Runs TypeScript in build mode (`tsc -b`) to check types and generate declarations
2. Runs Vite's production build to bundle and optimize assets

The build is typically executed:
- By developers locally before testing a production build via `pnpm run build`
- By the CI/CD pipeline in GitHub Actions before publishing (see [CI/CD Pipeline](#7.2))

Sources: [package.json:23]()

---

## Build Workflow

The following diagram shows the complete build process from source files to published artifacts:

```mermaid
graph TB
    subgraph "Source Files"
        TSFiles["TypeScript Source<br/>src/**/*.tsx"]
        CSSFiles["CSS Source<br/>src/**/*.css"]
        Assets["Static Assets<br/>public/"]
        Config["Build Configuration<br/>vite.config.ts<br/>tsconfig.json"]
    end
    
    subgraph "TypeScript Compilation"
        TSC["tsc -b<br/>TypeScript Compiler"]
        TypeCheck["Type Validation"]
        DTS["Declaration Files<br/>.d.ts"]
    end
    
    subgraph "Vite Build Process"
        ViteBuild["vite build"]
        TreeShake["Tree Shaking<br/>Dead Code Elimination"]
        Minify["Minification<br/>JavaScript/CSS"]
        ChunkSplit["Code Splitting<br/>Dynamic Imports"]
        AssetHash["Asset Hashing<br/>Cache Busting"]
    end
    
    subgraph "Build Output"
        DistFolder["dist/<br/>Build Artifacts"]
        AssetsDir["dist/assets/<br/>Hashed Assets"]
        IndexHTML["dist/index.html<br/>Entry Point"]
        BuildInfo["tsconfig.tsbuildinfo<br/>Build Cache"]
    end
    
    subgraph "Distribution"
        NPM["npm Registry<br/>@pydantic/ai-chat-ui"]
        CDN["jsDelivr CDN<br/>cdn.jsdelivr.net"]
    end
    
    TSFiles --> TSC
    CSSFiles --> ViteBuild
    Assets --> ViteBuild
    Config --> TSC
    Config --> ViteBuild
    
    TSC --> TypeCheck
    TSC --> DTS
    TSC --> BuildInfo
    
    TypeCheck --> ViteBuild
    
    ViteBuild --> TreeShake
    TreeShake --> Minify
    Minify --> ChunkSplit
    ChunkSplit --> AssetHash
    
    AssetHash --> DistFolder
    DistFolder --> AssetsDir
    DistFolder --> IndexHTML
    
    DistFolder --> NPM
    NPM --> CDN
```

Sources: [package.json:23](), [vite.config.ts:1-25](), [tsconfig.json:1-29]()

---

## TypeScript Compilation

The first phase of the build runs TypeScript in build mode using the `tsc -b` command. This performs type checking and generates type declaration files but does **not** emit JavaScript (due to `"noEmit": true` in the TypeScript configuration).

### TypeScript Configuration

Key compiler options from `tsconfig.json`:

| Option | Value | Purpose |
|--------|-------|---------|
| `target` | `ES2022` | Output modern JavaScript syntax |
| `module` | `ESNext` | Use ES module syntax |
| `moduleResolution` | `bundler` | Optimize for bundler tools like Vite |
| `jsx` | `react-jsx` | Use React 17+ automatic JSX runtime |
| `noEmit` | `true` | Don't emit JavaScript (Vite handles this) |
| `strict` | `true` | Enable all strict type-checking options |
| `skipLibCheck` | `true` | Skip type checking of declaration files for faster builds |

The build mode (`-b` flag) enables incremental compilation, caching build information in `tsconfig.tsbuildinfo` to speed up subsequent builds.

Sources: [tsconfig.json:1-29](), [package.json:23]()

### Path Aliases

TypeScript is configured with a path alias `@/*` that maps to `./src/*`, allowing imports like:

```typescript
import { cn } from '@/lib/utils'
```

The `vite-tsconfig-paths` plugin ensures Vite respects these path mappings during the build.

Sources: [tsconfig.json:24-26](), [vite.config.ts:4]()

---

## Vite Build Configuration

After TypeScript compilation succeeds, Vite performs the actual bundling and optimization. The configuration is defined in `vite.config.ts`.

### Build-Specific Configuration

```mermaid
graph LR
    subgraph "vite.config.ts"
        DefineConfig["defineConfig()"]
        CommandCheck["command === 'build'"]
        BaseURL["base: cdn.jsdelivr.net URL"]
        BuildOptions["build.assetsDir: 'assets'"]
    end
    
    subgraph "Plugins"
        ReactPlugin["react()<br/>@vitejs/plugin-react"]
        TailwindPlugin["tailwindcss()<br/>@tailwindcss/vite"]
        PathsPlugin["tsconfigPaths()<br/>vite-tsconfig-paths"]
    end
    
    DefineConfig --> CommandCheck
    CommandCheck -->|"build mode"| BaseURL
    CommandCheck -->|"build mode"| BuildOptions
    
    DefineConfig --> ReactPlugin
    DefineConfig --> TailwindPlugin
    DefineConfig --> PathsPlugin
    
    ReactPlugin --> "React Fast Refresh<br/>JSX Transformation"
    TailwindPlugin --> "TailwindCSS Processing<br/>Utility Class Generation"
    PathsPlugin --> "@/* Path Resolution"
```

Sources: [vite.config.ts:1-25]()

### CDN Base URL

The most critical build configuration is the `base` option, which is conditionally set based on the build command:

```typescript
base: command === 'build' ? 'https://cdn.jsdelivr.net/npm/@pydantic/ai-chat-ui/dist/' : ''
```

When building for production (`command === 'build'`), all asset references in the generated HTML and JavaScript are prefixed with this CDN URL. This allows the built application to be served directly from jsDelivr after the package is published to npm.

In development mode, `base` is empty (`''`), so assets are served locally from the Vite dev server.

Sources: [vite.config.ts:13]()

### Asset Directory

The `assetsDir` option configures where bundled assets (JavaScript, CSS, images, fonts) are placed within the `dist/` directory:

```typescript
build: {
  assetsDir: 'assets',
}
```

This results in a structure like:
```
dist/
  index.html
  assets/
    index-[hash].js
    index-[hash].css
    [other-assets]-[hash].[ext]
```

Sources: [vite.config.ts:14-16]()

---

## Build Plugins

Vite is configured with three plugins that handle different aspects of the build:

### Plugin Configuration Diagram

```mermaid
graph TB
    subgraph "react()"
        ReactFastRefresh["Fast Refresh<br/>HMR for React"]
        JSXTransform["JSX → JavaScript<br/>React.createElement"]
        ReactProd["Production Optimizations<br/>Dead Code Elimination"]
    end
    
    subgraph "tailwindcss()"
        CSSParse["Parse Tailwind Classes"]
        UtilGen["Generate Utility CSS"]
        CSSMinify["Minify CSS Output"]
        PurgeCSS["Remove Unused Styles"]
    end
    
    subgraph "tsconfigPaths()"
        PathRead["Read tsconfig.json paths"]
        AliasResolve["Resolve @/* imports"]
        ModuleMap["Map to src/* files"]
    end
    
    ReactFastRefresh -.->|"dev only"| DevMode["Development Mode"]
    JSXTransform --> BuildOutput["Built Output"]
    ReactProd --> BuildOutput
    
    CSSParse --> UtilGen
    UtilGen --> PurgeCSS
    PurgeCSS --> CSSMinify
    CSSMinify --> BuildOutput
    
    PathRead --> AliasResolve
    AliasResolve --> ModuleMap
    ModuleMap --> BuildOutput
```

Sources: [vite.config.ts:1-4,12]()

| Plugin | Package | Purpose |
|--------|---------|---------|
| `react()` | `@vitejs/plugin-react` | Transforms JSX, enables Fast Refresh in dev mode |
| `tailwindcss()` | `@tailwindcss/vite` | Processes Tailwind utility classes, purges unused CSS |
| `tsconfigPaths()` | `vite-tsconfig-paths` | Resolves `@/*` path aliases from `tsconfig.json` |

Sources: [vite.config.ts:1-4,12](), [package.json:44,60,76,93]()

---

## Build Artifacts

The build process generates the following artifacts in the `dist/` directory:

### Directory Structure

```
dist/
├── index.html              # Entry point HTML file with CDN asset URLs
└── assets/
    ├── index-[hash].js     # Main application bundle (minified)
    ├── index-[hash].css    # Compiled styles (TailwindCSS utilities)
    └── [chunk]-[hash].js   # Code-split chunks (if any)
```

The `[hash]` is a content-based hash that changes when the file content changes, enabling long-term caching (cache busting).

Sources: [vite.config.ts:14-16](), [package.json:26-28]()

### Published Files

Only the `dist/` directory is published to npm, as specified in the `files` field:

```json
"files": [
  "dist"
]
```

This ensures the npm package contains only the production build artifacts, not source files or development dependencies.

Sources: [package.json:26-28]()

---

## Build Optimizations

Vite applies several automatic optimizations during the production build:

### Optimization Summary Table

| Optimization | Description | Benefit |
|-------------|-------------|---------|
| **Tree Shaking** | Removes unused code from the final bundle | Smaller bundle size |
| **Minification** | Removes whitespace, shortens variable names | Smaller file size, faster downloads |
| **Code Splitting** | Splits code into separate chunks for lazy loading | Faster initial load time |
| **Asset Hashing** | Adds content hashes to filenames | Enables long-term caching |
| **CSS Purging** | Removes unused Tailwind utility classes | Smaller CSS bundle |
| **ES Module Output** | Uses native ES modules | Better tree shaking, modern browser support |

These optimizations are applied automatically by Vite and don't require explicit configuration in this project.

Sources: [vite.config.ts:1-25]()

---

## Build Verification

After the build completes, developers can verify the production build locally using:

```bash
pnpm run preview
```

This starts a local server that serves the built files from `dist/`, allowing verification that:
- All assets load correctly with the CDN base URL
- The application functions properly in production mode
- Build artifacts are optimized and minified

Sources: [package.json:24]()

---

## Build Output Analysis

The build process can generate a bundle size analysis (currently commented out) using the `vite-bundle-analyzer` plugin:

```typescript
// import { analyzer } from 'vite-bundle-analyzer'
```

When enabled, this plugin generates a visual representation of the bundle composition, helping identify large dependencies and optimization opportunities.

Sources: [vite.config.ts:5](), [package.json:92]()

---

## Integration with CI/CD

The build process is automatically executed in the GitHub Actions CI/CD pipeline before:
1. Running security audits (`npm audit signatures`)
2. Publishing to npm via semantic-release
3. Creating GitHub releases

The CI/CD pipeline ensures every published version has been successfully built and tested. For details on the automated workflow, see [CI/CD Pipeline](#7.2) and [Release Automation](#7.3).

Sources: [package.json:9-12]()

---

## Development vs Production Build

The key differences between development and production builds:

| Aspect | Development (`pnpm run dev`) | Production (`pnpm run build`) |
|--------|------------------------------|-------------------------------|
| **Base URL** | Empty string (local assets) | jsDelivr CDN URL |
| **Minification** | Disabled | Enabled |
| **Source Maps** | Inline source maps | Separate source map files |
| **Hot Module Replacement** | Enabled via Fast Refresh | Not applicable |
| **Type Checking** | On-demand via `typecheck` script | Strict checking via `tsc -b` |
| **CSS Processing** | JIT compilation | Full build with purging |
| **Bundle Size** | Not optimized | Optimized via tree shaking |

Sources: [vite.config.ts:11-25](), [package.json:17,21,23]()

---

## Environment Variables

The build process does not require any environment variables. All configuration is static and defined in:
- `vite.config.ts` for Vite settings
- `tsconfig.json` for TypeScript settings
- `package.json` for build scripts

The `BACKEND_PORT` environment variable used in development mode is **not** used during the build process.

Sources: [vite.config.ts:8](), [package.json:21]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [package.json](package.json)

</details>



## Purpose and Scope

This document explains the GitHub Actions CI/CD pipeline that automates the build, test, security verification, and release process for the `@pydantic/ai-chat-ui` package. The pipeline runs on every push to the `main` branch and handles the complete workflow from dependency installation to npm package publication and GitHub release creation.

For information about the build process itself, see [Build Process](#7.1). For details on how semantic-release automates versioning and changelog generation, see [Release Automation](#7.3). For pre-commit quality checks, see [Git Hooks & Commit Standards](#6.2).

**Sources:** [.github/workflows/release.yml:1-46](), [package.json:1-96]()

---

## Pipeline Overview

The CI/CD pipeline is defined in a single GitHub Actions workflow file that orchestrates all steps from code checkout to package publication. The pipeline is designed to run automatically on every push to the main branch, ensuring that all changes are built, verified, and potentially released without manual intervention.

### Workflow Architecture

```mermaid
graph TB
    Trigger["Push to main branch"]
    Checkout["Checkout code<br/>(actions/checkout@v6)"]
    SetupPnpm["Setup pnpm<br/>(pnpm/action-setup@v4)"]
    SetupNode["Setup Node.js LTS<br/>(actions/setup-node@v6)"]
    Install["Install dependencies<br/>(pnpm install --frozen-lockfile)"]
    Build["Build package<br/>(pnpm run build)"]
    Audit["Verify npm signatures<br/>(npm audit signatures)"]
    Release["Run semantic-release<br/>(npx semantic-release)"]
    
    NPMRegistry["npm Registry<br/>(registry.npmjs.org)"]
    GitHubReleases["GitHub Releases"]
    
    Trigger --> Checkout
    Checkout --> SetupPnpm
    SetupPnpm --> SetupNode
    SetupNode --> Install
    Install --> Build
    Build --> Audit
    Audit --> Release
    
    Release -.->|"Publish package"| NPMRegistry
    Release -.->|"Create release"| GitHubReleases
```

**Sources:** [.github/workflows/release.yml:1-46]()

---

## Workflow Trigger Configuration

The workflow is configured to run exclusively on pushes to the `main` branch, ensuring that only merged changes trigger the CI/CD process.

### Trigger Specification

| Property | Value |
|----------|-------|
| Event Type | `push` |
| Branches | `main` |
| Manual Trigger | Not supported |
| Pull Request | Not triggered |

This configuration means:
- Direct pushes to `main` trigger the workflow
- Merged pull requests trigger the workflow (as they create a push event)
- Pull requests to `main` do NOT trigger this workflow (preventing unnecessary builds)
- Manual workflow dispatch is not configured

**Sources:** [.github/workflows/release.yml:3-5]()

---

## Job Configuration and Permissions

The workflow defines a single job named `release` that runs on `ubuntu-latest` runners. The job requires specific permissions to interact with GitHub resources and npm.

### Permission Model

```mermaid
graph LR
    Job["release job<br/>(ubuntu-latest)"]
    
    Contents["contents: write<br/>(Create releases)"]
    Issues["issues: write<br/>(Comment on issues)"]
    PRs["pull-requests: write<br/>(Comment on PRs)"]
    IDToken["id-token: write<br/>(npm provenance)"]
    
    Job --> Contents
    Job --> Issues
    Job --> PRs
    Job --> IDToken
    
    Contents --> GitHubAPI["GitHub API"]
    Issues --> GitHubAPI
    PRs --> GitHubAPI
    IDToken --> NPMProvenance["npm Provenance<br/>Attestation"]
```

### Permissions Table

| Permission | Level | Purpose |
|------------|-------|---------|
| `contents` | `write` | Create GitHub releases and update repository |
| `issues` | `write` | Comment on issues referenced in commits |
| `pull-requests` | `write` | Comment on PRs referenced in commits |
| `id-token` | `write` | Generate provenance attestations for npm |

The `id-token: write` permission enables [npm provenance](https://docs.npmjs.com/generating-provenance-statements), which creates cryptographic attestations linking the published package to its source code and build process.

**Sources:** [.github/workflows/release.yml:7-11](), [.github/workflows/release.yml:14-16](), [package.json:9-12]()

---

## Pipeline Steps

The pipeline executes seven sequential steps, each with a specific responsibility in the build and release process.

### Step 1: Code Checkout

```mermaid
graph LR
    CheckoutAction["actions/checkout@v6"]
    Options["fetch-depth: 0"]
    Result["Full git history<br/>available for semantic-release"]
    
    CheckoutAction --> Options
    Options --> Result
```

The checkout step clones the repository with full git history (`fetch-depth: 0`), which is required by semantic-release to analyze commit messages and determine the next version.

**Sources:** [.github/workflows/release.yml:18-21]()

### Step 2: Package Manager Setup

```mermaid
graph LR
    SetupPnpm["pnpm/action-setup@v4"]
    PackageJSON["package.json<br/>packageManager field"]
    Version["pnpm@10.27.0"]
    
    SetupPnpm --> PackageJSON
    PackageJSON --> Version
```

The `pnpm/action-setup` action reads the `packageManager` field from `package.json` to install the exact version of pnpm specified.

**Sources:** [.github/workflows/release.yml:23-24](), [package.json:3]()

### Step 3: Node.js Environment Setup

```mermaid
graph LR
    SetupNode["actions/setup-node@v6"]
    NodeVersion["node-version: lts/*"]
    Cache["cache: pnpm"]
    Registry["registry-url:<br/>registry.npmjs.org"]
    
    SetupNode --> NodeVersion
    SetupNode --> Cache
    SetupNode --> Registry
    
    Cache --> CacheHit["Cache dependencies<br/>for faster builds"]
    Registry --> NPMAuth["Configure npm<br/>authentication"]
```

Configuration details:

| Setting | Value | Purpose |
|---------|-------|---------|
| `node-version` | `lts/*` | Use latest LTS version of Node.js |
| `cache` | `pnpm` | Cache pnpm store for faster installs |
| `registry-url` | `https://registry.npmjs.org` | Configure npm registry for publishing |

**Sources:** [.github/workflows/release.yml:26-31]()

### Step 4: Dependency Installation

The pipeline installs dependencies using `pnpm install --frozen-lockfile`, which:
- Installs exact versions from `pnpm-lock.yaml`
- Fails if lockfile is out of sync with `package.json`
- Ensures reproducible builds across environments

**Sources:** [.github/workflows/release.yml:33-34]()

### Step 5: Production Build

```mermaid
graph LR
    BuildCmd["pnpm run build"]
    TSC["tsc -b<br/>(TypeScript compile)"]
    ViteBuild["vite build<br/>(Bundle assets)"]
    DistDir["dist/<br/>(Build output)"]
    
    BuildCmd --> TSC
    BuildCmd --> ViteBuild
    
    TSC --> DistDir
    ViteBuild --> DistDir
```

The build command executes two operations:
1. **TypeScript Compilation**: `tsc -b` compiles TypeScript with build mode
2. **Vite Build**: `vite build` bundles and optimizes assets

The output is written to the `dist/` directory, which is the only directory included in the published package.

**Sources:** [.github/workflows/release.yml:36-37](), [package.json:23](), [package.json:26-28]()

### Step 6: Security Verification

```mermaid
graph LR
    AuditCmd["npm audit signatures"]
    Verify["Verify package<br/>signatures"]
    
    Success["Signatures valid"]
    Failure["Signatures invalid<br/>(pipeline fails)"]
    
    AuditCmd --> Verify
    Verify --> Success
    Verify --> Failure
```

The `npm audit signatures` command verifies the cryptographic signatures of all installed packages, ensuring:
- Packages haven't been tampered with
- Packages are from verified publishers
- Supply chain integrity is maintained

If any signature verification fails, the pipeline aborts before publishing.

**Sources:** [.github/workflows/release.yml:39-40]()

### Step 7: Automated Release

The final step executes `semantic-release`, which:
1. Analyzes commit messages since last release
2. Determines next version based on conventional commits
3. Generates changelog
4. Updates `package.json` version
5. Publishes to npm registry
6. Creates GitHub release with release notes
7. Commits version changes back to repository

The `GITHUB_TOKEN` secret is provided automatically by GitHub Actions.

**Sources:** [.github/workflows/release.yml:42-45]()

---

## Security and Provenance Features

The pipeline implements multiple security features to ensure package integrity and supply chain security.

### Security Mechanisms Table

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Frozen Lockfile | `--frozen-lockfile` flag | Prevent dependency injection |
| Signature Verification | `npm audit signatures` | Verify package authenticity |
| Provenance | `publishConfig.provenance: true` | Link package to source code |
| ID Token | `id-token: write` permission | Generate cryptographic attestations |

### Provenance Attestation Flow

```mermaid
graph TB
    Build["Build Process<br/>(GitHub Actions)"]
    IDToken["GitHub ID Token"]
    NPMPublish["npm publish<br/>(with provenance)"]
    Attestation["Provenance Attestation"]
    Registry["npm Registry"]
    
    Build --> IDToken
    IDToken --> NPMPublish
    NPMPublish --> Attestation
    Attestation --> Registry
    
    Attestation -.->|"Contains"| SourceRepo["Source Repository"]
    Attestation -.->|"Contains"| CommitSHA["Commit SHA"]
    Attestation -.->|"Contains"| WorkflowPath["Workflow Path"]
    Attestation -.->|"Contains"| BuildLogs["Build Logs URL"]
```

The `publishConfig.provenance: true` setting in `package.json` enables npm to generate a provenance attestation, which:
- Links the published package to its exact source code commit
- Records the GitHub Actions workflow that built it
- Creates a cryptographic signature proving authenticity
- Allows consumers to verify the package origin

**Sources:** [package.json:9-12](), [.github/workflows/release.yml:7-11](), [.github/workflows/release.yml:39-40]()

---

## Environment Variables and Secrets

The pipeline uses both automatic and configured environment variables and secrets.

### Environment Variables

| Variable | Source | Purpose | Step |
|----------|--------|---------|------|
| `GITHUB_TOKEN` | Automatic | Authenticate to GitHub API | Release |
| `NODE_AUTH_TOKEN` | Not set | Would be used for npm auth (not needed) | - |

### Automatic Secrets

GitHub Actions automatically provides:
- `GITHUB_TOKEN`: Scoped to the repository with the permissions specified in the workflow
- `GITHUB_REPOSITORY`: Repository name (e.g., `pydantic/ai-chat-ui`)
- `GITHUB_SHA`: Commit SHA that triggered the workflow
- `GITHUB_REF`: Git ref that triggered the workflow

### npm Authentication

The pipeline does **not** require explicit npm authentication tokens because semantic-release handles npm publishing using the npm provenance flow with the GitHub ID token. The `registry-url` configuration in the Node.js setup step prepares the environment for npm publishing.

**Sources:** [.github/workflows/release.yml:43-45](), [.github/workflows/release.yml:26-31]()

---

## Pipeline Execution Flow

The complete execution flow from trigger to publication follows this sequence:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant GHA as GitHub Actions
    participant Runner as Ubuntu Runner
    participant NPM as npm Registry
    participant GHR as GitHub Releases
    
    Dev->>Git: Push to main branch
    Git->>GHA: Trigger workflow
    GHA->>Runner: Start ubuntu-latest
    
    Runner->>Git: Checkout (fetch-depth: 0)
    Runner->>Runner: Setup pnpm@10.27.0
    Runner->>Runner: Setup Node.js LTS
    Runner->>NPM: Cache check
    Runner->>Runner: pnpm install --frozen-lockfile
    Runner->>Runner: pnpm run build (tsc + vite)
    Runner->>NPM: npm audit signatures
    
    alt Signatures Valid
        Runner->>Runner: npx semantic-release
        Runner->>Git: Analyze commits
        Runner->>Git: Determine version
        
        alt Version Increment Needed
            Runner->>NPM: npm publish (with provenance)
            NPM-->>Runner: Package published
            Runner->>GHR: Create release + notes
            GHR-->>Runner: Release created
            Runner->>Git: Commit version bump
            Git-->>Dev: Release notification
        else No Release Needed
            Runner-->>GHA: No version increment
        end
    else Signatures Invalid
        Runner-->>GHA: Pipeline fails
    end
```

**Sources:** [.github/workflows/release.yml:1-46](), [package.json:23]()

---

## Integration with Development Workflow

The CI/CD pipeline integrates with several other development processes:

### Pre-Pipeline Quality Gates

Before code reaches the CI/CD pipeline:
1. **Lefthook** runs pre-commit hooks (see [Git Hooks & Commit Standards](#6.2))
2. **ESLint** and **Prettier** enforce code style (see [Code Quality Tools](#6.1))
3. **TypeScript** type checking prevents type errors
4. **Commitlint** validates commit message format

### Post-Pipeline Deployment

After successful pipeline execution:
1. Package is available on npm as `@pydantic/ai-chat-ui`
2. jsDelivr CDN automatically serves the latest version
3. GitHub releases provide version history and changelogs
4. Consumers can install with `npm install @pydantic/ai-chat-ui`

### Failure Handling

If the pipeline fails:
- No package is published to npm
- No GitHub release is created
- The commit that triggered the failure is marked with a failed status
- Developers are notified via GitHub notifications
- Subsequent pushes to main retry the entire pipeline

**Sources:** [package.json:2](), [package.json:5-8](), [.github/workflows/release.yml:1-46]()

---

## Pipeline Artifacts and Outputs

The pipeline generates several artifacts and outputs during execution.

### Build Artifacts

| Artifact | Location | Contents | Included in Package |
|----------|----------|----------|---------------------|
| Compiled JavaScript | `dist/` | ES modules | Yes |
| Type Definitions | `dist/` | `.d.ts` files | Yes |
| Source Maps | `dist/` | `.map` files | Yes |
| Asset Files | `dist/assets/` | CSS, images | Yes |
| Build Info | `tsconfig.tsbuildinfo` | TypeScript cache | No |

The `files` array in `package.json` specifies that only the `dist/` directory is included in the published package.

### Release Outputs

Successful releases create:
- **npm Package**: Published at `https://registry.npmjs.org/@pydantic/ai-chat-ui`
- **GitHub Release**: Created at `https://github.com/pydantic/ai-chat-ui/releases`
- **Changelog Entry**: Generated in `CHANGELOG.md` (see [Release Automation](#7.3))
- **Git Tag**: Created with version number (e.g., `v1.0.0`)
- **Provenance Attestation**: Uploaded to npm registry

**Sources:** [package.json:26-28](), [.gitignore:10-13]()

---

# Page: Release Automation

# Release Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.releaserc.json](.releaserc.json)
- [CHANGELOG.md](CHANGELOG.md)

</details>



## Purpose and Scope

This document describes the automated release process for the Pydantic AI Chat UI package. The system uses `semantic-release` to automatically determine version numbers, generate changelogs, publish to npm, and create GitHub releases based on commit message conventions.

For information about the CI/CD pipeline that runs the release, see [CI/CD Pipeline](#7.2). For details about commit message conventions enforced by git hooks, see [Git Hooks & Commit Standards](#6.2). For the build process that creates production artifacts, see [Build Process](#7.1).

## Overview

The release automation system is triggered on every push to the `main` branch. It analyzes commit messages following Conventional Commits format to automatically:

- Determine the next semantic version number (major, minor, or patch)
- Generate release notes from commit messages
- Update `CHANGELOG.md` and `package.json`
- Publish the package to npm registry
- Create a GitHub release with notes
- Commit version changes back to the repository

**Sources:** [.github/workflows/release.yml](), [.releaserc.json]()

## Release Workflow

The following diagram shows the complete release workflow from commit to publication:

```mermaid
graph TB
    Dev["Developer pushes to main"]
    GHA["GitHub Actions triggered<br/>.github/workflows/release.yml"]
    Checkout["Checkout repository<br/>fetch-depth: 0"]
    Setup["Setup pnpm + Node.js<br/>LTS version"]
    Install["pnpm install --frozen-lockfile"]
    Build["pnpm run build<br/>Vite production build"]
    Audit["npm audit signatures<br/>Verify package integrity"]
    SemanticRelease["npx semantic-release"]
    
    subgraph "semantic-release plugins"
        CommitAnalyzer["@semantic-release/commit-analyzer<br/>Parse commit messages"]
        ReleaseNotes["@semantic-release/release-notes-generator<br/>Generate release notes"]
        Changelog["@semantic-release/changelog<br/>Update CHANGELOG.md"]
        NPM["@semantic-release/npm<br/>Publish to npm"]
        GitHub["@semantic-release/github<br/>Create GitHub release"]
        Git["@semantic-release/git<br/>Commit version bump"]
    end
    
    NPMRegistry[("npm registry<br/>Published package")]
    GitHubRelease[("GitHub Releases<br/>Release notes")]
    Repo[("Repository<br/>Updated CHANGELOG.md & package.json")]
    
    Dev --> GHA
    GHA --> Checkout
    Checkout --> Setup
    Setup --> Install
    Install --> Build
    Build --> Audit
    Audit --> SemanticRelease
    
    SemanticRelease --> CommitAnalyzer
    CommitAnalyzer --> ReleaseNotes
    ReleaseNotes --> Changelog
    Changelog --> NPM
    NPM --> GitHub
    GitHub --> Git
    
    NPM --> NPMRegistry
    GitHub --> GitHubRelease
    Git --> Repo
```

**Sources:** [.github/workflows/release.yml:1-46]()

## GitHub Actions Workflow

The release workflow is defined in `.github/workflows/release.yml` and runs on the `ubuntu-latest` runner.

### Trigger Configuration

The workflow triggers on pushes to the `main` branch:

```yaml
on:
  push:
    branches: [main]
```

**Sources:** [.github/workflows/release.yml:3-5]()

### Required Permissions

The workflow requires extensive permissions to perform release operations:

| Permission | Purpose |
|------------|---------|
| `contents: write` | Update repository files (CHANGELOG.md, package.json) |
| `issues: write` | Close issues referenced in commits |
| `pull-requests: write` | Comment on PRs included in release |
| `id-token: write` | Publish to npm with provenance |

**Sources:** [.github/workflows/release.yml:7-11]()

### Workflow Steps

The following table describes each step in the release job:

| Step | Action | Purpose |
|------|--------|---------|
| Checkout | `actions/checkout@v6` | Clone repository with full history (`fetch-depth: 0`) |
| Setup pnpm | `pnpm/action-setup@v4` | Install pnpm package manager |
| Setup Node.js | `actions/setup-node@v6` | Install Node.js LTS with pnpm cache |
| Install dependencies | `pnpm install --frozen-lockfile` | Install exact versions from lockfile |
| Build | `pnpm run build` | Create production build via Vite |
| Verify signatures | `npm audit signatures` | Verify npm package signatures for security |
| Release | `npx semantic-release` | Execute automated release process |

The workflow uses `--frozen-lockfile` to ensure reproducible builds and includes a security check via `npm audit signatures` before releasing.

**Sources:** [.github/workflows/release.yml:18-45]()

## semantic-release Configuration

The semantic-release behavior is configured in `.releaserc.json`. The following diagram shows how the plugins process commits into releases:

```mermaid
graph LR
    Commits["Git commits<br/>feat:/fix:/BREAKING CHANGE"]
    
    subgraph "Analysis Phase"
        Analyzer["@semantic-release/commit-analyzer"]
        VersionType["Determine version bump<br/>major/minor/patch"]
    end
    
    subgraph "Preparation Phase"
        Notes["@semantic-release/release-notes-generator"]
        ChangelogPlugin["@semantic-release/changelog"]
        ChangelogFile["CHANGELOG.md"]
    end
    
    subgraph "Publish Phase"
        NPMPlugin["@semantic-release/npm"]
        NPMReg["npm registry"]
        GitHubPlugin["@semantic-release/github"]
        GitHubRel["GitHub release"]
    end
    
    subgraph "Commit Phase"
        GitPlugin["@semantic-release/git"]
        Commit["Commit changes<br/>message: chore(release): version"]
    end
    
    Commits --> Analyzer
    Analyzer --> VersionType
    VersionType --> Notes
    Notes --> ChangelogPlugin
    ChangelogPlugin --> ChangelogFile
    ChangelogFile --> NPMPlugin
    NPMPlugin --> NPMReg
    NPMReg --> GitHubPlugin
    GitHubPlugin --> GitHubRel
    GitHubRel --> GitPlugin
    GitPlugin --> Commit
```

**Sources:** [.releaserc.json:1-22]()

### Plugin Configuration

The configuration defines six plugins that execute in sequence:

#### 1. Commit Analyzer

Analyzes commit messages to determine the type of version bump:

- `feat:` commits → minor version bump
- `fix:` commits → patch version bump
- `BREAKING CHANGE:` → major version bump

**Sources:** [.releaserc.json:4]()

#### 2. Release Notes Generator

Generates formatted release notes from commit messages, grouping by type (Features, Bug Fixes, etc.).

**Sources:** [.releaserc.json:5]()

#### 3. Changelog Plugin

Updates `CHANGELOG.md` with the generated release notes:

```json
{
  "changelogFile": "CHANGELOG.md"
}
```

The changelog file is tracked in git and updated with each release.

**Sources:** [.releaserc.json:6-11]()

#### 4. NPM Plugin

Publishes the package to the npm registry. This uses the default configuration which:

- Updates `package.json` with the new version
- Publishes the `dist/` directory created by Vite build
- Uses npm provenance (enabled by `id-token: write` permission)

**Sources:** [.releaserc.json:12]()

#### 5. GitHub Plugin

Creates a GitHub release with:

- Release tag (e.g., `v1.0.0`)
- Release notes generated from commits
- Links to closed issues and merged PRs

**Sources:** [.releaserc.json:13]()

#### 6. Git Plugin

Commits the version changes back to the repository:

```json
{
  "assets": ["CHANGELOG.md", "package.json"],
  "message": "chore(release): ${nextRelease.version} [skip ci]\n\n${nextRelease.notes}"
}
```

The commit message includes `[skip ci]` to prevent triggering another release workflow.

**Sources:** [.releaserc.json:14-20]()

## Version Determination Logic

The following table shows how commit types map to semantic version bumps:

| Commit Type | Example | Version Bump |
|-------------|---------|--------------|
| `feat:` | `feat: add new tool visualization` | **Minor** (0.x.0) |
| `fix:` | `fix: resolve localStorage race condition` | **Patch** (0.0.x) |
| `BREAKING CHANGE:` in footer | `feat: redesign API\n\nBREAKING CHANGE: ...` | **Major** (x.0.0) |
| `feat!:` | `feat!: remove deprecated prop` | **Major** (x.0.0) |
| `chore:`, `docs:`, `style:`, etc. | `chore: update dependencies` | **No release** |

**Sources:** [.releaserc.json:3-4](), [.github/workflows/release.yml]()

## Release Artifacts

Each successful release produces the following artifacts:

### npm Package

- **Registry:** `https://registry.npmjs.org`
- **Package Name:** `@pydantic/ai-chat-ui`
- **Contents:** Built JavaScript/CSS files from `dist/` directory
- **Access:** Public package, installable via `npm install @pydantic/ai-chat-ui`

The package is consumed by applications that want to embed the chat UI.

### GitHub Release

- **Location:** GitHub repository releases page
- **Contents:**
  - Release tag (e.g., `v1.0.0`)
  - Release notes with categorized commit messages
  - Links to commits, issues, and PRs
  - Automatic source code archives (zip/tar.gz)

### Updated Repository Files

The following files are automatically updated and committed:

| File | Update |
|------|--------|
| `package.json` | `version` field updated to new version |
| `CHANGELOG.md` | New release section added with notes |

The commit is tagged with the release version and pushed to `main`.

**Sources:** [.releaserc.json:16-17](), [CHANGELOG.md:1-5]()

## Example Release Flow

Here's a concrete example of how a release is created:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Repo as Git Repository
    participant GHA as GitHub Actions
    participant SR as semantic-release
    participant NPM as npm Registry
    participant GH as GitHub Releases
    
    Dev->>Repo: git push origin main<br/>(includes "feat: add reasoning display")
    Repo->>GHA: Trigger release workflow
    GHA->>GHA: Checkout, setup, install, build
    GHA->>GHA: npm audit signatures
    GHA->>SR: npx semantic-release
    
    SR->>SR: Analyze commits<br/>(found "feat:" → minor bump)
    SR->>SR: Current: 1.0.0 → Next: 1.1.0
    SR->>SR: Generate release notes
    
    SR->>Repo: Update CHANGELOG.md
    SR->>Repo: Update package.json version
    
    SR->>NPM: Publish @pydantic/ai-chat-ui@1.1.0
    NPM-->>SR: Published successfully
    
    SR->>GH: Create release v1.1.0
    GH-->>SR: Release created
    
    SR->>Repo: Commit chore(release): 1.1.0 [skip ci]
    SR->>Repo: Push to main
    
    Note over GHA,SR: Release complete
```

**Sources:** [.github/workflows/release.yml](), [.releaserc.json]()

## Integration with Development Workflow

The release automation integrates with the development workflow enforced by git hooks:

1. **Pre-commit hooks** (via Lefthook) ensure code quality - see [Git Hooks & Commit Standards](#6.2)
2. **Commitlint** enforces Conventional Commits format required by semantic-release
3. **Release workflow** analyzes commits and publishes automatically
4. **CI/CD pipeline** builds and tests before releasing - see [CI/CD Pipeline](#7.2)

This ensures that only properly formatted commits that pass quality checks can trigger releases.

## Skipping Releases

Not all commits trigger releases. The following scenarios prevent a release:

- Commits with types like `chore:`, `docs:`, `style:`, `refactor:`, `test:`, `ci:` do not trigger releases
- Commits pushed with `[skip ci]` or `[ci skip]` in the message skip the workflow entirely
- The automated release commit itself includes `[skip ci]` to prevent infinite loops

**Sources:** [.releaserc.json:15-19]()

## Security Considerations

The release workflow includes security measures:

1. **Signature Verification:** `npm audit signatures` verifies the integrity of all dependencies before publishing
2. **Provenance:** npm publishes with provenance attestations (`id-token: write` permission)
3. **Frozen Lockfile:** Uses `--frozen-lockfile` to prevent unexpected dependency changes
4. **GitHub Token:** Release uses `GITHUB_TOKEN` secret with scoped permissions

**Sources:** [.github/workflows/release.yml:39-40](), [.github/workflows/release.yml:7-11]()

## Troubleshooting

### Release Not Triggered

If a push to `main` doesn't trigger a release:

- Verify commits follow Conventional Commits format (enforced by commitlint)
- Check that commits include release-triggering types (`feat:`, `fix:`, `BREAKING CHANGE:`)
- Ensure the commit doesn't include `[skip ci]`

### Failed Release

If the release workflow fails:

- Check the "Verify npm signatures" step - dependency issues will cause failure
- Verify the build step completes successfully
- Check that `GITHUB_TOKEN` has sufficient permissions
- Review semantic-release logs for detailed error messages

**Sources:** [.github/workflows/release.yml](), [.releaserc.json]()