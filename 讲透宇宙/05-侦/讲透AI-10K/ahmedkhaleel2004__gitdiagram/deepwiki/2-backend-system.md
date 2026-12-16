<!-- source: DeepWiki mcp.deepwiki.com · repo ahmedkhaleel2004/gitdiagram · page 2 Backend System · fetched 2026-11-19 -->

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

