<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.vscode · page 3 Core Components · fetched 2026-11-18 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application.ts](src/application.ts)

</details>



This page provides an overview of the major runtime components that make up the `llama.vscode` extension. Each component has a dedicated child page with detailed documentation. For the overall architectural design, see page 2. The components are grouped into the following child pages:

| Page | Title | Components Covered |
|------|-------|-------------------|
| [Application and Architect](#3.1) | Application and Architect | `Application`, `Architect` |
| [LlamaServer](#3.2) | LlamaServer | `LlamaServer` |
| [Completion System](#3.3) | Completion System | `Completion`, `LRUCache` |
| [Context Management](#3.4) | Context Management | `ExtraContext`, `ChatContext` |
| [Menu System](#3.5) | Menu System | `Menu` |
| [Chat and Text Editing](#3.6) | Chat and Text Editing | `ChatWithAi`, `TextEditor`, `FileEditor`, `Git`, `ChatService` |
| [Llama Agent](#3.7) | Llama Agent | `LlamaAgent` |
| [Tools System](#3.8) | Tools System | `Tools` |
| [Hooks, Scripts and Agent Commands](#3.9) | Hooks, Scripts and Agent Commands | `Hooks`, `DslInterpreter`, `DslCommands`, `AgentCommandService` |
| [Telegram Bot Integration](#3.10) | Telegram Bot Integration | `TelegramBot` |
| [Services Layer](#3.11) | Services Layer | `ModelService`, `EnvService`, `AgentService`, `ApiKeyService`, Model Strategies |

Sources: [src/application.ts:41-131]()

## Component Overview

The `Application` class in `src/application.ts` is a singleton that owns and instantiates every runtime component [src/application.ts:41-131](). All inter-component communication goes through the shared `Application` reference. The `Architect` class in `src/architect.ts` registers VS Code commands, providers, and event listeners on behalf of `Application`.

**All components owned by `Application`:**

| Field | Class | Source File | Child Page |
|-------|-------|-------------|------------|
| `configuration` | `Configuration` | `src/configuration.ts` | 3.1 |
| `llamaServer` | `LlamaServer` | `src/llama-server.ts` | 3.2 |
| `lruResultCache` | `LRUCache` | `src/lru-cache.ts` | 3.3 |
| `completion` | `Completion` | `src/completion.ts` | 3.3 |
| `extraContext` | `ExtraContext` | `src/extra-context.ts` | 3.4 |
| `chatContext` | `ChatContext` | `src/chat-context.ts` | 3.4 |
| `menu` | `Menu` | `src/menu.ts` | 3.5 |
| `askAi` | `ChatWithAi` | `src/chat-with-ai.ts` | 3.6 |
| `textEditor` | `TextEditor` | `src/text-editor.ts` | 3.6 |
| `fileEditor` | `FileEditor` | `src/file-editor.ts` | 3.6 |
| `git` | `Git` | `src/git.ts` | 3.6 |
| `llamaAgent` | `LlamaAgent` | `src/llama-agent.ts` | 3.7 |
| `tools` | `Tools` | `src/tools.ts` | 3.8 |
| `hooks` | `Hooks` | `src/hooks.ts` | 3.9 |
| `dslInterpreter` | `DslInterpreter` | `src/dsl-interpreter.ts` | 3.9 |
| `dslCommands` | `DslCommands` | `src/dsl-commands.ts` | 3.9 |
| `agentCommandService` | `AgentCommandService` | `src/services/agent-command-service.ts` | 3.9 |
| `telegramBot` | `TelegramBot` | `src/telegram-bot.ts` | 3.10 |
| `architect` | `Architect` | `src/architect.ts` | 3.1 |
| `statusbar` | `Statusbar` | `src/statusbar.ts` | — |
| `logger` | `Logger` | `src/logger.ts` | — |
| `persistence` | `Persistence` | `src/persistence.ts` | — |
| `prompts` | `Prompts` | `src/prompts.ts` | — |
| `llamaWebviewProvider` | `LlamaWebviewProvider` | `src/llama-webview-provider.ts` | 5.1 |
| `modelService` | `ModelService` | `src/services/model-service.ts` | 3.11 |
| `envService` | `EnvService` | `src/services/env-service.ts` | 3.11 |
| `agentService` | `AgentService` | `src/services/agent-service.ts` | 3.11 |
| `chatService` | `ChatService` | `src/services/chat-service.ts` | 3.6 |
| `apiKeyService` | `ApiKeyService` | `src/services/api-key-service.ts` | 3.11 |
| `hfModelStrategy` | `HfModelStrategy` | `src/services/hf-model-strategy.ts` | 3.11 |
| `localModelStrategy` | `LocalModelStrategy` | `src/services/local-model-strategy.ts` | 3.11 |
| `externalModelStrategy` | `ExternalModelStrategy` | `src/services/external-model-strategy.ts` | 3.11 |
| `openAiCompModelStrategy` | `OpenAiCompModelStrategy` | `src/services/openai-comp-model-strategy.ts` | 3.11 |

Sources: [src/application.ts:41-131]()

**`Application` class diagram (core fields and code entities):**

```mermaid
classDiagram
class Application {
    +configuration: Configuration
    +llamaServer: LlamaServer
    +lruResultCache: LRUCache
    +architect: Architect
    +completion: Completion
    +extraContext: ExtraContext
    +chatContext: ChatContext
    +menu: Menu
    +askAi: ChatWithAi
    +textEditor: TextEditor
    +fileEditor: FileEditor
    +git: Git
    +tools: Tools
    +llamaAgent: LlamaAgent
    +hooks: Hooks
    +dslInterpreter: DslInterpreter
    +telegramBot: TelegramBot
    +modelService: ModelService
    +envService: EnvService
    +getInstance(context) Application
    +getModel(modelType) LlmModel
}
Application --> LlamaServer
Application --> Completion
Application --> ExtraContext
Application --> ChatContext
Application --> LlamaAgent
Application --> Tools
Application --> Hooks
Application --> TelegramBot
Application --> ModelService
Application --> EnvService
```

Sources: [src/application.ts:41-157]()

## Component Hierarchy and Dependencies

`Application` is the central hub. `Architect` holds a reference to `Application` and wires the extension into VS Code by registering commands and event handlers on its behalf.

**Component grouping by function:**

```mermaid
graph TD
    subgraph "VSCodeIntegration"
        VSCode["VS Code API"]
        Architect["Architect"]
        LlamaWebviewProvider["LlamaWebviewProvider"]
    end

    subgraph "ApplicationCore"
        Application["Application"]
        Configuration["Configuration"]
        Persistence["Persistence"]
        Logger["Logger"]
    end

    subgraph "LLMCommunication"
        LlamaServer["LlamaServer"]
        ModelService["ModelService"]
        EnvService["EnvService"]
    end

    subgraph "CompletionPipeline"
        Completion["Completion"]
        LRUCache["LRUCache"]
        ExtraContext["ExtraContext"]
    end

    subgraph "ChatAndEditing"
        ChatWithAi["ChatWithAi"]
        ChatContext["ChatContext"]
        TextEditor["TextEditor"]
        FileEditor["FileEditor"]
        Git["Git"]
    end

    subgraph "AgentSystem"
        LlamaAgent["LlamaAgent"]
        Tools["Tools"]
        AgentService["AgentService"]
        Hooks["Hooks"]
        DslInterpreter["DslInterpreter"]
        TelegramBot["TelegramBot"]
    end

    VSCode --> Architect
    Architect --> Application
    Application --> Configuration
    Application --> LlamaServer
    Application --> Completion
    Application --> ExtraContext
    Application --> ChatContext
    Application --> ChatWithAi
    Application --> LlamaAgent
    Application --> Tools
    Application --> Hooks
    Application --> DslInterpreter
    Application --> TelegramBot
    Application --> LlamaWebviewProvider
    Application --> ModelService
    Application --> EnvService
    Application --> AgentService
    Completion --> LRUCache
    Completion --> ExtraContext
    ChatWithAi --> ChatContext
    LlamaAgent --> Tools
```

Sources: [src/application.ts:41-131]()

## Component Descriptions

### Application and Architect (page 3.1)

`Application` is a singleton (via `getInstance`) that constructs and owns all runtime components [src/application.ts:41-138](). Components do not instantiate each other — they access siblings through the shared `Application` reference passed at construction time. `Architect` holds a reference to `Application` and is responsible for wiring the extension into VS Code, registering commands, providers, and event handlers.

For details, see [Application and Architect](#3.1).

Sources: [src/application.ts:41-138]()

### LlamaServer (page 3.2)

`LlamaServer` is the HTTP client that communicates with llama.cpp server processes and OpenAI-compatible endpoints. It provides model interaction methods used across the extension: FIM completion, chat, embeddings, and agent/tools streaming, alongside token budgeting, thought stripping, and terminal process management.

For details, see [LlamaServer](#3.2).

Sources: [src/application.ts:46]()

### Completion System (page 3.3)

`Completion` implements the VS Code inline suggestion logic. It serializes requests, checks a multi-level LRU cache (`LRUCache`), and falls back to calling `LlamaServer` for new FIM completions.

For details, see [Completion System](#3.3).

Sources: [src/application.ts:47](), [src/application.ts:51]()

### Context Management (page 3.4)

`ExtraContext` maintains a ring buffer of code chunks extracted from open files and cursor positions. `ChatContext` provides a RAG (retrieval-augmented generation) pipeline for chat and agent queries, indexing workspace files and filtering with BM25.

For details, see [Context Management](#3.4).

Sources: [src/application.ts:45](), [src/application.ts:56]()

### Menu System (page 3.5)

`Menu` implements the VS Code Quick Pick interface structure (Actions, Entities, Maintenance, Help, Training), providing dynamic item generation and dispatching commands to underlying services.

For details, see [Menu System](#3.5).

Sources: [src/application.ts:50]()

### Chat and Text Editing (page 3.6)

Handles `ChatWithAi` webview chat panels, `TextEditor` inline AI editing with diff views, `FileEditor` bulk multi-file editing, and `Git` AI commit messages.

For details, see [Chat and Text Editing](#3.6).

Sources: [src/application.ts:53](), [src/application.ts:54](), [src/application.ts:55](), [src/application.ts:58]()

### Llama Agent (page 3.7)

`LlamaAgent` implements a bounded tool-calling loop, message history summarization, context file/image attachments, auto-memory, subagents, and todo planning with abort control.

For details, see [Llama Agent](#3.7).

Sources: [src/application.ts:60]()

### Tools System (page 3.8)

`Tools` manages all built-in agent tools, a permission gate model for destructive file or terminal operations, custom eval tools, `delegate_task` subagents, and VS Code Language Model/MCP tool integration.

For details, see [Tools System](#3.8).

Sources: [src/application.ts:59]()

### Hooks, Scripts and Agent Commands (page 3.9)

`Hooks` manages event hooks (`preToolUse`, `postToolUse`, `userPromptSubmit`, `stop`), `DslInterpreter` and `DslCommands` execute the `.lvs` script DSL, and `AgentCommandService` handles prompt/script commands.

For details, see [Hooks, Scripts and Agent Commands](#3.9).

Sources: [src/application.ts:36](), [src/application.ts:37](), [src/application.ts:39](), [src/application.ts:70]()

### Telegram Bot Integration (page 3.10)

`TelegramBot` provides remote control integration via Telegram, authorizing users by ID, handling slash commands, remote agent prompting, and confirmation workflows.

For details, see [Telegram Bot Integration](#3.10).

Sources: [src/application.ts:35]()

### Services Layer (page 3.11)

Coordinates backend services including `EnvService`, `ModelService`, `AgentService`, `ChatService`, `ApiKeyService`, and the various model strategies (`LocalModelStrategy`, `HfModelStrategy`, `ExternalModelStrategy`, `OpenAiCompModelStrategy`).

For details, see [Services Layer](#3.11).

Sources: [src/application.ts:21-32](), [src/application.ts:63-72]()

## FIM Completion Data Flow

This sequence traces a single keypress-to-suggestion cycle through the code entities involved:

```mermaid
sequenceDiagram
    participant VSCode as "VS Code Editor"
    participant Architect as "Architect"
    participant Completion as "Completion"
    participant ExtraContext as "ExtraContext"
    participant LRUCache as "LRUCache"
    participant LlamaServer as "LlamaServer"

    VSCode->>Architect: "User triggers completion"
    Architect->>ExtraContext: "pickChunkAroundCursor()"
    ExtraContext-->>Architect: "Updated Context"
    Architect->>Completion: "getCompletionItems()"
    Completion->>LRUCache: "check cache key"
    alt "Cache hit"
        LRUCache-->>Completion: "cached completion"
    else "Cache miss"
        Completion->>LlamaServer: "fim()"
        LlamaServer-->>Completion: "completion text"
        Completion->>LRUCache: "store result"
    end
    Completion-->>VSCode: "Display Suggestion"
```

Sources: [src/application.ts:46](), [src/application.ts:47](), [src/application.ts:51]()

## Component Initialization Order

The `Application` constructor instantiates all components in a fixed order [src/application.ts:92-131](). Model strategies must be initialized prior to `ModelService`.

```mermaid
flowchart TD
    A["Application.constructor(context)"] --> B["new Configuration()"]
    B --> C["new LlamaServer(this)"]
    C --> D["new ExtraContext(this)"]
    D --> E["new LRUCache(max_cache_keys)"]
    E --> F["new Architect(this)"]
    F --> G["new Statusbar / Menu / Completion / Logger / ChatWithAi / TextEditor / FileEditor / ChatContext / Prompts / Git / Tools / LlamaAgent / LlamaWebviewProvider / Persistence"]
    G --> H["new HfModelStrategy / LocalModelStrategy / ExternalModelStrategy / OpenAiCompModelStrategy"]
    H --> I["new ModelService(this)"]
    I --> J["new EnvService / AgentService / AgentCommandService / ChatService / ApiKeyService / TelegramBot / DslInterpreter / Hooks"]
```

Sources: [src/application.ts:92-131]()

---

