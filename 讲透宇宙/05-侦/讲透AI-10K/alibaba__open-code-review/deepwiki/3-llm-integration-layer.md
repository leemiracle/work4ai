<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/open-code-review · page 3 LLM Integration Layer · fetched 2026-11-19 -->

# LLM Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/llm/providers.go](internal/llm/providers.go)
- [internal/llm/providers_test.go](internal/llm/providers_test.go)
- [pages/src/content/docs/en/configuration.md](pages/src/content/docs/en/configuration.md)
- [pages/src/content/docs/ja/configuration.md](pages/src/content/docs/ja/configuration.md)
- [pages/src/content/docs/ko/configuration.md](pages/src/content/docs/ko/configuration.md)
- [pages/src/content/docs/ru/configuration.md](pages/src/content/docs/ru/configuration.md)
- [pages/src/content/docs/zh/configuration.md](pages/src/content/docs/zh/configuration.md)

</details>



The **LLM Integration Layer** provides a unified abstraction over diverse Large Language Model (LLM) providers within Open Code Review (OCR). It decouples the core code review logic from specific API protocols, managing endpoint resolution, credential handling, protocol translation, and token usage accounting across multiple vendors [internal/llm/client.go:90-94]().

For detailed technical references, refer to the child pages:
- [Provider Registry](#3.1) — Static provider registry, supported protocols, model lists, lookup APIs, and shared TypeScript/Kotlin presets [internal/llm/providers.go:5-41]().
- [LLM Client and Endpoint Resolution](#3.2) — Credential chaining via `ResolveEndpoint`, client implementations (`AnthropicClient`, `OpenAIClient`, `OpenAIResponsesClient`, `BedrockClient`), token counting, and retry boundaries [internal/llm/resolver.go:82-147](), [internal/llm/client.go:90-162]().

Sources:  
[internal/llm/client.go:90-94](), [internal/llm/providers.go:5-41](), [internal/llm/resolver.go:82-147]()

---

## Overview

OCR interacts with all underlying LLMs through the `LLMClient` interface defined in [internal/llm/client.go:90-94](). This abstraction enables components such as the review agent and scanning pipelines to request chat completions and invoke tools without depending on the peculiarities of any single LLM provider or protocol.

The integration layer is composed of three primary subsystems:
- **Provider Registry**: A static catalog of LLM providers, canonical protocols (`ProtocolAnthropic`, `ProtocolOpenAIChatCompletions`, `ProtocolOpenAIResponses`, `ProtocolAnthropicBedrock`), default Base URLs, authentication headers, and environment variable fallbacks [internal/llm/providers.go:13-41]().
- **Endpoint and Credential Resolution**: A resolution engine (`ResolveEndpoint`) that determines effective endpoints and credentials by inspecting configuration files, environment variables, and ambient chains [internal/llm/resolver.go:82-147]().
- **Protocol Clients and Adapters**: Concrete implementations of `LLMClient` (`AnthropicClient`, `OpenAIClient`, `OpenAIResponsesClient`, `BedrockClient`) that translate internal chat payloads [internal/llm/client.go:90-162](), [internal/llm/responses_client.go:24-160]().

### LLM Client Initialization Flow

Title: "LLM Client Initialization Flow"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserPromptOrConfig"] --> B["ResolveEndpoint()"]
        B --> C["tryOCRConfig()"]
        B --> D["tryOCREnv()"]
    end

    subgraph "CodeEntitySpace"
        C --> E["ResolvedEndpoint"]
        D --> E
        E --> F["NewLLMClient()"]
        F --> G["AnthropicClient"]
        F --> H["OpenAIClient"]
        F --> I["OpenAIResponsesClient"]
        F --> J["BedrockClient"]
    end
```

Sources:  
[internal/llm/resolver.go:82-131](), [internal/llm/client.go:90-162](), [internal/llm/responses_client.go:24-160]()

---

## Provider Registry

The **Provider Registry** defines a curated list of supported LLM providers as static presets. Each `Provider` specifies its canonical `Name`, `Protocol`, `BaseURL`, authentication requirements, environment variable fallbacks, and supported model catalogs [internal/llm/providers.go:14-41]().

Registry lookup functions (`LookupProvider`, `ListProviders`) return thread-safe copies of provider structures and model slices to ensure runtime immutability [internal/llm/providers_test.go:12-121](). Code generation targets (`go generate ./internal/llm`) synchronize these definitions into frontend TypeScript and Kotlin plugin metadata [internal/llm/providers.go:5-6]().

For details, see [Provider Registry](#3.1).

Sources:  
[internal/llm/providers.go:5-41](), [internal/llm/providers_test.go:12-121]()

---

## LLM Client and Endpoint Resolution

This subsystem handles dynamic endpoint resolution, credential chaining, and protocol client dispatch:
- **Endpoint Resolution**: Cascades fallbacks from configuration files to environment variables and ambient SDK chains (such as AWS SigV4 for Bedrock) [internal/llm/resolver.go:82-147]().
- **Client Dispatch**: Instantiates protocol-specific clients based on the resolved protocol type [internal/llm/client.go:90-162]().
- **Middleware and Resilience**: Implements token counting, reasoning content extraction, session key tracking, and retry boundaries.

For details, see [LLM Client and Endpoint Resolution](#3.2).

Sources:  
[internal/llm/resolver.go:82-147](), [internal/llm/client.go:90-162](), [internal/llm/responses_client.go:1-160]()

---

## Data Mapping: Natural Language Intent to Protocol Clients

Title: "Data Mapping from Natural Language Intent to Protocol Clients"

```mermaid
classDiagram
    subgraph "NaturalLanguageSpace"
        class UserConversationIntent {
            +String Role
            +String TextContent
        }
    end

    subgraph "CodeEntitySpace"
        class Message {
            +String Role
            +Any Content
            +String ToolCallID
            +ToolCall[] ToolCalls
            +NativeTurn Native
            +String ReasoningContent
        }

        class LLMClient {
            <<interface>>
            +CompletionsWithCtx(context.Context, ChatRequest) : ChatResponse
        }

        class AnthropicClient {
            +CompletionsWithCtx()
        }

        class OpenAIClient {
            +CompletionsWithCtx()
        }

        class OpenAIResponsesClient {
            +CompletionsWithCtx()
        }

        class BedrockClient {
            +CompletionsWithCtx()
        }

        UserConversationIntent --> Message : "Parsed into internal struct"
        Message --> LLMClient : "Passed via ChatRequest"
        LLMClient <|-- AnthropicClient
        LLMClient <|-- OpenAIClient
        LLMClient <|-- OpenAIResponsesClient
        LLMClient <|-- BedrockClient
    end
```

Sources:  
[internal/llm/client.go:80-117](), [internal/llm/providers.go:13-38](), [internal/llm/resolver.go:50-67]()

---

## Summary

The LLM Integration Layer provides vendor abstraction via the `LLMClient` interface, static discovery through the Provider Registry, and robust credential resolution and protocol mapping.

For deeper implementation details, visit the child pages:
- [Provider Registry](#3.1)
- [LLM Client and Endpoint Resolution](#3.2)

Sources:  
[internal/llm/client.go:90-160](), [internal/llm/providers.go:13-228](), [internal/llm/resolver.go:82-147](), [internal/llm/responses_client.go:1-160](), [internal/llm/providers_test.go:12-143]()

---

