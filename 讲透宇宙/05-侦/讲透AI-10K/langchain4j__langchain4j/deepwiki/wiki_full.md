# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [README.md](README.md)
- [code-execution-engines/langchain4j-code-execution-engine-graalvm-polyglot/pom.xml](code-execution-engines/langchain4j-code-execution-engine-graalvm-polyglot/pom.xml)
- [docs/docs/get-started.md](docs/docs/get-started.md)
- [docs/docs/intro.md](docs/docs/intro.md)
- [docs/docs/latest-release-notes.md](docs/docs/latest-release-notes.md)
- [docs/src/components/HomepageFeatures/index.js](docs/src/components/HomepageFeatures/index.js)
- [docs/src/components/HomepageFeatures/styles.module.css](docs/src/components/HomepageFeatures/styles.module.css)
- [docs/start.bat](docs/start.bat)
- [docs/static/img/framework-logos.svg](docs/static/img/framework-logos.svg)
- [docs/static/img/functionality-logos.svg](docs/static/img/functionality-logos.svg)
- [docs/static/img/llm-logos.svg](docs/static/img/llm-logos.svg)
- [langchain4j-azure-open-ai/pom.xml](langchain4j-azure-open-ai/pom.xml)
- [langchain4j-bedrock/pom.xml](langchain4j-bedrock/pom.xml)
- [langchain4j-bom/pom.xml](langchain4j-bom/pom.xml)
- [langchain4j-cassandra/pom.xml](langchain4j-cassandra/pom.xml)
- [langchain4j-core/pom.xml](langchain4j-core/pom.xml)
- [langchain4j-elasticsearch/pom.xml](langchain4j-elasticsearch/pom.xml)
- [langchain4j-infinispan/pom.xml](langchain4j-infinispan/pom.xml)
- [langchain4j-local-ai/pom.xml](langchain4j-local-ai/pom.xml)
- [langchain4j-milvus/pom.xml](langchain4j-milvus/pom.xml)
- [langchain4j-mongodb-atlas/pom.xml](langchain4j-mongodb-atlas/pom.xml)
- [langchain4j-opensearch/pom.xml](langchain4j-opensearch/pom.xml)
- [langchain4j-parent/pom.xml](langchain4j-parent/pom.xml)
- [langchain4j-pgvector/pom.xml](langchain4j-pgvector/pom.xml)
- [langchain4j-pinecone/pom.xml](langchain4j-pinecone/pom.xml)
- [langchain4j-qdrant/pom.xml](langchain4j-qdrant/pom.xml)
- [langchain4j-vertex-ai-gemini/pom.xml](langchain4j-vertex-ai-gemini/pom.xml)
- [langchain4j-vertex-ai/pom.xml](langchain4j-vertex-ai/pom.xml)
- [langchain4j-weaviate/pom.xml](langchain4j-weaviate/pom.xml)
- [langchain4j/pom.xml](langchain4j/pom.xml)
- [pom.xml](pom.xml)

</details>



LangChain4j is a Java framework designed to simplify the integration of Large Language Models (LLMs) into Java applications. The framework provides unified APIs for interacting with 20+ LLM providers, high-level abstractions for common patterns like AI Services and Agentic Systems, and comprehensive tooling for building LLM-powered applications including chatbots, agents, and RAG (Retrieval Augmented Generation) systems. [README.md:1-48](), [docs/docs/intro.md:54-58]().

The project aims to provide a Java counterpart to popular Python and JavaScript frameworks, offering a unified interface to avoid proprietary API lock-in and a comprehensive toolbox ranging from low-level prompt templating to high-level patterns like Agents and RAG. [docs/docs/intro.md:10-40](). LangChain4j is built idiomatically for Java, emphasizing type safety, POJOs, annotations, interfaces, dependency injection, fluent APIs, and first-class integrations with frameworks like Quarkus, Spring Boot, Helidon, and Micronaut. [README.md:42-46](), [docs/docs/intro.md:36-41]().

**Sources:** [README.md:1-83](), [docs/docs/intro.md:1-41](), [docs/docs/intro.md:54-58]()

## Key Capabilities

LangChain4j provides three main value propositions for Java developers working with LLMs:

### Unified APIs
The framework defines common interfaces that abstract over provider-specific implementations. This allows developers to switch between LLM providers (OpenAI, Anthropic, Google Gemini, AWS Bedrock, Azure OpenAI, etc.) or embedding stores (Pinecone, Milvus, Weaviate, etc.) without rewriting application code. [README.md:20-25](), [docs/docs/intro.md:13-18](). LangChain4j currently supports over 20 LLM providers and over 30 embedding stores. [README.md:24-25](), [docs/docs/intro.md:17-18]().

Key interfaces defined in `langchain4j-core` include:
- `ChatModel` and `StreamingChatModel` for conversational interactions. [docs/docs/intro.md:92]()
- `EmbeddingModel` for generating vector representations of text. [docs/docs/intro.md:56]()
- `EmbeddingStore` for vector database interactions and similarity search. [docs/docs/intro.md:55]()

**Sources:** [README.md:20-25](), [langchain4j-core/pom.xml:12-15](), [docs/docs/intro.md:13-18](), [docs/docs/intro.md:54-60](), [docs/docs/intro.md:89-98]()

### AI Services Framework
AI Services allow developers to define LLM interactions through annotated Java interfaces. The framework uses dynamic proxies created by `dev.langchain4j.service.AiServices` to handle:
- **Message templating**: Using annotations like `@UserMessage` and `@SystemMessage` to format prompts. [docs/docs/intro.md:65]()
- **Structured Outputs**: Automatic mapping of LLM responses to POJOs, enums, or collections. [docs/docs/intro.md:68]()
- **Tool Execution**: Automatic discovery and execution of methods annotated with `@Tool`. [docs/docs/intro.md:69]()
- **Context Management**: Integration with `dev.langchain4j.memory.ChatMemory` (e.g., `dev.langchain4j.memory.chat.MessageWindowChatMemory`) to maintain conversation state. [docs/docs/intro.md:66]()

**Sources:** [docs/docs/intro.md:62-70](), [langchain4j/pom.xml:12-15]()

### Agentic Systems
The framework supports building "Agents"—autonomous entities that use LLMs to reason, use tools, and accomplish complex tasks. This includes:
- **Multi-Agent Orchestration**: Coordination between specialized agents via modules like `langchain4j-agentic` and `langchain4j-agentic-a2a`. [pom.xml:137-138]()
- **Agentic Patterns**: Support for Supervisor and Planner-based architectures via `langchain4j-agentic-patterns`. [pom.xml:140]()
- **MCP Integration**: Using the Model Context Protocol (MCP) to connect agents to external tools and resources via `langchain4j-mcp` and `langchain4j-agentic-mcp`. [pom.xml:24-25](), [pom.xml:139]()
- **Skills System**: A framework for loading and managing LLM capabilities through `langchain4j-skills`. [docs/docs/intro.md:64]()

**Sources:** [docs/docs/intro.md:63-64](), [pom.xml:24-25](), [pom.xml:137-140]()

## High-Level Architecture

```mermaid
graph TB
    subgraph "ApplicationLayer"
        JavaApplications["Java Applications"]
    end
    
    subgraph "HighLevelAPIs"
        AISERVICES["dev.langchain4j.service.AiServices"]
        RAG["dev.langchain4j.rag.RetrievalAugmentor"]
    end
    
    subgraph "CoreAbstractions"
        CHATMODEL["dev.langchain4j.model.chat.ChatModel"]
        STREAMING["dev.langchain4j.model.chat.StreamingChatModel"]
        EMBEDDING["dev.langchain4j.model.embedding.EmbeddingModel"]
        RETRIEVER["dev.langchain4j.rag.content.retriever.ContentRetriever"]
    end
    
    subgraph "ProviderImplementations"
        OPENAI["dev.langchain4j.model.openai.OpenAiChatModel"]
        AZURE["dev.langchain4j.azure.AzureOpenAiChatModel"]
        ANTHROPIC["dev.langchain4j.model.anthropic.AnthropicChatModel"]
        GEMINI["dev.langchain4j.model.google.GoogleAiGeminiChatModel"]
        BEDROCK["dev.langchain4j.model.bedrock.BedrockChatModel"]
        OTHER["20+ Other Providers"]
    end
    
    subgraph "InfrastructureIntegrations"
        MCP["dev.langchain4j.mcp.McpClient"]
        VECTOR["dev.langchain4j.store.embedding.EmbeddingStore"]
        DOCS["dev.langchain4j.data.document.parser.DocumentParser"]
    end
    
    JavaApplications --> AISERVICES
    JavaApplications --> RAG
    
    AISERVICES --> CHATMODEL
    AISERVICES --> STREAMING
    AISERVICES --> RETRIEVER
    RAG --> RETRIEVER
    
    CHATMODEL -.->|implements| OPENAI
    CHATMODEL -.->|implements| AZURE
    CHATMODEL -.->|implements| ANTHROPIC
    CHATMODEL -.->|implements| GEMINI
    CHATMODEL -.->|implements| BEDROCK
    CHATMODEL -.->|implements| OTHER
    
    RETRIEVER --> VECTOR
    AISERVICES --> MCP
```

**Architecture Diagram: LangChain4j System Layers**

This diagram illustrates the separation between high-level declarative APIs (`dev.langchain4j.service.AiServices`) and the low-level "primitives" defined in the `langchain4j-core` module. This decoupling allows developers to swap providers like `dev.langchain4j.model.openai.OpenAiChatModel` with `dev.langchain4j.model.anthropic.AnthropicChatModel` without changing application logic. [docs/docs/intro.md:89-98]()

**Sources:** [pom.xml:11-145](), [langchain4j-core/pom.xml:12-15](), [docs/docs/intro.md:89-105]()

## Module Structure

The project is organized as a Maven multi-module project with a clear hierarchy:

| Module | Purpose |
|--------|---------|
| `langchain4j-parent` | Manages common dependency versions and build plugins. [langchain4j-parent/pom.xml:1-10]() |
| `langchain4j-bom` | Bill of Materials for managing consistent versions across modules. [langchain4j-bom/pom.xml:12-17]() |
| `langchain4j-core` | Fundamental interfaces (`ChatModel`, `EmbeddingStore`) and data types (`ChatMessage`, `Content`). [langchain4j-core/pom.xml:12-15]() |
| `langchain4j` | The main library containing AI Services, RAG, and tool execution logic. [langchain4j/pom.xml:12-15]() |
| `langchain4j-{provider}` | Specific integrations for LLMs (e.g., `langchain4j-open-ai`, `langchain4j-bedrock`). [pom.xml:35-57]() |
| `langchain4j-{store}` | Integrations for vector databases (e.g., `langchain4j-pinecone`, `langchain4j-milvus`). [pom.xml:73-96]() |

```mermaid
graph LR
    subgraph "BuildManagement"
        AGG["langchain4j-aggregator<br/>pom.xml"]
        PARENT["langchain4j-parent<br/>DependencyMgmt"]
        BOM["langchain4j-bom<br/>VersionMgmt"]
    end
    
    subgraph "CoreAndLogic"
        CORE["langchain4j-core<br/>Interfaces"]
        MAIN["langchain4j<br/>High-levelAPI"]
    end
    
    subgraph "Integrations"
        PROVIDERS["langchain4j-anthropic<br/>langchain4j-azure-open-ai<br/>langchain4j-bedrock<br/>..."]
        STORES["langchain4j-azure-ai-search<br/>langchain4j-cassandra<br/>langchain4j-chroma<br/>..."]
        HTTP_CLIENTS["langchain4j-http-client-jdk<br/>langchain4j-http-client-apache<br/>langchain4j-http-client-okhttp"]
        EMBEDDINGS["langchain4j-embeddings-all-minilm-l6-v2<br/>langchain4j-embeddings-bge-small-en<br/>..."]
        DOCUMENT_LOADERS["langchain4j-document-loader-amazon-s3<br/>langchain4j-document-loader-github<br/>..."]
        DOCUMENT_PARSERS["langchain4j-document-parser-apache-pdfbox<br/>langchain4j-document-parser-markdown<br/>..."]
        CODE_EXECUTION_ENGINES["langchain4j-code-execution-engine-graalvm-polyglot<br/>langchain4j-code-execution-engine-judge0<br/>..."]
        WEB_SEARCH_ENGINES["langchain4j-web-search-engine-google-custom<br/>langchain4j-web-search-engine-tavily<br/>..."]
        EXPERIMENTAL["langchain4j-experimental-sql<br/>langchain4j-agentic<br/>..."]
    end
    
    AGG --> PARENT
    AGG --> BOM
    AGG --> CORE
    AGG --> MAIN
    AGG --> PROVIDERS
    AGG --> STORES
    AGG --> HTTP_CLIENTS
    AGG --> EMBEDDINGS
    AGG --> DOCUMENT_LOADERS
    AGG --> DOCUMENT_PARSERS
    AGG --> CODE_EXECUTION_ENGINES
    AGG --> WEB_SEARCH_ENGINES
    AGG --> EXPERIMENTAL

    PARENT --> CORE
    CORE --> MAIN
    MAIN --> PROVIDERS
    MAIN --> STORES
    MAIN --> HTTP_CLIENTS
    MAIN --> EMBEDDINGS
    MAIN --> DOCUMENT_LOADERS
    MAIN --> DOCUMENT_PARSERS
    MAIN --> CODE_EXECUTION_ENGINES
    MAIN --> WEB_SEARCH_ENGINES
    MAIN --> EXPERIMENTAL

    PROVIDERS --> CORE
    STORES --> CORE
    HTTP_CLIENTS --> CORE
    EMBEDDINGS --> CORE
    DOCUMENT_LOADERS --> CORE
    DOCUMENT_PARSERS --> CORE
    CODE_EXECUTION_ENGINES --> CORE
    WEB_SEARCH_ENGINES --> CORE
    EXPERIMENTAL --> CORE
```

**Module Structure Diagram: Maven Multi-Module Organization**

**Sources:** [pom.xml:1-140](), [langchain4j-parent/pom.xml:1-48](), [langchain4j-bom/pom.xml:1-22]()

## Core Data Entities

The framework centers around the flow of `dev.langchain4j.data.message.ChatMessage` objects and their associated content.

```mermaid
graph TD
    subgraph "MessageEntities"
        MSG["dev.langchain4j.data.message.ChatMessage"]
        USER["dev.langchain4j.data.message.UserMessage"]
        SYSTEM["dev.langchain4j.data.message.SystemMessage"]
        AI["dev.langchain4j.data.message.AiMessage"]
        TOOL_RES["dev.langchain4j.data.message.ToolExecutionResultMessage"]
    end
    
    subgraph "ContentTypes"
        TEXT["dev.langchain4j.data.message.TextContent"]
        IMAGE["dev.langchain4j.data.message.ImageContent"]
    end
    
    subgraph "ToolEntities"
        SPEC["dev.langchain4j.model.tool.ToolSpecification"]
        REQ["dev.langchain4j.model.tool.ToolExecutionRequest"]
    end
    
    MSG <|-- USER
    MSG <|-- SYSTEM
    MSG <|-- AI
    MSG <|-- TOOL_RES
    
    USER --> TEXT
    USER --> IMAGE
    AI --> REQ
    TOOL_RES --> REQ
```

**Core Data Types Diagram: Message and Content Structure**

- `dev.langchain4j.data.message.UserMessage`: Represents input from the end-user, supporting text and multimodal content (images). [docs/docs/intro.md:92]()
- `dev.langchain4j.data.message.AiMessage`: Represents the response from the LLM, which may contain text or `dev.langchain4j.model.tool.ToolExecutionRequest` objects. [docs/docs/intro.md:92]()
- `dev.langchain4j.data.message.ToolExecutionResultMessage`: Carries the output of a tool back to the LLM. [docs/docs/intro.md:69]()

**Sources:** [langchain4j-core/pom.xml:12-15](), [docs/docs/intro.md:89-98]()

## Project Organization and Versioning

LangChain4j maintains a dual versioning strategy managed in the `langchain4j-bom` module:
- **Stable Version**: Mature APIs and integrations (e.g., `1.23.0-SNAPSHOT`). [langchain4j-bom/pom.xml:20]()
- **Beta Version**: New integrations and experimental modules (e.g., `1.23.0-beta33-SNAPSHOT`). [langchain4j-bom/pom.xml:21]()

The project requires Java 17+ and utilizes Maven for dependency management across its 100+ modules. [langchain4j-parent/pom.xml:39-40](). Quality is maintained via tools like `spotless` for formatting and `detekt` for Kotlin linting. [langchain4j-core/pom.xml:126-136]().

**Sources:** [langchain4j-parent/pom.xml:37-45](), [langchain4j-bom/pom.xml:19-22](), [langchain4j-core/pom.xml:126-136]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code-execution-engines/langchain4j-code-execution-engine-graalvm-polyglot/pom.xml](code-execution-engines/langchain4j-code-execution-engine-graalvm-polyglot/pom.xml)
- [langchain4j-azure-open-ai/pom.xml](langchain4j-azure-open-ai/pom.xml)
- [langchain4j-bedrock/pom.xml](langchain4j-bedrock/pom.xml)
- [langchain4j-bom/pom.xml](langchain4j-bom/pom.xml)
- [langchain4j-cassandra/pom.xml](langchain4j-cassandra/pom.xml)
- [langchain4j-core/pom.xml](langchain4j-core/pom.xml)
- [langchain4j-core/src/main/java/dev/langchain4j/data/document/DocumentSplitter.java](langchain4j-core/src/main/java/dev/langchain4j/data/document/DocumentSplitter.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/ChatMessageType.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/ChatMessageType.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/CustomMessage.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/CustomMessage.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/JacocoIgnoreCoverageGenerated.java](langchain4j-core/src/main/java/dev/langchain4j/internal/JacocoIgnoreCoverageGenerated.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/Utils.java](langchain4j-core/src/main/java/dev/langchain4j/internal/Utils.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/document/DocumentSplitterTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/document/DocumentSplitterTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/message/ChatMessageTypeTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/message/ChatMessageTypeTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/message/CustomMessageTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/message/CustomMessageTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/internal/UtilsTest.java](langchain4j-core/src/test/java/dev/langchain4j/internal/UtilsTest.java)
- [langchain4j-elasticsearch/pom.xml](langchain4j-elasticsearch/pom.xml)
- [langchain4j-infinispan/pom.xml](langchain4j-infinispan/pom.xml)
- [langchain4j-local-ai/pom.xml](langchain4j-local-ai/pom.xml)
- [langchain4j-milvus/pom.xml](langchain4j-milvus/pom.xml)
- [langchain4j-mongodb-atlas/pom.xml](langchain4j-mongodb-atlas/pom.xml)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaCustomMessageChatModelIT.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaCustomMessageChatModelIT.java)
- [langchain4j-opensearch/pom.xml](langchain4j-opensearch/pom.xml)
- [langchain4j-parent/pom.xml](langchain4j-parent/pom.xml)
- [langchain4j-pgvector/pom.xml](langchain4j-pgvector/pom.xml)
- [langchain4j-pinecone/pom.xml](langchain4j-pinecone/pom.xml)
- [langchain4j-qdrant/pom.xml](langchain4j-qdrant/pom.xml)
- [langchain4j-vertex-ai-gemini/pom.xml](langchain4j-vertex-ai-gemini/pom.xml)
- [langchain4j-vertex-ai/pom.xml](langchain4j-vertex-ai/pom.xml)
- [langchain4j-weaviate/pom.xml](langchain4j-weaviate/pom.xml)
- [langchain4j/pom.xml](langchain4j/pom.xml)
- [langchain4j/src/main/java/dev/langchain4j/chain/ConversationalChain.java](langchain4j/src/main/java/dev/langchain4j/chain/ConversationalChain.java)
- [pom.xml](pom.xml)

</details>



This document describes the foundational architecture of LangChain4j, including its layered design, module organization, and key architectural patterns. For details on specific components within the architecture, see the child pages:

*   Project structure and Maven build system: [Project Structure and Build System](#2.1)
*   Core interfaces and abstractions: [Core Abstractions and Interfaces](#2.2)
*   High-level AI Services API: [AI Services Framework](#2.3)
*   Multi-agent orchestration: [Agentic Systems](#2.4)

## Overview

LangChain4j is designed as a modular, provider-agnostic framework for building LLM-powered applications in Java. The architecture follows a clear separation of concerns with three primary layers:

1.  **Core Abstractions Layer** (`langchain4j-core`) - Defines interfaces for models, memory, tools, and other core concepts. [langchain4j-core/pom.xml:12-15]()
2.  **Implementation Layer** (`langchain4j`) - Provides concrete implementations, high-level APIs like AI Services, and common logic. [langchain4j/pom.xml:12-15]()
3.  **Integration Layer** (`langchain4j-{integration}`) - Contains 60+ modules for LLM providers, vector databases, and other services. [pom.xml:31-139]()

This layered approach enables applications to switch between providers without code changes and provides both low-level control and high-level convenience APIs. [README.md:20-33]()

Sources: [pom.xml:11-145](), [langchain4j-core/pom.xml:1-15](), [langchain4j/pom.xml:1-15](), [README.md:20-33]()

## Layered Architecture

### Architecture Diagram: Three-Layer Design

```mermaid
graph TB
    subgraph "Application Code"
        APP["Application"]
    end
    
    subgraph "High-Level APIs"
        AISERVICES["DefaultAiServices<br/>(langchain4j)"]
        AGENTIC["AgenticScope<br/>(langchain4j-agentic)"]
    end
    
    subgraph "Core Abstractions (langchain4j-core)"
        CHATMODEL["ChatModel"]
        STREAMMODEL["StreamingChatModel"]
        EMBEDDING["EmbeddingModel"]
        MEMORY["ChatMemory"]
        TOOLEXEC["ToolExecutor"]
        EMBSTORE["EmbeddingStore"]
    end
    
    subgraph "Integration Modules"
        OPENAI["OpenAiChatModel<br/>(langchain4j-open-ai)"]
        AZURE["AzureOpenAiChatModel<br/>(langchain4j-azure-open-ai)"]
        GEMINI["GoogleAiGeminiChatModel<br/>(langchain4j-google-ai-gemini)"]
        OLLAMA["OllamaChatModel<br/>(langchain4j-ollama)"]
        PINECONE["PineconeEmbeddingStore<br/>(langchain4j-pinecone)"]
        WEAVIATE["WeaviateEmbeddingStore<br/>(langchain4j-weaviate)"]
        PGVECTOR["PgVectorEmbeddingStore<br/>(langchain4j-pgvector)"]
    end
    
    APP --> AISERVICES
    APP --> AGENTIC
    
    AISERVICES --> CHATMODEL
    AISERVICES --> STREAMMODEL
    AISERVICES --> MEMORY
    AISERVICES --> TOOLEXEC
    
    AGENTIC --> CHATMODEL
    AGENTIC --> TOOLEXEC
    
    CHATMODEL --> OPENAI
    CHATMODEL --> AZURE
    CHATMODEL --> GEMINI
    CHATMODEL --> OLLAMA
    
    STREAMMODEL --> OPENAI
    STREAMMODEL --> AZURE
    STREAMMODEL --> GEMINI
    
    EMBSTORE --> PINECONE
    EMBSTORE --> WEAVIATE
    EMBSTORE --> PGVECTOR
```

Sources: [langchain4j-core/pom.xml:1-15](), [langchain4j/pom.xml:1-27](), [pom.xml:11-134]()

### Layer Descriptions

#### Core Abstractions Layer
The `langchain4j-core` module defines the fundamental interfaces that all implementations must adhere to. This includes:
*   **Model Interfaces**: `ChatModel`, `StreamingChatModel`, `EmbeddingModel`.
*   **Memory Interfaces**: `ChatMemory`.
*   **Data Types**: `ChatMessage`, `AiMessage`, `UserMessage`, `SystemMessage`.
*   **Storage Interfaces**: `EmbeddingStore`.

The core module has minimal dependencies (Jackson for JSON, SLF4J for logging) to ensure it remains lightweight and stable. [langchain4j-core/pom.xml:17-43]()

#### Implementation Layer
The `langchain4j` module builds on core abstractions to provide:
*   **AI Services Framework**: High-level declarative API using dynamic proxies. [docs/docs/intro.md:62]()
*   **Memory Implementations**: `TokenWindowChatMemory`, `MessageWindowChatMemory`. [docs/docs/intro.md:66]()
*   **Document Processing**: `DocumentSplitter`, document loaders, and parsers. [docs/docs/intro.md:71-77]()
*   **RAG Components**: Retrieval and augmentation logic. [pom.xml:21]()

Sources: [langchain4j/pom.xml:12-53](), [docs/docs/intro.md:62-77]()

#### Integration Layer
Over 60 integration modules provide connections to external services. These are categorized into LLM providers, embedding stores, document loaders, and more. [pom.xml:31-139]()

| Category | Example Modules |
|----------|---------|
| **LLM Providers** | `langchain4j-open-ai`, `langchain4j-azure-open-ai`, `langchain4j-bedrock`, `langchain4j-anthropic`, `langchain4j-ollama` |
| **Embedding Stores** | `langchain4j-pinecone`, `langchain4j-weaviate`, `langchain4j-milvus`, `langchain4j-pgvector`, `langchain4j-qdrant` |
| **Document Loaders** | `langchain4j-document-loader-amazon-s3`, `langchain4j-document-loader-github` |

Sources: [pom.xml:32-108]()

## Module Organization

### Maven Multi-Module Structure

```mermaid
graph TB
    AGGREGATOR["langchain4j-aggregator<br/>(pom.xml)"]
    PARENT["langchain4j-parent<br/>(langchain4j-parent/pom.xml)"]
    BOM["langchain4j-bom<br/>(langchain4j-bom/pom.xml)"]
    CORE["langchain4j-core"]
    MAIN["langchain4j"]
    
    subgraph "LLM Providers"
        OPENAI_M["langchain4j-open-ai"]
        AZURE_M["langchain4j-azure-open-ai"]
        BEDROCK_M["langchain4j-bedrock"]
    end
    
    subgraph "Vector Databases"
        PINECONE_M["langchain4j-pinecone"]
        MILVUS_M["langchain4j-milvus"]
        PGVECTOR_M["langchain4j-pgvector"]
        OPENSEARCH_M["langchain4j-opensearch"]
    end
    
    subgraph "Frameworks & Patterns"
        AGENTIC_M["langchain4j-agentic"]
        MCP_M["langchain4j-mcp"]
    end
    
    AGGREGATOR -->|declares| PARENT
    AGGREGATOR -->|declares| BOM
    AGGREGATOR -->|declares| CORE
    AGGREGATOR -->|declares| MAIN
    
    PARENT -->|defines build config| OPENAI_M
    PARENT -->|defines build config| PINECONE_M
    
    BOM -->|manages versions| OPENAI_M
    BOM -->|manages versions| PGVECTOR_M
    BOM -->|manages versions| OPENSEARCH_M
    
    OPENAI_M -->|depends on| CORE
    PINECONE_M -->|depends on| CORE
    MILVUS_M -->|depends on| CORE
    PGVECTOR_M -->|depends on| CORE
    OPENSEARCH_M -->|depends on| CORE
    MAIN -->|depends on| CORE
```

Sources: [pom.xml:1-145](), [langchain4j-parent/pom.xml:1-36](), [langchain4j-bom/pom.xml:1-18](), [langchain4j-pinecone/pom.xml:1-12](), [langchain4j-milvus/pom.xml:1-12](), [langchain4j-pgvector/pom.xml:1-12](), [langchain4j-opensearch/pom.xml:1-12]()

### Parent POM Configuration
The `langchain4j-parent` module provides centralized configuration for the entire project, including:
*   **Dependency Versions**: Centralized versions for Jackson, SLF4J, JUnit, etc. [langchain4j-parent/pom.xml:49-75]()
*   **Java Version**: Targeted at Java 17. [langchain4j-parent/pom.xml:39-40]()
*   **Build Plugins**: Configuration for compilation, testing (Surefire/Failsafe), and code quality (JaCoCo, Detekt). [langchain4j-core/pom.xml:126-139]()

### Bill of Materials (BOM)
The `langchain4j-bom` module provides version coordination. It distinguishes between stable and beta versions to allow experimental modules to evolve while keeping the core stable.
*   `langchain4j.stable.version`: Used for mature modules like `langchain4j-core`. [langchain4j-bom/pom.xml:20-31]()
*   `langchain4j.beta.version`: Used for experimental or newer modules like `langchain4j-mcp` or `langchain4j-agentic`. [langchain4j-bom/pom.xml:21-43]()

Sources: [langchain4j-bom/pom.xml:19-22](), [langchain4j-parent/pom.xml:38]()

## Architectural Patterns

### Provider Abstraction Pattern
LangChain4j uses interface-based abstraction to enable provider independence. Applications depend on interfaces like `ChatModel`, while specific modules like `langchain4j-open-ai` provide the implementation (e.g., `OpenAiChatModel`). [README.md:20-25]()

Sources: [langchain4j-core/pom.xml:1-15](), [pom.xml:44](), [README.md:20-25]()

### Builder Pattern
Every model and integration class exposes configuration through a static nested builder. This pattern is applied uniformly to handle the diverse parameters required by different LLM providers and vector stores. [get-started.md:135-140]()

Sources: [langchain4j-core/pom.xml:1-15](), [docs/docs/get-started.md:126]()

### Module Isolation
Integration modules are isolated with minimal cross-dependencies. Each integration module (e.g., `langchain4j-pinecone`, `langchain4j-weaviate`) typically depends only on `langchain4j-core` and the specific third-party SDK. [langchain4j-pinecone/pom.xml:22-32]()

Sources: [langchain4j-pinecone/pom.xml:22-32](), [langchain4j-weaviate/pom.xml:22-32]()

### Versioning Strategy
The project maintains a dual-versioning strategy within the same codebase:
*   **Stable**: For established APIs (e.g., `1.23.0-SNAPSHOT`). [langchain4j-bom/pom.xml:20]()
*   **Beta**: For rapidly evolving experimental features (e.g., `1.23.0-beta33-SNAPSHOT`). [langchain4j-bom/pom.xml:21]()

Sources: [langchain4j-bom/pom.xml:19-22](), [langchain4j-parent/pom.xml:38]()

## Summary
LangChain4j's core architecture provides a clean separation between high-level AI patterns and low-level provider implementations. By centering the framework on `langchain4j-core` abstractions, it ensures that Java developers can build sophisticated AI applications that remain portable across different LLM ecosystems.

For details on the specific components, please refer to the sub-pages in this section.

---

# Page: Project Structure and Build System

# Project Structure and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code-execution-engines/langchain4j-code-execution-engine-graalvm-polyglot/pom.xml](code-execution-engines/langchain4j-code-execution-engine-graalvm-polyglot/pom.xml)
- [code-execution-engines/langchain4j-code-execution-engine-judge0/pom.xml](code-execution-engines/langchain4j-code-execution-engine-judge0/pom.xml)
- [document-parsers/langchain4j-document-parser-apache-tika/pom.xml](document-parsers/langchain4j-document-parser-apache-tika/pom.xml)
- [langchain4j-anthropic/pom.xml](langchain4j-anthropic/pom.xml)
- [langchain4j-azure-open-ai/pom.xml](langchain4j-azure-open-ai/pom.xml)
- [langchain4j-bedrock/pom.xml](langchain4j-bedrock/pom.xml)
- [langchain4j-bom/pom.xml](langchain4j-bom/pom.xml)
- [langchain4j-cassandra/pom.xml](langchain4j-cassandra/pom.xml)
- [langchain4j-chroma/pom.xml](langchain4j-chroma/pom.xml)
- [langchain4j-cohere/pom.xml](langchain4j-cohere/pom.xml)
- [langchain4j-core/pom.xml](langchain4j-core/pom.xml)
- [langchain4j-easy-rag/pom.xml](langchain4j-easy-rag/pom.xml)
- [langchain4j-elasticsearch/pom.xml](langchain4j-elasticsearch/pom.xml)
- [langchain4j-hugging-face/pom.xml](langchain4j-hugging-face/pom.xml)
- [langchain4j-infinispan/pom.xml](langchain4j-infinispan/pom.xml)
- [langchain4j-local-ai/pom.xml](langchain4j-local-ai/pom.xml)
- [langchain4j-milvus/pom.xml](langchain4j-milvus/pom.xml)
- [langchain4j-mistral-ai/pom.xml](langchain4j-mistral-ai/pom.xml)
- [langchain4j-mongodb-atlas/pom.xml](langchain4j-mongodb-atlas/pom.xml)
- [langchain4j-nomic/pom.xml](langchain4j-nomic/pom.xml)
- [langchain4j-ollama/pom.xml](langchain4j-ollama/pom.xml)
- [langchain4j-open-ai/pom.xml](langchain4j-open-ai/pom.xml)
- [langchain4j-opensearch/pom.xml](langchain4j-opensearch/pom.xml)
- [langchain4j-parent/pom.xml](langchain4j-parent/pom.xml)
- [langchain4j-pgvector/pom.xml](langchain4j-pgvector/pom.xml)
- [langchain4j-pinecone/pom.xml](langchain4j-pinecone/pom.xml)
- [langchain4j-qdrant/pom.xml](langchain4j-qdrant/pom.xml)
- [langchain4j-tablestore/pom.xml](langchain4j-tablestore/pom.xml)
- [langchain4j-vertex-ai-gemini/pom.xml](langchain4j-vertex-ai-gemini/pom.xml)
- [langchain4j-vertex-ai/pom.xml](langchain4j-vertex-ai/pom.xml)
- [langchain4j-vespa/pom.xml](langchain4j-vespa/pom.xml)
- [langchain4j-weaviate/pom.xml](langchain4j-weaviate/pom.xml)
- [langchain4j-workers-ai/pom.xml](langchain4j-workers-ai/pom.xml)
- [langchain4j/pom.xml](langchain4j/pom.xml)
- [pom.xml](pom.xml)
- [web-search-engines/langchain4j-web-search-engine-searchapi/pom.xml](web-search-engines/langchain4j-web-search-engine-searchapi/pom.xml)
- [web-search-engines/langchain4j-web-search-engine-tavily/pom.xml](web-search-engines/langchain4j-web-search-engine-tavily/pom.xml)

</details>



## Overview

LangChain4j uses a Maven multi-module project structure with over 150 modules organized under three foundational POMs: `langchain4j-aggregator` (reactor), `langchain4j-parent` (build configuration), and `langchain4j-bom` (dependency management). The build system enforces Java 17 compatibility, uses a dual versioning strategy (stable vs. beta), and provides centralized plugin management for compilation, testing, code quality, and deployment.

**Build Infrastructure Components:**
- **Aggregator POM**: [pom.xml:1-153]() - Defines the reactor build order and the comprehensive module list.
- **Parent POM**: [langchain4j-parent/pom.xml:1-160]() - Centralizes build configuration, dependency versions, and plugin management.
- **BOM (Bill of Materials)**: [langchain4j-bom/pom.xml:1-175]() - Exports version-managed dependencies for downstream consumption by users.

**Sources:** [pom.xml:1-153](), [langchain4j-parent/pom.xml:1-160](), [langchain4j-bom/pom.xml:1-175]()

---

## Repository Layout

LangChain4j is organized into functional categories, grouping related integrations (e.g., document parsers, vector stores) into sub-directories or specific naming conventions.

### Directory Structure

```mermaid
graph TB
    Root["/ (langchain4j-aggregator)"]
    Parent["langchain4j-parent/"]
    BOM["langchain4j-bom/"]
    Core["langchain4j-core/"]
    Main["langchain4j/"]
    Test["langchain4j-test/"]
    Kotlin["langchain4j-kotlin/"]
    
    HttpClient["langchain4j-http-client/"]
    HttpJDK["http-clients/langchain4j-http-client-jdk/"]
    
    LLMProviders["LLM Provider Modules"]
    OpenAI["langchain4j-open-ai/"]
    Azure["langchain4j-azure-open-ai/"]
    Anthropic["langchain4j-anthropic/"]
    Gemini["langchain4j-google-ai-gemini/"]
    Ollama["langchain4j-ollama/"]
    Mistral["langchain4j-mistral-ai/"]
    
    VectorStores["Vector Store Modules"]
    Pinecone["langchain4j-pinecone/"]
    Weaviate["langchain4j-weaviate/"]
    Milvus["langchain4j-milvus/"]
    PGVector["langchain4j-pgvector/"]
    ES["langchain4j-elasticsearch/"]
    OpenSearch["langchain4j-opensearch/"]
    
    Embeddings["In-Process Embeddings"]
    EmbedBase["embeddings/langchain4j-embeddings/"]
    EmbedMiniLM["embeddings/langchain4j-embeddings-all-minilm-l6-v2-q/"]
    
    DocLoaders["Document Loaders"]
    S3Loader["document-loaders/langchain4j-document-loader-amazon-s3/"]
    GitHubLoader["document-loaders/langchain4j-document-loader-github/"]
    
    DocParsers["Document Parsers"]
    PDFParser["document-parsers/langchain4j-document-parser-apache-pdfbox/"]
    TikaParser["document-parsers/langchain4j-document-parser-apache-tika/"]
    
    CodeEngines["Code Execution Engines"]
    GraalVM["code-execution-engines/langchain4j-code-execution-engine-graalvm-polyglot/"]
    
    WebSearch["Web Search Engines"]
    Tavily["web-search-engines/langchain4j-web-search-engine-tavily/"]
    
    Experimental["Experimental & Agentic"]
    Agentic["langchain4j-agentic/"]
    AgenticPatterns["langchain4j-agentic-patterns/"]
    Skills["langchain4j-skills/"]
    
    Root --> Parent
    Root --> BOM
    Root --> Core
    Root --> Main
    Root --> Test
    Root --> Kotlin
    Root --> HttpClient
    Root --> HttpJDK
    
    Root --> LLMProviders
    LLMProviders --> OpenAI
    LLMProviders --> Azure
    LLMProviders --> Anthropic
    LLMProviders --> Gemini
    LLMProviders --> Ollama
    LLMProviders --> Mistral
    
    Root --> VectorStores
    VectorStores --> Pinecone
    VectorStores --> Weaviate
    VectorStores --> Milvus
    VectorStores --> PGVector
    VectorStores --> ES
    VectorStores --> OpenSearch
    
    Root --> Embeddings
    Embeddings --> EmbedBase
    Embeddings --> EmbedMiniLM
    
    Root --> DocLoaders
    DocLoaders --> S3Loader
    DocLoaders --> GitHubLoader
    
    Root --> DocParsers
    DocParsers --> PDFParser
    DocParsers --> TikaParser
    
    Root --> CodeEngines
    CodeEngines --> GraalVM
    
    Root --> WebSearch
    WebSearch --> Tavily
    
    Root --> Experimental
    Experimental --> Agentic
    Experimental --> AgenticPatterns
    Experimental --> Skills
```

**Sources:** [pom.xml:11-140]()

### Module Categories

The project contains approximately 150 Maven modules declared in the aggregator [pom.xml:11-140]():

| Category | Maven ArtifactId Examples |
|----------|---------------------------|
| **Core Abstractions** | `langchain4j-core`, `langchain4j`, `langchain4j-test` |
| **Model Providers** | `langchain4j-open-ai`, `langchain4j-anthropic`, `langchain4j-google-ai-gemini`, `langchain4j-bedrock`, `langchain4j-ollama`, `langchain4j-mistral-ai` |
| **Vector Stores** | `langchain4j-pgvector`, `langchain4j-milvus`, `langchain4j-pinecone`, `langchain4j-weaviate`, `langchain4j-elasticsearch`, `langchain4j-opensearch` |
| **In-Process Embeddings** | `langchain4j-embeddings-all-minilm-l6-v2-q`, `langchain4j-embeddings-bge-small-en-v15-q` |
| **Document Infrastructure** | `langchain4j-document-loader-github`, `langchain4j-document-parser-apache-tika`, `langchain4j-document-transformer-jsoup` |
| **Frameworks & Utils** | `langchain4j-mcp`, `langchain4j-micrometer-metrics`, `langchain4j-observation`, `langchain4j-http-client` |
| **Experimental/Agentic** | `langchain4j-agentic`, `langchain4j-agentic-patterns`, `langchain4j-skills`, `langchain4j-mcp-docker` |

**Sources:** [pom.xml:11-140]()

---

## Maven Module Organization

### Aggregator POM

The root [pom.xml:1-140]() defines the reactor build. It uses Maven coordinates `dev.langchain4j:langchain4j-aggregator`.

**Key Characteristics:**
- **Reactor Management**: Lists every module in the project to ensure they are built in the correct order [pom.xml:11-140]().
- **Version Properties**: Defines `langchain4j.stable.version` and `langchain4j.beta.version` [langchain4j-bom/pom.xml:20-21]().

**Sources:** [pom.xml:1-140](), [langchain4j-bom/pom.xml:20-21]()

### Parent POM Hierarchy

All implementation modules inherit from [langchain4j-parent/pom.xml:1-160]().

```mermaid
graph TD
    Aggregator["pom.xml (langchain4j-aggregator)"]
    Parent["langchain4j-parent/pom.xml<br/>(Common Config & DM)"]
    BOM["langchain4j-bom/pom.xml<br/>(Version Export)"]
    
    Core["langchain4j-core/pom.xml"]
    Main["langchain4j/pom.xml"]
    Pinecone["langchain4j-pinecone/pom.xml"]
    AzureOpenAI["langchain4j-azure-open-ai/pom.xml"]
    OpenSearch["langchain4j-opensearch/pom.xml"]
    
    Aggregator -.->|"declares"| Parent
    Aggregator -.->|"declares"| BOM
    Aggregator -.->|"declares"| Core
    
    Parent -->|"inherits"| Core
    Parent -->|"inherits"| Main
    Parent -->|"inherits"| Pinecone
    Parent -->|"inherits"| AzureOpenAI
    Parent -->|"inherits"| OpenSearch
```

**Sources:** [langchain4j-core/pom.xml:5-10](), [langchain4j/pom.xml:5-10](), [langchain4j-pinecone/pom.xml:5-10](), [langchain4j-azure-open-ai/pom.xml:5-10](), [langchain4j-opensearch/pom.xml:5-10]()

---

## Build Configuration (Parent POM)

The [langchain4j-parent/pom.xml:1-160]() provides centralized management for the entire project.

### Key Properties

The parent POM defines standard versions for the framework and third-party dependencies in [langchain4j-parent/pom.xml:37-83]():

| Property | Value | Role |
|----------|-------|------|
| `java.version` | `17` | Minimum required JDK [langchain4j-parent/pom.xml:39]() |
| `kotlin.version` | `1.9.25` | Kotlin language version [langchain4j-parent/pom.xml:65]() |
| `jackson.version` | `2.22.1` | Jackson 2 JSON serialization [langchain4j-parent/pom.xml:59]() |
| `jackson3.version` | `3.2.2` | Jackson 3 JSON serialization [langchain4j-parent/pom.xml:60]() |
| `testcontainers.version` | `1.21.4` | Integration testing [langchain4j-parent/pom.xml:76]() |
| `slf4j.version` | `2.0.18` | Logging API [langchain4j-parent/pom.xml:75]() |

**Sources:** [langchain4j-parent/pom.xml:37-83]()

### Dependency Management

The parent POM uses `<dependencyManagement>` to import BOMs and fix versions for shared libraries:
- **Jackson BOM**: [langchain4j-parent/pom.xml:88-94]()
- **Jackson 3 BOM**: [langchain4j-parent/pom.xml:101-107]()
- **SLF4J BOM**: [langchain4j-parent/pom.xml:111-116]()
- **OkHttp BOM**: [langchain4j-parent/pom.xml:131-136]()
- **Kotlin BOM**: [langchain4j-parent/pom.xml:145-150]()

**Sources:** [langchain4j-parent/pom.xml:85-160]()

---

## Bill of Materials (BOM) Versioning Strategy

The [langchain4j-bom/pom.xml:1-175]() acts as the single source of truth for external users. It manages two distinct versioning tracks [langchain4j-bom/pom.xml:20-21]():

1.  **Stable Track (`langchain4j.stable.version`)**: Used for mature modules like `langchain4j-core` [langchain4j-bom/pom.xml:29-31](), `langchain4j` [langchain4j-bom/pom.xml:34-36](), and established providers like `langchain4j-anthropic` [langchain4j-bom/pom.xml:114-116]().
2.  **Beta Track (`langchain4j.beta.version`)**: Used for experimental modules, new integrations, or modules undergoing rapid API changes, such as `langchain4j-core-jackson3` [langchain4j-bom/pom.xml:42-44]() or `langchain4j-kotlin` [langchain4j-bom/pom.xml:89-91]().

**Sources:** [langchain4j-bom/pom.xml:1-175]()

---

## Module Implementation Details

### Core Module (langchain4j-core)

The [langchain4j-core/pom.xml:1-164]() defines the fundamental abstractions. It has minimal dependencies:
- **Jackson**: For data serialization [langchain4j-core/pom.xml:19-33]().
- **SLF4J**: For logging [langchain4j-core/pom.xml:35-37]().
- **JSpecify**: For nullability annotations [langchain4j-core/pom.xml:39-43]().

It also includes a `build-helper-maven-plugin` configuration to share test sources from `langchain4j-test` without creating a circular dependency [langchain4j-core/pom.xml:92-109]().

**Sources:** [langchain4j-core/pom.xml:1-164]()

### Integration Modules (Providers and Stores)

Integration modules typically depend on `langchain4j-core` and the specific provider's SDK.

**Example: PGVector Store**
- Depends on `langchain4j-core` [langchain4j-pgvector/pom.xml:24-28]().
- Includes the `pgvector` Java client [langchain4j-pgvector/pom.xml:30-34]() and the `postgresql` driver [langchain4j-pgvector/pom.xml:36-40]().
- Uses `testcontainers` for integration testing [langchain4j-pgvector/pom.xml:54-69]().

**Example: Azure OpenAI Provider**
- Depends on `langchain4j-core` [langchain4j-azure-open-ai/pom.xml:43-47]().
- Uses the official Azure SDK `azure-ai-openai` [langchain4j-azure-open-ai/pom.xml:50-54]().
- Manages specific transitive dependencies like `netty-codec-http2` to address vulnerabilities [langchain4j-azure-open-ai/pom.xml:55-66]().

**Example: OpenSearch Store**
- Depends on `langchain4j-core` [langchain4j-opensearch/pom.xml:54-58]().
- Includes the `opensearch-java` client [langchain4j-opensearch/pom.xml:65-68]().
- Uses `testcontainers` for integration testing [langchain4j-opensearch/pom.xml:103-125]().

**Sources:** [langchain4j-pgvector/pom.xml:22-96](), [langchain4j-azure-open-ai/pom.xml:41-171](), [langchain4j-opensearch/pom.xml:51-142]()

### Build and Quality Plugins

The project uses several plugins to maintain code quality:
- **maven-jar-plugin**: Configured in multiple modules to produce `test-jar` artifacts, allowing reuse of integration test base classes like `EmbeddingStoreIT` [langchain4j-core/pom.xml:76-86](), [langchain4j/pom.xml:163-176]().
- **detekt-maven-plugin**: Used in Kotlin-supporting modules for static analysis [langchain4j-core/pom.xml:126-136]().
- **jacoco-maven-plugin**: Enforces code coverage rules [langchain4j-core/pom.xml:137-164]().
- **license-maven-plugin**: Ensures license compliance for third-party dependencies [langchain4j-pinecone/pom.xml:60-68](), [langchain4j-weaviate/pom.xml:68-77]().

**Sources:** [langchain4j-core/pom.xml:76-164](), [langchain4j/pom.xml:163-176](), [langchain4j-pinecone/pom.xml:60-68](), [langchain4j-weaviate/pom.xml:68-77]()

---

# Page: Core Abstractions and Interfaces

# Core Abstractions and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tutorials/chat-and-language-models.md](docs/docs/tutorials/chat-and-language-models.md)
- [docs/docs/tutorials/response-streaming.md](docs/docs/tutorials/response-streaming.md)
- [langchain4j-core-jackson3/src/main/java/dev/langchain4j/jackson3/Jackson3ChatMessageJsonCodec.java](langchain4j-core-jackson3/src/main/java/dev/langchain4j/jackson3/Jackson3ChatMessageJsonCodec.java)
- [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/CompensateFor.java](langchain4j-core/src/main/java/dev/langchain4j/agent/tool/CompensateFor.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/document/Document.java](langchain4j-core/src/main/java/dev/langchain4j/data/document/Document.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/document/DocumentParser.java](langchain4j-core/src/main/java/dev/langchain4j/data/document/DocumentParser.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/document/DocumentSource.java](langchain4j-core/src/main/java/dev/langchain4j/data/document/DocumentSource.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/document/Metadata.java](langchain4j-core/src/main/java/dev/langchain4j/data/document/Metadata.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/embedding/Embedding.java](langchain4j-core/src/main/java/dev/langchain4j/data/embedding/Embedding.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/AiMessage.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/AiMessage.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/Content.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/Content.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/ContentType.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/ContentType.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/JacksonChatMessageJsonCodec.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/JacksonChatMessageJsonCodec.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/ToolExecutionResultMessage.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/ToolExecutionResultMessage.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/UserMessage.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/UserMessage.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/segment/TextSegment.java](langchain4j-core/src/main/java/dev/langchain4j/data/segment/TextSegment.java)
- [langchain4j-core/src/main/java/dev/langchain4j/guardrail/InputGuardrailRequest.java](langchain4j-core/src/main/java/dev/langchain4j/guardrail/InputGuardrailRequest.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/ValidationUtils.java](langchain4j-core/src/main/java/dev/langchain4j/internal/ValidationUtils.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/embedding/EmbeddingModel.java](langchain4j-core/src/main/java/dev/langchain4j/model/embedding/EmbeddingModel.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/embedding/listener/EmbeddingModelErrorContext.java](langchain4j-core/src/main/java/dev/langchain4j/model/embedding/listener/EmbeddingModelErrorContext.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/embedding/listener/EmbeddingModelRequestContext.java](langchain4j-core/src/main/java/dev/langchain4j/model/embedding/listener/EmbeddingModelRequestContext.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/embedding/listener/EmbeddingModelResponseContext.java](langchain4j-core/src/main/java/dev/langchain4j/model/embedding/listener/EmbeddingModelResponseContext.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/input/structured/DefaultStructuredPromptFactory.java](langchain4j-core/src/main/java/dev/langchain4j/model/input/structured/DefaultStructuredPromptFactory.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/input/structured/StructuredPrompt.java](langchain4j-core/src/main/java/dev/langchain4j/model/input/structured/StructuredPrompt.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/AugmentationRequest.java](langchain4j-core/src/main/java/dev/langchain4j/rag/AugmentationRequest.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/RetrievalAugmentor.java](langchain4j-core/src/main/java/dev/langchain4j/rag/RetrievalAugmentor.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/content/injector/ContentInjector.java](langchain4j-core/src/main/java/dev/langchain4j/rag/content/injector/ContentInjector.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/content/retriever/ContentRetriever.java](langchain4j-core/src/main/java/dev/langchain4j/rag/content/retriever/ContentRetriever.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/content/retriever/listener/ContentRetrieverResponseContext.java](langchain4j-core/src/main/java/dev/langchain4j/rag/content/retriever/listener/ContentRetrieverResponseContext.java)
- [langchain4j-core/src/main/java/dev/langchain4j/spi/prompt/PromptTemplateFactory.java](langchain4j-core/src/main/java/dev/langchain4j/spi/prompt/PromptTemplateFactory.java)
- [langchain4j-core/src/main/java/dev/langchain4j/spi/prompt/structured/StructuredPromptFactory.java](langchain4j-core/src/main/java/dev/langchain4j/spi/prompt/structured/StructuredPromptFactory.java)
- [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/CosineSimilarity.java](langchain4j-core/src/main/java/dev/langchain4j/store/embedding/CosineSimilarity.java)
- [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingSearchResult.java](langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingSearchResult.java)
- [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/RelevanceScore.java](langchain4j-core/src/main/java/dev/langchain4j/store/embedding/RelevanceScore.java)
- [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/filter/FilterParser.java](langchain4j-core/src/main/java/dev/langchain4j/store/embedding/filter/FilterParser.java)
- [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/filter/MetadataFilterBuilder.java](langchain4j-core/src/main/java/dev/langchain4j/store/embedding/filter/MetadataFilterBuilder.java)
- [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/filter/comparison/TypeChecker.java](langchain4j-core/src/main/java/dev/langchain4j/store/embedding/filter/comparison/TypeChecker.java)
- [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/filter/comparison/UUIDComparator.java](langchain4j-core/src/main/java/dev/langchain4j/store/embedding/filter/comparison/UUIDComparator.java)
- [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/listener/EmbeddingStoreRequestContext.java](langchain4j-core/src/main/java/dev/langchain4j/store/embedding/listener/EmbeddingStoreRequestContext.java)
- [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/listener/EmbeddingStoreResponseContext.java](langchain4j-core/src/main/java/dev/langchain4j/store/embedding/listener/EmbeddingStoreResponseContext.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/document/MetadataTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/document/MetadataTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/embedding/EmbeddingTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/embedding/EmbeddingTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/message/AiMessageTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/message/AiMessageTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/message/ChatMessageSerializerTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/message/ChatMessageSerializerTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/message/ToolExecutionResultMessageTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/message/ToolExecutionResultMessageTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/message/UserMessageTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/message/UserMessageTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/internal/JacksonStateJsonCodecTest.java](langchain4j-core/src/test/java/dev/langchain4j/internal/JacksonStateJsonCodecTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/internal/ValidationUtilsTest.java](langchain4j-core/src/test/java/dev/langchain4j/internal/ValidationUtilsTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/embedding/EmbeddingModelTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/embedding/EmbeddingModelTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/input/structured/DefaultStructuredPromptFactoryTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/input/structured/DefaultStructuredPromptFactoryTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/rag/query/MetadataTest.java](langchain4j-core/src/test/java/dev/langchain4j/rag/query/MetadataTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/rag/query/QueryTest.java](langchain4j-core/src/test/java/dev/langchain4j/rag/query/QueryTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/spi/prompt/PromptTemplateFactoryTest.java](langchain4j-core/src/test/java/dev/langchain4j/spi/prompt/PromptTemplateFactoryTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/CosineSimilarityTest.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/CosineSimilarityTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreListenerTest.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreListenerTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/RelevanceScoreTest.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/RelevanceScoreTest.java)
- [langchain4j/src/main/java/dev/langchain4j/chain/ConversationalRetrievalChain.java](langchain4j/src/main/java/dev/langchain4j/chain/ConversationalRetrievalChain.java)
- [langchain4j/src/main/java/dev/langchain4j/classification/ClassificationResult.java](langchain4j/src/main/java/dev/langchain4j/classification/ClassificationResult.java)
- [langchain4j/src/main/java/dev/langchain4j/classification/EmbeddingModelTextClassifier.java](langchain4j/src/main/java/dev/langchain4j/classification/EmbeddingModelTextClassifier.java)
- [langchain4j/src/main/java/dev/langchain4j/classification/ScoredLabel.java](langchain4j/src/main/java/dev/langchain4j/classification/ScoredLabel.java)
- [langchain4j/src/main/java/dev/langchain4j/classification/TextClassifier.java](langchain4j/src/main/java/dev/langchain4j/classification/TextClassifier.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/source/FileSystemSource.java](langchain4j/src/main/java/dev/langchain4j/data/document/source/FileSystemSource.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/source/UrlSource.java](langchain4j/src/main/java/dev/langchain4j/data/document/source/UrlSource.java)
- [langchain4j/src/test/java/dev/langchain4j/chain/ConversationalChainTest.java](langchain4j/src/test/java/dev/langchain4j/chain/ConversationalChainTest.java)
- [langchain4j/src/test/java/dev/langchain4j/chain/ConversationalRetrievalChainTest.java](langchain4j/src/test/java/dev/langchain4j/chain/ConversationalRetrievalChainTest.java)
- [langchain4j/src/test/java/dev/langchain4j/classification/ClassificationResultTest.java](langchain4j/src/test/java/dev/langchain4j/classification/ClassificationResultTest.java)
- [langchain4j/src/test/java/dev/langchain4j/classification/ScoredLabelTest.java](langchain4j/src/test/java/dev/langchain4j/classification/ScoredLabelTest.java)
- [langchain4j/src/test/java/dev/langchain4j/classification/TextClassifierTest.java](langchain4j/src/test/java/dev/langchain4j/classification/TextClassifierTest.java)

</details>



## Purpose and Scope

This page documents the fundamental interfaces and data types defined in the `langchain4j-core` module. These abstractions form the backbone of the framework, enabling provider-agnostic LLM interactions. By programming against these interfaces, developers can switch between different LLM providers (OpenAI, Anthropic, Google, etc.) or vector databases with minimal code changes.

This guide covers the low-level API. For higher-level declarative interactions, see the [AI Services Framework](2.3).

---

## Core Chat Interfaces

LangChain4j categorizes LLM interactions into two primary patterns: synchronous (blocking) and streaming (asynchronous).

### ChatModel
The `ChatModel` interface is the primary entry point for synchronous interaction with LLMs. It accepts a list of `ChatMessage` objects and returns a `ChatResponse` [docs/docs/tutorials/chat-and-language-models.md:19-21]().

**Key Methods:**
- `ChatResponse chat(ChatRequest request)`: The most flexible method, allowing full configuration of parameters, response formats, and tools [docs/docs/tutorials/chat-and-language-models.md:67-73]().
- `String chat(String userMessage)`: A convenience method that wraps a string in a `UserMessage` and returns only the text response [docs/docs/tutorials/chat-and-language-models.md:40-45]().
- `ChatResponse chat(List<ChatMessage> messages)`: Accepts a conversation history to support multi-turn interactions [docs/docs/tutorials/chat-and-language-models.md:54-59]().

**Sources:** [docs/docs/tutorials/chat-and-language-models.md:16-93]()

### StreamingChatModel
The `StreamingChatModel` interface enables token-by-token delivery, improving user experience by reducing perceived latency [docs/docs/tutorials/response-streaming.md:12-15]().

**Execution Flow:**
It uses the `StreamingChatResponseHandler` to handle events during the lifecycle of a request, including partial responses and tool calls [docs/docs/tutorials/response-streaming.md:20-40]().

Title: Streaming Event Flow
```mermaid
graph TD
    subgraph "Streaming_Event_Flow"
        START["StreamingChatModel.chat(request, handler)"]
        PARTIAL["onPartialResponse(String)"]
        THINK["onPartialThinking(PartialThinking)"]
        TOOL_P["onPartialToolCall(PartialToolCall)"]
        COMPLETE["onCompleteResponse(ChatResponse)"]
        ERROR["onError(Throwable)"]
    end

    START --> PARTIAL
    START --> THINK
    START --> TOOL_P
    PARTIAL --> COMPLETE
    THINK --> COMPLETE
    TOOL_P --> COMPLETE
    START --> ERROR
```

**Sources:** [docs/docs/tutorials/response-streaming.md:17-56](), [docs/docs/tutorials/response-streaming.md:129-149]()

---

## Message Hierarchy and Data Types

LangChain4j uses a type-safe hierarchy for messages to represent different roles. All messages implement the `ChatMessage` interface [docs/docs/tutorials/chat-and-language-models.md:61-63]().

### ChatMessage Types
| Message Type | Role | Content Capabilities |
| :--- | :--- | :--- |
| `SystemMessage` | Developer Instructions | Persona and behavioral constraints [docs/docs/tutorials/chat-and-language-models.md:115-121](). |
| `UserMessage` | End User Input | Text, Images, Audio, Video, or PDF [langchain4j-core/src/main/java/dev/langchain4j/data/message/UserMessage.java:23-29](). |
| `AiMessage` | Model Output | Text, Thinking (reasoning), and Tool Requests [langchain4j-core/src/main/java/dev/langchain4j/data/message/AiMessage.java:18-30](). |
| `ToolExecutionResultMessage` | Tool Output | The result of a tool execution sent back to the LLM [docs/docs/tutorials/chat-and-language-models.md:114-114](). |
| `CustomMessage` | Provider Specific | Arbitrary attributes (e.g., used by Ollama) [docs/docs/tutorials/chat-and-language-models.md:122-124](). |

### Multimodal Content
`UserMessage` objects can contain a list of `Content` objects to support multimodal models [langchain4j-core/src/main/java/dev/langchain4j/data/message/UserMessage.java:42-42]():
- `TextContent`: Standard text strings [langchain4j-core/src/main/java/dev/langchain4j/data/message/UserMessage.java:61-63]().
- `ImageContent`: Image data (Base64 or URL).
- `AudioContent` / `VideoContent`: Media files for processing.
- `PdfFileContent`: Direct document processing [langchain4j-core/src/main/java/dev/langchain4j/data/message/UserMessage.java:28-29]().

**Sources:** [langchain4j-core/src/main/java/dev/langchain4j/data/message/UserMessage.java:39-121](), [langchain4j-core/src/main/java/dev/langchain4j/data/message/AiMessage.java:31-203](), [docs/docs/tutorials/chat-and-language-models.md:95-124]()

---

## Tool and Function Calling Abstractions

LangChain4j abstracts "Function Calling" into specifications and execution requests.

### ToolSpecification
This object defines the tool's metadata using JSON Schema, including the name, description, and parameter schema [docs/docs/tutorials/chat-and-language-models.md:86-88]().

### ToolExecutionRequest
When an LLM decides to use a tool, it returns an `AiMessage` containing one or more `ToolExecutionRequest` objects [langchain4j-core/src/main/java/dev/langchain4j/data/message/AiMessage.java:140-142]().
- **Name**: The name of the tool to call.
- **Arguments**: A JSON string containing the parameters generated by the LLM.

**Sources:** [langchain4j-core/src/main/java/dev/langchain4j/data/message/AiMessage.java:145-152](), [docs/docs/tutorials/chat-and-language-models.md:111-113]()

---

## RAG and Embedding Abstractions

Retrieval-Augmented Generation (RAG) converts text to vectors and retrieves relevant context.

### EmbeddingModel
The `EmbeddingModel` interface converts text into an `Embedding` (vector) [langchain4j-core/src/main/java/dev/langchain4j/model/embedding/EmbeddingModel.java:13-13](). An `Embedding` object encapsulates a `float[]` vector representing the semantic information of text [langchain4j-core/src/main/java/dev/langchain4j/data/embedding/Embedding.java:10-13](). It provides methods to access the vector as a `float[]`, `List<Float>`, or `double[]`, and to normalize the vector [langchain4j-core/src/main/java/dev/langchain4j/data/embedding/Embedding.java:32-76]().

### ContentRetriever
An interface used to find relevant `Content` based on a `Query` [langchain4j-core/src/main/java/dev/langchain4j/rag/content/retriever/ContentRetriever.java:11-11]().

### Document and Metadata
A `Document` represents unstructured text (e.g., from a PDF or Web page) with associated `Metadata` [langchain4j-core/src/main/java/dev/langchain4j/data/document/Document.java:6-10](). `Metadata` stores key-value pairs where values are restricted to types like `String`, `Integer`, `Long`, `Float`, `Double`, and `UUID` [langchain4j-core/src/main/java/dev/langchain4j/data/document/Metadata.java:28-30](). The `Metadata` class ensures that keys are not blank and values are not null, and only supports specific primitive types and `UUID` [langchain4j-core/src/main/java/dev/langchain4j/data/document/Metadata.java:78-92](). It provides type-safe getters for `String`, `UUID`, `Integer`, `Long`, `Float`, and `Double` [langchain4j-core/src/main/java/dev/langchain4j/data/document/Metadata.java:101-172]().

Title: RAG Data Flow Abstractions
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        USER_INPUT["User Input String"]
    end

    subgraph "Code_Entity_Space"
        QUERY["dev.langchain4j.rag.query.Query"]
        CR["dev.langchain4j.rag.content.retriever.ContentRetriever"]
        RA["dev.langchain4j.rag.RetrievalAugmentor"]
        EM["dev.langchain4j.model.embedding.EmbeddingModel"]
        DOC["dev.langchain4j.data.document.Document"]
        META["dev.langchain4j.data.document.Metadata"]
        EMBEDDING["dev.langchain4j.data.embedding.Embedding"]
    end

    USER_INPUT --> RA
    RA --> QUERY
    QUERY --> CR
    CR --> EM
    EM --> EMBEDDING
    DOC --> META
    EMBEDDING --> AUG_MSG["Augmented dev.langchain4j.data.message.UserMessage"]
```

**Sources:** [langchain4j-core/src/main/java/dev/langchain4j/model/embedding/EmbeddingModel.java:13-40](), [langchain4j-core/src/main/java/dev/langchain4j/rag/content/retriever/ContentRetriever.java:11-20](), [langchain4j-core/src/main/java/dev/langchain4j/data/document/Document.java:1-97](), [langchain4j-core/src/main/java/dev/langchain4j/data/document/Metadata.java:19-54](), [langchain4j-core/src/main/java/dev/langchain4j/data/embedding/Embedding.java:10-13](), [langchain4j-core/src/main/java/dev/langchain4j/data/embedding/Embedding.java:32-76](), [langchain4j-core/src/main/java/dev/langchain4j/data/document/Metadata.java:78-92](), [langchain4j-core/src/main/java/dev/langchain4j/data/document/Metadata.java:101-172]()

---

## Prompt Templating

The `PromptTemplate` class enables reusable prompt definitions with variable placeholders [langchain4j-core/src/main/java/dev/langchain4j/model/input/PromptTemplate.java:17-19]().

- **Placeholders**: Variables are defined using `{{variable_name}}` [langchain4j-core/src/main/java/dev/langchain4j/model/input/PromptTemplate.java:18-19]().
- **Special Variables**: `{{current_date}}`, `{{current_time}}`, and `{{current_date_time}}` are automatically injected using the provided `Clock` [langchain4j-core/src/main/java/dev/langchain4j/model/input/PromptTemplate.java:20-22](), [langchain4j-core/src/main/java/dev/langchain4j/model/input/PromptTemplate.java:137-143]().
- **Rendering**: The `apply(Map<String, Object> variables)` method replaces placeholders with actual values via a `PromptTemplateFactory` [langchain4j-core/src/main/java/dev/langchain4j/model/input/PromptTemplate.java:126-129]().

**Sources:** [langchain4j-core/src/main/java/dev/langchain4j/model/input/PromptTemplate.java:1-188](), [langchain4j-core/src/main/java/dev/langchain4j/model/input/DefaultPromptTemplateFactory.java:23-84]()

---

## Internal Utilities and Validation

LangChain4j uses internal patterns to ensure robust data handling and clear error reporting.

### Validation
The framework utilizes `ValidationUtils` for internal state checking (e.g., `ensureNotNull`, `ensureNotEmpty`, `ensureNotBlank`) [langchain4j-core/src/main/java/dev/langchain4j/internal/ValidationUtils.java:16-172](). These methods throw `IllegalArgumentException` with descriptive messages when constraints are violated [langchain4j-core/src/main/java/dev/langchain4j/internal/ValidationUtils.java:39-40](). For example, `ensureEq` checks for equality, `ensureConsistentSizes` verifies list sizes, and `ensureGreaterThanZero` validates positive numeric values [langchain4j-core/src/main/java/dev/langchain4j/internal/ValidationUtils.java:28-66](), [langchain4j-core/src/main/java/dev/langchain4j/internal/ValidationUtils.java:200-208]().

### Core Utilities
The `Utils` class provides common collection and string manipulation helpers, such as `getOrDefault` (for values, lists, and maps) and `isNullOrBlank` [langchain4j-core/src/main/java/dev/langchain4j/internal/Utils.java:81-128](). It also includes `firstNotNull` for selecting the first available value in a sequence [langchain4j-core/src/main/java/dev/langchain4j/internal/Utils.java:64-72]().

**Sources:** [langchain4j-core/src/main/java/dev/langchain4j/internal/ValidationUtils.java:1-184](), [langchain4j-core/src/main/java/dev/langchain4j/internal/Utils.java:47-191](), [langchain4j-core/src/main/java/dev/langchain4j/internal/ValidationUtils.java:28-66](), [langchain4j-core/src/main/java/dev/langchain4j/internal/ValidationUtils.java:200-208]()

---

# Page: AI Services Framework

# AI Services Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/externalDependencies.xml](.idea/externalDependencies.xml)
- [docs/docs/tutorials/tools.md](docs/docs/tutorials/tools.md)
- [integration-tests/integration-tests-guardrails/src/test/java/dev/langchain4j/service/guardrail/OutputGuardrailRepromptingTests.java](integration-tests/integration-tests-guardrails/src/test/java/dev/langchain4j/service/guardrail/OutputGuardrailRepromptingTests.java)
- [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/P.java](langchain4j-core/src/main/java/dev/langchain4j/agent/tool/P.java)
- [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecifications.java](langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecifications.java)
- [langchain4j-core/src/test/java/dev/langchain4j/agent/tool/ToolSpecificationsTest.java](langchain4j-core/src/test/java/dev/langchain4j/agent/tool/ToolSpecificationsTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/mock/ChatModelMock.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/mock/ChatModelMock.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/mock/StreamingChatModelMock.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/mock/StreamingChatModelMock.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/mock/StreamingChatModelMockTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/mock/StreamingChatModelMockTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/filter/comparison/AbstractComparisonTest.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/filter/comparison/AbstractComparisonTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/filter/comparison/IsEqualToTest.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/filter/comparison/IsEqualToTest.java)
- [langchain4j-tablestore/src/main/java/dev/langchain4j/store/embedding/tablestore/IsTextMatch.java](langchain4j-tablestore/src/main/java/dev/langchain4j/store/embedding/tablestore/IsTextMatch.java)
- [langchain4j-tablestore/src/main/java/dev/langchain4j/store/embedding/tablestore/IsTextMatchPhrase.java](langchain4j-tablestore/src/main/java/dev/langchain4j/store/embedding/tablestore/IsTextMatchPhrase.java)
- [langchain4j-tablestore/src/main/java/dev/langchain4j/store/embedding/tablestore/TablestoreEmbeddingStore.java](langchain4j-tablestore/src/main/java/dev/langchain4j/store/embedding/tablestore/TablestoreEmbeddingStore.java)
- [langchain4j-tablestore/src/main/java/dev/langchain4j/store/embedding/tablestore/TablestoreMetadataFilterMapper.java](langchain4j-tablestore/src/main/java/dev/langchain4j/store/embedding/tablestore/TablestoreMetadataFilterMapper.java)
- [langchain4j-tablestore/src/main/java/dev/langchain4j/store/embedding/tablestore/TablestoreUtils.java](langchain4j-tablestore/src/main/java/dev/langchain4j/store/embedding/tablestore/TablestoreUtils.java)
- [langchain4j-tablestore/src/main/java/dev/langchain4j/store/memory/chat/tablestore/TablestoreChatMemoryStore.java](langchain4j-tablestore/src/main/java/dev/langchain4j/store/memory/chat/tablestore/TablestoreChatMemoryStore.java)
- [langchain4j-tablestore/src/test/java/dev/langchain4j/store/embedding/tablestore/TablestoreEmbeddingStoreExampleIT.java](langchain4j-tablestore/src/test/java/dev/langchain4j/store/embedding/tablestore/TablestoreEmbeddingStoreExampleIT.java)
- [langchain4j-tablestore/src/test/java/dev/langchain4j/store/embedding/tablestore/TablestoreEmbeddingStoreIT.java](langchain4j-tablestore/src/test/java/dev/langchain4j/store/embedding/tablestore/TablestoreEmbeddingStoreIT.java)
- [langchain4j-tablestore/src/test/java/dev/langchain4j/store/embedding/tablestore/TablestoreEmbeddingStoreTest.java](langchain4j-tablestore/src/test/java/dev/langchain4j/store/embedding/tablestore/TablestoreEmbeddingStoreTest.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceContext.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceContext.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceParamsUtil.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceParamsUtil.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingResponseHandler.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingResponseHandler.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceTokenStream.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceTokenStream.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceTokenStreamParameters.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceTokenStreamParameters.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceValidation.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceValidation.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServices.java](langchain4j/src/main/java/dev/langchain4j/service/AiServices.java)
- [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java](langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java)
- [langchain4j/src/main/java/dev/langchain4j/service/SystemMessage.java](langchain4j/src/main/java/dev/langchain4j/service/SystemMessage.java)
- [langchain4j/src/main/java/dev/langchain4j/service/TokenStream.java](langchain4j/src/main/java/dev/langchain4j/service/TokenStream.java)
- [langchain4j/src/main/java/dev/langchain4j/service/ToolErrorHandlingNotice.java](langchain4j/src/main/java/dev/langchain4j/service/ToolErrorHandlingNotice.java)
- [langchain4j/src/main/java/dev/langchain4j/service/UserMessage.java](langchain4j/src/main/java/dev/langchain4j/service/UserMessage.java)
- [langchain4j/src/main/java/dev/langchain4j/service/V.java](langchain4j/src/main/java/dev/langchain4j/service/V.java)
- [langchain4j/src/main/java/dev/langchain4j/service/output/ParsingUtils.java](langchain4j/src/main/java/dev/langchain4j/service/output/ParsingUtils.java)
- [langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java](langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java)
- [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java](langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServiceTokenStreamTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServiceTokenStreamTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServiceValidationTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServiceValidationTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesBuilderTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesBuilderTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesIT.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesInterfaceLevelSystemMessageTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesInterfaceLevelSystemMessageTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesSystemAndUserMessageConfigsTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesSystemAndUserMessageConfigsTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesUserMessageConfigTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesUserMessageConfigTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsIT.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsWithRequiredIT.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsWithRequiredIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesIT.java](langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesWithToolsIT.java](langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesWithToolsIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/TestTokenStreamHandler.java](langchain4j/src/test/java/dev/langchain4j/service/TestTokenStreamHandler.java)
- [langchain4j/src/test/java/dev/langchain4j/service/ToolErrorHandlingNoticeTest.java](langchain4j/src/test/java/dev/langchain4j/service/ToolErrorHandlingNoticeTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/output/DoubleOutputParserTest.java](langchain4j/src/test/java/dev/langchain4j/service/output/DoubleOutputParserTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/output/EnumListOutputParserTest.java](langchain4j/src/test/java/dev/langchain4j/service/output/EnumListOutputParserTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/output/EnumSetOutputParserTest.java](langchain4j/src/test/java/dev/langchain4j/service/output/EnumSetOutputParserTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/output/FloatOutputParserTest.java](langchain4j/src/test/java/dev/langchain4j/service/output/FloatOutputParserTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/output/IntegerOutputParserTest.java](langchain4j/src/test/java/dev/langchain4j/service/output/IntegerOutputParserTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/output/ParsingUtilsTest.java](langchain4j/src/test/java/dev/langchain4j/service/output/ParsingUtilsTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/output/PojoListOutputParserTest.java](langchain4j/src/test/java/dev/langchain4j/service/output/PojoListOutputParserTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/output/PojoSetOutputParserTest.java](langchain4j/src/test/java/dev/langchain4j/service/output/PojoSetOutputParserTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/output/StringListOutputParserTest.java](langchain4j/src/test/java/dev/langchain4j/service/output/StringListOutputParserTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/output/StringSetOutputParserTest.java](langchain4j/src/test/java/dev/langchain4j/service/output/StringSetOutputParserTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/tool/DefaultToolExecutorTest.java](langchain4j/src/test/java/dev/langchain4j/service/tool/DefaultToolExecutorTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/tool/ToolExecutorTest.java](langchain4j/src/test/java/dev/langchain4j/service/tool/ToolExecutorTest.java)

</details>



## Purpose and Scope

The AI Services Framework is a high-level declarative API in LangChain4j that allows developers to interact with Large Language Models (LLMs) through Java interfaces. Instead of manually constructing prompts and handling LLM responses, developers define an interface with annotated methods, and the framework automatically generates an implementation that handles message construction, tool execution loops, memory management, and response parsing.

This document covers the architecture, message templating system, invocation flow, and integration mechanisms of AI Services.

**Sources:** [langchain4j/src/main/java/dev/langchain4j/service/AiServices.java:68-94](), [langchain4j/src/main/java/dev/langchain4j/service/AiServices.java:96-121]()

---

## Core Concepts

### Interface-Based Declarative API

AI Services uses a declarative, interface-based approach. Methods in the interface are annotated with instructions, and the framework generates a dynamic proxy implementation at runtime.

```java
interface Assistant {
    @UserMessage("What is the capital of {{country}}?")
    String askAboutCapital(@V("country") String country);
}

// Usage
Assistant assistant = AiServices.create(Assistant.class, chatModel);
String answer = assistant.askAboutCapital("Germany"); // "Berlin"
```

### Dynamic Proxy Generation

The framework creates dynamic proxies using Java's `Proxy` class. When a method is invoked on the AI Service interface, the proxy intercepts the call and delegates to `DefaultAiServices`, which orchestrates the entire LLM interaction flow.

**Sources:** [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:110-121](), [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:138-169]()

---

## Architecture Overview

### Component Structure

```mermaid
graph TB
    subgraph "User Code Space"
        IFACE["User Interface<br/>(annotated methods)"]
    end
    
    subgraph "AI Services Framework Space"
        BUILDER["AiServices.builder()"]
        CONTEXT["AiServiceContext<br/>(configuration)"]
        DEFAULT["DefaultAiServices<br/>(proxy creator)"]
        PROXY["Dynamic Proxy<br/>(InvocationHandler)"]
    end
    
    subgraph "Logic Processing Space"
        MSGTPL["Message Templating<br/>(@UserMessage/@SystemMessage)"]
        VARRES["InternalReflectionVariableResolver"]
        MEMSERV["ChatMemoryService"]
        TOOLSERV["ToolService"]
        GUARDSRV["GuardrailService"]
    end
    
    subgraph "Execution Space"
        CHATEXEC["ChatExecutor"]
        CHATMODEL["ChatModel"]
        STREAMMODEL["StreamingChatModel"]
    end
    
    subgraph "Output Processing Space"
        PARSER["ServiceOutputParser"]
        RESULT["Result<T> or raw type"]
    end
    
    IFACE --> BUILDER
    BUILDER --> CONTEXT
    BUILDER --> DEFAULT
    DEFAULT --> PROXY
    
    PROXY --> MSGTPL
    MSGTPL --> VARRES
    PROXY --> MEMSERV
    PROXY --> TOOLSERV
    PROXY --> GUARDSRV
    
    PROXY --> CHATEXEC
    CHATEXEC --> CHATMODEL
    CHATEXEC --> STREAMMODEL
    
    CHATMODEL --> PARSER
    STREAMMODEL --> PARSER
    PARSER --> RESULT
    RESULT --> IFACE
    
    TOOLSERV -.-> CHATMODEL
```

**AI Services Component Architecture**

The architecture consists of several layers:

1.  **Builder Layer**: `AiServices.builder()` configures the service with models, tools, and memory. [langchain4j/src/main/java/dev/langchain4j/service/AiServices.java:160-218]()
2.  **Context Layer**: `AiServiceContext` holds all configuration and service dependencies. [langchain4j/src/main/java/dev/langchain4j/service/AiServiceContext.java:25-58]()
3.  **Proxy Layer**: `DefaultAiServices` creates a dynamic proxy that intercepts method calls. [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:110-169]()
4.  **Processing Layer**: Message templates are resolved, variables substituted, and guardrails applied.
5.  **Execution Layer**: `ChatExecutor` invokes the model (sync or streaming).
6.  **Output Layer**: `ServiceOutputParser` parses responses into the desired return type. [langchain4j/src/main/java/dev/langchain4j/service/output/ServiceOutputParser.java:1-50]()

**Sources:** [langchain4j/src/main/java/dev/langchain4j/service/AiServices.java:160-218](), [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:83-169](), [langchain4j/src/main/java/dev/langchain4j/service/AiServiceContext.java:25-93]()

---

## Message Templating System

### Annotations for Message Definition

AI Services supports two primary annotations for defining prompts:

*   **`@SystemMessage`**: Defines system-level instructions that set the AI's behavior. [langchain4j/src/main/java/dev/langchain4j/service/SystemMessage.java:1-59]()
*   **`@UserMessage`**: Defines the user's message/query to the AI. [langchain4j/src/main/java/dev/langchain4j/service/UserMessage.java:1-57]()

Both annotations support variable interpolation using `{{variableName}}` syntax and loading templates from resources using the `fromResource` attribute. [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:757-786]()

### Variable Resolution Mechanism

Variables in templates are resolved using the `@V` annotation on method parameters. The framework extracts parameter values and substitutes them into templates at runtime.

```mermaid
graph LR
    subgraph "Method Invocation Space"
        METHOD["method(arg0, arg1, arg2)"]
        PARAMS["Parameter[] parameters"]
    end
    
    subgraph "Variable Resolution Space"
        RESOLVER["InternalReflectionVariableResolver"]
        NAMERES["ParameterNameResolver"]
        VARMAP["Map<String, Object> variables"]
    end
    
    subgraph "Template Processing Space"
        TEMPLATE["Template String<br/>'Hello {{name}}'"]
        PROMPTTPL["PromptTemplate.from()"]
        PROMPT["Prompt.apply(variables)"]
    end
    
    subgraph "Message Entity Space"
        USERMSG["UserMessage"]
        SYSMSG["SystemMessage"]
    end
    
    METHOD --> PARAMS
    PARAMS --> RESOLVER
    RESOLVER --> NAMERES
    RESOLVER --> VARMAP
    
    TEMPLATE --> PROMPTTPL
    VARMAP --> PROMPTTPL
    PROMPTTPL --> PROMPT
    
    PROMPT --> USERMSG
    PROMPT --> SYSMSG
```

**Variable Resolution Flow**

The variable resolution process extracts method parameters, determines variable names (from `@V` or parameter names), and applies them to a `PromptTemplate`. [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:536-585]()

**Sources:** [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:536-585](), [langchain4j/src/main/java/dev/langchain4j/service/V.java:1-46]()

---

## Method Invocation Flow

### Complete Invocation Lifecycle

The invocation flow consists of several phases orchestrated by `DefaultAiServices`:

1.  **Message Preparation**: System and user messages are prepared from templates and variables. [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:177-189]()
2.  **RAG Augmentation**: If configured, `RetrievalAugmentor` retrieves relevant content and augments the user message. [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:200-212]()
3.  **Input Guardrails**: Input guardrails validate and potentially modify the user message. [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:223-224]()
4.  **Memory Management**: Messages are added to `ChatMemory` and the full history is retrieved. [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:244-256]()
5.  **Tool Context Creation**: `ToolService` creates a context with available tools for this invocation. [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:260-261]()
6.  **Model Invocation**: `ChatExecutor` sends the request to the `ChatModel`. [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:299-312]()
7.  **Tool Execution Loop**: If the model requests tool execution, `ToolService.executeInferenceAndToolsLoop()` handles the iterative tool calling. [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:324-333]()
8.  **Output Parsing**: `ServiceOutputParser` parses the response into the method's return type. [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:368-381]()

**Sources:** [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:170-384]()

---

## Tool Execution Integration

### Tool Execution Loop

When the LLM responds with tool execution requests, the framework automatically executes them and sends the results back to the model. This continues until the model provides a final text response.

```mermaid
graph TB
    START["ChatModel returns response"]
    CHECK{"AiMessage.hasToolExecutionRequests()"}
    EXECUTE["ToolService.executeTools()"]
    ADD_RESULTS["Add AiMessage and<br/>ToolExecutionResultMessage<br/>to memory"]
    CALL_MODEL["Call ChatModel again<br/>with tool results"]
    FINAL["Return final response"]
    
    START --> CHECK
    CHECK -->|Yes| EXECUTE
    CHECK -->|No| FINAL
    EXECUTE --> ADD_RESULTS
    ADD_RESULTS --> CALL_MODEL
    CALL_MODEL --> CHECK
```

**Tool Execution Loop Flow**

The tool execution loop is managed by `ToolService`:

1.  **Check for Tool Requests**: If `AiMessage.hasToolExecutionRequests()` is true, continue. [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java:339-341]()
2.  **Execute Tools**: Tools are executed either sequentially or concurrently. [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java:345-346]()
3.  **Add to Memory**: Both the `AiMessage` with tool requests and `ToolExecutionResultMessage`s are added to chat memory. [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java:332-370]()
4.  **Repeat**: Loop continues until model returns a response without tool requests or hits `maxToolCallingRoundTrips`. [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java:99](), [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java:404-415]()

**Sources:** [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java:308-416](), [langchain4j/src/main/java/dev/langchain4j/service/AiServices.java:569-618]()

---

## Memory Management

### ChatMemory Integration

AI Services integrates with the `ChatMemory` system to maintain conversation history. Memory can be isolated per user using `@MemoryId`.

1.  **Shared Memory**: All invocations share the same `ChatMemory` instance. [langchain4j/src/main/java/dev/langchain4j/service/AiServices.java:382-387]()
2.  **Per-User Memory**: Configured via `ChatMemoryProvider` and a parameter annotated with `@MemoryId`. [langchain4j/src/main/java/dev/langchain4j/service/AiServices.java:389-414]()

During method invocation, `DefaultAiServices` extracts the memory ID, retrieves the memory via `ChatMemoryService`, and manages the message history. [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:173-256]()

**Sources:** [langchain4j/src/main/java/dev/langchain4j/service/AiServices.java:367-414](), [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:173-256](), [langchain4j/src/main/java/dev/langchain4j/service/AiServiceContext.java:73-83]()

---

## Streaming Responses

### TokenStream API

Methods returning `TokenStream` allow subscribing to partial responses, thinking/reasoning tokens, and tool execution events. [langchain4j/src/main/java/dev/langchain4j/service/TokenStream.java:26-192]()

**Implementation Classes:**

1.  **`AiServiceTokenStream`**: Implements the `TokenStream` interface and initiates streaming via `start()`. [langchain4j/src/main/java/dev/langchain4j/service/AiServiceTokenStream.java:38-98](), [langchain4j/src/main/java/dev/langchain4j/service/AiServiceTokenStream.java:237-297]()
2.  **`AiServiceStreamingResponseHandler`**: Implements `StreamingChatResponseHandler` to receive callbacks from the model and manage tool execution loops in a streaming context. [langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingResponseHandler.java:65-130]()

**Sources:** [langchain4j/src/main/java/dev/langchain4j/service/AiServiceTokenStream.java:38-297](), [langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingResponseHandler.java:65-451]()

---

## Output Parsing

### ServiceOutputParser

The `ServiceOutputParser` handles response parsing based on the method's return type. [langchain4j/src/main/java/dev/langchain4j/service/output/ServiceOutputParser.java:1-50]()

1.  **Schema-based Parsing**: If the model supports JSON schemas (capability `RESPONSE_FORMAT_JSON_SCHEMA`), the framework generates a `JsonSchema` and uses it in the `ChatRequest`. [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:7](), [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:230-236]()
2.  **Instruction-based Parsing**: For other models, format instructions are appended to the user message. [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:237-239]()

Supported types include primitives, Enums, Collections, and custom POJOs. [langchain4j/src/main/java/dev/langchain4j/service/AiServices.java:115-125]()

**Sources:** [langchain4j/src/main/java/dev/langchain4j/service/output/ServiceOutputParser.java](), [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:226-383]()

---

# Page: Agentic Systems

# Agentic Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tutorials/agents.md](docs/docs/tutorials/agents.md)
- [langchain4j-agentic-a2a/pom.xml](langchain4j-agentic-a2a/pom.xml)
- [langchain4j-agentic-a2a/revapi.json](langchain4j-agentic-a2a/revapi.json)
- [langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/A2AClientAgentInvoker.java](langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/A2AClientAgentInvoker.java)
- [langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/A2AClientInstance.java](langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/A2AClientInstance.java)
- [langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/A2ATaskInterruptedException.java](langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/A2ATaskInterruptedException.java)
- [langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/A2ATenantId.java](langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/A2ATenantId.java)
- [langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/DefaultA2AClientBuilder.java](langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/DefaultA2AClientBuilder.java)
- [langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/DefaultA2AService.java](langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/DefaultA2AService.java)
- [langchain4j-agentic-a2a/src/test/java/dev/langchain4j/agentic/a2a/A2AAgentIT.java](langchain4j-agentic-a2a/src/test/java/dev/langchain4j/agentic/a2a/A2AAgentIT.java)
- [langchain4j-agentic-a2a/src/test/java/dev/langchain4j/agentic/a2a/A2AAnnotationTenantTest.java](langchain4j-agentic-a2a/src/test/java/dev/langchain4j/agentic/a2a/A2AAnnotationTenantTest.java)
- [langchain4j-agentic-a2a/src/test/java/dev/langchain4j/agentic/a2a/A2ATenantIdTest.java](langchain4j-agentic-a2a/src/test/java/dev/langchain4j/agentic/a2a/A2ATenantIdTest.java)
- [langchain4j-agentic-a2a/src/test/java/dev/langchain4j/agentic/a2a/Agents.java](langchain4j-agentic-a2a/src/test/java/dev/langchain4j/agentic/a2a/Agents.java)
- [langchain4j-agentic-a2a/src/test/java/dev/langchain4j/agentic/a2a/DefaultA2AClientBuilderInvokeTest.java](langchain4j-agentic-a2a/src/test/java/dev/langchain4j/agentic/a2a/DefaultA2AClientBuilderInvokeTest.java)
- [langchain4j-agentic-a2a/src/test/java/dev/langchain4j/agentic/a2a/DefaultA2AClientBuilderTest.java](langchain4j-agentic-a2a/src/test/java/dev/langchain4j/agentic/a2a/DefaultA2AClientBuilderTest.java)
- [langchain4j-agentic-mcp/src/main/java/dev/langchain4j/agentic/mcp/DefaultMcpClientBuilder.java](langchain4j-agentic-mcp/src/main/java/dev/langchain4j/agentic/mcp/DefaultMcpClientBuilder.java)
- [langchain4j-agentic-mcp/src/main/java/dev/langchain4j/agentic/mcp/McpClientAgentInvoker.java](langchain4j-agentic-mcp/src/main/java/dev/langchain4j/agentic/mcp/McpClientAgentInvoker.java)
- [langchain4j-agentic-mcp/src/main/java/dev/langchain4j/agentic/mcp/McpClientInstance.java](langchain4j-agentic-mcp/src/main/java/dev/langchain4j/agentic/mcp/McpClientInstance.java)
- [langchain4j-agentic-mcp/src/main/java/dev/langchain4j/agentic/mcp/McpSchemaToType.java](langchain4j-agentic-mcp/src/main/java/dev/langchain4j/agentic/mcp/McpSchemaToType.java)
- [langchain4j-agentic-mcp/src/test/java/dev/langchain4j/agentic/mcp/McpAgentTest.java](langchain4j-agentic-mcp/src/test/java/dev/langchain4j/agentic/mcp/McpAgentTest.java)
- [langchain4j-agentic/pom.xml](langchain4j-agentic/pom.xml)
- [langchain4j-agentic/revapi.json](langchain4j-agentic/revapi.json)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/AgenticServices.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/AgenticServices.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentInvocationHandler.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentInvocationHandler.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/A2AClientAgent.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/A2AClientAgent.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/DeclarativeUtil.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/DeclarativeUtil.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/SupplierParameterResolver.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/SupplierParameterResolver.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/A2AClientBuilder.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/A2AClientBuilder.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/A2AService.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/A2AService.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AbstractAgentInvoker.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AbstractAgentInvoker.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AbstractServiceBuilder.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AbstractServiceBuilder.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentExecutor.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentExecutor.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentInvoker.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentInvoker.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentUtil.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentUtil.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgenticScopeFunctionInvoker.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgenticScopeFunctionInvoker.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/InternalAgent.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/InternalAgent.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/NonAiAgentInstance.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/NonAiAgentInstance.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/PlannerBasedInvocationHandler.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/PlannerBasedInvocationHandler.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/observability/A2AStreamingClientListener.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/observability/A2AStreamingClientListener.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/observability/A2AStreamingClientListenerResult.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/observability/A2AStreamingClientListenerResult.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/observability/ComposedAgentListener.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/observability/ComposedAgentListener.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/observability/HtmlReportGenerator.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/observability/HtmlReportGenerator.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/planner/AgentArgument.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/planner/AgentArgument.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/planner/AgentInstance.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/planner/AgentInstance.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/planner/AgenticService.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/planner/AgenticService.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/planner/PlannerBasedServiceImpl.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/planner/PlannerBasedServiceImpl.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/AgenticScope.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/AgenticScope.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/DefaultAgenticScope.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/DefaultAgenticScope.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/ResultWithAgenticScope.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/ResultWithAgenticScope.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/PlannerAgent.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/PlannerAgent.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorAgentService.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorAgentService.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorAgentServiceImpl.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorAgentServiceImpl.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorPlanner.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorPlanner.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/HumanInTheLoop.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/HumanInTheLoop.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/LoopAgentService.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/LoopAgentService.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/ConditionalAgentServiceImpl.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/ConditionalAgentServiceImpl.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/LoopAgentServiceImpl.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/LoopAgentServiceImpl.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/ParallelAgentServiceImpl.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/ParallelAgentServiceImpl.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/ParallelMapperPlanner.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/ParallelMapperPlanner.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/ParallelMapperServiceImpl.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/ParallelMapperServiceImpl.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/SequentialAgentServiceImpl.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/SequentialAgentServiceImpl.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/AgentArgumentConversionTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/AgentArgumentConversionTest.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/Agents.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/Agents.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/DeclarativeAgentIT.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/DeclarativeAgentIT.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/InvoiceFixtureTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/InvoiceFixtureTest.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/Models.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/Models.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/ParallelMapperEmptyInputTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/ParallelMapperEmptyInputTest.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/SupervisorAgentIT.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/SupervisorAgentIT.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/SupervisorAndWorkflowAgentsIT.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/SupervisorAndWorkflowAgentsIT.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/SupplierParameterResolverTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/SupplierParameterResolverTest.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/WorkflowAgentsIT.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/WorkflowAgentsIT.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/internal/AgentUtilTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/internal/AgentUtilTest.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/observability/SampleReportGenerator.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/observability/SampleReportGenerator.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/scope/CompletePendingResponseTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/scope/CompletePendingResponseTest.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/scope/ExecutionContextTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/scope/ExecutionContextTest.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/supervisor/SupervisorAgentPlanningReplyTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/supervisor/SupervisorAgentPlanningReplyTest.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/supervisor/SupervisorArgumentDescriptionTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/supervisor/SupervisorArgumentDescriptionTest.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/supervisor/SupervisorGenericArgumentCardTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/supervisor/SupervisorGenericArgumentCardTest.java)

</details>



This page documents the agentic systems architecture in LangChain4j, which enables coordination of multiple AI agents through workflow patterns and dynamic orchestration. The `langchain4j-agentic` module provides abstractions for building both pre-defined workflows (sequential, loop, parallel, conditional) and dynamic agent systems (supervisor-based routing).

## Core Architecture

The agentic systems architecture is built on several key components that work together to enable multi-agent coordination.

### System Components Diagram

```mermaid
graph TB
    AgenticServices["AgenticServices<br/>(Factory Class)"]
    AgentBuilder["AgentBuilder&lt;T&gt;<br/>(Single Agent)"]
    WorkflowBuilders["Workflow Builders<br/>SequenceBuilder<br/>LoopBuilder<br/>ParallelBuilder<br/>ConditionalBuilder"]
    SupervisorBuilder["SupervisorBuilder<br/>(Dynamic Routing)"]
    
    Agent["Agent Instance<br/>(Proxy)"]
    AgentInvoker["AgentInvoker<br/>(Execution)"]
    
    AgenticScope["AgenticScope<br/>(Shared State)"]
    DefaultAgenticScope["DefaultAgenticScope<br/>(Implementation)"]
    
    Planner["Planner Interface<br/>nextAction()"]
    SequentialPlanner["SequentialPlanner"]
    LoopPlanner["LoopPlanner"]
    ParallelPlanner["ParallelPlanner"]
    ConditionalPlanner["ConditionalPlanner"]
    SupervisorPlanner["SupervisorPlanner<br/>(LLM-based)"]
    
    AgentExecutor["AgentExecutor<br/>(Execute & Update)"]
    AgentListener["AgentListener<br/>(Observability)"]
    AgentMonitor["AgentMonitor<br/>(Tracking)"]
    
    AiService["AI Service<br/>(Underlying)"]
    
    AgenticServices --> AgentBuilder
    AgenticServices --> WorkflowBuilders
    AgenticServices --> SupervisorBuilder
    
    AgentBuilder --> Agent
    WorkflowBuilders --> Agent
    SupervisorBuilder --> Agent
    
    Agent --> AgentInvoker
    AgentInvoker --> AgentExecutor
    
    AgentExecutor --> AgenticScope
    AgentExecutor --> AgentListener
    AgentExecutor --> Planner
    
    DefaultAgenticScope -.implements.- AgenticScope
    
    Planner -.implemented by.- SequentialPlanner
    Planner -.implemented by.- LoopPlanner
    Planner -.implemented by.- ParallelPlanner
    Planner -.implemented by.- ConditionalPlanner
    Planner -.implemented by.- SupervisorPlanner
    
    AgentListener -.instance of.- AgentMonitor
    
    AgentInvoker --> AiService
    SupervisorPlanner --> AiService
```

**Sources:** 
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/AgenticServices.java:75-165]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:67-130]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/DefaultAgenticScope.java:41-82]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentExecutor.java:1-10]()

## Agent Concept

An agent in LangChain4j performs a specific task using an LLM. It is essentially an AI Service with added capabilities to participate in a shared `AgenticScope`. Each agent has:

- **Name**: Unique identifier within the agentic system.
- **Description**: Purpose and capabilities (crucial for supervisor agents to make routing decisions).
- **Input Arguments**: Parameters typically read from `AgenticScope` using `@V` or inferred from parameter names.
- **Output Key**: Variable name where results are stored in `AgenticScope` to be shared with other agents.
- **Underlying AI Service**: ChatModel-backed implementation managed by `AgentBuilder`.

### Agent Definition and Building

Agents are defined using interfaces with methods annotated with `@Agent`:

```java
public interface CreativeWriter {
    @UserMessage("""
        You are a creative writer.
        Generate a draft of a story no more than
        3 sentences long around the given topic.
        Return only the story and nothing else.
        The topic is {{topic}}.
        """)
    @Agent("Generates a story based on the given topic")
    String generateStory(@V("topic") String topic);
}
```

Built using `AgenticServices.agentBuilder()`:

```java
CreativeWriter creativeWriter = AgenticServices
    .agentBuilder(CreativeWriter.class)
    .chatModel(myChatModel)
    .outputKey("story")
    .build();
```

**Key Components:**

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `@Agent` annotation | Marks method as agent, provides description | [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/Agent.java:9-30]() |
| `name` | Unique identifier | From annotation or method name [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:157-157]() |
| `description` | Agent purpose (for supervisor routing) | In `@Agent` annotation or builder [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:159-163]() |
| `outputKey` | AgenticScope variable for result | In annotation or via `.outputKey()` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:165-165]() |
| `@V` annotation | Maps method parameters to AgenticScope keys | On method parameters [docs/docs/tutorials/agents.md:111-112]() |

**Sources:**
- [docs/docs/tutorials/agents.md:21-62]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:134-155]()
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/Agents.java:1-50]()

## AgenticScope: Shared State Management

The `AgenticScope` is a collection of data shared among agents. It stores shared variables, execution history (invocations), and context messages.

### AgenticScope Data Model

```mermaid
graph TB
    subgraph AgenticScope["AgenticScope (Interface)"]
        State["State Map<br/>key-value pairs"]
        Invocations["Invocations List<br/>execution history"]
        Context["Context<br/>conversation history"]
    end
    
    subgraph DefaultAgenticScope["DefaultAgenticScope"]
        StateImpl["state: ConcurrentHashMap"]
        InvocationsImpl["agentInvocations: List&lt;AgentInvocation&gt;"]
        ContextImpl["context: List&lt;AgentMessage&gt;"]
    end
    
    AgentA["Agent A<br/>reads: topic<br/>writes: story"]
    AgentB["Agent B<br/>reads: story, style<br/>writes: story"]
    
    DefaultAgenticScope -.implements.- AgenticScope
    
    AgentA -->|"writeState('story', ...)"| StateImpl
    AgentB -->|"readState('story')"| StateImpl
    AgentB -->|"writeState('story', ...)"| StateImpl
```

**Core Operations:**

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `writeState(key, value)` | Store output for other agents | [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/DefaultAgenticScope.java:133-145]() |
| `readState(key)` | Retrieve value by key | [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/DefaultAgenticScope.java:184-186]() |
| `hasState(key)` | Check if key exists | [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/DefaultAgenticScope.java:170-176]() |
| `state()` | Get all shared variables | [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/DefaultAgenticScope.java:214-216]() |

**Sources:**
- [docs/docs/tutorials/agents.md:64-69]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/DefaultAgenticScope.java:41-154]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentUtil.java:46-51]()

## Workflow Patterns

LangChain4j provides abstractions to programmatically orchestrate multiple agents.

### Sequential Workflow

Executes agents in a specific order, passing outputs as inputs via the `AgenticScope`.

#### Sequential Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant SequentialAgent
    participant AgenticScope
    participant Agent1["Agent 1<br/>(CreativeWriter)"]
    participant Agent2["Agent 2<br/>(AudienceEditor)"]
    
    User->>SequentialAgent: invoke({"topic": "dragons"})
    SequentialAgent->>AgenticScope: Create scope with input
    
    SequentialAgent->>Agent1: generateStory()
    Agent1->>AgenticScope: readState("topic")
    Agent1->>Agent1: Generate story
    Agent1->>AgenticScope: writeState("story", result)
    
    SequentialAgent->>Agent2: editStory()
    Agent2->>AgenticScope: readState("story")
    Agent2->>Agent2: Edit for audience
    Agent2->>AgenticScope: writeState("story", final)
    
    SequentialAgent-->>User: Return final story
```

**Code Implementation:**

```java
UntypedAgent novelCreator = AgenticServices
    .sequenceBuilder()
    .subAgents(creativeWriter, audienceEditor, styleEditor)
    .outputKey("story")
    .build();
```

**Sources:**
- [docs/docs/tutorials/agents.md:74-181]()
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/WorkflowAgentsIT.java:111-153]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/SequentialPlanner.java:1-20]()

### Loop Workflow

Repeatedly executes agents until an exit condition is met or maximum iterations are reached.

**Configuration Options:**

| Option | Purpose | Source |
|--------|---------|--------|
| `maxIterations` | Maximum loop iterations | [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/LoopPlanner.java:1-50]() |
| `exitCondition` | Predicate to stop the loop | [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/LoopPlanner.java:1-50]() |

**Sources:**
- [docs/docs/tutorials/agents.md:183-273]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/LoopPlanner.java:1-60]()

### Parallel Workflow

Executes multiple agents concurrently using an `Executor` and combines their outputs via a custom output function.

**Sources:**
- [docs/docs/tutorials/agents.md:275-344]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/ParallelAgentServiceImpl.java:1-20]()

### Conditional Workflow

Routes execution to different agents based on a condition evaluated against the `AgenticScope`.

**Sources:**
- [docs/docs/tutorials/agents.md:346-404]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/impl/ConditionalAgentServiceImpl.java:1-20]()

### Supervisor Workflow

Uses an LLM-based `SupervisorPlanner` to dynamically decide which agent to invoke next based on the task description and current state.

#### Supervisor Architecture

```mermaid
graph TB
    User["User Request"]
    SupervisorAgent["SupervisorAgent"]
    SupervisorPlanner["SupervisorPlanner<br/>(Orchestrator)"]
    PlannerAgent["PlannerAgent<br/>(LLM Interface)"]
    
    AgenticScope["AgenticScope"]
    
    subgraph AvailableAgents ["Available Agents"]
        Agent1["MedicalExpert"]
        Agent2["LegalExpert"]
        Agent3["TechnicalExpert"]
    end
    
    User --> SupervisorAgent
    SupervisorAgent --> SupervisorPlanner
    SupervisorPlanner --> PlannerAgent
    PlannerAgent -->|decides| SupervisorPlanner
    SupervisorPlanner --> Agent1
    Agent1 --> AgenticScope
    SupervisorPlanner -->|check state| AgenticScope
```

**Key Classes:**

| Class | Role | Location |
|-------|------|----------|
| `SupervisorAgent` | Interface for supervisor-based systems | [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorAgent.java:1-10]() |
| `SupervisorPlanner` | Core logic for LLM-based planning and agent selection | [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorPlanner.java:31-150]() |
| `SupervisorResponseStrategy` | Determines how the final result is assembled (e.g., LAST, SCORED) | [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorResponseStrategy.java:1-10]() |

**Sources:**
- [docs/docs/tutorials/agents.md:406-513]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorPlanner.java:31-160]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorAgentServiceImpl.java:22-58]()

## Declarative API

Workflow agents can be defined declaratively using annotations on interfaces. This allows defining complex topologies without manual builder chaining.

**Example:**
```java
public interface StoryCreator {
    @SequenceAgent(
            outputKey = "story",
            subAgents = {CreativeWriter.class, AudienceEditor.class, StyleEditor.class})
    String write(@V("topic") String topic, @V("style") String style, @V("audience") String audience);
}
```

**Sources:**
- [docs/docs/tutorials/agents.md:515-612]()
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/DeclarativeAgentIT.java:112-118]()

## Agent Lifecycle and Execution

### Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant AgentProxy["Agent Proxy"]
    participant AgentInvoker
    participant AgentExecutor
    participant AiService["AI Service"]
    
    User->>AgentProxy: invoke()
    AgentProxy->>AgentInvoker: invoke()
    AgentInvoker->>AgentExecutor: execute()
    AgentExecutor->>AiService: chatModel.generate()
    AiService-->>AgentExecutor: Response
    AgentExecutor->>AgenticScope: writeState()
```

**Key Execution Classes:**

| Class | Responsibility | File |
|-------|----------------|------|
| `AgentInvoker` | Handles the invocation logic of an agent method | [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentInvoker.java:1-50]() |
| `AgentExecutor` | Executes the agent logic and updates the scope | [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentExecutor.java:1-50]() |
| `AgentInvocationHandler` | Proxy handler for agent interfaces, managing `AgenticScope` injection | [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentInvocationHandler.java:51-137]() |
| `PlannerBasedInvocationHandler` | Handles invocation for agents that use a `Planner` (e.g., workflows, supervisors) | [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/PlannerBasedInvocationHandler.java:61-151]() |

**Sources:**
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentInvoker.java:1-50]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentExecutor.java:1-50]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentInvocationHandler.java:51-150]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/PlannerBasedInvocationHandler.java:61-151]()

## Advanced Patterns

### Agent-to-Agent (A2A) and MCP

Agents can collaborate across different systems using standardized protocols.

- **A2A Integration**: Uses `DefaultA2AClientBuilder` to connect to remote agents via HTTP/REST [langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/DefaultA2AClientBuilder.java:53-107](). The `A2AClientAgent` annotation can be used for declarative A2A agent creation [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/A2AClientAgent.java:1-10]().
- **MCP Integration**: Managed via `McpService` to expose Model Context Protocol tools as agents [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/McpService.java:1-20](). The `McpClientAgent` annotation provides declarative MCP agent creation [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/McpClientAgent.java:1-10]().

**Sources:**
- [langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/DefaultA2AClientBuilder.java:1-125]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentUtil.java:143-157]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/A2AClientAgent.java:1-10]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/McpClientAgent.java:1-10]()

### Error Handling and Observability

- **Error Recovery**: `ErrorRecoveryResult` allows agents to `retry()`, `skip()`, or `throwException()` upon failure based on `ErrorContext` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/ErrorRecoveryResult.java:1-20](). The `@ErrorHandler` annotation can be used to define error handling methods declaratively [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/ErrorHandler.java:1-10]().
- **AgentMonitor**: Provides detailed tracking of agent requests, responses, and tool executions [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/observability/AgentMonitor.java:1-30](). `AgentListener` allows custom logic to be executed at various points in an agent's lifecycle [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/observability/AgentListener.java:1-10]().

**Sources:**
- [docs/docs/tutorials/agents.md:614-782]()
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/WorkflowAgentsIT.java:218-275]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/DefaultAgenticScope.java:55-58]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/ErrorHandler.java:1-10]()
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/observability/AgentListener.java:1-10]()

### Other Advanced Patterns

While not explicitly implemented as distinct patterns in `langchain4j-agentic`, the flexible nature of the framework allows for the construction of more complex agentic architectures:

-   **Goal-Oriented Action Planning (GOAP)**: Can be modeled by defining agents as actions and using a supervisor agent with a sophisticated planner to achieve a goal state.
-   **Peer-to-Peer (P2P) / Agent-to-Agent (A2A)**: Directly supported through the A2A module for communication between agents in different processes or systems.
-   **Belief-Desire-Intention (BDI)**: Can be simulated by maintaining agent beliefs and desires within the `AgenticScope` and using a planner to select intentions (actions).
-   **Blackboard Architecture**: The `AgenticScope` itself can act as a blackboard, where agents (knowledge sources) read and write information to a shared space.
-   **Debate/Voting**: Can be implemented by having multiple agents generate responses or solutions, then using a final agent or a specific workflow to aggregate and decide based on these contributions.

---

# Page: Key Features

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

# Page: Tools and Function Calling

# Tools and Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docs/docs/tutorials/tools.md](docs/docs/tutorials/tools.md)
- [integration-tests/integration-tests-guardrails/src/test/java/dev/langchain4j/service/guardrail/OutputGuardrailRepromptingTests.java](integration-tests/integration-tests-guardrails/src/test/java/dev/langchain4j/service/guardrail/OutputGuardrailRepromptingTests.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelErrorsTest.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelErrorsTest.java)
- [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiExceptionMapper.java](langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiExceptionMapper.java)
- [langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/AzureOpenAiResponsibleAiIT.java](langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/AzureOpenAiResponsibleAiIT.java)
- [langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/common/AzureOpenAiAiServiceWithToolsIT.java](langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/common/AzureOpenAiAiServiceWithToolsIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/TestedModels.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/TestedModels.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockAiServiceWithToolsIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockAiServiceWithToolsIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockAiServicesIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockAiServicesIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockChatModelNovaWithVisionIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockChatModelNovaWithVisionIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockChatModelWithVisionIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockChatModelWithVisionIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockChatModelWithoutVisionIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockChatModelWithoutVisionIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockStreamingChatModelIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockStreamingChatModelIT.java)
- [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/P.java](langchain4j-core/src/main/java/dev/langchain4j/agent/tool/P.java)
- [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecifications.java](langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecifications.java)
- [langchain4j-core/src/main/java/dev/langchain4j/exception/ContentFilteredException.java](langchain4j-core/src/main/java/dev/langchain4j/exception/ContentFilteredException.java)
- [langchain4j-core/src/test/java/dev/langchain4j/agent/tool/ToolSpecificationsTest.java](langchain4j-core/src/test/java/dev/langchain4j/agent/tool/ToolSpecificationsTest.java)
- [langchain4j-jlama/src/test/java/dev/langchain4j/model/jlama/JlamaAiServiceWithToolsIT.java](langchain4j-jlama/src/test/java/dev/langchain4j/model/jlama/JlamaAiServiceWithToolsIT.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/common/AbstractOllamaToolsLanguageModelInfrastructure.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/common/AbstractOllamaToolsLanguageModelInfrastructure.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/common/OllamaAiServiceWithToolsIT.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/common/OllamaAiServiceWithToolsIT.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiChatModelErrorsTest.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiChatModelErrorsTest.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiStreamingChatModelErrorsTest.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiStreamingChatModelErrorsTest.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceContext.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceContext.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingResponseHandler.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingResponseHandler.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceTokenStream.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceTokenStream.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceTokenStreamParameters.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceTokenStreamParameters.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServices.java](langchain4j/src/main/java/dev/langchain4j/service/AiServices.java)
- [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java](langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java)
- [langchain4j/src/main/java/dev/langchain4j/service/SystemMessage.java](langchain4j/src/main/java/dev/langchain4j/service/SystemMessage.java)
- [langchain4j/src/main/java/dev/langchain4j/service/TokenStream.java](langchain4j/src/main/java/dev/langchain4j/service/TokenStream.java)
- [langchain4j/src/main/java/dev/langchain4j/service/UserMessage.java](langchain4j/src/main/java/dev/langchain4j/service/UserMessage.java)
- [langchain4j/src/main/java/dev/langchain4j/service/V.java](langchain4j/src/main/java/dev/langchain4j/service/V.java)
- [langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java](langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java)
- [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java](langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java)
- [langchain4j/src/main/java/dev/langchain4j/service/tool/search/simple/SimpleToolSearchStrategy.java](langchain4j/src/main/java/dev/langchain4j/service/tool/search/simple/SimpleToolSearchStrategy.java)
- [langchain4j/src/main/java/dev/langchain4j/service/tool/search/vector/VectorToolSearchStrategy.java](langchain4j/src/main/java/dev/langchain4j/service/tool/search/vector/VectorToolSearchStrategy.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServiceTokenStreamTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServiceTokenStreamTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesBuilderTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesBuilderTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesIT.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesInterfaceLevelSystemMessageTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesInterfaceLevelSystemMessageTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesSystemAndUserMessageConfigsTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesSystemAndUserMessageConfigsTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesUserMessageConfigTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesUserMessageConfigTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolSearchToolIT.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolSearchToolIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsIT.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsWithRequiredIT.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsWithRequiredIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesIT.java](langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesWithToolsIT.java](langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesWithToolsIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/TestTokenStreamHandler.java](langchain4j/src/test/java/dev/langchain4j/service/TestTokenStreamHandler.java)
- [langchain4j/src/test/java/dev/langchain4j/service/common/AbstractAiServiceWithToolsIT.java](langchain4j/src/test/java/dev/langchain4j/service/common/AbstractAiServiceWithToolsIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/tool/DefaultToolExecutorTest.java](langchain4j/src/test/java/dev/langchain4j/service/tool/DefaultToolExecutorTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/tool/ToolExecutorTest.java](langchain4j/src/test/java/dev/langchain4j/service/tool/ToolExecutorTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/tool/search/simple/SimpleToolSearchStrategyLocaleTest.java](langchain4j/src/test/java/dev/langchain4j/service/tool/search/simple/SimpleToolSearchStrategyLocaleTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/tool/search/simple/SimpleToolSearchStrategyTest.java](langchain4j/src/test/java/dev/langchain4j/service/tool/search/simple/SimpleToolSearchStrategyTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/tool/search/vector/VectorToolSearchStrategyTest.java](langchain4j/src/test/java/dev/langchain4j/service/tool/search/vector/VectorToolSearchStrategyTest.java)

</details>



## Purpose and Scope

This document explains the tool/function calling system in LangChain4j, which allows Language Models to invoke Java methods to perform actions or retrieve information. Tools enable LLMs to extend their capabilities beyond text generation by interacting with external systems, databases, APIs, and services.

For information about the high-level AI Services framework that orchestrates tool execution, see [AI Services Framework](2.3). For details about the Model Context Protocol (MCP) for integrating external tool servers, see [Model Context Protocol Integration](3.2).

## What are Tools?

Tools (also called "function calling" or "tool calling") allow an LLM to request the execution of specific functions with structured arguments. The LLM analyzes the user's request, determines which tools to call, generates the appropriate arguments, and the application executes these functions and returns the results back to the LLM [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/Tool.java:13-23]().

#### Diagram: End-to-End Tool Invocation Flow
```mermaid
graph TB
    User["User: 'How much is 37 plus 87?'"]
    BuildReq["ChatRequest with messages<br/>+ parameters.toolSpecifications"]
    LLM["ChatModel.chat()"]
    AiMsg["AiMessage with<br/>toolExecutionRequests"]
    CheckTools{"hasToolExecutionRequests()?"}
    
    ExecLoop["For each ToolExecutionRequest"]
    Lookup["toolExecutors.get(request.name())"]
    ParseArgs["Parse JSON arguments<br/>from request.arguments()"]
    InvokeMethod["DefaultToolExecutor.executeWithContext()<br/>→ Method.invoke()"]
    CreateResult["ToolExecutionResultMessage<br/>id=request.id()<br/>text=result.toString()"]
    
    AddMemory["Add to ChatMemory:<br/>1. AiMessage<br/>2. ToolExecutionResultMessages"]
    NextReq["Build new ChatRequest<br/>with tool results"]
    FinalResp["AiMessage without tools"]
    Return["Return to user"]
    
    User --> BuildReq
    BuildReq --> LLM
    LLM --> AiMsg
    AiMsg --> CheckTools
    CheckTools -->|"Yes"| ExecLoop
    ExecLoop --> Lookup
    Lookup --> ParseArgs
    ParseArgs --> InvokeMethod
    InvokeMethod --> CreateResult
    CreateResult --> AddMemory
    AddMemory --> NextReq
    NextReq --> LLM
    CheckTools -->|"No"| FinalResp
    FinalResp --> Return
```
**Sources:** [langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java:106-137](), [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/Tool.java:13-23]()

## Defining Tools

### Using @Tool Annotation

The simplest way to define tools is by annotating Java methods with `@Tool` [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/Tool.java:24-26]().

```java
class TransactionService {
    @Tool("returns amount of a given transaction")
    double getTransactionAmount(@P("ID of a transaction") String id) {
        // implementation
    }
}
```

Key elements:
- `@Tool` annotation with description (required) [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/Tool.java:36-41]().
- `@P` annotation on parameters to provide descriptions [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/P.java:18]().
- Return type: `void` returns "Success", `String` is sent as-is, others are serialized to JSON [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/Tool.java:20-22]().
- `returnBehavior`: Controls whether the result goes back to the LLM or returns immediately to the user [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/Tool.java:49-50]().

**Sources:** [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/Tool.java:1-83](), [langchain4j/src/test/java/dev/langchain4j/service/common/AbstractAiServiceWithToolsIT.java:101-114]()

### Tool Specification and Tool Executor

Internally, each `@Tool` method is converted into two components:

#### Diagram: Java Method to Code Entities
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Desc["'returns amount...'"]
        NL_Param["'ID of a transaction'"]
    end

    subgraph "Code Entity Space"
        ToolMethod["java.lang.reflect.Method"]
        ToolSpec["dev.langchain4j.agent.tool.ToolSpecification"]
        ToolExec["dev.langchain4j.service.tool.DefaultToolExecutor"]
        JsonSchema["dev.langchain4j.model.chat.request.json.JsonObjectSchema"]
    end
    
    ToolMethod -->|"ToolSpecifications.toolSpecificationFrom()"| ToolSpec
    ToolMethod -->|"new DefaultToolExecutor()"| ToolExec
    
    ToolSpec -->|"contains"| JsonSchema
    NL_Desc -->|"mapped to"| ToolSpec
    NL_Param -->|"mapped to"| JsonSchema
```
**Sources:** [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecifications.java:128-135](), [langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java:66-72]()

**ToolSpecification** Components [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecification.java:19-28]():

| Field | Source | Description |
|-------|--------|-------------|
| `name` | Method name or `@Tool(name=...)` | Unique identifier for the LLM to call [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecification.java:47-49](). |
| `description` | `@Tool(value=...)` | NL description used by LLM to understand purpose [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecification.java:54-56](). |
| `parameters` | Method parameters | A `JsonObjectSchema` describing arguments [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecification.java:63-65](). |
| `metadata` | `@Tool(metadata=...)` | Provider-specific metadata (e.g., Anthropic caching) [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecification.java:75-77](). |
| `strict` | `ToolSpecification.strict()` | Boolean for strict schema enforcement [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecification.java:91-93]().

**DefaultToolExecutor** Implementation [langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java:37-51]():
- Wraps the original object instance and the `Method` to invoke [langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java:39-41]().
- Handles JSON argument parsing via `argumentsAsMap` [langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java:151]().
- Manages type conversion for primitives, POJOs, Enums, and Collections via `coerceArgument` [langchain4j/src/test/java/dev/langchain4j/service/tool/DefaultToolExecutorTest.java:156-187]().

**Sources:** [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecification.java:19-129](), [langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java:37-167]()

## Tool Execution Flow

### The Execution Loop

When an LLM response contains tool execution requests, LangChain4j enters an iterative loop. This loop is managed by `AiServices` to ensure the LLM receives the results of its requested actions.

#### Diagram: Tool Execution State Transition
```mermaid
stateDiagram-v2
    [*] --> LLM_Inference: ChatRequest
    LLM_Inference --> Tool_Execution: AiMessage has ToolExecutionRequests
    Tool_Execution --> LLM_Inference: ToolExecutionResultMessages added to Memory
    Tool_Execution --> [*]: All tools are ReturnBehavior.IMMEDIATE
    LLM_Inference --> [*]: AiMessage is text only
```
**Sources:** [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:104-106]()

**Execution Logic**:
1. **Preparation**: `DefaultToolExecutor` prepares arguments by matching request JSON to method parameters [langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java:149-160]().
2. **Invocation**: The Java method is invoked via reflection in `executeWithContext` [langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java:106-137]().
3. **Serialization**: The result is converted to a text representation for the LLM [langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java:140-147]().
4. **Error Handling**: Exceptions can be propagated or converted into error messages for the LLM [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java:3-4]().

**Sources:** [langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java:106-167](), [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java:3-4]()

### Parallel Tool Use

Modern LLMs can request multiple tool calls in a single response. LangChain4j supports this by iterating through all `ToolExecutionRequest` objects within a single `AiMessage` and collecting their results before the next LLM interaction [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java:14-161]().

**Sources:** [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java:14-161]()

## Tool Choice Control

The framework allows controlling LLM behavior regarding tool usage via tool choice parameters in the `ChatRequest`. While not explicitly detailed in the provided core files, the system supports:
- `AUTO`: The LLM decides whether to call a tool or respond with text.
- `REQUIRED`: The LLM **must** call at least one tool.
- `NONE`: The LLM is prohibited from calling tools.

**Sources:** [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecification.java:21-26]()

## Dynamic Tool Provisioning

### ToolProvider Interface

The `ToolProvider` interface allows for dynamic tool discovery at runtime based on the request context [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProvider.java:1-10]().

```java
public interface ToolProvider {
    ToolProviderResult getTools(ToolProviderRequest request);
}
```

- **ToolProviderRequest**: Contains the `UserMessage` and `InvocationContext` (e.g., `chatMemoryId`) [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProviderRequest.java:1-10]().
- **ToolProviderResult**: A container for the list of `AiServiceTool` objects and their execution configurations [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProviderResult.java:18-35]().

This is essential for multi-tenant applications where different users or contexts require different sets of tools.

**Sources:** [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProvider.java:1-10](), [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProviderResult.java:18-35]()

## Tool Search Strategies

Tools can be configured with specific `SearchBehavior` [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/Tool.java:67]():
- **SEARCHABLE**: The tool is visible to the LLM only if found by a `ToolSearchStrategy` [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/Tool.java:58-60]().
- **ALWAYS_ALLOW**: The tool is always included in the request to the LLM.

The `ToolServiceContext` manages both `availableTools` (all possible tools) and `effectiveTools` (those currently being sent to the LLM) [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolServiceContext.java:22-34]().

**Sources:** [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/Tool.java:53-68](), [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolServiceContext.java:20-78]()

## Return Behavior

The `@Tool` annotation supports a `returnBehavior` parameter [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/Tool.java:50]():

1. **TO_LLM (Default)**: The result is sent back to the LLM. The LLM then generates a final natural language response [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ReturnBehavior.java]().
2. **IMMEDIATE**: The execution loop stops immediately after the tool returns. The value is returned directly to the Java caller [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProviderResult.java:77-82]().

**Sources:** [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/Tool.java:44-50](), [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProviderResult.java:77-82]()

## Provider Implementations

Different LLM providers implement function calling with varying levels of strictness:

- **OpenAI/Anthropic**: Support for `strict` schema enforcement [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecification.java:86-87]().
- **Anthropic**: Supports tool `metadata` for features like prompt caching [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecification.java:73-77]().
- **Bedrock**: Supports multimodal tool results (e.g., returning images from tools) [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockAiServiceWithToolsIT.java:22-24]().

**Sources:** [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecification.java:73-93](), [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockAiServiceWithToolsIT.java:22-24]()

---

# Page: Model Context Protocol (MCP) Integration

# Model Context Protocol (MCP) Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tutorials/mcp-stdio-server.md](docs/docs/tutorials/mcp-stdio-server.md)
- [docs/docs/tutorials/mcp.md](docs/docs/tutorials/mcp.md)
- [langchain4j-mcp-docker/src/main/java/dev/langchain4j/mcp/client/transport/docker/DockerMcpTransport.java](langchain4j-mcp-docker/src/main/java/dev/langchain4j/mcp/client/transport/docker/DockerMcpTransport.java)
- [langchain4j-mcp-docker/src/main/java/dev/langchain4j/mcp/client/transport/docker/DockerResultCallback.java](langchain4j-mcp-docker/src/main/java/dev/langchain4j/mcp/client/transport/docker/DockerResultCallback.java)
- [langchain4j-mcp-docker/src/test/java/dev/langchain4j/mcp/client/transport/docker/DockerMcpTransportTest.java](langchain4j-mcp-docker/src/test/java/dev/langchain4j/mcp/client/transport/docker/DockerMcpTransportTest.java)
- [langchain4j-mcp-docker/src/test/java/dev/langchain4j/mcp/client/transport/docker/DockerResultCallbackTest.java](langchain4j-mcp-docker/src/test/java/dev/langchain4j/mcp/client/transport/docker/DockerResultCallbackTest.java)
- [langchain4j-mcp/revapi.json](langchain4j-mcp/revapi.json)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/McpToolExecutor.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/McpToolExecutor.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/McpToolProvider.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/McpToolProvider.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/DefaultMcpClient.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/DefaultMcpClient.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/McpClient.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/McpClient.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/McpClientListener.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/McpClientListener.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/McpErrorHelper.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/McpErrorHelper.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/McpIcon.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/McpIcon.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/McpIconTheme.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/McpIconTheme.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/McpToolMetadataKeys.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/McpToolMetadataKeys.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/ToolSpecificationHelper.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/ToolSpecificationHelper.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/logging/McpLoggers.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/logging/McpLoggers.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpTransport.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpTransport.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/http/SseSubscriber.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/http/SseSubscriber.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/http/StreamableHttpMcpTransport.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/http/StreamableHttpMcpTransport.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/stdio/ProcessStderrHandler.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/stdio/ProcessStderrHandler.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/stdio/StdioMcpTransport.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/stdio/StdioMcpTransport.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/websocket/WebSocketMcpTransport.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/websocket/WebSocketMcpTransport.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/protocol/McpClientMethod.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/protocol/McpClientMethod.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/protocol/McpServerMethod.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/protocol/McpServerMethod.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/protocol/McpSubscribeResourceParams.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/protocol/McpSubscribeResourceParams.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/protocol/McpSubscribeResourceRequest.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/protocol/McpSubscribeResourceRequest.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/protocol/McpUnsubscribeResourceParams.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/protocol/McpUnsubscribeResourceParams.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/protocol/McpUnsubscribeResourceRequest.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/protocol/McpUnsubscribeResourceRequest.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/transport/stdio/JsonRpcIoHandler.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/transport/stdio/JsonRpcIoHandler.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/McpToolExecutorTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/McpToolExecutorTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/DefaultMcpClientTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/DefaultMcpClientTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/McpMetadataParsingTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/McpMetadataParsingTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/McpToolResultMetaParsingTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/McpToolResultMetaParsingTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/ToolSpecificationHelperLocaleTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/ToolSpecificationHelperLocaleTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/ToolSpecificationHelperTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/ToolSpecificationHelperTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/integration/McpClientListenerIT.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/integration/McpClientListenerIT.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/integration/McpToolNameMappingIT.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/integration/McpToolNameMappingIT.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/integration/McpToolSpecificationMappingIT.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/integration/McpToolSpecificationMappingIT.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/integration/McpToolsTestBase.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/integration/McpToolsTestBase.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/McpOperationHandlerRobustnessTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/McpOperationHandlerRobustnessTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/McpOperationHandlerTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/McpOperationHandlerTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/McpPendingOperationTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/McpPendingOperationTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/StreamableHttpMcpTransportSendMessageTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/StreamableHttpMcpTransportSendMessageTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/StreamableHttpMcpTransportSessionExpiryTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/StreamableHttpMcpTransportSessionExpiryTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/StreamableHttpMcpTransportStatusCodeTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/StreamableHttpMcpTransportStatusCodeTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/StreamableHttpMcpTransportTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/StreamableHttpMcpTransportTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/WebSocketMcpTransportTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/WebSocketMcpTransportTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/stdio/ProcessStderrHandlerTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/stdio/ProcessStderrHandlerTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/stdio/StdioMcpTransportTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/transport/stdio/StdioMcpTransportTest.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/transport/stdio/JsonRpcIoHandlerTest.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/transport/stdio/JsonRpcIoHandlerTest.java)
- [langchain4j-mcp/src/test/resources/listener_mcp_server.java](langchain4j-mcp/src/test/resources/listener_mcp_server.java)
- [langchain4j-mcp/src/test/resources/logging_mcp_server.java](langchain4j-mcp/src/test/resources/logging_mcp_server.java)
- [langchain4j-mcp/src/test/resources/prompts_mcp_server.java](langchain4j-mcp/src/test/resources/prompts_mcp_server.java)
- [langchain4j-mcp/src/test/resources/resources_alice_mcp_server.java](langchain4j-mcp/src/test/resources/resources_alice_mcp_server.java)
- [langchain4j-mcp/src/test/resources/resources_bob_mcp_server.java](langchain4j-mcp/src/test/resources/resources_bob_mcp_server.java)
- [langchain4j-mcp/src/test/resources/resources_mcp_server.java](langchain4j-mcp/src/test/resources/resources_mcp_server.java)
- [langchain4j-mcp/src/test/resources/roots_mcp_server.java](langchain4j-mcp/src/test/resources/roots_mcp_server.java)
- [langchain4j-mcp/src/test/resources/tool_list_updates_mcp_server.java](langchain4j-mcp/src/test/resources/tool_list_updates_mcp_server.java)
- [langchain4j-mcp/src/test/resources/tools_mcp_server.java](langchain4j-mcp/src/test/resources/tools_mcp_server.java)
- [langchain4j-mcp/src/test/resources/tools_numeric_mcp_server.java](langchain4j-mcp/src/test/resources/tools_numeric_mcp_server.java)
- [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolExecution.java](langchain4j/src/main/java/dev/langchain4j/service/tool/ToolExecution.java)
- [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolExecutionResult.java](langchain4j/src/main/java/dev/langchain4j/service/tool/ToolExecutionResult.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AbstractAiServicesWithToolErrorHandlerTest.java](langchain4j/src/test/java/dev/langchain4j/service/AbstractAiServicesWithToolErrorHandlerTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolErrorHandlerTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolErrorHandlerTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/tool/LazyCalculationIntegrationTest.java](langchain4j/src/test/java/dev/langchain4j/service/tool/LazyCalculationIntegrationTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/tool/ToolExecutionResultTest.java](langchain4j/src/test/java/dev/langchain4j/service/tool/ToolExecutionResultTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/tool/ToolExecutionTest.java](langchain4j/src/test/java/dev/langchain4j/service/tool/ToolExecutionTest.java)

</details>



This page documents LangChain4j's MCP client module (`langchain4j-mcp` and `langchain4j-mcp-docker`): the transport abstractions, the `DefaultMcpClient`, `McpToolProvider`, `McpToolExecutor`, and the JSON-RPC protocol lifecycle. It covers how to wire MCP-provided tools into AI services and how to use MCP resources and prompts directly.

This page does not cover how to *build* a Java MCP server. That is handled by the community module `langchain4j-community-mcp-server`, documented separately. For how tool execution integrates with AI Services more generally, see page [3.1]().

---

## Architecture Overview

The MCP integration is a layered stack. At the bottom is a pluggable transport (`McpTransport`), above that is `DefaultMcpClient` which implements the `McpClient` interface and manages the JSON-RPC protocol lifecycle, and at the top is `McpToolProvider` which adapts the client into LangChain4j's `ToolProvider` interface.

**MCP Integration Component Hierarchy**

```mermaid
graph TD
    AIS["AiServices / ChatModel"]
    MTP["McpToolProvider"]
    MCL["McpClient (interface)"]
    DMC["DefaultMcpClient"]
    MTE["McpToolExecutor"]
    MT["McpTransport (interface)"]
    SHMT["StreamableHttpMcpTransport"]
    SMCT["StdioMcpTransport"]
    HMCT["HttpMcpTransport (deprecated)"]
    WSMT["WebSocketMcpTransport"]
    DMCT["DockerMcpTransport"]
    MOH["McpOperationHandler"]
    JRIOH["JsonRpcIoHandler"]
    SSES["SseSubscriber / SseEventListener"]

    AIS --> MTP
    MTP --> MCL
    MCL --> DMC
    MTP --> MTE
    MTE --> MCL
    DMC --> MT
    MT --> SHMT
    MT --> SMCT
    MT --> HMCT
    MT --> WSMT
    MT --> DMCT
    DMC --> MOH
    SMCT --> JRIOH
    SHMT --> SSES
    HMCT --> SSES
```

Sources: `McpClient` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/McpClient.java:1-97](), `DefaultMcpClient` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/DefaultMcpClient.java:79-134](), `McpToolProvider` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/McpToolProvider.java:35-61](), `McpToolExecutor` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/McpToolExecutor.java:1-54]()

---

## Transport Implementations

All transports implement the `McpTransport` interface located at [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpTransport.java:1-59]().

### McpTransport Interface

| Method | Purpose |
|--------|---------|
| `start(McpOperationHandler)` | Establishes the underlying connection (spawns subprocess, opens socket, etc.) |
| `sendInitializeRequest(McpInitializeRequest)` | Sends the JSON-RPC `initialize` handshake; returns a `CompletableFuture<String>` with server capabilities |
| `sendRequest(McpCallContext)` | Sends a request and returns a future that resolves when the server responds |
| `sendMessage(McpCallContext)` | Sends a notification or response that does not expect a reply |
| `checkHealth()` | Transport-specific liveness check (e.g., subprocess alive check for stdio) |
| `onFailure(Runnable)` | Registers a callback invoked when the transport fails |
| `requiresCancellationNotification()` | Indicates if the transport supports cancellation notifications |

Sources: `McpTransport` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpTransport.java:1-59]()

### StreamableHttpMcpTransport

Class: `StreamableHttpMcpTransport` — [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/http/StreamableHttpMcpTransport.java:44-96]()

Uses Java's built-in `HttpClient`. POSTs JSON-RPC messages to a single URL. The server may respond either with a regular JSON body or by opening an SSE stream (`text/event-stream`) for responses that arrive as multiple events. Session continuity is tracked via the `Mcp-Session-Id` header. [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/http/StreamableHttpMcpTransport.java:126-129]()

**Subsidiary SSE channel**: Optionally opens a persistent GET-based SSE connection (enabled via `.subsidiaryChannel(true)`) that allows the server to push notifications and requests without a client-initiated POST. If the channel breaks, the transport reconnects automatically based on the server's `retry` value (default 5s). [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/http/StreamableHttpMcpTransport.java:63-71]()

Sources: `StreamableHttpMcpTransport` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/http/StreamableHttpMcpTransport.java:44-96](), `docs/docs/tutorials/mcp.md:71-77]()

### StdioMcpTransport

Class: `StdioMcpTransport` — [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/stdio/StdioMcpTransport.java:27-50]()

Spawns a subprocess using `ProcessBuilder`, communicating over stdin/stdout using newline-delimited JSON. A `JsonRpcIoHandler` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/transport/stdio/JsonRpcIoHandler.java:16-16]() runs a background thread that reads from the subprocess stdout and writes to its stdin. A `ProcessStderrHandler` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/stdio/ProcessStderrHandler.java:16-16]() drains stderr and logs it. When the process exits, pending operations are cancelled. [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/stdio/StdioMcpTransport.java:72-79]()

Sources: `StdioMcpTransport` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/stdio/StdioMcpTransport.java:27-94](), `docs/docs/tutorials/mcp.md:48-54]()

### HttpMcpTransport (Deprecated)

Class: `HttpMcpTransport` — [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/http/HttpMcpTransport.java:40-73]()

Implements the legacy HTTP+SSE transport from MCP spec version 2024-11-05. Uses OkHttp. Connects to a persistent SSE endpoint (`sseUrl`) to receive events; sends commands via POST to a URL dynamically returned by the server. Marked `@Deprecated(forRemoval = true, since = "1.4.0-beta10")`. [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/http/HttpMcpTransport.java:36-40]()

### WebSocketMcpTransport

Class: `WebSocketMcpTransport` — [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/websocket/WebSocketMcpTransport.java:34-62]()

Uses Java's built-in `HttpClient` WebSocket API. Designed for compatibility with the Quarkus MCP Server extension. All messages are exchanged as text frames over a single WebSocket connection. [docs/docs/tutorials/mcp.md:29-33]()

Sources: `WebSocketMcpTransport` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/websocket/WebSocketMcpTransport.java:34-62](), `docs/docs/tutorials/mcp.md:79-84]()

### DockerMcpTransport

Class: `DockerMcpTransport` — [langchain4j-mcp-docker/src/main/java/dev/langchain4j/mcp/client/transport/docker/DockerMcpTransport.java:36-82]()

Pulls and starts a Docker image, attaches to its stdin/stdout using `docker-java`. Requires the `langchain4j-mcp-docker` module. [docs/docs/tutorials/mcp.md:89-96]()

Sources: `DockerMcpTransport` [langchain4j-mcp-docker/src/main/java/dev/langchain4j/mcp/client/transport/docker/DockerMcpTransport.java:36-82](), `docs/docs/tutorials/mcp.md:99-104]()

---

## McpOperationHandler

Class: `McpOperationHandler` — [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java:25-75]()

Shared by all transports. Routes incoming JSON-RPC messages to the correct waiting caller using a `Map<Long, CompletableFuture<String>>` of pending operations. [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java:33-33]()

**Incoming message routing logic:**

| Message shape | Action |
|--------------|--------|
| Has `id` + has `result` or `error` | Complete the `CompletableFuture` for that ID [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java:124-131]() |
| Has `id` + has `method: ping` | Reply with `McpPingResponse` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java:140-144]() |
| Has `id` + has `method: roots/list` | Reply with `McpRootsListResponse` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java:146-150]() |
| No `id`, `method: notifications/message` | Forward to log message consumer [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java:200-202]() |
| No `id`, `method: tools/listChanged` | Trigger `onToolListUpdate` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java:204-206]() |
| No `id`, `method: resources/listChanged` | Trigger `onResourceListUpdate` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java:208-210]() |
| No `id`, `method: prompts/listChanged` | Trigger `onPromptListUpdate` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java:212-214]() |
| No `id`, `method: resources/updated` | Trigger `onResourceUpdate` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java:216-218]() |
| No `id`, `method: $/progress` | Forward to `progressHandler` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java:220-222]() |
| No `id`, `method: $/cancel` | Trigger `onServerCancelled` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java:224-226]() |
| No `id`, `method: subscriptions/acknowledged` | Trigger `onSubscriptionAcknowledged` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java:228-230]() |

Sources: `McpOperationHandler` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/McpOperationHandler.java:77-230]()

---

## DefaultMcpClient

Class: `DefaultMcpClient` implements `McpClient` — [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/DefaultMcpClient.java:79-134]()

### Initialization Sequence

The `DefaultMcpClient` handles the MCP protocol lifecycle, including initialization and protocol version detection.

**MCP Session Initialization**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DMC as "DefaultMcpClient"
    participant Transport as "McpTransport"
    participant Server as "MCP Server"

    App->>DMC: "new DefaultMcpClient.Builder().transport(...).build()"
    DMC->>Transport: "start(McpOperationHandler)"
    alt Protocol Auto-detection (default)
        DMC->>Server: "server/discover"
        Server-->>DMC: "server/discover response"
        DMC->>DMC: "Determine protocol version"
    end
    DMC->>Transport: "sendInitializeRequest(McpInitializeRequest)"
    Transport->>Server: "JSON-RPC: initialize {protocolVersion, clientInfo, capabilities}"
    Server-->>Transport: "JSON-RPC: result {serverCapabilities}"
    Transport->>Server: "JSON-RPC: notifications/initialized"
    Transport-->>DMC: "CompletableFuture<String> resolved"
    DMC-->>App: "DefaultMcpClient ready"
```

The client supports both legacy (`2025-11-25`) and modern (`2026-07-28`) protocol versions. By default, it auto-detects the server's protocol by sending a `server/discover` request. If the server responds with an error or times out, it falls back to the legacy protocol. Explicitly setting `protocolVersion` bypasses this detection. [docs/docs/tutorials/mcp.md:122-143]()

Sources: `DefaultMcpClient` initialization [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/DefaultMcpClient.java:121-135](), `StreamableHttpMcpTransport.sendInitializeRequest` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/transport/http/StreamableHttpMcpTransport.java:104-122](), `docs/docs/tutorials/mcp.md:122-143]()

---

## McpToolProvider

Class: `McpToolProvider` implements `ToolProvider` — [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/McpToolProvider.java:35-59]()

`McpToolProvider` collects tools from one or more `McpClient` instances, applies optional filtering and name mapping, and returns a `ToolProviderResult` for use by `AiServices`.

**McpToolProvider provideTools() Data Flow**

```mermaid
flowchart TD
    PR["ToolProviderRequest"]
    MTP["McpToolProvider.provideTools()"]
    CL["for each McpClient"]
    LT["client.listTools()"]
    FIL["mcpToolsFilter.test(client, spec)"]
    NM["toolNameMapper / toolSpecificationMapper"]
    EX["new McpToolExecutor(client, originalName)"]
    TPR["ToolProviderResult"]

    PR --> MTP
    MTP --> CL
    CL --> LT
    LT --> FIL
    FIL -->|"passes"| NM
    NM --> EX
    EX --> TPR
```

Sources: `McpToolProvider.provideTools` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/McpToolProvider.java:152-180]()

### Filtering and Mapping

Filters are `BiPredicate<McpClient, ToolSpecification>`. Filtering is applied **before** mapping. [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/McpToolProvider.java:160-165]()

```java
McpToolProvider toolProvider = McpToolProvider.builder()
    .mcpClients(mcpClient)
    .filterToolNames("get_issue", "list_issues")
    .build();
```

Sources: `McpToolProvider` filters [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/McpToolProvider.java:106-125](), `docs/docs/tutorials/mcp.md:145-150]()

---

## Tool Specification Conversion

The `ToolSpecificationHelper` handles conversion between MCP `inputSchema` and LangChain4j `ToolSpecification`. [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/ToolSpecificationHelper.java:38-72]()

It supports complex JSON schema types:
- `object` (nested properties and `required` fields) [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/ToolSpecificationHelper.java:113-132]()
- `array` (with `items` validation) [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/ToolSpecificationHelper.java:179-192]()
- `enum` (mapped to `JsonEnumSchema`) [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/ToolSpecificationHelper.java:145-151]()
- `anyOf` (mapped to `JsonAnyOfSchema`) [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/ToolSpecificationHelper.java:95-104]()

Sources: `ToolSpecificationHelper` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/ToolSpecificationHelper.java:29-200]()

---

## Resources and Prompts

MCP servers expose resources (data sources) and prompts (predefined templates). `DefaultMcpClient` provides methods to interact with these:
- `listResources()` and `readResource(String uri)` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/DefaultMcpClient.java:318-348]()
- `listPrompts()` and `getPrompt(String name, Map<String, String> arguments)` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/DefaultMcpClient.java:420-454]()

**Resources-as-Tools**: `McpToolProvider` can use `McpResourcesAsToolsPresenter` to expose server resources as callable tools, allowing LLMs to browse and read specific data uris. [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/McpToolProvider.java:45-45]()

Sources: `DefaultMcpClient` resource/prompt methods [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/client/DefaultMcpClient.java:318-454](), `McpToolProvider` builder [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/McpToolProvider.java:50-59]()

---

## Integration with AI Services

**End-to-End MCP Tool Usage**

```mermaid
flowchart LR
    Build["DefaultMcpClient\n.builder()"]
    TP["McpToolProvider\n.builder()"]
    AIS["AiServices\n.builder(Bot.class)"]
    Bot["Bot (AI Service proxy)"]
    TE["McpToolExecutor"]
    MC["DefaultMcpClient"]
    TR["McpTransport"]
    SV["MCP Server"]

    Build --> MC
    MC --> TR
    TR --> SV
    MC --> TP
    TP --> AIS
    AIS --> Bot
    Bot -->|"tool call"| TE
    TE --> MC
    MC --> TR
```

Sources: `docs/docs/tutorials/mcp.md:110-130](), `McpToolProvider.provideTools` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/McpToolProvider.java:152-180](), `McpToolExecutor.execute` [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/McpToolExecutor.java:15-54]()

---

# Page: Streaming Responses

# Streaming Responses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/ApacheHttpClient.java](http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/ApacheHttpClient.java)
- [http-clients/langchain4j-http-client-apache/src/test/java/dev/langchain4j/http/client/apache/ApacheHttpClientErrorBodyTest.java](http-clients/langchain4j-http-client-apache/src/test/java/dev/langchain4j/http/client/apache/ApacheHttpClientErrorBodyTest.java)
- [http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/JdkHttpClient.java](http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/JdkHttpClient.java)
- [http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/MultipartBodyPublisher.java](http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/MultipartBodyPublisher.java)
- [http-clients/langchain4j-http-client-jdk/src/test/java/dev/langchain4j/http/client/jdk/MultipartBodyPublisherTest.java](http-clients/langchain4j-http-client-jdk/src/test/java/dev/langchain4j/http/client/jdk/MultipartBodyPublisherTest.java)
- [http-clients/langchain4j-http-client-okhttp/src/main/java/dev/langchain4j/http/client/okhttp/OkHttpClient.java](http-clients/langchain4j-http-client-okhttp/src/main/java/dev/langchain4j/http/client/okhttp/OkHttpClient.java)
- [http-clients/langchain4j-http-client-okhttp/src/test/java/dev/langchain4j/http/client/okhttp/OkHttpClientStreamingTest.java](http-clients/langchain4j-http-client-okhttp/src/test/java/dev/langchain4j/http/client/okhttp/OkHttpClientStreamingTest.java)
- [langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/common/AzureOpenAiChatModelIT.java](langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/common/AzureOpenAiChatModelIT.java)
- [langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/common/AzureOpenAiStreamingChatModelIT.java](langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/common/AzureOpenAiStreamingChatModelIT.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/InternalStreamingChatResponseHandlerUtils.java](langchain4j-core/src/main/java/dev/langchain4j/internal/InternalStreamingChatResponseHandlerUtils.java)
- [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingSearchRequest.java](langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingSearchRequest.java)
- [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/filter/comparison/ContainsString.java](langchain4j-core/src/main/java/dev/langchain4j/store/embedding/filter/comparison/ContainsString.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractStreamingChatModelIT.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractStreamingChatModelIT.java)
- [langchain4j-core/src/test/java/dev/langchain4j/rag/content/retriever/EmbeddingStoreContentRetrieverTest.java](langchain4j-core/src/test/java/dev/langchain4j/rag/content/retriever/EmbeddingStoreContentRetrieverTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/TestUtils.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/TestUtils.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/filter/comparison/ContainsStringTest.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/filter/comparison/ContainsStringTest.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/OpenAiOfficialChatModelIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/OpenAiOfficialChatModelIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/OpenAiOfficialChatModelListenerIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/OpenAiOfficialChatModelListenerIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/OpenAiOfficialEmbeddingModelIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/OpenAiOfficialEmbeddingModelIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/OpenAiOfficialStreamingChatModelIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/OpenAiOfficialStreamingChatModelIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/OpenAiOfficialStreamingChatModelListenerIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/OpenAiOfficialStreamingChatModelListenerIT.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/OpenAiChatModelIT.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/OpenAiChatModelIT.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/OpenAiListenableChatModelIT.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/OpenAiListenableChatModelIT.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/OpenAiStreamingChatModelIT.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/OpenAiStreamingChatModelIT.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/compatible/deepseek/OpenAiStreamingChatModelDeepSeekIT.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/compatible/deepseek/OpenAiStreamingChatModelDeepSeekIT.java)
- [langchain4j-reactive-streaming/pom.xml](langchain4j-reactive-streaming/pom.xml)
- [langchain4j-reactive-streaming/src/main/java/dev/langchain4j/reactive/streaming/HttpStreamingChatPublisher.java](langchain4j-reactive-streaming/src/main/java/dev/langchain4j/reactive/streaming/HttpStreamingChatPublisher.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingEventPublisher.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingEventPublisher.java)
- [langchain4j/src/main/java/dev/langchain4j/service/tool/HallucinatedToolNameStrategy.java](langchain4j/src/main/java/dev/langchain4j/service/tool/HallucinatedToolNameStrategy.java)
- [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolExecutionRequestUtil.java](langchain4j/src/main/java/dev/langchain4j/service/tool/ToolExecutionRequestUtil.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServiceThrowingExceptionIT.java](langchain4j/src/test/java/dev/langchain4j/service/AiServiceThrowingExceptionIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/InternalReflectionVariableResolverTest.java](langchain4j/src/test/java/dev/langchain4j/service/InternalReflectionVariableResolverTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/TypeUtilsTest.java](langchain4j/src/test/java/dev/langchain4j/service/TypeUtilsTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/common/AbstractStreamingAiServiceIT.java](langchain4j/src/test/java/dev/langchain4j/service/common/AbstractStreamingAiServiceIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/common/openai/OpenAiAiServiceIT.java](langchain4j/src/test/java/dev/langchain4j/service/common/openai/OpenAiAiServiceIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/common/openai/OpenAiStreamingAiServiceIT.java](langchain4j/src/test/java/dev/langchain4j/service/common/openai/OpenAiStreamingAiServiceIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/tool/ToolExecutionRequestUtilTest.java](langchain4j/src/test/java/dev/langchain4j/service/tool/ToolExecutionRequestUtilTest.java)

</details>



This page covers the streaming response architecture in LangChain4j: the low-level `StreamingChatModel` / `StreamingChatResponseHandler` contracts, the high-level `TokenStream` API used with AI Services, and the internal mechanisms for token-by-token delivery, including support for thinking/reasoning and tool calls.

---

## Overview

LangChain4j supports streaming at two distinct levels:

| Level | Entry Point | Callback Contract | Typical Use |
|-------|------------|-------------------|-------------|
| **Low-level** | `StreamingChatModel.chat()` | `StreamingChatResponseHandler` | Direct model interaction without AI Services |
| **High-level** | AI Service method returning `TokenStream` | `TokenStream` fluent API | Integration with AI Services and memory |

LLMs generate text one token at a time. Streaming significantly improves user experience by allowing the application to start processing or displaying the response almost immediately.

---

## Low-Level Streaming: `StreamingChatModel`

`StreamingChatModel` is the base interface for language models that support streaming [langchain4j-core/src/main/java/dev/langchain4j/model/chat/StreamingChatModel.java:35](). It extends the request/response pattern of `ChatModel` to an asynchronous, callback-driven flow.

### `StreamingChatResponseHandler`

The handler defines the lifecycle of a streaming request [langchain4j-core/src/main/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandler.java:12]():

| Method | Description |
|--------|-------------|
| `onPartialResponse(String)` | Invoked for each new token or set of tokens generated by the LLM [langchain4j-core/src/main/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandler.java:18](). |
| `onPartialThinking(PartialThinking)` | Invoked for reasoning/thinking tokens (supported by models like Gemini, DeepSeek, or OpenAI o1/o3) [langchain4j-core/src/main/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandler.java:27](). |
| `onPartialToolCall(PartialToolCall)` | Invoked as tool call arguments are being streamed (partial JSON) [langchain4j-core/src/main/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandler.java:35](). |
| `onCompleteToolCall(CompleteToolCall)` | Invoked when a single tool call has been fully generated [langchain4j-core/src/main/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandler.java:43](). |
| `onCompleteResponse(ChatResponse)` | Invoked when the LLM has finished generation; contains the full `AiMessage` and metadata [langchain4j-core/src/main/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandler.java:51](). |
| `onError(Throwable)` | Invoked when a transport or model error occurs [langchain4j-core/src/main/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandler.java:58](). |

Sources: [langchain4j-core/src/main/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandler.java:12-60]()

### Streaming Cancellation
Streaming can be cancelled via the `StreamingHandle` provided in the context of partial response/thinking/tool-call callbacks. The `StreamingHandle` allows checking the status via `isCancelled()` and invoking `cancel()` to terminate the stream [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractStreamingChatModelIT.java:134-141]().

Sources: [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractStreamingChatModelIT.java:134-141]()

---

## High-Level Streaming: `TokenStream`

When using **AI Services**, methods that return `TokenStream` enable high-level streaming. This layer handles tool execution loops, RAG content retrieval notifications, and automatic chat memory updates.

### Detection and Initialization
`DefaultAiServices` creates a dynamic proxy. If the return type is `TokenStream`, it prepares an `AiServiceTokenStream`.

**Diagram: Natural Language to Code Entity Space (Streaming)**

```mermaid
graph TD
    User["User Request"] -- "Calls Interface Method" --> Proxy["dev.langchain4j.service.DefaultAiServices"]
    Proxy -- "Detects TokenStream Return" --> ASTS["dev.langchain4j.service.AiServiceTokenStream"]
    ASTS -- "on start()" --> ASRH["dev.langchain4j.service.AiServiceStreamingResponseHandler"]
    ASRH -- "Delegates to" --> SCM["dev.langchain4j.model.chat.StreamingChatModel"]
    SCM -- "HTTP SSE" --> Provider["LLM Provider (OpenAI/Gemini/etc.)"]
    
    subgraph "Natural Language Space"
    User
    end
    
    subgraph "Code Entity Space"
    Proxy
    ASTS
    ASRH
    SCM
    end
```
Sources: [langchain4j-core/src/main/java/dev/langchain4j/model/chat/StreamingChatModel.java:35](), [langchain4j-core/src/main/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandler.java:12]()

---

## Streaming Architecture and Data Flow

### Implementation via SSE
Most providers (OpenAI, Azure OpenAI, Ollama, LocalAI) implement streaming using **Server-Sent Events (SSE)**.

1.  **Request**: The `StreamingChatModel` (e.g., `OpenAiStreamingChatModel`) sends an HTTP POST request with the `stream` parameter set to `true`.
2.  **Parsing**: The parser handles the incoming stream of events into provider-specific objects.
3.  **Dispatch**: Each event is mapped to the corresponding `StreamingChatResponseHandler` callback.

### Response Building (OpenAI Example)
For OpenAI-compatible providers, `OpenAiStreamingResponseBuilder` accumulates partial chunks (deltas) into a final `ChatResponse`.

-   It uses `StringBuffer` for thread-safe content accumulation.
-   It handles complex scenarios like **parallel tool calls** by maintaining a map of `ToolExecutionRequestBuilder` indexed by the tool call index.
-   It supports **reasoning/thinking** content accumulation.
-   It correctly handles "sentinel" chunks from providers like DeepSeek that emit empty chunks to mark the end of tool call streaming.

Sources: [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/OpenAiStreamingChatModelIT.java:31-37](), [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/OpenAiStreamingChatModelIT.java:63-71]()

### Reactive Streaming Module
The `langchain4j-reactive-streaming` module provides a reactive `Flow.Publisher<HttpStreamingEvent>` for HTTP clients [langchain4j-reactive-streaming/src/main/java/dev/langchain4j/reactive/streaming/HttpStreamingChatPublisher.java](). This allows for non-blocking consumption of SSE streams.

-   `JdkHttpClient` implements `Publisher<HttpStreamingEvent>` for SSE [http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/JdkHttpClient.java:152]().
-   `OkHttpClient` also provides a `Flow.Publisher<HttpStreamingEvent>` [http-clients/langchain4j-http-client-okhttp/src/main/java/dev/langchain4j/http/client/okhttp/OkHttpClient.java:126]().
-   `ApacheHttpClient` similarly offers `Flow.Publisher<HttpStreamingEvent>` [http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/ApacheHttpClient.java:309]().

These publishers use `mutiny.zero.ZeroPublisher` with a configurable buffer size (default `16384`) to manage backpressure [http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/JdkHttpClient.java:48](), [http-clients/langchain4j-http-client-okhttp/src/main/java/dev/langchain4j/http/client/okhttp/OkHttpClient.java:43](), [http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/ApacheHttpClient.java:65]().

Sources: [langchain4j-reactive-streaming/src/main/java/dev/langchain4j/reactive/streaming/HttpStreamingChatPublisher.java](), [http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/JdkHttpClient.java:48,152](), [http-clients/langchain4j-http-client-okhttp/src/main/java/dev/langchain4j/http/client/okhttp/OkHttpClient.java:43,126](), [http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/ApacheHttpClient.java:65,309]()

---

## Reasoning and Thinking Support

Modern models (Gemini 2.0+, DeepSeek R1, OpenAI o1/o3) provide a "thinking" or "reasoning" phase before the final answer. LangChain4j captures this via `onPartialThinking` [langchain4j-core/src/main/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandler.java:27]().

-   **Accumulation**: Thinking tokens are accumulated in a dedicated buffer.
-   **Context Preservation**: Some providers (like Gemini) allow sending the generated thinking content back in subsequent turns to maintain context.
-   **Visibility**: Developers can choose to return thinking content in the final `AiMessage` or keep it internal.

Sources: [langchain4j-core/src/main/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandler.java:27]()

---

## Streaming Tool Calls

LangChain4j supports streaming tool calls, where arguments are delivered token-by-token.

**Diagram: Tool Call Streaming Sequence**

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant ASRH as "AiServiceStreamingResponseHandler"
    participant SCM as "dev.langchain4j.model.chat.StreamingChatModel"
    participant Builder as "OpenAiStreamingResponseBuilder"
    
    App->>ASRH: chat(messages, handler)
    ASRH->>SCM: chat(ChatRequest, handler)
    loop Partial Tool Call Chunks
        SCM->>Builder: append(partialChunk)
        SCM->>ASRH: onPartialToolCall(partial)
        ASRH->>App: onPartialToolCall(partial)
    end
    SCM->>ASRH: onCompleteToolCall(complete)
    Note right of ASRH: Executes Tool synchronously or concurrently
    ASRH->>SCM: chat(with ToolExecutionResultMessage)
    SCM->>ASRH: onPartialResponse(text)
    ASRH->>App: onPartialResponse(text)
    SCM->>ASRH: onCompleteResponse(finalChatResponse)
```
The `ToolExecutionRequestUtil` class provides utilities for parsing tool arguments from JSON strings, including handling trailing commas and escaped quotes, which is crucial for robust partial tool call streaming [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolExecutionRequestUtil.java:51-61]().

Sources: [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolExecutionRequestUtil.java:51-61](), [langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/common/AzureOpenAiStreamingChatModelIT.java:108-117](), [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/OpenAiOfficialStreamingChatModelIT.java:84-91]()

---

## Key Classes and Interfaces

| Class/Interface | Role | Source |
|-----------------|------|--------|
| `StreamingChatModel` | Main interface for streaming LLM interactions. | [langchain4j-core/src/main/java/dev/langchain4j/model/chat/StreamingChatModel.java:35]() |
| `StreamingChatResponseHandler` | Callback interface for streaming events. | [langchain4j-core/src/main/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandler.java:12]() |
| `OpenAiStreamingResponseBuilder` | Internal accumulator for OpenAI-style streaming chunks. | |
| `AbstractStreamingChatModelIT` | Base integration test ensuring consistent behavior across providers. | [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractStreamingChatModelIT.java:49]() |
| `AiServiceStreamingEventPublisher` | Reactive stream publisher for AI Service events. | [langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingEventPublisher.java:70]() |

### Error Handling
If a user-provided callback throws an exception during streaming (e.g., in `onPartialResponse`), the framework catches it and propagates it through the `onError` callback and the `ChatModelListener` if configured [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractStreamingChatModelIT.java:108-153]().

Sources: [langchain4j-core/src/main/java/dev/langchain4j/model/chat/StreamingChatModel.java](), [langchain4j-core/src/main/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandler.java](), [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractStreamingChatModelIT.java](), [langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingEventPublisher.java:70]()

---

# Page: Structured Outputs and JSON Schema

# Structured Outputs and JSON Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/integrations/language-models/index.md](docs/docs/integrations/language-models/index.md)
- [docs/docs/tutorials/structured-outputs.md](docs/docs/tutorials/structured-outputs.md)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonSchemaElementUtils.java](langchain4j-core/src/main/java/dev/langchain4j/internal/JsonSchemaElementUtils.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/PolymorphicTypes.java](langchain4j-core/src/main/java/dev/langchain4j/internal/PolymorphicTypes.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/chat/ChatRequestOptions.java](langchain4j-core/src/main/java/dev/langchain4j/model/chat/ChatRequestOptions.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/ChatRequest.java](langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/ChatRequest.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonAnyOfSchema.java](langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonAnyOfSchema.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonArraySchema.java](langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonArraySchema.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonBooleanSchema.java](langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonBooleanSchema.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonEnumSchema.java](langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonEnumSchema.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonIntegerSchema.java](langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonIntegerSchema.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonNullSchema.java](langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonNullSchema.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonNumberSchema.java](langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonNumberSchema.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonObjectSchema.java](langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonObjectSchema.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonReferenceSchema.java](langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonReferenceSchema.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonSchemaElement.java](langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonSchemaElement.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonStringSchema.java](langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonStringSchema.java)
- [langchain4j-core/src/test/java/dev/langchain4j/internal/JsonSchemaElementUtilsTest.java](langchain4j-core/src/test/java/dev/langchain4j/internal/JsonSchemaElementUtilsTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/ChatModelListenerTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/ChatModelListenerTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/ChatRequestOptionsTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/ChatRequestOptionsTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/StreamingChatModelListenerTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/StreamingChatModelListenerTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/request/json/JsonNullSchemaTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/request/json/JsonNullSchemaTest.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiChatModelWithJsonSchemaIT.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiChatModelWithJsonSchemaIT.java)
- [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/SchemaHelper.java](langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/SchemaHelper.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/SchemaHelperTest.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/SchemaHelperTest.java)
- [langchain4j/src/main/java/dev/langchain4j/service/output/EnumCollectionOutputParser.java](langchain4j/src/main/java/dev/langchain4j/service/output/EnumCollectionOutputParser.java)
- [langchain4j/src/main/java/dev/langchain4j/service/output/EnumOutputParser.java](langchain4j/src/main/java/dev/langchain4j/service/output/EnumOutputParser.java)
- [langchain4j/src/main/java/dev/langchain4j/service/output/PojoCollectionOutputParser.java](langchain4j/src/main/java/dev/langchain4j/service/output/PojoCollectionOutputParser.java)
- [langchain4j/src/main/java/dev/langchain4j/service/output/PojoOutputParser.java](langchain4j/src/main/java/dev/langchain4j/service/output/PojoOutputParser.java)
- [langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesWithToolSearchToolIT.java](langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesWithToolSearchToolIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/output/EnumOutputParserTest.java](langchain4j/src/test/java/dev/langchain4j/service/output/EnumOutputParserTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/output/PojoOutputParserTest.java](langchain4j/src/test/java/dev/langchain4j/service/output/PojoOutputParserTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/output/PolymorphicOutputParserTest.java](langchain4j/src/test/java/dev/langchain4j/service/output/PolymorphicOutputParserTest.java)

</details>



This page documents LangChain4j's structured output capabilities, which enable LLMs to generate responses that conform to predefined JSON schemas. This ensures type-safe extraction of data from unstructured text and reliable integration with downstream systems.

## Overview

LangChain4j supports three approaches to structured outputs, listed from most to least reliable:

1.  **JSON Schema**: Provider-native support for strict schema validation (Amazon Bedrock, Azure OpenAI, Google AI Gemini, Mistral AI, Ollama, OpenAI, and watsonx.ai) [docs/docs/tutorials/structured-outputs.md:37-39]().
2.  **JSON Mode + Prompting**: Force JSON output via provider API with schema instructions in the prompt.
3.  **Prompting Only**: Schema instructions appended to user message (fallback for models without native JSON support).

The JSON Schema approach provides the strongest guarantees because the schema is sent as a dedicated parameter in the provider's API request, rather than being part of the natural language prompt [docs/docs/tutorials/structured-outputs.md:43-46]().

**Sources**: [docs/docs/tutorials/structured-outputs.md:29-46](), [docs/docs/integrations/language-models/index.md:7-16]()

## Core Architecture

The structured outputs system centers around the `ResponseFormat` and `JsonSchema` abstractions. In AI Services, the `PojoOutputParser` handles the transition from Java types to JSON schemas and back to objects [langchain4j/src/main/java/dev/langchain4j/service/output/PojoOutputParser.java:35-40]().

### Natural Language to Code Entity Space

The following diagram illustrates how high-level Java types and AI Service definitions are transformed into JSON Schema structures for LLM consumption.

```mermaid
graph TB
    subgraph "Java Entity Space"
        POJO["Java POJO / Record"]
        AIS["AI Service Interface"]
        RET["Method Return Type"]
    end
    
    subgraph "Internal Processing"
        POP["PojoOutputParser"]
        JSEU["JsonSchemaElementUtils"]
    end
    
    subgraph "JSON Schema Space"
        JS["JsonSchema"]
        RE["rootElement (JsonSchemaElement)"]
        OBJ["JsonObjectSchema"]
        ARR["JsonArraySchema"]
        ENUM["JsonEnumSchema"]
        ANY["JsonAnyOfSchema"]
        REF["JsonReferenceSchema"]
    end

    AIS -->|defines| RET
    RET -->|analyzed by| POP
    POP -->|uses| JSEU
    JSEU -->|generates| JS
    JS --> RE
    RE --> OBJ
    RE --> ARR
    RE --> ENUM
    RE --> ANY
    RE --> REF
```

**Sources**: [langchain4j/src/main/java/dev/langchain4j/service/output/PojoOutputParser.java:69-77](), [dev/langchain4j/internal/JsonSchemaElementUtils.java:44-46](), [docs/docs/tutorials/structured-outputs.md:48-50]()

## ResponseFormat and JsonSchema API

The `ResponseFormat` class (used within `ChatRequest`) specifies the desired output format type and optional JSON schema [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/ChatRequest.java:105-107]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `type` | `ResponseFormatType` | `TEXT` (default) or `JSON` [docs/docs/tutorials/structured-outputs.md:57](). |
| `jsonSchema` | `JsonSchema` | Optional schema specification [docs/docs/tutorials/structured-outputs.md:58](). |

The `JsonSchema` class contains:

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `String` | Schema name (required by OpenAI) [docs/docs/tutorials/structured-outputs.md:59](). |
| `rootElement` | `JsonSchemaElement` | Root element defining the structure [docs/docs/tutorials/structured-outputs.md:60](). |

**Sources**: [docs/docs/tutorials/structured-outputs.md:55-68](), [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/ChatRequest.java:15-33]()

## JsonSchemaElement Type Hierarchy

LangChain4j provides a type-safe hierarchy for building JSON schemas programmatically via the `JsonSchemaElement` interface.

```mermaid
graph TB
    subgraph "Schema Elements"
        JSE["JsonSchemaElement (Interface)"]
        
        OBJ["JsonObjectSchema<br/>properties: Map&lt;String, JsonSchemaElement&gt;<br/>required: List&lt;String&gt;"]
        STR["JsonStringSchema"]
        INT["JsonIntegerSchema"]
        NUM["JsonNumberSchema"]
        BOOL["JsonBooleanSchema"]
        ENUM["JsonEnumSchema<br/>enumValues: List&lt;String&gt;"]
        ARR["JsonArraySchema<br/>items: JsonSchemaElement"]
        REF["JsonReferenceSchema<br/>reference: String"]
        ANY["JsonAnyOfSchema<br/>anyOf: List&lt;JsonSchemaElement&gt;"]
        NULL["JsonNullSchema"]
        RAW["JsonRawSchema"]
    end

    JSE <|-- OBJ
    JSE <|-- STR
    JSE <|-- INT
    JSE <|-- NUM
    JSE <|-- BOOL
    JSE <|-- ENUM
    JSE <|-- ARR
    JSE <|-- REF
    JSE <|-- ANY
    JSE <|-- NULL
    JSE <|-- RAW

    OBJ o-- JSE : "contains properties"
    ARR o-- JSE : "contains items"
    ANY o-- JSE : "contains options"
```

**Sources**: [docs/docs/tutorials/structured-outputs.md:145-157](), [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonObjectSchema.java:9-16](), [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/json/JsonAnyOfSchema.java:11-15]()

## Automatic Schema Generation from POJOs

The framework can automatically generate `JsonSchema` from Java classes (POJOs/Records). This is primarily handled within the AI Service layer by the `PojoOutputParser` which uses `JsonSchemaElementUtils` [langchain4j/src/main/java/dev/langchain4j/service/output/PojoOutputParser.java:69-77]().

The `JsonSchemaElementUtils.jsonSchemaElementFrom(Class<?> clazz)` method is the entry point for this generation [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonSchemaElementUtils.java:44-46]().

### Mapping Logic
- **Objects**: Mapped to `JsonObjectSchema` [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonSchemaElementUtils.java:102]().
- **Strings**: Mapped to `JsonStringSchema` [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonSchemaElementUtils.java:54-57]().
- **Integers**: Mapped to `JsonIntegerSchema` [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonSchemaElementUtils.java:60-61]().
- **Numbers (float, double, BigDecimal)**: Mapped to `JsonNumberSchema` [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonSchemaElementUtils.java:64-65]().
- **Booleans**: Mapped to `JsonBooleanSchema` [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonSchemaElementUtils.java:68-69]().
- **Enums**: Mapped to `JsonEnumSchema` [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonSchemaElementUtils.java:72-78]().
- **Arrays and Collections**: Mapped to `JsonArraySchema` [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonSchemaElementUtils.java:81-95]().
- **Recursion**: Supported via `JsonReferenceSchema` when a class is visited multiple times during schema generation [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonSchemaElementUtils.java:113-115]().
- **Polymorphism**: Supported via `JsonAnyOfSchema` for types annotated with Jackson's `@JsonTypeInfo` [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonSchemaElementUtils.java:98-99]().

**Sources**: [docs/docs/tutorials/structured-outputs.md:145-157](), [langchain4j/src/main/java/dev/langchain4j/service/output/PojoOutputParser.java:69-77](), [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonSchemaElementUtils.java:44-102]()

## Automatic Deserialization

When an LLM responds with JSON, the `PojoOutputParser` parses the text back into Java objects using Jackson's `ObjectMapper` [langchain4j/src/main/java/dev/langchain4j/service/output/PojoOutputParser.java:50-62]().

### Data Flow for Response Parsing

```mermaid
graph LR
    subgraph "LLM Response"
        RESP["ChatResponse"]
        TEXT["AI Message Text (JSON)"]
    end

    subgraph "Parsing Logic"
        POP["PojoOutputParser"]
        JPU["JsonParsingUtils"]
        JSON["dev.langchain4j.internal.Json"]
        OM["com.fasterxml.jackson.databind.ObjectMapper"]
    end

    subgraph "Result"
        OBJ["Java Object Instance"]
    end

    RESP --> TEXT
    TEXT --> POP
    POP --> JPU
    JPU --> JSON
    JSON --> OM
    OM --> OBJ
```

**Sources**: [langchain4j/src/main/java/dev/langchain4j/service/output/PojoOutputParser.java:43-65](), [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonParsingUtils.java:15-27]()

### Robust Parsing with `JsonParsingUtils`
The `JsonParsingUtils` provides logic to extract JSON from a response even if it contains additional conversational text (markdown blocks, preamble). It attempts to find the largest valid JSON structure (starting with `{` or `[`) within the text [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonParsingUtils.java:28-49]().

**Sources**: [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonParsingUtils.java:15-49]()

## Provider Support and Validation

### Native JSON Schema Support
Providers like OpenAI, Azure OpenAI, and Gemini support a "Strict" mode. When enabled (e.g., `strictJsonSchema(true)` in `OpenAiChatModel`), the LLM is constrained to follow the schema exactly [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiChatModelWithJsonSchemaIT.java:47]().

| Provider | Feature | Note |
| :--- | :--- | :--- |
| **OpenAI / Azure** | `strictJsonSchema` | Requires `additionalProperties(false)` and all fields to be `required` [docs/docs/tutorials/structured-outputs.md:141-143](). |
| **Gemini** | Root Elements | Allows `JsonEnumSchema` and `JsonArraySchema` as root elements [docs/docs/tutorials/structured-outputs.md:142](). |
| **Bedrock / Mistral / Ollama** | `JsonRawSchema` | Allows passing a raw JSON string as the schema [docs/docs/tutorials/structured-outputs.md:141](). |

**Sources**: [docs/docs/tutorials/structured-outputs.md:37-41](), [docs/docs/tutorials/structured-outputs.md:138-143](), [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiChatModelWithJsonSchemaIT.java:43-50]()

---

# Page: RAG (Retrieval Augmented Generation)

# RAG (Retrieval Augmented Generation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tutorials/customizable-http-client.md](docs/docs/tutorials/customizable-http-client.md)
- [docs/docs/tutorials/non-blocking.md](docs/docs/tutorials/non-blocking.md)
- [document-parsers/langchain4j-document-parser-apache-tika/pom.xml](document-parsers/langchain4j-document-parser-apache-tika/pom.xml)
- [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/Document.java](langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/Document.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/DocumentTest.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/DocumentTest.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AwsDocumentConverter.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AwsDocumentConverter.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/AwsDocumentConverterTest.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/AwsDocumentConverterTest.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/document/DefaultDocument.java](langchain4j-core/src/main/java/dev/langchain4j/data/document/DefaultDocument.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/DefaultExecutorProvider.java](langchain4j-core/src/main/java/dev/langchain4j/internal/DefaultExecutorProvider.java)
- [langchain4j-core/src/main/java/dev/langchain4j/invocation/CapturedContextSupport.java](langchain4j-core/src/main/java/dev/langchain4j/invocation/CapturedContextSupport.java)
- [langchain4j-core/src/main/java/dev/langchain4j/invocation/DefaultInvocationContext.java](langchain4j-core/src/main/java/dev/langchain4j/invocation/DefaultInvocationContext.java)
- [langchain4j-core/src/main/java/dev/langchain4j/invocation/InvocationContext.java](langchain4j-core/src/main/java/dev/langchain4j/invocation/InvocationContext.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/LambdaStreamingResponseHandler.java](langchain4j-core/src/main/java/dev/langchain4j/model/LambdaStreamingResponseHandler.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/input/Prompt.java](langchain4j-core/src/main/java/dev/langchain4j/model/input/Prompt.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/AugmentationResult.java](langchain4j-core/src/main/java/dev/langchain4j/rag/AugmentationResult.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/DefaultRetrievalAugmentor.java](langchain4j-core/src/main/java/dev/langchain4j/rag/DefaultRetrievalAugmentor.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/content/Content.java](langchain4j-core/src/main/java/dev/langchain4j/rag/content/Content.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/content/ContentMetadata.java](langchain4j-core/src/main/java/dev/langchain4j/rag/content/ContentMetadata.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/content/DefaultContent.java](langchain4j-core/src/main/java/dev/langchain4j/rag/content/DefaultContent.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/content/aggregator/ReRankingContentAggregator.java](langchain4j-core/src/main/java/dev/langchain4j/rag/content/aggregator/ReRankingContentAggregator.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/content/injector/DefaultContentInjector.java](langchain4j-core/src/main/java/dev/langchain4j/rag/content/injector/DefaultContentInjector.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/content/retriever/EmbeddingStoreContentRetriever.java](langchain4j-core/src/main/java/dev/langchain4j/rag/content/retriever/EmbeddingStoreContentRetriever.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/query/Metadata.java](langchain4j-core/src/main/java/dev/langchain4j/rag/query/Metadata.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/query/router/LanguageModelQueryRouter.java](langchain4j-core/src/main/java/dev/langchain4j/rag/query/router/LanguageModelQueryRouter.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/query/transformer/CompressingQueryTransformer.java](langchain4j-core/src/main/java/dev/langchain4j/rag/query/transformer/CompressingQueryTransformer.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/query/transformer/ExpandingQueryTransformer.java](langchain4j-core/src/main/java/dev/langchain4j/rag/query/transformer/ExpandingQueryTransformer.java)
- [langchain4j-core/src/main/java/dev/langchain4j/spi/CapturedContext.java](langchain4j-core/src/main/java/dev/langchain4j/spi/CapturedContext.java)
- [langchain4j-core/src/main/java/dev/langchain4j/spi/ExecutorProvider.java](langchain4j-core/src/main/java/dev/langchain4j/spi/ExecutorProvider.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/document/DocumentTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/document/DocumentTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/invocation/CapturedContextSupportTest.java](langchain4j-core/src/test/java/dev/langchain4j/invocation/CapturedContextSupportTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/LambdaStreamingResponseHandlerTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/LambdaStreamingResponseHandlerTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/request/ChatRequestTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/request/ChatRequestTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/input/PromptTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/input/PromptTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/moderation/mock/ModerationModelMock.java](langchain4j-core/src/test/java/dev/langchain4j/model/moderation/mock/ModerationModelMock.java)
- [langchain4j-core/src/test/java/dev/langchain4j/rag/DefaultRetrievalAugmentorTest.java](langchain4j-core/src/test/java/dev/langchain4j/rag/DefaultRetrievalAugmentorTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/rag/content/ContentTest.java](langchain4j-core/src/test/java/dev/langchain4j/rag/content/ContentTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/rag/content/aggregator/DefaultContentAggregatorTest.java](langchain4j-core/src/test/java/dev/langchain4j/rag/content/aggregator/DefaultContentAggregatorTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/rag/content/aggregator/ReRankingContentAggregatorTest.java](langchain4j-core/src/test/java/dev/langchain4j/rag/content/aggregator/ReRankingContentAggregatorTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/rag/content/injector/DefaultContentInjectorTest.java](langchain4j-core/src/test/java/dev/langchain4j/rag/content/injector/DefaultContentInjectorTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/rag/query/router/LanguageModelQueryRouterTest.java](langchain4j-core/src/test/java/dev/langchain4j/rag/query/router/LanguageModelQueryRouterTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/rag/query/transformer/CompressingQueryTransformerTest.java](langchain4j-core/src/test/java/dev/langchain4j/rag/query/transformer/CompressingQueryTransformerTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/rag/query/transformer/ExpandingQueryTransformerTest.java](langchain4j-core/src/test/java/dev/langchain4j/rag/query/transformer/ExpandingQueryTransformerTest.java)
- [langchain4j-easy-rag/pom.xml](langchain4j-easy-rag/pom.xml)
- [langchain4j-tablestore/pom.xml](langchain4j-tablestore/pom.xml)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByCharacterSplitter.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByCharacterSplitter.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByLineSplitter.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByLineSplitter.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByParagraphSplitter.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByParagraphSplitter.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByRegexSplitter.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByRegexSplitter.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentBySentenceSplitter.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentBySentenceSplitter.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByWordSplitter.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByWordSplitter.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentSplitters.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentSplitters.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/HierarchicalDocumentSplitter.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/HierarchicalDocumentSplitter.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/SegmentBuilder.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/SegmentBuilder.java)
- [langchain4j/src/main/java/dev/langchain4j/service/Result.java](langchain4j/src/main/java/dev/langchain4j/service/Result.java)
- [langchain4j/src/main/resources/opennlp/opennlp-en-ud-ewt-sentence-1.2-2.5.0.bin](langchain4j/src/main/resources/opennlp/opennlp-en-ud-ewt-sentence-1.2-2.5.0.bin)
- [langchain4j/src/test/java/dev/langchain4j/data/document/splitter/DocumentByParagraphSplitterTest.java](langchain4j/src/test/java/dev/langchain4j/data/document/splitter/DocumentByParagraphSplitterTest.java)
- [langchain4j/src/test/java/dev/langchain4j/data/document/splitter/DocumentByRegexSplitterTest.java](langchain4j/src/test/java/dev/langchain4j/data/document/splitter/DocumentByRegexSplitterTest.java)
- [langchain4j/src/test/java/dev/langchain4j/data/document/splitter/DocumentBySentenceSplitterTest.java](langchain4j/src/test/java/dev/langchain4j/data/document/splitter/DocumentBySentenceSplitterTest.java)
- [langchain4j/src/test/java/dev/langchain4j/data/document/splitter/HierarchicalDocumentSplitterTest.java](langchain4j/src/test/java/dev/langchain4j/data/document/splitter/HierarchicalDocumentSplitterTest.java)
- [langchain4j/src/test/java/dev/langchain4j/data/document/splitter/SegmentBuilderTest.java](langchain4j/src/test/java/dev/langchain4j/data/document/splitter/SegmentBuilderTest.java)
- [langchain4j/src/test/java/dev/langchain4j/rag/query/transformer/CompressingQueryTransformerIT.java](langchain4j/src/test/java/dev/langchain4j/rag/query/transformer/CompressingQueryTransformerIT.java)
- [langchain4j/src/test/java/dev/langchain4j/rag/query/transformer/ExpandingQueryTransformerIT.java](langchain4j/src/test/java/dev/langchain4j/rag/query/transformer/ExpandingQueryTransformerIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithRagIT.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithRagIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/common/AbstractAiServiceIT.java](langchain4j/src/test/java/dev/langchain4j/service/common/AbstractAiServiceIT.java)

</details>



This document describes the Retrieval Augmented Generation (RAG) architecture in LangChain4j, which enables AI Services to retrieve relevant information from external knowledge sources and inject it into LLM prompts to improve response accuracy and relevance.

---

## Purpose and Scope

RAG addresses the limitation that LLMs only have knowledge from their training data by dynamically retrieving relevant information at query time. This document covers:

- Core RAG abstractions (`RetrievalAugmentor`, `ContentRetriever`)
- Integration with AI Services and the `Result<T>` pattern
- Document ingestion pipeline (loaders, parsers, splitters)
- Embedding store integration for semantic search
- Query-time augmentation flow (transformation, routing, aggregation, injection)
- The "Easy RAG" module for rapid prototyping

---

## Architecture Overview

LangChain4j divides the RAG process into two distinct stages: **Indexing** (offline/ingestion) and **Retrieval** (online/query-time) [docs/docs/tutorials/rag.md:41-42]().

### High-Level Data Flow

```mermaid
graph TB
    subgraph "Indexing_Stage_(Ingestion)"
        DOC["Document<br/>(FileSystem/S3/etc)"]
        PARSE["DocumentParser<br/>(Tika/Text/etc)"]
        SPLIT["DocumentSplitter<br/>(Chunking)"]
        EMBED_ING["EmbeddingModel"]
        STORE["EmbeddingStore<br/>(Vector_DB)"]
        
        DOC --> PARSE --> SPLIT --> EMBED_ING --> STORE
    end

    subgraph "Retrieval_Stage_(Augmentation)"
        USER["User_Query"]
        RA["RetrievalAugmentor<br/>(DefaultRetrievalAugmentor)"]
        CR["ContentRetriever<br/>(EmbeddingStoreContentRetriever)"]
        EMBED_RET["EmbeddingModel"]
        
        USER --> RA
        RA --> CR
        CR --> EMBED_RET
        EMBED_RET --> STORE
        STORE -->|"Relevant_Segments"| RA
        RA -->|"Augmented_Prompt"| LLM["ChatModel"]
    end
```
**RAG Stages Overview**

Sources: [docs/docs/tutorials/rag.md:59-73](), [langchain4j-core/src/main/java/dev/langchain4j/rag/DefaultRetrievalAugmentor.java:71-84](), [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithRagIT.java:97-109]()

---

## Core Abstractions

### Key Interfaces

| Component | Interface | Purpose |
|-----------|-----------|---------|
| **Orchestrator** | `RetrievalAugmentor` | Coordinates the entire retrieval and injection process [langchain4j-core/src/main/java/dev/langchain4j/rag/DefaultRetrievalAugmentor.java:108]() |
| **Retriever** | `ContentRetriever` | Fetches relevant `Content` based on a `Query` [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithRagIT.java:45]() |
| **Transformer** | `QueryTransformer` | Modifies the query (e.g., expansion, compression) [langchain4j-core/src/main/java/dev/langchain4j/rag/query/transformer/QueryTransformer.java:15]() |
| **Router** | `QueryRouter` | Directs queries to specific retrievers [langchain4j-core/src/main/java/dev/langchain4j/rag/query/router/QueryRouter.java:13]() |
| **Aggregator** | `ContentAggregator` | Fuses results from multiple retrievers [langchain4j-core/src/main/java/dev/langchain4j/rag/content/aggregator/ContentAggregator.java:6]() |
| **Injector** | `ContentInjector` | Merges retrieved content into the `UserMessage` [langchain4j-core/src/main/java/dev/langchain4j/rag/content/injector/ContentInjector.java:8]() |

Sources: [langchain4j-core/src/main/java/dev/langchain4j/rag/DefaultRetrievalAugmentor.java:55-62]()

---

## Indexing: Document Ingestion

The ingestion pipeline converts unstructured data into searchable vectors.

### 1. Loading and Parsing
`DocumentLoader` (e.g., `FileSystemDocumentLoader`) fetches raw data [docs/docs/tutorials/rag.md:114](), while `DocumentParser` extracts text. LangChain4j provides specific parsers for various file formats, notably the `ApacheTikaDocumentParser` which supports a wide variety of types [docs/docs/tutorials/rag.md:124]().

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        FSDL["FileSystemDocumentLoader"]
        TDP["TextDocumentParser"]
        ATP["ApacheTikaDocumentParser"]
    end
    
    subgraph "Natural_Language_Space"
        FILE["File_on_Disk"]
        TXT["Plain_Text"]
        PDF["PDF/Office_Doc"]
    end

    FILE --> FSDL
    FSDL --> TDP
    FSDL --> ATP
    TDP --> TXT
    ATP --> PDF
```
**Document Loading & Parsing**

Sources: [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithRagIT.java:4](), [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithRagIT.java:24](), [document-parsers/langchain4j-document-parser-apache-tika/pom.xml:14](), [docs/docs/tutorials/rag.md:121-125]()

### 2. Splitting (Chunking)
`DocumentSplitter` breaks large `Document` objects into smaller `TextSegment` objects [langchain4j-core/src/main/java/dev/langchain4j/data/segment/TextSegment.java:10](). This is critical for staying within LLM context limits and improving search precision.

LangChain4j offers several `DocumentSplitter` implementations:
- `DocumentSplitters.recursive(...)`: A common choice for hierarchical splitting [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithRagIT.java:25]().
- `DocumentBySentenceSplitter`: Splits documents into sentences [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentBySentenceSplitter.java:10]().
- `DocumentByParagraphSplitter`: Splits documents into paragraphs [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByParagraphSplitter.java:10]().
- `HierarchicalDocumentSplitter`: Splits documents hierarchically, maintaining context [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/HierarchicalDocumentSplitter.java:10]().

Metadata from the parent `Document` is typically copied to each `TextSegment` during splitting [langchain4j-core/src/main/java/dev/langchain4j/data/document/Document.java:44-50]().

Sources: [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithRagIT.java:25](), [langchain4j-core/src/main/java/dev/langchain4j/data/document/Document.java:44-50](), [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentBySentenceSplitter.java:10](), [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByParagraphSplitter.java:10](), [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/HierarchicalDocumentSplitter.java:10]()

### 3. Embedding and Storage
The `EmbeddingStoreIngestor` orchestrates the final step:
1. It splits the `Document` into segments [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStoreIngestor.java]().
2. It calls an `EmbeddingModel` to generate vectors for each segment.
3. It stores vectors and segments in an `EmbeddingStore` (e.g., `InMemoryEmbeddingStore`, `TableStoreEmbeddingStore`) [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithRagIT.java:54](), [langchain4j-tablestore/pom.xml:12]().

Sources: [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStoreIngestor.java](), [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithRagIT.java:54](), [langchain4j-tablestore/pom.xml:12]()

---

## Retrieval: Query-Time Augmentation

When a user query arrives, `DefaultRetrievalAugmentor` executes the following flow [langchain4j-core/src/main/java/dev/langchain4j/rag/DefaultRetrievalAugmentor.java:137-158]():

```mermaid
graph TD
    A[User Query] --> B{QueryTransformer};
    B --> C{QueryRouter};
    C --> D[ContentRetriever(s)];
    D --> E{ContentAggregator};
    E --> F{ContentInjector};
    F --> G[Augmented User Message to LLM];
```
**Retrieval Augmentation Flow**

Sources: [langchain4j-core/src/main/java/dev/langchain4j/rag/DefaultRetrievalAugmentor.java:137-158]()

### 1. Query Transformation
The original `UserMessage` is converted into a `Query` object [langchain4j-core/src/main/java/dev/langchain4j/rag/DefaultRetrievalAugmentor.java:146](). A `QueryTransformer` can modify this query:
- `ExpandingQueryTransformer`: Expands the query into multiple queries to improve recall [langchain4j-core/src/main/java/dev/langchain4j/rag/query/transformer/ExpandingQueryTransformer.java:20]().
- `CompressingQueryTransformer`: Compresses the query, often using conversation history, to make it more concise [langchain4j-core/src/main/java/dev/langchain4j/rag/query/transformer/CompressingQueryTransformer.java:25]().

Sources: [langchain4j-core/src/main/java/dev/langchain4j/rag/DefaultRetrievalAugmentor.java:146](), [langchain4j-core/src/main/java/dev/langchain4j/rag/query/transformer/ExpandingQueryTransformer.java:20](), [langchain4j-core/src/main/java/dev/langchain4j/rag/query/transformer/CompressingQueryTransformer.java:25]()

### 2. Routing and Retrieval
The `QueryRouter` decides which `ContentRetriever` should handle the query. For example, `LanguageModelQueryRouter` can use an LLM to route queries to domain-specific stores based on the query's content [langchain4j-core/src/main/java/dev/langchain4j/rag/query/router/LanguageModelQueryRouter.java:48]().

The `EmbeddingStoreContentRetriever` performs the actual search:
- It embeds the query using an `EmbeddingModel` [langchain4j-core/src/main/java/dev/langchain4j/rag/content/retriever/EmbeddingStoreContentRetriever.java:169]().
- It calls `EmbeddingStore.search()` with an `EmbeddingSearchRequest` [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingSearchRequest.java:14]().
- It can apply a `Filter` based on `Metadata` to narrow down search results [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/filter/MetadataFilterBuilder.java:9](), [langchain4j-core/src/main/java/dev/langchain4j/data/document/Metadata.java:34]().

Sources: [langchain4j-core/src/main/java/dev/langchain4j/rag/query/router/LanguageModelQueryRouter.java:48](), [langchain4j-core/src/main/java/dev/langchain4j/rag/content/retriever/EmbeddingStoreContentRetriever.java:169](), [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingSearchRequest.java:14](), [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/filter/MetadataFilterBuilder.java:9](), [langchain4j-core/src/main/java/dev/langchain4j/data/document/Metadata.java:34]()

### 3. Aggregation and Injection
`ContentAggregator` combines and refines the retrieved content:
- `DefaultContentAggregator`: Fuses content from multiple sources [langchain4j-core/src/test/java/dev/langchain4j/rag/content/aggregator/DefaultContentAggregatorTest.java]().
- `ReRankingContentAggregator`: Re-scores results using a `ScoringModel` (e.g., Cohere) to prioritize the most relevant content [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithRagIT.java:44](), [langchain4j-core/src/main/java/dev/langchain4j/rag/content/aggregator/ReRankingContentAggregator.java:26]().

Finally, `DefaultContentInjector` merges the text of the selected `Content` objects into the original `UserMessage` using a configurable prompt template [langchain4j-core/src/main/java/dev/langchain4j/rag/content/injector/DefaultContentInjector.java:9](), [langchain4j-core/src/main/java/dev/langchain4j/rag/content/injector/DefaultContentInjector.java:47-51]().

Sources: [langchain4j-core/src/test/java/dev/langchain4j/rag/content/aggregator/DefaultContentAggregatorTest.java](), [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithRagIT.java:44](), [langchain4j-core/src/main/java/dev/langchain4j/rag/content/aggregator/ReRankingContentAggregator.java:26](), [langchain4j-core/src/main/java/dev/langchain4j/rag/content/injector/DefaultContentInjector.java:9](), [langchain4j-core/src/main/java/dev/langchain4j/rag/content/injector/DefaultContentInjector.java:47-51]()

---

## AI Services Integration

RAG is typically integrated via `AiServices`. You can provide a `ContentRetriever` (Naive RAG) or a full `RetrievalAugmentor` (Advanced RAG) [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithRagIT.java:106-109]().

### Retrieval Invocation Flow

```mermaid
sequenceDiagram
    participant AIS as AiService_Proxy
    participant RA as RetrievalAugmentor
    participant CR as ContentRetriever
    participant LLM as ChatModel

    AIS->>RA: augment(AugmentationRequest)
    RA->>CR: retrieve(Query)
    CR-->>RA: List<Content>
    RA-->>AIS: AugmentationResult
    AIS->>LLM: chat(augmentedMessage)
    LLM-->>AIS: ChatResponse
```
**AI Service RAG Sequence**

Sources: [langchain4j-core/src/main/java/dev/langchain4j/rag/DefaultRetrievalAugmentor.java:137-158](), [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithRagIT.java:149-153]()

### Asynchronous RAG
The `RetrievalAugmentor` and `ContentRetriever` interfaces also support asynchronous operations, returning `CompletableFuture` [langchain4j-core/src/main/java/dev/langchain4j/rag/DefaultRetrievalAugmentor.java:290](), [langchain4j-core/src/main/java/dev/langchain4j/rag/content/retriever/ContentRetriever.java:20](). This allows RAG operations to be non-blocking, which is crucial for reactive applications [docs/docs/tutorials/non-blocking.md:26](). The `DefaultRetrievalAugmentor` can offload blocking stages to a shared executor for asynchronous calls [langchain4j-core/src/main/java/dev/langchain4j/rag/DefaultRetrievalAugmentor.java:140-143]().

Sources: [langchain4j-core/src/main/java/dev/langchain4j/rag/DefaultRetrievalAugmentor.java:290](), [langchain4j-core/src/main/java/dev/langchain4j/rag/content/retriever/ContentRetriever.java:20](), [docs/docs/tutorials/non-blocking.md:26](), [langchain4j-core/src/main/java/dev/langchain4j/rag/DefaultRetrievalAugmentor.java:140-143]()

### The `Result<T>` Pattern
To see which sources were used to generate an answer, return a `Result<T>` object from your AI Service interface [langchain4j/src/main/java/dev/langchain4j/service/Result.java:31](). The `Result` object provides access to the `content` (LLM response), `tokenUsage`, `sources` (retrieved `Content`s), `finishReason`, and `toolExecutions` [langchain4j/src/main/java/dev/langchain4j/service/Result.java:32-38]().

```java
interface Assistant {
    Result<String> chat(String userMessage);
}

Result<String> result = assistant.chat("...");
List<Content> sources = result.sources(); // Access retrieved segments [langchain4j/src/main/java/dev/langchain4j/service/Result.java:88]
```

Sources: [langchain4j/src/main/java/dev/langchain4j/service/Result.java:31-40](), [langchain4j/src/main/java/dev/langchain4j/service/Result.java:88]()

---

## Easy RAG Module

The `langchain4j-easy-rag` module is designed for rapid prototyping and simplifies the RAG setup [langchain4j-easy-rag/pom.xml:11](). It provides:
- Automatic document parsing via Apache Tika, included as a dependency [langchain4j-easy-rag/pom.xml:30]().
- Pre-configured in-process embedding models (e.g., `langchain4j-embeddings-bge-small-en-v15-q`) [langchain4j-easy-rag/pom.xml:91]().
- Simplified `ingest` methods that handle loading, parsing, splitting, and embedding in one call [docs/docs/tutorials/rag.md:153]().

Sources: [langchain4j-easy-rag/pom.xml:11](), [langchain4j-easy-rag/pom.xml:30](), [langchain4j-easy-rag/pom.xml:91](), [docs/docs/tutorials/rag.md:153]()

---

## Embedding Store Implementations

LangChain4j supports 30+ embedding stores [docs/docs/tutorials/rag.md:149](). Each implementation of `EmbeddingStore<TextSegment>` handles the specific vector database dialect and metadata filtering.

| Store | Key Module | Purpose |
|-------|-----------|---------|
| **Elasticsearch** | `langchain4j-elasticsearch` | Full-text and hybrid search support [docs/docs/tutorials/rag.md:35-36]() |
| **Tablestore** | `langchain4j-tablestore` | Alibaba Cloud Tablestore integration [langchain4j-tablestore/pom.xml:13]() |
| **In-Memory** | `langchain4j-core` | Efficient for testing and small datasets [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithRagIT.java:82]() |

Sources: [langchain4j-core/src/main/java/dev/langchain4j/data/document/Metadata.java:34-54](), [langchain4j-tablestore/pom.xml:12-27](), [docs/docs/tutorials/rag.md:35-37]()

---

# Page: Chat Memory and Context Management

# Chat Memory and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langchain4j-cassandra/src/main/java/dev/langchain4j/store/embedding/astradb/AstraDbEmbeddingStore.java](langchain4j-cassandra/src/main/java/dev/langchain4j/store/embedding/astradb/AstraDbEmbeddingStore.java)
- [langchain4j-cassandra/src/main/java/dev/langchain4j/store/embedding/cassandra/CassandraEmbeddingStore.java](langchain4j-cassandra/src/main/java/dev/langchain4j/store/embedding/cassandra/CassandraEmbeddingStore.java)
- [langchain4j-cassandra/src/main/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStore.java](langchain4j-cassandra/src/main/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStore.java)
- [langchain4j-cassandra/src/test/java/dev/langchain4j/store/embedding/cassandra/CassandraEmbeddingStoreIT.java](langchain4j-cassandra/src/test/java/dev/langchain4j/store/embedding/cassandra/CassandraEmbeddingStoreIT.java)
- [langchain4j-cassandra/src/test/java/dev/langchain4j/store/embedding/cassandra/CassandraEmbeddingStoreTest.java](langchain4j-cassandra/src/test/java/dev/langchain4j/store/embedding/cassandra/CassandraEmbeddingStoreTest.java)
- [langchain4j-cassandra/src/test/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStoreTest.java](langchain4j-cassandra/src/test/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStoreTest.java)
- [langchain4j-cassandra/src/test/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStoreTestSupport.java](langchain4j-cassandra/src/test/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStoreTestSupport.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/SystemMessage.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/SystemMessage.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/TextContent.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/TextContent.java)
- [langchain4j-core/src/main/java/dev/langchain4j/memory/ChatMemory.java](langchain4j-core/src/main/java/dev/langchain4j/memory/ChatMemory.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/message/SystemMessageTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/message/SystemMessageTest.java)
- [langchain4j-pgvector/src/main/java/dev/langchain4j/store/embedding/pgvector/DefaultMetadataStorageConfig.java](langchain4j-pgvector/src/main/java/dev/langchain4j/store/embedding/pgvector/DefaultMetadataStorageConfig.java)
- [langchain4j/src/main/java/dev/langchain4j/memory/chat/MessageWindowChatMemory.java](langchain4j/src/main/java/dev/langchain4j/memory/chat/MessageWindowChatMemory.java)
- [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java](langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java)
- [langchain4j/src/test/java/dev/langchain4j/internal/TestUtils.java](langchain4j/src/test/java/dev/langchain4j/internal/TestUtils.java)
- [langchain4j/src/test/java/dev/langchain4j/memory/chat/HitCountChatMemoryStore.java](langchain4j/src/test/java/dev/langchain4j/memory/chat/HitCountChatMemoryStore.java)
- [langchain4j/src/test/java/dev/langchain4j/memory/chat/MessageWindowChatMemoryTest.java](langchain4j/src/test/java/dev/langchain4j/memory/chat/MessageWindowChatMemoryTest.java)
- [langchain4j/src/test/java/dev/langchain4j/memory/chat/TokenWindowChatMemoryTest.java](langchain4j/src/test/java/dev/langchain4j/memory/chat/TokenWindowChatMemoryTest.java)

</details>



## Purpose and Scope

This document describes the chat memory system in LangChain4j, which manages conversation history and ensures that messages fit within language model context windows. Since LLMs are stateless and do not retain conversation history, the chat memory system addresses this by tracking messages across interactions and implementing sliding window strategies to manage capacity constraints.

For information about AI Services framework integration, see [AI Services Framework](#2.3). For RAG-based context augmentation, see [RAG (Retrieval Augmented Generation)](#3.5). For tool execution and function calling, see [Tools and Function Calling](#3.1).

Sources: [langchain4j-core/src/main/java/dev/langchain4j/memory/ChatMemory.java:12-14]()

---

## Chat Memory Architecture

The chat memory system is built around two core interfaces: `ChatMemory` for managing conversation state and `ChatMemoryStore` for persisting that state.

### Core Interface: ChatMemory

```mermaid
graph TB
    subgraph "dev.langchain4j.memory.ChatMemory"
        INTERFACE["ChatMemory<br/>(interface)"]
        ID["id(): Object"]
        ADD["add(ChatMessage)"]
        ADD_ASYNC["addAsync(List<ChatMessage>)"]
        SET["set(Iterable&lt;ChatMessage&gt;)"]
        SET_ASYNC["setAsync(List&lt;ChatMessage&gt;)"]
        MESSAGES["messages(): List&lt;ChatMessage&gt;"]
        MESSAGES_ASYNC["messagesAsync(): CompletableFuture&lt;List&lt;ChatMessage&gt;&gt;"]
        CLEAR["clear()"]
        CLEAR_ASYNC["clearAsync(): CompletableFuture&lt;Void&gt;"]
    end
    
    subgraph "Implementations"
        TOKEN["TokenWindowChatMemory"]
        MESSAGE["MessageWindowChatMemory"]
    end
    
    subgraph "Components"
        STORE["ChatMemoryStore"]
        ESTIMATOR["TokenCountEstimator"]
        PROVIDER["Function&lt;Object, Integer&gt;<br/>maxTokensProvider/maxMessagesProvider"]
    end
    
    INTERFACE --> ID
    INTERFACE --> ADD
    INTERFACE --> ADD_ASYNC
    INTERFACE --> SET
    INTERFACE --> SET_ASYNC
    INTERFACE --> MESSAGES
    INTERFACE --> MESSAGES_ASYNC
    INTERFACE --> CLEAR
    INTERFACE --> CLEAR_ASYNC
    
    INTERFACE -.implemented by.-> TOKEN
    INTERFACE -.implemented by.-> MESSAGE
    
    TOKEN --> STORE
    TOKEN --> ESTIMATOR
    TOKEN --> PROVIDER
    
    MESSAGE --> STORE
    MESSAGE --> PROVIDER
```

**Purpose of ChatMemory Interface**

The `ChatMemory` interface defines the contract for conversation history management. Language models do not maintain state between requests, so applications must provide the full conversation context with each interaction [langchain4j-core/src/main/java/dev/langchain4j/memory/ChatMemory.java:12-14](). The chat memory system addresses this by:

1. Tracking all messages in a conversation.
2. Managing capacity to fit within LLM context windows [langchain4j-core/src/main/java/dev/langchain4j/memory/ChatMemory.java:14-14]().
3. Implementing eviction strategies when capacity is exceeded [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:24-27]().
4. Providing persistence through the `ChatMemoryStore` abstraction [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:48-49]().

The interface includes synchronous methods like `add(ChatMessage)` [langchain4j-core/src/main/java/dev/langchain4j/memory/ChatMemory.java:26-26]() and `messages()` [langchain4j-core/src/main/java/dev/langchain4j/memory/ChatMemory.java:36-36](), as well as asynchronous counterparts such as `addAsync(List<ChatMessage>)` [langchain4j-core/src/main/java/dev/langchain4j/memory/ChatMemory.java:29-29]() and `messagesAsync()` [langchain4j-core/src/main/java/dev/langchain4j/memory/ChatMemory.java:39-39]().

Sources: [langchain4j-core/src/main/java/dev/langchain4j/memory/ChatMemory.java:1-108]()

---

## Memory Implementations

LangChain4j provides two primary implementations of `ChatMemory`, each using a different capacity measurement strategy.

### TokenWindowChatMemory

```mermaid
graph LR
    subgraph "dev.langchain4j.memory.chat.TokenWindowChatMemory"
        CONFIG["Configuration"]
        CAPACITY["maxTokensProvider:<br/>Function&lt;Object, Integer&gt;"]
        ESTIMATOR["tokenCountEstimator:<br/>TokenCountEstimator"]
        STORE["store:<br/>ChatMemoryStore"]
        KEEPFIRST["alwaysKeepSystemMessageFirst:<br/>boolean"]
    end
    
    subgraph "LogicSpace"
        MEASURE["TokenCountEstimator.estimateTokenCountInMessages()"]
        EVICT["ensureCapacity() Loop"]
        PROTECT["SystemMessage Check"]
        ORPHAN["ToolExecutionResultMessage cleanup"]
    end
    
    CONFIG --> CAPACITY
    CONFIG --> ESTIMATOR
    CONFIG --> STORE
    CONFIG --> KEEPFIRST
    
    CAPACITY --> MEASURE
    ESTIMATOR --> MEASURE
    MEASURE --> EVICT
    EVICT --> PROTECT
    EVICT --> ORPHAN
```

**Token-Based Capacity Management**

`TokenWindowChatMemory` operates as a sliding window whose size is controlled by a token count [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:23-25](). The capacity can be provided either statically at construction time or dynamically through a `maxTokensProvider` function [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:52-53]().

Key characteristics:
- **Indivisibility**: Messages are indivisible - if a message doesn't fit, it is evicted completely [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:26-26]().
- **Estimation**: Token count is estimated using a `TokenCountEstimator` [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:62-62]().
- **System Persistence**: A `SystemMessage` is always retained and never removed once added by the sliding window logic [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:35-35]().
- **Tool Integrity**: Automatically evicts orphan `ToolExecutionResultMessage`s if their parent `AiMessage` is evicted [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:42-45]().

Sources: [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:1-154](), [langchain4j/src/test/java/dev/langchain4j/memory/chat/TokenWindowChatMemoryTest.java:85-131]()

### MessageWindowChatMemory

```mermaid
graph LR
    subgraph "dev.langchain4j.memory.chat.MessageWindowChatMemory"
        CONFIG["Configuration"]
        CAPACITY["maxMessagesProvider:<br/>Function&lt;Object, Integer&gt;"]
        STORE["store:<br/>ChatMemoryStore"]
        KEEPFIRST["alwaysKeepSystemMessageFirst:<br/>boolean"]
    end
    
    subgraph "LogicSpace"
        EVICT["ensureCapacity() Loop"]
        PROTECT["SystemMessage Check"]
        ORPHAN["ToolExecutionResultMessage cleanup"]
    end
    
    CONFIG --> CAPACITY
    CONFIG --> STORE
    CONFIG --> KEEPFIRST
    
    CAPACITY --> EVICT
    EVICT --> PROTECT
    EVICT --> ORPHAN
```

**Message-Count-Based Capacity Management**

`MessageWindowChatMemory` operates as a sliding window whose size is controlled by message count [langchain4j/src/main/java/dev/langchain4j/memory/chat/MessageWindowChatMemory.java:22-24]().

Key characteristics:
- **Capacity**: Measured by the total number of messages [langchain4j/src/main/java/dev/langchain4j/memory/chat/MessageWindowChatMemory.java:115-115]().
- **Simplicity**: Each message is counted equally regardless of token size, making it ideal for fast prototyping.
- **Protection**: Protects `SystemMessage` from eviction by ensuring it is not the target of the eviction index [langchain4j/src/main/java/dev/langchain4j/memory/chat/MessageWindowChatMemory.java:33-33]().
- **Cleanup**: Handles orphaned tool result cleanup to maintain LLM provider compatibility [langchain4j/src/main/java/dev/langchain4j/memory/chat/MessageWindowChatMemory.java:41-44]().

Sources: [langchain4j/src/main/java/dev/langchain4j/memory/chat/MessageWindowChatMemory.java:1-162](), [langchain4j/src/test/java/dev/langchain4j/memory/chat/MessageWindowChatMemoryTest.java:57-82]()

---

## Message Types in Chat Memory

Chat memory operates on various message types, each serving a distinct purpose in the conversation context.

| Message Type | Purpose | Eviction Behavior |
|--------------|---------|-------------------|
| `SystemMessage` | Instructions for AI behavior | Retained; only one held at a time [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:35-36]() |
| `UserMessage` | User input | Evicted oldest-first [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:134-144]() |
| `AiMessage` | AI responses | Evicted oldest-first; triggers orphan cleanup [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:148-156]() |
| `ToolExecutionResultMessage` | Results from tool execution | Evicted if corresponding `AiMessage` is evicted [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:42-45]() |

### SystemMessage Special Handling

Both memory implementations follow strict rules for `SystemMessage`:
1. **Retention**: Once added, it cannot be removed by the sliding window eviction logic [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:35-35]().
2. **Uniqueness**: Only one `SystemMessage` is held at a time. Adding a duplicate content message results in no change [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:103-104]().
3. **Replacement**: If a new `SystemMessage` with different content is added, the previous one is removed [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:107-108]().
4. **Positioning**: Controlled by `alwaysKeepSystemMessageFirst`. If true, the system message is always at index 0 [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:113-114]().

Sources: [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:33-41](), [langchain4j/src/main/java/dev/langchain4j/memory/chat/MessageWindowChatMemory.java:31-39](), [langchain4j-core/src/main/java/dev/langchain4j/data/message/SystemMessage.java:1-176](), [langchain4j-core/src/test/java/dev/langchain4j/data/message/SystemMessageTest.java:1-157]()

---

## Sliding Window Eviction Process

Both memory implementations follow a consistent eviction algorithm when capacity is exceeded.

```mermaid
graph TB
    subgraph "dev.langchain4j.memory.chat.ChatMemory.ensureCapacity()"
        START["Add new message to list"]
        CHECK{"Current capacity<br/>&gt; max capacity?"}
        DONE["Done"]
        
        SYSTEM{"messages[0]<br/>is SystemMessage?"}
        INDEX0["messageToEvictIndex = 0"]
        INDEX1["messageToEvictIndex = 1"]
        
        EVICT["evictedMessage =<br/>messages.remove(messageToEvictIndex)"]
        
        TOOLCHECK{"evictedMessage is AiMessage<br/>with ToolExecutionRequests?"}
        ORPHANLOOP["while messages[messageToEvictIndex]<br/>is ToolExecutionResultMessage"]
        REMOVEORPHAN["messages.remove(messageToEvictIndex)"]
        
        LOOP["Loop back to capacity check"]
    end
    
    START --> CHECK
    CHECK -->|No| DONE
    CHECK -->|Yes| SYSTEM
    SYSTEM -->|Yes| INDEX1
    SYSTEM -->|No| INDEX0
    INDEX0 --> EVICT
    INDEX1 --> EVICT
    EVICT --> TOOLCHECK
    TOOLCHECK -->|Yes| ORPHANLOOP
    TOOLCHECK -->|No| LOOP
    ORPHANLOOP --> REMOVEORPHAN
    REMOVEORPHAN --> ORPHANLOOP
    ORPHANLOOP -->|Done| LOOP
    LOOP --> CHECK
```

**Token-Based Eviction Implementation**

In `TokenWindowChatMemory`, the `ensureCapacity` method tracks token counts using an estimator. If the count exceeds `maxTokens`, it enters a loop to remove the oldest non-system message and update the running token count [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:200-213]().

**Message-Based Eviction Implementation**

In `MessageWindowChatMemory`, the loop checks `messages.size()`. If it exceeds `maxMessages`, it evicts the message at `messageToEvictIndex` [langchain4j/src/main/java/dev/langchain4j/memory/chat/MessageWindowChatMemory.java:115-118]().

Sources: [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:194-225](), [langchain4j/src/main/java/dev/langchain4j/memory/chat/MessageWindowChatMemory.java:115-141]()

---

## Orphaned Tool Result Cleanup

When an `AiMessage` containing `ToolExecutionRequest`(s) is evicted, the following `ToolExecutionResultMessage`(s) become orphaned. Some LLM providers (such as OpenAI) prohibit sending orphaned tool results, so they must be automatically cleaned up [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:42-45]().

**Implementation in TokenWindowChatMemory**

```java
// From TokenWindowChatMemory.java:215-220
if (evictedMessage instanceof AiMessage aiMessage && aiMessage.hasToolExecutionRequests()) {
    while (messages.size() > messageToEvictIndex
            && messages.get(messageToEvictIndex) instanceof ToolExecutionResultMessage) {
        // Automatically evict orphan ToolExecutionResultMessage(s) if AiMessage was evicted
        ChatMessage orphanToolExecutionResultMessage = messages.remove(messageToEvictIndex);
        currentTokenCount -= estimator.estimateTokenCountInMessage(orphanToolExecutionResultMessage);
    }
}
```

Sources: [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:215-220](), [langchain4j/src/main/java/dev/langchain4j/memory/chat/MessageWindowChatMemory.java:132-140]()

---

## Persistence and Serialization

The `ChatMemoryStore` interface provides persistence for chat memory state.

### Supported Chat Memory Stores

LangChain4j supports various persistence backends through the `ChatMemoryStore` interface:

| Store Implementation | Persistence | Notes |
|----------------------|-------------|-------|
| `InMemoryChatMemoryStore` | No | Default; used for testing and prototyping |
| `AzureCosmosDBNoSqlMemoryStore` | Yes | Distributed persistence |
| `CassandraChatMemoryStore` | Yes | Highly scalable, stores messages as JSON in a `ClusteredTable` [langchain4j-cassandra/src/main/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStore.java:39-40]() |
| `HazelcastChatMemoryStore` | Yes | Open-source AP store |
| `HazelcastCPMapChatMemoryStore` | Yes | Raft-backed linearizable store (Enterprise) |
| `RedisChatMemoryStore` | Yes | Common for caching and session state |

### Serialization

`ChatMemoryStore` implementations typically serialize `ChatMessage` objects into JSON for storage. For example, `CassandraChatMemoryStore` uses `ChatMessageSerializer.messageToJson()` to store messages in a `ClusteredRecord` [langchain4j-cassandra/src/main/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStore.java:163-163](). When retrieving, `ChatMessageDeserializer.messageFromJson()` is used [langchain4j-cassandra/src/main/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStore.java:143-143]().

Sources: [langchain4j-cassandra/src/main/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStore.java:1-200](), [langchain4j-cassandra/src/test/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStoreTestSupport.java:1-90]()

---

## Context Management in Agentic Systems

In complex agentic systems, context management involves isolating conversations per user and dynamically adjusting window sizes.

### Per-User Isolation

Multi-user applications use a unique `memoryId` to differentiate conversations.
- **@MemoryId**: In AI Services, this annotation identifies the parameter representing the conversation ID.
- **ChatMemoryProvider**: Used to dynamically instantiate a `ChatMemory` for each unique ID.

### Dynamic Context Windows

Both `TokenWindowChatMemory` and `MessageWindowChatMemory` support dynamic capacity through providers:
- `maxTokensProvider`: A `Function<Object, Integer>` that returns the maximum tokens allowed for a specific `memoryId` [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:60-60]().
- `maxMessagesProvider`: A similar function for message-count-based memory [langchain4j/src/main/java/dev/langchain4j/memory/chat/MessageWindowChatMemory.java:57-57]().

Sources: [langchain4j/src/main/java/dev/langchain4j/memory/chat/TokenWindowChatMemory.java:52-64](), [langchain4j/src/main/java/dev/langchain4j/memory/chat/MessageWindowChatMemory.java:49-60]()

---

# Page: Guardrails and Content Moderation

# Guardrails and Content Moderation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/docs/tutorials/guardrails.md](docs/docs/tutorials/guardrails.md)
- [integration-tests/integration-tests-guardrails/src/test/java/dev/langchain4j/service/guardrail/InputGuardrailRewritingTests.java](integration-tests/integration-tests-guardrails/src/test/java/dev/langchain4j/service/guardrail/InputGuardrailRewritingTests.java)
- [integration-tests/integration-tests-guardrails/src/test/java/dev/langchain4j/service/guardrail/OutputGuardrailChainTests.java](integration-tests/integration-tests-guardrails/src/test/java/dev/langchain4j/service/guardrail/OutputGuardrailChainTests.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockCachePointPlacement.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockCachePointPlacement.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatModel.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatModel.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatRequestParameters.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatRequestParameters.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockGuardrailConfiguration.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockGuardrailConfiguration.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockServiceTier.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockServiceTier.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModel.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModel.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockTitanEmbeddingModel.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockTitanEmbeddingModel.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/GuardrailAssessmentSummary.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/GuardrailAssessmentSummary.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockChatModelIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockChatModelIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockChatRequestParametersTest.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockChatRequestParametersTest.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockEmbeddingIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockEmbeddingIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockGuardrailConfigurationTest.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockGuardrailConfigurationTest.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockGuardrailIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockGuardrailIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockPromptCachingIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockPromptCachingIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockStreamingGuardrailIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockStreamingGuardrailIT.java)
- [langchain4j-core/src/main/java/dev/langchain4j/guardrail/AbstractGuardrailExecutor.java](langchain4j-core/src/main/java/dev/langchain4j/guardrail/AbstractGuardrailExecutor.java)
- [langchain4j-core/src/main/java/dev/langchain4j/guardrail/Guardrail.java](langchain4j-core/src/main/java/dev/langchain4j/guardrail/Guardrail.java)
- [langchain4j-core/src/main/java/dev/langchain4j/observability/api/event/GuardrailExecutedEvent.java](langchain4j-core/src/main/java/dev/langchain4j/observability/api/event/GuardrailExecutedEvent.java)
- [langchain4j-core/src/main/java/dev/langchain4j/observability/event/DefaultGuardrailExecutedEvent.java](langchain4j-core/src/main/java/dev/langchain4j/observability/event/DefaultGuardrailExecutedEvent.java)
- [langchain4j-core/src/test/java/dev/langchain4j/guardrail/InputGuardrailExecutorTests.java](langchain4j-core/src/test/java/dev/langchain4j/guardrail/InputGuardrailExecutorTests.java)
- [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolServiceResult.java](langchain4j/src/main/java/dev/langchain4j/service/tool/ToolServiceResult.java)
- [langchain4j/src/test/java/dev/langchain4j/service/guardrail/OutputGuardrailWithoutChatMemoryTest.java](langchain4j/src/test/java/dev/langchain4j/service/guardrail/OutputGuardrailWithoutChatMemoryTest.java)

</details>



This page explains the guardrail mechanisms available in LangChain4j, covering input/output guardrails in AI Services, the `langchain4j-guardrails` module, AWS Bedrock guardrails integration, and moderation capabilities from providers like OpenAI, Watsonx, and Mistral. It also details common validation patterns.

---

## The `langchain4j-guardrails` Module

The `langchain4j-guardrails` module provides out-of-the-box implementations for common safety and validation patterns.

### MessageModeratorInputGuardrail
This guardrail uses a `ModerationModel` to check user inputs before they reach the LLM. If the content is flagged as harmful, it prevents the LLM call and throws a `ModerationException` [langchain4j-guardrails/src/main/java/dev/langchain4j/guardrails/MessageModeratorInputGuardrail.java:23-45]().

### JsonExtractorOutputGuardrail
Ensures that the LLM output contains valid JSON and optionally validates it against a schema. It is often used to prevent "hallucinated" markdown or preamble text from breaking JSON parsers [langchain4j-guardrails/src/main/java/dev/langchain4j/guardrails/JsonExtractorOutputGuardrail.java:18-35]().

### Pattern-Based Protection
The `PatternBasedPromptInjectionGuardrail` (available in the module) uses regex patterns to detect common prompt injection signatures, such as "ignore previous instructions" or "system override" attempts.

**Title: Guardrail Execution Flow in AI Services**
```mermaid
flowchart TD
    subgraph "Input Phase"
        User["User Input"] --> IG["InputGuardrail.validate()"]
        IG --> MM["MessageModeratorInputGuardrail"]
        MM --> ModModel["ModerationModel.moderate()"]
    end

    subgraph "Inference Phase"
        MM -- "Success" --> LLM["ChatModel.chat()"]
    end

    subgraph "Output Phase"
        LLM --> OG["OutputGuardrail.validate()"]
        OG --> JE["JsonExtractorOutputGuardrail"]
        JE --> Parse["JsonParsingUtils.extractAndParseJson()"]
    end

    Parse --> Final["Final POJO/Result"]
```
Sources: [langchain4j-guardrails/src/main/java/dev/langchain4j/guardrails/MessageModeratorInputGuardrail.java:23-45](), [langchain4j-guardrails/src/main/java/dev/langchain4j/guardrails/JsonExtractorOutputGuardrail.java:18-35](), [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonParsingUtils.java:15-49]()

---

## AWS Bedrock Guardrails

AWS Bedrock provides native guardrail capabilities enforced server-side. These can filter harmful content, redact PII, block topics, and filter prohibited words.

### Configuration
Bedrock guardrails are configured via `BedrockGuardrailConfiguration` [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockGuardrailConfiguration.java:15-25](). They are applied to `BedrockChatModel` or `BedrockStreamingChatModel` using `BedrockChatRequestParameters` [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatRequestParameters.java:67-69]() via the `bedrockGuardrailConfiguration()` method.

### Policy Execution and Trace
Bedrock guardrails enforce policies during the request. The results are returned in a `GuardrailAssessmentSummary` within the response metadata [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/GuardrailAssessmentSummary.java:6-13]().

1.  **Content Filters**: Threshold-based blocking (Hate, Insults, Sexual, Violence).
2.  **Sensitive Information (PII)**: Redaction or blocking of personal data.
3.  **Topic Denials**: Preventing discussion of specific defined topics.
4.  **Word Filters**: Blocking specific prohibited words or phrases.

**Title: Bedrock Guardrail Component Relationships**
```mermaid
classDiagram
    class BedrockChatRequestParameters {
        +BedrockGuardrailConfiguration bedrockGuardrailConfiguration()
        +BedrockCachePointPlacement cachePointPlacement()
    }
    class BedrockChatModel {
        +doChat(ChatRequest) ChatResponse
        -buildConverseRequest(ChatRequest) ConverseRequest
    }
    class BedrockChatResponseMetadata {
        +GuardrailAssessmentSummary guardrailAssessmentSummary
    }
    class GuardrailAssessmentSummary {
        +List~GuardrailAssessment~ inputAssessments
        +List~GuardrailAssessment~ outputAssessments
    }

    BedrockChatModel --> BedrockChatRequestParameters : uses
    BedrockChatModel ..> BedrockChatResponseMetadata : produces
    BedrockChatResponseMetadata --> GuardrailAssessmentSummary : contains
```
Sources: [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatModel.java:49-67](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatRequestParameters.java:12-30](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/GuardrailAssessmentSummary.java:6-22]()

---

## Moderation Models

The `ModerationModel` interface is the core abstraction for content safety checks. It allows testing text, prompts, or chat messages against safety policies before or after LLM processing [langchain4j-core/src/main/java/dev/langchain4j/model/moderation/ModerationModel.java:26-33]().

### Provider Implementations

| Provider | Implementation Class | Key Capabilities |
| :--- | :--- | :--- |
| **Mistral AI** | `MistralAiModerationModel` | Checks sexual, hate, violence, criminal, self-harm, health, law, and PII. |
| **Watsonx** | `WatsonxModerationModel` | Uses configurable `BaseDetector` instances like `Pii` or `GraniteGuardian`. |
| **OpenAI** | `OpenAiModerationModel` | Standard OpenAI safety categories via the `moderations` endpoint. |

### AI Services Integration (`@Moderate`)
When a method in an AI Service is annotated with `@Moderate`, LangChain4j invokes the configured `ModerationModel`. If the content is flagged, it throws a `ModerationException` [langchain4j/src/test/java/dev/langchain4j/service/AiServicesModerationTest.java:24-39]().

---

## Technical Implementation Details

### Input and Output Guardrails in AI Services
Guardrails are a higher-level construct available only when using AI Services. They cannot be directly applied to `ChatModel` or `StreamingChatModel` instances [docs/docs/tutorials/guardrails.md:26-28]().

**Input Guardrails** are invoked before the LLM call, after any RAG operations. They implement the `InputGuardrail` interface, which has `validate` methods accepting either a `UserMessage` or an `InputGuardrailRequest` for more complex scenarios [docs/docs/tutorials/guardrails.md:70-84](). Possible outcomes include `success()`, `successWith(...)` (for rewriting), `fail(...)`, `fatal(...)`, `fatalWithRetry(...)`, and `fatalWithReprompt(...)` [docs/docs/tutorials/guardrails.md:96-99]().

**Output Guardrails** are invoked after the LLM generates a response. They implement the `OutputGuardrail` interface, with `validate` methods accepting an `AiMessage` or an `OutputGuardrailRequest` [docs/docs/tutorials/guardrails.md:260-274](). Outcomes are similar to input guardrails, but `fatalWithRetry` and `fatalWithReprompt` are not allowed after a rewrite [docs/docs/tutorials/guardrails.md:65-67]().

Guardrails can be chained, and their order matters. A rewriting guardrail can be placed anywhere in the chain, and its rewrite will be seen by subsequent guardrails and the caller [docs/docs/tutorials/guardrails.md:46-64]().

### JSON Extraction and Validation
LangChain4j uses `JsonParsingUtils` to handle LLM outputs that might be wrapped in conversational text. The `extractAndParseJson` method performs a reverse search for the outermost braces (`{}` or `[]`) to isolate the JSON block [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonParsingUtils.java:28-49]().

### Bedrock Assessment Mapping
In `AbstractBedrockChatModel`, the framework maps AWS `GuardrailTrace` and `GuardrailAssessment` into the internal `GuardrailAssessmentSummary` [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:410-435](). This allows developers to programmatically inspect which policy (CONTENT, TOPIC, SENSITIVE, WORD) was triggered. The policies are defined as static fields in `AbstractBedrockChatModel` [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:13-17]().

### Streaming Guardrails
For streaming responses, `BedrockStreamingChatModel` handles guardrail events via the `ConverseStreamResponseHandler` [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModel.java:122-123](). If a guardrail intervenes during a stream, the `FinishReason` is typically reported as `GUARDRAIL_INTERVENED` [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockStreamingGuardrailIT.java:138-145]().

Sources: [docs/docs/tutorials/guardrails.md:26-28](), [docs/docs/tutorials/guardrails.md:70-84](), [docs/docs/tutorials/guardrails.md:96-99](), [docs/docs/tutorials/guardrails.md:260-274](), [docs/docs/tutorials/guardrails.md:65-67](), [docs/docs/tutorials/guardrails.md:46-64](), [langchain4j-core/src/main/java/dev/langchain4j/internal/JsonParsingUtils.java:28-49](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:410-435](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:13-17](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModel.java:122-123](), [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockStreamingGuardrailIT.java:138-145]()

---

# Page: Observability and Metrics

# Observability and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tutorials/observability.md](docs/docs/tutorials/observability.md)
- [langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/ChromaMetadataFilterMapper.java](langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/ChromaMetadataFilterMapper.java)
- [langchain4j-chroma/src/test/java/dev/langchain4j/store/embedding/chroma/ChromaMetadataFilterMapperTest.java](langchain4j-chroma/src/test/java/dev/langchain4j/store/embedding/chroma/ChromaMetadataFilterMapperTest.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/moderation/Moderation.java](langchain4j-core/src/main/java/dev/langchain4j/model/moderation/Moderation.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/moderation/package-info.java](langchain4j-core/src/main/java/dev/langchain4j/model/moderation/package-info.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/response/ChatResponseTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/response/ChatResponseTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/embedding/mock/EmbeddingModelMock.java](langchain4j-core/src/test/java/dev/langchain4j/model/embedding/mock/EmbeddingModelMock.java)
- [langchain4j-core/src/test/java/dev/langchain4j/rag/query/router/DefaultQueryRouterTest.java](langchain4j-core/src/test/java/dev/langchain4j/rag/query/router/DefaultQueryRouterTest.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpClientBuilderLoader.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpClientBuilderLoader.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpHeaders.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpHeaders.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpMethod.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpMethod.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpRequest.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpRequest.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/SuccessfulHttpResponse.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/SuccessfulHttpResponse.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpRequestLogger.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpRequestLogger.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpResponseLogger.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpResponseLogger.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/LoggingHttpClient.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/LoggingHttpClient.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/DefaultServerSentEventParser.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/DefaultServerSentEventParser.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEvent.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEvent.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEventListener.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEventListener.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEventListenerUtils.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEventListenerUtils.java)
- [langchain4j-http-client/src/test/java/dev/langchain4j/http/client/HttpRequestTest.java](langchain4j-http-client/src/test/java/dev/langchain4j/http/client/HttpRequestTest.java)
- [langchain4j-http-client/src/test/java/dev/langchain4j/http/client/SuccessfulHttpResponseTest.java](langchain4j-http-client/src/test/java/dev/langchain4j/http/client/SuccessfulHttpResponseTest.java)
- [langchain4j-http-client/src/test/java/dev/langchain4j/http/client/log/HttpRequestLoggerMaskingTest.java](langchain4j-http-client/src/test/java/dev/langchain4j/http/client/log/HttpRequestLoggerMaskingTest.java)
- [langchain4j-http-client/src/test/java/dev/langchain4j/http/client/log/HttpRequestLoggerTest.java](langchain4j-http-client/src/test/java/dev/langchain4j/http/client/log/HttpRequestLoggerTest.java)
- [langchain4j-http-client/src/test/java/dev/langchain4j/http/client/sse/DefaultServerSentEventParserTest.java](langchain4j-http-client/src/test/java/dev/langchain4j/http/client/sse/DefaultServerSentEventParserTest.java)
- [langchain4j-micrometer-metrics/pom.xml](langchain4j-micrometer-metrics/pom.xml)
- [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiAttributes.java](langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiAttributes.java)
- [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiMetricName.java](langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiMetricName.java)
- [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiOperationName.java](langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiOperationName.java)
- [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiProviderName.java](langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiProviderName.java)
- [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiTokenType.java](langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiTokenType.java)
- [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java](langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java)
- [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsEmbeddingModelListener.java](langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsEmbeddingModelListener.java)
- [langchain4j-micrometer-metrics/src/test/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiProviderNameTest.java](langchain4j-micrometer-metrics/src/test/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiProviderNameTest.java)
- [langchain4j-micrometer-metrics/src/test/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListenerTest.java](langchain4j-micrometer-metrics/src/test/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListenerTest.java)
- [langchain4j-micrometer-metrics/src/test/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsEmbeddingModelListenerTest.java](langchain4j-micrometer-metrics/src/test/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsEmbeddingModelListenerTest.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaServerSentEventParser.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaServerSentEventParser.java)
- [langchain4j/src/main/java/dev/langchain4j/service/Moderate.java](langchain4j/src/main/java/dev/langchain4j/service/Moderate.java)
- [langchain4j/src/main/java/dev/langchain4j/service/ModerationException.java](langchain4j/src/main/java/dev/langchain4j/service/ModerationException.java)
- [langchain4j/src/main/java/dev/langchain4j/service/UserName.java](langchain4j/src/main/java/dev/langchain4j/service/UserName.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesModerationTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesModerationTest.java)

</details>



LangChain4j provides a comprehensive observability stack designed to track, monitor, and debug LLM-powered applications. This includes low-level event listeners for model interactions, high-level event tracking for AI Services, integration with Micrometer for metrics (following OpenTelemetry GenAI conventions), and flexible logging configurations.

## AI Service Observability

AI Service observability is an experimental feature that allows developers to track the full lifecycle of an `AiService` invocation [docs/docs/tutorials/observability.md:7-13](). Since a single call to an AI Service might trigger multiple LLM calls (e.g., due to tool execution or guardrails), this mechanism provides a unified way to correlate these events [docs/docs/tutorials/observability.md:13-17]().

### Event Lifecycle and Data Flow

The observability system uses an `InvocationContext` to share state and correlation IDs across events [docs/docs/tutorials/observability.md:23-25](). The `AiServiceListenerRegistrar` manages the registration and notification of these events to various listeners. The default implementation, `DefaultAiServiceListenerRegistrar`, uses a `ConcurrentHashMap` to manage listeners for different event classes and provides thread-safe event firing.

| Event Name | Description |
| :--- | :--- |
| `AiServiceStartedEvent` | Invoked when an LLM invocation has started [docs/docs/tutorials/observability.md:31-31](). |
| `AiServiceRequestIssuedEvent` | Invoked just before a request to an LLM is sent. Contains the details of the request being made. Can be invoked multiple times during a single `AiService` invocation when tools or guardrails exist [docs/docs/tutorials/observability.md:32-32](). |
| `AiServiceResponseReceivedEvent` | Invoked when a response from an LLM is received. Contains the LLM response along with the corresponding request. Can be invoked multiple times during a single `AiService` invocation when tools or guardrails exist [docs/docs/tutorials/observability.md:33-33](). |
| `AiServiceErrorEvent` | Fired when an invocation with an LLM fails. The failure could be because of network failure, `AiService` unavailability, input/output guardrails blocking the request, or many other reasons [docs/docs/tutorials/observability.md:34-34](). |
| `AiServiceCompletedEvent` | Invoked when an LLM invocation has completed successfully [docs/docs/tutorials/observability.md:35-35](). |

### AI Service Observability Architecture
The following diagram illustrates how the Natural Language request flows through Code Entities while triggering observability events via the `AiServiceListenerRegistrar`.

```mermaid
graph TD
    User["User Request"] --> AIService["AiService Proxy"]
    
    subgraph "Observability Engine"
        AIService --> StartEv["AiServiceStartedEvent"]
        Registrar["DefaultAiServiceListenerRegistrar"]
        RequestEv["AiServiceRequestIssuedEvent"]
        ResponseEv["AiServiceResponseReceivedEvent"]
        ToolEv["ToolExecutedEvent"]
    end

    AIService --> CM["ChatModel.chat()"]
    CM --> RequestEv
    CM -.-> LLM["LLM Provider"]
    LLM -.-> ResponseEv
    ResponseEv --> ToolCheck{"Tool Call?"}
    ToolCheck -- "Yes" --> ToolExec["ToolExecutor.execute()"]
    ToolExec --> ToolEv
    ToolEv --> CM
    ToolCheck -- "No" --> AIService
    AIService --> CompEv["AiServiceCompletedEvent"]
    
    StartEv --> Registrar
    RequestEv --> Registrar
    ResponseEv --> Registrar
    ToolEv --> Registrar
    
    Registrar -- "fireEvent()" --> Listeners["AiServiceListener implementations"]
```
Sources: [docs/docs/tutorials/observability.md:27-38]()

## Model Listeners

For lower-level instrumentation, LangChain4j provides the `ChatModelListener` interface. This allows capturing raw request and response data (including token counts and metadata) directly at the model implementation level.

### Chat Model Listeners
Most chat model implementations support `ChatModelListener` through their builders.
*   **OpenAI**: `OpenAiChatModel` supports listeners for tracking raw API interactions.
*   **Anthropic**: `AnthropicChatModel` and `AnthropicStreamingChatModel` integrate listeners to track interactions with models like Claude 3.5 Sonnet.
*   **Embedding Models**: Similar listener patterns exist for `EmbeddingModel` to track vectorization requests and token usage. The `MicrometerMetricsEmbeddingModelListener` is an example of such an implementation [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsEmbeddingModelListener.java:1-10]().

### Model Instrumentation Diagram
This diagram shows the relationship between the model interfaces and the listener infrastructure used for instrumentation.

```mermaid
classDiagram
    class ChatModel {
        <<interface>>
        +chat(ChatRequest) ChatResponse
    }
    class ChatModelListener {
        <<interface>>
        +onRequest(ChatModelRequestContext)
        +onResponse(ChatModelResponseContext)
        +onError(ChatModelErrorContext)
    }
    class DefaultAiServiceListenerRegistrar {
        -Map listeners
        +register(AiServiceListener)
        +fireEvent(AiServiceEvent)
    }
    class AiServiceResponseReceivedEvent {
        <<interface>>
        +request() ChatRequest
        +response() ChatResponse
    }
    
    DefaultAiServiceListenerRegistrar --> AiServiceListener : notifies
    AiServiceResponseReceivedEvent --|> AiServiceEvent : extends
    ChatModel --> ChatModelListener : calls
```
Sources: [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsEmbeddingModelListener.java:1-10]()

## Logging Configuration

LangChain4j uses SLF4J for logging, making it compatible with Logback, Log4j, and other standard Java logging backends.

### Request and Response Logging
Model implementations support explicit request/response logging through their builders. This is often configured via `.logRequests(true)` and `.logResponses(true)`. The `HttpRequestLogger` and `HttpResponseLogger` classes are responsible for formatting and logging HTTP requests and responses, respectively [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpRequestLogger.java:16-46](), [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpResponseLogger.java:16-46](). Sensitive information in headers (e.g., API keys, tokens) is automatically masked during logging [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpRequestLogger.java:23-33]().

### Framework-Specific Logging
*   **Spring Boot**: Configured via `application.properties` using `langchain4j.open-ai.chat-model.log-requests = true` and setting the logging level for `dev.langchain4j` to `DEBUG`.
*   **Quarkus**: Configured via `application.properties` using `quarkus.langchain4j.openai.chat-model.log-requests = true`.

Sources: [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpRequestLogger.java:16-46](), [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpResponseLogger.java:16-46]()

## Framework Integrations

### Micrometer and Metrics
LangChain4j provides integration with Micrometer via the `MicrometerMetricsChatModelListener` [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java:47-48](). This listener follows the OpenTelemetry (OTel) GenAI semantic conventions [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiProviderName.java:1-10]().
It captures:
*   **Token usage**: Detailed breakdown of input and output tokens using `DistributionSummary` [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java:26-29]().
*   **Operation Duration**: Measures the duration of chat operations using `Timer` for both successful and failed calls, with an `outcome` tag (SUCCESS/ERROR) and `error.type` tag [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java:31-38]().
*   **Dimensions**: Metrics are tagged with `gen_ai.system` (provider name), `gen_ai.request.model`, and `gen_ai.response.model` [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java:130-135]().

The `MicrometerMetricsChatModelListener` stores the start timestamp in the `ChatModelRequestContext` attributes and retrieves it in `onResponse` or `onError` to calculate the duration [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java:73-74](), [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java:79-80](), [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java:95-96]().

### Spring Observability
LangChain4j supports Spring's Observation API via `ObservationChatModelListener`. This allows LLM interactions to participate in Spring's broader observability ecosystem, enabling seamless distributed tracing across service boundaries.

Sources: [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java:26-38](), [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java:47-48](), [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java:73-74](), [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java:79-80](), [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java:95-96](), [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java:130-135]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/integrations/language-models/anthropic.md](docs/docs/integrations/language-models/anthropic.md)
- [docs/docs/tutorials/tools.md](docs/docs/tutorials/tools.md)
- [integration-tests/integration-tests-guardrails/src/test/java/dev/langchain4j/service/guardrail/OutputGuardrailRepromptingTests.java](integration-tests/integration-tests-guardrails/src/test/java/dev/langchain4j/service/guardrail/OutputGuardrailRepromptingTests.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModel.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModel.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModelName.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModelName.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatRequestParameters.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatRequestParameters.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModel.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModel.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/InternalAnthropicHelper.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/InternalAnthropicHelper.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicCreateMessageRequest.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicCreateMessageRequest.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/client/AnthropicClient.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/client/AnthropicClient.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/client/DefaultAnthropicClient.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/client/DefaultAnthropicClient.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java)
- [langchain4j-anthropic/src/main/resources/META-INF/native-image/dev.langchain4j/langchain4j-anthropic/reflect-config.json](langchain4j-anthropic/src/main/resources/META-INF/native-image/dev.langchain4j/langchain4j-anthropic/reflect-config.json)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelListenerIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelListenerIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelThinkingIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelThinkingIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatRequestParametersTest.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatRequestParametersTest.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicMapperTest.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicMapperTest.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicSkillsTest.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicSkillsTest.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModelIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModelIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModelListenerIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModelListenerIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModelThinkingIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModelThinkingIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/common/AnthropicAiServiceWithToolsIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/common/AnthropicAiServiceWithToolsIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/common/AnthropicChatModelIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/common/AnthropicChatModelIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/common/AnthropicStreamingChatModelIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/common/AnthropicStreamingChatModelIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockChatModelThinkingIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockChatModelThinkingIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModelThinkingIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModelThinkingIT.java)
- [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/P.java](langchain4j-core/src/main/java/dev/langchain4j/agent/tool/P.java)
- [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecifications.java](langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecifications.java)
- [langchain4j-core/src/test/java/dev/langchain4j/agent/tool/ToolSpecificationsTest.java](langchain4j-core/src/test/java/dev/langchain4j/agent/tool/ToolSpecificationsTest.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceContext.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceContext.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingResponseHandler.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingResponseHandler.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceTokenStream.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceTokenStream.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceTokenStreamParameters.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceTokenStreamParameters.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServices.java](langchain4j/src/main/java/dev/langchain4j/service/AiServices.java)
- [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java](langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java)
- [langchain4j/src/main/java/dev/langchain4j/service/SystemMessage.java](langchain4j/src/main/java/dev/langchain4j/service/SystemMessage.java)
- [langchain4j/src/main/java/dev/langchain4j/service/TokenStream.java](langchain4j/src/main/java/dev/langchain4j/service/TokenStream.java)
- [langchain4j/src/main/java/dev/langchain4j/service/UserMessage.java](langchain4j/src/main/java/dev/langchain4j/service/UserMessage.java)
- [langchain4j/src/main/java/dev/langchain4j/service/V.java](langchain4j/src/main/java/dev/langchain4j/service/V.java)
- [langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java](langchain4j/src/main/java/dev/langchain4j/service/tool/DefaultToolExecutor.java)
- [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java](langchain4j/src/main/java/dev/langchain4j/service/tool/ToolService.java)
- [langchain4j/src/test/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandlerIT.java](langchain4j/src/test/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandlerIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServiceTokenStreamTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServiceTokenStreamTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesBuilderTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesBuilderTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesIT.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesInterfaceLevelSystemMessageTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesInterfaceLevelSystemMessageTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesSystemAndUserMessageConfigsTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesSystemAndUserMessageConfigsTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesUserMessageConfigTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesUserMessageConfigTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsIT.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsWithRequiredIT.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsWithRequiredIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesIT.java](langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesWithToolsIT.java](langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesWithToolsIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/TestTokenStreamHandler.java](langchain4j/src/test/java/dev/langchain4j/service/TestTokenStreamHandler.java)
- [langchain4j/src/test/java/dev/langchain4j/service/tool/DefaultToolExecutorTest.java](langchain4j/src/test/java/dev/langchain4j/service/tool/DefaultToolExecutorTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/tool/ToolExecutorTest.java](langchain4j/src/test/java/dev/langchain4j/service/tool/ToolExecutorTest.java)

</details>



The Skills system is an experimental framework in LangChain4j designed to equip LLMs with reusable, self-contained behavioral instructions. A skill bundles a name, description, and content (instructions), along with optional resources (templates, references, or assets) and specific tool providers. This mechanism allows the LLM to load detailed instructions on demand via tools, keeping the initial context window small.

## Overview and Core Abstractions

The Skills framework implements the **Tool-based agents** integration approach from the [Agent Skills specification](https://agentskills.io/integrate-skills). It bridges the "Natural Language Space" (where the LLM understands intent) and the "Code Entity Space" (where Java methods execute logic) by exposing skills as a set of discoverable tools.

### Key Components

| Component | Description |
| :--- | :--- |
| `Skill` | Interface representing a unit of behavioral instructions, resources, and associated `ToolProvider`s [langchain4j-skills/src/main/java/dev/langchain4j/skills/Skill.java:9-25](). |
| `SkillResource` | A static asset associated with a skill that the LLM can read via the `read_skill_resource` tool. |
| `AbstractSkill` | A base implementation that handles metadata, resource validation, and tool provider construction [langchain4j-skills/src/main/java/dev/langchain4j/skills/AbstractSkill.java:23-44](). |
| `ToolProvider` | Interface used by `AiServices` to dynamically resolve which tools are available for a specific request [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProvider.java:18-28](). |
| `AiServiceTool` | A container used within the system to group a `ToolSpecification`, a `ToolExecutor`, and a `ReturnBehavior` [langchain4j/src/main/java/dev/langchain4j/service/tool/AiServiceTool.java:21-31](). |

Sources: `langchain4j-skills/src/main/java/dev/langchain4j/skills/Skill.java:9-25`(), `langchain4j-skills/src/main/java/dev/langchain4j/skills/AbstractSkill.java:23-44`(), `langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProvider.java:18-28`(), `langchain4j/src/main/java/dev/langchain4j/service/tool/AiServiceTool.java:21-31`()

## Skill Loading and Discovery

Skills are typically organized in directories where each directory represents one skill. A `SKILL.md` file with YAML front matter defines the skill's metadata.

### Loading Mechanisms
1.  **File System**: `FileSystemSkillLoader` scans subdirectories for `SKILL.md` files and loads their content into memory.
2.  **Classpath**: `ClassPathSkillLoader` resolves skill directories from the application classpath (e.g., `src/main/resources`).
3.  **Programmatic**: Using `AbstractSkill.BaseBuilder`, developers can define skills from any source at runtime [langchain4j-skills/src/main/java/dev/langchain4j/skills/AbstractSkill.java:130-186]().

**Skill Discovery and Registration**
```mermaid
graph TD
    subgraph "Storage_Layer"
        FS["File System"]
        CP["ClassPath"]
        DB["External/DB"]
    end

    subgraph "Loading_Layer"
        FSL["FileSystemSkillLoader"]
        CPL["ClassPathSkillLoader"]
        SB["AbstractSkill.BaseBuilder"]
    end

    subgraph "AI_Service_Layer"
        SK["Skills (Container)"]
        TP["ToolProvider (Dynamic)"]
        DAS["DefaultAiServices"]
    end

    FS --> FSL
    CP --> CPL
    DB --> SB
    FSL --> SK
    CPL --> SK
    SB --> SK
    SK -- "skills.toolProvider()" --> TP
    TP --> DAS
```
Sources: `langchain4j-skills/src/main/java/dev/langchain4j/skills/AbstractSkill.java:130-186`(), `langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProvider.java:18-28`()

## Integration with AI Services via ToolProvider

The Skills system integrates with `AiServices` through the `ToolProvider`. Unlike static tools defined on the interface, `ToolProvider` allows the AI Service to evaluate available tools dynamically before every LLM call [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProvider.java:13-16]().

### Tool Resolution Flow
1.  **Request Initiation**: When a method on an AI Service is called, it creates a `ToolProviderRequest` containing the `UserMessage`, `InvocationContext`, and existing `messages` [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProviderRequest.java:13-26]().
2.  **Provider Execution**: The `ToolProvider` returns a `ToolProviderResult` [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProvider.java:28](). The `Skills` implementation of `ToolProvider` is **dynamic**, meaning it is re-evaluated before each LLM call in the execution loop [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProvider.java:31-41]().
3.  **Context Construction**: The `ToolServiceContext` stores the effective tools, available tools, and their `ReturnBehavior` mappings [langchain4j/src/main/java/dev/langchain4j/service/tool/ToolServiceContext.java:20-34]().

**Natural Language to Code Entity Mapping**
```mermaid
sequenceDiagram
    participant LLM as "LLM (Natural Language Space)"
    participant DAS as "DefaultAiServices (Proxy)"
    participant TP as "ToolProvider (Skills.createToolProvider)"
    participant ASE as "ActivateSkillToolExecutor"
    participant SK as "Skill (e.g., 'FileConverter')"

    LLM->>DAS: ToolExecutionRequest(name="activate_skill", arguments="{'skill_name': 'FileConverter'}")
    DAS->>TP: provideTools(ToolProviderRequest)
    Note over TP: Checks if 'FileConverter' is in conversation history
    TP-->>DAS: ToolProviderResult (includes Skill-specific tools)
    DAS->>ASE: execute(ToolExecutionRequest)
    ASE-->>DAS: "Skill 'FileConverter' activated. Instructions: ..."
    DAS->>LLM: System Message (Instructions) + Tool Result
```
Sources: `langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProvider.java:18-45`(), `langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProviderRequest.java:13-26`(), `langchain4j/src/main/java/dev/langchain4j/service/tool/ToolProviderResult.java:18-39`(), `langchain4j/src/main/java/dev/langchain4j/service/tool/ToolServiceContext.java:20-34`()

## Standard Tools: activate_skill and read_skill_resource

When initialized, the `Skills` class registers standardized tools to manage the lifecycle of skill interactions:

*   **`activate_skill`**: Exposes the full content of a skill to the LLM. It is typically configured to be visible to the LLM regardless of search strategies.
*   **`read_skill_resource`**: If skills contain resources, this tool is automatically registered to allow the LLM to read specific resource files by their relative path.

### Return Behavior and Search Behavior
The system uses the `ReturnBehavior` enum to control the execution loop [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ReturnBehavior.java:54-113]().

| Tool Setting | Behavior |
| :--- | :--- |
| `ReturnBehavior.TO_LLM` | (Default) Result is sent to LLM to continue the conversation turn [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ReturnBehavior.java:56-60](). |
| `ReturnBehavior.IMMEDIATE`| Short-circuits the loop and returns the result directly to the Java caller [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ReturnBehavior.java:62-83](). |
| `SearchBehavior.SEARCHABLE`| (Default) Tool is visible only if found by a `ToolSearchStrategy` [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/Tool.java:53-67](). |

Sources: `langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ReturnBehavior.java:54-113`(), `langchain4j-core/src/main/java/dev/langchain4j/agent/tool/Tool.java:26-83`()

## Anthropic Agent Skills

The Anthropic models, particularly those supporting tool use, can leverage the Skills system. The `AnthropicChatModel` and `AnthropicStreamingChatModel` can be configured with a list of `AnthropicSkill` objects [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModel.java:121](). These skills are then mapped to Anthropic's internal tool representation by `AnthropicMapper` [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:116-118]().

The `AnthropicSkill` class extends `AbstractSkill` and provides a way to define skills specifically for Anthropic models. This allows for fine-grained control over how skills are presented to and used by Anthropic's LLMs.

```java
// Example of AnthropicSkill usage (conceptual)
AnthropicSkill myAnthropicSkill = AnthropicSkill.builder()
    .name("my_skill")
    .description("A skill for performing specific tasks.")
    .content("Instructions for my_skill...")
    .build();

AnthropicChatModel model = AnthropicChatModel.builder()
    .apiKey("YOUR_ANTHROPIC_API_KEY")
    .modelName(AnthropicChatModelName.CLAUDE_3_SONNET)
    .skills(List.of(myAnthropicSkill)) // Registering the skill
    .build();
```
Sources: `langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModel.java:121`(), `langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:116-118`(), `langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicSkillsTest.java`()

## Experimental Shell Skills

The `langchain4j-skills` module supports the concept of shell-based capabilities, though the core `Skills` logic focuses on instruction and resource management.

*   **Instruction-based execution**: By loading scripts into a skill's content or resources, the LLM can be instructed on how to use them via standard tools.
*   **Resource isolation**: When skills are loaded, resource paths must be unique within a skill to prevent collisions [langchain4j-skills/src/main/java/dev/langchain4j/skills/AbstractSkill.java:119-127]().
*   **Dynamic Tool Injection**: Skills can provide their own `ToolProvider`s, allowing them to expose complex logic (like shell executors) only when the skill is active [langchain4j-skills/src/main/java/dev/langchain4j/skills/Skill.java:25]().

Sources: `langchain4j-skills/src/main/java/dev/langchain4j/skills/AbstractSkill.java:119-127`(), `langchain4j-skills/src/main/java/dev/langchain4j/skills/Skill.java:9-25`()

---

# Page: Decision Models

# Decision Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/integrations/decision-models/open-ai.md](docs/docs/integrations/decision-models/open-ai.md)
- [docs/docs/integrations/decision-models/typesafe.md](docs/docs/integrations/decision-models/typesafe.md)
- [docs/docs/tutorials/decision-models.md](docs/docs/tutorials/decision-models.md)
- [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/DecisionRequest.java](langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/DecisionRequest.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/FreeFormValue.java](langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/FreeFormValue.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/decision/request/DecisionRequestTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/decision/request/DecisionRequestTest.java)
- [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/InternalOpenAiOfficialDecisionHelper.java](langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/InternalOpenAiOfficialDecisionHelper.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialDecisionModelTest.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialDecisionModelTest.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiDecisionModelTest.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiDecisionModelTest.java)
- [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java](langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java)
- [langchain4j-typesafe/src/test/java/dev/langchain4j/model/typesafe/TypeSafeDecisionModelTest.java](langchain4j-typesafe/src/test/java/dev/langchain4j/model/typesafe/TypeSafeDecisionModelTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/decision/DecisionServicesTest.java](langchain4j/src/test/java/dev/langchain4j/service/decision/DecisionServicesTest.java)

</details>



The `DecisionModel` API is an experimental abstraction in LangChain4j designed to answer typed questions about a given input (state) rather than generating free-form text. This is particularly useful for tasks like classification, routing, gating, and grading, where a structured, probabilistic answer is required.

Unlike traditional chat models that generate text, decision models return typed answers with associated probabilities, eliminating the need for text parsing. They are optimized for scenarios where multiple questions need to be answered about the same input in a single call, and where latency and cost are critical.

Consider using a decision model when:
*   You require **probabilities** for answers, for example, to escalate uncertain cases or fine-tune thresholds.
*   You need to ask **many questions about the same input** and want them answered efficiently in one API call.
*   The decision process is on a **hot path** (e.g., every request, every message) where low latency and cost are paramount.

For tasks requiring generated text, multi-step reasoning, or tool usage, a chat model is generally more appropriate. For classification based on labeled examples, `TextClassifier` (which uses an embedding model) is an alternative. Decision models are preferred when categories are best described in words rather than learned from examples, or when yes/no or scale answers are needed.

The core `DecisionModel` API is located in `langchain4j-core`. Request objects are found in `dev.langchain4j.model.decision.request`, response objects in `dev.langchain4j.model.decision.response`, and listeners in `dev.langchain4j.model.decision.listener`.

## Decision Request and FreeFormValue

The central component for interacting with decision models is the `DecisionRequest` class [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/DecisionRequest.java:41-42](). It encapsulates the input (state) to be evaluated and a set of named questions to be answered about it.

The `input()` of a `DecisionRequest` can be:
*   A `String` [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/DecisionRequest.java:122-125]().
*   A `Map<String, ?>` of named values (strings, numbers, booleans, maps, and lists). Importantly, values within this map can also be `Content` objects or lists of `Content` objects (e.g., an image associated with a comment) [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/DecisionRequest.java:134-137]().
*   A `List<? extends Content>` for multimodal inputs (e.g., text and images) [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/DecisionRequest.java:146-149]().

The `FreeFormValue` utility class [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/FreeFormValue.java:20-20]() is responsible for validating and copying the input into an immutable structure. It ensures that the input adheres to the supported types and formats, throwing `IllegalArgumentException` for invalid inputs [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/FreeFormValue.java:45-47](). For map inputs, it specifically handles `Content` objects or lists of `Content` objects as top-level values [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/FreeFormValue.java:53-63]().

A `DecisionRequest` must contain at least one question [langchain4j-core/src/test/java/dev/langchain4j/model/decision/request/DecisionRequestTest.java:124-127](), and question names must be unique [langchain4j-core/src/test/java/dev/langchain4j/model/decision/request/DecisionRequestTest.java:130-134]().

### Question Types

LangChain4j supports three primary question types:

1.  **`YesNoQuestion`**: Asks a binary question and is answered with a `YesNoAnswer`. The `probability()` of a `YesNoAnswer` indicates the likelihood of a "yes" response [docs/docs/tutorials/decision-models.md:103-105](). Optional `yesWhen` and `noWhen` criteria can be provided to guide the model [docs/docs/tutorials/decision-models.md:116-121]().
2.  **`ChoiceQuestion`**: Selects exactly one option from a predefined set of named options. It is answered with a `ChoiceAnswer`, which provides the chosen `value()`, `probabilities()` for each option, and `confidence()` [docs/docs/tutorials/decision-models.md:125-139]().
3.  **`ScaleQuestion`**: Places the input on an ordered scale defined by levels. It is answered with a `ScaleAnswer`, providing the `mean()` (probability-weighted average of level indexes), `probabilities()` for each level, and `confidence()` [docs/docs/tutorials/decision-models.md:141-150]().

```java
DecisionModel decisionModel = TypeSafeDecisionModel.builder()
        .apiKey(System.getenv("TYPESAFE_API_KEY"))
        .modelName("jev-1.13.0")
        .build();

DecisionRequest request = DecisionRequest.builder()
        .input("Help! My payouts have been failing for 3 days and nobody answers my emails.")
        .question("team", ChoiceQuestion.builder()
                .text("Which team should handle this ticket?")
                .option("billing", "Payments, payouts, invoices, refunds")
                .option("support", "Problems using the product")
                .option("sales", "Pricing, upgrades, new accounts")
                .build())
        .question("urgent", YesNoQuestion.of("Does this need attention today?"))
        .question("frustration", ScaleQuestion.builder()
                .text("How frustrated is the customer?")
                .level("Calm")
                .level("Frustrated")
                .level("Angry")
                .build())
        .build();

DecisionResponse response = decisionModel.decide(request);

ChoiceAnswer team = response.choice("team");
YesNoAnswer urgent = response.yesNo("urgent");
ScaleAnswer frustration = response.scale("frustration");

team.value();               // "billing"
team.probabilities();       // {billing=0.88, support=0.1, sales=0.02}
urgent.probability();       // 0.93
frustration.mean();         // 1.4
frustration.probabilities(); // [0.05, 0.5, 0.45]
```
Sources:
*   [docs/docs/tutorials/decision-models.md:60-95]()
*   [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/DecisionRequest.java:41-42]()
*   [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/DecisionRequest.java:122-125]()
*   [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/DecisionRequest.java:134-137]()
*   [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/DecisionRequest.java:146-149]()
*   [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/FreeFormValue.java:20-20]()
*   [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/FreeFormValue.java:45-47]()
*   [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/FreeFormValue.java:53-63]()
*   [langchain4j-core/src/test/java/dev/langchain4j/model/decision/request/DecisionRequestTest.java:124-127]()
*   [langchain4j-core/src/test/java/dev/langchain4j/model/decision/request/DecisionRequestTest.java:130-134]()
*   [docs/docs/tutorials/decision-models.md:103-105]()
*   [docs/docs/tutorials/decision-models.md:116-121]()
*   [docs/docs/tutorials/decision-models.md:125-139]()
*   [docs/docs/tutorials/decision-models.md:141-150]()

## Decision Services in AI Services

The `DecisionServices` class [langchain4j/src/test/java/dev/langchain4j/service/decision/DecisionServicesTest.java:110-111]() provides a higher-level abstraction for using decision models within the AI Services framework. It allows defining decision logic using plain Java interfaces, where methods are annotated with `@Decide` to specify the question.

`DecisionServices` automatically constructs `DecisionRequest` objects from method parameters and maps the `DecisionResponse` back to the method's return type. This simplifies the interaction with decision models, making them feel like regular Java methods.

For example, a `SpamFilter` interface can be defined:

```java
interface SpamFilter {
    @Decide("Is this message spam?")
    boolean isSpam(@V("message") String message);
}
```
Here, `@Decide` defines the question, and `@V("message")` maps the method parameter to the input for the decision model.

`DecisionServices` handles various input types, including `ImageContent` and `List<Image>` for multimodal decision models [langchain4j/src/test/java/dev/langchain4j/service/decision/DecisionServicesTest.java:117-128](). It also correctly handles `null` values in inputs, omitting them from the request sent to the model [langchain4j/src/test/java/dev/langchain4j/service/decision/DecisionServicesTest.java:153-159]().

If a decision model refuses to answer (e.g., due to content moderation), `DecisionServices` throws a `ContentFilteredException` [langchain4j/src/test/java/dev/langchain4j/service/decision/DecisionServicesTest.java:105-114]().

### Diagram: DecisionServices Data Flow

```mermaid
graph TD
    A[User Code] --> B{DecisionServices.builder().build()};
    B --> C[Dynamic Proxy (e.g., SpamFilter)];
    C --> D[Method Call: isSpam("message")];
    D --> E[DecisionMethod (internal)];
    E --> F[DecisionRequest.builder().input("message").question("isSpam", YesNoQuestion).build()];
    F --> G[DecisionModel.decide(request)];
    G --> H[DecisionResponse];
    H --> I[DecisionMethod (internal)];
    I --> J[Map DecisionResponse to return type (e.g., boolean)];
    J --> K[Return Value to User Code];

    subgraph "langchain4j-core"
        F
        G
        H
    end

    subgraph "langchain4j"
        B
        C
        D
        E
        I
        J
        K
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
```
**Title: DecisionServices Data Flow**
Sources:
*   [langchain4j/src/test/java/dev/langchain4j/service/decision/DecisionServicesTest.java:110-111]()
*   [langchain4j/src/test/java/dev/langchain4j/service/decision/DecisionServicesTest.java:117-128]()
*   [langchain4j/src/test/java/dev/langchain4j/service/decision/DecisionServicesTest.java:153-159]()
*   [langchain4j/src/test/java/dev/langchain4j/service/decision/DecisionServicesTest.java:105-114]()

## Provider Implementations

LangChain4j provides integrations for various decision model providers. These integrations implement the `DecisionModel` interface and handle the translation between LangChain4j's `DecisionRequest`/`DecisionResponse` and the provider's native API format.

### TypeSafe Decision Model

The `langchain4j-typesafe` module provides the `TypeSafeDecisionModel` [docs/docs/integrations/decision-models/typesafe.md:10-11](), which integrates with TypeSafe's System One API. This model can also be used with other System One API-compatible servers like OpenRouter or local Ollama instances [docs/docs/integrations/decision-models/typesafe.md:100-108]().

The `TypeSafeMapper` class [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java:31-31]() is responsible for converting `DecisionRequest` objects into `TypeSafeRequest` objects (the native format for TypeSafe's API) [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java:38-49]() and vice-versa for responses.

Key aspects of the TypeSafe integration:
*   **Input Handling**: TypeSafe primarily supports text input. `TextContent` is sent as its text, while other `Content` types (like images) are not directly supported and will throw an `UnsupportedFeatureException` [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java:66-79]().
*   **Question Mapping**:
    *   `YesNoQuestion` maps to TypeSafe's "noul" type [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java:84-85]().
    *   `ChoiceQuestion` maps to TypeSafe's "choice" type [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java:93-94]().
    *   `ScaleQuestion` maps to TypeSafe's "score" type [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java:97-98]().
*   **Configuration**: The `TypeSafeDecisionModel.builder()` allows configuring the API key, model name, base URL, timeouts, retries, and listeners [docs/docs/integrations/decision-models/typesafe.md:61-73]().
*   **Validation**: Answers from the TypeSafe API are validated against the original request to ensure correctness and consistency, throwing `InvalidDecisionResponseException` for discrepancies [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java:131-134]().

```java
DecisionModel decisionModel = TypeSafeDecisionModel.builder()
        .apiKey(System.getenv("TYPESAFE_API_KEY"))
        .modelName("jev-1.13.0")
        .build();
```
Sources:
*   [docs/docs/integrations/decision-models/typesafe.md:10-11]()
*   [docs/docs/integrations/decision-models/typesafe.md:100-108]()
*   [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java:31-31]()
*   [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java:38-49]()
*   [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java:66-79]()
*   [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java:84-85]()
*   [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java:93-94]()
*   [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java:97-98]()
*   [docs/docs/integrations/decision-models/typesafe.md:61-73]()
*   [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java:131-134]()

### OpenAI Decision Model

LangChain4j also provides integration with OpenAI's Decisions API through the `OpenAiDecisionModel` in the `langchain4j-open-ai` module and `OpenAiOfficialDecisionModel` in `langchain4j-open-ai-official`.

The `DecisionMapper` class [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:34-34]() (for `langchain4j-open-ai`) and `InternalOpenAiOfficialDecisionHelper` [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/InternalOpenAiOfficialDecisionHelper.java:42-42]() (for `langchain4j-open-ai-official`) handle the conversion between LangChain4j's `DecisionRequest` and OpenAI's `DecisionCreateRequest`.

Key aspects of the OpenAI integration:
*   **Input Handling**: OpenAI's Decisions API supports both text and image inputs.
    *   Text input is sent directly [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:55-56]().
    *   Map inputs are converted into a list of `InputPart` objects, where each entry is labeled. `Content` objects (especially `ImageContent`) are handled appropriately, converting them to data URLs for inline images [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:59-78]().
    *   Direct `List<Content>` inputs are also supported, converting each `Content` to an `InputPart` [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:74-77]().
    *   Only inline images (base64 data or data URLs) are supported; images referenced by URL will throw an `UnsupportedFeatureException` [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:118-120]().
*   **Question Mapping**:
    *   `YesNoQuestion` maps to OpenAI's "predicate" type [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:135-136]().
    *   `ChoiceQuestion` maps to OpenAI's "choice" type [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:139-140]().
    *   `ScaleQuestion` maps to OpenAI's "score" type [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:148-149]().
*   **Detail Level**: `ImageContent.DetailLevel` is mapped to OpenAI's `detail` parameter, with `LOW`, `HIGH`, and `AUTO` supported [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:123-129]().

```java
// Example using langchain4j-open-ai
OpenAiDecisionModel model = OpenAiDecisionModel.builder()
        .apiKey(System.getenv("OPENAI_API_KEY"))
        .modelName("gpt-6-luna")
        .build();

DecisionRequest request = DecisionRequest.builder()
        .input("Help! My payouts have been failing for 3 days.")
        .question("urgent", YesNoQuestion.of("Does this need attention today?"))
        .build();

DecisionResponse response = model.decide(request);
```
Sources:
*   [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:34-34]()
*   [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/InternalOpenAiOfficialDecisionHelper.java:42-42]()
*   [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:55-56]()
*   [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:59-78]()
*   [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:74-77]()
*   [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:118-120]()
*   [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:135-136]()
*   [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:139-140]()
*   [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:148-149]()
*   [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java:123-129]()

### Diagram: Decision Model Abstraction

```mermaid
graph TD
    subgraph "LangChain4j Core"
        DR[DecisionRequest] --> Q[Question (YesNo, Choice, Scale)];
        DR --> I[Input (String, Map, List<Content>)];
        DRV[FreeFormValue] -- validates/copies --> I;
        DM[DecisionModel] -- decide(DR) --> DResp[DecisionResponse];
        DResp --> DA[DecisionAnswer (YesNo, Choice, Scale)];
    end

    subgraph "AI Services"
        DS[DecisionServices] -- creates proxy --> DI[Decision Interface];
        DI -- @Decide, @V --> DR;
        DA --> DI;
    end

    subgraph "Provider Implementations"
        TSDM[TypeSafeDecisionModel] -- implements --> DM;
        TSDM -- maps via TypeSafeMapper --> TSR[TypeSafeRequest];
        TSR -- HTTP API --> TSAPI[TypeSafe System One API];
        TSAPI -- HTTP Response --> TSResp[TypeSafeResponse];
        TSResp -- maps via TypeSafeMapper --> DResp;

        OADM[OpenAiDecisionModel] -- implements --> DM;
        OADM -- maps via DecisionMapper --> OACR[OpenAI DecisionCreateRequest];
        OACR -- HTTP API --> OAAPI[OpenAI Decisions API];
        OAAPI -- HTTP Response --> OAResp[OpenAI DecisionCreateResponse];
        OAResp -- maps via DecisionMapper --> DResp;

        OAODM[OpenAiOfficialDecisionModel] -- implements --> DM;
        OAODM -- maps via InternalOpenAiOfficialDecisionHelper --> OACR;
    end

    style DR fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style DRV fill:#ace,stroke:#333,stroke-width:2px
    style DM fill:#ace,stroke:#333,stroke-width:2px
    style DResp fill:#ace,stroke:#333,stroke-width:2px
    style DA fill:#ace,stroke:#333,stroke-width:2px
    style DS fill:#ace,stroke:#333,stroke-width:2px
    style DI fill:#ace,stroke:#333,stroke-width:2px
    style TSDM fill:#ace,stroke:#333,stroke-width:2px
    style TSR fill:#ace,stroke:#333,stroke-width:2px
    style TSAPI fill:#ace,stroke:#333,stroke-width:2px
    style TSResp fill:#ace,stroke:#333,stroke-width:2px
    style OADM fill:#ace,stroke:#333,stroke-width:2px
    style OACR fill:#ace,stroke:#333,stroke-width:2px
    style OAAPI fill:#ace,stroke:#333,stroke-width:2px
    style OAResp fill:#ace,stroke:#333,stroke-width:2px
    style OAODM fill:#ace,stroke:#333,stroke-width:2px
```
**Title: Decision Model Abstraction and Implementations**
Sources:
*   [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/DecisionRequest.java]()
*   [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/FreeFormValue.java]()
*   [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/YesNoQuestion.java]()
*   [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/ChoiceQuestion.java]()
*   [langchain4j-core/src/main/java/dev/langchain4j/model/decision/request/ScaleQuestion.java]()
*   [langchain4j-core/src/main/java/dev/langchain4j/model/decision/DecisionModel.java]()
*   [langchain4j-core/src/main/java/dev/langchain4j/model/decision/response/DecisionResponse.java]()
*   [langchain4j-core/src/main/java/dev/langchain4j/model/decision/response/DecisionAnswer.java]()
*   [langchain4j/src/main/java/dev/langchain4j/service/decision/DecisionServices.java]()
*   [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/TypeSafeDecisionModel.java]()
*   [langchain4j-typesafe/src/main/java/dev/langchain4j/model/typesafe/internal/TypeSafeMapper.java]()
*   [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiDecisionModel.java]()
*   [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/decision/DecisionMapper.java]()
*   [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialDecisionModel.java]()
*   [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/InternalOpenAiOfficialDecisionHelper.java]()

---

# Page: LLM Provider Integrations

# LLM Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/integrations/language-models/index.md](docs/docs/integrations/language-models/index.md)
- [docs/docs/tutorials/structured-outputs.md](docs/docs/tutorials/structured-outputs.md)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/TestStreamingChatResponseHandler.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/TestStreamingChatResponseHandler.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiFimModelIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiFimModelIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiStreamingFimModelIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiStreamingFimModelIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiAiServiceIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiAiServiceIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiAiServiceWithJsonSchemaIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiAiServiceWithJsonSchemaIT.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModelIT.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModelIT.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiStreamingChatModelIT.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiStreamingChatModelIT.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/common/VertexAiGeminiStreamingChatModelIT.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/common/VertexAiGeminiStreamingChatModelIT.java)
- [langchain4j-vertex-ai-gemini/src/test/resources/fingers.mp4](langchain4j-vertex-ai-gemini/src/test/resources/fingers.mp4)

</details>



This page covers the complete set of LLM and AI model provider integration modules available in LangChain4j, including their Maven coordinates, stability status, and the feature capabilities each provider exposes. It also provides a feature support matrix to help select the right integration.

For the core abstractions (`ChatModel`, `StreamingChatModel`, `EmbeddingModel`) that all integrations implement, see [Core Abstractions and Interfaces](#2.2). For details on vector database integrations, see [Embedding Stores and Vector Databases](#5).

---

## Integration Architecture

Every provider integration module is a separate Maven artifact that implements one or more interfaces from `langchain4j-core`. Most integrations implement the standard `ChatModel` and `StreamingChatModel` interfaces to ensure interchangeability.

**Diagram: Provider Modules and Core Interfaces**

```mermaid
graph TD
    core["langchain4j-core"]
    ChatModel["ChatModel (interface)"]
    StreamingChatModel["StreamingChatModel (interface)"]
    EmbeddingModel["EmbeddingModel (interface)"]
    ImageModel["ImageModel (interface)"]
    ModerationModel["ModerationModel (interface)"]

    core --> ChatModel
    core --> StreamingChatModel
    core --> EmbeddingModel
    core --> ImageModel
    core --> ModerationModel

    openai["langchain4j-open-ai"]
    azureopenai["langchain4j-azure-open-ai"]
    anthropic["langchain4j-anthropic"]
    gemini["langchain4j-google-ai-gemini"]
    mistral["langchain4j-mistral-ai"]
    bedrock["langchain4j-bedrock"]
    ollama["langchain4j-ollama"]
    watsonx["langchain4j-watsonx"]
    openaiofficial["langchain4j-open-ai-official"]

    openai -->|implements| ChatModel
    openai -->|implements| StreamingChatModel
    openai -->|implements| EmbeddingModel
    openai -->|implements| ImageModel
    openai -->|implements| ModerationModel

    azureopenai -->|implements| ChatModel
    azureopenai -->|implements| StreamingChatModel
    azureopenai -->|implements| EmbeddingModel
    azureopenai -->|implements| ImageModel

    anthropic -->|implements| ChatModel
    anthropic -->|implements| StreamingChatModel

    gemini -->|implements| ChatModel
    gemini -->|implements| StreamingChatModel
    gemini -->|implements| EmbeddingModel

    mistral -->|implements| ChatModel
    mistral -->|implements| StreamingChatModel
    mistral -->|implements| EmbeddingModel

    bedrock -->|implements| ChatModel
    bedrock -->|implements| StreamingChatModel

    ollama -->|implements| ChatModel
    ollama -->|implements| StreamingChatModel
    ollama -->|implements| EmbeddingModel

    watsonx -->|implements| ChatModel
    watsonx -->|implements| StreamingChatModel
    watsonx -->|implements| EmbeddingModel

    openaiofficial -->|implements| ChatModel
    openaiofficial -->|implements| StreamingChatModel
```

**Sources:** [docs/docs/integrations/language-models/index.md:7-30](), [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java:27-28]()

---

## All Supported Provider Modules

The following table lists the major LLM/model provider modules and their stability status.

| Module (`artifactId`) | Provider / Service | Stability |
|---|---|---|
| `langchain4j-open-ai` | OpenAI API | Stable |
| `langchain4j-open-ai-official` | OpenAI (official SDK) | Beta |
| `langchain4j-azure-open-ai` | Azure OpenAI Service | Stable |
| `langchain4j-anthropic` | Anthropic (Claude) | Stable |
| `langchain4j-google-ai-gemini` | Google AI Gemini (direct API) | Stable |
| `langchain4j-mistral-ai` | Mistral AI | Stable |
| `langchain4j-bedrock` | Amazon Bedrock | Stable |
| `langchain4j-ollama` | Ollama (local inference server) | Stable |
| `langchain4j-watsonx` | IBM watsonx.ai | Beta |
| `langchain4j-community-qianfan` | Baidu Qianfan | Community |
| `langchain4j-community-zhipu-ai` | ZhiPu AI | Community |

**Sources:** [docs/docs/integrations/language-models/index.md:9-27]()

---

## Feature Support Matrix

The following matrix shows the capabilities each provider module exposes. Providers implement standard interfaces while exposing unique features like "Thinking" or "Prompt Caching".

| Provider | Streaming | Tools | JSON Schema | Thinking | Modalities (Input) |
|---|:---:|:---:|:---:|:---:|---|
| **Amazon Bedrock** | ✅ | ✅ | ✅ | ✅ | text, image, PDF |
| **Anthropic** | ✅ | ✅ | ✅ | ✅ | text, image |
| **Azure OpenAI** | ✅ | ✅ | ✅ | | text, image |
| **Google AI Gemini** | ✅ | ✅ | ✅ | ✅ | text, image, audio, video, PDF |
| **Mistral AI** | ✅ | ✅ | ✅ | | text, PDF, audio |
| **Ollama** | ✅ | ✅ | ✅ | | text, image |
| **OpenAI** | ✅ | ✅ | ✅ | ✅ | text, image, audio |

**Sources:** [docs/docs/integrations/language-models/index.md:7-20](), [docs/docs/tutorials/structured-outputs.md:37-39]()

---

## Provider-Specific Capabilities

### Structured Outputs and JSON Schema
Providers like Amazon Bedrock, Azure OpenAI, Google AI Gemini, Mistral, Ollama, and OpenAI support native JSON Schema enforcement via the `ResponseFormat` API [docs/docs/tutorials/structured-outputs.md:53-68](). This ensures the model output adheres to a specified Java POJO or `JsonSchema` structure [docs/docs/tutorials/structured-outputs.md:145-158]().

**Diagram: JSON Schema Request Mapping**

```mermaid
graph LR
    subgraph "LangChain4j Entity"
        ChatRequest["ChatRequest"]
        ResponseFormat["ResponseFormat (type: JSON)"]
        JsonSchema["JsonSchema"]
        JsonObjectSchema["JsonObjectSchema"]
    end

    subgraph "Provider Implementations"
        OpenAiChatModel["OpenAiChatModel"]
        AzureOpenAiChatModel["AzureOpenAiChatModel"]
        GoogleAiGeminiChatModel["GoogleAiGeminiChatModel"]
        BedrockChatModel["BedrockChatModel"]
        MistralAiChatModel["MistralAiChatModel"]
        OllamaChatModel["OllamaChatModel"]
    end

    ChatRequest --> ResponseFormat
    ResponseFormat --> JsonSchema
    JsonSchema --> JsonObjectSchema
    
    JsonObjectSchema -.->|mapped to| OpenAiChatModel
    JsonObjectSchema -.->|mapped to| AzureOpenAiChatModel
    JsonObjectSchema -.->|mapped to| GoogleAiGeminiChatModel
    JsonObjectSchema -.->|mapped to| BedrockChatModel
    JsonObjectSchema -.->|mapped to| MistralAiChatModel
    JsonObjectSchema -.->|mapped to| OllamaChatModel
```

**Sources:** [docs/docs/tutorials/structured-outputs.md:53-128](), [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java:85-94]()

### Thinking and Reasoning
Advanced models support "Thinking" or "Reasoning" blocks.
- **Anthropic**: Supports thinking via `thinkingType("enabled")` and `thinkingBudgetTokens` [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelThinkingIT.java:48-49](). Thinking content is accessible via `AiMessage.thinking()` [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelThinkingIT.java:65]().
- **Google AI Gemini**: Supports thinking via `GeminiThinkingConfig` which can include thoughts and define a thinking budget [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java:42-45](). The `returnThinking` and `sendThinking` parameters control whether thinking content is returned in the `AiMessage` and sent in subsequent requests, respectively [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java:52-53](). Thinking content is available via `AiMessage.thinking()` [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java:66]().
- **OpenAI**: Supports reasoning via `reasoningEffort` parameters [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/OpenAiChatModelIT.java:157]().
- **Bedrock**: Provides thinking/reasoning capabilities for supported models [docs/docs/integrations/language-models/index.md:9]().

**Sources:** [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelThinkingIT.java:42-67](), [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/OpenAiChatModelIT.java:102-105](), [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java:42-45](), [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java:52-53](), [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java:66](), [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java:49-50](), [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java:61-63](), [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java:77-79]()

---

## Detailed Integration Pages

Each provider has a dedicated page covering builder configuration, provider-specific capabilities, and API details:

- **[OpenAI Integration](#4.1)** — `OpenAiChatModel`, `OpenAiStreamingChatModel`, tool calling, and official SDK variant.
- **[Azure OpenAI Integration](#4.2)** — `AzureOpenAiChatModel`, authentication (API key, TokenCredential), and Azure-specific features.
- **[Google AI Gemini Integration](#4.3)** — Multimodal support (video, audio), server-side tools (web search), and media resolution.
- **[AWS Bedrock Integration](#4.4)** — `BedrockChatModel` architecture, prompt caching, and thinking configuration.
- **[Anthropic Integration](#4.5)** — `AnthropicChatModel`, extended reasoning, and prompt caching.
- **[Local and GPU-Accelerated Models](#4.6)** — Local inference via `Ollama`, `JLama` (pure Java), and `GPULlama3`.
- **[Other LLM Provider Integrations](#4.7)** — Survey of Mistral AI, Vertex AI, Baidu Qianfan, ZhiPu AI, Workers AI, and HuggingFace.

**Sources:** [docs/docs/integrations/language-models/index.md:7-27](), [docs/docs/tutorials/structured-outputs.md:81-128]()

---

# Page: OpenAI Integration

# OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tutorials/model-parameters.md](docs/docs/tutorials/model-parameters.md)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/common/AnthropicAiServiceWithJsonSchemaIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/common/AnthropicAiServiceWithJsonSchemaIT.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/ChatRequestParameters.java](langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/ChatRequestParameters.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/DefaultChatRequestParameters.java](langchain4j-core/src/main/java/dev/langchain4j/model/chat/request/DefaultChatRequestParameters.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/ChatModelTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/ChatModelTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/StreamingChatModelAdapter.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/StreamingChatModelAdapter.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/StreamingChatModelTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/StreamingChatModelTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/request/CustomChatRequestParameters.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/request/CustomChatRequestParameters.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/request/DefaultChatRequestParametersTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/request/DefaultChatRequestParametersTest.java)
- [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/InternalOpenAiOfficialHelper.java](langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/InternalOpenAiOfficialHelper.java)
- [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialBaseChatModel.java](langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialBaseChatModel.java)
- [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialChatModel.java](langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialChatModel.java)
- [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialChatRequestParameters.java](langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialChatRequestParameters.java)
- [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialResponsesChatModel.java](langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialResponsesChatModel.java)
- [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialResponsesChatRequestParameters.java](langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialResponsesChatRequestParameters.java)
- [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialResponsesChatResponseMetadata.java](langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialResponsesChatResponseMetadata.java)
- [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialResponsesStreamingChatModel.java](langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialResponsesStreamingChatModel.java)
- [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialStreamingChatModel.java](langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialStreamingChatModel.java)
- [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/setup/OpenAiOfficialSetup.java](langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/setup/OpenAiOfficialSetup.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/InternalOpenAiOfficialHelperTest.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/InternalOpenAiOfficialHelperTest.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialBringYourOwnClientTest.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialBringYourOwnClientTest.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialResponsesStreamingChatModelTest.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialResponsesStreamingChatModelTest.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialSpyingHttpClient.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialSpyingHttpClient.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialStreamingChatModelTest.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/OpenAiOfficialStreamingChatModelTest.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/microsoftfoundry/MicrosoftFoundryAiServiceIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/microsoftfoundry/MicrosoftFoundryAiServiceIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/microsoftfoundry/MicrosoftFoundryAiServiceWithToolsIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/microsoftfoundry/MicrosoftFoundryAiServiceWithToolsIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/microsoftfoundry/MicrosoftFoundryAiServicesWithJsonSchemaIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/microsoftfoundry/MicrosoftFoundryAiServicesWithJsonSchemaIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/microsoftfoundry/MicrosoftFoundryChatModelIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/microsoftfoundry/MicrosoftFoundryChatModelIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/microsoftfoundry/MicrosoftFoundryEmbeddingModelIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/microsoftfoundry/MicrosoftFoundryEmbeddingModelIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/microsoftfoundry/MicrosoftFoundryStreamingAiServiceIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/microsoftfoundry/MicrosoftFoundryStreamingAiServiceIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/microsoftfoundry/MicrosoftFoundryStreamingChatModelIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/microsoftfoundry/MicrosoftFoundryStreamingChatModelIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/responses/OpenAiOfficialResponsesAiServiceIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/responses/OpenAiOfficialResponsesAiServiceIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/responses/OpenAiOfficialResponsesAiServiceWithToolsIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/responses/OpenAiOfficialResponsesAiServiceWithToolsIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/responses/OpenAiOfficialResponsesAiServicesWithJsonSchemaIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/responses/OpenAiOfficialResponsesAiServicesWithJsonSchemaIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/responses/OpenAiOfficialResponsesChatModelIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/responses/OpenAiOfficialResponsesChatModelIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/responses/OpenAiOfficialResponsesDynamicToolIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/responses/OpenAiOfficialResponsesDynamicToolIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/responses/OpenAiOfficialResponsesStreamingChatModelIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/openai/responses/OpenAiOfficialResponsesStreamingChatModelIT.java)
- [langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/setup/OpenAiOfficialSetupIT.java](langchain4j-open-ai-official/src/test/java/dev/langchain4j/model/openaiofficial/setup/OpenAiOfficialSetupIT.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModelName.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModelName.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatRequestParameters.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatRequestParameters.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiEmbeddingModel.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiEmbeddingModel.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiImageModel.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiImageModel.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiLanguageModel.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiLanguageModel.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiModerationModel.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiModerationModel.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiResponsesChatModel.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiResponsesChatModel.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiResponsesChatRequestParameters.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiResponsesChatRequestParameters.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiResponsesClient.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiResponsesClient.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiResponsesStreamingChatModel.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiResponsesStreamingChatModel.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiStreamingChatModel.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiStreamingChatModel.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiStreamingLanguageModel.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiStreamingLanguageModel.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiStreamingResponseBuilder.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiStreamingResponseBuilder.java)
- [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/OpenAiUtils.java](langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/OpenAiUtils.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiChatModelIT.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiChatModelIT.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiChatRequestParametersTest.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiChatRequestParametersTest.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiEmbeddingModelIT.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiEmbeddingModelIT.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiLanguageModelIT.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiLanguageModelIT.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiModerationModelIT.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiModerationModelIT.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiResponsesChatRequestParametersTest.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiResponsesChatRequestParametersTest.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiResponsesCustomHeadersTest.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiResponsesCustomHeadersTest.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiResponsesFinishReasonTest.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiResponsesFinishReasonTest.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiResponsesStreamingChatModelPayloadTest.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiResponsesStreamingChatModelPayloadTest.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiStreamingChatModelIT.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiStreamingChatModelIT.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiStreamingLanguageModelIT.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiStreamingLanguageModelIT.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiStreamingResponseBuilderTest.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiStreamingResponseBuilderTest.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/responses/OpenAiResponsesChatModelIT.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/responses/OpenAiResponsesChatModelIT.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/responses/OpenAiResponsesDynamicToolIT.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/responses/OpenAiResponsesDynamicToolIT.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/responses/OpenAiResponsesStreamingChatModelIT.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/common/responses/OpenAiResponsesStreamingChatModelIT.java)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/internal/OpenAiUtilsTest.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/internal/OpenAiUtilsTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsWithoutMemoryIT.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsWithoutMemoryIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesWithToolsWithoutMemoryIT.java](langchain4j/src/test/java/dev/langchain4j/service/StreamingAiServicesWithToolsWithoutMemoryIT.java)

</details>



The OpenAI integration provides implementations of LangChain4j's core abstractions (`ChatModel`, `StreamingChatModel`, `EmbeddingModel`, etc.) for OpenAI's API, including support for GPT models (GPT-3.5, GPT-4, GPT-4o, o-series), DALL-E image generation, and content moderation. This integration enables applications to use OpenAI models while adhering to LangChain4j's provider-agnostic interfaces, allowing for easy switching between different LLM providers.

For information about other LLM provider integrations, see [Other LLM Provider Integrations](#4.7). For Azure-specific OpenAI implementation, see [Azure OpenAI Integration](#4.2).

---

## Architecture Overview

The OpenAI integration follows the standard LangChain4j provider integration pattern, implementing core interfaces while exposing OpenAI-specific features through builder configurations and custom parameter objects.

### Implementation Hierarchy

```mermaid
graph TB
    subgraph "Core Interfaces"
        ChatModel["ChatModel<br/>(interface)"]
        StreamingChatModel["StreamingChatModel<br/>(interface)"]
        EmbeddingModel["EmbeddingModel<br/>(interface)"]
        ModerationModel["ModerationModel<br/>(interface)"]
        ImageModel["ImageModel<br/>(interface)"]
    end
    
    subgraph "OpenAI Implementations"
        OpenAiChatModel["OpenAiChatModel"]
        OpenAiStreamingChatModel["OpenAiStreamingChatModel"]
        OpenAiEmbeddingModel["OpenAiEmbeddingModel"]
        OpenAiModerationModel["OpenAiModerationModel"]
        OpenAiImageModel["OpenAiImageModel"]
        OpenAiLanguageModel["OpenAiLanguageModel<br/>(legacy)"]
    end
    
    subgraph "HTTP Communication"
        OpenAiClient["OpenAiClient"]
    end
    
    subgraph "Utility Layer"
        OpenAiUtils["OpenAiUtils"]
    end
    
    ChatModel -.implements.- OpenAiChatModel
    StreamingChatModel -.implements.- OpenAiStreamingChatModel
    EmbeddingModel -.implements.- OpenAiEmbeddingModel
    ModerationModel -.implements.- OpenAiModerationModel
    
    OpenAiChatModel -->|uses| OpenAiClient
    OpenAiStreamingChatModel -->|uses| OpenAiClient
    OpenAiEmbeddingModel -->|uses| OpenAiClient
    OpenAiModerationModel -->|uses| OpenAiClient
    
    OpenAiChatModel -->|converts messages via| OpenAiUtils
    OpenAiStreamingChatModel -->|converts messages via| OpenAiUtils
```

**Sources:** [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java:54-54](), [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiStreamingChatModel.java:55-55](), [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiEmbeddingModel.java:51-51](), [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiModerationModel.java:30-30]()

---

## Main Components

### Chat Models

The OpenAI integration provides two primary chat model implementations:

| Class | Purpose | Response Mode |
|-------|---------|---------------|
| `OpenAiChatModel` | Synchronous chat completions | Blocking, returns complete response |
| `OpenAiStreamingChatModel` | Asynchronous chat completions | Non-blocking, token-by-token streaming |

#### OpenAiChatModel

`OpenAiChatModel` implements the `ChatModel` interface, providing synchronous request/call interactions. It supports:
- Standard chat completion with retry logic (default: 2 retries) [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java:87-87]().
- Tool/function calling with automatic JSON schema conversion via `OpenAiUtils.toOpenAiChatRequest` [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/OpenAiUtils.java:335-373]().
- Structured outputs via `ResponseFormat` and `strictJsonSchema` [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java:112-127]().
- OpenAI-specific parameters like `seed`, `logitBias`, and `store` [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java:115-120]().

**Sources:** [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java:54-127]()

#### OpenAiStreamingChatModel

`OpenAiStreamingChatModel` implements the `StreamingChatModel` interface for token-by-token streaming responses. It utilizes `InternalStreamingChatResponseHandlerUtils` to route partial results (text, thinking, tool calls) to the provided handler [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiStreamingChatModel.java:3-8]().

**Streaming Flow:**
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Model as "OpenAiStreamingChatModel"
    participant Client as "OpenAiClient"
    participant Utils as "InternalStreamingChatResponseHandlerUtils"
    participant Handler as "StreamingChatResponseHandler"
    
    App->>Model: chat(chatRequest, handler)
    Model->>Client: chatCompletion(request).stream=true
    
    loop For each SSE chunk
        Client->>Model: onPartialResponse(chunk)
        Model->>Utils: onPartialResponse/onPartialThinking
        Utils->>Handler: onPartialResponse(content)
    end
    
    Client->>Model: onComplete()
    Model->>Handler: onCompleteResponse(response)
```

**Key Features:**
- Accumulates tool call IDs across chunks via `accumulateToolCallId` [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiStreamingChatModel.java:69-69]().
- Supports streaming of reasoning/thinking content for models like `o3-mini` [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiStreamingChatModel.java:62-64]().
- Uses `OpenAiStreamingResponseBuilder` to aggregate chunks into a final `ChatResponse` [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiStreamingResponseBuilder.java:45-87]().

**Sources:** [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiStreamingChatModel.java:55-127](), [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiStreamingResponseBuilder.java:45-162]()

### Embedding Model

`OpenAiEmbeddingModel` implements text embedding generation.

**Key Features:**
- **Automatic Batching**: Splits large lists into batches (default: 2048 segments) [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiEmbeddingModel.java:85-85]().
- **Dimension Specification**: Supports customizable output dimensions for models like `text-embedding-3-small` [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiEmbeddingModel.java:81-81]().
- **Retry Logic**: Configurable retries for network resilience [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiEmbeddingModel.java:84-84]().

**Sources:** [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiEmbeddingModel.java:51-91]()

### Moderation Model

`OpenAiModerationModel` detects potentially harmful content. It transforms `ModerationRequest` into the internal OpenAI format and maps the `ModerationResult` back to LangChain4j's `ModerationResponse` [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiModerationModel.java:75-93]().

**Sources:** [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiModerationModel.java:30-93]()

---

## Configuration

### Builder Pattern

All OpenAI model classes use the builder pattern for configuration.

```mermaid
graph TD
    Builder["OpenAiChatModel.builder()"]
    Auth["Authentication<br/>apiKey, organizationId, projectId"]
    Network["Network<br/>baseUrl, timeout, httpClientBuilder"]
    Model["Model Config<br/>modelName, temperature, topP, etc."]
    OpenAI["OpenAI-Specific<br/>strictTools, store"]
    Build["build() → OpenAiChatModel"]
    
    Builder --> Auth
    Builder --> Network
    Builder --> Model
    Builder --> OpenAI
    Auth --> Build
    Network --> Build
    Model --> Build
    OpenAI --> Build
```

**Sources:** [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java:70-127]()

### OpenAI-Specific Parameters

`OpenAiChatRequestParameters` extends common parameters with provider-specific options:

| Parameter | Description | File Reference |
|-----------|-------------|----------------|
| `maxCompletionTokens` | Upper limit for tokens generated, including reasoning tokens | [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java:115]() |
| `parallelToolCalls` | Enable/disable multiple tool calls in one turn | [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java:117]() |
| `strictJsonSchema` | Enforces Structured Outputs for JSON responses | [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java:62]() |
| `strictTools` | Enforces Structured Outputs for tool calling | [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java:63]() |
| `store` | Whether to store the output of the request in OpenAI dashboard | [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java:119]() |

**Sources:** [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java:97-124]()

---

## Message Transformation via OpenAiUtils

The integration converts LangChain4j's abstract message types to OpenAI's internal API format.

### Message Type Mapping

| LangChain4j Message | OpenAI API Role | Utility Function |
|---------------------|-----------------|------------------|
| `SystemMessage` | `system` | `toOpenAiMessage` [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/OpenAiUtils.java:123]() |
| `UserMessage` | `user` | `toOpenAiMessage` [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/OpenAiUtils.java:126]() |
| `AiMessage` | `assistant` | `toOpenAiMessage` [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/OpenAiUtils.java:142]() |
| `ToolExecutionResultMessage` | `tool` | `toOpenAiMessage` [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/OpenAiUtils.java:171]() |

### Content Type Support

`UserMessage` can contain multiple content types for multimodal support:
- `TextContent`: Standard text strings [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/OpenAiUtils.java:127]()
- `ImageContent`: Base64 or URL images [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/OpenAiUtils.java:135]()
- `AudioContent`: Audio data [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/OpenAiUtils.java:135]()
- `PdfFileContent`: PDF documents [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/OpenAiUtils.java:135]()

**Sources:** [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/OpenAiUtils.java:116-176]()

---

## Thinking and Reasoning

LangChain4j supports the internal reasoning process of models (like OpenAI o-series) through the `returnThinking` and `sendThinking` flags.

- **`returnThinking(true)`**: Instructs the model to return the reasoning process, which is populated in `AiMessage.thinking()` [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java:64]().
- **`sendThinking(true)`**: When sending message history back to the model, it includes the previous reasoning content to maintain context [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/OpenAiUtils.java:101-104]().

**Sources:** [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiChatModel.java:64-66](), [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/internal/OpenAiUtils.java:101-104]()

---

## Responses API

The `OpenAiResponsesChatModel` and `OpenAiResponsesStreamingChatModel` provide an alternative implementation specifically designed for the OpenAI "Responses" API. These classes use `OpenAiResponsesClient` to handle specific events during interaction.

**Sources:** [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiResponsesChatModel.java:1](), [langchain4j-open-ai/src/main/java/dev/langchain4j/model/openai/OpenAiResponsesStreamingChatModel.java:1]()

---

## Official SDK Variant

The `langchain4j-open-ai-official` module provides an integration that uses the official OpenAI Java SDK instead of LangChain4j's custom REST client.

- **Message Conversion**: Handled by `InternalOpenAiOfficialHelper`, which maps LangChain4j messages to `ChatCompletionMessageParam` [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/InternalOpenAiOfficialHelper.java:69-73]().
- **Multimodal Support**: Maps `ImageContent`, `AudioContent`, and `PdfFileContent` to official SDK content parts [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/InternalOpenAiOfficialHelper.java:132-155]().

**Sources:** [langchain4j-open-ai-official/src/main/java/dev/langchain4j/model/openaiofficial/InternalOpenAiOfficialHelper.java:69-155]()

---

# Page: Azure OpenAI Integration

# Azure OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/integrations/embedding-stores/index.md](docs/docs/integrations/embedding-stores/index.md)
- [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetriever.java](langchain4j-azure-ai-search/src/main/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetriever.java)
- [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java](langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java)
- [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStore.java](langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStore.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverIT.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverIT.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverRemovalIT.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverRemovalIT.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverTest.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverTest.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreRemovalIT.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreRemovalIT.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreTest.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreTest.java)
- [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiChatModel.java](langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiChatModel.java)
- [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiChatModelName.java](langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiChatModelName.java)
- [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiEmbeddingModel.java](langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiEmbeddingModel.java)
- [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiEmbeddingModelName.java](langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiEmbeddingModelName.java)
- [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiImageModel.java](langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiImageModel.java)
- [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiImageModelName.java](langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiImageModelName.java)
- [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiLanguageModel.java](langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiLanguageModel.java)
- [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiLanguageModelName.java](langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiLanguageModelName.java)
- [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiStreamingChatModel.java](langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiStreamingChatModel.java)
- [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiStreamingLanguageModel.java](langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiStreamingLanguageModel.java)
- [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/InternalAzureOpenAiHelper.java](langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/InternalAzureOpenAiHelper.java)
- [langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/AzureOpenAiChatModelIT.java](langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/AzureOpenAiChatModelIT.java)
- [langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/AzureOpenAiEmbeddingModelIT.java](langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/AzureOpenAiEmbeddingModelIT.java)
- [langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/AzureOpenAiImageModelIT.java](langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/AzureOpenAiImageModelIT.java)
- [langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/AzureOpenAiStreamingChatModelIT.java](langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/AzureOpenAiStreamingChatModelIT.java)
- [langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/InternalAzureOpenAiHelperTest.java](langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/InternalAzureOpenAiHelperTest.java)
- [langchain4j-azure-open-ai/src/test/script/deploy-azure-openai-models.sh](langchain4j-azure-open-ai/src/test/script/deploy-azure-openai-models.sh)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/Exceptions.java](langchain4j-core/src/main/java/dev/langchain4j/internal/Exceptions.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/RetryUtils.java](langchain4j-core/src/main/java/dev/langchain4j/internal/RetryUtils.java)
- [langchain4j-core/src/test/java/dev/langchain4j/internal/ExceptionsTest.java](langchain4j-core/src/test/java/dev/langchain4j/internal/ExceptionsTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/internal/RetryUtilsTest.java](langchain4j-core/src/test/java/dev/langchain4j/internal/RetryUtilsTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithRemovalIT.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithRemovalIT.java)
- [langchain4j/src/main/java/dev/langchain4j/service/ToolAwareRepromptExecutor.java](langchain4j/src/main/java/dev/langchain4j/service/ToolAwareRepromptExecutor.java)
- [langchain4j/src/test/java/dev/langchain4j/classification/EmbeddingModelTextClassifierIT.java](langchain4j/src/test/java/dev/langchain4j/classification/EmbeddingModelTextClassifierIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsWithDefaultValuesTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsWithDefaultValuesTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/guardrail/AiServiceGuardrailTests.java](langchain4j/src/test/java/dev/langchain4j/service/guardrail/AiServiceGuardrailTests.java)
- [langchain4j/src/test/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStoreRemovalIT.java](langchain4j/src/test/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStoreRemovalIT.java)
- [langchain4j/src/test/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStoreSerializedIT.java](langchain4j/src/test/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStoreSerializedIT.java)

</details>



This page documents the `langchain4j-azure-open-ai` module, which provides LangChain4j wrappers for OpenAI models hosted on Microsoft Azure. It covers `AzureOpenAiChatModel`, `AzureOpenAiStreamingChatModel`, `AzureOpenAiEmbeddingModel`, `AzureOpenAiImageModel`, the three supported authentication modes, and the internal `InternalAzureOpenAiHelper` utility class.

This integration is distinct from the base OpenAI integration (page [4.1]()) in that it uses the **Azure OpenAI Java SDK** (`com.azure:azure-ai-openai`) rather than a custom REST client, and requires Azure-specific configuration such as a deployment name and service version. It is best suited for teams using the Microsoft Java stack or requiring Azure Active Directory authentication.

---

## Maven Dependency

**Plain Java:**
```xml
<dependency>
    <groupId>dev.langchain4j</groupId>
    <artifactId>langchain4j-azure-open-ai</artifactId>
    <version>1.18.0</version>
</dependency>
```

**Spring Boot starter:**
```xml
<dependency>
    <groupId>dev.langchain4j</groupId>
    <artifactId>langchain4j-azure-open-ai-spring-boot-starter</artifactId>
    <version>1.18.0-beta28</version>
</dependency>
```

For Microsoft Entra ID (Azure Active Directory) authentication, also add:
```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-identity</artifactId>
    <scope>compile</scope>
</dependency>
```

Sources: [docs/docs/integrations/language-models/azure-open-ai.md:29-49](), [docs/docs/integrations/language-models/azure-open-ai.md:128-133]()

---

## Module Class Map

The diagram below shows how each public model class in the module maps to the LangChain4j core interface it implements, and which Azure SDK client it wraps internally.

**Class relationships in `langchain4j-azure-open-ai`**

```mermaid
classDiagram
    direction LR
    class ChatModel {
        <<interface>>
    }
    class StreamingChatModel {
        <<interface>>
    }
    class EmbeddingModel {
        <<interface>>
    }
    class ImageModel {
        <<interface>>
    }
    class LanguageModel {
        <<interface>>
    }

    class AzureOpenAiChatModel {
        -OpenAIClient client
    }
    class AzureOpenAiStreamingChatModel {
        -OpenAIAsyncClient client
    }
    class AzureOpenAiEmbeddingModel {
        -OpenAIClient client
    }
    class AzureOpenAiImageModel {
        -OpenAIClient client
    }
    class AzureOpenAiLanguageModel {
        -OpenAIClient client
    }

    ChatModel <|.. AzureOpenAiChatModel
    StreamingChatModel <|.. AzureOpenAiStreamingChatModel
    EmbeddingModel <|.. AzureOpenAiEmbeddingModel
    ImageModel <|.. AzureOpenAiImageModel
    LanguageModel <|.. AzureOpenAiLanguageModel
```

Sources: [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiChatModel.java:76-78](), [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiStreamingChatModel.java:95-97](), [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiEmbeddingModel.java:55-59](), [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiImageModel.java:49-49](), [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiLanguageModel.java:52-54]()

---

## Authentication

All model builders support the same three authentication strategies. The logic is centralized in `InternalAzureOpenAiHelper.setupSyncClient()` and `InternalAzureOpenAiHelper.setupAsyncClient()`.

| Method | Builder Call | Credential Type | Use Case |
|---|---|---|---|
| Azure OpenAI API key | `.apiKey("...")` | `AzureKeyCredential` | Most common; key from Azure portal |
| Non-Azure OpenAI key | `.nonAzureApiKey("...")` | `KeyCredential` | Targets `api.openai.com`; endpoint auto-set |
| Microsoft Entra ID | `.tokenCredential(new DefaultAzureCredentialBuilder().build())` | `TokenCredential` | Requires `azure-identity`; uses managed identity / service principal |

When using `nonAzureApiKey`, the endpoint is automatically set to `https://api.openai.com/v1` and a plain `KeyCredential` is used instead of `AzureKeyCredential`.

**Authentication flow in `InternalAzureOpenAiHelper`**

```mermaid
flowchart TD
    B["Builder.build()"]
    B --> C{"openAIClient\nprovided?"}
    C -->|"Yes"| D["Use provided\nOpenAIClient directly"]
    C -->|"No"| E{"Credential type?"}
    E -->|"tokenCredential != null"| F["setupSyncClient(...,\nTokenCredential)"]
    E -->|"keyCredential != null"| G["setupSyncClient(...,\nKeyCredential)"]
    E -->|"apiKey (String)"| H["setupSyncClient(...,\napiKey as String)"]
    F --> I["OpenAIClientBuilder\n.credential(TokenCredential)"]
    G --> J["OpenAIClientBuilder\n.credential(KeyCredential)"]
    H --> K["OpenAIClientBuilder\n.credential(AzureKeyCredential)"]
    I --> L["OpenAIClient / OpenAIAsyncClient"]
    J --> L
    K --> L
```

Sources: [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/InternalAzureOpenAiHelper.java:94-146](), [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiChatModel.java:94-139]()

---

## `AzureOpenAiChatModel`

Implements `ChatModel` (synchronous). Wraps `OpenAIClient` from the Azure SDK.

[langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiChatModel.java:76-93]()

### Key Builder Parameters

| Parameter | Type | Notes |
|---|---|---|
| `endpoint` | `String` | Azure resource URL, e.g. `https://{resource}.openai.azure.com/` |
| `serviceVersion` | `String` | API version, e.g. `2023-05-15`. Defaults to latest. |
| `deploymentName` | `String` | Azure deployment name (maps to model name) |
| `apiKey` / `tokenCredential` | `String` / `TokenCredential` | Authentication |
| `temperature` | `Double` | Sampling temperature |
| `topP` | `Double` | Nucleus sampling |
| `maxTokens` | `Integer` | Max output tokens (`max_tokens`) |
| `maxCompletionTokens` | `Integer` | Reasoning model output cap (`max_completion_tokens`) |
| `responseFormat` | `ResponseFormat` | JSON mode or structured output |
| `strictJsonSchema` | `Boolean` | Enforces strict adherence to JSON schema |
| `seed` | `Long` | Reproducibility seed |
| `dataSources` | `List<AzureChatExtensionConfiguration>` | Azure-specific data source extensions |
| `enhancements` | `AzureChatEnhancementConfiguration` | Azure-specific enhancement features |
| `reasoningEffort` | `ReasoningEffortValue` | Controls reasoning depth for `o`-series models |
| `logitBias` | `Map<String, Integer>` | Token likelihood bias |
| `maxRetries` | `Integer` | Number of retries (default: 2, exponential backoff) |
| `retryOptions` | `RetryOptions` | Custom Azure SDK retry policy |
| `proxyOptions` | `ProxyOptions` | HTTP proxy |
| `logRequestsAndResponses` | `boolean` | Enables Azure SDK HTTP logging |
| `listeners` | `List<ChatModelListener>` | Observability hooks |
| `supportedCapabilities` | `Set<Capability>` | Declares supported capabilities (e.g. `RESPONSE_FORMAT_JSON_SCHEMA`) |
| `openAIClient` | `OpenAIClient` | Provide a pre-built client for advanced configuration |

Sources: [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiChatModel.java:80-92](), [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiChatModel.java:257-517]()

### `chat` Execution Path

```mermaid
sequenceDiagram
    participant Caller
    participant AzureOpenAiChatModel
    participant InternalAzureOpenAiHelper
    participant OpenAIClient
    participant AzureOpenAiExceptionMapper

    Caller->>AzureOpenAiChatModel: "chat(ChatRequest)"
    AzureOpenAiChatModel->>InternalAzureOpenAiHelper: "validate(parameters)"
    AzureOpenAiChatModel->>InternalAzureOpenAiHelper: "toOpenAiMessages(messages)"
    AzureOpenAiChatModel->>InternalAzureOpenAiHelper: "toToolDefinitions / toToolChoice"
    AzureOpenAiChatModel->>InternalAzureOpenAiHelper: "toAzureOpenAiResponseFormat"
    AzureOpenAiChatModel->>AzureOpenAiExceptionMapper: "withExceptionMapper(() -> client.getChatCompletions(...))"
    AzureOpenAiExceptionMapper->>OpenAIClient: "getChatCompletions(deploymentName, ChatCompletionsOptions)"
    OpenAIClient-->>AzureOpenAiChatModel: "ChatCompletions"
    AzureOpenAiChatModel->>InternalAzureOpenAiHelper: "aiMessageFrom(chatChoice.getMessage())"
    AzureOpenAiChatModel->>InternalAzureOpenAiHelper: "tokenUsageFrom / finishReasonFrom"
    AzureOpenAiChatModel-->>Caller: "ChatResponse"
```

Sources: [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiChatModel.java:186-238]()

### Content Filtering

If the Azure content filter triggers, `chat` throws `ContentFilteredException` with the filter details from `chatChoice.getContentFilterResults()`.

Sources: [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiChatModel.java:217-227]()

---

## `AzureOpenAiStreamingChatModel`

Implements `StreamingChatModel`. Uses `OpenAIAsyncClient` and Project Reactor's `Flux` to stream tokens.

[langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiStreamingChatModel.java:95-111]()

The builder parameters are identical to `AzureOpenAiChatModel.Builder` with one difference: it accepts `openAIAsyncClient` instead of `openAIClient`.

### Streaming Execution

The `chat` method:
1. Builds `ChatCompletionsOptions` with `ChatCompletionStreamOptions.setIncludeUsage(true)` to receive token counts in the stream.
2. Subscribes to a `Flux<ChatCompletions>` from `client.getChatCompletionsStream(...)`.
3. Each delta is processed by the static `handle()` method, which:
    - Emits text via `onPartialResponse(handler, content, streamingHandle)`.
    - Assembles tool calls incrementally using `ToolCallBuilder` and emits `PartialToolCall` events.
4. On stream completion, fires `onCompleteResponse(handler, chatResponse)`.
5. Wraps the `Disposable` in `AzureOpenAiStreamingHandle` for cancellation support.

A key implementation detail: Azure OpenAI only includes the tool call `id` field at the **start** of each tool call chunk. The method `startOfNewToolCall(toolCall)` detects this to demarcate boundaries between multiple tool calls.

Sources: [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiStreamingChatModel.java:203-279](), [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiStreamingChatModel.java:337-339]()

---

## `AzureOpenAiEmbeddingModel`

Extends `DimensionAwareEmbeddingModel`. Wraps `OpenAIClient.getEmbeddings()`.

[langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiEmbeddingModel.java:55-111]()

- Processes input in batches of **16** segments to comply with Azure's API limit.
- The `dimensions` parameter can be set to request a reduced-dimension embedding.
- `knownDimension()` first checks the configured `dimensions` value, then falls back to `AzureOpenAiEmbeddingModelName.knownDimension(deploymentName)`.

Sources: [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiEmbeddingModel.java:57-57](), [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiEmbeddingModel.java:160-167]()

---

## `InternalAzureOpenAiHelper`

Package-private utility class (`@Internal`) that centralizes all conversion logic shared across the Azure model classes.

[langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/InternalAzureOpenAiHelper.java:90-93]()

### Key Static Methods

| Method | Purpose |
|---|---|
| `setupSyncClient(...)` | Builds an `OpenAIClient` from endpoint, credential, retry, and proxy options |
| `setupAsyncClient(...)` | Builds an `OpenAIAsyncClient` for streaming |
| `toOpenAiMessages(List<ChatMessage>)` | Converts LangChain4j `ChatMessage` list to `List<ChatRequestMessage>` |
| `toToolDefinitions(Collection<ToolSpecification>)` | Converts to `List<ChatCompletionsToolDefinition>` |
| `toToolChoice(ToolChoice)` | Maps `ToolChoice` enum to `ChatCompletionsToolSelection` |
| `toAzureOpenAiResponseFormat(ResponseFormat, boolean strict)` | Produces `ChatCompletionsResponseFormat` (text, JSON, or JSON schema) |
| `aiMessageFrom(ChatResponseMessage)` | Converts Azure response to LangChain4j `AiMessage` (handles both text and tool calls) |
| `tokenUsageFrom(CompletionsUsage)` | Produces `TokenUsage` |
| `finishReasonFrom(CompletionsFinishReason)` | Maps to LangChain4j `FinishReason` |
| `getOpenAIServiceVersion(String)` | Resolves `OpenAIServiceVersion` by string; falls back to latest if unknown |

Sources: [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/InternalAzureOpenAiHelper.java:94-146](), [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/InternalAzureOpenAiHelper.java:232-472]()

### Message Type Conversion

```mermaid
flowchart LR
    A["AiMessage"] -->|"toolExecutionRequests"| B["ChatRequestAssistantMessage\n+ tool_calls"]
    C["ToolExecutionResultMessage"] --> D["ChatRequestToolMessage"]
    E["SystemMessage"] --> F["ChatRequestSystemMessage"]
    G["UserMessage (text only)"] --> H["ChatRequestUserMessage (String)"]
    I["UserMessage (multipart)"] --> J["ChatRequestUserMessage\n(List of content items)"]
    J --> K["ChatMessageTextContentItem"]
    J --> L["ChatMessageImageContentItem\n(URL or data URI)"]
```

Sources: [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/InternalAzureOpenAiHelper.java:232-305]()

---

## Azure-Specific Features

### Azure Data Sources and Enhancements

`AzureOpenAiChatModel` and `AzureOpenAiStreamingChatModel` support Azure-only extensions via:

- `dataSources(List<AzureChatExtensionConfiguration>)` — enables Azure OpenAI On Your Data (e.g., Azure AI Search integration).
- `enhancements(AzureChatEnhancementConfiguration)` — enables vision enhancements and other Azure-specific additions.

These are passed directly to `ChatCompletionsOptions.setDataSources()` and `.setEnhancements()`.

Sources: [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiChatModel.java:190-205]()

### Reasoning Models (o-series)

For Azure-hosted reasoning models such as `o4-mini`, two additional parameters are supported:

- `maxCompletionTokens(Integer)` — maps to the `max_completion_tokens` field (distinct from `max_tokens`).
- `reasoningEffort(ReasoningEffortValue)` — controls reasoning depth. Values: `LOW`, `MEDIUM`, `HIGH`.

Sources: [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiChatModel.java:88-89](), [langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/AzureOpenAiChatModelIT.java:214-232]()

### Structured Outputs

To enable strict JSON schema adherence (structured outputs):
1. Set `strictJsonSchema(true)` on the builder.
2. Set `supportedCapabilities(Set.of(RESPONSE_FORMAT_JSON_SCHEMA))`.

The `strictJsonSchema` flag is passed as the `strict` boolean to `toAzureOpenAiResponseFormat`, which in turn sets `ChatCompletionsJsonSchemaResponseFormatJsonSchema.setStrict(true)`.

Sources: [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/InternalAzureOpenAiHelper.java:448-472](), [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiChatModel.java:87-87]()

---

## Azure AI Search Integration

The `langchain4j-azure-ai-search` module provides an `EmbeddingStore` implementation for Azure AI Search. This allows LangChain4j applications to use Azure AI Search as a vector database for Retrieval Augmented Generation (RAG).

The core class is `AbstractAzureAiSearchEmbeddingStore`, which handles the interaction with Azure Search Documents and Search Index clients.

[langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java:30-30]()

### Key Features

- **Index Management**: The embedding store can automatically create or update the search index if `createOrUpdateIndex` is set to `true`.
    - If an `index` is provided, its name is used.
    - If `indexName` is provided, it's used for creating a default index.
    - If neither is provided, `DEFAULT_INDEX_NAME` ("vectorsearch") is used.
    - The index schema includes fields for `id`, `content`, `content_vector`, and `metadata`.
    - `content_vector` is configured with `vectorSearchDimensions` and `vectorSearchProfileName`.
[langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java:60-127]()
- **Authentication**: Supports `AzureKeyCredential` (API key) and `TokenCredential` (Microsoft Entra ID).
[langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java:93-119]()
- **Metadata Filtering**: Supports filtering embeddings by metadata using `AzureAiSearchFilterMapper`.
[langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java:78-81]()
- **Removal Operations**: Supports removing embeddings by ID, by a collection of IDs, by filter, or removing all embeddings.
[langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithRemovalIT.java:30-176]()

### Index Schema

The default index created by `AbstractAzureAiSearchEmbeddingStore` includes:
- `id`: `STRING`, key, filterable.
- `content`: `STRING`, searchable, filterable.
- `content_vector`: `collection(SINGLE)`, searchable, with vector search dimensions and profile.
- `metadata`: `COMPLEX` type, containing `source` (STRING, filterable) and `attributes` (collection of COMPLEX, with `key` and `value` fields).
[langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java:144-166]()

### Example Usage

```java
// Example of creating an AzureAiSearchEmbeddingStore
EmbeddingModel embeddingModel = new AllMiniLmL6V2QuantizedEmbeddingModel();
AzureAiSearchEmbeddingStore embeddingStore = AzureAiSearchEmbeddingStore.builder()
        .endpoint(System.getenv("AZURE_SEARCH_ENDPOINT"))
        .apiKey(System.getenv("AZURE_SEARCH_KEY"))
        .indexName("my-vector-index")
        .dimensions(embeddingModel.dimension())
        .createOrUpdateIndex(true) // Automatically create/update index
        .build();

// Add embeddings
TextSegment segment1 = TextSegment.from("Hello world", Metadata.from("type", "greeting"));
embeddingStore.add(embeddingModel.embed(segment1).content(), segment1);

// Search embeddings
EmbeddingSearchRequest searchRequest = EmbeddingSearchRequest.builder()
        .queryEmbedding(embeddingModel.embed("greeting").content())
        .maxResults(1)
        .filter(metadataKey("type").isEqualTo("greeting"))
        .build();
EmbeddingSearchResult<TextSegment> searchResult = embeddingStore.search(searchRequest);
```

Sources: [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java:38-43](), [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java:127-131]()

---

## HTTP Client Configuration

`InternalAzureOpenAiHelper.setupOpenAIClientBuilder()` configures the Azure SDK's HTTP pipeline:

- Default HTTP client: **Netty** via `NettyAsyncHttpClientProvider`.
- A custom `HttpClientProvider` can be injected.
- Timeout applies to connect, response, read, and write (default: 60 seconds).
- Retry policy: exponential backoff. Default `maxRetries` = 2. Can override with `RetryOptions`.
- Custom headers (e.g., for tracing or routing) are appended to the `User-Agent` header list.
- HTTP body+header logging is enabled when `logRequestsAndResponses = true`.

Sources: [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/InternalAzureOpenAiHelper.java:148-207]()

---

## Legacy Language Models

The module also contains `AzureOpenAiLanguageModel` and `AzureOpenAiStreamingLanguageModel`, which wrap the older completions API (e.g., `gpt-3.5-turbo-instruct`). Their use is discouraged in favor of `AzureOpenAiChatModel`.

Sources: [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiLanguageModel.java:52-52](), [langchain4j-azure-open-ai/src/main/java/dev/langchain4j/model/azure/AzureOpenAiStreamingLanguageModel.java:57-57]()

---

# Page: Google AI Gemini Integration

# Google AI Gemini Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/integrations/language-models/google-ai-gemini.md](docs/docs/integrations/language-models/google-ai-gemini.md)
- [docs/docs/integrations/language-models/google-genai.md](docs/docs/integrations/language-models/google-genai.md)
- [langchain4j-core-jackson3/pom.xml](langchain4j-core-jackson3/pom.xml)
- [langchain4j-core-jackson3/src/main/java/dev/langchain4j/jackson3/Jackson3Defaults.java](langchain4j-core-jackson3/src/main/java/dev/langchain4j/jackson3/Jackson3Defaults.java)
- [langchain4j-core-jackson3/src/main/java/dev/langchain4j/jackson3/Jackson3JsonCodec.java](langchain4j-core-jackson3/src/main/java/dev/langchain4j/jackson3/Jackson3JsonCodec.java)
- [langchain4j-core-jackson3/src/test/java/dev/langchain4j/jackson3/Jackson3DefaultsTest.java](langchain4j-core-jackson3/src/test/java/dev/langchain4j/jackson3/Jackson3DefaultsTest.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/BaseGeminiChatModel.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/BaseGeminiChatModel.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/BatchRequestResponse.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/BatchRequestResponse.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/FinishReasonMapper.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/FinishReasonMapper.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/FunctionMapper.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/FunctionMapper.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiBatchProcessor.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiBatchProcessor.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiContent.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiContent.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiGenerateContentRequest.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiGenerateContentRequest.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiGenerateContentResponse.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiGenerateContentResponse.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiGenerationConfig.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiGenerationConfig.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiRole.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiRole.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiSafetyRating.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiSafetyRating.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiSchema.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiSchema.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiService.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiService.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiStreamingResponseBuilder.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiStreamingResponseBuilder.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiType.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiType.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiEmbeddingModel.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiEmbeddingModel.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchChatModel.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchChatModel.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchEmbeddingModel.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchEmbeddingModel.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchImageModel.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchImageModel.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModel.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModel.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatResponseMetadata.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatResponseMetadata.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiImageModel.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiImageModel.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiModelCatalog.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiModelCatalog.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModel.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModel.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiTokenCountEstimator.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiTokenCountEstimator.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/PartsAndContentsMapper.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/PartsAndContentsMapper.java)
- [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/SchemaMapper.java](langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/SchemaMapper.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/FinishReasonMapperTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/FinishReasonMapperTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/FunctionMapperTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/FunctionMapperTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GeminiEnumLocaleTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GeminiEnumLocaleTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GeminiSafetyMetadataTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GeminiSafetyMetadataTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GeminiServiceTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GeminiServiceTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GeminiStreamingResponseBuilderTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GeminiStreamingResponseBuilderTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiEmbeddingModelIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiEmbeddingModelIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiEmbeddingModelRetryTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiEmbeddingModelRetryTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchChatModelIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchChatModelIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchChatModelTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchChatModelTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchEmbeddingModelIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchEmbeddingModelIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchEmbeddingModelTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchEmbeddingModelTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchImageModelTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchImageModelTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelListenerIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelListenerIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiGoogleMapsTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiGoogleMapsTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiImageModelTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiImageModelTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelListenerIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelListenerIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiTokenCountEstimatorIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiTokenCountEstimatorIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiUrlContextTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiUrlContextTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/PartsAndContentsMapperTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/PartsAndContentsMapperTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/SchemaMapperTest.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/SchemaMapperTest.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/common/GoogleAiGeminiAiServiceIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/common/GoogleAiGeminiAiServiceIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/common/GoogleAiGeminiAiServiceWithJsonSchemaIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/common/GoogleAiGeminiAiServiceWithJsonSchemaIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/common/GoogleAiGeminiAiServiceWithToolsIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/common/GoogleAiGeminiAiServiceWithToolsIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/common/GoogleAiGeminiChatModelIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/common/GoogleAiGeminiChatModelIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/common/GoogleAiGeminiModelCatalogIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/common/GoogleAiGeminiModelCatalogIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/common/GoogleAiGeminiStreamingAiServiceIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/common/GoogleAiGeminiStreamingAiServiceIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/common/GoogleAiGeminiStreamingChatModelIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/common/GoogleAiGeminiStreamingChatModelIT.java)
- [langchain4j-google-genai/pom.xml](langchain4j-google-genai/pom.xml)
- [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiBatchChatModel.java](langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiBatchChatModel.java)
- [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiChatModel.java](langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiChatModel.java)
- [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiConfigBuilder.java](langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiConfigBuilder.java)
- [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiContentMapper.java](langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiContentMapper.java)
- [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiImageModel.java](langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiImageModel.java)
- [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiStreamingChatModel.java](langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiStreamingChatModel.java)
- [langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiBatchChatModelTest.java](langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiBatchChatModelTest.java)
- [langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiChatModelTest.java](langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiChatModelTest.java)
- [langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiChatModelThinkingIT.java](langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiChatModelThinkingIT.java)
- [langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiConfigBuilderTest.java](langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiConfigBuilderTest.java)
- [langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiContentMapperTest.java](langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiContentMapperTest.java)
- [langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiStreamingChatModelTest.java](langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiStreamingChatModelTest.java)
- [langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxExceptionMapper.java](langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxExceptionMapper.java)
- [langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/WatsonxExceptionMapperLocaleTest.java](langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/WatsonxExceptionMapperLocaleTest.java)

</details>



## Purpose and Scope

This document describes the Google AI Gemini integration within LangChain4j, which provides Java bindings for Google's Gemini models. The integration supports chat models (both synchronous and streaming), embedding models, batch processing, and token counting. It implements core LangChain4j abstractions (`ChatModel`, `StreamingChatModel`, `EmbeddingModel`) while exposing Gemini-specific features like multimodal input (images, audio, video, PDFs), thinking/reasoning, code execution, and server-side tools.

A variant implementation using the Google GenAI SDK is also available in the `langchain4j-google-genai` module.

**Sources**: [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModel.java:1-105](), [docs/docs/integrations/language-models/google-ai-gemini.md:1-50](), [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiChatModel.java:1-50]()

---

## Architecture Overview

The Gemini integration follows a layered architecture where high-level model classes delegate to a shared service layer for HTTP communication:

```mermaid
graph TB
    subgraph "Public API Layer"
        CHATMODEL["GoogleAiGeminiChatModel<br/>(ChatModel)"]
        STREAMMODEL["GoogleAiGeminiStreamingChatModel<br/>(StreamingChatModel)"]
        EMBEDMODEL["GoogleAiEmbeddingModel<br/>(EmbeddingModel)"]
        BATCHMODEL["GoogleAiGeminiBatchChatModel"]
        TOKENEST["GoogleAiGeminiTokenCountEstimator<br/>(TokenCountEstimator)"]
    end
    
    subgraph "Base Implementation"
        BASEMODEL["BaseGeminiChatModel<br/>- Configuration<br/>- Request creation<br/>- Response processing"]
    end
    
    subgraph "Service Layer"
        GEMSERVICE["GeminiService<br/>- HTTP communication<br/>- SSE streaming<br/>- Retry logic<br/>- Batch operations"]
    end
    
    subgraph "Mapping Layer"
        PARTSMAPPER["PartsAndContentsMapper<br/>- Message to GeminiContent<br/>- GeminiPart to AiMessage<br/>- Multimodal handling"]
        FUNCMAPPER["FunctionMapper<br/>- ToolSpecification to GeminiFunctionDeclaration<br/>- GeminiFunctionCall to ToolExecutionRequest"]
        SCHEMAMAPPER["SchemaMapper<br/>- JsonSchema to GeminiSchema"]
    end
    
    subgraph "Data Models"
        GENREQ["GeminiGenerateContentRequest<br/>- contents<br/>- tools<br/>- generationConfig"]
        GENRESP["GeminiGenerateContentResponse<br/>- candidates<br/>- usageMetadata"]
        GEMCONTENT["GeminiContent<br/>- parts[]<br/>- role"]
        GEMPART["GeminiPart<br/>- text<br/>- inlineData<br/>- functionCall"]
    end
    
    CHATMODEL --> BASEMODEL
    STREAMMODEL --> BASEMODEL
    BATCHMODEL --> BASEMODEL
    EMBEDMODEL --> GEMSERVICE
    TOKENEST --> GEMSERVICE
    
    BASEMODEL --> GEMSERVICE
    BASEMODEL --> PARTSMAPPER
    BASEMODEL --> FUNCMAPPER
    BASEMODEL --> SCHEMAMAPPER
    
    PARTSMAPPER --> GEMCONTENT
    PARTSMAPPER --> GEMPART
    FUNCMAPPER --> GENREQ
    SCHEMAMAPPER --> GENREQ
    
    GEMSERVICE --> GENREQ
    GEMSERVICE --> GENRESP
```

**Sources**: [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/BaseGeminiChatModel.java:38-113](), [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiService.java:47-270](), [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchChatModel.java:18-35]()

---

## Core Components

The integration consists of several key components that map to specific Java classes:

```mermaid
graph LR
    subgraph "Model Classes"
        GCM["GoogleAiGeminiChatModel"]
        GSCM["GoogleAiGeminiStreamingChatModel"]
        GBCM["GoogleAiGeminiBatchChatModel"]
        GEM["GoogleAiEmbeddingModel"]
    end
    
    subgraph "Configuration"
        BUILDER["GoogleAiGeminiChatModelBaseBuilder<br/>- apiKey<br/>- modelName<br/>- temperature, topP, topK<br/>- maxOutputTokens<br/>- responseFormat<br/>- toolConfig<br/>- thinkingConfig<br/>- mediaResolution"]
    end
    
    subgraph "Service & HTTP"
        GSVC["GeminiService<br/>generateContent()<br/>generateContentStream()<br/>batchCreate()<br/>embed()"]
        HTTPCLIENT["HttpClient<br/>(Retrofit-based)"]
    end
    
    subgraph "Message Transformation"
        PCM["PartsAndContentsMapper<br/>fromMessageToGContent()<br/>fromGPartsToAiMessage()<br/>fromContentToGPart()"]
    end
    
    subgraph "Function/Tool Handling"
        FM["FunctionMapper<br/>fromToolSpecsToGTools()<br/>toToolExecutionRequests()"]
    end
    
    BUILDER -->|builds| GCM
    BUILDER -->|builds| GSCM
    BUILDER -->|builds| GBCM
    BUILDER -->|builds| GEM
    
    GCM -->|uses| GSVC
    GSCM -->|uses| GSVC
    GBCM -->|uses| GSVC
    GEM -->|uses| GSVC
    
    GSVC -->|uses| HTTPCLIENT
    
    GCM -->|uses| PCM
    GSCM -->|uses| PCM
    GCM -->|uses| FM
    GSCM -->|uses| FM
```

**Key Classes**:

| Class | Purpose | Interface Implemented |
|-------|---------|----------------------|
| `GoogleAiGeminiChatModel` | Synchronous chat model | `ChatModel` |
| `GoogleAiGeminiStreamingChatModel` | Streaming chat model | `StreamingChatModel` |
| `GoogleAiGeminiBatchChatModel` | Batch processing for chat | - |
| `GoogleAiEmbeddingModel` | Text embedding model | `EmbeddingModel` |
| `GoogleAiGeminiTokenCountEstimator` | Token counting utility | `TokenCountEstimator` |
| `BaseGeminiChatModel` | Shared base implementation for chat variants | - |
| `GeminiService` | HTTP communication layer | - |
| `PartsAndContentsMapper` | Transformation between LangChain4j messages and Gemini content | - |

**Sources**: [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModel.java:22-35](), [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModel.java:12-21](), [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiEmbeddingModel.java:23-49](), [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/BaseGeminiChatModel.java:61-113](), [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/PartsAndContentsMapper.java:47-54]()

---

## Chat Model Implementation

### GoogleAiGeminiChatModel

The synchronous chat model implements the `ChatModel` interface and provides the `doChat()` method:

```mermaid
graph TB
    USER["User Code<br/>chatModel.chat(request)"]
    
    subgraph "GoogleAiGeminiChatModel"
        DOCHAT["doChat(ChatRequest)<br/>line 46"]
        CREATEREQ["createGenerateContentRequest()<br/>BaseGeminiChatModel:128"]
        PROCESSRESP["processResponse()<br/>BaseGeminiChatModel:224"]
    end
    
    subgraph "Request Creation"
        MSGMAP["PartsAndContentsMapper<br/>fromMessageToGContent()"]
        TOOLMAP["FunctionMapper<br/>fromToolSpecsToGTools()"]
        SCHEMAMAP["SchemaMapper<br/>fromJsonSchemaToGSchema()"]
    end
    
    subgraph "Service Layer"
        GENSVC["GeminiService<br/>generateContent()"]
        RETRY["withRetryMappingExceptions()<br/>max retries"]
    end
    
    subgraph "Response Processing"
        AIMSG["fromGPartsToAiMessage()<br/>PartsAndContentsMapper"]
        METADATA["GoogleAiGeminiChatResponseMetadata<br/>- tokenUsage<br/>- finishReason<br/>- groundingMetadata"]
    end
    
    USER --> DOCHAT
    DOCHAT --> CREATEREQ
    CREATEREQ --> MSGMAP
    CREATEREQ --> TOOLMAP
    CREATEREQ --> SCHEMAMAP
    CREATEREQ --> RETRY
    RETRY --> GENSVC
    GENSVC --> PROCESSRESP
    PROCESSRESP --> AIMSG
    PROCESSRESP --> METADATA
```

The `doChat()` method orchestrates the request-response cycle with retry logic configured via `maximumRetries` (default 2).

**Sources**: [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModel.java:46-53](), [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/BaseGeminiChatModel.java:128-168]()

### GoogleAiGeminiStreamingChatModel

The streaming model uses Server-Sent Events (SSE) to deliver responses incrementally:

```mermaid
graph TB
    USER["User Code<br/>model.chat(request, handler)"]
    
    subgraph "GoogleAiGeminiStreamingChatModel"
        DOCHAT["doChat(request, handler)<br/>line 32"]
    end
    
    subgraph "GeminiService"
        GENSTREAM["generateContentStream()<br/>line 174"]
        SSE["ServerSentEventListener<br/>onEvent(), onComplete()"]
    end
    
    subgraph "Event Processing"
        PARTIAL["Parse partial GeminiPart<br/>- text fragments<br/>- thinking fragments<br/>- tool calls"]
        AGGREGATE["Aggregate chunks<br/>- fullText<br/>- thoughts<br/>- toolCalls"]
    end
    
    subgraph "Handler Callbacks"
        ONPART["handler.onPartialResponse()"]
        ONTHINK["handler.onPartialThinking()"]
        ONTOOL["handler.onCompleteToolCall()"]
        ONCOMPLETE["handler.onCompleteResponse()"]
    end
    
    USER --> DOCHAT
    DOCHAT --> GENSTREAM
    GENSTREAM --> SSE
    SSE --> PARTIAL
    PARTIAL --> AGGREGATE
    AGGREGATE --> ONPART
    AGGREGATE --> ONTHINK
    AGGREGATE --> ONTOOL
    AGGREGATE --> ONCOMPLETE
```

The streaming implementation delegates to `GeminiService.generateContentStream()` which processes SSE events and invokes the appropriate handler callbacks.

**Sources**: [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModel.java:32-36](), [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiService.java:174-268]()

---

## Message Transformation Pipeline

The `PartsAndContentsMapper` class handles bidirectional conversion between LangChain4j message types and Gemini's internal format:

```mermaid
graph LR
    subgraph "LangChain4j Messages"
        USERMSG["UserMessage<br/>- text<br/>- contents[]"]
        AIMSG["AiMessage<br/>- text<br/>- thinking<br/>- toolExecutionRequests"]
        SYSMSG["SystemMessage<br/>- text"]
        TOOLRES["ToolExecutionResultMessage<br/>- toolName<br/>- text"]
    end
    
    subgraph "Content Types"
        TXTCNT["TextContent"]
        IMGCNT["ImageContent<br/>- image.base64Data<br/>- image.url<br/>- detailLevel"]
        AUDCNT["AudioContent"]
        VIDCNT["VideoContent"]
        PDFCNT["PdfFileContent"]
    end
    
    subgraph "PartsAndContentsMapper"
        TOGEMINI["fromMessageToGContent()<br/>line 285"]
        FROMAI["fromGPartsToAiMessage()<br/>line 182"]
        TOCONTENT["fromContentToGPart()<br/>line 59"]
    end
    
    subgraph "Gemini Format"
        GCONTENT["GeminiContent<br/>- parts[]<br/>- role"]
        GPART["GeminiPart<br/>- text<br/>- inlineData (GeminiBlob)<br/>- fileData (GeminiFileData)<br/>- functionCall<br/>- functionResponse<br/>- thought<br/>- thoughtSignature<br/>- mediaResolution"]
    end
    
    USERMSG --> TOGEMINI
    SYSMSG --> TOGEMINI
    AIMSG --> TOGEMINI
    TOOLRES --> TOGEMINI
    
    TXTCNT --> TOCONTENT
    IMGCNT --> TOCONTENT
    AUDCNT --> TOCONTENT
    VIDCNT --> TOCONTENT
    PDFCNT --> TOCONTENT
    
    TOGEMINI --> GCONTENT
    TOCONTENT --> GPART
    GCONTENT --> GPART
    GPART --> FROMAI
    FROMAI --> AIMSG
```

**Key Transformation Methods**:

| Method | Purpose | Location |
|--------|---------|----------|
| `fromMessageToGContent()` | Convert LangChain4j messages to Gemini contents | [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/PartsAndContentsMapper.java:285-369]() |
| `fromGPartsToAiMessage()` | Convert Gemini parts to `AiMessage` | [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/PartsAndContentsMapper.java:182-283]() |
| `fromContentToGPart()` | Convert individual content types to Gemini parts | [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/PartsAndContentsMapper.java:59-161]() |

The mapper handles special cases like Data URIs at [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/PartsAndContentsMapper.java:378-389]() and downloading content from HTTP URLs at [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/PartsAndContentsMapper.java:84-91]().

**Sources**: [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/PartsAndContentsMapper.java:47-406]()

---

## Multimodal Support

Gemini models support multiple input modalities (images, audio, video, PDF) through the `GeminiPart` structure.

### Input Modalities

| Content Type | Java Class | Gemini Mapping |
|--------------|------------|----------------|
| Image | `ImageContent` | `inlineData` (base64) or `fileData` (URI) |
| Audio | `AudioContent` | `inlineData` or `fileData` |
| Video | `VideoContent` | `inlineData` or `fileData` |
| PDF | `PdfFileContent` | `inlineData` or `fileData` |

**Media Resolution Control**:
The integration supports controlling media resolution levels (LOW, MEDIUM, HIGH, ULTRA_HIGH) via `mediaResolution()` in the builder. Per-part detail level mapping is supported when `mediaResolutionPerPartEnabled(true)` is set.

**Sources**: [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/PartsAndContentsMapper.java:59-161](), [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/BaseGeminiChatModel.java:80-81](), [docs/docs/integrations/language-models/google-ai-gemini.md:517-628]()

---

## Thinking and Reasoning

Gemini models support extended reasoning through "thinking" functionality:

```mermaid
graph TB
    subgraph "Configuration"
        THINKCONFIG["GeminiThinkingConfig<br/>- includeThoughts: Boolean<br/>- thinkingBudget: Integer<br/>- thinkingLevel: String"]
        RETURNTHINK["returnThinking: Boolean<br/>Store in AiMessage.thinking()"]
        SENDTHINK["sendThinking: Boolean<br/>Send previous thinking to model"]
    end
    
    subgraph "Request"
        GENCONFIG["GeminiGenerationConfig<br/>thinkingConfig"]
        PREVAIMSG["Previous AiMessage<br/>- thinking<br/>- attributes[THINKING_SIGNATURE_KEY]"]
    end
    
    subgraph "Response Processing"
        GPART["GeminiPart<br/>- text<br/>- thought: true/false<br/>- thoughtSignature"]
        SEPARATE["Separate thoughts<br/>from regular text"]
    end
    
    THINKCONFIG --> GENCONFIG
    RETURNTHINK --> SEPARATE
    SENDTHINK --> PREVAIMSG
    
    GENCONFIG --> GPART
    GPART --> SEPARATE
```

Thinking behaviors are controlled via `thinkingConfig()`, `returnThinking()`, and `sendThinking()` in the model builder. If `returnThinking(true)` is set, the reasoning trace is extracted from the Gemini response parts and stored in the `thinking()` field of the resulting `AiMessage`.

**Sources**: [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/BaseGeminiChatModel.java:73-75](), [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiThinkingConfig.java:1-49](), [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/PartsAndContentsMapper.java:226-246]()

---

## Server-Side Tools and Code Execution

The integration supports server-side capabilities that Gemini can use:

1.  **Code Execution**: Enabled via `allowCodeExecution(true)`. The model can write and execute Python code. The integration can include the code and its output in the final response if `includeCodeExecutionOutput(true)` is set.
2.  **Web Search**: Enabled via `allowGoogleSearch(true)`.
3.  **Google Maps**: Enabled via `allowGoogleMaps(true)`.
4.  **URL Context**: Enabled via `allowUrlContext(true)`.

These are mapped to `GeminiTool` definitions in the request via `FunctionMapper`.

**Sources**: [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/BaseGeminiChatModel.java:65-70](), [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/FunctionMapper.java:27-67](), [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/PartsAndContentsMapper.java:193-221]()

---

## Batch Processing

`GoogleAiGeminiBatchChatModel` provides support for asynchronous batch processing:

```mermaid
graph TB
    subgraph "Batch Operations"
        CREATE_INLINE["createBatchInline()<br/>List of ChatRequests"]
        CREATE_FILE["createBatchFromFile()<br/>GeminiFile (JSONL)"]
        RETRIEVE["retrieveBatchResults()"]
        CANCEL["cancelBatchJob()"]
    end
    
    subgraph "GeminiService"
        BATCH_CREATE["batchCreate()<br/>GeminiService:107"]
        BATCH_RETRIEVE["batchRetrieveBatch()<br/>GeminiService:126"]
    end
    
    subgraph "Response Types"
        INCOMPLETE["BatchIncomplete<br/>(Pending/Running)"]
        SUCCESS["BatchSuccess<br/>(Results)"]
        ERROR["BatchError"]
    end
    
    CREATE_INLINE --> BATCH_CREATE
    CREATE_FILE --> BATCH_CREATE
    RETRIEVE --> BATCH_RETRIEVE
    
    BATCH_RETRIEVE --> INCOMPLETE
    BATCH_RETRIEVE --> SUCCESS
    BATCH_RETRIEVE --> ERROR
```

Batches can be created inline from a list of `ChatRequest` objects or from a JSONL file previously uploaded via the `GeminiFiles` API. The results are retrieved by polling the batch status until it reaches `BATCH_STATE_SUCCEEDED`.

**Sources**: [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchChatModel.java:18-125](), [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GeminiService.java:107-152](), [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiBatchChatModelIT.java:37-121]()

---

## Embedding and Token Counting

### GoogleAiEmbeddingModel
Supports generating vector embeddings for text. It includes automatic batching of segments (max 100 per request) to optimize API usage.

| Feature | Description |
|---------|-------------|
| Task Types | Supports `RETRIEVAL_QUERY`, `RETRIEVAL_DOCUMENT`, `SEMANTIC_SIMILARITY`, etc. |
| Dimensionality | Optional `outputDimensionality` configuration. |
| Batching | Automatically splits large lists of segments into batches of 100. |

**Sources**: [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiEmbeddingModel.java:23-97,126-134]()

### GoogleAiGeminiTokenCountEstimator
Provides accurate token counts by calling the Gemini `countTokens` endpoint. It handles text, messages, and tool specifications.

**Sources**: [langchain4j-google-ai-gemini/src/main/java/dev/langchain4j/model/googleai/GoogleAiGeminiTokenCountEstimator.java:21-96]()

---

## Google GenAI SDK Variant

The `langchain4j-google-genai` module provides an alternative integration using the official Google GenAI SDK. This variant offers similar functionality to the `langchain4j-google-ai-gemini` module but leverages the SDK's client for communication.

**Key Classes**:

*   `GoogleGenAiChatModel`: Synchronous chat model.
*   `GoogleGenAiStreamingChatModel`: Streaming chat model.
*   `GoogleGenAiBatchChatModel`: Batch processing for chat.
*   `GoogleGenAiContentMapper`: Handles message transformation between LangChain4j and the GenAI SDK's types.

**Message Transformation**:
The `GoogleGenAiContentMapper` class performs the conversion between LangChain4j `ChatMessage` objects and the GenAI SDK's `Content` and `Part` types. It supports various content types including text, images, audio, video, and PDF files.

```mermaid
graph LR
    subgraph "LangChain4j Messages"
        L4J_USERMSG["UserMessage"]
        L4J_AIMSG["AiMessage"]
        L4J_SYSMSG["SystemMessage"]
        L4J_TOOLRES["ToolExecutionResultMessage"]
    end
    
    subgraph "Google GenAI SDK Types"
        GENAI_CONTENT["com.google.genai.types.Content"]
        GENAI_PART["com.google.genai.types.Part"]
        GENAI_BLOB["com.google.genai.types.Blob"]
        GENAI_FUNCTIONCALL["com.google.genai.types.FunctionCall"]
        GENAI_FUNCTIONRESPONSE["com.google.genai.types.FunctionResponse"]
    end
    
    subgraph "GoogleGenAiContentMapper"
        TO_GENAI_CONTENT["toContents()<br/>line 129"]
        TO_SYSTEM_INSTRUCTION["toSystemInstruction()<br/>line 113"]
        FROM_GENAI_CANDIDATE["fromCandidateToAiMessage()<br/>line 270"]
    end
    
    L4J_USERMSG --> TO_GENAI_CONTENT
    L4J_AIMSG --> TO_GENAI_CONTENT
    L4J_SYSMSG --> TO_SYSTEM_INSTRUCTION
    L4J_TOOLRES --> TO_GENAI_CONTENT
    
    TO_GENAI_CONTENT --> GENAI_CONTENT
    TO_SYSTEM_INSTRUCTION --> GENAI_CONTENT
    
    GENAI_CONTENT --> GENAI_PART
    GENAI_PART --> GENAI_BLOB
    GENAI_PART --> GENAI_FUNCTIONCALL
    GENAI_PART --> GENAI_FUNCTIONRESPONSE
    
    GENAI_CONTENT --> FROM_GENAI_CANDIDATE
    FROM_GENAI_CANDIDATE --> L4J_AIMSG
```

The `GoogleGenAiContentMapper` handles the conversion of various media types, including images, audio, video, and PDF files, by mapping them to `Blob` or `FileData` parts within the GenAI SDK's `Content` structure. It also manages the conversion of tool calls and responses.

**Sources**: [docs/docs/integrations/language-models/google-genai.md:1-37](), [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiChatModel.java:1-50](), [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiStreamingChatModel.java:49-132](), [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiBatchChatModel.java:1-35](), [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiContentMapper.java:46-153](), [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiContentMapper.java:270-360]()

---

# Page: AWS Bedrock Integration

# AWS Bedrock Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/integrations/language-models/amazon-bedrock.md](docs/docs/integrations/language-models/amazon-bedrock.md)
- [docs/docs/integrations/language-models/hugging-face.md](docs/docs/integrations/language-models/hugging-face.md)
- [docs/docs/integrations/language-models/jlama.md](docs/docs/integrations/language-models/jlama.md)
- [docs/docs/integrations/language-models/local-ai.md](docs/docs/integrations/language-models/local-ai.md)
- [docs/docs/integrations/language-models/mistral-ai.md](docs/docs/integrations/language-models/mistral-ai.md)
- [docs/docs/integrations/language-models/qianfan.md](docs/docs/integrations/language-models/qianfan.md)
- [docs/docs/integrations/language-models/workers-ai.md](docs/docs/integrations/language-models/workers-ai.md)
- [docs/docs/integrations/language-models/zhipu-ai.md](docs/docs/integrations/language-models/zhipu-ai.md)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockCachePointPlacement.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockCachePointPlacement.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatModel.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatModel.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatRequestParameters.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatRequestParameters.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockCohereEmbeddingModel.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockCohereEmbeddingModel.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockCohereEmbeddingResponse.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockCohereEmbeddingResponse.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockGuardrailConfiguration.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockGuardrailConfiguration.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockServiceTier.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockServiceTier.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModel.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModel.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockTitanEmbeddingModel.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockTitanEmbeddingModel.java)
- [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/GuardrailAssessmentSummary.java](langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/GuardrailAssessmentSummary.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockChatModelIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockChatModelIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockChatRequestParametersTest.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockChatRequestParametersTest.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockCohereEmbeddingModelIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockCohereEmbeddingModelIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockCohereEmbeddingModelTest.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockCohereEmbeddingModelTest.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockEmbeddingIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockEmbeddingIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockGuardrailConfigurationTest.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockGuardrailConfigurationTest.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockGuardrailIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockGuardrailIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockPromptCachingIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockPromptCachingIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockStreamingGuardrailIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockStreamingGuardrailIT.java)
- [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiBatchEmbeddingModel.java](langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiBatchEmbeddingModel.java)
- [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiBatchImageModel.java](langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiBatchImageModel.java)
- [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiEmbeddingModel.java](langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiEmbeddingModel.java)
- [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiExceptionMapper.java](langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiExceptionMapper.java)
- [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiFiles.java](langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiFiles.java)
- [langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiTokenCountEstimator.java](langchain4j-google-genai/src/main/java/dev/langchain4j/model/google/genai/GoogleGenAiTokenCountEstimator.java)
- [langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiEmbeddingModelTest.java](langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiEmbeddingModelTest.java)

</details>



This document describes the AWS Bedrock integration in LangChain4j, which provides access to foundation models hosted on Amazon Bedrock via the Converse API. The integration supports both synchronous and streaming chat models with AWS-specific features including prompt caching, guardrails, service tiers, and reasoning (thinking) capabilities.

---

## Architecture Overview

The Bedrock integration follows the standard LangChain4j provider pattern. The core logic is centralized in `AbstractBedrockChatModel`, which handles message conversion, tool configuration, and parameter mapping for the AWS SDK.

**Diagram: Bedrock Integration Architecture**

```mermaid
graph TB
    subgraph "LangChain4j Core"
        ChatModel["ChatModel Interface"]
        StreamingChatModel["StreamingChatModel Interface"]
        ChatRequest["ChatRequest"]
        ChatResponse["ChatResponse"]
    end
    
    subgraph "Bedrock Integration Module"
        AbstractBedrockChatModel["AbstractBedrockChatModel<br/>Message conversion<br/>Cache point management<br/>Guardrail handling"]
        BedrockChatModel["BedrockChatModel<br/>doChat() implementation"]
        BedrockStreamingChatModel["BedrockStreamingChatModel<br/>doChat() with handler"]
        BedrockChatRequestParameters["BedrockChatRequestParameters<br/>promptCaching<br/>guardrailConfiguration<br/>serviceTier"]
    end
    
    subgraph "AWS SDK v2 (Bedrock Runtime)"
        BedrockRuntimeClient["BedrockRuntimeClient<br/>converse()"]
        BedrockRuntimeAsyncClient["BedrockRuntimeAsyncClient<br/>converseStream()"]
        ConverseRequest["ConverseRequest"]
        ConverseResponse["ConverseResponse"]
    end
    
    ChatModel -.-> BedrockChatModel
    StreamingChatModel -.-> BedrockStreamingChatModel
    BedrockChatModel --"extends"--> AbstractBedrockChatModel
    BedrockStreamingChatModel --"extends"--> AbstractBedrockChatModel
    
    ChatRequest --> BedrockChatRequestParameters
    
    BedrockChatModel --> BedrockRuntimeClient
    BedrockStreamingChatModel --> BedrockRuntimeAsyncClient
    
    BedrockChatModel --"builds"--> ConverseRequest
    BedrockStreamingChatModel --"builds"--> ConverseRequest
```

**Sources:** [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatModel.java:28-152](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModel.java:54-269](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:108-140]()

---

## Basic Usage

### BedrockChatModel

The `BedrockChatModel` provides synchronous chat functionality. It uses the `BedrockRuntimeClient` to execute the `converse` method [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatModel.java:55](). It maps standard LangChain4j responses to `BedrockChatResponseMetadata` which includes AWS-specific fields like `guardrailAssessmentSummary` [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatModel.java:59-65]().

```java
BedrockChatModel model = BedrockChatModel.builder()
    .modelId("us.amazon.nova-lite-v1:0")
    .region(Region.US_EAST_1)
    .timeout(Duration.ofMinutes(1))
    .maxRetries(2)
    .build();

ChatResponse response = model.chat(UserMessage.from("Hello"));
```

**Sources:** [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatModel.java:49-67](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatModel.java:119-131]()

### BedrockStreamingChatModel

The `BedrockStreamingChatModel` provides token-by-token delivery using the `BedrockRuntimeAsyncClient`. It implements the `doChat` method which translates the stream events (like `ContentBlockDeltaEvent` and `MessageStartEvent`) into LangChain4j handler callbacks [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModel.java:105-150](). It uses a `ConverseResponseFromStreamBuilder` to aggregate the full response for metadata calculation [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModel.java:82]().

```java
BedrockStreamingChatModel model = BedrockStreamingChatModel.builder()
    .modelId("us.amazon.nova-lite-v1:0")
    .build();

model.chat("Explain quantum physics", new StreamingChatResponseHandler() {
    @Override
    public void onPartialResponse(String partialResponse) {
        System.out.print(partialResponse);
    }
});
```

**Sources:** [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModel.java:77-160](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModel.java:82-83]()

---

## Prompt Caching

AWS Bedrock supports prompt caching to reduce latency and costs. The integration allows placing cache points at specific locations in the conversation via the `BedrockCachePointPlacement` enum [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockCachePointPlacement.java:1-46]().

**Diagram: Cache Point Placement Flow**

```mermaid
graph LR
    subgraph "Input Components"
        SM["SystemMessage"]
        UM["UserMessage"]
        TS["ToolSpecifications"]
    end
    
    subgraph "BedrockCachePointPlacement"
        P1["AFTER_SYSTEM"]
        P2["AFTER_USER_MESSAGE"]
        P3["AFTER_LAST_USER_MESSAGE"]
        P4["AFTER_TOOLS"]
    end
    
    P1 -->|"Injects CachePointBlock"| ConvReq["ConverseRequest"]
    P2 -->|"Injects CachePointBlock"| ConvReq
    P3 -->|"Injects CachePointBlock"| ConvReq
    P4 -->|"Injects CachePointBlock"| ConvReq
```

**Sources:** [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockCachePointPlacement.java:1-46](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:116-127]()

### Configuring Prompt Caching

Enable prompt caching via `BedrockChatRequestParameters`. Supported models include Claude 3.5 Sonnet, Claude 3.5 Haiku, and Amazon Nova [docs/docs/integrations/language-models/amazon-bedrock.md:148-158]().

```java
BedrockChatRequestParameters params = BedrockChatRequestParameters.builder()
    .promptCaching(BedrockCachePointPlacement.AFTER_SYSTEM)
    .build();

BedrockChatModel model = BedrockChatModel.builder()
    .modelId("amazon.nova-micro-v1:0")
    .defaultRequestParameters(params)
    .build();
```

AWS Bedrock limits total cache points to **4 per request** [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:118](). The integration validates this in `AbstractBedrockChatModel.validateTotalCachePoints` before sending the request [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:531-551]().

**Sources:** [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatRequestParameters.java:159-173](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:531-551]()

---

## Guardrails Integration

AWS Bedrock Guardrails provide input and output filtering (PII detection, topic blocking, etc.). The integration captures assessment results in the response metadata [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatModel.java:64]().

### Configuration

```java
BedrockGuardrailConfiguration guardrailConfig = BedrockGuardrailConfiguration.builder()
    .guardrailIdentifier("my-guardrail-id")
    .guardrailVersion("1")
    .build();

BedrockChatRequestParameters params = BedrockChatRequestParameters.builder()
    .bedrockGuardrailConfiguration(guardrailConfig)
    .build();
```

### Assessment Summary
The response metadata contains a `GuardrailAssessmentSummary`, which includes lists of `inputAssessments` and `outputAssessments` if any policies (CONTENT, SENSITIVE, TOPIC, WORD) were triggered [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/GuardrailAssessmentSummary.java:1-72]().

**Sources:** [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockGuardrailConfiguration.java:11-91](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/GuardrailAssessmentSummary.java:1-72](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:13-17]()

---

## Service Tiers

The integration supports AWS Bedrock service tiers (`PRIORITY`, `DEFAULT`, `FLEX`). This is configured via `BedrockServiceTier` in the request parameters to manage throughput and latency trade-offs [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockServiceTier.java:1-39]().

```java
BedrockChatRequestParameters params = BedrockChatRequestParameters.builder()
    .serviceTier(BedrockServiceTier.FLEX)
    .build();
```

**Sources:** [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockServiceTier.java:1-39](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatRequestParameters.java:21-29]()

---

## Thinking (Reasoning) Configuration

Models like Claude 3.7 and Nova support extended reasoning (thinking). LangChain4j provides specific configuration for this:

- **Legacy Reasoning**: `enableReasoning(Integer tokenBudget)` sets a fixed token budget in `additionalModelRequestFields` [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatRequestParameters.java:121-131]().
- **Adaptive Reasoning**: `enableAdaptiveReasoning(String effort)` (for Claude 4.7+) allows setting an effort level (`low`, `medium`, `high`) [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatRequestParameters.java:144-156]().
- **Builder Controls**: `returnThinking(Boolean)` determines if reasoning is extracted into `AiMessage.thinking()`, while `sendThinking(Boolean)` controls if signatures are forwarded in follow-up turns [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:112-114]().

**Sources:** [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockChatRequestParameters.java:121-156](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:112-114]()

---

## Tool Use and Structured Outputs

### Tool Use
Bedrock models support function calling via the `ToolConfiguration`. The integration maps LangChain4j `ToolSpecification` to Bedrock `Tool` objects using `AwsDocumentConverter` [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AwsDocumentConverter.java:108-112](). Streaming models handle partial tool calls via `ToolCallBuilder` [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModel.java:83]().

**Sources:** [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:478-529](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModel.java:116-121](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AwsDocumentConverter.java:108-112]()

### JSON Schema
Structured outputs are supported using the `ResponseFormat` API. The integration converts `JsonSchema` into Bedrock's `OutputConfig` and `OutputFormat` of type `JSON_SCHEMA` [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:319-341]().

**Sources:** [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:319-341](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/Utils.java:15-30]()

---

## Embedding Models

LangChain4j supports Bedrock embedding models including Titan and Cohere. The `BedrockCohereEmbeddingModel` supports both English and Multilingual v3 variants and handles batching via `maxSegmentsPerBatch` [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockCohereEmbeddingModel.java:69-94]().

```java
BedrockCohereEmbeddingModel embeddingModel = BedrockCohereEmbeddingModel.builder()
    .model(COHERE_EMBED_ENGLISH_V3)
    .inputType(SEARCH_QUERY)
    .build();
```

**Sources:** [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockCohereEmbeddingModel.java:38-57](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/BedrockTitanEmbeddingModel.java:23-45]()

---

## Technical Details: AbstractBedrockChatModel

`AbstractBedrockChatModel` serves as the architectural backbone. Key responsibilities include:

1.  **Message Transformation**: Converting `ChatMessage` (System, User, AI, Tool) into Bedrock `Message` and `SystemContentBlock` objects [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:382-476]().
2.  **Inference Configuration**: Mapping temperature, topP, and maxTokens to Bedrock `InferenceConfiguration` [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:305-317]().
3.  **Multimodal Handling**: Converting `ImageContent` and `PdfFileContent` into `ImageBlock` and `DocumentBlock` (using `DocumentFormat.PDF`) [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockChatModelIT.java:42-57]().
4.  **Metadata Extraction**: Mapping Bedrock `Usage` to `BedrockTokenUsage` and `StopReason` to `FinishReason` [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:553-615]().

**Sources:** [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:239-303](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:382-476](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:648-670](), [langchain4j-bedrock/src/main/java/dev/langchain4j/model/bedrock/AbstractBedrockChatModel.java:553-615]()

---

# Page: Anthropic Integration

# Anthropic Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/integrations/language-models/anthropic.md](docs/docs/integrations/language-models/anthropic.md)
- [langchain4j-anthropic/revapi.json](langchain4j-anthropic/revapi.json)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModel.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModel.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModelName.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModelName.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatRequestParameters.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatRequestParameters.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModel.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModel.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/InternalAnthropicHelper.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/InternalAnthropicHelper.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicContent.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicContent.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicCreateMessageRequest.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicCreateMessageRequest.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicCreateMessageResponse.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicCreateMessageResponse.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicDelta.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicDelta.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicError.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicError.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicImageContent.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicImageContent.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicImageContentSource.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicImageContentSource.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicMessage.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicMessage.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicMessageContent.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicMessageContent.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicPdfContent.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicPdfContent.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicPdfContentSource.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicPdfContentSource.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicResponseMessage.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicResponseMessage.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicStreamingException.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicStreamingException.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicTextContent.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicTextContent.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicTool.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicTool.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicToolResultContent.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicToolResultContent.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicToolSchema.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicToolSchema.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicToolUseContent.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicToolUseContent.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicUsage.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicUsage.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/client/AnthropicClient.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/client/AnthropicClient.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/client/DefaultAnthropicClient.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/client/DefaultAnthropicClient.java)
- [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java](langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java)
- [langchain4j-anthropic/src/main/resources/META-INF/native-image/dev.langchain4j/langchain4j-anthropic/reflect-config.json](langchain4j-anthropic/src/main/resources/META-INF/native-image/dev.langchain4j/langchain4j-anthropic/reflect-config.json)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelListenerIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelListenerIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelThinkingIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelThinkingIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatRequestParametersTest.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatRequestParametersTest.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicMapperTest.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicMapperTest.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicSkillsTest.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicSkillsTest.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModelIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModelIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModelListenerIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModelListenerIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModelThinkingIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModelThinkingIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/common/AnthropicAiServiceWithToolsIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/common/AnthropicAiServiceWithToolsIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/common/AnthropicChatModelIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/common/AnthropicChatModelIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/common/AnthropicStreamingChatModelIT.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/common/AnthropicStreamingChatModelIT.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/internal/api/AnthropicPdfContentSourceTest.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/internal/api/AnthropicPdfContentSourceTest.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/internal/api/AnthropicPdfContentTest.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/internal/api/AnthropicPdfContentTest.java)
- [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/internal/client/DefaultAnthropicClientTest.java](langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/internal/client/DefaultAnthropicClientTest.java)
- [langchain4j-anthropic/src/test/resources/test-file.pdf](langchain4j-anthropic/src/test/resources/test-file.pdf)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockChatModelThinkingIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockChatModelThinkingIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModelThinkingIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/BedrockStreamingChatModelThinkingIT.java)
- [langchain4j-vertex-ai-anthropic/pom.xml](langchain4j-vertex-ai-anthropic/pom.xml)
- [langchain4j-vertex-ai-anthropic/src/main/java/dev/langchain4j/model/vertexai/anthropic/internal/ValidationUtils.java](langchain4j-vertex-ai-anthropic/src/main/java/dev/langchain4j/model/vertexai/anthropic/internal/ValidationUtils.java)
- [langchain4j-vertex-ai-anthropic/src/main/java/dev/langchain4j/model/vertexai/anthropic/internal/api/AnthropicRequest.java](langchain4j-vertex-ai-anthropic/src/main/java/dev/langchain4j/model/vertexai/anthropic/internal/api/AnthropicRequest.java)
- [langchain4j-vertex-ai-anthropic/src/main/java/dev/langchain4j/model/vertexai/anthropic/internal/api/AnthropicResponse.java](langchain4j-vertex-ai-anthropic/src/main/java/dev/langchain4j/model/vertexai/anthropic/internal/api/AnthropicResponse.java)
- [langchain4j-vertex-ai-anthropic/src/main/java/dev/langchain4j/model/vertexai/anthropic/internal/api/AnthropicTool.java](langchain4j-vertex-ai-anthropic/src/main/java/dev/langchain4j/model/vertexai/anthropic/internal/api/AnthropicTool.java)
- [langchain4j-vertex-ai-anthropic/src/main/java/dev/langchain4j/model/vertexai/anthropic/internal/api/AnthropicToolChoice.java](langchain4j-vertex-ai-anthropic/src/main/java/dev/langchain4j/model/vertexai/anthropic/internal/api/AnthropicToolChoice.java)
- [langchain4j-vertex-ai-anthropic/src/main/java/dev/langchain4j/model/vertexai/anthropic/internal/api/AnthropicUsage.java](langchain4j-vertex-ai-anthropic/src/main/java/dev/langchain4j/model/vertexai/anthropic/internal/api/AnthropicUsage.java)
- [langchain4j-vertex-ai-anthropic/src/test/java/dev/langchain4j/model/vertexai/anthropic/VertexAiAnthropicChatModelIT.java](langchain4j-vertex-ai-anthropic/src/test/java/dev/langchain4j/model/vertexai/anthropic/VertexAiAnthropicChatModelIT.java)
- [langchain4j-vertex-ai-anthropic/src/test/java/dev/langchain4j/model/vertexai/anthropic/VertexAiAnthropicCustomCredentialsIT.java](langchain4j-vertex-ai-anthropic/src/test/java/dev/langchain4j/model/vertexai/anthropic/VertexAiAnthropicCustomCredentialsIT.java)
- [langchain4j-vertex-ai-anthropic/src/test/java/dev/langchain4j/model/vertexai/anthropic/VertexAiAnthropicErrorHandlingIT.java](langchain4j-vertex-ai-anthropic/src/test/java/dev/langchain4j/model/vertexai/anthropic/VertexAiAnthropicErrorHandlingIT.java)
- [langchain4j-vertex-ai-anthropic/src/test/java/dev/langchain4j/model/vertexai/anthropic/VertexAiAnthropicFixtures.java](langchain4j-vertex-ai-anthropic/src/test/java/dev/langchain4j/model/vertexai/anthropic/VertexAiAnthropicFixtures.java)
- [langchain4j-vertex-ai-anthropic/src/test/java/dev/langchain4j/model/vertexai/anthropic/VertexAiAnthropicStreamingChatModelIT.java](langchain4j-vertex-ai-anthropic/src/test/java/dev/langchain4j/model/vertexai/anthropic/VertexAiAnthropicStreamingChatModelIT.java)
- [langchain4j/src/test/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandlerIT.java](langchain4j/src/test/java/dev/langchain4j/model/chat/response/StreamingChatResponseHandlerIT.java)

</details>



## Purpose and Scope

The `langchain4j-anthropic` module provides a high-performance Java integration for Anthropic's Claude series of models. It implements the standard `ChatModel` and `StreamingChatModel` interfaces, allowing Claude to be used interchangeably with other providers or within the AI Services framework.

Key capabilities include:
- **Comprehensive Model Support**: Support for Claude 3.5 Sonnet, Claude 3 Opus, and Claude 3 Haiku via `AnthropicChatModelName`, as well as newer Claude 4.5 and 4.6 models [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelIT.java:6-8]().
- **Advanced Tooling**: Support for function calling with parallel execution toggling and named tool forcing [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModel.java:131-134]().
- **Prompt Caching**: Cost-efficient caching for system messages and tool specifications to reduce latency and input token costs [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModel.java:133-134]().
- **Extended Thinking**: Support for Claude's "thinking" blocks, enabling the model to output its reasoning process with configurable token budgets [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModel.java:135-136]().
- **Multimodal Inputs**: Handling of base64-encoded images and PDF documents via `PdfFileContent` [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:30]().
- **Server Tools**: Support for native Anthropic tools like web search and code execution [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicServerTool.java:1-10]().
- **Agent Skills**: Integration with Anthropic's Agent Skills framework, allowing Claude to utilize specialized capabilities like code execution in a secure container [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/InternalAnthropicHelper.java:39-51]().

Sources: [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModel.java:49-66](), [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModel.java:46-62]()

## Architecture and Data Flow

The integration follows a decoupled architecture where the public model classes delegate to an internal HTTP client and mapper system.

### Component Relationship

```mermaid
graph TD
    subgraph "Public API Space"
        ACM["AnthropicChatModel"]
        ASCM["AnthropicStreamingChatModel"]
    end

    subgraph "Internal Logic Space"
        IAH["InternalAnthropicHelper"]
        AM["AnthropicMapper"]
    end

    subgraph "Communication Layer"
        AC["AnthropicClient (Abstract)"]
        DAC["DefaultAnthropicClient"]
        HC["HttpClient (langchain4j-http-client)"]
    end

    ACM --> IAH
    ASCM --> IAH
    IAH -- "toAnthropicMessages" --> AM
    ACM --> AC
    ASCM --> AC
    AC --> DAC
    DAC --> HC
```

Sources: [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModel.java:84-121](), [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/client/DefaultAnthropicClient.java:128-140]()

### Data Mapping Flow

The `AnthropicMapper` is the central class responsible for translating LangChain4j's domain objects into Anthropic's wire format.

```mermaid
graph LR
    subgraph "Natural Language Space (langchain4j-core)"
        UM["UserMessage"]
        AMsg["AiMessage"]
        TS["ToolSpecification"]
        TER["ToolExecutionRequest"]
        TERM["ToolExecutionResultMessage"]
        SM["SystemMessage"]
        IFC["ImageContent"]
        PFC["PdfFileContent"]
    end

    subgraph "Code Entity Space (langchain4j-anthropic)"
        AMap["AnthropicMapper"]
        AMC["AnthropicMessageContent"]
        AT["AnthropicTool"]
        ATSC["AnthropicToolSchema"]
        ATUC["AnthropicToolUseContent"]
        ATRC["AnthropicToolResultContent"]
        ATC["AnthropicTextContent"]
        AIC["AnthropicImageContent"]
        APFC["AnthropicPdfContent"]
        ATHC["AnthropicThinkingContent"]
        ARTHC["AnthropicRedactedThinkingContent"]
    end

    UM -- "toAnthropicMessages()" --> AMap
    AMsg -- "toAnthropicMessages()" --> AMap
    TS -- "toAnthropicTools()" --> AMap
    TER -- "toAnthropicToolUseContent()" --> AMap
    TERM -- "toAnthropicToolResultContent()" --> AMap
    SM -- "toAnthropicSystemPrompt()" --> AMap
    IFC -- "toAnthropicImageContent()" --> AMap
    PFC -- "toAnthropicPdfContent()" --> AMap
    ATHC -- "toAnthropicThinkingContent()" --> AMap
    ARTHC -- "toAnthropicRedactedThinkingContent()" --> AMap

    AMap -- "creates" --> AMC
    AMC -- "includes" --> ATC
    AMC -- "includes" --> AIC
    AMC -- "includes" --> APFC
    AMC -- "includes" --> ATUC
    AMC -- "includes" --> ATRC
    AMC -- "includes" --> ATHC
    AMC -- "includes" --> ARTHC
    AMap -- "creates" --> AT
    AT -- "parameters" --> ATSC
```

Sources: [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:127-130](), [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:353-370](), [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:116-128](), [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:149-152](), [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:178-181](), [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:204-225](), [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:227-238]()

## Key Implementation Details

### Message Conversion
Anthropic uses a specific structure where `SystemMessage` is sent as a top-level `system` parameter, while `UserMessage` and `AiMessage` populate the `messages` array [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:97-120]().

- **Prompt Caching**: System messages and tools can be flagged for caching. If `cacheSystemMessages` is true, the `cache_control` attribute is added to the system prompt [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:254-265]().
- **Thinking Blocks**: When `sendThinking` is enabled, `AiMessage` content containing thinking signatures is mapped to `AnthropicThinkingContent` blocks [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:204-225]().
- **PDF Support**: `PdfFileContent` is converted to `AnthropicPdfContent` which handles the base64 data and `application/pdf` media type [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:178-181]().
- **Mid-Conversation System Messages**: If enabled, system messages appearing after the conversation has started are emitted inline with a `system` role [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:112-119]().

### Tool and Server Tool Support
The integration supports standard `ToolSpecification`, Anthropic-specific `AnthropicServerTool`, and the new Agent Skills.

- **Parallel Tool Use**: Can be disabled via `disableParallelToolUse(true)`, which maps to `tool_choice` type `tool` in the Anthropic API [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:434-452]().
- **Server Tools**: Native tools like `web_search_20250305` are provided via the `serverTools` list. Results can be returned in `AiMessage` attributes under the `server_tool_results` key [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/mapper/AnthropicMapper.java:81-82]().
- **Agent Skills**: Managed skills (e.g., code execution) are handled via the `container` block in the request. The integration automatically injects the required `code_execution` server tool when skills are present [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/InternalAnthropicHelper.java:149-152]().

### Token Usage Tracking
Anthropic provides detailed token metrics, including cache hits/misses. `AnthropicTokenUsage` captures these specific fields:
- `cacheCreationInputTokens()`: Tokens used to create a new cache entry.
- `cacheReadInputTokens()`: Tokens saved by reading from an existing cache.

Sources: [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicTokenUsage.java:11-15](), [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicChatModelIT.java:117-127]()

## Advanced Features

### Cache Diagnostics
When `returnCacheDiagnostics` is enabled, the model returns an `AnthropicCacheDiagnostics` object within the response metadata. This includes information about cache hits, misses, and the reason for misses (e.g., `NOT_FOUND`, `OVERLOADED`) [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicCacheDiagnostics.java:9-12]().

### Streaming Reasoning
`AnthropicStreamingChatModel` handles SSE (Server-Sent Events) through `DefaultAnthropicClient`. It processes `content_block_start` and `content_block_delta` events to deliver partial text, thinking blocks (via `onPartialThinking`), and tool calls to the `StreamingChatResponseHandler` [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/client/DefaultAnthropicClient.java:9-10]().

### Custom Parameters
Users can pass arbitrary parameters to the Anthropic API using `customParameters(Map<String, Object>)`. These are serialized into the JSON request body [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/internal/api/AnthropicCreateMessageRequest.java:219-222](). This is used to support new API features like `output_config` for effort levels [langchain4j-anthropic/src/test/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModelIT.java:105]().

### Vertex AI Anthropic Variant
The `langchain4j-vertex-ai-anthropic` module provides an integration for Anthropic models hosted on Google Cloud's Vertex AI. This variant leverages Vertex AI's infrastructure for authentication, regional endpoints, and potentially other platform-specific features, while still using the core Anthropic API for message formatting and interaction. It offers `VertexAiAnthropicChatModel` and `VertexAiAnthropicStreamingChatModel` which mirror the functionality of their direct Anthropic counterparts but route requests through Vertex AI.

Sources: [langchain4j-vertex-ai-anthropic/src/test/java/dev/langchain4j/model/vertexai/anthropic/VertexAiAnthropicChatModelIT.java](), [langchain4j-vertex-ai-anthropic/src/test/java/dev/langchain4j/model/vertexai/anthropic/VertexAiAnthropicStreamingChatModelIT.java]()

## Configuration Table

| Parameter | Type | Description |
|---|---|---|
| `apiKey` | `String` | Required Anthropic API Key |
| `modelName` | `String` / `Enum` | Claude model identifier [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModelName.java:6]() |
| `cacheSystemMessages`| `boolean` | Enable prompt caching for system prompts |
| `cacheTools` | `boolean` | Enable prompt caching for tool specifications |
| `thinkingBudgetTokens`| `Integer` | Token budget for extended reasoning |
| `serverTools` | `List` | List of `AnthropicServerTool` for native tool execution |
| `skills` | `List` | List of `AnthropicSkill` for managed agent capabilities |
| `beta` | `String` | Optional beta header (e.g., `prompt-caching-2024-07-31`) |
| `maxRetries` | `int` | Number of retries for failed requests (default: 2) |

Sources: [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicChatModel.java:84-121](), [langchain4j-anthropic/src/main/java/dev/langchain4j/model/anthropic/AnthropicStreamingChatModel.java:80-115]()

---

# Page: Local and GPU-Accelerated Models

# Local and GPU-Accelerated Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/integrations/language-models/jitllm.md](docs/docs/integrations/language-models/jitllm.md)
- [internal/langchain4j-docu-chatbot-updater/pom.xml](internal/langchain4j-docu-chatbot-updater/pom.xml)
- [internal/langchain4j-docu-chatbot-updater/src/main/java/dev/langchain4j/docu/chatbot/updater/Updater.java](internal/langchain4j-docu-chatbot-updater/src/main/java/dev/langchain4j/docu/chatbot/updater/Updater.java)
- [internal/langchain4j-docu-chatbot-updater/src/main/resources/logback.xml](internal/langchain4j-docu-chatbot-updater/src/main/resources/logback.xml)
- [langchain4j-gpu-llama3/README.md](langchain4j-gpu-llama3/README.md)
- [langchain4j-gpu-llama3/pom.xml](langchain4j-gpu-llama3/pom.xml)
- [langchain4j-gpu-llama3/src/main/java/dev/langchain4j/model/gpullama3/GPULlama3BaseModel.java](langchain4j-gpu-llama3/src/main/java/dev/langchain4j/model/gpullama3/GPULlama3BaseModel.java)
- [langchain4j-gpu-llama3/src/test/java/dev/langchain4j/model/gpullama3/GPULlama3BaseModelTest.java](langchain4j-gpu-llama3/src/test/java/dev/langchain4j/model/gpullama3/GPULlama3BaseModelTest.java)
- [langchain4j-jitllm/README.md](langchain4j-jitllm/README.md)
- [langchain4j-jitllm/pom.xml](langchain4j-jitllm/pom.xml)
- [langchain4j-jitllm/revapi.json](langchain4j-jitllm/revapi.json)
- [langchain4j-jitllm/src/main/java/dev/langchain4j/model/jitllm/JitLLMBaseModel.java](langchain4j-jitllm/src/main/java/dev/langchain4j/model/jitllm/JitLLMBaseModel.java)
- [langchain4j-jlama/pom.xml](langchain4j-jlama/pom.xml)
- [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaChatModel.java](langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaChatModel.java)
- [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaEmbeddingModel.java](langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaEmbeddingModel.java)
- [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaLanguageModel.java](langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaLanguageModel.java)
- [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaModel.java](langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaModel.java)
- [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaStreamingChatModel.java](langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaStreamingChatModel.java)
- [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaStreamingLanguageModel.java](langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaStreamingLanguageModel.java)
- [langchain4j-jlama/src/test/java/dev/langchain4j/model/jlama/JlamaChatModelIT.java](langchain4j-jlama/src/test/java/dev/langchain4j/model/jlama/JlamaChatModelIT.java)
- [langchain4j-jlama/src/test/java/dev/langchain4j/model/jlama/JlamaChatModelToolsIT.java](langchain4j-jlama/src/test/java/dev/langchain4j/model/jlama/JlamaChatModelToolsIT.java)
- [langchain4j-jlama/src/test/java/dev/langchain4j/model/jlama/JlamaLanguageModelIT.java](langchain4j-jlama/src/test/java/dev/langchain4j/model/jlama/JlamaLanguageModelIT.java)
- [langchain4j-jlama/src/test/java/dev/langchain4j/model/jlama/JlamaStreamingChatModelIT.java](langchain4j-jlama/src/test/java/dev/langchain4j/model/jlama/JlamaStreamingChatModelIT.java)
- [langchain4j-jlama/src/test/java/dev/langchain4j/model/jlama/JlamaStreamingLanguageModelIT.java](langchain4j-jlama/src/test/java/dev/langchain4j/model/jlama/JlamaStreamingLanguageModelIT.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/CompletionRequest.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/CompletionRequest.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/CompletionResponse.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/CompletionResponse.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/EmbeddingRequest.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/EmbeddingRequest.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/EmbeddingResponse.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/EmbeddingResponse.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/InternalOllamaHelper.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/InternalOllamaHelper.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/Message.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/Message.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaBaseChatModel.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaBaseChatModel.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaChatModel.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaChatModel.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaChatRequest.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaChatRequest.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaChatRequestParameters.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaChatRequestParameters.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaClient.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaClient.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaEmbeddingModel.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaEmbeddingModel.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaJsonUtils.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaJsonUtils.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaLanguageModel.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaLanguageModel.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaStreamingChatModel.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaStreamingChatModel.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaStreamingLanguageModel.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaStreamingLanguageModel.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaStreamingResponseBuilder.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaStreamingResponseBuilder.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/Options.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/Options.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/Role.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/Role.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/RunningModelsListResponse.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/RunningModelsListResponse.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/RunningOllamaModel.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/RunningOllamaModel.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/AbstractOllamaThinkingModelInfrastructure.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/AbstractOllamaThinkingModelInfrastructure.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/InternalOllamaHelperTest.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/InternalOllamaHelperTest.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaApiIT.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaApiIT.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaChatModelIT.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaChatModelIT.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaChatModelTest.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaChatModelTest.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaChatRequestParametersTest.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaChatRequestParametersTest.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaClientIT.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaClientIT.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaEmbeddingModelIT.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaEmbeddingModelIT.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaLanguageModelIT.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaLanguageModelIT.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaModelsIT.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaModelsIT.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaStreamingChatModelIT.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaStreamingChatModelIT.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaStreamingLanguageModelIT.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaStreamingLanguageModelIT.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/RunningOllamaModelTest.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/RunningOllamaModelTest.java)
- [langchain4j-ovh-ai/pom.xml](langchain4j-ovh-ai/pom.xml)

</details>



## Purpose and Scope

This page documents LangChain4j's integrations for running Large Language Models (LLMs) locally on developer machines or private infrastructure, eliminating dependencies on cloud-based API providers. It covers four primary integration paths:

- **Ollama** (`langchain4j-ollama`): Interface to the Ollama runtime for running quantized models via a local HTTP API.
- **Jlama** (`langchain4j-jlama`): Pure Java inference engine with no native dependencies, optimized with the Java Vector API.
- **GPULlama3** (`langchain4j-gpu-llama3`): GPU-accelerated inference using TornadoVM for NVIDIA, AMD, and Apple Silicon.
- **In-Process Embedding Models**: Support for local embedding generation using models like `all-minilm-l6-v2-q` and `bge-small-en`.

For cloud-based LLM providers like OpenAI or Anthropic, see [OpenAI Integration]() (4.1), [Anthropic Integration]() (4.5), and [Other LLM Provider Integrations]() (4.7).

---

## Integration Module Overview

All local model integrations implement the standard `ChatModel` and `StreamingChatModel` interfaces from `langchain4j-core`, enabling seamless switching between local and cloud providers.

| Module | JDK Requirement | Native Dependencies | GPU Support | Key Classes |
|--------|----------------|---------------------|-------------|-------------|
| `langchain4j-ollama` | 17+ | Ollama runtime required | Via Ollama | `OllamaChatModel`, `OllamaStreamingChatModel` |
| `langchain4j-jlama` | 21+ | None (Pure Java) | No | `JlamaChatModel`, `JlamaStreamingChatModel` |
| `langchain4j-gpu-llama3` | 25+ | TornadoVM + GPU drivers | NVIDIA, AMD, Apple Silicon | `GPULlama3ChatModel` |

Sources: [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaChatModel.java:26-26](), [langchain4j-gpu-llama3/pom.xml:13-16]()

---

## Architecture: Local Model Execution Flow

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        AISERVICES["AiServices.builder()"]
    end
    
    subgraph "LangChain4j Core"
        CHATMODEL["ChatModel interface"]
        STREAMMODEL["StreamingChatModel interface"]
        EMBEDDINGMODEL["EmbeddingModel interface"]
    end
    
    subgraph "Ollama Integration (langchain4j-ollama)"
        OLLAMA_CHAT["OllamaChatModel"]
        OLLAMA_STREAM_CHAT["OllamaStreamingChatModel"]
        OLLAMA_EMBEDDING["OllamaEmbeddingModel"]
        OLLAMA_CLIENT["OllamaClient"]
        OLLAMA_HELPER["InternalOllamaHelper"]
    end
    
    subgraph "Jlama Integration (langchain4j-jlama)"
        J_CHAT["JlamaChatModel"]
        J_STREAM_CHAT["JlamaStreamingChatModel"]
        J_EMBEDDING["JlamaEmbeddingModel"]
        J_MODEL["JlamaModel"]
    end

    subgraph "GPULlama3 Integration (langchain4j-gpu-llama3)"
        GPU_CHAT["GPULlama3ChatModel"]
        GPU_BASE["GPULlama3BaseModel"]
        GPU_PARSER["GPULlama3ResponseParser"]
    end
    
    subgraph "Execution Runtimes"
        OLLAMA_RT["Ollama HTTP Server<br/>(api/chat, api/generate, api/embeddings)"]
        JVM_VECTOR["JDK Incubator Vector API"]
        TORNADO["TornadoVM Runtime"]
    end
    
    APP --> AISERVICES
    AISERVICES --> CHATMODEL
    AISERVICES --> STREAMMODEL
    AISERVICES --> EMBEDDINGMODEL
    
    CHATMODEL -.-> OLLAMA_CHAT
    CHATMODEL -.-> J_CHAT
    CHATMODEL -.-> GPU_CHAT

    STREAMMODEL -.-> OLLAMA_STREAM_CHAT
    STREAMMODEL -.-> J_STREAM_CHAT

    EMBEDDINGMODEL -.-> OLLAMA_EMBEDDING
    EMBEDDINGMODEL -.-> J_EMBEDDING
    
    OLLAMA_CHAT --> OLLAMA_HELPER
    OLLAMA_STREAM_CHAT --> OLLAMA_HELPER
    OLLAMA_HELPER --> OLLAMA_CLIENT
    OLLAMA_EMBEDDING --> OLLAMA_CLIENT
    OLLAMA_CLIENT --> OLLAMA_RT

    J_CHAT --> J_MODEL
    J_STREAM_CHAT --> J_MODEL
    J_EMBEDDING --> J_MODEL
    J_MODEL --> JVM_VECTOR

    GPU_CHAT --> GPU_BASE
    GPU_BASE --> GPU_PARSER
    GPU_BASE --> TORNADO
```

**Diagram: Local Model Integration Architecture**

This diagram maps application-level abstractions to concrete implementation classes. Ollama uses an external HTTP server via `OllamaClient` [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaClient.java:54-56](), Jlama performs in-process inference leveraging the Java Vector API [langchain4j-jlama/pom.xml:17-18](), and GPULlama3 leverages TornadoVM for hardware acceleration [langchain4j-gpu-llama3/pom.xml:13-13]().

Sources: [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaChatModel.java:36-47](), [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaClient.java:54-56](), [langchain4j-jlama/pom.xml:17-18](), [langchain4j-gpu-llama3/pom.xml:13-13]()

---

## Ollama Integration

### Overview
The `langchain4j-ollama` module integrates with the Ollama runtime. It supports chat, completion, and embedding generation. Ollama communicates via a local HTTP API.

### Implementation Details
- **`OllamaClient`**: Handles low-level HTTP communication with the Ollama server using a `HttpClient` [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaClient.java:54-56](). It communicates with endpoints like `api/generate` [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaClient.java:94-97]() and `api/chat` [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaClient.java:109-112]().
- **`InternalOllamaHelper`**: Manages data mapping between LangChain4j `ChatMessage` types and Ollama's internal `Message` format [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/InternalOllamaHelper.java:52-61](). It also converts `ToolSpecification` to Ollama-compatible `Tool` objects [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/InternalOllamaHelper.java:63-76]().
- **Streaming Support**: Uses `OllamaServerSentEventParser` to handle token-by-token delivery via the `/api/chat` and `/api/generate` endpoints [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaClient.java:133-157]().
- **Request Parameters**: Ollama models support various parameters for fine-tuning generation, such as `numPredict` (maximum output tokens) [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaChatModelIT.java:40-41]() and `temperature` [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaChatModelIT.java:46-46](). These are configured via the `OllamaChatRequestParameters` class [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaChatRequestParameters.java:1-1]().
- **Response Format**: Ollama supports `JSON` response format, which can be specified to ensure structured output [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/InternalOllamaHelper.java:100-108]().

### Configuration Example
```java
OllamaChatModel model = OllamaChatModel.builder()
    .baseUrl("http://localhost:11434")
    .modelName("llama3.2")
    .temperature(0.0)
    .numPredict(100) // max output tokens
    .logRequests(true)
    .logResponses(true)
    .build();
```
Sources: [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaChatModel.java:76-98](), [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaChatModelIT.java:43-50](), [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaChatRequestParameters.java:1-1](), [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/InternalOllamaHelper.java:100-108]()

---

## JLama Pure-Java Inference

### Overview
The `langchain4j-jlama` module provides a pure-Java inference engine for LLMs. It requires **Java 21+** and leverages the `jdk.incubator.vector` module for performance optimization [langchain4j-jlama/pom.xml:17-18](). This integration offers a fully in-process solution without external native dependencies.

### Key Classes
- **`JlamaChatModel`**: Implements the `ChatModel` interface for synchronous chat interactions [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaChatModel.java:1-1]().
- **`JlamaStreamingChatModel`**: Implements the `StreamingChatModel` interface for streaming chat responses [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaStreamingChatModel.java:1-1]().
- **`JlamaLanguageModel`**: Provides a basic language model interface [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaLanguageModel.java:1-1]().
- **`JlamaEmbeddingModel`**: Supports embedding generation using JLama [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaEmbeddingModel.java:1-1]().
- **`JlamaModel`**: The core class that encapsulates the JLama inference engine [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaModel.java:1-1]().

### Configuration Example
```java
JlamaChatModel model = JlamaChatModel.builder()
    .modelPath("/path/to/your/model.bin")
    .temperature(0.7)
    .maxTokens(100)
    .build();
```
Sources: [langchain4j-jlama/pom.xml:17-18](), [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaChatModel.java:1-1](), [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaStreamingChatModel.java:1-1](), [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaLanguageModel.java:1-1](), [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaEmbeddingModel.java:1-1](), [langchain4j-jlama/src/main/java/dev/langchain4j/model/jlama/JlamaModel.java:1-1]()

---

## GPULlama3 Integration

### Overview
The `langchain4j-gpu-llama3` module provides GPU-accelerated inference using TornadoVM. It requires **JDK 25** and utilizes the `jdk.incubator.vector` module [langchain4j-gpu-llama3/pom.xml:13-17]().

### Build and Runtime Requirements
The module is built with `--enable-preview` and `jdk.incubator.vector` support [langchain4j-gpu-llama3/pom.xml:88-97](). At runtime, it requires a specific set of JVM arguments to bridge with TornadoVM's OpenCL and Graal components, including a significant heap allocation (e.g., 20GB) and module path configuration [langchain4j-gpu-llama3/pom.xml:105-145]().

### Hardware Support
TornadoVM allows this integration to target:
- NVIDIA GPUs (via PTX)
- AMD GPUs (via OpenCL)
- Apple Silicon (via Metal/OpenCL)

Sources: [langchain4j-gpu-llama3/pom.xml:12-13](), [langchain4j-gpu-llama3/pom.xml:100-145]()

---

## Local Embedding Models

LangChain4j supports in-process embedding models and local runners.

### Ollama Embedding Model
The `OllamaEmbeddingModel` allows generating embeddings using any model supported by Ollama [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaEmbeddingModel.java:29-45](). It maps input text segments to an `EmbeddingRequest` [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaEmbeddingModel.java:70-80]().

```java
OllamaEmbeddingModel embeddingModel = OllamaEmbeddingModel.builder()
    .baseUrl("http://localhost:11434")
    .modelName("all-minilm")
    .dimensions(384)
    .build();
```

### In-Process Models
LangChain4j includes support for high-performance embedding models that run entirely within the JVM context, such as `all-minilm-l6-v2-q` and `bge-small-en`. These are often used via the `InMemoryEmbeddingStore` or local document processing pipelines.

Sources: [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaEmbeddingModel.java:70-94](), [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaEmbeddingModelIT.java:18-21]()

---

## Model Management with Ollama

The `OllamaModels` class provides utility methods to manage local models via the Ollama API:
- `availableModels()`: Lists all models pulled to the local Ollama instance [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaModelsIT.java:24-37]().
- `runningModels()`: Lists models currently loaded into memory, including context length and expiration [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaModelsIT.java:88-97]().
- `modelCard(String modelName)`: Retrieves detailed information (modelfile, parameters, template) for a specific model [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaModelsIT.java:62-72]().

Sources: [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaModelsIT.java:13-17]()

---

## Summary of Configuration Options

| Parameter | Integration | Description |
|-----------|-------------|-------------|
| `numPredict` | Ollama | Maximum number of tokens to generate [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaChatModelIT.java:38-46](). |
| `temperature` | All | Controls randomness (0.0 is deterministic) [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/OllamaChatModelIT.java:46-46](). |
| `responseFormat` | Ollama | Supports `JSON` or `JsonObjectSchema` to ensure structured output [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/InternalOllamaHelper.java:100-108](). |
| `customHeaders` | Ollama | Allows passing dynamic headers via a `Supplier` [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaClient.java:81-87](). |
| `dimensions` | Ollama (Embed) | Sets the vector size for embeddings [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaEmbeddingModel.java:183-187](). |

Sources: [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/InternalOllamaHelper.java:100-108](), [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaClient.java:81-87]()

---

# Page: Other LLM Provider Integrations

# Other LLM Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierrc](.prettierrc)
- [docs/docs/integrations/embedding-models/amazon-bedrock.md](docs/docs/integrations/embedding-models/amazon-bedrock.md)
- [docs/docs/integrations/embedding-models/cohere.md](docs/docs/integrations/embedding-models/cohere.md)
- [docs/docs/integrations/embedding-models/google-vertex-ai.md](docs/docs/integrations/embedding-models/google-vertex-ai.md)
- [docs/docs/integrations/embedding-models/hugging-face.md](docs/docs/integrations/embedding-models/hugging-face.md)
- [docs/docs/integrations/embedding-models/jina.md](docs/docs/integrations/embedding-models/jina.md)
- [docs/docs/integrations/embedding-models/jlama.md](docs/docs/integrations/embedding-models/jlama.md)
- [docs/docs/integrations/embedding-models/local-ai.md](docs/docs/integrations/embedding-models/local-ai.md)
- [docs/docs/integrations/embedding-models/mistral-ai.md](docs/docs/integrations/embedding-models/mistral-ai.md)
- [docs/docs/integrations/embedding-models/nomic.md](docs/docs/integrations/embedding-models/nomic.md)
- [docs/docs/integrations/embedding-models/ollama.md](docs/docs/integrations/embedding-models/ollama.md)
- [docs/docs/integrations/embedding-models/ovh-ai.md](docs/docs/integrations/embedding-models/ovh-ai.md)
- [docs/docs/integrations/embedding-models/voyage-ai.md](docs/docs/integrations/embedding-models/voyage-ai.md)
- [docs/docs/integrations/embedding-models/workers-ai.md](docs/docs/integrations/embedding-models/workers-ai.md)
- [docs/docs/integrations/language-models/google-vertex-ai-gemini.md](docs/docs/integrations/language-models/google-vertex-ai-gemini.md)
- [docs/docs/integrations/language-models/watsonx.md](docs/docs/integrations/language-models/watsonx.md)
- [langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/BilledUnits.java](langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/BilledUnits.java)
- [langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/CohereClient.java](langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/CohereClient.java)
- [langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/CohereEmbeddingModel.java](langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/CohereEmbeddingModel.java)
- [langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/CohereScoringModel.java](langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/CohereScoringModel.java)
- [langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/EmbedRequest.java](langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/EmbedRequest.java)
- [langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/EmbedResponse.java](langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/EmbedResponse.java)
- [langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/Meta.java](langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/Meta.java)
- [langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/RerankRequest.java](langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/RerankRequest.java)
- [langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/RerankResponse.java](langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/RerankResponse.java)
- [langchain4j-cohere/src/test/java/dev/langchain4j/model/cohere/CohereEmbeddingModelIT.java](langchain4j-cohere/src/test/java/dev/langchain4j/model/cohere/CohereEmbeddingModelIT.java)
- [langchain4j-cohere/src/test/java/dev/langchain4j/model/cohere/CohereModelBuilderTest.java](langchain4j-cohere/src/test/java/dev/langchain4j/model/cohere/CohereModelBuilderTest.java)
- [langchain4j-cohere/src/test/java/dev/langchain4j/model/cohere/CohereScoringModelIT.java](langchain4j-cohere/src/test/java/dev/langchain4j/model/cohere/CohereScoringModelIT.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/image/ImageModel.java](langchain4j-core/src/main/java/dev/langchain4j/model/image/ImageModel.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/image/ImageModelTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/image/ImageModelTest.java)
- [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/DefaultHuggingFaceClient.java](langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/DefaultHuggingFaceClient.java)
- [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/FactoryCreator.java](langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/FactoryCreator.java)
- [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/HuggingFaceChatModel.java](langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/HuggingFaceChatModel.java)
- [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/HuggingFaceEmbeddingModel.java](langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/HuggingFaceEmbeddingModel.java)
- [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/HuggingFaceLanguageModel.java](langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/HuggingFaceLanguageModel.java)
- [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/HuggingFaceModelName.java](langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/HuggingFaceModelName.java)
- [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/client/EmbeddingRequest.java](langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/client/EmbeddingRequest.java)
- [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/client/HuggingFaceClient.java](langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/client/HuggingFaceClient.java)
- [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/client/Options.java](langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/client/Options.java)
- [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/client/Parameters.java](langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/client/Parameters.java)
- [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/client/TextGenerationRequest.java](langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/client/TextGenerationRequest.java)
- [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/client/TextGenerationResponse.java](langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/client/TextGenerationResponse.java)
- [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/spi/HuggingFaceClientFactory.java](langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/spi/HuggingFaceClientFactory.java)
- [langchain4j-hugging-face/src/test/java/dev/langchain4j/model/huggingface/HuggingFaceChatModelIT.java](langchain4j-hugging-face/src/test/java/dev/langchain4j/model/huggingface/HuggingFaceChatModelIT.java)
- [langchain4j-hugging-face/src/test/java/dev/langchain4j/model/huggingface/HuggingFaceEmbeddingModelIT.java](langchain4j-hugging-face/src/test/java/dev/langchain4j/model/huggingface/HuggingFaceEmbeddingModelIT.java)
- [langchain4j-hugging-face/src/test/java/dev/langchain4j/model/huggingface/HuggingFaceEmbeddingModelTest.java](langchain4j-hugging-face/src/test/java/dev/langchain4j/model/huggingface/HuggingFaceEmbeddingModelTest.java)
- [langchain4j-hugging-face/src/test/java/dev/langchain4j/model/huggingface/HuggingFaceStreamingChatModelIT.java](langchain4j-hugging-face/src/test/java/dev/langchain4j/model/huggingface/HuggingFaceStreamingChatModelIT.java)
- [langchain4j-jina/revapi.json](langchain4j-jina/revapi.json)
- [langchain4j-jina/src/main/java/dev/langchain4j/model/jina/JinaEmbeddingModel.java](langchain4j-jina/src/main/java/dev/langchain4j/model/jina/JinaEmbeddingModel.java)
- [langchain4j-jina/src/main/java/dev/langchain4j/model/jina/JinaScoringModel.java](langchain4j-jina/src/main/java/dev/langchain4j/model/jina/JinaScoringModel.java)
- [langchain4j-jina/src/main/java/dev/langchain4j/model/jina/internal/api/JinaEmbeddingRequest.java](langchain4j-jina/src/main/java/dev/langchain4j/model/jina/internal/api/JinaEmbeddingRequest.java)
- [langchain4j-jina/src/main/java/dev/langchain4j/model/jina/internal/api/JinaMultimodalEmbeddingRequest.java](langchain4j-jina/src/main/java/dev/langchain4j/model/jina/internal/api/JinaMultimodalEmbeddingRequest.java)
- [langchain4j-jina/src/main/java/dev/langchain4j/model/jina/internal/client/JinaClient.java](langchain4j-jina/src/main/java/dev/langchain4j/model/jina/internal/client/JinaClient.java)
- [langchain4j-jina/src/test/java/dev/langchain4j/model/jina/JinaEmbeddingModelIT.java](langchain4j-jina/src/test/java/dev/langchain4j/model/jina/JinaEmbeddingModelIT.java)
- [langchain4j-jina/src/test/java/dev/langchain4j/model/jina/JinaEmbeddingParametersTest.java](langchain4j-jina/src/test/java/dev/langchain4j/model/jina/JinaEmbeddingParametersTest.java)
- [langchain4j-jina/src/test/java/dev/langchain4j/model/jina/JinaMultimodalEmbeddingModelTest.java](langchain4j-jina/src/test/java/dev/langchain4j/model/jina/JinaMultimodalEmbeddingModelTest.java)
- [langchain4j-jina/src/test/java/dev/langchain4j/model/jina/JinaScoringModelBuilderTest.java](langchain4j-jina/src/test/java/dev/langchain4j/model/jina/JinaScoringModelBuilderTest.java)
- [langchain4j-jina/src/test/java/dev/langchain4j/model/jina/JinaScoringModelIT.java](langchain4j-jina/src/test/java/dev/langchain4j/model/jina/JinaScoringModelIT.java)
- [langchain4j-jina/src/test/java/dev/langchain4j/model/jina/common/JinaV3EmbeddingModelIT.java](langchain4j-jina/src/test/java/dev/langchain4j/model/jina/common/JinaV3EmbeddingModelIT.java)
- [langchain4j-jina/src/test/java/dev/langchain4j/model/jina/internal/client/JinaClientBuilderTest.java](langchain4j-jina/src/test/java/dev/langchain4j/model/jina/internal/client/JinaClientBuilderTest.java)
- [langchain4j-mistral-ai/revapi.json](langchain4j-mistral-ai/revapi.json)
- [langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiChatModel.java](langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiChatModel.java)
- [langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiChatModelName.java](langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiChatModelName.java)
- [langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiChatRequestParameters.java](langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiChatRequestParameters.java)
- [langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiEmbeddingModel.java](langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiEmbeddingModel.java)
- [langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiFimModel.java](langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiFimModel.java)
- [langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiModels.java](langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiModels.java)
- [langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiModerationModel.java](langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiModerationModel.java)
- [langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiStreamingChatModel.java](langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiStreamingChatModel.java)
- [langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiStreamingFimModel.java](langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiStreamingFimModel.java)
- [langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/internal/client/DefaultMistralAiClient.java](langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/internal/client/DefaultMistralAiClient.java)
- [langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/internal/client/MistralAiClient.java](langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/internal/client/MistralAiClient.java)
- [langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/internal/client/MistralAiServerSentEventListener.java](langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/internal/client/MistralAiServerSentEventListener.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiChatModelIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiChatModelIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiChatModelParametersTest.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiChatModelParametersTest.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiChatRequestParametersTest.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiChatRequestParametersTest.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiEmbeddingModelIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiEmbeddingModelIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiModelsIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiModelsIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiModerationModelIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiModerationModelIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiStreamingChatModelIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiStreamingChatModelIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiStreamingChatModelParametersTest.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiStreamingChatModelParametersTest.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiChatModelIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiChatModelIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiStreamingAiServiceIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiStreamingAiServiceIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiStreamingChatModelIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiStreamingChatModelIT.java)
- [langchain4j-nomic/src/main/java/dev/langchain4j/model/nomic/NomicEmbeddingModel.java](langchain4j-nomic/src/main/java/dev/langchain4j/model/nomic/NomicEmbeddingModel.java)
- [langchain4j-nomic/src/test/java/dev/langchain4j/model/nomic/NomicEmbeddingModelIT.java](langchain4j-nomic/src/test/java/dev/langchain4j/model/nomic/NomicEmbeddingModelIT.java)
- [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/ContentsMapper.java](langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/ContentsMapper.java)
- [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/FinishReasonMapper.java](langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/FinishReasonMapper.java)
- [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/FunctionCallHelper.java](langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/FunctionCallHelper.java)
- [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/HarmCategory.java](langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/HarmCategory.java)
- [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/ResponseGrounding.java](langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/ResponseGrounding.java)
- [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/RoleMapper.java](langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/RoleMapper.java)
- [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/SafetySettingsMapper.java](langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/SafetySettingsMapper.java)
- [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/SafetyThreshold.java](langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/SafetyThreshold.java)
- [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/StreamingChatResponseBuilder.java](langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/StreamingChatResponseBuilder.java)
- [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModel.java](langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModel.java)
- [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiStreamingChatModel.java](langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiStreamingChatModel.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/FinishReasonMapperTest.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/FinishReasonMapperTest.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/FunctionCallHelperTest.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/FunctionCallHelperTest.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiStreamingChatModelBuilderTest.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiStreamingChatModelBuilderTest.java)
- [langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiChatInstance.java](langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiChatInstance.java)
- [langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiChatModel.java](langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiChatModel.java)
- [langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiEmbeddingInstance.java](langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiEmbeddingInstance.java)
- [langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiEmbeddingModel.java](langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiEmbeddingModel.java)
- [langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiImageModel.java](langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiImageModel.java)
- [langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiLanguageModel.java](langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiLanguageModel.java)
- [langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiParameters.java](langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiParameters.java)
- [langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiScoringModel.java](langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiScoringModel.java)
- [langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiTextInstance.java](langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiTextInstance.java)
- [langchain4j-vertex-ai/src/test/java/dev/langchain4j/model/vertexai/VertexAiChatModelIT.java](langchain4j-vertex-ai/src/test/java/dev/langchain4j/model/vertexai/VertexAiChatModelIT.java)
- [langchain4j-vertex-ai/src/test/java/dev/langchain4j/model/vertexai/VertexAiEmbeddingModelIT.java](langchain4j-vertex-ai/src/test/java/dev/langchain4j/model/vertexai/VertexAiEmbeddingModelIT.java)
- [langchain4j-vertex-ai/src/test/java/dev/langchain4j/model/vertexai/VertexAiImageModelIT.java](langchain4j-vertex-ai/src/test/java/dev/langchain4j/model/vertexai/VertexAiImageModelIT.java)
- [langchain4j-vertex-ai/src/test/java/dev/langchain4j/model/vertexai/VertexAiScoringModelIT.java](langchain4j-vertex-ai/src/test/java/dev/langchain4j/model/vertexai/VertexAiScoringModelIT.java)
- [langchain4j-vertex-ai/src/test/java/dev/langchain4j/model/vertexai/common/VertexAiChatModelIT.java](langchain4j-vertex-ai/src/test/java/dev/langchain4j/model/vertexai/common/VertexAiChatModelIT.java)
- [langchain4j-vertex-ai/src/test/resources/mask.png](langchain4j-vertex-ai/src/test/resources/mask.png)
- [langchain4j-voyage-ai/src/main/java/dev/langchain4j/model/voyageai/VoyageAiClient.java](langchain4j-voyage-ai/src/main/java/dev/langchain4j/model/voyageai/VoyageAiClient.java)
- [langchain4j-voyage-ai/src/main/java/dev/langchain4j/model/voyageai/VoyageAiEmbeddingModel.java](langchain4j-voyage-ai/src/main/java/dev/langchain4j/model/voyageai/VoyageAiEmbeddingModel.java)
- [langchain4j-voyage-ai/src/main/java/dev/langchain4j/model/voyageai/VoyageAiEmbeddingRequestParameters.java](langchain4j-voyage-ai/src/main/java/dev/langchain4j/model/voyageai/VoyageAiEmbeddingRequestParameters.java)
- [langchain4j-voyage-ai/src/main/java/dev/langchain4j/model/voyageai/VoyageAiJsonUtils.java](langchain4j-voyage-ai/src/main/java/dev/langchain4j/model/voyageai/VoyageAiJsonUtils.java)
- [langchain4j-voyage-ai/src/main/java/dev/langchain4j/model/voyageai/VoyageAiScoringModel.java](langchain4j-voyage-ai/src/main/java/dev/langchain4j/model/voyageai/VoyageAiScoringModel.java)
- [langchain4j-voyage-ai/src/test/java/dev/langchain4j/model/voyageai/VoyageAiCustomHeadersSupplierTest.java](langchain4j-voyage-ai/src/test/java/dev/langchain4j/model/voyageai/VoyageAiCustomHeadersSupplierTest.java)
- [langchain4j-voyage-ai/src/test/java/dev/langchain4j/model/voyageai/VoyageAiEmbeddingParametersTest.java](langchain4j-voyage-ai/src/test/java/dev/langchain4j/model/voyageai/VoyageAiEmbeddingParametersTest.java)
- [langchain4j-voyage-ai/src/test/java/dev/langchain4j/model/voyageai/VoyageAiMultimodalRoutingTest.java](langchain4j-voyage-ai/src/test/java/dev/langchain4j/model/voyageai/VoyageAiMultimodalRoutingTest.java)
- [langchain4j-voyage-ai/src/test/java/dev/langchain4j/model/voyageai/VoyageAiScoringModelIT.java](langchain4j-voyage-ai/src/test/java/dev/langchain4j/model/voyageai/VoyageAiScoringModelIT.java)
- [langchain4j-voyage-ai/src/test/java/dev/langchain4j/model/voyageai/VoyageAiScoringModelTest.java](langchain4j-voyage-ai/src/test/java/dev/langchain4j/model/voyageai/VoyageAiScoringModelTest.java)
- [langchain4j-voyage-ai/src/test/java/dev/langchain4j/model/voyageai/common/VoyageAiTextEmbeddingModelIT.java](langchain4j-voyage-ai/src/test/java/dev/langchain4j/model/voyageai/common/VoyageAiTextEmbeddingModelIT.java)
- [langchain4j-watsonx/pom.xml](langchain4j-watsonx/pom.xml)
- [langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/Converter.java](langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/Converter.java)
- [langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxBuilder.java](langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxBuilder.java)
- [langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxChat.java](langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxChat.java)
- [langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxChatModel.java](langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxChatModel.java)
- [langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxChatRequestParameters.java](langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxChatRequestParameters.java)
- [langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxEmbeddingModel.java](langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxEmbeddingModel.java)
- [langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxScoringModel.java](langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxScoringModel.java)
- [langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxStreamingChatModel.java](langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxStreamingChatModel.java)
- [langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxTokenCountEstimator.java](langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxTokenCountEstimator.java)
- [langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/ConverterTest.java](langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/ConverterTest.java)
- [langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/WatsonxChatModelTest.java](langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/WatsonxChatModelTest.java)
- [langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/WatsonxChatRequestParametersTest.java](langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/WatsonxChatRequestParametersTest.java)
- [langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/WatsonxEmbeddingModelTest.java](langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/WatsonxEmbeddingModelTest.java)
- [langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/WatsonxScoringModelTest.java](langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/WatsonxScoringModelTest.java)
- [langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/WatsonxStreamingChatModelTest.java](langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/WatsonxStreamingChatModelTest.java)
- [langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/WatsonxTokenCountEstimatorTest.java](langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/WatsonxTokenCountEstimatorTest.java)
- [langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/it/WatsonxChatModelIT.java](langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/it/WatsonxChatModelIT.java)
- [langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/it/WatsonxChatModelThinkingIT.java](langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/it/WatsonxChatModelThinkingIT.java)
- [langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/it/WatsonxStreamingChatModelIT.java](langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/it/WatsonxStreamingChatModelIT.java)
- [langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/it/WatsonxStreamingChatModelThinkingIT.java](langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/it/WatsonxStreamingChatModelThinkingIT.java)

</details>



This page surveys the extensive range of LLM provider integrations in LangChain4j beyond the primary cloud providers. It covers specialized AI services (Mistral AI), enterprise platforms (Watsonx, Dashscope), local inference (Ollama), and specialized embedding/scoring providers (Voyage AI, Cohere, Jina).

## Overview and Architecture

LangChain4j provides a unified interface for over 25 LLM providers. These integrations implement core abstractions like `ChatModel`, `StreamingChatModel`, and `EmbeddingModel`, allowing developers to switch providers with minimal code changes.

### Supported Providers Survey

| Provider | Primary Module | Key Capabilities |
|----------|----------------|------------------|
| **Vertex AI (Google)** | `langchain4j-vertex-ai` | PaLM, Gemini, and Image models via Google Cloud |
| **Vertex AI Gemini** | `langchain4j-vertex-ai-gemini` | Gemini 1.5/2.0 Pro/Flash with multimodal support |
| **Vertex AI Anthropic** | `langchain4j-vertex-ai-anthropic` | Claude 3/3.5 models hosted on Google Cloud |
| **Mistral AI** | `langchain4j-mistral-ai` | Mistral/Mixtral models, including Codestral and FIM |
| **Ollama** | `langchain4j-ollama` | Local model execution (Llama 3, Phi, etc.) |
| **Hugging Face** | `langchain4j-hugging-face` | Access to thousands of open-source models via Inference API |
| **Watsonx** | `langchain4j-watsonx` | IBM enterprise AI platform with Granite and 3rd party models |
| **Dashscope / Qwen** | `langchain4j-dashscope` | Alibaba Cloud's LLM services |
| **Voyage AI** | `langchain4j-voyage-ai` | High-quality embedding and reranking models |
| **Cohere** | `langchain4j-cohere` | Enterprise embeddings and scoring (rerank) |
| **Jina AI** | `langchain4j-jina` | Embeddings and reranking models |
| **Nomic** | `langchain4j-nomic` | Embeddings models |
| **Workers AI** | `langchain44j-workers-ai` | Cloudflare Workers AI models |
| **OVH AI** | `langchain4j-ovh-ai` | OVHcloud AI Platform embedding models |
| **ZhipuAI** | `langchain4j-zhipu-ai` | Zhipu AI models (e.g., GLM-4) |
| **Qianfan** | `langchain4j-qianfan` | Baidu Qianfan models |
| **GitHub Models** | `langchain4j-github-models` | GitHub Copilot models |

### Common Integration Architecture

```mermaid
graph TB
    subgraph "Core Abstractions"
        CHAT_IF["ChatModel Interface"]
        STREAM_IF["StreamingChatModel Interface"]
        EMBED_IF["EmbeddingModel Interface"]
        SCORE_IF["ScoringModel Interface"]
    end
    
    subgraph "Provider Implementation Patterns"
        subgraph "Direct SDK Wrappers"
            V_GEMINI["VertexAiGeminiChatModel<br/>(Uses com.google.cloud.vertexai)"]
            V_AI["VertexAiChatModel<br/>(Uses com.google.cloud.aiplatform)"]
            BEDROCK["BedrockChatModel<br/>(Uses software.amazon.awssdk)"]
        end
        
        subgraph "Internal Client Pattern"
            MISTRAL["MistralAiChatModel<br/>(Uses MistralAiClient)"]
            HF["HuggingFaceChatModel<br/>(Uses HuggingFaceClient)"]
            COHERE["CohereEmbeddingModel<br/>(Uses CohereClient)"]
            JINA["JinaScoringModel<br/>(Uses JinaClient)"]
            WATSONX["WatsonxChat<br/>(Uses WatsonxClient)"]
        end
    end
    
    CHAT_IF --> V_GEMINI
    CHAT_IF --> V_AI
    CHAT_IF --> MISTRAL
    CHAT_IF --> HF
    CHAT_IF --> WATSONX
    
    EMBED_IF --> COHERE
    SCORE_IF --> JINA
    
    V_GEMINI -.-> "Google Cloud SDK"
    MISTRAL -.-> "Mistral AI REST API"
    HF -.-> "Hugging Face REST API"
    COHERE -.-> "Cohere API"
    WATSONX -.-> "IBM Watsonx API"
```

Sources: `[langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModel.java:80-87]()`, `[langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/internal/client/DefaultMistralAiClient.java:30-45]()`, `[langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/HuggingFaceChatModel.java:27-35]()`, `[langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/CohereClient.java:15-25]()`, `[langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxChat.java:40-50]()`

## Google Cloud Vertex AI Integrations

LangChain4j provides three distinct paths for using models on Google Cloud Vertex AI, depending on the model family and API version.

### 1. Vertex AI Gemini
This is the primary integration for Google's latest Gemini models. It supports multimodal inputs (images, video, audio, PDF) and advanced features like Google Search grounding.

- **Classes**: `VertexAiGeminiChatModel` [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModel.java:80](), `VertexAiGeminiStreamingChatModel` [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiStreamingChatModel.java:70]()
- **Multimodal**: Supports `ImageContent` via Base64 or Google Cloud Storage (`gs://`) URLs.
- **Tools**: Supports server-side tools like Google Search [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModel.java:139-141]().
- **Structured Outputs**: Supports JSON schema via `responseMimeType("application/json")` or `ResponseFormat` [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModel.java:124-134]().

### 2. Vertex AI (Legacy/PaLM)
Used for older PaLM models and specific embedding models like `text-embedding-005`.

- **Classes**: `VertexAiChatModel` [langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiChatModel.java:39](), `VertexAiEmbeddingModel` [langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiEmbeddingModel.java:55](), `VertexAiImageModel` [langchain4j-vertex-ai/src/test/java/dev/langchain4j/model/vertexai/VertexAiImageModelIT.java:25]()
- **Embedding Batching**: `VertexAiEmbeddingModel` handles transparent batching of up to 250 segments or 20,000 tokens per request [langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiEmbeddingModel.java:33-38]().
- **Task Types**: Supports specialized embedding tasks like `RETRIEVAL_QUERY`, `RETRIEVAL_DOCUMENT`, and `SEMANTIC_SIMILARITY` [langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiEmbeddingModel.java:75-84]().

### 3. Vertex AI Anthropic
Allows running Anthropic Claude models (e.g., Claude 3.5 Sonnet) within the Google Cloud ecosystem.

- **Classes**: `VertexAiAnthropicChatModel`, `VertexAiAnthropicStreamingChatModel`
- **Configuration**: Requires `project`, `location`, and optionally custom `GoogleCredentials`.

Sources: `[langchain4j-vertex-ai/src/main/java/dev/langchain4j/model/vertexai/VertexAiEmbeddingModel.java:55-85]()`, `[langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModel.java:105-135]()`, `[langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModel.java:139-141]()`

## Mistral AI Integration

Mistral AI provides high-performance models with native support for function calling, structured outputs, and Fill-In-the-Middle (FIM).

### Implementation Details
The integration uses an internal `MistralAiClient` to communicate with the REST API.

- **Models**: Supports various Mistral/Mixtral variants via `MistralAiChatModelName` (e.g., `MISTRAL_LARGE_LATEST`, `CODESTRAL_LATEST`) [langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiChatModelName.java:1-44]().
- **Safe Prompt**: Includes a `safePrompt` toggle to enforce guardrails at the API level [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiChatModelIT.java:41-67]().
- **FIM Support**: Specialized models for "Fill-In-the-Middle" code completion via `MistralAiFimModel`.
- **JSON Schema**: Supports structured outputs via `ResponseFormat.JSON` and `JsonSchema` [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiChatModelIT.java:70-123]().
- **Moderation**: Provides a `MistralAiModerationModel` to check content against Mistral's moderation policies [langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiModerationModel.java:15-25]().

```mermaid
graph LR
    subgraph "Mistral AI Request Mapping"
        REQ["ChatRequest"] --> MAP["MistralAiMapper"]
        MAP --> API_REQ["MistralAiChatCompletionRequest"]
        API_REQ --> CLIENT["MistralAiClient"]
        CLIENT --> API["api.mistral.ai"]
    end
```

Sources: `[langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiChatModel.java:103-125]()`, `[langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiChatModelIT.java:70-91]()`, `[langchain4j-mistral-ai/src/main/java/dev/langchain4j/model/mistralai/MistralAiModerationModel.java:15-25]()`

## Watsonx Integration

IBM Watsonx provides an enterprise-grade platform for AI models.

- **Classes**: `WatsonxChat` [langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxChat.java:40](), `WatsonxEmbeddingModel` [langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxEmbeddingModel.java:30]()
- **Configuration**: Requires `projectId`, `modelId`, `apiKey`, and `url` [langchain4j-watsonx/src/test/java/dev/langchain4j/model/watsonx/WatsonxChatModelTest.java:30-35]().
- **Parameters**: Supports Watsonx-specific request parameters via `WatsonxChatRequestParameters` [langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxChatRequestParameters.java:15-25]().
- **Moderation**: Integrates with Watsonx moderation capabilities.

Sources: `[langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxChat.java:40-50]()`, `[langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxEmbeddingModel.java:30-40]()`, `[langchain4j-watsonx/src/main/java/dev/langchain4j/model/watsonx/WatsonxChatRequestParameters.java:15-25]()`

## Local and Specialized Providers

### Ollama (Local Inference)
Ollama allows running large language models locally on CPU or GPU.
- **Classes**: `OllamaChatModel`, `OllamaStreamingChatModel`.
- **JSON Mode**: Supports `responseFormat(JSON)` for structured output.
- **Testcontainers**: Official support for running Ollama in `OllamaContainer` for integration testing.

### Specialized Embedding & Scoring
- **Voyage AI**: `VoyageAiEmbeddingModel` [langchain4j-voyage-ai/src/main/java/dev/langchain4j/model/voyageai/VoyageAiEmbeddingModel.java:15]() and `VoyageAiScoringModel` [langchain4j-voyage-ai/src/main/java/dev/langchain4j/model/voyageai/VoyageAiScoringModel.java:15]() for state-of-the-art retrieval.
- **Cohere**: `CohereEmbeddingModel` [langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/CohereEmbeddingModel.java:18]() and `CohereScoringModel` [langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/CohereScoringModel.java:18]() (Rerank).
- **Jina AI**: `JinaEmbeddingModel` [langchain4j-jina/src/main/java/dev/langchain4j/model/jina/JinaEmbeddingModel.java:42]() and `JinaScoringModel` [langchain4j-jina/src/main/java/dev/langchain4j/model/jina/JinaScoringModel.java:18]().
- **Nomic**: `NomicEmbeddingModel` [langchain4j-nomic/src/main/java/dev/langchain4j/model/nomic/NomicEmbeddingModel.java:15]().
- **OVH AI**: `OvhAiEmbeddingModel` for OVHcloud AI Platform embeddings.

### Hugging Face
Accesses models via the Hugging Face Inference API.
- **Chat**: `HuggingFaceChatModel` [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/HuggingFaceChatModel.java:27]() supports text generation.
- **Embeddings**: `HuggingFaceEmbeddingModel` [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/HuggingFaceEmbeddingModel.java:20]() for vector generation.
- **Language Model**: `HuggingFaceLanguageModel` [langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/HuggingFaceLanguageModel.java:20]() for generic text generation.

### Workers AI
Cloudflare Workers AI integration.
- **Classes**: `WorkersAiChatModel`, `WorkersAiEmbeddingModel`.

### Dashscope / Qwen
Alibaba Cloud's LLM services.
- **Classes**: `DashscopeChatModel`, `DashscopeEmbeddingModel`.

### ZhipuAI
Zhipu AI models.
- **Classes**: `ZhipuAiChatModel`, `ZhipuAiStreamingChatModel`.

### Qianfan
Baidu Qianfan models.
- **Classes**: `QianfanChatModel`, `QianfanEmbeddingModel`.

### GitHub Models
GitHub Copilot models.
- **Classes**: `GitHubChatModel`.

Sources: `[langchain4j-voyage-ai/src/main/java/dev/langchain4j/model/voyageai/VoyageAiEmbeddingModel.java:15-25]()`, `[langchain4j-cohere/src/main/java/dev/langchain4j/model/cohere/CohereEmbeddingModel.java:18-28]()`, `[langchain4j-jina/src/main/java/dev/langchain4j/model/jina/JinaEmbeddingModel.java:18-28]()`, `[langchain4j-nomic/src/main/java/dev/langchain4j/model/nomic/NomicEmbeddingModel.java:15-25]()`, `[langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/HuggingFaceChatModel.java:27-45]()`, `[langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/HuggingFaceEmbeddingModel.java:20-35]()`, `[langchain4j-hugging-face/src/main/java/dev/langchain4j/model/huggingface/HuggingFaceLanguageModel.java:20-30]()`

## Module and Documentation Map

| Module | Primary Implementation | Documentation Link |
|--------|------------------------|--------------------|
| `langchain4j-vertex-ai-gemini` | `VertexAiGeminiChatModel` | [/integrations/language-models/google-vertex-ai-gemini]() |
| `langchain4j-mistral-ai` | `MistralAiChatModel` | [/integrations/language-models/mistral-ai]() |
| `langchain4j-ollama` | `OllamaChatModel` | [/integrations/language-models/ollama]() |
| `langchain4j-watsonx` | `WatsonxChat` | [/integrations/language-models/watsonx]() |
| `langchain4j-zhipu-ai` | `ZhipuAiChatModel` | [/integrations/language-models/zhipu-ai]() |
| `langchain4j-workers-ai` | `WorkersAiChatModel` | [/integrations/language-models/workers-ai]() |
| `langchain4j-ovh-ai` | `OvhAiEmbeddingModel` | [/integrations/embedding-models/ovh-ai]() |
| `langchain4j-dashscope` | `DashscopeChatModel` | [/integrations/language-models/dashscope]() |
| `langchain4j-qianfan` | `QianfanChatModel` | [/integrations/language-models/qianfan]() |
| `langchain4j-github-models` | `GitHubChatModel` | [/integrations/language-models/github-models]() |
| `langchain4j-hugging-face` | `HuggingFaceChatModel` | [/integrations/language-models/hugging-face]() |
| `langchain4j-cohere` | `CohereEmbeddingModel` | [/integrations/embedding-models/cohere]() |
| `langchain4j-jina` | `JinaEmbeddingModel` | [/integrations/embedding-models/jina]() |
| `langchain4j-nomic` | `NomicEmbeddingModel` | [/integrations/embedding-models/nomic]() |
| `langchain4j-voyage-ai` | `VoyageAiEmbeddingModel` | [/integrations/embedding-models/voyage-ai]() |

Sources: `[langchain4j-watsonx/pom.xml:5-15]()`, `[docs/docs/integrations/embedding-models/ovh-ai.md]()`, `[docs/docs/integrations/embedding-models/jina.md]()`, `[docs/docs/integrations/embedding-models/voyage-ai.md]()`

---

# Page: Embedding Stores and Vector Databases

# Embedding Stores and Vector Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/integrations/embedding-stores/index.md](docs/docs/integrations/embedding-stores/index.md)
- [docs/docs/integrations/embedding-stores/infinispan.md](docs/docs/integrations/embedding-stores/infinispan.md)
- [docs/docs/integrations/embedding-stores/milvus.md](docs/docs/integrations/embedding-stores/milvus.md)
- [docs/docs/integrations/embedding-stores/mongodb-atlas.md](docs/docs/integrations/embedding-stores/mongodb-atlas.md)
- [docs/docs/integrations/embedding-stores/opensearch.md](docs/docs/integrations/embedding-stores/opensearch.md)
- [docs/docs/integrations/embedding-stores/oracle.md](docs/docs/integrations/embedding-stores/oracle.md)
- [docs/docs/integrations/embedding-stores/pgvector.md](docs/docs/integrations/embedding-stores/pgvector.md)
- [docs/docs/integrations/embedding-stores/pinecone.md](docs/docs/integrations/embedding-stores/pinecone.md)
- [docs/docs/integrations/embedding-stores/qdrant.md](docs/docs/integrations/embedding-stores/qdrant.md)
- [docs/docs/integrations/embedding-stores/tablestore.md](docs/docs/integrations/embedding-stores/tablestore.md)
- [docs/docs/integrations/embedding-stores/vearch.md](docs/docs/integrations/embedding-stores/vearch.md)
- [docs/docs/integrations/embedding-stores/vespa.md](docs/docs/integrations/embedding-stores/vespa.md)
- [docs/docs/integrations/embedding-stores/weaviate.md](docs/docs/integrations/embedding-stores/weaviate.md)
- [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetriever.java](langchain4j-azure-ai-search/src/main/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetriever.java)
- [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java](langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java)
- [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStore.java](langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStore.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverIT.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverIT.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverRemovalIT.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverRemovalIT.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverTest.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverTest.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreRemovalIT.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreRemovalIT.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreTest.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreTest.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/Exceptions.java](langchain4j-core/src/main/java/dev/langchain4j/internal/Exceptions.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/RetryUtils.java](langchain4j-core/src/main/java/dev/langchain4j/internal/RetryUtils.java)
- [langchain4j-core/src/test/java/dev/langchain4j/internal/ExceptionsTest.java](langchain4j-core/src/test/java/dev/langchain4j/internal/ExceptionsTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/internal/RetryUtilsTest.java](langchain4j-core/src/test/java/dev/langchain4j/internal/RetryUtilsTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithRemovalIT.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithRemovalIT.java)
- [langchain4j/src/main/java/dev/langchain4j/service/ToolAwareRepromptExecutor.java](langchain4j/src/main/java/dev/langchain4j/service/ToolAwareRepromptExecutor.java)
- [langchain4j/src/test/java/dev/langchain4j/classification/EmbeddingModelTextClassifierIT.java](langchain4j/src/test/java/dev/langchain4j/classification/EmbeddingModelTextClassifierIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsWithDefaultValuesTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsWithDefaultValuesTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/guardrail/AiServiceGuardrailTests.java](langchain4j/src/test/java/dev/langchain4j/service/guardrail/AiServiceGuardrailTests.java)
- [langchain4j/src/test/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStoreRemovalIT.java](langchain4j/src/test/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStoreRemovalIT.java)
- [langchain4j/src/test/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStoreSerializedIT.java](langchain4j/src/test/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStoreSerializedIT.java)

</details>



This page documents the `EmbeddingStore` interface, common test infrastructure, and the various vector database integrations supported by LangChain4j. It covers how to store, search, and manage vector embeddings and their associated metadata.

For details on how embedding stores fit into the RAG pipeline, see [RAG (Retrieval Augmented Generation)](#3.5). For the models used to generate these embeddings, see [Core Abstractions and Interfaces](#2.2).

---

## The `EmbeddingStore` Interface

`EmbeddingStore<Embedded>` is the fundamental abstraction for vector databases in LangChain4j [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:24-24](). While the generic type `Embedded` can be any object, it is almost exclusively used with `TextSegment` [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:22-22]().

### Core Operations

The interface defines methods for single and batch ingestion, similarity search, and various removal strategies.

| Method | Description |
|---|---|
| `add(Embedding)` | Adds an embedding, returns a generated ID [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:31-31]() |
| `add(String id, Embedding)` | Adds an embedding with a specific ID [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:39-39]() |
| `add(Embedding, Embedded)` | Pairs an embedding with its source content [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:48-48]() |
| `addAll(List<Embedding>, List<Embedded>)` | Batch ingestion of vectors and content [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:65-69]() |
| `search(EmbeddingSearchRequest)` | Executes similarity search with optional filtering [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:143-143]() |
| `remove(String id)` | Deletes a single entry by ID [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:100-103]() |
| `removeAll(Filter)` | Deletes entries matching a metadata filter [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:121-123]() |
| `removeAll()` | Clears the entire store [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:128-130]() |

### Search and Results
Search is driven by `EmbeddingSearchRequest`, which encapsulates the query vector, `maxResults`, `minScore` threshold, and an optional `Filter` [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:133-143](). Results are returned as an `EmbeddingSearchResult` containing a list of `EmbeddingMatch` objects. Each match provides the relevance score, ID, vector, and original embedded content [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingMatch.java:15-35]().

Sources: [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:24-178](), [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingMatch.java:15-70]()

---

## Data Flow and Architecture

The following diagram illustrates the lifecycle of data from initial ingestion to query-time retrieval, mapping natural language concepts to specific code entities.

**Diagram: Embedding Lifecycle and Search Flow**
```mermaid
flowchart LR
  subgraph Ingestion["Ingestion Phase"]
    TS["TextSegment\n(text + Metadata)"] --> EM["EmbeddingModel\n.embed(segment)"]
    EM --> V["Embedding\n(vector)"]
    V --> ES_ADD["EmbeddingStore\n.add(embedding, segment)"]
  end

  subgraph Storage["Vector Database Space"]
    ES_ADD --> VDB[("Vector Database\n(Weaviate, Milvus, PGVector, etc.)")]
  end

  subgraph Retrieval["Retrieval Phase"]
    Query["User Query\n(String)"] --> EM_Q["EmbeddingModel\n.embed(query)"]
    EM_Q --> QV["Embedding\n(query vector)"]
    ESR_BUILD["EmbeddingSearchRequest.builder()"] --> ESR["EmbeddingSearchRequest\n(queryEmbedding, filter)"]
    QV --> ESR
    ESR --> ES_SEARCH["EmbeddingStore\n.search(request)"]
    ES_SEARCH --> VDB
    VDB --> RES["EmbeddingSearchResult\nList of EmbeddingMatch"]
  end
```
Sources: [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:24-143](), [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingMatch.java:15-35]()

---

## Supported Implementations

LangChain4j supports over 30 vector database integrations [docs/docs/integrations/embedding-stores/index.md:7-44](). Each implementation handles metadata persistence and configuration uniquely.

| Store | Metadata | Filtering | Removal | Notable Class |
|---|---|---|---|---|
| **Weaviate** | ✅ | ✅ | ✅ | `WeaviateEmbeddingStore` |
| **Milvus** | ✅ | ✅ | ✅ | `MilvusEmbeddingStore` |
| **PGVector** | ✅ | ✅ | ✅ | `PgVectorEmbeddingStore` [docs/docs/integrations/embedding-stores/pgvector.md:28-28]() |
| **Pinecone** | ✅ | ✅ | ✅ | `PineconeEmbeddingStore` |
| **Elasticsearch** | ✅ | ✅ | ✅ | `ElasticsearchEmbeddingStore` |
| **OpenSearch** | ✅ | ✅ | ✅ | `OpenSearchEmbeddingStore` |
| **Chroma** | ✅ | ✅ | ✅ | `ChromaEmbeddingStore` |
| **Cassandra/AstraDB** | ✅ | | | `CassandraEmbeddingStore`, `AstraDbEmbeddingStore` |
| **Infinispan** | ✅ | ✅ | ✅ | `InfinispanEmbeddingStore` [docs/docs/integrations/embedding-stores/infinispan.md:22-22]() |
| **Oracle** | ✅ | ✅ | ✅ | `OracleEmbeddingStore` [docs/docs/integrations/embedding-stores/oracle.md:22-22]() |
| **MariaDB** | ✅ | ✅ | ✅ | `MariaDbEmbeddingStore` [docs/docs/integrations/embedding-stores/mariadb.md:22-22]() |
| **Hibernate** | ✅ | ✅ | ✅ | `HibernateEmbeddingStore` |
| **Qdrant** | ✅ | ✅ | ✅ | `QdrantEmbeddingStore` [docs/docs/integrations/embedding-stores/qdrant.md:22-22]() |
| **Vespa** | | | ✅ | `VespaEmbeddingStore` [docs/docs/integrations/embedding-stores/vespa.md:22-22]() |
| **Couchbase** | ✅ | | ✅ | `CouchbaseEmbeddingStore` |
| **Azure AI Search** | ✅ | ✅ | ✅ | `AzureAiSearchEmbeddingStore` [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStore.java:30-30]() |
| **Azure Cosmos** | ✅ | | | `AzureCosmosDbEmbeddingStore` |
| **Coherence** | ✅ | ✅ | ✅ | `CoherenceEmbeddingStore` |
| **Tablestore** | ✅ | ✅ | ✅ | `TablestoreEmbeddingStore` [docs/docs/integrations/embedding-stores/tablestore.md:22-22]() |
| **MongoDB Atlas** | ✅ | ✅ | ✅ | `MongoDbAtlasEmbeddingStore` [docs/docs/integrations/embedding-stores/mongodb-atlas.md:22-22]() |
| **In-memory** | ✅ | ✅ | ✅ | `InMemoryEmbeddingStore` [docs/docs/integrations/embedding-stores/index.md:9-9]() |

### Implementation Specifics

Implementations like `AzureAiSearchEmbeddingStore` provide builders for configuration, including endpoint, API key, index name, and dimensions [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java:38-43](). The `AbstractAzureAiSearchEmbeddingStore` handles index creation and updates, defining default field names for ID, content, vector, and metadata [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java:36-47]().

**Diagram: Implementation Class Hierarchy**
```mermaid
classDiagram
  class EmbeddingStore {
    <<interface>>
    +add(Embedding, E) String
    +search(EmbeddingSearchRequest) EmbeddingSearchResult
    +removeAll(Filter) void
  }

  class AbstractAzureAiSearchEmbeddingStore {
    -searchClient SearchClient
    -indexName String
    -filterMapper AzureAiSearchFilterMapper
    +createOrUpdateIndex(int dimensions) void
  }

  class AzureAiSearchEmbeddingStore {
    +AzureAiSearchEmbeddingStore(...)
  }

  class AzureAiSearchContentRetriever {
    -embeddingModel EmbeddingModel
    -azureAiSearchQueryType AzureAiSearchQueryType
    +retrieve(Query) List~Content~
  }

  EmbeddingStore <|.. AbstractAzureAiSearchEmbeddingStore
  AbstractAzureAiSearchEmbeddingStore <|-- AzureAiSearchEmbeddingStore
  AbstractAzureAiSearchEmbeddingStore <|-- AzureAiSearchContentRetriever
```
Sources: [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java:30-65](), [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStore.java:30-30](), [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetriever.java:52-65]()

---

## Metadata and Filtering

Metadata allows attaching structured information to embeddings using the `Metadata` class. Backends translate LangChain4j `Filter` objects into native query formats.

### Filter Mapping
Each store implements its own logic for mapping filters to database-specific syntax. For example, `AbstractAzureAiSearchEmbeddingStore` uses an `AzureAiSearchFilterMapper` to convert `Filter` objects into Azure AI Search query syntax [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java:62-62]().

For details on the filtering API and `InMemoryEmbeddingStore`, see [EmbeddingStore Interface and Common Patterns](#5.1).

---

## Testing Infrastructure

LangChain4j provides a suite of Integration Test (IT) base classes to ensure consistent behavior across all implementations.

- **`EmbeddingStoreIT`**: A minimum set of tests for adding embeddings with metadata.
- **`EmbeddingStoreWithFilteringIT`**: Specifically tests the correctness of metadata filtering logic across various types (String, UUID, Integer, Long, Float, Double) [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithFilteringIT.java:31-35]().
- **`EmbeddingStoreWithRemovalIT`**: Tests removal operations by ID, by a collection of IDs, by filter, and clearing the entire store [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithRemovalIT.java:23-180]().
- **`EmbeddingStoreWithoutMetadataIT`**: Tests basic embedding storage without metadata requirements.

Implementations typically extend these IT classes, such as `AzureAiSearchEmbeddingStoreIT` extending `EmbeddingStoreWithFilteringIT` [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java:29-29]() and `AzureAiSearchEmbeddingStoreRemovalIT` extending `EmbeddingStoreWithRemovalIT` [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreRemovalIT.java:10-10](). Retry mechanisms are often used in ITs to handle transient issues, as seen in `RetryUtils.withRetry` for index deletion [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java:63-63]().

Sources: [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreIT.java:1-165](), [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithFilteringIT.java:31-155](), [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithRemovalIT.java:23-180](), [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java:29-67](), [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreRemovalIT.java:10-55](), [langchain4j-core/src/main/java/dev/langchain4j/internal/RetryUtils.java:194-195]()

For a complete survey of all vector database implementations and their configuration, see [Vector Database Implementations](#5.2).

---

# Page: EmbeddingStore Interface and Common Patterns

# EmbeddingStore Interface and Common Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tutorials/jackson-3.md](docs/docs/tutorials/jackson-3.md)
- [embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/main/java/dev/langchain4j/store/embedding/filter/builder/sql/ColumnDefinition.java](embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/main/java/dev/langchain4j/store/embedding/filter/builder/sql/ColumnDefinition.java)
- [embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/main/java/dev/langchain4j/store/embedding/filter/builder/sql/LanguageModelSqlFilterBuilder.java](embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/main/java/dev/langchain4j/store/embedding/filter/builder/sql/LanguageModelSqlFilterBuilder.java)
- [embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/main/java/dev/langchain4j/store/embedding/filter/builder/sql/TableDefinition.java](embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/main/java/dev/langchain4j/store/embedding/filter/builder/sql/TableDefinition.java)
- [embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/main/java/dev/langchain4j/store/embedding/filter/parser/sql/SqlFilterParser.java](embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/main/java/dev/langchain4j/store/embedding/filter/parser/sql/SqlFilterParser.java)
- [embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/test/java/dev/langchain4j/store/embedding/filter/builder/sql/ColumnDefinitionTest.java](embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/test/java/dev/langchain4j/store/embedding/filter/builder/sql/ColumnDefinitionTest.java)
- [embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/test/java/dev/langchain4j/store/embedding/filter/builder/sql/LanguageModelSqlFilterBuilderTest.java](embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/test/java/dev/langchain4j/store/embedding/filter/builder/sql/LanguageModelSqlFilterBuilderTest.java)
- [embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/test/java/dev/langchain4j/store/embedding/filter/builder/sql/TableDefinitionTest.java](embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/test/java/dev/langchain4j/store/embedding/filter/builder/sql/TableDefinitionTest.java)
- [embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/test/java/dev/langchain4j/store/embedding/filter/parser/sql/SqlFilterParserLocaleTest.java](embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/test/java/dev/langchain4j/store/embedding/filter/parser/sql/SqlFilterParserLocaleTest.java)
- [embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/test/java/dev/langchain4j/store/embedding/filter/parser/sql/SqlFilterParserTest.java](embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/test/java/dev/langchain4j/store/embedding/filter/parser/sql/SqlFilterParserTest.java)
- [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecification.java](langchain4j-core/src/main/java/dev/langchain4j/agent/tool/ToolSpecification.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/ChatMessageSerializer.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/ChatMessageSerializer.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/Json.java](langchain4j-core/src/main/java/dev/langchain4j/internal/Json.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/ProviderJson.java](langchain4j-core/src/main/java/dev/langchain4j/internal/ProviderJson.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/StateJson.java](langchain4j-core/src/main/java/dev/langchain4j/internal/StateJson.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/ToolSpecificationJsonUtils.java](langchain4j-core/src/main/java/dev/langchain4j/internal/ToolSpecificationJsonUtils.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/input/PromptTemplate.java](langchain4j-core/src/main/java/dev/langchain4j/model/input/PromptTemplate.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/input/structured/StructuredPromptProcessor.java](langchain4j-core/src/main/java/dev/langchain4j/model/input/structured/StructuredPromptProcessor.java)
- [langchain4j-core/src/main/java/dev/langchain4j/spi/PrioritizedFactory.java](langchain4j-core/src/main/java/dev/langchain4j/spi/PrioritizedFactory.java)
- [langchain4j-core/src/main/java/dev/langchain4j/spi/ServiceHelper.java](langchain4j-core/src/main/java/dev/langchain4j/spi/ServiceHelper.java)
- [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingMatch.java](langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingMatch.java)
- [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java](langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/input/PromptTemplateTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/input/PromptTemplateTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/spi/ServiceHelperPriorityTest.java](langchain4j-core/src/test/java/dev/langchain4j/spi/ServiceHelperPriorityTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/spi/ServiceHelperTest.java](langchain4j-core/src/test/java/dev/langchain4j/spi/ServiceHelperTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreIT.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreIT.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithFilteringIT.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithFilteringIT.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithoutMetadataIT.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithoutMetadataIT.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/filter/comparison/IsNotEqualToTest.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/filter/comparison/IsNotEqualToTest.java)
- [langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStoreCloudIT.java](langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStoreCloudIT.java)
- [langchain4j-pgvector/src/main/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStore.java](langchain4j-pgvector/src/main/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStore.java)
- [langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStoreBuilderTest.java](langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStoreBuilderTest.java)
- [langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStoreConnectionTest.java](langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStoreConnectionTest.java)
- [langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStoreNoConnectionRequiredTest.java](langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStoreNoConnectionRequiredTest.java)
- [langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStoreWithColumnsFilteringIT.java](langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStoreWithColumnsFilteringIT.java)
- [langchain4j-vertex-ai-anthropic/src/main/java/dev/langchain4j/model/vertexai/anthropic/internal/mapper/AnthropicRequestMapper.java](langchain4j-vertex-ai-anthropic/src/main/java/dev/langchain4j/model/vertexai/anthropic/internal/mapper/AnthropicRequestMapper.java)
- [langchain4j-vertex-ai-anthropic/src/test/java/dev/langchain4j/model/vertexai/anthropic/internal/mapper/AnthropicRequestMapperTest.java](langchain4j-vertex-ai-anthropic/src/test/java/dev/langchain4j/model/vertexai/anthropic/internal/mapper/AnthropicRequestMapperTest.java)
- [langchain4j-weaviate/src/main/java/dev/langchain4j/store/embedding/weaviate/WeaviateEmbeddingStore.java](langchain4j-weaviate/src/main/java/dev/langchain4j/store/embedding/weaviate/WeaviateEmbeddingStore.java)
- [langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/CloudWeaviateEmbeddingStoreIT.java](langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/CloudWeaviateEmbeddingStoreIT.java)
- [langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/LocalGRPCWeaviateEmbeddingStoreIT.java](langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/LocalGRPCWeaviateEmbeddingStoreIT.java)
- [langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/LocalWeaviateEmbeddingStoreIT.java](langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/LocalWeaviateEmbeddingStoreIT.java)
- [langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/LocalWeaviateEmbeddingStoreRemoveIT.java](langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/LocalWeaviateEmbeddingStoreRemoveIT.java)
- [langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/LocalWeaviateLegacyVectorEmbeddingStoreIT.java](langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/LocalWeaviateLegacyVectorEmbeddingStoreIT.java)
- [langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/LocalWeaviateMetadataAtBaseStoreIT.java](langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/LocalWeaviateMetadataAtBaseStoreIT.java)
- [langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/LocalWeaviateNoMetadataEmbeddingStoreIT.java](langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/LocalWeaviateNoMetadataEmbeddingStoreIT.java)
- [langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/WeaviateEmbeddingStoreTest.java](langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/WeaviateEmbeddingStoreTest.java)
- [langchain4j/src/main/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStore.java](langchain4j/src/main/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStore.java)
- [langchain4j/src/test/java/dev/langchain4j/service/tool/ProgrammaticCreatedImmediateReturnToolTest.java](langchain4j/src/test/java/dev/langchain4j/service/tool/ProgrammaticCreatedImmediateReturnToolTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/tool/ReturnBehaviorCombinationsTest.java](langchain4j/src/test/java/dev/langchain4j/service/tool/ReturnBehaviorCombinationsTest.java)

</details>



The `EmbeddingStore` represents a specialized database for storing and searching vector embeddings. In LangChain4j, this interface abstracts the underlying vector database (e.g., PGVector, Pinecone, Milvus), providing a unified API for adding, removing, and performing similarity searches on embedded data.

## The EmbeddingStore Interface

The `EmbeddingStore<Embedded>` interface is the central abstraction for vector persistence [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:24](). It is parameterized by the type of content being embedded, which is typically `TextSegment` [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:22]().

### Key Operations

| Operation | Method | Description |
| :--- | :--- | :--- |
| **Ingestion** | `add(Embedding)` | Adds a vector and returns a generated ID [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:34](). |
| | `add(Embedding, Embedded)` | Adds a vector along with its original content [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:51](). |
| | `addAll(List<Embedding>, List<Embedded>)` | Bulk ingestion of vectors and content [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:68](). |
| **Removal** | `remove(String id)` | Deletes a specific entry by ID [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:115](). |
| | `removeAll(Collection<String> ids)` | Bulk deletion by IDs [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:128](). |
| | `removeAll(Filter filter)` | Deletes entries matching a metadata filter [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:139](). |
| | `removeAll()` | Deletes all entries from the store [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:146](). |
| **Search** | `search(EmbeddingSearchRequest)` | Executes a similarity search based on a query vector [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:161](). |

### Data Flow for Search
The following diagram illustrates how a search request moves from the application through the `EmbeddingStore` to retrieve matches.

**Search Execution Flow**
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Req as "EmbeddingSearchRequest"
    participant Store as "EmbeddingStore Implementation"
    participant Res as "EmbeddingSearchResult"

    App->>Req: "builder().queryEmbedding(vec).maxResults(k).filter(f).build()"
    App->>Store: "search(EmbeddingSearchRequest)"
    Store->>Store: "Apply Metadata Filter (if supported)"
    Store->>Store: "Compute Similarity (e.g. CosineSimilarity.between)"
    Store->>Res: "new EmbeddingSearchResult(List<EmbeddingMatch>)"
    Res-->>App: "Return matches with scores"
```
Sources: [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:151-161](), [langchain4j/src/main/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStore.java:166-179]()

## Common Patterns and Implementations

### InMemoryEmbeddingStore
For testing and small datasets, `InMemoryEmbeddingStore` provides a local, volatile implementation [langchain4j/src/main/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStore.java:59](). It uses a brute-force approach, iterating over all entries to calculate `CosineSimilarity` [langchain4j/src/main/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStore.java:48-179]().
*   **Persistence:** Can be serialized to/from JSON or files via `serializeToJson()` and `serializeToFile(Path)` methods [langchain4j/src/main/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStore.java:50-52]().
*   **Thread Safety:** Uses `CopyOnWriteArrayList` for safe concurrent access [langchain4j/src/main/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStore.java:61]().
*   **Removal:** Supports targeted removal by IDs, filters, or clearing the entire store [langchain4j/src/main/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStore.java:127-153]().

### Bulk Ingestion with EmbeddingStoreIngestor
The `EmbeddingStoreIngestor` represents a complete ingestion pipeline. It orchestrates the transformation of `Document`s into `TextSegment`s, generates embeddings via an `EmbeddingModel`, and persists them to an `EmbeddingStore`.

**Ingestion Pipeline Architecture**
```mermaid
graph TD
    DOC["Document"] --> DT["DocumentTransformer"]
    DT --> DS["DocumentSplitter"]
    DS --> TST["TextSegmentTransformer"]
    TST --> EM["EmbeddingModel.embedAll(segments)"]
    EM --> ES["EmbeddingStore.addAll(embeddings, segments)"]
    
    subgraph "EmbeddingStoreIngestor"
    DT
    DS
    TST
    end
```
Sources: [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStoreIngestor.java:54-99]()

### Metadata Filtering
Filtering allows narrowing search results based on `Metadata` associated with `TextSegment` objects.
*   **Supported Types:** Metadata supports `String`, `UUID`, `Integer`, `Long`, `Float`, and `Double` [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreIT.java:54-113]().
*   **Implementations:** Stores like `PgVectorEmbeddingStore` handle this via a `MetadataHandler` [langchain4j-pgvector/src/main/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStore.java:82]().
*   **InMemory Logic:** `InMemoryEmbeddingStore` applies filters programmatically using `matchesFilter(entry.embedded, filter)` during the search loop [langchain4j/src/main/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStore.java:173-176]().

### Natural Language Filter Building
The `langchain4j-embedding-store-filter-parser-sql` module allows building complex filters using SQL-like syntax [embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/main/java/dev/langchain4j/store/embedding/filter/parser/sql/SqlFilterParser.java:33-79](). It uses `jsqlparser` to convert natural language or SQL strings into the internal `Filter` object tree [embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/main/java/dev/langchain4j/store/embedding/filter/parser/sql/SqlFilterParser.java:20-30]().

**SQL Filter Parsing Flow**
```mermaid
graph TD
    A[SQL WHERE Clause String] --> B{SqlFilterParser.parse()};
    B --> C[JSQLParser Library];
    C --> D{JSqlParser Expression Tree};
    D --> E[LangChain4j Filter Object Tree];
    E --> F[EmbeddingStore.search(request.filter(filter))];
```
Sources: [embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/src/main/java/dev/langchain4j/store/embedding/filter/parser/sql/SqlFilterParser.java:111-122]()

## Integration Testing

LangChain4j provides a robust test infrastructure to ensure consistent behavior across different vector database implementations.

*   **`EmbeddingStoreIT`**: The base class for integration tests. Every new store integration must extend this or `EmbeddingStoreWithFilteringIT` [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreIT.java:16](). It includes tests for adding embeddings with metadata [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreIT.java:22-113]().
*   **`EmbeddingStoreWithFilteringIT`**: Extends the base suite to verify complex filtering logic [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithFilteringIT.java:31]().
*   **`EmbeddingStoreWithRemovalIT`**: Used to verify that `remove` and `removeAll` operations function correctly.

### Implementation Mapping
This diagram shows how a specific implementation (PgVector) maps onto the core interface and the metadata management system.

**Interface to Implementation Mapping**
```mermaid
classDiagram
    class EmbeddingStore {
        <<interface>>
        +add(Embedding)
        +search(EmbeddingSearchRequest)
        +remove(id)
        +removeAll(Collection<String> ids)
        +removeAll(Filter filter)
        +removeAll()
    }

    class PgVectorEmbeddingStore {
        -DataSource datasource
        -MetadataHandler metadataHandler
        -SearchMode searchMode
        +search(EmbeddingSearchRequest)
        +removeAll(Collection<String> ids)
        +removeAll(Filter filter)
        +removeAll()
    }

    class Metadata {
        -Map metadata
    }

    class TextSegment {
        -String text
        -Metadata metadata
    }

    EmbeddingStore <|.. PgVectorEmbeddingStore
    PgVectorEmbeddingStore ..> Metadata : "manages via MetadataHandler"
    TextSegment *-- Metadata
```
Sources: [langchain4j-pgvector/src/main/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStore.java:51-92](), [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:24](), [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:115-148]()

## Observability and Listeners
The `EmbeddingStore` interface supports adding listeners to observe store operations [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:170]().

*   **`addListener(EmbeddingStoreListener)`**: Wraps the store in a `ListeningEmbeddingStore` [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:176]().
*   **Event Dispatching**: Listeners are notified of ingestion and search events, providing hooks for metrics and logging [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:170-177]().

Sources: [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:170-177]()

---

# Page: Vector Database Implementations

# Vector Database Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/integrations/embedding-stores/elasticsearch.md](docs/docs/integrations/embedding-stores/elasticsearch.md)
- [docs/docs/integrations/embedding-stores/infinispan.md](docs/docs/integrations/embedding-stores/infinispan.md)
- [docs/docs/integrations/embedding-stores/milvus.md](docs/docs/integrations/embedding-stores/milvus.md)
- [docs/docs/integrations/embedding-stores/mongodb-atlas.md](docs/docs/integrations/embedding-stores/mongodb-atlas.md)
- [docs/docs/integrations/embedding-stores/opensearch.md](docs/docs/integrations/embedding-stores/opensearch.md)
- [docs/docs/integrations/embedding-stores/oracle.md](docs/docs/integrations/embedding-stores/oracle.md)
- [docs/docs/integrations/embedding-stores/pgvector.md](docs/docs/integrations/embedding-stores/pgvector.md)
- [docs/docs/integrations/embedding-stores/pinecone.md](docs/docs/integrations/embedding-stores/pinecone.md)
- [docs/docs/integrations/embedding-stores/qdrant.md](docs/docs/integrations/embedding-stores/qdrant.md)
- [docs/docs/integrations/embedding-stores/tablestore.md](docs/docs/integrations/embedding-stores/tablestore.md)
- [docs/docs/integrations/embedding-stores/vearch.md](docs/docs/integrations/embedding-stores/vearch.md)
- [docs/docs/integrations/embedding-stores/vespa.md](docs/docs/integrations/embedding-stores/vespa.md)
- [docs/docs/integrations/embedding-stores/weaviate.md](docs/docs/integrations/embedding-stores/weaviate.md)
- [document-transformers/langchain4j-document-transformer-jsoup/pom.xml](document-transformers/langchain4j-document-transformer-jsoup/pom.xml)
- [experimental/langchain4j-experimental-hibernate/pom.xml](experimental/langchain4j-experimental-hibernate/pom.xml)
- [experimental/langchain4j-experimental-hibernate/src/main/java/dev/langchain4j/rag/content/retriever/hibernate/HibernateContentRetriever.java](experimental/langchain4j-experimental-hibernate/src/main/java/dev/langchain4j/rag/content/retriever/hibernate/HibernateContentRetriever.java)
- [experimental/langchain4j-experimental-hibernate/src/test/java/dev/langchain4j/rag/content/retriever/hibernate/CustomerEntity.java](experimental/langchain4j-experimental-hibernate/src/test/java/dev/langchain4j/rag/content/retriever/hibernate/CustomerEntity.java)
- [experimental/langchain4j-experimental-hibernate/src/test/java/dev/langchain4j/rag/content/retriever/hibernate/HibernateContentRetrieverIT.java](experimental/langchain4j-experimental-hibernate/src/test/java/dev/langchain4j/rag/content/retriever/hibernate/HibernateContentRetrieverIT.java)
- [experimental/langchain4j-experimental-hibernate/src/test/java/dev/langchain4j/rag/content/retriever/hibernate/HibernateContentRetrieverTest.java](experimental/langchain4j-experimental-hibernate/src/test/java/dev/langchain4j/rag/content/retriever/hibernate/HibernateContentRetrieverTest.java)
- [experimental/langchain4j-experimental-hibernate/src/test/java/dev/langchain4j/rag/content/retriever/hibernate/OrderEntity.java](experimental/langchain4j-experimental-hibernate/src/test/java/dev/langchain4j/rag/content/retriever/hibernate/OrderEntity.java)
- [experimental/langchain4j-experimental-hibernate/src/test/java/dev/langchain4j/rag/content/retriever/hibernate/ProductEntity.java](experimental/langchain4j-experimental-hibernate/src/test/java/dev/langchain4j/rag/content/retriever/hibernate/ProductEntity.java)
- [experimental/langchain4j-experimental-hibernate/src/test/resources/import-content-retriever.sql](experimental/langchain4j-experimental-hibernate/src/test/resources/import-content-retriever.sql)
- [langchain4j-cassandra/src/main/java/dev/langchain4j/store/embedding/astradb/AstraDbEmbeddingStore.java](langchain4j-cassandra/src/main/java/dev/langchain4j/store/embedding/astradb/AstraDbEmbeddingStore.java)
- [langchain4j-cassandra/src/main/java/dev/langchain4j/store/embedding/cassandra/CassandraEmbeddingStore.java](langchain4j-cassandra/src/main/java/dev/langchain4j/store/embedding/cassandra/CassandraEmbeddingStore.java)
- [langchain4j-cassandra/src/main/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStore.java](langchain4j-cassandra/src/main/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStore.java)
- [langchain4j-cassandra/src/test/java/dev/langchain4j/store/embedding/cassandra/CassandraEmbeddingStoreIT.java](langchain4j-cassandra/src/test/java/dev/langchain4j/store/embedding/cassandra/CassandraEmbeddingStoreIT.java)
- [langchain4j-cassandra/src/test/java/dev/langchain4j/store/embedding/cassandra/CassandraEmbeddingStoreTest.java](langchain4j-cassandra/src/test/java/dev/langchain4j/store/embedding/cassandra/CassandraEmbeddingStoreTest.java)
- [langchain4j-cassandra/src/test/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStoreTest.java](langchain4j-cassandra/src/test/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStoreTest.java)
- [langchain4j-cassandra/src/test/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStoreTestSupport.java](langchain4j-cassandra/src/test/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStoreTestSupport.java)
- [langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/AddEmbeddingsRequest.java](langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/AddEmbeddingsRequest.java)
- [langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/ChromaClient.java](langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/ChromaClient.java)
- [langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/ChromaEmbeddingStore.java](langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/ChromaEmbeddingStore.java)
- [langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/Collection.java](langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/Collection.java)
- [langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/CreateCollectionRequest.java](langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/CreateCollectionRequest.java)
- [langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/QueryRequest.java](langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/QueryRequest.java)
- [langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/QueryResponse.java](langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/QueryResponse.java)
- [langchain4j-chroma/src/test/java/dev/langchain4j/store/embedding/chroma/ChromaEmbeddingStoreIT.java](langchain4j-chroma/src/test/java/dev/langchain4j/store/embedding/chroma/ChromaEmbeddingStoreIT.java)
- [langchain4j-chroma/src/test/java/dev/langchain4j/store/embedding/chroma/ChromaEmbeddingStoreRemovalIT.java](langchain4j-chroma/src/test/java/dev/langchain4j/store/embedding/chroma/ChromaEmbeddingStoreRemovalIT.java)
- [langchain4j-chroma/src/test/java/dev/langchain4j/store/embedding/chroma/ChromaEmbeddingStoreTest.java](langchain4j-chroma/src/test/java/dev/langchain4j/store/embedding/chroma/ChromaEmbeddingStoreTest.java)
- [langchain4j-core-jackson3/src/main/java/dev/langchain4j/jackson3/Jackson3ProviderJsonCodec.java](langchain4j-core-jackson3/src/main/java/dev/langchain4j/jackson3/Jackson3ProviderJsonCodec.java)
- [langchain4j-core-jackson3/src/test/java/dev/langchain4j/jackson3/Jackson3InclusionParityTest.java](langchain4j-core-jackson3/src/test/java/dev/langchain4j/jackson3/Jackson3InclusionParityTest.java)
- [langchain4j-couchbase/src/main/java/dev/langchain4j/store/embedding/couchbase/CouchbaseEmbeddingStore.java](langchain4j-couchbase/src/main/java/dev/langchain4j/store/embedding/couchbase/CouchbaseEmbeddingStore.java)
- [langchain4j-couchbase/src/main/java/dev/langchain4j/store/embedding/couchbase/Document.java](langchain4j-couchbase/src/main/java/dev/langchain4j/store/embedding/couchbase/Document.java)
- [langchain4j-couchbase/src/test/java/dev/langchain4j/store/embedding/couchbase/CouchbaseCloudEmbeddingStoreIT.java](langchain4j-couchbase/src/test/java/dev/langchain4j/store/embedding/couchbase/CouchbaseCloudEmbeddingStoreIT.java)
- [langchain4j-couchbase/src/test/java/dev/langchain4j/store/embedding/couchbase/CouchbaseCloudEmbeddingStoreRemovalIT.java](langchain4j-couchbase/src/test/java/dev/langchain4j/store/embedding/couchbase/CouchbaseCloudEmbeddingStoreRemovalIT.java)
- [langchain4j-couchbase/src/test/java/dev/langchain4j/store/embedding/couchbase/CouchbaseEmbeddingStoreIT.java](langchain4j-couchbase/src/test/java/dev/langchain4j/store/embedding/couchbase/CouchbaseEmbeddingStoreIT.java)
- [langchain4j-couchbase/src/test/java/dev/langchain4j/store/embedding/couchbase/CouchbaseEmbeddingStoreRemovalIT.java](langchain4j-couchbase/src/test/java/dev/langchain4j/store/embedding/couchbase/CouchbaseEmbeddingStoreRemovalIT.java)
- [langchain4j-couchbase/src/test/java/dev/langchain4j/store/embedding/couchbase/CouchbaseTestUtils.java](langchain4j-couchbase/src/test/java/dev/langchain4j/store/embedding/couchbase/CouchbaseTestUtils.java)
- [langchain4j-elasticsearch/revapi.json](langchain4j-elasticsearch/revapi.json)
- [langchain4j-elasticsearch/src/main/java/dev/langchain4j/rag/content/retriever/elasticsearch/ElasticsearchContentRetriever.java](langchain4j-elasticsearch/src/main/java/dev/langchain4j/rag/content/retriever/elasticsearch/ElasticsearchContentRetriever.java)
- [langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/AbstractElasticsearchEmbeddingStore.java](langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/AbstractElasticsearchEmbeddingStore.java)
- [langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/Document.java](langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/Document.java)
- [langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchConfiguration.java](langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchConfiguration.java)
- [langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchConfigurationFullText.java](langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchConfigurationFullText.java)
- [langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchConfigurationHybrid.java](langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchConfigurationHybrid.java)
- [langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchConfigurationKnn.java](langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchConfigurationKnn.java)
- [langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchConfigurationScript.java](langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchConfigurationScript.java)
- [langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStore.java](langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStore.java)
- [langchain4j-elasticsearch/src/test/java/dev/langchain4j/example/elasticsearch/ElasticsearchConfigurationCustom.java](langchain4j-elasticsearch/src/test/java/dev/langchain4j/example/elasticsearch/ElasticsearchConfigurationCustom.java)
- [langchain4j-elasticsearch/src/test/java/dev/langchain4j/example/elasticsearch/ElasticsearchConfigurationCustomIT.java](langchain4j-elasticsearch/src/test/java/dev/langchain4j/example/elasticsearch/ElasticsearchConfigurationCustomIT.java)
- [langchain4j-elasticsearch/src/test/java/dev/langchain4j/rag/content/retriever/elasticsearch/ElasticsearchContentRetrieverFusionTest.java](langchain4j-elasticsearch/src/test/java/dev/langchain4j/rag/content/retriever/elasticsearch/ElasticsearchContentRetrieverFusionTest.java)
- [langchain4j-elasticsearch/src/test/java/dev/langchain4j/rag/content/retriever/elasticsearch/ElasticsearchContentRetrieverIT.java](langchain4j-elasticsearch/src/test/java/dev/langchain4j/rag/content/retriever/elasticsearch/ElasticsearchContentRetrieverIT.java)
- [langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/AbstractElasticsearchEmbeddingStoreIT.java](langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/AbstractElasticsearchEmbeddingStoreIT.java)
- [langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchClientHelper.java](langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchClientHelper.java)
- [langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchConfigurationHybridTest.java](langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchConfigurationHybridTest.java)
- [langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStoreKnnIT.java](langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStoreKnnIT.java)
- [langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStoreKnnWithConfigurationIT.java](langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStoreKnnWithConfigurationIT.java)
- [langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStoreRefreshIT.java](langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStoreRefreshIT.java)
- [langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStoreRefreshTest.java](langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStoreRefreshTest.java)
- [langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStoreRemovalIT.java](langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStoreRemovalIT.java)
- [langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStoreScriptIT.java](langchain4j-elasticsearch/src/test/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStoreScriptIT.java)
- [langchain4j-hibernate/pom.xml](langchain4j-hibernate/pom.xml)
- [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/InfinispanEmbeddingStore.java](langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/InfinispanEmbeddingStore.java)
- [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/InfinispanMetadataFilterMapper.java](langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/InfinispanMetadataFilterMapper.java)
- [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/InfinispanStoreConfiguration.java](langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/InfinispanStoreConfiguration.java)
- [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/LangChainInfinispanItem.java](langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/LangChainInfinispanItem.java)
- [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/LangChainItemMarshaller.java](langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/LangChainItemMarshaller.java)
- [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/LangChainMetadata.java](langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/LangChainMetadata.java)
- [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/LangChainMetadataMarshaller.java](langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/LangChainMetadataMarshaller.java)
- [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/LangchainSchemaCreator.java](langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/LangchainSchemaCreator.java)
- [langchain4j-infinispan/src/test/java/dev/langchain4j/store/embedding/infinispan/InfinispanEmbeddingStoreRemovalIT.java](langchain4j-infinispan/src/test/java/dev/langchain4j/store/embedding/infinispan/InfinispanEmbeddingStoreRemovalIT.java)
- [langchain4j-infinispan/src/test/java/dev/langchain4j/store/embedding/infinispan/InfinispanEmbeddingStoreWithFilterIT.java](langchain4j-infinispan/src/test/java/dev/langchain4j/store/embedding/infinispan/InfinispanEmbeddingStoreWithFilterIT.java)
- [langchain4j-infinispan/src/test/java/dev/langchain4j/store/embedding/infinispan/InfinispanMetadataFilterMapperTest.java](langchain4j-infinispan/src/test/java/dev/langchain4j/store/embedding/infinispan/InfinispanMetadataFilterMapperTest.java)
- [langchain4j-mariadb/src/main/java/dev/langchain4j/store/embedding/mariadb/ColumnFilterMapper.java](langchain4j-mariadb/src/main/java/dev/langchain4j/store/embedding/mariadb/ColumnFilterMapper.java)
- [langchain4j-mariadb/src/main/java/dev/langchain4j/store/embedding/mariadb/JSONFilterMapper.java](langchain4j-mariadb/src/main/java/dev/langchain4j/store/embedding/mariadb/JSONFilterMapper.java)
- [langchain4j-mariadb/src/main/java/dev/langchain4j/store/embedding/mariadb/MariaDbFilterMapper.java](langchain4j-mariadb/src/main/java/dev/langchain4j/store/embedding/mariadb/MariaDbFilterMapper.java)
- [langchain4j-mariadb/src/test/java/dev/langchain4j/store/embedding/mariadb/ColumnFilterMapperTest.java](langchain4j-mariadb/src/test/java/dev/langchain4j/store/embedding/mariadb/ColumnFilterMapperTest.java)
- [langchain4j-mariadb/src/test/java/dev/langchain4j/store/embedding/mariadb/JSONFilterMapperTest.java](langchain4j-mariadb/src/test/java/dev/langchain4j/store/embedding/mariadb/JSONFilterMapperTest.java)
- [langchain4j-mariadb/src/test/java/dev/langchain4j/store/embedding/mariadb/MariaDbEmbeddingStoreConfigIT.java](langchain4j-mariadb/src/test/java/dev/langchain4j/store/embedding/mariadb/MariaDbEmbeddingStoreConfigIT.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/resourcesastools/DefaultMcpResourcesAsToolsPresenter.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/resourcesastools/DefaultMcpResourcesAsToolsPresenter.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/resourcesastools/GetResourceToolExecutor.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/resourcesastools/GetResourceToolExecutor.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/resourcesastools/ListResourcesToolExecutor.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/resourcesastools/ListResourcesToolExecutor.java)
- [langchain4j-mcp/src/main/java/dev/langchain4j/mcp/resourcesastools/McpResourcesAsToolsPresenter.java](langchain4j-mcp/src/main/java/dev/langchain4j/mcp/resourcesastools/McpResourcesAsToolsPresenter.java)
- [langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/integration/McpResourcesAsToolsTestBase.java](langchain4j-mcp/src/test/java/dev/langchain4j/mcp/client/integration/McpResourcesAsToolsTestBase.java)
- [langchain4j-milvus-v2/src/main/java/dev/langchain4j/store/embedding/milvus/v2/CollectionRequestBuilder.java](langchain4j-milvus-v2/src/main/java/dev/langchain4j/store/embedding/milvus/v2/CollectionRequestBuilder.java)
- [langchain4j-milvus-v2/src/main/java/dev/langchain4j/store/embedding/milvus/v2/MilvusV2MetadataFilterMapper.java](langchain4j-milvus-v2/src/main/java/dev/langchain4j/store/embedding/milvus/v2/MilvusV2MetadataFilterMapper.java)
- [langchain4j-milvus-v2/src/test/java/dev/langchain4j/store/embedding/milvus/v2/CollectionRequestBuilderTest.java](langchain4j-milvus-v2/src/test/java/dev/langchain4j/store/embedding/milvus/v2/CollectionRequestBuilderTest.java)
- [langchain4j-milvus-v2/src/test/java/dev/langchain4j/store/embedding/milvus/v2/MilvusV2ContainsStringIT.java](langchain4j-milvus-v2/src/test/java/dev/langchain4j/store/embedding/milvus/v2/MilvusV2ContainsStringIT.java)
- [langchain4j-milvus-v2/src/test/java/dev/langchain4j/store/embedding/milvus/v2/MilvusV2EmbeddingStoreIT.java](langchain4j-milvus-v2/src/test/java/dev/langchain4j/store/embedding/milvus/v2/MilvusV2EmbeddingStoreIT.java)
- [langchain4j-milvus-v2/src/test/java/dev/langchain4j/store/embedding/milvus/v2/MilvusV2MetadataFilterMapperTest.java](langchain4j-milvus-v2/src/test/java/dev/langchain4j/store/embedding/milvus/v2/MilvusV2MetadataFilterMapperTest.java)
- [langchain4j-milvus-v2/src/test/java/dev/langchain4j/store/embedding/milvus/v2/MilvusV2MetadataKeyEscapingIT.java](langchain4j-milvus-v2/src/test/java/dev/langchain4j/store/embedding/milvus/v2/MilvusV2MetadataKeyEscapingIT.java)
- [langchain4j-milvus/README.MD](langchain4j-milvus/README.MD)
- [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/CollectionOperationsExecutor.java](langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/CollectionOperationsExecutor.java)
- [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/CollectionRequestBuilder.java](langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/CollectionRequestBuilder.java)
- [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/Generator.java](langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/Generator.java)
- [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/Mapper.java](langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/Mapper.java)
- [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStore.java](langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStore.java)
- [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusMetadataFilterMapper.java](langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusMetadataFilterMapper.java)
- [langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/CollectionRequestBuilderTest.java](langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/CollectionRequestBuilderTest.java)
- [langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MapperTest.java](langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MapperTest.java)
- [langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MilvusContainsStringIT.java](langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MilvusContainsStringIT.java)
- [langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStoreIT.java](langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStoreIT.java)
- [langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStoreRemovalIT.java](langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStoreRemovalIT.java)
- [langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MilvusMetadataFilterMapperTest.java](langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MilvusMetadataFilterMapperTest.java)
- [langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MilvusMetadataKeyEscapingIT.java](langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MilvusMetadataKeyEscapingIT.java)
- [langchain4j-oracle/pom.xml](langchain4j-oracle/pom.xml)
- [langchain4j-pgvector/src/main/java/dev/langchain4j/store/embedding/pgvector/ColumnFilterMapper.java](langchain4j-pgvector/src/main/java/dev/langchain4j/store/embedding/pgvector/ColumnFilterMapper.java)
- [langchain4j-pgvector/src/main/java/dev/langchain4j/store/embedding/pgvector/DefaultMetadataStorageConfig.java](langchain4j-pgvector/src/main/java/dev/langchain4j/store/embedding/pgvector/DefaultMetadataStorageConfig.java)
- [langchain4j-pgvector/src/main/java/dev/langchain4j/store/embedding/pgvector/JSONFilterMapper.java](langchain4j-pgvector/src/main/java/dev/langchain4j/store/embedding/pgvector/JSONFilterMapper.java)
- [langchain4j-pgvector/src/main/java/dev/langchain4j/store/embedding/pgvector/PgVectorFilterMapper.java](langchain4j-pgvector/src/main/java/dev/langchain4j/store/embedding/pgvector/PgVectorFilterMapper.java)
- [langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingIndexedStoreIT.java](langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingIndexedStoreIT.java)
- [langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStoreConfigIT.java](langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStoreConfigIT.java)
- [langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStoreIT.java](langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStoreIT.java)
- [langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStoreRemovalIT.java](langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorEmbeddingStoreRemovalIT.java)
- [langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorFilterMapperTest.java](langchain4j-pgvector/src/test/java/dev/langchain4j/store/embedding/pgvector/PgVectorFilterMapperTest.java)
- [langchain4j-pgvector/src/test/resources/logback-test.xml](langchain4j-pgvector/src/test/resources/logback-test.xml)
- [langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStore.java](langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStore.java)
- [langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeHelper.java](langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeHelper.java)
- [langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeIndexConfig.java](langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeIndexConfig.java)
- [langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconePodIndexConfig.java](langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconePodIndexConfig.java)
- [langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeServerlessIndexConfig.java](langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeServerlessIndexConfig.java)
- [langchain4j-pinecone/src/test/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStoreIT.java](langchain4j-pinecone/src/test/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStoreIT.java)
- [langchain4j-pinecone/src/test/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStoreRemovalIT.java](langchain4j-pinecone/src/test/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStoreRemovalIT.java)
- [langchain4j-pinecone/src/test/java/dev/langchain4j/store/embedding/pinecone/PineconeHelperTest.java](langchain4j-pinecone/src/test/java/dev/langchain4j/store/embedding/pinecone/PineconeHelperTest.java)
- [langchain4j-pinecone/src/test/java/dev/langchain4j/store/embedding/pinecone/PineconeNamespaceHelper.java](langchain4j-pinecone/src/test/java/dev/langchain4j/store/embedding/pinecone/PineconeNamespaceHelper.java)
- [langchain4j-qdrant/src/main/java/dev/langchain4j/store/embedding/qdrant/ObjectFactory.java](langchain4j-qdrant/src/main/java/dev/langchain4j/store/embedding/qdrant/ObjectFactory.java)
- [langchain4j-qdrant/src/main/java/dev/langchain4j/store/embedding/qdrant/QdrantEmbeddingStore.java](langchain4j-qdrant/src/main/java/dev/langchain4j/store/embedding/qdrant/QdrantEmbeddingStore.java)
- [langchain4j-qdrant/src/main/java/dev/langchain4j/store/embedding/qdrant/QdrantFilterConverter.java](langchain4j-qdrant/src/main/java/dev/langchain4j/store/embedding/qdrant/QdrantFilterConverter.java)
- [langchain4j-qdrant/src/main/java/dev/langchain4j/store/embedding/qdrant/ValueMapFactory.java](langchain4j-qdrant/src/main/java/dev/langchain4j/store/embedding/qdrant/ValueMapFactory.java)
- [langchain4j-qdrant/src/test/java/dev/langchain4j/store/embedding/qdrant/QdrantEmbeddingStoreIT.java](langchain4j-qdrant/src/test/java/dev/langchain4j/store/embedding/qdrant/QdrantEmbeddingStoreIT.java)
- [langchain4j-qdrant/src/test/java/dev/langchain4j/store/embedding/qdrant/QdrantEmbeddingStoreWithRemovalIT.java](langchain4j-qdrant/src/test/java/dev/langchain4j/store/embedding/qdrant/QdrantEmbeddingStoreWithRemovalIT.java)
- [langchain4j-qdrant/src/test/java/dev/langchain4j/store/embedding/qdrant/QdrantFilterConverterTest.java](langchain4j-qdrant/src/test/java/dev/langchain4j/store/embedding/qdrant/QdrantFilterConverterTest.java)
- [langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/LocalWeaviateEmbeddingStoreRemovalIT.java](langchain4j-weaviate/src/test/java/dev/langchain4j/store/embedding/weaviate/LocalWeaviateEmbeddingStoreRemovalIT.java)

</details>



This page provides a technical survey of the various `EmbeddingStore` implementations in LangChain4j. It covers how different vector databases are integrated, their specific configuration parameters, indexing strategies, and how they handle metadata filtering.

## Overview of Integration Architecture

LangChain4j integrates with over 20 vector databases by implementing the `EmbeddingStore<TextSegment>` interface [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStore.java:59](). The integration layer typically consists of a store implementation, a builder for configuration, and a metadata mapper that translates LangChain4j `Filter` objects into database-specific query DSLs.

### Data Flow: Embedding Search
The following diagram illustrates the flow from a natural language query to a database-specific search execution.

**Search Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query (String)"]
        Model["EmbeddingModel (e.g., AllMiniLmL6V2QuantizedEmbeddingModel)"]
    end

    subgraph "LangChain4j Core"
        Req["EmbeddingSearchRequest"]
        LCFilter["dev.langchain4j.store.embedding.filter.Filter"]
    end

    subgraph "Vector Database Implementations"
        Store["EmbeddingStore Implementation (e.g., MilvusEmbeddingStore)"]
        Mapper["MetadataFilterMapper (e.g., MilvusMetadataFilterMapper)"]
        Client["Native DB Client (e.g., MilvusServiceClient)"]
    end

    UserQuery -->|embed| Model
    Model -->|vector| Req
    LCFilter --> Req
    Req --> Store
    Store -->|map| Mapper
    Mapper -->|Native Expression| Client
    Client -->|Execute Search| DB[(Vector Database)]
```
Sources: [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStore.java:34-37](), [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStore.java:21](), [langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStore.java:140-150]()

---

## Major Implementations

### 1. Milvus
`MilvusEmbeddingStore` supports both local and managed (Zilliz) instances [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStore.java:52-54]().

*   **Indexing**: Supports various index types including `FLAT`, `IVF_FLAT`, and `HNSW` [langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStoreIT.java:23-24]().
*   **Consistency**: Configurable consistency levels via `ConsistencyLevelEnum` (e.g., `STRONG`, `EVENTUALLY`) [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStore.java:127]().
*   **Data Handling**: Automatically creates collections and indexes if they do not exist [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStore.java:137-149]().
*   **Metadata**: Uses `MilvusMetadataFilterMapper` to convert filters into Milvus boolean expressions [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStore.java:21]().
*   **Mapping**: Uses `Mapper.toEmbeddingMatches` to transform raw `SearchResultsWrapper` into LangChain4j domain objects [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/Mapper.java:62-69]().

Sources: [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStore.java:59-152](), [langchain4j-milvus/src/test/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStoreIT.java:49-61](), [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/Mapper.java:62-99]()

### 2. Weaviate
`WeaviateEmbeddingStore` represents the Weaviate vector database, assuming cosine distance by default [langchain4j-weaviate/src/main/java/dev/langchain4j/store/embedding/weaviate/WeaviateEmbeddingStore.java:51-54]().

*   **Deduplication**: Can generate hashed IDs based on text segments to avoid duplicates [docs/docs/integrations/embedding-stores/weaviate.md:33]().
*   **Transport**: Supports GRPC for batch inserts while using HTTP for search operations [docs/docs/integrations/embedding-stores/weaviate.md:35]().
*   **Metadata**: Metadata can be stored in a dedicated field (default `_metadata`) or at the root of the Weaviate object [docs/docs/integrations/embedding-stores/weaviate.md:38-39]().

Sources: [docs/docs/integrations/embedding-stores/weaviate.md:26-40]()

### 3. PGVector (PostgreSQL)
`PgVectorEmbeddingStore` leverages the `pgvector` extension for PostgreSQL [docs/docs/integrations/embedding-stores/pgvector.md:7-9]().

*   **Indexing**: Supports `IVFFlat` and `HNSW` indexes. Users can configure parameters like `m`, `ef_construction`, and `lists` [docs/docs/integrations/embedding-stores/pgvector.md:46-52]().
*   **Configuration**: Can be initialized using a `DataSource` or individual parameters like `host`, `port`, `user`, and `password` [docs/docs/integrations/embedding-stores/pgvector.md:32-40]().
*   **Metadata**: Supports storing and filtering by metadata, with a default `metadata` column [docs/docs/integrations/embedding-stores/pgvector.md:44]().

Sources: [docs/docs/integrations/embedding-stores/pgvector.md:28-55]()

### 4. Elasticsearch & OpenSearch
These implementations share similar architectural patterns but use different client libraries.

*   **Elasticsearch**: Supports multiple search strategies via `ElasticsearchConfiguration`:
    *   `ElasticsearchConfigurationKnn`: Faster, approximate search [langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStore.java:28]().
    *   `ElasticsearchConfigurationScript`: Brute force, 100% accurate [langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStore.java:27]().
*   **OpenSearch**: Supports AWS-specific signing and Amazon OpenSearch Service [docs/docs/integrations/embedding-stores/opensearch.md:33]().

Sources: [langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStore.java:24-33](), [docs/docs/integrations/embedding-stores/elasticsearch.md:7-15]()

### 5. Pinecone
`PineconeEmbeddingStore` is a managed-only implementation [langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStore.java:42]().

*   **Namespacing**: Supports organization of embeddings into namespaces [langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStore.java:69]().
*   **Metadata Limitation**: **Warning**: Pinecone stores all numbers as floating-point. Large `Long` values (e.g., 1746714878034235396) in metadata may lose precision [langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStore.java:46-51]().
*   **Configuration**: Supports `PineconeServerlessIndexConfig` and `PineconePodIndexConfig` for automated index creation [langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStore.java:71]().

Sources: [langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStore.java:53-91]()

### 6. Qdrant
`QdrantEmbeddingStore` represents a Qdrant collection as an embedding store [langchain4j-qdrant/src/main/java/dev/langchain4j/store/embedding/qdrant/QdrantEmbeddingStore.java:53]().

*   **Transport**: Uses GRPC for high-performance communication [langchain4j-qdrant/src/main/java/dev/langchain4j/store/embedding/qdrant/QdrantEmbeddingStore.java:77]().
*   **Filtering**: Translates LangChain4j filters using `QdrantFilterConverter` [langchain4j-qdrant/src/main/java/dev/langchain4j/store/embedding/qdrant/QdrantEmbeddingStore.java:36]().
*   **Payload**: Text segments and metadata are stored in the Qdrant payload [langchain4j-qdrant/src/main/java/dev/langchain4j/store/embedding/qdrant/QdrantEmbeddingStore.java:158-160]().

Sources: [langchain4j-qdrant/src/main/java/dev/langchain4j/store/embedding/qdrant/QdrantEmbeddingStore.java:53-170]()

### 7. Azure AI Search
The `AzureAiSearchEmbeddingStore` integrates with Azure's cloud search service.

*   **Indexing**: Uses `SearchIndexClient` to manage schemas [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java:10-14]().
*   **Configuration**: Requires an `endpoint` and `apiKey` (or `AzureKeyCredential`) [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java:38-40]().
*   **Robustness**: Employs `RetryUtils` for index deletion operations during cleanup [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java:63]().

Sources: [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java:29-132](), [langchain4j-core/src/main/java/dev/langchain4j/internal/RetryUtils.java:189-191]()

### 8. Chroma
`ChromaEmbeddingStore` supports both V1 and V2 of the Chroma API [langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/ChromaEmbeddingStore.java:54-79]().

*   **API Versioning**: Can be configured to use `ChromaApiVersion.V1` or `ChromaApiVersion.V2` [langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/ChromaEmbeddingStore.java:54]().
*   **Collection Management**: Automatically creates collections if they do not exist [langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/ChromaEmbeddingStore.java:81-83]().
*   **Distance Metric**: Detects and uses the distance metric (e.g., cosine, L2) of an existing collection [langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/ChromaEmbeddingStore.java:34-36]().

Sources: [langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/ChromaEmbeddingStore.java:31-88]()

### 9. Cassandra / AstraDB
`CassandraEmbeddingStore` and `AstraDbEmbeddingStore` provide integration with Apache Cassandra and DataStax AstraDB respectively.

*   **Cassandra**: `CassandraEmbeddingStore` uses a `CqlSession` to connect to a Cassandra cluster [langchain4j-cassandra/src/main/java/dev/langchain4j/store/embedding/cassandra/CassandraEmbeddingStore.java:60]().
*   **AstraDB**: `AstraDbEmbeddingStore` extends `CassandraEmbeddingStore` and is specifically tailored for AstraDB, often requiring a token and database ID [langchain4j-cassandra/src/main/java/dev/langchain4j/store/embedding/astradb/AstraDbEmbeddingStore.java:34-36]().
*   **Chat Memory**: Cassandra also supports `CassandraChatMemoryStore` for persistent chat memory [langchain4j-cassandra/src/main/java/dev/langchain4j/store/memory/chat/cassandra/CassandraChatMemoryStore.java:28]().

Sources: [langchain4j-cassandra/src/main/java/dev/langchain4j/store/embedding/cassandra/CassandraEmbeddingStore.java:60-100](), [langchain4j-cassandra/src/main/java/dev/langchain4j/store/embedding/astradb/AstraDbEmbeddingStore.java:34-36]()

### 10. Infinispan
`InfinispanEmbeddingStore` integrates with Infinispan, an in-memory data grid [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/InfinispanEmbeddingStore.java:30]().

*   **Querying**: Uses Infinispan Query Language (IQL) for searching and filtering [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/InfinispanEmbeddingStore.java:160-161]().
*   **Metadata Mapping**: `InfinispanMetadataFilterMapper` translates LangChain4j `Filter` objects into IQL expressions [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/InfinispanMetadataFilterMapper.java:24]().
*   **Marshalling**: Requires custom marshallers (e.g., `LangChainItemMarshaller`) for storing complex objects [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/LangChainItemMarshaller.java:24]().

Sources: [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/InfinispanEmbeddingStore.java:30-161](), [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/InfinispanMetadataFilterMapper.java:24-82]()

### 11. Oracle
`OracleEmbeddingStore` provides integration with Oracle Database.

*   **JDBC**: Relies on JDBC drivers (e.g., `ojdbc8`) for connectivity [langchain4j-oracle/pom.xml:31-33]().
*   **Testcontainers**: Uses `Testcontainers` with `oracle-free` image for integration testing [langchain4j-oracle/pom.xml:82-85]().

Sources: [langchain4j-oracle/pom.xml:12-15]()

### 12. MariaDB
`MariaDBEmbeddingStore` integrates with MariaDB.

*   **JDBC**: Uses `mariadb-java-client` for database interaction [langchain4j-hibernate/pom.xml:119-121]().
*   **Testcontainers**: Leverages `Testcontainers` with a MariaDB image for testing [langchain4j-hibernate/pom.xml:113-116]().

Sources: [langchain4j-hibernate/pom.xml:113-121]()

### 13. Hibernate
The `langchain4j-hibernate` module provides an `EmbeddingStore` implementation that leverages Hibernate ORM and its vector capabilities.

*   **Hibernate Vector**: Depends on `hibernate-vector` for vector storage and querying [langchain4j-hibernate/pom.xml:41-44]().
*   **Database Support**: Tested with various databases including PostgreSQL, DB2, Oracle, MariaDB, and MSSQL via `Testcontainers` [langchain4j-hibernate/pom.xml:70-141]().
*   **Annotation Processing**: Uses `hibernate-processor` for annotation processing during compilation [langchain4j-hibernate/pom.xml:171-174]().

Sources: [langchain4j-hibernate/pom.xml:12-14](), [langchain4j-hibernate/pom.xml:34-177]()

### 14. Vespa
`VespaEmbeddingStore` integrates with Vespa, an open-source big data serving engine.

*   **Document API**: Interacts with Vespa's Document API for data operations [docs/docs/integrations/embedding-stores/vespa.md:26]().
*   **Query API**: Uses Vespa's Query API for vector search [docs/docs/integrations/embedding-stores/vespa.md:27]().
*   **Configuration**: Requires `endpoint`, `application`, and `documentType` [docs/docs/integrations/embedding-stores/vespa.md:28]().

Sources: [docs/docs/integrations/embedding-stores/vespa.md:26-28]()

### 15. Couchbase
`CouchbaseEmbeddingStore` integrates with Couchbase Capella.

*   **Configuration**: Requires `connectionString`, `username`, `password`, `bucketName`, `scopeName`, and `collectionName` [docs/docs/integrations/embedding-stores/couchbase.md:29-34]().
*   **Vector Search**: Leverages Couchbase's vector search capabilities [docs/docs/integrations/embedding-stores/couchbase.md:25]().

Sources: [docs/docs/integrations/embedding-stores/couchbase.md:25-34]()

### 16. Azure Cosmos
`AzureCosmosEmbeddingStore` integrates with Azure Cosmos DB.

*   **Configuration**: Requires `endpoint`, `key`, `databaseName`, and `containerName` [docs/docs/integrations/embedding-stores/azure-cosmos.md:29-32]().
*   **Vector Index**: Assumes a vector index is configured on the specified container [docs/docs/integrations/embedding-stores/azure-cosmos.md:25]().

Sources: [docs/docs/integrations/embedding-stores/azure-cosmos.md:25-32]()

### 17. Coherence
`CoherenceEmbeddingStore` integrates with Oracle Coherence.

*   **Configuration**: Requires a `NamedMap` instance [docs/docs/integrations/embedding-stores/coherence.md:29]().
*   **Filtering**: Supports metadata filtering using Coherence Query Language (CoQL) [docs/docs/integrations/embedding-stores/coherence.md:25]().

Sources: [docs/docs/integrations/embedding-stores/coherence.md:25-29]()

### 18. Tablestore
`TablestoreEmbeddingStore` integrates with Alibaba Cloud Tablestore.

*   **Configuration**: Requires `endpoint`, `accessKeyId`, `accessKeySecret`, `instanceName`, and `tableName` [docs/docs/integrations/embedding-stores/tablestore.md:26]().
*   **Vector Index**: Assumes a vector index is configured on the specified table [docs/docs/integrations/embedding-stores/tablestore.md:25]().

Sources: [docs/docs/integrations/embedding-stores/tablestore.md:25-26]()

### 19. MongoDB Atlas
`MongoDbAtlasEmbeddingStore` integrates with MongoDB Atlas.

*   **Configuration**: Requires `connectionString`, `databaseName`, `collectionName`, and `vectorSearchIndexName` [docs/docs/integrations/embedding-stores/mongodb-atlas.md:29-32]().
*   **Vector Search**: Leverages MongoDB Atlas Vector Search [docs/docs/integrations/embedding-stores/mongodb-atlas.md:25]().

Sources: [docs/docs/integrations/embedding-stores/mongodb-atlas.md:25-32]()

---

## Technical Comparison of Capabilities

| Embedding Store | Storing Metadata | Filtering by Metadata | Removing Embeddings |
| :--- | :--- | :--- | :--- |
| **Milvus** | ✅ | ✅ | ✅ |
| **PGVector** | ✅ | ✅ | ✅ |
| **Pinecone** | ✅ | ✅ | ✅ |
| **Elasticsearch** | ✅ | ✅ | ✅ |
| **Azure AI Search** | ✅ | ✅ | ✅ |
| **Qdrant** | ✅ | ✅ | ✅ |
| **Weaviate** | ✅ | ✅ | ✅ |
| **Chroma** | ✅ | ✅ | ✅ |
| **MongoDB Atlas** | ✅ | ✅ | ✅ |
| **Infinispan** | ✅ | ✅ | ✅ |
| **Oracle** | ✅ | ✅ | ✅ |
| **MariaDB** | ✅ | ✅ | ✅ |
| **Hibernate** | ✅ | ✅ | ✅ |
| **Vespa** | ✅ | ✅ | ✅ |
| **Couchbase** | ✅ | ✅ | ✅ |
| **Azure Cosmos** | ✅ | ✅ | ✅ |
| **Coherence** | ✅ | ✅ | ✅ |
| **Tablestore** | ✅ | ✅ | ✅ |

Sources: [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStore.java:56-58](), [langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStore.java:129-137](), [langchain4j-qdrant/src/main/java/dev/langchain4j/store/embedding/qdrant/QdrantEmbeddingStore.java:173-181](), [langchain4j-weaviate/src/main/java/dev/langchain4j/store/embedding/weaviate/WeaviateEmbeddingStore.java:80-86]()

---

## Code Entity Mapping

The following diagram bridges the high-level system concepts to the specific Java classes and packages found in the repository.

**System Entity Mapping**
```mermaid
classDiagram
    class EmbeddingStore {
        <<interface>>
        +add(Embedding)
        +search(EmbeddingSearchRequest)
        +remove(String id)
        +removeAll(Collection ids)
    }

    class MilvusEmbeddingStore {
        -MilvusServiceClient milvusClient
        -String collectionName
        +dropCollection()
    }

    class WeaviateEmbeddingStore {
        -WeaviateClient client
        -String objectClass
        +add(Embedding)
    }

    class ElasticsearchEmbeddingStore {
        -ElasticsearchClient client
        -ElasticsearchConfiguration configuration
    }

    class PineconeEmbeddingStore {
        -Index index
        -String nameSpace
    }

    class QdrantEmbeddingStore {
        -QdrantClient client
        -String collectionName
    }

    class ChromaEmbeddingStore {
        -ChromaClient chromaClient
        -String collectionName
    }

    class CassandraEmbeddingStore {
        -CqlSession cqlSession
        -String keyspaceName
    }

    class AstraDbEmbeddingStore {
        -CqlSession cqlSession
        -String keyspaceName
    }

    class InfinispanEmbeddingStore {
        -RemoteCache<String, LangChainItem> cache
    }

    class OracleEmbeddingStore {
        -DataSource dataSource
        -String tableName
    }

    class MariaDBEmbeddingStore {
        -DataSource dataSource
        -String tableName
    }

    class HibernateEmbeddingStore {
        -EntityManagerFactory entityManagerFactory
        -String entityName
    }

    EmbeddingStore <|.. MilvusEmbeddingStore
    EmbeddingStore <|.. WeaviateEmbeddingStore
    EmbeddingStore <|.. ElasticsearchEmbeddingStore
    EmbeddingStore <|.. PineconeEmbeddingStore
    EmbeddingStore <|.. QdrantEmbeddingStore
    EmbeddingStore <|.. ChromaEmbeddingStore
    EmbeddingStore <|.. CassandraEmbeddingStore
    EmbeddingStore <|.. AstraDbEmbeddingStore
    EmbeddingStore <|.. InfinispanEmbeddingStore
    EmbeddingStore <|.. OracleEmbeddingStore
    EmbeddingStore <|.. MariaDBEmbeddingStore
    EmbeddingStore <|.. HibernateEmbeddingStore

    MilvusEmbeddingStore ..> MilvusMetadataFilterMapper : uses
    PineconeEmbeddingStore ..> PineconeMetadataFilterMapper : uses
    QdrantEmbeddingStore ..> QdrantFilterConverter : uses
    ChromaEmbeddingStore ..> ChromaMetadataFilterMapper : uses
    InfinispanEmbeddingStore ..> InfinispanMetadataFilterMapper : uses
```
Sources: [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStore.java:59](), [langchain4j-weaviate/src/main/java/dev/langchain4j/store/embedding/weaviate/WeaviateEmbeddingStore.java:54](), [langchain4j-elasticsearch/src/main/java/dev/langchain4j/store/embedding/elasticsearch/ElasticsearchEmbeddingStore.java:33-34](), [langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStore.java:53](), [langchain4j-qdrant/src/main/java/dev/langchain4j/store/embedding/qdrant/QdrantEmbeddingStore.java:53](), [langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/ChromaEmbeddingStore.java:37](), [langchain4j-cassandra/src/main/java/dev/langchain4j/store/embedding/cassandra/CassandraEmbeddingStore.java:60](), [langchain4j-cassandra/src/main/java/dev/langchain4j/store/embedding/astradb/AstraDbEmbeddingStore.java:36](), [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/InfinispanEmbeddingStore.java:30](), [langchain4j-oracle/pom.xml:12-15](), [langchain4j-hibernate/pom.xml:12-14](), [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithRemovalIT.java:24-31]()

---

## Metadata Filtering and Removal

Different databases have varying levels of support for the LangChain4j `Filter` API and removal operations:

*   **Removal Operations**: Implementations typically support `remove(String id)`, `removeAll(Collection<String> ids)`, and `removeAll()` [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithRemovalIT.java:31-160]().
*   **Filtering Constraints**: In Pinecone, comparison filters (e.g., `IsGreaterThan`) only work with `Number` types [langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStore.java:148-150]().
*   **Milvus Filtering**: Metadata is mapped to JSON fields in Milvus collections, and filters are converted to boolean expressions via `MilvusMetadataFilterMapper` [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStore.java:21](), [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/Mapper.java:113-115]().
*   **Infinispan**: Uses `InfinispanMetadataFilterMapper` to translate LangChain4j filters into Infinispan-compatible queries [langchain4j-infinispan/src/main/java/dev/langchain4j/store/embedding/infinispan/InfinispanMetadataFilterMapper.java:24]().
*   **Retry Mechanism**: LangChain4j provides `RetryUtils` with exponential backoff to handle transient failures in database operations [langchain4j-core/src/main/java/dev/langchain4j/internal/RetryUtils.java:189-200]().

Sources: [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithRemovalIT.java:31-103](), [langchain4j-pinecone/src/main/java/dev/langchain4j/store/embedding/pinecone/PineconeEmbeddingStore.java:129-150](), [langchain4j-milvus/src/main/java/dev/langchain4j/store/embedding/milvus/MilvusEmbeddingStore.java:13-21](), [langchain4j-core/src/main/java/dev/langchain4j/internal/RetryUtils.java:189-200]()

---

# Page: Framework Integrations

# Framework Integrations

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



Framework integrations enable seamless use of LangChain4j within popular Java application frameworks. These integrations provide auto-configuration, dependency injection, and declarative APIs that align with each framework's conventions, eliminating boilerplate code and enabling rapid development of LLM-powered applications.

This page covers framework-specific integration modules. For core LangChain4j concepts like AI Services and tool calling, see [AI Services Framework](#2.3). For LLM provider integrations, see [LLM Provider Integrations](#4).

**Scope**: This page documents framework-specific features (auto-configuration, dependency injection, property-based configuration) for Spring Boot, Quarkus, Helidon, Micronaut, and Payara Micro. Core LangChain4j abstractions are covered in [Core Architecture](#2).

Sources: [docs/docs/intro.md:35-42](), [docs/docs/tutorials/spring-boot-integration.md:5-18]()

## Framework Integration Architecture

The following diagram illustrates how framework-specific "Starters" or "Extensions" bridge the gap between high-level application code and the underlying LangChain4j core entities.

**Bridging Natural Language to Code Entities**
```mermaid
graph TB
    subgraph "ApplicationSpace"
        USER["User Message: 'Check my booking'"]
        AIS["@AiService Interface Proxy"]
    end
    
    subgraph "FrameworkIntegrationLayer"
        SPRING["langchain4j-spring-boot-starter"]
        QUARKUS["quarkus-langchain4j"]
        PAYARA["MicroProfile Config / Jakarta EE"]
        AUTOCFG["AiService.java (Annotation Processing)"]
    end
    
    subgraph "CodeEntitySpace"
        CM["ChatModel (e.g., OpenAiChatModel)"]
        TOOL["@Tool (e.g., BookingTools.getBookingDetails)"]
        MEM["ChatMemory (e.g., MessageWindowChatMemory)"]
        RET["ContentRetriever"]
    end
    
    USER --> AIS
    AIS --> SPRING
    AIS --> QUARKUS
    AIS --> PAYARA
    
    SPRING --> AUTOCFG
    QUARKUS --> AUTOCFG
    AUTOCFG --> CM
    AUTOCFG --> TOOL
    AUTOCFG --> MEM
    AUTOCFG --> RET
    
    CM -.->|Processes| USER
    TOOL -.->|Logic| CM
```

Framework integrations sit between application code and LangChain4j core components. They provide auto-configuration classes or CDI producers that read framework-specific properties, instantiate provider implementations (like `OpenAiChatModel`), and register them as framework-managed beans. AI Services are discovered through classpath scanning and automatically wired with available components.

Sources: [docs/docs/tutorials/spring-boot-integration.md:121-125](), [docs/docs/tutorials/spring-boot-integration.md:140-148](), [docs/docs/tutorials/payara-micro-integration.md:7-10]()

## Spring Boot Integration

LangChain4j provides comprehensive Spring Boot integration, offering starters for LLM providers (e.g., OpenAI, Ollama), embedding stores, and a meta-starter for declarative AI Services with automatic component wiring. It supports both Spring Boot 3 and Spring Boot 4 via distinct artifact naming conventions [docs/docs/tutorials/spring-boot-integration.md:23-26]().

For a deep dive into configuration, bean injection patterns, and property-based setup, see the **[Spring Boot Integration](#6.1)** child page.

### Key Capabilities
- **Auto-configuration**: Automatically creates beans like `OpenAiChatModel` based on `application.properties` [docs/docs/tutorials/spring-boot-integration.md:47-57]().
- **Declarative AI Services**: Uses the `@AiService` annotation to turn interfaces into functional LLM clients managed as Spring beans [docs/docs/tutorials/spring-boot-integration.md:109-125]().
- **Automatic Tool Discovery**: Any Spring `@Component` or `@Service` with methods annotated with `@Tool` is automatically registered into the AI Service [docs/docs/tutorials/spring-boot-integration.md:149-171]().
- **Explicit Wiring**: Support for `wiringMode = EXPLICIT` when multiple models or components of the same type exist in the context [docs/docs/tutorials/spring-boot-integration.md:180-195]().

Sources: [docs/docs/tutorials/spring-boot-integration.md:12-171]()

## Other Frameworks and Extensions

Beyond Spring Boot, LangChain4j integrates with other modern Java stacks and provides extensions for specific language features or low-level customizations.

For details on these integrations, see **[Other Framework Integrations](#6.2)**.

### Quarkus and Jakarta EE
- **Quarkus**: Integration via the `quarkus-langchain4j` extension, providing CDI support, Dev Services, and optimized performance for native images [docs/docs/intro.md:66-66]().
- **Payara Micro / Jakarta EE**: Integration leveraging Jakarta EE and MicroProfile Config. Components like `OpenAiChatModel` are instantiated in JAX-RS resources using `@Inject` and `@PostConstruct` patterns [docs/docs/tutorials/payara-micro-integration.md:73-108]().
- **Helidon & Micronaut**: First-class integrations providing idiomatic configuration and dependency injection for their respective ecosystems [docs/docs/intro.md:38-40]().

### Kotlin and Observability
- **Kotlin Extensions**: Provides asynchronous non-blocking handling of chat interactions using Kotlin's coroutine capabilities and Flow adapters [docs/docs/intro.md:87-87]().
- **Observability**: Framework integrations simplify the attachment of listeners. Applications can listen for `AiServiceRegisteredEvent` in Spring to react when the framework initializes AI components [docs/docs/tutorials/spring-boot-integration.md:219-221]().

**Observability Event Flow**
```mermaid
sequenceDiagram
    participant App as "Spring/Quarkus App"
    participant AIS as "Assistant (@AiService)"
    participant L as "ChatModelListener"
    participant CM as "ChatModel (Code Entity)"

    App->>AIS: invoke chat(message)
    AIS->>L: onRequest(ChatModelRequestContext)
    AIS->>CM: chat(request)
    CM-->>AIS: ChatResponse
    AIS->>L: onResponse(ChatModelResponseContext)
    AIS-->>App: result String
```

Sources: [docs/docs/intro.md:87-87](), [docs/docs/tutorials/spring-boot-integration.md:217-221](), [docs/docs/tutorials/payara-micro-integration.md:7-10]()

## Document Processing

LangChain4j includes a modular document ingestion pipeline that can be integrated into any framework. This includes `DocumentLoader` implementations for various sources and `DocumentParser` implementations for different file formats.

For details on the ingestion pipeline, see **[Document Loaders and Parsers](#6.3)**.

### Integration Summary

| Framework / Tool | Primary Integration Module | Key Feature |
| :--- | :--- | :--- |
| **Spring Boot 3** | `langchain4j-spring-boot-starter` | Auto-configuration & `@AiService` [docs/docs/tutorials/spring-boot-integration.md:91-98]() |
| **Spring Boot 4** | `langchain4j-spring-boot4-starter` | Support for Spring Boot 4 ecosystem [docs/docs/tutorials/spring-boot-integration.md:100-107]() |
| **Quarkus** | `quarkus-langchain4j` | Native image support & CDI [docs/docs/intro.md:66-66]() |
| **Jakarta EE** | `langchain4j-core` | MicroProfile Config integration [docs/docs/tutorials/payara-micro-integration.md:7-10]() |
| **Easy RAG** | `langchain4j-easy-rag` | One-click RAG with Apache Tika [docs/docs/tutorials/rag.md:103-110]() |

For implementation details on Spring Boot, see [Spring Boot Integration](#6.1). For all other frameworks and technical customizations, see [Other Framework Integrations](#6.2). For document ingestion, see [Document Loaders and Parsers](#6.3).

---

# Page: Spring Boot Integration

# Spring Boot Integration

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
- [docs/docs/tutorials/observability.md](docs/docs/tutorials/observability.md)
- [docs/docs/tutorials/payara-micro-integration.md](docs/docs/tutorials/payara-micro-integration.md)
- [docs/docs/tutorials/rag.md](docs/docs/tutorials/rag.md)
- [docs/docs/tutorials/spring-boot-integration.md](docs/docs/tutorials/spring-boot-integration.md)
- [langchain4j-core/src/test/java/dev/langchain4j/model/embedding/mock/EmbeddingModelMock.java](langchain4j-core/src/test/java/dev/langchain4j/model/embedding/mock/EmbeddingModelMock.java)
- [langchain4j-micrometer-metrics/pom.xml](langchain4j-micrometer-metrics/pom.xml)
- [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiAttributes.java](langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiAttributes.java)
- [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiMetricName.java](langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiMetricName.java)
- [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiOperationName.java](langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiOperationName.java)
- [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiProviderName.java](langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiProviderName.java)
- [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiTokenType.java](langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiTokenType.java)
- [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java](langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListener.java)
- [langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsEmbeddingModelListener.java](langchain4j-micrometer-metrics/src/main/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsEmbeddingModelListener.java)
- [langchain4j-micrometer-metrics/src/test/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiProviderNameTest.java](langchain4j-micrometer-metrics/src/test/java/dev/langchain4j/micrometer/metrics/conventions/OTelGenAiProviderNameTest.java)
- [langchain4j-micrometer-metrics/src/test/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListenerTest.java](langchain4j-micrometer-metrics/src/test/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsChatModelListenerTest.java)
- [langchain4j-micrometer-metrics/src/test/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsEmbeddingModelListenerTest.java](langchain4j-micrometer-metrics/src/test/java/dev/langchain4j/micrometer/metrics/listeners/MicrometerMetricsEmbeddingModelListenerTest.java)

</details>



## Purpose and Scope

This document covers the Spring Boot integration layer for LangChain4j, which provides auto-configuration of LangChain4j components through Spring Boot starters and enables declarative AI Services using Spring's dependency injection framework. The integration consists of two main parts: (1) provider-specific starters that auto-configure model instances from application properties, and (2) the core `langchain4j-spring-boot-starter` that enables `@AiService` bean creation with automatic component wiring.

The integration supports both **Spring Boot 3** and **Spring Boot 4**, with distinct artifact naming conventions for each version.

Sources: [docs/docs/tutorials/spring-boot-integration.md:5-25](), [docs/docs/tutorials/spring-boot-integration.md:85-107]()

## Overview

The LangChain4j Spring Boot integration eliminates boilerplate configuration code by leveraging Spring Boot's auto-configuration mechanism. Instead of manually instantiating `ChatModel`, `EmbeddingModel`, or AI Services using builders, developers configure these components through `application.properties` or `application.yml` and autowire them as Spring beans.

The integration is built around two types of Spring Boot starters:
- **Integration starters** (e.g., `langchain4j-open-ai-spring-boot-starter`) - Auto-configure provider-specific components like chat, embedding, and image models. [docs/docs/tutorials/spring-boot-integration.md:12-25]()
- **Core starter** (`langchain4j-spring-boot-starter`) - Auto-configures the AI Services framework, RAG components, and tool execution logic. [docs/docs/tutorials/spring-boot-integration.md:83-89]()

Sources: [docs/docs/tutorials/spring-boot-integration.md:6-21](), [docs/docs/tutorials/spring-boot-integration.md:83-89]()

## Architecture

### Spring Boot Integration Layer

The following diagram illustrates the relationship between Spring Boot's dependency injection container and LangChain4j's core abstractions.

```mermaid
graph TB
    subgraph "Application_Space"
        CONTROLLER["@RestController<br/>ChatController"]
        AISERVICE_INTERFACE["@AiService<br/>Assistant interface"]
        TOOL_COMPONENT["@Component<br/>BookingTools"]
    end
    
    subgraph "Spring_Boot_Starters"
        INTEGRATION_STARTER["langchain4j-{provider}-spring-boot-starter"]
        CORE_STARTER["langchain4j-spring-boot-starter"]
    end
    
    subgraph "Auto_Configuration_Logic"
        AUTOCFG_MODEL["Auto-configured Beans:<br/>OpenAiChatModel<br/>OpenAiEmbeddingModel"]
        AUTOCFG_AISERVICE["AiServiceRegistrar<br/>(BeanDefinitionRegistrar)"]
    end
    
    subgraph "Configuration_Properties"
        PROPS["application.properties<br/>langchain4j.open-ai.chat-model.*"]
    end
    
    subgraph "LangChain4j_Core_Entities"
        CHATMODEL_INTERFACE["dev.langchain4j.model.chat.ChatModel"]
        AISERVICES_FACTORY["dev.langchain4j.service.AiServices"]
    end
    
    subgraph "Spring_Context_Beans"
        BEAN_CHATMODEL["ChatModel bean"]
        BEAN_AISERVICE["Assistant proxy bean"]
        BEAN_TOOLS["@Tool methods"]
    end
    
    PROPS --> INTEGRATION_STARTER
    INTEGRATION_STARTER --> AUTOCFG_MODEL
    AUTOCFG_MODEL --> BEAN_CHATMODEL
    BEAN_CHATMODEL --> CHATMODEL_INTERFACE
    
    AISERVICE_INTERFACE --> CORE_STARTER
    CORE_STARTER --> AUTOCFG_AISERVICE
    AUTOCFG_AISERVICE --> AISERVICES_FACTORY
    BEAN_CHATMODEL --> AUTOCFG_AISERVICE
    TOOL_COMPONENT --> BEAN_TOOLS
    BEAN_TOOLS --> AUTOCFG_AISERVICE
    AUTOCFG_AISERVICE --> BEAN_AISERVICE
    
    CONTROLLER --> BEAN_CHATMODEL
    CONTROLLER --> BEAN_AISERVICE
```

**Spring Boot Integration Architecture**

This diagram shows how Spring Boot starters transform property configuration into autowireable beans. Integration starters read properties with the `langchain4j.{provider}.{component}.*` prefix and create provider-specific implementations. The core starter scans for `@AiService` interfaces and creates proxy implementations by invoking the `AiServices` factory with all available components (Models, Tools, Memory) discovered in the Spring context.

Sources: [docs/docs/tutorials/spring-boot-integration.md:12-73](), [docs/docs/tutorials/spring-boot-integration.md:109-149]()

## Spring Boot Starters

### Dependency Naming Convention

LangChain4j uses a version-specific naming convention for its starters to support different Spring Boot major versions:

| Spring Boot Version | Starter Artifact Name Pattern |
|---------------------|-------------------------------|
| **Spring Boot 3**   | `langchain4j-{integration}-spring-boot-starter` |
| **Spring Boot 4**   | `langchain4j-{integration}-spring-boot4-starter` |

For example, to use OpenAI in a Spring Boot 3 project, you would use `langchain4j-open-ai-spring-boot-starter`. [docs/docs/tutorials/spring-boot-integration.md:23-36]()

Sources: [docs/docs/tutorials/spring-boot-integration.md:23-45]()

### Component Bean Creation

Integration starters auto-configure various model types based on properties. Common components include:
- `ChatModel`: Synchronous chat interface. [docs/docs/tutorials/spring-boot-integration.md:56-57]()
- `StreamingChatModel`: For token-by-token response delivery. [docs/docs/tutorials/spring-boot-integration.md:75-76]()
- `EmbeddingModel`: For vectorizing text. [docs/docs/tutorials/spring-boot-integration.md:16]()
- `EmbeddingStore`: For storing and searching vectors. [docs/docs/tutorials/spring-boot-integration.md:17]()
- `ImageModel`: For generating images. [docs/docs/integrations/image-models/dall-e.md:12-14]()

Sources: [docs/docs/tutorials/spring-boot-integration.md:14-18](), [docs/docs/tutorials/spring-boot-integration.md:56-80](), [docs/docs/integrations/image-models/dall-e.md:12-14]()

## Property-Based Configuration

### Configuration Property Structure

Properties follow a hierarchical structure: `langchain4j.{provider}.{model-type}.{parameter}`. [docs/docs/tutorials/spring-boot-integration.md:47-54]()

**Example for OpenAI Chat Model:**
```properties
langchain4j.open-ai.chat-model.api-key=${OPENAI_API_KEY}
langchain4j.open-ai.chat-model.model-name=gpt-4o
langchain4j.open-ai.chat-model.log-requests=true
langchain4j.open-ai.chat-model.log-responses=true
```

**Example for Ollama Chat Model:**
```properties
langchain4j.ollama.chat-model.base-url=http://localhost:11434
langchain4j.ollama.chat-model.model-name=llama3.1
```

**Example for Azure OpenAI Chat Model:**
```properties
langchain4j.azure-open-ai.chat-model.endpoint=${AZURE_OPENAI_URL}
langchain4j.azure-open-ai.chat-model.api-key=${AZURE_OPENAI_KEY}
langchain4j.azure-open-ai.chat-model.deployment-name=gpt-4o
```

**Example for OpenAI Embedding Model:**
```properties
langchain4j.open-ai.embedding-model.api-key=${OPENAI_API_KEY}
langchain4j.open-ai.embedding-model.model-name=text-embedding-3-small
```

**Example for OpenAI Image Model:**
```properties
langchain4j.open-ai.image-model.api-key=${OPENAI_API_KEY}
langchain4j.open-ai.image-model.model-name=gpt-image-1
```

Sources: [docs/docs/tutorials/spring-boot-integration.md:47-54](), [docs/docs/tutorials/spring-boot-integration.md:184-192](), [docs/docs/integrations/language-models/azure-open-ai.md:79-84](), [docs/docs/integrations/embedding-models/open-ai.md:60-63](), [docs/docs/integrations/image-models/dall-e.md:70-73]()

### Configuration Flow

```mermaid
graph LR
    subgraph "Config_Source"
        ENV["Environment Variables<br/>OPENAI_API_KEY"]
        PROPS_FILE["application.properties"]
    end
    
    subgraph "Spring_Binding"
        RESOLVER["PropertyResolver"]
        BINDER["ConfigurationPropertiesBinder"]
    end
    
    subgraph "Auto_Configuration"
        AUTOCFG["@AutoConfiguration<br/>OpenAiAutoConfiguration"]
        PROPS_CLASS["@ConfigurationProperties<br/>OpenAiChatModelProperties"]
    end
    
    subgraph "Bean_Factory"
        CONDITIONAL["@ConditionalOnProperty"]
        BEAN_METHOD["@Bean<br/>openAiChatModel()"]
    end
    
    subgraph "Resulting_Entity"
        CHATMODEL_BEAN["dev.langchain4j.model.openai.OpenAiChatModel"]
    end
    
    ENV --> RESOLVER
    PROPS_FILE --> RESOLVER
    RESOLVER --> BINDER
    BINDER --> PROPS_CLASS
    PROPS_CLASS --> AUTOCFG
    AUTOCFG --> CONDITIONAL
    CONDITIONAL --> BEAN_METHOD
    BEAN_METHOD --> CHATMODEL_BEAN
```

**Property-Based Bean Configuration Flow**

This diagram illustrates how Spring Boot binds environment variables and properties to configuration classes, which are then used by provider-specific auto-configuration classes to instantiate model beans.

Sources: [docs/docs/tutorials/spring-boot-integration.md:47-60]()

## AI Service Auto-Configuration

### Declaring AI Services with @AiService

To create an AI Service bean, annotate an interface with `@AiService`. This is conceptually similar to a standard Spring `@Service`. [docs/docs/tutorials/spring-boot-integration.md:109-119]()

```java
@AiService
interface Assistant {
    @SystemMessage("You are a polite assistant")
    String chat(String userMessage);
}
```

The `langchain4j-spring-boot-starter` scans the classpath, finds these interfaces, and registers them as beans. They can then be injected into controllers or other services using `@Autowired`. [docs/docs/tutorials/spring-boot-integration.md:121-138]()

Sources: [docs/docs/tutorials/spring-boot-integration.md:109-138]()

### Automatic Component Wiring

When an `@AiService` is registered, the framework automatically searches the Spring context for the following components to inject into the service:
- `ChatModel`
- `StreamingChatModel`
- `ChatMemory`
- `ChatMemoryProvider`
- `ContentRetriever`
- `RetrievalAugmentor`
- `ToolProvider`
- `ToolExecutionErrorHandler` and `ToolArgumentsErrorHandler`
- All methods annotated with `@Tool` found in any `@Component` or `@Service`. [docs/docs/tutorials/spring-boot-integration.md:141-151]()

Sources: [docs/docs/tutorials/spring-boot-integration.md:140-151]()

### Explicit Component Wiring

If the application context contains multiple beans of the same type (e.g., two different `ChatModel`s), you must use `wiringMode = EXPLICIT` and specify bean names. [docs/docs/tutorials/spring-boot-integration.md:173-181]()

```java
@AiService(wiringMode = EXPLICIT, chatModel = "openAiChatModel")
interface OpenAiAssistant { ... }

@AiService(wiringMode = EXPLICIT, chatModel = "ollamaChatModel")
interface OllamaAssistant { ... }
```

In explicit wiring mode, all components must be specified. [docs/docs/tutorials/spring-boot-integration.md:211-212]()

Sources: [docs/docs/tutorials/spring-boot-integration.md:180-212]()

## Listening for Registration Events

Developers can hook into the AI Service lifecycle by implementing `ApplicationListener<AiServiceRegisteredEvent>`. This event provides access to the service class and the tool specifications discovered for it. [docs/docs/tutorials/spring-boot-integration.md:217-223]()

Sources: [docs/docs/tutorials/spring-boot-integration.md:217-223]()

---

# Page: Other Framework Integrations

# Other Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/pom.xml](embedding-store-filter-parsers/langchain4j-embedding-store-filter-parser-sql/pom.xml)
- [experimental/langchain4j-experimental-sql/pom.xml](experimental/langchain4j-experimental-sql/pom.xml)
- [http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/ApacheHttpClient.java](http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/ApacheHttpClient.java)
- [http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/ApacheHttpClientBuilder.java](http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/ApacheHttpClientBuilder.java)
- [http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/ApacheHttpClientBuilderFactory.java](http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/ApacheHttpClientBuilderFactory.java)
- [http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/MultipartBodyPublisher.java](http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/MultipartBodyPublisher.java)
- [http-clients/langchain4j-http-client-apache/src/main/resources/META-INF/services/dev.langchain4j.http.client.HttpClientBuilderFactory](http-clients/langchain4j-http-client-apache/src/main/resources/META-INF/services/dev.langchain4j.http.client.HttpClientBuilderFactory)
- [http-clients/langchain4j-http-client-apache/src/test/java/dev/langchain4j/http/client/apache/ApacheHttpClientErrorBodyTest.java](http-clients/langchain4j-http-client-apache/src/test/java/dev/langchain4j/http/client/apache/ApacheHttpClientErrorBodyTest.java)
- [http-clients/langchain4j-http-client-apache/src/test/java/dev/langchain4j/http/client/apache/ApacheHttpClientIT.java](http-clients/langchain4j-http-client-apache/src/test/java/dev/langchain4j/http/client/apache/ApacheHttpClientIT.java)
- [http-clients/langchain4j-http-client-apache/src/test/java/dev/langchain4j/http/client/apache/ApacheHttpClientTimeoutIT.java](http-clients/langchain4j-http-client-apache/src/test/java/dev/langchain4j/http/client/apache/ApacheHttpClientTimeoutIT.java)
- [http-clients/langchain4j-http-client-apache/src/test/java/dev/langchain4j/http/client/apache/MultipartBodyPublisherTest.java](http-clients/langchain4j-http-client-apache/src/test/java/dev/langchain4j/http/client/apache/MultipartBodyPublisherTest.java)
- [http-clients/langchain4j-http-client-apache/src/test/java/resources/sample.wav](http-clients/langchain4j-http-client-apache/src/test/java/resources/sample.wav)
- [http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/JdkHttpClient.java](http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/JdkHttpClient.java)
- [http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/JdkHttpClientBuilder.java](http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/JdkHttpClientBuilder.java)
- [http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/JdkHttpClientBuilderFactory.java](http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/JdkHttpClientBuilderFactory.java)
- [http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/MultipartBodyPublisher.java](http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/MultipartBodyPublisher.java)
- [http-clients/langchain4j-http-client-jdk/src/main/resources/META-INF/services/dev.langchain4j.http.client.HttpClientBuilderFactory](http-clients/langchain4j-http-client-jdk/src/main/resources/META-INF/services/dev.langchain4j.http.client.HttpClientBuilderFactory)
- [http-clients/langchain4j-http-client-jdk/src/test/java/dev/langchain4j/http/client/jdk/JdkHttpClientIT.java](http-clients/langchain4j-http-client-jdk/src/test/java/dev/langchain4j/http/client/jdk/JdkHttpClientIT.java)
- [http-clients/langchain4j-http-client-jdk/src/test/java/dev/langchain4j/http/client/jdk/JdkHttpClientTimeoutIT.java](http-clients/langchain4j-http-client-jdk/src/test/java/dev/langchain4j/http/client/jdk/JdkHttpClientTimeoutIT.java)
- [http-clients/langchain4j-http-client-jdk/src/test/java/dev/langchain4j/http/client/jdk/MultipartBodyPublisherTest.java](http-clients/langchain4j-http-client-jdk/src/test/java/dev/langchain4j/http/client/jdk/MultipartBodyPublisherTest.java)
- [http-clients/langchain4j-http-client-okhttp/pom.xml](http-clients/langchain4j-http-client-okhttp/pom.xml)
- [http-clients/langchain4j-http-client-okhttp/src/main/java/dev/langchain4j/http/client/okhttp/OkHttpClient.java](http-clients/langchain4j-http-client-okhttp/src/main/java/dev/langchain4j/http/client/okhttp/OkHttpClient.java)
- [http-clients/langchain4j-http-client-okhttp/src/main/java/dev/langchain4j/http/client/okhttp/OkHttpClientBuilder.java](http-clients/langchain4j-http-client-okhttp/src/main/java/dev/langchain4j/http/client/okhttp/OkHttpClientBuilder.java)
- [http-clients/langchain4j-http-client-okhttp/src/main/java/dev/langchain4j/http/client/okhttp/OkHttpClientBuilderFactory.java](http-clients/langchain4j-http-client-okhttp/src/main/java/dev/langchain4j/http/client/okhttp/OkHttpClientBuilderFactory.java)
- [http-clients/langchain4j-http-client-okhttp/src/main/resources/META-INF/services/dev.langchain4j.http.client.HttpClientBuilderFactory](http-clients/langchain4j-http-client-okhttp/src/main/resources/META-INF/services/dev.langchain4j.http.client.HttpClientBuilderFactory)
- [http-clients/langchain4j-http-client-okhttp/src/test/java/dev/langchain4j/http/client/okhttp/OkHttpClientIT.java](http-clients/langchain4j-http-client-okhttp/src/test/java/dev/langchain4j/http/client/okhttp/OkHttpClientIT.java)
- [http-clients/langchain4j-http-client-okhttp/src/test/java/dev/langchain4j/http/client/okhttp/OkHttpClientStreamingTest.java](http-clients/langchain4j-http-client-okhttp/src/test/java/dev/langchain4j/http/client/okhttp/OkHttpClientStreamingTest.java)
- [http-clients/langchain4j-http-client-okhttp/src/test/java/dev/langchain4j/http/client/okhttp/OkHttpClientTimeoutIT.java](http-clients/langchain4j-http-client-okhttp/src/test/java/dev/langchain4j/http/client/okhttp/OkHttpClientTimeoutIT.java)
- [langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/ChromaMetadataFilterMapper.java](langchain4j-chroma/src/main/java/dev/langchain4j/store/embedding/chroma/ChromaMetadataFilterMapper.java)
- [langchain4j-chroma/src/test/java/dev/langchain4j/store/embedding/chroma/ChromaMetadataFilterMapperTest.java](langchain4j-chroma/src/test/java/dev/langchain4j/store/embedding/chroma/ChromaMetadataFilterMapperTest.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/embedding/Embedding.java](langchain4j-core/src/main/java/dev/langchain4j/data/embedding/Embedding.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/moderation/Moderation.java](langchain4j-core/src/main/java/dev/langchain4j/model/moderation/Moderation.java)
- [langchain4j-core/src/main/java/dev/langchain4j/model/moderation/package-info.java](langchain4j-core/src/main/java/dev/langchain4j/model/moderation/package-info.java)
- [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/CosineSimilarity.java](langchain4j-core/src/main/java/dev/langchain4j/store/embedding/CosineSimilarity.java)
- [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/RelevanceScore.java](langchain4j-core/src/main/java/dev/langchain4j/store/embedding/RelevanceScore.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/embedding/EmbeddingTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/embedding/EmbeddingTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/response/ChatResponseTest.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/response/ChatResponseTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/rag/query/router/DefaultQueryRouterTest.java](langchain4j-core/src/test/java/dev/langchain4j/rag/query/router/DefaultQueryRouterTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/CosineSimilarityTest.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/CosineSimilarityTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/RelevanceScoreTest.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/RelevanceScoreTest.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpClientBuilderLoader.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpClientBuilderLoader.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpHeaders.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpHeaders.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpMethod.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpMethod.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpRequest.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpRequest.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/SuccessfulHttpResponse.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/SuccessfulHttpResponse.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpRequestLogger.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpRequestLogger.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpResponseLogger.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpResponseLogger.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/LoggingHttpClient.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/LoggingHttpClient.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/DefaultServerSentEventParser.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/DefaultServerSentEventParser.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEvent.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEvent.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEventListener.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEventListener.java)
- [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEventListenerUtils.java](langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEventListenerUtils.java)
- [langchain4j-http-client/src/test/java/dev/langchain4j/http/client/HttpClientIT.java](langchain4j-http-client/src/test/java/dev/langchain4j/http/client/HttpClientIT.java)
- [langchain4j-http-client/src/test/java/dev/langchain4j/http/client/HttpClientTimeoutIT.java](langchain4j-http-client/src/test/java/dev/langchain4j/http/client/HttpClientTimeoutIT.java)
- [langchain4j-http-client/src/test/java/dev/langchain4j/http/client/HttpRequestTest.java](langchain4j-http-client/src/test/java/dev/langchain4j/http/client/HttpRequestTest.java)
- [langchain4j-http-client/src/test/java/dev/langchain4j/http/client/SuccessfulHttpResponseTest.java](langchain4j-http-client/src/test/java/dev/langchain4j/http/client/SuccessfulHttpResponseTest.java)
- [langchain4j-http-client/src/test/java/dev/langchain4j/http/client/log/HttpRequestLoggerMaskingTest.java](langchain4j-http-client/src/test/java/dev/langchain4j/http/client/log/HttpRequestLoggerMaskingTest.java)
- [langchain4j-http-client/src/test/java/dev/langchain4j/http/client/log/HttpRequestLoggerTest.java](langchain4j-http-client/src/test/java/dev/langchain4j/http/client/log/HttpRequestLoggerTest.java)
- [langchain4j-http-client/src/test/java/dev/langchain4j/http/client/sse/DefaultServerSentEventParserTest.java](langchain4j-http-client/src/test/java/dev/langchain4j/http/client/sse/DefaultServerSentEventParserTest.java)
- [langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaServerSentEventParser.java](langchain4j-ollama/src/main/java/dev/langchain4j/model/ollama/OllamaServerSentEventParser.java)
- [langchain4j-reactive-streaming/pom.xml](langchain4j-reactive-streaming/pom.xml)
- [langchain4j-reactive-streaming/src/main/java/dev/langchain4j/reactive/streaming/HttpStreamingChatPublisher.java](langchain4j-reactive-streaming/src/main/java/dev/langchain4j/reactive/streaming/HttpStreamingChatPublisher.java)
- [langchain4j/src/main/java/dev/langchain4j/classification/ClassificationResult.java](langchain4j/src/main/java/dev/langchain4j/classification/ClassificationResult.java)
- [langchain4j/src/main/java/dev/langchain4j/classification/EmbeddingModelTextClassifier.java](langchain4j/src/main/java/dev/langchain4j/classification/EmbeddingModelTextClassifier.java)
- [langchain4j/src/main/java/dev/langchain4j/classification/ScoredLabel.java](langchain4j/src/main/java/dev/langchain4j/classification/ScoredLabel.java)
- [langchain4j/src/main/java/dev/langchain4j/classification/TextClassifier.java](langchain4j/src/main/java/dev/langchain4j/classification/TextClassifier.java)
- [langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingEventPublisher.java](langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingEventPublisher.java)
- [langchain4j/src/main/java/dev/langchain4j/service/Moderate.java](langchain4j/src/main/java/dev/langchain4j/service/Moderate.java)
- [langchain4j/src/main/java/dev/langchain4j/service/ModerationException.java](langchain4j/src/main/java/dev/langchain4j/service/ModerationException.java)
- [langchain4j/src/main/java/dev/langchain4j/service/UserName.java](langchain4j/src/main/java/dev/langchain4j/service/UserName.java)
- [langchain4j/src/test/java/dev/langchain4j/classification/ClassificationResultTest.java](langchain4j/src/test/java/dev/langchain4j/classification/ClassificationResultTest.java)
- [langchain4j/src/test/java/dev/langchain4j/classification/ScoredLabelTest.java](langchain4j/src/test/java/dev/langchain4j/classification/ScoredLabelTest.java)
- [langchain4j/src/test/java/dev/langchain4j/classification/TextClassifierTest.java](langchain4j/src/test/java/dev/langchain4j/classification/TextClassifierTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesModerationTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesModerationTest.java)

</details>



## Purpose and Scope

This page documents the integration of LangChain4j with various Java frameworks and libraries beyond Spring Boot. It covers the **Quarkus** extension, **Kotlin** language support, **HTTP Client** customization (Apache, JDK, and OkHttp implementations), **Reactive Streaming**, **Web Search Engine** integrations (Tavily, Google Custom Search, SearchAPI), **Code Execution Engines**, and utilities for **Classification** and **Scoring/Reranking**.

For the Spring Boot equivalent, see [6.1](). For the underlying AI Services mechanism that these integrations build upon, see [2.3]().

---

## Quarkus Integration

[Quarkus](https://quarkus.io/) provides a specialized extension for LangChain4j, managed in the `quarkiverse/quarkus-langchain4j` repository. It automates CDI bean creation, build-time wiring, and GraalVM native image compilation.

### Key Capabilities
- **Declarative AI Services**: Uses `@RegisterAiService` to automatically generate CDI beans for interfaces.
- **Configuration**: Managed via `application.properties` using the `quarkus.langchain4j.*` prefix.
- **Native Image**: Full support for GraalVM native compilation by resolving reflection and proxying at build-time.
- **Dev UI**: Provides an interactive dashboard at `/q/dev-ui` for testing prompts and managing models.

### Logging Configuration
In Quarkus, request and response logging for models is enabled through properties:
```properties
quarkus.langchain4j.openai.chat-model.log-requests = true
quarkus.langchain4j.openai.chat-model.log-responses = true
quarkus.log.console.enable = true
```

---

## Kotlin Support

The `langchain4j-kotlin` module provides idiomatic extensions for Kotlin developers, focusing on Coroutines and reactive `Flow` adapters.

### Coroutines and Flows
LangChain4j provides adapters to convert `TokenStream` (used in streaming AI Services) into Kotlin `Flow`.
- **`TokenStreamToReplyFlowAdapter`**: Converts a streaming response into a `Flow<String>` representing the generated text.
- **`TokenStreamToStringFlowAdapter`**: Specifically handles the mapping of tokens to a string-based flow.

### Extension Functions
The module includes extension functions to simplify interactions with `TokenStream` via `TokenStreamExtensions`.

---

## HTTP Client Customization

LangChain4j abstracts the underlying HTTP transport layer, allowing users to swap implementations. Many integration modules, such as `langchain4j-ollama`, `langchain4j-chroma`, and `langchain4j-open-ai`, depend on the `langchain4j-http-client` abstraction and default to `langchain4j-http-client-jdk` at runtime.

### Core Abstractions
The `langchain4j-http-client` module defines the base interfaces for HTTP communication:
- **`HttpClient`**: The primary interface for executing `HttpRequest` [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpClient.java:10-10](). It supports both synchronous (`execute`) and asynchronous (`executeAsync`) operations [langchain4j-http-client/src/test/java/dev/langchain4j/http/client/HttpClientIT.java:76-81]().
- **`HttpRequest`**: Encapsulates method, URL, headers, and body [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpRequest.java:10-10]().
- **`SuccessfulHttpResponse`**: Represents a completed request with status code and body [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/SuccessfulHttpResponse.java:10-10]().
- **`ServerSentEventParser`**: Used for parsing Server-Sent Events (SSE) from streaming responses [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEventParser.java:10-10](). The `DefaultServerSentEventParser` [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/DefaultServerSentEventParser.java:10-10]() is the default implementation.
- **`ServerSentEventListener`**: A callback interface for handling SSE events [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEventListener.java:10-10]().

### Implementations
- **JDK HttpClient**: The default lightweight implementation, found in `langchain4j-http-client-jdk`. It leverages Java's built-in `java.net.http.HttpClient` [http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/JdkHttpClient.java:49-50](). It supports both synchronous and asynchronous execution, and streaming via `Flow.Publisher` [http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/JdkHttpClient.java:152-153]().
- **Apache HttpClient**: Provided by `langchain4j-http-client-apache`. It uses Apache's `CloseableHttpClient` for synchronous calls and `CloseableHttpAsyncClient` for asynchronous and streaming operations [http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/ApacheHttpClient.java:67-70](). It includes `MultipartBodyPublisher` for file uploads [http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/MultipartBodyPublisher.java:10-10]().
- **OkHttp**: Implemented in `langchain4j-http-client-okhttp`. It uses `okhttp3.OkHttpClient` [http-clients/langchain4j-http-client-okhttp/src/main/java/dev/langchain4j/http/client/okhttp/OkHttpClient.java:45-45](). Streaming is handled by reading the response body on an OkHttp dispatcher thread [http-clients/langchain4j-http-client-okhttp/src/main/java/dev/langchain4j/http/client/okhttp/OkHttpClient.java:117-124]().

**HTTP Client Architecture:**

```mermaid
flowchart TD
    subgraph "Model Layer"
        OAI["OpenAiChatModel"]
        OLL["OllamaChatModel"]
        VES["VespaEmbeddingStore"]
    end

    subgraph "HTTP Abstraction [langchain4j-http-client]"
        HC["HttpClient (Interface)"]
        REQ["HttpRequest"]
        RESP["SuccessfulHttpResponse"]
        SSE_PARSER["ServerSentEventParser"]
        SSE_LISTENER["ServerSentEventListener"]
    end

    subgraph "Implementations"
        APACHE["ApacheHttpClient"]
        JDK["JdkHttpClient"]
        OK["OkHttpClient"]
    end

    OAI --> HC
    OLL --> HC
    VES --> OK
    HC --> REQ
    HC --> RESP
    HC --> SSE_PARSER
    HC --> SSE_LISTENER
    APACHE --"implements"--> HC
    JDK --"implements"--> HC
    OK --"implements"--> HC
```

Sources: [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpClient.java:10-10](), [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/HttpRequest.java:10-10](), [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/SuccessfulHttpResponse.java:10-10](), [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEventParser.java:10-10](), [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/DefaultServerSentEventParser.java:10-10](), [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/sse/ServerSentEventListener.java:10-10](), [http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/JdkHttpClient.java:49-50](), [http-clients/langchain4j-http-client-jdk/src/main/java/dev/langchain4j/http/client/jdk/JdkHttpClient.java:152-153](), [http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/ApacheHttpClient.java:67-70](), [http-clients/langchain4j-http-client-apache/src/main/java/dev/langchain4j/http/client/apache/MultipartBodyPublisher.java:10-10](), [http-clients/langchain4j-http-client-okhttp/src/main/java/dev/langchain4j/http/client/okhttp/OkHttpClient.java:45-45](), [http-clients/langchain4j-http-client-okhttp/src/main/java/dev/langchain4j/http/client/okhttp/OkHttpClient.java:117-124](), [langchain4j-http-client/src/test/java/dev/langchain4j/http/client/HttpClientIT.java:76-81]()

---

## Reactive Streaming

The `langchain4j-reactive-streaming` module provides reactive adapters for streaming chat models. It leverages `Flow.Publisher` for asynchronous event delivery.

### `HttpStreamingChatPublisher`
This class acts as a bridge between `StreamingChatModel` and `Flow.Publisher<ChatModelStreamingEvent>` [langchain4j-reactive-streaming/src/main/java/dev/langchain4j/reactive/streaming/HttpStreamingChatPublisher.java:10-10](). It allows consuming streaming chat responses in a reactive manner.

### `AiServiceStreamingEventPublisher`
For AI Services, `AiServiceStreamingEventPublisher` [langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingEventPublisher.java:70-72]() provides a cold, non-blocking reactive stream of `AiServiceStreamingEvent`s. It consumes the model's reactive publisher round by round, mapping low-level `ChatModelStreamingEvent`s to high-level `AiServiceStreamingEvent`s. This publisher handles tool execution eagerly and manages output guardrails.

**Reactive Streaming Data Flow:**

```mermaid
graph TD
    A[StreamingChatModel] --> B{HttpStreamingChatPublisher};
    B --> C[Flow.Publisher<ChatModelStreamingEvent>];
    D[AI Service Method] --> E{AiServiceStreamingEventPublisher};
    E --> F[Flow.Publisher<AiServiceStreamingEvent>];
    C --> E;
```

Sources: [langchain4j-reactive-streaming/src/main/java/dev/langchain4j/reactive/streaming/HttpStreamingChatPublisher.java:10-10](), [langchain4j/src/main/java/dev/langchain4j/service/AiServiceStreamingEventPublisher.java:70-72]()

---

## Web Search Engine Integrations

LangChain4j provides a unified `WebSearchEngine` interface to allow LLMs to access real-time information.

### Supported Engines
1.  **Tavily**: An AI-optimized search engine. `TavilyWebSearchEngine` supports including raw content and generated answers. It utilizes a `TavilyClient` for API communication.
2.  **Google Custom Search**: Uses the `GoogleCustomWebSearchEngine` to query the web via a Search Engine ID.
3.  **SearchAPI**: Provides the `SearchApiWebSearchEngine`.

### Data Flow
Search results are returned as `WebSearchResults` containing a list of `WebSearchOrganicResult`.

**Search Engine Integration:**

```mermaid
flowchart LR
    subgraph "Consumer"
        WCT["WebSearchContentRetriever"]
    end

    subgraph "Search Abstraction [langchain4j-core]"
        WSE["WebSearchEngine (Interface)"]
        WSR["WebSearchResults"]
        WSOR["WebSearchOrganicResult"]
    end

    subgraph "Providers"
        TAV["TavilyWebSearchEngine"]
        SAPI["SearchApiWebSearchEngine"]
    end

    WCT -->|"calls"| WSE
    WSE --> TAV
    WSE --> SAPI
    TAV --> WSR
    SAPI --> WSR
    WSR -->|"contains"| WSOR
```

Sources: [web-search-engines/langchain4j-web-search-engine-tavily/src/test/java/dev/langchain4j/web/search/tavily/TavilyWebSearchEngineIT.java:14-97](), [web-search-engines/langchain4j-web-search-engine-searchapi/pom.xml:1-30]()

---

## Code Execution Engines

LangChain4j provides experimental modules for code execution, enabling LLMs to interact with and execute code.

### SQL Code Execution
The `langchain4j-experimental-sql` module provides tools for generating and executing SQL queries. It uses `jsqlparser` for parsing SQL statements [experimental/langchain4j-experimental-sql/pom.xml:24-27](). This allows LLMs to interact with databases by generating SQL queries, which can then be executed and the results returned to the LLM.

**SQL Code Execution Flow:**

```mermaid
graph TD
    A[LLM] --> B{Generate SQL Query};
    B --> C[SQL Query String];
    C --> D{JSQLParser};
    D --> E[Parsed SQL Statement];
    E --> F[Execute SQL on Database];
    F --> G[Query Results];
    G --> A;
```

Sources: [experimental/langchain4j-experimental-sql/pom.xml:24-27]()

---

## Classification and Scoring

LangChain4j includes specialized utilities for text classification and result reranking (scoring).

### Text Classification
- **`EmbeddingModelTextClassifier`**: This classifier uses an `EmbeddingModel` to compare the embedding of an input text with the embeddings of predefined labeled examples [langchain4j/src/main/java/dev/langchain4j/classification/EmbeddingModelTextClassifier.java:50-50](). Classification is based on similarity scores. The quality improves with more examples per label.
    - It takes a `Map<L, ? extends Collection<String>> examplesByLabel` where `L` is the label type and `Collection<String>` are example texts for that label [langchain4j/src/main/java/dev/langchain4j/classification/EmbeddingModelTextClassifier.java:63-64]().
    - It calculates mean and max similarity scores between the input text's embedding and the example embeddings for each label [langchain4j/src/main/java/dev/langchain4j/classification/EmbeddingModelTextClassifier.java:121-130]().
    - The final score is an aggregation of mean and max scores, controlled by `meanToMaxScoreRatio` [langchain4j/src/main/java/dev/langchain4j/classification/EmbeddingModelTextClassifier.java:90-92]().
- **`ClassificationResult`**: Encapsulates the resulting labels and their associated scores [langchain4j/src/main/java/dev/langchain4j/classification/ClassificationResult.java:10-10]().
- **`ScoredLabel`**: Represents a label with its calculated score [langchain4j/src/main/java/dev/langchain4j/classification/ScoredLabel.java:10-10]().

### Scoring and Reranking
The `ScoringModel` interface is used to rank documents relative to a query.
- **`CohereScoringModel`**: Integrates with Cohere's Rerank API.
- **`JinaScoringModel`**: Integrates with Jina's Reranker API.

**Text Classification and Scoring Architecture:**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        InputText["User Input Text"]
        LabeledExamples["Labeled Examples (e.g., 'positive', 'negative')"]
    end

    subgraph "Code Entity Space"
        EM["EmbeddingModel"]
        EMT["EmbeddingModelTextClassifier<L>"]
        CR["ClassificationResult<L>"]
        SL["ScoredLabel<L>"]
        SM["ScoringModel (Interface)"]
        CSM["CohereScoringModel"]
        JSM["JinaScoringModel"]
        TS["TextSegment"]
        SCR["Double (Score)"]
    end

    InputText -->|"embeds"| EM
    LabeledExamples -->|"embeds"| EM
    EM -->|"provides embeddings to"| EMT
    EMT -->|"classifies"| CR
    CR -->|"contains"| SL
    SM --"implemented by"--> CSM
    SM --"implemented by"--> JSM
    CSM --"scores"--> TS
    JSM --"scores"--> TS
    TS --"results in"--> SCR
```

Sources: [langchain4j/src/main/java/dev/langchain4j/classification/EmbeddingModelTextClassifier.java:50-50](), [langchain4j/src/main/java/dev/langchain4j/classification/EmbeddingModelTextClassifier.java:63-64](), [langchain4j/src/main/java/dev/langchain4j/classification/EmbeddingModelTextClassifier.java:121-130](), [langchain4j/src/main/java/dev/langchain4j/classification/EmbeddingModelTextClassifier.java:90-92](), [langchain4j/src/main/java/dev/langchain4j/classification/ClassificationResult.java:10-10](), [langchain4j/src/main/java/dev/langchain4j/classification/ScoredLabel.java:10-10]()

---

## Observability and Metrics

LangChain4j provides mechanisms for metrics and tracing through model listeners.

### Micrometer & Spring Observability
- **`ChatModelListener`**: Captures request/response events, token usage, and latency.
- **Integration**: Works with Micrometer to export GenAI metrics following OpenTelemetry conventions.

### Logging
Logging is often handled via provider-specific configurations and SLF4J. Modules like `langchain4j-mistral-ai` and `langchain4j-hugging-face` allow for request/response logging through their respective builders. The `HttpRequestLogger` [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpRequestLogger.java:16-16]() and `HttpResponseLogger` [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpResponseLogger.java:16-16]() classes provide utilities for logging HTTP requests and responses, including masking sensitive information in headers [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpRequestLogger.java:23-33]().

Sources: [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpRequestLogger.java:16-16](), [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpResponseLogger.java:16-16](), [langchain4j-http-client/src/main/java/dev/langchain4j/http/client/log/HttpRequestLogger.java:23-33]()

---

# Page: Document Loaders and Parsers

# Document Loaders and Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [document-loaders/langchain4j-document-loader-amazon-s3/pom.xml](document-loaders/langchain4j-document-loader-amazon-s3/pom.xml)
- [document-loaders/langchain4j-document-loader-amazon-s3/src/main/java/dev/langchain4j/data/document/loader/amazon/s3/AmazonS3DocumentLoader.java](document-loaders/langchain4j-document-loader-amazon-s3/src/main/java/dev/langchain4j/data/document/loader/amazon/s3/AmazonS3DocumentLoader.java)
- [document-loaders/langchain4j-document-loader-amazon-s3/src/test/java/dev/langchain4j/data/document/loader/amazon/s3/AmazonS3DocumentLoaderIT.java](document-loaders/langchain4j-document-loader-amazon-s3/src/test/java/dev/langchain4j/data/document/loader/amazon/s3/AmazonS3DocumentLoaderIT.java)
- [document-loaders/langchain4j-document-loader-amazon-s3/src/test/java/dev/langchain4j/data/document/loader/amazon/s3/AmazonS3DocumentLoaderTest.java](document-loaders/langchain4j-document-loader-amazon-s3/src/test/java/dev/langchain4j/data/document/loader/amazon/s3/AmazonS3DocumentLoaderTest.java)
- [document-loaders/langchain4j-document-loader-azure-storage-blob/pom.xml](document-loaders/langchain4j-document-loader-azure-storage-blob/pom.xml)
- [document-loaders/langchain4j-document-loader-azure-storage-blob/src/main/java/dev/langchain4j/data/document/loader/azure/storage/blob/AzureBlobStorageDocumentLoader.java](document-loaders/langchain4j-document-loader-azure-storage-blob/src/main/java/dev/langchain4j/data/document/loader/azure/storage/blob/AzureBlobStorageDocumentLoader.java)
- [document-loaders/langchain4j-document-loader-azure-storage-blob/src/main/java/dev/langchain4j/data/document/source/azure/storage/blob/AzureBlobStorageSource.java](document-loaders/langchain4j-document-loader-azure-storage-blob/src/main/java/dev/langchain4j/data/document/source/azure/storage/blob/AzureBlobStorageSource.java)
- [document-loaders/langchain4j-document-loader-azure-storage-blob/src/test/java/dev/langchain4j/data/document/loader/azure/storage/blob/AzureBlobStorageDocumentLoaderIT.java](document-loaders/langchain4j-document-loader-azure-storage-blob/src/test/java/dev/langchain4j/data/document/loader/azure/storage/blob/AzureBlobStorageDocumentLoaderIT.java)
- [document-loaders/langchain4j-document-loader-azure-storage-blob/src/test/java/dev/langchain4j/data/document/loader/azure/storage/blob/LocalAzureBlobStorageDocumentLoaderIT.java](document-loaders/langchain4j-document-loader-azure-storage-blob/src/test/java/dev/langchain4j/data/document/loader/azure/storage/blob/LocalAzureBlobStorageDocumentLoaderIT.java)
- [document-loaders/langchain4j-document-loader-azure-storage-blob/src/test/resources/log4j2.xml](document-loaders/langchain4j-document-loader-azure-storage-blob/src/test/resources/log4j2.xml)
- [document-loaders/langchain4j-document-loader-github/pom.xml](document-loaders/langchain4j-document-loader-github/pom.xml)
- [document-loaders/langchain4j-document-loader-github/src/main/java/dev/langchain4j/data/document/loader/github/GitHubDocumentLoader.java](document-loaders/langchain4j-document-loader-github/src/main/java/dev/langchain4j/data/document/loader/github/GitHubDocumentLoader.java)
- [document-loaders/langchain4j-document-loader-github/src/main/java/dev/langchain4j/data/document/source/github/GitHubSource.java](document-loaders/langchain4j-document-loader-github/src/main/java/dev/langchain4j/data/document/source/github/GitHubSource.java)
- [document-loaders/langchain4j-document-loader-github/src/test/java/dev/langchain4j/data/document/loader/github/GitHubDocumentLoaderIT.java](document-loaders/langchain4j-document-loader-github/src/test/java/dev/langchain4j/data/document/loader/github/GitHubDocumentLoaderIT.java)
- [document-loaders/langchain4j-document-loader-github/src/test/java/dev/langchain4j/data/document/loader/github/GitHubDocumentLoaderTest.java](document-loaders/langchain4j-document-loader-github/src/test/java/dev/langchain4j/data/document/loader/github/GitHubDocumentLoaderTest.java)
- [document-loaders/langchain4j-document-loader-github/src/test/resources/log4j2.xml](document-loaders/langchain4j-document-loader-github/src/test/resources/log4j2.xml)
- [document-loaders/langchain4j-document-loader-google-cloud-storage/src/main/java/dev/langchain4j/data/document/loader/gcs/GoogleCloudStorageDocumentLoader.java](document-loaders/langchain4j-document-loader-google-cloud-storage/src/main/java/dev/langchain4j/data/document/loader/gcs/GoogleCloudStorageDocumentLoader.java)
- [document-loaders/langchain4j-document-loader-google-cloud-storage/src/main/java/dev/langchain4j/data/document/source/gcs/GcsSource.java](document-loaders/langchain4j-document-loader-google-cloud-storage/src/main/java/dev/langchain4j/data/document/source/gcs/GcsSource.java)
- [document-loaders/langchain4j-document-loader-google-cloud-storage/src/test/java/dev/langchain4j/data/document/source/gcs/GcsSourceTest.java](document-loaders/langchain4j-document-loader-google-cloud-storage/src/test/java/dev/langchain4j/data/document/source/gcs/GcsSourceTest.java)
- [document-loaders/langchain4j-document-loader-tencent-cos/pom.xml](document-loaders/langchain4j-document-loader-tencent-cos/pom.xml)
- [document-loaders/langchain4j-document-loader-tencent-cos/src/main/java/dev/langchain4j/data/document/loader/tencent/cos/TencentCosDocumentLoader.java](document-loaders/langchain4j-document-loader-tencent-cos/src/main/java/dev/langchain4j/data/document/loader/tencent/cos/TencentCosDocumentLoader.java)
- [document-loaders/langchain4j-document-loader-tencent-cos/src/test/java/dev/langchain4j/data/document/loader/tencent/cos/TencentCosDocumentLoaderTest.java](document-loaders/langchain4j-document-loader-tencent-cos/src/test/java/dev/langchain4j/data/document/loader/tencent/cos/TencentCosDocumentLoaderTest.java)
- [document-parsers/langchain4j-document-parser-apache-pdfbox/pom.xml](document-parsers/langchain4j-document-parser-apache-pdfbox/pom.xml)
- [document-parsers/langchain4j-document-parser-apache-poi/pom.xml](document-parsers/langchain4j-document-parser-apache-poi/pom.xml)
- [langchain4j-core/src/main/java/dev/langchain4j/data/document/DocumentLoader.java](langchain4j-core/src/main/java/dev/langchain4j/data/document/DocumentLoader.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/CustomMimeTypesFileTypeDetector.java](langchain4j-core/src/main/java/dev/langchain4j/internal/CustomMimeTypesFileTypeDetector.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/document/DocumentLoaderTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/document/DocumentLoaderTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/internal/CustomMimeTypesFileTypeDetectorLocaleTest.java](langchain4j-core/src/test/java/dev/langchain4j/internal/CustomMimeTypesFileTypeDetectorLocaleTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/internal/CustomMimeTypesFileTypeDetectorTest.java](langchain4j-core/src/test/java/dev/langchain4j/internal/CustomMimeTypesFileTypeDetectorTest.java)
- [langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiContentMapperLocaleTest.java](langchain4j-google-genai/src/test/java/dev/langchain4j/model/google/genai/GoogleGenAiContentMapperLocaleTest.java)
- [langchain4j-kotlin/src/test/kotlin/dev/langchain4j/kotlin/data/document/MergeMetadataTest.kt](langchain4j-kotlin/src/test/kotlin/dev/langchain4j/kotlin/data/document/MergeMetadataTest.kt)
- [langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiChatRequestTest.java](langchain4j-open-ai/src/test/java/dev/langchain4j/model/openai/OpenAiChatRequestTest.java)
- [langchain4j-opensearch/src/main/java/dev/langchain4j/store/embedding/opensearch/OpenSearchMetadataFilterMapper.java](langchain4j-opensearch/src/main/java/dev/langchain4j/store/embedding/opensearch/OpenSearchMetadataFilterMapper.java)
- [langchain4j-opensearch/src/test/java/dev/langchain4j/store/embedding/opensearch/OpenSearchEmbeddingStoreAwsIT.java](langchain4j-opensearch/src/test/java/dev/langchain4j/store/embedding/opensearch/OpenSearchEmbeddingStoreAwsIT.java)
- [langchain4j-opensearch/src/test/java/dev/langchain4j/store/embedding/opensearch/OpenSearchEmbeddingStoreLocalIT.java](langchain4j-opensearch/src/test/java/dev/langchain4j/store/embedding/opensearch/OpenSearchEmbeddingStoreLocalIT.java)
- [langchain4j-opensearch/src/test/java/dev/langchain4j/store/embedding/opensearch/OpenSearchEmbeddingStoreRemovalIT.java](langchain4j-opensearch/src/test/java/dev/langchain4j/store/embedding/opensearch/OpenSearchEmbeddingStoreRemovalIT.java)
- [langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/PartsMapper.java](langchain4j-vertex-ai-gemini/src/main/java/dev/langchain4j/model/vertexai/gemini/PartsMapper.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/ContentsMapperTest.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/ContentsMapperTest.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/PartsMapperLocaleTest.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/PartsMapperLocaleTest.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/PartsMapperTest.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/PartsMapperTest.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/loader/ClassPathDocumentLoader.java](langchain4j/src/main/java/dev/langchain4j/data/document/loader/ClassPathDocumentLoader.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/loader/FileSystemDocumentLoader.java](langchain4j/src/main/java/dev/langchain4j/data/document/loader/FileSystemDocumentLoader.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/loader/UrlDocumentLoader.java](langchain4j/src/main/java/dev/langchain4j/data/document/loader/UrlDocumentLoader.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/parser/TextDocumentParser.java](langchain4j/src/main/java/dev/langchain4j/data/document/parser/TextDocumentParser.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/source/ClassPathSource.java](langchain4j/src/main/java/dev/langchain4j/data/document/source/ClassPathSource.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByCharacterSplitter.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByCharacterSplitter.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByLineSplitter.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByLineSplitter.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByParagraphSplitter.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByParagraphSplitter.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByRegexSplitter.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByRegexSplitter.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentBySentenceSplitter.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentBySentenceSplitter.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByWordSplitter.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByWordSplitter.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentSplitters.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentSplitters.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/HierarchicalDocumentSplitter.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/HierarchicalDocumentSplitter.java)
- [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/SegmentBuilder.java](langchain4j/src/main/java/dev/langchain4j/data/document/splitter/SegmentBuilder.java)
- [langchain4j/src/main/resources/opennlp/opennlp-en-ud-ewt-sentence-1.2-2.5.0.bin](langchain4j/src/main/resources/opennlp/opennlp-en-ud-ewt-sentence-1.2-2.5.0.bin)
- [langchain4j/src/test/externalLib/README.md](langchain4j/src/test/externalLib/README.md)
- [langchain4j/src/test/externalLib/dev/langchain4j/langchain4j-classpath-test-lib/999-SNAPSHOT/_remote.repositories](langchain4j/src/test/externalLib/dev/langchain4j/langchain4j-classpath-test-lib/999-SNAPSHOT/_remote.repositories)
- [langchain4j/src/test/java/dev/langchain4j/data/document/loader/ClassPathDocumentLoaderTest.java](langchain4j/src/test/java/dev/langchain4j/data/document/loader/ClassPathDocumentLoaderTest.java)
- [langchain4j/src/test/java/dev/langchain4j/data/document/loader/FileSystemDocumentLoaderTest.java](langchain4j/src/test/java/dev/langchain4j/data/document/loader/FileSystemDocumentLoaderTest.java)
- [langchain4j/src/test/java/dev/langchain4j/data/document/loader/UrlDocumentLoaderTest.java](langchain4j/src/test/java/dev/langchain4j/data/document/loader/UrlDocumentLoaderTest.java)
- [langchain4j/src/test/java/dev/langchain4j/data/document/parser/TextDocumentParserTest.java](langchain4j/src/test/java/dev/langchain4j/data/document/parser/TextDocumentParserTest.java)
- [langchain4j/src/test/java/dev/langchain4j/data/document/splitter/DocumentByParagraphSplitterTest.java](langchain4j/src/test/java/dev/langchain4j/data/document/splitter/DocumentByParagraphSplitterTest.java)
- [langchain4j/src/test/java/dev/langchain4j/data/document/splitter/DocumentByRegexSplitterTest.java](langchain4j/src/test/java/dev/langchain4j/data/document/splitter/DocumentByRegexSplitterTest.java)
- [langchain4j/src/test/java/dev/langchain4j/data/document/splitter/DocumentBySentenceSplitterTest.java](langchain4j/src/test/java/dev/langchain4j/data/document/splitter/DocumentBySentenceSplitterTest.java)
- [langchain4j/src/test/java/dev/langchain4j/data/document/splitter/HierarchicalDocumentSplitterTest.java](langchain4j/src/test/java/dev/langchain4j/data/document/splitter/HierarchicalDocumentSplitterTest.java)
- [langchain4j/src/test/java/dev/langchain4j/data/document/splitter/SegmentBuilderTest.java](langchain4j/src/test/java/dev/langchain4j/data/document/splitter/SegmentBuilderTest.java)
- [langchain4j/src/test/resources/banana/test-file-2.banana](langchain4j/src/test/resources/banana/test-file-2.banana)
- [langchain4j/src/test/resources/junit-platform.properties](langchain4j/src/test/resources/junit-platform.properties)

</details>



The document ingestion pipeline in LangChain4j is responsible for transforming raw data from various sources (local files, cloud storage, web pages) into a structured `Document` format that can be processed by LLMs or stored in vector databases. This pipeline typically involves three stages: loading raw bytes from a source, parsing those bytes into text, and optionally transforming or splitting the resulting document.

## Ingestion Pipeline Overview

The pipeline is centered around the `DocumentLoader` and the `DocumentParser` interface. The data flow starts with a `DocumentSource` which provides an `InputStream` of the raw content.

### Data Flow and Entity Mapping

The following diagram bridges the "Natural Language Space" of ingestion concepts to the "Code Entity Space" of specific classes and interfaces.

**Document Ingestion Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Source["Data Source (File, S3, Blob)"]
        RawContent["Raw Bytes/Stream"]
        TextContent["Structured Text"]
    end

    subgraph "Code Entity Space"
        Loader["DocumentLoader (dev.langchain4j.data.document.DocumentLoader)"]
        DocSource["DocumentSource (dev.langchain4j.data.document.DocumentSource)"]
        Parser["DocumentParser (dev.langchain4j.data.document.DocumentParser)"]
        Doc["Document (dev.langchain4j.data.document.Document)"]
    end

    Source --> DocSource
    DocSource -->|provides InputStream| Loader
    Loader -->|calls parse| Parser
    Parser -->|returns| Doc
    Doc -->|contains| TextContent
```
**Sources:** `langchain4j-core/src/main/java/dev/langchain4j/data/document/DocumentLoader.java:1-36`(), `document-loaders/langchain4j-document-loader-azure-storage-blob/src/main/java/dev/langchain4j/data/document/loader/azure/storage/blob/AzureBlobStorageDocumentLoader.java:29-37`()

---

## Document Loaders

Document loaders are responsible for fetching data from specific locations. While `DocumentLoader` is a static utility class in the core module, specialized loaders exist for various storage providers.

### Local and Classpath Loaders
- `FileSystemDocumentLoader`: Loads documents from the local file system [langchain4j/src/main/java/dev/langchain4j/data/document/loader/FileSystemDocumentLoader.java]().
- `ClassPathDocumentLoader`: Loads resources from the Java classpath [langchain4j/src/main/java/dev/langchain4j/data/document/loader/ClassPathDocumentLoader.java](). It supports loading single files via `loadDocument(String path, DocumentParser parser)` [langchain4j/src/test/java/dev/langchain4j/data/document/loader/ClassPathDocumentLoaderTest.java:62-63]() and recursive directory loading via `loadDocumentsRecursively` [langchain4j/src/test/java/dev/langchain4j/data/document/loader/ClassPathDocumentLoaderTest.java:5-5]().

### Cloud and Remote Loaders
LangChain4j provides dedicated modules for major cloud providers:

| Provider | Loader Class | Dependency Module |
| :--- | :--- | :--- |
| **Amazon S3** | `AmazonS3DocumentLoader` | `langchain4j-document-loader-amazon-s3` |
| **Azure Blob** | `AzureBlobStorageDocumentLoader` | `langchain4j-document-loader-azure-storage-blob` |
| **GitHub** | `GitHubDocumentLoader` | `langchain4j-document-loader-github` |
| **Google Cloud Storage** | `GoogleCloudStorageDocumentLoader` | `langchain4j-document-loader-google-cloud-storage` |
| **Tencent COS** | `TencentCosDocumentLoader` | `langchain4j-document-loader-tencent-cos` |

**Example: Azure Blob Storage Loading**
The `AzureBlobStorageDocumentLoader` uses a `BlobServiceClient` to access containers [document-loaders/langchain4j-document-loader-azure-storage-blob/src/main/java/dev/langchain4j/data/document/loader/azure/storage/blob/AzureBlobStorageDocumentLoader.java:24-26](). It can load a single blob using `loadDocument(String containerName, String blobName, DocumentParser parser)` [document-loaders/langchain4j-document-loader-azure-storage-blob/src/main/java/dev/langchain4j/data/document/loader/azure/storage/blob/AzureBlobStorageDocumentLoader.java:30-37]() or all blobs matching a prefix using `loadDocuments(String containerName, String prefix, DocumentParser parser)` [document-loaders/langchain4j-document-loader-azure-storage-blob/src/main/java/dev/langchain4j/data/document/loader/azure/storage/blob/AzureBlobStorageDocumentLoader.java:60-81]().

**Sources:** `document-loaders/langchain4j-document-loader-amazon-s3/pom.xml:12-13`(), `document-loaders/langchain4j-document-loader-azure-storage-blob/src/main/java/dev/langchain4j/data/document/loader/azure/storage/blob/AzureBlobStorageDocumentLoader.java:19-27`(), `document-loaders/langchain4j-document-loader-github/pom.xml:13-14`(), `document-loaders/langchain4j-document-loader-tencent-cos/pom.xml:11-12`(), `langchain4j/src/main/java/dev/langchain4j/data/document/loader/FileSystemDocumentLoader.java`(), `langchain4j/src/main/java/dev/langchain4j/data/document/loader/ClassPathDocumentLoader.java`()

---

## Document Parsers

A `DocumentParser` takes an `InputStream` from a source and produces a `Document` containing the extracted text and metadata.

### Parser Implementations
- `TextDocumentParser`: Simple parser for plain text files (UTF-8 by default) [langchain4j/src/main/java/dev/langchain4j/data/document/parser/TextDocumentParser.java]().
- **Apache PDFBox**: Specifically for PDF files, providing robust text extraction. The `langchain4j-document-parser-apache-pdfbox` module integrates `org.apache.pdfbox:pdfbox` [document-parsers/langchain4j-document-parser-apache-pdfbox/pom.xml:24-27]().
- **Apache POI**: For Microsoft Office formats like Word (`.docx`), Excel (`.xlsx`), and PowerPoint (`.pptx`). The `langchain4j-document-parser-apache-poi` module integrates `org.apache.poi:poi`, `poi-ooxml`, and `poi-scratchpad` [document-parsers/langchain4j-document-parser-apache-poi/pom.xml:38-59]().
- **Apache Tika**: A "detect-and-parse" solution that automatically identifies the file type and uses the appropriate parser.
- **Markdown/YAML**: Specialized parsers for structured text formats. The `CustomMimeTypesFileTypeDetector` [langchain4j-core/src/main/java/dev/langchain4j/internal/CustomMimeTypesFileTypeDetector.java]() provides default mappings for `md` to `text/x-markdown` and `yml`/`yaml` to `text/yaml` [langchain4j-core/src/main/java/dev/langchain4j/internal/CustomMimeTypesFileTypeDetector.java:43-58]().
- **Docling**: Integration for advanced document layout analysis.

**Sources:** `document-parsers/langchain4j-document-parser-apache-pdfbox/pom.xml:24-27`(), `document-parsers/langchain4j-document-parser-apache-poi/pom.xml:38-59`(), `langchain4j-core/src/main/java/dev/langchain4j/internal/CustomMimeTypesFileTypeDetector.java:43-58`(), `langchain4j/src/main/java/dev/langchain4j/data/document/parser/TextDocumentParser.java`()

---

## Document Transformers and Splitters

Once a document is loaded and parsed, it often needs to be cleaned or broken down into smaller pieces (chunks) before being sent to an embedding model.

### Transformers
- `JsoupDocumentTransformer`: Uses the Jsoup library to extract specific HTML elements or remove CSS/scripts from web-crawled documents.

### Splitters
Document splitters (implementations of `DocumentSplitter`) divide a large `Document` into multiple `TextSegment` objects. This is critical for RAG (Retrieval Augmented Generation) to ensure segments fit within LLM context windows. The `HierarchicalDocumentSplitter` [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/HierarchicalDocumentSplitter.java]() serves as a base class for splitters that can sub-split segments if they are too long.

Common strategies include:
- `DocumentBySentenceSplitter`: Splits documents into segments based on sentences [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentBySentenceSplitter.java]().
- `DocumentByParagraphSplitter`: Splits documents into segments based on paragraphs [langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByParagraphSplitter.java]().
- **Recursive Character Splitting**: Achieved by combining hierarchical splitters, for example, splitting by paragraphs, then by sentences if paragraphs are too long.
- **Regex Splitting**: Splits based on custom delimiters.

**Ingestion Pipeline Sequence**
```mermaid
sequenceDiagram
    participant App as Application
    participant Loader as FileSystemDocumentLoader
    participant Parser as ApachePdfBoxDocumentParser
    participant Splitter as DocumentSplitters
    participant Store as EmbeddingStoreIngestor

    App->>Loader: loadDocument(path, Parser)
    Loader->>Parser: parse(inputStream)
    Parser-->>Loader: Document
    Loader-->>App: Document
    App->>Splitter: recursive(chunkSize, overlap)
    Splitter-->>App: List<TextSegment>
    App->>Store: ingest(segments)
```
**Sources:** `langchain4j-core/src/main/java/dev/langchain4j/data/document/DocumentLoader.java:36-36`(), `document-loaders/langchain4j-document-loader-azure-storage-blob/src/test/java/dev/langchain4j/data/document/loader/azure/storage/blob/LocalAzureBlobStorageDocumentLoaderIT.java:68-76`(), `langchain4j/src/main/java/dev/langchain4j/data/document/splitter/HierarchicalDocumentSplitter.java`(), `langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentBySentenceSplitter.java`(), `langchain4j/src/main/java/dev/langchain4j/data/document/splitter/DocumentByParagraphSplitter.java`()

---

## Integration Details

### Azure Storage Integration
The `AzureBlobStorageDocumentLoader` wraps the `AzureBlobStorageSource`. It extracts metadata from `BlobProperties`, including the account name and container name, which are automatically added to the `Document` metadata [document-loaders/langchain4j-document-loader-azure-storage-blob/src/main/java/dev/langchain4j/data/document/loader/azure/storage/blob/AzureBlobStorageDocumentLoader.java:30-36]().

### GitHub Integration
The `GitHubDocumentLoader` uses the `org.kohsuke:github-api` library to traverse repositories and fetch file contents as documents [document-loaders/langchain4j-document-loader-github/pom.xml:29-32](). It can load a single file, all files from a repository, or all files from a specific path within a repository [document-loaders/langchain4j-document-loader-github/src/main/java/dev/langchain4j/data/document/loader/github/GitHubDocumentLoader.java:30-100]().

**Sources:** `document-loaders/langchain4j-document-loader-azure-storage-blob/src/main/java/dev/langchain4j/data/document/source/azure/storage/blob/AzureBlobStorageSource.java:1-20`(), `document-loaders/langchain4j-document-loader-github/src/main/java/dev/langchain4j/data/document/loader/github/GitHubDocumentLoader.java:1-20`(), `document-loaders/langchain4j-document-loader-github/pom.xml:29-32`()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/docs-update-chatbot.yaml](.github/workflows/docs-update-chatbot.yaml)
- [.github/workflows/docs-update-version.yaml](.github/workflows/docs-update-version.yaml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/langchain4j-github-bot-lint.yml](.github/workflows/langchain4j-github-bot-lint.yml)
- [.github/workflows/main.yaml](.github/workflows/main.yaml)
- [.github/workflows/nightly_jdk17.yaml](.github/workflows/nightly_jdk17.yaml)
- [.github/workflows/nightly_jdk21.yaml](.github/workflows/nightly_jdk21.yaml)
- [.github/workflows/nightly_jdk25.yaml](.github/workflows/nightly_jdk25.yaml)
- [.github/workflows/nightly_oracle.yaml](.github/workflows/nightly_oracle.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/snapshot_release.yaml](.github/workflows/snapshot_release.yaml)
- [.github/workflows/split-package-detection.yaml](.github/workflows/split-package-detection.yaml)
- [.github/workflows/update-versions-next-dev-iteration.yaml](.github/workflows/update-versions-next-dev-iteration.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This section provides guidance for developers who want to contribute to the LangChain4j project. It covers the development infrastructure, build system, testing practices, CI/CD workflows, and code quality standards that contributors should understand. LangChain4j follows strict guidelines to maintain Java 17 compatibility, minimize dependencies, and ensure high test coverage for all integrations.

For detailed information about specific topics:
- Building the project locally and running tests: see [Building and Testing](#7.1)
- Understanding the CI/CD workflows and release process: see [CI/CD and Release Process](#7.2)
- Documentation structure and contributing to docs: see [Documentation System](#7.3)
- Code formatting and quality tools: see [Code Quality and Standards](#7.4)

**Sources:** [CONTRIBUTING.md:1-18]()

## Contribution Workflow

The project requires contributors to follow specific standards to maintain the quality and stability of the framework.

### Contribution Guidelines
*   **Java Version**: Keep the code compatible with **Java 17** [CONTRIBUTING.md:8-8]().
*   **Dependencies**: Avoid adding new dependencies. Use the `langchain4j-http-client` and Jackson for new integrations if no official SDK is available [CONTRIBUTING.md:9-10]().
*   **Backward Compatibility**: Avoid making breaking changes. Mark old entities as `@Deprecated` and ensure they remain functional [CONTRIBUTING.md:14-14]().
*   **Testing**: Unit and/or integration tests are mandatory for every change [CONTRIBUTING.md:11-11](). Tests should cover both positive and negative scenarios [CONTRIBUTING.md:12-12]().
*   **PR Status**: Open Pull Requests as "Ready for Review" rather than "Draft" [CONTRIBUTING.md:26-26]().

### New Integrations
New model or embedding store integrations should generally be submitted to the [langchain4j-community](https://github.com/langchain4j/langchain4j-community) repository first [CONTRIBUTING.md:5-5](), [CONTRIBUTING.md:41-41](), [CONTRIBUTING.md:54-54]().

**Sources:** [CONTRIBUTING.md:1-65]()

## Project Structure for Contributors

### Module Organization

```mermaid
graph TB
    subgraph "Root Level"
        AGG["langchain4j aggregator<br/>(pom.xml)"]
    end
    
    subgraph "Core Infrastructure"
        PARENT["langchain4j-parent<br/>Build configuration"]
        BOM["langchain4j-bom<br/>Version management"]
        CORE["langchain4j-core<br/>Core abstractions"]
        IMPL["langchain4j<br/>Implementations"]
    end
    
    subgraph "Integration Modules"
        PROVIDERS["Model Providers<br/>(openai, anthropic, gemini, etc)"]
        STORES["Vector Stores<br/>(pinecone, pgvector, etc)"]
        MCP["langchain4j-mcp<br/>Model Context Protocol"]
        EMB["embeddings<br/>In-process embedding models"]
    end
    
    subgraph "Internal & Tooling"
        IT["integration-tests<br/>Cross-module testing"]
        DOC_BOT["internal/langchain4j-docu-chatbot-updater<br/>Docs automation"]
    end
    
    AGG --> PARENT
    AGG --> BOM
    AGG --> CORE
    AGG --> IMPL
    AGG --> PROVIDERS
    AGG --> STORES
    AGG --> MCP
    AGG --> EMB
    AGG --> IT
    AGG --> DOC_BOT
```

**Sources:** [CONTRIBUTING.md:42-59](), [.github/workflows/release.yaml:106-151]()

### Bridging Concepts to Code

The following diagram maps high-level contribution requirements and CI/CD triggers to the specific code entities and files that govern them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        PR["Pull Request"]
        NIGHTLY["Nightly Builds"]
        FORMAT["Code Formatting"]
        VERSION["Version Updates"]
    end

    subgraph "Code Entity Space"
        MAIN_CI[".github/workflows/main.yaml"]
        NIGHTLY_21[".github/workflows/nightly_jdk21.yaml"]
        SPOTLESS["mvn spotless:apply"]
        VERSION_WF[".github/workflows/update-versions-next-dev-iteration.yaml"]
        POM_PROP["langchain4j.stable.version"]
    end

    PR --> MAIN_CI
    NIGHTLY --> NIGHTLY_21
    FORMAT --> SPOTLESS
    VERSION --> VERSION_WF
    VERSION_WF --> POM_PROP
```

**Sources:** [.github/workflows/main.yaml:16-28](), [.github/workflows/nightly_jdk21.yaml:1-5](), [CONTRIBUTING.md:30-30](), [.github/workflows/update-versions-next-dev-iteration.yaml:51-52]()

## Testing Infrastructure Overview

Integration tests are the backbone of LangChain4j's reliability. New integrations must extend standard test suites to ensure consistency across providers.

### Standard Test Suites
| Integration Type | Base Test Class | Purpose |
| :--- | :--- | :--- |
| **Chat Models** | `AbstractChatModelIT` | Verifies basic chat completion [CONTRIBUTING.md:43-43]() |
| **Streaming** | `AbstractStreamingChatModelIT` | Verifies token-by-token delivery [CONTRIBUTING.md:43-43]() |
| **Embedding Models**| `AbstractEmbeddingModelIT` | Verifies embedding requests and listeners [CONTRIBUTING.md:44-44]() |
| **Tools** | `AbstractAiServiceWithToolsIT` | Verifies function calling loops [CONTRIBUTING.md:45-45]() |
| **JSON Schema** | `AbstractAiServiceWithJsonSchemaIT` | Verifies structured output [CONTRIBUTING.md:46-46]() |
| **Vector Stores** | `EmbeddingStoreIT` | Verifies basic CRUD and search [CONTRIBUTING.md:56-56]() |
| **Metadata Filter** | `EmbeddingStoreWithFilteringIT` | Verifies metadata filtering logic [CONTRIBUTING.md:56-56]() |
| **Store Removal** | `EmbeddingStoreWithRemovalIT` | Verifies deletion operations [CONTRIBUTING.md:57-57]() |

### Integration Testing with Secrets
Integration tests (`IT.java`) often require API keys. The CI pipeline defines these for major providers, including `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, and `GOOGLE_AI_GEMINI_API_KEY` [.github/workflows/nightly_jdk21.yaml:118-156](). Some tests use `EnabledIfEnvironmentVariable` to check for these tokens [CONTRIBUTING.md:13-13]().

**Sources:** [CONTRIBUTING.md:13-13](), [CONTRIBUTING.md:43-57](), [.github/workflows/nightly_jdk21.yaml:118-156]()

## Release and Documentation Process

### Release Workflow
The release process is managed via GitHub Actions and coordinates:
1.  **Versioning**: Managing `langchain4j.stable.version` and `langchain4j.beta.version` properties [.github/workflows/release.yaml:97-119]().
2.  **Phased Deployment**: Releasing core/parent, then in-process embeddings, then remaining modules [.github/workflows/release.yaml:121-162]().
3.  **Synchronization**: Triggering downstream releases and version updates in `langchain4j-spring` [.github/workflows/snapshot_release.yaml:62-68](), [.github/workflows/update-versions-next-dev-iteration.yaml:97-104]().

### Documentation System
Documentation is built with Docusaurus and hosted at `docs/docs`.
- **Build and Deploy**: Managed by `docs.yaml`, which also generates Javadoc [.github/workflows/docs.yaml:1-37]().
- **Version Automation**: The `docs-update-version.yaml` workflow automates version replacement across the documentation site [.github/workflows/docs-update-version.yaml:42-53]().

**Sources:** [CONTRIBUTING.md:28-29](), [.github/workflows/release.yaml:1-162](), [.github/workflows/docs.yaml:1-57](), [.github/workflows/docs-update-version.yaml:32-58]()

## Code Quality Standards

Contributors must run quality checks locally before submitting:
*   **Spotless**: Use `mvn spotless:check` and `mvn spotless:apply` for formatting [CONTRIBUTING.md:30-30]().
*   **Dependency Analysis**: Use `mvn dependency:analyze` to identify unnecessary dependencies [CONTRIBUTING.md:10-10]().
*   **Split Package Detection**: JPMS compatibility is verified by checking for split packages across modules [.github/workflows/split-package-detection.yaml:1-35]().

---

For detailed information on specific development topics, refer to the sub-pages:
- [Building and Testing](#7.1)
- [CI/CD and Release Process](#7.2)
- [Documentation System](#7.3)
- [Code Quality and Standards](#7.4)

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/langchain4j-internal-test-retry/pom.xml](internal/langchain4j-internal-test-retry/pom.xml)
- [internal/langchain4j-internal-test-retry/src/main/java/dev/langchain4j/test/retry/GlobalTestRetryExtension.java](internal/langchain4j-internal-test-retry/src/main/java/dev/langchain4j/test/retry/GlobalTestRetryExtension.java)
- [internal/langchain4j-internal-test-retry/src/main/resources/META-INF/services/org.junit.jupiter.api.extension.Extension](internal/langchain4j-internal-test-retry/src/main/resources/META-INF/services/org.junit.jupiter.api.extension.Extension)
- [internal/langchain4j-internal-test-retry/src/test/java/dev/langchain4j/test/retry/AbstractRetryTestBase.java](internal/langchain4j-internal-test-retry/src/test/java/dev/langchain4j/test/retry/AbstractRetryTestBase.java)
- [internal/langchain4j-internal-test-retry/src/test/java/dev/langchain4j/test/retry/GlobalTestRetryExtensionTest.java](internal/langchain4j-internal-test-retry/src/test/java/dev/langchain4j/test/retry/GlobalTestRetryExtensionTest.java)
- [langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/common/AzureOpenAiAiServiceWithToolsIT.java](langchain4j-azure-open-ai/src/test/java/dev/langchain4j/model/azure/common/AzureOpenAiAiServiceWithToolsIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/TestedModels.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/TestedModels.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockAiServiceWithToolsIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockAiServiceWithToolsIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockAiServicesIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockAiServicesIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockChatModelNovaWithVisionIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockChatModelNovaWithVisionIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockChatModelWithVisionIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockChatModelWithVisionIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockChatModelWithoutVisionIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockChatModelWithoutVisionIT.java)
- [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockStreamingChatModelIT.java](langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockStreamingChatModelIT.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/TestStreamingChatResponseHandler.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/TestStreamingChatResponseHandler.java)
- [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java](langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiChatModelThinkingIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiImageModelIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiImageModelIT.java)
- [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java](langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java)
- [langchain4j-jlama/src/test/java/dev/langchain4j/model/jlama/JlamaAiServiceWithToolsIT.java](langchain4j-jlama/src/test/java/dev/langchain4j/model/jlama/JlamaAiServiceWithToolsIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiFimModelIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiFimModelIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiStreamingFimModelIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/MistralAiStreamingFimModelIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiAiServiceIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiAiServiceIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiAiServiceWithJsonSchemaIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiAiServiceWithJsonSchemaIT.java)
- [langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiAiServiceWithToolsIT.java](langchain4j-mistral-ai/src/test/java/dev/langchain4j/model/mistralai/common/MistralAiAiServiceWithToolsIT.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/common/AbstractOllamaToolsLanguageModelInfrastructure.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/common/AbstractOllamaToolsLanguageModelInfrastructure.java)
- [langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/common/OllamaAiServiceWithToolsIT.java](langchain4j-ollama/src/test/java/dev/langchain4j/model/ollama/common/OllamaAiServiceWithToolsIT.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModelIT.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModelIT.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiStreamingChatModelIT.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiStreamingChatModelIT.java)
- [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/common/VertexAiGeminiStreamingChatModelIT.java](langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/common/VertexAiGeminiStreamingChatModelIT.java)
- [langchain4j-vertex-ai-gemini/src/test/resources/fingers.mp4](langchain4j-vertex-ai-gemini/src/test/resources/fingers.mp4)
- [langchain4j/src/test/java/dev/langchain4j/service/common/AbstractAiServiceWithToolsIT.java](langchain4j/src/test/java/dev/langchain4j/service/common/AbstractAiServiceWithToolsIT.java)
- [web-search-engines/langchain4j-web-search-engine-tavily/src/test/java/dev/langchain4j/web/search/tavily/TavilyWebSearchEngineIT.java](web-search-engines/langchain4j-web-search-engine-tavily/src/test/java/dev/langchain4j/web/search/tavily/TavilyWebSearchEngineIT.java)

</details>



This page explains how to build the LangChain4j project from source, run tests, and understand the testing infrastructure. It covers Maven configuration, unit and integration testing, code coverage requirements, and Kotlin compilation.

For information about the CI/CD pipeline and release process, see [CI/CD and Release Process](). For code quality standards and tooling, see [Code Quality and Standards]().

---

## Maven Project Structure

LangChain4j uses a multi-module Maven build with three key coordinating POMs:

- **langchain4j-aggregator**: Root aggregator that builds all modules, including core, integrations, and internal test utilities [pom.xml:6-9]().
- **langchain4j-parent**: Parent POM that defines dependency versions (e.g., Jackson, JUnit, Testcontainers), plugin configuration, and global build settings [langchain4j-parent/pom.xml:6-10]().
- **langchain4j-bom**: Bill of Materials for version management, ensuring compatible versions across the ecosystem [langchain4j-bom/pom.xml:12-17]().

The project maintains two version tracks:
- **Stable versions**: For core modules like `langchain4j-core` and `langchain4j` [langchain4j-bom/pom.xml:20]().
- **Beta versions**: For experimental modules and many provider integrations, such as `langchain4j-internal-test-retry` [langchain4j-bom/pom.xml:21]().

### Project Dependency Flow

```mermaid
graph TB
    subgraph "Build Configuration"
        AGG["langchain4j-aggregator (pom.xml)"]
        PARENT["langchain4j-parent"]
        BOM["langchain4j-bom"]
    end
    
    subgraph "Core Modules (Stable)"
        CORE["langchain4j-core"]
        MAIN["langchain4j"]
    end
    
    subgraph "Integration Modules (Beta)"
        OPENAI["langchain4j-open-ai"]
        ANTHROPIC["langchain4j-anthropic"]
        PGVECTOR["langchain4j-pgvector"]
    end
    
    subgraph "Internal Utilities"
        RETRY_UTIL["langchain4j-internal-test-retry"]
    end
    
    AGG -->|manages| CORE
    AGG -->|manages| MAIN
    AGG -->|manages| OPENAI
    AGG -->|manages| PGVECTOR
    
    RETRY_UTIL -.->|internal tool| CORE
    PGVECTOR -->|depends on| CORE
    MAIN -->|depends on| CORE
```

**Sources**: [pom.xml:1-148](), [langchain4j-parent/pom.xml:1-75](), [langchain4j-bom/pom.xml:1-22](), [langchain4j-pgvector/pom.xml:24-28]()

---

## Building the Project

### Basic Build Commands

Build the entire project:
```bash
mvn clean install
```

Build without running tests:
```bash
mvn clean install -DskipTests
```

### Contribution Workflow
Before committing, contributors are expected to run:
- `mvn clean test` to run all unit tests [CONTRIBUTING.md:13]().
- `mvn spotless:check` and `mvn spotless:apply` for formatting [CONTRIBUTING.md:30]().
- `mvn dependency:analyze` to identify unnecessary dependencies [CONTRIBUTING.md:10]().

**Sources**: [CONTRIBUTING.md:1-65]()

---

## Testing Framework

### Unit Tests (Surefire)
Unit tests use the **Maven Surefire Plugin** and follow standard JUnit Jupiter conventions. The project targets Java 17 compatibility [langchain4j-parent/pom.xml:39]().

### Integration Tests (Failsafe)
Integration tests typically test against external services or databases using **Testcontainers**. For example, the PGVector integration uses `org.testcontainers:postgresql` [langchain4j-pgvector/pom.xml:77-80](), and Weaviate uses `org.testcontainers:weaviate` [langchain4j-weaviate/pom.xml:53-56]().

### Common Integration Test Base Classes
To ensure consistency across integrations, the framework mandates extending base IT classes:
- **Chat Models**: `AbstractChatModelIT`, `AbstractStreamingChatModelIT`, and the comprehensive `AbstractBaseChatModelIT` which ensures implementations are interchangeable [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java:67-68]().
- **AI Services**: `AbstractAiServiceWithToolsIT`, `AbstractAiServiceWithJsonSchemaIT` [CONTRIBUTING.md:45-46]().
- **Embedding Stores**: `EmbeddingStoreIT` (or `EmbeddingStoreWithFilteringIT`) and `EmbeddingStoreWithRemovalIT` [CONTRIBUTING.md:56-57]().

### Environment Configuration
Many integration tests require API tokens or service endpoints. These are gated by `@EnabledIfEnvironmentVariable` annotations [CONTRIBUTING.md:13](). For example, `VertexAiGeminiChatModelIT` and `VertexAiGeminiStreamingChatModelIT` are enabled only if `GCP_PROJECT_ID` is set [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModelIT.java:40](), [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiStreamingChatModelIT.java:43](). Similarly, Bedrock integration tests require `AWS_SECRET_ACCESS_KEY` [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockChatModelWithoutVisionIT.java:20]().

### Flaky Test Handling
The `GlobalTestRetryExtension` (in `langchain4j-internal-test-retry`) provides a mechanism to retry failed tests.
- **Activation**: It is registered via Java SPI in `META-INF/services/org.junit.jupiter.api.extension.Extension` [internal/langchain4j-internal-test-retry/src/main/resources/META-INF/services/org.junit.jupiter.api.extension.Extension:1]().
- **Implementation**: It intercepts test execution and can be configured via environment variables to retry flaky tests [internal/langchain4j-internal-test-retry/src/main/java/dev/langchain4j/test/retry/GlobalTestRetryExtension.java:23-24](). The `langchain4j-internal-test-retry` module's `pom.xml` explicitly enables this extension for its own tests via Surefire plugin configuration [internal/langchain4j-internal-test-retry/pom.xml:67-70]().

**Sources**: [CONTRIBUTING.md:43-57](), [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java:1-67](), [internal/langchain4j-internal-test-retry/src/main/java/dev/langchain4j/test/retry/GlobalTestRetryExtension.java:1-30](), [langchain4j-pgvector/pom.xml:77-80](), [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiChatModelIT.java:40](), [langchain4j-vertex-ai-gemini/src/test/java/dev/langchain4j/model/vertexai/gemini/VertexAiGeminiStreamingChatModelIT.java:43](), [langchain4j-bedrock/src/test/java/dev/langchain4j/model/bedrock/common/BedrockChatModelWithoutVisionIT.java:20](), [internal/langchain4j-internal-test-retry/pom.xml:67-70]()

---

## Build System Features

### JaCoCo Coverage
The project uses `jacoco-maven-plugin` to enforce code coverage. In `langchain4j-core`, specific packages like `dev.langchain4j.internal` or `dev.langchain4j.exception` are excluded from coverage rules to focus on core logic [langchain4j-core/pom.xml:138-159]().

### Kotlin Compilation
Kotlin is supported across the project with specific configurations:
- **Target**: JVM 17 [langchain4j-parent/pom.xml:42]().
- **Linting**: Handled by `detekt-maven-plugin` [langchain4j-core/pom.xml:126-136]().
- **Style**: Official Kotlin code style [langchain4j-parent/pom.xml:41]().

### Special Module Structures
- **integration-tests**: A dedicated module for complex scenarios like guardrails and class loading [pom.xml:143]().
- **langchain4j-test**: A shared test utility module. To avoid circular dependencies, `langchain4j-core` adds the source of `langchain4j-test` to its test-source path during the `generate-test-sources` phase [langchain4j-core/pom.xml:88-109]().

---

## Code Entity Mapping

The following diagrams bridge natural language testing concepts to specific code entities within the LangChain4j repository.

### Test Infrastructure Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        FLAKY["Flaky Test Handling"]
        BASE_CONTRACTS["Provider Interface Contracts"]
        CONTAINER_TESTS["Database/Store Testing"]
        THINKING_TESTS["Model Thinking/Internal Monologue"]
        STREAMING_TESTS["Streaming Response Handling"]
    end

    subgraph "Code Entity Space"
        RETRY["GlobalTestRetryExtension (internal/langchain4j-internal-test-retry)"]
        BASE_IT["AbstractBaseChatModelIT (langchain4j-core)"]
        EMBED_IT["EmbeddingStoreIT (langchain4j-core)"]
        TC["Testcontainers (e.g., org.testcontainers:postgresql)"]
        GEMINI_THINKING_IT["GoogleAiGeminiStreamingChatModelThinkingIT (langchain4j-google-ai-gemini)"]
        STREAMING_HANDLER["TestStreamingChatResponseHandler (langchain4j-core)"]
    end

    FLAKY --- RETRY
    BASE_CONTRACTS --- BASE_IT
    CONTAINER_TESTS --- EMBED_IT
    CONTAINER_TESTS --- TC
    THINKING_TESTS --- GEMINI_THINKING_IT
    STREAMING_TESTS --- STREAMING_HANDLER
```
The `AbstractBaseChatModelIT` [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java:73]() defines common tests for `ChatModel` and `StreamingChatModel` implementations, ensuring interchangeability. For example, it includes tests for respecting user messages [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java:157-165]() and tool specifications [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java:89-92]().

`TestStreamingChatResponseHandler` [langchain4j-core/src/test/java/dev/langchain4j/model/chat/TestStreamingChatResponseHandler.java:20]() is a utility class used in streaming model tests to capture and verify partial and complete responses, including thinking content [langchain4j-core/src/test/java/dev/langchain4j/model/chat/TestStreamingChatResponseHandler.java:37-44]().

### Integration Test Workflow
```mermaid
graph LR
    subgraph "Natural Language Space"
        ENV_SETUP["Environment Configuration"]
        EXECUTION["Test Execution"]
        CLEANUP["Post-Test Cleanup"]
        TOOL_CALL_VERIFICATION["Tool Call Verification"]
        THINKING_VERIFICATION["Thinking Content Verification"]
    end

    subgraph "Code Entity Space"
        GATED["@EnabledIfEnvironmentVariable"]
        FAILSAFE["maven-failsafe-plugin"]
        REMOVAL_IT["EmbeddingStoreWithRemovalIT"]
        JACOCO["jacoco-maven-plugin"]
        MOCKITO_VERIFY["Mockito.verify()"]
        SPYING_HTTP_CLIENT["SpyingHttpClient"]
    end

    ENV_SETUP --- GATED
    EXECUTION --- FAILSAFE
    EXECUTION --- JACOCO
    CLEANUP --- REMOVAL_IT
    TOOL_CALL_VERIFICATION --- MOCKITO_VERIFY
    THINKING_VERIFICATION --- SPYING_HTTP_CLIENT
```
The `SpyingHttpClient` [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java:55]() is used in tests like `GoogleAiGeminiStreamingChatModelThinkingIT` to inspect the actual HTTP requests sent to the model, verifying if thinking content is included or excluded based on configuration [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java:107-114]().

**Sources**: [langchain4j-parent/pom.xml:71](), [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java:67](), [internal/langchain4j-internal-test-retry/src/main/java/dev/langchain4j/test/retry/GlobalTestRetryExtension.java:23](), [CONTRIBUTING.md:13-57](), [langchain4j-core/pom.xml:138-146](), [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java:73](), [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java:157-165](), [langchain4j-core/src/test/java/dev/langchain4j/model/chat/common/AbstractBaseChatModelIT.java:89-92](), [langchain4j-core/src/test/java/dev/langchain4j/model/chat/TestStreamingChatResponseHandler.java:20](), [langchain4j-core/src/test/java/dev/langchain4j/model/chat/TestStreamingChatResponseHandler.java:37-44](), [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java:55](), [langchain4j-google-ai-gemini/src/test/java/dev/langchain4j/model/googleai/GoogleAiGeminiStreamingChatModelThinkingIT.java:107-114]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs-update-chatbot.yaml](.github/workflows/docs-update-chatbot.yaml)
- [.github/workflows/docs-update-version.yaml](.github/workflows/docs-update-version.yaml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/langchain4j-github-bot-lint.yml](.github/workflows/langchain4j-github-bot-lint.yml)
- [.github/workflows/main.yaml](.github/workflows/main.yaml)
- [.github/workflows/nightly_jdk17.yaml](.github/workflows/nightly_jdk17.yaml)
- [.github/workflows/nightly_jdk21.yaml](.github/workflows/nightly_jdk21.yaml)
- [.github/workflows/nightly_jdk25.yaml](.github/workflows/nightly_jdk25.yaml)
- [.github/workflows/nightly_oracle.yaml](.github/workflows/nightly_oracle.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/snapshot_release.yaml](.github/workflows/snapshot_release.yaml)
- [.github/workflows/split-package-detection.yaml](.github/workflows/split-package-detection.yaml)
- [.github/workflows/update-versions-next-dev-iteration.yaml](.github/workflows/update-versions-next-dev-iteration.yaml)
- [code-execution-engines/langchain4j-code-execution-engine-graalvm-polyglot/pom.xml](code-execution-engines/langchain4j-code-execution-engine-graalvm-polyglot/pom.xml)
- [langchain4j-azure-open-ai/pom.xml](langchain4j-azure-open-ai/pom.xml)
- [langchain4j-bedrock/pom.xml](langchain4j-bedrock/pom.xml)
- [langchain4j-bom/pom.xml](langchain4j-bom/pom.xml)
- [langchain4j-cassandra/pom.xml](langchain4j-cassandra/pom.xml)
- [langchain4j-core/pom.xml](langchain4j-core/pom.xml)
- [langchain4j-elasticsearch/pom.xml](langchain4j-elasticsearch/pom.xml)
- [langchain4j-infinispan/pom.xml](langchain4j-infinispan/pom.xml)
- [langchain4j-local-ai/pom.xml](langchain4j-local-ai/pom.xml)
- [langchain4j-milvus/pom.xml](langchain4j-milvus/pom.xml)
- [langchain4j-mongodb-atlas/pom.xml](langchain4j-mongodb-atlas/pom.xml)
- [langchain4j-opensearch/pom.xml](langchain4j-opensearch/pom.xml)
- [langchain4j-parent/pom.xml](langchain4j-parent/pom.xml)
- [langchain4j-pgvector/pom.xml](langchain4j-pgvector/pom.xml)
- [langchain4j-pinecone/pom.xml](langchain4j-pinecone/pom.xml)
- [langchain4j-qdrant/pom.xml](langchain4j-qdrant/pom.xml)
- [langchain4j-vertex-ai-gemini/pom.xml](langchain4j-vertex-ai-gemini/pom.xml)
- [langchain4j-vertex-ai/pom.xml](langchain4j-vertex-ai/pom.xml)
- [langchain4j-weaviate/pom.xml](langchain4j-weaviate/pom.xml)
- [langchain4j/pom.xml](langchain4j/pom.xml)
- [pom.xml](pom.xml)

</details>



This page documents the GitHub Actions workflows that automate building, testing, compliance checks, and publishing artifacts for LangChain4j. It covers the event triggers, job structure, Maven commands, and the release procedure including Maven Central deployment and version management.

For information about how to build and run tests locally, see [Building and Testing](7.1). For code quality tools such as Spotless and license compliance, see [Code Quality and Standards](7.4).

---

## Workflow Overview

All workflows live under `.github/workflows/` and are implemented as GitHub Actions YAML files. The table below summarizes each workflow and its trigger.

| Workflow file | Name | Trigger |
|---|---|---|
| `main.yaml` | Java CI | Push to `main`, pull requests to `main`, manual |
| `nightly_jdk17.yaml` | Nightly Build JDK 17 | Daily at 22:00 UTC |
| `nightly_jdk21.yaml` | Nightly Build JDK 21 | Daily at 01:00 UTC |
| `nightly_jdk25.yaml` | Nightly Build JDK 25 | Daily at 04:00 UTC |
| `nightly_oracle.yaml` | Nightly Build Oracle | Daily at 06:00 UTC |
| `release.yaml` | release | Manual (`workflow_dispatch`) |
| `snapshot_release.yaml` | snapshot_release | Push to `main`, repository dispatch, manual |
| `update-versions-next-dev-iteration.yaml` | Update versions for next dev iteration | Repository dispatch, manual |
| `docs.yaml` | Documentation: build and deploy | Push to `docs/**`, repository dispatch, manual |
| `docs-update-version.yaml` | Documentation: update versions | Repository dispatch, manual |
| `docs-update-chatbot.yaml` | Documentation: update chatbot | Repository dispatch, manual |
| `split-package-detection.yaml` | Split Package Detection | Push/PR to `main`, manual |

Sources: [.github/workflows/main.yaml:1-26](), [.github/workflows/nightly_jdk17.yaml:1-6](), [.github/workflows/nightly_jdk21.yaml:1-6](), [.github/workflows/nightly_jdk25.yaml:1-6](), [.github/workflows/release.yaml:1-15](), [.github/workflows/snapshot_release.yaml:1-9](), [.github/workflows/docs.yaml:1-11](), [.github/workflows/nightly_oracle.yaml:1-9](), [.github/workflows/split-package-detection.yaml:1-9]()

---

## Main CI Workflow (`main.yaml`)

**Trigger:** Every push and pull request targeting `main` or `release/**` branches (excluding documentation-only changes to `.md`, `LICENSE`, and `.github` template files). A manual `workflow_dispatch` trigger is also available.
Sources: [.github/workflows/main.yaml:3-28]()

The workflow runs several independent jobs. The `integration_test` job has a `needs` dependency on `compile_and_unit_test`.

**CI Job Flow**

```mermaid
flowchart TD
  trigger["Push / PR to main or release/**"]
  compile["compile_and_unit_test\n(JDK 17, 21, 25 matrix)"]
  jackson3_unit_test["jackson3_unit_test\n(JDK 21)"]
  split_package["check-split-packages\n(JDK 25)"]

  trigger --> compile
  trigger --> jackson3_unit_test
  trigger --> split_package
```

Sources: [.github/workflows/main.yaml:1-189](), [.github/workflows/split-package-detection.yaml:1-15]()

### Job: `compile_and_unit_test`

Runs on a matrix of JDK versions: **17, 21, 25**.
Sources: [.github/workflows/main.yaml:37-42]()

Maven command:
```bash
mvn -B -U -DembeddingsSkipDownload -T8C test javadoc:aggregate 2>&1 | tee maven-output.log
```
Sources: [.github/workflows/main.yaml:56-60]()

- `-T8C` runs with 8 threads.
- `-DembeddingsSkipDownload` skips embedding model downloads during tests.
- `javadoc:aggregate` verifies that Javadoc compiles cleanly.
- Errors are surfaced to the GitHub Step Summary using `grep '^\[ERROR\]'`.
Sources: [.github/workflows/main.yaml:120-134]()

### Job: `jackson3_unit_test`

This job re-runs unit tests with the `langchain4j-core-jackson3` module on the test classpath. This ensures that modules that declare the `jackson3` profile are compatible with Jackson 3, even though Jackson 2 is the default. It builds the entire reactor to catch any cyclic dependencies introduced by the profile.
Sources: [.github/workflows/main.yaml:136-141]()

Maven command:
```bash
mvn -B -U -DembeddingsSkipDownload -T8C test -Pjackson3 2>&1 | tee maven-output.log
```
Sources: [.github/workflows/main.yaml:164-167]()

### Job: `integration_test` (Removed from `main.yaml`)

The `integration_test` job is no longer part of the `main.yaml` workflow. Integration tests are now primarily run as part of the nightly builds.

Sources: [.github/workflows/main.yaml]()

---

## Nightly Builds

Nightly workflows exist for major supported JDK versions. They use a dynamic discovery mechanism to parallelize builds across the large multi-module project.

| Workflow | JDK | Schedule (UTC) | JDK-specific exclusions |
|---|---|---|---|
| `nightly_jdk17.yaml` | 17 | 22:00 | `langchain4j-jlama`, `langchain4j-jitllm`, `langchain4j-gpu-llama3` |
| `nightly_jdk21.yaml` | 21 | 01:00 | `langchain4j-gpu-llama3` |
| `nightly_jdk25.yaml` | 25 | 04:00 | none |

**Nightly Build Module Discovery and Parallel Execution**

```mermaid
flowchart TD
  trigger["Cron trigger"]
  discover["discover-modules job\nscans pom.xml files\noutputs matrix of 7 groups"]
  build1["build group 0"]
  build2["build group 1"]
  build3["..."]
  build4["build group 6"]

  trigger --> discover
  discover --> build1
  discover --> build2
  discover --> build3
  discover --> build4
```

### Module Discovery

The `discover-modules` job scans the repository for all `pom.xml` files using `find` and assigns them to **7 parallel groups** using round-robin `awk` logic. This allows the CI to handle the 100+ modules in LangChain4j efficiently.
Sources: [.github/workflows/nightly_jdk21.yaml:12-48](), [.github/workflows/nightly_jdk17.yaml:12-48](), [.github/workflows/nightly_jdk25.yaml:12-48]()

### Build Job

Each of the 7 parallel `build` jobs:
1. Sets up the specified JDK version.
2. Authenticates to Google Cloud (required for Vertex AI modules) using `google-github-actions/auth`.
3. Sets up JBang (required for MCP module).
4. Determines whether to run integration tests with Jackson 2 (default) or Jackson 3 (`-Pjackson3` profile). This is done deterministically based on the day of the year, ensuring each JDK takes its turn every third day.
5. Compiles and installs all modules without tests to ensure local artifacts are up to date: `mvn -B -U -T8C -DskipTests -DskipITs -DembeddingsSkipCache install`.
6. Runs `mvn verify` for its assigned module group (`-pl "${modules}"`) with `--fail-at-end`. Specific integration tests can be skipped using `-Dskip...ITs` flags.
7. Environment variables for API keys are injected from GitHub Secrets.
Sources: [.github/workflows/nightly_jdk21.yaml:50-154](), [.github/workflows/nightly_jdk17.yaml:50-154](), [.github/workflows/nightly_jdk25.yaml:50-152]()

**Rate-limiting delays** are injected for specific providers via environment variables (e.g., `CI_DELAY_SECONDS_VOYAGE_AI: 22`, `CI_DELAY_SECONDS_GITHUB_MODELS: 7`) to prevent 429 errors during concurrent nightly runs.
Sources: [.github/workflows/nightly_jdk25.yaml:155-158]()

### Nightly Oracle Build (`nightly_oracle.yaml`)
The `langchain4j-oracle` module is tested separately because it requires significant disk space for its Testcontainers-based integration tests, which would exceed the limits of the standard nightly matrix jobs.
Sources: [.github/workflows/nightly_oracle.yaml:1-41]()

---

## Release Workflow (`release.yaml`)

**Trigger:** Manual (`workflow_dispatch`), requiring `stableVersion` (e.g., `1.8.0`) and `betaVersion` (e.g., `1.8.0-beta15`). The workflow also allows specifying a `startFrom` phase to resume a failed release.
Sources: [.github/workflows/release.yaml:3-22]()

**Release Execution Flow**

```mermaid
flowchart TD
  A["workflow_dispatch\nstableVersion, betaVersion inputs"]
  B["Checkout + JDK 25\nsetup GPG signing"]
  C["Verify version is newer than latest release"]
  D["Compute start phase number"]
  E["Extract current SNAPSHOT versions\nfrom pom properties"]
  F["mvn versions:set (Stable & Beta)\nmvn versions:set-property"]
  G["Deploy langchain4j-core + langchain4j-parent"]
  H["Deploy in-process embeddings modules"]
  I["Deploy all remaining modules"]
  J["git commit + push\ngit tag {stableVersion}"]
  K["Trigger langchain4j-spring release\nvia repository_dispatch"]

  A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K
```

Sources: [.github/workflows/release.yaml:1-188]()

### Version Management Strategy

LangChain4j uses two concurrent versioning tracks managed via Maven properties:
1. `langchain4j.stable.version`: For production-ready releases.
2. `langchain4j.beta.version`: For experimental features.
Sources: [langchain4j-bom/pom.xml:20-21](), [langchain4j-parent/pom.xml:38]()

The workflow uses `mvn help:evaluate` to extract current SNAPSHOT values before updating them. It updates both the project version and the specific property values in the POM.
Sources: [.github/workflows/release.yaml:97-119]()

### Deployment Order

Deployment to Maven Central is staged to ensure proper dependency resolution:
1. **Core and Parent**: `langchain4j-core`, `langchain4j-parent`, and `internal/langchain4j-internal-test-retry` are deployed first.
Sources: [.github/workflows/release.yaml:121-128]()
2. **Embeddings**: In-process embedding modules (found under `embeddings/`) are deployed next.
Sources: [.github/workflows/release.yaml:129-142]()
3. **The Rest**: All other modules are deployed, with explicit exclusions for `integration-tests`, `internal/langchain4j-docu-chatbot-updater`, and the core/parent modules already released.
Sources: [.github/workflows/release.yaml:143-157]()

---

## Snapshot and Documentation Workflows

### Snapshot Release (`snapshot_release.yaml`)
Triggered on every push to `main`. It builds and deploys the entire project to the Sonatype SNAPSHOT repository using JDK 25. Produced JARs maintain compatibility with older JVMs via `maven.compiler.target` properties. It also triggers the snapshot release in `langchain4j-spring`.
Sources: [.github/workflows/snapshot_release.yaml:1-50]()

### Documentation Deployment (`docs.yaml`)
1. Generates Javadoc: `mvn javadoc:aggregate -DskipTests`.
2. Builds the Docusaurus site using Node.js 20.
3. Merges Javadoc into the build: `cp -R target/reports/apidocs docs/build/`.
4. Deploys the result to GitHub Pages.
Sources: [.github/workflows/docs.yaml:1-57]()

### Documentation Version Update (`docs-update-version.yaml`)
Automates updating version strings in `docs/docs/get-started.md` and across other markdown files. It uses `sed` to replace old version strings with the new `stableVersion` and `betaVersion` provided during release.
Sources: [.github/workflows/docs-update-version.yaml:32-75]()

### Split Package Detection (`split-package-detection.yaml`)
Ensures JPMS compatibility by detecting if multiple modules export the same package. It builds the project and runs `check-split-packages.sh`.
Sources: [.github/workflows/split-package-detection.yaml:1-36]()

---

## Release Coordination with langchain4j-spring

The release process is coordinated across repositories. The `langchain4j` workflow acts as the orchestrator for the ecosystem.

```mermaid
sequenceDiagram
    participant LC4J as "langchain4j/langchain4j"
    participant Central as "Maven Central"
    participant Spring as "langchain4j/langchain4j-spring"

    LC4J->>LC4J: release.yaml (Manual Trigger)
    LC4J->>Central: Deploy Core, Parent, Modules
    LC4J->>Spring: gh api repos/.../dispatches (trigger-release)
    
    Note over LC4J, Spring: Versions advance to next SNAPSHOT
    LC4J->>LC4J: update-versions-next-dev-iteration.yaml
    LC4J->>Spring: gh api repos/.../dispatches (trigger-update-versions-next-dev-iteration)
```

Sources: [.github/workflows/release.yaml:180-188](), [.github/workflows/update-versions-next-dev-iteration.yaml:97-104](), [.github/workflows/snapshot_release.yaml:43-50]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/.nvmrc](docs/.nvmrc)
- [docs/Makefile](docs/Makefile)
- [docs/README.md](docs/README.md)
- [docs/babel.config.js](docs/babel.config.js)
- [docs/build.sh](docs/build.sh)
- [docs/docs/get-started.md](docs/docs/get-started.md)
- [docs/docs/intro.md](docs/docs/intro.md)
- [docs/docs/latest-release-notes.md](docs/docs/latest-release-notes.md)
- [docs/docusaurus.config.js](docs/docusaurus.config.js)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/src/components/HomepageFeatures/index.js](docs/src/components/HomepageFeatures/index.js)
- [docs/src/components/HomepageFeatures/styles.module.css](docs/src/components/HomepageFeatures/styles.module.css)
- [docs/start.bat](docs/start.bat)
- [docs/start.sh](docs/start.sh)
- [docs/static/img/framework-logos.svg](docs/static/img/framework-logos.svg)
- [docs/static/img/functionality-logos.svg](docs/static/img/functionality-logos.svg)
- [docs/static/img/llm-logos.svg](docs/static/img/llm-logos.svg)

</details>



This document describes the Docusaurus-based documentation system used to generate and deploy the LangChain4j documentation website at https://langchain4j.github.io/. It covers the static site generator configuration, build workflow, and deployment process.

For information about CI/CD workflows and automated testing, see [7.2 CI/CD and Release Process](). For guidance on contributing documentation content, see [7.4 Code Quality and Standards]().

## Overview

The LangChain4j documentation is built using Docusaurus 3.10.0, a React-based static site generator specifically designed for technical documentation [docs/package-lock.json:11-13](). The system transforms Markdown files into a searchable, navigable static website with features including syntax highlighting, Mermaid diagram rendering, and integrated search.

The documentation source files reside in the `docs/` directory at the repository root, separate from the Java codebase [docs/docusaurus.config.js:44-51](). The build process generates static HTML, CSS, and JavaScript files that are deployed to GitHub Pages via automated GitHub Actions.

**Sources:** [docs/package-lock.json:11-21](), [docs/docusaurus.config.js:10-206]()

## Technology Stack

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `@docusaurus/core` | ^3.10.0 | Core Docusaurus framework [docs/package-lock.json:11]() |
| `@docusaurus/preset-classic` | ^3.10.0 | Standard documentation preset [docs/package-lock.json:13]() |
| `@docusaurus/theme-mermaid` | ^3.10.0 | Mermaid diagram rendering [docs/package-lock.json:14]() |
| `@docusaurus/plugin-content-docs` | ^3.10.0 | Documentation plugin [docs/package-lock.json:12]() |
| `docusaurus-lunr-search` | ^3.4.0 | Client-side search [docs/package-lock.json:17]() |
| `react` | ^18.0.0 | UI framework [docs/package-lock.json:19]() |
| `react-dom` | ^18.0.0 | DOM rendering [docs/package-lock.json:20]() |

The system requires Node.js 20 or higher, as specified in `package.json` [docs/package.json:47-49]() and enforced by `.nvmrc` [docs/.nvmrc:1]().

**Sources:** [docs/package-lock.json:11-21](), [docs/package.json:47-49](), [docs/.nvmrc:1]()

### Build and Development Stack

```mermaid
graph TB
    subgraph "Development_Environment"
        NODE["Node.js_20+<br/>.nvmrc"]
        NPM["npm_package_manager"]
        NVM["Node_Version_Manager<br/>(optional)"]
    end
    
    subgraph "Docusaurus_Framework"
        CORE["@docusaurus/core"]
        PRESET["@docusaurus/preset-classic"]
        MERMAID["@docusaurus/theme-mermaid"]
        SEARCH["docusaurus-lunr-search"]
    end
    
    subgraph "Build_Pipeline"
        BABEL["Babel_Compiler<br/>babel.config.js"]
        WEBPACK["Webpack_Bundler"]
        REACT["React_Renderer"]
    end
    
    subgraph "Content_Processing"
        MD["Markdown_Files<br/>docs/**/*.md"]
        MDX["MDX_Processor<br/>@mdx-js/react"]
        PRISM["Prism_Syntax_Highlighter<br/>prism-react-renderer"]
    end
    
    subgraph "Output"
        BUILD["Static_Site<br/>build/"]
        HTML["HTML_Files"]
        JS["JavaScript_Bundles"]
        CSS["Stylesheets"]
    end
    
    NODE --> NPM
    NVM -.->|manages| NODE
    NPM -->|installs| CORE
    NPM -->|installs| PRESET
    NPM -->|installs| MERMAID
    NPM -->|installs| SEARCH
    
    CORE --> BABEL
    BABEL --> WEBPACK
    WEBPACK --> REACT
    
    MD --> MDX
    MDX --> REACT
    PRISM --> REACT
    
    REACT --> BUILD
    BUILD --> HTML
    BUILD --> JS
    BUILD --> CSS
```

**Sources:** [docs/package.json:1-30](), [docs/babel.config.js:1-3](), [docs/.nvmrc:1]()

## Configuration Architecture

### Main Configuration File

The primary configuration is defined in `docusaurus.config.js`, which exports a configuration object controlling all aspects of the documentation site.

```mermaid
graph LR
    subgraph "docusaurus.config.js"
        CONFIG["config_Object"]
        
        METADATA["Site_Metadata<br/>title_tagline_favicon<br/>url_baseUrl"]
        
        PRESETS["presets<br/>'classic'"]
        
        THEME["themeConfig<br/>navbar_footer_prism"]
        
        PLUGINS["plugins<br/>docusaurus-lunr-search"]
        
        MARKDOWN["markdown_Config<br/>mermaid:_true"]
    end
    
    subgraph "Preset_Configuration"
        DOCS["docs_Plugin<br/>path:_'docs'<br/>sidebarPath:_'/sidebars.js'"]
        BLOG["blog_Plugin<br/>showReadingTime"]
        THEME_CSS["theme<br/>customCss"]
        GTAG["gtag<br/>trackingID"]
    end
    
    subgraph "Navigation_Structure"
        NAVBAR["navbar_Items<br/>Introduction_Tutorials<br/>Integrations_Examples"]
        SIDEBAR["docs.sidebar<br/>hideable:_true"]
        FOOTER["footer_Links<br/>Docs_Community"]
    end
    
    CONFIG --> METADATA
    CONFIG --> PRESETS
    CONFIG --> THEME
    CONFIG --> PLUGINS
    CONFIG --> MARKDOWN
    
    PRESETS --> DOCS
    PRESETS --> BLOG
    PRESETS --> THEME_CSS
    PRESETS --> GTAG
    
    THEME --> NAVBAR
    THEME --> SIDEBAR
    THEME --> FOOTER
```

**Sources:** [docs/docusaurus.config.js:10-206]()

### Key Configuration Settings

#### Site Metadata

The site is configured to deploy to GitHub Pages with the following settings:

- **URL**: `https://langchain4j.github.io/` [docs/docusaurus.config.js:20]()
- **Base URL**: `/` [docs/docusaurus.config.js:23]()
- **Organization**: `LangChain4j` [docs/docusaurus.config.js:27]()
- **Project Name**: `LangChain4j` [docs/docusaurus.config.js:28]()

**Sources:** [docs/docusaurus.config.js:20-28]()

#### Documentation Plugin Configuration

The documentation plugin is configured with:

```javascript
docs: {
    path: 'docs',
    routeBasePath: '', // Docs served at root path
    sidebarPath: './sidebars.js',
    editUrl: 'https://github.com/langchain4j/langchain4j/blob/main/docs',
},
```

Setting `routeBasePath` to an empty string means documentation pages are served directly at the root URL rather than under `/docs/` [docs/docusaurus.config.js:45]().

**Sources:** [docs/docusaurus.config.js:43-51]()

#### Theme Configuration

The theme uses:
- **Light theme**: GitHub Prism theme [docs/docusaurus.config.js:194]()
- **Dark theme**: Dracula Prism theme [docs/docusaurus.config.js:195]()
- **Additional languages**: Java syntax highlighting [docs/docusaurus.config.js:196]()
- **Sidebar**: Hideable sidebar enabled [docs/docusaurus.config.js:77]()

**Sources:** [docs/docusaurus.config.js:193-197](), [docs/docusaurus.config.js:75-79]()

#### Google Analytics Integration

Analytics tracking is configured with:

```javascript
gtag: {
    trackingID: 'G-ZK8CM68FC9',
    anonymizeIP: true,
},
```

**Sources:** [docs/docusaurus.config.js:62-65]()

#### Mermaid Diagram Support

Mermaid diagrams are enabled through:
1. Markdown configuration: `mermaid: true` [docs/docusaurus.config.js:200]()
2. Theme plugin: `@docusaurus/theme-mermaid` [docs/docusaurus.config.js:202]()

**Sources:** [docs/docusaurus.config.js:199-202]()

#### Search Functionality

Client-side search is provided by the `docusaurus-lunr-search` plugin, which indexes all documentation content and enables fast searching without requiring a server [docs/docusaurus.config.js:203]().

**Sources:** [docs/docusaurus.config.js:203](), [docs/package-lock.json:17]()

### Navigation Bar Configuration

The navbar includes the following items [docs/docusaurus.config.js:86-127]():

| Item | Type | Link |
|------|------|---------------|
| Introduction | Sidebar link | Internal documentation |
| Get Started | Page link | `/get-started` |
| Tutorials | Category link | `/category/tutorials` |
| Integrations | Category link | `/category/integrations` |
| Useful Materials | Page link | `/useful-materials` |
| Examples | External link | GitHub examples repository |
| Docu chatbot | External link | https://chat.langchain4j.dev/ |
| Javadoc | External link | https://docs.langchain4j.dev/apidocs/index.html |
| GitHub | External link | Repository |
| Twitter | External link | Social media |
| Discord | External link | Community chat |

**Sources:** [docs/docusaurus.config.js:86-127]()

## Build and Development Workflow

### NPM Scripts

The `package.json` defines the following commands [docs/package.json:6-14]():

| Command | Purpose |
|---------|---------|
| `npm run start` | Start local development server |
| `npm run build` | Build production static files |
| `npm run swizzle` | Customize Docusaurus components |
| `npm run deploy` | Deploy to GitHub Pages |
| `npm run clear` | Clear build cache |
| `npm run serve` | Serve built site locally |

**Sources:** [docs/package.json:6-14]()

### Build Process Flow

```mermaid
graph TD
    START["Developer"]
    
    subgraph "Dependency_Installation"
        NVM_USE["nvm_use<br/>(optional)"]
        NPM_CI["npm_ci<br/>Install_locked_dependencies"]
    end
    
    subgraph "Development_Workflow"
        NPM_START["npm_run_start"]
        DEV_SERVER["Docusaurus_Dev_Server<br/>Port_3000"]
        LIVE_RELOAD["Live_Reload<br/>Hot_Module_Replacement"]
    end
    
    subgraph "Production_Build_Workflow"
        NPM_BUILD["npm_run_build"]
        BABEL_COMPILE["Babel_Compilation<br/>babel.config.js"]
        WEBPACK_BUNDLE["Webpack_Bundling"]
        OPTIMIZE["Minification_&_Optimization"]
        BUILD_DIR["build/_directory<br/>Static_files"]
    end
    
    subgraph "Make_Targets"
        MAKE_RUN["make_run-docs<br/>npm_ci_+_npm_run_start"]
        MAKE_BUILD["make_build-docs<br/>npm_ci_+_npm_run_build"]
    end
    
    START --> NVM_USE
    NVM_USE --> NPM_CI
    START --> NPM_CI
    
    NPM_CI --> NPM_START
    NPM_CI --> NPM_BUILD
    NPM_CI --> MAKE_RUN
    NPM_CI --> MAKE_BUILD
    
    NPM_START --> DEV_SERVER
    DEV_SERVER --> LIVE_RELOAD
    
    NPM_BUILD --> BABEL_COMPILE
    BABEL_COMPILE --> WEBPACK_BUNDLE
    WEBPACK_BUNDLE --> OPTIMIZE
    OPTIMIZE --> BUILD_DIR
    
    MAKE_RUN --> DEV_SERVER
    MAKE_BUILD --> BUILD_DIR
```

**Sources:** [docs/README.md:14-42](), [docs/Makefile:1-7](), [docs/package.json:6-14]()

### Local Development Server

Running `npm run start` [docs/package.json:7]():
1. Starts a local development server (typically on `http://localhost:3000`) [docs/README.md:36-42]().
2. Enables hot module replacement for live preview of changes.
3. Watches for file changes and automatically rebuilds.

The project provides a convenience script `docs/start.sh` that runs `npm ci` followed by `npm run start` [docs/start.sh:1-5]().

**Sources:** [docs/README.md:36-42](), [docs/package.json:7](), [docs/start.sh:1-5]()

### Production Build

Running `npm run build` [docs/package.json:8]():
1. Compiles all Markdown and MDX files to React components.
2. Processes all JavaScript through Babel [docs/babel.config.js:1-3]().
3. Bundles and optimizes assets using Webpack.
4. Generates static HTML files for each page.
5. Creates search index for Lunr search.
6. Outputs to the `build/` directory [docs/.gitignore:5]().

The project provides a convenience script `docs/build.sh` that runs `npm ci` followed by `npm run build` [docs/build.sh:1-5]().

**Sources:** [docs/README.md:27-33](), [docs/package.json:8](), [docs/babel.config.js:1-3](), [docs/.gitignore:5](), [docs/build.sh:1-5]()

### Makefile Automation

Two convenience targets are provided in the Makefile [docs/Makefile:1-7]():

```makefile
build-docs:
	npm ci; \
	npm run build

run-docs:
	npm ci; \
	npm run start
```

**Sources:** [docs/Makefile:1-7]()

## Deployment Architecture

### GitHub Pages Deployment

The documentation site is automatically built and deployed via the `Documentation: build and deploy` workflow.

```mermaid
graph TB
    subgraph "Source_Repository"
        DOCS_MD["Markdown_Files<br/>docs/**/*.md"]
        CONFIG["docusaurus.config.js"]
        PACKAGE["package.json"]
    end
    
    subgraph "Build_Process_docs_yaml"
        CI["GitHub_Actions_Job<br/>deploy"]
        MVN_JDOC["mvn_javadoc:aggregate"]
        NPM_BUILD["npm_run_build"]
        CP_JDOC["cp_target/reports/apidocs_docs/build/"]
    end
    
    subgraph "GitHub_Pages"
        GH_PAGES["GitHub_Pages_Deployment"]
        STATIC_SERVER["Static_File_Server<br/>langchain4j.github.io"]
    end
    
    subgraph "Delivered_Assets"
        HTML["HTML_Pages"]
        JS_BUNDLE["JavaScript_Bundles"]
        JDOC_FILES["Javadoc_Static_Files"]
        SEARCH_IDX["Lunr_Search_Index"]
    end
    
    DOCS_MD --> CI
    CONFIG --> CI
    PACKAGE --> CI
    
    CI --> MVN_JDOC
    CI --> NPM_BUILD
    MVN_JDOC --> CP_JDOC
    NPM_BUILD --> CP_JDOC
    CP_JDOC --> GH_PAGES
    
    GH_PAGES --> STATIC_SERVER
    
    STATIC_SERVER --> HTML
    STATIC_SERVER --> JS_BUNDLE
    STATIC_SERVER --> JDOC_FILES
    STATIC_SERVER --> SEARCH_IDX
```

**Sources:** [docs/docusaurus.config.js:20-28]()

### Automated Version Updates

When a new version is released, the documentation is updated through the `Documentation: update versions` workflow.

1. **Trigger**: Manual `workflow_dispatch` or `trigger-docs-update-version` repository dispatch.
2. **Logic**:
    - Extracts current versions from `docs/docs/get-started.md` [docs/docs/get-started.md:3-4]().
    - Recursively replaces version strings across all documentation files.
    - Updates metadata in `get-started.md` [docs/docs/get-started.md:3-4]().
    - Commits changes and triggers a new documentation build.

**Sources:** [docs/docs/get-started.md:3-4]()

## Dependency Management

### Lock File Strategy

The project uses `package-lock.json` [docs/package-lock.json:1-4]() to ensure reproducible builds across environments. The lock file:
- Specifies exact versions of all transitive dependencies.
- Uses lockfile version 3 format [docs/package-lock.json:4]().
- Is committed to version control.

**Sources:** [docs/package-lock.json:1-10](), [docs/README.md:24]()

### Browser Compatibility

The project defines browser compatibility targets in `package.json` [docs/package.json:32-43]():

**Production Targets**:
- Coverage > 0.5% market share.
- Not dead browsers.
- Excludes Opera Mini.

**Development Targets**:
- Last 3 versions of Chrome.
- Last 3 versions of Firefox.
- Last 5 versions of Safari.

**Sources:** [docs/package.json:32-43]()

### Node.js Version Management

The `.nvmrc` file specifies Node.js version 20 [docs/.nvmrc:1](), which is also enforced in the `package.json` engines field [docs/package.json:47-49]().

**Sources:** [docs/.nvmrc:1](), [docs/package.json:47-49](), [docs/README.md:14-17]()

## Babel Configuration

The Babel configuration [docs/babel.config.js:1-3]() uses Docusaurus's standard preset:

```javascript
module.exports = {
  presets: [require.resolve('@docusaurus/core/lib/babel/preset')],
};
```

**Sources:** [docs/babel.config.js:1-3]()

## External Resources and Links

The documentation site provides several external integrations [docs/docusaurus.config.js:86-127]():

| Resource | URL | Configuration |
|----------|-----|---------------|
| Documentation Chatbot | https://chat.langchain4j.dev/ | [docs/docusaurus.config.js:103-106]() |
| Javadoc | https://docs.langchain4j.dev/apidocs/index.html | [docs/docusaurus.config.js:108-111]() |
| Examples Repository | https://github.com/langchain4j/langchain4j-examples | [docs/docusaurus.config.js:98-101]() |
| GitHub Repository | https://github.com/langchain4j/langchain4j | [docs/docusaurus.config.js:113-116]() |
| Discord Community | https://discord.com/invite/JzTFvyjG6R | [docs/docusaurus.config.js:123-126]() |
| Twitter | https://twitter.com/langchain4j | [docs/docusaurus.config.js:118-121]() |

**Sources:** [docs/docusaurus.config.js:86-127]()

## Error Handling Configuration

The configuration includes warning-level error handling for common issues [docs/docusaurus.config.js:15-17]():

- **Broken links**: `onBrokenLinks: 'warn'` [docs/docusaurus.config.js:15]()
- **Broken Markdown links**: `onBrokenMarkdownLinks: 'warn'` [docs/docusaurus.config.js:16]()
- **Duplicate routes**: `onDuplicateRoutes: 'warn'` [docs/docusaurus.config.js:17]()

**Sources:** [docs/docusaurus.config.js:15-17]()

---

# Page: Code Quality and Standards

# Code Quality and Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/docs-update-chatbot.yaml](.github/workflows/docs-update-chatbot.yaml)
- [.github/workflows/docs-update-version.yaml](.github/workflows/docs-update-version.yaml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/langchain4j-github-bot-lint.yml](.github/workflows/langchain4j-github-bot-lint.yml)
- [.github/workflows/main.yaml](.github/workflows/main.yaml)
- [.github/workflows/nightly_jdk17.yaml](.github/workflows/nightly_jdk17.yaml)
- [.github/workflows/nightly_jdk21.yaml](.github/workflows/nightly_jdk21.yaml)
- [.github/workflows/nightly_jdk25.yaml](.github/workflows/nightly_jdk25.yaml)
- [.github/workflows/nightly_oracle.yaml](.github/workflows/nightly_oracle.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/snapshot_release.yaml](.github/workflows/snapshot_release.yaml)
- [.github/workflows/split-package-detection.yaml](.github/workflows/split-package-detection.yaml)
- [.github/workflows/update-versions-next-dev-iteration.yaml](.github/workflows/update-versions-next-dev-iteration.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document describes the code quality practices, tools, and standards enforced across the LangChain4j codebase. It covers code formatting, test coverage requirements, dependency management rules, Kotlin-specific quality checks, license compliance, and build configuration standards. All modules inherit these standards from the `langchain4j-parent` POM [langchain4j-parent/pom.xml:6-10](), ensuring consistent quality across the entire project.

For information about building and testing the project, see [7.1 Building and Testing](). For CI/CD processes that enforce these standards, see [7.2 CI/CD and Release Process]().

---

## Code Formatting with Spotless

LangChain4j uses the **Spotless Maven Plugin** to enforce consistent code formatting. This ensures that all code follows the same style guidelines without manual intervention.

### Spotless Configuration

The Spotless plugin is configured to ensure that all contributions match the project's existing style. Contributors are required to run formatting locally before committing code [CONTRIBUTING.md:17-17]().

```mermaid
graph TB
    subgraph "Spotless Tooling"
        PLUGIN["spotless-maven-plugin"]
        JAVA_FMT["palantirJavaFormat"]
        POM_FMT["sortPom"]
    end
    
    subgraph "Enforcement Points"
        LOCAL["./mvnw spotless:apply"]
        CI_CHECK["./mvnw spotless:check"]
        CI_WF["Java CI Workflow (main.yaml)"]
    end
    
    subgraph "File Targets"
        JAVA["Java Files: .java"]
        POM["POM Files: pom.xml"]
    end
    
    PLUGIN --> JAVA_FMT
    PLUGIN --> POM_FMT
    
    JAVA_FMT --> JAVA
    POM_FMT --> POM
    
    LOCAL --> JAVA
    LOCAL --> POM
    CI_CHECK --> CI_WF
```

| Configuration | Action | Purpose |
|--------------|-------|---------|
| **Java Formatter** | Palantir Java Format | Standard Java code formatting |
| **POM Formatting** | `sortPom` | Consistent POM structure with 4-space indent |
| **Apply Command** | `./mvnw spotless:apply` | Apply formatting to local files [CONTRIBUTING.md:30-30]() |
| **Check Command** | `./mvnw spotless:check` | Verify compliance without modifying files [CONTRIBUTING.md:30-30]() |

### Execution in CI/CD

Spotless formatting is validated in the `Java CI` pipeline. If a Pull Request contains code that does not adhere to the formatting rules, the build will fail during the check phase [CONTRIBUTING.md:30-30]().

**Sources:** [CONTRIBUTING.md:17-17](), [CONTRIBUTING.md:30-30](), [.github/workflows/main.yaml:1-33]()

---

## Code Coverage and Testing Standards

LangChain4j maintains high quality through a combination of unit tests, integration tests, and coverage reporting via JaCoCo.

### Testing Requirements

The project enforces strict testing guidelines for all contributions [CONTRIBUTING.md:11-12]():
- **Mandatory Tests**: No review is performed for PRs without accompanying tests [CONTRIBUTING.md:11-11]().
- **Scope**: Tests must cover both positive and negative cases [CONTRIBUTING.md:12-12]().
- **Integration Tests**: New model integrations must extend standard base classes like `AbstractChatModelIT` [CONTRIBUTING.md:43-43]() or `AbstractAiServiceWithToolsIT` [CONTRIBUTING.md:45-45]().

### Coverage Reporting and Analysis

The `langchain4j-core` module uses the `jacoco-maven-plugin` to enforce coverage rules and exclude specific internal or observability packages from coverage requirements [langchain4j-core/pom.xml:138-168]().

```mermaid
graph LR
    subgraph "Test Execution (main.yaml)"
        MVN_TEST["mvn test"]
        SUREFIRE["maven-surefire-plugin"]
    end

    subgraph "Coverage (langchain4j-core)"
        JACOCO["jacoco-maven-plugin"]
        CHECK["jacoco-check goal"]
    end

    subgraph "Exclusions"
        OBS["dev.langchain4j.observability.*"]
        INT["dev.langchain4j.internal.*"]
    end

    MVN_TEST --> SUREFIRE
    SUREFIRE --> JACOCO
    JACOCO --> CHECK
    CHECK -.-> OBS
    CHECK -.-> INT
```

| Artifact | Content |
|----------|---------|
| `jacoco-check` | Enforces coverage rules during the `verify` phase [langchain4j-core/pom.xml:141-145]() |
| `Nightly Builds` | Generate and publish test summaries for JDK 17, 21, and 25 [.github/workflows/main.yaml:35-43](), [.github/workflows/nightly_jdk17.yaml:1-11](), [.github/workflows/nightly_jdk21.yaml:1-11](), [.github/workflows/nightly_jdk25.yaml:1-11]() |

**Sources:** [CONTRIBUTING.md:11-13](), [CONTRIBUTING.md:43-46](), [langchain4j-core/pom.xml:138-168](), [.github/workflows/main.yaml:35-43](), [.github/workflows/nightly_jdk17.yaml:1-11](), [.github/workflows/nightly_jdk21.yaml:1-11](), [.github/workflows/nightly_jdk25.yaml:1-11]()

---

## Dependency and License Compliance

LangChain4j minimizes external dependencies to reduce the footprint and security risk for downstream users.

### Dependency Management

The `langchain4j-parent` POM manages versions for common dependencies like Jackson, SLF4J, and OkHttp [langchain4j-parent/pom.xml:77-115]().
- **Rule**: Avoid adding new dependencies as much as possible [CONTRIBUTING.md:10-10]().
- **Tooling**: Contributors must run `mvn dependency:analyze` to identify and remove unnecessary dependencies [CONTRIBUTING.md:10-10]().
- **BOM**: All new modules must be added to the `langchain4j-bom` to ensure version consistency for users [langchain4j-bom/pom.xml:1-20]().

### License Compliance

The project is licensed under the **Apache Software License, Version 2.0** [langchain4j-parent/pom.xml:14-20]().
- **Automated Checks**: The `license-maven-plugin` is used in modules like `langchain4j` to ensure compliance, with specific exclusions for manually built test libraries [langchain4j/pom.xml:153-161]().
- **Third-party Code**: When integrating services, official SDKs are preferred. If unavailable, `langchain4j-http-client` is used [CONTRIBUTING.md:9-9]().

**Sources:** [langchain4j-parent/pom.xml:77-115](), [CONTRIBUTING.md:10-10](), [langchain4j-bom/pom.xml:1-20](), [langchain4j/pom.xml:153-161]()

---

## Kotlin Quality Standards

Kotlin code in LangChain4j, including extensions and tests, must adhere to specific linting rules.

### Detekt Static Analysis

The project uses the `detekt-maven-plugin` to perform static analysis on Kotlin source files [langchain4j-core/pom.xml:126-136]().
- **Execution**: The `check` goal runs during the `verify` phase [langchain4j-core/pom.xml:130-134]().
- **Style**: Kotlin code must follow the `official` Kotlin code style [langchain4j-parent/pom.xml:41-41]().

**Sources:** [langchain4j-core/pom.xml:126-136](), [langchain4j-parent/pom.xml:41-41]()

---

## Split Package Detection

To ensure compatibility with the **Java Platform Module System (JPMS)**, LangChain4j prevents "split packages" where the same package name exists in multiple modules.

### Detection Mechanism

A dedicated GitHub Actions workflow, `split-package-detection.yaml`, monitors the project structure [.github/workflows/split-package-detection.yaml:1-5]().

```mermaid
graph TB
    subgraph "JPMS Compliance"
        TRIGGER["Push/PR to main"]
        CHECK_SCRIPT["check-split-packages.sh"]
    end
    
    subgraph "Validation Logic"
        FIND_PKGS["Find all packages in src/main/java"]
        COMPARE["Check for overlaps across modules"]
    end
    
    TRIGGER --> CHECK_SCRIPT
    CHECK_SCRIPT --> FIND_PKGS
    FIND_PKGS --> COMPARE
    COMPARE -->|Overlap Found| FAIL["Build Failure"]
```

**Sources:** [.github/workflows/split-package-detection.yaml:1-44]()

---

## API Compatibility Checks with Revapi

LangChain4j uses **Revapi** to ensure backward compatibility of its public API. This is crucial for maintaining stability for users across releases.

### Revapi Configuration

Revapi is configured to compare the current API against a "baseline" version, typically the last stable release. Any incompatible changes will cause the build to fail.

```mermaid
graph TD
    subgraph "Revapi API Compatibility Check"
        A[".github/workflows/main.yaml"] --> B("Maven `revapi:check` goal")
        B --> C("Compare current API")
        C --> D("Against baseline API (previous release)")
        D -- "Incompatible changes detected" --> E("Build Failure")
        D -- "Compatible changes" --> F("Build Success")
    end
```

The `main.yaml` CI workflow includes a step to run `revapi:check` [langchain4j-parent/pom.xml:200-200](). This check is performed during the `compile_and_unit_test` job for all supported JDK versions [langchain4j-parent/pom.xml:200-200]().

**Sources:** [langchain4j-parent/pom.xml:200-200](), [.github/workflows/main.yaml:59-59]()

---

## Contribution Guidelines and Best Practices

### General Principles
- **Java Version**: Code must remain compatible with **Java 17** [langchain4j-parent/pom.xml:39-39](), [CONTRIBUTING.md:8-8]().
- **Backward Compatibility**: Breaking changes are avoided. Methods slated for removal are marked `@Deprecated` [CONTRIBUTING.md:14-14]().
- **Naming**: Follow existing naming conventions and provide Javadoc where necessary [CONTRIBUTING.md:15-16]().

### PR Workflow
1. **Ready for Review**: Open PRs as "Ready for Review," not drafts [CONTRIBUTING.md:26-26]().
2. **Atomic Changes**: Do not combine refactoring with feature changes in a single PR [CONTRIBUTING.md:34-34]().
3. **Documentation**: Add documentation for new features in the `/docs` directory [CONTRIBUTING.md:29-29]().
4. **Formatting**: Run `spotless:apply` before submission [CONTRIBUTING.md:30-30]().

**Sources:** [CONTRIBUTING.md:7-16](), [CONTRIBUTING.md:26-34](), [langchain4j-parent/pom.xml:39-39]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [README.md](README.md)
- [docs/docs/get-started.md](docs/docs/get-started.md)
- [docs/docs/intro.md](docs/docs/intro.md)
- [docs/docs/latest-release-notes.md](docs/docs/latest-release-notes.md)
- [docs/docs/tutorials/agents.md](docs/docs/tutorials/agents.md)
- [docs/docs/tutorials/chat-and-language-models.md](docs/docs/tutorials/chat-and-language-models.md)
- [docs/docs/tutorials/response-streaming.md](docs/docs/tutorials/response-streaming.md)
- [docs/src/components/HomepageFeatures/index.js](docs/src/components/HomepageFeatures/index.js)
- [docs/src/components/HomepageFeatures/styles.module.css](docs/src/components/HomepageFeatures/styles.module.css)
- [docs/start.bat](docs/start.bat)
- [docs/static/img/framework-logos.svg](docs/static/img/framework-logos.svg)
- [docs/static/img/functionality-logos.svg](docs/static/img/functionality-logos.svg)
- [docs/static/img/llm-logos.svg](docs/static/img/llm-logos.svg)
- [langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/A2AClientAgentInvoker.java](langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/A2AClientAgentInvoker.java)
- [langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/A2ATenantId.java](langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/A2ATenantId.java)
- [langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/DefaultA2AClientBuilder.java](langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/DefaultA2AClientBuilder.java)
- [langchain4j-agentic-a2a/src/test/java/dev/langchain4j/agentic/a2a/A2ATenantIdTest.java](langchain4j-agentic-a2a/src/test/java/dev/langchain4j/agentic/a2a/A2ATenantIdTest.java)
- [langchain4j-agentic/revapi.json](langchain4j-agentic/revapi.json)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/AgenticServices.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/AgenticServices.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentInvocationHandler.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentInvocationHandler.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/DeclarativeUtil.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/DeclarativeUtil.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AbstractAgentInvoker.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AbstractAgentInvoker.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AbstractServiceBuilder.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AbstractServiceBuilder.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentExecutor.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentExecutor.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentInvoker.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentInvoker.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentUtil.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentUtil.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/InternalAgent.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/InternalAgent.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/NonAiAgentInstance.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/NonAiAgentInstance.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/PlannerBasedInvocationHandler.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/PlannerBasedInvocationHandler.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/observability/ComposedAgentListener.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/observability/ComposedAgentListener.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/observability/HtmlReportGenerator.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/observability/HtmlReportGenerator.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/planner/AgentInstance.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/planner/AgentInstance.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/planner/AgenticService.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/planner/AgenticService.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/AgenticScope.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/AgenticScope.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/DefaultAgenticScope.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/DefaultAgenticScope.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/PlannerAgent.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/PlannerAgent.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorAgentService.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorAgentService.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorAgentServiceImpl.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorAgentServiceImpl.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorPlanner.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorPlanner.java)
- [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/HumanInTheLoop.java](langchain4j-agentic/src/main/java/dev/langchain4j/agentic/workflow/HumanInTheLoop.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/AgentArgumentConversionTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/AgentArgumentConversionTest.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/Agents.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/Agents.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/DeclarativeAgentIT.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/DeclarativeAgentIT.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/InvoiceFixtureTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/InvoiceFixtureTest.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/SupervisorAgentIT.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/SupervisorAgentIT.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/SupervisorAndWorkflowAgentsIT.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/SupervisorAndWorkflowAgentsIT.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/WorkflowAgentsIT.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/WorkflowAgentsIT.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/observability/SampleReportGenerator.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/observability/SampleReportGenerator.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/scope/CompletePendingResponseTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/scope/CompletePendingResponseTest.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/scope/ExecutionContextTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/scope/ExecutionContextTest.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/supervisor/SupervisorAgentPlanningReplyTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/supervisor/SupervisorAgentPlanningReplyTest.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/supervisor/SupervisorArgumentDescriptionTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/supervisor/SupervisorArgumentDescriptionTest.java)
- [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/supervisor/SupervisorGenericArgumentCardTest.java](langchain4j-agentic/src/test/java/dev/langchain4j/agentic/supervisor/SupervisorGenericArgumentCardTest.java)
- [langchain4j-core-jackson3/src/main/java/dev/langchain4j/jackson3/Jackson3ChatMessageJsonCodec.java](langchain4j-core-jackson3/src/main/java/dev/langchain4j/jackson3/Jackson3ChatMessageJsonCodec.java)
- [langchain4j-core/src/main/java/dev/langchain4j/agent/tool/CompensateFor.java](langchain4j-core/src/main/java/dev/langchain4j/agent/tool/CompensateFor.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/AiMessage.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/AiMessage.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/Content.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/Content.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/ContentType.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/ContentType.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/JacksonChatMessageJsonCodec.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/JacksonChatMessageJsonCodec.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/ToolExecutionResultMessage.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/ToolExecutionResultMessage.java)
- [langchain4j-core/src/main/java/dev/langchain4j/data/message/UserMessage.java](langchain4j-core/src/main/java/dev/langchain4j/data/message/UserMessage.java)
- [langchain4j-core/src/main/java/dev/langchain4j/guardrail/InputGuardrailRequest.java](langchain4j-core/src/main/java/dev/langchain4j/guardrail/InputGuardrailRequest.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/AugmentationRequest.java](langchain4j-core/src/main/java/dev/langchain4j/rag/AugmentationRequest.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/RetrievalAugmentor.java](langchain4j-core/src/main/java/dev/langchain4j/rag/RetrievalAugmentor.java)
- [langchain4j-core/src/main/java/dev/langchain4j/rag/content/injector/ContentInjector.java](langchain4j-core/src/main/java/dev/langchain4j/rag/content/injector/ContentInjector.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/message/AiMessageTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/message/AiMessageTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/message/ChatMessageSerializerTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/message/ChatMessageSerializerTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/message/ToolExecutionResultMessageTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/message/ToolExecutionResultMessageTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/data/message/UserMessageTest.java](langchain4j-core/src/test/java/dev/langchain4j/data/message/UserMessageTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/internal/JacksonStateJsonCodecTest.java](langchain4j-core/src/test/java/dev/langchain4j/internal/JacksonStateJsonCodecTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/rag/query/MetadataTest.java](langchain4j-core/src/test/java/dev/langchain4j/rag/query/MetadataTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/rag/query/QueryTest.java](langchain4j-core/src/test/java/dev/langchain4j/rag/query/QueryTest.java)
- [langchain4j/src/main/java/dev/langchain4j/chain/ConversationalRetrievalChain.java](langchain4j/src/main/java/dev/langchain4j/chain/ConversationalRetrievalChain.java)
- [langchain4j/src/test/java/dev/langchain4j/chain/ConversationalChainTest.java](langchain4j/src/test/java/dev/langchain4j/chain/ConversationalChainTest.java)
- [langchain4j/src/test/java/dev/langchain4j/chain/ConversationalRetrievalChainTest.java](langchain4j/src/test/java/dev/langchain4j/chain/ConversationalRetrievalChainTest.java)

</details>



This glossary defines technical terms, architectural patterns, and domain-specific jargon used throughout the LangChain4j codebase. It serves as a reference for onboarding engineers to bridge the gap between high-level LLM concepts and their specific implementations in Java.

## Core Abstractions

### AI Services
A high-level declarative paradigm that allows developers to define Java interfaces for LLM interactions. The framework provides a dynamic proxy implementation at runtime, handling prompt templating, chat memory, RAG, and tool execution automatically.
*   **Implementation**: `DefaultAiServices` [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:83-110]() uses `java.lang.reflect.Proxy` to intercept method calls and orchestrate the LLM interaction loop.
*   **Context**: `AiServiceContext` [langchain4j/src/main/java/dev/langchain4j/service/AiServiceContext.java]() stores the configuration (model, memory, tools, retrievers) for a specific service instance.
*   **Factory**: `AiServices` [langchain4j/src/main/java/dev/langchain4j/service/AiServices.java:68-108]() provides the fluent API to configure and build these services.

### ChatModel
The primary interface for synchronous interaction with Large Language Models. It abstracts provider-specific APIs (OpenAI, Gemini, Bedrock, etc.) into a unified `chat(ChatRequest)` method.
*   **Key Interface**: `ChatModel` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:70]() (definition in `langchain4j-core`).
*   **Streaming Variant**: `StreamingChatModel` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:78]() for token-by-token responses using callbacks.

### Tool (Function Calling)
A mechanism allowing LLMs to call Java methods. LangChain4j converts method signatures into `ToolSpecification` objects that are sent to the LLM.
*   **Annotation**: `@Tool` [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/SupervisorAgentIT.java:20]() marks a method as executable by an LLM.
*   **Execution**: `ToolExecutor` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:54]() and its default implementation `DefaultToolExecutor` handle the reflection-based invocation.
*   **Specification**: `ToolSpecification` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:123]() contains the metadata (name, description, parameters) required by the LLM.

**Sources**: [langchain4j/src/main/java/dev/langchain4j/service/DefaultAiServices.java:83-110](), [langchain4j/src/main/java/dev/langchain4j/service/AiServices.java:68-108](), [langchain4j-agentic/src/test/java/dev/langchain4j/agentic/SupervisorAgentIT.java:20](), [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:54](), [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:123]()

---

## Retrieval Augmented Generation (RAG)

### Embedding Store
A specialized database (Vector Database) used to store and search high-dimensional vectors (embeddings) representing text chunks.
*   **Interface**: `EmbeddingStore` (referenced in [README.md:21]()).
*   **Ingestion**: `EmbeddingStoreIngestor` is used for bulk ingestion of documents into these stores.

### Content Retriever
The component responsible for pulling relevant data from a source based on a user's query.
*   **Interface**: `ContentRetriever` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:109]().
*   **Common Implementation**: `EmbeddingStoreContentRetriever` links an embedding store and an embedding model to perform semantic search.

### RAG Data Flow: Natural Language to Code Entities

The following diagram maps the RAG conceptual flow to the specific classes and interfaces in the codebase.

**RAG Architecture Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["User Query (String)"]
    end

    subgraph "CodeEntitySpace"
        CR["ContentRetriever (Interface)"]
        ESCR["EmbeddingStoreContentRetriever (Class)"]
        ES["EmbeddingStore (Interface)"]
        EM["EmbeddingModel (Interface)"]
        RA["RetrievalAugmentor (Interface)"]
        DRA["DefaultRetrievalAugmentor (Class)"]
    end

    UserQuery --> DRA
    DRA --> RA
    RA --> CR
    CR --> ESCR
    ESCR --> EM
    EM -- "embed(text)" --> Vector["Embedding (Vector)"]
    Vector --> ES
    ES -- "findRelevant(vector)" --> Matches["List<Content>"]
    Matches --> DRA
```
**Sources**: [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:109](), [README.md:20-33]()

---

## Agentic Concepts

### Agentic Scope
A shared state container used across multiple agents in a system to maintain context and shared variables.
*   **Class**: `DefaultAgenticScope` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/DefaultAgenticScope.java:12]().
*   **Function**: Used to store shared variables produced by one agent and read by another [docs/docs/tutorials/agents.md:64-68]().

### Supervisor Agent
An agent responsible for planning and delegating tasks to other agents. It uses an LLM to decide which agent should act next based on the overall goal.
*   **Interface**: `SupervisorAgent` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorAgent.java:13]().
*   **Implementation**: `SupervisorAgentServiceImpl` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorAgentServiceImpl.java:18]()
*   **Planning**: `SupervisorPlanner` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorPlanner.java:10]() defines the logic for task decomposition and delegation.

### Agentic Patterns
Specific architectures for coordinating AI services.
*   **A2A (Agent-to-Agent)**: Peer-to-peer collaboration between agents. Implemented via `A2AClientAgent` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/A2AClientAgent.java:10]() and `DefaultA2AClientBuilder` [langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/DefaultA2AClientBuilder.java:65]().
*   **BDI (Belief-Desire-Intention)**: Agent architecture based on internal mental states. (Conceptual, not directly implemented as a distinct class).
*   **GOAP (Goal-Oriented Action Planning)**: Planning mechanism for agents to achieve complex goals. (Conceptual, often implemented via planner agents).

### Skills
A framework for providing LLMs with complex capabilities beyond simple tools.
*   **Interface**: `Skill`.
*   **Loaders**: `FileSystemSkillLoader` and `ClassPathSkillLoader` are used to dynamically activate skills.

**Sources**: [docs/docs/tutorials/agents.md:5-110](), [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/DefaultAgenticScope.java:12](), [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorAgent.java:13](), [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorAgentServiceImpl.java:18](), [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/supervisor/SupervisorPlanner.java:10](), [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/A2AClientAgent.java:10](), [langchain4j-agentic-a2a/src/main/java/dev/langchain4j/agentic/a2a/DefaultA2AClientBuilder.java:65]()

---

## Model Context Protocol (MCP)

### MCP Client
A client that connects to an external MCP server to dynamically discover tools, resources, and prompts.
*   **Client**: `McpClientAgent` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/McpClientAgent.java:10]() is a declarative agent for MCP.
*   **Supplier**: `McpClientSupplier` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/McpClientSupplier.java:10]() provides the MCP client.
*   **Service**: `McpService` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/McpService.java:10]() handles the MCP integration internally.
*   **Tool Provider**: `McpToolProvider` allows MCP tools to be used within AI Services.

**Sources**: [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/McpClientAgent.java:10](), [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/declarative/McpClientSupplier.java:10](), [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/McpService.java:10]()

---

## System Integration Mapping

This diagram illustrates how a user-defined interface is transformed into a functional AI Service that interacts with external LLM providers and internal tools.

**AI Service Proxy Invocation Map**
```mermaid
graph LR
    subgraph "UserInterface"
        UI["@Agent Interface"]
    end

    subgraph "LangChain4jCoreLogic"
        Proxy["AgentInvocationHandler (Proxy)"]
        Handler["AiServiceContext"]
        TS["ToolService"]
        Loop["Tool Execution Loop"]
    end

    subgraph "ExternalProvider"
        Model["ChatModel (e.g. OpenAiChatModel)"]
    end

    UI -- "Method Call" --> Proxy
    Proxy -- "invoke()" --> Handler
    Handler -- "chat(ChatRequest)" --> Model
    Model -- "FinishReason.TOOL_EXECUTION" --> Loop
    Loop -- "execute()" --> TS
    TS -- "Reflection Invoke" --> ToolMethod["Java @Tool Method"]
    ToolMethod -- "Result" --> TS
    TS -- "ToolExecutionResultMessage" --> Loop
    Loop -- "chat(ChatRequest with results)" --> Model
    Model -- "Final AiMessage" --> UI
```
**Sources**: [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentInvocationHandler.java:30-100](), [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:138-148]()

---

## Key Terms Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AI Service** | High-level API for interacting with LLMs via Java interfaces. | `AiServices` [docs/docs/get-started.md:35]() |
| **Chat Memory** | Interface for storing and retrieving conversation history. | `ChatMemory` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:105]() |
| **Memory ID** | Annotation to identify unique users or sessions for chat memory isolation. | `@MemoryId` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentUtil.java:29]() |
| **Token Stream** | A handle for processing streaming LLM responses (token-by-token). | `TokenStream` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentUtil.java:30]() |
| **Streaming Handler** | Callback handler for asynchronous token delivery. | `StreamingChatResponseHandler` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:43]() |
| **Structured Prompt** | Annotation-based way to define prompts as Java objects (POJOs). | (Not explicitly defined as `@StructuredPrompt` in provided files, but implied by structured output capabilities) |
| **Tool Provider** | Interface for dynamically providing tools to an AI Service at runtime. | `ToolProvider` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:54]() |
| **Result** | A wrapper class that provides the LLM output along with metadata like `TokenUsage`. | `ResultWithAgenticScope` [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/ResultWithAgenticScope.java:10]() |

**Sources**: [docs/docs/get-started.md:35](), [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/agent/AgentBuilder.java:43-105](), [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/internal/AgentUtil.java:29-30](), [langchain4j-agentic/src/main/java/dev/langchain4j/agentic/scope/ResultWithAgenticScope.java:10]()