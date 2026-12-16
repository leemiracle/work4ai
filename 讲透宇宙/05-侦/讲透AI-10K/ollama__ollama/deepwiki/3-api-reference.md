<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama · page 3 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/api/introduction.mdx](docs/api/introduction.mdx)
- [docs/capabilities/decision.mdx](docs/capabilities/decision.mdx)
- [docs/cloud.mdx](docs/cloud.mdx)
- [docs/faq.mdx](docs/faq.mdx)
- [docs/openapi.yaml](docs/openapi.yaml)

</details>



This document provides a high-level reference for Ollama's HTTP REST API. It covers native endpoints for model inference (`/api/generate`, `/api/chat`, `/api/embed`), decision scoring (`/v1/systemone`), model management (`/api/create`, `/api/pull`, `/api/push`, etc.), compatibility layers (`/v1/`), and authentication mechanisms. For deep technical implementation details, request/response schemas, and advanced features, refer to the respective child pages.

Sources: [docs/api.md:5-19](), [docs/api/introduction.mdx:13-23]()

## API Overview

Ollama exposes an HTTP REST API implemented using the Gin framework [server/routes.go:30-116](). The API server accepts JSON payloads and returns either single JSON structures or newline-delimited JSON (NDJSON) data streams when streaming is enabled [api/client.go:170-204](). Requests are routed through middleware layers handling CORS and client authentication [server/routes.go:30-70]().

Diagram: Core API Architecture Routing
```mermaid
graph TB
    subgraph "Natural Language Space"
        CLI["CLIClient"]
        SDK["SDKClient"]
        OpenAI["OpenAIClient"]
    end
    
    subgraph "Code Entity Space"
        Router["server.Router<br/>server/routes.go:30"]
        CORS["CORSMiddleware<br/>server/routes.go:50"]
        Auth["AuthMiddleware<br/>server/auth.go:15"]
        Generate["POST /api/generate<br/>server.GenerateHandler"]
        Chat["POST /api/chat<br/>server.ChatHandler"]
        Embed["POST /api/embed<br/>server.EmbedHandler"]
        SystemOne["POST /v1/systemone<br/>decision.Handler"]
        ChatComp["POST /v1/chat/completions<br/>OpenAI Compatibility"]
        Anthropic["POST /v1/messages<br/>Anthropic Compatibility"]
    end
    
    CLI --> Router
    SDK --> Router
    OpenAI --> Router
    
    Router --> CORS
    CORS --> Auth
    Auth --> Generate
    Auth --> Chat
    Auth --> Embed
    Auth --> SystemOne
    Auth --> ChatComp
    Auth --> Anthropic
```
Sources: [server/routes.go:30-210](), [api/client.go:36-86](), [docs/api.md:5-19]()

## Request and Response Conventions

- **Base URL**: Local installations serve the API at `http://localhost:11434/api` [docs/api/introduction.mdx:13-17](). Cloud endpoints on `ollama.com` use `https://ollama.com/api` [docs/api/introduction.mdx:19-23]().
- **Content Types**: Requests expect `application/json` [api/client.go:137]() while responses are returned as `application/json` or newline-delimited JSON streams (`application/x-ndjson`) [api/client.go:204]().
- **Durations**: All time durations in response metadata are returned in nanoseconds [docs/api.md:26-28]().
- **Model Naming**: Model identifiers follow the `model:tag` format with optional namespaces (e.g., `example/model:latest`) [docs/api.md:22-25]().

Sources: [api/client.go:137-204](), [docs/api.md:20-28](), [docs/api/introduction.mdx:13-23]()

## Model Management API

For creating, pulling, pushing, copying, deleting, and listing local or cloud models with complete request/response schemas, see [Model Management API](#3.1).

The model management subsystem exposes endpoints such as `POST /api/create` for building models from Modelfiles, `POST /api/pull` and `POST /api/push` for registry interaction, `GET /api/tags` for cataloging local models, and `DELETE /api/delete` for removing model blobs from content-addressable storage [docs/api.md:9-15]().

Sources: [docs/api.md:9-15](), [docs/openapi.yaml:240-253]()

## Generation and Chat API

For detailed documentation on `/api/generate` and `/api/chat`, streaming formats, structured outputs, thinking/reasoning parameters, and response structures, see [Generation and Chat API](#3.2).

The generation pipeline handles prompt processing, context caching, and token sampling via the underlying runner processes [docs/openapi.yaml:68-119]().

Diagram: Generation Request Pipeline
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["UserPrompt"]
    end

    subgraph "Code Entity Space"
        Req["api.GenerateRequest<br/>docs/openapi.yaml:68"]
        Handler["server.GenerateHandler<br/>server/routes.go:194"]
        Parse["parseAndValidateModelRef<br/>server/routes.go:211"]
        Get["server.GetModel<br/>server/images.go:63"]
        Sched["server.Scheduler.scheduleRunner<br/>server/routes.go:205"]
        Runner["llm.LlamaServer.Completion<br/>server/routes.go:116"]
    end

    UserReq --> Req
    Req --> Handler
    Handler --> Parse
    Parse --> Get
    Get --> Sched
    Sched --> Runner
```
Sources: [docs/api.md:35-169](), [docs/openapi.yaml:68-163](), [server/routes.go:116-211]()

## Embedding API

For documentation on the `/api/embed` endpoint for generating text and multimodal vector embeddings, see [Embedding API](#3.3).

The embedding endpoint accepts single text inputs or batch string arrays and returns high-dimensional vector representations derived from the model's embedding layers [docs/openapi.yaml:457-474]().

Sources: [docs/api.md:16](), [docs/openapi.yaml:457-474]()

## OpenAI Compatibility Layer

For details on OpenAI-compatible endpoints including `/v1/chat/completions`, `/v1/embeddings`, `/v1/models`, and `/v1/responses`, see [OpenAI Compatibility Layer](#3.4).

This layer translates incoming OpenAI SDK requests into native Ollama internal structures, allowing seamless usage of existing tools and libraries [docs/api/openai-compatibility.mdx:5-9]().

Sources: [docs/api/openai-compatibility.mdx:5-19]()

## Anthropic Compatibility Layer

For documentation on Anthropic Messages API compatibility including thinking blocks, tool calling, web search integration, and streaming responses, see [Anthropic Compatibility Layer](#3.5).

The Anthropic adapter maps standard Claude API requests to Ollama's native chat and execution backend.

Sources: [docs/README.md:17](), [docs/docs.json:235]()

## Authentication and API Keys

For comprehensive details on authentication methods including `ollama signin` for cloud access, API key creation, and the `OLLAMA_API_KEY` environment variable, see [Authentication and API Keys](#3.6).

Registry and cloud operations utilize cryptographic signing via client keys and bearer token headers [api/client.go:88-94](), [docs/openapi.yaml:16-19]().

Sources: [api/client.go:88-130](), [docs/openapi.yaml:16-19](), [README.md:58]()

## Decision and Scoring API (System One)

For documentation on the `/v1/systemone` decision endpoint, the `decision/` package (clef, scoring types), and LLM score plumbing for choice, score, and noul question types, see [Decision and Scoring API (System One)](#3.7).

This API area coordinates advanced automated decision-making and scoring logic across specialized model architectures.

Sources: [server/routes.go:37](), [docs/docs.json:253]()

---

