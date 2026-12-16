<!-- source: DeepWiki mcp.deepwiki.com · repo Deng-m1/MaliangAINovalWriter · page 2 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/backend_structure.mdc
- .cursor/rules/gloalrule.mdc
- .cursor/rules/project_overview.mdc

</details>



This document provides a comprehensive technical overview of the MaliangAINovalWriter system architecture, covering the structural organization of frontend, backend, AI integration layers, and their interactions. This analysis focuses on the codebase structure, key components, and data flow patterns.

For information about specific development workflows and environment setup, see [Development Workflow](#3). For details on individual features and user interface components, see [Core Features](#4).

## System Overview

The MaliangAINovalWriter platform implements a distributed architecture with distinct frontend and backend applications communicating via REST APIs and Server-Sent Events (SSE). The system integrates multiple AI providers through a unified interface and implements RAG capabilities for contextual content generation.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        FLUTTER["Flutter Application<br/>AINoval/"]
        MAIN["main.dart"]
        BLOCS["BLoC State Management<br/>lib/blocs/"]
        REPOS["Repository Layer<br/>lib/services/api_service/repositories/"]
        
        FLUTTER --> MAIN
        MAIN --> BLOCS
        BLOCS --> REPOS
    end
    
    subgraph "API Layer"
        REST_API["REST API<br/>/api/v1/**"]
        SSE_STREAM["SSE Streaming<br/>text/event-stream"]
        AUTH_LAYER["JWT Authentication<br/>JwtService"]
        
        REPOS --> REST_API
        REPOS --> SSE_STREAM
        REST_API -.-> AUTH_LAYER
        SSE_STREAM -.-> AUTH_LAYER
    end
    
    subgraph "Backend Layer"
        SPRING_BOOT["Spring Boot Application<br/>AiNovelServerApplication.java"]
        CONTROLLERS["Controllers<br/>web/controller/"]
        SERVICES["Service Layer<br/>service/"]
        REPOSITORIES["Repository Layer<br/>repository/"]
        
        REST_API --> CONTROLLERS
        SSE_STREAM --> CONTROLLERS
        CONTROLLERS --> SERVICES
        SERVICES --> REPOSITORIES
    end
    
    subgraph "AI Integration"
        AI_FACTORY["AIModelProviderFactory"]
        PROVIDERS["AI Providers<br/>service/ai/"]
        RAG_SERVICE["RagService<br/>service/rag/"]
        
        SERVICES --> AI_FACTORY
        AI_FACTORY --> PROVIDERS
        SERVICES --> RAG_SERVICE
    end
    
    subgraph "Data Layer"
        PRIMARY_DB[("Primary Database<br/>MongoDB")]
        VECTOR_DB[("Vector Database<br/>ChromaDB")]
        
        REPOSITORIES --> PRIMARY_DB
        RAG_SERVICE --> VECTOR_DB
    end
```

**Sources:** [.cursor/rules/gloalrule.mdc:8-33](), [.cursor/rules/backend_structure.mdc:8-21]()

## Frontend Architecture

The Flutter frontend implements a layered architecture using the BLoC pattern for state management, with clear separation between presentation, business logic, and data access layers. It includes both the main user application and a dedicated admin panel.

For details, see [Frontend Architecture](#2.1).

### Flutter Application Structure

```mermaid
graph TD
    subgraph "Application Entry"
        MAIN_DART["main.dart<br/>Application Bootstrap"]
        ADMIN_MAIN["admin_main.dart<br/>Admin Panel"]
    end
    
    subgraph "Screen Layer"
        NOVEL_LIST_SCREEN["NovelListScreen"]
        EDITOR_SCREEN["EditorScreen"]
        CHAT_SCREEN["ChatScreen"]
        OUTLINE_SCREEN["NextOutlineScreen"]
    end
    
    subgraph "State Management"
        NOVEL_LIST_BLOC["NovelListBloc"]
        EDITOR_BLOC["EditorBloc"]
        CHAT_BLOC["ChatBloc"]
        OUTLINE_BLOC["NextOutlineBloc"]
    end
    
    subgraph "Repository Pattern"
        NOVEL_REPO["NovelRepository"]
        EDITOR_REPO["EditorRepository"]
        CHAT_REPO["ChatRepository"]
    end
    
    subgraph "API Communication"
        API_CLIENT["ApiClient"]
        SSE_CLIENT["SseClient"]
    end
    
    MAIN_DART --> NOVEL_LIST_SCREEN
    ADMIN_MAIN --> NOVEL_LIST_SCREEN
    
    NOVEL_LIST_SCREEN --> NOVEL_LIST_BLOC
    NOVEL_LIST_BLOC --> NOVEL_REPO
    NOVEL_REPO --> API_CLIENT
    CHAT_BLOC --> SSE_CLIENT
```

**Sources:** [.cursor/rules/gloalrule.mdc:21-23](), [.cursor/rules/project_overview.mdc:10-10]()

## Backend Architecture

The Spring Boot backend (Java 23) follows a layered architecture pattern with clear separation of concerns across web, service, and repository layers. It utilizes MongoDB for persistent storage and provides a RESTful API to the frontend.

For details, see [Backend Architecture](#2.2).

### Backend Service Architecture

```mermaid
graph TB
    subgraph "Web Layer"
        AI_CHAT_CTRL["AIChatController"]
        NOVEL_CTRL["NovelController"]
        ADMIN_CTRL["AdminController"]
    end
    
    subgraph "Service Layer"
        AI_CHAT_SVC["AIChatServiceImpl"]
        NOVEL_SVC["NovelServiceImpl"]
        CREDIT_SVC["CreditService"]
    end
    
    subgraph "Repository Layer"
        CHAT_REPO["AIChatSessionRepository"]
        NOVEL_REPO["NovelRepository"]
        USER_REPO["UserRepository"]
    end
    
    AI_CHAT_CTRL --> AI_CHAT_SVC
    NOVEL_CTRL --> NOVEL_SVC
    AI_CHAT_SVC --> CHAT_REPO
    NOVEL_SVC --> NOVEL_REPO
```

**Sources:** [.cursor/rules/backend_structure.mdc:6-21](), [.cursor/rules/gloalrule.mdc:13-17]()

## AI Integration System

The AI integration layer implements a provider registry pattern supporting multiple AI services through both direct API integration and LangChain4j framework integration, with dynamic capability detection and RAG support via ChromaDB.

For details, see [AI Integration System](#2.3).

### AI Provider and RAG Architecture

```mermaid
graph LR
    subgraph "AI Core"
        AI_REGISTRY["AIProviderRegistry"]
        AI_FACTORY["AIModelProviderFactory"]
    end
    
    subgraph "Providers"
        OPENAI["OpenAIModelProvider"]
        GEMINI["GeminiModelProvider"]
        LC4J_PROV["LangChain4j Providers"]
    end
    
    subgraph "RAG Pipeline"
        RAG_ASSISTANT["NovelRagAssistant"]
        VECTOR_STORE["ChromaVectorStore"]
    end
    
    AI_FACTORY --> AI_REGISTRY
    AI_REGISTRY --> OPENAI
    AI_REGISTRY --> GEMINI
    AI_REGISTRY --> LC4J_PROV
    RAG_ASSISTANT --> VECTOR_STORE
```

**Sources:** [.cursor/rules/gloalrule.mdc:54-62](), [AINovalServer/src/main/java/com/ainovel/server/service/ai/factory/AIModelProviderFactory.java:1-1]()

## API Communication Architecture

The system implements dual communication patterns: traditional REST APIs for standard CRUD operations and Server-Sent Events (SSE) for real-time streaming of AI-generated content. All communications are secured via JWT.

For details, see [API Communication](#2.4).

### Communication Flow Pattern

| Communication Type | Protocol | Usage | Implementation |
|-------------------|----------|-------|----------------|
| REST API | HTTP POST/GET | CRUD operations | `ApiClient` |
| SSE Streaming | text/event-stream | AI content streaming | `SseClient` |
| Authentication | JWT Bearer | Request authorization | `JwtService` |

**Sources:** [.cursor/rules/backend_structure.mdc:17-19](), [.cursor/rules/project_overview.mdc:10-11]()

## Data Model and Storage

The system implements a hierarchical novel structure where `Novel` contains `Act`, which contains `Chapter`, which contains `Scene`. This hierarchy is managed via MongoDB.

### Novel Hierarchy Data Model

```mermaid
graph TD
    subgraph "Novel Structure"
        NOVEL["Novel"]
        ACT["Act"]
        CHAPTER["Chapter"]
        SCENE["Scene"]
        SUMMARY["Scene Summary"]
    end
    
    NOVEL -->|"1:N"| ACT
    ACT -->|"1:N"| CHAPTER
    CHAPTER -->|"1:N"| SCENE
    SCENE -->|"1:1"| SUMMARY
```

**Sources:** [.cursor/rules/gloalrule.mdc:27-27]()

---

