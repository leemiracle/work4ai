<!-- source: DeepWiki mcp.deepwiki.com · repo arc53/DocsGPT · page 6 API Reference · fetched 2026-11-13 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/worker.py](application/worker.py)
- [frontend/src/api/endpoints.ts](frontend/src/api/endpoints.ts)
- [frontend/src/api/services/userService.ts](frontend/src/api/services/userService.ts)
- [frontend/src/assets/search.svg](frontend/src/assets/search.svg)
- [frontend/src/components/Chunks.tsx](frontend/src/components/Chunks.tsx)
- [frontend/src/settings/index.tsx](frontend/src/settings/index.tsx)

</details>



This document provides a comprehensive reference for all HTTP API endpoints exposed by the DocsGPT backend. The API is organized into functional blueprints that handle user management, conversation processing, document ingestion, agent configuration, and more. All endpoints accept and return JSON unless otherwise specified.

For information about LLM provider integration and configuration, see [LLM Configuration](#4.2). For details on authentication mechanisms and JWT token management, see [Authentication and Authorization](#6.3).

---

## API Architecture Overview

The DocsGPT API is structured as a Flask application with multiple blueprints, each handling a specific functional domain. The main blueprints are registered in [application/api/user/routes.py:1-49]().

```mermaid
graph TB
    subgraph "Flask Application"
        API["API Base<br/>/api"]
    end
    
    subgraph "User Blueprint Namespaces"
        AnalyticsNS["analytics_ns<br/>Analytics & Metrics"]
        AttachmentsNS["attachments_ns<br/>Chat Attachments"]
        ConversationsNS["conversations_ns<br/>Conversation CRUD"]
        AgentsNS["agents_ns<br/>Agent Management"]
        AgentsSharingNS["agents_sharing_ns<br/>Agent Sharing"]
        AgentsWebhooksNS["agents_webhooks_ns<br/>Agent Webhooks"]
        PromptsNS["prompts_ns<br/>Prompt Templates"]
        SharingNS["sharing_ns<br/>Conversation Sharing"]
        SourcesNS["sources_ns<br/>Document Sources"]
        SourcesChunksNS["sources_chunks_ns<br/>Chunk Management"]
        SourcesUploadNS["sources_upload_ns<br/>Document Upload"]
        ToolsNS["tools_ns<br/>Tool Management"]
        ToolsMCPNS["tools_mcp_ns<br/>MCP Integration"]
    end
    
    subgraph "Other Blueprints"
        InternalBP["internal<br/>Internal Endpoints"]
        AnswerBP["answer<br/>Question Answering"]
    end
    
    API --> AnalyticsNS
    API --> AttachmentsNS
    API --> ConversationsNS
    API --> AgentsNS
    API --> AgentsSharingNS
    API --> AgentsWebhooksNS
    API --> PromptsNS
    API --> SharingNS
    API --> SourcesNS
    API --> SourcesChunksNS
    API --> SourcesUploadNS
    API --> ToolsNS
    API --> ToolsMCPNS
    API --> InternalBP
    API --> AnswerBP
```

**Sources:** [application/api/user/routes.py:1-49]()

---

## Endpoint Organization

The following table maps functional areas to their corresponding endpoint prefixes and namespaces:

| Functional Area | Endpoint Prefix | Namespace | Description |
|----------------|----------------|-----------|-------------|
| Configuration | `/api/config` | - | System configuration retrieval |
| Authentication | `/api/generate_token` | - | JWT token generation |
| Agents | `/api/*_agent*` | `agents_ns`, `agents_sharing_ns`, `agents_webhooks_ns` | Agent CRUD, sharing, and webhook management |
| Sources | `/api/sources*` | `sources_ns`, `sources_chunks_ns`, `sources_upload_ns` | Document sources, chunks, and upload |
| Prompts | `/api/*_prompt*` | `prompts_ns` | Prompt template management |
| Tools | `/api/*_tool*`, `/api/mcp_server/*` | `tools_ns`, `tools_mcp_ns` | Tool and MCP server management |
| Conversations | `/api/*_conversation*`, `/api/share*` | `conversations_ns`, `sharing_ns` | Conversation CRUD and sharing |
| Answer | `/api/answer`, `/stream` | `answer` blueprint | Question answering with streaming |
| Analytics | `/api/get_*_analytics` | `analytics_ns` | Usage analytics and metrics |
| Logs | `/api/get_user_logs` | `analytics_ns` | User activity logs |
| Attachments | `/api/store_attachment` | `attachments_ns` | Chat file attachments |
| Internal | `/api/upload_index`, `/api/download` | `internal` blueprint | Internal worker communication |

**Sources:** [frontend/src/api/endpoints.ts:1-84]()

---

## Common Request/Response Patterns

### Authentication Header

Most endpoints require JWT authentication. The token must be included in the request headers:

```
Authorization: Bearer <jwt_token>
```

The authentication is validated by middleware that checks the JWT signature and extracts user information. See [Authentication and Authorization](#6.3) for details on token generation and validation.

**Sources:** [frontend/src/api/services/userService.ts:1-137]()

### Standard Response Format

Successful responses typically return:
- **200 OK**: Request succeeded with data
- **201 Created**: Resource created successfully

Error responses include:
- **400 Bad Request**: Invalid parameters
- **401 Unauthorized**: Missing or invalid authentication
- **404 Not Found**: Resource not found
- **500 Internal Server Error**: Server-side error

### Pagination Pattern

Endpoints that return lists support pagination with query parameters:
- `page`: Page number (1-indexed)
- `per_page`: Items per page
- Response includes: `page`, `per_page`, `total`, `items`

**Sources:** [frontend/src/api/endpoints.ts:43-52]()

---

## Configuration Endpoints

### GET /api/config

Retrieves system configuration including available LLM providers, embeddings models, and feature flags.

**Authentication:** Not required

**Response:**
```json
{
  "api_key_set": true,
  "llm_provider": "openai",
  "llm_name": "gpt-4",
  "embeddings_name": "text-embedding-ada-002",
  "auth_type": "session_jwt",
  "available_llms": [...],
  "available_embeddings": [...]
}
```

**Sources:** [frontend/src/api/endpoints.ts:3](), [frontend/src/api/services/userService.ts:6]()

### GET /api/generate_token

Generates a new JWT token for authentication. Used in simple_jwt mode.

**Authentication:** Not required (in simple_jwt mode)

**Response:**
```json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Sources:** [frontend/src/api/endpoints.ts:4](), [frontend/src/api/services/userService.ts:7-8]()

---

## Agent Endpoints

Agent endpoints handle the creation, configuration, and management of AI agents. Agents encapsulate prompts, sources, tools, and retriever settings.

```mermaid
graph LR
    subgraph "Agent Lifecycle"
        Create["POST /api/create_agent"]
        Get["GET /api/get_agent"]
        Update["PUT /api/update_agent/{id}"]
        Delete["DELETE /api/delete_agent"]
        List["GET /api/get_agents"]
    end
    
    subgraph "Agent Features"
        Pin["POST /api/pin_agent"]
        Share["PUT /api/share_agent"]
        Adopt["POST /api/adopt_agent"]
        Webhook["GET /api/agent_webhook"]
    end
    
    Create --> Get
    Get --> Update
    Update --> Delete
    List --> Pin
    Get --> Share
    Share --> Adopt
    Get --> Webhook
```

**Sources:** [frontend/src/api/endpoints.ts:10-23]()

### POST /api/create_agent

Creates a new agent with specified configuration.

**Authentication:** Required

**Content-Type:** `multipart/form-data`

**Request Body:**
- `name` (string): Agent name
- `description` (string): Agent description
- `prompt_id` (string): Associated prompt template ID
- `source` (string, optional): Source document ID
- `model` (string): LLM model identifier
- `chunks` (integer): Number of chunks to retrieve
- `retriever` (string): Retriever type (e.g., "classic")
- `avatar` (file, optional): Agent avatar image

**Response:**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "name": "Technical Support Agent",
  "status": "created"
}
```

**Sources:** [frontend/src/api/endpoints.ts:12](), [frontend/src/api/services/userService.ts:23-24]()

### GET /api/get_agent

Retrieves a single agent's configuration.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Agent ID

**Response:**
```json
{
  "_id": "507f1f77bcf86cd799439011",
  "name": "Technical Support Agent",
  "description": "Helps with technical questions",
  "prompt_id": "default",
  "source": {"$ref": "sources", "$id": "..."},
  "model": "gpt-4",
  "chunks": 2,
  "retriever": "classic",
  "avatar": "path/to/avatar.png",
  "user": "local"
}
```

**Sources:** [frontend/src/api/endpoints.ts:10](), [frontend/src/api/services/userService.ts:19-20]()

### GET /api/get_agents

Lists all agents for the authenticated user.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "507f1f77bcf86cd799439011",
    "name": "Agent 1",
    "description": "...",
    ...
  },
  ...
]
```

**Sources:** [frontend/src/api/endpoints.ts:11](), [frontend/src/api/services/userService.ts:21-22]()

### PUT /api/update_agent/{agent_id}

Updates an existing agent's configuration.

**Authentication:** Required

**Content-Type:** `multipart/form-data`

**Path Parameters:**
- `agent_id` (string): Agent ID to update

**Request Body:** Same fields as `create_agent`

**Response:**
```json
{
  "success": true,
  "message": "Agent updated"
}
```

**Sources:** [frontend/src/api/endpoints.ts:13](), [frontend/src/api/services/userService.ts:25-30]()

### DELETE /api/delete_agent

Deletes an agent.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Agent ID

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:14](), [frontend/src/api/services/userService.ts:31-32]()

### POST /api/pin_agent

Toggles the pinned status of an agent (for quick access in navigation).

**Authentication:** Required

**Query Parameters:**
- `id` (string): Agent ID

**Response:**
```json
{
  "pinned": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:16](), [frontend/src/api/services/userService.ts:35-36]()

### GET /api/pinned_agents

Lists all pinned agents for the authenticated user.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "507f1f77bcf86cd799439011",
    "name": "Pinned Agent",
    ...
  }
]
```

**Sources:** [frontend/src/api/endpoints.ts:15](), [frontend/src/api/services/userService.ts:33-34]()

### PUT /api/share_agent

Creates or updates a shared public link for an agent.

**Authentication:** Required

**Request Body:**
```json
{
  "agent_id": "507f1f77bcf86cd799439011",
  "is_promptable": false
}
```

**Response:**
```json
{
  "token": "abc123xyz",
  "url": "https://example.com/shared/agent/abc123xyz"
}
```

**Sources:** [frontend/src/api/endpoints.ts:19](), [frontend/src/api/services/userService.ts:41-42]()

### GET /api/shared_agent

Retrieves a shared agent by its public token (no authentication required).

**Authentication:** Not required

**Query Parameters:**
- `token` (string): Shared agent token

**Response:**
```json
{
  "_id": "507f1f77bcf86cd799439011",
  "name": "Shared Agent",
  "description": "Public agent",
  "is_promptable": true,
  ...
}
```

**Sources:** [frontend/src/api/endpoints.ts:17](), [frontend/src/api/services/userService.ts:37-38]()

### GET /api/shared_agents

Lists all agents that the authenticated user has shared publicly.

**Authentication:** Required

**Response:**
```json
[
  {
    "agent_id": "507f1f77bcf86cd799439011",
    "token": "abc123xyz",
    "is_promptable": false,
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

**Sources:** [frontend/src/api/endpoints.ts:18](), [frontend/src/api/services/userService.ts:39-40]()

### DELETE /api/remove_shared_agent

Removes public sharing for an agent.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Agent ID

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:20](), [frontend/src/api/services/userService.ts:43-44]()

### GET /api/template_agents

Lists pre-configured template agents that can be adopted.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "template_001",
    "name": "Customer Support Template",
    "description": "Pre-configured for customer support",
    "is_template": true,
    ...
  }
]
```

**Sources:** [frontend/src/api/endpoints.ts:21](), [frontend/src/api/services/userService.ts:45-46]()

### POST /api/adopt_agent

Creates a personal copy of a template or shared agent.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Agent ID to adopt

**Response:**
```json
{
  "new_agent_id": "507f1f77bcf86cd799439012",
  "message": "Agent adopted successfully"
}
```

**Sources:** [frontend/src/api/endpoints.ts:22](), [frontend/src/api/services/userService.ts:47-48]()

### GET /api/agent_webhook

Retrieves the webhook configuration for an agent.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Agent ID

**Response:**
```json
{
  "webhook_url": "https://api.example.com/webhook/agent/507f1f77bcf86cd799439011",
  "webhook_secret": "secret_key_here"
}
```

**Sources:** [frontend/src/api/endpoints.ts:23](), [frontend/src/api/services/userService.ts:49-50]()

---

## Source Management Endpoints

Source endpoints handle document upload, organization, and chunk management. Documents are ingested asynchronously via Celery tasks.

```mermaid
graph TB
    subgraph "Document Upload Flow"
        List["GET /api/sources"]
        Upload["POST /api/upload (local file)"]
        Remote["POST /api/remote (web/URL)"]
        Connector["POST /api/connectors/* (cloud)"]
    end
    
    subgraph "Processing"
        Task["Celery ingest_task"]
        Status["GET /api/task_status"]
        Index["POST /api/upload_index (internal)"]
    end
    
    subgraph "Post-Processing"
        Chunks["GET /api/get_chunks"]
        Structure["GET /api/directory_structure"]
        Delete["GET /api/delete_old"]
        Sync["POST /api/manage_sync"]
    end
    
    Upload --> Task
    Remote --> Task
    Connector --> Task
    Task --> Status
    Task --> Index
    Index --> List
    List --> Chunks
    List --> Structure
    List --> Delete
    List --> Sync
```

**Sources:** [application/worker.py:218-361](), [application/api/internal/routes.py:36-128]()

### GET /api/sources

Lists all document sources for the authenticated user.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "507f1f77bcf86cd799439011",
    "name": "Documentation",
    "type": "local",
    "date": "2024-01-01T00:00:00Z",
    "tokens": 50000,
    "retriever": "classic",
    "file_path": "uploads/user123/docs"
  },
  ...
]
```

**Sources:** [frontend/src/api/endpoints.ts:5](), [frontend/src/api/services/userService.ts:9-10]()

### GET /api/sources/paginated

Lists document sources with pagination support.

**Authentication:** Required

**Query Parameters:**
- `page` (integer): Page number (default: 1)
- `per_page` (integer): Items per page (default: 10)

**Response:**
```json
{
  "page": 1,
  "per_page": 10,
  "total": 45,
  "sources": [...]
}
```

**Sources:** [frontend/src/api/endpoints.ts:6](), [frontend/src/api/services/userService.ts:11-12]()

### GET /api/delete_old

Deletes a document source and all associated chunks.

**Authentication:** Required

**Query Parameters:**
- `source_id` (string): Source ID to delete

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:29](), [frontend/src/api/services/userService.ts:61-62]()

### GET /api/task_status

Polls the status of an asynchronous task (e.g., document ingestion).

**Authentication:** Required

**Query Parameters:**
- `task_id` (string): Celery task ID

**Response:**
```json
{
  "state": "PROGRESS",
  "current": 75,
  "status": "Processing chunks"
}
```

**Sources:** [frontend/src/api/endpoints.ts:30](), [frontend/src/api/services/userService.ts:63-64](), [application/api/user/tasks.py:1-113]()

### POST /api/manage_sync

Configures or triggers synchronization for remote sources.

**Authentication:** Required

**Request Body:**
```json
{
  "source_id": "507f1f77bcf86cd799439011",
  "sync_frequency": "daily"
}
```

**Response:**
```json
{
  "success": true,
  "next_sync": "2024-01-02T00:00:00Z"
}
```

**Sources:** [frontend/src/api/endpoints.ts:35](), [frontend/src/api/services/userService.ts:73-74]()

### POST /api/connectors/sync

Manually triggers synchronization for a connector source.

**Authentication:** Required

**Request Body:**
```json
{
  "source_id": "507f1f77bcf86cd799439011",
  "session_token": "google_drive_token",
  "provider": "google_drive"
}
```

**Response:**
```json
{
  "task_id": "abc123",
  "status": "started"
}
```

**Sources:** [frontend/src/api/endpoints.ts:42](), [frontend/src/api/services/userService.ts:119-134]()

---

## Chunk Management Endpoints

Chunk endpoints provide CRUD operations on individual document chunks within a source.

### GET /api/get_chunks

Retrieves chunks for a document source with pagination and filtering.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Source ID
- `page` (integer): Page number
- `per_page` (integer): Chunks per page
- `path` (string, optional): Filter by file path
- `search` (string, optional): Search term

**Response:**
```json
{
  "page": 1,
  "per_page": 5,
  "total": 123,
  "chunks": [
    {
      "doc_id": "chunk_001",
      "text": "This is the chunk content...",
      "metadata": {
        "source": "docs/intro.md",
        "title": "Introduction",
        "token_count": 150
      }
    },
    ...
  ]
}
```

**Sources:** [frontend/src/api/endpoints.ts:43-52](), [frontend/src/api/services/userService.ts:87-98](), [frontend/src/components/Chunks.tsx:139-168]()

### POST /api/add_chunk

Adds a new chunk to a document source.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "text": "New chunk content...",
  "metadata": {
    "source": "docs/new.md",
    "title": "New Section"
  }
}
```

**Response:**
```json
{
  "doc_id": "chunk_new",
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:53](), [frontend/src/api/services/userService.ts:99-100](), [frontend/src/components/Chunks.tsx:170-200]()

### DELETE /api/delete_chunk

Deletes a specific chunk from a document source.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Source ID
- `chunk_id` (string): Chunk ID to delete

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:54-55](), [frontend/src/api/services/userService.ts:101-106](), [frontend/src/components/Chunks.tsx:238-252]()

### PUT /api/update_chunk

Updates an existing chunk's content and metadata.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "chunk_id": "chunk_001",
  "text": "Updated chunk content...",
  "metadata": {
    "title": "Updated Title"
  }
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:56](), [frontend/src/api/services/userService.ts:107-108](), [frontend/src/components/Chunks.tsx:202-236]()

### GET /api/directory_structure

Retrieves the hierarchical directory structure for a document source.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Source ID

**Response:**
```json
{
  "docs": {
    "type": "directory",
    "intro.md": {
      "type": "file",
      "size_bytes": 1024,
      "token_count": 150
    },
    "guides": {
      "type": "directory",
      "setup.md": {
        "type": "file",
        "size_bytes": 2048,
        "token_count": 300
      }
    }
  }
}
```

**Sources:** [frontend/src/api/endpoints.ts:58-59](), [frontend/src/api/services/userService.ts:109-110]()

### POST /api/manage_source_files

Manages files within a source (add, delete, rename operations).

**Authentication:** Required

**Content-Type:** `multipart/form-data`

**Request Body:**
- `source_id` (string): Source ID
- `operation` (string): "add", "delete", or "rename"
- `path` (string): Target file path
- `file` (file, for "add" operation)
- `new_path` (string, for "rename" operation)

**Response:**
```json
{
  "success": true,
  "message": "File added successfully"
}
```

**Sources:** [frontend/src/api/endpoints.ts:60](), [frontend/src/api/services/userService.ts:111-112]()

---

## Prompt Management Endpoints

Prompt endpoints manage system prompt templates that define agent behavior.

### GET /api/get_prompts

Lists all prompt templates for the authenticated user.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "prompt_001",
    "name": "Technical Support",
    "content": "You are a helpful technical support assistant...",
    "user": "local"
  },
  ...
]
```

**Sources:** [frontend/src/api/endpoints.ts:24](), [frontend/src/api/services/userService.ts:51-52]()

### GET /api/get_single_prompt

Retrieves a single prompt template by ID.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Prompt ID

**Response:**
```json
{
  "_id": "prompt_001",
  "name": "Technical Support",
  "content": "You are a helpful technical support assistant...",
  "user": "local"
}
```

**Sources:** [frontend/src/api/endpoints.ts:28](), [frontend/src/api/services/userService.ts:59-60]()

### POST /api/create_prompt

Creates a new prompt template.

**Authentication:** Required

**Request Body:**
```json
{
  "name": "Customer Service",
  "content": "You are a friendly customer service agent..."
}
```

**Response:**
```json
{
  "id": "prompt_002",
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:25](), [frontend/src/api/services/userService.ts:53-54]()

### POST /api/update_prompt

Updates an existing prompt template.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "prompt_001",
  "name": "Updated Name",
  "content": "Updated prompt content..."
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:27](), [frontend/src/api/services/userService.ts:57-58]()

### POST /api/delete_prompt

Deletes a prompt template.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "prompt_001"
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:26](), [frontend/src/api/services/userService.ts:55-56]()

---

## Conversation Endpoints

Conversation endpoints handle chat history, question answering, and conversation sharing.

```mermaid
graph LR
    subgraph "Answer Generation"
        Question["POST /api/answer<br/>or /stream"]
        Streaming["Server-Sent Events<br/>EventSource"]
    end
    
    subgraph "Conversation Management"
        List["GET /api/get_conversations"]
        Get["GET /api/get_single_conversation"]
        Update["POST /api/update_conversation_name"]
        Delete["DELETE /api/delete_conversation"]
        DeleteAll["DELETE /api/delete_all_conversations"]
    end
    
    subgraph "Feedback & Sharing"
        Feedback["POST /api/feedback"]
        Share["POST /api/share"]
        GetShared["GET /api/shared_conversation/{id}"]
    end
    
    Question --> Streaming
    Streaming --> Feedback
    Question --> List
    List --> Get
    Get --> Update
    Get --> Delete
    List --> DeleteAll
    Get --> Share
    Share --> GetShared
```

**Sources:** [frontend/src/api/endpoints.ts:66-80]()

### POST /api/answer

Submits a question and receives an AI-generated answer. Supports both standard and streaming responses.

**Authentication:** Required (or shared conversation authentication)

**Request Body:**
```json
{
  "question": "How do I install DocsGPT?",
  "history": [
    {"prompt": "Previous question", "response": "Previous answer"}
  ],
  "conversation_id": "507f1f77bcf86cd799439011",
  "agent_id": "agent_001",
  "sources": ["source_001"],
  "attachments": ["attachment_001"]
}
```

**Response (non-streaming):**
```json
{
  "answer": "To install DocsGPT, follow these steps...",
  "sources": [
    {
      "title": "Installation Guide",
      "text": "Excerpt from source...",
      "source": "docs/install.md"
    }
  ],
  "conversation_id": "507f1f77bcf86cd799439011",
  "query_id": "query_001"
}
```

**Response (streaming via /stream):** Server-Sent Events with types:
- `id`: Query ID
- `thought`: Reasoning process
- `source`: Retrieved document excerpts
- `tool_calls`: External tool invocations
- `answer`: Incremental answer text
- `error`: Error message
- `end`: Stream termination

**Sources:** [frontend/src/api/endpoints.ts:67-68]()

### GET /api/get_conversations

Lists all conversations for the authenticated user.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "507f1f77bcf86cd799439011",
    "name": "Installation Questions",
    "date": "2024-01-01T00:00:00Z",
    "query_count": 5
  },
  ...
]
```

**Sources:** [frontend/src/api/endpoints.ts:72]()

### GET /api/get_single_conversation

Retrieves a specific conversation with all queries and responses.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Conversation ID

**Response:**
```json
{
  "_id": "507f1f77bcf86cd799439011",
  "name": "Installation Questions",
  "queries": [
    {
      "query_id": "query_001",
      "prompt": "How do I install?",
      "response": "To install...",
      "sources": [...],
      "feedback": "positive"
    },
    ...
  ]
}
```

**Sources:** [frontend/src/api/endpoints.ts:71]()

### POST /api/update_conversation_name

Updates the name of a conversation.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "name": "New Conversation Name"
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:79]()

### DELETE /api/delete_conversation

Deletes a specific conversation.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Conversation ID

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:77]()

### DELETE /api/delete_all_conversations

Deletes all conversations for the authenticated user.

**Authentication:** Required

**Response:**
```json
{
  "success": true,
  "deleted_count": 15
}
```

**Sources:** [frontend/src/api/endpoints.ts:78]()

### POST /api/share

Creates a public share link for a conversation.

**Authentication:** Required

**Query Parameters:**
- `isPromptable` (boolean): Whether viewers can ask follow-up questions

**Request Body:**
```json
{
  "conversation_id": "507f1f77bcf86cd799439011"
}
```

**Response:**
```json
{
  "identifier": "abc123xyz",
  "url": "https://example.com/share/abc123xyz"
}
```

**Sources:** [frontend/src/api/endpoints.ts:73-74]()

### GET /api/shared_conversation/{identifier}

Retrieves a shared conversation (no authentication required).

**Authentication:** Not required

**Path Parameters:**
- `identifier` (string): Share identifier

**Response:**
```json
{
  "conversation": {
    "name": "Shared Conversation",
    "queries": [...]
  },
  "is_promptable": true,
  "agent_id": "agent_001"
}
```

**Sources:** [frontend/src/api/endpoints.ts:75-76]()

### POST /api/feedback

Submits user feedback (positive/negative) for a specific query response.

**Authentication:** Required

**Request Body:**
```json
{
  "query_id": "query_001",
  "feedback": "positive",
  "comment": "Very helpful!"
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:70]()

### POST /api/search

Performs a search across document sources without generating a full answer.

**Authentication:** Required

**Request Body:**
```json
{
  "question": "installation",
  "sources": ["source_001"]
}
```

**Response:**
```json
{
  "results": [
    {
      "title": "Installation Guide",
      "text": "Excerpt...",
      "source": "docs/install.md",
      "score": 0.95
    },
    ...
  ]
}
```

**Sources:** [frontend/src/api/endpoints.ts:69]()

---

## Tool Management Endpoints

Tool endpoints manage external capabilities that agents can invoke, including MCP (Model Context Protocol) server integration.

### GET /api/available_tools

Lists all available tool types that can be created.

**Authentication:** Required

**Response:**
```json
[
  {
    "type": "web_search",
    "name": "Web Search",
    "description": "Search the internet for information"
  },
  {
    "type": "calculator",
    "name": "Calculator",
    "description": "Perform mathematical calculations"
  },
  ...
]
```

**Sources:** [frontend/src/api/endpoints.ts:36](), [frontend/src/api/services/userService.ts:75-76]()

### GET /api/get_tools

Lists all tools configured by the authenticated user.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "tool_001",
    "type": "web_search",
    "name": "Google Search",
    "config": {...},
    "status": "enabled",
    "user": "local"
  },
  ...
]
```

**Sources:** [frontend/src/api/endpoints.ts:37](), [frontend/src/api/services/userService.ts:77-78]()

### POST /api/create_tool

Creates a new tool instance.

**Authentication:** Required

**Request Body:**
```json
{
  "type": "web_search",
  "name": "My Search Tool",
  "config": {
    "api_key": "...",
    "max_results": 5
  }
}
```

**Response:**
```json
{
  "id": "tool_002",
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:38](), [frontend/src/api/services/userService.ts:79-80]()

### POST /api/update_tool_status

Enables or disables a tool.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "tool_001",
  "status": "disabled"
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:39](), [frontend/src/api/services/userService.ts:81-82]()

### POST /api/update_tool

Updates a tool's configuration.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "tool_001",
  "name": "Updated Name",
  "config": {
    "max_results": 10
  }
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:40](), [frontend/src/api/services/userService.ts:83-84]()

### POST /api/delete_tool

Deletes a tool.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "tool_001"
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:41](), [frontend/src/api/services/userService.ts:85-86]()

### POST /api/mcp_server/test

Tests connection to an MCP server.

**Authentication:** Required

**Request Body:**
```json
{
  "server_url": "https://mcp.example.com",
  "auth_config": {...}
}
```

**Response:**
```json
{
  "success": true,
  "available_tools": ["tool_a", "tool_b"]
}
```

**Sources:** [frontend/src/api/endpoints.ts:61](), [frontend/src/api/services/userService.ts:113-114]()

### POST /api/mcp_server/save

Saves MCP server configuration (may initiate OAuth flow).

**Authentication:** Required

**Request Body:**
```json
{
  "server_url": "https://mcp.example.com",
  "auth_type": "oauth2",
  "auth_config": {...}
}
```

**Response:**
```json
{
  "success": true,
  "task_id": "oauth_task_123",
  "oauth_url": "https://oauth.example.com/authorize"
}
```

**Sources:** [frontend/src/api/endpoints.ts:62](), [frontend/src/api/services/userService.ts:115-116]()

### GET /api/mcp_server/oauth_status/{task_id}

Polls OAuth completion status for MCP server setup.

**Authentication:** Required

**Path Parameters:**
- `task_id` (string): OAuth task ID

**Response:**
```json
{
  "state": "SUCCESS",
  "status": "OAuth completed",
  "server_id": "mcp_001"
}
```

**Sources:** [frontend/src/api/endpoints.ts:63-64](), [frontend/src/api/services/userService.ts:117-118]()

---

## Analytics and Logging Endpoints

Analytics endpoints provide insights into system usage, token consumption, and user feedback.

### POST /api/get_message_analytics

Retrieves message volume analytics over a time period.

**Authentication:** Required

**Request Body:**
```json
{
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "granularity": "daily"
}
```

**Response:**
```json
{
  "data": [
    {"date": "2024-01-01", "count": 42},
    {"date": "2024-01-02", "count": 38},
    ...
  ]
}
```

**Sources:** [frontend/src/api/endpoints.ts:31](), [frontend/src/api/services/userService.ts:65-66]()

### POST /api/get_token_analytics

Retrieves token usage analytics.

**Authentication:** Required

**Request Body:**
```json
{
  "start_date": "2024-01-01",
  "end_date": "2024-01-31"
}
```

**Response:**
```json
{
  "total_tokens": 1500000,
  "prompt_tokens": 750000,
  "completion_tokens": 750000,
  "by_model": {
    "gpt-4": 1000000,
    "gpt-3.5-turbo": 500000
  }
}
```

**Sources:** [frontend/src/api/endpoints.ts:32](), [frontend/src/api/services/userService.ts:67-68]()

### POST /api/get_feedback_analytics

Retrieves user feedback statistics.

**Authentication:** Required

**Request Body:**
```json
{
  "start_date": "2024-01-01",
  "end_date": "2024-01-31"
}
```

**Response:**
```json
{
  "total_feedback": 100,
  "positive": 85,
  "negative": 15,
  "feedback_rate": 0.65
}
```

**Sources:** [frontend/src/api/endpoints.ts:33](), [frontend/src/api/services/userService.ts:69-70]()

### POST /api/get_user_logs

Retrieves user activity logs with filtering.

**Authentication:** Required

**Request Body:**
```json
{
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "log_type": "query",
  "page": 1,
  "per_page": 50
}
```

**Response:**
```json
{
  "page": 1,
  "per_page": 50,
  "total": 234,
  "logs": [
    {
      "timestamp": "2024-01-15T10:30:00Z",
      "type": "query",
      "message": "User asked: How to install?",
      "metadata": {...}
    },
    ...
  ]
}
```

**Sources:** [frontend/src/api/endpoints.ts:34](), [frontend/src/api/services/userService.ts:71-72]()

---

## API Key Endpoints

API key endpoints manage programmatic access tokens scoped to specific agents and sources.

### GET /api/get_api_keys

Lists all API keys for the authenticated user.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "key_001",
    "name": "Production Key",
    "key": "dgpt_abc123...",
    "agent_id": "agent_001",
    "source_ids": ["source_001", "source_002"],
    "created_at": "2024-01-01T00:00:00Z",
    "last_used": "2024-01-15T10:30:00Z"
  },
  ...
]
```

**Sources:** [frontend/src/api/endpoints.ts:7](), [frontend/src/api/services/userService.ts:13-14]()

### POST /api/create_api_key

Creates a new API key.

**Authentication:** Required

**Request Body:**
```json
{
  "name": "Development Key",
  "agent_id": "agent_001",
  "source_ids": ["source_001"]
}
```

**Response:**
```json
{
  "key": "dgpt_xyz789...",
  "id": "key_002",
  "message": "Save this key, it won't be shown again"
}
```

**Sources:** [frontend/src/api/endpoints.ts:8](), [frontend/src/api/services/userService.ts:15-16]()

### POST /api/delete_api_key

Deletes an API key.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "key_001"
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:9](), [frontend/src/api/services/userService.ts:17-18]()

---

## Attachment Endpoints

Attachment endpoints handle file uploads for chat messages.

### POST /api/store_attachment

Uploads and processes a file attachment for use in a conversation.

**Authentication:** Required

**Content-Type:** `multipart/form-data`

**Request Body:**
- `file` (file): File to upload
- `metadata` (JSON string, optional): Additional metadata

**Response:**
```json
{
  "attachment_id": "att_001",
  "filename": "document.pdf",
  "token_count": 5000,
  "mime_type": "application/pdf",
  "task_id": "task_123"
}
```

The file is processed asynchronously. Use `/api/task_status` to poll completion.

**Sources:** [frontend/src/api/endpoints.ts:57](), [application/worker.py:807-885](), [application/api/user/tasks.py:41-44]()

---

## Internal Endpoints

Internal endpoints are used for communication between backend services (e.g., Celery workers and Flask app). These are typically not called directly by frontend clients.

### POST /api/upload_index

Called by Celery workers to store processed index files after document ingestion.

**Authentication:** Internal (no JWT required)

**Content-Type:** `multipart/form-data`

**Request Body:**
- `user` (string): User identifier
- `name` (string): Source name
- `tokens` (integer): Total token count
- `retriever` (string): Retriever type
- `id` (string): Source ID
- `type` (string): Source type (local, remote, connector)
- `file_path` (string, optional): File path in storage
- `directory_structure` (JSON string, optional): Directory hierarchy
- `file_faiss` (file, for FAISS): Index file
- `file_pkl` (file, for FAISS): Pickle file

**Response:**
```json
{
  "status": "ok"
}
```

This endpoint updates the `sources` collection in MongoDB with metadata and saves index files to storage.

**Sources:** [application/api/internal/routes.py:36-128](), [application/worker.py:109-145]()

### GET /api/download

Downloads a file from local storage.

**Authentication:** Internal

**Query Parameters:**
- `user` (string): User identifier
- `name` (string): Job name
- `file` (string): Filename

**Response:** File download

**Sources:** [application/api/internal/routes.py:27-33]()

---

## Request Flow Diagram

The following diagram illustrates the typical request flow for a document upload and subsequent query:

```mermaid
sequenceDiagram
    participant Frontend
    participant FlaskAPI as "Flask API<br/>/api"
    participant Redis as "Redis<br/>Celery Broker"
    participant Worker as "Celery Worker"
    participant Mongo as "MongoDB<br/>sources collection"
    participant Storage as "Storage<br/>(Local/S3)"
    participant VectorDB as "Vector Store<br/>(FAISS/etc)"
    
    Note over Frontend,VectorDB: Document Upload Flow
    Frontend->>FlaskAPI: POST /api/upload (multipart)
    FlaskAPI->>Storage: Save file to uploads/
    FlaskAPI->>Redis: Queue ingest_task
    FlaskAPI->>Frontend: task_id
    
    Frontend->>FlaskAPI: GET /api/task_status?task_id=...
    FlaskAPI->>Redis: Check task state
    FlaskAPI->>Frontend: state: PROGRESS, current: 50
    
    Worker->>Redis: Dequeue ingest_task
    Worker->>Storage: Load file
    Worker->>Worker: Parse & chunk documents
    Worker->>Worker: Generate embeddings
    Worker->>VectorDB: Store vectors
    Worker->>FlaskAPI: POST /api/upload_index (internal)
    FlaskAPI->>Storage: Save index files
    FlaskAPI->>Mongo: Update sources collection
    FlaskAPI->>Worker: Response: ok
    Worker->>Redis: Mark task SUCCESS
    
    Frontend->>FlaskAPI: GET /api/task_status?task_id=...
    FlaskAPI->>Redis: Check task state
    FlaskAPI->>Frontend: state: SUCCESS
    
    Note over Frontend,VectorDB: Question Answering Flow
    Frontend->>FlaskAPI: POST /api/answer<br/>{question, sources, agent_id}
    FlaskAPI->>Mongo: Load agent config
    FlaskAPI->>VectorDB: Query for relevant chunks
    VectorDB->>FlaskAPI: Retrieved documents
    FlaskAPI->>FlaskAPI: Construct prompt with context
    FlaskAPI->>Frontend: SSE: source events
    FlaskAPI->>Frontend: SSE: answer (streaming)
    FlaskAPI->>Mongo: Save conversation
    FlaskAPI->>Frontend: SSE: end
```

**Sources:** [application/worker.py:218-361](), [application/api/internal/routes.py:36-128]()

---

## Error Handling Patterns

API endpoints follow consistent error handling patterns:

### Error Response Format

```json
{
  "error": "Error message description",
  "code": "ERROR_CODE",
  "details": {
    "field": "Additional context"
  }
}
```

### Common Error Codes

| HTTP Status | Error Code | Description |
|------------|-----------|-------------|
| 400 | `INVALID_PARAMETERS` | Missing or invalid request parameters |
| 401 | `UNAUTHORIZED` | Missing or invalid authentication token |
| 403 | `FORBIDDEN` | User lacks permission for resource |
| 404 | `NOT_FOUND` | Requested resource does not exist |
| 409 | `CONFLICT` | Resource already exists or state conflict |
| 429 | `RATE_LIMITED` | Too many requests |
| 500 | `INTERNAL_ERROR` | Server-side error |
| 503 | `SERVICE_UNAVAILABLE` | Temporary service disruption |

### Task Error Handling

For asynchronous tasks polled via `/api/task_status`, errors are reported in the response:

```json
{
  "state": "FAILURE",
  "error": "Error message",
  "traceback": "..."
}
```

**Sources:** [application/api/user/tasks.py:15-113]()

---

## Rate Limiting and Quotas

The API may enforce rate limits based on authentication credentials. Rate limit information is included in response headers:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1704153600
```

When rate limited, the API returns HTTP 429 with a `Retry-After` header indicating when to retry.

---

This API reference provides comprehensive documentation for all DocsGPT backend endpoints. For authentication details, see [Authentication and Authorization](#6.3). For information on frontend integration patterns, see [Frontend Development](#7.2).

---

