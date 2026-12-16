<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/Resources/Guide/guide-insights.md](Packages/OsaurusCore/Resources/Guide/guide-insights.md)
- [Packages/OsaurusCore/Tests/Provider/OpenCodeSessionHeaderTests.swift](Packages/OsaurusCore/Tests/Provider/OpenCodeSessionHeaderTests.swift)
- [README.md](README.md)
- [docs/ACTIVITY_LOG.md](docs/ACTIVITY_LOG.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/DEVELOPER_TOOLS.md](docs/DEVELOPER_TOOLS.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/OpenAI_API_GUIDE.md](docs/OpenAI_API_GUIDE.md)
- [docs/REMOTE_PROVIDERS.md](docs/REMOTE_PROVIDERS.md)

</details>



This page introduces Osaurus: what it is, what problem it solves, which major systems it contains, and how those systems relate to each other at the highest architectural level. For detailed coverage of any individual system, follow the links to the relevant child pages, such as [Features and Capabilities](#1.1) and [Quick Start and CLI Reference](#1.2).

---

## What Is Osaurus?

Osaurus is a **macOS AI edge runtime** designed for Apple Silicon (M1 or newer). It enables running local language models through MLX and proxies remote AI provider APIs, exposing a unified API compatible with OpenAI, Anthropic, Ollama, and Open Responses formats. This allows any AI client to switch seamlessly between local, fully-offline inference and powered cloud models, all while keeping your data private unless explicitly shared.

Baked into Osaurus is more than inference: a persistent application harness featuring agents with customizable memory, autonomous task execution (Work Mode), voice input with transcription and text-to-speech, scheduled automation, filesystem watchers, and an MCP server for connecting third-party AI clients like Cursor and Claude Desktop.

Distributed as a native macOS menu bar app written purely in Swift — with no Electron or web views — Osaurus requires macOS 15.5+ and Apple Silicon to run. It supports Apple Foundation Models on macOS 26+ as an additional local inference path.

For a comprehensive feature list, see [Features and Capabilities](#1.1).

Sources: [README.md:5-53](), [docs/FEATURES.md:1-43]()

---

## System Map

Below is a high-level diagram showing Osaurus's major subsystems and their principal source code locations, bridging from natural language system names to code identifiers. This aids navigating the codebase and understanding component responsibilities and relationships.

### Osaurus Major Systems and Corresponding Code Entities

```mermaid
graph TD
    subgraph "Entry & App Lifecycle"
        AppDelegate["AppDelegate\n(Packages/OsaurusCore/AppDelegate.swift)"]
        ServerController["ServerController\n(Packages/OsaurusCore/AppDelegate.swift)"]
    end

    subgraph "Inference & Model Management"
        ModelRuntime["ModelRuntime\n(Services/ModelRuntime/)"]
        RemoteProviderManager["RemoteProviderManager\n(Managers/RemoteProviderManager.swift)"]
        ModelManager["ModelManager\n(Managers/ModelManager.swift)"]
    end

    subgraph "Networking & API"
        HTTPHandler["HTTPHandler\n(Networking/HTTPHandler.swift)"]
        MCPServerHub["MCPServerHub\n(Services/MCP/MCPServerHub.swift)"]
        OsaurusRouterAccountService["OsaurusRouterAccountService\n(Services/OsaurusRouterAccountService.swift)"]
    end

    subgraph "Chat & UI Infrastructure"
        ChatWindowManager["ChatWindowManager\n(Managers/Chat/ChatWindowManager.swift)"]
        ChatSession["ChatSession\n(Packages/OsaurusCore/Views/Chat/ChatView.swift)"]
        ChatWindowState["ChatWindowState\n(Managers/Chat/ChatWindowState.swift)"]
        ThemeManager["ThemeManager\n(Managers/ThemeManager.swift)"]
    end

    subgraph "Memory & Storage"
        MemoryService["MemoryService\n(Services/Memory/MemoryService.swift)"]
        MemoryDatabase["MemoryDatabase\n(Storage/MemoryDatabase.swift)"]
        AgentDatabase["AgentDatabase\n(Storage/AgentDatabase.swift)"]
    end

    subgraph "Capabilities & Extensibility"
        ToolRegistry["ToolRegistry\n(Tools/ToolRegistry.swift)"]
        PluginManager["PluginManager\n(Managers/Plugin/PluginManager.swift)"]
        SkillManager["SkillManager\n(Managers/SkillManager.swift)"]
    end

    subgraph "Agents & Work Mode"
        AgentManager["AgentManager\n(Packages/OsaurusCore/Managers/AgentManager.swift)"]
        WorkEngine["WorkEngine\n(Services/Chat/WorkEngine.swift)"]
    end

    AppDelegate --> ServerController
    AppDelegate --> ChatWindowManager
    ServerController --> HTTPHandler
    ChatSession --> ModelRuntime
    ChatSession --> RemoteProviderManager
    ChatSession --> ToolRegistry
    ChatWindowState --> ChatSession
    ChatWindowState --> AgentManager
    AgentManager --> AgentDatabase
    MemoryService --> MemoryDatabase
    ToolRegistry --> PluginManager
    ToolRegistry --> SkillManager
    WorkEngine --> AgentManager
```

Sources: [Packages/OsaurusCore/AppDelegate.swift:21-23](), [Packages/OsaurusCore/Views/Chat/ChatView.swift:22-25](), [Packages/OsaurusCore/Managers/AgentManager.swift:53-57](), [docs/FEATURES.md:11-43]()

---

## Key Systems

### Inference

Osaurus supports multiple inference paths unified behind a common interface:

| Path              | Implementation         | Notes                                    |
|-------------------|------------------------|------------------------------------------|
| Local MLX         | `ModelRuntime`          | Runs quantized LLMs and vision-language models fully locally on Apple Silicon. |
| Remote Providers  | `RemoteProviderManager` | Proxies cloud APIs from OpenAI, Anthropic, Gemini, OpenRouter, etc.            |
| Apple Foundation  | `FoundationModelService`| System-level foundation models on macOS 26+                                  |

The local MLX approach supports inference fully offline, while remote providers enable cloud or hybrid workflows. This modularity provides flexibility and privacy control. For comprehensive features, see [Features and Capabilities](#1.1).

Sources: [docs/FEATURES.md:13-37]()

---

### HTTP Server and API

Osaurus includes a SwiftNIO-based HTTP server exposing endpoints compatible with widely used AI API formats. The server routes requests to the appropriate backend (local or remote inference) and manages tool execution within the request lifecycle.

| Feature           | Code Entity        |
|-------------------|--------------------|
| Core HTTP handler  | `HTTPHandler`      |
| Multiple API formats | OpenAI, Anthropic, Ollama, Open Responses |
| MCP Server support | `MCPServerHub`     |

These APIs are usable both via the UI and programmatically, allowing Osaurus to act as a drop-in replacement or enhancement for existing AI services. See [Quick Start and CLI Reference](#1.2) for examples.

Sources: [docs/OpenAI_API_GUIDE.md:1-50]()

---

### Memory System

Osaurus implements a 4-layer persistent memory architecture that maintains context and personalizes AI interactions over time:

| Layer           | Role                                                        |
|-----------------|-------------------------------------------------------------|
| Identity        | Stable user facts and explicit user edits                   |
| Pinned Facts    | Important facts promoted from memory distillations          |
| Episodes        | Summaries and key events per conversation session           |
| Knowledge Graph | Structured entity relationship mapping for retrieval        |

This layered system enriches prompt context for conversations and agents, improving relevance and continuity.

Sources: [docs/FEATURES.md:24-25](), [README.md:101-103]()

---

### Plugin and Tool System

The core extensibility mechanism is the `ToolRegistry` managing bounded AI capabilities presented as tools. These can be:

- Native built-in Swift tools (e.g., file operations, system search)
- Native C ABI plugins dynamically loaded (`PluginManager`)
- Skills imported as reusable behavior packages (e.g., GitHub skill import)

This flexible system enables agents to access external functionality and execute code safely. See [Features and Capabilities](#1.1) for details.

Sources: [docs/FEATURES.md:16-22]()

---

### Agents and Work Mode

Agents are the primary user-facing interface to Osaurus. Each agent encapsulates a system prompt, memory, preferred models, theme settings, and assigned capabilities (tools/skills).

- `AgentManager` maintains agent lifecycle and settings.
- Agents can have private local SQLite databases and support self-scheduling for autonomous execution.
- Work Mode (`WorkEngine`) enables autonomous multi-step task workflows with budget management and inter-agent coordination.

These features enable powerful autonomous assistants with long-term context. See [Features and Capabilities](#1.1).

Sources: [docs/FEATURES.md:28-34]()

---

## Request Flow Diagram

The diagram below summarizes how a user message flows from the UI through the various Osaurus systems to produce a response, bridging natural language concepts with specific code entities:

```mermaid
sequenceDiagram
    participant UI as "ChatView / FloatingInputCard"
    participant CS as "ChatSession"
    participant WS as "ChatWindowState"
    participant CE as "ChatEngine"
    participant MEM as "MemoryContextAssembler"
    participant INF as "ModelRuntime / RemoteProvider"
    participant TR as "ToolRegistry"

    UI->>CS: send(text)
    CS->>MEM: assembleContext(agentId)
    MEM-->>CS: contextBlock
    CS->>CE: generate(messages + context)
    CE->>INF: startStream()
    INF-->>CE: delta(text/tool_call)
    alt if tool_call
        CE->>TR: invoke(toolName, args)
        TR-->>CE: toolResult
        CE->>INF: resumeWithToolResult()
    end
    CE-->>CS: finalResponse
    CS-->>UI: updateDisplay()
```

Sources: [Packages/OsaurusCore/Views/Chat/ChatView.swift:14-25](), [docs/FEATURES.md:24-31]()

---

## Application Entry Point

Osaurus's lifecycle begins with `AppDelegate` which initializes core components such as:

- `ServerController` for managing the HTTP server
- `ChatWindowManager` for window and conversation management
- `AgentManager` to oversee agents

The app opts out of automatic macOS termination and state restoration to keep services persistent in the background, allowing the local server and agents to always run. See [Quick Start and CLI Reference](#1.2) for runtime configuration.

Sources: [Packages/OsaurusCore/AppDelegate.swift:21-106]()

---

## CLI and Developer Tools

Osaurus ships with a comprehensive CLI and built-in developer tools for observability:

- `osaurus` CLI offers commands like `serve`, `run`, `list`, `tools`, `mcp`, `bundle`, and `doctor`.
- The Insights view logs detailed events of all AI interactions, model requests, tool executions, API calls, and more, enabling auditing and debugging.

For installation and CLI usage, see [Quick Start and CLI Reference](#1.2).

Sources: [README.md:57-63](), [docs/FEATURES.md:33-34]()

---

## Who Is Osaurus For?

- **Developers** aiming to build AI-powered, privacy-first macOS applications using local and remote models with extensible APIs [docs/CONTRIBUTING.md:1-13]().
- **Power users** who want autonomous AI agents capable of executing complex workflows, working with files, code, and browsers securely [README.md:45-53]().
- **Privacy-conscious users** who prefer local inference and data ownership without reliance on cloud providers [README.md:8-10]().

Sources: [README.md:8-10](), [README.md:41-50](), [docs/CONTRIBUTING.md:1-13]()

---

For an in-depth exploration of all Osaurus features, see the child page [Features and Capabilities](#1.1). To start using Osaurus and learn about CLI commands and environment variables, see [Quick Start and CLI Reference](#1.2).

---

