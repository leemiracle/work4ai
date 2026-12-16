# Page: Overview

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

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/main.py](backend/app/main.py)

</details>



The GitDiagram backend system is a FastAPI-based service that processes GitHub repositories and generates interactive architecture diagrams using AI. The system implements a multi-stage pipeline that retrieves repository data, analyzes code structure, and generates Mermaid diagrams through sophisticated prompt engineering.

## System Architecture

Backend System Architecture
```mermaid
graph TB
    subgraph "FastAPI Application Core"
        app["FastAPI app"]
        CORSMiddleware["CORSMiddleware"]
        Analytics["Analytics middleware"]
        limiter["slowapi limiter"]
        ExceptionHandler["RateLimitExceeded handler"]
    end
    
    subgraph "API Routers"
        generate_router["generate.router"]
        modify_router["modify.router"]
    end
    
    subgraph "Core Services"
        GitHubService["GitHubService"]
        OpenAIo4Service["OpenAIo4Service"] 
        OpenAIo3Service["OpenAIo3Service"]
        OpenAIo1Service["OpenAIo1Service"]
    end
    
    subgraph "Prompt System"
        SYSTEM_FIRST_PROMPT["SYSTEM_FIRST_PROMPT"]
        SYSTEM_SECOND_PROMPT["SYSTEM_SECOND_PROMPT"]
        SYSTEM_THIRD_PROMPT["SYSTEM_THIRD_PROMPT"]
        SYSTEM_MODIFY_PROMPT["SYSTEM_MODIFY_PROMPT"]
    end
    
    subgraph "External APIs"
        GitHub_API["GitHub API"]
        OpenAI_API["OpenAI API"]
    end
    
    subgraph "Data Layer"
        PostgreSQL_Cache["PostgreSQL Cache"]
        LRU_Cache["LRU Cache"]
    end
    
    app --> CORSMiddleware
    app --> Analytics
    app --> limiter
    app --> ExceptionHandler
    app --> generate_router
    app --> modify_router
    
    generate_router --> GitHubService
    generate_router --> OpenAIo4Service
    generate_router --> SYSTEM_FIRST_PROMPT
    generate_router --> SYSTEM_SECOND_PROMPT  
    generate_router --> SYSTEM_THIRD_PROMPT
    
    modify_router --> OpenAIo1Service
    modify_router --> SYSTEM_MODIFY_PROMPT
    
    GitHubService --> GitHub_API
    GitHubService --> LRU_Cache
    OpenAIo4Service --> OpenAI_API
    OpenAIo3Service --> OpenAI_API
    OpenAIo1Service --> OpenAI_API
    
    generate_router --> PostgreSQL_Cache
    modify_router --> PostgreSQL_Cache
```

Sources: [backend/app/main.py:1-43]()

The backend consists of a `FastAPI` application with middleware for CORS, analytics, and rate limiting. Two main routers handle diagram generation and modification, supported by services for GitHub data retrieval and OpenAI integration.

## Core Components

The backend system is organized into several key components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Application Entry Point** | FastAPI setup, middleware, routing | `main.py` with CORS, analytics, rate limiting |
| **Generate API** | Diagram generation with streaming | `/generate` router with cost estimation and 3-phase pipeline |
| **Modify API** | Diagram modification | `/modify` router with AI-powered updates |
| **GitHub Service** | Repository data retrieval | `GitHubService` with caching and authentication |
| **AI Services** | OpenAI model integrations | Multiple service classes for o4-mini, o3-mini, o1-mini |
| **Prompt Engineering** | AI prompt management | System prompts for analysis, mapping, generation |

For detailed information about each component, see the corresponding sub-sections.

Sources: [backend/app/main.py:1-43]()

## Processing Pipeline

High-Level Processing Flow
```mermaid
sequenceDiagram
    participant Client
    participant generate_router as "generate.router"
    participant GitHubService
    participant OpenAIo4Service
    participant GitHub_API as "GitHub API"
    participant OpenAI_API as "OpenAI API"
    participant PostgreSQL_Cache
    
    Client->>generate_router: "POST /generate/stream"
    generate_router->>PostgreSQL_Cache: "Check cache"
    
    alt Cache miss
        generate_router->>GitHubService: "get_cached_github_data()"
        GitHubService->>GitHub_API: "Fetch repo data"
        GitHub_API-->>GitHubService: "file_tree, readme, branch"
        GitHubService-->>generate_router: "Repository data"
        
        loop Three-phase pipeline
            generate_router->>OpenAIo4Service: "SYSTEM_FIRST_PROMPT (analysis)"
            OpenAIo4Service->>OpenAI_API: "Stream request"
            OpenAI_API-->>OpenAIo4Service: "Stream response"
            OpenAIo4Service-->>generate_router: "Analysis chunks"
            generate_router-->>Client: "Stream analysis"
            
            generate_router->>OpenAIo4Service: "SYSTEM_SECOND_PROMPT (mapping)"
            OpenAIo4Service->>OpenAI_API: "Stream request"
            OpenAI_API-->>OpenAIo4Service: "Stream response"
            OpenAIo4Service-->>generate_router: "Mapping chunks"
            generate_router-->>Client: "Stream mapping"
            
            generate_router->>OpenAIo4Service: "SYSTEM_THIRD_PROMPT (diagram)"
            OpenAIo4Service->>OpenAI_API: "Stream request"
            OpenAI_API-->>OpenAIo4Service: "Stream response"
            OpenAIo4Service-->>generate_router: "Diagram chunks"
            generate_router-->>Client: "Stream diagram"
        end
        
        generate_router->>PostgreSQL_Cache: "Store result"
    else Cache hit
        PostgreSQL_Cache-->>generate_router: "Cached diagram"
        generate_router-->>Client: "Return cached result"
    end
```

The system implements a three-phase AI pipeline for diagram generation. See [Generate API Endpoint](#2.2) and [Prompt Engineering System](#2.3) for detailed information about the processing stages.

Sources: [backend/app/main.py:1-43]()

## Cost Estimation System

Before generating a diagram, the backend estimates the token usage and cost to ensure efficient resource utilization:

```mermaid
graph TD
    subgraph "Cost Estimation Flow"
        CostReq["Cost Request"]
        CalcSize["Calculate Repository Size"]
        EstimateCost["Estimate Generation Cost"]
        TokenCheck["Token Limit Check"]
        Return["Return Cost or Error"]
    end
    
    CostReq --> CalcSize
    CalcSize --> EstimateCost
    EstimateCost --> TokenCheck
    TokenCheck --> Return
```

Sources: [backend/app/routers/generate.py:55-90](), [backend/app/routers/generate.py:151-158]()

The cost estimation uses the following approach:
1. Retrieves the repository file tree and README
2. Counts tokens using the OpenAI tokenizer
3. Calculates estimated cost based on input and output token pricing
4. Performs token limit checks before proceeding with generation

## GitHub Integration and Data Caching

The backend uses a dedicated GitHub service to interact with the GitHub API and implement caching for repository data:

```mermaid
graph TD
    subgraph "GitHub Data Flow"
        APIRequest["API Request"]
        CachedData["Cached GitHub Data Check"]
        GitHubAuth["GitHub PAT Authentication"]
        GetBranch["Get Default Branch"]
        GetFileTree["Get File Paths"]
        GetReadme["Get README Content"]
        CacheResult["Cache Result"]
        ReturnData["Return Repository Data"]
    end
    
    APIRequest --> CachedData
    
    CachedData -->|"Cache Miss"| GitHubAuth
    GitHubAuth --> GetBranch
    GetBranch --> GetFileTree
    GetFileTree --> GetReadme
    GetReadme --> CacheResult
    CacheResult --> ReturnData
    
    CachedData -->|"Cache Hit"| ReturnData
```

Sources: [backend/app/routers/generate.py:31-44](), [backend/app/routers/generate.py:138-143]()

Key features of the GitHub integration:
1. Uses `lru_cache` to cache repository data and avoid redundant API calls
2. Supports optional GitHub Personal Access Token (PAT) for authenticated requests
3. Retrieves file tree, README content, and default branch information

## Error Handling and Rate Limiting

The backend implements robust error handling and rate limiting to ensure stability and prevent abuse:

```mermaid
graph TD
    subgraph "Error Handling & Rate Limiting"
        Request["Incoming Request"]
        RateLimitCheck["Rate Limit Check"]
        TokenLimitCheck["Token Limit Check"]
        ExceptionHandler["Try-Except Blocks"]
        ErrorResponse["Error Response"]
        ValidResponse["Valid Response"]
    end
    
    Request --> RateLimitCheck
    RateLimitCheck -->|"Limit Exceeded"| ErrorResponse
    RateLimitCheck -->|"Within Limit"| TokenLimitCheck
    TokenLimitCheck -->|"Limit Exceeded"| ErrorResponse
    TokenLimitCheck -->|"Within Limit"| ExceptionHandler
    ExceptionHandler -->|"Exception Caught"| ErrorResponse
    ExceptionHandler -->|"No Exception"| ValidResponse
```

Sources: [backend/app/main.py:30-33](), [backend/app/routers/generate.py:151-158](), [backend/app/routers/generate.py:257-270]()

The error handling system includes:
1. Rate limiting middleware configuration (though currently commented out for growth)
2. Token limit checks to prevent excessive usage
3. Comprehensive try-except blocks to catch and handle exceptions
4. Proper error messages returned to clients in JSON format

## Streaming Response Implementation

The backend uses FastAPI's `StreamingResponse` to provide real-time updates during the diagram generation process:

```mermaid
graph TD
    subgraph "Streaming Response System"
        StreamRequest["Stream Request"]
        EventGenerator["Event Generator"]
        StatusUpdates["Status Updates"]
        ChunkStreaming["Content Chunk Streaming"]
        ErrorStreaming["Error Message Streaming"]
        ClientDisplay["Client-Side Display"]
    end
    
    StreamRequest --> EventGenerator
    EventGenerator --> StatusUpdates
    EventGenerator --> ChunkStreaming
    EventGenerator --> ErrorStreaming
    StatusUpdates --> ClientDisplay
    ChunkStreaming --> ClientDisplay
    ErrorStreaming --> ClientDisplay
```

Sources: [backend/app/routers/generate.py:135-255](), [backend/app/routers/generate.py:260-268]()

Key aspects of the streaming implementation:
1. Uses Server-Sent Events (SSE) format for streaming updates
2. Sends status updates for each phase of the generation process
3. Streams content chunks as they're generated from the AI model
4. Includes special headers for Nginx compatibility (`X-Accel-Buffering: no`)

## Service Dependencies

The backend system relies on several external services and internal components:

| Service | Purpose | Key Functions |
|---------|---------|---------------|
| GitHub API | Repository data retrieval | File tree, README, branch info |
| OpenAI o4-mini API | Diagram generation | Analysis, mapping, diagram creation |
| API Analytics | Request tracking | Metrics and usage analytics |
| Rate Limiter | Request throttling | Prevent abuse and manage load |

Sources: [backend/app/main.py:26-28](), [backend/app/routers/generate.py:4-5](), [backend/app/routers/generate.py:27-28]()

## Core File Structure

The backend system is organized into the following key files and modules:

```mermaid
graph TD
    subgraph "Backend Structure"
        Main["main.py - Application Entry"]
        
        subgraph "Routers"
            Generate["generate.py - Diagram Generation"]
            Modify["modify.py - Diagram Modification"]
        end
        
        subgraph "Services"
            GithubSvc["github_service.py - GitHub Integration"]
            OpenAISvc["o4_mini_openai_service.py - OpenAI Integration"]
        end
        
        subgraph "Core"
            Prompts["prompts.py - Prompt Engineering"]
            Limiter["limiter.py - Rate Limiting"]
        end
    end
    
    Main --> Generate
    Main --> Modify
    Generate --> GithubSvc
    Generate --> OpenAISvc
    Generate --> Prompts
    Modify --> OpenAISvc
    Modify --> Prompts
```

Sources: [backend/app/main.py:1-43](), [backend/app/prompts.py:1-215](), [backend/app/routers/generate.py:1-271]()

## Conclusion

The GitDiagram backend system represents a sophisticated implementation of AI-powered code analysis and diagram generation. The three-phase prompt engineering approach, combined with efficient GitHub data retrieval and streaming responses, enables the system to generate detailed and accurate architecture diagrams for virtually any GitHub repository.

For information about how the frontend interacts with this backend, see [Frontend System](#3), and for details about specific API endpoints, see [Generate API Endpoint](#2.1) and [Modify API Endpoint](#2.3).

---

# Page: Application Entry Point

# Application Entry Point

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/core/limiter.py](backend/app/core/limiter.py)
- [backend/app/main.py](backend/app/main.py)
- [backend/app/services/github_service.py](backend/app/services/github_service.py)
- [backend/requirements.txt](backend/requirements.txt)

</details>



This document covers the FastAPI application initialization and configuration that serves as the main entry point for the GitDiagram backend system. This includes middleware setup, CORS configuration, rate limiting, analytics integration, and router registration.

For information about the specific API endpoints and their implementation, see [Generate API Endpoint](#2.2) and [Modify API Endpoint](#2.4). For details about the rate limiting implementation, see [AI Service Integrations](#2.6).

## FastAPI Application Initialization

The GitDiagram backend uses FastAPI as its web framework, initialized as a single application instance in the main module. The application serves as the central hub that coordinates all middleware, routing, and cross-cutting concerns.

### Application Structure

```mermaid
graph TD
    app["FastAPI()"] --> CORSMiddleware["CORSMiddleware"]
    app --> Analytics["Analytics Middleware"]
    app --> limiter_state["app.state.limiter"]
    app --> exception_handler["RateLimitExceeded Handler"]
    app --> generate_router["generate.router"]
    app --> modify_router["modify.router"]
    app --> root_endpoint["@app.get('/')"]
    
    limiter_state --> limiter["limiter (slowapi.Limiter)"]
    limiter --> get_remote_address["get_remote_address"]
    
    CORSMiddleware --> origins["origins list"]
    Analytics --> API_ANALYTICS_KEY["API_ANALYTICS_KEY env var"]
    
    generate_router --> generate_routes["Generate API Routes"]
    modify_router --> modify_routes["Modify API Routes"]
```

Sources: [backend/app/main.py:1-43](), [backend/app/core/limiter.py:1-5]()

## Middleware Configuration

The application configures multiple middleware layers to handle cross-origin requests, analytics tracking, and rate limiting. Each middleware is added in a specific order to ensure proper request processing.

### CORS Middleware Setup

The CORS (Cross-Origin Resource Sharing) middleware enables the frontend application to communicate with the backend API from different origins.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `allow_origins` | `["http://localhost:3000", "https://gitdiagram.com"]` | Permits requests from development and production frontends |
| `allow_credentials` | `True` | Enables cookies and authorization headers |
| `allow_methods` | `["GET", "POST"]` | Restricts to required HTTP methods |
| `allow_headers` | `["*"]` | Allows all request headers |

The middleware is configured to support both local development (`localhost:3000`) and production deployment (`gitdiagram.com`).

Sources: [backend/app/main.py:16-24]()

### Analytics and Monitoring

The application conditionally integrates API analytics middleware when the `API_ANALYTICS_KEY` environment variable is provided. This enables request tracking and monitoring in production environments.

```mermaid
sequenceDiagram
    participant Request as "Incoming Request"
    participant Analytics as "Analytics Middleware"
    participant App as "FastAPI App"
    participant Response as "Response"
    
    Request->>Analytics: "HTTP Request"
    Analytics->>Analytics: "Track request if API_ANALYTICS_KEY exists"
    Analytics->>App: "Forward request"
    App->>Analytics: "Return response"
    Analytics->>Analytics: "Log analytics data"
    Analytics->>Response: "Send response"
```

Sources: [backend/app/main.py:26-28]()

## Rate Limiting Implementation

The application implements request rate limiting using the `slowapi` library, which provides Redis-backed rate limiting for FastAPI applications.

### Rate Limiter Configuration

The rate limiting system uses a centralized `limiter` instance that tracks requests by client IP address:

- **Limiter Instance**: Created in `core/limiter.py` using `Limiter(key_func=get_remote_address)`
- **State Management**: Attached to `app.state.limiter` for access across the application
- **Exception Handling**: Custom handler for `RateLimitExceeded` exceptions

```mermaid
graph LR
    client_request["Client Request"] --> get_remote_address["get_remote_address()"]
    get_remote_address --> limiter_key["Client IP Key"]
    limiter_key --> limiter["limiter.limit()"]
    limiter --> rate_check["Rate Limit Check"]
    
    rate_check -->|"Within Limit"| allow["Allow Request"]
    rate_check -->|"Exceeded"| RateLimitExceeded["RateLimitExceeded"]
    
    RateLimitExceeded --> rate_handler["_rate_limit_exceeded_handler"]
    rate_handler --> error_response["Error Response"]
```

Sources: [backend/app/main.py:30-33](), [backend/app/core/limiter.py:1-5]()

## Router Integration

The application registers two main routers that handle the core API functionality:

### Router Registration

```mermaid
graph TD
    main_app["FastAPI app instance"] --> include_generate["app.include_router(generate.router)"]
    main_app --> include_modify["app.include_router(modify.router)"]
    
    include_generate --> generate_router["generate.router"]
    include_modify --> modify_router["modify.router"]
    
    generate_router --> generate_endpoints["Generate API Endpoints"]
    modify_router --> modify_endpoints["Modify API Endpoints"]
    
    generate_endpoints --> stream_endpoint["/generate/stream"]
    generate_endpoints --> cost_endpoint["/generate/cost"]
    modify_endpoints --> modify_endpoint["/modify"]
```

The routers are imported from `app.routers.generate` and `app.routers.modify` modules and registered without path prefixes, making their endpoints available directly under the root path.

Sources: [backend/app/main.py:35-36]()

## Root Endpoint

The application defines a simple root endpoint that serves as a health check and API identification endpoint:

```python
@app.get("/")
async def root(request: Request):
    return {"message": "Hello from GitDiagram API!"}
```

This endpoint is currently uncommented for rate limiting but includes the infrastructure to apply limits if needed. The endpoint accepts a `Request` parameter to support potential rate limiting in the future.

Sources: [backend/app/main.py:39-42]()

## Dependencies and Environment

The application relies on several key dependencies that enable its core functionality:

| Package | Purpose | Version Constraint |
|---------|---------|-------------------|
| `fastapi` | Web framework | `0.115.6` |
| `slowapi` | Rate limiting | `0.1.9` |
| `api-analytics` | Request analytics | `1.2.5` |
| `python-dotenv` | Environment configuration | `1.0.1` |
| `requests` | HTTP client | `2.32.3` |

The application expects several environment variables for full functionality:
- `API_ANALYTICS_KEY`: Optional analytics tracking key
- `GITHUB_PAT`: GitHub Personal Access Token for API access
- `GITHUB_CLIENT_ID`, `GITHUB_PRIVATE_KEY`, `GITHUB_INSTALLATION_ID`: GitHub App credentials

Sources: [backend/requirements.txt:7-50](), [backend/app/main.py:26]()

---

# Page: Generate API Endpoint

# Generate API Endpoint

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/routers/generate.py](backend/app/routers/generate.py)

</details>



## Purpose and Scope

The Generate API Endpoint provides the core diagram generation functionality for GitDiagram. It processes GitHub repository data through a three-phase AI pipeline to create interactive Mermaid diagrams with clickable components that link to repository files and directories. This endpoint handles streaming responses, cost estimation, token validation, and diagram post-processing.

For information about the prompt engineering system used by this endpoint, see [Prompt Engineering System](#2.3). For details about the AI service integrations, see [AI Service Integrations](#2.6). For GitHub data fetching, see [GitHub Integration Service](#2.5).

## Endpoint Structure

The generate router exposes two main endpoints under the `/generate` prefix:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/generate/cost` | POST | Estimate generation cost based on repository size |
| `/generate/stream` | POST | Stream diagram generation with real-time updates |

Both endpoints accept the same `ApiRequest` model with the following structure:

```mermaid
graph TD
    ApiRequest["ApiRequest Model"] --> username["username: str"]
    ApiRequest --> repo["repo: str"] 
    ApiRequest --> instructions["instructions: str = ''"]
    ApiRequest --> api_key["api_key: str | None = None"]
    ApiRequest --> github_pat["github_pat: str | None = None"]
```

Sources: [backend/app/routers/generate.py:47-52]()

## GitHub Data Caching

The system implements LRU caching for GitHub API calls to avoid redundant requests between cost estimation and generation:

```mermaid
sequenceDiagram
    participant Client as "Client Request"
    participant Cache as "get_cached_github_data()"
    participant GitHubService as "GitHubService"
    participant GitHub as "GitHub API"
    
    Client->>Cache: Request repo data
    Cache->>GitHubService: Create service with PAT
    GitHubService->>GitHub: get_default_branch()
    GitHub-->>GitHubService: Branch name
    GitHubService->>GitHub: get_github_file_paths_as_list()
    GitHub-->>GitHubService: File tree
    GitHubService->>GitHub: get_github_readme()
    GitHub-->>GitHubService: README content
    GitHubService-->>Cache: Combined data
    Cache-->>Client: Cached result
```

The `get_cached_github_data()` function uses `@lru_cache(maxsize=100)` to store results and returns a dictionary containing:
- `default_branch`: Repository's default branch name
- `file_tree`: List of file paths in the repository
- `readme`: README file content

Sources: [backend/app/routers/generate.py:32-44]()

## Cost Estimation Endpoint

The `/cost` endpoint calculates the estimated cost for diagram generation based on token usage:

```mermaid
graph TD
    CostRequest["POST /generate/cost"] --> GetGitHubData["get_cached_github_data()"]
    GetGitHubData --> TokenCount["o4_service.count_tokens()"]
    TokenCount --> CostCalc["Cost Calculation"]
    CostCalc --> InputCost["Input: $1.1/1M tokens"]
    CostCalc --> OutputCost["Output: $4.4/1M tokens"]
    InputCost --> FinalCost["Format as USD string"]
    OutputCost --> FinalCost
    FinalCost --> Response["Return cost estimate"]
```

The cost calculation uses OpenAI o4-mini pricing:
- Input tokens: $0.0000011 per token
- Output tokens: $0.0000044 per token (estimated 8k tokens)
- Formula: `((file_tree_tokens * 2 + readme_tokens) + 3000) * 0.0000011 + 8000 * 0.0000044`

Sources: [backend/app/routers/generate.py:55-91]()

## Three-Phase Generation Pipeline

The main `/stream` endpoint implements a three-phase AI processing pipeline:

```mermaid
graph TD
    StreamRequest["POST /generate/stream"] --> Validation["Request Validation"]
    Validation --> TokenCheck["Token Limit Check"]
    TokenCheck --> Phase1["Phase 1: Repository Analysis"]
    Phase1 --> Phase2["Phase 2: Component Mapping"]
    Phase2 --> Phase3["Phase 3: Mermaid Generation"]
    Phase3 --> PostProcess["process_click_events()"]
    PostProcess --> StreamResponse["Stream Final Result"]
    
    Phase1 --> SYSTEM_FIRST_PROMPT["SYSTEM_FIRST_PROMPT"]
    Phase2 --> SYSTEM_SECOND_PROMPT["SYSTEM_SECOND_PROMPT"]
    Phase3 --> SYSTEM_THIRD_PROMPT["SYSTEM_THIRD_PROMPT"]
    
    SYSTEM_FIRST_PROMPT --> o4_service1["o4_service.call_o4_api_stream()"]
    SYSTEM_SECOND_PROMPT --> o4_service2["o4_service.call_o4_api_stream()"]
    SYSTEM_THIRD_PROMPT --> o4_service3["o4_service.call_o4_api_stream()"]
```

### Phase 1: Repository Analysis
- Uses `SYSTEM_FIRST_PROMPT` to analyze repository structure
- Processes `file_tree`, `readme`, and `instructions`
- Streams explanation chunks to client
- Uses "medium" reasoning effort

### Phase 2: Component Mapping
- Uses `SYSTEM_SECOND_PROMPT` to create component-to-file mappings
- Takes explanation and file tree as input
- Extracts mapping between `<component_mapping>` tags
- Uses "low" reasoning effort

### Phase 3: Mermaid Generation
- Uses `SYSTEM_THIRD_PROMPT` to generate final diagram
- Combines explanation, component mapping, and instructions
- Produces Mermaid diagram code
- Uses "low" reasoning effort

Sources: [backend/app/routers/generate.py:175-243]()

## Validation and Error Handling

The system implements several validation checks:

| Validation | Limit | Error Response |
|------------|-------|----------------|
| Instructions length | 1000 characters | "Instructions exceed maximum length" |
| Example repositories | Hardcoded list | "Example repos cannot be regenerated" |
| Token count (no API key) | 50,000 tokens | "Repository too large for wallet" |
| Token count (with API key) | 195,000 tokens | "Repository too large for analysis" |

The system also checks for `BAD_INSTRUCTIONS` markers in AI responses to detect invalid user instructions.

Sources: [backend/app/routers/generate.py:123-158](), [backend/app/routers/generate.py:193-195](), [backend/app/routers/generate.py:241-243]()

## Click Event Processing

The `process_click_events()` function enhances generated diagrams with clickable GitHub links:

```mermaid
graph TD
    DiagramCode["Raw Mermaid Code"] --> RegexMatch["Match click events pattern"]
    RegexMatch --> PathExtract["Extract file/directory path"]
    PathExtract --> TypeDetect["Detect file vs directory"]
    TypeDetect --> URLConstruct["Construct GitHub URL"]
    URLConstruct --> URLReplace["Replace in diagram"]
    
    TypeDetect --> FileType["Has extension → 'blob'"]
    TypeDetect --> DirType["No extension → 'tree'"]
    
    FileType --> GitHubURL["github.com/user/repo/blob/branch/path"]
    DirType --> GitHubURL2["github.com/user/repo/tree/branch/path"]
```

The function uses regex pattern `r'click ([^\s"]+)\s+"([^"]+)"'` to match click events and replaces paths with full GitHub URLs using either `blob` (files) or `tree` (directories) URL format.

Sources: [backend/app/routers/generate.py:93-117]()

## Streaming Response Format

The endpoint returns `StreamingResponse` with `text/event-stream` media type and specific headers for proper streaming:

```mermaid
graph TD
    event_generator["async event_generator()"] --> StatusMessages["Status Messages"]
    StatusMessages --> ChunkMessages["Chunk Messages"]
    ChunkMessages --> FinalMessage["Final Result"]
    
    StatusMessages --> started["'started'"]
    StatusMessages --> explanation_sent["'explanation_sent'"]
    StatusMessages --> mapping_sent["'mapping_sent'"]
    StatusMessages --> diagram_sent["'diagram_sent'"]
    
    ChunkMessages --> explanation_chunk["'explanation_chunk'"]
    ChunkMessages --> mapping_chunk["'mapping_chunk'"]
    ChunkMessages --> diagram_chunk["'diagram_chunk'"]
    
    FinalMessage --> complete["'complete' with diagram, explanation, mapping"]
```

Headers include:
- `X-Accel-Buffering: no` (Nginx hint)
- `Cache-Control: no-cache`
- `Connection: keep-alive`

Sources: [backend/app/routers/generate.py:260-268]()

## Service Dependencies

The generate router depends on several services:

| Service | Purpose | Usage |
|---------|---------|-------|
| `OpenAIo4Service` | AI processing | Stream API calls for all three phases |
| `GitHubService` | Repository data | Fetch file trees, README, branch info |
| `get_cached_github_data()` | Caching | Avoid duplicate API calls |

Sources: [backend/app/routers/generate.py:4-5](), [backend/app/routers/generate.py:28](), [backend/app/routers/generate.py:32-44]()

---

# Page: Prompt Engineering System

# Prompt Engineering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/prompts.py](backend/app/prompts.py)

</details>



## Purpose and Scope

The Prompt Engineering System is a three-stage AI pipeline that transforms repository metadata into accurate Mermaid.js diagrams. This system defines the core prompts and instructions used to guide AI models through the process of understanding a repository's structure, mapping components to files, and generating interactive diagram code.

For information about the API endpoints that utilize these prompts, see [Generate API Endpoint](#2.2) and [Modify API Endpoint](#2.4). For details on the AI service integrations that execute these prompts, see [AI Service Integrations](#2.6).

## Three-Stage Pipeline Architecture

The prompt engineering system follows a sequential three-stage approach designed to maximize diagram accuracy while minimizing token costs and processing time.

### Pipeline Flow Diagram

```mermaid
flowchart TD
    subgraph "Input Data"
        FileTree["Repository File Tree"]
        README["README Content"]
        UserInstructions["Custom Instructions (Optional)"]
    end
    
    subgraph "Stage 1: Repository Analysis"
        FirstPrompt["SYSTEM_FIRST_PROMPT"]
        Analysis["Repository Understanding & Architecture Analysis"]
        Explanation["Detailed System Explanation"]
    end
    
    subgraph "Stage 2: Component Mapping"
        SecondPrompt["SYSTEM_SECOND_PROMPT"]
        Mapping["Component to File/Directory Mapping"]
        ComponentMap["Interactive Component Map"]
    end
    
    subgraph "Stage 3: Diagram Generation"
        ThirdPrompt["SYSTEM_THIRD_PROMPT"]
        Generation["Mermaid.js Code Generation"]
        DiagramCode["Final Mermaid Diagram with Click Events"]
    end
    
    subgraph "Additional Processing"
        AdditionalPrompt["ADDITIONAL_SYSTEM_INSTRUCTIONS_PROMPT"]
        ModifyPrompt["SYSTEM_MODIFY_PROMPT"]
    end
    
    FileTree --> FirstPrompt
    README --> FirstPrompt
    FirstPrompt --> Analysis
    Analysis --> Explanation
    
    Explanation --> SecondPrompt
    FileTree --> SecondPrompt
    SecondPrompt --> Mapping
    Mapping --> ComponentMap
    
    Explanation --> ThirdPrompt
    ComponentMap --> ThirdPrompt
    ThirdPrompt --> Generation
    Generation --> DiagramCode
    
    UserInstructions --> AdditionalPrompt
    DiagramCode --> ModifyPrompt
    
    AdditionalPrompt -.-> ThirdPrompt
    ModifyPrompt -.-> DiagramCode
```

Sources: [backend/app/prompts.py:5-11]()

## Stage 1: Repository Analysis

The first stage uses `SYSTEM_FIRST_PROMPT` to analyze the repository structure and generate a comprehensive explanation of the system architecture.

### Stage 1 Process

```mermaid
flowchart TD
    subgraph "Input Processing"
        FileTreeInput["File Tree Analysis"]
        READMEInput["README Content Analysis"]
    end
    
    subgraph "Analysis Steps"
        ProjectType["Identify Project Type & Purpose"]
        FileStructure["Analyze File Structure Patterns"]
        READMEInsights["Extract Technical Architecture Info"]
        ComponentID["Identify Main System Components"]
        Relationships["Determine Component Relationships"]
        Patterns["Highlight Architectural Patterns"]
    end
    
    subgraph "Output Generation"
        Guidelines["Tailored Diagram Guidelines"]
        Instructions["Detailed Component Instructions"]
        ExplanationOutput["Comprehensive System Explanation"]
    end
    
    FileTreeInput --> ProjectType
    READMEInput --> READMEInsights
    ProjectType --> FileStructure
    FileStructure --> ComponentID
    READMEInsights --> ComponentID
    ComponentID --> Relationships
    Relationships --> Patterns
    Patterns --> Guidelines
    Guidelines --> Instructions
    Instructions --> ExplanationOutput
```

### Key Prompt Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Project Type Detection | Identifies full-stack apps, tools, compilers, etc. | [backend/app/prompts.py:25-27]() |
| File Structure Analysis | Examines top-level directories and patterns | [backend/app/prompts.py:29-32]() |
| README Integration | Extracts architecture and dependency information | [backend/app/prompts.py:34-36]() |
| Component Identification | Identifies main system components and services | [backend/app/prompts.py:40-43]() |
| Architectural Patterns | Highlights MVC, microservices, and other patterns | [backend/app/prompts.py:42-43]() |

The prompt emphasizes creating detailed explanations that capture essential architectural elements while avoiding overthinking, as specified in [backend/app/prompts.py:55]().

Sources: [backend/app/prompts.py:16-58]()

## Stage 2: Component Mapping

The second stage uses `SYSTEM_SECOND_PROMPT` to map system components identified in Stage 1 to their corresponding files and directories in the repository.

### Stage 2 Process

```mermaid
flowchart TD
    subgraph "Input Processing"
        ExplanationInput["System Design Explanation"]
        FileTreeInput2["Repository File Tree"]
    end
    
    subgraph "Mapping Analysis"
        ComponentExtraction["Extract Key Components from Explanation"]
        PathAnalysis["Analyze File/Directory Paths"]
        CorrespondenceAnalysis["Identify Component-to-Path Correspondences"]
        ValidationCheck["Validate Mappings Against File Tree"]
    end
    
    subgraph "Output Generation"
        ComponentMapping["component_mapping XML Output"]
        PathList["Component Name to File/Directory Path List"]
    end
    
    ExplanationInput --> ComponentExtraction
    FileTreeInput2 --> PathAnalysis
    ComponentExtraction --> CorrespondenceAnalysis
    PathAnalysis --> CorrespondenceAnalysis
    CorrespondenceAnalysis --> ValidationCheck
    ValidationCheck --> ComponentMapping
    ComponentMapping --> PathList
```

### Mapping Guidelines

The prompt follows specific guidelines for accurate component mapping:

- **Focus on Major Components**: Only maps components explicitly described in the system design explanation
- **Precise Path Matching**: Uses exact file and directory paths from the provided file tree
- **Selective Inclusion**: Components without clear corresponding paths are omitted rather than guessed
- **Both Files and Directories**: Includes both specific files and entire directories when relevant

The mapping output format is structured as numbered list entries within `<component_mapping>` tags, as defined in [backend/app/prompts.py:84-88]().

Sources: [backend/app/prompts.py:67-91]()

## Stage 3: Diagram Generation

The final stage uses `SYSTEM_THIRD_PROMPT` to generate the actual Mermaid.js diagram code based on the explanation and component mappings from previous stages.

### Stage 3 Process

```mermaid
flowchart TD
    subgraph "Input Processing"
        ExplanationInput3["System Design Explanation"]
        ComponentMapInput["Component Mapping Data"]
    end
    
    subgraph "Diagram Design"
        ComponentAnalysis["Analyze Components & Relationships"]
        DiagramTypeSelection["Select Appropriate Mermaid Diagram Type"]
        LayoutPlanning["Plan Vertical Layout Structure"]
        ShapeSelection["Choose Appropriate Shapes for Components"]
    end
    
    subgraph "Code Generation"
        MermaidCodeGeneration["Generate Mermaid.js Syntax"]
        ClickEventIntegration["Add Click Events for Mapped Components"]
        StyleApplication["Apply Color Coding and Styling"]
        SyntaxValidation["Ensure Valid Mermaid Syntax"]
    end
    
    subgraph "Output"
        ValidMermaidCode["Valid Mermaid.js Diagram Code"]
    end
    
    ExplanationInput3 --> ComponentAnalysis
    ComponentMapInput --> ComponentAnalysis
    ComponentAnalysis --> DiagramTypeSelection
    DiagramTypeSelection --> LayoutPlanning
    LayoutPlanning --> ShapeSelection
    ShapeSelection --> MermaidCodeGeneration
    ComponentMapInput --> ClickEventIntegration
    MermaidCodeGeneration --> ClickEventIntegration
    ClickEventIntegration --> StyleApplication
    StyleApplication --> SyntaxValidation
    SyntaxValidation --> ValidMermaidCode
```

### Critical Implementation Details

| Aspect | Requirement | Implementation |
|--------|-------------|----------------|
| Layout Orientation | Vertical layout preferred | [backend/app/prompts.py:133]() |
| Click Events | Include interactive file/directory links | [backend/app/prompts.py:135-144]() |
| Path Format | Relative paths only, no URLs | [backend/app/prompts.py:136-139]() |
| Color Coding | Mandatory styling for visual clarity | [backend/app/prompts.py:190]() |
| Syntax Validation | Strict adherence to Mermaid.js syntax rules | [backend/app/prompts.py:189-194]() |

### Syntax Error Prevention

The prompt includes specific syntax rules to prevent common Mermaid.js errors:

- **Special Character Handling**: All strings with special characters must be quoted
- **Subgraph Styling**: Class styles cannot be applied directly to subgraph declarations
- **Relationship Labels**: No spaces allowed in relationship label names
- **Subgraph Aliases**: Subgraphs cannot have aliases like nodes

Sources: [backend/app/prompts.py:107-195]()

## Additional Prompt Instructions

### Custom Instructions Support

The `ADDITIONAL_SYSTEM_INSTRUCTIONS_PROMPT` enables users to provide custom instructions that are integrated with the main diagram generation process.

```mermaid
flowchart LR
    UserInstructions["Custom User Instructions"]
    ValidationCheck["Instruction Validation"]
    Integration["Integration with Stage 3"]
    BadInstructions["BAD_INSTRUCTIONS Response"]
    ModifiedGeneration["Modified Diagram Generation"]
    
    UserInstructions --> ValidationCheck
    ValidationCheck -->|"Invalid/Unclear"| BadInstructions
    ValidationCheck -->|"Valid"| Integration
    Integration --> ModifiedGeneration
```

The system validates instructions for relevance and clarity, responding with `"BAD_INSTRUCTIONS"` for invalid requests as specified in [backend/app/prompts.py:203]().

### Diagram Modification Support

The `SYSTEM_MODIFY_PROMPT` handles post-generation diagram modifications based on user instructions.

```mermaid
flowchart TD
    subgraph "Modification Input"
        ExistingDiagram["Original Mermaid Diagram"]
        OriginalExplanation["Original System Explanation"]  
        ModifyInstructions["User Modification Instructions"]
    end
    
    subgraph "Modification Process"
        InstructionValidation["Validate Modification Instructions"]
        DiagramAnalysis["Analyze Existing Diagram Structure"]
        ClickEventPreservation["Preserve Existing Click Events"]
        CodeModification["Apply Requested Modifications"]
    end
    
    subgraph "Output"
        ModifiedDiagram["Modified Mermaid.js Code"]
        BadInstructionsResponse["BAD_INSTRUCTIONS Response"]
    end
    
    ExistingDiagram --> DiagramAnalysis
    OriginalExplanation --> DiagramAnalysis
    ModifyInstructions --> InstructionValidation
    InstructionValidation -->|"Valid"| CodeModification
    InstructionValidation -->|"Invalid"| BadInstructionsResponse
    DiagramAnalysis --> CodeModification
    DiagramAnalysis --> ClickEventPreservation
    ClickEventPreservation --> ModifiedDiagram
    CodeModification --> ModifiedDiagram
```

The modification system prioritizes user instructions while preserving existing click events and maintaining diagram functionality, as outlined in [backend/app/prompts.py:213]().

Sources: [backend/app/prompts.py:202-215]()

## Integration with Backend Services

The prompt engineering system integrates with the broader backend architecture through specific API endpoints and AI services.

### Service Integration Flow

```mermaid
flowchart TD
    subgraph "API Layer"
        GenerateEndpoint["/generate/stream"]
        ModifyEndpoint["/modify"]
    end
    
    subgraph "Prompt System"
        SYSTEM_FIRST_PROMPT["SYSTEM_FIRST_PROMPT"]
        SYSTEM_SECOND_PROMPT["SYSTEM_SECOND_PROMPT"]
        SYSTEM_THIRD_PROMPT["SYSTEM_THIRD_PROMPT"]
        ADDITIONAL_SYSTEM_INSTRUCTIONS_PROMPT["ADDITIONAL_SYSTEM_INSTRUCTIONS_PROMPT"]
        SYSTEM_MODIFY_PROMPT["SYSTEM_MODIFY_PROMPT"]
    end
    
    subgraph "AI Services"
        OpenAI_o4["OpenAI o4-mini"]
        OpenAI_o1["OpenAI o1-mini"]
    end
    
    subgraph "Data Sources"
        GitHubService["GitHub Service"]
        DatabaseCache["PostgreSQL Cache"]
    end
    
    GenerateEndpoint --> SYSTEM_FIRST_PROMPT
    GenerateEndpoint --> SYSTEM_SECOND_PROMPT
    GenerateEndpoint --> SYSTEM_THIRD_PROMPT
    GenerateEndpoint --> ADDITIONAL_SYSTEM_INSTRUCTIONS_PROMPT
    
    ModifyEndpoint --> SYSTEM_MODIFY_PROMPT
    
    SYSTEM_FIRST_PROMPT --> OpenAI_o4
    SYSTEM_SECOND_PROMPT --> OpenAI_o4
    SYSTEM_THIRD_PROMPT --> OpenAI_o4
    ADDITIONAL_SYSTEM_INSTRUCTIONS_PROMPT --> OpenAI_o4
    SYSTEM_MODIFY_PROMPT --> OpenAI_o1
    
    GitHubService --> SYSTEM_FIRST_PROMPT
    GitHubService --> SYSTEM_SECOND_PROMPT
    
    OpenAI_o4 --> DatabaseCache
    OpenAI_o1 --> DatabaseCache
```

The prompts are designed to work with specific AI models, with the main generation pipeline using `o4-mini` and modification tasks using `o1-mini` for enhanced reasoning capabilities.

Sources: [backend/app/prompts.py:1-216]()

---

# Page: Modify API Endpoint

# Modify API Endpoint

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/routers/modify.py](backend/app/routers/modify.py)
- [backend/app/services/o1_mini_openai_service.py](backend/app/services/o1_mini_openai_service.py)

</details>



## Purpose and Scope

The Modify API Endpoint provides functionality for modifying existing Mermaid diagrams based on user instructions. This endpoint receives a current diagram and natural language modification instructions, then uses AI to generate an updated diagram that incorporates the requested changes. The system leverages OpenAI's o1-mini model to understand diagram modifications and generate updated Mermaid code.

For information about the initial diagram generation process, see [Generate API Endpoint](#2.2). For details about the AI prompt engineering used in modifications, see [Prompt Engineering System](#2.3).

## API Endpoint Overview

The modify endpoint is implemented as a FastAPI router located at `/modify` and accepts POST requests with modification instructions and the current diagram state.

### Endpoint Definition

```mermaid
graph TB
    subgraph "Modify Router"
        endpoint["/modify POST endpoint"]
        model["ModifyRequest Model"]
        validation["Request Validation"]
        service["OpenAI O1 Service"]
        response["JSON Response"]
    end
    
    endpoint --> model
    model --> validation
    validation --> service
    service --> response
    
    model --> instructions["instructions: str"]
    model --> current_diagram["current_diagram: str"]
    model --> repo["repo: str"]
    model --> username["username: str"]
    model --> explanation["explanation: str"]
```

**Sources:** [backend/app/routers/modify.py:24-30](), [backend/app/routers/modify.py:32-34]()

### Request Model Structure

The `ModifyRequest` model defines the required data structure for diagram modification requests:

| Field | Type | Purpose |
|-------|------|---------|
| `instructions` | `str` | Natural language modification instructions |
| `current_diagram` | `str` | Current Mermaid diagram code |
| `repo` | `str` | Repository name |
| `username` | `str` | GitHub username |
| `explanation` | `str` | Original diagram explanation |

**Sources:** [backend/app/routers/modify.py:24-30]()

## Request Processing Flow

The modify endpoint follows a structured processing pipeline that validates input, applies business rules, and generates modified diagrams through AI processing.

```mermaid
sequenceDiagram
    participant Client
    participant ModifyRouter as "modify.py"
    participant ModifyRequest as "ModifyRequest"
    participant O1Service as "OpenAIO1Service"
    participant OpenAI as "OpenAI o1-mini API"
    
    Client->>ModifyRouter: "POST /modify"
    ModifyRouter->>ModifyRequest: "Parse request body"
    ModifyRequest-->>ModifyRouter: "Validated data"
    
    ModifyRouter->>ModifyRouter: "Validate instructions length"
    ModifyRouter->>ModifyRouter: "Check example repo restrictions"
    
    ModifyRouter->>O1Service: "call_o1_api()"
    O1Service->>OpenAI: "API request with SYSTEM_MODIFY_PROMPT"
    OpenAI-->>O1Service: "Modified Mermaid code"
    O1Service-->>ModifyRouter: "Modified diagram"
    
    ModifyRouter->>ModifyRouter: "Check for BAD_INSTRUCTIONS"
    ModifyRouter-->>Client: "JSON response with diagram"
```

**Sources:** [backend/app/routers/modify.py:34-82](), [backend/app/services/o1_mini_openai_service.py:21-68]()

## Validation and Business Rules

The endpoint implements several validation layers and business rules to ensure request quality and system integrity.

### Input Validation

```mermaid
graph TD
    subgraph "Validation Pipeline"
        request["Incoming Request"]
        check1["Check instructions not empty"]
        check2["Check current_diagram not empty"]
        check3["Check instructions length ≤ 1000 chars"]
        check4["Check diagram length ≤ 100,000 chars"]
        check5["Check repo not in example list"]
        process["Process with AI"]
        error["Return error response"]
    end
    
    request --> check1
    check1 -->|"Pass"| check2
    check1 -->|"Fail"| error
    check2 -->|"Pass"| check3
    check2 -->|"Fail"| error
    check3 -->|"Pass"| check4
    check3 -->|"Fail"| error
    check4 -->|"Pass"| check5
    check4 -->|"Fail"| error
    check5 -->|"Pass"| process
    check5 -->|"Fail"| error
```

**Sources:** [backend/app/routers/modify.py:36-52]()

### Example Repository Protection

The system prevents modification of example repositories to maintain their integrity for demonstration purposes:

- `fastapi`
- `streamlit` 
- `flask`
- `api-analytics`
- `monkeytype`

**Sources:** [backend/app/routers/modify.py:44-52]()

## AI Integration Architecture

The modify endpoint integrates with OpenAI's o1-mini model through a dedicated service wrapper that handles API communication and response processing.

```mermaid
graph TB
    subgraph "AI Processing Layer"
        router["ModifyRouter"]
        service["OpenAIO1Service"]
        prompt["SYSTEM_MODIFY_PROMPT"]
        formatter["format_user_message()"]
        client["OpenAI Client"]
    end
    
    subgraph "Data Flow"
        input_data["Input Data"]
        user_msg["Formatted User Message"]
        api_request["API Request"]
        response["AI Response"]
        validation["Response Validation"]
        output["Modified Diagram"]
    end
    
    router --> service
    service --> prompt
    service --> formatter
    service --> client
    
    input_data --> formatter
    formatter --> user_msg
    prompt --> api_request
    user_msg --> api_request
    client --> api_request
    api_request --> response
    response --> validation
    validation --> output
```

**Sources:** [backend/app/routers/modify.py:62-69](), [backend/app/services/o1_mini_openai_service.py:21-68]()

### OpenAI Service Integration

The `OpenAIO1Service` class provides the interface to OpenAI's o1-mini model with the following capabilities:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `call_o1_api()` | Non-streaming API call | `system_prompt`, `data`, `api_key` |
| `call_o1_api_stream()` | Streaming API call | `system_prompt`, `data`, `api_key` |
| `count_tokens()` | Token counting | `prompt` |

The service supports both default and custom API keys for flexibility in different usage scenarios.

**Sources:** [backend/app/services/o1_mini_openai_service.py:13-173]()

## Error Handling and Response Management

The modify endpoint implements comprehensive error handling to manage various failure scenarios and provide meaningful feedback to clients.

### Error Categories

```mermaid
graph TD
    subgraph "Error Handling"
        request["API Request"]
        validation_error["Validation Errors"]
        rate_limit["Rate Limit Errors"]
        ai_error["AI Processing Errors"]
        general_error["General Exceptions"]
        
        response_validation["Response Validation"]
        bad_instructions["BAD_INSTRUCTIONS Check"]
        
        success["Success Response"]
        error_response["Error Response"]
    end
    
    request --> validation_error
    request --> rate_limit
    request --> ai_error
    request --> general_error
    request --> response_validation
    
    response_validation --> bad_instructions
    bad_instructions --> success
    bad_instructions --> error_response
    
    validation_error --> error_response
    rate_limit --> error_response
    ai_error --> error_response
    general_error --> error_response
```

**Sources:** [backend/app/routers/modify.py:71-82]()

### Response Validation

The system validates AI responses for quality and appropriateness:

- **BAD_INSTRUCTIONS Detection**: If the AI determines that user instructions are unclear or invalid, it returns a response containing "BAD_INSTRUCTIONS", which triggers a user-friendly error message.
- **Rate Limit Handling**: Anthropic rate limit errors are caught and converted to HTTP 429 responses with appropriate messaging.

**Sources:** [backend/app/routers/modify.py:71-80]()

## Service Dependencies and Configuration

The modify endpoint relies on several key dependencies and configuration elements for proper operation.

### Dependency Injection

```mermaid
graph TB
    subgraph "Service Dependencies"
        router["ModifyRouter"]
        o1_service["OpenAIO1Service instance"]
        prompts["SYSTEM_MODIFY_PROMPT"]
        dotenv["Environment Variables"]
        openai_client["OpenAI Client"]
    end
    
    subgraph "Configuration"
        api_key["OPENAI_API_KEY"]
        rate_limits["Rate Limiting (commented)"]
        model_config["o1-mini Model Config"]
    end
    
    router --> o1_service
    router --> prompts
    o1_service --> openai_client
    dotenv --> api_key
    api_key --> openai_client
    model_config --> openai_client
```

**Sources:** [backend/app/routers/modify.py:1-18](), [backend/app/services/o1_mini_openai_service.py:13-19]()

### Environment Configuration

The system requires proper environment configuration for OpenAI API access:

- `OPENAI_API_KEY`: Required for API authentication
- Rate limiting configuration (currently commented out)
- Model-specific parameters (temperature: 0.2, max_completion_tokens: 12000)

**Sources:** [backend/app/routers/modify.py:12](), [backend/app/services/o1_mini_openai_service.py:10](), [backend/app/services/o1_mini_openai_service.py:49-57]()

---

# Page: GitHub Integration Service

# GitHub Integration Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/core/limiter.py](backend/app/core/limiter.py)
- [backend/app/services/github_service.py](backend/app/services/github_service.py)
- [backend/requirements.txt](backend/requirements.txt)

</details>



This document covers the GitHub Integration Service, which provides a unified interface for fetching repository data from GitHub's API. The service handles authentication, repository validation, file tree extraction, and README content retrieval for diagram generation workflows.

For information about how this service integrates with diagram generation, see [Generate API Endpoint](#2.2). For details about AI processing of the fetched data, see [Prompt Engineering System](#2.3).

## Service Architecture

The `GitHubService` class serves as the primary interface for all GitHub API interactions. It supports multiple authentication methods and provides filtered repository data extraction optimized for code analysis workflows.

```mermaid
classDiagram
    class GitHubService {
        -client_id: str
        -private_key: str  
        -installation_id: str
        -github_token: str
        -access_token: str
        -token_expires_at: datetime
        +__init__(pat: str | None)
        +get_default_branch(username: str, repo: str): str
        +get_github_file_paths_as_list(username: str, repo: str): str
        +get_github_readme(username: str, repo: str): str
        -_generate_jwt(): str
        -_get_installation_token(): str
        -_get_headers(): dict
        -_check_repository_exists(username: str, repo: str): void
    }
    
    class GitHubAPI {
        +"/repos/{owner}/{repo}"
        +"/repos/{owner}/{repo}/git/trees/{sha}"
        +"/repos/{owner}/{repo}/readme"
        +"/app/installations/{id}/access_tokens"
    }
    
    GitHubService --> GitHubAPI : "HTTP requests"
    
    note for GitHubService : "Handles authentication,\nrate limiting, and\ndata filtering"
```

Sources: [backend/app/services/github_service.py:11-235]()

## Authentication System

The service implements a hierarchical authentication strategy that prioritizes different credential types based on availability and access requirements.

### Authentication Priority Flow

```mermaid
flowchart TD
    Start["GitHubService.__init__(pat)"] --> CheckPAT{"PAT provided\nor in env?"}
    
    CheckPAT -->|Yes| UsePAT["Use Personal Access Token\nself.github_token = pat"]
    CheckPAT -->|No| CheckApp{"GitHub App credentials\navailable?"}
    
    CheckApp -->|Yes| UseApp["Use GitHub App Authentication\n_generate_jwt() -> _get_installation_token()"]
    CheckApp -->|No| UseUnauth["Unauthenticated requests\n60 requests/hour limit\nPrint warning"]
    
    UsePAT --> Headers["_get_headers()\nAuthorization: token {pat}"]
    UseApp --> Headers["_get_headers()\nAuthorization: Bearer {install_token}"]
    UseUnauth --> Headers["_get_headers()\nAccept: application/vnd.github+json"]
    
    Headers --> APICall["GitHub API Request"]
    
    UseApp --> JWTFlow["_generate_jwt()\nPayload: iat, exp, iss\nAlgorithm: RS256"]
    JWTFlow --> InstallToken["_get_installation_token()\nPOST /app/installations/{id}/access_tokens\nCache for 1 hour"]
```

Sources: [backend/app/services/github_service.py:12-31](), [backend/app/services/github_service.py:34-85]()

### JWT Token Management

The GitHub App authentication uses JWT tokens with automatic renewal:

| Component | Implementation | Cache Duration |
|-----------|----------------|----------------|
| JWT Generation | `_generate_jwt()` | 10 minutes |
| Installation Token | `_get_installation_token()` | 1 hour |
| Token Caching | `self.access_token` + `self.token_expires_at` | Until expiry |

Sources: [backend/app/services/github_service.py:34-62]()

## Repository Data Fetching

The service provides two primary data extraction methods optimized for code analysis: file tree extraction and README content retrieval.

### File Tree Extraction Workflow

```mermaid
sequenceDiagram
    participant Client
    participant GitHubService as "GitHubService"
    participant GitHubAPI as "GitHub API"
    participant Filter as "should_include_file()"
    
    Client->>GitHubService: get_github_file_paths_as_list(username, repo)
    GitHubService->>GitHubService: get_default_branch(username, repo)
    GitHubService->>GitHubAPI: GET /repos/{user}/{repo}
    GitHubAPI-->>GitHubService: {"default_branch": "main"}
    
    GitHubService->>GitHubAPI: GET /repos/{user}/{repo}/git/trees/{branch}?recursive=1
    GitHubAPI-->>GitHubService: {"tree": [{"path": "file1.py"}, ...]}
    
    loop For each file in tree
        GitHubService->>Filter: should_include_file(item["path"])
        Filter-->>GitHubService: boolean (include/exclude)
    end
    
    GitHubService-->>Client: "file1.py\nfile2.js\n..."
    
    Note over GitHubService: Fallback to "main", "master" if default_branch fails
```

Sources: [backend/app/services/github_service.py:110-200](), [backend/app/services/github_service.py:101-108]()

### File Filtering Logic

The `should_include_file()` function implements comprehensive filtering to exclude non-essential files:

| Category | Excluded Patterns | Purpose |
|----------|------------------|---------|
| Dependencies | `node_modules/`, `vendor/`, `venv/` | Skip package directories |
| Compiled Files | `.min.`, `.pyc`, `.class`, `.dll` | Exclude build artifacts |
| Assets | `.jpg`, `.png`, `.svg`, `.ttf` | Skip media files |
| Cache/Temp | `__pycache__/`, `.cache/`, `.tmp/` | Exclude temporary data |
| Tooling | `.vscode/`, `.idea/`, `yarn.lock` | Skip IDE/tool configs |

Sources: [backend/app/services/github_service.py:123-161]()

### README Content Retrieval

```mermaid
flowchart TD
    Start["get_github_readme(username, repo)"] --> CheckExists["_check_repository_exists()"]
    CheckExists --> RepoAPI["GET /repos/{user}/{repo}"]
    
    RepoAPI -->|404| RepoNotFound["raise ValueError('Repository not found')"]
    RepoAPI -->|200| GetReadme["GET /repos/{user}/{repo}/readme"]
    
    GetReadme -->|404| NoReadme["raise ValueError('No README found')"]
    GetReadme -->|200| ParseResponse["data = response.json()"]
    
    ParseResponse --> FetchContent["GET data['download_url']"]
    FetchContent --> ReturnContent["return readme_content"]
```

Sources: [backend/app/services/github_service.py:202-234](), [backend/app/services/github_service.py:87-99]()

## Integration Points

The GitHub Integration Service connects with multiple backend components in the diagram generation pipeline:

```mermaid
graph TB
    subgraph "Generate API Endpoint"
        GenerateRouter["GenerateRouter\n/generate/stream"]
    end
    
    subgraph "GitHub Integration Service"
        GitHubService["GitHubService"]
        AuthMethods["Authentication Methods\n• GitHub App (JWT)\n• Personal Access Token\n• Unauthenticated"]
        DataMethods["Data Extraction Methods\n• get_github_file_paths_as_list()\n• get_github_readme()\n• get_default_branch()"]
    end
    
    subgraph "External APIs"
        GitHubAPI["GitHub REST API\n• /repos/{owner}/{repo}\n• /git/trees/{sha}\n• /readme"]
    end
    
    subgraph "Prompt Engineering System"
        PromptSystem["3-Stage AI Pipeline"]
    end
    
    GenerateRouter --> GitHubService
    GitHubService --> AuthMethods
    GitHubService --> DataMethods
    DataMethods --> GitHubAPI
    GitHubService --> PromptSystem
    
    GitHubService -.->|"File tree +\nREADME content"| PromptSystem
```

Sources: [backend/app/services/github_service.py:11-235]()

## Error Handling and Rate Limiting

The service implements comprehensive error handling for common GitHub API scenarios:

| Error Condition | HTTP Status | Service Response |
|-----------------|-------------|------------------|
| Repository Not Found | 404 | `ValueError("Repository not found.")` |
| No README | 404 | `ValueError("No README found for the specified repository.")` |
| Private Repository (no auth) | 403/404 | `ValueError("Could not fetch repository file tree...")` |
| API Rate Limit | 403 | Passes through GitHub's rate limit response |
| Invalid Credentials | 401 | Passes through authentication error |

### Rate Limiting Strategy

The service warns users about rate limiting when using unauthenticated requests:

```python
# Warning displayed when no credentials are provided
"Warning: No GitHub credentials provided. Using unauthenticated requests with rate limit of 60 requests/hour."
```

Authenticated requests provide higher rate limits:
- **Personal Access Token**: 5,000 requests/hour
- **GitHub App**: 5,000 requests/hour per installation

Sources: [backend/app/services/github_service.py:22-28](), [backend/app/services/github_service.py:94-99](), [backend/app/services/github_service.py:198-200](), [backend/app/services/github_service.py:224-230]()

---

# Page: AI Service Integrations

# AI Service Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/summary.mdc](.cursor/rules/summary.mdc)
- [backend/app/routers/modify.py](backend/app/routers/modify.py)
- [backend/app/services/o1_mini_openai_service.py](backend/app/services/o1_mini_openai_service.py)
- [backend/app/services/o3_mini_openai_service.py](backend/app/services/o3_mini_openai_service.py)
- [src/components/mermaid-diagram.tsx](src/components/mermaid-diagram.tsx)

</details>



This document covers the OpenAI API service integrations that power GitDiagram's AI-driven diagram generation and modification capabilities. These services provide wrapper classes around different OpenAI models with standardized interfaces for authentication, streaming, and token counting.

For information about the prompt engineering system that uses these services, see [Prompt Engineering System](#2.3). For details about how these services are used in the API endpoints, see [Generate API Endpoint](#2.2) and [Modify API Endpoint](#2.4).

## Service Architecture Overview

GitDiagram integrates with three OpenAI models through dedicated service classes, each optimized for specific use cases in the diagram generation pipeline.

**AI Service Integration Architecture**
```mermaid
graph TB
    subgraph "AI Service Layer"
        O4Service[OpenAIO4Service<br/>"Primary Generation Model"]
        O3Service[OpenAIo3Service<br/>"Advanced Processing Model"] 
        O1Service[OpenAIO1Service<br/>"Modification Specialist"]
    end
    
    subgraph "Common Functionality"
        AuthHandler["API Key Management<br/>default_client + custom keys"]
        TokenCounter["Token Counting<br/>tiktoken o200k_base encoder"]
        StreamHandler["Streaming Support<br/>aiohttp + Server-Sent Events"]
        ErrorHandler["Error Management<br/>Exception handling + logging"]
    end
    
    subgraph "API Integration Points"
        GenerateEndpoint["/generate/stream<br/>3-Stage Pipeline"]
        ModifyEndpoint["/modify<br/>Diagram Updates"]
        CostEndpoint["/generate/cost<br/>Token Estimation"]
    end
    
    subgraph "External API"
        OpenAIAPI["OpenAI API<br/>chat/completions endpoint"]
    end
    
    %% Service to functionality connections
    O4Service --> AuthHandler
    O3Service --> AuthHandler  
    O1Service --> AuthHandler
    
    O4Service --> TokenCounter
    O3Service --> TokenCounter
    O1Service --> TokenCounter
    
    O4Service --> StreamHandler
    O3Service --> StreamHandler
    O1Service --> StreamHandler
    
    %% Endpoint integrations
    GenerateEndpoint --> O4Service
    GenerateEndpoint --> O3Service
    ModifyEndpoint --> O1Service
    CostEndpoint --> O4Service
    
    %% External API calls
    O4Service --> OpenAIAPI
    O3Service --> OpenAIAPI
    O1Service --> OpenAIAPI
```

Sources: [backend/app/services/o3_mini_openai_service.py:13-187](), [backend/app/services/o1_mini_openai_service.py:13-173](), [backend/app/routers/modify.py:17-18]()

## Service Implementations

### OpenAI o3-mini Service

The `OpenAIo3Service` class provides integration with OpenAI's o3-mini model, featuring advanced reasoning capabilities with configurable effort levels.

| Method | Purpose | Parameters |
|--------|---------|------------|
| `call_o3_api` | Non-streaming API call | `system_prompt`, `data`, `api_key`, `reasoning_effort` |
| `call_o3_api_stream` | Streaming API call | `system_prompt`, `data`, `api_key`, `reasoning_effort` |
| `count_tokens` | Token estimation | `prompt` |

**Key Features:**
- **Reasoning Effort Control**: Supports `"low"`, `"medium"`, `"high"` reasoning effort levels [backend/app/services/o3_mini_openai_service.py:26-27]()
- **Dual Message Format**: Uses separate system and user messages for proper o3-mini integration [backend/app/services/o3_mini_openai_service.py:119-122]()
- **Streaming Support**: Implements async streaming with `aiohttp` for real-time responses [backend/app/services/o3_mini_openai_service.py:129-173]()

Sources: [backend/app/services/o3_mini_openai_service.py:13-187]()

### OpenAI o1-mini Service  

The `OpenAIO1Service` class integrates with OpenAI's o1-mini model, specifically optimized for diagram modification tasks.

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `call_o1_api` | Non-streaming modification | `str` |
| `call_o1_api_stream` | Streaming modification | `AsyncGenerator[str, None]` |
| `count_tokens` | Token counting | `int` |

**Unique o1-mini Integration Pattern:**
```python
# o1-mini requires system prompt embedded in user message
payload = {
    "model": "o1-mini", 
    "messages": [{
        "role": "user",
        "content": f"""
        <VERY_IMPORTANT_SYSTEM_INSTRUCTIONS>
        {system_prompt}
        </VERY_IMPORTANT_SYSTEM_INSTRUCTIONS>
        <USER_INSTRUCTIONS>
        {user_message}
        </USER_INSTRUCTIONS>
        """
    }]
}
```

This specialized message format accommodates o1-mini's architecture requirements [backend/app/services/o1_mini_openai_service.py:98-108]()

Sources: [backend/app/services/o1_mini_openai_service.py:13-173](), [backend/app/routers/modify.py:62-69]()

### OpenAI o4-mini Service

The primary generation service (referenced but not shown in provided files) handles the main 3-stage diagram generation pipeline. Based on the system architecture, this service follows the same pattern as o3 and o1 services but serves as the workhorse for repository analysis and initial diagram generation.

Sources: Inferred from system architecture diagrams and usage patterns

## Common Service Functionality

### Authentication Management

All AI services implement a dual authentication pattern supporting both default and custom API keys:

```python
def __init__(self):
    self.default_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Usage with custom key
client = OpenAI(api_key=api_key) if api_key else self.default_client
```

This enables users to provide their own OpenAI API keys while maintaining system defaults [backend/app/services/o3_mini_openai_service.py:14-17](), [backend/app/services/o1_mini_openai_service.py:14-17]()

### Token Counting

All services use the `o200k_base` tiktoken encoder for accurate token estimation:

```python
self.encoding = tiktoken.get_encoding("o200k_base")

def count_tokens(self, prompt: str) -> int:
    num_tokens = len(self.encoding.encode(prompt))
    return num_tokens
```

This enables cost estimation and prompt optimization [backend/app/services/o3_mini_openai_service.py:18](), [backend/app/services/o1_mini_openai_service.py:18]()

### Streaming Implementation

Services implement streaming using `aiohttp` for real-time response delivery:

**Streaming Response Flow**
```mermaid
sequenceDiagram
    participant Service as AI Service
    participant Session as aiohttp ClientSession  
    participant OpenAI as OpenAI API
    participant Generator as AsyncGenerator
    
    Service->>Session: Create HTTP session
    Service->>OpenAI: POST /chat/completions (stream=true)
    OpenAI->>Service: HTTP 200 + chunked response
    
    loop For each streaming chunk
        OpenAI->>Service: data: {"choices":[{"delta":{"content":"text"}}]}
        Service->>Generator: yield content
        Generator->>Service: Continue processing
    end
    
    OpenAI->>Service: data: [DONE]
    Service->>Session: Close session
```

The streaming implementation handles JSON parsing, error recovery, and connection management [backend/app/services/o3_mini_openai_service.py:129-173]()

Sources: [backend/app/services/o3_mini_openai_service.py:72-173](), [backend/app/services/o1_mini_openai_service.py:70-159]()

## Integration Patterns

### Modify Endpoint Integration

The modify endpoint demonstrates typical AI service integration patterns:

```python
# Service initialization
o1_service = OpenAIO1Service()

# API call with error handling
modified_mermaid_code = o1_service.call_o1_api(
    system_prompt=SYSTEM_MODIFY_PROMPT,
    data={
        "instructions": body.instructions,
        "explanation": body.explanation, 
        "diagram": body.current_diagram,
    },
)
```

**Error Handling Pattern:**
- Input validation for prompt length limits [backend/app/routers/modify.py:37-42]()
- Rate limit detection and user-friendly error messages [backend/app/routers/modify.py:76-80]()
- Response validation for special error markers [backend/app/routers/modify.py:72-73]()

Sources: [backend/app/routers/modify.py:17-82]()

### Custom API Key Support

Services support user-provided API keys throughout the request flow, enabling:
- **Personal API quotas**: Users can use their own OpenAI credits
- **Rate limit bypass**: Avoid shared system rate limits  
- **Model access**: Access to models not available on system account

The pattern is consistent across all services with fallback to system defaults when no custom key is provided.

Sources: [backend/app/services/o3_mini_openai_service.py:25](), [backend/app/services/o1_mini_openai_service.py:25]()

---

# Page: Frontend System

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [next.config.js](next.config.js)
- [public/og-image.png](public/og-image.png)
- [src/app/layout.tsx](src/app/layout.tsx)
- [src/app/providers.tsx](src/app/providers.tsx)

</details>



## Purpose and Overview

The Frontend System of GitDiagram is a Next.js application responsible for providing the user interface that allows users to transform GitHub repositories into interactive diagrams. This document explains the architecture, components, and functionality of the frontend system that enables users to input repository URLs, view and interact with generated diagrams, and customize their experience.

For information about how the backend generates these diagrams, see [Backend System](#2).

## Architecture Overview

The GitDiagram frontend is built using Next.js 14 with the App Router, featuring React Server Components, client-side hooks for state management, and PostHog analytics integration. The architecture employs a component-based design that separates UI presentation, data handling, and analytics tracking.

**Frontend Architecture Diagram**
```mermaid
graph TD
    subgraph "Next.js App Router Structure"
        RootLayout["RootLayout"]
        CSPostHogProvider["CSPostHogProvider"]
        HomePage["HomePage (/)"]
        RepoPage["RepoPage (/[username]/[repo])"]
    end
    
    subgraph "Core UI Components"
        Header["Header"]
        Footer["Footer"]
        MainCard["MainCard"]
        MermaidChart["MermaidChart"]
        Loading["Loading"]
        Toaster["Toaster"]
    end
    
    subgraph "State Management Hooks"
        useDiagram["useDiagram"]
        useStarReminder["useStarReminder"]
    end
    
    subgraph "External Services"
        PostHogAnalytics["PostHog Analytics"]
        BackendAPI["FastAPI Backend"]
        GitHubAPI["GitHub API"]
    end
    
    RootLayout --> CSPostHogProvider
    RootLayout --> Header
    RootLayout --> Footer
    RootLayout --> Toaster
    CSPostHogProvider --> PostHogAnalytics
    
    HomePage --> MainCard
    RepoPage --> MainCard
    RepoPage --> MermaidChart
    RepoPage --> Loading
    RepoPage --> useDiagram
    RepoPage --> useStarReminder
    
    useDiagram --> BackendAPI
    useStarReminder --> GitHubAPI
```

Sources: [src/app/layout.tsx:1-90](), [src/app/providers.tsx:1-26](), [next.config.js:1-30]()

## Page Structure

The frontend consists of two main pages:

### 1. Home Page

Serves as the entry point for users, featuring:
- A hero section with the application name and description
- A main card component for entering repository details
- Brief explanation of the application's functionality

```mermaid
graph TD
    HomePage["HomePage (/)"]
    Hero["Hero Component"]
    MainCard["MainCard Component"]
    
    HomePage --> Hero
    HomePage --> MainCard
```

Sources: [src/app/page.tsx:1-27](), [src/components/hero.tsx:1-54]()

### 2. Repository Page

Displays the generated diagram for a specific repository, including:
- Repository information and customization options
- Loading state with progress indicators
- Interactive diagram visualization
- Error handling for various scenarios

```mermaid
graph TD
    RepoPage["RepoPage (/[username]/[repo])"]
    MainCard["MainCard (customization)"]
    Loading["Loading (progress indicators)"]
    MermaidChart["MermaidChart (diagram display)"]
    ApiKeyDialog["ApiKeyDialog (API key management)"]
    UseDiagram["useDiagram (state & API)"]
    
    RepoPage --> UseDiagram
    RepoPage --> MainCard
    RepoPage --> |"if loading"| Loading
    RepoPage --> |"if diagram available"| MermaidChart
    RepoPage --> |"if API key needed"| ApiKeyDialog
```

Sources: [src/app/[username]/[repo]/page.tsx:1-90]()

## Component Architecture

The frontend is composed of several key components that handle different aspects of the user interface:

### 1. Main Card Component

The `MainCard` component serves as the central input interface for repository information:

- On the home page: Acts as a search form for entering repository details
- On the repository page: Shows current repository and provides customization options
- Handles repository submission, regeneration requests, and diagram customization

```mermaid
sequenceDiagram
    participant User
    participant MainCard as "MainCard Component"
    participant RepoPage as "Repository Page"
    participant UseDiagram as "useDiagram Hook"
    participant Backend as "Backend API"
    
    User->>MainCard: Enter repository URL
    MainCard->>RepoPage: Navigate to repo page
    RepoPage->>UseDiagram: Initialize with repo details
    UseDiagram->>Backend: Request diagram generation
    Backend-->>UseDiagram: Stream diagram data
    UseDiagram-->>RepoPage: Update state with diagram
    RepoPage-->>User: Display diagram
    
    User->>MainCard: Request modification
    MainCard->>UseDiagram: Call handleModify()
    UseDiagram->>Backend: Request diagram modification
    Backend-->>UseDiagram: Return updated diagram
    UseDiagram-->>RepoPage: Update state
    RepoPage-->>User: Display updated diagram
```

Sources: [src/app/[username]/[repo]/page.tsx:37-54]()

### 2. MermaidChart Component

The `MermaidChart` component is responsible for rendering the interactive diagrams:

- Renders Mermaid.js diagrams from the generated code
- Provides zooming functionality when enabled
- Enables interactive elements in the diagram for navigation

Sources: [src/app/[username]/[repo]/page.tsx:77-79]()

### 3. Loading Component

The `Loading` component displays the progress of diagram generation:

- Shows cost estimation information
- Provides real-time progress updates for each phase:
  - Explanation generation
  - Component mapping
  - Diagram generation
- Visual indicators for current generation phase

Sources: [src/app/[username]/[repo]/page.tsx:56-63]()

### 4. Application Structure and Layout

The application structure is built around Next.js App Router with integrated analytics and global state management.

**Root Layout Structure**
```mermaid
graph TD
    RootLayout["RootLayout<br/>Metadata & Font Config"]
    CSPostHogProvider["CSPostHogProvider<br/>Analytics Wrapper"]
    HTMLDocument["HTML Document<br/>GeistSans Font"]
    Body["Body<br/>Flex Layout"]
    Header["Header Component<br/>Navigation"]
    Main["Main Content<br/>Dynamic Pages"]
    Footer["Footer Component<br/>Links & Credits"]
    Toaster["Toaster<br/>sonner Notifications"]
    
    HTMLDocument --> CSPostHogProvider
    CSPostHogProvider --> Body
    Body --> Header
    Body --> Main
    Body --> Footer
    Body --> Toaster
    
    Main --> HomePage["HomePage (/)"]
    Main --> RepoPage["RepoPage (/[username]/[repo])"]
```

The `RootLayout` component configures:
- SEO metadata with comprehensive keywords and OpenGraph tags
- GeistSans font loading via `geist/font/sans`
- PostHog analytics provider wrapping all components
- Global toast notifications using `sonner`
- Responsive flex layout structure

**Analytics Integration**
The `CSPostHogProvider` component initializes PostHog analytics:
- Client-side initialization with `NEXT_PUBLIC_POSTHOG_KEY`
- Custom API host routing through `/ingest` endpoint
- Person profiles tracking enabled
- Graceful fallback when environment variables are missing

Sources: [src/app/layout.tsx:75-90](), [src/app/providers.tsx:24-26](), [next.config.js:10-24]()

## State Management and Hooks

### 1. useDiagram Hook

The `useDiagram` hook is the core state management mechanism for diagram generation:

- Manages the diagram generation state lifecycle
- Handles API communication with the backend
- Provides functions for diagram modifications and regeneration
- Manages error states and loading indicators
- Handles API key management

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Loading: Generate Diagram
    Loading --> Error: Error Occurs
    Loading --> Success: Diagram Generated
    Error --> Loading: Retry/Regenerate
    Success --> Loading: Modify/Regenerate
    Success --> [*]
    Error --> [*]
```

Sources: [src/app/[username]/[repo]/page.tsx:20-35]()

### 2. useStarReminder Hook

The `useStarReminder` hook encourages users to star the GitDiagram repository:

- Fetches the current star count from GitHub API
- Provides reminder notifications to star the project
- Manages reminder state to avoid excessive prompts

Sources: [src/app/[username]/[repo]/page.tsx:18](), [src/app/_actions/github.ts:1-31]()

## User Flow and Interaction

The frontend system supports several key user flows:

### 1. Diagram Generation Flow

```mermaid
graph TD
    A["User Enters GitHub Repository URL"] --> B["Navigate to Repository Page"]
    B --> C["useDiagram Hook Initiates API Call"]
    C --> D["Loading Component Shows Progress"]
    D --> E["Diagram Rendered by MermaidChart"]
    
    E --> F["User Interacts with Diagram"]
    F --> G["User Modifies Diagram"]
    G --> H["Loading Shows Modification Progress"]
    H --> I["Updated Diagram Displayed"]
    
    E --> J["User Exports/Copies Diagram"]
```

Sources: [src/app/[username]/[repo]/page.tsx:13-90]()

### 2. Error Handling Flow

The frontend gracefully handles various error scenarios:

- API key errors: Prompts user to enter a valid key
- Repository not found: Displays appropriate error message
- Token limit exceeded: Explains the issue and suggests solutions
- Network errors: Provides retry options

```mermaid
graph TD
    A["API Request Error"] --> B{"Error Type?"}
    
    B -->|"API Key Error"| C["Show API Key Dialog"]
    C --> D["User Enters API Key"]
    D --> E["Retry Generation"]
    
    B -->|"Repository Error"| F["Display Repository Error"]
    
    B -->|"Token Limit Error"| G["Display Token Limit Error"]
    
    B -->|"Network Error"| H["Display Network Error"]
    H --> I["Provide Retry Option"]
```

Sources: [src/app/[username]/[repo]/page.tsx:64-76]()

## Backend API Integration

The frontend communicates with the backend API to generate and modify diagrams:

### 1. Diagram Generation

- Sends repository details to the `/generate/stream` endpoint
- Uses streaming responses to show real-time progress
- Handles the three-phase diagram generation process:
  1. Generate explanation
  2. Map components to files
  3. Generate Mermaid diagram

### 2. Diagram Modification

- Sends modification instructions to the `/modify` endpoint
- Processes the modified diagram and updates the display

### 3. API Key Management

- Stores and manages user-provided API keys
- Forwards API keys to the backend for authentication

Sources: [src/app/[username]/[repo]/page.tsx:20-35]()

## Analytics and Configuration

### PostHog Analytics Integration

The frontend implements comprehensive analytics tracking through PostHog:

**PostHog Configuration Flow**
```mermaid
graph TD
    NextConfig["next.config.js<br/>Proxy Rewrites"]
    CSPostHogProvider["CSPostHogProvider<br/>Client Initialization"]
    PostHogInit["posthog.init()<br/>Browser Setup"]
    AnalyticsEndpoints["Analytics Endpoints<br/>/ingest/*"]
    
    NextConfig --> AnalyticsEndpoints
    CSPostHogProvider --> PostHogInit
    PostHogInit --> AnalyticsEndpoints
    
    AnalyticsEndpoints --> PostHogStatic["/ingest/static/*<br/>→ us-assets.i.posthog.com"]
    AnalyticsEndpoints --> PostHogAPI["/ingest/*<br/>→ us.i.posthog.com"]
    AnalyticsEndpoints --> PostHogDecide["/ingest/decide<br/>→ us.i.posthog.com/decide"]
```

**Analytics Features:**
- Client-side event tracking with `posthog-js/react`
- Person profiles tracking set to "always"
- Proxy routing to avoid CORS issues
- Environment-based initialization with fallback logging

### Next.js Configuration

The `next.config.js` implements several key features:
- React Strict Mode disabled (`reactStrictMode: false`)
- PostHog API proxy rewrites for seamless analytics
- Trailing slash redirect disabled for PostHog compatibility
- Environment validation integration

Sources: [src/app/providers.tsx:6-22](), [next.config.js:8-28](), [src/app/layout.tsx:80-86]()

## Summary

The GitDiagram Frontend System provides an intuitive, responsive interface for transforming GitHub repositories into interactive diagrams. It leverages Next.js, React hooks for state management, and seamless backend API integration to deliver a smooth user experience. The component-based architecture ensures clean separation of concerns, while the responsive design guarantees usability across various devices.

The system successfully bridges the gap between raw repository code and visual understanding, making it easier for users to comprehend complex codebases at a glance.

---

# Page: Application Structure

# Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [next.config.js](next.config.js)
- [public/og-image.png](public/og-image.png)
- [src/app/layout.tsx](src/app/layout.tsx)
- [src/app/providers.tsx](src/app/providers.tsx)

</details>



This document covers the foundational application structure of the GitDiagram frontend, including the root layout configuration, global providers, routing setup, and analytics integration. This forms the base layer that wraps all pages and components in the Next.js application.

For information about specific page components and their functionality, see [Main Pages](#3.2). For details about UI components and user interactions, see [User Interface Components](#3.5).

## Root Layout Architecture

The application structure is built around Next.js App Router conventions, with a hierarchical layout system that provides global functionality across all pages.

```mermaid
graph TB
    RootLayout["RootLayout component<br/>src/app/layout.tsx"]
    CSPostHogProvider["CSPostHogProvider<br/>src/app/providers.tsx"]
    Header["Header component<br/>~/components/header"]
    Footer["Footer component<br/>~/components/footer"]
    Toaster["Toaster component<br/>~/components/ui/sonner"]
    
    subgraph "Global Providers"
        PostHogInit["posthog.init()<br/>Client-side analytics"]
        PostHogClient["PostHogProvider<br/>React context"]
    end
    
    subgraph "Layout Structure"
        HtmlRoot["<html> root element"]
        BodyWrapper["<body> flex container"]
        MainContent["<main> content area"]
        Children["page children"]
    end
    
    RootLayout --> CSPostHogProvider
    CSPostHogProvider --> PostHogInit
    CSPostHogProvider --> PostHogClient
    
    RootLayout --> HtmlRoot
    HtmlRoot --> BodyWrapper
    BodyWrapper --> Header
    BodyWrapper --> MainContent
    BodyWrapper --> Footer
    BodyWrapper --> Toaster
    MainContent --> Children
    
    PostHogClient --> BodyWrapper
```

**Application Layout Flow**

The `RootLayout` function serves as the top-level component wrapper, establishing the global application structure with analytics, navigation, and notification systems.

Sources: [src/app/layout.tsx:75-90]()

## Provider Configuration

The application uses a custom provider setup to initialize client-side analytics and context management.

```mermaid
graph LR
    subgraph "Client-Side Initialization"
        WindowCheck["typeof window !== 'undefined'"]
        EnvCheck["process.env.NEXT_PUBLIC_POSTHOG_KEY"]
        PostHogInit["posthog.init()"]
    end
    
    subgraph "Provider Component"
        CSPostHogProvider["CSPostHogProvider"]
        PostHogProvider["PostHogProvider client={posthog}"]
        Children["React children"]
    end
    
    subgraph "Configuration"
        ApiHost["api_host: '/ingest'"]
        UiHost["ui_host: 'https://us.posthog.com'"]
        PersonProfiles["person_profiles: 'always'"]
    end
    
    WindowCheck --> EnvCheck
    EnvCheck --> PostHogInit
    PostHogInit --> ApiHost
    PostHogInit --> UiHost
    PostHogInit --> PersonProfiles
    
    CSPostHogProvider --> PostHogProvider
    PostHogProvider --> Children
```

**PostHog Analytics Setup**

| Configuration Property | Value | Purpose |
|----------------------|-------|---------|
| `api_host` | `/ingest` | Proxied analytics endpoint |
| `ui_host` | `https://us.posthog.com` | PostHog dashboard host |
| `person_profiles` | `always` | User tracking configuration |

The `CSPostHogProvider` component handles conditional initialization based on environment variables, providing graceful degradation when analytics keys are unavailable [src/app/providers.tsx:6-22]().

Sources: [src/app/providers.tsx:1-27]()

## Next.js Configuration

The application configuration includes custom rewrites for analytics proxying and development optimizations.

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `reactStrictMode` | `false` | Disabled for development |
| `skipTrailingSlashRedirect` | `true` | PostHog API compatibility |

**Proxy Rewrites for Analytics**

```mermaid
graph LR
    subgraph "Client Requests"
        IngestStatic["/ingest/static/:path*"]
        IngestPath["/ingest/:path*"]
        IngestDecide["/ingest/decide"]
    end
    
    subgraph "Upstream Destinations"
        PostHogAssets["https://us-assets.i.posthog.com/static/:path*"]
        PostHogAPI["https://us.i.posthog.com/:path*"]
        PostHogDecide["https://us.i.posthog.com/decide"]
    end
    
    IngestStatic --> PostHogAssets
    IngestPath --> PostHogAPI
    IngestDecide --> PostHogDecide
```

The rewrite configuration [next.config.js:10-25]() enables client-side analytics requests to be proxied through the same domain, avoiding CORS issues and improving reliability.

Sources: [next.config.js:1-31]()

## Metadata and SEO Configuration

The root layout establishes comprehensive metadata for search engine optimization and social media sharing.

```mermaid
graph TB
    subgraph "Metadata Configuration"
        Title["title: 'GitDiagram'"]
        Description["description: repository visualization"]
        MetadataBase["metadataBase: https://gitdiagram.com"]
        Keywords["keywords: array of SEO terms"]
        Authors["authors: Ahmed Khaleel"]
    end
    
    subgraph "OpenGraph Configuration"
        OGType["type: 'website'"]
        OGLocale["locale: 'en_US'"]
        OGUrl["url: https://gitdiagram.com"]
        OGTitle["title: Repository to Diagram"]
        OGDescription["description: interactive diagrams"]
        OGImages["images: /og-image.png"]
    end
    
    subgraph "Robots Configuration"
        RobotsIndex["index: true"]
        RobotsFollow["follow: true"]
        GoogleBot["googleBot settings"]
    end
    
    Title --> OGTitle
    Description --> OGDescription
    MetadataBase --> OGUrl
```

**SEO Keywords Strategy**

The metadata includes targeted keywords for repository visualization, software architecture, and the creator's identity [src/app/layout.tsx:15-42]().

Sources: [src/app/layout.tsx:10-73]()

## Global Styling and Font Configuration

The application uses the Geist Sans font family with CSS variable integration for consistent typography.

```mermaid
graph LR
    subgraph "Font Configuration"
        GeistSans["GeistSans from 'geist/font/sans'"]
        FontVariable["GeistSans.variable"]
        HtmlClass["className={GeistSans.variable}"]
    end
    
    subgraph "Global Styles"
        GlobalCSS["~/styles/globals.css"]
        TailwindBase["Tailwind CSS base styles"]
        CustomVariables["CSS custom properties"]
    end
    
    GeistSans --> FontVariable
    FontVariable --> HtmlClass
    GlobalCSS --> TailwindBase
    GlobalCSS --> CustomVariables
```

The font configuration enables CSS variable-based typography throughout the application, integrated with the Tailwind CSS design system [src/app/layout.tsx:1-3](), [src/app/layout.tsx:79]().

Sources: [src/app/layout.tsx:1-3](), [src/app/layout.tsx:75-90]()

## Application Shell Components

The layout integrates several global components that provide consistent functionality across all pages.

| Component | Location | Purpose |
|-----------|----------|---------|
| `Header` | `~/components/header` | Navigation and user controls |
| `Footer` | `~/components/footer` | Site information and links |
| `Toaster` | `~/components/ui/sonner` | Toast notifications |

**Layout Structure Implementation**

The application uses a flex-based layout with minimum height viewport coverage [src/app/layout.tsx:81-85]():

- `min-h-screen` ensures full viewport height
- `flex-col` creates vertical layout
- `flex-grow` allows main content to expand
- Fixed header and footer positioning

Sources: [src/app/layout.tsx:75-90]()

---

# Page: Main Pages

# Main Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/[username]/[repo]/page.tsx](src/app/[username]/[repo]/page.tsx)
- [src/app/_actions/github.ts](src/app/_actions/github.ts)
- [src/app/page.tsx](src/app/page.tsx)
- [src/components/hero.tsx](src/components/hero.tsx)

</details>



## Purpose and Scope

This document covers the two main pages of the GitDiagram frontend application: the HomePage and the dynamic repository page. These pages handle the primary user workflows from initial landing to diagram generation and visualization.

For information about the underlying state management and diagram generation logic, see [Diagram Generation Hook](#3.3). For details about the UI components used within these pages, see [User Interface Components](#3.5).

## Page Structure Overview

The GitDiagram application consists of two primary page routes that handle distinct user interaction flows:

```mermaid
graph TD
    Root["/"] --> HomePage["HomePage Component"]
    DynamicRoute["/[username]/[repo]"] --> RepoPage["Repo Component"]
    
    HomePage --> Hero["Hero Component"]
    HomePage --> MainCard["MainCard Component"]
    
    RepoPage --> MainCard2["MainCard Component"]
    RepoPage --> useDiagram["useDiagram Hook"]
    RepoPage --> Loading["Loading Component"]
    RepoPage --> MermaidChart["MermaidChart Component"]
    RepoPage --> ApiKeyDialog["ApiKeyDialog Component"]
    RepoPage --> useStarReminder["useStarReminder Hook"]
    
    MainCard --> Navigation["Navigate to /username/repo"]
    Navigation --> RepoPage
```

Sources: [src/app/page.tsx:1-27](), [src/app/[username]/[repo]/page.tsx:1-90]()

## HomePage Component

The HomePage serves as the application's landing page and entry point for new users. It provides an overview of the service and enables users to input GitHub repository URLs.

### Component Structure

```mermaid
graph TD
    HomePage["HomePage Component"] --> main["main element"]
    main --> maxWidthDiv["max-w-4xl container"]
    main --> centerDiv["flex justify-center container"]
    
    maxWidthDiv --> Hero["Hero Component"]
    maxWidthDiv --> explanatoryText["Explanatory paragraphs"]
    
    centerDiv --> MainCard["MainCard Component"]
    
    Hero --> svg1["Left decorative SVG"]
    Hero --> h1["Repository to diagram heading"]
    Hero --> svg2["Right decorative SVG"]
```

The HomePage renders explanatory content including:
- Service description: "Turn any GitHub repository into an interactive diagram"
- Usage instructions: "You can also replace 'hub' with 'diagram' in any Github URL"
- A MainCard component for repository URL input

Sources: [src/app/page.tsx:4-27]()

### Hero Component Integration

The Hero component provides the main visual branding with decorative SVG elements and the primary heading "Repository to diagram". It uses responsive design classes to adapt the layout across different screen sizes.

Sources: [src/components/hero.tsx:3-53]()

## Dynamic Repository Page

The repository page handles the core diagram generation and visualization workflow using Next.js dynamic routing with `[username]` and `[repo]` parameters.

### Component Architecture

```mermaid
graph TD
    RepoComponent["Repo Component"] --> useParams["useParams hook"]
    RepoComponent --> useState["useState for zoomingEnabled"]
    RepoComponent --> useStarReminder["useStarReminder hook"]
    RepoComponent --> useDiagram["useDiagram hook"]
    
    useParams --> params["{ username, repo }"]
    params --> useDiagram
    
    useDiagram --> diagramState["diagram, error, loading, lastGenerated, cost"]
    useDiagram --> handlers["handleModify, handleRegenerate, handleCopy, etc."]
    useDiagram --> apiKeyState["showApiKeyDialog, handleApiKeySubmit"]
    
    diagramState --> ConditionalRendering["Conditional UI Rendering"]
    ConditionalRendering --> LoadingState["Loading Component"]
    ConditionalRendering --> ErrorState["Error Display"]
    ConditionalRendering --> DiagramState["MermaidChart Component"]
```

Sources: [src/app/[username]/[repo]/page.tsx:13-35]()

### State-Driven UI Rendering

The repository page uses conditional rendering based on the `useDiagram` hook state:

| State | Component Rendered | Key Props |
|-------|-------------------|-----------|
| Loading | `Loading` | `cost`, `status`, `explanation`, `mapping`, `diagram` |
| Error | Error display + `ApiKeyButton` | `error` or `state.error` |
| Success | `MermaidChart` | `chart={diagram}`, `zoomingEnabled` |

```mermaid
graph LR
    InitialLoad["Page Load"] --> LoadingState["loading: true"]
    LoadingState --> StreamingData["Receiving streamed data"]
    StreamingData --> CompletionCheck{"Generation complete?"}
    
    CompletionCheck -->|Yes| SuccessState["Display MermaidChart"]
    CompletionCheck -->|Error| ErrorState["Display error message"]
    
    ErrorState --> ApiKeyCheck{"API key error?"}
    ApiKeyCheck -->|Yes| ApiKeyButton["Show ApiKeyButton"]
    ApiKeyCheck -->|No| GenericError["Show generic error"]
    
    SuccessState --> UserActions["Modify/Regenerate/Export"]
    UserActions --> LoadingState
```

Sources: [src/app/[username]/[repo]/page.tsx:56-81]()

### MainCard Integration

The repository page renders a MainCard component with specific props for the diagram workflow:

```typescript
<MainCard
  isHome={false}
  username={params.username.toLowerCase()}
  repo={params.repo.toLowerCase()}
  showCustomization={!loading && !error}
  onModify={handleModify}
  onRegenerate={handleRegenerate}
  onCopy={handleCopy}
  lastGenerated={lastGenerated}
  onExportImage={handleExportImage}
  zoomingEnabled={zoomingEnabled}
  onZoomToggle={() => setZoomingEnabled(!zoomingEnabled)}
  loading={loading}
/>
```

The `isHome={false}` prop differentiates this usage from the HomePage's MainCard, enabling customization controls and action handlers.

Sources: [src/app/[username]/[repo]/page.tsx:40-53]()

### API Key Management

The repository page includes integrated API key management through dialog components:

```mermaid
graph TD
    ErrorDetection["Error contains 'API key'"] --> ShowButton["Display ApiKeyButton"]
    ShowButton --> UserClick["User clicks button"]
    UserClick --> OpenDialog["handleOpenApiKeyDialog()"]
    OpenDialog --> ApiKeyDialog["ApiKeyDialog component"]
    
    ApiKeyDialog --> UserSubmit["User submits key"]
    ApiKeyDialog --> UserCancel["User cancels"]
    
    UserSubmit --> handleApiKeySubmit["handleApiKeySubmit()"]
    UserCancel --> handleCloseApiKeyDialog["handleCloseApiKeyDialog()"]
    
    handleApiKeySubmit --> RetryGeneration["Retry diagram generation"]
```

Sources: [src/app/[username]/[repo]/page.tsx:69-87]()

## Parameter Handling and Navigation

Both pages handle navigation through different mechanisms:

- **HomePage**: Uses MainCard component to navigate to `/[username]/[repo]` routes
- **Repository Page**: Receives parameters via Next.js dynamic routing and converts them to lowercase for consistent processing

The repository page extracts parameters using:
```typescript
const params = useParams<{ username: string; repo: string }>();
```

And passes them to the useDiagram hook as lowercase values for API consistency.

Sources: [src/app/[username]/[repo]/page.tsx:15](), [src/app/[username]/[repo]/page.tsx:35]()

## Star Reminder Integration

The repository page includes user engagement functionality through the `useStarReminder` hook, which displays prompts encouraging users to star the GitHub repository.

Sources: [src/app/[username]/[repo]/page.tsx:17-18]()

---

# Page: Diagram Generation Hook

# Diagram Generation Hook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/private-repos-dialog.tsx](src/components/private-repos-dialog.tsx)
- [src/hooks/useDiagram.ts](src/hooks/useDiagram.ts)

</details>



## Purpose and Scope

The `useDiagram` hook serves as the central state management layer for diagram generation in the GitDiagram frontend application. It handles the complete lifecycle of diagram creation, from initial repository analysis through streaming AI responses to final diagram caching and user interactions. This hook manages communication with the backend API, processes server-sent events for real-time updates, and provides functions for diagram modification, regeneration, and export operations.

For information about the backend diagram generation pipeline, see [Generate API Endpoint](#2.2). For details about diagram visualization components, see [Diagram Visualization](#3.4).

## Hook Architecture and State Management

The `useDiagram` hook implements a comprehensive state management system that coordinates multiple aspects of diagram generation. The hook maintains several key state variables and provides action functions for user interactions.

```mermaid
graph TB
    subgraph "State Variables"
        diagram["diagram: string"]
        error["error: string"]
        loading["loading: boolean"]
        lastGenerated["lastGenerated: Date"]
        cost["cost: string"]
        state["state: StreamState"]
        showApiKeyDialog["showApiKeyDialog: boolean"]
        hasUsedFreeGeneration["hasUsedFreeGeneration: boolean"]
    end
    
    subgraph "Action Functions"
        generateDiagram["generateDiagram()"]
        getDiagram["getDiagram()"]
        handleModify["handleModify()"]
        handleRegenerate["handleRegenerate()"]
        handleCopy["handleCopy()"]
        handleExportImage["handleExportImage()"]
        handleApiKeySubmit["handleApiKeySubmit()"]
    end
    
    subgraph "External Dependencies"
        localStorage["localStorage"]
        getCachedDiagram["getCachedDiagram()"]
        cacheDiagramAndExplanation["cacheDiagramAndExplanation()"]
        getCostOfGeneration["getCostOfGeneration()"]
        backendAPI["Backend API /generate/stream"]
    end
    
    generateDiagram --> backendAPI
    getDiagram --> getCachedDiagram
    getDiagram --> getCostOfGeneration
    generateDiagram --> cacheDiagramAndExplanation
    state --> diagram
    hasUsedFreeGeneration --> localStorage
    handleApiKeySubmit --> localStorage
```

The hook's `StreamState` interface defines the various stages of diagram generation processing:

| Status | Description |
|--------|-------------|
| `idle` | Initial state before generation starts |
| `started` | Generation process has begun |
| `explanation_sent` | First AI stage prompt sent |
| `explanation` | Receiving repository explanation |
| `explanation_chunk` | Streaming explanation content |
| `mapping_sent` | Second AI stage prompt sent |
| `mapping` | Receiving component mapping |
| `mapping_chunk` | Streaming mapping content |
| `diagram_sent` | Third AI stage prompt sent |
| `diagram` | Receiving diagram code |
| `diagram_chunk` | Streaming diagram content |
| `complete` | Generation finished successfully |
| `error` | Error occurred during generation |

Sources: [src/hooks/useDiagram.ts:10-30](), [src/hooks/useDiagram.ts:42-56]()

## Streaming Response Processing

The hook implements a sophisticated server-sent event (SSE) processing system that handles real-time updates from the backend's three-stage AI pipeline. The `generateDiagram` function establishes a streaming connection and processes chunked responses.

```mermaid
sequenceDiagram
    participant Hook as "useDiagram Hook"
    participant API as "Backend /generate/stream"
    participant Reader as "Stream Reader"
    participant State as "StreamState"
    
    Hook->>API: "POST /generate/stream"
    API->>Hook: "SSE Stream Response"
    Hook->>Reader: "getReader()"
    
    loop "Process Stream Chunks"
        Reader->>Hook: "read() chunk"
        Hook->>Hook: "decode TextDecoder"
        Hook->>Hook: "split by newlines"
        
        loop "Process SSE Messages"
            Hook->>Hook: "parse JSON from data: line"
            
            alt "explanation_chunk"
                Hook->>State: "append to explanation"
            else "mapping_chunk"
                Hook->>State: "append to mapping"
            else "diagram_chunk"
                Hook->>State: "append to diagram"
            else "complete"
                Hook->>State: "set final state"
                Hook->>Hook: "cacheDiagramAndExplanation()"
            else "error"
                Hook->>State: "set error state"
            end
        end
    end
    
    Reader->>Hook: "done = true"
    Hook->>Reader: "releaseLock()"
```

The streaming processor accumulates content across multiple chunks for each generation stage:

- **Explanation chunks**: Repository analysis text from the first AI stage
- **Mapping chunks**: Component-to-file mapping from the second AI stage  
- **Diagram chunks**: Mermaid diagram code from the third AI stage

Sources: [src/hooks/useDiagram.ts:58-230](), [src/hooks/useDiagram.ts:94-217]()

## Diagram Operations

The hook provides three primary diagram operation functions that handle different user interaction scenarios.

### Initial Diagram Loading

The `getDiagram` function implements a cache-first loading strategy with cost estimation:

```mermaid
flowchart TD
    start["getDiagram() called"]
    checkCache["getCachedDiagram(username, repo)"]
    cacheHit{"Cached diagram exists?"}
    setCached["setDiagram(cached)"]
    costEstimate["getCostOfGeneration()"]
    costError{"Cost estimation error?"}
    setError["setError(costEstimate.error)"]
    setCost["setCost(costEstimate.cost)"]
    generate["generateDiagram()"]
    
    start --> checkCache
    checkCache --> cacheHit
    cacheHit -->|"Yes"| setCached
    cacheHit -->|"No"| costEstimate
    costEstimate --> costError
    costError -->|"Yes"| setError
    costError -->|"No"| setCost
    setCost --> generate
```

### Modification and Regeneration

The `handleModify` and `handleRegenerate` functions provide user-initiated diagram updates with instruction support:

- **handleModify**: Updates existing diagrams based on user instructions
- **handleRegenerate**: Creates new diagrams with custom instructions and fresh cost estimation

Both functions include validation to prevent modification of example repositories and handle GitHub Personal Access Token (PAT) authentication for private repositories.

Sources: [src/hooks/useDiagram.ts:252-311](), [src/hooks/useDiagram.ts:323-385]()

## Local Storage and Caching Integration

The hook integrates with multiple storage mechanisms for persistent user experience and performance optimization.

```mermaid
graph LR
    subgraph "Local Storage Keys"
        openai_key["openai_key"]
        github_pat["github_pat"]
        has_used_free["has_used_free_generation"]
    end
    
    subgraph "Database Cache"
        cacheDiagramAndExplanation["cacheDiagramAndExplanation()"]
        getCachedDiagram["getCachedDiagram()"]
        getLastGeneratedDate["getLastGeneratedDate()"]
    end
    
    subgraph "Hook State"
        hasUsedFreeGeneration["hasUsedFreeGeneration"]
        showApiKeyDialog["showApiKeyDialog"]
        lastGenerated["lastGenerated"]
        diagram["diagram"]
    end
    
    openai_key --> generateDiagram
    github_pat --> generateDiagram
    has_used_free --> hasUsedFreeGeneration
    
    cacheDiagramAndExplanation --> diagram
    getCachedDiagram --> diagram
    getLastGeneratedDate --> lastGenerated
```

The caching strategy implements the following logic:

1. **Cache Check**: Always check for existing cached diagrams before generation
2. **Cache Storage**: Store completed diagrams with explanation and `usedOwnKey` flag
3. **Free Usage Tracking**: Monitor user's free generation usage via localStorage
4. **Authentication Storage**: Persist OpenAI API keys and GitHub PATs locally

Sources: [src/hooks/useDiagram.ts:51-56](), [src/hooks/useDiagram.ts:232-250](), [src/hooks/useDiagram.ts:441-467]()

## Export and Utility Functions

The hook provides export functionality for generated diagrams through the `handleCopy` and `handleExportImage` functions.

### Clipboard Copy

The `handleCopy` function uses the Clipboard API to copy diagram content:

```javascript
await navigator.clipboard.writeText(diagram);
```

### Image Export

The `handleExportImage` function implements SVG-to-PNG conversion with high-resolution scaling:

1. **SVG Extraction**: Query `.mermaid svg` element from DOM
2. **Canvas Setup**: Create high-resolution canvas with 4x scaling
3. **Coordinate Transformation**: Calculate dimensions using `getBBox()` and `getScreenCTM()`
4. **Image Generation**: Serialize SVG to base64 and render to canvas
5. **Download Trigger**: Create temporary anchor element for file download

Sources: [src/hooks/useDiagram.ts:387-439]()

## Error Handling and User Experience

The hook implements comprehensive error handling across all operation types with user-friendly error messages and recovery mechanisms.

```mermaid
stateDiagram-v2
    [*] --> loading
    loading --> streaming: "generateDiagram() success"
    loading --> error: "API/Network error"
    streaming --> explanation: "explanation_sent"
    streaming --> error: "stream error"
    explanation --> mapping: "mapping_sent"
    explanation --> error: "parsing error"
    mapping --> diagram: "diagram_sent"
    mapping --> error: "AI error"
    diagram --> complete: "generation complete"
    diagram --> error: "diagram error"
    complete --> [*]
    error --> loading: "retry operation"
```

Error scenarios handled include:

- **Network failures**: API connection errors and timeouts
- **Authentication errors**: Missing or invalid API keys and GitHub PATs
- **Repository access**: Private repository access without proper tokens
- **AI processing errors**: OpenAI API failures and rate limiting
- **Parse errors**: Invalid JSON in SSE messages
- **Export errors**: Clipboard and image generation failures

The hook provides specific error messages for each scenario and includes recovery mechanisms such as API key dialog prompts and retry functionality.

Sources: [src/hooks/useDiagram.ts:111-115](), [src/hooks/useDiagram.ts:218-227](), [src/hooks/useDiagram.ts:287-296]()

---

# Page: Diagram Visualization

# Diagram Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/summary.mdc](.cursor/rules/summary.mdc)
- [backend/app/services/o3_mini_openai_service.py](backend/app/services/o3_mini_openai_service.py)
- [src/components/mermaid-diagram.tsx](src/components/mermaid-diagram.tsx)

</details>



This document covers the frontend diagram visualization system responsible for rendering interactive Mermaid diagrams within the GitDiagram application. The system transforms generated Mermaid code into interactive, zoomable diagrams that users can explore and interact with.

For information about diagram generation state management, see [Diagram Generation Hook](#3.3). For broader UI components and user interface elements, see [User Interface Components](#3.5).

## Core Component Architecture

The diagram visualization system centers around the `MermaidChart` component, which serves as the primary interface for rendering Mermaid diagrams with enhanced interactivity features.

### MermaidChart Component Structure

```mermaid
graph TB
    subgraph "MermaidChart Component"
        MermaidChart["MermaidChart"]
        containerRef["containerRef: HTMLDivElement"]
        chartProp["chart: string"]
        zoomingEnabledProp["zoomingEnabled?: boolean"]
    end
    
    subgraph "External Dependencies"
        mermaidLib["mermaid library"]
        svgPanZoomLib["svg-pan-zoom (dynamic import)"]
    end
    
    subgraph "Rendering Pipeline"
        initMermaid["mermaid.initialize()"]
        contentLoaded["mermaid.contentLoaded()"]
        initPanZoom["initializePanZoom()"]
        svgElement["SVG Element"]
    end
    
    subgraph "Configuration"
        themeConfig["Theme: neutral"]
        flowchartConfig["Flowchart Configuration"]
        themeCSS["Custom CSS Theming"]
        panZoomConfig["Pan/Zoom Configuration"]
    end
    
    MermaidChart --> chartProp
    MermaidChart --> zoomingEnabledProp
    MermaidChart --> containerRef
    
    MermaidChart --> initMermaid
    initMermaid --> mermaidLib
    initMermaid --> themeConfig
    initMermaid --> flowchartConfig
    initMermaid --> themeCSS
    
    initMermaid --> contentLoaded
    contentLoaded --> initPanZoom
    initPanZoom --> svgPanZoomLib
    initPanZoom --> svgElement
    initPanZoom --> panZoomConfig
```

Sources: [src/components/mermaid-diagram.tsx:1-99]()

## Mermaid Configuration and Initialization

The `MermaidChart` component initializes the Mermaid library with specific configuration optimized for system architecture diagrams.

### Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `startOnLoad` | `true` | Automatically process Mermaid diagrams |
| `theme` | `"neutral"` | Use neutral color scheme |
| `htmlLabels` | `true` | Enable HTML formatting in labels |
| `flowchart.curve` | `"basis"` | Use smooth curves for connections |
| `flowchart.nodeSpacing` | `50` | Space between nodes |
| `flowchart.rankSpacing` | `50` | Space between ranks/levels |
| `flowchart.padding` | `15` | Internal node padding |

### Initialization Process

```mermaid
sequenceDiagram
    participant Component as "MermaidChart Component"
    participant Mermaid as "mermaid library"
    participant DOM as "DOM Container"
    participant PanZoom as "svg-pan-zoom"
    
    Component->>Mermaid: mermaid.initialize(config)
    Component->>Mermaid: mermaid.contentLoaded()
    Component->>DOM: Wait 100ms for SVG render
    Component->>DOM: querySelector("svg")
    alt SVG exists and zoomingEnabled
        Component->>PanZoom: Dynamic import svg-pan-zoom
        Component->>PanZoom: Initialize with configuration
        PanZoom->>DOM: Apply pan/zoom controls
    end
```

Sources: [src/components/mermaid-diagram.tsx:16-41](), [src/components/mermaid-diagram.tsx:71-76]()

## Pan and Zoom Functionality

The component implements advanced pan and zoom capabilities through dynamic loading of the `svg-pan-zoom` library, providing users with interactive diagram exploration.

### Dynamic Import Strategy

The component uses dynamic imports to load `svg-pan-zoom` only when needed, avoiding bundle size issues and server-side rendering conflicts:

```mermaid
graph LR
    subgraph "initializePanZoom Function"
        checkSVG["Check SVG Element Exists"]
        checkZoom["Check zoomingEnabled"]
        dynamicImport["Dynamic Import svg-pan-zoom"]
        applySVGPanZoom["Apply svgPanZoom Configuration"]
        errorHandling["Error Handling"]
    end
    
    subgraph "SVG Pan Zoom Configuration"
        zoomEnabled["zoomEnabled: true"]
        controlIcons["controlIconsEnabled: true"]
        fit["fit: true"]
        center["center: true"]
        minZoom["minZoom: 0.1"]
        maxZoom["maxZoom: 10"]
        sensitivity["zoomScaleSensitivity: 0.3"]
    end
    
    checkSVG --> checkZoom
    checkZoom --> dynamicImport
    dynamicImport --> applySVGPanZoom
    dynamicImport --> errorHandling
    
    applySVGPanZoom --> zoomEnabled
    applySVGPanZoom --> controlIcons
    applySVGPanZoom --> fit
    applySVGPanZoom --> center
    applySVGPanZoom --> minZoom
    applySVGPanZoom --> maxZoom
    applySVGPanZoom --> sensitivity
```

Sources: [src/components/mermaid-diagram.tsx:42-69](), [src/components/mermaid-diagram.tsx:50-67]()

### SVG Styling and Constraints

The component removes default SVG constraints to enable proper pan and zoom functionality:

| Style Property | Value | Purpose |
|----------------|-------|---------|
| `maxWidth` | `"none"` | Remove width constraints |
| `width` | `"100%"` | Fill container width |
| `height` | `"100%"` | Fill container height |

Sources: [src/components/mermaid-diagram.tsx:45-48]()

## Interactive Features and Theming

The component implements custom CSS theming to provide interactive visual feedback for clickable diagram elements.

### Custom Theme CSS

```mermaid
graph TB
    subgraph "CSS Theming System"
        themeCSS["Custom themeCSS"]
        clickableClass[".clickable selector"]
        hoverState[".clickable:hover"]
        childElements[".clickable:hover > *"]
    end
    
    subgraph "Visual Effects"
        transition["transition: transform 0.2s ease"]
        transform["transform: scale(1.05)"]
        cursor["cursor: pointer"]
        brightness["filter: brightness(0.85)"]
    end
    
    themeCSS --> clickableClass
    clickableClass --> hoverState
    hoverState --> childElements
    
    hoverState --> transition
    hoverState --> transform
    hoverState --> cursor
    childElements --> brightness
```

The theming system provides:
- Smooth transitions on hover with `0.2s ease` timing
- Scale transformation to `1.05` for hover feedback
- Pointer cursor indication for interactive elements
- Brightness reduction to `0.85` for visual depth

Sources: [src/components/mermaid-diagram.tsx:28-39]()

## SVG Rendering and Component Structure

The component utilizes a ref-based approach to manage SVG rendering and apply post-processing effects.

### Component Structure and Rendering

```mermaid
graph TB
    subgraph "Component JSX Structure"
        outerDiv["Outer div with containerRef"]
        innerDiv["Inner div with mermaid class"]
        mermaidContent["Mermaid chart content"]
    end
    
    subgraph "CSS Classes Applied"
        widthFull["w-full max-w-full p-4"]
        heightConditional["h-[600px] (if zoomingEnabled)"]
        mermaidClass["mermaid h-full"]
        borderConditional["rounded-lg border-2 border-black (if zoomingEnabled)"]
    end
    
    subgraph "React Hooks"
        useRef["useRef<HTMLDivElement>"]
        useEffect["useEffect with dependencies"]
        dependencies["[chart, zoomingEnabled]"]
    end
    
    outerDiv --> innerDiv
    innerDiv --> mermaidContent
    
    outerDiv --> widthFull
    outerDiv --> heightConditional
    innerDiv --> mermaidClass
    innerDiv --> borderConditional
    
    useRef --> outerDiv
    useEffect --> dependencies
```

### Component Props Interface

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `chart` | `string` | Required | Mermaid diagram code to render |
| `zoomingEnabled` | `boolean` | `true` | Enable/disable pan and zoom functionality |

Sources: [src/components/mermaid-diagram.tsx:8-11](), [src/components/mermaid-diagram.tsx:82-96]()

## Error Handling and Resilience

The component implements robust error handling for dynamic imports and SVG processing:

### Error Handling Strategy

```mermaid
graph TD
    subgraph "Error Handling Flow"
        dynamicImport["Dynamic Import Attempt"]
        tryBlock["Try Block"]
        catchBlock["Catch Block"]
        consoleError["console.error()"]
        gracefulFailure["Graceful Failure"]
    end
    
    subgraph "Error Types"
        importError["Import Error"]
        svgError["SVG Processing Error"]
        initError["Initialization Error"]
    end
    
    dynamicImport --> tryBlock
    tryBlock --> catchBlock
    catchBlock --> consoleError
    catchBlock --> gracefulFailure
    
    importError --> catchBlock
    svgError --> catchBlock
    initError --> catchBlock
```

The error handling ensures that:
- Failed dynamic imports don't crash the component
- Errors are logged for debugging purposes
- The diagram still renders even if pan/zoom fails to initialize
- Users receive a functional diagram experience regardless of feature failures

Sources: [src/components/mermaid-diagram.tsx:64-66]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/api-key-dialog.tsx](src/components/api-key-dialog.tsx)
- [src/components/customization-dropdown.tsx](src/components/customization-dropdown.tsx)
- [src/components/header.tsx](src/components/header.tsx)
- [src/components/main-card.tsx](src/components/main-card.tsx)

</details>



This document details the core UI components that make up the GitDiagram frontend interface. These components handle user interactions for repository input, diagram customization, and export functionality. For information about how diagrams are rendered, see [Diagram Visualization](#3.2). For details on loading states and progress indicators, see [Loading and Progress Indicators](#3.4).

## Component Overview

GitDiagram's UI is composed of several key components that work together to provide a cohesive user experience:

```mermaid
graph TD
    subgraph "Main UI Components"
        Header["Header Component"]
        MainCard["Main Card Component"]
        CustomizationDropdown["Customization Dropdown"]
        ExportDropdown["Export Dropdown"]
    end
    
    subgraph "Dialog Components"
        PrivateReposDialog["Private Repos Dialog"]
        ApiKeyDialog["API Key Dialog"]
    end
    
    subgraph "Helper Components"
        ActionButton["Action Button"]
        Switch["Switch Toggle"]
    end
    
    Header --> PrivateReposDialog
    Header --> ApiKeyDialog
    
    MainCard --> CustomizationDropdown
    MainCard --> ExportDropdown
    MainCard --> Switch
    
    CustomizationDropdown --> ActionButton
```

Sources: [src/components/header.tsx:10-97](), [src/components/main-card.tsx:31-246](), [src/components/customization-dropdown.tsx:13-58]()

## Header Component

The Header component provides navigation, GitHub repository information, and access to settings for private repositories and API keys.

### Features and Functionality

- GitDiagram logo/name that links to the home page
- Links for API Key configuration
- Links for Private Repository access configuration
- GitHub repository link with star count
- Responsive design that adapts to different screen sizes

```mermaid
graph LR
    subgraph "Header"
        Logo["Logo/Brand"] --> HomePage
        APIKeyLink["API Key Link"] --> ApiKeyDialog
        PrivateReposLink["Private Repos Link"] --> PrivateReposDialog
        GitHubLink["GitHub Link"] --> GitHubRepo
        StarCount["Star Counter"]
    end
    
    ApiKeyDialog --> LocalStorage["localStorage.setItem('openai_key')"]
    PrivateReposDialog --> LocalStorage2["localStorage.setItem('github_pat')"]
```

Sources: [src/components/header.tsx:10-97]()

### Implementation Details

The Header component is a client-side component that:

1. Manages the state for dialog displays (`isPrivateReposDialogOpen` and `isApiKeyDialogOpen`)
2. Fetches and displays the GitHub star count for the GitDiagram repository
3. Handles storing user-provided API keys and GitHub personal access tokens in localStorage
4. Provides responsive UI that adapts to mobile and desktop viewports

When a user clicks on "Private Repos" or "API Key", the corresponding dialog opens to collect authentication information:

```mermaid
sequenceDiagram
    actor User
    participant Header
    participant PrivateReposDialog
    participant ApiKeyDialog
    participant LocalStorage
    
    User->>Header: Click "Private Repos"
    Header->>PrivateReposDialog: Open dialog (setIsPrivateReposDialogOpen(true))
    User->>PrivateReposDialog: Enter GitHub PAT
    PrivateReposDialog->>Header: Submit PAT
    Header->>LocalStorage: Store PAT (localStorage.setItem("github_pat", pat))
    Header->>PrivateReposDialog: Close dialog
    
    User->>Header: Click "API Key"
    Header->>ApiKeyDialog: Open dialog (setIsApiKeyDialogOpen(true))
    User->>ApiKeyDialog: Enter OpenAI API Key
    ApiKeyDialog->>Header: Submit API Key
    Header->>LocalStorage: Store API Key (localStorage.setItem("openai_key", apiKey))
    Header->>ApiKeyDialog: Close dialog
```

Sources: [src/components/header.tsx:10-97]()

## Main Card Component

The Main Card is the central UI component that handles repository input, diagram customization, and export options. It has two main states:

1. **Home page state**: Displays a repository input form with example repositories
2. **Repository page state**: Displays the input form plus customization and export options

### Main Card Structure

```mermaid
graph TD
    subgraph "MainCard Component"
        RepoInput["Repository URL Input"]
        DiagramButton["Diagram Button"]
        
        subgraph "Conditional UI Elements"
            CustomizeButton["Customize Diagram Button"]
            ExportButton["Export Diagram Button"]
            ZoomToggle["Zoom Toggle Switch"]
            Examples["Example Repositories"]
        end
        
        subgraph "Dropdown Contents"
            CustomizationDropdown["Customization Dropdown"]
            ExportDropdown["Export Dropdown"]
        end
    end
    
    RepoInput --> DiagramButton
    DiagramButton --> Router["Next.js Router (push to repo page)"]
    
    CustomizeButton --> CustomizationDropdown
    ExportButton --> ExportDropdown
    
    CustomizationDropdown --> ModifyAction["onModify() Callback"]
    CustomizationDropdown --> RegenerateAction["onRegenerate() Callback"]
    
    ExportDropdown --> CopyAction["onCopy() Callback"]
    ExportDropdown --> ExportImageAction["onExportImage() Callback"]
```

Sources: [src/components/main-card.tsx:31-246]()

### User Interaction Flow

The Main Card handles several key user interactions:

1. **Repository URL submission**: Validates and routes to the repository page
2. **Example repository selection**: Provides quick access to predefined repositories
3. **Diagram customization**: Opens the customization dropdown for diagram modifications
4. **Diagram export**: Opens the export dropdown for copying or exporting the diagram
5. **Zoom control**: Toggles the zooming functionality on the diagram

```mermaid
sequenceDiagram
    actor User
    participant MainCard
    participant Router
    participant CustomizeDropdown
    participant ExportDropdown
    
    alt Home Page State
        User->>MainCard: Enter repository URL
        MainCard->>MainCard: Validate URL (uses regex)
        alt Valid URL
            MainCard->>Router: Navigate to repository page
        else Invalid URL
            MainCard->>User: Display error message
        end
        
        User->>MainCard: Click example repository
        MainCard->>Router: Navigate to example repository page
    end
    
    alt Repository Page State
        User->>MainCard: Click "Customize Diagram"
        MainCard->>CustomizeDropdown: Toggle dropdown
        User->>CustomizeDropdown: Enter instructions
        User->>CustomizeDropdown: Click "Modify" or "Regenerate"
        
        User->>MainCard: Click "Export Diagram"
        MainCard->>ExportDropdown: Toggle dropdown
        User->>ExportDropdown: Click "Copy" or "Export Image"
        
        User->>MainCard: Toggle zoom switch
        MainCard->>MainCard: Call onZoomToggle() callback
    end
```

Sources: [src/components/main-card.tsx:31-246]()

### Properties and State Management

The MainCard component accepts several props that control its behavior and appearance:

| Property | Type | Description |
|----------|------|-------------|
| `isHome` | boolean | Determines if the card is shown on the home page |
| `username` | string | GitHub username for the current repository |
| `repo` | string | GitHub repository name |
| `showCustomization` | boolean | Whether to show customization options |
| `onModify` | function | Callback for modifying the diagram |
| `onRegenerate` | function | Callback for regenerating the diagram |
| `onCopy` | function | Callback for copying the diagram |
| `lastGenerated` | Date | When the diagram was last generated |
| `onExportImage` | function | Callback for exporting the diagram as an image |
| `zoomingEnabled` | boolean | Whether zooming is enabled |
| `onZoomToggle` | function | Callback for toggling zoom |
| `loading` | boolean | Whether the diagram is loading |

The component maintains internal state for:
- Repository URL input
- Validation errors
- Active dropdown selection (customize or export)

Sources: [src/components/main-card.tsx:16-44](), [src/components/main-card.tsx:45-50]()

## Customization Dropdown

The Customization Dropdown allows users to modify or regenerate diagrams with custom instructions.

### Structure and Functionality

```mermaid
graph TD
    subgraph "CustomizationDropdown"
        InstructionsTextarea["Instructions Textarea"]
        ModifyButton["Modify Button"]
        RegenerateButton["Regenerate Button"]
        LastGenerated["Last Generated Timestamp"]
    end
    
    InstructionsTextarea --> ModifyButton
    InstructionsTextarea --> RegenerateButton
    
    ModifyButton --> OnModifyCallback["onModify(instructions)"]
    RegenerateButton --> OnRegenerateCallback["onRegenerate(instructions)"]
```

Sources: [src/components/customization-dropdown.tsx:13-58]()

### Implementation Details

The Customization Dropdown component:

1. Provides a textarea for entering custom instructions (limited to 1000 characters)
2. Offers two action buttons:
   - **Modify**: Updates the existing diagram based on instructions (disabled when no instructions provided)
   - **Regenerate**: Creates a new diagram, optionally with custom instructions
3. Displays when the diagram was last generated

The component manages instructions state internally and passes it to parent callbacks when actions are triggered.

Sources: [src/components/customization-dropdown.tsx:13-58]()

## Export Dropdown

Though not fully visible in the provided files, the Export Dropdown provides functionality for exporting and copying diagrams.

### Inferred Structure

```mermaid
graph TD
    subgraph "ExportDropdown"
        CopyButton["Copy Button"]
        ExportImageButton["Export Image Button"]
    end
    
    CopyButton --> OnCopyCallback["onCopy()"]
    ExportImageButton --> OnExportImageCallback["onExportImage()"]
```

Sources: [src/components/main-card.tsx:149-170](), [src/components/main-card.tsx:200-206]()

## Dialog Components

The GitDiagram UI includes two dialog components for handling authentication:

1. **API Key Dialog**: Collects and stores the user's OpenAI API key
2. **Private Repos Dialog**: Collects and stores the user's GitHub Personal Access Token (PAT)

These dialogs are opened from the Header component and store their data in localStorage for persistent access across sessions.

Sources: [src/components/header.tsx:84-93](), [src/components/header.tsx:28-37]()

## UI Component Styling

GitDiagram uses a distinctive styling approach with these key characteristics:

- Border-heavy design with thick black borders (3px)
- Purple color scheme with varying shades
- Shadow effects to create a 3D appearance
- Responsive design that adapts to different screen sizes
- Interactive elements with hover and transform effects

The styling creates a playful yet professional interface that aligns with the diagramming purpose of the application.

Sources: [src/components/main-card.tsx:97-106](), [src/components/header.tsx:40-95](), [src/components/customization-dropdown.tsx:20-56]()

## Component Interactions and Data Flow

The UI components work together to form a cohesive user experience:

```mermaid
graph TD
    subgraph "User Interface Flow"
        User["User"]
        Header["Header Component"]
        MainCard["Main Card Component"]
        Dropdowns["Customization/Export Dropdowns"]
        MermaidChart["MermaidChart Component"]
    end
    
    User -->|"Enter API Key/PAT"| Header
    User -->|"Enter Repo URL"| MainCard
    User -->|"Submit Form"| MainCard
    MainCard -->|"Route to Repo Page"| RepoPage["Repository Page"]
    RepoPage -->|"Generate Diagram"| MermaidChart
    User -->|"Open Dropdown"| Dropdowns
    Dropdowns -->|"Modify/Regenerate/Export"| MermaidChart
    
    classDef component fill:#f9f9f9,stroke:#333
    class Header,MainCard,Dropdowns,RepoPage,MermaidChart component
```

Sources: [src/components/header.tsx:10-97](), [src/components/main-card.tsx:31-246](), [src/components/customization-dropdown.tsx:13-58]()

## Summary

The GitDiagram UI components form a cohesive system that allows users to:
1. Input GitHub repository URLs
2. Generate architectural diagrams
3. Customize and modify diagrams with natural language instructions
4. Export and share the generated diagrams

The components use a consistent styling approach and are designed to provide a streamlined user experience with clear feedback and intuitive interactions.

---

# Page: Loading and Progress Indicators

# Loading and Progress Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/loading.tsx](src/components/loading.tsx)
- [src/components/ui/sonner.tsx](src/components/ui/sonner.tsx)
- [src/hooks/useStarReminder.tsx](src/hooks/useStarReminder.tsx)

</details>



This document covers GitDiagram's loading states, progress indicators, and user feedback mechanisms during diagram generation. The system provides real-time status updates through a multi-stage progress interface that corresponds to the backend's three-phase AI processing pipeline.

For information about the backend streaming API that drives these loading states, see [Generate API Endpoint](#2.2). For details about the diagram generation state management, see [Diagram Generation Hook](#3.3).

## Core Loading Component

The `Loading` component serves as the primary interface for displaying generation progress and streaming content from the backend API. It implements a sophisticated progress tracking system that maps directly to the backend's three-stage processing pipeline.

```mermaid
graph TB
    subgraph "Loading Component State Flow"
        idle["idle"]
        started["started"]
        explanation_sent["explanation_sent"]
        explanation["explanation"]
        explanation_chunk["explanation_chunk"]
        mapping_sent["mapping_sent"]
        mapping["mapping"]
        mapping_chunk["mapping_chunk"]
        diagram_sent["diagram_sent"]
        diagram["diagram"]
        diagram_chunk["diagram_chunk"]
        complete["complete"]
        error["error"]
    end
    
    subgraph "Visual Elements"
        StatusText["Status Text Display"]
        StepDots["Step Progress Dots"]
        SequentialDots["Animated Loading Dots"]
        CostDisplay["Cost Estimation"]
        ScrollableContent["Scrollable Content Area"]
    end
    
    subgraph "Content Sections"
        ReasoningMessage["Reasoning Message"]
        ExplanationContent["Explanation Content"]
        MappingContent["Mapping Content"]  
        DiagramContent["Diagram Content"]
    end
    
    idle --> started
    started --> explanation_sent
    explanation_sent --> explanation
    explanation --> explanation_chunk
    explanation_chunk --> mapping_sent
    mapping_sent --> mapping
    mapping --> mapping_chunk
    mapping_chunk --> diagram_sent
    diagram_sent --> diagram
    diagram --> diagram_chunk
    diagram_chunk --> complete
    
    explanation_sent --> StatusText
    mapping_sent --> StatusText
    diagram_sent --> StatusText
    
    StatusText --> SequentialDots
    complete --> StepDots
    
    explanation --> ExplanationContent
    mapping --> MappingContent
    diagram --> DiagramContent
    
    ExplanationContent --> ScrollableContent
    MappingContent --> ScrollableContent
    DiagramContent --> ScrollableContent
```

Sources: [src/components/loading.tsx:25-44](), [src/components/loading.tsx:46-51]()

## Progress Tracking System

The loading component implements a three-step progress system that directly correlates with the backend's AI processing stages. Each step has distinct visual states and content display logic.

| Step | Backend Stage | Status Values | Visual Indicator |
|------|---------------|---------------|------------------|
| 1 | Repository Analysis | `explanation_sent`, `explanation`, `explanation_chunk` | Purple dot (active) |
| 2 | Component Mapping | `mapping_sent`, `mapping`, `mapping_chunk` | Second purple dot |
| 3 | Diagram Generation | `diagram_sent`, `diagram`, `diagram_chunk` | Third purple dot |

The `getStepNumber` function maps status strings to step numbers, while the `StepDots` component provides visual feedback for progress through the pipeline.

```mermaid
sequenceDiagram
    participant User
    participant Loading as "Loading Component"
    participant Stream as "Stream Response"
    participant StepDots as "StepDots Component"
    participant ScrollRef as "Scroll Container"
    
    User->>Loading: Initiate generation
    Loading->>StepDots: Update step=0 (idle)
    
    Stream->>Loading: status="explanation_sent"
    Loading->>StepDots: Update step=1
    Loading->>Loading: Show reasoning message
    
    Stream->>Loading: status="explanation_chunk"
    Loading->>ScrollRef: Auto-scroll to bottom
    Loading->>Loading: Display explanation content
    
    Stream->>Loading: status="mapping_sent"  
    Loading->>StepDots: Update step=2
    Loading->>Loading: Show mapping reasoning
    
    Stream->>Loading: status="mapping_chunk"
    Loading->>ScrollRef: Auto-scroll to bottom
    Loading->>Loading: Display mapping content
    
    Stream->>Loading: status="diagram_sent"
    Loading->>StepDots: Update step=3
    Loading->>Loading: Show diagram reasoning
    
    Stream->>Loading: status="diagram_chunk"
    Loading->>ScrollRef: Auto-scroll to bottom
    Loading->>Loading: Display diagram content
    
    Stream->>Loading: status="complete"
    Loading->>User: Generation complete
```

Sources: [src/components/loading.tsx:46-51](), [src/components/loading.tsx:65-78]()

## Status Message System

The loading component features two types of status messages: contextual status messages based on the current processing stage and humorous fallback messages that cycle automatically.

### Contextual Status Messages

The `getStatusDisplay` function provides stage-specific messages that inform users about the current processing activity:

- **Explanation Stage**: "Model is analyzing the repository structure and codebase..."
- **Mapping Stage**: "Model is identifying component relationships and dependencies..."  
- **Diagram Stage**: "Model is planning the diagram layout and connections..."

### Fallback Message Rotation

When not in a specific processing stage, the component cycles through 23 predefined humorous messages every 3 seconds, including technical insights and personality elements like "Prompt engineers needed -> Check out the GitHub" and "Finding the meaning of life...".

```mermaid
graph LR
    subgraph "Message Display Logic"
        StatusCheck{"Check Status"}
        ReasoningCheck{"Is Reasoning?"}
        ContextualMsg["Display Contextual Message"]
        FallbackMsg["Display Rotating Message"]
        SequentialDots["Show Animated Dots"]
    end
    
    StatusCheck --> ReasoningCheck
    ReasoningCheck -->|Yes| ContextualMsg
    ReasoningCheck -->|No| FallbackMsg
    ContextualMsg --> SequentialDots
    
    subgraph "Message Sources"
        messages["messages array (23 items)"]
        getStatusDisplay["getStatusDisplay function"]
        shouldShowReasoning["shouldShowReasoning function"]
    end
    
    FallbackMsg --> messages
    ContextualMsg --> getStatusDisplay
    ReasoningCheck --> shouldShowReasoning
```

Sources: [src/components/loading.tsx:5-23](), [src/components/loading.tsx:127-139](), [src/components/loading.tsx:141-177]()

## Real-time Content Display

The loading interface displays streaming content in three distinct sections, each corresponding to a stage of the AI processing pipeline. Content is displayed in scrollable containers with automatic scroll-to-bottom behavior.

### Content Section Structure

- **Explanation Section**: Repository structure analysis in plain text format
- **Mapping Section**: Component relationships displayed in preformatted text
- **Diagram Section**: Generated Mermaid.js code in preformatted blocks

The component implements auto-scrolling through a `useEffect` hook that monitors changes to explanation, mapping, and diagram content, ensuring users can see new content as it streams in.

```mermaid
graph TB
    subgraph "Content Display Architecture"
        scrollRef["scrollRef (useRef)"]
        ScrollContainer["Scrollable Container (max-h-400px)"]
        
        subgraph "Content Sections"
            ReasoningSection["Reasoning Section (conditional)"]
            ExplanationSection["Explanation Section"]
            MappingSection["Mapping Section (preformatted)"]
            DiagramSection["Diagram Section (preformatted)"]
        end
        
        subgraph "Auto-scroll Logic"
            useEffect1["useEffect: Content Monitor"]
            scrollToBottom["scrollTop = scrollHeight"]
        end
    end
    
    scrollRef --> ScrollContainer
    ScrollContainer --> ReasoningSection
    ScrollContainer --> ExplanationSection
    ScrollContainer --> MappingSection
    ScrollContainer --> DiagramSection
    
    ExplanationSection --> useEffect1
    MappingSection --> useEffect1
    DiagramSection --> useEffect1
    useEffect1 --> scrollToBottom
    scrollToBottom --> scrollRef
```

Sources: [src/components/loading.tsx:98-103](), [src/components/loading.tsx:206-244]()

## Toast Notification System

GitDiagram implements a toast notification system using the Sonner library for user engagement and feedback. The system includes star reminders and customized visual styling.

### Star Reminder Hook

The `useStarReminder` hook implements a delayed toast notification that encourages users to star the GitHub repository. It uses localStorage to prevent repeated notifications and includes a 5-second delay before displaying.

```mermaid
graph LR
    subgraph "useStarReminder Hook Flow"
        ComponentMount["Component Mount"]
        CheckStorage["Check localStorage"]
        HasShown{"hasShownStarReminder?"}
        SetTimeout["setTimeout (5000ms)"]
        ShowToast["Show Star Toast"]
        SetFlag["Set localStorage flag"]
        OpenGithub["Open GitHub (optional)"]
    end
    
    ComponentMount --> CheckStorage
    CheckStorage --> HasShown
    HasShown -->|No| SetTimeout
    HasShown -->|Yes| EndFlow["End"]
    SetTimeout --> ShowToast
    ShowToast --> SetFlag
    ShowToast -->|User clicks| OpenGithub
```

Sources: [src/hooks/useStarReminder.tsx:6-35]()

### Sonner Toast Configuration

The `Toaster` component provides custom styling for toast notifications, implementing the application's visual design system with purple color scheme and custom shadows.

Key styling features:
- Custom background: `bg-purple-100`
- Border styling: `shadow-[3px_3px_0_0_#000000] border-[2px] border-black`
- Action button styling: `bg-purple-200` with hover effects
- 5-second default duration

Sources: [src/components/ui/sonner.tsx:8-31]()

## Integration with Backend Streaming

The loading component integrates with the backend's server-sent events (SSE) stream from the `/generate/stream` endpoint. Status updates flow from the backend through the `useDiagram` hook to the Loading component.

```mermaid
graph TB
    subgraph "Backend Integration Flow"
        GenerateAPI["/generate/stream endpoint"]
        SSEStream["Server-Sent Events Stream"]
        useDiagramHook["useDiagram Hook"]
        LoadingComponent["Loading Component"]
        
        subgraph "Status Flow"
            BackendStatus["Backend Status Updates"]
            FrontendStatus["Frontend Status Display"]
            VisualUpdates["Visual Progress Updates"]
        end
    end
    
    GenerateAPI --> SSEStream
    SSEStream --> useDiagramHook
    useDiagramHook --> LoadingComponent
    
    BackendStatus --> FrontendStatus
    FrontendStatus --> VisualUpdates
    
    LoadingComponent --> BackendStatus
    LoadingComponent --> FrontendStatus
    LoadingComponent --> VisualUpdates
```

Sources: [src/components/loading.tsx:25-44](), [src/components/loading.tsx:80-86]()

---

# Page: Export and Customization

# Export and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/action-button.tsx](src/components/action-button.tsx)
- [src/components/copy-button.tsx](src/components/copy-button.tsx)
- [src/components/export-dropdown.tsx](src/components/export-dropdown.tsx)

</details>



This document covers the frontend export and customization features of GitDiagram, focusing on the user interface components that enable users to export generated diagrams and copy Mermaid.js code. These features provide multiple ways for users to save, share, and reuse their generated diagrams.

For information about diagram generation and modification, see [3.3](#3.3) and [2.4](#2.4). For broader UI component architecture, see [3.5](#3.5).

## Export System Architecture

The export system is built around a modular component architecture that provides multiple export options through a dropdown interface. The system supports both clipboard operations for Mermaid code and image downloads.

```mermaid
graph TD
    subgraph "Export Interface"
        ExportDropdown["ExportDropdown Component"]
        ActionButton["ActionButton Component"]
        CopyButton["CopyButton Component"]
    end
    
    subgraph "Export Operations"
        CopyMermaid["Copy Mermaid Code"]
        DownloadPNG["Download PNG Image"]
        ShowTimestamp["Show Last Generated"]
    end
    
    subgraph "UI Framework"
        Button["shadcn/ui Button"]
        Tooltip["Tooltip Components"]
        LucideIcons["Lucide React Icons"]
    end
    
    subgraph "Browser APIs"
        Clipboard["navigator.clipboard"]
        FileDownload["File Download API"]
    end
    
    ExportDropdown --> ActionButton
    ExportDropdown --> CopyButton
    ActionButton --> Button
    ActionButton --> Tooltip
    ActionButton --> LucideIcons
    CopyButton --> Button
    CopyButton --> Tooltip
    CopyButton --> LucideIcons
    
    ActionButton --> DownloadPNG
    CopyButton --> CopyMermaid
    ExportDropdown --> ShowTimestamp
    
    CopyMermaid --> Clipboard
    DownloadPNG --> FileDownload
```

**Sources:** [src/components/export-dropdown.tsx:1-36](), [src/components/action-button.tsx:1-47](), [src/components/copy-button.tsx:1-55]()

## Export Dropdown Component

The `ExportDropdown` component serves as the main container for export functionality, organizing export actions in a clean interface with timestamp information.

| Prop | Type | Purpose |
|------|------|---------|
| `onCopy` | `() => void` | Callback for copying Mermaid code |
| `lastGenerated` | `Date` | Timestamp of last diagram generation |
| `onExportImage` | `() => void` | Callback for PNG export |
| `isOpen` | `boolean` | Dropdown visibility state |

The component layout follows a responsive design pattern with flex containers that stack vertically on mobile and horizontally on larger screens:

```mermaid
graph LR
    subgraph "ExportDropdown Layout"
        Container["div.space-y-4"]
        ButtonRow["div.flex.flex-col.gap-3.sm:flex-row.sm:gap-4"]
        TimestampRow["div.flex.items-center"]
        
        Container --> ButtonRow
        Container --> TimestampRow
        
        subgraph "Button Actions"
            DownloadButton["ActionButton (Download PNG)"]
            CopyBtn["CopyButton (Copy Mermaid)"]
        end
        
        ButtonRow --> DownloadButton
        ButtonRow --> CopyBtn
        
        subgraph "Timestamp Display"
            LastGenText["span.text-sm.text-gray-700"]
        end
        
        TimestampRow --> LastGenText
    end
```

**Sources:** [src/components/export-dropdown.tsx:17-35]()

## Action Button Component

The `ActionButton` component provides a reusable button interface with consistent styling, tooltips, and icon support. It serves as the foundation for various export actions.

```mermaid
graph TD
    subgraph "ActionButton Structure"
        ActionButtonComp["ActionButton Component"]
        TooltipProvider["TooltipProvider"]
        Tooltip["Tooltip"]
        TooltipTrigger["TooltipTrigger"]
        TooltipContent["TooltipContent"]
        Button["Button (shadcn/ui)"]
        Icon["LucideIcon"]
        TextLabel["Optional Text Label"]
    end
    
    ActionButtonComp --> TooltipProvider
    TooltipProvider --> Tooltip
    Tooltip --> TooltipTrigger
    Tooltip --> TooltipContent
    TooltipTrigger --> Button
    Button --> Icon
    Button --> TextLabel
    
    subgraph "Styling Classes"
        BorderStyle["border-[3px] border-black"]
        BackgroundStyle["bg-purple-400"]
        ShadowStyle["shadow-[4px_4px_0_0_#000000]"]
        HoverStyle["hover:-translate-x-0.5 hover:-translate-y-0.5"]
    end
    
    Button --> BorderStyle
    Button --> BackgroundStyle
    Button --> ShadowStyle
    Button --> HoverStyle
```

The component implements a distinctive visual style with thick borders, drop shadows, and hover animations that create a tactile button experience.

**Sources:** [src/components/action-button.tsx:18-46]()

## Copy Button Implementation

The `CopyButton` component handles clipboard operations with visual feedback, implementing a state-based UI that shows confirmation when copy operations complete.

```mermaid
stateDiagram-v2
    [*] --> Default
    Default --> Copying : onClick()
    Copying --> Copied : setCopied(true)
    Copied --> Default : setTimeout(2000ms)
    
    state Default {
        [*] --> ShowFileTextIcon
        ShowFileTextIcon --> ShowCopyText
    }
    
    state Copied {
        [*] --> ShowCheckIcon
        ShowCheckIcon --> ShowCopiedText
    }
```

The component manages its own internal state for the copy confirmation feedback:

| State | Icon | Text | Duration |
|-------|------|------|----------|
| Default | `FileText` | "Copy Mermaid.js Code" | Persistent |
| Copied | `Check` | "Copied!" | 2 seconds |

**Sources:** [src/components/copy-button.tsx:15-22](), [src/components/copy-button.tsx:32-42]()

## Export Data Flow

The export system integrates with the broader diagram generation system to provide users with multiple output formats for their generated diagrams.

```mermaid
sequenceDiagram
    participant User
    participant ExportDropdown
    participant CopyButton
    participant ActionButton
    participant MermaidChart
    participant Browser
    
    User->>ExportDropdown: Click export options
    
    alt Copy Mermaid Code
        ExportDropdown->>CopyButton: onCopy()
        CopyButton->>MermaidChart: Get mermaid code
        MermaidChart-->>CopyButton: Return code string
        CopyButton->>Browser: navigator.clipboard.writeText()
        Browser-->>CopyButton: Success
        CopyButton->>CopyButton: setState(copied: true)
        Note over CopyButton: Show "Copied!" for 2s
    else Download PNG
        ExportDropdown->>ActionButton: onExportImage()
        ActionButton->>MermaidChart: Trigger PNG export
        MermaidChart->>Browser: Create download link
        Browser-->>User: Download PNG file
    end
    
    ExportDropdown->>ExportDropdown: Display lastGenerated timestamp
```

**Sources:** [src/components/export-dropdown.tsx:12-16](), [src/components/copy-button.tsx:18-21](), [src/components/action-button.tsx:30-32]()

## Integration with Diagram System

The export components integrate with the larger diagram visualization system through callback props that connect to the main diagram state management.

```mermaid
graph TB
    subgraph "Parent Components"
        RepoPage["Repo Page Component"]
        useDiagram["useDiagram Hook"]
        MermaidChart["MermaidChart Component"]
    end
    
    subgraph "Export System"
        ExportDropdown["ExportDropdown"]
        CopyButton["CopyButton"]
        ActionButton["ActionButton"]
    end
    
    subgraph "Export Operations"
        CopyOperation["Copy Mermaid Code"]
        ImageExport["PNG Export"]
        TimestampDisplay["Last Generated Display"]
    end
    
    RepoPage --> useDiagram
    useDiagram --> MermaidChart
    MermaidChart --> ExportDropdown
    
    ExportDropdown --> CopyButton
    ExportDropdown --> ActionButton
    
    CopyButton --> CopyOperation
    ActionButton --> ImageExport
    ExportDropdown --> TimestampDisplay
    
    useDiagram -.->|"Provides lastGenerated"| TimestampDisplay
    MermaidChart -.->|"Provides diagram code"| CopyOperation
    MermaidChart -.->|"Handles PNG export"| ImageExport
```

**Sources:** [src/components/export-dropdown.tsx:5-10](), [src/components/action-button.tsx:10-16](), [src/components/copy-button.tsx:11-13]()

---

# Page: Backend API Integration

# Backend API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/fetch-backend.ts](src/lib/fetch-backend.ts)

</details>



This document details how the GitDiagram frontend communicates with the backend API to generate, modify, and estimate the cost of diagram generation. It specifically covers the API client implementation, request/response interfaces, and caching integration. For information on the backend implementation of these endpoints, see [Backend System](#2) and [Generate API Endpoint](#2.2). For streaming diagram generation functionality, see [Diagram Generation Hook](#3.3).

## Overview

The GitDiagram frontend relies on a dedicated API client module to communicate with the backend services. This module handles non-streaming requests to generate diagrams, modify existing diagrams, and estimate generation costs, while also integrating with the frontend's caching system. The `fetch-backend.ts` module provides simplified API functions that abstract the HTTP communication and handle caching automatically.

```mermaid
flowchart TD
    subgraph "Frontend Components"
        UI["UI Components"]
        DiagramHook["useDiagram Hook"]
    end
    
    subgraph "API Integration"
        APIClient["fetch-backend.ts"]
        ResponseInterfaces["Response Interfaces"]
    end
    
    subgraph "Backend Services"
        GenerateEndpoint["/generate Endpoint"]
        ModifyEndpoint["/modify Endpoint"]
        CostEndpoint["/generate/cost Endpoint"]
    end
    
    subgraph "Caching System"
        CacheActions["Server Actions"]
        DB[(Database)]
    end
    
    UI --> DiagramHook
    DiagramHook --> APIClient
    APIClient --> ResponseInterfaces
    APIClient --> GenerateEndpoint
    APIClient --> ModifyEndpoint
    APIClient --> CostEndpoint
    APIClient --> CacheActions
    CacheActions --> DB
```

Sources: [src/lib/fetch-backend.ts:1-167]()

## API Client Functions

The frontend integrates with three main backend endpoints through dedicated functions in the `fetch-backend.ts` module:

| Function | Endpoint | Purpose | Parameters |
|----------|----------|---------|------------|
| `generateAndCacheDiagram` | `/generate` | Creates a new diagram from a GitHub repository | username, repo, github_pat (optional), instructions (optional), api_key (optional) |
| `modifyAndCacheDiagram` | `/modify` | Modifies an existing diagram based on instructions | username, repo, instructions |
| `getCostOfGeneration` | `/generate/cost` | Estimates the token cost for generating a diagram | username, repo, instructions, github_pat (optional) |

Sources: [src/lib/fetch-backend.ts:25-166]()

## Request-Response Flow

The following sequence diagram demonstrates the typical flow of a diagram generation request:

```mermaid
sequenceDiagram
    participant Frontend as "Frontend Component"
    participant DiagramHook as "useDiagram Hook"
    participant APIClient as "fetch-backend.ts"
    participant BackendAPI as "Backend API"
    participant CacheAction as "Server Action"
    participant Database as "Database"
    
    Frontend->>DiagramHook: Request diagram generation
    DiagramHook->>APIClient: Call generateAndCacheDiagram()
    APIClient->>BackendAPI: POST /generate with repository details
    BackendAPI-->>APIClient: Return diagram and explanation
    
    alt Success
        APIClient->>CacheAction: Call cacheDiagramAndExplanation()
        CacheAction->>Database: Store diagram and explanation
        APIClient-->>DiagramHook: Return diagram
    else Error
        APIClient-->>DiagramHook: Return error details
    end
    
    DiagramHook-->>Frontend: Update UI with result
```

Sources: [src/lib/fetch-backend.ts:25-73]()

## Response Interfaces

The API client defines three interfaces to handle different response types:

```typescript
interface GenerateApiResponse {
  error?: string;
  diagram?: string;
  explanation?: string;
  token_count?: number;
  requires_api_key?: boolean;
}

interface ModifyApiResponse {
  error?: string;
  diagram?: string;
}

interface CostApiResponse {
  error?: string;
  cost?: string;
}
```

These interfaces clearly define the expected structure of API responses, enabling type-safe handling of response data throughout the application.

Sources: [src/lib/fetch-backend.ts:7-23]()

## Diagram Generation and Caching

The `generateAndCacheDiagram` function handles the entire process of requesting a diagram from the backend and storing it in the database:

```mermaid
flowchart TD
    Start(["Start"])
    Fetch["Fetch from /generate endpoint"]
    CheckRateLimit{"Rate limited?"}
    CheckError{"Error response?"}
    CacheDiagram["Cache diagram & explanation"]
    Return["Return diagram"]
    ReturnError["Return error"]
    End(["End"])
    
    Start --> Fetch
    Fetch --> CheckRateLimit
    
    CheckRateLimit -->|Yes| ReturnError
    CheckRateLimit -->|No| CheckError
    
    CheckError -->|Yes| ReturnError
    CheckError -->|No| CacheDiagram
    
    CacheDiagram --> Return
    ReturnError --> End
    Return --> End
```

Sources: [src/lib/fetch-backend.ts:25-73]()

## Diagram Modification Process

The `modifyAndCacheDiagram` function retrieves an existing diagram from the cache, sends it to the backend for modification, and then stores the updated result:

```mermaid
flowchart TD
    Start(["Start"])
    GetCached["Get cached diagram & explanation"]
    CheckCache{"Cache exists?"}
    SendModify["POST to /modify with\ncurrent diagram & instructions"]
    CheckRateLimit{"Rate limited?"}
    CheckError{"Error response?"}
    CacheDiagram["Cache modified diagram"]
    Return["Return modified diagram"]
    ReturnError["Return error"]
    End(["End"])
    
    Start --> GetCached
    GetCached --> CheckCache
    
    CheckCache -->|No| ReturnError
    CheckCache -->|Yes| SendModify
    
    SendModify --> CheckRateLimit
    
    CheckRateLimit -->|Yes| ReturnError
    CheckRateLimit -->|No| CheckError
    
    CheckError -->|Yes| ReturnError
    CheckError -->|No| CacheDiagram
    
    CacheDiagram --> Return
    ReturnError --> End
    Return --> End
```

Sources: [src/lib/fetch-backend.ts:75-129]()

## Cost Estimation

Before generating a potentially expensive diagram, the frontend can estimate the cost using the `getCostOfGeneration` function:

```mermaid
flowchart TD
    Start(["Start"])
    FetchCost["Fetch from /generate/cost endpoint"]
    CheckRateLimit{"Rate limited?"}
    Return["Return cost estimate"]
    ReturnError["Return error"]
    End(["End"])
    
    Start --> FetchCost
    FetchCost --> CheckRateLimit
    
    CheckRateLimit -->|Yes| ReturnError
    CheckRateLimit -->|No| Return
    
    ReturnError --> End
    Return --> End
```

Sources: [src/lib/fetch-backend.ts:131-166]()

## Error Handling

The API client handles several error cases:

1. **Rate limiting**: Detects HTTP 429 responses and returns appropriate error messages
2. **API errors**: Passes through error messages from the backend
3. **Network/client errors**: Catches exceptions during fetch operations and returns generic error messages

Each function in the API client includes try/catch blocks and specific handling for rate limiting responses.

Sources: [src/lib/fetch-backend.ts:51-53](), [src/lib/fetch-backend.ts:69-72](), [src/lib/fetch-backend.ts:107-109](), [src/lib/fetch-backend.ts:155-157]()

## Backend URL Configuration

The API client determines the backend URL using environment variables:

```typescript
const baseUrl = process.env.NEXT_PUBLIC_API_DEV_URL ?? "https://api.gitdiagram.com";
```

This allows for different backend endpoints in development and production environments.

Sources: [src/lib/fetch-backend.ts:33-34](), [src/lib/fetch-backend.ts:89-90](), [src/lib/fetch-backend.ts:138-139]()

## Integration with Caching System

The API client integrates with the application's caching system through server actions:

```mermaid
flowchart TD
    subgraph "API Client"
        Generate["generateAndCacheDiagram()"]
        Modify["modifyAndCacheDiagram()"]
    end
    
    subgraph "Server Actions"
        CacheDiagram["cacheDiagramAndExplanation()"]
        GetCachedDiagram["getCachedDiagram()"]
        GetCachedExplanation["getCachedExplanation()"]
    end
    
    subgraph "Database"
        DB[(Database)]
    end
    
    Generate --> CacheDiagram
    Modify --> GetCachedDiagram
    Modify --> GetCachedExplanation
    Modify --> CacheDiagram
    
    CacheDiagram --> DB
    GetCachedDiagram --> DB
    GetCachedExplanation --> DB
```

For more information on the database and caching implementation, see [Database and Caching](#3.9).

Sources: [src/lib/fetch-backend.ts:62-67](), [src/lib/fetch-backend.ts:82-83](), [src/lib/fetch-backend.ts:118-123]()

---

# Page: Database and Caching

# Database and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/_actions/cache.ts](src/app/_actions/cache.ts)
- [src/server/db/schema.ts](src/server/db/schema.ts)

</details>



This document covers the database schema and caching system used by GitDiagram to store generated diagrams and avoid redundant AI processing. The system uses PostgreSQL with Drizzle ORM and Next.js server actions to provide efficient diagram retrieval and storage.

For information about the backend API endpoints that interact with this caching system, see [Generate API Endpoint](#2.2). For details about the frontend components that consume cached data, see [Backend API Integration](#3.8).

## Database Schema

GitDiagram uses a PostgreSQL database with a single table for caching generated diagrams and their explanations. The schema is defined using Drizzle ORM with a multi-project schema pattern.

### diagramCache Table Structure

```mermaid
erDiagram
    diagramCache {
        varchar username PK "GitHub username (256 chars)"
        varchar repo PK "Repository name (256 chars)"
        varchar diagram "Mermaid diagram code (10000 chars)"
        varchar explanation "AI-generated explanation (10000 chars)"
        timestamp createdAt "Creation timestamp with timezone"
        timestamp updatedAt "Last update timestamp"
        boolean usedOwnKey "Whether user provided own OpenAI key"
    }
```

The table uses a composite primary key combining `username` and `repo`, ensuring one cached diagram per repository. The `diagram` field stores the Mermaid diagram code, while `explanation` contains the AI-generated repository analysis.

Sources: [src/server/db/schema.ts:21-41]()

## Server Actions for Cache Operations

The caching system provides four main server actions for interacting with the database from the frontend:

| Function | Purpose | Parameters | Return Type |
|----------|---------|------------|-------------|
| `getCachedDiagram` | Retrieve cached diagram | `username`, `repo` | `string \| null` |
| `getCachedExplanation` | Retrieve cached explanation | `username`, `repo` | `string \| null` |
| `cacheDiagramAndExplanation` | Store/update cache entry | `username`, `repo`, `diagram`, `explanation`, `usedOwnKey` | `void` |
| `getDiagramStats` | Get usage statistics | None | Statistics object |

### Cache Retrieval Flow

```mermaid
sequenceDiagram
    participant Frontend as "Frontend Component"
    participant ServerAction as "getCachedDiagram"
    participant DB as "PostgreSQL diagramCache"
    
    Frontend->>ServerAction: "getCachedDiagram(username, repo)"
    ServerAction->>DB: "SELECT * FROM diagramCache WHERE username = ? AND repo = ?"
    DB-->>ServerAction: "Return matching record or null"
    ServerAction-->>Frontend: "Return diagram string or null"
    
    Note over ServerAction,DB: Uses AND condition with eq() operators
    Note over ServerAction: Error handling returns null on failure
```

Sources: [src/app/_actions/cache.ts:8-23](), [src/app/_actions/cache.ts:25-40]()

### Cache Storage with Upsert Logic

The `cacheDiagramAndExplanation` function uses Drizzle's `onConflictDoUpdate` to implement upsert behavior:

```mermaid
flowchart TD
    Start["cacheDiagramAndExplanation called"]
    Insert["db.insert(diagramCache).values(...)"]
    Conflict{"Primary key conflict?"}
    Update["onConflictDoUpdate: Update existing record"]
    SetTimestamp["Set updatedAt = new Date()"]
    Success["Cache operation complete"]
    Error["Log error and continue"]
    
    Start --> Insert
    Insert --> Conflict
    Conflict -->|"No conflict"| Success
    Conflict -->|"username + repo exists"| Update
    Update --> SetTimestamp
    SetTimestamp --> Success
    Insert -->|"Database error"| Error
    Update -->|"Database error"| Error
```

The upsert operation updates the `diagram`, `explanation`, `usedOwnKey`, and `updatedAt` fields when a record already exists for the given username/repo combination.

Sources: [src/app/_actions/cache.ts:42-71]()

## Usage Statistics and Analytics

The system tracks usage patterns through the `getDiagramStats` function, which aggregates data about user behavior:

```mermaid
graph LR
    subgraph "Statistics Query"
        TotalCount["COUNT(*) as totalDiagrams"]
        OwnKeyCount["COUNT(CASE WHEN usedOwnKey = true) as ownKeyUsers"]
        FreeCount["COUNT(CASE WHEN usedOwnKey = false) as freeUsers"]
    end
    
    diagramCacheTable["diagramCache table"] --> TotalCount
    diagramCacheTable --> OwnKeyCount
    diagramCacheTable --> FreeCount
    
    TotalCount --> StatsObject["Statistics Object"]
    OwnKeyCount --> StatsObject
    FreeCount --> StatsObject
```

The statistics distinguish between users who provided their own OpenAI API keys versus those using the service's keys, enabling usage monitoring and cost analysis.

Sources: [src/app/_actions/cache.ts:73-88]()

## Database Configuration and Schema Management

The database schema uses Drizzle ORM's multi-project schema feature with a table creator that prefixes all tables with `gitdiagram_`:

```mermaid
graph TD
    pgTableCreator["pgTableCreator((name) => `gitdiagram_${name}`)"]
    createTable["createTable function"]
    diagramCacheTable["gitdiagram_diagram_cache table"]
    
    pgTableCreator --> createTable
    createTable --> diagramCacheTable
    
    subgraph "Table Configuration"
        PrimaryKey["Composite Primary Key: username + repo"]
        Timestamps["Auto-managed timestamps with timezone"]
        DefaultValues["Default values for explanation and usedOwnKey"]
    end
    
    diagramCacheTable --> PrimaryKey
    diagramCacheTable --> Timestamps
    diagramCacheTable --> DefaultValues
```

The schema includes automatic timestamp management with `createdAt` set to `CURRENT_TIMESTAMP` and `updatedAt` using the `$onUpdate` modifier to track when records are modified.

Sources: [src/server/db/schema.ts:19-41]()

## Error Handling and Resilience

All cache operations implement error handling that logs failures but allows the application to continue functioning:

- Cache misses return `null` rather than throwing exceptions
- Database errors are logged to console but don't crash the application
- The frontend can gracefully handle cache misses by falling back to API generation

This design ensures that caching failures don't prevent diagram generation, maintaining system availability even when the database is unavailable.

Sources: [src/app/_actions/cache.ts:19-22](), [src/app/_actions/cache.ts:37-40](), [src/app/_actions/cache.ts:68-70]()

---

# Page: Deployment and Infrastructure

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [backend/Dockerfile](backend/Dockerfile)
- [backend/deploy.sh](backend/deploy.sh)
- [backend/entrypoint.sh](backend/entrypoint.sh)
- [backend/nginx/api.conf](backend/nginx/api.conf)
- [backend/nginx/setup_nginx.sh](backend/nginx/setup_nginx.sh)
- [docker-compose.yml](docker-compose.yml)

</details>



This document covers the production deployment architecture and infrastructure configuration for GitDiagram. It includes the Nginx reverse proxy setup, Docker containerization, automated deployment pipeline, and SSL/TLS configuration. For information about the backend FastAPI application itself, see [Backend System](#2). For frontend deployment on Vercel, see [Frontend System](#3).

## Infrastructure Overview

The GitDiagram backend is deployed on AWS EC2 with Nginx as a reverse proxy, using Docker for containerization and GitHub Actions for automated deployment.

### Production Architecture

```mermaid
graph TB
    subgraph "External Traffic"
        Client["Client Requests"]
        DNS["api.gitdiagram.com"]
    end
    
    subgraph "EC2 Instance"
        subgraph "Nginx Layer"
            NginxSSL["Nginx SSL Termination<br/>:443"]
            NginxProxy["Nginx Reverse Proxy<br/>api.conf"]
        end
        
        subgraph "Docker Environment"
            DockerCompose["docker-compose.yml"]
            APIContainer["FastAPI Container<br/>:8000"]
            Entrypoint["entrypoint.sh"]
        end
        
        subgraph "File System"
            AppCode["/app (mounted volume)"]
            NginxConfig["/etc/nginx/sites-enabled/api"]
            SSLCerts["/etc/letsencrypt/"]
        end
    end
    
    subgraph "CI/CD Pipeline"
        GitHubActions["GitHub Actions<br/>deploy.yml"]
        DeployScript["deploy.sh"]
        SetupScript["setup_nginx.sh"]
    end
    
    subgraph "External Services"
        LetsEncrypt["Let's Encrypt<br/>SSL Certificates"]
        DockerHub["Docker Registry"]
    end
    
    Client --> DNS
    DNS --> NginxSSL
    NginxSSL --> NginxProxy
    NginxProxy --> APIContainer
    
    GitHubActions --> DeployScript
    DeployScript --> DockerCompose
    DeployScript --> SetupScript
    SetupScript --> NginxConfig
    
    DockerCompose --> APIContainer
    APIContainer --> Entrypoint
    APIContainer --> AppCode
    
    NginxSSL --> SSLCerts
    SSLCerts --> LetsEncrypt
    DockerCompose --> DockerHub
```

Sources: [backend/nginx/api.conf:1-56](), [docker-compose.yml:1-15](), [.github/workflows/deploy.yml:1-36]()

## Nginx Reverse Proxy Configuration

The Nginx configuration handles SSL termination, request routing, and Server-Sent Events (SSE) support for streaming diagram generation.

### Core Proxy Configuration

The main Nginx configuration is defined in `api.conf` and serves `api.gitdiagram.com`:

| Configuration Aspect | Value | Purpose |
|---------------------|-------|---------|
| Server Name | `api.gitdiagram.com` | Primary domain |
| SSL Port | 443 | HTTPS traffic |
| Backend Port | 8000 | FastAPI application |
| Allowed Methods | GET, POST, OPTIONS | API endpoint security |
| Allowed Paths | `/generate/*`, `/modify` | Endpoint whitelist |

### SSL and Security Settings

```mermaid
graph LR
    subgraph "SSL Configuration"
        CertBot["Certbot Management"]
        FullChain["/etc/letsencrypt/live/api.gitdiagram.com/fullchain.pem"]
        PrivKey["/etc/letsencrypt/live/api.gitdiagram.com/privkey.pem"]
        SSLOptions["/etc/letsencrypt/options-ssl-nginx.conf"]
        DHParam["/etc/letsencrypt/ssl-dhparams.pem"]
    end
    
    subgraph "Security Headers"
        HostValidation["Host Header Validation"]
        MethodRestriction["HTTP Method Filtering"]
        ConnectionClose["Invalid Request Handling (444)"]
    end
    
    CertBot --> FullChain
    CertBot --> PrivKey
    CertBot --> SSLOptions
    CertBot --> DHParam
    
    HostValidation --> ConnectionClose
    MethodRestriction --> ConnectionClose
```

The configuration implements several security measures:
- Host header validation at [backend/nginx/api.conf:5-7]()
- HTTP method restrictions at [backend/nginx/api.conf:11-13]()
- Invalid request rejection with status code 444 at [backend/nginx/api.conf:29-30]()

### Server-Sent Events Support

SSE configuration for streaming diagram generation:

```nginx
# Disable buffering for SSE
proxy_buffering off;
proxy_cache off;

# Required headers for SSE  
proxy_set_header Connection '';
proxy_http_version 1.1;
```

Defined at [backend/nginx/api.conf:19-25]() with extended timeout settings at [backend/nginx/api.conf:34-38]().

Sources: [backend/nginx/api.conf:1-56](), [backend/nginx/setup_nginx.sh:12-25]()

## Docker Container Setup

The FastAPI backend runs in a Docker container with environment-specific configuration for development and production modes.

### Container Configuration

```mermaid
graph TD
    subgraph "Docker Build Process"
        Dockerfile["Dockerfile"]
        BaseImage["python:3.12-slim"]
        Requirements["requirements.txt"]
        AppCode["Application Code"]
        EntrypointScript["entrypoint.sh"]
    end
    
    subgraph "Runtime Configuration"
        EnvVar["ENVIRONMENT variable"]
        DevMode["Development Mode<br/>--reload"]
        ProdMode["Production Mode<br/>--workers 2<br/>--loop uvloop"]
    end
    
    subgraph "Docker Compose"
        ComposeFile["docker-compose.yml"]
        VolumeMount["./backend:/app"]
        PortMapping["8000:8000"]
        EnvFile[".env file"]
    end
    
    Dockerfile --> BaseImage
    Dockerfile --> Requirements
    Dockerfile --> AppCode
    Dockerfile --> EntrypointScript
    
    EntrypointScript --> EnvVar
    EnvVar --> DevMode
    EnvVar --> ProdMode
    
    ComposeFile --> VolumeMount
    ComposeFile --> PortMapping
    ComposeFile --> EnvFile
```

### Environment-Specific Startup

The `entrypoint.sh` script handles different startup configurations:

| Environment | Workers | Features | Use Case |
|------------|---------|----------|----------|
| development | 1 | `--reload`, volume mounting | Local development |
| production | 2 | `--loop uvloop`, `--http httptools` | Production deployment |

Development mode startup at [backend/entrypoint.sh:5-7]():
```bash
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Production mode startup at [backend/entrypoint.sh:8-16]():
```bash
exec uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --timeout-keep-alive 300 \
    --workers 2 \
    --loop uvloop \
    --http httptools
```

Sources: [backend/Dockerfile:1-29](), [backend/entrypoint.sh:1-20](), [docker-compose.yml:1-15]()

## Deployment Pipeline

The automated deployment pipeline uses GitHub Actions to deploy backend changes to EC2.

### CI/CD Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GitHub as "GitHub Repository"
    participant Actions as "GitHub Actions"
    participant EC2 as "EC2 Instance"
    participant Docker as "Docker Containers"
    participant Nginx as "Nginx Service"
    
    Dev->>GitHub: "Push to main branch"
    GitHub->>Actions: "Trigger deploy.yml workflow"
    
    Note over Actions: "Concurrency group: production<br/>Cancel in-progress: true"
    
    Actions->>EC2: "SSH connection (ubuntu user)"
    Actions->>EC2: "cd ~/gitdiagram"
    Actions->>EC2: "git fetch & reset --hard origin/main"
    
    Actions->>EC2: "chmod +x ./backend/nginx/setup_nginx.sh"
    Actions->>EC2: "sudo ./backend/nginx/setup_nginx.sh"
    EC2->>Nginx: "Copy api.conf & reload configuration"
    
    Actions->>EC2: "chmod +x ./backend/deploy.sh"
    Actions->>EC2: "./backend/deploy.sh"
    
    EC2->>Docker: "docker-compose down"
    EC2->>Docker: "ENVIRONMENT=production docker-compose up --build -d"
    EC2->>Docker: "docker image prune -f"
    
    EC2-->>Actions: "Deployment complete"
    Actions-->>GitHub: "Workflow status"
```

### Deployment Trigger Conditions

The workflow is configured with specific trigger conditions at [.github/workflows/deploy.yml:3-8]():

- **Branch**: Only `main` branch pushes
- **Paths**: Only changes to `backend/**` or `.github/workflows/**`
- **Concurrency**: Single deployment at a time with `cancel-in-progress: true`

### Deployment Script Execution

The `deploy.sh` script performs the following operations:

1. **Code Update**: `git pull origin main` at [backend/deploy.sh:10]()
2. **Container Management**: 
   - `docker-compose down` at [backend/deploy.sh:13]()
   - `ENVIRONMENT=production docker-compose up --build -d` at [backend/deploy.sh:14]()
3. **Cleanup**: `docker image prune -f` at [backend/deploy.sh:17]()

Sources: [.github/workflows/deploy.yml:1-36](), [backend/deploy.sh:1-24]()

## Environment Configuration

The application supports two distinct environments with different configurations and startup parameters.

### Environment Variables

| Variable | Development | Production | Purpose |
|----------|-------------|-------------|---------|
| `ENVIRONMENT` | `development` | `production` | Runtime mode selection |
| Port | 8000 | 8000 | Container port mapping |
| Workers | 1 (with reload) | 2 (optimized) | Process management |

### Container Runtime Differences

```mermaid
graph TB
    subgraph "Environment Detection"
        EnvCheck["ENVIRONMENT variable check"]
        DevPath["development path"]
        ProdPath["production path"]
        ErrorPath["Invalid environment"]
    end
    
    subgraph "Development Configuration"
        DevUvicorn["uvicorn app.main:app"]
        DevHost["--host 0.0.0.0"]
        DevPort["--port 8000"]
        DevReload["--reload"]
        DevVolume["Volume mounting enabled"]
    end
    
    subgraph "Production Configuration"
        ProdUvicorn["uvicorn app.main:app"]
        ProdHost["--host 0.0.0.0"]
        ProdPort["--port 8000"]
        ProdTimeout["--timeout-keep-alive 300"]
        ProdWorkers["--workers 2"]
        ProdLoop["--loop uvloop"]
        ProdHTTP["--http httptools"]
    end
    
    EnvCheck --> DevPath
    EnvCheck --> ProdPath
    EnvCheck --> ErrorPath
    
    DevPath --> DevUvicorn
    DevUvicorn --> DevHost
    DevUvicorn --> DevPort
    DevUvicorn --> DevReload
    DevUvicorn --> DevVolume
    
    ProdPath --> ProdUvicorn
    ProdUvicorn --> ProdHost
    ProdUvicorn --> ProdPort
    ProdUvicorn --> ProdTimeout
    ProdUvicorn --> ProdWorkers
    ProdUvicorn --> ProdLoop
    ProdUvicorn --> ProdHTTP
```

The environment detection logic is implemented at [backend/entrypoint.sh:3-19]() with error handling for invalid environment values.

Sources: [backend/entrypoint.sh:1-20](), [docker-compose.yml:10-14]()

## SSL/TLS and Security Configuration

The production deployment implements comprehensive security measures including SSL/TLS encryption and request filtering.

### Certificate Management

SSL certificates are managed automatically through Let's Encrypt integration:

- **Certificate Path**: `/etc/letsencrypt/live/api.gitdiagram.com/fullchain.pem`
- **Private Key Path**: `/etc/letsencrypt/live/api.gitdiagram.com/privkey.pem`
- **SSL Options**: `/etc/letsencrypt/options-ssl-nginx.conf`
- **DH Parameters**: `/etc/letsencrypt/ssl-dhparams.pem`

Defined at [backend/nginx/api.conf:40-44]().

### Security Policies

The Nginx configuration implements multiple security layers:

| Security Feature | Implementation | Configuration |
|-----------------|----------------|---------------|
| Host Validation | Regex pattern matching | `$host !~ ^(api.gitdiagram.com)$` |
| Method Filtering | Whitelist approach | `GET\|POST\|OPTIONS` only |
| Path Restrictions | Endpoint-specific routing | `/generate/*`, `/modify` only |
| Connection Handling | Invalid request rejection | HTTP 444 (no response) |
| HTTPS Redirect | Automatic HTTP→HTTPS | 301 redirect for port 80 |

The HTTP-to-HTTPS redirect is configured at [backend/nginx/api.conf:47-55]().

Sources: [backend/nginx/api.conf:1-56](), [backend/nginx/setup_nginx.sh:1-25]()

---

# Page: Nginx and Reverse Proxy

# Nginx and Reverse Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [backend/entrypoint.sh](backend/entrypoint.sh)
- [backend/nginx/api.conf](backend/nginx/api.conf)
- [backend/nginx/setup_nginx.sh](backend/nginx/setup_nginx.sh)

</details>



This document covers the Nginx reverse proxy configuration that serves as the entry point for GitDiagram's backend API. The reverse proxy handles SSL termination, request routing, and specialized configuration for server-sent events (SSE) streaming. For information about the FastAPI backend application that sits behind this proxy, see [Backend System](#2). For Docker containerization and overall deployment process, see [Docker and Deployment](#4.2).

## System Purpose and Architecture

The Nginx reverse proxy serves as the primary gateway for the GitDiagram API, running on `api.gitdiagram.com`. It forwards requests to the FastAPI application running on `localhost:8000` while providing SSL termination, security filtering, and optimized configuration for streaming responses.

### Request Flow Architecture

```mermaid
flowchart TD
    Client["Client Applications<br/>(Frontend, curl, etc.)"]
    Internet["Internet<br/>(HTTPS/HTTP)"]
    Nginx["Nginx Reverse Proxy<br/>api.gitdiagram.com:443/80"]
    FastAPI["FastAPI Application<br/>127.0.0.1:8000"]
    
    Client --> Internet
    Internet --> Nginx
    Nginx -->|"proxy_pass"| FastAPI
    
    subgraph "SSL/Security Layer"
        SSL["SSL Certificate<br/>(Let's Encrypt)"]
        HostCheck["Host Header Validation"]
        MethodCheck["HTTP Method Filtering"]
    end
    
    subgraph "Proxy Configuration"
        SSEConfig["SSE Configuration<br/>(proxy_buffering off)"]
        Timeouts["Timeout Settings<br/>(300s)"]
        ProxyParams["Proxy Parameters"]
    end
    
    Nginx --> SSL
    Nginx --> HostCheck
    Nginx --> MethodCheck
    Nginx --> SSEConfig
    Nginx --> Timeouts
    Nginx --> ProxyParams
```

Sources: [backend/nginx/api.conf:1-56]()

## SSL Configuration and HTTPS Handling

The Nginx configuration implements SSL termination using Let's Encrypt certificates with automatic HTTP to HTTPS redirection.

### SSL Setup

| Configuration | Value | Purpose |
|---------------|-------|---------|
| SSL Certificate | `/etc/letsencrypt/live/api.gitdiagram.com/fullchain.pem` | Public certificate chain |
| SSL Private Key | `/etc/letsencrypt/live/api.gitdiagram.com/privkey.pem` | Private key for decryption |
| SSL Options | `/etc/letsencrypt/options-ssl-nginx.conf` | Let's Encrypt recommended settings |
| SSL DH Params | `/etc/letsencrypt/ssl-dhparams.pem` | Diffie-Hellman parameters |

The configuration includes two server blocks: one for HTTPS (port 443) and one for HTTP (port 80) that redirects to HTTPS:

```mermaid
flowchart LR
    HTTPRequest["HTTP Request<br/>:80"]
    HTTPSRequest["HTTPS Request<br/>:443"]
    Redirect301["301 Redirect<br/>to HTTPS"]
    SSLTermination["SSL Termination<br/>& Processing"]
    
    HTTPRequest --> Redirect301
    Redirect301 --> HTTPSRequest
    HTTPSRequest --> SSLTermination
```

Sources: [backend/nginx/api.conf:40-56]()

## Reverse Proxy Configuration

The core reverse proxy functionality routes specific API endpoints to the FastAPI backend while implementing strict security controls.

### Endpoint Routing

The configuration uses a regex location block to match only valid API endpoints:

- `/generate` - Main diagram generation endpoint
- `/generate/cost` - Cost estimation endpoint  
- `/generate/stream` - Streaming diagram generation
- `/modify` - Diagram modification endpoint
- Root `/` - Basic health checks

```mermaid
flowchart TD
    IncomingRequest["Incoming Request"]
    LocationMatch{"Location Match<br/>~^/(generate(/cost|/stream)?|modify|)?$"}
    ProxyPass["proxy_pass<br/>http://127.0.0.1:8000"]
    Return444["Return 444<br/>(Connection Close)"]
    
    IncomingRequest --> LocationMatch
    LocationMatch -->|Match| ProxyPass
    LocationMatch -->|No Match| Return444
    
    subgraph "Valid Endpoints"
        GenerateEndpoint["/generate"]
        GenerateCost["/generate/cost"]  
        GenerateStream["/generate/stream"]
        ModifyEndpoint["/modify"]
        RootEndpoint["/"]
    end
    
    LocationMatch --> GenerateEndpoint
    LocationMatch --> GenerateCost
    LocationMatch --> GenerateStream
    LocationMatch --> ModifyEndpoint
    LocationMatch --> RootEndpoint
```

Sources: [backend/nginx/api.conf:10-26](), [backend/nginx/api.conf:29-32]()

## Server-Sent Events (SSE) Support

The configuration includes specialized settings for server-sent events streaming, which is crucial for the `/generate/stream` endpoint that provides real-time updates during diagram generation.

### SSE Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `proxy_buffering` | `off` | Disables response buffering for immediate streaming |
| `proxy_cache` | `off` | Prevents caching of streaming responses |
| `proxy_set_header Connection` | `''` | Removes connection header for HTTP/1.1 |
| `proxy_http_version` | `1.1` | Forces HTTP/1.1 for persistent connections |

```mermaid
sequenceDiagram
    participant Client
    participant Nginx as "Nginx Proxy"
    participant FastAPI as "FastAPI (/generate/stream)"
    
    Client->>Nginx: POST /generate/stream
    Note over Nginx: proxy_buffering off<br/>proxy_cache off
    Nginx->>FastAPI: Forward request
    FastAPI-->>Nginx: SSE chunk 1
    Nginx-->>Client: Stream chunk 1 (immediate)
    FastAPI-->>Nginx: SSE chunk 2  
    Nginx-->>Client: Stream chunk 2 (immediate)
    FastAPI-->>Nginx: SSE chunk N
    Nginx-->>Client: Stream chunk N (immediate)
    FastAPI->>Nginx: Close connection
    Nginx->>Client: Close connection
```

Sources: [backend/nginx/api.conf:19-26]()

## Security Measures

The Nginx configuration implements multiple layers of security filtering to protect the backend API.

### Host Header Validation

```mermaid
flowchart TD
    Request["Incoming Request"]
    HostCheck{"Host Header Check<br/>$host == api.gitdiagram.com"}
    ValidHost["Process Request"]
    InvalidHost["Return 444<br/>(Silent Drop)"]
    
    Request --> HostCheck
    HostCheck -->|Valid| ValidHost
    HostCheck -->|Invalid| InvalidHost
```

### HTTP Method Filtering

Only `GET`, `POST`, and `OPTIONS` methods are allowed for API endpoints. All other methods receive a 444 response (connection close without response).

### Timeout Configuration

| Timeout Type | Value | Purpose |
|-------------|-------|---------|
| `proxy_connect_timeout` | 300s | Time to establish backend connection |
| `proxy_send_timeout` | 300s | Time to send request to backend |
| `proxy_read_timeout` | 300s | Time to read response from backend |
| `send_timeout` | 300s | Time to send response to client |

Sources: [backend/nginx/api.conf:4-7](), [backend/nginx/api.conf:11-13](), [backend/nginx/api.conf:34-38]()

## Deployment and Setup Process

The Nginx configuration is deployed automatically through GitHub Actions and managed by setup scripts.

### Deployment Flow

```mermaid
flowchart TD
    GitHubPush["Git Push to main<br/>(backend changes)"]
    GitHubActions["GitHub Actions<br/>(.github/workflows/deploy.yml)"]
    SSHToEC2["SSH to EC2 Instance"]
    GitPull["git reset --hard origin/main"]
    SetupNginx["./backend/nginx/setup_nginx.sh"]
    DeployApp["./backend/deploy.sh"]
    
    GitHubPush --> GitHubActions
    GitHubActions --> SSHToEC2
    SSHToEC2 --> GitPull
    GitPull --> SetupNginx
    SetupNginx --> DeployApp
    
    subgraph "Nginx Setup Process"
        CopyConfig["cp api.conf /etc/nginx/sites-available/"]
        CreateSymlink["ln -sf ... /etc/nginx/sites-enabled/"]
        TestConfig["nginx -t"]
        ReloadNginx["systemctl reload nginx"]
    end
    
    SetupNginx --> CopyConfig
    CopyConfig --> CreateSymlink  
    CreateSymlink --> TestConfig
    TestConfig --> ReloadNginx
```

### Setup Script Components

The `setup_nginx.sh` script performs the following operations:

1. **Root Permission Check** - Ensures script runs with sudo privileges
2. **Configuration Copy** - Copies `api.conf` to `/etc/nginx/sites-available/api`
3. **Symlink Creation** - Links configuration to `sites-enabled` directory
4. **Configuration Test** - Validates configuration with `nginx -t`
5. **Service Reload** - Reloads Nginx without downtime using `systemctl reload nginx`

Sources: [.github/workflows/deploy.yml:28-35](), [backend/nginx/setup_nginx.sh:1-25]()

## Integration with FastAPI Backend

The Nginx proxy forwards requests to the FastAPI application which runs via uvicorn on port 8000. The backend application startup configuration varies by environment:

### Backend Startup Configuration

| Environment | Configuration | Workers | Features |
|------------|---------------|---------|----------|
| Development | `--reload` | 1 | Hot reload enabled |
| Production | `--workers 2` | 2 | uvloop, httptools |

Both configurations use:
- Host: `0.0.0.0` (all interfaces)
- Port: `8000` (matches nginx proxy_pass)
- Keep-alive timeout: `300s` (matches nginx timeouts)

Sources: [backend/entrypoint.sh:5-20]()

---

# Page: Docker and Deployment

# Docker and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/Dockerfile](backend/Dockerfile)
- [backend/deploy.sh](backend/deploy.sh)
- [docker-compose.yml](docker-compose.yml)

</details>



This document covers the Docker containerization setup and deployment infrastructure for GitDiagram's backend FastAPI application. It details the container configuration, orchestration with Docker Compose, automated deployment scripts, and production deployment workflow.

For information about the reverse proxy configuration that sits in front of these containers, see [Nginx and Reverse Proxy](#4.1).

## Container Architecture

The GitDiagram backend uses a single Docker container architecture built on Python 3.12 slim image. The containerization strategy focuses on development flexibility with volume mounting while maintaining production-ready configuration.

### Container Build Configuration

The `backend/Dockerfile` defines a multi-stage build process optimized for both development and production environments:

```mermaid
graph TD
    subgraph "Docker Build Process"
        BaseImage["python:3.12-slim<br/>Base Image"]
        WorkDir["WORKDIR /app<br/>Set Working Directory"]
        Requirements["COPY requirements.txt<br/>Dependencies First"]
        PipInstall["pip install --no-cache-dir<br/>Install Dependencies"]
        AppCode["COPY . .<br/>Copy Application Code"]
        EntryScript["COPY entrypoint.sh<br/>Setup Entry Script"]
        Permissions["chmod +x entrypoint.sh<br/>Set Execute Permissions"]
        ExposePort["EXPOSE 8000<br/>FastAPI Port"]
        Command["CMD entrypoint.sh<br/>Start Application"]
    end
    
    BaseImage --> WorkDir
    WorkDir --> Requirements
    Requirements --> PipInstall
    PipInstall --> AppCode
    AppCode --> EntryScript
    EntryScript --> Permissions
    Permissions --> ExposePort
    ExposePort --> Command
```

The container leverages Docker layer caching by copying `requirements.txt` before application code, ensuring dependency installation only occurs when dependencies change [backend/Dockerfile:8-11]().

Sources: [backend/Dockerfile:1-29]()

### Service Orchestration

Docker Compose manages the backend service with environment-specific configuration:

| Configuration | Development | Production |
|---------------|-------------|------------|
| Environment Variable | `ENVIRONMENT=development` | `ENVIRONMENT=production` |
| Volume Mounting | `./backend:/app` | `./backend:/app` |
| Port Binding | `8000:8000` | `8000:8000` |
| Restart Policy | `unless-stopped` | `unless-stopped` |

The service configuration supports both development and production modes through the `ENVIRONMENT` variable [docker-compose.yml:13]().

Sources: [docker-compose.yml:1-15]()

## Deployment Process

The automated deployment process uses the `deploy.sh` script to manage the complete deployment lifecycle from git pull to container restart.

### Deployment Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant DeployScript as "deploy.sh"
    participant DockerCompose as "docker-compose"
    participant Container as "API Container"
    participant Docker as "Docker Engine"
    
    Dev->>DeployScript: Execute ./deploy.sh
    DeployScript->>Git: git pull origin main
    Git-->>DeployScript: Latest code changes
    DeployScript->>DockerCompose: docker-compose down
    DockerCompose->>Container: Stop existing container
    DeployScript->>DockerCompose: ENVIRONMENT=production docker-compose up --build -d
    DockerCompose->>Docker: Build new image
    Docker-->>DockerCompose: Image build complete
    DockerCompose->>Container: Start new container
    Container-->>DockerCompose: Container running
    DeployScript->>Docker: docker image prune -f
    Docker-->>DeployScript: Unused images removed
    
    alt --logs flag provided
        DeployScript->>DockerCompose: docker-compose logs -f
        DockerCompose-->>Dev: Stream container logs
    else
        DeployScript-->>Dev: Deployment complete message
    end
```

The deployment script ensures zero-downtime deployment by building new containers before stopping old ones and includes cleanup of unused Docker images [backend/deploy.sh:13-17]().

Sources: [backend/deploy.sh:1-24]()

### Production Environment Configuration

The production deployment process sets specific environment variables and container behaviors:

- **Environment Setting**: `ENVIRONMENT=production` passed to docker-compose [backend/deploy.sh:14]()
- **Container Rebuild**: `--build` flag ensures fresh container images
- **Background Execution**: `-d` flag runs containers in detached mode
- **Resource Cleanup**: Automatic removal of unused Docker images [backend/deploy.sh:17]()

Sources: [backend/deploy.sh:14-17]()

## Container Runtime Management

### Entry Point Configuration

The container uses a custom `entrypoint.sh` script to handle application startup with proper Unix line ending conversion and executable permissions:

```mermaid
graph LR
    subgraph "Container Startup Process"
        EntryScript["entrypoint.sh"]
        Permissions["chmod +x"]
        LineEndings["sed -i 's/\r$//'"]
        Execution["bash /app/entrypoint.sh"]
    end
    
    EntryScript --> Permissions
    EntryScript --> LineEndings
    Permissions --> Execution
    LineEndings --> Execution
```

The Dockerfile ensures cross-platform compatibility by converting Windows line endings to Unix format [backend/Dockerfile:20]().

Sources: [backend/Dockerfile:17-22](), [backend/Dockerfile:28]()

### Port and Network Configuration

The container exposes port 8000 for the FastAPI application and maps it directly to the host system [docker-compose.yml:6-7](), [backend/Dockerfile:25](). This configuration works in conjunction with the Nginx reverse proxy which forwards requests to this port.

### Volume Mounting Strategy

The Docker Compose configuration mounts the backend directory as a volume `./backend:/app` [docker-compose.yml:9]() enabling:

- **Development Hot Reload**: Code changes reflect immediately without container rebuild
- **Production Consistency**: Same volume structure across environments
- **Log Access**: Direct access to application logs from host system

Sources: [docker-compose.yml:8-9]()

## Deployment Infrastructure Integration

The Docker deployment integrates with the broader GitDiagram infrastructure:

```mermaid
graph TB
    subgraph "Deployment Pipeline"
        GitRepo["Git Repository<br/>Source Code"]
        DeployScript["deploy.sh<br/>Deployment Automation"]
    end
    
    subgraph "Container Layer"
        DockerCompose["docker-compose.yml<br/>Service Definition"]
        Dockerfile["backend/Dockerfile<br/>Container Build"]
        Container["api Container<br/>FastAPI Application"]
    end
    
    subgraph "Infrastructure Layer"
        EC2["EC2 Instance<br/>Container Host"]
        Nginx["nginx<br/>Reverse Proxy"]
        PostgreSQL["PostgreSQL<br/>Database"]
    end
    
    GitRepo --> DeployScript
    DeployScript --> DockerCompose
    DockerCompose --> Dockerfile
    Dockerfile --> Container
    Container --> EC2
    Container --> PostgreSQL
    Nginx --> Container
    
    subgraph "External Services"
        Vercel["Vercel<br/>Frontend Hosting"]
        GitHub["GitHub API"]
        OpenAI["OpenAI API"]
    end
    
    Container --> GitHub
    Container --> OpenAI
    Nginx --> Vercel
```

The containerized backend communicates with external services while being managed through the deployment script and orchestrated via Docker Compose.

Sources: [backend/deploy.sh:1-24](), [docker-compose.yml:1-15](), [backend/Dockerfile:1-29]()

---

# Page: Styling and Design System

# Styling and Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/footer.tsx](src/components/footer.tsx)
- [src/components/ui/button.tsx](src/components/ui/button.tsx)
- [src/components/ui/input.tsx](src/components/ui/input.tsx)
- [src/components/ui/progress.tsx](src/components/ui/progress.tsx)
- [src/styles/globals.css](src/styles/globals.css)
- [tailwind.config.ts](tailwind.config.ts)

</details>



This document covers the styling and design system architecture for GitDiagram, including Tailwind CSS configuration, design tokens, color schemes, typography, animations, and the component styling framework. The system provides a cohesive visual language and consistent styling patterns across the application.

For information about specific UI components and their functionality, see the individual component documentation in [User Interface Components](#3.5) and [Export and Customization](#3.7).

## Tailwind CSS Configuration

GitDiagram uses Tailwind CSS as its primary styling framework with extensive customization through [tailwind.config.ts](). The configuration extends the default Tailwind theme with custom design tokens, animations, and component variants.

### Core Configuration Structure

```mermaid
graph TD
    TailwindConfig["tailwind.config.ts"] --> ThemeExtend["theme.extend"]
    TailwindConfig --> ContentPaths["content: ['./src/**/*.tsx']"]
    TailwindConfig --> Plugins["plugins: [tailwindcss-animate, tailwind-scrollbar]"]
    
    ThemeExtend --> Keyframes["keyframes"]
    ThemeExtend --> Animation["animation"]
    ThemeExtend --> FontFamily["fontFamily"]
    ThemeExtend --> BorderRadius["borderRadius"]
    ThemeExtend --> Colors["colors"]
    
    Keyframes --> FadeInUp["fadeInUp"]
    Keyframes --> FadeIn["fadeIn"]
    Keyframes --> DotAnimations["dot1, dot2, dot3"]
    
    Animation --> FadeInUpAnim["fade-in-up"]
    Animation --> FadeInAnim["fade-in"]
    
    Colors --> DesignTokens["CSS Variable References"]
    BorderRadius --> RadiusVar["var(--radius)"]
    FontFamily --> GeistSans["var(--font-geist-sans)"]
```

The configuration supports dark mode through the `class` strategy and includes custom plugins for animations and scrollbar styling.

**Sources:** [tailwind.config.ts:1-90]()

### Animation System

The design system includes custom keyframe animations for loading states and user interactions:

| Animation | Purpose | Duration | Behavior |
|-----------|---------|----------|----------|
| `fadeInUp` | Loading indicators | 3s infinite | Fade in, move up, fade out |
| `fadeIn` | Component entrance | 1s forwards | Simple fade in |
| `dot1`, `dot2`, `dot3` | Sequential loading dots | Staggered | Cascading opacity changes |

These animations are applied to loading components and progress indicators throughout the application.

**Sources:** [tailwind.config.ts:9-36]()

## Design Tokens and CSS Variables

The design system uses CSS custom properties (variables) to maintain consistency and enable theming. These variables are defined in [src/styles/globals.css]() and referenced throughout the Tailwind configuration.

### CSS Variable Architecture

```mermaid
graph LR
    GlobalCSS["globals.css"] --> RootVars[":root variables"]
    GlobalCSS --> DarkVars[".dark variables"]
    
    RootVars --> PrimaryColors["Primary Colors"]
    RootVars --> SemanticColors["Semantic Colors"]
    RootVars --> ComponentColors["Component Colors"]
    RootVars --> ChartColors["Chart Colors"]
    
    TailwindConfig["tailwind.config.ts"] --> ColorReferences["hsl(var(--variable))"]
    ColorReferences --> ComponentStyles["Component Classes"]
    
    PrimaryColors --> Background["--background: 269 100% 95%"]
    PrimaryColors --> Foreground["--foreground: 0 0% 3.9%"]
    
    SemanticColors --> Destructive["--destructive: 0 84.2% 60.2%"]
    SemanticColors --> Primary["--primary: 0 0% 9%"]
    
    ComponentColors --> Card["--card: 0 0% 100%"]
    ComponentColors --> Popover["--popover: 0 0% 100%"]
```

The system uses HSL color space with separate hue, saturation, and lightness values to enable dynamic color manipulation.

**Sources:** [src/styles/globals.css:4-57]()

## Color System

### Light Theme Color Palette

The default light theme uses a purple-tinted background with high contrast text:

| Token | HSL Value | Usage |
|-------|-----------|--------|
| `--background` | `269 100% 95%` | Main background |
| `--foreground` | `0 0% 3.9%` | Primary text |
| `--primary` | `0 0% 9%` | Primary actions |
| `--secondary` | `0 0% 96.1%` | Secondary surfaces |
| `--destructive` | `0 84.2% 60.2%` | Error states |
| `--border` | `0 0% 89.8%` | Element borders |

### Dark Theme Support

The system provides comprehensive dark theme support with automatic color inversions:

```mermaid
graph TD
    LightTheme["Light Theme"] --> DarkTheme["Dark Theme"]
    
    LightTheme --> LightBg["background: 269 100% 95%"]
    LightTheme --> LightFg["foreground: 0 0% 3.9%"]
    
    DarkTheme --> DarkBg["background: 0 0% 3.9%"]
    DarkTheme --> DarkFg["foreground: 0 0% 98%"]
    
    ThemeToggle["theme switching"] --> ClassStrategy["darkMode: ['class']"]
    ClassStrategy --> DarkSelector[".dark CSS selector"]
```

Dark mode is controlled by applying the `.dark` class to the root element, which triggers the alternative color scheme.

**Sources:** [src/styles/globals.css:32-57](), [tailwind.config.ts:5]()

## Typography and Fonts

The design system uses the Geist font family with fallbacks to system fonts:

```css
fontFamily: {
  sans: ["var(--font-geist-sans)", ...fontFamily.sans],
}
```

The font is loaded through Next.js font optimization and referenced via CSS variables for consistent application across components.

**Sources:** [tailwind.config.ts:37-39]()

## Component Styling Architecture

### Variant-Based Component System

The UI components use `class-variance-authority` (cva) to create type-safe style variants. The Button component exemplifies this pattern:

```mermaid
graph TD
    CVA["class-variance-authority"] --> ButtonVariants["buttonVariants"]
    ButtonVariants --> BaseClasses["Base Classes"]
    ButtonVariants --> VariantObject["variants object"]
    
    VariantObject --> VariantTypes["variant types"]
    VariantObject --> SizeTypes["size types"]
    
    VariantTypes --> Default["default"]
    VariantTypes --> Destructive["destructive"]
    VariantTypes --> Outline["outline"]
    VariantTypes --> Secondary["secondary"]
    VariantTypes --> Ghost["ghost"]
    VariantTypes --> Link["link"]
    
    SizeTypes --> DefaultSize["default: h-10 px-4 py-2"]
    SizeTypes --> Small["sm: h-9 px-3"]
    SizeTypes --> Large["lg: h-11 px-8"]
    SizeTypes --> Icon["icon: h-10 w-10"]
    
    ButtonComponent["Button Component"] --> CVAProps["VariantProps<typeof buttonVariants>"]
    ButtonComponent --> CNUtil["cn() utility"]
```

This architecture ensures consistent styling while providing flexibility for different use cases.

**Sources:** [src/components/ui/button.tsx:7-34]()

### Utility Function Integration

Components use the `cn()` utility function to merge Tailwind classes with conditional styling:

```typescript
className={cn(
  "base-classes",
  conditionalClasses,
  className
)}
```

This pattern is consistent across all UI components and enables runtime class composition.

**Sources:** [src/components/ui/button.tsx:47](), [src/components/ui/input.tsx:10](), [src/components/ui/progress.tsx:14]()

## UI Component Library

### Radix UI Integration

The component library integrates Radix UI primitives for accessibility and behavior, styled with Tailwind classes:

```mermaid
graph LR
    RadixPrimitives["@radix-ui/react-*"] --> BaseComponent["Primitive Component"]
    BaseComponent --> TailwindStyling["Tailwind Classes"]
    TailwindStyling --> CustomComponent["Custom UI Component"]
    
    ProgressPrimitive["ProgressPrimitive.Root"] --> ProgressCustom["Progress Component"]
    ProgressCustom --> ProgressStyles["bg-black, bg-green-500"]
    
    SlotPrimitive["@radix-ui/react-slot"] --> ButtonCustom["Button Component"]
    ButtonCustom --> ButtonVariants["CVA Variants"]
```

This combination provides robust accessibility features with customizable visual design.

**Sources:** [src/components/ui/progress.tsx:4-24](), [src/components/ui/button.tsx:2-3]()

### Component Styling Patterns

The UI components follow consistent styling patterns:

| Component | Base Classes | Variant Support | Custom Features |
|-----------|--------------|-----------------|-----------------|
| Button | `inline-flex items-center justify-center` | Yes (variant, size) | Focus rings, disabled states |
| Input | `flex h-10 w-full rounded-md border` | No | Placeholder styling, focus states |
| Progress | `relative h-4 w-full overflow-hidden` | No | Animated indicator, custom colors |

**Sources:** [src/components/ui/button.tsx:8](), [src/components/ui/input.tsx:11](), [src/components/ui/progress.tsx:15]()

## Global Styles and Base Layer

The global stylesheet applies foundational styles through Tailwind's layer system:

### Base Layer Implementation

```css
@layer base {
  * {
    @apply border-border;
  }
  body {
    @apply bg-background text-foreground;
  }
}
```

This ensures consistent border colors and applies the design system's background and foreground colors to the body element.

### Tailwind Directive Structure

```mermaid
graph TD
    GlobalCSS["globals.css"] --> TailwindBase["@tailwind base"]
    GlobalCSS --> TailwindComponents["@tailwind components"]
    GlobalCSS --> TailwindUtilities["@tailwind utilities"]
    
    BaseLayer["@layer base"] --> CSSVariables["CSS Variables"]
    BaseLayer --> GlobalReset["Global Element Styles"]
    
    CSSVariables --> RootScope[":root scope"]
    CSSVariables --> DarkScope[".dark scope"]
    
    GlobalReset --> UniversalBorder["* { @apply border-border }"]
    GlobalReset --> BodyStyles["body { @apply bg-background text-foreground }"]
```

This structure provides a foundation for consistent styling across the entire application.

**Sources:** [src/styles/globals.css:1-66]()

## Application-Specific Styling

### Layout and Spacing

The Footer component demonstrates the application's layout patterns:

```typescript
className="mt-auto border-t-[3px] border-black py-4 lg:px-8"
```

This shows the use of:
- Flexbox utilities (`mt-auto`)
- Custom border widths (`border-t-[3px]`)
- Responsive padding (`py-4 lg:px-8`)
- Direct color usage (`border-black`)

### Brand Colors

The application uses specific brand colors for key elements:
- Purple links: `text-purple-600 hover:underline`
- Green progress indicators: `bg-green-500`
- Black borders and text: `border-black`, `text-black`

**Sources:** [src/components/footer.tsx:6-12](), [src/components/ui/progress.tsx:21]()

---

# Page: Package Management

# Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document covers the package management configuration for GitDiagram, including dependency management, build scripts, and development tooling setup. The package management system is defined in the project's `package.json` file and uses pnpm as the package manager.

For information about deployment configuration and containerization, see [Docker and Deployment](#4.2). For styling dependencies and Tailwind configuration, see [Styling and Design System](#5).

## Package Manager Configuration

GitDiagram uses **pnpm** as its package manager, specified in [package.json:73](). This choice provides efficient disk space usage through content-addressable storage and strict dependency resolution.

The project is configured as a **Next.js 15** application with TypeScript support, using ES modules (`"type": "module"`). The package is marked as private, indicating it's not intended for publication to npm registries.

**Basic Configuration:**
- Package name: `gitdiagram`
- Version: `0.1.0`
- Package manager: `pnpm@9.13.0`
- Module type: ES modules
- Framework: Next.js 15

Sources: [package.json:1-5](), [package.json:73]()

## Dependency Architecture

The project's dependencies are organized into two main categories: production dependencies for runtime functionality and development dependencies for build tooling and development workflows.

### Dependency Categories

```mermaid
graph TB
    subgraph "Production Dependencies"
        subgraph "Core Framework"
            NextJS["next@^15.0.1"]
            React["react@^18.3.1"] 
            ReactDOM["react-dom@^18.3.1"]
        end
        
        subgraph "Database & ORM"
            DrizzleORM["drizzle-orm@^0.33.0"]
            NeonDB["@neondatabase/serverless@^0.10.4"]
            Postgres["postgres@^3.4.4"]
        end
        
        subgraph "UI Components"
            RadixDialog["@radix-ui/react-dialog@^1.1.4"]
            RadixProgress["@radix-ui/react-progress@^1.1.1"] 
            RadixTooltip["@radix-ui/react-tooltip@^1.1.6"]
            RadixSwitch["@radix-ui/react-switch@^1.1.3"]
            RadixSlot["@radix-ui/react-slot@^1.1.1"]
        end
        
        subgraph "Visualization"
            Mermaid["mermaid@^11.4.1"]
            SVGPanZoom["svg-pan-zoom@^3.6.2"]
        end
        
        subgraph "Styling & Utils"
            TailwindMerge["tailwind-merge@^2.5.5"]
            TailwindAnimate["tailwindcss-animate@^1.0.7"]
            CVA["class-variance-authority@^0.7.1"]
            Clsx["clsx@^2.1.1"]
        end
        
        subgraph "Analytics & Icons"
            PostHog["posthog-js@^1.203.1"] 
            LucideReact["lucide-react@^0.468.0"]
            ReactIcons["react-icons@^5.4.0"]
        end
    end
    
    subgraph "Development Dependencies"
        subgraph "TypeScript Tooling"
            TypeScript["typescript@^5.5.3"]
            TSTypes["@types/*"]
            TSESLint["@typescript-eslint/*"]
        end
        
        subgraph "Linting & Formatting"
            ESLint["eslint@^8.57.0"]
            ESLintNext["eslint-config-next@^15.0.1"]
            Prettier["prettier@^3.3.2"]
            PrettierTailwind["prettier-plugin-tailwindcss@^0.6.5"]
        end
        
        subgraph "Build Tools"
            TailwindCSS["tailwindcss@^3.4.3"]
            PostCSS["postcss@^8.4.39"]
            DrizzleKit["drizzle-kit@^0.24.0"]
        end
    end
```

Sources: [package.json:22-49](), [package.json:51-68]()

## Script Configuration

The project defines comprehensive npm scripts for development, building, testing, and maintenance workflows. These scripts are organized into several functional categories.

### Script Categories

| Category | Scripts | Purpose |
|----------|---------|---------|
| **Development** | `dev`, `start`, `preview` | Local development and preview servers |
| **Build** | `build`, `check` | Production builds and pre-build validation |
| **Code Quality** | `lint`, `lint:fix`, `typecheck` | Linting and type checking |
| **Formatting** | `format:write`, `format:check` | Code formatting with Prettier |
| **Database** | `db:generate`, `db:migrate`, `db:push`, `db:studio` | Database schema management |

### Script Workflow

```mermaid
graph TD
    subgraph "Development Workflow"
        DevStart["npm run dev"]
        DevStart --> TurboMode["--turbo flag"]
        DevStart --> LocalServer["Next.js dev server"]
    end
    
    subgraph "Quality Assurance"
        Check["npm run check"] 
        Check --> Lint["next lint"]
        Check --> TypeCheck["tsc --noEmit"]
        
        FormatCheck["npm run format:check"]
        FormatWrite["npm run format:write"]
        FormatCheck --> PrettierCheck["prettier --check"]
        FormatWrite --> PrettierWrite["prettier --write"]
    end
    
    subgraph "Database Operations"
        DBGenerate["npm run db:generate"]
        DBMigrate["npm run db:migrate"] 
        DBPush["npm run db:push"]
        DBStudio["npm run db:studio"]
        
        DBGenerate --> DrizzleGenerate["drizzle-kit generate"]
        DBMigrate --> DrizzleMigrate["drizzle-kit migrate"]
        DBPush --> DrizzlePush["drizzle-kit push"]
        DBStudio --> DrizzleStudio["drizzle-kit studio"]
    end
    
    subgraph "Build & Deploy"
        Build["npm run build"]
        Preview["npm run preview"]
        Start["npm run start"]
        
        Build --> NextBuild["next build"]
        Preview --> NextBuild
        Preview --> NextStart["next start"]
        Start --> NextStart
    end
```

Sources: [package.json:6-21]()

## Core Production Dependencies

### Framework Dependencies

The application is built on **Next.js 15** with React 18, providing server-side rendering, static site generation, and modern React features including concurrent rendering and automatic batching.

- `next@^15.0.1`: Core Next.js framework
- `react@^18.3.1`: React library  
- `react-dom@^18.3.1`: React DOM rendering

### Database Stack

The database layer uses **Drizzle ORM** with **Neon Database** (PostgreSQL-compatible) for data persistence and caching:

- `drizzle-orm@^0.33.0`: Type-safe ORM with excellent TypeScript support
- `@neondatabase/serverless@^0.10.4`: Neon's serverless PostgreSQL driver
- `postgres@^3.4.4`: PostgreSQL client library

### UI Component System

The UI is built with **Radix UI** primitives, providing accessible, unstyled components:

- `@radix-ui/react-dialog@^1.1.4`: Modal dialogs (API key input, private repo settings)
- `@radix-ui/react-tooltip@^1.1.6`: Accessible tooltips
- `@radix-ui/react-progress@^1.1.1`: Progress indicators for diagram generation
- `@radix-ui/react-switch@^1.1.3`: Toggle switches
- `@radix-ui/react-slot@^1.1.1`: Composition utility

### Diagram Visualization

- `mermaid@^11.4.1`: Core diagram rendering engine
- `svg-pan-zoom@^3.6.2`: Interactive pan and zoom functionality for diagrams

Sources: [package.json:22-49]()

## Development Dependencies

### TypeScript Configuration

The project uses a comprehensive TypeScript setup with strict type checking:

- `typescript@^5.5.3`: TypeScript compiler
- `@types/node@^20.14.10`: Node.js type definitions
- `@types/react@^18.3.3`: React type definitions
- `@types/react-dom@^18.3.0`: React DOM type definitions
- `@types/svg-pan-zoom@^3.4.0`: SVG pan-zoom type definitions

### Linting and Code Quality

```mermaid
graph LR
    subgraph "Code Quality Pipeline"
        ESLintCore["eslint@^8.57.0"]
        ESLintNext["eslint-config-next@^15.0.1"]  
        TSESLintPlugin["@typescript-eslint/eslint-plugin@^8.1.0"]
        TSESLintParser["@typescript-eslint/parser@^8.1.0"]
        ESLintDrizzle["eslint-plugin-drizzle@^0.2.3"]
        
        PrettierCore["prettier@^3.3.2"]
        PrettierTailwind["prettier-plugin-tailwindcss@^0.6.5"]
        
        ESLintCore --> TSESLintPlugin
        ESLintCore --> ESLintNext
        ESLintCore --> ESLintDrizzle
        TSESLintPlugin --> TSESLintParser
        
        PrettierCore --> PrettierTailwind
    end
```

### Styling Build Tools

- `tailwindcss@^3.4.3`: Utility-first CSS framework
- `postcss@^8.4.39`: CSS transformation tool
- `tailwind-scrollbar@^4.0.0`: Custom scrollbar utilities
- `prettier-plugin-tailwindcss@^0.6.5`: Automatic Tailwind class sorting

### Database Development Tools

- `drizzle-kit@^0.24.0`: Database schema management and migration tool

Sources: [package.json:51-68]()

## Configuration Metadata

The package includes metadata from the **T3 Stack** initialization:

```json
"ct3aMetadata": {
  "initVersion": "7.38.1"
}
```

This indicates the project was bootstrapped using the T3 Stack template version 7.38.1, which provides a pre-configured setup with Next.js, TypeScript, Tailwind CSS, and tRPC (though tRPC is not used in this project).

Sources: [package.json:70-72]()