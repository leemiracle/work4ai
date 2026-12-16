<!-- source: DeepWiki mcp.deepwiki.com · repo sashabaranov/go-openai · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api_internal_test.go](api_internal_test.go)
- [client.go](client.go)
- [config.go](config.go)
- [config_test.go](config_test.go)
- [example_test.go](example_test.go)

</details>



## Purpose and Scope

The go-openai library is an unofficial Go client providing programmatic access to multiple AI provider APIs. The library supports:

- **OpenAI API**: GPT-3, GPT-3.5-Turbo, GPT-4, ChatGPT 4o, O1, O3, DALL-E 2/3, GPT-Image-1, Whisper
- **Azure OpenAI Service**: Full compatibility with Azure-hosted OpenAI models
- **Anthropic API**: Claude model integration

The library requires Go 1.18+ and provides type-safe request/response handling, streaming support, multi-provider configuration, and comprehensive error handling across all supported endpoints.

**Architecture Documentation Structure:**

- [Client Configuration (Section 2)](#2): Multi-provider setup, authentication strategies, HTTP client customization
- [Core Text Generation APIs (Section 3)](#3): Chat completions, legacy completions, streaming, model-specific constraints
- [Additional APIs (Section 4)](#4): Embeddings, image generation, content moderation
- [Advanced Features (Section 5)](#5): Function calling, structured outputs, Assistants API
- [Error Handling (Section 6)](#6): Error types, validation patterns, HTTP status handling
- [Testing and Development (Section 7)](#7): Test infrastructure, CI/CD pipeline

Sources: [README.md:1-18](), [README.md:6-11]()

## Core Architecture

The library implements a unified client architecture centered on the `Client` struct defined in [client.go:17-22](). The `Client` embeds a `ClientConfig` and provides method-based access to all API endpoints through a consistent request/response pattern.

### Client Core Components

The core client architecture consists of three primary layers:

**Core Client Diagram**

```mermaid
graph TB
    subgraph "Client Construction Functions"
        NewClient["NewClient(authToken)<br/>[client.go:49-52]"]
        NewClientWithConfig["NewClientWithConfig(config)<br/>[client.go:55-63]"]
        DefaultConfig["DefaultConfig(authToken)<br/>[config.go:52-64]"]
        DefaultAzureConfig["DefaultAzureConfig(apiKey, baseURL)<br/>[config.go:66-85]"]
        DefaultAnthropicConfig["DefaultAnthropicConfig(apiKey, baseURL)<br/>[config.go:87-102]"]
    end
    
    subgraph "Client Struct"
        Client["Client<br/>{config, requestBuilder, formBuilder}"]
        ClientConfig["ClientConfig<br/>{authToken, BaseURL, APIType, HTTPClient}"]
        RequestBuilder["utils.RequestBuilder"]
    end
    
    subgraph "Primary API Methods"
        CreateChatCompletion["CreateChatCompletion(ctx, req)"]
        CreateChatCompletionStream["CreateChatCompletionStream(ctx, req)"]
        CreateCompletion["CreateCompletion(ctx, req)"]
        CreateCompletionStream["CreateCompletionStream(ctx, req)"]
        CreateEmbeddings["CreateEmbeddings(ctx, req)"]
        CreateImage["CreateImage(ctx, req)"]
    end
    
    NewClient --> DefaultConfig
    DefaultConfig --> ClientConfig
    DefaultAzureConfig --> ClientConfig
    DefaultAnthropicConfig --> ClientConfig
    ClientConfig --> Client
    NewClientWithConfig --> Client
    RequestBuilder --> Client
    
    Client --> CreateChatCompletion
    Client --> CreateChatCompletionStream
    Client --> CreateCompletion
    Client --> CreateCompletionStream
    Client --> CreateEmbeddings
    Client --> CreateImage
```

The `Client` struct contains:
- `config ClientConfig`: Provider configuration (base URL, API type, authentication)
- `requestBuilder utils.RequestBuilder`: HTTP request construction utility
- `createFormBuilder func(io.Writer) utils.FormBuilder`: Multipart form builder for file uploads

Sources: [client.go:16-22](), [client.go:48-63](), [config.go:37-50](), [config.go:52-64](), [config.go:66-85](), [config.go:87-102]()

### HTTP Request Flow

All API methods follow a consistent internal flow pattern:

**HTTP Request Construction Diagram**

```mermaid
sequenceDiagram
    participant API as "API Method<br/>(CreateChatCompletion)"
    participant Client as "Client"
    participant Builder as "requestBuilder"
    participant Config as "ClientConfig"
    participant HTTP as "HTTPClient.Do()"
    
    API->>Client: "newRequest(ctx, method, url, options)"
    Client->>Builder: "Build(ctx, method, url, body, headers)"
    Client->>Config: "fullURL(suffix, withModel())"
    Client->>Client: "setCommonHeaders(req)"
    Note over Client: "Sets auth headers based on APIType"
    Client->>HTTP: "sendRequest(req, response)"
    HTTP-->>Client: "http.Response"
    Client->>Client: "handleErrorResp() or decodeResponse()"
    Client-->>API: "Return typed response or error"
```

The `Client` implements three core HTTP methods:
- `newRequest(ctx, method, url, ...requestOption)`: Constructs HTTP requests with provider-specific headers [client.go:113-128]()
- `sendRequest(req, Response)`: Executes requests and decodes JSON responses [client.go:130-156]()
- `sendRequestStream[T](client, req)`: Handles streaming responses with SSE parsing [client.go:174-195]()

Sources: [client.go:113-128](), [client.go:130-156](), [client.go:174-195](), [client.go:197-217]()

### Request/Response Type System

All API endpoints follow a consistent strongly-typed request/response pattern: `Create<Service>(context.Context, <Service>Request) (<Service>Response, error)`.

**Request/Response Types by API Category**

| API Category | Request Type | Response Type | Streaming Response |
|--------------|--------------|---------------|-------------------|
| Chat Completions | `ChatCompletionRequest` | `ChatCompletionResponse` | `ChatCompletionStreamResponse` |
| Legacy Completions | `CompletionRequest` | `CompletionResponse` | `CompletionResponse` |
| Image Generation | `ImageRequest` | `ImageResponse` | N/A |
| Audio (Whisper) | `AudioRequest` | `AudioResponse` | N/A |
| Embeddings | `EmbeddingRequest` | `EmbeddingResponse` | N/A |
| Content Moderation | `ModerationRequest` | `ModerationResponse` | N/A |
| Assistants | `AssistantRequest` | `Assistant` | N/A |

All response types implement the `Response` interface [client.go:24-26](), which provides `SetHeader(http.Header)` for accessing HTTP response metadata including rate limit headers via `GetRateLimitHeaders()` [client.go:38-40]().

Sources: [client.go:24-26](), [client.go:38-40](), [README.md:36-46]()

## API Surface and Method Organization

The `Client` struct provides access to all OpenAI services through dedicated methods organized by functional category. Each method accepts a context and typed request, returning a typed response or error.

### Primary API Endpoints

**API Methods by Category**

| API Category | Client Methods | Request/Response Types | Supported Models |
|--------------|----------------|----------------------|------------------|
| **Chat Completions** | `CreateChatCompletion(ctx, ChatCompletionRequest)`<br/>`CreateChatCompletionStream(ctx, ChatCompletionRequest)` | `ChatCompletionRequest`<br/>`ChatCompletionResponse`<br/>`ChatCompletionStreamResponse` | GPT-4o, GPT-4, GPT-3.5-Turbo, O1, O3 |
| **Legacy Completions** | `CreateCompletion(ctx, CompletionRequest)`<br/>`CreateCompletionStream(ctx, CompletionRequest)` | `CompletionRequest`<br/>`CompletionResponse` | GPT-3-Davinci, GPT-3-Babbage-002 |
| **Image Generation** | `CreateImage(ctx, ImageRequest)`<br/>`CreateImageEdit(ctx, ImageEditRequest)`<br/>`CreateImageVariation(ctx, ImageVariationRequest)` | `ImageRequest`<br/>`ImageResponse` | DALL-E 2, DALL-E 3, GPT-Image-1 |
| **Audio Processing** | `CreateTranscription(ctx, AudioRequest)`<br/>`CreateTranslation(ctx, AudioRequest)`<br/>`CreateSpeech(ctx, CreateSpeechRequest)` | `AudioRequest`<br/>`AudioResponse` | Whisper-1, TTS models |
| **Embeddings** | `CreateEmbeddings(ctx, EmbeddingRequest)` | `EmbeddingRequest`<br/>`EmbeddingResponse` | text-embedding-ada-002, text-embedding-3-small/large |
| **Moderation** | `Moderations(ctx, ModerationRequest)` | `ModerationRequest`<br/>`ModerationResponse` | text-moderation-latest, text-moderation-stable |
| **Assistants** | `CreateAssistant(ctx, AssistantRequest)`<br/>`CreateThread(ctx, ThreadRequest)`<br/>`CreateRun(ctx, RunRequest)` | Various Assistant types | GPT-4, GPT-3.5-Turbo |

### Chat Completions vs Legacy Completions

**API Comparison Diagram**

```mermaid
graph TB
    subgraph "Modern Chat API [Recommended]"
        ChatReq["ChatCompletionRequest<br/>{Model, Messages[], Tools}"]
        ChatMsg["ChatCompletionMessage<br/>{Role, Content, ToolCalls}"]
        ChatRoles["Roles: system | user | assistant | tool"]
        ChatModels["Models:<br/>gpt-4o, gpt-4, gpt-3.5-turbo<br/>o1-preview, o1-mini"]
        ChatResp["ChatCompletionResponse<br/>{Choices[], Usage}"]
        
        ChatReq --> ChatMsg
        ChatMsg --> ChatRoles
        ChatReq --> ChatModels
        ChatReq --> ChatResp
    end
    
    subgraph "Legacy Completion API [Deprecated]"
        CompReq["CompletionRequest<br/>{Model, Prompt, MaxTokens}"]
        CompPrompt["Prompt: string or []string"]
        CompModels["Models:<br/>gpt-3.5-turbo-instruct<br/>babbage-002, davinci-002"]
        CompResp["CompletionResponse<br/>{Choices[], Usage}"]
        
        CompReq --> CompPrompt
        CompReq --> CompModels
        CompReq --> CompResp
    end
    
    Note1["Chat API supports:<br/>- Multi-turn conversations<br/>- Function/tool calling<br/>- Vision (multipart content)<br/>- Structured outputs"]
    Note2["Legacy API:<br/>- Single prompt-completion<br/>- No conversation history<br/>- Limited to older models"]
    
    ChatReq -.-> Note1
    CompReq -.-> Note2
```

The chat completions API is the recommended interface for all text generation tasks, providing richer conversational capabilities, tool integration, and access to the latest models. The legacy completions API remains available for backward compatibility with older code and specific older models.

Sources: [README.md:23-56](), [README.md:73-124](), [README.md:128-155](), [example_test.go:17-37](), [example_test.go:80-95]()

## Multi-Provider Configuration System

The library abstracts provider-specific differences through the `ClientConfig` struct and `APIType` enumeration. Each provider requires different authentication mechanisms, base URLs, and API versioning strategies.

### Configuration Factory Functions

The library provides three factory functions for common provider setups:

**Provider Configuration Diagram**

```mermaid
graph TB
    subgraph "Factory Functions"
        DefaultConfig["DefaultConfig(authToken)<br/>[config.go:52-64]"]
        DefaultAzureConfig["DefaultAzureConfig(apiKey, baseURL)<br/>[config.go:66-85]"]
        DefaultAnthropicConfig["DefaultAnthropicConfig(apiKey, baseURL)<br/>[config.go:87-102]"]
    end
    
    subgraph "ClientConfig Struct [config.go:37-50]"
        authToken["authToken: string"]
        BaseURL["BaseURL: string"]
        APIType["APIType: APIType enum"]
        APIVersion["APIVersion: string"]
        OrgID["OrgID: string"]
        HTTPClient["HTTPClient: HTTPDoer"]
        AzureMapper["AzureModelMapperFunc: func(string) string"]
        EmptyMessagesLimit["EmptyMessagesLimit: uint"]
    end
    
    subgraph "APIType Constants [config.go:19-27]"
        OpenAI["APITypeOpenAI"]
        Azure["APITypeAzure"]
        AzureAD["APITypeAzureAD"]
        CloudflareAzure["APITypeCloudflareAzure"]
        Anthropic["APITypeAnthropic"]
    end
    
    subgraph "Default Values"
        OpenAIURL["https://api.openai.com/v1<br/>[config.go:10]"]
        AzureAPIVersion["2023-05-15<br/>[config.go:72]"]
        AnthropicVersion["2023-06-01<br/>[config.go:16]"]
        DefaultLimit["300 empty messages<br/>[config.go:11]"]
    end
    
    DefaultConfig --> authToken
    DefaultConfig --> BaseURL
    DefaultConfig --> APIType
    DefaultConfig --> OpenAI
    DefaultConfig --> OpenAIURL
    
    DefaultAzureConfig --> Azure
    DefaultAzureConfig --> AzureAPIVersion
    DefaultAzureConfig --> AzureMapper
    
    DefaultAnthropicConfig --> Anthropic
    DefaultAnthropicConfig --> AnthropicVersion
    
    authToken --> ClientConfig
    BaseURL --> ClientConfig
    APIType --> ClientConfig
    APIVersion --> ClientConfig
    HTTPClient --> ClientConfig
    EmptyMessagesLimit --> ClientConfig
```

### Provider-Specific Authentication

The `setCommonHeaders()` method [client.go:197-217]() applies provider-specific authentication based on `APIType`:

| APIType | Authentication Header | Header Value | Provider |
|---------|----------------------|--------------|----------|
| `APITypeOpenAI` | `Authorization` | `Bearer <authToken>` | OpenAI API |
| `APITypeAzure` | `api-key` | `<authToken>` | Azure OpenAI |
| `APITypeAzureAD` | `Authorization` | `Bearer <authToken>` | Azure AD authentication |
| `APITypeCloudflareAzure` | `api-key` | `<authToken>` | Cloudflare AI Gateway |
| `APITypeAnthropic` | `anthropic-version` | `<APIVersion>` | Anthropic Claude API |

### Azure Model Name Mapping

Azure OpenAI requires deployment names that may differ from model names. The `AzureModelMapperFunc` [config.go:46]() enables custom mapping:

```
Default Azure mapper [config.go:73-79]:
- "gpt-3.5-turbo" → "gpt-35-turbo" (strips dots/colons from 3.5 models)
- "gpt-4" → "gpt-4" (no transformation for other models)
```

The `GetAzureDeploymentByModel()` method [config.go:108-114]() applies this transformation when constructing Azure URLs.

Sources: [config.go:9-27](), [config.go:37-50](), [config.go:52-64](), [config.go:66-85](), [config.go:87-102](), [config.go:108-114](), [client.go:197-217](), [api_internal_test.go:39-108](), [config_test.go:9-66]()

## Request Lifecycle and URL Construction

The library implements a multi-stage request lifecycle with provider-specific URL construction and header management.

### URL Construction for Different Providers

The `fullURL()` method [client.go:270-285]() constructs provider-specific URLs based on `APIType`:

**URL Construction Logic**

```mermaid
flowchart TD
    Start["fullURL(suffix, options)"]
    GetBase["baseURL = config.BaseURL<br/>(trim trailing slash)"]
    CheckProvider{APIType?}
    
    AzurePath["baseURLWithAzureDeployment()<br/>[client.go:297-307]"]
    AzureFormat["Format: baseURL/openai/<br/>deployments/{model}/{suffix}"]
    
    OpenAIPath["Use baseURL directly"]
    OpenAIFormat["Format: baseURL{suffix}"]
    
    AddVersion{APIVersion != empty?}
    AppendVersion["suffixWithAPIVersion()<br/>Append ?api-version={version}"]
    
    Result["Return full URL string"]
    
    Start --> GetBase
    GetBase --> CheckProvider
    CheckProvider -->|Azure/AzureAD| AzurePath
    CheckProvider -->|OpenAI/Anthropic| OpenAIPath
    
    AzurePath --> AzureFormat
    AzureFormat --> AddVersion
    OpenAIPath --> OpenAIFormat
    OpenAIFormat --> AddVersion
    
    AddVersion -->|Yes| AppendVersion
    AddVersion -->|No| Result
    AppendVersion --> Result
```

**Azure Deployment URL Examples:**

For endpoints in `azureDeploymentsEndpoints` [client.go:259-267]() (`/completions`, `/chat/completions`, `/embeddings`), Azure requires deployment-based paths:

```
OpenAI URL:
  https://api.openai.com/v1/chat/completions

Azure URL:
  https://{resource}.openai.azure.com/openai/deployments/{deployment-name}/chat/completions?api-version=2023-05-15
```

The deployment name is derived via `GetAzureDeploymentByModel()` using the `AzureModelMapperFunc`.

### Standard Request/Response Flow

**Complete Request Lifecycle Diagram**

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant APIMethod as "Client.CreateChatCompletion()"
    participant Client as "Client.newRequest()"
    participant Builder as "requestBuilder.Build()"
    participant URL as "Client.fullURL()"
    participant Headers as "Client.setCommonHeaders()"
    participant Send as "Client.sendRequest()"
    participant HTTP as "config.HTTPClient.Do()"
    participant Decode as "decodeResponse()"
    participant Error as "handleErrorResp()"
    
    App->>APIMethod: "ChatCompletionRequest"
    APIMethod->>Client: "newRequest(ctx, POST, url, withBody(req))"
    Client->>Builder: "Build HTTP request"
    Client->>URL: "fullURL(/chat/completions, withModel(req.Model))"
    URL-->>Client: "Provider-specific URL"
    Client->>Headers: "setCommonHeaders(request)"
    Note over Headers: "Add auth based on APIType:<br/>Bearer token, api-key, or anthropic-version"
    Client-->>APIMethod: "*http.Request"
    
    APIMethod->>Send: "sendRequest(req, &response)"
    Send->>HTTP: "Do(request)"
    HTTP-->>Send: "*http.Response"
    
    alt Status 200-399
        Send->>Decode: "decodeResponse(body, &response)"
        Decode-->>Send: "Populate ChatCompletionResponse"
        Send-->>APIMethod: "response, nil"
    else Status 400-599
        Send->>Error: "handleErrorResp(response)"
        Error-->>Send: "APIError{HTTPStatusCode, Message}"
        Send-->>APIMethod: "nil, error"
    end
    
    APIMethod-->>App: "ChatCompletionResponse, error"
```

### Streaming Request Flow

Streaming APIs use `sendRequestStream[T]()` [client.go:174-195]() which returns a `streamReader[T]` that wraps a `bufio.Reader` for parsing Server-Sent Events:

**Streaming Lifecycle**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant StreamAPI as "CreateChatCompletionStream()"
    participant Send as "sendRequestStream[T]()"
    participant HTTP as "HTTPClient.Do()"
    participant Reader as "streamReader[T]"
    
    App->>StreamAPI: "ChatCompletionRequest{Stream: true}"
    StreamAPI->>Send: "Create streaming request"
    Note over Send: "Set headers:<br/>Accept: text/event-stream<br/>Cache-Control: no-cache<br/>Connection: keep-alive"
    Send->>HTTP: "Do(request)"
    HTTP-->>Send: "*http.Response (streaming body)"
    Send->>Reader: "Create streamReader<br/>{reader: bufio.Reader(body)}"
    Send-->>StreamAPI: "streamReader[ChatCompletionStreamResponse]"
    StreamAPI-->>App: "*ChatCompletionStream"
    
    loop Until EOF or error
        App->>Reader: "stream.Recv()"
        Reader->>Reader: "Read SSE event<br/>Parse data: line"
        Reader->>Reader: "json.Unmarshal(data)"
        Reader-->>App: "ChatCompletionStreamResponse, nil"
    end
    
    App->>Reader: "stream.Close()"
    Reader->>Reader: "response.Body.Close()"
```

The `streamReader` type implements SSE parsing with:
- `emptyMessagesLimit` tracking (default 300) to detect stalled connections [config.go:11]()
- JSON unmarshaling of each `data:` event
- Detection of `[DONE]` marker signaling stream end
- Error accumulation for partial JSON errors

Sources: [client.go:113-128](), [client.go:130-156](), [client.go:174-195](), [client.go:197-217](), [client.go:219-221](), [client.go:259-307](), [README.md:73-124](), [example_test.go:39-78]()

## Error Handling

The library provides structured error handling through the `APIError` type, which captures HTTP status codes and OpenAI-specific error details for proper error handling and retry logic.

```mermaid
graph LR
    subgraph "Error Types"
        APIError["APIError"]
        RequestError["RequestError"]
        HTTPStatusCode["HTTPStatusCode"]
        ErrorMessage["Error Message"]
    end
    
    subgraph "Error Categories"
        Auth401["401 - Authentication"]
        RateLimit429["429 - Rate Limiting"]
        Server500["500 - Server Error"]
        BadRequest400["400 - Bad Request"]
    end
    
    APIError --> HTTPStatusCode
    APIError --> ErrorMessage
    HTTPStatusCode --> Auth401
    HTTPStatusCode --> RateLimit429
    HTTPStatusCode --> Server500
    HTTPStatusCode --> BadRequest400
```

Sources: [README.md:711-731](), [example_test.go:332-347]()

The go-openai library provides a comprehensive, production-ready client for OpenAI services with support for multiple providers, streaming responses, structured error handling, and extensive API coverage. The unified client architecture simplifies integration while maintaining flexibility for different deployment scenarios and provider configurations.

---

