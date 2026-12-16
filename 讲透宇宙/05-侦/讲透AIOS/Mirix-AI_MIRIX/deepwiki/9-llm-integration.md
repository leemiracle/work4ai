<!-- source: DeepWiki mcp.deepwiki.com · repo Mirix-AI/MIRIX · page 9 LLM Integration · fetched 2026-11-16 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mirix/configs/examples/mirix_azure.yaml](mirix/configs/examples/mirix_azure.yaml)
- [mirix/configs/examples/mirix_claude.yaml](mirix/configs/examples/mirix_claude.yaml)
- [mirix/configs/examples/mirix_gemini.yaml](mirix/configs/examples/mirix_gemini.yaml)
- [mirix/configs/examples/mirix_gemini_single_agent.yaml](mirix/configs/examples/mirix_gemini_single_agent.yaml)
- [mirix/configs/examples/mirix_openai.yaml](mirix/configs/examples/mirix_openai.yaml)
- [mirix/configs/examples/mirix_openai_single_agent.yaml](mirix/configs/examples/mirix_openai_single_agent.yaml)
- [mirix/llm_api/openai_client.py](mirix/llm_api/openai_client.py)
- [mirix/schemas/agent.py](mirix/schemas/agent.py)
- [mirix/schemas/llm_config.py](mirix/schemas/llm_config.py)
- [mirix/schemas/openai/chat_completion_request.py](mirix/schemas/openai/chat_completion_request.py)

</details>



## Purpose and Scope

This document covers the integration of Large Language Models (LLMs) into MIRIX, including the client implementation, configuration system, and support for multiple LLM providers. The LLM integration layer is responsible for communicating with various LLM providers (OpenAI, Anthropic, Google, Azure, and local models) to power agent reasoning, tool calling, and memory operations.

For information about how agents use LLMs during execution, see [Agent Execution Engine](#6.1). For embedding models used in semantic search, see [Embedding System](#9.3). For external tool integrations, see [External Tool Integrations](#9.4).

## Architecture Overview

The LLM integration layer sits between the agent system and external LLM providers. It provides a unified interface for making LLM requests while handling provider-specific differences.

### System Components

```mermaid
graph TB
    subgraph "Agent System"
        Agent["Agent<br/>(mirix/agent.py)"]
        MetaAgent["MetaAgent"]
    end
    
    subgraph "LLM Integration Layer"
        LLMClientBase["LLMClientBase<br/>(mirix/llm_api/llm_client_base.py)"]
        OpenAIClient["OpenAIClient<br/>(mirix/llm_api/openai_client.py)"]
        AnthropicClient["AnthropicClient<br/>(mirix/llm_api/anthropic_client.py)"]
        GeminiClient["GeminiClient<br/>(mirix/llm_api/gemini_client.py)"]
    end
    
    subgraph "Configuration"
        LLMConfig["LLMConfig<br/>(mirix/schemas/llm_config.py)"]
        ProviderManager["ProviderManager<br/>(mirix/services/provider_manager.py)"]
        ConfigYAML["Configuration YAML Files<br/>(mirix/configs/examples/)"]
    end
    
    subgraph "External Providers"
        OpenAI["OpenAI API<br/>api.openai.com"]
        Anthropic["Anthropic API<br/>api.anthropic.com"]
        Google["Google AI API<br/>generativelanguage.googleapis.com"]
        Azure["Azure OpenAI<br/>*.openai.azure.com"]
        Local["Local Models<br/>LM Studio, vLLM, Ollama"]
    end
    
    Agent --> LLMClientBase
    MetaAgent --> LLMClientBase
    
    LLMClientBase --> OpenAIClient
    LLMClientBase --> AnthropicClient
    LLMClientBase --> GeminiClient
    
    LLMConfig --> OpenAIClient
    LLMConfig --> AnthropicClient
    LLMConfig --> GeminiClient
    
    ConfigYAML --> LLMConfig
    ProviderManager --> OpenAIClient
    
    OpenAIClient --> OpenAI
    OpenAIClient --> Azure
    OpenAIClient --> Local
    AnthropicClient --> Anthropic
    GeminiClient --> Google
```

Sources: [mirix/llm_api/openai_client.py:1-558](), [mirix/schemas/llm_config.py:1-195]()

## Supported LLM Providers

MIRIX supports multiple LLM providers through a unified client interface. The system automatically routes requests to the appropriate client based on the `model_endpoint_type` configuration.

| Provider | Endpoint Type | Default Endpoint | Notes |
|----------|--------------|------------------|-------|
| OpenAI | `openai` | `https://api.openai.com/v1` | Supports GPT-4, GPT-4o, o-series reasoning models |
| Anthropic Claude | `anthropic` | `https://api.anthropic.com/v1` | Supports Claude 3.5 Sonnet and extended thinking |
| Google Gemini | `google_ai` | `https://generativelanguage.googleapis.com` | Supports Gemini 2.0, large context windows |
| Azure OpenAI | `azure_openai` | Custom Azure endpoint | Requires `azure_endpoint`, `azure_deployment`, `api_version` |
| Groq | `groq` | Custom endpoint | OpenAI-compatible API |
| Local (LM Studio) | `lmstudio`, `lmstudio-legacy`, `lmstudio-chatcompletions` | `http://localhost:1234/v1` | OpenAI-compatible local models |
| Local (vLLM) | `vllm` | Custom endpoint | OpenAI-compatible, special tool choice handling |
| Local (Ollama) | `ollama` | `http://localhost:11434` | Local model server |
| Other OpenAI-compatible | `openai` | Custom endpoint | Any OpenAI-compatible API |

Sources: [mirix/schemas/llm_config.py:31-54](), [mirix/configs/examples/mirix_openai.yaml:1-63](), [mirix/configs/examples/mirix_gemini.yaml:1-57](), [mirix/configs/examples/mirix_claude.yaml:1-59](), [mirix/configs/examples/mirix_azure.yaml:1-67]()

## OpenAIClient Implementation

The `OpenAIClient` class is the primary LLM client implementation, supporting both OpenAI and OpenAI-compatible endpoints.

### Main Client Class

```mermaid
graph TB
    subgraph "OpenAIClient Class"
        Init["__init__<br/>(llm_config, file_manager,<br/>cloud_file_mapping_manager)"]
        BuildRequest["build_request_data<br/>(messages, llm_config, tools)"]
        Request["request<br/>(request_data) → dict"]
        RequestAsync["request_async<br/>(request_data) → dict"]
        Stream["stream<br/>(request_data) → Stream"]
        StreamAsync["stream_async<br/>(request_data) → AsyncStream"]
        ConvertResponse["convert_response_to_chat_completion<br/>(response_data) → ChatCompletionResponse"]
        HandleError["handle_llm_error<br/>(e) → Exception"]
    end
    
    subgraph "Helper Methods"
        PrepareKwargs["_prepare_client_kwargs<br/>() → dict"]
        GetToolChoice["_get_tool_choice<br/>(tools, force_tool_call)"]
        SupportsNamed["_supports_named_tool_choice<br/>() → bool"]
        FillImages["fill_image_content_in_messages<br/>(openai_message_list)"]
    end
    
    subgraph "External Libraries"
        OpenAISDK["openai.OpenAI<br/>openai.AsyncOpenAI"]
    end
    
    Init --> PrepareKwargs
    BuildRequest --> GetToolChoice
    BuildRequest --> FillImages
    GetToolChoice --> SupportsNamed
    Request --> PrepareKwargs
    Request --> OpenAISDK
    RequestAsync --> PrepareKwargs
    RequestAsync --> OpenAISDK
    Stream --> OpenAISDK
    StreamAsync --> OpenAISDK
```

Sources: [mirix/llm_api/openai_client.py:66-558]()

### Request Building Process

The `build_request_data` method constructs the request payload for the OpenAI API:

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Client as "OpenAIClient"
    participant Helper as "Helper Methods"
    participant OpenAI as "OpenAI SDK"
    
    Agent->>Client: build_request_data(messages, llm_config, tools)
    
    Client->>Client: Check if reasoning model (o1/o3/gpt-5)
    
    Client->>Helper: cast_message_to_subtype for each message
    Note over Client,Helper: Convert to OpenAI message format<br/>Use 'developer' role for reasoning models
    
    Client->>Helper: _get_tool_choice(tools, force_tool_call)
    Helper->>Helper: _supports_named_tool_choice()
    Helper-->>Client: Return tool_choice (string or object)
    
    Client->>Helper: fill_image_content_in_messages(messages)
    Note over Helper: Convert image URIs to base64<br/>Handle file manager integration
    Helper-->>Client: Messages with encoded images
    
    Client->>Client: Create ChatCompletionRequest
    Note over Client: Include tools, tool_choice,<br/>max_completion_tokens, temperature
    
    Client->>Client: Convert tools to structured output
    Note over Client: Add 'strict' parameter<br/>Remove optional fields
    
    alt Reasoning Model
        Client->>Client: Add reasoning_effort if configured
    end
    
    Client-->>Agent: Return request_data dict
```

Sources: [mirix/llm_api/openai_client.py:176-267]()

### Key Implementation Details

**1. Model-Specific Handling**

The client detects reasoning models (o1, o3, o4, gpt-5) and adjusts behavior:
- Uses `developer` role instead of `system` for reasoning models
- Omits `temperature` parameter for GPT-5
- Adds `reasoning_effort` parameter when `enable_reasoner` is True

[mirix/llm_api/openai_client.py:188-265]()

**2. Tool Choice Logic**

The `_get_tool_choice` method determines the appropriate `tool_choice` parameter based on model capabilities:

```mermaid
graph TD
    Start["_get_tool_choice(tools, force_tool_call)"]
    
    CheckTools{"tools<br/>exists?"}
    CheckVLLM{"Is vLLM<br/>provider?"}
    CheckForced{"force_tool_call<br/>provided?"}
    CheckSupport{"_supports_named_tool_choice<br/>?"}
    
    ReturnNone["return None"]
    ReturnAuto["return 'auto'"]
    ReturnObject["return ToolFunctionChoice<br/>(type='function',<br/>function=FunctionCall(name))"]
    ReturnRequired["return 'required'"]
    
    Start --> CheckTools
    CheckTools -->|No| ReturnNone
    CheckTools -->|Yes| CheckVLLM
    CheckVLLM -->|Yes| ReturnAuto
    CheckVLLM -->|No| CheckForced
    CheckForced -->|Yes| CheckSupport
    CheckForced -->|No| ReturnRequired
    CheckSupport -->|True| ReturnObject
    CheckSupport -->|False| ReturnRequired
```

Sources: [mirix/llm_api/openai_client.py:92-125]()

**3. Named Tool Choice Support**

The `_supports_named_tool_choice` method checks if the endpoint supports OpenAI's object-based tool choice format:
- Returns `True` for `api.openai.com` endpoints
- Returns `True` for `azure_openai` endpoint type
- Returns `False` for other OpenAI-compatible endpoints (vLLM, LM Studio, Ollama)

[mirix/llm_api/openai_client.py:68-90]()

**4. Image Content Handling**

The `fill_image_content_in_messages` method processes images in messages:
- Converts local file paths to base64-encoded data URLs
- Handles remote URLs directly
- Integrates with `file_manager` and `cloud_file_mapping_manager`
- Optionally loads images only for the last message to save context

[mirix/llm_api/openai_client.py:269-384]()

### Making API Calls

The client provides both synchronous and asynchronous methods for making requests:

**Synchronous Request**
```python
# mirix/llm_api/openai_client.py:386-406
def request(self, request_data: dict) -> dict:
    client_kwargs = self._prepare_client_kwargs()
    client = OpenAI(**client_kwargs)
    response: ChatCompletion = client.chat.completions.create(**request_data)
    return response.model_dump()
```

**Asynchronous Request**
```python
# mirix/llm_api/openai_client.py:408-415
async def request_async(self, request_data: dict) -> dict:
    client_kwargs = self._prepare_client_kwargs()
    client = AsyncOpenAI(**client_kwargs)
    response: ChatCompletion = await client.chat.completions.create(**request_data)
    return response.model_dump()
```

**Streaming Support**
```python
# mirix/llm_api/openai_client.py:441-462
def stream(self, request_data: dict) -> Stream[ChatCompletionChunk]:
    client = OpenAI(**self._prepare_client_kwargs())
    response_stream: Stream[ChatCompletionChunk] = client.chat.completions.create(
        **request_data, stream=True
    )
    return response_stream
```

Sources: [mirix/llm_api/openai_client.py:386-462]()

## LLM Configuration

The `LLMConfig` class defines all configuration needed to connect to an LLM provider.

### Configuration Schema

```mermaid
classDiagram
    class LLMConfig {
        +str model
        +str model_endpoint_type
        +Optional[str] model_endpoint
        +Optional[str] model_wrapper
        +int context_window
        +Optional[str] handle
        +float temperature
        +Optional[int] max_tokens
        +bool enable_reasoner
        +Optional[str] reasoning_effort
        +int max_reasoning_tokens
        +Optional[bool] put_inner_thoughts_in_kwargs
        +Optional[str] api_key
        +Optional[str] auth_provider
        +Optional[bool] is_local_model
        +Optional[str] api_version
        +Optional[str] azure_endpoint
        +Optional[str] azure_deployment
        +default_config(model_name) LLMConfig
        +pretty_print() str
    }
    
    class AgentState {
        +LLMConfig llm_config
        +Optional[LLMConfig] topic_extraction_llm_config
    }
    
    class CreateAgent {
        +Optional[LLMConfig] llm_config
        +Optional[LLMConfig] topic_extraction_llm_config
    }
    
    AgentState --> LLMConfig
    CreateAgent --> LLMConfig
```

Sources: [mirix/schemas/llm_config.py:10-195](), [mirix/schemas/agent.py:78-87]()

### Core Configuration Fields

| Field | Type | Description |
|-------|------|-------------|
| `model` | `str` | Model name (e.g., "gpt-4o-mini", "claude-3-5-sonnet-20241022") |
| `model_endpoint_type` | `Literal[...]` | Provider type (openai, anthropic, google_ai, azure_openai, etc.) |
| `model_endpoint` | `Optional[str]` | API endpoint URL |
| `context_window` | `int` | Maximum context window size in tokens |
| `temperature` | `float` | Sampling temperature (default: 0.7) |
| `max_tokens` | `Optional[int]` | Maximum tokens to generate (default: 4096) |
| `handle` | `Optional[str]` | Config identifier in format "provider/model-name" |

Sources: [mirix/schemas/llm_config.py:30-73]()

### Reasoning Model Configuration

For reasoning models (o1, o3, o4, gpt-5), additional fields control extended thinking:

| Field | Type | Description |
|-------|------|-------------|
| `enable_reasoner` | `bool` | Enable extended thinking (auto-enabled for reasoning models) |
| `reasoning_effort` | `Optional[Literal["low", "medium", "high"]]` | Reasoning effort level (OpenAI only) |
| `max_reasoning_tokens` | `int` | Thinking budget, minimum 1024 (Anthropic only) |
| `put_inner_thoughts_in_kwargs` | `Optional[bool]` | Place thinking in tool kwargs vs separate content |

The configuration validator automatically enables `enable_reasoner` for known reasoning model prefixes:

```python
# mirix/schemas/llm_config.py:119-128
@model_validator(mode="before")
@classmethod
def set_default_enable_reasoner(cls, values):
    model = values.get("model", "")
    reasoning_model_prefixes = ["o1", "o3", "o4", "gpt-5"]
    if any(model.startswith(prefix) for prefix in reasoning_model_prefixes):
        values["enable_reasoner"] = True
    return values
```

Sources: [mirix/schemas/llm_config.py:74-148]()

### Provider-Specific Fields

**Azure OpenAI**
```yaml
# mirix/configs/examples/mirix_azure.yaml
llm_config:
  model: "gpt-4o-mini"
  model_endpoint_type: "azure_openai"
  azure_endpoint: "https://your-resource.openai.azure.com/"
  azure_deployment: "gpt-4o-mini"
  api_version: "2024-10-01-preview"
```

| Field | Type | Description |
|-------|------|-------------|
| `api_version` | `Optional[str]` | Azure API version (e.g., "2024-10-01-preview") |
| `azure_endpoint` | `Optional[str]` | Azure resource endpoint |
| `azure_deployment` | `Optional[str]` | Azure deployment name |

**Custom Models**
```yaml
llm_config:
  model: "custom-model"
  model_endpoint_type: "openai"
  model_endpoint: "http://localhost:1234/v1"
  api_key: "custom-key"
  is_local_model: true
```

| Field | Type | Description |
|-------|------|-------------|
| `api_key` | `Optional[str]` | Custom API key for this specific config |
| `auth_provider` | `Optional[str]` | Name of registered auth provider for dynamic headers |
| `is_local_model` | `Optional[bool]` | Whether model is locally hosted |

Sources: [mirix/schemas/llm_config.py:90-115](), [mirix/configs/examples/mirix_azure.yaml:1-67]()

## Request and Response Flow

### Complete Request Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Client as "OpenAIClient"
    participant SDK as "OpenAI SDK"
    participant API as "LLM Provider API"
    
    Agent->>Client: chat_completion_request(messages, tools)
    
    Note over Client: Build Request
    Client->>Client: build_request_data(messages, llm_config, tools)
    Client->>Client: Convert messages to OpenAI format
    Client->>Client: Determine tool_choice
    Client->>Client: Encode images if present
    Client->>Client: Create ChatCompletionRequest
    
    Note over Client: Execute Request
    Client->>Client: _prepare_client_kwargs()
    Note over Client: Get API key from:<br/>1. LLMConfig.api_key<br/>2. ProviderManager override<br/>3. model_settings<br/>4. Environment variables
    
    Client->>Client: Get auth_provider headers if configured
    
    Client->>SDK: OpenAI(**client_kwargs)
    Client->>SDK: client.chat.completions.create(**request_data)
    
    SDK->>API: POST /v1/chat/completions
    API-->>SDK: ChatCompletion response
    SDK-->>Client: ChatCompletion object
    
    Note over Client: Convert Response
    Client->>Client: response.model_dump()
    Client->>Client: convert_response_to_chat_completion(response_data)
    Client-->>Agent: ChatCompletionResponse
    
    Note over Agent: Extract tool_calls if present
    Note over Agent: Execute tools
    Note over Agent: Continue conversation
```

Sources: [mirix/llm_api/openai_client.py:176-439]()

### Response Conversion

The `convert_response_to_chat_completion` method converts the raw API response into a `ChatCompletionResponse` Pydantic model:

```python
# mirix/llm_api/openai_client.py:417-439
def convert_response_to_chat_completion(
    self,
    response_data: dict,
    input_messages: List[PydanticMessage],
) -> ChatCompletionResponse:
    """
    Converts raw OpenAI response dict into the ChatCompletionResponse Pydantic model.
    Handles reasoning content for o1/o3 models.
    """
    chat_completion_response = ChatCompletionResponse(**response_data)
    
    # Log reasoning content if present (for debugging/observability)
    for choice in chat_completion_response.choices:
        if choice.message.reasoning_content:
            logger.debug(
                f"OpenAI reasoning content received: {len(choice.message.reasoning_content)} chars"
            )
    
    return chat_completion_response
```

The response includes:
- `choices`: List of completion choices with messages
- `usage`: Token usage statistics (prompt_tokens, completion_tokens, total_tokens)
- `model`: Model used for generation
- `reasoning_content`: Extended thinking content for reasoning models (if present)

Sources: [mirix/llm_api/openai_client.py:417-439](), [mirix/schemas/openai/chat_completion_response.py:1-100]()

## Tool Choice and Function Calling

MIRIX supports function calling across multiple providers with automatic adaptation to provider capabilities.

### Tool Choice Decision Matrix

```mermaid
graph TB
    Start["Determine tool_choice"]
    
    HasTools{"Tools<br/>provided?"}
    IsVLLM{"Provider is<br/>vLLM?"}
    HasForce{"force_tool_call<br/>specified?"}
    SupportsNamed{"Provider supports<br/>named tool choice?"}
    
    NoChoice["tool_choice = None<br/>(no tools)"]
    AutoChoice["tool_choice = 'auto'<br/>(vLLM compatibility)"]
    NamedChoice["tool_choice = <br/>ToolFunctionChoice<br/>type: function<br/>function.name: tool_name"]
    RequiredChoice["tool_choice = 'required'<br/>(force any tool)"]
    
    Start --> HasTools
    HasTools -->|No| NoChoice
    HasTools -->|Yes| IsVLLM
    IsVLLM -->|Yes| AutoChoice
    IsVLLM -->|No| HasForce
    HasForce -->|Yes| SupportsNamed
    HasForce -->|No| RequiredChoice
    SupportsNamed -->|Yes<br/>OpenAI, Azure| NamedChoice
    SupportsNamed -->|No<br/>LM Studio, Ollama| RequiredChoice
```

Sources: [mirix/llm_api/openai_client.py:68-125]()

### Tool Schema Conversion

Tools are converted to OpenAI's structured output format with strict JSON schema validation:

```python
# mirix/llm_api/openai_client.py:237-248
if data.tools is not None and len(data.tools) > 0:
    # Convert to structured output style (which has 'strict' and no optionals)
    for tool in data.tools:
        try:
            structured_output_version = convert_to_structured_output(
                tool.function.model_dump()
            )
            tool.function = FunctionSchema(**structured_output_version)
        except ValueError as e:
            logger.warning(
                f"Failed to convert tool function to structured output, tool={tool}, error={e}"
            )
```

The `convert_to_structured_output` helper function:
- Adds `"strict": true` to enable strict schema validation
- Removes optional parameters that OpenAI doesn't allow in strict mode
- Ensures schema compliance with OpenAI's structured output requirements

Sources: [mirix/llm_api/openai_client.py:237-248](), [mirix/llm_api/helpers.py:1-100]()

### Tool Call Format

```mermaid
classDiagram
    class Tool {
        +str type
        +FunctionSchema function
    }
    
    class FunctionSchema {
        +str name
        +Optional[str] description
        +Optional[Dict] parameters
    }
    
    class ToolFunctionChoice {
        +Literal["function"] type
        +FunctionCall function
    }
    
    class FunctionCall {
        +str name
    }
    
    class ToolCall {
        +str id
        +Literal["function"] type
        +ToolCallFunction function
    }
    
    class ToolCallFunction {
        +str name
        +str arguments
    }
    
    Tool --> FunctionSchema
    ToolFunctionChoice --> FunctionCall
    ToolCall --> ToolCallFunction
```

Sources: [mirix/schemas/openai/chat_completion_request.py:18-92]()

## Reasoning Models

MIRIX supports reasoning models from OpenAI (o-series, gpt-5) and Anthropic (Claude with extended thinking).

### OpenAI Reasoning Models

**Supported Models**
- o1-preview
- o1-mini  
- o3-mini
- o4-mini
- gpt-5

**Configuration**
```yaml
llm_config:
  model: "o1-preview"
  model_endpoint_type: "openai"
  enable_reasoner: true  # Auto-enabled for o-series
  reasoning_effort: "high"  # Options: low, medium, high
  max_completion_tokens: 8192
```

**Implementation Details**

1. **Developer Role**: Reasoning models use `developer` role instead of `system`:
```python
# mirix/llm_api/openai_client.py:188-206
is_reasoning_model = (
    llm_config.model.startswith("o1")
    or llm_config.model.startswith("o3")
    or llm_config.model.startswith("o4")
    or llm_config.model.startswith("gpt-5")
)

use_developer_message = is_reasoning_model

openai_message_list = [
    cast_message_to_subtype(
        m.to_openai_dict(use_developer_message=use_developer_message)
    )
    for m in messages
]
```

2. **Reasoning Effort**: The `reasoning_effort` parameter controls thinking depth:
```python
# mirix/llm_api/openai_client.py:256-265
if is_reasoning_model and llm_config.enable_reasoner:
    if llm_config.reasoning_effort:
        request_data["reasoning_effort"] = llm_config.reasoning_effort
    logger.debug(
        f"OpenAI reasoning model enabled: {model}, reasoning_effort: {llm_config.reasoning_effort}"
    )
```

3. **Temperature Omission**: GPT-5 doesn't support temperature parameter:
```python
# mirix/llm_api/openai_client.py:231-233
if not (model and model.startswith("gpt-5")):
    request_kwargs["temperature"] = llm_config.temperature
```

4. **Reasoning Content**: The response includes `reasoning_content` field with the model's thinking process:
```python
# mirix/llm_api/openai_client.py:432-437
for choice in chat_completion_response.choices:
    if choice.message.reasoning_content:
        logger.debug(
            f"OpenAI reasoning content received: {len(choice.message.reasoning_content)} chars"
        )
```

Sources: [mirix/llm_api/openai_client.py:188-265](), [mirix/schemas/llm_config.py:119-148]()

### Anthropic Extended Thinking

Anthropic Claude models support extended thinking through a different mechanism:

**Configuration**
```yaml
llm_config:
  model: "claude-3-5-sonnet-20241022"
  model_endpoint_type: "anthropic"
  enable_reasoner: true
  max_reasoning_tokens: 2048  # Minimum 1024
  max_completion_tokens: 8192
  put_inner_thoughts_in_kwargs: false  # Control thinking placement
```

**Key Differences from OpenAI**
- Uses `max_reasoning_tokens` instead of `reasoning_effort`
- Thinking budget must be at least 1024 tokens
- `max_completion_tokens` must be greater than `max_reasoning_tokens`
- Thinking can be placed in tool call kwargs or as separate content

Sources: [mirix/schemas/llm_config.py:74-148](), [mirix/configs/examples/mirix_claude.yaml:1-59]()

## Error Handling

The `OpenAIClient` maps OpenAI SDK exceptions to MIRIX's unified error types.

### Error Mapping

```mermaid
graph LR
    subgraph "OpenAI SDK Errors"
        APIConnection["openai.APIConnectionError"]
        RateLimit["openai.RateLimitError"]
        BadRequest["openai.BadRequestError"]
        Auth["openai.AuthenticationError"]
        Permission["openai.PermissionDeniedError"]
        NotFound["openai.NotFoundError"]
        Unprocessable["openai.UnprocessableEntityError"]
        APIStatus["openai.APIStatusError<br/>(5xx)"]
    end
    
    subgraph "MIRIX Error Types"
        LLMConnection["LLMConnectionError<br/>INTERNAL_SERVER_ERROR"]
        LLMRateLimit["LLMRateLimitError<br/>RATE_LIMIT_EXCEEDED"]
        LLMBadRequest["LLMBadRequestError<br/>INVALID_ARGUMENT"]
        LLMAuth["LLMAuthenticationError<br/>UNAUTHENTICATED"]
        LLMPermission["LLMPermissionDeniedError<br/>PERMISSION_DENIED"]
        LLMNotFound["LLMNotFoundError<br/>NOT_FOUND"]
        LLMUnprocessable["LLMUnprocessableEntityError<br/>INVALID_ARGUMENT"]
        LLMServer["LLMServerError<br/>INTERNAL_SERVER_ERROR"]
    end
    
    APIConnection --> LLMConnection
    RateLimit --> LLMRateLimit
    BadRequest --> LLMBadRequest
    Auth --> LLMAuth
    Permission --> LLMPermission
    NotFound --> LLMNotFound
    Unprocessable --> LLMUnprocessable
    APIStatus --> LLMServer
```

Sources: [mirix/llm_api/openai_client.py:464-557]()

### Error Handling Implementation

```python
# mirix/llm_api/openai_client.py:464-557
def handle_llm_error(self, e: Exception) -> Exception:
    """Maps OpenAI-specific errors to common LLMError types."""
    
    if isinstance(e, openai.APIConnectionError):
        return LLMConnectionError(
            message=f"Failed to connect to OpenAI: {str(e)}",
            code=ErrorCode.INTERNAL_SERVER_ERROR,
            details={"cause": str(e.__cause__) if e.__cause__ else None},
        )
    
    if isinstance(e, openai.RateLimitError):
        return LLMRateLimitError(
            message=f"Rate limited by OpenAI: {str(e)}",
            code=ErrorCode.RATE_LIMIT_EXCEEDED,
            details=e.body,
        )
    
    if isinstance(e, openai.BadRequestError):
        return LLMBadRequestError(
            message=f"Bad request to OpenAI: {str(e)}",
            code=ErrorCode.INVALID_ARGUMENT,
            details=e.body,
        )
    
    # ... additional error mappings
    
    # Fallback for unexpected errors
    return super().handle_llm_error(e)
```

All errors include:
- `message`: Human-readable error description
- `code`: MIRIX error code (from `ErrorCode` enum)
- `details`: Provider-specific error details (often includes `e.body`)

Sources: [mirix/llm_api/openai_client.py:464-557](), [mirix/errors.py:1-200]()

## Configuration Examples

### OpenAI Configuration

```yaml
# mirix/configs/examples/mirix_openai.yaml
llm_config:
  model: "gpt-4o-mini"
  model_endpoint_type: "openai"
  model_endpoint: "https://api.openai.com/v1"
  context_window: 128000
  temperature: 0.7
  max_tokens: 4096

# Optional: separate model for topic extraction
topic_extraction_llm_config:
  model: "gpt-4o-mini"
  model_endpoint_type: "openai"
  model_endpoint: "https://api.openai.com/v1"
  context_window: 128000

embedding_config:
  embedding_model: "text-embedding-3-small"
  embedding_endpoint: "https://api.openai.com/v1"
  embedding_endpoint_type: "openai"
  embedding_dim: 1536
```

Sources: [mirix/configs/examples/mirix_openai.yaml:1-63]()

### Google Gemini Configuration

```yaml
# mirix/configs/examples/mirix_gemini.yaml
llm_config:
  model: "gemini-2.0-flash-exp"
  model_endpoint_type: "google_ai"
  model_endpoint: "https://generativelanguage.googleapis.com"
  context_window: 1000000

topic_extraction_llm_config:
  model: "gemini-2.0-flash-exp"
  model_endpoint_type: "google_ai"
  model_endpoint: "https://generativelanguage.googleapis.com"
  context_window: 1000000

embedding_config:
  embedding_model: "text-embedding-004"
  embedding_endpoint_type: "google_ai"
  embedding_endpoint: "https://generativelanguage.googleapis.com"
  embedding_dim: 768
```

Sources: [mirix/configs/examples/mirix_gemini.yaml:1-57]()

### Anthropic Claude Configuration

```yaml
# mirix/configs/examples/mirix_claude.yaml
llm_config:
  model: "claude-3-5-sonnet-20241022"
  model_endpoint_type: "anthropic"
  model_endpoint: "https://api.anthropic.com/v1"
  context_window: 200000

# Anthropic doesn't provide embeddings, use OpenAI or Google
embedding_config:
  embedding_model: "text-embedding-004"
  embedding_endpoint_type: "google_ai"
  embedding_dim: 768
```

Sources: [mirix/configs/examples/mirix_claude.yaml:1-59]()

### Azure OpenAI Configuration

```yaml
# mirix/configs/examples/mirix_azure.yaml
llm_config:
  model: "gpt-4o-mini"
  model_endpoint_type: "azure_openai"
  model_endpoint: "https://your-resource.openai.azure.com/"
  azure_endpoint: "https://your-resource.openai.azure.com/"
  azure_deployment: "gpt-4o-mini"
  api_version: "2024-10-01-preview"
  context_window: 128000

embedding_config:
  embedding_model: "text-embedding-3-small"
  embedding_endpoint_type: "azure_openai"
  azure_endpoint: "https://your-resource.openai.azure.com/"
  azure_deployment: "text-embedding-3-small"
  api_version: "2024-10-01-preview"
  embedding_dim: 1536
```

Sources: [mirix/configs/examples/mirix_azure.yaml:1-67]()

### Local Model Configuration

```yaml
# LM Studio / vLLM / Ollama
llm_config:
  model: "your-local-model"
  model_endpoint_type: "openai"
  model_endpoint: "http://localhost:1234/v1"
  is_local_model: true
  context_window: 8192
  api_key: "not-needed"  # Optional dummy key

# Ollama
llm_config:
  model: "llama3.2"
  model_endpoint_type: "ollama"
  model_endpoint: "http://localhost:11434"
  context_window: 8192
```

Sources: [mirix/configs/examples/mirix_openai.yaml:20-31]()

## Authentication and API Keys

### API Key Resolution

The client resolves API keys in the following priority order:

```mermaid
graph TD
    Start["Resolve API Key"]
    
    CheckCustom{"LLMConfig.api_key<br/>present?"}
    CheckOverride{"ProviderManager<br/>override exists?"}
    CheckSettings{"model_settings<br/>.openai_api_key?"}
    CheckEnv{"OPENAI_API_KEY<br/>env var?"}
    
    UseCustom["Use LLMConfig.api_key"]
    UseOverride["Use ProviderManager key"]
    UseSettings["Use model_settings key"]
    UseEnv["Use environment variable"]
    UseDummy["Use 'DUMMY_API_KEY'"]
    
    Start --> CheckCustom
    CheckCustom -->|Yes| UseCustom
    CheckCustom -->|No| CheckOverride
    CheckOverride -->|Yes| UseOverride
    CheckOverride -->|No| CheckSettings
    CheckSettings -->|Yes| UseSettings
    CheckSettings -->|No| CheckEnv
    CheckEnv -->|Yes| UseEnv
    CheckEnv -->|No| UseDummy
```

Implementation:

```python
# mirix/llm_api/openai_client.py:127-141
def _prepare_client_kwargs(self) -> dict:
    # Check for custom API key in LLMConfig first (for custom models)
    custom_api_key = getattr(self.llm_config, "api_key", None)
    if custom_api_key:
        api_key = custom_api_key
    else:
        # Check for database-stored API key first, fall back to model_settings and environment
        override_key = ProviderManager().get_openai_override_key()
        api_key = (
            override_key
            or model_settings.openai_api_key
            or os.environ.get("OPENAI_API_KEY")
        )
        # supposedly the openai python client requires a dummy API key
        api_key = api_key or "DUMMY_API_KEY"
```

Sources: [mirix/llm_api/openai_client.py:127-174]()

### Auth Provider Support

For dynamic authentication (e.g., claims-based tickets), MIRIX supports pluggable auth providers:

**Configuration**
```yaml
llm_config:
  model: "custom-model"
  model_endpoint_type: "openai"
  model_endpoint: "https://custom-endpoint.com/v1"
  auth_provider: "custom_auth"  # Name of registered auth provider
```

**Implementation**
```python
# mirix/llm_api/openai_client.py:146-168
headers = {}
if hasattr(self.llm_config, "auth_provider") and self.llm_config.auth_provider:
    from mirix.llm_api.auth_provider import get_auth_provider
    
    auth_provider = get_auth_provider(self.llm_config.auth_provider)
    if auth_provider:
        try:
            auth_headers = auth_provider.get_auth_headers()
            logger.debug(
                f"OpenAI Client - Using auth provider '{self.llm_config.auth_provider}' "
                f"to inject {len(auth_headers)} header(s)"
            )
            headers.update(auth_headers)
        except Exception as e:
            logger.error(
                f"Failed to get auth headers from provider '{self.llm_config.auth_provider}': {e}"
            )

if headers:
    kwargs["default_headers"] = headers
```

Auth providers must implement the `get_auth_headers()` method which returns a dictionary of HTTP headers to include in requests. This enables:
- Time-based token refresh
- Claims-based authentication
- Custom authentication schemes
- Header injection without exposing secrets in config

Sources: [mirix/llm_api/openai_client.py:146-173](), [mirix/schemas/llm_config.py:94-97]()

### Environment Variables

Common environment variables for API keys:

| Provider | Environment Variable |
|----------|---------------------|
| OpenAI | `OPENAI_API_KEY` |
| Anthropic | `ANTHROPIC_API_KEY` |
| Google AI | `GOOGLE_API_KEY` |
| Azure OpenAI | `AZURE_OPENAI_API_KEY` |

Sources: [mirix/llm_api/openai_client.py:138-139]()

---

