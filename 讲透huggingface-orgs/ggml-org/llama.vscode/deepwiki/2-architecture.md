<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.vscode · page 2 Architecture · fetched 2026-11-18 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application.ts](src/application.ts)
- [src/architect.ts](src/architect.ts)
- [src/extension.ts](src/extension.ts)

</details>



This page provides a high-level description of the llama.vscode extension architecture, detailing major subsystems, design patterns (singleton, service locator, strategy), and how the TypeScript extension host relates to the React webview UI. 

As a parent page, this document outlines the big picture and links to child pages for deep technical dives into [Component Hierarchy](#2.1), [Extension Lifecycle](#2.2), and [Data Flow](#2.3).

## System Overview

The extension is structured around a central `Application` singleton [src/application.ts:41-138]() that acts as a **Service Locator**, wiring together specialized modules for LLM inference, vector retrieval, agent loops, and UI integration. The `Architect` class [src/architect.ts:13-54]() bridges these backend services with the VS Code extension host by registering commands, event listeners, and providers.

```mermaid
graph TD
    subgraph "ExtensionHost [src/extension.ts]"
        App["Application [src/application.ts]"]
        Arch["Architect [src/architect.ts]"]
        Server["LlamaServer [src/llama-server.ts]"]
        Comp["Completion [src/completion.ts]"]
        Agent["LlamaAgent [src/llama-agent.ts]"]
        Context["ChatContext [src/chat-context.ts]"]
        ModelService["ModelService [src/services/model-service.ts]"]
    end

    subgraph "WebviewUI [src/llama-webview-provider.ts]"
        Provider["LlamaWebviewProvider"]
        ReactApp["React App (Sidebar)"]
    end

    subgraph "ExternalRuntime"
        CPP["llama.cpp / API Endpoints"]
    end

    VSCodeAPI["VS Code API"] <--> Arch
    Arch --> App
    App --> Provider
    Provider <--> ReactApp
    App --> Server
    Server <--> CPP
    App --> ModelService
    App --> Comp
    App --> Agent
    App --> Context
```

*System Architecture and Code Entity Mapping*

Sources: [src/application.ts:41-138](), [src/architect.ts:13-54](), [src/extension.ts:1-50]()

## Architectural Design Patterns

### Singleton and Service Locator
The `Application` class [src/application.ts:41-138]() serves as the single source of truth for runtime services. It is instantiated once via `getInstance()` [src/application.ts:133-138]() and initializes all subsystem controllers. Subsystems utilize the Service Locator pattern by receiving the `Application` reference (`app`) in their constructors, allowing them to interoperate seamlessly without circular dependency issues.

### Strategy Pattern
Model interactions across different backends (local binaries, remote APIs, HuggingFace) are decoupled using the Strategy pattern managed by `ModelService` [src/services/model-service.ts]() and associated strategy implementations:
*   `HfModelStrategy` [src/services/hf-model-strategy.ts]()
*   `LocalModelStrategy` [src/services/local-model-strategy.ts]()
*   `ExternalModelStrategy` [src/services/external-model-strategy.ts]()
*   `OpenAiCompModelStrategy` [src/services/openai-comp-model-strategy.ts]()

### Facade (Architect)
The `Architect` class [src/architect.ts:13-54]() abstracts away the boilerplate of the VS Code API. It coordinates extension activation, configuration change listeners, text editor hooks, and command registrations, keeping the `Application` class focused on domain logic.

Sources: [src/application.ts:92-131](), [src/architect.ts:13-54]()

## Subsystem Relationships

### Backend vs. Webview UI
Extension logic is partitioned between the Node.js **Extension Host** and the **React Webview UI**. Heavy computational tasks—such as workspace file indexing (`ChatContext`), managing `llama.cpp` child processes (`LlamaServer`), and running autonomous agent loops (`LlamaAgent`)—execute in the extension host. The React UI communicates with the backend via a asynchronous `postMessage` protocol hosted by `LlamaWebviewProvider`.

### Data and Model State
The extension partitions LLM tasks into four distinct model roles: `Completion`, `Chat`, `Embeddings`, and `Tools` [src/application.ts:140-157](). The active environment configuration determines which underlying strategy services supply these roles.

```mermaid
classDiagram
    class Application {
        +selectedComplModel: LlmModel
        +selectedChatModel: LlmModel
        +selectedEmbeddingsModel: LlmModel
        +selectedToolsModel: LlmModel
        +getModel(modelType) LlmModel
    }
    class ModelService {
        +app: Application
    }
    class HfModelStrategy {
        +app: Application
    }
    class LocalModelStrategy {
        +app: Application
    }
    class ExternalModelStrategy {
        +app: Application
    }
    class OpenAiCompModelStrategy {
        +app: Application
    }

    Application --> ModelService : delegates to
    ModelService --> HfModelStrategy : uses
    ModelService --> LocalModelStrategy : uses
    ModelService --> ExternalModelStrategy : uses
    ModelService --> OpenAiCompModelStrategy : uses
```

*Model Role Management and Strategy Pattern Architecture*

Sources: [src/application.ts:63-67](), [src/application.ts:140-157]()

## Key Sub-Topics

### Component Hierarchy
The `Application` singleton owns a broad service tree wired into VS Code extension points by `Architect`. For details on how components relate and communicate, see [Component Hierarchy](#2.1).

### Extension Lifecycle
Extension activation initializes workspace indexing, settings migration, server restoration, and command subscriptions, while deactivation ensures all subprocesses are safely terminated. For details, see [Extension Lifecycle](#2.2).

### Data Flow
Trace data paths through key operational workflows including Fill-In-the-Middle (FIM) inline completions, RAG-augmented chat, and multi-step agent tool calling. For details, see [Data Flow](#2.3).

## Core Service Map

| Component Class | Source File | Core Responsibility |
|-----------------|-------------|---------------------|
| `LlamaServer` | [src/llama-server.ts]() | Manages `llama.cpp` server processes, HTTP endpoints, and streaming connections. |
| `Completion` | [src/completion.ts]() | Coordinates FIM inline suggestions, caching, and debounce logic. |
| `LlamaAgent` | [src/llama-agent.ts]() | Executes multi-step ReAct agent loops, tool dispatch, and prompt safety. |
| `ChatContext` | [src/chat-context.ts]() | Handles RAG storage, file indexing, BM25 filtering, and context chunking. |
| `Persistence` | [src/persistence.ts]() | Manages workspace and global Memento state storage. |

Sources: [src/application.ts:41-80]()

---

