<!-- source: DeepWiki mcp.deepwiki.com · repo mckaywrigley/chatbot-ui · page 2 LLM Integration System · fetched 2026-11-19 -->

# LLM Integration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.husky/pre-commit](.husky/pre-commit)
- [app/api/chat/anthropic/route.ts](app/api/chat/anthropic/route.ts)
- [app/api/chat/mistral/route.ts](app/api/chat/mistral/route.ts)
- [app/api/chat/openai/route.ts](app/api/chat/openai/route.ts)
- [app/api/chat/openrouter/route.ts](app/api/chat/openrouter/route.ts)
- [app/api/chat/perplexity/route.ts](app/api/chat/perplexity/route.ts)
- [lib/chat-setting-limits.ts](lib/chat-setting-limits.ts)
- [lib/models/llm/groq-llm-list.ts](lib/models/llm/groq-llm-list.ts)
- [types/llms.ts](types/llms.ts)

</details>



This document describes the LLM Integration System in Chatbot UI, which provides a unified interface for interacting with multiple language model providers. The system abstracts away provider-specific implementation details, allowing the application to work seamlessly with various LLM APIs while maintaining a consistent user experience.

For information about handling chat messages and user interactions, see [Chat System](#3).

## Overview

The LLM Integration System connects the Chatbot UI frontend to various LLM providers including OpenAI, Anthropic, Google, Mistral, Groq, and Perplexity. It provides type definitions, configuration settings, API route handlers, and utilities that enable communication with these external services.

```mermaid
flowchart TD
    User["User Input"] --> ChatInterface["Chat Interface"]
    ChatInterface --> ChatHandler["Chat Handler"]
    
    subgraph "LLM Integration System"
        direction TB
        ChatHandler --> LLMTypes["LLM Types & Interfaces"]
        ChatHandler --> ModelLimits["Model Setting Limits"]
        
        LLMTypes --> ProviderRoutes["Provider-specific Routes"]
        ModelLimits --> ProviderRoutes
        
        ProviderRoutes --> OpenAIRoute["/api/chat/openai"]
        ProviderRoutes --> AnthropicRoute["/api/chat/anthropic"]
        ProviderRoutes --> MistralRoute["/api/chat/mistral"]
        ProviderRoutes --> GroqRoute["/api/chat/groq"]
        ProviderRoutes --> PerplexityRoute["/api/chat/perplexity"]
        ProviderRoutes --> OpenRouterRoute["/api/chat/openrouter"]
    end
    
    OpenAIRoute --> OpenAIAPI["OpenAI API"]
    AnthropicRoute --> AnthropicAPI["Anthropic API"]
    MistralRoute --> MistralAPI["Mistral API"]
    GroqRoute --> GroqAPI["Groq API"]
    PerplexityRoute --> PerplexityAPI["Perplexity API"]
    OpenRouterRoute --> OpenRouterAPI["OpenRouter API"]
    
    OpenAIAPI --> StreamResponse["Streaming Response"]
    AnthropicAPI --> StreamResponse
    MistralAPI --> StreamResponse
    GroqAPI --> StreamResponse
    PerplexityAPI --> StreamResponse
    OpenRouterAPI --> StreamResponse
    
    StreamResponse --> ChatInterface
```

Sources:
- [types/llms.ts]()
- [lib/chat-setting-limits.ts]()
- [app/api/chat/openai/route.ts]()
- [app/api/chat/anthropic/route.ts]()
- [app/api/chat/mistral/route.ts]()
- [app/api/chat/perplexity/route.ts]()
- [app/api/chat/openrouter/route.ts]()

## LLM Types and Model Configuration

The system defines a comprehensive type system for LLMs, ensuring type safety and consistent interfaces across the application.

### Type Hierarchy

At the core of the system is the `LLMID` type, which represents all supported LLM models from various providers:

```mermaid
classDiagram
    class LLMID {
        <<type>>
        OpenAILLMID
        GoogleLLMID
        AnthropicLLMID
        MistralLLMID
        GroqLLMID
        PerplexityLLMID
    }
    
    class LLM {
        <<interface>>
        modelId: LLMID
        modelName: string
        provider: ModelProvider
        hostedId: string
        platformLink: string
        imageInput: boolean
        pricing?: PricingInfo
    }
    
    class OpenAILLMID {
        <<type>>
        "gpt-4o"
        "gpt-4-turbo-preview"
        "gpt-4-vision-preview"
        "gpt-4"
        "gpt-3.5-turbo"
    }
    
    class AnthropicLLMID {
        <<type>>
        "claude-2.1"
        "claude-instant-1.2"
        "claude-3-haiku-20240307"
        "claude-3-sonnet-20240229"
        "claude-3-opus-20240229"
        "claude-3-5-sonnet-20240620"
    }
    
    LLMID <|-- OpenAILLMID
    LLMID <|-- AnthropicLLMID
    LLMID <|-- GoogleLLMID
    LLMID <|-- MistralLLMID
    LLMID <|-- GroqLLMID
    LLMID <|-- PerplexityLLMID
```

Sources:
- [types/llms.ts:3-63]()

### Model Configuration

Each LLM model is configured with specific settings limits through the `CHAT_SETTING_LIMITS` object:

```mermaid
flowchart TD
    LLMID["LLMID (type)"] --> |"is key in"| ChatSettingLimits["CHAT_SETTING_LIMITS"]
    
    subgraph "ChatSettingLimits Entry"
        MinTemp["MIN_TEMPERATURE"]
        MaxTemp["MAX_TEMPERATURE"]
        MaxTokenOutput["MAX_TOKEN_OUTPUT_LENGTH"]
        MaxContext["MAX_CONTEXT_LENGTH"]
    end
    
    ChatSettingLimits --> |"defines constraints"| APIRoutes["API Route Handlers"]
    
    APIRoutes --> OpenAIRoute["/api/chat/openai"]
    APIRoutes --> AnthropicRoute["/api/chat/anthropic"]
    APIRoutes --> MistralRoute["/api/chat/mistral"]
```

These limits define critical parameters for each model:

| Parameter | Description |
|-----------|-------------|
| MIN_TEMPERATURE | Minimum randomness setting allowed |
| MAX_TEMPERATURE | Maximum randomness setting allowed |
| MAX_TOKEN_OUTPUT_LENGTH | Maximum number of tokens in model response |
| MAX_CONTEXT_LENGTH | Maximum context window size (input + output tokens) |

Sources:
- [lib/chat-setting-limits.ts:3-240]()
- [app/api/chat/anthropic/route.ts:68-69]()
- [app/api/chat/mistral/route.ts:30-31]()

### Model Metadata

Each model is also defined with metadata in provider-specific model lists:

```typescript
// Example from lib/models/llm/groq-llm-list.ts
const LLaMA3_8B: LLM = {
  modelId: "llama3-8b-8192",
  modelName: "LLaMA3-8b-chat",
  provider: "groq",
  hostedId: "llama3-8b-8192",
  platformLink: GROQ_PLATORM_LINK,
  imageInput: false,
  pricing: {
    currency: "USD",
    unit: "1M tokens",
    inputCost: 0.05,
    outputCost: 0.1
  }
}
```

This metadata includes:
- Model identifiers
- Human-readable name
- Provider information
- Pricing data
- Capability flags (e.g., image input support)

Sources:
- [lib/models/llm/groq-llm-list.ts:5-18]()
- [types/llms.ts:64-77]()

## API Route Architecture

The system implements provider-specific API routes that handle the communication with each LLM provider. These routes follow a consistent pattern while accommodating provider-specific requirements.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant APIRoute as "Provider API Route"
    participant ServerHelpers as "Server Helpers"
    participant LLMProvider as "LLM Provider API"

    Client->>APIRoute: POST /api/chat/{provider}
    Note over APIRoute: JSON request with<br/>chatSettings and messages
    
    APIRoute->>ServerHelpers: getServerProfile()
    APIRoute->>ServerHelpers: checkApiKey()
    
    alt API Key not found or invalid
        APIRoute-->>Client: Error Response (400/401)
    else API Key valid
        APIRoute->>APIRoute: Format messages for provider
        APIRoute->>LLMProvider: Create completion/chat request
        
        LLMProvider-->>APIRoute: Stream response
        APIRoute->>APIRoute: Process with provider-specific stream handler
        APIRoute-->>Client: Streaming Text Response
    end
```

Sources:
- [app/api/chat/openai/route.ts:10-58]()
- [app/api/chat/anthropic/route.ts:11-111]()
- [app/api/chat/mistral/route.ts:9-56]()
- [app/api/chat/perplexity/route.ts:8-51]()

### Common Pattern

All provider routes implement the following steps:

1. Receive a POST request with `chatSettings` and `messages`
2. Retrieve the user's profile to get API keys
3. Validate the API key for the specific provider
4. Format messages according to the provider's requirements
5. Create a chat completion request with the appropriate parameters
6. Stream the response back to the client
7. Handle errors with appropriate messages

Example from OpenAI route:

```typescript
// Extract from app/api/chat/openai/route.ts
export async function POST(request: Request) {
  const json = await request.json()
  const { chatSettings, messages } = json
  
  try {
    const profile = await getServerProfile()
    checkApiKey(profile.openai_api_key, "OpenAI")
    
    const openai = new OpenAI({
      apiKey: profile.openai_api_key || "",
      organization: profile.openai_organization_id
    })
    
    const response = await openai.chat.completions.create({
      model: chatSettings.model,
      messages: messages,
      temperature: chatSettings.temperature,
      max_tokens: /* ... */,
      stream: true
    })
    
    const stream = OpenAIStream(response)
    return new StreamingTextResponse(stream)
  } catch (error) {
    // Error handling
  }
}
```

Sources:
- [app/api/chat/openai/route.ts:10-58]()

### Provider-Specific Adaptations

While following the common pattern, each provider route includes adaptations for specific requirements:

#### Anthropic

- Formats messages to include image content in the Anthropic-specific format
- Separates system message from other messages

```typescript
// From app/api/chat/anthropic/route.ts
ANTHROPIC_FORMATTED_MESSAGES = ANTHROPIC_FORMATTED_MESSAGES?.map(
  (message: any) => {
    const messageContent =
      typeof message?.content === "string"
        ? [message.content]
        : message?.content

    return {
      ...message,
      content: messageContent.map((content: any) => {
        if (typeof content === "string") {
          return { type: "text", text: content }
        } else if (
          content?.type === "image_url" &&
          content?.image_url?.url?.length
        ) {
          return {
            type: "image",
            source: {
              type: "base64",
              media_type: getMediaTypeFromDataURL(content.image_url.url),
              data: getBase64FromDataURL(content.image_url.url)
            }
          }
        } else {
          return content
        }
      })
    }
  }
)
```

Sources:
- [app/api/chat/anthropic/route.ts:25-56]()

#### Mistral and Perplexity

- Use OpenAI SDK with a custom `baseURL` since these providers are compatible with the OpenAI API format
- Apply specific model limits from the `CHAT_SETTING_LIMITS`

```typescript
// From app/api/chat/mistral/route.ts
const mistral = new OpenAI({
  apiKey: profile.mistral_api_key || "",
  baseURL: "https://api.mistral.ai/v1"
})
```

Sources:
- [app/api/chat/mistral/route.ts:22-25]()
- [app/api/chat/perplexity/route.ts:21-24]()

## Error Handling

The system includes robust error handling for common issues with LLM API integration:

```mermaid
flowchart TD
    API["API Route Handler"] --> TryBlock["Try Block"]
    
    TryBlock --> APIKeyCheck["API Key Check"]
    
    APIKeyCheck --> |"Key Not Found"| KeyNotFoundError["API Key Not Found Error"]
    APIKeyCheck --> |"Key Invalid"| InvalidKeyError["Incorrect API Key Error"]
    
    TryBlock --> ProviderCall["Provider API Call"]
    
    ProviderCall --> |"Provider Error"| ProviderError["Provider API Error"]
    ProviderCall --> |"Success"| StreamResponse["Stream Response"]
    
    KeyNotFoundError --> ErrorResponse["Error Response"]
    InvalidKeyError --> ErrorResponse
    ProviderError --> ErrorResponse
    
    StreamResponse --> |"Parsing Error"| ParsingError["Stream Parsing Error"]
    StreamResponse --> |"Success"| SuccessResponse["Success Response"]
    
    ParsingError --> ErrorResponse
```

Key error handling features:

1. **API Key Validation**
   - Checks if API key exists and is valid
   - Returns specific error messages directing users to their profile settings

2. **Provider API Errors**
   - Catches errors from provider API calls
   - Returns appropriate status codes and error messages

3. **Stream Processing Errors**
   - Handles errors during stream processing
   - Returns fallback error responses

Sources:
- [app/api/chat/anthropic/route.ts:73-110]()
- [app/api/chat/openai/route.ts:42-57]()
- [app/api/chat/mistral/route.ts:40-55]()
- [app/api/chat/perplexity/route.ts:35-50]()

## Integration with Front-end

The LLM Integration System connects to the front-end through typed interfaces and consistent API patterns:

| Component | Description |
|-----------|-------------|
| Model Selection | Uses `LLMID` and provider model lists to populate model selection UI |
| Chat Settings | Uses `CHAT_SETTING_LIMITS` to validate and constrain user settings |
| API Endpoints | Provides consistent `/api/chat/{provider}` routes for all requests |
| Response Format | Returns streaming responses with consistent format across providers |

Sources:
- [types/llms.ts:3-77]()
- [lib/chat-setting-limits.ts:3-240]()

## Supported Model Providers

The system currently supports the following LLM providers:

| Provider | API Compatibility | Models |
|----------|-------------------|--------|
| OpenAI | Native OpenAI SDK | GPT-3.5, GPT-4, GPT-4o |
| Anthropic | Anthropic SDK | Claude 2.1, Claude 3 (Haiku, Sonnet, Opus), Claude 3.5 |
| Google | Google API | Gemini Pro, Gemini Pro Vision, Gemini 1.5 |
| Mistral | OpenAI-compatible | Mistral Tiny, Small, Medium, Large |
| Groq | OpenAI-compatible | LLaMA3, Mixtral 8x7b, Gemma |
| Perplexity | OpenAI-compatible | Multiple models including pplx and Sonar |
| OpenRouter | OpenAI-compatible | Access to multiple model providers |

Sources:
- [types/llms.ts:12-62]()
- [lib/chat-setting-limits.ts:11-239]()
- [lib/models/llm/groq-llm-list.ts:65-70]()

## System Limitations and Constraints

The LLM Integration System has several inherent limitations:

1. **API Key Management**
   - Users must provide their own API keys
   - Keys are stored in the user's profile

2. **Provider-Specific Limitations**
   - Each provider has unique rate limits, quota constraints, and pricing
   - Model availability may vary by region or change over time

3. **Response Formatting**
   - Different providers may return responses in slightly different formats
   - The system attempts to normalize these differences

4. **Token Limits**
   - Each model has specific context and output token limits
   - These limits are enforced through the `CHAT_SETTING_LIMITS` configuration

Sources:
- [lib/chat-setting-limits.ts:3-240]()
- [app/api/chat/openai/route.ts:42-57]()
- [app/api/chat/anthropic/route.ts:96-110]()

---

