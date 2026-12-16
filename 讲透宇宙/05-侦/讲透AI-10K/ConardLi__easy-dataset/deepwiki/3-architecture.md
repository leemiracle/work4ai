<!-- source: DeepWiki mcp.deepwiki.com · repo ConardLi/easy-dataset · page 3 Architecture · fetched 2026-11-19 -->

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

