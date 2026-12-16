<!-- source: DeepWiki mcp.deepwiki.com · repo buzzer-re/Rikugan · page 5 LLM Provider System · fetched 2026-11-16 -->

# LLM Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-plugin.json](ida-plugin.json)
- [plugin.json](plugin.json)
- [requirements.txt](requirements.txt)
- [rikugan/agent/mutation.py](rikugan/agent/mutation.py)
- [rikugan/constants.py](rikugan/constants.py)
- [rikugan/core/types.py](rikugan/core/types.py)
- [rikugan/providers/anthropic_provider.py](rikugan/providers/anthropic_provider.py)
- [rikugan/providers/gemini_provider.py](rikugan/providers/gemini_provider.py)
- [rikugan/providers/openai_provider.py](rikugan/providers/openai_provider.py)
- [tests/core/test_error_hierarchy.py](tests/core/test_error_hierarchy.py)

</details>



The LLM Provider System abstracts multiple LLM providers (Anthropic Claude, OpenAI GPT, Google Gemini, and others) behind a unified interface. This allows Rikugan to seamlessly switch between providers without modifying agent logic. The system handles provider-specific API differences, error mapping, message format normalization, streaming protocols, and authentication methods.

For information about how providers are configured by the user, see [Initial Configuration](#2.2). For information about how the agent orchestrates provider calls, see [Agent Loop](#3.1). For information about how system prompts are constructed and injected, see [System Prompt Construction](#5.5).

---

## Provider Architecture

The provider system follows a factory pattern with a base abstraction layer that normalizes API differences across vendors. Each provider adapter implements the `LLMProvider` interface and handles vendor-specific protocols while presenting a uniform API to the agent.

### Class Hierarchy

```mermaid
classDiagram
    class LLMProvider {
        <<abstract>>
        +api_key: str
        +api_base: str
        +model: str
        +name: str
        +capabilities: ProviderCapabilities
        +chat(messages, tools, temperature, max_tokens, system) Message
        +chat_stream(messages, tools, temperature, max_tokens, system) Generator
        +list_models() list~ModelInfo~
        +auth_status() tuple
        #_get_client() Any
        #_format_messages(messages) list
        #_normalize_response(response) Message
        #_handle_api_error(e) NoReturn
        #_build_request_kwargs(...) dict
        #_call_api(client, kwargs) Any
        #_stream_chunks(client, kwargs) Generator
    }
    
    class AnthropicProvider {
        +name: str = "anthropic"
        -_auth_type: str
        +auth_type: str
        +capabilities: ProviderCapabilities
        -_format_tools(tools) list
        -_read_oauth_from_keychain() str|None
    }
    
    class OpenAIProvider {
        +name: str = "openai"
        +capabilities: ProviderCapabilities
    }
    
    class GeminiProvider {
        +name: str = "gemini"
        -_types: Any
        +capabilities: ProviderCapabilities
        -_build_tools(tools) list
        -_build_contents(messages) list
        -_build_config(...) GenerateContentConfig
    }
    
    class ProviderRegistry {
        <<factory>>
        -_instances: dict
        +register(name, cls)
        +create(name, **kwargs) LLMProvider
        +get_provider(name, **kwargs) LLMProvider
    }
    
    LLMProvider <|-- AnthropicProvider
    LLMProvider <|-- OpenAIProvider
    LLMProvider <|-- GeminiProvider
    ProviderRegistry --> LLMProvider : creates
```

**Provider Class Responsibilities**

```mermaid
graph TB
    subgraph "LLMProvider Base Class"
        Interface["LLMProvider<br/>rikugan/providers/base.py"]
    end
    
    subgraph "Concrete Implementations"
        Anthropic["AnthropicProvider<br/>anthropic_provider.py:91"]
        OpenAI["OpenAIProvider<br/>openai_provider.py:29"]
        Gemini["GeminiProvider<br/>gemini_provider.py:30"]
    end
    
    subgraph "Responsibilities"
        Client["SDK Client<br/>Initialization"]
        Auth["Authentication<br/>Resolution"]
        Format["Message<br/>Formatting"]
        Stream["Streaming<br/>Protocol"]
        Error["Error<br/>Mapping"]
        Tools["Tool Schema<br/>Conversion"]
    end
    
    Interface --> Anthropic
    Interface --> OpenAI
    Interface --> Gemini
    
    Anthropic --> Client
    Anthropic --> Auth
    Anthropic --> Format
    Anthropic --> Stream
    Anthropic --> Error
    Anthropic --> Tools
    
    OpenAI --> Client
    OpenAI --> Auth
    OpenAI --> Format
    OpenAI --> Stream
    OpenAI --> Error
    
    Gemini --> Client
    Gemini --> Auth
    Gemini --> Format
    Gemini --> Stream
    Gemini --> Error
    Gemini --> Tools
```

**Sources:** [rikugan/providers/anthropic_provider.py:91-137](), [rikugan/providers/openai_provider.py:29-51](), [rikugan/providers/gemini_provider.py:30-51]()

---

## Provider Capabilities

Each provider exposes its capabilities through a `ProviderCapabilities` dataclass, enabling runtime feature detection.

| Provider | Streaming | Tool Use | Vision | Max Context | Max Output | Cache Control |
|----------|-----------|----------|--------|-------------|------------|---------------|
| Anthropic | ✓ | ✓ | ✓ | 200,000 | 16,384 | ✓ |
| OpenAI | ✓ | ✓ | ✓ | 128,000 | 16,384 | ✗ |
| Gemini | ✓ | ✓ | ✓ | 1,000,000 | 8,192 | ✗ |

**ProviderCapabilities Structure**

```mermaid
classDiagram
    class ProviderCapabilities {
        +streaming: bool = True
        +tool_use: bool = True
        +vision: bool = False
        +max_context_window: int = 128000
        +max_output_tokens: int = 4096
        +supports_system_prompt: bool = True
        +supports_cache_control: bool = False
    }
```

**Sources:** [rikugan/core/types.py:138-147](), [rikugan/providers/anthropic_provider.py:154-164](), [rikugan/providers/openai_provider.py:58-66](), [rikugan/providers/gemini_provider.py:58-66]()

---

## Authentication Resolution

### Anthropic OAuth and API Key Support

Anthropic uniquely supports both API keys and OAuth tokens. The `resolve_anthropic_auth()` function implements a priority-based credential resolution:

**Authentication Priority Order:**
1. Explicit `api_key` argument
2. `ANTHROPIC_API_KEY` environment variable
3. `CLAUDE_CODE_OAUTH_TOKEN` environment variable
4. macOS Keychain (from `claude setup-token`)

```mermaid
flowchart TD
    Start["resolve_anthropic_auth()"]
    
    ExplicitKey{"api_key<br/>argument?"}
    EnvKey{"ANTHROPIC_API_KEY<br/>env var?"}
    OAuthEnv{"CLAUDE_CODE_OAUTH_TOKEN<br/>env var?"}
    Keychain["Read macOS Keychain<br/>security find-generic-password"]
    KeychainHit{"OAuth token<br/>found?"}
    
    CheckPrefix{"Starts with<br/>sk-ant-oat?"}
    ReturnOAuth["Return (token, 'oauth')"]
    ReturnAPIKey["Return (token, 'api_key')"]
    ReturnEmpty["Return ('', '')"]
    
    Start --> ExplicitKey
    ExplicitKey -->|Yes| CheckPrefix
    ExplicitKey -->|No| EnvKey
    
    CheckPrefix -->|Yes| ReturnOAuth
    CheckPrefix -->|No| ReturnAPIKey
    
    EnvKey -->|Yes| CheckPrefix
    EnvKey -->|No| OAuthEnv
    
    OAuthEnv -->|Yes| ReturnOAuth
    OAuthEnv -->|No| Keychain
    
    Keychain --> KeychainHit
    KeychainHit -->|Yes| ReturnOAuth
    KeychainHit -->|No| ReturnEmpty
```

The OAuth token is retrieved from macOS Keychain using the `security` command-line tool, looking for credentials stored under the service name `"Claude Code-credentials"`. The keychain entry contains JSON with the structure `{"claudeAiOauth": {"accessToken": "sk-ant-oat01-..."}}`.

**Sources:** [rikugan/providers/anthropic_provider.py:32-88](), [rikugan/providers/anthropic_provider.py:99-136]()

### OpenAI and Gemini Authentication

OpenAI and Gemini use simpler environment variable-based authentication:

- **OpenAI:** `OPENAI_API_KEY` environment variable or explicit `api_key` argument
- **Gemini:** `GOOGLE_API_KEY` or `GEMINI_API_KEY` environment variables or explicit `api_key` argument

**Sources:** [rikugan/providers/openai_provider.py:32-34](), [rikugan/providers/gemini_provider.py:33-35]()

---

## Message Format Normalization

Each provider uses a different message format. The provider adapters translate Rikugan's internal `Message` objects to vendor-specific formats.

### Internal Message Format

```mermaid
classDiagram
    class Message {
        +role: Role
        +content: str
        +tool_calls: list~ToolCall~
        +tool_results: list~ToolResult~
        +tool_call_id: str | None
        +name: str | None
        +timestamp: float
        +token_usage: TokenUsage | None
        +id: str
        +_raw_parts: Any
        +to_dict() dict
        +from_dict(d) Message
    }
    
    class Role {
        <<enumeration>>
        SYSTEM
        USER
        ASSISTANT
        TOOL
    }
    
    class ToolCall {
        +id: str
        +name: str
        +arguments: dict
        +make_id() str
    }
    
    class ToolResult {
        +tool_call_id: str
        +name: str
        +content: str
        +is_error: bool
    }
    
    class TokenUsage {
        +prompt_tokens: int
        +completion_tokens: int
        +total_tokens: int
        +cache_read_tokens: int
        +cache_creation_tokens: int
        +context_tokens: int
    }
    
    Message --> Role
    Message --> ToolCall
    Message --> ToolResult
    Message --> TokenUsage
```

**Sources:** [rikugan/core/types.py:12-136]()

### Provider-Specific Format Transformations

**Anthropic Message Format:**
- System messages extracted to separate `system` parameter
- Assistant messages with tool calls use `content` array with `tool_use` blocks
- Tool results sent as user messages with `tool_result` content type
- Thinking blocks wrapped in `<think>` tags

**OpenAI Message Format:**
- System messages included in messages array with `role: "system"`
- Assistant tool calls use `tool_calls` array with `function` objects
- Tool results sent as separate messages with `role: "tool"`
- Reasoning content (o-series models) wrapped in `<think>` tags

**Gemini Message Format:**
- System instruction passed as separate `system_instruction` config parameter
- Assistant messages use `Content` objects with `functionCall` parts
- Tool results sent as `functionResponse` parts in user content
- Thought blocks (Gemini 2.5+) wrapped in `<think>` tags
- Raw parts preserved in `_raw_parts` to maintain `thought_signature` fields

```mermaid
graph LR
    Internal["Message<br/>(Internal Format)"]
    
    subgraph "Anthropic"
        AFormat["_format_messages()"]
        ASystem["system parameter"]
        AMessages["messages array"]
        AToolUse["tool_use blocks"]
    end
    
    subgraph "OpenAI"
        OFormat["_format_messages()"]
        OMessages["messages array"]
        OToolCalls["tool_calls array"]
    end
    
    subgraph "Gemini"
        GFormat["_build_contents()"]
        GSystem["system_instruction"]
        GContents["Content objects"]
        GFunctionCall["functionCall parts"]
    end
    
    Internal --> AFormat
    AFormat --> ASystem
    AFormat --> AMessages
    AFormat --> AToolUse
    
    Internal --> OFormat
    OFormat --> OMessages
    OFormat --> OToolCalls
    
    Internal --> GFormat
    GFormat --> GSystem
    GFormat --> GContents
    GFormat --> GFunctionCall
```

**Sources:** [rikugan/providers/anthropic_provider.py:243-286](), [rikugan/providers/openai_provider.py:111-144](), [rikugan/providers/gemini_provider.py:176-233]()

---

## Tool Schema Conversion

Rikugan uses OpenAI's tool schema format internally. Providers convert this to their native format.

### Tool Schema Formats

**OpenAI Format (Internal Standard):**
```json
{
  "type": "function",
  "function": {
    "name": "tool_name",
    "description": "Tool description",
    "parameters": {
      "type": "object",
      "properties": {...},
      "required": [...]
    }
  }
}
```

**Anthropic Format:**
```json
{
  "name": "tool_name",
  "description": "Tool description",
  "input_schema": {
    "type": "object",
    "properties": {...}
  }
}
```

**Gemini Format (google-genai SDK):**
```python
FunctionDeclaration(
    name="tool_name",
    description="Tool description",
    parameters_json_schema={
        "type": "object",
        "properties": {...}
    }
)
```

```mermaid
flowchart LR
    Internal["OpenAI Schema<br/>(Internal Standard)"]
    
    subgraph "Anthropic Conversion"
        AFormat["_format_tools()"]
        ASchema["Extract function<br/>Rename parameters to input_schema"]
    end
    
    subgraph "Gemini Conversion"
        GFormat["_build_tools()"]
        GDecl["Create FunctionDeclaration<br/>Use parameters_json_schema"]
    end
    
    Internal --> AFormat
    AFormat --> ASchema
    
    Internal --> GFormat
    GFormat --> GDecl
```

**Sources:** [rikugan/providers/anthropic_provider.py:288-300](), [rikugan/providers/gemini_provider.py:153-171]()

---

## Streaming Protocol

All providers support streaming responses, but use different SDK streaming APIs. The base class defines `_stream_chunks()` which yields `StreamChunk` objects.

### StreamChunk Structure

```mermaid
classDiagram
    class StreamChunk {
        +text: str = ""
        +tool_call_id: str | None = None
        +tool_name: str | None = None
        +tool_args_delta: str = ""
        +finish_reason: str | None = None
        +usage: TokenUsage | None = None
        +is_tool_call_start: bool = False
        +is_tool_call_end: bool = False
        +raw_parts: Any = None
    }
```

**Sources:** [rikugan/core/types.py:160-174]()

### Streaming Event Flow

```mermaid
sequenceDiagram
    participant Agent as AgentLoop
    participant Provider as LLMProvider
    participant SDK as Provider SDK
    participant UI as ChatView
    
    Agent->>Provider: chat_stream(messages, tools, ...)
    Provider->>SDK: messages.stream(**kwargs)
    
    loop Streaming chunks
        SDK-->>Provider: vendor-specific chunk
        Provider->>Provider: Parse chunk type
        
        alt Text delta
            Provider-->>Agent: StreamChunk(text="...")
            Agent-->>UI: TEXT_DELTA event
        else Tool call start
            Provider-->>Agent: StreamChunk(tool_call_id, tool_name, is_tool_call_start=True)
            Agent-->>UI: TOOL_CALL_START event
        else Tool args delta
            Provider-->>Agent: StreamChunk(tool_args_delta="...")
            Agent-->>UI: TOOL_ARGS_DELTA event
        else Tool call end
            Provider-->>Agent: StreamChunk(is_tool_call_end=True)
            Agent-->>UI: TOOL_CALL_END event
        else Finish reason
            Provider-->>Agent: StreamChunk(finish_reason="stop")
            Agent-->>UI: TURN_END event
        else Usage update
            Provider-->>Agent: StreamChunk(usage=TokenUsage(...))
            Agent-->>UI: USAGE_UPDATE event
        end
    end
```

**Sources:** [rikugan/providers/anthropic_provider.py:420-514](), [rikugan/providers/openai_provider.py:225-305](), [rikugan/providers/gemini_provider.py:307-362]()

### Provider-Specific Streaming Details

**Anthropic Streaming:**
- Uses `messages.stream()` context manager
- Events: `content_block_start`, `content_block_delta`, `content_block_stop`, `message_delta`, `message_start`
- Thinking blocks detected via `content_block.type == "thinking"`
- Tool calls buffer partial JSON in `input_json_delta` events
- Usage reported in both `message_start` (input tokens) and `message_delta` (output tokens)

**OpenAI Streaming:**
- Uses `chat.completions.create(stream=True, stream_options={"include_usage": True})`
- Chunks contain `choices[0].delta` with incremental updates
- Tool calls tracked by index in `current_tool_calls` dict
- Reasoning content (o-series models) in `delta.reasoning_content`
- Usage sent in final chunk

**Gemini Streaming:**
- Uses `models.generate_content_stream()`
- Chunks contain `candidates[0].content.parts` arrays
- Thought blocks detected via `part.thought` attribute
- Function calls appear as complete `functionCall` parts (not incremental)
- Raw parts accumulated in `all_raw_parts` and sent in final chunk for `_raw_parts` preservation

**Sources:** [rikugan/providers/anthropic_provider.py:420-514](), [rikugan/providers/openai_provider.py:225-305](), [rikugan/providers/gemini_provider.py:307-362]()

---

## Error Handling and Mapping

Providers translate vendor-specific exceptions to Rikugan's error hierarchy. All provider errors inherit from `ProviderError`.

### Error Hierarchy

```mermaid
classDiagram
    class RikuganError {
        <<base exception>>
    }
    
    class ProviderError {
        +provider: str
        +status_code: int
        +retryable: bool
    }
    
    class AuthenticationError {
        +status_code: int = 401
        +retryable: bool = False
    }
    
    class RateLimitError {
        +retry_after: float
        +status_code: int = 429
        +retryable: bool = True
    }
    
    class ContextLengthError {
        +status_code: int = 400
        +retryable: bool = False
    }
    
    RikuganError <|-- ProviderError
    ProviderError <|-- AuthenticationError
    ProviderError <|-- RateLimitError
    ProviderError <|-- ContextLengthError
```

**Sources:** [rikugan/core/errors.py]() (referenced in imports at [rikugan/providers/anthropic_provider.py:13-18](), [rikugan/providers/openai_provider.py:11-16](), [rikugan/providers/gemini_provider.py:11-16]())

### Error Mapping Strategy

Each provider implements `_handle_api_error(e: Exception) -> NoReturn` which always raises a Rikugan error—never returns.

**Anthropic Error Mapping:**

```mermaid
flowchart TD
    Error["SDK Exception"]
    
    Import["Import anthropic module"]
    
    AuthError{"isinstance<br/>AuthenticationError?"}
    RateError{"isinstance<br/>RateLimitError?"}
    BadReq{"isinstance<br/>BadRequestError?"}
    ContextCheck{"'context' or 'token'<br/>in message?"}
    
    RaiseAuth["raise AuthenticationError<br/>(provider='anthropic')"]
    RaiseRate["raise RateLimitError<br/>(provider='anthropic', retry_after=...)"]
    RaiseContext["raise ContextLengthError<br/>(provider='anthropic')"]
    RaiseGeneric["raise ProviderError<br/>(provider='anthropic')"]
    
    Error --> Import
    Import --> AuthError
    
    AuthError -->|Yes| RaiseAuth
    AuthError -->|No| RateError
    
    RateError -->|Yes| RaiseRate
    RateError -->|No| BadReq
    
    BadReq -->|Yes| ContextCheck
    BadReq -->|No| RaiseGeneric
    
    ContextCheck -->|Yes| RaiseContext
    ContextCheck -->|No| RaiseGeneric
```

**OpenAI Error Mapping:**

```mermaid
flowchart TD
    Error["SDK Exception"]
    
    Import["Import openai module"]
    
    AuthError{"isinstance<br/>AuthenticationError?"}
    RateError{"isinstance<br/>RateLimitError?"}
    BadReq{"isinstance<br/>BadRequestError?"}
    ContextCheck{"'context' or 'token'<br/>in message?"}
    
    RaiseAuth["raise AuthenticationError<br/>(provider='openai')"]
    RaiseRate["raise RateLimitError<br/>(provider='openai')"]
    RaiseContext["raise ContextLengthError<br/>(provider='openai')"]
    RaiseGeneric["raise ProviderError<br/>(provider='openai')"]
    
    Error --> Import
    Import --> AuthError
    
    AuthError -->|Yes| RaiseAuth
    AuthError -->|No| RateError
    
    RateError -->|Yes| RaiseRate
    RateError -->|No| BadReq
    
    BadReq -->|Yes| ContextCheck
    BadReq -->|No| RaiseGeneric
    
    ContextCheck -->|Yes| RaiseContext
    ContextCheck -->|No| RaiseGeneric
```

**Gemini Error Mapping:**

Gemini uses both typed exceptions (when `google.api_core.exceptions` is available) and string matching as a fallback.

```mermaid
flowchart TD
    Error["SDK Exception"]
    
    Import{"Import google.api_core<br/>.exceptions?"}
    
    TypedAuth{"isinstance<br/>Unauthenticated or<br/>PermissionDenied?"}
    TypedRate{"isinstance<br/>ResourceExhausted?"}
    TypedInvalid{"isinstance<br/>InvalidArgument?"}
    TokenCheck{"'token' and 'limit/exceed'<br/>in message?"}
    
    StringAuth{"'api key' or 'permission'<br/>or '401' in message?"}
    StringRate{"'rate limit' or 'quota'<br/>or '429' in message?"}
    StringToken{"'token' and 'limit/exceed'<br/>in message?"}
    
    RaiseAuth["raise AuthenticationError<br/>(provider='gemini')"]
    RaiseRate["raise RateLimitError<br/>(provider='gemini')"]
    RaiseContext["raise ContextLengthError<br/>(provider='gemini')"]
    RaiseGeneric["raise ProviderError<br/>(provider='gemini')"]
    
    Error --> Import
    
    Import -->|Success| TypedAuth
    Import -->|Fail| StringAuth
    
    TypedAuth -->|Yes| RaiseAuth
    TypedAuth -->|No| TypedRate
    
    TypedRate -->|Yes| RaiseRate
    TypedRate -->|No| TypedInvalid
    
    TypedInvalid -->|Yes| TokenCheck
    TypedInvalid -->|No| StringAuth
    
    TokenCheck -->|Yes| RaiseContext
    TokenCheck -->|No| StringAuth
    
    StringAuth -->|Yes| RaiseAuth
    StringAuth -->|No| StringRate
    
    StringRate -->|Yes| RaiseRate
    StringRate -->|No| StringToken
    
    StringToken -->|Yes| RaiseContext
    StringToken -->|No| RaiseGeneric
```

**Sources:** [rikugan/providers/anthropic_provider.py:336-361](), [rikugan/providers/openai_provider.py:182-195](), [rikugan/providers/gemini_provider.py:124-151](), [tests/core/test_error_hierarchy.py:104-174]()

---

## Response Normalization

The `_normalize_response()` method converts vendor-specific response objects to Rikugan's internal `Message` format.

### Response Processing Flow

```mermaid
flowchart TD
    Response["Provider-Specific<br/>Response Object"]
    
    subgraph "Anthropic Normalization"
        ABlocks["Iterate response.content blocks"]
        AThink{"block.type == 'thinking'?"}
        AText{"block.type == 'text'?"}
        ATool{"block.type == 'tool_use'?"}
        AWrapThink["Wrap in &lt;think&gt; tags"]
        AAppendText["Append to content_text"]
        ACreateTool["Create ToolCall object"]
        AUsage["Extract response.usage"]
    end
    
    subgraph "OpenAI Normalization"
        OChoice["Get choices[0].message"]
        OReason{"Has reasoning_content?"}
        OWrapReason["Wrap in &lt;think&gt; tags"]
        OContent["Get content text"]
        OTools["Parse tool_calls array"]
        OUsage["Extract response.usage"]
    end
    
    subgraph "Gemini Normalization"
        GParts["Get candidates[0].content.parts"]
        GThought{"part.thought == True?"}
        GText{"Has part.text?"}
        GFunc{"Has part.function_call?"}
        GWrapThought["Wrap in &lt;think&gt; tags"]
        GAppendText["Append to text"]
        GCreateTool["Create ToolCall object"]
        GUsage["Extract usage_metadata"]
        GRaw["Store raw_parts in _raw_parts"]
    end
    
    Message["Message<br/>(Internal Format)"]
    
    Response --> ABlocks
    Response --> OChoice
    Response --> GParts
    
    ABlocks --> AThink
    AThink -->|Yes| AWrapThink
    AThink -->|No| AText
    AText -->|Yes| AAppendText
    AText -->|No| ATool
    ATool -->|Yes| ACreateTool
    ACreateTool --> AUsage
    AAppendText --> AUsage
    AUsage --> Message
    
    OChoice --> OReason
    OReason -->|Yes| OWrapReason
    OReason -->|No| OContent
    OWrapReason --> OContent
    OContent --> OTools
    OTools --> OUsage
    OUsage --> Message
    
    GParts --> GThought
    GThought -->|Yes| GWrapThought
    GThought -->|No| GText
    GWrapThought --> GText
    GText -->|Yes| GAppendText
    GText -->|No| GFunc
    GAppendText --> GFunc
    GFunc -->|Yes| GCreateTool
    GFunc -->|No| GUsage
    GCreateTool --> GUsage
    GUsage --> GRaw
    GRaw --> Message
```

**Sources:** [rikugan/providers/anthropic_provider.py:302-334](), [rikugan/providers/openai_provider.py:146-180](), [rikugan/providers/gemini_provider.py:274-305]()

---

## Cache Control (Anthropic)

Anthropic uniquely supports prompt caching via `cache_control` markers. This reduces costs and latency by reusing previously processed context.

### Cache Control Strategy

Rikugan applies `cache_control: {type: "ephemeral"}` to three locations:

1. **System prompt** - The entire system instruction is cached
2. **Tool list** - The last tool in the tools array is marked (caches entire tool list)
3. **Conversation history** - The last user message is marked (if ≥4 messages exist)

```mermaid
flowchart LR
    System["System Prompt<br/>cache_control: ephemeral"]
    Tools["Tool List<br/>Last tool marked"]
    History["Conversation History<br/>Last user message marked"]
    
    Cache["Anthropic Cache<br/>(5-minute TTL)"]
    
    System --> Cache
    Tools --> Cache
    History --> Cache
    
    Cache --> Request["Subsequent Requests<br/>Use cached blocks"]
```

**Cache Markers in Request:**

```mermaid
graph TB
    subgraph "Request Structure"
        Sys["system: [<br/>  {type: 'text', text: '...', cache_control: {type: 'ephemeral'}}<br/>]"]
        
        Tools["tools: [<br/>  {name: 'tool1', ...},<br/>  {name: 'tool2', ...},<br/>  {name: 'toolN', ..., cache_control: {type: 'ephemeral'}}<br/>]"]
        
        Msgs["messages: [<br/>  {role: 'user', content: [<br/>    {type: 'text', text: '...', cache_control: {type: 'ephemeral'}}<br/>  ]}<br/>]"]
    end
    
    Sys --> Cache["Cache Layer"]
    Tools --> Cache
    Msgs --> Cache
```

**Cache Usage Reporting:**

The `TokenUsage` object tracks cache hits and writes:
- `cache_read_tokens`: Tokens retrieved from cache (no processing cost)
- `cache_creation_tokens`: Tokens written to cache (1.25x cost)

**Sources:** [rikugan/providers/anthropic_provider.py:363-413](), [rikugan/core/types.py:38-50]()

---

## Model Information and Discovery

Providers implement `list_models()` to fetch available models from the API. Each provider includes built-in fallback model lists.

### Model Discovery Flow

```mermaid
sequenceDiagram
    participant UI as SettingsDialog
    participant Provider as LLMProvider
    participant SDK as Provider SDK
    participant Fallback as _builtin_models()
    
    UI->>Provider: list_models()
    Provider->>Provider: Check _cached_models
    
    alt Models cached
        Provider-->>UI: Return cached list
    else Not cached
        Provider->>SDK: models.list()
        
        alt API success
            SDK-->>Provider: Model objects
            Provider->>Provider: Parse and filter models
            Provider->>Provider: Cache result
            Provider-->>UI: Return model list
        else API error
            SDK-->>Provider: Exception
            Provider->>Fallback: Call _builtin_models()
            Fallback-->>Provider: Static model list
            Provider->>Provider: Cache result
            Provider-->>UI: Return fallback list
        end
    end
```

**ModelInfo Structure:**

```mermaid
classDiagram
    class ModelInfo {
        +id: str
        +name: str
        +provider: str
        +context_window: int
        +max_output_tokens: int
        +supports_tools: bool
        +supports_vision: bool
    }
```

**Built-in Models by Provider:**

| Provider | Model ID | Display Name | Context Window | Max Output |
|----------|----------|--------------|----------------|------------|
| Anthropic | claude-sonnet-4-6 | Claude Sonnet 4.6 | 200,000 | 8,192 |
| Anthropic | claude-opus-4-6 | Claude Opus 4.6 | 200,000 | 16,384 |
| OpenAI | gpt-4o | GPT-4o | 128,000 | 16,384 |
| OpenAI | gpt-4o-mini | GPT-4o Mini | 128,000 | 16,384 |
| OpenAI | o3-mini | o3-mini | 200,000 | 100,000 |
| Gemini | gemini-2.5-pro-preview-06-05 | Gemini 2.5 Pro | 1,000,000 | 65,536 |
| Gemini | gemini-2.0-flash | Gemini 2.0 Flash | 1,000,000 | 8,192 |

**Sources:** [rikugan/providers/anthropic_provider.py:166-241](), [rikugan/providers/openai_provider.py:68-109](), [rikugan/providers/gemini_provider.py:68-122](), [rikugan/core/types.py:149-158]()

---

## Request Construction

Each provider builds vendor-specific request parameters via `_build_request_kwargs()`.

### Request Parameter Assembly

```mermaid
flowchart TD
    Input["Input Parameters:<br/>messages, tools, temperature,<br/>max_tokens, system"]
    
    subgraph "Anthropic Request"
        AFormat["_format_messages()<br/>Extract system messages"]
        ASystem["Build system array<br/>with cache_control"]
        ATools["_format_tools()<br/>Add cache_control to last tool"]
        AHistory["Add cache_control<br/>to last user message"]
        AKwargs["Assemble kwargs:<br/>model, messages, max_tokens,<br/>temperature, system, tools"]
    end
    
    subgraph "OpenAI Request"
        OSystem["Prepend system message<br/>to messages array"]
        OFormat["_format_messages()<br/>Convert all messages"]
        OKwargs["Assemble kwargs:<br/>model, messages, max_tokens,<br/>temperature, tools"]
    end
    
    subgraph "Gemini Request"
        GContents["_build_contents()<br/>Create Content objects"]
        GConfig["_build_config()<br/>system_instruction, tools,<br/>temperature, max_output_tokens"]
        GKwargs["Assemble kwargs:<br/>model, contents, config"]
    end
    
    Output["Provider-Specific kwargs dict"]
    
    Input --> AFormat
    Input --> OSystem
    Input --> GContents
    
    AFormat --> ASystem
    ASystem --> ATools
    ATools --> AHistory
    AHistory --> AKwargs
    AKwargs --> Output
    
    OSystem --> OFormat
    OFormat --> OKwargs
    OKwargs --> Output
    
    GContents --> GConfig
    GConfig --> GKwargs
    GKwargs --> Output
```

**Sources:** [rikugan/providers/anthropic_provider.py:363-414](), [rikugan/providers/openai_provider.py:197-219](), [rikugan/providers/gemini_provider.py:255-268]()

---

## Gemini Raw Parts Preservation

Gemini 2.5+ models attach `thought_signature` metadata to `functionCall` parts. These signatures must be preserved when replaying assistant messages—reconstructing from `ToolCall` objects strips them.

### Raw Parts Flow

```mermaid
sequenceDiagram
    participant Loop as AgentLoop
    participant Provider as GeminiProvider
    participant SDK as Gemini SDK
    
    Loop->>Provider: chat_stream(...)
    Provider->>SDK: generate_content_stream(...)
    
    loop Streaming
        SDK-->>Provider: Chunk with parts
        Provider->>Provider: Accumulate in all_raw_parts
        Provider-->>Loop: StreamChunk(...)
    end
    
    Provider->>Provider: Create Message object
    Provider->>Provider: Set _raw_parts = all_raw_parts
    Provider-->>Loop: Return Message
    
    Loop->>Loop: Append Message to conversation
    
    Note over Loop: Next turn
    
    Loop->>Provider: chat_stream(updated messages, ...)
    Provider->>Provider: _build_contents(messages)
    
    alt Message has _raw_parts
        Provider->>Provider: Use _raw_parts directly<br/>(preserves thought_signature)
    else No _raw_parts
        Provider->>Provider: Reconstruct from ToolCall objects<br/>(loses thought_signature)
    end
    
    Provider->>SDK: generate_content_stream(contents)
```

**Sources:** [rikugan/providers/gemini_provider.py:176-233](), [rikugan/providers/gemini_provider.py:307-362](), [rikugan/core/types.py:53-65]()

---

## Dependencies and Installation

The provider system requires vendor SDKs to be installed. These are declared in package manifests.

**Python Dependencies:**

| Package | Minimum Version | Provider |
|---------|----------------|----------|
| `anthropic` | 0.39.0 | Anthropic |
| `openai` | 1.50.0 | OpenAI |
| `google-genai` | 1.0.0 | Gemini |

**Installation Locations:**

- **IDA Pro:** Listed in `ida-plugin.json` → `pythonDependencies`
- **Binary Ninja:** Listed in `plugin.json` → `dependencies.pip`
- **Standalone:** Listed in `requirements.txt`

**Lazy Loading:**

Providers use `importlib.import_module()` to import SDKs only when instantiated, preventing import errors when an SDK is not installed for an unused provider.

**Sources:** [ida-plugin.json:20-27](), [plugin.json:23-30](), [requirements.txt:1-5](), [rikugan/providers/anthropic_provider.py:111-117](), [rikugan/providers/openai_provider.py:38-44](), [rikugan/providers/gemini_provider.py:41-46]()

---

