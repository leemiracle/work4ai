# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.gitattributes](.gitattributes)
- [.npmrc](.npmrc)
- [.windsurfrules](.windsurfrules)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README.tr.md](README.tr.md)
- [README.zh-CN.md](README.zh-CN.md)
- [app/projects/[projectId]/datasets/page.js](app/projects/[projectId]/datasets/page.js)
- [app/projects/[projectId]/text-split/page.js](app/projects/[projectId]/text-split/page.js)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [lib/llm/core/providers/minimax.js](lib/llm/core/providers/minimax.js)
- [locales/en/translation.json](locales/en/translation.json)
- [locales/zh-CN/translation.json](locales/zh-CN/translation.json)
- [public/imgs/arc3.png](public/imgs/arc3.png)

</details>



This document provides a high-level introduction to **Easy Dataset**, explaining its purpose as an LLM fine-tuning dataset creation platform, its system architecture, core capabilities, and how its components interact. 

For detailed information about specific subsystems:
- Initial setup and installation procedures, see [Getting Started](#2)
- Detailed architecture discussions, see [Architecture](#3)
- Step-by-step workflow guides, see [Core Workflows](#4)
- API endpoint documentation, see [API Reference](#7)

---

## What is Easy Dataset?

Easy Dataset is a comprehensive application for creating high-quality fine-tuning datasets for Large Language Models. It transforms unstructured documents (PDF, DOCX, Markdown, TXT, EPUB) into structured question-answer pairs suitable for LLM training [README.md:27-31](), [README.md:41-43]().

**Core Value Proposition:**
- **Automated Processing**: Automates the labor-intensive process of parsing documents, splitting text intelligently, and generating questions/answers [README.md:39-46]().
- **Flexible LLM Integration**: Supports multiple LLM providers including OpenAI, MiniMax, Ollama (local), Zhipu AI, Alibaba Bailian, and OpenRouter [README.md:77-81]().
- **Human-in-the-Loop**: Provides human refinement at every stage, including a sophisticated evaluation system for model performance assessment [README.md:35-37]().
- **Training Ready**: Exports in formats compatible with popular training frameworks such as Alpaca, ShareGPT, and Llama Factory [README.md:70-76]().

**Version:** 1.7.3  
**License:** AGPL-3.0  
**Repository:** https://github.com/ConardLi/easy-dataset

Sources: [README.md:17-48](), [README.zh-CN.md:17-48]()

---

## System Architecture

Easy Dataset employs a **monolithic Next.js application** architecture that can be deployed in three distinct modes while maintaining a single codebase:

### High-Level Architecture
Title: System Component Interaction
```mermaid
graph TB
    subgraph "Deployment Modes"
        WebDev["Web Development<br/>(npm run dev)<br/>Port 1717"]
        WebProd["Web Production<br/>(Docker)<br/>ghcr.io/conardli/easy-dataset"]
        Desktop["Desktop App<br/>(Electron)<br/>electron/main.js"]
    end
    
    subgraph "Application Core"
        NextApp["Next.js 14 App Router<br/>app/ directory"]
        APIRoutes["API Routes<br/>app/api/*/route.js"]
        Pages["Page Components<br/>app/[projectId]/*"]
    end
    
    subgraph "Backend Services"
        PrismaClient["@prisma/client<br/>lib/db/*.js"]
        LLMClient["LLM Integration<br/>lib/llm/client.js"]
        FileService["File Operations<br/>lib/file/*"]
        LangChain["Langchain<br/>Text Splitters"]
    end
    
    subgraph "Data Layer"
        SQLite["SQLite Database<br/>local-db/sqlite.db"]
        FileSystem["File Storage<br/>./local-db/"]
    end
    
    WebDev --> NextApp
    WebProd --> NextApp
    Desktop --> NextApp
    
    NextApp --> APIRoutes
    NextApp --> Pages
    
    APIRoutes --> PrismaClient
    APIRoutes --> LLMClient
    APIRoutes --> FileService
    APIRoutes --> LangChain
    
    PrismaClient --> SQLite
    FileService --> FileSystem
    
    Pages -.client-side calls.-> APIRoutes
```

**Key Architectural Characteristics:**

| Aspect | Implementation |
|--------|----------------|
| **Frontend Framework** | Next.js 14 with App Router and React [ARCHITECTURE.md:9]() |
| **State Management** | Jotai for client-side state atoms [app/projects/[projectId]/text-split/page.js:32-33]() |
| **UI Components** | Material-UI (MUI) [ARCHITECTURE.md:10]() |
| **API Layer** | Next.js API Routes (RESTful pattern) [ARCHITECTURE.md:102-107]() |
| **Database ORM** | Prisma Client with SQLite [Dockerfile:34-42](), [ARCHITECTURE.md:11]() |
| **Desktop Wrapper** | Electron [README.md:88](), [Dockerfile:69]() |
| **Internationalization** | i18next + react-i18next [ARCHITECTURE.md:166]() |

Sources: [ARCHITECTURE.md:7-13](), [Dockerfile:1-86](), [app/projects/[projectId]/text-split/page.js:32-33]()

---

## Deployment Architecture

Title: Deployment Strategy and Code Entry Points
```mermaid
graph LR
    subgraph "Development"
        Dev["Developer Workstation"]
        DevServer["npm run start<br/>Port 1717"]
        DevDB[("./local-db/sqlite.db")]
    end
    
    subgraph "Production: Docker"
        DockerImage["ghcr.io/conardli/easy-dataset<br/>docker-compose.yml"]
        Container["Next.js Production<br/>pnpm start"]
        Volume1["./local-db:/app/local-db"]
        Volume2["./prisma:/app/prisma"]
    end
    
    subgraph "Production: Desktop"
        ElectronMain["electron/main.js"]
        EmbeddedNext["Embedded Next.js Server"]
        DesktopDB[("UserData/local-db/")]
    end
    
    Dev --> DevServer
    DevServer --> DevDB
    
    DockerImage --> Container
    Container --> Volume1
    Container --> Volume2
    
    ElectronMain --> EmbeddedNext
    EmbeddedNext --> DesktopDB
```

**Deployment Modes:**

1. **NPM/PNPM Development** - Local development server with hot reload via `npm run dev` or production build via `npm run build && npm run start` [README.zh-CN.md:159-163]().
2. **Docker Container** - Production deployment using the official Docker image `ghcr.io/conardli/easy-dataset` with volume mounts for database persistence [docker-compose.yml:1-10]().
3. **Electron Desktop** - Standalone desktop application for Windows, macOS, and Linux [README.md:98-138]().

Sources: [README.zh-CN.md:142-235](), [docker-compose.yml:1-10](), [Dockerfile:48-86]()

---

## Core Data Pipeline

Easy Dataset implements a **multi-stage linear pipeline** with iterative refinement capabilities at each stage:

Title: Pipeline Stage to API Route Mapping
```mermaid
flowchart TD
    Upload["Stage 1: File Upload<br/>API: /api/projects/[id]/files<br/>Formats: PDF, DOCX, MD, TXT, EPUB"]
    
    Split["Stage 2: Text Splitting<br/>API: /api/projects/[id]/text-split<br/>Strategies: Markdown, Recursive, Code-aware"]
    
    Domain["Stage 3: Domain Organization<br/>API: /api/projects/[id]/tags<br/>AI-generated taxonomy"]
    
    Questions["Stage 4: Question Generation<br/>API: /api/projects/[id]/questions<br/>Template-based + GA expansion"]
    
    Answers["Stage 5: Answer Generation<br/>API: /api/projects/[id]/datasets<br/>Single/Multi-turn + COT"]
    
    Eval["Stage 6: Evaluation<br/>API: /api/projects/[id]/eval-tasks<br/>Judge Model scoring"]
    
    Export["Stage 7: Export<br/>API: /api/projects/[id]/export<br/>Formats: Alpaca, ShareGPT, Llama Factory"]
    
    Upload --> Split
    Split --> Domain
    Domain --> Questions
    Questions --> Answers
    Answers --> Eval
    Eval --> Export
    
    Split -.refine.-> Split
    Questions -.refine.-> Questions
    Answers -.refine.-> Answers
```

**Workflow Stages:**
- **Text Splitting**: Supports multiple strategies like `splitTypeMarkdown`, `splitTypeRecursive`, and `splitTypeCode` [locales/zh-CN/translation.json:51-63]().
- **Question Generation**: Can generate questions based on a target length (e.g., one question per 500 characters) [locales/zh-CN/translation.json:75-77]().
- **Domain Tree**: Builds a taxonomy of the document's content for better organization [locales/zh-CN/translation.json:23]().
- **Dataset Creation**: Generates single-turn or multi-turn (ShareGPT) datasets with optional Chain of Thought (COT) [locales/zh-CN/translation.json:132-136]().

Sources: [README.md:39-76](), [locales/zh-CN/translation.json:47-100](), [ARCHITECTURE.md:109-136]()

---

## Key Features

### Evaluation System (New in 1.7.0)
The platform includes a full evaluation suite for vertical domain model assessment [README.md:35-37]().
- **Automated Model Evaluation**: Uses a "Judge Model" to score model answers based on custom rules [README.md:58]().
- **Human Blind Test (Arena)**: Double-blind comparison of two models' answers [README.md:59]().
- **Diverse Question Types**: Generates test sets with True/False, Single-choice, Multiple-choice, and Short-answer questions [locales/zh-CN/translation.json:101-107]().

### Multi-Modal Support
Introduced comprehensive image-based dataset capabilities [README.md:52]().
- **Image QA Datasets**: Generates visual QA data from images imported via directory, PDF, or ZIP [README.md:52]().
- **Vision Model Integration**: Supports Gemini, Claude, and others for PDF parsing and image-based tasks [README.md:81]().

### Custom Prompts
Project-level customization of all prompt templates allows for fine-tuned data generation [README.md:64]().
- **Supported Prompts**: Global, Question Generation, Answer Generation, Domain Tree Building, and Data Cleaning [locales/zh-CN/translation.json:17-30]().

### Resource Monitoring Dashboard
Tracks operational costs and API performance [README.md:67]().
- **Usage Statistics**: Token consumption statistics and API call tracking [README.md:67]().
- **Model Comparison**: Playground for comparing up to 3 models side-by-side [README.md:68]().

Sources: [README.md:35-88](), [locales/zh-CN/translation.json:16-108](), [app/projects/[projectId]/datasets/page.js:17-19]()

---

## Project Structure

The codebase follows Next.js 14 App Router conventions:

- **`app/`**: Next.js App Router pages and API routes [ARCHITECTURE.md:18-23]().
- **`app/api/`**: Backend RESTful endpoints [ARCHITECTURE.md:19-20]().
- **`app/projects/[projectId]/`**: Project-specific views for text-split, questions, and datasets [ARCHITECTURE.md:95-100]().
- **`components/`**: Reusable React components [ARCHITECTURE.md:24-31]().
- **`lib/`**: Core utilities and database logic (`lib/db/`) [ARCHITECTURE.md:31-38]().
- **`locales/`**: Internationalization resources [ARCHITECTURE.md:174-180]().
- **`local-db/`**: Default location for SQLite database and uploaded files [ARCHITECTURE.md:40]().

Sources: [ARCHITECTURE.md:14-41](), [README.zh-CN.md:185-187]()

---

# Page: Getting Started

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.gitattributes](.gitattributes)
- [.npmrc](.npmrc)
- [.windsurfrules](.windsurfrules)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README.tr.md](README.tr.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [lib/llm/core/providers/minimax.js](lib/llm/core/providers/minimax.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [prisma/schema.prisma](prisma/schema.prisma)
- [prisma/sql.json](prisma/sql.json)
- [public/imgs/arc3.png](public/imgs/arc3.png)

</details>



This document provides a comprehensive overview of Easy Dataset's system architecture, covering the overall system design, component relationships, and key architectural patterns. Easy Dataset is a Next.js-based application for creating LLM fine-tuning datasets, with both web and desktop deployment options.

For specific implementation details about individual components, see [Technology Stack](#3.1), [Database Schema](#3.2), [Frontend Architecture](#3.3), [Backend API Architecture](#3.4), [LLM Integration System](#3.5), and [Desktop Application (Electron)](#3.6).

## System Overview

Easy Dataset follows a layered architecture pattern built on Next.js 14 with App Router, providing both web and desktop deployment. The application is organized into clear layers: presentation (React components), API routes (Next.js handlers), business logic (service layer), and data persistence (Prisma + SQLite).

### High-Level System Architecture

**System Component Diagram**

```mermaid
graph TB
    subgraph "Presentation Layer"
        HomePage["app/page.js<br/>Project dashboard"]
        ProjectLayout["app/projects/[projectId]/layout.js<br/>Project context wrapper"]
        Navbar["components/Navbar.js<br/>Navigation component"]
        DatasetSquare["app/page.js<br/>Dataset repository"]
    end
    
    subgraph "API Layer (Next.js Routes)"
        ProjectsRoute["app/api/projects/route.js<br/>Project management"]
        ChunksRoute["app/api/texts/route.js<br/>Text chunk operations"]
        QuestionsRoute["app/api/questions/route.js<br/>Question generation"]
        DatasetsRoute["app/api/datasets/route.js<br/>Dataset management"]
    end
    
    subgraph "Business Logic Layer"
        DBProjects["lib/db/projects.js<br/>Project CRUD"]
        DBChunks["lib/db/texts.js<br/>Chunk operations"]
        DBDatasets["lib/db/datasets.js<br/>Dataset operations"]
    end
    
    subgraph "Data Access Layer"
        PrismaClient["@prisma/client<br/>Generated ORM client"]
        PrismaSchema["prisma/schema.prisma<br/>Database schema definition"]
    end
    
    subgraph "Storage Layer"
        SQLiteDB[("local-db/template.sqlite<br/>SQLite database")]
        FileSystem[("local-db/<br/>Uploaded files & exports")]
    end
    
    subgraph "External Services"
        OpenAI["@ai-sdk/openai<br/>GPT models"]
        Ollama["ollama-ai-provider<br/>Local models"]
        ZhiPu["zhipu-ai-provider<br/>ChatGLM models"]
        HuggingFace["@huggingface/hub<br/>Dataset publishing"]
    end
    
    HomePage --> ProjectsRoute
    ProjectLayout --> ProjectsRoute
    Navbar --> ProjectLayout
    
    ProjectsRoute --> DBProjects
    ChunksRoute --> DBChunks
    DatasetsRoute --> DBDatasets
    
    DBProjects --> PrismaClient
    DBChunks --> PrismaClient
    DBDatasets --> PrismaClient
    
    QuestionsRoute --> OpenAI
    DatasetsRoute --> OpenAI
    
    PrismaClient --> PrismaSchema
    PrismaClient --> SQLiteDB
```

Sources: [app/page.js:1-24](), [ARCHITECTURE.md:14-41](), [prisma/schema.prisma:1-39](), [package.json:48-96]()

### Deployment Modes

Easy Dataset supports three primary deployment modes, all using the same Next.js codebase:

| Deployment Mode | Entry Point | Port | Data Location |
|----------------|-------------|------|---------------|
| **Development** | `npm run dev` | 1717 | `./local-db/`, `./prisma/` |
| **Production Web** | `npm start` or Docker | 1717 | Volume-mounted paths |
| **Desktop (Electron)** | `electron/main.js` | 1717 | `app.userData/` directory |

Sources: [package.json:11-29](), [Dockerfile:79-86](), [docker-compose.yml:1-10](), [package.json:115-115]()

## Core Architecture Patterns

### Next.js App Router Structure

Easy Dataset uses Next.js 14 App Router with file-system based routing. Components are organized by feature within the `app/` and `components/` directories.

**Application Directory Structure**

```mermaid
graph TD
    subgraph "app/ Routes"
        RootPage["app/page.js<br/>Home dashboard"]
        ProjectLayout["app/projects/[projectId]/layout.js<br/>Layout wrapper"]
        TextSplit["app/projects/[projectId]/text-split/page.js"]
        Questions["app/projects/[projectId]/questions/page.js"]
        Datasets["app/projects/[projectId]/datasets/page.js"]
        Settings["app/projects/[projectId]/settings/page.js"]
    end
    
    subgraph "API Routes"
        ProjectsAPI["app/api/projects/route.js"]
        TextsAPI["app/api/texts/route.js"]
        QuestionsAPI["app/api/questions/route.js"]
        DatasetsAPI["app/api/datasets/route.js"]
    end
    
    subgraph "Components"
        Navbar["components/Navbar.js"]
        HeroSection["components/home/HeroSection.js"]
        ProjectList["components/home/ProjectList.js"]
        CreateProject["components/CreateProjectDialog.js"]
    end
    
    RootPage --> Navbar
    RootPage --> HeroSection
    RootPage --> ProjectList
    ProjectLayout --> Navbar
    ProjectLayout --> TextSplit
    ProjectLayout --> Questions
    ProjectLayout --> Datasets
    ProjectLayout --> Settings
    
    TextSplit --> TextsAPI
    Questions --> QuestionsAPI
    Datasets --> DatasetsAPI
```

Sources: [ARCHITECTURE.md:14-41](), [app/page.js:1-24](), [app/projects/[projectId]/layout.js:1-10]()

### Database Schema Architecture

The Prisma schema defines the core entities and their relationships, moving from raw uploaded files to structured datasets.

**Core Database Models**

```mermaid
graph TB
    subgraph "Core Entities"
        Projects["Projects<br/>(prisma/schema.prisma:11)"]
        UploadFiles["UploadFiles<br/>(prisma/schema.prisma:41)"]
        Chunks["Chunks<br/>(prisma/schema.prisma:55)"]
        Tags["Tags<br/>(prisma/schema.prisma:73)"]
        Images["Images<br/>(prisma/schema.prisma:56 in sql.json)"]
    end
    
    subgraph "Question & Dataset"
        Questions["Questions<br/>(prisma/schema.prisma:86)"]
        Datasets["Datasets<br/>(prisma/schema.prisma:109)"]
        DatasetConversations["DatasetConversations<br/>(prisma/schema.prisma:136)"]
        ImageDatasets["ImageDatasets<br/>(prisma/schema.prisma:61 in sql.json)"]
    end
    
    subgraph "Configuration & Tasks"
        ModelConfig["ModelConfig<br/>(prisma/schema.prisma:181)"]
        Task["Task<br/>(prisma/schema.prisma:201)"]
        GaPairs["GaPairs<br/>(prisma/schema.prisma:222)"]
        CustomPrompts["CustomPrompts<br/>(prisma/schema.prisma:28 in sql.json)"]
    end
    
    Projects -->|"1:N"| UploadFiles
    Projects -->|"1:N"| Chunks
    Projects -->|"1:N"| Questions
    Projects -->|"1:N"| Datasets
    Projects -->|"1:N"| ModelConfig
    Projects -->|"1:N"| Images
    
    UploadFiles -->|"1:N"| GaPairs
    Chunks -->|"1:N"| Questions
    Questions -->|"1:N"| Datasets
    GaPairs -->|"1:N"| Questions
    Images -->|"1:N"| ImageDatasets
```

Sources: [prisma/schema.prisma:11-230](), [prisma/sql.json:28-66]()

## Technology Stack Integration

### Frontend Technology Stack

The frontend leverages React 18 with Next.js 14, using Material-UI for components and Jotai for state.

| Technology | Purpose | File Pointer |
|------------|---------|--------------|
| **Next.js 14** | Framework & Routing | [package.json:80]() |
| **React 18** | UI Library | [package.json:85]() |
| **Material-UI** | Design System | [package.json:59]() |
| **Jotai** | State Management | [package.json:74]() |
| **i18next** | Internationalization | [package.json:71]() |

Sources: [package.json:48-98](), [ARCHITECTURE.md:162-183]()

### Backend Technology Stack

The backend uses Prisma with SQLite for persistence and integrates multiple LLM providers.

| Technology | Purpose | File Pointer |
|------------|---------|--------------|
| **Prisma** | ORM | [package.json:62]() |
| **SQLite** | Database | [prisma/schema.prisma:7]() |
| **Vercel AI SDK** | LLM Abstraction | [package.json:64]() |
| **LangChain** | Text Processing | [package.json:77]() |
| **Sharp** | Image Processing | [package.json:91]() |

Sources: [package.json:48-98](), [prisma/schema.prisma:1-9]()

## Request Processing Flow

### API Request Lifecycle

The system follows a consistent pattern for request processing: React component initiates fetch → API route handler → database service layer → Prisma ORM.

**Typical Request Flow Sequence**

```mermaid
sequenceDiagram
    participant UI as "React Component<br/>(app/page.js)"
    participant API as "API Route<br/>(app/api/projects/route.js)"
    participant Service as "Service Layer<br/>(lib/db/projects.js)"
    participant DB as "Prisma/SQLite<br/>(prisma/schema.prisma)"
    
    UI->>API: fetch('/api/projects')
    API->>Service: CRUD Operation
    Service->>DB: prisma.projects.findMany()
    DB-->>Service: data
    Service-->>API: result
    API-->>UI: JSON response
```

Sources: [ARCHITECTURE.md:109-137](), [app/page.js:24-46]()

## Deployment Architecture

### Docker & Multi-Platform

Easy Dataset is containerized using Docker, supporting both AMD64 and ARM64 platforms via multi-stage builds.

```mermaid
graph TD
    subgraph "Build Phase"
        PnpmBase["pnpm-base<br/>(node:20-alpine)"]
        Builder["builder<br/>(installs deps, builds next)"]
    end
    
    subgraph "Runtime Phase"
        Runner["runner<br/>(minimized image)"]
        Entrypoint["docker-entrypoint.sh<br/>(DB initialization)"]
    end
    
    PnpmBase --> Builder
    Builder --> Runner
    Runner --> Entrypoint
```

Sources: [Dockerfile:1-86](), [docker-compose.yml:1-10]()

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/tasks/list/route.js](app/api/projects/[projectId]/tasks/list/route.js)
- [app/layout.js](app/layout.js)
- [lib/file/file-process/pdf/util.js](lib/file/file-process/pdf/util.js)
- [lib/file/file-process/pdf/vision.js](lib/file/file-process/pdf/vision.js)
- [lib/services/tasks/file-processing.js](lib/services/tasks/file-processing.js)
- [next.config.js](next.config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [prisma/schema.prisma](prisma/schema.prisma)
- [prisma/sql.json](prisma/sql.json)

</details>



## Purpose and Scope

This document provides a comprehensive technical reference for all technologies, frameworks, and libraries used in the Easy Dataset codebase. It details the specific versions, their roles in the system architecture, and how they integrate with each other. For information about the database schema design, see **3.2 Database Schema**. For details about the Next.js application structure, see **3.3 Frontend Architecture**. For LLM provider integration patterns, see **3.5 LLM Integration System**.

This page serves as the authoritative reference for understanding:
- Core framework and runtime dependencies
- UI component libraries and styling systems
- Data persistence and ORM configuration
- LLM provider SDK integrations
- Desktop application packaging
- Development and build tooling

---

## Technology Stack Overview

The following diagram maps the major technology categories to their specific package implementations in the codebase:

```mermaid
graph TB
    subgraph "Frontend Framework"
        Next["next@14.2.29<br/>App Router"]
        React["react@18.2.0<br/>react-dom@18.2.0"]
    end
    
    subgraph "UI Component Layer"
        MUI["@mui/material@5.16.14<br/>@mui/lab@5.0.0-alpha.175<br/>@mui/icons-material@5.16.14"]
        Emotion["@emotion/react@11.11.3<br/>@emotion/styled@11.11.0"]
        Framer["framer-motion@12.4.10"]
        Lobehub["@lobehub/icons@1.96.0"]
    end
    
    subgraph "State Management"
        Jotai["jotai@2.12.3"]
    end
    
    subgraph "Data Persistence"
        Prisma["@prisma/client@6.6.0<br/>prisma@6.6.0"]
        SQLite["SQLite Database<br/>db.sqlite"]
    end
    
    subgraph "LLM Integration"
        VercelAI["ai@4.3.4<br/>Vercel AI SDK"]
        OpenAISDK["@ai-sdk/openai@1.3.9"]
        OllamaSDK["ollama-ai-provider@1.2.0"]
        ZhipuSDK["zhipu-ai-provider@0.1.1"]
        OpenRouterSDK["@openrouter/ai-sdk-provider@0.4.5"]
        OpenAICompat["@ai-sdk/openai-compatible@0.2.16"]
    end
    
    subgraph "Text Processing"
        Langchain["langchain@0.3.24"]
        PDFProcessors["@opendocsg/pdf2md@0.2.1<br/>pdf2md-js@1.0.8<br/>mammoth@1.9.0<br/>turndown@7.2.0"]
    end
    
    subgraph "File Handling"
        Formidable["formidable@3.5.2"]
        FileUtils["adm-zip@0.5.16<br/>jszip@3.10.1<br/>sharp@0.33.1"]
    end
    
    subgraph "External Services"
        HFHub["@huggingface/hub@2.0.2"]
        Axios["axios@1.8.4"]
    end
    
    subgraph "Desktop Application"
        Electron["electron@35.0.0"]
        ElectronUpdater["electron-updater@6.3.9"]
        ElectronBuilder["electron-builder@24.13.3"]
    end
    
    subgraph "Internationalization"
        I18Next["i18next@24.2.2<br/>react-i18next@15.4.1<br/>i18next-browser-languagedetector@8.0.4"]
    end
    
    subgraph "Utilities"
        Nanoid["nanoid@5.1.5"]
        Zod["zod@3.25.76"]
        JsonRepair["jsonrepair@3.13.1"]
        Sonner["sonner@2.0.3"]
        ReactMarkdown["react-markdown@10.0.1"]
        Recharts["recharts@3.6.0"]
    end
    
    Next --> React
    React --> MUI
    MUI --> Emotion
    React --> Jotai
    Next --> Prisma
    Prisma --> SQLite
    Next --> VercelAI
    VercelAI --> OpenAISDK
    VercelAI --> OllamaSDK
    VercelAI --> ZhipuSDK
    VercelAI --> OpenRouterSDK
    VercelAI --> OpenAICompat
    Next --> Langchain
    Next --> Formidable
    Next --> HFHub
    Electron -.wraps.-> Next
```

**Sources:** [package.json:1-185](), [package-lock.json:1-61](), [pnpm-lock.yaml:1-156]()

---

## Core Framework Layer

### Next.js 14 with App Router

The application is built on **Next.js 14.2.29**, utilizing the App Router architecture. Next.js serves as both the frontend framework and the backend API server.

| Component | Version | Role |
|-----------|---------|------|
| `next` | 14.2.29 | Full-stack React framework with SSR, API routes, and routing |
| `react` | 18.2.0 | Core UI library |
| `react-dom` | 18.2.0 | DOM rendering for React |

**Key Configuration:**

The [next.config.js:1-19]() file configures server-side external packages for PDF processing and webpack externals:

```javascript
experimental: {
  serverComponentsExternalPackages: ['@opendocsg/pdf2md', 'pdfjs-dist', '@hyzyla/pdfium'],
  esmExternals: 'loose'
}
```

**Build Scripts:**

[package.json:11-30]() defines the core Next.js commands:
- `dev`: Runs `prisma db push` then starts dev server on port 1717 [package.json:15]()
- `build`: Runs `prisma db push` then builds production bundle [package.json:16]()
- `start`: Starts production server on port 1717 [package.json:17]()

**Sources:** [package.json:11-30](), [next.config.js:1-19]()

### React 18 Functional Components

The entire UI is built with React 18 functional components using hooks. 

**Key React Dependencies:**

[package.json:48-98]() includes:
- `react@18.2.0`: Core React library [package.json:85]()
- `react-dom@18.2.0`: DOM rendering [package.json:86]()
- `next-themes@0.2.1`: Theme switching support [package.json:81]()

**Sources:** [package.json:81-86](), [app/layout.js:1-30]()

---

## UI Component Layer

### Material-UI v5

Material-UI (MUI) v5 provides the primary component library.

| Package | Version | Purpose |
|---------|---------|---------|
| `@mui/material` | 5.16.14 | Core MUI components [package.json:59]() |
| `@mui/lab` | 5.0.0-alpha.175 | Experimental MUI components [package.json:58]() |
| `@mui/icons-material` | 5.16.14 | Material Design icons [package.json:57]() |

**Styling System:**

MUI v5 uses Emotion as its styling engine:
- `@emotion/react@11.11.3`: Core Emotion library [package.json:51]()
- `@emotion/styled@11.11.0`: Styled components API [package.json:52]()

**Sources:** [package.json:51-59]()

### Additional UI Libraries

| Library | Version | Purpose |
|---------|---------|---------|
| `framer-motion` | 12.4.10 | Animation library for UI transitions [package.json:69]() |
| `@lobehub/icons` | 1.96.0 | Extended icon set [package.json:56]() |
| `sonner` | 2.0.3 | Toast notification system [package.json:92]() |
| `react-markdown` | 10.0.1 | Markdown rendering [package.json:88]() |
| `github-markdown-css` | 5.8.1 | Markdown styling [package.json:70]() |
| `recharts` | 3.6.0 | Chart and data visualization [package.json:89]() |

**Sources:** [package.json:56-92]()

---

## State Management with Jotai

**Jotai v2.12.3** provides atomic state management. The `Provider` from `jotai` is initialized at the root layout [app/layout.js:5-19]().

```mermaid
graph LR
    Components["React Components"]
    Atoms["Jotai Atoms<br/>Atomic State Units"]
    Store["Jotai Store<br/>Runtime State Container"]
    
    Components -->|"useAtom()"| Atoms
    Components -->|"useSetAtom()"| Atoms
    Components -->|"useAtomValue()"| Atoms
    Atoms --> Store
```

**Sources:** [package.json:74](), [app/layout.js:5-19]()

---

## Data Persistence Layer

### Prisma ORM

**Prisma 6.6.0** serves as the database ORM [package.json:62]().

**Database Configuration:**

[prisma/schema.prisma:1-9]() defines the Prisma configuration:

```prisma
generator client {
  provider      = "prisma-client-js"
  binaryTargets = ["native", "darwin-arm64", "darwin", "windows", "debian-openssl-3.0.x", "linux-arm64-openssl-3.0.x", "debian-openssl-1.1.x"]
}

datasource db {
  provider = "sqlite"
  url      = env("DATABASE_URL")
}
```

**Database Management Scripts:**

[package.json:12-14]() defines Prisma utilities:
- `db:studio`: Opens `prisma studio` [package.json:12]()
- `db:push`: Runs `prisma db push` [package.json:13]()
- `db:template`: Generates template database via `prisma/generate-template.js` [package.json:14]()

**Sources:** [package.json:62-109](), [prisma/schema.prisma:1-9]()

### SQLite Database

The application uses **SQLite** as the embedded database engine [prisma/schema.prisma:7]().

**Migration Strategy:**

The system uses a manual SQL migration file [prisma/sql.json:1-85]() to track schema evolution. Each entry includes a `version` and `sql` commands, such as adding the `test` column to `Projects` [prisma/sql.json:3-5]() or creating the `Task` table [prisma/sql.json:7-9]().

**Sources:** [prisma/schema.prisma:6-9](), [prisma/sql.json:1-85]()

---

## LLM Integration Layer

The system bridges "Natural Language Space" (user prompts) to "Code Entity Space" (API providers) using the Vercel AI SDK abstraction.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["User Input Prompt"]
        SystemPrompt["System Prompt Template"]
    end

    subgraph "Code Entity Space"
        AI_SDK["ai@4.3.4 Core<br/>generateText()"]
        OpenAI_Adapter["@ai-sdk/openai<br/>createOpenAI()"]
        Ollama_Adapter["ollama-ai-provider<br/>createOllama()"]
        Zhipu_Adapter["zhipu-ai-provider<br/>createZhipuAI()"]
    end

    UserPrompt --> AI_SDK
    SystemPrompt --> AI_SDK
    AI_SDK --> OpenAI_Adapter
    AI_SDK --> Ollama_Adapter
    AI_SDK --> Zhipu_Adapter
```

### Provider-Specific SDKs

| Provider | Package | Version |
|----------|---------|---------|
| OpenAI | `@ai-sdk/openai` | 1.3.9 [package.json:49]() |
| Ollama | `ollama-ai-provider` | 1.2.0 [package.json:82]() |
| ZhiPu AI | `zhipu-ai-provider` | 0.1.1 [package.json:96]() |
| OpenRouter | `@openrouter/ai-sdk-provider` | 0.4.5 [package.json:61]() |
| Generic | `@ai-sdk/openai-compatible` | 0.2.16 [package.json:50]() |

**Sources:** [package.json:49-96](), [pnpm-lock.yaml:10-153]()

---

## Text Processing and Document Handling

### Langchain and PDF Processing

**langchain@0.3.24** [package.json:77]() provides the infrastructure for text splitting, while specialized libraries handle document conversion.

```mermaid
graph LR
    subgraph "Natural Language Space"
        PDF["PDF/DOCX Document"]
        MD["Markdown Text"]
    end

    subgraph "Code Entity Space"
        PDF2MD["@opendocsg/pdf2md"]
        Mammoth["mammoth"]
        Splitter["splitProjectFile() in lib/file/text-splitter.js"]
        ProcessPDF["processPdf() in lib/file/file-process/pdf/index.js"]
        Vision["visionProcessing() in lib/file/file-process/pdf/vision.js"]
    end

    PDF --> PDF2MD
    PDF2MD --> ProcessPDF
    ProcessPDF --> Splitter
    Splitter --> MD
    Vision --> MD
```

**Key Libraries:**
- `@opendocsg/pdf2md@0.2.1`: PDF to Markdown [package.json:60]()
- `pdf2md-js@1.0.8`: Alternative PDF parsing used in `visionProcessing` and `getFilePageCount` [package.json:84](), [lib/file/file-process/pdf/util.js:9](), [lib/file/file-process/pdf/vision.js:72]()
- `mammoth@1.9.0`: DOCX to Markdown [package.json:78]()
- `turndown@7.2.0`: HTML to Markdown [package.json:93]()

**Sources:** [package.json:60-93](), [lib/services/tasks/file-processing.js:4-6](), [lib/file/file-process/pdf/vision.js:72-73](), [lib/file/file-process/pdf/util.js:1-25]()

---

## Desktop Application Layer (Electron)

The application is packaged for desktop using **Electron 35.0.0** [package.json:104]().

**Build Configuration:**
- **Entry Point**: `electron/main.js` [package.json:115]()
- **Extra Resources**: Includes `prisma/schema.prisma` and `prisma/template.sqlite` [package.json:134-140]()
- **Native Modules**: `sharp` and `@img` are unpacked from ASAR to ensure compatibility [package.json:146-149]()

**Packaging Scripts:**
- `electron-pack`: `electron-builder --dir` [package.json:21]()
- `electron-dist`: `electron-builder` [package.json:22]()
- `electron-build-win`: Builds Windows installer [package.json:26]()

**Sources:** [package.json:19-27](), [package.json:104-105](), [package.json:113-184]()

---

## Utility and Support Layer

### Image Processing
**sharp@0.33.1** [package.json:91]() handles image resizing and conversion, critical for multimodal dataset generation.

### Unique Identifiers
**nanoid@5.1.5** [package.json:79]() is used throughout the Prisma schema for primary keys, e.g., in the `Projects` model [prisma/schema.prisma:12]() and `Chunks` model [prisma/schema.prisma:56]().

### Data Validation
**zod@3.25.76** [package.json:97]() provides schema validation for API requests and LLM structured outputs.

**Sources:** [package.json:79-97](), [prisma/schema.prisma:12-56]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/route.js](app/api/projects/[projectId]/route.js)
- [components/home/ProjectCard.js](components/home/ProjectCard.js)
- [lib/db/index.js](lib/db/index.js)
- [lib/db/llm-providers.js](lib/db/llm-providers.js)
- [lib/db/projects.js](lib/db/projects.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [prisma/schema.prisma](prisma/schema.prisma)
- [prisma/sql.json](prisma/sql.json)

</details>



## Purpose and Scope

This document describes the complete database schema for Easy Dataset, including all tables, relationships, field definitions, and indexing strategies. The schema is implemented using Prisma ORM with SQLite as the underlying database. For information about database management operations and migrations, see [Database Management](#9.2). For details about the LLM integration that uses the ModelConfig tables, see [LLM Integration System](#3.5).

**Sources:** [prisma/schema.prisma:1-339]()

---

## Technology Stack

The database layer uses the following technologies:

| Component | Technology | Configuration |
|-----------|-----------|---------------|
| **Database** | SQLite | File-based, zero-config deployment [prisma/schema.prisma:7-7]() |
| **ORM** | Prisma Client | Generated from schema.prisma [prisma/schema.prisma:1-4]() |
| **Provider** | `prisma-client-js` | Client generator [prisma/schema.prisma:2-2]() |
| **Binary Targets** | Multi-platform | `native`, `darwin-arm64`, `windows`, `debian-openssl-3.0.x`, etc. [prisma/schema.prisma:3-3]() |
| **ID Generation** | nanoid | 12-character default for Projects, variable for others [lib/db/projects.js:13-13](), [prisma/schema.prisma:12-12]() |

**Sources:** [prisma/schema.prisma:1-12](), [package.json:62](), [lib/db/projects.js:13-13]()

---

## Schema Overview

The following diagram shows all tables and their relationships in the database:

**Entity Relationship Diagram**

```mermaid
erDiagram
    Projects ||--o{ UploadFiles : "contains"
    Projects ||--o{ Chunks : "contains"
    Projects ||--o{ Tags : "has taxonomy"
    Projects ||--o{ Questions : "contains"
    Projects ||--o{ Datasets : "contains"
    Projects ||--o{ DatasetConversations : "contains"
    Projects ||--o{ ModelConfig : "configures"
    Projects ||--o{ Task : "tracks"
    Projects ||--o{ CustomPrompts : "customizes"
    Projects ||--o{ GaPairs : "contains"
    Projects ||--o{ Images : "contains"
    Projects ||--o{ ImageDatasets : "contains"
    Projects ||--o{ QuestionTemplates : "defines"
    Projects ||--o{ EvalDatasets : "evaluates"
    
    UploadFiles ||--o{ GaPairs : "generates"
    
    Chunks ||--o{ Questions : "generates from"
    Chunks ||--o{ EvalDatasets : "source for"
    
    GaPairs ||--o{ Questions : "expands to"
    
    Images ||--o{ ImageDatasets : "generates"
    Images ||--o{ Questions : "context for"
    
    Tags ||--o{ Tags : "parent-child"
    
    LlmProviders ||--o{ LlmModels : "offers"
    
    Projects {
        string id PK
        string name
        string description
        string globalPrompt
        string questionPrompt
        string answerPrompt
        string labelPrompt
        string domainTreePrompt
        string cleanPrompt
        string defaultModelConfigId FK
        string test
        datetime createAt
        datetime updateAt
    }
    
    UploadFiles {
        string id PK
        string projectId FK
        string fileName
        string fileExt
        string path
        int size
        string md5
    }
    
    Chunks {
        string id PK
        string projectId FK
        string fileId
        string content
        string summary
        int size
    }
    
    Questions {
        string id PK
        string projectId FK
        string chunkId FK
        string gaPairId FK
        string question
        string label
        boolean answered
        string imageId FK
        string templateId FK
    }
    
    Datasets {
        string id PK
        string projectId FK
        string questionId
        string question
        string answer
        string answerType
        boolean confirmed
        float score
        string aiEvaluation
    }
    
    GaPairs {
        string id PK
        string projectId FK
        string fileId FK
        int pairNumber
        string genreTitle
        string audienceTitle
        boolean isActive
    }
```

**Sources:** [prisma/schema.prisma:11-338]()

---

## Core Tables

### Projects Table

The `Projects` table is the root entity. All content is scoped to a project, with cascade deletes ensuring data integrity. When a project is created, a corresponding directory is initialized on the filesystem.

**Table Definition**

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | String | PK, nanoid(12) | Project unique identifier [lib/db/projects.js:13-13]() |
| `name` | String | NOT NULL | Project display name [prisma/schema.prisma:13-13]() |
| `description` | String | NOT NULL | Project description [prisma/schema.prisma:14-14]() |
| `globalPrompt` | String | DEFAULT "" | Global prompt template override [prisma/schema.prisma:15-15]() |
| `questionPrompt` | String | DEFAULT "" | Question generation prompt override [prisma/schema.prisma:16-16]() |
| `answerPrompt` | String | DEFAULT "" | Answer generation prompt override [prisma/schema.prisma:17-17]() |
| `labelPrompt` | String | DEFAULT "" | Label generation prompt override [prisma/schema.prisma:18-18]() |
| `domainTreePrompt` | String | DEFAULT "" | Domain tree generation prompt override [prisma/schema.prisma:19-19]() |
| `cleanPrompt` | String | DEFAULT "" | Data cleaning prompt override [prisma/schema.prisma:20-20]() |
| `defaultModelConfigId` | String | NULL | FK to default ModelConfig [prisma/schema.prisma:21-21]() |
| `test` | String | DEFAULT "" | Testing field (added in v1.2.5) [prisma/sql.json:4-4]() |
| `createAt` | DateTime | DEFAULT now() | Creation timestamp [prisma/schema.prisma:23-23]() |
| `updateAt` | DateTime | AUTO | Last update timestamp [prisma/schema.prisma:24-24]() |

**Relationships:**
- One-to-many with: `UploadFiles`, `Chunks`, `Tags`, `Questions`, `Datasets`, `DatasetConversations`, `ModelConfig`, `Task`, `GaPairs`, `CustomPrompts`, `Images`, `ImageDatasets`, `QuestionTemplates`, `EvalDatasets` [prisma/schema.prisma:25-39]()

**Sources:** [prisma/schema.prisma:11-39](), [prisma/sql.json:3-5](), [lib/db/projects.js:13-26]()

---

### UploadFiles Table

Stores metadata for uploaded files. Each file is associated with a project and can generate multiple GA pairs.

**Table Definition**

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | String | PK, nanoid() | File unique identifier [prisma/schema.prisma:42-42]() |
| `projectId` | String | FK, NOT NULL | References `Projects.id` (CASCADE DELETE) [prisma/schema.prisma:43-44]() |
| `fileName` | String | NOT NULL | Original filename [prisma/schema.prisma:45-45]() |
| `fileExt` | String | NOT NULL | File extension [prisma/schema.prisma:46-46]() |
| `path` | String | NOT NULL | Storage path on filesystem [prisma/schema.prisma:47-47]() |
| `size` | Int | NOT NULL | File size in bytes [prisma/schema.prisma:48-48]() |
| `md5` | String | NOT NULL | File MD5 hash for deduplication [prisma/schema.prisma:49-49]() |

**Relationships:**
- Many-to-one with `Projects` [prisma/schema.prisma:43-43]()
- One-to-many with `GaPairs` [prisma/schema.prisma:52-52]()

**Sources:** [prisma/schema.prisma:41-53]()

---

### Chunks Table

Text chunks created from splitting uploaded files. Chunks are the primary unit for question generation.

**Table Definition**

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | String | PK, nanoid() | Chunk unique identifier [prisma/schema.prisma:56-56]() |
| `name` | String | NOT NULL | Chunk display name [prisma/schema.prisma:57-57]() |
| `projectId` | String | FK, NOT NULL, INDEXED | References `Projects.id` (CASCADE DELETE) [prisma/schema.prisma:58-59]() |
| `fileId` | String | NOT NULL | Source file identifier [prisma/schema.prisma:60-60]() |
| `content` | String | NOT NULL | Chunk text content [prisma/schema.prisma:62-62]() |
| `summary` | String | NOT NULL | AI-generated summary [prisma/schema.prisma:63-63]() |
| `size` | Int | NOT NULL | Content size in characters [prisma/schema.prisma:64-64]() |

**Indexes:**
- `@@index([projectId])` - Fast project-scoped queries [prisma/schema.prisma:70-70]()

**Relationships:**
- Many-to-one with `Projects` [prisma/schema.prisma:58-58]()
- One-to-many with `Questions`, `EvalDatasets` [prisma/schema.prisma:67-68]()

**Sources:** [prisma/schema.prisma:55-71]()

---

### Tags Table

Self-referential hierarchical taxonomy for organizing content by domain.

**Table Definition**

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | String | PK, nanoid() | Tag unique identifier [prisma/schema.prisma:74-74]() |
| `label` | String | NOT NULL | Tag display name [prisma/schema.prisma:75-75]() |
| `projectId` | String | FK, NOT NULL | References `Projects.id` (CASCADE DELETE) [prisma/schema.prisma:76-77]() |
| `parentId` | String | FK, NULL | Self-reference to parent `Tags.id` [prisma/schema.prisma:78-79]() |

**Indexes:**
- `@@index([projectId, label])` - Compound index for label lookups [prisma/schema.prisma:82-82]()
- `@@index([projectId, parentId])` - Compound index for hierarchy traversal [prisma/schema.prisma:83-83]()

**Sources:** [prisma/schema.prisma:73-84](), [prisma/sql.json:73-77]()

---

## Question Generation Tables

### Questions Table

Central table for generated questions. Supports both text-based (linked to `Chunks`) and image-based (linked to `Images`) questions.

**Table Definition**

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | String | PK, nanoid() | Question unique identifier [prisma/schema.prisma:87-87]() |
| `projectId` | String | FK, NOT NULL, INDEXED | References `Projects.id` (CASCADE DELETE) [prisma/schema.prisma:88-89]() |
| `chunkId` | String | FK, NOT NULL | References `Chunks.id` [prisma/schema.prisma:90-91]() |
| `gaPairId` | String | FK, NULL | References `GaPairs.id` (SET NULL on delete) [prisma/schema.prisma:92-93]() |
| `question` | String | NOT NULL | Question text content [prisma/schema.prisma:94-94]() |
| `label` | String | NOT NULL, INDEXED | Question category/label [prisma/schema.prisma:95-95]() |
| `answered` | Boolean | DEFAULT false | Whether answer has been generated [prisma/schema.prisma:96-96]() |
| `imageId` | String | NULL, INDEXED | References `Images.id` for image questions [prisma/schema.prisma:97-97]() |
| `templateId` | String | NULL, INDEXED | References `QuestionTemplates.id` [prisma/schema.prisma:99-99]() |

**Sources:** [prisma/schema.prisma:86-107](), [prisma/sql.json:15-21](), [prisma/sql.json:39-47]()

---

### GaPairs Table

Genre-Audience pairs generated to enable diverse question generation. Each file typically generates 5 pairs.

**Table Definition**

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | String | PK, nanoid() | GA pair unique identifier [prisma/schema.prisma:235-235]() |
| `projectId` | String | FK, NOT NULL | References `Projects.id` (CASCADE DELETE) [prisma/schema.prisma:236-237]() |
| `fileId` | String | FK, NOT NULL | References `UploadFiles.id` (CASCADE DELETE) [prisma/schema.prisma:238-239]() |
| `pairNumber` | Int | NOT NULL | Pair sequence number [prisma/schema.prisma:240-240]() |
| `genreTitle` | String | NOT NULL | Genre name [prisma/schema.prisma:241-241]() |
| `audienceTitle` | String | NOT NULL | Audience name [prisma/schema.prisma:243-243]() |
| `isActive` | Boolean | DEFAULT true | Whether pair is enabled [prisma/schema.prisma:245-245]() |

**Constraints:**
- `@@unique([fileId, pairNumber])` - Unique pairs per file [prisma/schema.prisma:252-252]()

**Sources:** [prisma/schema.prisma:234-253](), [prisma/sql.json:11-13]()

---

## Dataset Tables

### Datasets Table

Primary output for single-turn dataset generation.

**Table Definition**

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | String | PK, nanoid() | Dataset entry unique identifier [prisma/schema.prisma:110-110]() |
| `projectId` | String | FK, NOT NULL | References `Projects.id` (CASCADE DELETE) [prisma/schema.prisma:111-112]() |
| `question` | String | NOT NULL | Question text [prisma/schema.prisma:114-114]() |
| `answer` | String | NOT NULL | Answer text [prisma/schema.prisma:115-115]() |
| `answerType` | String | DEFAULT "text" | "text", "label", or "custom_format" [prisma/schema.prisma:116-116]() |
| `confirmed` | Boolean | DEFAULT false | User confirmation status [prisma/schema.prisma:122-122]() |
| `score` | Float | DEFAULT 0 | Quality score (0-100) [prisma/schema.prisma:123-123]() |
| `aiEvaluation` | String | DEFAULT "" | AI quality evaluation conclusion [prisma/schema.prisma:124-124]() |
| `other` | String | DEFAULT "" | JSON string for custom fields [prisma/schema.prisma:127-127]() |

**Indexes:**
- `idx_export_confirmed` - `[projectId, confirmed, createAt, id]` for optimized exports [prisma/schema.prisma:132-132]().

**Sources:** [prisma/schema.prisma:109-134](), [prisma/sql.json:23-25](), [prisma/sql.json:31-33]()

---

### DatasetConversations Table

Multi-turn conversation datasets storing complete history in ShareGPT format.

**Table Definition**

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | String | PK, nanoid() | Conversation unique identifier [prisma/schema.prisma:137-137]() |
| `projectId` | String | FK, NOT NULL | References `Projects.id` (CASCADE DELETE) [prisma/schema.prisma:138-139]() |
| `scenario` | String | NOT NULL | Conversation scenario (teaching/consulting) [prisma/schema.prisma:149-149]() |
| `turnCount` | Int | NOT NULL | Actual conversation turns [prisma/schema.prisma:152-152]() |
| `rawMessages` | String | NOT NULL | JSON array of messages (ShareGPT format) [prisma/schema.prisma:154-154]() |
| `confirmed` | Boolean | DEFAULT false | User confirmation status [prisma/schema.prisma:155-155]() |

**Sources:** [prisma/schema.prisma:136-160](), [prisma/sql.json:35-37]()

---

## Configuration and Metadata Tables

### ModelConfig Table

LLM provider and model configuration per project.

**Table Definition**

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | String | PK, nanoid() | Config unique identifier [prisma/schema.prisma:182-182]() |
| `projectId` | String | FK, NOT NULL | References `Projects.id` (CASCADE DELETE) [prisma/schema.prisma:183-184]() |
| `providerId` | String | NOT NULL | LLM provider identifier [prisma/schema.prisma:185-185]() |
| `apiKey` | String | NOT NULL | API authentication key [prisma/schema.prisma:188-188]() |
| `modelId` | String | NOT NULL | Model identifier string [prisma/schema.prisma:189-189]() |
| `temperature` | Float | NOT NULL | Sampling temperature [prisma/schema.prisma:192-192]() |
| `maxTokens` | Int | NOT NULL | Maximum tokens per request [prisma/schema.prisma:193-193]() |

**Sources:** [prisma/schema.prisma:181-199]()

---

### LlmUsageLogs Table

Tracks LLM API usage metrics for monitoring and cost analysis.

**Table Definition**

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | String | PK, nanoid() | Log entry unique identifier [prisma/schema.prisma:315-315]() |
| `projectId` | String | NOT NULL, INDEXED | Project identifier [prisma/schema.prisma:316-316]() |
| `provider` | String | NOT NULL, INDEXED | LLM provider name [prisma/schema.prisma:317-317]() |
| `inputTokens` | Int | DEFAULT 0 | Input tokens consumed [prisma/schema.prisma:319-319]() |
| `outputTokens` | Int | DEFAULT 0 | Output tokens generated [prisma/schema.prisma:320-320]() |
| `dateString` | String | NOT NULL, INDEXED | Date in "YYYY-MM-DD" for aggregation [prisma/schema.prisma:322-322]() |

**Sources:** [prisma/schema.prisma:314-338](), [prisma/sql.json:69-72]()

---

## Schema Migration System

The application uses a custom SQL migration system in `prisma/sql.json` alongside Prisma for production database updates, particularly in Electron environments.

**Code-to-Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Project["Project Entity"]
        Log["Usage Statistics"]
        File["Uploaded Document"]
    end

    subgraph "Code Entity Space"
        DB_Project["Prisma model Projects"]
        DB_Log["Prisma model LlmUsageLogs"]
        DB_File["Prisma model UploadFiles"]
        
        JS_Create["createProject() in lib/db/projects.js"]
        JS_Logs["getProjects() aggregation in lib/db/projects.js"]
    end

    Project -- maps to --> DB_Project
    Log -- maps to --> DB_Log
    File -- maps to --> DB_File
    
    JS_Create -- operates on --> DB_Project
    JS_Logs -- aggregates --> DB_Log
```

**Sources:** [prisma/schema.prisma:11-338](), [lib/db/projects.js:11-101](), [prisma/sql.json:1-78]()

---

## Data Flow Example

The following diagram illustrates how data flows through the schema from file upload to dataset export:

**Data Pipeline Through Schema**

```mermaid
flowchart TD
    Upload["User uploads file"]
    UF["UploadFiles table"]
    Split["Text splitting"]
    Chunks["Chunks table"]
    GAGen["GA pair generation"]
    GAP["GaPairs table"]
    QGen["Question generation"]
    Q["Questions table"]
    AGen["Answer generation"]
    DS["Datasets table"]
    Confirm["User review"]
    Export["Export to JSON/JSONL"]
    
    Upload --> UF
    UF --> Split
    UF --> GAGen
    Split --> Chunks
    GAGen --> GAP
    Chunks --> QGen
    GAP --> QGen
    QGen --> Q
    Q --> AGen
    AGen --> DS
    DS --> Confirm
    Confirm --> Export
```

**Sources:** [prisma/schema.prisma:41-134](), [lib/db/projects.js:143-152]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/dataset-square/page.js](app/dataset-square/page.js)
- [app/page.js](app/page.js)
- [app/projects/[projectId]/layout.js](app/projects/[projectId]/layout.js)
- [app/projects/[projectId]/page.js](app/projects/[projectId]/page.js)
- [app/projects/[projectId]/tasks/page.js](app/projects/[projectId]/tasks/page.js)
- [components/ModelSelect.js](components/ModelSelect.js)
- [components/Navbar/ContextBar.js](components/Navbar/ContextBar.js)
- [components/Navbar/DesktopMenus.js](components/Navbar/DesktopMenus.js)
- [components/Navbar/MobileDrawer.js](components/Navbar/MobileDrawer.js)
- [components/Navbar/NavigationTabs.js](components/Navbar/NavigationTabs.js)
- [components/Navbar/index.js](components/Navbar/index.js)
- [components/TaskIcon.js](components/TaskIcon.js)
- [components/tasks/TaskFilters.js](components/tasks/TaskFilters.js)
- [lib/store.js](lib/store.js)

</details>



## Purpose and Scope

This document describes the frontend architecture of Easy Dataset, covering the Next.js App Router structure, React component organization, navigation system, state management with Jotai, and UI framework integration. For backend API architecture, see [Backend API Architecture](). For deployment configurations including Electron desktop app packaging, see [Desktop Application (Electron)]().

---

## Technology Stack Overview

Easy Dataset's frontend is built on a modern React stack with the following core technologies:

| Technology | Version | Purpose |
|------------|---------|---------|
| **Next.js** | 14.2.29 | React framework with App Router for server-side rendering and routing |
| **React** | 18.2.0 | UI component library with functional components and hooks |
| **Material-UI** | 5.16.14 | Component library providing pre-built UI components and theming |
| **Jotai** | 2.12.3 | Atomic state management library for global state |
| **i18next** | 24.2.2 | Internationalization framework supporting zh-CN and en locales |
| **Framer Motion** | 12.4.10 | Animation library for transitions and micro-interactions |
| **next-themes** | 0.2.1 | Theme switching between light and dark modes |

**Sources:** [package.json:1-183]()

---

## Application Structure and Routing

Easy Dataset uses Next.js 14's **App Router**, which organizes routes using file-system based routing under the `app/` directory.

### Directory Structure

```mermaid
graph TB
    subgraph "app/ Directory"
        AppRoot["app/"]
        
        subgraph "Public Routes"
            HomePage["page.js<br/>(Home/Project List)"]
            DatasetSquare["dataset-square/page.js<br/>(Dataset Discovery)"]
        end
        
        subgraph "Project Routes"
            ProjectLayout["projects/[projectId]/layout.js<br/>(Shared Layout)"]
            ProjectIndex["projects/[projectId]/page.js<br/>(Redirect to text-split)"]
            
            subgraph "Feature Pages"
                TextSplit["text-split/page.js"]
                Images["images/page.js"]
                Questions["questions/page.js"]
                Datasets["datasets/page.js"]
                MultiTurn["multi-turn/page.js"]
                ImageDatasets["image-datasets/page.js"]
                Settings["settings/page.js"]
                Playground["playground/page.js"]
                Distill["distill/page.js"]
                Tasks["tasks/page.js"]
                EvalDatasets["eval-datasets/page.js"]
                EvalTasks["eval-tasks/page.js"]
            end
        end
    end
    
    AppRoot --> HomePage
    AppRoot --> DatasetSquare
    AppRoot --> ProjectLayout
    ProjectLayout --> ProjectIndex
    ProjectLayout --> TextSplit
    ProjectLayout --> Images
    ProjectLayout --> Questions
    ProjectLayout --> Datasets
    ProjectLayout --> MultiTurn
    ProjectLayout --> ImageDatasets
    ProjectLayout --> Settings
    ProjectLayout --> Playground
    ProjectLayout --> Distill
    ProjectLayout --> Tasks
    ProjectLayout --> EvalDatasets
    ProjectLayout --> EvalTasks
```

### Route Patterns

| Route Pattern | Purpose | Example |
|--------------|---------|---------|
| `/` | Public routes accessible without project context | Home page [app/page.js:14-154]() |
| `/dataset-square` | Dataset discovery platform | [app/dataset-square/page.js:11-201]() |
| `/projects/[projectId]/*` | Project-scoped routes requiring active project | `/projects/1/text-split` |

**Sources:** [app/page.js:14-154](), [app/dataset-square/page.js:11-201](), [app/projects/[projectId]/layout.js:11-125]()

---

## Project Layout and Navigation Context

### Layout Component Pattern

The `projects/[projectId]/layout.js` file implements a **shared layout** for all project-scoped pages, establishing consistent navigation and project context.

```mermaid
graph TD
    LayoutMount["app/projects/[projectId]/layout.js<br/>(Client Component)"]
    
    subgraph "Initialization"
        RouterHook["useRouter()"]
        TranslationHook["useTranslation()"]
        JotaiSetAtoms["useSetAtom(modelConfigListAtom)<br/>useSetAtom(selectedModelInfoAtom)"]
    end
    
    subgraph "Data Fetching (useEffect)"
        FetchData["fetchData() async function"]
        FetchProjectsAPI["GET /api/projects"]
        FetchProjectAPI["GET /api/projects/:projectId"]
        FetchModelConfigAPI["GET /api/projects/:projectId/model-config"]
        
        FetchData --> FetchProjectsAPI
        FetchData --> FetchProjectAPI
        FetchData --> FetchModelConfigAPI
        
        FetchProjectsAPI --> SetProjectsState["setProjects(data)"]
        FetchModelConfigAPI --> SetModelConfigListAtom["setModelConfigList(list)"]
        FetchModelConfigAPI --> SetSelectedModelInfoAtom["setSelectedModelInfo(defaultModel)"]
    end
    
    subgraph "Conditional Rendering"
        LoadingState{"loading is true?"}
        RenderContent["Render Navbar and Children"]
        
        LoadingState -->|Yes| CircularProgressUI["CircularProgress & Typography"]
        LoadingState -->|No| RenderContent
    end
    
    LayoutMount --> Initialization
    Initialization --> DataFetching
    DataFetching --> ConditionalRendering
    
    RenderContent --> NavbarComponent["Navbar<br/>(projects, currentProject)"]
    RenderContent --> ChildrenProp["{children}<br/>(Current Page Content)"]
```

**Key Responsibilities:**
1. **Validates project existence**: Checks if `projectId` parameter is valid, redirects to home if `404` [app/projects/[projectId]/layout.js:38-42]().
2. **Fetches project data**: Loads project details and global project list for the switcher [app/projects/[projectId]/layout.js:26-36]().
3. **Manages Model Configuration State**: Fetches model configurations and sets the default selected model using Jotai atoms [app/projects/[projectId]/layout.js:48-61]().
4. **Provides Navbar**: Renders consistent navigation bar with project switcher [app/projects/[projectId]/layout.js:119]().

**Sources:** [app/projects/[projectId]/layout.js:1-125]()

### Project Index Redirect

The `app/projects/[projectId]/page.js` serves as a router entry point, fetching the model configuration and redirecting to the default view (`text-split`) [app/projects/[projectId]/page.js:17-20]().

**Sources:** [app/projects/[projectId]/page.js:1-40]()

---

## Navigation System

### Component Architecture

The navigation system is split into multiple specialized components to handle responsive design and complex menu logic.

```mermaid
graph TD
    Navbar["components/Navbar/index.js<br/>(Main Container)"]
    
    subgraph "Navbar Sub-Components"
        Logo["components/Navbar/Logo.js"]
        ActionButtons["components/Navbar/ActionButtons.js"]
        
        subgraph "Desktop Specific"
            NavigationTabs["components/Navbar/NavigationTabs.js"]
            DesktopMenus["components/Navbar/DesktopMenus.js"]
        end
        
        subgraph "Mobile Specific"
            MobileDrawer["components/Navbar/MobileDrawer.js"]
        end
        
        ContextBar["components/Navbar/ContextBar.js"]
    end
    
    Navbar --> Logo
    Navbar --> ActionButtons
    Navbar --> NavigationTabs
    Navbar --> DesktopMenus
    Navbar --> MobileDrawer
    Navbar --> ContextBar
    
    ActionButtons --> TaskIcon["components/TaskIcon.js"]
    ActionButtons --> ModelSelect["components/ModelSelect.js"]
```

**Sources:** [components/Navbar/index.js:23-29](), [components/Navbar/NavigationTabs.js:20-140]()

### Menu Organization

The navigation organizes features into logical categories:

*   **Data Source**: Text Split, Images [components/Navbar/DesktopMenus.js:62-92]().
*   **Direct Access**: Distill, Questions [components/Navbar/NavigationTabs.js:71-96]().
*   **Dataset Management**: Single-turn, Multi-turn, Image QA [components/Navbar/DesktopMenus.js:119-172]().
*   **Evaluation**: Eval Datasets, Eval Tasks, Blind Test [components/Navbar/DesktopMenus.js:198-251]().
*   **More**: Settings, Playground, Dataset Square, Monitoring [components/Navbar/DesktopMenus.js:262-330]().

**Sources:** [components/Navbar/DesktopMenus.js:1-330](), [components/Navbar/NavigationTabs.js:1-140]()

---

## State Management with Jotai

Easy Dataset uses **Jotai** for atomic state management to handle global project and model settings.

### Store Definition

Atoms are defined in `lib/store.js` to share state across the `Navbar`, `ModelSelect`, and various project pages.

| Atom Name | Type | Purpose |
|-----------|------|---------|
| `modelConfigListAtom` | `Array` | Stores all LLM model configurations for the project [lib/store.js:3]() |
| `selectedModelInfoAtom` | `Object\|null` | Stores the currently active model configuration [lib/store.js:4]() |

**Sources:** [lib/store.js:1-10]()

### Implementation in Components

1.  **Model Selection**: `ModelSelect.js` uses `useAtomValue` to read the list and `useAtom` to update the selection [components/ModelSelect.js:22-23](). It also triggers a backend update to persist the default model [components/ModelSelect.js:65-70]().
2.  **Layout Sync**: `ProjectLayout` populates these atoms upon route entry [app/projects/[projectId]/layout.js:51-57]().

**Sources:** [components/ModelSelect.js:1-130](), [app/projects/[projectId]/layout.js:19-61]()

---

## Background Task Monitoring

The frontend includes a real-time task monitoring system via the `TaskIcon` component and a dedicated `TasksPage`.

### Task Status Data Flow

```mermaid
graph TD
    TaskIcon["TaskIcon.js"]
    TasksPage["TasksPage.js"]
    API["GET /api/projects/:id/tasks/list"]
    
    TaskIcon -->|Interval 10s| API
    TasksPage -->|Interval 5s| API
    
    API -->|Status 0| Badge["Show Red Badge / Progress"]
    API -->|List| TasksTable["Render TasksTable"]
    
    TasksPage -->|PATCH| Abort["Abort Task (Status 3)"]
    TasksPage -->|DELETE| Delete["Delete Task"]
```

**Key Features:**
*   **TaskIcon**: Polls every 10 seconds for pending tasks (status 0) and displays a badge count [components/TaskIcon.js:64-71]().
*   **Task Creation**: Provides shortcuts to create "Auto Question", "Auto Eval", and "Data Cleaning" batch tasks [components/TaskIcon.js:120-133]().
*   **TasksPage**: Provides detailed filtering by status (Processing, Completed, Failed, Aborted) and type (pdf-processing, question-generation, etc.) [components/tasks/TaskFilters.js:21-49]().

**Sources:** [components/TaskIcon.js:28-71](), [app/projects/[projectId]/tasks/page.js:30-76](), [components/tasks/TaskFilters.js:18-75]()

---

## UI and Styling Patterns

### Material-UI Integration
The application uses Material-UI (MUI) for its component library. Theming is managed via `next-themes` to support light and dark modes [components/Navbar/index.js:35]().

### Animations
`Framer Motion` is used for micro-interactions, such as the `HeroSection` and `ProjectList` entrance animations on the home page [app/page.js:133-140]().

### Responsive Design
Responsive behavior is primarily handled through MUI's `useMediaQuery` and the `sx` prop:
*   **MobileDrawer**: A slide-out navigation for screens below the `lg` breakpoint [components/Navbar/index.js:39](), [components/Navbar/MobileDrawer.js:60-77]().
*   **NavigationTabs**: A scrollable tab bar for desktop screens [components/Navbar/NavigationTabs.js:48-57]().

**Sources:** [components/Navbar/index.js:30-222](), [app/page.js:111-140](), [components/Navbar/MobileDrawer.js:1-341]()

---

# Page: Backend API Architecture

# Backend API Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/check-update/route.js](app/api/check-update/route.js)
- [app/api/llm/fetch-models/route.js](app/api/llm/fetch-models/route.js)
- [app/api/llm/model/route.js](app/api/llm/model/route.js)
- [app/api/llm/providers/route.js](app/api/llm/providers/route.js)
- [app/api/projects/route.js](app/api/projects/route.js)
- [constant/index.js](constant/index.js)
- [lib/api/chunk.js](lib/api/chunk.js)
- [lib/api/file.js](lib/api/file.js)
- [lib/api/index.js](lib/api/index.js)
- [lib/api/task.js](lib/api/task.js)
- [lib/file/file-process/check-file.js](lib/file/file-process/check-file.js)
- [lib/file/file-process/epub/index.js](lib/file/file-process/epub/index.js)
- [lib/file/file-process/get-content.js](lib/file/file-process/get-content.js)
- [lib/file/file-process/index.js](lib/file/file-process/index.js)
- [lib/file/file-process/utils.js](lib/file/file-process/utils.js)
- [lib/llm/prompts/synthesizeCot.js](lib/llm/prompts/synthesizeCot.js)
- [lib/services/datasets/index.js](lib/services/datasets/index.js)
- [lib/services/models.js](lib/services/models.js)
- [lib/services/questions/index.js](lib/services/questions/index.js)
- [lib/util/request.js](lib/util/request.js)

</details>



This document describes the backend architecture of the Easy Dataset application, covering Next.js API routes, service layer organization, database operations, and task processing systems. The backend is built using Next.js App Router with server-side API routes, Prisma ORM for database operations, and a modular service layer for business logic.

## Architecture Overview

The backend follows a layered architecture pattern with clear separation of concerns across API layer, service layer, and database layer. The system handles text processing, question generation, dataset creation, and LLM orchestration.

### Backend System Architecture

```mermaid
graph TB
    subgraph "API_LAYER" ["API Layer (Next.js App Router)"]
        API_PROJECTS["/api/projects"]
        API_FILES["/api/projects/[projectId]/files"]
        API_LLM_MODELS["/api/llm/fetch-models"]
        API_PROVIDERS["/api/llm/providers"]
    end
    
    subgraph "SERVICE_LAYER" ["Service Layer (lib/services)"]
        QUESTION_SERVICE["generateQuestionsForChunkWithGA()"]
        DATASET_SERVICE["generateDatasetForQuestion()"]
        OPTIMIZE_SERVICE["optimizeCot()"]
        SYNTH_SERVICE["synthesizeCot()"]
    end
    
    subgraph "DATABASE_LAYER" ["Database Layer (lib/db)"]
        DB_PROJECTS["projects.js"]
        DB_CHUNKS["chunks.js"]
        DB_QUESTIONS["questions.js"]
        DB_DATASETS["datasets.js"]
        DB_GA_PAIRS["ga-pairs.js"]
    end
    
    subgraph "LLM_INTEGRATION" ["LLM Integration (lib/llm)"]
        LLM_CLIENT["LLMClient"]
        PROMPT_LOADER["prompt-loader.js"]
        UTIL["extractJsonFromLLMOutput()"]
    end
    
    API_PROJECTS --> DB_PROJECTS
    API_FILES --> DB_CHUNKS
    API_LLM_MODELS --> LLM_CLIENT
    API_PROVIDERS --> LLM_INTEGRATION
    
    QUESTION_SERVICE --> LLM_CLIENT
    QUESTION_SERVICE --> DB_QUESTIONS
    QUESTION_SERVICE --> DB_GA_PAIRS
    
    DATASET_SERVICE --> LLM_CLIENT
    DATASET_SERVICE --> DB_DATASETS
    DATASET_SERVICE --> OPTIMIZE_SERVICE
    DATASET_SERVICE --> SYNTH_SERVICE
    
    LLM_CLIENT --> PROMPT_LOADER
```

Sources: [app/api/projects/route.js:1-42](), [lib/services/datasets/index.js:1-212](), [lib/services/questions/index.js:41-114](), [app/api/llm/fetch-models/route.js:5-75](), [app/api/llm/providers/route.js:6-14]()

## API Routes Architecture

The backend uses Next.js App Router with dynamic route segments. Routes are organized around core workflows: project management, file processing, and LLM generation.

### RESTful Design Patterns

The API follows RESTful conventions with resource-based URLs and HTTP method semantics:

| HTTP Method | Route Pattern | Purpose | Implementation |
|------------|---------------|---------|----------------|
| `POST` | `/api/projects` | Create new project with optional config reuse | [app/api/projects/route.js:4-32]() |
| `GET` | `/api/projects` | List all available projects | [app/api/projects/route.js:34-42]() |
| `POST` | `/api/llm/fetch-models` | Fetch model lists from providers (Ollama/OpenAI) | [app/api/llm/fetch-models/route.js:5-75]() |
| `GET` | `/api/llm/providers` | Retrieve and sort configured LLM providers | [app/api/llm/providers/route.js:6-14]() |
| `GET` | `/api/check-update` | Compare local version with GitHub releases | [app/api/check-update/route.js:37-70]() |

### LLM Provider Integration API

The `/api/llm/fetch-models` endpoint acts as a proxy to fetch available models from different providers, handling specific API formats:

- **Ollama**: Targets `[endpoint]/api/tags` (stripping `/v1` if present) and maps `item.name` to `modelId` [app/api/llm/fetch-models/route.js:16-24](), [app/api/llm/fetch-models/route.js:38-46]().
- **OpenAI-Compatible**: Targets `[endpoint]/models` and maps `item.id` to `modelId` [app/api/llm/fetch-models/route.js:26-27](), [app/api/llm/fetch-models/route.js:49-55]().

Sources: [app/api/llm/fetch-models/route.js:5-75](), [app/api/llm/providers/route.js:6-14]()

## Service Layer Organization

The service layer encapsulates complex business logic, particularly the orchestration of LLM calls and database persistence.

### Question Generation Service

The `generateQuestionsForChunkWithGA` function in `lib/services/questions/index.js` handles question creation with optional Genre-Audience (GA) expansion.

1. **Context Loading**: Fetches `chunk` content and `taskConfig` (e.g., `questionGenerationLength`) [lib/services/questions/index.js:154-161]().
2. **GA Expansion**: If `chunk.fileId` exists, it retrieves active GA pairs via `getActiveGaPairsByFileId` [lib/services/questions/index.js:167-171]().
3. **LLM Interaction**: Uses `LLMClient` to generate questions based on the `getQuestionPrompt` [lib/services/questions/index.js:203-211]().
4. **Post-Processing**: Randomly removes question marks based on `questionMaskRemovingProbability` [lib/services/questions/index.js:82]().
5. **Tagging**: Calls LLM again using `getAddLabelPrompt` to categorize generated questions [lib/services/questions/index.js:89-99]().

### Dataset Service

The `generateDatasetForQuestion` function in `lib/services/datasets/index.js` manages the transition from a question to a full dataset entry.

- **Prompt Selection**: Selects between standard `getAnswerPrompt` or `getEnhancedAnswerPrompt` if GA pairs are linked to the question [lib/services/datasets/index.js:120-153]().
- **CoT Synthesis**: If the model fails to return a Chain-of-Thought (CoT), it calls `synthesizeCot` to manually generate reasoning steps using the `SYNTHESIZE_COT_PROMPT` [lib/services/datasets/index.js:163-169](), [lib/llm/prompts/synthesizeCot.js:3-43]().
- **Async Optimization**: After dataset creation, it triggers `optimizeCot` asynchronously to refine the reasoning chain for better quality [lib/services/datasets/index.js:189-192]().

Sources: [lib/services/questions/index.js:145-230](), [lib/services/datasets/index.js:69-212](), [lib/llm/prompts/synthesizeCot.js:3-85]()

## Data Flow: Natural Language to Code Entities

The following diagrams bridge the gap between user actions (Natural Language Space) and the internal code implementation (Code Entity Space).

### Question Generation Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        USER_REQ["'Generate questions for this chunk using GPT-4'"]
    end
    
    subgraph "Code Entity Space"
        SERVICE["generateQuestionsForChunkWithGA()"]
        DB_CALL["getChunkById()"]
        LLM_CALL["LLMClient.getResponse()"]
        PROMPT["getQuestionPrompt()"]
        TAG_PROMPT["getAddLabelPrompt()"]
        SAVE["saveQuestions()"]
    end
    
    USER_REQ --> SERVICE
    SERVICE --> DB_CALL
    SERVICE --> PROMPT
    PROMPT --> LLM_CALL
    LLM_CALL --> TAG_PROMPT
    TAG_PROMPT --> SAVE
```

Sources: [lib/services/questions/index.js:41-114](), [lib/services/questions/index.js:145-180](), [lib/services/questions/index.js:224-230]()

### Dataset Creation Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        USER_ACT["'Generate answer and CoT for Question #123'"]
    end
    
    subgraph "Code Entity Space"
        GEN_DS["generateDatasetForQuestion()"]
        GET_GA["getActiveGaPairsByFileId()"]
        COT_LOGIC["synthesizeCot()"]
        DB_CREATE["createDataset()"]
        OPT_COT["optimizeCot()"]
        LLM_COT["LLMClient.getResponseWithCOT()"]
    end
    
    USER_ACT --> GEN_DS
    GEN_DS --> GET_GA
    GEN_DS --> LLM_COT
    LLM_COT -- "No CoT" --> COT_LOGIC
    GEN_DS --> DB_CREATE
    DB_CREATE --> OPT_COT
```

Sources: [lib/services/datasets/index.js:69-212](), [lib/services/datasets/index.js:24-36](), [lib/services/datasets/index.js:48-58]()

## Request Utilities and File Processing

The backend relies on shared utilities for HTTP requests and file content extraction.

### Request Wrapper
The `lib/util/request.js` module provides a `request` function and a `withRetry` wrapper [lib/util/request.js:10-40](). This is used by client-side API callers like `lib/api/file.js` to interact with backend endpoints like `/api/projects/${projectId}/files` [lib/api/file.js:14-22]().

### File Processing
The `getContent` function in `lib/file/file-process/get-content.js` handles multi-format extraction:
- **DOCX**: Uses `mammoth` to convert to HTML, then `TurndownService` for Markdown conversion [lib/file/file-process/get-content.js:14-31]().
- **EPUB**: Uses `processEpub` to handle ebook formats [lib/file/file-process/get-content.js:33-37]().
- **TXT/MD**: Direct reading via `FileReader` [lib/file/file-process/get-content.js:39-47]().

Sources: [lib/util/request.js:1-72](), [lib/file/file-process/get-content.js:9-49](), [lib/api/file.js:1-67]()

---

# Page: LLM Integration System

# LLM Integration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/api/projects/[projectId]/playground/chat/route.js](app/api/projects/[projectId]/playground/chat/route.js)
- [app/api/projects/[projectId]/playground/chat/stream/route.js](app/api/projects/[projectId]/playground/chat/stream/route.js)
- [constant/model.js](constant/model.js)
- [lib/llm/core/index.js](lib/llm/core/index.js)
- [lib/llm/core/providers/alibailian.js](lib/llm/core/providers/alibailian.js)
- [lib/llm/core/providers/base.js](lib/llm/core/providers/base.js)
- [lib/llm/core/providers/ollama.js](lib/llm/core/providers/ollama.js)
- [lib/llm/core/providers/openai.js](lib/llm/core/providers/openai.js)

</details>



## Purpose and Scope

This document describes the LLM (Large Language Model) Integration System, which provides a unified abstraction layer for interacting with multiple LLM providers. The system enables Easy Dataset to generate questions, answers, and other AI-powered content using models from OpenAI, Ollama, ZhiPu, OpenRouter, and other providers without requiring code changes when switching between them.

For information about how LLMs are used in specific workflows (question generation, answer generation), see **3.1 Technology Stack** and **4.2 Question Generation**. For API endpoint documentation, see **7. API Reference**.

---

## System Architecture

### High-Level Component Structure

```mermaid
graph TB
    subgraph "Application Layer"
        UI["ModelSettings.js<br/>UI Component"]
        API_Chat["/api/projects/[projectId]/playground/chat/route.js"]
        API_Stream["/api/projects/[projectId]/playground/chat/stream/route.js"]
        Workflows["Feature Workflows<br/>Question/Answer Generation"]
    end
    
    subgraph "LLM Integration Core"
        LLMClient["LLMClient<br/>lib/llm/core/index.js"]
        BaseClient["BaseClient<br/>lib/llm/core/providers/base.js"]
        UsageLogger["usageLogger<br/>lib/llm/usageLogger.js"]
    end
    
    subgraph "Provider Implementations"
        OpenAIClient["OpenAIClient<br/>providers/openai.js"]
        OllamaClient["OllamaClient<br/>providers/ollama.js"]
        ZhiPuClient["ZhiPuClient<br/>providers/zhipu.js"]
        OpenRouterClient["OpenRouterClient<br/>providers/openrouter.js"]
        AlibailianClient["AlibailianClient<br/>providers/alibailian.js"]
        MiniMaxClient["MiniMaxClient<br/>providers/minimax.js"]
    end
    
    subgraph "External Services"
        OpenAI["OpenAI API<br/>api.openai.com"]
        Ollama["Ollama Local<br/>localhost:11434"]
        ZhiPu["ZhiPu AI<br/>bigmodel.cn"]
        Others["Other Providers<br/>SiliconFlow, DeepSeek, etc."]
    end
    
    subgraph "Configuration & Data"
        ModelConfig[("ModelConfig<br/>Database Table")]
        ProviderConfig["MODEL_PROVIDERS<br/>constant/model.js"]
    end
    
    UI --> API_Chat
    Workflows --> LLMClient
    API_Chat --> LLMClient
    API_Stream --> LLMClient
    
    LLMClient --> BaseClient
    LLMClient --> UsageLogger
    LLMClient --> ModelConfig
    
    BaseClient --> OpenAIClient
    BaseClient --> OllamaClient
    BaseClient --> ZhiPuClient
    BaseClient --> OpenRouterClient
    BaseClient --> AlibailianClient
    BaseClient --> MiniMaxClient
    
    OpenAIClient --> OpenAI
    OllamaClient --> Ollama
    ZhiPuClient --> ZhiPu
    OpenRouterClient --> Others
    AlibailianClient --> Others
    
    UI --> ProviderConfig
    UI --> ModelConfig
```

**Sources:** [lib/llm/core/index.js:9-14](), [lib/llm/core/providers/base.js:41-52](), [constant/model.js:1-83](), [app/api/projects/[projectId]/playground/chat/route.js:2-3](), [app/api/projects/[projectId]/playground/chat/stream/route.js:2-3]()

---

## Core Components

### LLMClient Class

The `LLMClient` class serves as the main entry point for all LLM interactions. It implements a factory pattern to create appropriate provider-specific clients based on configuration.

**Key Responsibilities:**
- Provider instantiation based on configuration.
- Unified API across all providers (OpenAI, Ollama, Zhipu, etc.).
- Request/response format normalization via `normalizeLlmText` [lib/llm/core/index.js:16-61]().
- Usage tracking and logging through `logLlmUsage` [lib/llm/core/index.js:170-180]().
- Chain-of-thought (COT) extraction using `extractThinkChain` and `extractAnswer`.

**Constructor Configuration:**

```mermaid
classDiagram
    class LLMClient {
        +constructor(config)
        +setProjectId(projectId)
        +chat(prompt, options)
        +chatStream(prompt, options)
        +chatStreamAPI(prompt, options)
        +getResponse(prompt, options)
        +getResponseWithCOT(prompt, options)
        +getVisionResponse(prompt, base64Image, mimeType)
        -_createClient(provider, config)
        -_handleEndpoint(provider, endpoint)
        -_callClientMethod(method, args)
        -config Object
        -client BaseClient
        -projectId string
    }
```

The `LLMClient` constructor accepts a configuration object with the following structure:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `providerId` | string | Provider identifier (e.g., 'openai', 'ollama') | 'openai' |
| `endpoint` | string | API endpoint URL | Provider-specific |
| `apiKey` | string | API authentication key | '' |
| `modelId` | string | Model identifier | '' |
| `temperature` | number | Sampling temperature (0-2) | 0.7 |
| `maxTokens` | number | Maximum tokens in response | 8192 |
| `topP` | number | Nucleus sampling parameter | 0.9 |
| `topK` | number | Top-K sampling parameter | (optional) |
| `projectId` | string | Project ID for usage tracking | null |

**Sources:** [lib/llm/core/index.js:63-93](), [constant/model.js:85-89]()

### Provider Abstraction Pattern

The system uses a mapping-based factory pattern to instantiate the correct provider client:

```mermaid
graph LR
    Config["config.providerId<br/>'openai'/'ollama'/etc"]
    Factory["_createClient()<br/>lib/llm/core/index.js:118-137"]
    Map["clientMap<br/>{ollama, openai, siliconflow, deepseek, zhipu, openrouter, alibailian, minimax}"]
    Client["Provider Instance<br/>extends BaseClient"]
    
    Config --> Factory
    Factory --> Map
    Map --> Client
```

The provider resolution logic [lib/llm/core/index.js:118-137]():

- Normalizes provider name to lowercase.
- Looks up provider in `clientMap`.
- Handles special cases (e.g., if a `custom` provider endpoint points to `open.bigmodel.cn`, it uses `ZhiPuClient`).
- Falls back to `OpenAIClient` for unknown providers to maintain compatibility with OpenAI-standard APIs.

**Sources:** [lib/llm/core/index.js:118-137]()

### BaseClient Abstract Class

All provider implementations extend `BaseClient`, which provides standard methods and Vercel AI SDK integration.

1. **Standard Methods:**
   - `chat(messages, options)`: Non-streaming generation using `generateText` [lib/llm/core/providers/base.js:57-73]().
   - `chatStream(messages, options)`: Streaming generation using `streamText` [lib/llm/core/providers/base.js:78-94]().
   - `chatStreamAPI(messages, options)`: Raw streaming API response with custom handling for `<think>` tags and reasoning content [lib/llm/core/providers/base.js:104-235]().

2. **Vercel AI SDK Integration:**

```mermaid
flowchart LR
    BaseClient["BaseClient.chat()"]
    GenerateText["generateText()<br/>from 'ai' SDK"]
    StreamText["streamText()<br/>from 'ai' SDK"]
    Model["_getModel() Result"]
    Response["Unified Response"]
    
    BaseClient --> GenerateText
    BaseClient --> StreamText
    Model --> GenerateText
    Model --> StreamText
    GenerateText --> Response
    StreamText --> Response
```

**Sources:** [lib/llm/core/providers/base.js:1-102]()

---

## Supported LLM Providers

The system supports multiple providers defined in `MODEL_PROVIDERS` [constant/model.js:1-83]():

| Provider ID | Provider Name | Default Endpoint |
|-------------|---------------|------------------|
| `ollama` | Ollama | `http://127.0.0.1:11434/api` |
| `openai` | OpenAI | `https://api.openai.com/v1/` |
| `siliconcloud`| 硅基流动 | `https://api.siliconflow.cn/v1/` |
| `deepseek` | DeepSeek | `https://api.deepseek.com/v1/` |
| `zhipu` | 智谱AI | `https://open.bigmodel.cn/api/paas/v4/` |
| `alibailian` | 阿里云百炼 | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| `minimax` | MiniMax | `https://api.minimax.io/v1` |

**Sources:** [constant/model.js:1-83]()

---

## API Integration Points

### Chat Endpoint Architecture

The playground chat endpoint uses `LLMClient` to process requests.

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant API as "/api/projects/[projectId]/playground/chat"
    participant DB as "SQLite (ModelConfig)"
    participant LLMClient as "LLMClient Instance"
    participant Provider as "BaseClient Implementation"
    
    Client->>API: POST {model, messages}
    API->>DB: getModelConfigById(model.id)
    DB-->>API: resolvedModel
    API->>LLMClient: new LLMClient(resolvedModel)
    API->>LLMClient: getResponseWithCOT(formattedMessages)
    LLMClient->>Provider: chat(messages, options)
    Provider-->>LLMClient: {answer, cot}
    LLMClient-->>API: response
    API-->>Client: JSON {response}
```

**Sources:** [app/api/projects/[projectId]/playground/chat/route.js:31-99](), [app/api/projects/[projectId]/playground/chat/route.js:5-29]()

### Streaming Endpoint

The streaming endpoint [app/api/projects/[projectId]/playground/chat/stream/route.js:33-89]() uses `chatStreamAPI` to return a native streaming response, allowing for real-time interaction in the UI.

**Sources:** [app/api/projects/[projectId]/playground/chat/stream/route.js:33-89](), [lib/llm/core/index.js:210-217]()

---

## Usage Tracking and Logging

The system tracks token consumption and latency for every LLM call.

```mermaid
flowchart LR
    Call["_callClientMethod()"]
    Timer["createLatencyTimer()"]
    Execute["Execute API Method"]
    Usage["extractTokenUsage(response)"]
    Logger["logLlmUsage()"]
    
    Call --> Timer
    Timer --> Execute
    Execute --> Usage
    Usage --> Logger
    
    subgraph "Usage Data"
        inputTokens
        outputTokens
        latency
        status
        errorMessage
    end
    
    Logger --> inputTokens
```

**Key Implementation Details:**
- **Latency:** Measured using `createLatencyTimer` [lib/llm/core/index.js:150]().
- **Tokens:** Extracted using `extractTokenUsage` for non-streaming calls [lib/llm/core/index.js:167-168]().
- **Persistence:** Logged asynchronously via `logLlmUsage` to the database for the monitoring dashboard [lib/llm/core/index.js:170-180]().

**Sources:** [lib/llm/core/index.js:149-181](), [lib/llm/core/index.js:8]()

---

## Provider-Specific Implementation Details

### Ollama Integration

The `OllamaClient` handles local model interactions and custom streaming logic for Ollama's `/api/chat` endpoint.

- **Model Discovery:** Implements `getModels()` by fetching from `${endpoint}/tags` [lib/llm/core/providers/ollama.js:21-37]().
- **Streaming:** Manually parses the Ollama JSON stream to handle `thinking` (reasoning) and `content` fields, wrapping reasoning in `<think>` tags [lib/llm/core/providers/ollama.js:87-180]().

**Sources:** [lib/llm/core/providers/ollama.js:4-197]()

### OpenAI and Compatibility

The `BaseClient` includes logic to detect official OpenAI endpoints and adjust parameters accordingly.

- **OpenAI Detection:** Uses `isOfficialOpenAIEndpoint` to check the hostname [lib/llm/core/providers/base.js:3-18]().
- **Model Adjustments:** For models starting with `gpt-4`, `gpt-5`, or `o1`, it uses `maxCompletionTokens` and sets `temperature: 1` [lib/llm/core/providers/base.js:20-27](), [lib/llm/core/providers/base.js:64-65]().

**Sources:** [lib/llm/core/providers/base.js:3-73]()

### Alibaba Cloud (Alibailian) Integration

The `AlibailianClient` provides specialized support for Qwen models.

- **Vision Support:** Implements `_formatMessagesForVision` to handle standard OpenAI-formatted image payloads [lib/llm/core/providers/alibailian.js:87-134]().
- **Thinking Mode:** Supports the `enable_thinking` parameter for advanced reasoning models [lib/llm/core/providers/alibailian.js:39]().

**Sources:** [lib/llm/core/providers/alibailian.js:9-137]()

---

# Page: Desktop Application (Electron)

# Desktop Application (Electron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/images/[imageId]/route.js](app/api/projects/[projectId]/images/[imageId]/route.js)
- [app/api/projects/[projectId]/images/next-unanswered/route.js](app/api/projects/[projectId]/images/next-unanswered/route.js)
- [app/api/projects/[projectId]/images/pdf-convert/route.js](app/api/projects/[projectId]/images/pdf-convert/route.js)
- [components/UpdateChecker.js](components/UpdateChecker.js)
- [electron/loading.html](electron/loading.html)
- [electron/main.js](electron/main.js)
- [electron/modules/cache.js](electron/modules/cache.js)
- [electron/modules/database.js](electron/modules/database.js)
- [electron/modules/db-updater.js](electron/modules/db-updater.js)
- [electron/modules/ipc-handlers.js](electron/modules/ipc-handlers.js)
- [electron/modules/logger.js](electron/modules/logger.js)
- [electron/modules/menu.js](electron/modules/menu.js)
- [electron/modules/server.js](electron/modules/server.js)
- [electron/modules/updater.js](electron/modules/updater.js)
- [electron/modules/window-manager.js](electron/modules/window-manager.js)
- [electron/preload.js](electron/preload.js)
- [electron/util.js](electron/util.js)
- [lib/db/base.js](lib/db/base.js)
- [lib/db/texts.js](lib/db/texts.js)
- [lib/util/logger.js](lib/util/logger.js)

</details>



This document describes the Electron-based desktop application wrapper that packages Easy Dataset as a standalone native application. The Electron wrapper embeds the Next.js web application and provides desktop-specific features such as auto-updates, native menus, and platform-specific file storage paths.

---

## Architecture Overview

The Electron application follows the standard multi-process architecture with a main process, renderer process, and preload script acting as a secure bridge between them.

### Process Architecture

```mermaid
graph TB
    subgraph "Main Process (Node.js)"
        MainEntry["electron/main.js<br/>Application Entry Point"]
        WindowMgr["electron/modules/window-manager.js<br/>BrowserWindow Management"]
        ServerMgr["electron/modules/server.js<br/>Next.js Server Control"]
        UpdaterMgr["electron/modules/updater.js<br/>Auto-update Logic"]
        DBMgr["electron/modules/database.js<br/>Database Initialization"]
        DBUpdater["electron/modules/db-updater.js<br/>SQL Migration Runner"]
        IpcHandlers["electron/modules/ipc-handlers.js<br/>IPC Communication"]
    end
    
    subgraph "Preload Script (Sandboxed Node.js)"
        Preload["electron/preload.js<br/>contextBridge API"]
    end
    
    subgraph "Renderer Process (Browser)"
        NextApp["Next.js Application<br/>React Components"]
        UpdateUI["components/UpdateChecker.js<br/>Update UI Component"]
        ElectronAPI["window.electron API<br/>Exposed to Frontend"]
    end
    
    subgraph "External Resources"
        NextServer["Next.js Server<br/>localhost:1717"]
        SQLiteDB["SQLite Database<br/>app.userData/local-db/db.sqlite"]
        FileStorage["File Storage<br/>app.userData/local-db/"]
        GitHubReleases["GitHub Releases<br/>Update Distribution"]
    end
    
    MainEntry --> WindowMgr
    MainEntry --> ServerMgr
    MainEntry --> UpdaterMgr
    MainEntry --> DBMgr
    MainEntry --> IpcHandlers
    
    DBMgr --> DBUpdater
    WindowMgr --> Preload
    Preload --> ElectronAPI
    ElectronAPI --> NextApp
    ElectronAPI --> UpdateUI
    
    ServerMgr --> NextServer
    NextApp -.loads from.-> NextServer
    
    DBUpdater --> SQLiteDB
    NextApp -.accesses.-> FileStorage
    
    UpdateUI -.IPC calls.-> IpcHandlers
    IpcHandlers -.controls.-> UpdaterMgr
    UpdaterMgr -.checks.-> GitHubReleases
```

**Sources:** [electron/main.js:1-9](), [electron/preload.js:1-68](), [components/UpdateChecker.js:18-71](), [electron/modules/db-updater.js:127-171]()

---

## Application Lifecycle

### Initialization Sequence

The main process orchestrates a multi-step initialization when the application starts:

```mermaid
sequenceDiagram
    participant User
    participant MainProcess as "electron/main.js"
    participant Database as "electron/modules/database.js"
    participant DBUpdater as "electron/modules/db-updater.js"
    participant ServerMgr as "electron/modules/server.js"
    participant WindowMgr as "electron/modules/window-manager.js"
    participant BrowserWindow as "BrowserWindow"
    
    User->>MainProcess: Launch Application
    MainProcess->>MainProcess: app.whenReady()
    
    MainProcess->>Database: initializeDatabase(app)
    Database->>DBUpdater: updateDatabase(userDataPath, ...)
    DBUpdater->>DBUpdater: getSqlsToExecute(userSqlConfig, appSqlConfig)
    DBUpdater->>DBUpdater: executeSql(dbUrl, sql)
    DBUpdater-->>MainProcess: Database Ready
    
    MainProcess->>WindowMgr: createWindow(isDev, port)
    WindowMgr->>BrowserWindow: new BrowserWindow()
    
    alt Production Mode
        MainProcess->>ServerMgr: startNextServer(port, app)
        ServerMgr->>ServerMgr: next({dev: false})
        ServerMgr-->>MainProcess: appUrl (http://localhost:1717)
    end
    
    MainProcess->>WindowMgr: loadAppUrl(appUrl)
    BrowserWindow-->>User: Application Window Displayed
```

**Sources:** [electron/main.js:17-65](), [electron/modules/db-updater.js:127-171](), [electron/modules/server.js:69-151]()

The initialization process follows these steps:

1. **Logging Setup**: Initializes file-based logging via `setupLogging` [electron/main.js:20]().
2. **Database Initialization**: Prepares the SQLite database. It calls `updateDatabase` which checks for pending SQL migrations in `sql.json` and executes them via `PrismaClient` [electron/modules/db-updater.js:127-150]().
3. **Window Creation**: Creates the main `BrowserWindow` with security settings [electron/main.js:30]().
4. **Server Start**: In production, launches the embedded Next.js server via `startNextServer` [electron/modules/server.js:69](). This function checks if port 1717 is busy before starting [electron/modules/server.js:101-105]().
5. **Auto-updater**: Configures `electron-updater` and schedules a check after 10 seconds [electron/main.js:46-56]().

---

## Embedded Next.js Server

In production mode, the Electron application embeds a Next.js server to handle API routes and SSR.

The `startNextServer` function [electron/modules/server.js:69-151]():
- Redirects Next.js logs to a file in the user's log directory (`userData/logs/nextjs-*.log`) [electron/modules/server.js:73-78]().
- Uses `next({dev: false})` to initialize the production server [electron/modules/server.js:111-127]().
- Creates an HTTP server that passes requests to the Next.js request handler [electron/modules/server.js:132-136]().

---

## Database and File Storage

### Path Resolution Strategy

The application uses a unified strategy to determine data storage paths across main and renderer processes in `getDbDirectory` [lib/db/base.js:8-42]().

| Context | Strategy | Code Entity |
| :--- | :--- | :--- |
| **Main Process** | Uses Electron `app.getPath('userData')` | [lib/db/base.js:28-37]() |
| **Renderer Process** | Uses `window.electron.getUserDataPath()` via preload | [lib/db/base.js:16-24]() |
| **Resource Path** | Checks for `root-path.txt` in `process.resourcesPath` | [lib/db/base.js:9-14]() |
| **Fallback** | Defaults to `process.cwd()/local-db` | [lib/db/base.js:40-41]() |

### Database Migrations

Unlike standard Prisma migrations, the Electron app uses a custom `updateDatabase` mechanism [electron/modules/db-updater.js:127-171]():
- **SQL Configuration**: Reads `sql.json` from the app resources and compares it with the user's local `sql.json` [electron/modules/db-updater.js:46-85]().
- **Execution**: Identifies missing SQL statements and executes them using `prisma.$executeRawUnsafe(statement)` [electron/modules/db-updater.js:13-37]().
- **Tracking**: Updates the local `sql.json` in the user data directory to record executed versions [electron/modules/db-updater.js:158-159]().

---

## IPC Communication and Preload

The `preload.js` script [electron/preload.js:1-74]() exposes a secure `electron` object to the renderer process.

| API Namespace | Method | Description |
| :--- | :--- | :--- |
| `electron` | `getAppVersion()` | Invokes `get-app-version` in main process [electron/preload.js:6]() |
| `electron` | `getUserDataPath()` | Sync call to get user data directory [electron/preload.js:17-24]() |
| `electron.updater` | `checkForUpdates()` | Triggers update check via IPC [electron/preload.js:29]() |
| `electron.updater` | `onDownloadProgress(cb)` | Listens for `download-progress` events [electron/preload.js:56-60]() |

---

## Auto-Updater System

The `UpdateChecker` component [components/UpdateChecker.js:6-236]() provides the user interface for the update system.

- **Initialization**: Checks for updates 5 seconds after mounting [components/UpdateChecker.js:115-117]().
- **Monitoring**: Sets up listeners for `update-available`, `update-error`, and `download-progress` [components/UpdateChecker.js:74-128]().
- **Progress Tracking**: Displays a `LinearProgress` bar when `downloadProgress` is updated [components/UpdateChecker.js:193-200]().
- **Execution**: Provides a button to call `window.electron.updater.installUpdate()` which triggers the main process to restart and install [components/UpdateChecker.js:62-71]().

---

## Desktop-Specific Features

### Logging
The application implements a custom logger [lib/util/logger.js:1-66]() that:
- Detects the Electron environment [lib/util/logger.js:2]().
- Sends log messages to the main process via `ipcRenderer.send('log', ...)` [lib/util/logger.js:45-48]().
- Formats errors and objects into readable strings [lib/util/logger.js:4-40]().

### File Operations
Desktop-specific file operations are handled in `lib/db/base.js` and `lib/db/texts.js`:
- **Atomic Writes**: `writeJsonFile` uses a temporary file strategy to prevent corruption during crashes [lib/db/base.js:80-108]().
- **File Cleanup**: `deleteFile` removes original Markdown files, associated TOC JSONs, and extracted text chunks from the local filesystem [lib/db/texts.js:37-85]().

**Sources:** [lib/util/logger.js:1-66](), [lib/db/base.js:80-108](), [lib/db/texts.js:37-85]()

---

# Page: Core Workflows

# Core Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/projects/[projectId]/datasets/page.js](app/projects/[projectId]/datasets/page.js)
- [app/projects/[projectId]/text-split/page.js](app/projects/[projectId]/text-split/page.js)
- [lib/services/tasks/answer-generation.js](lib/services/tasks/answer-generation.js)
- [lib/services/tasks/data-cleaning.js](lib/services/tasks/data-cleaning.js)
- [lib/services/tasks/image-question-generation.js](lib/services/tasks/image-question-generation.js)
- [lib/services/tasks/index.js](lib/services/tasks/index.js)
- [lib/services/tasks/multi-turn-generation.js](lib/services/tasks/multi-turn-generation.js)
- [lib/services/tasks/question-generation.js](lib/services/tasks/question-generation.js)
- [lib/services/tasks/recovery.js](lib/services/tasks/recovery.js)
- [locales/en/translation.json](locales/en/translation.json)
- [locales/zh-CN/translation.json](locales/zh-CN/translation.json)

</details>



This document describes the primary user workflows and data processing pipelines in Easy Dataset, from initial file upload through final dataset export. These workflows represent the end-to-end process of creating fine-tuning datasets for Large Language Models.

For detailed information about the database schema that supports these workflows, see [Database Schema](#3.2). For UI components that implement these workflows, see [User Interface Guide](#5). For API endpoints, see [API Reference](#7).

---

## Overview of Core Workflows

Easy Dataset implements a multi-stage pipeline for dataset creation. Most stages are handled by the `processTask` dispatcher [lib/services/tasks/index.js:28-89](), which routes background tasks to specific processors.

```mermaid
graph LR
    A["Stage 1:<br/>File Upload"] --> B["Stage 2:<br/>Text Processing"]
    B --> C["Stage 3:<br/>Question Generation"]
    C --> D["Stage 4:<br/>Answer Generation"]
    D --> E["Stage 5:<br/>Dataset Management"]
    E --> F["Stage 6:<br/>Export"]
    
    B -.optional.-> G["Domain Tree<br/>Generation"]
    C -.optional.-> H["GA Pair<br/>Expansion"]
    D -.optional.-> I["Multi-turn<br/>Conversations"]
    E -.optional.-> J["AI Optimization"]
```

Each stage can be executed independently or as part of an automated pipeline via background tasks managed in `lib/services/tasks/`. The system supports both interactive (UI-driven) and batch (background task) processing modes.

**Sources:** [lib/services/tasks/index.js:28-89](), [app/projects/[projectId]/text-split/page.js:42-215](), [app/projects/[projectId]/datasets/page.js:25-250]()

---

## File Upload & Processing Workflow

### Upload Process

The file upload workflow begins at the `text-split` page and processes documents through several stages. Once uploaded, files are processed by `processFileProcessingTask` [lib/services/tasks/index.js:51-53]().

```mermaid
flowchart TB
    User["User Action"] --> Upload["FileUploader.js<br/>handleFileSelect()"]
    Upload --> Validate["File Validation<br/>checkMaxSize()"]
    Validate --> PDFCheck{"PDF File?"}
    
    PDFCheck -->|Yes| PDFDialog["PdfSettings<br/>Select Strategy"]
    PDFCheck -->|No| DirectUpload["handleUploadSuccess()"]
    
    PDFDialog --> Strategy{"Strategy"}
    Strategy -->|default| DirectUpload
    Strategy -->|minerU| MinerU["MinerU API/Local"]
    Strategy -->|vision| VisionModel["Custom Vision Model"]
    
    DirectUpload --> API["POST /api/projects/[projectId]/files"]
    
    API --> SaveFile["writeFile()"]
    SaveFile --> DomainTree{"Domain Tree Action"}
    
    DomainTree -->|rebuild| AutoBuild["handleFileProcessing()<br/>action='rebuild'"]
    DomainTree -->|revise| Revise["handleFileProcessing()<br/>action='revise'"]
    
    AutoBuild --> Split["Text Splitting"]
    Revise --> Split
    
    Split --> Chunks["Chunks Created"]
```

**Key Components:**

- **`FileUploader`** [app/projects/[projectId]/text-split/page.js:25](): Main upload component integration.
- **`PdfSettings`** [app/projects/[projectId]/text-split/page.js:28](): Strategy selection for PDF processing including MinerU and Vision options.
- **`handleFileProcessing`** [app/projects/[projectId]/text-split/page.js:137](): Orchestrates the transition from upload to chunking and domain tree updates.

**Sources:** [app/projects/[projectId]/text-split/page.js:25-208](), [lib/services/tasks/index.js:51-53](), [locales/en/translation.json:87-92]()

### Text Splitting Strategies

After upload, files are split into chunks using strategies defined in project settings [locales/en/translation.json:52-64]().

| Strategy | Type | Use Case |
|----------|------|----------|
| `splitTypeMarkdown` | Structural | Markdown documents with clear headings [locales/en/translation.json:53]() |
| `splitTypeRecursive` | Delimiter | Complex documents with custom separators [locales/en/translation.json:55]() |
| `splitTypeText` | Fixed Char | Plain text files [locales/en/translation.json:57]() |
| `splitTypeToken` | Fixed Token | Token-aware splitting for LLM context limits [locales/en/translation.json:59]() |
| `splitTypeCode` | Intelligent | Programming language syntax-aware splitting [locales/en/translation.json:61]() |

**Processing Flow:**

The UI triggers splitting via `handleFileProcessing` [app/projects/[projectId]/text-split/page.js:137](), which eventually calls the `processFileProcessingTask` background service [lib/services/tasks/index.js:51]().

**Sources:** [locales/en/translation.json:48-75](), [app/projects/[projectId]/text-split/page.js:137-142](), [lib/services/tasks/index.js:51-53]()

---

## Question Generation Workflow

### Question Generation Methods

Questions are generated asynchronously via `processQuestionGenerationTask` [lib/services/tasks/question-generation.js:24-150]().

```mermaid
graph TB
    Start["Question Generation Entry Points"] --> Method1["Batch Generation from Chunks"]
    Start --> Method2["Auto-generate Background Task"]
    Start --> Method3["Image-based Generation"]
    
    Method1 --> Hook["useQuestionGeneration"]
    Hook --> Task["Create Task: 'question-generation'"]
    
    Method2 --> Service["processQuestionGenerationTask"]
    Service --> Parallel["processInParallel()"]
    
    Parallel --> GA{"GA Expansion?"}
    GA -->|Yes| GAPair["generateQuestionsForChunkWithGA()"]
    GA -->|No| Std["Standard Generation"]
    
    Method3 --> ImageService["processImageQuestionGenerationTask"]
    ImageService --> ImageGen["imageService.generateQuestionsForImage()"]
```

**Key Services:**

- **`processQuestionGenerationTask`** [lib/services/tasks/question-generation.js:24](): The core background processor for text chunks.
- **`processImageQuestionGenerationTask`** [lib/services/tasks/image-question-generation.js:18](): Specialized processor for generating questions from images.
- **`generateQuestionsForChunkWithGA`** [lib/services/tasks/question-generation.js:93](): Expands questions using Genre-Audience pairs if enabled.

**Sources:** [lib/services/tasks/question-generation.js:24-150](), [lib/services/tasks/image-question-generation.js:18-167](), [app/projects/[projectId]/text-split/page.js:134]()

---

## Answer Generation & Dataset Creation Workflow

### Answer Generation Workflow

Once questions exist, the system generates answers using the `processAnswerGenerationTask` [lib/services/tasks/answer-generation.js:20-155]().

```mermaid
sequenceDiagram
    participant UI as datasets/page.js
    participant Task as processAnswerGenerationTask
    participant Service as datasetService
    participant LLM as LLM Client
    participant DB as Questions Table

    UI->>Task: Trigger Batch Generation
    Task->>DB: findMany(answered: false)
    loop Parallel Processing
        Task->>Service: generateDatasetForQuestion()
        Service->>LLM: Generate Answer + COT
        LLM-->>Service: Result
        Service->>DB: update(answered: true)
    end
    Task-->>UI: Task Completed
```

**Key Components:**

- **`processAnswerGenerationTask`** [lib/services/tasks/answer-generation.js:20](): Queries `Questions` where `answered: false` [lib/services/tasks/answer-generation.js:40]() and processes them in parallel based on `concurrencyLimit` [lib/services/tasks/answer-generation.js:58]().
- **`datasetService.generateDatasetForQuestion`** [lib/services/tasks/answer-generation.js:86](): The service responsible for the actual LLM call and saving the result to the `Datasets` table.

**Sources:** [lib/services/tasks/answer-generation.js:20-155](), [lib/services/tasks/index.js:54-56]()

### Multi-turn Conversation Generation

Multi-turn datasets are created via `processMultiTurnGenerationTask` [lib/services/tasks/multi-turn-generation.js:21-186]().

- **Configuration:** Uses settings like `multiTurnRounds`, `roleA`, and `roleB` [lib/services/tasks/multi-turn-generation.js:90-98]().
- **Process:** Filters questions that do not yet have a conversation [lib/services/tasks/multi-turn-generation.js:65](), then uses `generateMultiTurnConversation` to simulate a dialogue [lib/services/tasks/multi-turn-generation.js:117]().

**Sources:** [lib/services/tasks/multi-turn-generation.js:21-186](), [locales/en/translation.json:112-122]()

---

## Dataset Management & Optimization Workflow

### Management & Filtering

The `DatasetsPage` [app/projects/[projectId]/datasets/page.js:25]() provides the interface for managing generated data.

- **Filtering:** Uses `useDatasetFilters` [app/projects/[projectId]/datasets/page.js:45]() to filter by `status`, `hasCot`, `scoreRange`, and `customTag`.
- **Search:** Supports searching across `question`, `answer`, `cot`, and `note` fields [app/projects/[projectId]/datasets/page.js:126-153]().

**Sources:** [app/projects/[projectId]/datasets/page.js:25-176](), [locales/en/translation.json:626-660]()

---

## Export & Publishing Workflow

### Export Process

Datasets are exported through the `useDatasetExport` hook [app/projects/[projectId]/datasets/page.js:16]().

- **Formats:** Supports Alpaca, ShareGPT, and Custom formats [locales/en/translation.json:519-586]().
- **Llama Factory:** Integration allows generating configuration for the Llama Factory training framework [locales/en/translation.json:551-557]().
- **HuggingFace:** Supports direct publishing to the HuggingFace Hub [locales/en/translation.json:558-570]().

**Sources:** [app/projects/[projectId]/datasets/page.js:7-16](), [locales/en/translation.json:519-587]()

---

## Task Recovery System

Easy Dataset includes a recovery mechanism to handle tasks interrupted by system restarts.

- **`recoverPendingTasks`** [lib/services/tasks/recovery.js:18-85](): Executed on module load, it searches for tasks with `status: 0` (processing) [lib/services/tasks/recovery.js:32]() and restarts the appropriate background processor for question or answer generation [lib/services/tasks/recovery.js:49-60]().

**Sources:** [lib/services/tasks/recovery.js:18-85]()

---

## Child Pages

For more technical details on each stage, refer to the following:
- [File Upload & Text Processing](#4.1)
- [Question Generation](#4.2)
- [Dataset Creation & Management](#4.3)
- [Export & Publishing](#4.4)
- [Image & Multimodal Datasets](#4.5)

---

# Page: File Upload & Text Processing

# File Upload & Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/batch-generateGA/route.js](app/api/projects/[projectId]/batch-generateGA/route.js)
- [app/api/projects/[projectId]/chunks/[chunkId]/questions/route.js](app/api/projects/[projectId]/chunks/[chunkId]/questions/route.js)
- [app/api/projects/[projectId]/datasets/optimize/route.js](app/api/projects/[projectId]/datasets/optimize/route.js)
- [app/api/projects/[projectId]/files/route.js](app/api/projects/[projectId]/files/route.js)
- [app/api/projects/[projectId]/generate-questions/route.js](app/api/projects/[projectId]/generate-questions/route.js)
- [app/api/projects/[projectId]/split/route.js](app/api/projects/[projectId]/split/route.js)
- [components/text-split/ChunkCard.js](components/text-split/ChunkCard.js)
- [components/text-split/ChunkFilterDialog.js](components/text-split/ChunkFilterDialog.js)
- [components/text-split/ChunkList.js](components/text-split/ChunkList.js)
- [components/text-split/ChunkListHeader.js](components/text-split/ChunkListHeader.js)
- [components/text-split/FileUploader.js](components/text-split/FileUploader.js)
- [components/text-split/components/FileList.js](components/text-split/components/FileList.js)
- [components/text-split/components/UploadArea.js](components/text-split/components/UploadArea.js)
- [lib/db/chunks.js](lib/db/chunks.js)
- [lib/db/fileToDb.js](lib/db/fileToDb.js)
- [lib/file/split-markdown/core/parser.js](lib/file/split-markdown/core/parser.js)
- [lib/file/split-markdown/core/splitter.js](lib/file/split-markdown/core/splitter.js)
- [lib/file/split-markdown/core/summary.js](lib/file/split-markdown/core/summary.js)
- [lib/file/split-markdown/core/toc.js](lib/file/split-markdown/core/toc.js)
- [lib/file/split-markdown/index.js](lib/file/split-markdown/index.js)
- [lib/file/split-markdown/output/fileWriter.js](lib/file/split-markdown/output/fileWriter.js)
- [lib/file/split-markdown/output/formatter.js](lib/file/split-markdown/output/formatter.js)
- [lib/file/split-markdown/utils/common.js](lib/file/split-markdown/utils/common.js)

</details>



This document details the file upload system, text splitting strategies, PDF processing options, and chunk creation within Easy Dataset. It covers how files are uploaded, validated, processed using various strategies, split into text chunks, and stored in the database.

For information about question generation from chunks, see [Question Generation (4.2)](). For chunk management interface details, see [Text Splitting & Chunk Management (5.3)]().

## File Upload System

The file upload system provides drag-and-drop functionality and supports multiple document formats. The `FileUploader` component [components/text-split/FileUploader.js:19-31]() orchestrates the upload process, including file validation, format conversion, and processing strategy selection.

### Upload Components Architecture

```mermaid
graph TB
    Page["app/projects/[projectId]/text-split/page.js"] --> FileUploader["FileUploader (components/text-split/FileUploader.js)"]
    
    FileUploader --> UploadArea["UploadArea (components/text-split/components/UploadArea.js)"]
    FileUploader --> FileList["FileList (components/text-split/components/FileList.js)"]
    FileUploader --> PdfDialog["PdfProcessingDialog (components/text-split/components/PdfProcessingDialog.js)"]
    FileUploader --> DomainTreeDialog["DomainTreeActionDialog (components/text-split/components/DomainTreeActionDialog.js)"]
    
    UploadArea --> Validation["File Validation (lib/file/file-process.js)"]
    Validation --> ContentExtract["getContent() Format conversion"]
    ContentExtract --> APIUpload["POST /api/projects/[projectId]/files/route.js"]
    APIUpload --> TaskCreation["createUploadFileInfo() (lib/db/upload-files.js)"]
```

Sources: [components/text-split/FileUploader.js:19-52](), [components/text-split/components/FileList.js:49-61](), [app/api/projects/[projectId]/files/route.js:154-171]()

### File Upload Workflow

```mermaid
sequenceDiagram
    participant User
    participant UploadArea as "UploadArea.js"
    participant FileUploader as "FileUploader.js"
    participant Validation as "file-process.js"
    participant API as "api/projects/[projectId]/files/route.js"
    participant DB as "upload-files.js"
    
    User->>UploadArea: Select/drop files
    UploadArea->>FileUploader: handleFileSelect(event)
    FileUploader->>Validation: checkMaxSize(selectedFiles)
    FileUploader->>Validation: checkInvalidFiles(selectedFiles)
    Validation-->>FileUploader: Valid files
    
    FileUploader->>FileUploader: setPdfFiles(pdfs)
    FileUploader->>User: Show PdfProcessingDialog
    User->>FileUploader: Select PDF strategy
    
    FileUploader->>FileUploader: Show DomainTreeActionDialog
    User->>FileUploader: Select domain tree action
    
    FileUploader->>FileUploader: handleStartUpload(domainTreeAction)
    
    loop For each file
        FileUploader->>Validation: getContent(file)
        Validation-->>FileUploader: {fileContent, fileName}
        FileUploader->>API: POST /api/projects/[projectId]/files
        API->>DB: createUploadFileInfo()
        DB-->>API: {fileId, fileName}
        API-->>FileUploader: Upload success
    end
    
    FileUploader->>FileUploader: onUploadSuccess(uploadedFileInfos, pdfFiles, domainTreeActionType)
```

Sources: [components/text-split/FileUploader.js:120-136](), [components/text-split/FileUploader.js:187-208](), [app/api/projects/[projectId]/files/route.js:154-212]()

### File Validation

The system performs multi-stage validation before processing files:

| Validation Stage | Function | Check |
|------------------|----------|-------|
| Size Check | `checkMaxSize()` | Max 50MB per file [lib/file/file-process.js]() |
| Format Check | `checkInvalidFiles()` | Supported: `.md`, `.txt`, `.docx`, `.pdf`, `.epub` [components/text-split/components/UploadArea.js:142-142]() |
| Content Validation | `getContent()` | Format-specific content extraction [components/text-split/FileUploader.js:192-192]() |

Sources: [components/text-split/FileUploader.js:123-126](), [lib/file/file-process.js]()

## PDF Processing Strategies

PDF files require special handling. The `PdfProcessingDialog` allows users to choose between built-in and external parsing engines. Strategy selection is handled by `handleRadioChange` in the uploader [components/text-split/FileUploader.js:60-79]().

### PDF Strategy Selection

```mermaid
graph TD
    PDFDetected["PDF files detected"] --> ShowDialog["PdfProcessingDialog opens"]
    
    ShowDialog --> Strategy1["Default Strategy (default)"]
    ShowDialog --> Strategy2["MinerU API (mineru)"]
    ShowDialog --> Strategy3["MinerU Local (mineru-local)"]
    ShowDialog --> Strategy4["Vision Model (vision)"]
    
    Strategy1 --> Proceed["setPdfStrategy('default')"]
    Strategy2 --> Toast1["toast.success(mineruSelected)"]
    Strategy3 --> Toast2["toast.success(mineruLocalSelected)"]
    Strategy4 --> SelectModel["Select from visionModels[]"]
    
    Toast1 --> Proceed
    Toast2 --> Proceed
    SelectModel --> Proceed
```

Sources: [components/text-split/FileUploader.js:60-79](), [components/text-split/FileUploader.js:131-135]()

### PDF Processing Strategy Details

| Strategy | Behavior |
|----------|----------|
| **Default** | Standard text extraction from PDF layers [components/text-split/FileUploader.js:77-78]() |
| **MinerU API** | Advanced parsing via MinerU cloud service [components/text-split/FileUploader.js:64-65]() |
| **MinerU Local** | Parsing via a locally deployed MinerU instance [components/text-split/FileUploader.js:66-67]() |
| **Vision** | OCR and layout analysis using a vision-capable LLM [components/text-split/FileUploader.js:68-75]() |

## Text Splitting Strategies

After content extraction, text is split into chunks. The process is initiated via the `/api/projects/[projectId]/split` endpoint [app/api/projects/[projectId]/split/route.js:8-13]().

### Text Splitter Implementation

The core logic is orchestrated by `splitProjectFile` [app/api/projects/[projectId]/split/route.js:29-29](), which generates both a Table of Contents (TOC) and the text chunks.

```mermaid
graph LR
    SplitRequest["POST /api/projects/[projectId]/split/route.js"] --> SplitFunc["splitProjectFile() (lib/file/text-splitter.js)"]
    SplitFunc --> Process["Split logic & TOC generation"]
    
    Process --> DomainTree["handleDomainTree() (lib/util/domain-tree.js)"]
    DomainTree --> DB_Tags["batchSaveTags() (lib/db/tags.js)"]
    
    Process --> DB_Chunks["saveChunks() (lib/db/chunks.js)"]
```

Sources: [app/api/projects/[projectId]/split/route.js:8-45](), [lib/file/text-splitter.js]()

### Splitting Logic and Domain Tree Integration
When files are split, the system can perform different actions on the project's domain tree:
- **rebuild**: Completely recreates the domain tree based on the new content [app/api/projects/[projectId]/split/route.js:13-13]().
- **keep**: Maintains the existing domain tree structure [app/api/projects/[projectId]/split/route.js:47-47]().
- **update**: Integrates new file content into the existing tree.

## Chunk Management

Chunks are managed via the `ChunkList` [components/text-split/ChunkList.js:27-40]() and `ChunkCard` [components/text-split/ChunkCard.js:73-85]() components.

### Chunk Operations

| Operation | Implementation | Logic |
|-----------|----------------|----------|
| **View** | `handleViewChunk` | Fetches full chunk data from `/api/projects/[projectId]/chunks/[chunkId]` [components/text-split/ChunkList.js:132-145]() |
| **Edit** | `handleEditChunk` | Updates content via `updateChunkContent` in DB [lib/db/chunks.js:249-262]() |
| **Delete** | `handleConfirmDelete` | Deletes chunk and associated questions via `deleteChunkById` [lib/db/chunks.js:84-93]() |
| **Batch Edit** | `handleBatchEdit` | Calls `/api/projects/[projectId]/chunks/batch-edit` [components/text-split/ChunkList.js:201-224]() |

### Chunk Filtering and Sorting

The `ChunkList` provides advanced filtering capabilities:
- **Keyword Search**: Filters by `contentKeyword` [components/text-split/ChunkList.js:91-96]().
- **Size Range**: Filters chunks by character length [components/text-split/ChunkList.js:98-101]().
- **Status**: Filters by whether the chunk has associated questions (`hasQuestions`) [components/text-split/ChunkList.js:103-108]().
- **Sorting**: Chunks are sorted primarily by `fileId` and secondarily by the part number extracted from the name (e.g., `part-1`, `part-2`) [components/text-split/ChunkList.js:69-87]().

## Data Flow: File to Dataset

```mermaid
sequenceDiagram
    participant UI as "FileList.js / ChunkList.js"
    participant API as "Next.js API Routes"
    participant LLM as "LLM Integration (LLMClient)"
    participant DB as "SQLite (Prisma)"

    UI->>API: POST /api/projects/[projectId]/split
    API->>DB: saveChunks() (lib/db/chunks.js)
    
    UI->>API: POST /api/projects/[projectId]/chunks/[chunkId]/questions
    API->>LLM: generateQuestionsForChunkWithGA()
    LLM-->>API: Generated JSON Questions
    API->>DB: saveQuestions()
    
    UI->>API: POST /api/projects/[projectId]/datasets/optimize
    API->>LLM: getNewAnswerPrompt()
    LLM-->>API: Optimized Answer/CoT
    API->>DB: updateDataset() (lib/db/datasets.js)
```

Sources: [app/api/projects/[projectId]/split/route.js:8-55](), [app/api/projects/[projectId]/chunks/[chunkId]/questions/route.js:7-43](), [app/api/projects/[projectId]/datasets/optimize/route.js:10-84]()

## API Endpoints Summary

### File Management
- `GET /api/projects/[projectId]/files`: List project files with pagination and search [app/api/projects/[projectId]/files/route.js:23-51]().
- `POST /api/projects/[projectId]/files`: Upload a single file (Markdown/PDF) [app/api/projects/[projectId]/files/route.js:154-212]().
- `DELETE /api/projects/[projectId]/files`: Delete a file and associated TOC, optionally updating the domain tree [app/api/projects/[projectId]/files/route.js:54-151]().

### Text Processing
- `POST /api/projects/[projectId]/split`: Split specific files into chunks and handle domain tree updates [app/api/projects/[projectId]/split/route.js:8-60]().
- `GET /api/projects/[projectId]/split`: Retrieve all chunks and tags for a project [app/api/projects/[projectId]/split/route.js:63-88]().
- `POST /api/projects/[projectId]/generate-questions`: Batch generate questions for multiple chunks, with optional GA expansion [app/api/projects/[projectId]/generate-questions/route.js:8-126]().

Sources: [app/api/projects/[projectId]/files/route.js](), [app/api/projects/[projectId]/split/route.js](), [app/api/projects/[projectId]/generate-questions/route.js]()

---

# Page: Question Generation

# Question Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/distill/questions/by-tag/route.js](app/api/projects/[projectId]/distill/questions/by-tag/route.js)
- [app/api/projects/[projectId]/distill/tags/all/route.js](app/api/projects/[projectId]/distill/tags/all/route.js)
- [app/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js](app/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js)
- [app/api/projects/[projectId]/questions/route.js](app/api/projects/[projectId]/questions/route.js)
- [app/api/projects/[projectId]/questions/tree/route.js](app/api/projects/[projectId]/questions/tree/route.js)
- [app/projects/[projectId]/questions/components/QuestionEditDialog.js](app/projects/[projectId]/questions/components/QuestionEditDialog.js)
- [app/projects/[projectId]/questions/hooks/useQuestionEdit.js](app/projects/[projectId]/questions/hooks/useQuestionEdit.js)
- [app/projects/[projectId]/questions/page.js](app/projects/[projectId]/questions/page.js)
- [app/projects/[projectId]/settings/page.js](app/projects/[projectId]/settings/page.js)
- [app/projects/[projectId]/text-split/useChunks.js](app/projects/[projectId]/text-split/useChunks.js)
- [app/projects/[projectId]/text-split/useQuestionGeneration.js](app/projects/[projectId]/text-split/useQuestionGeneration.js)
- [components/common/MessageAlert.js](components/common/MessageAlert.js)
- [components/mga/GaPairsIndicator.js](components/mga/GaPairsIndicator.js)
- [components/mga/GaPairsManager.js](components/mga/GaPairsManager.js)
- [components/questions/QuestionListView.js](components/questions/QuestionListView.js)
- [components/questions/QuestionTreeView.js](components/questions/QuestionTreeView.js)
- [components/settings/BasicSettings.js](components/settings/BasicSettings.js)
- [components/text-split/LoadingBackdrop.js](components/text-split/LoadingBackdrop.js)
- [components/text-split/PdfSettings.js](components/text-split/PdfSettings.js)
- [hooks/useSnackbar.js](hooks/useSnackbar.js)
- [lib/db/questions.js](lib/db/questions.js)
- [lib/llm/prompts/addLabel.js](lib/llm/prompts/addLabel.js)
- [lib/llm/prompts/answer.js](lib/llm/prompts/answer.js)
- [lib/llm/prompts/label.js](lib/llm/prompts/label.js)
- [lib/llm/prompts/newAnswer.js](lib/llm/prompts/newAnswer.js)
- [lib/llm/prompts/optimizeCot.js](lib/llm/prompts/optimizeCot.js)
- [lib/llm/prompts/question.js](lib/llm/prompts/question.js)
- [lib/services/ga/ga-generation.js](lib/services/ga/ga-generation.js)
- [lib/services/ga/ga-pairs.js](lib/services/ga/ga-pairs.js)

</details>



**Purpose**: This document describes the question generation system, which transforms text chunks into training questions that can later be answered to create datasets. It covers the generation process, template system, GA pair expansion, and question management interfaces.

**Scope**: This page focuses on generating and managing questions. For information about generating answers to questions and creating datasets, see [Dataset Creation & Management](#4.3). For the initial text splitting that creates chunks, see [File Upload & Text Processing](#4.1). For question template configuration, see [Custom Prompts](#6.3).

---

## Overview

Question generation is the third stage in the Easy Dataset pipeline. After files are uploaded and split into chunks, the system uses LLM providers to generate relevant training questions based on chunk content. These questions become the foundation for creating question-answer datasets for LLM fine-tuning.

The system supports multiple generation strategies:
- **Individual generation** - Generate questions for a single chunk.
- **Batch generation** - Generate questions for multiple chunks automatically.
- **Template-based generation** - Use predefined templates to control question patterns.
- **GA pair expansion** - Create diverse questions using Genre-Audience contexts.

**Sources**: [app/projects/[projectId]/questions/page.js:29-142](), [lib/db/questions.js:1-74]()

---

## Question Generation Workflow

The following diagram illustrates the complete question generation process, bridging the UI components to the database entities.

### Question Data Flow Diagram

```mermaid
flowchart TD
    subgraph "Natural Language Space (UI)"
        ChunkList["Chunk List View<br/>(TextSplit Page)"]
        GenBtn["Generate Questions Button"]
        GAPairToggle["Enable GA Expansion"]
    end
    
    subgraph "Code Entity Space (System)"
        UseQGen["useQuestionGeneration.js<br/>handleGenerateQuestions()"]
        TaskRoute["/api/projects/:id/tasks<br/>(POST)"]
        QRoute["/api/projects/:id/chunks/:cid/questions<br/>(POST)"]
        PromptLoader["lib/llm/prompts/question.js<br/>QUESTION_PROMPT"]
    end
    
    subgraph "Storage Space (Database)"
        DBChunks[("db.chunks")]
        DBQuestions[("db.questions")]
        DBGAPairs[("db.gaPairs")]
    end
    
    ChunkList --> GenBtn
    GenBtn --> UseQGen
    UseQGen -->|Single Chunk| QRoute
    UseQGen -->|Multiple Chunks| TaskRoute
    
    QRoute --> PromptLoader
    PromptLoader -->|Include GA| DBGAPairs
    
    QRoute -->|saveQuestions| DBQuestions
    TaskRoute -->|Background Worker| DBQuestions
    DBChunks --> QRoute
```

**Sources**: [app/projects/[projectId]/text-split/useQuestionGeneration.js:30-106](), [app/api/projects/[projectId]/questions/route.js:63-92](), [lib/llm/prompts/question.js:3-50]()

---

## Generation Methods

### Individual Chunk Generation

Generate questions for a specific text chunk through the API. The `handleGenerateQuestions` function in `useQuestionGeneration.js` handles the logic for switching between immediate API calls and background tasks.

**Endpoint**: `POST /api/projects/{projectId}/chunks/{chunkId}/questions`

**Logic**:
1. If only one `chunkId` is selected, the system makes a direct request to the chunk-specific question API [app/projects/[projectId]/text-split/useQuestionGeneration.js:41-55]().
2. The request includes `enableGaExpansion: true` by default to leverage diversity [app/projects/[projectId]/text-split/useQuestionGeneration.js:53]().

**Sources**: [app/projects/[projectId]/text-split/useQuestionGeneration.js:41-71](), [app/api/projects/[projectId]/questions/route.js:64-92]()

### Batch Generation

When multiple chunks are selected, the system creates a background task to prevent UI blocking and handle long-running LLM calls.

**Endpoint**: `POST /api/projects/{projectId}/tasks`

**Task Payload**:
```json
{
  "taskType": "question-generation",
  "modelInfo": selectedModelInfo,
  "language": "zh",
  "detail": "批量生成问题任务",
  "note": { "chunkIds": ["id1", "id2"] }
}
```

**Sources**: [app/projects/[projectId]/text-split/useQuestionGeneration.js:73-95]()

---

## Question Template System

The system uses templates to refine how questions and answers are generated. Templates are managed via the `useQuestionTemplates` hook.

### Template Structure
Templates are categorized by type (`single`, `multi`, `image`) and language. They allow users to inject specific constraints into the LLM prompts via `{{templatePrompt}}` and `{{outputFormatPrompt}}` placeholders in the master prompts.

**Sources**: [app/projects/[projectId]/questions/page.js:41-47](), [lib/llm/prompts/answer.js:111-122]()

### Master Prompt Integration
The `getAnswerPrompt` function retrieves the appropriate template and processes it into the final prompt sent to the LLM.

```javascript
export async function getAnswerPrompt(language, { text, question, questionTemplate }, projectId = null) {
  const { templatePrompt, outputFormatPrompt } = getQuestionTemplate(questionTemplate, language);
  // ... calls processPrompt to combine template with ANSWER_PROMPT
}
```

**Sources**: [lib/llm/prompts/answer.js:111-122]()

---

## Genre-Audience (GA) Pair Expansion

GA pairs provide specific "perspectives" for question generation, ensuring that the resulting dataset covers various tones and expertise levels.

### GA Logic Flow

```mermaid
sequenceDiagram
    participant UI as "GaPairsIndicator.js"
    participant Manager as "GaPairsManager.js"
    participant API as "/api/projects/:id/files/:fid/ga-pairs"
    participant Prompt as "lib/llm/prompts/question.js"
    
    UI->>API: GET (Check Status)
    API-->>UI: Return gaPairs[]
    
    UI->>Manager: Open Dialog
    Manager->>API: POST (Generate/Regenerate)
    API->>Prompt: Use GA_QUESTION_PROMPT
    Prompt-->>API: genreTitle, audienceTitle
    API->>Manager: Return new pairs
    Manager->>API: PUT (Save/Active Toggle)
```

**Implementation Details**:
- **Indicator**: `GaPairsIndicator` shows the count of active vs total pairs (e.g., "3/5 GA Pairs") [components/mga/GaPairsIndicator.js:120-128]().
- **Prompting**: When generating questions, the `GA_QUESTION_PROMPT` injects `{{genre}}` and `{{audience}}` into the system instructions to force the LLM into a specific persona [lib/llm/prompts/question.js:150-160]().

**Sources**: [components/mga/GaPairsIndicator.js:28-151](), [components/mga/GaPairsManager.js:99-188](), [lib/llm/prompts/question.js:150-175]()

---

## Question Management Interface

### Filtering and Search
The `getQuestions` function in the database layer supports complex filtering including:
- **Status**: Answered vs Unanswered [lib/db/questions.js:29]().
- **Search Match Mode**: "Match" (contains string) or "Not Match" (excludes string) [lib/db/questions.js:31-32]().
- **Source Type**: Filtering between text-based and image-based questions [lib/db/questions.js:34-35]().

**Sources**: [lib/db/questions.js:16-36]()

### Tree View Taxonomy
The `QuestionTreeView` organizes questions based on the domain labels generated during the "Domain Tree" phase.

- **Uncategorized**: Questions with no label or labels not present in the current project tags are grouped here [lib/db/questions.js:151-186]().
- **Lazy Loading**: Questions for specific tags are fetched only when the folder is expanded in the UI via `fetchTagQuestions` [components/questions/QuestionTreeView.js:200-238]().

**Sources**: [components/questions/QuestionTreeView.js:199-238](), [lib/db/questions.js:84-130]()

---

## Batch Answer Generation

Once questions are generated, users can batch generate answers (datasets).

### Dataset Generation Process
1. **Selection**: User selects questions in `QuestionListView` [components/questions/QuestionListView.js:194-217]().
2. **Execution**: `handleBatchGenerateAnswers` iterates through selected IDs.
3. **Single vs Multi-Turn**:
    - **Single-Turn**: Calls `generateSingleDataset` [components/questions/QuestionListView.js:63-82]().
    - **Multi-Turn**: Fetches project `multiTurnConfig` (rounds, roles, scenario) and calls the conversation API [components/questions/QuestionListView.js:84-159]().

**Sources**: [components/questions/QuestionListView.js:63-159](), [app/projects/[projectId]/questions/page.js:110-117]()

---

## Key Functions and Classes

| File Path | Function/Class | Role |
|-----------|----------------|------|
| `lib/db/questions.js` | `getQuestions` | Primary DB query for the list view with filters [lib/db/questions.js:16](). |
| `lib/db/questions.js` | `saveQuestions` | Bulk inserts generated questions into SQLite [lib/db/questions.js:6](). |
| `lib/llm/prompts/question.js` | `QUESTION_PROMPT` | The master prompt for turning text into JSON question arrays [lib/llm/prompts/question.js:3](). |
| `app/api/projects/[projectId]/questions/route.js` | `POST` | Endpoint for manual question creation and saving [app/api/projects/[projectId]/questions/route.js:64](). |
| `lib/llm/prompts/label.js` | `LABEL_PROMPT` | Prompt used to generate domain taxonomy from text [lib/llm/prompts/label.js:3](). |
| `lib/llm/prompts/addLabel.js` | `ADD_LABEL_PROMPT` | Prompt for matching specific questions to the generated label tree [lib/llm/prompts/addLabel.js:3](). |

**Sources**: [lib/db/questions.js:6-74](), [lib/llm/prompts/question.js:3-50](), [app/api/projects/[projectId]/questions/route.js:64-92](), [lib/llm/prompts/label.js:3-57](), [lib/llm/prompts/addLabel.js:3-57]()

---

# Page: Dataset Creation & Management

# Dataset Creation & Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/chunks/name/route.js](app/api/projects/[projectId]/chunks/name/route.js)
- [app/api/projects/[projectId]/datasets/[datasetId]/route.js](app/api/projects/[projectId]/datasets/[datasetId]/route.js)
- [app/api/projects/[projectId]/datasets/[datasetId]/token-count/route.js](app/api/projects/[projectId]/datasets/[datasetId]/token-count/route.js)
- [app/api/projects/[projectId]/datasets/route.js](app/api/projects/[projectId]/datasets/route.js)
- [app/projects/[projectId]/datasets/[datasetId]/page.js](app/projects/[projectId]/datasets/[datasetId]/page.js)
- [app/projects/[projectId]/datasets/[datasetId]/useDatasetDetails.js](app/projects/[projectId]/datasets/[datasetId]/useDatasetDetails.js)
- [app/projects/[projectId]/datasets/components/ActionBar.js](app/projects/[projectId]/datasets/components/ActionBar.js)
- [app/projects/[projectId]/datasets/components/DeleteConfirmDialog.js](app/projects/[projectId]/datasets/components/DeleteConfirmDialog.js)
- [app/projects/[projectId]/datasets/components/SearchBar.js](app/projects/[projectId]/datasets/components/SearchBar.js)
- [app/projects/[projectId]/datasets/hooks/useDatasetEvaluation.js](app/projects/[projectId]/datasets/hooks/useDatasetEvaluation.js)
- [app/projects/[projectId]/datasets/hooks/useDatasetFilters.js](app/projects/[projectId]/datasets/hooks/useDatasetFilters.js)
- [app/projects/[projectId]/multi-turn/components/FilterDialog.js](app/projects/[projectId]/multi-turn/components/FilterDialog.js)
- [app/projects/[projectId]/multi-turn/components/RatingChip.js](app/projects/[projectId]/multi-turn/components/RatingChip.js)
- [components/datasets/DatasetHeader.js](components/datasets/DatasetHeader.js)
- [components/datasets/DatasetMetadata.js](components/datasets/DatasetMetadata.js)
- [components/datasets/OptimizeDialog.js](components/datasets/OptimizeDialog.js)
- [lib/db/datasets.js](lib/db/datasets.js)
- [lib/llm/prompts/synthesizeCot.js](lib/llm/prompts/synthesizeCot.js)
- [lib/services/datasets/index.js](lib/services/datasets/index.js)
- [lib/services/models.js](lib/services/models.js)
- [lib/services/questions/index.js](lib/services/questions/index.js)

</details>



This document covers the technical implementation of dataset generation, refinement, and lifecycle management. The system transforms generated questions into structured training examples (Q&A pairs) with optional Chain-of-Thought (CoT) reasoning, providing features for manual review, AI-powered optimization, and quality control.

## Dataset Generation Workflow

The creation of a dataset entry is typically triggered for a specific question. This process involves context retrieval from the source text chunk and LLM interaction to generate a high-quality response.

### Generation Logic and Data Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        POST["app/api/projects/[projectId]/datasets/route.js: POST"]
        DS["datasetService.generateDatasetForQuestion"]
        LLM["LLMClient.getResponseWithCOT"]
        DB_C["createDataset (lib/db/datasets.js)"]
        SYN["synthesizeCot (lib/services/datasets/index.js)"]
        OPT["optimizeCot (lib/services/datasets/index.js)"]
    end

    subgraph "Natural Language Space"
        Q["Question Entity"]
        CTX["Chunk Content"]
        ANS["Generated Answer"]
        COT["Chain of Thought"]
    end

    Q --> POST
    POST --> DS
    DS --> LLM
    LLM --> ANS
    LLM --> COT
    
    ANS -- "If COT missing" --> SYN
    SYN --> COT
    
    ANS & COT --> DB_C
    DB_C -- "Async Refinement" --> OPT
```
Sources: [app/api/projects/[projectId]/datasets/route.js:16-37](), [lib/services/datasets/index.js:69-212]()

### Enhanced Answer Generation
The `datasetService` supports "MGA" (Multi-Genre-Audience) enhancement. If a question is linked to a `gaPairId`, the system retrieves the corresponding Genre and Audience descriptions to use an `enhancedAnswerPrompt` [lib/services/datasets/index.js:93-139](). This process ensures that the generated answer aligns with the specific persona and style defined in the active GA pair [lib/services/datasets/index.js:120-137]().

### Chain-of-Thought (CoT) Synthesis
If the primary LLM fails to return a CoT, the system attempts to "reverse engineer" the reasoning path using the `synthesizeCot` function [lib/services/datasets/index.js:39-58](). This uses a specialized prompt (`SYNTHESIZE_COT_PROMPT`) to reconstruct a logical path from the question and reference text to the already generated answer [lib/llm/prompts/synthesizeCot.js:3-43](). The synthesized CoT is designed to mimic a domain expert's internal monologue while adhering to a "Zero-Citation Principle" [lib/llm/prompts/synthesizeCot.js:35-42]().

## Dataset Management & Quality Control

The management interface allows for granular control over the generated data, including manual editing, status tracking, and AI-assisted optimization.

### Technical Implementation of the Details View
The dataset details page (`DatasetDetailsPage`) uses a custom hook `useDatasetDetails` to manage complex state, including token counting and navigation logic [app/projects/[projectId]/datasets/[datasetId]/page.js:17-60]().

| Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| **Token Counting** | Asynchronously fetches token counts for Answer/CoT | [app/projects/[projectId]/datasets/[datasetId]/useDatasetDetails.js:62-78]() |
| **Field Editing** | `EditableField` components for Q, A, and CoT | [app/projects/[projectId]/datasets/[datasetId]/page.js:105-150]() |
| **Status Update** | `PATCH` request to update `confirmed` boolean | [app/api/projects/[projectId]/datasets/route.js:147-193]() |
| **Metadata** | Support for `score` (0-5), `tags`, and `notes` | [app/api/projects/[projectId]/datasets/[datasetId]/route.js:56-97]() |

Sources: [app/projects/[projectId]/datasets/[datasetId]/useDatasetDetails.js:14-104](), [app/api/projects/[projectId]/datasets/[datasetId]/route.js:7-51]()

### Filtering and Pagination
The backend supports extensive filtering to help users identify high-quality or problematic data. The `getDatasetsByPagination` function handles complex `where` clauses in Prisma, supporting filters for CoT presence, distillation status, score ranges, and custom tags [lib/db/datasets.js:16-127]().

```mermaid
graph LR
    subgraph "Frontend: useDatasetFilters.js"
        UDF["useDatasetFilters"]
        LS["localStorage: datasets-filters-[projectId]"]
    end

    subgraph "Backend: lib/db/datasets.js"
        GP["getDatasetsByPagination"]
        WC["whereClause Construction"]
    end

    LS --> UDF
    UDF -- "API Request Params" --> GP
    GP --> WC
    WC -- "Filter by" --> F1["confirmed"]
    WC -- "Filter by" --> F2["hasCot"]
    WC -- "Filter by" --> F3["scoreRange"]
    WC -- "Filter by" --> F4["isDistill"]
    WC -- "Filter by" --> F5["customTag"]
```
Sources: [app/projects/[projectId]/datasets/hooks/useDatasetFilters.js:11-169](), [lib/db/datasets.js:32-103]()

## AI Optimization and Refinement

The system provides a mechanism to improve existing dataset entries using LLMs.

1.  **Optimize Dialog**: Users can trigger the `OptimizeDialog` to provide specific advice or instructions for improvement [components/datasets/OptimizeDialog.js:10-50]().
2.  **Service Layer Refinement**: The `optimizeCot` function takes the original question, answer, and existing CoT, then uses `getOptimizeCotPrompt` to generate a refined version which is then saved back to the database [lib/services/datasets/index.js:24-36]().
3.  **Automatic Optimization**: When a dataset is first created with a model-generated CoT, the system may trigger an asynchronous optimization pass to ensure the reasoning is rigorous and follows the "Zero-Citation Principle" [lib/services/datasets/index.js:189-192]().

Sources: [lib/services/datasets/index.js:24-36](), [lib/llm/prompts/synthesizeCot.js:34-42](), [components/datasets/OptimizeDialog.js:1-50]()

---

# Page: Export & Publishing

# Export & Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/config/route.js](app/api/projects/[projectId]/config/route.js)
- [app/api/projects/[projectId]/datasets/export/route.js](app/api/projects/[projectId]/datasets/export/route.js)
- [app/api/projects/[projectId]/datasets/import/route.js](app/api/projects/[projectId]/datasets/import/route.js)
- [app/api/projects/[projectId]/huggingface/upload/route.js](app/api/projects/[projectId]/huggingface/upload/route.js)
- [app/api/projects/[projectId]/llamaFactory/checkConfig/route.js](app/api/projects/[projectId]/llamaFactory/checkConfig/route.js)
- [app/api/projects/[projectId]/llamaFactory/generate/route.js](app/api/projects/[projectId]/llamaFactory/generate/route.js)
- [app/projects/[projectId]/datasets/hooks/useDatasetExport.js](app/projects/[projectId]/datasets/hooks/useDatasetExport.js)
- [components/ExportDatasetDialog.js](components/ExportDatasetDialog.js)
- [components/ExportProgressDialog.js](components/ExportProgressDialog.js)
- [components/datasets/ImportDatasetDialog.js](components/datasets/ImportDatasetDialog.js)
- [components/datasets/import/FieldMappingStep.js](components/datasets/import/FieldMappingStep.js)
- [components/datasets/import/FileUploadStep.js](components/datasets/import/FileUploadStep.js)
- [components/datasets/import/ImportProgressStep.js](components/datasets/import/ImportProgressStep.js)
- [components/distill/AutoDistillDialog.js](components/distill/AutoDistillDialog.js)
- [components/export/HuggingFaceTab.js](components/export/HuggingFaceTab.js)
- [components/export/LlamaFactoryTab.js](components/export/LlamaFactoryTab.js)
- [components/export/LocalExportTab.js](components/export/LocalExportTab.js)
- [lib/llm/common/prompt-loader.js](lib/llm/common/prompt-loader.js)
- [lib/llm/common/util.js](lib/llm/common/util.js)

</details>



This document describes the export and publishing system in Easy Dataset, which provides the final stage of the dataset creation workflow. The export system transforms generated QA pairs into standardized formats suitable for LLM fine-tuning and publishes them to various destinations including local files, Llama Factory projects, and HuggingFace Hub.

---

## Export Architecture Overview

The export system is organized into three primary pathways. All export operations share common configuration options but differ in their output destinations and file structures. A key feature of the export system is its **streaming capability**, which uses `WritableStream` and the `showSaveFilePicker` API to handle large datasets without memory overflow.

### Export System Components

```mermaid
graph TB
    subgraph "UI Layer"
        ExportDialog["ExportDatasetDialog<br/>(ExportDatasetDialog.js)"]
        LocalTab["LocalExportTab<br/>(export/LocalExportTab.js)"]
        LlamaTab["LlamaFactoryTab<br/>(export/LlamaFactoryTab.js)"]
        HFTab["HuggingFaceTab<br/>(export/HuggingFaceTab.js)"]
        ProgressUI["ExportProgressDialog<br/>(ExportProgressDialog.js)"]
    end
    
    subgraph "Logic & Hooks"
        useExport["useDatasetExport.js<br/>exportDatasetsStreaming()"]
    end
    
    subgraph "API Layer"
        ExportAPI["POST /api/projects/[projectId]/datasets/export"]
        LlamaGenAPI["POST /api/projects/[projectId]/llamaFactory/generate"]
        HFUploadAPI["POST /api/projects/[projectId]/huggingface/upload"]
    end
    
    subgraph "Data Layer"
        DB_Ops["getDatasetsBatch()<br/>getBalancedDatasetsByTagsBatch()"]
        Prisma["Prisma Client"]
        SQLiteDB[("db.sqlite")]
    end
    
    ExportDialog --> LocalTab
    ExportDialog --> LlamaTab
    ExportDialog --> HFTab
    
    LocalTab --> useExport
    useExport --> ExportAPI
    useExport --> ProgressUI
    
    LlamaTab --> LlamaGenAPI
    HFTab --> HFUploadAPI
    
    ExportAPI --> DB_Ops
    DB_Ops --> Prisma
    Prisma --> SQLiteDB
```

**Sources:** [components/ExportDatasetDialog.js:1-11](), [app/projects/[projectId]/datasets/hooks/useDatasetExport.js:7-11](), [app/api/projects/[projectId]/datasets/export/route.js:1-10]()

---

## Export Dialog State Management

The `ExportDatasetDialog` manages shared state across all export tabs. It initializes default field mappings based on the selected format (e.g., mapping `instruction` and `output` for Alpaca).

### Dialog State Structure

| State Variable | Type | Default | Purpose |
|----------------|------|---------|---------|
| `formatType` | string | `'alpaca'` | Format: alpaca, sharegpt, multilingual-thinking, custom |
| `systemPrompt` | string | `''` | System instruction for the model |
| `confirmedOnly` | boolean | `false` | Filter for human-verified data |
| `fileFormat` | string | `'json'` | json, jsonl, or csv |
| `includeCOT` | boolean | `true` | Include chain-of-thought reasoning |
| `customFields` | object | `{...}` | Custom key names for JSON/CSV exports |

**Sources:** [components/ExportDatasetDialog.js:13-30](), [components/ExportDatasetDialog.js:38-60]()

---

## Streaming Export & Balanced Sampling

To support massive datasets, the system implements a streaming export via the `useDatasetExport` hook. This avoids loading the entire dataset into browser memory.

### Streaming Flow
1. **File Handle:** Uses `window.showSaveFilePicker` to get a `WritableStream` [app/projects/[projectId]/datasets/hooks/useDatasetExport.js:41-53]().
2. **Batch Processing:** Fetches data in batches (default 1000 records) from `/api/projects/[projectId]/datasets/export` [app/projects/[projectId]/datasets/hooks/useDatasetExport.js:91-112]().
3. **Chunk Filling:** If `includeChunk` is enabled, it performs a secondary batch fetch to retrieve source text content for each QA pair [app/projects/[projectId]/datasets/hooks/useDatasetExport.js:116-135]().
4. **On-the-fly Formatting:** Converts each batch to the target format (JSON/JSONL/CSV) and writes it immediately to the file stream [app/projects/[projectId]/datasets/hooks/useDatasetExport.js:141-179]().

### Balanced Export Mode
The `LocalExportTab` allows users to fetch label statistics and configure a "balanced" export. This mode ensures specific labels are not over-represented. The backend uses `getBalancedDatasetsByTagsBatch` to fulfill these requests by sampling based on a provided `balanceConfig` [app/api/projects/[projectId]/datasets/export/route.js:83-91]().

**Sources:** [app/projects/[projectId]/datasets/hooks/useDatasetExport.js:11-37](), [components/export/LocalExportTab.js:191-216](), [app/api/projects/[projectId]/datasets/export/route.js:65-67]()

---

## Export Formats

### Alpaca Format
Maps data to `instruction`, `input`, and `output`. If COT is included, it is prepended to the output using `<think>` tags.
**Sources:** [app/api/projects/[projectId]/llamaFactory/generate/route.js:69-74](), [app/api/projects/[projectId]/huggingface/upload/route.js:129-142]()

### ShareGPT Format
Converts QA pairs into a `messages` array.
**Sources:** [app/api/projects/[projectId]/llamaFactory/generate/route.js:76-93](), [app/api/projects/[projectId]/huggingface/upload/route.js:143-165]()

### Multilingual-Thinking Format
A specialized format for reasoning models. It includes top-level fields like `reasoning_language`, `analysis` (the COT), and `final` (the answer), alongside a conversation history [app/api/projects/[projectId]/llamaFactory/generate/route.js:94-117]().

---

## Llama Factory Integration

Easy Dataset can generate the necessary configuration for the Llama Factory framework. It writes a `dataset_info.json` file and corresponding data files directly into the project's local directory.

### Generated Files
- `dataset_info.json`: Contains registration metadata for Llama Factory [app/api/projects/[projectId]/llamaFactory/generate/route.js:28-66]().
- `alpaca.json`, `sharegpt.json`, `multilingual-thinking.json`: The actual data files [app/api/projects/[projectId]/llamaFactory/generate/route.js:124-127]().

**Sources:** [app/api/projects/[projectId]/llamaFactory/generate/route.js:17-22](), [components/export/LlamaFactoryTab.js:65-95]()

---

## HuggingFace Hub Publishing

The `HuggingFaceTab` allows direct uploads to the HuggingFace Hub using the `@huggingface/hub` SDK.

### Publishing Workflow
1. **Token Retrieval:** Fetches the HF token from project configuration [components/export/HuggingFaceTab.js:50-67]().
2. **Validation:** Checks if the repository exists using `checkRepoAccess` [app/api/projects/[projectId]/huggingface/upload/route.js:72]().
3. **Repository Creation:** If the repo is missing, it creates a new one with the specified visibility (public/private) [app/api/projects/[projectId]/huggingface/upload/route.js:88-99]().
4. **Temporary Serialization:** Formats the dataset and writes it to a temporary system directory [app/api/projects/[projectId]/huggingface/upload/route.js:42-55]().
5. **Upload:** Uploads the data file and a generated `README.md` to the Hub [app/api/projects/[projectId]/huggingface/upload/route.js:102-105]().

**Sources:** [app/api/projects/[projectId]/huggingface/upload/route.js:10-125](), [components/export/HuggingFaceTab.js:70-116]()

---

## Progress Monitoring

During large exports, the `ExportProgressDialog` provides visual feedback. It calculates a completion percentage based on `processed` vs `total` counts and displays a circular progress indicator.

**Sources:** [components/ExportProgressDialog.js:10-13](), [components/ExportProgressDialog.js:41-67]()

---

## Dataset Import System

The application also supports importing existing datasets to facilitate migration and enhancement. The import workflow is handled by `ImportDatasetDialog.js` and split into several steps.

### Import Pipeline

```mermaid
graph LR
    subgraph "Import Process"
        Upload["FileUploadStep<br/>(FileUploadStep.js)"]
        Mapping["FieldMappingStep<br/>(FieldMappingStep.js)"]
        Progress["ImportProgressStep<br/>(ImportProgressStep.js)"]
    end

    subgraph "Data Transformation"
        CSV["parseCSV()"]
        ShareGPT["convertShareGPTToAlpaca()"]
        SmartMap["smartFieldMapping()"]
    end

    subgraph "Persistence"
        ImportAPI["POST /api/projects/[projectId]/datasets/import"]
    end

    Upload --> CSV
    CSV --> ShareGPT
    ShareGPT --> Mapping
    Mapping --> SmartMap
    SmartMap --> Progress
    Progress --> ImportAPI
```

### Key Import Features
- **Robust Parsing:** `FileUploadStep.js` implements `parseCSV` to handle multiline fields and quoted escapes [components/datasets/import/FileUploadStep.js:29-85]().
- **Format Conversion:** Automatically detects ShareGPT formats and converts them to an internal Alpaca-like structure for processing [components/datasets/import/FileUploadStep.js:122-161]().
- **Smart Mapping:** `FieldMappingStep.js` uses keyword-based heuristics (`smartFieldMapping`) to automatically align source columns (e.g., "query", "prompt") with target fields like "question" [components/datasets/import/FieldMappingStep.js:39-93]().
- **Batch Upload:** Data is uploaded in batches (default 500) to the backend to ensure stability during large imports [components/datasets/import/ImportProgressStep.js:83-142]().

**Sources:** [components/datasets/import/FileUploadStep.js:29-161](), [components/datasets/import/FieldMappingStep.js:39-93](), [components/datasets/import/ImportProgressStep.js:83-142]()

---

# Page: Image & Multimodal Datasets

# Image & Multimodal Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/image-datasets/[datasetId]/route.js](app/api/projects/[projectId]/image-datasets/[datasetId]/route.js)
- [app/api/projects/[projectId]/image-datasets/export-zip/route.js](app/api/projects/[projectId]/image-datasets/export-zip/route.js)
- [app/api/projects/[projectId]/image-datasets/export/route.js](app/api/projects/[projectId]/image-datasets/export/route.js)
- [app/api/projects/[projectId]/image-datasets/route.js](app/api/projects/[projectId]/image-datasets/route.js)
- [app/api/projects/[projectId]/image-datasets/tags/route.js](app/api/projects/[projectId]/image-datasets/tags/route.js)
- [app/api/projects/[projectId]/images/questions/route.js](app/api/projects/[projectId]/images/questions/route.js)
- [app/api/projects/[projectId]/images/route.js](app/api/projects/[projectId]/images/route.js)
- [app/api/projects/[projectId]/images/zip-import/route.js](app/api/projects/[projectId]/images/zip-import/route.js)
- [app/projects/[projectId]/image-datasets/[datasetId]/page.js](app/projects/[projectId]/image-datasets/[datasetId]/page.js)
- [app/projects/[projectId]/image-datasets/components/DatasetContent.js](app/projects/[projectId]/image-datasets/components/DatasetContent.js)
- [app/projects/[projectId]/image-datasets/hooks/useImageDatasetDetails.js](app/projects/[projectId]/image-datasets/hooks/useImageDatasetDetails.js)
- [app/projects/[projectId]/image-datasets/hooks/useImageDatasetExport.js](app/projects/[projectId]/image-datasets/hooks/useImageDatasetExport.js)
- [app/projects/[projectId]/images/components/DatasetDialog.js](app/projects/[projectId]/images/components/DatasetDialog.js)
- [app/projects/[projectId]/images/components/ImageFilters.js](app/projects/[projectId]/images/components/ImageFilters.js)
- [app/projects/[projectId]/images/components/ImageGrid.js](app/projects/[projectId]/images/components/ImageGrid.js)
- [app/projects/[projectId]/images/components/ImageList.js](app/projects/[projectId]/images/components/ImageList.js)
- [app/projects/[projectId]/images/components/ImportDialog.js](app/projects/[projectId]/images/components/ImportDialog.js)
- [app/projects/[projectId]/images/components/QuestionDialog.js](app/projects/[projectId]/images/components/QuestionDialog.js)
- [app/projects/[projectId]/images/components/annotation/AnnotationDialog.js](app/projects/[projectId]/images/components/annotation/AnnotationDialog.js)
- [app/projects/[projectId]/images/page.js](app/projects/[projectId]/images/page.js)
- [app/projects/[projectId]/images/styles/imageStyles.js](app/projects/[projectId]/images/styles/imageStyles.js)
- [lib/db/images.js](lib/db/images.js)
- [lib/llm/prompts/datasetEvaluation.js](lib/llm/prompts/datasetEvaluation.js)
- [lib/llm/prompts/imageQuestion.js](lib/llm/prompts/imageQuestion.js)
- [lib/services/images/index.js](lib/services/images/index.js)
- [lib/util/file.js](lib/util/file.js)

</details>



This section documents the end-to-end workflow for creating multimodal datasets, specifically focusing on image-based question generation and annotation. The system supports bulk image importing, AI-assisted question generation using vision models, manual annotation, and specialized export formats for multimodal LLM fine-tuning.

## Image Management Workflow

The image management system handles the lifecycle of visual assets from ingestion to dataset inclusion. Images are stored within the project's local directory structure and tracked in the database with metadata such as dimensions and file size.

### Import Mechanisms
The system provides three primary methods for importing images via the `ImportDialog` component:
1.  **Directory Import**: Scans local filesystem directories for image files (extensions: `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.webp`, `.svg`) [lib/services/images/index.js:194-205]().
2.  **PDF Conversion**: Extracts pages from PDF files and converts them into image assets [app/projects/[projectId]/images/components/ImportDialog.js:85-118]().
3.  **ZIP Import**: Unpacks compressed archives containing images directly into the project repository [app/projects/[projectId]/images/components/ImportDialog.js:129-162]().

### Data Flow: Image Ingestion
The following diagram illustrates how images move from the local filesystem into the application's database and storage.

**Image Ingestion Architecture**
```mermaid
graph TD
    subgraph "Frontend [app/projects/[projectId]/images/page.js]"
        UI["ImagesPage"] --> ID["ImportDialog"]
    end

    subgraph "API Layer"
        ID -- "POST /api/projects/{id}/images" --> IR["route.js (Images)"]
        ID -- "POST /api/projects/{id}/images/zip-import" --> ZR["route.js (ZIP)"]
    end

    subgraph "Service Layer [lib/services/images/index.js]"
        IR -- "importImagesFromDirectories()" --> IS["Image Service"]
        ZR -- "processZip()" --> IS
    end

    subgraph "Persistence"
        IS -- "fs.copyFile()" --> FS["Local FileSystem (Project/images/)"]
        IS -- "createImages()" --> DB["SQLite (Prisma images table)"]
    end
```
**Sources:** [app/projects/[projectId]/images/page.js:30-40](), [app/api/projects/[projectId]/images/route.js:32-45](), [lib/services/images/index.js:194-234](), [lib/db/images.js:204-239]()

---

## AI Question & Answer Generation

Easy Dataset leverages Multimodal LLMs (Vision Models) to automatically generate questions and answers based on uploaded images.

### Question Generation
The `generateQuestionsForImage` function orchestrates the process:
1.  Retrieves the image from the local path and converts it to a base64 string [lib/services/images/index.js:48-51]().
2.  Loads the `IMAGE_QUESTION_PROMPT` which instructs the LLM to act as an "Image Question Generation Expert" [lib/llm/prompts/imageQuestion.js:4-7]().
3.  Calls `llmClient.getVisionResponse()` to process the image and prompt [lib/services/images/index.js:61]().
4.  Parses the JSON output into a list of questions and saves them to the `questions` table, linked to the `imageId` [lib/services/images/index.js:64-83]().

### Answer Generation (Dataset Creation)
Once questions exist, the `generateDatasetForImage` function generates the ground-truth answers:
-   It uses the `IMAGE_ANSWER_PROMPT` to guide the model in answering a specific question based on the visual context [lib/services/images/index.js:140-141]().
-   The resulting Q&A pair is saved into the `imageDatasets` table [lib/services/images/index.js:160-168]().
-   The original question's status is updated to `answered: true` [lib/services/images/index.js:171]().

**Sources:** [lib/services/images/index.js:29-97](), [lib/services/images/index.js:108-186](), [lib/llm/prompts/imageQuestion.js:3-53]()

---

## Annotation & Quality Control

The annotation system allows users to manually refine AI-generated content or create Q&A pairs from scratch.

### Annotation Dialog
The `AnnotationDialog` (managed by the `useAnnotation` hook) provides a side-by-side view of the image and its associated questions [app/projects/[projectId]/images/page.js:122-135](). 
-   **Template Integration**: Users can select question templates (e.g., "Image Description", "Object Detection") which dictate the expected `answerType` (text, label, or custom format) [lib/services/images/index.js:133-147]().
-   **Navigation**: The system supports "Find Next" logic to quickly cycle through images that have unanswered questions [app/projects/[projectId]/images/page.js:112-120]().

### Image Dataset Management
The `ImageDatasets` page allows for bulk review and confirmation of generated pairs.
-   **Confirmation Workflow**: Using `useImageDatasetDetails`, users can mark datasets as `confirmed`. Confirmed datasets are typically the only ones included in final production exports [app/projects/[projectId]/image-datasets/hooks/useImageDatasetDetails.js:126-135]().
-   **Scoring**: Datasets can be evaluated by an LLM expert using the `DATASET_EVALUATION_PROMPT`, which scores based on Question Quality, Answer Quality, and Text/Image Relevance [lib/llm/prompts/datasetEvaluation.js:3-103]().

**Sources:** [app/projects/[projectId]/images/page.js:72-82](), [app/projects/[projectId]/image-datasets/hooks/useImageDatasetDetails.js:9-55](), [lib/llm/prompts/datasetEvaluation.js:3-15]()

---

## Dataset Export

The `useImageDatasetExport` hook handles the transformation of database records into standard multimodal training formats.

| Format | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Raw JSON** | Full database export | Includes `answerObj` for custom formats and optional `image_path` [app/projects/[projectId]/image-datasets/hooks/useImageDatasetExport.js:61-78](). |
| **Alpaca** | Instruction-following format | Maps question to `instruction` and answer to `output`. Adds `images` array [app/projects/[projectId]/image-datasets/hooks/useImageDatasetExport.js:79-93](). |
| **ShareGPT** | Conversation-style format | Creates a `messages` array with `role: user` (containing `image_url` and `text`) and `role: assistant` [app/projects/[projectId]/image-datasets/hooks/useImageDatasetExport.js:94-137](). |

### ZIP Export
Because multimodal datasets require both metadata (JSON) and binary assets (Images), the system provides a dedicated endpoint `/api/projects/[projectId]/image-datasets/export-zip`. This route:
1.  Filters for images used in the selected datasets (optionally `confirmedOnly`) [app/api/projects/[projectId]/image-datasets/export-zip/route.js:23-30]().
2.  Uses the `archiver` library to stream a ZIP file containing the relevant image files from the project directory [app/api/projects/[projectId]/image-datasets/export-zip/route.js:37-67]().

**Sources:** [app/projects/[projectId]/image-datasets/hooks/useImageDatasetExport.js:37-188](), [app/api/projects/[projectId]/image-datasets/export-zip/route.js:11-85]()

---

## Technical Entity Mapping

The following diagram maps high-level multimodal operations to their specific code implementations and database entities.

**Code Entity & Data Mapping**
```mermaid
graph LR
    subgraph "UI Components"
        IG["ImageGrid.js"]
        AD["AnnotationDialog.js"]
        DD["DatasetDialog.js"]
    end

    subgraph "Database Entities [Prisma]"
        I[("images table")]
        Q[("questions table")]
        IDB[("imageDatasets table")]
    end

    subgraph "Backend Logic"
        GQF["generateQuestionsForImage()"]
        GDF["generateDatasetForImage()"]
        GIP["getImageQuestionPrompt()"]
    end

    IG -- "Refers to" --> I
    AD -- "Updates" --> Q
    DD -- "Invokes" --> GDF
    GDF -- "Creates" --> IDB
    GQF -- "Uses" --> GIP
    GQF -- "Populates" --> Q
```
**Sources:** [lib/db/images.js:9-25](), [lib/services/images/index.js:29-30](), [lib/services/images/index.js:108-109](), [app/projects/[projectId]/images/page.js:27-33]()

---

# Page: User Interface Guide

# User Interface Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js](app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js)
- [app/projects/[projectId]/blind-test-tasks/components/ResultDetailList.js](app/projects/[projectId]/blind-test-tasks/components/ResultDetailList.js)
- [app/projects/[projectId]/eval-tasks/[taskId]/components/QuestionCard.js](app/projects/[projectId]/eval-tasks/[taskId]/components/QuestionCard.js)
- [app/projects/[projectId]/settings/components/PromptDetail.js](app/projects/[projectId]/settings/components/PromptDetail.js)
- [app/projects/[projectId]/tasks/page.js](app/projects/[projectId]/tasks/page.js)
- [components/Navbar/DesktopMenus.js](components/Navbar/DesktopMenus.js)
- [components/Navbar/MobileDrawer.js](components/Navbar/MobileDrawer.js)
- [components/Navbar/NavigationTabs.js](components/Navbar/NavigationTabs.js)
- [components/Navbar/index.js](components/Navbar/index.js)
- [components/TaskIcon.js](components/TaskIcon.js)
- [components/datasets/EditableField.js](components/datasets/EditableField.js)
- [components/tasks/TaskFilters.js](components/tasks/TaskFilters.js)
- [components/text-split/ChunkViewDialog.js](components/text-split/ChunkViewDialog.js)
- [components/text-split/DomainAnalysis.js](components/text-split/DomainAnalysis.js)
- [components/text-split/MarkdownViewDialog.js](components/text-split/MarkdownViewDialog.js)

</details>



This comprehensive guide covers all user-facing interfaces in Easy Dataset, documenting the components, interactions, and workflows that users encounter throughout the application. The UI is built with Material-UI (MUI) v5, Next.js 14 App Router, and React 18, providing a responsive and accessible experience across desktop and mobile devices.

The application supports internationalization (i18n) with English, Chinese, and Turkish languages and includes both light and dark theme modes [components/Navbar/index.js:35-36]().

For detailed information about specific interfaces, see the subsections:
- **Navigation & Project Management** ([Navigation & Project Management](#5.1)) - Project switching, navbar, and mobile drawer.
- **File Upload Interface** ([File Upload Interface](#5.2)) - Document upload, file list, and PDF processing.
- **Text Splitting & Chunk Management** ([Text Splitting & Chunk Management](#5.3)) - Chunk viewing, editing, and batch operations.
- **Question Management Interface** ([Question Management Interface](#5.4)) - Question lists, templates, and tree views.
- **Dataset Management Interface** ([Dataset Management Interface](#5.5)) - Dataset review, editing, and export.
- **Multi-Turn Conversation Interface** ([Multi-Turn Conversation Interface](#5.6)) - Multi-turn conversation list view and export.

## Application Structure Overview

Easy Dataset uses a project-centric interface where all features are accessed within a project context. The main entry point is the home page showing the project list, and each project provides access to a suite of data creation and management tools.

### Application Routes and Pages

The application follows this route structure:

| Route | Component | Purpose |
|-------|-----------|---------|
| `/` | `app/page.js` | Home page with project list |
| `/projects/[projectId]/text-split` | [components/Navbar/DesktopMenus.js:64]() | File upload and text processing |
| `/projects/[projectId]/images` | [components/Navbar/DesktopMenus.js:80]() | Image data source management |
| `/projects/[projectId]/datasets` | [components/Navbar/DesktopMenus.js:121]() | Single-turn dataset management |
| `/projects/[projectId]/multi-turn` | [components/Navbar/DesktopMenus.js:139]() | Multi-turn conversation management |
| `/projects/[projectId]/tasks` | [app/projects/[projectId]/tasks/page.js:13]() | Background task monitoring |
| `/projects/[projectId]/blind-test-tasks` | [components/Navbar/DesktopMenus.js:218]() | Side-by-side model comparison (Arena) |

### User Journey Flow

The following diagram maps user intent to specific code entities and routes:

```mermaid
flowchart TB
    Start["User Starts App"] --> Home["app/page.js<br/>(Project List)"]
    Home --> Create["CreateProjectDialog<br/>(POST /api/projects)"]
    
    subgraph "Project Workspace"
        Nav["components/Navbar/index.js<br/>(Navigation Hub)"]
        Source["app/projects/[id]/text-split/page.js<br/>(Ingest Data)"]
        QA["app/projects/[id]/questions/page.js<br/>(Manage Q&A)"]
        Data["app/projects/[id]/datasets/page.js<br/>(Final Dataset)"]
        Eval["app/projects/[id]/blind-test-tasks/page.js<br/>(Model Evaluation)"]
    end

    Home --> Nav
    Nav --> Source
    Source --> QA
    QA --> Data
    Nav --> Eval
```
Sources: [components/Navbar/index.js:30-36](), [components/Navbar/DesktopMenus.js:62-230](), [app/projects/[projectId]/tasks/page.js:13]()

## Main UI Components

### Navigation Components

The navigation system consists of three main components providing desktop and mobile experiences:

**Navbar Structure (Desktop):**
The `Navbar` component serves as the global header. It includes a `Logo`, `NavigationTabs` for primary routing, and `ActionButtons` for theme/language switching [components/Navbar/index.js:159-207]().

**Component Breakdown:**

| Component | File | Description |
|-----------|------|-------------|
| Logo | `components/Navbar/Logo.js` | Clickable logo linking to home page. |
| DesktopMenus | [components/Navbar/DesktopMenus.js:23]() | Hover menus for Data Source, Datasets, and Evaluation. |
| NavigationTabs | `components/Navbar/NavigationTabs.js` | Desktop tabs for quick switching between project modules. |
| MobileDrawer | [components/Navbar/MobileDrawer.js:44]() | Mobile slide-out navigation drawer with collapsed menus. |
| TaskIcon | [components/TaskIcon.js:18]() | Displays active background tasks and provides a quick-action menu for batch generation [components/TaskIcon.js:135-223](). |

**Mobile Navigation:**
The mobile interface uses a drawer that slides in from the left, providing expandable menu sections for Data Sources, Datasets, and Evaluation [components/Navbar/MobileDrawer.js:101-204]().

Sources: [components/Navbar/index.js:149-207](), [components/Navbar/DesktopMenus.js:36-172](), [components/Navbar/MobileDrawer.js:60-143](), [components/TaskIcon.js:181-223]()

### Background Task Monitoring

Users can monitor long-running operations (like question generation or PDF parsing) via the `TasksPage`. This page provides:
- **Global Progress**: A linear progress bar showing overall completion for active tasks [app/projects/[projectId]/tasks/page.js:152-160]().
- **Filtering**: Ability to filter tasks by status (Processing, Completed, Failed, Aborted) and type [app/projects/[projectId]/tasks/page.js:142-150]().
- **Task Management**: Actions to abort or delete specific background tasks [app/projects/[projectId]/tasks/page.js:78-114]().

Sources: [app/projects/[projectId]/tasks/page.js:25-28](), [components/tasks/TaskFilters.js:1-10]()

## Specialized Evaluation Interfaces

### Blind Test (Arena) Interface
The `BlindTestInProgress` component provides a side-by-side comparison interface for evaluating two models [app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js:35]().
- **Streaming Responses**: Real-time display of model outputs [app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js:168-182]().
- **Reasoning Display**: Support for visualizing `<think>` tags or reasoning processes [app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js:97-162]().
- **Voting**: Interface for users to vote "Left Better", "Right Better", "Both Good", or "Both Bad" [app/projects/[projectId]/blind-test-tasks/components/ResultDetailList.js:158-182]().

### Automated Evaluation Review
The `QuestionCard` component displays results from automated evaluation tasks, including:
- **Scoring**: Visual indicators for correct/incorrect answers [app/projects/[projectId]/eval-tasks/[taskId]/components/QuestionCard.js:142-144]().
- **Judge Feedback**: AI-generated reasoning for the assigned score [app/projects/[projectId]/eval-tasks/[taskId]/components/QuestionCard.js:121-137]().

Sources: [app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js:189-203](), [app/projects/[projectId]/eval-tasks/[taskId]/components/QuestionCard.js:31-43]()

## Common UI Patterns

### Data Editing and Visualization
- **EditableField**: A reusable component supporting Markdown preview, raw text editing, and AI-powered optimization [components/datasets/EditableField.js:95-108](). It includes character and token counts [components/datasets/EditableField.js:174-214]().
- **DomainAnalysis**: A tree-based interface for managing project taxonomies (tags) [components/text-split/DomainAnalysis.js:55-171]().
- **MarkdownViewDialog**: A dialog for viewing document content with a "Custom Split Mode" that allows users to manually define chunk boundaries by selecting text [components/text-split/MarkdownViewDialog.js:27-124]().

### Feedback and Notifications
- **Toasts**: Uses `sonner` for immediate feedback on actions like task creation or deletion [components/TaskIcon.js:109-116]().
- **Progress Indicators**: Integrated `CircularProgress` within task icons to indicate active background processing [components/TaskIcon.js:138-144]().

```mermaid
graph TD
    subgraph "UI Component Entities"
        Editable["EditableField.js"]
        TaskBtn["TaskIcon.js"]
        Markdown["MarkdownViewDialog.js"]
        Arena["BlindTestInProgress.js"]
    end

    subgraph "Logic & State"
        Jotai["lib/store.js (selectedModelInfoAtom)"]
        Hook["useFileProcessingStatus.js"]
        API["/api/projects/[id]/tasks"]
    end

    TaskBtn --> Jotai
    TaskBtn --> Hook
    TaskBtn --> API
    Arena --> Editable
```
Sources: [components/datasets/EditableField.js:23-90](), [components/text-split/DomainAnalysis.js:184-212](), [components/TaskIcon.js:25-26]()

---

# Page: Navigation & Project Management

# Navigation & Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/dataset-square/page.js](app/dataset-square/page.js)
- [app/page.js](app/page.js)
- [app/projects/[projectId]/layout.js](app/projects/[projectId]/layout.js)
- [app/projects/[projectId]/tasks/page.js](app/projects/[projectId]/tasks/page.js)
- [components/Navbar/DesktopMenus.js](components/Navbar/DesktopMenus.js)
- [components/Navbar/MobileDrawer.js](components/Navbar/MobileDrawer.js)
- [components/Navbar/NavigationTabs.js](components/Navbar/NavigationTabs.js)
- [components/Navbar/index.js](components/Navbar/index.js)
- [components/TaskIcon.js](components/TaskIcon.js)
- [components/home/ProjectCard.js](components/home/ProjectCard.js)
- [components/tasks/TaskFilters.js](components/tasks/TaskFilters.js)
- [lib/db/projects.js](lib/db/projects.js)

</details>



This document covers the navigation system and project management user interface in Easy Dataset. It details the `Navbar` component architecture, desktop menu system with hover interactions, mobile responsive drawer, project switching mechanism, and the route structure that organizes the application around projects.

For configuration of project settings (task settings, model config, prompts), see [Configuration & Settings](#6). For the project creation workflow and API operations, see [Project Management APIs](#7.5).

---

## Purpose and Scope

The navigation system provides users with:
- **Global navigation bar** displayed on all pages (home, project pages, dataset square)
- **Project-based routing** where all features are scoped to a specific project via `/projects/[projectId]/*` URLs
- **Responsive design** with desktop hover menus and mobile drawer
- **Project switching** to navigate between different projects without returning to home
- **Feature discovery** through organized menu hierarchies

---

## System Architecture

The navigation system is implemented through a combination of Next.js layout components and MUI-based navigation components.

### Navigation Component Hierarchy

```mermaid
graph TB
    subgraph "Pages"
        HomePage["app/page.js<br/>Home Page"]
        ProjectLayout["app/projects/[projectId]/layout.js<br/>ProjectLayout"]
        SquarePage["app/dataset-square/page.js<br/>Dataset Square"]
    end
    
    subgraph "Navigation Components"
        Navbar["components/Navbar/index.js<br/>Navbar Component"]
        Logo["components/Navbar/Logo.js"]
        NavigationTabs["components/Navbar/NavigationTabs.js"]
        DesktopMenus["components/Navbar/DesktopMenus.js"]
        MobileDrawer["components/Navbar/MobileDrawer.js"]
        ProjectSelector["components/Navbar/ContextBar.js<br/>(Project Selector)"]
        ActionButtons["components/Navbar/ActionButtons.js"]
    end
    
    subgraph "Navigation State"
        MenuState["menuState<br/>{type, anchorEl}"]
        DrawerState["drawerOpen<br/>boolean"]
        ExpandedState["expandedMenu<br/>string"]
        NavLoadingState["navLoading<br/>boolean"]
    end
    
    HomePage --> Navbar
    ProjectLayout --> Navbar
    SquarePage --> Navbar
    
    Navbar --> Logo
    Navbar --> NavigationTabs
    Navbar --> DesktopMenus
    Navbar --> MobileDrawer
    Navbar --> ProjectSelector
    Navbar --> ActionButtons
    
    Navbar --> MenuState
    Navbar --> DrawerState
    MobileDrawer --> ExpandedState
    Navbar --> NavLoadingState
    
    Logo --> HomeRoute["/"]
    NavigationTabs --> DesktopMenus
    DesktopMenus --> ProjectRoutes["/projects/:id/*"]
    MobileDrawer --> ProjectRoutes
    ProjectSelector --> ProjectRoutes
```

**Sources:** [app/projects/[projectId]/layout.js:11-125](), [app/page.js:1-153](), [app/dataset-square/page.js:1-201](), [components/Navbar/index.js:3-28](), [components/Navbar/NavigationTabs.js:1-140](), [components/Navbar/MobileDrawer.js:1-77]()

---

## ProjectLayout Component

The `ProjectLayout` component at [app/projects/[projectId]/layout.js:11-125]() is a client-side layout that wraps all project-specific pages. It serves as the data-loading boundary for project features.

### Layout Responsibilities

| Responsibility | Implementation |
|----------------|----------------|
| **Fetch Project Data** | Loads project list and current project details from API |
| **Validate Project Access** | Redirects to home if project not found or invalid |
| **Render Navigation** | Passes project data to `Navbar` component |
| **Provide Loading State** | Shows `CircularProgress` during data fetch |
| **Handle Errors** | Displays error UI with back-to-home button |
| **Initialize Model Config** | Fetches and sets model configurations via Jotai atoms |

### Project Data Loading Flow

```mermaid
sequenceDiagram
    participant User
    participant ProjectLayout
    participant ProjectsAPI as "/api/projects"
    participant ProjectAPI as "/api/projects/:projectId"
    participant ModelConfigAPI as "/api/projects/:projectId/model-config"
    participant Router as "Next.js Router"
    
    User->>ProjectLayout: Navigate to /projects/:projectId/*
    
    alt Invalid projectId
        ProjectLayout->>Router: Redirect to "/"
    else Valid projectId
        ProjectLayout->>ProjectsAPI: GET /api/projects
        ProjectsAPI-->>ProjectLayout: Return projects[]
        
        ProjectLayout->>ProjectAPI: GET /api/projects/:projectId
        
        alt Project Not Found
            ProjectAPI-->>ProjectLayout: 404 Response
            ProjectLayout->>Router: Redirect to "/"
        else Project Found
            ProjectAPI-->>ProjectLayout: Return project data
            ProjectLayout->>ModelConfigAPI: GET /api/projects/:projectId/model-config
            ModelConfigAPI-->>ProjectLayout: Return model configs
            ProjectLayout->>ProjectLayout: setModelConfigList(data)
            ProjectLayout->>ProjectLayout: setSelectedModelInfo(defaultModel)
            ProjectLayout->>User: Render Navbar + children
        end
    end
```

**Sources:** [app/projects/[projectId]/layout.js:22-68](), [app/projects/[projectId]/layout.js:70-77]()

### Key Implementation Details

The layout performs validation and redirects at [app/projects/[projectId]/layout.js:70-74]():
```javascript
useEffect(() => {
  if (!projectId || projectId === 'undefined') {
    router.push('/');
    return;
  }
  fetchData();
}, [projectId, router]);
```

On 404 response, it redirects at [app/projects/[projectId]/layout.js:38-42]():
```javascript
if (!projectResponse.ok) {
  if (projectResponse.status === 404) {
    router.push('/');
    return;
  }
  throw new Error('Failed to load project details');
}
```

Model configuration is synced to global state using `modelConfigListAtom` and `selectedModelInfoAtom` at [app/projects/[projectId]/layout.js:48-61]().

**Sources:** [app/projects/[projectId]/layout.js:8-9](), [app/projects/[projectId]/layout.js:48-61]()

---

## Desktop Navigation System

Desktop navigation uses hover-triggered dropdown menus organized into sections: Data Source, Data Distillation, Question Management, Dataset Management, Evaluation, and More.

### Desktop Menu Structure

```mermaid
graph LR
    subgraph "Desktop Navbar"
        Logo["Logo<br/>(click → home)"]
        DataSourceBtn["Data Source Tab"]
        DistillLink["Distill Tab"]
        QuestionsLink["Questions Tab"]
        DatasetBtn["Dataset Tab"]
        EvalBtn["Evaluation Tab"]
        MoreBtn["More Tab"]
        TaskIcon["TaskIcon.js"]
    end
    
    subgraph "Source Menu"
        TextSplit["/text-split"]
        Images["/images"]
    end
    
    subgraph "Dataset Menu"
        SingleTurn["/datasets"]
        MultiTurn["/multi-turn"]
        ImageQA["/image-datasets"]
    end

    subgraph "Evaluation Menu"
        EvalDatasets["/eval-datasets"]
        EvalTasks["/eval-tasks"]
    end
    
    DataSourceBtn -.hover.-> TextSplit
    DataSourceBtn -.hover.-> Images
    DatasetBtn -.hover.-> SingleTurn
    DatasetBtn -.hover.-> MultiTurn
    DatasetBtn -.hover.-> ImageQA
    EvalBtn -.hover.-> EvalDatasets
    EvalBtn -.hover.-> EvalTasks

    DistillLink --> "/distill"
    QuestionsLink --> "/questions"
```

**Sources:** [components/Navbar/DesktopMenus.js:62-200](), [components/Navbar/NavigationTabs.js:58-135]()

### Menu Interaction Pattern

The `DesktopMenus` component implements hover-based menus using MUI's `Menu` component. The `NavigationTabs` component defines the triggers.

| Menu Type | Trigger | Items | Routes |
|-----------|---------|-------|--------|
| **Data Source** | Hover on "Data Source" | Text Split, Images | `/text-split`, `/images` |
| **Dataset Management** | Hover on "Dataset" | Single-turn, Multi-turn, Image QA | `/datasets`, `/multi-turn`, `/image-datasets` |
| **Evaluation** | Hover on "Evaluation" | Eval Datasets, Eval Tasks | `/eval-datasets`, `/eval-tasks` |

**Sources:** [components/Navbar/DesktopMenus.js:62-172](), [components/Navbar/NavigationTabs.js:68-132]()

---

## Mobile Navigation System

Mobile devices use a slide-in drawer (`MobileDrawer.js`) with collapsible sections.

### Mobile Drawer Implementation

The mobile drawer uses MUI's `Collapse` component for expandable sections. State management at [components/Navbar/MobileDrawer.js:101-115]():

```javascript
<ListItemButton onClick={() => toggleMobileSubmenu('source')}>
  <ListItemIcon><DescriptionOutlinedIcon /></ListItemIcon>
  <ListItemText primary={t('common.dataSource')} />
  {expandedMenu === 'source' ? <ExpandLessIcon /> : <ExpandMoreIcon />}
</ListItemButton>
<Collapse in={expandedMenu === 'source'}>
  {/* Submenu items */}
</Collapse>
```

**Sources:** [components/Navbar/MobileDrawer.js:101-143](), [components/Navbar/MobileDrawer.js:178-231]()

---

## Project Management Interface

### Home Page Project List

The home page at [app/page.js:14-153]() displays all user projects and handles migration checks.

- **Data Fetching**: Calls `GET /api/projects` to populate the list [app/page.js:28]().
- **Migration Check**: Calls `GET /api/projects/unmigrated` to prompt for project updates [app/page.js:50]().
- **Project Card**: `ProjectCard.js` displays statistics like question count, dataset count, and token usage [components/home/ProjectCard.js:183-209]().

### Project Statistics

Project statistics are aggregated in the backend and displayed on the card:
- `project._count.Questions`: Total generated questions [components/home/ProjectCard.js:186]().
- `project.totalTokens`: Sum of input and output tokens from `llmUsageLogs` [lib/db/projects.js:69-96]().

**Sources:** [components/home/ProjectCard.js:183-209](), [lib/db/projects.js:48-101]()

---

## Task Monitoring

The `TaskIcon` component [components/TaskIcon.js:18-223]() provides real-time status of background operations.

### Task Management Flow

```mermaid
graph TD
    subgraph "Task Monitoring (TaskIcon.js)"
        Interval["setInterval (10s)"]
        Fetch["GET /api/projects/:projectId/tasks/list?status=0"]
        UpdateState["setTasks(pendingTasks)"]
        UI["Render CircularProgress + Badge"]
    end
    
    subgraph "Task Creation"
        Menu["Task Menu"]
        Create["POST /api/projects/:projectId/tasks"]
        Toast["toast.success()"]
    end
    
    Interval --> Fetch
    Fetch --> UpdateState
    UpdateState --> UI
    Menu --> Create
    Create --> Toast
```

**Sources:** [components/TaskIcon.js:28-71](), [components/TaskIcon.js:94-118]()

---

## Route Structure

All project-specific features are scoped under `/projects/[projectId]/`.

| Category | Route |
|---|---|
| **Text Processing** | `/projects/[projectId]/text-split` |
| **Questions** | `/projects/[projectId]/questions` |
| **Datasets** | `/projects/[projectId]/datasets` |
| **Tasks** | `/projects/[projectId]/tasks` |
| **Evaluation** | `/projects/[projectId]/eval-datasets` |

**Sources:** [components/Navbar/NavigationTabs.js:31-45](), [app/projects/[projectId]/tasks/page.js:13-175]()

---

# Page: File Upload Interface

# File Upload Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/batch-generateGA/route.js](app/api/projects/[projectId]/batch-generateGA/route.js)
- [app/api/projects/[projectId]/custom-split/route.js](app/api/projects/[projectId]/custom-split/route.js)
- [app/api/projects/[projectId]/dataset-conversations/export/route.js](app/api/projects/[projectId]/dataset-conversations/export/route.js)
- [app/api/projects/[projectId]/files/route.js](app/api/projects/[projectId]/files/route.js)
- [app/api/projects/[projectId]/preview/[fileId]/route.js](app/api/projects/[projectId]/preview/[fileId]/route.js)
- [components/settings/TaskSettings.js](components/settings/TaskSettings.js)
- [components/text-split/FileUploader.js](components/text-split/FileUploader.js)
- [components/text-split/components/DomainTreeActionDialog.js](components/text-split/components/DomainTreeActionDialog.js)
- [components/text-split/components/FileList.js](components/text-split/components/FileList.js)
- [components/text-split/components/PdfProcessingDialog.js](components/text-split/components/PdfProcessingDialog.js)
- [components/text-split/components/UploadArea.js](components/text-split/components/UploadArea.js)
- [constant/setting.js](constant/setting.js)
- [hooks/useTaskSettings.js](hooks/useTaskSettings.js)
- [lib/db/files.js](lib/db/files.js)
- [lib/db/upload-files.js](lib/db/upload-files.js)
- [lib/file/text-splitter.js](lib/file/text-splitter.js)
- [lib/util/domain-tree.js](lib/util/domain-tree.js)

</details>



## Purpose and Scope

The File Upload Interface provides the primary entry point for ingesting documents into a project for subsequent text processing and question generation. This interface handles file selection, upload, display, and deletion, along with specialized processing options for PDF files and domain tree management.

This page focuses on the user-facing upload components and their interaction with backend APIs. For information about text splitting strategies and chunk management after upload, see [Text Splitting & Chunk Management](#5.3). For domain tree generation and taxonomy management, see [Domain Tree Generation](#10.4).

---

## Component Architecture

The file upload system is composed of several React components organized hierarchically under the main text-split page.

### Component Hierarchy

```mermaid
graph TD
    TextSplitPage["TextSplitPage<br/>/projects/[projectId]/text-split/page.js"]
    FileUploader["FileUploader<br/>components/text-split/FileUploader.js"]
    UploadArea["UploadArea<br/>components/text-split/components/UploadArea.js"]
    FileList["FileList<br/>components/text-split/components/FileList.js"]
    PdfProcessingDialog["PdfProcessingDialog<br/>components/text-split/components/PdfProcessingDialog.js"]
    DomainTreeActionDialog["DomainTreeActionDialog<br/>components/text-split/components/DomainTreeActionDialog.js"]
    DeleteConfirmDialog["DeleteConfirmDialog<br/>components/text-split/components/DeleteConfirmDialog.js"]
    FileLoadingProgress["FileLoadingProgress<br/>components/text-split/components/FileLoadingProgress.js"]
    
    TextSplitPage --> FileUploader
    FileUploader --> UploadArea
    FileUploader --> FileList
    FileUploader --> PdfProcessingDialog
    FileUploader --> DomainTreeActionDialog
    FileUploader --> DeleteConfirmDialog
    FileUploader --> FileLoadingProgress
```

**Sources**: [components/text-split/FileUploader.js:1-31](), [components/text-split/components/UploadArea.js:1-29](), [components/text-split/components/FileList.js:1-61]()

### State Management

The `FileUploader` component maintains several key state variables to manage the upload lifecycle and dialog visibility:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `files` | Array | Files pending upload selected by user [components/text-split/FileUploader.js:34]() |
| `uploadedFiles` | Object | Paginated list of files retrieved from DB [components/text-split/FileUploader.js:36]() |
| `uploading` | Boolean | Upload in progress flag [components/text-split/FileUploader.js:38]() |
| `pdfFiles` | Array | PDF files requiring strategy selection [components/text-split/FileUploader.js:35]() |
| `domainTreeActionOpen` | Boolean | Visibility of domain tree strategy dialog [components/text-split/FileUploader.js:43]() |
| `pendingAction` | Object | Stores intended action (upload/delete) while waiting for user dialog selection [components/text-split/FileUploader.js:46]() |
| `visionModels` | Array | Filtered list of vision-capable models for PDF OCR [components/text-split/FileUploader.js:48]() |

**Sources**: [components/text-split/FileUploader.js:34-51]()

---

## File Upload Flow

### Upload Process Diagram

```mermaid
sequenceDiagram
    participant User
    participant UploadArea
    participant FileUploader
    participant fileApi["fileApi.uploadFile"]
    participant API["POST /api/projects/[projectId]/files"]
    
    User->>UploadArea: Select/Drop Files
    UploadArea->>FileUploader: handleFileSelect(event)
    FileUploader->>FileUploader: checkMaxSize() / checkInvalidFiles()
    
    alt Contains PDF
        FileUploader->>User: Open PdfProcessingDialog
        User->>FileUploader: Select Strategy (mineru/vision/default)
    end
    
    User->>FileUploader: Click Upload
    
    alt Not First Upload
        FileUploader->>User: Open DomainTreeActionDialog
        User->>FileUploader: Select Action (revise/rebuild/keep)
    end
    
    loop For Each File
        FileUploader->>fileApi: getContent(file)
        fileApi->>API: POST Binary + x-file-name header
        API->>API: fs.writeFile()
        API->>API: createUploadFileInfo()
        API-->>FileUploader: {fileId, fileName}
    end
    
    FileUploader->>FileUploader: onUploadSuccess(uploadedFileInfos, pdfFiles, action)
    FileUploader->>FileUploader: fetchUploadedFiles()
```

**Sources**: [components/text-split/FileUploader.js:119-208](), [app/api/projects/[projectId]/files/route.js:154-255]()

### API File Upload Implementation

The POST endpoint at `/api/projects/[projectId]/files` handles raw binary uploads. It extracts the filename from the `x-file-name` header and saves the file to the project's `files` directory.

```mermaid
flowchart TD
    Request["POST /api/projects/[projectId]/files"]
    Header["Extract x-file-name header"]
    Buffer["request.arrayBuffer()"]
    ProjectRoot["getProjectRoot()"]
    EnsureDir["ensureDir(filesDir)"]
    Write["fs.writeFile(filePath, fileBuffer)"]
    DB["createUploadFileInfo()"]
    
    Request --> Header
    Header --> Buffer
    Buffer --> ProjectRoot
    ProjectRoot --> EnsureDir
    EnsureDir --> Write
    Write --> DB
```

**Sources**: [app/api/projects/[projectId]/files/route.js:176-213](), [lib/db/upload-files.js:81-88]()

---

## File List Management

### Pagination and Search

The `FileList` component implements a debounced search and pagination system.

- **Debounce**: A 500ms timer is used to delay `handleSearch` until typing stops [components/text-split/components/FileList.js:113-119]().
- **Pagination**: Uses MUI `Pagination` component, triggering `onPageChange` which calls `fileApi.getFiles` [components/text-split/components/FileList.js:98-110]().
- **All Selection**: `handleSelectAll` fetches all file IDs from the backend via `?getAllIds=true` to support operations across pages [components/text-split/components/FileList.js:147-173]().

**Sources**: [components/text-split/components/FileList.js:91-173](), [app/api/projects/[projectId]/files/route.js:35-42]()

### File Content Preview

Users can preview Markdown content (or converted PDF content) directly in the interface.

1.  **Request**: `FileList` calls `getFileContent(fileId)` [components/text-split/components/FileList.js:198-201]().
2.  **API**: `GET /api/projects/[projectId]/preview/[fileId]` [app/api/projects/[projectId]/preview/[fileId]/route.js:8-42]().
3.  **Logic**: If the original file is not Markdown (e.g., PDF), the system attempts to read the processed `.md` version from the project directory [app/api/projects/[projectId]/preview/[fileId]/route.js:25-27]().

**Sources**: [components/text-split/components/FileList.js:229-241](), [app/api/projects/[projectId]/preview/[fileId]/route.js:18-37]()

---

## Deletion and Domain Tree Actions

### File Deletion Flow

Deleting a file is a destructive operation that cascades to chunks, questions, and datasets.

```mermaid
sequenceDiagram
    participant User
    participant FileList
    participant FileUploader
    participant DomainTreeDialog
    participant API["DELETE /api/projects/[projectId]/files"]
    participant DB["lib/db/upload-files.js"]

    User->>FileList: Click Delete Icon
    FileList->>FileUploader: openDeleteConfirm(fileId, fileName)
    User->>FileUploader: Confirm Deletion
    FileUploader->>DomainTreeDialog: Open (if remaining files > 1)
    User->>DomainTreeDialog: Select Action (revise/keep)
    FileUploader->>API: DELETE ?fileId=X&domainTreeAction=Y
    API->>DB: delUploadFileInfoById(fileId)
    DB->>DB: $transaction(delete datasets, questions, chunks, file)
    API->>API: handleDomainTree(action)
    API-->>FileUploader: Success
```

**Sources**: [components/text-split/FileUploader.js:211-250](), [app/api/projects/[projectId]/files/route.js:54-151](), [lib/db/upload-files.js:90-203]()

### Domain Tree Strategies

The `DomainTreeActionDialog` provides users with choices on how to update the project's taxonomy:

- **revise**: (Default for existing projects) AI modifies the current tree to incorporate new content or remove deleted content [components/text-split/components/DomainTreeActionDialog.js:52-62]().
- **rebuild**: (Default for first upload) AI generates a completely new taxonomy from scratch using all current files [components/text-split/components/DomainTreeActionDialog.js:64-75]().
- **keep**: No changes are made to the domain tree [components/text-split/components/DomainTreeActionDialog.js:76-88]().

**Sources**: [components/text-split/components/DomainTreeActionDialog.js:18-101]()

---

## Batch Operations

### Batch GA Generation

The interface allows generating Genre-Audience (GA) pairs for multiple files simultaneously.

1.  **Selection**: User selects files via checkboxes in `FileList` [components/text-split/components/FileList.js:128-144]().
2.  **Dialog**: `BatchGenGaDialog` allows selecting between AI generation or manual entry [components/text-split/components/FileList.js:302-350]().
3.  **API**: `POST /api/projects/[projectId]/batch-generateGA` [app/api/projects/[projectId]/batch-generateGA/route.js:8-106]().
4.  **Service**: `batchGenerateGaPairs` processes each file, either appending or replacing existing pairs [app/api/projects/[projectId]/batch-generateGA/route.js:76-82]().

**Sources**: [components/text-split/components/FileList.js:302-479](), [app/api/projects/[projectId]/batch-generateGA/route.js:8-106]()

### Custom Text Splitting

Users can perform manual splitting of files via the `MarkdownViewDialog`.

- **API**: `POST /api/projects/[projectId]/custom-split` [app/api/projects/[projectId]/custom-split/route.js:13-52]().
- **Implementation**: The backend deletes existing chunks for the file via `deleteChunksByFileId` and creates new ones based on the `splitPoints` (character positions) provided by the UI [app/api/projects/[projectId]/custom-split/route.js:35-41]().

**Sources**: [app/api/projects/[projectId]/custom-split/route.js:13-116]()

---

## PDF Processing Options

When uploading PDFs, the `PdfProcessingDialog` allows selecting the extraction method:

| Strategy | Description | Requirements |
|----------|-------------|--------------|
| `default` | Basic text extraction | None |
| `mineru` | Advanced extraction via MinerU API | `minerUToken` in `TaskSettings` [components/text-split/components/PdfProcessingDialog.js:104]() |
| `mineru-local` | Extraction via local MinerU server | `minerULocalUrl` in `TaskSettings` [components/text-split/components/PdfProcessingDialog.js:106]() |
| `vision` | OCR/Extraction using a Vision LLM | Vision model configured in `Model Configuration` [components/text-split/components/PdfProcessingDialog.js:109]() |

**Sources**: [components/text-split/FileUploader.js:59-79](), [components/text-split/components/PdfProcessingDialog.js:91-188](), [components/settings/TaskSettings.js:107-200]()

---

# Page: Text Splitting & Chunk Management

# Text Splitting & Chunk Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/chunks/[chunkId]/route.js](app/api/projects/[projectId]/chunks/[chunkId]/route.js)
- [app/api/projects/[projectId]/chunks/batch-edit/route.js](app/api/projects/[projectId]/chunks/batch-edit/route.js)
- [components/text-split/BatchEditChunkDialog.js](components/text-split/BatchEditChunkDialog.js)
- [components/text-split/ChunkCard.js](components/text-split/ChunkCard.js)
- [components/text-split/ChunkFilterDialog.js](components/text-split/ChunkFilterDialog.js)
- [components/text-split/ChunkList.js](components/text-split/ChunkList.js)
- [components/text-split/ChunkListHeader.js](components/text-split/ChunkListHeader.js)
- [lib/db/chunks.js](lib/db/chunks.js)
- [lib/db/fileToDb.js](lib/db/fileToDb.js)

</details>



## Purpose and Scope

This document describes the chunk management interface and operations in the Easy Dataset application. Chunks are the fundamental text units created when documents are split during file processing. This page covers the UI components, filtering, selection, editing, and batch operations for managing chunks, as well as their integration with question generation and data cleaning workflows.

For information about the initial file upload and text splitting process that creates chunks, see [File Upload & Text Processing](#4.1). For details on generating questions from chunks, see [Question Generation](#4.2). For dataset creation from generated questions, see [Dataset Creation & Management](#4.3).

---

## System Overview

The chunk management system provides a paginated, filterable view of text chunks with support for individual and batch operations. Users can select chunks, view details, edit content, generate questions, perform data cleaning, and export chunks as JSON.

**Key Components:**
- `ChunkList`: Primary container managing chunk display and state [components/text-split/ChunkList.js:27-40]().
- `ChunkListHeader`: Toolbar with selection controls and batch actions [components/text-split/ChunkListHeader.js:20-34]().
- `ChunkCard`: Individual chunk display with action buttons [components/text-split/ChunkCard.js:73-85]().
- `ChunkFilterDialog`: Advanced filtering interface [components/text-split/ChunkFilterDialog.js:19]().
- `BatchEditChunksDialog`: Interface for bulk content modification [components/text-split/BatchEditChunkDialog.js:33]().

### UI to Code Entity Mapping

The following diagram bridges the visual components to the specific React files and logical state management.

```mermaid
graph TB
    subgraph "Chunk Management UI"
        ChunkList["ChunkList.js<br/>Main Container"]
        ChunkListHeader["ChunkListHeader.js<br/>Toolbar & Actions"]
        ChunkCard["ChunkCard.js<br/>Individual Chunk Display"]
        ChunkFilterDialog["ChunkFilterDialog.js<br/>Filter Dialog"]
    end
    
    subgraph "State & Data"
        ChunkState["Local State<br/>• selectedChunks<br/>• page<br/>• advancedFilters"]
        ChunkData["Chunk Array<br/>from props"]
        FilteredChunks["Filtered & Sorted<br/>Chunks"]
    end
    
    subgraph "Processing Logic"
        QuestionGen["Question Generation<br/>onGenerateQuestions"]
        EvalGen["Eval Generation<br/>onGenerateEvalQuestions"]
        DataClean["Data Cleaning<br/>onDataCleaning"]
    end
    
    subgraph "Dialogs"
        ViewDialog["ChunkViewDialog<br/>View Full Content"]
        EditDialog["EditChunkDialog<br/>Edit Content"]
        DeleteDialog["ChunkDeleteDialog<br/>Confirm Delete"]
        BatchEditDialog["BatchEditChunksDialog<br/>Batch Edit"]
    end
    
    ChunkList --> ChunkState
    ChunkList --> ChunkData
    ChunkList --> ChunkListHeader
    ChunkList --> ChunkCard
    ChunkList --> ChunkFilterDialog
    
    ChunkData --> FilteredChunks
    ChunkState --> FilteredChunks
    
    ChunkListHeader --> QuestionGen
    ChunkListHeader --> DataClean
    
    ChunkCard --> ViewDialog
    ChunkCard --> EditDialog
    ChunkCard --> DeleteDialog
    
    ChunkListHeader --> BatchEditDialog
    
    FilteredChunks --> ChunkCard
```

**Sources:** [components/text-split/ChunkList.js:27-58](), [components/text-split/ChunkListHeader.js:20-43](), [components/text-split/ChunkCard.js:73-92]()

---

## Chunk Data Model

The system interacts with the `chunks` table in SQLite via Prisma.

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique chunk identifier [lib/db/chunks.js:18]() |
| `name` | string | Chunk name (e.g., "part-1") [lib/db/chunks.js:49]() |
| `projectId` | string | Parent project ID [lib/db/chunks.js:47]() |
| `fileId` | string | Source file ID [lib/db/chunks.js:28]() |
| `content` | text | Full text content [lib/db/chunks.js:134]() |
| `size` | integer | Character count [lib/db/chunks.js:255]() |
| `Questions` | relation | Associated questions [lib/db/chunks.js:30]() |
| `EvalDatasets` | relation | Associated evaluation pairs [lib/db/chunks.js:71]() |

Chunks are automatically sorted by `fileId` first, then by the numeric suffix in the `name` field (e.g., part-1, part-2) to maintain document order [components/text-split/ChunkList.js:69-87]().

**Sources:** [lib/db/chunks.js:16-82](), [components/text-split/ChunkList.js:69-87]()

---

## Component Architecture

### ChunkList Component
The `ChunkList` component orchestrates filtering and pagination for the chunk collection.

**State Management:**
- `selectedChunks`: Array of IDs currently selected for batch operations [components/text-split/ChunkList.js:43]().
- `advancedFilters`: Object containing `contentKeyword`, `sizeRange`, and `hasQuestions` status [components/text-split/ChunkList.js:54-58]().

**Key Functions:**
- `filteredChunks`: Computes visible list based on filters [components/text-split/ChunkList.js:89-112]().
- `handleViewChunk`: Fetches full content from API `/api/projects/${projectId}/chunks/${chunkId}` [components/text-split/ChunkList.js:132-145]().
- `handleBatchEdit`: Sends batch updates to the server [components/text-split/ChunkList.js:201-242]().

**Sources:** [components/text-split/ChunkList.js:41-242]()

### ChunkListHeader Component
The header provides global controls and triggers for background tasks.

**Background Task Triggers:**
- `handleCreateAutoQuestionTask`: Creates a `question-generation` task for unprocessed chunks via `/api/projects/${projectId}/tasks` [components/text-split/ChunkListHeader.js:85-109]().
- `handleCreateAutoDataCleaningTask`: Creates a `data-cleaning` task [components/text-split/ChunkListHeader.js:112-138]().
- `handleCreateAutoEvalGenerationTask`: Creates an `eval-generation` task [components/text-split/ChunkListHeader.js:141-169]().

**Sources:** [components/text-split/ChunkListHeader.js:85-169]()

### ChunkCard Component
Individual chunk display with action buttons for localized operations.

**Action Handlers:**
- `handleGenerateQuestionsClick`: Triggers question generation for the specific chunk [components/text-split/ChunkCard.js:138-148]().
- `handleGenerateEvalQuestionsClick`: Triggers evaluation dataset generation [components/text-split/ChunkCard.js:151-163]().
- `handleEditClick`: Fetches full content and opens `EditChunkDialog` [components/text-split/ChunkCard.js:104-128]().

**Sources:** [components/text-split/ChunkCard.js:104-163]()

---

## Filtering and Sorting

### Advanced Filtering
The `ChunkFilterDialog` allows users to refine the chunk list:
1. **Keyword Search**: Filters content using case-insensitive inclusion [components/text-split/ChunkFilterDialog.js:52-64]().
2. **Size Range**: Slider-based filtering (0 - 10,000 characters) [components/text-split/ChunkFilterDialog.js:67-88]().
3. **Question Status**: Filters by presence or absence of generated questions [components/text-split/ChunkFilterDialog.js:91-109]().

**Sources:** [components/text-split/ChunkFilterDialog.js:1-125]()

---

## Chunk Operations

### Batch Operations

#### Batch Edit
The `BatchEditChunksDialog` allows prepending or appending text to multiple chunks simultaneously [components/text-split/BatchEditChunkDialog.js:42-68]().

**Implementation Flow:**
1. User selects position (`start` or `end`) [components/text-split/BatchEditChunkDialog.js:104-107]().
2. User enters text content [components/text-split/BatchEditChunkDialog.js:111-123]().
3. Frontend sends `POST` request to `/api/projects/[projectId]/chunks/batch-edit` [components/text-split/ChunkList.js:206-216]().
4. Backend processes updates in batches of 50 using `prisma.chunks.update` [app/api/projects/[projectId]/chunks/batch-edit/route.js:78-79]().

**Sources:** [components/text-split/BatchEditChunkDialog.js:1-181](), [app/api/projects/[projectId]/chunks/batch-edit/route.js:10-102]()

#### Batch Export
Chunks can be exported as a JSON file containing metadata and content. The function `handleExportChunks` maps chunk data to a serializable object and triggers a browser download [components/text-split/ChunkListHeader.js:172-204]().

**Sources:** [components/text-split/ChunkListHeader.js:172-204]()

---

## Data Flow: UI to Database

This diagram maps UI interactions to the underlying code entities and database operations.

```mermaid
sequenceDiagram
    participant UI as "ChunkCard.js"
    participant API as "API Route /api/projects/[id]/chunks/[id]"
    participant DB_S as "lib/db/chunks.js"
    participant DB as "SQLite (Prisma)"

    Note over UI, DB: Update Chunk Content Flow
    UI->>UI: handleSaveEdit(newContent)
    UI->>API: PATCH request [app/api/projects/[projectId]/chunks/[chunkId]/route.js:46]
    API->>DB_S: updateChunkById(id, {content}) [lib/db/chunks.js:193]
    DB_S->>DB: db.chunks.update({where: {id}, data: {content}})
    DB-->>DB_S: Updated Record
    DB_S-->>API: Result
    API-->>UI: 200 OK
```

**Sources:** [components/text-split/ChunkCard.js:131-135](), [lib/db/chunks.js:193-200](), [app/api/projects/[projectId]/chunks/[chunkId]/route.js:46-73]()

---

## Project Migration Logic

The system includes a migration utility `lib/db/fileToDb.js` to move chunk data from legacy JSON file structures into the SQLite database.

**Migration Steps:**
1. Read project `config.json` [lib/db/fileToDb.js:120]().
2. Iterate through files and calculate MD5 hashes [lib/db/fileToDb.js:139]().
3. Create project and file records in DB [lib/db/fileToDb.js:122-152]().
4. Execute `chunkHandle` to import text segments into the `chunks` table [lib/db/fileToDb.js:57]().

**Sources:** [lib/db/fileToDb.js:13-101](), [lib/db/fileToDb.js:117-159]()

---

# Page: Question Management Interface

# Question Management Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/distill/questions/by-tag/route.js](app/api/projects/[projectId]/distill/questions/by-tag/route.js)
- [app/api/projects/[projectId]/distill/tags/all/route.js](app/api/projects/[projectId]/distill/tags/all/route.js)
- [app/api/projects/[projectId]/images/datasets/route.js](app/api/projects/[projectId]/images/datasets/route.js)
- [app/api/projects/[projectId]/questions/route.js](app/api/projects/[projectId]/questions/route.js)
- [app/api/projects/[projectId]/questions/tree/route.js](app/api/projects/[projectId]/questions/tree/route.js)
- [app/projects/[projectId]/datasets/components/ActionBar.js](app/projects/[projectId]/datasets/components/ActionBar.js)
- [app/projects/[projectId]/datasets/components/DeleteConfirmDialog.js](app/projects/[projectId]/datasets/components/DeleteConfirmDialog.js)
- [app/projects/[projectId]/datasets/components/SearchBar.js](app/projects/[projectId]/datasets/components/SearchBar.js)
- [app/projects/[projectId]/datasets/hooks/useDatasetEvaluation.js](app/projects/[projectId]/datasets/hooks/useDatasetEvaluation.js)
- [app/projects/[projectId]/datasets/hooks/useDatasetFilters.js](app/projects/[projectId]/datasets/hooks/useDatasetFilters.js)
- [app/projects/[projectId]/multi-turn/components/FilterDialog.js](app/projects/[projectId]/multi-turn/components/FilterDialog.js)
- [app/projects/[projectId]/multi-turn/components/RatingChip.js](app/projects/[projectId]/multi-turn/components/RatingChip.js)
- [app/projects/[projectId]/questions/components/QuestionEditDialog.js](app/projects/[projectId]/questions/components/QuestionEditDialog.js)
- [app/projects/[projectId]/questions/components/QuestionsPageHeader.js](app/projects/[projectId]/questions/components/QuestionsPageHeader.js)
- [app/projects/[projectId]/questions/hooks/useQuestionEdit.js](app/projects/[projectId]/questions/hooks/useQuestionEdit.js)
- [app/projects/[projectId]/questions/hooks/useQuestionGeneration.js](app/projects/[projectId]/questions/hooks/useQuestionGeneration.js)
- [app/projects/[projectId]/questions/page.js](app/projects/[projectId]/questions/page.js)
- [components/questions/QuestionListView.js](components/questions/QuestionListView.js)
- [components/questions/QuestionTreeView.js](components/questions/QuestionTreeView.js)
- [hooks/useGenerateDataset.js](hooks/useGenerateDataset.js)
- [lib/db/questions.js](lib/db/questions.js)

</details>



## Purpose and Scope

The Question Management Interface is the primary user interface for viewing, organizing, and managing questions within a project. Questions are intermediate entities that link text chunks or images to potential dataset entries. This interface provides three distinct view modes (List, Template, Tree), comprehensive filtering capabilities, bulk operations, and direct integration with dataset generation workflows.

For information about generating questions from chunks, see [Question Generation](4.2). For managing the datasets created from questions, see [Dataset Management Interface](5.5). For managing question templates, see the Template Management section within this page.

---

## Interface Architecture Overview

The Question Management Interface is implemented as a Next.js page component with a complex state management system coordinating multiple specialized hooks and child components.

### Component Hierarchy

```mermaid
graph TB
    QuestionsPage["QuestionsPage<br/>app/projects/[projectId]/questions/page.js"]
    
    subgraph "Header Components"
        QuestionsPageHeader["QuestionsPageHeader<br/>app/projects/[projectId]/questions/components/QuestionsPageHeader.js"]
        QuestionsFilter["QuestionsFilter<br/>app/projects/[projectId]/questions/components/QuestionsFilter.js"]
    end
    
    subgraph "View Components"
        QuestionListView["QuestionListView<br/>components/questions/QuestionListView.js"]
        TemplateListView["TemplateListView<br/>app/projects/[projectId]/questions/components/TemplateListView.js"]
        QuestionTreeView["QuestionTreeView<br/>components/questions/QuestionTreeView.js"]
    end
    
    subgraph "Dialog Components"
        QuestionEditDialog["QuestionEditDialog<br/>app/projects/[projectId]/questions/components/QuestionEditDialog.js"]
        TemplateFormDialog["TemplateFormDialog<br/>app/projects/[projectId]/questions/components/template/TemplateFormDialog.js"]
        ExportQuestionsDialog["ExportQuestionsDialog<br/>app/projects/[projectId]/questions/components/ExportQuestionsDialog.js"]
        ConfirmDialog["ConfirmDialog<br/>app/projects/[projectId]/questions/components/ConfirmDialog.js"]
    end
    
    subgraph "State Management Hooks"
        useQuestionsFilter["useQuestionsFilter<br/>app/projects/[projectId]/questions/hooks/useQuestionsFilter.js"]
        useQuestionEdit["useQuestionEdit<br/>app/projects/[projectId]/questions/hooks/useQuestionEdit.js"]
        useQuestionDelete["useQuestionDelete<br/>app/projects/[projectId]/questions/hooks/useQuestionDelete.js"]
        useQuestionGeneration["useQuestionGeneration<br/>app/projects/[projectId]/questions/hooks/useQuestionGeneration.js"]
        useQuestionTemplates["useQuestionTemplates<br/>app/projects/[projectId]/questions/hooks/useQuestionTemplates.js"]
        useQuestionExport["useQuestionExport<br/>app/projects/[projectId]/questions/hooks/useQuestionExport.js"]
    end
    
    QuestionsPage --> QuestionsPageHeader
    QuestionsPage --> QuestionsFilter
    QuestionsPage --> QuestionListView
    QuestionsPage --> TemplateListView
    QuestionsPage --> QuestionTreeView
    QuestionsPage --> QuestionEditDialog
    QuestionsPage --> TemplateFormDialog
    QuestionsPage --> ExportQuestionsDialog
    QuestionsPage --> ConfirmDialog
    
    QuestionsPage -.uses.-> useQuestionsFilter
    QuestionsPage -.uses.-> useQuestionEdit
    QuestionsPage -.uses.-> useQuestionDelete
    QuestionsPage -.uses.-> useQuestionGeneration
    QuestionsPage -.uses.-> useQuestionTemplates
    QuestionsPage -.uses.-> useQuestionExport
```

**Sources:** [app/projects/[projectId]/questions/page.js:7-23](), [app/projects/[projectId]/questions/page.js:29-137]()

---

## Tab-Based View System

The interface organizes functionality into three tabs, each providing a different perspective on the question data.

### Tab Architecture

```mermaid
graph LR
    TabPanel["TabPanel Component"]
    
    subgraph "Tab Index 0"
        ListView["QuestionListView<br/>Paginated list with actions"]
    end
    
    subgraph "Tab Index 1"
        TemplateView["TemplateListView<br/>Question template management"]
    end
    
    subgraph "Tab Index 2"
        TreeView["QuestionTreeView<br/>Hierarchical tag-based view"]
    end
    
    TabPanel --> ListView
    TabPanel --> TemplateView
    TabPanel --> TreeView
    
    activeTab["activeTab state<br/>(0, 1, or 2)"]
    activeTab -.controls.-> TabPanel
```

The tab system is implemented using Material-UI `Tabs` and `Tab` components with custom `TabPanel` wrappers that conditionally render content based on the `activeTab` state.

**Sources:** [app/projects/[projectId]/questions/page.js:38-40](), [app/projects/[projectId]/questions/page.js:145-147]()

### Tab Switching Behavior

| Tab Index | View Name | Component | Key Features |
|-----------|-----------|-----------|--------------|
| 0 | List View | `QuestionListView` | Paginated list, inline actions, checkbox selection |
| 1 | Template Management | `TemplateListView` | CRUD operations for question templates |
| 2 | Tree View | `QuestionTreeView` | Hierarchical display organized by tags |

**Sources:** [app/projects/[projectId]/questions/page.js:145-147]()

---

## Filtering and Search System

The interface provides a multi-dimensional filtering system that supports complex query combinations.

### Filter Architecture

```mermaid
graph TB
    QuestionsFilter["QuestionsFilter Component"]
    
    subgraph "Filter State (useQuestionsFilter hook)"
        answerFilter["answerFilter<br/>all/answered/unanswered"]
        searchTerm["searchTerm<br/>Question text search"]
        searchMatchMode["searchMatchMode<br/>match/notMatch"]
        chunkNameFilter["chunkNameFilter<br/>Chunk name search"]
        sourceTypeFilter["sourceTypeFilter<br/>all/text/image"]
    end
    
    QuestionsFilter --> answerFilter
    QuestionsFilter --> searchTerm
    QuestionsFilter --> searchMatchMode
    QuestionsFilter --> chunkNameFilter
    QuestionsFilter --> sourceTypeFilter
    
    answerFilter --> APIRequest["API Request<br/>/api/projects/[projectId]/questions"]
    searchTerm --> APIRequest
    searchMatchMode --> APIRequest
    chunkNameFilter --> APIRequest
    sourceTypeFilter --> APIRequest
    
    APIRequest --> getQuestions["getQuestions()<br/>lib/db/questions.js"]
```

**Sources:** [app/projects/[projectId]/questions/page.js:54-71](), [lib/db/questions.js:16-36]()

### Filter Implementation Details

#### Search Functionality

The search system supports two modes through `searchMatchMode`:

| Mode | Behavior | Database Query |
|------|----------|----------------|
| `match` | Shows questions containing search term | `{ OR: [{ question: { contains: input } }, { label: { contains: input } }] }` |
| `notMatch` | Shows questions NOT containing search term | `{ question: { not: { contains: input } } }` |

**Sources:** [lib/db/questions.js:30-32]()

#### Source Type Filter

Questions can originate from text chunks or images. The `sourceTypeFilter` distinguishes between these:

- **all**: Shows all questions
- **text**: Shows only questions where `imageId = null`
- **image**: Shows only questions where `imageId != null`

**Sources:** [lib/db/questions.js:34-35]()

---

## List View Component

The List View provides a tabular display of questions with pagination, selection, and inline actions.

### List View Data Flow

```mermaid
sequenceDiagram
    participant User
    participant QuestionListView
    participant QuestionsPage
    participant API as "/api/projects/[projectId]/questions"
    participant DB as "getQuestions()<br/>lib/db/questions.js"
    
    User->>QuestionsPage: Open questions page
    QuestionsPage->>API: GET with filters & pagination
    API->>DB: getQuestions(projectId, page, pageSize, filters)
    DB->>DB: Query with whereClause
    DB->>DB: getDatasetCountsForQuestions()
    DB-->>API: {data: [...], total: n}
    API-->>QuestionsPage: questions object
    QuestionsPage->>QuestionListView: Pass questions prop
```

**Sources:** [app/projects/[projectId]/questions/page.js:73-82](), [lib/db/questions.js:38-69]()

### Dataset Count Computation

The `datasetCount` displayed for each question is computed by aggregating counts across single-turn, multi-turn, and image datasets:

```javascript
// In lib/db/questions.js
const datasetCounts = await getDatasetCountsForQuestions(data.map(item => item.id));
const questionsWithDatasetCount = data.map((item, index) => ({
  ...item,
  datasetCount: datasetCounts[index]
}));
```

**Sources:** [lib/db/questions.js:61-67]()

---

## Tree View Component

The Tree View organizes questions hierarchically by their tag taxonomy.

### Tag-Based Question Retrieval

The tree view retrieves questions dynamically as tags are expanded. It uses a specific API endpoint for tree data which can return either just the tag structure or full question details for a specific tag.

```javascript
// In components/questions/QuestionTreeView.js
const fetchTagQuestions = useCallback(
  async tagLabel => {
    const response = await axios.get(
      `/api/projects/${projectId}/questions/tree?tag=${encodeURIComponent(tagLabel)}${searchTerm ? `&input=${searchTerm}` : ''}`
    );
    // ... update local state
  },
  [projectId, searchTerm]
);
```

**Sources:** [components/questions/QuestionTreeView.js:200-238](), [app/api/projects/[projectId]/questions/tree/route.js:27-30]()

---

## Dataset Generation Integration

The interface provides direct access to dataset generation workflows.

### Single-turn and Multi-turn Generation

| Action | Component Method | API Endpoint |
|--------|------------------|--------------|
| Single-turn | `handleGenerateDataset` | `/api/projects/[projectId]/datasets` |
| Multi-turn | `handleGenerateMultiTurnDataset` | `/api/projects/[projectId]/dataset-conversations` |
| Image QA | `handleGenerateDataset` | `/api/projects/[projectId]/images/datasets` |

**Sources:** [components/questions/QuestionListView.js:63-159](), [hooks/useGenerateDataset.js:13-69]()

### Batch Task Creation

For large scale generation, the interface creates background tasks through the `useQuestionGeneration` hook:

```javascript
// In app/projects/[projectId]/questions/hooks/useQuestionGeneration.js
const handleAutoGenerateDatasets = async () => {
  const response = await axios.post(`/api/projects/${projectId}/tasks`, {
    taskType: 'answer-generation',
    modelInfo: model,
    language: i18n.language
  });
};
```

**Sources:** [app/projects/[projectId]/questions/hooks/useQuestionGeneration.js:166-189]()

---

## API Integration

### Question CRUD APIs

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/projects/[projectId]/questions` | List questions with filters |
| POST | `/api/projects/[projectId]/questions` | Create a new question |
| PUT | `/api/projects/[projectId]/questions` | Update existing question |
| GET | `/api/projects/[projectId]/questions/tree` | Get hierarchical question data |

**Sources:** [app/api/projects/[projectId]/questions/route.js:12-110](), [app/api/projects/[projectId]/questions/tree/route.js:10-45]()

### Database Interaction (lib/db/questions.js)

The system uses Prisma for question persistence:

- `getQuestions`: Paginated retrieval with filters including `sourceType` and `searchMatchMode`. [lib/db/questions.js:16-74]()
- `getQuestionsForTree`: Optimized retrieval for hierarchical views, allowing filtering by search input or distillation status. [lib/db/questions.js:84-130]()
- `getQuestionsByTag`: Retrieves questions associated with a specific tag or 'uncategorized' group. [lib/db/questions.js:141-238]()
- `saveQuestions`: Batch insertion of new questions. [lib/db/questions.js:270-285]() (Note: full implementation truncated in provided text but referenced in route).

**Sources:** [lib/db/questions.js:1-260](), [app/api/projects/[projectId]/questions/route.js:84]()

---

# Page: Dataset Management Interface

# Dataset Management Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/monitoring/logs/route.js](app/api/monitoring/logs/route.js)
- [app/api/monitoring/stats/route.js](app/api/monitoring/stats/route.js)
- [app/api/monitoring/summary/route.js](app/api/monitoring/summary/route.js)
- [app/api/projects/[projectId]/datasets/[datasetId]/evaluate/route.js](app/api/projects/[projectId]/datasets/[datasetId]/evaluate/route.js)
- [app/api/projects/[projectId]/datasets/tags/route.js](app/api/projects/[projectId]/datasets/tags/route.js)
- [app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js](app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js)
- [app/projects/[projectId]/blind-test-tasks/components/ResultDetailList.js](app/projects/[projectId]/blind-test-tasks/components/ResultDetailList.js)
- [app/projects/[projectId]/datasets/components/DatasetList.js](app/projects/[projectId]/datasets/components/DatasetList.js)
- [app/projects/[projectId]/datasets/components/FilterDialog.js](app/projects/[projectId]/datasets/components/FilterDialog.js)
- [app/projects/[projectId]/eval-tasks/[taskId]/components/QuestionCard.js](app/projects/[projectId]/eval-tasks/[taskId]/components/QuestionCard.js)
- [app/projects/[projectId]/questions/components/QuestionsFilter.js](app/projects/[projectId]/questions/components/QuestionsFilter.js)
- [app/projects/[projectId]/questions/hooks/useQuestionsFilter.js](app/projects/[projectId]/questions/hooks/useQuestionsFilter.js)
- [app/projects/[projectId]/settings/components/PromptDetail.js](app/projects/[projectId]/settings/components/PromptDetail.js)
- [components/datasets/DatasetRatingSection.js](components/datasets/DatasetRatingSection.js)
- [components/datasets/EditableField.js](components/datasets/EditableField.js)
- [components/datasets/NoteInput.js](components/datasets/NoteInput.js)
- [components/datasets/StarRating.js](components/datasets/StarRating.js)
- [components/datasets/TagSelector.js](components/datasets/TagSelector.js)
- [components/datasets/utils/ratingUtils.js](components/datasets/utils/ratingUtils.js)
- [components/text-split/ChunkViewDialog.js](components/text-split/ChunkViewDialog.js)
- [components/text-split/DomainAnalysis.js](components/text-split/DomainAnalysis.js)
- [components/text-split/MarkdownViewDialog.js](components/text-split/MarkdownViewDialog.js)
- [lib/services/datasets/evaluation.js](lib/services/datasets/evaluation.js)

</details>



This document covers the user interface components and workflows for managing Q&A datasets within the Easy Dataset application. The dataset management interface provides functionality for viewing, editing, confirming, and exporting generated datasets, along with batch operations and AI-powered optimization features.

## Overview and Architecture

The dataset management interface consists of two main views: a list view for browsing and managing multiple datasets, and a detail view for editing individual datasets. The interface supports advanced features like inline editing, AI evaluation, and confirmation workflows.

### Component Architecture

```mermaid
graph TB
    subgraph "Main Dataset Pages"
        DatasetsPage["DatasetsPage<br/>app/projects/[projectId]/datasets/page.js"]
        DatasetDetailsPage["DatasetDetailsPage<br/>app/projects/[projectId]/datasets/[datasetId]/page.js"]
    end
    
    subgraph "List View Components"
        DatasetList["DatasetList<br/>app/projects/[projectId]/datasets/components/DatasetList.js"]
        SearchBar["SearchBar<br/>app/projects/[projectId]/datasets/components/SearchBar.js"]
        FilterDialog["FilterDialog<br/>app/projects/[projectId]/datasets/components/FilterDialog.js"]
        ActionBar["ActionBar<br/>app/projects/[projectId]/datasets/components/ActionBar.js"]
    end
    
    subgraph "Detail View Components"
        EditableField["EditableField<br/>components/datasets/EditableField.js"]
        DatasetRatingSection["DatasetRatingSection<br/>components/datasets/DatasetRatingSection.js"]
        ChunkViewDialog["ChunkViewDialog<br/>components/text-split/ChunkViewDialog.js"]
    end
    
    subgraph "Hooks & Logic"
        useDatasetFilters["useDatasetFilters<br/>app/projects/[projectId]/datasets/hooks/useDatasetFilters.js"]
        useDatasetEvaluation["useDatasetEvaluation<br/>app/projects/[projectId]/datasets/hooks/useDatasetEvaluation.js"]
        ratingUtils["ratingUtils<br/>components/datasets/utils/ratingUtils.js"]
    end
    
    DatasetsPage --> DatasetList
    DatasetsPage --> SearchBar
    DatasetsPage --> FilterDialog
    DatasetsPage --> ActionBar
    DatasetsPage --> useDatasetFilters
    DatasetsPage --> useDatasetEvaluation
    
    DatasetDetailsPage --> EditableField
    DatasetDetailsPage --> DatasetRatingSection
    DatasetDetailsPage --> ChunkViewDialog
    
    DatasetList --> ratingUtils
```

Sources: [app/projects/[projectId]/datasets/components/DatasetList.js:1-30](), [components/datasets/EditableField.js:1-23](), [components/datasets/DatasetRatingSection.js:1-14]()

## Dataset List Interface

The `DatasetList` component implements the primary dataset management table, providing a comprehensive view of all Q&A pairs with selection and action capabilities.

### Core List Features

The interface at [app/projects/[projectId]/datasets/components/DatasetList.js:32-213]() provides:

| Feature | Implementation | Description |
|---------|----------------|-------------|
| **Selection** | `Checkbox` with `onSelectItem` | Individual and batch selection of dataset rows [app/projects/[projectId]/datasets/components/DatasetList.js:190-199]() |
| **Scoring UI** | `RatingChip` | Visual representation of quality scores (0-5) with i18n labels [app/projects/[projectId]/datasets/components/DatasetList.js:57-74]() |
| **Metadata** | Table Cells | Displays model name, domain tags, and creation timestamps [app/projects/[projectId]/datasets/components/DatasetList.js:134-157]() |
| **Pagination** | `TablePagination` | Controls for page switching and rows-per-page [app/projects/[projectId]/datasets/components/DatasetList.js:19]() |

### Filtering and Persistence

The `FilterDialog` [app/projects/[projectId]/datasets/components/FilterDialog.js:20-40]() allows users to narrow down the dataset by:
- **Confirmation Status**: `confirmed` or `unconfirmed` [app/projects/[projectId]/datasets/components/FilterDialog.js:59-60]().
- **Content Properties**: Presence of CoT (Chain of Thought) or Distillation status [app/projects/[projectId]/datasets/components/FilterDialog.js:68-96]().
- **Quality Score**: A range slider from 0 to 5 [app/projects/[projectId]/datasets/components/FilterDialog.js:103-116]().
- **Origin**: Search by source chunk name or note keywords [app/projects/[projectId]/datasets/components/FilterDialog.js:148-186]().

Sources: [app/projects/[projectId]/datasets/components/FilterDialog.js:44-194]()

## Dataset Detail and Editing

Individual datasets are managed through the `EditableField` component, which supports rich text and multimodal data types.

### EditableField Functionality

The `EditableField` [components/datasets/EditableField.js:95-108]() provides a unified interface for editing questions, answers, and CoT:

1.  **Markdown Support**: Users can toggle between raw text and Markdown rendering using `ReactMarkdown` [components/datasets/EditableField.js:74-82]().
2.  **Multimodal Handling**: If the `answerType` is `label` or `custom_format`, it renders specialized views like Chips or formatted JSON blocks [components/datasets/EditableField.js:25-69]().
3.  **Metrics**: Real-time display of character counts and Token counts [components/datasets/EditableField.js:190-211]().
4.  **AI Optimization**: A trigger for `onOptimize` allows calling LLM services to improve the content [components/datasets/EditableField.js:222-231]().

### Metadata and Tagging

The `DatasetRatingSection` [components/datasets/DatasetRatingSection.js:19-30]() manages metadata updates:
- **Star Rating**: Updates the quality score [components/datasets/DatasetRatingSection.js:131-133]().
- **Tag Management**: Syncs project-wide tags and allows adding new ones [components/datasets/DatasetRatingSection.js:47-63]().
- **Eval Dataset Workflow**: Allows copying a dataset entry to the evaluation set [components/datasets/DatasetRatingSection.js:146-172]() or generating evaluation variants (e.g., multiple choice) from open-ended questions [components/datasets/DatasetRatingSection.js:175-210]().

### AI Evaluation Workflow

The system supports automated quality assessment via evaluation services.

```mermaid
graph TB
    subgraph "Evaluation Data Flow"
        Trigger["UI Trigger<br/>onEvaluate(ids)"]
        API["POST /api/projects/[id]/datasets/[id]/evaluate<br/>app/api/.../evaluate/route.js"]
        Service["evaluationService<br/>lib/services/datasets/evaluation.js"]
    end
    
    Trigger --> API
    API --> Service
    Service --"LLM Scoring"--> API
```

The evaluation process uses a judge model to score the Q&A pair on a scale of 1-5 and provide justifications.

Sources: [components/datasets/EditableField.js:115-132](), [components/datasets/DatasetRatingSection.js:73-128](), [lib/services/datasets/evaluation.js:1-20]()

## Specialized Viewers

### Source Chunk Viewing
The `ChunkViewDialog` [components/text-split/ChunkViewDialog.js:9-32]() allows users to view the original source text from which a dataset entry was generated. This is critical for manual verification of factual accuracy.

### Custom Splitting and Markdown
The `MarkdownViewDialog` [components/text-split/MarkdownViewDialog.js:27-76]() provides a "Custom Split Mode". Users can select text in a Markdown preview to manually define split points [components/text-split/MarkdownViewDialog.js:99-124](), which are then sent to the `/custom-split` API [components/text-split/MarkdownViewDialog.js:198-204]().

### Evaluation Task Details
For formal evaluation tasks, the `QuestionCard` [app/projects/[projectId]/eval-tasks/[taskId]/components/QuestionCard.js:31-43]() provides a detailed comparison between:
- The **Ground Truth** (correctAnswer).
- The **Model Answer** (modelAnswer).
- The **Judge's Reasoning** (judgeResponse) [app/projects/[projectId]/eval-tasks/[taskId]/components/QuestionCard.js:121-137]().

### Blind Test Interface
The `BlindTestInProgress` [app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js:189-200]() and `ResultDetailList` [app/projects/[projectId]/blind-test-tasks/components/ResultDetailList.js:1-15]() components handle the Arena/Blind Test workflow. They support:
- **Streaming Answers**: Side-by-side display of two model outputs [app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js:35-53]().
- **Thinking Process**: Rendering of reasoning/CoT within `<think>` tags or specific thinking fields [app/projects/[projectId]/blind-test-tasks/components/ResultDetailList.js:18-32]().
- **Voting**: Recording user preference between models [app/projects/[projectId]/blind-test-tasks/components/ResultDetailList.js:158-182]().

Sources: [components/text-split/ChunkViewDialog.js:12-30](), [components/text-split/MarkdownViewDialog.js:113-124](), [app/projects/[projectId]/eval-tasks/[taskId]/components/QuestionCard.js:140-192](), [app/projects/[projectId]/blind-test-tasks/components/ResultDetailList.js:34-68]()

---

# Page: Multi-Turn Conversation Interface

# Multi-Turn Conversation Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/dataset-conversations/[conversationId]/route.js](app/api/projects/[projectId]/dataset-conversations/[conversationId]/route.js)
- [app/api/projects/[projectId]/dataset-conversations/tags/route.js](app/api/projects/[projectId]/dataset-conversations/tags/route.js)
- [app/globals.css](app/globals.css)
- [app/projects/[projectId]/multi-turn/[conversationId]/page.js](app/projects/[projectId]/multi-turn/[conversationId]/page.js)
- [app/projects/[projectId]/multi-turn/[conversationId]/useConversationDetails.js](app/projects/[projectId]/multi-turn/[conversationId]/useConversationDetails.js)
- [app/projects/[projectId]/multi-turn/components/ConversationTable.js](app/projects/[projectId]/multi-turn/components/ConversationTable.js)
- [app/projects/[projectId]/multi-turn/components/SearchBar.js](app/projects/[projectId]/multi-turn/components/SearchBar.js)
- [app/projects/[projectId]/multi-turn/hooks/useMultiTurnData.js](app/projects/[projectId]/multi-turn/hooks/useMultiTurnData.js)
- [app/projects/[projectId]/multi-turn/page.js](app/projects/[projectId]/multi-turn/page.js)
- [app/projects/[projectId]/text-split/useFileProcessing.js](app/projects/[projectId]/text-split/useFileProcessing.js)
- [components/conversations/ConversationContent.js](components/conversations/ConversationContent.js)
- [components/conversations/ConversationHeader.js](components/conversations/ConversationHeader.js)
- [components/conversations/ConversationMetadata.js](components/conversations/ConversationMetadata.js)
- [components/conversations/ConversationRatingSection.js](components/conversations/ConversationRatingSection.js)
- [lib/db/dataset-conversations.js](lib/db/dataset-conversations.js)

</details>



The Multi-Turn Conversation Interface provides a specialized environment for managing, reviewing, and exporting complex dialogue datasets. Unlike standard single-turn Q&A, this interface supports nested message structures (ShareGPT format), role-playing scenarios, and quality-based filtering for multi-round interactions.

## 1. Interface Overview

The interface is divided into a high-level list view for batch management and a granular detail view for individual conversation editing and rating.

### Data Flow Architecture
The following diagram illustrates the interaction between the frontend hooks, API routes, and the Prisma database layer for multi-turn data.

**Conversation Management Data Flow**
```mermaid
graph TD
    subgraph "Frontend Space (React)"
        A["MultiTurnDatasetPage [app/projects/[projectId]/multi-turn/page.js]"]
        B["useMultiTurnData [app/projects/[projectId]/multi-turn/hooks/useMultiTurnData.js]"]
        C["useConversationDetails [app/projects/[projectId]/multi-turn/[conversationId]/useConversationDetails.js]"]
    end

    subgraph "API Space (Next.js)"
        D["/api/projects/[projectId]/dataset-conversations [app/api/projects/[projectId]/dataset-conversations/route.js]"]
        E["/api/projects/[projectId]/dataset-conversations/[id] [app/api/projects/[projectId]/dataset-conversations/[conversationId]/route.js]"]
    end

    subgraph "Database Space (Prisma)"
        F["getDatasetConversationsByPagination [lib/db/dataset-conversations.js]"]
        G["updateDatasetConversation [lib/db/dataset-conversations.js]"]
        H["db.datasetConversations (SQLite Table)"]
    end

    A --> B
    B -- "fetch()" --> D
    D -- "calls" --> F
    F -- "queries" --> H
    
    C -- "PUT / GET" --> E
    E -- "calls" --> G
    G -- "updates" --> H
```
**Sources:** [app/projects/[projectId]/multi-turn/hooks/useMultiTurnData.js:73-84](), [app/api/projects/[projectId]/dataset-conversations/[conversationId]/route.js:66-135](), [lib/db/dataset-conversations.js:79-111]()

## 2. Conversation List View

The list view uses `ConversationTable` to display multi-turn datasets with columns for the first question, scenario description, round count, and AI model used.

### Key Features
- **Search and Filtering**: Users can filter by Role A, Role B, Scenario, Score Range, and Confirmation status [lib/db/dataset-conversations.js:7-44]().
- **Batch Operations**: Supports batch deletion of selected items or all items matching current filters using `deleteConversationsConcurrently` which processes 10 deletions at a time [app/projects/[projectId]/multi-turn/hooks/useMultiTurnData.js:176-202]().
- **Export**: Generates a JSON file containing the dataset in a format compatible with fine-tuning tools [app/projects/[projectId]/multi-turn/hooks/useMultiTurnData.js:99-127]().

**UI to Code Entity Mapping (List View)**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Search["Search Bar"]
        Table["Conversation Table"]
        Filters["Filter Dialog"]
        Rating["Rating Chip"]
    end

    subgraph "Code Entity Space"
        Search --> SB["SearchBar.js [app/projects/[projectId]/multi-turn/components/SearchBar.js]"]
        Table --> CT["ConversationTable.js [app/projects/[projectId]/multi-turn/components/ConversationTable.js]"]
        Filters --> FD["FilterDialog.js [app/projects/[projectId]/multi-turn/components/FilterDialog.js]"]
        Rating --> RC["RatingChip.js [app/projects/[projectId]/multi-turn/components/RatingChip.js]"]
        
        SB --> Hook["useMultiTurnData.js"]
        CT --> Hook
    end
```
**Sources:** [app/projects/[projectId]/multi-turn/page.js:67-103](), [app/projects/[projectId]/multi-turn/components/ConversationTable.js:22-41](), [app/projects/[projectId]/multi-turn/hooks/useMultiTurnData.js:176-202]()

## 3. Conversation Detail Page

The detail page allows for deep inspection of message history and metadata. It is managed by the `useConversationDetails` hook [app/projects/[projectId]/multi-turn/[conversationId]/useConversationDetails.js:11]().

### Message Editing
The `ConversationContent` component renders messages as a list. When `editMode` is active, the `updateMessageContent` function updates the `editData.messages` state, allowing users to correct AI-generated responses [app/projects/[projectId]/multi-turn/[conversationId]/useConversationDetails.js:151-155]().

### Metadata and Rating
The `ConversationRatingSection` provides tools for qualitative assessment:
- **Star Rating**: Maps to the `score` field in the database via `updateMetadata` [components/conversations/ConversationRatingSection.js:122-124]().
- **Tagging**: Fetches project-wide tags from `/api/projects/[projectId]/dataset-conversations/tags` and allows adding new ones to the conversation [components/conversations/ConversationRatingSection.js:38-53]().
- **Notes**: A text area for internal reviewer comments [components/conversations/ConversationRatingSection.js:166-171]().
- **AI Evaluation**: Displays automated assessment results if available in the `aiEvaluation` field [components/conversations/ConversationRatingSection.js:186-198]().

**Sources:** [app/projects/[projectId]/multi-turn/[conversationId]/page.js:85-122](), [components/conversations/ConversationRatingSection.js:63-119](), [app/projects/[projectId]/multi-turn/[conversationId]/useConversationDetails.js:151-155]()

## 4. Technical Implementation

### Data Persistence
Multi-turn data is stored in the `datasetConversations` table. The system stores the full message array as a stringified JSON in the `rawMessages` field when updating via the API [app/api/projects/[projectId]/dataset-conversations/[conversationId]/route.js:100-103]().

### Navigation System
To facilitate rapid review, the detail page includes "Previous" and "Next" navigation. This is implemented by `getConversationNavigationItems` which queries the database for records with `createAt` timestamps immediately before (`lt`) or after (`gt`) the current record [lib/db/dataset-conversations.js:217-243]().

### Export Logic
The export function [app/projects/[projectId]/multi-turn/hooks/useMultiTurnData.js:99-127]() triggers a specialized API endpoint that retrieves all conversations for the project. The data is then transformed into a Blob and downloaded as a JSON file.

| Feature | Implementation Detail | File Path |
| :--- | :--- | :--- |
| **Pagination** | `getDatasetConversationsByPagination` | `lib/db/dataset-conversations.js` |
| **Batch Delete** | `deleteConversationsConcurrently` (10 at a time) | `useMultiTurnData.js` |
| **Navigation** | `getConversationNavigationItems` | `lib/db/dataset-conversations.js` |
| **Metadata** | `ConversationMetadata` (Model, Rounds, Roles) | `ConversationMetadata.js` |

**Sources:** [lib/db/dataset-conversations.js:79](), [app/projects/[projectId]/multi-turn/hooks/useMultiTurnData.js:176](), [components/conversations/ConversationMetadata.js:10-77](), [app/api/projects/[projectId]/dataset-conversations/[conversationId]/route.js:100-103]()

---

# Page: Configuration & Settings

# Configuration & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/model-config/route.js](app/api/projects/[projectId]/model-config/route.js)
- [app/api/projects/[projectId]/tasks/route.js](app/api/projects/[projectId]/tasks/route.js)
- [app/projects/[projectId]/settings/page.js](app/projects/[projectId]/settings/page.js)
- [components/Navbar/ActionButtons.js](components/Navbar/ActionButtons.js)
- [components/settings/BasicSettings.js](components/settings/BasicSettings.js)
- [components/settings/ModelSettings.js](components/settings/ModelSettings.js)
- [hooks/useSnackbar.js](hooks/useSnackbar.js)
- [lib/llm/prompts/addLabel.js](lib/llm/prompts/addLabel.js)
- [lib/llm/prompts/answer.js](lib/llm/prompts/answer.js)
- [lib/llm/prompts/label.js](lib/llm/prompts/label.js)
- [lib/llm/prompts/newAnswer.js](lib/llm/prompts/newAnswer.js)
- [lib/llm/prompts/optimizeCot.js](lib/llm/prompts/optimizeCot.js)
- [lib/llm/prompts/question.js](lib/llm/prompts/question.js)

</details>



This document provides an overview of the configuration and settings system in Easy Dataset. The application utilizes a combination of project-level task configurations, global model provider settings, and customizable prompts to control the behavior of the data processing pipeline.

For detailed information on specific areas, please refer to the child pages:
- [Task Settings](#6.1) — Detailed text splitting, question generation, and PDF processing parameters.
- [Model Configuration](#6.2) — Managing LLM providers, API keys, and model-specific parameters.
- [Custom Prompts](#6.3) — Overriding default system prompts for different languages and tasks.

## Settings Architecture Overview

The configuration system is split between database-backed records (for model configurations and project metadata) and file-based storage for task-specific parameters. The main entry point for these settings is the `SettingsPage` which organizes configuration into four tabs: `BASIC`, `MODEL`, `TASK`, and `PROMPTS` [app/projects/[projectId]/settings/page.js:15-20]().

### Configuration Flow Diagram

```mermaid
graph TD
    subgraph "Frontend UI [components/settings/]"
        BasicSettings["BasicSettings.js"]
        ModelSettings["ModelSettings.js"]
        TaskSettings["TaskSettings.js"]
        PromptSettings["PromptSettings.js"]
    end
    
    subgraph "API Layer [app/api/projects/]"
        ProjectAPI["/[projectId]/route.js"]
        ModelAPI["/[projectId]/model-config/route.js"]
        TaskAPI["/[projectId]/tasks/route.js"]
    end
    
    subgraph "Persistence"
        SQLite["SQLite (via Prisma)"]
        TaskJSON["task-config.json"]
    end

    BasicSettings --> ProjectAPI
    ModelSettings --> ModelAPI
    TaskSettings --> TaskAPI
    PromptSettings --> TaskAPI
    
    ProjectAPI --> SQLite
    ModelAPI --> SQLite
    TaskAPI --> TaskJSON
    TaskAPI --> SQLite
```
**Sources:** [app/projects/[projectId]/settings/page.js:9-20](), [components/settings/ModelSettings.js:151-162](), [app/api/projects/[projectId]/tasks/route.js:96-100](), [components/settings/BasicSettings.js:52-63]()

## Basic Project Settings

Basic settings allow for the modification of project metadata. While the Project ID is immutable once created, the name and description can be updated via the `BasicSettings` component [components/settings/BasicSettings.js:8-14]().

- **Project ID**: A unique identifier used for directory naming and database relations [components/settings/BasicSettings.js:93-100]().
- **Name/Description**: User-defined labels for project organization [components/settings/BasicSettings.js:101-121]().

**Sources:** [components/settings/BasicSettings.js:42-49](), [components/settings/BasicSettings.js:93-100]()

## Model Configuration

Easy Dataset supports a wide range of LLM providers. Configurations are managed at the project level, allowing different projects to use different models or API keys. The system handles endpoint normalization, such as removing `/chat/completions` suffixes automatically [app/api/projects/[projectId]/model-config/route.js:7-16]().

### Model Entity Mapping

```mermaid
graph LR
    subgraph "Model Configuration Space"
        ModelConfigForm["modelConfigForm (State)"]
        ModelSettingsComp["ModelSettings Component"]
    end

    subgraph "Code Entity Space"
        DB_ModelConfig["Table: ModelConfig"]
        API_Providers["/api/llm/providers"]
        LLM_Client["LLMClient Class"]
        DEFAULT_MODEL["DEFAULT_MODEL_SETTINGS"]
    end

    ModelSettingsComp -- "manages" --> ModelConfigForm
    ModelConfigForm -- "persists to" --> DB_ModelConfig
    ModelSettingsComp -- "fetches from" --> API_Providers
    DB_ModelConfig -- "uses defaults" --> DEFAULT_MODEL
    DB_ModelConfig -- "instantiates" --> LLM_Client
```
**Sources:** [components/settings/ModelSettings.js:66-80](), [app/api/projects/[projectId]/model-config/route.js:19-57](), [app/api/projects/[projectId]/model-config/route.js:2-3]()

### Key Model Settings
- **Endpoint & API Key**: Connection details for providers. Ollama is treated uniquely as it often does not require an API key [components/settings/ModelSettings.js:90-93]().
- **Parameters**: `temperature`, `maxTokens`, `topP`, and `topK` [components/settings/ModelSettings.js:75-78]().
- **Validation**: `maxTokens` must be a positive integer [app/api/projects/[projectId]/model-config/route.js:91-95]().

For details, see [Model Configuration](#6.2).

**Sources:** [components/settings/ModelSettings.js:66-80](), [app/api/projects/[projectId]/model-config/route.js:85-95]()

## Task Settings

Task settings define how documents are ingested and processed. These are persisted in a `task-config.json` file within the project's filesystem root [app/api/projects/[projectId]/tasks/route.js:96-100]().

- **Text Splitting**: Strategies for breaking down large documents into chunks.
- **Question Generation**: Parameters governing how many questions to generate per chunk.
- **Language**: Default language for tasks (e.g., `zh-CN`, `en`) [app/api/projects/[projectId]/tasks/route.js:135]().

For details, see [Task Settings](#6.1).

**Sources:** [app/api/projects/[projectId]/tasks/route.js:68-107](), [app/api/projects/[projectId]/tasks/route.js:128-141]()

## Custom Prompts

The system utilizes a template-based prompt management layer. Prompts are localized and can be overridden at the project level to specialize the AI's behavior for specific domains.

| Task Area | Prompt Entity | Role |
| :--- | :--- | :--- |
| **Question Gen** | `QUESTION_PROMPT` | Extracting questions from text chunks [lib/llm/prompts/question.js:3-50]() |
| **Answer Gen** | `ANSWER_PROMPT` | Generating grounded answers [lib/llm/prompts/answer.js:4-39]() |
| **Domain Tree** | `LABEL_PROMPT` | Building hierarchical taxonomies [lib/llm/prompts/label.js:3-57]() |
| **Optimization** | `NEW_ANSWER_PROMPT` | Refining answers based on user feedback [lib/llm/prompts/newAnswer.js:3-39]() |
| **COT** | `OPTIMIZE_COT_PROMPT` | Cleaning Chain-of-Thought reasoning [lib/llm/prompts/optimizeCot.js:3-34]() |

For details, see [Custom Prompts](#6.3).

**Sources:** [lib/llm/prompts/question.js:3-50](), [lib/llm/prompts/answer.js:4-39](), [lib/llm/prompts/label.js:3-57](), [lib/llm/prompts/newAnswer.js:3-39]()

---

# Page: Task Settings

# Task Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/dataset-conversations/export/route.js](app/api/projects/[projectId]/dataset-conversations/export/route.js)
- [components/settings/TaskSettings.js](components/settings/TaskSettings.js)
- [components/text-split/components/PdfProcessingDialog.js](components/text-split/components/PdfProcessingDialog.js)
- [constant/setting.js](constant/setting.js)
- [hooks/useTaskSettings.js](hooks/useTaskSettings.js)
- [lib/file/file-process/pdf/mineru-local.js](lib/file/file-process/pdf/mineru-local.js)
- [lib/file/text-splitter.js](lib/file/text-splitter.js)
- [lib/util/domain-tree.js](lib/util/domain-tree.js)

</details>



## Purpose and Scope

Task Settings define the configuration parameters that control text processing, question generation, PDF parsing, and dataset generation workflows within a project. Each project maintains its own task settings, which are persisted in a `task-config.json` file in the project directory [lib/file/text-splitter.js:20-21](). These settings affect how files are split into chunks, how questions are generated, which PDF processing strategy is used, and how multi-turn conversations are structured.

For information about Model Configuration (LLM provider settings), see [Model Configuration](#6.2). For information about Custom Prompts, see [Custom Prompts](#6.3).

---

## Settings Categories

Task Settings are organized into five main categories:

| Category | Purpose | Key Parameters |
|----------|---------|----------------|
| **Text Split Settings** | Control how documents are chunked | Split type, chunk size, overlap, separators |
| **Question Generation Settings** | Control question generation behavior | Question length, concurrency limit, mask removal probability |
| **PDF Settings** | Configure PDF processing methods | MinerU token, local URL, vision concurrency |
| **HuggingFace Settings** | Configure HuggingFace Hub integration | API token for dataset publishing |
| **Multi-turn Conversation Settings** | Control multi-turn dataset generation | System prompt, scenario, rounds, role definitions |

Sources: [components/settings/TaskSettings.js:110-534](), [constant/setting.js:1-24]()

---

## Text Split Settings

### Split Type Selection

The system supports six distinct text splitting strategies, each optimized for different content types [lib/file/text-splitter.js:43-161]():

```mermaid
graph TB
    subgraph SplitTypes["Split Type Options"]
        markdown["markdown<br/>Default Strategy"]
        recursive["recursive<br/>RecursiveCharacterTextSplitter"]
        text["text<br/>CharacterTextSplitter"]
        token["token<br/>TokenTextSplitter"]
        code["code<br/>Language-Aware Splitter"]
        custom["custom<br/>Custom Separator"]
    end
    
    subgraph Parameters["Type-Specific Parameters"]
        md_params["minLength: 2500<br/>maxLength: 4000"]
        rec_params["chunkSize: 1500<br/>chunkOverlap: 200<br/>separators: [|,##,>,- ]"]
        text_params["chunkSize: 1500<br/>chunkOverlap: 200<br/>separator: \\n\\n"]
        token_params["chunkSize: 1500<br/>chunkOverlap: 200"]
        code_params["chunkSize: 1500<br/>chunkOverlap: 200<br/>splitLanguage: js"]
        custom_params["customSeparator: ---"]
    end
    
    markdown --> md_params
    recursive --> rec_params
    text --> text_params
    token --> token_params
    code --> code_params
    custom --> custom_params
```

**Split Type: Markdown (Default)**

The default strategy uses a custom markdown-aware splitter that respects document structure [lib/file/text-splitter.js:148-160]():

- **`textSplitMinLength`** (default: 2500): Minimum chunk size in characters [constant/setting.js:3]()
- **`textSplitMaxLength`** (default: 4000): Maximum chunk size in characters [constant/setting.js:4]()
- **Implementation**: `markdownSplitter.splitMarkdown` in `lib/file/text-splitter.js` [lib/file/text-splitter.js:148]()

**Split Type: Recursive**

Uses LangChain's `RecursiveCharacterTextSplitter` with configurable separators [lib/file/text-splitter.js:108-125]():

- **`chunkSize`** (default: 1500): Target chunk size [lib/file/text-splitter.js:36]()
- **`chunkOverlap`** (default: 200): Overlap between chunks [lib/file/text-splitter.js:37]()
- **`separators`** (default: `['|', '##', '>', '-']`): Array of separator strings [lib/file/text-splitter.js:39]()
- **`separatorsInput`**: Comma-separated string representation for UI input [components/settings/TaskSettings.js:70-74]()

**Split Type: Text**

Uses `CharacterTextSplitter` with a single separator [lib/file/text-splitter.js:45-50]():

- **`separator`** (default: `'\\n\\n'`): String to split on [lib/file/text-splitter.js:38]()

**Split Type: Token**

Uses `TokenTextSplitter` for token-based chunking [lib/file/text-splitter.js:65-69]():

- **`chunkSize`**: Number of tokens per chunk
- **`chunkOverlap`**: Token overlap between chunks

**Split Type: Code**

Uses `RecursiveCharacterTextSplitter.fromLanguage()` for language-aware code splitting [lib/file/text-splitter.js:89-93]():

- **`splitLanguage`** (default: 'js'): Programming language [lib/file/text-splitter.js:40]()
- Supported languages include JavaScript, Python, Java, Go, Ruby, C++, C, C#, PHP, Rust, TypeScript, Swift, Kotlin, Scala [components/settings/TaskSettings.js:274-300]()

**Split Type: Custom**

Splits text on a user-defined separator [lib/file/text-splitter.js:126-145]():

- **`customSeparator`** (default: '---'): Custom separator string [lib/file/text-splitter.js:128]()
- Filters out empty chunks after splitting [lib/file/text-splitter.js:130]()

Sources: [components/settings/TaskSettings.js:119-328](), [lib/file/text-splitter.js:18-162](), [constant/setting.js:2-4]()

### Text Splitter Implementation Flow

```mermaid
flowchart LR
    TaskSettings["TaskSettings.js"] -->|"PUT /api/projects/{projectId}/tasks"| API["route.js"]
    API -->|"fs.promises.writeFile"| ConfigFile["task-config.json"]
    
    SplitRequest["splitProjectFile()"] -->|"fs.promises.readFile"| ConfigFile
    ConfigFile -->|"Load taskConfig"| splitFileByType["splitFileByType()"]
    
    splitFileByType -->|"splitType=markdown"| MD["markdownSplitter.splitMarkdown()"]
    splitFileByType -->|"splitType=recursive"| Recursive["RecursiveCharacterTextSplitter"]
    splitFileByType -->|"splitType=text"| Text["CharacterTextSplitter"]
    splitFileByType -->|"splitType=token"| Token["TokenTextSplitter"]
    splitFileByType -->|"splitType=code"| Code["fromLanguage()"]
    splitFileByType -->|"splitType=custom"| Custom["String.split()"]
    
    MD -->|"savedChunks"| Save["saveChunks()"]
    Recursive -->|"savedChunks"| Save
    Text -->|"savedChunks"| Save
    Token -->|"savedChunks"| Save
    Code -->|"savedChunks"| Save
    Custom -->|"savedChunks"| Save
```

Sources: [lib/file/text-splitter.js:18-162](), [lib/file/text-splitter.js:170-214](), [components/settings/TaskSettings.js:78-84]()

---

## Question Generation Settings

These settings control the question generation workflow:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `questionGenerationLength` | number | 240 | Maximum number of questions to generate per batch [constant/setting.js:5]() |
| `questionMaskRemovingProbability` | number | 60 | Probability (%) of removing question marks from generated questions [constant/setting.js:6]() |
| `concurrencyLimit` | number | 5 | Number of concurrent question generation requests [constant/setting.js:8]() |

Sources: [components/settings/TaskSettings.js:342-389](), [constant/setting.js:2-8]()

---

## PDF Processing Settings

### MinerU Configuration

MinerU provides advanced PDF parsing capabilities. The system supports both Cloud API and Local instances [components/text-split/components/PdfProcessingDialog.js:149-164]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `minerUToken` | string | API token for MinerU cloud service [components/settings/TaskSettings.js:401]() |
| `minerULocalUrl` | string | URL for local MinerU instance [components/settings/TaskSettings.js:411]() |

**Local MinerU Integration**:
When using local MinerU, the system sends the PDF file to the configured `minerULocalUrl` via a POST request to the `file_parse` endpoint [lib/file/file-process/pdf/mineru-local.js:7-40]().

### Vision Model Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `visionConcurrencyLimit` | number | 5 | Number of concurrent vision API requests for PDF processing [constant/setting.js:9]() |

The `PdfProcessingDialog` component checks for configured vision models to enable the "Custom Vision Model" strategy [components/text-split/components/PdfProcessingDialog.js:109]().

Sources: [components/settings/TaskSettings.js:394-431](), [components/text-split/components/PdfProcessingDialog.js:91-188](), [lib/file/file-process/pdf/mineru-local.js:1-64]()

---

## Multi-turn Conversation Settings

These settings control the generation of multi-turn conversational datasets using the ShareGPT format [app/api/projects/[projectId]/dataset-conversations/export/route.js:34-48]().

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `multiTurnSystemPrompt` | string | "" | System-level context for conversations [constant/setting.js:11]() |
| `multiTurnScenario` | string | "" | Specific scenario for the interaction [constant/setting.js:12]() |
| `multiTurnRounds` | number | 3 | Number of conversation rounds [constant/setting.js:13]() |
| `multiTurnRoleA` | string | "" | Behavior definition for Role A [constant/setting.js:14]() |
| `multiTurnRoleB` | string | "" | Behavior definition for Role B [constant/setting.js:15]() |

The `useTaskSettings` hook ensures `multiTurnRounds` is treated as a number during data loading [hooks/useTaskSettings.js:38-40]().

Sources: [components/settings/TaskSettings.js:452-533](), [constant/setting.js:10-15](), [hooks/useTaskSettings.js:36-40]()

---

## Settings Storage and Persistence

### Storage Location

Task settings are stored per-project in the file system [lib/file/text-splitter.js:20-21]():

```
local-db/
  └── {projectId}/
      └── task-config.json
```

### Data Flow

```mermaid
sequenceDiagram
    participant UI as "TaskSettings.js"
    participant Hook as "useTaskSettings.js"
    participant API as "/api/projects/{projectId}/tasks"
    participant FS as "File System (task-config.json)"
    
    UI->>Hook: "useTaskSettings(projectId)"
    Hook->>API: "GET"
    API->>FS: "fs.promises.readFile"
    FS-->>API: "JSON Data"
    API-->>Hook: "data"
    Hook->>Hook: "Object.assign(DEFAULT_SETTINGS, data)"
    Hook-->>UI: "taskSettings"
    
    UI->>UI: "handleSettingChange(e)"
    UI->>API: "PUT (settingsToSave)"
    API->>FS: "fs.promises.writeFile"
    FS-->>API: "Success"
    API-->>UI: "setSuccess(true)"
```

### Default Values

The system defines global defaults in `constant/setting.js` [constant/setting.js:2-24](). When loading settings, if a project-specific config is missing or incomplete, the `useTaskSettings` hook merges the fetched data with `DEFAULT_SETTINGS` [hooks/useTaskSettings.js:32-35]().

Sources: [hooks/useTaskSettings.js:1-63](), [constant/setting.js:1-24](), [components/settings/TaskSettings.js:64-95]()

---

## User Interface Components

### TaskSettings Component

The `TaskSettings` component provides a comprehensive form for managing all project-specific task configurations [components/settings/TaskSettings.js:28]().

- **Dynamic Form**: Renders different input fields based on the selected `splitType` [components/settings/TaskSettings.js:181-328]().
- **Recursive Separators**: Allows users to input separators as a comma-separated string, which is then displayed as `Chip` components and converted back to an array on save [components/settings/TaskSettings.js:70-74](), [components/settings/TaskSettings.js:303-328]().
- **Fixed Save Action**: Features a save button fixed to the bottom of the screen for accessibility [components/settings/TaskSettings.js:556-581]().

### PDF Processing Dialog

The `PdfProcessingDialog` component serves as the interface for selecting PDF extraction strategies [components/text-split/components/PdfProcessingDialog.js:91]().

- **Conditional Rendering**: Options like "MinerU API" or "MinerU Local" are disabled if the corresponding tokens or URLs are missing from the project settings [components/text-split/components/PdfProcessingDialog.js:104-106]().
- **Vision Model Selection**: If vision models are configured, it allows selecting a specific vision model for extraction [components/text-split/components/PdfProcessingDialog.js:172-183]().

Sources: [components/settings/TaskSettings.js:1-584](), [components/text-split/components/PdfProcessingDialog.js:1-188]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/check-update/route.js](app/api/check-update/route.js)
- [app/api/llm/fetch-models/route.js](app/api/llm/fetch-models/route.js)
- [app/api/llm/model/route.js](app/api/llm/model/route.js)
- [app/api/llm/providers/route.js](app/api/llm/providers/route.js)
- [app/api/projects/[projectId]/model-config/route.js](app/api/projects/[projectId]/model-config/route.js)
- [app/api/projects/[projectId]/models/route.js](app/api/projects/[projectId]/models/route.js)
- [app/api/projects/[projectId]/tasks/route.js](app/api/projects/[projectId]/tasks/route.js)
- [app/api/projects/route.js](app/api/projects/route.js)
- [components/Navbar/ActionButtons.js](components/Navbar/ActionButtons.js)
- [components/settings/ModelSettings.js](components/settings/ModelSettings.js)

</details>



**Purpose**: This document explains how to configure Large Language Model (LLM) providers and their parameters in Easy Dataset. Model Configuration enables the system to connect to multiple LLM providers (OpenAI, Ollama, SiliconFlow, etc.) and customize inference parameters like temperature, max tokens, and top-p values for different use cases.

**Scope**: This page covers the model configuration data structure, provider abstraction system, configuration UI, and API endpoints. For general task settings including text splitting and question generation parameters, see [Task Settings](#6.1). For details on adding new providers, see [Custom LLM Providers](#10.1).

---

## Model Configuration Data Structure

Each project maintains a list of model configurations that define how to connect to and use different LLM providers. The configuration includes provider details, API credentials, model selection, and inference parameters.

### ModelConfig Schema

| Field | Type | Description |
|-------|------|-------------|
| `id` | String | Unique identifier for the configuration |
| `projectId` | String | Foreign key to the parent project |
| `providerId` | String | Provider identifier (e.g., 'openai', 'ollama') |
| `providerName` | String | Display name for the provider |
| `endpoint` | String | API endpoint URL |
| `apiKey` | String | API authentication key |
| `modelId` | String | Internal model identifier |
| `modelName` | String | Display name of the model |
| `type` | String | Model type: 'text' or 'vision' |
| `temperature` | Float | Sampling temperature (0.0-2.0) |
| `maxTokens` | Integer | Maximum tokens in response |
| `topP` | Float | Nucleus sampling parameter (0.0-1.0) |
| `topK` | Integer | Top-k sampling parameter (optional) |
| `status` | Integer | Active status flag (1 for active) |

**Database Relationships Diagram**

```mermaid
erDiagram
    "Project" ||--o{ "ModelConfig" : "has configurations"
    "ModelConfig" }o--|| "Provider" : "connects to"
    "Project" ||--|| "ModelConfig" : "defaultModelConfigId"
    
    "Project" {
        string id PK
        string defaultModelConfigId FK
    }
    
    "ModelConfig" {
        string id PK
        string projectId FK
        string providerId FK
        string providerName
        string endpoint
        string apiKey
        string modelId
        string modelName
        string type
        float temperature
        int maxTokens
        float topP
        int topK
        int status
    }
```

**Sources**: [app/api/projects/[projectId]/model-config/route.js:31-47](), [components/settings/ModelSettings.js:66-80]()

---

## LLM Provider System

The system uses a provider abstraction layer that allows uniform interaction with different LLM services. Providers are defined in a central registry with default endpoints and models.

### Supported Providers

The system supports a wide range of providers including OpenAI, Ollama (local), SiliconFlow, DeepSeek, and various Chinese cloud providers like ZhiPu and Doubao.

### Provider Definition Structure

Each provider in the registry contains:

| Property | Description | Example |
|----------|-------------|---------|
| `id` | Unique provider identifier | `'openai'` |
| `name` | Display name | `'OpenAI'` |
| `defaultEndpoint` | Default API URL | `'https://api.openai.com/v1'` |

### Default Model Settings

The system defines default inference parameters in `DEFAULT_MODEL_SETTINGS`:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `temperature` | 0.7 | Controls randomness in generation |
| `maxTokens` | 8192 | Maximum response length |
| `topP` | 0.9 | Nucleus sampling threshold |

**Sources**: [app/api/projects/[projectId]/model-config/route.js:2-3](), [components/settings/ModelSettings.js:33]()

---

## Configuration Management Interface

The `ModelSettings` component provides a user interface for managing model configurations within a project. It allows users to add, edit, and test connections to various LLM providers.

### ModelSettings Component Architecture

```mermaid
graph TB
    subgraph "ModelSettings Component [components/settings/ModelSettings.js]"
        ModelSettings["ModelSettings Component"]
        
        subgraph "State Management (Jotai & React)"
            modelConfigListAtom["modelConfigListAtom [lib/store.js]"]
            selectedModelInfoAtom["selectedModelInfoAtom [lib/store.js]"]
            providerList["providerList State"]
            healthStatusMap["healthStatusMap State"]
        end
        
        subgraph "UI Elements"
            ConfigList["Configured Model Cards"]
            AddButton["Add Model Button"]
            EditDialog["ModelConfig Dialog Form"]
            HealthCheck["Batch Health Check"]
        end
        
        subgraph "API Routes"
            GetProviders["GET /api/llm/providers"]
            GetConfig["GET /api/projects/[id]/model-config"]
            SaveConfig["POST /api/projects/[id]/model-config"]
            RefreshModels["POST /api/llm/model"]
            FetchRemoteModels["POST /api/llm/fetch-models"]
        end
    end
    
    ModelSettings --> modelConfigListAtom
    ModelSettings --> providerList
    
    AddButton --> EditDialog
    EditDialog --> FetchRemoteModels
    EditDialog --> SaveConfig
    ModelSettings --> GetProviders
    ModelSettings --> GetConfig
```

### Configuration Dialog Workflow

1. **Provider Selection**: Users select from a list of predefined providers or enter a custom one. Selecting a provider automatically populates the default `endpoint`. [components/settings/ModelSettings.js:164-189]()
2. **Endpoint Normalization**: The system automatically strips `/chat/completions` from endpoints to maintain a base URL. [app/api/projects/[projectId]/model-config/route.js:7-16]()
3. **Model Discovery**: Users can fetch available models directly from the provider's API. For Ollama, the system targets `/api/tags`, while for OpenAI-compatible providers, it targets `/models`. [app/api/llm/fetch-models/route.js:15-27]()
4. **Parameter Tuning**: Temperature (0.0 to 2.0) and Max Tokens (up to 131,072) can be adjusted via sliders. [components/settings/ModelSettings.js:51-76]()

### Validation Logic

A model is considered "configured" if it meets specific criteria:
- **Ollama**: Requires both an `endpoint` and a `modelId`. [components/settings/ModelSettings.js:90-92]()
- **Other Providers**: Require `endpoint`, `apiKey`, and `modelId`. [components/settings/ModelSettings.js:94-95]()

**Sources**: [components/settings/ModelSettings.js:46-220](), [app/api/projects/[projectId]/model-config/route.js:59-103](), [app/api/llm/fetch-models/route.js:5-58]()

---

## Model Configuration APIs

The backend provides RESTful APIs for managing model configurations at the project level.

### GET /api/projects/[projectId]/model-config

**Purpose**: Retrieve all model configurations for a project. If none exist, initializes default configurations for all supported providers.

**Logic**:
1. Fetches configurations from database via `getModelConfigByProjectId`. [app/api/projects/[projectId]/model-config/route.js:26]()
2. If empty, iterates through `MODEL_PROVIDERS` to create initial records using `createInitModelConfig`. [app/api/projects/[projectId]/model-config/route.js:27-49]()
3. Returns the list along with the project's `defaultModelConfigId`. [app/api/projects/[projectId]/model-config/route.js:52]()

### POST /api/projects/[projectId]/model-config

**Purpose**: Create or update a model configuration.

**Validation and Normalization**:
- Normalizes the `endpoint` URL. [app/api/projects/[projectId]/model-config/route.js:76]()
- Ensures `modelId` and `modelName` are synchronized. [app/api/projects/[projectId]/model-config/route.js:78-84]()
- Validates that `maxTokens` is a positive integer. [app/api/projects/[projectId]/model-config/route.js:91-95]()

### POST /api/llm/fetch-models

**Purpose**: Proxies requests to LLM providers to retrieve available model lists.
- **Ollama**: Appends `/api/tags` and maps `name` to `modelId`. [app/api/llm/fetch-models/route.js:24-46]()
- **OpenAI-compatible**: Appends `/models` and maps `id` to `modelId`. [app/api/llm/fetch-models/route.js:26-55]()

**Sources**: [app/api/projects/[projectId]/model-config/route.js:19-103](), [app/api/llm/fetch-models/route.js:5-75]()

---

## Integration with Task System

Model configurations are essential for task execution (e.g., question generation, evaluation). When a task is created, the configuration is normalized and stored within the task record.

### Task Model Normalization Flow

```mermaid
sequenceDiagram
    participant UI as "Task Dialog"
    participant API as "POST /api/projects/[id]/tasks"
    participant Utils as "normalizeTaskModelInfo"
    participant DB as "Task Table"
    
    UI->>API: Submit Task (includes modelInfo)
    API->>Utils: normalizeTaskModelInfo(modelInfo)
    Note over Utils: 1. Parse JSON if string<br/>2. Strip /chat/completions from endpoint
    Utils-->>API: Normalized Object
    API->>DB: create({ data: { modelInfo: JSON.stringify(...) } })
```

**Sources**: [app/api/projects/[projectId]/tasks/route.js:9-36](), [app/api/projects/[projectId]/tasks/route.js:110-141]()

---

## Global Model Selection

The application features a global model selector in the navigation bar, allowing users to switch the active model context quickly across different project views.

- **Component**: `ModelSelect` is rendered within `ActionButtons` if the user is in a project detail view. [components/Navbar/ActionButtons.js:36]()
- **State**: Uses `selectedModelInfoAtom` to sync the active model across the UI. [components/settings/ModelSettings.js:61]()
- **Persistence**: When creating a new project, users can choose to reuse model configurations from an existing project. [app/api/projects/route.js:15-26]()

**Sources**: [components/Navbar/ActionButtons.js:21-37](), [components/settings/ModelSettings.js:60-61](), [app/api/projects/route.js:15-26]()

---

# Page: Custom Prompts

# Custom Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/chunks/[chunkId]/clean/route.js](app/api/projects/[projectId]/chunks/[chunkId]/clean/route.js)
- [app/api/projects/[projectId]/distill/questions/route.js](app/api/projects/[projectId]/distill/questions/route.js)
- [app/api/projects/[projectId]/distill/tags/route.js](app/api/projects/[projectId]/distill/tags/route.js)
- [app/api/projects/[projectId]/images/annotations/route.js](app/api/projects/[projectId]/images/annotations/route.js)
- [app/projects/[projectId]/images/components/annotation/AnswerInput.js](app/projects/[projectId]/images/components/annotation/AnswerInput.js)
- [app/projects/[projectId]/images/hooks/useAnnotation.js](app/projects/[projectId]/images/hooks/useAnnotation.js)
- [app/projects/[projectId]/settings/components/PromptEditDialog.js](app/projects/[projectId]/settings/components/PromptEditDialog.js)
- [app/projects/[projectId]/settings/components/PromptList.js](app/projects/[projectId]/settings/components/PromptList.js)
- [app/projects/[projectId]/settings/components/PromptSettings.js](app/projects/[projectId]/settings/components/PromptSettings.js)
- [app/projects/[projectId]/settings/page.js](app/projects/[projectId]/settings/page.js)
- [app/projects/[projectId]/text-split/useDataCleaning.js](app/projects/[projectId]/text-split/useDataCleaning.js)
- [components/distill/QuestionGenerationDialog.js](components/distill/QuestionGenerationDialog.js)
- [components/distill/TagGenerationDialog.js](components/distill/TagGenerationDialog.js)
- [components/settings/BasicSettings.js](components/settings/BasicSettings.js)
- [hooks/useSnackbar.js](hooks/useSnackbar.js)
- [lib/db/custom-prompts.js](lib/db/custom-prompts.js)
- [lib/llm/prompts/addLabel.js](lib/llm/prompts/addLabel.js)
- [lib/llm/prompts/answer.js](lib/llm/prompts/answer.js)
- [lib/llm/prompts/dataClean.js](lib/llm/prompts/dataClean.js)
- [lib/llm/prompts/distillQuestions.js](lib/llm/prompts/distillQuestions.js)
- [lib/llm/prompts/distillTags.js](lib/llm/prompts/distillTags.js)
- [lib/llm/prompts/enhancedAnswer.js](lib/llm/prompts/enhancedAnswer.js)
- [lib/llm/prompts/ga-generation.js](lib/llm/prompts/ga-generation.js)
- [lib/llm/prompts/imageAnswer.js](lib/llm/prompts/imageAnswer.js)
- [lib/llm/prompts/label.js](lib/llm/prompts/label.js)
- [lib/llm/prompts/labelRevise.js](lib/llm/prompts/labelRevise.js)
- [lib/llm/prompts/multiTurnConversation.js](lib/llm/prompts/multiTurnConversation.js)
- [lib/llm/prompts/newAnswer.js](lib/llm/prompts/newAnswer.js)
- [lib/llm/prompts/optimizeCot.js](lib/llm/prompts/optimizeCot.js)
- [lib/llm/prompts/question.js](lib/llm/prompts/question.js)
- [lib/services/clean.js](lib/services/clean.js)

</details>



This document describes the custom prompt system that allows users to override default AI prompts for various operations throughout Easy Dataset. Custom prompts enable fine-tuning of AI behavior for domain-specific datasets and specialized use cases.

For information about configuring LLM models and API settings, see [Model Configuration](). For general task settings that don't involve prompts, see [Task Settings]().

---

## Overview

The custom prompt system provides project-level control over the text prompts sent to LLM providers for different operations. The system supports:

- **Multiple Prompt Types**: Different prompts for question generation, answer generation, data distillation, domain tree creation, and data cleaning [lib/db/custom-prompts.js:174-230]().
- **Language Variants**: Separate prompt templates for Chinese (`zh-CN`), English (`en`), and Turkish (`tr`) [lib/db/custom-prompts.js:178-217]().
- **Project-Level Customization**: Each project can define its own prompts independent of other projects using a database-backed override system [lib/db/custom-prompts.js:11-31]().
- **Hierarchical Fallback**: Custom prompts override defaults, with fallback to system defaults when not specified [lib/llm/common/prompt-loader.js]().

---

## System Architecture

### Prompt Storage and Management

```mermaid
graph TB
    subgraph "Database Layer (SQLite via Prisma)"
        Projects["Projects Table"]
        CustomPrompts["CustomPrompts Table<br/>projectId, promptType, promptKey, language<br/>content, isActive"]
    end
    
    subgraph "Prompt Resolution Logic"
        PromptLoader["processPrompt (prompt-loader.js)"]
        DefaultPrompts["Default Prompts<br/>lib/llm/prompts/*.js"]
        DBServ["getCustomPrompt (custom-prompts.js)"]
    end
    
    subgraph "Code Entity Consumers"
        getLabelPrompt["getLabelPrompt (label.js)"]
        getQuestionPrompt["getQuestionPrompt (question.js)"]
        getAnswerPrompt["getAnswerPrompt (answer.js)"]
        getDistillQuestionsPrompt["getDistillQuestionsPrompt (distillQuestions.js)"]
    end
    
    Projects --> CustomPrompts
    
    getLabelPrompt --> PromptLoader
    getQuestionPrompt --> PromptLoader
    getAnswerPrompt --> PromptLoader
    getDistillQuestionsPrompt --> PromptLoader
    
    PromptLoader --> DBServ
    PromptLoader --> DefaultPrompts
    
    DBServ --> CustomPrompts
    CustomPrompts -.overrides.-> DefaultPrompts
```

**Sources**: [lib/db/custom-prompts.js:46-62](), [lib/llm/prompts/label.js:185-195](), [lib/llm/prompts/question.js:1-2](), [lib/llm/prompts/answer.js:111-122](), [lib/llm/prompts/distillQuestions.js:148-152]()

---

## Prompt Types and Templates

The system defines specific categories of prompts stored as constants in the `lib/llm/prompts/` directory.

### Core Prompt Categories

| Category | Prompt Key | Purpose | Variables |
|----------|------------|---------|-----------|
| **Generation** | `QUESTION_PROMPT` | Generate questions from text chunks [lib/llm/prompts/question.js:3-50]() | `{{text}}`, `{{number}}`, `{{gaPrompt}}` |
| **Generation** | `ANSWER_PROMPT` | Generate answers for questions [lib/llm/prompts/answer.js:4-39]() | `{{text}}`, `{{question}}`, `{{templatePrompt}}` |
| **Generation** | `ENHANCED_ANSWER_PROMPT` | MGA-stylized answer generation [lib/llm/prompts/enhancedAnswer.js:4-46]() | `{{text}}`, `{{question}}`, `{{gaPrompt}}` |
| **Labeling** | `LABEL_PROMPT` | Generate domain taxonomy tree [lib/llm/prompts/label.js:3-57]() | `{{text}}` |
| **Labeling** | `ADD_LABEL_PROMPT` | Match questions to existing labels [lib/llm/prompts/addLabel.js:3-57]() | `{{label}}`, `{{question}}` |
| **Distillation** | `DISTILL_TAGS_PROMPT` | Generate sub-tags for a topic [lib/llm/prompts/distillTags.js:3-47]() | `{{parentTag}}`, `{{count}}`, `{{path}}` |
| **Distillation** | `DISTILL_QUESTIONS_PROMPT` | Generate questions for a specific tag [lib/llm/prompts/distillQuestions.js:4-62]() | `{{currentTag}}`, `{{count}}`, `{{tagPath}}` |
| **Cleaning** | `DATA_CLEAN_PROMPT` | Clean and format raw text [lib/llm/prompts/dataClean.js:3-35]() | `{{text}}` |

**Sources**: [lib/db/custom-prompts.js:182-230](), [lib/llm/prompts/question.js:3-50](), [lib/llm/prompts/answer.js:4-39](), [lib/llm/prompts/distillQuestions.js:4-62](), [lib/llm/prompts/dataClean.js:3-35]()

---

## Implementation Details

### Prompt Processing Workflow

When an LLM operation is triggered (e.g., generating questions for a distilled tag), the system calls a specialized prompt getter function. This function invokes `processPrompt`, which prioritizes database overrides [lib/llm/prompts/distillQuestions.js:165-171]().

```mermaid
sequenceDiagram
    participant Route as Route Handler (distill/questions/route.js)
    participant Getter as distillQuestionsPrompt
    participant Loader as processPrompt
    participant DB as db.customPrompts
    participant LLM as LLMClient

    Route->>Getter: request(projectId, lang, params)
    Getter->>Loader: process(lang, 'distillQuestions', 'DISTILL_QUESTIONS_PROMPT', ...)
    Loader->>DB: findUnique(projectId, type, key, lang)
    alt Custom Prompt Exists
        DB-->>Loader: customContent
    else No Custom Prompt
        DB-->>Loader: null
        Loader->>Loader: use hardcoded defaultContent
    end
    Loader->>Loader: replaceVariables(content, params)
    Loader-->>Getter: finalPromptString
    Getter-->>Route: finalPromptString
    Route->>LLM: getResponseWithCOT(finalPromptString)
```

**Sources**: [app/api/projects/[projectId]/distill/questions/route.js:63-68](), [lib/llm/prompts/distillQuestions.js:165-175](), [lib/db/custom-prompts.js:46-62]()

### Variable Injection
Prompts use a mustache-style syntax for variables (e.g., `{{text}}`). The `processPrompt` utility handles the replacement of these placeholders with runtime data provided by the caller [lib/llm/prompts/answer.js:118-121]().

---

## User Interface: Prompt Settings

Users manage custom prompts via the **Project Settings > Prompt Config** tab [app/projects/[projectId]/settings/page.js:112]().

### UI Components
- **PromptList**: A vertical tab list displaying available prompt templates grouped by category (Generation, Labeling, Distillation, etc.) [app/projects/[projectId]/settings/components/PromptList.js:28-46]().
- **PromptEditDialog**: A full-screen editor for modifying prompt content. It allows users to save custom versions or delete them to restore defaults [app/projects/[projectId]/settings/components/PromptEditDialog.js:34-60]().
- **Language Switcher**: Prompts are language-specific; the interface allows editing variants for `zh-CN`, `en`, and `tr` [lib/db/custom-prompts.js:178-217]().

### CRUD Operations
The frontend interacts with the following backend services:
- `saveCustomPrompt`: Performs an `upsert` to create or update a custom template [lib/db/custom-prompts.js:73-100]().
- `deleteCustomPrompt`: Removes the override, causing the system to revert to the hardcoded default [lib/db/custom-prompts.js:110-127]().
- `getPromptTemplates`: Returns metadata (names, descriptions, and types) for all configurable prompts [lib/db/custom-prompts.js:172-181]().

**Sources**: [app/projects/[projectId]/settings/page.js:15-20](), [lib/db/custom-prompts.js:1-166](), [app/projects/[projectId]/settings/components/PromptSettings.js]()

---

## Specialized Prompt Systems

### Multi-Turn Conversation
Multi-turn prompts simulate roles. `ASSISTANT_REPLY_PROMPT` handles the AI response (Role B), while `NEXT_QUESTION_PROMPT` simulates a user (Role A) to drive the conversation forward [lib/llm/prompts/multiTurnConversation.js:4-61, 180-221]().

### Data Distillation
Distillation prompts are designed to generate synthetic data without direct reference text. `DISTILL_TAGS_PROMPT` creates hierarchy, and `DISTILL_QUESTIONS_PROMPT` generates questions based on the tag path and domain knowledge [lib/llm/prompts/distillTags.js:3-47](), [lib/llm/prompts/distillQuestions.js:4-62]().

### Image and Multimodal
`IMAGE_ANSWER_PROMPT` allows for visual-question-answering (VQA) datasets. It includes specific constraints for multimodal models to ensure answers are based on the visual content provided [lib/llm/prompts/imageAnswer.js:5-15]().

**Sources**: [lib/llm/prompts/multiTurnConversation.js:4-180](), [lib/llm/prompts/distillQuestions.js:4-62](), [lib/llm/prompts/imageAnswer.js:5-15]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/check-update/route.js](app/api/check-update/route.js)
- [app/api/llm/fetch-models/route.js](app/api/llm/fetch-models/route.js)
- [app/api/llm/model/route.js](app/api/llm/model/route.js)
- [app/api/llm/providers/route.js](app/api/llm/providers/route.js)
- [app/api/projects/route.js](app/api/projects/route.js)
- [constant/index.js](constant/index.js)
- [lib/api/chunk.js](lib/api/chunk.js)
- [lib/api/file.js](lib/api/file.js)
- [lib/api/index.js](lib/api/index.js)
- [lib/api/task.js](lib/api/task.js)
- [lib/file/file-process/check-file.js](lib/file/file-process/check-file.js)
- [lib/file/file-process/epub/index.js](lib/file/file-process/epub/index.js)
- [lib/file/file-process/get-content.js](lib/file/file-process/get-content.js)
- [lib/file/file-process/index.js](lib/file/file-process/index.js)
- [lib/file/file-process/utils.js](lib/file/file-process/utils.js)
- [lib/util/request.js](lib/util/request.js)

</details>



This document provides complete reference documentation for all backend API endpoints in Easy Dataset. The API is implemented using Next.js API Routes and follows RESTful conventions. All endpoints operate on project-scoped resources, with the project ID as a path parameter.

For information about the underlying database operations and data models, see [Database Schema](#3.2). For details on how the frontend consumes these APIs, see [Backend API Architecture](#3.4).

---

## API Architecture Overview

Easy Dataset's API is organized around projects and their resources. All API routes follow the pattern `/api/projects/[projectId]/{resource}` and use standard HTTP methods for CRUD operations.

### API Route Structure

```mermaid
graph TB
    subgraph "API Layer"
        BaseRoute["/api/projects/[projectId]"]
        
        SplitRoute["/files<br/>POST, GET, DELETE"]
        ChunksRoute["/chunks/[chunkId]"]
        QuestionsRoute["/chunks/[chunkId]/questions<br/>POST, GET"]
        GenQRoute["/generate-questions<br/>POST"]
        
        DatasetsRoute["/datasets<br/>GET, POST, PATCH, DELETE"]
        OptimizeRoute["/datasets/optimize<br/>POST"]
        TagsRoute["/datasets/tags<br/>GET"]
        EvaluateRoute["/datasets/evaluate<br/>POST"]
        MetadataRoute["/datasets/[datasetId]/metadata<br/>PATCH"]
        
        ExportRoute["/export<br/>POST"]
        ExportStreamRoute["/export-stream<br/>POST"]
        
        NavigateRoute["/datasets/navigate<br/>GET"]
    end
    
    subgraph "Service Layer"
        TextSplitter["lib/file/file-process"]
        QuestionService["services/questions.js"]
        DatasetService["services/datasets.js"]
        ExportService["services/export.js"]
    end
    
    subgraph "Data Layer"
        ChunksDB["lib/api/chunk.js"]
        QuestionsDB["lib/api/task.js"]
        DatasetsDB["db/datasets.js"]
        ProjectsDB["lib/db/projects.js"]
    end
    
    BaseRoute --> SplitRoute
    BaseRoute --> ChunksRoute
    ChunksRoute --> QuestionsRoute
    BaseRoute --> GenQRoute
    BaseRoute --> DatasetsRoute
    DatasetsRoute --> OptimizeRoute
    DatasetsRoute --> TagsRoute
    DatasetsRoute --> EvaluateRoute
    DatasetsRoute --> MetadataRoute
    BaseRoute --> ExportRoute
    BaseRoute --> ExportStreamRoute
    BaseRoute --> NavigateRoute
    
    SplitRoute --> TextSplitter
    QuestionsRoute --> QuestionService
    GenQRoute --> QuestionService
    DatasetsRoute --> DatasetService
    OptimizeRoute --> DatasetService
    EvaluateRoute --> DatasetService
    ExportRoute --> ExportService
    ExportStreamRoute --> ExportService
    
    TextSplitter --> ChunksDB
    QuestionService --> QuestionsDB
    DatasetService --> DatasetsDB
    ExportService --> DatasetsDB
    
    style BaseRoute fill:#f9f9f9
    style SplitRoute fill:#e8f5e9
    style DatasetsRoute fill:#fff3e0
    style ExportRoute fill:#e1f5ff
```

**Sources:** [app/api/projects/route.js:4-42](), [lib/api/file.js:13-67](), [lib/api/index.js:1-4]()

---

## Common Patterns

### Request Format

All POST and PATCH requests accept JSON payloads with `Content-Type: application/json`. For file uploads, `application/octet-stream` is used with metadata passed in headers like `x-file-name` [lib/api/file.js:13-23]().

### Response Format

Successful responses return JSON with status 200 (or 201 for creations). The structure varies by endpoint but typically includes:
- `data` or resource-specific fields for successful operations.
- `success: true` with confirmation message for mutations.

### Error Handling

Error responses use appropriate HTTP status codes with a JSON body. The `request` utility in `lib/util/request.js` standardizes error extraction from responses [lib/util/request.js:59-70]().

| Status Code | Meaning | Example Response |
|------------|---------|------------------|
| 400 | Bad Request | `{ "error": "Project name is required" }` |
| 401 | Unauthorized | `{ "error": "Invalid API key" }` |
| 404 | Not Found | `{ "error": "LLM provider not found" }` |
| 500 | Server Error | `{ "error": "Database query failed" }` |

**Sources:** [app/api/projects/route.js:7-13](), [app/api/llm/fetch-models/route.js:63-74](), [app/api/llm/model/route.js:13-15](), [lib/util/request.js:59-70]()

---

## Request/Response Flow

The following diagram illustrates the flow for creating a project and fetching available LLM models for configuration.

```mermaid
sequenceDiagram
    participant Client as "Client (Browser)"
    participant Route as "app/api/projects/route.js"
    participant LLMRoute as "app/api/llm/fetch-models/route.js"
    participant DB as "lib/db/projects.js"
    participant ModelDB as "lib/db/model-config.js"
    
    Client->>Route: POST /api/projects
    Route->>DB: isExistByName(name)
    DB-->>Route: boolean
    Route->>DB: createProject(data)
    DB-->>Route: newProject
    alt reuseConfigFrom provided
        Route->>ModelDB: getModelConfigByProjectId(oldId)
        ModelDB-->>Route: configs
        Route->>ModelDB: createInitModelConfig(newConfigs)
    end
    Route-->>Client: 201 Created

    Client->>LLMRoute: POST /api/llm/fetch-models
    LLMRoute->>LLMRoute: Determine URL (OpenAI vs Ollama)
    LLMRoute->>Client: formattedModels[]
```

**Sources:** [app/api/projects/route.js:4-32](), [app/api/llm/fetch-models/route.js:5-75]()

---

## Project Management APIs

For details, see [Project Management APIs](#7.5).

### GET /api/projects

Retrieve the list of all projects stored in the system [app/api/projects/route.js:34-42]().

### POST /api/projects

Create a new project. Supports copying model configurations from an existing project via `reuseConfigFrom` [app/api/projects/route.js:4-32]().

**Sources:** [app/api/projects/route.js:1-42]()

---

## LLM Configuration APIs

Endpoints for managing LLM providers and fetching available models.

### GET /api/llm/providers

Retrieve the list of supported LLM providers, sorted by priority [app/api/llm/providers/route.js:6-15]().

### POST /api/llm/fetch-models

Fetch the list of models directly from a provider's endpoint. It handles both OpenAI-compatible `/models` endpoints and Ollama's `/api/tags` endpoint [app/api/llm/fetch-models/route.js:5-75]().

### GET /api/llm/model?providerId=[id]

Retrieve models stored in the local database for a specific provider [app/api/llm/model/route.js:5-21]().

**Sources:** [app/api/llm/providers/route.js:6-15](), [app/api/llm/fetch-models/route.js:5-75](), [app/api/llm/model/route.js:5-21]()

---

## File & Processing APIs

For details, see [File & Text Processing APIs](#7.1).

### POST /api/projects/[projectId]/files

Uploads a file. The backend processes various formats including `.docx`, `.epub`, `.pdf`, `.md`, and `.txt` [lib/api/file.js:13-23](), [lib/file/file-process/get-content.js:9-49]().

### DELETE /api/projects/[projectId]/files

Deletes a file and optionally updates the domain tree [lib/api/file.js:33-47]().

**Sources:** [lib/api/file.js:1-67](), [lib/file/file-process/get-content.js:1-49]()

---

## System APIs

### GET /api/check-update

Checks for application updates by comparing the local `package.json` version with the latest release on GitHub (`ConardLi/easy-dataset`) [app/api/check-update/route.js:37-70]().

**Sources:** [app/api/check-update/route.js:1-87]()

---

## Detailed API Documentation

The following child pages provide exhaustive documentation for specific domains:

- **[File & Text Processing APIs](#7.1)**: Endpoints for file upload, text splitting, and chunk retrieval.
- **[Question APIs](#7.2)**: Endpoints for generating questions from chunks using LLMs.
- **[Dataset APIs](#7.3)**: Endpoints for answer generation, optimization, and dataset CRUD.
- **[Export APIs](#7.4)**: Endpoints for exporting to Alpaca, ShareGPT, and HuggingFace.
- **[Project Management APIs](#7.5)**: Comprehensive project and configuration management.
- **[Evaluation & Monitoring APIs](#7.6)**: Endpoints for scoring datasets and tracking LLM usage.

---

## Authentication and Authorization

**Note:** The current implementation does not include authentication middleware for the API routes. All API endpoints are accessible without credentials. Project access control should be implemented at the deployment level (e.g., through reverse proxy, VPN, or containerization).

**Sources:** [app/api/projects/route.js:4-42](), [lib/util/request.js:59-70]() (Absence of auth headers in standard request logic).

---

# Page: File & Text Processing APIs

# File & Text Processing APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/batch-generateGA/route.js](app/api/projects/[projectId]/batch-generateGA/route.js)
- [app/api/projects/[projectId]/chunks/[chunkId]/questions/route.js](app/api/projects/[projectId]/chunks/[chunkId]/questions/route.js)
- [app/api/projects/[projectId]/chunks/batch-edit/route.js](app/api/projects/[projectId]/chunks/batch-edit/route.js)
- [app/api/projects/[projectId]/custom-split/route.js](app/api/projects/[projectId]/custom-split/route.js)
- [app/api/projects/[projectId]/datasets/optimize/route.js](app/api/projects/[projectId]/datasets/optimize/route.js)
- [app/api/projects/[projectId]/files/route.js](app/api/projects/[projectId]/files/route.js)
- [app/api/projects/[projectId]/generate-questions/route.js](app/api/projects/[projectId]/generate-questions/route.js)
- [app/api/projects/[projectId]/preview/[fileId]/route.js](app/api/projects/[projectId]/preview/[fileId]/route.js)
- [app/api/projects/[projectId]/split/route.js](app/api/projects/[projectId]/split/route.js)
- [components/text-split/BatchEditChunkDialog.js](components/text-split/BatchEditChunkDialog.js)
- [components/text-split/FileUploader.js](components/text-split/FileUploader.js)
- [components/text-split/components/DomainTreeActionDialog.js](components/text-split/components/DomainTreeActionDialog.js)
- [components/text-split/components/FileList.js](components/text-split/components/FileList.js)
- [components/text-split/components/UploadArea.js](components/text-split/components/UploadArea.js)
- [lib/db/files.js](lib/db/files.js)
- [lib/db/upload-files.js](lib/db/upload-files.js)

</details>



This document provides a comprehensive reference for all backend API endpoints related to file upload, text processing, chunk management, and batch operations. These APIs form the foundation of the data ingestion pipeline in Easy Dataset.

**Scope**: This page covers the RESTful API endpoints for file and text manipulation. For the user interface and workflows, see [File Upload & Text Processing](#4.1). For downstream operations on processed content, see [Question APIs](#7.2) and [Dataset APIs](#7.3).

---

## API Overview

The file and text processing system exposes several REST endpoints under the `/api/projects/[projectId]` namespace. All endpoints require a valid `projectId` parameter and operate within the context of a single project.

### Endpoint Categories

| Category | Base Path | Purpose |
|----------|-----------|---------|
| File Upload | `/api/projects/[projectId]/files` | Upload and store raw documents |
| File Management | `/api/projects/[projectId]/files` | List, retrieve, and delete files |
| Text Splitting | `/api/projects/[projectId]/split` | Process files into text chunks |
| Chunk Operations | `/api/projects/[projectId]/chunks/[chunkId]` | CRUD operations on individual chunks |
| Batch Operations | `/api/projects/[projectId]/batch-*` | Multi-file/chunk operations |

Sources: [app/api/projects/[projectId]/files/route.js:23-154](), [app/api/projects/[projectId]/split/route.js:8-88](), [app/api/projects/[projectId]/batch-generateGA/route.js:8-106]()

---

## File Upload API

### POST `/api/projects/[projectId]/files`

Uploads a single file to the project. The file content is sent as binary data in the request body with metadata in custom headers.

**Request Headers**:
- `x-file-name`: URL-encoded filename (Required) [app/api/projects/[projectId]/files/route.js:176-177]()
- `Content-Type`: `application/octet-stream`

**Supported File Types**:
- `.md` (Markdown)
- `.pdf` (PDF documents)
- `.txt`, `.docx`, `.epub` (Processed via client-side conversion) [components/text-split/components/UploadArea.js:142-142]()

**Implementation Details**:
- Files are stored in `<projectRoot>/<projectId>/files/` directory [app/api/projects/[projectId]/files/route.js:197-204]().
- MD5 hash is calculated for file integrity and duplicate detection [app/api/projects/[projectId]/files/route.js:208]().
- Metadata is persisted via `createUploadFileInfo` [app/api/projects/[projectId]/files/route.js:213]().

Sources: [app/api/projects/[projectId]/files/route.js:154-255](), [components/text-split/FileUploader.js:187-208](), [components/text-split/components/UploadArea.js:131-147]()

---

## File Management APIs

### GET `/api/projects/[projectId]/files`

Retrieves a paginated list of files for the project.

**Query Parameters**:
- `page`: Page number (default: 1)
- `pageSize`: Number of files per page (default: 10)
- `fileName`: Filter by filename (partial match)
- `getAllIds`: If `true`, returns only an array of all file IDs for the project [app/api/projects/[projectId]/files/route.js:35-42]().

Sources: [app/api/projects/[projectId]/files/route.js:23-51](), [components/text-split/components/FileList.js:147-173]()

### DELETE `/api/projects/[projectId]/files?fileId={fileId}&domainTreeAction={action}`

Deletes a file and triggers a cascade deletion of all associated chunks, questions, and datasets using a database transaction [lib/db/upload-files.js:145-184]().

**Domain Tree Actions**:
- `keep`: Preserve the domain tree tags [app/api/projects/[projectId]/files/route.js:100-107]().
- `revise`: Update the tree to remove references to the deleted file [app/api/projects/[projectId]/files/route.js:127-135]().
- `rebuild`: Completely regenerate the tree from remaining files [app/api/projects/[projectId]/files/route.js:127-135]().

Sources: [app/api/projects/[projectId]/files/route.js:54-151](), [lib/db/upload-files.js:90-203]()

---

## Text Splitting & Retrieval

### POST `/api/projects/[projectId]/split`

Processes uploaded files into text chunks and updates the project's domain taxonomy.

**Request Body**:
```json
{
  "fileNames": ["document.md"],
  "model": { "id": "model-id", ... },
  "language": "中文",
  "domainTreeAction": "rebuild"
}
```

**Implementation Pipeline**:
1. Iterates through `fileNames` and calls `splitProjectFile` [app/api/projects/[projectId]/split/route.js:26-34]().
2. Aggregates the Table of Contents (TOC) and Chunks.
3. Calls `handleDomainTree` to synchronize the project's domain tags with the new content [app/api/projects/[projectId]/split/route.js:37-45]().

Sources: [app/api/projects/[projectId]/split/route.js:8-60](), [lib/file/text-splitter.js:2-2](), [lib/util/domain-tree.js:5-5]()

### GET `/api/projects/[projectId]/preview/[fileId]`

Retrieves the raw text content of an uploaded file (or its Markdown conversion) for preview purposes [app/api/projects/[projectId]/preview/[fileId]/route.js:8-42]().

Sources: [app/api/projects/[projectId]/preview/[fileId]/route.js:8-42](), [components/text-split/components/FileList.js:229-241]()

---

## Batch Operations

### POST `/api/projects/[projectId]/batch-generateGA`

Generates Genre-Audience (GA) pairs for multiple files simultaneously to improve question diversity [app/api/projects/[projectId]/batch-generateGA/route.js:8-106]().

**Request Body**:
- `fileIds`: Array of file IDs.
- `modelConfigId`: ID of the model configuration to use.
- `appendMode`: Boolean. If true, adds to existing pairs instead of replacing them [app/api/projects/[projectId]/batch-generateGA/route.js:81]().

### POST `/api/projects/[projectId]/chunks/batch-edit`

Performs bulk updates to chunk content, such as appending or prepending text (e.g., system prompts or context) to multiple chunks at once [app/api/projects/[projectId]/chunks/batch-edit/route.js:10-102]().

Sources: [app/api/projects/[projectId]/batch-generateGA/route.js:8-106](), [app/api/projects/[projectId]/chunks/batch-edit/route.js:10-102]()

---

## API Data Flow Diagrams

### File Ingestion and Processing Flow

This diagram illustrates the transition from a raw file on the filesystem to structured code entities (`chunks`, `tags`) in the database.

```mermaid
sequenceDiagram
    participant UI as "FileList.js / FileUploader.js"
    participant API as "API: /split"
    participant Splitter as "text-splitter.js: splitProjectFile"
    participant DT as "domain-tree.js: handleDomainTree"
    participant DB as "SQLite (PrismaClient)"

    UI->>API: POST {fileNames, model, action}
    API->>Splitter: Process each file
    Splitter->>DB: create chunks (Prisma.chunks)
    Splitter-->>API: return {chunks, toc}
    API->>DT: handleDomainTree(action, newToc)
    DT->>DT: AI Analysis (LLMClient)
    DT->>DB: batchSaveTags (Prisma.tags)
    API-->>UI: return {chunks, tags, toc}
```

Sources: [app/api/projects/[projectId]/split/route.js:8-60](), [lib/db/upload-files.js:2-2](), [lib/util/domain-tree.js:37-45]()

### Question Generation & Answer Optimization

Bridges the "Natural Language Space" (Chunk content) to "Code Entity Space" (`questions` and `datasets` tables).

```mermaid
flowchart TD
    Req["POST /generate-questions"] --> GetChunks["getChunkById() / getProjectChunks()"]
    GetChunks --> Loop["For Each Chunk"]
    Loop --> CalcNum["Calculate questionNumber\n(chunk.length / questionGenerationLength)"]
    CalcNum --> Mode{GA Expansion?}
    
    Mode -- Yes --> GAFunc["questionService.generateQuestionsForChunkWithGA"]
    Mode -- No --> StdFunc["questionService.generateQuestionsForChunk"]
    
    GAFunc --> DBQ["DB: questions table"]
    StdFunc --> DBQ
    
    Opt["POST /datasets/optimize"] --> LLM["LLMClient.getResponse(getNewAnswerPrompt)"]
    LLM --> DBD["DB: datasets table (updateDataset)"]
```

Sources: [app/api/projects/[projectId]/generate-questions/route.js:8-126](), [app/api/projects/[projectId]/datasets/optimize/route.js:10-89](), [lib/services/questions.js:5-5]()

---

## Data Models

### UploadFiles (DB Entity)
Defined in `uploadFiles` table. Represents the raw document source.

| Field | Type | Description |
|-------|------|-------------|
| `id` | String | Unique Identifier |
| `fileName` | String | Original name of the file |
| `md5` | String | File hash for integrity |
| `projectId` | String | Reference to parent project |
| `path` | String | Filesystem path to the stored file |

Sources: [app/api/projects/[projectId]/files/route.js:7-11](), [lib/db/upload-files.js:93-187]()

### Chunks (DB Entity)
Defined in `chunks` table. Represents a granular piece of text split from a file.

| Field | Type | Description |
|-------|------|-------------|
| `id` | String | Unique Identifier |
| `content` | Text | The actual text content |
| `fileId` | String | Reference to the source `UploadFiles` |
| `projectId` | String | Reference to parent project |
| `size` | Int | Character count of the content |

Sources: [app/api/projects/[projectId]/chunks/batch-edit/route.js:31-64](), [lib/db/upload-files.js:99-101]()

---

# Page: Question APIs

# Question APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/distill/questions/by-tag/route.js](app/api/projects/[projectId]/distill/questions/by-tag/route.js)
- [app/api/projects/[projectId]/distill/tags/all/route.js](app/api/projects/[projectId]/distill/tags/all/route.js)
- [app/api/projects/[projectId]/images/datasets/route.js](app/api/projects/[projectId]/images/datasets/route.js)
- [app/api/projects/[projectId]/questions/[questionId]/route.js](app/api/projects/[projectId]/questions/[questionId]/route.js)
- [app/api/projects/[projectId]/questions/batch-delete/route.js](app/api/projects/[projectId]/questions/batch-delete/route.js)
- [app/api/projects/[projectId]/questions/route.js](app/api/projects/[projectId]/questions/route.js)
- [app/api/projects/[projectId]/questions/tree/route.js](app/api/projects/[projectId]/questions/tree/route.js)
- [app/projects/[projectId]/questions/components/QuestionEditDialog.js](app/projects/[projectId]/questions/components/QuestionEditDialog.js)
- [app/projects/[projectId]/questions/components/QuestionsPageHeader.js](app/projects/[projectId]/questions/components/QuestionsPageHeader.js)
- [app/projects/[projectId]/questions/hooks/useQuestionEdit.js](app/projects/[projectId]/questions/hooks/useQuestionEdit.js)
- [app/projects/[projectId]/questions/hooks/useQuestionGeneration.js](app/projects/[projectId]/questions/hooks/useQuestionGeneration.js)
- [app/projects/[projectId]/questions/page.js](app/projects/[projectId]/questions/page.js)
- [components/questions/QuestionListView.js](components/questions/QuestionListView.js)
- [components/questions/QuestionTreeView.js](components/questions/QuestionTreeView.js)
- [hooks/useGenerateDataset.js](hooks/useGenerateDataset.js)
- [lib/db/questions.js](lib/db/questions.js)

</details>



This page documents the REST API endpoints and backend implementation for question generation, retrieval, and management within the Easy Dataset system. These APIs handle the transformation of raw text chunks or images into structured question-answer pairs and manage the lifecycle of these questions.

## API Overview

The Question APIs facilitate the following core functionalities:
- **Generation**: Automated question creation from text chunks or images using LLMs, including multi-turn conversation generation.
- **Management**: CRUD operations for questions, including batch deletions and status updates.
- **Organization**: Retrieval of questions via flat lists or hierarchical tree structures based on domain tags.
- **Templating**: Management of custom question generation templates.

## Endpoint Reference

### 1. Question CRUD Operations

#### List Questions
**Endpoint:** `GET /api/projects/[projectId]/questions`  
Retrieves questions for a project with support for pagination, full-text search, and status filtering.

**Query Parameters:**
- `page`: Page number (default: 1) [app/api/projects/[projectId]/questions/route.js:47]()
- `size`: Items per page (default: 10) [app/api/projects/[projectId]/questions/route.js:48]()
- `status`: Filter by answer status (`answered`, `unanswered`) [app/api/projects/[projectId]/questions/route.js:20-23]()
- `input`: Search term for questions or labels [app/api/projects/[projectId]/questions/route.js:32]()
- `sourceType`: Filter by origin (`text`, `image`, `all`) [app/api/projects/[projectId]/questions/route.js:25]()
- `searchMatchMode`: Toggle inclusion/exclusion (`match`, `notMatch`) [app/api/projects/[projectId]/questions/route.js:26]()

Sources: [app/api/projects/[projectId]/questions/route.js:12-61](), [lib/db/questions.js:16-74]()

#### Create Question
**Endpoint:** `POST /api/projects/[projectId]/questions`  
Manually adds a new question. If an `imageId` is provided without a `chunkId`, the system automatically associates it with a specialized image chunk [app/api/projects/[projectId]/questions/route.js:75-79]().

Sources: [app/api/projects/[projectId]/questions/route.js:64-92]()

#### Update Question
**Endpoint:** `PUT /api/projects/[projectId]/questions`  
Updates question text or metadata. If an `imageId` is updated, the `imageName` is refreshed from the database [app/api/projects/[projectId]/questions/route.js:95-110]().

#### Delete Question(s)
**Endpoint:** `DELETE /api/projects/[projectId]/questions/[questionId]` (Single) [app/api/projects/[projectId]/questions/[questionId]/route.js:5-27]()  
**Endpoint:** `DELETE /api/projects/[projectId]/questions/batch-delete` (Batch) [app/api/projects/[projectId]/questions/batch-delete/route.js:5-24]()

### 2. Hierarchical Retrieval (Tree View)

**Endpoint:** `GET /api/projects/[projectId]/questions/tree`  
Returns questions organized by their associated domain tags. This is used by the `QuestionTreeView` component to display a folder-like structure.

**Implementation Detail:**
- If `tagsOnly=true` is passed, it returns the tag structure for statistics [app/api/projects/[projectId]/questions/tree/route.js:31-34]().
- Supports filtering by `isDistill` to show only questions generated via data distillation [lib/db/questions.js:99-111]().
- Categorizes questions into `uncategorized` if no label is present or if the label doesn't match the current tag tree [lib/db/questions.js:151-186]().

Sources: [lib/db/questions.js:84-130](), [app/api/projects/[projectId]/questions/tree/route.js:10-44]()

### 3. Generation Triggers

Questions serve as the seed for dataset generation.

- **Single Dataset Generation**: `POST /api/projects/[projectId]/datasets` for text or `POST /api/projects/[projectId]/images/datasets` for images [hooks/useGenerateDataset.js:27-68]().
- **Multi-Turn Conversation**: `POST /api/projects/[projectId]/dataset-conversations` generates a multi-round dialogue based on a single question seed [components/questions/QuestionListView.js:130-140]().
- **Background Tasks**: `POST /api/projects/[projectId]/tasks` triggers bulk generation for `answer-generation` or `image-dataset-generation` [app/projects/[projectId]/questions/hooks/useQuestionGeneration.js:174-209]().

## Data Flow & Architecture

The following diagram illustrates how a request to generate answers for questions moves from the UI through the API layer to the background task system.

### Dataset Generation Flow
```mermaid
sequenceDiagram
    participant UI as "QuestionGeneration Hook"
    participant API as "Next.js API Route"
    participant Task as "Background Task System"
    participant LLM as "LLMClient"
    participant DB as "SQLite (Prisma)"

    UI->>API: POST /api/projects/[projectId]/tasks
    Note over UI,API: taskType: 'answer-generation'
    API->>Task: Create Task Record
    Task->>LLM: generateAnswer(question, chunkContext)
    LLM-->>Task: Structured Answer/Dataset
    Task->>DB: saveDataset(projectId, dataset)
    DB-->>Task: Success
    Task-->>API: Task Created (Async)
    API-->>UI: toast.success('Task Created')
```
Sources: [app/projects/[projectId]/questions/hooks/useQuestionGeneration.js:166-189](), [hooks/useGenerateDataset.js:13-71]()

### Code Entity Mapping
This diagram bridges the Natural Language concepts to specific Code Entities used in the Question API implementation.

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        R1["app/api/projects/[projectId]/questions/route.js"]
        F1["getQuestions()"]
        F2["saveQuestions()"]
        F3["getQuestionsForTree()"]
        DB["db.questions (Prisma)"]
    end

    subgraph "Natural Language Space"
        N1["Question List Request"]
        N2["Manual Question Creation"]
        N3["Domain Tree View"]
    end

    N1 --> R1
    R1 --> F1
    N2 --> R1
    R1 --> F2
    N3 --> F3
    F1 --> DB
    F2 --> DB
    F3 --> DB
```
Sources: [app/api/projects/[projectId]/questions/route.js:1-61](), [lib/db/questions.js:16-130]()

## Implementation Details

### Database Interaction (`lib/db/questions.js`)
The system uses Prisma to interact with the `questions` table. Key logic includes:
- **Filtering**: The `whereClause` dynamically constructs filters for `answered` status, `sourceType` (null `imageId` for text, non-null for image), and `chunkName` via relations [lib/db/questions.js:27-36]().
- **Dataset Counts**: Every question returned by the API includes a `datasetCount` field, calculated by checking how many entries in the `datasets` table reference that specific `questionId` [lib/db/questions.js:60-67]().

### UI Integration
The frontend utilizes two primary views for question management:
1.  **QuestionListView**: A standard paginated list. It handles single and multi-turn dataset generation triggers [components/questions/QuestionListView.js:63-159]().
2.  **QuestionTreeView**: A hierarchical view that lazy-loads questions as tags are expanded to optimize performance for large datasets [components/questions/QuestionTreeView.js:181-238]().

Sources: [lib/db/questions.js:1-74](), [components/questions/QuestionListView.js:194-232](), [components/questions/QuestionTreeView.js:1-46]()

---

# Page: Dataset APIs

# Dataset APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/batch-delete-files/route.js](app/api/projects/[projectId]/batch-delete-files/route.js)
- [app/api/projects/[projectId]/blind-test-tasks/[taskId]/current/route.js](app/api/projects/[projectId]/blind-test-tasks/[taskId]/current/route.js)
- [app/api/projects/[projectId]/blind-test-tasks/[taskId]/question/route.js](app/api/projects/[projectId]/blind-test-tasks/[taskId]/question/route.js)
- [app/api/projects/[projectId]/blind-test-tasks/[taskId]/stream-model/route.js](app/api/projects/[projectId]/blind-test-tasks/[taskId]/stream-model/route.js)
- [app/api/projects/[projectId]/blind-test-tasks/[taskId]/stream/route.js](app/api/projects/[projectId]/blind-test-tasks/[taskId]/stream/route.js)
- [app/api/projects/[projectId]/chunks/[chunkId]/questions/route.js](app/api/projects/[projectId]/chunks/[chunkId]/questions/route.js)
- [app/api/projects/[projectId]/dataset-conversations/route.js](app/api/projects/[projectId]/dataset-conversations/route.js)
- [app/api/projects/[projectId]/datasets/batch-evaluate/route.js](app/api/projects/[projectId]/datasets/batch-evaluate/route.js)
- [app/api/projects/[projectId]/datasets/optimize/route.js](app/api/projects/[projectId]/datasets/optimize/route.js)
- [app/api/projects/[projectId]/datasets/route.js](app/api/projects/[projectId]/datasets/route.js)
- [app/api/projects/[projectId]/eval-datasets/route.js](app/api/projects/[projectId]/eval-datasets/route.js)
- [app/api/projects/[projectId]/generate-questions/route.js](app/api/projects/[projectId]/generate-questions/route.js)
- [app/api/projects/[projectId]/split/route.js](app/api/projects/[projectId]/split/route.js)
- [app/projects/[projectId]/datasets/[datasetId]/page.js](app/projects/[projectId]/datasets/[datasetId]/page.js)
- [lib/db/datasets.js](lib/db/datasets.js)

</details>



This section documents the REST API endpoints for dataset management within Easy Dataset projects. Datasets represent question-answer pairs with optional chain-of-thought (CoT) reasoning, ready for LLM fine-tuning. These APIs handle dataset generation, filtering, optimization, evaluation, and multi-turn conversation management.

For question generation APIs, see page 7.2. For export and publishing APIs, see page 7.4. For evaluation and monitoring APIs, see page 7.6.

## API Overview

The Dataset APIs provide functionality for:
- Generating datasets (answer + COT) from existing questions using configured LLM models.
- Retrieving datasets with comprehensive filtering, pagination, and search capabilities.
- Updating dataset content (question, answer, chain-of-thought) and metadata (score, tags, notes).
- Optimizing dataset quality through AI-powered improvements.
- Evaluating datasets using AI to assign scores and feedback.
- Managing multi-turn conversation datasets.
- Performing batch operations on multiple datasets.

Sources: [app/api/projects/[projectId]/datasets/route.js:1-194](), [lib/db/datasets.js:1-127]()

## Core Dataset CRUD Operations

### GET - Retrieve Datasets with Filtering

**Endpoint:** `GET /api/projects/{projectId}/datasets`

Retrieves paginated datasets with comprehensive filtering, searching, and sorting capabilities.

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `page` | integer | 1 | Page number for pagination |
| `size` | integer | 10 | Number of datasets per page |
| `status` | string | - | Filter by confirmation status: `confirmed`, `unconfirmed`, or `all` |
| `input` | string | - | Search query string |
| `field` | string | `question` | Search field: `question`, `answer`, `cot`, or `questionLabel` |
| `hasCot` | string | `all` | Filter by COT presence: `yes`, `no`, or `all` |
| `isDistill` | string | `all` | Filter distilled datasets: `yes`, `no`, or `all` |
| `scoreRange` | string | - | Rating range filter (e.g., `2-5` for scores 2.0 to 5.0) |
| `customTag` | string | - | Filter by custom tag (substring match) |
| `noteKeyword` | string | - | Search keyword in notes field |
| `chunkName` | string | - | Filter by source chunk name |
| `selectedAll` | boolean | - | If set, returns all matching dataset IDs (ignores pagination) |

**Special Mode - Get All IDs:**
When `selectedAll` is provided in the query string, the endpoint calls `getDatasetsIds` instead of the paginated list, returning an array of matching dataset IDs. [app/api/projects/[projectId]/datasets/route.js:65-81]()

Sources: [app/api/projects/[projectId]/datasets/route.js:42-109](), [lib/db/datasets.js:16-127](), [lib/db/datasets.js:188-213]()

### POST - Generate Dataset from Question

**Endpoint:** `POST /api/projects/{projectId}/datasets`

Generates a new dataset entry by creating an answer and optional chain-of-thought reasoning for an existing question using the configured LLM model.

**Request Body:**
```json
{
  "questionId": "question-uuid",
  "model": { "modelId": "...", "providerId": "..." },
  "language": "中文"
}
```

**Process Flow:**
1. The route extracts `projectId` from params and `questionId`, `model`, `language` from the body. [app/api/projects/[projectId]/datasets/route.js:16-19]()
2. It invokes `datasetService.generateDatasetForQuestion(projectId, questionId, { model, language })`. [app/api/projects/[projectId]/datasets/route.js:22-25]()
3. The service layer handles LLM interaction and database persistence.

Sources: [app/api/projects/[projectId]/datasets/route.js:16-37]()

### PATCH - Update Dataset Content

**Endpoint:** `PATCH /api/projects/{projectId}/datasets?id={datasetId}`

Updates dataset content fields including question text, answer, chain-of-thought, and confirmation status.

**Query Parameters:**
- `id`: Dataset ID to update (required). [app/api/projects/[projectId]/datasets/route.js:150]()

**Request Body:**
```json
{
  "question": "Updated question text?",
  "answer": "Updated answer text",
  "cot": "Updated chain of thought reasoning",
  "confirmed": true
}
```

Sources: [app/api/projects/[projectId]/datasets/route.js:147-193]()

### DELETE - Remove Dataset

**Endpoint:** `DELETE /api/projects/{projectId}/datasets?id={datasetId}`

Deletes a dataset entry from the project.

**Response:**
```json
{
  "success": true,
  "message": "Dataset deleted successfully"
}
```

Sources: [app/api/projects/[projectId]/datasets/route.js:114-142]()

## Dataset Optimization and Refinement

### POST - AI Answer Optimization

**Endpoint:** `POST /api/projects/{projectId}/datasets/optimize`

Refines an existing dataset's answer and chain-of-thought using LLM feedback or specific optimization advice.

**Request Body:**
```json
{
  "datasetId": "uuid",
  "model": "gpt-4",
  "advice": "Make the answer more concise and include technical terms.",
  "language": "中文"
}
```

**Implementation Details:**
- Fetches the dataset and associated chunk content (if available via `questionId`). [app/api/projects/[projectId]/datasets/optimize/route.js:35-57]()
- Constructs a prompt using `getNewAnswerPrompt`. [app/api/projects/[projectId]/datasets/optimize/route.js:60]()
- Parses the LLM JSON output using `extractJsonFromLLMOutput`. [app/api/projects/[projectId]/datasets/optimize/route.js:65]()
- Updates the dataset record with the optimized `answer` and `cot`. [app/api/projects/[projectId]/datasets/optimize/route.js:72-78]()

Sources: [app/api/projects/[projectId]/datasets/optimize/route.js:10-89]()

## Dataset Processing Pipelines

### Dataset Generation Request Flow

This diagram illustrates the flow from a frontend request to LLM generation and database persistence.

Title: Dataset Generation Data Flow
```mermaid
flowchart TD
    Client["Frontend: useDatasetDetails"] -- "POST /api/projects/{projectId}/datasets" --> Route["api/projects/[projectId]/datasets/route.js"]
    Route -- "generateDatasetForQuestion()" --> Service["lib/services/datasets.js"]
    Service -- "chat()" --> LLM["LLMClient: lib/llm/core/index.js"]
    LLM -- "Response" --> Service
    Service -- "updateDataset()" --> DB["lib/db/datasets.js"]
    DB -- "Prisma: db.datasets.update" --> SQLite[("SQLite: datasets table")]
```
Sources: [app/api/projects/[projectId]/datasets/route.js:16-37](), [app/projects/[projectId]/datasets/[datasetId]/page.js:57](), [app/api/projects/[projectId]/datasets/route.js:177]()

### Dataset Filtering Pipeline

This diagram bridges the natural language filtering intent to the specific Prisma conditions used in the backend.

Title: Dataset Filtering Logic
```mermaid
flowchart LR
    subgraph "UI Filters"
        Status["Status: confirmed"]
        Score["Score Range: 3-5"]
        Search["Search: 'machine'"]
    end

    subgraph "Code Entity: lib/db/datasets.js"
        Func["getDatasetsByPagination"]
        Where["whereClause"]
    end

    Status -- "confirmed: true" --> Where
    Score -- "score: { gte: 3, lte: 5 }" --> Where
    Search -- "question: { contains: 'machine' }" --> Where

    Where -- "Prisma Query" --> DB[("db.datasets")]
```
Sources: [lib/db/datasets.js:16-103](), [app/api/projects/[projectId]/datasets/route.js:42-109]()

## Advanced Retrieval and Batch Methods

| Function | File | Purpose |
|----------|------|---------|
| `getDatasetsBatch` | `lib/db/datasets.js` | Fetches datasets in chunks (e.g., 1000) for high-volume exports. [lib/db/datasets.js:161-186]() |
| `getDatasetsByPagination` | `lib/db/datasets.js` | Core retrieval logic supporting search, status, COT, and score filters. [lib/db/datasets.js:16-127]() |
| `getDatasetsIds` | `lib/db/datasets.js` | Returns only the IDs of datasets matching the filter criteria. [lib/db/datasets.js:188-213]() |

Sources: [lib/db/datasets.js:16-213]()

---

# Page: Export APIs

# Export APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/config/route.js](app/api/projects/[projectId]/config/route.js)
- [app/api/projects/[projectId]/datasets/export/route.js](app/api/projects/[projectId]/datasets/export/route.js)
- [app/api/projects/[projectId]/huggingface/upload/route.js](app/api/projects/[projectId]/huggingface/upload/route.js)
- [app/api/projects/[projectId]/llamaFactory/checkConfig/route.js](app/api/projects/[projectId]/llamaFactory/checkConfig/route.js)
- [app/api/projects/[projectId]/llamaFactory/generate/route.js](app/api/projects/[projectId]/llamaFactory/generate/route.js)
- [app/api/projects/[projectId]/questions/export/route.js](app/api/projects/[projectId]/questions/export/route.js)
- [app/projects/[projectId]/datasets/hooks/useDatasetExport.js](app/projects/[projectId]/datasets/hooks/useDatasetExport.js)
- [app/projects/[projectId]/image-datasets/components/ExportImageDatasetDialog.js](app/projects/[projectId]/image-datasets/components/ExportImageDatasetDialog.js)
- [app/projects/[projectId]/questions/components/ExportQuestionsDialog.js](app/projects/[projectId]/questions/components/ExportQuestionsDialog.js)
- [app/projects/[projectId]/questions/hooks/useQuestionExport.js](app/projects/[projectId]/questions/hooks/useQuestionExport.js)
- [components/ExportDatasetDialog.js](components/ExportDatasetDialog.js)
- [components/ExportProgressDialog.js](components/ExportProgressDialog.js)
- [components/distill/AutoDistillDialog.js](components/distill/AutoDistillDialog.js)
- [components/export/HuggingFaceTab.js](components/export/HuggingFaceTab.js)
- [components/export/LlamaFactoryTab.js](components/export/LlamaFactoryTab.js)
- [components/export/LocalExportTab.js](components/export/LocalExportTab.js)
- [lib/llm/common/prompt-loader.js](lib/llm/common/prompt-loader.js)
- [lib/llm/common/util.js](lib/llm/common/util.js)

</details>



## Purpose and Scope

This document provides technical reference for the backend API endpoints that handle dataset exports from Easy Dataset. These APIs enable users to export curated datasets in multiple formats suitable for different LLM fine-tuning frameworks.

The Export APIs cover three distinct export mechanisms:

1. **Local Export** - Direct file downloads in various formats, supporting batching and balanced sampling.
2. **Llama Factory Integration** - Generates `dataset_info.json` and data files compatible with Llama Factory on the local filesystem.
3. **HuggingFace Hub Publishing** - Direct upload to HuggingFace dataset repositories via the `@huggingface/hub` SDK.

---

## Export Architecture Overview

The export system consists of specialized API paths serving different deployment targets. All endpoints share common data retrieval logic from `lib/db/datasets` but implement distinct transformation strategies.

### Export System Components

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI["ExportDatasetDialog<br/>(components/ExportDatasetDialog.js)"]
        LocalTab["LocalExportTab<br/>(components/export/LocalExportTab.js)"]
        LlamaTab["LlamaFactoryTab<br/>(components/export/LlamaFactoryTab.js)"]
        HFTab["HuggingFaceTab<br/>(components/export/HuggingFaceTab.js)"]
        Hook["useDatasetExport<br/>(hooks/useDatasetExport.js)"]
    end
    
    subgraph "Backend API Routes"
        CheckConfig["/api/projects/[projectId]/llamaFactory/checkConfig<br/>GET"]
        GenerateConfig["/api/projects/[projectId]/llamaFactory/generate<br/>POST"]
        HFUpload["/api/projects/[projectId]/huggingface/upload<br/>POST"]
        ExportAPI["/api/projects/[projectId]/datasets/export<br/>POST"]
    end
    
    subgraph "Data Layer"
        GetDatasets["getDatasetsBatch()<br/>getBalancedDatasetsByTagsBatch()<br/>(lib/db/datasets)"]
        GetProject["getProject()<br/>(lib/db/projects)"]
    end
    
    subgraph "Output Destinations"
        Browser["Browser Download<br/>(File System Access API)"]
        LocalFS["Local Project Folder<br/>./local-db/[projectId]/"]
        HFHub["HuggingFace Hub<br/>datasets/[username]/[dataset]"]
    end
    
    UI --> LocalTab
    UI --> LlamaTab
    UI --> HFTab
    
    LocalTab -.calls.-> Hook
    Hook -- "Streaming Request" --> ExportAPI
    LlamaTab --> CheckConfig
    LlamaTab --> GenerateConfig
    HFTab --> HFUpload
    
    ExportAPI --> GetDatasets
    CheckConfig --> LocalFS
    GenerateConfig --> LocalFS
    HFUpload --> GetProject
    HFUpload --> HFHub
```

**Sources:** [components/ExportDatasetDialog.js:7-11]() | [app/projects/[projectId]/datasets/hooks/useDatasetExport.js:11-33]() | [app/api/projects/[projectId]/datasets/export/route.js:45-128]()

---

## Local Export & Balanced Sampling

Local export is handled primarily on the client side via the `useDatasetExport` hook, which manages streaming data from the backend to avoid memory overflows.

### Export Dataset Data

**Endpoint:** `POST /api/projects/[projectId]/datasets/export`

Retrieves dataset records for export. Supports standard batching, specific ID selection, and balanced sampling based on tag distributions.

#### Request Body Options
- `batchMode`: Boolean. If true, uses `offset` and `batchSize` [app/api/projects/[projectId]/datasets/export/route.js:61-63]().
- `balanceMode`: Boolean. Enables tag-based balancing [app/api/projects/[projectId]/datasets/export/route.js:66]().
- `balanceConfig`: Array of `{ tagLabel, maxCount }` [app/api/projects/[projectId]/datasets/export/route.js:67]().
- `selectedIds`: Array of specific dataset IDs to export [app/api/projects/[projectId]/datasets/export/route.js:70]().
- `status`: String (e.g., `'confirmed'`) [app/api/projects/[projectId]/datasets/export/route.js:55]().

#### Balanced Export Logic
The `LocalExportTab` component allows users to fetch tag statistics (`GET /api/projects/[projectId]/datasets/export`) and configure a maximum count per tag [components/export/LocalExportTab.js:74-106](). This ensures the exported dataset has a controlled distribution of topics or categories.

**Sources:** [app/api/projects/[projectId]/datasets/export/route.js:72-101]() | [components/export/LocalExportTab.js:74-106]() | [app/projects/[projectId]/datasets/hooks/useDatasetExport.js:91-112]()

---

## Llama Factory Export APIs

Llama Factory requires a specific directory structure and a `dataset_info.json` configuration file. These APIs automate the generation of these files within the project's local storage.

### Check Configuration

**Endpoint:** `GET /api/projects/[projectId]/llamaFactory/checkConfig`

Checks for the existence of `dataset_info.json` in the project root.

**Sources:** [app/api/projects/[projectId]/llamaFactory/checkConfig/route.js:6-27]()

### Generate Llama Factory Files

**Endpoint:** `POST /api/projects/[projectId]/llamaFactory/generate`

Generates `alpaca.json`, `sharegpt.json`, and `multilingual-thinking.json` along with the master `dataset_info.json` [app/api/projects/[projectId]/llamaFactory/generate/route.js:124-127]().

#### Data Transformations

| Format | Structure | COT Handling |
| :--- | :--- | :--- |
| **Alpaca** | `instruction`, `input`, `output`, `system` | Wraps COT in `<think>` tags in `output` [app/api/projects/[projectId]/llamaFactory/generate/route.js:69-74]() |
| **ShareGPT** | `messages` array with `role` and `content` | Wraps COT in `<think>` tags in `assistant` message [app/api/projects/[projectId]/llamaFactory/generate/route.js:76-92]() |
| **Multilingual Thinking** | `reasoning_language`, `user`, `analysis`, `final` | COT mapped to `analysis` and `thinking` fields [app/api/projects/[projectId]/llamaFactory/generate/route.js:94-117]() |

**Sources:** [app/api/projects/[projectId]/llamaFactory/generate/route.js:68-117]() | [app/api/projects/[projectId]/llamaFactory/generate/route.js:28-66]()

---

## HuggingFace Hub Upload API

**Endpoint:** `POST /api/projects/[projectId]/huggingface/upload`

This API facilitates direct publishing to the HuggingFace Hub. It requires a valid `huggingfaceToken` stored in the project configuration.

### Upload Workflow Implementation

1. **Authentication**: Retrieves the HF token from the project config [app/api/projects/[projectId]/huggingface/upload/route.js:14]().
2. **Data Formatting**: Converts internal dataset records into the target format (`alpaca`, `sharegpt`, `multilingualthinking`, or `custom`) [app/api/projects/[projectId]/huggingface/upload/route.js:128-228]().
3. **Temporary Storage**: Writes the dataset and an auto-generated `README.md` to a temporary directory using `os.tmpdir()` [app/api/projects/[projectId]/huggingface/upload/route.js:42-60]().
4. **Repository Management**: Uses `@huggingface/hub` to check for repository existence and create it if missing [app/api/projects/[projectId]/huggingface/upload/route.js:70-99]().
5. **File Transfer**: Uploads the formatted data file and README to the hub [app/api/projects/[projectId]/huggingface/upload/route.js:102-105]().

**Sources:** [app/api/projects/[projectId]/huggingface/upload/route.js:10-125]() | [components/export/HuggingFaceTab.js:70-116]()

---

## Streaming and Memory Management

To handle large datasets (tens of thousands of rows), the `useDatasetExport` hook utilizes a streaming approach.

### Streaming Flow (Client-Side)

```mermaid
sequenceDiagram
    participant Hook as useDatasetExport
    participant API as /api/.../datasets/export
    participant FS as FileSystemWritableFileStream
    
    Hook->>FS: open(fileName)
    Loop while hasMore
        Hook->>API: POST (batchSize: 1000, offset: n)
        API-->>Hook: batchData[]
        Hook->>Hook: formatDataBatch()
        Hook->>FS: write(chunk)
    end
    Hook->>FS: close()
```

- **FileSystem Access API**: Uses `window.showSaveFilePicker` and `handle.createWritable()` to stream data directly to the user's disk [app/projects/[projectId]/datasets/hooks/useDatasetExport.js:41-53]().
- **Batching**: Requests data in chunks (default 1000) to keep the Node.js and Browser memory footprint low [app/projects/[projectId]/datasets/hooks/useDatasetExport.js:13-15]().
- **JSON Array Construction**: Instead of stringifying a whole array, it writes the opening `[` and then appends `,\n` delimited objects to maintain a valid JSON structure during streaming [app/projects/[projectId]/datasets/hooks/useDatasetExport.js:141-159]().

**Sources:** [app/projects/[projectId]/datasets/hooks/useDatasetExport.js:11-204]()

---

## Export Configuration Options

The `ExportDatasetDialog` component aggregates all export parameters.

| Option | Description | Code Reference |
| :--- | :--- | :--- |
| `formatType` | alpaca, sharegpt, multilingual-thinking, custom | [components/ExportDatasetDialog.js:13]() |
| `fileFormat` | json, jsonl, csv | [components/ExportDatasetDialog.js:17]() |
| `includeCOT` | Whether to include Chain of Thought reasoning | [components/ExportDatasetDialog.js:18]() |
| `customFields` | Map internal fields to specific keys for custom exports | [components/ExportDatasetDialog.js:23-30]() |
| `confirmedOnly` | Filter out unverified dataset items | [components/ExportDatasetDialog.js:16]() |

**Sources:** [components/ExportDatasetDialog.js:11-135]() | [components/export/LocalExportTab.js:219-240]()

---

# Page: Project Management APIs

# Project Management APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/check-update/route.js](app/api/check-update/route.js)
- [app/api/llm/fetch-models/route.js](app/api/llm/fetch-models/route.js)
- [app/api/llm/model/route.js](app/api/llm/model/route.js)
- [app/api/llm/providers/route.js](app/api/llm/providers/route.js)
- [app/api/projects/[projectId]/route.js](app/api/projects/[projectId]/route.js)
- [app/api/projects/delete-directory/route.js](app/api/projects/delete-directory/route.js)
- [app/api/projects/open-directory/route.js](app/api/projects/open-directory/route.js)
- [app/api/projects/route.js](app/api/projects/route.js)
- [components/home/ProjectCard.js](components/home/ProjectCard.js)
- [lib/db/index.js](lib/db/index.js)
- [lib/db/llm-providers.js](lib/db/llm-providers.js)
- [lib/db/projects.js](lib/db/projects.js)

</details>



This document covers the API endpoints and functions responsible for creating, managing, and configuring projects within the easy-dataset application. These APIs handle project lifecycle operations, directory structure management, and project-specific configurations including model settings, task parameters, and token usage monitoring.

## API Endpoint Structure

The project management system exposes REST API endpoints and server-side database functions for project CRUD operations. The API follows a hierarchical structure with project-specific resources nested under project IDs.

### Core Project Management Routes

```mermaid
graph TB
    subgraph "Next.js API Routes"
        API_PROJECTS["/api/projects"]
        API_PROJECT_ID["/api/projects/[projectId]"]
        API_OPEN_DIR["/api/projects/open-directory"]
        API_DELETE_DIR["/api/projects/delete-directory"]
        API_LLM_PROVIDERS["/api/llm/providers"]
        API_LLM_MODELS["/api/llm/model"]
    end
    
    subgraph "lib/db/projects.js Functions"
        createProject["createProject()"]
        getProjects["getProjects()"]
        getProject["getProject()"]
        updateProject["updateProject()"]
        deleteProject["deleteProject()"]
        isExistByName["isExistByName()"]
        getTaskConfig["getTaskConfig()"]
    end
    
    subgraph "Database Layer"
        DB_PROJECTS["db.projects"]
        DB_USAGE["db.llmUsageLogs"]
        PRISMA_CLIENT["@prisma/client"]
    end
    
    API_PROJECTS -->|"GET"| getProjects
    API_PROJECTS -->|"POST"| createProject
    API_PROJECT_ID -->|"GET"| getProject
    API_PROJECT_ID -->|"PUT"| updateProject
    API_PROJECT_ID -->|"DELETE"| deleteProject
    
    createProject --> DB_PROJECTS
    getProjects --> DB_PROJECTS
    getProjects --> DB_USAGE
    getProject --> DB_PROJECTS
    updateProject --> DB_PROJECTS
    deleteProject --> DB_PROJECTS
    
    DB_PROJECTS --> PRISMA_CLIENT
    DB_USAGE --> PRISMA_CLIENT
```

**Sources:** [app/api/projects/route.js:1-43](), [lib/db/projects.js:1-153](), [app/api/projects/[projectId]/route.js:1-66]()

## Core Project Operations

### Project Creation and Validation

The system implements project creation with automatic directory setup, name validation, and optional model configuration reuse from existing projects.

| Function | Purpose | Parameters | Returns |
|----------|---------|------------|---------|
| `createProject` | Creates project with file system structure | `projectData: {name, description}` | Project object |
| `isExistByName` | Validates project name uniqueness | `name: string` | `boolean` |

### Project Creation Flow with Configuration Reuse

```mermaid
sequenceDiagram
    participant Client as "CreateProjectDialog"
    participant POST_Route as "POST /api/projects/route.js"
    participant isExistByName as "isExistByName()"
    participant createProject as "createProject()"
    participant getModelConfig as "getModelConfigByProjectId()"
    participant createInit as "createInitModelConfig()"
    participant fs as "fs.promises"
    participant db as "db.projects"
    
    Client->>POST_Route: "POST {name, description, reuseConfigFrom?}"
    POST_Route->>isExistByName: "Check name uniqueness"
    isExistByName->>db: "count({where: {name}})"
    
    alt name is unique
        POST_Route->>createProject: "projectData"
        createProject->>fs: "mkdir(projectDir, {recursive: true})"
        createProject->>fs: "mkdir(projectDir/files)"
        createProject->>db: "create({data: {id: nanoid(12), ...}})"
        db-->>createProject: "newProject"
        
        alt reuseConfigFrom provided
            POST_Route->>getModelConfig: "reuseConfigFrom"
            getModelConfig-->>POST_Route: "configData[]"
            POST_Route->>createInit: "newData with newProject.id"
        end
        
        POST_Route-->>Client: "201 Created newProject"
    else name exists
        POST_Route-->>Client: "400 Bad Request"
    end
```

The creation process includes:
- **Unique ID Generation**: `nanoid(12)` generates 12-character project IDs [lib/db/projects.js:13-13]().
- **File System Setup**: Creates project directory with a `files/` subdirectory for raw assets [lib/db/projects.js:15-19]().
- **Configuration Reuse**: If `reuseConfigFrom` is provided, model configurations are cloned to the new project [app/api/projects/route.js:15-26]().

**Sources:** [app/api/projects/route.js:4-32](), [lib/db/projects.js:11-31](), [lib/db/projects.js:33-45]()

### Project Retrieval and Usage Statistics

The system supports bulk listing with aggregated relationship data and token usage statistics for the dashboard.

```mermaid
graph TB
    subgraph "Project Listing Logic"
        getProjects_fn["getProjects() in lib/db/projects.js"]
        db_projects_findMany["db.projects.findMany()"]
        include_count["include: {_count: {select: {Datasets, Questions, ImageDatasets, EvalDatasets}}}"]
        token_stats["db.llmUsageLogs.groupBy({by: ['projectId'], _sum: {inputTokens, outputTokens}})"]
    end
    
    subgraph "Frontend Display"
        ProjectCard["ProjectCard.js component"]
        StatItem["StatItem component"]
    end
    
    getProjects_fn --> db_projects_findMany
    db_projects_findMany --> include_count
    getProjects_fn --> token_stats
    token_stats -->|"Merge by projectId"| ProjectCard
    ProjectCard --> StatItem
```

The retrieval system provides:
- **Aggregated Counts**: Includes totals for Questions, Datasets, ImageDatasets, and EvalDatasets [lib/db/projects.js:50-60]().
- **Token Tracking**: Aggregates `inputTokens` and `outputTokens` from `llmUsageLogs` for every project [lib/db/projects.js:69-80]().
- **Formatting**: The `ProjectCard` component formats large token numbers using `toLocaleString()` [components/home/ProjectCard.js:36-36]().

**Sources:** [lib/db/projects.js:48-101](), [components/home/ProjectCard.js:32-53](), [components/home/ProjectCard.js:183-209]()

## Project Configuration and Updates

### Project Detail and Updates

The `/api/projects/[projectId]` endpoint handles single project operations:
- **GET**: Returns project metadata combined with the project's task configuration [app/api/projects/[projectId]/route.js:4-17]().
- **PUT**: Updates project fields. Validates that at least `name` or `defaultModelConfigId` is present [app/api/projects/[projectId]/route.js:20-48]().
- **DELETE**: Removes the project from the database and deletes the corresponding directory on the file system [app/api/projects/[projectId]/route.js:51-65]().

### Version Checking

The system can check for new versions by comparing local metadata with remote repositories.
- **Check Update**: `GET /api/check-update` reads the local version from `package.json` [app/api/check-update/route.js:6-15]() and compares it against the latest release tag from the GitHub API [app/api/check-update/route.js:18-34]().

**Sources:** [app/api/projects/[projectId]/route.js:1-66](), [app/api/check-update/route.js:1-87]()

## LLM Configuration and Discovery

### Provider and Model Discovery

APIs allow projects to discover available LLM providers and sync their model lists.

- **Provider List**: `GET /api/llm/providers` returns available providers (e.g., Ollama, OpenAI, DeepSeek) sorted by priority [app/api/llm/providers/route.js:6-14](). If no providers exist, it initializes the database with a default list [lib/db/llm-providers.js:11-69]().
- **Model Fetching**: `POST /api/llm/fetch-models` communicates with external endpoints. It handles provider-specific pathing, such as appending `/tags` for Ollama or `/models` for OpenAI-compatible services [app/api/llm/fetch-models/route.js:15-27]().
- **Model Storage**: `GET /api/llm/model?providerId=...` retrieves cached models from the database [app/api/llm/model/route.js:5-21]().

**Sources:** [app/api/llm/providers/route.js:1-15](), [lib/db/llm-providers.js:4-74](), [app/api/llm/fetch-models/route.js:1-76](), [app/api/llm/model/route.js:1-40]()

## File System Integration

The `lib/db/projects.js` module bridges the database and the local file system.

```mermaid
graph LR
    subgraph "lib/db/projects.js"
        createProject_fn["createProject()"]
        deleteProject_fn["deleteProject()"]
        getTaskConfig_fn["getTaskConfig()"]
    end
    
    subgraph "FileSystem Operations"
        mkdir["fs.promises.mkdir"]
        rm["fs.promises.rm"]
        readJson["readJsonFile()"]
    end
    
    subgraph "Directory Structure"
        Root["Project Root"]
        ProjDir["Project ID Folder"]
        FilesDir["files/ Subfolder"]
        ConfigJson["task-config.json"]
    end
    
    createProject_fn --> mkdir
    mkdir --> ProjDir
    mkdir --> FilesDir
    
    deleteProject_fn --> rm
    rm --> ProjDir
    
    getTaskConfig_fn --> readJson
    readJson --> ConfigJson
```

### Directory Management Utilities
Specific API routes handle OS-level directory operations:
- **Open Directory**: `POST /api/projects/open-directory` uses `child_process.exec` to open the project folder in the OS file explorer (`explorer` on Windows, `open` on macOS, `xdg-open` on Linux) [app/api/projects/open-directory/route.js:31-46]().
- **Delete Directory**: `POST /api/projects/delete-directory` performs a recursive removal of the project path [app/api/projects/delete-directory/route.js:13-59]().

**Sources:** [lib/db/projects.js:10-31](), [lib/db/projects.js:128-140](), [app/api/projects/open-directory/route.js:1-63](), [app/api/projects/delete-directory/route.js:1-60]()

---

# Page: Evaluation & Monitoring APIs

# Evaluation & Monitoring APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/monitoring/logs/route.js](app/api/monitoring/logs/route.js)
- [app/api/monitoring/stats/route.js](app/api/monitoring/stats/route.js)
- [app/api/monitoring/summary/route.js](app/api/monitoring/summary/route.js)
- [app/api/projects/[projectId]/batch-delete-files/route.js](app/api/projects/[projectId]/batch-delete-files/route.js)
- [app/api/projects/[projectId]/blind-test-tasks/[taskId]/current/route.js](app/api/projects/[projectId]/blind-test-tasks/[taskId]/current/route.js)
- [app/api/projects/[projectId]/blind-test-tasks/[taskId]/question/route.js](app/api/projects/[projectId]/blind-test-tasks/[taskId]/question/route.js)
- [app/api/projects/[projectId]/blind-test-tasks/[taskId]/route.js](app/api/projects/[projectId]/blind-test-tasks/[taskId]/route.js)
- [app/api/projects/[projectId]/blind-test-tasks/[taskId]/stream-model/route.js](app/api/projects/[projectId]/blind-test-tasks/[taskId]/stream-model/route.js)
- [app/api/projects/[projectId]/blind-test-tasks/[taskId]/stream/route.js](app/api/projects/[projectId]/blind-test-tasks/[taskId]/stream/route.js)
- [app/api/projects/[projectId]/blind-test-tasks/[taskId]/vote/route.js](app/api/projects/[projectId]/blind-test-tasks/[taskId]/vote/route.js)
- [app/api/projects/[projectId]/blind-test-tasks/route.js](app/api/projects/[projectId]/blind-test-tasks/route.js)
- [app/api/projects/[projectId]/dataset-conversations/route.js](app/api/projects/[projectId]/dataset-conversations/route.js)
- [app/api/projects/[projectId]/datasets/batch-evaluate/route.js](app/api/projects/[projectId]/datasets/batch-evaluate/route.js)
- [app/api/projects/[projectId]/eval-datasets/route.js](app/api/projects/[projectId]/eval-datasets/route.js)
- [app/api/projects/[projectId]/eval-tasks/route.js](app/api/projects/[projectId]/eval-tasks/route.js)
- [app/projects/[projectId]/blind-test-tasks/components/BlindTestTaskCard.js](app/projects/[projectId]/blind-test-tasks/components/BlindTestTaskCard.js)
- [app/projects/[projectId]/blind-test-tasks/components/CreateBlindTestDialog.js](app/projects/[projectId]/blind-test-tasks/components/CreateBlindTestDialog.js)
- [app/projects/[projectId]/eval-tasks/components/EvalTaskCard.js](app/projects/[projectId]/eval-tasks/components/EvalTaskCard.js)
- [components/datasets/DatasetRatingSection.js](components/datasets/DatasetRatingSection.js)
- [lib/services/tasks/model-evaluation.js](lib/services/tasks/model-evaluation.js)

</details>



This section documents the backend infrastructure for assessing LLM performance through automated evaluation tasks, manual blind tests (Arena), and system-wide monitoring of LLM usage and costs.

## 1. Evaluation Datasets API

Evaluation datasets serve as the "ground truth" for testing models. They are distinct from training datasets and support multiple question types: `open_ended`, `short_answer`, `single_choice`, and `true_false`.

### Endpoints
*   **GET** `/api/projects/[projectId]/eval-datasets`: Retrieves a paginated list of evaluation questions. Supports filtering by `questionType`, `tags`, `keyword`, and `chunkId`. It can also return statistics if `includeStats=true` is passed [app/api/projects/[projectId]/eval-datasets/route.js:7-49]().
*   **POST** `/api/projects/[projectId]/eval-datasets`: Handles both single creation and batch creation of evaluation items. For batching, it accepts an array of items or an object with an `items` array [app/api/projects/[projectId]/eval-datasets/86-164]().
*   **DELETE** `/api/projects/[projectId]/eval-datasets`: Batch deletes evaluation items by ID using `Promise.all` to process multiple `deleteEvalQuestion` calls [app/api/projects/[projectId]/eval-datasets/59-81]().

### Data Flow: Dataset to Evaluation
Users can promote high-quality training data to the evaluation set. The `DatasetRatingSection` component facilitates this by calling the `copy-to-eval` endpoint or generating variants using an LLM via the `generate-eval-variant` endpoint [components/datasets/DatasetRatingSection.js:146-210]().

**Sources:** [app/api/projects/[projectId]/eval-datasets/route.js:1-164](), [components/datasets/DatasetRatingSection.js:146-244]()

---

## 2. Model Evaluation Tasks API

Evaluation tasks automate the process of running an LLM against an evaluation dataset and scoring the results. For subjective questions (`short_answer`, `open_ended`), a "Judge Model" is utilized to provide scores based on defined anchors [app/api/projects/[projectId]/eval-tasks/route.js:104-123]().

### Task Creation Lifecycle
1.  **Validation**: Ensures models are selected, subjective questions have an assigned judge, and the judge model is not one of the models being tested [app/api/projects/[projectId]/eval-tasks/route.js:96-137]().
2.  **Persistence**: Creates a record in the `db.task` table with `taskType: 'model-evaluation'`. One task is created per model being evaluated [app/api/projects/[projectId]/eval-tasks/route.js:139-185]().
3.  **Execution**: Triggers `processTask(newTask.id)` asynchronously via the background task system [app/api/projects/[projectId]/eval-tasks/route.js:189-193]().

### Evaluation Task Flow
The following diagram illustrates the relationship between the API layer and the database entities during an evaluation run.

**Model Evaluation Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User (UI)"] -- "Select Models & Judge" --> TaskReq["Evaluation Request"]
        TaskReq -- "Define Scoring" --> Anchors["Score Anchors"]
    end

    subgraph "Code Entity Space"
        TaskReq --> Route["app/api/projects/[projectId]/eval-tasks/route.js"]
        Route --> TaskTable["db.task (taskType: 'model-evaluation')"]
        Route --> Service["lib/services/tasks/processTask"]
        
        TaskTable -- "modelInfo" --> ModelCfg["db.modelConfig"]
        TaskTable -- "detail.evalDatasetIds" --> EvalDB["db.evalDatasets"]
        
        Service -- "Generates" --> Results["db.evalResults"]
        Results -- "judgeResponse" --> UI["app/projects/[projectId]/eval-tasks/components/EvalTaskCard.js"]
    end
```
**Sources:** [app/api/projects/[projectId]/eval-tasks/route.js:80-207](), [app/projects/[projectId]/eval-tasks/components/EvalTaskCard.js:39-68](), [app/api/projects/[projectId]/eval-tasks/route.js:1-74]()

---

## 3. Blind Test (Arena) APIs

The Blind Test system allows side-by-side comparison of two models (Model A and Model B) where the model identities are hidden from the evaluator to prevent bias.

### Key Features
*   **Randomized Swapping**: The server randomly swaps the "Left" and "Right" positions of models during response generation [app/api/projects/[projectId]/blind-test-tasks/[taskId]/current/route.js:130]() and streaming [app/api/projects/[projectId]/blind-test-tasks/[taskId]/stream/route.js:57]().
*   **Streaming Comparison**: Supports concurrent streaming from both models for real-time comparison using `ReadableStream` and `Promise.all` [app/api/projects/[projectId]/blind-test-tasks/[taskId]/stream/route.js:61-178]().
*   **Scoring Logic**: Votes (`left`, `right`, `both_good`, `both_bad`) are translated into numeric scores (1, 0.5, or 0) and attributed to the correct model based on the stored `isSwapped` state [app/api/projects/[projectId]/blind-test-tasks/[taskId]/vote/route.js:51-70]().

### Blind Test Endpoints
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `.../blind-test-tasks` | List all blind test tasks and aggregate their total scores from `db.evalResults` [app/api/projects/[projectId]/blind-test-tasks/route.js:7-62]() |
| `POST` | `.../blind-test-tasks` | Initialize a new Arena task with `taskType: 'blind-test'` [app/api/projects/[projectId]/blind-test-tasks/route.js:116-208]() |
| `GET` | `.../[taskId]/current` | Fetch current question and parallel model answers using `LLMClient.chat` [app/api/projects/[projectId]/blind-test-tasks/[taskId]/current/route.js:9-153]() |
| `POST` | `.../[taskId]/vote` | Submit user vote and update task progress/scores in `db.evalResults` [app/api/projects/[projectId]/blind-test-tasks/[taskId]/vote/route.js:9-154]() |
| `GET` | `.../[taskId]/stream` | Multi-model streaming endpoint for real-time Arena comparison [app/api/projects/[projectId]/blind-test-tasks/[taskId]/stream/route.js:9-208]() |
| `GET` | `.../[taskId]/stream-model` | Stream answer for a specific model (A or B) [app/api/projects/[projectId]/blind-test-tasks/[taskId]/stream-model/route.js:10-92]() |

**Sources:** [app/api/projects/[projectId]/blind-test-tasks/route.js:1-111](), [app/api/projects/[projectId]/blind-test-tasks/[taskId]/vote/route.js:1-154](), [app/api/projects/[projectId]/blind-test-tasks/[taskId]/stream/route.js:9-208]()

---

## 4. Monitoring & Usage APIs

The monitoring system tracks all interactions with external LLM providers to provide visibility into token consumption, latency, and success rates.

### Usage Logging Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Cost["Cost Analysis"]
        Latency["Performance Tracking"]
    end

    subgraph "Code Entity Space"
        LLMClient["lib/llm/core/index.js"] -- "Logs Usage" --> UsageLogs["db.llmUsageLogs"]
        UsageLogs --> SummaryRoute["app/api/monitoring/summary/route.js"]
        SummaryRoute -- "Calculate totalTokens/avgLatency" --> Dashboard["Monitoring UI"]
    end
```

### Monitoring Data Aggregation
The `summary` endpoint aggregates data from `db.llmUsageLogs` to provide:
*   **Trend Analysis**: Token usage grouped by hour (24h) or date [app/api/monitoring/summary/route.js:80-92]().
*   **Model Distribution**: Total tokens consumed per model [app/api/monitoring/summary/route.js:94-98]().
*   **Performance Metrics**: Total calls, success/failure rates, and average latency [app/api/monitoring/summary/route.js:54-63]().

### Endpoints
*   **GET** `/api/monitoring/summary`: High-level summary of total tokens, success rates, and trends filtered by `timeRange`, `projectId`, and `provider` [app/api/monitoring/summary/route.js:6-132]().
*   **GET** `/api/monitoring/logs`: Retrieves detailed logs with pagination and filters for specific requests (referenced in schema) [app/api/monitoring/summary/route.js:40-52]().

**Sources:** [app/api/monitoring/summary/route.js:1-132](), [lib/llm/core/index.js]() (referenced)

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/projects/[projectId]/datasets/page.js](app/projects/[projectId]/datasets/page.js)
- [app/projects/[projectId]/text-split/page.js](app/projects/[projectId]/text-split/page.js)
- [components/LanguageSwitcher.js](components/LanguageSwitcher.js)
- [lib/i18n.js](lib/i18n.js)
- [locales/en/translation.json](locales/en/translation.json)
- [locales/it/translation.json](locales/it/translation.json)
- [locales/pt-BR/translation.json](locales/pt-BR/translation.json)
- [locales/tr/translation.json](locales/tr/translation.json)
- [locales/zh-CN/translation.json](locales/zh-CN/translation.json)

</details>



This document covers the internationalization (i18n) system in Easy Dataset, which provides multi-language support for the web application. The system enables the application to display text content in different languages, currently supporting English, Chinese, Turkish, Portuguese, and Italian locales.

## Architecture Overview

The internationalization system is built on `i18next` and `react-i18next`. It uses a hierarchical translation key structure with locale-specific JSON files and supports automatic language detection and persistence via local storage.

**Internationalization System Architecture**

```mermaid
graph TB
    subgraph "Translation Storage"
        ZhCnJson["locales/zh-CN/translation.json<br/>Chinese translations"]
        EnJson["locales/en/translation.json<br/>English translations"]
        TrJson["locales/tr/translation.json<br/>Turkish translations"]
        PtBrJson["locales/pt-BR/translation.json<br/>Portuguese translations"]
        ItJson["locales/it/translation.json<br/>Italian translations"]
    end
    
    subgraph "I18n Engine"
        I18nLib["lib/i18n.js"]
        LangDetector["LanguageDetector<br/>(localStorage/navigator)"]
        I18nInstance["i18nInstance"]
    end
    
    subgraph "React Components"
        LangSwitcher["LanguageSwitcher.js<br/>components/LanguageSwitcher.js"]
        UseTranslationHook["useTranslation()<br/>React hook"]
        TFunc["t(key, params)<br/>Translation function"]
    end
    
    ZhCnJson & EnJson & TrJson & PtBrJson & ItJson --> I18nLib
    I18nLib --> I18nInstance
    LangDetector --> I18nInstance
    I18nInstance --> UseTranslationHook
    UseTranslationHook --> TFunc
    
    LangSwitcher -- "i18n.changeLanguage()" --> I18nInstance
```

Sources: [lib/i18n.js:1-45](), [components/LanguageSwitcher.js:8-37](), [locales/zh-CN/translation.json:1-11](), [locales/en/translation.json:1-11](), [locales/it/translation.json:1-14]()

## Implementation Details

### Configuration and Initialization
The i18n system is initialized in `lib/i18n.js`. It configures the supported languages and detection strategies to ensure a consistent user experience across sessions.

*   **Initialization**: The system uses `i18next-browser-languagedetector` to check `localStorage` (key: `i18nextLng`) and the browser `navigator` [lib/i18n.js:17-68]().
*   **Normalization**: A custom `convertDetectedLanguage` function ensures that various Chinese locales (e.g., `zh`, `zh-TW`) default to `zh-CN` [lib/i18n.js:58-65]().
*   **Supported Locales**: Currently supports `en`, `zh`, `zh-CN`, `tr`, `pt-BR`, and `it` [lib/i18n.js:45]().

### Translation File Structure
Translation files are organized in a hierarchical JSON structure located in the `locales/` directory. Each file contains keys mapped to specific UI components or functional domains.

| Category | Purpose | Example Keys |
|----------|---------|--------------|
| `language` | UI labels for language switching | `switchToEnglish`, `english`, `chineseSimplified` |
| `settings` | Project and task configuration labels | `promptConfig`, `textSplitSettings`, `chunkSize` |
| `questions` | Question generation and list management | `autoGenerateDataset`, `filterAnswered`, `listView` |
| `datasets` | Dataset management and export | `management`, `confirmDelete`, `exportFormat` |

Sources: [locales/en/translation.json:2-128](), [locales/zh-CN/translation.json:2-128](), [locales/tr/translation.json:2-128]()

## Language Switching System

Language switching is handled by the `LanguageSwitcher` component, typically located in the application header. It provides a dropdown menu for users to select their preferred language and persists the choice.

**Language Switcher Component Flow**

```mermaid
sequenceDiagram
    participant User
    participant LS as LanguageSwitcher [components/LanguageSwitcher.js]
    participant I18n as i18nInstance [lib/i18n.js]
    participant Store as LocalStorage
    
    User->>LS: Clicks TranslateIcon
    LS->>User: Shows Menu with languages [en, zh-CN, tr, pt-BR, it]
    User->>LS: Selects "Italiano"
    LS->>I18n: changeLanguage('it')
    I18n->>Store: Set 'i18nextLng' = 'it'
    I18n-->>LS: Trigger Re-render
    LS->>User: UI updates to Italian
```

Sources: [components/LanguageSwitcher.js:14-37](), [lib/i18n.js:54-57](), [locales/it/translation.json:1-14]()

## Implementation Patterns

Components use the `useTranslation` hook from `react-i18next` to access the `t` function for string lookups.

### Basic Usage
The `t` function is used to fetch strings by their dot-notated key path.
```javascript
// app/projects/[projectId]/text-split/page.js
import { useTranslation } from 'react-i18next';

export default function TextSplitPage({ params }) {
  const { t } = useTranslation();
  // ...
  toast.success(t('settings.saveSuccess'));
}
```
Sources: [app/projects/[projectId]/text-split/page.js:5,43,122-124]()

### Parameter Interpolation
The system supports dynamic content using double curly braces `{{}}` in JSON files, allowing variables to be injected into translated strings.

*   **JSON Definition**: `"questionGenLength": "{{length}} 个字符生成一个问题"` [locales/zh-CN/translation.json:76]()
*   **Code Usage**: `t('questions.selectedCount', { count: selectedIds.length })` [locales/zh-CN/translation.json:162]()

### Context-Aware Filtering
Some components use translation keys to manage UI state, such as filtering datasets or questions based on status labels defined in the locale files.
```javascript
// app/projects/[projectId]/datasets/page.js
const { t } = useTranslation();
// ...
handleImportSuccess = () => {
  toast.success(t('import.importSuccess', '数据集导入成功'));
};
```
Sources: [app/projects/[projectId]/datasets/page.js:10,42,111]()

## Adding New Languages

To add a new language (e.g., French):

1.  **Create Locale File**: Create `locales/fr/translation.json` by copying an existing file (like `en/translation.json`) and translating the values.
2.  **Register in lib/i18n.js**:
    *   Import the JSON: `import frTranslation from '../locales/fr/translation.json';` [lib/i18n.js:6-10]()
    *   Add to the `resources` object in the `init` call: `fr: { translation: frTranslation }` [lib/i18n.js:25-44]()
    *   Add to the `supportedLngs` array: `['en', ..., 'fr']` [lib/i18n.js:45]()
3.  **Update LanguageSwitcher**: Add the new language entry to the `languages` array in `components/LanguageSwitcher.js` to make it visible in the UI [components/LanguageSwitcher.js:14-20]().

Sources: [lib/i18n.js:6-45](), [components/LanguageSwitcher.js:14-20]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.gitattributes](.gitattributes)
- [.husky/commit-msg](.husky/commit-msg)
- [.npmrc](.npmrc)
- [.prettierrc.js](.prettierrc.js)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README.tr.md](README.tr.md)
- [README.zh-CN.md](README.zh-CN.md)
- [commitlint.config.mjs](commitlint.config.mjs)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [lib/llm/core/providers/minimax.js](lib/llm/core/providers/minimax.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [prisma/schema.prisma](prisma/schema.prisma)
- [prisma/sql.json](prisma/sql.json)
- [public/imgs/arc3.png](public/imgs/arc3.png)

</details>



This guide provides developers with comprehensive information for setting up, modifying, and deploying the Easy Dataset application. It covers the development environment, build system, key technologies, and development workflows.

For specific setup instructions, see [Local Development Setup](#9.1). For database-specific operations, see [Database Management](#9.2). For containerized deployment, see [Docker Deployment](#9.3). For desktop packaging, see [Building Desktop Application](#9.4).

## Development Environment Overview

Easy Dataset is built using a modern web technology stack with both web and desktop deployment targets. The application uses Next.js as the primary framework with Electron for desktop packaging and Prisma for database operations.

### System Architecture Diagram
```mermaid
graph TB
    subgraph "Development Environment"
        NextJS["Next.js 14<br/>Port 1717"]
        React["React 18<br/>UI Framework"]
        Prisma["Prisma ORM<br/>Database Layer"]
        SQLite[("SQLite Database<br/>./local-db/db.sqlite")]
    end
    
    subgraph "Desktop Packaging"
        ElectronMain["electron/main.js<br/>Main Process"]
        ElectronRenderer["Electron Renderer<br/>Next.js App"]
        ElectronBuilder["electron-builder<br/>Cross-platform builds"]
    end
    
    subgraph "AI Integration"
        AISDK["@ai-sdk/openai<br/>AI Provider Abstraction"]
        LangChain["langchain<br/>Document Processing"]
        Providers["OpenAI | Ollama | Zhipu<br/>LLM Providers"]
    end
    
    subgraph "Document Processing"
        PDF2MD["@opendocsg/pdf2md<br/>PDF Processing"]
        Mammoth["mammoth<br/>DOCX Processing"]
        Turndown["turndown<br/>HTML to Markdown"]
    end
    
    NextJS --> React
    NextJS --> Prisma
    Prisma --> SQLite
    ElectronMain --> ElectronRenderer
    ElectronRenderer --> NextJS
    NextJS --> AISDK
    NextJS --> LangChain
    AISDK --> Providers
    NextJS --> PDF2MD
    NextJS --> Mammoth
    NextJS --> Turndown
```

**Sources:** [package.json:48-98](), [package.json:115-115](), [prisma/schema.prisma:1-9]()

## Build System and Scripts

The project uses `npm`/`pnpm` scripts for development, building, and deployment. The build system supports multiple deployment targets including web, Electron desktop apps, Docker containers, and standalone binaries.

### Build Pipeline Flow
```mermaid
flowchart TD
    Dev["pnpm dev<br/>Development Server"] --> PrismaDB["prisma db push<br/>Database Setup"]
    Dev --> NextDev["next dev -p 1717<br/>Next.js Dev Server"]
    
    Build["pnpm build<br/>Production Build"] --> PrismaBuild["prisma db push<br/>Database Migration"]
    Build --> NextBuild["next build<br/>Next.js Build"]
    
    ElectronDev["pnpm electron-dev<br/>Electron Development"] --> Dev
    ElectronDev --> WaitOn["wait-on http://localhost:1717<br/>Wait for Server"]
    ElectronDev --> ElectronStart["electron .<br/>Start Electron"]
    
    ElectronBuild["pnpm electron-build<br/>Desktop Distribution"] --> CleanDist["rm -rf dist<br/>Clean Build"]
    ElectronBuild --> DBTemplate["pnpm db:template<br/>Generate Template DB"]
    ElectronBuild --> Build
    ElectronBuild --> ElectronBuilderCmd["electron-builder -mwl<br/>Cross-platform Build"]
    
    Docker["pnpm docker<br/>Docker Build"] --> DockerBuild["docker build -t easy-dataset .<br/>Container Build"]
    
    PKGBuild["pkg Build<br/>Binary Packaging"] --> PKGConfig["pkg configuration<br/>Targets: mac|win|linux"]
```

**Sources:** [package.json:11-30](), [package.json:32-47](), [Dockerfile:1-45]()

## Key Technologies and Dependencies

The application relies on several core technology stacks organized by functionality:

| Category | Technology | Purpose | Version |
|----------|------------|---------|---------|
| **Framework** | `Next.js` | Web framework | `^14.2.29` |
| **Runtime** | `React` | UI library | `^18.2.0` |
| **Desktop** | `Electron` | Desktop wrapper | `^35.0.0` |
| **Database** | `Prisma` | ORM and migrations | `^6.6.0` |
| **Database** | `SQLite` | Local database | N/A |
| **AI SDK** | `@ai-sdk/openai` | AI abstraction | `^1.3.9` |
| **State** | `Jotai` | State management | `^2.12.3` |
| **UI** | `Material-UI` | Component library | `5.16.14` |
| **i18n** | `i18next` | Internationalization | `^24.2.2` |
| **Build** | `electron-builder` | Desktop packaging | `^24.13.3` |

**Sources:** [package.json:48-111](), [pnpm-lock.yaml:10-187]()

## Development Workflow

The typical development workflow involves several key commands and file locations:

### Local Development
1. **Environment Setup**: Configure `.env` file with `DATABASE_URL` (usually pointing to a local SQLite file).
2. **Database Initialization**: Run `pnpm db:push` to set up the `prisma/schema.prisma` definitions in the database. [package.json:13-13]()
3. **Development Server**: Execute `pnpm dev` to start Next.js on port 1717. [package.json:15-15]()
4. **Electron Development**: Use `pnpm electron-dev` for desktop app development, which concurrently runs the Next.js server and the Electron main process. [package.json:20-20]()

### Key Configuration Files
- **Environment**: `.env` contains database and local paths configuration.
- **Package Management**: `.npmrc` configures npm registry settings, including optional mirrors for Chinese users. [.npmrc:1-3]()
- **Database**: `prisma/schema.prisma` defines data models like `Projects`, `Chunks`, and `Questions`. [prisma/schema.prisma:11-39]()
- **Electron**: `electron/main.js` contains main process logic and window management. [package.json:115-115]()
- **Docker**: `Dockerfile` and `docker-compose.yml` for containerization. [Dockerfile:1-87](), [docker-compose.yml:1-11]()

**Sources:** [.env:1-8](), [.npmrc:1-3](), [package.json:15-20](), [prisma/schema.prisma:11-39]()

## Development Commands Reference

Essential commands for different development scenarios:

### Database Management
- `npm run db:studio` - Open Prisma Studio for database inspection. [package.json:12-12]()
- `npm run db:push` - Push schema changes to the SQLite database. [package.json:13-13]()
- `npm run db:template` - Generate template database for distribution. [package.json:14-14]()

### Development Servers
- `npm run dev` - Start development server with database setup. [package.json:15-15]()
- `npm run start` - Start production server on port 1717. [package.json:17-17]()
- `npm run electron-dev` - Start Electron development with hot reload. [package.json:20-20]()

### Build and Package
- `npm run build` - Build production Next.js application. [package.json:16-16]()
- `npm run electron-pack` - Package Electron app without distribution. [package.json:21-21]()
- `npm run electron-build` - Build cross-platform desktop distributions. [package.json:24-24]()
- `npm run docker` - Build Docker container. [package.json:28-28]()

### Platform-Specific Builds
- `npm run electron-build-mac` - Build macOS application. [package.json:25-25]()
- `npm run electron-build-win` - Build Windows application. [package.json:26-26]()
- `npm run electron-build-linux` - Build Linux application. [package.json:27-27]()

## Packaging and Distribution

Easy Dataset supports multiple distribution formats:

### Electron Desktop Applications
The `electron-builder` configuration in `package.json` defines cross-platform builds:
- **macOS**: DMG packages for Intel and ARM64 architectures. [package.json:151-167]()
- **Windows**: NSIS installer for x64 architecture. [package.json:168-183]()
- **Linux**: AppImage format for x64 architecture. [package.json:27-27]()

### Docker Containers
The `Dockerfile` uses a multi-stage build to support both AMD64 and ARM64 platforms. It automatically configures the correct Prisma `binaryTargets` based on the `TARGETPLATFORM`. [Dockerfile:33-42]()

### Standalone Binaries
The `pkg` configuration creates self-contained executables for macOS, Windows, and Linux by bundling the `.next` output and `node_modules`. [package.json:32-47]()

## Architecture Integration Points

For developers modifying the system, key integration points include:

- **LLM Integration**: Provider abstractions are managed through the AI SDK. See [Technology Stack](#3.1).
- **Database Schema**: The `prisma/schema.prisma` file is the source of truth for all entities. [prisma/schema.prisma:11-200]()
- **Desktop Features**: The `electron/main.js` file manages native desktop capabilities. [package.json:115-115]()
- **API Endpoints**: Next.js API routes handle backend logic. See [Backend API Architecture](#3.4).

**Sources:** [package.json:1-185](), [prisma/schema.prisma:1-200](), [Dockerfile:1-87]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.gitattributes](.gitattributes)
- [.husky/commit-msg](.husky/commit-msg)
- [.npmrc](.npmrc)
- [.prettierrc.js](.prettierrc.js)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README.tr.md](README.tr.md)
- [README.zh-CN.md](README.zh-CN.md)
- [commitlint.config.mjs](commitlint.config.mjs)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [lib/llm/core/providers/minimax.js](lib/llm/core/providers/minimax.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [prisma/schema.prisma](prisma/schema.prisma)
- [prisma/sql.json](prisma/sql.json)
- [public/imgs/arc3.png](public/imgs/arc3.png)

</details>



## Purpose and Scope

This page provides step-by-step instructions for setting up the Easy Dataset development environment on your local machine using npm or pnpm. This guide covers installing dependencies, configuring the database, and running the Next.js development server for web application development.

**Related Pages:**
- For Docker-based deployment, see [9.3 Docker Deployment]()
- For building the Electron desktop application, see [9.4 Building Desktop Application]()  
- For Prisma database workflows and migrations, see [9.2 Database Management]()

---

## Prerequisites

### Required Software

| Software | Minimum Version | Purpose |
|----------|----------------|---------|
| Node.js | 18.x or higher | Runtime environment [package.json:41-44]() |
| npm | 9.x or higher | Package manager (included with Node.js) |
| pnpm | 9.x (optional) | Alternative package manager [pnpm-lock.yaml:1]() |
| Git | Any recent version | Version control |

### System Requirements

- **Operating System**: Windows, macOS, or Linux [README.md:98-109]()
- **Disk Space**: ~2GB for dependencies and build artifacts
- **RAM**: 4GB minimum, 8GB recommended
- **Network**: Internet connection for package installation

---

## Installation Process

### Development Environment Setup Flow

```mermaid
flowchart TD
    Start["Start Local Setup"] --> Clone["Clone Repository"]
    Clone --> Install["Install Dependencies<br/>(npm install or pnpm install)"]
    Install --> EnvSetup["Configure Environment Variables<br/>(.env file)"]
    EnvSetup --> DBPush["Initialize Database<br/>(prisma db push)"]
    DBPush --> DevServer["Start Development Server<br/>(npm run dev)"]
    DevServer --> Verify["Access http://localhost:1717"]
    Verify --> Ready["Development Environment Ready"]
    
    Install -.-> CheckPrisma["Prisma Client Generation"]
    DBPush -.-> CreateDB["Create SQLite db.sqlite"]
```

**Sources:** [README.zh-CN.md:144-165](), [package.json:11-18]()

---

## Step-by-Step Installation

### 1. Clone the Repository

```bash
git clone https://github.com/ConardLi/easy-dataset.git
cd easy-dataset
```

**Sources:** [README.zh-CN.md:144-149]()

### 2. Install Dependencies

Choose either npm or pnpm:

**Using npm:**
```bash
npm install
```

**Using pnpm:**
```bash
pnpm install
```

The installation process will:
- Download all dependencies listed in [package.json:48-97]()
- Install Next.js 14.2.29 [package.json:80](), React 18 [package.json:85](), Prisma 6.6.0 [package.json:109](), and other core packages.
- Generate the Prisma Client automatically via post-install hooks.

**Package Manager Configuration:**

The project includes an `.npmrc` file that can be configured for custom package registries, such as the Taobao registry for users in China [ .npmrc:1-3]().

**Sources:** [README.zh-CN.md:151-155](), [package.json:48-97](), [pnpm-lock.yaml:1-10](), [.npmrc:1-3]()

### 3. Environment Variables Configuration

Create or verify the `.env` file in the project root:

```env
# Prisma Database Connection
DATABASE_URL="file:./db.sqlite"

# Local Storage Path
LOCAL_DB_PATH=./local-db
```

**Environment Variable Definitions:**

| Variable | Default Value | Description |
|----------|--------------|-------------|
| `DATABASE_URL` | `file:./db.sqlite` | SQLite database file location (relative to prisma directory) [prisma/schema.prisma:8]() |
| `LOCAL_DB_PATH` | `./local-db` | Directory for uploaded files and exports |

**Sources:** [prisma/schema.prisma:6-9](), [README.zh-CN.md:186]()

### 4. Database Initialization

The development environment uses SQLite as the embedded database [prisma/schema.prisma:7](). Initialize it using Prisma:

```bash
npm run db:push
```

Or with pnpm:
```bash
pnpm db:push
```

This command executes `prisma db push` [package.json:13]() which:
1. Reads the schema from [prisma/schema.prisma:1-220]()
2. Creates the SQLite database if it doesn't exist.
3. Applies the schema to the database.
4. Generates the Prisma Client TypeScript types.

**Database Schema Overview:**

```mermaid
graph TB
    subgraph "Database Schema"
        Projects["Projects<br/>(id, name, description)"]
        UploadFiles["UploadFiles<br/>(id, projectId, fileName, path)"]
        Chunks["Chunks<br/>(id, projectId, fileId, content)"]
        Questions["Questions<br/>(id, projectId, chunkId, question)"]
        Datasets["Datasets<br/>(id, projectId, questionId, answer)"]
        ModelConfig["ModelConfig<br/>(id, projectId, providerId, modelName)"]
        Tags["Tags<br/>(id, projectId, label, parentId)"]
    end
    
    Projects --> UploadFiles
    Projects --> Chunks
    Projects --> Questions
    Projects --> Datasets
    Projects --> ModelConfig
    Projects --> Tags
    
    UploadFiles --> Chunks
    Chunks --> Questions
    Questions -.->|"generates"| Datasets
```

**Sources:** [prisma/schema.prisma:11-201](), [package.json:13]()

### 5. Start the Development Server

Run the development server:

```bash
npm run dev
```

Or with pnpm:
```bash
pnpm dev
```

The `dev` script executes two operations sequentially [package.json:15]():
1. `prisma db push` - Ensures database schema is up-to-date.
2. `next dev -p 1717` - Starts Next.js development server on port 1717.

**Expected Output:**
```
✓ Ready on http://localhost:1717
○ Compiling / ...
✓ Compiled in XXXms
```

**Sources:** [package.json:15](), [README.zh-CN.md:165]()

---

## Development Server Architecture

### Next.js Development Mode Components

```mermaid
graph LR
    subgraph "Local Development Environment"
        Browser["Browser<br/>localhost:1717"]
        
        subgraph "Next.js Dev Server"
            NextServer["next dev<br/>(Node.js Process)"]
            HMR["Hot Module Replacement"]
            FastRefresh["Fast Refresh"]
            
            subgraph "App Router"
                AppDir["app/ directory<br/>(React Server Components)"]
                APIRoutes["app/api/ routes"]
            end
        end
        
        subgraph "Data Layer"
            PrismaClient["@prisma/client<br/>(Generated ORM)"]
            SQLiteDB[("prisma/db.sqlite<br/>(SQLite Database)")]
            FileSystem["local-db/<br/>(File Storage)"]
        end
    end
    
    Browser <-->|"HTTP Request/Response"| NextServer
    NextServer --> HMR
    NextServer --> FastRefresh
    NextServer --> AppDir
    NextServer --> APIRoutes
    
    APIRoutes --> PrismaClient
    AppDir --> PrismaClient
    PrismaClient --> SQLiteDB
    APIRoutes --> FileSystem
```

**Sources:** [package.json:15](), [prisma/schema.prisma:1-9](), [package.json:80]()

---

## Project Structure for Development

### Key Directories and Files

```mermaid
graph TB
    Root["/easy-dataset"]
    
    subgraph "Application Code"
        App["app/<br/>(Next.js App Router)"]
        Lib["lib/<br/>(Shared Libraries)"]
        Public["public/<br/>(Static Assets)"]
        Components["components/<br/>(React Components)"]
    end
    
    subgraph "Data & Schema"
        Prisma["prisma/<br/>(Database Schema)"]
        LocalDB["local-db/<br/>(Upload Storage)"]
    end
    
    subgraph "Configuration"
        PackageJSON["package.json"]
        NextConfig["next.config.js"]
        EnvFile[".env"]
        TSConfig["tsconfig.json"]
    end
    
    Root --> App
    Root --> Lib
    Root --> Public
    Root --> Components
    Root --> Prisma
    Root --> LocalDB
    Root --> PackageJSON
    Root --> NextConfig
    Root --> EnvFile
```

**Directory Descriptions:**

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `app/` | Next.js 14 App Router pages and API routes | Routes defined within the app directory |
| `lib/` | Shared utilities, database access, LLM clients | LLM providers in `lib/llm/core/providers/` |
| `prisma/` | Database schema and migrations | `schema.prisma` [prisma/schema.prisma:1](), `sql.json` [prisma/sql.json:1]() |
| `local-db/` | Uploaded files and generated exports | Path defined in `.env` [README.zh-CN.md:186]() |
| `public/` | Static assets (images, icons) | `imgs/` [README.md:3](), `locales/` [package.json:124]() |

**Sources:** [package.json:1-185](), [prisma/schema.prisma:1-9](), [README.zh-CN.md:186]()

---

## Verification Steps

### 1. Access the Application

Open your browser and navigate to:
```
http://localhost:1717
```

You should see the Easy Dataset home page with the project list.

### 2. Check Database Connection

Verify the SQLite database was created in the `prisma/` directory as specified in the schema [prisma/schema.prisma:8]().

### 3. Open Prisma Studio (Optional)

For database inspection during development:
```bash
npm run db:studio
```

This opens Prisma Studio at `http://localhost:5555` where you can view and edit database records [package.json:12]().

**Sources:** [package.json:12](), [README.zh-CN.md:165]()

---

## Development Workflow Commands

### Available npm Scripts

```mermaid
graph LR
    subgraph "Development Scripts"
        Dev["npm run dev<br/>(Start dev server)"]
        Build["npm run build<br/>(Production build)"]
        Start["npm run start<br/>(Production server)"]
    end
    
    subgraph "Database Scripts"
        DBPush["npm run db:push<br/>(Apply schema)"]
        DBStudio["npm run db:studio<br/>(Open Prisma Studio)"]
        DBTemplate["npm run db:template<br/>(Generate template DB)"]
    end
    
    subgraph "Electron Scripts"
        ElectronDev["npm run electron-dev<br/>(Dev with Electron)"]
        ElectronBuild["npm run electron-build<br/>(Build desktop app)"]
    end
    
    subgraph "Utilities"
        Lint["npm run lint<br/>(Run linter)"]
        Prettier["npm run prettier<br/>(Format code)"]
    end
```

**Command Reference:**

| Command | Description | When to Use |
|---------|-------------|-------------|
| `npm run dev` | Start development server with HMR [package.json:15]() | Daily development |
| `npm run build` | Create production build [package.json:16]() | Before deployment testing |
| `npm run start` | Run production server [package.json:17]() | Test production build locally |
| `npm run db:push` | Sync Prisma schema to database [package.json:13]() | After schema changes |
| `npm run db:studio` | Open Prisma Studio GUI [package.json:12]() | Database inspection |
| `npm run lint` | Run ESLint [package.json:18]() | Before committing code |
| `npm run prettier` | Format all code files [package.json:29]() | Code cleanup |

**Sources:** [package.json:11-29]()

---

## Common Development Issues

### Issue 1: Port 1717 Already in Use

**Symptom:** Error message `EADDRINUSE: address already in use :::1717`

**Solution:**
```bash
# Find process using port 1717
lsof -i :1717  # macOS/Linux
netstat -ano | findstr :1717  # Windows

# Kill the process or use a different port
npm run dev -- -p 3000
```

### Issue 2: Prisma Client Not Generated

**Symptom:** Import errors for `@prisma/client`

**Solution:**
```bash
# Regenerate Prisma Client
npx prisma generate
```

**Sources:** [prisma/schema.prisma:1-4]()

### Issue 3: Database Schema Mismatch

**Symptom:** Prisma errors about missing tables or columns.

**Solution:**
```bash
# Force push schema (warning: may lose data in development)
npm run db:push -- --accept-data-loss
```

For incremental updates, the project maintains a `sql.json` file for manual schema patches [prisma/sql.json:1-80]().

**Sources:** [package.json:13](), [prisma/sql.json:1-80]()

### Issue 4: Sharp/Image Processing Errors

**Symptom:** Errors related to `sharp` package on specific platforms.

**Solution:**
```bash
# Rebuild native dependencies
npm rebuild sharp
```

The build configuration explicitly handles `sharp` for Electron packaging [package.json:147]().

**Sources:** [package.json:91](), [package.json:147]()

---

## Additional Development Tools

### Electron Development Mode

To run the application in Electron during development:

```bash
npm run electron-dev
```

This runs concurrently [package.json:20]():
1. Next.js dev server on port 1717.
2. `wait-on` to ensure the server is ready.
3. Electron wrapper starting from `electron/main.js` [package.json:115]().

For full Electron build instructions, see [9.4 Building Desktop Application]().

**Sources:** [package.json:20](), [package.json:115]()

---

## Summary

After completing this setup, you should have:

✅ Node.js and npm/pnpm installed  
✅ Repository cloned and dependencies installed  
✅ Environment variables configured  
✅ SQLite database initialized with Prisma  
✅ Development server running on http://localhost:1717  
✅ Hot module replacement working for code changes  

**Next Steps:**
- Explore the codebase starting with [3.3 Frontend Architecture]()
- Learn about database management in [9.2 Database Management]()
- Review the [7 API Reference]() for backend development
- For deployment, see [9.3 Docker Deployment]()

**Sources:** [README.zh-CN.md:144-165](), [package.json:11-29](), [prisma/schema.prisma:1-201]()

---

# Page: Database Management

# Database Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/route.js](app/api/projects/[projectId]/route.js)
- [app/api/projects/migrate/route.js](app/api/projects/migrate/route.js)
- [app/api/projects/unmigrated/route.js](app/api/projects/unmigrated/route.js)
- [app/api/update/route.js](app/api/update/route.js)
- [components/home/MigrationDialog.js](components/home/MigrationDialog.js)
- [lib/db/index.js](lib/db/index.js)
- [lib/db/llm-providers.js](lib/db/llm-providers.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [prisma/schema.prisma](prisma/schema.prisma)
- [prisma/sql.json](prisma/sql.json)

</details>



This document covers database management workflows in Easy Dataset, including Prisma ORM usage, schema management, migrations, and database initialization. For the complete database schema design and relationships, see [Database Schema (3.2)]().

---

## Database Technology Stack

Easy Dataset uses **SQLite** as its embedded database with **Prisma** as the ORM layer. This combination enables zero-configuration deployment across web, Docker, and desktop environments.

### Key Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| SQLite | Embedded relational database | File-based storage at `./local-db/db.sqlite` |
| Prisma Client | Type-safe database client | Generated from `schema.prisma` |
| Prisma Migrations | Schema versioning | Custom migration system via `sql.json` |
| Template Database | Pre-initialized DB for Electron | `prisma/template.sqlite` |

**Sources:** [package.json:12-15](), [prisma/schema.prisma:6-9]()

---

## Prisma Configuration

The Prisma schema defines the database provider, client generation settings, and multi-platform support.

### Generator Configuration

```prisma
generator client {
  provider      = "prisma-client-js"
  binaryTargets = ["native", "darwin-arm64", "darwin", "windows", "debian-openssl-3.0.x", "linux-arm64-openssl-3.0.x", "debian-openssl-1.1.x"]
}

datasource db {
  provider = "sqlite"
  url      = env("DATABASE_URL")
}
```

The `binaryTargets` array ensures Prisma works across all supported platforms for both web and Electron deployments, including ARM and x86 architectures.

**Sources:** [prisma/schema.prisma:1-9]()

---

## Schema Structure Overview

The database schema is organized around a project-centric model with cascading relationships. Below is a high-level entity relationship diagram:

### Entity Relationship Map

```mermaid
graph TD
    Projects["Projects<br/>(id, name, description)"]
    UploadFiles["UploadFiles<br/>(id, fileName, path)"]
    Chunks["Chunks<br/>(id, content, summary)"]
    Questions["Questions<br/>(id, question, label)"]
    Datasets["Datasets<br/>(id, question, answer, cot)"]
    DatasetConversations["DatasetConversations<br/>(id, rawMessages)"]
    GaPairs["GaPairs<br/>(id, genreTitle, audienceTitle)"]
    Tags["Tags<br/>(id, label, parentId)"]
    ModelConfig["ModelConfig<br/>(id, providerId, modelName)"]
    Task["Task<br/>(id, taskType, status)"]
    Images["Images<br/>(id, imageName, path)"]
    ImageDatasets["ImageDatasets<br/>(id, question, answer)"]
    QuestionTemplates["QuestionTemplates<br/>(id, question, answerType)"]
    LlmUsageLogs["LlmUsageLogs<br/>(id, provider, totalTokens)"]
    
    Projects -->|"1:N CASCADE"| UploadFiles
    Projects -->|"1:N CASCADE"| Chunks
    Projects -->|"1:N CASCADE"| Questions
    Projects -->|"1:N CASCADE"| Datasets
    Projects -->|"1:N CASCADE"| DatasetConversations
    Projects -->|"1:N CASCADE"| GaPairs
    Projects -->|"1:N CASCADE"| Tags
    Projects -->|"1:N CASCADE"| ModelConfig
    Projects -->|"1:N CASCADE"| Task
    Projects -->|"1:N CASCADE"| Images
    Projects -->|"1:N CASCADE"| ImageDatasets
    Projects -->|"1:N CASCADE"| QuestionTemplates
    
    UploadFiles -->|"1:N CASCADE"| GaPairs
    Chunks -->|"1:N"| Questions
    GaPairs -->|"1:N"| Questions
    Images -->|"1:N CASCADE"| ImageDatasets
    Tags -->|"self-reference"| Tags
```

All models use cascade deletion from `Projects`, ensuring data integrity when projects are removed.

**Sources:** [prisma/schema.prisma:11-39](), [prisma/schema.prisma:41-53](), [prisma/schema.prisma:55-71]()

---

## Core Database Models

### Projects Model
The root entity that contains all other project-related data. It stores prompt templates and project metadata.

**Sources:** [prisma/schema.prisma:11-39]()

### Content Processing Models
| Model | Purpose | Key Fields |
|-------|---------|------------|
| `UploadFiles` | Uploaded documents | `fileName`, `fileExt`, `path`, `size`, `md5` |
| `Chunks` | Text segments from files | `content`, `summary`, `size`, `fileId` |
| `GaPairs` | Genre-Audience pairs | `genreTitle`, `audienceTitle`, `pairNumber` |
| `Tags` | Hierarchical taxonomy | `label`, `parentId` (self-reference) |

**Sources:** [prisma/schema.prisma:41-84]()

### Question and Dataset Models
| Model | Purpose | Key Fields |
|-------|---------|------------|
| `Questions` | Generated questions | `question`, `label`, `answered`, `gaPairId`, `imageId` |
| `Datasets` | Single-turn Q&A pairs | `question`, `answer`, `cot`, `confirmed`, `score` |
| `DatasetConversations` | Multi-turn dialogues | `rawMessages`, `scenario`, `roleA`, `roleB`, `turnCount` |
| `ImageDatasets` | Image-based Q&A | `imageId`, `question`, `answer`, `answerType` |

**Sources:** [prisma/schema.prisma:86-160](), [prisma/schema.prisma:243-264]()

---

## Database Management Commands

The following npm scripts manage database operations:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `npm run db:studio` | GUI for data browsing | `prisma studio` |
| `npm run db:push` | Sync schema to DB | `prisma db push` |
| `npm run db:template` | Build template DB | `node prisma/generate-template.js` |
| `npm run dev` | Start dev server | `prisma db push && next dev` |

**Sources:** [package.json:11-17]()

---

## Migration System

Easy Dataset uses a **custom migration system** via `sql.json` instead of Prisma's standard migrations. This allows the Electron app to apply incremental SQL updates to existing user databases without requiring the Prisma CLI.

### Migration Execution Flow

The system identifies unmigrated projects by comparing directories in the project root with the `Projects` table in the database via the `GET` handler in `app/api/projects/unmigrated/route.js`.

```mermaid
sequenceDiagram
    participant UI as MigrationDialog.js
    participant API as app/api/projects/migrate/route.js
    participant Logic as lib/db/fileToDb.js
    participant DB as SQLite (via Prisma)
    
    UI->>API: POST /api/projects/migrate
    API->>API: Generate taskId
    API->>Logic: executeMigration(taskId)
    loop Migration Loop
        Logic->>DB: Insert Project/File/Chunk data
        Logic->>API: Update task progress
    end
    API-->>UI: Return taskId
    loop Status Polling
        UI->>API: GET /api/projects/migrate?taskId=...
        API-->>UI: Return progress %
    end
```

### Migration File Structure
The `prisma/sql.json` file contains an array of versioned SQL statements. This is used to patch the SQLite database schema as the application evolves (e.g., adding `gaPairId` to `Questions` or creating the `Task` table).

**Sources:** [prisma/sql.json:1-77](), [app/api/projects/migrate/route.js:10-43](), [app/api/projects/unmigrated/route.js:11-64](), [components/home/MigrationDialog.js:110-144]()

---

## Database Initialization & Seeding

### LLM Provider Seeding
The application ensures that a default set of LLM providers (Ollama, OpenAI, DeepSeek, etc.) exists in the database. The `getLlmProviders` function in `lib/db/llm-providers.js` checks for existing records and seeds the `LlmProviders` table if it is empty.

**Sources:** [lib/db/llm-providers.js:4-74]()

### Electron Startup
When the Electron app starts, it initializes the database.

1. **Path Resolution**: Determines storage path based on environment.
2. **Directory Setup**: Creates folder if missing.
3. **Migration**: Runs any new SQL defined in `sql.json`.

**Sources:** [package.json:15](), [lib/db/index.js:3-13]()

---

## LLM Usage Monitoring

The database includes a specific table `LlmUsageLogs` to track token consumption and costs across different models and projects.

```prisma
model LlmUsageLogs {
  id           String   @id @default(nanoid())
  projectId    String
  provider     String
  model        String
  inputTokens  Int      @default(0)
  outputTokens Int      @default(0)
  totalTokens  Int      @default(0)
  latency      Int      @default(0)
  dateString   String
  createAt     DateTime @default(now())
}
```

**Sources:** [prisma/schema.prisma:315-338](), [prisma/sql.json:70-77]()

---

## Troubleshooting & Best Practices

1. **Schema Sync**: If the Prisma client is out of sync with the SQLite file, run `npm run db:push`.
2. **Database Access**: Use the exported `db` instance from `lib/db/index.js` to ensure a singleton Prisma client is used throughout the Next.js application.
3. **Migration Failures**: If a migration task fails, the status is captured in the `migrationTasks` map and can be retrieved via the API.
4. **Binary Targets**: When building for different OS targets, ensure `binaryTargets` in `schema.prisma` includes the target platform to bundle the correct Prisma engine.

**Sources:** [lib/db/index.js:1-14](), [app/api/projects/migrate/route.js:5-10](), [prisma/schema.prisma:1-4](), [package.json:15]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env](.env)
- [.gitattributes](.gitattributes)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.npmrc](.npmrc)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README.tr.md](README.tr.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [lib/llm/core/providers/minimax.js](lib/llm/core/providers/minimax.js)
- [public/imgs/1.png](public/imgs/1.png)
- [public/imgs/2.png](public/imgs/2.png)
- [public/imgs/arc3.png](public/imgs/arc3.png)

</details>



This page documents how to deploy Easy Dataset using Docker containers, including official image usage, custom builds, volume configuration, and database initialization. For local NPM-based development setup, see [9.1 Local Development Setup](). For Electron desktop application builds, see [9.4 Building Desktop Application]().

## Overview

Easy Dataset supports Docker deployment through two methods:

1.  **Official Pre-built Image**: Pull from `ghcr.io/conardli/easy-dataset` for immediate deployment [README.zh-CN.md:181]().
2.  **Local Dockerfile Build**: Build custom image from source using the provided `Dockerfile` [Dockerfile:1-86]().

Both methods produce identical runtime behavior and use a multi-stage build architecture with Alpine Linux [Dockerfile:2-48](). The application runs on port `1717` by default [Dockerfile:82]() and requires two volume mounts for data persistence [docker-compose.yml:7-9]().

**Sources**: [README.zh-CN.md:167-202](), [Dockerfile:1-86](), [docker-compose.yml:1-11]()

## Deployment Architecture

The following diagram illustrates the Docker container structure and its interaction with the host system:

**Easy Dataset Container Architecture**
```mermaid
graph TB
    subgraph Host["Host Machine"]
        HostPrisma["./prisma/\n(Host Volume)"]
        HostLocalDB["./local-db/\n(Host Volume)"]
        DockerEngine["Docker Engine"]
    end
    
    subgraph Container["easy-dataset Container"]
        NextJS["Next.js Server\n:1717"]
        
        subgraph AppVolumes["Mounted Volumes"]
            ContainerPrisma["/app/prisma/\n(Database Files)"]
            ContainerLocalDB["/app/local-db/\n(Uploaded Files)"]
        end
        
        subgraph AppFiles["Container Files"]
            NextBuild["/app/.next/\n(Built Application)"]
            NodeModules["/app/node_modules/\n(Production Dependencies)"]
            PrismaTemplate["/app/prisma-template/\n(Init Template)"]
            Entrypoint["/usr/local/bin/docker-entrypoint.sh"]
        end
    end
    
    Browser["Browser\nlocalhost:1717"] --> NextJS
    
    HostPrisma -. "volume mount" .-> ContainerPrisma
    HostLocalDB -. "volume mount" .-> ContainerLocalDB
    
    NextJS --> ContainerPrisma
    NextJS --> ContainerLocalDB
    NextJS --> NextBuild
    NextJS --> NodeModules
    
    Entrypoint -. "initializes" .-> ContainerPrisma
    PrismaTemplate -. "copies to" .-> ContainerPrisma
    
    DockerEngine --> Container
```

**Sources**: [Dockerfile:48-86](), [docker-compose.yml:1-11](), [docker-entrypoint.sh:10-14]()

## Volume Configuration

### Required Volumes

Two volumes must be mounted to ensure data persistence across container restarts [docker-compose.yml:7-9]():

| Host Path | Container Path | Purpose | Critical Files |
| :--- | :--- | :--- | :--- |
| `./local-db` | `/app/local-db` | Uploaded files, exported datasets | User-uploaded PDFs, DOCX, generated JSON/JSONL exports |
| `./prisma` | `/app/prisma` | SQLite database and schema | `db.sqlite` |

The volume paths are defined in `docker-compose.yml` [docker-compose.yml:7-9]():

```yaml
volumes:
  - ./local-db:/app/local-db
  - ./prisma:/app/prisma
```

### Path Consistency with NPM Deployment

The recommended volume mount paths (`./local-db` and `./prisma`) match the default paths used when running via NPM [README.zh-CN.md:191](). This allows seamless switching between deployment methods without data migration.

**Sources**: [docker-compose.yml:7-9](), [README.zh-CN.md:142-165](), [docker-entrypoint.sh:11-14]()

## Official Docker Image Deployment

### Using docker-compose

The standard deployment method uses the pre-built image from GitHub Container Registry [README.zh-CN.md:181]():

**Step 1**: Clone repository and navigate to directory
```bash
git clone https://github.com/ConardLi/easy-dataset.git
cd easy-dataset
```

**Step 2**: Start container using `docker-compose.yml` [docker-compose.yml:1-11]()
```bash
docker-compose up -d
```

**Step 3**: Access application at `http://localhost:1717` [README.zh-CN.md:201]()

**Sources**: [README.zh-CN.md:167-202](), [docker-compose.yml:1-11]()

### Using docker run

For manual container management without `docker-compose` [README.zh-CN.md:223-229]():

```bash
docker run -d \
  -p 1717:1717 \
  -v ./local-db:/app/local-db \
  -v ./prisma:/app/prisma \
  --name easy-dataset \
  ghcr.io/conardli/easy-dataset
```

The `--restart unless-stopped` policy is recommended for production environments [docker-compose.yml:10]().

**Sources**: [docker-compose.yml:1-11](), [README.zh-CN.md:223-229]()

## Local Dockerfile Build

### Multi-Stage Build Process

The `Dockerfile` implements a multi-stage build to minimize final image size [Dockerfile:1-86]():

**Docker Build Stages**
```mermaid
flowchart LR
    subgraph Stage1["Stage 1: pnpm-base"]
        Node20["node:20-alpine"]
        PNPM["pnpm@9"]
    end
    
    subgraph Stage2["Stage 2: builder"]
        BuildDeps["Build Dependencies\n(python3, make, g++, cairo-dev, etc.)"]
        PackageFiles["package.json\npnpm-lock.yaml\n.npmrc"]
        PNPMInstall["pnpm install"]
        SourceCode["Copy Source"]
        PrismaConfigure["Configure Prisma Binary\n(AMD64/ARM64)"]
        PNPMBuild["pnpm build"]
        PNPMPrune["pnpm prune --prod"]
    end
    
    subgraph Stage3["Stage 3: runner"]
        RuntimeDeps["Runtime Dependencies\n(cairo, pango, jpeg, etc.)"]
        ProdNodeModules["node_modules\n(Production Only)"]
        NextDotNext[".next/"]
        PrismaTemplateDir["prisma-template/"]
        EntrypointScript["docker-entrypoint.sh"]
    end
    
    Node20 --> PNPM
    PNPM --> BuildDeps
    BuildDeps --> PackageFiles
    PackageFiles --> PNPMInstall
    PNPMInstall --> SourceCode
    SourceCode --> PrismaConfigure
    PrismaConfigure --> PNPMBuild
    PNPMBuild --> PNPMPrune
    
    PNPMPrune -. "copy" .-> ProdNodeModules
    PNPMBuild -. "copy" .-> NextDotNext
    PNPMBuild -. "copy" .-> PrismaTemplateDir
    EntrypointScript --> RuntimeDeps
```

**Sources**: [Dockerfile:1-86]()

### Build Commands

**Step 1**: Clone repository
```bash
git clone https://github.com/ConardLi/easy-dataset.git
cd easy-dataset
```

**Step 2**: Build image using `Dockerfile` [README.zh-CN.md:217]()
```bash
docker build -t easy-dataset .
```

The build process:
1.  Installs `pnpm@9` globally [Dockerfile:3]().
2.  Installs native build dependencies (canvas libraries) [Dockerfile:13-24]().
3.  Copies package files and runs `pnpm install` [Dockerfile:27-28]().
4.  Configures Prisma binary target based on platform [Dockerfile:34-42]().
5.  Runs `pnpm build` to generate `.next` output [Dockerfile:37, 41]().
6.  Prunes dev dependencies with `pnpm prune --prod` [Dockerfile:45]().
7.  Creates final runtime image with only production dependencies [Dockerfile:48-86]().

**Step 3**: Run container [README.zh-CN.md:223-229]().

**Sources**: [README.zh-CN.md:203-235](), [Dockerfile:1-86]()

### Platform-Specific Configuration

The `Dockerfile` dynamically configures Prisma binary targets based on the build platform using the `TARGETPLATFORM` build argument [Dockerfile:10]():

| Platform | Prisma Binary Target | Configuration Line |
| :--- | :--- | :--- |
| `linux/arm64` | `linux-musl-arm64-openssl-3.0.x` | [Dockerfile:36]() |
| `linux/amd64` (default) | `linux-musl-openssl-3.0.x` | [Dockerfile:40]() |

The binary target is set by modifying `prisma/schema.prisma` during build via `sed` command [Dockerfile:36, 40]().

**Sources**: [Dockerfile:34-42]()

## Database Initialization Process

### Automatic Initialization on First Run

The `docker-entrypoint.sh` script handles database initialization automatically when the container starts [docker-entrypoint.sh:1-71]():

**Database Initialization Flow**
```mermaid
stateDiagram-v2
    [*] --> CheckPrismaDir
    
    CheckPrismaDir --> CreatePrismaDir: Directory missing
    CheckPrismaDir --> CheckDBFile: Directory exists
    
    CreatePrismaDir --> CheckDBFile
    
    CheckDBFile --> DatabaseReady: db.sqlite exists
    CheckDBFile --> CheckEmptyDir: db.sqlite missing
    
    CheckEmptyDir --> InitFromTemplate: Directory empty
    CheckEmptyDir --> ErrorExit: Directory not empty\n(config issue)
    
    InitFromTemplate --> CopyTemplate: Template found
    InitFromTemplate --> RunDBPush: No template
    
    CopyTemplate --> DatabaseReady
    RunDBPush --> DatabaseReady
    
    ErrorExit --> [*]: Exit with error
    DatabaseReady --> StartApp: exec pnpm start
    StartApp --> [*]
    
    note right of CheckDBFile
        Checks: /app/prisma/db.sqlite
        (docker-entrypoint.sh:25)
    end note
    
    note right of InitFromTemplate
        Source: /app/prisma-template/
        (Dockerfile:72)
    end note
    
    note right of RunDBPush
        Command: pnpm prisma db push
        (docker-entrypoint.sh:45)
    end note
```

**Sources**: [docker-entrypoint.sh:1-71](), [Dockerfile:72]()

### Key Paths and Variables

The entrypoint script defines the following paths [docker-entrypoint.sh:11-14]():

```bash
PRISMA_DIR="/app/prisma"
PRISMA_TEMPLATE_DIR="/app/prisma-template"
DB_FILE="$PRISMA_DIR/db.sqlite"
LOCAL_DB_DIR="/app/local-db"
```

### Initialization Logic Flow

1.  **Directory Creation**: Creates `/app/prisma` if missing [docker-entrypoint.sh:19-22]().
2.  **Database Check**: Verifies existence of `db.sqlite` [docker-entrypoint.sh:25]().
3.  **Empty Directory Check**: Ensures safe initialization by checking if the directory is empty [docker-entrypoint.sh:35]().
4.  **Template Copy**: Copies from `/app/prisma-template/` if available [docker-entrypoint.sh:40]().
5.  **Fallback Initialization**: Runs `pnpm prisma db push --accept-data-loss` if no template [docker-entrypoint.sh:45]().
6.  **Error Handling**: Exits with error if directory not empty but database missing [docker-entrypoint.sh:50-61]().

**Sources**: [docker-entrypoint.sh:1-71]()

## Environment Variables

### Default Configuration

The container uses the production environment by default [Dockerfile:80](). Port `1717` is exposed [Dockerfile:82]() and mapped in `docker-compose.yml` [docker-compose.yml:6]().

### Build Context Optimization

The `.dockerignore` file excludes unnecessary files from the Docker build context [.dockerignore:1-16]():

| Pattern | Reason for Exclusion |
| :--- | :--- |
| `node_modules` | Rebuilt during Docker build [.dockerignore:1]() |
| `.next` | Generated during build stage [.dockerignore:2]() |
| `.git`, `.github` | Version control not needed in image [.dockerignore:3-4]() |
| `/local-db` | User data should not be in image [.dockerignore:13]() |
| `/prisma/*.sqlite*` | Database files handled via volumes [.dockerignore:15-16]() |

**Sources**: [Dockerfile:80-82](), [docker-compose.yml:5-6](), [.dockerignore:1-16]()

## Troubleshooting

### Database Initialization Failures

**Symptom**: Container exits with error about missing database but non-empty prisma directory [docker-entrypoint.sh:50-51]().

**Cause**: Volume mounted to `/app/prisma` contains files but no `db.sqlite`.

**Solution**:
1.  Check mounted volume contents: `ls -lh ./prisma/`
2.  Either remove all files in the prisma directory to trigger re-initialization [docker-entrypoint.sh:57]().
3.  Or manually run: `pnpm prisma db push --accept-data-loss` [docker-entrypoint.sh:58]().

### Script Execution Errors

**Symptom**: "no such file or directory" error when executing `docker-entrypoint.sh`.

**Cause**: CRLF line endings from Windows environments.

**Solution**: The Dockerfile includes a `sed` command to strip `\r` characters from the entrypoint script [Dockerfile:76](). Additionally, `.gitattributes` enforces `LF` endings for `.sh` files [.gitattributes:1-3]().

**Sources**: [docker-entrypoint.sh:49-61](), [Dockerfile:74-77](), [.gitattributes:1-3]()

---

# Page: Building Desktop Application

# Building Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/UpdateChecker.js](components/UpdateChecker.js)
- [electron/loading.html](electron/loading.html)
- [electron/main.js](electron/main.js)
- [electron/modules/cache.js](electron/modules/cache.js)
- [electron/modules/database.js](electron/modules/database.js)
- [electron/modules/ipc-handlers.js](electron/modules/ipc-handlers.js)
- [electron/modules/logger.js](electron/modules/logger.js)
- [electron/modules/menu.js](electron/modules/menu.js)
- [electron/modules/server.js](electron/modules/server.js)
- [electron/modules/updater.js](electron/modules/updater.js)
- [electron/modules/window-manager.js](electron/modules/window-manager.js)
- [electron/preload.js](electron/preload.js)
- [electron/util.js](electron/util.js)
- [lib/db/base.js](lib/db/base.js)
- [lib/db/texts.js](lib/db/texts.js)
- [lib/util/logger.js](lib/util/logger.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [prisma/schema.prisma](prisma/schema.prisma)
- [prisma/sql.json](prisma/sql.json)

</details>



## Purpose and Scope

This document covers the process of building and packaging Easy Dataset as a desktop application using Electron. It explains the build configuration, platform-specific requirements, Electron architecture, and distribution strategies. For information about deploying the web version with Docker, see [9.3 Docker Deployment](). For details about the Electron runtime architecture, see [3.6 Desktop Application (Electron)]().

---

## Build Scripts Overview

The desktop build process is managed through npm scripts defined in `package.json` [package.json:11-27](). The application uses `electron-builder` for packaging and `next` for building the frontend.

| Script | Command | Purpose |
|--------|---------|---------|
| `electron-dev` | `concurrently "pnpm dev" "wait-on http://localhost:1717 && electron ."` | Development mode with hot reload [package.json:20]() |
| `electron-pack` | `electron-builder --dir` | Build unpacked directory for testing [package.json:21]() |
| `electron-dist` | `electron-builder` | Build distributable packages [package.json:22]() |
| `electron-build` | `pnpm clean-dist && pnpm db:template && prisma db push && next build && electron-builder -mwl` | Full build for all platforms [package.json:24]() |
| `electron-build-mac` | `pnpm clean-dist && ... && electron-builder --mac` | macOS-specific build [package.json:25]() |
| `electron-build-win` | `pnpm clean-dist && ... && electron-builder --win` | Windows-specific build [package.json:26]() |
| `electron-build-linux` | `pnpm clean-dist && ... && electron-builder --linux` | Linux-specific build [package.json:27]() |

### Build Workflow Diagram

```mermaid
graph TB
    Start["Start Build Process"]
    Clean["clean-dist<br/>package.json:23"]
    Template["db:template<br/>prisma/generate-template.js"]
    PrismaPush["prisma db push<br/>package.json:13"]
    NextBuild["next build<br/>package.json:16"]
    ElectronBuilder["electron-builder<br/>package.json:105"]
    Output["Output in dist/<br/>DMG, NSIS, AppImage"]
    
    Start --> Clean
    Clean --> Template
    Template --> PrismaPush
    PrismaPush --> NextBuild
    NextBuild --> ElectronBuilder
    ElectronBuilder --> Output
```

**Sources:** [package.json:11-27](), [package.json:105]()

---

## Electron Architecture

The desktop application uses a standard Electron multi-process architecture where the main process manages the lifecycle and a Next.js server runs as the backend.

### Process Architecture Diagram

```mermaid
graph TB
    subgraph "Main Process (electron/main.js)"
        MainEntry["electron/main.js<br/>app.whenReady"]
        WindowMgr["modules/window-manager.js<br/>createWindow"]
        ServerMgr["modules/server.js<br/>startNextServer"]
        DBInit["modules/database.js<br/>initializeDatabase"]
        Updater["modules/updater.js<br/>setupAutoUpdater"]
        IPCHandlers["modules/ipc-handlers.js<br/>setupIpcHandlers"]
    end
    
    subgraph "Preload Script (electron/preload.js)"
        Preload["contextBridge.exposeInMainWorld<br/>electronAPI"]
    end
    
    subgraph "Renderer Process (Next.js)"
        NextApp["Next.js App Router<br/>localhost:1717"]
        UpdateUI["UpdateChecker.js<br/>checkForUpdates"]
    end
    
    subgraph "Resources"
        LoadingHTML["electron/loading.html<br/>Splash Screen"]
        TemplateDB["prisma/template.sqlite<br/>Initial DB"]
    end
    
    MainEntry --> WindowMgr
    MainEntry --> ServerMgr
    MainEntry --> DBInit
    MainEntry --> Updater
    MainEntry --> IPCHandlers
    
    WindowMgr --> LoadingHTML
    DBInit --> TemplateDB
    
    Preload --> NextApp
    IPCHandlers --> Preload
    
    UpdateUI --> Preload
    Updater --> UpdateUI
```

**Sources:** [electron/main.js:1-65](), [electron/preload.js:1-74](), [components/UpdateChecker.js:18-44]()

### Main Process Entry Point

The main process is initialized in `electron/main.js` [electron/main.js:1-84]() with the following sequence:

1.  **Logging Setup**: Initialize logging system via `setupLogging(app)` [electron/main.js:20]().
2.  **IPC Handlers**: Register handlers via `setupIpcHandlers` and `setupIpcLogging` [electron/main.js:23-24]().
3.  **Database Initialization**: Calls `initializeDatabase(app)` to prepare the SQLite file and schema [electron/main.js:27]().
4.  **Window Creation**: Create main `BrowserWindow` via `createWindow(isDev, port)` [electron/main.js:30]().
5.  **Server Startup**: In production, start the Next.js server via `startNextServer(port, app)` [electron/main.js:41]().
6.  **Auto-Updater**: Initialize `setupAutoUpdater(mainWindow)` and schedule a check after 10 seconds [electron/main.js:46-56]().

**Sources:** [electron/main.js:17-65](), [electron/modules/server.js:69-151]()

---

## Build Configuration

The `electron-builder` configuration is defined in the `build` field of `package.json` [package.json:117-184]().

### Core Configuration

| Field | Value | Purpose |
|-------|-------|---------|
| `appId` | `com.easydataset.app` | Unique application identifier [package.json:118]() |
| `productName` | `Easy Dataset` | User-facing application name [package.json:119]() |
| `asar` | `true` | Packages app into an archive [package.json:145]() |
| `compression` | `maximum` | Optimizes package size [package.json:150]() |

### Files and Resources

The build includes specific files and excludes unnecessary development assets:

*   **Included Files** [package.json:120-133](): Includes `.next` (Next.js build), `public`, `locales`, and `node_modules`.
*   **Extra Resources** [package.json:134-140](): These files are placed outside the ASAR archive for direct access.
    *   `prisma/schema.prisma`: Required for Prisma client runtime.
    *   `prisma/template.sqlite`: The base database template.
    *   `prisma/sql.json`: Contains incremental SQL migrations.
*   **ASAR Unpack** [package.json:146-149](): Native modules like `sharp` must be unpacked to function correctly.

**Sources:** [package.json:117-150]()

### Platform-Specific Configuration

**macOS** [package.json:151-167]():
*   **Target**: DMG for `arm64` and `x64` architectures.
*   **Icon**: `public/imgs/logo.icns`.
*   **Category**: `public.app-category.developer-tools`.

**Windows** [package.json:168-183]():
*   **Target**: NSIS installer for `x64`.
*   **Icon**: `public/imgs/logo.ico`.
*   **NSIS Options**: Configured for multi-user installation (`perMachine: false`) and allows directory changes [package.json:181-182]().

---

## Database Initialization & Storage

The application uses a hybrid approach for SQLite. It packages a `template.sqlite` and applies migrations at runtime using `sql.json`.

### Database Path Resolution

The function `getDbDirectory` in `lib/db/base.js` determines the storage location based on the environment:

```mermaid
graph TD
    Start["getDbDirectory()<br/>lib/db/base.js:8"]
    IsElectronMain{"In Electron<br/>Main Process?"}
    IsElectronRenderer{"In Electron<br/>Renderer?"}
    DevMode["Development Mode"]
    
    Start --> IsElectronMain
    IsElectronMain -- Yes --> AppData["app.getPath('userData')/local-db<br/>lib/db/base.js:32"]
    IsElectronMain -- No --> IsElectronRenderer
    IsElectronRenderer -- Yes --> PreloadAPI["window.electron.getUserDataPath()<br/>lib/db/base.js:20"]
    IsElectronRenderer -- No --> DevMode
    DevMode --> CWD["process.cwd()/local-db<br/>lib/db/base.js:40"]
```

**Sources:** [lib/db/base.js:8-42]()

### Incremental Migrations
The application applies schema updates by reading `prisma/sql.json`. This file tracks versioned SQL statements to modify the SQLite schema without losing user data [prisma/sql.json:1-78]().

---

## Auto-Updater System

Easy Dataset uses `electron-updater` for background updates. The frontend logic is encapsulated in the `UpdateChecker` component.

### Update Workflow

1.  **Check**: `UpdateChecker.js` calls `window.electron.updater.checkForUpdates()` [components/UpdateChecker.js:28]().
2.  **Notification**: If a version is available, `onUpdateAvailable` is triggered, showing a Snackbar [components/UpdateChecker.js:78-87]().
3.  **Download**: The user can view release notes or trigger a download [components/UpdateChecker.js:223-225]().
4.  **Install**: Once downloaded, `onUpdateDownloaded` notifies the user to install and restart [components/UpdateChecker.js:108-112]().

**Sources:** [components/UpdateChecker.js:1-128](), [electron/main.js:46-56](), [electron/preload.js:27-67]()

---

## Storage Structure

Files are organized within the project root directory, which is typically located in the system's Application Data folder.

| Directory | Purpose | Implementation |
|-----------|---------|----------------|
| `/files` | Stores uploaded Markdown files | [lib/db/texts.js:11]() |
| `/chunks` | Stores text chunks after splitting | [lib/db/texts.js:41]() |
| `/toc` | Stores Table of Contents JSON | [lib/db/texts.js:42]() |
| `/images` | Stores project images | [prisma/schema.prisma:56]() |

**Sources:** [lib/db/texts.js:8-43](), [lib/db/base.js:54-57]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/api/projects/[projectId]/playground/chat/route.js](app/api/projects/[projectId]/playground/chat/route.js)
- [app/api/projects/[projectId]/playground/chat/stream/route.js](app/api/projects/[projectId]/playground/chat/stream/route.js)
- [constant/model.js](constant/model.js)
- [lib/llm/core/index.js](lib/llm/core/index.js)
- [lib/services/tasks/answer-generation.js](lib/services/tasks/answer-generation.js)
- [lib/services/tasks/data-cleaning.js](lib/services/tasks/data-cleaning.js)
- [lib/services/tasks/image-question-generation.js](lib/services/tasks/image-question-generation.js)
- [lib/services/tasks/index.js](lib/services/tasks/index.js)
- [lib/services/tasks/multi-turn-generation.js](lib/services/tasks/multi-turn-generation.js)
- [lib/services/tasks/question-generation.js](lib/services/tasks/question-generation.js)
- [lib/services/tasks/recovery.js](lib/services/tasks/recovery.js)

</details>



This document covers advanced features and specialized system components within Easy Dataset that extend beyond basic document processing and dataset creation. These topics include custom LLM provider integration, sophisticated data augmentation through Genre-Audience pairs, background task recovery mechanisms, and advanced PDF processing strategies.

## Custom LLM Providers

Easy Dataset supports extensible LLM provider integration through a unified `LLMClient` class that abstracts multiple LLM providers. The system uses a factory pattern to dynamically instantiate provider-specific clients based on configuration.

### Provider Architecture

```mermaid
flowchart TB
    subgraph "Client Layer"
        LLMClient["LLMClient<br/>(lib/llm/core/index.js)"]
    end
    
    subgraph "Provider Factory"
        Factory["_createClient(provider, config)"]
    end
    
    subgraph "Provider Implementations"
        Ollama["OllamaClient<br/>(providers/ollama.js)"]
        OpenAI["OpenAIClient<br/>(providers/openai.js)"]
        ZhiPu["ZhiPuClient<br/>(providers/zhipu.js)"]
        OpenRouter["OpenRouterClient<br/>(providers/openrouter.js)"]
        Alibailian["AlibailianClient<br/>(providers/alibailian.js)"]
        MiniMax["MiniMaxClient<br/>(providers/minimax.js)"]
    end
    
    LLMClient --> Factory
    Factory --> Ollama
    Factory --> OpenAI
    Factory --> ZhiPu
    Factory --> OpenRouter
    Factory --> Alibailian
    Factory --> MiniMax
```

The `LLMClient` constructor accepts a configuration object and uses `_createClient()` to instantiate the appropriate provider implementation [lib/llm/core/index.js:74-93](). The system supports major providers like OpenAI, Ollama, DeepSeek, and SiliconFlow through a centralized `MODEL_PROVIDERS` constant [constant/model.js:1-83]().

**Sources:** [lib/llm/core/index.js:63-137](), [constant/model.js:1-83]()

### Core Methods and Usage Logging

The `LLMClient` provides standard interfaces for both synchronous and streaming chat. It also includes an internal `_callClientMethod` wrapper that handles latency tracking and token usage logging via `logLlmUsage` [lib/llm/core/index.js:149-181]().

```mermaid
classDiagram
    class LLMClient {
        +projectId: string
        +config: object
        +chat(prompt, options)
        +chatStream(prompt, options)
        +chatStreamAPI(prompt, options)
        +setProjectId(projectId)
        -_createClient(provider, config)
        -_callClientMethod(method, args)
        -_handleEndpoint(provider, endpoint)
    }
```

For details, see [Custom LLM Providers](#10.1).

## Genre-Audience (GA) Pairs System

The Genre-Audience (GA) pairs system implements data augmentation by generating contextually appropriate question-answer variations adapted to different writing styles and target audiences.

### GA Generation Strategy
The system generates GA pairs to ensure question diversity. During question generation tasks, the `questionService.generateQuestionsForChunkWithGA` method is invoked with `enableGaExpansion: true` to trigger this logic [lib/services/tasks/question-generation.js:93-97]().

For details, see [Genre-Audience (GA) Pairs System](#10.2).

## PDF Processing Strategies

The system supports multiple PDF parsing strategies to handle different document complexities, ranging from standard text extraction to vision-model-based layout analysis using tools like MinerU. These are managed via the `processFileProcessingTask` [lib/services/tasks/index.js:51-53]().

For details, see [PDF Processing Strategies](#10.3).

## Domain Tree Generation

Easy Dataset can automatically generate a domain taxonomy or Table of Contents (TOC) for uploaded files. This AI-powered generation helps organize large documents into a hierarchical structure for better chunking and question targeting.

For details, see [Domain Tree Generation](#10.4).

## Background Task System

The application utilizes an asynchronous task queue to handle long-running operations like batch question generation and dataset optimization without blocking the UI.

### Task Dispatching
Tasks are routed through `processTask` which delegates to specific processors based on `taskType` [lib/services/tasks/index.js:47-84]().

```mermaid
flowchart LR
    TaskDB["Prisma.task"] --> Processor["processTask(taskId)"]
    Processor --> QGen["processQuestionGenerationTask"]
    Processor --> AGen["processAnswerGenerationTask"]
    Processor --> MTGen["processMultiTurnGenerationTask"]
    Processor --> ImgGen["processImageQuestionGenerationTask"]
    Processor --> Clean["processDataCleaningTask"]
```

### Recovery Mechanism
The system includes a recovery service in `lib/services/tasks/recovery.js` that checks for unfinished tasks (status `0`) upon application startup and resumes them in the background [lib/services/tasks/recovery.js:18-85]().

**Sources:** [lib/services/tasks/index.js:28-89](), [lib/services/tasks/recovery.js:45-76]()

For details, see [Background Task System](#10.5).

## Evaluation System

The evaluation subsystem provides tools to assess dataset quality and model performance. It supports various evaluation types, including true/false, single-choice, and short-answer formats, processed via `processDatasetEvaluationTask` and `processModelEvaluationTask` [lib/services/tasks/index.js:60-62](), [lib/services/tasks/index.js:78-80]().

For details, see [Evaluation System](#10.6).

## Resource Monitoring Dashboard

The system tracks LLM usage in real-time, logging token consumption, costs, and latencies for every request made through the `LLMClient` via the `usageLogger` [lib/llm/core/index.js:170-180]().

For details, see [Resource Monitoring Dashboard](#10.7).

## Model Testing Playground

The Playground allows users to compare models side-by-side. It supports both standard POST requests for static responses [app/api/projects/[projectId]/playground/chat/route.js:31-99]() and streaming responses via `chatStreamAPI` for real-time interaction [app/api/projects/[projectId]/playground/chat/stream/route.js:33-89]().

For details, see [Model Testing Playground](#10.8).

## Dataset Square

Dataset Square is a centralized hub for browsing and searching public dataset repositories. It facilitates the discovery of high-quality data for fine-tuning.

For details, see [Dataset Square](#10.9).

---

# Page: Custom LLM Providers

# Custom LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/api/projects/[projectId]/playground/chat/route.js](app/api/projects/[projectId]/playground/chat/route.js)
- [app/api/projects/[projectId]/playground/chat/stream/route.js](app/api/projects/[projectId]/playground/chat/stream/route.js)
- [constant/model.js](constant/model.js)
- [lib/llm/core/index.js](lib/llm/core/index.js)
- [lib/llm/core/providers/alibailian.js](lib/llm/core/providers/alibailian.js)
- [lib/llm/core/providers/base.js](lib/llm/core/providers/base.js)
- [lib/llm/core/providers/ollama.js](lib/llm/core/providers/ollama.js)
- [lib/llm/core/providers/openai.js](lib/llm/core/providers/openai.js)

</details>



This document explains how to add custom Large Language Model (LLM) providers to Easy Dataset. It covers the provider abstraction layer, base client architecture, interface requirements, and the complete implementation process.

For general model configuration and usage, see [Model Configuration](6.2). For the overall LLM integration architecture, see [LLM Integration System](3.5).

## Provider Architecture Overview

Easy Dataset uses a three-layer provider abstraction that enables support for multiple LLM services through a unified interface:

1.  **LLMClient**: Main facade providing unified methods for all providers [lib/llm/core/index.js:63-63]().
2.  **Provider Factory**: Maps provider IDs to implementation classes [lib/llm/core/index.js:118-137]().
3.  **Provider Implementations**: Concrete classes extending `BaseClient` [lib/llm/core/providers/base.js:41-41]().

### Provider Factory System

**Diagram: Provider Factory and Client Mapping**

```mermaid
graph TB
    subgraph "Code Entity Space: lib/llm/core/index.js"
        LLMClient["LLMClient"]
        constructor["constructor(config)"]
        _createClient["_createClient(provider, config)"]
        clientMap["clientMap object"]
    end

    LLMClient --> constructor
    constructor --> _createClient
    _createClient --> clientMap
    
    subgraph "Code Entity Space: lib/llm/core/providers/"
        clientMap --> OllamaClient["ollama.js"]
        clientMap --> OpenAIClient["openai.js"] 
        clientMap --> ZhiPuClient["zhipu.js"]
        clientMap --> OpenRouterClient["openrouter.js"]
        clientMap --> AlibailianClient["alibailian.js"]
        clientMap --> MiniMaxClient["minimax.js"]
        
        OllamaClient --> BaseClient["base.js"]
        OpenAIClient --> BaseClient
        AlibailianClient --> BaseClient
    end
```

The `_createClient()` method in `LLMClient` uses a `clientMap` object to instantiate the appropriate provider client based on the `providerId`. OpenAI-compatible providers (siliconflow, deepseek) reuse `OpenAIClient` [lib/llm/core/index.js:119-136]().

Sources: [lib/llm/core/index.js:63-137]()

### Provider Registry

All supported providers are registered in the `MODEL_PROVIDERS` constant, which defines default endpoints and models:

| Provider | Provider ID | Default Endpoint | Example Models |
| :--- | :--- | :--- | :--- |
| Ollama | `ollama` | `http://127.0.0.1:11434/api` | Local models |
| OpenAI | `openai` | `https://api.openai.com/v1/` | gpt-4o, gpt-4o-mini |
| 硅基流动 | `siliconcloud` | `https://api.siliconflow.cn/v1/` | DeepSeek-R1, DeepSeek-V3 |
| DeepSeek | `deepseek` | `https://api.deepseek.com/v1/` | deepseek-chat, deepseek-reasoner |
| 智谱AI | `zhipu` | `https://open.bigmodel.cn/api/paas/v4/` | glm-4-flash, glm-4-plus |
| 阿里云百炼 | `alibailian` | `https://dashscope.aliyuncs.com/compatible-mode/v1` | qwen-max-latest |
| MiniMax | `minimax` | `https://api.minimax.io/v1` | MiniMax-M2.7 |

Sources: [constant/model.js:1-83]()

## BaseClient Architecture

All provider implementations must extend the `BaseClient` class. This abstract class provides common functionality and defines the interface contract.

### BaseClient Structure

**Diagram: BaseClient Class Structure and Inheritance**

```mermaid
classDiagram
    class BaseClient {
        <<lib/llm/core/providers/base.js>>
        +String endpoint
        +String apiKey
        +String model
        +String provider
        +Object modelConfig
        +constructor(config)
        +chat(messages, options) Promise
        +chatStream(messages, options) Promise
        +chatStreamAPI(messages, options) Promise
        #_getModel()*
    }
    
    class OllamaClient {
        <<lib/llm/core/providers/ollama.js>>
        +_getModel()
        +getModels()
        +chatStreamAPI(messages, options)
    }
    
    class OpenAIClient {
        <<lib/llm/core/providers/openai.js>>
        +_getModel()
    }
    
    class AlibailianClient {
        <<lib/llm/core/providers/alibailian.js>>
        +_getModel()
        +chat(messages, options)
        +_formatMessagesForVision(messages)
    }
    
    BaseClient <|-- OllamaClient
    BaseClient <|-- OpenAIClient
    BaseClient <|-- AlibailianClient
```

Sources: [lib/llm/core/providers/base.js:41-52](), [lib/llm/core/providers/ollama.js:4-15](), [lib/llm/core/providers/openai.js:31-49](), [lib/llm/core/providers/alibailian.js:9-23]()

### Required Interface Methods

All provider clients must implement these methods:

| Method | Purpose | Return Type | Implementation |
| :--- | :--- | :--- | :--- |
| `_getModel()` | Returns Vercel AI SDK model instance | `Model` object | **Required** - Must override [lib/llm/core/providers/base.js:97-99]() |
| `chat(messages, options)` | Standard chat completion | `Promise<Object>` | Provided by `BaseClient` using `generateText` [lib/llm/core/providers/base.js:57-73]() |
| `chatStream(messages, options)` | Streaming with processed response | `Promise<Response>` | Provided by `BaseClient` using `streamText` [lib/llm/core/providers/base.js:78-94]() |
| `chatStreamAPI(messages, options)` | Raw streaming API response | `Promise<Response>` | Provided by `BaseClient` with custom stream handling [lib/llm/core/providers/base.js:104-122]() |

The `BaseClient` provides default implementations for `chat()`, `chatStream()`, and `chatStreamAPI()` using the Vercel AI SDK and native `fetch`. Subclasses only need to implement `_getModel()` to return the appropriate AI SDK model instance.

Sources: [lib/llm/core/providers/base.js:57-122]()

### Method Call Flow

**Diagram: LLMClient Method Delegation and Logging**

```mermaid
sequenceDiagram
    participant User
    participant LLMClient as "LLMClient (lib/llm/core/index.js)"
    participant _callClientMethod as "_callClientMethod"
    participant ProviderClient as "Provider (e.g., OpenAIClient)"
    participant logLlmUsage as "logLlmUsage (lib/llm/usageLogger.js)"
    
    User->>LLMClient: chat(prompt, options)
    LLMClient->>_callClientMethod: _callClientMethod('chat', messages, options)
    _callClientMethod->>ProviderClient: client.chat(messages, options)
    ProviderClient-->>_callClientMethod: response
    Note over _callClientMethod: createLatencyTimer() tracking
    _callClientMethod->>logLlmUsage: logLlmUsage({projectId, provider, model, latency, ...})
    _callClientMethod-->>LLMClient: response
    LLMClient-->>User: response
```

The `_callClientMethod()` wrapper in `LLMClient` handles:
*   Exception catching and error logging [lib/llm/core/index.js:158-162]().
*   Usage statistics tracking via `logLlmUsage` (tokens, latency, status) [lib/llm/core/index.js:170-179]().
*   Provider method invocation [lib/llm/core/index.js:156-157]().

Sources: [lib/llm/core/index.js:149-181]()

## Adding a New Provider

### Step 1: Create Provider Client Class

Create a new file in `lib/llm/core/providers/` extending `BaseClient`. For example, using `createOpenAICompatible` for standard APIs:

```javascript
// lib/llm/core/providers/yourprovider.js
import { createOpenAICompatible } from '@ai-sdk/openai-compatible';
import BaseClient from './base.js';

class YourProviderClient extends BaseClient {
  _getModel() {
    this.client = createOpenAICompatible({
      name: 'yourprovider',
      baseURL: this.endpoint,
      apiKey: this.apiKey
    });
    return this.client(this.model);
  }
}

module.exports = YourProviderClient;
```

Sources: [lib/llm/core/providers/openai.js:31-49](), [lib/llm/core/providers/alibailian.js:9-23]()

### Step 2: Register in Provider Factory

Import and add your provider to the `clientMap` in `lib/llm/core/index.js`:

```javascript
const YourProviderClient = require('./providers/yourprovider');

// inside _createClient
const clientMap = {
  // ...
  yourprovider: YourProviderClient
};
```

Sources: [lib/llm/core/index.js:9-14](), [lib/llm/core/index.js:119-128]()

### Step 3: Add to Provider Registry

Register the provider in `constant/model.js` to make it available in the UI:

```javascript
export const MODEL_PROVIDERS = [
  // ... existing providers
  {
    id: 'yourprovider',
    name: 'Your Provider Name',
    defaultEndpoint: 'https://api.yourprovider.com/v1/',
    defaultModels: ['model-1', 'model-2']
  }
];
```

Sources: [constant/model.js:1-83]()

## Configuration Normalization

The `LLMClient` constructor normalizes configuration across all providers to ensure consistent behavior:

1.  **Endpoint Handling**: `_handleEndpoint` strips `/chat/completions` suffixes and fixes Ollama versioning [lib/llm/core/index.js:98-116]().
2.  **Model Aliasing**: Maps `modelId` or `modelName` to a internal `model` property [lib/llm/core/index.js:81]().
3.  **Parameter Mapping**: Maps `maxTokens` to `max_tokens` and `topP` to `top_p` for API compatibility [lib/llm/core/index.js:83-86]().

Sources: [lib/llm/core/index.js:74-93](), [lib/llm/core/index.js:98-116]()

## Specialized Implementation Examples

### Ollama: Local Model Discovery
`OllamaClient` implements a `getModels()` method that fetches from the `/tags` endpoint to populate local model lists [lib/llm/core/providers/ollama.js:21-37](). It also overrides `chatStreamAPI` to handle the specific Ollama response format and thinking tokens [lib/llm/core/providers/ollama.js:39-194]().

### Alibailian: Vision and Thinking
`AlibailianClient` overrides the `chat` method to support the `enable_thinking` parameter and implements `_formatMessagesForVision` to ensure multimodal payloads follow the standard OpenAI format required by the Alibaba Cloud API [lib/llm/core/providers/alibailian.js:28-134]().

### BaseClient: Chain of Thought (COT) Streaming
The `chatStreamAPI` in `BaseClient` includes a stream processor that detects thinking content and injects `<think>` tags into the text stream for the UI to render reasoning blocks [lib/llm/core/providers/base.js:151-214]().

Sources: [lib/llm/core/providers/ollama.js:21-194](), [lib/llm/core/providers/alibailian.js:28-134](), [lib/llm/core/providers/base.js:104-214]()

---

# Page: Genre-Audience (GA) Pairs System

# Genre-Audience (GA) Pairs System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/distill/questions/route.js](app/api/projects/[projectId]/distill/questions/route.js)
- [app/api/projects/[projectId]/distill/tags/route.js](app/api/projects/[projectId]/distill/tags/route.js)
- [app/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js](app/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js)
- [components/distill/QuestionGenerationDialog.js](components/distill/QuestionGenerationDialog.js)
- [components/distill/TagGenerationDialog.js](components/distill/TagGenerationDialog.js)
- [components/mga/GaPairsIndicator.js](components/mga/GaPairsIndicator.js)
- [components/mga/GaPairsManager.js](components/mga/GaPairsManager.js)
- [lib/llm/prompts/distillQuestions.js](lib/llm/prompts/distillQuestions.js)
- [lib/llm/prompts/distillTags.js](lib/llm/prompts/distillTags.js)
- [lib/llm/prompts/enhancedAnswer.js](lib/llm/prompts/enhancedAnswer.js)
- [lib/llm/prompts/ga-generation.js](lib/llm/prompts/ga-generation.js)
- [lib/llm/prompts/labelRevise.js](lib/llm/prompts/labelRevise.js)
- [lib/llm/prompts/multiTurnConversation.js](lib/llm/prompts/multiTurnConversation.js)
- [lib/services/ga/ga-generation.js](lib/services/ga/ga-generation.js)
- [lib/services/ga/ga-pairs.js](lib/services/ga/ga-pairs.js)

</details>



## Purpose and Scope

The Genre-Audience (GA) Pairs System is a framework for generating diverse questions from uploaded documents by defining multiple contextual perspectives. Based on the **MGA (Massive Genre-Audience)** data augmentation methodology, each GA pair consists of a **Genre** (writing style or content format) and an **Audience** (target reader demographic). These pairs guide the LLM to generate questions and answers appropriate for specific contexts, significantly enhancing the diversity and robustness of fine-tuning datasets.

This document covers the technical implementation of GA pair generation, management, and their integration into the question-answering pipeline.

---

## Core Concepts

### What is a GA Pair?

A GA (Genre-Audience) pair defines a specific contextual lens. In the system, this is represented by the following structure:

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| **Genre Title** | High-level classification of writing style | `genreTitle` [app/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js:120]() |
| **Genre Description** | Detailed characteristics of the genre | `genreDesc` [app/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js:121]() |
| **Audience Title** | Target reader demographic | `audienceTitle` [app/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js:122]() |
| **Audience Description** | Reader background and expectations | `audienceDesc` [app/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js:123]() |

### The 5-Pair Strategy

By default, the system aims to generate **5 unique pairs** per file [lib/llm/prompts/ga-generation.js:12](). This number is chosen to balance diversity against computational cost. If the LLM fails to generate exactly five, the system uses a fallback mechanism [lib/services/ga/ga-generation.js:166-170]().

**Sources:** [lib/llm/prompts/ga-generation.js:8-52](), [lib/services/ga/ga-generation.js:157-173]()

---

## Architecture and Data Flow

The GA system bridges natural language descriptions of personas with database entities and LLM prompts.

### System Components Diagram

```mermaid
graph TB
    subgraph "Frontend Space"
        Indicator["GaPairsIndicator.js"]
        Manager["GaPairsManager.js"]
    end
    
    subgraph "API Space (Next.js Routes)"
        Route["/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js"]
    end
    
    subgraph "Service & Logic Space"
        GAService["lib/services/ga/ga-generation.js"]
        LLMClient["LLMClient (lib/llm/core.js)"]
        Prompts["lib/llm/prompts/ga-generation.js"]
    end
    
    subgraph "Database Space (Prisma)"
        DB["db.gaPairs"]
    end

    Manager -- "POST (regenerate/append)" --> Route
    Route -- "calls generateGaPairs()" --> GAService
    GAService -- "getGAGenerationPrompt()" --> Prompts
    GAService -- "llmClient.getResponse()" --> LLMClient
    LLMClient -- "returns JSON string" --> GAService
    GAService -- "extractJsonFromLLMOutput()" --> Route
    Route -- "saveGaPairs / createGaPairs" --> DB
    Indicator -- "GET" --> Route
    Route -- "getGaPairsByFileId()" --> DB
```

**Sources:** [components/mga/GaPairsIndicator.js:39-49](), [app/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js:11-174](), [lib/services/ga/ga-generation.js:14-57]()

---

## Implementation Details

### 1. Generation Strategy (AI-Powered)

The system uses the `GA_GENERATION_PROMPT` to instruct the LLM to act as a "Genre & Audience Design Specialist" [lib/llm/prompts/ga-generation.js:9](). 

**Key Workflow Steps:**
1. **Text Insight**: Analyze source text style and density [lib/llm/prompts/ga-generation.js:21]().
2. **Scenario Ideation**: Imagine 5 learning scenarios [lib/llm/prompts/ga-generation.js:22]().
3. **Pair Construction**: Create matching titles and descriptions [lib/llm/prompts/ga-generation.js:23]().
4. **Constraint Enforcement**: Exclude visual formats (e.g., videos) and ensure exactly 5 pairs [lib/llm/prompts/ga-generation.js:27-31]().

### 2. Prompt Integration for Answers

Once GA pairs are generated, they are used to "flavor" the answers in the dataset via the `ENHANCED_ANSWER_PROMPT` [lib/llm/prompts/enhancedAnswer.js:4-46]().

```mermaid
graph LR
    subgraph "Natural Language Input"
        Genre["Genre: Academic"]
        Audience["Audience: Researcher"]
    end

    subgraph "Code Entity Space"
        ActivePair["activeGaPair Object"]
        PromptFn["getEnhancedAnswerPrompt()"]
        GAPrompt["GA_PROMPT Template"]
    end

    subgraph "Final LLM Context"
        FinalPrompt["ENHANCED_ANSWER_PROMPT"]
    end

    Genre --> ActivePair
    Audience --> ActivePair
    ActivePair --> PromptFn
    GAPrompt --> PromptFn
    PromptFn -->|"Interpolates {{gaPrompt}}"| FinalPrompt
```

The `GA_PROMPT` snippet is injected into the main answer generation prompt, instructing the model to adjust organization, style, and terminology to match the specific pair [lib/llm/prompts/enhancedAnswer.js:154-168]().

**Sources:** [lib/llm/prompts/enhancedAnswer.js:136-152](), [lib/llm/prompts/enhancedAnswer.js:154-168]()

---

## Management and Persistence

### GA Pairs Manager (`GaPairsManager.js`)

The UI allows users to:
- **Auto-generate**: Calls the API to create pairs using the active project model [components/mga/GaPairsManager.js:99-188]().
- **Append Mode**: Adds new pairs without deleting existing ones [components/mga/GaPairsManager.js:114]().
- **Toggle Activation**: Users can check/uncheck `isActive` to control which perspectives are used during batch generation [components/mga/GaPairsManager.js:55]().

### Database Operations (`lib/db/ga-pairs.js`)

The system handles two primary persistence modes:
1. **Overwrite**: `saveGaPairs` deletes old pairs and inserts new ones [app/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js:132]().
2. **Append**: `createGaPairs` adds new records and increments the `pairNumber` [app/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js:128]().

**Sources:** [components/mga/GaPairsManager.js:190-230](), [app/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js:109-141]()

---

## Technical Reference

### API Endpoint: `POST /api/projects/[projectId]/files/[fileId]/ga-pairs`

| Parameter | Type | Description |
|-----------|------|-------------|
| `regenerate` | Boolean | If true, forces new generation even if pairs exist [app/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js:14](). |
| `appendMode` | Boolean | If true, keeps existing pairs and adds more [app/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js:14](). |
| `language` | String | Target language for the descriptions (e.g., 'en', 'zh') [app/api/projects/[projectId]/files/[fileId]/ga-pairs/route.js:14](). |

### Fallback Mechanism

If the LLM returns invalid JSON or an incorrect number of pairs, `parseGaResponse` attempts to extract JSON using `extractJsonFromLLMOutput` [lib/services/ga/ga-generation.js:97](). If this still fails, it returns a hardcoded set of 5 standard pairs (Academic Research, Educational Guide, Professional Manual, Popular Science, etc.) [lib/services/ga/ga-generation.js:188-230]().

**Sources:** [lib/services/ga/ga-generation.js:14-57](), [lib/services/ga/ga-generation.js:188-230]()

---

# Page: PDF Processing Strategies

# PDF Processing Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/dataset-conversations/export/route.js](app/api/projects/[projectId]/dataset-conversations/export/route.js)
- [app/api/projects/[projectId]/tasks/list/route.js](app/api/projects/[projectId]/tasks/list/route.js)
- [components/settings/TaskSettings.js](components/settings/TaskSettings.js)
- [components/text-split/components/PdfProcessingDialog.js](components/text-split/components/PdfProcessingDialog.js)
- [constant/setting.js](constant/setting.js)
- [hooks/useTaskSettings.js](hooks/useTaskSettings.js)
- [lib/file/file-process/pdf/mineru-local.js](lib/file/file-process/pdf/mineru-local.js)
- [lib/file/file-process/pdf/util.js](lib/file/file-process/pdf/util.js)
- [lib/file/file-process/pdf/vision.js](lib/file/file-process/pdf/vision.js)
- [lib/file/text-splitter.js](lib/file/text-splitter.js)
- [lib/services/tasks/file-processing.js](lib/services/tasks/file-processing.js)
- [lib/util/domain-tree.js](lib/util/domain-tree.js)
- [next.config.js](next.config.js)

</details>



## Purpose and Scope

This document covers the PDF processing strategies available in Easy Dataset for converting PDF documents into text format suitable for dataset creation. The system provides multiple approaches to handle different types of PDFs, from text-based documents to image-heavy or complex layout PDFs requiring vision model processing or specialized OCR tools like MinerU.

For general file processing and text splitting, see [File Upload & Text Processing](#4.1). For task management and background processing details, see [Background Task System](#10.5).

## Processing Strategy Overview

Easy Dataset provides five distinct PDF processing strategies, selectable through the `PdfProcessingDialog` component when uploading PDF files:

| Strategy | Translation Key | Configuration Required | Use Case |
|----------|----------------|----------------------|----------|
| **Default** | `textSplit.basicPdfParsing` | None | Simple text-based PDFs with clear structure |
| **MinerU API** | `textSplit.mineruApiDesc` | `taskSettings.minerUToken` | Complex PDFs with formulas, charts (cloud service) |
| **MinerU Local** | `textSplit.mineruLocalDesc` | `taskSettings.minerULocalUrl` | Complex PDFs with formulas, charts (local deployment) |
| **MinerU Web** | `textSplit.mineruWebPlatform` | None (external website) | Manual processing via mineru.net platform |
| **Vision Model** | `textSplit.customVisionModel` | Vision model in `modelConfigList` | Image-heavy or scanned PDFs requiring OCR |

### Strategy Selection Flow

The selection process is triggered when PDF files are detected during the upload phase. The `PdfProcessingDialog` component manages the UI for selecting the strategy and specific models.

**PDF Processing UI to Code Entity Space**

```mermaid
graph TB
    Upload["File Upload Action"] --> CheckPDF["checkHasPdfFiles()"]
    
    CheckPDF --> Dialog["PdfProcessingDialog<br/>components/text-split/components/"]
    
    Dialog --> OptionCard1["OptionCard: Default<br/>value='default'"]
    Dialog --> OptionCard2["OptionCard: MinerU API<br/>value='mineru'"]
    Dialog --> OptionCard3["OptionCard: MinerU Local<br/>value='mineru-local'"]
    Dialog --> OptionCard4["OptionCard: MinerU Web<br/>value='mineru-web'"]
    Dialog --> OptionCard5["OptionCard: Vision Model<br/>value='vision'"]
    
    OptionCard1 --> SetStrategy["onRadioChange(value)"]
    OptionCard2 --> SetStrategy
    OptionCard3 --> SetStrategy
    OptionCard5 --> SelectModel["setSelectedViosnModel(id)"]
    
    SelectModel --> SetStrategy
    SetStrategy --> TaskCreation["processFileProcessingTask<br/>lib/services/tasks/file-processing.js"]
    
    TaskCreation --> PdfRouter["processPdf(strategy)<br/>lib/file/file-process/pdf/index.js"]
```

**Sources:** [components/text-split/components/PdfProcessingDialog.js:91-188](), [lib/services/tasks/file-processing.js:32-33](), [lib/services/tasks/file-processing.js:76-81]()

### Strategy Configuration Validation

The `PdfProcessingDialog` component validates configuration availability before enabling each strategy based on the current project's `taskSettings`.

```javascript
// MinerU API validation
const isMinerUEnabled = taskSettings && taskSettings.minerUToken ? true : false;

// MinerU Local validation  
const isMinerULocalEnabled = taskSettings && taskSettings.minerULocalUrl ? true : false;

// Vision Model validation
const isVisionEnabled = visionModels.length > 0 ? true : false;
```

**Sources:** [components/text-split/components/PdfProcessingDialog.js:104-109]()

## Strategy Implementation Details

### MinerU Local Strategy

The `minerULocalProcessing` function handles communication with a self-hosted MinerU instance. It reads the `minerULocalUrl` from the project's task configuration and sends the PDF file via a POST request to the `/file_parse` endpoint.

**MinerU Local Data Flow**

```mermaid
sequenceDiagram
    participant P as processFileProcessingTask
    participant M as minerULocalProcessing
    participant S as fs.createReadStream
    participant C as MinerU Local Server
    
    P->>M: minerULocalProcessing(projectId, fileName)
    M->>M: Read task-config.json for minerULocalUrl
    M->>S: Open PDF File
    M->>C: POST /file_parse (Multipart Form Data)
    C-->>M: JSON Response (md_content)
    M->>M: fs.writeFileSync(.md file)
    M-->>P: { success: true }
```

**Sources:** [lib/file/file-process/pdf/mineru-local.js:9-64](), [lib/file/file-process/pdf/mineru-local.js:69-108]()

### Vision Model Strategy

The `visionProcessing` function utilizes multi-modal LLMs to perform OCR and layout analysis. It supports concurrency limits and progress reporting via callbacks.

**Implementation logic:**
1. Validates the selected model is of type `vision` and has an `apiKey`. [lib/file/file-process/pdf/vision.js:31-41]()
2. Selects prompts (e.g., `convertPrompt`, `reTitlePrompt`) based on the project's language setting. [lib/file/file-process/pdf/vision.js:43-44]()
3. Configures the `parsePdf` utility from `pdf2md-js` with model parameters and `visionConcurrencyLimit` from `taskConfig`. [lib/file/file-process/pdf/vision.js:47-68]()
4. Updates the background task progress during processing using the `onProgress` callback. [lib/file/file-process/pdf/vision.js:58-67]()

**Sources:** [lib/file/file-process/pdf/vision.js:9-81]()

## Task Configuration and Settings

### Task Settings Storage

PDF processing configuration is stored in the project's task settings, managed by the `TaskSettings` component. Default values are defined in `constant/setting.js`.

```javascript
export const DEFAULT_SETTINGS = {
  // ... other settings
  concurrencyLimit: 5,
  visionConcurrencyLimit: 5,
  // PDF-specific settings
  multiTurnRounds: 3,
};
```

**Sources:** [constant/setting.js:1-24](), [hooks/useTaskSettings.js:7-9]()

### TaskSettings UI

The `TaskSettings` component provides fields for configuring PDF conversion tools:
- **MinerU Token**: Required for the MinerU API strategy.
- **MinerU Local URL**: Required for the local deployment strategy. [lib/file/file-process/pdf/mineru-local.js:33-40]()
- **Vision Concurrency**: Controls how many pages are processed in parallel by vision models via `visionConcurrencyLimit`. [lib/file/file-process/pdf/vision.js:55]()

**Sources:** [components/settings/TaskSettings.js:338-415](), [lib/file/file-process/pdf/mineru-local.js:33-40]()

## Integration with Text Splitting

Once a PDF is converted to Markdown by any strategy, the system invokes `splitProjectFile` to generate chunks for the dataset.

### Text Splitter Logic

The `splitFileByType` function routes the converted text through various LangChain splitters or custom logic based on `taskConfig.splitType`.

| Split Type | Implementation Class | File Reference |
|------------|----------------------|----------------|
| `text` | `CharacterTextSplitter` | [lib/file/text-splitter.js:45]() |
| `token` | `TokenTextSplitter` | [lib/file/text-splitter.js:65]() |
| `code` | `RecursiveCharacterTextSplitter` | [lib/file/text-splitter.js:84]() |
| `recursive`| `RecursiveCharacterTextSplitter` | [lib/file/text-splitter.js:108]() |
| `custom` | `fileContent.split(customSeparator)` | [lib/file/text-splitter.js:130]() |
| `markdown` | `markdownSplitter.splitMarkdown` | [lib/file/text-splitter.js:148]() |

**Sources:** [lib/file/text-splitter.js:43-161]()

### Post-Processing: Domain Tree and TOC

After splitting, the system performs two final steps:
1. **TOC Extraction**: Extracts the table of contents from the processed Markdown using `markdownSplitter.extractTableOfContents`. [lib/file/text-splitter.js:195-202]()
2. **Domain Tree Handling**: Invokes `handleDomainTree` in `processFileProcessingTask` to rebuild or revise the project's taxonomy based on the new content. [lib/services/tasks/file-processing.js:118-126]()

**Sources:** [lib/file/text-splitter.js:195-202](), [lib/services/tasks/file-processing.js:118-126](), [lib/util/domain-tree.js:26-101]()

---

# Page: Domain Tree Generation

# Domain Tree Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/dataset-conversations/export/route.js](app/api/projects/[projectId]/dataset-conversations/export/route.js)
- [app/api/projects/[projectId]/distill/questions/route.js](app/api/projects/[projectId]/distill/questions/route.js)
- [app/api/projects/[projectId]/distill/tags/route.js](app/api/projects/[projectId]/distill/tags/route.js)
- [app/api/projects/[projectId]/tags/route.js](app/api/projects/[projectId]/tags/route.js)
- [app/projects/[projectId]/distill/autoDistillService.js](app/projects/[projectId]/distill/autoDistillService.js)
- [app/projects/[projectId]/distill/page.js](app/projects/[projectId]/distill/page.js)
- [components/distill/AutoDistillProgress.js](components/distill/AutoDistillProgress.js)
- [components/distill/DistillTreeView.js](components/distill/DistillTreeView.js)
- [components/distill/QuestionGenerationDialog.js](components/distill/QuestionGenerationDialog.js)
- [components/distill/QuestionListItem.js](components/distill/QuestionListItem.js)
- [components/distill/TagGenerationDialog.js](components/distill/TagGenerationDialog.js)
- [components/distill/TagTreeItem.js](components/distill/TagTreeItem.js)
- [components/settings/TaskSettings.js](components/settings/TaskSettings.js)
- [components/text-split/components/PdfProcessingDialog.js](components/text-split/components/PdfProcessingDialog.js)
- [constant/setting.js](constant/setting.js)
- [hooks/useTaskSettings.js](hooks/useTaskSettings.js)
- [lib/db/tags.js](lib/db/tags.js)
- [lib/file/text-splitter.js](lib/file/text-splitter.js)
- [lib/llm/prompts/distillQuestions.js](lib/llm/prompts/distillQuestions.js)
- [lib/llm/prompts/distillTags.js](lib/llm/prompts/distillTags.js)
- [lib/llm/prompts/enhancedAnswer.js](lib/llm/prompts/enhancedAnswer.js)
- [lib/llm/prompts/ga-generation.js](lib/llm/prompts/ga-generation.js)
- [lib/llm/prompts/labelRevise.js](lib/llm/prompts/labelRevise.js)
- [lib/llm/prompts/multiTurnConversation.js](lib/llm/prompts/multiTurnConversation.js)
- [lib/util/domain-tree.js](lib/util/domain-tree.js)

</details>



## Purpose and Overview

Domain Tree Generation is an AI-powered feature that automatically creates a hierarchical taxonomy of domain tags based on content structure and Table of Contents (TOC) extraction. This taxonomy organizes project knowledge into a tree structure, enabling targeted question generation and systematic dataset organization.

The system supports two primary generation workflows:
1.  **Document-Driven Generation**: Triggered during file upload or processing, creating tags based on document TOCs extracted during the text splitting process [lib/file/text-splitter.js:195-208]().
2.  **Autonomous Distillation**: An AI-native workflow that builds a domain tree from a single topic or project name, independent of specific document structures, by recursively expanding sub-topics [app/projects/[projectId]/distill/autoDistillService.js:23-73]().

---

## System Architecture

### Core Components and Code Entities

The domain tree system bridges document processing with AI-driven taxonomy creation.

Title: Domain Tree System Architecture
```mermaid
graph TB
    subgraph "UI Layer"
        DistillPage["DistillPage<br/>app/projects/.../distill/page.js"]
        AutoDistillDialog["AutoDistillDialog<br/>components/distill/AutoDistillDialog.js"]
        TaskSettings["TaskSettings<br/>components/settings/TaskSettings.js"]
    end
    
    subgraph "Service & Logic Layer"
        AutoDistillService["AutoDistillService<br/>app/projects/.../autoDistillService.js"]
        TextSplitter["splitProjectFile()<br/>lib/file/text-splitter.js"]
        MarkdownSplitter["extractTableOfContents()<br/>lib/file/split-markdown/index.js"]
    end
    
    subgraph "AI Space (LLM Client)"
        DistillTagsPrompt["DISTILL_TAGS_PROMPT<br/>lib/llm/prompts/distillTags.js"]
        LLM["LLMClient Integration"]
    end
    
    subgraph "Data Layer"
        TagsDB["createTag() / batchSaveTags()<br/>lib/db/tags.js"]
        PrismaClient["db.tags<br/>lib/db/index.js"]
    end
    
    DistillPage --> AutoDistillService
    AutoDistillDialog --> AutoDistillService
    TaskSettings --> TextSplitter
    
    TextSplitter --> MarkdownSplitter
    AutoDistillService --> LLM
    
    LLM --> DistillTagsPrompt
    AutoDistillService --> TagsDB
    TagsDB --> PrismaClient
```
Sources: [app/projects/[projectId]/distill/page.js:11-17](), [app/projects/[projectId]/distill/autoDistillService.js:8-22](), [lib/file/text-splitter.js:170-214](), [lib/db/tags.js:147-161]()

---

## Document-Driven Generation Strategies

When files are processed, the system extracts the Table of Contents (TOC) to build a structure [lib/file/text-splitter.js:195-202](). The extraction logic is handled by `markdownSplitter.extractTableOfContents` [lib/file/text-splitter.js:195]().

### 1. TOC Extraction and Persistence
During `splitProjectFile`, the system:
1.  Reads the file content [lib/file/text-splitter.js:188]().
2.  Extracts TOC JSON [lib/file/text-splitter.js:195]().
3.  Saves the TOC JSON to a project-specific `toc` directory [lib/file/text-splitter.js:199-202]().

### 2. PDF Processing Integration
For PDF files, the system supports multiple processing strategies (Default, MinerU API, MinerU Local, Vision Models) to convert documents into clean Markdown before TOC extraction [components/text-split/components/PdfProcessingDialog.js:142-184]().

---

## Autonomous Domain Distillation

The `AutoDistillService` class provides a comprehensive workflow for building a taxonomy tree, generating questions, and creating datasets automatically [app/projects/[projectId]/distill/autoDistillService.js:8-142]().

### Distillation Workflow
The service recursively calls the LLM to "expand" nodes into sub-nodes across multiple levels.

Title: Autonomous Distillation Sequence
```mermaid
sequenceDiagram
    participant UI as AutoDistillProgress
    participant Svc as AutoDistillService
    participant LLM as LLMClient
    participant DB as TagsDB (lib/db/tags.js)
    
    UI->>Svc: executeDistillTask(topic, levels, tagsPerLevel)
    Svc->>Svc: fetchProjectName() (api/projects/[id])
    loop For each level (1 to N)
        Svc->>Svc: batchBuildTagTree()
        Svc->>LLM: distillTagsPrompt(parentTag, count)
        LLM-->>Svc: JSON ["1.1 Tag A", "1.2 Tag B"]
        Svc->>DB: createTag(projectId, label, parentId)
        Svc->>UI: onProgress(stage: level_n)
    end
    Svc->>Svc: generateQuestionsForTags()
    Svc-->>UI: stage: completed
```
Sources: [app/projects/[projectId]/distill/autoDistillService.js:23-142](), [app/projects/[projectId]/distill/autoDistillService.js:215-255](), [components/distill/AutoDistillProgress.js:37-61]()

**Key Logic**:
*   **Batching**: The service uses `batchBuildTagTree` to process nodes at the same level, maintaining parent-child relationships via a `childrenMap` [app/projects/[projectId]/distill/autoDistillService.js:233-243]().
*   **Progress Tracking**: Progress is reported to the UI via `onProgress` callbacks, updating counts for `tagsBuilt`, `questionsBuilt`, and `datasetsBuilt` [app/projects/[projectId]/distill/page.js:149-180]().

---

## AI Prompt Engineering

The system uses specific prompts to ensure the domain tree is logical and professional.

### Tag Generation Prompt (`DISTILL_TAGS_PROMPT`)
The prompt instructs the AI to act as a "Knowledge Tag Distillation Expert" [lib/llm/prompts/distillTags.js:3-7]().

**Constraints enforced by the prompt**:
*   **Naming**: 2-6 characters, nouns or noun phrases only [lib/llm/prompts/distillTags.js:30-31]().
*   **Numbering Rules**:
    *   If parent has a number (e.g., "1. Auto"), children use "1.1", "1.2" [lib/llm/prompts/distillTags.js:35]().
    *   If parent has no number, children use "1", "2" [lib/llm/prompts/distillTags.js:36]().
*   **Avoidance**: The prompt includes `existingTagsText` to prevent the generation of duplicate or highly similar tags [lib/llm/prompts/distillTags.js:41-42]().

### Language Support
Prompts are localized for Chinese, English (`DISTILL_TAGS_PROMPT_EN`), and Turkish (`DISTILL_TAGS_PROMPT_TR`) [lib/llm/prompts/distillTags.js:49-139]().

---

## Data Flow and Persistence

Tags are stored in a hierarchical structure in the SQLite database via Prisma.

### Database Operations (`lib/db/tags.js`)
*   **`getTagsTreeWithQuestionCount`**: Retrieves the full tree and uses `db.questions.groupBy` to count questions associated with each tag label [lib/db/tags.js:18-54]().
*   **`compareLabels`**: A custom sorting function that implements "number-aware" sorting, ensuring "1.2" appears before "1.10" by parsing leading decimals [lib/db/tags.js:69-102]().
*   **`deleteTag`**: Implements a cascade delete logic. It recursively finds all `allChildTags`, then deletes associated datasets, questions, and finally the tag records themselves from the leaf nodes up [lib/db/tags.js:177-220]().

### Tree Visualization
The `DistillTreeView` component renders the hierarchy [components/distill/DistillTreeView.js:124-143]().

| Feature | Implementation Entity |
| :--- | :--- |
| **Recursive Tree Sort** | `sortTagTree` [lib/db/tags.js:105-111]() |
| **Question Count Map** | `labelCountMap` (O(1) lookup for UI) [components/distill/DistillTreeView.js:146-154]() |
| **Tag CRUD** | `createTag`, `updateTag`, `deleteTag` [lib/db/tags.js:147-177]() |

Sources: [lib/db/tags.js:18-220](), [components/distill/DistillTreeView.js:124-154]()

---

# Page: Background Task System

# Background Task System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/model-config/route.js](app/api/projects/[projectId]/model-config/route.js)
- [app/api/projects/[projectId]/tasks/route.js](app/api/projects/[projectId]/tasks/route.js)
- [app/monitoring/components/UsageTable.js](app/monitoring/components/UsageTable.js)
- [app/projects/[projectId]/tasks/page.js](app/projects/[projectId]/tasks/page.js)
- [components/Navbar/ActionButtons.js](components/Navbar/ActionButtons.js)
- [components/Navbar/DesktopMenus.js](components/Navbar/DesktopMenus.js)
- [components/Navbar/MobileDrawer.js](components/Navbar/MobileDrawer.js)
- [components/Navbar/NavigationTabs.js](components/Navbar/NavigationTabs.js)
- [components/Navbar/index.js](components/Navbar/index.js)
- [components/TaskIcon.js](components/TaskIcon.js)
- [components/settings/ModelSettings.js](components/settings/ModelSettings.js)
- [components/tasks/TaskFilters.js](components/tasks/TaskFilters.js)
- [components/tasks/TasksTable.js](components/tasks/TasksTable.js)
- [lib/services/tasks/answer-generation.js](lib/services/tasks/answer-generation.js)
- [lib/services/tasks/data-cleaning.js](lib/services/tasks/data-cleaning.js)
- [lib/services/tasks/data-distillation.js](lib/services/tasks/data-distillation.js)
- [lib/services/tasks/dataset-evaluation.js](lib/services/tasks/dataset-evaluation.js)
- [lib/services/tasks/eval-generation.js](lib/services/tasks/eval-generation.js)
- [lib/services/tasks/image-dataset-generation.js](lib/services/tasks/image-dataset-generation.js)
- [lib/services/tasks/image-question-generation.js](lib/services/tasks/image-question-generation.js)
- [lib/services/tasks/index.js](lib/services/tasks/index.js)
- [lib/services/tasks/multi-turn-generation.js](lib/services/tasks/multi-turn-generation.js)
- [lib/services/tasks/question-generation.js](lib/services/tasks/question-generation.js)
- [lib/services/tasks/recovery.js](lib/services/tasks/recovery.js)

</details>



## Purpose and Scope

The Background Task System provides asynchronous, long-running task processing capabilities for computationally intensive operations in Easy Dataset. This system enables users to trigger operations—such as bulk question generation, answer optimization, or dataset evaluation—that run in the background without blocking the UI, with progress tracking, recovery mechanisms, and concurrency control.

This page covers task types, the lifecycle of a task, server-side processing, and recovery mechanisms.

---

## System Architecture

The Background Task System consists of three main layers: task submission (API), task management (Database), and the processing engine (Service Layer).

### Background Task Data Flow

```mermaid
graph TB
    subgraph "Client Layer"
        UI["TasksPage / components/tasks/TasksTable.js"]
        Icon["TaskIcon / components/TaskIcon.js"]
    end
    
    subgraph "API Layer (Next.js Routes)"
        TaskAPI["POST /api/projects/{projectId}/tasks<br/>app/api/projects/[projectId]/tasks/route.js"]
        ListAPI["GET /api/projects/{projectId}/tasks/list<br/>app/api/projects/[projectId]/tasks/list/route.js"]
    end
    
    subgraph "Service Layer (Processing Engine)"
        TaskIndex["processTask<br/>lib/services/tasks/index.js"]
        Recovery["recoverPendingTasks<br/>lib/services/tasks/recovery.js"]
        ParallelProcessor["processInParallel<br/>lib/util/async.js"]
    end
    
    subgraph "Storage Layer"
        DB[("SQLite<br/>Prisma Task Table")]
    end
    
    UI --> TaskAPI
    Icon --> ListAPI
    TaskAPI --> DB
    TaskAPI --> TaskIndex
    TaskIndex --> ParallelProcessor
    ParallelProcessor --> DB
    Recovery --> DB
    Recovery --> TaskIndex
    TaskIndex --> Icon
```

Sources: [lib/services/tasks/index.js:21-89](), [app/api/projects/[projectId]/tasks/route.js:109-164](), [lib/services/tasks/recovery.js:18-85](), [components/TaskIcon.js:28-57]()

---

## Task Lifecycle and Status

Tasks are managed using a status-based state machine persisted in the database.

### Task Status Codes
The system uses the following status codes defined in `TASK.STATUS` (imported from constants):
- **0 (PROCESSING)**: The task is currently being handled by a processor [app/api/projects/[projectId]/tasks/route.js:133]().
- **1 (COMPLETED)**: The task finished successfully [lib/services/tasks/index.js:41]().
- **2 (FAILED)**: The task encountered an error that prevented completion [lib/services/tasks/index.js:83]().
- **3 (INTERRUPTED/ABORTED)**: The task was stopped manually by the user or by system restart [app/projects/[projectId]/tasks/page.js:100](), [lib/services/tasks/answer-generation.js:80]().

### State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> PROCESSING: "POST /api/projects/{projectId}/tasks"
    PROCESSING --> COMPLETED: "processTask finishes successfully"
    PROCESSING --> FAILED: "Exception caught / updateTask(FAILED)"
    PROCESSING --> INTERRUPTED: "Manual patch status=3 / System restart"
    FAILED --> [*]
    COMPLETED --> [*]
    INTERRUPTED --> PROCESSING: "recoverPendingTasks (on app startup)"
```

Sources: [lib/services/tasks/index.js:40-88](), [lib/services/tasks/recovery.js:48-72](), [app/projects/[projectId]/tasks/page.js:95-114]()

---

## Task Types and Processors

The system uses a centralized dispatcher in `processTask` to route tasks to specific service handlers based on the `taskType` [lib/services/tasks/index.js:47-84]().

### Supported Task Types

| Task Type | Handler Function | Purpose |
|-----------|------------------|---------|
| `question-generation` | `processQuestionGenerationTask` | Bulk generates questions from text chunks [lib/services/tasks/question-generation.js:24]() |
| `file-processing` | `processFileProcessingTask` | Handles file upload and initial text splitting [lib/services/tasks/index.js:52]() |
| `answer-generation` | `processAnswerGenerationTask` | Generates AI answers for existing questions [lib/services/tasks/answer-generation.js:20]() |
| `data-cleaning` | `processDataCleaningTask` | Cleans and normalizes text content [lib/services/tasks/data-cleaning.js:11]() |
| `dataset-evaluation` | `processDatasetEvaluationTask` | Scores dataset quality using LLM judges [lib/services/tasks/dataset-evaluation.js:12]() |
| `multi-turn-generation`| `processMultiTurnGenerationTask`| Creates multi-turn dialogues from single questions [lib/services/tasks/index.js:64]() |
| `image-question-generation` | `processImageQuestionGenerationTask`| Generates questions based on uploaded images [lib/services/tasks/index.js:70]() |
| `eval-generation` | `processEvalGenerationTask` | Automatically generates evaluation datasets [lib/services/tasks/index.js:76]() |

Sources: [lib/services/tasks/index.js:47-81](), [lib/services/tasks/question-generation.js:24-150](), [lib/services/tasks/answer-generation.js:20-155]()

---

## Concurrency and Parallel Processing

To optimize performance while respecting LLM rate limits, the system utilizes a `processInParallel` utility.

### Concurrency Management
1. **Configurable Limits**: Limits are fetched per project from `task-config.json` via `getTaskConfig` [lib/services/tasks/question-generation.js:35-36]().
2. **Worker Pool**: The `processInParallel` function limits the number of active promises [lib/services/tasks/answer-generation.js:124]().
3. **Default Concurrency**:
   - Question Generation: 2 [lib/services/tasks/question-generation.js:36]()
   - Answer Generation: 3 [lib/services/tasks/answer-generation.js:58]()
   - Dataset Evaluation: Defaults vary by specific processor implementation.

### Implementation Example (Question Generation)
```javascript
// From lib/services/tasks/question-generation.js:122
await processInParallel(chunksToProcess, processChunk, concurrencyLimit);
```

Sources: [lib/services/tasks/question-generation.js:35-122](), [lib/services/tasks/answer-generation.js:57-125]()

---

## Progress Tracking and Updates

The `updateTask` function is the primary mechanism for reporting progress to the UI. It updates the `completedCount`, `totalCount`, `detail`, and `note` fields in the database [lib/services/tasks/index.js:97-115]().

### Progress Update Flow
1. **Initialization**: The processor counts items and sets `totalCount` [lib/services/tasks/answer-generation.js:61-66]().
2. **Incremental Updates**: After each item (chunk/question) is processed, `updateTask` is called [lib/services/tasks/question-generation.js:102-105]().
3. **Detail Strings**: The `detail` field often contains formatted text showing "Succeeded: X, Failed: Y" for the UI to parse and display [lib/services/tasks/question-generation.js:135]().
4. **UI Polling**: The `TaskIcon` component polls the list API every 10 seconds to update the global progress indicator [components/TaskIcon.js:64-66]().

Sources: [lib/services/tasks/index.js:97-115](), [lib/services/tasks/question-generation.js:102-116](), [lib/services/tasks/answer-generation.js:97-102](), [components/TaskIcon.js:64-71]()

---

## Recovery Mechanism

The system includes a recovery service that runs when the application starts to handle tasks that were interrupted (e.g., due to a server crash or restart).

### Recovery Logic
- **Initialization Check**: Uses `process.env.INITED` to ensure recovery only runs once during the app lifecycle [lib/services/tasks/recovery.js:20-24]().
- **Pending Task Search**: Finds all tasks with `status: 0` (Processing) [lib/services/tasks/recovery.js:30-34]().
- **Re-dispatching**: Restarts `question-generation`, `answer-generation`, and other critical tasks by calling `processTask` asynchronously [lib/services/tasks/recovery.js:49-60]().
- **Cleanup**: Marks unknown task types as failed during recovery to prevent stale "Processing" states in the UI [lib/services/tasks/recovery.js:63-71]().

Sources: [lib/services/tasks/recovery.js:18-85]()

---

## Model Configuration Integration

Tasks require specific LLM configurations (endpoint, API key, model ID). These are passed during task creation and stored as a JSON string in the `modelInfo` field [app/api/projects/[projectId]/tasks/route.js:134]().

### Model Normalization
Before a task is created, the system normalizes the model endpoint to ensure it doesn't contain redundant paths like `/chat/completions` [app/api/projects/[projectId]/tasks/route.js:9-18]().

```javascript
// From app/api/projects/[projectId]/tasks/route.js:134
modelInfo: JSON.stringify(normalizeTaskModelInfo(modelInfo)),
```

The processor then parses this configuration to initialize the LLM client for that specific task run [lib/services/tasks/question-generation.js:28-33]().

Sources: [app/api/projects/[projectId]/tasks/route.js:9-36](), [app/api/projects/[projectId]/tasks/route.js:134](), [lib/services/tasks/question-generation.js:28-33]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/blind-test-tasks/[taskId]/route.js](app/api/projects/[projectId]/blind-test-tasks/[taskId]/route.js)
- [app/api/projects/[projectId]/blind-test-tasks/[taskId]/vote/route.js](app/api/projects/[projectId]/blind-test-tasks/[taskId]/vote/route.js)
- [app/api/projects/[projectId]/blind-test-tasks/route.js](app/api/projects/[projectId]/blind-test-tasks/route.js)
- [app/api/projects/[projectId]/chunks/[chunkId]/eval-questions/route.js](app/api/projects/[projectId]/chunks/[chunkId]/eval-questions/route.js)
- [app/api/projects/[projectId]/eval-datasets/count/route.js](app/api/projects/[projectId]/eval-datasets/count/route.js)
- [app/api/projects/[projectId]/eval-datasets/import/route.js](app/api/projects/[projectId]/eval-datasets/import/route.js)
- [app/api/projects/[projectId]/eval-datasets/sample/route.js](app/api/projects/[projectId]/eval-datasets/sample/route.js)
- [app/projects/[projectId]/blind-test-tasks/components/BlindTestHeader.js](app/projects/[projectId]/blind-test-tasks/components/BlindTestHeader.js)
- [app/projects/[projectId]/blind-test-tasks/components/BlindTestTaskCard.js](app/projects/[projectId]/blind-test-tasks/components/BlindTestTaskCard.js)
- [app/projects/[projectId]/blind-test-tasks/components/CreateBlindTestDialog.js](app/projects/[projectId]/blind-test-tasks/components/CreateBlindTestDialog.js)
- [app/projects/[projectId]/blind-test-tasks/components/ResultSummary.js](app/projects/[projectId]/blind-test-tasks/components/ResultSummary.js)
- [app/projects/[projectId]/blind-test-tasks/hooks/useBlindTestTasks.js](app/projects/[projectId]/blind-test-tasks/hooks/useBlindTestTasks.js)
- [app/projects/[projectId]/blind-test-tasks/page.js](app/projects/[projectId]/blind-test-tasks/page.js)
- [app/projects/[projectId]/eval-datasets/components/EvalDatasetCard.js](app/projects/[projectId]/eval-datasets/components/EvalDatasetCard.js)
- [app/projects/[projectId]/eval-datasets/components/EvalToolbar.js](app/projects/[projectId]/eval-datasets/components/EvalToolbar.js)
- [app/projects/[projectId]/eval-datasets/hooks/useEvalDatasets.js](app/projects/[projectId]/eval-datasets/hooks/useEvalDatasets.js)
- [app/projects/[projectId]/eval-datasets/page.js](app/projects/[projectId]/eval-datasets/page.js)
- [app/projects/[projectId]/eval-tasks/components/CreateEvalTaskDialog.js](app/projects/[projectId]/eval-tasks/components/CreateEvalTaskDialog.js)
- [app/projects/[projectId]/eval-tasks/components/ScoreAnchorsForm.js](app/projects/[projectId]/eval-tasks/components/ScoreAnchorsForm.js)
- [app/projects/[projectId]/eval-tasks/hooks/useEvalTaskForm.js](app/projects/[projectId]/eval-tasks/hooks/useEvalTaskForm.js)
- [app/projects/[projectId]/text-split/useEvalGeneration.js](app/projects/[projectId]/text-split/useEvalGeneration.js)
- [lib/db/evalDatasets.js](lib/db/evalDatasets.js)
- [lib/llm/prompts/evalQuestion.js](lib/llm/prompts/evalQuestion.js)
- [lib/llm/prompts/llmJudge.js](lib/llm/prompts/llmJudge.js)
- [lib/llm/prompts/modelEvaluation.js](lib/llm/prompts/modelEvaluation.js)
- [lib/services/eval/index.js](lib/services/eval/index.js)
- [lib/services/evaluation/index.js](lib/services/evaluation/index.js)
- [styles/blindTest.js](styles/blindTest.js)

</details>



The Evaluation System provides a comprehensive framework for assessing Large Language Model (LLM) performance. It supports automated question generation, objective/subjective scoring via "LLM Judges," and human-in-the-loop "Blind Tests" (Arena mode) to compare models side-by-side.

## 1. Evaluation Datasets (EvalDatasets)

The foundation of the system is the `EvalDatasets` table, which stores specialized test questions. These are distinct from training datasets and are used exclusively for benchmarking.

### Supported Question Types
The system categorizes questions into five types, each with specific processing logic in `lib/services/evaluation/index.js` [lib/services/evaluation/index.js:109-124]():
*   **Objective**: `true_false`, `single_choice`, `multiple_choice`.
*   **Subjective**: `short_answer`, `open_ended`.

### Generation Pipeline
Questions can be generated automatically from text chunks using `generateEvalQuestionsForChunk` [lib/services/eval/index.js:81-190](). The system calculates the number of questions based on `questionGenerationLength` and user-defined `evalQuestionTypeRatios` [lib/services/eval/index.js:92-102](). Prompts for generation are specialized by type, such as `EVAL_TRUE_FALSE_PROMPT` [lib/llm/prompts/evalQuestion.js:5-65]() and `EVAL_SINGLE_CHOICE_PROMPT` [lib/llm/prompts/evalQuestion.js:193-252]().

**Sources:**
* `lib/db/evalDatasets.js` [lib/db/evalDatasets.js:1-272]()
* `lib/services/eval/index.js` [lib/services/eval/index.js:81-190]()
* `lib/llm/prompts/evalQuestion.js` [lib/llm/prompts/evalQuestion.js:1-252]()

---

## 2. Automated Evaluation Workflow

Automated evaluation involves a "Test Model" (the model being assessed) and an optional "Judge Model" (the teacher model scoring subjective answers).

### Technical Implementation
The core logic resides in `evaluateSingleQuestion` [lib/services/evaluation/index.js:28-99]().

1.  **Answer Generation**: The test model receives a prompt tailored to the question type (e.g., `TRUE_FALSE_ANSWER_PROMPT`) [lib/llm/prompts/modelEvaluation.js:12-34]().
2.  **Objective Scoring**: For choice/boolean questions, the system uses regex and string matching (e.g., `evaluateSingleChoice`) [lib/services/evaluation/index.js:229-240]().
3.  **Subjective Scoring (LLM Judge)**: For short answers or open-ended text, a `judgeLLMClient` is invoked [lib/services/evaluation/index.js:261-300]().

### LLM Judge Architecture
The Judge Model uses strict grading rubrics defined in `lib/llm/prompts/llmJudge.js`. It outputs a JSON object containing a `score` (0.0-1.0) and a `reason` [lib/llm/prompts/llmJudge.js:133-140](). For short answers, it uses the `SHORT_ANSWER_JUDGE_PROMPT` which enforces caps if core points are missing [lib/llm/prompts/llmJudge.js:96-146]().

**Entity Relationship: Evaluation Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        Task["db.task (taskType: 'eval')"]
        EvalService["lib/services/evaluation/index.js"]
        LLMClient["lib/llm/core/index.js"]
        JudgePrompt["lib/llm/prompts/llmJudge.js"]
        ModelEvalPrompt["lib/llm/prompts/modelEvaluation.js"]
    end

    subgraph "Natural Language Space"
        Question["EvalDataset Question"]
        TestModel["Test Model Answer"]
        JudgeScore["JSON Score & Reason"]
    end

    Task --> EvalService
    EvalService --> LLMClient
    LLMClient -- "generates" --> TestModel
    EvalService -- "uses" --> JudgePrompt
    EvalService -- "uses" --> ModelEvalPrompt
    JudgePrompt -- "instructs" --> LLMClient
    LLMClient -- "outputs" --> JudgeScore
```

**Sources:**
* `lib/services/evaluation/index.js` [lib/services/evaluation/index.js:1-300]()
* `lib/llm/prompts/llmJudge.js` [lib/llm/prompts/llmJudge.js:1-146]()
* `lib/llm/prompts/modelEvaluation.js` [lib/llm/prompts/modelEvaluation.js:1-263]()

---

## 3. Blind Test (Arena) Workflow

The Blind Test subsystem allows for side-by-side comparison of two models (`modelA` and `modelB`) on the same set of questions to eliminate developer bias.

### Implementation Details
*   **Task Creation**: Handled via `POST` to `/api/projects/[projectId]/blind-test-tasks` [app/api/projects/[projectId]/blind-test-tasks/route.js:116-226](). It restricts questions to `short_answer` and `open_ended` types [app/api/projects/[projectId]/blind-test-tasks/route.js:147-159]().
*   **Anonymization**: During the test, the UI swaps or masks model identities. The `isSwapped` logic in the voting API ensures the correct model receives the vote [app/api/projects/[projectId]/blind-test-tasks/[taskId]/vote/route.js:50-80]().
*   **Voting**: Results are stored in the `EvalResults` table, linking the `taskId` to specific votes and scores [app/api/projects/[projectId]/blind-test-tasks/route.js:52-77]().

### UI and Styling
The blind test interface utilizes a split-pane layout for side-by-side comparison, styled via `blindTestStyles` [styles/blindTest.js:37-90](), featuring an `answersContainer` and a `voteBar` for user interaction [styles/blindTest.js:93-104]().

**Sources:**
* `app/api/projects/[projectId]/blind-test-tasks/route.js` [app/api/projects/[projectId]/blind-test-tasks/route.js:1-226]()
* `app/projects/[projectId]/blind-test-tasks/page.js` [app/projects/[projectId]/blind-test-tasks/page.js:1-180]()
* `styles/blindTest.js` [styles/blindTest.js:1-170]()

---

## 4. Scoring & Result Analysis

### Scoring Anchors
The system utilizes "Score Anchors" to ensure consistency in subjective evaluation. Default anchors are provided for Chinese, English, and Turkish [lib/llm/prompts/llmJudge.js:11-62]().

| Range | Description (Short Answer) |
| :--- | :--- |
| 1.0 | Fully equivalent correct; no contradictions or fabrication. |
| 0.8-0.9 | Mostly correct; only minor omissions/imprecision; no key errors. |
| 0.6-0.7 | Partly correct with clear omissions; core direction correct. |
| 0.0-0.2 | Off-topic / key factual wrong / heavy fabrication / empty. |

### Data Retrieval and Aggregation
The API calculates aggregate scores for tasks by parsing the `judgeResponse` JSON stored in the `EvalResults` table [app/api/projects/[projectId]/blind-test-tasks/route.js:51-62](). Users can also customize these anchors during task creation via `CreateEvalTaskDialog` [app/projects/[projectId]/eval-tasks/components/CreateEvalTaskDialog.js:161-168]().

**Blind Test Result Structure**
```mermaid
classDiagram
    class Task {
        +String id
        +String taskType
        +String modelInfo
        +Int status
    }
    class EvalResults {
        +String id
        +String taskId
        +String modelAnswer
        +String judgeResponse
    }
    class JudgeData {
        +Float modelAScore
        +Float modelBScore
        +String vote
        +Boolean isSwapped
    }
    Task "1" -- "*" EvalResults : contains
    EvalResults ..> JudgeData : parsed from judgeResponse
```

**Sources:**
* `lib/llm/prompts/llmJudge.js` [lib/llm/prompts/llmJudge.js:11-92]()
* `app/api/projects/[projectId]/blind-test-tasks/route.js` [app/api/projects/[projectId]/blind-test-tasks/route.js:50-62]()
* `app/projects/[projectId]/eval-tasks/components/CreateEvalTaskDialog.js` [app/projects/[projectId]/eval-tasks/components/CreateEvalTaskDialog.js:161-180]()
* `app/projects/[projectId]/eval-tasks/hooks/useEvalTaskForm.js` [app/projects/[projectId]/eval-tasks/hooks/useEvalTaskForm.js:140-143]()

---

# Page: Resource Monitoring Dashboard

# Resource Monitoring Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/monitoring/logs/route.js](app/api/monitoring/logs/route.js)
- [app/api/monitoring/stats/route.js](app/api/monitoring/stats/route.js)
- [app/api/monitoring/summary/route.js](app/api/monitoring/summary/route.js)
- [app/monitoring/components/Charts.js](app/monitoring/components/Charts.js)
- [app/monitoring/components/StatsCards.js](app/monitoring/components/StatsCards.js)
- [app/monitoring/hooks/useMonitoringData.js](app/monitoring/hooks/useMonitoringData.js)
- [app/monitoring/page.js](app/monitoring/page.js)
- [components/datasets/DatasetRatingSection.js](components/datasets/DatasetRatingSection.js)
- [lib/llm/usageLogger.js](lib/llm/usageLogger.js)

</details>



The **Resource Monitoring Dashboard** provides a comprehensive view of Large Language Model (LLM) resource utilization across all projects. It tracks token consumption, calculates costs indirectly through usage volume, analyzes response latencies, and maintains detailed execution logs for auditing and debugging purposes.

## Monitoring Architecture

The monitoring system is built on a non-blocking logging utility that captures telemetry from LLM interactions and stores them in a centralized database table.

### Data Flow Diagram
This diagram illustrates how LLM interactions are intercepted and recorded for the dashboard, bridging the natural language request process to the code entities responsible for logging.

"LLM Telemetry Pipeline"
```mermaid
graph TD
    subgraph "ExecutionSpace [lib/llm/usageLogger.js]"
        A["withUsageLogging()"] --> B["llmCall()"]
        A --> C["createLatencyTimer()"]
        B -- "Success" --> D["extractTokenUsage()"]
        B -- "Error" --> E["Capture errorMessage"]
    end

    subgraph "LoggingSpace [lib/llm/usageLogger.js]"
        F["logLlmUsage()"]
        G["setImmediate()"]
        H[("db.llmUsageLogs")]
    end

    D --> F
    E --> F
    C --> F
    F --> G
    G --> H
```
Sources: [lib/llm/usageLogger.js:30-62](), [lib/llm/usageLogger.js:122-150]()

### Usage Logger (`usageLogger.js`)
The `usageLogger.js` utility is the core engine for telemetry collection. It provides high-level wrappers to ensure monitoring does not impact application performance.

*   **`logLlmUsage`**: Asynchronously records call metrics. It uses `setImmediate` to ensure the database write operation occurs outside the critical path of the LLM response [lib/llm/usageLogger.js:30-61]().
*   **`withUsageLogging`**: A higher-order function that wraps LLM calls, automatically measuring latency using `createLatencyTimer` and extracting token counts via `extractTokenUsage` [lib/llm/usageLogger.js:122-150]().
*   **`extractTokenUsage`**: A robust parser that handles multiple response formats, including AI SDK (`response.usage`), OpenAI native (`response.response.body.usage`), and generic structures to retrieve `inputTokens` and `outputTokens` [lib/llm/usageLogger.js:85-111]().

Sources: [lib/llm/usageLogger.js:1-158]()

---

## Backend API Layer

The monitoring dashboard relies on specialized API routes to aggregate and serve telemetry data from the `llmUsageLogs` table.

| Endpoint | Purpose | Key Logic |
| :--- | :--- | :--- |
| `/api/monitoring/summary` | High-level metrics | Aggregates `totalTokens`, `avgLatency`, and `failureRate` for the selected `timeRange` [app/api/monitoring/summary/route.js:54-63](). |
| `/api/monitoring/stats` | Charting & Aggregation | Processes logs into `trendMap` (by hour or day) and `modelStats` arrays for visualization [app/api/monitoring/stats/route.js:84-121](). |
| `/api/monitoring/logs` | Detailed Audit Trail | Provides paginated access to individual logs with support for `searchTerm` matching `model` or `errorMessage` [app/api/monitoring/logs/route.js:43-68](). |

### Filtering Logic
All endpoints support common query parameters to slice the data:
*   **`timeRange`**: Supports `24h`, `7d` (default), and `30d`. The API calculates a `startDate` relative to the current time [app/api/monitoring/logs/route.js:17-25]().
*   **`projectId`**: Filters usage to a specific project context [app/api/monitoring/logs/route.js:33-35]().
*   **`provider` / `status`**: Filters by LLM vendor or call outcome (`SUCCESS` or `FAILED`) [app/api/monitoring/logs/route.js:36-41]().

Sources: [app/api/monitoring/summary/route.js:1-132](), [app/api/monitoring/stats/route.js:1-189](), [app/api/monitoring/logs/route.js:1-107]()

---

## Frontend Components

The dashboard is organized into functional areas: Stats Cards, Visual Charts, and a Detailed Usage Table, coordinated by a custom hook.

### Component Relationship
This diagram maps the UI components to their respective data fetching hooks and API entities.

"Dashboard UI Mapping"
```mermaid
graph BT
    subgraph "UIComponents [app/monitoring/components/]"
        SC["StatsCards.js"]
        CH["Charts.js"]
        UT["UsageTable.js"]
    end

    subgraph "DataManagement [app/monitoring/hooks/]"
        H["useMonitoringData.js"]
    end

    subgraph "BackendAPI [app/api/monitoring/]"
        S_API["summary/route.js"]
        L_API["logs/route.js"]
    end

    SC --> H
    CH --> H
    UT --> H
    H -- "fetchSummary()" --> S_API
    H -- "fetchLogs()" --> L_API
```
Sources: [app/monitoring/page.js:25-28](), [app/monitoring/hooks/useMonitoringData.js:51-79]()

### 1. Stats Cards
The `StatsCards` component displays four primary KPIs using the `StatCard` sub-component [app/monitoring/components/StatsCards.js:11-58]():
*   **Total Tokens**: Displays formatted `totalTokens` with a breakdown of `inputTokens` and `outputTokens` [app/monitoring/components/StatsCards.js:75-85]().
*   **Average Tokens/Call**: Calculated as `totalTokens / totalCalls` [app/monitoring/components/StatsCards.js:88-98]().
*   **Total Calls**: Shows total count, success count (green), and failed count (red) with a `failureRate` percentage [app/monitoring/components/StatsCards.js:102-127]().
*   **Average Latency**: Response time based strictly on successful calls, converted from milliseconds to seconds [app/monitoring/components/StatsCards.js:130-142]().

### 2. Charts
The `Charts` component uses `recharts` for visual analysis:
*   **Token Trend**: An `AreaChart` showing `input` vs. `output` token consumption. It uses linear gradients for the area fills [app/monitoring/components/Charts.js:65-108]().
*   **Model Distribution**: A `PieChart` illustrating which models (e.g., GPT-4, Claude-3) are consuming the most tokens, using a `Cell` loop to apply theme colors [app/monitoring/components/Charts.js:134-163]().

### 3. Data Management (`useMonitoringData`)
The `useMonitoringData` hook centralizes the state for filters, pagination, and data fetching. It uses `axios` to communicate with the monitoring APIs and `toast` for error handling [app/monitoring/hooks/useMonitoringData.js:6-128]().

### 4. Data Export
The dashboard includes a CSV export feature in `MonitoringPage`. It flattens the `logsData.details` into a comma-separated format, including project names, model identifiers, token counts, and failure reasons, then triggers a browser download via a generated Blob URL [app/monitoring/page.js:69-109]().

Sources: [app/monitoring/components/StatsCards.js:1-145](), [app/monitoring/components/Charts.js:1-188](), [app/monitoring/page.js:1-111](), [app/monitoring/hooks/useMonitoringData.js:1-128]()

---

# Page: Model Testing Playground

# Model Testing Playground

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/api/projects/[projectId]/models/[modelId]/route.js](app/api/projects/[projectId]/models/[modelId]/route.js)
- [app/api/projects/[projectId]/playground/chat/route.js](app/api/projects/[projectId]/playground/chat/route.js)
- [app/api/projects/[projectId]/playground/chat/stream/route.js](app/api/projects/[projectId]/playground/chat/stream/route.js)
- [app/projects/[projectId]/playground/page.js](app/projects/[projectId]/playground/page.js)
- [components/playground/ChatArea.js](components/playground/ChatArea.js)
- [components/playground/ChatMessage.js](components/playground/ChatMessage.js)
- [components/playground/MessageInput.js](components/playground/MessageInput.js)
- [components/playground/ModelSelector.js](components/playground/ModelSelector.js)
- [components/playground/PlaygroundHeader.js](components/playground/PlaygroundHeader.js)
- [constant/model.js](constant/model.js)
- [hooks/useModelPlayground.js](hooks/useModelPlayground.js)
- [lib/llm/core/index.js](lib/llm/core/index.js)
- [styles/globals.css](styles/globals.css)
- [styles/playground.js](styles/playground.js)

</details>



The **Model Testing Playground** is a multi-model comparison interface that allows users to test and compare responses from up to three different Large Language Models (LLMs) side-by-side. It supports both standard and streaming outputs, multimodal inputs (images), and visualizes reasoning processes (Chain of Thought).

## Interface Overview

The playground is designed for rapid iteration and evaluation of model performance on specific prompts before committing to large-scale dataset generation.

### Key Components
- **Model Selector**: Allows choosing up to 3 configured models from the project's model list. It filters for models with valid endpoints and credentials `[components/playground/ModelSelector.js:41-81]()`.
- **Chat Area**: A multi-column grid where each column represents an independent conversation with a selected model. It features auto-scrolling to the latest message `[components/playground/ChatArea.js:10-81]()`.
- **Message Input**: A centralized input field that broadcasts messages to all active model columns simultaneously. It supports Shift+Enter for new lines and Enter for sending `[components/playground/MessageInput.js:62-101]()`.
- **Streaming Toggle**: Switch between standard JSON responses and real-time token streaming `[hooks/useModelPlayground.js:14-14]()`.

### System Architecture Diagram

This diagram shows how the UI components interact with the state management and backend APIs.

```mermaid
graph TD
    subgraph "Frontend (React/Jotai)"
        A["ModelPlayground Page [app/projects/[projectId]/playground/page.js]"] --> B["useModelPlayground Hook [hooks/useModelPlayground.js]"]
        B --> C["modelConfigListAtom [lib/store.js]"]
        A --> D["ModelSelector [components/playground/ModelSelector.js]"]
        A --> E["ChatArea [components/playground/ChatArea.js]"]
        A --> F["MessageInput [components/playground/MessageInput.js]"]
    end

    subgraph "Backend API (Next.js Routes)"
        G["POST: /api/projects/[projectId]/playground/chat/route.js"]
        H["POST: /api/projects/[projectId]/playground/chat/stream/route.js"]
    end

    subgraph "Core Logic"
        I["LLMClient [lib/llm/core/index.js]"]
        K["getModelConfigById [lib/db/model-config.js]"]
    end

    B -- "fetch()" --> G
    B -- "fetch()" --> H
    G --> K
    G --> I
    H --> K
    H --> I
    I -- "Provider Call" --> J["LLM Providers (OpenAI, Ollama, etc.)"]
```
**Sources:** `[app/projects/[projectId]/playground/page.js:7-14]()`, `[hooks/useModelPlayground.js:128-210]()`, `[lib/llm/core/index.js:63-93]()`, `[app/api/projects/[projectId]/playground/chat/route.js:3-42]()`.

## Data Flow & State Management

The playground utilizes a custom hook, `useModelPlayground`, to manage complex states including model selections, per-model loading indicators, and independent conversation histories.

### Conversation Handling
Conversations are stored as a map where keys are model IDs and values are arrays of message objects `[hooks/useModelPlayground.js:12-12]()`. When a message is sent:
1. The user input is appended to all active model histories `[hooks/useModelPlayground.js:92-116]()`.
2. Independent requests are dispatched for each model via a `forEach` loop `[hooks/useModelPlayground.js:128-143]()`.
3. As responses arrive (or stream), the specific model's entry in the `conversations` state is updated `[hooks/useModelPlayground.js:170-185]()`.

### Streaming Implementation
Streaming uses the `ReadableStream` API. The frontend hook `useModelPlayground` decodes the stream and performs real-time parsing for special tags like ` tags
        Hook->>UI: Update conversations[modelId] with .thinking and .content
    end
```
**Sources:** `[hooks/useModelPlayground.js:167-235]()`, `[app/api/projects/[projectId]/playground/chat/stream/route.js:71-75]()`.

## Technical Details

### Multi-Model Support
The playground enforces a limit of 3 models to maintain UI readability `[components/playground/ModelSelector.js:46-46]()`. The layout dynamically adjusts the column width based on the number of selected models using a Material UI `Grid` with `xs={12}` and `md={12 / selectedModels.length}` `[components/playground/ChatArea.js:49-51]()`.

### Multimodal Input (Vision)
If a selected model is identified as a vision model (`type === 'vision'`), the `MessageInput` component enables an image upload button `[components/playground/MessageInput.js:31-34]()`. 
- Images are converted to Base64 using `FileReader` `[hooks/useModelPlayground.js:57-65]()`.
- The payload is structured as a multimodal message array containing `type: 'text'` and `type: 'image_url'` objects `[hooks/useModelPlayground.js:100-108]()`.
- The `LLMClient` and backend routes normalize these payloads to ensure compatibility with vision-capable providers `[app/api/projects/[projectId]/playground/chat/route.js:57-77]()`.

### Model Configuration Resolution
Before calling the LLM, the backend API routes call `resolveLatestModelConfig`. This ensures that even if the playground was opened with cached settings, it fetches the most recent API keys, endpoints, and parameters (like `temperature` or `maxTokens`) from the database `[app/api/projects/[projectId]/playground/chat/route.js:5-28]()`.

### Key Functions and Classes

| Entity | Location | Role |
| :--- | :--- | :--- |
| `LLMClient` | `[lib/llm/core/index.js:63]()` | Unified interface for different providers (OpenAI, Ollama, ZhiPu, etc.) |
| `useModelPlayground` | `[hooks/useModelPlayground.js:7]()` | State orchestrator for multi-model chat, image handling, and streaming |
| `resolveLatestModelConfig` | `[app/api/projects/[projectId]/playground/chat/route.js:5]()` | Synchronizes UI model state with DB configuration using `getModelConfigById` |
| `ChatMessage` | `[components/playground/ChatMessage.js:17]()` | Renders Markdown, images, and collapsible reasoning (`<think>`) blocks |
| `MODEL_PROVIDERS` | `[constant/model.js:1]()` | Static definition of supported providers and their default endpoints |

**Sources:** `[lib/llm/core/index.js:63-93]()`, `[hooks/useModelPlayground.js:7-16]()`, `[app/api/projects/[projectId]/playground/chat/route.js:5-28]()`, `[components/playground/ChatMessage.js:75-158]()`, `[constant/model.js:1-83]()`.

---

# Page: Dataset Square

# Dataset Square

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/dataset-square/page.js](app/dataset-square/page.js)
- [app/page.js](app/page.js)
- [app/projects/[projectId]/layout.js](app/projects/[projectId]/layout.js)
- [components/dataset-square/DatasetSearchBar.js](components/dataset-square/DatasetSearchBar.js)
- [components/dataset-square/DatasetSiteCard.js](components/dataset-square/DatasetSiteCard.js)
- [components/dataset-square/DatasetSiteList.js](components/dataset-square/DatasetSiteList.js)
- [constant/sites.json](constant/sites.json)
- [lib/util/sites-i18n.js](lib/util/sites-i18n.js)

</details>



The **Dataset Square** is a curated hub within Easy Dataset designed to help users discover and search public dataset repositories across the global AI ecosystem. It provides a centralized interface for browsing high-quality data sources, filtered by category and language, and offers a cross-platform search capability that deep-links into major dataset hubs like HuggingFace, Kaggle, and ModelScope.

## Architecture and Data Flow

The Dataset Square is implemented as a client-side feature that consumes a static registry of dataset providers. It utilizes a localization utility to ensure that site names and descriptions match the user's interface language.

### Component Hierarchy
- `DatasetSquarePage`: The main container page that initializes the layout and fetches global project data for the navigation bar [app/dataset-square/page.js:11-32]().
- `DatasetSearchBar`: Handles search query input, recent search persistence (localStorage), and external search redirection logic [components/dataset-square/DatasetSearchBar.js:27-129]().
- `DatasetSiteList`: Manages category filtering and the grid layout of site cards, including a loading skeleton state [components/dataset-square/DatasetSiteList.js:22-139]().
- `DatasetSiteCard`: Displays individual site metadata, including images and labels, and handles external link navigation [components/dataset-square/DatasetSiteCard.js:9-43]().

### Data Flow Diagram: Search and Redirection
The following diagram illustrates how a user's search query is processed and transformed into a specific URL for external dataset repositories.

```mermaid
graph TD
    User["User Input"] --> DSB["DatasetSearchBar [components/dataset-square/DatasetSearchBar.js]"]
    DSB --> LocalStorage["localStorage ('recentDatasetSearches')"]
    DSB --> SearchLogic{"handleSuggestionClick [Line 86]"}
    
    SearchLogic --> HF["huggingface.co?search=... [Line 92]"]
    SearchLogic --> KG["kaggle.com?search=... [Line 94]"]
    SearchLogic --> GS["datasetsearch.research.google.com/search?query=... [Line 96]"]
    SearchLogic --> MS["modelscope.cn?query=... [Line 100]"]
    SearchLogic --> ODL["opendatalab.com?keywords=... [Line 102]"]
    
    HF --> Browser["External Browser Tab [Line 114]"]
    KG --> Browser
    GS --> Browser
    MS --> Browser
    ODL --> Browser
```
**Sources:** [components/dataset-square/DatasetSearchBar.js:86-117](), [components/dataset-square/DatasetSearchBar.js:37-47]()

## Search Implementation

The `DatasetSearchBar` provides an intelligent dropdown that suggests searching the query across different platforms.

- **Persistence**: Recent searches are stored in `localStorage` under the key `recentDatasetSearches` and limited to the 5 most recent entries [components/dataset-square/DatasetSearchBar.js:38-41](), [components/dataset-square/DatasetSearchBar.js:74]().
- **URL Mapping**: The `handleSuggestionClick` function contains specific logic to append search parameters to base URLs depending on the target site's query string requirements [components/dataset-square/DatasetSearchBar.js:92-109]().
- **Site Registry**: The search bar utilizes the `sites.json` constant to populate the suggestion list [components/dataset-square/DatasetSearchBar.js:23]().

**Sources:** [components/dataset-square/DatasetSearchBar.js:1-125](), [constant/sites.json:1-190]()

## Curated Site List and Filtering

The system categorizes dataset sources into logical groups to facilitate targeted discovery.

### Category Framework
Sites are tagged in `constant/sites.json` using a `labels` array [constant/sites.json:15](). The `DatasetSiteList` component filters these based on the `activeCategory` state [components/dataset-square/DatasetSiteList.js:44-49]().

| Category Key | UI Label (i18n) | Description |
|:---|:---|:---|
| `all` | `datasetSquare.categories.all` | All registered sources [components/dataset-square/DatasetSiteList.js:14]() |
| `popular` | `datasetSquare.categories.popular` | High-traffic global hubs [components/dataset-square/DatasetSiteList.js:15]() |
| `chinese_resource` | `datasetSquare.categories.chinese` | Focus on CN-language data [components/dataset-square/DatasetSiteList.js:16]() |
| `english_resource` | `datasetSquare.categories.english` | Focus on EN-language data [components/dataset-square/DatasetSiteList.js:17]() |
| `research` | `datasetSquare.categories.research` | Academic and institutional repos [components/dataset-square/DatasetSiteList.js:18]() |
| `multimodal` | `datasetSquare.categories.multimodal` | Image, video, and audio data [components/dataset-square/DatasetSiteList.js:19]() |

**Sources:** [components/dataset-square/DatasetSiteList.js:13-20](), [constant/sites.json:1-180]()

### Code-to-Entity Mapping: Site Rendering
The following diagram maps the UI rendering process to the underlying code entities and the data structure.

```mermaid
graph LR
    subgraph "Data Layer"
        JSON["sites.json [constant/sites.json]"]
    end

    subgraph "Logic Layer"
        Util["getSiteField [lib/util/sites-i18n.js]"]
        Filter["getFilteredSites [components/dataset-square/DatasetSiteList.js]"]
    end

    subgraph "UI Layer"
        Card["DatasetSiteCard [components/dataset-square/DatasetSiteCard.js]"]
        List["DatasetSiteList [components/dataset-square/DatasetSiteList.js]"]
    end

    JSON --> Filter
    Filter --> List
    List --> Card
    Card --> Util
    Util --> Name["Localized Name [Line 14]"]
    Util --> Desc["Localized Description [Line 15]"]
```
**Sources:** [lib/util/sites-i18n.js:9-14](), [components/dataset-square/DatasetSiteList.js:44-51](), [components/dataset-square/DatasetSiteCard.js:14-15]()

## Localization Strategy

The Dataset Square uses a hybrid localization approach:
1. **Static UI Strings**: Managed via standard `useTranslation` hooks [app/dataset-square/page.js:14]().
2. **Dynamic Content**: Site names and descriptions in `sites.json` are objects containing multiple language keys (e.g., `zh-CN`, `en`, `tr`) [constant/sites.json:3-7]().
3. **Utility Function**: The `getSiteField` function handles the fallback logic: it first looks for the current language, then falls back to `en`, then `zh-CN`, and finally an empty string [lib/util/sites-i18n.js:9-14]().

**Sources:** [lib/util/sites-i18n.js:1-15](), [constant/sites.json:1-15]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/api/projects/[projectId]/datasets/route.js](app/api/projects/[projectId]/datasets/route.js)
- [app/api/projects/[projectId]/playground/chat/route.js](app/api/projects/[projectId]/playground/chat/route.js)
- [app/api/projects/[projectId]/playground/chat/stream/route.js](app/api/projects/[projectId]/playground/chat/stream/route.js)
- [app/projects/[projectId]/datasets/[datasetId]/page.js](app/projects/[projectId]/datasets/[datasetId]/page.js)
- [app/projects/[projectId]/datasets/page.js](app/projects/[projectId]/datasets/page.js)
- [app/projects/[projectId]/text-split/page.js](app/projects/[projectId]/text-split/page.js)
- [components/text-split/ChunkCard.js](components/text-split/ChunkCard.js)
- [components/text-split/ChunkFilterDialog.js](components/text-split/ChunkFilterDialog.js)
- [components/text-split/ChunkList.js](components/text-split/ChunkList.js)
- [components/text-split/ChunkListHeader.js](components/text-split/ChunkListHeader.js)
- [constant/model.js](constant/model.js)
- [lib/db/chunks.js](lib/db/chunks.js)
- [lib/db/datasets.js](lib/db/datasets.js)
- [lib/db/fileToDb.js](lib/db/fileToDb.js)
- [lib/llm/core/index.js](lib/llm/core/index.js)
- [locales/en/translation.json](locales/en/translation.json)
- [locales/zh-CN/translation.json](locales/zh-CN/translation.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [prisma/schema.prisma](prisma/schema.prisma)
- [prisma/sql.json](prisma/sql.json)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used within the Easy Dataset codebase. It serves as a reference for onboarding engineers to understand the implementation of LLM data pipelines and application architecture.

## 1. LLM & Data Pipeline Terms

### Chunk
A discrete segment of text extracted from an uploaded document. Chunks are the atomic units used for question generation.
*   **Implementation**: Defined as the `Chunks` model in the database schema [prisma/schema.prisma:55-71]().
*   **Processing**: Handled during the text-splitting phase where documents are divided based on strategies like Markdown headers, recursive delimiters, or Token counts [locales/en/translation.json:52-64]().
*   **Storage**: Chunks store the raw `content`, a `summary`, and metadata like `size` and `fileName` [prisma/schema.prisma:62-64]().

### Question-Answer (QA) Pair
The fundamental unit of a fine-tuning dataset, consisting of a prompt (Question) and a target response (Answer).
*   **Implementation**: Questions are stored in the `Questions` table [prisma/schema.prisma:86-107](), and finalized pairs are stored in the `Datasets` table [prisma/schema.prisma:109-134]().
*   **Workflow**: Questions are generated from Chunks [app/projects/[projectId]/text-split/page.js:134](), and Answers are subsequently generated for those Questions using `datasetService.generateDatasetForQuestion` [app/api/projects/[projectId]/datasets/route.js:22-25]().

### COT (Chain of Thought)
A sequence of intermediate reasoning steps generated by an LLM before providing the final answer. This is used to create "reasoning" datasets.
*   **Implementation**: Stored in the `cot` field of the `Datasets` model [prisma/schema.prisma:121-121]().
*   **UI**: Visible and editable in the Dataset Details page using the `EditableField` component [app/projects/[projectId]/datasets/[datasetId]/page.js:136-149]().

### GA Pairs (Genre-Audience Pairs)
A diversity-enhancing framework that generates questions based on specific combinations of content genres (e.g., "Technical Manual") and target audiences (e.g., "Beginner").
*   **Implementation**: Managed via the `GaPairs` model [prisma/schema.prisma:33-33]().
*   **Role**: Linked to questions via `gaPairId` to track which persona/genre combination was used to prompt the LLM [prisma/schema.prisma:92-93]().

### Distillation (Data Distillation)
The process of using a larger, more capable "Teacher" model to generate high-quality data or summaries.
*   **Code Pointer**: Identified in the database logic by checking if `chunkName` is set to "Distilled Content" [lib/db/datasets.js:55-59]().

## 2. System Architecture Terms

### LLMClient
The unified abstraction layer for interacting with various LLM providers (OpenAI, Ollama, Zhipu, etc.).
*   **Implementation**: `LLMClient` class in [lib/llm/core/index.js:63-93]().
*   **Normalization**: Includes a `normalizeLlmText` utility to handle inconsistent response formats from different providers [lib/llm/core/index.js:16-61]().
*   **Factory**: Uses a `clientMap` to instantiate provider-specific drivers [lib/llm/core/index.js:119-137]().

### Project
The top-level organizational entity. All files, chunks, questions, and datasets belong to a specific Project.
*   **Implementation**: `Projects` model [prisma/schema.prisma:11-39]().
*   **Configuration**: Projects hold specific prompt templates (e.g., `questionPrompt`, `answerPrompt`, `domainTreePrompt`) and default model IDs [prisma/schema.prisma:15-21]().

### Domain Tree
An AI-generated taxonomy or Table of Contents (TOC) representing the structure of uploaded documents.
*   **UI Component**: `DomainAnalysis` [app/projects/[projectId]/text-split/page.js:30-30]().
*   **Prompt**: Controlled by the `domainTreePrompt` field in the project settings [locales/zh-CN/translation.json:23-23]().

## 3. Code Entity Space Mapping

### Data Evolution Flow
This diagram shows how data transforms from a raw file into a confirmed dataset entry, mapping concepts to Prisma models and API routes.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Uploaded Document"]
        B["Text Segment"]
        C["Raw Question"]
        D["Final QA Pair"]
    end

    subgraph "Code Entity Space (Prisma / API)"
        A1["UploadFiles Model"]
        B1["Chunks Model"]
        C1["Questions Model"]
        D1["Datasets Model"]
        
        API_F["/api/projects/:id/files"]
        API_Q["/api/projects/:id/questions"]
        API_D["/api/projects/:id/datasets"]
    end

    A -->|"POST"| API_F
    API_F --> A1
    A1 -->|"Split"| B1
    B1 -->|"Generate"| C1
    C1 -->|"POST"| API_D
    API_D --> D1

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
    style D1 stroke-dasharray: 5 5
```
Sources: [prisma/schema.prisma:41-134](), [app/api/projects/[projectId]/datasets/route.js:16-37](), [app/projects/[projectId]/text-split/page.js:111-132]()

### LLM Provider Abstraction
This diagram maps the generic `LLMClient` concept to the specific provider implementations found in the `lib/llm/core/providers` directory.

```mermaid
graph TD
    subgraph "Application Logic"
        UI["Frontend / API Route"]
        Core["LLMClient (lib/llm/core/index.js)"]
    end

    subgraph "Provider Implementations"
        P1["OpenAIClient"]
        P2["OllamaClient"]
        P3["ZhiPuClient"]
        P4["AlibailianClient"]
        P5["MiniMaxClient"]
    end

    UI -->|"chat()"| Core
    Core -->|"_createClient()"| P1
    Core -->|"_createClient()"| P2
    Core -->|"_createClient()"| P3
    Core -->|"_createClient()"| P4
    Core -->|"_createClient()"| P5

    subgraph "External APIs"
        E1["api.openai.com"]
        E2["localhost:11434/api"]
        E3["open.bigmodel.cn"]
    end

    P1 --> E1
    P2 --> E2
    P3 --> E3
```
Sources: [lib/llm/core/index.js:9-14](), [lib/llm/core/index.js:118-137]()

## 4. Technical Terminology Table

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **Provider** | `LlmProviders` [prisma/schema.prisma:162]() | An LLM service host (e.g., OpenAI, SiliconFlow). |
| **ModelConfig** | `ModelConfig` [prisma/schema.prisma:181]() | Project-specific credentials (API Key, Endpoint) and parameters (Temperature, TopP, MaxTokens) [prisma/schema.prisma:186-194](). |
| **Task** | `Task` [prisma/schema.prisma:201]() | A background job tracking progress for batch operations like "question-generation" or "answer-generation" [prisma/schema.prisma:205-206](). |
| **Confirmed** | `confirmed` [lib/db/datasets.js:62-63]() | A boolean flag indicating a QA pair has been human-verified and is ready for export. |
| **ShareGPT** | `rawMessages` [prisma/schema.prisma:154]() | A specific JSON format for multi-turn conversations used in the `DatasetConversations` model. |
| **MinerU** | `pdfSettings` [locales/en/translation.json:87-90]() | An external tool/API used for high-quality PDF-to-Markdown conversion. |
| **Jotai Atom** | `selectedModelInfoAtom` [app/projects/[projectId]/text-split/page.js:33]() | A global state piece representing the currently active LLM for the user's session. |
| **Usage Logger** | `logLlmUsage` [lib/llm/core/index.js:8]() | A utility that records token consumption and latency for every LLM call [lib/llm/core/index.js:170-179](). |
| **nanoid** | `@id @default(nanoid())` [prisma/schema.prisma:42]() | A library used to generate unique, URL-friendly IDs for database records. |

Sources: [prisma/schema.prisma:11-211](), [lib/llm/core/index.js:1-181](), [locales/en/translation.json:1-126](), [lib/db/datasets.js:1-127]()