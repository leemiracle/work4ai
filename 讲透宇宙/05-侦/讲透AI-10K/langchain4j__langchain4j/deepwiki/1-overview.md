<!-- source: DeepWiki mcp.deepwiki.com · repo langchain4j/langchain4j · page 1 Overview · fetched 2026-11-19 -->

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

