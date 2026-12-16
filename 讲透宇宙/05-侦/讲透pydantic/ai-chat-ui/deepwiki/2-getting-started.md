<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/ai-chat-ui · page 2 Getting Started · fetched 2026-11-25 -->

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

