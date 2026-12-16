<!-- source: DeepWiki mcp.deepwiki.com · repo Deng-m1/MaliangAINovalWriter · page 4 Core Features · fetched 2026-11-12 -->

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

