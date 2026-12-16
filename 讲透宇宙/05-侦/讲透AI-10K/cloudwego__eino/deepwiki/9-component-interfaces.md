<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwego/eino · page 9 Component Interfaces · fetched 2026-11-19 -->

# Component Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/model/option.go](components/model/option.go)
- [components/model/option_test.go](components/model/option_test.go)

</details>



This page provides a high-level overview of the standard component interfaces defined in Eino for LLM building blocks. Eino defines standard contracts for components such as chat models, vector embedders, retrievers, indexers, document transformers, prompts, and tools. These interfaces ensure that distinct provider implementations can be swapped seamlessly within graphs and agents while benefiting from automatic streaming, callback instrumentation, and type-safe composition.

## Overview of Component Types

Eino categorizes components into distinct functional roles, identified by the `Component` string enumeration [components/types.go:64-83](). 

| Component Type | Role | Key Interface |
|:---|:---|:---|
| **ChatModel** | Interacts with LLMs for text generation and tool calling. | `model.BaseChatModel` |
| **Embedding** | Converts text into vector representations. | `embedding.Embedder` |
| **Retriever** | Fetches relevant documents based on a query. | `retriever.Retriever` |
| **Indexer** | Stores documents in a vector database or search engine. | `indexer.Indexer` |
| **Loader** | Reads raw content from external sources. | `document.Loader` |
| **Transformer** | Processes, splits, or filters documents. | `document.Transformer` |
| **Tool** | Executable functions that LLMs can invoke. | `tool.BaseTool` |

### Metadata and Control Interfaces

In addition to core execution signatures, components can implement control interfaces:
*   **Typer**: Provides a human-readable identifier name (e.g., "OpenAI") used by DevOps tools and visualizers. The full display name resolves to `{GetType()}{ComponentKind}` [components/types.go:29-31]().
*   **Checker**: Allows a component to declare that it handles its own callback triggers, bypassing the framework's automatic wrappers [components/types.go:50-52]().

### Mapping Natural Language Concepts to Code Entities (Part 1)

The following diagram associates high-level cognitive concepts with their underlying Eino code entities.

**Core Interface Mapping Diagram**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""TheBrain(LLM)""]
        B[""TheMemory(KnowledgeBase)""]
        C[""TheSenses(DataIngestion)""]
    end

    subgraph "CodeEntitySpace"
        A --> ChatModel[""model.BaseChatModel""]
        A --> ToolCalling[""model.ToolCallingChatModel""]
        
        B --> Retriever[""retriever.Retriever""]
        B --> Indexer[""indexer.Indexer""]
        B --> Embedder[""embedding.Embedder""]
        
        C --> Loader[""document.Loader""]
        C --> Transformer[""document.Transformer""]
    end
```
Sources: [components/types.go:64-83](), [components/document/interface.go:43-45](), [components/document/interface.go:53-55]()

---

## ChatModel and Embedding Interfaces

The `ChatModel` is the foundational component for text generation, supporting both single/batch generation and streaming, alongside tool-calling extensions. Eino uses a robust `Option` pattern that supports both common options (`Temperature`, `MaxTokens`, `TopP`, `Tools`) and implementation-specific options [components/model/option.go:22-58]().

*   **Options & Composability**: Options are immutable and composable [components/model/option.go:60-68](), allowing callers to mix standard parameters (via `GetCommonOptions`) with provider-specific parameters (via `WrapImplSpecificOptFn`) [components/model/option.go:176-200]().
*   **Embeddings**: The `Embedder` interface vectorizes texts to maintain compatibility between storage indexers and query retrievers.

For detailed interface definitions, model variants, and option propagation flows, see [ChatModel and Embedding Interfaces](#9.1).

Sources: [components/model/option.go:22-200]()

---

## Retriever, Indexer, and Document Interfaces

The RAG (Retrieval-Augmented Generation) subsystem defines how raw data sources are ingested, parsed, transformed into chunks, indexed, and retrieved.

### Document Processing Pipeline

The following flow illustrates how documents move through loaders, transformers, and indexers:

**Document Pipeline Diagram**
```mermaid
graph LR
    Source[""document.Source""] --> Loader[""document.Loader.Load()""]
    Loader --> Docs[""[]schema.Document""]
    Docs --> Transformer[""document.Transformer.Transform()""]
    Transformer --> FinalDocs[""[]schema.Document""]
    FinalDocs --> Indexer[""indexer.Indexer.Store()""]
    
    Query[""string""] --> Retriever[""retriever.Retriever.Retrieve()""]
    Retriever --> Docs
```
Sources: [components/document/interface.go:27-29](), [components/document/interface.go:43-45](), [components/document/interface.go:53-55](), [components/indexer/interface.go:38-41]()

*   **Loader & Transformer**: `Loader` fetches raw source bytes or streams [components/document/interface.go:27-45](), while `Transformer` chunks or enriches the resulting documents [components/document/interface.go:53-55]().
*   **Indexer & Retriever**: `Indexer` persists documents to vector stores, and `Retriever` queries them using options like `TopK` and `ScoreThreshold` [components/retriever/option.go:27-37]().

For details on the RAG component ecosystem, schema designs, and utility flows, see [Retriever, Indexer, and Document Interfaces](#9.2).

Sources: [components/document/interface.go:27-55](), [components/indexer/interface.go:38-41](), [components/retriever/option.go:27-37]()

---

## Prompt and ChatTemplate Components

Prompts and chat templates bridge raw user inputs and structured message lists for chat models. They render parameterized templates into concrete `schema.Message` sequences with variable substitution.

### Mapping Prompt Concepts to Code Entities

**Prompt Interface Mapping Diagram**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""TemplateString""]
        B[""ConversationHistory""]
    end

    subgraph "CodeEntitySpace"
        A --> ChatTemplate[""prompt.ChatTemplate""]
        B --> AgenticChatTemplate[""prompt.AgenticChatTemplate""]
        B --> FromMessages[""prompt.FromMessages""]
    end
```
Sources: [components/prompt/interface.go]()

*   **ChatTemplate**: Provides string or structured template rendering (supporting Go templates, FString, or Jinja2 formats).
*   **Integration**: Templates compile directly into execution graphs as functional nodes, mapping map-based variables to strongly typed message collections.

For details on template interfaces, rendering options, and callback behaviors, see [Prompt and ChatTemplate Components](#9.3).

Sources: [components/prompt/interface.go]()

---
**Sources:**
* [components/types.go:1-84]()
* [components/document/interface.go:27-55]()
* [components/model/option.go:22-200]()
* [components/indexer/interface.go:38-41]()
* [components/retriever/option.go:27-37]()
* [components/prompt/interface.go]()

---

