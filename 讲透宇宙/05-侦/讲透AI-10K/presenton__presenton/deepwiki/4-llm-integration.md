<!-- source: DeepWiki mcp.deepwiki.com · repo presenton/presenton · page 4 LLM Integration · fetched 2026-11-19 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)

</details>



This document covers the multi-provider Large Language Model (LLM) integration system in Presenton. The system provides a unified abstraction layer for working with OpenAI, Google Gemini, Anthropic Claude, Ollama, and custom LLM providers across all presentation generation workflows.

For configuration of LLM providers and API keys, see page [Configuration Management](#4.2). For specific presentation generation workflows that use these LLM services, see page [Presentation Generation](#5).

## Multi-Provider Architecture

The LLM integration system uses the `LLMClient` class as a unified abstraction layer that supports several LLM providers while maintaining consistent interfaces for both structured and unstructured content generation, tool calling, and streaming responses.

### Supported Providers

Presenton supports provider types through the `LLMProvider` enum:

| Provider | Value | Primary Use Case |
|----------|-------|------------------|
| OpenAI | `openai` | GPT-4o, o1 models |
| Google | `google` | Gemini 2.0 Flash, Pro models |
| Anthropic | `anthropic` | Claude 3.5 Sonnet, Opus |
| Ollama | `ollama` | Local model serving |
| Custom | `custom` | OpenAI-compatible endpoints |
| Codex | `codex` | OpenAI Codex / Specialized endpoints |

Sources: [servers/fastapi/enums/llm_provider.py:1-15](), [servers/fastapi/services/llm_client.py:103-121]()

### LLMClient Class Structure

The `LLMClient` class initializes by determining the provider via `get_llm_provider()`, creating a provider-specific client via `_get_client()`, and initializing the `LLMToolCallsHandler`.

**LLMClient Initialization and Client Selection**

```mermaid
graph TB
    Init["LLMClient.__init__()<br/>[services/llm_client.py:78]"]
    GetProvider["get_llm_provider()<br/>[utils/llm_provider.py:20]"]
    GetClient["_get_client()<br/>[services/llm_client.py:103-121]"]
    ToolHandler["LLMToolCallsHandler<br/>[services/llm_client.py:81]"]
    
    subgraph "Provider Client Factory"
        OpenAI["_get_openai_client()<br/>AsyncOpenAI<br/>[services/llm_client.py:123-129]"]
        Google["_get_google_client()<br/>genai.Client<br/>[services/llm_client.py:131-137]"]
        Anthropic["_get_anthropic_client()<br/>AsyncAnthropic<br/>[services/llm_client.py:139-145]"]
        Ollama["_get_ollama_client()<br/>AsyncOpenAI + base_url<br/>[services/llm_client.py:147-151]"]
        Custom["_get_custom_client()<br/>AsyncOpenAI + base_url<br/>[services/llm_client.py:153-162]"]
        Codex["_get_codex_client()<br/>AsyncOpenAI + base_url<br/>[services/llm_client.py:115]"]
    end
    
    Init --> GetProvider
    Init --> GetClient
    Init --> ToolHandler
    GetProvider --> GetClient
    GetClient --> OpenAI
    GetClient --> Google
    GetClient --> Anthropic
    GetClient --> Ollama
    GetClient --> Custom
    GetClient --> Codex
```

For details on the provider abstraction and routing logic, see [Multi-Provider Architecture](#4.1).

Sources: [servers/fastapi/services/llm_client.py:77-162](), [servers/fastapi/utils/llm_provider.py:20-27]()

## Configuration Management

Each provider requires specific configuration through environment variables and supports different features like web grounding or tool calling.

### Provider Configuration

| Provider | Client Library | API Key Env Var | Tool Calls | Web Grounding |
|----------|---------------|------------------------------|------------|---------------|
| OpenAI | `AsyncOpenAI` | `OPENAI_API_KEY` | ✓ | ✓ |
| Google | `genai.Client` | `GOOGLE_API_KEY` | ✓ | ✓ |
| Anthropic | `AsyncAnthropic` | `ANTHROPIC_API_KEY` | ✓ | ✓ |
| Ollama | `AsyncOpenAI` | Fixed: "ollama" | ✓ | ✗ |
| Custom | `AsyncOpenAI` | `CUSTOM_LLM_API_KEY` | Optional | ✗ |

Sources: [servers/fastapi/services/llm_client.py:123-162](), [servers/fastapi/utils/get_env.py:45-59](), [.github/workflows/test-all.yml:46-49]()

### Feature Flags

The `LLMClient` includes methods to check provider-specific feature availability:
- `enable_web_grounding()`: Disabled for Ollama/Custom [servers/fastapi/services/llm_client.py:90-96]().
- `use_tool_calls_for_structured_output()`: Specific to Custom provider configuration [servers/fastapi/services/llm_client.py:84-87]().
- `disable_thinking()`: Controlled by `DISABLE_THINKING` env var [servers/fastapi/services/llm_client.py:99-100]().

For details on environment variables and dynamic updates, see [Configuration Management](#4.2).

Sources: [servers/fastapi/services/llm_client.py:84-100]()

## Content Generation

The `LLMClient` provides three generation modes: unstructured, structured (JSON schema-validated), and streaming.

### Generation Pipeline

**Natural Language to Code Entity Space: Content Generation**

```mermaid
graph TD
    UserPrompt["User Prompt / Content<br/>(Natural Language)"]
    
    subgraph "LLM Utility Layer"
        GenOutline["generate_ppt_outline()<br/>[utils/llm_calls/generate_presentation_outlines.py]"]
        GenStructure["generate_presentation_structure()<br/>[utils/llm_calls/generate_presentation_structure.py]"]
        GenSlide["get_slide_content_from_type_and_outline()<br/>[utils/llm_calls/generate_slide_content.py]"]
    end

    subgraph "Client Implementation"
        LLMClient_Gen["LLMClient.generate_structured()<br/>[services/llm_client.py]"]
        LLMClient_Stream["LLMClient.stream_structured()<br/>[services/llm_client.py]"]
    end

    subgraph "Data Models (Code Entities)"
        OutlineModel["PresentationOutlineModel<br/>[models/presentation_outline_model.py]"]
        StructureModel["PresentationStructureModel<br/>[models/presentation_structure_model.py]"]
        SlideModel["SlideModel<br/>[models/sql/slide.py]"]
    end

    UserPrompt --> GenOutline
    GenOutline --> LLMClient_Stream
    LLMClient_Stream --> OutlineModel
    
    OutlineModel --> GenStructure
    GenStructure --> LLMClient_Gen
    LLMClient_Gen --> StructureModel
    
    StructureModel --> GenSlide
    GenSlide --> LLMClient_Gen
    LLMClient_Gen --> SlideModel
```

### Structured Generation

Structured generation ensures LLM responses conform to a JSON schema. The `LLMClient` handles this via:
- `generate_structured()`: Returns a parsed `dict` [servers/fastapi/services/llm_client.py:776]().
- `stream_structured()`: Yields string chunks that form a JSON object [servers/fastapi/services/llm_client.py:1225]().

Specific utilities like `generate_ppt_outline` use `get_presentation_outline_model_with_n_slides` to dynamically generate the Pydantic schema required for the LLM response [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:97]().

For details on prompt engineering and schema-based generation, see [Content Generation](#4.3).

Sources: [servers/fastapi/services/llm_client.py:776-835](), [servers/fastapi/services/llm_client.py:1225-1270](), [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:85-125]()

## Error Handling

LLM operations are wrapped in specialized error handlers to provide consistent API responses even when upstream providers fail.

**Natural Language to Code Entity Space: Error Flow**

```mermaid
graph LR
    ProviderError["Provider API Error<br/>(e.g. Rate Limit, Auth)"]
    
    subgraph "Error Handling Logic"
        Handler["handle_llm_client_exceptions(e)<br/>[utils/llm_client_error_handler.py]"]
        OpenAIError["openai.OpenAIError"]
        HTTPExc["fastapi.HTTPException"]
    end

    subgraph "API Response Entities"
        APIError["APIErrorModel<br/>[models/api_error_model.py]"]
        SSEError["SSEErrorResponse<br/>[models/sse_response.py]"]
    end

    ProviderError --> OpenAIError
    OpenAIError --> Handler
    Handler --> HTTPExc
    HTTPExc --> APIError
    HTTPExc --> SSEError
```

The system uses `handle_llm_client_exceptions` to catch provider-specific errors (like OpenAI's `APIStatusError`) and convert them into standard FastAPI `HTTPException` objects [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:124](). In streaming contexts, these are yielded as `SSEErrorResponse` objects [servers/fastapi/api/v1/ppt/endpoints/outlines.py:76]().

For details on provider-specific error handling, see [Error Handling](#4.4).

Sources: [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:124](), [servers/fastapi/api/v1/ppt/endpoints/outlines.py:75-77](), [servers/fastapi/utils/llm_client_error_handler.py:1-20]()

---

