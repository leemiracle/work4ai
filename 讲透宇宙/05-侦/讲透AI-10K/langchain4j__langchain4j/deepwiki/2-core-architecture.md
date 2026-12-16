<!-- source: DeepWiki mcp.deepwiki.com · repo langchain4j/langchain4j · page 2 Core Architecture · fetched 2026-11-19 -->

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

