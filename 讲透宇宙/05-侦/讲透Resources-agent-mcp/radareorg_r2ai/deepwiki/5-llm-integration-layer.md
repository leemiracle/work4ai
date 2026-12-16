<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ai · page 5 LLM Integration Layer · fetched 2026-11-16 -->

# LLM Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Makefile](src/Makefile)
- [src/README.md](src/README.md)
- [src/anthropic.c](src/anthropic.c)
- [src/apikeys.c](src/apikeys.c)
- [src/auto.c](src/auto.c)
- [src/llm.c](src/llm.c)
- [src/main.c](src/main.c)
- [src/markdown.c](src/markdown.c)
- [src/messages.c](src/messages.c)
- [src/openai.c](src/openai.c)
- [src/r2ai.1](src/r2ai.1)
- [src/r2ai.c](src/r2ai.c)
- [src/r2ai.h](src/r2ai.h)
- [src/r2ai_priv.h](src/r2ai_priv.h)
- [src/tools.c](src/tools.c)
- [src/wizard.c](src/wizard.c)

</details>



The LLM Integration Layer is responsible for communicating with various Large Language Model (LLM) providers, abstracting provider-specific APIs into a unified interface. This layer handles provider selection, API authentication, request formatting, HTTP communication with resilience features, and response parsing.

**Scope**: This page covers the core LLM communication infrastructure in r2ai. For information about tool calling and auto mode which uses these LLM capabilities, see [Auto Mode and ReAct Agent](#3.3). For message structure and conversation management, see [Message and Conversation Management](#3.5). For tool definitions and execution, see [Tool System](#3.4).

---

## Architecture Overview

The LLM Integration Layer sits between the r2ai plugin system and external LLM APIs. It provides a provider-agnostic interface through the `r2ai_llmcall` function, which internally routes requests to provider-specific implementations based on configuration.

### LLM Integration Architecture

```mermaid
graph TB
    subgraph "Plugin Layer"
        R2AI["r2ai()<br/>r2ai.c:37-69"]
        Auto["handle_final_response_attempt()<br/>auto.c:77-112"]
    end
    
    subgraph "LLM Orchestration Layer"
        LLMCall["r2ai_llmcall()<br/>llm.c:39-167"]
        ProvReg["r2ai_providers[]<br/>llm.c:7-24"]
        GetProv["r2ai_get_provider()<br/>llm.c:26-36"]
        APIKey["r2ai_apikeys_get()<br/>apikeys.c"]
        RefreshEmbed["r2ai_refresh_embeddings()<br/>llm.c:106"]
    end
    
    subgraph "Provider Implementations"
        OpenAI["r2ai_openai()<br/>openai.c:6-231"]
        Anthropic["r2ai_anthropic()<br/>anthropic.c:7-327"]
        Rawtools["r2ai_rawtools_llmcall()<br/>rawtools.c"]
    end
    
    subgraph "HTTP Communication"
        HTTPPost["r2ai_http_post()<br/>http.c"]
        CurlBackend["curl_http_post()<br/>http.c"]
    end
    
    subgraph "Message Formatting"
        MsgsToJSON["r2ai_msgs_to_json()<br/>messages.c:350-427"]
        MsgsToAnthropic["r2ai_msgs_to_anthropic_json()<br/>messages.c:429-571"]
        ToolsToOpenAI["r2ai_tools_to_openai_json()<br/>tools.c:148-198"]
        ToolsToAnthropic["r2ai_tools_to_anthropic_json()<br/>tools.c:201-235"]
    end
    
    subgraph "External APIs"
        OpenAIAPI["OpenAI API<br/>api.openai.com/v1"]
        AnthropicAPI["Anthropic API<br/>api.anthropic.com/v1"]
        GeminiAPI["Gemini API"]
        OllamaAPI["Ollama API<br/>localhost:11434/api"]
    end
    
    R2AI --> LLMCall
    Auto --> LLMCall
    
    LLMCall --> GetProv
    LLMCall --> APIKey
    LLMCall --> RefreshEmbed
    GetProv --> ProvReg
    
    LLMCall --> OpenAI
    LLMCall --> Anthropic
    LLMCall --> Rawtools
    
    OpenAI --> MsgsToJSON
    OpenAI --> ToolsToOpenAI
    Anthropic --> MsgsToAnthropic
    Anthropic --> ToolsToAnthropic
    
    OpenAI --> HTTPPost
    Anthropic --> HTTPPost
    
    HTTPPost --> OpenAIAPI
    HTTPPost --> AnthropicAPI
    HTTPPost --> GeminiAPI
    HTTPPost --> OllamaAPI
```

**Sources**: [src/llm.c:1-167](), [src/openai.c:1-231](), [src/anthropic.c:1-327](), [src/messages.c:1-571](), [src/tools.c:1-235](), [src/r2ai.h:1-280]()

---

## Core Data Structures

### R2AIProvider Structure

The `R2AIProvider` structure defines the capabilities and characteristics of each LLM provider:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `const char *` | Provider identifier (e.g., "openai", "anthropic") |
| `url` | `const char *` | Default base URL for the provider's API |
| `api_type` | `R2AI_API_Type` | API protocol type (OPENAI_COMPATIBLE, ANTHROPIC, etc.) |
| `requires_api_key` | `bool` | Whether authentication via API key is required |
| `supports_custom_baseurl` | `bool` | Whether the provider allows overriding the URL via `r2ai.baseurl` |

The global provider registry is defined at [src/llm.c:7-24]():

```c
static const R2AIProvider r2ai_providers[] = {
    { "openai", "https://api.openai.com/v1", R2AI_API_OPENAI_COMPATIBLE, true, true },
    { "gemini", "https://generativelanguage.googleapis.com/v1beta", R2AI_API_GEMINI, true, false },
    { "anthropic", "https://api.anthropic.com/v1", R2AI_API_ANTHROPIC, true, false },
    { "ollama", "http://localhost:11434/api", R2AI_API_OLLAMA, false, true },
    // ... more providers
};
```

**Sources**: [src/r2ai_priv.h:13-20](), [src/llm.c:7-24]()

### R2AIArgs Structure

The `R2AIArgs` structure encapsulates all parameters needed for an LLM call:

| Field | Type | Description |
|-------|------|-------------|
| `input` | `const char *` | Raw user input |
| `model` | `const char *` | Model identifier (e.g., "gpt-4o-mini") |
| `system_prompt` | `const char *` | System prompt to guide LLM behavior |
| `tools` | `RList *` | Available tools (RList of `R2AI_Tool*`) |
| `messages` | `RList *` | Conversation history (RList of `R2AI_Message*`) |
| `provider` | `const char *` | Provider name override |
| `api_key` | `const char *` | API key for authentication |
| `max_tokens` | `int` | Maximum tokens in response |
| `thinking_tokens` | `int` | Reserved tokens for internal thinking (Anthropic) |
| `temperature` | `float` | Sampling temperature (0.0 = deterministic) |
| `dorag` | `bool` | Enable RAG with vector database |
| `error` | `char **` | Output parameter for error messages |

**Sources**: [src/r2ai.h:138-151]()

---

## Provider Selection and Orchestration

### Provider Selection Flow

```mermaid
graph TD
    Start["r2ai_llmcall()<br/>llm.c:39"]
    CheckRaw["Check r2ai.auto.raw"]
    GetProvider["r2ai_get_provider()<br/>llm.c:26-36"]
    GetAPIKey["r2ai_apikeys_get()<br/>llm.c:77"]
    CheckType["Check p->api_type"]
    CallAnth["r2ai_anthropic()<br/>llm.c:144"]
    CallGemini["r2ai_gemini()<br/>llm.c:147"]
    CallOpenAI["r2ai_openai()<br/>llm.c:152"]
    CallRaw["r2ai_rawtools_llmcall()<br/>llm.c:49"]
    Return["Return R2AI_ChatResponse"]
    
    Start --> CheckRaw
    CheckRaw -->|raw=true & tools| CallRaw
    CheckRaw -->|raw=false| GetProvider
    GetProvider --> GetAPIKey
    GetAPIKey --> CheckType
    CheckType -->|ANTHROPIC| CallAnth
    CheckType -->|GEMINI| CallGemini
    CheckType -->|OPENAI/OLLAMA| CallOpenAI
    CallRaw --> Return
    CallAnth --> Return
    CallGemini --> Return
    CallOpenAI --> Return
```

**Sources**: [src/llm.c:39-167]()

The `r2ai_llmcall` function is the main entry point for all LLM interactions. It handles:

1. **Raw Tools Mode**: Routes to `r2ai_rawtools_llmcall` if `r2ai.auto.raw` is enabled and tools are present [src/llm.c:43-50]().
2. **Provider Resolution**: Fetches the provider configuration and API key [src/llm.c:69-81]().
3. **RAG Integration**: If `r2ai.data` is enabled, it performs a vector database query using `r_vdb_query` and appends the results to the user prompt [src/llm.c:102-126]().
4. **Dispatch**: Forwards the request to the specific client implementation based on `api_type` [src/llm.c:142-154]().

### API Key Resolution

API keys are managed via `r2ai_apikeys_get` [src/llm.c:77](). If a provider requires a key and none is found, the system prompts the user to use `r2ai -K` [src/llm.c:83-91]().

**Sources**: [src/llm.c:75-91](), [src/r2ai_priv.h:29]()

### Base URL Resolution

The `r2ai_get_provider_url` function determines the API endpoint [src/llm.c:169-193]():
1. If `supports_custom_baseurl` is true, it checks the `r2ai.baseurl` configuration [src/llm.c:176-177]().
2. It automatically appends `/v1` for OpenAI-compatible providers or `/api` for others if needed [src/llm.c:180-188]().
3. Otherwise, it returns the default URL defined in the provider registry [src/llm.c:192]().

**Sources**: [src/llm.c:169-193]()

---

## OpenAI Client Implementation

The `r2ai_openai` function handles OpenAI-compatible APIs, including Ollama and local providers [src/openai.c:6-231]().

### OpenAI Request Construction

1. **System Prompt**: Maps the system prompt to either the `system` role or the `developer` role (for OpenAI `o1`/`o3` models) [src/openai.c:25-54]().
2. **Message Conversion**: Converts the `RList` of messages into a JSON array using `r2ai_msgs_to_json` [src/openai.c:92]().
3. **Tool Conversion**: If tools are provided, they are converted to OpenAI function format via `r2ai_tools_to_openai_json` [src/openai.c:111]().
4. **Ollama Specialization**: If the provider is Ollama, parameters like `temperature` and `max_tokens` are nested inside an `options` object [src/openai.c:120-129]().

**Sources**: [src/openai.c:6-170]()

### Response Handling

The client uses `r2ai_http_post` to send the request [src/openai.c:207](). It saves request and response JSON to `/tmp/r2ai_openai_request.json` and similar paths for debugging when `r2ai.debug` is enabled [src/openai.c:183-190]().

**Sources**: [src/openai.c:183-210]()

---

## Anthropic Client Implementation

The `r2ai_anthropic` client handles the Claude API [src/anthropic.c:7-327]().

### Anthropic-Specific Features

| Feature | Description |
|---------|-------------|
| **Authentication** | Uses the `x-api-key` header [src/anthropic.c:19-21](). |
| **API Version** | Requires the `anthropic-version: 2023-06-01` header [src/anthropic.c:20-24](). |
| **System Message** | Sent as a top-level `system` field in the JSON object, not as a message [src/anthropic.c:79-82](). |
| **Thinking Budget** | Supports `budget_tokens` if `thinking_tokens` is set to 1024 or higher [src/anthropic.c:73-78](). |

**Sources**: [src/anthropic.c:7-96]()

### Tool and Message Formatting

Anthropic requires a specific JSON structure for messages and tools. r2ai uses `r2ai_msgs_to_anthropic_json` [src/anthropic.c:46]() and `r2ai_tools_to_anthropic_json` [src/anthropic.c:65]() to satisfy these requirements.

**Sources**: [src/anthropic.c:42-66]()

---

## Message and Tool Formatting

The system provides specialized functions to translate internal C structures into the JSON formats required by different LLM providers.

### Message Conversion

- **OpenAI**: `r2ai_msgs_to_json` converts messages to the standard OpenAI `role`/`content` format [src/r2ai.h:224]().
- **Anthropic**: `r2ai_msgs_to_anthropic_json` handles Anthropic's specific message block structure [src/r2ai.h:230]().

**Sources**: [src/r2ai.h:224-230](), [src/messages.c:350-571]()

### Tool Schema Conversion

- **OpenAI**: `r2ai_tools_to_openai_json` generates the `function` schema [src/tools.c:148-198]().
- **Anthropic**: `r2ai_tools_to_anthropic_json` generates the `input_schema` format [src/tools.c:201-235]().

**Sources**: [src/tools.c:148-235]()

---

## Raw Tools Mode

For models that do not support native function calling, r2ai provides **Raw Tools Mode** via `r2ai_rawtools_llmcall` [src/llm.c:49]().

This mode:
1. Injects a special prompt instructing the model to output tool calls in a specific text format (e.g., `TOOL: r2cmd {"command": "..."}`) [src/rawtools.c]().
2. Parses the resulting text response using `parse_raw_tool_call` to identify and execute tools [src/r2ai.h:311]().

**Sources**: [src/llm.c:42-50](), [src/rawtools.c]()

---

## Model Listing and Discovery

The `r2ai_fetch_available_models` function queries providers to discover supported models [src/llm.c:194-311]().

1. **Gemini**: Appends the API key to the URL as a query parameter [src/llm.c:216-220]().
2. **Ollama**: Uses the `/api/tags` endpoint and parses the `models` array [src/llm.c:284-295]().
3. **OpenAI**: Uses the `/v1/models` endpoint and parses the `data` array [src/llm.c:287-297]().

**Sources**: [src/llm.c:194-311]()

---

