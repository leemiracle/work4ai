<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 21 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/open_webui/config.py](backend/open_webui/config.py)
- [backend/open_webui/env.py](backend/open_webui/env.py)
- [backend/open_webui/main.py](backend/open_webui/main.py)
- [backend/open_webui/models/auths.py](backend/open_webui/models/auths.py)
- [backend/open_webui/models/oauth_sessions.py](backend/open_webui/models/oauth_sessions.py)
- [backend/open_webui/models/users.py](backend/open_webui/models/users.py)
- [backend/open_webui/retrieval/loaders/datalab_marker.py](backend/open_webui/retrieval/loaders/datalab_marker.py)
- [backend/open_webui/retrieval/loaders/external_document.py](backend/open_webui/retrieval/loaders/external_document.py)
- [backend/open_webui/retrieval/loaders/main.py](backend/open_webui/retrieval/loaders/main.py)
- [backend/open_webui/retrieval/loaders/mineru.py](backend/open_webui/retrieval/loaders/mineru.py)
- [backend/open_webui/retrieval/loaders/mistral.py](backend/open_webui/retrieval/loaders/mistral.py)
- [backend/open_webui/retrieval/utils.py](backend/open_webui/retrieval/utils.py)
- [backend/open_webui/retrieval/web/firecrawl.py](backend/open_webui/retrieval/web/firecrawl.py)
- [backend/open_webui/retrieval/web/main.py](backend/open_webui/retrieval/web/main.py)
- [backend/open_webui/retrieval/web/utils.py](backend/open_webui/retrieval/web/utils.py)
- [backend/open_webui/routers/auths.py](backend/open_webui/routers/auths.py)
- [backend/open_webui/routers/retrieval.py](backend/open_webui/routers/retrieval.py)
- [backend/open_webui/utils/auth.py](backend/open_webui/utils/auth.py)
- [backend/open_webui/utils/middleware.py](backend/open_webui/utils/middleware.py)
- [backend/open_webui/utils/oauth.py](backend/open_webui/utils/oauth.py)
- [backend/open_webui/utils/webhook.py](backend/open_webui/utils/webhook.py)
- [src/lib/apis/retrieval/index.ts](src/lib/apis/retrieval/index.ts)
- [src/lib/components/admin/Settings/Documents.svelte](src/lib/components/admin/Settings/Documents.svelte)
- [src/lib/components/chat/Chat.svelte](src/lib/components/chat/Chat.svelte)
- [src/lib/components/chat/ChatPlaceholder.svelte](src/lib/components/chat/ChatPlaceholder.svelte)
- [src/lib/components/chat/MessageInput.svelte](src/lib/components/chat/MessageInput.svelte)
- [src/lib/components/chat/Placeholder.svelte](src/lib/components/chat/Placeholder.svelte)
- [src/lib/components/chat/Suggestions.svelte](src/lib/components/chat/Suggestions.svelte)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used within the Open WebUI project. It serves as a technical reference for onboarding engineers to understand the underlying implementation, data flow, and key components.

---

## Core Domain Concepts

### PersistentConfig
A configuration synchronization system that bridges environment variables, database settings, and in-memory application state. It allows settings to be defined via environment variables but overridden and persisted via the database at runtime without requiring a server restart.

- **Implementation:** Managed through the `Config` model in `backend/open_webui/models/config.py` and seeded during application startup in `backend/open_webui/config.py`.
- **Data Flow:** On startup, the system seeds default values into the database by calling `seed_registered_defaults()`. Legacy configuration files (`config.json`) are imported once on first run for migration [backend/open_webui/config.py:43-93]().
- **Persistence:** Settings are stored in the database and can be accessed and updated dynamically by the UI through the `configs` router.

#### Config Synchronization Flow

```mermaid
graph TD
  subgraph Storage_Layer
    ENV_VAR["EnvironmentVariables(defaults)"] --> Config_Model["ConfigModel(DB&Cache)"]
    config_json_legacy["Legacyconfig.json"] --> Config_Model
    SQL_DB["SQLDatabase"] --> Config_Model
  end

  subgraph Application_Logic
    Config_Model --> Runtime_State["RuntimeConfigState"]
    Admin_UI["AdminUI(configsrouter)"] --> Config_Model
    Runtime_State --> Middleware_Logic["MiddlewareandAppLogic"]
  end
```

Sources: [backend/open_webui/config.py:43-47](), [backend/open_webui/config.py:86-93](), [backend/open_webui/models/config.py:37-37](), [backend/open_webui/main.py:160-161]()

---

### Message History Tree
Open WebUI organizes conversation messages in a tree structure supporting branching conversations and multiple model responses per message.

- **Structure:** Each message contains a `parentId` and a list of `childrenIds` enabling hierarchical threading and multiple reply branches.
- **Conversion:** Frontend utility `convertMessagesToHistory` converts flat messages arrays (from backend API) into this tree format for efficient UI rendering [src/lib/utils/index.ts:58-63]().
- **Orchestration:** The main chat UI component (`Chat.svelte`) manages and navigates this message tree [src/lib/components/chat/Chat.svelte:56-67]().

#### Message Tree Data Model Example

| Field         | Description                                                |
|---------------|------------------------------------------------------------|
| `id`          | Unique message identifier                                  |
| `parentId`    | ID of the parent message; `null` if root                   |
| `childrenIds` | List of child message IDs (multiple replies / branches)    |
| `content`     | Message text/content                                       |
| `done`        | Completion status flag                                     |

#### Conversion Pipeline

```mermaid
flowchart LR
  MessagesArray["Flatmessagesarray(API)"] -->|convertMessagesToHistory| MessageHistoryTree["MessageHistoryObject"]
  MessageHistoryTree -->|Usedby| ChatComponent["Chat.svelte"]
```

Sources: [src/lib/utils/index.ts:58-63](), [src/lib/components/chat/Chat.svelte:56-67]()

---

### Temporary Chat
A chat session that is not saved to the user's history. Messages in a temporary chat are not persisted, providing a way to have ephemeral conversations.

- **Activation:** Users can initiate a temporary chat, or it can be set as the default behavior in user settings [backend/open_webui/models/users.py:107-107]().
- **Identification:** Temporary chats are identified by a specific format of `chatId`.
- **UI Indication:** The UI displays a "Temporary Chat" label to indicate its ephemeral nature.

Sources: [backend/open_webui/models/users.py:107-107]()

---

## Technical Terms & Jargon

### Inlet & Outlet Filters
Middleware pipeline components for transforming AI chat requests and responses.

- **Inlet Filters:** Modify or enrich the request body before sending it to AI models (e.g., prompt enrichment, safety checks) [backend/open_webui/routers/pipelines.py:66-67]().
- **Outlet Filters:** Post-process AI model responses before delivering them to the user (e.g., sanitize output, add metadata) [backend/open_webui/routers/pipelines.py:68-68]().
- **Execution:** Applied in the middleware chain within `backend/open_webui/utils/middleware.py` [backend/open_webui/utils/middleware.py:66-67]().

Sources: [backend/open_webui/utils/middleware.py:66-67](), [backend/open_webui/routers/pipelines.py:66-68]()

---

### Valves
Parameter configurations scoped to specific tools, functions, or filters. Unlike global settings, valves allow fine-grained control for individual integration instances.

- **Management:** Frontend UI via `ValvesModal.svelte` [src/lib/components/chat/MessageInput.svelte:116-116]().
- **Code Control:** Backend logic for valves is implemented in `backend/open_webui/utils/tools.py` [backend/open_webui/utils/tools.py:138-194]().

Sources: [src/lib/components/chat/MessageInput.svelte:116-116](), [backend/open_webui/utils/tools.py:138-194]()

---

### RAG (Retrieval Augmented Generation)
A system designed to enhance AI responses by augmenting prompts with relevant information retrieved from external document collections.

- **Embedding Function (EF):** Encodes text chunks into vectors for similarity search [backend/open_webui/routers/retrieval.py:143-163]().
- **Reranking Function (RF):** Reorders search results based on advanced relevance metrics [backend/open_webui/routers/retrieval.py:166-185]().
- **Hybrid Search:** Combines vector similarity with classic keyword-based BM25 ranking [backend/open_webui/retrieval/utils.py:67-74]().

#### RAG Component Flow

```mermaid
flowchart LR
  DocumentIngestion["Documents"] -->|Chunking&Embeddings| VectorDB["VectorDatabase"]
  Query["UserQuery"] --> EmbeddingFunc["EmbeddingFunc(EF)"]
  Query -->|Retrieve| VectorDB
  RetrievedDocs --> RerankingFunc["RerankingFunc(RF)"]
  RerankedDocs --> AIModel["LLMpromptcontext"]
```

Sources: [backend/open_webui/routers/retrieval.py:143-163](), [backend/open_webui/routers/retrieval.py:166-185](), [backend/open_webui/retrieval/utils.py:67-74]()

---

### Sub-agents
A feature allowing the primary AI model to delegate specific tasks or queries to secondary background agents specialized in certain functions.

- **Activation:** Controlled by environment flags like `ENABLE_PLUGINS` and associated tool execution middleware [backend/open_webui/main.py:91-92]().
- **Implementation:** The tool execution system supports sub-agent delegation, asynchronously injecting tool call results into the chat context [backend/open_webui/tools/builtin.py:54-56]().

Sources: [backend/open_webui/main.py:91-92](), [backend/open_webui/tools/builtin.py:54-56]()

---

## System Component Mapping

This diagram bridges natural language concepts from the UI and system features to their concrete code implementations, aiding engineers in associating responsibility with code entities.

```mermaid
graph LR
  subgraph Natural_Language_Space
    Chat_Session["ChatSession"]
    AI_Model["AIModel"]
    Knowledge_Base["KnowledgeBase"]
    User_Authentication["UserAuthentication"]
    Tool_Execution["ToolExecution"]
  end

  subgraph Code_Entity_Space
    Chat_Session -->|Orchestrated_by| Chat_svelte["src/lib/components/chat/Chat.svelte"]
    Chat_Session -->|Persistence| Chats_Model["backend/open_webui/models/chats.py"]

    AI_Model -->|API_Route| OpenAI_Router["backend/open_webui/routers/openai.py"]
    AI_Model -->|Management| Models_Model["backend/open_webui/models/models.py"]

    Knowledge_Base -->|Retrieval_Logic| Retrieval_Router["backend/open_webui/routers/retrieval.py"]
    Knowledge_Base -->|Vector_DB_Client| ASYNC_VECTOR_DB_CLIENT["backend/open_webui/retrieval/vector/async_client.py"]

    User_Authentication -->|Middleware| Auth_Middleware["backend/open_webui/utils/auth.py"]
    User_Authentication -->|Logic| Auths_Router["backend/open_webui/routers/auths.py"]
    User_Authentication -->|OAuth_Logic| OAuth_Utils["backend/open_webui/utils/oauth.py"]

    Tool_Execution -->|Builtin_Tools| Builtin_Tools_Module["backend/open_webui/tools/builtin.py"]
    Tool_Execution -->|Tool_Utils| Tools_Utils_Module["backend/open_webui/utils/tools.py"]
    Tool_Execution -->|Middleware_Integration| Middleware_Tool_Execution["backend/open_webui/utils/middleware.py"]
  end
```

Sources: [src/lib/components/chat/Chat.svelte:1-120](), [backend/open_webui/routers/openai.py:1-1](), [backend/open_webui/models/models.py:1-1](), [backend/open_webui/routers/retrieval.py:1-1](), [backend/open_webui/retrieval/vector/async_client.py:1-1](), [backend/open_webui/utils/auth.py:1-1](), [backend/open_webui/routers/auths.py:1-1](), [backend/open_webui/utils/oauth.py:1-1](), [backend/open_webui/tools/builtin.py:1-1](), [backend/open_webui/utils/tools.py:1-1](), [backend/open_webui/utils/middleware.py:1-1]()

---

## Key Abbreviations

| Abbreviation | Full Term                   | Description                                            | Code Pointer                       |
|--------------|----------------------------|--------------------------------------------------------|----------------------------------|
| **TTS**      | Text-to-Speech             | Converts AI responses to speech audio using workers.   | [src/lib/components/chat/MessageInput.svelte:49-50]() |
| **STT**      | Speech-to-Text             | Converts user voice input to text.                      | [backend/open_webui/main.py:154-154]()       |
| **MCP**      | Model Context Protocol     | Protocol to connect models with external tool servers. | [backend/open_webui/utils/tools.py:119-119]()       |
| **RAG**      | Retrieval Augmented Generation | Augments prompts with retrieved document context.   | [backend/open_webui/routers/retrieval.py:38-46]()     |
| **BM25**     | Best Matching 25           | Keyword-based ranking function used in hybrid retrieval.| [backend/open_webui/retrieval/utils.py:67-74]()       |
| **RBAC**     | Role-Based Access Control  | System for managing user permissions based on roles.   | [backend/open_webui/utils/access_control.py:1-1]() |

Sources: [src/lib/components/chat/MessageInput.svelte:49-50](), [backend/open_webui/main.py:154-154](), [backend/open_webui/utils/tools.py:119-119](), [backend/open_webui/routers/retrieval.py:38-46](), [backend/open_webui/retrieval/utils.py:67-74]()

---

## Backend Middleware Pipeline

This pipeline outlines the processing stages a chat request undergoes from API endpoint to AI model and back, including tool executions and filters.

```mermaid
sequenceDiagram
  participant API as "FastAPI(main.py)"
  participant MW as "Middleware(middleware.py)"
  participant TC as "Tool&MCPSystem"
  participant LLM as "LLMProviders(OpenAI,Ollama)"

  API->>MW: process_chat_payload(request)
  MW->>MW: apply_pipeline_inlet_filters()
  MW->>TC: Load tools (get_tools, MCPClient)
  TC-->>MW: Tool definitions
  MW->>LLM: generate_chat_completion()
  LLM-->>MW: stream responses + tool calls
  alt Tool call detected
    MW->>TC: execute_tool (builtin or external)
    TC-->>MW: tool results
    MW->>LLM: re-invoke/op update with tool results
  end
  MW->>MW: apply_pipeline_outlet_filters()
  MW-->>API: stream response to client
```

Sources: [backend/open_webui/main.py:17-24](), [backend/open_webui/utils/middleware.py:58-68](), [backend/open_webui/utils/tools.py:148-155]()

---

## Dependency Categories

Open WebUI relies on multiple third-party libraries underpinning its functionality:

- **Web Framework:** FastAPI (backend) — robust REST API and WebSocket support [backend/open_webui/main.py:17-24]().
- **Frontend:** SvelteKit for reactive UI components and routing [src/lib/components/chat/Chat.svelte:16-17]().
- **Database/ORM:** SQLAlchemy with Alembic for schema migrations and async DB access [backend/open_webui/config.py:63-78]().
- **Real-time:** Socket.IO for realtime chat streaming and collaboration [backend/open_webui/main.py:194-204]().
- **Markdown:** `marked` parses markdown, and `DOMPurify` sanitizes HTML in message rendering [src/lib/components/chat/MessageInput.svelte:10-13]().

Sources: [backend/open_webui/main.py:17-24](), [src/lib/components/chat/Chat.svelte:16-17](), [backend/open_webui/config.py:63-78](), [backend/open_webui/main.py:194-204](), [src/lib/components/chat/MessageInput.svelte:10-13]()