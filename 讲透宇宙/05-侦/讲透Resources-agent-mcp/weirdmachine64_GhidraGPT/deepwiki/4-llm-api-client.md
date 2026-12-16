<!-- source: DeepWiki mcp.deepwiki.com · repo weirdmachine64/GhidraGPT · page 4 LLM API Client · fetched 2026-11-16 -->

# LLM API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/service/APIClient.java](src/main/java/ghidragpt/service/APIClient.java)

</details>



The `APIClient` service serves as the central gateway for all communication between GhidraGPT and Large Language Model (LLM) providers. It abstracts the complexities of multiple vendor APIs into a unified interface, supporting both synchronous requests and real-time Server-Sent Events (SSE) streaming.

### Architecture Overview

The `APIClient` is designed around a provider-agnostic core that manages an `OkHttpClient` instance and handles request orchestration. It supports a wide range of providers including OpenAI, Anthropic, Google Gemini, Ollama, and various OpenAI-compatible endpoints.

#### System Context Diagram
This diagram illustrates how the `APIClient` bridges the "Natural Language Space" (LLM Responses) with the "Code Entity Space" (Ghidra Services).

```mermaid
graph TD
    subgraph "Natural Language Space (LLM Providers)"
        [OpenAI_API]
        [Anthropic_API]
        [Ollama_Local_API]
    end

    subgraph "GhidraGPT Service Layer"
        [APIClient]
        [StreamCallback_Interface]
    end

    subgraph "Code Entity Space (Ghidra)"
        [CodeAnalysis_Service]
        [GhidraGPT_Console]
    end

    [CodeAnalysis_Service] -- "sendRequest(prompt, callback)" --> [APIClient]
    [APIClient] -- "HTTP POST (JSON)" --> [OpenAI_API]
    [APIClient] -- "HTTP POST (JSON)" --> [Anthropic_API]
    [APIClient] -- "HTTP POST (JSON)" --> [Ollama_Local_API]
    
    [APIClient] -- "onPartialResponse(text)" --> [StreamCallback_Interface]
    [StreamCallback_Interface] -- "SwingUtilities.invokeLater" --> [GhidraGPT_Console]
```
**Sources:**
- `ghidragpt.service.APIClient` [src/main/java/ghidragpt/service/APIClient.java:19-32]()
- `ghidragpt.service.APIClient.StreamCallback` [src/main/java/ghidragpt/service/APIClient.java:558-562]()
- `ghidragpt.service.CodeAnalysis` [src/main/java/ghidragpt/service/CodeAnalysis.java:114-118]()

---

### Provider Abstraction & Routing

The `APIClient` uses a `GPTProvider` enum to route requests to the appropriate endpoint and format the payload according to the provider's specific requirements. While many modern providers follow the OpenAI chat-completions wire format, others like Anthropic and Ollama require specialized handling.

| Provider | Endpoint Type | Default Model |
| :--- | :--- | :--- |
| `OPENAI` | OpenAI Native | `gpt-4` |
| `ANTHROPIC` | Anthropic Messages | `claude-3-5-sonnet-20240620` |
| `GEMINI` | OpenAI Compatible | `gemini-2.5-flash` |
| `OLLAMA` | Local JSONL | `llama3` |
| `OPENAI_COMPATIBLE` | Custom URL | User Defined |

For detailed information on how requests are routed and the specific Data Transfer Objects (DTOs) used for each provider, see **[Provider Routing & Request Formatting (#4.1)]()**.

**Sources:**
- `ghidragpt.service.APIClient.GPTProvider` [src/main/java/ghidragpt/service/APIClient.java:59-61]()
- `ghidragpt.service.APIClient` (Default Models) [src/main/java/ghidragpt/service/APIClient.java:38-45]()

---

### Streaming Architecture

To provide a responsive user experience, GhidraGPT utilizes streaming responses. As the LLM generates tokens, they are immediately pushed to the `GhidraGPT Console` via the `StreamCallback` interface. This prevents the Ghidra UI from freezing during long analysis tasks.

#### Request Flow & Streaming Bridge
This diagram shows the lifecycle of a request from the `CodeAnalysis` service through the `APIClient` to the streaming parsers.

```mermaid
sequenceDiagram
    participant CA as "CodeAnalysis"
    participant AC as "APIClient"
    participant HTTP as "OkHttpClient"
    participant Parser as "StreamingParser (OpenAI/Anthropic/Ollama)"
    
    CA->>AC: sendRequest(prompt, callback)
    AC->>HTTP: newCall(request).execute()
    HTTP-->>AC: Response (Stream)
    
    loop Until [DONE] or Stream End
        AC->>Parser: parseLine(line)
        Parser->>CA: callback.onPartialResponse(token)
    end
    
    AC->>CA: callback.onComplete(fullText)
```

The `APIClient` manages the `OkHttpClient` lifecycle, including configurable timeouts (default 30 seconds) and connection pooling. It implements three distinct streaming protocols:
1.  **OpenAI-style**: SSE with `data:` prefixes and a `[DONE]` signal.
2.  **Anthropic**: SSE with `content_block_delta` events.
3.  **Ollama**: Line-by-line JSONL streaming.

For details on the implementation of these parsers and the HTTP lifecycle, see **[Streaming Response Processing (#4.2)]()**.

**Sources:**
- `ghidragpt.service.APIClient.sendRequest` [src/main/java/ghidragpt/service/APIClient.java:171-248]()
- `ghidragpt.service.APIClient.rebuildHttpClient` [src/main/java/ghidragpt/service/APIClient.java:107-114]()
- `ghidragpt.service.APIClient` (Timeouts) [src/main/java/ghidragpt/service/APIClient.java:34-37]()

---

### Model Discovery

The `APIClient` provides a `fetchModels()` method that allows the `ConfigurationPanel` to dynamically populate the available models for a given provider. 

- **OpenRouter**: Fetches a comprehensive list of models from their metadata API.
- **Ollama**: Queries the local `/api/tags` endpoint to list locally installed models.
- **OpenAI-Compatible**: Attempts to query the `/v1/models` endpoint if supported by the custom URL.

**Sources:**
- `ghidragpt.service.APIClient.fetchModels` [src/main/java/ghidragpt/service/APIClient.java:420-520]()
- `ghidragpt.ui.ConfigurationPanel.updateModelList` [src/main/java/ghidragpt/ui/ConfigurationPanel.java:312-325]()

---

