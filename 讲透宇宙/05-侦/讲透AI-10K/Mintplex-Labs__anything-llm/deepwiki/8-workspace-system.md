<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 8 Workspace System · fetched 2026-11-19 -->

# Workspace System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/ChangeWarning/index.jsx](frontend/src/components/ChangeWarning/index.jsx)
- [frontend/src/models/workspace.js](frontend/src/models/workspace.js)
- [frontend/src/models/workspaceThread.js](frontend/src/models/workspaceThread.js)
- [server/endpoints/chat.js](server/endpoints/chat.js)
- [server/endpoints/workspaceThreads.js](server/endpoints/workspaceThreads.js)
- [server/endpoints/workspaces.js](server/endpoints/workspaces.js)
- [server/models/documents.js](server/models/documents.js)
- [server/models/telemetry.js](server/models/telemetry.js)
- [server/models/vectors.js](server/models/vectors.js)
- [server/models/workspaceUsers.js](server/models/workspaceUsers.js)
- [server/utils/database/index.js](server/utils/database/index.js)

</details>



A **workspace** is the central organizational unit in AnythingLLM. Each workspace serves as an isolated environment where documents are embedded, chats occur, and settings are configured independently. Workspaces act as namespaces for both vector database storage and chat history, enabling multiple distinct knowledge bases within a single AnythingLLM instance.

This page provides a high-level overview of the workspace architecture. For specific details on implementation, see the child pages:
- [Workspace Model and Configuration](#8.1) — Detailed model fields, validation logic, appearance, vector DB settings, and prompt history.
- [Document Management](#8.2) — How documents are associated, pinned, watched, browsed, and managed via CRUD operations.
- [Thread System](#8.3) — Managing multiple conversation threads, thread-scoped history, parsed files, and thread forking within a workspace.

---

## Workspace Architecture Overview

The workspace system bridges the gap between raw document data and the LLM chat interface. It manages the lifecycle of a contextual space, including its configuration, the documents it contains, and the history of interactions within it.

### Core Entity Relationships

The `workspaces` table in the database acts as the anchor for several related entities. The following diagram illustrates how the workspace model connects to other functional areas of the system using internal code identifiers.

```mermaid
graph TD
    subgraph "Workspace Core [server/models/workspace.js]"
        WS["workspaces"]
    end
    
    subgraph "Knowledge Base [server/models/documents.js]"
        WD["workspace_documents"]
        DV["document_vectors"]
    end
    
    subgraph "Conversations [server/models/workspaceChats.js]"
        WC["workspace_chats"]
        WT["workspace_threads"]
    end
    
    subgraph "Access Control [server/models/workspaceUsers.js]"
        WU["workspace_users"]
    end

    WS ---|"1:N"| WD
    WD ---|"1:N"| DV
    WS ---|"1:N"| WC
    WS ---|"1:N"| WT
    WS ---|"1:N"| WU
```

Sources: [server/prisma/schema.prisma:121-152](), [server/models/workspace.js:35-59](), [server/models/documents.js:9-37](), [server/models/workspaceChats.js:4-31]()

---

## Key System Components

### 1. Workspace Configuration and Validation
Workspaces allow for granular control over LLM behavior, chat settings, and prompt history. Fields like temperature, history counts, and similarity thresholds are managed per workspace. 

For details, see [Workspace Model and Configuration](#8.1).

Sources: [server/models/workspace.js:61-146](), [server/endpoints/workspaces.js:80-118]()

### 2. Document Management
Workspaces ingest files and links, organizing them into a document index. Documents can be pinned, watched for changes, or managed via the document browser UI.

For details, see [Document Management](#8.2).

Sources: [server/models/documents.js:85-220](), [server/endpoints/workspaces.js:120-192]()

### 3. Thread System
Workspaces support multiple independent conversation "threads" via the `WorkspaceThread` model. This allows users to maintain different lines of inquiry within the same knowledge base without history overlap. 

For details, see [Thread System](#8.3).

Sources: [server/prisma/schema.prisma:154-168](), [server/endpoints/workspaceThreads.js:27-64]()

---

## Workspace Lifecycle Flow

The following diagram traces the path from workspace creation to active chat, illustrating interaction between frontend models and backend endpoints.

```mermaid
sequenceDiagram
    participant FE as "frontend/src/models/workspace.js"
    participant BE as "server/endpoints/workspaces.js"
    participant MD as "server/models/workspace.js"
    participant DB as "server/utils/prisma.js"

    Note over FE, DB: "Workspace Creation"
    FE->>BE: "POST /workspace/new"
    BE->>MD: "Workspace.new(name, user?.id)"
    MD->>DB: "prisma.workspaces.create()"
    BE->>BE: "Telemetry.sendTelemetry('workspace_created')"
    DB-->>FE: "{ workspace, message }"

    Note over FE, DB: "Chat Interaction"
    FE->>BE: "POST /workspace/:slug/stream-chat"
    BE->>BE: "streamChatWithWorkspace()"
    BE->>BE: "EventLogs.logEvent('sent_chat')"
    BE-->>FE: "SSE Stream (onmessage)"
```

Sources: [server/endpoints/workspaces.js:54-88](), [server/endpoints/chat.js:23-108](), [frontend/src/models/workspace.js:13-25](), [frontend/src/models/workspace.js:164-208]()

---

## Management API

The system provides a robust set of endpoints for managing workspaces programmatically, defined in `server/endpoints/workspaces.js` and `server/endpoints/workspaceThreads.js`.

| Action | Endpoint | Controller Logic |
| :--- | :--- | :--- |
| **Create** | `POST /workspace/new` | `Workspace.new` generates a unique slug and logs telemetry [server/endpoints/workspaces.js:54-88]() |
| **Update** | `POST /workspace/:slug/update` | `Workspace.update` modifies workspace-specific configurations [server/endpoints/workspaces.js:90-118]() |
| **Upload** | `POST /workspace/:slug/upload` | `CollectorApi.processDocument` ingests files for the workspace [server/endpoints/workspaces.js:120-188]() |
| **Embed** | `POST /workspace/:slug/update-embeddings` | `Document.addDocuments` triggers vectorization and record creation [server/models/documents.js:85-220]() |
| **Thread Chat** | `POST /workspace/:slug/thread/:threadSlug/stream-chat` | Scopes chat to a specific `workspace_threads` record [server/endpoints/chat.js:110-185]() |

Sources: [server/endpoints/workspaces.js:1-192](), [server/endpoints/chat.js:23-185](), [server/models/documents.js:85-220]()

---

