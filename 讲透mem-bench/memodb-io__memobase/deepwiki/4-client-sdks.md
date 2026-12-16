<!-- source: DeepWiki mcp.deepwiki.com · repo memodb-io/memobase · page 4 Client SDKs · fetched 2026-11-18 -->

# Client SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/api-reference/utility/usage.mdx](docs/site/api-reference/utility/usage.mdx)
- [src/client/memobase-go/core/client.go](src/client/memobase-go/core/client.go)
- [src/client/memobase-go/core/client_test.go](src/client/memobase-go/core/client_test.go)
- [src/client/memobase-go/core/types.go](src/client/memobase-go/core/types.go)
- [src/client/memobase-go/core/types_test.go](src/client/memobase-go/core/types_test.go)
- [src/client/memobase-go/core/user.go](src/client/memobase-go/core/user.go)
- [src/client/memobase-go/core/user_test.go](src/client/memobase-go/core/user_test.go)
- [src/client/memobase-go/examples/main.go](src/client/memobase-go/examples/main.go)
- [src/client/memobase-go/go.mod](src/client/memobase-go/go.mod)
- [src/client/memobase-go/go.sum](src/client/memobase-go/go.sum)
- [src/client/memobase-go/network/network.go](src/client/memobase-go/network/network.go)
- [src/client/memobase-ts/README.md](src/client/memobase-ts/README.md)
- [src/client/memobase-ts/jsr.json](src/client/memobase-ts/jsr.json)
- [src/client/memobase-ts/package-lock.json](src/client/memobase-ts/package-lock.json)
- [src/client/memobase-ts/package.json](src/client/memobase-ts/package.json)
- [src/client/memobase-ts/src/client.ts](src/client/memobase-ts/src/client.ts)
- [src/client/memobase-ts/src/types.ts](src/client/memobase-ts/src/types.ts)
- [src/client/memobase-ts/src/user.ts](src/client/memobase-ts/src/user.ts)
- [src/client/memobase-ts/tests/client.test.ts](src/client/memobase-ts/tests/client.test.ts)
- [src/client/memobase-ts/tests/user.test.ts](src/client/memobase-ts/tests/user.test.ts)
- [src/client/memobase/__init__.py](src/client/memobase/__init__.py)
- [src/client/memobase/core/async_entry.py](src/client/memobase/core/async_entry.py)
- [src/client/memobase/core/entry.py](src/client/memobase/core/entry.py)
- [src/client/memobase/core/user.py](src/client/memobase/core/user.py)
- [src/client/tests/conftest.py](src/client/tests/conftest.py)
- [src/client/tests/test_blob.py](src/client/tests/test_blob.py)
- [src/client/tests/test_user.py](src/client/tests/test_user.py)
- [src/client/tests/test_user_async.py](src/client/tests/test_user_async.py)
- [src/server/api/memobase_server/llms/openai_model_llm.py](src/server/api/memobase_server/llms/openai_model_llm.py)

</details>



The Memobase Client SDKs provide programmatic access to the Memobase API across multiple programming languages. These SDKs enable developers to integrate user memory functionality into AI applications, handling user profiles, conversation data, events, and context generation. The SDKs abstract the underlying REST API calls and provide language-specific interfaces for memory operations.

For information about the server-side API endpoints that these SDKs interact with, see [API Reference](#7). For details about the data models used throughout the SDKs, see [Data Models](#5).

## Available SDKs

Memobase provides official SDKs for three programming languages, each offering similar functionality with language-appropriate patterns and conventions.

| SDK | Package Name | Installation | Version |
|-----|--------------|--------------|---------|
| Python | `memobase` | `pip install memobase` | 0.0.27 |
| TypeScript/JavaScript | `@memobase/memobase` | `npm install @memobase/memobase` | 0.0.18 |
| Go | `memobase-go` | `go get github.com/memodb-io/memobase/src/client/memobase-go` | Latest |

Sources: [src/client/memobase/__init__.py:7-7](), [src/client/memobase-ts/package.json:2-3](), [src/client/memobase-go/go.mod:1-3]()

## SDK Architecture Overview

The following diagram shows how the client SDKs relate to the Memobase server architecture and the core entities defined in the code:

**Client SDK Architecture**
```mermaid
graph TB
    subgraph "Client Applications"
        PyApp["Python Application"]
        JSApp["JS/TS Application"]  
        GoApp["Go Application"]
    end
    
    subgraph "Python Code Space"
        MemoBaseClient["MemoBaseClient"]
        AsyncMemoBaseClient["AsyncMemoBaseClient"]
        User["User"]
        AsyncUser["AsyncUser"]
        ChatBlob["ChatBlob"]
    end
    
    subgraph "TypeScript Code Space"
        TSMemoBaseClient["MemoBaseClient"]
        TSUser["User"]
        TSBlob["Blob"]
        TSChatBlob["ChatBlob"]
    end
    
    subgraph "Go Code Space"
        GoMemoBaseClient["core.MemoBaseClient"]
        GoUser["core.User"]
        GoBlob["blob.BlobInterface"]
    end
    
    subgraph "Server API Layer"
        HealthCheck["/healthcheck"]
        UsersAPI["/users"]
        BlobsAPI["/blobs/insert/{user_id}"]
        ProfilesAPI["/users/profile/{user_id}"]
        BufferAPI["/users/buffer/{user_id}/{blob_type}"]
    end
    
    PyApp --> MemoBaseClient
    JSApp --> TSMemoBaseClient
    GoApp --> GoMemoBaseClient
    
    MemoBaseClient --> User
    AsyncMemoBaseClient --> AsyncUser
    TSMemoBaseClient --> TSUser
    GoMemoBaseClient --> GoUser
    
    User -- "httpx.Client" --> UsersAPI
    AsyncUser -- "httpx.AsyncClient" --> BlobsAPI
    TSUser -- "fetch" --> ProfilesAPI
    GoUser -- "http.Client" --> BufferAPI
```

Sources: [src/client/memobase/core/entry.py:29-48](), [src/client/memobase/core/async_entry.py:28-47](), [src/client/memobase-ts/src/client.ts:5-25](), [src/client/memobase-go/core/user.go:14-18]()

## Core SDK Operations

All SDKs provide a consistent set of operations mapped to the underlying REST API. The following diagram illustrates the relationship between SDK methods and API endpoints:

**SDK Method to API Endpoint Mapping**
```mermaid
graph LR
    subgraph "Client SDK Methods"
        ping["ping()"]
        addUser["add_user() / addUser()"]
        insert["insert() / Insert()"]
        profile["profile() / Profile()"]
        event["event() / Event()"]
        context["context() / Context()"]
        flush["flush() / Flush()"]
    end
    
    subgraph "Server API Endpoints"
        R_health["/healthcheck"]
        R_users["/users"]
        R_blobs["/blobs/insert/{user_id}"]
        R_profile["/users/profile/{user_id}"]
        R_event["/users/event/{user_id}"]
        R_context["/users/context/{user_id}"]
        R_buffer["/users/buffer/{user_id}/{blob_type}"]
    end
    
    ping --> R_health
    addUser --> R_users
    insert --> R_blobs
    profile --> R_profile
    event --> R_event
    context --> R_context
    flush --> R_buffer
```

Sources: [src/client/memobase/core/entry.py:54-108](), [src/client/memobase/core/entry.py:136-240](), [src/client/memobase-ts/src/client.ts:38-120](), [src/client/memobase-go/core/user.go:20-155]()

## SDK Sub-pages

For detailed documentation on each SDK, please refer to the following pages:

### [Python SDK](#4.1)
Covers the `MemoBaseClient` and `AsyncMemoBaseClient` classes. Details how to use `ChatBlob`, `SummaryBlob`, and `DocBlob` with both synchronous and asynchronous `User` instances.
For details, see [Python SDK](#4.1).

### [JavaScript/TypeScript SDK](#4.2)
Covers the Node.js/Deno compatible SDK using `fetch` and `zod` for type safety. Includes details on `MemoBaseClient` and `User` classes in the `@memobase/memobase` package.
For details, see [JavaScript/TypeScript SDK](#4.2).

### [Go SDK](#4.3)
Covers the Go implementation, including `core.MemoBaseClient` and `core.User`. Details the `blob.BlobInterface` and how to perform CRUD operations in Go.
For details, see [Go SDK](#4.3).

### [Usage Patterns and Best Practices](#4.4)
Explains common strategies for integrating Memobase into your application, including when to `flush` buffers, how to optimize `context` generation for LLM token limits, and using the OpenAI patch for seamless memory integration.
For details, see [Usage Patterns and Best Practices](#4.4).

## Authentication and Configuration

All SDKs use Bearer token authentication and support both environment variable and explicit configuration:

| Configuration | Environment Variable | Default Value |
|---------------|---------------------|---------------|
| API Key | `MEMOBASE_API_KEY` | Required |
| Project URL | `MEMOBASE_PROJECT_URL` | `https://api.memobase.dev` |
| API Version | - | `api/v1` |

Sources: [src/client/memobase/core/entry.py:30-48](), [src/client/memobase-ts/src/client.ts:9-25](), [src/client/memobase-go/core/client_test.go:12-14]()

## Error Handling

All SDKs implement consistent error handling patterns:
- HTTP errors are caught and logged or wrapped in SDK-specific exception types.
- Network timeouts default to 60 seconds (in Python/httpx).
- Authentication failures return clear error messages if the `api_key` is missing.

Sources: [src/client/memobase/core/entry.py:37-39](), [src/client/memobase/core/entry.py:47-47](), [src/client/memobase-ts/src/client.ts:16-18]()

---

