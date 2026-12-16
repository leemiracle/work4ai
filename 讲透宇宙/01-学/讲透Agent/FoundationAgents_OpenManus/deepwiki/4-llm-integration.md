<!-- source: DeepWiki mcp.deepwiki.com · repo FoundationAgents/OpenManus · page 4 LLM Integration · fetched 2026-11-13 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/base.py](app/agent/base.py)
- [app/bedrock.py](app/bedrock.py)
- [app/llm.py](app/llm.py)
- [app/schema.py](app/schema.py)
- [app/tool/base.py](app/tool/base.py)

</details>



This document covers the LLM integration layer that provides unified access to multiple AI providers with token management, multimodal support, and tool calling capabilities. For specific LLM provider configuration details, see [LLM Configuration](#5.2). For agent-level LLM usage patterns, see [Agent Architecture](#2).

## Architecture Overview

The LLM integration system provides a unified abstraction layer over multiple AI providers, handling message formatting, token counting, error handling, and retry logic automatically.

### LLM Integration Architecture

```mermaid
graph TB
    subgraph "Agent Layer"
        BaseAgent["BaseAgent"]
        ToolCallAgent["ToolCallAgent"]
        ManusAgent["Manus"]
    end
    
    subgraph "LLM Abstraction Layer"
        LLMClass["LLM Class<br/>(Singleton)"]
        TokenCounter["TokenCounter"]
        MessageFormatter["format_messages()"]
    end
    
    subgraph "Provider Clients"
        OpenAIClient["AsyncOpenAI"]
        AzureClient["AsyncAzureOpenAI"]
        BedrockClient["BedrockClient"]
    end
    
    subgraph "API Methods"
        AskMethod["ask()"]
        AskTool["ask_tool()"]
        AskImages["ask_with_images()"]
    end
    
    subgraph "External APIs"
        OpenAIAPI["OpenAI API"]
        AzureAPI["Azure OpenAI"]
        BedrockAPI["AWS Bedrock"]
    end
    
    BaseAgent --> LLMClass
    ToolCallAgent --> LLMClass
    ManusAgent --> LLMClass
    
    LLMClass --> TokenCounter
    LLMClass --> MessageFormatter
    LLMClass --> AskMethod
    LLMClass --> AskTool
    LLMClass --> AskImages
    
    AskMethod --> OpenAIClient
    AskTool --> OpenAIClient
    AskImages --> OpenAIClient
    
    AskMethod --> AzureClient
    AskTool --> AzureClient
    AskImages --> AzureClient
    
    AskMethod --> BedrockClient
    AskTool --> BedrockClient
    AskImages --> BedrockClient
    
    OpenAIClient --> OpenAIAPI
    AzureClient --> AzureAPI
    BedrockClient --> BedrockAPI
```

Sources: [app/llm.py:174-227](), [app/agent/base.py:32-33](), [app/bedrock.py:37-47]()

## Core LLM Class

The `LLM` class implements a singleton pattern to manage LLM instances and provides three main interaction methods: `ask()`, `ask_tool()`, and `ask_with_images()`.

### LLM Class Initialization

```mermaid
graph TB
    LLMNew["LLM.__new__()"]
    InstanceCheck["Check _instances cache"]
    CreateInstance["Create new instance"]
    LLMInit["LLM.__init__()"]
    ConfigLoad["Load LLMSettings"]
    ClientInit["Initialize Provider Client"]
    TokenizerInit["Initialize Tokenizer"] 
    CounterInit["Initialize TokenCounter"]
    
    LLMNew --> InstanceCheck
    InstanceCheck --> |"Not cached"| CreateInstance
    InstanceCheck --> |"Cached"| ReturnCached["Return cached instance"]
    CreateInstance --> LLMInit
    LLMInit --> ConfigLoad
    ConfigLoad --> ClientInit
    ClientInit --> TokenizerInit
    TokenizerInit --> CounterInit
    
    subgraph "Provider Selection"
        AzureCheck["api_type == 'azure'"]
        AWSCheck["api_type == 'aws'"]
        DefaultClient["AsyncOpenAI"]
    end
    
    ClientInit --> AzureCheck
    AzureCheck --> |"Yes"| AsyncAzureOpenAI
    AzureCheck --> |"No"| AWSCheck
    AWSCheck --> |"Yes"| BedrockClient
    AWSCheck --> |"No"| DefaultClient
```

Sources: [app/llm.py:177-227]()

The `LLM` class uses a singleton pattern where instances are cached by `config_name` in the `_instances` class variable, ensuring efficient resource usage across agents:

- **Singleton Implementation**: `__new__()` method checks cache before creating instances
- **Provider Support**: Automatically selects client based on `api_type` configuration  
- **Token Management**: Initializes tiktoken tokenizer with fallback to `cl100k_base`
- **Instance Caching**: Prevents duplicate initialization for the same configuration
- **Token Tracking**: Maintains `total_input_tokens` and `total_completion_tokens` counters

## Message Formatting System

The `format_messages()` method converts between OpenManus `Message` objects and provider-specific formats, handling multimodal content and base64 images.

### Message Processing Flow

```mermaid
graph TD
    InputMessages["List[Message | dict]"]
    FormatMessages["format_messages()"]
    MessageValidation["Validate Role"]
    ImageProcessing["Process base64_image"]
    ContentConversion["Convert Content Format"]
    OutputMessages["List[dict] (OpenAI Format)"]
    
    InputMessages --> FormatMessages
    FormatMessages --> MessageValidation
    MessageValidation --> ImageProcessing
    ImageProcessing --> ContentConversion
    ContentConversion --> OutputMessages
    
    subgraph "Image Handling"
        ImageSupport["supports_images?"]
        CreateMultimodal["Create Multimodal Content"]
        RemoveImage["Remove base64_image"]
    end
    
    ImageProcessing --> ImageSupport
    ImageSupport --> |"Yes"| CreateMultimodal
    ImageSupport --> |"No"| RemoveImage
```

Sources: [app/llm.py:266-352]()

The message formatter handles:
- **Role Validation**: Ensures roles match `ROLE_VALUES` from schema
- **Image Integration**: Converts base64 images to OpenAI multimodal format
- **Content Normalization**: Standardizes string and list content formats

## Token Management

The `TokenCounter` class provides accurate token counting for text and multimodal content, supporting OpenAI's token calculation methods.

### Token Counting Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `count_text()` | Text token counting | Uses tiktoken encoder |
| `count_image()` | Image token calculation | OpenAI vision model formulas |
| `count_message_tokens()` | Full message counting | Combines text + image + format tokens |
| `count_tool_calls()` | Tool call tokens | Function name + arguments |

### Image Token Calculation

```mermaid
graph TD
    ImageInput["Image Input"]
    DetailCheck["Check detail level"]
    LowDetail["detail == 'low'"]
    HighDetail["detail == 'high/medium'"]
    
    ImageInput --> DetailCheck
    DetailCheck --> LowDetail
    DetailCheck --> HighDetail
    
    LowDetail --> FixedTokens["85 tokens"]
    
    HighDetail --> ScaleToMax["Scale to 2048x2048"]
    ScaleToMax --> ScaleShort["Scale shortest side to 768px"]
    ScaleShort --> CountTiles["Count 512px tiles"]
    CountTiles --> CalcFinal["tiles * 170 + 85 tokens"]
```

Sources: [app/llm.py:45-171]()

Token limits are enforced through:
- **Input Tracking**: `total_input_tokens` accumulation
- **Limit Checking**: `check_token_limit()` validation
- **Exception Handling**: `TokenLimitExceeded` for limit violations

## Provider Integration

### Supported Providers

| Provider | Client Class | Configuration Key |
|----------|-------------|-------------------|
| OpenAI | `AsyncOpenAI` | `api_type: "openai"` |
| Azure OpenAI | `AsyncAzureOpenAI` | `api_type: "azure"` |
| AWS Bedrock | `BedrockClient` | `api_type: "aws"` |

### AWS Bedrock Integration

The `BedrockClient` provides OpenAI-compatible interface for AWS Bedrock models through format conversion.

```mermaid
graph LR
    OpenAIFormat["OpenAI Format"]
    BedrockConvert["Format Conversion"]
    BedrockAPI["Bedrock API"]
    ResponseConvert["Response Conversion"]
    OpenAIResponse["OpenAI Response"]
    
    OpenAIFormat --> BedrockConvert
    BedrockConvert --> BedrockAPI
    BedrockAPI --> ResponseConvert
    ResponseConvert --> OpenAIResponse
    
    subgraph "Conversion Methods"
        MsgConvert["_convert_openai_messages_to_bedrock_format()"]
        ToolConvert["_convert_openai_tools_to_bedrock_format()"]
        RespConvert["_convert_bedrock_response_to_openai_format()"]
    end
```

Sources: [app/bedrock.py:86-194]()

## Tool Calling Integration

The `ask_tool()` method enables function calling with automatic tool description formatting and response parsing.

### Tool Call Flow

```mermaid
sequenceDiagram
    participant Agent
    participant LLM as "LLM.ask_tool()"
    participant TokenCounter
    participant Provider as "Provider API"
    
    Agent->>LLM: "ask_tool(messages, tools, tool_choice)"
    LLM->>LLM: "format_messages(messages, supports_images)"
    LLM->>TokenCounter: "count_message_tokens() + tool tokens"
    LLM->>LLM: "check_token_limit()"
    LLM->>LLM: "Validate tool_choice in TOOL_CHOICE_VALUES"
    LLM->>LLM: "Set params based on REASONING_MODELS"
    LLM->>Provider: "chat.completions.create(tools=tools)"
    Provider->>LLM: "ChatCompletionMessage"
    LLM->>LLM: "update_token_count()"
    LLM->>Agent: "Return message with tool_calls"
```

Sources: [app/llm.py:644-766]()

Key features:
- **Tool Validation**: Ensures tools have required `type` field
- **Token Accounting**: Includes tool descriptions in token count  
- **Choice Validation**: Validates `tool_choice` against `TOOL_CHOICE_VALUES`
- **Reasoning Model Support**: Uses `max_completion_tokens` for models in `REASONING_MODELS` 
- **Image Support**: Handles multimodal content when `supports_images` is enabled
- **Non-streaming**: Always uses `stream=False` for tool requests

## Multimodal Support

Models supporting vision capabilities are defined in `MULTIMODAL_MODELS` constant and enable image processing through `ask_with_images()`.

### Model Constants

The LLM integration defines two important model categories:

```python
REASONING_MODELS = ["o1", "o3-mini"]
MULTIMODAL_MODELS = [
    "gpt-4-vision-preview",
    "gpt-4o", 
    "gpt-4o-mini",
    "claude-3-opus-20240229",
    "claude-3-sonnet-20240229", 
    "claude-3-haiku-20240307"
]
```

**Reasoning Models**: Use `max_completion_tokens` instead of `max_tokens` and don't support temperature settings due to their internal reasoning process.

**Multimodal Models**: Support vision capabilities through `ask_with_images()` method and automatic base64 image processing.

Sources: [app/llm.py:34-42]()

### Image Processing Pipeline

```mermaid
graph TD
    ImageInput["Image URLs/Data"]
    ModelCheck["Check MULTIMODAL_MODELS"]
    FormatContent["Format Multimodal Content"]
    AttachImages["Attach to User Message"]
    
    ImageInput --> ModelCheck
    ModelCheck --> FormatContent
    FormatContent --> AttachImages
    
    subgraph "Content Formats"
        TextOnly["Text string"]
        TextObject["{type: 'text', text: '...'}"]
        ImageObject["{type: 'image_url', image_url: {...}}"]
    end
    
    FormatContent --> TextObject
    FormatContent --> ImageObject
```

Sources: [app/llm.py:488-617]()

## Error Handling and Retry Logic

All LLM methods implement comprehensive error handling with exponential backoff retry strategies.

### Retry Configuration

```python
@retry(
    wait=wait_random_exponential(min=1, max=60),
    stop=stop_after_attempt(6), 
    retry=retry_if_exception_type((OpenAIError, Exception, ValueError))
)
```

### Exception Hierarchy

| Exception Type | Retry Behavior | Usage |
|---------------|----------------|--------|
| `TokenLimitExceeded` | No retry | Token limit violations |
| `AuthenticationError` | Retry | Invalid API keys |
| `RateLimitError` | Retry | Rate limiting |
| `APIError` | Retry | General API errors |
| `ValueError` | Retry | Request validation errors |

Sources: [app/llm.py:354-479](), [app/exceptions.py]()

The error handling ensures robust operation across different providers while providing clear feedback for unrecoverable errors like token limit violations.

---

