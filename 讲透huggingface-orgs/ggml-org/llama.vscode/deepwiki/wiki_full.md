# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [resources/help.md](resources/help.md)

</details>



This page introduces the `llama.vscode` extension: what it is, its four primary feature areas (inline code completion, chat with AI, agentic coding, and remote control), how it integrates with VS Code and `llama.cpp`, and the model role system that underpins all features. 

For detailed installation steps and environment configuration, see [Installation and Setup](#1.1). For day-to-day keyboard shortcuts, Quick Pick menus, and workflows, see [Basic Usage](#1.2). For the underlying internal architecture, see [Architecture](#2).

Sources: [README.md:1-5](), [package.json:1-10]()

---

## What Is llama.vscode

`llama.vscode` is a VS Code extension (publisher `ggml-org`, extension id `llama-vscode`) that connects the VS Code editor to one or more `llama.cpp` HTTP server instances (`llama-server`) to provide local, privacy-preserving AI-assisted coding features. Written in TypeScript, the extension runs inside the VS Code extension host process, coordinating background tasks, model routing, and context management while communicating with local or remote endpoints via `LlamaServer` (`[src/llama-server.ts:1-30]()`). A React-based webview hosts the rich sidebar UI (`[src/providers/llama-webview-provider.ts:1-25]()`).

Sources: [README.md:1-5](), [package.json:1-10](), [src/application.ts:34-65]()

---

## Four Primary Feature Areas

| Feature Area | Entry Point / Trigger | Required Model Role | Core Code Entity |
|---|---|---|---|
| **Inline Code Completion** | Automatic on keystroke, or `Ctrl+L` | Completion (FIM) | `Completion` (`[src/completion.ts:8-8]()`), `ExtraContext` (`[src/extra-context.ts:2-2]()`) |
| **Chat with AI & Text Editing** | `Ctrl+;`, `Ctrl+Shift+E`, Git panel | Chat | `ChatWithAi` (`[src/chat-with-ai.ts:10-10]()`), `TextEditor` (`[src/text-editor.ts:11-11]()`) |
| **Llama Agent** | `Ctrl+Shift+A` | Tools (+ optional Chat/Embeddings) | `LlamaAgent` (`[src/llama-agent.ts:17-17]()`), `Tools` (`[src/tools.ts:16-16]()`) |
| **Remote Control** | Telegram Bot integration | Chat / Tools | `TelegramBot` (`[src/services/telegram-bot.ts:1-20]()`) |

### 1. Inline Code Completion
Every keystroke in a supported document triggers a Fill-In-the-Middle (FIM) request. The extension captures code preceding (prefix) and following (suffix) the cursor via `ExtraContext` and queries the completion server to render low-latency ghost text suggestions.

### 2. Chat with AI and Text Editing
The chat feature opens a dedicated webview panel for conversational queries. The text editing feature (`Ctrl+Shift+E`) sends selected code blocks and user instructions to the chat model, displaying results in a native diff view for review.

### 3. Llama Agent
The agent panel provides an autonomous coding loop where the model inspects codebases, executes terminal commands, reads/writes files, and leverages installed Model Context Protocol (MCP) servers to fulfill complex user prompts.

### 4. Remote Control
The extension includes a `TelegramBot` service enabling users to securely trigger agent sessions and prompt workflows remotely via mobile devices.

Sources: [README.md:12-35](), [package.json:40-233](), [src/application.ts:34-65]()

---

## Integration with VS Code and llama.cpp

The extension activates upon matching language registrations or custom URI deep links defined in `package.json` (`[package.json:12-18]()`). Upon activation, the entry point initializes the `Application` singleton (`[src/application.ts:110-115]()`), which sets up the `Architect` (`[src/architect.ts:5-5]()`) to register VS Code commands, event listeners, and webview providers.

```mermaid
graph TD
    VSCode["VS Code Extension Host"]
    ExtMain["dist/extension.js"]
    App["Application (src/application.ts)"]
    Arch["Architect (src/architect.ts)"]
    WebviewProvider["LlamaWebviewProvider"]
    ReactUI["React Webview UI"]
    LlamaServer["LlamaServer (src/llama-server.ts)"]
    TerminalMgr["VS Code Terminal"]
    LlamaCpp["llama-server (llama.cpp)"]

    VSCode -->|"activates"| ExtMain
    ExtMain -->|"instantiates"| App
    App -->|"owns"| Arch
    App -->|"owns"| LlamaServer
    App -->|"owns"| WebviewProvider
    Arch -->|"registers commands & providers"| VSCode
    WebviewProvider -->|"hosts"| ReactUI
    ReactUI -->|"postMessage bus"| WebviewProvider
    LlamaServer -->|"HTTP /infill /v1/chat/completions"| LlamaCpp
    LlamaServer -->|"spawns process via"| TerminalMgr
    TerminalMgr -->|"starts"| LlamaCpp
```
Sources: [package.json:12-18](), [src/application.ts:77-108](), [src/architect.ts:1-20]()

---

## Four Model Roles

All extension features rely on up to four independent `llama.cpp` server instances, each mapped to a distinct `ModelType` (`[src/constants.ts:30-30]()`):

| Role | Configuration Setting | Default Port | Primary Purpose |
|---|---|---|---|
| **Completion** | `llama-vscode.launch_completion` | `8012` | FIM inline code suggestions |
| **Chat** | `llama-vscode.launch_chat` | `8011` | Conversational chat, edits, commit generation |
| **Embeddings** | `llama-vscode.launch_embeddings` | `8010` | Vector embeddings for RAG and context ranking |
| **Tools** | `llama-vscode.launch_tools` | `8009` | Tool-calling loop for `LlamaAgent` |

```mermaid
graph LR
    CompModel["completion model\n(endpoint :8012)"]
    ChatModel["chat model\n(endpoint :8011)"]
    EmbModel["embeddings model\n(endpoint :8010)"]
    ToolsModel["tools model\n(endpoint :8009)"]

    Completion["Completion\n(src/completion.ts)"]
    ChatWithAi["ChatWithAi\n(src/chat-with-ai.ts)"]
    TextEditor["TextEditor\n(src/text-editor.ts)"]
    ChatContext["ChatContext\n(src/chat-context.ts)"]
    LlamaAgent["LlamaAgent\n(src/llama-agent.ts)"]

    CompModel -->|"/infill"| Completion
    ChatModel -->|"/v1/chat/completions"| ChatWithAi
    ChatModel -->|"/v1/chat/completions"| TextEditor
    EmbModel -->|"/embeddings"| ChatContext
    ToolsModel -->|"/v1/chat/completions + tools"| LlamaAgent
```
Sources: [package.json:215-234](), [src/application.ts:117-134](), [src/constants.ts:25-40]()

---

## Environments (`Env`)

An **environment** (`Env`, defined in `[src/types.ts:25-35]()`) bundles model configurations for all four roles along with agent preferences and global toggles (`complEnabled`, `ragEnabled`, `envStartLastUsed`). Managed via `EnvService` (`[src/services/env-service.ts:20-40]()`), selecting an environment starts the corresponding background processes and routes requests accordingly.

Sources: [package.json:211-234](), [src/application.ts:61-61](), [src/services/env-service.ts:1-50]()

---

## Key Commands and Keybindings

The extension exposes key operations through VS Code commands registered by `Architect`:

| Command ID | Default Shortcut | Action |
|---|---|---|
| `extension.triggerInlineCompletion` | `Ctrl+L` | Manually trigger FIM completion |
| `extension.showMenu` | `Ctrl+Shift+M` | Open Quick Pick control menu |
| `extension.showLlamaWebview` | `Ctrl+Shift+A` | Open Llama Agent webview panel |
| `extension.askAi` | `Ctrl+;` | Open Chat with AI interface |
| `extension.editSelectedText` | `Ctrl+Shift+E` | Edit selection with AI (diff view) |
| `extension.killAgent` | `Ctrl+K Ctrl+A` | Abort active agent session |

Sources: [package.json:40-233](), [src/architect.ts:1-50]()

---

## High-Level System Map

The diagram below connects natural language feature concepts directly to their backing TypeScript classes and `llama.cpp` server endpoints.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_FIM["Inline Code Completion"]
        NL_Chat["Chat & Text Editing"]
        NL_Agent["Agentic Coding Loop"]
        NL_Remote["Telegram Bot Remote Control"]
    end

    subgraph "CodeEntitySpace"
        CompletionClass["Completion\n(src/completion.ts)"]
        ChatAIClass["ChatWithAi\n(src/chat-with-ai.ts)"]
        AgentClass["LlamaAgent\n(src/llama-agent.ts)"]
        TelegramClass["TelegramBot\n(src/services/telegram-bot.ts)"]
        ServerClass["LlamaServer\n(src/llama-server.ts)"]
    end

    subgraph "LlamaCppEndpoints"
        EpFim["/infill (:8012)"]
        EpChat["/v1/chat/completions (:8011)"]
        EpTools["/v1/chat/completions + tools (:8009)"]
    end

    NL_FIM --> CompletionClass
    NL_Chat --> ChatAIClass
    NL_Agent --> AgentClass
    NL_Remote --> TelegramClass

    CompletionClass --> ServerClass
    ChatAIClass --> ServerClass
    AgentClass --> ServerClass
    TelegramClass --> ServerClass

    ServerClass --> EpFim
    ServerClass --> EpChat
    ServerClass --> EpTools
```
Sources: [src/completion.ts:1-20](), [src/chat-with-ai.ts:1-20](), [src/llama-agent.ts:1-25](), [src/llama-server.ts:1-30]()

---

## Relation to Other Pages

| Topic | Target Page |
|---|---|
| Installing extension and setting up `llama.cpp` | [Installation and Setup](#1.1) |
| Keyboard shortcuts and day-to-day workflows | [Basic Usage](#1.2) |
| System architecture, subsystems, and data flows | [Architecture](#2) |
| Core runtime components and services | [Core Components](#3) |
| Configuration reference and environments | [Configuration](#4) |

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/menu.ts](src/menu.ts)

</details>



This page covers the technical steps required to install the `llama.vscode` extension, set up the underlying `llama.cpp` execution binary (`llama-server`), select a working environment via the `Menu` class [src/menu.ts:9](), and verify that completion, chat, and agent components are operating correctly.

For information on day-to-day keyboard shortcuts and feature workflows once the extension is running, see **1.2 Basic Usage**. For details on the model and environment configuration system, see **4.2 Language Model Setup** and **4.3 Environments**.

---

## Overview of the Setup Process

The extension architecture divides responsibilities between the VS Code extension host (TypeScript) and a native HTTP inference server (`llama-server` from `llama.cpp`). 

Title: Setup Workflow Architecture
```mermaid
flowchart TD
    A["InstallExtension\n(VSCode Marketplace)"] --> B["InstallLlamaCpp\n(Menu.handleMaintenanceMenuItems)"]
    B --> C["OpenMenu\n(Menu.showMenu)"]
    C --> D["SelectEnv\n(EnvService.selectEnv)"]
    D --> E["StartServer\n(LlamaServer.start)"]
    E --> F["RuntimeReady\n(Completion / Chat / Agent)"]
```
Sources: [README.md:33-56](), [src/menu.ts:16-50]()

---

## Step 1 — Install the VS Code Extension

Install `llama-vscode` directly from the VS Code Extension Marketplace or via the command line:

- Search for **`ggml-org.llama-vscode`** in the Extensions sidebar.
- Alternatively, download the `.vsix` or install from the [Visual Studio Marketplace listing](https://marketplace.visualstudio.com/items?itemName=ggml-org.llama-vscode).

The extension is also available on [Open VSX](https://open-vsx.org/extension/ggml-org/llama-vscode) for VSCodium distributions. Upon activation, the extension registers its commands, UI providers, and event listeners through the `Application` and `Architect` components.

Sources: [README.md:33-42](), [package.json:12-17]()

---

## Step 2 — Install llama.cpp

The `llama-server` binary must be available on the system `PATH`. The extension includes automated installation logic for macOS and Windows, alongside manual options.

### Automatic Installation (macOS and Windows)

You can trigger the installer directly from the extension menu. This calls `Menu.handleMaintenanceMenuItems()` [src/menu.ts:39]():

| Platform | Executed Command |
| :--- | :--- |
| **macOS** | `brew install llama.cpp` |
| **Windows** | `winget install llama.cpp` |
| **Linux** | Manual configuration required |

### Manual Installation

If you prefer manual control or run Linux, use the following procedures:

| Platform | Method |
| :--- | :--- |
| **macOS** | `brew install llama.cpp` (requires [Homebrew](https://brew.sh/)) |
| **Windows** | `winget install llama.cpp` |
| **Linux** | Download prebuilt binaries from [llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases) and place `bin/` on your `PATH`. |
| **Source** | Build directly using the [llama.cpp build guide](https://github.com/ggml-org/llama.cpp/blob/master/docs/build.md). |

### Verifying the Binary

Verify accessibility by executing:

```bash
llama-server --version
```

If the binary cannot be resolved on the `PATH`, the extension fails to spawn local HTTP worker processes for FIM completions or chat models.

Sources: [README.md:43-66](), [src/menu.ts:98-103](), [package.json:215-234]()

---

## Step 3 — Select an Environment

An **environment (Env)** groups up to four model roles (Completion, Chat, Embeddings, Tools), associated parameters, and an optional agent configuration. 

To select an environment:
1. Click the **`llama-vscode`** status bar item or press `Ctrl+Shift+M` to invoke `Menu.showMenu()` [src/menu.ts:16]().
2. Select **"Select/start env..."** (`UI_TEXT_KEYS.selectStartEnv`) [src/menu.ts:59]().
3. Choose a target environment profile from the Quick Pick dialog.

Title: Environment Activation Sequence
```mermaid
sequenceDiagram
    participant U as "User"
    participant M as "Menu"
    participant ES as "EnvService"
    participant MS as "ModelService"
    participant LS as "LlamaServer"

    U->>M: "showMenu()"
    M->>ES: "selectEnv()"
    ES->>MS: "Resolve models for environment"
    MS->>LS: "LlamaServer.start() processes"
    LS-->>U: "HTTP endpoints active"
```
Sources: [src/menu.ts:16-26](), [src/menu.ts:56-62]()

### Predefined Environments and Model Cache

Model weights fetched via the `-hf` flag are cached in platform-specific directories:

| Platform | Cache Directory Path |
| :--- | :--- |
| **macOS** | `~/Library/Caches/llama.cpp/` |
| **Linux** | `~/.cache/llama.cpp/` |
| **Windows** | `%LOCALAPPDATA%` |

Sources: [README.md:28-32](), [README.md:121-126]()

---

## Step 4 — Verify the Setup

1. **Completion Engine**: Open any source code file (`.ts`, `.js`, `.py`). Grey inline text suggestions should render. Accept using `Tab` or partial tokens using `Ctrl/Cmd + Right Arrow`.
2. **Chat Panel**: Press `Ctrl+;` to invoke chat mode (`extension.askAi`), streaming responses from the active chat model.
3. **Agent Interface**: Press `Ctrl+Shift+A` to launch the Llama Agent view (`extension.showLlamaWebview`).
4. **Status Bar**: Inspect the status bar item to verify that the active environment name and health indicators display correctly.

Sources: [README.md:13-25](), [package.json:103-106]()

---

## Recommended llama-server Configurations

For local hardware configurations, use these optimized launch parameters:

| VRAM Tier | Recommended Launch Parameters |
| :--- | :--- |
| **> 64 GB VRAM** | `llama-server --fim-qwen-30b-default` |
| **> 16 GB VRAM** | `llama-server --fim-qwen-7b-default` |
| **< 16 GB VRAM** | `llama-server --fim-qwen-3b-default` |
| **< 8 GB VRAM** | `llama-server --fim-qwen-1.5b-default` |

### CPU-Only Fallback Configuration

If no GPU acceleration is present:

```bash
llama-server \
    -hf ggml-org/Qwen2.5-Coder-1.5B-Q8_0-GGUF \
    --port 8012 -ub 512 -b 512 --ctx-size 0 --cache-reuse 256
```

Sources: [README.md:75-119]()

---

## Component Map: Setup-Related Code Entities

Title: Setup Code Entity Map
```mermaid
flowchart LR
    subgraph "UI Layer"
        SB["StatusBarItem"]
        CM["Menu.showMenu"]
    end

    subgraph "Control Flow"
        MI["Menu.createMenuItems"]
        HM["Menu.handleMenuSelection"]
    end

    subgraph "Service Layer"
        APP["Application"]
        ES["EnvService"]
        LS["LlamaServer"]
    end

    SB --> CM
    CM --> MI
    CM --> HM
    HM --> ES
    HM --> LS
    HM --> APP
```
Sources: [src/menu.ts:9-50](), [src/menu.ts:52-123]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [resources/help.md](resources/help.md)
- [src/architect.ts](src/architect.ts)

</details>



This page details the day-to-day user workflows of `llama.vscode`, covering keyboard shortcuts, inline completions, quick-pick menu interactions, chat panels, text editing integrations, Llama Agent sessions, and custom deep links (`vscode://` URIs). It bridges high-level user actions to the underlying architectural components and handlers managed by `Architect` [src/architect.ts:13-54]() and the extension command registry.

---

## Keyboard Shortcuts Reference

All extension keybindings are declared in the package manifest and handled through `Architect` command registrations [src/architect.ts:131-138]() and VS Code's context keys.

### Completion Shortcuts

| Shortcut | Command ID | Active When | Description |
|----------|-----------|-------------|-------------|
| `Ctrl+L` | `extension.triggerInlineCompletion` | `editorTextFocus` | Manually trigger inline FIM completion |
| `Ctrl+Shift+L` | `extension.triggerNoCacheCompletion` | `editorTextFocus` | Trigger completion, bypassing the cache |
| `Tab` | `editor.action.inlineSuggest.commit` | `inlineSuggestionVisible` | Accept full inline suggestion |
| `Shift+Tab` | `extension.acceptFirstLine` | `inlineSuggestionVisible` | Accept the first line of the suggestion only |
| `Ctrl+Right` | `extension.acceptFirstWord` | `inlineSuggestionVisible` | Accept the next word of the suggestion only |
| `Alt+]` | `extension.selectNextSuggestion` | `inlineSuggestionVisible` | Cycle to the next parallel completion alternative |
| `Alt+[` | `extension.selectPreviousSuggestion` | `inlineSuggestionVisible` | Cycle to the previous parallel completion alternative |

### Chat and Text Edit Shortcuts

| Shortcut | Command ID | Active When | Description |
|----------|-----------|-------------|-------------|
| `Ctrl+;` | `extension.askAi` | `editorTextFocus` | Open the `ChatWithAi` webview panel |
| `Ctrl+Shift+T` | `extension.askAiWithTools` | `editorTextFocus` | Open chat utilizing the tools-capable model |
| `Ctrl+Shift+E` | `extension.editSelectedText` | `editorHasSelection` | Open a diff view to edit selected text with AI |
| `Tab` | `extension.acceptTextEdit` | `textEditSuggestionVisible` | Accept the proposed text edit diff |
| `Esc` | `extension.rejectTextEdit` | `textEditSuggestionVisible` | Reject the proposed text edit diff |

### Agent and Menu Shortcuts

| Shortcut | Command ID | Description |
|----------|-----------|-------------|
| `Ctrl+Shift+A` | `extension.showLlamaWebview` | Open the Llama Agent webview panel |
| `Ctrl+Shift+M` | `extension.showMenu` | Open the `Menu` Quick Pick selection UI |
| `Ctrl+K Ctrl+A` | `extension.killAgent` | Abort and kill the currently running agent session |

### Clipboard and Context Interception

| Shortcut | Command ID | Description |
|----------|-----------|-------------|
| `Ctrl+C` | `extension.copyIntercept` | Intercept copy and inject chunks into the FIM ring context |
| `Ctrl+X` | `extension.cutIntercept` | Intercept cut and inject chunks into the FIM ring context |
| `Ctrl+Shift+,` | `extension.copyChunks` | Copy internal context chunks to the system clipboard |

Sources: [resources/help.md:43-46]()

---

## Code Completion Flow

Every active text change triggers completion evaluation unless disabled. The following sequence diagram maps user interactions to `Completion` provider methods and `LlamaServer` infill endpoints.

### Diagram: Completion Execution Lifecycle

```mermaid
sequenceDiagram
    participant U as "User"
    participant VSC as "VSCodeEditor"
    participant C as "CompletionProvider"
    participant LS as "LlamaServer"

    U->>VSC: "Type code or press Ctrl+L"
    VSC->>C: "provideInlineCompletionItems()"
    C->>LS: "POST /infill (prefix, suffix, extraContext)"
    LS-->>C: "Streamed / raw completion tokens"
    C-->>VSC: "InlineCompletionItem[]"
    VSC-->>U: "Render ghost text suggestions"

    alt "Accept full suggestion (Tab)"
        U->>VSC: "Tab keypress"
        VSC-->>U: "Commit full suggestion text"
    else "Accept single line (Shift+Tab)"
        U->>VSC: "Shift+Tab -> extension.acceptFirstLine"
        VSC-->>U: "Commit first line only"
    else "Accept single word (Ctrl+Right)"
        U->>VSC: "Ctrl+Right -> extension.acceptFirstWord"
        VSC-->>U: "Commit next word only"
    else "Dismiss suggestion (Esc)"
        U->>VSC: "Esc keypress"
        VSC-->>U: "Clear suggestion view"
    end
```

Sources: [README.md:13-22](), [resources/help.md:38-46]()

---

## Quick Pick Menu and Dispatch

Pressing `Ctrl+Shift+M` or clicking the status bar item invokes `Architect` command handlers to display the `Menu` Quick Pick selection interface.

### Diagram: Quick Pick Menu Command Hierarchy

```mermaid
flowchart TD
    SM["Architect Command: extension.showMenu"] --> MenuService["Menu Class"]

    MenuService --> Actions["Actions Category"]
    MenuService --> Entities["Entities Category"]
    MenuService --> Maintenance["Maintenance Category"]
    MenuService --> Help["Help Category"]

    Actions --> A1["Select/start env..."]
    Actions --> A2["Deselect/stop env..."]
    Actions --> A3["Show Llama Agent"]
    Actions --> A4["Chat with AI"]
    Actions --> A5["Edit Selected Text with AI"]

    Entities --> E1["Completion models..."]
    Entities --> E2["Chat models..."]
    Entities --> E3["Embeddings models..."]
    Entities --> E4["Tools models..."]
    Entities --> E5["Env configuration..."]
    Entities --> E6["Agents configuration..."]

    Maintenance --> M1["Install/Upgrade llama.cpp"]
    Maintenance --> M2["Deselect/stop env and models"]

    Help --> H1["View Documentation"]
    H2["Chat with AI about llama-vscode"] --> Help
```

Sources: [src/architect.ts:13-54](), [resources/help.md:666-679](), [README.md:45-47]()

---

## Chat, Text Editing, and Git Integration

### Chat with AI (`ChatWithAi`)
Invoked via `Ctrl+;` (`extension.askAi`), `ChatWithAi` provides low-latency interactions against the configured chat model server without pulling full project RAG indexes [resources/help.md:52-61]().

### AI Text Editing
When editing code with `Ctrl+Shift+E` (`extension.editSelectedText`), the extension opens a virtual document diff view (`resourceScheme == 'llama-suggestion'`). Users accept changes with `Tab` (`extension.acceptTextEdit`) or revert them with `Esc` (`extension.rejectTextEdit`).

### Git Commit Generation
The Source Control integration registers a spark icon command (`extension.generateGitCommitMessage`) that reads the current staged git diff, passes it to the chat backend, and populates the source control commit input box automatically [resources/help.md:175-183]().

Sources: [resources/help.md:26-61]()

---

## Llama Agent and Commands

The `LlamaAgent` operates via a bounded tool-calling loop managed by `LlamaWebviewProvider` [src/architect.ts:3-3](). 

### Diagram: Natural Language Space to Code Entity Space (Agent Tool Execution)

```mermaid
sequenceDiagram
    participant NL as "Natural Language Prompt"
    participant AV as "AgentView (React Component)"
    participant WP as "LlamaWebviewProvider"
    participant AG as "LlamaAgent Service"
    participant TS as "ToolsSystem / MCP Servers"
    participant LS as "LlamaServer (Tools Model)"

    NL->>AV: "User inputs prompt and attaches context via @file"
    AV->>WP: "postMessage {type: sendMessage}"
    WP->>AG: "runBoundedLoop(prompt, history, contextFiles)"
    AG->>LS: "POST /v1/chat/completions (with tool definitions)"
    LS-->>AG: "Tool call intent (e.g. custom_tool / bash)"
    AG->>TS: "Execute requested tool implementation"
    TS-->>AG: "Tool execution result string"
    AG->>LS: "POST /v1/chat/completions (with tool output)"
    LS-->>AG: "Final natural language response"
    AG-->>WP: "Stream response chunks"
    WP-->>AV: "postMessage stream update"
    AV-->>NL: "Render final markdown & tool execution blocks"
```

### Agent Commands (`/` Prompts)
Typing `/` inside the agent text area presents available agent commands loaded from the `agent_commands` setting or `.lvs` script files [resources/help.md:1-16](). These support terminal interpolation (e.g., `!'pwd'`) and file inclusion [resources/help.md:13-15]().

Sources: [src/architect.ts:13-54](), [resources/help.md:1-25](), [README.md:131-150]()

---

## Deep Links (`vscode://` URIs)

`llama.vscode` registers a URI handler inside `Architect` that responds to custom deep links. For example:

`vscode://ggml-org.llama-vscode?view=agent&prompt=Explain%20this%20file`

When activated, VS Code launches (or focuses) the extension, reveals the `LlamaWebviewProvider` view corresponding to `view=agent`, and automatically inputs and submits the value of the `prompt` query parameter into the agent prompt area [README.md:25-25]().

Sources: [src/architect.ts:13-54](), [README.md:25-25]()

---

# Page: Architecture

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

# Page: Component Hierarchy

# Component Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application.ts](src/application.ts)
- [src/architect.ts](src/architect.ts)
- [src/types.ts](src/types.ts)

</details>



## Purpose and Scope

This page describes the full set of components owned by the `Application` singleton, how `Architect` wires those components into VS Code at activation time, and the principal communication paths between components at runtime.

For the step-by-step sequence that runs during activation and deactivation, see [Extension Lifecycle](#2.2). For data flow through individual user-facing workflows, see [Data Flow](#2.3). For in-depth documentation of each individual component, see [Core Components](#3).

---

## Application: The Service Locator

`Application` ([src/application.ts:41-131]()) is a classic singleton that instantiates and owns every runtime component. Each component constructor receives the `Application` instance as its only argument and reaches its peers through `app.*` fields — the **service locator** pattern.

The single public factory is `Application.getInstance(context)`, called once from `src/extension.ts` at extension activation. After `getInstance` returns, all components exist and hold cross-references via the shared `app` handle.

Sources: [src/application.ts:41-131](), [src/application.ts:92-131]()

---

## Component Inventory

Every public field on `Application`, its concrete class, its source file, and its functional role:

| Field | Class | Source File | Functional Role |
|-------|-------|-------------|-----------------|
| `configuration` | `Configuration` | `src/configuration.ts` | Reads VS Code workspace settings; exposes typed config values |
| `llamaServer` | `LlamaServer` | `src/llama-server.ts` | HTTP client for all llama.cpp server calls (FIM, chat, embeddings, tools) |
| `extraContext` | `ExtraContext` | `src/extra-context.ts` | Ring buffer of code chunks that enrich FIM requests |
| `lruResultCache` | `LRUCache` | `src/lru-cache.ts` | Multi-level LRU cache for completion results |
| `architect` | `Architect` | `src/architect.ts` | Registers all VS Code commands, providers, and event listeners |
| `statusbar` | `Statusbar` | `src/statusbar.ts` | Status bar item showing active model and health state |
| `menu` | `Menu` | `src/menu.ts` | Quick Pick menu: Actions, Entities, Maintenance, Help, Training |
| `completion` | `Completion` | `src/completion.ts` | VS Code inline completion provider (FIM workflow) |
| `logger` | `Logger` | `src/logger.ts` | In-memory event log for diagnostics |
| `askAi` | `ChatWithAi` | `src/chat-with-ai.ts` | Chat-with-AI panel launcher; chat-with-tools launcher |
| `textEditor` | `TextEditor` | `src/text-editor.ts` | Inline AI text editing with diff view |
| `fileEditor` | `FileEditor` | `src/file-editor.ts` | Bulk multi-file AI editing via glob patterns |
| `chatContext` | `ChatContext` | `src/chat-context.ts` | RAG pipeline: workspace file indexing, BM25 filter, embedding re-ranking |
| `prompts` | `Prompts` | `src/prompts.ts` | Shared prompt construction helpers |
| `git` | `Git` | `src/git.ts` | AI-generated commit message generation |
| `tools` | `Tools` | `src/tools.ts` | Built-in and custom agent tool implementations |
| `llamaAgent` | `LlamaAgent` | `src/llama-agent.ts` | Agentic loop: bounded tool-calling, message history, abort control |
| `llamaWebviewProvider` | `LlamaWebviewProvider` | `src/llama-webview-provider.ts` | Sidebar webview host for the React UI |
| `persistence` | `Persistence` | `src/persistence.ts` | VS Code `workspaceState` / `globalState` read and write |
| `modelService` | `ModelService` | `src/services/model-service.ts` | Model health checks, start/stop orchestration, strategy dispatch |
| `hfModelStrategy` | `HfModelStrategy` | `src/services/hf-model-strategy.ts` | Strategy: download and start a model from HuggingFace |
| `localModelStrategy` | `LocalModelStrategy` | `src/services/local-model-strategy.ts` | Strategy: start a locally installed `llama-server` process |
| `externalModelStrategy` | `ExternalModelStrategy` | `src/services/external-model-strategy.ts` | Strategy: connect to an existing external endpoint |
| `openAiCompModelStrategy` | `OpenAiCompModelStrategy` | `src/services/openai-comp-model-strategy.ts` | Strategy: connect to an OpenAI-compatible endpoint |
| `envService` | `EnvService` | `src/services/env-service.ts` | Environment selection and model lifecycle coordination |
| `agentService` | `AgentService` | `src/services/agent-service.ts` | Agent selection and CRUD |
| `agentCommandService` | `AgentCommandService` | `src/services/agent-command-service.ts` | Predefined agent command dispatching |
| `chatService` | `ChatService` | `src/services/chat-service.ts` | Chat session selection and management |
| `apiKeyService` | `ApiKeyService` | `src/services/api-key-service.ts` | Secure API key storage and retrieval |
| `dialogs` | `Dialogs` | `src/dialogs.ts` | User prompt dialogs and confirmation boxes |
| `telegramBot` | `TelegramBot` | `src/telegram-bot.ts` | Telegram Bot integration for remote prompting |
| `dslInterpreter` | `DslInterpreter` | `src/dsl-interpreter.ts` | Interpreter for `.lvs` custom script DSL |
| `dslCommands` | `DslCommands` | `src/dsl-commands.ts` | Commands mapped to the `.lvs` script DSL |
| `agentReminder` | `AgentReminder` | `src/agent-reminder.ts` | Scheduled agent reminders |
| `hooks` | `Hooks` | `src/hooks.ts` | Event hooks system for lifecycle hooks |

Sources: [src/application.ts:41-131](), [src/application.ts:92-131]()

---

## Component Ownership Diagram

**Application singleton component ownership**

```mermaid
graph TD
    EXT["src/extension.ts"] --> APP["Application (singleton)"]

    subgraph "Infrastructure"
        CFG["configuration: Configuration"]
        PERS["persistence: Persistence"]
        LOG["logger: Logger"]
        ARC["architect: Architect"]
        PR["prompts: Prompts"]
        DLG["dialogs: Dialogs"]
        HKS["hooks: Hooks"]
    end

    subgraph "Server Communication"
        SRV["llamaServer: LlamaServer"]
    end

    subgraph "Completion System"
        CMP["completion: Completion"]
        EXTC["extraContext: ExtraContext"]
        LRU["lruResultCache: LRUCache"]
    end

    subgraph "Context Management"
        CC["chatContext: ChatContext"]
    end

    subgraph "Chat and Editing"
        ASKAI["askAi: ChatWithAi"]
        TE["textEditor: TextEditor"]
        FE["fileEditor: FileEditor"]
        GIT["git: Git"]
    end

    subgraph "Agent System"
        LA["llamaAgent: LlamaAgent"]
        TL["tools: Tools"]
        REM["agentReminder: AgentReminder"]
        DSL["dslInterpreter: DslInterpreter"]
        DSC["dslCommands: DslCommands"]
    end

    subgraph "User Interface & Integration"
        SBAR["statusbar: Statusbar"]
        MN["menu: Menu"]
        WV["llamaWebviewProvider: LlamaWebviewProvider"]
        TG["telegramBot: TelegramBot"]
    end

    subgraph "Model and Environment Services"
        MS["modelService: ModelService"]
        HF["hfModelStrategy: HfModelStrategy"]
        LM["localModelStrategy: LocalModelStrategy"]
        EX["externalModelStrategy: ExternalModelStrategy"]
        OA["openAiCompModelStrategy: OpenAiCompModelStrategy"]
        ENV["envService: EnvService"]
        AS["agentService: AgentService"]
        ACS["agentCommandService: AgentCommandService"]
        CS["chatService: ChatService"]
        AK["apiKeyService: ApiKeyService"]
    end

    APP --> CFG
    APP --> PERS
    APP --> LOG
    APP --> ARC
    APP --> PR
    APP --> DLG
    APP --> HKS
    APP --> SRV
    APP --> CMP
    APP --> EXTC
    APP --> LRU
    APP --> CC
    APP --> ASKAI
    APP --> TE
    APP --> FE
    APP --> GIT
    APP --> LA
    APP --> TL
    APP --> REM
    APP --> DSL
    APP --> DSC
    APP --> SBAR
    APP --> MN
    APP --> WV
    APP --> TG
    APP --> MS
    APP --> HF
    APP --> LM
    APP --> EX
    APP --> OA
    APP --> ENV
    APP --> AS
    APP --> ACS
    APP --> CS
    APP --> AK
```

Sources: [src/application.ts:41-131](), [src/application.ts:92-131]()

---

## Architect: The VS Code Wiring Layer

`Architect` is owned by `Application` (`this.architect = new Architect(this)` at [src/application.ts:98]()), but its sole purpose is to translate Application components into VS Code extension points. It handles registration for commands, providers, and event listeners.

At activation, `src/extension.ts` initializes the singleton and calls `app.architect.init()` for post-registration tasks like workspace indexing and environment restoration [src/architect.ts:21-54]().

### Architect Method Map

| Architect Method | VS Code API / Hook | Component(s) Delegated To |
|-----------------|-------------------|--------------------------|
| `setOnChangeConfiguration` | `onDidChangeConfiguration` | `configuration`, `tools`, `llamaWebviewProvider`, `telegramBot`, `statusbar`, `agentReminder` [src/architect.ts:87-105]() |
| `setOnChangeActiveFile` | `onDidChangeActiveTextEditor` | `extraContext.pickChunkAroundCursor` [src/architect.ts:107-129]() |
| `registerCommandSelectNextSuggestion` | `registerCommand: selectNextSuggestion` | `completion.increaseSuggestionIndex` [src/architect.ts:131-143]() |
| `registerCommandSelectPreviousSuggestion` | `registerCommand: selectPreviousSuggestion` | `completion.decreaseSuggestionIndex` [src/architect.ts:145-157]() |
| `registerCommandAcceptFirstLine` | `registerCommand: acceptFirstLine` | `completion.insertFirstLine` [src/architect.ts:159-171]() |
| `setOnSaveDeleteFileForDb` | `onDidSaveTextDocument`, `onDidDeleteFiles` | `chatContext.udpateFileIndexing`, `chatContext.removeFileIndexing` [src/architect.ts:74-85]() |
| `init` | *(async post-registration)* | `envService`, `chatService`, `agentService`, `tools`, `chatContext`, `menu`, `persistence` [src/architect.ts:21-54]() |

Sources: [src/architect.ts:21-171](), [src/application.ts:98]()

### Architect Wiring Diagram

**Architect mapping to VS Code extension points and Application components**

```mermaid
graph LR
    ARC["architect: Architect"]

    subgraph "VS Code Extension Points"
        CMD["Commands"]
        EVTS["Event Listeners"]
    end

    subgraph "Application Components"
        CMP["completion: Completion"]
        EXTC["extraContext: ExtraContext"]
        CC["chatContext: ChatContext"]
        TL["tools: Tools"]
        ENV["envService: EnvService"]
        WV["llamaWebviewProvider: LlamaWebviewProvider"]
        TG["telegramBot: TelegramBot"]
    end

    ARC --> CMD
    ARC --> EVTS

    CMD -->|"acceptFirstLine"| CMP
    CMD -->|"selectNextSuggestion"| CMP
    EVTS -->|"onDidChangeActiveTextEditor"| EXTC
    EVTS -->|"onDidSaveTextDocument"| CC
    EVTS -->|"onDidChangeConfiguration"| TL
    EVTS -->|"onDidChangeConfiguration"| WV
    EVTS -->|"onDidChangeConfiguration"| TG
```

Sources: [src/architect.ts:74-171]()

---

## Application Runtime State

`Application` holds the currently-selected model and session state in private fields, accessed through named getter/setter methods. Setting a model or environment often triggers UI updates in the webview via `llamaWebviewProvider`.

| Private Field | Type | Getter | Setter / Mutator |
|--------------|------|--------|-----------------|
| `selectedComplModel` | `LlmModel` | `getModel(ModelType.Completion)` [src/application.ts:140-145]() | `setSelectedModel` [src/application.ts:158-165]() |
| `selectedChatModel` | `LlmModel` | `getModel(ModelType.Chat)` [src/application.ts:146-148]() | `setSelectedModel` [src/application.ts:158-165]() |
| `selectedEmbeddingsModel` | `LlmModel` | `getModel(ModelType.Embeddings)` [src/application.ts:149-151]() | `setSelectedModel` [src/application.ts:158-165]() |
| `selectedToolsModel` | `LlmModel` | `getModel(ModelType.Tools)` [src/application.ts:152-154]() | `setSelectedModel` [src/application.ts:158-165]() |
| `selectedEnv` | `Env` | `getEnv()` [src/application.ts:166-168]() | `setSelectedEnv` [src/application.ts:170-176]() |
| `selectedAgent` | `Agent` | `getAgent()` [src/application.ts:182-184]() | `setAgent` [src/application.ts:186-191]() |
| `selectedChat` | `Chat` | `getChat()` [src/application.ts:193-195]() | `setChat` [src/application.ts:197-202]() |

Sources: [src/application.ts:82-90](), [src/application.ts:140-202]()

---

## Cross-Component Communication

Communication between peers is facilitated by the shared `Application` handle. Components access peer services directly through `this.app`.

**Principal runtime communication paths between Application components**

```mermaid
graph TD
    CMP["completion: Completion"] -->|"getChunks"| EXTC["extraContext: ExtraContext"]
    CMP -->|"cache lookup"| LRU["lruResultCache: LRUCache"]
    
    LA["llamaAgent: LlamaAgent"] -->|"executeTool"| TL["tools: Tools"]
    LA -->|"postMessage"| WV["llamaWebviewProvider: LlamaWebviewProvider"]

    ARC["architect: Architect"] -->|"updateFileIndexing"| CC["chatContext: ChatContext"]
    ARC -->|"pickChunkAroundCursor"| EXTC
    
    ENV["envService: EnvService"] -->|"selectStartEnv"| MS["modelService: ModelService"]
    
    MS -->|"dispatch strategy"| HF["hfModelStrategy: HfModelStrategy"]
    MS -->|"dispatch strategy"| LM["localModelStrategy: LocalModelStrategy"]

    WV["llamaWebviewProvider: LlamaWebviewProvider"] -->|"UI state sync"| APP["Application State"]
```

Sources: [src/architect.ts:74-129](), [src/application.ts:41-131]()

---

# Page: Extension Lifecycle

# Extension Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/architect.ts](src/architect.ts)
- [src/extension.ts](src/extension.ts)
- [src/persistence.ts](src/persistence.ts)
- [src/test/suite/env-start-last-used.test.ts](src/test/suite/env-start-last-used.test.ts)

</details>



## Purpose and Scope
This page documents the technical implementation of the `llama.vscode` extension lifecycle, detailing the lazy-activation sequence, state restoration via workspace and global storage, event handler registration through the `Architect` class, runtime orchestration, and final process cleanup during deactivation.

---

## Activation and Initialization

The extension follows the standard VS Code lazy-activation model. The entry point `activate` function defined in `src/extension.ts` retrieves the `Application` service locator singleton and delegates initialization and event registration tasks to the `Architect` class.

### Application Startup Sequence

The following sequence diagram maps the high-level startup flow to the underlying code entities (`src/extension.ts`, `src/application.ts`, `src/architect.ts`, and `src/persistence.ts`).

```mermaid
sequenceDiagram
    participant VS as "VS Code Host"
    participant Ext as "src/extension.ts:activate()"
    participant App as "Application.getInstance()"
    participant Arc as "Architect:init()"
    participant Per as "Persistence"

    VS->>Ext: "activate(context)"
    Ext->>App: "getInstance(context)"
    App->>Per: "new Persistence(app, context)"
    Ext->>Arc: "init()"
    
    rect rgb(240, 240, 240)
    Note over Arc, Per: State Restoration
    Arc->>Per: "getGlobalValue('isFirstStart')"
    Arc->>Per: "getGlobalValue(PERSISTENCE_KEYS.EXTENSION_VERSION)"
    Arc->>Per: "getValue(PERSISTENCE_KEYS.SELECTED_ENV)"
    Arc->>Per: "getValue(PERSISTENCE_KEYS.SELECTED_CHAT)"
    Arc->>Per: "getValue(PERSISTENCE_KEYS.SELECTED_AGENT)"
    end

    Arc->>Arc: "indexWorspaceFiles()"
    Arc->>Arc: "installUpgradeLlamaCpp()"
    Arc->>Arc: "restoreLastUsedEnv()"
    
    Note over Arc: Component & Provider Wiring
    Arc->>VS: "registerCommand(...)"
    Arc->>VS: "registerInlineCompletionItemProvider(...)"
```

**Sources:**
- `Application` instantiation and command wiring: [src/extension.ts:4-38]()
- `Architect.init` lifecycle orchestration: [src/architect.ts:21-54]()
- `Persistence` state accessors: [src/persistence.ts:14-17]()

### State Restoration Logic
The `Architect.init()` routine manages version migrations and session recovery [src/architect.ts:21-54]():
1. **Version Tracking**: Compares the extension version retrieved from the package manifest against `PERSISTENCE_KEYS.EXTENSION_VERSION` stored in `globalState` [src/architect.ts:29-36]().
2. **Environment Auto-start**: Evaluates `env_start_last_used` configuration via `restoreLastUsedEnv()` to optionally start the last active `Env` configuration [src/architect.ts:39-42]().
3. **Session Recovery**: Restores active chat threads via `PERSISTENCE_KEYS.SELECTED_CHAT` and re-selects the active agent using `PERSISTENCE_KEYS.SELECTED_AGENT` [src/architect.ts:43-52]().

**Sources:**
- `Architect.init` implementation: [src/architect.ts:21-54]()
- `restoreLastUsedEnv` implementation: [src/architect.ts:56-72]()

---

## Command and Provider Registration

The `Architect` class acts as the centralized registry for all VS Code commands, language providers, and workspace listeners, bridging VS Code extension host events to the internal `Application` subsystems.

| Category | Architect Method / Listener | Target Code Entity |
| :--- | :--- | :--- |
| **Completions** | `setCompletionProvider` | `app.completion.getCompletionItems` [src/extension.ts:9]() |
| **UI Webview** | `registerWebviewProvider` | `LlamaWebviewProvider` [src/extension.ts:33]() |
| **File Indexing** | `setOnSaveDeleteFileForDb` | `app.chatContext.udpateFileIndexing` [src/architect.ts:75-77]() |
| **Configuration** | `setOnChangeConfiguration` | `app.configuration.updateOnEvent` [src/architect.ts:87-90]() |
| **Active Editor** | `setOnChangeActiveFile` | `app.extraContext.pickChunkAroundCursor` [src/architect.ts:107-115]() |

**Sources:**
- Command and provider registrations in extension entry point: [src/extension.ts:7-38]()
- Event listener handlers in `Architect`: [src/architect.ts:74-129]()

---

## Runtime Lifecycle Management

Once initialization completes, the extension operates via event-driven subsystems managed inside `Architect`:

### Workspace Indexing and RAG Updates
File modification events trigger automatic database updates for retrieval-augmented generation (RAG) and context assembly:
- **Save Operations**: `onDidSaveTextDocument` invokes `app.chatContext.udpateFileIndexing()` [src/architect.ts:75-77]().
- **Deletion Operations**: `onDidDeleteFiles` invokes `app.chatContext.removeFileIndexing()` [src/architect.ts:81-83]().

### Configuration Synchronization
The `setOnChangeConfiguration` listener detects modifications to workspace settings (`llama-vscode.*`), updating services dynamically without requiring an extension host restart:
- **RAG Settings**: Re-indexes workspace files if vector parameters change [src/architect.ts:91-94]().
- **Tools Settings**: Re-initializes tool execution registries via `app.tools.init()` [src/architect.ts:95]().
- **Telegram Bot**: Starts or stops the Telegram bot service based on `telegram_bot_enabled` [src/architect.ts:97-100]().

**Sources:**
- `setOnSaveDeleteFileForDb`: [src/architect.ts:74-85]()
- `setOnChangeConfiguration`: [src/architect.ts:87-105]()

---

## Deactivation and Cleanup

When the extension host shuts down or the extension is disabled, VS Code invokes the exported `deactivate` function. This hook guarantees that background `llama.cpp` server subprocesses do not become orphaned.

```mermaid
graph TD
    subgraph "Extension Host Space"
        Deactivate["deactivate() src/extension.ts"]
    end

    subgraph "LlamaServer Subsystem"
        KillFim["llamaServer.killFimCmd()"]
        KillChat["llamaServer.killChatCmd()"]
        KillEmb["llamaServer.killEmbeddingsCmd()"]
        KillTools["llamaServer.killToolsCmd()"]
        KillCmd["llamaServer.killCommandCmd()"]
    end

    subgraph "Operating System Processes"
        Proc1["llama-server (FIM)"]
        Proc2["llama-server (Chat)"]
        Proc3["llama-server (Embeddings)"]
        Proc4["llama-server (Tools)"]
    end

    Deactivate --> KillFim & KillChat & KillEmb & KillTools & KillCmd
    KillFim -.-> Proc1
    KillChat -.-> Proc2
    KillEmb -.-> Proc3
    KillTools -.-> Proc4
```

The deactivation handler explicitly terminates process handles associated with each model server role:
- **FIM Service**: `app.llamaServer.killFimCmd()` [src/extension.ts:45]()
- **Chat Service**: `app.llamaServer.killChatCmd()` [src/extension.ts:46]()
- **Embeddings Service**: `app.llamaServer.killEmbeddingsCmd()` [src/extension.ts:47]()
- **Tools Service**: `app.llamaServer.killToolsCmd()` [src/extension.ts:48]()
- **Command Service**: `app.llamaServer.killCommandCmd()` [src/extension.ts:49]()

**Sources:**
- Deactivation handler: [src/extension.ts:43-50]()

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/completion.ts](src/completion.ts)
- [src/llama-agent.ts](src/llama-agent.ts)
- [src/llama-server.ts](src/llama-server.ts)

</details>



This document traces the technical data flow through the three primary workflows of the `llama.vscode` extension: **FIM (Fill-In-the-Middle) Completion**, **Chat and Edit**, and the **Llama Agent** tool-calling loop.

## 1. FIM Completion Flow (Keypress to Suggestion)

The FIM flow is a low-latency pipeline that triggers as the user types. It gathers local document context and global extra context to request a code completion from the LLM, bridging user keystrokes in Natural Language Space to code generation functions in Code Entity Space.

### Diagram: FIM Completion Pipeline
```mermaid
graph TD
    UserAction["User Keypress / Manual Trigger"] --> Architect["Architect.setCompletionProvider"]
    Architect --> Comp["Completion.getCompletionItems"]
    
    subgraph Context_Gathering ["Context Gathering Space"]
        Comp --> UtilsP["Utils.getPrefixLines"]
        Comp --> UtilsS["Utils.getSuffixLines"]
        Comp --> Extra["ExtraContext.chunks"]
    end

    Comp --> CacheCheck{"lruResultCache.getHash"}
    CacheCheck -- "Hit" --> Process["Completion.updateSuggestion"]
    CacheCheck -- "Miss" --> Server["LlamaServer.getFIMCompletion"]

    subgraph Backend_Execution ["Code Entity Space (Server)"]
        Server --> Payload["LlamaServer.createRequestPayload"]
        Payload --> Backend["llama.cpp /infill OR OpenAI /completions"]
        Backend --> Response["LlamaResponse"]
    end

    Response --> Comp
    Comp --> CacheStore["lruResultCache.put"]
    CacheStore --> Process
    Process --> Final["vscode.InlineCompletionItem"]
    Final --> UI["VS Code Ghost Text UI"]
```
Sources:
- [src/completion.ts:27-140]()
- [src/llama-server.ts:186-211]()

### Technical Implementation
1.  **Trigger**: `Architect` registers the completion provider using `vscode.languages.registerInlineCompletionItemProvider` [src/completion.ts:27-32]().
2.  **Context Assembly**: `Completion.getCompletionItems` extracts `n_prefix` and `n_suffix` lines around the cursor [src/completion.ts:55-56](). It also includes `ExtraContext.chunks`, which are gathered from recent clipboard actions and editor changes [src/completion.ts:136-136]().
3.  **Caching**: A hash is generated via `lruResultCache.getHash()` from the prefix, suffix, and current line prompt [src/completion.ts:79-80](). If a hit occurs, the network request is skipped.
4.  **Payload**: `LlamaServer.createRequestPayload` constructs a JSON payload containing `input_prefix`, `input_suffix`, and `input_extra` [src/llama-server.ts:186-211]().
5.  **Filtering**: `shouldDiscardSuggestion` removes completions that are empty, only whitespace, or duplicate existing code [src/completion.ts:109-115]().

Sources:
- [src/completion.ts:27-140]()
- [src/llama-server.ts:186-211]()

---

## 2. Chat and Edit Flow (Prompt to Diff)

This workflow handles high-level user instructions to modify existing code. It bridges Natural Language Space (the user's intent expressed as text instructions) to Code Entity Space (the specific code lines in a target file).

### Diagram: Chat and Edit Workflow
```mermaid
sequenceDiagram
    participant User as "User Natural Language Input"
    participant TE as "TextEditor"
    participant LS as "LlamaServer"
    participant VS as "VS Code Diff Engine"
    
    User->>TE: Select Code + "Edit with AI"
    TE->>TE: expandSelectionToFullLines()
    User->>TE: Input Instruction (e.g., "Refactor to async")
    
    TE->>LS: getChatEditCompletion(prompt, selectedText, context)
    Note over LS: Uses CHAT_EDIT_TEXT prompt template
    LS-->>TE: Returns LlamaChatResponse (Markdown/Code)
    
    TE->>TE: removeFirstAndLastLinesIfBackticks()
    TE->>TE: addLeadingSpaces() (Preserve Indentation)
    
    TE->>VS: vscode.commands.executeCommand('vscode.diff')
    Note right of VS: Shows Original vs. Suggestion
    
    User->>TE: Accept Suggestion (Tab)
    TE->>TE: currentEditor.edit()
```
Sources:
- [src/llama-server.ts:1-211]()

### Technical Implementation
1.  **Selection**: `TextEditor` captures the user's highlighted block and expands it to full lines to ensure syntactical consistency.
2.  **Context**: Surrounding code lines are gathered to provide context for the edit operation.
3.  **Refinement**: The LLM response is cleaned by `Utils.removeFirstAndLastLinesIfBackticks` to extract pure code blocks.
4.  **Indentation**: The extension calculates indentation offsets from the original selection and reapplies them to the AI's response via `Utils.addLeadingSpaces`.

Sources:
- [src/llama-server.ts:1-211]()

---

## 3. Llama Agent Flow (Tool-Calling Loop)

The Agent workflow is an iterative, bounded tool-calling loop where the LLM interacts with the workspace via registered tools.

### Diagram: Llama Agent Execution Loop
```mermaid
graph TD
    subgraph Agent_Loop ["Agent Execution Loop"]
        Start["User Query / Natural Language Prompt"] --> Init["LlamaAgent.resetMessages"]
        Init --> System["Load systemInstruction + Rules (AGENTS.md)"]
        System --> PromptPre["LlamaAgent.preprocessCommandPrompt"]
        PromptPre --> Call["LlamaServer.getToolsCompletion"]
        
        Call --> Response{"Tool Call Detected?"}
        
        Response -- "Yes" --> ToolExec["Tools.execute(tool_name, args)"]
        ToolExec --> ToolResult["Capture Output (Stdout/File Content)"]
        ToolResult --> Call
        
        Response -- "No" --> Finish["Final Response to Webview"]
    end

    subgraph Code_Entity_Space ["Code Entity Space (Tools Integration)"]
        ToolExec --> T1["readFileTool"]
        ToolExec --> T2["editFileTool"]
        ToolExec --> T3["runTerminalCommandTool"]
        ToolExec --> T4["searchSourceTool (BM25/RAG)"]
    end
```
Sources:
- [src/llama-agent.ts:66-148]()
- [src/llama-server.ts:24-43]()

### Technical Implementation
1.  **System Initialization**: `LlamaAgent.resetMessages` builds the system prompt from the selected agent's instructions, tool definitions, workspace folder path, and auto-memory files [src/llama-agent.ts:99-148]().
2.  **Command Preprocessing**: `LlamaAgent.preprocessCommandPrompt` evaluates inline shell commands matching `!{...}` inside prompts using terminal feedback [src/llama-agent.ts:66-97]().
3.  **Tool Execution Loop**: `LlamaServer.getToolsCompletion` requests completions containing tool calls (`tool_calls`) [src/llama-server.ts:24-43](). Each tool call is dispatched to the tool subsystem to interact with the VS Code API or local filesystem.

Sources:
- [src/llama-agent.ts:66-148]()
- [src/llama-server.ts:24-43]()

---

# Page: Core Components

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

# Page: Application and Architect

# Application and Architect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application.ts](src/application.ts)
- [src/architect.ts](src/architect.ts)

</details>



This page documents the two classes that form the structural backbone of the extension: `Application` [src/application.ts:41]() and `Architect` [src/architect.ts:13](). `Application` is the singleton service locator that owns and instantiates every runtime component. `Architect` is the wiring layer that registers all VS Code commands, providers, and event listeners on behalf of those components.

For the extension lifecycle sequence (what happens in order during activation and deactivation), see [Extension Lifecycle](#2.2). For a broader view of how components relate to each other, see [Component Hierarchy](#2.1).

---

## Application

`Application` [src/application.ts:41]() is the central object of the extension. It is constructed once via the static `getInstance` factory method [src/application.ts:133-138]() and never reconstructed. Every other component receives `Application` as a constructor argument and calls back into it to reach peer components—the classic service-locator pattern.

### Singleton Instantiation

The private constructor [src/application.ts:92-131]() and static `instance` field [src/application.ts:43]() enforce a single instance per VS Code session. `getInstance` [src/application.ts:133-138]() is called exactly once from `activate()` in `src/extension.ts`.

### Owned Components

The following table lists every field `Application` declares and the corresponding class and source file.

| Field | Class | Source file |
|---|---|---|
| `configuration` | `Configuration` | `src/configuration.ts` |
| `llamaServer` | `LlamaServer` | `src/llama-server.ts` |
| `extraContext` | `ExtraContext` | `src/extra-context.ts` |
| `lruResultCache` | `LRUCache` | `src/lru-cache.ts` |
| `architect` | `Architect` | `src/architect.ts` |
| `statusbar` | `Statusbar` | `src/statusbar.ts` |
| `menu` | `Menu` | `src/menu.ts` |
| `completion` | `Completion` | `src/completion.ts` |
| `logger` | `Logger` | `src/logger.ts` |
| `askAi` | `ChatWithAi` | `src/chat-with-ai.ts` |
| `textEditor` | `TextEditor` | `src/text-editor.ts` |
| `fileEditor` | `FileEditor` | `src/file-editor.ts` |
| `chatContext` | `ChatContext` | `src/chat-context.ts` |
| `prompts` | `Prompts` | `src/prompts.ts` |
| `git` | `Git` | `src/git.ts` |
| `tools` | `Tools` | `src/tools.ts` |
| `llamaAgent` | `LlamaAgent` | `src/llama-agent.ts` |
| `llamaWebviewProvider` | `LlamaWebviewProvider` | `src/llama-webview-provider.ts` |
| `persistence` | `Persistence` | `src/persistence.ts` |
| `hfModelStrategy` | `HfModelStrategy` | `src/services/hf-model-strategy.ts` |
| `localModelStrategy` | `LocalModelStrategy` | `src/services/local-model-strategy.ts` |
| `externalModelStrategy` | `ExternalModelStrategy` | `src/services/external-model-strategy.ts` |
| `openAiCompModelStrategy` | `OpenAiCompModelStrategy` | `src/services/openai-comp-model-strategy.ts` |
| `modelService` | `ModelService` | `src/services/model-service.ts` |
| `envService` | `EnvService` | `src/services/env-service.ts` |
| `agentService` | `AgentService` | `src/services/agent-service.ts` |
| `agentCommandService` | `AgentCommandService` | `src/services/agent-command-service.ts` |
| `chatService` | `ChatService` | `src/services/chat-service.ts` |
| `apiKeyService` | `ApiKeyService` | `src/services/api-key-service.ts` |
| `llamaChatModelProvider` | `LlamaChatModelProvider` | `src/llama-chat-model-provider.ts` |
| `dialogs` | `Dialogs` | `src/dialogs.ts` |
| `telegramBot` | `TelegramBot` | `src/telegram-bot.ts` |
| `dslInterpreter` | `DslInterpreter` | `src/dsl-interpreter.ts` |
| `dslCommands` | `DslCommands` | `src/dsl-commands.ts` |
| `agentReminder` | `AgentReminder` | `src/agent-reminder.ts` |
| `hooks` | `Hooks` | `src/hooks.ts` |

Sources: [src/application.ts:41-131]()

> **Note on initialization order** — The model strategy fields (`hfModelStrategy`, `localModelStrategy`, `externalModelStrategy`, `openAiCompModelStrategy`) are constructed before `modelService` because `ModelService` references them during its own construction [src/application.ts:114-118]().

### Runtime State

`Application` tracks currently selected models, environments, agents, and chats in private fields [src/application.ts:82-90](). Mutations execute via typed accessors and update views accordingly.

**Selected model state fields:**

| Private field | Type | Accessor pair |
|---|---|---|
| `selectedComplModel` | `LlmModel` | `getModel(ModelType.Completion)` / `setSelectedModel` |
| `selectedChatModel` | `LlmModel` | `getModel(ModelType.Chat)` / `setSelectedModel` |
| `selectedEmbeddingsModel` | `LlmModel` | `getModel(ModelType.Embeddings)` / `setSelectedModel` |
| `selectedToolsModel` | `LlmModel` | `getModel(ModelType.Tools)` / `setSelectedModel` |
| `selectedEnv` | `Env` | `getEnv` / `setSelectedEnv` |
| `selectedAgent` | `Agent` | `getAgent` / `setAgent` |
| `selectedChat` | `Chat` | `getChat` / `setChat` |
| `modelState` | `Map<string, string>` | `getModelState` / `setModelState` |

Sources: [src/application.ts:82-157]()

**Application Object Graph and Initialization (`src/application.ts`):**

```mermaid
graph TD
    EXT["extension.ts:activate()"] -->|"getInstance(context)"| APP["Application:Application (src/application.ts)"]
    APP -->|"new Configuration()"| CONF["Configuration:configuration"]
    APP -->|"new LlamaServer(this)"| SRV["LlamaServer:llamaServer"]
    APP -->|"new ExtraContext(this)"| CTX["ExtraContext:extraContext"]
    APP -->|"new LRUCache()"| CACHE["LRUCache:lruResultCache"]
    APP -->|"new Architect(this)"| ARCH["Architect:architect"]
    APP -->|"new ModelService(this)"| MSVC["ModelService:modelService"]
    MSVC -->|"depends on"| HFS["HfModelStrategy:hfModelStrategy"]
    MSVC -->|"depends on"| LOC["LocalModelStrategy:localModelStrategy"]
    APP -->|"new LlamaAgent(this)"| AGENT["LlamaAgent:llamaAgent"]
    APP -->|"new LlamaWebviewProvider()"| WEB["LlamaWebviewProvider:llamaWebviewProvider"]
```
Sources: [src/application.ts:92-131]()

---

## Architect

`Architect` [src/architect.ts:13]() receives the `Application` instance at construction [src/architect.ts:16-18]() and coordinates command, provider, and listener registrations.

### Registration Methods and Event Listeners

`Architect` registers workspace handlers, active file watchers, configuration change listeners, and command mappings.

| Method / Listener | VS Code API / Trigger | Delegates to |
|---|---|---|
| `setOnSaveDeleteFileForDb` | `workspace.onDidSaveTextDocument`, `workspace.onDidDeleteFiles` | `app.chatContext` [src/architect.ts:74-85]() |
| `setOnChangeConfiguration` | `workspace.onDidChangeConfiguration` | `app.configuration`, `app.tools`, `app.llamaWebviewProvider`, `app.telegramBot`, `app.agentReminder` [src/architect.ts:87-105]() |
| `setOnChangeActiveFile` | `window.onDidChangeActiveTextEditor` | `app.extraContext.pickChunkAroundCursor` [src/architect.ts:107-129]() |
| `registerCommandSelectNextSuggestion` | `extension.selectNextSuggestion` | `app.completion` [src/architect.ts:131-140]() |

Sources: [src/architect.ts:74-140]()

### `init()` — Startup Sequence

`architect.init()` [src/architect.ts:21-54]() executes application-level startup logic after providers are registered.

**Architect Initialization Sequence (`src/architect.ts`):**

```mermaid
flowchart TD
    INIT["Architect.init() (src/architect.ts:21)"] --> IDX["this.indexWorspaceFiles() (src/architect.ts:23)"]
    IDX --> FIRST{"persistence.getGlobalValue('isFirstStart') (src/architect.ts:24)"}
    FIRST -->|"true"| MENU["this.app.menu.showHowToUseLlamaVscode() (src/architect.ts:26)"]
    MENU --> UPGRADE["this.installUpgradeLlamaCpp() (src/architect.ts:37)"]
    FIRST -->|"false"| UPGRADE
    UPGRADE --> RESTORE["this.restoreLastUsedEnv() (src/architect.ts:39)"]
    RESTORE --> CHAT["persistence.getValue(SELECTED_CHAT) (src/architect.ts:43)"]
    CHAT --> AGENT["persistence.getValue(SELECTED_AGENT) (src/architect.ts:45)"]
    AGENT --> TOOLS["this.app.tools.init() (src/architect.ts:53)"]
```
Sources: [src/architect.ts:21-54]()

### `installUpgradeLlamaCpp` — Binary Verification

This verification routine runs `llama-server --version` in a terminal to check binary presence and version status, prompting the user for installation or upgrade when necessary [src/architect.ts:37]().

Sources: [src/architect.ts:37](), [src/architect.ts:486-535]()

---

## Design Patterns

| Pattern | Implementation | Role |
|---|---|---|
| **Singleton** | `Application.getInstance()` [src/application.ts:133-138]() | Single state container per VS Code session. |
| **Service Locator** | Component constructors accept `Application` [src/application.ts:94-130]() | Decouples subsystems while granting access to sibling services. |
| **Separation of Concerns** | `Application` stores state; `Architect` wires extensions [src/architect.ts:13]() | Isolates VS Code registration glue from domain logic. |

Sources: [src/application.ts:92-138](), [src/architect.ts:13-18]()

---

# Page: LlamaServer

# LlamaServer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/language-model-token-limits.ts](src/language-model-token-limits.ts)
- [src/llama-chat-model-provider.ts](src/llama-chat-model-provider.ts)
- [src/llama-server.ts](src/llama-server.ts)
- [src/logger.ts](src/logger.ts)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

`LlamaServer` is the primary HTTP communication layer between the extension and all language model backends. It handles four distinct interaction modes — Fill-In-the-Middle (FIM) completion, chat completion, embeddings, and agent/tool-calling streaming — and manages the VS Code terminal processes used to launch local `llama-server` instances.

This document covers the `LlamaServer` class in full [src/llama-server.ts:111-855](), along with related runtime helpers for token limits and budgeting [src/language-model-token-limits.ts:1-264](). For inline completion request serialization and caching, see page 3.3 (Completion System). For context gathering that feeds into requests, see page 3.4 (Context Management).

Sources: [src/llama-server.ts:111-855](), [src/language-model-token-limits.ts:1-264]()

## Architecture Overview

`LlamaServer` is instantiated by `Application` (see page 3.1) and holds a back-reference to it for reading configuration, persistence credentials, and active models [src/llama-server.ts:111-140](). It uses `axios` for HTTP communication and `vscode.Terminal` for process management [src/llama-server.ts:1-10]().

Diagram 1 bridges natural language subsystem concepts to the underlying TypeScript classes (`Application`, `LlamaServer`, `LlamaChatModelProvider`), illustrating how the server orchestrates model requests and terminal processes.

### Diagram 1: Subsystem-to-Code Entity Mapping for LlamaServer

```mermaid
classDiagram
    class "Application (Application Singleton)" as Application {
        +llamaServer: LlamaServer
        +configuration: Configuration
        +persistence: Persistence
        +tools: Tools
        +getComplModel() LlmModel
        +getChatModel() LlmModel
        +getEmbeddingsModel() LlmModel
        +getToolsModel() LlmModel
    }

    class "LlamaServer (HTTP & Terminal Manager)" as LlamaServer {
        -app: Application
        -vsCodeFimTerminal: Terminal
        -vsCodeChatTerminal: Terminal
        -vsCodeEmbeddingsTerminal: Terminal
        -vsCodeTrainTerminal: Terminal
        -vsCodeCommandTerminal: Terminal
        -vsCodeToolsTerminal: Terminal
        +getFIMCompletion()
        +getChatCompletion()
        +getChatEditCompletion()
        +getAgentCompletion()
        +getEmbeddings()
        +updateExtraContext()
        +checkHealth()
        +executeCommandWithTerminalFeedback()
    }

    class "LlamaChatModelProvider (VS Code LM API)" as LlamaChatModelProvider {
        -app: Application
        +provideLanguageModelChatResponse()
        +provideLanguageModelChatInformation()
    }

    Application --> LlamaServer : "owns (this.llamaServer)"
    LlamaChatModelProvider --> Application : "reads config and models"
```

### Request Routing Overview

```mermaid
flowchart LR
    LS["LlamaServer [src/llama-server.ts:111]"]

    subgraph "Endpoints (llama.cpp / OpenAI-compatible)"
        EP1["/infill"]
        EP2["/v1/chat/completions (chat)"]
        EP3["/v1/chat/completions (tools/agent)"]
        EP4["/v1/embeddings"]
        EP5["/health"]
    end

    LS -- "getFIMCompletion" --> EP1
    LS -- "updateExtraContext" --> EP1
    LS -- "getChatCompletion\ngetChatEditCompletion" --> EP2
    LS -- "getAgentCompletion" --> EP3
    LS -- "getEmbeddings" --> EP4
    LS -- "checkHealth" --> EP5
```

Sources: [src/llama-server.ts:111-140](), [src/application.ts:1-50]()

## Response Interfaces and Token Budgeting

`LlamaServer` defines type interfaces for tool responses and embeddings [src/llama-server.ts:24-67](), while token limits and context budgeting are governed by helper functions in `src/language-model-token-limits.ts` [src/language-model-token-limits.ts:1-264]().

| Interface / Module | Purpose | Key Fields / Functions |
|---|---|---|
| `LlamaToolsResponse` | Typed tool-calling response | `choices[0].message.content`, `choices[0].message.tool_calls`, `finish_reason` [src/llama-server.ts:24-43]() |
| `LlamaEmbeddingsResponse` | Embeddings vector payload | `data[0].embedding` (number[]), `usage.prompt_tokens` [src/llama-server.ts:53-67]() |
| `language-model-token-limits.ts` | Context window & budgeting | `resolveModelTokenLimits`, `resolveRequestMaxOutputTokens`, `estimateTokenCount` [src/language-model-token-limits.ts:13-194]() |

Token limits are resolved dynamically against runtime props fetched from `/props` or configuration overrides [src/language-model-token-limits.ts:64-127]().

Sources: [src/llama-server.ts:24-67](), [src/language-model-token-limits.ts:13-194]()

## Model Property Resolution

Before issuing HTTP requests, `LlamaServer` resolves endpoints, model identifiers, and authorization configs via private helpers [src/llama-server.ts:784-835]().

- `getComplModelProperties()` — reads `app.getComplModel()`, falling back to `configuration.endpoint` and `configuration.axiosRequestConfigCompl` [src/llama-server.ts:784-807]().
- `getChatModelProperties()` — reads `app.getChatModel()`, falling back to `configuration.endpoint_tools` [src/llama-server.ts:809-835]().

Both methods inject `Bearer` tokens when `isKeyRequired` is true, retrieving keys from `app.persistence.getApiKey()` [src/llama-server.ts:796-801](), [src/llama-server.ts:823-828]().

### Diagram 2: Model Property Resolution Flow

```mermaid
flowchart TD
    A["getComplModelProperties() [src/llama-server.ts:784]"] --> B{"selectedComplModel\n.endpoint set?"}
    B -- "Yes" --> C["use selectedComplModel.endpoint\nuse selectedComplModel.aiModel"]
    B -- "No" --> D["use configuration.endpoint\nuse configuration.ai_model"]
    C --> E{"isKeyRequired?"}
    E -- "Yes" --> F["inject Bearer token\nfrom persistence.getApiKey()"]
    E -- "No" --> G["use axiosRequestConfigCompl"]
    F --> H["return {endpoint, model, requestConfig}"]
    G --> H
    D --> H
```

Sources: [src/llama-server.ts:784-835]()

## Model Interaction Methods

### `getFIMCompletion`
Executes Fill-In-the-Middle requests. Dispatches to `handleOpenAICompletion` if `configuration.use_openai_endpoint` is active; otherwise POSTs to `{endpoint}/infill` [src/llama-server.ts:306-346]().

Parameters: `inputPrefix`, `inputSuffix`, `prompt`, `chunks`, `nindent`  
Returns: `LlamaResponse | undefined` [src/llama-server.ts:311-318]()

---

### `getChatCompletion` and `getChatEditCompletion`
- `getChatCompletion`: POSTs single-turn chat payloads to `{endpoint}/{ai_api_version}/chat/completions` [src/llama-server.ts:367-379]().
- `getChatEditCompletion`: Renders `CHAT_EDIT_TEXT` prompt templates with `instructions` and `originalText` for inline AI editing [src/llama-server.ts:348-365]().

---

### `getAgentCompletion`
Supports two execution modes based on `isSummarization`:
1. **Summarization mode**: calls `createGetSummaryRequestPayload` for non-streaming text summarization [src/llama-server.ts:391-404]().
2. **Agent / Tool-calling mode**: calls `createToolsRequestPayload` (incorporating `app.tools`) and opens a streaming connection (`responseType: 'stream'`) [src/llama-server.ts:406-435]().

It parses Server-Sent Events (SSE) incrementally, accumulating content deltas and tool calls, invoking `onDelta` callbacks for live UI updates [src/llama-server.ts:446-515]().

### Diagram 3: Agent Completion Streaming Sequence

```mermaid
sequenceDiagram
    participant "LlamaAgent" as Caller
    participant "LlamaServer" as M
    participant "axios" as AX
    participant "llama-server" as SRV

    Caller->>M: "getAgentCompletion(messages, false, onDelta, abortSignal) [src/llama-server.ts:381]"
    M->>M: "createToolsRequestPayload()"
    M->>AX: "POST /v1/chat/completions (stream)"
    AX->>SRV: "HTTP request"
    SRV-->>AX: "SSE stream data: {...}"
    loop "SSE Chunk Iteration"
        AX-->>M: "data event"
        M->>M: "parse JSON & accumulate tool_calls"
        M->>Caller: "onDelta(delta.content)"
    end
    SRV-->>AX: "data: [DONE]"
    AX-->>M: "end event"
    M-->>Caller: "resolve LlamaToolsResponse"
```

Sources: [src/llama-server.ts:306-520]()

---

### `getEmbeddings` and `updateExtraContext`
- `getEmbeddings`: POSTs to `{endpoint}/v1/embeddings` to retrieve embedding vectors for semantic search and re-ranking [src/llama-server.ts:539-579]().
- `updateExtraContext`: Sends a fire-and-forget POST to `/infill` with `n_predict: 0` to warm the server KV cache with context chunks [src/llama-server.ts:524-537]().

Sources: [src/llama-server.ts:524-579]()

## Request Payload Builders and Thought Filtering

All payloads are constructed via dedicated private methods [src/llama-server.ts:108-304]() and filtered for reasoning tokens:
- `stripThoughts(content)`: Removes reasoning tags (``) using regular expressions [src/llama-server.ts:178-196]().
- `filterThoughtFromMsgs(messages)`: Strips thoughts from assistant messages prior to agent prompt submission [src/llama-server.ts:211-219]().

Sources: [src/llama-server.ts:108-304]()

## Terminal Process Management

`LlamaServer` maintains VS Code terminal instances for managing external process lifecycles [src/llama-server.ts:39-44]().

| Field | Terminal Name | Shell Method | Kill Method |
|---|---|---|---|
| `vsCodeFimTerminal` | `llama.cpp Completion Terminal` | `shellFimCmd` [src/llama-server.ts:581]() | `killFimCmd` [src/llama-server.ts:678]() |
| `vsCodeChatTerminal` | `llama.cpp Chat Terminal` | `shellChatCmd` [src/llama-server.ts:592]() | `killChatCmd` [src/llama-server.ts:679]() |
| `vsCodeEmbeddingsTerminal` | `llama.cpp Embeddings Terminal` | `shellEmbeddingsCmd` [src/llama-server.ts:598]() | `killEmbeddingsTerminal` [src/llama-server.ts:680]() |
| `vsCodeToolsTerminal` | `llama.cpp Tools Terminal` | `shellToolsCmd` [src/llama-server.ts:604]() | `killToolsCmd` [src/llama-server.ts:681]() |

`executeCommandWithTerminalFeedback` executes shell commands via `child_process.exec` while echoing output back to the `llama-vscode Command Terminal` [src/llama-server.ts:747-782]().

Sources: [src/llama-server.ts:39-44](), [src/llama-server.ts:581-782]()

## Health Checks

`checkHealth(endpoint, config)` performs a `GET` request to `{endpoint}/health`, verifying that the underlying model server is active and returning `STATUS_OK (200)` [src/llama-server.ts:837-854]().

Sources: [src/llama-server.ts:837-854]()

---

# Page: Completion System

# Completion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/completion.ts](src/completion.ts)
- [src/lru-cache.ts](src/lru-cache.ts)
- [src/statusbar.ts](src/statusbar.ts)

</details>



## Overview

The Completion System is responsible for generating, processing, and displaying AI-powered code completions in the VS Code editor. It acts as a bridge between the VS Code `InlineCompletionItemProvider` API and the `LlamaServer`. The system features a sophisticated multi-level LRU cache, sliding-window prefix fallback for partial matches, speculative future caching to hide latency, and a heuristic filter to discard redundant suggestions [src/completion.ts:16-139]().

For information about the server that powers these completions, see page 3.2. For details on how the system gathers additional context, see page 3.4.

Sources: [src/completion.ts:16-139]()

## Architecture Overview

The Completion System centers around the `Completion` class in `src/completion.ts`, which orchestrates the lifecycle of an inline suggestion [src/completion.ts:16]().

**Key code entities:**

| Symbol | File | Role |
|--------|------|------|
| `Completion` | [src/completion.ts:16]() | Main class; implements the inline completion provider logic. |
| `CompletionDetails` | [src/completion.ts:7-14]() | Interface capturing the state of the last shown suggestion for partial-accept commands. |
| `LRUCache` | [src/lru-cache.ts:3]() | Fixed-capacity SHA-256-keyed completion cache. |
| `LlamaServer.getFIMCompletion` | [src/llama-server.ts]() | Executes the HTTP Fill-In-the-Middle (FIM) request to the backend. |

**Completion class fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `isRequestInProgress` | `boolean` | Serializes concurrent completion requests to prevent server flooding [src/completion.ts:18](). |
| `isForcedNewRequest` | `boolean` | When `true`, bypasses the LRU cache for the next request [src/completion.ts:19](). |
| `lastCompletion` | `CompletionDetails` | Stores the current set of suggestions for navigation and partial acceptance [src/completion.ts:20](). |

**Wiring into VS Code:**

The `Architect` class registers `Completion.getCompletionItems` as the inline completion provider during extension activation. The `Application` singleton owns the `Completion` instance and the shared `lruResultCache` [src/completion.ts:22-24]().

**Architecture diagram: `Completion` class relationships**

```mermaid
graph TD
    VSCode["vscode.InlineCompletionItemProvider"] --> getCompletionItems["Completion.getCompletionItems"]
    getCompletionItems --> lruResultCache["Application.lruResultCache"]
    getCompletionItems --> getFIMCompletion["LlamaServer.getFIMCompletion"]
    getCompletionItems --> shouldDiscardSuggestion["Completion.shouldDiscardSuggestion"]
    getCompletionItems --> cacheFutureSuggestion["Completion.cacheFutureSuggestion"]
    getCompletionItems --> cacheFutureAcceptLineSuggestion["Completion.cacheFutureAcceptLineSuggestion"]
    getFIMCompletion --> extraContext["Application.extraContext.chunks"]
    cacheFutureSuggestion --> lruResultCache
    cacheFutureAcceptLineSuggestion --> lruResultCache
    getCompletionItems --> lastCompletion["Completion.lastCompletion"]
```

Sources: [src/completion.ts:1-24](), [src/lru-cache.ts:3-13]()

## Completion Request Flow

The `getCompletionItems` method [src/completion.ts:27]() is the primary entry point. It manages debouncing, serialization, context assembly, and result processing.

**Sequence: `getCompletionItems` execution**

```mermaid
sequenceDiagram
    participant VSCode as "vscode.InlineCompletionContext"
    participant getCompletionItems as "Completion.getCompletionItems"
    participant getCachedCompletion as "Completion.getCachedCompletion"
    participant lruResultCache as "LRUCache"
    participant getFIMCompletion as "LlamaServer.getFIMCompletion"
    participant shouldDiscardSuggestion as "Completion.shouldDiscardSuggestion"

    VSCode->>getCompletionItems: "trigger"
    getCompletionItems->>getCompletionItems: "check auto mode, wait if isRequestInProgress"
    getCompletionItems->>getCompletionItems: "build inputPrefix, inputSuffix, prompt"
    getCompletionItems->>getCachedCompletion: "lookup by hash"
    alt "cache hit"
        getCachedCompletion->>lruResultCache: "get(hashKey)"
        lruResultCache-->>getCachedCompletion: "string[]"
        getCachedCompletion-->>getCompletionItems: "completions[]"
    else "cache miss"
        getCompletionItems->>getFIMCompletion: "getFIMCompletion(inputPrefix, inputSuffix, prompt, chunks, nindent)"
        getFIMCompletion-->>getCompletionItems: "LlamaResponse"
        getCompletionItems->>lruResultCache: "put(hashKey, newCompletions)"
    end
    getCompletionItems->>shouldDiscardSuggestion: "shouldDiscardSuggestion()"
    getCompletionItems-->>VSCode: "InlineCompletionItem[]"
```

**Key behaviors:**

- **Debouncing**: If the trigger is automatic and `debounce_ms` is set, the system waits before proceeding [src/completion.ts:35-41]().
- **Serialization**: Concurrent requests are blocked by a while-loop checking `isRequestInProgress` with a delay [src/completion.ts:44-50]().
- **Indentation Handling**: If the `prompt` (text before cursor) is only whitespace, the system tracks spaces to ensure the suggested completion aligns correctly with existing indentation [src/completion.ts:69-72]().

Sources: [src/completion.ts:27-139]()

## Caching System

The extension employs a multi-level caching strategy to minimize latency and server load.

### `LRUCache` Implementation

`LRUCache` [src/lru-cache.ts:3-13]() uses a standard `Map` to store results. Keys are SHA-256 hashes generated from the combined prefix, suffix, and prompt [src/lru-cache.ts:65-68](). When the cache reaches `capacity`, the least recently used item is evicted [src/lru-cache.ts:48-54]().

### Multi-level Cache Lookup

The caching subsystem relies on hashing request contexts using SHA-256 and querying the result map with prefix fallback mechanisms [src/completion.ts:77-81](), [src/lru-cache.ts:65-68]().

**Diagram: `getCachedCompletion` lookup logic**

```mermaid
flowchart TD
    A["getCachedCompletion"] --> B["LRUCache.get(hashKey)"]
    B --> C{"hit?"}
    C -- "yes" --> R1["return result"]
    C -- "no" --> D["sliding window fallback"]
    D --> E{"any match?"}
    E -- "yes" --> K["return sliced completions"]
    E -- "no" --> L["return undefined"]
```

Sources: [src/completion.ts:77-94](), [src/lru-cache.ts:3-73]()

### Speculative Future Caching

After a completion is successfully served, the system speculatively prepares for the user's next action asynchronously via `setTimeout` [src/completion.ts:128-138]() to pre-fetch subsequent completions or line-accept states into the LRU cache.

Sources: [src/completion.ts:128-138]()

## Suggestion Processing and Filtering

### `shouldDiscardSuggestion` Filter

To prevent low-quality or redundant UI flicker, `shouldDiscardSuggestion` checks items against current document boundaries and line suffixes [src/completion.ts:109-116]().

### `updateSuggestion`

The `updateSuggestion` helper cleans up the text before it is sent to VS Code, ensuring multi-line and single-line suggestions align properly with the active text editor cursor and suffixes [src/completion.ts:112]().

Sources: [src/completion.ts:105-116]()

## User Interaction

The system supports standard tab completion as well as helper commands that interact with `lastCompletion` state stored in the `Completion` class instance [src/completion.ts:20](). Status bar integration reflects active thinking states, cache status, and latency metrics [src/statusbar.ts:34-51]().

Sources: [src/completion.ts:16-24](), [src/statusbar.ts:34-51]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chat-context.ts](src/chat-context.ts)
- [src/extra-context.ts](src/extra-context.ts)
- [src/text-editor.ts](src/text-editor.ts)

</details>



## Purpose and Scope

The context management system in `llama.vscode` provides the LLM with relevant code fragments that exceed the immediate visible window of the editor. It consists of two distinct subsystems:

1.  **ExtraContext (FIM Support)**: A lightweight ring buffer managed by `ExtraContext` that captures chunks from open files and recently visited code to provide Fill-In-the-Middle (FIM) completions with broader project awareness [src/extra-context.ts:4-18]().
2.  **ChatContext (RAG Pipeline)**: A Retrieval-Augmented Generation (RAG) pipeline managed by `ChatContext` used for Chat and Agent queries, performing workspace-wide indexing, keyword extraction, BM25 filtering, and embedding-based cosine re-ranking [src/chat-context.ts:17-27](), [src/chat-context.ts:41-74]().

Sources: [src/extra-context.ts:4-18](), [src/chat-context.ts:17-27]()

---

## ExtraContext: The FIM Ring Buffer

The `ExtraContext` class maintains a collection of code chunks sent to `LlamaServer` to populate the KV cache with relevant local snippets, ensuring that the completion model is aware of definitions or logic across different parts of the active file or workspace [src/extra-context.ts:4-18](), [src/extra-context.ts:43]().

### Data Flow and Architecture

The following diagram illustrates how natural language cursor movements and file events trigger chunk collection, similarity deduplication, and periodic synchronization with the inference server.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["User Action Space"]
        Cursor["Cursor Movement [addFimContextChunks]"]
        Save["File Save [handleDocumentSave]"]
    end

    subgraph CodeEntitySpace["ExtraContext Pipeline"]
        Pick["ExtraContext.pickChunk()"]
        Jaccard["ExtraContext.jaccardSimilarity()"]
        Queue["ExtraContext.queuedChunks"]
    end

    subgraph ServerSync["Server Synchronization"]
        Update["ExtraContext.periodicRingBufferUpdate()"]
        Ring["ExtraContext.chunks"]
        Server["LlamaServer.updateExtraContext()"]
    end

    Cursor --> Pick
    Save --> Pick
    Pick --> Jaccard
    Jaccard --> Queue
    Queue --> Update
    Update --> Ring
    Ring --> Server
```

Sources: [src/extra-context.ts:20-44](), [src/extra-context.ts:47-63](), [src/extra-context.ts:141-153](), [src/extra-context.ts:155-165]()

### Key Implementation Details

*   **Deduplication**: Before adding a chunk, the system calculates the Jaccard similarity via `jaccardSimilarity()` [src/extra-context.ts:141-153]() between the candidate chunk and existing ones. If similarity exceeds `0.9`, the older chunk is evicted to preserve buffer space [src/extra-context.ts:101-107]().
*   **Throttling**: The `periodicRingBufferUpdate` method ensures `LlamaServer` is not flooded with requests. It promotes chunks from `queuedChunks` to active `chunks` only if the time elapsed since the last completion exceeds `RING_UPDATE_MIN_TIME_LAST_COMPL` [src/extra-context.ts:20-29]().
*   **Distance-based Triggering**: `addFimContextChunks` evaluates cursor position changes [src/extra-context.ts:47-63]() and only gathers new prefix and suffix context when the cursor moves beyond `MAX_LAST_PICK_LINE_DISTANCE` [src/extra-context.ts:53-62]().

Sources: [src/extra-context.ts:20-41](), [src/extra-context.ts:47-128](), [src/extra-context.ts:141-153]()

---

## ChatContext: The RAG Pipeline

The `ChatContext` class implements a structured multi-stage RAG workflow to fetch relevant project chunks in response to user queries [src/chat-context.ts:17-27](), [src/chat-context.ts:41-74]().

### The Retrieval Process

The retrieval pipeline uses a coarse-to-fine filtering strategy:

| Stage | Method / Class | Implementation Logic |
| :--- | :--- | :--- |
| **1. Keyword Extraction** | `LlamaServer.getChatCompletion()` | Asks the LLM to extract search keywords from the natural language prompt based on template instructions [src/chat-context.ts:41-49](). |
| **2. Coarse Filtering** | `ChatContext.rankTexts()` | Filters and scores all indexed chunks using BM25 keyword matching up to `rag_max_bm25_filter_chunks` [src/chat-context.ts:54-55](). |
| **3. Fine Re-ranking** | `ChatContext.cosineSimilarityRank()` | Computes vector embeddings and cosine similarity scores on the pre-filtered set up to `rag_max_embedding_filter_chunks` [src/chat-context.ts:57-69](), [src/chat-context.ts:96-127](). |

Sources: [src/chat-context.ts:41-74](), [src/chat-context.ts:96-127]()

### Natural Language Space to Code Entity Space Mapping

This sequence diagram bridges the user's natural language intent with the internal code entities and server communications managed by `ChatContext`.

```mermaid
sequenceDiagram
    participant User as Natural Language Query
    participant Server as LlamaServer
    participant Context as ChatContext
    participant Utils as Utils
    participant Entry as ChunkEntry

    User->>Server: "How is the server initialized?"
    Server-->>Context: Keywords from CHAT_GET_KEY_WORDS
    Context->>Utils: rankTexts(keywords, entries)
    Utils-->>Context: Top BM25 ChunkEntries
    Context->>Server: getEmbedding(query)
    Server-->>Context: queryEmbedding (vector)
    Context->>Context: cosineSimilarityRank(queryEmbedding, chunks)
    Context->>Entry: Select Top K Code Chunks
    Entry-->>User: Context-Augmented Prompt Payload
```

Sources: [src/chat-context.ts:41-74](), [src/chat-context.ts:96-155]()

### Data Structures

The pipeline relies on `ChunkEntry` objects storing code snippets, file paths, and cached embeddings, managed directly inside the `ChatContext` instance map [src/chat-context.ts:17-27](), [src/types.ts:1-10]() (inferred from imports).

```mermaid
classDiagram
    class ChunkEntry {
        +number id
        +string content
        +string filepath
        +number[] embedding
    }
    class ChatContext {
        +Map~number, ChunkEntry~ entries
        +Map~string, FileProperties~ filesProperties
        +init()
        +getProjectFiles()
        +getRagContextChunks(prompt)
        +getRagFilesContext(prompt)
        +getContextChunksInPlainText(chunksToSend)
        -cosineSimilarityRank(query, chunkEntries, topN)
        -cosineSimilarity(a, chunk)
    }
    ChatContext "1" *-- "many" ChunkEntry : manages
```

Sources: [src/chat-context.ts:17-94](), [src/chat-context.ts:96-155]()

---

## Integration with Chat and Agent

Retrieved context chunks are transformed into formatted strings before being injected into chat or agent prompts:

1.  **Chat with AI Integration**: The `getRagContextChunks()` and `getRagFilesContext()` methods feed external context into chat sessions when RAG parameters are enabled [src/chat-context.ts:41-88]().
2.  **Plain Text Formatting**: `getContextChunksInPlainText()` serializes `ChunkEntry` arrays into a formatted string block (`Here are pieces of code from different files of the project: ...`) for prompt insertion [src/chat-context.ts:90-94]().

Sources: [src/chat-context.ts:41-94]()

---

## Configuration Parameters

The behavior of ExtraContext and ChatContext is governed by extension configuration properties:

*   `rag_enabled`: Global boolean toggle enabling or disabling the RAG context lookup pipeline.
*   `rag_max_bm25_filter_chunks`: Controls the maximum chunk count retained after BM25 pre-filtering [src/chat-context.ts:55]().
*   `rag_max_embedding_filter_chunks`: Controls the maximum chunk count re-ranked via embedding cosine similarity [src/chat-context.ts:65]().
*   `ring_n_chunks`: Defines the maximum capacity of the FIM ring buffer (`ExtraContext.chunks`) [src/extra-context.ts:36-40]().
*   `ring_chunk_size`: Line count dimension for individual FIM ring buffer chunks [src/extra-context.ts:86](), [src/extra-context.ts:131]().

Sources: [src/chat-context.ts:55-65](), [src/extra-context.ts:36-40](), [src/extra-context.ts:86]()

---

# Page: Menu System

# Menu System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dialogs.ts](src/dialogs.ts)
- [src/lists.ts](src/lists.ts)
- [src/menu.ts](src/menu.ts)

</details>



The Menu System is a core component of the `llama.vscode` extension that provides a centralized Quick Pick interface for controlling the extension's functionality. It serves as the primary entry point for managing environments, toggling completion features, starting/stopping language model servers, and accessing AI services.

## 1. Overview

The Menu System is implemented via the `Menu` class [src/menu.ts:9-14](). It aggregates items from several categories and dispatches user selections to the appropriate services (e.g., `LlamaServer`, `ChatWithAi`, `Configuration`) through `handleMenuSelection` [src/menu.ts:39-50]().

```mermaid
graph TD
    subgraph "Extension Backend"
        App["Application"]
        Menu["Menu"]
        Config["Configuration"]
        Server["LlamaServer"]
        Chat["ChatWithAi"]
        Agent["LlamaAgent"]
        Status["Statusbar"]
    end

    subgraph "VS Code UI"
        QP["QuickPickMenu"]
        SB["StatusBarItem"]
    end

    SB -- "llama-vscode.showMenu" --> Menu
    Menu -- "createMenuItems()" --> QP
    QP -- "Selection" --> Menu
    Menu -- "handleMenuSelection()" --> Menu
    
    Menu -- "isCompletionEnabled()" --> Config
    Menu -- "stopServer()" --> Server
    Menu -- "showChatWithAi()" --> Chat
    Menu -- "showLlamaAgent()" --> Agent
    Menu -- "updateStatusBarText()" --> Status
```
Sources: [src/menu.ts:9-14](), [src/menu.ts:16-26](), [src/menu.ts:39-50]()

## 2. Menu Structure and Categories

The menu is constructed by concatenating items from five distinct functional categories within `createMenuItems` [src/menu.ts:28-37](). Items are localized using the `Configuration.getUiText` method which references the localization matrix [src/menu.ts:55]().

### 2.1 Actions
Contains primary operational commands for the extension [src/menu.ts:52-92]() retrieved via `getActionsMenuItems()`:
- **Select/Start Environment**: Triggers environment selection [src/menu.ts:59-61]().
- **Deselect/Stop Environment**: Shuts down active models and servers [src/menu.ts:63-65]().
- **Show Selected Env/Models**: Displays current configuration [src/menu.ts:67-69]().
- **Show Llama Agent**: Opens the agentic coding interface [src/menu.ts:71-73]().
- **Chat with AI**: Opens the webview chat panel [src/menu.ts:75-77]().
- **Edit Multiple Files**: Triggers the AI-driven bulk file editor [src/menu.ts:87-89]().

### 2.2 Entities
Provides access to management views for extension objects through `getEntitiesMenuItems()` [src/menu.ts:31]().

### 2.3 Maintenance
Handles state toggles and installation tasks via `getMaintenanceMenuItems()` [src/menu.ts:94-124]().
- **Install/upgrade llama.cpp**: Triggers the build/update process [src/menu.ts:101-103]().
- **Global Toggle**: Enables/disables all completions [src/menu.ts:105-107]().
- **Language Toggle**: Enables/disables completions for the current `activeTextEditor` language [src/menu.ts:108-114]().
- **RAG Toggle**: Enables/disables Retrieval Augmented Generation [src/menu.ts:116-118]().

### 2.4 Help & Training
Aggregates documentation links, support access, and local fine-tuning actions [src/menu.ts:33-34]().

Sources: [src/menu.ts:28-37](), [src/menu.ts:52-92](), [src/menu.ts:94-124]()

## 3. Dynamic Item Generation

The `createMenuItems` function dynamically adjusts labels and items based on the active editor language and current state flags within `Application` [src/menu.ts:28-37]().

| Feature | Dynamic Logic | Code Reference |
| :--- | :--- | :--- |
| **Global Completion** | Labels switch between "Enable" and "Disable" based on `app.configuration.enabled` | [src/menu.ts:105-107]() |
| **Language Specific** | Detects `vscode.window.activeTextEditor.document.languageId` to offer context-aware toggles | [src/menu.ts:17-18]() |
| **RAG Status** | Switches based on `app.configuration.rag_enabled` | [src/menu.ts:116-118]() |

Sources: [src/menu.ts:17-18](), [src/menu.ts:28-37](), [src/menu.ts:105-118]()

## 4. Selection Dispatching

When a user selects an item from the Quick Pick, `handleMenuSelection` routes the request through specialized handlers in sequence [src/menu.ts:39-50]().

```mermaid
graph TD
    Selection["UserSelection"] --> Dispatch["Menu.handleMenuSelection()"]
    
    Dispatch --> Actions["handleActionsMenuItems()"]
    Actions -- "Matched" --> Done["app.statusbar.updateStatusBarText()"]
    
    Actions -- "No Match" --> Entities["handleEntitiesMenuItems()"]
    Entities -- "Matched" --> Done
    
    Entities -- "No Match" --> Help["handleHelpMenuItems()"]
    Help -- "Matched" --> Done
    
    Help -- "No Match" --> Maint["handleMaintenanceMenuItems()"]
    Maint --> Done
```

### Key Dispatch Handlers:
- **`handleActionsMenuItems`**: Maps selected labels to methods such as environment selectors or webview reveal commands [src/menu.ts:42]().
- **`handleMaintenanceMenuItems`**: Processes maintenance toggles and updates `languageSettings` configurations [src/menu.ts:47]().

Sources: [src/menu.ts:39-50]()

## 5. Integration with Status Bar and Localization

The status bar item initializes the menu via the registered `llama-vscode.showMenu` command [src/menu.ts:16](). Post-selection updates refresh the UI state using `this.app.statusbar.updateStatusBarText()` [src/menu.ts:49](). Localization relies heavily on `this.app.configuration.getUiText()` utilizing key constants from `UI_TEXT_KEYS` [src/menu.ts:55]().

Sources: [src/menu.ts:16-26](), [src/menu.ts:49](), [src/menu.ts:55]()

---

# Page: Chat and Text Editing

# Chat and Text Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chat-context.ts](src/chat-context.ts)
- [src/chat-with-ai.ts](src/chat-with-ai.ts)
- [src/file-editor.ts](src/file-editor.ts)
- [src/git.ts](src/git.ts)
- [src/text-editor.ts](src/text-editor.ts)
- [src/translations.ts](src/translations.ts)

</details>



## Purpose and Scope

The Chat and Text Editing systems provide the primary interfaces for natural language interaction with AI models. This includes a dedicated webview-based chat panel (`ChatWithAi`), an inline text transformation tool with diff previews (`TextEditor`), a bulk multi-file editor (`FileEditor`), and automated Git utilities (`Git`). These components bridge the gap between user intent and code modifications by leveraging RAG (Retrieval-Augmented Generation) and structured LLM prompts.

Sources: [src/chat-with-ai.ts:7-17](), [src/text-editor.ts:8-25](), [src/file-editor.ts:6-12](), [src/git.ts:7-12]()

## Architecture Overview

The system is composed of four specialized classes managed by the `Application` singleton. They interact with `LlamaServer` for model execution and `ChatContext` or `ExtraContext` for project-aware data.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["User Prompt / Instruction"]
    end

    subgraph "CodeEntitySpace"
        CAI["ChatWithAi: src/chat-with-ai.ts"]
        TE["TextEditor: src/text-editor.ts"]
        FE["FileEditor: src/file-editor.ts"]
        G["Git: src/git.ts"]
        CC["ChatContext: src/chat-context.ts"]
        LS["LlamaServer: src/llama-server.ts"]
    end

    UserQuery --> CAI
    UserQuery --> TE
    UserQuery --> FE
    UserQuery --> G
    CAI --> CC
    CC --> LS
    TE --> LS
    FE --> LS
    G --> LS
```
Sources: [src/chat-with-ai.ts:7-17](), [src/text-editor.ts:8-25](), [src/file-editor.ts:6-12](), [src/git.ts:7-12](), [src/chat-context.ts:17-27]()

## ChatWithAi: Webview Chat

The `ChatWithAi` class manages two types of chat panels: a standard chat and a context-aware chat utilizing the RAG pipeline. It embeds the `llama.cpp` server's native UI or a compatible endpoint within a VS Code Webview.

### Key Implementation Details
- **Endpoint Resolution**: It prioritizes `endpoint_chat`, falling back to `endpoint_tools` or dynamically querying model endpoints [src/chat-with-ai.ts:95-108]().
- **RAG Integration**: If `withContext` is true, it verifies `rag_enabled` and collects a user query via `vscode.window.showInputBox` [src/chat-with-ai.ts:121-133]().
- **Prompting Agent**: Selected text or queries can be transmitted directly to the agent framework via `sendPromptToAgent` [src/chat-with-ai.ts:32-72]().

Sources: [src/chat-with-ai.ts:7-136]()

## TextEditor: Inline AI Editing

The `TextEditor` class provides a refactoring experience. It takes selected code, a user instruction, and surrounding context to generate a suggested edit, which is then presented in a side-by-side diff view.

### The Edit Lifecycle
1. **Multiline Prompting**: Displays a webview panel via `showMultilineEditPrompt()` to collect user instructions [src/text-editor.ts:42-169]().
2. **Context Gathering**: Captures surrounding lines and local context chunks to provide the LLM with immediate surrounding context [src/text-editor.ts:21-22]().
3. **Prompting**: Calls backend completion endpoints with the prompt and selected text [src/text-editor.ts:8-25]().
4. **Diff View**: Uses VS Code's diff command infrastructure to show changes between the original document and the temporary suggestion document [src/text-editor.ts:18-20]().

```mermaid
sequenceDiagram
    participant User as "User"
    participant TextEditor as "TextEditor: src/text-editor.ts"
    participant LlamaServer as "LlamaServer: src/llama-server.ts"
    participant DiffView as "VSCodeDiffView"

    User->>TextEditor: "showMultilineEditPrompt()"
    TextEditor->>User: "Webview Prompt Input"
    User->>TextEditor: "Submit instructions"
    TextEditor->>LlamaServer: "getChatEditCompletion()"
    LlamaServer-->>TextEditor: "AI Suggestion Response"
    TextEditor->>DiffView: "vscode.commands.executeCommand(vscode.diff)"
    DiffView-->>User: "Rendered Diff View"
```
Sources: [src/text-editor.ts:8-169]()

## FileEditor: Bulk Multi-file Editing

The `FileEditor` class allows users to apply the same AI instruction to multiple files simultaneously using glob patterns.

- **Workflow**: The user provides an instruction and a glob pattern via `showMultilineEditPrompt()` [src/file-editor.ts:25-42]().
- **Safety & Configuration**: Validates user input and manages prompt construction with project context options [src/file-editor.ts:43-167]().

Sources: [src/file-editor.ts:6-167]()

## Git: AI Commit Messages

The `Git` class integrates with the official VS Code Git extension to automate commit message generation.

- **Diff Retrieval**: It fetches staged or unstaged changes via `repo.diff(true)` or `repo.diff(false)` [src/git.ts:51-62]().
- **Message Generation**: It uses the `CREATE_GIT_DIFF_COMMIT` prompt template through `getChatCompletion()` [src/git.ts:64-73]().
- **UI Integration**: The generated message is injected directly into the Git Source Control input box (`repo.inputBox.value`) [src/git.ts:76]().

Sources: [src/git.ts:7-88]()

## Context Integration in Editing

The editing features utilize different context mechanisms to ensure accuracy across files and text selections.

| Feature | Context Source | Code Reference / Purpose |
| :--- | :--- | :--- |
| **ChatWithAi (RAG)** | `ChatContext` | Uses BM25 and Embeddings to find relevant project files [src/chat-context.ts:41-74](). |
| **TextEditor** | Surrounding Lines + `ExtraContext` | Provides immediate local context for code transformations [src/text-editor.ts:21-22](). |
| **FileEditor** | Glob files + `.md` rules | Applies instructions across filtered workspace files [src/file-editor.ts:25-42](). |
| **Git** | `repo.diff` | Uses active repository git diffs to generate commit text [src/git.ts:51-62](). |

Sources: [src/chat-context.ts:41-74](), [src/text-editor.ts:21-22](), [src/file-editor.ts:25-42](), [src/git.ts:51-62]()

---

# Page: Llama Agent

# Llama Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent-reminder.ts](src/agent-reminder.ts)
- [src/llama-agent.ts](src/llama-agent.ts)
- [src/prompts.ts](src/prompts.ts)

</details>



This page documents the `LlamaAgent` class (`src/llama-agent.ts`) — the runtime component that manages agentic coding sessions. It covers the bounded tool-calling loop, message history lifecycle, context file and image attachment, auto-memory management, subagent delegation, the todo-list planning mechanism, and the abort/stop controls.

For documentation of the individual built-in tools invoked during a session, see [Tools System](#3.8). For the webview UI that drives user interaction with the agent, see [Agent View](#5.2). For how the agent is configured and how custom agents are defined, see [Agent Editor](#5.4).

---

## Role in the Architecture

`LlamaAgent` is owned by the `Application` singleton and is the runtime executor for all agentic sessions. It holds a mutable message history, calls `LlamaServer.getAgentCompletion` in a bounded loop, dispatches tool calls to `Tools`, streams output to the webview via `LlamaWebviewProvider`, and persists finished sessions via `ChatService`.

**Diagram: LlamaAgent runtime relationships**

```mermaid
graph TD
    AgentView["AgentView (React)"] -->|"postMessage: run query"| LlamaWebviewProvider["LlamaWebviewProvider"]
    LlamaWebviewProvider -->|"llamaAgent.run(query)"| LlamaAgent["LlamaAgent"]
    LlamaAgent -->|"getAgentCompletion()"| LlamaServer["LlamaServer"]
    LlamaServer -->|"HTTP /chat/completions"| Backend["llama.cpp server"]
    LlamaAgent -->|"toolsFunc.get(name)(args)"| Tools["Tools"]
    LlamaAgent -->|"logInUi() / setState()"| LlamaWebviewProvider
    LlamaAgent -->|"selectUpdateChat()"| ChatService["ChatService"]
    LlamaAgent -->|"getAgent() / isAgentSelected()"| Application["Application"]
```

Sources: [src/llama-agent.ts:1-46](), [src/application.ts:1-50]()

---

## Initialization and System Prompt

When `LlamaAgent` is constructed or a new session begins, `resetMessages()` builds the initial `messages` array with a single `system` entry [src/llama-agent.ts:43-148]().

The system prompt is assembled in this order:

| Source | Condition |
|---|---|
| `app.prompts.TOOLS_SYSTEM_PROMPT_ACTION` | Default (no custom agent selected) [src/llama-agent.ts:100]() |
| `agent.systemInstruction.join("\n")` | When `app.isAgentSelected()` is true [src/llama-agent.ts:101]() |
| Subagents list description | If `tool_delegate_task_enabled` is true [src/llama-agent.ts:102-114]() |
| Workspace root path & project files | Always appended if available [src/llama-agent.ts:115-121]() |
| Auto-memory folder and files | If `auto_memory_enabled` is true [src/llama-agent.ts:122-138]() |

The default `TOOLS_SYSTEM_PROMPT_ACTION` (defined in `src/prompts.ts`) instructs the model to keep going until the task is resolved, read files before editing, plan extensively, and reflect on outcomes [src/prompts.ts:36-97]().

Sources: [src/llama-agent.ts:99-148](), [src/prompts.ts:36-97]()

---

## Query Preprocessing

Before entering the tool loop, `askAgent` augments the raw user query string with several injections:

**Diagram: Query augmentation steps in `askAgent`**

```mermaid
flowchart TD
    Q["raw query string"] --> S["Append skills descriptions\n(getSkillsDesc)"]
    S --> CF["Append unsent context files\n(contexProjectFiles minus sentContextFiles)"]
    CF --> TD["Prepend todo-list hint\n(if tool_update_todo_list_enabled)"]
    TD --> AC["Append agent command prompt\n(if agentCommand provided)"]
    AC --> Push["Push as user message\nto messages array"]
```

### Context Files

Files are stored in `contexProjectFiles: Map<string, string>` where the key is a long name and the value is a display name [src/llama-agent.ts:33](). When building the query, only files not yet in `sentContextFiles` are appended. File content is read via helper functions, respecting line ranges encoded in the key and capping content lengths.

### Context Images

A single image path is stored in `contextImage: string` [src/llama-agent.ts:35](). It is passed to `getAgentCompletion` only if it has not already been sent. Once sent, its path is pushed to `sentContextImages` [src/llama-agent.ts:36]().

### Skills and Command Prompting

The agent supports terminal command execution via backtick syntax (`!`command``) processed through `preprocessCommandPrompt` [src/llama-agent.ts:66-97](), executing commands using `executeCommandWithTerminalFeedback`.

Sources: [src/llama-agent.ts:33-97](), [src/llama-agent.ts:164-170]()

---

## The Tool-Calling Loop

The core of the agent is a bounded `while` loop that runs at most `configuration.tools_max_iterations` times.

**Diagram: `askAgent` tool-calling loop**

```mermaid
flowchart TD
    Start["Enter while loop\n(iterationsCount < tools_max_iterations)"] --> StopCheck1["Check: currentCycleStartTime < lastStopRequestTime?"]
    StopCheck1 -->|"yes"| Stopped["resetMessages()\nreturn 'agent stopped'"]
    StopCheck1 -->|"no"| PlanReview["Plan review injection\n(if todoFile exists and iteration % plan_review_frequency == 0)"]
    PlanReview --> APICall["llamaServer.getAgentCompletion(messages,\nfalse, streamDelta, signal, contextImage)"]
    APICall -->|"no data"| NoResponse["return 'No response from AI'"]
    APICall --> StopCheck2["Check: currentCycleStartTime < lastStopRequestTime?"]
    StopCheck2 -->|"yes"| Stopped
    StopCheck2 -->|"no"| PushMsg["messages.push(assistant message)"]
    PushMsg --> FinishCheck["finish_reason == 'tool_calls'\nor tool_calls present?"]
    FinishCheck -->|"no"| Break["break — session complete"]
    FinishCheck -->|"yes"| ToolLoop["For each tool_call in message.tool_calls"]
    ToolLoop --> Dispatch["toolsFunc.get(name)(args)\nor vscode.lm.invokeTool()"]
    Dispatch --> PushTool["messages.push role=tool result"]
    PushTool --> Start
    Break --> Summary["Log changed/deleted files\nPersist chat via chatService.selectUpdateChat()\nremoveFile(todoFile)"]
```

### Stop Detection

Stop requests are detected by comparing `currentCycleStartTime` with `lastStopRequestTime` (updated by `stopAgent()`) [src/llama-agent.ts:28-40](). This means a stop request issued during a slow API call is honoured at the next loop iteration boundary, and the `AbortController` signal cancels the in-flight HTTP request immediately [src/llama-agent.ts:37]().

Sources: [src/llama-agent.ts:26-46](), [src/agent-reminder.ts:1-92]()

---

## Message History and Summarization

The `messages` array accumulates the full conversation history. When a session starts or `selectChat` loads a saved chat, `resetMessages()` or direct assignment populates the array [src/llama-agent.ts:99-162]().

### Persistence

At the end of a successful session, `askAgent` saves the chat via `ChatService.selectUpdateChat`. If no chat was previously selected, a new chat object is initialized with an ID and name.

Sources: [src/llama-agent.ts:99-162]()

---

## Todo-List Planning and Reminders

When `configuration.tool_update_todo_list_enabled` is true, the model is instructed to use the `update_todo_list` tool for multi-step tasks. This tool writes a markdown checklist to a file managed via `Utils.getTodosFilePath()` [src/agent-reminder.ts:40-52]().

At periodic intervals controlled by `configuration.plan_review_frequency`, the `AgentReminder` class injects the current todo file contents as a reminder alongside the original task description [src/agent-reminder.ts:40-76](). Additionally, edit file reminders can be configured via `AgentReminder` [src/agent-reminder.ts:54-91]().

**Diagram: Todo-list lifecycle within one execution pass**

```mermaid
sequenceDiagram
    participant askAgent
    participant filesystem as "filesystem (todoFile)"
    participant model as "LlamaServer"
    participant update_todo_list as "Tools.updateTodoList"

    askAgent->>filesystem: "removeFile(todoFile)"
    loop "iterations"
        askAgent->>askAgent: "if iteration % plan_review_frequency == 0 and todoFile exists"
        askAgent->>filesystem: "readFileSync(todoFile)"
        askAgent->>model: "getAgentCompletion(messages)"
        model-->>askAgent: "tool_calls: [update_todo_list]"
        askAgent->>update_todo_list: "updateTodoList(args)"
        update_todo_list->>filesystem: "writeFileSync(todoFile, todos)"
    end
    askAgent->>filesystem: "removeFile(todoFile)"
```

Sources: [src/agent-reminder.ts:1-92](), [src/utils.ts:1-50]()

---

## Abort and Stop Control

Two mechanisms allow a running session to be interrupted:
- `stopAgent()` sets `lastStopRequestTime = Date.now()` and calls `abortController.abort()` [src/llama-agent.ts:37]().
- Loop stop checks evaluate `currentCycleStartTime < lastStopRequestTime` at the top of each iteration and after each API call.
- The `AbortController` signal is passed to `getAgentCompletion` to cancel in-flight HTTP requests [src/llama-agent.ts:37]().

Sources: [src/llama-agent.ts:26-46]()

---

## Context Management API

The following methods manage the per-session context state:
- `resetContext()` clears project files, context images, and updates the webview UI [src/llama-agent.ts:164-170]().
- `selectChat(chat: Chat)` restores a previously saved session, loading associated messages, log text, and token details [src/llama-agent.ts:150-162]().

Sources: [src/llama-agent.ts:110-170]()

---

## Key Properties Summary

| Property | Type | Purpose |
|---|---|---|
| `messages` | `ChatMessage[]` | Full conversation history sent to the model [src/llama-agent.ts:29]() |
| `logText` | `string` | Markdown text displayed in the agent view log [src/llama-agent.ts:32]() |
| `contexProjectFiles` | `Map<string, string>` | Files pending injection into the next query [src/llama-agent.ts:33]() |
| `sentContextFiles` | `Map<string, string>` | Files already sent, preventing duplicate injection [src/llama-agent.ts:34]() |
| `contextImage` | `string` | Path to image pending injection [src/llama-agent.ts:35]() |
| `sentContextImages` | `string[]` | Images already sent [src/llama-agent.ts:36]() |
| `abortController` | `AbortController \| null` | Used to cancel in-flight HTTP requests [src/llama-agent.ts:37]() |
| `agentInProgress` | `boolean` | Flag indicating whether an agentic session is currently running [src/llama-agent.ts:40]() |

Sources: [src/llama-agent.ts:26-46]()

---
Sources: [src/llama-agent.ts:1-171](), [src/prompts.ts:1-136](), [src/agent-reminder.ts:1-92]()

---

# Page: Tools System

# Tools System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/suite/tools.test.ts](src/test/suite/tools.test.ts)
- [src/tools.ts](src/tools.ts)

</details>



This page documents the agent tools system: the `Tools` class, every built-in tool, the permission gate model for destructive operations, custom and eval-based tool extension points, and VS Code MCP tool integration.

For the agent loop that *invokes* these tools, see the Llama Agent page ([3.7]()). For the configuration flags that enable or disable individual tools, see Extension Settings ([4.1]()).

---

## Overview

The `Tools` class [src/tools.ts:12-42]() is owned by the `Application` singleton and serves as the complete tool registry for the Llama Agent. It maintains two parallel `Map<string, Function>` registries:

- `toolsFunc` — the async function that executes each tool [src/tools.ts:14]()
- `toolsFuncDesc` — a lightweight description function used to show the user what the agent is doing in the UI [src/tools.ts:15]()

When the agent decides to call a tool, it resolves the tool name against `toolsFunc`, calls the implementation, and returns the result as the tool response in the chat history.

**Registry initialization and code entity mapping:**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language / Agent Requests"]
        AgentRequest["Agent Tool Call (e.g. run_terminal_command)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space (src/tools.ts)"]
        Constructor["Tools.constructor()"]
        ToolsFunc["Tools.toolsFunc (Map<string, Function>)"]
        ToolsFuncDesc["Tools.toolsFuncDesc (Map<string, Function>)"]
        RunTerminal["Tools.runTerminalCommand()"]
        ReadFile["Tools.readFile()"]
    end

    AgentRequest --> Constructor
    Constructor --> ToolsFunc
    Constructor --> ToolsFuncDesc
    ToolsFunc --> RunTerminal
    ToolsFunc --> ReadFile
```
Sources: [src/tools.ts:12-63]()

---

## Tool Registry Structure

Each tool entry in `toolsFunc` and `toolsFuncDesc` is keyed by the tool name string exactly as the model sees it. The `init()` method constructs the `tools[]` array of OpenAI-style function-call specs that is sent to the LLM on every agent request.

**Registered tool names and their implementation methods:**

| Tool Name | Impl Method | Desc Method | Enablement Setting |
|---|---|---|---|
| `run_terminal_command` | `runTerminalCommand` [src/tools.ts:65]() | `runTerminalCommandDesc` [src/tools.ts:84]() | `tool_run_terminal_command_enabled` |
| `search_source` | `searchSource` [src/tools.ts:90]() | `searchSourceDesc` [src/tools.ts:102]() | `tool_search_source_enabled` |
| `read_file` | `readFile` [src/tools.ts:108]() | `readFileDesc` | `tool_read_file_enabled` |
| `list_directory` | `readDirectory` | `readDirectoryDesc` | `tool_list_directory_enabled` |
| `regex_search` | `getRegextMatches` | `getRegextMatchesDesc` | `tool_regex_search_enabled` |
| `delete_file` | `deleteFile` | `deleteFileDesc` | `tool_delete_file_enabled` |
| `get_diff` | `getDiff` | `getDiffDesc` | `tool_get_diff_enabled` |
| `edit_file` | `editFile` | `editFileDesc` | `tool_edit_file_enabled` |
| `ask_user` | `askUser` | `askUserDesc` | `tool_ask_user_enabled` |
| `custom_tool` | `customTool` | `customToolDesc` | `tool_custom_tool_enabled` |
| `custom_eval_tool` | `customEvalTool` | `customEvalToolDesc` | `tool_custom_eval_tool_enabled` |
| `llama_vscode_help` | `llamaVscodeHelp` | `llamaVscodeHelpDesc` | `tool_llama_vscode_help_enabled` |
| `update_todo_list` | `updateTodoList` | `updateTodoListDesc` | `tool_update_todo_list_enabled` |
| `delegate_task` | `delegateTask` | `delegateTaskDesc` | `tool_delegate_task_enabled` |
| `create_agent` | `createAgent` | `createAgentDesc` | `tool_create_agent_enabled` |

The helper derives the config key from the tool name using the pattern `"tool_" + toolName + "_enabled"`.

Sources: [src/tools.ts:12-63]()

---

## Built-in Tools

### `run_terminal_command`

**Implementation:** [src/tools.ts:65-82]()

Runs a shell command and returns its output. The implementation uses `this.app.llamaServer.executeCommandWithTerminalFeedback(command)` [src/tools.ts:80]() which manages a VS Code terminal instance for the execution. The output is capped at `configuration.MAX_CHARS_TOOL_RETURN` characters [src/tools.ts:81]().

**Permission gate:** If `tool_permit_some_terminal_commands` is `false` **or** `Utils.isModifyingCommand(command)` returns `true` [src/tools.ts:70](), a modal confirmation dialog is shown via `confirmToolPermission()` [src/tools.ts:71]().

Sources: [src/tools.ts:65-82]()

---

### `search_source`

**Implementation:** [src/tools.ts:90-100]()

Triggers the RAG pipeline: calls `chatContext.getRagContextChunks(query)` [src/tools.ts:96]() then `chatContext.getContextChunksInPlainText()` [src/tools.ts:97](). If RAG indexing is not yet complete, `indexFilesIfNeeded()` runs a full workspace index first [src/tools.ts:95]().

Sources: [src/tools.ts:90-100]()

---

### `read_file`

**Implementation:** [src/tools.ts:108-138]()

Reads a file using the VS Code `workspace.openTextDocument` API [src/tools.ts:122]().

**Parameters sent by the model:**

| Parameter | Type | Notes |
|---|---|---|
| `file_path` | string | Absolute or workspace-relative path [src/tools.ts:110]() |
| `should_read_entire_file` | boolean | If true, returns full content [src/tools.ts:123]() |
| `first_line` | integer | 1-based, required when not reading entire file [src/tools.ts:126]() |
| `last_line_inclusive` | integer | 1-based, required when not reading entire file [src/tools.ts:126]() |

Path resolution uses `Utils.getAbsolutFilePath()` which resolves relative paths against the workspace root [src/tools.ts:116](). Tested extensively in `src/test/suite/tools.test.ts:32-158()`.

Sources: [src/tools.ts:108-138](), [src/test/suite/tools.test.ts:32-158]()

---

## Permission Gate Model

**Execution flow for destructive tools connecting Natural Language intents to Code Entities:**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Intent"]
        Intent["User grants or denies tool permission"]
    end

    subgraph CodeEntitySpace ["Code Entity Space (src/tools.ts & src/utils.ts)"]
        RunTerminal["Tools.runTerminalCommand()"]
        CheckModifying["Utils.isModifyingCommand()"]
        ConfirmDialog["Tools.confirmToolPermission()"]
        ExecuteCmd["LlamaServer.executeCommandWithTerminalFeedback()"]
    end

    RunTerminal --> CheckModifying
    CheckModifying -- "Modifying Command" --> ConfirmDialog
    ConfirmDialog --> Intent
    Intent -- "Approved" --> ExecuteCmd
```
Sources: [src/tools.ts:65-82](), [src/utils.ts:213-312]()

---

## Custom Tools and Custom Eval Tools

The `Tools` class also registers `custom_tool` [src/tools.ts:33]() and `custom_eval_tool` [src/tools.ts:34]() for extensible user-defined logic. `custom_tool` delegates to external sources or scripts, while `custom_eval_tool` executes dynamic code snippets provided in configuration settings.

Sources: [src/tools.ts:33-34]()

---

## Tool Execution Data Flow

**From agent tool call to tool result:**

```mermaid
flowchart LR
    A["LlamaAgent receives tool_call"] --> B["Tools.toolsFunc.get(name)"]
    B --> C["Tools implementation runs"]
    C --> D["String result returned"]
    D --> E["Appended to message history"]
```
Sources: [src/tools.ts:12-42]()

---

# Page: Hooks, Scripts and Agent Commands

# Hooks, Scripts and Agent Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/help.md](resources/help.md)
- [src/dsl-commands.ts](src/dsl-commands.ts)
- [src/dsl-interpreter.ts](src/dsl-interpreter.ts)
- [src/hooks.ts](src/hooks.ts)
- [src/services/agent-command-service.ts](src/services/agent-command-service.ts)

</details>



This section documents the automation and extension subsystems of `llama.vscode`: the **Event Hooks System** for intercepting agentic execution steps (`src/hooks.ts`), the **`.lvs` Script DSL** interpreter and command registry (`src/dsl-interpreter.ts`, `src/dsl-commands.ts`), and the **Agent Command Service** (`src/services/agent-command-service.ts`) which manages reusable prompt templates and automated workflow macros.

---

## 1. Event Hooks System

The event hooks system allows developers and automation scripts to intercept key lifecycle events during agent tool usage and prompt processing. The core logic is housed in the `Hooks` class, which scans configured directories for hook definitions, evaluates regular expression matchers, and executes DSL scripts when triggers fire.

### Lifecycle and Events
Supported lifecycle events include `preToolUse`, `postToolUse`, `userPromptSubmit`, and `stop`. When an event occurs, `Hooks.processHooks` evaluates registered hooks against the active tool name using regular expression matching [src/hooks.ts:52-64]().

```
[Agent Execution Loop]
        |
        v (Event: preToolUse / postToolUse)
[Hooks.processHooks] ---> Match Regex? ---> [DslInterpreter.execute]
        |                                          |
        +<--- Return EventResult (Stop/Continue) --+
```

### Key Classes and Methods
- **`Hooks`**: Defined in `src/hooks.ts:8-89`. 
  - `getHooks(hooksFolder: string)`: Reads JSON hook configuration files from the specified folder [src/hooks.ts:16-42]().
  - `processHooks(hooks: EventHook[], data: any, eventName: string, toolName: string)`: Iterates through hooks, tests the `matcher` regex against `toolName`, sets up execution context variables, and executes the hook script [src/hooks.ts:52-87]().
  - `executeHook(script: string, data: any)`: Invokes the `DslInterpreter` to run the hook body [src/hooks.ts:44-50]().

Control flags returned by hook execution include `stopTool`, `stopLoop`, and `continueLoop`, which directly alter the execution path of the `LlamaAgent` tool-calling loop [src/hooks.ts:71-83]().

### Diagram: Event Hook Data Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["LlamaAgent"] -->|Triggers Event| B["Hooks.processHooks"]
        B -->|Tests Matcher| C["RegExp.test"]
        C -->|Match Found| D["DslInterpreter.execute"]
        D -->|Commands| E["DslCommands"]
        D -->|Returns Status| B
        B -->|EventResult| A
    end
```
*Sources: `src/hooks.ts:8-89`, `src/dsl-interpreter.ts:10-226`*

---

## 2. The `.lvs` Script DSL

The extension features a lightweight, line-oriented scripting Domain Specific Language (DSL) used within `.lvs` script files, event hooks, and script-type agent commands.

### Architecture & Interpreter
The DSL is implemented via two primary classes:
1. **`DslInterpreter`** (`src/dsl-interpreter.ts:3-226`): Parses script text line by line, maintaining a runtime execution context consisting of local variables (`Map<string, any>`) and a conditional control-flow stack (`ControlFrame[]`) for nested `if`/`else`/`endif` blocks.
2. **`DslCommands`** (`src/dsl-commands.ts:9-85`): Registers and maps command identifiers (e.g., `settoolsmodel`, `runterminalcommand`, `geteventinput`, `compact`) to concrete extension service methods.

### DSL Grammar Features
- **Variables and Substitution**: Variables are declared with `set <varName> <value>` and referenced using `$varName` [src/dsl-interpreter.ts:30-34, 141-155]().
- **Control Flow**: Supports conditional blocks (`if`, `else`, `endif`) with comparison operators (`==`, `!=`, `>`, `>=`, `<`, `<=`) [src/dsl-interpreter.ts:47-126]().
- **Terminal Execution**: Executes shell commands and truncates output via `runterminalcommand` [src/dsl-commands.ts:115-118]().

### Diagram: DSL Script Execution Mapping

```mermaid
graph TD
    subgraph "DSL Script Space"
        S1["Script Text (.lvs)"] -->|Parsed by Line| I["DslInterpreter.execute"]
    end
    subgraph "Code Entity Space"
        I -->|If/Else/Set| C["ControlStack & Variables Map"]
        I -->|Command Lookup| D["DslCommands.commandsFunc"]
        D -->|Executes Action| E["Application / LlamaServer"]
    end
```
*Sources: `src/dsl-interpreter.ts:10-226`, `src/dsl-commands.ts:9-85`*

---

## 3. Agent Command Service

The **`AgentCommandService`** (`src/services/agent-command-service.ts:11-137`) manages prompt and script commands invoked via the agent prompt text interface (e.g., typing `/` in the agent input view) [resources/help.md:1-26]().

### Command Types
1. **Prompt Commands**: Reusable prompt templates sent to the AI agent [resources/help.md:6-8](). They can include terminal command expansions in the format `!'<terminal_command>'` (similar to Claude Code), which are evaluated prior to prompt submission [resources/help.md:13]().
2. **Script Commands**: Automated extension workflows (`isScript: true`, `noPrompt: true`) whose contents are interpreted as `.lvs` scripts [resources/help.md:9-11](). All `.lvs` files present in the designated scripts folder automatically register as agent script commands.

### Management UI
`AgentCommandService` provides QuickPick actions to interact with user settings and workspace storage:
- `addAgentCommand` [src/services/agent-command-service.ts:77-108]()
- `deleteAgentCommandFromList` [src/services/agent-command-service.ts:110-124]()
- `viewAgentCommandFromList` [src/services/agent-command-service.ts:126-136]()
- `exportAgentCommandFromList` / `importAgentCommandToList`

### Sources
- `resources/help.md:1-26`
- `src/services/agent-command-service.ts:11-137`
- `src/hooks.ts:1-89`
- `src/dsl-interpreter.ts:1-226`
- `src/dsl-commands.ts:1-85`

---

# Page: Telegram Bot Integration

# Telegram Bot Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/help.md](resources/help.md)
- [src/constants.ts](src/constants.ts)
- [src/telegram-bot.ts](src/telegram-bot.ts)

</details>



## Purpose and Scope

The Telegram Bot Integration subsystem provides a secure, remote interface for interacting with the `llama.vscode` extension. Implemented via the `TelegramBot` class [src/telegram-bot.ts:8-169](), it allows developers and power users to query environment states, inspect loaded models and agents, switch agent tools, initiate and reset chats, prompt the `LlamaAgent` remotely, and handle destructive tool execution confirmations directly from a Telegram chat interface. 

---

## 1. Service Initialization and Configuration

The `TelegramBot` service is instantiated directly by the main `Application` class upon extension startup. It evaluates configuration flags to determine whether to initialize the underlying Telegram API polling client.

* **Configuration Settings**:
  * `telegram_bot_enabled`: A boolean flag determining whether the bot service should start.
  * `telegram_api_token`: The Telegram Bot API token acquired via BotFather.
  * `telegram_bot_users`: A comma-separated list of authorized Telegram chat/user IDs permitted to interact with the bot.

During construction, if `telegram_bot_enabled` is active, `TelegramBot` instantiates `TelegramBotApi` with polling enabled and binds the message event listener [src/telegram-bot.ts:13-18]():

```typescript
constructor(application: Application) {
    this.app = application;
    if (this.app.configuration.telegram_bot_enabled) {
        this.createBot(this.app.configuration.telegram_api_token)
    }
}
```[src/telegram-bot.ts:13-18]()

The `createBot` method safely terminates any existing bot polling instances before spinning up a new listener [src/telegram-bot.ts:25-39]():

```typescript
createBot = (token: string) => {
    if (this.bot) {
        this.bot.close();
    }
    try {
        if (this.app.configuration.telegram_bot_enabled && token) {
            this.bot = new TelegramBotApi(token, {polling: true});
            this.bot.on("message", this.handleMessage);
            this.app.logger.addEventLog("TELEGRAM", "BOT_CREATED", "Telegram bot created and polling started.");
        }
    } catch (error) {
        this.app.logger.addEventLog("TELEGRAM", "BOT_CREATE_ERROR", "Failed to create telegram bot: " + error);
    }
}
```[src/telegram-bot.ts:25-39]()

Sources: `src/telegram-bot.ts:8-46`

---

## 2. User Authorization

Security is enforced at the message ingestion layer (`handleMessage`). Every incoming message inspects the `msg.chat.id` against the configured list of authorized users (`telegram_bot_users`) [src/telegram-bot.ts:48-58]():

```typescript
private handleMessage = async (msg: Message) => {
    const receivedMessage = msg.text;
    this.lastChatId = msg.chat.id;
    if (!this.app.configuration.telegram_bot_users.split(",").map(item => item.trim()).includes(msg.chat?.id.toString()??"")) {
        this.sendResponse(
            this.app.configuration.getUiText(UI_TEXT_KEYS.telegramTheUser) + 
            " " + msg.from?.first_name + " " + 
            this.app.configuration.getUiText(UI_TEXT_KEYS.telegramUserNotAuthorized)
        )
        return;
    }
    // ... command & prompt processing
}
```[src/telegram-bot.ts:48-58]()

If a user ID is not found in the whitelist, the bot responds with an unauthorized notification message and halts execution.

Sources: `src/telegram-bot.ts:48-62`

---

## 3. Supported Slash Commands and Text Dispatch

Once authorized, incoming messages are parsed for slash commands or routed as prompts to the active `LlamaAgent`. Commands are mapped to constants defined in `src/constants.ts` and handled via a `switch` statement or prefix evaluation [src/telegram-bot.ts:64-139]():

| Command / Prefix | Action / Behavior |
| :--- | :--- |
| `/start` | Ignored or initializes connection state [src/telegram-bot.ts:59-62]() |
| `/chat [size]` | Retrieves recent agent logs up to `size` characters (default 1000) [src/telegram-bot.ts:64-76]() |
| `/env` | Displays the currently loaded tools model and active agent [src/telegram-bot.ts:88-92]() |
| `/models` | Lists available tools models (including predefined ones) [src/telegram-bot.ts:93-100]() |
| `/agents` | Lists available agents and their registration status [src/telegram-bot.ts:101-108]() |
| `/tools` | Lists all extension tools and their active/inactive status (`✓`) [src/telegram-bot.ts:109-115]() |
| `/stop` | Aborts the currently running agent loop [src/telegram-bot.ts:116-119]() |
| `/new`, `/n` | Resets agent messages, context, and starts a fresh chat session [src/telegram-bot.ts:120-127]() |
| `/status` | Reports whether the agent is currently busy or idle [src/telegram-bot.ts:128-134]() |
| `/help` | Returns the complete Telegram bot command reference [src/telegram-bot.ts:135-137]() |
| `/agentcmds` | Lists available agent commands and scripts (`.lvs`) [src/telegram-bot.ts:138-139]() |

Sources: `src/telegram-bot.ts:64-139`, `src/constants.ts:1-33`

---

## 4. Remote Agent Prompting and Confirmation Handling

When a message does not match a control command, it is treated as a prompt directed to the `LlamaAgent`.

### Agent State Interception
Before passing free-form text to the agent, the bot checks if an agent task is already running:
* If the agent is running and awaiting user confirmation (e.g. destructive file edits), confirmation input is processed.
* If the agent is running without waiting for input, sending `/stop` aborts execution, while other messages receive a "waiting for agent" notice [src/telegram-bot.ts:78-86]().

### Confirmation State Machine
When tools require user approval, the Telegram bot proxies confirmation requests, allowing remote users to approve or reject tool execution via chat replies.

```mermaid
graph TD
  UserMsg["User Telegram Message"] --> CheckAuth["TelegramBot.handleMessage"]
  CheckAuth --> IsAuth{"Authorized User ID?"}
  IsAuth -- "No" --> Reject["Send Unauthorized Response"]
  IsAuth -- "Yes" --> IsCommand{"Is Slash Command?"}
  IsCommand -- "Yes" --> ExecCmd["Execute Command / Env Query"]
  IsCommand -- "No" --> CheckAgent{"Agent In Progress & Waiting Confirmation?"}
  CheckAgent -- "Yes" --> HandleConf["Process Tool Confirmation"]
  CheckAgent -- "No" --> RunPrompt["Prompt LlamaAgent / Stream Response"]
```
Sources: `src/telegram-bot.ts:48-139`

---

## 5. Architectural Data Flow & Component Mapping

The following diagram bridges the natural language space (Telegram chat inputs) to the underlying TypeScript code entities in `llama.vscode`.

```mermaid
graph TD
  TelegramUser["Telegram Chat User"] -->|"Sends Message / Slash Command"| TelegramBotApiNet["Telegram Bot API (Polling)"]
  TelegramBotApiNet -->|"Message Event"| TelegramBotClass["TelegramBot (src/telegram-bot.ts)"]
  
  TelegramBotClass -->|"Checks Whitelist"| AppConfig["Application.configuration"]
  TelegramBotClass -->|"Query Models/Envs"| AppService["Application / ModelService"]
  TelegramBotClass -->|"Prompt / Stop / Reset"| LlamaAgentEngine["LlamaAgent (src/llama-agent.ts)"]
  
  subgraph CodeEntitySpace["Code Entity Space"]
    TelegramBotClass
    AppConfig
    AppService
    LlamaAgentEngine
  end
```
Sources: `src/telegram-bot.ts:8-169`, `src/application.ts:1-50`

---

# Page: Services Layer

# Services Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/agent-service.ts](src/services/agent-service.ts)
- [src/services/api-key-service.ts](src/services/api-key-service.ts)
- [src/services/chat-service.ts](src/services/chat-service.ts)
- [src/services/env-service.ts](src/services/env-service.ts)
- [src/services/external-model-strategy.ts](src/services/external-model-strategy.ts)
- [src/services/hf-model-strategy.ts](src/services/hf-model-strategy.ts)
- [src/services/local-model-strategy.ts](src/services/local-model-strategy.ts)
- [src/services/model-service.ts](src/services/model-service.ts)
- [src/services/openai-comp-model-strategy.ts](src/services/openai-comp-model-strategy.ts)
- [src/services/service-utils.ts](src/services/service-utils.ts)

</details>



## Purpose and Scope
The Services Layer (`src/services/`) encapsulates the extension's business logic, state mutation workflows, and third-party interactions. It bridges user commands (dispatched from the Menu System or Webview UI) with persistence providers, background server processes (`LlamaServer`), and model configuration endpoints. This page documents `EnvService`, `ModelService`, `AgentService`, `ChatService`, `ApiKeyService`, `ServiceUtils`, and the four model addition strategies (`local`, `HuggingFace`, `external`, `OpenAI-compatible`).

---

## 1. Service Layer Architecture

The Services Layer sits between the entry points (Architect, Webview Provider, Menu System) and the persistent storage/server layers. Each service is instantiated as a component owned by the `Application` singleton.

```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        UserAction["User Selects QuickPick or Webview Action"]
    end

    subgraph "Code Entity Space"
        Architect["src/architect.ts"] -->|dispatches| ModelService["ModelService (src/services/model-service.ts)"]
        Architect -->|dispatches| EnvService["EnvService (src/services/env-service.ts)"]
        Architect -->|dispatches| AgentService["AgentService (src/services/agent-service.ts)"]
        Architect -->|dispatches| ChatService["ChatService (src/services/chat-service.ts)"]
        Architect -->|dispatches| ApiKeyService["ApiKeyService (src/services/api-key-service.ts)"]

        ModelService -->|uses strategy| LocalStrat["LocalModelStrategy (src/services/local-model-strategy.ts)"]
        ModelService -->|uses strategy| HfStrat["HfModelStrategy (src/services/hf-model-strategy.ts)"]
        ModelService -->|uses strategy| ExtStrat["ExternalModelStrategy (src/services/external-model-strategy.ts)"]
        ModelService -->|uses strategy| OaiStrat["OpenAiCompModelStrategy (src/services/openai-comp-model-strategy.ts)"]
        
        LocalStrat -->|calls helper| ServiceUtils["ServiceUtils (src/services/service-utils.ts)"]
        HfStrat -->|calls helper| ServiceUtils
        ExtStrat -->|calls helper| ServiceUtils
        OaiStrat -->|calls helper| ServiceUtils
    end

    UserAction --> Architect

    style ModelService fill:#fff,stroke:#333,stroke-width:1px
    style EnvService fill:#fff,stroke:#333,stroke-width:1px
    style AgentService fill:#fff,stroke:#333,stroke-width:1px
    style ChatService fill:#fff,stroke:#333,stroke-width:1px
    style ApiKeyService fill:#fff,stroke:#333,stroke-width:1px
    style ServiceUtils fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `src/services/model-service.ts:13-26`, `src/services/env-service.ts:14-19`, `src/services/agent-service.ts:11-17`, `src/services/chat-service.ts:9-14`, `src/services/api-key-service.ts:10-15`, `src/services/service-utils.ts:5-66`

---

## 2. EnvService

`EnvService` (`src/services/env-service.ts`) manages execution environments (`Env`), which bundle completion models, chat models, embedding models, tool models, agent configurations, and RAG/autostart toggles.

### Key Responsibilities
* **Persistence Validation**: Retrieves workspace-selected environments and auto-start configurations (`src/services/env-service.ts:21-36`).
* **Environment QuickPick Actions**: Displays environment lists, predefined environments, and last-used environments (`src/services/env-service.ts:38-122`).
* **Lifecycle Transitions**: Terminates running `llama.cpp` server processes across FIM, chat, embeddings, and tools before starting a new environment configuration (`src/services/env-service.ts:124-152`).

Sources: `src/services/env-service.ts:14-152`

---

## 3. ModelService and Model Strategies

`ModelService` (`src/services/model-service.ts`) orchestrates model management across four types: Completion, Chat, Embeddings, and Tools (`ModelType`). It delegates model creation workflows to specific strategy implementations conforming to `IAddStrategy`.

```mermaid
graph TD
    subgraph "Model Service & Strategies"
        MS["ModelService.processActions()"] -->|local| LMS["LocalModelStrategy.add()"]
        MS -->|hf| HFS["HfModelStrategy.add()"]
        MS -->|external| EMS["ExternalModelStrategy.add()"]
        MS -->|oaiComp| OAI["OpenAiCompModelStrategy.add()"]

        LMS -->|persists via| SU["ServiceUtils.addPersistModel()"]
        HFS -->|persists via| SU
        EMS -->|persists via| SU
        OAI -->|persists via| SU
    end

    style MS fill:#fff,stroke:#333,stroke-width:1px
    style LMS fill:#fff,stroke:#333,stroke-width:1px
    style HFS fill:#fff,stroke:#333,stroke-width:1px
    style EMS fill:#fff,stroke:#333,stroke-width:1px
    style OAI fill:#fff,stroke:#333,stroke-width:1px
    style SU fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `src/services/model-service.ts:13-149`, `src/services/service-utils.ts:8-28`

### 3.1 Local Model Strategy (`LocalModelStrategy`)
`LocalModelStrategy` (`src/services/local-model-strategy.ts`) prompts the user for a model name, a local CLI start command (defaulting to `llama serve` templates with specific `--ctx-size`, `-b`, and `--ub` parameters), an endpoint, and API key requirements (`src/services/local-model-strategy.ts:15-89`).

Sources: `src/services/local-model-strategy.ts:8-89`

### 3.2 HuggingFace Strategy (`HfModelStrategy`)
`HfModelStrategy` (`src/services/hf-model-strategy.ts`) allows users to search HuggingFace repositories via keyword, query model file structures for `.gguf` files, select quantization variants, and generate local `llama serve` commands (`src/services/hf-model-strategy.ts:33-127`).

Sources: `src/services/hf-model-strategy.ts:26-127`

### 3.3 External Model Strategy (`ExternalModelStrategy`)
`ExternalModelStrategy` (`src/services/external-model-strategy.ts`) registers pre-hosted or third-party endpoints by prompting for a user-friendly name, endpoint URL, provider-specific model identifier (`aiModel`), and authentication requirements (`src/services/external-model-strategy.ts:14-72`).

Sources: `src/services/external-model-strategy.ts:7-72`

### 3.4 OpenAI-Compatible Strategy (`OpenAiCompModelStrategy`)
`OpenAiCompModelStrategy` (`src/services/openai-comp-model-strategy.ts`) connects to OpenAI-compatible endpoints (including OpenRouter, LM Studio, or custom servers). It fetches available models dynamically via `GET /v1/models` using `axios`, presents context length and token pricing metrics in the QuickPick menu, and registers the chosen model (`src/services/openai-comp-model-strategy.ts:28-136`).

Sources: `src/services/openai-comp-model-strategy.ts:21-136`

### 3.5 Service Utilities (`ServiceUtils`)
`ServiceUtils` (`src/services/service-utils.ts`) provides static helpers used across model strategies:
* `addPersistModel`: Handles duplicate model name resolution, prompts for overwrites or unique names, updates VS Code configuration settings, and prompts to start the model (`src/services/service-utils.ts:8-28`).
* `getUniqueModelName`: Prompts the user if a model name conflict occurs (`src/services/service-utils.ts:30-53`).
* `sanitizeInput`: Trims whitespace from user inputs (`src/services/service-utils.ts:64-66`).

Sources: `src/services/service-utils.ts:5-66`

---

## 4. AgentService

`AgentService` (`src/services/agent-service.ts`) manages AI agent definitions, system instructions, and tool bindings.

### Key Operations
* **Agent Selection (`selectAgent`)**: Sets the active agent in `Application`, iterates over all registered tools, updates VS Code configuration flags (`tool_<name>_enabled`) based on the agent's tool whitelist, starts any associated tool model, and persists selection state (`src/services/agent-service.ts:112-130`).
* **Agent Deselection (`deselectAgent`)**: Clears the active agent, re-enables all tools, and updates persistence (`src/services/agent-service.ts:132-142`).
* **Agent Creation (`addAgent`)**: Triggers the webview agent editor interface (`src/services/agent-service.ts:144-147`).

Sources: `src/services/agent-service.ts:11-147`

---

## 5. ChatService

`ChatService` (`src/services/chat-service.ts`) handles chat session history persistence, loading, and deletion.

### Key Functions
* `selectChatFromList`: Displays persistent chat sessions via QuickPick and loads the selected session (`src/services/chat-service.ts:16-34`).
* `updateChatHistory`: Appends or updates the active chat in persistent storage (`src/services/chat-service.ts:36-42`).
* `deleteCurrentChat`: Prompts the user for confirmation and removes the active chat from history (`src/services/chat-service.ts:73-134`).

Sources: `src/services/chat-service.ts:9-134`

---

## 6. ApiKeyService

`ApiKeyService` (`src/services/api-key-service.ts`) manages secure storage of API keys mapped to specific model endpoints.

### Key Functions
* `processApiKeyActions`: Handles adding new API keys or editing/deleting existing keys stored in the persistence layer (`src/services/api-key-service.ts:28-69`). Keys are retrieved by endpoint during API requests (e.g., in `OpenAiCompModelStrategy`).

Sources: `src/services/api-key-service.ts:10-70`

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/configuration.ts](src/configuration.ts)

</details>



This page provides a high-level overview of the **llama-vscode** configuration system. The extension uses a centralized configuration model to manage connections to `llama.cpp` servers, model parameters, Retrieval-Augmented Generation (RAG) settings, and the agentic tool-calling system.

## Overview

The configuration system is anchored by the `Configuration` class [src/configuration.ts:9-164](). This class acts as a service locator for all settings defined in the `package.json` [package.json:234-235](). It synchronizes state between VS Code's workspace settings and the internal runtime components like `LlamaServer`, `Completion`, and `LlamaAgent`.

The system is categorized into four primary areas, each detailed in its own sub-page:

### 1. Extension Settings
Comprehensive reference for all standard VS Code settings. This includes fine-tuning the Fill-In-the-Middle (FIM) engine (e.g., `n_prefix`, `n_suffix`, `t_max_predict_ms`), configuring the RAG pipeline limits, and toggling specific agent tools (e.g., `tool_run_terminal_command_enabled`).
*   **Key Class:** `Configuration` [src/configuration.ts:9-107]()
*   **For details, see [Extension Settings](#4.1).**

### 2. Language Model Setup
Covers the "Four Pillars" of model roles: **Completion/FIM**, **Chat**, **Embeddings**, and **Tools**. It explains how to point the extension to different backends, whether they are local `llama.cpp` instances started via shell commands (`launch_completion`) or external OpenAI-compatible endpoints.
*   **Key Properties:** `endpoint`, `endpoint_chat`, `endpoint_embeddings`, `endpoint_tools` [src/configuration.ts:20-23]()
*   **For details, see [Language Model Setup](#4.2).**

### 3. Environments
Introduces the `Env` (Environment) abstraction. An environment is a saved preset containing a specific combination of models and settings. This allows users to quickly swap between a "Heavyweight" local setup and a "Lightweight" remote setup.
*   **Key Properties:** `envs_list`, `env_start_last_used` [src/configuration.ts:125-126]()
*   **For details, see [Environments](#4.3).**

### 4. UI and Translations
Documents the internationalization (i18n) system. The extension supports multiple languages (English, Bulgarian, German, Russian, Spanish, Chinese, French) using a static translation matrix.
*   **Key Logic:** `initUiLanguages` [src/configuration.ts:185-192]() and `translations` [src/translations.ts:1-5]()
*   **For details, see [UI and Translations](#4.4).**

## Configuration Data Flow

The following diagram illustrates how user settings flow from the VS Code UI into the core logic of the extension.

**Diagram: Configuration Resolution Flow**
```mermaid
graph TD
    subgraph "VS Code Space"
        User["User Settings UI"]
        JSON["settings.json"]
    end

    subgraph "Extension Logic (Configuration Class)"
        Config["Configuration Instance"]
        Update["updateConfigs()"]
        UI_Lang["initUiLanguages()"]
    end

    subgraph "Consumer Components"
        LS["LlamaServer"]
        Comp["Completion Provider"]
        Agent["LlamaAgent"]
        Webview["LlamaWebviewProvider"]
    end

    User --> JSON
    JSON -- "vscode.workspace.getConfiguration" --> Config
    Config --> Update
    Update -- "n_prefix / n_predict" --> Comp
    Update -- "endpoints / api_keys" --> LS
    Update -- "tool_enabled_flags" --> Agent
    Config --> UI_Lang
    UI_Lang -- "getUiText()" --> Webview
```
**Sources:** [src/configuration.ts:177-197](), [src/configuration.ts:185-192]()

## Model Role Mapping

The extension distinguishes between different model capabilities to optimize performance. A single `llama.cpp` server can handle multiple roles, or they can be distributed across different instances.

| Role | Configuration Property | Primary Use Case |
| :--- | :--- | :--- |
| **Completion** | `endpoint` | Inline code suggestions (FIM) |
| **Chat** | `endpoint_chat` | Sidebar chat conversations |
| **Embeddings** | `endpoint_embeddings` | RAG (Local file indexing) |
| **Tools** | `endpoint_tools` | Agentic tool-calling logic |

**Diagram: Entity Mapping - Config to Code**
```mermaid
classDiagram
    class "Configuration" {
        "endpoint" : string
        "endpoint_chat" : string
        "endpoint_embeddings" : string
        "endpoint_tools" : string
        "updateConfigs(config)" : void
    }

    class "LlamaServer" {
        "completion_endpoint" : string
        "chat_endpoint" : string
        "healthCheck()" : Promise
    }

    class "package.json" {
        "llama-vscode.endpoint" : default
        "llama-vscode.n_prefix" : 256
    }

    "package.json" ..> "Configuration" : defines properties
    "Configuration" --|> "LlamaServer" : provides endpoints
```
**Sources:** [src/configuration.ts:20-31](), [package.json:234-235]()

## Summary of Settings

| Category | Key Files | Purpose |
| :--- | :--- | :--- |
| **Definitions** | `package.json` | Declares settings visible in VS Code UI. |
| **Runtime State** | `src/configuration.ts` | Loads and provides settings to the app. |
| **Localization** | `src/translations.ts` | Contains the string matrix for supported languages. |

**Sources:** [src/configuration.ts:9-61](), [package.json:234-300](), [src/translations.ts:1-10]()

---

# Page: Extension Settings

# Extension Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/configuration.ts](src/configuration.ts)

</details>



This page provides detailed documentation of all available configuration parameters for the `llama.vscode` extension, detailing how settings are managed within the codebase by the `Configuration` class [src/configuration.ts:9-164]() and updated dynamically through VS Code workspace events.

## Overview and Purpose

The extension exposes comprehensive customization options via VS Code's configuration system (`llama-vscode.*`). These configurations control server endpoints, inference budgeting, Retrieval-Augmented Generation (RAG) chunking, agent permissions, and localization. 

The `Configuration` class [src/configuration.ts:9-164]() acts as the single source of truth for all runtime settings, parsing workspace configuration properties upon instantiation and updating them dynamically when changed.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ServerConfig["Server & Environment Settings"]
        ModelConfig["Completion & Inference Parameters"]
        RAGConfig["RAG & Context Management"]
        ToolConfig["Agent & Tool Settings"]
        UIConfig["UI & Localization Settings"]
    end

    subgraph "Code Entity Space"
        ConfigClass["Configuration class\n[src/configuration.ts:9-164]"]
        UpdateMethod["Configuration.updateConfigs()\n[src/configuration.ts:194]"]
        WorkspaceConfig["vscode.WorkspaceConfiguration\n[src/configuration.ts:164]"]
    end

    ServerConfig --> ConfigClass
    ModelConfig --> ConfigClass
    RAGConfig --> ConfigClass
    ToolConfig --> ConfigClass
    UIConfig --> ConfigClass
    
    WorkspaceConfig --> UpdateMethod
    UpdateMethod --> ConfigClass
```

Sources: [src/configuration.ts:9-164](), [src/configuration.ts:194-197]()

## Configuration Loading and Update Flow

When the extension activates, an instance of `Configuration` [src/configuration.ts:177-183]() queries the workspace settings using `vscode.workspace.getConfiguration("llama-vscode")` [src/configuration.ts:178](). The `Architect` subsystem monitors configuration changes to propagate updates in real time without restarting the editor host.

```mermaid
sequenceDiagram
    participant VSCode as "VS Code Workspace\n[vscode.workspace]"
    participant Architect as "Architect Subsystem"
    participant Config as "Configuration\n[src/configuration.ts:9]"
    participant Services as "Extension Services"

    VSCode->>Config: "getConfiguration('llama-vscode')"
    Config->>Config: "updateConfigs(config)"
    Config->>Config: "setLlamaRequestConfig()"
    
    Note over Architect: "Listens for workspace configuration changes"
    VSCode->>Architect: "onDidChangeConfiguration event"
    Architect->>Config: "updateOnEvent(event)"
    Config->>Config: "updateConfigs(new_config)"
    Config->>Services: "Properties accessed directly by reference"
```

Sources: [src/configuration.ts:164-183](), [src/configuration.ts:194-197]()

## Server & Environment Settings

These parameters govern HTTP connectivity to local or remote `llama.cpp` inference servers across four distinct model roles: Completion, Chat, Tools, and Embeddings.

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `endpoint` | string | `"http://127.0.0.1:8012"` | URL for the FIM completion server [src/configuration.ts:20](). |
| `endpoint_chat` | string | `"http://127.0.0.1:8011"` | URL for the chat model server [src/configuration.ts:21](). |
| `endpoint_tools` | string | `"http://127.0.0.1:8011"` | URL for the tool-calling/agent model server [src/configuration.ts:22](). |
| `endpoint_embeddings` | string | `"http://127.0.0.1:8010"` | URL for the embedding model server [src/configuration.ts:23](). |
| `api_key` | string | `""` | Bearer token for the completion endpoint [src/configuration.ts:34](). |
| `env_start_last_used` | boolean | `false` | Automatically start the last active environment on launch [src/configuration.ts:126](). |
| `only_one_local_model` | boolean | `false` | Restrict execution to a single local model instance [src/configuration.ts:60](). |

Sources: [src/configuration.ts:20-37](), [src/configuration.ts:60](), [src/configuration.ts:126]()

## Completion & Inference Parameters

Parameters in this group dictate context windows, token prediction limits, and timeouts utilized by the `Completion` runtime.

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `n_prefix` | number | `256` | Number of lines before cursor included in FIM prompt [src/configuration.ts:39](). |
| `n_suffix` | number | `64` | Number of lines after cursor included in FIM prompt [src/configuration.ts:40](). |
| `n_predict` | number | `128` | Maximum tokens to generate per completion request [src/configuration.ts:41](). |
| `t_max_prompt_ms` | number | `500` | Timeout threshold for server prompt processing in ms [src/configuration.ts:42](). |
| `t_max_predict_ms` | number | `2500` | Timeout threshold for token generation phase in ms [src/configuration.ts:43](). |
| `max_cache_keys` | number | `250` | Maximum capacity of the LRU completion cache [src/configuration.ts:46](). |
| `debounce_ms` | number | `0` | Milliseconds delay before auto-triggering completion [src/configuration.ts:33](). |

Sources: [src/configuration.ts:33-46]()

## RAG & Context Management

Controls workspace indexing, BM25 keyword filtering, vector re-ranking, and ring-buffer contexts.

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `rag_enabled` | boolean | `true` | Toggle RAG retrieval for chat and agent workflows [src/configuration.ts:69](). |
| `rag_max_files` | number | `10000` | Maximum workspace files indexed for RAG [src/configuration.ts:73](). |
| `rag_max_chunks` | number | `50000` | Maximum chunk database capacity [src/configuration.ts:74](). |
| `rag_max_bm25_filter_chunks` | number | `47` | Chunks retained after initial BM25 keyword pass [src/configuration.ts:75](). |
| `rag_max_embedding_filter_chunks`| number | `5` | Chunks retained after vector re-ranking pass [src/configuration.ts:76](). |
| `ring_n_chunks` | number | `16` | Maximum open-file chunks in `ExtraContext` buffer [src/configuration.ts:47](). |
| `ring_chunk_size` | number | `64` | Line count per ring buffer chunk [src/configuration.ts:48](). |

Sources: [src/configuration.ts:47-50](), [src/configuration.ts:69-76]()

## Agent & Tool Settings

Enables or restricts agent capabilities, terminal execution, file modification permissions, and iteration ceilings.

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `tools_max_iterations` | number | `50` | Maximum loop iterations before agent termination [src/configuration.ts:108](). |
| `tool_permit_file_changes` | boolean | `false` | Permit file edits without explicit interactive approvals [src/configuration.ts:89](). |
| `tool_run_terminal_command_enabled` | boolean | `true` | Allow agent execution of shell commands [src/configuration.ts:81](). |
| `tool_edit_file_enabled` | boolean | `true` | Enable single-file editing tools [src/configuration.ts:92](). |
| `tool_multi_edit_file_enabled` | boolean | `true` | Enable multi-file batch editing capabilities [src/configuration.ts:93](). |
| `auto_memory_enabled` | boolean | `true` | Enable automatic memory context retention across sessions [src/configuration.ts:109](). |

Sources: [src/configuration.ts:81-93](), [src/configuration.ts:108-109]()

## Health Check Settings

Configure background server probes to track inference server responsiveness.

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `health_check_interval_s` | number | `30` | Interval in seconds between health probes [src/configuration.ts:55](). |
| `health_check_compl_enabled` | boolean | `false` | Enable health checks for completion server [src/configuration.ts:56](). |
| `health_check_chat_enabled` | boolean | `false` | Enable health checks for chat server [src/configuration.ts:57](). |
| `health_check_embs_enabled` | boolean | `false` | Enable health checks for embeddings server [src/configuration.ts:58](). |
| `health_check_tools_enabled` | boolean | `false` | Enable health checks for tools server [src/configuration.ts:59](). |

Sources: [src/configuration.ts:55-59]()

## UI and Localization

Manages interface translations and status bar indicators.

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `language` | string | `"en"` | Localization language code (`en`, `bg`, `de`, `ru`, `es`, `cn`, `fr`) [src/configuration.ts:54](). |
| `show_info` | boolean | `true` | Display performance statistics in status bar [src/configuration.ts:44](). |

Sources: [src/configuration.ts:44](), [src/configuration.ts:54](), [src/configuration.ts:166-175]()

## Implementation: Language-Specific Toggles

```mermaid
graph LR
    Doc["TextDocument\n[vscode.TextDocument]"] --> LangID["languageId"]
    LangID --> Method["Configuration.isCompletionEnabled()\n[src/configuration.ts]"]
    Method --> Dict["languageSettings Record\n[src/configuration.ts:145]"]
    Dict --> Decision{"Completion Allowed?"}
```

Sources: [src/configuration.ts:145]()

---

# Page: Language Model Setup

# Language Model Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/constants.ts](src/constants.ts)
- [src/services/external-model-strategy.ts](src/services/external-model-strategy.ts)
- [src/services/hf-model-strategy.ts](src/services/hf-model-strategy.ts)
- [src/services/local-model-strategy.ts](src/services/local-model-strategy.ts)
- [src/services/model-service.ts](src/services/model-service.ts)
- [src/telegram-bot.ts](src/telegram-bot.ts)

</details>



This page details the four model type roles (`ModelType`) used by `llama.vscode`, how models are registered and managed using the four available add-model strategies (`IAddStrategy`), how API keys are handled via `ApiKeyService`, and how model health checks operate via `LlamaServer`.

Sources: [src/constants.ts:2-7](), [src/services/model-service.ts:13-26]()

---

## Model Type Roles

The extension classifies language models into four distinct operational roles. Each role is bound to a specific API call pattern, default network port, and configuration namespace defined in `MODEL_TYPE_CONFIG`.

| Role | `ModelType` Value | Default Port | Configuration Setting / Property | Runtime Usage |
|---|---|---|---|---|
| Completion (FIM) | `completion` | `8012` | `completion_models_list` / `selectedComplModel` | Inline code suggestions (`/infill`) [src/constants.ts:36-44]() |
| Chat | `chat` | `8011` | `chat_models_list` / `selectedChatModel` | Chat panel, text editing (`/v1/chat/completions`) [src/constants.ts:45-53]() |
| Embeddings | `embeddings` | `8010` | `embeddings_models_list` / `selectedEmbeddingsModel` | RAG pipeline, vectorization (`/v1/embeddings`) [src/constants.ts:54-62]() |
| Tools | `tools` | `8009` | `tools_models_list` / `selectedToolsModel` | Llama Agent tool-calling loop (`/v1/chat/completions` + tools) [src/constants.ts:63-71]() |

Sources: [src/constants.ts:2-72](), [src/configuration.ts:19-35]()

---

## The `LlmModel` Object Structure

Every model reference in the extension runtime conforms to the `LlmModel` interface. 

| Field | Type | Description |
|---|---|---|
| `name` | `string` | User-friendly display name rendered in Quick Pick lists [src/services/local-model-strategy.ts:24-32]() |
| `endpoint` | `string` | Base URL of the HTTP endpoint (`http://host:port`) [src/services/local-model-strategy.ts:60-60]() |
| `aiModel` | `string` | Specific model identifier string passed to external/OpenAI-compatible APIs [src/services/external-model-strategy.ts:45-50]() |
| `isKeyRequired` | `boolean` | Flag indicating if a Bearer token is needed for authorization [src/services/local-model-strategy.ts:68-68]() |
| `localStartCommand` | `string` | Shell command executed to spin up a local `llama-server` process [src/services/local-model-strategy.ts:39-47]() |

Sources: [src/services/local-model-strategy.ts:69-75](), [src/services/external-model-strategy.ts:52-58]()

---

## Model Lists and Predefined Models

User-configured models are stored in array configuration settings corresponding to each `ModelType`. In addition to user definitions, the extension exposes a set of built-in models via `PREDEFINED_LISTS` in `src/lists.ts`. These predefined entries are loaded dynamically into Quick Pick selections with a `(predefined)` prefix label.

Sources: [src/lists.ts:3-131](), [src/services/model-service.ts:149-153]()

---

## Adding Models: Four Strategies

The `ModelService` (`src/services/model-service.ts`) dispatches model addition tasks to one of four strategy implementations of the `IAddStrategy` interface:

1. **`LocalModelStrategy`** (`src/services/local-model-strategy.ts`): Configures and launches a local `llama-server` process using GGUF binaries.
2. **`ExternalModelStrategy`** (`src/services/external-model-strategy.ts`): Connects to an existing standalone server endpoint.
3. **`HfModelStrategy`** (`src/services/hf-model-strategy.ts`): Queries the HuggingFace Hub to search for and download models.
4. **`OpenAiCompModelStrategy`**: Connects to OpenAI-compatible endpoints (e.g., OpenRouter).

### Diagram: Strategy Dispatch (Code Entity Space)

```mermaid
flowchart TD
    ModelService["ModelService.processActions()"] -->|local| LocalStrategy["LocalModelStrategy.add()"]
    ModelService -->|external| ExtStrategy["ExternalModelStrategy.add()"]
    ModelService -->|hf| HfStrategy["HfModelStrategy.add()"]
    ModelService -->|oaiComp| OaiStrategy["OpenAiCompModelStrategy.add()"]
    
    LocalStrategy --> Persist["ServiceUtils.addPersistModel()"]
    ExtStrategy --> Persist
    HfStrategy --> Persist
    OaiStrategy --> Persist
```
*Sources: [src/services/model-service.ts:94-132](), [src/services/local-model-strategy.ts:15-89](), [src/services/external-model-strategy.ts:14-72](), [src/services/hf-model-strategy.ts:33-79]()

---

## Selecting and Starting a Model

When a user selects a model from the Quick Pick interface, `ModelService` executes a startup sequence that manages API keys, terminates any existing terminal process for that model type, and spawns a new terminal session with the `localStartCommand`.

### Diagram: Model Selection & Terminal Execution Sequence (Code Entity Space)

```mermaid
sequenceDiagram
    participant MS as "ModelService"
    participant LS as "LlamaServer"
    participant Term as "vscode.Terminal"
    participant Conf as "Configuration"

    MS->>MS: "ApiKeyService.addApiKey(model)"
    MS->>Conf: "Application.setSelectedModel(type, model)"
    MS->>LS: "killFimCmd() / killChatCmd()"
    LS->>Term: "terminal.dispose()"
    MS->>LS: "shellFimCmd(localStartCommand)"
    LS->>Term: "vscode.window.createTerminal()"
    Term->>Term: "terminal.sendText(command)"
```
*Sources: [src/services/model-service.ts:191-198](), [src/llama-server.ts:581-651]()

---

## API Key Management

API keys are managed via `ApiKeyService` and persisted securely through the `Persistence` abstraction layer. 

- **Storage**: Keys are keyed by the target model's `endpoint` URL using `app.persistence.setApiKey(endpoint, key)`.
- **Injection**: During outgoing HTTP requests, `Configuration.setLlamaRequestConfig()` fetches the corresponding API key from persistence if `isKeyRequired` evaluates to true.

Sources: [src/services/api-key-service.ts:28-69](), [src/configuration.ts:339-388]()

---

## Model Health Checks

Health monitoring is executed via `LlamaServer.checkHealth()`, which performs an HTTP `GET /health` query against the target server endpoint.

- **Manual Checks**: Triggered on-demand via `ModelService.checkModelHealth()`.
- **Periodic Checks**: Automated polling managed by `health_check_interval_s` (default: `30` seconds) for models where health checking is enabled in extension settings.

Sources: [src/llama-server.ts:837-867](), [src/services/model-service.ts:438-470]()

---

## Configuration Wiring Architecture

```mermaid
flowchart TD
    subgraph "Service Layer"
        MS["ModelService"]
        API["ApiKeyService"]
    end

    subgraph "Strategy Implementations"
        LMS["LocalModelStrategy"]
        EMS["ExternalModelStrategy"]
        HMS["HfModelStrategy"]
    end

    subgraph "Runtime Infrastructure"
        LS["LlamaServer"]
        Persist["Persistence"]
    end

    MS --> LMS & EMS & HMS
    LMS & EMS & HMS --> Persist
    API --> Persist
    Persist --> LS
    LS -->|"GET /health"| Endpoint["ModelEndpoint"]
```
*Sources: [src/services/model-service.ts:17-26](), [src/llama-server.ts:837-867](), [src/services/api-key-service.ts:28-69]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lists.ts](src/lists.ts)
- [src/persistence.ts](src/persistence.ts)
- [src/services/agent-service.ts](src/services/agent-service.ts)
- [src/services/env-service.ts](src/services/env-service.ts)
- [src/test/suite/env-start-last-used.test.ts](src/test/suite/env-start-last-used.test.ts)

</details>



This page documents the **Environment** (`Env`) concept in llama.vscode: what an environment contains, how to create, select, and stop one, the set of predefined environments shipped with the extension, and the `env_start_last_used` auto-start feature.

For documentation on the individual model roles that environments bundle together, see [Language Model Setup (4.2)](). For the UI panel that lets you build a new environment interactively, see [Environment View (5.3)]().

---

## What Is an Environment?

An **environment** (`Env`) is a named snapshot that bundles up to four model role assignments plus an agent selection and three feature flags into a single selectable unit. Selecting an environment atomically replaces all running servers and active selections.

The `Env` interface is defined in `src/types.ts`: [src/types.ts:47-58]().

| Field | Type | Purpose |
|---|---|---|
| `name` | `string` | Display name (required) |
| `description` | `string?` | Human-readable purpose / when to use |
| `completion` | `LlmModel?` | FIM / inline completion model |
| `chat` | `LlmModel?` | Chat and text-editing model |
| `embeddings` | `LlmModel?` | RAG embeddings model |
| `tools` | `LlmModel?` | Agent tool-calling model |
| `agent` | `Agent?` | Default agent to activate |
| `ragEnabled` | `boolean?` | Whether to enable RAG on selection |
| `complEnabled` | `boolean?` | Whether to enable inline completions |
| `envStartLastUsed` | `boolean?` | Whether to auto-start this env on next launch |

Any field that is omitted (`undefined`) **inherits** the currently active value when the environment is started — the existing selection is left unchanged for that role [src/services/env-service.ts:124-152]().

**Sources:** [src/types.ts:47-58](), [src/services/env-service.ts:124-152]()

---

## Environment Structure Diagram

**`Env` data structure and its relationship to `LlmModel`**

```mermaid
classDiagram
    class Env {
        +string name
        +string description
        +LlmModel completion
        +LlmModel chat
        +LlmModel embeddings
        +LlmModel tools
        +Agent agent
        +boolean ragEnabled
        +boolean complEnabled
        +boolean envStartLastUsed
    }
    class LlmModel {
        +string name
        +string endpoint
        +string localStartCommand
        +string aiModel
        +boolean isKeyRequired
    }
    class Agent {
        +string name
        +string description
        +string[] systemInstruction
        +LlmModel toolsModel
        +string[] tools
    }
    Env --> LlmModel : "completion"
    Env --> LlmModel : "chat"
    Env --> LlmModel : "embeddings"
    Env --> LlmModel : "tools"
    Env --> Agent : "agent"
```

**Sources:** [src/types.ts:39-66]()

---

## EnvService

All environment operations are handled by the `EnvService` class in `src/services/env-service.ts`. It acts as the controller for the environment lifecycle, interacting with `LlamaServer` to manage processes and `Configuration` to persist settings.

**`EnvService` method summary**

```mermaid
flowchart TD
    A["EnvService"] --> B["selectEnv()"]
    A --> C["selectStartEnv()"]
    A --> D["addEnv()"]
    A --> E["stopEnv()"]
    A --> F["deleteEnv()"]
    A --> G["viewEnv()"]
    A --> H["exportEnv()"]
    A --> I["importEnv()"]
    A --> J["getActions()"]
    A --> K["processActions()"]

    B --> |"shows Quick Pick\nuser picks env"| C
    C --> |"kills all servers\nstarts new servers\napplies config flags"| L["LlamaServer kill/shell cmds"]
    D --> |"captures current\nmodel state"| M["persistEnv()"]
    E --> |"kills all servers\nclears all selections"| L
```

**Sources:** [src/services/env-service.ts:14-521]()

---

## Selecting and Starting an Environment

Calling `selectEnv` [src/services/env-service.ts:98-122]() presents a VS Code Quick Pick list containing:

1. User-created environments from `configuration.envs_list`.
2. Predefined environments (prefixed with `(predefined)`) from `PREDEFINED_LISTS` [src/services/env-service.ts:99-101]().
3. A "Last used env" entry loaded from `persistence.getValue(PERSISTENCE_KEYS.SELECTED_ENV)` when one is available [src/services/env-service.ts:102-105]().

After the user picks an item, `selectStartEnv` [src/services/env-service.ts:124-203]() is called:

1. **Teardown**: All four running llama-server processes are killed via `killFimCmd`, `killChatCmd`, `killEmbeddingsCmd`, and `killToolsCmd` [src/services/env-service.ts:136-139]().
2. **Inheritance**: For each model role, the env's value is applied or the current model is inherited if the env's field is `undefined`.
3. **Activation**: Launching new server processes or binding endpoints.
4. **Persistence**: Config flags (`ragEnabled`, `envStartLastUsed`, `complEnabled`) are written back to VS Code settings.
5. **State Update**: The selected env is persisted via `app.setSelectedEnv(env)` and the webview is refreshed.

**Sources:** [src/services/env-service.ts:98-122](), [src/services/env-service.ts:124-203]()

---

## Stopping an Environment

Stopping an environment performs a complete teardown of server processes, clears model slots, deselects any active agents, and resets the active environment pointer in persistence [src/services/env-service.ts:292-305]().

**Sources:** [src/services/env-service.ts:292-305]()

---

## Creating a New Environment

`addEnv` captures the current runtime state as a new persisted environment by reading active completion, chat, embeddings, and tools models from `Application`, prompting for a name/description, and saving the snapshot to configuration [src/services/env-service.ts:206-261]().

**Sources:** [src/services/env-service.ts:206-261]()

---

## Export and Import

Environments can be serialized to and from JSON files for sharing or backup via `exportEnv` and `importEnv` functions in `EnvService` [src/services/env-service.ts:307-360]().

**Sources:** [src/services/env-service.ts:307-360]()

---

## `env_start_last_used` Auto-Start Feature

When an environment has `envStartLastUsed: true` and it is selected, the configuration key `env_start_last_used` is enabled. The extension reads this setting at startup to re-select the last persisted environment automatically.

**Sources:** [src/services/env-service.ts:186-197](), [src/test/suite/env-start-last-used.test.ts:1-154]()

---

## Predefined Environments

Predefined environments are defined in `PREDEFINED_LISTS` under various categories (`COMPLETIONS`, `CHATS`, `EMBEDDINGS`, `TOOLS`) [src/lists.ts:3-139](). They appear in Quick Pick lists prefixed with `(predefined)` and cannot be deleted.

**Sources:** [src/lists.ts:3-139]()

---

## UI Interaction Flow

**Environment lifecycle from the webview header**

```mermaid
sequenceDiagram
    participant User
    participant "App.tsx" as UI
    participant "LlamaWebviewProvider" as WVP
    participant "EnvService" as ES
    participant "LlamaServer" as LS

    User->>UI: "clicks Select Env"
    UI->>WVP: "postMessage({ command: 'selectEnv' })"
    WVP->>ES: "selectEnv(envs_list, true)"
    ES->>User: "QuickPick: user envs + predefined + last used"
    User->>ES: "picks an env"
    ES->>LS: "killFimCmd / killChatCmd / killEmbeddingsCmd / killToolsCmd"
    ES->>User: "confirm dialog"
    User->>ES: "confirms"
    ES->>LS: "shellFimCmd / shellChatCmd / shellEmbeddingsCmd / shellToolsCmd"
    ES->>WVP: "updateLlamaView()"
    WVP->>UI: "postMessage({ command: 'updateEnv', model: name })"
    UI->>User: "header shows env name"

    User->>UI: "clicks Deselect Env"
    UI->>WVP: "postMessage({ command: 'stopEnv' })"
    WVP->>ES: "stopEnv()"
    ES->>LS: "kill all four servers"
    ES->>WVP: "updateLlamaView()"
```

**Sources:** [src/services/env-service.ts:79-102](), [src/services/env-service.ts:292-305]()

---

## Available Actions via Quick Pick Menu

`EnvService.getActions()` [src/services/env-service.ts:38-66]() returns the items dispatched by `processActions` [src/services/env-service.ts:68-96]():

| Action Label Key | Handler |
|---|---|
| `selectStartEnv` | `selectEnv(envs_list, true)` |
| `deselectStopEnv` | `stopEnv()` |
| `addEnv` | `llamaWebviewProvider.showEnvViewInUi()` |
| `viewEnvDetails` | `viewEnv(envs_list)` |
| `deleteEnv` | `deleteEnv(envs_list, SETTING_NAME_FOR_LIST.ENVS)` |
| `exportEnv` | `exportEnv(envs_list)` |
| `importEnv` | `importEnv(envs_list, SETTING_NAME_FOR_LIST.ENVS)` |
| `downloadUploadEnvsOnline` | Opens GitHub discussions URL |

**Sources:** [src/services/env-service.ts:38-96]()

---

# Page: UI and Translations

# UI and Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chat-with-ai.ts](src/chat-with-ai.ts)
- [src/constants.ts](src/constants.ts)
- [src/telegram-bot.ts](src/telegram-bot.ts)
- [src/translations.ts](src/translations.ts)

</details>



This document describes the internationalization (i18n) system for `llama.vscode`, explaining how the extension manages and displays UI text in multiple languages. It covers the translation infrastructure, the `UI_TEXT_KEYS` constants layer, language selection mechanism, and how UI components access translated strings.

## 1. Translation System Overview

The `llama.vscode` extension includes a built-in translation system that supports multiple languages without requiring external localization libraries. The system consists of a centralized translation data storage and utilities for accessing translated strings based on the user's language preference.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        en["'English'"]
        bg["'Bulgarian'"]
        de["'German'"]
        ru["'Russian'"]
        es["'Spanish'"]
        cn["'Chinese'"]
        fr["'French'"]
    end

    subgraph "Code Entity Space"
        translationsArray["translations: string[][] (src/translations.ts)"]
        uiTextKeys["UI_TEXT_KEYS (src/constants.ts)"]
        getUiText["getUiText() function"]
    end

    en -->|"Index 0"| translationsArray
    bg -->|"Index 1"| translationsArray
    de -->|"Index 2"| translationsArray
    
    uiTextKeys -->|"Key Reference"| getUiText
    translationsArray -->|"Array Lookup"| getUiText
```

Sources: [src/translations.ts:25-31](), [src/constants.ts:111-171]()

The translation system currently supports the following languages via a fixed index mapping:

| Index | Language Code | Language Name |
|-------|--------------|---------------|
| 0     | en           | English       |
| 1     | bg           | Bulgarian     |
| 2     | de           | German        |
| 3     | ru           | Russian       |
| 4     | es           | Spanish       |
| 5     | cn           | Chinese       |
| 6     | fr           | French        |

Sources: [src/telegram-bot.ts:20-23]()

## 2. Translation Data Structure

The core of the translation system is the `translations` array defined in [src/translations.ts:25-50](). This is a two-dimensional array where each row represents a specific UI string and each column represents a language.

```mermaid
graph TD
    subgraph "src/translations.ts"
        translations["translations Array"]
        row1["Row 0: 'no suggestion'"]
        row2["Row 1: 'thinking...'"]
        rowN["Row N: ..."]
        
        translations --> row1
        translations --> row2
        translations --> rowN
        
        subgraph "Language Columns"
            col0["[0]: en"]
            col1["[1]: bg"]
            col2["[2]: de"]
            col3["[3]: ru"]
            col4["[4]: es"]
            col5["[5]: cn"]
            col6["[6]: fr"]
        end
        
        row1 --> col0
        row1 --> col1
        row1 --> col2
    end
```

Sources: [src/translations.ts:25-50]()

### UI_TEXT_KEYS Constants

To avoid hardcoding strings throughout the codebase, the extension uses `UI_TEXT_KEYS` in [src/constants.ts:111-171](). These constants serve as the primary keys for looking up translations.

| Constant Key | English Value (Default) | Purpose |
|--------------|-------------------------|---------|
| `chatWithAI` | "Chat with AI" | Chat button label |
| `actions` | "Actions" | Menu separator |
| `enterName` | "Enter agent command name" | Agent command text |
| `disable` | "Disable" | Common toggle |

Sources: [src/constants.ts:111-171]()

## 3. Initialization and Data Flow

The configuration layer initializes the translation maps during startup. It transforms the flat `translations` array into an indexed structure for efficient retrieval.

```mermaid
sequenceDiagram
    participant T as translations (src/translations.ts)
    participant C as Configuration Service
    participant UI as UI Components

    Note over C: Initialization parses translations array
    C->>T: Access translations[][]
    loop for each language column index
        C->>C: Map English key to translated string
    end
    
    UI->>C: getUiText(UI_TEXT_KEYS)
    C->>C: Look up current language map
    C-->>UI: Return translated string or English fallback
```

Sources: [src/translations.ts:25-50](), [src/constants.ts:111-171]()

### Initialization Logic
The translation loader iterates through the supported language indices (0-6) and associates each English string (index 0) with its localized counterpart at the corresponding column index [src/translations.ts:25-50]().

Sources: [src/translations.ts:25-50]()

## 4. Language Resolution and Fallback

The extension determines the active language based on the configured language setting. If a specific language pack is missing or the translation for a specific key is not found in the selected language, the system defaults to the English (`en`) entry.

```typescript
// Conceptual language resolution flow
let langTexts = this.uiLanguages.get(this.language);
if (langTexts == undefined) langTexts = this.uiLanguages.get("en");
return langTexts?.get(uiText);
```

Sources: [src/telegram-bot.ts:20-23]()

## 5. Implementation in UI Components

### Extension Host (VS Code UI)
Backend components like commands, chat dialogs, and Telegram bot handlers use `getUiText` methods from the application configuration [src/chat-with-ai.ts:32-45](), [src/telegram-bot.ts:20-23]().

```typescript
// Example from src/chat-with-ai.ts
const enableSendPrompt = await this.app.dialogs.showYesNoDialog(
    this.app.configuration.getUiText("Send prompt from editor is disabled. Do you want to enable it?") ?? ""
);
```

Sources: [src/chat-with-ai.ts:32-45](), [src/telegram-bot.ts:20-23]()

### Telegram Bot Integration
The Telegram bot module utilizes `UI_TEXT_KEYS` to generate localized command help messages and status notifications depending on supported language definitions [src/telegram-bot.ts:20-23]().

Sources: [src/telegram-bot.ts:20-23]()

## 6. Adding New Translatable Strings

To add a new string to the UI:

1. **Define the Key**: Add a new key-value pair to `UI_TEXT_KEYS` in [src/constants.ts:111-171]().
2. **Add Translations**: Update the `translations` array in [src/translations.ts:25-50]().
   * Follow the format: `["English", "Bulgarian", "German", "Russian", "Spanish", "Chinese", "French"],`
3. **Use the Key**: Call `app.configuration.getUiText(UI_TEXT_KEYS.yourNewKey)` in the desired component.

The `src/translations.ts` file includes a built-in LLM prompt header to assist developers in generating consistent translations across all supported languages [src/translations.ts:1-24]().

Sources: [src/translations.ts:1-24](), [src/constants.ts:111-171]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-webview-provider.ts](src/llama-webview-provider.ts)
- [ui/src/App.tsx](ui/src/App.tsx)
- [ui/src/styles.css](ui/src/styles.css)

</details>



This page describes the overall architecture of the llama.vscode sidebar panel: how VS Code hosts the webview, how the extension backend and the React frontend communicate, and an overview of the available views. 

As a parent page, this section provides a high-level overview. For deep technical details on specific subsystems, refer to the child pages:
- [Webview Provider](#5.1) — `LlamaWebviewProvider` initialization, message routing, and state persistence.
- [Agent View](#5.2) — The chat and agent interaction interface rendered by `AgentView`.
- [Environment View](#5.3) — Model selection, health indicators, and environment controls rendered by `AddEnvView`.
- [Agent Editor](#5.4) — Agent creation, system instructions, and CRUD lifecycle via `AgentEditor` and `AgentService`.

---

## Overview

The extension's UI lives in a VS Code **sidebar webview panel**. The panel is backed by a single React application bundled into `ui/dist/bundle.js`. The extension host and the React app run in separate JavaScript environments and exchange data exclusively through the VS Code `postMessage` API.

The entry point on the extension side is `LlamaWebviewProvider` [src/llama-webview-provider.ts:12-21](). On the React side, the entry point is the `App` component [ui/src/App.tsx:7-15]().

Sources: [src/llama-webview-provider.ts:12-21](), [ui/src/App.tsx:7-15]()

---

## Physical Layout

**Host layout** — VS Code sidebar panel bridging the extension host and webview sandbox.

```mermaid
flowchart TD
    subgraph VSCode["VS Code Process"]
        VSCodeSidebar["VSCodeSidebar\n(viewType: llama-vscode.webview)"]
    end

    subgraph ExtHost["Extension Host Process"]
        Provider["LlamaWebviewProvider\n(src/llama-webview-provider.ts)"]
        AppClass["Application\n(src/application.ts)"]
    end

    subgraph WebviewEnv["Webview Sandbox"]
        Webview["WebviewView\n(iframe)"]
        HTML["index.html\n(ui/dist/index.html)"]
        React["App\n(ui/src/App.tsx)"]
    end

    VSCodeSidebar --> Provider
    Provider --> AppClass
    Provider -->|"resolveWebviewView"| Webview
    Webview -->|"loads"| HTML
    HTML -->|"bundle.js"| React
```

Sources: [src/llama-webview-provider.ts:12-21](), [src/application.ts:1-10](), [ui/src/App.tsx:7-15]()

The `resolveWebviewView` method sets `enableScripts: true` and restricts `localResourceRoots` to the `ui/dist` directory. It reads `ui/dist/index.html`, rewrites the `bundle.js` source attribute to a webview-safe URI via `webview.asWebviewUri`, and sets the result as the HTML content.

---

## Communication Model

Every interaction between the extension host and the React app is a structured message object with a `command` field. There are two directions:

- **React → Extension host**: `vscode.postMessage({ command, ...payload })`
- **Extension host → React**: `webviewView.webview.postMessage({ command, ...payload })`

The `LlamaWebviewProvider` maintains a map of command handlers [src/llama-webview-provider.ts:22-90]() that dispatch incoming messages to backend services such as `llamaagent`, `chatService`, or `modelService`.

**Communication flow diagram**

```mermaid
sequenceDiagram
    participant React as "App\n(ui/src/App.tsx)"
    participant Provider as "LlamaWebviewProvider\n(src/llama-webview-provider.ts)"
    participant Agent as "LlamaAgent\n(src/llama-agent.ts)"

    Note over React: User triggers action
    React->>Provider: postMessage({ command: "sendText", text: "..." })
    Provider->>Agent: app.llamaAgent.run(message.text)
    
    Note over Agent: Processing execution
    Agent->>Provider: updateLlamaView()
    Provider->>React: webview.postMessage({ command: "updateText", text: "..." })
    Note over React: setDisplayText(message.text)
```

Sources: [src/llama-webview-provider.ts:22-90](), [src/llama-webview-provider.ts:133-138](), [ui/src/App.tsx:75-123]()

---

## View Routing

The React `App` component manages a `view` state variable that determines which top-level component is rendered [ui/src/App.tsx:48-50](). The extension host drives view changes by posting `{ command: 'updateView', text: <viewName> }`. For implementation details, see [Webview Provider](#5.1).

| `view` value | React Component | Target File | Purpose |
|---|---|---|---|
| `"agent"` | `AgentView` | `ui/src/components/AgentView.tsx` | Chat and agent interactions |
| `"agenteditor"` | `AgentEditor` | `ui/src/components/AgentEditor.tsx` | Create or edit custom agents |
| `"airunner"` | `AIRunnerView` | `ui/src/components/AIRunnerView.tsx` | Lightweight AI runner |
| `"addenv"` | `AddEnvView` | `ui/src/components/AddEnvView.tsx` | Model selection and environment setup |

Sources: [ui/src/App.tsx:11-14](), [ui/src/App.tsx:48-50](), [ui/src/App.tsx:206-260]()

**View routing diagram**

```mermaid
flowchart LR
    AppState["App\n(ui/src/App.tsx)"]

    AgentView["AgentView\n(ui/src/components/AgentView.tsx)"]
    AgentEditor["AgentEditor\n(ui/src/components/AgentEditor.tsx)"]
    AIRunnerView["AIRunnerView\n(ui/src/components/AIRunnerView.tsx)"]
    AddEnvView["AddEnvView\n(ui/src/components/AddEnvView.tsx)"]

    AppState -->|"view === 'agent'"| AgentView
    AppState -->|"view === 'agenteditor'"| AgentEditor
    AppState -->|"view === 'airunner'"| AIRunnerView
    AppState -->|"view === 'addenv'"| AddEnvView
```

Sources: [ui/src/App.tsx:48-50](), [ui/src/App.tsx:206-260]()

---

## State Persistence

The `App` component persists its state across webview hide/show cycles using `vscode.getState()` and `vscode.setState()` [ui/src/App.tsx:17-71](). Persisted fields include draft text, active models, selected agents, environment state, and current view tabs.

Sources: [ui/src/App.tsx:17-71]()

---

## Summary of Child Views

- **Webview Provider**: For details on extension-side message handling, registration, and state initialization, see [Webview Provider](#5.1).
- **Agent View**: For details on the chat interface, context chips, file selectors, and message protocol, see [Agent View](#5.2).
- **Environment View**: For details on environment management, health indicators, and model configuration, see [Environment View](#5.3).
- **Agent Editor**: For details on custom agent CRUD operations, system instructions, and tool bindings, see [Agent Editor](#5.4).

Sources: [src/llama-webview-provider.ts:12-90](), [ui/src/App.tsx:1-318]()

---

# Page: Webview Provider

# Webview Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-webview-provider.ts](src/llama-webview-provider.ts)
- [ui/src/App.tsx](ui/src/App.tsx)
- [ui/src/index.tsx](ui/src/index.tsx)
- [ui/src/styles.css](ui/src/styles.css)
- [ui/src/types/vscode.ts](ui/src/types/vscode.ts)

</details>



This page covers the backend-to-frontend bridge layer: the `LlamaWebviewProvider` class in `src/llama-webview-provider.ts` and the React `App` component in `ui/src/App.tsx`. Together they form the host/webview communication channel and the view-routing system for the sidebar panel.

For documentation of the individual views rendered inside the webview, see [Agent View](5.2), [Environment View](5.3), and [Agent Editor](5.4). For the backend services that the provider delegates to, see [Application and Architect](3.1).

---

## Overview

The VS Code webview model requires two separate JavaScript runtimes: the *extension host* (Node.js, has full API access) and the *webview* (sandboxed browser-like context, no Node.js). `LlamaWebviewProvider` lives in the extension host and owns the `vscode.WebviewView`. The React `App` component lives in the webview context. The only channel between them is the `postMessage` API.

**Structural roles:**

| Class / File | Runtime | Role |
|---|---|---|
| `LlamaWebviewProvider` [src/llama-webview-provider.ts:12-90]() | Extension host | VS Code provider, message router, state pusher |
| `App` (`ui/src/App.tsx`) [ui/src/App.tsx:7-187]() | Webview (browser) | React root, view router, state persistence |
| `ui/dist/bundle.js` | Webview (browser) | Compiled React app served as a static asset |

Sources: [src/llama-webview-provider.ts:12-90](), [ui/src/App.tsx:7-187]()

---

## LlamaWebviewProvider

### Registration

`LlamaWebviewProvider` implements `vscode.WebviewViewProvider` and declares the static view type identifier `llama-vscode.webview` [src/llama-webview-provider.ts:12-13](). It is instantiated by `Application` and registered with VS Code through `Architect`. Once registered, VS Code calls `resolveWebviewView` the first time the sidebar panel becomes visible.

### Initialization sequence

**Webview initialization flow:**

```mermaid
sequenceDiagram
    participant "VS Code" as vsc
    participant "LlamaWebviewProvider" as provider
    participant "Webview (React)" as wv

    "vsc"->>provider: "resolveWebviewView()"
    provider->>provider: "set enableScripts, localResourceRoots"
    provider->>provider: "_getHtmlForWebview() — patch bundle.js URI"
    provider->>wv: "load HTML + bundle.js"
    provider->>provider: "register onDidReceiveMessage handler"
    note over provider: "setTimeout 1000ms"
    provider->>wv: "postMessage: updateText (welcome)"
    provider->>wv: "postMessage: updateToolsModel"
    provider->>wv: "postMessage: updateChatModel"
    provider->>wv: "postMessage: updateEmbeddingsModel"
    provider->>wv: "postMessage: updateCompletionModel"
    provider->>wv: "postMessage: updateAgent, updateEnv"
    provider->>wv: "postMessage: updateContextFiles"
```

Sources: [src/llama-webview-provider.ts:12-90]()

### HTML loading

`_getHtmlForWebview` reads the pre-built `ui/dist/index.html` from disk and rewrites the `src="bundle.js"` attribute to a secure `webview.asWebviewUri(...)` URI. If `ui/dist/index.html` does not exist (i.e., the React app has not been built), `_getErrorHtml` returns a fallback page with build instructions.

`localResourceRoots` is set to the extension root and `ui/dist` so VS Code allows these static files to be loaded.

Sources: [src/llama-webview-provider.ts:12-90]()

---

## Bidirectional Message Bus

All communication between the extension host and the webview goes through `postMessage`. Neither side can directly call methods on the other.

### Outbound: Extension Host → Webview

The provider sends messages in two ways:

1. **Direct** — `webviewView.webview.postMessage(...)`: used when the webview reference is immediately available.
2. **Via VS Code command** — `vscode.commands.executeCommand('llama-vscode.webview.postMessage', {...})`: used from public methods like `updateLlamaView`, `logInUi`, `setState`, and `setView`, which may be called from anywhere in the extension.

**Outbound message commands:**

| Command | Payload fields | Recipient state |
|---|---|---|
| `updateText` | `text` | `displayText` |
| `updateCurrentState` | `text` | `currentState` |
| `updateView` | `text` (view name) | `view` [ui/src/App.tsx:99-101]() |
| `updateToolsModel` | `model` | `currentToolsModel` [ui/src/App.tsx:78-80]() |
| `updateChatModel` | `model` | `currentChatModel` [ui/src/App.tsx:84-86]() |
| `updateEmbeddingsModel` | `model` | `currentEmbeddingsModel` [ui/src/App.tsx:87-89]() |
| `updateCompletionModel` | `model` | `currentCompletionModel` [ui/src/App.tsx:90-92]() |
| `updateTmpAgentModel` | `model` | `currentAgentModel` [ui/src/App.tsx:81-83]() |
| `updateAgent` | `agent` | `currentAgent` [ui/src/App.tsx:93-95]() |
| `updateEnv` | `model` (env name) | `currentEnv` [ui/src/App.tsx:96-98]() |
| `updateContextFiles` | `files` (Map entries) | `contextFiles` [ui/src/App.tsx:102-104]() |
| `updateContextImage` | `image` | `imagePath` [ui/src/App.tsx:105-107]() |
| `updateFileList` | `files` | file selector overlay |
| `updateAgentTools` | `files` (Map entries) | `agentEditTools` |
| `loadAgent` | `name`, `description`, `systemInstruction`, `toolsModel`, `tools` | `agentEditDetails`, `agentEditTools` [ui/src/App.tsx:111-115]() |
| `vscodeSettingValue` | `key`, `value` | individual setting display |
| `focusTextarea` | _(none)_ | focuses input element |

Sources: [src/llama-webview-provider.ts:12-90](), [ui/src/App.tsx:75-123]()

### Inbound: Webview → Extension Host

Messages from the React app arrive via `onDidReceiveMessage`. The handler routes through `commandHandlers` Map [src/llama-webview-provider.ts:22-90]().

**Inbound message routing diagram:**

```mermaid
flowchart TD
    wv["Webview postMessage"]

    wv --> A["sendText / sendAgentCommand"]
    wv --> B["clearText"]
    wv --> C["stopSession"]
    wv --> D["selectModelWithTools / selectModelForChat / selectModelForEmbeddings / selectModelForCompletion"]
    wv --> E["deselectCompletionModel / deselectChatModel / deselectEmbsModel / deselectToolsModel / deselectAgentModel"]
    wv --> F["moreCompletionModel / moreChatModel / moreEmbeddingsModel / moreToolsModel"]
    wv --> G["checkModelHealth"]
    wv --> H["selectAgent / deselectAgent / selectAgentModel / selectEditAgent / moreAgent"]
    wv --> I["getFileList / getAgentCommands / getAgentTools"]
    wv --> J["addContextProjectFile / removeContextProjectFile"]
    wv --> K["selectImageFile / addContextProjectImage / removeContextProjectImage"]
    wv --> L["addEditedAgentTool / removeEditedAgentTool / refreshEditedAgentTool"]
    wv --> M["saveEditAgent / addEditAgent / editSelectedAgent / copyAsNewAgent / deleteAgent"]
    wv --> N["showEnvView / showAgentView / showAgentEditor / showSelectedModels"]
    wv --> O["selectEnv / stopEnv / addEnv"]
    wv --> P["toggleCompletionsEnabled / toggleRagEnabled / toggleAutoStartEnv"]
    wv --> Q["getVscodeSetting"]
    wv --> R["chatWithAI / installLlamacpp / addHuggingfaceModel / showChatsHistory / configureTools / configureEditTools / openContextFile / showCompletionModel / showChatModel / showEmbsModel / showToolsModel / showAgentDetails"]

    A --> ag["app.llamaAgent.run()"]
    B --> ag2["clearChatText()"]
    C --> ag3["app.llamaAgent.stopAgent()"]
    D --> ms["app.modelService.selectAndSetModel()"]
    E --> ms2["app.modelService.deselectAndClearModel()"]
    F --> ms3["app.modelService.processModelActions()"]
    G --> ms4["app.modelService.checkModelHealth()"]
    H --> as["app.agentService.*"]
    I --> reply["webview.postMessage: updateFileList"]
    J --> ctx["app.llamaAgent.addContextProjectFile() / removeContextProjectFile()"]
    K --> img["app.llamaAgent.*ContextProjectImage()"]
    L --> agt["app.agentService.*EditedAgentTools()"]
    M --> save["app.agentService.addUpdateAgent()"]
    N --> nav["LlamaWebviewProvider.show*View()"]
    O --> env["app.envService.*"]
    P --> cfg["app.configuration.updateConfigValue()"]
    Q --> cfg2["app.configuration[key]"]
```

Sources: [src/llama-webview-provider.ts:22-133]()

---

## View Routing

The `view` state variable in `ui/src/App.tsx` controls which React component is mounted. The provider can push a view change by sending `updateView` with a string key.

**View name to component mapping:**

| `view` value | React Component | Description |
|---|---|---|
| `'agent'` (default) [ui/src/App.tsx:11]() | `AgentView` [ui/src/components/AgentView.tsx]() | Main agent chat interface |
| `'agenteditor'` [ui/src/App.tsx:12]() | `AgentEditor` [ui/src/components/AgentEditor.tsx]() | Create/edit agent definitions |
| `'airunner'` [ui/src/App.tsx:13]() | `AIRunnerView` [ui/src/components/AIRunnerView.tsx]() | Chat with AI panel |
| `'addenv'` [ui/src/App.tsx:14]() | `AddEnvView` [ui/src/components/AddEnvView.tsx]() | Environment and model configuration |

The default value `noViewSet` is set to `'agent'` [ui/src/App.tsx:11](), so the agent view is shown on first load.

**View routing diagram:**

```mermaid
flowchart LR
    provider["LlamaWebviewProvider"]
    provider -->|"setView('agent')"| AV["AgentView"]
    provider -->|"setView('agenteditor')"| AE["AgentEditor"]
    provider -->|"setView('airunner')"| AR["AIRunnerView"]
    provider -->|"setView('addenv')"| ENV["AddEnvView"]

    showAgentView["showAgentView()"] --> provider
    showAgentEditor["showAgentEditor()"] --> provider
    showEnvView["showEnvView()"] --> provider
```

Sources: [ui/src/App.tsx:11-14](), [ui/src/App.tsx:48-50](), [src/llama-webview-provider.ts:12-90]()

---

## State Persistence

The React app uses `vscode.getState()` / `vscode.setState()` to persist UI state across webview lifecycle events (panel hide/show, VS Code restarts). This is the standard VS Code webview persistence API [ui/src/types/vscode.ts:4-8]().

State is initialized from `vscode.getState()` at mount time [ui/src/App.tsx:17-50]() and written back via a `useEffect` that fires whenever any of the tracked values change [ui/src/App.tsx:57-71]().

**Persisted state fields:**

| Field | Type | Default |
|---|---|---|
| `displayText` | `string` | `''` [ui/src/App.tsx:18-20]() |
| `inputText` | `string` | `''` [ui/src/App.tsx:21-23]() |
| `currentToolsModel` | `string` | `'No model selected'` [ui/src/App.tsx:24-26]() |
| `currentChatModel` | `string` | `'No model selected'` [ui/src/App.tsx:30-32]() |
| `currentEmbeddingsModel` | `string` | `'No model selected'` [ui/src/App.tsx:33-35]() |
| `currentCompletionModel` | `string` | `'No model selected'` [ui/src/App.tsx:36-38]() |
| `currentAgentModel` | `string` | `'No model selected'` [ui/src/App.tsx:27-29]() |
| `currentAgent` | `string` | `'No agent selected'` [ui/src/App.tsx:39-41]() |
| `currentEnv` | `string` | `'No env selected'` [ui/src/App.tsx:42-44]() |
| `currentState` | `string` | `''` [ui/src/App.tsx:45-47]() |
| `view` | `string` | `'agent'` [ui/src/App.tsx:48-50]() |

Note: `contextFiles`, `imagePath`, and `agentEditTools` are **not** persisted; they are re-populated by the extension host after the webview becomes visible [ui/src/App.tsx:51-54]().

Sources: [ui/src/App.tsx:17-71](), [ui/src/types/vscode.ts:4-8]()

---

## Agent Editing Flow

The agent editing flow prepares the agent editor state on the extension host side and dispatches a `loadAgent` message to the webview. This message carries the full agent definition so `AgentEditor` can pre-populate its form fields.

```mermaid
sequenceDiagram
    participant "Caller (AgentService / message handler)" as caller
    participant "LlamaWebviewProvider" as p
    participant "AgentEditor (React)" as ui

    caller->>p: "addEditAgent(agent)"
    p->>p: "agentService.resetEditedAgentTools()"
    p->>p: "agent.tools.map → agentService.addEditedAgentTools()"
    p->>p: "app.setAgentModel(agent.toolsModel)"
    p->>ui: "postMessage: loadAgent {name, description, systemInstruction, toolsModel, tools}"
    ui->>ui: "setAgentEditDetails(), setCurrentAgentModel(), setAgentEditTools()"
```

Sources: [src/llama-webview-provider.ts:12-90](), [ui/src/App.tsx:111-115]()

---

# Page: Agent View

# Agent View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/src/components/AgentView.tsx](ui/src/components/AgentView.tsx)

</details>



This page documents the `AgentView` React component (`ui/src/components/AgentView.tsx`): its props, local state, UI regions, file selector overlay, context attachment system, request token stats tracking, chat segment parsing, markdown URL transformation, and the full bidirectional `postMessage` protocol it uses to communicate with the extension host.

For how `AgentView` is hosted inside the webview and how the webview itself is initialized, see [Webview Provider](#5.1). For the backend `LlamaAgent` class that processes messages sent from this view, see [Llama Agent](#3.7). For the `AgentEditor` view used to create and edit agent definitions, see [Agent Editor](#5.4).

Sources: [ui/src/components/AgentView.tsx:1-183]()

---

## Component Overview

`AgentView` is a React functional component defined in [ui/src/components/AgentView.tsx:67-80]() and rendered by the top-level `App` component in `ui/src/App.tsx` when the current view matches `UiView.Agent` `src/constants.ts`.

The component is stateless with respect to persistence—all meaningful state is owned by the parent `App` component and passed down as props. `AgentView` manages ephemeral UI state internally (overlay visibility, filter text, scroll position, keyboard selection index, and request token/pricing metrics).

**Component Rendering Gate:** The header toolbar, chat display, and input section are conditionally rendered based on whether `currentToolsModel` contains `'No model selected...'` [ui/src/components/AgentView.tsx:67-80](). When no tools model is selected, the view prompts the user to configure one.

Sources: [ui/src/components/AgentView.tsx:6-80]()

---

## Props

`AgentView` receives props owned and persisted by the parent `App` component:

| Prop | Type | Description |
|---|---|---|
| `displayText` | `string` | Markdown string shown in the chat display area |
| `setDisplayText` | `(text: string) => void` | Setter to update the chat display |
| `inputText` | `string` | Current value of the user input textarea |
| `setInputText` | `(text: string) => void` | Setter to update the textarea |
| `currentToolsModel` | `string` | Display name of the selected tools/agent model |
| `currentAgent` | `string` | Display name of the selected agent |
| `currentState` | `string` | Status label shown in the status bar (e.g. `"AI is working..."`) |
| `setCurrentState` | `(state: string) => void` | Setter to update the status label |
| `contextFiles` | `Map<string, string>` | Map of `longName → shortName` for attached context files |
| `setContextFiles` | `(files: Map<string, string>) => void` | Setter to replace the context files map |
| `imagePath` | `string` | Absolute path of the attached image, or empty string |
| `setContextImage` | `(imgPath: string) => void` | Setter to update the image path |

Sources: [ui/src/components/AgentView.tsx:6-19]()

---

## Internal State and Parsing Helpers

`AgentView` maintains local state for the file selector overlay and request telemetry stats:

| State Variable | Type | Purpose |
|---|---|---|
| `showFileSelector` | `boolean` | Controls overlay visibility [ui/src/components/AgentView.tsx:81]() |
| `fileList` | `string[]` | Raw list of items received from the extension [ui/src/components/AgentView.tsx:82]() |
| `fileFilter` | `string` | Current text in the overlay's filter input [ui/src/components/AgentView.tsx:83]() |
| `selectedIndex` | `number` | Keyboard-highlighted row index [ui/src/components/AgentView.tsx:84]() |
| `lastRequestTokens` / `chatTotalTokens` et al. | `number` | Token count metrics and cost tracking for recent requests and session aggregates [ui/src/components/AgentView.tsx:87-97]() |

### Chat Segments and Markdown Transformations

- `parseChatSegments`: Parses raw assistant/agent output text by anchoring user message markers (`***...***`) to line boundaries [ui/src/components/AgentView.tsx:21-53]().
- `markdownUrlTransform`: Custom URL transform for `ReactMarkdown` that allows `command:` URIs (such as file change links generated by the extension) to remain interactive while keeping default safe URL behaviors for other protocols [ui/src/components/AgentView.tsx:55-65]().

Sources: [ui/src/components/AgentView.tsx:21-97]()

---

## UI Layout

Title: "AgentView Component Hierarchy and Layout"
```mermaid
flowchart TD
    Root["div (AgentView Component) [ui/src/components/AgentView.tsx:67]"]
    Root --> Header["Header toolbar [ui/src/components/AgentView.tsx:67]"]
    Root --> Content["Content area [ui/src/components/AgentView.tsx:67]"]
    Root --> Overlay["File selector overlay [ui/src/components/AgentView.tsx:81]"]

    Header --> BtnNewChat["New Chat button"]
    Header --> BtnHistory["Chats History button"]
    Header --> BtnTools["Configure Tools button"]
    Header --> BtnToolsModel["Tools Model button"]
    Header --> BtnAgent["Agent button"]

    Content --> MarkdownArea["markdown-container [ui/src/components/AgentView.tsx:102]"]
    Content --> InputSection["input-section [ui/src/components/AgentView.tsx:67]"]

    MarkdownArea --> ReactMarkdown["ReactMarkdown + remarkGfm + markdownUrlTransform [ui/src/components/AgentView.tsx:2-65]"]

    InputSection --> ContextChips["context-chips [ui/src/components/AgentView.tsx:67]"]
    InputSection --> Textarea["modern-textarea [ui/src/components/AgentView.tsx:100]"]
    InputSection --> StatusBar["status-bar [ui/src/components/AgentView.tsx:67]"]
    InputSection --> InputActions["input-actions [ui/src/components/AgentView.tsx:67]"]
```

Sources: [ui/src/components/AgentView.tsx:6-183]()

---

## Message Protocol

`AgentView` registers a `window` message listener in a `useEffect` hook [ui/src/components/AgentView.tsx:147-183]() to handle incoming commands from the extension host, and uses `vscode.postMessage` to dispatch actions.

### Incoming Messages (Extension → AgentView)

| `message.command` | Payload fields | Effect |
|---|---|---|
| `updateText` | `text: string` | Calls `setDisplayText(message.text)` [ui/src/components/AgentView.tsx:153-155]() |
| `clearText` | — | Calls `setDisplayText('')` [ui/src/components/AgentView.tsx:156-158]() |
| `focusTextarea` | `text?: string` | Focuses `textareaRef.current` and optionally sets `inputText` [ui/src/components/AgentView.tsx:159-167]() |
| `updateCurrentState` | `text: string` | Calls `setCurrentState(message.text)` [ui/src/components/AgentView.tsx:168-170]() |
| `updateFileList` | `files: string[]` | Sets `fileList` and opens overlay (`setShowFileSelector(true)`) [ui/src/components/AgentView.tsx:171-174]() |
| `updateContextFiles` | `files: [string, string][]` | Rebuilds `contextFiles` map [ui/src/components/AgentView.tsx:175-177]() |
| `updateContextImage` | `image: string` | Calls `setContextImage(message.image)` [ui/src/components/AgentView.tsx:178-180]() |
| `updateRquestsStats` | Token metrics | Updates request and session token/pricing states [ui/src/components/AgentView.tsx:181-183]() |

Sources: [ui/src/components/AgentView.tsx:147-183]()

---

## Message Flow Diagram

Title: "AgentView Inter-Component Communication Flow"
```mermaid
sequenceDiagram
    participant U as "User"
    participant AV as "AgentView React Component [ui/src/components/AgentView.tsx:67]"
    participant EH as "Extension Host (LlamaWebviewProvider)"
    participant LA as "LlamaAgent Backend Service"

    U->>AV: "types message, presses Enter"
    AV->>EH: "postMessage({ command: 'sendText', text })"
    AV->>AV: "setCurrentState('AI is working...')"
    EH->>LA: "runAgent(text)"
    LA-->>EH: "streaming response chunks"
    EH->>AV: "postMessage({ command: 'updateText', text })"
    AV->>AV: "setDisplayText(text), auto-scroll via requestAnimationFrame"
    LA-->>EH: "process complete"
    EH->>AV: "postMessage({ command: 'updateCurrentState', text })"

    U->>AV: "types @ symbol"
    AV->>EH: "postMessage({ command: 'getFileList' })"
    EH->>AV: "postMessage({ command: 'updateFileList', files })"
    AV->>AV: "setFileList, setShowFileSelector(true)"
```

Sources: [ui/src/components/AgentView.tsx:147-183]()

---

## File Selector Overlay and Selection Dispatch

The file selector overlay activates when `showFileSelector === true` and supports keyboard navigation (`ArrowDown`, `ArrowUp`, `Enter`, `Escape`) via `handleSearchKeyDown` and `handleFileSelectorKeyDown` [ui/src/components/AgentView.tsx:81-146]().

Title: "File Selection Dispatch Logic"
```mermaid
flowchart TD
    A["handleFileSelect(fileLongName) [ui/src/components/AgentView.tsx:81]"]
    A --> B{"inputText ends with '@' ?"}
    B -- Yes --> C["Append filename to inputText"]
    C --> D["postMessage: addContextProjectFile"]
    B -- No --> E{"inputText ends with '/' ?"}
    E -- Yes --> F["postMessage: sendAgentCommand"]
    F --> G["setInputText(''), setCurrentState('AI is working...')"]
    E -- No --> H["postMessage: addContextProjectFile"]
    D --> I["setShowFileSelector(false)"]
    G --> I
    H --> I
    I --> J["Focus textareaRef.current"]
```

Sources: [ui/src/components/AgentView.tsx:81-146]()

---

## Refs Summary

| Ref | Element | Purpose |
|---|---|---|
| `textareaRef` | `<textarea>` | Focus management [ui/src/components/AgentView.tsx:100]() |
| `fileListRef` | `div.file-selector-list` | Keyboard navigation target and `scrollIntoView` container [ui/src/components/AgentView.tsx:101]() |
| `markdownContainerRef` | `div.markdown-container` | Container reference; chat scrolling is managed via `.markdown-content` `scrollTop` [ui/src/components/AgentView.tsx:102]() |

Sources: [ui/src/components/AgentView.tsx:100-103]()

---

# Page: Environment View

# Environment View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/src/components/AddEnvView.tsx](ui/src/components/AddEnvView.tsx)

</details>



This page documents the `AddEnvView` React component [ui/src/components/AddEnvView.tsx:26-43]() and the backend `EnvService` class that together implement the Environment configuration panel in the webview sidebar.

The Environment View lets the user inspect the currently active models and agent, select or deselect any of the four model roles, toggle global settings and health checks, and save the current selection as a named environment. For the concept of what an environment *is* and how it is persisted, see [Environments](#4.3). For the webview host that renders this view and routes messages to the extension backend, see [Webview Provider](#5.1).

---

## Component Overview

`AddEnvView` is a stateful React functional component rendered when the webview's view route is `addenv`. It renders model/agent selector rows, settings rows, and action buttons for environment management.

**Component interface (`AddEnvViewProps`):**

| Prop | Type | Description |
|---|---|---|
| `currentCompletionModel` | `string` | Display name of the currently active completion (FIM) model |
| `currentChatModel` | `string` | Display name of the currently active chat model |
| `currentEmbeddingsModel` | `string` | Display name of the currently active embeddings model |
| `currentToolsModel` | `string` | Display name of the currently active tools model |
| `currentAgent` | `string` | Display name of the currently active agent |
| `completionsEnabled` | `boolean` | Initial state of the completions enabled toggle |
| `ragEnabled` | `boolean` | Initial state of the RAG enabled toggle |
| `autoStartEnv` | `boolean` | Initial state of the auto-start env toggle |
| `healthCheckComplEnabled` | `boolean` | Whether to render the health check button for completions |
| `healthCheckChatEnabled` | `boolean` | Whether to render the health check button for chat |
| `healthCheckEmbsEnabled` | `boolean` | Whether to render the health check button for embeddings |
| `healthCheckToolsEnabled` | `boolean` | Whether to render the health check button for tools |

Sources: [ui/src/components/AddEnvView.tsx:4-21]()

---

## Initialization: Settings Sync

On mount, the component dispatches multiple `getVscodeSetting` postMessage requests (each delayed via `setTimeout` to ensure the webview messaging bridge is fully initialized) [ui/src/components/AddEnvView.tsx:57-101](). These fetch authoritative values from VS Code workspace configuration.

| Setting key requested | State variable updated |
|---|---|
| `enabled` | `isCompletionsEnabled` |
| `rag_enabled` | `isRagEnabled` |
| `env_start_last_used` | `isAutoStartEnv` |
| `health_check_compl_enabled` | `isHealthCheckComplEnabled` |
| `health_check_chat_enabled` | `isHealthCheckChatEnabled` |
| `health_check_embs_enabled` | `isHealthCheckEmbsEnabled` |
| `health_check_tools_enabled` | `isHealthCheckToolsEnabled` |

The extension host responds with `vscodeSettingValue` messages containing `{ key, value }`. A `window.addEventListener('message', ...)` listener handles incoming messages, updating the corresponding local state via React setters [ui/src/components/AddEnvView.tsx:104-142]().

Sources: [ui/src/components/AddEnvView.tsx:57-142]()

---

## UI Structure

```mermaid
flowchart TD
  Root["AddEnvView"]
  H1["h1_Environment"]
  CM["CompletionModelRow"]
  CHAT["ChatModelRow"]
  EMBS["EmbeddingsModelRow"]
  TOOLS["ToolsModelRow"]
  AGT["AgentRow"]
  SET["SettingsRow"]
  SAVE["SaveAsNewEnvButton"]

  Root --> H1
  Root --> CM
  Root --> CHAT
  Root --> EMBS
  Root --> TOOLS
  Root --> AGT
  Root --> SET
  Root --> SAVE
```
Sources: [ui/src/components/AddEnvView.tsx:26-224]()

### Model Selector Rows

Each of the four model rows (Completion, Chat, Embeddings, Tools) follows a consistent conditional rendering pattern:
- **Select / Deselect Buttons**: Trigger actions like `handleSelectModelForCompletion` [ui/src/components/AddEnvView.tsx:162-166]() or `handleDeselectCompletionModel` [ui/src/components/AddEnvView.tsx:168-172]().
- **More Buttons**: Open extended model management menus via commands like `moreCompletionModel` [ui/src/components/AddEnvView.tsx:174-178]().
- **Health Check Buttons**: Rendered when `isHealthCheck*Enabled` is true. Clicking invokes `handleHealthCheck(model)` [ui/src/components/AddEnvView.tsx:180-185]().

Sources: [ui/src/components/AddEnvView.tsx:144-204]()

---

## Message Protocol

```mermaid
flowchart LR
  subgraph "AddEnvView"
    HC["handleSelectCompletionModel"]
    HD["handleDeselectCompletionModel"]
    HM["handleMoreCompletionModel"]
    HHC["handleHealthCheck"]
  end
  subgraph "ExtensionHost"
    C1["selectModelForCompletion"]
    C2["deselectCompletionModel"]
    C3["moreCompletionModel"]
    C5["checkModelHealth"]
  end
  HC --> C1
  HD --> C2
  HM --> C3
  HHC --> C5
```
Sources: [ui/src/components/AddEnvView.tsx:144-185]()

---

## Backend: EnvService & Health Checks

`EnvService` handles environment persistence, server process management (`selectStartEnv`), and environment switching. 

The health check indicator validates whether model responses succeed. If a model name contains `"Error"`, the indicator renders an error state (`X`), otherwise a success state (`V`) [ui/src/components/AddEnvView.tsx:180-185]().

Sources: [ui/src/components/AddEnvView.tsx:180-185]()

---

# Page: Agent Editor

# Agent Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/agent-service.ts](src/services/agent-service.ts)
- [src/services/env-service.ts](src/services/env-service.ts)
- [ui/src/components/AIRunnerView.tsx](ui/src/components/AIRunnerView.tsx)
- [ui/src/components/AgentEditor.tsx](ui/src/components/AgentEditor.tsx)

</details>



This page documents the Agent Editor system, covering the `AgentEditor` React component (`ui/src/components/AgentEditor.tsx:1-508`) and the `AgentService` backend class (`src/services/agent-service.ts:11-393`), which together provide the full lifecycle for creating, editing, and managing agents. Additionally, this page covers the `AIRunnerView` component (`ui/src/components/AIRunnerView.tsx:1-71`), which provides quick control actions for the local AI runner.

For how a selected agent is executed at runtime, see the [Llama Agent](#3.7) page. For webview routing that displays the agent editor, see the [Webview Provider](#5.1) page.

---

## Agent Data Model

An `Agent` object is the central entity manipulated by the agent editor and backend service. All persistence, editing, and runtime selection operate on this structure.

| Field | Type | Description |
|---|---|---|
| `name` | `string` | Unique identifier used to find and update agents |
| `description` | `string` | Human-readable summary shown in QuickPick lists |
| `systemInstruction` | `string[]` | Lines of the system prompt prepended to every agent session |
| `tools` | `string[]` (optional) | Names of tools enabled for this agent |
| `toolsModel` | `Model` (optional) | Dedicated tools/LLM model to use when this agent is active |
| `subagentEnabled` | `boolean` (optional) | Whether the agent can spawn sub-agents for complex tasks |

Agents are persisted to VS Code workspace/user settings under the list key `SETTING_NAME_FOR_LIST.AGENTS` (`src/services/agent-service.ts:193-200`).

Sources: [src/services/agent-service.ts:1-10](), [ui/src/components/AgentEditor.tsx:1-15]()

---

## Component Overview

This diagram bridges natural language concepts (e.g., user creating and editing agents) to code entities (`AgentEditor.tsx`, `AgentService.ts`, `Application`, and `LlamaWebviewProvider`).

Title: "Agent Editor Component and Service Architecture"

```mermaid
flowchart TD
    AE["AgentEditor.tsx"]:::code
    WP["LlamaWebviewProvider"]:::code
    AS["AgentService.ts"]:::code
    APP["Application"]:::code
    CFG["Configuration"]:::code
    LA["LlamaAgent"]:::code
    MS["ModelService"]:::code
    TOOLS["ToolsMap"]:::code

    AE -- "postMessage(saveEditAgent)" --> WP
    WP -- "postMessage(loadAgent)" --> AE
    WP --> AS
    AS --> APP
    APP --> CFG
    APP --> MS
    APP --> TOOLS
    APP --> LA
    LA -- "getAgent().systemInstruction" --> CFG

    classDef code font-family:monospace;
```

Sources: [ui/src/components/AgentEditor.tsx:70-104](), [src/services/agent-service.ts:11-50]()

---

## AgentEditor React Component

`AgentEditor` is rendered when the webview is routed to the `agenteditor` view. It manages local component state for tool selectors, file lists, and keyboard navigation.

### Local State & Refs

| State Variable / Ref | Type | Purpose |
|---|---|---|
| `showFileSelector` | `boolean` | Controls visibility of the tool file picker overlay |
| `fileList` | `string[]` | Raw list of available files for tool selection |
| `fileFilter` | `string` | Text input for filtering `fileList` |
| `selectedIndex` | `number` | Keyboard-navigation cursor in the file list |
| `elemSystemPromptRef` | `HTMLTextAreaElement` | Auto-focuses on mount; receives focus after file select |
| `elemDescriptionRef` | `HTMLTextAreaElement` | Description field reference |
| `elemNameRef` | `HTMLTextAreaElement` | Name field reference |
| `fileListRef` | `HTMLDivElement` | Keyboard target for file list navigation |

Sources: [ui/src/components/AgentEditor.tsx:29-45](), [ui/src/components/AgentEditor.tsx:70-104]()

### UI Layout

Title: "AgentEditor DOM Structure"

```mermaid
flowchart TD
    ROOT["AgentEditor"]:::code
    TOOLBAR["Toolbar row"]:::code
    TOOLS_SECTION["Tools section"]:::code
    NAME["Name textarea"]:::code
    DESC["Description textarea"]:::code
    SYS["System Instruction textarea"]:::code
    SUBAGENT["Sub-agent Toggle"]:::code
    MODEL["Agent Model panel"]:::code
    ACTIONS["Input Actions row"]:::code
    OVERLAY["File Selector Overlay"]:::code

    ROOT --> TOOLBAR
    ROOT --> TOOLS_SECTION
    ROOT --> NAME
    ROOT --> DESC
    ROOT --> SYS
    ROOT --> SUBAGENT
    ROOT --> MODEL
    ROOT --> ACTIONS
    ROOT --> OVERLAY

    classDef code font-family:monospace;
```

Sources: [ui/src/components/AgentEditor.tsx:292-508]()

---

## Message Protocol

The component communicates with the extension host exclusively through `postMessage`.

### Messages Sent (Component → Extension)

| `command` | Handler Function | Payload Fields | Description |
|---|---|---|---|
| `saveEditAgent` | `handlеSaveAgent` | `name`, `description`, `systemInstruction`, `toolsModel`, `tools[]`, `subagentEnabled` | Persist or create agent |
| `configureEditTools` | `handleSelectTools` | `tools[]` | Open VS Code QuickPick to select tools |
| `deselectAgentModel` | `handleDeselectToolsModel` | — | Remove model from edited agent |
| `selectAgentModel` | `handleSelectToolsModel` | — | Open model picker to assign a tools model |
| `moreToolsModel` | `handleMoreToolsModel` | — | Open full model management menu |
| `showToolsModel` | `handleShowToolsModel` | — | Show details of assigned tools model |
| `selectEditAgent` | `handleSelectEditAgent` | — | Open QuickPick to choose agent to load |
| `addEditAgent` | `handleNewAgent` | `name=""`, `description=""`, `systemInstruction=[]`, `toolsModel=""`, `tools[]` | Initialize editor for a blank agent |
| `copyAsNewAgent` | `handleCopyAgent` | — | Duplicate current agent as new |
| `deleteAgent` | `handleDeleteAgent` | — | Delete an agent via QuickPick |
| `addEditedAgentTool` | `handleFileSelect` | `fileLongName` | Add a tool file to the agent |
| `removeEditedAgentTool` | `handleRemoveTool` | `fileLongName` | Remove a tool from the agent |
| `openContextFile` | `handleOpenContextFile` | `fileLongName` | Open tool file in editor |

Sources: [ui/src/components/AgentEditor.tsx:119-224]()

### Messages Received (Extension → Component)

| `command` | Effect |
|---|---|
| `focusTextarea` | Calls `elemSystemPromptRef.current.focus()` |
| `updateCurrentState` | Calls `setCurrentState(message.text)` |
| `updateFileList` | Populates `fileList` and opens the file selector overlay |
| `updateAgentTools` | Replaces `agentTools` Map with data from extension |
| `loadAgent` | Populates `agentEditDetails` and `agentTools` from persisted agent data |

Sources: [ui/src/components/AgentEditor.tsx:70-104]()

---

## AgentService Backend

`AgentService` (`src/services/agent-service.ts:11-393`) is the backend counterpart. It owns the editing state for tool associations and handles all CRUD operations, dispatching to `Application` services.

### Key Methods

| Method | Code Reference | Description |
|---|---|---|
| `addAgent()` | `src/services/agent-service.ts:144-147` | Opens webview agent editor for a blank agent |
| `editAgent()` | `src/services/agent-service.ts:220-231` | Shows QuickPick; loads selected agent into editor |
| `copyAgent()` | `src/services/agent-service.ts:233-252` | Duplicates agent as new with `"Copy of "` prefix |
| `addUpdateAgent()` | `src/services/agent-service.ts:167-178` | Upserts agent in workspace settings |
| `deleteAgent()` | `src/services/agent-service.ts:254-273` | Removes agent from configuration |
| `selectAgent()` | `src/services/agent-service.ts:112-130` | Activates agent, configures tools, starts `toolsModel` |
| `deselectAgent()` | `src/services/agent-service.ts:132-142` | Clears active agent state and re-enables all tools |
| `exportAgent()` | `src/services/agent-service.ts:291-320` | Exports agent JSON via save dialog |
| `importAgent()` | `src/services/agent-service.ts:322-344` | Imports agent JSON via open dialog and sanitizes |

Sources: [src/services/agent-service.ts:51-385]()

### Edited Agent Tools State

`AgentService` maintains an `editedAgentTools: Map<string,string>` (`src/services/agent-service.ts:13`) tracking tool associations for the agent currently open in the editor.

Sources: [src/services/agent-service.ts:11-20](), [src/services/agent-service.ts:377-385]()

---

## Agent CRUD Lifecycle

This diagram bridges natural language CRUD actions to exact function calls in `AgentService.ts`, `AgentEditor.tsx`, and `LlamaWebviewProvider`.

Title: "Agent CRUD and Persistence Execution Flow"

```mermaid
sequenceDiagram
    participant User as "User"
    participant AE as "AgentEditor.tsx"
    participant WP as "LlamaWebviewProvider"
    participant AS as "AgentService.ts"
    participant CFG as "Configuration"

    User->>AE: "Click New Agent"
    AE->>WP: "postMessage(addEditAgent)"
    WP->>AE: "postMessage(loadAgent)"

    User->>AE: "Fill details & click Save"
    AE->>WP: "postMessage(saveEditAgent)"
    WP->>AS: "addUpdateAgent(agentToAddUpdate)"
    AS->>CFG: "updateConfigValue(AGENTS, agentsList)"

    User->>AE: "Click Select Agent"
    AE->>WP: "postMessage(selectEditAgent)"
    WP->>AS: "editAgent(agentsList)"
    AS->>WP: "showAgentEditor + addEditAgent(selected)"
    WP->>AE: "postMessage(loadAgent)"
```

Sources: [src/services/agent-service.ts:140-200](), [src/services/agent-service.ts:220-231](), [ui/src/components/AgentEditor.tsx:119-188]()

---

## Tool Selection & Model Association

When the user clicks **Add/Remove Tools**, `AgentService.selectTools` opens a VS Code QuickPick with `canPickMany: true` over all registered tools (`src/services/agent-service.ts:149-157`).

The optional **Agent Model** panel binds a dedicated tools model (`agent.toolsModel`) which is automatically started via `ModelService.selectStartModel` when the agent is selected (`src/services/agent-service.ts:122-124`).

Sources: [ui/src/components/AgentEditor.tsx:130-160](), [src/services/agent-service.ts:112-126]()

---

## AIRunnerView Component

The `AIRunnerView` component (`ui/src/components/AIRunnerView.tsx:1-71`) renders a quick control panel for managing the local AI runner (`llama.cpp`), downloading/adding Hugging Face models, selecting the chat model, and launching the chat interface.

### AIRunnerView Actions & Messages

| Button Label | Handler Function | Message Command | Description |
|---|---|---|---|
| `llama.cpp` | `handleInstallLlamacpp` | `installLlamacpp` | Install or upgrade local `llama.cpp` server |
| `Add` | `handleAddHuggingfaceModel` | `addHuggingfaceModel` | Add a new Hugging Face model configuration |
| `Select` | `handleSelectChatModel` | `selectModelForChat` | Choose the active chat model |
| `Chat` | `handleChatWithAI` | `chatWithAI` | Open the chat webview panel |

Sources: [ui/src/components/AIRunnerView.tsx:8-68]()

---

## Sources

- `src/services/agent-service.ts`
- `src/services/env-service.ts`
- `ui/src/components/AgentEditor.tsx`
- `ui/src/components/AIRunnerView.tsx`

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [ui/package.json](ui/package.json)
- [ui/tsconfig.json](ui/tsconfig.json)
- [ui/webpack.config.js](ui/webpack.config.js)

</details>



This page is the entry point for contributors who want to set up a local development environment, understand the codebase layout, or extend the extension. It covers prerequisites, repository structure, the technology stack, and points to detailed child pages for specific tasks.

For step-by-step build and debug instructions, see [Building and Debugging](#6.1). For practical guidance on adding commands, tools, services, or webview messages, see [Adding Features](#6.2). For details on the test infrastructure, see [Testing](#6.3). For a runtime architecture overview, see [Architecture](#2).

Sources: [package.json:1-10](), [package.json:19-20]()

---

## Prerequisite Overview

Building and running the extension requires a modern Node.js and TypeScript environment compatible with VS Code extension development.

| Requirement | Version | Notes |
|---|---|---|
| Node.js | ≥ 18 | Required by compilation and test tooling |
| npm | bundled with Node.js | Used for dependency management |
| TypeScript | ≥ 5.0 | Configured in [ui/tsconfig.json:1-19]() |
| VS Code | ≥ 1.109.0 | Target engine specified in [package.json:8-10]() |

Install all dependencies from the repository root:

```bash
npm install
```

The `ui/` subdirectory contains the React-based webview and must be initialized separately:

```bash
cd ui && npm install
```

Sources: [package.json:8-10](), [ui/package.json:1-28](), [ui/tsconfig.json:1-19]()

---

## Repository Layout and Architecture

The repository is split into two independent compilation units: the **extension host** (`src/`) and the **React webview UI** (`ui/`). Both compile into the `dist/` tree that the packaged extension ships.

**Repository layout diagram**

```mermaid
graph TD
    root["llama-vscode"]

    root --> src["src/"]
    root --> ui["ui/"]
    root --> dist["dist/"]
    root --> resources["resources/"]
    root --> pkgjson["package.json"]

    src --> src_app["application.ts"]
    src --> src_arch["architect.ts"]
    src --> src_comp["completion.ts"]
    src --> src_llama["llamaServer.ts"]

    ui --> ui_src["ui/src/"]
    ui --> ui_dist["ui/dist/"]
    ui_src --> ui_app["App.tsx"]
    ui_src --> ui_agent["AgentView.tsx"]
```

Sources: [ui/webpack.config.js:1-58](), [ui/package.json:1-28]()

---

## Child Pages

The developer guide branches into three dedicated child pages:

1. **Building and Debugging** ([Building and Debugging](#6.1)) — Covers the build pipeline (`tsc`, `webpack` for extension host and React UI), extension host launch configurations, packaging `.vsix` binaries, and `.vscodeignore` exclusions.
2. **Adding Features** ([Adding Features](#6.2)) — Details how to introduce new commands via `Architect`, register new agent tools, extend `Application` services, and pass webview messages.
3. **Testing** ([Testing](#6.3)) — Explains the test infrastructure in `src/test`, including `runTest.ts`, Mocha suite initialization, and existing test suites.

Sources: [package.json:1-1801]()

---

# Page: Building and Debugging

# Building and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierrc](.prettierrc)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [.vscodeignore](.vscodeignore)
- [eslint.config.mjs](eslint.config.mjs)
- [package.json](package.json)
- [ui/package.json](ui/package.json)
- [ui/tsconfig.json](ui/tsconfig.json)
- [ui/webpack.config.js](ui/webpack.config.js)

</details>



This page covers the build pipeline, development workflow, debugging techniques, and VSIX packaging for the `llama.vscode` extension. It targets contributors who want to compile the extension from source, run it against a development instance of VS Code, or produce a distributable package.

---

## Build Pipeline Architecture

The repository contains two independently-built JavaScript targets: the extension host (`src/` compiled via `tsc`) and the webview UI (`ui/src/` bundled via webpack).

### Diagram: Build Pipeline Flow
```mermaid
graph TD
  subgraph "Source Space"
    src["src/"]
    uisrc["ui/src/"]
  end

  subgraph "Compilation and Bundling"
    tsc["tsc (TypeScript Compiler)"]
    wp_ext["webpack (Extension Bundle)"]
    wp_ui["ui/webpack.config.js"]
  end

  subgraph "Output and Packaging"
    distExt["dist/extension.js"]
    distUi["ui/dist/bundle.js"]
    vsix["llama-vscode.vsix"]
  end

  src --> tsc
  tsc --> wp_ext
  wp_ext --> distExt
  
  uisrc --> wp_ui
  wp_ui --> distUi
  
  distExt --> vsix
  distUi --> vsix
```
Sources: [package.json:19-19](), [ui/webpack.config.js:1-17](), [.vscodeignore:39-40]()

---

## Extension Host and Webview Build Configuration

The extension host uses TypeScript configured via `tsconfig.json` (targeting `ES2020` with `commonjs` modules), outputting to `dist/`. The webview UI relies on `ui/webpack.config.js` with `ts-loader` [ui/webpack.config.js:27-35]() and outputs to `ui/dist/bundle.js` [ui/webpack.config.js:9-12]().

### Diagram: Build System to Code Entity Mapping
```mermaid
graph LR
  subgraph "Build Systems"
    tsConf["tsconfig.json"]
    webConf["ui/webpack.config.js"]
    pkgJson["package.json"]
  end

  subgraph "Code Entities and Outputs"
    mainEntry["dist/extension.js"]
    uiEntry["ui/src/index.tsx"]
    uiBundle["ui/dist/bundle.js"]
  end

    tsConf --> mainEntry
    pkgJson --> mainEntry
    webConf --> uiEntry
    uiEntry --> uiBundle
```
Sources: [package.json:19-19](), [ui/webpack.config.js:8-12](), [ui/src/index.tsx:1-1]()

---

## Development Host and Debugging Configurations

VS Code debugging is orchestrated via `.vscode/launch.json` and `.vscode/tasks.json`.

### Launch and Task Setup
- **Run Extension**: Defined in [`.vscode/launch.json:9-21`](), launches an `extensionHost` session with `--extensionDevelopmentPath=${workspaceFolder}` [`.vscode/launch.json:13-13`](). It executes the `npm: watch` pre-launch task [`.vscode/launch.json:19-19`]().
- **Debug Tests**: Defined in [`.vscode/launch.json:22-36`](), launches the test suite located at `dist/test/suite` [`.vscode/launch.json:28-28`]().
- **Tasks**: `.vscode/tasks.json` defines the background watch task using `$tsc-watch` [.vscode/tasks.json:8-10]().

### Diagram: Debugging and Task Execution Flow
```mermaid
graph TD
  subgraph "VS Code Configuration"
    tasks["tasks.json"]
    launch["launch.json"]
  end

  subgraph "Execution Processes"
    watch["npm: watch"]
    extDev["Extension Development Host"]
    testSuite["dist/test/suite"]
  end

    tasks --> watch
    launch --> extDev
    launch --> testSuite
    watch --> extDev
```
Sources: [.vscode/launch.json:9-36](), [.vscode/tasks.json:8-19]()

---

## Packaging and Exclusions

The `.vscodeignore` file governs what gets packaged into the final `.vsix` file by excluding development sources, tests, and configuration files while retaining runtime bundles and assets.

### Excluded vs Included Elements
- **Excluded**: `src/**`, `ui/src/**`, `**/*.ts`, `**/*.tsx`, `**/*.map`, `node_modules/**`, and test folders [`.vscodeignore:2-8, 13-15, 48-60`]().
- **Included**: `dist/**`, `ui/dist/**`, `resources/**`, `package.json`, `README.md`, `LICENSE` [`.vscodeignore:39-45, 75-80`]().

Sources: [.vscodeignore:1-98]()

---

## Build Scripts Summary

| Command | File Path | Role |
|---|---|---|
| `npm run build` | `ui/package.json` | Bundles the React UI for production [ui/package.json:7-7]() |
| `npm run dev` | `ui/package.json` | Runs webpack in watch mode for UI development [ui/package.json:8-8]() |
| `npm run start` | `ui/package.json` | Starts `webpack-dev-server` on port 3000 [ui/package.json:9,29]() |

Sources: [ui/package.json:6-10]()

---

# Page: Adding Features

# Adding Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/architect.ts](src/architect.ts)
- [src/plugin.ts](src/plugin.ts)
- [src/tools.ts](src/tools.ts)
- [src/utils.ts](src/utils.ts)

</details>



This leaf page provides a practical walkthrough for contributors on how to extend the `llama.vscode` extension. It covers adding VS Code commands via `Architect`, new agent tools via `Tools`, core services to `Application`, webview message handlers, and leveraging shared utilities in `src/utils.ts`.

---

## 1. Adding VS Code Commands via Architect

The `Architect` class serves as the central registration hub for all VS Code-specific integrations, including commands, providers, and workspace event listeners [src/architect.ts:13-18]().

### Implementation Steps
1. **Define the Command**: Add the command identifier and title to the `contributes.commands` section in `package.json`.
2. **Create Registration Method**: Add a method in `Architect` (e.g., `registerCommand...`) to handle the command logic [src/architect.ts:131-137]().
3. **Implement Logic**: Use the `Application` singleton (`this.app`) to access business logic across services.
4. **Register in Lifecycle**: Ensure the registration method is invoked during extension activation or setup.

### Data Flow: Command Execution
```mermaid
sequenceDiagram
    participant User as "VS Code UI"
    participant Arch as "Architect [src/architect.ts]"
    participant App as "Application [src/application.ts]"
    participant Service as "Feature Service (e.g., LlamaChatModelProvider)"

    User->>Arch: Triggers Command (e.g., extension.selectNextSuggestion)
    Arch->>App: Accesses singleton instance
    Arch->>Service: Invokes specific logic
    Service-->>User: Updates UI or Editor State
```
Sources: [src/architect.ts:13-18](), [src/architect.ts:131-138]()

---

## 2. Adding Agent Tools to the Tools Class

The `Tools` class manages the capabilities available to the Llama Agent. Tools are registered in internal maps linking string identifiers to executable functions and UI descriptions [src/tools.ts:12-63]().

### Tool Registration Process
1. **Define the Function**: Create an `async` method in `Tools` taking serialized or structured arguments [src/tools.ts:65-82]().
2. **Define the Description**: Create a corresponding `Desc` method returning a natural language string describing the action for the UI [src/tools.ts:84-88]().
3. **Register in Constructor**: Add the function and its description to `this.toolsFunc` and `this.toolsFuncDesc` maps [src/tools.ts:24-62]().

### Tool Execution Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        LLM["LLM Reasoner"]
        Prompt["'Read file src/tools.ts'"]
    end

    subgraph "Code Entity Space"
        Agent["LlamaAgent"]
        ToolsClass["Tools [src/tools.ts]"]
        ReadFile["readFile() [src/tools.ts:108]"]
    end

    LLM -- "Decides to call" --> Agent
    Agent -- "lookup(read_file)" --> ToolsClass
    ToolsClass -- "executes" --> ReadFile
    ReadFile -- "returns string" --> Agent
    Agent -- "appends to history" --> LLM
```

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `toolsFunc` | Map of tool names to implementation functions | [src/tools.ts:14]() |
| `toolsFuncDesc` | Map of tool names to UI description functions | [src/tools.ts:15]() |
| `readFile` | Example tool for reading file content | [src/tools.ts:108-123]() |
| `runTerminalCommand` | Example tool for executing shell commands | [src/tools.ts:65-82]() |

Sources: [src/tools.ts:12-63](), [src/tools.ts:65-123]()

---

## 3. Adding New Services to Application

The `Application` class acts as a Service Locator. Every major feature area has its own service class instantiated within the `Application` lifecycle.

### How to Add a Service
1. **Create the Service Class**: Define your class in `src/` or `src/services/`.
2. **Inject Application**: Pass the `Application` instance to the service constructor to allow cross-service communication.
3. **Register in Application**: Add a public property to `Application` and instantiate it in the private constructor.

Sources: [src/architect.ts:13-18]()

---

## 4. Adding Webview Messages

Communication between the React-based Webview UI and the Extension Host occurs via a JSON-based message protocol handled by `LlamaWebviewProvider`.

### Message Data Flow
```mermaid
sequenceDiagram
    participant UI as "React Component (AgentView)"
    participant Provider as "LlamaWebviewProvider"
    participant App as "Application [src/application.ts]"

    UI->>Provider: postMessage({ command: "send_message", ... })
    Note over Provider: _onDidReceiveMessage() listener
    Provider->>App: this.app.llamaAgent.chat(data)
    App-->>Provider: Result/Stream
    Provider->>UI: webview.postMessage({ command: "message_chunk", ... })
```

### Steps to Add a Message
1. **Extension Host (Receiver)**: Update the message handler switch-case in `LlamaWebviewProvider` to parse the new command.
2. **Extension Host (Sender)**: Use `this._view?.webview.postMessage()` to push data back to the UI.
3. **Webview (React)**: Update the listener inside the React application components to handle the new message type.

Sources: [src/architect.ts:3-3](), [src/architect.ts:92-96]()

---

## 5. Leveraging Utilities (`src/utils.ts`)

The `Utils` class provides static helper functions widely used across features for text manipulation, BM25 scoring, delay handling, and file path resolution [src/utils.ts:22-193]().

### Key Utility Categories
* **String & Line Processing**: Methods like `Utils.getLeadingSpaces()`, `Utils.removeTrailingNewLines()`, and `Utils.getPrefixLines()` assist with code completion context extraction [src/utils.ts:26-44]().
* **RAG & Scoring**: Static implementations for computing BM25 statistics (`Utils.computeBM25Stats()`) and scoring (`Utils.bm25Score()`) [src/utils.ts:59-125]().
* **Editor Selections**: Helpers like `Utils.expandSelectionToFullLines()` to normalize text selections in active editors [src/utils.ts:127-148]().

Sources: [src/utils.ts:22-193]()

---

## 6. Summary Table: Where to Add What

| Feature Type | Primary File | Key Class/Method |
| :--- | :--- | :--- |
| **New VS Code Command** | `src/architect.ts` | `registerCommand...` |
| **New Agent Tool** | `src/tools.ts` | `toolsFunc.set(...)` |
| **New Core Logic/State** | `src/application.ts` | Add to `Application` properties |
| **New UI Interaction** | `src/llama-webview-provider.ts` | `_onDidReceiveMessage` |
| **New Helper Logic** | `src/utils.ts` | `Utils` static methods |

Sources: [src/architect.ts:13-18](), [src/tools.ts:12-35](), [src/utils.ts:22-35]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/runTest.ts](src/test/runTest.ts)
- [src/test/suite/index.ts](src/test/suite/index.ts)
- [src/test/suite/language-model-token-limits.test.ts](src/test/suite/language-model-token-limits.test.ts)
- [src/test/suite/llama-chat-model-provider.test.ts](src/test/suite/llama-chat-model-provider.test.ts)
- [src/test/suite/tools.test.ts](src/test/suite/tools.test.ts)

</details>



## Purpose and Scope

This document details the test infrastructure and suite implementations for the `llama.vscode` extension, located within the `src/test/` directory. It covers the test runner configuration (`runTest.ts`), the Mocha suite initialization (`index.ts`), and unit/integration test suites including tool execution, token budgeting, and the VS Code Language Model chat provider.

---

## 1. Test Runner Infrastructure (`runTest.ts`)

The test runner entry point is `src/test/runTest.ts`, which leverages `@vscode/test-electron` to download, configure, and launch a headless or interactive instance of Visual Studio Code for extension testing [src/test/runTest.ts:1-25]().

The `main()` function resolves the extension development path and the compiled test suite entry point, then invokes `runTests()` with specific launch arguments to isolate the environment [src/test/runTest.ts:4-18]():
- Target VS Code version: `1.109.0` [src/test/runTest.ts:10]()
- `--disable-extensions`: Prevents third-party extensions from interfering with test assertions [src/test/runTest.ts:14]()
- `--skip-welcome` and `--skip-release-notes`: Suppresses UI interruptions during startup [src/test/runTest.ts:15-16]()

```mermaid
graph TD
    A["main() [src/test/runTest.ts:4]"] --> B["ResolvePaths [src/test/runTest.ts:6-7]"]
    B --> C["runTests() [@vscode/test-electron] [src/test/runTest.ts:9]"]
    C --> D["VS Code Instance (v1.109.0) [src/test/runTest.ts:10]"]
    D --> E["Load extensionTestsPath [src/test/suite/index.ts:6]"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `src/test/runTest.ts:1-25`

---

## 2. Mocha Suite Index and Discovery (`index.ts`)

The test suite runner is defined in `src/test/suite/index.ts` [src/test/suite/index.ts:1-58](). It exports a `run()` function called by the VS Code test host to execute all discovered tests.

Key responsibilities of `src/test/suite/index.ts`:
- Initializes a `Mocha` instance configured with the `tdd` UI interface, colorized output, a 10-second default timeout, and exposed global test hooks (`suite`, `test`, `setup`, `teardown`, etc.) [src/test/suite/index.ts:8-13]().
- Recursively scans the test root directory for compiled JavaScript test files ending in `.test.js` [src/test/suite/index.ts:19-35]().
- Registers each discovered test file with the Mocha runner and executes them, rejecting the promise if any tests fail [src/test/suite/index.ts:40-50]().

```mermaid
graph TD
    A["run() [src/test/suite/index.ts:6]"] --> B["Initialize Mocha (tdd UI) [src/test/suite/index.ts:8-13]"]
    B --> C["findTestFiles() [src/test/suite/index.ts:19-35]"]
    C --> D["Add .test.js Files [src/test/suite/index.ts:40]"]
    D --> E["mocha.run() [src/test/suite/index.ts:43]"]
    E --> F{"Failures > 0?"}
    F -- Yes --> G["Reject with Error [src/test/suite/index.ts:45]"]
    F -- No --> H["Resolve Promise [src/test/suite/index.ts:47]"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `src/test/suite/index.ts:1-58`

---

## 3. Core Test Suites

### 3.1. Token Limits Test Suite (`language-model-token-limits.test.ts`)
The token limits suite validates configuration parsing, context window derivation, and token budgeting logic [src/test/suite/language-model-token-limits.test.ts:1-195]().
- **Metadata and Runtime Resolution**: Tests `resolveModelTokenLimits()` and `extractRuntimeContextSize()` to ensure `llama.cpp` model metadata (`n_ctx_train`) and runtime settings (`n_ctx`) correctly set input and output token boundaries [src/test/suite/language-model-token-limits.test.ts:19-54]().
- **Published Limits Partitioning**: Verifies `resolvePublishedModelTokenLimits()` correctly partitions shared-context windows between prompt input and output allocations [src/test/suite/language-model-token-limits.test.ts:56-85]().
- **Clamping and Estimation**: Validates `resolveRequestMaxOutputTokens()` and `estimateTokenCount()` handle boundary conditions such as prompts completely filling the context window [src/test/suite/language-model-token-limits.test.ts:142-194]().

Sources: `src/test/suite/language-model-token-limits.test.ts:1-195`

### 3.2. Chat Model Provider Test Suite (`llama-chat-model-provider.test.ts`)
This suite tests `LlamaChatModelProvider` integration with the VS Code Language Model API [src/test/suite/llama-chat-model-provider.test.ts:1-467](). It utilizes a `MockApplication` stub to simulate application configuration, API versions, and server traces [src/test/suite/llama-chat-model-provider.test.ts:10-46]().
- **Prompt Overflow Rejection**: Asserts that requests exceeding the model context window throw a `LanguageModelProviderError` before network requests are dispatched via Axios [src/test/suite/llama-chat-model-provider.test.ts:57-132]().
- **Server-Sent Events (SSE) Flushing**: Validates streaming completion handlers flush trailing chunks correctly even when the stream terminates without a newline [src/test/suite/llama-chat-model-provider.test.ts:187-244]().

Sources: `src/test/suite/llama-chat-model-provider.test.ts:1-467`

### 3.3. Tools Test Suite (`tools.test.ts`)
The tools suite validates the execution of agent tools, specifically focusing on file reading operations (`Tools.readFile`) [src/test/suite/tools.test.ts:1-184]().
- **Line Range Parsing**: Tests reading specific lines from source files by mocking `Utils.getAbsolutFilePath()` [src/test/suite/tools.test.ts:41-89]().
- **Error Handling**: Verifies correct error messages are returned when file paths are missing (`'The file is not provided.'`), files do not exist (`'File not found'`), or line ranges are invalid (`'Invalid line range'`) [src/test/suite/tools.test.ts:91-130]().

Sources: `src/test/suite/tools.test.ts:1-184`

---

## 4. Natural Language to Code Entity Mapping

The following diagram bridges functional validation goals (Natural Language Space) to the concrete test suites and assertion routines executing them (Code Entity Space).

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Test runner execution & VS Code bootstrap"]
        NL2["Token budget & context window calculation"]
        NL3["Chat provider prompt overflow & SSE streaming"]
        NL4["Agent tool file reading & validation"]
    end

    subgraph "Code Entity Space"
        CE1["src/test/runTest.ts:main()"]
        CE2["src/test/suite/language-model-token-limits.test.ts:resolveModelTokenLimits()"]
        CE3["src/test/suite/llama-chat-model-provider.test.ts:provideLanguageModelChatResponse()"]
        CE4["src/test/suite/tools.test.ts:readFile()"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4

    style NL1 fill:#fff,stroke:#000,stroke-width:1px
    style NL2 fill:#fff,stroke:#000,stroke-width:1px
    style NL3 fill:#fff,stroke:#000,stroke-width:1px
    style NL4 fill:#fff,stroke:#000,stroke-width:1px
    style CE1 fill:#fff,stroke:#000,stroke-width:1px
    style CE2 fill:#fff,stroke:#000,stroke-width:1px
    style CE3 fill:#fff,stroke:#000,stroke-width:1px
    style CE4 fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `src/test/runTest.ts:1-25`, `src/test/suite/language-model-token-limits.test.ts:1-195`, `src/test/suite/llama-chat-model-provider.test.ts:1-467`, `src/test/suite/tools.test.ts:1-184`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/help.md](resources/help.md)
- [src/constants.ts](src/constants.ts)
- [src/telegram-bot.ts](src/telegram-bot.ts)
- [src/types.ts](src/types.ts)

</details>



This page provides definitions for codebase-specific terms, jargon, and architectural concepts used within the `llama.vscode` extension.

## Core Concepts

### FIM (Fill-In-the-Middle)
A technique used for code completion where the model is provided with a "prefix" (code before the cursor) and a "suffix" (code after the cursor) to predict the missing code in between.
*   **Implementation**: Handled by `LlamaServer.getFimCompletion` [src/llama-server.ts:246-289]().
*   **Data Flow**: The `Completion` class captures the document state, retrieves surrounding lines using `Utils.getPrefixLines` and `Utils.getSuffixLines` [src/utils.ts:36-44](), and sends them to the llama.cpp server.

### RAG (Retrieval-Augmented Generation)
A method to improve LLM responses by retrieving relevant documents from a local index before generating text. In this extension, it is used to provide project-wide context to the Chat and Agent features.
*   **Implementation**: Managed by `ChatContext` [src/chat-context.ts:25-30]().
*   **Logic**: It involves file indexing, keyword filtering via BM25, and re-ranking using embeddings [src/chat-context.ts:133-170]().

### BM25 (Best Matching 25)
A ranking function used by the search engine to estimate the relevance of documents to a given search query. It is the first stage of the RAG pipeline.
*   **Implementation**: `Utils.computeBM25Stats` and `Utils.bm25Score` [src/utils.ts:59-125]().
*   **Role**: It filters the large codebase down to a manageable set of "candidate" chunks before expensive embedding comparisons occur [src/chat-context.ts:145-155]().

### Env (Environment)
A logical grouping of up to four different models (Completion, Chat, Embeddings, and Tools) and their associated settings.
*   **Data Structure**: Defined by the `Env` interface [src/types.ts:51-62]().
*   **Behavior**: Selecting an environment automatically starts the required `llama-server` processes for each model type assigned to that environment [src/application.ts:190-210]().

Sources: [src/constants.ts:2-7](), [src/types.ts:51-62](), [src/telegram-bot.ts:8-139]()

---

## Architectural Components

### Ring Buffer & ExtraContext
A fixed-size buffer that tracks recently visited or edited code snippets ("chunks") to provide immediate local context for FIM completions without requiring a full RAG search.
*   **Implementation**: The `ExtraContext` class [src/extra-context.ts:14-20]().
*   **Data Flow**: As the user edits files, `onDidSaveTextDocument` triggers `ExtraContext.add` [src/extra-context.ts:55-65](), which pushes new `ChunkEntry` objects into the buffer.

### LRU Cache
A "Least Recently Used" cache implemented in the completion system to store previous model outputs.
*   **Implementation**: Used within the `Completion` class to avoid redundant network requests for identical code states.
*   **Logic**: When a user types, the system first checks the cache for a matching prefix/suffix pair before calling `LlamaServer` [src/completion.ts:110-130]().

### KV Cache (Smart Context Reuse)
A feature of `llama.cpp` that allows the server to persist the internal state of processed tokens across requests.
*   **Usage**: Enabled via the `--cache-reuse` flag in model templates [src/constants.ts:74-79]().

### ChatContext
The subsystem responsible for managing the RAG pipeline, document chunking, indexing, BM25 filtering, and embedding re-ranking.
*   **Implementation**: Defined in `src/chat-context.ts` [src/chat-context.ts:25-30]().

Sources: [src/constants.ts:74-79](), [src/types.ts:34-42]()

---

## Agentic Systems & Tools

### Agent & Subagent
*   **Agent**: An autonomous entity defined by a system prompt, a specific tools model, and a set of allowed skills/tools [src/types.ts:64-71]().
*   **Subagent**: Delegated child agent tasks executed within the agent loop via tools like `delegate_task` to handle specialized scopes [src/types.ts:67-67]().

### Tools & MCP
*   **Tools**: Functions that the Llama Agent can execute to interact with the file system, terminal, or VS Code API [src/llama-agent.ts:450-500]().
*   **MCP (Model Context Protocol)**: A standard enabling the agent to use external tools provided by other installed VS Code extensions or MCP servers [src/llama-agent.ts:131-132]().

### Auto Memory
A persistent memory mechanism where the agent automatically stores important context across conversations in project-specific `.md` files under the workspace storage folder [resources/help.md:29-33]().

### Hooks
An event system allowing custom scripts to intercept lifecycle events such as `preToolUse`, `postToolUse`, `userPromptSubmit`, and `stop` [src/constants.ts:28-33](), [src/types.ts:141-145]().

### .lvs Script
A lightweight domain-specific language script format used for agent script commands (`.lvs` file suffix) to automate internal extension actions [resources/help.md:10-10](), [src/constants.ts:100-104]().

### AgentCommand & Skill
*   **AgentCommand**: Predefined prompt templates or scripts (stored in `agent_commands`) mapped to agent actions [resources/help.md:6-10](), [src/types.ts:73-80]().
*   **Skill**: Higher-level capability groupings logically tied to prompt commands [resources/help.md:7-7]().

Sources: [resources/help.md:1-41](), [src/constants.ts:28-33](), [src/types.ts:64-80]()

---

## Technical Definitions

### GGUF
The file format used by `llama.cpp` for storing quantized LLM weights. The extension specifically utilizes this format when downloading and configuring models from HuggingFace [src/constants.ts:74-86]().

### SSE (Server-Sent Events)
A web technology allowing the server to stream real-time token generation updates back to the extension client.
*   **Implementation**: Handled during chat and tool streaming responses where `stream: true` is configured [src/llama-server.ts:210-230]().

### Thought Filtering
The process of parsing and stripping internal "reasoning" or "chain-of-thought" blocks (e.g., ``) from model generation output before presenting it to the user.
*   **Implementation**: `LlamaServer.stripThoughts` [src/llama-server.ts:178-196]().

### Chunks
Small segments of code (typically 20-50 lines) extracted from documents, assigned hash identifiers and embeddings, and utilized in context retrieval [src/types.ts:34-42]().

### Persistence
The mechanism using VS Code storage (`vscode.Memento`) to save chats, agent state, and configurations across sessions [src/agent-service.ts:18-22]().

### ModelType
An enumeration defining the four primary model operational roles in the extension: `Completion`, `Chat`, `Embeddings`, and `Tools` [src/constants.ts:2-7]().

### UI_TEXT_KEYS
A centralized mapping dictionary of string constants used for internationalization, translations, and consistent UI element labeling across views [src/constants.ts:111-171]().

### Telegram Bot
A remote control integration service allowing authenticated users to prompt the agent, inspect models, check environment state, and receive execution notifications via Telegram [src/telegram-bot.ts:8-139]().

Sources: [src/constants.ts:2-7](), [src/types.ts:34-42](), [src/telegram-bot.ts:8-139]()

---

## System Diagrams

### Natural Language to Code Entity Mapping: Completion Workflow
This diagram bridges the user's intent (getting a code suggestion) to the specific classes and functions in the codebase.

```mermaid
graph TD
    User[""User Types Code""] -- "Trigger" --> Provider[""LlamaCompletionProvider""]
    Provider -- "calls" --> Comp[""Completion.getLlamaCompletion()""]
    
    subgraph ""Context Assembly""
        Comp -- "fetch prefix/suffix" --> Utils[""Utils.getPrefixLines / getSuffixLines""]
        Comp -- "fetch snippets" --> Extra[""ExtraContext.getChunks()""]
    end
    
    Comp -- "request" --> Server[""LlamaServer.getFimCompletion()""]
    Server -- "HTTP POST /infill" --> LlamaCpp[""llama.cpp Process""]
    
    LlamaCpp -- "JSON Response" --> Server
    Server -- "LlamaResponse" --> Comp
    Comp -- "InlineCompletionItem" --> User
```
Sources: [src/completion.ts:50-100](), [src/llama-server.ts:246-289](), [src/utils.ts:36-44](), [src/extra-context.ts:80-95]()

### Natural Language to Code Entity Mapping: Agent Tool Loop
This diagram maps agentic execution and tool invocation to code entities in `LlamaAgent` and `TelegramBot`.

```mermaid
graph TD
    UserInput[""User Prompt / Telegram Message""] -- "handle" --> Agent[""LlamaAgent.run()""]
    
    subgraph ""Execution & Tools Loop""
        Agent -- "get model response" --> Server[""LlamaServer.getToolsResponse()""]
        Server -- "tool calls" --> Agent
        Agent -- "dispatch tool" --> Tools[""Tools.execute()""]
        Tools -- "file / terminal action" --> VSCode[""VS Code API / FileSystem""]
        VSCode -- "result" --> Agent
    end
    
    Agent -- "store memory" --> AutoMem[""Auto Memory (.md)""]
    Agent -- "stream response" --> View[""AgentView.tsx / TelegramBot""]
```
Sources: [src/llama-agent.ts:165-168](), [src/llama-agent.ts:250-300](), [src/telegram-bot.ts:48-139](), [src/constants.ts:2-7]()

---

## Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ModelType** | Enum defining roles: `Completion`, `Chat`, `Embeddings`, `Tools`. | [src/constants.ts:2-7]() |
| **Persistence** | Mechanism using `vscode.Memento` to preserve state. | [src/agent-service.ts:18-22]() |
| **Chunks** | Small segments of code with embeddings used for context. | [src/types.ts:34-42]() |
| **AgentCommand** | Predefined prompts or scripts mapped to agent actions. | [src/types.ts:73-80]() |
| **ChatContext** | Subsystem responsible for RAG indexing and search. | [src/chat-context.ts:25-30]() |
| **Env** | Grouping of models and configuration settings. | [src/types.ts:51-62]() |
| **UI_TEXT_KEYS** | Centralized string dictionary for UI text and localization. | [src/constants.ts:111-171]() |

Sources: [src/constants.ts:2-7](), [src/constants.ts:111-171](), [src/types.ts:34-80](), [src/chat-context.ts:25-30]()