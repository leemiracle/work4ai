<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 8 Workspace System · fetched 2026-11-16 -->

# Workspace System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/ChangeWarning/index.jsx](frontend/src/components/ChangeWarning/index.jsx)
- [frontend/src/models/workspace.js](frontend/src/models/workspace.js)
- [server/endpoints/chat.js](server/endpoints/chat.js)
- [server/endpoints/workspaces.js](server/endpoints/workspaces.js)
- [server/models/documents.js](server/models/documents.js)
- [server/models/telemetry.js](server/models/telemetry.js)
- [server/models/vectors.js](server/models/vectors.js)
- [server/models/workspaceUsers.js](server/models/workspaceUsers.js)
- [server/utils/database/index.js](server/utils/database/index.js)

</details>



A **workspace** is the central organizational unit in AnythingLLM. Each workspace serves as an isolated environment where documents are embedded, chats occur, and settings are configured independently. Workspaces act as namespaces for both vector database storage and chat history, enabling multiple distinct knowledge bases within a single AnythingLLM instance.

This page provides a high-level overview of the workspace architecture. For specific details on implementation, see the child pages:
- [Workspace Model and Configuration](#8.1) — Detailed model fields, validation logic, and chat settings.
- [Document Management](#8.2) — How documents are associated, pinned, and synchronized within workspaces.
- [Thread System](#8.3) — Managing multiple conversation threads within a single workspace.

---

## Workspace Architecture Overview

The workspace system bridges the gap between raw document data and the LLM chat interface. It manages the lifecycle of a "contextual space," including its configuration, the documents it contains, and the history of interactions within it.

### Core Entity Relationships

The `workspaces` table in the database is the anchor for several related entities. The following diagram illustrates how the workspace model connects to other functional areas of the system using internal code identifiers.

```mermaid
graph TD
    subgraph "Workspace Core [server/models/workspace.js]"
        WS["workspaces<br/>(prisma model)"]
    end
    
    subgraph "Knowledge Base [server/models/documents.js]"
        WD["workspace_documents<br/>(prisma model)"]
        DV["document_vectors<br/>(prisma model)"]
    end
    
    subgraph "Conversations [server/models/workspaceChats.js]"
        WC["workspace_chats<br/>(prisma model)"]
        WT["workspace_threads<br/>(prisma model)"]
    end
    
    subgraph "Access Control [server/models/workspaceUsers.js]"
        WU["workspace_users<br/>(prisma model)"]
    end

    WS ---|"1:N"| WD
    WD ---|"1:N"| DV
    WS ---|"1:N"| WC
    WS ---|"1:N"| WT
    WS ---|"1:N"| WU
```

**Sources:** [server/prisma/schema.prisma:121-152](), [server/models/workspace.js:35-59](), [server/models/documents.js:9-37](), [server/models/workspaceChats.js:4-31]()

---

## Key System Components

### 1. Workspace Configuration and Validation
Workspaces allow for granular control over LLM behavior. Settings such as `openAiTemp`, `openAiHistory`, and `similarityThreshold` are validated by the `Workspace.validateFields` logic before being persisted via `Workspace.update`. This ensures that every workspace can have a unique "personality" or retrieval strictness.

For details, see [Workspace Model and Configuration](#8.1).

**Sources:** [server/models/workspace.js:61-146](), [server/models/workspace.js:178-190](), [server/endpoints/workspaces.js:81-108]()

### 2. Context Assembly and RAG
When a chat is initiated via `streamChatWithWorkspace`, the system assembles context from primary sources within the workspace:
- **Pinned Documents:** Files marked as `pinned` in `workspace_documents` are prioritized in the context window by `DocumentManager.pinnedDocs`.
- **Vector Search:** Relevant chunks retrieved from the `VectorDb` using the workspace's `slug` as a namespace via `VectorDb.performSimilaritySearch`.
- **Workspace Parsed Files:** Ephemeral context files retrieved via `WorkspaceParsedFiles.getContextFiles`.

**Sources:** [server/utils/chats/stream.js:19-70](), [server/utils/chats/stream.js:149-164](), [server/utils/chats/stream.js:167-182](), [server/utils/chats/stream.js:184-199]()

### 3. Threaded Conversations
Workspaces support multiple independent conversation "threads" via the `WorkspaceThread` model. This allows users to maintain different lines of inquiry within the same knowledge base without history overlap. Threads can also be automatically renamed based on content via `WorkspaceThread.autoRenameThread` during the streaming chat process.

For details, see [Thread System](#8.3).

**Sources:** [server/prisma/schema.prisma:154-168](), [server/endpoints/chat.js:106-210](), [server/endpoints/chat.js:160-174]()

---

## Workspace Lifecycle Flow

The following diagram traces the path from workspace creation to active chat, showing the interaction between frontend models and backend controllers.

```mermaid
sequenceDiagram
    participant FE as Frontend [frontend/src/models/workspace.js]
    participant BE as Server [server/endpoints/workspaces.js]
    participant MD as Model [server/models/workspace.js]
    participant DB as SQLite [server/utils/prisma.js]

    Note over FE, DB: Workspace Creation
    FE->>BE: POST /workspace/new
    BE->>MD: Workspace.new(name, creatorId)
    MD->>DB: prisma.workspaces.create()
    BE->>BE: Telemetry.sendTelemetry("workspace_created")
    DB-->>FE: { workspace, message }

    Note over FE, DB: Chat Interaction
    FE->>BE: POST /workspace/:slug/stream-chat
    BE->>BE: streamChatWithWorkspace()
    BE->>BE: EventLogs.logEvent("sent_chat")
    BE-->>FE: SSE Stream (onmessage)
```

**Sources:** [server/endpoints/workspaces.js:44-78](), [server/endpoints/chat.js:24-103](), [frontend/src/models/workspace.js:161-213](), [server/utils/chats/stream.js:19-55]()

---

## Management API

The system provides a robust set of endpoints for managing workspaces programmatically. These are primarily defined in `server/endpoints/workspaces.js`.

| Action | Endpoint | Controller Logic |
| :--- | :--- | :--- |
| **Create** | `POST /workspace/new` | `Workspace.new` generates unique slug and logs `workspace_created` [server/endpoints/workspaces.js:44-78]() |
| **Update** | `POST /workspace/:slug/update` | `Workspace.update` modifies workspace-specific settings [server/endpoints/workspaces.js:80-108]() |
| **Upload** | `POST /workspace/:slug/upload` | `CollectorApi.processDocument` ingests files for the workspace [server/endpoints/workspaces.js:110-177]() |
| **Embed** | `POST /workspace/:slug/update-embeddings` | `Document.addDocuments` triggers vectorization and `workspace_documents` storage [server/models/documents.js:83-202]() |
| **Thread Chat** | `POST /workspace/:slug/thread/:tSlug/stream-chat` | Scopes chat to a specific `workspace_threads` record [server/endpoints/chat.js:106-210]() |

**Sources:** [server/endpoints/workspaces.js:1-180](), [server/endpoints/chat.js:1-212](), [server/models/documents.js:83-202]()

---

