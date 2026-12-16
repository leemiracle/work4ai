<!-- source: DeepWiki mcp.deepwiki.com · repo ConardLi/easy-dataset · page 1 Overview · fetched 2026-11-19 -->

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

