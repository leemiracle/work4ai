<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama · page 3 API Reference · fetched 2026-11-26 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/client.go](api/client.go)
- [api/client_test.go](api/client_test.go)
- [api/types.go](api/types.go)
- [cmd/cmd.go](cmd/cmd.go)
- [cmd/cmd_test.go](cmd/cmd_test.go)
- [cmd/interactive.go](cmd/interactive.go)
- [cmd/interactive_test.go](cmd/interactive_test.go)
- [docs/api.md](docs/api.md)
- [docs/api/introduction.mdx](docs/api/introduction.mdx)
- [docs/capabilities/decision.mdx](docs/capabilities/decision.mdx)
- [docs/openapi.yaml](docs/openapi.yaml)
- [server/images.go](server/images.go)
- [server/images_test.go](server/images_test.go)
- [server/routes.go](server/routes.go)
- [server/routes_test.go](server/routes_test.go)

</details>



## Purpose and Scope

This page is a high-level guide to Ollama’s HTTP API: native model and inference endpoints, compatibility layers, and authentication. It connects each area to a child page for endpoint schemas and implementation details. The Go `api` package provides client-side access to the service, and `api/types.go` defines request types such as `GenerateRequest` and `ChatRequest`. [api/client.go:1-5](), [api/types.go:62-68](), [api/types.go:138-147]()

Sources: [api/client.go:1-5](), [api/types.go:62-68](), [api/types.go:138-147]()

## API Overview

Ollama’s server package uses Gin, and its `Server` type holds the scheduler and request-related state. The API includes native inference and model-management areas, compatibility APIs, and the System One decision endpoint; the child pages below cover each area. [server/routes.go:29-46](), [server/routes.go:108-116](), [server/routes_test.go:73-89]()

The client sends JSON requests and can consume streaming responses. Its `do` method sets JSON headers, while `stream` requests NDJSON and scans the response incrementally. [api/client.go:96-166](), [api/client.go:170-221]()

**Diagram: API concepts mapped to code entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Caller["API caller"]
        Inference["Text generation or chat"]
        Decisions["Decision questions"]
    end

    subgraph "Code Entity Space"
        Client["api.Client"]
        GenerateRequest["api.GenerateRequest"]
        ChatRequest["api.ChatRequest"]
        GenerateHandler["Server.GenerateHandler"]
        ChatHandler["Server.ChatHandler"]
        SystemOneHandler["Server.SystemOneHandler"]
    end

    Caller --> Client
    Inference --> GenerateRequest
    Inference --> ChatRequest
    Client --> GenerateHandler
    Client --> ChatHandler
    Decisions --> SystemOneHandler
```

Sources: [api/client.go:36-41](), [api/types.go:62-68](), [api/types.go:138-147](), [server/routes_test.go:73-89]()

## Request and Response Conventions

- **Base URL**: The client can be configured from `OLLAMA_HOST`; the API documentation describes the local server default as `http://localhost:11434`. [api/client.go:65-79](), [docs/openapi.yaml:10-13]()
- **Content types**: The client sets `Content-Type: application/json` for requests. Non-streaming calls request JSON; streaming calls request `application/x-ndjson`. [api/client.go:132-139](), [api/client.go:198-205]()
- **Streaming**: The API documentation describes streaming JSON responses and notes that supported endpoints can return a single object when `stream` is false. [docs/api.md:30-32]()
- **Durations**: The API documentation states that durations are returned in nanoseconds. [docs/api.md:26-28]()
- **Model names**: Names use a `model:tag` convention; a namespace may also be present, and the tag may be omitted. [docs/api.md:22-25]()

Sources: [api/client.go:65-79](), [api/client.go:132-139](), [api/client.go:198-205](), [docs/api.md:22-32](), [docs/openapi.yaml:10-13]()

## Model Management API

For details on model creation, pull, push, copy, delete, and listing—including schemas—see [Model Management API](#3.1). The API documentation lists these operations alongside inference and model-information endpoints. [docs/api.md:5-18]()

Sources: [docs/api.md:5-18]()

## Generation and Chat API

For `/api/generate` and `/api/chat`, including streaming, message formats, thinking, log probabilities, and response fields, see [Generation and Chat API](#3.2). The request types expose options such as `Think`, `Logprobs`, and `TopLogprobs`; generation also accepts a prompt and optional images. [api/types.go:62-135](), [api/types.go:138-187]()

**Diagram: Inference requests mapped to code entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Prompt["Prompt completion"]
        Conversation["Chat conversation"]
    end

    subgraph "Code Entity Space"
        GenerateRequest["api.GenerateRequest"]
        ChatRequest["api.ChatRequest"]
        GenerateHandler["Server.GenerateHandler"]
        ChatHandler["Server.ChatHandler"]
        Stream["Client.stream"]
    end

    Prompt --> GenerateRequest
    Conversation --> ChatRequest
    GenerateRequest --> GenerateHandler
    ChatRequest --> ChatHandler
    GenerateHandler --> Stream
    ChatHandler --> Stream
```

Sources: [api/types.go:62-135](), [api/types.go:138-187](), [api/client.go:170-221](), [server/routes_test.go:73-89]()

## Embedding API

For `/api/embed`, including text and multimodal inputs, truncation, and normalization, see [Embedding API](#3.3). The server tests exercise `EmbedHandler` with an `api.EmbedRequest`; the API documentation also lists embedding generation as an endpoint. [server/routes_test.go:73-89](), [docs/api.md:5-18]()

Sources: [server/routes_test.go:73-89](), [docs/api.md:5-18]()

## OpenAI Compatibility Layer

For OpenAI-compatible endpoints, request transformation, response compaction, and streaming, see [OpenAI Compatibility Layer](#3.4). The supplied API documentation identifies native endpoints; consult the child page for the compatibility layer’s endpoint and behavior details.

Sources: [docs/api.md:5-18]()

## Anthropic Compatibility Layer

For Anthropic Messages API compatibility—including thinking blocks, tool calling, web search, and streaming—see [Anthropic Compatibility Layer](#3.5). The supplied code excerpts establish the broader server and client API context but do not show the Anthropic route implementation.

Sources: [server/routes.go:29-46](), [api/client.go:36-41]()

## Authentication and API Keys

For `ollama signin`, SSH key signing, API keys, and `OLLAMA_API_KEY`, see [Authentication and API Keys](#3.6). The client signs a timestamped challenge when authentication is enabled or when its destination hostname is `ollama.com`, and sends the resulting token in the `Authorization` header. [api/client.go:88-94](), [api/client.go:116-143]()

Sources: [api/client.go:88-94](), [api/client.go:116-143]()

## Decision and Scoring API (System One)

For `/v1/systemone`, the `decision/` package, and choice, score, and noul question types, see [Decision and Scoring API (System One)](#3.7). The server test suite exercises `SystemOneHandler`, and the decision capability documentation describes the endpoint’s classification and scoring use cases. [server/routes_test.go:73-89](), [docs/capabilities/decision.mdx:5-6](), [docs/capabilities/decision.mdx:71-110]()

Sources: [server/routes_test.go:73-89](), [docs/capabilities/decision.mdx:5-6](), [docs/capabilities/decision.mdx:71-110]()

---

