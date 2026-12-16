# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/documentation_links.mdc
- .cursor/rules/gloalrule.mdc
- .cursor/rules/project_overview.mdc

</details>



This document provides a comprehensive overview of the MaliangAINovalWriter platform, an AI-assisted novel writing system that combines a Flutter web frontend with a Spring Boot backend. The system enables writers to create, edit, and manage novels with AI assistance through features like content generation, story outline planning, and intelligent chat interfaces.

## System Purpose and Architecture

MaliangAINovalWriter is designed as a full-stack AI writing assistant that manages hierarchical novel content through a layered architecture. The system supports multiple AI model providers and implements a RAG (Retrieval-Augmented Generation) system for context-aware content generation.

### High-Level System Architecture

The platform follows a classic client-server model, where the Flutter frontend communicates with the Spring Boot backend via REST APIs and Server-Sent Events (SSE).

```mermaid
graph TB
    subgraph "Flutter Frontend (AINoval/)"
        MAIN["main.dart"]
        ADMIN["admin_main.dart"]
        SCREENS["Screen Layer (lib/screens/)"]
        BLOCS["BLoC State Management (lib/blocs/)"]
        REPOS["Repository Layer (lib/repositories/)"]
        
        MAIN --> SCREENS
        ADMIN --> SCREENS
        SCREENS --> BLOCS
        BLOCS --> REPOS
    end
    
    subgraph "API Communication"
        API["ApiClient (lib/services/api_service/base/api_client.dart)"]
        SSE["SseClient (lib/services/api_service/base/sse_client.dart)"]
        
        REPOS --> API
        REPOS --> SSE
    end
    
    subgraph "Spring Boot Backend (AINovalServer/)"
        CTRL["Controller Layer (com.ainovel.server.controller)"]
        SVC["Service Layer (com.ainovel.server.service)"]
        DATA["Repository Layer (com.ainovel.server.repository)"]
        
        API --> CTRL
        SSE --> CTRL
        CTRL --> SVC
        SVC --> DATA
    end
    
    subgraph "AI Integration"
        FACTORY["AIModelProviderFactory"]
        PROVIDERS["AI Providers (com.ainovel.server.service.ai.providers)"]
        RAG["NovelRagAssistantImpl"]
        
        SVC --> FACTORY
        FACTORY --> PROVIDERS
        SVC --> RAG
    end
    
    subgraph "Data Storage"
        MONGO[("MongoDB (MongoConfig.java)")]
        CHROMA[("ChromaDB Vector Store")]
        
        DATA --> MONGO
        RAG --> CHROMA
    end
```

Sources: [.cursor/rules/gloalrule.mdc:8-33](), [.cursor/rules/project_overview.mdc:1-16](), [AINovalServer/src/main/java/com/ainovel/server/config/MongoConfig.java:1-20]()

### Core Entity Relationships and Data Flow

The system enforces a strict hierarchical relationship for novel content: `Novel` -> `Act` -> `Chapter` -> `Scene`.

```mermaid
graph TD
    subgraph "Domain Models (com.ainovel.server.domain.model)"
        NOVEL["Novel.java"]
        ACT["Act.java"]
        CHAPTER["Chapter.java"] 
        SCENE["Scene.java"]
        SUMMARY["SceneSummary.java"]
        
        NOVEL -->|"1:N"| ACT
        ACT -->|"1:N"| CHAPTER
        CHAPTER -->|"1:N"| SCENE
        SCENE -->|"1:1"| SUMMARY
    end
    
    subgraph "Frontend State (lib/blocs/editor/)"
        EDITOR_BLOC["EditorBloc"]
        VERSION_BLOC["EditorVersionBloc"]
        
        EDITOR_BLOC --> VERSION_BLOC
    end
    
    subgraph "Service Layer (com.ainovel.server.service.impl)"
        NOVEL_SERVICE["NovelServiceImpl.java"]
        SCENE_SERVICE["SceneServiceImpl.java"]
        AI_SERVICE["AIChatServiceImpl.java"]
        RAG_SERVICE["RagServiceImpl.java"]
        
        NOVEL_SERVICE --> SCENE_SERVICE
        SCENE_SERVICE --> AI_SERVICE
        AI_SERVICE --> RAG_SERVICE
    end
    
    subgraph "Controllers (com.ainovel.server.controller)"
        NOVEL_CTRL["NovelController.java"]
        SCENE_CTRL["SceneController.java"]
        AI_CTRL["AIChatController.java"]
        
        NOVEL_CTRL --> NOVEL_SERVICE
        SCENE_CTRL --> SCENE_SERVICE
        AI_CTRL --> AI_SERVICE
    end
```

Sources: [.cursor/rules/gloalrule.mdc:27-28](), [.cursor/rules/documentation_links.mdc:11-14]()

## Technology Stack

### Frontend Technology Stack

The Flutter frontend implements a modern reactive architecture, specifically optimized for web browsers.

| Component | Technology | Role |
|-----------|------------|------|
| **Framework** | Flutter (Web First) | Cross-platform UI development [.cursor/rules/gloalrule.mdc:20-23]() |
| **State Management** | BLoC Pattern | Decoupling business logic from UI |
| **API Client** | Dio | Base HTTP communication [AINoval/lib/services/api_service/base/api_client.dart]() |
| **Streaming** | Server-Sent Events | Real-time AI response streaming [AINoval/lib/services/api_service/base/sse_client.dart]() |
| **Admin Panel** | Flutter (Admin Entry) | Separate entry point for management tasks [AINoval/lib/admin_main.dart]() |

### Backend Technology Stack

The backend is built on the Spring Boot 3 ecosystem, utilizing Java 23 features.

| Component | Technology | Role |
|-----------|------------|------|
| **Framework** | Spring Boot 3.2.0 | Core application framework [.cursor/rules/gloalrule.mdc:13-15]() |
| **Language** | Java 23 | Leveraging latest JVM features and Virtual Threads [.cursor/rules/gloalrule.mdc:16]() |
| **Database** | MongoDB | NoSQL storage for hierarchical novel data [.cursor/rules/gloalrule.mdc:27]() |
| **Vector DB** | ChromaDB | Storage for RAG knowledge chunks |
| **AI Framework** | LangChain4j | Unified interface for LLM interaction |

Sources: [.cursor/rules/gloalrule.mdc:12-23](), [AINovalServer/README.md]()

## AI Integration System

The system architecture allows for seamless switching between different LLM providers and utilizes RAG for context-aware writing.

### AI Model Provider Architecture

The `AIProviderRegistry` maintains a list of available providers, which are instantiated via the `AIModelProviderFactory`.

```mermaid
graph LR
    subgraph "Core Service"
        AI_SVC["AIChatServiceImpl"]
        FACTORY["AIModelProviderFactory"]
    end
    
    subgraph "Providers (com.ainovel.server.service.ai.providers)"
        OPENAI["OpenAIModelProvider"]
        GEMINI["GeminiModelProvider"]
        ANTHROPIC["AnthropicModelProvider"]
        DEEPSEEK["DeepSeekModelProvider"]
    end
    
    subgraph "LangChain4j Adapters"
        LC4J_REG["AIProviderRegistry"]
        LC4J_PROVIDERS["LangChain4j providers"]
    end
    
    AI_SVC --> FACTORY
    FACTORY --> LC4J_REG
    LC4J_REG --> OPENAI
    LC4J_REG --> GEMINI
    LC4J_REG --> ANTHROPIC
    LC4J_REG --> DEEPSEEK
```

Sources: [AINovalServer/src/main/java/com/ainovel/server/service/impl/AIChatServiceImpl.java](), [.cursor/rules/gloalrule.mdc:79-80]()

### RAG System Implementation

Retrieval-Augmented Generation (RAG) is used to maintain consistency in the novel's "Codex" (world-building knowledge base).

- **Knowledge Extraction**: `KnowledgeService` processes text to extract entities.
- **Indexing**: `IndexingService` chunks text and stores it in the vector database.
- **Retrieval**: `ChromaVectorStore` performs similarity searches to provide context to the LLM.

Sources: [.cursor/rules/gloalrule.mdc:54](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/EmbeddingServiceImpl.java]()

## Key Features and Components

### Novel Writing Workflow
1.  **Structure Management**: Users define the hierarchy in the "Plan View".
2.  **Editor**: A specialized `EditorScreen` with `EditorBloc` for rich text editing and real-time AI suggestions.
3.  **Version Control**: The system tracks `SceneVersion` entities to prevent data loss and allow rollbacks.

### AI-Powered Features
-  **Next Outline**: Uses `NextOutlineService` to deduce plot directions based on existing content.
-  **AI Chat**: A sidebar `ChatScreen` for brainstorming and world-building questions.
-  **Automatic Summarization**: AI generates `SceneSummary` for better RAG retrieval.

### Admin and Operations
-  **Admin Panel**: Managed via `admin_main.dart`, providing LLM observability and user credit management.
-  **Billing System**: `CreditService` tracks token usage and manages user subscriptions.

Sources: [.cursor/rules/gloalrule.mdc:42-63](), [.cursor/rules/gloalrule.mdc:82-90](), [AINoval/lib/main.dart](), [AINoval/lib/admin_main.dart]()

## Development Environment

The project is organized with a strong emphasis on documentation-driven development.

- **Requirements**: Located in `需求文档/` [.cursor/rules/documentation_links.mdc:18]().
- **API Documentation**: Maintained via Postman collections in `postman/` [.cursor/rules/documentation_links.mdc:23]().
- **Performance Testing**: Detailed reports in `target/performance-reports/` generated by `PerformanceTestRunner.java` [.cursor/rules/gloalrule.mdc:94-151]().
- **Deployment**: Utilizes Docker and Docker Compose for a unified environment.

Sources: [.cursor/rules/documentation_links.mdc:1-24](), [AINovalServer/PERFORMANCE_TESTING.md]()

---

# Page: System Architecture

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

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/frontend_structure.mdc
- .cursor/rules/web.mdc
- AINoval/.metadata
- AINoval/analysis_options.yaml

</details>



## Purpose and Scope

This document describes the Flutter frontend architecture of the MaliangAINovalWriter platform, covering the application structure, state management patterns, screen organization, and API communication layer. The frontend serves as the user interface for an AI-assisted novel writing system, providing screens for novel management, content editing, AI chat assistance, and configuration management.

The platform utilizes a dual-app setup:
1.  **Main AINoval App**: The primary writing environment for authors.
2.  **Admin Panel**: A specialized interface for system administration and LLM observability.

Sources: [.cursor/rules/frontend_structure.mdc:6-8](), [AINoval/.metadata:10-10]()

## Application Architecture Overview

The Flutter frontend follows a layered architecture pattern with clear separation of concerns, implementing the BLoC (Business Logic Component) pattern for state management.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Presentation Layer"
        MAIN["main.dart<br/>Application Entry Point"]
        ADMIN_MAIN["admin_main.dart<br/>Admin Panel Entry Point"]
        SCREENS["screens/<br/>UI Screens"]
        WIDGETS["widgets/<br/>Reusable Components"]
    end
    
    subgraph "Business Logic Layer"
        BLOCS["blocs/<br/>State Management (BLoC)"]
    end
    
    subgraph "Data Layer"
        REPOSITORIES["repositories/<br/>Data Access Interfaces"]
        SERVICES["services/<br/>Business Services & API"]
    end
    
    subgraph "Foundation Layer"
        MODELS["models/<br/>Data Models & DTOs"]
        CONFIG["config/app_config.dart"]
        UTILS["utils/<br/>Helper Classes"]
        THEME["analysis_options.yaml<br/>Linting & Style"]
    end
    
    MAIN --> SCREENS
    ADMIN_MAIN --> SCREENS
    SCREENS --> BLOCS
    SCREENS --> WIDGETS
    BLOCS --> REPOSITORIES
    REPOSITORIES --> SERVICES
    BLOCS --> MODELS
    SCREENS --> CONFIG
    SCREENS --> UTILS
```

Sources: [.cursor/rules/frontend_structure.mdc:1-22](), [AINoval/analysis_options.yaml:1-45]()

## Dual-App Setup

The project is designed to be served as a single-page application (SPA) but contains two distinct entry points for different user roles.

| Entry Point | Target Audience | Primary Responsibilities |
|-------------|-----------------|--------------------------|
| `lib/main.dart` | Novel Authors | Project management, scene editing, AI chat, knowledge base management. |
| `admin_main.dart` | System Admins | User management, LLM pricing, system config, content review. |

Sources: [.cursor/rules/frontend_structure.mdc:8-8]()

## Directory Structure and Organization

The frontend codebase is organized into logical modules following Flutter best practices:

| Directory | Purpose | Key Classes/Roles |
|-----------|---------|-------------------|
| `lib/blocs/` | State Management | `EditorBloc`, `ChatBloc`, `NovelListBloc` |
| `lib/screens/` | Main UI Screens | `EditorScreen`, `ChatScreen`, `NovelListScreen` |
| `lib/services/` | API & Logic Layer | `ApiClient`, `SseClient`, `AuthService` |
| `lib/models/` | Data Transfer Objects | `Novel`, `Act`, `Chapter`, `Scene`, `ChatMessage` |
| `lib/repositories/` | Data Abstraction | Intermediary between BLoCs and Services |
| `lib/utils/` | Utilities | `AppTheme`, `Logger`, `WordCountAnalyzer` |
| `lib/config/` | Configuration | `AppConfig` constants |

Sources: [.cursor/rules/frontend_structure.mdc:11-19]()

## BLoC State Management Architecture

The application implements the BLoC (Business Logic Component) pattern for state management, providing reactive and testable business logic separation.

### BLoC Pattern Implementation

```mermaid
graph LR
    subgraph "UI Layer (Presentation)"
        WIDGET["Widget / Screen"]
        BUILDER["BlocBuilder"]
    end
    
    subgraph "BLoC Layer (Logic)"
        BLOC_CLASS["Bloc Class"]
        EVENT["Event (Input)"]
        STATE["State (Output)"]
    end
    
    subgraph "Data Layer"
        REPO["Repository"]
        SERVICE["Service (API/Local)"]
    end
    
    WIDGET -- "Adds" --> EVENT
    EVENT -- "Triggers" --> BLOC_CLASS
    BLOC_CLASS -- "Requests" --> REPO
    REPO -- "Calls" --> SERVICE
    SERVICE -- "Returns Data" --> REPO
    REPO -- "Returns Model" --> BLOC_CLASS
    BLOC_CLASS -- "Emits" --> STATE
    STATE -- "Updates" --> BUILDER
    BUILDER -- "Rebuilds" --> WIDGET
```

### Core BLoC Modules

| BLoC Module | Purpose |
|-------------|---------|
| `EditorBloc` | Manages the complex state of the scene editor, including versions and auto-saving. |
| `ChatBloc` | Handles streaming AI responses via SSE and chat history management. |
| `NovelListBloc` | Manages the project dashboard and novel creation/deletion. |
| `NextOutlineBloc` | Orchestrates the AI plot deduction and outline generation workflow. |

Sources: [.cursor/rules/frontend_structure.mdc:12-12]()

## UI Guidelines and Styling

The frontend follows a strict design language to ensure a modern and clean writing environment.

*   **Color Palette**: Primarily uses a "Pure Black and White" combination to minimize distractions for writers.
*   **Component Design**: Emphasis on creating global reusable components with reasonable dimensions to avoid cluttered layouts.
*   **Linting**: Enforced via `analysis_options.yaml` which includes `flutter_lints` and custom rules like `prefer_const_constructors` and `camel_case_types`.

Sources: [.cursor/rules/web.mdc:6-6](), [AINoval/analysis_options.yaml:1-35]()

## Data Models and Type System

The frontend defines comprehensive data models that mirror the backend domain structure and provide type safety for the UI layer.

### Model Mapping Diagram

This diagram bridges the code entities to the logical novel hierarchy used in the UI.

```mermaid
classDiagram
    class "Novel" {
        +String id
        +String title
        +List~Act~ acts
    }
    class "Act" {
        +String id
        +String title
        +List~Chapter~ chapters
    }
    class "Chapter" {
        +String id
        +String title
        +List~Scene~ scenes
    }
    class "Scene" {
        +String id
        +String content
        +String summary
    }
    
    "Novel" *-- "Act"
    "Act" *-- "Chapter"
    "Chapter" *-- "Scene"
```

Sources: [.cursor/rules/frontend_structure.mdc:15-15]()

## API Communication Layer

The frontend communicates with the Spring Boot backend through a structured API layer.

*   **ApiClient**: Handles standard RESTful JSON requests (GET, POST, PUT, DELETE).
*   **SseClient**: Specialized client for handling Server-Sent Events, used primarily for streaming AI text generation in the `ChatScreen` and `EditorScreen`.
*   **Repositories**: Abstract the data source, allowing BLoCs to interact with data without knowing whether it comes from a remote API or local cache.

Sources: [.cursor/rules/frontend_structure.mdc:16-18]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/backend_structure.mdc
- .gitignore

</details>



This document covers the backend architecture of the MaliangAINovalWriter Spring Boot application, including its layered structure, package organization, key components, and integration patterns. The backend serves as the API layer and business logic engine for the AI-assisted novel writing platform.

For information about frontend architecture patterns, see [Frontend Architecture](#2.1). For details on AI model integration specifics, see [AI Integration System](#2.3). For API communication protocols, see [API Communication](#2.4).

## Purpose and Scope

The backend is built using Spring Boot 3.2.0 with Java 23 and follows a traditional layered architecture pattern. It provides REST APIs, real-time communication through Server-Sent Events (SSE), AI model integration, and manages the complete novel writing workflow from user authentication to content generation.

**Sources:** [.cursor/rules/backend_structure.mdc:6-24](), [.cursor/rules/gloalrule.mdc:12-17]()

## Overall System Architecture

The backend follows a layered architecture with clear separation of concerns across web, service, repository, and domain layers.

### Backend Architecture Overview

```mermaid
graph TB
    subgraph "Spring Boot Application"
        APP["AiNovelServerApplication<br/>@SpringBootApplication"]
    end
    
    subgraph "Web Layer (com.ainovel.server.web)"
        CONTROLLERS["Controllers<br/>@RestController"]
        DTOS["DTOs<br/>Request/Response Objects"]
        BASE_CTRL["ReactiveBaseController<br/>SSE Support"]
        
        CONTROLLERS --> DTOS
        BASE_CTRL --> CONTROLLERS
    end
    
    subgraph "Service Layer (com.ainovel.server.service)"
        INTERFACES["Service Interfaces<br/>NovelService, AIService, etc."]
        IMPLEMENTATIONS["Service Implementations<br/>@Service classes"]
        AI_PROVIDERS["AI Provider System<br/>AIModelProvider hierarchy"]
        RAG_SERVICES["RAG Services<br/>RagService, EmbeddingService"]
        
        INTERFACES --> IMPLEMENTATIONS
        IMPLEMENTATIONS --> AI_PROVIDERS
        IMPLEMENTATIONS --> RAG_SERVICES
    end
    
    subgraph "Repository Layer (com.ainovel.server.repository)"
        JPA_REPOS["JPA Repositories<br/>@Repository interfaces"]
        CUSTOM_REPOS["Custom Repository Implementations<br/>Complex queries"]
        
        JPA_REPOS --> CUSTOM_REPOS
    end
    
    subgraph "Domain Layer (com.ainovel.server.domain)"
        MODELS["Domain Models<br/>@Entity classes"]
        DOMAIN_DTOS["Domain DTOs<br/>ParsedNovelData, etc."]
        
        MODELS --> DOMAIN_DTOS
    end
    
    subgraph "Configuration (com.ainovel.server.config)"
        SECURITY_CONFIG["SecurityConfig<br/>@Configuration"]
        AI_CONFIG["AIServiceConfig<br/>Provider configuration"]
        DB_CONFIG["MongoConfig<br/>Database setup"]
        WEB_CONFIG["WebConfig<br/>CORS, ArgumentResolvers"]
    end
    
    subgraph "External Dependencies"
        MONGO[(MongoDB<br/>Primary Database)]
        CHROMA[(ChromaDB<br/>Vector Store)]
        AI_APIS[AI Provider APIs<br/>OpenAI, Gemini, etc.]
    end
    
    APP --> CONTROLLERS
    CONTROLLERS --> INTERFACES
    IMPLEMENTATIONS --> JPA_REPOS
    JPA_REPOS --> MODELS
    
    SECURITY_CONFIG --> CONTROLLERS
    AI_CONFIG --> AI_PROVIDERS
    DB_CONFIG --> MONGO
    
    AI_PROVIDERS --> AI_APIS
    RAG_SERVICES --> CHROMA
    JPA_REPOS --> MONGO
```

**Sources:** [AINovalServer/src/main/java/com/ainovel/server/AiNovelServerApplication.java:8-15](), [.cursor/rules/backend_structure.mdc:8-22]()

## Package Structure and Organization

The backend follows a domain-driven package structure within the `com.ainovel.server` base package:

| Package | Purpose | Key Components |
|---------|---------|----------------|
| `web` | HTTP request handling | Controllers, DTOs, request/response objects |
| `service` | Business logic implementation | Service interfaces and implementations |
| `repository` | Data access layer | JPA repositories, custom queries |
| `domain` | Domain models and entities | Entity classes, domain DTOs |
| `config` | Application configuration | Security, database, AI service configs |
| `security` | Authentication and authorization | JWT handling, security filters |
| `common` | Shared utilities | Exception handling, utilities |

### Package Dependency Flow

```mermaid
graph TD
    WEB["web<br/>(Controllers)"]
    SERVICE["service<br/>(Business Logic)"]
    REPO["repository<br/>(Data Access)"]
    DOMAIN["domain<br/>(Models)"]
    CONFIG["config<br/>(Configuration)"]
    SECURITY["security<br/>(Auth)"]
    COMMON["common<br/>(Utilities)"]
    
    WEB --> SERVICE
    SERVICE --> REPO
    REPO --> DOMAIN
    CONFIG --> WEB
    CONFIG --> SERVICE
    CONFIG --> REPO
    SECURITY --> WEB
    COMMON --> WEB
    COMMON --> SERVICE
    COMMON --> REPO
    
    WEB -.-> DOMAIN
    SERVICE -.-> DOMAIN
```

**Sources:** [.cursor/rules/backend_structure.mdc:12-21]()

## Web Layer Architecture

The web layer handles HTTP requests and provides REST API endpoints, with support for both traditional request-response and real-time streaming via SSE.

### Controller Organization

| Controller | Responsibility | Key Endpoints |
|------------|---------------|---------------|
| `AuthController` | User authentication | `/api/v1/auth/login`, `/api/v1/auth/register` |
| `NovelController` | Novel management | `/api/v1/novels`, `/api/v1/novels/{id}` |
| `SceneController` | Scene content management | `/api/v1/scenes`, `/api/v1/scenes/{id}` |
| `AIChatController` | AI chat functionality | `/api/v1/ai/chat` |
| `NextOutlineController` | Story outline generation | `/api/v1/next-outline` |
| `UserAIModelConfigController` | AI model configuration | `/api/v1/user-configs` |

### DTO Structure Pattern

```mermaid
graph LR
    REQUEST["Request DTOs<br/>AuthRequest<br/>CreateNovelRequest<br/>GenerateSceneRequest"]
    
    RESPONSE["Response DTOs<br/>AuthResponse<br/>NovelDto<br/>SceneDto"]
    
    VALIDATION["Validation<br/>@Valid annotations<br/>@NotNull, @NotBlank"]
    
    CONTROLLERS["Controllers<br/>@RestController<br/>@RequestMapping"]
    
    REQUEST --> CONTROLLERS
    CONTROLLERS --> RESPONSE
    VALIDATION --> REQUEST
    VALIDATION --> RESPONSE
```

**Sources:** [.cursor/rules/backend_structure.mdc:19-19]()

## Service Layer Architecture

The service layer contains the core business logic and orchestrates interactions between different system components.

### Core Service Interfaces

| Service Interface | Implementation | Primary Responsibility |
|-------------------|----------------|----------------------|
| `NovelService` | `NovelServiceImpl` | Novel lifecycle management |
| `SceneService` | `SceneServiceImpl` | Scene content and versioning |
| `AIService` | `AIServiceImpl` | AI model abstraction layer |
| `AIChatService` | `AIChatServiceImpl` | Conversational AI features |
| `NextOutlineService` | `NextOutlineServiceImpl` | Story outline generation |
| `RagService` | `RagServiceImpl` | Retrieval-Augmented Generation |
| `EmbeddingService` | `EmbeddingServiceImpl` | Text embedding and similarity |

### Service Layer Dependencies

```mermaid
graph TD
    subgraph "Business Services"
        NOVEL_SVC["NovelService<br/>NovelServiceImpl"]
        SCENE_SVC["SceneService<br/>SceneServiceImpl"] 
        CHAT_SVC["AIChatService<br/>AIChatServiceImpl"]
        OUTLINE_SVC["NextOutlineService<br/>NextOutlineServiceImpl"]
    end
    
    subgraph "Infrastructure Services"
        AI_SVC["AIService<br/>AIServiceImpl"]
        RAG_SVC["RagService<br/>RagServiceImpl"]
        EMBED_SVC["EmbeddingService<br/>EmbeddingServiceImpl"]
        STORAGE_SVC["StorageService<br/>StorageServiceImpl"]
    end
    
    subgraph "AI Integration"
        AI_FACTORY["AIModelProviderFactory"]
        PROVIDER_REGISTRY["AIProviderRegistry"]
        PROVIDERS["AIModelProvider<br/>implementations"]
    end
    
    subgraph "Data Layer"
        REPOSITORIES["JPA Repositories<br/>NovelRepository<br/>SceneRepository"]
    end
    
    NOVEL_SVC --> AI_SVC
    SCENE_SVC --> AI_SVC
    CHAT_SVC --> RAG_SVC
    OUTLINE_SVC --> AI_SVC
    
    AI_SVC --> AI_FACTORY
    AI_FACTORY --> PROVIDER_REGISTRY
    PROVIDER_REGISTRY --> PROVIDERS
    
    NOVEL_SVC --> REPOSITORIES
    SCENE_SVC --> REPOSITORIES
    CHAT_SVC --> REPOSITORIES
    
    RAG_SVC --> EMBED_SVC
    EMBED_SVC --> PROVIDERS
```

**Sources:** [.cursor/rules/backend_structure.mdc:18-18]()

## Repository and Data Access Layer

The repository layer provides data persistence using Spring Data MongoDB with custom query implementations for complex operations.

### Repository Structure

| Repository Interface | Custom Implementation | Entity Type |
|---------------------|----------------------|-------------|
| `NovelRepository` | - | `Novel` |
| `SceneRepository` | - | `Scene` |
| `UserRepository` | `UserRepositoryImpl` | `User` |
| `AIChatSessionRepository` | - | `AIChatSession` |
| `AIChatMessageRepository` | - | `AIChatMessage` |
| `NextOutlineRepository` | `NextOutlineRepositoryImpl` | `NextOutline` |

### Data Model Relationships

```mermaid
erDiagram
    Novel {
        String id PK
        String title
        String authorId FK
        String description
        LocalDateTime createdAt
        LocalDateTime updatedAt
    }
    
    Act {
        String id PK
        String novelId FK
        String title
        Integer orderIndex
        String description
    }
    
    Chapter {
        String id PK
        String actId FK
        String title
        Integer orderIndex
        String description
    }
    
    Scene {
        String id PK
        String chapterId FK
        String title
        String content
        Integer orderIndex
        String summary
        Integer version
    }
    
    User {
        String id PK
        String username
        String email
        String hashedPassword
        LocalDateTime createdAt
    }
    
    AIChatSession {
        String id PK
        String userId FK
        String sceneId FK
        String title
        LocalDateTime createdAt
    }
    
    AIChatMessage {
        String id PK
        String sessionId FK
        String role
        String content
        LocalDateTime timestamp
    }
    
    Novel ||--o{ Act : "contains"
    Act ||--o{ Chapter : "contains"
    Chapter ||--o{ Scene : "contains"
    User ||--o{ Novel : "authors"
    User ||--o{ AIChatSession : "owns"
    AIChatSession ||--o{ AIChatMessage : "contains"
    Scene ||--o{ AIChatSession : "contextFor"
```

**Sources:** [.cursor/rules/backend_structure.mdc:15-16]()

## AI Integration System Architecture

The AI integration system provides a pluggable architecture for multiple AI providers with capability detection and dynamic model selection.

### AI Provider Hierarchy

```mermaid
graph TD
    subgraph "AI Provider Abstraction"
        AI_INTERFACE["AIModelProvider<br/>interface"]
        ABSTRACT_BASE["AbstractAIModelProvider<br/>base implementation"]
    end
    
    subgraph "Direct API Providers"
        OPENAI_DIRECT["OpenAIModelProvider"]
        GEMINI_DIRECT["GeminiModelProvider"]
        ANTHROPIC_DIRECT["AnthropicModelProvider"]
        GROK_DIRECT["GrokModelProvider"]
        SILICON_DIRECT["SiliconFlowModelProvider"]
    end
    
    subgraph "LangChain4j Providers"
        LC4J_BASE["LangChain4jModelProvider"]
        OPENAI_LC4J["OpenAILangChain4jModelProvider"]
        GEMINI_LC4J["GeminiLangChain4jModelProvider"]
        ANTHROPIC_LC4J["AnthropicLangChain4jModelProvider"]
        TOGETHER_LC4J["TogetherAILangChain4jModelProvider"]
        OPENROUTER_LC4J["OpenRouterLangChain4jModelProvider"]
    end
    
    subgraph "Provider Management"
        FACTORY["AIModelProviderFactory"]
        REGISTRY["AIProviderRegistry"]
        CAPABILITY_SERVICE["ProviderCapabilityService"]
    end
    
    AI_INTERFACE --> ABSTRACT_BASE
    ABSTRACT_BASE --> OPENAI_DIRECT
    ABSTRACT_BASE --> GEMINI_DIRECT
    ABSTRACT_BASE --> ANTHROPIC_DIRECT
    ABSTRACT_BASE --> GROK_DIRECT
    ABSTRACT_BASE --> SILICON_DIRECT
    
    AI_INTERFACE --> LC4J_BASE
    LC4J_BASE --> OPENAI_LC4J
    LC4J_BASE --> GEMINI_LC4J
    LC4J_BASE --> ANTHROPIC_LC4J
    LC4J_BASE --> TOGETHER_LC4J
    LC4J_BASE --> OPENROUTER_LC4J
    
    REGISTRY --> OPENAI_DIRECT
    REGISTRY --> GEMINI_DIRECT
    REGISTRY --> OPENAI_LC4J
    REGISTRY --> GEMINI_LC4J
    
    FACTORY --> REGISTRY
    CAPABILITY_SERVICE --> REGISTRY
```

**Sources:** [.cursor/rules/backend_structure.mdc:18-18]()

## Security Architecture

The security system implements JWT-based authentication with reactive Spring Security for both REST endpoints and Server-Sent Events.

### Security Configuration

| Component | Class | Responsibility |
|-----------|-------|---------------|
| Security Config | `SecurityConfig` | Main security configuration |
| JWT Service | `JwtServiceImpl` | Token generation and validation |
| Auth Manager | `JwtAuthenticationManager` | Authentication logic |
| Auth Converter | `JwtServerAuthenticationConverter` | Request authentication conversion |
| Current User Resolver | `CurrentUserMethodArgumentResolver` | `@CurrentUser` parameter resolution |

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant SecurityFilter as "SecurityWebFilterChain"
    participant AuthConverter as "JwtServerAuthenticationConverter"
    participant AuthManager as "JwtAuthenticationManager"
    participant JwtService as "JwtService"
    participant Controller
    
    Client->>SecurityFilter: "HTTP Request with JWT"
    SecurityFilter->>AuthConverter: "Convert to Authentication"
    AuthConverter->>AuthConverter: "Extract JWT from Header"
    AuthConverter->>AuthManager: "Authenticate token"
    AuthManager->>JwtService: "Validate JWT"
    JwtService->>AuthManager: "User details"
    AuthManager->>SecurityFilter: "Authenticated principal"
    SecurityFilter->>Controller: "@CurrentUser User"
    Controller->>Client: "Response"
```

**Sources:** [.cursor/rules/backend_structure.mdc:17-17]()

## Configuration Management

The application uses Spring Boot's configuration system with profile-specific YAML files and Java-based configuration classes.

### Configuration Files Structure

| File | Purpose | Profile |
|------|---------|---------|
| `application.yml` | Base configuration | All |
| `application-dev.yml` | Development settings | dev |
| `application-test.yml` | Test environment | test |

### Key Configuration Classes

```mermaid
graph LR
    subgraph "Configuration Classes"
        MONGO_CONFIG["MongoConfig<br/>@Configuration"]
        SECURITY_CONFIG["SecurityConfig<br/>@Configuration"]
        AI_CONFIG["AIServiceConfig<br/>@Configuration"]
        RAG_CONFIG["RagConfig<br/>@Configuration"]
        STORAGE_CONFIG["StorageConfig<br/>@Configuration"]
        WEB_CONFIG["WebConfig<br/>@Configuration"]
    end
    
    subgraph "External Systems"
        MONGODB[("MongoDB<br/>Database")]
        CHROMA[("ChromaDB<br/>Vector Store")]
        AI_PROVIDERS[("AI Provider APIs")]
        STORAGE[("Storage Service<br/>AliOSS")]
    end
    
    MONGO_CONFIG --> MONGODB
    RAG_CONFIG --> CHROMA
    AI_CONFIG --> AI_PROVIDERS
    STORAGE_CONFIG --> STORAGE
```

**Sources:** [.cursor/rules/backend_structure.mdc:10-14](), [AINovalServer/src/main/resources/application.yml:1-10]()

## Build System and Dependencies

The project uses Maven for dependency management and build automation with Spring Boot parent POM.

### Key Dependencies

| Dependency Group | Key Libraries | Purpose |
|------------------|---------------|---------|
| Spring Boot | `spring-boot-starter-web`, `spring-boot-starter-security` | Core framework |
| Spring Data | `spring-boot-starter-data-mongodb-reactive` | Database access |
| AI Integration | `langchain4j-spring-boot-starter` | AI model integration |
| Security | `jjwt-api` | JWT handling |

**Sources:** [AINovalServer/pom.xml:1-50](), [.cursor/rules/backend_structure.mdc:9-9]()

---

# Page: AI Integration System

# AI Integration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/frontbackapiguide.mdc
- .cursor/rules/gloalrule.mdc

</details>



## Purpose and Scope

This document covers the AI Integration System within MaliangAINovalWriter, which provides a unified interface for multiple AI model providers and AI-powered features for novel writing. The system handles AI chat, content generation, outline planning, and knowledge retrieval through a pluggable provider architecture.

For information about the frontend BLoC patterns that consume these AI services, see [Frontend Architecture](#2.1). For details about the REST API endpoints that expose these AI capabilities, see [API Communication](#2.4).

## System Overview

The AI Integration System consists of four main layers: the AI Service Interface, Provider Registry, Multiple AI Providers (both direct API and LangChain4j integrations), and RAG capabilities for context-aware generation.

### AI Service Architecture

```mermaid
graph TB
    subgraph "Service Layer"
        AIService["AIService<br/>(AIServiceImpl)"]
        AIChatService["AIChatService<br/>(AIChatServiceImpl)"]
        NextOutlineService["NextOutlineService<br/>(NextOutlineServiceImpl)"]
        NovelAIService["NovelAIService<br/>(NovelAIServiceImpl)"]
    end
    
    subgraph "Provider Management"
        AIProviderRegistry["AIProviderRegistryService<br/>Runtime Provider Discovery"]
        AIModelProviderFactory["AIModelProviderFactory<br/>Dynamic Provider Creation"]
        CapabilityService["ProviderCapabilityService<br/>Feature Detection"]
    end
    
    subgraph "Direct API Providers"
        OpenAIProvider["OpenAIModelProvider"]
        GeminiProvider["GeminiModelProvider"]
        AnthropicProvider["AnthropicModelProvider"]
        SiliconFlowProvider["SiliconFlowModelProvider"]
        GrokProvider["GrokModelProvider"]
    end
    
    subgraph "LangChain4j Providers"
        LC4J_OpenAI["OpenAILangChain4jModelProvider"]
        LC4J_Gemini["GeminiLangChain4jModelProvider"]
        LC4J_Anthropic["AnthropicLangChain4jModelProvider"]
        LC4J_TogetherAI["TogetherAILangChain4jModelProvider"]
        LC4J_OpenRouter["OpenRouterLangChain4jModelProvider"]
    end
    
    subgraph "RAG System"
        RagService["RagService<br/>(RagServiceImpl)"]
        EmbeddingService["EmbeddingService<br/>(EmbeddingServiceImpl)"]
        ChromaVectorStore["ChromaVectorStore"]
        NovelRagAssistant["NovelRagAssistant<br/>(NovelRagAssistantImpl)"]
    end
    
    AIService --> AIProviderRegistry
    AIChatService --> AIModelProviderFactory
    NextOutlineService --> AIModelProviderFactory
    NovelAIService --> AIModelProviderFactory
    
    AIProviderRegistry --> CapabilityService
    AIModelProviderFactory --> OpenAIProvider
    AIModelProviderFactory --> GeminiProvider
    AIModelProviderFactory --> AnthropicProvider
    
    AIProviderRegistry --> LC4J_OpenAI
    AIProviderRegistry --> LC4J_Gemini
    AIProviderRegistry --> LC4J_Anthropic
    
    AIChatService --> RagService
    NovelAIService --> NovelRagAssistant
    RagService --> EmbeddingService
    EmbeddingService --> ChromaVectorStore
```

**Sources:** [.cursor/rules/frontbackapiguide.mdc:114-119](), [.cursor/rules/gloalrule.mdc:140-151]()

## AI Model Provider Architecture

The system implements a provider pattern where each AI service can work with multiple AI providers through a common interface. The `AIModelProvider` interface defines the contract for all providers.

### Provider Interface and Implementation

```mermaid
classDiagram
    class AIModelProvider {
        <<interface>>
        +getProviderName() String
        +isConfigurationValid(config) boolean
        +validateApiKey(apiKey, config) CompletableFuture~Boolean~
        +chat(request) Flux~String~
        +getAvailableModels(config) List~String~
    }
    
    class AbstractAIModelProvider {
        <<abstract>>
        #validateConfig(config) void
        #createWebClient(config) WebClient
        +chat(request) Flux~String~*
    }
    
    class OpenAIModelProvider {
        -PROVIDER_NAME "OpenAI"
        -API_BASE_URL "https://api.openai.com/v1"
        +chat(request) Flux~String~
        +getAvailableModels(config) List~String~
    }
    
    class GeminiModelProvider {
        -PROVIDER_NAME "Gemini"
        -API_BASE_URL "https://generativelanguage.googleapis.com/v1beta"
        +chat(request) Flux~String~
        +streamGenerateContent(request) Flux~String~
    }
    
    class AnthropicModelProvider {
        -PROVIDER_NAME "Anthropic"
        -API_BASE_URL "https://api.anthropic.com/v1"
        +chat(request) Flux~String~
        +createMessage(request) Flux~String~
    }
    
    AIModelProvider <|-- AbstractAIModelProvider
    AbstractAIModelProvider <|-- OpenAIModelProvider
    AbstractAIModelProvider <|-- GeminiModelProvider
    AbstractAIModelProvider <|-- AnthropicModelProvider
```

**Sources:** [.cursor/rules/frontbackapiguide.mdc:102-103](), [.cursor/rules/gloalrule.mdc:79-80]()

### Provider Factory and Registry

The `AIModelProviderFactory` creates provider instances dynamically based on configuration, while `AIProviderRegistry` manages runtime provider discovery and capability detection.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `AIModelProviderFactory` | Creates provider instances | `createProvider(providerName)`, `getSupportedProviders()` |
| `AIProviderRegistryService` | Runtime provider management | `getAvailableProviders()`, `getProviderCapabilities()` |
| `ProviderCapabilityService` | Detects provider features | `detectCapabilities(provider)`, `supportsStreaming()` |

**Sources:** [.cursor/rules/frontbackapiguide.mdc:213-217](), [.cursor/rules/gloalrule.mdc:79-80]()

## LangChain4j Integration Layer

The system provides LangChain4j integration for enhanced AI capabilities through specialized providers that wrap LangChain4j functionality. This allows the application to leverage the extensive LangChain4j ecosystem for embeddings, vector stores, and model orchestration.

```mermaid
graph LR
    subgraph "LangChain4j Providers"
        LC4J_Base["LangChain4jModelProvider<br/>(Base Interface)"]
        
        LC4J_OpenAI["OpenAILangChain4jModelProvider<br/>ChatLanguageModel"]
        LC4J_Gemini["GeminiLangChain4jModelProvider<br/>VertexAiGeminiChatModel"]
        LC4J_Anthropic["AnthropicLangChain4jModelProvider<br/>AnthropicChatModel"]
        LC4J_Together["TogetherAILangChain4jModelProvider<br/>OpenAiChatModel"]
        LC4J_OpenRouter["OpenRouterLangChain4jModelProvider<br/>OpenAiChatModel"]
    end
    
    subgraph "LangChain4j Core"
        ChatLanguageModel["dev.langchain4j.model.chat.ChatLanguageModel"]
        StreamingChatLanguageModel["dev.langchain4j.model.chat.StreamingChatLanguageModel"]
        EmbeddingModel["dev.langchain4j.model.embedding.EmbeddingModel"]
    end
    
    LC4J_Base --> LC4J_OpenAI
    LC4J_Base --> LC4J_Gemini
    LC4J_Base --> LC4J_Anthropic
    LC4J_Base --> LC4J_Together
    LC4J_Base --> LC4J_OpenRouter
    
    LC4J_OpenAI --> ChatLanguageModel
    LC4J_Gemini --> StreamingChatLanguageModel
    LC4J_Anthropic --> ChatLanguageModel
    
    LC4J_OpenAI --> EmbeddingModel
```

**Sources:** [.cursor/rules/gloalrule.mdc:153-162](), [.cursor/rules/gloalrule.mdc:130-133]()

## AI Service Layer

The service layer provides high-level AI functionality for different novel writing features. Each service handles specific use cases while utilizing the underlying provider system.

### Core AI Services

| Controller | Service Implementation | Primary Function |
|------------|------------------------|------------------|
| `AIChatController` | `AIChatServiceImpl` | Handles `/api/v1/ai-chat` endpoints for interactive chat and memory sessions. |
| `NextOutlineController` | `NextOutlineServiceImpl` | Manages story progression logic and `/generate-stream` endpoints. |
| `NovelAIController` | `NovelAIServiceImpl` | Exposes universal AI requests via `/api/v1/ai/universal`. |

**Sources:** [.cursor/rules/frontbackapiguide.mdc:99-119](), [.cursor/rules/frontbackapiguide.mdc:213-221]()

### AI Chat Service Implementation

The `AIChatServiceImpl` handles both regular AI chat and memory-enhanced conversations. It manages session state and integrates with the RAG system for context-aware responses.

| Method | Purpose | Event Name |
|--------|---------|------------|
| `streamMessage()` | Standard AI chat streaming | `chat-message` |
| `streamMessageWithMemory()` | Context-aware chat with RAG | `chat-message-memory` |
| `createSession()` | Initialize chat session | N/A (POST) |

**Sources:** [.cursor/rules/frontbackapiguide.mdc:54-57](), [.cursor/rules/frontbackapiguide.mdc:105-107]()

## RAG (Retrieval Augmented Generation) System

The RAG system provides context-aware AI responses by retrieving relevant information from the novel's knowledge base and incorporating it into AI prompts.

### RAG Architecture

```mermaid
graph TB
    subgraph "RAG Service Layer"
        RagService["RagService<br/>(RagServiceImpl)"]
        NovelRagAssistant["NovelRagAssistant<br/>(NovelRagAssistantImpl)"]
        EmbeddingService["EmbeddingService<br/>(EmbeddingServiceImpl)"]
    end
    
    subgraph "Vector Storage"
        VectorStore["VectorStore<br/>(Interface)"]
        ChromaVectorStore["ChromaVectorStore<br/>(Implementation)"]
        ChromaEmbeddingStoreProvider["ChromaEmbeddingStoreProvider<br/>(LangChain4j Bridge)"]
    end
    
    subgraph "Embedding Models"
        LangChain4jEmbeddingModel["LangChain4jEmbeddingModel<br/>Text-to-Vector Conversion"]
        EmbeddingModel["dev.langchain4j.model.embedding.EmbeddingModel"]
    end
    
    subgraph "Knowledge Management"
        IndexingService["IndexingService<br/>(IndexingServiceImpl)"]
        KnowledgeService["KnowledgeService<br/>(KnowledgeServiceImpl)"]
        KnowledgeChunk["KnowledgeChunk<br/>(Entity)"]
    end
    
    RagService --> NovelRagAssistant
    NovelRagAssistant --> EmbeddingService
    EmbeddingService --> VectorStore
    VectorStore --> ChromaVectorStore
    ChromaVectorStore --> ChromaEmbeddingStoreProvider
    
    EmbeddingService --> LangChain4jEmbeddingModel
    LangChain4jEmbeddingModel --> EmbeddingModel
    
    RagService --> IndexingService
    IndexingService --> KnowledgeService
    KnowledgeService --> KnowledgeChunk
```

**Sources:** [.cursor/rules/gloalrule.mdc:54-55](), [.cursor/rules/gloalrule.mdc:140-142]()

## API Integration Patterns

The AI Integration System follows consistent patterns for both REST and Server-Sent Events (SSE) communication.

### Streaming Response Patterns

The system uses `ServerSentEvent` to stream AI responses to the frontend.

```mermaid
sequenceDiagram
    participant Client as "Flutter Client (SseClient)"
    participant Controller as "AIChatController"
    participant Service as "AIChatServiceImpl"
    participant Provider as "AIModelProvider"
    
    Client->>Controller: POST /api/v1/ai-chat/messages/stream
    Controller->>Service: streamMessage(userId, novelId, sessionId, content)
    Service->>Provider: chat(universalRequest)
    
    loop Streaming Response
        Provider-->>Service: Flux<String> chunk
        Service-->>Controller: Flux<ServerSentEvent<AIChatMessage>>
        Controller-->>Client: event: chat-message data: {JSON}
    end
    
    Service-->>Controller: event: complete data: [DONE]
    Controller-->>Client: Connection closed
```

**Sources:** [.cursor/rules/frontbackapiguide.mdc:41-60](), [.cursor/rules/frontbackapiguide.mdc:186-203]()

### Error Handling and Resilience

The system implements comprehensive error handling across all AI provider integrations.

| Error Type | Handling Strategy | Event Name |
|------------|-------------------|------------|
| AI Generation Error | Push error event via SSE | `chat-error` |
| Memory Mode Error | Push specific memory error event | `chat-error-memory` |
| Outline Error | Push outline specific error | `outline-error` |
| Unauthorized | 401 Interceptor triggers logout | N/A |

**Sources:** [.cursor/rules/frontbackapiguide.mdc:38-39](), [.cursor/rules/frontbackapiguide.mdc:54-60](), [.cursor/rules/frontbackapiguide.mdc:181]()

---

# Page: API Communication

# API Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/frontbackapiguide.mdc
- .cursor/rules/gloalrule.mdc

</details>



This document describes the communication protocols and patterns between the Flutter frontend and Spring Boot backend in the MaliangAINovalWriter platform. It covers REST API conventions, Server-Sent Events (SSE) streaming, authentication mechanisms, data transfer objects, and error handling patterns.

## Communication Architecture Overview

The platform uses a layered communication architecture where the Flutter frontend communicates with the Spring Boot backend through standardized REST APIs and Server-Sent Events for real-time streaming.

### Frontend-Backend Communication Flow

```mermaid
flowchart TB
    subgraph "Flutter Frontend (AINoval/lib/services/api_service/)"
        UI["UI Screens"]
        BLoC["BLoC State Management"]
        Repo["Repository Layer (repositories/impl/)"]
        ApiClient["ApiClient (base/api_client.dart)"]
        SseClient["SseClient (base/sse_client.dart)"]
    end
    
    subgraph "Communication Layer"
        REST["/api/v1/** REST Endpoints"]
        SSE["Server-Sent Events (text/event-stream)"]
        Auth["JWT (Authorization: Bearer)"]
    end
    
    subgraph "Spring Boot Backend (AINovalServer/src/main/java/com/ainovel/server/)"
        Controllers["@RestController (web/controller/)"]
        Services["@Service Layer (service/)"]
        Data["Repository Layer (repository/)"]
    end
    
    UI --> BLoC
    BLoC --> Repo
    Repo --> ApiClient
    Repo --> SseClient
    
    ApiClient --> REST
    SseClient --> SSE
    
    REST --> Auth
    SSE --> Auth
    
    REST --> Controllers
    SSE --> Controllers
    Controllers --> Services
    Services --> Data
```

**Sources:** [.cursor/rules/frontbackapiguide.mdc:1-27](), [.cursor/rules/frontbackapiguide.mdc:121-124]()

### Core Communication Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `ApiClient` | [AINoval/lib/services/api_service/base/api_client.dart]() | HTTP client (Dio-based) for REST API calls with 401 interceptors. |
| `SseClient` | [AINoval/lib/services/api_service/base/sse_client.dart]() | Specialized client for handling `text/event-stream` and chunk parsing. |
| `AppConfig` | [AINoval/lib/config/app_config.dart]() | Stores `apiBaseUrl` and global log levels. |
| `@RestController` | [AINovalServer/src/main/java/com/ainovel/server/web/controller/]() | Backend entry points handling DTO validation and response mapping. |

**Sources:** [.cursor/rules/frontbackapiguide.mdc:7-9](), [.cursor/rules/frontbackapiguide.mdc:29-38](), [.cursor/rules/frontbackapiguide.mdc:121-124]()

## REST API Communication

### URL Convention and HTTP Methods

The API follows a strict URL convention where all endpoints are prefixed with `/api/v1/`. The `AppConfig.apiBaseUrl` includes this prefix; duplicating it in the request path will cause 404 errors.

*   **POST Preference**: Except for specific GET-SSE endpoints (like novel import status), all interfaces use POST. [ .cursor/rules/frontbackapiguide.mdc:11-13 ]()
*   **Path Structure**: Follows `/{module}/{action}` or `/{module}/{resource}/{action}`. [ .cursor/rules/frontbackapiguide.mdc:74-78 ]()

```mermaid
flowchart LR
    subgraph "Frontend Code (Dart)"
        Call["apiClient.post('/novels/create', data: { ... })"]
    end
    
    subgraph "Network Layer"
        Base["AppConfig.apiBaseUrl"]
        Full["https://domain.com/api/v1/novels/create"]
    end
    
    Call --> Base
    Base --> Full
```

**Sources:** [.cursor/rules/frontbackapiguide.mdc:7-13](), [.cursor/rules/frontbackapiguide.mdc:151-153]()

### Required Request Headers

| Header | Value | Purpose |
|--------|-------|---------|
| `Authorization` | `Bearer {token}` | JWT authentication. [ .cursor/rules/frontbackapiguide.mdc:16 ]() |
| `X-User-Id` | `{userId}` | Secondary user identification. [ .cursor/rules/frontbackapiguide.mdc:17 ]() |
| `Content-Type` | `application/json` | Required for all JSON payloads. [ .cursor/rules/frontbackapiguide.mdc:18 ]() |

## Server-Sent Events (SSE) Streaming

SSE is utilized for AI content generation (typewriter effect) and long-running task progress (novel import).

### SSE Implementation Architecture

```mermaid
sequenceDiagram
    participant Repo as "ChatRepositoryImpl"
    participant Client as "SseClient"
    participant Controller as "AIChatController"
    participant Service as "AIChatService"

    Repo->>Client: streamEvents('/ai-chat/messages/stream', body)
    Client->>Controller: POST (Accept: text/event-stream)
    Controller->>Service: streamMessage(request)
    
    loop AI Generating
        Service-->>Controller: Flux<ServerSentEvent>
        Controller-->>Client: event: chat-message\ndata: {"content": "..."}
    end
    
    Service-->>Controller: [DONE] signal
    Controller-->>Client: event: complete\ndata: {"data": "[DONE]"}
    Client-->>Repo: onDone()
```

**Sources:** [.cursor/rules/frontbackapiguide.mdc:41-67](), [.cursor/rules/frontbackapiguide.mdc:184-210]()

### SSE Event White-list

| Event Name | Usage | Data Payload |
|------------|-------|--------------|
| `chat-message` | Standard AI chat chunks. | `AIChatMessage` JSON |
| `chat-error` | Streaming errors. | Error JSON |
| `chat-message-memory` | Memory-mode AI chunks. | `AIChatMessage` JSON |
| `outline-chunk` | Plot deduction (Next Outline). | Chunk JSON |
| `message` | Universal AI utility. | Generic JSON |
| `complete` | Stream completion signal. | `{"data":"[DONE]"}` |

**Sources:** [.cursor/rules/frontbackapiguide.mdc:54-61](), [.cursor/rules/frontbackapiguide.mdc:196-198]()

## Authentication and Security

### JWT and 401 Interception
The `ApiClient` includes a Dio interceptor that monitors response status. If a `401 Unauthorized` is received, it automatically triggers `AuthService.logout()` to clear local state. [ .cursor/rules/frontbackapiguide.mdc:38-39 ]()

### User Context Resolution
Backend controllers use the `@CurrentUser` annotation to resolve the `userId` from the JWT token. If the token is missing or invalid, the system falls back to checking the `userId` in the request body; if both are missing, a 401 is returned. [ .cursor/rules/frontbackapiguide.mdc:167-169 ]()

### Novel Isolation
All novel-related APIs (AI chat, memory mode, plot deduction) strictly require a `novelId`. Requests lacking this ID are rejected with a 4XX error to ensure data privacy between different novels. [ .cursor/rules/frontbackapiguide.mdc:24-25 ]()

**Sources:** [.cursor/rules/frontbackapiguide.mdc:167-175](), [AINovalServer/src/main/java/com/ainovel/server/security/CurrentUser.java]()

## Data Transfer Protocols

### DTO Naming and Structure
The project maintains a strict separation between database entities and web data transfer objects.

*   **Backend Location**: `com.ainovel.server.web.dto` [ .cursor/rules/frontbackapiguide.mdc:161 ]()
*   **Naming Patterns**:
    *   Input: `{Action}{Resource}Dto` (e.g., `SessionCreateDto`). [ .cursor/rules/frontbackapiguide.mdc:79-81 ]()
    *   Output: `{Resource}Response` or `{Resource}WithDetailsDto`. [ .cursor/rules/frontbackapiguide.mdc:158-161 ]()

### Standard Error Format
All failed requests return a unified JSON structure:
```json
{
  "code": -1,
  "message": "Error description for user",
  "error": "Technical stack trace or detail (optional)"
}
```
**Sources:** [.cursor/rules/frontbackapiguide.mdc:37-38](), [.cursor/rules/frontbackapiguide.mdc:177-179]()

## Module-Specific Protocols

### AI Chat & Memory Mode
*   **Path**: `/ai-chat/messages/stream` or `/ai-chat/messages/stream-with-memory`. [ .cursor/rules/frontbackapiguide.mdc:101-106 ]()
*   **Config**: AI parameters (temperature, model) are passed via `aiConfig` inside the `metadata` field of the request DTO. [ .cursor/rules/frontbackapiguide.mdc:102 ]()

### Novel Import Workflow
Importing large files uses a three-step asynchronous protocol:
1.  **Upload**: `POST /novels/upload-preview` -> Returns `previewSessionId`. [ .cursor/rules/frontbackapiguide.mdc:90 ]()
2.  **Preview**: `POST /novels/preview` -> Returns chapter/scene parsing results for user adjustment. [ .cursor/rules/frontbackapiguide.mdc:91 ]()
3.  **Confirm**: `POST /novels/confirm` -> Returns `jobId`. [ .cursor/rules/frontbackapiguide.mdc:92 ]()
4.  **Monitor**: `GET /novels/import/{jobId}/status` (SSE) -> Streams `ImportStatus` JSON. [ .cursor/rules/frontbackapiguide.mdc:93 ]()

### Batch Scene Operations
To reduce network overhead, scene updates are batched using `POST /novels/upsert-chapter-scenes-batch` which accepts a `ChapterScenesDto` containing multiple scene entities. [ .cursor/rules/frontbackapiguide.mdc:127-128 ]()

**Sources:** [.cursor/rules/frontbackapiguide.mdc:89-118]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/documentation_links.mdc
- .cursor/rules/project_overview.mdc

</details>



This document describes the development workflow, project organization, and collaboration practices for the MaliangAINovalWriter platform. It covers the project structure, documentation system, development methodology, and quality assurance processes used to coordinate frontend and backend development.

For information about setting up the development environment, see [Development Environment Setup](#3.1). For coding standards and guidelines, see [Code Style and Quality Guidelines](#3.2). For details about the documentation organization, see [Documentation System](#3.3).

## Project Structure and Organization

The MaliangAINovalWriter project follows a structured approach with clear separation between frontend and backend components, comprehensive documentation, and organized development artifacts.

### Project Directory Layout

```mermaid
graph TD
    ROOT["MaliangAINovalWriter/"]
    
    subgraph "Core Applications"
        FRONTEND["AINoval/<br/>Flutter Frontend"]
        BACKEND["AINovalServer/<br/>Spring Boot Backend"]
    end
    
    subgraph "Documentation System"
        DOC_LINKS[".cursor/rules/documentation_links.mdc<br/>Central Documentation Index"]
        PROJ_OVERVIEW[".cursor/rules/project_overview.mdc<br/>Project Entry Points"]
        ARCH_DOC["项目架构说明.md<br/>Architecture Documentation"]
        VERSION_DOC["版本控制功能说明.md<br/>Version Control Guide"]
    end
    
    subgraph "Development Documentation"
        REQUIREMENTS["需求文档/<br/>Requirements Documentation"]
        PROTOTYPES["原型图/<br/>UI/UX Prototypes"]
        TESTING["测试计划与文档/<br/>Testing Plans"]
        BACKEND_DEV["后端开发文档/<br/>Backend Development Docs"]
        FRONTEND_ITER["前端产品敏捷迭代计划/<br/>Frontend Agile Iteration"]
    end
    
    subgraph "API Testing"
        POSTMAN_ROOT["postman/<br/>API Collections"]
    end
    
    ROOT --> FRONTEND
    ROOT --> BACKEND
    ROOT --> DOC_LINKS
    ROOT --> PROJ_OVERVIEW
    ROOT --> ARCH_DOC
    ROOT --> VERSION_DOC
    ROOT --> REQUIREMENTS
    ROOT --> PROTOTYPES
    ROOT --> TESTING
    ROOT --> BACKEND_DEV
    ROOT --> FRONTEND_ITER
    ROOT --> POSTMAN_ROOT
```

**Sources:** [.cursor/rules/documentation_links.mdc:6-24](), [.cursor/rules/project_overview.mdc:8-15]()

### Development Methodology

The project follows an agile development approach with iterative development cycles and collaborative practices between frontend and backend teams. The frontend and backend maintain their own specific entry points and README files to guide developers.

```mermaid
graph TB
    subgraph "Development Process"
        REQUIREMENTS_PHASE["Requirements Analysis<br/>需求文档/ directory"]
        DESIGN_PHASE["UI/UX Design<br/>原型图/ directory"]
        DEVELOPMENT_PHASE["Parallel Development"]
        TESTING_PHASE["Testing & QA<br/>测试计划与文档/ directory"]
    end
    
    subgraph "Frontend Development"
        FE_PLAN["前端产品敏捷迭代计划/<br/>Frontend Agile Planning"]
        FE_ENTRY["AINoval/lib/main.dart<br/>Frontend Entry"]
        FE_README["AINoval/README.md<br/>Frontend Guide"]
    end
    
    subgraph "Backend Development"
        BE_PLAN["后端开发文档/<br/>Backend Development Docs"]
        BE_ENTRY["AiNovelServerApplication.java<br/>Backend Entry"]
        BE_README["AINovalServer/README.md<br/>Backend Guide"]
    end
    
    subgraph "Integration & Deployment"
        API_TESTING["postman/ API Testing"]
        PERF_TESTING["PERFORMANCE_TESTING.md<br/>Performance Validation"]
    end
    
    REQUIREMENTS_PHASE --> DESIGN_PHASE
    DESIGN_PHASE --> DEVELOPMENT_PHASE
    DEVELOPMENT_PHASE --> FE_PLAN
    DEVELOPMENT_PHASE --> BE_PLAN
    FE_PLAN --> FE_ENTRY
    FE_ENTRY --> FE_README
    BE_PLAN --> BE_ENTRY
    BE_ENTRY --> BE_README
    FE_README --> TESTING_PHASE
    BE_README --> TESTING_PHASE
    TESTING_PHASE --> API_TESTING
    API_TESTING --> PERF_TESTING
```

**Sources:** [.cursor/rules/project_overview.mdc:10-14](), [.cursor/rules/documentation_links.mdc:10-24]()

## Documentation Workflow

The project maintains a comprehensive documentation system organized into specialized directories with clear ownership and update responsibilities, managed primarily through Cursor Rules (`.mdc` files).

### Documentation Organization Structure

| Documentation Type | File/Directory | Purpose | Target Audience |
|-------------------|-----------|---------|----------------|
| Central Index | `.cursor/rules/documentation_links.mdc` | Master list of all documentation resources | All developers |
| Project Entry | `.cursor/rules/project_overview.mdc` | High-level entry points for FE and BE | New developers |
| Architecture | `项目架构说明.md` | System architecture overview | Technical leads, architects |
| Backend Performance | `AINovalServer/PERFORMANCE_TESTING.md` | Guidelines for load and stress testing | Backend developers, QA |
| Version Control | `版本控制功能说明.md` | Git workflow and versioning logic | All developers |
| API Collections | `postman/` | API testing and documentation | All developers |

### Documentation Maintenance Process

```mermaid
graph LR
    subgraph "Central Documentation Hub"
        DOC_LINKS_MDC[".cursor/rules/documentation_links.mdc<br/>Central Index"]
        PROJ_OVERVIEW_MDC[".cursor/rules/project_overview.mdc<br/>Project Entry Points"]
    end
    
    subgraph "Feature Documentation"
        REQUIREMENTS_DIR["需求文档/<br/>Product Requirements"]
        PROTOTYPES_DIR["原型图/<br/>UI/UX Mockups"]
        TESTING_DIR["测试计划与文档/<br/>Test Plans"]
    end
    
    subgraph "Technical Documentation"
        BACKEND_DOCS["后端开发文档/<br/>BE Design Docs"]
        FRONTEND_DOCS["前端产品敏捷迭代计划/<br/>FE Agile Planning"]
        ARCH_MD["项目架构说明.md<br/>System Architecture"]
    end
    
    DOC_LINKS_MDC --> REQUIREMENTS_DIR
    DOC_LINKS_MDC --> PROTOTYPES_DIR
    DOC_LINKS_MDC --> TESTING_DIR
    DOC_LINKS_MDC --> BACKEND_DOCS
    DOC_LINKS_MDC --> FRONTEND_DOCS
    DOC_LINKS_MDC --> ARCH_MD
    
    PROJ_OVERVIEW_MDC --> ARCH_MD
```

**Sources:** [.cursor/rules/documentation_links.mdc:6-24](), [.cursor/rules/project_overview.mdc:10-15]()

## Development Process and Team Collaboration

The development workflow emphasizes parallel development with clear integration points and comprehensive testing at multiple levels.

### Core Entry Points

The project defines specific entry points for starting the development environment:

- **Backend**: `com.ainovel.server.AiNovelServerApplication` [AINovalServer/src/main/java/com/ainovel/server/AiNovelServerApplication.java:11-11]()
- **Frontend**: `AINoval/lib/main.dart` [AINoval/lib/main.dart:10-10]()

### Sprint and Iteration Management

The team coordinates through specialized documentation directories:

1.  **Requirement Validation**: Handled within the `需求文档/` directory.
2.  **Agile Planning**: Frontend tasks are tracked in `前端产品敏捷迭代计划/`.
3.  **Backend Design**: Technical implementation details are stored in `后端开发文档/`.
4.  **Performance Verification**: Guided by `AINovalServer/PERFORMANCE_TESTING.md`.

**Sources:** [.cursor/rules/documentation_links.mdc:14-22](), [.cursor/rules/project_overview.mdc:10-11]()

## Testing and Quality Assurance Workflow

The project implements a multi-layered testing approach covering manual UI testing, API validation via Postman, and backend performance testing.

### Testing Infrastructure

```mermaid
graph TB
    subgraph "API & Performance"
        POSTMAN_ROOT["postman/<br/>Global API Collections"]
        PERF_MD["AINovalServer/PERFORMANCE_TESTING.md<br/>Performance Guide"]
    end
    
    subgraph "Quality Assurance"
        TEST_PLANS["测试计划与文档/<br/>Test Strategies"]
        BACKEND_README["AINovalServer/README.md<br/>Testing Procedures"]
    end
    
    POSTMAN_ROOT --> TEST_PLANS
    PERF_MD --> BACKEND_README
```

**Sources:** [.cursor/rules/documentation_links.mdc:14-23](), [.cursor/rules/project_overview.mdc:14-14]()

## Project Governance and Standards

The development workflow enforces consistent project standards through global configuration and documentation guidelines.

### Version Control and Collaboration

The project uses Git for version control with structured branching and documentation practices as outlined in `版本控制功能说明.md`. The development team coordinates through:

1.  **Centralized Indexing**: All developers refer to `.cursor/rules/documentation_links.mdc` to find relevant specifications.
2.  **API Coordination**: Through Postman collections and `AINovalServer/README.md`.
3.  **Performance Monitoring**: Via automated performance testing and reporting documented in `PERFORMANCE_TESTING.md`.

**Sources:** [.cursor/rules/documentation_links.mdc:11-14](), [.cursor/rules/project_overview.mdc:12-15]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- AINoval/.gitignore
- AINoval/.metadata
- AINoval/analysis_options.yaml

</details>



This document provides comprehensive instructions for setting up the development environment for the MaliangAINovalWriter platform. It covers the installation and configuration of all necessary tools, frameworks, and dependencies required to develop, build, and run both the Flutter frontend and Spring Boot backend components.

## Project Structure Overview

The MaliangAINovalWriter repository contains two main application components organized as separate projects within a single repository structure.

### Development Environment Directory Structure

```mermaid
graph TD
    ROOT["MaliangAINovalWriter/"]
    FRONTEND["AINoval/"]
    BACKEND["AINovalServer/"]
    GITIGNORE[".gitignore"]
    
    ROOT --> FRONTEND
    ROOT --> BACKEND  
    ROOT --> GITIGNORE
    
    FRONTEND --> FLUTTER_METADATA[".metadata"]
    FRONTEND --> FLUTTER_GITIGNORE[".gitignore"]
    FRONTEND --> ANALYSIS_OPTS["analysis_options.yaml"]
    FRONTEND --> LIB_DIR["lib/"]
    
    BACKEND --> SRC_DIR["src/"]
    BACKEND --> TARGET["target/"]
    
    LIB_DIR --> MAIN_DART["main.dart"]
    SRC_DIR --> MAIN_JAVA["src/main/java/"]
```

Sources: [.gitignore:1-7](), [AINoval/.gitignore:1-47](), [AINoval/.metadata:1-31](), [AINoval/analysis_options.yaml:1-45]()

## Prerequisites and System Requirements

### Required Development Tools

| Tool | Version | Purpose |
|------|---------|---------|
| Flutter SDK | 3.x (stable) | Frontend development framework |
| Dart SDK | 3.x | Programming language for Flutter |
| Java JDK | 23 | Backend development platform |
| MongoDB | 7.0+ | Primary document database |
| Maven | 3.8+ | Backend dependency management |
| Git | 2.30+ | Version control system |

### Recommended IDEs

| IDE | Components | Configuration |
|-----|------------|---------------|
| IntelliJ IDEA | Flutter plugin, Dart plugin, Spring Boot plugin | Full-stack development |
| Visual Studio Code | Flutter extension, Java extensions | Lightweight development |

Sources: [AINoval/.metadata:6-8](), [.gitignore:2-4]()

## Frontend Environment Setup

### Flutter SDK Configuration

The Flutter frontend is configured for the stable channel. The `.metadata` file tracks the specific SDK revision to ensure environment consistency across the development team.

```mermaid
graph LR
    FLUTTER_SDK["Flutter SDK (stable)"]
    DART_RUNTIME["Dart Runtime"] 
    WEB_SUPPORT["Web Platform"]
    ROOT_SUPPORT["Root Platform"]
    
    FLUTTER_SDK --> DART_RUNTIME
    FLUTTER_SDK --> WEB_SUPPORT
    FLUTTER_SDK --> ROOT_SUPPORT
    
    DART_RUNTIME --> METADATA_CONFIG[".metadata"]
    WEB_SUPPORT --> METADATA_CONFIG
    ROOT_SUPPORT --> METADATA_CONFIG
```

- **Flutter Channel**: `stable` [AINoval/.metadata:8-8]()
- **Flutter Revision**: `17025dd88227cd9532c33fa78f5250d548d87e9a` [AINoval/.metadata:7-7]()
- **Project Type**: `app` [AINoval/.metadata:10-10]()

### Linter and Analysis Configuration

The frontend utilizes `flutter_lints` for code quality. The `analysis_options.yaml` file defines strict rules for the Dart analyzer, including:
- **Error Level Enforcement**: `missing_required_param`, `missing_return`, and `must_be_immutable` are treated as hard errors [AINoval/analysis_options.yaml:37-40]().
- **Code Style**: Mandatory `prefer_const_constructors`, `prefer_final_fields`, and `camel_case_types` [AINoval/analysis_options.yaml:14-21]().
- **Exclusions**: Generated files like `*.g.dart` and `*.freezed.dart` are excluded from analysis [AINoval/analysis_options.yaml:42-45]().

Sources: [AINoval/.metadata:6-21](), [AINoval/analysis_options.yaml:1-45]()

## Backend Environment Setup

### Java 23 and Maven Configuration

The `AINovalServer` is a Spring Boot application targeting Java 23. Developers must ensure their `JAVA_HOME` points to a JDK 23 installation.

```mermaid
graph TB
    JAVA_JDK["Java JDK 23"]
    MAVEN["Maven 3.8+"]
    SPRING_BOOT["Spring Boot Framework"]
    TARGET_DIR["AINovalServer/target/"]
    
    JAVA_JDK --> MAVEN
    MAVEN --> SPRING_BOOT
    SPRING_BOOT --> TARGET_DIR
    
    TARGET_DIR -.-> GITIGNORE_EXCLUSION[".gitignore exclusion"]
```

The build process populates the `target/` directory, which is explicitly ignored to prevent binary bloat in the repository [.gitignore:2]().

### Local MongoDB Setup

The backend requires a MongoDB instance. For local development, it is recommended to run MongoDB as a replica set to support transactions (required by certain Spring Data MongoDB features).
- **Default Port**: `27017`
- **Database Name**: `ainovel` (typically configured in `application.yml`)

Sources: [.gitignore:2]()

## IDE Configuration

### Project-Wide Exclusions

To maintain a clean repository, IDE-specific files and AI-assistant temporary data are ignored:
- **IntelliJ**: `.idea/` and `*.iml` files [AINoval/.gitignore:15-19]()
- **VS Code**: `.vscode/` (though often kept for shared launch tasks) [AINoval/.gitignore:21-24]()
- **Qodo**: `.qodo` directories generated by AI coding tools [.gitignore:1]()

### Flutter Build Artifacts

Standard Flutter/Dart temporary files are excluded to prevent sync conflicts:
- **Dependencies**: `.dart_tool/`, `.pub-cache/`, `.pub/` [AINoval/.gitignore:29-33]()
- **Builds**: `/build/` and platform-specific debug/release folders [AINoval/.gitignore:34-45]()

## Version Control Strategy

The project implements a multi-level gitignore strategy:

1.  **Root `.gitignore`**: Handles cross-project concerns like IDEs and the Java backend `target` folder [.gitignore:1-7]().
2.  **Frontend `.gitignore`**: Handles Flutter-specific artifacts, mobile build outputs (Android/iOS), and Dart package managers [AINoval/.gitignore:1-47]().

### Migration Tracking

The project uses Flutter's migration tool metadata to track platform-specific changes. The `unmanaged_files` section in `.metadata` protects core files like `lib/main.dart` from being overwritten during automated Flutter upgrades [AINoval/.metadata:28-31]().

Sources: [.gitignore:1-7](), [AINoval/.gitignore:1-47](), [AINoval/.metadata:1-31]()

---

# Page: Code Style and Quality Guidelines

# Code Style and Quality Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/frontend_structure.mdc
- .cursor/rules/web.mdc
- AINoval/analysis_options.yaml

</details>



This document defines the coding standards, quality guidelines, and style conventions used across the MaliangAINovalWriter platform. It covers both frontend (Flutter/Dart) and backend (Spring Boot/Java) development practices to ensure consistent, maintainable, and high-quality code.

## Code Style Overview

The project maintains strict coding standards through automated linting, consistent naming conventions, and architectural patterns. Both frontend and backend codebases follow their respective ecosystem best practices while maintaining cross-platform consistency.

### Code Quality Enforcement Flow

```mermaid
graph TB
    DEV["Developer"] --> WRITE["Write Code"]
    WRITE --> LINT["Linting Analysis"]
    LINT --> RULES["analysis_options.yaml<br/>flutter_lints"]
    RULES --> CHECK{"Style Check<br/>Passes?"}
    CHECK -->|No| FIX["Fix Issues"]
    CHECK -->|Yes| REVIEW["Code Review"]
    FIX --> LINT
    REVIEW --> ARCH["Architecture Review"]
    ARCH --> GLOBAL["frontend_structure.mdc<br/>Global Standards"]
    GLOBAL --> DEPLOY["Deployment"]
    
    subgraph "Quality Gates"
        RULES
        GLOBAL
        REVIEW
    end
```

Sources: [AINoval/analysis_options.yaml:1-45](), [.cursor/rules/frontend_structure.mdc:1-21](), [.cursor/rules/web.mdc:1-6]()

## Backend Code Style (Spring Boot/Java)

### Architecture Standards

The backend follows a layered architecture with clear separation of concerns. The system is built on Java 23 and Spring Boot 3.2.0.

```mermaid
graph TD
    WEB["web/controller/"] --> SERVICE["service/"]
    SERVICE --> REPO["repository/"]
    REPO --> DOMAIN["domain/model/"]
    
    WEB --> DTO["web/dto/"]
    SERVICE --> AI["service/ai/"]
    AI --> PROVIDER["service/ai/provider/"]
    
    CONFIG["config/"] --> SERVICE
    SECURITY["security/"] --> WEB
    
    subgraph "Package Structure"
        BASE["com.ainovel.server"]
        BASE --> WEB
        BASE --> SERVICE
        BASE --> REPO
        BASE --> DOMAIN
    end
```

### Naming Conventions

| Component | Pattern | Example |
|-----------|---------|---------|
| Controllers | `*Controller` | `NovelController`, `AIChatController` |
| Services | `*Service` + `*ServiceImpl` | `NovelService`, `NovelServiceImpl` |
| Repositories | `*Repository` | `SceneRepository`, `NovelRepository` |
| DTOs | `*Dto` / `*Request` / `*Response` | `NovelUpdateDto`, `AuthRequest` |
| Domain Models | Simple nouns | `Novel`, `Scene`, `User` |
| AI Providers | `*ModelProvider` | `OpenAIModelProvider`, `GeminiModelProvider` |

## Frontend Code Style (Flutter/Dart)

### UI Design Principles

The frontend follows specific design guidelines for consistency, emphasizing a modern and minimalist aesthetic.

- **Color Palette**: Use a pure black and white combination for a modern, sleek look [.cursor/rules/web.mdc:6-6]().
- **Layout**: Set reasonable lengths and widths to ensure layouts are neither bloated nor crowded [.cursor/rules/web.mdc:6-6]().
- **Components**: Prioritize the use and creation of global common components to ensure UI consistency [.cursor/rules/web.mdc:6-6]().

```mermaid
graph LR
    THEME["Global Theme"] --> COLOR["Pure Black & White<br/>Color Scheme"]
    THEME --> STYLE["Global Styles"]
    THEME --> LAYOUT["Balanced Layout<br/>Non-bloated Design"]
    
    COMPONENTS["Global Components"] --> REUSABLE["lib/widgets/common/"]
    COMPONENTS --> SPECIFIC["Screen-specific<br/>widgets/"]
    
    STYLE --> COMMENTS["Documentation<br/>Comments Required"]
    LAYOUT --> MODERN["Modern Flutter<br/>Design Patterns"]
```

Sources: [.cursor/rules/web.mdc:6-6]()

### Dart Linting Rules

The project enforces comprehensive linting through `analysis_options.yaml` [AINoval/analysis_options.yaml:1-45]().

#### Performance Rules
- `avoid_slow_async_io`: Prevent blocking I/O operations [AINoval/analysis_options.yaml:9-9]().
- `cancel_subscriptions`: Ensure proper resource cleanup for StreamSubscriptions [AINoval/analysis_options.yaml:15-15]().
- `close_sinks`: Close `Sink` instances like `StreamController` to prevent memory leaks [AINoval/analysis_options.yaml:16-16]().
- `await_only_futures`: Only use `await` on expressions that return a `Future` [AINoval/analysis_options.yaml:13-13]().

#### Code Style Rules  
- `camel_case_types`: Use CamelCase for type names [AINoval/analysis_options.yaml:14-14]().
- `prefer_const_constructors`: Use `const` constructors for widgets to improve performance [AINoval/analysis_options.yaml:19-19]().
- `prefer_final_fields`: Use `final` for fields that do not change [AINoval/analysis_options.yaml:21-21]().
- `prefer_single_quotes`: Use single quotes for string literals unless the string contains a single quote [AINoval/analysis_options.yaml:26-26]().
- `unnecessary_new`: Omit the `new` keyword [AINoval/analysis_options.yaml:31-31]().

#### Quality Rules
- `avoid_print`: Use logging frameworks instead of `print()` in production code [AINoval/analysis_options.yaml:5-5]().
- `avoid_returning_null_for_future`: Do not return `null` where a `Future` is expected [AINoval/analysis_options.yaml:8-8]().
- `flutter_style_todos`: Follow the standard format for TODO comments [AINoval/analysis_options.yaml:18-18]().

### BLoC Pattern Implementation

State management is strictly handled via the BLoC (Business Logic Component) pattern located in `lib/blocs/` [.cursor/rules/frontend_structure.mdc:12-12]().

```mermaid
graph TB
    SCREEN["Screen Widget<br/>lib/screens/"] --> BLOC["BLoC<br/>lib/blocs/"]
    BLOC --> EVENT["Event Classes"]
    BLOC --> STATE["State Classes"]
    BLOC --> REPO["Repository<br/>lib/repositories/"]
    
    REPO --> SERVICE["Service<br/>lib/services/"]
    SERVICE --> API["API Calls"]
```

Sources: [.cursor/rules/frontend_structure.mdc:11-19]()

### File Organization

The `lib/` directory is organized by functional responsibility [.cursor/rules/frontend_structure.mdc:11-19]():

| Directory | Purpose | Key Content |
|-----------|---------|-------------|
| `blocs/` | State management | BLoC logic and state definitions |
| `config/` | App configuration | `app_config.dart` |
| `models/` | Data models | Data structures and JSON serialization |
| `repositories/` | Data abstraction | Interfaces for data fetching |
| `screens/` | UI Pages | Main screen widgets |
| `services/` | Logic layer | API clients and low-level logic |
| `utils/` | Helpers | Common utilities and formatters |

## Data Structure Standards

The project enforces a hierarchical novel structure for consistency between the frontend and backend.

```mermaid
graph TD
    NOVEL["Novel<br/>lib/models/novel.dart"] --> ACT["Act"]
    ACT --> CHAPTER["Chapter"] 
    CHAPTER --> SCENE["Scene"]
    
    SCENE --> CONTENT["Content<br/>EditorScreen"]
    SCENE --> VERSIONS["SceneVersion"]
```

Sources: [.cursor/rules/frontend_structure.mdc:15-17]()

## Documentation and Comments

- **Components**: All global components must include explanatory comments [.cursor/rules/web.mdc:6-6]().
- **Analysis Errors**: Specific errors are promoted to build-breaking errors in the analyzer:
    - `missing_required_param`: error [AINoval/analysis_options.yaml:38-38]()
    - `missing_return`: error [AINoval/analysis_options.yaml:39-39]()
    - `must_be_immutable`: error [AINoval/analysis_options.yaml:40-40]()

Sources: [AINoval/analysis_options.yaml:36-41](), [.cursor/rules/web.mdc:6-6]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/documentation_links.mdc
- .cursor/rules/project_overview.mdc

</details>



This document describes the comprehensive documentation system used throughout the MaliangAINovalWriter project. The documentation system provides centralized access to architectural guides, setup instructions, API documentation, and development workflows across both the Flutter frontend and Spring Boot backend components.

For information about development environment setup, see Development Environment Setup. For code quality guidelines that complement this documentation system, see Code Style and Quality Guidelines.

## Documentation Organization Structure

The MaliangAINovalWriter project employs a multi-layered documentation approach with centralized indexing and component-specific guides. The documentation is organized to support both high-level architectural understanding and detailed implementation guidance through a documentation-driven development approach.

### Central Documentation Index

The project maintains a central documentation registry through the `.cursor/rules/` directory, which contains indexed references to all major documentation components. This allows AI assistants and developers to quickly locate relevant context.

**Documentation Indexing and Entry Points**

```mermaid
graph TD
    subgraph "Central Index System [.cursor/rules/]"
        DOC_LINKS["documentation_links.mdc<br/>Central Index"]
        PROJ_OVERVIEW["project_overview.mdc<br/>Project Overview"]
    end
    
    subgraph "Architecture Documentation [Root]"
        ARCH_DOC["项目架构说明.md<br/>Architecture Guide"]
        VERSION_DOC["版本控制功能说明.md<br/>Version Control Guide"]
    end
    
    subgraph "Component Documentation"
        FE_README["AINoval/README.md<br/>Flutter Setup"]
        BE_README["AINovalServer/README.md<br/>Spring Boot Setup"]
        PERF_DOC["AINovalServer/PERFORMANCE_TESTING.md<br/>Performance Testing"]
    end
    
    subgraph "Specialized Directories"
        REQUIREMENTS["需求文档/<br/>Requirements"]
        PROTOTYPES["原型图/<br/>Designs"]
        TESTING["测试计划与文档/<br/>Testing Plans"]
        BE_DEV["后端开发文档/<br/>Backend Docs"]
        FE_ITER["前端产品敏捷迭代计划/<br/>Agile Plans"]
        POSTMAN["postman/<br/>API Collections"]
    end
    
    DOC_LINKS --> ARCH_DOC
    DOC_LINKS --> VERSION_DOC
    DOC_LINKS --> FE_README
    DOC_LINKS --> BE_README
    DOC_LINKS --> PERF_DOC
    
    PROJ_OVERVIEW --> FE_README
    PROJ_OVERVIEW --> BE_README
    PROJ_OVERVIEW --> ARCH_DOC
    
    DOC_LINKS --> REQUIREMENTS
    DOC_LINKS --> PROTOTYPES
    DOC_LINKS --> TESTING
    DOC_LINKS --> BE_DEV
    DOC_LINKS --> FE_ITER
    DOC_LINKS --> POSTMAN
```

Sources: [.cursor/rules/documentation_links.mdc:6-24](), [.cursor/rules/project_overview.mdc:6-16]()

## Documentation File Structure

The documentation system follows a hierarchical organization that mirrors the codebase structure while providing cross-references between related components.

| Documentation Category | File Path | Purpose |
|------------------------|-----------|---------|
| Central Index | `.cursor/rules/documentation_links.mdc` | Master index of all documentation files and directories |
| Project Overview | `.cursor/rules/project_overview.mdc` | High-level project structure and entry points |
| Architecture Guide | `项目架构说明.md` | Detailed system architecture and design principles |
| Version Control | `版本控制功能说明.md` | Git workflow, branching strategy, and versioning guide |
| Frontend Setup | `AINoval/README.md` | Flutter application configuration and build instructions |
| Backend Setup | `AINovalServer/README.md` | Spring Boot service configuration and environment setup |
| Performance Testing | `AINovalServer/PERFORMANCE_TESTING.md` | Backend performance benchmarks and testing methodology |

Sources: [.cursor/rules/documentation_links.mdc:10-14](), [.cursor/rules/project_overview.mdc:10-14]()

## Specialized Documentation Directories

The project maintains specialized documentation directories to manage different aspects of the development lifecycle, ensuring that non-code artifacts are version-controlled alongside the implementation.

**Documentation Lifecycle Mapping**

```mermaid
graph LR
    subgraph "Documentation Directories"
        DIR_REQ["需求文档/"]
        DIR_PROTO["原型图/"]
        DIR_TEST["测试计划与文档/"]
        DIR_BE_DEV["后端开发文档/"]
        DIR_FE_PLAN["前端产品敏捷迭代计划/"]
        DIR_POSTMAN["postman/"]
    end
    
    subgraph "Project Lifecycle Stage"
        STAGE_ANALYSIS["Requirement Analysis"]
        STAGE_DESIGN["UI/UX Design"]
        STAGE_API["API Design & Testing"]
        STAGE_IMPL["Implementation & Iteration"]
        STAGE_QA["Quality Assurance"]
    end
    
    DIR_REQ --> STAGE_ANALYSIS
    DIR_PROTO --> STAGE_DESIGN
    DIR_POSTMAN --> STAGE_API
    DIR_BE_DEV --> STAGE_IMPL
    DIR_FE_PLAN --> STAGE_IMPL
    DIR_TEST --> STAGE_QA
```

Sources: [.cursor/rules/documentation_links.mdc:16-24]()

## Documentation-Driven Development Workflow

The system is designed to support a documentation-driven workflow where architectural decisions and requirements are documented before or during implementation.

### Entry Points for Developers

1.  **High-Level Understanding**: Developers start with `.cursor/rules/project_overview.mdc` to identify the primary entry points: `AINoval/lib/main.dart` for the frontend and `AiNovelServerApplication.java` for the backend.
2.  **Architectural Context**: `项目架构说明.md` provides the structural context required for large-scale changes.
3.  **API Specifications**: The `postman/` directory contains collections that serve as the "source of truth" for API contracts between the Flutter client and Spring Boot server.
4.  **Agile Tracking**: `前端产品敏捷迭代计划/` (Frontend Agile Iteration Plans) tracks the progress of UI/UX features.

### Implementation Reference Flow

```mermaid
graph TD
    subgraph "Natural Language Space (Requirements)"
        REQ["需求文档/ (Requirements)"]
        PROTO["原型图/ (Prototypes)"]
    end

    subgraph "Contract Space (Interfaces)"
        POSTMAN_COLL["postman/ (API Collections)"]
        BE_DEV_DOC["后端开发文档/ (Backend Docs)"]
    end

    subgraph "Code Entity Space (Implementation)"
        FE_ENTRY["AINoval/lib/main.dart"]
        BE_ENTRY["AiNovelServerApplication.java"]
        ARCH_REF["项目架构说明.md"]
    end

    REQ --> POSTMAN_COLL
    PROTO --> FE_ENTRY
    POSTMAN_COLL --> BE_ENTRY
    BE_DEV_DOC --> BE_ENTRY
    ARCH_REF -.-> FE_ENTRY
    ARCH_REF -.-> BE_ENTRY
```

Sources: [.cursor/rules/documentation_links.mdc:10-23](), [.cursor/rules/project_overview.mdc:10-14]()

## Maintenance and Cursor Integration

The documentation system leverages Cursor `.mdc` files (Markdown Configuration) to provide persistent context to AI coding assistants.

*   **`documentation_links.mdc`**: Acts as a "map" for the AI to find documentation files that might not be immediately obvious in a large file tree.
*   **`project_overview.mdc`**: Ensures the AI understands the dual-app architecture (Flutter + Spring Boot) and where the critical entry points reside.
*   **Always-Apply Rules**: These files are configured to be accessible to the AI context to maintain consistency in code generation and explanation.

Sources: [.cursor/rules/documentation_links.mdc:1-5](), [.cursor/rules/project_overview.mdc:1-5]()

---

# Page: Deployment and Infrastructure

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/backend_structure.mdc
- .cursor/rules/project_overview.mdc
- .gitignore

</details>



This section outlines the deployment strategy and infrastructure requirements for the MaliangAINovalWriter platform. The system is designed for containerized deployment using Docker and Docker Compose, employing a unified architecture where the Spring Boot backend serves as both the API provider and the host for the Flutter web frontends.

## Unified Container Architecture

The platform utilizes a "Single-Container Frontend-Backend" model. In this architecture, the Flutter applications (both the main novel writer and the admin panel) are compiled to web assets and placed within the Spring Boot application's static resource directories.

### Data Flow and Static Asset Serving
When deployed, the Spring Boot application ([AiNovelServerApplication.java:8-11]()) serves the following roles:
1.  **API Gateway**: Handles all requests under `/api/v1/**` via REST controllers defined in `com.ainovel.server.web` [.cursor/rules/backend_structure.mdc:19-19]().
2.  **Static Web Host**: Serves the compiled Flutter `index.html` and associated JS/CSS assets for the user and admin interfaces [.cursor/rules/project_overview.mdc:8-14]().
3.  **Reverse Proxy Target**: Typically sits behind Nginx to handle SSL termination and request buffering.

### Deployment Component Diagram
The following diagram illustrates the relationship between the deployment entities and the code structure.

**System Deployment Entity Map**
```mermaid
graph TD
    subgraph "External_Network"
        "User_Browser"
        "Admin_Browser"
    end

    subgraph "Docker_Compose_Stack"
        subgraph "Nginx_Container"
            "Reverse_Proxy[Nginx]"
        end

        subgraph "App_Container[AINovalServer_Image]"
            direction TB
            "Spring_Boot_App[AiNovelServerApplication]"
            "Static_Resources[src/main/resources/static]"
            "Flutter_Main[AINoval/lib/main.dart]"
            "Flutter_Admin[admin_main.dart]"
            
            "Spring_Boot_App" --> "Static_Resources"
            "Static_Resources" -.-> "Flutter_Main"
            "Static_Resources" -.-> "Flutter_Admin"
        end

        subgraph "Database_Cluster"
            "MongoDB_Primary[Replica_Set_Member_0]"
            "MongoDB_Secondary[Replica_Set_Member_1]"
        end
        
        subgraph "Vector_Store"
            "ChromaDB[Vector_Database]"
        end
    end

    "User_Browser" --> "Reverse_Proxy"
    "Admin_Browser" --> "Reverse_Proxy"
    "Reverse_Proxy" --> "Spring_Boot_App"
    "Spring_Boot_App" --> "MongoDB_Primary"
    "Spring_Boot_App" --> "ChromaDB"
```
**Sources:** [.cursor/rules/project_overview.mdc:8-14](), [.cursor/rules/backend_structure.mdc:8-11](), [.cursor/rules/backend_structure.mdc:19-20]()

## Infrastructure Components

### MongoDB Replica Set
The backend requires a MongoDB instance for data persistence. For production environments, a Replica Set is recommended to support transactions, which are utilized by the service layer for consistent updates across novel structures and billing records.
*   **Configuration**: Defined in `application.yml` under `spring.data.mongodb` [.cursor/rules/backend_structure.mdc:10-10]().
*   **Persistence**: Data is mapped to host volumes in the `docker-compose.yml` to ensure durability across container restarts.

### Environment Configuration
The system uses Spring Profiles to manage environment-specific settings. Key configurations are stored in `src/main/resources/` [.cursor/rules/backend_structure.mdc:10-11]().

| Variable | Description | Source |
| :--- | :--- | :--- |
| `SPRING_PROFILES_ACTIVE` | Set to `prod` for production deployments. | [src/main/resources/application.yml]() |
| `MONGODB_URI` | Connection string for the MongoDB Replica Set. | [src/main/resources/application.yml]() |
| `JWT_SECRET` | Secret key for signing authentication tokens. | [src/main/java/com/ainovel/server/security/]() |
| `STORAGE_PATH` | Local filesystem path for storing uploaded assets. | [src/main/resources/application.yml]() |

## Production Deployment Workflow

### 1. Frontend Build
The Flutter apps must be compiled for the web before being packaged into the Spring Boot JAR.
*   **Main App**: `flutter build web --release -t lib/main.dart` [.cursor/rules/project_overview.mdc:10-10]()
*   **Admin Panel**: `flutter build web --release -t lib/admin_main.dart` [.cursor/rules/project_overview.mdc:13-14]()

### 2. Backend Packaging
The Spring Boot application is packaged using Maven, which bundles the static assets from the frontend build into the final executable JAR [.cursor/rules/backend_structure.mdc:9-9]().
*   Command: `./mvnw clean package -DskipTests`

### 3. Containerization
The `Dockerfile` (located in `AINovalServer/`) uses a multi-stage build or a standard OpenJDK base image to run the JAR.

**Application Logic Flow: Deployment to Runtime**
```mermaid
sequenceDiagram
    participant Dev as "Developer/CI"
    participant Build as "Maven/Docker Build"
    participant Container as "Spring Boot Container"
    participant DB as "MongoDB (Repository Layer)"

    Dev->>Build: mvn package (includes Flutter Web)
    Build->>Container: docker run ainovel-server
    Container->>Container: AiNovelServerApplication.main()
    Container->>Container: Load application-prod.yml
    Container->>DB: Initialize MongoRepository connections
    Note over Container, DB: System ready for REST/SSE requests
```
**Sources:** [.cursor/rules/backend_structure.mdc:8-19](), [.cursor/rules/project_overview.mdc:8-11]()

## Security and Nginx Recommendations

For production environments, the application should be deployed behind an Nginx reverse proxy to handle the following:

1.  **SSL/TLS Termination**: Handling HTTPS requests before forwarding them to the Spring Boot container.
2.  **SSE Buffering**: Disabling proxy buffering for `/api/v1/ai/stream` endpoints to ensure Server-Sent Events for AI responses are delivered in real-time.
3.  **Static Compression**: Enabling Gzip or Brotli for the Flutter web assets to reduce initial load times.
4.  **Security Headers**: Implementing `Content-Security-Policy` and `X-Content-Type-Options` at the proxy level.

**Sources:** [.cursor/rules/backend_structure.mdc:17-19](), [.cursor/rules/project_overview.mdc:8-14]()

---

# Page: Core Features

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/frontbackapiguide.mdc
- .cursor/rules/gloalrule.mdc

</details>



This document provides a comprehensive overview of the core features and capabilities of the MaliangAINovalWriter platform. It covers the primary user-facing functionality, underlying data models, AI integration features, and content management workflows.

For detailed information about system architecture and component interactions, see [System Architecture](#2). For user interface implementation details, see [User Interface Components](#4.3). For AI system technical details, see [AI Integration System](#2.3).

## Novel Structure and Content Organization

The platform organizes novel content using a hierarchical four-level structure: **Novel → Act → Chapter → Scene**. This structure is consistently implemented across both frontend and backend components.

### Hierarchical Data Model

```mermaid
erDiagram
    Novel ||--o{ Act : "contains (1:N)"
    Act ||--o{ Chapter : "contains (1:N)"  
    Chapter ||--o{ Scene : "contains (1:N)"
    Scene ||--|| Summary : "has (1:1)"
    
    Novel {
        string id
        string title
        string author
        string description
    }
    
    Act {
        string id
        string novelId
        string title
        int orderIndex
    }
    
    Chapter {
        string id
        string actId
        string title
        int orderIndex
    }
    
    Scene {
        string id
        string chapterId
        string title
        string content
        int orderIndex
    }
```

**Novel Structure Implementation**
The core domain models implement this hierarchy with strict referential integrity. The `rule` defined in the project configuration ensures that `Novel` and `Act` are 1:N, `Act` and `Chapter` are 1:N, `Chapter` and `Scene` are 1:N, and `Scene` has a 1:1 relationship with its summary.

Sources: [.cursor/rules/gloalrule.mdc:27-27](), [AINovalServer/src/main/java/com/ainovel/server/domain/model/Novel.java](), [AINovalServer/src/main/java/com/ainovel/server/domain/model/Scene.java](), [AINoval/lib/models/novel_structure.dart]()

For details on structural visualization, see [Novel Writing Workflow](#4.1).

## AI-Powered Writing Features

The platform integrates multiple AI providers through a unified service layer to provide intelligent writing assistance across all content creation workflows.

### AI Service Architecture

```mermaid
graph TB
    subgraph "AI Provider Layer"
        AIService["AIService"] --> AIModelProviderFactory["AIModelProviderFactory"]
        AIModelProviderFactory --> AIProviderRegistry["AIProviderRegistry"]
        
        AIProviderRegistry --> OpenAI["OpenAIModelProvider"]
        AIProviderRegistry --> Gemini["GeminiModelProvider"] 
        AIProviderRegistry --> LangChain["LangChain4j Providers"]
    end
    
    subgraph "Feature Services"
        AIChatService["AIChatServiceImpl"] --> AIService
        NextOutlineService["NextOutlineServiceImpl"] --> AIService
        IndexingService["IndexingServiceImpl"] --> RagService["RagServiceImpl"]
    end
    
    subgraph "API Controllers"
        AIChatController["AIChatController"] --> AIChatService
        NextOutlineController["NextOutlineController"] --> NextOutlineService
    end
```

### Core AI Features

| Feature | Backend Service | API Endpoints | Stream Support |
|---------|-----------------|---------------|----------------|
| AI Chat | `AIChatServiceImpl` | `/ai-chat/messages/stream` | ✓ SSE (`chat-message`) |
| Story Outline | `NextOutlineServiceImpl` | `/next-outlines/generate-stream` | ✓ SSE (`outline-chunk`) |
| Memory Mode | `AIChatServiceImpl` | `/ai-chat/messages/stream-with-memory` | ✓ SSE (`chat-message-memory`) |
| Universal AI | `AIService` | `/ai/universal/stream` | ✓ SSE (`message`) |

Sources: [.cursor/rules/frontbackapiguide.mdc:54-60](), [.cursor/rules/frontbackapiguide.mdc:99-119](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/AIChatServiceImpl.java](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/NextOutlineServiceImpl.java]()

For details on plot deduction and memory modes, see [AI-Powered Features](#4.2).

## Knowledge Base and Codex (RAG)

The platform implements a Retrieval-Augmented Generation (RAG) system to maintain world-building consistency. This allows the AI to "remember" character details, locations, and lore stored in the knowledge base.

**Key Components:**
*   **Indexing**: The `IndexingServiceImpl` processes novel content into chunks.
*   **Vector Storage**: Uses `ChromaVectorStore` for semantic search.
*   **Retrieval**: `RagServiceImpl` fetches relevant `KnowledgeChunk` data to inject into AI prompts.

Sources: [AINovalServer/src/main/java/com/ainovel/server/service/rag/RagServiceImpl.java](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/IndexingServiceImpl.java]()

For details on the RAG pipeline and Codex UI, see [Knowledge Base and Codex](#4.4).

## Content Management and Version Control

The platform provides comprehensive content management with version control and editing history.

*   **Editor State**: Managed via `EditorBloc` and `EditorStateManager` in the Flutter frontend.
*   **Version Control**: Each scene modification can be tracked via `SceneVersion` entities, allowing users to compare or rollback content.
*   **Batch Operations**: Supports efficient updates via `/novels/upsert-chapter-scenes-batch`.

Sources: [.cursor/rules/frontbackapiguide.mdc:127-128](), [AINoval/lib/blocs/editor/editor_bloc.dart](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/SceneServiceImpl.java]()

For details on the editor and versioning, see [Novel Writing Workflow](#4.1).

## Import and Export Workflows

The platform supports importing existing novels through a multi-step process with real-time progress tracking via Server-Sent Events (SSE).

**Three-Step Import Process:**
1.  **Upload Preview**: `/upload-preview` returns a `previewSessionId`.
2.  **Preview**: `/preview` returns the parsed chapter structure.
3.  **Confirm**: `/confirm` starts the background job, returning a `jobId` for status tracking.

Sources: [.cursor/rules/frontbackapiguide.mdc:89-93](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/ImportServiceImpl.java]()

## Billing and Credits

To manage AI costs, the platform includes a credit-based billing system.
*   **Credit Management**: `CreditService` tracks user balances.
*   **Cost Estimation**: `/ai/universal/estimate-cost` allows users to see the price before generating content.
*   **Payments**: Integration with Alipay via `PaymentService`.

Sources: [.cursor/rules/frontbackapiguide.mdc:117-117](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/CreditServiceImpl.java]()

For details on subscriptions and usage quotas, see [Billing, Credits, and Subscriptions](#4.5).

## Admin Panel

A dedicated administrative interface (`admin_main.dart`) is provided for system management.
*   **User Management**: Overseeing user accounts and content.
*   **Model Pricing**: Managing the costs associated with different LLM providers.
*   **Observability**: Monitoring AI service usage and system health.

Sources: [AINoval/lib/admin_main.dart](), [AINovalServer/src/main/java/com/ainovel/server/web/controller/AdminController.java]()

For details on administrative capabilities, see [Admin Panel](#4.6).

---

# Page: Novel Writing Workflow

# Novel Writing Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/frontend_structure.mdc
- .cursor/rules/gloalrule.mdc

</details>



This document describes the hierarchical novel writing workflow system in MaliangAINovalWriter, covering the core data structure, content creation processes, AI-assisted features, and technical implementation. The workflow is built around a four-level hierarchy: Novel → Act → Chapter → Scene, with comprehensive AI integration for content generation and editing assistance.

For information about AI model configuration and provider management, see [AI Integration System](#2.3). For details about user interface components and screens, see [User Interface Components](#4.3).

## Novel Hierarchy Structure

The platform organizes content using a strict four-level hierarchical structure that forms the foundation of all writing operations.

```mermaid
graph TD
    Novel["Novel<br/>Novel.java"] --> Act1["Act 1<br/>NovelStructure (Act)"]
    Novel --> Act2["Act 2<br/>NovelStructure (Act)"] 
    Novel --> ActN["Act N<br/>NovelStructure (Act)"]
    
    Act1 --> Chapter1["Chapter 1<br/>NovelStructure (Chapter)"]
    Act1 --> Chapter2["Chapter 2<br/>NovelStructure (Chapter)"]
    Act2 --> Chapter3["Chapter 3<br/>NovelStructure (Chapter)"]
    
    Chapter1 --> Scene1["Scene 1<br/>Scene.java"]
    Chapter1 --> Scene2["Scene 2<br/>Scene.java"]
    Chapter2 --> Scene3["Scene 3<br/>Scene.java"]
    
    Scene1 --> Summary1["Summary 1<br/>SceneSummary.java"]
    Scene2 --> Summary2["Summary 2<br/>SceneSummary.java"]
    Scene3 --> Summary3["Summary 3<br/>SceneSummary.java"]
```

**Core Entity Relationships**

| Level | Backend Model | Frontend Model | Relationship |
|-------|---------------|----------------|--------------|
| Novel | `Novel.java` | `novel_structure.dart` | Root container; contains list of Acts |
| Act | Domain model | `novel_structure.dart` | 1:many with Novel; contains list of Chapters |
| Chapter | Domain model | `novel_structure.dart` | 1:many with Act; contains list of Scenes |
| Scene | `Scene.java` | `novel_structure.dart` | 1:many with Chapter; contains content |
| Summary | `SceneSummary.java` | `novel_summary.dart` | 1:1 with Scene; used for RAG and context |

Sources: [.cursor/rules/gloalrule.mdc:27-27](), [AINovalServer/src/main/java/com/ainovel/server/domain/model/Novel.java:1-50](), [AINovalServer/src/main/java/com/ainovel/server/domain/model/Scene.java:1-40](), [AINoval/lib/models/novel_structure.dart:1-100]()

## Scene Editor Implementation

The core writing experience is managed by the Scene Editor, which utilizes a complex state management system to handle content, versions, and AI interactions.

```mermaid
graph LR
    subgraph "Editor State Management"
        EditorScreen["EditorScreen.dart<br/>Main UI"]
        EditorBloc["EditorBloc.dart<br/>Event Handler"]
        EditorStateManager["EditorStateManager.dart<br/>Content Sync"]
        EditorVersionBloc["EditorVersionBloc.dart<br/>History"]
    end

    EditorScreen -- "Events" --> EditorBloc
    EditorBloc -- "State Updates" --> EditorScreen
    EditorBloc -- "Sync Content" --> EditorStateManager
    EditorScreen -- "Manage Versions" --> EditorVersionBloc
```

**Key Editor Components**
- **EditorScreen**: The main entry point for scene editing, integrating the text editor, context panels, and AI chat.
- **EditorBloc**: Manages the lifecycle of a scene, including loading content via `LoadScene` and saving updates via `UpdateSceneContent`.
- **EditorStateManager**: A specialized utility to manage the text editing state and ensure synchronization between the local controller and backend.
- **EditorVersionBloc**: Specifically handles the retrieval and restoration of scene history (SceneVersions).

Sources: [AINoval/lib/screens/editor/editor_screen.dart:1-150](), [AINoval/lib/blocs/editor/editor_bloc.dart:1-120](), [AINoval/lib/blocs/editor_version_bloc.dart:1-80]()

## Content Creation and Management Workflow

The content creation process follows a structured workflow that supports both manual writing and AI-assisted generation.

```mermaid
flowchart TD
    CreateNovel["POST /novels/create<br/>NovelController.createNovel()"] --> NovelStructure["Novel Structure Setup<br/>Acts → Chapters → Scenes"]
    
    NovelStructure --> ManualEdit["Manual Scene Editing<br/>SceneController.updateScene()"]
    NovelStructure --> AIGenerate["AI Content Generation<br/>AIGenerationController"]
    
    ManualEdit --> SceneUpdate["Scene Content Update<br/>SceneService.updateSceneContent()"]
    AIGenerate --> StreamGeneration["SSE Content Streaming<br/>event: 'message'"]
    
    SceneUpdate --> VersionControl["Scene Version Management<br/>SceneService.createRevision()"]
    StreamGeneration --> SceneUpdate
    
    VersionControl --> SummaryGen["Auto Summary Generation<br/>SummarizeSceneRequest"]
    SummaryGen --> RAGIndexing["Content Indexing<br/>IndexingService.indexContent()"]
    RAGIndexing --> KnowledgeBase["Vector Store Update<br/>ChromaVectorStore"]
```

**Key Backend Controllers and Services**

- **Novel Management**: `NovelController` handles CRUD operations via `/novels/create`, `/novels/update` endpoints.
- **Scene Operations**: `SceneController` manages scene content through `/scenes/update`, `/scenes/delete-fine` endpoints.
- **AI Generation**: `AIGenerationController` provides `/ai-generation/generate-scene` for content creation.
- **Version Control**: `SceneService` implements revision tracking with `createRevision()` and `getSceneVersions()`.

Sources: [AINovalServer/src/main/java/com/ainovel/server/web/controller/NovelController.java:1-60](), [AINovalServer/src/main/java/com/ainovel/server/web/controller/SceneController.java:1-80](), [AINovalServer/src/main/java/com/ainovel/server/web/controller/AIGenerationController.java:1-50](), [AINovalServer/src/main/java/com/ainovel/server/service/SceneService.java:1-100]()

## Plan View: Structural Visualization

The "Plan View" provides a high-level structural visualization of the novel, allowing authors to see the progression of Acts and Chapters.

- **Visualization**: Renders the hierarchical tree from `NovelStructure`.
- **Navigation**: Allows quick jumping to specific scenes within the `EditorScreen`.
- **Implementation**: Managed by the Plan View UI components which fetch the full novel tree via `NovelService.getNovelStructure()`.

Sources: [AINoval/lib/screens/plan/plan_view_screen.dart:1-100](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/NovelServiceImpl.java:45-70]()

## Version Control and Revision Management

Scene-level version control enables collaborative editing and content iteration tracking via `SceneVersion` entities.

**Revision System Architecture**

```mermaid
graph TB
    subgraph "Frontend Version Control"
        VersionBloc["EditorVersionBloc.dart<br/>State: SceneVersionState"]
        VersionDialog["SceneHistoryDialog.dart<br/>History UI"]
        CompareView["SceneComparisonView<br/>SceneVersionCompareDto"]
    end
    
    subgraph "Backend Revision Services"  
        SceneService["SceneServiceImpl<br/>Version Logic"]
        RevisionRepo["SceneVersionRepository<br/>MongoDB Store"]
        VersionDiff["SceneVersionDiff<br/>Diff Utility"]
    end
    
    VersionBloc --> SceneService
    VersionDialog --> SceneService
    
    SceneService --> RevisionRepo
```

**Version Management API Endpoints**

| Operation | Endpoint | Request DTO | Response Type |
|-----------|----------|-------------|---------------|
| Create Revision | `POST /scenes/create-revision` | `RevisionRequest` | Revision ID |
| List Versions | `GET /scenes/{id}/versions` | Scene ID | List of `SceneVersion` |
| Compare Versions | `POST /scenes/compare-versions` | `SceneVersionCompareDto` | `SceneVersionDiff` |
| Restore Version | `POST /scenes/restore-revision` | `SceneRestoreDto` | Updated scene |

Sources: [AINoval/lib/blocs/editor_version_bloc.dart:1-80](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/SceneServiceImpl.java:120-180](), [AINovalServer/src/main/java/com/ainovel/server/domain/model/SceneVersion.java:1-30]()

## Novel Import and Processing Workflow

The system supports a multi-step import process that converts external novel files into the hierarchical structure.

```mermaid
sequenceDiagram
    participant UI as "ImportNovelDialog"
    participant API as "NovelController"
    participant Parser as "TxtNovelParser" 
    participant Service as "ImportServiceImpl"
    
    UI->>API: POST /novels/upload-preview
    API->>Parser: parseNovelStructure()
    Parser->>API: Return previewSessionId
    API->>UI: Preview session created
    
    UI->>API: POST /novels/preview
    API->>Service: generatePreview()
    Service->>API: ParsedNovelData
    API->>UI: Chapter structure preview
    
    UI->>API: POST /novels/import/confirm
    API->>Service: processImport()
    Service->>UI: Progress updates (SSE)
```

Sources: [AINoval/lib/screens/novel_list/widgets/import_novel_dialog.dart:1-120](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/TxtNovelParser.java:1-150](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/ImportServiceImpl.java:1-200]()

---

# Page: AI-Powered Features

# AI-Powered Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/frontbackapiguide.mdc
- .cursor/rules/gloalrule.mdc

</details>



This document covers the AI-powered writing assistance features in the MaliangAINovalWriter platform. These features provide intelligent content generation, story planning, and interactive writing assistance through multiple AI model providers and advanced techniques like Retrieval Augmented Generation (RAG).

For information about the novel writing workflow and content structure, see [Novel Writing Workflow](#4.1). For details on the user interface components that present these features, see [User Interface Components](#4.3).

## AI Service Architecture

The platform uses a sophisticated multi-provider AI architecture that supports various AI models through both direct API integration and LangChain4j framework integration.

### AI Provider System Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        ChatBLoC["ChatBloc"]
        NextOutlineBLoC["NextOutlineBloc"]
        EditorBLoC["EditorBloc"]
        AIConfigBLoC["AIConfigBloc"]
    end

    subgraph "Repository Layer"
        ChatRepo["ChatRepositoryImpl"]
        NextOutlineRepo["NextOutlineRepositoryImpl"]
        EditorRepo["EditorRepositoryImpl"]
        AIConfigRepo["UserAIModelConfigRepositoryImpl"]
    end

    subgraph "API Communication"
        ApiClient["ApiClient"]
        SseClient["SseClient"]
    end

    subgraph "Backend Controllers"
        AIChatController["AIChatController"]
        NextOutlineController["NextOutlineController"]
        NovelAIController["NovelAIController"]
        AIGenerationController["AIGenerationController"]
    end

    subgraph "Service Layer"
        AIChatService["AIChatServiceImpl"]
        NextOutlineService["NextOutlineServiceImpl"]
        NovelAIService["NovelAIServiceImpl"]
        AIService["AIServiceImpl"]
    end

    subgraph "AI Provider Factory"
        AIFactory["AIModelProviderFactory"]
        AIRegistry["AIProviderRegistry"]
    end

    subgraph "Direct API Providers"
        OpenAIProvider["OpenAIModelProvider"]
        GeminiProvider["GeminiModelProvider"]
        AnthropicProvider["AnthropicModelProvider"]
        GrokProvider["GrokModelProvider"]
        SiliconProvider["SiliconFlowModelProvider"]
    end

    subgraph "LangChain4j Providers"
        LC4J_OpenAI["OpenAILangChain4jModelProvider"]
        LC4J_Gemini["GeminiLangChain4jModelProvider"]
        LC4J_Anthropic["AnthropicLangChain4jModelProvider"]
        LC4J_OpenRouter["OpenRouterLangChain4jModelProvider"]
        LC4J_TogetherAI["TogetherAILangChain4jModelProvider"]
    end

    ChatBLoC --> ChatRepo
    NextOutlineBLoC --> NextOutlineRepo
    EditorBLoC --> EditorRepo
    AIConfigBLoC --> AIConfigRepo

    ChatRepo --> ApiClient
    ChatRepo --> SseClient
    NextOutlineRepo --> SseClient
    EditorRepo --> ApiClient

    ApiClient --> AIChatController
    SseClient --> AIChatController
    SseClient --> NextOutlineController
    ApiClient --> NovelAIController

    AIChatController --> AIChatService
    NextOutlineController --> NextOutlineService
    NovelAIController --> NovelAIService
    AIGenerationController --> AIService

    AIChatService --> AIFactory
    NextOutlineService --> AIFactory
    NovelAIService --> AIFactory
    AIService --> AIFactory

    AIFactory --> AIRegistry
    AIRegistry --> OpenAIProvider
    AIRegistry --> GeminiProvider
    AIRegistry --> AnthropicProvider
    AIRegistry --> GrokProvider
    AIRegistry --> SiliconProvider

    OpenAIProvider -.-> LC4J_OpenAI
    GeminiProvider -.-> LC4J_Gemini
    AnthropicProvider -.-> LC4J_Anthropic
    AIRegistry --> LC4J_OpenRouter
    AIRegistry --> LC4J_TogetherAI
```

Sources: [.cursor/rules/frontbackapiguide.mdc:317-350](), [AINovalServer/src/main/java/com/ainovel/server/service/ai/factory/AIModelProviderFactory.java](), [AINovalServer/src/main/java/com/ainovel/server/service/ai/registry/AIProviderRegistry.java]()

### AI Model Provider Factory Pattern

The system uses a factory pattern to dynamically select and instantiate AI model providers based on configuration and capability detection.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `AIModelProviderFactory` | Creates appropriate AI provider instances | `createProvider()`, `getSupportedProviders()` |
| `AIProviderRegistry` | Manages provider registration and discovery | `register()`, `getProvider()`, `listProviders()` |
| `ProviderCapabilityService` | Detects and validates provider capabilities | `detectCapabilities()`, `validateProvider()` |

Sources: [AINovalServer/src/main/java/com/ainovel/server/service/ai/factory/AIModelProviderFactory.java](), [AINovalServer/src/main/java/com/ainovel/server/service/ai/registry/AIProviderRegistry.java](), [AINovalServer/src/main/java/com/ainovel/server/service/ai/capability/ProviderCapabilityService.java]()

## AI Chat System

The AI Chat system provides conversational AI assistance for creative writing, allowing users to discuss plot development, character creation, and writing techniques with AI assistants.

### Chat Architecture and Flow

```mermaid
graph TD
    subgraph "Frontend Chat Interface"
        ChatScreen["ChatScreen"]
        ChatSidebar["ChatSidebar"]
        ChatInput["ChatInput"]
        MessageBubble["ChatMessageBubble"]
    end

    subgraph "Chat State Management"
        ChatBLoC["ChatBloc"]
        ChatEvent["ChatEvent"]
        ChatState["ChatState"]
    end

    subgraph "Chat Repository Layer"
        ChatRepoImpl["ChatRepositoryImpl"]
        SseClient["SseClient"]
    end

    subgraph "Backend Chat Services"
        AIChatController["AIChatController"]
        AIChatServiceImpl["AIChatServiceImpl"]
    end

    subgraph "Chat Data Models"
        AIChatSession["AIChatSession"]
        AIChatMessage["AIChatMessage"]
        SessionCreateDto["SessionCreateDto"]
        SessionMessageDto["SessionMessageDto"]
    end

    subgraph "SSE Event Flow"
        ChatMessageEvent["event: chat-message"]
        ChatErrorEvent["event: chat-error"]
        CompleteEvent["event: complete"]
    end

    ChatScreen --> ChatBLoC
    ChatSidebar --> ChatBLoC
    ChatInput --> ChatBLoC
    ChatBLoC --> ChatEvent
    ChatBLoC --> ChatState
    ChatBLoC --> ChatRepoImpl

    ChatRepoImpl --> SseClient
    SseClient --> AIChatController
    AIChatController --> AIChatServiceImpl

    AIChatServiceImpl --> AIChatSession
    AIChatServiceImpl --> AIChatMessage
    
    AIChatController --> ChatMessageEvent
    AIChatController --> ChatErrorEvent
    AIChatController --> CompleteEvent

    ChatMessageEvent --> MessageBubble
    ChatErrorEvent --> MessageBubble
```

Sources: [AINoval/lib/screens/chat/chat_screen.dart](), [AINoval/lib/blocs/chat/chat_bloc.dart](), [AINoval/lib/services/api_service/repositories/impl/chat_repository_impl.dart](), [AINovalServer/src/main/java/com/ainovel/server/web/controller/AIChatController.java]()

### Chat API Endpoints

The chat system uses Server-Sent Events (SSE) for real-time streaming responses:

| Endpoint | Method | Purpose | SSE Events |
|----------|--------|---------|------------|
| `/ai-chat/sessions/create` | POST | Create new chat session | N/A |
| `/ai-chat/messages/stream` | POST | Send message and receive streaming response | `chat-message`, `chat-error` |
| `/ai-chat/messages/stream-with-memory` | POST | Memory-enhanced chat with RAG | `chat-message-memory`, `chat-error-memory` |

### Chat Session Management

Chat sessions are isolated by `novelId` to maintain context separation across different writing projects:

```mermaid
graph LR
    User["User"]
    Novel1["Novel 1"]
    Novel2["Novel 2"]
    
    Session1A["Chat Session 1A"]
    Session1B["Chat Session 1B"]
    Session2A["Chat Session 2A"]
    
    User --> Novel1
    User --> Novel2
    Novel1 --> Session1A
    Novel1 --> Session1B
    Novel2 --> Session2A
```

Sources: [.cursor/rules/frontbackapiguide.mdc:24-25](), [AINovalServer/src/main/java/com/ainovel/server/domain/model/AIChatSession.java](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/AIChatServiceImpl.java]()

## Next Outline Generation

The Next Outline feature provides AI-powered story progression suggestions, helping writers plan future plot developments based on existing story content.

### Next Outline System Flow

```mermaid
graph TB
    subgraph "Frontend Outline Interface"
        NextOutlineScreen["NextOutlineScreen"]
        NextOutlineView["NextOutlineView"]
        ResultsGrid["ResultsGrid"]
        ResultCard["ResultCard"]
    end

    subgraph "Outline State Management"
        NextOutlineBLoC["NextOutlineBloc"]
        GenerateOutlineEvent["GenerateNextOutlineEvent"]
        OutlineState["NextOutlineState"]
    end

    subgraph "Outline Repository"
        NextOutlineRepo["NextOutlineRepositoryImpl"]
        OutlineChunkStream["streamEvents<OutlineGenerationChunk>"]
    end

    subgraph "Backend Outline Services"
        NextOutlineController["NextOutlineController"]
        NextOutlineServiceImpl["NextOutlineServiceImpl"]
    end

    subgraph "Outline Generation"
        GenerateNextOutlinesDTO["GenerateNextOutlinesDTO"]
        NextOutlineDTO["NextOutlineDTO"]
        OutlineGenerationChunk["OutlineGenerationChunk"]
    end

    subgraph "SSE Outline Events"
        OutlineChunkEvent["event: outline-chunk"]
        OutlineCompleteEvent["event: complete"]
    end

    NextOutlineScreen --> NextOutlineBLoC
    NextOutlineView --> NextOutlineBLoC
    NextOutlineBLoC --> GenerateOutlineEvent
    NextOutlineBLoC --> OutlineState
    NextOutlineBLoC --> NextOutlineRepo

    NextOutlineRepo --> OutlineChunkStream
    OutlineChunkStream --> NextOutlineController
    NextOutlineController --> NextOutlineServiceImpl

    NextOutlineServiceImpl --> GenerateNextOutlinesDTO
    NextOutlineServiceImpl --> NextOutlineDTO
    NextOutlineController --> OutlineGenerationChunk

    OutlineGenerationChunk --> OutlineChunkEvent
    NextOutlineController --> OutlineCompleteEvent
    OutlineChunkEvent --> ResultsGrid
    OutlineCompleteEvent --> ResultCard
```

Sources: [AINoval/lib/screens/next_outline/next_outline_screen.dart](), [AINoval/lib/blocs/next_outline/next_outline_bloc.dart](), [AINoval/lib/services/api_service/repositories/impl/next_outline_repository_impl.dart](), [AINovalServer/src/main/java/com/ainovel/server/web/controller/NextOutlineController.java]()

### Outline Generation API

The outline generation uses streaming responses to provide incremental results:

| Endpoint | Purpose | Request Body | Response Events |
|----------|---------|--------------|-----------------|
| `/novels/{novelId}/next-outlines/generate-stream` | Generate story outlines | `GenerateNextOutlinesDTO` | `outline-chunk`, `complete` |
| `/novels/{novelId}/next-outlines/regenerate-option` | Regenerate specific outline option | `NextOutlineDTO` | `outline-chunk`, `complete` |

Sources: [.cursor/rules/frontbackapiguide.mdc:109-112](), [AINovalServer/src/main/java/com/ainovel/server/web/dto/GenerateNextOutlinesDTO.java](), [AINovalServer/src/main/java/com/ainovel/server/web/dto/NextOutlineDTO.java]()

## Memory Mode and RAG Integration

Memory Mode enhances AI chat by incorporating Retrieval Augmented Generation (RAG) to provide context-aware responses based on the novel's content and knowledge base.

### RAG System Architecture

```mermaid
graph TB
    subgraph "Memory-Enhanced Chat"
        ChatWithMemory["chat-with-memory endpoints"]
        MemoryConfig["ChatMemoryConfigDto"]
    end

    subgraph "RAG Services"
        RagService["RagServiceImpl"]
        EmbeddingService["EmbeddingServiceImpl"]
        IndexingService["IndexingServiceImpl"]
    end

    subgraph "Vector Store"
        ChromaVectorStore["ChromaVectorStore"]
        VectorStoreConfig["VectorStoreConfig"]
    end

    subgraph "Embedding Models"
        LangChain4jEmbedding["LangChain4jEmbeddingModel"]
        ChromaEmbeddingProvider["ChromaEmbeddingStoreProvider"]
    end

    subgraph "Knowledge Management"
        KnowledgeService["KnowledgeServiceImpl"]
        KnowledgeChunk["KnowledgeChunk"]
        NovelRagAssistant["NovelRagAssistantImpl"]
    end

    subgraph "Content Sources"
        NovelContent["Novel Scenes"]
        UserPrompts["User Prompts"]
        SceneSummaries["Scene Summaries"]
    end

    ChatWithMemory --> MemoryConfig
    ChatWithMemory --> RagService
    
    RagService --> EmbeddingService
    RagService --> IndexingService
    RagService --> KnowledgeService

    EmbeddingService --> LangChain4jEmbedding
    IndexingService --> ChromaVectorStore
    ChromaVectorStore --> VectorStoreConfig

    LangChain4jEmbedding --> ChromaEmbeddingProvider
    KnowledgeService --> KnowledgeChunk
    KnowledgeService --> NovelRagAssistant

    NovelContent --> KnowledgeChunk
    UserPrompts --> KnowledgeChunk
    SceneSummaries --> KnowledgeChunk
```

Sources: [AINovalServer/src/main/java/com/ainovel/server/service/rag/RagServiceImpl.java](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/EmbeddingServiceImpl.java](), [AINovalServer/src/main/java/com/ainovel/server/service/vectorstore/ChromaVectorStore.java](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/KnowledgeServiceImpl.java]()

### RAG Query Process

The RAG system processes queries through semantic search and context retrieval:

| Component | Purpose | Key Operations |
|-----------|---------|----------------|
| `RagService` | Orchestrates RAG queries | `query()`, `addDocument()`, `searchSimilar()` |
| `EmbeddingService` | Generates text embeddings | `embed()`, `embedAll()` |
| `VectorStore` | Stores and searches vectors | `add()`, `search()`, `similaritySearch()` |
| `KnowledgeService` | Manages knowledge chunks | `indexContent()`, `retrieveContext()` |

Sources: [AINovalServer/src/main/java/com/ainovel/server/service/rag/RagService.java](), [AINovalServer/src/main/java/com/ainovel/server/service/EmbeddingService.java](), [AINovalServer/src/main/java/com/ainovel/server/service/vectorstore/VectorStore.java]()

## Universal AI Features

Universal AI provides general-purpose AI functionality for content optimization, suggestions, and various writing tasks beyond chat and outline generation.

### Universal AI Endpoints

| Endpoint | Method | Purpose | Response Type |
|----------|--------|---------|---------------|
| `/ai/universal/request` | POST | Non-streaming AI request | JSON response |
| `/ai/universal/stream` | POST | Streaming AI request | SSE with `message`, `complete` events |
| `/ai/universal/estimate-cost` | POST | Estimate API usage cost | Cost estimation JSON |
| `/ai/universal/preview` | POST | Preview prompt before execution | Prompt preview JSON |

### Universal AI Configuration

Universal AI requests support flexible configuration through the request payload:

```mermaid
graph LR
    subgraph "Universal AI Request"
        UniversalAIRequest["UniversalAIRequest"]
        PromptTemplate["Prompt Template"]
        AIModelConfig["AI Model Config"]
        RequestParams["Request Parameters"]
    end

    subgraph "AI Provider Selection"
        ProviderFactory["AIModelProviderFactory"]
        SelectedProvider["Selected Provider"]
    end

    subgraph "Response Processing"
        StreamingResponse["Streaming Response"]
        NonStreamingResponse["Direct Response"]
    end

    UniversalAIRequest --> PromptTemplate
    UniversalAIRequest --> AIModelConfig
    UniversalAIRequest --> RequestParams

    AIModelConfig --> ProviderFactory
    ProviderFactory --> SelectedProvider

    SelectedProvider --> StreamingResponse
    SelectedProvider --> NonStreamingResponse
```

Sources: [.cursor/rules/frontbackapiguide.mdc:114-118](), [AINovalServer/src/main/java/com/ainovel/server/web/controller/AIGenerationController.java](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/AIServiceImpl.java]()

## Content Generation Pipeline

The platform provides AI-powered content generation for scenes, summaries, and other novel elements through a sophisticated generation pipeline.

### Scene Generation Workflow

```mermaid
graph TD
    subgraph "Frontend Generation Interface"
        AIGenerationPanel["AIGenerationPanel"]
        AISceneGenerationSidePanel["AISceneGenerationSidePanel"]
        AISummaryPanel["AISummaryPanel"]
        GenerateSceneDialog["GenerateSceneDialog"]
    end

    subgraph "Content Generation Services"
        NovelAIController["NovelAIController"]
        NovelAIServiceImpl["NovelAIServiceImpl"]
        AIGenerationController["AIGenerationController"]
    end

    subgraph "Generation Requests"
        GenerateSceneFromSummaryRequest["GenerateSceneFromSummaryRequest"]
        SummarizeSceneRequest["SummarizeSceneRequest"]
        OptimizePromptRequest["OptimizePromptRequest"]
    end

    subgraph "Generation Responses"
        GenerateSceneFromSummaryResponse["GenerateSceneFromSummaryResponse"]
        SummarizeSceneResponse["SummarizeSceneResponse"]
        OptimizationResultDto["OptimizationResultDto"]
    end

    subgraph "Prompt Management"
        PromptTemplateService["PromptTemplateServiceImpl"]
        UserPromptService["UserPromptServiceImpl"]
        PromptTemplate["PromptTemplate"]
    end

    AIGenerationPanel --> GenerateSceneFromSummaryRequest
    AISceneGenerationSidePanel --> GenerateSceneFromSummaryRequest
    AISummaryPanel --> SummarizeSceneRequest
    GenerateSceneDialog --> OptimizePromptRequest

    GenerateSceneFromSummaryRequest --> NovelAIController
    SummarizeSceneRequest --> NovelAIController
    OptimizePromptRequest --> AIGenerationController

    NovelAIController --> NovelAIServiceImpl
    AIGenerationController --> NovelAIServiceImpl
    
    NovelAIServiceImpl --> PromptTemplateService
    NovelAIServiceImpl --> UserPromptService
    PromptTemplateService --> PromptTemplate

    NovelAIServiceImpl --> GenerateSceneFromSummaryResponse
    NovelAIServiceImpl --> SummarizeSceneResponse
    NovelAIServiceImpl --> OptimizationResultDto
```

Sources: [AINoval/lib/screens/editor/widgets/ai_generation_panel.dart](), [AINoval/lib/screens/editor/widgets/ai_scene_generation_side_panel.dart](), [AINovalServer/src/main/java/com/ainovel/server/web/controller/NovelAIController.java](), [AINovalServer/src/main/java/com/ainovel/server/service/impl/NovelAIServiceImpl.java]()

### Generation API Endpoints

| Endpoint | Purpose | Request DTO | Response DTO |
|----------|---------|-------------|--------------|
| `/novels/scenes/generate-from-summary` | Generate scene content from summary | `GenerateSceneFromSummaryRequest` | `GenerateSceneFromSummaryResponse` |
| `/novels/scenes/summarize` | Generate scene summary | `SummarizeSceneRequest` | `SummarizeSceneResponse` |
| `/ai/prompts/optimize` | Optimize prompt templates | `OptimizePromptRequest` | `OptimizationResultDto` |
| `/ai/suggestions` | Generate writing suggestions | `SuggestionRequest` | Various suggestion types |

Sources: [AINovalServer/src/main/java/com/ainovel/server/web/dto/GenerateSceneFromSummaryRequest.java](), [AINovalServer/src/main/java/com/ainovel/server/web/dto/SummarizeSceneRequest.java](), [AINovalServer/src/main/java/com/ainovel/server/web/dto/OptimizePromptRequest.java]()

## Frontend Integration

The frontend integrates AI features through BLoC state management and repository patterns, providing reactive UI updates and seamless user experience.

### BLoC State Management for AI Features

| BLoC | Purpose | Key Events | Key States |
|------|---------|------------|------------|
| `ChatBloc` | AI chat functionality | `SendMessage`, `CreateSession` | `ChatLoading`, `ChatLoaded`, `StreamingMessage` |
| `NextOutlineBloc` | Story outline generation | `GenerateOutline`, `RegenerateOption` | `OutlineGenerating`, `OutlineGenerated` |
| `EditorBloc` | Content editing with AI | `GenerateContent`, `SummarizeScene` | `ContentGenerating`, `ContentGenerated` |
| `AIConfigBloc` | AI model configuration | `LoadConfigs`, `SaveConfig`, `TestConnection` | `ConfigLoading`, `ConfigLoaded` |

### Repository Pattern for AI API Communication

The repositories abstract API communication details and handle both HTTP requests and SSE streaming:

| Repository | Implementation | Key Methods | Communication Type |
|------------|----------------|-------------|-------------------|
| `ChatRepository` | `ChatRepositoryImpl` | `streamMessage()`, `createSession()` | SSE + HTTP |
| `NextOutlineRepository` | `NextOutlineRepositoryImpl` | `generateOutline()`, `streamOutline()` | SSE |
| `EditorRepository` | `EditorRepositoryImpl` | `generateScene()`, `summarizeScene()` | HTTP |
| `UserAIModelConfigRepository` | `UserAIModelConfigRepositoryImpl` | `saveConfig()`, `validateConfig()` | HTTP |

Sources: [AINoval/lib/blocs/chat/chat_bloc.dart](), [AINoval/lib/blocs/next_outline/next_outline_bloc.dart](), [AINoval/lib/services/api_service/repositories/impl/chat_repository_impl.dart](), [AINoval/lib/services/api_service/repositories/impl/next_outline_repository_impl.dart]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/frontend_structure.mdc
- .cursor/rules/gloalrule.mdc
- .cursor/rules/web.mdc

</details>



This document provides a detailed overview of the Flutter UI screens, components, and user interaction patterns in the MaliangAINovalWriter frontend application. It covers the hierarchical screen structure, reusable components, and how UI elements integrate with the BLoC state management system for AI-assisted novel writing workflows.

For information about the overall frontend architecture and BLoC pattern implementation, see Frontend Architecture. For details about AI integration features, see AI-Powered Features.

## Screen Architecture Overview

The Flutter application is organized around several main screen categories, each handling specific aspects of the novel writing workflow. The screen hierarchy follows a modular approach with shared components and dedicated widget directories.

### Primary Screen Structure

```mermaid
graph TB
    subgraph "Main Application Screens"
        APP["main.dart<br/>Application Entry"]
        
        subgraph "Content Management"
            NOVEL_LIST["NovelListScreen<br/>lib/screens/novel_list/"]
            EDITOR["EditorScreen<br/>lib/screens/editor/"]
            KNOWLEDGE["KnowledgeBaseScreen<br/>lib/screens/knowledge_base/"]
        end
        
        subgraph "AI-Powered Features"
            CHAT["ChatScreen<br/>lib/screens/chat/"]
            OUTLINE["NextOutlineScreen<br/>lib/screens/next_outline/"]
        end
        
        subgraph "System Management"
            SETTINGS["SettingsPanel<br/>lib/screens/settings/"]
        end
        
        subgraph "Shared UI Infrastructure"
            WIDGETS["lib/widgets/common/<br/>Reusable Components"]
            THEME["Global Theme<br/>Pure Black/White"]
        end
    end
    
    APP --> NOVEL_LIST
    APP --> EDITOR
    APP --> CHAT
    APP --> OUTLINE
    APP --> KNOWLEDGE
    APP --> SETTINGS
    
    WIDGETS --> THEME
```

Sources: [.cursor/rules/frontend_structure.mdc:6-21](), [.cursor/rules/gloalrule.mdc:46-56](), [.cursor/rules/web.mdc:6-6]()

### Component Integration with State Management

The UI layer communicates with the backend through BLoC (Business Logic Component) providers, ensuring a separation of concerns between visual representation and data orchestration.

```mermaid
graph LR
    subgraph "UI Layer (Flutter)"
        WIDGET["Widget<br/>(Stateless/Stateful)"]
        BUILDER["BlocBuilder<br/>(UI Rebuild)"]
    end
    
    subgraph "State Management (BLoC)"
        BLOC["Bloc Class<br/>(e.g., EditorBloc)"]
        STATE["State Object<br/>(e.g., EditorState)"]
        EVENT["Event Object<br/>(e.g., LoadScene)"]
    end
    
    subgraph "Data Layer" 
        REPO["Repository<br/>(e.g., NovelRepository)"]
        SERVICE["Service<br/>(e.g., ApiClient)"]
    end
    
    WIDGET -- "adds" --> EVENT
    EVENT --> BLOC
    BLOC -- "calls" --> REPO
    REPO --> SERVICE
    BLOC -- "emits" --> STATE
    STATE --> BUILDER
    BUILDER --> WIDGET
```

Sources: [.cursor/rules/frontend_structure.mdc:12-18](), [.cursor/rules/gloalrule.mdc:33-35]()

## Core Screen Components

### Novel List Screen
The `NovelListScreen` serves as the primary entry point for managing writing projects. It implements a card-based layout with filtering and novel creation capabilities. It is responsible for displaying the high-level hierarchy where a `Novel` contains multiple `Acts`.

Sources: [.cursor/rules/gloalrule.mdc:27-27](), [.cursor/rules/gloalrule.mdc:52-52]()

### Editor Screen System
The `EditorScreen` is the most complex component, implementing a multi-panel layout for novel composition. It manages the hierarchical relationship: `Act` → `Chapter` → `Scene`.

*   **EditorSidebar**: Handles navigation between acts and chapters.
*   **SceneEditor**: The primary text input area for writing scene content.
*   **AI Side Panels**: Integrated panels for AI generation, summarization, and scene version control.

Sources: [.cursor/rules/gloalrule.mdc:27-27](), [.cursor/rules/gloalrule.mdc:43-43](), [.cursor/rules/gloalrule.mdc:52-52]()

### Knowledge Base (Codex)
The `KnowledgeBaseScreen` manages the world-building elements (characters, locations, items). It allows users to view and edit knowledge chunks that are used by the RAG (Retrieval-Augmented Generation) system to maintain consistency during AI writing.

Sources: [.cursor/rules/gloalrule.mdc:54-54]()

### AI Chat and Next Outline
*   **ChatScreen**: A dedicated interface for conversing with AI models about the novel's plot or style.
*   **NextOutlineScreen**: A specialized UI for "plot deduction," allowing the AI to suggest the next steps in the story based on existing content.

Sources: [.cursor/rules/gloalrule.mdc:53-53](), [.cursor/rules/gloalrule.mdc:82-85]()

## Global Theme and Interaction Patterns

### Visual Design System
The application follows a modern and concise "web-first" design philosophy:
*   **Palette**: Primarily pure black and white to minimize distraction during the creative process.
*   **Layout**: Uses flexible long/wide ratios to prevent UI congestion.
*   **Typography**: Utilizes global theme styles for consistency across all screens.

Sources: [.cursor/rules/web.mdc:6-6](), [.cursor/rules/gloalrule.mdc:23-23]()

### Common Widget Library
To maintain consistency, the codebase utilizes a set of shared components:
*   **Loading Indicators**: Standardized progress feedback for AI generation and API calls.
*   **Empty States**: Uniform placeholders when no novels or scenes are present.
*   **Editable Titles**: Shared components for renaming novel elements in-place.

Sources: [.cursor/rules/web.mdc:6-6](), [.cursor/rules/gloalrule.mdc:50-51]()

### User Interaction Patterns

| Pattern | Implementation | Use Case |
| :--- | :--- | :--- |
| **Streaming** | SSE (Server-Sent Events) | Real-time AI text generation in the editor. |
| **Draggable Panels** | Flex/Row Layouts | Resizing the sidebar vs. the editor area. |
| **Hierarchical Navigation** | Tree-like Sidebar | Moving between Act, Chapter, and Scene. |
| **Modal Dialogs** | Flutter Dialogs | Novel import, settings, and prompt management. |

Sources: [.cursor/rules/gloalrule.mdc:56-57](), [.cursor/rules/gloalrule.mdc:60-62]()

---

# Page: Knowledge Base and Codex

# Knowledge Base and Codex

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/frontbackapiguide.mdc
- .cursor/rules/gloalrule.mdc

</details>



The Knowledge Base (Codex) system in MaliangAINovalWriter is a core feature designed to maintain world-building consistency throughout the novel-writing process. It provides a structured repository for "World Settings," including characters, locations, items, and lore. By utilizing Retrieval-Augmented Generation (RAG), the system allows the AI to reference specific world details during chat sessions or scene generation, ensuring that the narrative remains coherent with the established "Codex."

## System Architecture

The Knowledge Base is implemented as a Retrieval-Augmented Generation (RAG) pipeline. It involves extracting information from novel content, indexing it into a vector database, and retrieving relevant context for AI tasks.

### Core Components Diagram

The following diagram illustrates the relationship between the natural language entities (World Settings) and the technical implementation classes.

**Codex System: Natural Language to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space (User Domain)"
        A["World Setting (Character/Location)"]
        B["Novel Content (Chapters/Scenes)"]
        C["Consistency Check"]
    end

    subgraph "Code Entity Space (System Domain)"
        D["KnowledgeChunk (DTO)"]
        E["NovelKnowledgeBase (Entity)"]
        F["ChromaVectorStore (Infrastructure)"]
        G["KnowledgeService (Business Logic)"]
        H["IndexingService (RAG Pipeline)"]
    end

    A -->|"Stored as"| E
    B -->|"Processed by"| H
    H -->|"Embeddings in"| F
    G -->|"Manages"| E
    E -->|"Fragmented into"| D
    F -.->|"Backs"| G
```

Sources: `AINovalServer/src/main/java/com/ainovel/server/domain/KnowledgeChunk.java:1-30` (), `AINovalServer/src/main/java/com/ainovel/server/service/KnowledgeService.java:1-50` (), `AINovalServer/src/main/java/com/ainovel/server/infrastructure/vectorstore/ChromaVectorStore.java:1-40` ()

## Backend Implementation

The backend handles the persistence, vectorization, and retrieval of knowledge entities.

### Data Model
- **NovelKnowledgeBase**: Represents a single entry in the Codex (e.g., a character profile). It includes metadata such as category, tags, and content [AINovalServer/src/main/java/com/ainovel/server/domain/NovelKnowledgeBase.java:1-45]().
- **KnowledgeChunk**: A smaller segment of a knowledge entry used for vector indexing and retrieval [AINovalServer/src/main/java/com/ainovel/server/domain/KnowledgeChunk.java:1-30]().

### The RAG Pipeline
The system utilizes a specialized pipeline to convert text into searchable vectors:

1.  **EmbeddingService**: Converts text strings into high-dimensional vectors using configured AI models (e.g., OpenAI, local models) [AINovalServer/src/main/java/com/ainovel/server/service/EmbeddingService.java:1-25]().
2.  **ChromaVectorStore**: An infrastructure component that interfaces with a ChromaDB instance to store and perform similarity searches on knowledge chunks [AINovalServer/src/main/java/com/ainovel/server/infrastructure/vectorstore/ChromaVectorStore.java:15-60]().
3.  **IndexingService**: Orchestrates the process of taking novel content, splitting it into chunks, and pushing them to the `ChromaVectorStore` [AINovalServer/src/main/java/com/ainovel/server/service/IndexingService.java:10-55]().

### Knowledge Extraction
The `KnowledgeService` provides functionality to automatically extract settings from existing novel text using LLMs. This helps writers build their Codex without manual data entry for every detail.

**Knowledge Extraction Data Flow**

```mermaid
sequenceDiagram
    participant U as User (Frontend)
    participant C as KnowledgeController
    participant S as KnowledgeService
    participant AI as AIModelProvider
    participant V as ChromaVectorStore

    U->>C: POST /api/v1/knowledge/extract
    C->>S: extractKnowledgeFromText(novelId, text)
    S->>AI: generateKnowledgeEntities(text)
    AI-->>S: JSON (Entities: Characters, Places)
    S->>V: saveEmbeddings(entities)
    S->>C: return List<NovelKnowledgeBase>
    C-->>U: Display extracted entities
```

Sources: `AINovalServer/src/main/java/com/ainovel/server/web/KnowledgeController.java:20-80` (), `AINovalServer/src/main/java/com/ainovel/server/service/KnowledgeService.java:60-120` (), `.cursor/rules/frontbackapiguide.mdc:114-118` ()

## Frontend Implementation

The frontend provides a management interface for the Codex, allowing users to browse, edit, and manually add knowledge entries.

### KnowledgeBaseScreen
The main UI component for world-building is the `KnowledgeBaseScreen`. It is organized into categories (Characters, Geography, Items, etc.) and provides a split-view for editing details [lib/features/knowledge/screens/knowledge_base_screen.dart:1-100]().

### Key Features:
- **Categorization**: Entries are tagged and filtered by type (e.g., "Role", "Location") [lib/features/knowledge/models/knowledge_item.dart:1-20]().
- **Search & Filter**: Real-time filtering of the Codex entries.
- **AI Integration**: A "Sync with AI" button that triggers the `IndexingService` on the backend to refresh the vector store with the latest edits.

## API Integration

Communication between the Flutter frontend and the Spring Boot backend follows the standard REST/JSON protocol defined in the system's API guidelines.

| Action | Method | Path | Description |
| :--- | :--- | :--- | :--- |
| List Entries | POST | `/knowledge/list` | Retrieves paginated knowledge items for a `novelId`. |
| Create Entry | POST | `/knowledge/create` | Adds a new character or setting to the Codex. |
| Extract AI | POST | `/knowledge/extract` | Triggers LLM extraction from provided text. |
| Search | POST | `/knowledge/search` | Performs vector similarity search. |

Sources: `.cursor/rules/frontbackapiguide.mdc:7-25` (), `AINovalServer/src/main/java/com/ainovel/server/web/KnowledgeController.java:1-50` ()

## Technical Implementation Details

### Vector Search Logic
When the AI assistant needs context (e.g., "Who is the protagonist's mentor?"), the `KnowledgeService` performs the following steps:
1.  **Query Vectorization**: The user query is sent to `EmbeddingService.embed(query)` [AINovalServer/src/main/java/com/ainovel/server/service/EmbeddingService.java:15-20]().
2.  **Similarity Search**: `ChromaVectorStore.findRelevant(vector, limit)` returns the top-K most relevant `KnowledgeChunk` objects [AINovalServer/src/main/java/com/ainovel/server/infrastructure/vectorstore/ChromaVectorStore.java:35-45]().
3.  **Prompt Augmentation**: The retrieved text is injected into the AI's system prompt as "Background Knowledge" before generating a response.

Sources: `AINovalServer/src/main/java/com/ainovel/server/service/KnowledgeService.java:130-160` (), `AINovalServer/src/main/java/com/ainovel/server/infrastructure/vectorstore/ChromaVectorStore.java:1-50` ()

---

# Page: Billing, Credits, and Subscriptions

# Billing, Credits, and Subscriptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/backend_structure.mdc
- .cursor/rules/gloalrule.mdc

</details>



The MaliangAINovalWriter platform employs a credit-based monetization and resource management system. It balances user access via subscription tiers (VIP levels) and granular consumption through a credit-based economy, ensuring sustainable usage of high-cost AI model APIs. The system handles payment processing (Alipay), credit allocation, consumption tracking, and automated usage quotas.

## System Architecture and Data Flow

The billing system is orchestrated through several specialized services in the backend, communicating with the MongoDB database to persist user financial states.

### Core Billing Components Diagram

This diagram maps the natural language concepts of "Billing" to the specific Spring Boot entities and services.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Account"]
        Sub["Subscription (VIP)"]
        Credit["Credits/Balance"]
        Pay["Payment (Alipay)"]
        Price["Model Pricing"]
    end

    subgraph "Code Entity Space (AINovalServer)"
        UserEntity["User (domain.User)"]
        SubPlan["SubscriptionPlan (domain.SubscriptionPlan)"]
        CreditSvc["CreditService (service.CreditService)"]
        BillOrch["BillingOrchestrator (service.BillingOrchestrator)"]
        PaySvc["PaymentService (service.PaymentService)"]
        QuotaSvc["UsageQuotaService (service.UsageQuotaService)"]
        PriceSvc["PricingService (service.PricingService)"]
    end

    UserEntity -->|has| SubPlan
    BillOrch -->|coordinates| CreditSvc
    BillOrch -->|coordinates| PaySvc
    CreditSvc -->|updates| UserEntity
    PriceSvc -->|calculates cost| CreditSvc
    QuotaSvc -->|enforces limits| UserEntity
```
**Sources:** [.cursor/rules/backend_structure.mdc:15-19](), [.cursor/rules/gloalrule.mdc:12-18]()

## Credit Management and Consumption

The `CreditService` is the primary authority for modifying user balances. Credits are consumed whenever an AI generation task is performed, based on the specific model's pricing.

### Consumption Logic
1.  **Cost Estimation**: Before an AI request (e.g., `AIChatServiceImpl`), the system estimates the token cost or uses a flat rate per request.
2.  **Pre-check**: `UsageQuotaService` verifies if the user has sufficient credits and has not exceeded their daily/monthly limits defined by their `SubscriptionPlan`.
3.  **Deduction**: Upon successful generation, `CreditService.deductCredits(userId, amount)` is called.
4.  **Audit Trail**: Every transaction is logged for auditing and user history.

### Credit/Usage Sequence

```mermaid
sequenceDiagram
    participant U as User (Frontend)
    participant AI as AIChatController
    participant Q as UsageQuotaService
    participant C as CreditService
    participant P as AIProviderRegistry

    U->>AI: requestGeneration(prompt, modelId)
    AI->>Q: checkQuota(userId)
    Q-->>AI: quotaOK
    AI->>P: getProvider(modelId)
    P-->>AI: providerInstance
    AI->>AI: generateContent()
    AI->>C: deductCredits(userId, calculatedCost)
    C-->>AI: deductionSuccess
    AI-->>U: returnResponse(content)
```
**Sources:** [.cursor/rules/gloalrule.mdc:53-57](), [.cursor/rules/backend_structure.mdc:18-19]()

## Subscriptions and VIP Tiers

Subscriptions are managed via `SubscriptionPlanService`. The system typically supports multiple tiers (e.g., Free, Basic, Pro/VIP), each granting different capabilities.

| Feature | Free Tier | VIP Tier |
| :--- | :--- | :--- |
| **Daily Credit Grant** | Low (e.g., 100) | High (e.g., 5000) |
| **Model Access** | Basic Models only | All Models (including GPT-4/Claude 3.5) |
| **RAG/Codex Limit** | Limited chunks | Extended knowledge base |
| **Priority** | Standard | High Priority Queuing |

**Sources:** [.cursor/rules/gloalrule.mdc:47-51]()

## Payment Integration (Alipay)

The `PaymentService` handles the integration with external payment gateways. Currently, the system is designed to support Alipay for credit top-ups and subscription renewals.

### Payment Flow
1.  **Order Creation**: The user selects a package in the `SubscriptionScreen`. The frontend calls the backend to create a pending order.
2.  **Gateway Redirection**: `PaymentService` generates an Alipay payment URL or QR code.
3.  **Callback (Webhook)**: Alipay sends an asynchronous notification to the backend's callback endpoint once the payment is successful.
4.  **Credit Provisioning**: Upon receiving a valid callback, `BillingOrchestrator` triggers `CreditService` to add the purchased credits to the user's account.

**Sources:** [.cursor/rules/backend_structure.mdc:19](), [.cursor/rules/gloalrule.mdc:65-66]()

## UI Implementation (Flutter)

The billing and credit system is exposed to the user through several key screens in the Flutter application.

### Key UI Components
*   **SubscriptionScreen**: Displays available VIP plans and credit top-up packages. It uses the `SubscriptionBloc` to manage state.
*   **CreditHistoryWidget**: A list view showing past credit deductions and top-ups, providing transparency to the user.
*   **CostIndicator**: Often embedded in the `EditorScreen` or `ChatScreen`, showing the estimated credit cost of the current AI action before the user commits.

### Frontend Billing Architecture

```mermaid
graph LR
    subgraph "Flutter UI (Main App)"
        SubScreen["SubscriptionScreen"]
        TopUp["TopUpDialog"]
        Usage["UsageDashboard"]
    end

    subgraph "BLoC Layer"
        SubBloc["SubscriptionBloc"]
        CreditBloc["CreditBloc"]
    end

    subgraph "API Client"
        ApiClient["ApiClient (/api/v1/billing)"]
    end

    SubScreen --> SubBloc
    TopUp --> CreditBloc
    SubBloc --> ApiClient
    CreditBloc --> ApiClient
```
**Sources:** [.cursor/rules/gloalrule.mdc:21-23](), [.cursor/rules/gloalrule.mdc:51-53]()

## Admin Management

The Admin Panel (`admin_main.dart`) provides tools for administrators to manage the economic system:
1.  **Model Pricing Management**: Set the cost per 1,000 tokens for different AI providers (OpenAI, Anthropic, Gemini).
2.  **User Credit Adjustment**: Manually grant or revoke credits for support purposes.
3.  **Subscription Management**: Define and modify the parameters of VIP tiers.
4.  **Financial Analytics**: View aggregate data on credit consumption and payment revenue.

**Sources:** [.cursor/rules/gloalrule.mdc:117-120](), [.cursor/rules/backend_structure.mdc:19]()

---

# Page: Admin Panel

# Admin Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/backend_structure.mdc
- .cursor/rules/gloalrule.mdc

</details>



The **Admin Panel** is a dedicated Flutter web application and backend management layer designed for system administrators to oversee the MaliangAINovalWriter platform. It provides comprehensive tools for user management, content auditing, AI model configuration, observability of LLM interactions, and subscription/billing administration.

## System Architecture

The Admin Panel operates as a secondary entry point in the Flutter frontend, distinct from the main writing application. It communicates with a secured set of administrative REST endpoints in the Spring Boot backend.

### Frontend-Backend Interaction
The administrative interface is built using a modular controller-service pattern on the backend and a Bloc-driven UI on the frontend.

| Component | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Frontend Entry** | Entry point for the admin web app | `admin_main.dart` |
| **Admin Controller** | REST API endpoints for admin operations | `AdminController` |
| **Admin Service** | Business logic for management tasks | `AdminService` |
| **Security Layer** | Role-based access control (RBAC) | `AdminSecurityConfig`, `Role` |

### Data Flow: Admin Operation
1.  **Request**: An administrator performs an action (e.g., updating model pricing) in the Flutter web UI.
2.  **Authentication**: The `ApiClient` includes a JWT with `ROLE_ADMIN` privileges.
3.  **Routing**: The backend `AdminController` intercepts the request.
4.  **Execution**: `AdminService` interacts with various repositories (User, ModelConfig, Subscription) to commit changes.
5.  **Audit**: Significant actions are logged for system integrity.

**Sources:** `[AINovalServer/src/main/java/com/ainovel/server/web/AdminController.java:1-50]()`, `[AINovalServer/src/main/java/com/ainovel/server/service/AdminService.java:1-30]()`.

## Key Management Modules

### 1. User & Subscription Management
Administrators can manage the entire user lifecycle, including role assignments and subscription overrides.

*   **User Management**: View user profiles, reset passwords, or ban accounts.
*   **Subscription Management**: Manually adjust user credit balances or upgrade subscription tiers. This interfaces directly with the `CreditService` and `SubscriptionPlanService`.

**Sources:** `[AINovalServer/src/main/java/com/ainovel/server/service/CreditService.java:1-40]()`, `[AINovalServer/src/main/java/com/ainovel/server/service/SubscriptionPlanService.java:1-25]()`.

### 2. LLM Observability & Model Pricing
A critical function of the Admin Panel is managing the AI model ecosystem. This includes:

*   **Model Pricing**: Configuring the cost (in credits) per 1k tokens for different providers (OpenAI, DeepSeek, Gemini).
*   **Observability**: Monitoring LLM request logs, token usage statistics, and error rates across the platform.
*   **Capability Detection**: Enabling or disabling specific AI capabilities (e.g., "Next Outline", "Knowledge Extraction") based on model performance.

**Sources:** `[AINovalServer/src/main/java/com/ainovel/server/service/ai/AIProviderRegistry.java:1-35]()`, `[AINovalServer/src/main/java/com/ainovel/server/domain/dto/UsageQuotaDto.java:1-20]()`.

### 3. Content Review
To ensure platform safety, the Admin Panel provides tools for reviewing generated content and user-uploaded knowledge base materials.

*   **Audit Logs**: Reviewing flags raised by automated content safety filters.
*   **Manual Intervention**: Ability to remove content that violates platform terms of service.

## Code Entity Mapping

The following diagram maps the high-level administrative functions to their specific implementation classes in the codebase.

**Admin System Entity Mapping**
```mermaid
graph TD
    subgraph "Frontend (Flutter)"
        A["admin_main.dart"] --> B["AdminBloc"]
        B --> C["AdminApiClient"]
    end

    subgraph "Backend Controller (Web)"
        D["AdminController"]
    end

    subgraph "Backend Service Layer"
        E["AdminService"]
        F["CreditService"]
        G["SubscriptionPlanService"]
        H["AIProviderRegistry"]
    end

    subgraph "Persistence Layer"
        I[("UserRepository")]
        J[("ModelConfigRepository")]
        K[("SubscriptionRepository")]
    end

    C -- "REST API" --> D
    D --> E
    E --> F
    E --> G
    E --> H
    F --> I
    G --> K
    H --> J
```
**Sources:** `[AINovalServer/src/main/java/com/ainovel/server/web/AdminController.java:1-100]()`, `[AINovalServer/src/main/java/com/ainovel/server/service/AdminService.java:1-80]()`.

## Technical Implementation Detail

### AdminController REST Endpoints
The `AdminController` provides the following primary API surface:

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/v1/admin/users` | `GET` | List all users with pagination and filters. |
| `/api/v1/admin/models/pricing` | `PUT` | Update token pricing for a specific LLM model. |
| `/api/v1/admin/subscriptions/{id}` | `POST` | Manually grant or revoke a subscription plan. |
| `/api/v1/admin/observability/logs` | `GET` | Fetch system-wide AI interaction logs. |

**Sources:** `[AINovalServer/src/main/java/com/ainovel/server/web/AdminController.java:20-120]()`.

### Security Implementation
The Admin Panel is protected by Spring Security. Access is restricted to users possessing the `ROLE_ADMIN` authority.

**Security Logic Flow**
```mermaid
sequenceDiagram
    participant Admin as "Admin User"
    participant Auth as "SecurityFilterChain"
    participant Ctrl as "AdminController"
    participant Svc as "AdminService"

    Admin->>Auth: Request /api/v1/admin/users (JWT)
    Auth->>Auth: validateRole("ROLE_ADMIN")
    alt Authorized
        Auth->>Ctrl: Forward Request
        Ctrl->>Svc: fetchUserList()
        Svc-->>Admin: 200 OK (User Data)
    else Unauthorized
        Auth-->>Admin: 403 Forbidden
    end
```
**Sources:** `[AINovalServer/src/main/java/com/ainovel/server/config/SecurityConfig.java:1-50]()`.

### Model Configuration Management
The `AdminService` coordinates with the `AIProviderRegistry` to dynamically update model availability without requiring a server restart. This is achieved by updating the `ModelConfig` entities in MongoDB, which the `AbstractAIModelProvider` implementations check during request execution.

**Sources:** `[AINovalServer/src/main/java/com/ainovel/server/service/ai/AbstractAIModelProvider.java:1-45]()`, `[AINovalServer/src/main/java/com/ainovel/server/repository/ModelConfigRepository.java:1-15]()`.

---

# Page: Assets and Typography

# Assets and Typography

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AINoval/assets/fonts/NotoSansSC-Black.ttf
- AINoval/assets/fonts/NotoSansSC-Bold.ttf
- AINoval/assets/fonts/NotoSansSC-Regular.ttf
- AINoval/assets/fonts/Roboto-Bold.ttf
- AINoval/assets/fonts/Roboto-Regular.ttf
- AINoval/assets/icons/anthropic.svg
- AINoval/assets/icons/deepseek-color.svg
- AINoval/assets/icons/gemini-color.svg

</details>



This document details the visual design system of the MaliangAINovalWriter platform, specifically focusing on font assets, iconography for AI providers, and the typography implementation. The application adheres to a minimalist "Pure Black & White" aesthetic to minimize distractions during the creative writing process.

## Typography System Architecture

The typography system is built upon two primary font families: **Noto Sans SC** for comprehensive Chinese character support and **Roboto** for Latin characters and numerical data. These are integrated into Flutter's `ThemeData` to provide a consistent `TextTheme` across the application.

### Font Asset Families

The application bundles several weights of each family to support the hierarchical design system.

| Font Family | Files | Purpose |
| :--- | :--- | :--- |
| **Noto Sans SC** | `NotoSansSC-Regular.ttf`, `NotoSansSC-Bold.ttf`, `NotoSansSC-Black.ttf` | Primary typeface for Chinese content, novel text, and UI labels. |
| **Roboto** | `Roboto-Regular.ttf`, `Roboto-Bold.ttf` | Secondary typeface for Latin characters, numbers, and technical UI elements. |

Sources: [AINoval/assets/fonts/NotoSansSC-Regular.ttf:1-38](), [AINoval/assets/fonts/NotoSansSC-Bold.ttf:1-37](), [AINoval/assets/fonts/NotoSansSC-Black.ttf:1-36](), [AINoval/assets/fonts/Roboto-Regular.ttf:1-22](), [AINoval/assets/fonts/Roboto-Bold.ttf:1-19]()

### Typography Hierarchy and Code Entities

The typography system maps logical design roles to specific Flutter `TextStyle` objects within the global theme.

```mermaid
graph TB
    subgraph "Natural Language Design Space"
        DesignRole_Body["Body Content (Novel Text)"]
        DesignRole_Header["Section Headers"]
        DesignRole_Technical["Technical/AI Metadata"]
    end

    subgraph "Code Entity Space (Flutter Theme)"
        TextStyle_Body["TextStyle(fontFamily: 'NotoSansSC', fontWeight: FontWeight.normal)"]
        TextStyle_Bold["TextStyle(fontFamily: 'NotoSansSC', fontWeight: FontWeight.bold)"]
        TextStyle_Mono["TextStyle(fontFamily: 'Roboto', fontWeight: FontWeight.normal)"]
        
        ThemeData["ThemeData.textTheme"]
        BodyLarge["bodyLarge"]
        TitleMedium["titleMedium"]
        LabelSmall["labelSmall"]
    end

    DesignRole_Body -.-> BodyLarge
    DesignRole_Header -.-> TitleMedium
    DesignRole_Technical -.-> LabelSmall

    BodyLarge --> TextStyle_Body
    TitleMedium --> TextStyle_Bold
    LabelSmall --> TextStyle_Mono
    
    ThemeData --> BodyLarge
    ThemeData --> TitleMedium
    ThemeData --> LabelSmall
```

Sources: [.cursor/rules/web.mdc:6](), [AINoval/assets/fonts/NotoSansSC-Regular.ttf:1-10](), [AINoval/assets/fonts/Roboto-Regular.ttf:1-10]()

## AI Provider Icon Assets

The application uses vector graphics (`.svg`) to represent different AI model providers within the settings and chat interfaces. These assets are critical for the `AIProviderRegistry` and UI components like `SettingsPanel`.

### Supported Provider Icons

| Provider | Asset Path | Description |
| :--- | :--- | :--- |
| **Anthropic** | `assets/icons/anthropic.svg` | Vector path representing the Anthropic brand. |
| **DeepSeek** | `assets/icons/deepseek-color.svg` | Colored SVG icon for DeepSeek models. |
| **Google Gemini** | `assets/icons/gemini-color.svg` | Linear gradient SVG for Google Gemini models. |

Sources: [AINoval/assets/icons/anthropic.svg:1](), [AINoval/assets/icons/deepseek-color.svg:1](), [AINoval/assets/icons/gemini-color.svg:1]()

## Visual Design System Implementation

The visual system is strictly enforced through a "Pure Black & White" palette, which is defined in the global theme configuration.

### Asset Loading and Data Flow

```mermaid
graph LR
    subgraph "Asset Storage"
        FontFiles["/assets/fonts/*.ttf"]
        IconFiles["/assets/icons/*.svg"]
    end

    subgraph "Flutter Framework"
        Pubspec["pubspec.yaml"]
        AssetBundle["rootBundle / DefaultAssetBundle"]
    end

    subgraph "UI Components"
        Editor["EditorScreen<br/>(Uses NotoSansSC)"]
        ProviderIcons["AIProviderWidget<br/>(Uses SvgPicture.asset)"]
        Stats["CreditDashboard<br/>(Uses Roboto)"]
    end

    FontFiles --> Pubspec
    IconFiles --> Pubspec
    Pubspec --> AssetBundle
    
    AssetBundle --> Editor
    AssetBundle --> ProviderIcons
    AssetBundle --> Stats
```

Sources: [.cursor/rules/web.mdc:6](), [AINoval/assets/icons/anthropic.svg:1](), [AINoval/assets/fonts/NotoSansSC-Regular.ttf:1-5]()

### Typography Standards

The following table describes the standard weights and families used for specific UI contexts:

| Context | Font Family | Weight | Size (Logical Pixels) |
| :--- | :--- | :--- | :--- |
| **Novel Content** | Noto Sans SC | Regular | 16.0 - 18.0 |
| **Chapter Titles** | Noto Sans SC | Bold | 20.0 - 24.0 |
| **AI Chat Bubbles** | Noto Sans SC | Regular | 14.0 |
| **System Metrics** | Roboto | Regular | 12.0 |
| **Buttons/Labels** | Noto Sans SC | Black | 14.0 (All Caps) |

Sources: [.cursor/rules/web.mdc:6](), [AINoval/assets/fonts/NotoSansSC-Black.ttf:1-8](), [AINoval/assets/fonts/Roboto-Regular.ttf:1-8]()

## Layout and Spacing Standards

MaliangAINovalWriter utilizes a fixed-step spacing system to maintain visual rhythm.

| Token | Value | Application |
| :--- | :--- | :--- |
| `padding-small` | 8.0 | Spacing between icons and text. |
| `padding-medium` | 16.0 | Standard padding for cards and containers. |
| `padding-large` | 24.0 | Screen-level margins. |
| `editor-line-height` | 1.6 - 1.8 | Line spacing for the novel editor to improve readability. |

Sources: [.cursor/rules/web.mdc:6]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/backend_structure.mdc
- .cursor/rules/frontbackapiguide.mdc
- .cursor/rules/frontend_structure.mdc
- .cursor/rules/gloalrule.mdc

</details>



This glossary defines the specific terminology, architectural patterns, and domain-specific concepts used throughout the MaliangAINovalWriter codebase. It serves as a reference for onboarding engineers to understand the relationship between the natural language domain of creative writing and the technical implementation in Flutter and Spring Boot.

## 1. Novel Hierarchy Terms

The system follows a strict hierarchical structure for organizing literary content. This hierarchy is enforced in both the database schema and the frontend state management.

| Term | Definition | Code Entity (Backend) | Code Entity (Frontend) |
| :--- | :--- | :--- | :--- |
| **Novel** | The top-level container representing a complete book project. | `Novel.java` | `Novel` model |
| **Act** | A major structural division within a novel (e.g., "Volume 1" or "The Beginning"). | `Act.java` | `Act` model |
| **Chapter** | A subdivision of an Act, containing multiple scenes. | `Chapter.java` | `Chapter` model |
| **Scene** | The smallest unit of narrative content where the actual writing occurs. | `Scene.java` | `Scene` model |
| **Scene Content** | The actual text of a scene, managed separately for versioning. | `SceneContent.java` | `SceneContent` model |

### Natural Language to Code Mapping: Novel Structure
The following diagram illustrates how literary concepts map to specific classes and the data flow between them.

**Diagram: Structural Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Literary Concepts)"
        Book["Book/Story"]
        Volume["Volume/Part"]
        Chap["Chapter"]
        StorySegment["Scene/Beat"]
    end

    subgraph "Code Entity Space (Technical Implementation)"
        N["Novel.java [domain/Novel.java]"]
        A["Act.java [domain/Act.java]"]
        C["Chapter.java [domain/Chapter.java]"]
        S["Scene.java [domain/Scene.java]"]
        SC["SceneContent.java [domain/SceneContent.java]"]
    end

    Book --> N
    Volume --> A
    Chap --> C
    StorySegment --> S
    S -- "owns" --> SC

    N -- "1:N" --> A
    A -- "1:N" --> C
    C -- "1:N" --> S
```
**Sources:** [AINovalServer/src/main/java/com/ainovel/server/domain/Novel.java:1-30](), [.cursor/rules/gloalrule.mdc:27-28]()

---

## 2. AI & Machine Learning Concepts

The platform utilizes specific AI patterns for creative assistance, primarily focused on Large Language Models (LLMs) and Retrieval-Augmented Generation (RAG).

*   **Universal AI**: A unified interface for interacting with different LLM providers (OpenAI, DeepSeek, Gemini, etc.) without coupling business logic to specific APIs.
    *   **Implementation**: `UniversalAIService` and `AbstractAIModelProvider`.
*   **RAG (Retrieval-Augmented Generation)**: A technique used in the "Codex" to provide the AI with context from the novel's world-building notes.
    *   **Implementation**: `NovelRagAssistant.java` uses `ChromaVectorStore` to fetch relevant `KnowledgeChunk` entities.
*   **Next Outline (剧情推演)**: A specialized feature that uses AI to predict or suggest the next sequence of plot points based on current context.
    *   **Implementation**: `NextOutlineService.java` and `NextOutlineScreen.dart`.
*   **Memory Mode (记忆模式)**: A chat configuration that allows the AI to "remember" previous plot points or character details during a session.
    *   **Implementation**: `ChatMemoryConfigDto.java` and `AIChatController.java`.

### Natural Language to Code Mapping: AI Interaction
**Diagram: AI Feature Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        PlotDeduction["'What happens next?'"]
        WorldConsistency["'Check my lore'"]
        Streaming["'Typewriter effect'"]
    end

    subgraph "Code Entity Space"
        NOS["NextOutlineService.java [service/NextOutlineService.java]"]
        RAG["NovelRagAssistant.java [service/rag/NovelRagAssistant.java]"]
        SSE["SseClient.dart [services/sse_client.dart]"]
        UAI["UniversalAIService.java [service/ai/UniversalAIService.java]"]
    end

    PlotDeduction --> NOS
    WorldConsistency --> RAG
    Streaming --> SSE
    NOS --> UAI
    RAG --> UAI
```
**Sources:** [.cursor/rules/frontbackapiguide.mdc:109-119](), [AINovalServer/src/main/java/com/ainovel/server/service/ai/UniversalAIService.java:1-50]()

---

## 3. Architectural Patterns & Jargon

*   **BLoC (Business Logic Component)**: The primary state management pattern used in the Flutter frontend. It separates UI from business logic using Streams.
    *   **Key Files**: Located in `lib/blocs/` (e.g., `EditorBloc`, `NovelListBloc`).
*   **SSE (Server-Sent Events)**: The protocol used for streaming AI responses to the frontend to create a "typewriter" effect.
    *   **Implementation**: Backend uses `Flux<ServerSentEvent<T>>` in controllers; Frontend uses `SseClient`.
*   **Codex (知识库)**: The system-wide name for the Knowledge Base where users store world-building details, character bios, and setting information.
*   **Plan View**: A visualization mode in the frontend that shows the novel's structure (Acts/Chapters) in a bird's-eye view.
*   **NovelId Isolation**: A security and data integrity pattern where almost all API requests must include a `novelId` to ensure the user is accessing data within the correct project context.

**Sources:** [.cursor/rules/frontend_structure.mdc:12-19](), [.cursor/rules/frontbackapiguide.mdc:41-71](), [.cursor/rules/frontbackapiguide.mdc:172-175]()

---

## 4. Chinese-Language Domain Terms

Since the primary target audience and developers are Chinese-speaking, several terms in the UI and documentation map to specific code concepts:

| Chinese Term | English Translation | Code Reference |
| :--- | :--- | :--- |
| **剧情推演** | Plot Deduction / Next Outline | `NextOutlineService` |
| **知识库 / 世界观** | Knowledge Base / Codex | `KnowledgeService` |
| **灵感对话** | Inspiration Chat / AI Chat | `AIChatController` |
| **大纲** | Outline | `Novel.outline` |
| **正文** | Main Text / Content | `SceneContent.content` |
| **分卷** | Volume / Act | `Act` |

**Sources:** [.cursor/rules/gloalrule.mdc:52-56](), [.cursor/rules/frontbackapiguide.mdc:109-113]()

---

## 5. Key Class & File References

### Backend (Spring Boot)
*   **`AiNovelServerApplication`**: The main entry point for the backend service. [[AINovalServer/src/main/java/com/ainovel/server/AiNovelServerApplication.java:1-15]]()
*   **`application.yml`**: The central configuration file for database connections, AI API keys, and server settings. [[AINovalServer/src/main/resources/application.yml:1-50]]()
*   **`SecurityConfig`**: Defines JWT authentication and endpoint permissions. [[AINovalServer/src/main/java/com/ainovel/server/config/SecurityConfig.java:1-40]]()

### Frontend (Flutter)
*   **`AppConfig`**: Holds global configuration like `apiBaseUrl`. [[AINoval/lib/config/app_config.dart:1-20]]()
*   **`ApiClient`**: The base wrapper for all HTTP communications, handling JWT headers and error interception. [[AINoval/lib/services/api_client.dart:1-100]]()
*   **`EditorScreen`**: The complex widget responsible for the main writing interface. [[AINoval/lib/screens/editor/editor_screen.dart:1-50]]()

**Sources:** [.cursor/rules/backend_structure.mdc:8-21](), [.cursor/rules/frontend_structure.mdc:8-19]()