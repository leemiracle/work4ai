<!-- source: DeepWiki mcp.deepwiki.com · repo xiamuceer-j/MuMuAINovel · page 9 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/.env.example
- frontend/package.json
- frontend/src/components/AppFooter.tsx
- frontend/src/components/ChangelogModal.tsx
- frontend/src/config/version.ts
- frontend/src/services/changelogService.ts
- frontend/src/services/versionService.ts
- frontend/vite.config.ts

</details>



This page provides essential information for developers who want to contribute to, extend, or customize MuMuAINovel. It covers the development environment setup, codebase organization, and common development workflows.

For detailed information on specific development topics:
- Project file and directory organization: see [Project Structure](#9.1)
- Setting up local environment and testing: see [Development Workflow](#9.2)
- Extending AI provider support: see [Adding New AI Providers](#9.3)
- Modifying prompt templates: see [Creating Custom Prompts](#9.4)

## Prerequisites

MuMuAINovel requires the following tools for local development:

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.11+ | Backend runtime [README.md:6-6]() |
| Node.js | 18+ | Frontend build tooling |
| PostgreSQL | 15+ | Production-grade database [README.md:75-75]() |
| Docker | Latest | Containerized deployment and testing [README.md:173-173]() |

Additional requirements:
- At least one AI provider API key (OpenAI, Gemini, or Claude) [README.md:174-174]()
- Basic understanding of FastAPI (Python) and React (TypeScript)

Sources: [README.md:6-9](), [README.md:134-162](), [README.md:173-174]()

## Development Architecture Overview

### Local Development Server Configuration

The diagram below shows how the development servers interact during local development, bridging the user interface to the backend logic.

```mermaid
graph TB
    subgraph "Development_Host"
        subgraph "Frontend_Dev_Server_Vite"
            FrontDev["npm run dev<br/>Port 5173"]
            ViteProxy["Vite Proxy Config<br/>vite.config.ts"]
        end
        
        subgraph "Backend_Dev_Server_Uvicorn"
            BackDev["uvicorn app.main:app<br/>Port 8000"]
            MainApp["FastAPI Instance<br/>app.main:app"]
            APIRoutes["API Routers<br/>/api/*"]
        end
        
        subgraph "Infrastructure"
            Postgres["PostgreSQL DB<br/>mumuai_novel"]
            EnvFile[".env file<br/>API_KEY_PRESETS"]
            LogsDir["logs/app.log<br/>LOG_FILE_PATH"]
        end
        
        Browser["User Browser<br/>localhost:5173"]
    end
    
    Browser -->|"HTTP Requests"| FrontDev
    FrontDev -->|"API Proxy"| ViteProxy
    ViteProxy -->|"Forward to Port 8000"| BackDev
    
    BackDev --> MainApp
    MainApp --> APIRoutes
    MainApp --> Postgres
    
    BackDev -.->|"Reads"| EnvFile
    BackDev -->|"Writes"| LogsDir
```

**Key Points:**
- **Frontend:** Uses Vite for fast development and HMR [frontend/package.json:7-7]().
- **Backend:** Uses FastAPI with Uvicorn. The `.env` file contains critical configurations like `DATABASE_URL` and `OPENAI_API_KEY` [backend/.env.example:28-62]().
- **Proxy:** `vite.config.ts` handles proxying `/api` and `/generated-assets` to the backend to avoid CORS issues during development [frontend/vite.config.ts:42-53]().
- **Database:** Defaults to PostgreSQL for production parity [backend/.env.example:22-25](), though SQLite is supported for simple tests [backend/.env.example:34-34]().

Sources: [frontend/package.json:7-7](), [frontend/vite.config.ts:42-53](), [backend/.env.example:22-63]()

### Development Entry Points

This diagram maps system concepts to specific code entities within the repository.

```mermaid
graph LR
    subgraph "Backend_Code_Entities"
        MainPy["app/main.py<br/>FastAPI() app"]
        ConfigPy["app/core/config.py<br/>Settings"]
        DBPy["app/db/session.py<br/>get_db"]
    end
    
    subgraph "Frontend_Code_Entities"
        PackageJson["package.json<br/>Scripts"]
        MainTSX["src/main.tsx<br/>React DOM"]
        AppTSX["src/App.tsx<br/>Routes"]
        VersionTS["src/config/version.ts<br/>VERSION_INFO"]
    end
    
    MainPy -->|"Imports"| ConfigPy
    MainPy -->|"Depends"| DBPy
    
    PackageJson -->|"Entry"| MainTSX
    MainTSX -->|"Renders"| AppTSX
    AppTSX -->|"Displays"| VersionTS
```

Sources: [frontend/package.json:6-11](), [frontend/src/config/version.ts:8-29](), [frontend/vite.config.ts:1-20]()

## Quick Start for Development

### Backend Setup

1. **Clone repository and navigate to backend:**
```bash
git clone https://github.com/xiamuceer-j/MuMuAINovel.git
cd MuMuAINovel/backend
```

2. **Configure environment:**
```bash
cp .env.example .env
# Edit .env file with your API keys and database credentials
```

3. **Database Initialization:**
Ensure PostgreSQL is running and execute the initialization script to set up the `mumuai_novel` database [README.md:202-202]().
```bash
# Script location: backend/scripts/init_postgres.sql
```

4. **Start development server (Docker recommended):**
```bash
docker-compose up -d
```

Sources: [README.md:176-197](), [backend/.env.example:1-5]()

### Frontend Setup

1. **Navigate to frontend directory:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

3. **Start development server:**
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`, proxying requests to the backend at `http://localhost:8000` via the Vite proxy configuration [frontend/vite.config.ts:42-53]().

Sources: [frontend/package.json:7-7](), [frontend/vite.config.ts:42-53]()

## Core Technology Stack

### Backend Dependencies
The backend is built on **FastAPI** [README.md:7-7](). It uses **SQLAlchemy** for ORM and **Pydantic** for data validation. AI integrations are handled via the `AIService` abstraction layer which supports OpenAI, Gemini, and Claude [backend/.env.example:61-69]().

### Frontend Dependencies
The frontend is a **React** application [README.md:8-8]() using **TypeScript** [frontend/package.json:41-41]().

| Category | Library | Usage |
|----------|---------|-------|
| UI Components | `antd` | Main component library [frontend/package.json:20-20]() |
| State Management | `zustand` | Global application state [frontend/package.json:29-29]() |
| Routing | `react-router-dom` | Navigation and URL management [frontend/package.json:28-28]() |
| HTTP Client | `axios` | Backend API communication [frontend/package.json:21-21]() |
| Visualization | `@xyflow/react` | Relationship and logic graphs [frontend/package.json:19-19]() |

Sources: [frontend/package.json:12-45](), [README.md:5-9]()

## Versioning and Updates

The project follows semantic versioning [frontend/src/config/version.ts:3-5]().
- **Version Source:** The version is defined in `package.json` [frontend/package.json:4-4]() and injected into the app during build via Vite's `define` constant [frontend/vite.config.ts:15-16]().
- **Update Checks:** The `checkLatestVersion` function in `versionService.ts` checks against GitHub releases using the shields.io API [frontend/src/services/versionService.ts:32-40]().
- **Changelog:** The `ChangelogModal` displays updates by fetching and parsing GitHub commits via the `fetchChangelog` service [frontend/src/services/changelogService.ts:202-205]().

Sources: [frontend/src/config/version.ts:8-29](), [frontend/src/services/versionService.ts:32-40](), [frontend/src/services/changelogService.ts:153-174](), [frontend/src/components/ChangelogModal.tsx:53-79]()

## Next Steps

For more detailed information on development topics:

- **Understanding the codebase structure:** See [Project Structure](#9.1) for detailed directory layout and file responsibilities.
- **Setting up your local environment:** See [Development Workflow](#9.2) for step-by-step setup and testing procedures.
- **Extending AI capabilities:** See [Adding New AI Providers](#9.3) for integrating new LLM services.
- **Customizing content generation:** See [Creating Custom Prompts](#9.4) for modifying prompt templates.

Sources: [README.md:13-13]()

---

