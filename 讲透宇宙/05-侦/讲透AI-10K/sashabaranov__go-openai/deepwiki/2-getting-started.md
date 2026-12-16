<!-- source: DeepWiki mcp.deepwiki.com · repo sashabaranov/go-openai · page 2 Getting Started · fetched 2026-11-19 -->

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

