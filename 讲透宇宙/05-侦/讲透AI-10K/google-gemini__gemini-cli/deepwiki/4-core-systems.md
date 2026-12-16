<!-- source: DeepWiki mcp.deepwiki.com · repo google-gemini/gemini-cli · page 4 Core Systems · fetched 2026-11-19 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/settings.md](docs/cli/settings.md)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [packages/cli/src/config/config.test.ts](packages/cli/src/config/config.test.ts)
- [packages/cli/src/config/config.ts](packages/cli/src/config/config.ts)
- [packages/cli/src/config/settings.test.ts](packages/cli/src/config/settings.test.ts)
- [packages/cli/src/config/settings.ts](packages/cli/src/config/settings.ts)
- [packages/cli/src/config/settingsSchema.test.ts](packages/cli/src/config/settingsSchema.test.ts)
- [packages/cli/src/config/settingsSchema.ts](packages/cli/src/config/settingsSchema.ts)
- [packages/cli/src/gemini.test.tsx](packages/cli/src/gemini.test.tsx)
- [packages/cli/src/gemini.tsx](packages/cli/src/gemini.tsx)
- [packages/cli/src/ui/App.test.tsx](packages/cli/src/ui/App.test.tsx)
- [packages/cli/src/ui/App.tsx](packages/cli/src/ui/App.tsx)
- [packages/core/src/config/config.test.ts](packages/core/src/config/config.test.ts)
- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [schemas/settings.schema.json](schemas/settings.schema.json)

</details>



This document provides a high-level technical overview of the fundamental systems that power the Gemini CLI application. These core systems form the architectural foundation for startup, configuration, API communication, streaming, tool orchestration, state management, and context processing.

**Scope**: This page introduces the central architectural subsystems. For deep technical details, see the child pages listed below. For the broader architecture context, see [Architecture Overview](#1.1).

**Child Pages**:
- [Application Lifecycle and Initialization](#4.1) — Document the `main()` entry point, startup sequence, `Config` initialization, service bootstrap, and mode selection.
- [Configuration System](#4.2) — Explain the `Config` class architecture, `ConfigParameters`, service locator pattern, and dependency injection.
- [Settings Management](#4.3) — Document `LoadedSettings`, hierarchical merging strategy, merge types (`REPLACE`, `CONCAT`, `UNION`), and remote admin settings.
- [Gemini API Client Architecture](#4.4) — Explain `GeminiClient` class, `ContentGenerator`, authentication flows, model initialization, API interaction patterns, and the local `LiteRT-LM` client.
- [Streaming and Turn Processing](#4.5) — Document `GeminiChat`, Turn processing, event stream parsing, retry logic, loop detection, and the AgentSession protocol wrapper.
- [Tool System Architecture](#4.6) — Explain `Tool` interface, `DeclarativeTool`, `ToolInvocation`, `ToolRegistry`, tool declaration sets, and tool discovery from multiple sources.
- [Tool Execution Pipeline](#4.7) — Document `CoreToolScheduler`, tool call lifecycle, state machine, queueing, execution, confirmation bus, and result handling.
- [UI State Management](#4.8) — Explain `AppContainer`, React context providers (`UIState`, `UIActions`), hook ecosystem, layouts, themes, and state update flow.
- [Input Handling and Text Buffer](#4.9) — Document `InputPrompt` component, `TextBuffer`, Vim mode, paste placeholders, completions, mouse interaction, and visual layout.
- [Command Processing System](#4.10) — Explain slash command processing, `CommandService`, conflict resolution, file-based commands, and prompt processors.
- [History and Message Display](#4.11) — Document `HistoryItem` types, `HistoryItemDisplay`, `ToolGroupMessage`, `ToolMessage`, markdown rendering, and conversation rendering.
- [Chat Compression and Context Management](#4.12) — Explain chat history compression, graph-based `ContextManager` pipeline, token counting, `GEMINI.md` context files, JIT context discovery, and the memory system.
- [System Prompt Generation](#4.13) — Document `PromptProvider`, `SystemPromptOptions`, prompt snippets, hierarchical memory, and modern vs legacy prompts.

---

## 4.1 Application Lifecycle and Initialization

The application lifecycle begins at the main CLI entry point [packages/cli/src/gemini.tsx:1-83](), where command-line arguments are parsed [packages/cli/src/config/config.ts:161-220](), settings are loaded hierarchically [packages/cli/src/config/settings.ts:210-250](), and the runtime environment is set up. This stage establishes signal handlers, checks workspace trust, and instantiates core services before routing execution into either interactive UI mode [packages/cli/src/ui/App.tsx:16-38]() or non-interactive headless mode.

For details, see [Application Lifecycle and Initialization](#4.1).

Sources: [packages/cli/src/gemini.tsx:1-83](), [packages/cli/src/config/config.ts:161-220](), [packages/cli/src/config/settings.ts:210-250](), [packages/cli/src/ui/App.tsx:16-38]()

---

## 4.2 Configuration System

The configuration system centers around the `Config` class [packages/core/src/config/config.ts:184-214](), which functions as a service locator and dependency injection container for the application. It aggregates initialization parameters (`ConfigParameters`) [packages/core/src/config/config.ts:17-18], sets up foundational components like the `MessageBus` [packages/core/src/config/config.ts:150]() and `PolicyEngine` [packages/core/src/config/config.ts:152](), and boots registries for tools, prompts, resources, and hooks.

Title: "Core System Initialization and Service Locator"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLIArgs["CLIArguments"]
        SettingsFiles["SettingsFiles"]
    end

    subgraph "CodeEntitySpace"
        ParseArgs["parseArguments() packages/cli/src/config/config.ts"]
        LoadSettings["loadSettings() packages/cli/src/config/settings.ts"]
        ConfigCtor["Config packages/core/src/config/config.ts"]
        ConfigInit["Config.initialize() packages/core/src/config/config.ts"]
        ToolRegistry["ToolRegistry packages/core/src/tools/tool-registry.ts"]
        GeminiClient["GeminiClient packages/core/src/core/client.ts"]
    end

    CLIArgs --> ParseArgs
    SettingsFiles --> LoadSettings
    ParseArgs --> ConfigCtor
    LoadSettings --> ConfigCtor
    ConfigCtor --> ConfigInit
    ConfigInit --> ToolRegistry
    ConfigInit --> GeminiClient
```

For details, see [Configuration System](#4.2).

Sources: [packages/core/src/config/config.ts:17-214](), [packages/cli/src/config/config.ts:161-220](), [packages/cli/src/config/settings.ts:210-250]()

---

## 4.3 Settings Management

Settings management handles loading, validating, and merging persistent configurations across multiple hierarchical scopes: System Defaults, User Settings, Project Settings, and System-Wide Overrides [docs/reference/configuration.md:7-22](). The settings loader resolves environment variables (`$VAR`, `${VAR:-default}`) [docs/reference/configuration.md:63-72]() and applies specific merge strategies (`REPLACE`, `CONCAT`, `UNION`, `SHALLOW_MERGE`) [packages/cli/src/config/settingsSchema.ts:90-99]() defined in the canonical settings schema [packages/cli/src/config/settingsSchema.ts:159-231]().

For details, see [Settings Management](#4.3).

Sources: [docs/reference/configuration.md:7-72](), [packages/cli/src/config/settingsSchema.ts:90-231](), [packages/cli/src/config/settings.ts:210-250]()

---

## 4.4 Gemini API Client Architecture

Communication with Gemini models is governed by the `GeminiClient` class [packages/core/src/core/client.ts:93-129]() and the underlying `ContentGenerator` abstraction [packages/core/src/core/contentGenerator.ts:22-27](). This subsystem manages authentication flows (Google login, API key, Vertex AI), model initialization, fallback routing, and integration with the local on-device `LocalLiteRtLmClient` [packages/core/src/config/config.ts:61]().

For details, see [Gemini API Client Architecture](#4.4).

Sources: [packages/core/src/core/client.ts:93-129](), [packages/core/src/core/contentGenerator.ts:22-27](), [packages/core/src/config/config.ts:61]()

---

## 4.5 Streaming and Turn Processing

The streaming and turn processing pipeline manages live responses from the model via `GeminiChat` and individual `Turn` instances [packages/core/src/index.ts:41-45](). It parses incremental event streams, handles retry logic and loop detection, and exposes an `AgentSession` protocol wrapper to coordinate model reasoning cycles with asynchronous event delivery.

For details, see [Streaming and Turn Processing](#4.5).

Sources: [packages/core/src/index.ts:41-45]()

---

## 4.6 Tool System Architecture

The tool system provides a extensible framework via the `Tool` and `DeclarativeTool` interfaces, managed centrally through the `ToolRegistry` [packages/core/src/config/config.ts:31](). It supports tool discovery from built-in modules, workspace scripts, and Model Context Protocol (MCP) servers, constructing dynamic tool declaration sets for model requests.

Title: "Tool Discovery and Registry Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        BuiltInTools["BuiltInToolDefinitions"]
        McpServers["MCPServerPlugins"]
    end

    subgraph "CodeEntitySpace"
        ToolRegistry["ToolRegistry packages/core/src/tools/tool-registry.ts"]
        DeclarativeTool["DeclarativeTool packages/core/src/tools/tools.ts"]
        McpClientManager["McpClientManager packages/core/src/tools/mcp-client-manager.ts"]
        Config["Config packages/core/src/config/config.ts"]
    end

    BuiltInTools --> ToolRegistry
    McpServers --> McpClientManager
    McpClientManager --> ToolRegistry
    ToolRegistry --> DeclarativeTool
    Config --> ToolRegistry
```

For details, see [Tool System Architecture](#4.6).

Sources: [packages/core/src/config/config.ts:31](), [packages/core/src/tools/tools.ts:1-182]()

---

## 4.7 Tool Execution Pipeline

Tool execution is orchestrated by the `CoreToolScheduler`, which manages the state machine and queueing of tool calls [packages/core/src/index.ts:47-50](). It coordinates with the `MessageBus` [packages/core/src/confirmation-bus/message-bus.ts:1-26]() for user confirmations under configured approval policies before invoking tool implementations and processing their results.

For details, see [Tool Execution Pipeline](#4.7).

Sources: [packages/core/src/index.ts:47-50](), [packages/core/src/confirmation-bus/message-bus.ts:1-26]()

---

## 4.8 UI State Management

The interactive terminal user interface is built on Ink and React, anchored by `AppContainer` and managed via context providers such as `UIStateContext` and `UIActionsContext` [packages/cli/src/ui/App.tsx:7-38](). The hook ecosystem coordinates layout rendering, theme switching, and state updates driven by core events.

For details, see [UI State Management](#4.8).

Sources: [packages/cli/src/ui/App.tsx:7-38]()

---

## 4.9 Input Handling and Text Buffer

The input subsystem manages user keystrokes through the `InputPrompt` component and internal `TextBuffer` utilities. It supports Vim keybinding modes, paste placeholder management, tab completions, mouse interaction, and visual layout rendering for multi-line terminal entry.

For details, see [Input Handling and Text Buffer](#4.9).

Sources: [packages/cli/src/ui/App.tsx:1-38]()

---

## 4.10 Command Processing System

Slash commands (such as `/help`, `/chat`, `/bug`) are parsed and processed via the `CommandService`. This subsystem handles command conflict resolution, file-based custom commands, and prompt preprocessing before dispatching actions to the core engine.

For details, see [Command Processing System](#4.10).

Sources: [packages/cli/src/gemini.tsx:102-102]()

---

## 4.11 History and Message Display

Conversation history is structured around `HistoryItem` types and rendered via `HistoryItemDisplay`, `ToolGroupMessage`, and `ToolMessage` components. This system handles markdown formatting, thought collapse views, and rich terminal output rendering for both user prompts and assistant turns.

For details, see [History and Message Display](#4.11).

Sources: [packages/cli/src/ui/App.tsx:1-38]()

---

## 4.12 Chat Compression and Context Management

Context management is handled by the graph-based `ContextManager` pipeline [packages/core/src/config/config.ts:132](), which performs chat history compression, token counting, JIT context discovery, and automated processing of `GEMINI.md` context files and hierarchical memory.

For details, see [Chat Compression and Context Management](#4.12).

Sources: [packages/core/src/config/config.ts:132]()

---

## 4.13 System Prompt Generation

System instructions and prompt templates are generated via `PromptProvider` and `SystemPromptOptions`. This system combines base prompt snippets, project memory, and runtime state to construct modern system instructions tailored to current tool availability and mode requirements.

For details, see [System Prompt Generation](#4.13).

Sources: [packages/core/src/config/config.ts:29]()

---

