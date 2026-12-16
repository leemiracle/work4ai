<!-- source: DeepWiki mcp.deepwiki.com · repo oobabooga/textgen · page 5 OpenAI-Compatible API · fetched 2026-11-19 -->

# OpenAI-Compatible API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/12 - OpenAI API.md](docs/12 - OpenAI API.md)
- [modules/api/completions.py](modules/api/completions.py)
- [modules/api/models.py](modules/api/models.py)
- [modules/api/script.py](modules/api/script.py)
- [modules/api/typing.py](modules/api/typing.py)
- [modules/exllamav3.py](modules/exllamav3.py)
- [modules/exllamav3_hf.py](modules/exllamav3_hf.py)

</details>



The text-generation-webui includes a high-performance, FastAPI-based API server designed as a drop-in replacement for the OpenAI and Anthropic APIs [docs/12 - OpenAI API.md:1-3](). It is 100% offline, private, and does not require an internet connection or external accounts [docs/12 - OpenAI API.md:5-9](). The API supports text completions, chat completions (including tool calling), multimodal vision inputs, and image generation [docs/12 - OpenAI API.md:26-154]().

## Enabling the API

The API is disabled by default and must be explicitly enabled via command-line flags.

| Flag | Description |
| :--- | :--- |
| `--api` | Enables the FastAPI server on the default port (5000) [docs/12 - OpenAI API.md:12](). |
| `--api-port` | Specifies a custom port for the API server [docs/12 - OpenAI API.md:16](). |
| `--api-key` | Sets a Bearer token requirement for authentication [docs/12 - OpenAI API.md:18](). |
| `--listen` | Allows connections from other devices on the local network [docs/12 - OpenAI API.md:15](). |
| `--public-api` | Generates a public Cloudflare tunnel URL for remote access [docs/12 - OpenAI API.md:14](). |

Sources: [docs/12 - OpenAI API.md:10-19]()

## System Architecture

The API server is built on `FastAPI` and `uvicorn` [modules/api/script.py:11-12](). It interacts with the global state maintained in `modules/shared.py` to access the currently loaded model and tokenizer [modules/api/script.py:27]().

### API Server Component Map

The following diagram shows how the FastAPI routes map to the underlying generation logic.

```mermaid
graph TD
    subgraph "FastAPI Server (modules/api/script.py)"
        R_Chat["/v1/chat/completions"]
        R_Comp["/v1/completions"]
        R_Models["/v1/internal/model/*"]
        R_Logits["/v1/internal/logits"]
    end

    subgraph "Inference Logic"
        G_Chat["generate_chat_reply()"]
        G_Base["generate_reply()"]
        M_Load["load_model()"]
    end

    subgraph "Global State"
        S_Model["shared.model"]
        S_Args["shared.args"]
    end

    R_Chat --> G_Chat
    R_Comp --> G_Base
    R_Models --> M_Load
    G_Chat --> S_Model
    G_Base --> S_Model
    M_Load --> S_Model
    S_Args -.-> R_Chat
```
Sources: [modules/api/script.py:20-30](), [modules/api/completions.py:18-27](), [modules/api/models.py:4-5]()

## Authentication & Security

Authentication is handled via dependency injection in FastAPI. If an `--api-key` is provided at startup, the `verify_api_key` function checks the `Authorization` header for a matching `Bearer` token [modules/api/script.py:68-71]().

For administrative actions, such as loading or unloading models via the API, a separate `--admin-key` can be configured to restrict access to sensitive endpoints [modules/api/script.py:74-77](). By default, the server is strict about host headers, only allowing `localhost` or `127.0.0.1` unless `--listen` or `--public-api` is enabled [modules/api/script.py:144-155]().

Sources: [modules/api/script.py:68-97](), [modules/api/script.py:144-155]()

## Streaming Support

The API supports Server-Sent Events (SSE) for real-time streaming of tokens. When the `stream: true` parameter is passed in a request, the server uses `EventSourceResponse` to yield tokens as they are generated [modules/api/script.py:168-192]().

The streaming implementation includes a disconnect monitor. If a client closes the connection, the server catches the `http.disconnect` event and signals a `stop_event` to halt the inference engine immediately, preventing wasted VRAM/compute [modules/api/script.py:59-66](), [modules/api/script.py:175-190]().

Sources: [modules/api/script.py:59-66](), [modules/api/script.py:168-192]()

## API Endpoint Groups

The API is divided into standard OpenAI-compatible endpoints and internal utility endpoints for managing the web UI state remotely.

### Chat & Completions
These endpoints handle the primary text generation tasks. They support:
* **Chat Completions**: Instruction-following and character-based chat [docs/12 - OpenAI API.md:40-78]().
* **Tool Calling**: Model-agnostic tool use and MCP integration [modules/api/completions.py:15]().
* **Multimodal**: Processing images via `image_url` for supported backends like `llama.cpp` and `ExLlamaV3` [docs/12 - OpenAI API.md:80-140]().

For details, see [Chat & Completions Endpoints](#5.1).

### Internal & Utility
These endpoints provide control over the server and access to model internals:
* **Model Management**: Listing, loading, and unloading models or LoRAs [modules/api/models.py:17-91]().
* **Tokenization**: Encoding and decoding text to/from token IDs [modules/api/script.py:24]().
* **Logits**: Accessing raw probability distributions for research and debugging [modules/api/script.py:21]().
* **Image Generation**: Generating images using Diffusers-based models [docs/12 - OpenAI API.md:142-170]().

For details, see [Internal & Utility Endpoints](#5.2).

### Endpoint Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as script.py
    participant Logic as completions.py
    participant Backend as text_generation.py

    Client->>FastAPI: POST /v1/chat/completions (stream=true)
    FastAPI->>Logic: stream_completions(request_data)
    Logic->>Backend: generate_reply()
    loop Generation
        Backend-->>Logic: Yield Token
        Logic-->>FastAPI: Format SSE Data
        FastAPI-->>Client: data: {"choices": [...]}
    end
    FastAPI-->>Client: data: [DONE]
```
Sources: [modules/api/script.py:174-192](), [modules/api/completions.py:27](), [modules/text_generation.py:27]()

---

