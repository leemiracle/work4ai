<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Mini-Agent · page 6 LLM Integration · fetched 2026-12-14 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/llm/__init__.py](mini_agent/llm/__init__.py)
- [mini_agent/llm/llm_wrapper.py](mini_agent/llm/llm_wrapper.py)

</details>



## Purpose and Scope

This document describes Mini Agent's LLM integration layer, which provides a unified interface for communicating with Large Language Model providers. The system abstracts provider-specific implementations behind a common interface, supporting both Anthropic and OpenAI API formats while routing all requests through MiniMax's unified API endpoints.

For detailed information about specific aspects:
- Provider architecture and selection logic: see [Provider Architecture](#6.1)
- Anthropic-specific implementation details: see [Anthropic Integration](#6.2)
- OpenAI-specific implementation details: see [OpenAI Integration](#6.3)
- Retry mechanisms and error handling: see [Retry and Error Handling](#6.4)

**Sources:** [mini_agent/llm/llm_wrapper.py:1-128](), [mini_agent/llm/__init__.py:1-10]()

## Overview

The LLM integration layer serves as the bridge between the Agent execution loop and external LLM providers. It handles:

- **Provider abstraction**: Unified interface regardless of underlying API format via `LLMClient` [mini_agent/llm/llm_wrapper.py:18-31]().
- **Message conversion**: Translating between Mini Agent's internal `Message` schema and provider-specific formats.
- **Tool schema formatting**: Converting Tool objects to provider-specific tool definitions.
- **Response parsing**: Normalizing provider responses into a common `LLMResponse` structure [mini_agent/llm/llm_wrapper.py:113-127]().
- **API routing**: Automatic endpoint configuration for MiniMax API domains [mini_agent/llm/llm_wrapper.py:33-34]().

The system is designed to make provider selection transparent to the Agent, which interacts only with the `LLMClient` wrapper class.

**Sources:** [mini_agent/llm/llm_wrapper.py:1-35]()

## Architecture

### Class Structure

The following diagram illustrates the relationship between the high-level `LLMClient` and the underlying provider implementations.

```mermaid
classDiagram
    class LLMClient {
        +LLMProvider provider
        +str api_key
        +str model
        +str api_base
        +RetryConfig retry_config
        -LLMClientBase _client
        +__init__(api_key, provider, api_base, model, retry_config)
        +generate(messages, tools) LLMResponse
        +retry_callback
    }
    
    class LLMClientBase {
        <<abstract>>
        +str api_key
        +str api_base
        +str model
        +RetryConfig retry_config
        +retry_callback
        +generate(messages, tools)* LLMResponse
    }
    
    class AnthropicClient {
        +generate(messages, tools) LLMResponse
    }
    
    class OpenAIClient {
        +generate(messages, tools) LLMResponse
    }
    
    LLMClient --> LLMClientBase : "_client"
    LLMClientBase <|-- AnthropicClient : "implements"
    LLMClientBase <|-- OpenAIClient : "implements"
    LLMClient o-- AnthropicClient : "instantiates"
    LLMClient o-- OpenAIClient : "instantiates"
```

**Diagram: LLM Integration Class Hierarchy**

The `LLMClient` class at [mini_agent/llm/llm_wrapper.py:18-128]() serves as the facade, instantiating either `AnthropicClient` or `OpenAIClient` based on the configured provider. Both implementations inherit from `LLMClientBase` to ensure a consistent interface.

**Sources:** [mini_agent/llm/llm_wrapper.py:18-128](), [mini_agent/llm/base.py:1-20]()

### Component Responsibilities

| Component | File | Responsibility |
|-----------|------|----------------|
| `LLMClient` | [mini_agent/llm/llm_wrapper.py:18-128]() | Provider selection, API endpoint routing, unified interface |
| `LLMClientBase` | [mini_agent/llm/base.py]() | Abstract base defining required interface for all providers |
| `AnthropicClient` | [mini_agent/llm/anthropic_client.py]() | Anthropic API format conversion and response parsing |
| `OpenAIClient` | [mini_agent/llm/openai_client.py]() | OpenAI API format conversion and response parsing |

**Sources:** [mini_agent/llm/llm_wrapper.py:1-128](), [mini_agent/llm/__init__.py:1-10]()

## Provider Support

Mini Agent supports two LLM provider formats defined by the `LLMProvider` enum [mini_agent/llm/llm_wrapper.py:10]():

- **`LLMProvider.ANTHROPIC`**: Uses Anthropic's message format with tool use blocks.
- **`LLMProvider.OPENAI`**: Uses OpenAI's chat completion format with function calling.

### Provider Selection

Provider selection occurs during `LLMClient` initialization at [mini_agent/llm/llm_wrapper.py:36-101](). The constructor:

1. Accepts a `provider` parameter (`LLMProvider.ANTHROPIC` or `LLMProvider.OPENAI`).
2. Normalizes the `api_base` URL by removing trailing slashes [mini_agent/llm/llm_wrapper.py:61]().
3. Detects MiniMax API domains and appends appropriate suffixes [mini_agent/llm/llm_wrapper.py:64-75]().
4. Instantiates the corresponding provider-specific client [mini_agent/llm/llm_wrapper.py:84-97]().

**Sources:** [mini_agent/llm/llm_wrapper.py:36-101]()

## MiniMax API Integration

### Endpoint Routing

The `LLMClient` automatically handles endpoint routing for MiniMax's dual-protocol API. MiniMax provides two domains: `api.minimax.io` and `api.minimaxi.com` [mini_agent/llm/llm_wrapper.py:34]().

Each domain supports both API formats through path suffixes:

| Provider | Suffix | Logic |
|----------|--------|-------|
| Anthropic | `/anthropic` | Appended if provider is ANTHROPIC [mini_agent/llm/llm_wrapper.py:71]() |
| OpenAI | `/v1` | Appended if provider is OPENAI [mini_agent/llm/llm_wrapper.py:73]() |

### Automatic Suffix Handling

The logic at [mini_agent/llm/llm_wrapper.py:60-80]() implements this routing:

1. Check if `api_base` contains known MiniMax domains.
2. If yes, strip any existing suffix and append the correct one for the provider [mini_agent/llm/llm_wrapper.py:69-73]().
3. If no (third-party API), use the `api_base` as provided [mini_agent/llm/llm_wrapper.py:78]().

```mermaid
flowchart TD
    Init["LLMClient.__init__(api_base)"] --> CheckMM{"Is MiniMax Domain?"}
    CheckMM -- "Yes" --> Strip["Strip existing /anthropic or /v1"]
    Strip --> Suffix{"Check LLMProvider"}
    Suffix -- "ANTHROPIC" --> AddAnth["Append /anthropic"]
    Suffix -- "OPENAI" --> AddOpen["Append /v1"]
    CheckMM -- "No" --> UseAsIs["Use api_base as-is"]
    
    AddAnth --> Final["Set self.api_base"]
    AddOpen --> Final
    UseAsIs --> Final
```

**Diagram: MiniMax API Endpoint Resolution Flow**

**Sources:** [mini_agent/llm/llm_wrapper.py:60-80]()

## Message Flow

### Request Pipeline

The flow begins when the Agent calls `LLMClient.generate()` at [mini_agent/llm/llm_wrapper.py:113-127](). The request passes through:

1. **LLMClient** routes the call to the internal `_client` (Anthropic or OpenAI).
2. **Provider client** converts internal `Message` objects to provider-specific formats.
3. **Retry wrapper** (configured via `RetryConfig`) handles transient failures.
4. **Response parser** normalizes the API response back into a standard `LLMResponse`.

**Sources:** [mini_agent/llm/llm_wrapper.py:113-127](), [mini_agent/llm/base.py:12-20]()

### Response Normalization

Both provider clients parse API responses into a common `LLMResponse` structure [mini_agent/llm/llm_wrapper.py:10](). This normalization allows the Agent to process responses uniformly regardless of the underlying provider.

**Sources:** [mini_agent/llm/llm_wrapper.py:10-13]()

## Configuration

The LLM client is configured through the `llm` section of the configuration system. Key parameters include:

- `api_key`: Authentication key [mini_agent/llm/llm_wrapper.py:38]().
- `api_base`: Base URL for the API [mini_agent/llm/llm_wrapper.py:40]().
- `model`: Model name to use [mini_agent/llm/llm_wrapper.py:41]().
- `provider`: `LLMProvider` enum (ANTHROPIC or OPENAI) [mini_agent/llm/llm_wrapper.py:39]().
- `retry_config`: Optional `RetryConfig` for error handling [mini_agent/llm/llm_wrapper.py:42]().

**Sources:** [mini_agent/llm/llm_wrapper.py:36-58]()

---

