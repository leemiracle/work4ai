<!-- source: DeepWiki mcp.deepwiki.com · repo arc53/DocsGPT · page 4 LLM Integration · fetched 2026-11-19 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/Dockerfile](application/Dockerfile)
- [application/app.py](application/app.py)
- [application/core/settings.py](application/core/settings.py)
- [application/requirements.txt](application/requirements.txt)
- [application/wsgi.py](application/wsgi.py)

</details>



This document provides a technical overview of how DocsGPT integrates with various Large Language Model (LLM) providers and manages LLM configurations. The system uses an abstraction layer that enables seamless switching between different providers through environment-based configuration.

## Architecture Overview

DocsGPT employs an object-oriented design pattern to abstract LLM interactions. The system is built around a base abstract class with concrete implementations for each supported LLM provider, and uses a factory pattern to instantiate the appropriate implementation.

```mermaid
classDiagram
    class BaseLLM {
        <<abstract>>
        +gen(model, messages, stream, tools)
        +gen_stream(model, messages, stream, tools)
        #_raw_gen(model, messages, stream, tools)
        #_raw_gen_stream(model, messages, stream, tools)
        +supports_tools()
        +get_supported_attachment_types()
    }
    
    BaseLLM <|-- OpenAILLM
    BaseLLM <|-- GoogleLLM
    BaseLLM <|-- AnthropicLLM
    BaseLLM <|-- HuggingFaceLLM
    BaseLLM <|-- LlamaCpp
    BaseLLM <|-- DocsGPTAPILLM
    BaseLLM <|-- AzureOpenAILLM
    BaseLLM <|-- GroqLLM
    BaseLLM <|-- NovitaLLM
    BaseLLM <|-- PremAILLM
    BaseLLM <|-- SagemakerAPILLM
    
    class LLMCreator {
        +create_llm(type, api_key, user_api_key, decoded_token)
    }
    
    LLMCreator --> BaseLLM : creates
```

Sources:
- [application/llm/base.py:7-67]()
- [application/llm/llm_creator.py:13-35]()

### BaseLLM Abstract Class

The `BaseLLM` class defines the interface that all LLM implementations must follow:

```python
class BaseLLM(ABC):
    def __init__(self, decoded_token=None):
        self.decoded_token = decoded_token
        self.token_usage = {"prompt_tokens": 0, "generated_tokens": 0}
        
    @abstractmethod
    def _raw_gen(self, model, messages, stream, tools, *args, **kwargs):
        pass
        
    def gen(self, model, messages, stream=False, tools=None, *args, **kwargs):
        decorators = [gen_token_usage, gen_cache]
        return self._apply_decorator(
            self._raw_gen,
            decorators=decorators,
            model=model,
            messages=messages,
            stream=stream,
            tools=tools,
            *args,
            **kwargs
        )
```

Key methods include:
- `gen()`: For generating non-streaming responses
- `gen_stream()`: For generating streaming responses
- `_raw_gen()`: Abstract method that concrete implementations must override
- `_raw_gen_stream()`: Abstract method for streaming implementation
- `supports_tools()`: Determines if the LLM can use functions/tools

Both `gen()` and `gen_stream()` apply decorators for token usage tracking and caching before calling the implementation-specific methods.

Sources:
- [application/llm/base.py:7-67]()
- [application/usage.py:29-64]()

### LLMCreator Factory Pattern

The `LLMCreator` serves as a factory for instantiating LLM implementations:

```python
class LLMCreator:
    llms = {
        "openai": OpenAILLM,
        "azure_openai": AzureOpenAILLM,
        "sagemaker": SagemakerAPILLM,
        "huggingface": HuggingFaceLLM,
        "llama.cpp": LlamaCpp,
        "anthropic": AnthropicLLM,
        "docsgpt": DocsGPTAPILLM,
        "premai": PremAILLM,
        "groq": GroqLLM,
        "google": GoogleLLM,
        "novita": NovitaLLM,
    }

    @classmethod
    def create_llm(cls, type, api_key, user_api_key, decoded_token, *args, **kwargs):
        llm_class = cls.llms.get(type.lower())
        if not llm_class:
            raise ValueError(f"No LLM class found for type {type}")
        return llm_class(
            api_key, user_api_key, decoded_token=decoded_token, *args, **kwargs
        )
```

This factory pattern centralizes the creation logic and makes it easy to add new providers.

Sources:
- [application/llm/llm_creator.py:13-35]()

## Request Processing Flow

When a user sends a query to DocsGPT, the following sequence describes how the LLM integration processes the request:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant RAG as "ClassicRAG"
    participant Creator as "LLMCreator"
    participant LLM as "LLM Implementation"
    participant External as "External LLM API"
    
    Client->>RAG: User query
    RAG->>Creator: create_llm(type, api_key, ...)
    Creator->>LLM: Instantiate LLM class
    RAG->>RAG: Search vector store
    RAG->>RAG: Prepare context & messages
    RAG->>LLM: gen() or gen_stream()
    LLM->>LLM: Token usage tracking
    LLM->>LLM: Check cache
    LLM->>LLM: _raw_gen() or _raw_gen_stream()
    LLM->>External: Format & send request
    External->>LLM: Response
    LLM->>RAG: Return formatted response
    RAG->>Client: Response with context
```

Sources:
- [application/retriever/classic_rag.py:8-121]()
- [application/llm/base.py:17-49]()

## 4.1 Supported LLM Providers

DocsGPT integrates with numerous LLM providers through a unified abstraction layer. Each provider is implemented as a subclass of `BaseLLM` and registered in the `LLMCreator` factory.

### Provider Overview

| Provider | Identifier | Class | Streaming | Tools Support | File Attachments |
|----------|-----------|-------|-----------|--------------|------------------|
| DocsGPT Cloud API | `docsgpt` | `DocsGPTAPILLM` | Yes | Yes | No |
| OpenAI | `openai` | `OpenAILLM` | Yes | Yes | Yes (images, PDFs) |
| Azure OpenAI | `azure_openai` | `AzureOpenAILLM` | Yes | Yes | Yes (images, PDFs) |
| Google AI (Gemini) | `google` | `GoogleLLM` | Yes | Yes | Yes (images, PDFs) |
| Anthropic (Claude) | `anthropic` | `AnthropicLLM` | Yes | No | No |
| AWS Sagemaker | `sagemaker` | `SagemakerAPILLM` | Yes | No | No |
| Prem AI | `premai` | `PremAILLM` | Yes | No | No |
| Groq | `groq` | `GroqLLM` | Yes | No | No |
| Novita | `novita` | `NovitaLLM` | Yes | No | No |
| Hugging Face | `huggingface` | `HuggingFaceLLM` | No | No | No |
| Llama.cpp (Local) | `llama.cpp` | `LlamaCpp` | Yes | No | No |

### Provider Selection

The active LLM provider is determined by the `LLM_PROVIDER` environment variable (default: `docsgpt`). The system also supports a fallback LLM configuration for scenarios where the primary provider fails or for specific use cases.

```mermaid
graph TB
    Request["API Request"] --> CheckAgent{"Agent has<br/>custom LLM?"}
    CheckAgent -- Yes --> AgentLLM["Use Agent's LLM Config"]
    CheckAgent -- No --> CheckUser{"User has<br/>API key?"}
    CheckUser -- Yes --> UserLLM["Use User's LLM<br/>(from API key)"]
    CheckUser -- No --> EnvLLM["Use Environment LLM<br/>(LLM_PROVIDER)"]
    
    AgentLLM --> Creator["LLMCreator.create_llm()"]
    UserLLM --> Creator
    EnvLLM --> Creator
    
    Creator --> Factory{"Provider Type"}
    Factory -- "openai" --> OpenAI["OpenAILLM"]
    Factory -- "google" --> Google["GoogleLLM"]
    Factory -- "anthropic" --> Anthropic["AnthropicLLM"]
    Factory -- "llama.cpp" --> Local["LlamaCpp"]
    Factory -- "other" --> Other["Other LLM Implementation"]
    
    OpenAI --> Response["Generate Response"]
    Google --> Response
    Anthropic --> Response
    Local --> Response
    Other --> Response
```

Sources:
- [application/core/settings.py:14-17]()
- [application/core/settings.py:43-45]()
- [application/llm/llm_creator.py:13-35]()

### Provider-Specific Configuration

Each LLM provider requires specific configuration parameters:

**OpenAI:**
- `API_KEY`: OpenAI API key
- `LLM_NAME`: Model name (e.g., `gpt-4o-mini`, `gpt-3.5-turbo`)
- `OPENAI_BASE_URL`: Optional custom base URL for OpenAI-compatible APIs

**Azure OpenAI:**
- `API_KEY`: Azure OpenAI API key
- `OPENAI_API_BASE`: Azure OpenAI endpoint URL
- `OPENAI_API_VERSION`: API version
- `AZURE_DEPLOYMENT_NAME`: Deployment name for answering
- `AZURE_EMBEDDINGS_DEPLOYMENT_NAME`: Deployment name for embeddings

**Google AI (Gemini):**
- `API_KEY`: Google AI API key
- `LLM_NAME`: Model name (e.g., `gemini-2.5-flash`)

**Anthropic:**
- `API_KEY`: Anthropic API key
- `LLM_NAME`: Model name (e.g., `claude-2`)

**AWS Sagemaker:**
- `SAGEMAKER_ENDPOINT`: Endpoint name
- `SAGEMAKER_REGION`: AWS region
- `SAGEMAKER_ACCESS_KEY`: AWS access key
- `SAGEMAKER_SECRET_KEY`: AWS secret key

**Prem AI:**
- `API_KEY`: Prem AI API key
- `PREMAI_PROJECT_ID`: Project ID

**Llama.cpp (Local):**
- `LLM_PATH`: Path to GGUF model file (default: `models/docsgpt-7b-f16.gguf`)

Sources:
- [application/core/settings.py:66-78]()
- [application/core/settings.py:88-94]()
- [application/core/settings.py:23]()

## Message Format Handling

Different LLM providers expect different message formats. DocsGPT handles this by converting messages to the appropriate format before sending them to the provider.

```mermaid
flowchart TB
    Input["Input Messages"] --> FormatCheck{"Provider Type?"}
    FormatCheck -- "OpenAI/Azure" --> OpenAIFormat["_clean_messages_openai()"]
    FormatCheck -- "Google AI" --> GoogleFormat["_clean_messages_google()"]
    FormatCheck -- "Anthropic" --> CustomFormat["Custom Prompt Format"]
    FormatCheck -- "Local Models" --> SimpleFormat["Simple Prompt Format"]
    
    OpenAIFormat --> AttachCheck{"Has Attachments?"}
    GoogleFormat --> AttachCheck
    
    AttachCheck -- Yes --> ProcessAttach["prepare_messages_with_attachments()"]
    AttachCheck -- No --> NoAttach["Standard Request"]
    
    ProcessAttach --> ToolsCheck
    NoAttach --> ToolsCheck
    
    ToolsCheck{"Has Tools?"}
    ToolsCheck -- Yes --> FormatTools["Format Tools for Provider"]
    ToolsCheck -- No --> NoTools["Standard Request"]
    
    FormatTools --> Request["Send to LLM API"]
    NoTools --> Request
    CustomFormat --> Request
    SimpleFormat --> Request
```

Each LLM implementation includes methods to clean and format messages for the specific provider:

### OpenAI Format Handling

```python
def _clean_messages_openai(self, messages):
    cleaned_messages = []
    for message in messages:
        role = message.get("role")
        content = message.get("content")

        if role == "model":
            role = "assistant"

        # Convert content format for OpenAI
        # ...
```

### Google AI Format Handling

```python
def _clean_messages_google(self, messages):
    cleaned_messages = []
    for message in messages:
        role = message.get("role")
        content = message.get("content")

        if role == "assistant":
            role = "model"

        # Convert to Google AI's format
        # ...
```

Sources:
- [application/llm/openai.py:24-88]()
- [application/llm/google_ai.py:149-197]()
- [application/llm/anthropic.py:19-34]()

## Tools and Function Calling

Some LLM providers support tools/function calling, which allows the model to execute functions or make API calls. DocsGPT provides an abstraction for this:

```python
def _supports_tools(self):
    return True
```

For providers that support tools, implementation-specific methods convert tools to the appropriate format:

```python
def _clean_tools_format(self, tools_list):
    # Convert generic tools format to provider-specific format
    # ...
```

### File Attachment Support

Recent LLM providers support file attachments (images, PDFs). DocsGPT includes methods to handle these:

```python
def get_supported_attachment_types(self):
    """Return a list of MIME types supported by this LLM for file uploads."""
    return [
        'application/pdf',
        'image/png',
        'image/jpeg',
        'image/jpg',
        'image/webp',
        'image/gif'
    ]

def prepare_messages_with_attachments(self, messages, attachments=None):
    # Process and attach files to messages
    # ...
```

Sources:
- [application/llm/base.py:51-66]()
- [application/llm/openai.py:146-325]()
- [application/llm/google_ai.py:18-147]()

## 4.2 LLM Configuration

DocsGPT's LLM configuration is managed primarily through environment variables, with support for runtime overrides through agents and API keys.

### Configuration Hierarchy

LLM configuration follows a three-tier hierarchy:

```mermaid
graph TB
    subgraph "Configuration Priority (Highest to Lowest)"
        Agent["Agent-Level Config<br/>Stored in MongoDB agents collection<br/>Per-agent LLM provider and model"]
        APIKey["API Key Config<br/>Stored in MongoDB api_keys collection<br/>Scoped to specific agent"]
        Env["Environment Config<br/>From .env file or environment variables<br/>LLM_PROVIDER, LLM_NAME, API_KEY"]
    end
    
    Agent --> APIKey
    APIKey --> Env
    
    Env --> Primary["Primary LLM<br/>Used for main operations"]
    Env --> Fallback["Fallback LLM<br/>Used when primary fails"]
    
    Primary --> Settings["Settings Object"]
    Fallback --> Settings
    
    Settings --> Runtime["Runtime LLM Creation"]
```

Sources:
- [application/core/settings.py:1-138]()

### Core Environment Variables

The following environment variables control LLM behavior:

| Variable | Description | Default |
|----------|-------------|---------|
| `LLM_PROVIDER` | Primary LLM provider identifier | `docsgpt` |
| `LLM_NAME` | Model name for primary provider | `None` |
| `API_KEY` | API key for primary LLM provider | `None` |
| `EMBEDDINGS_NAME` | Embedding model identifier | `huggingface_sentence-transformers/all-mpnet-base-v2` |
| `EMBEDDINGS_KEY` | API key for embeddings (if separate) | `None` |
| `FALLBACK_LLM_PROVIDER` | Fallback provider identifier | `None` |
| `FALLBACK_LLM_NAME` | Fallback model name | `None` |
| `FALLBACK_LLM_API_KEY` | Fallback provider API key | `None` |

### Token Limits Configuration

DocsGPT maintains per-model token limit configuration to prevent context overflow:

```python
LLM_TOKEN_LIMITS: dict = {
    "gpt-4o-mini": 128000,
    "gpt-3.5-turbo": 4096,
    "claude-2": 1e5,
    "gemini-2.5-flash": 1e6,
}
```

These limits are used to:
- Truncate conversation history when necessary
- Calculate maximum retrievable context
- Validate request sizes before submission

The default maximum history is controlled by `DEFAULT_MAX_HISTORY` (150 tokens).

Sources:
- [application/core/settings.py:14-30]()
- [application/core/settings.py:43-45]()

### Settings Object

The `Settings` class (using `pydantic_settings.BaseSettings`) loads configuration from environment variables and provides type-safe access:

```python
class Settings(BaseSettings):
    AUTH_TYPE: Optional[str] = None
    LLM_PROVIDER: str = "docsgpt"
    LLM_NAME: Optional[str] = None
    EMBEDDINGS_NAME: str = "huggingface_sentence-transformers/all-mpnet-base-v2"
    # ... additional settings
```

The settings object is instantiated once at application startup:

```python
settings = Settings(_env_file=path.joinpath(".env"), _env_file_encoding="utf-8")
```

This singleton instance is imported throughout the application for consistent configuration access.

Sources:
- [application/core/settings.py:12-137]()

### API Key Management

DocsGPT supports multiple levels of API key configuration:

1. **System-level keys**: Set via environment variables (`API_KEY`, `EMBEDDINGS_KEY`)
2. **User-level keys**: Stored in MongoDB `api_keys` collection, linked to specific agents and sources
3. **Runtime keys**: Passed directly in API requests for programmatic access

API keys can be scoped to:
- Specific agents (limiting LLM configuration)
- Specific sources (limiting knowledge base access)
- Token limits (rate limiting)
- Request limits (quota management)

Sources:
- [application/core/settings.py:66-69]()

### Model Selection

Model selection occurs in the following order:

1. **Agent Configuration**: If an agent specifies a custom LLM provider and model, those values take precedence
2. **API Key Configuration**: If authenticated via API key, the key's linked agent configuration is used
3. **User API Key**: If the user provides their own LLM API key, it overrides the system key
4. **Environment Configuration**: Default to `LLM_PROVIDER` and `LLM_NAME` from environment

The `LLMCreator.create_llm()` method handles this resolution:

```python
@classmethod
def create_llm(cls, type, api_key, user_api_key, decoded_token, *args, **kwargs):
    llm_class = cls.llms.get(type.lower())
    if not llm_class:
        raise ValueError(f"No LLM class found for type {type}")
    return llm_class(
        api_key, user_api_key, decoded_token=decoded_token, *args, **kwargs
    )
```

Sources:
- [application/llm/llm_creator.py:27-35]()

### Fallback LLM Configuration

DocsGPT supports a fallback LLM configuration for resilience:

```python
FALLBACK_LLM_PROVIDER: Optional[str] = None
FALLBACK_LLM_NAME: Optional[str] = None
FALLBACK_LLM_API_KEY: Optional[str] = None
```

When configured, the fallback LLM is used when:
- The primary LLM provider experiences errors
- Rate limits are exceeded
- Specific operations require a different model

Sources:
- [application/core/settings.py:43-45]()

## 4.3 Streaming and Response Handling

DocsGPT implements real-time streaming responses using Server-Sent Events (SSE), enabling progressive display of LLM output as it's generated.

### Streaming Architecture

```mermaid
sequenceDiagram
    participant Client as "Client (Browser)"
    participant Answer as "/api/answer endpoint"
    participant RAG as "ClassicRAG.gen_answer_stream()"
    participant LLM as "LLM._raw_gen_stream()"
    participant Provider as "External LLM API"
    
    Client->>Answer: POST /api/answer<br/>(stream=true)
    Answer->>RAG: Initialize RAG pipeline
    RAG->>RAG: Retrieve context from vector store
    RAG->>LLM: gen_stream(model, messages, tools)
    LLM->>Provider: Stream request
    
    loop For each chunk
        Provider->>LLM: Response chunk
        LLM->>RAG: Yield chunk
        RAG->>Answer: Process chunk
        Answer->>Client: SSE event
    end
    
    RAG->>Answer: Complete with sources
    Answer->>Client: Final events (source, end)
```

Sources:
- [application/api/answer.py]() (referenced in system diagrams)

### Server-Sent Events Protocol

DocsGPT streams responses using SSE with a structured event format. Each event has a `type` field that determines how the client should process it:

| Event Type | Description | Payload |
|------------|-------------|---------|
| `id` | Conversation identifier | `{"id": "conv_123"}` |
| `thought` | Reasoning/planning output | `{"thought": "Analyzing the question..."}` |
| `source` | Retrieved document sources | `{"title": "doc.pdf", "text": "...", "page": 5}` |
| `tool_calls` | Tool/function invocations | `{"name": "search", "arguments": {...}, "response": "..."}` |
| `answer` | Incremental answer text | `{"answer": "partial response"}` |
| `error` | Error information | `{"error": "Error message"}` |
| `end` | Stream completion | `{}` |

Example SSE stream:

```
data: {"type": "id", "id": "conv_abc123"}

data: {"type": "thought", "thought": "Searching through documentation..."}

data: {"type": "source", "source": {"title": "Installation Guide", "text": "...", "page": 1}}

data: {"type": "answer", "answer": "To install"}

data: {"type": "answer", "answer": " DocsGPT, you"}

data: {"type": "answer", "answer": " need to..."}

data: {"type": "end"}
```

Sources:
- System Diagram 3 (Conversation and Question-Answering Flow)

### Frontend Streaming Integration

The frontend consumes SSE streams and updates the UI incrementally:

```mermaid
graph TB
    SSE["EventSource<br/>/api/answer"] --> Parser["Parse SSE Events"]
    
    Parser --> TypeCheck{"Event Type"}
    
    TypeCheck -- "id" --> UpdateID["updateStreamingQuery()<br/>Set conversation ID"]
    TypeCheck -- "thought" --> UpdateThought["updateThought()<br/>Display reasoning"]
    TypeCheck -- "source" --> UpdateSource["updateStreamingSource()<br/>Add citation"]
    TypeCheck -- "tool_calls" --> UpdateTools["updateToolCalls()<br/>Show tool execution"]
    TypeCheck -- "answer" --> UpdateAnswer["updateStreamingQuery()<br/>Append text"]
    TypeCheck -- "error" --> HandleError["raiseError()<br/>Display error"]
    TypeCheck -- "end" --> Complete["Complete query<br/>Save to MongoDB"]
    
    UpdateID --> Redux["Redux Store<br/>conversationSlice"]
    UpdateThought --> Redux
    UpdateSource --> Redux
    UpdateTools --> Redux
    UpdateAnswer --> Redux
    HandleError --> Redux
    Complete --> Redux
    
    Redux --> UI["ConversationBubble<br/>Live updates"]
```

The Redux `conversationSlice` manages streaming state with actions for each event type:
- `updateStreamingQuery`: Appends answer chunks and updates status
- `updateThought`: Sets reasoning text
- `updateStreamingSource`: Adds document sources
- `updateToolCalls`: Records tool invocations
- `raiseError`: Handles error states

Sources:
- System Diagram 3 (Conversation and Question-Answering Flow)
- [frontend/src/conversation/conversationSlice.ts]() (referenced in diagrams)

### Token Usage Tracking

During streaming, DocsGPT tracks token usage for analytics and billing:

```mermaid
graph LR
    Stream["LLM Stream"] --> Count["Token Counter"]
    Count --> Prompt["Prompt Tokens"]
    Count --> Generated["Generated Tokens"]
    
    Prompt --> Usage["token_usage object"]
    Generated --> Usage
    
    Usage --> Decorator["gen_token_usage decorator"]
    Decorator --> Update["update_token_usage()"]
    Update --> MongoDB["MongoDB usage collection"]
    
    MongoDB --> Analytics["Analytics Dashboard"]
```

The `gen_token_usage` decorator wraps all LLM calls to:
1. Count input tokens from messages
2. Count output tokens from response
3. Store usage data in MongoDB with:
   - User ID (from JWT token)
   - API key (if applicable)
   - Prompt tokens
   - Generated tokens
   - Timestamp

This enables:
- Per-user usage analytics
- API key quota enforcement
- Cost tracking and reporting
- Rate limiting

Sources:
- [application/usage.py]() (referenced in old content)

### Caching Strategy

DocsGPT implements LLM response caching to reduce costs and latency:

```python
def gen_cache(func):
    def wrapper(self, model, messages, stream, tools, **kwargs):
        # Generate cache key from messages
        cache_key = generate_cache_key(messages)
        
        # Check Redis cache
        cached_response = redis_client.get(cache_key)
        if cached_response:
            return cached_response
        
        # Generate response
        result = func(self, model, messages, stream, tools, **kwargs)
        
        # Cache for future requests
        redis_client.setex(cache_key, 3600, result)
        return result
    return wrapper
```

The cache:
- Uses Redis (database 2, configured via `CACHE_REDIS_URL`)
- Keys are hashed from message content
- TTL is typically 1 hour
- Only caches non-streaming responses
- Respects user authentication (keys include user context)

Sources:
- [application/core/settings.py:62]()

## Adding a New LLM Provider

To add a new LLM provider to DocsGPT:

1. Create a new class that inherits from `BaseLLM`
2. Implement the required methods:
   - `_raw_gen()` for non-streaming responses
   - `_raw_gen_stream()` for streaming responses
   - Optionally, `_supports_tools()` if the provider supports tools
   - Optionally, `get_supported_attachment_types()` and `prepare_messages_with_attachments()`

3. Add the new class to the `llms` dictionary in `LLMCreator`

Here's a simplified example:

```python
class NewProviderLLM(BaseLLM):
    def __init__(self, api_key=None, user_api_key=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.api_key = api_key
        self.user_api_key = user_api_key
        self.client = NewProviderClient(api_key=self.api_key)

    def _raw_gen(self, baseself, model, messages, stream=False, tools=None, **kwargs):
        # Format messages for this provider
        # Make API request
        # Return response
        pass

    def _raw_gen_stream(self, baseself, model, messages, stream=True, tools=None, **kwargs):
        # Format messages for this provider
        # Make streaming API request
        # Yield chunks of the response
        pass

    def _supports_tools(self):
        # Return True if this provider supports tools
        return False
```

Then add it to the `LLMCreator`:

```python
class LLMCreator:
    llms = {
        # Existing providers...
        "new_provider": NewProviderLLM,
    }
```

Sources:
- [application/llm/base.py:7-67]()
- [application/llm/llm_creator.py:13-35]()

## Key Implementation Features

Different LLM providers have specific implementation features:

### OpenAI and Azure OpenAI

- Full support for function calling/tools
- Image and PDF attachment support
- Streaming response support
- Token usage tracking

### Google AI (Gemini)

- Tools support with format conversion
- File attachment support
- System instruction handling
- Streaming response support

### Local Models (Llama.cpp)

- Simple wrapper around llama.cpp
- Thread-safe singleton pattern for model loading
- Basic streaming support
- Simplified prompt format

### Anthropic Claude

- Custom prompt format with `HUMAN_PROMPT` and `AI_PROMPT`
- Streaming response support
- Limited to text-only interactions

Sources:
- [application/llm/openai.py:11-344]()
- [application/llm/google_ai.py:11-325]()
- [application/llm/llama_cpp.py:5-55]()
- [application/llm/anthropic.py:5-50]()

## Conclusion

The LLM integration in DocsGPT provides a flexible and extensible way to work with various language model providers. The abstraction layer makes it easy to add new providers and use them in different parts of the application. This modular design ensures that the core functionality (RAG, search) can work with any supported LLM provider, allowing users to choose the one that best fits their needs and budget.

---

