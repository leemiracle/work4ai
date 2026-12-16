<!-- source: DeepWiki mcp.deepwiki.com · repo songquanpeng/one-api · page 5 API Provider Adaptors · fetched 2026-11-19 -->

# API Provider Adaptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [relay/adaptor/openai/adaptor.go](relay/adaptor/openai/adaptor.go)
- [relay/adaptor/openai/compatible.go](relay/adaptor/openai/compatible.go)
- [relay/adaptor/openrouter/constants.go](relay/adaptor/openrouter/constants.go)
- [relay/channeltype/define.go](relay/channeltype/define.go)
- [relay/channeltype/url.go](relay/channeltype/url.go)
- [web/air/src/constants/channel.constants.js](web/air/src/constants/channel.constants.js)
- [web/berry/src/constants/ChannelConstants.js](web/berry/src/constants/ChannelConstants.js)
- [web/default/src/constants/channel.constants.js](web/default/src/constants/channel.constants.js)

</details>



The API Provider Adaptors system in One API enables communication with a wide variety of AI service providers through a single, unified interface. This system serves as a translation layer, converting between the standardized OpenAI-compatible API format used internally and the various formats required by different AI providers.

For information about how One API relays requests to these providers, see [Relay System](#3.1). For details on how models are defined and registered, see [Model Management](#3.2).

## Architecture Overview

The adaptor system sits between the relay component and the external API providers, performing critical format conversion in both directions:

```mermaid
flowchart TB
    subgraph "One API System"
        Client[Client Applications]
        Middleware[Relay Middleware]
        Relay[Relay Controller]
        RelayHelper[Relay Helper]
        
        Client --> |API Request| Middleware
        Middleware --> |Forward Request| Relay
        Relay --> |Pre-process Request| RelayHelper
    end
    
    subgraph "Adaptor System"
        AdaptorManager["AdaptorManager (Factory)"]
        
        subgraph "Adaptors"
            OpenAIAdaptor["OpenAI Adaptor"]
            AnthropicAdaptor["Anthropic Adaptor"]
            GeminiAdaptor["Google AI Adaptor"]
            ChineseModelsAdaptor["Chinese Models Adaptor"]
            OtherAdaptors["Other Adaptors"]
        end
        
        RelayHelper --> |"Get Adaptor"| AdaptorManager
        AdaptorManager --> |"Create Appropriate Adaptor"| Adaptors
        
        OpenAIAdaptor -.-> |"Implements Interface"| AdaptorInterface["Adaptor Interface"]
        AnthropicAdaptor -.-> |"Implements Interface"| AdaptorInterface
        GeminiAdaptor -.-> |"Implements Interface"| AdaptorInterface
        ChineseModelsAdaptor -.-> |"Implements Interface"| AdaptorInterface
        OtherAdaptors -.-> |"Implements Interface"| AdaptorInterface
    end
    
    subgraph "External API Providers"
        OpenAI["OpenAI API"]
        Azure["Azure OpenAI"]
        Anthropic["Anthropic Claude"]
        Google["Google AI Models"]
        Chinese["Chinese AI Models"]
        Others["Other Providers"]
    end
    
    OpenAIAdaptor --> |"API Request"| OpenAI
    OpenAIAdaptor --> |"API Request"| Azure
    AnthropicAdaptor --> |"API Request"| Anthropic
    GeminiAdaptor --> |"API Request"| Google
    ChineseModelsAdaptor --> |"API Request"| Chinese
    OtherAdaptors --> |"API Request"| Others
    
    OpenAI --> |"API Response"| OpenAIAdaptor
    Azure --> |"API Response"| OpenAIAdaptor
    Anthropic --> |"API Response"| AnthropicAdaptor
    Google --> |"API Response"| GeminiAdaptor
    Chinese --> |"API Response"| ChineseModelsAdaptor
    Others --> |"API Response"| OtherAdaptors
    
    Adaptors --> |"Standardized Response"| RelayHelper
    RelayHelper --> |"Return Response"| Relay
    Relay --> |"Return Response"| Middleware
    Middleware --> |"API Response"| Client
```

Sources: [relay/adaptor/openai/adaptor.go:1-140]()

## Request and Response Flow

The adaptor system handles both the transformation of incoming requests to provider-specific formats and the conversion of provider responses back to the standard format:

```mermaid
sequenceDiagram
    participant Client
    participant Relay as Relay Controller
    participant Adaptor as Provider Adaptor
    participant Provider as AI Service Provider
    
    Client->>Relay: OpenAI-compatible API request
    
    Relay->>Relay: Determine target provider channel
    
    Relay->>Adaptor: Forward request for conversion
    
    Adaptor->>Adaptor: Convert URL path
    Adaptor->>Adaptor: Setup request headers
    Adaptor->>Adaptor: Transform request body
    
    Adaptor->>Provider: Send provider-specific request
    
    Provider->>Adaptor: Provider-specific response
    
    Adaptor->>Adaptor: Convert response format
    Adaptor->>Adaptor: Calculate token usage
    
    Adaptor->>Relay: Return standardized response
    
    Relay->>Client: OpenAI-compatible API response
```

Sources: [relay/adaptor/openai/adaptor.go:25-139]()

## Supported Providers

One API supports a wide range of AI service providers, classified into several categories:

1. **OpenAI and Direct Compatible**: Providers that use the OpenAI API format with minimal or no modifications
2. **OpenAI Compatible with Adaptations**: Providers that follow OpenAI API patterns but require some transformation
3. **Non-OpenAI Interface**: Providers with entirely different API structures requiring full transformation
4. **Proxy Services**: Services that already proxy OpenAI and similar APIs
5. **Knowledge Base Systems**: Specialized knowledge retrieval systems

### Provider Categories

| Category | Description | Examples |
|----------|-------------|----------|
| OpenAI Compatible | Direct OpenAI API format or minimal changes | OpenAI, Azure OpenAI, Groq, Mistral AI |
| Chinese AI Models | Major Chinese AI providers | Baidu, Alibaba, Tencent, Xunfei, Zhipu |
| Google AI | Google's AI services | PaLM2, Gemini |
| Anthropic | Anthropic's Claude models | Claude, Claude Instant |
| Other Commercial | Other commercial AI services | Cohere, DeepL, Moonshot |
| Self-hosted | Local AI deployment options | Ollama |
| Proxy Services | Services that proxy other AI providers | API2D, OpenRouter |

Sources: [web/default/src/constants/channel.constants.js:1-108](), [relay/channeltype/define.go:3-57]()

## Channel Type System

The One API channel type system uses numeric identifiers to manage the various provider integrations:

```mermaid
graph TD
    subgraph "Channel Type System"
        ChannelType["Channel Type ID (int)"]
        ChannelName["Channel Name (string)"]
        BaseURL["Base URL (string)"]
        
        ChannelType --> |"Determines"| ChannelName
        ChannelType --> |"Determines"| BaseURL
        ChannelType --> |"Creates"| Adaptor["Appropriate Adaptor"]
    end
    
    subgraph "Adaptor Implementation"
        Adaptor --> |"Implements"| GetRequestURL["GetRequestURL()"]
        Adaptor --> |"Implements"| SetupRequestHeader["SetupRequestHeader()"]
        Adaptor --> |"Implements"| ConvertRequest["ConvertRequest()"]
        Adaptor --> |"Implements"| DoRequest["DoRequest()"]
        Adaptor --> |"Implements"| DoResponse["DoResponse()"]
    end
    
    subgraph "Model Management"
        ModelRegistry["Model Registry"]
        ModelList["Provider Model List"]
        ModelMapping["Model Name Mapping"]
        
        ChannelType --> |"Associated with"| ModelList
        ModelList --> |"Registered in"| ModelRegistry
        ModelMapping --> |"Maps to"| ModelList
    end
```

Sources: [relay/channeltype/define.go:3-57](), [relay/channeltype/url.go:3-63](), [relay/adaptor/openai/adaptor.go:25-139]()

## Key Provider Adaptors

One API includes adaptors for major AI service providers:

### OpenAI and Compatible Providers

The OpenAI adaptor is the reference implementation and handles requests for OpenAI and compatible services. Many other provider adaptors extend or modify this base functionality.

Key compatible providers include:
- Azure OpenAI
- Mistral AI
- Groq
- Together.ai
- Cohere

Sources: [relay/adaptor/openai/compatible.go:26-44]()

### Anthropic Claude Adaptor

Handles communication with Anthropic's Claude models, transforming the OpenAI format to Anthropic's message format.

### Google AI Adaptors

Support for Google's AI models is implemented through dedicated adaptors:
- PaLM2 adaptor
- Gemini adaptor
- Gemini OpenAI-compatible format adaptor

### Chinese AI Model Adaptors

One API provides specialized adaptors for Chinese language models:
- Baidu (文心千帆)
- Alibaba (通义千问)
- Xunfei (星火认知)
- Zhipu (ChatGLM)
- Tencent (混元)
- Baichuan
- Minimax

Sources: [web/default/src/constants/channel.constants.js:31-71]()

## Adaptor Implementation Details

### Request URL Construction

Adaptors determine the appropriate API endpoint URL based on the channel type and model requested:

```python
# Simplified pseudocode for URL construction
def get_request_url(meta):
    if channel_type == AZURE:
        # Azure uses deployment-based URLs
        return f"{base_url}/openai/deployments/{model_name}/{task}?api-version={api_version}"
    elif channel_type == MINIMAX or channel_type == DOUBAO or other_special_cases:
        # Call specialized URL constructor
        return specialized_get_request_url(meta)
    else:
        # Standard OpenAI-compatible URL
        return f"{base_url}{request_path}"
```

Sources: [relay/adaptor/openai/adaptor.go:33-67]()

### Header Setup

Different providers require different authentication methods and headers:

```python
# Simplified pseudocode for header setup
def setup_request_header(request, meta):
    # Common headers for all providers
    request.header["Content-Type"] = "application/json"
    
    if channel_type == AZURE:
        # Azure uses api-key header
        request.header["api-key"] = meta.api_key
    else:
        # Most providers use Bearer token
        request.header["Authorization"] = f"Bearer {meta.api_key}"
    
    # Special case for OpenRouter
    if channel_type == OPENROUTER:
        request.header["HTTP-Referer"] = "https://github.com/songquanpeng/one-api"
        request.header["X-Title"] = "One API"
```

Sources: [relay/adaptor/openai/adaptor.go:70-82]()

### Request Body Conversion

Adaptors transform the standard OpenAI request format into the format expected by each provider:

```python
# Simplified pseudocode for request conversion
def convert_request(request, relay_mode):
    if request is None:
        return error("request is nil")
    
    # For streaming requests, ensure usage is included
    if request.stream:
        if request.stream_options is None:
            request.stream_options = new StreamOptions()
        request.stream_options.include_usage = True
    
    # For specialized providers, transform the request object
    if channel_type requires transformation:
        return transform_to_provider_format(request)
    
    # For OpenAI-compatible providers, return as is
    return request
```

Sources: [relay/adaptor/openai/adaptor.go:84-103]()

## Response Handling

Response handling is a critical function of adaptors, including:

1. Processing streaming responses
2. Calculating token usage
3. Error handling and retries
4. Converting provider-specific response formats to OpenAI format

```python
# Simplified pseudocode for response handling
def do_response(response, meta):
    if meta.is_stream:
        # Handle streaming response
        error, response_text, usage = stream_handler(response, mode)
        
        # Calculate usage if not provided by the API
        if usage is None or usage.total_tokens == 0:
            usage = calculate_usage(response_text, model_name, prompt_tokens)
            
        # Fill in missing fields
        if usage.total_tokens != 0 and usage.prompt_tokens == 0:
            usage.prompt_tokens = meta.prompt_tokens
            usage.completion_tokens = usage.total_tokens - meta.prompt_tokens
    else:
        # Handle non-streaming response
        if mode == IMAGE_GENERATIONS:
            error, _ = image_handler(response)
        else:
            error, usage = text_handler(response, prompt_tokens, model_name)
            
    return usage, error
```

Sources: [relay/adaptor/openai/adaptor.go:105-129]()

## Model List Management

Each adaptor provides a list of supported models for its provider:

```python
# Simplified pseudocode for model list retrieval
def get_model_list():
    channel_name, model_list = get_compatible_channel_meta(channel_type)
    return model_list

def get_channel_name():
    channel_name, _ = get_compatible_channel_meta(channel_type)
    return channel_name
```

The OpenRouter adaptor, for example, provides access to a wide range of models from different providers through a unified interface:

Sources: [relay/adaptor/openrouter/constants.go:3-235](), [relay/adaptor/openai/adaptor.go:131-139]()

## Adaptor Interface

All adaptors implement a common interface that defines the required methods for processing requests and responses:

```go
// Adaptor interface (simplified)
type Adaptor interface {
    Init(meta *meta.Meta)
    GetRequestURL(meta *meta.Meta) (string, error)
    SetupRequestHeader(c *gin.Context, req *http.Request, meta *meta.Meta) error
    ConvertRequest(c *gin.Context, relayMode int, request *model.GeneralOpenAIRequest) (any, error)
    ConvertImageRequest(request *model.ImageRequest) (any, error)
    DoRequest(c *gin.Context, meta *meta.Meta, requestBody io.Reader) (*http.Response, error)
    DoResponse(c *gin.Context, resp *http.Response, meta *meta.Meta) (usage *model.Usage, err *model.ErrorWithStatusCode)
    GetModelList() []string
    GetChannelName() string
}
```

Sources: [relay/adaptor/openai/adaptor.go:25-139]()

## Channel Registration

The system maintains a mapping of channel types to base URLs and other metadata:

| Channel ID | Provider | Base URL |
|------------|----------|----------|
| 1 | OpenAI | https://api.openai.com |
| 3 | Azure OpenAI | (Configured per channel) |
| 14 | Anthropic | https://api.anthropic.com |
| 15 | Baidu | https://aip.baidubce.com |
| 16 | Zhipu | https://open.bigmodel.cn |
| 17 | Alibaba | https://dashscope.aliyuncs.com |
| 24 | Google Gemini | https://generativelanguage.googleapis.com |
| 28 | Mistral AI | https://api.mistral.ai |
| 29 | Groq | https://api.groq.com/openai |
| 30 | Ollama | http://localhost:11434 |

Sources: [relay/channeltype/url.go:3-63](), [relay/channeltype/define.go:3-57]()

## Conclusion

The API Provider Adaptors system is a core component of One API, enabling the platform to support a diverse range of AI services through a unified interface. By implementing channel-specific adaptors, One API can translate between the standardized OpenAI-compatible API format and the various provider-specific formats, providing users with seamless access to multiple AI services.

For more information about setting up specific providers, see [OpenAI and Compatible Adaptors](#5.1) and [Other Provider Adaptors](#5.2).

---

