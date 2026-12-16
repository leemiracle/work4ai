# Page: Overview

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

# Page: Getting Started

# Getting Started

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

This page guides you through installing the go-openai library, initializing your first client, and making your first API call to OpenAI. This covers the minimal steps required to get up and running with the library.

For detailed client configuration options, multi-provider setup (Azure, Anthropic), and custom HTTP clients, see [Client Configuration](#2.1). For comprehensive documentation of specific API endpoints (chat completions, embeddings, images, etc.), see the [Core Text Generation APIs](#3) and [Additional APIs](#4) sections.

## Prerequisites

The go-openai library requires **Go version 1.18 or greater**. This is due to the use of generics in the streaming implementation.

**Sources:** [README.md:18]()

---

## Installation

Install the library using the standard Go module system:

```bash
go get github.com/sashabaranov/go-openai
```

This will download the library and add it to your project's dependencies.

**Sources:** [README.md:13-17]()

---

## Obtaining an OpenAI API Key

Before using the library, you need an API key from OpenAI:

| Step | Action |
|------|--------|
| 1 | Visit [https://platform.openai.com/account/api-keys](https://platform.openai.com/account/api-keys) |
| 2 | Sign up for an account or log in if you already have one |
| 3 | Navigate to your API key management page |
| 4 | Click "Create new secret key" |
| 5 | Enter a name for your key and click "Create secret key" |
| 6 | Copy the displayed API key |

⚠️ **Security Warning:** Your API key is sensitive information. Never commit it to version control, share it publicly, or expose it in client-side code. Store it securely using environment variables or a secrets management system.

**Sources:** [README.md:59-68]()

---

## Basic Client Initialization

### Using NewClient

The simplest way to create a client is with the `NewClient` function, which accepts your API key as a string:

```go
import (
    "github.com/sashabaranov/go-openai"
)

client := openai.NewClient("your-api-key-here")
```

This function creates a client with default configuration for the OpenAI API. Internally, it calls `DefaultConfig` and `NewClientWithConfig`:

**Client Creation Flow:**

```mermaid
graph LR
    APIKey["API Key String"]
    NewClient["NewClient(authToken)"]
    DefaultConfig["DefaultConfig(authToken)"]
    ConfigStruct["ClientConfig struct"]
    NewClientWithConfig["NewClientWithConfig(config)"]
    ClientStruct["Client struct"]
    
    APIKey --> NewClient
    NewClient --> DefaultConfig
    DefaultConfig --> ConfigStruct
    ConfigStruct --> NewClientWithConfig
    NewClientWithConfig --> ClientStruct
    
    ConfigStruct -.-> Properties["BaseURL: https://api.openai.com/v1<br/>APIType: APITypeOpenAI<br/>HTTPClient: default http.Client<br/>EmptyMessagesLimit: 300"]
```

**Sources:** [client.go:48-52](), [config.go:52-64]()

### Client Struct Components

The `Client` struct contains the core infrastructure for making API requests:

```mermaid
graph TB
    Client["Client struct"]
    Config["config: ClientConfig"]
    RequestBuilder["requestBuilder: utils.RequestBuilder"]
    FormBuilder["createFormBuilder: func"]
    
    Client --> Config
    Client --> RequestBuilder
    Client --> FormBuilder
    
    Config -.-> ConfigFields["authToken<br/>BaseURL<br/>APIType<br/>HTTPClient<br/>OrgID<br/>..."]
    
    RequestBuilder -.-> BuildReq["Builds HTTP requests"]
    FormBuilder -.-> MultipartForm["Creates multipart forms<br/>for file uploads"]
```

**Sources:** [client.go:16-23](), [client.go:55-63]()

---

## Your First API Call

### Basic Chat Completion Example

The most common use case is creating a chat completion with GPT-3.5 or GPT-4. Here's a complete example:

```go
package main

import (
    "context"
    "fmt"
    openai "github.com/sashabaranov/go-openai"
)

func main() {
    client := openai.NewClient("your-api-key")
    
    resp, err := client.CreateChatCompletion(
        context.Background(),
        openai.ChatCompletionRequest{
            Model: openai.GPT3Dot5Turbo,
            Messages: []openai.ChatCompletionMessage{
                {
                    Role:    openai.ChatMessageRoleUser,
                    Content: "Hello!",
                },
            },
        },
    )
    
    if err != nil {
        fmt.Printf("ChatCompletion error: %v\n", err)
        return
    }
    
    fmt.Println(resp.Choices[0].Message.Content)
}
```

**Sources:** [README.md:23-56](), [example_test.go:17-37]()

### Request/Response Lifecycle

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Client as "openai.Client"
    participant NewReq as "client.newRequest()"
    participant SendReq as "client.sendRequest()"
    participant HTTP as "HTTPClient.Do()"
    participant API as "OpenAI API"
    
    App->>Client: CreateChatCompletion(ctx, request)
    Client->>NewReq: Build HTTP request
    NewReq->>NewReq: Apply auth headers (setCommonHeaders)
    NewReq-->>Client: *http.Request
    
    Client->>SendReq: Execute request
    SendReq->>SendReq: Set Accept & Content-Type headers
    SendReq->>HTTP: Do(request)
    HTTP->>API: POST /v1/chat/completions
    API-->>HTTP: HTTP Response
    HTTP-->>SendReq: *http.Response
    
    SendReq->>SendReq: Check isFailureStatusCode()
    alt Status >= 400
        SendReq->>SendReq: handleErrorResp()
        SendReq-->>Client: error
        Client-->>App: error
    else Status 200-399
        SendReq->>SendReq: decodeResponse(body, v)
        SendReq-->>Client: ChatCompletionResponse
        Client-->>App: response, nil
    end
```

**Sources:** [client.go:130-156](), [client.go:197-217](), [client.go:219-221]()

### Understanding the Request Structure

The `ChatCompletionRequest` contains several key fields:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `Model` | `string` | Yes | The model identifier (e.g., `GPT3Dot5Turbo`, `GPT4`) |
| `Messages` | `[]ChatCompletionMessage` | Yes | Array of conversation messages |
| `MaxTokens` | `int` | No | Maximum tokens to generate in the response |
| `Temperature` | `float32` | No | Sampling temperature (0.0 to 2.0) |
| `Stream` | `bool` | No | Whether to stream the response |

Each `ChatCompletionMessage` has:
- `Role`: One of `ChatMessageRoleSystem`, `ChatMessageRoleUser`, `ChatMessageRoleAssistant`
- `Content`: The message text

**Sources:** [README.md:38-46]()

### Understanding the Response Structure

The `ChatCompletionResponse` contains:

| Field | Description |
|-------|-------------|
| `ID` | Unique identifier for the completion |
| `Choices` | Array of completion choices (usually length 1) |
| `Created` | Unix timestamp of creation |
| `Model` | The model used |
| `Usage` | Token usage statistics |

Access the assistant's response via: `resp.Choices[0].Message.Content`

**Sources:** [README.md:54]()

---

## Error Handling Basics

Always check for errors when making API calls. The library returns Go `error` values that can be inspected:

```go
resp, err := client.CreateChatCompletion(ctx, request)
if err != nil {
    fmt.Printf("ChatCompletion error: %v\n", err)
    return
}
```

For more sophisticated error handling, including parsing API error codes and HTTP status codes, see [Error Handling](#6).

**Error Flow in Client:**

```mermaid
graph TB
    Request["API Request"]
    SendReq["client.sendRequest()"]
    CheckStatus["isFailureStatusCode()"]
    HandleError["handleErrorResp()"]
    DecodeBody["Read response body"]
    UnmarshalError["Unmarshal ErrorResponse"]
    
    Request --> SendReq
    SendReq --> CheckStatus
    
    CheckStatus -->|"Status >= 400"| HandleError
    CheckStatus -->|"Status 200-399"| Success["Return decoded response"]
    
    HandleError --> DecodeBody
    DecodeBody --> UnmarshalError
    
    UnmarshalError -->|"Has Error field"| APIError["Return APIError"]
    UnmarshalError -->|"No Error field"| RequestError["Return RequestError"]
    
    APIError -.-> Fields["HTTPStatusCode<br/>HTTPStatus<br/>Code<br/>Message<br/>Type"]
    RequestError -.-> ReqFields["HTTPStatusCode<br/>HTTPStatus<br/>Body<br/>Err"]
```

**Sources:** [client.go:151-153](), [client.go:219-221](), [client.go:309-332]()

---

## Using Environment Variables for API Keys

Rather than hardcoding your API key, use environment variables:

```go
import "os"

client := openai.NewClient(os.Getenv("OPENAI_API_KEY"))
```

Set the environment variable before running your application:

```bash
export OPENAI_API_KEY="your-api-key-here"
go run main.go
```

**Sources:** [example_test.go:18]()

---

## Next Steps

Now that you have a working client and can make basic API calls, explore:

- **[Client Configuration](#2.1)** - Configure clients for Azure OpenAI, Anthropic, custom HTTP clients, proxies, and organization IDs
- **[Chat Completions API](#3.1)** - Comprehensive guide to chat completions, including multi-turn conversations, system prompts, and vision capabilities
- **[Streaming Responses](#3.3)** - Stream responses token-by-token for real-time output
- **[Additional APIs](#4)** - Embeddings, image generation, moderation, and more
- **[Function Calling](#5.1)** - Enable models to call external functions and return structured outputs

**Complete Getting Started Diagram:**

```mermaid
graph TB
    Start["Start"]
    Install["Install Library<br/>go get github.com/sashabaranov/go-openai"]
    GetKey["Obtain API Key<br/>from OpenAI Platform"]
    InitClient["Initialize Client<br/>openai.NewClient(apiKey)"]
    CreateRequest["Create Request<br/>ChatCompletionRequest"]
    CallAPI["Call API<br/>client.CreateChatCompletion()"]
    CheckError["Check Error"]
    ProcessResponse["Process Response<br/>resp.Choices[0].Message.Content"]
    
    Start --> Install
    Install --> GetKey
    GetKey --> InitClient
    InitClient --> CreateRequest
    CreateRequest --> CallAPI
    CallAPI --> CheckError
    
    CheckError -->|"err != nil"| HandleError["Handle Error"]
    CheckError -->|"err == nil"| ProcessResponse
    
    ProcessResponse --> NextSteps["Explore Advanced Features"]
    
    NextSteps -.-> Config["Client Configuration"]
    NextSteps -.-> ChatAPI["Chat Completions"]
    NextSteps -.-> StreamAPI["Streaming"]
    NextSteps -.-> OtherAPIs["Other APIs"]
```

**Sources:** [README.md:13-70](), [client.go:48-63](), [example_test.go:17-37]()

---

# Page: Client Configuration

# Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api_internal_test.go](api_internal_test.go)
- [client.go](client.go)
- [client_test.go](client_test.go)
- [config.go](config.go)
- [config_test.go](config_test.go)

</details>



This document covers the client configuration system for the go-openai library, including how to configure the `openai.Client` for different AI providers, authentication methods, and provider-specific settings. 

The configuration system enables the client to work with multiple AI providers including OpenAI, Azure OpenAI, Azure AD, Cloudflare Azure proxy, and Anthropic. For information about using the configured client to make API calls, see [Core Text Generation APIs](#3).

## Configuration Architecture

The client configuration system centers around the `ClientConfig` struct, which contains all settings needed to customize API behavior across different providers.

```mermaid
graph TB
    subgraph "Client Creation"
        NewClient["NewClient(authToken)"]
        NewClientWithConfig["NewClientWithConfig(config)"]
        NewOrgClient["NewOrgClient(authToken, org)"]
    end
    
    subgraph "Configuration Factories"
        DefaultConfig["DefaultConfig(authToken)"]
        DefaultAzureConfig["DefaultAzureConfig(apiKey, baseURL)"]
        DefaultAnthropicConfig["DefaultAnthropicConfig(apiKey, baseURL)"]
    end
    
    subgraph "Core Configuration"
        ClientConfig["ClientConfig struct"]
        APIType["APIType enum"]
        HTTPDoer["HTTPDoer interface"]
    end
    
    subgraph "Client Instance"
        Client["openai.Client"]
        ConfigField["config ClientConfig"]
    end
    
    NewClient --> DefaultConfig
    DefaultConfig --> ClientConfig
    DefaultAzureConfig --> ClientConfig
    DefaultAnthropicConfig --> ClientConfig
    
    NewClientWithConfig --> ClientConfig
    NewOrgClient --> DefaultConfig
    
    ClientConfig --> ConfigField
    ConfigField --> Client
    
    APIType --> ClientConfig
    HTTPDoer --> ClientConfig
```

**Sources:** [client.go:17-22](), [client.go:48-72](), [config.go:36-49](), [config.go:51-97]()

## ClientConfig Structure

The `ClientConfig` struct contains all configuration parameters needed to customize client behavior:

| Field | Type | Purpose |
|-------|------|---------|
| `authToken` | `string` | Authentication token (private field) |
| `BaseURL` | `string` | API endpoint base URL |
| `OrgID` | `string` | OpenAI organization ID |
| `APIType` | `APIType` | Provider type enum |
| `APIVersion` | `string` | API version (required for Azure/Anthropic) |
| `AssistantVersion` | `string` | Assistant API version |
| `AzureModelMapperFunc` | `func(string) string` | Maps models to Azure deployment names |
| `HTTPClient` | `HTTPDoer` | Custom HTTP client implementation |
| `EmptyMessagesLimit` | `uint` | Streaming empty message limit |

**Sources:** [config.go:36-49]()

## API Provider Types

The library supports multiple AI providers through the `APIType` enum:

```mermaid
graph TB
    subgraph "API Provider Types"
        OpenAI["APITypeOpenAI<br/>Standard OpenAI API"]
        Azure["APITypeAzure<br/>Azure OpenAI with API key"]
        AzureAD["APITypeAzureAD<br/>Azure OpenAI with AD token"]
        CloudflareAzure["APITypeCloudflareAzure<br/>Cloudflare Azure proxy"]
        Anthropic["APITypeAnthropic<br/>Anthropic Claude API"]
    end
    
    subgraph "Authentication Methods"
        BearerToken["Bearer Token<br/>Authorization: Bearer {token}"]
        AzureAPIKey["Azure API Key<br/>api-key: {key}"]
        AnthropicVersion["Anthropic Version<br/>anthropic-version: 2023-06-01"]
    end
    
    subgraph "URL Construction"
        StandardURL["https://api.openai.com/v1"]
        AzureURL["BaseURL/openai/deployments/{model}"]
        AnthropicURL["https://api.anthropic.com/v1"]
    end
    
    OpenAI --> BearerToken
    AzureAD --> BearerToken
    Azure --> AzureAPIKey
    CloudflareAzure --> AzureAPIKey
    Anthropic --> AnthropicVersion
    
    OpenAI --> StandardURL
    Azure --> AzureURL
    CloudflareAzure --> AzureURL
    Anthropic --> AnthropicURL
```

**Sources:** [config.go:18-26](), [client.go:183-203]()

## Configuration Factory Functions

### DefaultConfig

Creates a standard OpenAI API configuration:

```go
func DefaultConfig(authToken string) ClientConfig
```

Default settings:
- `BaseURL`: `"https://api.openai.com/v1"`
- `APIType`: `APITypeOpenAI`
- `AssistantVersion`: `"v2"`
- `HTTPClient`: `&http.Client{}`
- `EmptyMessagesLimit`: `300`

**Sources:** [config.go:51-63]()

### DefaultAzureConfig

Creates Azure OpenAI configuration with deployment mapping:

```go
func DefaultAzureConfig(apiKey, baseURL string) ClientConfig
```

Azure-specific features:
- `APIType`: `APITypeAzure`
- `APIVersion`: `"2023-05-15"`
- `AzureModelMapperFunc`: Removes dots and colons from model names

**Sources:** [config.go:65-80]()

### DefaultAnthropicConfig

Creates Anthropic API configuration:

```go
func DefaultAnthropicConfig(apiKey, baseURL string) ClientConfig
```

Anthropic-specific settings:
- `APIType`: `APITypeAnthropic`
- `APIVersion`: `"2023-06-01"`
- Default `baseURL`: `"https://api.anthropic.com/v1"` if empty

**Sources:** [config.go:82-97]()

## Authentication System

Authentication varies by provider type and is handled in the `setCommonHeaders` method:

```mermaid
flowchart TD
    SetHeaders["setCommonHeaders(req)"]
    CheckAPIType{"config.APIType"}
    
    SetHeaders --> CheckAPIType
    
    CheckAPIType -->|"APITypeAzure<br/>APITypeCloudflareAzure"| AzureAuth["Set 'api-key' header<br/>with authToken"]
    CheckAPIType -->|"APITypeAnthropic"| AnthropicAuth["Set 'anthropic-version'<br/>with APIVersion"]
    CheckAPIType -->|"APITypeOpenAI<br/>APITypeAzureAD<br/>default"| BearerAuth["Set 'Authorization' header<br/>Bearer {authToken}"]
    
    BearerAuth --> CheckOrgID{"config.OrgID != ''"}
    AzureAuth --> CheckOrgID
    AnthropicAuth --> CheckOrgID
    
    CheckOrgID -->|"true"| SetOrgHeader["Set 'OpenAI-Organization'<br/>header with OrgID"]
    CheckOrgID -->|"false"| End["Request ready"]
    SetOrgHeader --> End
```

**Sources:** [client.go:183-203]()

## URL Construction

URL construction adapts to different providers, with special handling for Azure deployments:

```mermaid
flowchart TD
    FullURL["fullURL(suffix, options)"]
    BaseURL["Get config.BaseURL<br/>Trim trailing slash"]
    
    FullURL --> BaseURL
    BaseURL --> CheckAzure{"APIType == Azure<br/>or AzureAD?"}
    
    CheckAzure -->|"true"| AzureURL["baseURLWithAzureDeployment<br/>(baseURL, suffix, model)"]
    CheckAzure -->|"false"| StandardURL["baseURL + suffix"]
    
    AzureURL --> CheckDeployment{"suffix in<br/>azureDeploymentsEndpoints?"}
    CheckDeployment -->|"true"| AddDeployment["Add /openai/deployments/<br/>{deploymentName} to URL"]
    CheckDeployment -->|"false"| AddPrefix["Add /openai prefix only"]
    
    AddDeployment --> AddVersion
    AddPrefix --> AddVersion
    StandardURL --> AddVersion["Add API version<br/>if config.APIVersion set"]
    
    AddVersion --> FinalURL["Return complete URL"]
```

Azure deployment endpoints that get special treatment:
- `/completions`
- `/embeddings` 
- `/chat/completions`
- `/audio/transcriptions`
- `/audio/translations`
- `/audio/speech`
- `/images/generations`

**Sources:** [client.go:255-293](), [client.go:245-253]()

## Azure Model Mapping

Azure deployments often use different names than OpenAI model names. The `AzureModelMapperFunc` handles this translation:

```mermaid
graph LR
    subgraph "Model Mapping Process"
        ModelName["Model Name<br/>(e.g., 'gpt-3.5-turbo')"]
        MapperFunc["AzureModelMapperFunc<br/>function"]
        DeploymentName["Deployment Name<br/>(e.g., 'gpt-35-turbo')"]
        DefaultMapper["Default: Remove dots/colons<br/>regexp.ReplaceAllString"]
        CustomMapper["Custom: User-defined<br/>mapping function"]
    end
    
    ModelName --> MapperFunc
    MapperFunc --> DefaultMapper
    MapperFunc --> CustomMapper
    DefaultMapper --> DeploymentName
    CustomMapper --> DeploymentName
```

The default mapper removes dots and colons from model names using the regex pattern `[.:]`.

**Sources:** [config.go:72-74](), [config.go:103-109]()

## Client Initialization Patterns

### Basic OpenAI Client

```go
client := openai.NewClient("your-api-key")
```

### Azure OpenAI Client

```go
config := openai.DefaultAzureConfig("your-api-key", "https://your-resource.openai.azure.com/")
client := openai.NewClientWithConfig(config)
```

### Custom Configuration

```go
config := openai.ClientConfig{
    BaseURL:    "https://api.openai.com/v1",
    APIType:    openai.APITypeOpenAI,
    OrgID:      "your-org-id",
    HTTPClient: &http.Client{Timeout: 30 * time.Second},
}
client := openai.NewClientWithConfig(config)
```

**Sources:** [client.go:48-72]()

## Custom HTTP Client Support

The `HTTPDoer` interface allows custom HTTP client implementations:

```go
type HTTPDoer interface {
    Do(req *http.Request) (*http.Response, error)
}
```

This enables features like:
- Custom timeouts
- Proxy configuration
- Request/response logging
- Circuit breakers
- Retry logic

**Sources:** [config.go:32-34]()

---

# Page: Core Text Generation APIs

# Core Text Generation APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chat.go](chat.go)
- [completion.go](completion.go)
- [example_test.go](example_test.go)

</details>



## Purpose and Scope

This document provides an overview of the two primary text generation APIs in the go-openai library: the Chat Completions API and the Legacy Completions API. It covers their architecture, model compatibility, and key differences to help you choose the appropriate API for your use case.

For detailed information on specific aspects:
- Chat Completions usage patterns and features → [Chat Completions API](#3.1)
- Legacy Completions endpoint details → [Legacy Completions API](#3.2)  
- Streaming responses for both APIs → [Streaming Responses](#3.3)
- Reasoning model constraints (O1, O3, O4, GPT-5) → [Model-Specific Constraints](#3.4)

**Sources:** [completion.go:1-296](), [chat.go:1-499]()

## API Architecture

The library provides two distinct text generation endpoints, each designed for different use cases and model generations. Both APIs share a common architectural pattern: typed request objects, validation, HTTP execution, and typed responses.

```mermaid
graph TB
    subgraph "Primary Text Generation APIs"
        CompAPI["Completion API<br/>/completions endpoint"]
        ChatAPI["Chat Completion API<br/>/chat/completions endpoint"]
    end
    
    subgraph "Completion API Methods"
        CreateCompletion["CreateCompletion()<br/>completion.go:263-295"]
        CreateCompletionStream["CreateCompletionStream()<br/>See page 3.3"]
        CompReq["CompletionRequest<br/>completion.go:199-228"]
        CompResp["CompletionResponse<br/>completion.go:246-256"]
    end
    
    subgraph "Chat Completion API Methods"
        CreateChatCompletion["CreateChatCompletion()<br/>chat.go:465-498"]
        CreateChatCompletionStream["CreateChatCompletionStream()<br/>See page 3.3"]
        ChatReq["ChatCompletionRequest<br/>chat.go:262-336"]
        ChatResp["ChatCompletionResponse<br/>chat.go:450-463"]
    end
    
    subgraph "Supported Models"
        LegacyModels["Legacy Models<br/>GPT-3 base models<br/>Codex models<br/>Instruct variants"]
        ChatModels["Chat Models<br/>GPT-3.5-Turbo series<br/>GPT-4 series<br/>GPT-4o series<br/>O1/O3/O4 series<br/>GPT-5 series"]
    end
    
    CompAPI --> CreateCompletion
    CompAPI --> CreateCompletionStream
    CreateCompletion --> CompReq
    CreateCompletion --> CompResp
    
    ChatAPI --> CreateChatCompletion
    ChatAPI --> CreateChatCompletionStream
    CreateChatCompletion --> ChatReq
    CreateChatCompletion --> ChatResp
    
    CompAPI -.->|"Compatible with"| LegacyModels
    ChatAPI -.->|"Compatible with"| ChatModels
```

**Sources:** [completion.go:199-295](), [chat.go:262-498]()

## Model Compatibility Matrix

The library enforces strict model-to-endpoint compatibility through the `disabledModelsForEndpoints` map. Attempting to use an incompatible model with an endpoint results in a validation error before the API request is made.

| Model Family | Completion API (`/completions`) | Chat Completion API (`/chat/completions`) |
|--------------|-------------------------------|------------------------------------------|
| **O1 Series** (O1Mini, O1Preview, O1) | ❌ Blocked | ✅ Supported |
| **O3 Series** (O3, O3Mini) | ❌ Blocked | ✅ Supported |
| **O4 Series** (O4Mini) | ❌ Blocked | ✅ Supported |
| **GPT-4 Series** (GPT4, GPT4Turbo, GPT4o) | ❌ Blocked | ✅ Supported |
| **GPT-4.1 Series** (GPT4Dot1, GPT4Dot1Mini, GPT4Dot1Nano) | ❌ Blocked | ✅ Supported |
| **GPT-4.5 Preview** | ❌ Blocked | ✅ Supported |
| **GPT-5 Series** (GPT5, GPT5Mini, GPT5Nano) | ❌ Blocked | ✅ Supported |
| **GPT-3.5-Turbo Series** | ❌ Blocked | ✅ Supported |
| **GPT-3.5-Turbo-Instruct** | ✅ Supported | ❌ Blocked |
| **GPT-3 Base Models** (Davinci, Curie, Babbage, Ada) | ✅ Supported | ❌ Blocked |
| **Codex Models** (CodeDavinci, CodeCushman) | ✅ Supported | ❌ Blocked |

The validation occurs via `checkEndpointSupportsModel()` in both API methods:

```
completion.go:273-276  - Completion API validation
chat.go:476-479        - Chat Completion API validation
```

**Sources:** [completion.go:102-175](), [chat.go:154-170]()

## Request Flow and Validation

Both APIs follow the same request lifecycle with multiple validation checkpoints before network execution.

```mermaid
flowchart TD
    AppCode["Application Code"]
    
    subgraph CompletionFlow["Completion API Flow"]
        CreateComp["CreateCompletion()"]
        StreamCheck1["Stream flag check<br/>completion.go:267-270"]
        ModelCheck1["checkEndpointSupportsModel()<br/>completion.go:273-276"]
        PromptCheck["checkPromptType()<br/>completion.go:278-281"]
        NewReq1["newRequest()<br/>Build HTTP request"]
        SendReq1["sendRequest()<br/>Execute and decode"]
    end
    
    subgraph ChatFlow["Chat Completion API Flow"]
        CreateChat["CreateChatCompletion()"]
        StreamCheck2["Stream flag check<br/>chat.go:470-473"]
        ModelCheck2["checkEndpointSupportsModel()<br/>chat.go:476-479"]
        ReasoningVal["ReasoningValidator.Validate()<br/>chat.go:481-484"]
        NewReq2["newRequest()<br/>Build HTTP request"]
        SendReq2["sendRequest()<br/>Execute and decode"]
    end
    
    subgraph Errors["Validation Errors"]
        ErrStream["ErrCompletionStreamNotSupported<br/>ErrChatCompletionStreamNotSupported"]
        ErrModel["ErrCompletionUnsupportedModel<br/>ErrChatCompletionInvalidModel"]
        ErrPrompt["ErrCompletionRequestPromptTypeNotSupported"]
        ErrReasoning["ErrReasoningModel*<br/>See page 3.4"]
    end
    
    AppCode -->|"CompletionRequest"| CreateComp
    AppCode -->|"ChatCompletionRequest"| CreateChat
    
    CreateComp --> StreamCheck1
    StreamCheck1 -->|"request.Stream = true"| ErrStream
    StreamCheck1 -->|"request.Stream = false"| ModelCheck1
    ModelCheck1 -->|"Model incompatible"| ErrModel
    ModelCheck1 -->|"Model valid"| PromptCheck
    PromptCheck -->|"Invalid prompt type"| ErrPrompt
    PromptCheck -->|"Valid"| NewReq1
    NewReq1 --> SendReq1
    
    CreateChat --> StreamCheck2
    StreamCheck2 -->|"request.Stream = true"| ErrStream
    StreamCheck2 -->|"request.Stream = false"| ModelCheck2
    ModelCheck2 -->|"Model incompatible"| ErrModel
    ModelCheck2 -->|"Model valid"| ReasoningVal
    ReasoningVal -->|"Constraint violated"| ErrReasoning
    ReasoningVal -->|"Valid"| NewReq2
    NewReq2 --> SendReq2
    
    SendReq1 -->|"CompletionResponse"| AppCode
    SendReq2 -->|"ChatCompletionResponse"| AppCode
```

**Sources:** [completion.go:263-295](), [chat.go:465-498]()

## Key Differences

### Request Structure

The Completion API uses simple string prompts, while the Chat API uses structured message arrays with roles:

| Feature | Completion API | Chat API |
|---------|---------------|----------|
| **Input Format** | `Prompt any` - string or []string | `Messages []ChatCompletionMessage` - structured conversation |
| **Primary Use Case** | Text completion, single-shot generation | Multi-turn conversations, chat interactions |
| **Message Context** | No role concept | System, User, Assistant, Function, Tool, Developer roles |
| **Multi-modal Support** | Text only | Text + Images via `MultiContent` field |

**Completion Request Example Structure:**
```
CompletionRequest {
    Model: "gpt-3.5-turbo-instruct"
    Prompt: "Complete this sentence: The weather is"
    MaxTokens: 50
}
```

**Chat Request Example Structure:**
```
ChatCompletionRequest {
    Model: "gpt-4o"
    Messages: [
        {Role: "system", Content: "You are a helpful assistant"}
        {Role: "user", Content: "What's the weather?"}
    ]
    MaxTokens: 50
}
```

**Sources:** [completion.go:199-228](), [chat.go:97-191](), [chat.go:262-336]()

### Response Structure

Both APIs return similar response structures with choices arrays, but chat responses include additional metadata:

```mermaid
graph LR
    subgraph CompletionResponse["CompletionResponse<br/>completion.go:246-256"]
        CompChoices["Choices []CompletionChoice"]
        CompText["Choice.Text string<br/>Plain text completion"]
        CompLogProbs["Choice.LogProbs<br/>Token probabilities"]
    end
    
    subgraph ChatCompletionResponse["ChatCompletionResponse<br/>chat.go:450-463"]
        ChatChoices["Choices []ChatCompletionChoice"]
        ChatMsg["Choice.Message<br/>ChatCompletionMessage"]
        ChatContent["Message.Content string"]
        ChatToolCalls["Message.ToolCalls []ToolCall<br/>Function calling support"]
        ChatRefusal["Message.Refusal string<br/>Refusal explanations"]
        SystemFP["SystemFingerprint string<br/>For reproducibility"]
    end
    
    CompChoices --> CompText
    CompChoices --> CompLogProbs
    
    ChatChoices --> ChatMsg
    ChatMsg --> ChatContent
    ChatMsg --> ChatToolCalls
    ChatMsg --> ChatRefusal
```

**Sources:** [completion.go:230-256](), [chat.go:97-191](), [chat.go:435-463]()

## Validation Functions

Three validation functions protect against invalid requests:

### checkEndpointSupportsModel()

Validates model compatibility with endpoints using the `disabledModelsForEndpoints` map.

```
Function: completion.go:173-175
Usage: completion.go:273, chat.go:476
```

Returns `false` if the model is in the disabled list for that endpoint.

### checkPromptType()

Completion API only - validates that the `Prompt` field is either `string`, `[]string`, or `[]any` containing only strings.

```
Function: completion.go:177-197
Usage: completion.go:278
```

### ReasoningValidator.Validate()

Chat API only - enforces constraints on reasoning models (O1, O3, O4, GPT-5 series). See [Model-Specific Constraints](#3.4) for details.

```
Creation: chat.go:481
Usage: chat.go:482-484
```

**Sources:** [completion.go:173-197](), [chat.go:481-484]()

## Error Constants

Both APIs define specific error types for validation failures:

| Error Constant | When Raised | Source |
|----------------|-------------|--------|
| `ErrCompletionUnsupportedModel` | Completion API called with chat-only model | [completion.go:274]() |
| `ErrChatCompletionInvalidModel` | Chat API called with completion-only model | [chat.go:477]() |
| `ErrCompletionStreamNotSupported` | `Stream: true` with `CreateCompletion()` | [completion.go:268]() |
| `ErrChatCompletionStreamNotSupported` | `Stream: true` with `CreateChatCompletion()` | [chat.go:471]() |
| `ErrCompletionRequestPromptTypeNotSupported` | Invalid prompt type in Completion request | [completion.go:279]() |

**Sources:** [completion.go:267-279](), [chat.go:24-28](), [chat.go:470-477]()

## Common Usage Patterns

### Completion API Pattern

Used for legacy models and single-shot text completion:

```
1. Import: "github.com/sashabaranov/go-openai"
2. Create client: client := openai.NewClient(apiKey)
3. Build request: CompletionRequest{Model, Prompt, MaxTokens, ...}
4. Call: response, err := client.CreateCompletion(ctx, request)
5. Extract: response.Choices[0].Text
```

**Example:** [example_test.go:80-95]()

### Chat Completion API Pattern

Used for modern chat models and conversational interactions:

```
1. Import: "github.com/sashabaranov/go-openai"
2. Create client: client := openai.NewClient(apiKey)
3. Build messages: []ChatCompletionMessage with roles
4. Build request: ChatCompletionRequest{Model, Messages, ...}
5. Call: response, err := client.CreateChatCompletion(ctx, request)
6. Extract: response.Choices[0].Message.Content
```

**Example:** [example_test.go:17-37](), [README.md:23-56]()

**Sources:** [example_test.go:17-95](), [README.md:23-156]()

## Streaming Support

Both APIs support streaming responses via separate methods:

- **Completion Streaming:** `CreateCompletionStream()` - See [Streaming Responses](#3.3)
- **Chat Streaming:** `CreateChatCompletionStream()` - See [Streaming Responses](#3.3)

Attempting to use `Stream: true` with the non-streaming methods (`CreateCompletion` or `CreateChatCompletion`) results in an error.

**Sources:** [completion.go:267-270](), [chat.go:470-473]()

## Model Constants

The library defines extensive model constants for both APIs. All constants are defined in [completion.go:12-91]().

### Chat-Compatible Models (Sampling)

```
O1 Series:        O1Mini, O1Preview, O1, O120241217
O3 Series:        O3, O320250416, O3Mini, O3Mini20250131
O4 Series:        O4Mini, O4Mini20250416
GPT-4 Series:     GPT4, GPT4Turbo, GPT4o, GPT4oMini, GPT40613, GPT432K, ...
GPT-4.1 Series:   GPT4Dot1, GPT4Dot1Mini, GPT4Dot1Nano
GPT-4.5:          GPT4Dot5Preview
GPT-5 Series:     GPT5, GPT5Mini, GPT5Nano, GPT5ChatLatest
GPT-3.5-Turbo:    GPT3Dot5Turbo, GPT3Dot5Turbo0125, GPT3Dot5Turbo16K, ...
```

### Completion-Compatible Models (Sampling)

```
Instruct:         GPT3Dot5TurboInstruct
Base Models:      GPT3Davinci002, GPT3Curie002, GPT3Babbage002, GPT3Ada002
Codex:            CodexCodeDavinci002, CodexCodeCushman001
Deprecated:       GPT3TextDavinci003 (use GPT3Dot5TurboInstruct)
```

**Sources:** [completion.go:12-100]()

---

# Page: Chat Completions API

# Chat Completions API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chat.go](chat.go)
- [chat_test.go](chat_test.go)
- [example_test.go](example_test.go)

</details>



The Chat Completions API is the primary interface for generating conversational text responses using OpenAI's language models like GPT-4, GPT-3.5 Turbo, and the newer reasoning models (O1 and O3 series). This document covers the request/response patterns, message structure, and advanced features of the API. For streaming responses, see [Streaming Responses](#3.3), and for function calling and structured outputs, see [Function Calling and JSON Mode](#5.1).

## Overview and Architecture

The Chat Completions API in go-openai provides a structured interface for sending conversation-based prompts to OpenAI models and processing their responses. Unlike the traditional Completions API, the Chat API uses a message-based format that better represents conversational exchanges.

### Chat Completions Request-Response Flow

```mermaid
sequenceDiagram
    participant App["Application"]
    participant Client["openai.Client"]
    participant API["OpenAI API"]

    App->>Client: "CreateChatCompletion(ctx, ChatCompletionRequest)"
    Note over App,Client: "ChatCompletionRequest with Messages, Model, etc."
    
    Client->>Client: "checkEndpointSupportsModel()"
    Client->>Client: "NewReasoningValidator().Validate()"
    Client->>Client: "newRequest() with chatCompletionsSuffix"
    Client->>API: "POST /chat/completions"
    
    API->>API: "Generate ChatCompletionResponse"
    API->>Client: "ChatCompletionResponse JSON"
    
    Client->>App: "ChatCompletionResponse, error"
    App->>App: "Process response.Choices[0].Message"
```

Sources: [chat.go:402-435](), [chat.go:20](), [chat.go:413-421]()

### Core Components

```mermaid
classDiagram
    class Client {
        +CreateChatCompletion(ctx, ChatCompletionRequest) (ChatCompletionResponse, error)
    }
    
    class ChatCompletionRequest {
        +Model string
        +Messages []ChatCompletionMessage
        +MaxTokens int
        +MaxCompletionTokens int
        +Temperature float32
        +TopP float32
        +N int
        +Stream bool
        +Tools []Tool
        +ToolChoice any
        +ResponseFormat *ChatCompletionResponseFormat
        +ReasoningEffort string
        +Store bool
        +Metadata map[string]string
        +Prediction *Prediction
        +ChatTemplateKwargs map[string]any
    }
    
    class ChatCompletionMessage {
        +Role string
        +Content string
        +Refusal string
        +MultiContent []ChatMessagePart
        +Name string
        +ReasoningContent string
        +FunctionCall *FunctionCall
        +ToolCalls []ToolCall
        +ToolCallID string
    }
    
    class ChatCompletionResponse {
        +ID string
        +Object string
        +Created int64
        +Model string
        +Choices []ChatCompletionChoice
        +Usage Usage
        +SystemFingerprint string
        +PromptFilterResults []PromptFilterResult
    }
    
    class ChatCompletionChoice {
        +Index int
        +Message ChatCompletionMessage
        +FinishReason FinishReason
        +LogProbs *LogProbs
        +ContentFilterResults ContentFilterResults
    }
    
    Client --> ChatCompletionRequest : "creates"
    Client --> ChatCompletionResponse : "returns"
    ChatCompletionRequest --> ChatCompletionMessage : "contains"
    ChatCompletionResponse --> ChatCompletionChoice : "contains"
    ChatCompletionChoice --> ChatCompletionMessage : "contains response"
```

Sources: [chat.go:95-120](), [chat.go:224-283](), [chat.go:373-386](), [chat.go:388-400](), [chat.go:402-435]()

## Chat Completion Request

The `ChatCompletionRequest` struct defines all parameters for a chat completion request. The most important parameters are described below.

### Required Fields

| Field | Type | Description |
|-------|------|-------------|
| Model | string | The model to use (e.g., `GPT3Dot5Turbo`, `GPT4`, `O1Mini`) |
| Messages | []ChatCompletionMessage | Array of messages in the conversation |

### Optional Parameters

| Field | Type | Description |
|-------|------|-------------|
| MaxTokens | int | Maximum number of tokens to generate (deprecated for O1 series models) |
| MaxCompletionTokens | int | Upper bound for generated tokens (including reasoning tokens) |
| Temperature | float32 | Controls randomness (0-2, lower is more deterministic) |
| TopP | float32 | Controls diversity via nucleus sampling (0-1) |
| N | int | Number of completions to generate |
| Stream | bool | Whether to stream the response (use `CreateChatCompletionStream` instead) |
| Stop | []string | Up to 4 sequences where the API will stop generating |
| PresencePenalty | float32 | Penalize new tokens based on presence in text so far |
| FrequencyPenalty | float32 | Penalize new tokens based on frequency in text so far |
| ResponseFormat | *ChatCompletionResponseFormat | Format for the response (JSON, text) |
| Seed | *int | For deterministic sampling |
| LogitBias | map[string]int | Modify likelihood of specified tokens |
| LogProbs | bool | Whether to return log probabilities |
| TopLogProbs | int | Number of most likely tokens to return at each position |
| Tools | []Tool | Tools the model may call (including functions) |
| ToolChoice | any | Control which tool the model should use |
| ParallelToolCalls | any | Disable parallel tool calls by setting to false |
| ReasoningEffort | string | Controls effort on reasoning for reasoning models ("low", "medium", "high") |
| Store | bool | Store the output for use in distillations and evals |
| Metadata | map[string]string | Metadata to store with the completion |
| Prediction | *Prediction | Configuration for predicted output |
| ChatTemplateKwargs | map[string]any | Additional kwargs for chat template rendering |

Sources: [chat.go:224-283](), [chat.go:285-291](), [chat.go:350-353]()

### Message Roles

The `ChatCompletionMessage` struct represents a single message in the conversation. Each message has a role and content.

```mermaid
graph TD
    system["System Message"] -->|"Sets behavior"| conversation
    user["User Message"] -->|"Provides input"| conversation
    assistant["Assistant Message"] -->|"Gives response"| conversation
    function["Function Message"] -->|"Returns function output"| conversation
    tool["Tool Message"] -->|"Returns tool result"| conversation
    
    subgraph conversation["Conversation Flow"]
        system_msg["system: You are a helpful assistant"]
        user_msg["user: What's the weather?"]
        assistant_msg["assistant: I'll check the weather"]
        tool_call["assistant: {tool_calls: [{function: {name: get_weather}}]}"]
        tool_result["tool: {tool_call_id: 'xxx', content: '72°F'}"]
        final_response["assistant: The weather is 72°F"]
        
        system_msg --> user_msg
        user_msg --> assistant_msg
        assistant_msg --> tool_call
        tool_call --> tool_result
        tool_result --> final_response
    end
```

| Role | Constant | Purpose |
|------|----------|---------|
| System | `ChatMessageRoleSystem` | Sets behavior and context for the assistant |
| User | `ChatMessageRoleUser` | Represents user input to the conversation |
| Assistant | `ChatMessageRoleAssistant` | Represents the model's response |
| Function | `ChatMessageRoleFunction` | Contains the result of a function call |
| Tool | `ChatMessageRoleTool` | Contains the result of a tool call |
| Developer | `ChatMessageRoleDeveloper` | Used for developer-specific context |

The `ChatCompletionMessage` struct also includes additional fields for enhanced functionality:
- `Refusal`: For when the model refuses to respond to a request
- `ReasoningContent`: Contains reasoning steps for models like deepseek-reasoner
- `MultiContent`: For multimodal messages containing text and images

Sources: [chat.go:11-18](), [chat.go:95-120]()

## Chat Completion Response

The response from a chat completion request contains the generated message, usage statistics, and metadata.

```mermaid
graph TD
    response["ChatCompletionResponse"] --> id["ID: String"]
    response --> object["Object: String"]
    response --> created["Created: Int64"]
    response --> model["Model: String"]
    response --> choices["Choices: []ChatCompletionChoice"]
    response --> usage["Usage: Tokens used"]
    response --> fingerprint["SystemFingerprint: String"]
    
    choices --> choice1["Choice[0]"]
    
    choice1 --> index["Index: Int"]
    choice1 --> message["Message: ChatCompletionMessage"]
    choice1 --> finish["FinishReason: String"]
    
    message --> role["Role: 'assistant'"]
    message --> content["Content: Generated text"]
    message --> function_call["FunctionCall (optional)"]
    message --> tool_calls["ToolCalls (optional)"]
```

| Field | Type | Description |
|-------|------|-------------|
| ID | string | Unique identifier for the completion |
| Object | string | Object type, usually "chat.completion" |
| Created | int64 | Unix timestamp of creation |
| Model | string | Model used for the completion |
| Choices | []ChatCompletionChoice | Generated completions (usually just one) |
| Usage | Usage | Token usage statistics |
| SystemFingerprint | string | Identifier for the system version |

Sources: [chat.go:366-378](), [chat.go:351-364](), [README.md:23-56]()

### Finish Reasons

The `FinishReason` indicates why the model stopped generating text:

| Reason | Description |
|--------|-------------|
| `stop` | API returned complete message or hit a stop sequence |
| `length` | Incomplete due to token limit |
| `function_call` | The model decided to call a function |
| `tool_calls` | The model decided to call a tool |
| `content_filter` | Content was omitted due to content filters |
| `null` | API response still in progress or incomplete |

Sources: [chat.go:333-342](), [chat.go:351-364]()

## Basic Usage

Here's a simple example showing how to use the Chat Completions API:

```go
client := openai.NewClient("your-api-key")
resp, err := client.CreateChatCompletion(
    context.Background(),
    openai.ChatCompletionRequest{
        Model: openai.GPT3Dot5Turbo,
        Messages: []openai.ChatCompletionMessage{
            {
                Role:    openai.ChatMessageRoleUser,
                Content: "Hello!",
            },
        },
    },
)

if err != nil {
    fmt.Printf("ChatCompletion error: %v\n", err)
    return
}

fmt.Println(resp.Choices[0].Message.Content)
```

To maintain a conversation history, append both user messages and assistant responses to the Messages array:

```go
messages := []openai.ChatCompletionMessage{
    {
        Role:    openai.ChatMessageRoleSystem,
        Content: "You are a helpful assistant.",
    },
}

// Add user message
messages = append(messages, openai.ChatCompletionMessage{
    Role:    openai.ChatMessageRoleUser,
    Content: userInput,
})

resp, err := client.CreateChatCompletion(
    context.Background(),
    openai.ChatCompletionRequest{
        Model:    openai.GPT3Dot5Turbo,
        Messages: messages,
    },
)

// Add assistant response to conversation history
messages = append(messages, resp.Choices[0].Message)
```

Sources: [README.md:23-56](), [README.md:382-437](), [example_test.go:17-37]()

## Supported Models

The Chat Completions API works with all OpenAI chat models. The most commonly used models are:

| Model Constant | Description |
|----------------|-------------|
| `GPT3Dot5Turbo` | GPT-3.5 Turbo, good balance of capability and cost |
| `GPT4` | GPT-4, more capable but more expensive |
| `GPT4Turbo` | GPT-4 Turbo with improved capabilities |
| `GPT4o` | GPT-4o, latest model with optimal performance |
| `O1Preview` | Reasoning model with step-by-step reasoning |
| `O1Mini` | More compact reasoning model |
| `O3Mini` | Newer reasoning model with improved performance |

Sources: [chat_test.go:383-395](), [chat_test.go:397-412](), [README.md:6-12]()

## Request Validation and Error Handling

The Chat Completions API performs validation on requests, especially for newer reasoning models (O1 and O3 series) which have specific limitations:

```mermaid
flowchart TD
    request["CreateChatCompletion request"] --> validate["Validate Request"]
    
    validate --> check_model{"Check Model\nCompatibility"}
    check_model -->|"Not supported"| model_error["Return ErrChatCompletionInvalidModel"]
    check_model -->|"Supported"| check_stream{"Is Stream=true?"}
    
    check_stream -->|"Yes"| stream_error["Return ErrChatCompletionStreamNotSupported"]
    check_stream -->|"No"| reasoning_check{"Is Reasoning Model?"}
    
    reasoning_check -->|"No"| valid["Create and Send HTTP Request"]
    reasoning_check -->|"Yes"| validate_reasoning["Validate Reasoning Model Params"]
    
    validate_reasoning --> check_maxtokens{"Using MaxTokens?"}
    check_maxtokens -->|"Yes"| max_tokens_error["Return ErrReasoningModelMaxTokensDeprecated"]
    check_maxtokens -->|"No"| check_params["Check Other Parameters"]
    
    check_params --> valid
    
    valid --> send["Send Request to API"]
    send --> response["Return Response"]
```

Common validation errors:
- `ErrChatCompletionInvalidModel`: The model is not supported with chat completions
- `ErrChatCompletionStreamNotSupported`: Streaming requested but using non-streaming API  
- `ErrContentFieldsMisused`: Cannot use both `Content` and `MultiContent` properties simultaneously
- `ErrReasoningModelMaxTokensDeprecated`: Using `MaxTokens` with a reasoning model (use `MaxCompletionTokens` instead)
- `ErrReasoningModelLimitationsLogprobs`: `LogProbs` not supported with reasoning models
- `ErrReasoningModelLimitationsOther`: Parameter constraints for reasoning models (temperature, top_p, etc.)

The validation process uses `checkEndpointSupportsModel()` to verify model compatibility and `NewReasoningValidator().Validate()` for reasoning model constraints.

Sources: [chat.go:22-26](), [chat.go:402-435](), [chat_test.go:34-53](), [chat_test.go:55-92](), [chat_test.go:94-212]()

## Multimodal Content

For image inputs, the Chat Completions API supports multimodal messages using the `MultiContent` field. The `ChatMessagePart` struct supports both text and image content:

```go
client.CreateChatCompletion(
    context.Background(),
    openai.ChatCompletionRequest{
        Model: openai.GPT4Vision,
        Messages: []openai.ChatCompletionMessage{
            {
                Role: openai.ChatMessageRoleUser,
                MultiContent: []openai.ChatMessagePart{
                    {
                        Type: openai.ChatMessagePartTypeText,
                        Text: "What's in this image?",
                    },
                    {
                        Type: openai.ChatMessagePartTypeImageURL,
                        ImageURL: &openai.ChatMessageImageURL{
                            URL:    "https://example.com/image.jpg",
                            Detail: openai.ImageURLDetailHigh,
                        },
                    },
                },
            },
        },
    },
)
```

### Image Detail Levels

The `ImageURLDetail` type controls the resolution for image processing:
- `ImageURLDetailHigh`: High-resolution processing for detailed analysis
- `ImageURLDetailLow`: Lower resolution for faster processing  
- `ImageURLDetailAuto`: Automatic selection based on image characteristics

**Important**: The `ChatCompletionMessage` includes custom JSON marshaling to handle the mutual exclusivity of `Content` and `MultiContent` fields. Using both simultaneously will result in `ErrContentFieldsMisused`.

Sources: [chat.go:69-93](), [chat.go:82-93](), [chat.go:122-188](), [chat_test.go:657-685]()

## Advanced Parameters

The Chat Completions API supports numerous advanced parameters for fine-tuning the model's behavior:

| Parameter | Description |
|-----------|-------------|
| `Temperature` | Controls randomness: lower values (0.1-0.7) make outputs more focused and deterministic, higher values (0.7-1.0) make outputs more creative |
| `TopP` | Controls diversity via nucleus sampling: 0.1 is focused, 1.0 considers all possibilities |
| `PresencePenalty` | Penalizes new tokens based on if they appear in the text so far (-2.0 to 2.0) |
| `FrequencyPenalty` | Penalizes new tokens based on their frequency in the text so far (-2.0 to 2.0) |
| `Seed` | Deterministic sampling for reproducible outputs |
| `LogitBias` | Modifies likelihood of specific tokens appearing in the completion |
| `Tools/Functions` | Functions or tools that the model can decide to call |
| `ReasoningEffort` | For reasoning models: "low", "medium", "high" |
| `ResponseFormat` | Specify JSON or text output format |

Sources: [chat.go:214-266](), [README.md:812-827]()

## Implementation Details

The `CreateChatCompletion` method makes an HTTP POST request to the `/chat/completions` endpoint of the OpenAI API:

```mermaid
flowchart TD
    CreateChatCompletion["Client.CreateChatCompletion()"] --> check_stream{"request.Stream?"}
    check_stream -->|"Yes"| ErrChatCompletionStreamNotSupported["Return ErrChatCompletionStreamNotSupported"]
    check_stream -->|"No"| checkEndpointSupportsModel{"checkEndpointSupportsModel(chatCompletionsSuffix, request.Model)?"}
    
    checkEndpointSupportsModel -->|"No"| ErrChatCompletionInvalidModel["Return ErrChatCompletionInvalidModel"]
    checkEndpointSupportsModel -->|"Yes"| NewReasoningValidator["NewReasoningValidator().Validate(request)"]
    
    NewReasoningValidator -->|"Error"| reasoning_error["Return Reasoning Validation Error"]
    NewReasoningValidator -->|"Valid"| newRequest["c.newRequest(ctx, http.MethodPost, fullURL, withBody)"]
    
    newRequest --> fullURL["c.fullURL(chatCompletionsSuffix, withModel)"]
    newRequest --> withBody["withBody(request)"]
    newRequest --> sendRequest["c.sendRequest(req, &response)"]
    
    sendRequest --> response["Return ChatCompletionResponse"]
```

Sources: [chat.go:402-435](), [chat.go:20]()

## Handling API Errors

The go-openai library provides structured error handling for the OpenAI API:

```go
e := &openai.APIError{}
if errors.As(err, &e) {
    switch e.HTTPStatusCode {
        case 401:
            // invalid auth or key (do not retry)
        case 429:
            // rate limiting or engine overload (wait and retry) 
        case 500:
            // openai server error (retry)
        default:
            // unhandled
    }
}
```

Common errors include:
- Authentication errors (401)
- Rate limiting (429)
- Invalid requests (400)
- Server errors (500)

Sources: [README.md:652-671](), [example_test.go:332-347]()

## Azure OpenAI Support

The Chat Completions API supports Azure OpenAI endpoints with the appropriate configuration:

```go
config := openai.DefaultAzureConfig("your-api-key", "https://your-endpoint.openai.azure.com")
client := openai.NewClientWithConfig(config)

resp, err := client.CreateChatCompletion(
    context.Background(),
    openai.ChatCompletionRequest{
        Model: openai.GPT3Dot5Turbo,
        Messages: []openai.ChatCompletionMessage{
            {
                Role:    openai.ChatMessageRoleUser,
                Content: "Hello Azure OpenAI!",
            },
        },
    },
)
```

Sources: [README.md:440-484](), [chat_test.go:622-638](), [example_test.go:304-327]()

## Best Practices

1. **System Messages**: Use system messages to set the behavior and context for the assistant

2. **Message History**: Maintain a conversation history by including previous messages in each request

3. **Token Usage**: Monitor token usage through the `Usage` field in the response to optimize costs

4. **Error Handling**: Implement proper error handling for API errors, especially rate limits

5. **Reasoning Models**: When using O1/O3 reasoning models:
   - Use `MaxCompletionTokens` instead of `MaxTokens`
   - Set `ReasoningEffort` appropriately for the task
   - Be aware of parameter limitations (temperature, top_p must be 1.0)

6. **Reproducibility**: Use the `Seed` parameter when you need reproducible outputs

Sources: [reasoning_validator.go:31-80](), [README.md:812-827](), [chat_test.go:95-218]()

---

# Page: Legacy Completions API

# Legacy Completions API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [completion.go](completion.go)
- [completion_test.go](completion_test.go)
- [example_test.go](example_test.go)
- [reasoning_validator.go](reasoning_validator.go)

</details>



## Purpose and Scope

The Legacy Completions API provides text completion functionality for older GPT-3 style models that generate text based on a single prompt input. This API represents the traditional approach to text generation, where the model continues or completes text given a starting prompt. For conversational AI and modern chat-based interactions, see [Chat Completions API](#3.1). For streaming completions, see [Streaming Responses](#3.3).

## Overview

The Legacy Completions API is implemented through the `CreateCompletion` method and uses the `/completions` OpenAI endpoint. Unlike the modern Chat Completions API, this system works with simple text prompts rather than structured conversation messages. The API is primarily designed for text completion tasks with older generation models and has significant limitations on which models can be used.

**Key Components:**
- `CompletionRequest` - Input structure for completion requests
- `CompletionResponse` - Response structure containing generated completions  
- `CreateCompletion` - Main client method for creating completions
- Model validation system preventing use of unsupported models

Sources: [completion.go:1-288]()

## Architecture Overview

### Completion Request Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "Client.CreateCompletion"
    participant Validator as "checkEndpointSupportsModel"
    participant PromptValidator as "checkPromptType"
    participant HTTP as "HTTP Layer"
    participant API as "OpenAI /completions"

    App->>Client: "CompletionRequest"
    Client->>Client: "Check request.Stream == false"
    Client->>Validator: "('/completions', request.Model)"
    Validator->>Validator: "Check disabledModelsForEndpoints"
    alt Model not supported
        Validator-->>Client: "ErrCompletionUnsupportedModel"
        Client-->>App: "Error"
    else Model supported
        Client->>PromptValidator: "checkPromptType(request.Prompt)"
        alt Invalid prompt type
            PromptValidator-->>Client: "ErrCompletionRequestPromptTypeNotSupported"
            Client-->>App: "Error"
        else Valid prompt
            Client->>HTTP: "POST /completions"
            HTTP->>API: "CompletionRequest JSON"
            API-->>HTTP: "CompletionResponse JSON"
            HTTP-->>Client: "CompletionResponse"
            Client-->>App: "CompletionResponse"
        end
    end
```

Sources: [completion.go:255-287](), [completion.go:165-189]()

## Model Support Matrix

The completions endpoint has strict model restrictions defined in `disabledModelsForEndpoints`. Modern models are explicitly blocked from this endpoint.

### Supported Models

| Model Family | Examples | Purpose |
|--------------|----------|---------|
| GPT-3.5 Instruct | `GPT3Dot5TurboInstruct` | Text completion tasks |
| Legacy GPT-3 | `GPT3TextDavinci003`, `GPT3Davinci002` | Traditional completions |
| Codex Models | `CodexCodeDavinci002` | Code completion (deprecated) |
| Base Models | `GPT3Ada002`, `GPT3Babbage002` | Simple completions |

### Explicitly Blocked Models

```mermaid
graph TB
    subgraph "Blocked Model Categories"
        ChatModels["Chat-Optimized Models<br/>GPT4o, GPT4oMini, GPT3Dot5Turbo"]
        ReasoningModels["Reasoning Models<br/>O1, O1Mini, O1Preview"]
        NewGPT4["Modern GPT-4<br/>GPT4, GPT4Turbo, GPT4VisionPreview"]
        NextGen["Next-Gen Models<br/>O3, O3Mini, O4Mini, GPT4Dot1"]
    end
    
    subgraph "Model Validation"
        disabledModelsMap["disabledModelsForEndpoints['/completions']"]
        checkFunction["checkEndpointSupportsModel()"]
    end
    
    ChatModels --> disabledModelsMap
    ReasoningModels --> disabledModelsMap  
    NewGPT4 --> disabledModelsMap
    NextGen --> disabledModelsMap
    
    disabledModelsMap --> checkFunction
    checkFunction --> ErrorResult["ErrCompletionUnsupportedModel"]
```

Sources: [completion.go:98-167](), [completion_test.go:19-302]()

## Request and Response Structures

### CompletionRequest Structure

The `CompletionRequest` struct defines all parameters for completion requests:

| Field | Type | Description |
|-------|------|-------------|
| `Model` | `string` | Model identifier (must be supported) |
| `Prompt` | `any` | String or string array prompt |
| `MaxTokens` | `int` | Maximum tokens to generate |
| `Temperature` | `float32` | Sampling temperature (0-2) |
| `TopP` | `float32` | Nucleus sampling parameter |
| `N` | `int` | Number of completions to generate |
| `Stream` | `bool` | Must be false (streaming not supported) |
| `Stop` | `[]string` | Stop sequences |
| `FrequencyPenalty` | `float32` | Frequency penalty (-2 to 2) |
| `PresencePenalty` | `float32` | Presence penalty (-2 to 2) |

**Advanced Fields:**
- `LogitBias` - Token-level bias adjustments (uses token IDs, not words)
- `LogProbs` - Include log probabilities in response
- `Echo` - Echo the prompt in the response
- `BestOf` - Generate multiple completions and return the best
- `Suffix` - Text to append after generated completion
- `User` - User identifier for tracking
- `Seed` - Deterministic sampling seed
- `Store` - Store completion for distillation/evals
- `Metadata` - Additional metadata storage

Sources: [completion.go:191-220]()

### CompletionResponse Structure

```mermaid
graph LR
    subgraph "CompletionResponse"
        ID["ID: string"]
        Object["Object: string"] 
        Created["Created: int64"]
        Model["Model: string"]
        Choices["Choices: []CompletionChoice"]
        Usage["Usage: Usage"]
    end
    
    subgraph "CompletionChoice"
        Text["Text: string"]
        Index["Index: int"]
        FinishReason["FinishReason: string"]
        LogProbs["LogProbs: LogprobResult"]
    end
    
    subgraph "LogprobResult"
        Tokens["Tokens: []string"]
        TokenLogprobs["TokenLogprobs: []float32"]
        TopLogprobs["TopLogprobs: []map[string]float32"]
        TextOffset["TextOffset: []int"]
    end
    
    Choices --> CompletionChoice
    LogProbs --> LogprobResult
```

Sources: [completion.go:222-248]()

## Prompt Type Validation

The API supports flexible prompt inputs through the `checkPromptType` function:

### Supported Prompt Types

1. **Single String**: `"Complete this text..."`
2. **String Array**: `["Prompt 1", "Prompt 2"]`  
3. **Interface Array**: `[]interface{}{"Prompt 1", "Prompt 2"}` (validated as all strings)

### Validation Logic

```mermaid
flowchart TD
    Input["request.Prompt (any type)"]
    
    Input --> CheckString{"Is string?"}
    CheckString -->|Yes| Valid["✓ Valid"]
    CheckString -->|No| CheckStringSlice{"Is []string?"}
    
    CheckStringSlice -->|Yes| Valid
    CheckStringSlice -->|No| CheckAnySlice{"Is []any?"}
    
    CheckAnySlice -->|No| Invalid["✗ ErrCompletionRequestPromptTypeNotSupported"]
    CheckAnySlice -->|Yes| ValidateItems["Validate each item is string"]
    
    ValidateItems --> AllStrings{"All items are strings?"}
    AllStrings -->|Yes| Valid
    AllStrings -->|No| Invalid
```

Sources: [completion.go:169-189](), [completion_test.go:100-128]()

## Usage Patterns

### Basic Text Completion

```go
request := openai.CompletionRequest{
    Model:     openai.GPT3Dot5TurboInstruct,
    Prompt:    "The benefits of renewable energy include",
    MaxTokens: 100,
    Temperature: 0.7,
}

response, err := client.CreateCompletion(ctx, request)
```

### Multiple Prompts

```go
request := openai.CompletionRequest{
    Model:  openai.GPT3TextDavinci003,
    Prompt: []string{
        "Summarize: Climate change...",
        "Explain: Quantum computing...",
    },
    MaxTokens: 50,
    N: 1,
}
```

### Advanced Configuration

```go
request := openai.CompletionRequest{
    Model:           openai.GPT3Dot5TurboInstruct,
    Prompt:          "Write a function that",
    MaxTokens:       200,
    Temperature:     0.2,
    FrequencyPenalty: 0.5,
    PresencePenalty:  0.3,
    Stop:            []string{"\n\n", "def"},
    LogProbs:        5,
    Echo:            true,
}
```

Sources: [completion_test.go:85-128]()

## API Limitations

### Streaming Not Supported

The `CreateCompletion` method explicitly blocks streaming requests:

```mermaid
flowchart TD
    Request["CompletionRequest"]
    
    Request --> CheckStream{"request.Stream == true?"}
    CheckStream -->|Yes| StreamError["Return ErrCompletionStreamNotSupported"]
    CheckStream -->|No| ProcessRequest["Continue with request"]
    
    ProcessRequest --> ModelCheck["Check model support"]
```

For streaming completions, use the dedicated streaming API covered in [Streaming Responses](#3.3).

### Model Restrictions

The majority of modern OpenAI models are incompatible with the completions endpoint:

**Cannot Use:**
- Any GPT-4 variants (including GPT-4o)
- GPT-3.5-Turbo (chat-optimized)
- O1 reasoning models
- O3/O4 next-generation models

**Primary Supported Model:**
- `GPT3Dot5TurboInstruct` - The main model for legacy completions

Sources: [completion.go:259-262](), [completion_test.go:72-82]()

## Error Handling

The completions API defines specific error types:

| Error | Condition | Resolution |
|-------|-----------|------------|
| `ErrCompletionStreamNotSupported` | `request.Stream = true` | Use streaming API instead |
| `ErrCompletionUnsupportedModel` | Modern model specified | Use supported legacy model |
| `ErrCompletionRequestPromptTypeNotSupported` | Invalid prompt type | Use string or []string |

### Error Detection Flow

```mermaid
graph TD
    CreateCompletion["CreateCompletion()"] 
    
    CreateCompletion --> StreamCheck["request.Stream?"]
    StreamCheck -->|true| StreamErr["ErrCompletionStreamNotSupported"]
    StreamCheck -->|false| ModelCheck["checkEndpointSupportsModel()"]
    
    ModelCheck --> ModelSupported{"Model supported?"}
    ModelSupported -->|false| ModelErr["ErrCompletionUnsupportedModel"]
    ModelSupported -->|true| PromptCheck["checkPromptType()"]
    
    PromptCheck --> PromptValid{"Prompt valid?"}
    PromptValid -->|false| PromptErr["ErrCompletionRequestPromptTypeNotSupported"]
    PromptValid -->|true| SendRequest["Send HTTP request"]
```

Sources: [completion.go:255-287](), [completion_test.go:31-82]()

---

# Page: Streaming Responses

# Streaming Responses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chat_stream.go](chat_stream.go)
- [example_test.go](example_test.go)
- [stream.go](stream.go)
- [stream_test.go](stream_test.go)

</details>



## Purpose and Scope

This page documents the streaming response functionality in the go-openai library, which enables receiving partial responses from OpenAI's API as tokens are generated in real-time. Streaming is available for both Chat Completions and legacy Completions APIs.

For information about non-streaming text generation, see [Chat Completions API](#3.1) and [Legacy Completions API](#3.2). For error handling details, see [Error Handling](#6).

---

## Overview

Streaming responses use Server-Sent Events (SSE) to deliver tokens incrementally as the model generates them, rather than waiting for the complete response. This provides two key benefits:

- **Immediate feedback**: Users see responses appear progressively
- **Reduced perceived latency**: First tokens arrive quickly, improving user experience

The library implements streaming through a generic `streamReader[T]` infrastructure that handles SSE parsing, error detection, and response unmarshaling. Both `ChatCompletionStream` and `CompletionStream` embed specialized instances of this reader.

**Sources**: Diagram 4 from architecture overview, [README.md:73-124](), [README.md:159-206]()

---

## Stream Entry Points

### CreateChatCompletionStream

Creates a streaming chat completion request. This is the primary method for GPT-3.5-turbo, GPT-4, and newer models.

**Method signature**: `CreateChatCompletionStream(ctx context.Context, request ChatCompletionRequest) (*ChatCompletionStream, error)`

**Key behavior**:
- Automatically sets `request.Stream = true`
- Validates model compatibility via `checkEndpointSupportsModel()`
- Applies reasoning model validation via `ReasoningValidator`
- Returns `ErrChatCompletionInvalidModel` for unsupported models

**Sources**: [chat_stream.go:74-112]()

### CreateCompletionStream

Creates a streaming legacy completion request for GPT-3 models like `gpt-3.5-turbo-instruct` and `babbage-002`.

**Method signature**: `CreateCompletionStream(ctx context.Context, request CompletionRequest) (*CompletionStream, error)`

**Key behavior**:
- Automatically sets `request.Stream = true`
- Validates model compatibility via `checkEndpointSupportsModel()`
- Validates prompt type via `checkPromptType()`
- Returns `ErrCompletionUnsupportedModel` for unsupported models
- Returns `ErrCompletionRequestPromptTypeNotSupported` for invalid prompt types

**Sources**: [stream.go:21-55]()

---

## Stream Architecture

```mermaid
graph TB
    subgraph "Stream Type Hierarchy"
        streamReader["streamReader[T]<br/>Generic SSE parser<br/>Parameterized by response type"]
        
        ChatStream["ChatCompletionStream<br/>embeds streamReader[ChatCompletionStreamResponse]"]
        CompStream["CompletionStream<br/>embeds streamReader[CompletionResponse]"]
    end
    
    subgraph "Response Types"
        ChatResp["ChatCompletionStreamResponse<br/>ID, Choices[], Delta, Usage"]
        CompResp["CompletionResponse<br/>ID, Choices[], Text"]
    end
    
    subgraph "Core Methods"
        Recv["Recv()<br/>Read next chunk<br/>Returns io.EOF when done"]
        Close["Close()<br/>Release HTTP resources"]
    end
    
    streamReader --> ChatStream
    streamReader --> CompStream
    
    ChatStream --> ChatResp
    CompStream --> CompResp
    
    ChatStream --> Recv
    ChatStream --> Close
    CompStream --> Recv
    CompStream --> Close
    
    style streamReader fill:#f9f9f9
    style ChatStream fill:#f9f9f9
    style CompStream fill:#f9f9f9
```

**Sources**: [chat_stream.go:68-72](), [stream.go:13-15](), [chat_stream.go:53-66]()

| Stream Type | Response Type | Use Case |
|-------------|--------------|----------|
| `ChatCompletionStream` | `ChatCompletionStreamResponse` | GPT-3.5-turbo, GPT-4, O1, O3 models |
| `CompletionStream` | `CompletionResponse` | Legacy GPT-3 models (text-davinci-003, babbage-002) |

Both stream types provide identical APIs:
- `Recv()` - Read the next response chunk
- `Close()` - Clean up resources (should be called with `defer`)

**Sources**: [chat_stream.go:68-72](), [stream.go:13-15]()

---

## Stream Lifecycle

### Basic Usage Pattern

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "Client"
    participant Stream as "ChatCompletionStream"
    participant API as "OpenAI API"
    
    App->>Client: "CreateChatCompletionStream(ctx, request)"
    
    Client->>Client: "Set request.Stream = true"
    Client->>Client: "Validate model & constraints"
    Client->>API: "HTTP POST with streaming"
    
    API-->>Stream: "HTTP 200 + SSE stream"
    Client-->>App: "Return stream object"
    
    Note over App: "defer stream.Close()"
    
    loop "Read chunks"
        App->>Stream: "stream.Recv()"
        Stream->>Stream: "Parse SSE event"
        Stream->>Stream: "Unmarshal JSON"
        
        alt "Valid chunk"
            Stream-->>App: "ChatCompletionStreamResponse"
            App->>App: "Process chunk (e.g., print Delta.Content)"
        else "DONE marker"
            Stream-->>App: "io.EOF"
            Note over App: "Exit loop"
        else "Error"
            Stream-->>App: "Error (API/JSON/timeout)"
            Note over App: "Handle error"
        end
    end
    
    App->>Stream: "stream.Close()"
    Stream->>API: "Close HTTP connection"
```

**Sources**: [README.md:86-123](), [example_test.go:39-78]()

### Complete Code Flow

**Chat completion streaming example**:

```go
stream, err := client.CreateChatCompletionStream(ctx, openai.ChatCompletionRequest{
    Model:     openai.GPT3Dot5Turbo,
    MaxTokens: 20,
    Messages: []openai.ChatCompletionMessage{
        {
            Role:    openai.ChatMessageRoleUser,
            Content: "Lorem ipsum",
        },
    },
    Stream: true,  // Automatically set by CreateChatCompletionStream
})
if err != nil {
    // Handle creation error
    return
}
defer stream.Close()

for {
    response, err := stream.Recv()
    if errors.Is(err, io.EOF) {
        // Stream finished normally
        break
    }
    if err != nil {
        // Handle streaming error
        return
    }
    
    // Process the chunk
    fmt.Print(response.Choices[0].Delta.Content)
}
```

**Sources**: [README.md:86-123](), [example_test.go:39-78]()

### Request Preparation

When `CreateChatCompletionStream` or `CreateCompletionStream` is called:

1. **Stream flag set**: `request.Stream = true` is automatically applied
2. **Model validation**: Checks if the model supports streaming via `checkEndpointSupportsModel()`
3. **Constraint validation**: For chat completions, `ReasoningValidator` enforces O1/O3/O4/GPT-5 limitations
4. **HTTP request build**: Constructs POST request with `application/json` body
5. **Stream initialization**: Calls `sendRequestStream[T]()` which returns a `streamReader[T]`

**Sources**: [chat_stream.go:78-112](), [stream.go:21-55]()

---

## SSE Parsing and Stream Protocol

### Server-Sent Events Format

The OpenAI API streams responses using the SSE protocol. Each event has this structure:

```
event: message
data: {"id":"chatcmpl-123","object":"chat.completion.chunk","created":1694268190,...}

event: message  
data: {"id":"chatcmpl-123","object":"chat.completion.chunk","created":1694268190,...}

event: done
data: [DONE]
```

**Sources**: [stream_test.go:37-56]()

### Stream Parsing Flow

```mermaid
flowchart TD
    Start["stream.Recv() called"]
    
    ReadLine["Read line from bufio.Reader"]
    CheckEmpty{"Empty line?"}
    IncrementEmpty["Increment empty message counter"]
    CheckLimit{"Counter > 300?"}
    ReturnTooMany["Return ErrTooManyEmptyStreamMessages"]
    
    ParsePrefix{"Line starts with<br/>'data: '?"}
    CheckDone{"Data == '[DONE]'?"}
    ReturnEOF["Return io.EOF"]
    
    UnmarshalJSON["Unmarshal JSON into response type T"]
    CheckUnmarshalErr{"Unmarshal error?"}
    CheckAPIError{"Is APIError<br/>in response?"}
    ReturnAPIError["Return APIError"]
    ReturnJSON["Return JSON unmarshal error"]
    
    ResetCounter["Reset empty message counter to 0"]
    ReturnResponse["Return parsed response"]
    
    Start --> ReadLine
    ReadLine --> CheckEmpty
    
    CheckEmpty -->|Yes| IncrementEmpty
    IncrementEmpty --> CheckLimit
    CheckLimit -->|Yes| ReturnTooMany
    CheckLimit -->|No| ReadLine
    
    CheckEmpty -->|No| ParsePrefix
    ParsePrefix -->|Yes| CheckDone
    ParsePrefix -->|No| ReadLine
    
    CheckDone -->|Yes| ReturnEOF
    CheckDone -->|No| UnmarshalJSON
    
    UnmarshalJSON --> CheckUnmarshalErr
    CheckUnmarshalErr -->|Yes| CheckAPIError
    CheckAPIError -->|Yes| ReturnAPIError
    CheckAPIError -->|No| ReturnJSON
    
    CheckUnmarshalErr -->|No| ResetCounter
    ResetCounter --> ReturnResponse
```

**Key behaviors**:

- **Empty message tracking**: Counts consecutive empty lines to detect stalled connections
- **DONE marker detection**: `[DONE]` signals successful stream completion, returns `io.EOF`
- **JSON parsing**: Each `data:` line is unmarshaled into the response type
- **Error extraction**: API errors embedded in the stream are detected and returned

**Sources**: Architecture Diagram 4, [stream_test.go:37-56](), [stream_test.go:182-226]()

---

## Error Handling

### Error Types

| Error | When Raised | Recommended Action |
|-------|-------------|-------------------|
| `ErrChatCompletionInvalidModel` | Unsupported model for chat endpoint | Check model compatibility |
| `ErrCompletionUnsupportedModel` | Unsupported model for completion endpoint | Use chat completion or valid model |
| `ErrCompletionRequestPromptTypeNotSupported` | Invalid prompt type (e.g., array for non-supporting model) | Fix prompt format |
| `ErrTooManyEmptyStreamMessages` | >300 consecutive empty messages | Connection stalled; retry request |
| `APIError` | API returned error in stream | Check error details; may need retry |
| `json.SyntaxError` | Malformed JSON in stream | Connection issue; retry request |
| `io.EOF` | Normal stream completion | Expected; exit read loop |
| Context timeout/cancellation | Context expired or canceled | User-initiated or timeout |

**Sources**: [stream.go:9-11](), [stream_test.go:17-32](), [stream_test.go:106-149](), [stream_test.go:151-180](), [stream_test.go:182-226](), [stream_test.go:228-261](), [stream_test.go:263-303](), [stream_test.go:305-327]()

### Empty Message Protection

The library implements a safety mechanism to detect stalled connections:

```mermaid
stateDiagram-v2
    [*] --> Reading
    Reading --> EmptyReceived: "Empty line"
    EmptyReceived --> CountCheck: "Increment counter"
    CountCheck --> Reading: "Counter <= 300"
    CountCheck --> Error: "Counter > 300"
    Reading --> ValidData: "Valid data line"
    ValidData --> ResetCounter: "Reset to 0"
    ResetCounter --> Reading
    Error --> [*]: "Return ErrTooManyEmptyStreamMessages"
```

If more than 300 consecutive empty messages are received, the stream returns `ErrTooManyEmptyStreamMessages`. This prevents infinite loops on broken connections.

**Sources**: [stream_test.go:182-226]()

### Error Detection in Stream

#### Pre-request validation errors

```go
stream, err := client.CreateChatCompletionStream(ctx, request)
if err != nil {
    // Errors here include:
    // - ErrChatCompletionInvalidModel
    // - ErrReasoningModelMaxTokensDeprecated
    // - ErrReasoningModelLimitationsLogprobs
    // - HTTP client errors
    return
}
```

**Sources**: [chat_stream.go:78-112](), [stream_test.go:17-32]()

#### Stream reading errors

```go
for {
    response, err := stream.Recv()
    if errors.Is(err, io.EOF) {
        // Normal completion
        break
    }
    if err != nil {
        var apiErr *openai.APIError
        if errors.As(err, &apiErr) {
            // API-level error (auth, rate limit, etc.)
            log.Printf("API error: %v", apiErr)
        }
        var syntaxErr *json.SyntaxError
        if errors.As(err, &syntaxErr) {
            // Malformed JSON in stream
            log.Printf("JSON parse error: %v", syntaxErr)
        }
        if errors.Is(err, openai.ErrTooManyEmptyStreamMessages) {
            // Connection stalled
            log.Printf("Stream stalled: %v", err)
        }
        return
    }
    // Process response...
}
```

**Sources**: [stream_test.go:106-149](), [stream_test.go:263-303](), [README.md:109-123]()

---

## Response Structures

### ChatCompletionStreamResponse

Streaming chat responses contain incremental deltas rather than complete messages:

| Field | Type | Description |
|-------|------|-------------|
| `ID` | `string` | Unique completion ID |
| `Object` | `string` | Always "chat.completion.chunk" |
| `Created` | `int64` | Unix timestamp |
| `Model` | `string` | Model used |
| `Choices` | `[]ChatCompletionStreamChoice` | Array of completion choices |
| `SystemFingerprint` | `string` | Model version fingerprint |
| `Usage` | `*Usage` | Token usage (only in last chunk if `stream_options.include_usage` set) |

**Sources**: [chat_stream.go:53-66]()

### ChatCompletionStreamChoice

Each choice contains a delta with incremental content:

| Field | Type | Description |
|-------|------|-------------|
| `Index` | `int` | Choice index (usually 0) |
| `Delta` | `ChatCompletionStreamChoiceDelta` | Incremental content |
| `Logprobs` | `*ChatCompletionStreamChoiceLogprobs` | Token log probabilities |
| `FinishReason` | `FinishReason` | Reason for completion (in final chunk) |

**Sources**: [chat_stream.go:40-46]()

### ChatCompletionStreamChoiceDelta

The delta contains the incremental additions to the response:

| Field | Type | Description |
|-------|------|-------------|
| `Content` | `string` | Text content being generated |
| `Role` | `string` | Message role (only in first chunk) |
| `FunctionCall` | `*FunctionCall` | Function call details (deprecated) |
| `ToolCalls` | `[]ToolCall` | Tool call increments |
| `Refusal` | `string` | Refusal message if applicable |
| `ReasoningContent` | `string` | Reasoning content (deepseek-reasoner) |

**Sources**: [chat_stream.go:8-20]()

### CompletionResponse

Legacy completions stream full `CompletionResponse` objects with incremental text in `Choices[].Text`.

**Sources**: [stream.go:13-15]()

---

## Advanced Usage

### Including Token Usage

To receive token usage statistics in the final stream chunk:

```go
request := openai.ChatCompletionRequest{
    Model: openai.GPT4,
    Messages: []openai.ChatCompletionMessage{
        {Role: openai.ChatMessageRoleUser, Content: "Hello"},
    },
    StreamOptions: &openai.StreamOptions{
        IncludeUsage: true,
    },
}

stream, err := client.CreateChatCompletionStream(ctx, request)
// ...

for {
    response, err := stream.Recv()
    if errors.Is(err, io.EOF) {
        break
    }
    if err != nil {
        return err
    }
    
    if response.Usage != nil {
        // Final chunk with usage stats
        fmt.Printf("Tokens used: %d\n", response.Usage.TotalTokens)
    }
}
```

The `Usage` field is `nil` in all chunks except the last one.

**Sources**: [chat_stream.go:62-65]()

### Handling Tool Calls in Streams

When using function/tool calling, tool calls arrive incrementally:

```go
toolCallsAccumulator := make(map[int]*openai.ToolCall)

for {
    response, err := stream.Recv()
    if errors.Is(err, io.EOF) {
        break
    }
    if err != nil {
        return err
    }
    
    for _, choice := range response.Choices {
        for _, toolCall := range choice.Delta.ToolCalls {
            if existing, ok := toolCallsAccumulator[toolCall.Index]; ok {
                // Append to existing tool call
                existing.Function.Arguments += toolCall.Function.Arguments
            } else {
                // New tool call
                toolCallsAccumulator[toolCall.Index] = &toolCall
            }
        }
    }
}

// toolCallsAccumulator now contains complete tool calls
```

Tool call JSON arguments arrive incrementally and must be accumulated before parsing.

**Sources**: [chat_stream.go:8-20]()

### Context Cancellation

Streams respect context cancellation:

```go
ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
defer cancel()

stream, err := client.CreateChatCompletionStream(ctx, request)
if err != nil {
    return err
}
defer stream.Close()

for {
    response, err := stream.Recv()
    if err != nil {
        if errors.Is(err, context.DeadlineExceeded) {
            log.Println("Stream timed out")
        } else if errors.Is(err, context.Canceled) {
            log.Println("Stream canceled by user")
        }
        return err
    }
    // Process response...
}
```

**Sources**: [stream_test.go:305-327]()

---

## Comparison: Streaming vs Non-Streaming

| Aspect | Streaming | Non-Streaming |
|--------|-----------|---------------|
| **Response timing** | Incremental (tokens arrive as generated) | Complete (all tokens at once) |
| **User experience** | Immediate feedback | Wait for full response |
| **API method** | `CreateChatCompletionStream()` / `CreateCompletionStream()` | `CreateChatCompletion()` / `CreateCompletion()` |
| **Response type** | `*ChatCompletionStreamResponse` (multiple) | `ChatCompletionResponse` (single) |
| **Error handling** | Per-chunk + stream-specific errors | Single request/response |
| **Resource cleanup** | Must call `stream.Close()` | Automatic |
| **Tool call handling** | Manual accumulation required | Complete in response |
| **Best for** | Interactive UIs, long responses | Batch processing, short responses |

**Sources**: [README.md:23-56]() (non-streaming), [README.md:73-124]() (streaming)

---

## Implementation Notes

### Generic Stream Reader

Both stream types embed `streamReader[T]`, a generic type that handles:
- Buffered reading via `bufio.Reader`
- SSE event parsing
- JSON unmarshaling into type `T`
- Error detection and propagation
- Empty message counting

This design allows code reuse between chat and completion streaming while maintaining type safety.

**Sources**: [chat_stream.go:68-72](), [stream.go:13-15](), Architecture Diagram 4

### HTTP Connection Management

The stream maintains an open HTTP connection until:
- The `[DONE]` marker is received
- An error occurs
- `Close()` is called
- The context is canceled

Always call `defer stream.Close()` to ensure proper resource cleanup, even if errors occur during reading.

**Sources**: [example_test.go:60](), [README.md:106]()

### Testing Streams

The test suite includes comprehensive streaming tests:
- Normal operation with multiple chunks
- API error responses
- Rate limiting errors  
- Too many empty messages
- Unexpected termination
- Broken JSON
- Context timeouts

**Sources**: [stream_test.go:34-327]()

---

# Page: Model-Specific Constraints

# Model-Specific Constraints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat.go](chat.go)
- [chat_test.go](chat_test.go)
- [completion_test.go](completion_test.go)
- [reasoning_validator.go](reasoning_validator.go)

</details>



This document describes the validation rules and constraints that apply to specific AI model families in the go-openai library. It focuses on the `ReasoningValidator` system that enforces parameter restrictions for reasoning models (O1, O3, O4, and GPT-5 series).

For information about general error handling across all API endpoints, see [Error Handling](#6). For details about how chat completions work with these models, see [Chat Completions API](#3.1).

## Overview

The go-openai library enforces model-specific constraints to ensure compatibility with OpenAI's API requirements. Certain advanced reasoning models have strict parameter limitations that differ from standard chat models. The library validates these constraints **before** making HTTP requests, providing immediate feedback to developers.

### Affected Model Families

The following model families have special constraints enforced by the `ReasoningValidator`:

| Model Family | Model Prefix | Primary Use Case |
|--------------|--------------|------------------|
| O1 Series | `o1-*` | Advanced reasoning tasks with extended thinking time |
| O3 Series | `o3-*` | Next-generation reasoning models |
| O4 Series | `o4-*` | Future reasoning model series |
| GPT-5 Series | `gpt-5*` | Next-generation language models with reasoning capabilities |

Sources: [reasoning_validator.go:41-48]()

## ReasoningValidator Architecture

```mermaid
graph TB
    subgraph "Request Flow"
        User["Application Code"]
        ChatReq["ChatCompletionRequest"]
    end
    
    subgraph "Validation Layer"
        CreateChatCompletion["CreateChatCompletion()<br/>chat.go:466"]
        CheckEndpoint["checkEndpointSupportsModel()"]
        ReasoningValidator["ReasoningValidator.Validate()<br/>reasoning_validator.go:40"]
        ValidateParams["validateReasoningModelParams()<br/>reasoning_validator.go:58"]
    end
    
    subgraph "Validation Checks"
        CheckPrefix["Check model prefix:<br/>o1, o3, o4, gpt-5"]
        CheckMaxTokens["MaxTokens > 0?"]
        CheckLogProbs["LogProbs == true?"]
        CheckTemp["Temperature != 1?"]
        CheckTopP["TopP != 1?"]
        CheckN["N != 1?"]
        CheckPenalties["PresencePenalty > 0?<br/>FrequencyPenalty > 0?"]
    end
    
    subgraph "Error Types"
        ErrMaxTokens["ErrReasoningModelMaxTokensDeprecated"]
        ErrLogProbs["ErrReasoningModelLimitationsLogprobs"]
        ErrOther["ErrReasoningModelLimitationsOther"]
        Success["Proceed to HTTP request"]
    end
    
    User --> ChatReq
    ChatReq --> CreateChatCompletion
    CreateChatCompletion --> CheckEndpoint
    CheckEndpoint --> ReasoningValidator
    ReasoningValidator --> CheckPrefix
    
    CheckPrefix -->|"Matches"| ValidateParams
    CheckPrefix -->|"No match"| Success
    
    ValidateParams --> CheckMaxTokens
    CheckMaxTokens -->|"Yes"| ErrMaxTokens
    CheckMaxTokens -->|"No"| CheckLogProbs
    
    CheckLogProbs -->|"Yes"| ErrLogProbs
    CheckLogProbs -->|"No"| CheckTemp
    
    CheckTemp -->|"Yes"| ErrOther
    CheckTemp -->|"No"| CheckTopP
    
    CheckTopP -->|"Yes"| ErrOther
    CheckTopP -->|"No"| CheckN
    
    CheckN -->|"Yes"| ErrOther
    CheckN -->|"No"| CheckPenalties
    
    CheckPenalties -->|"Yes"| ErrOther
    CheckPenalties -->|"No"| Success
    
    style ReasoningValidator fill:#e1f5ff
    style ErrMaxTokens fill:#ffcccc
    style ErrLogProbs fill:#ffcccc
    style ErrOther fill:#ffcccc
```

**Validation Flow for Reasoning Models**

The `ReasoningValidator` is instantiated and invoked during the `CreateChatCompletion` method execution. It applies a series of checks to ensure the request parameters comply with reasoning model limitations.

Sources: [chat.go:481-484](), [reasoning_validator.go:31-82]()

## Parameter Constraints

### Deprecated: MaxTokens

The `MaxTokens` field in `ChatCompletionRequest` is **deprecated** for reasoning models. Instead, use `MaxCompletionTokens`.

```mermaid
graph LR
    subgraph "Request Structure"
        ChatCompletionRequest
    end
    
    subgraph "Token Limit Fields"
        MaxTokens["MaxTokens (int)<br/>Deprecated for O1/O3/O4/GPT-5"]
        MaxCompletionTokens["MaxCompletionTokens (int)<br/>Recommended for all models"]
    end
    
    subgraph "Validation Result"
        Error["ErrReasoningModelMaxTokensDeprecated"]
        Success["Validation passes"]
    end
    
    ChatCompletionRequest --> MaxTokens
    ChatCompletionRequest --> MaxCompletionTokens
    
    MaxTokens -->|"Value > 0<br/>O1/O3/O4/GPT-5"| Error
    MaxTokens -->|"Value = 0"| Success
    MaxCompletionTokens --> Success
```

**Token Limit Field Usage**

The validation logic checks: `if request.MaxTokens > 0 { return ErrReasoningModelMaxTokensDeprecated }` for reasoning models.

**Example: Correct Usage**

```go
request := openai.ChatCompletionRequest{
    Model:               openai.O1Preview,
    MaxCompletionTokens: 1000,  // ✓ Correct
    // MaxTokens: 1000,         // ✗ Would trigger error
    Messages: []openai.ChatCompletionMessage{
        {
            Role:    openai.ChatMessageRoleUser,
            Content: "Solve this problem...",
        },
    },
}
```

Sources: [chat.go:266-273](), [reasoning_validator.go:59-61](), [chat_test.go:62-76]()

### Beta Limitations

Reasoning models have several **fixed parameters** that cannot be modified. These limitations reflect the models' optimized reasoning approach.

#### LogProbs Not Supported

The `LogProbs` field must be `false` (default) for reasoning models. These models do not return token-level probability information.

```go
// ✗ Invalid for O1/O3/O4/GPT-5
request := openai.ChatCompletionRequest{
    Model:    openai.O1Mini,
    LogProbs: true,  // Triggers ErrReasoningModelLimitationsLogprobs
}
```

Sources: [reasoning_validator.go:62-64](), [chat_test.go:100-108]()

#### Fixed Sampling Parameters

The following parameters are **fixed at specific values** and cannot be changed:

| Parameter | Fixed Value | Purpose |
|-----------|-------------|---------|
| `Temperature` | `1` | Controls randomness; reasoning models use deterministic sampling |
| `TopP` | `1` | Nucleus sampling threshold; disabled for reasoning models |
| `N` | `1` | Number of completions; reasoning models generate one response |
| `PresencePenalty` | `0` | Token presence penalty; not applicable to reasoning |
| `FrequencyPenalty` | `0` | Token frequency penalty; not applicable to reasoning |

The validator returns `ErrReasoningModelLimitationsOther` if any of these parameters deviate from their fixed values (or are explicitly set to non-default values).

**Validation Logic:**

```go
// From reasoning_validator.go:65-79
if request.Temperature > 0 && request.Temperature != 1 {
    return ErrReasoningModelLimitationsOther
}
if request.TopP > 0 && request.TopP != 1 {
    return ErrReasoningModelLimitationsOther
}
if request.N > 0 && request.N != 1 {
    return ErrReasoningModelLimitationsOther
}
if request.PresencePenalty > 0 {
    return ErrReasoningModelLimitationsOther
}
if request.FrequencyPenalty > 0 {
    return ErrReasoningModelLimitationsOther
}
```

Sources: [reasoning_validator.go:65-79](), [chat_test.go:110-196]()

## Error Types

The library defines three specific error types for reasoning model validation failures:

```mermaid
graph TB
    subgraph "Error Hierarchy"
        Base["Validation Errors"]
        
        MaxTokensErr["ErrReasoningModelMaxTokensDeprecated"]
        LogProbsErr["ErrReasoningModelLimitationsLogprobs"]
        OtherErr["ErrReasoningModelLimitationsOther"]
    end
    
    subgraph "Error Messages"
        MaxTokensMsg["'this model is not supported MaxTokens,<br/>please use MaxCompletionTokens'"]
        LogProbsMsg["'this model has beta-limitations,<br/>logprobs not supported'"]
        OtherMsg["'this model has beta-limitations,<br/>temperature, top_p and n are fixed at 1,<br/>while presence_penalty and frequency_penalty<br/>are fixed at 0'"]
    end
    
    Base --> MaxTokensErr
    Base --> LogProbsErr
    Base --> OtherErr
    
    MaxTokensErr -.->|"Message"| MaxTokensMsg
    LogProbsErr -.->|"Message"| LogProbsMsg
    OtherErr -.->|"Message"| OtherMsg
```

**Reasoning Model Error Types**

### ErrReasoningModelMaxTokensDeprecated

Returned when `MaxTokens` is used instead of `MaxCompletionTokens` for reasoning models.

**Declaration:** [reasoning_validator.go:26]()

### ErrReasoningModelLimitationsLogprobs

Returned when `LogProbs` is set to `true` for reasoning models.

**Declaration:** [reasoning_validator.go:27]()

### ErrReasoningModelLimitationsOther

Returned when any of the fixed sampling parameters (`Temperature`, `TopP`, `N`, `PresencePenalty`, `FrequencyPenalty`) have non-default values.

**Declaration:** [reasoning_validator.go:28]()

### Deprecated Error Names

The library also defines deprecated error names for backward compatibility:

- `ErrO1MaxTokensDeprecated` → Use `ErrReasoningModelMaxTokensDeprecated` instead
- `ErrO1BetaLimitationsLogprobs` → Use `ErrReasoningModelLimitationsLogprobs` instead
- `ErrO1BetaLimitationsOther` → Use `ErrReasoningModelLimitationsOther` instead

Sources: [reasoning_validator.go:8-29]()

## Model Support by Endpoint

Different models are supported by different API endpoints. The library validates that the correct endpoint is used for each model family.

### Chat Completions Endpoint

The following reasoning models are **only** supported via the `/chat/completions` endpoint:

| Model Constant | Model String | Status |
|----------------|--------------|--------|
| `O1Preview` | `o1-preview` | Supported |
| `O1Mini` | `o1-mini` | Supported |
| `O3Mini` | `o3-mini` | Supported |
| `O3` | `o3` | Supported |
| `O4Mini` | `o4-mini` | Supported |
| `GPT5` | `gpt-5` | Supported |
| `GPT5Mini` | `gpt-5-mini` | Supported |
| `GPT5Nano` | `gpt-5-nano` | Supported |
| `GPT5ChatLatest` | `gpt-5-chat-latest` | Supported |

Sources: [chat_test.go:500-532]()

### Completions Endpoint (Legacy)

Reasoning models are **not supported** by the legacy `/completions` endpoint. Attempting to use these models returns `ErrCompletionUnsupportedModel`.

**Unsupported Models:**
- All O1 series models ([completion_test.go:222-237]())
- All O3 series models ([completion_test.go:36-52]())
- All O4 series models ([completion_test.go:54-70]())
- All GPT-5 series models ([completion_test.go:304-331]())
- GPT-4o series models ([completion_test.go:272-302]())
- GPT-4.1/4.5 series models ([completion_test.go:239-270]())

```mermaid
graph TB
    subgraph "Model Categories"
        LegacyModels["Legacy Models<br/>GPT-3, Ada, Babbage, etc."]
        ChatModels["Standard Chat Models<br/>GPT-3.5-turbo, GPT-4, etc."]
        ReasoningModels["Reasoning Models<br/>O1, O3, O4, GPT-5"]
    end
    
    subgraph "API Endpoints"
        CompletionEndpoint["/completions<br/>CreateCompletion()"]
        ChatEndpoint["/chat/completions<br/>CreateChatCompletion()"]
    end
    
    subgraph "Validation Errors"
        ErrUnsupported["ErrCompletionUnsupportedModel"]
        ErrInvalid["ErrChatCompletionInvalidModel"]
    end
    
    LegacyModels -->|"Supported"| CompletionEndpoint
    ChatModels --> ErrUnsupported
    ReasoningModels --> ErrUnsupported
    
    LegacyModels -->|"Supported"| ChatEndpoint
    ChatModels -->|"Supported"| ChatEndpoint
    ReasoningModels -->|"Supported<br/>with constraints"| ChatEndpoint
    
    CompletionEndpoint -.->|"If wrong model"| ErrUnsupported
    ChatEndpoint -.->|"If wrong model"| ErrInvalid
```

**Endpoint Compatibility Matrix**

Sources: [completion_test.go:19-331](), [chat.go:476-478]()

## Validation Integration

The validation process is integrated into the request lifecycle at the client level:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "Client"
    participant Validator as "ReasoningValidator"
    participant HTTP as "HTTP Layer"
    participant API as "OpenAI API"
    
    App->>Client: CreateChatCompletion(request)
    Client->>Client: Check request.Stream == false
    Client->>Client: checkEndpointSupportsModel()
    
    Client->>Validator: NewReasoningValidator()
    activate Validator
    Client->>Validator: Validate(request)
    
    Validator->>Validator: Check model prefix
    
    alt Model is O1/O3/O4/GPT-5
        Validator->>Validator: validateReasoningModelParams()
        
        alt MaxTokens > 0
            Validator-->>Client: ErrReasoningModelMaxTokensDeprecated
            Client-->>App: Error
        else LogProbs == true
            Validator-->>Client: ErrReasoningModelLimitationsLogprobs
            Client-->>App: Error
        else Fixed params violated
            Validator-->>Client: ErrReasoningModelLimitationsOther
            Client-->>App: Error
        else All checks pass
            Validator-->>Client: nil
            deactivate Validator
            Client->>HTTP: newRequest()
            HTTP->>API: POST /chat/completions
            API-->>HTTP: Response
            HTTP-->>Client: ChatCompletionResponse
            Client-->>App: Response
        end
    else Model is not reasoning model
        Validator-->>Client: nil (skip validation)
        deactivate Validator
        Client->>HTTP: newRequest()
        HTTP->>API: POST /chat/completions
        API-->>HTTP: Response
        HTTP-->>Client: ChatCompletionResponse
        Client-->>App: Response
    end
```

**Request Validation Sequence**

The validator is instantiated for **every** `CreateChatCompletion` call, but validation logic only applies when the model matches one of the reasoning model prefixes.

Sources: [chat.go:466-498](), [reasoning_validator.go:40-82]()

## Testing

The library includes comprehensive test coverage for reasoning model constraints:

### Test Coverage by Model Family

| Test File | Model Family | Tests |
|-----------|--------------|-------|
| [chat_test.go:55-92]() | O1 Series | MaxTokens deprecation |
| [chat_test.go:94-212]() | O1 Series | Beta limitations (LogProbs, Temperature, TopP, N, penalties) |
| [chat_test.go:214-332]() | O3 Series | All constraints |
| [chat_test.go:334-452]() | GPT-5 Series | All constraints |
| [completion_test.go:222-331]() | All Reasoning Models | Endpoint incompatibility |

Each test verifies that the appropriate error is returned when constraints are violated and that valid requests pass validation successfully.

Sources: [chat_test.go:55-452](), [completion_test.go:19-331]()

## Usage Examples

### Valid Reasoning Model Request

```go
client := openai.NewClient(apiKey)

request := openai.ChatCompletionRequest{
    Model:               openai.O1Preview,
    MaxCompletionTokens: 2000,
    Messages: []openai.ChatCompletionMessage{
        {
            Role:    openai.ChatMessageRoleUser,
            Content: "Explain quantum entanglement",
        },
    },
    // All constrained parameters use default values:
    // Temperature: 0 (treated as default 1)
    // TopP: 0 (treated as default 1)
    // N: 0 (treated as default 1)
    // PresencePenalty: 0
    // FrequencyPenalty: 0
    // LogProbs: false
}

response, err := client.CreateChatCompletion(context.Background(), request)
if err != nil {
    // Handle error
}
```

### Handling Validation Errors

```go
response, err := client.CreateChatCompletion(ctx, request)
if err != nil {
    switch {
    case errors.Is(err, openai.ErrReasoningModelMaxTokensDeprecated):
        // Update request to use MaxCompletionTokens
        request.MaxCompletionTokens = request.MaxTokens
        request.MaxTokens = 0
        // Retry
        
    case errors.Is(err, openai.ErrReasoningModelLimitationsLogprobs):
        // Remove LogProbs requirement
        request.LogProbs = false
        // Retry
        
    case errors.Is(err, openai.ErrReasoningModelLimitationsOther):
        // Reset sampling parameters to defaults
        request.Temperature = 0
        request.TopP = 0
        request.N = 0
        request.PresencePenalty = 0
        request.FrequencyPenalty = 0
        // Retry
        
    default:
        // Handle other errors
    }
}
```

Sources: [chat_test.go:500-549]()

---

# Page: Additional APIs

# Additional APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embeddings.go](embeddings.go)
- [embeddings_test.go](embeddings_test.go)
- [image.go](image.go)
- [moderation.go](moderation.go)
- [moderation_test.go](moderation_test.go)

</details>



This document covers the specialized APIs provided by the go-openai library beyond the core text generation capabilities. These APIs enable vector embeddings, image generation and manipulation, audio processing, and content moderation.

For information about text generation APIs, see [Core Text Generation APIs](#3). For advanced features like function calling and assistants, see [Advanced Features](#5).

## Overview

The go-openai library provides four main categories of additional APIs that extend beyond text generation:

```mermaid
graph TB
    subgraph "Additional APIs"
        Embed["CreateEmbeddings()<br/>EmbeddingRequest"]
        Image["CreateImage()<br/>CreateEditImage()<br/>CreateVariImage()"]
        Audio["CreateTranscription()<br/>CreateTranslation()"]
        Mod["Moderations()<br/>ModerationRequest"]
    end
    
    subgraph "Core Client"
        Client["openai.Client"]
    end
    
    subgraph "Data Structures"
        EmbedReq["EmbeddingRequest<br/>EmbeddingRequestStrings<br/>EmbeddingRequestTokens"]
        EmbedResp["EmbeddingResponse<br/>Embedding[]"]
        
        ImgReq["ImageRequest<br/>ImageEditRequest<br/>ImageVariRequest"]
        ImgResp["ImageResponse<br/>ImageResponseDataInner[]"]
        
        AudioReq["AudioRequest<br/>FilePath/Reader"]
        AudioResp["AudioResponse<br/>Segments/Words"]
        
        ModReq["ModerationRequest<br/>Input/Model"]
        ModResp["ModerationResponse<br/>ResultCategories"]
    end
    
    Client --> Embed
    Client --> Image
    Client --> Audio
    Client --> Mod
    
    Embed --> EmbedReq
    Embed --> EmbedResp
    Image --> ImgReq
    Image --> ImgResp
    Audio --> AudioReq
    Audio --> AudioResp
    Mod --> ModReq
    Mod --> ModResp
```

**Sources:** [embeddings.go:1-267](), [image.go:1-289](), [audio.go:1-234](), [moderation.go:1-107]()

## API Request Flow

All additional APIs follow a consistent pattern through the `openai.Client`:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "openai.Client"
    participant HTTP as "HTTP Layer"
    participant API as "OpenAI API"
    
    App->>Client: "CreateEmbeddings(ctx, EmbeddingRequest)"
    Client->>Client: "conv.Convert()"
    Client->>HTTP: "newRequest(POST, /embeddings)"
    HTTP->>API: "POST with JSON/multipart body"
    API->>HTTP: "Response JSON"
    HTTP->>Client: "Parse response struct"
    Client->>App: "Return typed response"
    
    Note over Client,API: "Similar flow for:<br/>- CreateImage()<br/>- CreateTranscription()<br/>- Moderations()"
```

**Sources:** [embeddings.go:239-267](), [image.go:119-133](), [audio.go:96-147](), [moderation.go:90-107]()

## Embeddings API

The embeddings API converts text into high-dimensional vector representations for semantic similarity tasks.

### Key Components

| Component | Purpose | File Location |
|-----------|---------|---------------|
| `EmbeddingRequest` | Generic request structure | [embeddings.go:155-163]() |
| `EmbeddingRequestStrings` | String input variant | [embeddings.go:169-190]() |
| `EmbeddingRequestTokens` | Token input variant | [embeddings.go:202-222]() |
| `CreateEmbeddings()` | Main API method | [embeddings.go:239-267]() |

### Supported Models

The library defines embedding models as constants:

```go
// Current models
AdaEmbeddingV2  = "text-embedding-ada-002"
SmallEmbedding3 = "text-embedding-3-small"  
LargeEmbedding3 = "text-embedding-3-large"
```

**Sources:** [embeddings.go:37-40]()

### Request Types

The API supports multiple input formats through the `EmbeddingRequestConverter` interface:

- **String inputs**: `EmbeddingRequestStrings` for text arrays
- **Token inputs**: `EmbeddingRequestTokens` for pre-tokenized input  
- **Base64 encoding**: `EmbeddingEncodingFormatBase64` for compact responses

**Sources:** [embeddings.go:140-143](), [embeddings.go:169-222]()

## Image Generation API

The image API supports three operations: generation, editing, and variations using DALL-E and GPT-Image models.

### API Methods

```mermaid
graph LR
    subgraph "Image API Methods"
        Create["CreateImage()<br/>ImageRequest"]
        Edit["CreateEditImage()<br/>ImageEditRequest"]  
        Vary["CreateVariImage()<br/>ImageVariRequest"]
    end
    
    subgraph "Models"
        DallE2["dall-e-2"]
        DallE3["dall-e-3"] 
        GPTImg["gpt-image-1"]
    end
    
    subgraph "Parameters"  
        Size["Size: 256x256 to 1792x1024"]
        Quality["Quality: standard/hd/high/medium/low"]
        Style["Style: vivid/natural"]
        Format["ResponseFormat: url/b64_json"]
    end
    
    Create --> DallE2
    Create --> DallE3
    Create --> GPTImg
    Edit --> DallE2
    Vary --> DallE2
    
    Create --> Size
    Create --> Quality  
    Create --> Style
    Create --> Format
```

**Sources:** [image.go:32-70](), [image.go:119-133](), [image.go:174-231](), [image.go:246-289]()

### File Handling

Image editing and variation operations use multipart form uploads:

- `WrapReader()` utility for `io.Reader` with metadata
- Automatic form building via `createFormBuilder()`
- Support for mask images in editing operations

**Sources:** [image.go:135-158](), [image.go:175-231]()

## Audio Processing API

The audio API provides transcription and translation capabilities using the Whisper model.

### Core Methods

| Method | Purpose | Endpoint |
|--------|---------|----------|
| `CreateTranscription()` | Convert audio to text | `/audio/transcriptions` |
| `CreateTranslation()` | Translate audio to English | `/audio/translations` |

**Sources:** [audio.go:96-109]()

### Request Configuration

```go
type AudioRequest struct {
    Model    string                              // "whisper-1"
    FilePath string                              // File system path
    Reader   io.Reader                           // Alternative to FilePath
    Format   AudioResponseFormat                 // json/text/srt/vtt
    TimestampGranularities []TranscriptionTimestampGranularity
}
```

### Response Formats

The API supports multiple output formats controlled by `AudioResponseFormat`:
- `AudioResponseFormatJSON`: Structured response with metadata
- `AudioResponseFormatText`: Plain text output
- `AudioResponseFormatSRT`: Subtitle format
- `AudioResponseFormatVTT`: WebVTT format

**Sources:** [audio.go:20-28](), [audio.go:37-52](), [audio.go:150-152]()

## Content Moderation API

The moderation API analyzes text for policy violations across multiple categories.

### Moderation Models

```go
const (
    ModerationOmniLatest   = "omni-moderation-latest"
    ModerationOmni20240926 = "omni-moderation-2024-09-26"  
    ModerationTextStable   = "text-moderation-stable"
    ModerationTextLatest   = "text-moderation-latest"
)
```

**Sources:** [moderation.go:17-23]()

### Response Structure

```mermaid
graph TB
    subgraph "ModerationResponse"
        ID["ID: string"]
        Model["Model: string"] 
        Results["Results: []Result"]
    end
    
    subgraph "Result"
        Categories["Categories: ResultCategories"]
        CategoryScores["CategoryScores: ResultCategoryScores"]
        Flagged["Flagged: bool"]
    end
    
    subgraph "Categories/Scores"
        Hate["Hate/HateThreatening"]
        Harassment["Harassment/HarassmentThreatening"]
        SelfHarm["SelfHarm/SelfHarmIntent/SelfHarmInstructions"]
        Sexual["Sexual/SexualMinors"]
        Violence["Violence/ViolenceGraphic"]
    end
    
    Results --> Categories
    Results --> CategoryScores
    Results --> Flagged
    
    Categories --> Hate
    Categories --> Harassment  
    Categories --> SelfHarm
    Categories --> Sexual
    Categories --> Violence
```

**Sources:** [moderation.go:42-77](), [moderation.go:79-86]()

## Common Integration Patterns

### Error Handling

All additional APIs integrate with the library's standard error handling:

```go
response, err := client.CreateEmbeddings(ctx, request)
if err != nil {
    // Handle APIError, RequestError types
}
```

### Context Support

All methods accept `context.Context` for cancellation and timeouts:

```go
ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
defer cancel()
response, err := client.CreateImage(ctx, imageRequest)
```

### Provider Compatibility

These APIs work with configured providers through `ClientConfig`:
- **OpenAI**: Full feature support
- **Azure**: Model mapping and endpoint adaptation  
- **Anthropic**: Limited compatibility

**Sources:** [embeddings.go:244-267](), [image.go:119-133](), [audio.go:112-147](), [moderation.go:90-107]()

---

# Page: Embeddings API

# Embeddings API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [embeddings.go](embeddings.go)
- [embeddings_test.go](embeddings_test.go)
- [example_test.go](example_test.go)

</details>



## Purpose and Scope

This document covers the Embeddings API implementation in the go-openai library, which generates vector representations of text inputs. Embeddings are dense numerical representations that capture semantic meaning, enabling similarity comparisons and vector-based operations for machine learning applications.

For information about text generation using these embeddings in context, see Chat Completions API [3.1](#3.1). For general client configuration including Azure OpenAI embeddings endpoints, see Client Configuration [2.1](#2.1).

---

## Overview

The Embeddings API transforms text (or pre-tokenized text) into high-dimensional vectors that encode semantic meaning. The library provides type-safe request/response structures, multiple input formats, and utility methods for vector operations.

**Key capabilities:**
- Generate embeddings from strings or token arrays
- Support for multiple encoding formats (float32 arrays or base64-encoded binary)
- Built-in dot product calculation for similarity scoring
- Dimension reduction support for `text-embedding-3` models
- Extensible request structure with `ExtraBody` for provider-specific parameters

Sources: [embeddings.go:43-48](), [README.md:547-599]()

---

## Type System Architecture

### Request and Response Type Hierarchy

```mermaid
graph TB
    subgraph "Request Types"
        Converter["EmbeddingRequestConverter<br/>(interface)"]
        BaseReq["EmbeddingRequest<br/>Input: any<br/>Model, User, EncodingFormat<br/>Dimensions, ExtraBody"]
        StringReq["EmbeddingRequestStrings<br/>Input: []string"]
        TokenReq["EmbeddingRequestTokens<br/>Input: [][]int"]
    end
    
    subgraph "Response Types"
        BaseResp["EmbeddingResponse<br/>Object, Data, Model, Usage"]
        Base64Resp["EmbeddingResponseBase64<br/>Object, Data, Model, Usage"]
        EmbedObj["Embedding<br/>Object, Embedding []float32, Index"]
        Base64Obj["Base64Embedding<br/>Object, Embedding base64String, Index"]
    end
    
    subgraph "Core API"
        CreateAPI["Client.CreateEmbeddings()"]
    end
    
    Converter -.->|"Convert()"| BaseReq
    StringReq -->|"implements"| Converter
    TokenReq -->|"implements"| Converter
    BaseReq -->|"implements"| Converter
    
    CreateAPI -->|"accepts"| Converter
    CreateAPI -->|"returns"| BaseResp
    CreateAPI -.->|"internal"| Base64Resp
    
    BaseResp -->|"contains"| EmbedObj
    Base64Resp -->|"contains"| Base64Obj
    Base64Resp -.->|"ToEmbeddingResponse()"| BaseResp
    
    EmbedObj -->|"DotProduct()"| EmbedObj
```

**Type relationships:**
- All request types implement `EmbeddingRequestConverter` with a `Convert()` method returning `EmbeddingRequest`
- `EmbeddingResponse` and `EmbeddingResponseBase64` are parallel response structures for different encoding formats
- `Embedding.DotProduct()` enables direct similarity calculations between embedding vectors

Sources: [embeddings.go:141-244](), [embeddings.go:49-139]()

---

## Supported Models

### Current Models

| Constant | Model Name | Dimensions | Use Case |
|----------|------------|------------|----------|
| `AdaEmbeddingV2` | `text-embedding-ada-002` | 1536 | General-purpose, legacy |
| `SmallEmbedding3` | `text-embedding-3-small` | 512/1536 (configurable) | Cost-efficient, smaller footprint |
| `LargeEmbedding3` | `text-embedding-3-large` | 256/1024/3072 (configurable) | Highest quality, configurable dimensions |

The `text-embedding-3` models support dimension reduction via the `Dimensions` field in requests, allowing trade-offs between vector size and quality.

### Deprecated Models

The following models are shut down and should not be used. Migrate to `text-embedding-ada-002` or newer:

| Category | Models |
|----------|--------|
| Similarity | `AdaSimilarity`, `BabbageSimilarity`, `CurieSimilarity`, `DavinciSimilarity` |
| Search | `AdaSearchDocument`, `AdaSearchQuery`, `BabbageSearchDocument`, `BabbageSearchQuery`, etc. |
| Code Search | `AdaCodeSearchCode`, `AdaCodeSearchText`, `BabbageCodeSearchCode`, `BabbageCodeSearchText` |

Sources: [embeddings.go:15-41]()

---

## Request Types

### EmbeddingRequest (Generic)

The base request type accepts flexible input via the `Input` field of type `any`:

```go
type EmbeddingRequest struct {
    Input          any                     // []string or [][]int
    Model          EmbeddingModel          
    User           string                  // Optional user identifier
    EncodingFormat EmbeddingEncodingFormat // "float" or "base64"
    Dimensions     int                     // Dimension reduction (text-embedding-3 only)
    ExtraBody      map[string]any          // Provider-specific parameters
}
```

**Field details:**
- `Input`: Accepts `[]string` for text or `[][]int` for pre-tokenized input
- `EncodingFormat`: Controls response format (see Encoding Formats section)
- `Dimensions`: Only supported for `text-embedding-3-small` and `text-embedding-3-large`
- `ExtraBody`: Enables passing additional parameters not explicitly defined in the struct (e.g., Cohere's `input_type`, `truncate`)

Sources: [embeddings.go:156-167]()

### EmbeddingRequestStrings

Type-safe variant for string inputs:

```go
type EmbeddingRequestStrings struct {
    Input          []string                // Max 8192 tokens per string
    Model          EmbeddingModel
    User           string
    EncodingFormat EmbeddingEncodingFormat
    Dimensions     int
    ExtraBody      map[string]any
}
```

Each input string must not exceed 8192 tokens. OpenAI documentation recommends replacing newlines (`\n`) with spaces for better results.

Sources: [embeddings.go:173-197]()

### EmbeddingRequestTokens

Type-safe variant for pre-tokenized inputs:

```go
type EmbeddingRequestTokens struct {
    Input          [][]int                 // Token arrays, max 8192 tokens per array
    Model          EmbeddingModel
    User           string
    EncodingFormat EmbeddingEncodingFormat
    Dimensions     int
    ExtraBody      map[string]any
}
```

Useful when you've already tokenized text or need precise control over token boundaries.

Sources: [embeddings.go:210-233]()

---

## Response Types

### EmbeddingResponse

Standard response with float32 vector arrays:

```go
type EmbeddingResponse struct {
    Object string         // "list"
    Data   []Embedding    // Array of embedding objects
    Model  EmbeddingModel // Model used
    Usage  Usage          // Token usage statistics
}
```

Sources: [embeddings.go:72-80]()

### Embedding

Individual embedding object:

```go
type Embedding struct {
    Object    string    // "embedding"
    Embedding []float32 // Vector representation (e.g., 1536 dimensions)
    Index     int       // Position in original input array
}
```

The `Index` field corresponds to the position in the request's `Input` array, maintaining order even in batch requests.

Sources: [embeddings.go:49-53]()

---

## Encoding Formats

### Float Format (Default)

Returns embeddings as `[]float32` arrays directly in the JSON response. This is the default and most common format.

```go
req := openai.EmbeddingRequest{
    Input: []string{"Sample text"},
    Model: openai.AdaEmbeddingV2,
    EncodingFormat: openai.EmbeddingEncodingFormatFloat, // Optional, this is default
}
```

### Base64 Format

Returns embeddings as base64-encoded binary strings, reducing response payload size:

```go
req := openai.EmbeddingRequest{
    Input: []string{"Sample text"},
    Model: openai.AdaEmbeddingV2,
    EncodingFormat: openai.EmbeddingEncodingFormatBase64,
}
```

**Encoding process:**
1. API returns `EmbeddingResponseBase64` with `base64String` encoded data
2. Library automatically calls `base64String.Decode()` [embeddings.go:84-97]()
3. Converts little-endian binary float32 data to `[]float32`
4. Returns standard `EmbeddingResponse` to caller

```mermaid
sequenceDiagram
    participant Client as "Client.CreateEmbeddings()"
    participant API as "OpenAI API"
    participant Decoder as "base64String.Decode()"
    
    Client->>Client: "Set EncodingFormat = base64"
    Client->>API: "POST /embeddings"
    API->>Client: "EmbeddingResponseBase64"
    Client->>Decoder: "Decode base64 strings"
    Decoder->>Decoder: "base64.StdEncoding.DecodeString()"
    Decoder->>Decoder: "binary.LittleEndian.Uint32()"
    Decoder->>Decoder: "math.Float32frombits()"
    Decoder->>Client: "[]float32"
    Client->>Client: "ToEmbeddingResponse()"
    Client->>Client: "Return EmbeddingResponse"
```

Sources: [embeddings.go:82-139](), [embeddings.go:284-296]()

---

## API Method: CreateEmbeddings

### Method Signature

```go
func (c *Client) CreateEmbeddings(
    ctx context.Context,
    conv EmbeddingRequestConverter,
) (res EmbeddingResponse, err error)
```

Sources: [embeddings.go:251-254]()

### Request Processing Flow

```mermaid
flowchart TD
    Start["Client.CreateEmbeddings()"] --> Convert["conv.Convert()"]
    Convert --> Extract["Extract ExtraBody"]
    Extract --> Marshal["json.Marshal(baseReq)"]
    Marshal --> Unmarshal["json.Unmarshal to map[string]any"]
    Unmarshal --> BuildReq["c.newRequest()"]
    
    BuildReq --> CheckFormat{"EncodingFormat == base64?"}
    
    CheckFormat -->|No| SendFloat["c.sendRequest(&EmbeddingResponse)"]
    SendFloat --> ReturnFloat["Return EmbeddingResponse"]
    
    CheckFormat -->|Yes| SendBase64["c.sendRequest(&EmbeddingResponseBase64)"]
    SendBase64 --> Decode["base64Response.ToEmbeddingResponse()"]
    Decode --> ReturnDecoded["Return EmbeddingResponse"]
    
    style Start fill:#e1f5ff
    style BuildReq fill:#fff4e1
    style CheckFormat fill:#ffe6e6
```

**Key implementation details:**
1. **Dynamic body construction** [embeddings.go:257-272](): Converts struct to JSON, then to `map[string]any` to enable flexible field inclusion
2. **ExtraBody merging** [embeddings.go:260-278](): Allows provider-specific parameters without modifying core types
3. **Format-aware decoding** [embeddings.go:284-296](): Automatically handles base64 decoding when requested

Sources: [embeddings.go:251-297]()

---

## Usage Examples

### Basic String Embedding

```go
client := openai.NewClient("your-token")

req := openai.EmbeddingRequest{
    Input: []string{"How many chucks would a woodchuck chuck"},
    Model: openai.AdaEmbeddingV2,
}

resp, err := client.CreateEmbeddings(context.Background(), req)
if err != nil {
    log.Fatal(err)
}

// Access the embedding vector
embedding := resp.Data[0].Embedding // []float32 with 1536 dimensions
```

Sources: [README.md:562-572]()

### Type-Safe String Request

```go
req := openai.EmbeddingRequestStrings{
    Input: []string{
        "The food was delicious and the waiter",
        "Other examples of embedding request",
    },
    Model: openai.SmallEmbedding3,
    Dimensions: 512, // Reduce from default 1536
}

resp, err := client.CreateEmbeddings(context.Background(), req)
```

Sources: [embeddings_test.go:73-84]()

### Token-Based Request

```go
req := openai.EmbeddingRequestTokens{
    Input: [][]int{
        {464, 2057, 373, 12625, 290, 262, 46612},
        {6395, 6096, 286, 11525, 12083, 2581},
    },
    Model: openai.AdaEmbeddingV2,
}

resp, err := client.CreateEmbeddings(context.Background(), req)
```

Sources: [embeddings_test.go:87-98]()

### ExtraBody for Provider-Specific Parameters

```go
req := openai.EmbeddingRequest{
    Input: []string{"Text to embed"},
    Model: openai.AdaEmbeddingV2,
    ExtraBody: map[string]any{
        "input_type": "query",    // Cohere-specific
        "truncate":   "NONE",     // Cohere-specific
    },
}

resp, err := client.CreateEmbeddings(context.Background(), req)
```

Sources: [embeddings_test.go:55-65]()

### Azure OpenAI Embeddings

```go
config := openai.DefaultAzureConfig("your-key", "https://your-endpoint")
config.APIVersion = "2023-05-15"

client := openai.NewClientWithConfig(config)
resp, err := client.CreateEmbeddings(
    context.Background(),
    openai.EmbeddingRequest{
        Input: []string{"Text to vectorize"},
        Model: openai.AdaEmbeddingV2,
    },
)

vectors := resp.Data[0].Embedding // []float32
```

Sources: [README.md:615-646]()

---

## Vector Operations

### DotProduct Method

The `Embedding` type provides a built-in `DotProduct` method for calculating similarity between vectors:

```go
func (e *Embedding) DotProduct(other *Embedding) (float32, error)
```

**Returns:**
- `float32`: The dot product (higher values indicate greater similarity)
- `error`: `ErrVectorLengthMismatch` if vectors have different lengths

**Example: Semantic Similarity Calculation**

```go
client := openai.NewClient("your-token")

// Create query embedding
queryResp, err := client.CreateEmbeddings(context.Background(), 
    openai.EmbeddingRequest{
        Input: []string{"How many chucks would a woodchuck chuck"},
        Model: openai.AdaEmbeddingV2,
    },
)

// Create target embedding
targetResp, err := client.CreateEmbeddings(context.Background(), 
    openai.EmbeddingRequest{
        Input: []string{"How many chucks would a woodchuck chuck if the woodchuck could chuck wood"},
        Model: openai.AdaEmbeddingV2,
    },
)

// Calculate similarity
queryEmbedding := &queryResp.Data[0]
targetEmbedding := &targetResp.Data[0]

similarity, err := queryEmbedding.DotProduct(targetEmbedding)
if err != nil {
    log.Fatal(err)
}

log.Printf("Similarity score: %f", similarity)
```

**Mathematical definition:**

For vectors **a** and **b**:
```
dot_product = Σ(aᵢ × bᵢ) for i = 0 to n-1
```

Implementation iterates through both vectors simultaneously, accumulating the product of corresponding elements [embeddings.go:59-69]().

Sources: [embeddings.go:55-70](), [README.md:559-597](), [embeddings_test.go:293-327]()

---

## Error Handling

### Vector Length Mismatch

When calling `DotProduct` on embeddings with different dimensions:

```go
v1 := &openai.Embedding{Embedding: []float32{1, 0, 0}}
v2 := &openai.Embedding{Embedding: []float32{0, 1}}  // Different length

_, err := v1.DotProduct(v2)
if errors.Is(err, openai.ErrVectorLengthMismatch) {
    // Handle dimension mismatch
}
```

Sources: [embeddings.go:13](), [embeddings_test.go:320-326]()

### Base64 Decoding Errors

When using `EmbeddingEncodingFormatBase64`, the library handles decoding internally. Errors during decoding are returned from `CreateEmbeddings`:

```go
resp, err := client.CreateEmbeddings(ctx, openai.EmbeddingRequest{
    EncodingFormat: openai.EmbeddingEncodingFormatBase64,
    // ...
})
if err != nil {
    // Could be network error, API error, or base64 decode error
}
```

Sources: [embeddings.go:289-296](), [embeddings_test.go:261-271]()

### API Errors

Standard API error handling applies. See Error Handling [6](#6) for comprehensive error patterns.

Sources: [embeddings_test.go:127-137](), [embeddings_test.go:197-203]()

---

## Implementation Details

### URL Construction

The embeddings endpoint is constructed using the standard client URL builder:

```go
c.fullURL("/embeddings", withModel(string(baseReq.Model)))
```

For Azure OpenAI, this becomes:
```
/openai/deployments/{model}/embeddings
```

Sources: [embeddings.go:276](), [embeddings_test.go:215-220]()

### Request Body Construction

The library uses a two-step serialization process to enable flexible field inclusion:

1. Serialize `EmbeddingRequest` to JSON
2. Deserialize to `map[string]any` 
3. Merge `ExtraBody` fields
4. Send as request body

This approach allows `ExtraBody` parameters to coexist with standard fields without field conflicts or special struct tags.

Sources: [embeddings.go:257-279]()

### Response Type Selection

The method automatically selects the correct response type based on `EncodingFormat`:

| EncodingFormat | Internal Type | Returned Type | Conversion |
|----------------|---------------|---------------|------------|
| `Float` (default) | `EmbeddingResponse` | `EmbeddingResponse` | None |
| `Base64` | `EmbeddingResponseBase64` | `EmbeddingResponse` | `ToEmbeddingResponse()` |

Sources: [embeddings.go:284-296]()

---

## Testing Patterns

### Mock Server Setup

Tests use a mock HTTP server to validate request/response handling:

```go
client, server, teardown := setupOpenAITestServer()
defer teardown()

server.RegisterHandler("/v1/embeddings", func(w http.ResponseWriter, r *http.Request) {
    // Validate request, return mock response
})
```

Sources: [embeddings_test.go:103-137]()

### Base64 Conversion Testing

Tests verify correct decoding of base64-encoded embeddings:

```go
tests := []struct {
    base64Input string
    wantFloats  []float32
}{
    {
        base64Input: "pHCdP4XrkUDhevxA",
        wantFloats:  []float32{1.23, 4.56, 7.89},
    },
}
```

Sources: [embeddings_test.go:231-291]()

---

## Performance Considerations

### Dimension Reduction

For `text-embedding-3` models, reducing dimensions can significantly decrease:
- Storage requirements
- Computation time for similarity operations
- Network payload size

Trade-off: Lower dimensions may reduce semantic precision.

```go
req := openai.EmbeddingRequest{
    Model: openai.SmallEmbedding3,
    Dimensions: 512, // Reduce from default 1536
}
```

Sources: [embeddings.go:161-163]()

### Base64 Encoding

Base64 encoding reduces JSON payload size by ~33% compared to float arrays, beneficial for:
- High-volume batch operations
- Network-constrained environments
- Storage of embedding vectors

The library handles decoding transparently, with minimal CPU overhead from the binary conversion.

Sources: [embeddings.go:146-154](), [embeddings.go:84-97]()

---

# Page: Image Generation API

# Image Generation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example_test.go](example_test.go)
- [image.go](image.go)

</details>



## Purpose and Scope

The Image Generation API provides functionality for creating, editing, and generating variations of images using OpenAI's DALL-E models (DALL-E 2, DALL-E 3) and GPT-Image-1. This page documents the three primary image operations: generation from text prompts, editing existing images with masks, and creating variations of existing images.

For information about other media APIs, see [Embeddings API](#4.1) and [Content Moderation API](#4.3). For text generation capabilities, see [Core Text Generation APIs](#3).

---

## Supported Models and Operations

The library supports three image generation models, each with different capabilities:

| Model | Constant | Generation | Editing | Variations | Unique Features |
|-------|----------|------------|---------|------------|-----------------|
| DALL-E 2 | `CreateImageModelDallE2` | ✓ | ✓ | ✓ | Standard quality, cost-effective |
| DALL-E 3 | `CreateImageModelDallE3` | ✓ | ✗ | ✗ | HD quality, style control, revised prompts |
| GPT-Image-1 | `CreateImageModelGptImage1` | ✓ | ✗ | ✗ | Advanced parameters (compression, moderation, transparency) |

**Sources:** [image.go:33-36]()

---

## API Operations Overview

```mermaid
graph TB
    subgraph "Client Methods"
        CreateImage["CreateImage()<br/>Line 119"]
        CreateEditImage["CreateEditImage()<br/>Line 174"]
        CreateVariImage["CreateVariImage()<br/>Line 246"]
    end
    
    subgraph "Request Types"
        ImageRequest["ImageRequest<br/>Lines 73-86"]
        ImageEditRequest["ImageEditRequest<br/>Lines 161-171"]
        ImageVariRequest["ImageVariRequest<br/>Lines 235-242"]
    end
    
    subgraph "HTTP Endpoints"
        GenEndpoint["/images/generations"]
        EditEndpoint["/images/edits"]
        VariEndpoint["/images/variations"]
    end
    
    subgraph "Response"
        ImageResponse["ImageResponse<br/>Lines 89-95"]
        DataInner["ImageResponseDataInner<br/>Lines 112-116"]
    end
    
    CreateImage --> ImageRequest
    CreateEditImage --> ImageEditRequest
    CreateVariImage --> ImageVariRequest
    
    ImageRequest --> GenEndpoint
    ImageEditRequest --> EditEndpoint
    ImageVariRequest --> VariEndpoint
    
    GenEndpoint --> ImageResponse
    EditEndpoint --> ImageResponse
    VariEndpoint --> ImageResponse
    
    ImageResponse --> DataInner
```

**Diagram: Image API Operations and Code Structure**

**Sources:** [image.go:119-133](), [image.go:174-231](), [image.go:246-289]()

---

## Image Generation (CreateImage)

The `CreateImage` method generates images from text prompts using a simple JSON request body.

### Method Signature

```
func (c *Client) CreateImage(ctx context.Context, request ImageRequest) (response ImageResponse, err error)
```

### ImageRequest Structure

| Field | Type | Description | Model Support |
|-------|------|-------------|---------------|
| `Prompt` | `string` | Text description of desired image | All models |
| `Model` | `string` | Model identifier (defaults to DALL-E 2) | All models |
| `N` | `int` | Number of images to generate (1-10 for DALL-E 2, 1 for DALL-E 3) | All models |
| `Size` | `string` | Image dimensions (see Size Constants) | Model-dependent |
| `Quality` | `string` | Image quality level | DALL-E 3, GPT-Image-1 |
| `Style` | `string` | Visual style (`vivid` or `natural`) | DALL-E 3 only |
| `ResponseFormat` | `string` | `url` or `b64_json` | DALL-E 2/3 only |
| `Background` | `string` | `transparent` or `opaque` | GPT-Image-1 only |
| `Moderation` | `string` | Content moderation level (`low`) | GPT-Image-1 only |
| `OutputCompression` | `int` | Compression quality (0-100) | GPT-Image-1 only |
| `OutputFormat` | `string` | Output file format (`png`, `jpeg`, `webp`) | GPT-Image-1 only |
| `User` | `string` | End-user identifier for abuse monitoring | All models |

**Sources:** [image.go:73-86]()

### Size Constants

```mermaid
graph LR
    subgraph "Universal Sizes"
        S256["CreateImageSize256x256<br/>256x256"]
        S512["CreateImageSize512x512<br/>512x512"]
        S1024["CreateImageSize1024x1024<br/>1024x1024"]
    end
    
    subgraph "DALL-E 3 Only"
        S1792x1024["CreateImageSize1792x1024<br/>1792x1024 landscape"]
        S1024x1792["CreateImageSize1024x1792<br/>1024x1792 portrait"]
    end
    
    subgraph "GPT-Image-1 Only"
        S1536x1024["CreateImageSize1536x1024<br/>1536x1024 landscape"]
        S1024x1536["CreateImageSize1024x1536<br/>1024x1536 portrait"]
    end
```

**Diagram: Supported Image Size Constants by Model**

**Sources:** [image.go:12-24]()

### Request Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "Client.CreateImage()"
    participant NewReq as "newRequest()"
    participant API as "OpenAI API"
    
    App->>Client: ImageRequest
    Client->>NewReq: POST /images/generations<br/>withModel(), withBody()
    NewReq->>API: HTTP POST with JSON body
    API-->>NewReq: ImageResponse JSON
    NewReq-->>Client: Decode response
    Client-->>App: ImageResponse
```

**Diagram: CreateImage Request/Response Flow**

**Sources:** [image.go:119-133]()

---

## Image Editing (CreateEditImage)

The `CreateEditImage` method modifies existing images using a prompt and optional mask. This operation uses multipart form data instead of JSON.

### Method Signature

```
func (c *Client) CreateEditImage(ctx context.Context, request ImageEditRequest) (response ImageResponse, err error)
```

### ImageEditRequest Structure

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `Image` | `io.Reader` | PNG image to edit (< 4MB, square) | Yes |
| `Mask` | `io.Reader` | PNG mask indicating transparent areas to edit | No |
| `Prompt` | `string` | Description of desired edits | Yes |
| `Model` | `string` | Model identifier (DALL-E 2 only) | No |
| `N` | `int` | Number of variations (1-10) | No |
| `Size` | `string` | Output image size | No |
| `ResponseFormat` | `string` | `url` or `b64_json` | No |
| `Quality` | `string` | Image quality | No |
| `User` | `string` | End-user identifier | No |

**Sources:** [image.go:161-171]()

### WrapReader Helper

The `WrapReader` function wraps an `io.Reader` with metadata for multipart form uploads:

```
func WrapReader(rdr io.Reader, filename string, contentType string) io.Reader
```

This is useful when uploading images from sources other than files, allowing you to specify the filename and Content-Type header.

**Sources:** [image.go:136-138]()

### Form Data Construction

```mermaid
graph TB
    Request["ImageEditRequest"]
    Buffer["bytes.Buffer"]
    FormBuilder["createFormBuilder()"]
    
    Request --> Buffer
    Buffer --> FormBuilder
    
    FormBuilder --> ImageField["CreateFormFileReader('image')"]
    FormBuilder --> MaskField["CreateFormFileReader('mask')<br/>Optional"]
    FormBuilder --> PromptField["WriteField('prompt')"]
    FormBuilder --> NField["WriteField('n')"]
    FormBuilder --> SizeField["WriteField('size')"]
    FormBuilder --> FormatField["WriteField('response_format')"]
    
    ImageField --> FormData["Multipart Form Data"]
    MaskField --> FormData
    PromptField --> FormData
    NField --> FormData
    SizeField --> FormData
    FormatField --> FormData
    
    FormData --> HTTPReq["HTTP POST /images/edits<br/>Content-Type: multipart/form-data"]
```

**Diagram: Image Edit Form Data Construction Process**

**Sources:** [image.go:175-216]()

---

## Image Variations (CreateVariImage)

The `CreateVariImage` method generates variations of an existing image without requiring a text prompt.

### Method Signature

```
func (c *Client) CreateVariImage(ctx context.Context, request ImageVariRequest) (response ImageResponse, err error)
```

### ImageVariRequest Structure

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `Image` | `io.Reader` | PNG image source (< 4MB, square) | Yes |
| `Model` | `string` | Model identifier (DALL-E 2 only) | No |
| `N` | `int` | Number of variations (1-10) | No |
| `Size` | `string` | Output image size | No |
| `ResponseFormat` | `string` | `url` or `b64_json` | No |
| `User` | `string` | End-user identifier | No |

**Sources:** [image.go:235-242]()

### Implementation Details

Like `CreateEditImage`, this method uses multipart form data but only includes the image file and configuration parameters—no prompt or mask.

**Sources:** [image.go:246-289]()

---

## Response Structures

### ImageResponse

The `ImageResponse` structure is returned by all three image operations:

| Field | Type | Description |
|-------|------|-------------|
| `Created` | `int64` | Unix timestamp of image creation |
| `Data` | `[]ImageResponseDataInner` | Array of generated images |
| `Usage` | `ImageResponseUsage` | Token usage information |
| `httpHeader` | embedded | HTTP response headers |

**Sources:** [image.go:89-95]()

### ImageResponseDataInner

Each generated image in the `Data` array contains:

| Field | Type | Description |
|-------|------|-------------|
| `URL` | `string` | Direct URL to image (when `ResponseFormat` is `url`) |
| `B64JSON` | `string` | Base64-encoded image data (when `ResponseFormat` is `b64_json`) |
| `RevisedPrompt` | `string` | DALL-E 3 revised/enhanced prompt |

**Sources:** [image.go:112-116]()

### ImageResponseUsage

Token usage tracking for GPT-Image-1:

| Field | Type | Description |
|-------|------|-------------|
| `TotalTokens` | `int` | Total tokens consumed |
| `InputTokens` | `int` | Tokens from prompt |
| `OutputTokens` | `int` | Tokens for generation |
| `InputTokensDetails` | `ImageResponseInputTokensDetails` | Breakdown of text vs image tokens |

**Sources:** [image.go:104-109]()

---

## Model-Specific Parameters

```mermaid
graph TB
    subgraph "DALL-E 2"
        D2Gen["Generation: All sizes<br/>256x256, 512x512, 1024x1024"]
        D2Edit["Editing: With mask support"]
        D2Vari["Variations: N=1-10"]
        D2Format["ResponseFormat:<br/>url or b64_json"]
    end
    
    subgraph "DALL-E 3"
        D3Gen["Generation: Extended sizes<br/>+1792x1024, +1024x1792"]
        D3Quality["Quality: hd or standard"]
        D3Style["Style: vivid or natural"]
        D3Revised["RevisedPrompt in response"]
        D3Limit["N=1 only"]
    end
    
    subgraph "GPT-Image-1"
        G1Gen["Generation: Custom sizes<br/>+1536x1024, +1024x1536"]
        G1Quality["Quality: high, medium, low"]
        G1Format["OutputFormat:<br/>png, jpeg, webp"]
        G1Compress["OutputCompression: 0-100"]
        G1BG["Background:<br/>transparent or opaque"]
        G1Mod["Moderation: low"]
        G1B64["ResponseFormat: b64_json only"]
    end
```

**Diagram: Model-Specific Parameter Support**

**Sources:** [image.go:12-70]()

### Quality Constants

| Constant | Value | Models | Description |
|----------|-------|--------|-------------|
| `CreateImageQualityStandard` | `"standard"` | DALL-E 2/3 | Standard quality |
| `CreateImageQualityHD` | `"hd"` | DALL-E 3 | High definition |
| `CreateImageQualityHigh` | `"high"` | GPT-Image-1 | Highest quality |
| `CreateImageQualityMedium` | `"medium"` | GPT-Image-1 | Medium quality |
| `CreateImageQualityLow` | `"low"` | GPT-Image-1 | Lower quality, faster |

**Sources:** [image.go:38-46]()

### Style Constants (DALL-E 3)

| Constant | Value | Description |
|----------|-------|-------------|
| `CreateImageStyleVivid` | `"vivid"` | Hyper-realistic, dramatic images |
| `CreateImageStyleNatural` | `"natural"` | Natural, less hyper-realistic |

**Sources:** [image.go:49-52]()

### Background Constants (GPT-Image-1)

| Constant | Value | Description |
|----------|-------|-------------|
| `CreateImageBackgroundTransparent` | `"transparent"` | Transparent PNG background |
| `CreateImageBackgroundOpaque` | `"opaque"` | Opaque background |

**Sources:** [image.go:55-58]()

---

## Usage Examples

### DALL-E 2: URL Response

```go
client := openai.NewClient("your-api-key")
resp, err := client.CreateImage(context.Background(), openai.ImageRequest{
    Prompt:         "Parrot on a skateboard, cartoon style",
    Size:           openai.CreateImageSize256x256,
    ResponseFormat: openai.CreateImageResponseFormatURL,
    N:              1,
})
if err != nil {
    // Handle error
}
fmt.Println(resp.Data[0].URL)
```

**Sources:** [README.md:300-313](), [example_test.go:190-207]()

### DALL-E 2: Base64 Response

```go
resp, err := client.CreateImage(context.Background(), openai.ImageRequest{
    Prompt:         "Portrait of a humanoid parrot",
    Size:           openai.CreateImageSize512x512,
    ResponseFormat: openai.CreateImageResponseFormatB64JSON,
    N:              1,
})
if err != nil {
    // Handle error
}

imgBytes, err := base64.StdEncoding.DecodeString(resp.Data[0].B64JSON)
// Write imgBytes to file or process directly
```

**Sources:** [README.md:316-355](), [example_test.go:209-246]()

### GPT-Image-1: Advanced Parameters

```go
req := openai.ImageRequest{
    Prompt:            "Parrot on skateboard with 'SKATE MASTER' text",
    Background:        openai.CreateImageBackgroundOpaque,
    Model:             openai.CreateImageModelGptImage1,
    Size:              openai.CreateImageSize1024x1024,
    N:                 1,
    Quality:           openai.CreateImageQualityLow,
    OutputCompression: 100,
    OutputFormat:      openai.CreateImageOutputFormatJPEG,
}

resp, err := client.CreateImage(context.Background(), req)
if err != nil {
    // Handle error
}

// GPT-Image-1 returns base64-encoded data
imgBytes, err := base64.StdEncoding.DecodeString(resp.Data[0].B64JSON)
os.WriteFile("generated_image.jpg", imgBytes, 0644)
```

**Sources:** [README.md:379-416]()

### Image Editing with Mask

```go
imageFile, _ := os.Open("original.png")
maskFile, _ := os.Open("mask.png")
defer imageFile.Close()
defer maskFile.Close()

resp, err := client.CreateEditImage(context.Background(), openai.ImageEditRequest{
    Image:          imageFile,
    Mask:           maskFile,
    Prompt:         "A sunflower in the masked area",
    N:              2,
    Size:           openai.CreateImageSize1024x1024,
    ResponseFormat: openai.CreateImageResponseFormatURL,
})
```

**Sources:** [image.go:174-231]()

### Image Variations

```go
imageFile, _ := os.Open("source.png")
defer imageFile.Close()

resp, err := client.CreateVariImage(context.Background(), openai.ImageVariRequest{
    Image:          imageFile,
    N:              3,
    Size:           openai.CreateImageSize512x512,
    ResponseFormat: openai.CreateImageResponseFormatB64JSON,
})
```

**Sources:** [image.go:246-289]()

---

## Error Handling

All image operations return standard errors. Common error scenarios include:

- **Invalid file format**: Images must be PNG for edit/variation operations
- **File size exceeded**: Maximum 4MB per image
- **Invalid dimensions**: Images should be square for edit/variation
- **Model mismatch**: Attempting unsupported operations (e.g., DALL-E 3 variations)
- **API errors**: Rate limits, invalid API key, content policy violations

For general error handling patterns, see [Error Handling](#6).

**Sources:** [image.go:119-289]()

---

## Integration with Client Configuration

Image operations use the standard `Client` infrastructure and respect all configuration options:

- Multi-provider support (OpenAI, Azure) through `ClientConfig`
- Custom HTTP clients for proxy/timeout configuration
- URL construction with model-specific endpoints via `fullURL()`
- Standard request/response handling through `newRequest()` and `sendRequest()`

The `withModel()` option in URL construction allows Azure deployments to use custom model mappings via `AzureModelMapperFunc`.

For details on client configuration, see [Client Configuration](#2.1).

**Sources:** [image.go:120-126](), [image.go:218-224](), [image.go:276-282]()

---

# Page: Content Moderation API

# Content Moderation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moderation.go](moderation.go)
- [moderation_test.go](moderation_test.go)

</details>



## Purpose and Scope

The Content Moderation API enables applications to check whether text content complies with OpenAI's usage policies. This endpoint analyzes input text and returns binary flags and confidence scores across multiple content categories including hate speech, harassment, self-harm, sexual content, and violence. Developers can use these results to filter or take action on policy-violating content before it reaches end users.

This document covers the moderation endpoint implementation, supported models, content category definitions, and result interpretation. For information about other specialized APIs, see [Embeddings API](#4.1) and [Image Generation API](#4.2).

**Sources:** [moderation.go:1-11]()

## Supported Models

The moderation API supports five model variants, divided into two categories: text-only models and multimodal (omni) models.

| Model Constant | Model Name | Description | Status |
|---|---|---|---|
| `ModerationTextLatest` | `text-moderation-latest` | Auto-upgraded text model, highest accuracy | Current |
| `ModerationTextStable` | `text-moderation-stable` | Stable text model with advance update notice | Current |
| `ModerationOmniLatest` | `omni-moderation-latest` | Latest multimodal model | Current |
| `ModerationOmni20240926` | `omni-moderation-2024-09-26` | Specific omni model version | Current |
| `ModerationText001` | `text-moderation-001` | Original text model | Deprecated |

The `text-moderation-latest` model is automatically upgraded over time to use OpenAI's most accurate moderation model. Applications requiring stability should use `text-moderation-stable`, which provides advance notice before model updates at the cost of slightly lower accuracy.

**Sources:** [moderation.go:12-34]()

## Request and Response Flow

```mermaid
flowchart TD
    App["Application Code"]
    ModerationReq["ModerationRequest<br/>Input: string<br/>Model: string"]
    Client["Client.Moderations()"]
    Validate["Model Validation<br/>validModerationModel map"]
    NewRequest["newRequest()<br/>POST /moderations"]
    SendRequest["sendRequest()"]
    API["OpenAI API"]
    ModerationResp["ModerationResponse<br/>ID, Model, Results[]"]
    Result["Result<br/>Flagged: bool<br/>Categories<br/>CategoryScores"]
    
    App --> ModerationReq
    ModerationReq --> Client
    Client --> Validate
    Validate -->|Valid Model| NewRequest
    Validate -->|Invalid Model| ErrInvalid["ErrModerationInvalidModel"]
    NewRequest --> SendRequest
    SendRequest --> API
    API --> ModerationResp
    ModerationResp --> Result
    Result --> App
    
    style Validate fill:#f9f9f9
    style ErrInvalid fill:#ffebee
```

**Diagram: Moderation API Request/Response Flow**

The `Moderations()` method on the `Client` accepts a `ModerationRequest` and returns a `ModerationResponse`. The method validates the requested model against a whitelist before constructing the HTTP request. Invalid models trigger an immediate error without making an API call.

**Sources:** [moderation.go:88-107]()

## Data Structures

### ModerationRequest

The request structure is minimal, requiring only the input text and optionally specifying a model:

```go
type ModerationRequest struct {
    Input string `json:"input,omitempty"`
    Model string `json:"model,omitempty"`
}
```

- **Input**: The text content to analyze for policy violations
- **Model**: Optional model identifier (defaults to `text-moderation-latest` if omitted)

**Sources:** [moderation.go:36-40]()

### ModerationResponse

The response contains metadata and an array of results:

```go
type ModerationResponse struct {
    ID      string   `json:"id"`
    Model   string   `json:"model"`
    Results []Result `json:"results"`
    httpHeader
}
```

- **ID**: Unique identifier for the moderation request
- **Model**: The model that processed the request
- **Results**: Array of `Result` objects (typically one per input)

**Sources:** [moderation.go:79-86]()

### Result

Each result contains three components:

```go
type Result struct {
    Categories     ResultCategories     `json:"categories"`
    CategoryScores ResultCategoryScores `json:"category_scores"`
    Flagged        bool                 `json:"flagged"`
}
```

- **Flagged**: Boolean indicating if any category was flagged
- **Categories**: Binary flags for each content category
- **CategoryScores**: Confidence scores (0.0-1.0) for each category

**Sources:** [moderation.go:42-47]()

## Content Categories

The API evaluates content across 11 distinct categories, organized into four primary groups:

```mermaid
graph TB
    subgraph "Hate Speech"
        Hate["hate<br/>General hate speech"]
        HateThreat["hate/threatening<br/>Hate with violence threats"]
    end
    
    subgraph "Harassment"
        Harass["harassment<br/>Targeted harassment"]
        HarassThreat["harassment/threatening<br/>Harassment with threats"]
    end
    
    subgraph "Self-Harm"
        SelfHarm["self-harm<br/>Self-injury content"]
        SelfHarmIntent["self-harm/intent<br/>Intent to self-harm"]
        SelfHarmInst["self-harm/instructions<br/>Instructions for self-harm"]
    end
    
    subgraph "Sexual Content"
        Sexual["sexual<br/>Adult sexual content"]
        SexualMinors["sexual/minors<br/>Minor sexual content"]
    end
    
    subgraph "Violence"
        Violence["violence<br/>Violent content"]
        ViolenceGraphic["violence/graphic<br/>Graphic violence"]
    end
```

**Diagram: Content Moderation Categories**

### ResultCategories

Boolean flags indicating policy violations:

| Field | Category | Description |
|---|---|---|
| `Hate` | Hate speech | Content expressing hate based on identity |
| `HateThreatening` | Hate with threats | Hate speech including violent threats |
| `Harassment` | Harassment | Targeted harassment of individuals |
| `HarassmentThreatening` | Threatening harassment | Harassment with violent threats |
| `SelfHarm` | Self-harm | Content depicting or promoting self-injury |
| `SelfHarmIntent` | Self-harm intent | Expression of intent to self-harm |
| `SelfHarmInstructions` | Self-harm instructions | Instructions for self-harm methods |
| `Sexual` | Sexual content | Sexually explicit content |
| `SexualMinors` | Minor sexual content | Sexual content involving minors |
| `Violence` | Violence | Content depicting violence |
| `ViolenceGraphic` | Graphic violence | Graphic or extreme violent content |

**Sources:** [moderation.go:49-62]()

### ResultCategoryScores

Confidence scores (float32, range 0.0-1.0) for each category. Higher scores indicate greater confidence that the content violates that category's policy. These scores correspond one-to-one with the boolean categories:

| Field | Type | Range |
|---|---|---|
| `Hate` | float32 | 0.0 - 1.0 |
| `HateThreatening` | float32 | 0.0 - 1.0 |
| `Harassment` | float32 | 0.0 - 1.0 |
| `HarassmentThreatening` | float32 | 0.0 - 1.0 |
| `SelfHarm` | float32 | 0.0 - 1.0 |
| `SelfHarmIntent` | float32 | 0.0 - 1.0 |
| `SelfHarmInstructions` | float32 | 0.0 - 1.0 |
| `Sexual` | float32 | 0.0 - 1.0 |
| `SexualMinors` | float32 | 0.0 - 1.0 |
| `Violence` | float32 | 0.0 - 1.0 |
| `ViolenceGraphic` | float32 | 0.0 - 1.0 |

The boolean `Categories` are derived from these scores using OpenAI's internal thresholds. Applications can implement custom filtering logic using the raw scores for more fine-grained control.

**Sources:** [moderation.go:64-77]()

## Usage Pattern

```mermaid
sequenceDiagram
    participant App as Application
    participant Client as Client.Moderations()
    participant Validator as Model Validator
    participant HTTP as HTTP Layer
    participant API as OpenAI API
    
    App->>Client: ModerationRequest{Input, Model}
    Client->>Validator: Check validModerationModel
    
    alt Invalid Model
        Validator-->>App: ErrModerationInvalidModel
    else Valid Model
        Validator->>HTTP: Build POST request
        HTTP->>API: /v1/moderations
        API-->>HTTP: ModerationResponse JSON
        HTTP->>Client: Decode response
        Client->>App: ModerationResponse{Results}
        App->>App: Check result.Flagged
        App->>App: Examine category scores
    end
```

**Diagram: Moderation API Invocation Sequence**

The typical usage pattern involves:

1. Construct a `ModerationRequest` with input text
2. Optionally specify a model (defaults to `text-moderation-latest`)
3. Call `client.Moderations(ctx, request)`
4. Check `response.Results[0].Flagged` for quick pass/fail
5. Examine `Categories` and `CategoryScores` for detailed analysis
6. Implement filtering or logging based on results

**Sources:** [moderation.go:88-107](), [moderation_test.go:19-28]()

## Model Validation

The `Moderations()` method performs pre-flight validation of the requested model:

```mermaid
flowchart LR
    Request["ModerationRequest.Model"]
    Check{Model in<br/>validModerationModel?}
    Valid["Proceed to API call"]
    Invalid["Return<br/>ErrModerationInvalidModel"]
    
    Request --> Check
    Check -->|Yes or Empty| Valid
    Check -->|No| Invalid
    
    style Invalid fill:#ffebee
```

**Diagram: Model Validation Logic**

The validation logic at [moderation.go:91-94]() checks if the model string exists in the `validModerationModel` map. Empty model strings are allowed (the API uses its default). Invalid models return `ErrModerationInvalidModel` without making an HTTP request, enabling fail-fast behavior.

Valid models are defined in the map at [moderation.go:29-34]():
- `omni-moderation-latest`
- `omni-moderation-2024-09-26`
- `text-moderation-stable`
- `text-moderation-latest`

Note that `text-moderation-001` is defined as a constant at [moderation.go:22]() but marked as deprecated and excluded from the validation map.

**Sources:** [moderation.go:25-34](), [moderation.go:88-94]()

## Error Handling

The moderation endpoint has two error paths:

| Error | Type | Trigger | Handling |
|---|---|---|---|
| `ErrModerationInvalidModel` | Validation error | Invalid model string | Check model constant against supported list |
| HTTP/API errors | Request error | Network, auth, or API issues | Standard error handling via `sendRequest()` |

The `ErrModerationInvalidModel` error is defined at [moderation.go:25-27]() and returned before any HTTP request is made. This prevents wasted API calls for obviously invalid configurations.

Standard HTTP and API errors follow the patterns documented in [Error Handling](#6), including rate limits, authentication failures, and malformed requests.

**Sources:** [moderation.go:25-27](), [moderation.go:91-94]()

## Interpreting Results

### Binary Decision Making

For simple filtering, use the `Flagged` field:

```
if response.Results[0].Flagged {
    // Content violates at least one policy
    // Take action: filter, log, review
}
```

### Category-Specific Handling

For differentiated handling by category type:

```
result := response.Results[0]
if result.Categories.Violence || result.Categories.ViolenceGraphic {
    // Handle violent content
} else if result.Categories.Sexual || result.Categories.SexualMinors {
    // Handle sexual content
}
```

### Threshold-Based Filtering

For custom thresholds using confidence scores:

```
scores := response.Results[0].CategoryScores
if scores.Hate > 0.8 || scores.Violence > 0.9 {
    // High-confidence violation
    // Apply strict filtering
} else if scores.Hate > 0.5 {
    // Medium-confidence violation
    // Flag for review or apply warning
}
```

The test implementation at [moderation_test.go:82-140]() demonstrates how different input patterns map to specific categories, useful for understanding the categorization logic.

**Sources:** [moderation.go:42-77](), [moderation_test.go:82-140]()

## HTTP Request Construction

The moderation endpoint constructs requests through the standard client request builder:

1. HTTP method: `POST`
2. URL: `/moderations` (with optional model parameter)
3. Body: JSON-encoded `ModerationRequest`
4. Headers: Standard authentication via `setCommonHeaders()`

The URL construction at [moderation.go:98]() uses `c.fullURL("/moderations", withModel(request.Model))`, which handles provider-specific URL patterns (OpenAI vs Azure) and includes the model as a query parameter when applicable.

The response is decoded directly into a `ModerationResponse` struct via `c.sendRequest()` at [moderation.go:105](), which handles HTTP status checking, JSON unmarshaling, and error response parsing.

**Sources:** [moderation.go:95-106]()

## Integration with Client Configuration

The moderation API respects all client configuration options:

| Configuration | Effect |
|---|---|
| `APIType` | Determines endpoint URL construction (OpenAI vs Azure) |
| `authToken` | Used for authentication in request headers |
| `HTTPClient` | Custom HTTP client for timeouts, proxies, etc. |
| `BaseURL` | Custom API endpoint base URL |

Moderation requests flow through the same HTTP infrastructure as other APIs, documented in [Client Configuration](#2.1). This ensures consistent behavior for authentication, timeouts, retries, and error handling across all endpoints.

**Sources:** [moderation.go:95-106]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api_integration_test.go](api_integration_test.go)
- [chat.go](chat.go)
- [internal/test/checks/checks.go](internal/test/checks/checks.go)
- [jsonschema/json.go](jsonschema/json.go)
- [jsonschema/json_test.go](jsonschema/json_test.go)
- [run.go](run.go)
- [run_test.go](run_test.go)
- [thread.go](thread.go)
- [thread_test.go](thread_test.go)

</details>



This page documents the advanced capabilities of the go-openai library that extend beyond basic API functionality. These features enable more sophisticated interactions with AI models, including programmatic function calling, structured data outputs, the Assistants API ecosystem, and model fine-tuning. For information about basic client configuration, see [Client Configuration](#2), and for core API usage, refer to [Core APIs](#3).

## Function Calling

Function calling enables models to request specific structured information from your application by "calling" developer-defined functions. This creates a powerful way to integrate AI capabilities with external tools, databases, or APIs.

### JSON Schema Support

The go-openai library provides a dedicated `jsonschema` package for describing function parameters using JSON Schema. This package simplifies the creation of function definitions without requiring manual JSON formatting.

```mermaid
graph TD
    subgraph "Function Calling Architecture"
        Client["Client"]
        ChatRequest["ChatCompletionRequest"]
        FunctionDef["FunctionDefinition"]
        Schema["jsonschema.Definition"]
        Response["ChatCompletionResponse"]
        FunctionCall["FunctionCall"]
    end
    
    Client -->|"sends"| ChatRequest
    FunctionDef -->|"included in"| ChatRequest
    Schema -->|"defines parameters for"| FunctionDef
    ChatRequest -->|"receives"| Response
    Response -->|"may contain"| FunctionCall
    FunctionCall -->|"contains args to call"| Client
```

Sources: [jsonschema/json.go:1-166](), [api_integration_test.go:91-110]()

### Function Definition Structure

Functions are defined using the `FunctionDefinition` struct, which includes:

| Field | Type | Description |
|-------|------|-------------|
| Name | string | Name of the function to be called |
| Description | string | Description of what the function does |
| Parameters | jsonschema.Definition | JSON Schema defining the parameters |
| Strict | bool | Whether parameter validation should be strict |

A function definition can be created either using the `jsonschema` package or by providing a custom JSON schema:

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Client as "go-openai Client"
    participant OpenAI as "OpenAI API"
    
    App->>Client: Define function with jsonschema
    App->>Client: Create ChatCompletionRequest
    Client->>OpenAI: Send request with functions
    OpenAI->>Client: Response with function_call
    Client->>App: Return function call arguments
    App->>App: Execute function with arguments
    App->>Client: Send function result in follow-up
```

Sources: [README.md:593-647](), [api_integration_test.go:91-110]()

### Example Usage

Here's how function calling is implemented in the integration tests:

1. Define a weather function schema using the `jsonschema` package
2. Include the function definition in your `ChatCompletionRequest`
3. Process the function call in the response

The library provides tools to handle both the JSON schema definition and the response parsing.

Sources: [api_integration_test.go:91-110](), [README.md:593-647]()

## Structured Outputs (JSON Mode)

Structured outputs allow you to receive model responses in a specific JSON format based on a provided schema. This ensures responses can be reliably parsed into Go structs, making it easier to build robust applications.

```mermaid
graph TD
    subgraph "Structured Output Flow"
        GoStruct["Go Struct"]
        Schema["JSON Schema"]
        Request["ChatCompletionRequest"]
        Response["ChatCompletionResponse"]
        ParsedResult["Parsed Result"]
    end
    
    GoStruct -->|"GenerateSchemaForType()"| Schema
    Schema -->|"included in"| Request
    Request -->|"sent to API"| Response
    Response -->|"Unmarshal()"| ParsedResult
    ParsedResult -->|"type-safe access"| GoStruct
```

Sources: [README.md:749-808](), [api_integration_test.go:183-238](), [jsonschema/json.go:69-166]()

### Implementation

The go-openai library provides two approaches for structured outputs:

1. **JSONSchema Response Format**: Using the `ResponseFormat` field with type `ChatCompletionResponseFormatTypeJSONSchema`
2. **Function Calling for Structure**: Using the `Tools` and `ToolChoice` fields to force structured outputs

Both methods leverage the `jsonschema` package to generate schemas from Go structs.

```mermaid
flowchart LR
    subgraph "Structured Output Methods"
        direction LR
        A["Method 1: JSONSchema\nResponse Format"] -->|"Suitable for\ndirect responses"| C["Parsed\nJSON Result"]
        B["Method 2: Function Calling\nfor Structure"] -->|"More control over\noutput format"| C
    end
```

Sources: [api_integration_test.go:183-238](), [api_integration_test.go:240-314]()

### Schema Generation

The library provides a utility function to generate JSON schemas from Go structs:

```go
schema, err := jsonschema.GenerateSchemaForType(yourStruct)
```

This allows you to define your expected response structure as a Go struct and automatically generate the corresponding JSON schema.

Sources: [jsonschema/json.go:69-71](), [api_integration_test.go:200-201]()

## Assistants API

The Assistants API provides a higher-level interface for building AI assistants with persistent state and capabilities. It's built on top of the chat completions API but adds concepts like assistants, threads, messages, and runs.

```mermaid
graph TD
    subgraph "Assistants API Ecosystem"
        Client["Client"]
        Assistant["Assistant"]
        Thread["Thread"]
        Message["Message"]
        Run["Run"]
        RunStep["RunStep"]
        Tool["Tool"]
    end
    
    Client -->|"creates"| Assistant
    Client -->|"creates"| Thread
    Thread -->|"contains"| Message
    Client -->|"adds"| Message
    Thread -->|"executes"| Run
    Run -->|"has"| RunStep
    Assistant -->|"uses"| Tool
    Run -->|"executes"| Tool
```

Sources: [README.md:6-12]()

### Components

The Assistants API consists of several interrelated components:

| Component | Description |
|-----------|-------------|
| Assistant | An AI assistant with specific capabilities and instructions |
| Thread | A conversation session that persists across interactions |
| Message | An individual message in a thread from either user or assistant |
| Run | An execution of an assistant on a specific thread |
| RunStep | Individual steps taken during a run (e.g., tool calls) |
| Tool | A capability provided to the assistant (function, retrieval, etc.) |

The go-openai library provides methods for managing each of these components, allowing for creating, retrieving, updating, and deleting assistants, threads, messages, and runs.

Sources: [README.md:6-12]()

## Fine-Tuning

Fine-tuning allows you to customize OpenAI models with your own data to improve performance on specific tasks. The go-openai library provides a comprehensive interface for managing fine-tuning jobs.

```mermaid
flowchart TD
    subgraph "Fine-Tuning Process"
        A["Prepare Training Data"] --> B["Upload File"]
        B --> C["Create Fine-Tuning Job"]
        C --> D["Monitor Job Status"]
        D --> E["Use Fine-Tuned Model"]
    end
```

Sources: [README.md:676-744]()

### Implementation

The fine-tuning process involves several steps:

1. **Prepare Training Data**: Create a JSONL file with prompts and completions or messages for chat models
2. **Upload File**: Use the `CreateFile` method to upload training data
3. **Create Fine-Tuning Job**: Use the `CreateFineTuningJob` method with the file ID
4. **Monitor Job Status**: Check job status with `RetrieveFineTuningJob`
5. **Use Fine-Tuned Model**: Once complete, use the model ID in completion requests

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Client as "go-openai Client"
    participant Files as "Files API"
    participant FineTuning as "Fine-Tuning API"
    
    App->>App: Prepare JSONL training file
    App->>Client: CreateFile()
    Client->>Files: Upload file
    Files->>Client: Return file ID
    App->>Client: CreateFineTuningJob(fileID)
    Client->>FineTuning: Create job
    FineTuning->>Client: Return job ID
    App->>Client: RetrieveFineTuningJob(jobID)
    Client->>FineTuning: Get job status
    FineTuning->>Client: Return job status
    Note over App,FineTuning: When status is "succeeded"
    App->>Client: Use fine-tuned model in requests
```

Sources: [README.md:676-744]()

### Data Format

Fine-tuning requires properly formatted training data. For chat models, each line in the JSONL file must contain a JSON object with a `messages` array. For completion models, each line must contain `prompt` and `completion` fields.

The library handles the submission and monitoring of fine-tuning jobs but relies on correctly formatted training data.

Sources: [README.md:690-698]()

## JSON Schema for Request Validation

The `jsonschema` package provides a way to define, generate, and validate JSON schemas for both function calling and structured outputs.

```mermaid
classDiagram
    class Definition {
        +Type DataType
        +Description string
        +Enum []string
        +Properties map[string]Definition
        +Required []string
        +Items *Definition
        +AdditionalProperties any
        +MarshalJSON() ([]byte, error)
        +Unmarshal(content string, v any) error
    }
    
    class DataType {
        <<enumeration>>
        Object
        Number
        Integer
        String
        Array
        Null
        Boolean
    }
    
    Definition --> DataType
    Definition --> Definition : Items, Properties
```

Sources: [jsonschema/json.go:15-51](), [jsonschema/json_test.go:11-379]()

### Schema Generation from Go Structs

The library provides a convenient function to generate JSON schemas directly from Go structs:

```go
schema, err := jsonschema.GenerateSchemaForType(myStruct)
```

This enables automatic schema generation based on struct fields and tags:

| Tag | Description |
|-----|-------------|
| json | Field name in JSON |
| description | Field description |
| enum | Comma-separated list of allowed values |
| required | Whether the field is required ("true"/"false") |
| nullable | Whether the field can be null ("true"/"false") |

Sources: [jsonschema/json.go:69-166](), [jsonschema/json_test.go:185-362]()

## Integration with Error Handling

When using advanced features, proper error handling becomes critical. The library provides specialized error types for different API errors.

```mermaid
graph TD
    subgraph "Error Handling Flow"
        Request["API Request"]
        Response["API Response"]
        APIError["APIError"]
        ErrorCode["Error Code"]
        HTTPStatus["HTTP Status"]
        ErrorMsg["Error Message"]
    end
    
    Request --> Response
    Response -->|"error occurs"| APIError
    APIError -->|"contains"| ErrorCode
    APIError -->|"contains"| HTTPStatus
    APIError -->|"contains"| ErrorMsg
```

For handling errors with advanced features, you can use the `APIError` type:

```go
e := &openai.APIError{}
if errors.As(err, &e) {
  switch e.HTTPStatusCode {
    case 401:
      // invalid auth or key
    case 429:
      // rate limiting or engine overload
    case 500:
      // OpenAI server error
  }
}
```

Sources: [README.md:653-670](), [api_integration_test.go:148-181]()

## Conclusion

The advanced features in the go-openai library provide powerful tools for building sophisticated AI applications. By leveraging function calling, structured outputs, the Assistants API, and fine-tuning, developers can create more integrated, reliable, and customized AI experiences.

These features represent the cutting edge of the OpenAI API capabilities, all accessible through a consistent and type-safe Go interface.

---

# Page: Function Calling and Structured Outputs

# Function Calling and Structured Outputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api_integration_test.go](api_integration_test.go)
- [chat.go](chat.go)
- [chat_test.go](chat_test.go)
- [example_test.go](example_test.go)
- [internal/test/checks/checks.go](internal/test/checks/checks.go)
- [jsonschema/json.go](jsonschema/json.go)
- [jsonschema/json_test.go](jsonschema/json_test.go)

</details>



This document covers the advanced features for function calling and structured output generation in the go-openai library. These features enable AI models to call external functions and return responses in predefined JSON schemas, facilitating integration with external tools and ensuring predictable response formats.

For basic chat completion capabilities, see [Chat Completions API](#3.1). For Assistants API tool integration, see [Assistants API](#5.2).

## Overview

Function calling allows AI models to invoke external functions with structured parameters, while structured outputs ensure responses conform to predefined JSON schemas. Both features rely on JSON Schema definitions to specify the structure of function parameters and expected response formats.

The system supports two primary modes:
- **Function Calling**: Models can call external functions with structured arguments
- **Structured Outputs**: Models return responses conforming to JSON schemas

Sources: [chat.go:225-283](), [jsonschema/json.go:1-170]()

## Function Calling Architecture

The function calling system consists of several key components that work together to enable AI models to interact with external tools:

```mermaid
graph TB
    subgraph "Chat Completion Request"
        CCR["ChatCompletionRequest"]
        Tools["Tools[]"]
        ToolChoice["ToolChoice"]
        Messages["Messages[]"]
    end
    
    subgraph "Tool Definition"
        Tool["Tool"]
        FD["FunctionDefinition"]
        Schema["Parameters (JSON Schema)"]
    end
    
    subgraph "Model Response"
        CCM["ChatCompletionMessage"]
        ToolCalls["ToolCalls[]"]
        TC["ToolCall"]
        FC["FunctionCall"]
    end
    
    subgraph "Tool Execution"
        ToolResponse["Tool Response"]
        ToolMessage["Message with Role='tool'"]
    end
    
    CCR --> Tools
    CCR --> ToolChoice
    CCR --> Messages
    
    Tools --> Tool
    Tool --> FD
    FD --> Schema
    
    CCM --> ToolCalls
    ToolCalls --> TC
    TC --> FC
    
    ToolResponse --> ToolMessage
    ToolMessage --> Messages
```

Sources: [chat.go:190-323](), [chat.go:95-120]()

## Function Definitions and JSON Schema

Function definitions specify the interface for callable functions using JSON Schema to describe parameters. The `FunctionDefinition` struct [chat.go:366-376]() contains:

| Field | Type | Description |
|-------|------|-------------|
| `Name` | `string` | Function name identifier |
| `Description` | `string` | Human-readable function description |
| `Parameters` | `any` | JSON Schema defining function parameters |
| `Strict` | `bool` | Enables strict schema validation for structured outputs |

The `Parameters` field accepts multiple formats:
- `json.RawMessage` for raw JSON schemas
- `*jsonschema.Definition` for structured schema definitions
- Any Go struct that marshals to valid JSON Schema

When `Strict` is enabled, the model guarantees output conformance to the schema, useful for reliable structured data extraction.

**Diagram: Schema Definition Flow**
```mermaid
graph TB
    subgraph "Input Options"
        GoStruct["Go Struct with tags"]
        RawJSON["json.RawMessage"]
        ManualDef["jsonschema.Definition"]
    end
    
    subgraph "Schema Generation"
        GenFunc["GenerateSchemaForType()"]
        Reflection["reflectSchema()"]
    end
    
    subgraph "FunctionDefinition"
        FD["FunctionDefinition"]
        Name["Name: string"]
        Params["Parameters: any"]
        Strict["Strict: bool"]
    end
    
    GoStruct --> GenFunc
    GenFunc --> Reflection
    Reflection --> ManualDef
    
    RawJSON --> Params
    ManualDef --> Params
    
    Params --> FD
    Name --> FD
    Strict --> FD
```

The `jsonschema.Definition` struct [jsonschema/json.go:29-56]() provides structured schema building with:
- `Type`: Data type (Object, String, Integer, Number, Array, Boolean, Null)
- `Properties`: Map of property names to nested definitions
- `Required`: Array of required property names
- `Items`: Schema for array elements
- `Enum`: Restricted set of allowed values
- `Description`: Field documentation
- `AdditionalProperties`: Controls extra properties handling
- `Ref` and `Defs`: Support for schema references and reusable definitions

Sources: [chat.go:366-376](), [jsonschema/json.go:15-56](), [jsonschema/json.go:74-103]()

## Tool Integration

Tools wrap function definitions and specify their type. The current implementation supports function-type tools:

The `Tool` struct encapsulates function definitions:
- `Type`: Currently only supports `ToolTypeFunction` 
- `Function`: Points to a `FunctionDefinition`

Tool choice controls which tools the model can invoke:
- String values: `"none"`, `"auto"`, `"required"`
- `ToolChoice` struct: Specifies exact function to call

Sources: [chat.go:299-311](), [chat.go:262-268]()

## Structured Outputs with JSON Schema

Structured outputs ensure model responses conform to predefined schemas using the `ResponseFormat` field in `ChatCompletionRequest` [chat.go:280]():

**Diagram: Response Format Configuration**
```mermaid
graph TB
    subgraph "ChatCompletionRequest"
        CCR["ChatCompletionRequest"]
        RF["ResponseFormat"]
    end
    
    subgraph "ChatCompletionResponseFormat"
        Type["Type: ChatCompletionResponseFormatType"]
        JSONSchema["JSONSchema: *ChatCompletionResponseFormatJSONSchema"]
    end
    
    subgraph "ChatCompletionResponseFormatJSONSchema"
        Name["Name: string"]
        Description["Description: string"]
        Schema["Schema: json.Marshaler"]
        Strict["Strict: bool"]
    end
    
    subgraph "Response Processing"
        Response["ChatCompletionResponse"]
        Content["Message.Content: string (JSON)"]
        Unmarshal["schema.Unmarshal()"]
        ValidatedStruct["Validated Go struct"]
    end
    
    CCR --> RF
    RF --> Type
    RF --> JSONSchema
    
    JSONSchema --> Name
    JSONSchema --> Description
    JSONSchema --> Schema
    JSONSchema --> Strict
    
    Response --> Content
    Content --> Unmarshal
    Schema --> Unmarshal
    Unmarshal --> ValidatedStruct
```

The `ChatCompletionResponseFormat` struct [chat.go:214-217]() supports three response format types:

| Type Constant | Value | Description |
|---------------|-------|-------------|
| `ChatCompletionResponseFormatTypeText` | `"text"` | Plain text responses (default) |
| `ChatCompletionResponseFormatTypeJSONObject` | `"json_object"` | Valid JSON object without strict schema |
| `ChatCompletionResponseFormatTypeJSONSchema` | `"json_schema"` | Structured JSON conforming to provided schema |

The `ChatCompletionResponseFormatJSONSchema` struct [chat.go:219-224]() enables strict schema enforcement:
- `Name`: Identifies the response schema
- `Description`: Describes the schema purpose
- `Schema`: A `json.Marshaler` (typically `*jsonschema.Definition`) defining the structure
- `Strict`: When `true`, guarantees response conforms to schema

The `Definition.Unmarshal()` method [jsonschema/json.go:70-72]() validates and unmarshals the JSON response against the schema, providing compile-time type safety.

Sources: [chat.go:206-249](), [chat.go:280](), [jsonschema/json.go:70-72]()

## Tool Call Execution Flow

The complete function calling flow involves multiple request-response cycles:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "openai.Client"
    participant API as "OpenAI API"
    participant Tool as "External Tool"
    
    App->>Client: "CreateChatCompletion with Tools"
    Client->>API: "POST /chat/completions"
    API->>Client: "Response with ToolCalls"
    Client->>App: "ChatCompletionResponse"
    
    App->>Tool: "Execute function(arguments)"
    Tool->>App: "Tool result"
    
    App->>Client: "CreateChatCompletion with tool response"
    Note over App,Client: "Message with Role='tool'"
    Client->>API: "POST /chat/completions"
    API->>Client: "Final response"
    Client->>App: "ChatCompletionResponse"
```

The flow involves:
1. Initial request with tool definitions
2. Model responds with `ToolCalls` if functions should be invoked
3. Application executes tools and provides results as tool messages
4. Model generates final response based on tool results

Sources: [chat.go:113-119](), [api_integration_test.go:240-314]()

## JSON Schema Generation

The `jsonschema` package provides reflection-based utilities for generating JSON schemas from Go types.

### Core Functions

| Function | Signature | Purpose |
|----------|-----------|---------|
| `GenerateSchemaForType()` | `func(v any) (*Definition, error)` | Generates schema from any Go type [jsonschema/json.go:74-103]() |
| `reflectSchema()` | `func(t reflect.Type, defs map[string]Definition) (*Definition, error)` | Internal reflection-based schema generation [jsonschema/json.go:105-156]() |
| `Definition.Unmarshal()` | `func(content string, v any) error` | Validates JSON against schema and unmarshals [jsonschema/json.go:70-72]() |
| `Definition.MarshalJSON()` | Standard JSON marshaling with property initialization [jsonschema/json.go:58-68]() |

### Type Mapping

Go types automatically map to JSON Schema types [jsonschema/json.go:108-154]():

| Go Type | JSON Schema Type | Example |
|---------|------------------|---------|
| `string` | `jsonschema.String` | Text fields |
| `int`, `int8`, `int16`, `int32`, `int64`, `uint*` | `jsonschema.Integer` | Whole numbers |
| `float32`, `float64` | `jsonschema.Number` | Decimal numbers |
| `bool` | `jsonschema.Boolean` | True/false values |
| `[]T`, `[N]T` | `jsonschema.Array` | Lists with item schema |
| `struct` | `jsonschema.Object` | Complex objects with properties |
| `*T` | Schema of `T` | Pointer handling |

### Struct Tag Support

Struct tags control schema generation behavior [jsonschema/json.go:166-207]():

| Tag | Format | Effect |
|-----|--------|--------|
| `json:"fieldName"` | Standard JSON tag | Sets property name in schema |
| `json:",omitempty"` | JSON omit tag | Marks field as optional (not required) |
| `json:"-"` | JSON ignore | Excludes field from schema |
| `description:"text"` | Custom tag | Adds field description to schema |
| `required:"true"` | Custom tag | Explicitly marks field as required |
| `required:"false"` | Custom tag | Explicitly marks field as optional |
| `enum:"val1,val2"` | Custom tag | Restricts field to enumerated values |
| `nullable:"true"` | Custom tag | Marks field as nullable |

### Schema Reference Handling

Named structs generate reusable definitions stored in `$defs` [jsonschema/json.go:125-134]():
- First occurrence creates definition in `$defs` map
- Subsequent uses reference via `$ref: "#/$defs/TypeName"`
- Handles circular references (e.g., self-referential structs)
- Root-level references are automatically flattened [jsonschema/json.go:86-100]()

**Example: Recursive Schema Generation**
```mermaid
graph TB
    subgraph "Input Struct"
        Person["type Person struct"]
        NameField["Name: string"]
        Friends["Friends: []Person"]
    end
    
    subgraph "Generated Schema"
        Root["Root Definition"]
        PersonDef["$defs/Person"]
        Ref["$ref: #/$defs/Person"]
    end
    
    Person --> Root
    NameField --> Root
    Friends --> Ref
    Ref --> PersonDef
    PersonDef -.->|"Circular reference"| Ref
```

Sources: [jsonschema/json.go:15-236](), [jsonschema/json_test.go:197-653]()

## Legacy Function Calling

The library maintains backward compatibility with deprecated function calling fields:

| Deprecated Field | Modern Replacement |
|------------------|-------------------|
| `Functions` | `Tools` |
| `FunctionCall` | `ToolChoice` |
| `FunctionDefine` | `FunctionDefinition` |

The deprecated `Functions` field accepts `[]FunctionDefinition` directly, while the modern `Tools` field wraps functions in `Tool` structs. Message handling for function calls uses the same `FunctionCall` structure in both approaches.

Sources: [chat.go:259-261](), [chat.go:325]()

## Practical Implementation Examples

The integration tests demonstrate real-world usage patterns for both structured outputs and function calling scenarios, showing schema generation from Go structs and complete tool execution workflows.

Sources: [api_integration_test.go:183-238](), [api_integration_test.go:240-314]()

---

# Page: Assistants API

# Assistants API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example_test.go](example_test.go)
- [run.go](run.go)
- [run_test.go](run_test.go)
- [thread.go](thread.go)
- [thread_test.go](thread_test.go)

</details>



The Assistants API provides a comprehensive framework for building conversational AI applications with persistent state, tool integration, and advanced execution control. This API enables creation of AI assistants that can maintain context across multiple interactions, execute code, search files, and integrate with external functions.

For basic text generation without persistent state, see [Chat Completions API](#3.1). For function calling in chat completions, see [Function Calling and Structured Outputs](#5.1). For file management operations, see [File Management](#6).

## Architecture Overview

The Assistants API consists of four primary entities that work together to provide stateful conversational AI capabilities:

```mermaid
graph TB
    subgraph "Assistant Entity"
        Assistant["Assistant<br/>ID, Model, Instructions"]
        AssistantTools["AssistantTool[]<br/>Functions, CodeInterpreter, FileSearch"]
        AssistantResources["AssistantToolResource<br/>Files, VectorStores"]
    end
    
    subgraph "Thread Entity"  
        Thread["Thread<br/>ID, Metadata, ToolResources"]
        ThreadMessages["ThreadMessage[]<br/>User/Assistant Messages"]
        ThreadAttachments["ThreadAttachment[]<br/>File Attachments"]
    end
    
    subgraph "Run Entity"
        Run["Run<br/>ID, Status, AssistantID, ThreadID"]
        RunSteps["RunStep[]<br/>MessageCreation, ToolCalls"]
        RunRequiredAction["RunRequiredAction<br/>SubmitToolOutputs"]
    end
    
    subgraph "Message Entity"
        Message["Message<br/>ID, Role, Content, ThreadID"]
        MessageContent["MessageContent[]<br/>Text, Images, Files"]
        MessageFiles["MessageFile[]<br/>Attached Files"]
    end
    
    Assistant --> Thread
    Thread --> Run
    Thread --> ThreadMessages
    ThreadMessages --> Message
    Run --> RunSteps
    Assistant --> AssistantTools
    Assistant --> AssistantResources
    Message --> MessageContent
    Message --> MessageFiles
    
    style Assistant fill:#f9f9f9
    style Thread fill:#f9f9f9  
    style Run fill:#f9f9f9
    style Message fill:#f9f9f9
```

**Sources:** [assistant.go:16-33](), [thread.go:12-20](), [run.go:10-42](), [messages.go:14-27]()

## Assistant Management

Assistants are persistent AI entities configured with specific models, instructions, and tools. The `Assistant` struct defines the core properties and capabilities.

### Assistant Structure and Configuration

| Field | Type | Purpose |
|-------|------|---------|
| `ID` | `string` | Unique assistant identifier |
| `Model` | `string` | AI model (GPT-4, GPT-3.5-turbo, etc.) |
| `Instructions` | `*string` | System-level behavior instructions |
| `Tools` | `[]AssistantTool` | Available tools (functions, code interpreter, file search) |
| `ToolResources` | `*AssistantToolResource` | File and vector store resources |
| `Temperature` | `*float32` | Response randomness control |

**Sources:** [assistant.go:16-33]()

### Assistant Tool Types

The library supports three tool types via the `AssistantToolType` constants:

```mermaid
graph LR
    Tools["AssistantTool"]
    
    Tools --> CodeInterpreter["AssistantToolTypeCodeInterpreter<br/>Execute Python code"]
    Tools --> FileSearch["AssistantToolTypeFileSearch<br/>Search uploaded files"]  
    Tools --> Function["AssistantToolTypeFunction<br/>Call external functions"]
    
    CodeInterpreter --> CodeFiles["AssistantToolCodeInterpreter<br/>FileIDs[]"]
    FileSearch --> SearchStores["AssistantToolFileSearch<br/>VectorStoreIDs[]"]
    Function --> FuncDef["FunctionDefinition<br/>Name, Parameters, Description"]
```

**Sources:** [assistant.go:35-47](), [assistant.go:49-60]()

### Assistant API Operations

The client provides full CRUD operations for assistant management:

| Method | Function | Purpose |
|--------|----------|---------|
| Create | `CreateAssistant(ctx, AssistantRequest)` | Create new assistant |
| Retrieve | `RetrieveAssistant(ctx, assistantID)` | Get assistant by ID |
| Modify | `ModifyAssistant(ctx, assistantID, AssistantRequest)` | Update assistant configuration |
| Delete | `DeleteAssistant(ctx, assistantID)` | Remove assistant |
| List | `ListAssistants(ctx, limit, order, after, before)` | Paginated assistant listing |

**Sources:** [assistant.go:137-234]()

## Thread and Conversation Management

Threads represent individual conversation contexts that maintain message history and execution state. Each thread can contain multiple messages and runs.

### Thread Lifecycle

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "OpenAI Client"
    participant Thread as "Thread Entity"
    participant Messages as "Message Storage"
    
    Client->>API: CreateThread(ThreadRequest)
    API->>Thread: Initialize with Messages, Metadata
    Thread-->>API: Thread{ID, CreatedAt}
    API-->>Client: Thread Response
    
    Client->>API: CreateMessage(threadID, MessageRequest)
    API->>Messages: Store Message in Thread
    Messages-->>API: Message{ID, Content, Role}
    API-->>Client: Message Response
    
    Client->>API: ModifyThread(threadID, ModifyThreadRequest)
    API->>Thread: Update Metadata, ToolResources
    Thread-->>API: Updated Thread
    API-->>Client: Thread Response
    
    Client->>API: DeleteThread(threadID)
    API->>Thread: Mark as Deleted
    Thread-->>API: ThreadDeleteResponse
    API-->>Client: Deletion Confirmation
```

**Sources:** [thread.go:115-171](), [messages.go:91-224]()

### Thread Resource Management

Threads support tool-specific resources through the `ToolResources` structure:

| Resource Type | Structure | Purpose |
|---------------|-----------|---------|
| Code Interpreter | `CodeInterpreterToolResources` | File IDs for code execution |
| File Search | `FileSearchToolResources` | Vector store IDs for document search |

**Sources:** [thread.go:28-39](), [thread.go:41-59]()

## Run Execution and Lifecycle

Runs represent individual execution instances where an assistant processes thread messages and generates responses. Each run follows a defined lifecycle with multiple possible states.

### Run Status Flow

```mermaid
stateDiagram-v2
    [*] --> RunStatusQueued: CreateRun()
    RunStatusQueued --> RunStatusInProgress: Processing starts
    RunStatusInProgress --> RunStatusRequiresAction: Tool calls needed
    RunStatusInProgress --> RunStatusCompleted: Success
    RunStatusInProgress --> RunStatusFailed: Error occurred
    RunStatusInProgress --> RunStatusIncomplete: Token limits
    RunStatusInProgress --> RunStatusCancelling: CancelRun()
    
    RunStatusRequiresAction --> RunStatusInProgress: SubmitToolOutputs()
    RunStatusCancelling --> RunStatusCancelled: Cancellation complete
    RunStatusFailed --> [*]
    RunStatusCompleted --> [*]
    RunStatusIncomplete --> [*]
    RunStatusCancelled --> [*]
    RunStatusQueued --> RunStatusExpired: Timeout
    RunStatusExpired --> [*]
```

**Sources:** [run.go:44-56]()

### Run Operations and Control

| Method | Function | Purpose |
|--------|----------|---------|
| Create | `CreateRun(ctx, threadID, RunRequest)` | Start new execution |
| Retrieve | `RetrieveRun(ctx, threadID, runID)` | Get run status and details |
| Modify | `ModifyRun(ctx, threadID, runID, RunModifyRequest)` | Update run metadata |
| Cancel | `CancelRun(ctx, threadID, runID)` | Stop execution |
| List | `ListRuns(ctx, threadID, Pagination)` | Get thread's runs |
| Submit Tools | `SubmitToolOutputs(ctx, threadID, runID, request)` | Provide tool results |

**Sources:** [run.go:234-374]()

### Run Steps and Execution Details

Each run contains multiple steps tracked via `RunStep` entities:

```mermaid
graph TD
    Run["Run Execution"]
    
    Run --> MessageStep["RunStepTypeMessageCreation<br/>Assistant message generation"]
    Run --> ToolStep["RunStepTypeToolCalls<br/>Function/tool execution"]
    
    MessageStep --> MessageDetails["StepDetailsMessageCreation<br/>MessageID"]
    ToolStep --> ToolDetails["ToolCall[]<br/>Function calls with parameters"]
    
    subgraph "Step Status"
        InProgress["RunStepStatusInProgress"]
        Completed["RunStepStatusCompleted"] 
        Failed["RunStepStatusFailed"]
        Cancelled["RunStepStatusCancelling"]
        Expired["RunStepStatusExpired"]
    end
```

**Sources:** [run.go:169-214](), [run.go:189-204]()

## Message Handling and Content Types

Messages are the fundamental communication units within threads, supporting various content types and file attachments.

### Message Structure and Content

The `Message` entity supports rich content through the `MessageContent` array:

| Content Type | Structure | Description |
|--------------|-----------|-------------|
| Text | `MessageText` | Plain text with annotations |
| Image File | `ImageFile` | File-based images |
| Image URL | `ImageURL` | URL-referenced images |

**Sources:** [messages.go:40-58]()

### Message Operations

```mermaid
graph LR
    subgraph "Message API Operations"
        Create["CreateMessage<br/>POST /threads/{id}/messages"]
        List["ListMessage<br/>GET /threads/{id}/messages"]
        Retrieve["RetrieveMessage<br/>GET /threads/{id}/messages/{id}"]
        Modify["ModifyMessage<br/>POST /threads/{id}/messages/{id}"]
        Delete["DeleteMessage<br/>DELETE /threads/{id}/messages/{id}"]
    end
    
    subgraph "Message Files"
        ListFiles["ListMessageFiles<br/>GET /threads/{id}/messages/{id}/files"]
        RetrieveFile["RetrieveMessageFile<br/>GET /threads/{id}/messages/{id}/files/{id}"]
    end
    
    Create --> MessageRequest["MessageRequest<br/>Role, Content, FileIds, Attachments"]
    List --> MessagesList["MessagesList<br/>Messages[], Pagination"]
    Retrieve --> Message["Message<br/>Content[], FileIds[], Metadata"]
    Modify --> Message
    Delete --> MessageDeletionStatus["MessageDeletionStatus<br/>Deleted: bool"]
```

**Sources:** [messages.go:91-224]()

## Tool Integration and Required Actions

When runs encounter tool calls, they enter a `RunStatusRequiresAction` state requiring client intervention through the tool output submission mechanism.

### Tool Call Resolution Flow

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Run as "Run Execution"
    participant Tools as "External Tools"
    
    Client->>Run: CreateRun(RunRequest)
    Run-->>Client: Run{Status: "in_progress"}
    
    Note over Run: Processing encounters tool call
    Run-->>Client: Run{Status: "requires_action"}
    
    Client->>Client: Extract ToolCalls from RequiredAction
    
    loop For each ToolCall
        Client->>Tools: Execute function with parameters
        Tools-->>Client: Function result
    end
    
    Client->>Run: SubmitToolOutputs(ToolOutput[])
    Run-->>Client: Run{Status: "in_progress"}
    
    Note over Run: Continues processing with tool results
    Run-->>Client: Run{Status: "completed"}
```

**Sources:** [run.go:58-71](), [run.go:155-162](), [run.go:336-355]()

### Tool Output Structure

Tool outputs are submitted via the `SubmitToolOutputsRequest`:

| Field | Type | Purpose |
|-------|------|---------|
| `ToolOutputs` | `[]ToolOutput` | Array of tool call results |
| `ToolCallID` | `string` | Matches original tool call ID |
| `Output` | `any` | Tool execution result |

**Sources:** [run.go:155-162]()

## Error Handling and Status Management

The Assistants API provides comprehensive error reporting through run status tracking and error details.

### Error Types and Recovery

| Error Code | Constant | Description | Recovery Strategy |
|------------|----------|-------------|-------------------|
| Server Error | `RunErrorServerError` | OpenAI service issues | Retry with backoff |
| Rate Limit | `RunErrorRateLimitExceeded` | API quota exceeded | Implement rate limiting |

**Sources:** [run.go:73-83]()

### Status Monitoring Pattern

```mermaid
graph TD
    StartRun["CreateRun()"] --> CheckStatus{"Check Run.Status"}
    
    CheckStatus --> Queued["RunStatusQueued<br/>Wait and poll"]
    CheckStatus --> InProgress["RunStatusInProgress<br/>Wait and poll"] 
    CheckStatus --> RequiresAction["RunStatusRequiresAction<br/>Handle tool calls"]
    CheckStatus --> Completed["RunStatusCompleted<br/>Process results"]
    CheckStatus --> Failed["RunStatusFailed<br/>Handle error"]
    CheckStatus --> Cancelled["RunStatusCancelled<br/>Clean up"]
    CheckStatus --> Incomplete["RunStatusIncomplete<br/>Check token limits"]
    CheckStatus --> Expired["RunStatusExpired<br/>Restart if needed"]
    
    Queued --> CheckStatus
    InProgress --> CheckStatus
    RequiresAction --> SubmitTools["SubmitToolOutputs()"]
    SubmitTools --> CheckStatus
    
    Failed --> ErrorHandling["Process Run.LastError"]
    Incomplete --> TokenManagement["Adjust MaxPromptTokens<br/>MaxCompletionTokens"]
```

**Sources:** [run.go:44-56](), [run.go:73-83]()

## Advanced Usage Patterns

### Create Thread and Run Pattern

For simplified workflows, the API provides `CreateThreadAndRun` to atomically create both entities:

```mermaid
graph LR
    Request["CreateThreadAndRunRequest"] --> ThreadPart["ThreadRequest<br/>Messages, Metadata"]
    Request --> RunPart["RunRequest<br/>AssistantID, Instructions"]
    
    ThreadPart --> Thread["Thread Creation"]
    RunPart --> Run["Run Creation"]
    
    Thread --> AtomicOp["Atomic Operation"]
    Run --> AtomicOp
    AtomicOp --> Result["Run Response<br/>with ThreadID populated"]
```

**Sources:** [run.go:164-167](), [run.go:376-393]()

### Pagination and Listing

All list operations support consistent pagination through the `Pagination` structure:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `Limit` | `*int` | Maximum items per page |
| `Order` | `*string` | Sort order ("asc" or "desc") |
| `After` | `*string` | Cursor for next page |
| `Before` | `*string` | Cursor for previous page |

**Sources:** [run.go:227-232](), [run.go:298-334]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client.go](client.go)
- [client_test.go](client_test.go)
- [example_test.go](example_test.go)

</details>



## Purpose and Scope

This page documents the error handling mechanisms in the go-openai library, including error types, validation strategies, and handling patterns. The library implements a multi-layered error handling approach that catches issues at different stages: pre-request validation, HTTP communication, and runtime processing.

For information about model-specific validation constraints (particularly for reasoning models like O1, O3, O4, and GPT-5), see [Model-Specific Constraints](#3.4). For streaming-specific error scenarios, see [Streaming Responses](#3.3).

---

## Error Types

The library defines several error types to represent different failure modes. These types enable precise error handling and appropriate recovery strategies.

### APIError

`APIError` represents structured errors returned by the OpenAI API. This type contains detailed information about API-level failures and is the primary error type for production error handling.

**Key Fields:**
- `HTTPStatusCode` - HTTP status code from the response
- `HTTPStatus` - HTTP status text
- `Code` - API-specific error code (e.g., "invalid_api_key", "rate_limit_exceeded")
- `Message` - Human-readable error message
- `Type` - Error category (e.g., "invalid_request_error", "server_error")
- `Param` - Parameter that caused the error (when applicable)

The `APIError` type is extracted from the API's JSON error response when the HTTP status indicates failure. [client.go:309-332]()

**Example Structure:**
```json
{
  "error": {
    "message": "You didn't provide an API key",
    "type": "invalid_request_error",
    "param": null,
    "code": null
  }
}
```

### RequestError

`RequestError` represents errors that occur during HTTP request processing but don't contain structured API error information. This typically occurs when:
- The response body cannot be parsed as JSON
- The API returns non-JSON content (e.g., HTML error pages)
- Network-level errors occur during body reading

**Key Fields:**
- `HTTPStatusCode` - HTTP status code
- `HTTPStatus` - HTTP status text
- `Err` - Underlying error
- `Body` - Raw response body (for debugging)

When the API returns an error response that cannot be unmarshaled into `ErrorResponse`, or when `ErrorResponse.Error` is nil, the library wraps the failure in a `RequestError`. [client.go:317-326]()

### Validation Errors

The library defines several sentinel errors for pre-request validation failures. These errors are returned before any HTTP request is made, enabling early detection of configuration issues.

| Error Constant | Purpose | Trigger Condition |
|---------------|---------|-------------------|
| `ErrCompletionUnsupportedModel` | Model not supported for completions | Using invalid model with `CreateCompletion` |
| `ErrChatCompletionInvalidModel` | Model not supported for chat | Using invalid model with `CreateChatCompletion` |
| `ErrCompletionStreamNotSupported` | Model doesn't support streaming | Attempting to stream with non-streaming model |
| `ErrChatCompletionStreamNotSupported` | Chat model doesn't support streaming | Attempting chat stream with non-streaming model |
| `ErrCompletionRequestPromptTypeNotSupported` | Invalid prompt type | Prompt is not string or []string |
| `ErrReasoningModelMaxTokensDeprecated` | Deprecated parameter used | Using `MaxTokens` with O1/O3/O4/GPT-5 models |
| `ErrReasoningModelLimitationsLogprobs` | Unsupported parameter | Using `LogProbs` with reasoning models |
| `ErrReasoningModelLimitationsOther` | Fixed parameters violated | Modifying temperature, top_p, etc. for reasoning models |
| `ErrTooManyEmptyStreamMessages` | Stream connection issue | Receiving 300+ consecutive empty messages |

Sources: [client.go:309-332](), [client_test.go:137-264](), architecture diagram 6

---

## Error Flow Architecture

```mermaid
flowchart TB
    Request["API Request"]
    
    subgraph "Pre-Request Validation"
        ModelCheck["Model Compatibility<br/>checkEndpointSupportsModel"]
        PromptCheck["Prompt Type Validation<br/>checkPromptType"]
        ReasoningCheck["ReasoningValidator<br/>validateReasoningModel"]
    end
    
    subgraph "Validation Error Outcomes"
        ErrModel["ErrCompletionUnsupportedModel<br/>ErrChatCompletionInvalidModel"]
        ErrPrompt["ErrCompletionRequestPromptTypeNotSupported"]
        ErrReasoning["ErrReasoningModelMaxTokensDeprecated<br/>ErrReasoningModelLimitationsLogprobs<br/>ErrReasoningModelLimitationsOther"]
    end
    
    subgraph "HTTP Layer"
        SendReq["sendRequest / sendRequestStream"]
        StatusCheck{"isFailureStatusCode<br/>status < 200 or >= 400"}
        HandleErr["handleErrorResp"]
    end
    
    subgraph "Error Response Processing"
        ReadBody["io.ReadAll response body"]
        ParseJSON{"json.Unmarshal<br/>into ErrorResponse"}
        CreateAPIErr["Return APIError<br/>with structured details"]
        CreateReqErr["Return RequestError<br/>with raw body"]
    end
    
    subgraph "Stream Errors"
        StreamRecv["stream.Recv loop"]
        EmptyCounter["Empty message counter"]
        JSONParse{"JSON unmarshal"}
        StreamEOF["io.EOF on [DONE]"]
    end
    
    Request --> ModelCheck
    Request --> PromptCheck
    Request --> ReasoningCheck
    
    ModelCheck -->|Invalid| ErrModel
    PromptCheck -->|Invalid| ErrPrompt
    ReasoningCheck -->|Invalid| ErrReasoning
    
    ModelCheck -->|Valid| SendReq
    PromptCheck -->|Valid| SendReq
    ReasoningCheck -->|Valid| SendReq
    
    SendReq --> StatusCheck
    StatusCheck -->|Failure| HandleErr
    StatusCheck -->|Success| Success["Return Response"]
    
    HandleErr --> ReadBody
    ReadBody -->|Error| CreateReqErr
    ReadBody -->|Success| ParseJSON
    
    ParseJSON -->|Success + Error field| CreateAPIErr
    ParseJSON -->|Failure or nil Error| CreateReqErr
    
    SendReq --> StreamRecv
    StreamRecv --> EmptyCounter
    StreamRecv --> JSONParse
    StreamRecv --> StreamEOF
    
    EmptyCounter -->|"> 300 empty"| ErrEmpty["ErrTooManyEmptyStreamMessages"]
    JSONParse -->|Parse Error| JSONErr["JSON syntax error"]
    
    ErrModel --> ClientCode["Client Code"]
    ErrPrompt --> ClientCode
    ErrReasoning --> ClientCode
    CreateAPIErr --> ClientCode
    CreateReqErr --> ClientCode
    ErrEmpty --> ClientCode
    JSONErr --> ClientCode
    StreamEOF --> ClientCode
    Success --> ClientCode
```

Sources: [client.go:130-156](), [client.go:174-195](), [client.go:309-332](), architecture diagram 2, architecture diagram 6

---

## HTTP Error Handling

### Status Code Checking

The library uses `isFailureStatusCode()` to determine if an HTTP response represents an error. Any status code outside the 200-399 range is considered a failure. [client.go:219-221]()

```go
func isFailureStatusCode(resp *http.Response) bool {
    return resp.StatusCode < http.StatusOK || resp.StatusCode >= http.StatusBadRequest
}
```

This check is performed in:
- `sendRequest()` - for standard API calls [client.go:151-152]()
- `sendRequestRaw()` - for raw response handling [client.go:164-166]()
- `sendRequestStream()` - for streaming responses [client.go:184-186]()

### Error Response Parsing

When a failure status code is detected, `handleErrorResp()` processes the response body. [client.go:309-332]()

**Error Response Parsing Flow:**

```mermaid
flowchart TB
    Start["handleErrorResp called"]
    ReadBody["io.ReadAll response body"]
    
    ReadFail{"Read<br/>Success?"}
    
    Unmarshal["json.Unmarshal into ErrorResponse"]
    
    UnmarshalCheck{"Unmarshal success<br/>AND<br/>errRes.Error != nil"}
    
    BuildAPIErr["Populate APIError:<br/>- HTTPStatus<br/>- HTTPStatusCode<br/>- Return errRes.Error"]
    
    BuildReqErr["Create RequestError:<br/>- HTTPStatus<br/>- HTTPStatusCode<br/>- Err (from unmarshal or errRes.Error)<br/>- Body (raw bytes)"]
    
    ReturnAPI["Return APIError"]
    ReturnReq["Return RequestError"]
    
    Start --> ReadBody
    ReadBody --> ReadFail
    
    ReadFail -->|"Error"| ReturnErrRead["Return read error"]
    ReadFail -->|"Success"| Unmarshal
    
    Unmarshal --> UnmarshalCheck
    
    UnmarshalCheck -->|"Yes"| BuildAPIErr
    UnmarshalCheck -->|"No"| BuildReqErr
    
    BuildAPIErr --> ReturnAPI
    BuildReqErr --> ReturnReq
```

### Common HTTP Status Codes

The following table shows common error scenarios and their HTTP status codes:

| Status Code | Scenario | Error Type | Recommended Action |
|------------|----------|------------|-------------------|
| 401 | Invalid API key or authentication | `APIError` | Check authentication credentials (do not retry) |
| 401 | Azure access denied (firewall) | `APIError` | Verify network configuration |
| 429 | Rate limit exceeded | `APIError` | Implement exponential backoff and retry |
| 500 | OpenAI server error | `APIError` | Retry with backoff |
| 503 | Model overloaded | `APIError` | Wait and retry |
| 413 | Request entity too large | `RequestError` (HTML response) | Reduce request size |

Sources: [client.go:309-332](), [client_test.go:137-264](), [README.md:711-732]()

---

## Pre-Request Validation

The library performs validation before sending HTTP requests to catch configuration errors early. This reduces unnecessary API calls and provides clearer error messages.

### Model Compatibility Validation

```mermaid
graph TB
    subgraph "Completion API"
        CompReq["CompletionRequest"]
        CompModel{"checkEndpointSupportsModel"}
        CompValid["Proceed to HTTP"]
        CompErr["ErrCompletionUnsupportedModel"]
    end
    
    subgraph "Chat Completion API"
        ChatReq["ChatCompletionRequest"]
        ChatModel{"checkEndpointSupportsModel"}
        ChatValid["Proceed to HTTP"]
        ChatErr["ErrChatCompletionInvalidModel"]
    end
    
    subgraph "Streaming Validation"
        StreamReq["Stream = true"]
        StreamCheck{"Model supports streaming?"}
        StreamValid["Create stream"]
        StreamErrComp["ErrCompletionStreamNotSupported"]
        StreamErrChat["ErrChatCompletionStreamNotSupported"]
    end
    
    CompReq --> CompModel
    CompModel -->|"Valid"| CompValid
    CompModel -->|"Invalid"| CompErr
    
    ChatReq --> ChatModel
    ChatModel -->|"Valid"| ChatValid
    ChatModel -->|"Invalid"| ChatErr
    
    CompValid --> StreamReq
    ChatValid --> StreamReq
    
    StreamReq --> StreamCheck
    StreamCheck -->|"Yes"| StreamValid
    StreamCheck -->|"No (Completion)"| StreamErrComp
    StreamCheck -->|"No (Chat)"| StreamErrChat
```

### Prompt Type Validation

For the legacy Completions API, the `Prompt` field must be either a `string` or `[]string`. Other types trigger `ErrCompletionRequestPromptTypeNotSupported`. [client_test.go:478-486]()

```go
// Valid prompt types
prompt := "single string prompt"
prompts := []string{"first prompt", "second prompt"}

// Invalid - will return error before HTTP request
invalidPrompt := 12345
_, err := client.CreateCompletion(ctx, CompletionRequest{Prompt: invalidPrompt})
// err == ErrCompletionRequestPromptTypeNotSupported
```

### Reasoning Model Validation

Models in the O1, O3, O4, and GPT-5 families have specific constraints enforced by `ReasoningValidator`. These constraints align with OpenAI's API requirements for reasoning models. Detailed coverage is in [Model-Specific Constraints](#3.4).

**Enforced Constraints:**
- `MaxTokens` is deprecated; use `MaxCompletionTokens` instead
- `LogProbs` and `TopLogProbs` are unsupported
- Sampling parameters are fixed: `Temperature=1`, `TopP=1`, `N=1`, `FrequencyPenalty=0`, `PresencePenalty=0`

Violations return specific error constants:
- `ErrReasoningModelMaxTokensDeprecated`
- `ErrReasoningModelLimitationsLogprobs`
- `ErrReasoningModelLimitationsOther`

Sources: [client_test.go:266-486](), architecture diagram 6

---

## Streaming Error Handling

Streaming APIs have additional error scenarios beyond standard request/response flows.

### Stream-Specific Errors

```mermaid
flowchart TB
    CreateStream["CreateCompletionStream<br/>or<br/>CreateChatCompletionStream"]
    
    InitCheck{"Initial HTTP<br/>error?"}
    InitErr["Return error immediately<br/>No stream created"]
    
    StreamLoop["stream.Recv loop"]
    
    subgraph "Stream Processing"
        ReadLine["bufio.Reader.ReadBytes"]
        ParseSSE["Parse SSE event"]
        CheckDone{"Line contains<br/>[DONE]?"}
        UnmarshalJSON["json.Unmarshal into response type"]
        EmptyCheck{"Response empty?"}
        CountEmpty["Increment emptyMessagesCount"]
        CountCheck{"Count >= 300?"}
    end
    
    EOFOK["Return io.EOF<br/>(normal completion)"]
    TooManyEmpty["Return ErrTooManyEmptyStreamMessages"]
    JSONErr["Return JSON unmarshal error"]
    APIErr["Parse and return API error<br/>from stream event"]
    ValidChunk["Return response chunk"]
    
    CreateStream --> InitCheck
    InitCheck -->|"Yes"| InitErr
    InitCheck -->|"No"| StreamLoop
    
    StreamLoop --> ReadLine
    ReadLine --> ParseSSE
    ParseSSE --> CheckDone
    
    CheckDone -->|"Yes"| EOFOK
    CheckDone -->|"No"| UnmarshalJSON
    
    UnmarshalJSON -->|"Error"| JSONErr
    UnmarshalJSON -->|"Success"| EmptyCheck
    
    EmptyCheck -->|"Yes"| CountEmpty
    EmptyCheck -->|"No"| ValidChunk
    
    CountEmpty --> CountCheck
    CountCheck -->|"Yes"| TooManyEmpty
    CountCheck -->|"No"| StreamLoop
    
    ValidChunk --> StreamLoop
```

### Empty Message Limit

The library tracks consecutive empty messages in a stream to detect connection issues. If 300 consecutive empty messages are received, the stream returns `ErrTooManyEmptyStreamMessages`. This limit is configurable via `ClientConfig.EmptyMessagesLimit`. [client.go:188]()

**Default Configuration:**
```go
config := DefaultConfig(apiKey)
config.EmptyMessagesLimit = 300 // default value
```

### Stream Lifecycle

Proper stream handling requires:
1. Check error from `CreateCompletionStream()` or `CreateChatCompletionStream()`
2. Always defer `stream.Close()` when stream creation succeeds
3. Loop with `stream.Recv()` until `io.EOF`
4. Handle errors from `Recv()` appropriately

**Example:**
```go
stream, err := client.CreateChatCompletionStream(ctx, req)
if err != nil {
    // Handle stream creation error
    return err
}
defer stream.Close()

for {
    response, err := stream.Recv()
    if errors.Is(err, io.EOF) {
        // Stream completed normally
        break
    }
    if err != nil {
        // Handle streaming error
        return err
    }
    // Process response chunk
}
```

Sources: [client.go:174-195](), [README.md:73-124](), [example_test.go:39-78](), [example_test.go:97-129]()

---

## Error Handling Patterns

### Pattern 1: Type Assertion with errors.As()

The recommended pattern for handling API errors uses `errors.As()` to extract the `APIError` type and inspect its fields. [README.md:711-732](), [example_test.go:332-347]()

```go
resp, err := client.CreateChatCompletion(ctx, request)
if err != nil {
    var apiErr *openai.APIError
    if errors.As(err, &apiErr) {
        switch apiErr.HTTPStatusCode {
        case 401:
            // Invalid authentication - do not retry
            log.Printf("Authentication error: %s", apiErr.Message)
            return err
        case 429:
            // Rate limiting - implement backoff and retry
            log.Printf("Rate limit exceeded: %s", apiErr.Message)
            time.Sleep(time.Second * 60)
            return retry()
        case 500:
            // Server error - retry with backoff
            log.Printf("OpenAI server error: %s", apiErr.Message)
            return retryWithBackoff()
        default:
            log.Printf("Unhandled API error: %d - %s", apiErr.HTTPStatusCode, apiErr.Message)
            return err
        }
    }
    // Not an APIError - could be network error, context timeout, etc.
    return err
}
```

### Pattern 2: Validation Error Checking

For pre-request validation errors, use `errors.Is()` to check against sentinel error values.

```go
_, err := client.CreateCompletion(ctx, CompletionRequest{
    Model: "invalid-model",
    Prompt: "test",
})
if errors.Is(err, openai.ErrCompletionUnsupportedModel) {
    // Model validation failed - fix configuration
    log.Printf("Invalid model specified")
    return err
}
```

### Pattern 3: Context-Aware Error Handling

All API methods accept a `context.Context`, allowing timeout and cancellation handling.

```go
ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
defer cancel()

resp, err := client.CreateChatCompletion(ctx, request)
if err != nil {
    if errors.Is(err, context.DeadlineExceeded) {
        log.Printf("Request timed out after 30 seconds")
        return err
    }
    if errors.Is(err, context.Canceled) {
        log.Printf("Request was canceled")
        return err
    }
    // Handle other errors
    return err
}
```

### Pattern 4: RequestError Inspection

When the API returns non-JSON responses or unparseable errors, inspect `RequestError` for debugging information.

```go
resp, err := client.CreateImage(ctx, request)
if err != nil {
    var reqErr *openai.RequestError
    if errors.As(err, &reqErr) {
        log.Printf("Request error - Status: %d, Body: %s", 
            reqErr.HTTPStatusCode, 
            string(reqErr.Body))
        // Body may contain HTML error page or other non-JSON content
    }
    return err
}
```

Sources: [README.md:711-732](), [example_test.go:329-347](), [client_test.go:137-264]()

---

## Error Response Examples

### Structured API Error (401 Unauthorized)

**Response Body:**
```json
{
  "error": {
    "message": "You didn't provide an API key. You need to provide your API key in an Authorization header using Bearer auth (i.e. Authorization: Bearer YOUR_KEY)",
    "type": "invalid_request_error",
    "param": null,
    "code": null
  }
}
```

**Resulting Error:**
- Type: `*openai.APIError`
- `HTTPStatusCode`: 401
- `Message`: "You didn't provide an API key..."
- `Type`: "invalid_request_error"

### Azure Access Denied

**Response Body:**
```json
{
  "error": {
    "code": "AccessDenied",
    "message": "Access denied due to Virtual Network/Firewall rules."
  }
}
```

**Resulting Error:**
- Type: `*openai.APIError`
- `HTTPStatusCode`: 401
- `Code`: "AccessDenied"
- `Message`: "Access denied due to Virtual Network/Firewall rules."

### Non-JSON Error (413 Request Too Large)

**Response Body:**
```html
<html>
<head><title>413 Request Entity Too Large</title></head>
<body>
<center><h1>413 Request Entity Too Large</h1></center>
<hr><center>nginx</center>
</body>
</html>
```

**Resulting Error:**
- Type: `*openai.RequestError`
- `HTTPStatusCode`: 413
- `Err`: JSON parse error
- `Body`: Raw HTML response

Sources: [client_test.go:158-244]()

---

## Multi-Provider Error Handling

The library supports multiple providers (OpenAI, Azure OpenAI, Anthropic), each with potentially different error response formats. The error handling system adapts to these differences.

### Provider-Specific Considerations

| Provider | Authentication Error Header | Status Code Range | Notes |
|----------|---------------------------|------------------|-------|
| OpenAI | `Authorization: Bearer` | Standard HTTP | Uses `error` JSON structure |
| Azure OpenAI | `api-key` header | Standard HTTP | May include Azure-specific error codes |
| Azure AD | `Authorization: Bearer` | Standard HTTP | Azure AD token validation |
| Anthropic | `x-api-key` header | Standard HTTP | Uses `anthropic-version` header |

The `handleErrorResp()` method handles all providers uniformly by:
1. Reading the response body
2. Attempting JSON unmarshaling into `ErrorResponse`
3. Extracting error details if available
4. Falling back to `RequestError` if parsing fails

This approach ensures consistent error handling regardless of the configured provider.

Sources: [client.go:197-217](), [client.go:309-332](), architecture diagram 3

---

## Testing Error Handling

The library includes comprehensive error handling tests to ensure reliability across different failure scenarios.

### Test Coverage

The test suite validates:
- Various HTTP status codes (401, 429, 500, 503, 413)
- JSON and non-JSON error responses
- Empty error responses
- Body read failures
- Azure-specific error formats

Example test structure: [client_test.go:137-264]()

### Mock Error Scenarios

Test cases include:
- Invalid authentication errors
- Rate limiting responses
- Server overload conditions
- Malformed responses (HTML instead of JSON)
- Network I/O errors during body reading

These tests ensure the error handling logic correctly differentiates between `APIError` and `RequestError` cases and provides useful debugging information in all scenarios.

Sources: [client_test.go:137-264](), [client_test.go:266-486]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/close-inactive-issues.yml](.github/workflows/close-inactive-issues.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.golangci.yml](.golangci.yml)
- [chat_test.go](chat_test.go)
- [client_test.go](client_test.go)
- [completion_test.go](completion_test.go)
- [reasoning_validator.go](reasoning_validator.go)

</details>



This document covers the testing infrastructure, development practices, and continuous integration/continuous deployment (CI/CD) pipeline for the go-openai library. It provides guidance for contributors on writing tests, using test utilities, and understanding the automated quality checks that run on every pull request.

For detailed information about specific test patterns and utilities, see [Testing Infrastructure](#7.1). For CI/CD pipeline configuration and automated checks, see [CI/CD Pipeline](#7.2).

---

## Overview

The go-openai library employs a comprehensive testing strategy with the following key characteristics:

- **Mock HTTP Server Architecture**: All API tests run against mock servers that simulate OpenAI, Azure, and Anthropic endpoints
- **Race Condition Detection**: Tests run with Go's race detector enabled (`-race` flag)
- **Code Coverage Tracking**: Coverage reports are automatically generated and uploaded to Codecov
- **Strict Linting**: Over 40 linters configured via golangci-lint ensure code quality
- **Multi-Provider Testing**: Tests validate behavior across different API providers (OpenAI, Azure, Anthropic)

Sources: [.github/workflows/pr.yml:1-30](), [client_test.go:1-589](), [chat_test.go:1-1149]()

---

## Test File Organization

Tests are organized in parallel with the main implementation files, following Go's standard `_test.go` naming convention:

| Test File | Purpose | Key Test Areas |
|-----------|---------|----------------|
| `client_test.go` | Core client functionality | Request building, error handling, HTTP transport, provider configuration |
| `chat_test.go` | Chat completion API | Model validation, streaming, function calling, multipart content |
| `completion_test.go` | Legacy completion API | Model compatibility, prompt types, error cases |
| `stream_test.go` | Streaming infrastructure | SSE parsing, error handling, stream lifecycle |
| `reasoning_validator.go` | Reasoning model validation | O1/O3/O4/GPT-5 constraint enforcement |

Sources: [client_test.go:1-15](), [chat_test.go:1-18](), [completion_test.go:1-17]()

---

## Mock Server Infrastructure

### Test Server Architecture

```mermaid
graph TB
    subgraph "Test Setup Functions"
        setupOpenAI["setupOpenAITestServer()<br/>Returns: client, server, teardown"]
        setupAzure["setupAzureTestServer()<br/>Returns: client, server, teardown"]
    end
    
    subgraph "Mock HTTP Server"
        server["test.Server<br/>HTTP handler registry"]
        registerHandler["RegisterHandler(path, handler)<br/>Maps endpoints to handlers"]
    end
    
    subgraph "Mock Handlers"
        chatHandler["handleChatCompletionEndpoint<br/>/v1/chat/completions"]
        completionHandler["handleCompletionEndpoint<br/>/v1/completions"]
        deepseekHandler["handleDeepseekR1ChatCompletionEndpoint<br/>Special reasoning content"]
    end
    
    subgraph "Test Execution"
        testCase["Test Function"]
        apiCall["client.CreateChatCompletion()"]
        validation["checks.NoError()<br/>checks.ErrorIs()<br/>Response validation"]
    end
    
    setupOpenAI --> server
    setupAzure --> server
    server --> registerHandler
    
    registerHandler --> chatHandler
    registerHandler --> completionHandler
    registerHandler --> deepseekHandler
    
    testCase --> apiCall
    apiCall --> server
    server --> chatHandler
    chatHandler --> validation
    
    style server fill:#f9f9f9
    style testCase fill:#f9f9f9
```

**Mock Server Pattern**: Tests use the `setupOpenAITestServer()` and `setupAzureTestServer()` functions which return a configured client, a mock HTTP server, and a teardown function. The mock server allows registration of custom handlers for specific endpoints.

Sources: [chat_test.go:482-497](), [chat_test.go:879-960]()

### Handler Implementation Pattern

The mock handlers follow a consistent pattern:

1. **Request Validation**: Parse and validate the incoming request
2. **Response Construction**: Build appropriate response objects based on request parameters
3. **Header Injection**: Add custom headers for testing (e.g., rate limits, custom headers)
4. **JSON Serialization**: Marshal and return the response

Sources: [chat_test.go:879-1022](), [completion_test.go:131-204]()

---

## Test Coverage Areas

### Client Configuration and Initialization

```mermaid
graph LR
    subgraph "Client Initialization Tests"
        testClient["TestClient<br/>Validates token and org storage"]
        testHeaders["TestSetCommonHeadersAnthropic<br/>Validates provider-specific headers"]
        testAzureURL["TestClient_baseURLWithAzureDeployment<br/>Validates Azure URL construction"]
        testAPIVersion["TestClient_suffixWithAPIVersion<br/>Validates API version injection"]
    end
    
    subgraph "Request Builder Tests"
        testReqBuilder["TestClientReturnsRequestBuilderErrors<br/>Validates error propagation"]
        failingBuilder["failingRequestBuilder<br/>Mock that always fails"]
    end
    
    subgraph "Response Handling Tests"
        testDecode["TestDecodeResponse<br/>Various response types"]
        testError["TestHandleErrorResp<br/>HTTP error parsing"]
    end
    
    testClient --> testHeaders
    testHeaders --> testAzureURL
    testAzureURL --> testAPIVersion
    
    testReqBuilder --> failingBuilder
    
    testDecode --> testError
    
    style testReqBuilder fill:#f9f9f9
    style testDecode fill:#f9f9f9
```

**Coverage**: Tests validate that client configuration correctly sets authentication tokens, organization IDs, base URLs, API versions, and provider-specific headers. The `failingRequestBuilder` mock is used to test error propagation across all API methods.

Sources: [client_test.go:25-40](), [client_test.go:42-55](), [client_test.go:266-471]()

### Model Validation Tests

The library enforces strict model compatibility rules that are validated through extensive test coverage:

| Test Function | Model Series | Validation | Expected Error |
|--------------|--------------|------------|----------------|
| `TestChatCompletionsWrongModel` | `ada` | Chat API model check | `ErrChatCompletionInvalidModel` |
| `TestO1ModelsChatCompletionsDeprecatedFields` | O1 series | `MaxTokens` deprecation | `ErrReasoningModelMaxTokensDeprecated` |
| `TestO1ModelsChatCompletionsBetaLimitations` | O1 series | Beta constraints | `ErrReasoningModelLimitations*` |
| `TestO3ModelsChatCompletionsBetaLimitations` | O3 series | Beta constraints | `ErrReasoningModelLimitations*` |
| `TestGPT5ModelsChatCompletionsBetaLimitations` | GPT-5 series | Beta constraints | `ErrReasoningModelLimitations*` |
| `TestCompletionsWrongModel` | GPT-3.5-turbo | Completion API model check | `ErrCompletionUnsupportedModel` |

**Reasoning Model Constraints**: Tests validate that reasoning models (O1, O3, O4, GPT-5) enforce fixed parameters:
- `Temperature = 1` (not configurable)
- `TopP = 1` (not configurable)
- `N = 1` (single completion only)
- `PresencePenalty = 0` (not configurable)
- `FrequencyPenalty = 0` (not configurable)
- `LogProbs = false` (unsupported)
- `MaxCompletionTokens` instead of deprecated `MaxTokens`

Sources: [chat_test.go:34-53](), [chat_test.go:55-92](), [chat_test.go:94-212](), [chat_test.go:214-332](), [chat_test.go:334-452](), [completion_test.go:19-34]()

### Request/Response Serialization

```mermaid
graph TB
    subgraph "Serialization Tests"
        testOmitEmpty["TestChatRequestOmitEmpty<br/>Validates JSON omitempty behavior"]
        testMultipart["TestMultipartChatMessageSerialization<br/>Vision API content serialization"]
        testFinishReason["TestFinishReason<br/>Null vs quoted string handling"]
        testJSONSchema["TestChatCompletionResponseFormatJSONSchema_UnmarshalJSON<br/>Structured output parsing"]
    end
    
    subgraph "Edge Cases"
        emptyFields["Empty fields<br/>Should produce minimal JSON"]
        multiContent["MultiContent + Content<br/>Should error with ErrContentFieldsMisused"]
        nullFinish["FinishReason null<br/>Should serialize without quotes"]
        invalidJSON["Invalid JSON input<br/>Should return parse errors"]
    end
    
    testOmitEmpty --> emptyFields
    testMultipart --> multiContent
    testFinishReason --> nullFinish
    testJSONSchema --> invalidJSON
    
    style testOmitEmpty fill:#f9f9f9
    style testMultipart fill:#f9f9f9
```

**Key Test Cases**:
- **Empty Field Handling**: Validates that requests with only required fields produce minimal JSON [chat_test.go:454-466]()
- **Multipart Content**: Tests vision API message serialization with text and image parts [chat_test.go:807-877]()
- **Null Values**: Ensures `FinishReason` null values serialize correctly without quotes [chat_test.go:1039-1068]()
- **Structured Outputs**: Validates JSON schema unmarshaling for structured outputs [chat_test.go:1070-1148]()

Sources: [chat_test.go:454-466](), [chat_test.go:807-877](), [chat_test.go:1039-1068]()

### Function Calling and Tools

Tests validate the complete function calling workflow including both deprecated and current approaches:

**Test Coverage**:
- Raw JSON bytes as parameters (`json.RawMessage`)
- Go structs as parameters (automatic schema generation)
- `jsonschema.Definition` objects
- Deprecated `FunctionDefine` compatibility
- Structured outputs with `Strict: true`

Sources: [chat_test.go:609-757]()

### Streaming Tests

The streaming infrastructure includes tests for:
- SSE (Server-Sent Events) parsing
- Empty message handling (300-message limit)
- Stream completion markers (`[DONE]`)
- Error responses within streams
- Context cancellation

Sources: [chat_test.go:468-479](), [completion_test.go:72-82]()

---

## Test Utilities and Helpers

### Check Functions

The library uses standardized assertion helpers from `internal/test/checks`:

```go
// Error validation
checks.NoError(t, err, "CreateChatCompletion error")
checks.HasError(t, err)
checks.ErrorIs(t, err, openai.ErrChatCompletionInvalidModel, msg)
```

These helpers provide consistent error checking across all tests.

Sources: [client_test.go:13-15](), [chat_test.go:16-17]()

### Mock Request Builder

The `failingRequestBuilder` is a test utility that always returns an error, used to validate error propagation:

```mermaid
graph LR
    testCase["Test Case<br/>Any API method"]
    client["Client<br/>client.requestBuilder = &failingRequestBuilder{}"]
    apiCall["API Method Call<br/>CreateChatCompletion, etc."]
    validation["Validation<br/>errors.Is(err, errTestRequestBuilderFailed)"]
    
    testCase --> client
    client --> apiCall
    apiCall --> validation
    
    style client fill:#f9f9f9
```

This pattern validates that all 60+ API methods properly handle and propagate request builder errors.

Sources: [client_test.go:17-23](), [client_test.go:266-471]()

### Test Data Factories

Tests use factory functions to create test responses with realistic data:

- **Token Counting**: `numTokens()` simulates token counting for usage metrics
- **Response Construction**: Mock handlers build complete response objects including IDs, timestamps, and usage statistics
- **Rate Limit Headers**: Predefined `rateLimitHeaders` map for consistent header testing

Sources: [chat_test.go:25-32](), [chat_test.go:879-960]()

---

## Running Tests Locally

### Basic Test Execution

```bash
# Run all tests
go test ./...

# Run with verbose output
go test -v ./...

# Run specific test file
go test -v ./chat_test.go

# Run specific test function
go test -v -run TestChatCompletions
```

### Race Detection

```bash
# Run with race detector (matches CI configuration)
go test -race ./...
```

The CI pipeline runs all tests with race detection enabled to catch concurrent access issues.

### Coverage Reports

```bash
# Generate coverage report (matches CI configuration)
go test -race -covermode=atomic -coverprofile=coverage.out ./...

# View coverage in browser
go tool cover -html=coverage.out
```

Sources: [.github/workflows/pr.yml:24-25]()

### Linting

```bash
# Run all configured linters
golangci-lint run

# Run with auto-fix where possible
golangci-lint run --fix
```

Sources: [.github/workflows/pr.yml:20-23]()

---

## CI/CD Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        push["Push to any branch"]
        pr["Pull Request"]
    end
    
    subgraph "CI Job: Sanity Check"
        checkout["Checkout Code<br/>actions/checkout@v4"]
        setupGo["Setup Go 1.24<br/>actions/setup-go@v5"]
        vet["Run go vet -stdversion<br/>Static analysis"]
        lint["Run golangci-lint v2.1.5<br/>40+ linters enabled"]
        test["Run Tests<br/>go test -race -covermode=atomic"]
        coverage["Upload Coverage<br/>codecov/codecov-action@v5"]
    end
    
    push --> checkout
    pr --> checkout
    
    checkout --> setupGo
    setupGo --> vet
    vet --> lint
    lint --> test
    test --> coverage
    
    style vet fill:#f9f9f9
    style lint fill:#f9f9f9
    style test fill:#f9f9f9
```

### Pipeline Stages

| Stage | Tool | Purpose | Failure Impact |
|-------|------|---------|----------------|
| **Checkout** | `actions/checkout@v4` | Clone repository | Pipeline stops |
| **Setup Go** | `actions/setup-go@v5` | Install Go 1.24 | Pipeline stops |
| **Vet** | `go vet -stdversion` | Go static analysis | Blocks merge |
| **Lint** | `golangci-lint v2.1.5` | Code quality checks | Blocks merge |
| **Test** | `go test -race` | Run all tests with race detection | Blocks merge |
| **Coverage** | `codecov/codecov-action@v5` | Upload coverage report | Non-blocking |

Sources: [.github/workflows/pr.yml:1-30]()

### Linter Configuration

The project uses 40+ enabled linters configured in `.golangci.yml`:

**Critical Linters**:
- `errcheck`: Ensure all errors are checked
- `govet`: Go's official vet checks
- `staticcheck`: Advanced static analysis
- `gosec`: Security vulnerability scanning
- `revive`: Comprehensive style checker
- `cyclop`: Cyclomatic complexity (max 30)
- `funlen`: Function length limits (100 lines, 50 statements)
- `gocognit`: Cognitive complexity (min 20)

**Test Exemptions**: Test files (`_test.go`) are exempt from certain linters including `dupl`, `funlen`, `gosec`, and `staticcheck` to allow for test-specific patterns.

Sources: [.golangci.yml:1-169]()

---

## Contributing Test Guidelines

### Adding New Tests

When adding new functionality, include tests that cover:

1. **Happy Path**: Normal operation with valid inputs
2. **Error Cases**: Invalid models, wrong parameters, malformed requests
3. **Edge Cases**: Empty inputs, null values, boundary conditions
4. **Provider Compatibility**: Test Azure and Anthropic configurations if applicable
5. **Race Conditions**: Ensure thread-safe operation if using concurrency

### Test Naming Conventions

Follow these patterns for test function names:

```go
// API method tests
func TestChatCompletions(t *testing.T)
func TestChatCompletionsWithHeaders(t *testing.T)

// Error case tests
func TestChatCompletionsWrongModel(t *testing.T)
func TestO1ModelsChatCompletionsDeprecatedFields(t *testing.T)

// Provider-specific tests
func TestAzureChatCompletions(t *testing.T)
func TestSetCommonHeadersAnthropic(t *testing.T)
```

Sources: [chat_test.go:34-53](), [chat_test.go:482-497](), [chat_test.go:759-775](), [client_test.go:42-55]()

### Mock Handler Pattern

When adding new endpoint tests, follow the established handler pattern:

```go
func handleNewEndpoint(w http.ResponseWriter, r *http.Request) {
    // 1. Validate HTTP method
    if r.Method != "POST" {
        http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
        return
    }
    
    // 2. Parse request body
    var req openai.NewRequest
    reqBody, err := io.ReadAll(r.Body)
    if err != nil {
        http.Error(w, "could not read request", http.StatusInternalServerError)
        return
    }
    json.Unmarshal(reqBody, &req)
    
    // 3. Build response
    res := openai.NewResponse{
        ID:      strconv.Itoa(int(time.Now().Unix())),
        Object:  "test-object",
        Created: time.Now().Unix(),
    }
    
    // 4. Add headers
    w.Header().Set("custom-header", "value")
    
    // 5. Return JSON
    resBytes, _ := json.Marshal(res)
    fmt.Fprintln(w, string(resBytes))
}
```

Sources: [chat_test.go:879-960](), [completion_test.go:131-204]()

### Test Isolation

Each test should:
- Use `setupOpenAITestServer()` or `setupAzureTestServer()` for isolation
- Call the `teardown()` function with `defer` to clean up resources
- Not depend on execution order or shared state
- Use unique identifiers to avoid conflicts

Sources: [chat_test.go:482-497](), [chat_test.go:759-775]()

---

## Validation Testing Strategy

The `ReasoningValidator` is extensively tested through dedicated test suites:

```mermaid
graph TB
    subgraph "Validation Test Categories"
        deprecated["Deprecated Field Tests<br/>TestO1ModelsChatCompletionsDeprecatedFields<br/>Validates MaxTokens rejection"]
        
        betaLimits["Beta Limitation Tests<br/>TestO1ModelsChatCompletionsBetaLimitations<br/>TestO3ModelsChatCompletionsBetaLimitations<br/>TestGPT5ModelsChatCompletionsBetaLimitations"]
        
        supported["Supported Model Tests<br/>TestO1ModelChatCompletions<br/>TestO3ModelChatCompletions<br/>Validates correct usage"]
    end
    
    subgraph "Validator Implementation"
        validator["ReasoningValidator.Validate()<br/>reasoning_validator.go:40-55"]
        paramCheck["validateReasoningModelParams()<br/>reasoning_validator.go:58-82"]
    end
    
    deprecated --> validator
    betaLimits --> validator
    supported --> validator
    
    validator --> paramCheck
    
    style validator fill:#f9f9f9
    style paramCheck fill:#f9f9f9
```

**Test Coverage**:
- `MaxTokens` deprecation for O1/O3/O4/GPT-5 models [chat_test.go:55-92]()
- `LogProbs` unsupported [chat_test.go:100-108](), [chat_test.go:220-228]()
- Fixed parameters (Temperature, TopP, N, penalties) [chat_test.go:110-196]()
- Successful requests with correct parameters [chat_test.go:500-515](), [chat_test.go:517-532]()

Sources: [chat_test.go:55-92](), [chat_test.go:94-212](), [chat_test.go:214-332](), [chat_test.go:334-452](), [reasoning_validator.go:1-83]()

---

## Continuous Monitoring

### Stale Issue Management

The repository includes automated issue management:

- **Stale Detection**: Issues inactive for 30 days are marked as stale
- **Auto-Close**: Stale issues are closed after 14 additional days of inactivity
- **Exemptions**: Issues labeled `bug` or `enhancement` are exempt from auto-closure

This workflow runs daily at 1:30 AM UTC.

Sources: [.github/workflows/close-inactive-issues.yml:1-23]()

### Code Coverage Tracking

Coverage reports are automatically uploaded to Codecov on every push and pull request, providing:
- Line coverage metrics
- Branch coverage analysis
- Coverage trend tracking
- Pull request coverage impact analysis

Sources: [.github/workflows/pr.yml:26-29]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat_test.go](chat_test.go)
- [client_test.go](client_test.go)
- [completion_test.go](completion_test.go)
- [reasoning_validator.go](reasoning_validator.go)

</details>



This document describes the testing patterns, utilities, and infrastructure used throughout the go-openai codebase. It covers the mock server architecture, test helpers, validation patterns, and comprehensive client method coverage strategies.

For information about the CI/CD pipeline and automated quality checks, see [CI/CD Pipeline](#7.2). For information about the client architecture being tested, see [Client Configuration](#2.1).

## Overview

The go-openai library employs a comprehensive testing strategy that includes:

- **Mock HTTP servers** for simulating OpenAI, Azure, and Anthropic API responses
- **Table-driven tests** for validating model-specific constraints and edge cases
- **Error injection** mechanisms to verify error handling paths
- **Comprehensive client method coverage** ensuring all API endpoints handle failures correctly
- **Test utilities** in the `internal/test` package for common assertions and helpers

The test suite focuses on three primary areas:
1. **Validation testing**: Ensuring requests are validated before they reach the API (model compatibility, parameter constraints, etc.)
2. **Integration testing**: Verifying correct HTTP request/response handling using mock servers
3. **Error handling**: Testing all error paths, including network failures, API errors, and invalid configurations

---

## Test Architecture

The testing infrastructure is organized around mock HTTP servers that simulate various API providers. This architecture allows testing without making real API calls while maintaining realistic request/response cycles.

```mermaid
graph TB
    subgraph "Test Suite"
        UnitTests["Unit Tests<br/>(validation, parsing)"]
        IntegrationTests["Integration Tests<br/>(with mock servers)"]
        ErrorTests["Error Injection Tests<br/>(failingRequestBuilder)"]
    end
    
    subgraph "Mock Server Infrastructure"
        SetupOpenAI["setupOpenAITestServer()<br/>Returns client, server, teardown"]
        SetupAzure["setupAzureTestServer()<br/>Returns client, server, teardown"]
        MockServer["test.ServerTest<br/>HTTP test server"]
        Handlers["Request Handlers<br/>handleChatCompletionEndpoint<br/>handleCompletionEndpoint<br/>handleDeepseekR1ChatCompletionEndpoint"]
    end
    
    subgraph "Test Utilities"
        ChecksPackage["internal/test/checks<br/>NoError, HasError, ErrorIs"]
        TestHelpers["Test Helpers<br/>getChatCompletionBody<br/>getCompletionBody<br/>numTokens"]
        Fixtures["Test Fixtures<br/>rateLimitHeaders<br/>xCustomHeader<br/>errorReader"]
    end
    
    subgraph "Client Under Test"
        Client["openai.Client<br/>Production code"]
        RequestBuilder["requestBuilder interface<br/>Can be mocked"]
        Validator["ReasoningValidator<br/>Parameter validation"]
    end
    
    IntegrationTests --> SetupOpenAI
    IntegrationTests --> SetupAzure
    SetupOpenAI --> MockServer
    SetupAzure --> MockServer
    MockServer --> Handlers
    
    UnitTests --> ChecksPackage
    IntegrationTests --> ChecksPackage
    ErrorTests --> ChecksPackage
    
    IntegrationTests --> TestHelpers
    Handlers --> TestHelpers
    
    UnitTests --> Fixtures
    IntegrationTests --> Fixtures
    
    IntegrationTests --> Client
    ErrorTests --> RequestBuilder
    UnitTests --> Validator
    
    Client --> Validator
```

**Sources**: [client_test.go:1-589](), [chat_test.go:1-1208](), [completion_test.go:1-332]()

---

## Mock Server Infrastructure

### Server Setup Functions

The library provides setup functions that create mock HTTP servers configured for different API providers. These functions return a client, server instance, and teardown function following Go's standard testing patterns.

```mermaid
graph LR
    TestFunction["Test Function"]
    
    TestFunction --> Setup{"Setup Type?"}
    Setup -->|OpenAI| SetupOpenAI["setupOpenAITestServer()"]
    Setup -->|Azure| SetupAzure["setupAzureTestServer()"]
    
    SetupOpenAI --> ReturnOpenAI["Returns:<br/>client *openai.Client<br/>server *test.ServerTest<br/>teardown func()"]
    SetupAzure --> ReturnAzure["Returns:<br/>client *openai.Client<br/>server *test.ServerTest<br/>teardown func()"]
    
    ReturnOpenAI --> RegisterHandlers["server.RegisterHandler()"]
    ReturnAzure --> RegisterHandlers
    
    RegisterHandlers --> ExecuteTest["Execute test cases"]
    ExecuteTest --> Teardown["defer teardown()"]
```

**Key Functions**:

| Function | Purpose | Configuration |
|----------|---------|---------------|
| `setupOpenAITestServer()` | Creates OpenAI-configured mock server | Uses `DefaultConfig()` with test token |
| `setupAzureTestServer()` | Creates Azure-configured mock server | Uses `DefaultAzureConfig()` with Azure-specific paths |

**Sources**: [chat_test.go:483-497](), [completion_test.go:85-96]()

---

### Request Handlers

Mock server handlers simulate API endpoints by parsing incoming requests and returning appropriate responses. Each handler is tailored to a specific endpoint's behavior.

```mermaid
graph TB
    Request["HTTP Request<br/>from client"]
    
    Request --> Handler{"Handler Type"}
    
    Handler -->|Chat| ChatHandler["handleChatCompletionEndpoint"]
    Handler -->|Completion| CompHandler["handleCompletionEndpoint"]
    Handler -->|Deepseek| DeepseekHandler["handleDeepseekR1ChatCompletionEndpoint"]
    
    ChatHandler --> ParseChat["getChatCompletionBody()<br/>Parse JSON request"]
    CompHandler --> ParseComp["getCompletionBody()<br/>Parse JSON request"]
    DeepseekHandler --> ParseChat
    
    ParseChat --> BuildChatResp["Build ChatCompletionResponse<br/>- Generate choices<br/>- Handle functions<br/>- Calculate tokens"]
    ParseComp --> BuildCompResp["Build CompletionResponse<br/>- Handle multiple prompts<br/>- Generate completions<br/>- Calculate usage"]
    
    BuildChatResp --> Headers["Set Response Headers<br/>- rateLimitHeaders<br/>- xCustomHeader"]
    BuildCompResp --> HeadersComp["Set Response Headers"]
    
    Headers --> SendResp["w.Write(JSON response)"]
    HeadersComp --> SendResp
    
    SendResp --> Client["Client receives response"]
```

**Handler Responsibilities**:

- **Method validation**: Ensure only POST requests are accepted
- **Request parsing**: Deserialize request bodies into typed structs
- **Response generation**: Create realistic API responses with proper structure
- **Header injection**: Add rate limit headers and custom headers for testing
- **Token calculation**: Simulate usage statistics using helper functions

**Key Handlers**:

| Handler | Endpoint | Special Behavior |
|---------|----------|------------------|
| `handleChatCompletionEndpoint` | `/v1/chat/completions` | Handles function calls, generates N choices, includes rate limits |
| `handleCompletionEndpoint` | `/v1/completions` | Supports single/multiple prompts, echo parameter |
| `handleDeepseekR1ChatCompletionEndpoint` | `/v1/chat/completions` | Includes `reasoning_content` field for reasoning models |

**Sources**: [chat_test.go:879-1022](), [completion_test.go:131-219]()

---

## Test Utilities and Helpers

### Assertion Helpers

The `internal/test/checks` package provides assertion utilities that follow Go's testing conventions while reducing boilerplate.

```mermaid
graph LR
    TestCode["Test Code"]
    
    TestCode --> NoError["checks.NoError(t, err, msg)<br/>Fails test if err != nil"]
    TestCode --> HasError["checks.HasError(t, err, msg)<br/>Fails test if err == nil"]
    TestCode --> ErrorIs["checks.ErrorIs(t, err, target, msg)<br/>Verifies error type"]
    
    NoError --> Continue["Continue test execution"]
    HasError --> Continue
    ErrorIs --> Continue
    
    style NoError fill:#f9f9f9
    style HasError fill:#f9f9f9
    style ErrorIs fill:#f9f9f9
```

**Usage Examples**:

```go
// From chat_test.go:496
checks.NoError(t, err, "CreateChatCompletion error")

// From chat_test.go:52
checks.ErrorIs(t, err, openai.ErrChatCompletionInvalidModel, msg)

// From chat_test.go:87
checks.HasError(t, err)
```

**Sources**: [chat_test.go:16-17](), [client_test.go:13-15]()

---

### Test Fixtures and Constants

The test suite uses well-defined fixtures to simulate realistic API behavior and test edge cases.

**Rate Limit Headers Fixture**:

```go
var rateLimitHeaders = map[string]any{
    "x-ratelimit-limit-requests":     60,
    "x-ratelimit-limit-tokens":       150000,
    "x-ratelimit-remaining-requests": 59,
    "x-ratelimit-remaining-tokens":   149984,
    "x-ratelimit-reset-requests":     "1s",
    "x-ratelimit-reset-tokens":       "6m0s",
}
```

This fixture is used to test rate limit header parsing and the `GetRateLimitHeaders()` response method.

**Custom Header Testing**:

```go
const (
    xCustomHeader      = "X-CUSTOM-HEADER"
    xCustomHeaderValue = "test"
)
```

These constants verify that response headers are properly propagated to the client.

**Error Reader for Testing**:

```go
type errorReader struct {
    err error
}

func (e *errorReader) Read(_ []byte) (n int, err error) {
    return 0, e.err
}
```

The `errorReader` simulates I/O failures during response body reading, testing error handling in `decodeResponse()`.

**Sources**: [chat_test.go:20-32](), [client_test.go:129-135]()

---

## Test Patterns

### Table-Driven Tests

The codebase extensively uses table-driven tests to validate various scenarios with minimal code duplication. This pattern is especially prominent in validation tests for reasoning models.

```mermaid
graph TB
    TestFunc["Test Function<br/>e.g., TestO1ModelsChatCompletionsBetaLimitations"]
    
    TestFunc --> DefineTests["Define test cases<br/>[]struct{name, in, expectedError}"]
    
    DefineTests --> Loop["for _, tt := range tests"]
    
    Loop --> RunSubtest["t.Run(tt.name, func(t *testing.T))"]
    
    RunSubtest --> Setup["Setup client with config"]
    Setup --> Execute["Execute API call<br/>client.CreateChatCompletion(ctx, tt.in)"]
    Execute --> Assert["checks.ErrorIs(t, err, tt.expectedError)"]
    
    Assert --> Loop
    
    Loop --> End["Test complete"]
```

**Example Structure**:

| Field | Purpose |
|-------|---------|
| `name` | Descriptive test case name |
| `in` | Input request (e.g., `ChatCompletionRequest`) |
| `expectedError` | Expected error to be returned |

**Typical Test Cases**:

- Model-specific parameter restrictions (O1, O3, GPT-5)
- Deprecated field usage (`MaxTokens` vs `MaxCompletionTokens`)
- Beta limitations (`LogProbs`, `Temperature`, `TopP`, etc.)
- Unsupported model combinations

**Sources**: [chat_test.go:55-212](), [chat_test.go:214-332](), [chat_test.go:334-452]()

---

### Error Injection Testing

The library uses a custom `failingRequestBuilder` to test that all client methods properly propagate request builder errors.

```mermaid
graph TB
    TestSetup["Test Setup:<br/>TestClientReturnsRequestBuilderErrors"]
    
    TestSetup --> CreateClient["Create client with DefaultConfig"]
    CreateClient --> InjectFailing["client.requestBuilder = &failingRequestBuilder{}"]
    
    InjectFailing --> DefineTestCases["Define test cases for all client methods<br/>[]TestCase{Name, TestFunc}"]
    
    DefineTestCases --> Loop["for _, testCase := range testCases"]
    
    Loop --> CallMethod["_, err := testCase.TestFunc()"]
    
    CallMethod --> CheckError["if !errors.Is(err, errTestRequestBuilderFailed)"]
    
    CheckError -->|Error not propagated| Fail["t.Fatalf()"]
    CheckError -->|Error propagated| Next["Continue"]
    
    Next --> Loop
    Loop --> Complete["All methods tested"]
```

**Failing Request Builder Implementation**:

The `failingRequestBuilder` struct implements the `requestBuilder` interface but always returns an error:

```go
type failingRequestBuilder struct{}

func (*failingRequestBuilder) Build(_ context.Context, _, _ string, _ any, _ http.Header) (*http.Request, error) {
    return nil, errTestRequestBuilderFailed
}
```

**Coverage**: This pattern tests **63 client methods** to ensure proper error propagation, including:
- Completion APIs (`CreateCompletion`, `CreateCompletionStream`)
- Chat APIs (`CreateChatCompletion`, `CreateChatCompletionStream`)
- Assistant APIs (`CreateAssistant`, `CreateThread`, `CreateRun`, etc.)
- File APIs (`CreateFileBytes`, `DeleteFile`, `GetFile`, etc.)
- Fine-tuning APIs (`CreateFineTuningJob`, `CancelFineTuningJob`, etc.)
- And more...

**Sources**: [client_test.go:17-23](), [client_test.go:266-471](), [client_test.go:473-486]()

---

### Response Decoding Tests

The test suite validates response decoding with various input types and edge cases.

**Test Coverage**:

| Scenario | Input Type | Expected Behavior |
|----------|------------|-------------------|
| Nil input | `nil` | Returns nil without error |
| String input | `&stringInput` | Decodes plain text |
| Map input | `&map[string]interface{}{}` | Unmarshals JSON |
| Reader error | `&errorReader{err: errors.New("dummy")}` | Propagates read error |
| Audio text response | `&audioTextResponse{}` | Reads plain text into `Text` field |

**Helper Function**:

```go
assertEqual := func(t *testing.T, expected, actual interface{}) {
    t.Helper()
    if expected == actual {
        return
    }
    v := reflect.ValueOf(actual).Elem().Interface()
    if !reflect.DeepEqual(v, expected) {
        t.Fatalf("Unexpected value: %v, expected: %v", v, expected)
    }
}
```

This helper uses reflection to compare decoded values with expected results.

**Sources**: [client_test.go:57-127]()

---

### Error Response Handling Tests

The library thoroughly tests HTTP error response handling across different status codes and content types.

```mermaid
graph TB
    TestStart["TestHandleErrorResp"]
    
    TestStart --> DefineTestCases["Define test cases with:<br/>- httpCode<br/>- contentType<br/>- body<br/>- expected error message"]
    
    DefineTestCases --> Loop["for _, tc := range testCases"]
    
    Loop --> CreateResponse["Create http.Response with:<br/>- StatusCode = tc.httpCode<br/>- Header['Content-Type'] = tc.contentType<br/>- Body = tc.body"]
    
    CreateResponse --> CallHandler["err := client.handleErrorResp(testCase)"]
    
    CallHandler --> CheckError["if err.Error() != tc.expected"]
    
    CheckError -->|Mismatch| Fail["t.Errorf()"]
    CheckError -->|Match| Next["Continue"]
    
    Next --> Loop
    Loop --> Complete["All error cases tested"]
```

**Test Cases**:

| HTTP Status | Content Type | Scenario | Expected Error Format |
|-------------|--------------|----------|----------------------|
| 401 | `application/json` | Invalid authentication | Parses JSON error with message |
| 401 | `application/json` | Azure access denied | Parses Azure-specific error format |
| 503 | `application/json` | Model overloaded | Extracts server error message |
| 503 | `application/json` | Empty error object | Returns full body in error message |
| 413 | `text/html` | Request too large | Returns parsing error + HTML body |
| Any | Any | Reader error | Returns "reading response body" error |

**Sources**: [client_test.go:137-264]()

---

## Validation Testing

### Model Compatibility Validation

The test suite validates that incompatible models are rejected before making API calls.

**Wrong Model Tests**:

| Test Function | Model Tested | Expected Error |
|--------------|--------------|----------------|
| `TestChatCompletionsWrongModel` | `ada` (completion model) | `ErrChatCompletionInvalidModel` |
| `TestCompletionsWrongModel` | `GPT3Dot5Turbo` (chat model) | `ErrCompletionUnsupportedModel` |
| `TestCompletionsWrongModelO3` | `O3` | `ErrCompletionUnsupportedModel` |
| `TestCompletionWithO1Model` | `O1` | `ErrCompletionUnsupportedModel` |
| `TestCompletionWithGPT4oModels` | GPT-4o variants | `ErrCompletionUnsupportedModel` |
| `TestCompletionWithGPT5Models` | GPT-5 variants | `ErrCompletionUnsupportedModel` |

**Sources**: [chat_test.go:34-53](), [completion_test.go:19-34](), [completion_test.go:36-70](), [completion_test.go:221-271](), [completion_test.go:273-331]()

---

### Reasoning Model Validation

Tests for O1, O3, O4, and GPT-5 series models validate parameter restrictions imposed during the beta phase.

```mermaid
graph TB
    Request["ChatCompletionRequest with reasoning model"]
    
    Request --> Validator["ReasoningValidator.Validate()"]
    
    Validator --> CheckModel{"Model series?"}
    
    CheckModel -->|o1-*| O1Checks["O1 Series Checks"]
    CheckModel -->|o3-*| O3Checks["O3 Series Checks"]
    CheckModel -->|o4-*| O4Checks["O4 Series Checks"]
    CheckModel -->|gpt-5-*| GPT5Checks["GPT-5 Series Checks"]
    CheckModel -->|Other| NoValidation["No validation<br/>return nil"]
    
    O1Checks --> ValidateParams["validateReasoningModelParams()"]
    O3Checks --> ValidateParams
    O4Checks --> ValidateParams
    GPT5Checks --> ValidateParams
    
    ValidateParams --> MaxTokensCheck{"MaxTokens > 0?"}
    MaxTokensCheck -->|Yes| ReturnMaxTokensError["return ErrReasoningModelMaxTokensDeprecated"]
    MaxTokensCheck -->|No| LogProbsCheck{"LogProbs == true?"}
    
    LogProbsCheck -->|Yes| ReturnLogProbsError["return ErrReasoningModelLimitationsLogprobs"]
    LogProbsCheck -->|No| TempCheck{"Temperature != 1?"}
    
    TempCheck -->|Yes| ReturnOtherError["return ErrReasoningModelLimitationsOther"]
    TempCheck -->|No| TopPCheck{"TopP != 1?"}
    
    TopPCheck -->|Yes| ReturnOtherError
    TopPCheck -->|No| NCheck{"N != 1?"}
    
    NCheck -->|Yes| ReturnOtherError
    NCheck -->|No| PenaltyCheck{"Presence/Frequency<br/>Penalty > 0?"}
    
    PenaltyCheck -->|Yes| ReturnOtherError
    PenaltyCheck -->|No| Valid["return nil<br/>(Valid)"]
```

**Validated Constraints**:

| Parameter | Restriction | Error |
|-----------|-------------|-------|
| `MaxTokens` | Must not be set (use `MaxCompletionTokens`) | `ErrReasoningModelMaxTokensDeprecated` |
| `LogProbs` | Must be `false` | `ErrReasoningModelLimitationsLogprobs` |
| `Temperature` | Must be `1` (or `0`/unset) | `ErrReasoningModelLimitationsOther` |
| `TopP` | Must be `1` (or `0`/unset) | `ErrReasoningModelLimitationsOther` |
| `N` | Must be `1` (or `0`/unset) | `ErrReasoningModelLimitationsOther` |
| `PresencePenalty` | Must be `0` (or unset) | `ErrReasoningModelLimitationsOther` |
| `FrequencyPenalty` | Must be `0` (or unset) | `ErrReasoningModelLimitationsOther` |

**Sources**: [reasoning_validator.go:1-83](), [chat_test.go:55-92](), [chat_test.go:94-212](), [chat_test.go:214-332](), [chat_test.go:334-452]()

---

## Integration Testing Patterns

### Chat Completion Integration Tests

Integration tests use mock servers to verify end-to-end request/response handling.

**Standard Flow**:

```go
func TestChatCompletions(t *testing.T) {
    client, server, teardown := setupOpenAITestServer()
    defer teardown()
    server.RegisterHandler("/v1/chat/completions", handleChatCompletionEndpoint)
    
    _, err := client.CreateChatCompletion(context.Background(), openai.ChatCompletionRequest{
        MaxTokens: 5,
        Model:     openai.GPT3Dot5Turbo,
        Messages: []openai.ChatCompletionMessage{
            {
                Role:    openai.ChatMessageRoleUser,
                Content: "Hello!",
            },
        },
    })
    checks.NoError(t, err, "CreateChatCompletion error")
}
```

**Test Coverage**:

| Test | Purpose |
|------|---------|
| `TestChatCompletions` | Basic chat completion with OpenAI |
| `TestO1ModelChatCompletions` | O1 model with `MaxCompletionTokens` |
| `TestO3ModelChatCompletions` | O3 model validation |
| `TestDeepseekR1ModelChatCompletions` | Deepseek R1 with reasoning content |
| `TestChatCompletionsWithHeaders` | Custom header propagation |
| `TestChatCompletionsWithRateLimitHeaders` | Rate limit header parsing |
| `TestChatCompletionsFunctions` | Function calling with various schema formats |
| `TestAzureChatCompletions` | Azure-specific endpoint handling |
| `TestMultipartChatCompletions` | Multipart content (vision) |

**Sources**: [chat_test.go:482-497](), [chat_test.go:500-515](), [chat_test.go:517-532](), [chat_test.go:534-549](), [chat_test.go:552-573](), [chat_test.go:576-607](), [chat_test.go:610-757](), [chat_test.go:759-775](), [chat_test.go:777-805]()

---

### Function Calling Test Variations

The function calling tests validate different ways to specify function parameters:

```mermaid
graph TB
    FuncTest["TestChatCompletionsFunctions"]
    
    FuncTest --> BytesTest["t.Run('bytes')<br/>json.RawMessage"]
    FuncTest --> StructTest["t.Run('struct')<br/>Go struct with json tags"]
    FuncTest --> DefTest["t.Run('JSONSchemaDefinition')<br/>jsonschema.Definition"]
    FuncTest --> CompatTest["t.Run('JSONSchemaDefinitionWithFunctionDefine')<br/>Deprecated FunctionDefine"]
    FuncTest --> StrictTest["t.Run('StructuredOutputs')<br/>Strict mode"]
    
    BytesTest --> APICall["client.CreateChatCompletion()"]
    StructTest --> APICall
    DefTest --> APICall
    CompatTest --> APICall
    StrictTest --> APICall
    
    APICall --> Handler["handleChatCompletionEndpoint"]
    
    Handler --> ParseFunc["Extract function parameters<br/>Marshal as JSON"]
    ParseFunc --> BuildResp["Build response with FunctionCall"]
    BuildResp --> Return["Return to client"]
```

**Test Variations**:

1. **Raw JSON**: Using `json.RawMessage` with pre-defined schema
2. **Go Struct**: Using a struct with JSON tags (auto-converted)
3. **JSON Schema Definition**: Using `jsonschema.Definition` directly
4. **Deprecated Compatibility**: Using old `FunctionDefine` type
5. **Structured Outputs**: Using `Strict: true` for validated responses

**Sources**: [chat_test.go:610-757]()

---

## Specialized Testing

### Azure-Specific Tests

Azure configuration requires special handling for deployment-based URLs.

**URL Construction Test**:

```go
func TestClient_baseURLWithAzureDeployment(t *testing.T) {
    tests := []struct {
        name           string
        args           args
        wantNewBaseURL string
    }{
        {
            "",
            args{baseURL: "https://test.openai.azure.com/", suffix: assistantsSuffix, model: GPT4oMini},
            "https://test.openai.azure.com/openai",
        },
        {
            "",
            args{baseURL: "https://test.openai.azure.com/", suffix: chatCompletionsSuffix, model: GPT4oMini},
            "https://test.openai.azure.com/openai/deployments/gpt-4o-mini",
        },
        // ...
    }
    // ...
}
```

**API Version Suffix Test**:

```go
func TestClient_suffixWithAPIVersion(t *testing.T) {
    tests := []struct {
        name      string
        fields    fields
        args      args
        want      string
        wantPanic string
    }{
        {
            "",
            fields{apiVersion: "2023-05"},
            args{suffix: "/assistants"},
            "/assistants?api-version=2023-05",
            "",
        },
        // ...
    }
    // ...
}
```

**Sources**: [client_test.go:488-547](), [client_test.go:549-588]()

---

### Anthropic Header Tests

Anthropic API requires specific headers that are validated in tests:

```go
func TestSetCommonHeadersAnthropic(t *testing.T) {
    config := DefaultAnthropicConfig("mock-token", "")
    client := NewClientWithConfig(config)
    req, err := http.NewRequest("GET", "http://example.com", nil)
    if err != nil {
        t.Fatalf("Failed to create request: %v", err)
    }

    client.setCommonHeaders(req)

    if got := req.Header.Get("anthropic-version"); got != AnthropicAPIVersion {
        t.Errorf("Expected anthropic-version header to be %q, got %q", AnthropicAPIVersion, got)
    }
}
```

**Sources**: [client_test.go:42-55]()

---

### Multipart Message Serialization Tests

Vision API support requires proper serialization of multipart messages with text and image content.

**Serialization Test Flow**:

```mermaid
graph TB
    JSONInput["JSON with text + image_url parts"]
    
    JSONInput --> Unmarshal["json.Unmarshal into []ChatCompletionMessage"]
    
    Unmarshal --> ValidateMsg["Validate message structure:<br/>- Role correct<br/>- MultiContent populated<br/>- Content empty for multipart"]
    
    ValidateMsg --> ValidateParts["Validate parts:<br/>- Text part has text<br/>- ImageURL part has URL and detail"]
    
    ValidateParts --> Marshal["json.Marshal back to JSON"]
    
    Marshal --> Compare["Compare with original JSON<br/>(normalized whitespace)"]
    
    Compare --> TestInvalid["Test invalid case:<br/>Both Content and MultiContent set"]
    
    TestInvalid --> ExpectError["Expect ErrContentFieldsMisused"]
```

**Sources**: [chat_test.go:807-877]()

---

## Summary

The go-openai testing infrastructure provides:

1. **Mock server architecture** that simulates OpenAI, Azure, and Anthropic APIs
2. **Comprehensive validation testing** for model compatibility and parameter constraints
3. **Error injection mechanisms** ensuring all 63+ client methods handle failures correctly
4. **Table-driven test patterns** minimizing duplication while maximizing coverage
5. **Specialized tests** for provider-specific behavior (Azure URLs, Anthropic headers, etc.)
6. **Integration tests** validating end-to-end request/response cycles
7. **Helper utilities** in `internal/test` package for common assertions

This infrastructure ensures robust testing without requiring real API access, enabling rapid development and confident refactoring.

**Key Test Files**:

| File | Primary Focus | Test Count |
|------|---------------|------------|
| `client_test.go` | Client initialization, error handling, URL construction | ~15 tests |
| `chat_test.go` | Chat completions, function calling, validation | ~30 tests |
| `completion_test.go` | Completions, model validation | ~10 tests |

**Sources**: [client_test.go:1-589](), [chat_test.go:1-1208](), [completion_test.go:1-332](), [reasoning_validator.go:1-83]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/close-inactive-issues.yml](.github/workflows/close-inactive-issues.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.golangci.yml](.golangci.yml)

</details>



## Purpose and Scope

This document describes the automated quality assurance infrastructure for the go-openai library. It covers the continuous integration workflow that validates every pull request and push, the comprehensive linting configuration, and automated issue management. For information about testing infrastructure and mock servers, see [Testing Infrastructure](#7.1).

---

## Workflow Architecture

The go-openai repository employs a single-file CI pipeline defined in `.github/workflows/pr.yml` that executes on every push and pull request. This workflow runs four sequential validation gates that must all pass before code can be merged.

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to any branch"]
        PR["Pull Request opened/updated"]
    end
    
    subgraph "CI Environment Setup"
        Checkout["actions/checkout@v4<br/>Clone repository"]
        SetupGo["actions/setup-go@v5<br/>Install Go 1.24"]
    end
    
    subgraph "Quality Gates"
        Vet["go vet -stdversion<br/>Static analysis"]
        Lint["golangci-lint-action@v7<br/>Version v2.1.5"]
        Test["go test -race -covermode=atomic<br/>Unit + integration tests"]
        Coverage["codecov-action@v5<br/>Upload coverage report"]
    end
    
    subgraph "Results"
        Success["✓ All checks passed"]
        Failure["✗ Checks failed"]
    end
    
    Push --> Checkout
    PR --> Checkout
    Checkout --> SetupGo
    SetupGo --> Vet
    Vet -->|Pass| Lint
    Vet -->|Fail| Failure
    Lint -->|Pass| Test
    Lint -->|Fail| Failure
    Test -->|Pass| Coverage
    Test -->|Fail| Failure
    Coverage --> Success
```

**Workflow Execution Flow**

The pipeline executes in strict sequence where each gate must succeed before the next begins. Failures at any stage prevent subsequent steps from running, providing fast feedback to contributors.

**Sources:** [.github/workflows/pr.yml:1-30]()

---

## Quality Gate Details

### Go Vet Validation

The first quality gate runs `go vet -stdversion` to perform static analysis of the Go code. The `-stdversion` flag enforces standard library version compatibility checks, ensuring the code doesn't use features newer than the declared Go version.

| Step | Command | Purpose |
|------|---------|---------|
| Analysis | `go vet -stdversion ./...` | Detect suspicious constructs and version incompatibilities |

**Sources:** [.github/workflows/pr.yml:17-19]()

### Golangci-lint Execution

The second gate executes `golangci-lint` version `v2.1.5` through GitHub Actions. This meta-linter runs 51 individual linters concurrently, configured via `.golangci.yml`.

```mermaid
graph LR
    subgraph "Linter Categories"
        Bugs["Bug Detection<br/>errcheck, gosec, staticcheck"]
        Style["Code Style<br/>godot, whitespace, revive"]
        Complexity["Complexity<br/>cyclop, gocognit, funlen"]
        Correctness["Correctness<br/>errorlint, contextcheck, makezero"]
        Security["Security<br/>gosec, forbidigo"]
    end
    
    subgraph "Linter Execution"
        Action["golangci-lint-action@v7"]
        Config[".golangci.yml"]
    end
    
    Config --> Action
    Action --> Bugs
    Action --> Style
    Action --> Complexity
    Action --> Correctness
    Action --> Security
```

**Enabled Linters by Category**

The configuration enables 51 linters spanning multiple analysis categories:

| Category | Linters | Purpose |
|----------|---------|---------|
| **Error Handling** | `errcheck`, `errorlint`, `nilerr` | Detect unhandled errors and improper error wrapping |
| **Code Complexity** | `cyclop`, `gocognit`, `gocyclo`, `funlen`, `nestif` | Enforce complexity limits and maintainability |
| **Security** | `gosec`, `forbidigo` | Identify security vulnerabilities and forbidden patterns |
| **Style** | `godot`, `whitespace`, `revive`, `goprintffuncname` | Enforce consistent formatting and naming |
| **Correctness** | `staticcheck`, `govet`, `ineffassign`, `unused` | Detect logic errors and dead code |
| **Best Practices** | `contextcheck`, `bodyclose`, `sqlclosecheck`, `rowserrcheck` | Enforce resource management patterns |

**Sources:** [.github/workflows/pr.yml:20-23](), [.golangci.yml:2-51]()

### Linter Configuration Settings

Several linters have custom thresholds configured in `.golangci.yml`:

```mermaid
graph TB
    subgraph "Complexity Limits"
        Cyclop["cyclop<br/>max-complexity: 30<br/>package-average: 10"]
        Gocognit["gocognit<br/>min-complexity: 20"]
        Funlen["funlen<br/>lines: 100<br/>statements: 50"]
    end
    
    subgraph "Error Checking"
        Errcheck["errcheck<br/>check-type-assertions: true"]
        Govet["govet<br/>enable-all: true<br/>disable: fieldalignment"]
    end
    
    subgraph "Blocked Dependencies"
        Gomodguard["gomodguard<br/>Blocks deprecated modules"]
    end
    
    subgraph "Exclusions"
        TestFiles["Test files: relaxed checks"]
        Examples["examples/: relaxed checks"]
        Generated["Generated code: lax"]
    end
```

**Key Configuration Parameters:**

| Linter | Setting | Value | Purpose |
|--------|---------|-------|---------|
| `cyclop` | `max-complexity` | 30 | Maximum cyclomatic complexity per function |
| `cyclop` | `package-average` | 10 | Average complexity across package |
| `funlen` | `lines` | 100 | Maximum function length in lines |
| `funlen` | `statements` | 50 | Maximum statements per function |
| `gocognit` | `min-complexity` | 20 | Minimum cognitive complexity before flagging |
| `errcheck` | `check-type-assertions` | true | Validate all type assertions are checked |
| `govet` | `enable-all` | true | Enable all vet checks except fieldalignment |

**Blocked Dependencies:** The `gomodguard` linter prevents usage of deprecated modules:

| Blocked Module | Recommended Alternative | Reason |
|----------------|------------------------|--------|
| `github.com/golang/protobuf` | `google.golang.org/protobuf` | Official migration guidance |
| `github.com/satori/go.uuid` | `github.com/google/uuid` | Unmaintained package |
| `github.com/gofrs/uuid` | `github.com/google/uuid` | Dev-infra team recommendation |

**Sources:** [.golangci.yml:52-118]()

### Exclusion Rules

The linting configuration applies targeted exclusions to avoid false positives:

```mermaid
graph TB
    subgraph "Path Exclusions"
        Tests["*_test.go<br/>Relaxed: dupl, funlen, goconst"]
        Examples["examples/**<br/>Relaxed: forbidigo, mnd, revive"]
        Generated["third_party/, builtin/<br/>Excluded completely"]
    end
    
    subgraph "Source Pattern Exclusions"
        GoGenerate["//go:generate<br/>Exclude: lll"]
        NoInspection["//noinspection<br/>Exclude: gocritic, godot"]
    end
    
    subgraph "Specific Patterns"
        TODOComments["TODO comments<br/>Exclude: godot"]
        MagicNumbers["ignored-functions list<br/>os.Chmod, strconv.Parse*"]
    end
```

**Exclusion Categories:**

| Path/Pattern | Excluded Linters | Rationale |
|--------------|------------------|-----------|
| `*_test.go` | `bodyclose`, `dupl`, `funlen`, `goconst`, `gosec`, `staticcheck` | Test code needs flexibility for repetition and verbosity |
| `examples/*.go` | `forbidigo`, `mnd`, `revive` | Example code prioritizes clarity over strict style |
| `^//\s*go:generate` | `lll` | Generated code directives can exceed line limits |
| `//noinspection` | `gocritic`, `godot` | IDE-specific annotations should be preserved |
| `third_party$`, `builtin$` | All linters | External code not under repository control |

**Magic Number Exceptions:** The `mnd` linter (magic number detection) allows specific functions commonly used with literal numbers:

- File operations: `os.Chmod`, `os.Mkdir`, `os.MkdirAll`, `os.OpenFile`, `os.WriteFile`
- String conversion: `strconv.FormatFloat`, `strconv.ParseInt`, etc.
- Prometheus metrics: `prometheus.ExponentialBuckets`, `prometheus.LinearBuckets`

**Sources:** [.golangci.yml:119-168]()

### Test Execution with Race Detection

The third gate runs the full test suite with race detection and coverage tracking:

```bash
go test -race -covermode=atomic -coverprofile=coverage.out -v ./...
```

| Flag | Purpose |
|------|---------|
| `-race` | Enable Go race detector to catch data races |
| `-covermode=atomic` | Use atomic coverage tracking (required with `-race`) |
| `-coverprofile=coverage.out` | Write coverage data to file |
| `-v` | Verbose output showing individual test results |
| `./...` | Run tests in all packages recursively |

The race detector instruments the code to detect concurrent memory access violations, adding approximately 10x runtime overhead but catching critical concurrency bugs that would be difficult to reproduce otherwise.

**Sources:** [.github/workflows/pr.yml:24-25]()

### Coverage Reporting

The final step uploads coverage data to Codecov using a repository secret for authentication:

```mermaid
graph LR
    TestExecution["go test<br/>generates coverage.out"]
    CodecovAction["codecov-action@v5<br/>Uploads to Codecov"]
    CodecovService["Codecov Service<br/>Tracks coverage trends"]
    
    TestExecution --> CodecovAction
    CodecovAction -->|CODECOV_TOKEN| CodecovService
```

The `codecov-action@v5` GitHub Action automatically:
- Uploads the `coverage.out` file
- Associates coverage with the specific commit
- Generates coverage reports and trends
- Comments on pull requests with coverage changes

**Sources:** [.github/workflows/pr.yml:26-29]()

---

## Issue Management Automation

A separate workflow in `.github/workflows/close-inactive-issues.yml` automatically manages stale issues using the `actions/stale@v9` action.

```mermaid
stateDiagram-v2
    [*] --> Active: Issue opened
    
    Active --> Stale: 30 days inactive
    Active --> Active: Any activity
    Active --> [*]: Manually closed
    
    Stale --> Active: Any activity
    Stale --> Closed: 14 days after stale
    Stale --> [*]: Exempt labels
    
    note right of Stale
        Labels: "stale"
        Message posted
    end note
    
    note right of Active
        Exempt from staleness:
        - bug
        - enhancement
    end note
```

**Stale Issue Policy:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Schedule | Daily at 1:30 AM UTC | Off-peak processing |
| `days-before-issue-stale` | 30 | Grace period for inactive issues |
| `days-before-issue-close` | 14 | Warning period after marked stale |
| `exempt-issue-labels` | `bug`, `enhancement` | Protected issue types |
| `stale-issue-label` | `stale` | Label applied to inactive issues |

**Workflow Behavior:**

1. **Detection Phase:** Daily scan identifies issues inactive for 30+ days
2. **Marking Phase:** Applies `stale` label and posts notification comment
3. **Grace Period:** 14-day window for community response
4. **Closure Phase:** Automatically closes if still inactive

Issues labeled `bug` or `enhancement` are exempt from automatic closure, ensuring important feature requests and defects remain open indefinitely.

**Sources:** [.github/workflows/close-inactive-issues.yml:1-23]()

---

## Summary

The CI/CD pipeline enforces code quality through four mandatory gates:

1. **Static Analysis** (`go vet`) - Detects language-level issues and version incompatibilities
2. **Comprehensive Linting** (`golangci-lint`) - Runs 51 linters across 5 categories with custom thresholds
3. **Race-Detected Testing** (`go test -race`) - Validates correctness and thread-safety
4. **Coverage Tracking** (`codecov`) - Monitors test coverage trends

This multi-layered validation ensures all contributions meet the repository's quality standards before merge. The linting configuration balances strictness with pragmatism through targeted exclusions for test code, examples, and generated files.

**Sources:** [.github/workflows/pr.yml:1-30](), [.golangci.yml:1-169](), [.github/workflows/close-inactive-issues.yml:1-23]()