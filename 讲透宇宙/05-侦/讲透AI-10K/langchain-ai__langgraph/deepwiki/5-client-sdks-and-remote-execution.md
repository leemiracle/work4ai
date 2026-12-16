<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langgraph · page 5 Client SDKs and Remote Execution · fetched 2026-11-19 -->

# Client SDKs and Remote Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/sdk-py/langgraph_sdk/__init__.py](libs/sdk-py/langgraph_sdk/__init__.py)
- [libs/sdk-py/langgraph_sdk/auth/__init__.py](libs/sdk-py/langgraph_sdk/auth/__init__.py)
- [libs/sdk-py/langgraph_sdk/auth/exceptions.py](libs/sdk-py/langgraph_sdk/auth/exceptions.py)
- [libs/sdk-py/langgraph_sdk/auth/types.py](libs/sdk-py/langgraph_sdk/auth/types.py)
- [libs/sdk-py/langgraph_sdk/client.py](libs/sdk-py/langgraph_sdk/client.py)
- [libs/sdk-py/langgraph_sdk/schema.py](libs/sdk-py/langgraph_sdk/schema.py)
- [libs/sdk-py/pyproject.toml](libs/sdk-py/pyproject.toml)
- [libs/sdk-py/tests/test_auth.py](libs/sdk-py/tests/test_auth.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the client SDKs and remote execution capabilities for interacting with deployed LangGraph applications. The SDK layer enables programmatic access to remote graph deployments from Python and JavaScript/TypeScript applications, handling resource lifecycle management, real-time streaming, authentication, and remote graph composition.

For deep technical details, refer to the following child pages:
- [Python SDK](#5.1) — Detailed documentation for `LangGraphClient`, `SyncLangGraphClient`, factory functions, and resource clients (`AssistantsClient`, `ThreadsClient`, `RunsClient`, `CronClient`, `StoreClient`).
- [JavaScript/TypeScript SDK and JS Examples](#5.2) — Reference for the JS/TS SDK and integration testing projects (`js-examples`, `js-monorepo-example`).
- [HTTP Client and Streaming](#5.3) — Transports (`HttpClient`, SSE, WebSockets), stream controllers, decoders, and v3 thread-centric streaming projections.
- [Authentication, Authorization and Encryption](#5.4) — `Auth` class, `@auth.authenticate` / `@auth.on` decorators, `AuthContext`, handler precedence, and the `Encryption` API.
- [Data Models and Schemas](#5.5) — `TypedDict` schemas for Assistants, Threads, Runs, Cron, Item, StreamPart, and Command/Send structures (`langgraph_sdk.schema`).
- [RemoteGraph](#5.6) — The `RemoteGraph` class, `PregelProtocol` implementation, and using remote graphs as nodes.

For deployment tooling and server configurations, see [CLI and Deployment](#6) and [Server API](#7).

Sources: [libs/sdk-py/langgraph_sdk/client.py:1-8](), [libs/sdk-py/pyproject.toml:1-10]()

---

## Client Architecture Overview

The LangGraph SDK ecosystem provides multi-language client libraries that communicate with deployed LangGraph application servers over HTTP, Server-Sent Events (SSE), and WebSockets.

Title: Multi-Language Client Architecture and Code Mapping
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        PythonApplication["Python Application Client"]
        JSApplication["JavaScript/TypeScript Application"]
        ReactUI["React UI Components"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        subgraph PySDK["libs/sdk-py/langgraph_sdk"]
            GetClient["get_client() / get_sync_client()<br/>libs/sdk-py/langgraph_sdk/client.py:53"]
            LangGraphClientClass["LangGraphClient / SyncLangGraphClient<br/>libs/sdk-py/langgraph_sdk/client.py:16"]
            SubClients["AssistantsClient, ThreadsClient, RunsClient, CronClient, StoreClient<br/>libs/sdk-py/langgraph_sdk/client.py:12-21"]
            HttpClient["HttpClient / SyncHttpClient<br/>libs/sdk-py/langgraph_sdk/client.py:18"]
        end

        subgraph ProtocolSpace["Protocols & Serialization"]
            Orjson["orjson<br/>libs/sdk-py/pyproject.toml:16"]
            Httpx["httpx<br/>libs/sdk-py/pyproject.toml:15"]
            Websockets["websockets<br/>libs/sdk-py/pyproject.toml:19"]
        end
    end

    PythonApplication --> GetClient
    GetClient --> LangGraphClientClass
    LangGraphClientClass --> SubClients
    SubClients --> HttpClient
    HttpClient --> Httpx
    HttpClient --> Orjson
    HttpClient --> Websockets

    JSApplication --> JSClient
    ReactUI --> JSClient
```
Sources: [libs/sdk-py/langgraph_sdk/client.py:1-55](), [libs/sdk-py/pyproject.toml:14-20]()

---

## Python and JavaScript SDKs

The Python SDK (`langgraph-sdk`) exposes asynchronous and synchronous client factories—`get_client()` and `get_sync_client()`—which initialize the top-level `LangGraphClient` and `SyncLangGraphClient` classes [libs/sdk-py/langgraph_sdk/client.py:16-26](). These clients group operations into domain-specific resource clients: `assistants`, `threads`, `runs`, `cron`, and `store`.

Similarly, the JavaScript/TypeScript SDK provides isomorphic client structures for querying Assistants, managing Threads, launching Runs, scheduling Cron jobs, and interacting with the persistent Store. For details, see [Python SDK](#5.1) and [JavaScript/TypeScript SDK and JS Examples](#5.2).

Sources: [libs/sdk-py/langgraph_sdk/client.py:12-31](), [libs/sdk-py/pyproject.toml:5-20]()

---

## HTTP Transport and Streaming Subsystem

Communication relies on `HttpClient` (and `SyncHttpClient`) using `httpx` for standard REST calls, `websockets` for real-time channels, and Server-Sent Events (SSE) for streaming graph execution updates [libs/sdk-py/pyproject.toml:15-19](). 

The v3 thread-centric streaming subsystem (`client.threads.stream()`) multiplexes multiple typed consumers over a single persistent SSE connection. For details on decoders, multi-cursor buffering, and error handling, see [HTTP Client and Streaming](#5.3).

Sources: [libs/sdk-py/pyproject.toml:14-20](), [libs/sdk-py/langgraph_sdk/client.py:18]()

---

## Authentication, Authorization and Encryption

Server-side security is managed via the `Auth` class and `Encryption` utilities exposed by the SDK [libs/sdk-py/langgraph_sdk/__init__.py:1-5](). Developers define custom authentication via `@auth.authenticate` handlers and fine-grained authorization rules via `@auth.on` decorators [libs/sdk-py/langgraph_sdk/auth/__init__.py:13-94](). 

Incoming requests are evaluated against `AuthContext` policies, supporting resource filtering, namespace scoping, and integration with LangGraph Studio user models. For details, see [Authentication, Authorization and Encryption](#5.4).

Sources: [libs/sdk-py/langgraph_sdk/__init__.py:1-20](), [libs/sdk-py/langgraph_sdk/auth/__init__.py:13-107]()

---

## Data Models and Schemas

All payloads exchanged between client SDKs and the LangGraph API server conform to strict type definitions located in `langgraph_sdk.schema` [libs/sdk-py/langgraph_sdk/schema.py:1](). These include `TypedDict` schemas for Assistants, Threads, Runs, Cron jobs, store items (`Item`), stream event structures (`StreamPart`), and runtime commands (`Command`, `Send`). For details, see [Data Models and Schemas](#5.5).

Sources: [libs/sdk-py/langgraph_sdk/schema.py:1-10](), [libs/sdk-py/langgraph_sdk/schema.py:212-221]()

---

## RemoteGraph Abstraction

The `RemoteGraph` class implements the `PregelProtocol` interface, allowing a deployed remote graph to be invoked or streamed as if it were a local graph node. 

Title: RemoteGraph Execution and Pregel Protocol Integration
```mermaid
graph TB
    subgraph NaturalLanguage["Distributed Graph Architecture"]
        LocalEngine["Local Pregel Engine"]
        RemoteNodeRef["RemoteGraph Node"]
    end

    subgraph CodeEntities["Code Entity Space"]
        subgraph RemoteModule["langgraph.pregel.remote"]
            RemoteGraphClass["RemoteGraph<br/>libs/langgraph/pregel/remote.py"]
            PregelProto["PregelProtocol<br/>libs/langgraph/pregel/protocol.py"]
        end

        subgraph ClientSdk["langgraph_sdk"]
            RunsClient["RunsClient.stream()<br/>libs/sdk-py/langgraph_sdk/_async/runs.py"]
            AsyncClient["LangGraphClient<br/>libs/sdk-py/langgraph_sdk/client.py:16"]
        end
    end

    LocalEngine --> RemoteNodeRef
    RemoteNodeRef --> RemoteGraphClass
    RemoteGraphClass --> PregelProto
    RemoteGraphClass --> RunsClient
    RunsClient --> AsyncClient
```
Sources: [libs/sdk-py/langgraph_sdk/client.py:16](), [libs/sdk-py/langgraph_sdk/schema.py:51-63]()

For full implementation details on `RemoteGraph` and subgraph composition, see [RemoteGraph](#5.6).

---

