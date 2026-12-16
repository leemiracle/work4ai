<!-- source: DeepWiki mcp.deepwiki.com · repo TabbyML/tabby · page 6 Client Extensions · fetched 2026-11-19 -->

# Client Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/intellij/package.json](clients/intellij/package.json)
- [clients/tabby-agent/CHANGELOG.md](clients/tabby-agent/CHANGELOG.md)
- [clients/tabby-agent/package.json](clients/tabby-agent/package.json)
- [clients/vscode/CHANGELOG.md](clients/vscode/CHANGELOG.md)
- [clients/vscode/package.json](clients/vscode/package.json)

</details>



This document describes the IDE integration layer of Tabby, which enables code completion, chat, and other AI-assisted coding features across multiple development environments. Client extensions include plugins for VSCode, IntelliJ, and Vim, all built on top of a shared Language Server Protocol (LSP) implementation called `tabby-agent`.

For details on the web-based user interfaces, see [Web UI](#5). For information about the chat panel React component used in both web and IDE contexts, see [Chat Panel Component](#5.2). For the server-side APIs that clients communicate with, see [Server Implementation and HTTP APIs](#3.1) and [GraphQL API and Services](#4.2).

## Architecture Overview

Tabby's client architecture follows a **hub-and-spoke pattern** where all IDE extensions communicate through a shared `tabby-agent` that acts as a Language Server Protocol server. This design provides three key benefits:

1. **Unified Integration Layer**: Protocol implementation, configuration management, and server communication logic are centralized in `tabby-agent`
2. **Language Server Protocol**: Extensions leverage the standardized LSP for code completion, chat, and other features
3. **Shared UI Components**: The `tabby-chat-panel` React component provides consistent chat experience across IDE and web contexts

```mermaid
graph TB
    subgraph IDEs["IDE Clients"]
        VSCode["VSCode Extension<br/>(TypeScript)"]
        IntelliJ["IntelliJ Plugin<br/>(Kotlin)"]
        Vim["Vim Plugin<br/>(VimScript)"]
    end
    
    subgraph Agent["Tabby Agent (Node.js)"]
        LSPServer["Language Server<br/>vscode-languageserver"]
        CompletionProvider["Completion Provider"]
        ChatProvider["Chat Provider"]
        ConfigManager["Configuration Manager<br/>~/.tabby-client/agent"]
        HTTPClient["HTTP Client<br/>openapi-fetch"]
    end
    
    subgraph UIComponents["Shared UI Components"]
        ChatPanel["tabby-chat-panel<br/>React Component"]
        Threads["tabby-threads<br/>iframe communication"]
    end
    
    subgraph ServerAPIs["Tabby Server APIs"]
        CompletionAPI["/v1/completions"]
        ChatAPI["/v1/chat/completions"]
        EventsAPI["/v1/events"]
        GraphQLAPI["GraphQL API<br/>queries & mutations"]
    end
    
    VSCode --> LSPServer
    IntelliJ --> LSPServer
    Vim --> LSPServer
    
    VSCode -.embeds.-> ChatPanel
    
    LSPServer --> CompletionProvider
    LSPServer --> ChatProvider
    LSPServer --> ConfigManager
    
    CompletionProvider --> HTTPClient
    ChatProvider --> HTTPClient
    
    HTTPClient --> CompletionAPI
    HTTPClient --> ChatAPI
    HTTPClient --> EventsAPI
    
    ChatPanel --> Threads
    ChatPanel --> GraphQLAPI
```

Sources: [clients/vscode/package.json:1-597](), [clients/tabby-agent/package.json:1-101](), [clients/intellij/package.json:1-8]()

## Extension Ecosystem

The following table summarizes each client extension:

| Extension | Language | Package Manager | LSP Client | Chat UI |
|-----------|----------|----------------|------------|---------|
| **VSCode** | TypeScript | npm/pnpm | `vscode-languageclient` | `tabby-chat-panel` (webview) |
| **IntelliJ** | Kotlin | Gradle | Custom LSP client | `tabby-chat-panel` (JCEF browser) |
| **Vim** | VimScript | Vim package | Native LSP support | External browser |

### VSCode Extension

The VSCode extension is the most feature-complete client, located in [clients/vscode/]().

**Key Features**:
- Inline code completion with automatic and manual trigger modes
- Chat panel in activity bar sidebar and editor tabs
- Inline editing with preview (Ctrl/Cmd+I)
- Code actions (explain, fix, generate docs/tests)
- Git integration (commit messages, branch names)
- Terminal context support
- Multiple keybinding profiles

**Main Entry Point**: [clients/vscode/dist/node/extension.js]() (compiled from TypeScript sources)

**Package Configuration**: [clients/vscode/package.json:1-597]()

The extension activates on startup ([clients/vscode/package.json:30-32]()) and registers 20+ commands ([clients/vscode/package.json:36-183]()):

```mermaid
graph LR
    subgraph Commands["VSCode Commands"]
        InlineCompletion["tabby.inlineCompletion.trigger<br/>tabby.toggleInlineCompletionTriggerMode"]
        ChatCommands["tabby.chat.explainCodeBlock<br/>tabby.chat.fixCodeBlock<br/>tabby.chat.addRelevantContext"]
        EditCommands["tabby.chat.edit.start<br/>tabby.chat.edit.accept<br/>tabby.chat.edit.discard"]
        GitCommands["tabby.chat.generateCommitMessage<br/>tabby.chat.generateBranchName"]
        ServerCommands["tabby.connectToServer<br/>tabby.updateToken"]
    end
    
    subgraph Features["Feature Implementations"]
        CompletionProvider["InlineCompletionProvider"]
        ChatView["ChatView Webview"]
        EditController["EditController"]
        GitIntegration["Git Integration"]
        StatusBar["Status Bar Item"]
    end
    
    InlineCompletion --> CompletionProvider
    ChatCommands --> ChatView
    EditCommands --> EditController
    GitCommands --> GitIntegration
    ServerCommands --> StatusBar
```

Sources: [clients/vscode/package.json:36-183](), [clients/vscode/CHANGELOG.md:1-440]()

### IntelliJ Plugin

The IntelliJ plugin is implemented in Kotlin and communicates with `tabby-agent` via LSP.

**Dependencies**: [clients/intellij/package.json:4-7]()
- `tabby-agent`: LSP server
- `tabby-chat-panel`: Chat UI component

**Integration Architecture**:
- Custom LSP client implementation in Kotlin
- JCEF (Java Chromium Embedded Framework) for rendering `tabby-chat-panel`
- Platform-specific completion provider integration

Sources: [clients/intellij/package.json:1-8]()

### Vim Plugin

The Vim plugin uses VimScript and integrates with Vim's built-in LSP support (available in Vim 8.2+ and Neovim).

**Communication**: Direct LSP protocol over stdin/stdout to `tabby-agent` process

Sources: Referenced in overview diagrams

## Tabby Agent - Language Server Implementation

The `tabby-agent` is a Node.js application that implements the Language Server Protocol to provide a unified integration layer for all IDE extensions.

**Package**: [clients/tabby-agent/package.json:1-101]()
- **Entry Point**: [clients/tabby-agent/dist/node/index.js]()
- **Protocol Exports**: [clients/tabby-agent/dist/protocol.js]()
- **Minimum Node Version**: 18+

### LSP Protocol Methods

The agent extends standard LSP with Tabby-specific methods:

```mermaid
graph TB
    subgraph StandardLSP["Standard LSP Methods"]
        Initialize["initialize()<br/>Initialize server capabilities"]
        DidOpen["textDocument/didOpen<br/>Track opened documents"]
        DidChange["textDocument/didChange<br/>Track content changes"]
        Completion["textDocument/completion<br/>Trigger completions"]
    end
    
    subgraph TabbyMethods["Tabby Extension Methods"]
        TabbyStatus["tabby/status<br/>Get agent status"]
        TabbyConfig["tabby/config<br/>Update configuration"]
        InlineEdit["tabby/chat/edit<br/>Start inline editing"]
        GitContext["tabby/git/repository<br/>Get git repo info"]
        GenerateCommit["tabby/chat/generateCommitMessage"]
    end
    
    subgraph Implementation["Agent Implementation"]
        StatusProvider["Status Provider<br/>Connection state"]
        ConfigLoader["Config Loader<br/>~/.tabby-client/agent/config.toml"]
        CompletionEngine["Completion Engine<br/>RAG context collection"]
        ChatEngine["Chat Engine<br/>Stream responses"]
        GitProvider["Git Provider<br/>System git command"]
    end
    
    TabbyStatus --> StatusProvider
    TabbyConfig --> ConfigLoader
    Completion --> CompletionEngine
    InlineEdit --> ChatEngine
    GitContext --> GitProvider
    GenerateCommit --> ChatEngine
```

Sources: [clients/tabby-agent/CHANGELOG.md:1-100]()

### Configuration Management

The agent loads configuration from `~/.tabby-client/agent/config.toml`:

**Configuration Structure**:
- `server.endpoint`: Tabby server URL
- `server.token`: Authentication token
- `completion.prompt`: Prompt engineering options
- `postprocess`: Post-processing filters
- `logs`: Logging configuration

**Config File Location**: Referenced in [clients/vscode/CHANGELOG.md:404-405]() as `$HOME/.tabby-client/agent/config.toml`

Sources: [clients/vscode/CHANGELOG.md:404-407]()

### Completion Context Collection

The agent collects multiple types of context to enhance completion quality:

| Context Type | Description | Added in Version |
|--------------|-------------|------------------|
| **File Path** | Current file path and language | 1.5.0 |
| **Git Repository** | Repository URL and remote info | 1.5.0 |
| **Declaration Snippets** | Function/class declarations | 1.5.0 |
| **Recently Edited** | Code from recent edits | 1.5.0 |
| **Visible Ranges** | Code from visible editors | 1.8.0 |

Sources: [clients/tabby-agent/CHANGELOG.md:47-54]()

## Communication Protocols

Client extensions communicate with the Tabby server through three API channels:

```mermaid
graph LR
    subgraph Agent["tabby-agent"]
        HTTPClient["HTTP Client<br/>openapi-fetch"]
    end
    
    subgraph RESTAPIs["REST APIs"]
        Completions["/v1/completions<br/>Code generation"]
        Chat["/v1/chat/completions<br/>Chat responses"]
        Events["/v1/events<br/>Telemetry"]
    end
    
    subgraph ChatPanel["tabby-chat-panel"]
        GraphQLClient["GraphQL Client<br/>urql"]
    end
    
    subgraph GraphQLSchema["GraphQL API"]
        Threads["threads<br/>Query chat history"]
        CreateRun["createThreadRun<br/>Start chat conversation"]
        Mutations["mutations<br/>User management"]
    end
    
    HTTPClient --> Completions
    HTTPClient --> Chat
    HTTPClient --> Events
    
    GraphQLClient --> Threads
    GraphQLClient --> CreateRun
    GraphQLClient --> Mutations
```

### REST API Usage

**Completion Requests**: [/v1/completions]()
- Sent by agent when user types code
- Includes file context, git info, and code snippets
- Returns completion choices with IDs for tracking

**Chat Requests**: [/v1/chat/completions]()
- Streaming responses for inline edit and commit message generation
- Uses Server-Sent Events (SSE) for real-time updates

**Event Tracking**: [/v1/events]()
- Logs completion views, accepts, and dismissals
- Anonymous usage tracking (can be disabled)

Sources: [clients/vscode/CHANGELOG.md:401-405](), [clients/tabby-agent/CHANGELOG.md:1-100]()

### HTTP Proxy Support

The agent supports HTTP proxy configuration through:
- Environment variables: `http_proxy`, `https_proxy`, `all_proxy`, `no_proxy`
- Config file: `server.requestHeaders` and proxy settings
- VSCode settings: Optional proxy configuration

Sources: [clients/tabby-agent/CHANGELOG.md:9](), [clients/vscode/CHANGELOG.md:201]()

## Chat Panel Integration

The `tabby-chat-panel` is a React component that provides chat UI in both VSCode and IntelliJ:

**Package**: [clients/vscode/package.json:589]() and [clients/intellij/package.json:6]()

### VSCode Webview Integration

The VSCode extension embeds the chat panel using the webview API:

**View Container**: [clients/vscode/package.json:514-522]()
- Activity bar icon: [clients/vscode/package.json:519]()
- View ID: `tabby.chatView`

**Commands**: [clients/vscode/package.json:155-167]()
- `tabby.chat.navigate.newChat`: Start new conversation
- `tabby.chat.navigate.history`: View chat history
- `tabby.chat.createPanel`: Open chat in editor tab

### Communication with tabby-threads

The chat panel uses `tabby-threads` for iframe communication between the webview and extension:

```mermaid
sequenceDiagram
    participant Extension as "VSCode Extension"
    participant Webview as "Chat Webview<br/>(tabby-chat-panel)"
    participant Threads as "tabby-threads<br/>Message Bridge"
    participant GraphQL as "GraphQL API"
    
    Extension->>Webview: Initialize with server config
    Webview->>Threads: Setup message channel
    Extension->>Threads: Send context (file, selection)
    Threads->>Webview: Forward context
    Webview->>GraphQL: createThreadRun mutation
    GraphQL-->>Webview: Stream response
    Webview->>Threads: Navigate to file
    Threads->>Extension: Handle navigation
    Extension->>Extension: Open file in editor
```

Sources: [clients/vscode/package.json:590]()

## Feature Capabilities

### Inline Code Completion

**Trigger Modes**: [clients/vscode/package.json:408-421]()
- **Automatic**: Triggered after typing stops
- **Manual**: Triggered by `Alt + \` keybinding

**Acceptance Keybindings**: [clients/vscode/package.json:392-400]()
- **vscode-style**: `Tab` for full completion, `Ctrl/Cmd + Right` for next word
- **tabby-style**: `Tab` for next line, `Ctrl + Tab` for full completion

**Post-processing**:
- Scope limiting by indentation
- Auto-closing character handling
- Syntax-based filtering

Sources: [clients/vscode/package.json:440-473](), [clients/vscode/CHANGELOG.md:285-296]()

### Chat Features

**Context Addition**: [clients/vscode/package.json:83-90]()
- Add selection: `tabby.chat.addRelevantContext`
- Add file: `tabby.chat.addFileContext`
- `@` mention for files and symbols

**Code Actions**: [clients/vscode/package.json:93-116]()
- Explain code block
- Fix code block
- Code review
- Generate documentation
- Generate tests

**Inline Editing**: [clients/vscode/package.json:130-148]()
- Start: `Ctrl/Cmd + I`
- Accept: `Ctrl/Cmd + Enter`
- Discard: `Escape`

Sources: [clients/vscode/package.json:83-148](), [clients/vscode/CHANGELOG.md:1-31]()

### Git Integration

**Commands**: [clients/vscode/package.json:118-128]()

| Command | Description | Location |
|---------|-------------|----------|
| `tabby.chat.generateCommitMessage` | Generate commit message from diff | SCM title bar |
| `tabby.chat.generateBranchName` | Suggest branch names | Command palette |

**Git Context Provider**: Uses system git command to collect repository information for context

Sources: [clients/vscode/package.json:118-128](), [clients/tabby-agent/CHANGELOG.md:10]()

### Terminal Context

**Terminal Commands**: [clients/vscode/package.json:174-182]()
- `tabby.terminal.explainSelection`: Explain selected terminal output
- `tabby.terminal.addSelectionToChat`: Add terminal output to chat

Sources: [clients/vscode/package.json:174-182](), [clients/vscode/CHANGELOG.md:1-31]()

## Extension Configuration

### VSCode Settings

**Endpoint Configuration**: [clients/vscode/package.json:385-390]()
- Property: `tabby.endpoint`
- Default: `http://localhost:8080`
- Pattern validation: HTTP/HTTPS URLs only

**Telemetry**: [clients/vscode/package.json:401-405]()
- Property: `tabby.config.telemetry`
- Default: `false` (disabled by default)

**Advanced Settings**: [clients/vscode/package.json:406-436]()
- `inlineCompletion.triggerMode`: `automatic` or `manual`
- `inlineCompletion.disabledLanguages`: Array of language IDs
- `chatEdit.history`: Maximum history entries (default: 20)

Sources: [clients/vscode/package.json:381-438]()

## Status Tracking

The agent maintains connection status and displays it in the IDE:

**Status States**:
- `connected`: Successfully connected to server
- `disconnected`: No connection to server
- `unauthorized`: Invalid or missing token
- `connectionFailed`: Connection error
- `fetchingServerInfo`: Loading server configuration

**VSCode Status Bar**: [clients/vscode/package.json:78-81]()
- Click to open command palette
- Shows warning icons for issues
- Loading indicator during requests

Sources: [clients/vscode/CHANGELOG.md:37-38](), [clients/vscode/CHANGELOG.md:86-88]()

## Version History

### Recent Major Changes

**VSCode Extension 1.26.0**:
- Git repository context with `@changes`
- Code review feature
- Shell script execution from chat
- Language-specific completion disable

**Tabby Agent 1.8.0**:
- HTTP proxy support
- Git context provider
- `tabby/status` and `tabby/config` methods
- Sync visible editor ranges

**Tabby Agent 1.7.0** (Breaking):
- Removed standalone `TabbyAgent` interface
- Language server mode only
- Inline chat editing protocol

Sources: [clients/vscode/CHANGELOG.md:1-31](), [clients/tabby-agent/CHANGELOG.md:1-21]()

---

