<!-- source: DeepWiki mcp.deepwiki.com · repo MemoriLabs/Memori · page 4 LLM Integrations · fetched 2026-11-13 -->

# LLM Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/llm.md](docs/features/llm.md)
- [memori/llm/_base.py](memori/llm/_base.py)
- [memori/llm/_clients.py](memori/llm/_clients.py)
- [memori/llm/_iterator.py](memori/llm/_iterator.py)
- [memori/llm/adapters/openai/_adapter.py](memori/llm/adapters/openai/_adapter.py)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/providers/test_bedrock.py](tests/integration/providers/test_bedrock.py)
- [tests/integration/providers/test_openai.py](tests/integration/providers/test_openai.py)
- [tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py](tests/llm/adapters/openai/test_llm_adapters_openai_adapter.py)
- [tests/llm/test_llm_base.py](tests/llm/test_llm_base.py)
- [tests/storage/drivers/test_oceanbase_driver.py](tests/storage/drivers/test_oceanbase_driver.py)

</details>



This document covers Memori's LLM provider integration system, which enables automatic capture and augmentation of LLM interactions across multiple providers. The system uses a registry pattern to detect and wrap LLM client instances, intercepting API calls to inject context and store conversations.

For specific provider configuration details, see:
- OpenAI integration patterns: [OpenAI](#4.1)
- Anthropic integration patterns: [Anthropic](#4.2)
- Google Gemini integration patterns: [Google](#4.3)
- Additional providers (xAI, AWS Bedrock): [Other LLM Providers](#4.4)

For framework-level integrations (LangChain, Pydantic AI, Agno), see [AI Framework Integrations](#6).

## Integration Architecture

Memori's LLM integration uses a wrapper-based architecture that intercepts calls to provider SDKs without requiring code changes beyond initial registration.

### Registration and Invocation Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Registry as "LLM Registry"
    participant Wrapper as "Client Wrapper"
    participant Invoke as "BaseInvoke"
    participant Provider as "LLM Provider API"
    participant Memory as "MemoryManager"

    App->>Registry: mem.llm.register(client)
    Registry->>Registry: Match client type
    Registry->>Wrapper: Initialize wrapper
    Wrapper->>Wrapper: Store original methods
    Wrapper->>Invoke: Wrap methods with Invoke
    Wrapper-->>App: Return wrapped client

    App->>Wrapper: client.chat.completions.create()
    Wrapper->>Invoke: invoke(kwargs)
    Invoke->>Invoke: inject_conversation_messages()
    Invoke->>Invoke: inject_recalled_facts()
    Invoke->>Provider: Make LLM API call
    Provider-->>Invoke: Return response
    Invoke->>Memory: execute(payload)
    Invoke-->>App: Return response (unchanged)
```

**Sources:** [memori/llm/_base.py:66-124](), [memori/llm/_clients.py:34-74](), [memori/llm/_registry.py]()

### Core Components

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `BaseClient` | [memori/llm/_base.py:66-124]() | Base class for all provider wrappers |
| `BaseInvoke` | [memori/llm/_base.py:126-930]() | Base invocation interceptor with injection logic |
| `Registry` | [memori/llm/_registry.py]() | Client and adapter registry with pattern matching |
| `Invoke` | [memori/llm/_invoke.py]() | Synchronous invocation wrapper |
| `InvokeAsync` | [memori/llm/_invoke.py]() | Asynchronous invocation wrapper |
| `InvokeStream` | [memori/llm/_invoke.py]() | Synchronous streaming wrapper |
| `InvokeAsyncStream` | [memori/llm/_invoke.py]() | Asynchronous streaming wrapper |

**Sources:** [memori/llm/_base.py:66-930](), [memori/llm/_invoke.py]()

## Client Registration System

The registration system uses a decorator-based registry pattern to automatically detect and wrap LLM client instances based on module names.

### Registry Pattern

```mermaid
graph TB
    App["Application Code"]
    Registry["Registry.register_client()"]
    Matcher["Lambda Matcher Function"]
    
    subgraph "Client Wrappers"
        OpenAI["OpenAi Wrapper"]
        Anthropic["Anthropic Wrapper"]
        Google["Google Wrapper"]
        XAi["XAi Wrapper"]
        Agno["Agno Wrapper"]
    end
    
    App -->|"mem.llm.register(client)"| Registry
    Registry -->|"Match by module name"| Matcher
    
    Matcher -->|"type(client).__module__.startswith('openai')"| OpenAI
    Matcher -->|"type(client).__module__.startswith('anthropic')"| Anthropic
    Matcher -->|"type(client).__module__.startswith('google.generativeai')"| Google
    Matcher -->|"'xai' in type(client).__module__.lower()"| XAi
    Matcher -->|"'agno.models' in type(client).__module__"| Agno
```

**Sources:** [memori/llm/_clients.py:34-36](), [memori/llm/_clients.py:77-81](), [memori/llm/_clients.py:410](), [memori/llm/_clients.py:465-467](), [memori/llm/_clients.py:496]()

### Client Wrapper Implementation

Each client wrapper class is decorated with `@Registry.register_client()` and provides a `register()` method:

```python
@Registry.register_client(
    lambda client: type(client).__module__.startswith("anthropic")
)
class Anthropic(BaseClient):
    def register(self, client, _provider=None):
        # Store original methods as backups
        client.beta._messages_create = client.beta.messages.create
        client._messages_create = client.messages.create
        
        # Wrap with Invoke interceptors
        self._wrap_method(
            client.messages,
            "create",
            client,
            "_messages_create",
            _provider,
            ATHROPIC_LLM_PROVIDER,
            client_version,
        )
```

**Sources:** [memori/llm/_clients.py:34-74](), [memori/llm/_base.py:74-123]()

### Method Wrapping

The `BaseClient._wrap_method()` helper automatically detects sync vs async contexts and selects the appropriate wrapper class:

| Original Method Type | Selected Wrapper | Purpose |
|---------------------|------------------|---------|
| Synchronous | `Invoke` | Non-streaming sync calls |
| Synchronous + streaming | `InvokeStream` | Streaming sync calls |
| Asynchronous | `InvokeAsync` | Non-streaming async calls |
| Asynchronous + streaming | `InvokeAsyncStream` | Streaming async calls |

**Sources:** [memori/llm/_base.py:74-123](), [memori/llm/_invoke.py]()

## Invocation Interception

The `BaseInvoke` class intercepts LLM API calls and performs three key operations:

### Pre-Processing Phase

```mermaid
graph LR
    Request["LLM API Request"]
    InjectConv["inject_conversation_messages()"]
    InjectFacts["inject_recalled_facts()"]
    Enhanced["Enhanced Request"]
    
    Request --> InjectConv
    InjectConv --> InjectFacts
    InjectFacts --> Enhanced
    
    subgraph "Context Injection"
        InjectConv
        InjectFacts
    end
```

**Sources:** [memori/llm/_base.py:616-794]()

#### Conversation History Injection

The `inject_conversation_messages()` method retrieves previous messages from storage and prepends them to the request:

```python
def inject_conversation_messages(self, kwargs: dict) -> dict:
    if self.config.cache.conversation_id is None:
        if not self._ensure_cached_conversation_id():
            return kwargs
    
    messages = self.config.storage.driver.conversation.messages.read(
        self.config.cache.conversation_id
    )
    
    # Provider-specific message formatting
    if llm_is_openai(...):
        kwargs["messages"] = messages + kwargs["messages"]
    elif llm_is_anthropic(...):
        filtered_messages = [m for m in messages if m.get("role") != "system"]
        kwargs["messages"] = filtered_messages + kwargs["messages"]
    # ... other providers
```

**Sources:** [memori/llm/_base.py:692-794]()

#### Recall Facts Injection

The `inject_recalled_facts()` method performs semantic search and injects relevant facts into the system prompt:

```python
def inject_recalled_facts(self, kwargs: dict) -> dict:
    # Extract user query
    user_query = self._extract_user_query(kwargs)
    
    # Semantic search
    facts = Recall(self.config).search_facts(user_query, entity_id=entity_id)
    
    # Filter by relevance threshold
    relevant_facts = [
        f for f in facts 
        if _score_for_recall_threshold(f) >= self.config.recall_relevance_threshold
    ]
    
    # Format context
    recall_context = (
        "\n\n<memori_context>\n"
        "Only use the relevant context if it is relevant to the user's query. "
        "Relevant context about the user:\n"
        + "\n".join(fact_lines)
        + "\n</memori_context>"
    )
    
    # Inject into system prompt (provider-specific)
```

**Sources:** [memori/llm/_base.py:616-690]()

### Post-Processing Phase

After receiving the LLM response, `handle_post_response()` stores the conversation and enqueues augmentation:

```mermaid
graph TB
    Response["LLM Response"]
    Format["Format Payload"]
    Memory["MemoryManager.execute()"]
    Augment["Augmentation.enqueue()"]
    
    Response --> Format
    Format --> Memory
    Format --> Augment
    
    Memory --> Storage["Store Conversation"]
    Memory --> Messages["Store Messages"]
    
    Augment --> AA["Advanced Augmentation Pipeline"]
```

**Sources:** [memori/llm/_base.py:856-930]()

## Provider-Specific Handling

Different LLM providers have varying API structures and requirements. Memori handles these differences through provider-specific logic.

### System Prompt Handling

| Provider | Injection Method | Location |
|----------|------------------|----------|
| OpenAI | `messages[0]` with role `"system"` | [memori/llm/_base.py:680-689]() |
| Anthropic | Top-level `system` parameter | [memori/llm/_base.py:665-669]() |
| Google Gemini | `system_instruction` in config | [memori/llm/_base.py:571-593]() |
| xAI | `messages[0]` with role `"system"` | [memori/llm/_base.py:680-689]() |
| Bedrock | Top-level `system` parameter | [memori/llm/_base.py:667]() |

**Sources:** [memori/llm/_base.py:616-690]()

### Protobuf Handling for Google

Google's SDK uses protobuf for request/response serialization. The `uses_protobuf()` flag triggers special handling:

```python
# Google client registration
client.models.generate_content = (
    Invoke(self.config, client.models.actual_generate_content)
    .set_client(_provider, llm_provider, client_version)
    .uses_protobuf()  # Enable protobuf serialization
    .invoke
)
```

**Sources:** [memori/llm/_clients.py:108-113](), [memori/llm/_base.py:226-234]()

### Streaming Configuration

OpenAI and xAI streaming require `stream_options` configuration for usage data:

```python
def configure_for_streaming_usage(self, kwargs: dict) -> dict:
    if llm_is_openai(...) or llm_is_xai(...):
        if kwargs.get("stream", None) and not is_responses_api:
            if stream_options is None or not isinstance(stream_options, dict):
                kwargs["stream_options"] = {}
            kwargs["stream_options"]["include_usage"] = True
    return kwargs
```

**Sources:** [memori/llm/_base.py:161-178]()

## Provider Support Matrix

### Direct SDK Support

| Provider | Module Detection Pattern | Sync | Async | Stream | Wrapper Class |
|----------|-------------------------|------|-------|--------|---------------|
| OpenAI | `type(client).__module__.startswith("openai")` | ✓ | ✓ | ✓ | `OpenAi` |
| Anthropic | `type(client).__module__.startswith("anthropic")` | ✓ | ✓ | ✓ | `Anthropic` |
| Google Gemini | `type(client).__module__.startswith("google.generativeai")` | ✓ | ✓ | ✓ | `Google` |
| xAI Grok | `"xai" in type(client).__module__.lower()` | ✓ | ✓ | ✓ | `XAi` |

**Sources:** [memori/llm/_clients.py:34-570](), [docs/features/llm.md:3-14]()

### Framework Support

| Framework | Registration Method | Wrapper Class | Supported Providers |
|-----------|-------------------|---------------|---------------------|
| LangChain | `mem.llm.register(chatopenai=...)` | `LangChain` | ChatOpenAI, ChatBedrock, ChatGoogleGenerativeAI, ChatVertexAI |
| Pydantic AI | `mem.llm.register(agent)` | `PydanticAi` | OpenAI models via agent |
| Agno | `mem.llm.register(openai_chat=...)` | `Agno` | OpenAI, Anthropic, Google, xAI |

**Sources:** [memori/llm/_clients.py:162-714](), [docs/features/llm.md:12-14]()

## Adapter System

Adapters format provider-specific payloads for augmentation. Each provider has a corresponding adapter registered with matching logic.

### Adapter Architecture

```mermaid
graph TB
    Payload["Payload from BaseInvoke"]
    Registry["Adapter Registry"]
    
    subgraph "Provider Adapters"
        OpenAIAdapter["OpenAI Adapter"]
        AnthropicAdapter["Anthropic Adapter"]
        GoogleAdapter["Google Adapter"]
    end
    
    Format["Formatted Messages"]
    AA["Advanced Augmentation"]
    
    Payload --> Registry
    Registry -->|"llm_is_openai()"| OpenAIAdapter
    Registry -->|"llm_is_anthropic()"| AnthropicAdapter
    Registry -->|"llm_is_google()"| GoogleAdapter
    
    OpenAIAdapter --> Format
    AnthropicAdapter --> Format
    GoogleAdapter --> Format
    
    Format --> AA
```

**Sources:** [memori/llm/adapters/openai/_adapter.py:16-18](), [memori/llm/_base.py:876-929]()

### Adapter Methods

Each adapter implements two methods:

| Method | Purpose | Example |
|--------|---------|---------|
| `get_formatted_query(payload)` | Extract and format input messages | Convert `messages` array to standard format |
| `get_formatted_response(payload)` | Extract and format response content | Extract text from `choices[0].message.content` |

**Sources:** [memori/llm/adapters/openai/_adapter.py:19-180]()

### Message Format Normalization

Adapters normalize provider-specific formats to a standard structure for augmentation:

```python
# Standard format
[
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
]
```

**Sources:** [memori/llm/adapters/openai/_adapter.py:19-74]()

## Idempotent Registration

Client registration is idempotent - registering the same client multiple times has no effect:

```python
# First registration
memori_instance.llm.register(client)
assert client._memori_installed is True

# Second registration (no-op)
memori_instance.llm.register(client)
# Original wrapped methods are preserved
```

This is achieved by checking for the `_memori_installed` flag before wrapping methods.

**Sources:** [memori/llm/_clients.py:42-73](), [tests/integration/conftest.py]()

## xAI Special Handling

xAI's SDK uses a two-step API where `client.chat.create()` returns a `Chat` object that has the actual API methods. Memori wraps both the factory method and the resulting chat object:

```python
def wrapped_create(*args, **kwargs):
    model = kwargs.get("model")
    kwargs = wrappers.inject_conversation_history(kwargs)
    chat_obj = client.chat._create(*args, **kwargs)
    wrappers.wrap_chat_methods(chat_obj, client_version, model)
    return chat_obj

client.chat.create = wrapped_create
```

**Sources:** [memori/llm/_clients.py:550-565]()

## Platform Detection

Memori detects hosting platforms from client base URLs:

```python
def _detect_platform(client):
    if hasattr(client, "base_url"):
        base_url = str(client.base_url).lower()
        if "nebius" in base_url:
            return "nebius"
    return None
```

This enables platform-specific analytics and configuration.

**Sources:** [memori/llm/_clients.py:401-407](), [docs/features/llm.md:147-169]()

---

