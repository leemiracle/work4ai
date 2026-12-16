<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.vscode · page 1 Overview · fetched 2026-11-18 -->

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

