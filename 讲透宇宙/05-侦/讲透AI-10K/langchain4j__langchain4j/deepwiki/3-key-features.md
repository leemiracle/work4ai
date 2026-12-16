<!-- source: DeepWiki mcp.deepwiki.com · repo langchain4j/langchain4j · page 3 Key Features · fetched 2026-11-19 -->

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/integrations/embedding-models/azure-open-ai.md](docs/docs/integrations/embedding-models/azure-open-ai.md)
- [docs/docs/integrations/embedding-models/open-ai-official.md](docs/docs/integrations/embedding-models/open-ai-official.md)
- [docs/docs/integrations/embedding-models/open-ai.md](docs/docs/integrations/embedding-models/open-ai.md)
- [docs/docs/integrations/image-models/azure-dall-e.md](docs/docs/integrations/image-models/azure-dall-e.md)
- [docs/docs/integrations/image-models/dall-e.md](docs/docs/integrations/image-models/dall-e.md)
- [docs/docs/integrations/image-models/imagen.md](docs/docs/integrations/image-models/imagen.md)
- [docs/docs/integrations/image-models/open-ai-official.md](docs/docs/integrations/image-models/open-ai-official.md)
- [docs/docs/integrations/image-models/workers-ai.md](docs/docs/integrations/image-models/workers-ai.md)
- [docs/docs/integrations/language-models/azure-open-ai.md](docs/docs/integrations/language-models/azure-open-ai.md)
- [docs/docs/integrations/language-models/ollama.md](docs/docs/integrations/language-models/ollama.md)
- [docs/docs/integrations/language-models/open-ai-official.md](docs/docs/integrations/language-models/open-ai-official.md)
- [docs/docs/integrations/language-models/open-ai.md](docs/docs/integrations/language-models/open-ai.md)
- [docs/docs/integrations/language-models/openai-compatible.md](docs/docs/integrations/language-models/openai-compatible.md)
- [docs/docs/tutorials/ai-services.md](docs/docs/tutorials/ai-services.md)
- [docs/docs/tutorials/payara-micro-integration.md](docs/docs/tutorials/payara-micro-integration.md)
- [docs/docs/tutorials/rag.md](docs/docs/tutorials/rag.md)
- [docs/docs/tutorials/spring-boot-integration.md](docs/docs/tutorials/spring-boot-integration.md)

</details>



This page introduces the major cross-cutting features of LangChain4j, providing high-level summaries and links to dedicated sub-pages. These capabilities form the bridge between raw LLM communication and complex application logic, including tool execution, streaming, structured output, retrieval, memory, and safety guardrails.

For foundational interfaces and data types (`ChatModel`, `ChatMessage`, `Embedding`, etc.), see [Core Abstractions and Interfaces](#2.2). For the AI Services framework that orchestrates these features, see [AI Services Framework](#2.3).

---

## How Features Integrate at Runtime

These features are individually optional and are orchestrated by `DefaultAiServices` during a method invocation. The framework manages the flow from input validation to final output parsing.

**AI Services Runtime Orchestration**

```mermaid
flowchart TD
    User["User calls AI Service method"] --> DAS["DefaultAiServices.invoke()"]
    DAS --> IG["InputGuardrail.validate()"]
    IG --> Mem["ChatMemory.messages()"]
    Mem --> Aug["RetrievalAugmentor.augment()"]
    Aug --> LLM["ChatModel.chat() or StreamingChatModel.chat()"]
    LLM --> Dec{"ToolExecutionRequests present?"}
    Dec -->|"Yes"| Exec["ToolExecutor.execute()"]
    Exec --> LLM
    Dec -->|"No"| OG["OutputGuardrail.validate()"]
    OG --> Parse["ServiceOutputParser.parse()"]
    Parse --> Ret["Return Result or TokenStream"]
```
Sources: [docs/docs/tutorials/ai-services.md:85-95](), [docs/docs/tutorials/spring-boot-integration.md:141-150]()

---

## Feature Summary

| Feature | Sub-page | Primary Interface(s) | Key Implementing Classes |
|---------|----------|---------------------|--------------------------|
| Tools & Function Calling | [Tools and Function Calling](#3.1) | `ToolProvider`, `ToolExecutor` | `DefaultToolExecutor` |
| MCP Integration | [Model Context Protocol (MCP) Integration](#3.2) | `ToolProvider` | `McpToolProvider`, `McpClient` |
| Streaming Responses | [Streaming Responses](#3.3) | `StreamingChatModel` | `TokenStream`, `AiServiceTokenStream` |
| Structured Outputs | [Structured Outputs and JSON Schema](#3.4) | `ResponseFormat`, `JsonSchema` | `ServiceOutputParser` |
| RAG | [RAG (Retrieval Augmented Generation)](#3.5) | `RetrievalAugmentor` | `DefaultRetrievalAugmentor`, `ContentRetriever` |
| Chat Memory | [Chat Memory and Context Management](#3.6) | `ChatMemory` | `MessageWindowChatMemory`, `TokenWindowChatMemory` |
| Guardrails | [Guardrails and Content Moderation](#3.7) | `InputGuardrail`, `OutputGuardrail` | `ModerationModel` |
| Skills System | [Skills System](#3.9) | `Skill` | `FileSystemSkillLoader`, `ClassPathSkillLoader` |
| Decision Models | [Decision Models](#3.10) | `DecisionRequest` | `DecisionServices` |

Sources: [docs/docs/tutorials/ai-services.md:35-45]()

---

## Code Entity Map

The following diagram associates high-level features with concrete classes and interfaces found in the codebase.

**Feature-to-Code Entity Relationships**

```mermaid
classDiagram
    class DefaultAiServices {
        +invoke()
    }
    class ChatMemory {
        <<interface>>
        +messages()
        +add()
    }
    class ToolProvider {
        <<interface>>
        +provideTools()
    }
    class RetrievalAugmentor {
        <<interface>>
        +augment()
    }
    class TokenStream {
        <<interface>>
        +onPartialResponse()
        +start()
    }
    class ServiceOutputParser {
        +parse()
    }
    class InputGuardrail {
        <<interface>>
        +validate()
    }

    DefaultAiServices --> ChatMemory : manages context
    DefaultAiServices --> ToolProvider : discovers tools
    DefaultAiServices --> RetrievalAugmentor : performs RAG
    DefaultAiServices --> ServiceOutputParser : formats POJOs
    DefaultAiServices ..> TokenStream : returns for streaming
    DefaultAiServices --> InputGuardrail : safety check
```
Sources: [docs/docs/tutorials/ai-services.md:85-95](), [docs/docs/tutorials/spring-boot-integration.md:141-150]()

---

## Tools and Function Calling
→ Full documentation: [Tools and Function Calling](#3.1)

LangChain4j allows LLMs to trigger Java code. Methods annotated with `@Tool` are converted into `ToolSpecification` objects and sent to the LLM. When the LLM returns a `ToolExecutionRequest`, the framework invokes the method and returns the result to the LLM. This feature is supported across various providers like OpenAI, Azure OpenAI, and Ollama [docs/docs/integrations/language-models/open-ai.md:141-142](), [docs/docs/integrations/language-models/azure-open-ai.md:154-156](), [docs/docs/integrations/language-models/ollama.md:134-136]().

*   **Key types:** `@Tool`, `ToolSpecification`, `ToolProvider`.
*   **Automation:** AI Services handle the tool execution loop automatically, allowing the model to call multiple tools in sequence or in parallel.

Sources: [docs/docs/tutorials/spring-boot-integration.md:149-171](), [docs/docs/integrations/language-models/open-ai.md:141-142](), [docs/docs/integrations/language-models/azure-open-ai.md:154-156](), [docs/docs/integrations/language-models/ollama.md:134-136]()

---

## Model Context Protocol (MCP) Integration
→ Full documentation: [Model Context Protocol (MCP) Integration](#3.2)

MCP is a standard for exposing tools and resources to LLMs. LangChain4j integrates MCP via the `ToolProvider` interface. A `McpToolProvider` can dynamically fetch tool definitions from MCP servers and make them available to AI Services at runtime.

Sources: [docs/docs/tutorials/ai-services.md:41-42]()

---

## Streaming Responses
→ Full documentation: [Streaming Responses](#3.3)

Streaming allows for token-by-token delivery of LLM responses to improve perceived latency. AI Services support streaming by returning a `TokenStream`, which provides a fluent API for handling partial responses. Providers like OpenAI, Azure OpenAI, and Ollama offer streaming capabilities [docs/docs/integrations/language-models/open-ai.md:175-176](), [docs/docs/integrations/language-models/azure-open-ai.md:105-106](), [docs/docs/integrations/language-models/ollama.md:144-146]().

*   **Key types:** `StreamingChatModel`, `TokenStream`.
*   **Implementation:** Supports SSE/WebSocket delivery across various providers.

Sources: [docs/docs/tutorials/ai-services.md:14-15](), [docs/docs/integrations/language-models/open-ai.md:175-176](), [docs/docs/integrations/language-models/azure-open-ai.md:105-106](), [docs/docs/integrations/language-models/ollama.md:144-146]()

---

## Structured Outputs and JSON Schema
→ Full documentation: [Structured Outputs and JSON Schema](#3.4)

The framework can automatically convert LLM responses into Java types, including POJOs, Enums, and Collections. It uses `ResponseFormat` with `JSON_SCHEMA` for providers that support strict validation, or `ServiceOutputParser` for text-based parsing and deserialization. OpenAI models support structured outputs for both tools and response formats [docs/docs/integrations/language-models/open-ai.md:141-142]().

*   **Key types:** `ResponseFormat`, `JsonSchema`, `ServiceOutputParser`.

Sources: [docs/docs/tutorials/ai-services.md:35-37](), [docs/docs/integrations/language-models/open-ai.md:141-142]()

---

## RAG (Retrieval-Augmented Generation)
→ Full documentation: [RAG (Retrieval Augmented Generation)](#3.5)

RAG enhances LLM responses with private data. The `RetrievalAugmentor` orchestrates the retrieval process, using `ContentRetriever` to fetch relevant information from an `EmbeddingStore`. LangChain4j offers "Easy RAG" for quick setup and more advanced RAG for customization [docs/docs/tutorials/rag.md:85-101]().

*   **Key types:** `RetrievalAugmentor`, `ContentRetriever`, `EmbeddingStore`.
*   **Stages:** Includes Indexing and Retrieval pipelines [docs/docs/tutorials/rag.md:40-73]().

Sources: [docs/docs/tutorials/rag.md:40-73](), [docs/docs/tutorials/rag.md:85-101]()

---

## Chat Memory and Context Management
→ Full documentation: [Chat Memory and Context Management](#3.6)

`ChatMemory` maintains the state of a conversation. LangChain4j provides implementations that manage message windows by count (`MessageWindowChatMemory`) or by token usage (`TokenWindowChatMemory`).

*   **Key types:** `ChatMemory`, `MessageWindowChatMemory`, `TokenWindowChatMemory`, `@MemoryId`.

Sources: [docs/docs/tutorials/ai-services.md:40-41]()

---

## Guardrails and Content Moderation
→ Full documentation: [Guardrails and Content Moderation](#3.7)

Guardrails provide safety checks for inputs and outputs. The framework supports auto-moderation via the `@Moderate` annotation and specific provider integrations like AWS Bedrock Guardrails or OpenAI Moderation.

*   **Key types:** `InputGuardrail`, `OutputGuardrail`, `ModerationModel`.

Sources: [docs/docs/tutorials/ai-services.md:143-146]()

---

## Observability and Metrics
→ Full documentation: [Observability and Metrics](#3.8)

LangChain4j includes built-in support for monitoring AI Service execution. The framework integrates with Micrometer and Spring Observability to provide metrics and tracing for requests and responses. For example, OpenAI models can log requests and responses [docs/docs/integrations/language-models/open-ai.md:88-89]().

Sources: [docs/docs/integrations/language-models/open-ai.md:88-89]()

---

## Skills System
→ Full documentation: [Skills System](#3.9)

The Skills system is a framework for providing LLMs with complex capabilities through pre-defined tool sets. It allows models to activate specific skills and read required resources dynamically.

*   **Key types:** `Skill`, `FileSystemSkillLoader`, `ClassPathSkillLoader`.

Sources: [docs/docs/tutorials/ai-services.md:41-42]()

---

## Decision Models
→ Full documentation: [Decision Models](#3.10)

Decision models abstract the process of making choices or extracting structured values from LLM outputs. This feature leverages `DecisionRequest` and `FreeFormValue` in `langchain4j-core` and integrates with `DecisionServices` in AI Services. Provider implementations, such as those for OpenAI and OpenAI Official SDK, enable LLMs to act as decision engines.

Sources: [docs/docs/integrations/language-models/open-ai.md:141-142](), [docs/docs/integrations/language-models/open-ai-official.md:177-178]()

---

