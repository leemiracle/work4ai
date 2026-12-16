<!-- source: DeepWiki mcp.deepwiki.com · repo Deng-m1/MaliangAINovalWriter · page 1 Overview · fetched 2026-11-12 -->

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

