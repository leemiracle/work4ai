<!-- source: DeepWiki mcp.deepwiki.com · repo xiamuceer-j/MuMuAINovel · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- README.md
- backend/.env.example
- backend/requirements.txt
- frontend/package.json
- frontend/src/pages/ProjectList.tsx
- frontend/src/pages/WorldSetting.tsx
- images/1-1.png
- images/1.png
- images/2-1.png
- images/2.png
- images/3-1.png
- images/3.png
- images/4-1.png
- images/4.png

</details>



## Purpose and Scope

This document provides a high-level introduction to the MuMuAINovel system, covering its purpose, core capabilities, and architectural foundations. It serves as the starting point for understanding the codebase and should be read before diving into specific subsystems.

MuMuAINovel is an AI-powered novel creation assistant designed to help authors move from initial inspiration to a completed manuscript through a structured, AI-guided workflow. It orchestrates complex interactions between Large Language Models (LLMs), character relationship mapping, and plot analysis.

**Sources:** [README.md:1-15](), [README.md:110-127]()

## What is MuMuAINovel

MuMuAINovel is a full-stack application that transforms the novel-writing process into a collaborative experience between the author and AI. Unlike simple text editors, it maintains a deep understanding of the story's "World State," including character arcs, organizational hierarchies, and plot threads.

The application consists of:
- **FastAPI backend**: A high-performance Python backend serving REST APIs and real-time Server-Sent Events (SSE) for streaming AI responses [backend/requirements.txt:2-3]().
- **React frontend**: A modern, responsive interface built with TypeScript, Ant Design, and specialized components for visualization [frontend/package.json:20,25,41]().
- **PostgreSQL Database**: A production-grade database ensuring data integrity and multi-user isolation [README.md:75](), [backend/requirements.txt:7-9]().
- **AI Abstraction Layer**: A unified service for interacting with OpenAI, Gemini, Claude, and custom model providers [backend/.env.example:61-70]().

**Key Features:**
- **Intelligent Wizard**: Automated generation of world-building, characters, and outlines [README.md:70]().
- **Inspiration Mode**: A conversational interface for brainstorming story ideas [README.md:114]().
- **Character Management**: Visual tools for managing character relationships and organizational structures [README.md:71]().
- **Plot Analysis**: AI-driven analysis of chapter logic and semantic storage using ChromaDB [README.md:120-124](), [backend/requirements.txt:29-30]().
- **Multi-tenant Architecture**: Secure data isolation using PostgreSQL and session management [README.md:75](), [backend/.env.example:91-94]().

**Sources:** [README.md:67-77](), [backend/.env.example:10-15](), [backend/requirements.txt:1-43]()

## System Components

The following diagram bridges the Natural Language concepts (like "Novel Projects") to the Code Entity space (like `Project` models and `api/projects.py` routes).

**System Component Map**
```mermaid
graph TB
    subgraph "Frontend [frontend/src/]"
        App["App.tsx<br/>Router & Auth Guard"]
        ProjectList["pages/ProjectList.tsx<br/>Dashboard"]
        ProjectWizard["pages/ProjectWizardNew.tsx<br/>SSE Wizard"]
        Inspiration["pages/Inspiration.tsx<br/>Brainstorming UI"]
        WorldSetting["pages/WorldSetting.tsx<br/>World View UI"]
        
        subgraph "State & Services"
            Store["store/index.ts<br/>Zustand Store"]
            ProjectAPI["services/api/projectApi.ts"]
            WizardAPI["services/api/wizardStreamApi.ts"]
        end
    end
    
    subgraph "Backend [backend/app/]"
        Main["main.py<br/>FastAPI Entry"]
        
        subgraph "API Routers [api/]"
            AuthRoute["api/auth.py<br/>/api/auth"]
            WizardRoute["api/wizard_stream.py<br/>/api/wizard-stream"]
            ProjectRoute["api/projects.py<br/>/api/projects"]
            ChapterRoute["api/chapters.py<br/>/api/chapters"]
        end
        
        subgraph "Core Services [services/]"
            AIService["services/ai_service.py<br/>LLM Abstraction"]
            PromptService["services/prompt_service.py<br/>Template Engine"]
            CharacterService["services/auto_character_service.py"]
        end
        
        subgraph "Data Layer"
            DB["database.py<br/>get_db() Dependency"]
            Models["models/*.py<br/>SQLAlchemy Entities"]
            VectorDB["ChromaDB<br/>Semantic Memory"]
        end
    end
    
    subgraph "External"
        Postgres[("PostgreSQL<br/>mumuai_novel DB")]
        LLMs["AI Providers<br/>OpenAI/Gemini/Claude"]
    end
    
    ProjectList --> ProjectAPI
    ProjectWizard --> WizardAPI
    WorldSetting --> WizardAPI
    WizardAPI --> WizardRoute
    ProjectAPI --> ProjectRoute
    
    WizardRoute --> AIService
    ChapterRoute --> AIService
    AIService --> LLMs
    
    ProjectRoute --> DB
    DB --> Postgres
    DB -.-> Models
```
**Sources:** [frontend/src/pages/ProjectList.tsx:55-81](), [frontend/src/pages/WorldSetting.tsx:12-32](), [backend/.env.example:22-29](), [backend/requirements.txt:29-30]()

## Core Data Model

MuMuAINovel uses a structured relational model to maintain story consistency. The relationship between a project, its characters, and its chapters is central to the system's ability to provide context to the AI.

**Entity Relationship Overview**
```mermaid
erDiagram
    USER ||--o{ PROJECT : "owns"
    PROJECT ||--o{ CHARACTER : "contains"
    PROJECT ||--o{ CHAPTER : "contains"
    PROJECT ||--o{ OUTLINE : "has"
    CHARACTER ||--o{ CHARACTER_RELATIONSHIP : "source"
    CHARACTER ||--o{ CHARACTER_RELATIONSHIP : "target"
    CHAPTER ||--o{ CHAPTER_ANALYSIS : "analyzed_by"
    
    PROJECT {
        string id PK
        string title
        string world_time_period
        string world_location
        string world_rules
        json wizard_status
    }
    
    CHARACTER {
        string id PK
        string name
        string personality
        boolean is_organization
    }
    
    CHAPTER {
        string id PK
        int chapter_number
        string content
        string summary
    }
```
**Sources:** [README.md:67-77](), [frontend/src/pages/WorldSetting.tsx:24-29](), [frontend/src/pages/ProjectList.tsx:171-176]()

## AI Integration Architecture

The system uses a sophisticated abstraction layer to handle various AI providers and streaming responses. This allows the frontend to receive real-time updates while the backend manages prompt construction and model-specific logic.

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Service Layer** | `AIService` | Handles API calls to OpenAI, Gemini, and Claude; manages retries and JSON parsing [backend/requirements.txt:18-19](). |
| **Prompt Factory** | `PromptService` | Injects project context (world-building, characters) into templates [frontend/src/pages/WorldSetting.tsx:50-51](). |
| **Streaming** | `wizard_stream.py` | Implements FastAPI streaming for real-time content delivery [frontend/src/pages/WorldSetting.tsx:50-51](). |
| **Memory System** | `ChromaDB` | Provides long-term memory via vector embeddings for plot analysis [backend/requirements.txt:29-30](). |

**Natural Language to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Concept1["'Write Chapter 1'"]
        Concept2["'Regenerate World View'"]
    end
    
    subgraph "Code Entity Space"
        Route1["api/chapters.py<br/>generate_chapter()"]
        Route2["api/wizard_stream.py<br/>regenerateWorldBuildingStream()"]
        
        Svc["services/ai_service.py<br/>AIService.generate_text_stream()"]
        Prompt["services/prompt_service.py<br/>get_chapter_prompt()"]
    end
    
    Concept1 --> Route1
    Concept2 --> Route2
    Route1 --> Prompt
    Route2 --> Prompt
    Prompt --> Svc
    Svc --> Provider["OpenAI/Claude/Gemini"]
```
**Sources:** [backend/.env.example:61-70](), [frontend/src/pages/WorldSetting.tsx:50-84](), [backend/requirements.txt:18-22]()

## Technology Stack

### Backend
- **FastAPI**: Asynchronous web framework for high-concurrency SSE streaming [backend/requirements.txt:2]().
- **PostgreSQL**: Production-grade relational database [README.md:75]().
- **SQLAlchemy & Alembic**: Database ORM and migration tools [backend/requirements.txt:7,10]().
- **Transformers/Sentence-Transformers**: Local embedding models for semantic search and plot analysis [Dockerfile:82-89](), [backend/requirements.txt:33-36]().

### Frontend
- **React (Vite)**: Frontend framework and build tool [frontend/package.json:25,43]().
- **Ant Design**: UI component library [frontend/package.json:20]().
- **Zustand**: Lightweight state management [frontend/package.json:29]().
- **React Flow (@xyflow/react)**: Used for visualizing story relationships [frontend/package.json:19]().

### Deployment
- **Docker & Docker Compose**: Multi-stage builds supporting amd64/arm64 architectures [Dockerfile:1-10](), [README.md:176-197]().
- **PostgreSQL Container**: Configured with optimized memory settings (shared_buffers, etc.) [README.md:243-267]().

**Sources:** [README.md:5-9](), [frontend/package.json:1-30](), [Dockerfile:38-127](), [backend/requirements.txt:1-43]()

---

