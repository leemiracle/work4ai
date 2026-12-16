<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 13 LLM Provider Integration · fetched 2026-11-13 -->

# LLM Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/open_webui/functions.py](backend/open_webui/functions.py)
- [backend/open_webui/routers/ollama.py](backend/open_webui/routers/ollama.py)
- [backend/open_webui/routers/openai.py](backend/open_webui/routers/openai.py)
- [backend/open_webui/utils/access_control/__init__.py](backend/open_webui/utils/access_control/__init__.py)
- [backend/open_webui/utils/access_control/files.py](backend/open_webui/utils/access_control/files.py)
- [backend/open_webui/utils/chat.py](backend/open_webui/utils/chat.py)
- [backend/open_webui/utils/context_compaction.py](backend/open_webui/utils/context_compaction.py)
- [backend/open_webui/utils/embeddings.py](backend/open_webui/utils/embeddings.py)
- [backend/open_webui/utils/filter.py](backend/open_webui/utils/filter.py)
- [backend/open_webui/utils/misc.py](backend/open_webui/utils/misc.py)
- [backend/open_webui/utils/models.py](backend/open_webui/utils/models.py)
- [backend/open_webui/utils/payload.py](backend/open_webui/utils/payload.py)
- [backend/open_webui/utils/response.py](backend/open_webui/utils/response.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how Open WebUI connects chat requests to model providers and combines their models into a shared catalog. Provider routers handle upstream requests, while shared utilities support model discovery, access checks, payload configuration, and response handling. Custom function-based models can participate in the same catalog and request flow [backend/open_webui/routers/ollama.py:16-46](), [backend/open_webui/routers/openai.py:13-50](), [backend/open_webui/utils/models.py:56-87](), [backend/open_webui/functions.py:72-151]().

For details, see the child pages:
- [Model Aggregation and Discovery](#13.1)
- [Ollama Integration](#13.2)
- [OpenAI Integration](#13.3)
- [Model Configuration and Access](#13.4)
- [Pipeline and Function System](#13.5)

Sources: [backend/open_webui/routers/ollama.py:16-46](), [backend/open_webui/routers/openai.py:13-50](), [backend/open_webui/utils/models.py:56-87](), [backend/open_webui/functions.py:72-151]()

## Architecture Overview

The backend combines provider-specific routers with shared model utilities. `get_all_base_models` gathers enabled OpenAI-compatible and Ollama models alongside function models; `generate_chat_completion` coordinates model selection and dispatch, and provider routers perform upstream requests [backend/open_webui/utils/models.py:56-87](), [backend/open_webui/utils/chat.py:109-150]().

### System Architecture Diagram

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space: chat request to provider response"]
        User["UserChatRequest"] --> Chat["generate_chat_completion"]
        Chat --> Model["SelectedModel"]
        Model --> Router["ProviderRouter"]
        Router --> Upstream["UpstreamProviderAPI"]
        Upstream --> Result["StreamingOrJSONResponse"]
    end

    subgraph CodeEntitySpace["Code Entity Space: backend symbols"]
        ChatCode["backend/open_webui/utils/chat.py"]
        ModelCode["backend/open_webui/utils/models.py"]
        OllamaCode["backend/open_webui/routers/ollama.py"]
        OpenAICode["backend/open_webui/routers/openai.py"]
        FunctionCode["backend/open_webui/functions.py"]
        PayloadCode["backend/open_webui/utils/payload.py"]
        ResponseCode["backend/open_webui/utils/response.py"]
    end

    Chat -. "implemented by" .-> ChatCode
    Model -. "catalog via" .-> ModelCode
    Router -. "Ollama route" .-> OllamaCode
    Router -. "OpenAI-compatible route" .-> OpenAICode
    Router -. "custom pipe" .-> FunctionCode
    Router -. "payload shaping" .-> PayloadCode
    Result -. "normalization helpers" .-> ResponseCode
```

Sources: [backend/open_webui/utils/chat.py:109-150](), [backend/open_webui/utils/models.py:56-128](), [backend/open_webui/routers/ollama.py:92-183](), [backend/open_webui/routers/openai.py:87-131](), [backend/open_webui/functions.py:154-194](), [backend/open_webui/utils/payload.py:69-153](), [backend/open_webui/utils/response.py:13-47]()

### Provider and Model Flow Diagram

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space: Chat Discovery"]
        ChatReq["UserChatRequest"] --> Dispatch["generate_chat_completion"]
        Dispatch --> Catalog["get_all_models"]
    end

    subgraph CodeSpace["Code Entity Space: Discovery Execution"]
        Catalog --> Base["get_all_base_models"]
        Base --> OllamaFetch["fetch_ollama_models"]
        Base --> OpenAIFetch["fetch_openai_models"]
        Base --> PipeFetch["get_function_models"]
    end

    subgraph ExecutionSpace["Execution Routing"]
        Dispatch --> Provider["ProviderCompletionDispatch"]
        Provider --> Ollama["generate_ollama_chat_completion"]
        Provider --> OpenAI["generate_openai_chat_completion"]
        Provider --> Pipe["generate_function_chat_completion"]
    end
```

Sources: [backend/open_webui/utils/models.py:56-128](), [backend/open_webui/utils/chat.py:109-150](), [backend/open_webui/functions.py:72-151]()

## Provider Configuration

Provider availability is governed by stored configuration: `get_all_base_models` reads `openai.enable` and `ollama.enable` before fetching each provider’s catalog. The routers also use provider configuration and shared header utilities when forming upstream requests [backend/open_webui/utils/models.py:79-87](), [backend/open_webui/routers/ollama.py:67-86](), [backend/open_webui/routers/openai.py:87-118]().

Model access is part of the integration boundary: model-related modules import access-control helpers, and chat generation resolves models from the application’s model collection. Detailed settings, grants, and access behavior are covered in [Model Configuration and Access](#13.4) [backend/open_webui/utils/models.py:13-21](), [backend/open_webui/utils/chat.py:35-37](), [backend/open_webui/routers/openai.py:35-45]().

Sources: [backend/open_webui/utils/models.py:79-87](), [backend/open_webui/routers/ollama.py:67-86](), [backend/open_webui/routers/openai.py:87-118](), [backend/open_webui/utils/chat.py:35-37]()

## Model Aggregation and Discovery

`get_all_base_models` concurrently retrieves models from enabled OpenAI-compatible and Ollama connections and adds function-provided models. `get_all_models` can reuse cached base models, refresh provider caches, and add configured arena models [backend/open_webui/utils/models.py:56-87](), [backend/open_webui/utils/models.py:90-170]().

This shared catalog is consumed by chat generation and supports the model-selection layer. For discovery, caching, access control, and selector details, see [Model Aggregation and Discovery](#13.1) [backend/open_webui/utils/chat.py:109-150]().

Sources: [backend/open_webui/utils/models.py:56-170](), [backend/open_webui/utils/chat.py:109-150]()

## Proxy Architecture and Payload Transformation

The provider routers form the upstream boundary: `backend/open_webui/routers/ollama.py` and `backend/open_webui/routers/openai.py` contain request and model-listing helpers, while `backend/open_webui/utils/payload.py` applies common model parameters and system prompts with provider-specific payload handling [backend/open_webui/routers/ollama.py:67-183](), [backend/open_webui/routers/openai.py:87-150](), [backend/open_webui/utils/payload.py:37-85](), [backend/open_webui/utils/payload.py:105-153]().

### Payload Transformation Flow

```mermaid
graph LR
    Request["ChatRequestAndParameters"] --> SystemPrompt["apply_system_prompt_to_body"]
    SystemPrompt --> Params["apply_params_to_form_data"]
    Params --> OllamaMapping["OllamaOptionsMapping"]
    Params --> OpenAIMapping["OpenAIParameterMapping"]
    OllamaMapping --> OllamaRouter["backend/open_webui/routers/ollama.py"]
    OpenAIMapping --> OpenAIRouter["backend/open_webui/routers/openai.py"]
    OllamaRouter --> OllamaAPI["OllamaUpstreamEndpoint"]
    OpenAIRouter --> OpenAIAPI["OpenAIUpstreamEndpoint"]
```

Sources: [backend/open_webui/utils/payload.py:69-85](), [backend/open_webui/utils/payload.py:105-153](), [backend/open_webui/routers/ollama.py:92-183](), [backend/open_webui/routers/openai.py:87-150]()

## Response Normalization and Session Management

Provider requests can return streamed or non-streamed results. The Ollama request helper returns a `StreamingResponse` for streaming calls and cleans up non-streaming responses; the OpenAI router also imports shared session and streaming helpers [backend/open_webui/routers/ollama.py:92-183](), [backend/open_webui/routers/openai.py:51-56]().

Shared response utilities normalize provider usage data into common token fields. The chat orchestration layer also imports conversion helpers for Ollama responses. For provider-specific streaming and API behavior, see [OpenAI Integration](#13.3) and [Ollama Integration](#13.2) [backend/open_webui/utils/response.py:13-47](), [backend/open_webui/utils/chat.py:35-42]().

Sources: [backend/open_webui/routers/ollama.py:92-183](), [backend/open_webui/routers/openai.py:51-56](), [backend/open_webui/utils/response.py:13-47](), [backend/open_webui/utils/chat.py:35-42]()

## Pipeline and Function System

Function-based pipes can be exposed as model entries. `get_function_models` loads active pipe functions and produces model records; `generate_function_chat_completion` executes the selected implementation [backend/open_webui/functions.py:72-151](), [backend/open_webui/functions.py:154-194]().

Filters provide an extension point for request or stream processing. `resolve_filter_pipeline` selects active model/global filters and orders them by configured priority. See [Pipeline and Function System](#13.5) for custom models, filters, and valves [backend/open_webui/utils/filter.py:59-106]().

Sources: [backend/open_webui/functions.py:72-151](), [backend/open_webui/functions.py:154-194](), [backend/open_webui/utils/filter.py:59-106]()

## Links to Child Pages

- [Model Aggregation and Discovery](#13.1)
- [Ollama Integration](#13.2)
- [OpenAI Integration](#13.3)
- [Model Configuration and Access](#13.4)
- [Pipeline and Function System](#13.5)

Sources: [backend/open_webui/utils/models.py:56-128](), [backend/open_webui/routers/ollama.py:67-183](), [backend/open_webui/routers/openai.py:87-150](), [backend/open_webui/functions.py:72-194]()

---

