<!-- source: DeepWiki mcp.deepwiki.com · repo typesense/typesense · page 3 API and Request Handling · fetched 2026-11-19 -->

# API and Request Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/core_api.h](include/core_api.h)
- [include/core_api_utils.h](include/core_api_utils.h)
- [include/http_client.h](include/http_client.h)
- [include/http_proxy.h](include/http_proxy.h)
- [src/core_api.cpp](src/core_api.cpp)
- [src/core_api_utils.cpp](src/core_api_utils.cpp)
- [src/http_client.cpp](src/http_client.cpp)
- [src/http_proxy.cpp](src/http_proxy.cpp)
- [src/main/typesense_server.cpp](src/main/typesense_server.cpp)
- [test/core_api_utils_test.cpp](test/core_api_utils_test.cpp)

</details>



This page covers Typesense's HTTP API infrastructure, including the HTTP server implementation, request routing, authentication, and API endpoint handling. The system is built on the H2O HTTP library and provides a comprehensive REST API for all search engine operations.

For information about the actual search functionality exposed via these APIs, see [Search and Query Features](#4). For details on the collection and schema management behind the APIs, see [Collection and Index System](#2.1).

## HTTP Server Architecture

Typesense uses the H2O HTTP library to implement a high-performance HTTP/1.1 and HTTP/2 server. The `HttpServer` class serves as the main orchestrator for all HTTP operations.

### HTTP Server Architecture
```mermaid
graph TB
    subgraph "HTTP Server Layer"
        HttpServer["HttpServer"]
        h2o_context["h2o_context_t"]
        h2o_config["h2o_globalconf_t"]
        h2o_accept["h2o_accept_ctx_t"]
        message_dispatcher["http_message_dispatcher"]
    end
    
    subgraph "Route Management"
        route_hash_to_path["route_hash_to_path"]
        route_path_struct["route_path"]
        catch_all_handler["catch_all_handler"]
    end
    
    subgraph "Request Processing"
        http_req["http_req"]
        http_res["http_res"]
        h2o_custom_generator["h2o_custom_generator_t"]
    end
    
    subgraph "API Handlers"
        core_api["core_api.cpp handlers"]
        get_search["get_search"]
        post_multi_search["post_multi_search"]
        post_create_collection["post_create_collection"]
    end
    
    HttpServer --> h2o_context
    HttpServer --> h2o_config
    HttpServer --> h2o_accept
    HttpServer --> message_dispatcher
    HttpServer --> route_hash_to_path
    
    route_hash_to_path --> route_path_struct
    route_path_struct --> catch_all_handler
    
    catch_all_handler --> http_req
    catch_all_handler --> http_res
    catch_all_handler --> h2o_custom_generator
    
    h2o_custom_generator --> core_api
    core_api --> get_search
    core_api --> post_multi_search
    core_api --> post_create_collection
```

The `HttpServer` class manages the H2O event loop and handles incoming connections. It maintains SSL contexts for HTTPS support and manages request routing through a hash-based lookup system.

**Sources:** [include/http_server.h:118-164](), [src/core_api.cpp:138-149]()

## Route Definition and Registration

Routes are defined in the `master_server_routes()` function and registered with the HTTP server during initialization. Each route maps to a specific handler function in the core API.

### Route Registration Process
```mermaid
graph LR
    master_server_routes["master_server_routes()"] --> HttpServer_get["server->get()"]
    master_server_routes --> HttpServer_post["server->post()"]
    master_server_routes --> HttpServer_del["server->del()"]
    
    HttpServer_get --> route_path["route_path struct"]
    HttpServer_post --> route_path
    HttpServer_del --> route_path
    
    route_path --> route_hash["route_hash()"]
    route_path --> handler_func["handler function"]
    
    route_hash --> route_hash_to_path_map["route_hash_to_path_map"]
    handler_func --> get_search
    handler_func --> post_multi_search
    handler_func --> post_create_collection
```

Key route examples include:
- `/collections/:collection/documents/search` → `get_search` [src/main/typesense_server.cpp:25-25]()
- `/multi_search` → `post_multi_search` [src/main/typesense_server.cpp:26-26]()
- `/collections/:collection/documents` → `post_add_document` [src/main/typesense_server.cpp:30-30]()
- `/collections` → `post_create_collection` [src/main/typesense_server.cpp:42-42]()

**Sources:** [src/main/typesense_server.cpp:22-151](), [include/core_api.h:14-159]()

## Request and Response Data Structures

The HTTP layer uses specialized data structures to manage request and response state throughout the processing lifecycle.

### Core HTTP Data Structures
```mermaid
graph TB
    subgraph "Request Structure"
        http_req["http_req"]
        h2o_req_t["h2o_req_t* _req"]
        params["params map"]
        embedded_params["embedded_params_vec"]
        body["body string"]
        api_auth_key["api_auth_key"]
    end
    
    subgraph "Response Structure"  
        http_res["http_res"]
        status_code["status_code"]
        content_type["content_type_header"]
        res_body["body"]
        generator["generator atomic"]
    end
    
    subgraph "Route Structure"
        route_path["route_path"]
        http_method["http_method"]
        path_parts["path_parts vector"]
        handler_ptr["handler function pointer"]
        async_req["async_req bool"]
        action["action string"]
    end
    
    http_req --> h2o_req_t
    http_req --> params
    http_req --> embedded_params
    http_req --> body
    http_req --> api_auth_key
    
    http_res --> status_code
    http_res --> content_type
    http_res --> res_body
    http_res --> generator
    
    route_path --> http_method
    route_path --> path_parts
    route_path --> handler_ptr
    route_path --> async_req
    route_path --> action
```

The `http_req` structure encapsulates all request data including parsed parameters, authentication keys, and request body. The `http_res` structure manages response state and supports both synchronous and asynchronous response streaming via `stream_response` [src/core_api.cpp:163-174]().

**Sources:** [include/core_api.h:7-10](), [src/core_api.cpp:56-67](), [src/core_api.cpp:163-174]()

## Authentication System

Authentication is handled through the `handle_authentication()` function which validates API keys against the configured `AuthManager`.

For details, see [Authentication and API Keys](#3.1).

The system supports standard API keys and scoped API keys. The `AuthManager` handles the validation of actions against specific collections [src/auth_manager.cpp:174-209]().

**Sources:** [src/core_api.cpp:92-161](), [src/auth_manager.cpp:174-209](), [include/auth_manager.h:99-164]()

## Request Processing Lifecycle

The request processing lifecycle involves initial HTTP parsing, authentication, and delegation to handlers in `core_api.cpp`.

### Request Processing Flow
```mermaid
sequenceDiagram
    participant Client
    participant HttpServer
    participant authentication["handle_authentication"]
    participant route_handler["API Handler"]
    
    Client->>HttpServer: "HTTP Request"
    HttpServer->>authentication: "handle_authentication()"
    
    alt Authentication Success
        authentication-->>HttpServer: "true"
        HttpServer->>route_handler: "Handler Function (e.g., get_search)"
        route_handler-->>HttpServer: "Response Status/Body"
        HttpServer->>Client: "HTTP Response"
    else Authentication Failure
        authentication-->>HttpServer: "false"
        HttpServer->>Client: "401 Unauthorized"
    end
```

Requests can be deferred using `defer_processing()` to avoid blocking the main event loop for intensive operations [src/core_api.cpp:176-180]().

**Sources:** [src/core_api.cpp:92-161](), [src/core_api.cpp:176-180]()

## Response Caching

Typesense implements an LRU cache for search responses. The `res_cache` in `core_api.cpp` stores `cached_res_t` objects keyed by a hash of the request [src/core_api.cpp:36-36]().

- **Initialization:** `init_api()` sets the cache capacity [src/core_api.cpp:70-72]().
- **Logic:** `use_response_cache()` determines if a request should be cached based on the `use_cache` parameter, explicitly disabling it for conversational searches [src/core_api.cpp:74-85]().

**Sources:** [src/core_api.cpp:36-36](), [src/core_api.cpp:70-85]()

## Conversational Search and RAG

Typesense supports conversational search pipelines that integrate with LLMs for Retrieval-Augmented Generation (RAG). This includes managing conversation history and streaming responses via Server-Sent Events (SSE).

For details, see [Conversational Search and RAG](#3.2).

The `ConversationModel` and `ConversationModelManager` handle LLM interactions (OpenAI, Cloudflare, etc.) and model configuration lifecycle [src/conversation_model.cpp:192-213](), [src/conversation_model_manager.cpp:15-45]().

**Sources:** [src/core_api.cpp:22-24](), [src/main/typesense_server.cpp:123-127]()

## API Endpoint Categories

The core API is organized into several functional categories:

| Category | Handler Functions |
|----------|-------------------|
| **Collections** | `get_collections`, `post_create_collection`, `patch_update_collection`, `del_drop_collection` |
| **Documents** | `get_search`, `post_multi_search`, `post_add_document`, `post_import_documents` |
| **Aliases** | `get_alias`, `put_upsert_alias`, `del_alias` |
| **Keys** | `get_keys`, `post_create_key`, `patch_key`, `del_key` |
| **Conversations** | `post_conversation_model`, `get_conversation_models` |
| **Operations** | `post_snapshot`, `post_clear_cache`, `post_compact_db` |

**Sources:** [include/core_api.h:14-159](), [src/main/typesense_server.cpp:22-151]()

## Asynchronous Utilities

`core_api_utils.cpp` provides helper functions for stateful operations that span multiple batches:
- `stateful_remove_docs`: Handles bulk deletion of documents in batches [src/core_api_utils.cpp:5-68]().
- `stateful_export_docs`: Manages document export with filtering and field pruning [src/core_api_utils.cpp:70-118]().

**Sources:** [src/core_api_utils.cpp:5-118](), [test/core_api_utils_test.cpp:78-212]()

---

