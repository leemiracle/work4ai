<!-- source: DeepWiki mcp.deepwiki.com · repo sashabaranov/go-openai · page 3 Core Text Generation APIs · fetched 2026-11-19 -->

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

