<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 5 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/api/handlers/base_handler.py](src/memos/api/handlers/base_handler.py)
- [src/memos/api/handlers/component_init.py](src/memos/api/handlers/component_init.py)
- [src/memos/api/handlers/formatters_handler.py](src/memos/api/handlers/formatters_handler.py)
- [src/memos/api/handlers/memory_handler.py](src/memos/api/handlers/memory_handler.py)
- [src/memos/api/handlers/search_handler.py](src/memos/api/handlers/search_handler.py)
- [src/memos/api/product_models.py](src/memos/api/product_models.py)
- [src/memos/api/routers/server_router.py](src/memos/api/routers/server_router.py)
- [src/memos/mem_scheduler/general_modules/init_components_for_scheduler.py](src/memos/mem_scheduler/general_modules/init_components_for_scheduler.py)
- [src/memos/memories/textual/tree.py](src/memos/memories/textual/tree.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/recall.py](src/memos/memories/textual/tree_text_memory/retrieve/recall.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/searcher.py)
- [src/memos/multi_mem_cube/single_cube.py](src/memos/multi_mem_cube/single_cube.py)

</details>



This page provides a comprehensive reference for all APIs available in MemOS. It covers the REST API endpoints, configuration interfaces, and client integration patterns that enable interaction with the MemOS system.

**Scope**: This page introduces the overall API architecture and common patterns. For detailed endpoint documentation, see [REST API Endpoints](#5.1). For Pydantic models and validation logic, see [Request and Response Models](#5.2). For scheduler monitoring, see [Scheduler Status API](#5.3). For SDK usage, see [Client Integration](#5.4). For the Model Context Protocol, see [MCP Server](#5.5).

---

## API Architecture Overview

MemOS exposes a multi-layered API architecture consisting of FastAPI routers, request/response models, and specialized handlers that bridge the web layer to the core Memory Operating System.

```mermaid
graph TB
    subgraph "Client Space"
        SDK["MemOSClient<br/>(api/client.py)"]
        HTTP["HTTP Client<br/>(requests/curl)"]
    end
    
    subgraph "API Layer (Code Space)"
        Router["server_router.py<br/>(FastAPI APIRouter)"]
        HandlerDep["HandlerDependencies<br/>(DI Container)"]
    end
    
    subgraph "Logic Handlers"
        ChatH["ChatHandler<br/>(handlers/chat_handler.py)"]
        AddH["AddHandler<br/>(handlers/add_handler.py)"]
        SearchH["SearchHandler<br/>(handlers/search_handler.py)"]
        CubeH["CubeHandler<br/>(handlers/cube_handler.py)"]
    end
    
    subgraph "Core Entities"
        Scheduler["BaseScheduler<br/>(Task Management)"]
        Tracker["TaskStatusTracker<br/>(Redis Status)"]
        MemCube["NaiveMemCube<br/>(Memory Operations)"]
    end
    
    SDK --> Router
    HTTP --> Router
    Router --> HandlerDep
    
    HandlerDep --> ChatH
    HandlerDep --> AddH
    HandlerDep --> SearchH
    HandlerDep --> CubeH
    
    AddH --> Scheduler
    SearchH --> MemCube
    ChatH --> MemCube
    CubeH --> MemCube
```

**API Architecture**: The architecture uses a class-based handler pattern with dependency injection [src/memos/api/routers/server_router.py:4-12](). The `server_router.py` defines endpoints that delegate business logic to handlers like `ChatHandler`, `AddHandler`, and `SearchHandler` [src/memos/api/routers/server_router.py:80-95](). Components are initialized via `handlers.init_server()` [src/memos/api/handlers/component_init.py:109-124]() and wrapped in a `HandlerDependencies` container for injection [src/memos/api/routers/server_router.py:74-77]().

**Sources**: [src/memos/api/routers/server_router.py:1-96](), [src/memos/api/handlers/base_handler.py:18-74](), [src/memos/api/handlers/component_init.py:109-124]()

---

## Request/Response Model Hierarchy

All API interactions are governed by Pydantic models defined in `product_models.py`. These models handle validation, type safety, and backward compatibility for deprecated fields.

```mermaid
graph TD
    subgraph "Base Models"
        BR["BaseRequest<br/>(BaseModel)"]
        BResp["BaseResponse[T]<br/>(Generic)"]
    end
    
    subgraph "Functional Requests"
        ChatReq["ChatRequest<br/>(query, history, mode)"]
        AddReq["APIADDRequest<br/>(messages, async_mode)"]
        SearchReq["APISearchRequest<br/>(query, top_k)"]
        CubeReq["CreateCubeRequest<br/>(cube_name, owner_id)"]
    end
    
    subgraph "Functional Responses"
        ChatResp["APIChatCompleteResponse<br/>(BaseResponse[str])"]
        MemResp["MemoryResponse<br/>(BaseResponse[list])"]
        SearchResp["SearchResponse<br/>(BaseResponse[dict])"]
        CubeResp["CreateCubeResponse<br/>(BaseResponse[CreateCubeResponseData])"]
    end
    
    BR --> ChatReq
    BR --> AddReq
    BR --> SearchReq
    BR --> CubeReq
    
    BResp --> ChatResp
    BResp --> MemResp
    BResp --> SearchResp
    BResp --> CubeResp
```

**Request/Response Models**: The `BaseResponse` model provides a standardized envelope containing a `code` (status), `message`, and `data` payload [src/memos/api/product_models.py:20-27](). Models like `ChatRequest` include complex parameters for memory relevance filtering, such as the `relativity` threshold (default 0.45) which filters recalled memories based on metadata scores [src/memos/api/product_models.py:166-174]().

**Sources**: [src/memos/api/product_models.py:16-27](), [src/memos/api/product_models.py:136-174](), [src/memos/api/product_models.py:71-85]()

---

## API Endpoint Categories

MemOS organizes API endpoints into functional categories. For details, see [REST API Endpoints](#5.1).

| Category | Primary Endpoints | Handler Class / Module | Description |
| :--- | :--- | :--- | :--- |
| **Ingestion** | `/product/add` | `AddHandler` | Adds text, files, or messages to memory cubes [src/memos/api/routers/server_router.py:127-134](). |
| **Retrieval** | `/product/search`, `/product/get_memory` | `SearchHandler`, `memory_handler` | Searches or retrieves specific memory nodes [src/memos/api/routers/server_router.py:111-119](). |
| **Interaction** | `/product/chat/complete` | `ChatHandler` | Memory-augmented chat with LLMs and preference injection [src/memos/api/routers/server_router.py:82-93](). |
| **Scheduler** | `/product/scheduler/status` | `TaskStatusTracker` | Monitors async task progress and queue status via Redis [src/memos/api/routers/server_router.py:102](). |
| **Cube Management**| `/product/create_cube`, `/product/register_cube` | `CubeHandler` | Creation and registration of memory cubes [src/memos/api/routers/server_router.py:142-185](). |

**Sources**: [src/memos/api/routers/server_router.py:107-187](), [src/memos/api/handlers/memory_handler.py:31-160](), [src/memos/api/product_models.py:71-134]()

---

## Request Execution Flow

The following diagram illustrates how a request (e.g., `/product/search`) flows from the network into the core search engine.

```mermaid
sequenceDiagram
    participant C as Client
    participant R as server_router.py
    participant H as SearchHandler
    participant V as SingleCubeView
    participant T as TreeTextMemory
    participant S as Searcher
    
    C->>R: POST /product/search (APISearchRequest)
    Note over R: Uses SearchHandler
    R->>H: handle_search_memories(req)
    H->>V: search_memories(req)
    V->>T: search(...)
    T->>S: retrieve(...)
    S-->>C: SearchResponse (JSON)
```

**Execution Flow**: Requests are validated by FastAPI using Pydantic models. The `SearchHandler` builds a `MemCubeView` (either `SingleCubeView` or `CompositeCubeView`) to handle multi-cube logic [src/memos/api/handlers/search_handler.py:95-96](). The view delegates to `TreeTextMemory`, which uses a `Searcher` to perform hybrid retrieval across graph and vector stores [src/memos/memories/textual/tree.py:157-180](). The `Searcher` itself orchestrates `GraphMemoryRetriever` for graph and vector lookups [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:65-67]().

**Sources**: [src/memos/api/handlers/search_handler.py:69-112](), [src/memos/multi_mem_cube/single_cube.py:89-133](), [src/memos/memories/textual/tree.py:139-155](), [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:105-155](), [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:81-184]()

---

## Standard Response Format

All successful responses return an HTTP 200 status with a JSON body following the `BaseResponse` schema [src/memos/api/product_models.py:20-27]():

```json
{
  "code": 200,
  "message": "Operation successful",
  "data": { ... }
}
```

### Common Status Codes
- `200`: Success [src/memos/api/product_models.py:23]().
- `400`: Bad Request (logical error).
- `422`: Validation Error (invalid schema).
- `500`: Internal Server Error.

**Sources**: [src/memos/api/product_models.py:23-25]()

---

## Async Processing and Task Tracking

Memory ingestion and feedback processing are often performed asynchronously.

1. **Submission**: The `/product/add` endpoint accepts an `APIADDRequest`. If `async_mode` is enabled, it returns a `task_id` immediately [src/memos/multi_mem_cube/single_cube.py:59-86]().
2. **Scheduling**: The `AddHandler` or `SingleCubeView` submits the task to the `mem_scheduler` (e.g., `OptimizedScheduler`) [src/memos/multi_mem_cube/single_cube.py:152]().
3. **Tracking**: The `TaskStatusTracker` records states in Redis [src/memos/api/routers/server_router.py:102](). Clients use the scheduler status endpoints to poll for these updates.

For details, see [Scheduler Status API](#5.3).

**Sources**: [src/memos/multi_mem_cube/single_cube.py:136-159](), [src/memos/api/routers/server_router.py:189-200](), [src/memos/api/handlers/add_handler.py:1-20]()

---

## Multi-Tenancy and Access Control

The API enforces isolation via `user_id` and cube identifiers. 
- **Cube Identifiers**: The terms `cube_id` and `mem_cube_id` are used interchangeably [src/memos/api/product_models.py:79-84]().
- **Read/Write Access**: Modern endpoints support `readable_cube_ids` and `writable_cube_ids` lists for granular multi-cube access [src/memos/api/product_models.py:146-151]().
- **Formatting**: The `format_memory_item` utility ensures that sensitive fields like `embedding` are stripped from responses unless explicitly requested [src/memos/api/handlers/formatters_handler.py:44-73]().

**Sources**: [src/memos/api/product_models.py:143-163](), [src/memos/api/handlers/formatters_handler.py:44-73](), [src/memos/api/routers/server_router.py:150-160]()

---

## Child Pages

- **[REST API Endpoints](#5.1)** — Detailed documentation of all endpoints including `/product/add`, `/product/search`, and `/product/chat/complete`.
- **[Request and Response Models](#5.2)** — Comprehensive list of Pydantic models, field definitions, and validation logic.
- **[Scheduler Status API](#5.3)** — Documentation for monitoring task queues, tracking specific task IDs, and streaming progress via `TaskStatusTracker`.
- **[Client Integration](#5.4)** — Guide for using the `MemOSClient` Python SDK and integrating with the Cloud API or local instances.
- **[MCP Server](#5.5)** — Document the Model Context Protocol (MCP) server interface and available tools.

---

