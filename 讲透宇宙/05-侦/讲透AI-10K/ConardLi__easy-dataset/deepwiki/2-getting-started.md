<!-- source: DeepWiki mcp.deepwiki.com · repo ConardLi/easy-dataset · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.gitattributes](.gitattributes)
- [.npmrc](.npmrc)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README.tr.md](README.tr.md)
- [README.zh-CN.md](README.zh-CN.md)
- [app/api/llm/ollama/models/route.js](app/api/llm/ollama/models/route.js)
- [components/I18nProvider.js](components/I18nProvider.js)
- [components/home/CreateProjectDialog.js](components/home/CreateProjectDialog.js)
- [components/home/HeroSection.js](components/home/HeroSection.js)
- [components/home/ParticleBackground.js](components/home/ParticleBackground.js)
- [components/home/ProjectList.js](components/home/ProjectList.js)
- [components/home/StatsCard.js](components/home/StatsCard.js)
- [components/text-split/ChunkDeleteDialog.js](components/text-split/ChunkDeleteDialog.js)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [lib/llm/core/providers/minimax.js](lib/llm/core/providers/minimax.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [prisma/schema.prisma](prisma/schema.prisma)
- [prisma/sql.json](prisma/sql.json)
- [public/imgs/arc3.png](public/imgs/arc3.png)
- [public/imgs/bg.png](public/imgs/bg.png)
- [styles/home.js](styles/home.js)

</details>



This page guides users through installation and initial setup of Easy Dataset. The application runs on port 1717 and supports three deployment modes: desktop application, NPM installation, and Docker containers.

## Prerequisites

Before installation, ensure the following requirements are met:

| Requirement | Minimum Version | Purpose |
|-------------|----------------|---------|
| Node.js | 18.x | Runtime environment for Next.js [package.json:41]() |
| npm/pnpm | Latest (pnpm 9 recommended) | Package manager for dependencies [Dockerfile:3]() |
| SQLite | 3.x | Embedded database [prisma/schema.prisma:7]() |
| Docker | 20.x | For containerized deployment (optional) |

## Deployment Options

Easy Dataset supports three deployment modes, each serving different use cases:

**Deployment Mode Comparison**

```mermaid
graph TB
    subgraph "Desktop_Application"
        ELECTRON_MAIN["electron/main.js"]
        ELECTRON_BUILDER["electron-builder"]
        AUTO_UPDATER["electron-updater"]
    end
    
    subgraph "NPM_Development"
        NPM_DEV["npm run dev"]
        PRISMA_PUSH["prisma db push"]
        NEXT_DEV_SERVER["next dev -p 1717"]
    end
    
    subgraph "Docker_Production"
        DOCKERFILE["Dockerfile"]
        DOCKER_COMPOSE["docker-compose.yml"]
        DOCKER_ENTRYPOINT["docker-entrypoint.sh"]
    end
    
    subgraph "Shared_Components"
        NEXT_JS_APP["Next.js 14 App"]
        SQLITE_DB["prisma/template.sqlite"]
        LOCAL_DB_DIR["./local-db"]
    end
    
    ELECTRON_MAIN --> NEXT_JS_APP
    NPM_DEV --> PRISMA_PUSH
    PRISMA_PUSH --> NEXT_DEV_SERVER
    NEXT_DEV_SERVER --> NEXT_JS_APP
    DOCKER_COMPOSE --> DOCKERFILE
    DOCKERFILE --> DOCKER_ENTRYPOINT
    DOCKER_ENTRYPOINT --> NEXT_JS_APP
    
    NEXT_JS_APP --> SQLITE_DB
    NEXT_JS_APP --> LOCAL_DB_DIR
```

Sources: [package.json:15-27](), [package.json:115-115](), [Dockerfile:1-86](), [docker-compose.yml:1-11](), [prisma/schema.prisma:7-9]()

### Option 1: Desktop Application

Pre-built desktop applications are available for all major platforms. These provide a native experience with auto-updater functionality.

**Platform Support Matrix**

| Platform | Architecture | Package Format | Executable |
|----------|-------------|----------------|------------|
| Windows | x64 | NSIS Installer | `Setup.exe` |
| macOS | Intel x64 | DMG | `Easy Dataset.dmg` |
| macOS | Apple Silicon (M) | DMG | `Easy Dataset.dmg` |
| Linux | x64 | AppImage | `Easy Dataset.AppImage` |

**Electron Build Configuration**

The desktop application is packaged using `electron-builder` with the following key settings:

- **Main process entry**: `electron/main.js` [package.json:115]()
- **Auto-update functionality**: `electron-updater@^6.3.9` [package.json:67]()
- **ASAR packaging**: Enabled with specific libraries like `sharp` unpacked for performance [package.json:145-149]()
- **Product name**: "Easy Dataset" [package.json:119]()

Sources: [README.md:96-140](), [package.json:115-184]()

### Option 2: NPM Installation

For development or custom deployments, install from source using npm or pnpm.

**Installation Commands**

```bash
# Clone repository
git clone https://github.com/ConardLi/easy-dataset.git
cd easy-dataset

# Install dependencies (using npm)
npm install

# Build for production
npm run build

# Start production server
npm run start
```

**NPM Script Details**

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `prisma db push && next dev -p 1717` | Development with hot reload [package.json:15]() |
| `build` | `prisma db push && next build` | Production build and schema sync [package.json:16]() |
| `start` | `next start -p 1717` | Start production server [package.json:17]() |
| `db:push` | `prisma db push` | Sync schema to SQLite [package.json:13]() |
| `db:studio` | `prisma studio` | Open Prisma Studio GUI [package.json:12]() |

**Build Process Flow**

```mermaid
graph TD
    NPM_INSTALL["npm install"]
    PRISMA_SCHEMA["prisma/schema.prisma"]
    PRISMA_PUSH["prisma db push"]
    GENERATE_CLIENT["@prisma/client generation"]
    NEXT_BUILD["next build"]
    DOT_NEXT[".next/ output directory"]
    
    NPM_INSTALL --> PRISMA_SCHEMA
    PRISMA_SCHEMA --> PRISMA_PUSH
    PRISMA_PUSH --> GENERATE_CLIENT
    GENERATE_CLIENT --> NEXT_BUILD
    NEXT_BUILD --> DOT_NEXT
```

The `prisma db push` command applies the schema from `prisma/schema.prisma` to create the SQLite database as specified in the environment [prisma/schema.prisma:1-9]().

Sources: [package.json:11-30](), [README.md:142-165](), [prisma/schema.prisma:1-9]()

### Option 3: Docker Deployment

Docker deployment uses pre-built images or custom builds from the project's `Dockerfile`.

**Using Pre-built Image**

The quickest deployment method using `docker-compose.yml` [docker-compose.yml:1-11]():

```bash
docker-compose up -d
```

**Dockerfile Multi-Stage Build**

```mermaid
graph TD
    BASE_STAGE["Stage 1: pnpm-base"]
    BUILDER_STAGE["Stage 2: builder"]
    RUNNER_STAGE["Stage 3: runner"]
    
    NODE_ALPINE["FROM node:20-alpine"]
    INSTALL_PNPM["RUN npm install -g pnpm@9"]
    
    PNPM_INSTALL["RUN pnpm install"]
    PNPM_BUILD["RUN pnpm build"]
    PRUNE_DEPS["RUN pnpm prune --prod"]
    
    ENTRYPOINT_SCRIPT["ENTRYPOINT docker-entrypoint.sh"]
    CMD_START["CMD pnpm start"]
    
    BASE_STAGE --> NODE_ALPINE
    NODE_ALPINE --> INSTALL_PNPM
    
    BUILDER_STAGE --> PNPM_INSTALL
    PNPM_INSTALL --> PNPM_BUILD
    PNPM_BUILD --> PRUNE_DEPS
    
    RUNNER_STAGE --> ENTRYPOINT_SCRIPT
    ENTRYPOINT_SCRIPT --> CMD_START
```

The `Dockerfile` [Dockerfile:1-86]() implements three stages:
1. **pnpm-base**: Base image with pnpm 9 [Dockerfile:2-3]().
2. **builder**: Installs build dependencies (Python, g++, cairo-dev) and builds the Next.js app for specific `TARGETPLATFORM` [Dockerfile:6-45]().
3. **runner**: Minimal production runtime using `docker-entrypoint.sh` for initialization [Dockerfile:48-86]().

**Volume Mount Best Practices**

| Volume Mount | Purpose |
|--------------|---------|
| `./local-db:/app/local-db` | File uploads and exports [docker-compose.yml:8]() |
| `./prisma:/app/prisma` | SQLite database persistence [docker-compose.yml:9]() |

Sources: [docker-compose.yml:1-11](), [Dockerfile:1-86](), [README.md:167-235]()

## Initial Configuration

### Database Schema

The application uses Prisma ORM with SQLite [prisma/schema.prisma:7-8](). The schema defines core data models for the LLM dataset creation pipeline.

**Core Database Tables**

| Table | Primary Key | Purpose |
|-------|-------------|---------|
| `Projects` | `id` (nanoid) | Project metadata and global prompts [prisma/schema.prisma:11-39]() |
| `UploadFiles` | `id` (nanoid) | Tracking for uploaded documents [prisma/schema.prisma:41-53]() |
| `Chunks` | `id` (nanoid) | Text segments extracted from files [prisma/schema.prisma:55-71]() |
| `Questions` | `id` (nanoid) | Generated questions from chunks [prisma/schema.prisma:86-107]() |
| `Datasets` | `id` (nanoid) | Final QA pairs for fine-tuning [prisma/schema.prisma:109-134]() |
| `Task` | `id` (nanoid) | Background task tracking [prisma/schema.prisma:201-215]() |

**Database Migration History**

Schema updates are tracked in `prisma/sql.json`, documenting additions like `GaPairs`, `CustomPrompts`, and evaluation tables across versions [prisma/sql.json:1-80]().

Sources: [prisma/schema.prisma:11-215](), [prisma/sql.json:1-80]()

### First Project Creation

After launching the application at `http://localhost:1717`:

1. **Create Project**: Use the UI to define a new project. This creates a record in the `Projects` table [prisma/schema.prisma:11]().
2. **Configure Models**: Navigate to settings to add `LlmProviders` and `ModelConfig` [prisma/schema.prisma:162-199]().
3. **Upload Documents**: Upload files which are recorded in `UploadFiles` [prisma/schema.prisma:41]() and processed into `Chunks` [prisma/schema.prisma:55]().

**Basic Usage Workflow**

```mermaid
graph TD
    START["Launch App"] --> PROJECT["Create Project"]
    PROJECT --> CONFIG["Add LLM API Keys"]
    CONFIG --> UPLOAD["Upload Document (PDF/MD/DOCX)"]
    UPLOAD --> SPLIT["Intelligent Text Splitting"]
    SPLIT --> GEN["Question Generation"]
    GEN --> DATASET["Create Dataset"]
    DATASET --> EXPORT["Export (Alpaca/ShareGPT)"]
```

Sources: [README.md:27-89](), [prisma/schema.prisma:11-215](), [components/home/ProjectList.js:65-75]()

---

