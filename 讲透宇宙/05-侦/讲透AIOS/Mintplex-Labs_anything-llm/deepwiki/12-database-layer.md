<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 12 Database Layer · fetched 2026-11-16 -->

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/__tests__/models/workspace.test.js](server/__tests__/models/workspace.test.js)
- [server/__tests__/utils/chats/embed.test.js](server/__tests__/utils/chats/embed.test.js)
- [server/models/workspace.js](server/models/workspace.js)
- [server/models/workspaceChats.js](server/models/workspaceChats.js)
- [server/prisma/schema.prisma](server/prisma/schema.prisma)
- [server/utils/chats/embed.js](server/utils/chats/embed.js)
- [server/utils/chats/index.js](server/utils/chats/index.js)
- [server/utils/chats/openaiCompatible.js](server/utils/chats/openaiCompatible.js)
- [server/utils/chats/stream.js](server/utils/chats/stream.js)
- [server/utils/telegramBot/chat/stream.js](server/utils/telegramBot/chat/stream.js)

</details>



This section provides an overview of AnythingLLM's database layer, which is built upon **Prisma ORM**. By default, the application uses a local **SQLite** database located at `storage/anythingllm.db`, but it is designed to be compatible with **PostgreSQL** for production deployments [server/prisma/schema.prisma:13-16]().

This page offers a high-level introduction to the database schema, key entities, and the data access patterns. For detailed information on the Prisma schema, migrations, and individual table definitions, refer to [Prisma Schema and Migrations](#12.1). For an in-depth look at the data access layer and model conventions, see [Model Layer and Data Access](#12.2).

## Data Model Overview

The database schema is designed to support core functionalities such as multi-tenancy (workspaces), user management, background job scheduling, and long-term memory for AI interactions.

### Core Entities Relationship
The following diagram illustrates how high-level system concepts map to specific database models defined in `schema.prisma`.

**System Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Account"]
        Workspace["Chat Workspace"]
        Document["Uploaded File"]
        Chat["Conversation"]
        Thread["Sub-conversation"]
        Memory["Long-term Memory"]
    end

    subgraph "Code Entity Space (Prisma Models)"
        users["model users"]
        workspaces["model workspaces"]
        workspace_documents["model workspace_documents"]
        workspace_chats["model workspace_chats"]
        workspace_threads["model workspace_threads"]
        memories["model memories"]
    end

    User --> users
    Workspace --> workspaces
    Document --> workspace_documents
    Chat --> workspace_chats
    Thread --> workspace_threads
    Memory --> memories

    users -- "has access via" --> workspace_users
    workspaces -- "contains" --> workspace_documents
    workspaces -- "has many" --> workspace_threads
    workspace_threads -- "contains" --> workspace_chats
    workspaces -- "scoped" --> memories
```
Sources: [server/prisma/schema.prisma:61-90](), [server/prisma/schema.prisma:121-152](), [server/prisma/schema.prisma:154-168](), [server/prisma/schema.prisma:181-205](), [server/prisma/schema.prisma:350-363]()

---

## Key Table Definitions

### 1. Workspaces (`workspaces`)
Workspaces are the primary organizational unit in AnythingLLM. They encapsulate configurations for LLM selection, Retrieval-Augmented Generation (RAG) parameters (e.g., `topN`, `similarityThreshold`), and custom system prompts [server/prisma/schema.prisma:121-152](). Each workspace has a unique `slug` for identification and is linked to various other entities like documents and chat history. For details, see [Prisma Schema and Migrations](#12.1).

| Field | Type | Description |
| :--- | :--- | :--- |
| `slug` | String | Unique identifier used in URLs and as a namespace in Vector DBs [server/models/workspace.js:20-20](). |
| `openAiPrompt` | String | The system instruction (System Prompt) for the LLM [server/models/workspace.js:48-48](). |
| `similarityThreshold` | Float | Minimum score for a vector chunk to be included in context [server/models/workspace.js:81-88](). |
| `chatProvider` | String | Specific LLM provider override for this workspace [server/models/workspace.js:101-104](). |
| `vectorSearchMode` | String | Either `default` or `rerank` for advanced retrieval [server/models/workspace.js:125-133](). |

Sources: [server/prisma/schema.prisma:121-152](), [server/models/workspace.js:35-59]()

### 2. Users (`users`)
The `users` table stores account information, including bcrypt-hashed passwords, user roles, and global usage limits. It supports multi-user environments with different access levels [server/prisma/schema.prisma:61-90](). For details, see [Prisma Schema and Migrations](#12.1).

| Field | Type | Description |
| :--- | :--- | :--- |
| `role` | String | `admin`, `manager`, or `default` [server/prisma/schema.prisma:66](). |
| `dailyMessageLimit` | Int | Max chats allowed per 24h in multi-user mode [server/endpoints/chat.js:50-57](). |
| `suspended` | Int | Flag to revoke access (0=active, 1=suspended) [server/prisma/schema.prisma:67](). |

Sources: [server/prisma/schema.prisma:61-90](), [server/endpoints/chat.js:50-60]()

### 3. Documents and Vectors
Document management involves two key tables: `workspace_documents` and `document_vectors`. `workspace_documents` tracks metadata and UI state (e.g., `pinned`, `watched` status) for files linked to a workspace, while `document_vectors` maps these documents to their corresponding vector embeddings stored in an external Vector Database [server/models/documents.js:137-141](). For details, see [Prisma Schema and Migrations](#12.1).

*   **`workspace_documents`**: Links a file to a workspace. Tracks if a document is `pinned` (always included in context) or `watched` (synced via background jobs) [server/prisma/schema.prisma:27-40]().
*   **`document_vectors`**: A mapping table that links a `docId` to specific `vectorId` entries in the external Vector DB [server/prisma/schema.prisma:113-119]().

Sources: [server/models/documents.js:119-127](), [server/prisma/schema.prisma:27-40](), [server/prisma/schema.prisma:113-119]()

---

## Chat and Thread Persistence

AnythingLLM supports complex conversation branching through **Threads**, allowing users to manage distinct conversation flows within a single workspace.

**Chat Data Flow Diagram**
```mermaid
sequenceDiagram
    participant FE as Frontend (WorkspaceChat)
    participant API as Server API (chatEndpoints)
    participant DB as SQLite (workspace_chats)
    participant VDB as Vector Database

    FE->>API: POST /workspace/:slug/stream-chat [server/endpoints/chat.js:24]
    API->>VDB: performSimilaritySearch [server/utils/chats/stream.js:186]
    VDB-->>API: context chunks
    API->>API: streamChatWithWorkspace [server/utils/chats/stream.js:19]
    API->>DB: WorkspaceChats.new() [server/models/workspaceChats.js:5]
    API-->>FE: SSE Stream (textResponseChunk) [server/utils/chats/stream.js:235]
```
Sources: [server/endpoints/chat.js:24-103](), [server/utils/chats/stream.js:19-240](), [server/models/workspaceChats.js:5-31]()

### Workspace Chats (`workspace_chats`)
Each entry in `workspace_chats` represents a single turn in a conversation. It stores the user's `prompt`, the LLM's `response` (including text, citations, and metrics as a JSON string), and an `include` flag that determines if the message should be part of the short-term memory for subsequent turns [server/models/workspaceChats.js:1-25](). For details, see [Prisma Schema and Migrations](#12.1).

### Workspace Threads (`workspace_threads`)
The `workspace_threads` table enables users to isolate conversations within the same workspace. Threads are linked to a `workspace_id` and an optional `user_id` [server/prisma/schema.prisma:158-159](). The system can automatically rename threads based on the initial message for better organization [server/endpoints/chat.js:160-174](). For details, see [Prisma Schema and Migrations](#12.1).

Sources: [server/prisma/schema.prisma:154-168](), [server/models/workspaceChats.js:1-25]()

---

## Specialized Tables

### Memories (`memories`)
The `memories` table stores extracted insights from conversations for long-term persistence. These memories can be global or scoped to a specific workspace and user, enhancing the LLM's ability to recall past interactions [server/prisma/schema.prisma:350-363](). For details, see [Prisma Schema and Migrations](#12.1).

*   `content`: The text of the memory [server/prisma/schema.prisma:354]().
*   `userId`: The user who "owns" the memory [server/prisma/schema.prisma:355]().
*   `workspaceId`: Optional scope for the memory [server/prisma/schema.prisma:356]().

### Model Routers (`model_routers` & `model_router_rules`)
These tables manage the dynamic routing of LLM requests. `model_routers` defines the default model and overall router behavior, while `model_router_rules` contains the logic (e.g., regex patterns or LLM classification) for when to route a request to a specific alternative model [server/prisma/schema.prisma:309-335](). For details, see [Prisma Schema and Migrations](#12.1).

### Scheduled Jobs (`scheduled_jobs`)
The `scheduled_jobs` table tracks background tasks such as document syncing, memory extraction, and other automated processes. Each job has a `cron` schedule and records its `last_run` timestamp [server/prisma/schema.prisma:273-286](). For details, see [Prisma Schema and Migrations](#12.1).

Sources: [server/prisma/schema.prisma:273-363](), [server/utils/chats/index.js:102-116]()

---

## System Configuration (`system_settings`)

The `system_settings` table functions as a key-value store for global application configurations that persist across restarts. It complements environment variables by providing a dynamic way to manage system-wide settings [server/prisma/schema.prisma:53-59]().

Key labels include:
*   `telemetry_id`: Unique anonymous ID for usage statistics [server/models/telemetry.js:13-14]().
*   `sane_system_prompt`: The default fallback system prompt for all new workspaces [server/models/workspace.js:37]().

Sources: [server/prisma/schema.prisma:53-59](), [server/models/telemetry.js:13-15](), [server/models/workspace.js:37-37]()

---

