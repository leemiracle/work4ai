<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-python · page 6 LLM Integration · fetched 2026-11-19 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/adk-architecture/references/architecture-llm-context-orchestration.md](.agents/skills/adk-architecture/references/architecture-llm-context-orchestration.md)

</details>



## Purpose and Scope

The LLM Integration subsystem provides a unified abstraction layer for interacting with multiple Large Language Model providers within the ADK framework. This enables agents to work seamlessly across different backends—including Gemini, Anthropic Claude, LiteLLM-backed providers, Apigee proxies, Gemma/Ollama, experimental OpenAI/Azure Responses API in `labs/openai`, and `AntigravityAgent` in `labs/antigravity`—without requiring modifications to agent logic [src/google/adk/models/google_llm.py:99-125](), [src/google/adk/models/anthropic_llm.py:15-16](), [src/google/adk/models/lite_llm.py:15-16]().

This page serves as a high-level parent overview linking to child pages detailing specific providers, interfaces, and processing pipelines.

Sources: [src/google/adk/models/google_llm.py:99-125](), [src/google/adk/models/anthropic_llm.py:15-16](), [src/google/adk/models/lite_llm.py:15-16]()

---

## Architecture Overview

The integration layer relies on `BaseLlm` as the abstract interface implemented by each provider wrapper. The `LLMRegistry` handles model name matching and routing, while request/response structures (`LlmRequest` and `LlmResponse`) normalize payloads across APIs [src/google/adk/models/google_llm.py:52-52](), [src/google/adk/models/lite_llm.py:68-71]().

### LLM Provider Class Hierarchy

```mermaid
classDiagram
    class BaseLlm {
        <<abstract>>
        +generate_content_async(LlmRequest, bool) AsyncGenerator~LlmResponse~
        +supported_models() list~str~
    }
    
    class Gemini {
        +model: str
        +base_url: Optional~str~
        +use_interactions_api: bool
    }
    
    class LiteLlm {
        +model: str
        +api_base: Optional~str~
    }
    
    class AnthropicLlm {
        +model: str
    }
    
    class Claude {
        +model: str
    }

    class ApigeeLlm {
        +model: str
        +proxy_url: str
    }

    class FallbackModel {
        +primary: BaseLlm
        +fallbacks: list~BaseLlm~
    }
    
    BaseLlm <|-- Gemini
    BaseLlm <|-- LiteLlm
    BaseLlm <|-- AnthropicLlm
    AnthropicLlm <|-- Claude
    Gemini <|-- ApigeeLlm
    BaseLlm <|-- FallbackModel
```

Sources: [src/google/adk/models/google_llm.py:99-125](), [src/google/adk/models/lite_llm.py:70-75](), [src/google/adk/models/anthropic_llm.py:40-66](), [src/google/adk/models/apigee_llm.py:95-165]()

### Provider Routing and Selection (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["User Prompt / Intent"]
    end

    subgraph "Code Entity Space"
        Agent["LlmAgent (llm_agent.py)"] -- "creates" --> Request["LlmRequest (llm_request.py)"]
        Request -- "model string" --> Registry["LLMRegistry (registry.py)"]
        
        Registry -->| "gemini-*" | Google["Gemini (google_llm.py)"]
        Registry -->| "claude-*" | Anthropic["Claude (anthropic_llm.py)"]
        Registry -->| "openai/*" | LiteLLM["LiteLlm (lite_llm.py)"]
        Registry -->| "apigee/*" | Apigee["ApigeeLlm (apigee_llm.py)"]
        Registry -->| "fallback/*" | Fallback["FallbackModel (_fallback_model.py)"]
    end

    UserReq -.-> Agent
```

Sources: [src/google/adk/models/google_llm.py:99-125](), [src/google/adk/models/anthropic_llm.py:40-66](), [src/google/adk/models/lite_llm.py:70-75](), [src/google/adk/models/apigee_llm.py:95-165]()

### Request Execution Flow (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["Streaming / Conversational Prompt"]
    end

    subgraph "Code Entity Space"
        ModelInstance["BaseLlm Subclass (google_llm.py / lite_llm.py)"] -- "calls generate_content_async" --> StreamGen["AsyncGenerator ~LlmResponse~"]
        StreamGen -- "aggregates chunks" --> Aggregator["StreamingResponseAggregator (streaming_utils.py)"]
        Aggregator -- "yields final" --> Response["LlmResponse (llm_response.py)"]
    end

    UserPrompt -.-> ModelInstance
```

Sources: [src/google/adk/models/google_llm.py:52-55](), [src/google/adk/models/lite_llm.py:68-71]()

---

## 6.1. Model Providers

Model providers wrap external APIs and SDK clients into the unified ADK interface. Supported backends include Gemini, Anthropic, LiteLLM, Apigee, Gemma/Ollama, and experimental integrations [src/google/adk/models/google_llm.py:99-188](), [src/google/adk/models/anthropic_llm.py:15-16](), [src/google/adk/models/lite_llm.py:15-16]().

For deep-dive configuration, supported models, and quirks for each backend, see [Model Providers](#6.1).

### Supported Providers Summary

| Provider | Class | Default Model | Key Features |
|----------|-------|---------------|--------------|
| Gemini API / Vertex AI | `Gemini` | `gemini-2.5-flash` | Interactions API, Context Caching, Thinking Config, Live API [src/google/adk/models/google_llm.py:99-188]() |
| OpenAI / Azure / Others | `LiteLlm` | `gpt-4o` | LiteLLM Proxy, Dynamic Headers, Reasoning Replay [src/google/adk/models/lite_llm.py:70-75]() |
| Anthropic Direct | `AnthropicLlm` | `claude-3-5-sonnet-v2-20241022` | Reasoning Effort, PDF Support, Thinking Blocks [src/google/adk/models/anthropic_llm.py:40-66]() |
| Vertex AI Claude | `Claude` | `claude-3-5-sonnet-v2@20241022` | Managed Vertex AI routing [src/google/adk/models/anthropic_llm.py:40-66]() |
| Apigee Proxy | `ApigeeLlm` | Model dependent | Custom Routing, API Type selection [src/google/adk/models/apigee_llm.py:95-165]() |

Sources: [src/google/adk/models/google_llm.py:132-132](), [src/google/adk/models/lite_llm.py:70-75](), [src/google/adk/models/anthropic_llm.py:40-66](), [src/google/adk/models/apigee_llm.py:95-165]()

---

## 6.2. BaseLlm Interface

The `BaseLlm` abstract class defines the contract for all model integrations. Key operations include `generate_content_async()`, `supported_models()`, and model name matching utilities [src/google/adk/models/base_llm.py]().

For details, see [BaseLlm Interface](#6.2).

Sources: [src/google/adk/models/google_llm.py:52-52](), [src/google/adk/models/lite_llm.py:68-68](), [src/google/adk/models/anthropic_llm.py:58-58]()

---

## 6.3. Request and Response Processing

ADK standardizes inputs and outputs across providers using `LlmRequest` and `LlmResponse` containers. This includes automatic content conversion, contents processing, tool-call rearranging, and type mapping [src/google/adk/models/llm_request.py](), [src/google/adk/models/llm_response.py]().

For details, see [Request and Response Processing](#6.3).

Sources: [src/google/adk/models/lite_llm.py:68-71]()

---

## 6.4. Streaming and Response Handling

Streaming is supported across backends via Server-Sent Events (SSE) and bidirectional (BIDI) streams. The `StreamingResponseAggregator` processes partial events and progressive streams [src/google/adk/utils/streaming_utils.py:46-47]().

For details, see [Streaming and Response Handling](#6.4).

Sources: [src/google/adk/utils/streaming_utils.py:46-47]()

---

## 6.5. Live Streaming and Real-time Interactions

For real-time voice and multimodal interactions, Gemini's Live API via `GeminiLlmConnection` handles `LiveRequestQueue`, audio/video streaming, VAD events, and session replay on reconnect [src/google/adk/models/gemini_llm_connection.py]().

For details, see [Live Streaming and Real-time Interactions](#6.5).

Sources: [src/google/adk/models/google_llm.py:54-54]()

---

## 6.6. Function Call Handling

Function calling converts ADK `BaseTool` declarations into provider-specific schemas. It handles automatic function calling, argument parsing, and function response handling [src/google/adk/models/lite_llm.py:74-75](), [src/google/adk/models/anthropic_llm.py:39-61]().

For details, see [Function Call Handling](#6.6).

Sources: [src/google/adk/models/lite_llm.py:74-75](), [src/google/adk/models/anthropic_llm.py:39-61]()

---

## 6.7. Context Caching

Context caching optimizes token usage and latency for large prompts using `ContextCacheConfig` and `GeminiContextCacheManager` with support for `static_instruction` caching and server-reported expiry [tests/unittests/models/test_google_llm.py:25-25]().

For details, see [Context Caching](#6.7).

Sources: [tests/unittests/models/test_google_llm.py:25-25](), [tests/unittests/models/test_anthropic_llm.py:29-30](), [tests/unittests/models/test_litellm.py:30-31]()

---

## 6.8. Structured Output and Response Schemas

Structured outputs are enforced via `output_schema` and `response_format`, leveraging Pydantic integration and provider-specific schema converters [src/google/adk/models/lite_llm.py:108-109]().

For details, see [Structured Output and Response Schemas](#6.8).

Sources: [src/google/adk/models/lite_llm.py:108-109]()

---

## 6.9. Provider-Specific Features

Unique capabilities—such as Gemini's `thinking_config`, Anthropic's PDF/effort configuration and thinking blocks, and ApigeeLlm routing—are exposed via specialized configuration classes [src/google/adk/models/google_llm.py:170-188](), [src/google/adk/models/anthropic_llm.py:156-185](), [src/google/adk/models/apigee_llm.py:95-165]().

For details, see [Provider-Specific Features](#6.9).

Sources: [src/google/adk/models/google_llm.py:170-188](), [src/google/adk/models/anthropic_llm.py:156-185](), [src/google/adk/models/apigee_llm.py:95-165]()

---

## 6.10. Model Failover with FallbackModel

`FallbackModel` wraps a primary LLM with an ordered list of backup models. It automatically fails over on error codes or empty content to improve agent uptime.

For details, see [Model Failover with FallbackModel](#6.10).

Sources: [src/google/adk/models/google_llm.py:49-49]()

---

