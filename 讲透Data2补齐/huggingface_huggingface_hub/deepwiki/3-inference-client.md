<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/huggingface_hub · page 3 Inference Client · fetched 2026-11-22 -->

# Inference Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/inference.md](docs/source/en/guides/inference.md)
- [docs/source/en/package_reference/inference_client.md](docs/source/en/package_reference/inference_client.md)
- [src/huggingface_hub/inference/_client.py](src/huggingface_hub/inference/_client.py)
- [src/huggingface_hub/inference/_common.py](src/huggingface_hub/inference/_common.py)
- [src/huggingface_hub/inference/_generated/_async_client.py](src/huggingface_hub/inference/_generated/_async_client.py)
- [tests/test_inference_async_client.py](tests/test_inference_async_client.py)
- [tests/test_inference_client.py](tests/test_inference_client.py)
- [tests/test_init_lazy_loading.py](tests/test_init_lazy_loading.py)
- [utils/check_static_imports.py](utils/check_static_imports.py)
- [utils/generate_async_inference_client.py](utils/generate_async_inference_client.py)

</details>



The `InferenceClient` and `AsyncInferenceClient` classes serve as the unified Python interface for running machine learning inference across the Hugging Face Inference API, third-party serverless providers, dedicated Inference Endpoints, and local server runtimes [src/huggingface_hub/inference/_client.py:124-130](), [src/huggingface_hub/inference/_generated/_async_client.py:112-118](). This page provides a high-level overview of the inference architecture, request pipeline, client generation, and links to detailed child pages.

## Architecture and Request Pipeline

The client uses a provider-agnostic request pipeline where task calls are translated via provider helpers into standardized HTTP requests [src/huggingface_hub/inference/_client.py:288-343]().

Diagram: Natural Language Space to Code Entity Space - Inference Routing

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserReq[""User Request (Chat, Text Generation, Image)""]
    end

    subgraph "CodeEntitySpace"
        IC[""InferenceClient / AsyncInferenceClient<br/>(src/huggingface_hub/inference/_client.py)""]
        GetHelper[""get_provider_helper()<br/>(src/huggingface_hub/inference/_providers/__init__.py)""]
        TPH[""TaskProviderHelper<br/>(src/huggingface_hub/inference/_providers/_common.py)""]
        RP[""RequestParameters<br/>(src/huggingface_hub/inference/_common.py)""]
        Post[""client.post() / _inner_post()""]
    end

    UserReq --> IC
    IC --> GetHelper
    GetHelper --> TPH
    TPH --> RP
    RP --> Post
```
Sources: [src/huggingface_hub/inference/_client.py:124-236](), [src/huggingface_hub/inference/_providers/__init__.py:91-100](), [src/huggingface_hub/inference/_common.py:56-65]()

## Synchronous and Asynchronous Clients

`InferenceClient` is the primary synchronous client [src/huggingface_hub/inference/_client.py:124](), whereas `AsyncInferenceClient` mirrors its interface using `asyncio` and `httpx2` [src/huggingface_hub/inference/_generated/_async_client.py:112](). The asynchronous client is automatically generated from the synchronous codebase via `utils/generate_async_inference_client.py` [utils/generate_async_inference_client.py:15-71]().

Diagram: Natural Language Space to Code Entity Space - Client Code Generation

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Design[""Unified Sync/Async Client Design""]
    end

    subgraph "CodeEntitySpace"
        SyncClient["""_client.py<br/>(InferenceClient)"""]
        GenScript["""generate_async_inference_client.py<br/>(utils/generate_async_inference_client.py)"""]
        AsyncClient["""_async_client.py<br/>(AsyncInferenceClient)"""]
    end

    Design --> SyncClient
    SyncClient --> GenScript
    GenScript --> AsyncClient
```
Sources: [src/huggingface_hub/inference/_client.py:1-20](), [src/huggingface_hub/inference/_generated/_async_client.py:15-19](), [utils/generate_async_inference_client.py:15-71]()

---

## Child Pages & Detailed Topics

- **[Task Methods and Providers](#3.1)** — Covers task-specific methods (`text_generation`, `text_to_image`, etc.) and the provider routing system (`get_provider_helper`, `TaskProviderHelper`, `hf-inference`, `together`, `replicate`, `fal-ai`, etc.) and instructions for adding new providers.
- **[Streaming and Chat Completions](#3.2)** — Details Server-Sent Events (SSE) streaming parsers, the chat completion API, tool calling, structured outputs, and content coercion via `MimeBytes` [src/huggingface_hub/inference/_common.py:66-88]().
- **[Model Context Protocol (MCP)](#3.3)** — Explores `MCPClient`, the Agent architecture, the `tiny-agents` CLI, and usage patterns for tool-using agents.
- **[Generated Inference Types](#3.4)** — Documents the `_generated/types` dataclasses, synchronization from `huggingface.js` via `utils/generate_inference_types.py`, and validation workflows.
- **[Inference Endpoints](#3.5)** — Outlines dedicated Inference Endpoints, including the `InferenceEndpoint` lifecycle (deploy, pause, resume, scale-to-zero) and the `hf endpoints` CLI commands.

Sources: [src/huggingface_hub/inference/_client.py:124-236](), [src/huggingface_hub/inference/_generated/_async_client.py:112-185](), [src/huggingface_hub/inference/_common.py:56-88](), [utils/generate_async_inference_client.py:15-71]()

---

