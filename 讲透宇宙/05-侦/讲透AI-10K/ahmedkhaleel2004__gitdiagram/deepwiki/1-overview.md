<!-- source: DeepWiki mcp.deepwiki.com · repo ahmedkhaleel2004/gitdiagram · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [docs/readme_img.png](docs/readme_img.png)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides a high-level overview of GitDiagram, a web application that converts GitHub repositories into interactive Mermaid.js diagrams for system visualization. GitDiagram processes repository metadata through a multi-stage AI pipeline to generate architecture diagrams that help developers understand codebase structure and relationships.

The system consists of a Next.js frontend deployed on Vercel and a FastAPI backend running on EC2, with PostgreSQL for diagram caching and OpenAI integration for AI-powered diagram generation. For detailed information about specific subsystems, see [Backend System](#2) and [Frontend System](#3).

Sources: [README.md:1-38](), [package.json:1-74]()

## System Architecture Overview

GitDiagram follows a distributed architecture with clear separation between frontend presentation, backend processing, and external service integrations.

### Core System Components

```mermaid
graph TB
    subgraph "Frontend Layer"
        HomePage["HomePage Component"]
        RepoPage["RepoPage Component<br/>[username]/[repo]"]
        MainCard["MainCard Component"]
        MermaidChart["MermaidChart Component"]
        useDiagram["useDiagram Hook"]
    end
    
    subgraph "API Gateway"
        Nginx["Nginx Reverse Proxy<br/>SSL + SSE Support"]
    end
    
    subgraph "Backend Services"
        FastAPIApp["FastAPI Main App<br/>app/main.py"]
        GenerateRouter["Generate Router<br/>routers/generate.py"]
        ModifyRouter["Modify Router<br/>routers/modify.py"]
        
        subgraph "Core Services"
            GitHubService["GitHub Service<br/>services/github.py"]
            OpenAIService["OpenAI Services<br/>services/openai_*.py"]
            PromptSystem["Prompt Engineering<br/>prompts.py"]
        end
    end
    
    subgraph "Data Layer"
        PostgreSQL[("PostgreSQL Database<br/>Drizzle ORM")]
        LRUCache["LRU Cache<br/>GitHub Data"]
    end
    
    subgraph "External APIs"
        GitHubAPI["GitHub API"]
        OpenAIAPI["OpenAI API<br/>o4-mini, o3-mini, o1-mini"]
    end
    
    %% User Flow
    HomePage --> MainCard
    MainCard --> RepoPage
    RepoPage --> useDiagram
    useDiagram --> MermaidChart
    
    %% API Communication  
    useDiagram -->|"POST /generate/stream"| Nginx
    useDiagram -->|"POST /modify"| Nginx
    useDiagram -->|"POST /generate/cost"| Nginx
    
    %% Backend Processing
    Nginx --> FastAPIApp
    FastAPIApp --> GenerateRouter
    FastAPIApp --> ModifyRouter
    GenerateRouter --> GitHubService
    GenerateRouter --> PromptSystem
    PromptSystem --> OpenAIService
    ModifyRouter --> OpenAIService
    
    %% Data Integration
    GenerateRouter --> PostgreSQL
    ModifyRouter --> PostgreSQL
    GitHubService --> LRUCache
    GitHubService --> GitHubAPI
    OpenAIService --> OpenAIAPI
```

Sources: [README.md:20-28](), High-level system diagrams provided

## Data Flow Pipeline

The diagram generation process follows a multi-stage pipeline from user input to rendered visualization:

### Request Processing Sequence

```mermaid
sequenceDiagram
    participant User
    participant MainCard
    participant useDiagram
    participant generateAPI as "/generate/stream"  
    participant GitHubService as "services/github.py"
    participant PromptSystem as "prompts.py"
    participant OpenAIService as "services/openai_o4.py"
    participant PostgreSQL
    participant MermaidChart
    
    User->>MainCard: "Enter GitHub URL"
    MainCard->>useDiagram: "Navigate to repo page"
    useDiagram->>PostgreSQL: "Check cache for existing diagram"
    
    alt "Diagram not cached"
        useDiagram->>generateAPI: "POST with repo URL"
        generateAPI->>GitHubService: "fetch_file_tree(), get_readme()"
        GitHubService-->>generateAPI: "Repository metadata"
        
        generateAPI->>PromptSystem: "SYSTEM_FIRST_PROMPT"
        PromptSystem->>OpenAIService: "Stage 1: Repository analysis"
        OpenAIService-->>PromptSystem: "Explanation text"
        
        PromptSystem->>OpenAIService: "SYSTEM_SECOND_PROMPT"
        OpenAIService-->>PromptSystem: "Component mappings"
        
        PromptSystem->>OpenAIService: "SYSTEM_THIRD_PROMPT"  
        OpenAIService-->>PromptSystem: "Mermaid diagram code"
        
        generateAPI->>PostgreSQL: "Cache diagram and explanation"
        generateAPI-->>useDiagram: "Stream response chunks"
    else "Diagram cached"
        PostgreSQL-->>useDiagram: "Return cached data"
    end
    
    useDiagram->>MermaidChart: "Render diagram with mermaid.render()"
    MermaidChart-->>User: "Interactive diagram display"
```

Sources: [README.md:38](), High-level system diagrams provided

## Technology Stack

GitDiagram leverages modern web technologies and cloud services to provide scalable diagram generation:

| Component | Technology | Purpose |
|-----------|------------|---------|
| Frontend Framework | Next.js 15 | Server-side rendering and routing |
| UI Components | ShadCN + Radix UI | Accessible component library |
| Styling | Tailwind CSS | Utility-first CSS framework |
| State Management | React Hooks | Client-side state and API integration |
| Diagram Rendering | Mermaid.js | Interactive diagram visualization |
| Backend Framework | FastAPI | High-performance Python API |
| Database | PostgreSQL + Drizzle ORM | Diagram caching and persistence |
| AI Processing | OpenAI (o4-mini, o3-mini, o1-mini) | Multi-model diagram generation |
| Version Control Integration | GitHub API | Repository metadata extraction |
| Frontend Deployment | Vercel | Static site hosting with edge functions |
| Backend Deployment | EC2 + Nginx | Container orchestration and reverse proxy |
| Analytics | PostHog | User behavior tracking |

Sources: [README.md:20-28](), [package.json:22-49]()

## Key System Components

### Frontend Architecture
- **`useDiagram`** hook manages diagram generation state and API communication
- **`MermaidChart`** component renders interactive diagrams with pan/zoom functionality  
- **`MainCard`** component handles user input and repository URL processing
- Dynamic routing via **`[username]/[repo]`** pages for repository-specific diagrams

### Backend Processing
- **`routers/generate.py`** implements streaming diagram generation with **`/generate/stream`** endpoint
- **`services/github.py`** handles repository data extraction with GitHub API integration
- **`prompts.py`** contains the three-stage prompt engineering system (`SYSTEM_FIRST_PROMPT`, `SYSTEM_SECOND_PROMPT`, `SYSTEM_THIRD_PROMPT`)
- **`services/openai_*.py`** modules provide AI service abstractions for different OpenAI models

### Data Management
- PostgreSQL database with Drizzle ORM for diagram caching and persistence
- LRU caching layer for GitHub API responses to optimize performance
- Environment-based configuration supporting both development and production deployments

Sources: [README.md:38](), [.env.example:1-11](), High-level system diagrams provided

---

