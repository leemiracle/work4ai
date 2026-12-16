# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/root.go](cmd/root.go)
- [internal/app/app.go](internal/app/app.go)

</details>



## Purpose and Scope

OpenCode is a terminal-based AI coding assistant implemented in Go that provides intelligent code assistance through a Text User Interface (TUI). This document introduces the system's purpose, core capabilities, high-level architecture, and operating modes. It serves as the entry point for understanding how OpenCode components work together to provide AI-powered development assistance.

For detailed information about specific subsystems, see:
- Installation and configuration: [Installation and Configuration](#1.1)
- Detailed architecture: [Architecture Overview](#1.2)
- LLM integration: [LLM Integration](#3)
- Terminal interface: [Terminal UI System](#4)
- Tool system: [Tool System](#6)

**Sources:** [README.md:1-50](), [README.md:428-441]()

## Core Capabilities

OpenCode provides the following primary capabilities:

| Capability | Description | Implementation |
|------------|-------------|----------------|
| **Multi-Provider LLM Support** | Integrates with 11+ LLM providers (Anthropic, OpenAI, Gemini, Bedrock, Azure, Groq, OpenRouter, XAI, VertexAI, Copilot, Local) | Provider abstraction layer with unified interface |
| **Interactive TUI** | Terminal-based chat interface built with Bubble Tea | [internal/tui]() package |
| **Non-Interactive Mode** | CLI-based single-shot execution with output formatting | `-p` flag with optional JSON output |
| **Tool Execution** | AI can execute file operations, shell commands, HTTP requests, and LSP queries | [internal/llm/tools]() package |
| **Permission System** | User approval required for destructive operations | [internal/permission]() package |
| **Session Management** | Persistent conversation sessions with auto-compaction | [internal/session]() package |
| **LSP Integration** | Code diagnostics from language servers (gopls, typescript-language-server, etc.) | [internal/lsp]() package |
| **MCP Protocol** | External tool integration via Model Context Protocol | MCP stdio and SSE server support |
| **History Tracking** | File change versioning and diff generation | [internal/history]() package |

**Sources:** [README.md:29-41](), [README.md:206-278](), [internal/app/app.go:25-40]()

## System Entry Points

### Command Line Interface

The application provides a single `opencode` command with multiple operational modes:

```mermaid
graph TB
    Execute["Execute()<br/>cmd/root.go:284"]
    RootCmd["rootCmd.Execute()<br/>cobra.Command"]
    RunE["RunE Handler<br/>cmd/root.go:49"]
    
    HelpCheck{"--help or<br/>--version?"}
    PromptCheck{"--prompt<br/>flag set?"}
    
    ShowHelp["Display Help<br/>or Version"]
    LoadConfig["config.Load()<br/>cmd/root.go:85"]
    ConnectDB["db.Connect()<br/>cmd/root.go:91"]
    CreateApp["app.New()<br/>cmd/root.go:100"]
    
    NonInteractive["app.RunNonInteractive()<br/>cmd/root.go:114"]
    SetupTUI["tea.NewProgram()<br/>tui.New()"]
    SetupSubs["setupSubscriptions()<br/>cmd/root.go:126"]
    RunTUI["program.Run()<br/>cmd/root.go:173"]
    
    Execute --> RootCmd
    RootCmd --> RunE
    RunE --> HelpCheck
    
    HelpCheck -->|Yes| ShowHelp
    HelpCheck -->|No| LoadConfig
    
    LoadConfig --> ConnectDB
    ConnectDB --> CreateApp
    CreateApp --> PromptCheck
    
    PromptCheck -->|Yes| NonInteractive
    PromptCheck -->|No| SetupTUI
    
    SetupTUI --> SetupSubs
    SetupSubs --> RunTUI
```

**Command Line Flags:**

| Flag | Short | Type | Description |
|------|-------|------|-------------|
| `--help` | `-h` | bool | Display help information |
| `--version` | `-v` | bool | Show version number |
| `--debug` | `-d` | bool | Enable debug logging |
| `--cwd` | `-c` | string | Set working directory |
| `--prompt` | `-p` | string | Single prompt for non-interactive mode |
| `--output-format` | `-f` | string | Output format: `text` or `json` |
| `--quiet` | `-q` | bool | Suppress spinner in non-interactive mode |

**Sources:** [cmd/root.go:24-48](), [cmd/root.go:291-309](), [README.md:322-331]()

## Core Application Structure

### App Instance Components

The `App` struct ([internal/app/app.go:25-40]()) serves as the central orchestrator, aggregating all core services:

```mermaid
graph TB
    App["App struct<br/>internal/app/app.go"]
    
    Sessions["Sessions<br/>session.Service"]
    Messages["Messages<br/>message.Service"]
    History["History<br/>history.Service"]
    Permissions["Permissions<br/>permission.Service"]
    
    CoderAgent["CoderAgent<br/>agent.Service"]
    
    LSPClients["LSPClients<br/>map[string]*lsp.Client"]
    
    DB[("SQLite DB<br/>conn *sql.DB")]
    Queries["SQLC Queries<br/>db.New()"]
    
    App --> Sessions
    App --> Messages
    App --> History
    App --> Permissions
    App --> CoderAgent
    App --> LSPClients
    
    Sessions --> Queries
    Messages --> Queries
    History --> Queries
    
    Queries --> DB
    
    CoderAgent -.uses.-> Sessions
    CoderAgent -.uses.-> Messages
    CoderAgent -.uses.-> History
    CoderAgent -.uses.-> Permissions
    CoderAgent -.uses.-> LSPClients
```

**App Initialization Sequence:**

1. `app.New(ctx, conn)` - Creates App instance ([internal/app/app.go:42-81]())
2. `db.New(conn)` - Creates SQLC query interface
3. Service initialization:
   - `session.NewService(q)` - Session management
   - `message.NewService(q)` - Message persistence
   - `history.NewService(q, conn)` - File history tracking
   - `permission.NewPermissionService()` - Permission handling
4. `app.initTheme()` - Configure TUI theme ([internal/app/app.go:83-97]())
5. `app.initLSPClients(ctx)` - Background LSP initialization
6. `agent.NewAgent()` - Create coder agent with tools ([internal/app/app.go:63-78]())

**Sources:** [internal/app/app.go:42-81](), [internal/app/app.go:25-40]()

## Operating Modes

### Interactive Mode (TUI)

When launched without the `--prompt` flag, OpenCode runs in interactive mode with a full terminal user interface:

```mermaid
sequenceDiagram
    participant User
    participant CLI as cmd/root.go
    participant Program as tea.Program
    participant TUI as tui.appModel
    participant App as app.App
    participant Agent as agent.Service
    
    User->>CLI: opencode
    CLI->>CLI: config.Load()
    CLI->>CLI: db.Connect()
    CLI->>App: app.New(ctx, conn)
    
    CLI->>Program: tea.NewProgram(tui.New(app))
    CLI->>CLI: setupSubscriptions(app, ctx)
    
    Note over CLI: Background goroutines:<br/>- Subscription handlers<br/>- LSP clients<br/>- MCP tools
    
    CLI->>Program: program.Run()
    Program->>TUI: Init()
    TUI-->>User: Display chat interface
    
    loop Interactive Session
        User->>TUI: Type message
        TUI->>Agent: agent.Run(sessionID, prompt)
        Agent-->>TUI: Stream events
        TUI-->>User: Display response
    end
    
    User->>TUI: Quit (Ctrl+C)
    TUI->>Program: tea.Quit()
    Program-->>CLI: Exit
    CLI->>CLI: cleanup() + app.Shutdown()
```

**Sources:** [cmd/root.go:112-183](), [cmd/root.go:249-282]()

### Non-Interactive Mode

When the `--prompt` flag is provided, OpenCode executes a single request and exits:

```mermaid
sequenceDiagram
    participant User
    participant CLI as cmd/root.go
    participant App as app.App
    participant Spinner as format.Spinner
    participant Agent as agent.Service
    participant Permissions as permission.Service
    
    User->>CLI: opencode -p "prompt"
    CLI->>CLI: config.Load()
    CLI->>CLI: db.Connect()
    CLI->>App: app.New(ctx, conn)
    
    CLI->>App: RunNonInteractive(ctx, prompt, format, quiet)
    
    App->>Spinner: NewSpinner().Start()
    Note over Spinner: Only if --quiet not set
    
    App->>App: Sessions.Create(ctx, title)
    App->>Permissions: AutoApproveSession(sessionID)
    
    App->>Agent: agent.Run(ctx, sessionID, prompt)
    
    loop Processing
        Agent-->>App: Stream events (internal)
    end
    
    Agent-->>App: <-done (result)
    
    App->>Spinner: Stop()
    App->>App: format.FormatOutput(content, format)
    App-->>User: Print response to stdout
    
    CLI->>App: app.Shutdown()
```

**Non-Interactive Execution Flow:**

1. Session creation with auto-generated title ([internal/app/app.go:112-126]())
2. Auto-approve all permissions for session ([internal/app/app.go:129]())
3. Agent processing with blocking wait on done channel ([internal/app/app.go:131-143]())
4. Output formatting (`text` or `json`) ([internal/app/app.go:150-156]())

**Sources:** [internal/app/app.go:99-161](), [cmd/root.go:112-115](), [README.md:292-320]()

## High-Level Architecture

### Component Layers

```mermaid
graph TB
    subgraph "Entry Layer"
        RootCmd["cmd/root.go<br/>Execute()"]
    end
    
    subgraph "Orchestration Layer"
        AppStruct["app.App<br/>internal/app/app.go"]
        Config["config.Config<br/>internal/config"]
    end
    
    subgraph "Interface Layer"
        TUIApp["tui.appModel<br/>internal/tui/tui.go"]
        ChatPage["page.chatPage<br/>internal/tui/page/chat.go"]
        Dialogs["Dialogs<br/>sessions, commands, models, etc."]
    end
    
    subgraph "Agent Layer"
        AgentService["agent.Service<br/>internal/llm/agent"]
        ProviderFactory["provider.NewProvider<br/>internal/llm/provider"]
        PromptGen["prompt.GetAgentPrompt<br/>internal/llm/prompt"]
    end
    
    subgraph "Tool Layer"
        BaseTool["tools.BaseTool<br/>internal/llm/tools"]
        FileTools["File Tools<br/>edit, write, view, etc."]
        ShellTools["bash, fetch, agent"]
        MCPTools["MCP Tools<br/>external servers"]
    end
    
    subgraph "Service Layer"
        SessionSvc["session.Service<br/>internal/session"]
        MessageSvc["message.Service<br/>internal/message"]
        HistorySvc["history.Service<br/>internal/history"]
        PermSvc["permission.Service<br/>internal/permission"]
    end
    
    subgraph "Integration Layer"
        LSPClients["lsp.Client<br/>internal/lsp"]
        MCPClient["mcp.Client<br/>internal/mcp"]
    end
    
    subgraph "Data Layer"
        DBConn[("*sql.DB<br/>SQLite")]
        SQLCQueries["db.Queries<br/>internal/db"]
    end
    
    subgraph "Infrastructure"
        PubSub["pubsub.Event<br/>internal/pubsub"]
        Logging["logging.Logger<br/>internal/logging"]
    end
    
    RootCmd --> AppStruct
    RootCmd --> TUIApp
    RootCmd --> Config
    
    TUIApp --> ChatPage
    TUIApp --> Dialogs
    TUIApp --> AppStruct
    
    AppStruct --> AgentService
    AppStruct --> SessionSvc
    AppStruct --> MessageSvc
    AppStruct --> HistorySvc
    AppStruct --> PermSvc
    AppStruct --> LSPClients
    
    AgentService --> ProviderFactory
    AgentService --> PromptGen
    AgentService --> BaseTool
    AgentService --> SessionSvc
    AgentService --> MessageSvc
    
    BaseTool --> FileTools
    BaseTool --> ShellTools
    BaseTool --> MCPTools
    
    FileTools --> PermSvc
    FileTools --> HistorySvc
    FileTools --> LSPClients
    
    MCPTools --> MCPClient
    
    SessionSvc --> SQLCQueries
    MessageSvc --> SQLCQueries
    HistorySvc --> SQLCQueries
    
    SQLCQueries --> DBConn
    
    AgentService --> PubSub
    SessionSvc --> PubSub
    MessageSvc --> PubSub
    PermSvc --> PubSub
    
    PubSub --> TUIApp
    PubSub --> Logging
```

**Sources:** [README.md:428-441](), Diagram 1 from system architecture

## Key Data Flows

### Request Processing Pipeline

The following table summarizes how a user request flows through the system:

| Stage | Component | Key Operations | Outputs |
|-------|-----------|----------------|---------|
| **1. Input** | TUI or CLI | Capture user prompt, attachments | Raw prompt string |
| **2. Session** | `session.Service` | Create or retrieve session | Session ID |
| **3. Context** | `message.Service` | Load conversation history | Previous messages |
| **4. Prompt** | `prompt.GetAgentPrompt` | Build system prompt with context | System message |
| **5. Agent** | `agent.Service.Run` | Orchestrate LLM interaction | Event stream |
| **6. Provider** | LLM provider client | Stream LLM response | Content/tool call deltas |
| **7. Tools** | Tool execution | Execute operations with permissions | Tool results |
| **8. Persistence** | Services | Save messages, history | Updated database |
| **9. Output** | TUI or stdout | Display response | User feedback |

### Subscription and Event Flow

OpenCode uses a pub-sub system for event distribution:

```mermaid
graph LR
    subgraph "Publishers"
        Agent["agent.Service"]
        Sessions["session.Service"]
        Messages["message.Service"]
        Perms["permission.Service"]
        Logs["logging.Logger"]
    end
    
    subgraph "PubSub Infrastructure"
        PubSubSys["pubsub.Event[T]<br/>internal/pubsub"]
    end
    
    subgraph "Subscribers"
        TUI["TUI tea.Program"]
        SubHandler["Subscription Handler<br/>cmd/root.go:209-247"]
    end
    
    Agent -->|"agent.StreamEvent"| PubSubSys
    Sessions -->|"session.Event"| PubSubSys
    Messages -->|"message.Event"| PubSubSys
    Perms -->|"permission.Event"| PubSubSys
    Logs -->|"logging.Event"| PubSubSys
    
    PubSubSys --> SubHandler
    SubHandler -->|"tea.Msg"| TUI
```

The subscription system is initialized in [cmd/root.go:249-282]() using `setupSubscriptions()`, which creates individual goroutines for each event type and forwards them as Bubble Tea messages to the TUI.

**Sources:** [cmd/root.go:209-282](), Diagram 2 from system architecture

## Lifecycle Management

### Application Startup

1. **Parse CLI arguments** - [cmd/root.go:49-77]()
2. **Load configuration** - Hierarchical merge from multiple sources
3. **Connect database** - SQLite with migrations via Goose
4. **Create App instance** - Initialize all services
5. **Initialize background services**:
   - LSP clients in goroutine ([internal/app/app.go:60]())
   - MCP tool discovery ([cmd/root.go:195-207]())
6. **Setup subscriptions** - Event routing to TUI (interactive mode only)
7. **Launch interface** - TUI or execute single prompt

### Application Shutdown

The `app.Shutdown()` method ([internal/app/app.go:163-186]()) performs orderly cleanup:

1. Cancel all file watcher goroutines
2. Wait for watcher goroutines to complete (`watcherWG.Wait()`)
3. Shutdown LSP clients with 5-second timeout
4. Close database connections (deferred in `cmd/root.go`)

In interactive mode, additional cleanup occurs in [cmd/root.go:156-170]():
1. Cancel subscriptions
2. Stop TUI message handler
3. Wait for goroutine completion

**Sources:** [internal/app/app.go:163-186](), [cmd/root.go:156-170]()

## Configuration System Overview

OpenCode uses a hierarchical configuration system with multiple sources merged in priority order:

| Priority | Source | Purpose |
|----------|--------|---------|
| 1 (Highest) | Environment variables | API keys, runtime overrides |
| 2 | `./.opencode.json` | Project-specific settings |
| 3 | `$XDG_CONFIG_HOME/opencode/.opencode.json` | XDG standard location |
| 4 | `~/.opencode.json` | User home directory |
| 5 (Lowest) | Built-in defaults | Fallback values |

Configuration structure includes:
- **Providers**: API keys and model settings for each LLM provider
- **Agents**: Model selection and parameters (coder, task, title agents)
- **Data**: Storage directory for database and history
- **Shell**: Command shell configuration for bash tool
- **LSP**: Language server configurations by language
- **MCP Servers**: External tool server definitions
- **UI**: Theme and display preferences

For detailed configuration documentation, see [Configuration System](#2).

**Sources:** [README.md:76-204](), [cmd/root.go:85-88]()

## Summary

OpenCode provides a comprehensive AI coding assistant with the following key characteristics:

- **Dual-mode operation**: Interactive TUI and non-interactive CLI execution
- **Modular architecture**: Clear separation between orchestration (App), interface (TUI), AI processing (Agent), and tools
- **Provider abstraction**: Support for multiple LLM providers through unified interface
- **Safety-first design**: Permission system for user control over operations
- **Event-driven updates**: Pub-sub system for real-time UI updates
- **Persistent state**: SQLite-based storage for sessions, messages, and file history
- **Extensible tools**: Built-in file/shell/network tools plus MCP protocol for external integrations
- **Code intelligence**: LSP integration for diagnostics and code understanding

The system is designed for both quick one-off queries via CLI flags and extended interactive coding sessions with full conversation history and context management.

**Sources:** [README.md:1-50](), [README.md:428-441](), [cmd/root.go:24-183](), [internal/app/app.go:42-81]()

---

# Page: Installation and Configuration

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [README.md](README.md)
- [internal/config/config.go](internal/config/config.go)
- [scripts/release](scripts/release)
- [scripts/snapshot](scripts/snapshot)

</details>



This guide covers installing OpenCode and performing initial setup. You will learn how to install OpenCode using various package managers, configure LLM providers with API keys, and run the application in both interactive and non-interactive modes.

For detailed information about the configuration system internals, see [Configuration System](#2). For LLM provider implementation details, see [LLM Providers](#3.2).

## Installation

OpenCode can be installed using several methods depending on your operating system and preferences.

### Install Script (Recommended)

The install script automatically detects your platform and installs the appropriate binary:

```bash
# Install the latest version
curl -fsSL https://raw.githubusercontent.com/opencode-ai/opencode/refs/heads/main/install | bash

# Install a specific version
curl -fsSL https://raw.githubusercontent.com/opencode-ai/opencode/refs/heads/main/install | VERSION=0.1.0 bash
```

### Homebrew (macOS and Linux)

```bash
brew install opencode-ai/tap/opencode
```

### Arch User Repository (Arch Linux)

Using `yay`:
```bash
yay -S opencode-ai-bin
```

Using `paru`:
```bash
paru -S opencode-ai-bin
```

### Go Install

If you have Go 1.24.0 or higher installed:

```bash
go install github.com/opencode-ai/opencode@latest
```

### Building from Source

```bash
# Clone the repository
git clone https://github.com/opencode-ai/opencode.git
cd opencode

# Build
go build -o opencode

# Run
./opencode
```

Sources: [README.md:42-75](), [README.md:657-676]()

## Quick Start

After installation, run OpenCode to start the interactive terminal UI:

```bash
opencode
```

On first run, OpenCode will:
1. Create the data directory at `.opencode` in your current working directory
2. Initialize the SQLite database for session storage
3. Auto-detect available LLM provider API keys from environment variables
4. Launch the terminal UI

**Installation Flow Diagram**

```mermaid
graph LR
    Install["Install opencode"] --> FirstRun["Run opencode command"]
    FirstRun --> ConfigCheck{"Config file<br/>exists?"}
    ConfigCheck -->|No| CreateDefaults["Create default config<br/>configureViper()"]
    ConfigCheck -->|Yes| LoadConfig["Load config<br/>Load()"]
    CreateDefaults --> DetectAPIKeys["Auto-detect API keys<br/>setProviderDefaults()"]
    LoadConfig --> DetectAPIKeys
    DetectAPIKeys --> ValidateConfig["Validate configuration<br/>Validate()"]
    ValidateConfig --> InitDB["Initialize database<br/>ConnectDB()"]
    InitDB --> LaunchTUI["Launch TUI<br/>tea.Program"]
```

Sources: [internal/config/config.go:124-216](), [cmd/root.go:1-150]()

## Configuration Files

OpenCode uses JSON configuration files. The system searches multiple locations and merges configurations with the following precedence (highest priority last):

| Location | Purpose | When to Use |
|----------|---------|-------------|
| `$HOME/.opencode.json` | Global user settings | Personal preferences, default API keys |
| `$XDG_CONFIG_HOME/opencode/.opencode.json` | XDG standard location | Linux systems following XDG standards |
| `$HOME/.config/opencode/.opencode.json` | Alternative standard location | Alternative to XDG location |
| `./.opencode.json` | Project-specific overrides | Project-specific models or settings |

Project-specific configurations override global settings, allowing you to use different models or settings per project.

**Configuration Hierarchy**

```mermaid
graph TD
    Start["OpenCode starts"] --> SearchHome["Search $HOME/.opencode.json<br/>viper.AddConfigPath()"]
    SearchHome --> SearchXDG["Search $XDG_CONFIG_HOME/opencode/<br/>viper.AddConfigPath()"]
    SearchXDG --> SearchConfig["Search $HOME/.config/opencode/<br/>viper.AddConfigPath()"]
    SearchConfig --> LoadGlobal["Load global config<br/>viper.ReadInConfig()"]
    LoadGlobal --> SearchLocal["Search ./.opencode.json<br/>mergeLocalConfig()"]
    SearchLocal --> MergeLocal{"Local config<br/>found?"}
    MergeLocal -->|Yes| Merge["Merge into global config<br/>viper.MergeConfigMap()"]
    MergeLocal -->|No| FinalConfig["Use global config"]
    Merge --> FinalConfig
    FinalConfig --> ApplyDefaults["Apply defaults<br/>setProviderDefaults()"]
```

Sources: [internal/config/config.go:219-227](), [internal/config/config.go:450-461](), [README.md:76-83]()

## Environment Variables

OpenCode automatically detects API keys and credentials from environment variables. This is the recommended way to configure providers.

### Supported Environment Variables

| Variable | Provider | Required | Notes |
|----------|----------|----------|-------|
| `ANTHROPIC_API_KEY` | Anthropic (Claude) | Yes | Get from console.anthropic.com |
| `OPENAI_API_KEY` | OpenAI (GPT) | Yes | Get from platform.openai.com |
| `GEMINI_API_KEY` | Google Gemini | Yes | Get from ai.google.dev |
| `GITHUB_TOKEN` | GitHub Copilot | Yes | Requires Copilot subscription |
| `GROQ_API_KEY` | Groq | Yes | Get from console.groq.com |
| `OPENROUTER_API_KEY` | OpenRouter | Yes | Get from openrouter.ai |
| `XAI_API_KEY` | xAI (Grok) | Yes | Get from x.ai |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI | Yes | Azure resource endpoint |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI | Optional | Can use Entra ID instead |
| `AZURE_OPENAI_API_VERSION` | Azure OpenAI | Yes | API version string |
| `AWS_ACCESS_KEY_ID` | AWS Bedrock | Yes* | AWS credentials |
| `AWS_SECRET_ACCESS_KEY` | AWS Bedrock | Yes* | AWS credentials |
| `AWS_REGION` | AWS Bedrock | Yes | AWS region |
| `VERTEXAI_PROJECT` | Google VertexAI | Yes | GCP project ID |
| `VERTEXAI_LOCATION` | Google VertexAI | Yes | GCP location |
| `LOCAL_ENDPOINT` | Self-hosted | Yes | OpenAI-compatible endpoint |
| `SHELL` | Bash tool | Optional | Default shell path |

\* AWS credentials can also be provided via IAM roles or profiles

Sources: [README.md:101-122](), [internal/config/config.go:256-286]()

### Setting Environment Variables

**Linux/macOS (bash/zsh):**
```bash
export ANTHROPIC_API_KEY="your-key-here"
export OPENAI_API_KEY="your-key-here"
```

Add to `~/.bashrc` or `~/.zshrc` to persist across sessions.

**Windows (PowerShell):**
```powershell
$env:ANTHROPIC_API_KEY="your-key-here"
$env:OPENAI_API_KEY="your-key-here"
```

### Provider Auto-Detection

OpenCode automatically selects a default provider and model based on available API keys. The detection order is:

1. GitHub Copilot (`GITHUB_TOKEN`)
2. Anthropic (`ANTHROPIC_API_KEY`)
3. OpenAI (`OPENAI_API_KEY`)
4. Google Gemini (`GEMINI_API_KEY`)
5. Groq (`GROQ_API_KEY`)
6. OpenRouter (`OPENROUTER_API_KEY`)
7. xAI (`XAI_API_KEY`)
8. AWS Bedrock (AWS credentials)
9. Azure OpenAI (`AZURE_OPENAI_ENDPOINT`)
10. Google VertexAI (GCP credentials)

The first available provider becomes the default for all agents.

**Provider Detection Flow**

```mermaid
graph TD
    Start["Start OpenCode"] --> CheckCopilot{"GITHUB_TOKEN<br/>set?"}
    CheckCopilot -->|Yes| UseCopilot["Default: GitHub Copilot<br/>copilot-gpt-4o"]
    CheckCopilot -->|No| CheckAnthropic{"ANTHROPIC_API_KEY<br/>set?"}
    CheckAnthropic -->|Yes| UseAnthropic["Default: Claude<br/>claude-4-sonnet"]
    CheckAnthropic -->|No| CheckOpenAI{"OPENAI_API_KEY<br/>set?"}
    CheckOpenAI -->|Yes| UseOpenAI["Default: GPT<br/>gpt-4.1"]
    CheckOpenAI -->|No| CheckOthers["Check other providers<br/>Gemini, Groq, etc."]
    CheckOthers --> SetDefaults["Set model defaults<br/>viper.SetDefault()"]
```

Sources: [internal/config/config.go:254-386](), [internal/config/config.go:428-434]()

## Basic Configuration

Create a configuration file to customize OpenCode's behavior. Start with this minimal example:

### Minimal Configuration Example

Create `~/.opencode.json`:

```json
{
  "providers": {
    "anthropic": {
      "apiKey": "sk-ant-..."
    }
  }
}
```

This configuration will use Claude 4 Sonnet for all agents. For multiple providers:

```json
{
  "providers": {
    "anthropic": {
      "apiKey": "sk-ant-..."
    },
    "openai": {
      "apiKey": "sk-..."
    }
  },
  "agents": {
    "coder": {
      "model": "claude-4-sonnet",
      "maxTokens": 8000
    },
    "task": {
      "model": "gpt-4.1-mini",
      "maxTokens": 4000
    }
  }
}
```

### Agent Types

OpenCode uses specialized agents for different tasks:

| Agent | Purpose | Default Model | Typical maxTokens |
|-------|---------|---------------|-------------------|
| `coder` | Code generation and file editing | Best available model | 5000-8000 |
| `task` | General task execution | Fast model | 4000-5000 |
| `title` | Session title generation | Fast, cheap model | 80 |
| `summarizer` | Conversation summarization | Medium model | 2000-4000 |

**Agent Selection Mapping**

```mermaid
graph LR
    UserRequest["User sends message"] --> DetermineAgent["Determine agent type"]
    DetermineAgent --> AgentCoder{"Is code task?"}
    AgentCoder -->|Yes| CoderAgent["Use agents.coder config<br/>AgentCoder"]
    AgentCoder -->|No| AgentTask["Use agents.task config<br/>AgentTask"]
    
    NewSession["Create new session"] --> TitleAgent["Use agents.title config<br/>AgentTitle<br/>maxTokens: 80"]
    
    CompactSession["Auto-compact at 95%"] --> SummarizerAgent["Use agents.summarizer config<br/>AgentSummarizer"]
```

Sources: [internal/config/config.go:37-44](), [internal/config/config.go:46-51]()

### Common Configuration Options

```json
{
  "data": {
    "directory": ".opencode"
  },
  "autoCompact": true,
  "debug": false,
  "contextPaths": [
    ".cursorrules",
    "opencode.md"
  ],
  "shell": {
    "path": "/bin/zsh",
    "args": ["-l"]
  },
  "tui": {
    "theme": "opencode"
  }
}
```

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `data.directory` | string | Where to store database and logs | `.opencode` |
| `autoCompact` | boolean | Auto-summarize at 95% context | `true` |
| `debug` | boolean | Enable debug logging | `false` |
| `contextPaths` | string[] | Files to include in context | See below |
| `shell.path` | string | Shell for bash tool | `$SHELL` or `/bin/bash` |
| `shell.args` | string[] | Shell arguments | `["-l"]` |
| `tui.theme` | string | Terminal UI theme | `"opencode"` |

Default context paths: `.github/copilot-instructions.md`, `.cursorrules`, `CLAUDE.md`, `opencode.md`, and variants.

Sources: [internal/config/config.go:83-97](), [internal/config/config.go:108-120](), [internal/config/config.go:229-242](), [README.md:140-204]()

## Advanced Configuration

### Language Server Protocol (LSP)

Enable code intelligence by configuring language servers:

```json
{
  "lsp": {
    "go": {
      "command": "gopls",
      "disabled": false
    },
    "typescript": {
      "command": "typescript-language-server",
      "args": ["--stdio"],
      "disabled": false
    },
    "python": {
      "command": "pylsp",
      "disabled": false
    }
  },
  "debugLSP": false
}
```

Language servers must be installed separately. The AI can access diagnostics through the `diagnostics` tool.

Sources: [internal/config/config.go:64-70](), [README.md:580-608]()

### Model Context Protocol (MCP) Servers

Extend OpenCode with external tools via MCP:

```json
{
  "mcpServers": {
    "filesystem": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/allowed/dir"],
      "env": ["PATH=/usr/local/bin:/usr/bin:/bin"]
    },
    "web-api": {
      "type": "sse",
      "url": "https://example.com/mcp",
      "headers": {
        "Authorization": "Bearer token"
      }
    }
  }
}
```

MCP servers can be:
- **stdio**: Communicate via standard input/output
- **sse**: Communicate via Server-Sent Events (HTTP)

Sources: [internal/config/config.go:18-35](), [README.md:529-569]()

### GitHub Copilot Setup

To use GitHub Copilot models:

1. Enable [Copilot chat in your IDE](https://github.com/settings/copilot)
2. Authenticate using one of:
   - VS Code GitHub Copilot extension
   - GitHub CLI: `gh auth login`
   - Neovim copilot plugin
   - Manual token: Set `GITHUB_TOKEN` environment variable

OpenCode automatically detects tokens from:
- `~/.config/github-copilot/hosts.json`
- `~/.config/github-copilot/apps.json`
- `$XDG_CONFIG_HOME/github-copilot/[hosts,apps].json`

Sources: [README.md:609-627](), [internal/config/config.go:933-980]()

### Self-Hosted Models

Use OpenAI-compatible local servers:

```bash
export LOCAL_ENDPOINT=http://localhost:1235/v1
```

Configure model in config file:

```json
{
  "agents": {
    "coder": {
      "model": "local.granite-3.3-2b-instruct@q8_0",
      "maxTokens": 4096
    }
  }
}
```

Sources: [README.md:628-656]()

## Configuration Validation and Troubleshooting

### Validation Process

The configuration system performs comprehensive validation through the `Validate()` function:

```mermaid
graph TB
    subgraph "Validation Steps"
        ValidateAgents["Validate each agent<br/>validateAgent()"]
        CheckModels["Check model exists<br/>models.SupportedModels"]
        CheckProviders["Check provider configured<br/>Provider availability"]
        ValidateTokens["Check maxTokens<br/>Against context window"]
        ValidateReasoning["Check reasoningEffort<br/>For reasoning models"]
        ValidateLSP["Validate LSP configs<br/>Check command existence"]
        ValidateProviderKeys["Check API keys<br/>Mark disabled if missing"]
    end
    
    ValidateAgents --> CheckModels
    CheckModels --> CheckProviders
    CheckProviders --> ValidateTokens
    ValidateTokens --> ValidateReasoning
    ValidateReasoning --> ValidateLSP
    ValidateLSP --> ValidateProviderKeys
```

### Common Configuration Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| Missing API Key | Provider marked as disabled | Set appropriate environment variable |
| Invalid Model ID | Agent falls back to default | Use valid model from schema |
| Excessive MaxTokens | Automatically adjusted | Set within context window limits |
| Invalid Reasoning Effort | Reset to "medium" | Use "low", "medium", or "high" |
| Missing LSP Command | LSP marked as disabled | Install language server or fix path |

### Configuration Updates

The system supports runtime configuration updates through functions like `UpdateAgentModel()` and `UpdateTheme()`, which modify both the in-memory configuration and persist changes to the configuration file.

Sources: [internal/config/config.go:571-603](), [internal/config/config.go:829-865](), [internal/config/config.go:867-880]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/root.go](cmd/root.go)
- [internal/app/app.go](internal/app/app.go)
- [internal/tui/tui.go](internal/tui/tui.go)

</details>



## Purpose and Scope

This document provides a comprehensive overview of OpenCode's system architecture, explaining how the major components interact and how data flows through the system from user input to AI response. It covers the layered design, core components, their relationships, and key architectural patterns.

For detailed information about specific subsystems, see:
- Configuration system details: [Configuration System](#2)
- LLM integration specifics: [LLM Integration](#3)
- TUI implementation: [Terminal UI System](#4)
- Tool execution: [Tool System](#6)

**Sources:** [README.md:428-441](), [internal/tui/tui.go:1-966](), [internal/app/app.go:1-187](), [cmd/root.go:1-310]()

---

## System Layers

OpenCode is organized into six distinct architectural layers, each with clearly defined responsibilities. This layered design promotes separation of concerns and makes the system modular and testable.

### Layer Architecture Diagram

```mermaid
graph TB
    subgraph "Layer 1: Entry Points"
        RootCmd["rootCmd (Cobra Command)<br/>cmd/root.go"]
        Interactive["Interactive Mode<br/>TUI Program"]
        NonInteractive["Non-Interactive Mode<br/>CLI Prompt"]
    end
    
    subgraph "Layer 2: Application Core"
        App["App struct<br/>internal/app/app.go<br/>Service Orchestrator"]
        Config["config.Load()<br/>Configuration System"]
    end
    
    subgraph "Layer 3: User Interface"
        AppModel["appModel struct<br/>internal/tui/tui.go<br/>Bubble Tea Program"]
        ChatPage["page.ChatPage<br/>Message Display + Editor"]
        Dialogs["Dialog Components<br/>Sessions, Commands, Models"]
    end
    
    subgraph "Layer 4: AI Processing"
        CoderAgent["App.CoderAgent<br/>agent.Service<br/>Request Orchestrator"]
        Provider["provider.Provider<br/>LLM API Client"]
        Prompts["prompt.GetAgentPrompt()<br/>System Prompt Builder"]
    end
    
    subgraph "Layer 5: Tool Execution"
        Tools["BaseTool Interface<br/>internal/llm/tools"]
        FileTools["edit, write, view<br/>glob, grep, patch"]
        OtherTools["bash, fetch, agent<br/>sourcegraph, diagnostics"]
    end
    
    subgraph "Layer 6: Data & Integration"
        DB["db.New(conn)<br/>SQLite + SQLC"]
        Services["Sessions, Messages<br/>History, Permissions"]
        LSP["LSPClients map<br/>lsp.Client instances"]
    end
    
    RootCmd --> Interactive
    RootCmd --> NonInteractive
    Interactive --> AppModel
    NonInteractive --> App
    AppModel --> App
    
    App --> Config
    App --> CoderAgent
    App --> Services
    App --> LSP
    
    CoderAgent --> Provider
    CoderAgent --> Prompts
    CoderAgent --> Tools
    CoderAgent --> Services
    
    Tools --> Services
    Tools --> LSP
    
    Services --> DB
```

**Key Characteristics:**
- **Unidirectional Flow**: Dependencies flow downward through layers
- **Clear Boundaries**: Each layer has well-defined interfaces
- **Service-Oriented**: Core functionality exposed through service interfaces
- **Event-Driven**: Cross-layer communication via pubsub for UI updates

**Sources:** [cmd/root.go:24-184](), [internal/app/app.go:25-81](), [internal/tui/tui.go:98-141]()

---

## Core Components

### Entry Point: CLI Command Structure

The application entry point uses the Cobra command framework with support for both interactive and non-interactive modes.

```mermaid
graph LR
    Main["main.go<br/>Execute()"]
    RootCmd["rootCmd<br/>RunE handler"]
    Flags["CLI Flags<br/>debug, cwd, prompt<br/>output-format, quiet"]
    
    ConfigLoad["config.Load()"]
    DBConnect["db.Connect()"]
    AppNew["app.New()"]
    
    TUIMode["tea.NewProgram()<br/>tui.New(app)"]
    NonIntMode["app.RunNonInteractive()"]
    
    Main --> RootCmd
    RootCmd --> Flags
    RootCmd --> ConfigLoad
    ConfigLoad --> DBConnect
    DBConnect --> AppNew
    AppNew --> TUIMode
    AppNew --> NonIntMode
```

The `rootCmd` in [cmd/root.go:24-184]() orchestrates initialization:
1. Parse CLI flags
2. Load configuration via `config.Load()`
3. Connect to database via `db.Connect()`
4. Create `App` instance via `app.New()`
5. Route to interactive (TUI) or non-interactive mode

**Sources:** [cmd/root.go:24-184](), [cmd/root.go:291-309]()

### Application Layer: The App Orchestrator

The `App` struct serves as the central orchestrator, managing all services and coordinating interactions between subsystems.

```mermaid
graph TB
    AppStruct["App struct"]
    
    Sessions["Sessions<br/>session.Service"]
    Messages["Messages<br/>message.Service"]
    History["History<br/>history.Service"]
    Permissions["Permissions<br/>permission.Service"]
    
    CoderAgent["CoderAgent<br/>agent.Service"]
    
    LSPClients["LSPClients<br/>map[string]*lsp.Client"]
    
    Mutexes["clientsMutex<br/>cancelFuncsMutex<br/>watcherWG"]
    
    AppStruct --> Sessions
    AppStruct --> Messages
    AppStruct --> History
    AppStruct --> Permissions
    AppStruct --> CoderAgent
    AppStruct --> LSPClients
    AppStruct --> Mutexes
```

**App Struct Fields** [internal/app/app.go:25-40]():

| Field | Type | Purpose |
|-------|------|---------|
| `Sessions` | `session.Service` | Session lifecycle management |
| `Messages` | `message.Service` | Message persistence and retrieval |
| `History` | `history.Service` | File change tracking |
| `Permissions` | `permission.Service` | Permission request handling |
| `CoderAgent` | `agent.Service` | Main AI agent orchestrator |
| `LSPClients` | `map[string]*lsp.Client` | Language server connections |

**Key Methods:**
- `New()` [internal/app/app.go:42-81]() - Initializes all services and agents
- `RunNonInteractive()` [internal/app/app.go:99-161]() - Handles CLI prompt mode
- `Shutdown()` [internal/app/app.go:163-186]() - Graceful cleanup

**Sources:** [internal/app/app.go:25-187]()

### User Interface Layer: Bubble Tea Architecture

The TUI is built using the Bubble Tea framework, with a central `appModel` that manages pages and dialogs.

```mermaid
graph TB
    AppModel["appModel struct<br/>internal/tui/tui.go"]
    
    Pages["pages map<br/>map[page.PageID]tea.Model"]
    ChatPage["page.ChatPage"]
    LogsPage["page.LogsPage"]
    
    Dialogs["Dialog Components"]
    PermDialog["permissions<br/>dialog.PermissionDialogCmp"]
    HelpDialog["help<br/>dialog.HelpCmp"]
    SessionDialog["sessionDialog<br/>dialog.SessionDialog"]
    CommandDialog["commandDialog<br/>dialog.CommandDialog"]
    ModelDialog["modelDialog<br/>dialog.ModelDialog"]
    
    Status["status<br/>core.StatusCmp"]
    Commands["commands []dialog.Command"]
    
    AppModel --> Pages
    AppModel --> Dialogs
    AppModel --> Status
    AppModel --> Commands
    
    Pages --> ChatPage
    Pages --> LogsPage
    
    Dialogs --> PermDialog
    Dialogs --> HelpDialog
    Dialogs --> SessionDialog
    Dialogs --> CommandDialog
    Dialogs --> ModelDialog
```

**appModel Fields** [internal/tui/tui.go:98-141]():

| Field | Type | Purpose |
|-------|------|---------|
| `pages` | `map[page.PageID]tea.Model` | Page components (Chat, Logs) |
| `currentPage` | `page.PageID` | Active page identifier |
| `app` | `*app.App` | Reference to application services |
| `permissions` | `dialog.PermissionDialogCmp` | Permission approval dialog |
| `sessionDialog` | `dialog.SessionDialog` | Session switcher dialog |
| `commandDialog` | `dialog.CommandDialog` | Command palette |
| `modelDialog` | `dialog.ModelDialog` | Model selector |
| `commands` | `[]dialog.Command` | Registered commands |

**Bubble Tea Methods:**
- `Init()` [internal/tui/tui.go:143-180]() - Initialize components
- `Update()` [internal/tui/tui.go:182-664]() - Handle messages and events
- `View()` [internal/tui/tui.go:702-899]() - Render UI with overlays

**Sources:** [internal/tui/tui.go:98-899]()

---

## Request Processing Flow

This section details the actual function calls and message passing that occurs when processing a user request.

### Interactive Mode Request Flow

```mermaid
sequenceDiagram
    participant User
    participant AppModel as "appModel.Update()"
    participant ChatPage as "chatPage.Update()"
    participant App as "App.CoderAgent"
    participant Agent as "agent.Service.Run()"
    participant Sessions as "session.Service"
    participant Messages as "message.Service"
    participant Provider as "provider.StreamResponse()"
    participant Tools as "tool.Execute()"
    
    User->>AppModel: "Send message (Ctrl+S)"
    AppModel->>ChatPage: "chat.SendMsg"
    ChatPage->>App: "CoderAgent.Run(ctx, sessionID, prompt)"
    
    App->>Sessions: "Get(ctx, sessionID)"
    Sessions-->>App: "session.Session"
    
    App->>Messages: "List(ctx, sessionID)"
    Messages-->>App: "[]message.Message"
    
    App->>Provider: "StreamResponse(ctx, messages, tools)"
    
    loop "Streaming Response"
        Provider-->>App: "ProviderEvent (content delta)"
        App->>Messages: "Update(ctx, messageID, content)"
        App->>AppModel: "pubsub.Event[agent.AgentEvent]"
        AppModel->>ChatPage: "Forward event"
        ChatPage->>User: "Display progress"
    end
    
    Provider-->>App: "ProviderEvent (tool_calls)"
    
    loop "For each tool call"
        App->>Tools: "Execute(ctx, toolName, params)"
        Tools->>AppModel: "pubsub.Event[permission.PermissionRequest]"
        AppModel->>User: "Show permission dialog"
        User->>AppModel: "Approve/Deny"
        Tools-->>App: "ToolResponse"
    end
    
    App->>Messages: "Create(ctx, toolResultMessage)"
    App->>Provider: "StreamResponse(ctx, updatedMessages)"
    Provider-->>App: "Final response"
    App->>Messages: "Update(ctx, finalMessage)"
```

**Key Function Calls:**

1. **Initiation** [internal/tui/tui.go:182-664]()
   - User presses Ctrl+S in editor
   - `appModel.Update()` receives `chat.SendMsg`
   - Forwards to `chatPage.Update()`

2. **Agent Processing** [internal/app/app.go:42-81]()
   - `App.CoderAgent.Run(ctx, sessionID, prompt)` starts processing
   - Agent retrieves session and message history
   - Builds context with system prompt

3. **Streaming Response**
   - Provider sends `ProviderEvent` messages
   - Agent forwards via pubsub to TUI
   - Updates message database in real-time

4. **Tool Execution**
   - Agent requests tool execution
   - Permission service publishes request
   - User approves via dialog
   - Tool executes and returns result

**Sources:** [internal/tui/tui.go:182-664](), [internal/app/app.go:25-81]()

### Non-Interactive Mode Request Flow

```mermaid
sequenceDiagram
    participant CLI as "cmd/root.go RunE"
    participant App as "App.RunNonInteractive()"
    participant Spinner as "format.Spinner"
    participant Sessions as "session.Service.Create()"
    participant Permissions as "permission.Service"
    participant Agent as "CoderAgent.Run()"
    participant Output as "stdout"
    
    CLI->>App: "RunNonInteractive(ctx, prompt, format, quiet)"
    
    alt "not quiet"
        App->>Spinner: "Start()"
    end
    
    App->>Sessions: "Create(ctx, title)"
    Sessions-->>App: "session.Session"
    
    App->>Permissions: "AutoApproveSession(sessionID)"
    
    App->>Agent: "Run(ctx, sessionID, prompt)"
    Agent-->>App: "done channel"
    
    App->>App: "Wait for result"
    Agent-->>App: "AgentResult"
    
    alt "not quiet"
        App->>Spinner: "Stop()"
    end
    
    App->>Output: "format.FormatOutput(content, format)"
    Output-->>CLI: "Exit"
```

**Function Sequence** [internal/app/app.go:99-161]():

1. `RunNonInteractive()` creates session with truncated prompt as title
2. `Permissions.AutoApproveSession()` skips permission dialogs
3. `CoderAgent.Run()` processes request
4. Waits on done channel for completion
5. Formats and prints output to stdout

**Sources:** [internal/app/app.go:99-161](), [cmd/root.go:49-184]()

---

## Event-Driven Communication

OpenCode uses a publish-subscribe pattern for cross-layer communication, particularly for updating the TUI with async events.

### PubSub Architecture

```mermaid
graph TB
    Publishers["Event Publishers"]
    AgentPub["agent.Service.Publish()"]
    SessionPub["session.Service.Publish()"]
    MessagePub["message.Service.Publish()"]
    PermPub["permission.Service.Publish()"]
    LogPub["logging.Publish()"]
    
    PubSubSystem["pubsub.Event[T]<br/>Generic Event System"]
    
    Subscribers["Event Subscribers"]
    
    SetupSubs["setupSubscriptions()<br/>cmd/root.go"]
    SubChannel["chan tea.Msg"]
    
    TUILoop["TUI Message Loop<br/>goroutine"]
    AppModel["appModel.Update()"]
    
    Publishers --> AgentPub
    Publishers --> SessionPub
    Publishers --> MessagePub
    Publishers --> PermPub
    Publishers --> LogPub
    
    AgentPub --> PubSubSystem
    SessionPub --> PubSubSystem
    MessagePub --> PubSubSystem
    PermPub --> PubSubSystem
    LogPub --> PubSubSystem
    
    PubSubSystem --> Subscribers
    
    Subscribers --> SetupSubs
    SetupSubs --> SubChannel
    SubChannel --> TUILoop
    TUILoop --> AppModel
```

**Subscription Setup** [cmd/root.go:249-282]():

The `setupSubscriptions()` function creates subscribers for each service:
- `logging.Subscribe(ctx)` - Log messages
- `app.Sessions.Subscribe(ctx)` - Session updates
- `app.Messages.Subscribe(ctx)` - Message changes
- `app.Permissions.Subscribe(ctx)` - Permission requests
- `app.CoderAgent.Subscribe(ctx)` - Agent events

Each subscription runs in its own goroutine via `setupSubscriber()` [cmd/root.go:209-247](), forwarding events to a central `chan tea.Msg` channel.

**Event Types:**

| Event Type | Payload | Purpose |
|------------|---------|---------|
| `pubsub.Event[agent.AgentEvent]` | Progress, completion, errors | Stream agent processing updates |
| `pubsub.Event[permission.PermissionRequest]` | Tool permission details | Request user approval |
| `pubsub.Event[session.Session]` | Session data | Notify session changes |
| `pubsub.Event[message.Message]` | Message data | Notify message updates |
| `pubsub.Event[logging.LogMessage]` | Log text, level | Display status messages |

**Sources:** [cmd/root.go:209-282](), [internal/tui/tui.go:231-269]()

---

## Initialization Sequence

Understanding the startup sequence helps debug issues and extend functionality.

### Startup Flow Diagram

```mermaid
sequenceDiagram
    participant Main as "main.go"
    participant Root as "rootCmd.Execute()"
    participant Config as "config.Load()"
    participant DB as "db.Connect()"
    participant App as "app.New()"
    participant LSP as "app.initLSPClients()"
    participant Agent as "agent.NewAgent()"
    participant MCP as "initMCPTools()"
    participant TUI as "tea.NewProgram()"
    participant Subs as "setupSubscriptions()"
    
    Main->>Root: "Execute command"
    Root->>Config: "Load(cwd, debug)"
    Config-->>Root: "Configuration merged"
    
    Root->>DB: "Connect() + migrations"
    DB-->>Root: "*sql.DB"
    
    Root->>App: "New(ctx, conn)"
    
    App->>App: "Initialize services"
    Note over App: "session.NewService(q)<br/>message.NewService(q)<br/>history.NewService(q, conn)<br/>permission.NewPermissionService()"
    
    App->>LSP: "Go initLSPClients(ctx)"
    Note over LSP: "Background goroutine"
    
    App->>Agent: "NewAgent(config, sessions, messages, tools)"
    Agent-->>App: "agent.Service"
    
    Root->>MCP: "Go initMCPTools(ctx, app)"
    Note over MCP: "Background goroutine"
    
    Root->>TUI: "tea.NewProgram(tui.New(app))"
    Root->>Subs: "setupSubscriptions(app, ctx)"
    Subs-->>Root: "chan tea.Msg, cleanup func"
    
    Root->>TUI: "program.Run()"
```

**Initialization Phases:**

**Phase 1: Configuration & Database** [cmd/root.go:85-94]()
- Parse CLI flags
- Load hierarchical configuration
- Connect to SQLite database
- Run database migrations

**Phase 2: Service Initialization** [internal/app/app.go:42-54]()
- Create `Queries` from SQLC
- Initialize `session.Service`
- Initialize `message.Service`
- Initialize `history.Service`
- Initialize `permission.Service`

**Phase 3: LSP & Agent Setup** [internal/app/app.go:56-78]()
- Start LSP client initialization in background goroutine
- Create agent with tools using `agent.NewAgent()`
- Agent receives references to all services

**Phase 4: TUI & Event System** [cmd/root.go:119-153]()
- Create Bubble Tea program with `tui.New(app)`
- Setup pubsub subscriptions
- Start message forwarding goroutine
- Run TUI main loop

**Shutdown Sequence** [internal/app/app.go:163-186]():
1. Cancel all goroutines via context
2. Wait for watchers with timeout
3. Shutdown LSP clients gracefully
4. Close database connections

**Sources:** [cmd/root.go:49-184](), [internal/app/app.go:42-186]()

---

## Key Architectural Patterns

### Service Interface Pattern

All major subsystems expose themselves through interfaces, enabling testability and loose coupling.

**Example: agent.Service Interface**
```
type Service interface {
    Run(ctx context.Context, sessionID, prompt string) (<-chan AgentResult, error)
    Cancel()
    Summarize(ctx context.Context, sessionID string) error
    Update(agent AgentType, modelID string) error
    Subscribe(ctx context.Context) <-chan pubsub.Event[AgentEvent]
}
```

Other service interfaces:
- `session.Service` - Session CRUD operations
- `message.Service` - Message persistence
- `history.Service` - File change tracking
- `permission.Service` - Permission management

**Sources:** Services defined in `internal/session`, `internal/message`, `internal/history`, `internal/permission`

### Dependency Injection

The `App` struct acts as a dependency injection container, passing service references to components that need them.

**Example:** [internal/app/app.go:63-73]()
```
app.CoderAgent, err = agent.NewAgent(
    config.AgentCoder,
    app.Sessions,      // Injected
    app.Messages,      // Injected
    agent.CoderAgentTools(
        app.Permissions,  // Injected
        app.Sessions,     // Injected
        app.Messages,     // Injected
        app.History,      // Injected
        app.LSPClients,   // Injected
    ),
)
```

**Sources:** [internal/app/app.go:42-81]()

### Context-Based Cancellation

All long-running operations accept `context.Context` for graceful cancellation and timeout handling.

**Example:** [cmd/root.go:96-106]()
```
ctx, cancel := context.WithCancel(context.Background())
defer cancel()

app, err := app.New(ctx, conn)
// Later, cancel() propagates to all goroutines
```

**Sources:** [cmd/root.go:96-169]()

### Type-Safe Database Queries

The system uses SQLC to generate type-safe database query code from SQL, avoiding runtime SQL string construction.

**Example:** [internal/app/app.go:43-46]()
```
q := db.New(conn)                    // SQLC-generated Queries
sessions := session.NewService(q)     // Uses typed queries
messages := message.NewService(q)     // Uses typed queries
files := history.NewService(q, conn)  // Uses typed queries
```

**Sources:** [internal/app/app.go:42-54](), `internal/db` directory

---

## Component Communication Summary

| From | To | Mechanism | Example |
|------|----|-----------| --------|
| CLI | App | Direct call | `app.New(ctx, conn)` |
| TUI | App | Reference | `appModel.app.CoderAgent.Run()` |
| App | Services | Interface calls | `app.Sessions.Create()` |
| Services | TUI | PubSub events | `pubsub.Event[session.Session]` |
| Agent | Tools | Interface calls | `tool.Execute()` |
| Tools | TUI | PubSub events | `pubsub.Event[permission.PermissionRequest]` |
| LSP | Tools | Direct reference | `app.LSPClients["go"].GetDiagnostics()` |

**Sources:** [cmd/root.go:1-310](), [internal/app/app.go:1-187](), [internal/tui/tui.go:1-966]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/root.go](cmd/root.go)
- [internal/app/app.go](internal/app/app.go)
- [internal/config/config.go](internal/config/config.go)

</details>



The Configuration System manages all application settings for OpenCode, including LLM provider credentials, agent configurations, LSP settings, MCP server definitions, and runtime preferences. It implements a hierarchical configuration merging strategy that combines environment variables, multiple configuration file locations, and intelligent defaults with automatic provider detection. For information about the Agent System that consumes this configuration, see [Agent System](#3.3).

## Configuration Structure

The configuration system is built around several key data structures that organize settings into logical groups.

### Core Configuration Types

The main configuration structure is the `Config` type, which aggregates all configuration domains:

| Field | Type | Purpose |
|-------|------|---------|
| `Data` | `Data` | Storage directory configuration |
| `WorkingDir` | `string` | Current working directory |
| `MCPServers` | `map[string]MCPServer` | MCP server definitions |
| `Providers` | `map[ModelProvider]Provider` | LLM provider credentials |
| `LSP` | `map[string]LSPConfig` | Language server configurations |
| `Agents` | `map[AgentName]Agent` | Agent-specific model settings |
| `Debug` | `bool` | Debug mode flag |
| `DebugLSP` | `bool` | LSP-specific debug flag |
| `ContextPaths` | `[]string` | Project context file paths |
| `TUI` | `TUIConfig` | Terminal UI settings |
| `Shell` | `ShellConfig` | Shell execution settings |
| `AutoCompact` | `bool` | Auto-compaction feature flag |

### Agent Configuration

The `Agent` type defines LLM model selection and token limits for different agent roles:

| Field | Type | Description |
|-------|------|-------------|
| `Model` | `models.ModelID` | Selected model identifier |
| `MaxTokens` | `int64` | Maximum output tokens |
| `ReasoningEffort` | `string` | Reasoning level ("low", "medium", "high") for supported models |

Four agent names are predefined as constants:
- `AgentCoder` - Main coding assistant
- `AgentSummarizer` - Session summarization
- `AgentTask` - Sub-task execution
- `AgentTitle` - Session title generation

### Provider Configuration

The `Provider` type configures individual LLM providers:

| Field | Type | Description |
|-------|------|-------------|
| `APIKey` | `string` | Provider API key or credentials |
| `Disabled` | `bool` | Whether provider is disabled |

Sources: [internal/config/config.go:47-97]()

**Configuration Types Diagram**

```mermaid
classDiagram
    class Config {
        +Data Data
        +string WorkingDir
        +map~string,MCPServer~ MCPServers
        +map~ModelProvider,Provider~ Providers
        +map~string,LSPConfig~ LSP
        +map~AgentName,Agent~ Agents
        +bool Debug
        +bool DebugLSP
        +[]string ContextPaths
        +TUIConfig TUI
        +ShellConfig Shell
        +bool AutoCompact
    }
    
    class Agent {
        +ModelID Model
        +int64 MaxTokens
        +string ReasoningEffort
    }
    
    class Provider {
        +string APIKey
        +bool Disabled
    }
    
    class MCPServer {
        +string Command
        +[]string Env
        +[]string Args
        +MCPType Type
        +string URL
        +map~string,string~ Headers
    }
    
    class LSPConfig {
        +bool Disabled
        +string Command
        +[]string Args
        +any Options
    }
    
    class ShellConfig {
        +string Path
        +[]string Args
    }
    
    class TUIConfig {
        +string Theme
    }
    
    class Data {
        +string Directory
    }
    
    Config --* Agent : "4 predefined agents"
    Config --* Provider : "per provider type"
    Config --* MCPServer : "by server name"
    Config --* LSPConfig : "by language"
    Config --* ShellConfig
    Config --* TUIConfig
    Config --* Data
```

Sources: [internal/config/config.go:28-97]()

## Configuration Loading Flow

The configuration loading process follows a multi-stage pipeline that reads from multiple sources, merges them hierarchically, applies defaults, and validates the result.

### Loading Pipeline

```mermaid
flowchart TD
    Load["Load(workingDir, debug)"] --> CheckCached{"cfg != nil?"}
    CheckCached -->|Yes| ReturnCached["Return cached cfg"]
    CheckCached -->|No| InitStruct["Initialize Config struct<br/>with empty maps"]
    
    InitStruct --> ConfigureViper["configureViper()<br/>Set config paths & env"]
    ConfigureViper --> SetDefaults["setDefaults(debug)<br/>Apply default values"]
    
    SetDefaults --> ReadGlobal["viper.ReadInConfig()<br/>Read global config"]
    ReadGlobal --> MergeLocal["mergeLocalConfig(workingDir)<br/>Merge .opencode.json from cwd"]
    
    MergeLocal --> SetProviderDefaults["setProviderDefaults()<br/>Auto-detect API keys,<br/>set default models"]
    
    SetProviderDefaults --> Unmarshal["viper.Unmarshal(cfg)<br/>Populate Config struct"]
    Unmarshal --> ApplyDefaults["applyDefaultValues()<br/>Set MCP type defaults"]
    
    ApplyDefaults --> ConfigureLogger["Configure slog.Logger<br/>based on Debug flag"]
    ConfigureLogger --> ValidateConfig["Validate()<br/>Validate agents,<br/>providers, LSP"]
    
    ValidateConfig --> OverrideTitle["Override AgentTitle<br/>MaxTokens to 80"]
    OverrideTitle --> ReturnConfig["Return cfg, nil"]
```

Sources: [internal/config/config.go:128-216]()

### Configuration File Locations

The system searches for configuration files in multiple locations, merging them in order of precedence:

1. **Global home directory**: `$HOME/.opencode.json`
2. **XDG config directory**: `$XDG_CONFIG_HOME/opencode/.opencode.json` (or `$HOME/.config/opencode/.opencode.json`)
3. **Local working directory**: `./.opencode.json` (project-specific)

The local configuration file overrides settings from global files, allowing project-specific customization.

**Viper Configuration Setup**

The `configureViper()` function sets up the configuration search paths:

```
SetConfigName(".opencode")
SetConfigType("json")
AddConfigPath("$HOME")
AddConfigPath("$XDG_CONFIG_HOME/opencode")
AddConfigPath("$HOME/.config/opencode")
SetEnvPrefix("OPENCODE")
AutomaticEnv()
```

Sources: [internal/config/config.go:219-227]()

### Local Configuration Merging

The `mergeLocalConfig()` function creates a separate Viper instance to load the local `.opencode.json` file and merges its settings into the global configuration:

```mermaid
flowchart LR
    Global["Global Config<br/>(viper)"] --> Merge["viper.MergeConfigMap()"]
    Local["Local Config<br/>(local viper instance)"] --> Merge
    Merge --> Final["Merged Config"]
```

Sources: [internal/config/config.go:451-461]()

## Default Values and Provider Auto-detection

The configuration system sets intelligent defaults and automatically detects available LLM providers based on environment variables.

### Default Values

The `setDefaults()` function establishes baseline configuration values:

| Setting | Default Value |
|---------|---------------|
| `data.directory` | `.opencode` |
| `contextPaths` | `.cursorrules`, `CLAUDE.md`, `opencode.md`, etc. |
| `tui.theme` | `opencode` |
| `autoCompact` | `true` |
| `shell.path` | `$SHELL` environment variable or `/bin/bash` |
| `shell.args` | `["-l"]` |
| `debug` | Passed from CLI flag |

The default context paths array includes:
- `.github/copilot-instructions.md`
- `.cursorrules`
- `.cursor/rules/`
- `CLAUDE.md`, `CLAUDE.local.md`
- `opencode.md`, `opencode.local.md`
- `OpenCode.md`, `OpenCode.local.md`
- `OPENCODE.md`, `OPENCODE.local.md`

Sources: [internal/config/config.go:108-120](), [internal/config/config.go:230-251]()

### Provider Auto-detection and Default Model Selection

The `setProviderDefaults()` function implements a sophisticated provider detection system that:

1. Scans environment variables for API keys
2. Checks for cloud provider credentials (AWS, GCP)
3. Selects default models based on provider priority

**Provider Detection Priority**

The system checks providers in this order and sets default models for the first available provider:

```mermaid
flowchart TD
    Start["setProviderDefaults()"] --> CheckCopilot{"GitHub Copilot<br/>token found?"}
    CheckCopilot -->|Yes| SetCopilot["Set CopilotGPT4o<br/>for all agents"]
    CheckCopilot -->|No| CheckAnthropic{"ANTHROPIC_API_KEY<br/>set?"}
    
    CheckAnthropic -->|Yes| SetAnthropic["Set Claude4Sonnet<br/>for all agents"]
    CheckAnthropic -->|No| CheckOpenAI{"OPENAI_API_KEY<br/>set?"}
    
    CheckOpenAI -->|Yes| SetOpenAI["Set GPT41/GPT41Mini<br/>for agents"]
    CheckOpenAI -->|No| CheckGemini{"GEMINI_API_KEY<br/>set?"}
    
    CheckGemini -->|Yes| SetGemini["Set Gemini25<br/>for agents"]
    CheckGemini -->|No| CheckGroq{"GROQ_API_KEY<br/>set?"}
    
    CheckGroq -->|Yes| SetGroq["Set QWENQwq<br/>for agents"]
    CheckGroq -->|No| CheckOpenRouter{"OPENROUTER_API_KEY<br/>set?"}
    
    CheckOpenRouter -->|Yes| SetOpenRouter["Set OpenRouter Claude<br/>for agents"]
    CheckOpenRouter -->|No| CheckXAI{"XAI_API_KEY<br/>set?"}
    
    CheckXAI -->|Yes| SetXAI["Set XAI Grok3Beta<br/>for agents"]
    CheckXAI -->|No| CheckBedrock{"hasAWSCredentials()?"}
    
    CheckBedrock -->|Yes| SetBedrock["Set BedrockClaude37Sonnet<br/>for agents"]
    CheckBedrock -->|No| CheckAzure{"AZURE_OPENAI_ENDPOINT<br/>set?"}
    
    CheckAzure -->|Yes| SetAzure["Set AzureGPT41<br/>for agents"]
    CheckAzure -->|No| CheckVertexAI{"hasVertexAICredentials()?"}
    
    CheckVertexAI -->|Yes| SetVertexAI["Set VertexAIGemini25<br/>for agents"]
    CheckVertexAI -->|No| NoDefaults["No default models set"]
    
    SetCopilot --> Done["Done"]
    SetAnthropic --> Done
    SetOpenAI --> Done
    SetGemini --> Done
    SetGroq --> Done
    SetOpenRouter --> Done
    SetXAI --> Done
    SetBedrock --> Done
    SetAzure --> Done
    SetVertexAI --> Done
    NoDefaults --> Done
```

Sources: [internal/config/config.go:255-387]()

### Environment Variable Detection

| Environment Variable | Provider | Detection Function |
|---------------------|----------|-------------------|
| `ANTHROPIC_API_KEY` | Anthropic | Direct environment check |
| `OPENAI_API_KEY` | OpenAI | Direct environment check |
| `GEMINI_API_KEY` | Google Gemini | Direct environment check |
| `GROQ_API_KEY` | Groq | Direct environment check |
| `OPENROUTER_API_KEY` | OpenRouter | Direct environment check |
| `XAI_API_KEY` | xAI | Direct environment check |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI | Direct environment check |
| `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` | AWS Bedrock | `hasAWSCredentials()` |
| `VERTEXAI_PROJECT`, `VERTEXAI_LOCATION` | Google Cloud VertexAI | `hasVertexAICredentials()` |
| `GITHUB_TOKEN` or copilot config files | GitHub Copilot | `LoadGitHubToken()` |

The `hasAWSCredentials()` function checks for AWS credentials through multiple methods:
- Explicit access keys (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`)
- AWS profile (`AWS_PROFILE`, `AWS_DEFAULT_PROFILE`)
- AWS region (`AWS_REGION`, `AWS_DEFAULT_REGION`)
- EC2 instance profile (`AWS_CONTAINER_CREDENTIALS_RELATIVE_URI`)

The `hasVertexAICredentials()` function checks for:
- Explicit VertexAI parameters (`VERTEXAI_PROJECT`, `VERTEXAI_LOCATION`)
- Google Cloud project and region (`GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_REGION`)

Sources: [internal/config/config.go:258-387](), [internal/config/config.go:390-426]()

### GitHub Copilot Token Loading

The `LoadGitHubToken()` function searches multiple locations for GitHub Copilot authentication:

1. `GITHUB_TOKEN` environment variable
2. `~/.config/github-copilot/hosts.json` (or `$XDG_CONFIG_HOME/github-copilot/hosts.json`)
3. `~/.config/github-copilot/apps.json`

It parses the JSON files to extract `oauth_token` from entries containing `github.com`.

Sources: [internal/config/config.go:933-980]()

## Validation System

The validation system ensures that all configuration settings are valid and consistent before the application starts.

### Validation Pipeline

```mermaid
flowchart TD
    Validate["Validate()"] --> CheckCfg{"cfg == nil?"}
    CheckCfg -->|Yes| Error["Return error"]
    CheckCfg -->|No| ValidateAgents["Validate each agent<br/>in cfg.Agents"]
    
    ValidateAgents --> ValidateLoop["For each agent, call<br/>validateAgent()"]
    ValidateLoop --> ValidateProviders["Validate providers<br/>Check APIKey presence"]
    ValidateProviders --> ValidateLSP["Validate LSP configs<br/>Check Command presence"]
    ValidateLSP --> Success["Return nil"]
```

Sources: [internal/config/config.go:609-641]()

### Agent Validation

The `validateAgent()` function performs comprehensive validation for each agent configuration:

**Agent Validation Flow**

```mermaid
flowchart TD
    Start["validateAgent(cfg, name, agent)"] --> CheckModel{"Model exists in<br/>SupportedModels?"}
    CheckModel -->|No| WarnModel["Log warning"] --> SetDefault1["setDefaultModelForAgent()"]
    CheckModel -->|Yes| CheckProvider{"Provider configured<br/>in cfg.Providers?"}
    
    CheckProvider -->|No| CheckEnv{"API key in<br/>environment?"}
    CheckEnv -->|Yes| AddProvider["Add provider with<br/>env API key"]
    CheckEnv -->|No| WarnProvider["Log warning"] --> SetDefault2["setDefaultModelForAgent()"]
    
    CheckProvider -->|Yes| CheckDisabled{"Provider disabled<br/>or no API key?"}
    CheckDisabled -->|Yes| WarnDisabled["Log warning"] --> SetDefault3["setDefaultModelForAgent()"]
    CheckDisabled -->|No| ValidateTokens["Validate MaxTokens"]
    
    AddProvider --> ValidateTokens
    SetDefault1 --> ValidateTokens
    SetDefault2 --> ValidateTokens
    SetDefault3 --> ValidateTokens
    
    ValidateTokens --> CheckMaxTokens{"MaxTokens <= 0?"}
    CheckMaxTokens -->|Yes| SetDefaultTokens["Set to DefaultMaxTokens<br/>or 4096"]
    CheckMaxTokens -->|No| CheckContextWindow{"MaxTokens ><br/>ContextWindow/2?"}
    
    CheckContextWindow -->|Yes| AdjustTokens["Set MaxTokens to<br/>ContextWindow/2"]
    CheckContextWindow -->|No| ValidateReasoning["Validate ReasoningEffort"]
    SetDefaultTokens --> ValidateReasoning
    AdjustTokens --> ValidateReasoning
    
    ValidateReasoning --> CheckCanReason{"model.CanReason &&<br/>provider supports it?"}
    CheckCanReason -->|Yes| CheckEffort{"ReasoningEffort<br/>empty?"}
    CheckEffort -->|Yes| SetMedium["Set to 'medium'"]
    CheckEffort -->|No| ValidateEffort{"Valid effort value?"}
    ValidateEffort -->|No| SetMediumFix["Set to 'medium'"]
    ValidateEffort -->|Yes| Done["Return nil"]
    
    CheckCanReason -->|No| CheckHasEffort{"ReasoningEffort<br/>set?"}
    CheckHasEffort -->|Yes| ClearEffort["Clear ReasoningEffort"]
    CheckHasEffort -->|No| Done
    
    SetMedium --> Done
    SetMediumFix --> Done
    ClearEffort --> Done
```

Sources: [internal/config/config.go:475-606]()

### Validation Rules

| Validation Type | Rule | Action on Failure |
|----------------|------|-------------------|
| Model Existence | Model ID must exist in `models.SupportedModels` | Set default model for agent |
| Provider Configuration | Provider must be configured with API key | Attempt to use environment variable or set default |
| Provider Status | Provider must not be disabled | Set default model from available providers |
| Max Tokens | Must be > 0 | Set to `model.DefaultMaxTokens` or 4096 |
| Context Window | Must be ≤ `model.ContextWindow / 2` | Adjust to half context window |
| Reasoning Effort | Must be "low", "medium", or "high" for reasoning models | Set to "medium" |
| LSP Command | Must be specified if not disabled | Mark as disabled |

Sources: [internal/config/config.go:475-641]()

### Provider Validation

After agent validation, the system validates provider configurations:

```mermaid
flowchart TD
    Start["Validate providers"] --> Loop["For each provider in cfg.Providers"]
    Loop --> Check{"APIKey empty &&<br/>!Disabled?"}
    Check -->|Yes| Disable["Log warning<br/>Set Disabled = true"]
    Check -->|No| Next["Next provider"]
    Disable --> Next
    Next --> Done["Done"]
```

Sources: [internal/config/config.go:622-629]()

## Runtime Configuration Updates

The configuration system supports runtime updates for certain settings, allowing changes without restarting the application.

### Updatable Configuration

Two configuration domains support runtime updates:

1. **Agent Model Selection** - `UpdateAgentModel()`
2. **Theme Selection** - `UpdateTheme()`

### Update Agent Model

The `UpdateAgentModel()` function allows switching an agent's model at runtime:

```mermaid
flowchart TD
    Start["UpdateAgentModel(agentName, modelID)"] --> CheckCfg{"cfg == nil?"}
    CheckCfg -->|Yes| Panic["panic"]
    CheckCfg -->|No| SaveExisting["Save existing agent config"]
    
    SaveExisting --> CheckModel{"Model in<br/>SupportedModels?"}
    CheckModel -->|No| Error["Return error:<br/>model not supported"]
    CheckModel -->|Yes| GetMaxTokens["Get MaxTokens from<br/>model.DefaultMaxTokens<br/>or existing config"]
    
    GetMaxTokens --> CreateNew["Create new Agent config<br/>with modelID, MaxTokens,<br/>existing ReasoningEffort"]
    CreateNew --> UpdateMem["Update cfg.Agents[agentName]"]
    
    UpdateMem --> Validate["validateAgent(cfg, agentName, newAgentCfg)"]
    Validate --> CheckValid{"Validation<br/>passed?"}
    CheckValid -->|No| Revert["Revert to existing config"] --> ReturnError["Return error"]
    CheckValid -->|Yes| UpdateFile["updateCfgFile()<br/>Write to disk"]
    
    UpdateFile --> CheckWrite{"Write<br/>successful?"}
    CheckWrite -->|No| ReturnError2["Return error"]
    CheckWrite -->|Yes| Success["Return nil"]
```

The update process:
1. Validates that the new model exists
2. Creates a new agent configuration with appropriate max tokens
3. Validates the new configuration
4. If valid, writes to the config file on disk
5. If validation fails, reverts the in-memory configuration

Sources: [internal/config/config.go:879-915]()

### Update Theme

The `UpdateTheme()` function changes the TUI theme:

```mermaid
flowchart TD
    Start["UpdateTheme(themeName)"] --> CheckCfg{"cfg == nil?"}
    CheckCfg -->|Yes| Error["Return error"]
    CheckCfg -->|No| UpdateMem["cfg.TUI.Theme = themeName"]
    
    UpdateMem --> UpdateFile["updateCfgFile()<br/>Update tui.theme"]
    UpdateFile --> CheckWrite{"Write<br/>successful?"}
    CheckWrite -->|No| ReturnError["Return error"]
    CheckWrite -->|Yes| Success["Return nil"]
```

Sources: [internal/config/config.go:918-930]()

### Configuration File Update Mechanism

The `updateCfgFile()` function provides a safe way to update the configuration file:

1. Determines the config file path (uses `viper.ConfigFileUsed()` or creates `~/.opencode.json`)
2. Reads the existing file content
3. Parses JSON into a `Config` struct
4. Applies the update function provided by the caller
5. Marshals back to JSON with indentation
6. Writes to disk with 0644 permissions

This approach ensures that:
- Only the specified fields are updated
- Other user configuration is preserved
- The file format remains valid JSON
- Default values are not unnecessarily written

Sources: [internal/config/config.go:819-863]()

## Environment Variables

The configuration system supports extensive environment variable integration for sensitive data and runtime configuration.

### Supported Environment Variables

| Variable | Purpose | Used By |
|----------|---------|---------|
| `ANTHROPIC_API_KEY` | Anthropic API authentication | Provider auto-detection, `setProviderDefaults()` |
| `OPENAI_API_KEY` | OpenAI API authentication | Provider auto-detection, `setProviderDefaults()` |
| `GEMINI_API_KEY` | Google Gemini API authentication | Provider auto-detection, `setProviderDefaults()` |
| `GROQ_API_KEY` | Groq API authentication | Provider auto-detection, `setProviderDefaults()` |
| `OPENROUTER_API_KEY` | OpenRouter API authentication | Provider auto-detection, `setProviderDefaults()` |
| `XAI_API_KEY` | xAI API authentication | Provider auto-detection, `setProviderDefaults()` |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI endpoint URL | Azure provider detection |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI API key | Azure provider configuration |
| `AZURE_OPENAI_API_VERSION` | Azure OpenAI API version | Azure provider configuration |
| `AWS_ACCESS_KEY_ID` | AWS access key | Bedrock provider detection |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key | Bedrock provider detection |
| `AWS_REGION` | AWS region | Bedrock provider detection |
| `AWS_PROFILE` | AWS profile name | Bedrock provider detection |
| `VERTEXAI_PROJECT` | Google Cloud project | VertexAI provider detection |
| `VERTEXAI_LOCATION` | Google Cloud location | VertexAI provider detection |
| `GITHUB_TOKEN` | GitHub authentication token | Copilot provider detection |
| `SHELL` | Default shell path | Shell configuration |
| `XDG_CONFIG_HOME` | XDG config directory | Config file location |
| `OPENCODE_DEV_DEBUG` | Development debug mode | Special debug file logging |
| `LOCAL_ENDPOINT` | Self-hosted model endpoint | Local provider configuration |

Sources: [internal/config/config.go:258-387](), [README.md:101-122]()

### Environment Variable Priority

Environment variables are processed at multiple stages with different priorities:

1. **Viper Auto Environment** - `viper.AutomaticEnv()` with `OPENCODE_` prefix enables automatic environment variable binding
2. **Provider Defaults** - `setProviderDefaults()` explicitly checks environment variables to set defaults
3. **Validation** - `validateAgent()` uses `getProviderAPIKey()` to check environment variables if provider is not configured

The provider API key resolution follows this priority:
1. Configuration file value (if present and non-empty)
2. Viper default from environment (set by `setProviderDefaults()`)
3. Direct environment check during validation (fallback)

Sources: [internal/config/config.go:219-227](), [internal/config/config.go:255-387](), [internal/config/config.go:644-668]()

## Integration with Application Initialization

The configuration system is tightly integrated with the application startup sequence.

### Configuration Usage in Application

```mermaid
flowchart TD
    Main["cmd/root.go Execute()"] --> ParseFlags["Parse CLI flags<br/>-d, -c, -p, -f, -q"]
    ParseFlags --> LoadConfig["config.Load(cwd, debug)"]
    
    LoadConfig --> ConnectDB["db.Connect()"]
    ConnectDB --> CreateApp["app.New(ctx, conn)"]
    
    CreateApp --> InitTheme["app.initTheme()<br/>Use cfg.TUI.Theme"]
    InitTheme --> InitLSP["app.initLSPClients()<br/>Use cfg.LSP"]
    InitLSP --> CreateAgent["agent.NewAgent()<br/>Use cfg.Agents[AgentCoder]"]
    
    CreateAgent --> CheckMode{"Mode?"}
    CheckMode -->|Non-Interactive| NonInt["app.RunNonInteractive()<br/>Auto-approve permissions"]
    CheckMode -->|Interactive| Interactive["Setup TUI<br/>Initialize subscriptions"]
    
    NonInt --> Run["Run agent"]
    Interactive --> Run
```

Sources: [cmd/root.go:49-183]()

### Configuration Access Patterns

The application accesses configuration through two primary patterns:

**Global Configuration Access**

The `Get()` function returns the global configuration instance:

```
cfg := config.Get()
// Access configuration fields
dataDir := cfg.Data.Directory
theme := cfg.TUI.Theme
```

**Working Directory Access**

The `WorkingDirectory()` function provides quick access to the working directory:

```
wd := config.WorkingDirectory()
```

This function panics if configuration is not loaded, enforcing that configuration must be initialized before use.

Sources: [internal/config/config.go:867-877]()

### Configuration in Service Initialization

Services use configuration during initialization:

| Service | Configuration Used |
|---------|-------------------|
| `app.New()` | Creates services, initializes theme from `cfg.TUI.Theme` |
| `app.initLSPClients()` | Iterates `cfg.LSP` to initialize language servers |
| `agent.NewAgent()` | Uses `cfg.Agents[agentName]` for model and token configuration |
| `db.Connect()` | Uses `cfg.Data.Directory` for database location |
| `theme.SetTheme()` | Uses `cfg.TUI.Theme` |

Sources: [internal/app/app.go:42-97](), [cmd/root.go:85-114]()

## Configuration Schema

The complete configuration schema in JSON format:

```json
{
  "data": {
    "directory": ".opencode"
  },
  "providers": {
    "openai": {
      "apiKey": "sk-...",
      "disabled": false
    },
    "anthropic": {
      "apiKey": "sk-ant-...",
      "disabled": false
    },
    "gemini": {
      "apiKey": "...",
      "disabled": false
    }
  },
  "agents": {
    "coder": {
      "model": "claude-4-sonnet",
      "maxTokens": 8192,
      "reasoningEffort": "medium"
    },
    "task": {
      "model": "gpt-4.1-mini",
      "maxTokens": 4096
    },
    "title": {
      "model": "gpt-4.1-mini",
      "maxTokens": 80
    },
    "summarizer": {
      "model": "claude-4-sonnet",
      "maxTokens": 8192
    }
  },
  "mcpServers": {
    "filesystem": {
      "type": "stdio",
      "command": "/path/to/mcp-server",
      "args": [],
      "env": []
    },
    "web-service": {
      "type": "sse",
      "url": "https://example.com/mcp",
      "headers": {
        "Authorization": "Bearer token"
      }
    }
  },
  "lsp": {
    "go": {
      "disabled": false,
      "command": "gopls",
      "args": [],
      "options": {}
    },
    "typescript": {
      "disabled": false,
      "command": "typescript-language-server",
      "args": ["--stdio"]
    }
  },
  "shell": {
    "path": "/bin/bash",
    "args": ["-l"]
  },
  "tui": {
    "theme": "opencode"
  },
  "contextPaths": [
    ".cursorrules",
    "CLAUDE.md",
    "opencode.md"
  ],
  "debug": false,
  "debugLSP": false,
  "autoCompact": true
}
```

Sources: [README.md:141-204](), [internal/config/config.go:84-97]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/llm/agent/agent.go](internal/llm/agent/agent.go)
- [internal/llm/models/models.go](internal/llm/models/models.go)
- [internal/llm/provider/provider.go](internal/llm/provider/provider.go)

</details>



## Purpose and Scope

This document describes how OpenCode integrates with Large Language Models through a unified abstraction layer. The LLM integration system provides a common interface for interacting with multiple AI providers (Anthropic, OpenAI, Gemini, AWS Bedrock, etc.) while handling provider-specific message conversion, streaming responses, error handling, and rate limiting.

For details on specific provider implementations, see [LLM Providers](#3.2). For information on how the agent orchestrates LLM interactions with tools, see [Agent System](#3.3). For model selection and registry details, see [Model Registry](#3.1). For prompt construction, see [Prompt Generation](#3.4).

**Sources:** [internal/llm/provider/provider.go:1-248](), [internal/llm/agent/agent.go:1-759](), [README.md:428-441]()

## Provider Abstraction Layer

The system abstracts all LLM providers behind a unified `Provider` interface defined in [internal/llm/provider/provider.go:53-59](). This interface specifies three core methods that all providers must implement:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `SendMessages` | Synchronous request/response | `*ProviderResponse, error` |
| `StreamResponse` | Asynchronous streaming responses | `<-chan ProviderEvent` |
| `Model` | Get current model metadata | `models.Model` |

The `Provider` interface enables the application to switch between different LLM providers without changing business logic. The factory pattern is used to instantiate providers based on configuration.

**Sources:** [internal/llm/provider/provider.go:53-59](), [internal/llm/provider/provider.go:86-168]()

### Provider Factory

The `NewProvider` factory function instantiates the appropriate provider implementation based on the `ModelProvider` type:

```mermaid
flowchart TD
    NewProvider["NewProvider(providerName, opts...)"]
    CheckProvider{"Switch on<br/>providerName"}
    
    Copilot["baseProvider[CopilotClient]"]
    Anthropic["baseProvider[AnthropicClient]"]
    OpenAI["baseProvider[OpenAIClient]"]
    Gemini["baseProvider[GeminiClient]"]
    Bedrock["baseProvider[BedrockClient]"]
    GROQ["baseProvider[OpenAIClient]<br/>(with GROQ URL)"]
    Azure["baseProvider[AzureClient]"]
    VertexAI["baseProvider[VertexAIClient]"]
    OpenRouter["baseProvider[OpenAIClient]<br/>(with OpenRouter URL)"]
    XAI["baseProvider[OpenAIClient]<br/>(with XAI URL)"]
    Local["baseProvider[OpenAIClient]<br/>(with LOCAL_ENDPOINT)"]
    
    NewProvider --> CheckProvider
    CheckProvider -->|ProviderCopilot| Copilot
    CheckProvider -->|ProviderAnthropic| Anthropic
    CheckProvider -->|ProviderOpenAI| OpenAI
    CheckProvider -->|ProviderGemini| Gemini
    CheckProvider -->|ProviderBedrock| Bedrock
    CheckProvider -->|ProviderGROQ| GROQ
    CheckProvider -->|ProviderAzure| Azure
    CheckProvider -->|ProviderVertexAI| VertexAI
    CheckProvider -->|ProviderOpenRouter| OpenRouter
    CheckProvider -->|ProviderXAI| XAI
    CheckProvider -->|ProviderLocal| Local
```

The factory supports provider reuse through base URL configuration. For example, GROQ, OpenRouter, XAI, and local providers all use the `OpenAIClient` implementation with different base URLs configured through `WithOpenAIBaseURL` option.

**Sources:** [internal/llm/provider/provider.go:86-168]()

### Provider Client Options

Provider instantiation uses the functional options pattern. The `ProviderClientOption` type allows flexible configuration:

| Option | Purpose | Usage |
|--------|---------|-------|
| `WithAPIKey` | Set authentication key | All providers |
| `WithModel` | Set model metadata | All providers |
| `WithMaxTokens` | Set output token limit | All providers |
| `WithSystemMessage` | Set system prompt | All providers |
| `WithAnthropicOptions` | Provider-specific options | Anthropic only |
| `WithOpenAIOptions` | Provider-specific options | OpenAI, GROQ, etc. |
| `WithGeminiOptions` | Provider-specific options | Gemini, VertexAI |
| `WithBedrockOptions` | Provider-specific options | Bedrock only |
| `WithCopilotOptions` | Provider-specific options | Copilot only |

The `providerClientOptions` struct aggregates all configuration, and provider implementations extract their relevant options during initialization.

**Sources:** [internal/llm/provider/provider.go:61-72](), [internal/llm/provider/provider.go:195-247]()

## Agent-Provider Integration

The agent system creates and manages provider instances through the `createAgentProvider` function. This function performs configuration-driven provider instantiation:

```mermaid
sequenceDiagram
    participant Agent as agent.NewAgent
    participant Create as createAgentProvider
    participant Config as config.Get
    participant Models as SupportedModels
    participant Factory as provider.NewProvider
    participant Prompt as prompt.GetAgentPrompt
    
    Agent->>Create: createAgentProvider(agentName)
    Create->>Config: Get agent config
    Config-->>Create: AgentConfig{Model, MaxTokens}
    
    Create->>Models: Lookup model by ID
    Models-->>Create: Model metadata
    
    Create->>Config: Get provider config
    Config-->>Create: ProviderConfig{APIKey, Disabled}
    
    Create->>Create: Validate provider enabled
    
    Create->>Prompt: GetAgentPrompt(agentName, provider)
    Prompt-->>Create: System message
    
    Create->>Factory: NewProvider(provider, opts...)
    Note over Create,Factory: opts include: APIKey, Model,<br/>MaxTokens, SystemMessage,<br/>ReasoningEffort, etc.
    
    Factory-->>Create: Provider instance
    Create-->>Agent: Provider
```

The function performs several validation steps:
1. Retrieves agent configuration from config file
2. Looks up model metadata in `SupportedModels` registry
3. Retrieves provider configuration (API key, enabled status)
4. Validates provider is enabled
5. Generates appropriate system prompt for the agent
6. Builds provider options including reasoning parameters
7. Instantiates provider through factory

**Sources:** [internal/llm/agent/agent.go:706-758](), [internal/llm/agent/agent.go:73-111]()

## Message Flow

### Request Processing

The agent invokes the provider through the `StreamResponse` method, which returns a channel of `ProviderEvent` structs. The agent processes these events to build the assistant's response incrementally:

```mermaid
flowchart LR
    Agent["agent.streamAndHandleEvents"]
    Provider["provider.StreamResponse"]
    EventChan["<-chan ProviderEvent"]
    Process["agent.processEvent"]
    Database["message.Service.Update"]
    
    Agent -->|"messages, tools"| Provider
    Provider -->|"returns"| EventChan
    EventChan -->|"for event := range"| Process
    Process -->|"update message"| Database
```

The `ProviderEvent` struct carries different types of events during streaming:

| Event Type | Purpose | Content Fields |
|------------|---------|----------------|
| `EventContentDelta` | Text content chunk | `Content` |
| `EventThinkingDelta` | Reasoning content chunk | `Thinking` |
| `EventToolUseStart` | Tool call initiated | `ToolCall.ID, Name` |
| `EventToolUseDelta` | Tool input chunk | `ToolCall.Input` |
| `EventToolUseStop` | Tool call complete | `ToolCall.ID` |
| `EventComplete` | Response finished | `Response` |
| `EventError` | Error occurred | `Error` |

**Sources:** [internal/llm/provider/provider.go:13-28](), [internal/llm/provider/provider.go:44-52](), [internal/llm/agent/agent.go:322-438]()

### Message Conversion

Each provider implementation handles conversion between OpenCode's internal message format and the provider's API format. The internal format uses `message.Message` with `message.ContentPart` types:

```mermaid
graph TB
    subgraph "Internal Format"
        Message["message.Message"]
        Role["Role: user/assistant/tool"]
        Parts["[]ContentPart"]
        
        TextContent["TextContent{Text}"]
        BinaryContent["BinaryContent{Data, MIMEType}"]
        ToolCall["ToolCall{ID, Name, Input}"]
        ToolResult["ToolResult{ToolCallID, Content}"]
        Finish["Finish{Reason, Time}"]
    end
    
    subgraph "Provider-Specific Format"
        AnthropicMsg["Anthropic Messages API"]
        OpenAIMsg["OpenAI Chat Completions"]
        GeminiMsg["Gemini GenerateContent"]
        BedrockMsg["Bedrock Converse API"]
    end
    
    Message --> Role
    Message --> Parts
    Parts --> TextContent
    Parts --> BinaryContent
    Parts --> ToolCall
    Parts --> ToolResult
    Parts --> Finish
    
    Message -.->|"convertMessages"| AnthropicMsg
    Message -.->|"convertMessages"| OpenAIMsg
    Message -.->|"convertMessages"| GeminiMsg
    Message -.->|"convertMessages"| BedrockMsg
```

The `baseProvider` type cleans messages before sending by removing empty messages through the `cleanMessages` method. Provider-specific clients then convert the cleaned messages to their API format.

**Sources:** [internal/llm/provider/provider.go:170-179](), [internal/llm/provider/provider.go:181-193]()

## Streaming Event Processing

The agent processes streaming events in a loop, updating the assistant message incrementally and persisting changes to the database. The event processing flow handles different event types:

```mermaid
stateDiagram-v2
    [*] --> ProcessEvent
    
    ProcessEvent --> ThinkingDelta: EventThinkingDelta
    ProcessEvent --> ContentDelta: EventContentDelta
    ProcessEvent --> ToolUseStart: EventToolUseStart
    ProcessEvent --> ToolUseStop: EventToolUseStop
    ProcessEvent --> Complete: EventComplete
    ProcessEvent --> Error: EventError
    
    ThinkingDelta --> UpdateMessage: AppendReasoningContent
    ContentDelta --> UpdateMessage: AppendContent
    ToolUseStart --> UpdateMessage: AddToolCall
    ToolUseStop --> UpdateMessage: FinishToolCall
    Complete --> TrackUsage: SetToolCalls,<br/>AddFinish
    Error --> HandleError
    
    UpdateMessage --> ProcessEvent
    TrackUsage --> [*]
    HandleError --> [*]
```

Key aspects of event processing:

1. **Content Streaming**: Text and reasoning content are appended incrementally through `AppendContent` and `AppendReasoningContent` methods
2. **Tool Call Tracking**: Tool calls are added as they start and marked complete when finished
3. **Database Updates**: After each significant event, the message is persisted through `messages.Update`
4. **Usage Tracking**: When complete, token usage is tracked and session cost is updated
5. **Error Handling**: Errors cancel processing and mark the message as canceled

**Sources:** [internal/llm/agent/agent.go:445-492]()

## Provider Response Structure

The `ProviderResponse` struct aggregates the final response from a provider:

| Field | Type | Purpose |
|-------|------|---------|
| `Content` | `string` | Final text content |
| `ToolCalls` | `[]message.ToolCall` | Tool invocations requested |
| `Usage` | `TokenUsage` | Token consumption metrics |
| `FinishReason` | `message.FinishReason` | Why generation stopped |

Token usage tracks four categories:
- `InputTokens`: Regular input tokens
- `OutputTokens`: Generated output tokens  
- `CacheCreationTokens`: Tokens written to prompt cache
- `CacheReadTokens`: Tokens read from prompt cache

This granular tracking enables accurate cost calculation for providers that support prompt caching (Anthropic, Gemini).

**Sources:** [internal/llm/provider/provider.go:30-42](), [internal/llm/agent/agent.go:494-514]()

## Error Handling and Retries

The provider layer implements exponential backoff for retries. The constant `maxRetries = 8` defines the retry limit. Provider implementations handle:

1. **Rate Limiting**: Exponential backoff for 429 status codes
2. **Network Errors**: Retry transient network failures
3. **Timeout Handling**: Respect context cancellation
4. **API Errors**: Surface non-retryable errors immediately

Context cancellation is checked throughout the streaming loop:

```go
select {
case <-ctx.Done():
    return ctx.Err()
default:
    // Continue processing
}
```

When a request is canceled, the agent marks the message with `FinishReasonCanceled` and returns `ErrRequestCancelled`.

**Sources:** [internal/llm/provider/provider.go:15](), [internal/llm/agent/agent.go:278-283](), [internal/llm/agent/agent.go:344-347]()

## Provider Instance Management

The agent maintains provider instances for different purposes:

```mermaid
graph TB
    AgentStruct["agent struct"]
    
    MainProvider["provider: Provider<br/>(main agent provider)"]
    TitleProvider["titleProvider: Provider<br/>(title generation)"]
    SummarizeProvider["summarizeProvider: Provider<br/>(session summarization)"]
    
    AgentStruct --> MainProvider
    AgentStruct --> TitleProvider
    AgentStruct --> SummarizeProvider
    
    MainProvider -.->|"Run, processGeneration"| AgentRun["Main conversation loop"]
    TitleProvider -.->|"generateTitle"| TitleGen["Session title generation"]
    SummarizeProvider -.->|"Summarize"| Summarize["Auto-compact at 95% context"]
```

Each provider is configured for its specific role:
- **Main Provider**: Configured with full tool access, uses configured model
- **Title Provider**: Uses `AgentTitle` configuration, no tools, short max tokens
- **Summarize Provider**: Uses `AgentSummarizer` configuration, no tools

The `Update` method allows runtime model switching for the main provider after validating no requests are active.

**Sources:** [internal/llm/agent/agent.go:59-71](), [internal/llm/agent/agent.go:73-111](), [internal/llm/agent/agent.go:516-533]()

## Synchronous vs Streaming Requests

The `Provider` interface supports both synchronous and streaming patterns:

### Synchronous: `SendMessages`

Used for title generation and summarization where tool execution is not needed:

```go
response, err := provider.SendMessages(ctx, messages, tools)
// Returns complete ProviderResponse with content, usage, etc.
```

### Streaming: `StreamResponse`  

Used for main agent interactions where real-time updates and tool execution are required:

```go
eventChan := provider.StreamResponse(ctx, messages, tools)
for event := range eventChan {
    // Process events incrementally
}
```

The streaming approach enables:
- Real-time UI updates as content arrives
- Progressive tool execution during generation
- Early cancellation without waiting for full response
- Reduced perceived latency for long responses

**Sources:** [internal/llm/provider/provider.go:53-59](), [internal/llm/agent/agent.go:154-189](), [internal/llm/agent/agent.go:609-613]()

---

# Page: Model Registry

# Model Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/config/config.go](internal/config/config.go)
- [internal/llm/models/models.go](internal/llm/models/models.go)

</details>



## Purpose and Scope

The Model Registry is a centralized system that maintains metadata for all supported Large Language Models (LLMs) across multiple providers. It defines model capabilities (reasoning, attachments), cost structures, context windows, and API-specific identifiers. This registry serves as the single source of truth for model information throughout the application, enabling provider-agnostic model selection, usage tracking, and validation.

For information about how these models are used by LLM providers, see [LLM Providers](#3.2). For information about how models are selected and configured for agents, see [Configuration System](#2).

**Sources:** [internal/llm/models/models.go:1-99]()

---

## Core Data Types

The Model Registry defines two fundamental types that serve as keys and identifiers throughout the system:

### Type Definitions

```go
type ModelID string       // Unique identifier for each model
type ModelProvider string // Provider namespace (anthropic, openai, gemini, etc.)
```

**Sources:** [internal/llm/models/models.go:5-8]()

### ModelID Examples

Model IDs follow a hierarchical naming convention: `[provider-prefix].[model-name]`

| ModelID | Provider | Purpose |
|---------|----------|---------|
| `claude-3.7-sonnet` | Anthropic | General coding tasks |
| `gpt-4.1` | OpenAI | Advanced reasoning |
| `gemini-2.5` | Google Gemini | Multimodal tasks |
| `bedrock.claude-3.7-sonnet` | AWS Bedrock | Claude via AWS |
| `azure.gpt-4.1` | Azure OpenAI | GPT-4 via Azure |
| `copilot.gpt-4o` | GitHub Copilot | Copilot-proxied models |

**Sources:** [internal/llm/models/models.go:26-29](), [internal/config/config.go:309-386]()

### ModelProvider Constants

```go
const (
    ProviderBedrock    ModelProvider = "bedrock"
    ProviderAnthropic  ModelProvider = "anthropic"
    ProviderOpenAI     ModelProvider = "openai"
    ProviderGemini     ModelProvider = "gemini"
    ProviderGROQ       ModelProvider = "groq"
    ProviderOpenRouter ModelProvider = "openrouter"
    ProviderAzure      ModelProvider = "azure"
    ProviderVertexAI   ModelProvider = "vertexai"
    ProviderCopilot    ModelProvider = "copilot"
    ProviderLocal      ModelProvider = "local"
    ProviderXAI        ModelProvider = "xai"
)
```

**Sources:** [internal/llm/models/models.go:32-35]()

---

## Model Definition Structure

Each model in the registry is represented by a `Model` struct that encapsulates all metadata needed for model selection, cost tracking, and capability detection.

```mermaid
classDiagram
    class Model {
        +ModelID ID
        +string Name
        +ModelProvider Provider
        +string APIModel
        +float64 CostPer1MIn
        +float64 CostPer1MOut
        +float64 CostPer1MInCached
        +float64 CostPer1MOutCached
        +int64 ContextWindow
        +int64 DefaultMaxTokens
        +bool CanReason
        +bool SupportsAttachments
    }
    
    class ModelID {
        <<type>>
        string
    }
    
    class ModelProvider {
        <<type>>
        string
    }
    
    Model --> ModelID : "identifies"
    Model --> ModelProvider : "groups by"
```

**Model Structure Diagram**: Shows the `Model` struct and its relationship with `ModelID` and `ModelProvider` types

**Sources:** [internal/llm/models/models.go:10-23]()

### Field Descriptions

| Field | Type | Purpose |
|-------|------|---------|
| `ID` | `ModelID` | Unique identifier used throughout the application |
| `Name` | `string` | Human-readable display name |
| `Provider` | `ModelProvider` | Provider namespace for grouping and routing |
| `APIModel` | `string` | Actual model identifier sent to the provider's API |
| `CostPer1MIn` | `float64` | Cost per 1 million input tokens (USD) |
| `CostPer1MOut` | `float64` | Cost per 1 million output tokens (USD) |
| `CostPer1MInCached` | `float64` | Cost per 1 million cached input tokens (USD) |
| `CostPer1MOutCached` | `float64` | Cost per 1 million cached output tokens (USD) |
| `ContextWindow` | `int64` | Maximum context size in tokens |
| `DefaultMaxTokens` | `int64` | Recommended max tokens for output |
| `CanReason` | `bool` | Supports reasoning/chain-of-thought features |
| `SupportsAttachments` | `bool` | Supports file attachments in messages |

**Sources:** [internal/llm/models/models.go:10-23]()

### APIModel Mapping

The `APIModel` field maps internal model IDs to provider-specific API identifiers. This abstraction allows OpenCode to use consistent internal identifiers while adapting to each provider's naming conventions.

**Example:**
```go
BedrockClaude37Sonnet: {
    ID:       BedrockClaude37Sonnet,              // "bedrock.claude-3.7-sonnet"
    APIModel: "anthropic.claude-3-7-sonnet-20250219-v1:0",  // AWS Bedrock format
    Provider: ProviderBedrock,
}
```

**Sources:** [internal/llm/models/models.go:76-85]()

---

## SupportedModels Registry

The `SupportedModels` map is the central registry that maps every `ModelID` to its corresponding `Model` definition. This map is populated at initialization from provider-specific model collections.

```mermaid
graph TB
    subgraph "Model Registry System"
        SM["SupportedModels<br/>map[ModelID]Model"]
    end
    
    subgraph "Provider-Specific Collections"
        AC["AnthropicModels<br/>map[ModelID]Model"]
        OAI["OpenAIModels<br/>map[ModelID]Model"]
        GEM["GeminiModels<br/>map[ModelID]Model"]
        GRQ["GroqModels<br/>map[ModelID]Model"]
        AZ["AzureModels<br/>map[ModelID]Model"]
        OR["OpenRouterModels<br/>map[ModelID]Model"]
        XAI["XAIModels<br/>map[ModelID]Model"]
        VA["VertexAIGeminiModels<br/>map[ModelID]Model"]
        CP["CopilotModels<br/>map[ModelID]Model"]
    end
    
    subgraph "Initialization"
        INIT["init()<br/>maps.Copy()"]
    end
    
    AC --> INIT
    OAI --> INIT
    GEM --> INIT
    GRQ --> INIT
    AZ --> INIT
    OR --> INIT
    XAI --> INIT
    VA --> INIT
    CP --> INIT
    
    INIT --> SM
```

**SupportedModels Population**: Shows how provider-specific model maps are merged into the central `SupportedModels` registry at initialization

**Sources:** [internal/llm/models/models.go:50-98]()

### Initialization Process

The registry is populated in the `init()` function using Go's `maps.Copy` to merge provider-specific collections:

```go
func init() {
    maps.Copy(SupportedModels, AnthropicModels)
    maps.Copy(SupportedModels, OpenAIModels)
    maps.Copy(SupportedModels, GeminiModels)
    maps.Copy(SupportedModels, GroqModels)
    maps.Copy(SupportedModels, AzureModels)
    maps.Copy(SupportedModels, OpenRouterModels)
    maps.Copy(SupportedModels, XAIModels)
    maps.Copy(SupportedModels, VertexAIGeminiModels)
    maps.Copy(SupportedModels, CopilotModels)
}
```

This approach allows each provider's models to be defined in separate files (e.g., `anthropic.go`, `openai.go`) while maintaining a unified registry for lookup.

**Sources:** [internal/llm/models/models.go:88-98]()

---

## Provider Organization

### Provider Popularity Ranking

The `ProviderPopularity` map defines the preference order for default model selection when multiple providers have valid credentials:

```go
var ProviderPopularity = map[ModelProvider]int{
    ProviderCopilot:    1,  // GitHub Copilot (highest priority)
    ProviderAnthropic:  2,  // Anthropic Claude
    ProviderOpenAI:     3,  // OpenAI GPT
    ProviderGemini:     4,  // Google Gemini
    ProviderGROQ:       5,  // Groq
    ProviderOpenRouter: 6,  // OpenRouter
    ProviderBedrock:    7,  // AWS Bedrock
    ProviderAzure:      8,  // Azure OpenAI
    ProviderVertexAI:   9,  // Google Cloud Vertex AI
}
```

This ranking is used by the configuration system to automatically select default models based on available API keys and credentials.

**Sources:** [internal/llm/models/models.go:38-48]()

### Provider Selection Flow

```mermaid
flowchart TD
    Start["Check Available Providers"]
    
    Cop{"Copilot<br/>credentials?"}
    Ant{"Anthropic<br/>API key?"}
    OAI{"OpenAI<br/>API key?"}
    Gem{"Gemini<br/>API key?"}
    Grq{"Groq<br/>API key?"}
    OR{"OpenRouter<br/>API key?"}
    XAI{"XAI<br/>API key?"}
    Bed{"AWS<br/>credentials?"}
    Az{"Azure<br/>endpoint?"}
    VA{"VertexAI<br/>credentials?"}
    
    SetCop["Set Copilot models<br/>copilot.gpt-4o"]
    SetAnt["Set Anthropic models<br/>claude-3.7-sonnet"]
    SetOAI["Set OpenAI models<br/>gpt-4.1"]
    SetGem["Set Gemini models<br/>gemini-2.5"]
    SetGrq["Set Groq models<br/>qwen-qwq"]
    SetOR["Set OpenRouter models<br/>openrouter.claude-3.7-sonnet"]
    SetXAI["Set XAI models<br/>xai.grok-3-beta"]
    SetBed["Set Bedrock models<br/>bedrock.claude-3.7-sonnet"]
    SetAz["Set Azure models<br/>azure.gpt-4.1"]
    SetVA["Set VertexAI models<br/>vertexai.gemini-2.5"]
    
    NoProvider["Error: No provider available"]
    
    Start --> Cop
    Cop -->|Yes| SetCop
    Cop -->|No| Ant
    Ant -->|Yes| SetAnt
    Ant -->|No| OAI
    OAI -->|Yes| SetOAI
    OAI -->|No| Gem
    Gem -->|Yes| SetGem
    Gem -->|No| Grq
    Grq -->|Yes| SetGrq
    Grq -->|No| OR
    OR -->|Yes| SetOR
    OR -->|No| XAI
    XAI -->|Yes| SetXAI
    XAI -->|No| Bed
    Bed -->|Yes| SetBed
    Bed -->|No| Az
    Az -->|Yes| SetAz
    Az -->|No| VA
    VA -->|Yes| SetVA
    VA -->|No| NoProvider
```

**Default Provider Selection Flow**: Illustrates the cascading logic used to select default models based on `ProviderPopularity` order and credential availability

**Sources:** [internal/config/config.go:287-387]()

---

## Model Capabilities

### Reasoning Support

Models with `CanReason: true` support advanced reasoning features. For OpenAI and compatible providers, this enables the `reasoning_effort` parameter:

| Model | CanReason | Provider | Reasoning Effort Values |
|-------|-----------|----------|------------------------|
| `o1` | ✓ | OpenAI | low, medium, high |
| `o1-mini` | ✓ | OpenAI | low, medium, high |
| `o3-mini` | ✓ | OpenAI | low, medium, high |
| GPT models | ✗ | OpenAI | N/A |
| Claude models | ✗ | Anthropic | N/A (native reasoning) |

**Sources:** [internal/llm/models/models.go:21](), [internal/config/config.go:566-603]()

### Attachment Support

Models with `SupportsAttachments: true` can accept file attachments as part of the input context. This capability is checked before allowing file uploads:

```go
model, exists := models.SupportedModels[modelID]
if !exists || !model.SupportsAttachments {
    return errors.New("model does not support attachments")
}
```

**Sources:** [internal/llm/models/models.go:22]()

---

## Cost Tracking

The Model Registry maintains comprehensive cost information for usage tracking and budget management.

### Cost Structure

Each model defines four cost parameters:

```mermaid
graph LR
    Model["Model"]
    
    Input["CostPer1MIn<br/>Standard Input"]
    Output["CostPer1MOut<br/>Standard Output"]
    CachedIn["CostPer1MInCached<br/>Cached Input"]
    CachedOut["CostPer1MOutCached<br/>Cached Output"]
    
    Model --> Input
    Model --> Output
    Model --> CachedIn
    Model --> CachedOut
```

**Cost Components**: Shows the four cost parameters tracked per model

**Example from Bedrock Claude:**
```go
BedrockClaude37Sonnet: {
    CostPer1MIn:        3.0,    // $3 per 1M input tokens
    CostPer1MOut:       15.0,   // $15 per 1M output tokens
    CostPer1MInCached:  3.75,   // $3.75 per 1M cached input tokens
    CostPer1MOutCached: 0.30,   // $0.30 per 1M cached output tokens
}
```

**Sources:** [internal/llm/models/models.go:15-18](), [internal/llm/models/models.go:81-84]()

### Cache-Aware Pricing

Some providers (Anthropic, Gemini) support prompt caching, which reduces costs for repeated context. The registry tracks both standard and cached token costs to enable accurate usage tracking:

- **Standard tokens**: First-time processing
- **Cached tokens**: Previously processed content reused across requests

**Sources:** [internal/llm/models/models.go:17-18]()

---

## Context Window Management

### Context Window Field

The `ContextWindow` field specifies the maximum number of tokens a model can process in a single request (input + output):

| Model | Context Window | Notes |
|-------|---------------|-------|
| Claude 3.7 Sonnet | 200,000 | ~150K words |
| GPT-4.1 | 128,000 | ~96K words |
| Gemini 2.5 | 1,000,000 | ~750K words |

**Sources:** [internal/llm/models/models.go:19]()

### DefaultMaxTokens

The `DefaultMaxTokens` field provides a recommended output token limit for the model. This is used as a fallback when no explicit limit is configured:

```go
if agent.MaxTokens <= 0 {
    if model.DefaultMaxTokens > 0 {
        agent.MaxTokens = model.DefaultMaxTokens
    } else {
        agent.MaxTokens = MaxTokensFallbackDefault  // 4096
    }
}
```

**Sources:** [internal/llm/models/models.go:20](), [internal/config/config.go:544-550]()

### Context Window Validation

The configuration system validates that `MaxTokens` doesn't exceed half the context window:

```go
if model.ContextWindow > 0 && agent.MaxTokens > model.ContextWindow/2 {
    agent.MaxTokens = model.ContextWindow / 2
}
```

This ensures sufficient space for both input context and output generation.

**Sources:** [internal/config/config.go:551-563]()

---

## Integration with Configuration System

The Model Registry integrates tightly with the configuration system to validate agent configurations and provide intelligent defaults.

```mermaid
sequenceDiagram
    participant Config as "config.Load()"
    participant Validate as "Validate()"
    participant VA as "validateAgent()"
    participant Registry as "SupportedModels"
    participant Provider as "Provider Config"
    
    Config->>Validate: Validate configuration
    Validate->>VA: For each agent
    VA->>Registry: Lookup model by ID
    
    alt Model exists
        Registry-->>VA: Return Model
        VA->>Provider: Check provider config
        
        alt Provider configured
            Provider-->>VA: Provider valid
            VA->>VA: Validate MaxTokens
            VA->>VA: Validate ReasoningEffort
            VA-->>Validate: Agent valid
        else Provider missing/disabled
            Provider-->>VA: Provider unavailable
            VA->>VA: setDefaultModelForAgent()
            VA-->>Validate: Use default model
        end
    else Model not found
        Registry-->>VA: Model not found
        VA->>VA: setDefaultModelForAgent()
        VA-->>Validate: Use default model
    end
    
    Validate-->>Config: Configuration ready
```

**Model Validation Flow**: Shows how the configuration system validates agent models against the registry and falls back to defaults

**Sources:** [internal/config/config.go:474-606]()

### Agent Configuration

Agents reference models by `ModelID` in the configuration:

```go
type Agent struct {
    Model           models.ModelID  `json:"model"`
    MaxTokens       int64           `json:"maxTokens"`
    ReasoningEffort string          `json:"reasoningEffort"`
}
```

**Sources:** [internal/config/config.go:47-51]()

### Validation Process

The `validateAgent()` function performs the following checks:

1. **Model Existence**: Verifies the model exists in `SupportedModels`
2. **Provider Availability**: Ensures the model's provider has valid credentials
3. **MaxTokens Validation**: Sets defaults and validates against context window
4. **Reasoning Effort**: Validates reasoning settings for capable models
5. **Fallback Selection**: Selects default model if validation fails

**Sources:** [internal/config/config.go:475-606]()

### Model Lookup Example

```go
model, modelExists := models.SupportedModels[agent.Model]
if !modelExists {
    // Model not found - fall back to default
    setDefaultModelForAgent(agentName)
}

provider := model.Provider
providerCfg, providerExists := cfg.Providers[provider]
if !providerExists || providerCfg.Disabled || providerCfg.APIKey == "" {
    // Provider not configured - fall back to default
    setDefaultModelForAgent(agentName)
}
```

**Sources:** [internal/config/config.go:480-534]()

---

## Model Update Operations

The configuration system provides runtime model updates through the `UpdateAgentModel()` function:

```mermaid
flowchart TD
    Start["UpdateAgentModel(agentName, modelID)"]
    
    Lookup["Lookup modelID in<br/>SupportedModels"]
    Exists{"Model<br/>exists?"}
    
    GetCurrent["Get current agent config"]
    CreateNew["Create new agent config<br/>with modelID"]
    SetMaxTokens["Set MaxTokens from<br/>Model.DefaultMaxTokens"]
    
    Validate["validateAgent()"]
    Valid{"Validation<br/>passed?"}
    
    UpdateMem["Update in-memory config"]
    UpdateFile["updateCfgFile()"]
    
    Revert["Revert to previous config"]
    Error["Return error"]
    Success["Return success"]
    
    Start --> Lookup
    Lookup --> Exists
    Exists -->|No| Error
    Exists -->|Yes| GetCurrent
    GetCurrent --> CreateNew
    CreateNew --> SetMaxTokens
    SetMaxTokens --> Validate
    Validate --> Valid
    Valid -->|No| Revert
    Revert --> Error
    Valid -->|Yes| UpdateMem
    UpdateMem --> UpdateFile
    UpdateFile --> Success
```

**Model Update Flow**: Illustrates the process of updating an agent's model at runtime

**Sources:** [internal/config/config.go:879-915]()

### Update Implementation

```go
func UpdateAgentModel(agentName AgentName, modelID models.ModelID) error {
    existingAgentCfg := cfg.Agents[agentName]
    
    // Validate model exists
    model, ok := models.SupportedModels[modelID]
    if !ok {
        return fmt.Errorf("model %s not supported", modelID)
    }
    
    // Create new configuration
    newAgentCfg := Agent{
        Model:           modelID,
        MaxTokens:       model.DefaultMaxTokens,
        ReasoningEffort: existingAgentCfg.ReasoningEffort,
    }
    
    // Validate before committing
    if err := validateAgent(cfg, agentName, newAgentCfg); err != nil {
        return err
    }
    
    // Update configuration file
    return updateCfgFile(func(config *Config) {
        config.Agents[agentName] = newAgentCfg
    })
}
```

**Sources:** [internal/config/config.go:879-915]()

---

## Summary

The Model Registry serves as the authoritative source for LLM model metadata in OpenCode. Key characteristics:

| Aspect | Implementation |
|--------|---------------|
| **Data Structure** | `map[ModelID]Model` with comprehensive metadata |
| **Organization** | Provider-specific maps merged at initialization |
| **Capabilities** | Reasoning support, attachment handling |
| **Cost Tracking** | Per-token costs for standard and cached tokens |
| **Context Management** | Window size and default token limits |
| **Validation** | Integrated with configuration system |
| **Provider Selection** | Popularity-based fallback mechanism |
| **Runtime Updates** | Thread-safe model switching with validation |

The registry enables provider-agnostic model selection while maintaining detailed provider-specific information, supporting OpenCode's flexible multi-provider architecture.

**Sources:** [internal/llm/models/models.go:1-99](), [internal/config/config.go:1-981]()

---

# Page: LLM Providers

# LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/llm/models/models.go](internal/llm/models/models.go)
- [internal/llm/provider/anthropic.go](internal/llm/provider/anthropic.go)
- [internal/llm/provider/gemini.go](internal/llm/provider/gemini.go)
- [internal/llm/provider/openai.go](internal/llm/provider/openai.go)
- [internal/llm/provider/provider.go](internal/llm/provider/provider.go)

</details>



This document covers the LLM provider system in OpenCode, which handles communication with various Large Language Model APIs. The provider system abstracts different LLM services behind a common interface, enabling seamless switching between providers like Anthropic, OpenAI, Gemini, and others.

For information about the agent system that manages LLM interactions and orchestrates tool execution, see [Agent System](#3.2). For details on model definitions and cost tracking, see [LLM Integration](#3).

## Provider Architecture

The LLM provider system uses a two-layer architecture: a public `Provider` interface consumed by the agent system, and an internal `ProviderClient` interface implemented by concrete provider clients. The `baseProvider` wrapper bridges these two layers and handles common concerns like message cleaning.

### Provider Interface Design

```mermaid
classDiagram
    class Provider {
        <<interface>>
        +SendMessages(ctx, messages, tools) ProviderResponse
        +StreamResponse(ctx, messages, tools) chan ProviderEvent
        +Model() models.Model
    }
    
    class baseProvider~C~ {
        -options providerClientOptions
        -client C
        +SendMessages(ctx, messages, tools) ProviderResponse
        +StreamResponse(ctx, messages, tools) chan ProviderEvent
        +Model() models.Model
        -cleanMessages(messages) []message.Message
    }
    
    class ProviderClient {
        <<interface>>
        +send(ctx, messages, tools) ProviderResponse
        +stream(ctx, messages, tools) chan ProviderEvent
    }
    
    class anthropicClient {
        -providerOptions providerClientOptions
        -options anthropicOptions
        -client anthropic.Client
        +send(ctx, messages, tools) ProviderResponse
        +stream(ctx, messages, tools) chan ProviderEvent
        -convertMessages(messages) []anthropic.MessageParam
        -convertTools(tools) []anthropic.ToolUnionParam
    }
    
    class openaiClient {
        -providerOptions providerClientOptions
        -options openaiOptions
        -client openai.Client
        +send(ctx, messages, tools) ProviderResponse
        +stream(ctx, messages, tools) chan ProviderEvent
        -convertMessages(messages) []openai.ChatCompletionMessageParamUnion
        -convertTools(tools) []openai.ChatCompletionToolParam
    }
    
    class geminiClient {
        -providerOptions providerClientOptions
        -options geminiOptions
        -client genai.Client
        +send(ctx, messages, tools) ProviderResponse
        +stream(ctx, messages, tools) chan ProviderEvent
        -convertMessages(messages) []*genai.Content
        -convertTools(tools) []*genai.Tool
    }
    
    Provider <|.. baseProvider
    baseProvider --> ProviderClient
    ProviderClient <|.. anthropicClient
    ProviderClient <|.. openaiClient
    ProviderClient <|.. geminiClient
```

**Sources:** [internal/llm/provider/provider.go:53-59](), [internal/llm/provider/provider.go:76-84](), [internal/llm/provider/provider.go:81-193](), [internal/llm/provider/anthropic.go:30-58](), [internal/llm/provider/openai.go:30-66](), [internal/llm/provider/gemini.go:26-51]()

## Provider Factory System

The `NewProvider` factory function creates provider instances based on the `ModelProvider` enum. Each provider has a constructor that initializes the appropriate SDK client with authentication and configuration options. Some providers (GROQ, OpenRouter, XAI, Local) reuse the OpenAI client with custom base URLs.

### Provider Factory Flow

```mermaid
graph TD
    NewProvider["NewProvider(providerName, opts)"] --> Switch{"Switch on ModelProvider"}
    
    Switch -->|ProviderCopilot| Copilot["baseProvider&lt;CopilotClient&gt;"]
    Switch -->|ProviderAnthropic| Anthropic["baseProvider&lt;AnthropicClient&gt;"]
    Switch -->|ProviderOpenAI| OpenAI["baseProvider&lt;OpenAIClient&gt;"]
    Switch -->|ProviderGemini| Gemini["baseProvider&lt;GeminiClient&gt;"]
    Switch -->|ProviderBedrock| Bedrock["baseProvider&lt;BedrockClient&gt;"]
    Switch -->|ProviderGROQ| GROQ["baseProvider&lt;OpenAIClient&gt;<br/>WithOpenAIBaseURL(groq.com)"]
    Switch -->|ProviderAzure| Azure["baseProvider&lt;AzureClient&gt;"]
    Switch -->|ProviderVertexAI| VertexAI["baseProvider&lt;VertexAIClient&gt;"]
    Switch -->|ProviderOpenRouter| OpenRouter["baseProvider&lt;OpenAIClient&gt;<br/>WithOpenAIBaseURL(openrouter.ai)"]
    Switch -->|ProviderXAI| XAI["baseProvider&lt;OpenAIClient&gt;<br/>WithOpenAIBaseURL(x.ai)"]
    Switch -->|ProviderLocal| Local["baseProvider&lt;OpenAIClient&gt;<br/>WithOpenAIBaseURL(LOCAL_ENDPOINT)"]
    
    Copilot --> CopilotSDK["newCopilotClient"]
    Anthropic --> AnthropicSDK["anthropic.NewClient"]
    OpenAI --> OpenAISDK["openai.NewClient"]
    Gemini --> GeminiSDK["genai.NewClient<br/>BackendGeminiAPI"]
    Bedrock --> BedrockSDK["anthropic.NewClient<br/>bedrock.WithLoadDefaultConfig"]
    Azure --> AzureSDK["openai.NewClient<br/>Azure endpoints"]
    VertexAI --> VertexAISDK["genai.NewClient<br/>BackendVertexAI"]
```

**Sources:** [internal/llm/provider/provider.go:86-168](), [internal/llm/provider/anthropic.go:38-58](), [internal/llm/provider/openai.go:38-66](), [internal/llm/provider/gemini.go:34-51]()

## Message Conversion System

Each provider must convert OpenCode's internal message format to the provider's specific API format. This involves transforming message roles, content types, and handling attachments.

### Message Flow

```mermaid
graph TB
    InternalMessage["message.Message<br/>(Role, Content, BinaryContent)"]
    
    InternalMessage --> AnthropicConvert["anthropicClient.convertMessages"]
    InternalMessage --> OpenAIConvert["openaiClient.convertMessages"]
    InternalMessage --> GeminiConvert["geminiClient.convertMessages"]
    
    AnthropicConvert --> AnthropicAPI["anthropic.MessageParam<br/>NewUserMessage, NewAssistantMessage"]
    OpenAIConvert --> OpenAIAPI["openai.ChatCompletionMessageParamUnion<br/>UserMessage, AssistantMessage, ToolMessage"]
    GeminiConvert --> GeminiAPI["genai.Content<br/>Parts with Text/FunctionCall/FunctionResponse"]
    
    subgraph "Tool Call Conversion"
        ToolCallMsg["message.ToolCall<br/>(ID, Name, Input)"]
        ToolCallMsg --> AnthropicTool["anthropic.ToolUseBlock<br/>NewToolUseBlock"]
        ToolCallMsg --> OpenAITool["openai.ChatCompletionMessageToolCallParam"]
        ToolCallMsg --> GeminiTool["genai.FunctionCall<br/>(Name, Args)"]
    end
    
    subgraph "Tool Result Conversion"
        ToolResultMsg["message.ToolResult<br/>(ToolCallID, Content)"]
        ToolResultMsg --> AnthropicResult["anthropic.NewToolResultBlock<br/>in UserMessage"]
        ToolResultMsg --> OpenAIResult["openai.ToolMessage"]
        ToolResultMsg --> GeminiResult["genai.FunctionResponse<br/>role: function"]
    end
```

**Sources:** [internal/llm/provider/anthropic.go:60-119](), [internal/llm/provider/openai.go:68-126](), [internal/llm/provider/gemini.go:53-133]()

### Provider-Specific Message Handling

| Provider | User Messages | Assistant Messages | Tool Results | Binary Content |
|----------|--------------|-------------------|--------------|----------------|
| Anthropic | `anthropic.NewUserMessage` | `anthropic.NewAssistantMessage` | `anthropic.NewToolResultBlock` | Base64 with `anthropic.NewImageBlockBase64` |
| OpenAI | `openai.UserMessage` | `openai.ChatCompletionAssistantMessageParam` | `openai.ToolMessage` | Data URLs with `openai.ChatCompletionContentPartImageParam` |
| Gemini | `genai.Content` with role "user" | `genai.Content` with role "model" | `genai.Content` with role "function" | `genai.Blob` with MIME type |

**Sources:** [internal/llm/provider/anthropic.go:67-116](), [internal/llm/provider/openai.go:74-122](), [internal/llm/provider/gemini.go:56-129]()

## Streaming and Response Handling

All providers support both synchronous and streaming responses. The streaming implementation uses Go channels to provide real-time updates during response generation.

### Streaming Event Types

```mermaid
graph TD
    StreamStart["Provider Stream Start"] --> ContentStart["EventContentStart"]
    ContentStart --> ContentDelta["EventContentDelta"]
    ContentDelta --> ContentStop["EventContentStop"]
    
    StreamStart --> ToolStart["EventToolUseStart"]
    ToolStart --> ToolDelta["EventToolUseDelta"]
    ToolDelta --> ToolStop["EventToolUseStop"]
    
    StreamStart --> ThinkingDelta["EventThinkingDelta"]
    
    ContentStop --> Complete["EventComplete"]
    ToolStop --> Complete
    ThinkingDelta --> Complete
    
    StreamStart --> Error["EventError"]
```

**Sources:** [internal/llm/provider/anthropic.go:247-393](), [internal/llm/provider/openai.go:241-335](), [internal/llm/provider/gemini.go:256-392]()

## Error Handling and Retry Logic

Each provider implements retry logic with exponential backoff for handling rate limits and transient errors. The system supports up to 8 retry attempts (`maxRetries = 8`) with backoff calculated as `2000ms * (2^(attempts-1))` plus 20% jitter. Providers check API-specific error codes and `Retry-After` headers when available.

### Retry Strategy

```mermaid
graph TD
    APICall["Provider API Call"] --> Success["Success"]
    APICall --> Error["Error"]
    
    Error --> CheckRetry["shouldRetry(attempts, error)"]
    CheckRetry --> MaxRetries{"attempts > maxRetries (8)"}
    CheckRetry --> RateLimit{"Rate Limit Error?<br/>429, 529, 500"}
    
    MaxRetries -->|Yes| FinalError["Return Error"]
    RateLimit -->|No| FinalError
    RateLimit -->|Yes| Backoff["backoffMs = 2000 * (2^(attempts-1))<br/>jitterMs = backoffMs * 0.2<br/>retryMs = backoffMs + jitterMs"]
    
    Backoff --> CheckHeader{"Retry-After<br/>header present?"}
    CheckHeader -->|Yes| UseHeader["retryMs = header value * 1000"]
    CheckHeader -->|No| UseCalculated["Use calculated backoff"]
    
    UseHeader --> Wait["time.After(retryMs)"]
    UseCalculated --> Wait
    Wait --> APICall
```

### Provider-Specific Error Handling

| Provider | Error Type Check | Status Codes | Retry-After Support |
|----------|-----------------|--------------|---------------------|
| Anthropic | `*anthropic.Error` | 429, 529 | Yes, from header |
| OpenAI | `*openai.Error` | 429, 500 | Yes, from header |
| Gemini | String matching | Check for "rate limit", "quota exceeded" | No, uses calculated backoff |

**Sources:** [internal/llm/provider/provider.go:15](), [internal/llm/provider/anthropic.go:395-421](), [internal/llm/provider/openai.go:337-363](), [internal/llm/provider/gemini.go:394-424]()

## Provider-Specific Features

### Anthropic Features

The Anthropic provider (`anthropicClient`) includes advanced caching capabilities and extended thinking mode support:

| Feature | Implementation | Configuration Option | Details |
|---------|---------------|----------------------|---------|
| Prompt Caching | `CacheControlEphemeralParam` on last 3 messages and last tool | `WithAnthropicDisableCache()` | Caches system message, recent user/assistant messages, and tools |
| Extended Thinking | `ThinkingConfigParamOfEnabled` with 80% of maxTokens | `WithAnthropicShouldThinkFn(fn)` | Triggered when `shouldThink(userMessage)` returns true |
| Bedrock Support | `bedrock.WithLoadDefaultConfig(ctx)` | `WithAnthropicBedrock(true)` | Uses AWS Bedrock for Claude models |
| Temperature Control | Set to 1.0 for thinking mode, 0 otherwise | Automatic | Higher temperature for reasoning tasks |

**Sources:** [internal/llm/provider/anthropic.go:22-26](), [internal/llm/provider/anthropic.go:60-119](), [internal/llm/provider/anthropic.go:162-196](), [internal/llm/provider/anthropic.go:452-472]()

### OpenAI Features

The OpenAI provider (`openaiClient`) supports reasoning models, custom endpoints, and various configuration options:

| Feature | Implementation | Configuration Option | Details |
|---------|---------------|----------------------|---------|
| Reasoning Models | `ReasoningEffort` parameter (low/medium/high) | `WithReasoningEffort(effort)` | Uses `MaxCompletionTokens` instead of `MaxTokens` |
| Custom Base URL | `option.WithBaseURL(url)` | `WithOpenAIBaseURL(url)` | Used by GROQ, OpenRouter, XAI, Local providers |
| Extra Headers | `option.WithHeader(key, value)` | `WithOpenAIExtraHeaders(map)` | For OpenRouter metadata |
| Cache Disable | Configuration flag | `WithOpenAIDisableCache()` | Disables prompt caching |

**Sources:** [internal/llm/provider/openai.go:21-26](), [internal/llm/provider/openai.go:38-66](), [internal/llm/provider/openai.go:162-186](), [internal/llm/provider/openai.go:396-425]()

### Gemini and VertexAI Features

Gemini provider (`geminiClient`) handles Google's API format and supports both standard Gemini API and Google Cloud VertexAI:

| Feature | Implementation | Backend Configuration | Details |
|---------|---------------|----------------------|---------|
| Gemini API | `genai.BackendGeminiAPI` | API key authentication | Standard Google AI API |
| VertexAI | `genai.BackendVertexAI` | Google Cloud credentials | Enterprise Google Cloud API |
| Function Calling | `genai.FunctionCall` and `genai.FunctionResponse` | Native support | Tool definitions in schema format |
| Schema Conversion | `convertSchemaProperties()` | Automatic | Maps JSON schema to `genai.Schema` |
| Cache Support | `CachedContentTokenCount` in usage metadata | Read-only | Reports cached token usage |

**Sources:** [internal/llm/provider/gemini.go:20-24](), [internal/llm/provider/gemini.go:34-51](), [internal/llm/provider/gemini.go:135-155](), [internal/llm/provider/gemini.go:447-458](), [internal/llm/provider/gemini.go:473-545]()

### Bedrock Features

The Bedrock provider (`bedrockClient`) wraps the Anthropic client for AWS Bedrock integration:

| Feature | Implementation | Details |
|---------|---------------|---------|
| AWS Authentication | `bedrock.WithLoadDefaultConfig(ctx)` | Uses AWS SDK default credential chain |
| Model Prefix | Bedrock-specific model IDs | Example: `anthropic.claude-3-7-sonnet-20250219-v1:0` |
| API Compatibility | Reuses `anthropicClient` | Same message/tool conversion as Anthropic |

**Sources:** [internal/llm/provider/anthropic.go:48-50](), [internal/llm/models/models.go:28-29](), [internal/llm/models/models.go:76-85]()

### Copilot Features

GitHub Copilot provider (`copilotClient`) provides integration with GitHub's AI service with special authentication:

| Feature | Implementation | Details |
|---------|---------------|---------|
| Token Authentication | GitHub OAuth token | Requires `GITHUB_TOKEN` environment variable |
| Model Selection | Copilot-specific models | Defined in model registry |

**Sources:** [internal/llm/provider/provider.go:92-96](), [internal/llm/models/models.go:39]()

## Configuration and Supported Providers

The system supports multiple providers as defined in the configuration schema:

```mermaid
graph LR
    ConfigProviders["Configuration Providers"] --> Anthropic["models.ProviderAnthropic"]
    ConfigProviders --> OpenAI["models.ProviderOpenAI"]
    ConfigProviders --> Gemini["models.ProviderGemini"]
    ConfigProviders --> GROQ["models.ProviderGROQ"]
    ConfigProviders --> OpenRouter["models.ProviderOpenRouter"]
    ConfigProviders --> Bedrock["models.ProviderBedrock"]
    ConfigProviders --> Azure["models.ProviderAzure"]
    ConfigProviders --> VertexAI["models.ProviderVertexAI"]
```

**Sources:** [cmd/schema/main.go:194-203](), [internal/llm/models/vertexai.go:4]()

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/root.go](cmd/root.go)
- [internal/app/app.go](internal/app/app.go)
- [internal/llm/agent/agent.go](internal/llm/agent/agent.go)
- [internal/llm/provider/provider.go](internal/llm/provider/provider.go)

</details>



## Overview

The Agent System provides the core orchestration layer for AI-powered request processing in OpenCode. The primary interface is `agent.Service`, implemented by the `agent` struct in [internal/llm/agent/agent.go](). This system manages the complete lifecycle of AI requests: streaming LLM responses, executing tool calls, tracking usage metrics, and publishing events through a pub/sub broker.

The agent system coordinates between:
- LLM providers (see page 3.2) for model communication
- Tools (see page 6) for code and file operations  
- Session/message services for conversation persistence
- Permission service for user approval flows
- Prompt system (see page 3.4) for context injection

The `agent` struct maintains three specialized providers: a main `provider` for the primary agent, `titleProvider` for session title generation, and `summarizeProvider` for conversation compression.

Sources: [internal/llm/agent/agent.go:1-111](), [internal/app/app.go:62-78]()

## Agent Service Interface

The `agent.Service` interface defines seven methods for agent lifecycle management:

```go
type Service interface {
    pubsub.Subscriber[AgentEvent]
    Model() models.Model
    Run(ctx context.Context, sessionID string, content string, attachments ...message.Attachment) (<-chan AgentEvent, error)
    Cancel(sessionID string)
    IsSessionBusy(sessionID string) bool
    IsBusy() bool
    Update(agentName config.AgentName, modelID models.ModelID) (models.Model, error)
    Summarize(ctx context.Context, sessionID string) error
}
```

**Agent Service Implementation Structure**

```mermaid
graph TB
    ServiceInterface["agent.Service interface"]
    AgentStruct["agent struct"]
    
    BrokerField["*pubsub.Broker[AgentEvent]"]
    SessionsField["sessions session.Service"]
    MessagesField["messages message.Service"]
    ToolsField["tools []tools.BaseTool"]
    ProviderField["provider provider.Provider"]
    TitleProviderField["titleProvider provider.Provider"]
    SummarizeProviderField["summarizeProvider provider.Provider"]
    ActiveRequestsField["activeRequests sync.Map"]
    
    ModelMethod["Model()"]
    RunMethod["Run()"]
    CancelMethod["Cancel()"]
    IsSessionBusyMethod["IsSessionBusy()"]
    IsBusyMethod["IsBusy()"]
    UpdateMethod["Update()"]
    SummarizeMethod["Summarize()"]
    SubscribeMethod["Subscribe()"]
    
    ServiceInterface --> AgentStruct
    AgentStruct --> BrokerField
    AgentStruct --> SessionsField
    AgentStruct --> MessagesField
    AgentStruct --> ToolsField
    AgentStruct --> ProviderField
    AgentStruct --> TitleProviderField
    AgentStruct --> SummarizeProviderField
    AgentStruct --> ActiveRequestsField
    
    ServiceInterface --> ModelMethod
    ServiceInterface --> RunMethod
    ServiceInterface --> CancelMethod
    ServiceInterface --> IsSessionBusyMethod
    ServiceInterface --> IsBusyMethod
    ServiceInterface --> UpdateMethod
    ServiceInterface --> SummarizeMethod
    ServiceInterface --> SubscribeMethod
```

The `agent` struct maintains state through:
- `activeRequests sync.Map`: Maps session IDs to `context.CancelFunc` for cancellation
- `*pubsub.Broker[AgentEvent]`: Publishes events to subscribers (TUI, logging)
- Three provider instances for different agent roles (coder, title, summarizer)

Sources: [internal/llm/agent/agent.go:48-72]()

## Agent Types and Initialization

OpenCode uses three specialized agent configurations via `config.AgentName`:

| Agent Name | Purpose | Tools | Initialization |
|------------|---------|-------|----------------|
| `config.AgentCoder` | Main coding agent | Full tool set passed to `NewAgent()` | Created in `app.New()` |
| `config.AgentTitle` | Session title generation | Empty tool list | Created internally by `NewAgent()` if main agent is `AgentCoder` |
| `config.AgentSummarizer` | Conversation compression | Empty tool list | Created internally by `NewAgent()` if main agent is `AgentCoder` |

**Agent Initialization Flow**

```mermaid
graph TB
    NewAgent["NewAgent(agentName, sessions, messages, agentTools)"]
    CreateMainProvider["createAgentProvider(agentName)"]
    CreateTitleProvider["createAgentProvider(config.AgentTitle)"]
    CreateSummarizeProvider["createAgentProvider(config.AgentSummarizer)"]
    
    ConfigGet["config.Get()"]
    AgentConfig["cfg.Agents[agentName]"]
    ModelLookup["models.SupportedModels[agentConfig.Model]"]
    ProviderConfig["cfg.Providers[model.Provider]"]
    
    ProviderNew["provider.NewProvider()"]
    WithAPIKey["provider.WithAPIKey()"]
    WithModel["provider.WithModel()"]
    WithSystemMessage["provider.WithSystemMessage(prompt.GetAgentPrompt())"]
    WithMaxTokens["provider.WithMaxTokens()"]
    
    AgentStruct["Return &agent{}"]
    
    NewAgent --> CreateMainProvider
    NewAgent --> CreateTitleProvider
    NewAgent --> CreateSummarizeProvider
    
    CreateMainProvider --> ConfigGet
    ConfigGet --> AgentConfig
    AgentConfig --> ModelLookup
    ModelLookup --> ProviderConfig
    
    ProviderConfig --> ProviderNew
    ProviderNew --> WithAPIKey
    ProviderNew --> WithModel
    ProviderNew --> WithSystemMessage
    ProviderNew --> WithMaxTokens
    
    CreateMainProvider --> AgentStruct
    CreateTitleProvider --> AgentStruct
    CreateSummarizeProvider --> AgentStruct
```

The `createAgentProvider()` function performs model selection and provider configuration:
1. Retrieves agent configuration from `config.Get().Agents[agentName]`
2. Looks up model definition in `models.SupportedModels`
3. Validates provider is enabled in `config.Get().Providers`
4. Creates provider with system prompt via `prompt.GetAgentPrompt()`
5. Configures model-specific options (reasoning effort, thinking function)

Sources: [internal/llm/agent/agent.go:73-111](), [internal/llm/agent/agent.go:706-758](), [internal/app/app.go:62-78]()

## Run Method and Request Processing

The `Run()` method is the primary entry point for processing user requests. It returns a channel of `AgentEvent` and executes asynchronously in a goroutine.

**Run Method Execution Flow**

```mermaid
graph TB
    RunCall["Run(ctx, sessionID, content, attachments)"]
    CheckBusy["IsSessionBusy(sessionID)?"]
    ReturnError["return nil, ErrSessionBusy"]
    
    CreateContext["genCtx, cancel := context.WithCancel(ctx)"]
    StoreCancel["activeRequests.Store(sessionID, cancel)"]
    CreateChannel["events := make(chan AgentEvent)"]
    LaunchGoroutine["go func()"]
    
    PrepareAttachments["Convert attachments to message.BinaryContent"]
    CallProcessGeneration["processGeneration(genCtx, sessionID, content, attachmentParts)"]
    CheckError["result.Error != nil?"]
    LogError["logging.ErrorPersist()"]
    
    DeleteRequest["activeRequests.Delete(sessionID)"]
    CancelContext["cancel()"]
    PublishEvent["Publish(pubsub.CreatedEvent, result)"]
    SendToChannel["events <- result"]
    CloseChannel["close(events)"]
    
    RunCall --> CheckBusy
    CheckBusy -->|"Yes"| ReturnError
    CheckBusy -->|"No"| CreateContext
    CreateContext --> StoreCancel
    StoreCancel --> CreateChannel
    CreateChannel --> LaunchGoroutine
    
    LaunchGoroutine --> PrepareAttachments
    PrepareAttachments --> CallProcessGeneration
    CallProcessGeneration --> CheckError
    CheckError -->|"Yes"| LogError
    
    LogError --> DeleteRequest
    CheckError -->|"No"| DeleteRequest
    DeleteRequest --> CancelContext
    CancelContext --> PublishEvent
    PublishEvent --> SendToChannel
    SendToChannel --> CloseChannel
```

Key aspects of `Run()`:
- Validates session is not busy via `IsSessionBusy()` before starting
- Creates cancellable context stored in `activeRequests` map with key `sessionID`
- Converts `message.Attachment` to `message.BinaryContent` for model processing
- Delegates to `processGeneration()` for the main processing loop
- Cleans up by calling `activeRequests.Delete()` and context cancellation
- Publishes final result via `pubsub.Broker` and sends to returned channel

Sources: [internal/llm/agent/agent.go:198-231]()

## processGeneration Method

The `processGeneration()` method implements the core request processing logic with an iterative tool execution loop.

**processGeneration Processing Loop**

```mermaid
graph TB
    ProcessGeneration["processGeneration(ctx, sessionID, content, attachmentParts)"]
    
    ListMessages["messages.List(ctx, sessionID)"]
    CheckEmpty["len(msgs) == 0?"]
    LaunchTitleGen["go generateTitle()"]
    
    GetSession["sessions.Get(ctx, sessionID)"]
    CheckSummary["session.SummaryMessageID != ''?"]
    FindSummary["Find summary message in msgs"]
    TruncateHistory["msgs = msgs[summaryMsgIndex:]"]
    ChangeSummaryRole["msgs[0].Role = message.User"]
    
    CreateUserMsg["createUserMessage(ctx, sessionID, content, attachmentParts)"]
    AppendToHistory["msgHistory := append(msgs, userMsg)"]
    
    LoopStart["for loop"]
    CheckCancellation["ctx.Done()?"]
    ReturnCanceled["return ctx.Err()"]
    
    CallStreamAndHandle["streamAndHandleEvents(ctx, sessionID, msgHistory)"]
    CheckStreamError["err != nil?"]
    HandleCancelError["errors.Is(err, context.Canceled)?"]
    UpdateFinishReason["agentMessage.AddFinish(FinishReasonCanceled)"]
    ReturnRequestCancelled["return ErrRequestCancelled"]
    ReturnOtherError["return fmt.Errorf()"]
    
    CheckFinishReason["agentMessage.FinishReason() == FinishReasonToolUse?"]
    AppendMessages["msgHistory = append(msgHistory, agentMessage, *toolResults)"]
    ContinueLoop["continue loop"]
    
    ReturnSuccess["return AgentEvent{Type: AgentEventTypeResponse}"]
    
    ProcessGeneration --> ListMessages
    ListMessages --> CheckEmpty
    CheckEmpty -->|"Yes"| LaunchTitleGen
    CheckEmpty -->|"No"| GetSession
    LaunchTitleGen --> GetSession
    
    GetSession --> CheckSummary
    CheckSummary -->|"Yes"| FindSummary
    FindSummary --> TruncateHistory
    TruncateHistory --> ChangeSummaryRole
    CheckSummary -->|"No"| CreateUserMsg
    ChangeSummaryRole --> CreateUserMsg
    
    CreateUserMsg --> AppendToHistory
    AppendToHistory --> LoopStart
    
    LoopStart --> CheckCancellation
    CheckCancellation -->|"Yes"| ReturnCanceled
    CheckCancellation -->|"No"| CallStreamAndHandle
    
    CallStreamAndHandle --> CheckStreamError
    CheckStreamError -->|"Yes"| HandleCancelError
    HandleCancelError -->|"Yes"| UpdateFinishReason
    UpdateFinishReason --> ReturnRequestCancelled
    HandleCancelError -->|"No"| ReturnOtherError
    
    CheckStreamError -->|"No"| CheckFinishReason
    CheckFinishReason -->|"Yes"| AppendMessages
    AppendMessages --> ContinueLoop
    ContinueLoop --> LoopStart
    
    CheckFinishReason -->|"No"| ReturnSuccess
```

The `processGeneration()` method handles:
1. **Message History**: Loads existing messages via `messages.List()`
2. **Title Generation**: Launches async title generation if first message in session
3. **Summary Handling**: If `session.SummaryMessageID` exists, truncates history to start from summary
4. **User Message Creation**: Creates new user message with content and attachments
5. **Agentic Loop**: Repeatedly calls `streamAndHandleEvents()` until non-tool response
6. **Tool Continuation**: Appends assistant message and tool results to history for next iteration

Sources: [internal/llm/agent/agent.go:233-311]()

## streamAndHandleEvents Method

The `streamAndHandleEvents()` method processes streaming responses from the LLM provider and executes tool calls.

**streamAndHandleEvents Flow**

```mermaid
graph TB
    StreamAndHandle["streamAndHandleEvents(ctx, sessionID, msgHistory)"]
    
    AddSessionContext["ctx = context.WithValue(ctx, tools.SessionIDContextKey, sessionID)"]
    CallProviderStream["eventChan := provider.StreamResponse(ctx, msgHistory, tools)"]
    CreateAssistantMsg["messages.Create(ctx, sessionID, CreateMessageParams{Role: Assistant})"]
    AddMessageContext["ctx = context.WithValue(ctx, tools.MessageIDContextKey, assistantMsg.ID)"]
    
    EventLoop["for event := range eventChan"]
    ProcessEvent["processEvent(ctx, sessionID, &assistantMsg, event)"]
    CheckProcessError["processErr != nil?"]
    FinishCanceled["finishMessage(ctx, &assistantMsg, FinishReasonCanceled)"]
    ReturnError["return assistantMsg, nil, processErr"]
    
    CheckContextDone["ctx.Err() != nil?"]
    FinishCanceledCtx["finishMessage(background, &assistantMsg, FinishReasonCanceled)"]
    ReturnCtxErr["return assistantMsg, nil, ctx.Err()"]
    
    ToolCallLoop["for i, toolCall := range assistantMsg.ToolCalls()"]
    CheckToolCancellation["ctx.Done()?"]
    CancelRemainingTools["Mark remaining tools as canceled"]
    GotoOut["goto out"]
    
    FindTool["Find tool by toolCall.Name in a.tools"]
    ToolNotFound["tool == nil?"]
    CreateNotFoundResult["ToolResult{IsError: true, Content: 'Tool not found'}"]
    
    ExecuteTool["tool.Run(ctx, toolCall)"]
    CheckToolError["toolErr != nil?"]
    CheckPermissionDenied["errors.Is(toolErr, permission.ErrorPermissionDenied)?"]
    SetPermissionDeniedResult["ToolResult{IsError: true, Content: 'Permission denied'}"]
    CancelSubsequentTools["Cancel all subsequent tool calls"]
    SetFinishPermissionDenied["finishMessage(ctx, &assistantMsg, FinishReasonPermissionDenied)"]
    BreakLoop["break loop"]
    
    SetToolResult["toolResults[i] = ToolResult{ToolCallID, Content, Metadata, IsError}"]
    
    OutLabel["out:"]
    CheckNoResults["len(toolResults) == 0?"]
    ReturnNoTools["return assistantMsg, nil, nil"]
    
    CreateToolMessage["messages.Create(background, assistantMsg.SessionID, CreateMessageParams{Role: Tool})"]
    ReturnWithToolMsg["return assistantMsg, &msg, err"]
    
    StreamAndHandle --> AddSessionContext
    AddSessionContext --> CallProviderStream
    CallProviderStream --> CreateAssistantMsg
    CreateAssistantMsg --> AddMessageContext
    
    AddMessageContext --> EventLoop
    EventLoop --> ProcessEvent
    ProcessEvent --> CheckProcessError
    CheckProcessError -->|"Yes"| FinishCanceled
    FinishCanceled --> ReturnError
    
    CheckProcessError -->|"No"| CheckContextDone
    CheckContextDone -->|"Yes"| FinishCanceledCtx
    FinishCanceledCtx --> ReturnCtxErr
    CheckContextDone -->|"No"| EventLoop
    
    EventLoop -->|"Done"| ToolCallLoop
    ToolCallLoop --> CheckToolCancellation
    CheckToolCancellation -->|"Yes"| CancelRemainingTools
    CancelRemainingTools --> GotoOut
    
    CheckToolCancellation -->|"No"| FindTool
    FindTool --> ToolNotFound
    ToolNotFound -->|"Yes"| CreateNotFoundResult
    CreateNotFoundResult --> SetToolResult
    
    ToolNotFound -->|"No"| ExecuteTool
    ExecuteTool --> CheckToolError
    CheckToolError -->|"Yes"| CheckPermissionDenied
    CheckPermissionDenied -->|"Yes"| SetPermissionDeniedResult
    SetPermissionDeniedResult --> CancelSubsequentTools
    CancelSubsequentTools --> SetFinishPermissionDenied
    SetFinishPermissionDenied --> BreakLoop
    
    CheckPermissionDenied -->|"No"| SetToolResult
    CheckToolError -->|"No"| SetToolResult
    SetToolResult --> ToolCallLoop
    
    BreakLoop --> OutLabel
    GotoOut --> OutLabel
    ToolCallLoop -->|"Done"| OutLabel
    OutLabel --> CheckNoResults
    CheckNoResults -->|"Yes"| ReturnNoTools
    CheckNoResults -->|"No"| CreateToolMessage
    CreateToolMessage --> ReturnWithToolMsg
```

Tool execution details:
- **Tool Lookup**: Iterates through `a.tools` to find tool by `toolCall.Name` matching `tool.Info().Name`
- **Permission Handling**: If `permission.ErrorPermissionDenied`, sets remaining tools as "canceled" and breaks loop
- **Context Cancellation**: Checks `ctx.Done()` before each tool execution
- **Tool Results**: Creates `message.ToolResult` for each tool call with `ToolCallID`, `Content`, `Metadata`, `IsError`
- **Message Creation**: Returns tool results as new message with `message.Tool` role

Sources: [internal/llm/agent/agent.go:322-438]()

## processEvent Method

The `processEvent()` method handles individual streaming events from the provider and updates the assistant message accordingly.

**processEvent Event Handling**

```mermaid
graph TB
    ProcessEvent["processEvent(ctx, sessionID, assistantMsg, event)"]
    
    CheckContextDone["ctx.Done()?"]
    ReturnCtxErr["return ctx.Err()"]
    
    SwitchEventType["switch event.Type"]
    
    EventThinkingDelta["provider.EventThinkingDelta"]
    AppendReasoning["assistantMsg.AppendReasoningContent(event.Content)"]
    UpdateMsgThinking["messages.Update(ctx, *assistantMsg)"]
    
    EventContentDelta["provider.EventContentDelta"]
    AppendContent["assistantMsg.AppendContent(event.Content)"]
    UpdateMsgContent["messages.Update(ctx, *assistantMsg)"]
    
    EventToolUseStart["provider.EventToolUseStart"]
    AddToolCall["assistantMsg.AddToolCall(*event.ToolCall)"]
    UpdateMsgToolStart["messages.Update(ctx, *assistantMsg)"]
    
    EventToolUseStop["provider.EventToolUseStop"]
    FinishToolCall["assistantMsg.FinishToolCall(event.ToolCall.ID)"]
    UpdateMsgToolStop["messages.Update(ctx, *assistantMsg)"]
    
    EventError["provider.EventError"]
    CheckCanceled["errors.Is(event.Error, context.Canceled)?"]
    LogCanceled["logging.InfoPersist('Event processing canceled')"]
    ReturnCanceled["return context.Canceled"]
    LogError["logging.ErrorPersist(event.Error)"]
    ReturnError["return event.Error"]
    
    EventComplete["provider.EventComplete"]
    SetToolCalls["assistantMsg.SetToolCalls(event.Response.ToolCalls)"]
    AddFinish["assistantMsg.AddFinish(event.Response.FinishReason)"]
    UpdateMsgComplete["messages.Update(ctx, *assistantMsg)"]
    TrackUsage["TrackUsage(ctx, sessionID, model, event.Response.Usage)"]
    
    ProcessEvent --> CheckContextDone
    CheckContextDone -->|"Yes"| ReturnCtxErr
    CheckContextDone -->|"No"| SwitchEventType
    
    SwitchEventType --> EventThinkingDelta
    EventThinkingDelta --> AppendReasoning
    AppendReasoning --> UpdateMsgThinking
    
    SwitchEventType --> EventContentDelta
    EventContentDelta --> AppendContent
    AppendContent --> UpdateMsgContent
    
    SwitchEventType --> EventToolUseStart
    EventToolUseStart --> AddToolCall
    AddToolCall --> UpdateMsgToolStart
    
    SwitchEventType --> EventToolUseStop
    EventToolUseStop --> FinishToolCall
    FinishToolCall --> UpdateMsgToolStop
    
    SwitchEventType --> EventError
    EventError --> CheckCanceled
    CheckCanceled -->|"Yes"| LogCanceled
    LogCanceled --> ReturnCanceled
    CheckCanceled -->|"No"| LogError
    LogError --> ReturnError
    
    SwitchEventType --> EventComplete
    EventComplete --> SetToolCalls
    SetToolCalls --> AddFinish
    AddFinish --> UpdateMsgComplete
    UpdateMsgComplete --> TrackUsage
```

Event types and their handling:
- `provider.EventThinkingDelta`: Reasoning content (extended thinking), appended via `AppendReasoningContent()`
- `provider.EventContentDelta`: Streaming text response, appended via `AppendContent()`
- `provider.EventToolUseStart`: New tool call, added via `AddToolCall()`
- `provider.EventToolUseStop`: Tool call complete, marked finished via `FinishToolCall()`
- `provider.EventError`: Error occurred, logged and returned
- `provider.EventComplete`: Stream finished, triggers `TrackUsage()` and sets final finish reason

Each event results in a message update via `messages.Update()` for real-time persistence.

Sources: [internal/llm/agent/agent.go:445-492]()

## Cancel Method and Busy State Management

The `Cancel()` method stops active requests by invoking stored cancellation functions. The agent tracks two types of cancellations:

```go
func (a *agent) Cancel(sessionID string) {
    // Cancel regular requests
    if cancelFunc, exists := a.activeRequests.LoadAndDelete(sessionID); exists {
        cancel()
    }
    // Also check for summarize requests
    if cancelFunc, exists := a.activeRequests.LoadAndDelete(sessionID + "-summarize"); exists {
        cancel()
    }
}
```

**Request State Management**

```mermaid
graph TB
    ActiveRequestsMap["activeRequests sync.Map"]
    
    StoreRegular["Store(sessionID, cancel)"]
    StoreSummarize["Store(sessionID+'-summarize', cancel)"]
    
    IsSessionBusy["IsSessionBusy(sessionID)"]
    LoadSession["activeRequests.Load(sessionID)"]
    
    IsBusy["IsBusy()"]
    RangeAll["activeRequests.Range(func(key, value))"]
    
    Cancel["Cancel(sessionID)"]
    LoadAndDeleteRegular["activeRequests.LoadAndDelete(sessionID)"]
    LoadAndDeleteSummarize["activeRequests.LoadAndDelete(sessionID+'-summarize')"]
    InvokeCancel["cancel()"]
    
    Run["Run()"]
    Summarize["Summarize()"]
    
    Run --> StoreRegular
    Summarize --> StoreSummarize
    
    StoreRegular --> ActiveRequestsMap
    StoreSummarize --> ActiveRequestsMap
    
    IsSessionBusy --> LoadSession
    LoadSession --> ActiveRequestsMap
    
    IsBusy --> RangeAll
    RangeAll --> ActiveRequestsMap
    
    Cancel --> LoadAndDeleteRegular
    Cancel --> LoadAndDeleteSummarize
    LoadAndDeleteRegular --> InvokeCancel
    LoadAndDeleteSummarize --> InvokeCancel
```

Busy state checking:
- `IsSessionBusy(sessionID)`: Checks if specific session has active request via `activeRequests.Load(sessionID)`
- `IsBusy()`: Checks if any session has active request via `activeRequests.Range()`
- Used by `Run()` to return `ErrSessionBusy` if session already processing
- Used by `Update()` to prevent model changes during active requests

Sources: [internal/llm/agent/agent.go:117-153]()

## Summarize Method

The `Summarize()` method compresses conversation history into a summary message, enabling context window management at scale.

**Summarize Execution Flow**

```mermaid
graph TB
    Summarize["Summarize(ctx, sessionID)"]
    
    CheckProvider["summarizeProvider == nil?"]
    ReturnError["return error('summarize provider not available')"]
    
    CheckBusy["IsSessionBusy(sessionID)?"]
    ReturnBusy["return ErrSessionBusy"]
    
    CreateContext["summarizeCtx, cancel := context.WithCancel(ctx)"]
    StoreCancel["activeRequests.Store(sessionID+'-summarize', cancel)"]
    LaunchGoroutine["go func()"]
    
    PublishStart["Publish AgentEvent{Progress: 'Starting summarization...'}"]
    ListMessages["messages.List(summarizeCtx, sessionID)"]
    CheckEmpty["len(msgs) == 0?"]
    PublishNoMessages["Publish error('no messages to summarize')"]
    
    PublishAnalyzing["Publish AgentEvent{Progress: 'Analyzing conversation...'}"]
    CreatePrompt["Create summarize prompt message"]
    AppendPrompt["msgsWithPrompt := append(msgs, promptMsg)"]
    
    PublishGenerating["Publish AgentEvent{Progress: 'Generating summary...'}"]
    CallProvider["summarizeProvider.SendMessages(ctx, msgsWithPrompt, emptyTools)"]
    CheckProviderError["err != nil?"]
    PublishError["Publish error"]
    
    TrimSummary["summary := strings.TrimSpace(response.Content)"]
    CheckEmptySummary["summary == ''?"]
    PublishEmptyError["Publish error('empty summary returned')"]
    
    PublishCreating["Publish AgentEvent{Progress: 'Creating new session...'}"]
    GetOldSession["sessions.Get(ctx, sessionID)"]
    CreateSummaryMsg["messages.Create(ctx, oldSession.ID, CreateMessageParams{Role: Assistant})"]
    
    UpdateSession["oldSession.SummaryMessageID = msg.ID"]
    UpdateTokens["oldSession.CompletionTokens = response.Usage.OutputTokens"]
    CalculateCost["Calculate cost from usage"]
    UpdateCost["oldSession.Cost += cost"]
    SaveSession["sessions.Save(ctx, oldSession)"]
    
    PublishComplete["Publish AgentEvent{SessionID: oldSession.ID, Done: true}"]
    DeleteRequest["activeRequests.Delete(sessionID+'-summarize')"]
    
    Summarize --> CheckProvider
    CheckProvider -->|"Yes"| ReturnError
    CheckProvider -->|"No"| CheckBusy
    CheckBusy -->|"Yes"| ReturnBusy
    CheckBusy -->|"No"| CreateContext
    
    CreateContext --> StoreCancel
    StoreCancel --> LaunchGoroutine
    
    LaunchGoroutine --> PublishStart
    PublishStart --> ListMessages
    ListMessages --> CheckEmpty
    CheckEmpty -->|"Yes"| PublishNoMessages
    CheckEmpty -->|"No"| PublishAnalyzing
    
    PublishAnalyzing --> CreatePrompt
    CreatePrompt --> AppendPrompt
    AppendPrompt --> PublishGenerating
    
    PublishGenerating --> CallProvider
    CallProvider --> CheckProviderError
    CheckProviderError -->|"Yes"| PublishError
    CheckProviderError -->|"No"| TrimSummary
    
    TrimSummary --> CheckEmptySummary
    CheckEmptySummary -->|"Yes"| PublishEmptyError
    CheckEmptySummary -->|"No"| PublishCreating
    
    PublishCreating --> GetOldSession
    GetOldSession --> CreateSummaryMsg
    CreateSummaryMsg --> UpdateSession
    UpdateSession --> UpdateTokens
    UpdateTokens --> CalculateCost
    CalculateCost --> UpdateCost
    UpdateCost --> SaveSession
    SaveSession --> PublishComplete
    PublishComplete --> DeleteRequest
```

The summarization process:
1. **Validation**: Checks `summarizeProvider` exists and session not busy
2. **Message Loading**: Retrieves all messages via `messages.List()`
3. **Prompt Creation**: Appends system prompt: "Provide a detailed but concise summary..."
4. **LLM Call**: Invokes `summarizeProvider.SendMessages()` without tools
5. **Summary Storage**: Creates assistant message with `message.FinishReasonEndTurn`
6. **Session Update**: Sets `session.SummaryMessageID` to new message ID
7. **Cost Tracking**: Calculates and adds summarization cost to session

Subsequent requests to this session will truncate message history to start from the summary message via `processGeneration()`.

Sources: [internal/llm/agent/agent.go:535-704]()

## Update Method and Usage Tracking

The `Update()` method allows dynamic model switching for an agent:

```go
func (a *agent) Update(agentName config.AgentName, modelID models.ModelID) (models.Model, error) {
    if a.IsBusy() {
        return models.Model{}, fmt.Errorf("cannot change model while processing requests")
    }
    config.UpdateAgentModel(agentName, modelID)
    provider, err := createAgentProvider(agentName)
    a.provider = provider
    return a.provider.Model(), nil
}
```

The `TrackUsage()` method records token consumption and costs after each LLM response:

**Usage Tracking and Cost Calculation**

```mermaid
graph TB
    TrackUsage["TrackUsage(ctx, sessionID, model, usage)"]
    
    GetSession["sessions.Get(ctx, sessionID)"]
    
    CalcCacheCost["model.CostPer1MInCached/1e6 * usage.CacheCreationTokens"]
    CalcCacheReadCost["model.CostPer1MOutCached/1e6 * usage.CacheReadTokens"]
    CalcInputCost["model.CostPer1MIn/1e6 * usage.InputTokens"]
    CalcOutputCost["model.CostPer1MOut/1e6 * usage.OutputTokens"]
    
    SumCosts["cost = cacheCost + cacheReadCost + inputCost + outputCost"]
    
    UpdateSessionCost["sess.Cost += cost"]
    UpdateCompletionTokens["sess.CompletionTokens = usage.OutputTokens + usage.CacheReadTokens"]
    UpdatePromptTokens["sess.PromptTokens = usage.InputTokens + usage.CacheCreationTokens"]
    
    SaveSession["sessions.Save(ctx, sess)"]
    
    TrackUsage --> GetSession
    GetSession --> CalcCacheCost
    GetSession --> CalcCacheReadCost
    GetSession --> CalcInputCost
    GetSession --> CalcOutputCost
    
    CalcCacheCost --> SumCosts
    CalcCacheReadCost --> SumCosts
    CalcInputCost --> SumCosts
    CalcOutputCost --> SumCosts
    
    SumCosts --> UpdateSessionCost
    UpdateSessionCost --> UpdateCompletionTokens
    UpdateCompletionTokens --> UpdatePromptTokens
    UpdatePromptTokens --> SaveSession
```

Token usage components from `provider.TokenUsage`:
- `InputTokens`: Non-cached input tokens
- `OutputTokens`: Generated response tokens
- `CacheCreationTokens`: Tokens written to cache (e.g., Anthropic prompt caching)
- `CacheReadTokens`: Tokens read from cache

Cost calculation uses model-specific pricing from `models.Model`:
- `CostPer1MIn`: Price per 1M input tokens
- `CostPer1MOut`: Price per 1M output tokens
- `CostPer1MInCached`: Price per 1M cache creation tokens
- `CostPer1MOutCached`: Price per 1M cache read tokens

Sources: [internal/llm/agent/agent.go:494-514](), [internal/llm/agent/agent.go:516-533]()

## AgentEvent Structure and Publishing

The `AgentEvent` struct provides typed events for agent state changes:

```go
type AgentEvent struct {
    Type    AgentEventType      // error, response, summarize
    Message message.Message     // Final message for response events
    Error   error              // Error details
    SessionID string            // For summarize events
    Progress  string            // Progress updates during summarize
    Done      bool              // Completion flag
}
```

Event types:
- `AgentEventTypeError`: Contains `Error` field with failure details
- `AgentEventTypeResponse`: Contains `Message` field with final assistant message
- `AgentEventTypeSummarize`: Contains `Progress` and `SessionID` for summarization updates

Events are published via the embedded `*pubsub.Broker[AgentEvent]` which the TUI subscribes to for real-time updates.

Sources: [internal/llm/agent/agent.go:29-46](), [cmd/root.go:249-259]()

## Session and State Management

Agents maintain state through session management and active request tracking:

```mermaid
graph TB
    subgraph "Session State"
        SessionService["session.Service"]
        MessageService["message.Service"]
        SessionBusy["IsSessionBusy()"]
        ActiveRequests["activeRequests sync.Map"]
    end
    
    subgraph "Request Management"
        ContextCancel["context.CancelFunc"]
        RequestTracking["sessionID -> cancel function"]
        SummarizeTracking["sessionID-summarize -> cancel function"]
        RequestCleanup["activeRequests.Delete()"]
    end
    
    subgraph "Session Operations"
        GetSession["sessions.Get()"]
        SaveSession["sessions.Save()"]
        CreateMessage["messages.Create()"]
        UpdateMessage["messages.Update()"]
        ListMessages["messages.List()"]
    end
    
    subgraph "Usage Tracking"
        TrackUsage["TrackUsage()"]
        TokenUsage["provider.TokenUsage"]
        CostCalculation["Cost calculation"]
        SessionCost["sess.Cost += cost"]
    end
    
    SessionService --> GetSession
    SessionService --> SaveSession
    MessageService --> CreateMessage
    MessageService --> UpdateMessage
    MessageService --> ListMessages
    
    ActiveRequests --> RequestTracking
    ActiveRequests --> SummarizeTracking
    RequestTracking --> ContextCancel
    RequestCleanup --> ContextCancel
    
    TrackUsage --> TokenUsage
    TokenUsage --> CostCalculation
    CostCalculation --> SessionCost
```

The system tracks:
- **Active Requests**: Using `sync.Map` to store cancellation functions
- **Session Busy State**: Preventing concurrent requests on the same session
- **Usage Metrics**: Token consumption and cost calculation
- **Message History**: Conversation context and summarization state

Sources: [internal/llm/agent/agent.go:117-153](), [internal/llm/agent/agent.go:479-499](), [internal/llm/agent/agent.go:249-265]()

---

# Page: Prompt Generation

# Prompt Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/schema/main.go](cmd/schema/main.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/llm/models/vertexai.go](internal/llm/models/vertexai.go)
- [internal/llm/prompt/prompt.go](internal/llm/prompt/prompt.go)
- [internal/llm/provider/vertexai.go](internal/llm/provider/vertexai.go)

</details>



The prompt generation system constructs customized system prompts for AI agents by combining base prompt templates with project-specific context files. The system is implemented in [internal/llm/prompt/prompt.go]() and integrates with the configuration system to locate and load context files.

## Overview

The prompt generation system provides the `GetAgentPrompt()` function, which selects agent-specific base prompts and optionally enriches them with project context. For `AgentCoder` and `AgentTask` agents, the system loads content from configured context paths (e.g., `.cursorrules`, `CLAUDE.md`) and appends it to the base prompt. Context loading uses a `sync.Once` pattern for efficient caching across multiple invocations.

*Sources: [internal/llm/prompt/prompt.go:15-39]()*

## GetAgentPrompt Function

The `GetAgentPrompt(agentName config.AgentName, provider models.ModelProvider)` function serves as the main entry point for prompt generation. It performs agent-based prompt selection and conditional context injection.

**Prompt Generation Flow Diagram**

```mermaid
flowchart TD
    Start["GetAgentPrompt(agentName, provider)"] --> Switch{"switch agentName"}
    
    Switch -->|"config.AgentCoder"| CoderPrompt["basePrompt = CoderPrompt(provider)"]
    Switch -->|"config.AgentTitle"| TitlePrompt["basePrompt = TitlePrompt(provider)"]
    Switch -->|"config.AgentTask"| TaskPrompt["basePrompt = TaskPrompt(provider)"]
    Switch -->|"config.AgentSummarizer"| SummarizerPrompt["basePrompt = SummarizerPrompt(provider)"]
    Switch -->|"default"| DefaultPrompt["basePrompt = 'You are a helpful assistant'"]
    
    CoderPrompt --> ContextCheck{"agentName == AgentCoder<br/>|| agentName == AgentTask"}
    TaskPrompt --> ContextCheck
    TitlePrompt --> ReturnBase["return basePrompt"]
    SummarizerPrompt --> ReturnBase
    DefaultPrompt --> ReturnBase
    
    ContextCheck -->|"true"| GetContext["contextContent = getContextFromPaths()"]
    ContextCheck -->|"false"| ReturnBase
    
    GetContext --> CheckEmpty{"contextContent != ''"}
    CheckEmpty -->|"true"| Combine["return fmt.Sprintf('%s\n\n# Project-Specific Context\n...\n%s',<br/>basePrompt, contextContent)"]
    CheckEmpty -->|"false"| ReturnBase
    
    Combine --> End["return string"]
    ReturnBase --> End
```

*Sources: [internal/llm/prompt/prompt.go:15-39]()*

### Agent-Specific Base Prompts

Each agent type has a dedicated prompt function that returns provider-specific instructions:

| Agent Type | Function | Context Injection |
|-----------|----------|------------------|
| `config.AgentCoder` | `CoderPrompt(provider)` | Yes |
| `config.AgentTask` | `TaskPrompt(provider)` | Yes |
| `config.AgentTitle` | `TitlePrompt(provider)` | No |
| `config.AgentSummarizer` | `SummarizerPrompt(provider)` | No |

The `provider` parameter allows prompt functions to customize instructions based on the LLM provider (e.g., `models.ProviderAnthropic`, `models.ProviderOpenAI`).

*Sources: [internal/llm/prompt/prompt.go:15-28]()*

## Context Injection System

Context injection loads project-specific instruction files and appends them to base prompts for `AgentCoder` and `AgentTask`. The system uses concurrent file processing and `sync.Once` caching to ensure efficient context loading.

### Context Loading Architecture

**Context Loading Sequence Diagram**

```mermaid
sequenceDiagram
    participant GP as "GetAgentPrompt()"
    participant GCP as "getContextFromPaths()"
    participant Once as "onceContext sync.Once"
    participant PCP as "processContextPaths()"
    participant Config as "config.Get()"
    
    GP->>GCP: Call for context
    GCP->>Once: Do() - ensures single execution
    Once->>Config: Get()
    Config-->>Once: cfg.WorkingDir, cfg.ContextPaths
    Once->>PCP: processContextPaths(workDir, contextPaths)
    PCP-->>Once: contextContent string
    Once->>GCP: Store in contextContent var
    GCP-->>GP: Return cached contextContent
```

*Sources: [internal/llm/prompt/prompt.go:41-58]()*

### Concurrent Path Processing

The `processContextPaths(workDir string, paths []string)` function uses goroutines to process multiple context paths concurrently, with synchronization to prevent duplicate file processing.

**Path Processing Flow Diagram**

```mermaid
flowchart TD
    Start["processContextPaths(workDir, paths)"] --> Init["Initialize:<br/>sync.WaitGroup wg<br/>resultCh chan string<br/>processedFiles map[string]bool<br/>processedMutex sync.Mutex"]
    
    Init --> Loop["for _, path := range paths"]
    Loop --> AddWG["wg.Add(1)"]
    AddWG --> Goroutine["go func(p string)"]
    
    Goroutine --> CheckSuffix{"strings.HasSuffix(p, '/')"}
    CheckSuffix -->|"true"| WalkDir["filepath.WalkDir(filepath.Join(workDir, p))"]
    CheckSuffix -->|"false"| BuildPath["fullPath = filepath.Join(workDir, p)"]
    
    WalkDir --> FileEntry["For each file entry"]
    FileEntry --> LockCheck1["processedMutex.Lock()"]
    BuildPath --> LockCheck2["processedMutex.Lock()"]
    
    LockCheck1 --> Check1{"processedFiles[lowerPath]?"}
    LockCheck2 --> Check2{"processedFiles[lowerPath]?"}
    
    Check1 -->|"true"| Unlock1["processedMutex.Unlock()<br/>Skip file"]
    Check1 -->|"false"| Mark1["processedFiles[lowerPath] = true<br/>processedMutex.Unlock()"]
    
    Check2 -->|"true"| Unlock2["processedMutex.Unlock()<br/>Skip file"]
    Check2 -->|"false"| Mark2["processedFiles[lowerPath] = true<br/>processedMutex.Unlock()"]
    
    Mark1 --> Process1["result = processFile(path)"]
    Mark2 --> Process2["result = processFile(fullPath)"]
    
    Process1 --> SendCh1["resultCh <- result"]
    Process2 --> SendCh2["resultCh <- result"]
    
    SendCh1 --> Done["wg.Done()"]
    SendCh2 --> Done
    Unlock1 --> Done
    Unlock2 --> Done
    
    Done --> WaitClose["go func() { wg.Wait(); close(resultCh) }"]
    WaitClose --> Collect["Collect results from resultCh"]
    Collect --> Join["strings.Join(results, '\n')"]
    Join --> Return["return combined string"]
```

*Sources: [internal/llm/prompt/prompt.go:60-129]()*

### File Processing

The `processFile(filePath string)` function reads file content and formats it with a path header:

```go
func processFile(filePath string) string {
    content, err := os.ReadFile(filePath)
    if err != nil {
        return ""  // Silent error handling - returns empty string
    }
    return "# From:" + filePath + "\n" + string(content)
}
```

Files that cannot be read (permissions, not found, etc.) are silently skipped, allowing the prompt generation to continue with available context files.

*Sources: [internal/llm/prompt/prompt.go:131-137]()*

## Configuration Integration

### Default Context Paths

Context paths are configured via `config.Config.ContextPaths` with defaults defined in `defaultContextPaths`:

| Path Pattern | Description |
|-------------|-------------|
| `.github/copilot-instructions.md` | GitHub Copilot instructions |
| `.cursorrules` | Cursor IDE rules file |
| `.cursor/rules/` | Cursor IDE rules directory |
| `CLAUDE.md` | Claude-specific instructions |
| `CLAUDE.local.md` | Local Claude instructions (gitignored) |
| `opencode.md` | OpenCode instructions (lowercase) |
| `opencode.local.md` | Local OpenCode instructions (lowercase) |
| `OpenCode.md` | OpenCode instructions (title case) |
| `OpenCode.local.md` | Local OpenCode instructions (title case) |
| `OPENCODE.md` | OpenCode instructions (uppercase) |
| `OPENCODE.local.md` | Local OpenCode instructions (uppercase) |

These paths are relative to `config.Config.WorkingDir`. Paths ending with `/` are treated as directories and are recursively walked. Multiple case variants allow cross-platform compatibility and user preference.

*Sources: [internal/config/config.go:108-120]()*

### Configuration Schema

The `contextPaths` configuration field is defined in the JSON schema generated by [cmd/schema/main.go]():

```json
{
  "contextPaths": {
    "type": "array",
    "description": "Context paths for the application",
    "items": {
      "type": "string"
    },
    "default": [
      ".github/copilot-instructions.md",
      ".cursorrules",
      ".cursor/rules/",
      "CLAUDE.md",
      "CLAUDE.local.md",
      "opencode.md",
      "opencode.local.md",
      "OpenCode.md",
      "OpenCode.local.md",
      "OPENCODE.md",
      "OPENCODE.local.md"
    ]
  }
}
```

Users can override `contextPaths` in their configuration file (`~/.opencode.json` or `./.opencode.json`) to customize which files are loaded as context.

*Sources: [cmd/schema/main.go:80-99]()*

## Prompt Assembly

The final prompt combines the base prompt with formatted context content using a specific template format.

**Prompt Assembly Diagram**

```mermaid
flowchart LR
    BasePrompt["Base Prompt<br/>(from CoderPrompt/TaskPrompt)"] --> Combine["fmt.Sprintf()"]
    
    ContextHeader["'# Project-Specific Context\nMake sure to follow...'"] --> Combine
    
    ContextContent["Context Content<br/>(from getContextFromPaths)"] --> Combine
    
    Combine --> FinalPrompt["Final Prompt String:<br/>basePrompt + '\n\n' +<br/>header + contextContent"]
    
    FinalPrompt --> LLMProvider["Delivered to LLM Provider"]
```

The assembly format is:

```
{basePrompt}

# Project-Specific Context
Make sure to follow the instructions in the context below
{contextContent}
```

*Sources: [internal/llm/prompt/prompt.go:30-36]()*

## Provider-Specific Customization

The `models.ModelProvider` parameter passed to prompt functions enables provider-specific prompt customization. This allows different instruction formats for different LLM providers while maintaining a unified interface.

**Provider Integration Diagram**

```mermaid
flowchart TD
    Agent["agent.Service"] --> GetPrompt["GetAgentPrompt(agentName, provider)"]
    
    Model["Model from config"] --> Provider["models.ModelProvider<br/>(e.g., ProviderAnthropic,<br/>ProviderOpenAI)"]
    
    Provider --> GetPrompt
    
    GetPrompt --> PromptFunc{"Prompt Function"}
    
    PromptFunc --> CoderPrompt["CoderPrompt(provider)"]
    PromptFunc --> TitlePrompt["TitlePrompt(provider)"]
    PromptFunc --> TaskPrompt["TaskPrompt(provider)"]
    PromptFunc --> SummarizerPrompt["SummarizerPrompt(provider)"]
    
    CoderPrompt --> ProviderSwitch{"Provider-specific<br/>instructions?"}
    TitlePrompt --> ProviderSwitch
    TaskPrompt --> ProviderSwitch
    SummarizerPrompt --> ProviderSwitch
    
    ProviderSwitch --> CustomPrompt["Return customized prompt<br/>for provider"]
```

Provider-specific prompts can adjust instruction style, formatting preferences, and capability descriptions to match each LLM's strengths and expected input format.

*Sources: [internal/llm/prompt/prompt.go:15](), [internal/llm/models/vertexai.go:1-10]()*

## Concurrency and Caching

### Sync.Once Caching

The `getContextFromPaths()` function uses `sync.Once` to ensure context is loaded only once per application lifecycle:

```go
var (
    onceContext    sync.Once
    contextContent string
)

func getContextFromPaths() string {
    onceContext.Do(func() {
        var (
            cfg          = config.Get()
            workDir      = cfg.WorkingDir
            contextPaths = cfg.ContextPaths
        )
        contextContent = processContextPaths(workDir, contextPaths)
    })
    return contextContent
}
```

This pattern provides efficient caching across multiple agent invocations within a single session. The context is loaded once on first call and reused for subsequent prompts.

*Sources: [internal/llm/prompt/prompt.go:41-58]()*

### Concurrent File Processing

The `processContextPaths()` function uses the following concurrency primitives:

| Primitive | Purpose |
|-----------|---------|
| `sync.WaitGroup` | Wait for all path processing goroutines to complete |
| `chan string` | Collect processed file content from goroutines |
| `sync.Mutex` | Protect `processedFiles` map from concurrent access |
| `map[string]bool` | Track processed files (case-insensitive) to avoid duplicates |

Each context path is processed in a separate goroutine. Directory paths use `filepath.WalkDir()` to recursively process all files. The system ensures case-insensitive duplicate detection by storing lowercase file paths in the `processedFiles` map.

*Sources: [internal/llm/prompt/prompt.go:60-129]()*

## Error Handling and Resilience

The system implements graceful error handling for file reading operations and provides fallback behavior when context files are unavailable.

### File Processing Error Handling

The `processFile` function handles file reading errors by returning an empty string, allowing the prompt generation to continue even when some context files are inaccessible.

```go
func processFile(filePath string) string {
    content, err := os.ReadFile(filePath)
    if err != nil {
        return ""
    }
    return "# From:" + filePath + "\n" + string(content)
}
```

*Sources: [internal/llm/prompt/prompt.go:131-137]()*

## Integration with Model Providers

The prompt generation system accepts a `models.ModelProvider` parameter, allowing for provider-specific prompt customization when needed. This enables different prompt strategies for different LLM providers while maintaining a consistent interface.

*Sources: [internal/llm/prompt/prompt.go:15](), [internal/llm/models/vertexai.go:1-10]()*

---

# Page: Terminal UI System

# Terminal UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/root.go](cmd/root.go)
- [internal/app/app.go](internal/app/app.go)
- [internal/tui/tui.go](internal/tui/tui.go)

</details>



This document covers the Terminal User Interface (TUI) system, which provides the primary interactive interface for OpenCode. The TUI system is built on the Bubble Tea framework and orchestrates pages, dialogs, and components to create a cohesive terminal-based user experience. For information about specific chat interface components, see [Chat Interface](#5). For details about dialog implementations, see [Dialog System](#5.2).

## Architecture Overview

The TUI system serves as the primary user interface layer in OpenCode's architecture, sitting between the user and the core application logic. It implements the Model-View-Update pattern through the Bubble Tea framework.

### TUI System Architecture

```mermaid
graph TB
    subgraph "TUI Framework Layer"
        BubbleTea["tea.Program"]
        appModel["appModel"]
    end
    
    subgraph "Page Management"
        PageManager["Page System"]
        ChatPage["page.ChatPage"]
        LogsPage["page.LogsPage"]
        currentPage["currentPage PageID"]
        loadedPages["loadedPages map"]
    end
    
    subgraph "Dialog System"
        PermissionDialog["dialog.PermissionDialogCmp"]
        SessionDialog["dialog.SessionDialog"]
        ModelDialog["dialog.ModelDialog"]
        CommandDialog["dialog.CommandDialog"]
        InitDialog["dialog.InitDialogCmp"]
        ThemeDialog["dialog.ThemeDialog"]
        FilepickerDialog["dialog.FilepickerCmp"]
        MultiArgumentsDialog["dialog.MultiArgumentsDialogCmp"]
    end
    
    subgraph "Core Components"
        StatusCmp["core.StatusCmp"]
        HelpCmp["dialog.HelpCmp"]
        QuitDialog["dialog.QuitDialog"]
    end
    
    subgraph "Key Management"
        keyMap["keyMap struct"]
        KeyBindings["Key Bindings"]
    end
    
    subgraph "External Integration"
        AppCore["app.App"]
        PubSubSystem["pubsub.Event"]
        PermissionSystem["permission.PermissionRequest"]
    end

    BubbleTea --> appModel
    appModel --> PageManager
    appModel --> StatusCmp
    appModel --> keyMap
    
    PageManager --> ChatPage
    PageManager --> LogsPage
    PageManager --> currentPage
    PageManager --> loadedPages
    
    appModel --> PermissionDialog
    appModel --> SessionDialog
    appModel --> ModelDialog
    appModel --> CommandDialog
    appModel --> InitDialog
    appModel --> ThemeDialog
    appModel --> FilepickerDialog
    appModel --> MultiArgumentsDialog
    
    appModel --> HelpCmp
    appModel --> QuitDialog
    
    keyMap --> KeyBindings
    
    appModel --> AppCore
    appModel --> PubSubSystem
    PermissionDialog --> PermissionSystem
    
    style appModel fill:#e1f5fe
    style PageManager fill:#e8f5e8
    style StatusCmp fill:#fff3e0
```

Sources: [internal/tui/tui.go:1-966]()

## Core TUI Model

The `appModel` struct serves as the central orchestrator for the entire TUI system, implementing the Bubble Tea `tea.Model` interface with `Init()`, `Update()`, and `View()` methods.

### appModel Structure

```mermaid
graph TB
    subgraph "Core Fields"
        widthHeight["width, height int"]
        currentPage["currentPage page.PageID"]
        previousPage["previousPage page.PageID"] 
        pages["pages map[page.PageID]tea.Model"]
        loadedPages["loadedPages map[page.PageID]bool"]
        app["app *app.App"]
        selectedSession["selectedSession session.Session"]
        status["status core.StatusCmp"]
    end
    
    subgraph "Dialog Boolean Flags"
        showPermissions["showPermissions bool"]
        showHelp["showHelp bool"]
        showQuit["showQuit bool"]
        showSessionDialog["showSessionDialog bool"]
        showCommandDialog["showCommandDialog bool"]
        showModelDialog["showModelDialog bool"]
        showInitDialog["showInitDialog bool"]
        showFilepicker["showFilepicker bool"]
        showThemeDialog["showThemeDialog bool"]
        showMultiArgumentsDialog["showMultiArgumentsDialog bool"]
    end
    
    subgraph "Dialog Component Instances"
        permissions["permissions dialog.PermissionDialogCmp"]
        help["help dialog.HelpCmp"]
        quit["quit dialog.QuitDialog"]
        sessionDialog["sessionDialog dialog.SessionDialog"]
        commandDialog["commandDialog dialog.CommandDialog"]
        modelDialog["modelDialog dialog.ModelDialog"]
        initDialog["initDialog dialog.InitDialogCmp"]
        filepicker["filepicker dialog.FilepickerCmp"]
        themeDialog["themeDialog dialog.ThemeDialog"]
        multiArgumentsDialog["multiArgumentsDialog dialog.MultiArgumentsDialogCmp"]
    end
    
    subgraph "Session Management"
        isCompacting["isCompacting bool"]
        compactingMessage["compactingMessage string"]
        commands["commands []dialog.Command"]
    end

    currentPage --> pages
    previousPage --> pages
    pages --> loadedPages
    
    showPermissions --> permissions
    showHelp --> help
    showQuit --> quit
    showSessionDialog --> sessionDialog
    showCommandDialog --> commandDialog
    showModelDialog --> modelDialog
    showInitDialog --> initDialog
    showFilepicker --> filepicker
    showThemeDialog --> themeDialog
    showMultiArgumentsDialog --> multiArgumentsDialog
    
    isCompacting --> compactingMessage
    
    style app fill:#e1f5fe
    style pages fill:#e8f5e8
    style commands fill:#fff3e0
```

The `appModel` maintains state for all dialogs using boolean flags that control visibility, while keeping instances of each dialog component. This pattern allows for efficient memory usage and state preservation across dialog show/hide cycles.

Sources: [internal/tui/tui.go:98-141]()

## Page System

The TUI uses a page-based navigation system where each page represents a distinct view or functionality area. Pages are managed through the `page.PageID` enumeration and loaded on-demand.

### Page Lifecycle Management

```mermaid
graph TB
    subgraph "Page Initialization"
        NewTUI["New() function"]
        CreatePages["Create pages map"]
        RegisterPages["Register ChatPage, LogsPage"]
        SetStartPage["Set startPage = page.ChatPage"]
    end
    
    subgraph "Page Loading"
        moveToPage["moveToPage(pageID)"]
        CheckLoaded["Check loadedPages[pageID]"]
        InitPage["Call page.Init()"]
        SetLoadedFlag["Set loadedPages[pageID] = true"]
        UpdateCurrentPage["Update currentPage, previousPage"]
        SetSize["Call SetSize() if Sizeable"]
    end
    
    subgraph "Page Update Cycle"
        HandleMessage["Update() receives tea.Msg"]
        UpdateCurrentPage2["Update pages[currentPage]"]
        ReturnCmd["Return tea.Cmd"]
    end
    
    subgraph "Page Rendering"
        ViewCall["View() called"]
        RenderCurrentPage["pages[currentPage].View()"]
        AddStatusBar["Append status.View()"]
        JoinVertical["lipgloss.JoinVertical()"]
    end

    NewTUI --> CreatePages
    CreatePages --> RegisterPages
    RegisterPages --> SetStartPage
    
    moveToPage --> CheckLoaded
    CheckLoaded -->|Not Loaded| InitPage
    CheckLoaded -->|Already Loaded| UpdateCurrentPage
    InitPage --> SetLoadedFlag
    SetLoadedFlag --> UpdateCurrentPage
    UpdateCurrentPage --> SetSize
    
    HandleMessage --> UpdateCurrentPage2
    UpdateCurrentPage2 --> ReturnCmd
    
    ViewCall --> RenderCurrentPage
    RenderCurrentPage --> AddStatusBar
    AddStatusBar --> JoinVertical
    
    style moveToPage fill:#e1f5fe
    style HandleMessage fill:#e8f5e8
    style ViewCall fill:#fff3e0
```

The page system prevents navigation when the `CoderAgent` is busy, ensuring that long-running AI operations don't get interrupted by accidental page switches.

Sources: [internal/tui/tui.go:680-700](), [internal/tui/tui.go:702-708](), [internal/tui/tui.go:901-965]()

## Dialog System

The TUI implements a comprehensive dialog system with multiple overlay dialogs that can be shown simultaneously. Each dialog is managed through boolean state flags and renders as an overlay using the `layout.PlaceOverlay` function.

### Dialog Management Architecture

| Dialog Type | State Flag | Component | Purpose |
|-------------|------------|-----------|---------|
| Permission | `showPermissions` | `dialog.PermissionDialogCmp` | Tool access approval |
| Session | `showSessionDialog` | `dialog.SessionDialog` | Session switching |
| Command | `showCommandDialog` | `dialog.CommandDialog` | Custom command execution |
| Model | `showModelDialog` | `dialog.ModelDialog` | LLM model selection |
| Init | `showInitDialog` | `dialog.InitDialogCmp` | Project initialization |
| Theme | `showThemeDialog` | `dialog.ThemeDialog` | Theme switching |
| Filepicker | `showFilepicker` | `dialog.FilepickerCmp` | File selection |
| Multi-Arguments | `showMultiArgumentsDialog` | `dialog.MultiArgumentsDialogCmp` | Command argument input |
| Help | `showHelp` | `dialog.HelpCmp` | Keyboard shortcuts |
| Quit | `showQuit` | `dialog.QuitDialog` | Quit confirmation |

### Dialog Rendering Pipeline

```mermaid
graph TB
    subgraph "Base View Construction"
        RenderCurrentPage["pages[currentPage].View()"]
        AddStatusBar["Append status.View()"]
        CreateBaseView["lipgloss.JoinVertical()"]
    end
    
    subgraph "Dialog Overlay System"
        CheckPermissions["if showPermissions"]
        CheckFilepicker["if showFilepicker"]
        CheckCompacting["if isCompacting"]
        CheckHelp["if showHelp"]
        CheckQuit["if showQuit"]
        CheckSession["if showSessionDialog"]
        CheckModel["if showModelDialog"]
        CheckCommand["if showCommandDialog"]
        CheckInit["if showInitDialog"]
        CheckTheme["if showThemeDialog"]
        CheckMultiArgs["if showMultiArgumentsDialog"]
    end
    
    subgraph "Overlay Placement"
        CalcPosition["Calculate center position"]
        PlaceOverlay["layout.PlaceOverlay()"]
        UpdateView["Update appView"]
    end

    RenderCurrentPage --> AddStatusBar
    AddStatusBar --> CreateBaseView
    
    CreateBaseView --> CheckPermissions
    CheckPermissions --> CheckFilepicker
    CheckFilepicker --> CheckCompacting
    CheckCompacting --> CheckHelp
    CheckHelp --> CheckQuit
    CheckQuit --> CheckSession
    CheckSession --> CheckModel
    CheckModel --> CheckCommand
    CheckCommand --> CheckInit
    CheckInit --> CheckTheme
    CheckTheme --> CheckMultiArgs
    
    CheckPermissions -->|true| CalcPosition
    CheckFilepicker -->|true| CalcPosition
    CheckCompacting -->|true| CalcPosition
    CheckHelp -->|true| CalcPosition
    CheckQuit -->|true| CalcPosition
    CheckSession -->|true| CalcPosition
    CheckModel -->|true| CalcPosition
    CheckCommand -->|true| CalcPosition
    CheckInit -->|true| CalcPosition
    CheckTheme -->|true| CalcPosition
    CheckMultiArgs -->|true| CalcPosition
    
    CalcPosition --> PlaceOverlay
    PlaceOverlay --> UpdateView
    
    style CreateBaseView fill:#e1f5fe
    style PlaceOverlay fill:#e8f5e8
```

Each dialog follows a consistent pattern: check the state flag, render the dialog component, calculate center position, and place as overlay using `layout.PlaceOverlay`.

Sources: [internal/tui/tui.go:702-899](), [internal/tui/tui.go:711-896]()

## Event Handling and Message Passing

The TUI system handles various message types through the `Update()` method, implementing a comprehensive event routing system that coordinates between different components and external systems.

### Message Flow Architecture

```mermaid
graph TB
    subgraph "External Messages"
        WindowSizeMsg["tea.WindowSizeMsg"]
        KeyMsg["tea.KeyMsg"]
        PubSubEvents["pubsub.Event[T]"]
        LogMessages["pubsub.Event[logging.LogMessage]"]
        PermissionRequests["pubsub.Event[permission.PermissionRequest]"]
        AgentEvents["pubsub.Event[agent.AgentEvent]"]
        SessionEvents["pubsub.Event[session.Session]"]
    end
    
    subgraph "Internal Messages"
        PageChangeMsg["page.PageChangeMsg"]
        DialogCloseMsg["dialog.Close*Msg"]
        DialogActionMsg["dialog.*ActionMsg"]
        InfoMsg["util.InfoMsg"]
        ClearStatusMsg["util.ClearStatusMsg"]
    end
    
    subgraph "Message Processing"
        UpdateMethod["appModel.Update()"]
        MessageRouter["Message Type Switch"]
        ComponentUpdate["Component.Update()"]
        StateUpdate["Update appModel state"]
        CommandGeneration["Generate tea.Cmd"]
    end
    
    subgraph "Component Propagation"
        StatusUpdate["status.Update()"]
        PageUpdate["pages[currentPage].Update()"]
        DialogUpdates["dialog*.Update()"]
    end

    WindowSizeMsg --> UpdateMethod
    KeyMsg --> UpdateMethod
    PubSubEvents --> UpdateMethod
    LogMessages --> UpdateMethod
    PermissionRequests --> UpdateMethod
    AgentEvents --> UpdateMethod
    SessionEvents --> UpdateMethod
    
    PageChangeMsg --> UpdateMethod
    DialogCloseMsg --> UpdateMethod
    DialogActionMsg --> UpdateMethod
    InfoMsg --> UpdateMethod
    ClearStatusMsg --> UpdateMethod
    
    UpdateMethod --> MessageRouter
    MessageRouter --> ComponentUpdate
    ComponentUpdate --> StateUpdate
    StateUpdate --> CommandGeneration
    
    MessageRouter --> StatusUpdate
    MessageRouter --> PageUpdate
    MessageRouter --> DialogUpdates
    
    style UpdateMethod fill:#e1f5fe
    style MessageRouter fill:#e8f5e8
    style ComponentUpdate fill:#fff3e0
```

### Key Message Handling Patterns

The TUI system implements several key message handling patterns:

1. **Dialog Blocking**: When certain dialogs are active, keyboard messages are intercepted and not passed to underlying components
2. **Event Cascading**: Messages are propagated through multiple components in a specific order
3. **State Synchronization**: Component state changes trigger updates across the system
4. **Command Batching**: Multiple `tea.Cmd` commands are batched together for efficient execution

Sources: [internal/tui/tui.go:182-664](), [internal/tui/tui.go:275-289](), [internal/tui/tui.go:323-344]()

## Key Bindings System

The TUI implements a comprehensive keyboard shortcut system through the `keyMap` struct, providing global shortcuts that work across different contexts and components.

### Global Key Bindings

```mermaid
graph TB
    subgraph "keyMap Fields"
        Logs["keys.Logs: ctrl+l"]
        SwitchSession["keys.SwitchSession: ctrl+s"]
        Commands["keys.Commands: ctrl+k"]
        Models["keys.Models: ctrl+o"]
        Filepicker["keys.Filepicker: ctrl+f"]
        SwitchTheme["keys.SwitchTheme: ctrl+t"]
        Quit["keys.Quit: ctrl+c"]
        Help["keys.Help: ctrl+h, ctrl+_"]
    end
    
    subgraph "Special Keys"
        returnKey["returnKey: esc"]
        helpEsc["helpEsc: ?"]
        logsKeyReturnKey["logsKeyReturnKey: esc, backspace, q"]
    end
    
    subgraph "Key Processing"
        KeyMsg["tea.KeyMsg"]
        keyMatches["key.Matches(msg, keys.*)"]
        HandleAction["Execute Binding Action"]
        UpdateAppModel["Update appModel state"]
    end

    KeyMsg --> keyMatches
    
    keyMatches -->|Match| Logs
    keyMatches -->|Match| SwitchSession
    keyMatches -->|Match| Commands
    keyMatches -->|Match| Models
    keyMatches -->|Match| Filepicker
    keyMatches -->|Match| SwitchTheme
    keyMatches -->|Match| Quit
    keyMatches -->|Match| Help
    keyMatches -->|Match| returnKey
    keyMatches -->|Match| helpEsc
    keyMatches -->|Match| logsKeyReturnKey
    
    Logs --> HandleAction
    SwitchSession --> HandleAction
    Commands --> HandleAction
    Models --> HandleAction
    Filepicker --> HandleAction
    SwitchTheme --> HandleAction
    Quit --> HandleAction
    Help --> HandleAction
    returnKey --> HandleAction
    helpEsc --> HandleAction
    logsKeyReturnKey --> HandleAction
    
    HandleAction --> UpdateAppModel
    
    style KeyMsg fill:#e1f5fe
    style keyMatches fill:#e8f5e8
    style HandleAction fill:#fff3e0
```

### Context-Sensitive Key Handling

The key binding system implements context-sensitive behavior where certain keys are only active in specific states:

- Session switching (`Ctrl+S`) only works on the chat page when no dialogs are open
- Command dialog (`Ctrl+K`) is blocked when other dialogs are active
- Help toggle (`?`) is disabled when the `CoderAgent` is busy
- File picker (`Ctrl+F`) toggles its own state independently

Sources: [internal/tui/tui.go:27-96](), [internal/tui/tui.go:445-572]()

## Component Lifecycle

The TUI system manages component lifecycles through a structured initialization and update pattern, ensuring proper resource management and state synchronization.

### Initialization Sequence

```mermaid
graph TB
    subgraph "TUI Creation"
        NewFunction["New(app *app.App)"]
        CreateAppModel["Create appModel instance"]
        SetupPages["Setup pages map"]
        SetupDialogs["Initialize dialog components"]
        SetupCommands["Register built-in commands"]
        LoadCustomCommands["Load custom commands"]
    end
    
    subgraph "Component Init Chain"
        AppModelInit["appModel.Init()"]
        PageInit["pages[currentPage].Init()"]
        StatusInit["status.Init()"]
        DialogInits["All dialog.Init() calls"]
        InitDialogCheck["Check ShouldShowInitDialog()"]
        BatchCommands["tea.Batch(cmds...)"]
    end
    
    subgraph "Runtime Updates"
        ReceiveMessage["Receive tea.Msg"]
        UpdateComponents["Update all components"]
        StateManagement["Manage component state"]
        CommandReturn["Return tea.Cmd"]
    end

    NewFunction --> CreateAppModel
    CreateAppModel --> SetupPages
    SetupPages --> SetupDialogs
    SetupDialogs --> SetupCommands
    SetupCommands --> LoadCustomCommands
    
    LoadCustomCommands --> AppModelInit
    AppModelInit --> PageInit
    PageInit --> StatusInit
    StatusInit --> DialogInits
    DialogInits --> InitDialogCheck
    InitDialogCheck --> BatchCommands
    
    BatchCommands --> ReceiveMessage
    ReceiveMessage --> UpdateComponents
    UpdateComponents --> StateManagement
    StateManagement --> CommandReturn
    CommandReturn --> ReceiveMessage
    
    style NewFunction fill:#e1f5fe
    style AppModelInit fill:#e8f5e8
    style UpdateComponents fill:#fff3e0
```

### Built-in Command Registration

The TUI system registers two built-in commands during initialization:

1. **Initialize Project** (`"init"`): Creates or updates the `OpenCode.md` memory file with project analysis
2. **Compact Session** (`"compact"`): Summarizes the current session and creates a new one

Custom commands are loaded from external configuration and registered alongside built-in commands.

Sources: [internal/tui/tui.go:143-180](), [internal/tui/tui.go:924-962](), [internal/tui/tui.go:666-678]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/tui/components/chat/editor.go](internal/tui/components/chat/editor.go)
- [internal/tui/page/chat.go](internal/tui/page/chat.go)
- [internal/tui/tui.go](internal/tui/tui.go)

</details>



The Chat Interface provides the primary conversational UI in OpenCode, implemented through the `chatPage` struct in [internal/tui/page/chat.go](). This page orchestrates the interaction between users and AI agents within the terminal, managing message input, session lifecycle, and real-time updates through a split-pane layout.

The chat interface operates within the broader TUI application managed by `appModel` in [internal/tui/tui.go](), which coordinates multiple dialogs, global key bindings, and page navigation. The `chatPage` itself manages three core containers: a messages display, an editor for input, and an optional sidebar for session context.

This page provides an overview of how these components fit together. For detailed information on individual components like the editor and message list, see [Chat Components](5.1). For session lifecycle management including auto-compaction, see [Session Management](5.2). For various dialog systems, see [Dialog System](5.3).

Sources: [internal/tui/page/chat.go:1-237](), [internal/tui/tui.go:98-141]()

## Architecture and Component Hierarchy

The Chat Interface is built on the Bubble Tea framework, implementing a layered component architecture with clear separation between page-level orchestration, layout management, and individual UI components.

### chatPage Structure and Dependencies

The `chatPage` struct serves as the main orchestrator for the chat interface:

| Field | Type | Purpose |
|-------|------|---------|
| `app` | `*app.App` | Access to core services (CoderAgent, Sessions, History) |
| `editor` | `layout.Container` | Wraps `chat.NewEditorCmp` for user input |
| `messages` | `layout.Container` | Wraps `chat.NewMessagesCmp` for conversation display |
| `layout` | `layout.SplitPaneLayout` | Manages panel positioning and sizing |
| `session` | `session.Session` | Current active session state |
| `completionDialog` | `dialog.CompletionDialog` | File/folder completion UI |
| `showCompletionDialog` | `bool` | Controls completion overlay visibility |

**Diagram: chatPage Component Hierarchy**

```mermaid
graph TB
    chatPage["chatPage"]
    app["app *app.App"]
    session["session session.Session"]
    splitPane["layout.SplitPaneLayout"]
    
    editorContainer["editor<br/>layout.Container"]
    messagesContainer["messages<br/>layout.Container"]
    sidebarContainer["sidebar<br/>layout.Container<br/>(optional)"]
    
    editorCmp["editorCmp<br/>chat.NewEditorCmp(app)"]
    messagesCmp["messagesCmp<br/>chat.NewMessagesCmp(app)"]
    sidebarCmp["sidebarCmp<br/>chat.NewSidebarCmp(session, history)"]
    
    completionDialog["completionDialog<br/>dialog.CompletionDialog"]
    showFlag["showCompletionDialog bool"]
    
    chatPage --> app
    chatPage --> session
    chatPage --> splitPane
    chatPage --> completionDialog
    chatPage --> showFlag
    
    splitPane --> editorContainer
    splitPane --> messagesContainer
    splitPane --> sidebarContainer
    
    editorContainer --> editorCmp
    messagesContainer --> messagesCmp
    sidebarContainer --> sidebarCmp
```

Sources: [internal/tui/page/chat.go:22-30](), [internal/tui/page/chat.go:215-237]()

### Layout Configuration and Initialization

The `NewChatPage()` constructor in [internal/tui/page/chat.go:215-237]() initializes the split-pane layout with specific panel configurations:

| Layout Panel | Component Wrapper | Inner Component | Configuration |
|-------------|------------------|-----------------|---------------|
| Left Panel | `messagesContainer` | `chat.NewMessagesCmp(app)` | `WithPadding(1, 1, 0, 1)` |
| Bottom Panel | `editorContainer` | `chat.NewEditorCmp(app)` | `WithBorder(true, false, false, false)` |
| Right Panel | `sidebarContainer` | `chat.NewSidebarCmp(session, history)` | Shown only when session is active |

**Diagram: NewChatPage() Initialization Flow**

```mermaid
graph LR
    NewChatPage["NewChatPage(app)"]
    
    cg["completions.NewFileAndFolderContextGroup()"]
    completionDialog["dialog.NewCompletionDialogCmp(cg)"]
    
    messagesContainer["layout.NewContainer(<br/>chat.NewMessagesCmp(app),<br/>WithPadding(1,1,0,1))"]
    
    editorContainer["layout.NewContainer(<br/>chat.NewEditorCmp(app),<br/>WithBorder(true,false,false,false))"]
    
    splitPane["layout.NewSplitPane(<br/>WithLeftPanel(messagesContainer),<br/>WithBottomPanel(editorContainer))"]
    
    chatPageReturn["return &chatPage{...}"]
    
    NewChatPage --> cg
    cg --> completionDialog
    NewChatPage --> messagesContainer
    NewChatPage --> editorContainer
    messagesContainer --> splitPane
    editorContainer --> splitPane
    splitPane --> chatPageReturn
```

The sidebar is not created during initialization but is dynamically added via `setSidebar()` when a session becomes active (see [internal/tui/page/chat.go:143-149]()).

Sources: [internal/tui/page/chat.go:215-237](), [internal/tui/page/chat.go:143-149]()

## Message Flow and State Management

The Chat Interface coordinates message flow between user input, session management, and agent processing through a series of message passing events handled by the `chatPage.Update()` method.

### Message Processing Flow

**Diagram: Message Flow from User Input to Agent Execution**

```mermaid
sequenceDiagram
    participant User
    participant editorCmp
    participant chatPage
    participant Sessions["app.Sessions"]
    participant CoderAgent["app.CoderAgent"]
    
    User->>editorCmp: "Press enter/ctrl+s"
    editorCmp->>editorCmp: "send() method"
    Note over editorCmp: "Checks app.CoderAgent.IsSessionBusy(sessionID)"
    editorCmp->>editorCmp: "textarea.Reset()<br/>attachments = nil"
    editorCmp->>chatPage: "SendMsg{Text, Attachments}"
    
    chatPage->>chatPage: "Update() receives SendMsg"
    chatPage->>chatPage: "sendMessage(text, attachments)"
    
    alt "session.ID == empty string"
        chatPage->>Sessions: "Create(ctx, 'New Session')"
        Sessions-->>chatPage: "session.Session"
        chatPage->>chatPage: "setSidebar()"
        Note over chatPage: "Creates layout.Container<br/>with chat.NewSidebarCmp"
        chatPage->>chatPage: "util.CmdHandler(<br/>SessionSelectedMsg)"
    end
    
    chatPage->>CoderAgent: "Run(ctx, sessionID, text, attachments...)"
    Note over CoderAgent: "Agent processes message<br/>with tool execution and<br/>real-time event streaming"
```

The `editorCmp.send()` method in [internal/tui/components/chat/editor.go:122-141]() validates the agent is not busy before creating a `SendMsg`. The `chatPage.sendMessage()` method in [internal/tui/page/chat.go:155-176]() ensures a session exists before invoking the agent.

Sources: [internal/tui/components/chat/editor.go:122-141](), [internal/tui/page/chat.go:155-176](), [internal/tui/page/chat.go:143-149]()

### Event Handling and State Transitions

The `chatPage.Update()` method in [internal/tui/page/chat.go:61-141]() processes multiple message types, delegating to specialized handlers and the layout system:

**Diagram: chatPage.Update() Message Processing**

```mermaid
graph TB
    UpdateMethod["chatPage.Update(msg)"]
    
    subgraph "Message Types"
        WindowSizeMsg["tea.WindowSizeMsg"]
        KeyMsg["tea.KeyMsg"]
        SendMsg["chat.SendMsg"]
        SessionSelectedMsg["chat.SessionSelectedMsg"]
        CompletionDialogCloseMsg["dialog.CompletionDialogCloseMsg"]
        CommandRunCustomMsg["dialog.CommandRunCustomMsg"]
    end
    
    subgraph "Key Press Handlers"
        AtKey["@ key"]
        CtrlN["ctrl+n"]
        Esc["esc"]
    end
    
    subgraph "State Methods"
        setSidebar["setSidebar()<br/>Create sidebar container"]
        clearSidebar["clearSidebar()<br/>Remove sidebar"]
        sendMessage["sendMessage(text, attachments)<br/>Create session if needed,<br/>invoke agent"]
        cancelAgent["app.CoderAgent.Cancel(sessionID)<br/>Stop generation"]
    end
    
    subgraph "Layout System"
        layoutSetSize["layout.SetSize(width, height)"]
        layoutUpdate["layout.Update(msg)"]
    end
    
    UpdateMethod --> WindowSizeMsg
    UpdateMethod --> KeyMsg
    UpdateMethod --> SendMsg
    UpdateMethod --> SessionSelectedMsg
    UpdateMethod --> CompletionDialogCloseMsg
    UpdateMethod --> CommandRunCustomMsg
    
    WindowSizeMsg --> layoutSetSize
    layoutSetSize --> layoutUpdate
    
    KeyMsg --> AtKey
    KeyMsg --> CtrlN
    KeyMsg --> Esc
    
    AtKey --> showCompletionDialog["showCompletionDialog = true"]
    CtrlN --> clearSidebar
    Esc --> cancelAgent
    
    SessionSelectedMsg --> setSidebar
    SendMsg --> sendMessage
    CommandRunCustomMsg --> sendMessage
    CompletionDialogCloseMsg --> closeDialog["showCompletionDialog = false"]
```

Custom commands (from the command dialog) are processed via `CommandRunCustomMsg`, which supports argument substitution before calling `sendMessage()` (see [internal/tui/page/chat.go:74-94]()).

Sources: [internal/tui/page/chat.go:61-141](), [internal/tui/page/chat.go:143-153](), [internal/tui/page/chat.go:74-94]()

## User Input and Editor Component

The `editorCmp` in [internal/tui/components/chat/editor.go:26-34]() manages user text input using a `textarea.Model` from the Bubble Tea framework, with additional support for file attachments and external editor integration.

### Editor Component Structure

| Field | Type | Purpose |
|-------|------|---------|
| `app` | `*app.App` | Access to CoderAgent for busy checks |
| `session` | `session.Session` | Current session for session-specific operations |
| `textarea` | `textarea.Model` | Bubble Tea text input widget |
| `attachments` | `[]message.Attachment` | File attachments (max 5) |
| `deleteMode` | `bool` | Flag for attachment deletion mode |

**Diagram: editorCmp Input Processing**

```mermaid
graph LR
    User["User Types Input"]
    textarea["textarea.Model"]
    
    subgraph "Input Actions"
        EnterKey["Press enter/ctrl+s"]
        CtrlE["Press ctrl+e"]
        CtrlR["Press ctrl+r"]
    end
    
    subgraph "Methods"
        send["send()<br/>Validates !IsSessionBusy<br/>Resets textarea<br/>Creates SendMsg"]
        openEditor["openEditor()<br/>Opens $EDITOR<br/>Reads temp file<br/>Creates SendMsg"]
        deleteMode["Toggle deleteMode<br/>Press digit to delete"]
    end
    
    SendMsg["SendMsg{<br/>Text: string<br/>Attachments: []Attachment<br/>}"]
    
    User --> textarea
    textarea --> EnterKey
    textarea --> CtrlE
    textarea --> CtrlR
    
    EnterKey --> send
    CtrlE --> openEditor
    CtrlR --> deleteMode
    
    send --> SendMsg
    openEditor --> SendMsg
```

The `CreateTextArea()` function in [internal/tui/components/chat/editor.go:282-310]() applies theme-specific styling to the textarea component.

Sources: [internal/tui/components/chat/editor.go:26-34](), [internal/tui/components/chat/editor.go:122-141](), [internal/tui/components/chat/editor.go:82-116](), [internal/tui/components/chat/editor.go:282-310]()

### External Editor Integration

The `openEditor()` method in [internal/tui/components/chat/editor.go:82-116]() allows users to compose messages in their preferred external editor:

**External Editor Workflow:**

1. **Editor Detection**: `os.Getenv("EDITOR")` with fallback to `nvim`
2. **Temporary File Creation**: `os.CreateTemp("", "msg_*.md")` creates a markdown file
3. **Process Execution**: `tea.ExecProcess(c, func(err error) tea.Msg)` suspends TUI and launches editor
4. **Content Loading**: `os.ReadFile(tmpfile.Name())` reads content after editor closes
5. **Cleanup**: `os.Remove(tmpfile.Name())` deletes temporary file
6. **Message Creation**: Returns `SendMsg` with content and existing attachments

The external editor preserves any attachments added before opening the editor, combining them with the edited text content when returning.

Sources: [internal/tui/components/chat/editor.go:82-116]()

## User Interactions and Key Bindings

The Chat Interface implements keyboard-driven interactions through two key binding structures: `ChatKeyMap` for page-level actions and `EditorKeyMaps` for input-specific actions.

### Key Binding Implementation

**chatPage Key Bindings** (defined in [internal/tui/page/chat.go:32-51]()):

| Key | Binding Name | Action | Implementation |
|-----|-------------|--------|----------------|
| `@` | `ShowCompletionDialog` | Open file/folder completion | `p.showCompletionDialog = true` |
| `ctrl+n` | `NewSession` | Create new session | `p.session = session.Session{}`, `clearSidebar()` |
| `esc` | `Cancel` | Cancel agent generation | `p.app.CoderAgent.Cancel(p.session.ID)` |

**editorCmp Key Bindings** (defined in [internal/tui/components/chat/editor.go:36-76]()):

| Key | Binding Name | Action | Implementation |
|-----|-------------|--------|----------------|
| `enter`, `ctrl+s` | `Send` | Send message | `m.send()` - validates agent not busy, resets textarea |
| `ctrl+e` | `OpenEditor` | Open external editor | `m.openEditor()` - launches `$EDITOR` or `nvim` |
| `ctrl+r` | `AttachmentDeleteMode` | Enter delete mode | `m.deleteMode = true` |
| `esc` | `Escape` | Exit delete mode | `m.deleteMode = false` |
| `r` (in delete mode) | `DeleteAllAttachments` | Clear all attachments | `m.attachments = nil` |

The editor also handles backslash escaping: if the last character of input is `\` when pressing enter, it removes the backslash and adds a newline instead of sending (see [internal/tui/components/chat/editor.go:202-212]()).

Sources: [internal/tui/page/chat.go:32-51](), [internal/tui/components/chat/editor.go:36-76](), [internal/tui/page/chat.go:104-121](), [internal/tui/components/chat/editor.go:202-212]()

### Attachment Management

The `editorCmp` supports up to 5 file attachments (constant `maxAttachments` in [internal/tui/components/chat/editor.go:78-80]()) with a keyboard-driven deletion interface.

**Attachment Deletion Workflow:**

1. **Enter Delete Mode**: Press `ctrl+r` to set `deleteMode = true`
2. **Delete Specific Attachment**: Press digit `0-9` to delete attachment at that index
3. **Delete All**: Press `r` (while in delete mode) to clear all attachments
4. **Exit Delete Mode**: Press `esc` or complete a deletion to set `deleteMode = false`

**Diagram: Attachment Management State Machine**

```mermaid
stateDiagram-v2
    [*] --> Normal: "Initial state"
    Normal --> DeleteMode: "Press ctrl+r"
    Normal --> Normal: "dialog.AttachmentAddedMsg<br/>(if len < maxAttachments)"
    Normal --> Normal: "AttachmentAddedMsg ignored<br/>(if len >= maxAttachments)"
    
    DeleteMode --> Normal: "Press esc"
    DeleteMode --> Normal: "Press digit 0-9<br/>slices.Delete(attachments, num, num+1)"
    DeleteMode --> Normal: "Press r<br/>attachments = nil"
```

Attachments are displayed at the top of the editor view with styled document icons, showing the index number when in delete mode (see [internal/tui/components/chat/editor.go:252-273]()).

Sources: [internal/tui/components/chat/editor.go:78-80](), [internal/tui/components/chat/editor.go:159-186](), [internal/tui/components/chat/editor.go:252-273]()

### File Completion System Integration

The Chat Interface provides file and folder completion through the `completionDialog`, which appears as an overlay when triggered by the `@` key.

**Completion Dialog Lifecycle:**

| Phase | Code Location | Details |
|-------|--------------|---------|
| **Initialization** | [internal/tui/page/chat.go:216-217]() | `completions.NewFileAndFolderContextGroup()` creates completion provider |
| **Activation** | [internal/tui/page/chat.go:105-107]() | `@` key sets `p.showCompletionDialog = true` |
| **Selection** | [internal/tui/components/chat/editor.go:148-153]() | `dialog.CompletionSelectedMsg` replaces search string in textarea |
| **Overlay Rendering** | [internal/tui/page/chat.go:189-203]() | `layout.PlaceOverlay()` positions dialog above editor |
| **Closing** | [internal/tui/page/chat.go:67-68]() | `dialog.CompletionDialogCloseMsg` sets flag to false |

**Diagram: Completion Dialog Message Flow**

```mermaid
sequenceDiagram
    participant User
    participant chatPage
    participant editorCmp
    participant completionDialog
    
    User->>chatPage: "Press @ key"
    chatPage->>chatPage: "showCompletionDialog = true"
    Note over chatPage: "View() calls layout.PlaceOverlay()<br/>to show dialog above editor"
    
    User->>completionDialog: "Navigate and select file"
    completionDialog->>editorCmp: "CompletionSelectedMsg{<br/>SearchString,<br/>CompletionValue}"
    editorCmp->>editorCmp: "strings.Replace(existingValue,<br/>searchString, completionValue, 1)"
    editorCmp->>editorCmp: "textarea.SetValue(modifiedValue)"
    
    completionDialog->>chatPage: "CompletionDialogCloseMsg"
    chatPage->>chatPage: "showCompletionDialog = false"
```

The completion dialog does not block other messages unless `enter` is pressed (see [internal/tui/page/chat.go:123-134]()), allowing the layout to continue processing events.

Sources: [internal/tui/page/chat.go:215-218](), [internal/tui/page/chat.go:67-68](), [internal/tui/page/chat.go:105-107](), [internal/tui/page/chat.go:189-203](), [internal/tui/page/chat.go:123-134](), [internal/tui/components/chat/editor.go:148-153]()

## Real-time Updates and Event Handling

The Chat Interface maintains real-time synchronization with backend processing through a sophisticated event-driven architecture that handles concurrent message updates and tool executions.

### Event Processing Pipeline

```mermaid
graph TB
    subgraph "Event Sources"
        pubsubMessage["pubsub.Event[message.Message]<br/>Message Updates"]
        pubsubSession["pubsub.Event[session.Session]<br/>Session Updates"]
        teaKeyMsg["tea.KeyMsg<br/>User Input"]
        teaWindowSize["tea.WindowSizeMsg<br/>Resize Events"]
    end
    
    subgraph "Event Processing"
        messagesCmpUpdate["messagesCmp.Update()<br/>Event Handler"]
        checkEventType["Check event.Type<br/>Created/Updated"]
        updateMessages["Update messages array<br/>Add/Modify entries"]
        invalidateCache["delete(cachedContent, msgID)<br/>Cache Invalidation"]
        renderView["renderView()<br/>Re-render Content"]
        gotoBottom["viewport.GotoBottom()<br/>Auto-scroll"]
    end
    
    subgraph "State Synchronization"
        isAgentWorking["IsAgentWorking()<br/>Check Agent Status"]
        hasToolsWithoutResponse["hasToolsWithoutResponse()<br/>Pending Tool Results"]
        hasUnfinishedToolCalls["hasUnfinishedToolCalls()<br/>Active Tool Execution"]
        currentMsgID["currentMsgID<br/>Focus Tracking"]
    end
    
    pubsubMessage --> messagesCmpUpdate
    pubsubSession --> messagesCmpUpdate
    teaKeyMsg --> messagesCmpUpdate
    teaWindowSize --> messagesCmpUpdate
    
    messagesCmpUpdate --> checkEventType
    checkEventType --> updateMessages
    updateMessages --> invalidateCache
    invalidateCache --> renderView
    renderView --> gotoBottom
    
    isAgentWorking --> hasToolsWithoutResponse
    hasToolsWithoutResponse --> hasUnfinishedToolCalls
    hasUnfinishedToolCalls --> currentMsgID
```

Sources: [internal/tui/components/chat/list.go:72-168](), [internal/tui/components/chat/list.go:312-346](), [internal/tui/components/chat/list.go:171-173]()

---

# Page: Chat Components

# Chat Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/tui/components/chat/editor.go](internal/tui/components/chat/editor.go)
- [internal/tui/page/chat.go](internal/tui/page/chat.go)

</details>



## Purpose and Scope

This document details the UI components that comprise the chat interface in OpenCode's Terminal UI. The chat interface is where users interact with the AI agent through text input, view conversation history, and manage attachments. This page covers the component architecture, the editor component for text input, message display, and the completion dialog system.

For information about session lifecycle and auto-compaction, see [Session Management](#5.2). For details on other dialogs (sessions, commands, models, permissions), see [Dialog System](#5.3).

---

## Component Architecture

The chat interface is built using the Bubble Tea framework and consists of several layered components that work together to provide the interactive experience.

```mermaid
graph TB
    subgraph "Chat Page Container"
        ChatPage["chatPage<br/>(internal/tui/page/chat.go)"]
    end
    
    subgraph "Layout System"
        SplitPane["layout.SplitPaneLayout<br/>3-panel split"]
        MessagesContainer["layout.Container<br/>(messages)"]
        EditorContainer["layout.Container<br/>(editor)"]
        SidebarContainer["layout.Container<br/>(sidebar, optional)"]
    end
    
    subgraph "Core Components"
        MessagesCmp["chat.MessagesCmp<br/>Message display"]
        EditorCmp["editorCmp<br/>Text input + attachments"]
        SidebarCmp["chat.SidebarCmp<br/>Session info"]
        CompletionDialog["dialog.CompletionDialog<br/>@ completions"]
    end
    
    subgraph "Input Components"
        TextArea["textarea.Model<br/>(bubbles)"]
        Attachments["Attachments slice<br/>message.Attachment"]
    end
    
    subgraph "State"
        Session["session.Session<br/>Current session"]
        ShowCompletion["showCompletionDialog bool"]
        DeleteMode["deleteMode bool"]
    end
    
    ChatPage --> SplitPane
    ChatPage --> CompletionDialog
    ChatPage --> Session
    ChatPage --> ShowCompletion
    
    SplitPane --> MessagesContainer
    SplitPane --> EditorContainer
    SplitPane --> SidebarContainer
    
    MessagesContainer --> MessagesCmp
    EditorContainer --> EditorCmp
    SidebarContainer --> SidebarCmp
    
    EditorCmp --> TextArea
    EditorCmp --> Attachments
    EditorCmp --> DeleteMode
    
    style ChatPage fill:#f9f9f9
    style EditorCmp fill:#f9f9f9
    style CompletionDialog fill:#f9f9f9
```

**Sources:** [internal/tui/page/chat.go:22-30](), [internal/tui/components/chat/editor.go:26-34]()

---

## Chat Page Component

The `chatPage` struct is the top-level component that orchestrates all chat interface elements. It manages the layout, handles keyboard shortcuts, and coordinates message sending.

### Structure

| Field | Type | Purpose |
|-------|------|---------|
| `app` | `*app.App` | Reference to application services |
| `editor` | `layout.Container` | Container wrapping editor component |
| `messages` | `layout.Container` | Container wrapping messages component |
| `layout` | `layout.SplitPaneLayout` | 3-panel split layout manager |
| `session` | `session.Session` | Current active session |
| `completionDialog` | `dialog.CompletionDialog` | @ completion dialog |
| `showCompletionDialog` | `bool` | Dialog visibility state |

**Sources:** [internal/tui/page/chat.go:22-30]()

### Message Flow

```mermaid
sequenceDiagram
    participant User
    participant ChatPage as "chatPage"
    participant EditorCmp as "editorCmp"
    participant App as "app.App"
    participant Agent as "CoderAgent"
    
    User->>EditorCmp: "Type message + Enter"
    EditorCmp->>EditorCmp: "Validate not empty"
    EditorCmp->>ChatPage: "SendMsg{text, attachments}"
    
    alt No active session
        ChatPage->>App: "Sessions.Create()"
        App-->>ChatPage: "new session.Session"
        ChatPage->>ChatPage: "setSidebar()"
    end
    
    ChatPage->>Agent: "Run(sessionID, text, attachments)"
    Agent-->>ChatPage: "nil or error"
    
    alt Error
        ChatPage->>User: "Display error"
    else Success
        ChatPage->>User: "Stream response"
    end
```

**Sources:** [internal/tui/page/chat.go:155-176](), [internal/tui/page/chat.go:69-94]()

### Keyboard Shortcuts

The chat page defines several keyboard shortcuts through the `ChatKeyMap`:

| Shortcut | Action | Implementation |
|----------|--------|----------------|
| `@` | Show completion dialog | Sets `showCompletionDialog = true` |
| `Ctrl+N` | Create new session | Clears session and sidebar |
| `Esc` | Cancel generation | Calls `CoderAgent.Cancel()` |

**Sources:** [internal/tui/page/chat.go:32-51](), [internal/tui/page/chat.go:104-121]()

### Layout Management

The chat page uses a split pane layout with three configurable panels:

1. **Left Panel (Messages)**: Main conversation display with 1px padding on all sides
2. **Bottom Panel (Editor)**: Text input with top border only
3. **Right Panel (Sidebar, optional)**: Session info, shown when a session exists

```mermaid
graph LR
    Init["NewChatPage()"] --> CreateContainers["Create containers:<br/>- messagesContainer<br/>- editorContainer"]
    CreateContainers --> CreateLayout["layout.NewSplitPane()"]
    CreateLayout --> ConfigPanels["Configure panels:<br/>- WithLeftPanel(messages)<br/>- WithBottomPanel(editor)"]
    
    SessionStart["Session started"] --> SetSidebar["setSidebar()"]
    SetSidebar --> CreateSidebar["NewSidebarCmp()"]
    CreateSidebar --> AddPanel["layout.SetRightPanel()"]
    
    SessionClear["New session (Ctrl+N)"] --> ClearSidebar["clearSidebar()"]
    ClearSidebar --> RemovePanel["layout.ClearRightPanel()"]
```

**Sources:** [internal/tui/page/chat.go:215-237](), [internal/tui/page/chat.go:143-153]()

---

## Editor Component

The `editorCmp` is the primary text input component that handles user message composition, attachments, and external editor integration.

### Structure and State

| Field | Type | Purpose |
|-------|------|---------|
| `width`, `height` | `int` | Component dimensions |
| `app` | `*app.App` | Application services reference |
| `session` | `session.Session` | Current session |
| `textarea` | `textarea.Model` | Bubble Tea textarea for input |
| `attachments` | `[]message.Attachment` | Attached files (max 5) |
| `deleteMode` | `bool` | Attachment deletion mode active |

**Sources:** [internal/tui/components/chat/editor.go:26-34]()

### Text Input

The editor uses the Bubble Tea `textarea.Model` with custom styling applied via `CreateTextArea()`:

```mermaid
graph TB
    CreateTextArea["CreateTextArea()"] --> NewTextArea["textarea.New()"]
    NewTextArea --> ApplyTheme["Apply theme colors"]
    ApplyTheme --> ConfigStyles["Configure styles:<br/>- BlurredStyle<br/>- FocusedStyle"]
    ConfigStyles --> SetProperties["Set properties:<br/>- Prompt = ' '<br/>- ShowLineNumbers = false<br/>- CharLimit = -1"]
    SetProperties --> Focus["ta.Focus()"]
    
    ThemeChange["ThemeChangedMsg"] --> RecreateTextArea["CreateTextArea(existing)"]
    RecreateTextArea --> PreserveState["Preserve:<br/>- Value<br/>- Width<br/>- Height"]
```

**Sources:** [internal/tui/components/chat/editor.go:282-310]()

#### Styling

The text area applies theme colors to multiple style aspects:

- **Background**: `theme.CurrentTheme().Background()`
- **Text**: `theme.CurrentTheme().Text()`
- **Placeholder**: `theme.CurrentTheme().TextMuted()`
- **Base style**: Applied to both focused and blurred states

**Sources:** [internal/tui/components/chat/editor.go:283-296]()

### Attachment Management

The editor supports up to 5 file attachments with visual indicators and keyboard-based deletion.

#### Adding Attachments

Attachments are added through the `dialog.AttachmentAddedMsg` message:

```mermaid
stateDiagram-v2
    [*] --> CheckLimit: "AttachmentAddedMsg"
    CheckLimit --> ErrorLog: "len(attachments) >= 5"
    CheckLimit --> AddAttachment: "< 5 attachments"
    AddAttachment --> UpdateView: "append to slice"
    UpdateView --> [*]
    ErrorLog --> [*]
```

**Sources:** [internal/tui/components/chat/editor.go:159-164](), [internal/tui/components/chat/editor.go:78-80]()

#### Deleting Attachments

The editor implements a two-key deletion mode:

| Key Sequence | Action |
|--------------|--------|
| `Ctrl+R` | Enter delete mode |
| `Ctrl+R` + `R` | Delete all attachments |
| `Ctrl+R` + `{0-9}` | Delete attachment at index |
| `Esc` | Exit delete mode |

**Sources:** [internal/tui/components/chat/editor.go:63-76](), [internal/tui/components/chat/editor.go:166-186]()

#### Visual Rendering

Attachments are displayed above the text input with styled indicators:

```
[0] 📄 file1.txt [1] 📄 docume...
> [cursor here for text input]
```

The `attachmentsContent()` method renders each attachment with:
- Index number (when in delete mode)
- Document icon (`styles.DocumentIcon`)
- Truncated filename (max 10 chars, shows first 7 + "...")
- Background/foreground from theme

**Sources:** [internal/tui/components/chat/editor.go:252-273](), [internal/tui/components/chat/editor.go:228-236]()

### External Editor Support

The editor supports opening the user's preferred external editor via `Ctrl+E`.

#### External Editor Flow

```mermaid
sequenceDiagram
    participant User
    participant EditorCmp as "editorCmp"
    participant TempFile as "Temp File"
    participant ExtEditor as "External Editor"
    participant TeaProgram as "tea.Program"
    
    User->>EditorCmp: "Press Ctrl+E"
    EditorCmp->>EditorCmp: "Check agent not busy"
    EditorCmp->>EditorCmp: "Get $EDITOR env var"
    EditorCmp->>TempFile: "CreateTemp('msg_*.md')"
    EditorCmp->>TeaProgram: "tea.ExecProcess(editor)"
    TeaProgram->>ExtEditor: "Suspend TUI, run editor"
    User->>ExtEditor: "Edit content"
    ExtEditor-->>TeaProgram: "Exit"
    TeaProgram->>TempFile: "ReadFile()"
    TempFile-->>EditorCmp: "content"
    EditorCmp->>EditorCmp: "Validate not empty"
    EditorCmp->>TeaProgram: "SendMsg{text, attachments}"
    TempFile->>TempFile: "Remove temp file"
```

**Sources:** [internal/tui/components/chat/editor.go:82-116](), [internal/tui/components/chat/editor.go:191-195]()

#### Editor Detection

The external editor is determined by:
1. `$EDITOR` environment variable
2. Falls back to `nvim` if not set

Temporary files are created with the pattern `msg_*.md` in the system temp directory.

**Sources:** [internal/tui/components/chat/editor.go:83-86]()

### Sending Messages

The `send()` method handles message submission with validation:

1. **Check agent status**: Prevents sending if agent is busy for the current session
2. **Get textarea value**: Extracts text from textarea
3. **Reset state**: Clears textarea and attachments
4. **Validate**: Returns early if text is empty
5. **Emit message**: Sends `SendMsg` with text and attachments

**Sources:** [internal/tui/components/chat/editor.go:122-141]()

#### Enter Key Behavior

The editor implements special handling for the Enter key:

| Condition | Behavior |
|-----------|----------|
| Last character is `\` | Remove `\`, insert newline (continue editing) |
| Otherwise | Send message |

This allows multi-line input by typing `\` before pressing Enter.

**Sources:** [internal/tui/components/chat/editor.go:202-212]()

### Keyboard Bindings

The editor defines two key binding sets:

#### Standard Editor Bindings

```go
EditorKeyMaps {
    Send: "enter" or "ctrl+s"
    OpenEditor: "ctrl+e"
}
```

#### Attachment Delete Bindings

```go
DeleteAttachmentKeyMaps {
    AttachmentDeleteMode: "ctrl+r"
    Escape: "esc"
    DeleteAllAttachments: "r" (when in delete mode)
}
```

**Sources:** [internal/tui/components/chat/editor.go:36-76]()

---

## Completion Dialog

The completion dialog provides file and folder path completions when the user types `@` in the editor.

### Activation and Display

```mermaid
stateDiagram-v2
    [*] --> Hidden: "Initial state"
    Hidden --> Shown: "User types @"
    Shown --> Hidden: "CompletionDialogCloseMsg"
    Shown --> Hidden: "User presses Enter"
    
    state Shown {
        [*] --> UpdateDialog: "Key press"
        UpdateDialog --> ForwardToLayout: "Not Enter key"
        UpdateDialog --> ConsumeEvent: "Enter key"
    }
```

The dialog is displayed as an overlay positioned above the editor panel:

- **X position**: 0 (left-aligned)
- **Y position**: `layoutHeight - editorHeight - overlayHeight`
- **Width**: Matches editor width

**Sources:** [internal/tui/page/chat.go:28-29](), [internal/tui/page/chat.go:105-106](), [internal/tui/page/chat.go:189-203]()

### Completion Selection

When a completion is selected:

1. `dialog.CompletionSelectedMsg` is sent with search string and completion value
2. Editor receives the message
3. Editor replaces the search string with the selected completion
4. Text cursor remains at end of replacement

**Sources:** [internal/tui/components/chat/editor.go:148-153]()

### Integration

The completion dialog is created with a `completions.FileAndFolderContextGroup` that provides file system completions:

**Sources:** [internal/tui/page/chat.go:216-217]()

---

## Message Display Component

The messages component (`chat.MessagesCmp`) displays the conversation history. While the full implementation is not shown in the provided files, the chat page integrates it as follows:

```
messagesContainer = layout.NewContainer(
    chat.NewMessagesCmp(app),
    layout.WithPadding(1, 1, 0, 1)
)
```

The container applies 1px padding on top, right, and left sides (0 on bottom) to provide visual spacing.

**Sources:** [internal/tui/page/chat.go:219-222]()

---

## Layout and Rendering

### Size Management

The chat page implements the `layout.Component` interface for size management:

```mermaid
graph TB
    WindowSize["tea.WindowSizeMsg"] --> LayoutSetSize["layout.SetSize(w, h)"]
    LayoutSetSize --> AutoDistribute["Layout auto-distributes<br/>to panels"]
    AutoDistribute --> EditorSetSize["editorContainer.SetSize()"]
    AutoDistribute --> MessagesSetSize["messagesContainer.SetSize()"]
    AutoDistribute --> SidebarSetSize["sidebarContainer.SetSize()"]
    
    EditorSetSize --> TextAreaResize["textarea.SetWidth(w-3)<br/>textarea.SetHeight(h)"]
```

The editor component accounts for:
- **Width**: Subtracts 3 characters for prompt (`>`) and padding
- **Height**: Adjusts based on attachment display (subtracts 1 line when attachments present)

**Sources:** [internal/tui/page/chat.go:64-66](), [internal/tui/components/chat/editor.go:239-246]()

### View Composition

The chat page view is composed in layers:

1. **Base layer**: `layout.View()` renders the 3-panel split
2. **Overlay layer**: Completion dialog (if visible) is positioned above editor

```mermaid
graph LR
    View["View()"] --> GetLayout["layout.View()"]
    GetLayout --> CheckDialog{"showCompletionDialog?"}
    CheckDialog -->|No| Return["return layoutView"]
    CheckDialog -->|Yes| RenderDialog["completionDialog.View()"]
    RenderDialog --> CalcPos["Calculate overlay position"]
    CalcPos --> PlaceOverlay["layout.PlaceOverlay()"]
    PlaceOverlay --> Return
```

**Sources:** [internal/tui/page/chat.go:186-206]()

---

## Component Lifecycle

### Initialization

```mermaid
graph TB
    NewChatPage["NewChatPage(app)"] --> CreateComps["Create components:<br/>- MessagesCmp<br/>- EditorCmp<br/>- CompletionDialog"]
    CreateComps --> WrapContainers["Wrap in containers<br/>with styling"]
    WrapContainers --> CreateLayout["Create SplitPaneLayout"]
    CreateLayout --> Return["Return chatPage"]
    
    Init["chatPage.Init()"] --> InitLayout["layout.Init()"]
    Init --> InitDialog["completionDialog.Init()"]
    InitLayout --> BatchCmds["tea.Batch()"]
    InitDialog --> BatchCmds
```

**Sources:** [internal/tui/page/chat.go:215-237](), [internal/tui/page/chat.go:53-59]()

### Update Cycle

The `Update()` method handles various message types:

| Message Type | Handler |
|--------------|---------|
| `tea.WindowSizeMsg` | Resize layout |
| `dialog.CompletionDialogCloseMsg` | Hide completion dialog |
| `chat.SendMsg` | Send message to agent |
| `dialog.CommandRunCustomMsg` | Execute custom command |
| `chat.SessionSelectedMsg` | Update current session, show sidebar |
| `tea.KeyMsg` | Handle keyboard shortcuts |

**Sources:** [internal/tui/page/chat.go:61-141]()

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> NoSession: "Initial state"
    NoSession --> ActiveSession: "First message sent"
    ActiveSession --> NoSession: "Ctrl+N (new session)"
    
    state ActiveSession {
        [*] --> Idle
        Idle --> Composing: "User types"
        Composing --> Sending: "Enter key"
        Sending --> Streaming: "Agent responds"
        Streaming --> Idle: "Response complete"
        Streaming --> Canceling: "Esc key"
        Canceling --> Idle: "Agent stopped"
    }
```

**Sources:** [internal/tui/page/chat.go:108-113](), [internal/tui/page/chat.go:114-120]()

---

## Integration Points

### App Service Dependencies

The chat components interact with several `app.App` services:

| Service | Usage |
|---------|-------|
| `CoderAgent` | Send messages, check busy status, cancel operations |
| `Sessions` | Create new sessions |
| `History` | Display file changes in sidebar |

**Sources:** [internal/tui/page/chat.go:23](), [internal/tui/components/chat/editor.go:29]()

### Message Types

The chat components use several custom message types for communication:

| Message Type | Purpose | Source |
|--------------|---------|--------|
| `chat.SendMsg` | Trigger message send | Editor → Chat Page |
| `chat.SessionSelectedMsg` | Update active session | Chat Page → Editor |
| `chat.SessionClearedMsg` | Clear session UI | Chat Page → Messages |
| `dialog.CompletionSelectedMsg` | Apply completion | Dialog → Editor |
| `dialog.AttachmentAddedMsg` | Add file attachment | External → Editor |
| `dialog.CompletionDialogCloseMsg` | Hide completion dialog | Dialog → Chat Page |

**Sources:** [internal/tui/page/chat.go:69](), [internal/tui/page/chat.go:95](), [internal/tui/components/chat/editor.go:148]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/root.go](cmd/root.go)
- [internal/app/app.go](internal/app/app.go)
- [internal/llm/agent/agent.go](internal/llm/agent/agent.go)
- [internal/tui/components/chat/editor.go](internal/tui/components/chat/editor.go)
- [internal/tui/page/chat.go](internal/tui/page/chat.go)

</details>



## Purpose and Scope

This document covers the session management system in OpenCode, which organizes conversations into discrete units called sessions. Each session maintains its own message history, token usage tracking, cost accounting, and can be summarized when approaching context limits.

For information about the chat interface and UI components that display sessions, see [5.1 Chat Components](#5.1). For details about message storage and structure, see the Data Persistence Layer documentation. For agent orchestration and request processing that uses sessions, see [3.3 Agent System](#3.3).

---

## Session Data Structure

A session represents a single conversation thread with the AI agent. Each session maintains metadata about the conversation's state, cost, and token usage.

### Core Session Fields

| Field | Type | Purpose |
|-------|------|---------|
| `ID` | string | Unique identifier (UUID) |
| `Title` | string | Display name, auto-generated from first message |
| `CreatedAt` | int64 | Unix timestamp of creation |
| `UpdatedAt` | int64 | Unix timestamp of last modification |
| `Cost` | float64 | Accumulated cost in USD based on token usage |
| `PromptTokens` | int | Current input tokens (resets after compaction) |
| `CompletionTokens` | int | Current output tokens (resets after compaction) |
| `SummaryMessageID` | string | ID of summary message after compaction (empty if not compacted) |

The `SummaryMessageID` field links to a message that contains a summary of all prior conversation when a session has been compacted. This allows the system to maintain context while reducing token usage.

**Sources:** [internal/llm/agent/agent.go:251-267](), [internal/llm/agent/agent.go:640-691](), [README.md:84-99]()

---

## Session Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Creating: User sends first message
    Creating --> Active: session.Service.Create()
    Active --> Monitoring: Agent processes messages
    Monitoring --> Active: Token usage < 95%
    Monitoring --> Compacting: Token usage >= 95%
    Compacting --> Summarizing: agent.Summarize()
    Summarizing --> SummaryCreated: Create summary message
    SummaryCreated --> Active: Set SummaryMessageID
    Active --> Cleared: User creates new session
    Active --> Deleted: User deletes session
    Cleared --> [*]
    Deleted --> [*]
```

**Diagram: Session State Machine**

### Creation

Sessions are created lazily when the user sends their first message. In the TUI, the chat page checks if a session exists before sending a message, and creates one if needed:

```
1. User enters message in editor
2. Chat page checks if session.ID is empty
3. If empty, calls app.Sessions.Create(ctx, "New Session")
4. Sets the new session as current
5. Proceeds with message sending
```

In non-interactive mode, a session is created immediately with a title derived from the prompt.

**Sources:** [internal/tui/page/chat.go:155-176](), [internal/app/app.go:122-129]()

### Active Usage

During active usage, the session accumulates messages and tracks token consumption. After each agent response, the system updates the session's token counts and cost:

```
Token Cost Calculation:
cost = (model.CostPer1MInCached × cache_creation_tokens +
        model.CostPer1MOutCached × cache_read_tokens +
        model.CostPer1MIn × input_tokens +
        model.CostPer1MOut × output_tokens) / 1,000,000
```

The session stores cumulative token counts in `PromptTokens` and `CompletionTokens` fields, which are used to determine when compaction is needed.

**Sources:** [internal/llm/agent/agent.go:494-514]()

### Title Generation

When a session is created, a title is generated asynchronously using the `titleProvider` agent. This happens in the background after the first user message is sent:

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant TitleProvider
    participant SessionService
    
    User->>Agent: "Send first message"
    Agent->>Agent: "Check if messages.length == 0"
    Agent->>TitleProvider: "generateTitle() in goroutine"
    Agent->>User: "Continue processing"
    TitleProvider->>TitleProvider: "Process content with title agent"
    TitleProvider->>SessionService: "Update session.Title"
```

**Diagram: Asynchronous Title Generation**

The title generation uses a separate agent configuration (`config.AgentTitle`) with lower token limits (typically 80 tokens) for efficiency.

**Sources:** [internal/llm/agent/agent.go:154-189](), [internal/llm/agent/agent.go:233-250]()

---

## Auto-Compaction System

The auto-compaction feature prevents sessions from exceeding the model's context window by automatically summarizing conversations when they approach the limit.

### Monitoring and Triggering

The auto-compaction threshold is hardcoded at **95% of the model's context window**. When `PromptTokens + CompletionTokens` reaches this threshold, the system triggers summarization.

The configuration file allows users to enable or disable this feature:

```json
{
  "autoCompact": true
}
```

When enabled (default), the system monitors token usage after each completion event and triggers summarization when the threshold is reached.

**Sources:** [README.md:84-99]()

### Summarization Process

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant MessageSvc as "message.Service"
    participant SummarizeProvider
    participant SessionSvc as "session.Service"
    
    User->>Agent: "Request summary"
    Agent->>Agent: "Check if session busy"
    Agent->>Agent: "Store cancel func (sessionID+'-summarize')"
    Agent->>Agent: "Publish 'Starting summarization...'"
    
    Agent->>MessageSvc: "List(sessionID)"
    MessageSvc-->>Agent: "messages[]"
    
    Agent->>Agent: "Publish 'Analyzing conversation...'"
    Agent->>Agent: "Append summarize prompt to messages"
    
    Agent->>Agent: "Publish 'Generating summary...'"
    Agent->>SummarizeProvider: "SendMessages(messages + prompt)"
    SummarizeProvider-->>Agent: "response with summary"
    
    Agent->>Agent: "Publish 'Creating new session...'"
    Agent->>MessageSvc: "Create summary message"
    MessageSvc-->>Agent: "message with ID"
    
    Agent->>SessionSvc: "Update session.SummaryMessageID"
    Agent->>SessionSvc: "Reset PromptTokens to 0"
    Agent->>SessionSvc: "Set CompletionTokens"
    Agent->>SessionSvc: "Update Cost"
    
    Agent->>User: "Publish 'Summary complete'"
```

**Diagram: Summarization Sequence**

The summarization process uses a dedicated agent (`config.AgentSummarizer`) and follows these steps:

1. **Validation**: Checks if session is busy or has no messages
2. **Context Loading**: Retrieves all messages from the session
3. **Prompt Addition**: Appends system prompt requesting a detailed summary focused on:
   - What was done
   - Current work in progress
   - Files being worked on
   - Next steps planned
4. **Summary Generation**: Calls the summarize provider with full message history
5. **Message Creation**: Creates an assistant message containing the summary
6. **Session Update**: 
   - Sets `SummaryMessageID` to the new message ID
   - Resets `PromptTokens` to 0
   - Updates `CompletionTokens` with summary tokens
   - Adds summary cost to existing cost
7. **Event Publishing**: Notifies subscribers of completion

The summarize prompt is:
```
"Provide a detailed but concise summary of our conversation above. 
Focus on information that would be helpful for continuing the conversation, 
including what we did, what we're doing, which files we're working on, 
and what we're going to do next."
```

**Sources:** [internal/llm/agent/agent.go:535-704]()

### Summary Message Handling

After summarization, subsequent requests to the agent use a modified message history. When loading messages for a session with a `SummaryMessageID`:

```mermaid
flowchart TD
    Start["Load messages for session"] --> HasSummary{"SummaryMessageID set?"}
    HasSummary -->|No| UseAll["Use all messages"]
    HasSummary -->|Yes| FindSummary["Find summary message in list"]
    FindSummary --> SliceFrom["messages = messages[summaryIndex:]"]
    SliceFrom --> ChangeRole["Change summary message.Role to User"]
    ChangeRole --> Continue["Continue with modified history"]
    UseAll --> Continue
```

**Diagram: Message History Loading with Summary**

This approach:
- Discards all messages before the summary
- Converts the summary message from `Assistant` role to `User` role
- Presents the summary as user context to the model
- Preserves all messages after the summary

**Sources:** [internal/llm/agent/agent.go:255-267]()

### Cancellation Support

The summarization process can be cancelled by the user. The agent stores a cancel function with a special key (`sessionID + "-summarize"`) that allows interruption:

**Sources:** [internal/llm/agent/agent.go:117-133](), [internal/llm/agent/agent.go:545-549]()

---

## Session Switching in TUI

The TUI provides several mechanisms for switching between sessions:

### Session Dialog

The primary method is through the session dialog (`Ctrl+A`), which displays a list of all sessions sorted by most recent activity. Users can:

- Navigate with `↑`/`↓` or `k`/`j`
- Select with `Enter`
- Close with `Esc`

When a session is selected, the TUI sends a `SessionSelectedMsg`:

```mermaid
flowchart LR
    Dialog["Session Dialog"] --> Send["Send SessionSelectedMsg"]
    Send --> ChatPage["chatPage.Update()"]
    ChatPage --> SetSession["p.session = msg"]
    ChatPage --> ShowSidebar["Create sidebar with session info"]
    Send --> Editor["editorCmp.Update()"]
    Editor --> UpdateEditor["m.session = msg"]
    Send --> Messages["messagesCmp.Update()"]
    Messages --> LoadMessages["Load messages for session"]
```

**Diagram: Session Selection Message Flow**

**Sources:** [internal/tui/page/chat.go:95-102]()

### New Session Creation

Users can create a new session with `Ctrl+N`, which:

1. Clears the current session (`session.ID = ""`)
2. Removes the sidebar
3. Sends `SessionClearedMsg` to components
4. The next message sent will create a new session

**Sources:** [internal/tui/page/chat.go:108-113]()

### Session Persistence

The current session is maintained in the `chatPage` component's state. When switching pages or dialogs, the session persists. Components that need session information subscribe to `SessionSelectedMsg`:

- `editorCmp`: Needs session ID to check if agent is busy
- `messagesCmp`: Needs session ID to display message history
- `sidebarCmp`: Needs session info to display metadata

**Sources:** [internal/tui/page/chat.go:95-102](), [internal/tui/components/chat/editor.go:154-158]()

---

## Non-Interactive Session Management

In non-interactive mode (CLI with `-p` flag), session management is simplified:

```mermaid
sequenceDiagram
    participant CLI
    participant App
    participant SessionService
    participant Agent
    participant PermissionService
    
    CLI->>App: "RunNonInteractive(prompt)"
    App->>SessionService: "Create('Non-interactive: ...')"
    SessionService-->>App: "session"
    App->>PermissionService: "AutoApproveSession(session.ID)"
    App->>Agent: "Run(session.ID, prompt)"
    Agent-->>App: "result channel"
    App->>App: "Wait for completion"
    App->>CLI: "Output result"
```

**Diagram: Non-Interactive Session Flow**

Key differences:
- Session title is prefixed with `"Non-interactive: "` plus truncated prompt
- All permissions are auto-approved for the session
- Session is not reused (each CLI invocation creates new session)
- No auto-compaction (session ends immediately after response)

The title creation logic:
```
maxLength = 100
if len(prompt) > maxLength:
    title = "Non-interactive: " + prompt[:maxLength] + "..."
else:
    title = "Non-interactive: " + prompt
```

**Sources:** [internal/app/app.go:99-161]()

---

## Session Busy State

The agent tracks which sessions have active requests to prevent concurrent processing. The `activeRequests` sync.Map stores cancel functions keyed by session ID.

### Busy Checks

Multiple components check if a session is busy:

| Component | Check Location | Purpose |
|-----------|---------------|---------|
| `editorCmp` | Before sending message | Prevents duplicate requests |
| `editorCmp` | Before opening external editor | Prevents editing during processing |
| `chatPage` | Before custom command execution | Prevents concurrent commands |
| `agent` | At request start | Returns `ErrSessionBusy` if already processing |

The agent provides two methods:
- `IsSessionBusy(sessionID string) bool` - Checks specific session
- `IsBusy() bool` - Checks if any session is busy

**Sources:** [internal/llm/agent/agent.go:135-152](), [internal/tui/components/chat/editor.go:123-125](), [internal/tui/page/chat.go:76-78]()

---

## Cost and Token Tracking

Sessions maintain cumulative statistics across their lifetime:

### Token Accumulation

After each agent completion, tokens are added to the session:

```
session.PromptTokens += usage.InputTokens + usage.CacheCreationTokens
session.CompletionTokens += usage.OutputTokens + usage.CacheReadTokens
```

### Cost Calculation

The cost calculation considers different token types with their respective pricing:

```
cost = (model.CostPer1MInCached / 1M) × cache_creation_tokens +
       (model.CostPer1MOutCached / 1M) × cache_read_tokens +
       (model.CostPer1MIn / 1M) × input_tokens +
       (model.CostPer1MOut / 1M) × output_tokens

session.Cost += cost
```

This tracks:
- **Cache creation tokens**: First-time tokens cached by provider
- **Cache read tokens**: Tokens read from provider's cache
- **Input tokens**: Regular input tokens
- **Output tokens**: Generated response tokens

### Post-Summarization Behavior

After summarization:
- `PromptTokens` is reset to 0 (since history is condensed)
- `CompletionTokens` is set to the summary's output tokens
- `Cost` accumulates the summarization cost (not reset)

This allows continued cost tracking across session lifetime while resetting token counts that determine when next compaction is needed.

**Sources:** [internal/llm/agent/agent.go:494-514](), [internal/llm/agent/agent.go:674-683]()

---

## Session Service Interface

The `session.Service` interface provides CRUD operations:

```go
type Service interface {
    Create(ctx context.Context, title string) (Session, error)
    Get(ctx context.Context, id string) (Session, error)
    List(ctx context.Context) ([]Session, error)
    Save(ctx context.Context, session Session) (Session, error)
    Delete(ctx context.Context, id string) error
    Subscribe(ctx context.Context) <-chan pubsub.Event[Session]
}
```

The service uses:
- **SQLC-generated queries** for type-safe database access
- **SQLite database** for persistence
- **Pub-sub pattern** for notifying subscribers of changes

**Sources:** References to session service usage throughout [internal/llm/agent/agent.go]() and [internal/app/app.go]()

---

# Page: Dialog System

# Dialog System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tui/components/chat/editor.go](internal/tui/components/chat/editor.go)
- [internal/tui/page/chat.go](internal/tui/page/chat.go)
- [internal/tui/tui.go](internal/tui/tui.go)

</details>



The Dialog System provides a comprehensive modal overlay mechanism for user interactions in OpenCode's TUI. Dialogs enable users to switch sessions, select models, configure permissions, browse files, execute commands, and manage application settings without leaving the chat interface. This document covers dialog types, lifecycle management, keyboard handling, message flow, and overlay rendering.

For information about the broader TUI architecture, see [Terminal UI System](#4). For specific details about chat interface components, see [Chat Components](#5.1).

---

## System Overview

OpenCode's dialog system implements a modal overlay pattern where dialogs appear centered on top of the main application view. Each dialog is a self-contained Bubble Tea model with its own state, update logic, and view rendering. The system supports multiple concurrent dialogs with priority-based rendering and input blocking.

**Sources:** [internal/tui/tui.go:98-141]()

---

## Dialog Types and Components

The TUI maintains ten distinct dialog types, each serving a specific purpose in the application workflow:

```mermaid
graph TB
    appModel["appModel<br/>(Main TUI State)"]
    
    subgraph "Core Dialogs"
        HelpCmp["dialog.HelpCmp<br/>Keyboard shortcuts help"]
        QuitDialog["dialog.QuitDialog<br/>Quit confirmation"]
    end
    
    subgraph "Navigation Dialogs"
        SessionDialog["dialog.SessionDialog<br/>Session switching"]
        CommandDialog["dialog.CommandDialog<br/>Command palette"]
    end
    
    subgraph "Configuration Dialogs"
        ModelDialog["dialog.ModelDialog<br/>Model selection"]
        ThemeDialog["dialog.ThemeDialog<br/>Theme switching"]
    end
    
    subgraph "File System Dialogs"
        FilepickerCmp["dialog.FilepickerCmp<br/>File attachment picker"]
    end
    
    subgraph "Permission Dialogs"
        PermissionDialogCmp["dialog.PermissionDialogCmp<br/>Tool permission requests"]
    end
    
    subgraph "Setup Dialogs"
        InitDialogCmp["dialog.InitDialogCmp<br/>First-run initialization"]
        MultiArgumentsDialogCmp["dialog.MultiArgumentsDialogCmp<br/>Command argument entry"]
    end
    
    appModel --> HelpCmp
    appModel --> QuitDialog
    appModel --> SessionDialog
    appModel --> CommandDialog
    appModel --> ModelDialog
    appModel --> ThemeDialog
    appModel --> FilepickerCmp
    appModel --> PermissionDialogCmp
    appModel --> InitDialogCmp
    appModel --> MultiArgumentsDialogCmp
```

**Dialog State Management:**

| Dialog Type | State Field | Show Flag | Purpose |
|------------|------------|-----------|---------|
| Permission Dialog | `permissions` | `showPermissions` | Approve/deny tool execution requests |
| Help Dialog | `help` | `showHelp` | Display keyboard shortcuts |
| Quit Dialog | `quit` | `showQuit` | Confirm application exit |
| Session Dialog | `sessionDialog` | `showSessionDialog` | Switch between conversation sessions |
| Command Dialog | `commandDialog` | `showCommandDialog` | Execute predefined commands |
| Model Dialog | `modelDialog` | `showModelDialog` | Select LLM model |
| Init Dialog | `initDialog` | `showInitDialog` | First-run project initialization |
| Filepicker Dialog | `filepicker` | `showFilepicker` | Attach files to messages |
| Theme Dialog | `themeDialog` | `showThemeDialog` | Switch UI themes |
| Multi-Arguments Dialog | `multiArgumentsDialog` | `showMultiArgumentsDialog` | Enter command arguments |

**Sources:** [internal/tui/tui.go:108-137]()

---

## Dialog Lifecycle

Each dialog follows the standard Bubble Tea lifecycle pattern with three phases: initialization, update, and view rendering.

```mermaid
stateDiagram-v2
    [*] --> Hidden
    Hidden --> Initializing: Trigger Event
    Initializing --> Visible: Init() Complete
    Visible --> Processing: User Input
    Processing --> Visible: Update() Returns
    Visible --> Closing: Close Message
    Closing --> Hidden: showFlag = false
    Hidden --> [*]
    
    note right of Initializing
        Init() called
        Subscribe to events
        Load initial data
    end note
    
    note right of Processing
        Update() handles:
        - tea.KeyMsg
        - tea.WindowSizeMsg
        - Custom messages
    end note
    
    note right of Closing
        Close messages:
        - CloseQuitMsg
        - CloseSessionDialogMsg
        - CloseCommandDialogMsg
        - etc.
    end note
```

### Initialization Phase

All dialogs are initialized in the `appModel.Init()` method, even if not immediately visible:

[internal/tui/tui.go:143-179]()

```go
func (a appModel) Init() tea.Cmd {
    var cmds []tea.Cmd
    // ... page initialization ...
    cmd = a.help.Init()
    cmds = append(cmds, cmd)
    cmd = a.sessionDialog.Init()
    cmds = append(cmds, cmd)
    cmd = a.commandDialog.Init()
    cmds = append(cmds, cmd)
    // ... other dialog initializations ...
    return tea.Batch(cmds...)
}
```

**Sources:** [internal/tui/tui.go:143-179]()

### Update Phase

Dialogs receive updates when their show flag is true. The `appModel.Update()` method routes messages to active dialogs and blocks keyboard input from propagating to underlying components:

[internal/tui/tui.go:608-627]()

The pattern for dialog updates:

1. Check if dialog is active (`if a.showSessionDialog`)
2. Pass message to dialog's Update method
3. Append returned commands to batch
4. Block KeyMsg propagation if dialog is active
5. Allow other message types to continue

**Sources:** [internal/tui/tui.go:580-657]()

### View Rendering Phase

Dialogs render as centered overlays using `layout.PlaceOverlay()`. The overlay is positioned at the center of the screen with a semi-transparent or styled background:

[internal/tui/tui.go:812-824]()

```go
if a.showSessionDialog {
    overlay := a.sessionDialog.View()
    row := lipgloss.Height(appView) / 2
    row -= lipgloss.Height(overlay) / 2
    col := lipgloss.Width(appView) / 2
    col -= lipgloss.Width(overlay) / 2
    appView = layout.PlaceOverlay(col, row, overlay, appView, true)
}
```

**Sources:** [internal/tui/tui.go:702-899]()

---

## Keyboard Shortcuts

Dialogs are triggered by keyboard shortcuts defined in the global `keyMap`:

```mermaid
graph LR
    subgraph "Global Shortcuts"
        CtrlC["ctrl+c<br/>keys.Quit"]
        CtrlS["ctrl+s<br/>keys.SwitchSession"]
        CtrlK["ctrl+k<br/>keys.Commands"]
        CtrlO["ctrl+o<br/>keys.Models"]
        CtrlF["ctrl+f<br/>keys.Filepicker"]
        CtrlT["ctrl+t<br/>keys.SwitchTheme"]
        CtrlH["ctrl+h / ctrl+?<br/>keys.Help"]
    end
    
    subgraph "Dialog Actions"
        QuitDialog2["QuitDialog<br/>showQuit=true"]
        SessionDialog2["SessionDialog<br/>showSessionDialog=true"]
        CommandDialog2["CommandDialog<br/>showCommandDialog=true"]
        ModelDialog2["ModelDialog<br/>showModelDialog=true"]
        FilepickerCmp2["FilepickerCmp<br/>showFilepicker=true"]
        ThemeDialog2["ThemeDialog<br/>showThemeDialog=true"]
        HelpCmp2["HelpCmp<br/>showHelp=true"]
    end
    
    CtrlC --> QuitDialog2
    CtrlS --> SessionDialog2
    CtrlK --> CommandDialog2
    CtrlO --> ModelDialog2
    CtrlF --> FilepickerCmp2
    CtrlT --> ThemeDialog2
    CtrlH --> HelpCmp2
```

### Shortcut Definitions

[internal/tui/tui.go:44-81]()

| Shortcut | Binding | Dialog | Description |
|----------|---------|--------|-------------|
| `ctrl+c` | `keys.Quit` | Quit Dialog | Show quit confirmation |
| `ctrl+s` | `keys.SwitchSession` | Session Dialog | Switch conversation session |
| `ctrl+k` | `keys.Commands` | Command Dialog | Open command palette |
| `ctrl+o` | `keys.Models` | Model Dialog | Select LLM model |
| `ctrl+f` | `keys.Filepicker` | Filepicker | Attach files to messages |
| `ctrl+t` | `keys.SwitchTheme` | Theme Dialog | Switch UI theme |
| `ctrl+h` / `ctrl+?` | `keys.Help` | Help Dialog | Toggle keyboard shortcuts |
| `esc` | `returnKey` | All Dialogs | Close active dialog |

**Sources:** [internal/tui/tui.go:27-96]()

---

## Dialog-Specific Behavior

### Permission Dialog

The Permission Dialog is unique because it's triggered by events from the pub-sub system rather than keyboard shortcuts. When tools require user approval, a `permission.PermissionRequest` event is published:

[internal/tui/tui.go:274-289]()

```go
case pubsub.Event[permission.PermissionRequest]:
    a.showPermissions = true
    return a, a.permissions.SetPermissions(msg.Payload)
case dialog.PermissionResponseMsg:
    switch msg.Action {
    case dialog.PermissionAllow:
        a.app.Permissions.Grant(msg.Permission)
    case dialog.PermissionAllowForSession:
        a.app.Permissions.GrantPersistant(msg.Permission)
    case dialog.PermissionDeny:
        a.app.Permissions.Deny(msg.Permission)
    }
    a.showPermissions = false
```

**Sources:** [internal/tui/tui.go:274-289]()

### Session Dialog

The Session Dialog loads available sessions when opened and tracks the currently selected session:

[internal/tui/tui.go:477-491]()

```go
case key.Matches(msg, keys.SwitchSession):
    if a.currentPage == page.ChatPage && !a.showQuit && !a.showPermissions && !a.showCommandDialog {
        sessions, err := a.app.Sessions.List(context.Background())
        if err != nil {
            return a, util.ReportError(err)
        }
        if len(sessions) == 0 {
            return a, util.ReportWarn("No sessions available")
        }
        a.sessionDialog.SetSessions(sessions)
        a.showSessionDialog = true
        return a, nil
    }
```

When a session is selected, the dialog closes and a `dialog.SessionSelectedMsg` is dispatched:

[internal/tui/tui.go:402-407]()

**Sources:** [internal/tui/tui.go:477-491](), [internal/tui/tui.go:402-407]()

### Command Dialog

The Command Dialog displays registered commands and executes their handlers. Commands are registered using `RegisterCommand()`:

[internal/tui/tui.go:666-678]()

Built-in commands include:

1. **Initialize Project** (`"init"`) - Creates/updates OpenCode.md memory file [internal/tui/tui.go:924-942]()
2. **Compact Session** (`"compact"`) - Triggers session summarization [internal/tui/tui.go:944-953]()

Custom commands are loaded from configuration files at initialization [internal/tui/tui.go:954-962]().

When a command is selected:

[internal/tui/tui.go:409-416]()

```go
case dialog.CommandSelectedMsg:
    a.showCommandDialog = false
    if msg.Command.Handler != nil {
        return a, msg.Command.Handler(msg.Command)
    }
    return a, util.ReportInfo("Command selected: " + msg.Command.Title)
```

**Sources:** [internal/tui/tui.go:409-416](), [internal/tui/tui.go:666-678](), [internal/tui/tui.go:924-962]()

### Multi-Arguments Dialog

Some commands require arguments. The Multi-Arguments Dialog is shown when a command contains placeholders like `$arg_name`:

[internal/tui/tui.go:417-443]()

```go
case dialog.ShowMultiArgumentsDialogMsg:
    a.multiArgumentsDialog = dialog.NewMultiArgumentsDialogCmp(msg.CommandID, msg.Content, msg.ArgNames)
    a.showMultiArgumentsDialog = true
    return a, a.multiArgumentsDialog.Init()

case dialog.CloseMultiArgumentsDialogMsg:
    a.showMultiArgumentsDialog = false
    if msg.Submit {
        content := msg.Content
        for name, value := range msg.Args {
            placeholder := "$" + name
            content = strings.ReplaceAll(content, placeholder, value)
        }
        return a, util.CmdHandler(dialog.CommandRunCustomMsg{
            Content: content,
            Args:    msg.Args,
        })
    }
```

**Sources:** [internal/tui/tui.go:417-443]()

### Model Dialog

The Model Dialog allows users to switch between available LLM models. When a model is selected:

[internal/tui/tui.go:359-367]()

```go
case dialog.ModelSelectedMsg:
    a.showModelDialog = false
    model, err := a.app.CoderAgent.Update(config.AgentCoder, msg.Model.ID)
    if err != nil {
        return a, util.ReportError(err)
    }
    return a, util.ReportInfo(fmt.Sprintf("Model changed to %s", model.Name))
```

**Sources:** [internal/tui/tui.go:359-367](), [internal/tui/tui.go:503-512]()

### Init Dialog

The Init Dialog appears on first run to prompt users to initialize their project:

[internal/tui/tui.go:167-177]()

```go
cmd := func() tea.Msg {
    shouldShow, err := config.ShouldShowInitDialog()
    if err != nil {
        return util.InfoMsg{
            Type: util.InfoTypeError,
            Msg:  "Failed to check init status: " + err.Error(),
        }
    }
    return dialog.ShowInitDialogMsg{Show: shouldShow}
}
```

When closed, the project is marked as initialized:

[internal/tui/tui.go:373-392]()

**Sources:** [internal/tui/tui.go:167-177](), [internal/tui/tui.go:373-392]()

### Theme Dialog

The Theme Dialog allows runtime theme switching. When a theme is changed:

[internal/tui/tui.go:350-353]()

```go
case dialog.ThemeChangedMsg:
    a.pages[a.currentPage], cmd = a.pages[a.currentPage].Update(msg)
    a.showThemeDialog = false
    return a, tea.Batch(cmd, util.ReportInfo("Theme changed to: "+msg.ThemeName))
```

The change propagates to all components that need to update their styling.

**Sources:** [internal/tui/tui.go:350-353](), [internal/tui/tui.go:513-520]()

---

## Message Flow

Dialog interactions generate messages that flow through the application:

```mermaid
sequenceDiagram
    participant User
    participant appModel
    participant Dialog
    participant App
    participant ChatPage
    
    User->>appModel: "Keyboard Shortcut<br/>(e.g., ctrl+s)"
    appModel->>appModel: "Set show flag<br/>showSessionDialog=true"
    appModel->>Dialog: "Update(tea.KeyMsg)"
    Dialog-->>appModel: "tea.Cmd"
    appModel->>Dialog: "View()"
    Dialog-->>appModel: "Overlay string"
    appModel->>User: "Display overlay"
    
    User->>Dialog: "Select item<br/>(e.g., session)"
    Dialog->>appModel: "SelectionMsg<br/>(e.g., SessionSelectedMsg)"
    appModel->>appModel: "Set show flag<br/>showSessionDialog=false"
    appModel->>ChatPage: "Forward message"
    ChatPage->>App: "Update session"
    App-->>ChatPage: "Result"
    ChatPage-->>appModel: "tea.Cmd"
    appModel->>User: "Status update"
```

### Close Messages

Each dialog type has a corresponding close message:

| Dialog | Close Message |
|--------|--------------|
| Quit Dialog | `dialog.CloseQuitMsg` |
| Session Dialog | `dialog.CloseSessionDialogMsg` |
| Command Dialog | `dialog.CloseCommandDialogMsg` |
| Model Dialog | `dialog.CloseModelDialogMsg` |
| Init Dialog | `dialog.CloseInitDialogMsg` |
| Theme Dialog | `dialog.CloseThemeDialogMsg` |
| Multi-Arguments Dialog | `dialog.CloseMultiArgumentsDialogMsg` |
| Completion Dialog | `dialog.CompletionDialogCloseMsg` |

**Sources:** [internal/tui/tui.go:294-357]()

### Selection Messages

Selection messages carry the user's choice from the dialog:

| Dialog | Selection Message | Payload |
|--------|------------------|---------|
| Session Dialog | `dialog.SessionSelectedMsg` | `session.Session` |
| Command Dialog | `dialog.CommandSelectedMsg` | `dialog.Command` |
| Model Dialog | `dialog.ModelSelectedMsg` | `models.Model` |
| Permission Dialog | `dialog.PermissionResponseMsg` | Permission action + request |
| Theme Dialog | `dialog.ThemeChangedMsg` | Theme name |
| Completion Dialog | `dialog.CompletionSelectedMsg` | Completion value |

**Sources:** [internal/tui/tui.go:274-416](), [internal/tui/components/chat/editor.go:146-153]()

---

## Overlay Rendering

Dialogs render as centered overlays using the `layout.PlaceOverlay()` function. The rendering order determines which dialog appears on top when multiple dialogs are active.

### Rendering Order (Bottom to Top)

1. Main application view (chat page or logs page)
2. Status bar
3. Permission dialog (if active)
4. Filepicker dialog (if active)
5. Compacting status overlay (if compacting)
6. Help dialog (if active)
7. Quit dialog (if active)
8. Session dialog (if active)
9. Model dialog (if active)
10. Command dialog (if active)
11. Init dialog (if active)
12. Theme dialog (if active)
13. Multi-arguments dialog (if active)

[internal/tui/tui.go:702-899]()

### Overlay Positioning

All dialogs use consistent centering logic:

```go
overlay := a.sessionDialog.View()
row := lipgloss.Height(appView) / 2
row -= lipgloss.Height(overlay) / 2
col := lipgloss.Width(appView) / 2
col -= lipgloss.Width(overlay) / 2
appView = layout.PlaceOverlay(col, row, overlay, appView, true)
```

The last parameter (`true`) indicates that the overlay should be rendered with a backdrop effect (darkening/blurring the background).

**Sources:** [internal/tui/tui.go:702-899]()

---

## Dialog Interaction Patterns

### Modal Blocking

When a dialog is active, keyboard messages are blocked from reaching underlying components:

[internal/tui/tui.go:580-657]()

```go
if a.showQuit {
    q, quitCmd := a.quit.Update(msg)
    a.quit = q.(dialog.QuitDialog)
    cmds = append(cmds, quitCmd)
    // Only block key messages send all other messages down
    if _, ok := msg.(tea.KeyMsg); ok {
        return a, tea.Batch(cmds...)
    }
}
```

This ensures that dialogs have exclusive keyboard control while visible, preventing accidental interactions with the chat interface.

**Sources:** [internal/tui/tui.go:580-657]()

### Priority Shortcuts

The quit shortcut (`ctrl+c`) has the highest priority and closes all other dialogs when triggered:

[internal/tui/tui.go:455-476]()

```go
case key.Matches(msg, keys.Quit):
    a.showQuit = !a.showQuit
    if a.showHelp {
        a.showHelp = false
    }
    if a.showSessionDialog {
        a.showSessionDialog = false
    }
    if a.showCommandDialog {
        a.showCommandDialog = false
    }
    if a.showFilepicker {
        a.showFilepicker = false
        a.filepicker.ToggleFilepicker(a.showFilepicker)
    }
    // ... closes all other dialogs ...
```

**Sources:** [internal/tui/tui.go:455-476]()

### Context-Aware Dialog Opening

Some dialogs only open in specific contexts:

```go
case key.Matches(msg, keys.SwitchSession):
    if a.currentPage == page.ChatPage && !a.showQuit && !a.showPermissions && !a.showCommandDialog {
        // Load and show session dialog
    }
```

This prevents dialogs from appearing when:
- Not on the correct page
- Another dialog is already active
- The agent is busy processing

**Sources:** [internal/tui/tui.go:477-520]()

---

## Integration with Chat Interface

The completion dialog in the chat interface operates differently from global dialogs. It's managed by the chat page rather than the app model:

[internal/tui/page/chat.go:22-30]()

```go
type chatPage struct {
    app                  *app.App
    editor               layout.Container
    messages             layout.Container
    layout               layout.SplitPaneLayout
    session              session.Session
    completionDialog     dialog.CompletionDialog
    showCompletionDialog bool
}
```

The completion dialog appears when the user types `@` in the editor:

[internal/tui/page/chat.go:105-107]()

And renders at the bottom of the screen above the editor:

[internal/tui/page/chat.go:189-203]()

**Sources:** [internal/tui/page/chat.go:22-30](), [internal/tui/page/chat.go:105-107](), [internal/tui/page/chat.go:189-203]()

---

## Summary

The Dialog System provides a comprehensive modal interaction layer for OpenCode's TUI. Key characteristics include:

- **Ten dialog types** covering permissions, navigation, configuration, and file operations
- **Lifecycle management** following Bubble Tea's Init/Update/View pattern
- **Keyboard shortcuts** for quick access to common operations
- **Modal blocking** to ensure focused interaction
- **Overlay rendering** with consistent centering and backdrop effects
- **Message-based communication** between dialogs and application components
- **Context-aware behavior** preventing conflicts between dialogs and agent operations

All dialogs integrate seamlessly with the pub-sub event system, theme management, and the main application lifecycle.

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/llm/agent/agent.go](internal/llm/agent/agent.go)
- [internal/llm/tools/edit.go](internal/llm/tools/edit.go)
- [internal/llm/tools/write.go](internal/llm/tools/write.go)

</details>



The Tool System provides a plugin-based framework that allows AI agents to interact with the file system, execute commands, and access external services through a standardized interface. All tool execution flows through a permission system that gates operations requiring user approval. This architecture enables agents to perform complex tasks while maintaining security boundaries and user control.

For specific tool implementations, see [File System Tools](#6.1), [Shell and Network Tools](#6.2), and [MCP and External Tools](#6.3).

## BaseTool Interface

All tools in OpenCode implement the `BaseTool` interface, which defines two core methods for tool metadata and execution:

**BaseTool Interface Structure**

```go
type BaseTool interface {
    Info() ToolInfo
    Run(ctx context.Context, call ToolCall) (ToolResponse, error)
}
```

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `Info()` | `ToolInfo` | Provides tool metadata, parameters schema, and description for the LLM |
| `Run()` | `ToolResponse`, `error` | Executes the tool with validated parameters and returns results |

The interface design enables polymorphic tool handling by the agent, allowing new tools to be added without modifying the core agent logic.

Sources: [internal/llm/tools/edit.go:94-122](), [internal/llm/tools/write.go:74-98]()

### Tool Metadata: ToolInfo Structure

The `ToolInfo` structure provides comprehensive metadata that enables LLMs to understand tool capabilities and usage:

| Field | Type | Purpose |
|-------|------|---------|
| `Name` | `string` | Unique identifier for tool invocation |
| `Description` | `string` | Detailed usage instructions, examples, and constraints |
| `Parameters` | `map[string]any` | JSON schema defining input parameters |
| `Required` | `[]string` | List of mandatory parameter names |

**Example: Edit Tool ToolInfo**

The `edit` tool demonstrates comprehensive parameter schema definition with type specifications and descriptions for each parameter:

[internal/llm/tools/edit.go:102-122]()

The description field is particularly important as it serves as the primary documentation for the LLM, including usage guidelines, requirements, and error conditions.

Sources: [internal/llm/tools/edit.go:44-92](), [internal/llm/tools/write.go:42-72]()

### Tool Execution: ToolCall and ToolResponse

**ToolCall Structure**
```go
type ToolCall struct {
    ID    string
    Name  string
    Input string  // JSON-encoded parameters
}
```

The `ToolCall` encapsulates a tool invocation request from the LLM, including a unique ID for tracking and JSON-encoded input parameters.

**ToolResponse Structure**
```go
type ToolResponse struct {
    Content  string
    Metadata map[string]any
    IsError  bool
}
```

Tools return structured responses that indicate success or failure along with optional metadata. Common response helpers include:

- `NewTextResponse(content string)`: Success response with text content
- `NewTextErrorResponse(message string)`: Error response with error message
- `WithResponseMetadata(response, metadata)`: Attaches execution metadata (diffs, timings, etc.)

Sources: [internal/llm/tools/edit.go:124-171](), [internal/llm/tools/write.go:100-227]()

## Tool Discovery and Registration

The agent initializes with a collection of `BaseTool` implementations that are registered during application startup. Tool discovery occurs through explicit registration rather than dynamic scanning:

**Tool Registration Flow**

```mermaid
graph TB
    AppInit["App Initialization"]
    CreateServices["Create Services<br/>(LSP, Permission, History)"]
    CreateTools["Create Tool Instances"]
    FileTools["File Tools<br/>(edit, write, view, glob, grep, ls, patch)"]
    SystemTools["System Tools<br/>(bash, fetch, sourcegraph, diagnostics)"]
    MCPTools["MCP Tools<br/>(Dynamic from servers)"]
    AgentTools["Agent Tool<br/>(Sub-task delegation)"]
    AgentInit["Agent Initialization"]
    ToolSlice["[]BaseTool slice"]
    
    AppInit --> CreateServices
    CreateServices --> CreateTools
    CreateTools --> FileTools
    CreateTools --> SystemTools
    CreateTools --> MCPTools
    CreateTools --> AgentTools
    FileTools --> ToolSlice
    SystemTools --> ToolSlice
    MCPTools --> ToolSlice
    AgentTools --> ToolSlice
    ToolSlice --> AgentInit
    
    style ToolSlice fill:#f9f9f9
    style AgentInit fill:#f9f9f9
```

Each tool receives dependencies through constructor injection:

**Common Tool Dependencies**

| Dependency | Type | Purpose |
|------------|------|---------|
| `lspClients` | `map[string]*lsp.Client` | LSP integration for diagnostics |
| `permissions` | `permission.Service` | Permission gating for operations |
| `files` | `history.Service` | File version tracking and history |

Tools that require these services receive them during construction, establishing dependency injection patterns that facilitate testing and modularity.

Sources: [internal/llm/tools/edit.go:94-100](), [internal/llm/tools/write.go:74-80]()

## Parameter Validation and Parsing

Tools receive parameters as JSON-encoded strings in the `ToolCall.Input` field. Each tool performs its own parameter validation and parsing using Go's `encoding/json` package:

**Parameter Validation Flow**

```mermaid
graph TB
    ToolCall["ToolCall<br/>{ID, Name, Input}"]
    Unmarshal["json.Unmarshal"]
    ParamsStruct["Tool-specific params struct<br/>(e.g., EditParams, WriteParams)"]
    ValidateRequired["Validate required fields"]
    ValidateTypes["Validate field types and values"]
    NormalizePaths["Normalize file paths"]
    Ready["Parameters ready for execution"]
    ErrorResponse["Return error ToolResponse"]
    
    ToolCall --> Unmarshal
    Unmarshal --> ParamsStruct
    Unmarshal --> ErrorResponse
    ParamsStruct --> ValidateRequired
    ValidateRequired --> ValidateTypes
    ValidateRequired --> ErrorResponse
    ValidateTypes --> NormalizePaths
    ValidateTypes --> ErrorResponse
    NormalizePaths --> Ready
    
    style ErrorResponse fill:#ffe0e0
    style Ready fill:#e0ffe0
```

**Example: EditParams Structure**

[internal/llm/tools/edit.go:20-24]()

**Validation Steps**

1. **JSON Unmarshaling**: Convert JSON string to typed struct
   ```go
   var params EditParams
   if err := json.Unmarshal([]byte(call.Input), &params); err != nil {
       return NewTextErrorResponse("invalid parameters"), nil
   }
   ```

2. **Required Field Validation**: Check presence of mandatory fields
   ```go
   if params.FilePath == "" {
       return NewTextErrorResponse("file_path is required"), nil
   }
   ```

3. **Path Normalization**: Convert relative paths to absolute paths
   ```go
   if !filepath.IsAbs(params.FilePath) {
       wd := config.WorkingDirectory()
       params.FilePath = filepath.Join(wd, params.FilePath)
   }
   ```

Parameter validation errors return `ToolResponse` with `IsError: true` rather than Go errors, allowing the agent to continue processing with informative feedback to the LLM.

Sources: [internal/llm/tools/edit.go:124-138](), [internal/llm/tools/write.go:100-118]()

## Tool Execution Flow

Tool execution in the agent follows a multi-step pipeline that includes LLM response streaming, tool call extraction, permission checking, and result processing:

**Complete Tool Execution Pipeline**

```mermaid
sequenceDiagram
    participant Provider as "LLM Provider"
    participant Agent as "agent.streamAndHandleEvents"
    participant Tool as "BaseTool.Run()"
    participant Permission as "permission.Service"
    participant History as "history.Service"
    participant LSP as "LSP Clients"
    
    Provider->>Agent: EventToolUseStart
    Agent->>Agent: assistantMsg.AddToolCall()
    Agent->>Agent: Update message in DB
    
    Provider->>Agent: EventToolUseStop
    Agent->>Agent: assistantMsg.FinishToolCall()
    
    Provider->>Agent: EventComplete
    Agent->>Agent: Extract all tool calls
    
    loop For each tool call
        Agent->>Agent: Find tool by name
        Agent->>Tool: Run(ctx, ToolCall)
        
        Tool->>Tool: Parse parameters
        Tool->>Tool: Validate inputs
        
        alt Permission Required
            Tool->>Permission: Request(CreatePermissionRequest)
            Permission-->>Tool: Approved/Denied
            
            alt Permission Denied
                Tool-->>Agent: ToolResponse{IsError: true}
                Agent->>Agent: Mark remaining tools as cancelled
                Agent->>Agent: Set FinishReason = PermissionDenied
            end
        end
        
        Tool->>Tool: Execute operation
        Tool->>History: Record file changes
        Tool->>LSP: Get diagnostics
        Tool-->>Agent: ToolResponse
    end
    
    Agent->>Agent: Create tool result message
    Agent->>Provider: Continue with tool results
```

Sources: [internal/llm/agent/agent.go:322-438]()

### Context Propagation

Tools receive execution context through `context.Context` containing session and message identifiers required for permission tracking and history recording:

**Context Value Extraction**

```go
sessionID, messageID := GetContextValues(ctx)
if sessionID == "" || messageID == "" {
    return ToolResponse{}, fmt.Errorf("session ID and message ID are required")
}
```

| Context Key | Type | Purpose |
|-------------|------|---------|
| `SessionIDContextKey` | `string` | Session tracking for permissions and history |
| `MessageIDContextKey` | `string` | Message correlation for audit logging |

Tools that modify system state or access sensitive resources must extract these context values before requesting permissions or recording changes.

Sources: [internal/llm/tools/edit.go:189-192](), [internal/llm/tools/write.go:153-156]()

### Tool Call Iteration and Error Handling

The agent processes tool calls sequentially, with special handling for permission denials and cancellations:

**Tool Call Processing Logic** [internal/llm/agent/agent.go:350-421]()

1. **Tool Lookup**: Find tool by name in registered tools list
2. **Tool Execution**: Invoke `Run()` with context and parameters
3. **Permission Denial**: If denied, mark all remaining tool calls as cancelled
4. **Cancellation Check**: Check `ctx.Done()` between each tool call
5. **Result Aggregation**: Collect all tool results into `ToolResult` message

When a permission is denied, the agent sets the message finish reason to `FinishReasonPermissionDenied` and creates error responses for all subsequent tool calls in the same batch, preventing partial execution.

Sources: [internal/llm/agent/agent.go:350-421]()

## Permission Gating

All file-modifying and potentially destructive operations flow through the permission system, which implements three approval modes:

**Permission System Architecture**

```mermaid
graph TB
    ToolExecution["Tool Execution"]
    GetContext["Extract sessionID<br/>from context"]
    CreateRequest["CreatePermissionRequest"]
    PermissionService["permission.Service.Request()"]
    
    subgraph "Permission Decision Logic"
        CheckNonInteractive["Check if non-interactive mode"]
        CheckSessionApproval["Check session-wide approval"]
        CheckDialog["User permission dialog"]
    end
    
    AutoApprove["Auto-approve<br/>(non-interactive mode)"]
    SessionApprove["Session-wide approval<br/>(previously approved)"]
    UserApprove["User approves<br/>(interactive dialog)"]
    UserDeny["User denies"]
    
    Granted["Permission Granted<br/>Execute operation"]
    Denied["Permission Denied<br/>Return error"]
    
    ToolExecution --> GetContext
    GetContext --> CreateRequest
    CreateRequest --> PermissionService
    
    PermissionService --> CheckNonInteractive
    CheckNonInteractive -->|Yes| AutoApprove
    CheckNonInteractive -->|No| CheckSessionApproval
    CheckSessionApproval -->|Found| SessionApprove
    CheckSessionApproval -->|Not found| CheckDialog
    CheckDialog --> UserApprove
    CheckDialog --> UserDeny
    
    AutoApprove --> Granted
    SessionApprove --> Granted
    UserApprove --> Granted
    UserDeny --> Denied
    
    style Granted fill:#e0ffe0
    style Denied fill:#ffe0e0
```

### CreatePermissionRequest Structure

Tools construct permission requests with detailed operation information:

```go
type CreatePermissionRequest struct {
    SessionID   string
    Path        string
    ToolName    string
    Action      string
    Description string
    Params      interface{}
}
```

**Permission Request Example** [internal/llm/tools/edit.go:204-216]()

The `Params` field contains tool-specific data displayed to the user in the permission dialog, such as file diffs for edit operations.

### Permission Approval Modes

| Mode | Trigger | Behavior | Use Case |
|------|---------|----------|----------|
| Auto-approve | Non-interactive mode (`-p` flag) | Automatically grants all permissions | Scripting and automation |
| Session-wide | User selects "Allow for session" | Stores approval for current session | Repeated operations |
| One-time | User selects "Allow" | Grants permission for single operation | Careful review |

For file operations, the permission dialog displays unified diffs showing exact changes, enabling informed approval decisions.

Sources: [internal/llm/tools/edit.go:204-219](), [internal/llm/tools/write.go:169-184]()

## Safety Mechanisms

File manipulation tools implement multiple safety layers to prevent data loss and unintended modifications:

### Read-Before-Write Enforcement

Tools that modify files require prior read operations to ensure awareness of current content:

[internal/llm/tools/edit.go:266-268]()

The tool tracks file read times using an internal registry and validates that files were read before allowing modifications.

### Modification Time Validation

File modification timestamps are checked to detect concurrent changes by users or other processes:

[internal/llm/tools/edit.go:270-277]()

This prevents tools from overwriting manual user edits that occurred after the LLM last read the file.

### Uniqueness Guarantees for Edits

The `edit` tool requires `old_string` to appear exactly once in the file, preventing ambiguous replacements:

[internal/llm/tools/edit.go:291-294]()

This ensures surgical edits target the intended location and fail safely if multiple matches exist.

### Diff Generation and Preview

Before executing file operations, tools generate unified diffs showing exact changes:

[internal/llm/tools/edit.go:194-198]()

These diffs are displayed in permission dialogs, allowing users to review changes before approval. The diff generation includes line addition/removal counts for quick assessment.

Sources: [internal/llm/tools/edit.go:266-294](), [internal/llm/tools/edit.go:194-198](), [internal/llm/tools/write.go:125-130]()

## Tool Response Handling

After tool execution completes, the agent processes responses and converts them into message history for subsequent LLM requests:

**Tool Result Message Creation**

```mermaid
graph TB
    ToolResults["Collect all ToolResponse objects"]
    CreateParts["Convert to ContentPart array"]
    ToolResultPart["message.ToolResult{<br/>ToolCallID, Content, Metadata, IsError}"]
    CreateMessage["messages.Create()<br/>Role: Tool"]
    AppendHistory["Append to message history"]
    ContinueLLM["Continue LLM request<br/>with tool results"]
    
    ToolResults --> CreateParts
    CreateParts --> ToolResultPart
    ToolResultPart --> CreateMessage
    CreateMessage --> AppendHistory
    AppendHistory --> ContinueLLM
    
    style CreateMessage fill:#f9f9f9
    style ContinueLLM fill:#f9f9f9
```

**Tool Result Structure** [internal/llm/agent/agent.go:425-432]()

Each tool result is converted to a `message.ToolResult` containing:
- `ToolCallID`: Links result to original tool call
- `Content`: Text response from tool execution
- `Metadata`: Optional structured data (diffs, timing, etc.)
- `IsError`: Indicates execution failure

The agent creates a message with role `Tool` containing all results, which is then appended to the conversation history before the next LLM request.

### Response Metadata

Tools can attach structured metadata to responses using `WithResponseMetadata()`:

**EditResponseMetadata Example** [internal/llm/tools/edit.go:31-35]()

Common metadata includes:
- **Diffs**: Unified diff output for file changes
- **Additions/Removals**: Line count statistics
- **Diagnostics**: LSP error and warning information

This metadata is available for display in the TUI but not passed to the LLM, keeping response payloads focused on textual content.

Sources: [internal/llm/agent/agent.go:350-438](), [internal/llm/tools/edit.go:31-35](), [internal/llm/tools/edit.go:243-250]()

## LSP Integration

Tools that modify code files integrate with Language Server Protocol clients to provide real-time diagnostic feedback:

**LSP Diagnostic Flow**

```mermaid
graph TB
    ToolExecution["Tool modifies file"]
    RecordWrite["recordFileWrite(filePath)"]
    LSPNotify["Notify LSP clients<br/>didChange event"]
    WaitDiagnostics["waitForLspDiagnostics()<br/>(up to 3 seconds)"]
    GetDiagnostics["getDiagnostics(filePath)"]
    AppendResponse["Append to ToolResponse"]
    
    ToolExecution --> RecordWrite
    RecordWrite --> LSPNotify
    LSPNotify --> WaitDiagnostics
    WaitDiagnostics --> GetDiagnostics
    GetDiagnostics --> AppendResponse
    
    style WaitDiagnostics fill:#fff9e0
    style AppendResponse fill:#f9f9f9
```

**Diagnostic Integration** [internal/llm/tools/edit.go:166-170]()

The workflow:
1. Tool writes file to disk
2. File write is recorded, triggering LSP notification
3. Tool waits briefly for LSP analysis
4. Diagnostics (errors, warnings) are retrieved
5. Diagnostics are appended to tool response text

This provides the LLM with immediate feedback about code correctness, enabling it to fix issues in subsequent tool calls.

Sources: [internal/llm/tools/edit.go:166-170](), [internal/llm/tools/write.go:215-220]()

## Error Handling and Response Types

Tools return structured responses through the `ToolResponse` type, which supports both success and error conditions with optional metadata.

**Response Types:**
- `NewTextResponse()`: Successful execution with text output
- `NewTextErrorResponse()`: Error condition with descriptive message
- `WithResponseMetadata()`: Adds execution metadata (timing, etc.)

**Error Categories:**
- **Parameter errors**: Invalid or missing input parameters
- **Permission errors**: Access denied by permission system  
- **Execution errors**: Runtime failures during tool execution
- **Resource errors**: Timeout, size limits, or resource exhaustion

Sources: [internal/llm/tools/bash.go:323-326](), [internal/llm/tools/fetch.go:103-104](), [internal/llm/agent/mcp-tools.go:59-83]()

---

# Page: File System Tools

# File System Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/diff/diff.go](internal/diff/diff.go)
- [internal/llm/tools/edit.go](internal/llm/tools/edit.go)
- [internal/llm/tools/write.go](internal/llm/tools/write.go)

</details>



## Purpose and Scope

This document covers the file system manipulation tools available in OpenCode's LLM tool ecosystem. These tools enable the AI assistant to interact with the file system by reading, writing, editing, and searching files. The file system tools are part of the broader LLM Tools system and integrate with OpenCode's permission system, LSP integration, and file history tracking.

For information about system integration tools like bash execution, see [System Integration Tools](#6.2). For details about MCP and external tool connectivity, see [MCP and External Tools](#6.3). For security aspects, see [Security and Permissions](#7).

## Overview of File System Tools

OpenCode provides eight core file system tools that allow the AI assistant to manipulate files and directories:

| Tool | Purpose | Primary Use Case |
|------|---------|------------------|
| `edit` | Replace text in existing files | Precise code modifications with uniqueness validation |
| `write` | Create or overwrite entire files | File creation and bulk content updates |
| `view` | Read file contents with line numbers | File examination with pagination support |
| `glob` | Find files by pattern matching | File discovery using glob patterns |
| `grep` | Search file contents by pattern | Code search with regex or literal text |
| `ls` | List directory contents | Directory exploration with filtering |
| `patch` | Apply unified diff patches | Applying multi-file or complex changes |
| `diagnostics` | Retrieve LSP diagnostics | Getting compiler/linter errors and warnings |

Sources: [README.md:406-417]()

### File System Tools Architecture

**Figure: File System Tools Component Structure**

```mermaid
graph TB
    subgraph "Tool Implementations"
        EditTool["editTool<br/>EditToolName='edit'"]
        WriteTool["writeTool<br/>WriteToolName='write'"] 
        ViewTool["viewTool<br/>ViewToolName='view'"]
        GlobTool["globTool<br/>GlobToolName='glob'"]
        GrepTool["grepTool<br/>GrepToolName='grep'"]
        LsTool["lsTool<br/>LsToolName='ls'"]
        PatchTool["patchTool<br/>PatchToolName='patch'"]
        DiagnosticsTool["diagnosticsTool<br/>DiagnosticsToolName='diagnostics'"]
    end
    
    subgraph "Core Services"
        PermSvc["permission.Service<br/>Request()"]
        HistorySvc["history.Service<br/>Create/CreateVersion()"]
        LSPMap["map[string]*lsp.Client<br/>GetDiagnostics()"]
    end
    
    subgraph "Tool Protocol"
        BaseTool["BaseTool interface<br/>Info()/Run()"]
        ToolInfo["ToolInfo<br/>Name/Description/Parameters"]
        ToolResponse["ToolResponse<br/>Content/IsError/Metadata"]
        ToolCall["ToolCall<br/>Name/Input"]
    end
    
    subgraph "File System Layer"
        OsReadFile["os.ReadFile"]
        OsWriteFile["os.WriteFile"]
        OsStat["os.Stat"]
        OsMkdirAll["os.MkdirAll"]
        OsReadDir["os.ReadDir"]
    end
    
    subgraph "External Dependencies"
        Ripgrep["exec.Command('rg')"]
        Doublestar["doublestar.FilepathGlob()"]
        DiffGen["diff.GenerateDiff()"]
        Patch["patch.Apply()"]
    end
    
    EditTool --> PermSvc
    EditTool --> HistorySvc
    EditTool --> LSPMap
    WriteTool --> PermSvc
    WriteTool --> HistorySvc
    WriteTool --> LSPMap
    ViewTool --> LSPMap
    PatchTool --> PermSvc
    PatchTool --> HistorySvc
    DiagnosticsTool --> LSPMap
    
    EditTool --> BaseTool
    WriteTool --> BaseTool
    ViewTool --> BaseTool
    GlobTool --> BaseTool
    GrepTool --> BaseTool
    LsTool --> BaseTool
    PatchTool --> BaseTool
    DiagnosticsTool --> BaseTool
    
    BaseTool --> ToolInfo
    BaseTool --> ToolCall
    BaseTool --> ToolResponse
    
    EditTool --> OsReadFile
    EditTool --> OsWriteFile
    WriteTool --> OsReadFile
    WriteTool --> OsWriteFile
    ViewTool --> OsReadFile
    LsTool --> OsReadDir
    PatchTool --> OsReadFile
    PatchTool --> OsWriteFile
    
    EditTool --> DiffGen
    WriteTool --> DiffGen
    PatchTool --> Patch
    
    GlobTool --> Ripgrep
    GlobTool --> Doublestar
    GrepTool --> Ripgrep
```

Sources: [internal/llm/tools/edit.go:37-100](), [internal/llm/tools/write.go:30-80](), [internal/diff/diff.go:849-873]()

## Individual Tools

### Edit Tool

The `editTool` provides precise text replacement capabilities within files. It supports three main operations: replacing text, creating new files, and deleting content.

#### Core Structure

```mermaid
graph TB
    subgraph "Edit Tool Components"
        EditTool["editTool struct"]
        EditParams["EditParams struct"]
        EditPermissionsParams["EditPermissionsParams struct"]
        EditResponseMetadata["EditResponseMetadata struct"]
    end
    
    subgraph "Edit Operations"
        CreateNewFile["createNewFile()"]
        DeleteContent["deleteContent()"]
        ReplaceContent["replaceContent()"]
    end
    
    subgraph "Dependencies"
        LSPClients["lspClients map[string]*lsp.Client"]
        PermissionService["permissions permission.Service"]
        HistoryService["files history.Service"]
    end
    
    EditTool --> EditParams
    EditTool --> LSPClients
    EditTool --> PermissionService
    EditTool --> HistoryService
    
    EditTool --> CreateNewFile
    EditTool --> DeleteContent
    EditTool --> ReplaceContent
    
    CreateNewFile --> PermissionService
    DeleteContent --> PermissionService
    ReplaceContent --> PermissionService
```

The edit tool requires three parameters:
- `file_path`: Absolute path to the target file
- `old_string`: Text to replace (must be unique in the file)
- `new_string`: Replacement text

#### Key Features

- **Uniqueness Validation**: Ensures `old_string` appears exactly once in the file to prevent unintended modifications
- **File Safety**: Checks if files have been modified since last read
- **Permission Integration**: Requests user permission before making changes
- **History Tracking**: Records all file changes for version control
- **LSP Integration**: Updates language servers after modifications

Sources: [internal/llm/tools/edit.go:20-24](), [internal/llm/tools/edit.go:37-41](), [internal/llm/tools/edit.go:94-100]()

### Write Tool

The `writeTool` creates new files or overwrites existing ones with complete content.

#### Core Structure

The write tool uses `WriteParams` with `file_path` and `content` fields. It integrates with the same core services as the edit tool but focuses on complete file operations rather than targeted edits.

#### Key Features

- **Complete File Operations**: Creates or overwrites entire files
- **Directory Creation**: Automatically creates parent directories
- **Content Deduplication**: Avoids unnecessary writes when content is unchanged
- **Safety Checks**: Validates file modification times before writing

Sources: [internal/llm/tools/write.go:20-23](), [internal/llm/tools/write.go:30-34](), [internal/llm/tools/write.go:74-80]()

### View Tool

The `viewTool` reads file contents and displays them with line numbers.

#### Core Structure

```mermaid
graph TB
    subgraph "View Tool Components"
        ViewTool["viewTool struct"]
        ViewParams["ViewParams struct"]
        ViewResponseMetadata["ViewResponseMetadata struct"]
    end
    
    subgraph "View Operations"
        ReadTextFile["readTextFile()"]
        AddLineNumbers["addLineNumbers()"]
        IsImageFile["isImageFile()"]
        LineScanner["LineScanner struct"]
    end
    
    subgraph "Constants"
        MaxReadSize["MaxReadSize = 250KB"]
        DefaultReadLimit["DefaultReadLimit = 2000"]
        MaxLineLength["MaxLineLength = 2000"]
    end
    
    ViewTool --> ViewParams
    ViewTool --> ReadTextFile
    ReadTextFile --> LineScanner
    ReadTextFile --> AddLineNumbers
    ViewTool --> IsImageFile
    
    ViewTool --> MaxReadSize
    ViewTool --> DefaultReadLimit
    ViewTool --> MaxLineLength
```

#### Key Features

- **Line Numbering**: Displays content with line numbers for easy reference
- **Pagination**: Supports `offset` and `limit` parameters for large files
- **File Type Detection**: Identifies and handles image files appropriately
- **Size Limits**: Enforces maximum file size (250KB) and line length (2000 chars)
- **LSP Integration**: Notifies language servers when files are opened

Sources: [internal/llm/tools/view.go:18-22](), [internal/llm/tools/view.go:24-26](), [internal/llm/tools/view.go:34-37]()

### Glob Tool

The `globTool` finds files using pattern matching with glob syntax.

#### Core Structure

```mermaid
graph TB
    subgraph "Glob Tool Components"
        GlobTool["globTool struct"]
        GlobParams["GlobParams struct"]
        GlobResponseMetadata["GlobResponseMetadata struct"]
    end
    
    subgraph "Search Strategies"
        RipgrepSearch["runRipgrep()"]
        DoubleStar["fileutil.GlobWithDoublestar()"]
    end
    
    subgraph "Pattern Support"
        WildcardStar["* - any non-separator chars"]
        DoubleStar["** - any chars including separators"]
        QuestionMark["? - single non-separator char"]
        Brackets["[...] - character class"]
    end
    
    GlobTool --> GlobParams
    GlobTool --> RipgrepSearch
    RipgrepSearch --> DoubleStar
    
    GlobTool --> WildcardStar
    GlobTool --> DoubleStar
    GlobTool --> QuestionMark
    GlobTool --> Brackets
```

#### Key Features

- **Pattern Matching**: Supports standard glob patterns with wildcards and character classes
- **Performance Optimization**: Uses ripgrep when available, falls back to doublestar
- **Result Limiting**: Limits results to 100 files, sorted by modification time
- **Hidden File Filtering**: Automatically skips hidden files (starting with '.')

Sources: [internal/llm/tools/glob.go:56-59](), [internal/llm/tools/glob.go:66](), [internal/llm/tools/glob.go:129-141]()

### Grep Tool

The `grepTool` searches file contents using regular expressions or literal text matching.

#### Core Structure

**Figure: Grep Tool Implementation**

```mermaid
graph TB
    subgraph "Grep Tool Components"
        GrepTool["grepTool struct"]
        GrepParams["GrepParams<br/>pattern/path/include/literal_text"]
        GrepMatch["grepMatch<br/>File/Line/LineNumber"]
        GrepResponseMetadata["GrepResponseMetadata<br/>Matches/MatchCount"]
    end
    
    subgraph "Search Methods"
        RipgrepSearch["searchWithRipgrep()<br/>exec.Command('rg')"]
        RegexSearch["searchFilesWithRegex()<br/>regexp.Compile()"]
        EscapeRegex["escapeRegexPattern()<br/>regexp.QuoteMeta()"]
    end
    
    subgraph "Pattern Types"
        LiteralText["literal_text: true<br/>Escapes special chars"]
        RegexPattern["regex pattern<br/>Direct compilation"]
        IncludeFilter["include filter<br/>File globbing"]
    end
    
    subgraph "Constants"
        MaxResults["MaxGrepResults = 100"]
    end
    
    GrepTool --> GrepParams
    GrepTool --> RipgrepSearch
    RipgrepSearch --> RegexSearch
    GrepTool --> EscapeRegex
    
    GrepParams --> LiteralText
    GrepParams --> RegexPattern
    GrepParams --> IncludeFilter
    
    GrepTool --> MaxResults
```

#### Key Features

- **Dual Search Modes**: Supports both regex and literal text searching via `literal_text` parameter
- **Performance Optimization**: Uses `exec.Command("rg")` when available, falls back to `regexp` package
- **File Filtering**: Supports `include` patterns to limit search scope using glob matching
- **Result Formatting**: Returns matches with file paths, line numbers, and content in `grepMatch` structs
- **Result Limiting**: Limits results to `MaxGrepResults` (100) matches, sorted by modification time

Sources: [internal/llm/tools/grep.go:21-26](), [internal/llm/tools/grep.go:40](), [internal/llm/tools/grep.go:186-205]()

### LS Tool

The `lsTool` lists directory contents with optional filtering capabilities.

#### Core Structure

The `lsTool` accepts a `path` parameter and optional `ignore` patterns. It returns a list of files and directories with metadata including type (file/directory), size, and modification time. The tool supports filtering via glob patterns to exclude specific files or directories from the listing.

#### Key Features

- **Directory Enumeration**: Uses `os.ReadDir()` to list directory contents
- **Type Detection**: Distinguishes between files and directories in output
- **Size Information**: Includes file sizes in human-readable format
- **Ignore Patterns**: Supports glob patterns to filter out unwanted entries
- **Hidden File Handling**: Respects hidden file conventions

Sources: [README.md:412]()

### Patch Tool

The `patchTool` applies unified diff patches to files, enabling complex multi-line or multi-file modifications.

#### Core Structure

**Figure: Patch Tool Implementation**

```mermaid
graph TB
    subgraph "Patch Tool Components"
        PatchTool["patchTool struct"]
        PatchParams["PatchParams<br/>file_path/diff"]
        PatchPermissionsParams["PatchPermissionsParams<br/>file_path/diff"]
    end
    
    subgraph "Patch Operations"
        ParseDiff["ParseUnifiedDiff()<br/>diff.ParseUnifiedDiff()"]
        ApplyPatch["ApplyPatch()<br/>Applies hunks sequentially"]
        ValidatePatch["ValidatePatch()<br/>Checks file exists"]
    end
    
    subgraph "Dependencies"
        DiffParser["diff package<br/>ParseUnifiedDiff()"]
        PermSvc["permission.Service"]
        HistorySvc["history.Service"]
    end
    
    PatchTool --> PatchParams
    PatchTool --> ParseDiff
    PatchTool --> ApplyPatch
    PatchTool --> ValidatePatch
    
    ParseDiff --> DiffParser
    ApplyPatch --> PermSvc
    ApplyPatch --> HistorySvc
```

#### Key Features

- **Unified Diff Support**: Accepts standard unified diff format (output from `diff -u`)
- **Multi-hunk Application**: Applies multiple hunks within a single patch
- **Validation**: Verifies file existence and patch applicability before applying
- **Permission Integration**: Requests approval showing the full diff preview
- **History Tracking**: Records patch application in file history
- **Error Recovery**: Provides detailed error messages for failed patch applications

Sources: [README.md:416](), [internal/diff/diff.go:132-230]()

### Diagnostics Tool

The `diagnosticsTool` retrieves Language Server Protocol diagnostics for files.

#### Core Structure

The `diagnosticsTool` queries LSP clients for diagnostic information (errors, warnings, hints) about specified files. It accepts an optional `file_path` parameter - if omitted, it returns diagnostics for all files with active LSP sessions.

#### Key Features

- **LSP Integration**: Queries `map[string]*lsp.Client` for diagnostic information
- **Multi-language Support**: Works with any configured LSP server (gopls, typescript-language-server, etc.)
- **Diagnostic Types**: Returns errors, warnings, information, and hint-level diagnostics
- **Position Information**: Includes line numbers, column numbers, and ranges for each diagnostic
- **Severity Levels**: Categorizes diagnostics by severity (error, warning, info, hint)
- **Bulk Retrieval**: Can retrieve diagnostics for all tracked files when no file path specified

Sources: [README.md:417](), [internal/llm/tools/edit.go:166-170]()

## Integration Architecture

### Permission System Integration

**Figure: Permission Request Flow for File Operations**

```mermaid
graph TB
    subgraph "File Modifying Tools"
        EditTool["editTool<br/>createNewFile/deleteContent/replaceContent"]
        WriteTool["writeTool<br/>Run()"]
        PatchTool["patchTool<br/>applyPatch()"]
    end
    
    subgraph "Permission Flow"
        PermReq["permission.CreatePermissionRequest<br/>struct creation"]
        PermSvcReq["permission.Service.Request()<br/>bool return"]
        PermDialog["Permission Dialog (TUI)<br/>internal/tui/dialog/permission.go"]
        PermResponse["bool response<br/>true=approved, false=denied"]
        PermDenied["permission.ErrorPermissionDenied<br/>returned to LLM"]
    end
    
    subgraph "Permission Request Fields"
        SessionID["SessionID string<br/>from context"]
        Path["Path string<br/>file or parent dir"]
        ToolName["ToolName string<br/>EditToolName/WriteToolName"]
        Action["Action string<br/>'write'"]
        Description["Description string<br/>Human-readable action"]
        Params["Params interface{}<br/>EditPermissionsParams/WritePermissionsParams"]
    end
    
    subgraph "Permission Params"
        FilePath["FilePath string"]
        Diff["Diff string<br/>from diff.GenerateDiff()"]
    end
    
    EditTool --> PermReq
    WriteTool --> PermReq
    PatchTool --> PermReq
    
    PermReq --> SessionID
    PermReq --> Path
    PermReq --> ToolName
    PermReq --> Action
    PermReq --> Description
    PermReq --> Params
    
    Params --> FilePath
    Params --> Diff
    
    PermReq --> PermSvcReq
    PermSvcReq --> PermDialog
    PermDialog --> PermResponse
    
    PermResponse -->|false| PermDenied
    PermResponse -->|true| EditTool
    PermResponse -->|true| WriteTool
    PermResponse -->|true| PatchTool
```

The permission system integration follows these steps:

1. **Context Extraction**: Tool extracts `sessionID` and `messageID` from `context.Context` via `GetContextValues(ctx)`
2. **Diff Generation**: For write operations, calls `diff.GenerateDiff(oldContent, newContent, filePath)` to create a unified diff
3. **Path Scoping**: Determines permission path - uses working directory if file is within it, otherwise uses parent directory
4. **Request Creation**: Constructs `permission.CreatePermissionRequest` with all metadata
5. **Service Invocation**: Calls `permissions.Request()` which blocks until user responds
6. **Response Handling**: Returns `permission.ErrorPermissionDenied` if denied, continues with operation if approved

Sources: [internal/llm/tools/edit.go:189-219](), [internal/llm/tools/write.go:153-184](), [internal/diff/diff.go:849-873]()

### File History Integration

**Figure: File History Tracking Flow**

```mermaid
graph TB
    subgraph "Tool Operations"
        EditCreate["editTool.createNewFile()"]
        EditReplace["editTool.replaceContent()"]
        WriteRun["writeTool.Run()"]
    end
    
    subgraph "History Service Methods"
        GetByPath["history.Service.GetByPathAndSession()<br/>Returns existing file record"]
        Create["history.Service.Create()<br/>Creates new file record"]
        CreateVer["history.Service.CreateVersion()<br/>Adds version snapshot"]
    end
    
    subgraph "History Detection Logic"
        CheckExists["Check if file in history"]
        CompareContent["Compare file.Content != oldContent"]
        IntermediateVer["Create intermediate version<br/>(manual edit detected)"]
        FinalVer["Create final version"]
    end
    
    subgraph "Database Storage"
        FilesTable["files table<br/>id/session_id/file_path/content"]
        VersionsTable["file_versions table<br/>id/file_id/content/created_at"]
    end
    
    EditCreate --> GetByPath
    EditReplace --> GetByPath
    WriteRun --> GetByPath
    
    GetByPath -->|not found| Create
    GetByPath -->|found| CompareContent
    
    Create --> CreateVer
    CompareContent -->|different| IntermediateVer
    CompareContent -->|same| FinalVer
    IntermediateVer --> FinalVer
    
    Create --> FilesTable
    CreateVer --> VersionsTable
```

All file modification tools integrate with the `history.Service` to track changes:

- **File Creation**: Calls `files.Create(ctx, sessionID, filePath, initialContent)` to create new file history entries
- **Version Tracking**: Calls `files.CreateVersion(ctx, sessionID, filePath, content)` to record each modification
- **Content Comparison**: Compares `file.Content` with current file content to detect manual changes between tool invocations
- **Intermediate Versions**: If `file.Content != oldContent`, creates an intermediate version before the new version to preserve manual edits
- **Session Association**: Links file changes to specific user sessions via `sessionID` parameter
- **Error Tolerance**: Logs errors via `logging.Debug()` but doesn't fail operations if history recording fails

Sources: [internal/llm/tools/edit.go:227-238](), [internal/llm/tools/edit.go:338-357](), [internal/llm/tools/edit.go:457-477](), [internal/llm/tools/write.go:191-211]()

### LSP Integration

**Figure: LSP Integration in File Tools**

```mermaid
graph TB
    subgraph "File Tools with LSP"
        EditTool["editTool.Run()"]
        WriteTool["writeTool.Run()"]
        ViewTool["viewTool.Run()"]
        DiagTool["diagnosticsTool.Run()"]
    end
    
    subgraph "LSP Helper Functions"
        WaitForDiag["waitForLspDiagnostics()<br/>time.Sleep(100ms)"]
        GetDiag["getDiagnostics()<br/>Formats diagnostic output"]
        RecordRead["recordFileRead()<br/>Updates lastReadTimes map"]
    end
    
    subgraph "LSP Client Map"
        LSPClients["lspClients map[string]*lsp.Client<br/>Keyed by language (go, typescript)"]
        LSPClient["lsp.Client<br/>GetDiagnostics()/DidOpen()/DidChange()"]
    end
    
    subgraph "LSP Notifications"
        DidOpen["DidOpen notification<br/>Sent when file opened"]
        DidChange["DidChange notification<br/>Sent after modifications"]
        DidSave["DidSave notification<br/>Sent after save"]
    end
    
    EditTool --> WaitForDiag
    WriteTool --> WaitForDiag
    WaitForDiag --> GetDiag
    
    ViewTool --> RecordRead
    ViewTool --> DidOpen
    
    EditTool --> DidChange
    WriteTool --> DidChange
    
    GetDiag --> LSPClients
    LSPClients --> LSPClient
    LSPClient --> DidOpen
    LSPClient --> DidChange
    LSPClient --> DidSave
    
    DiagTool --> LSPClients
```

File system tools integrate with Language Server Protocol clients to provide enhanced development features:

- **File Open Notifications**: `viewTool` calls `recordFileRead()` and sends `DidOpen` notifications to LSP servers when files are viewed
- **File Change Notifications**: `editTool` and `writeTool` send `DidChange` notifications after modifications
- **Diagnostic Retrieval**: Tools call `getDiagnostics(filePath, lspClients)` to fetch and format compiler/linter diagnostics
- **Asynchronous Updates**: `waitForLspDiagnostics()` adds a 100ms sleep to allow LSP servers to process changes before retrieving diagnostics
- **Language Detection**: LSP clients are selected from `lspClients` map based on file extension
- **Diagnostic Formatting**: `getDiagnostics()` formats diagnostic output with file paths, line numbers, severity, and messages
- **Result Integration**: Diagnostic output is appended to tool responses wrapped in `<diagnostics>` tags

Sources: [internal/llm/tools/edit.go:166-170](), [internal/llm/tools/write.go:215-220](), [internal/llm/tools/view.go:177-188]()

## Security and Permissions

### Permission Model

File system tools implement a comprehensive permission model:

1. **Path-based Permissions**: Requests are scoped to specific directories via the `Path` field in `permission.CreatePermissionRequest`
2. **Action-based Control**: Different actions (read, write) have separate permissions tracked by the `Action` field
3. **Diff Preview**: Shows exactly what changes will be made via `diff.GenerateDiff()` before execution
4. **Session Tracking**: Associates permissions with specific user sessions via `SessionID` field
5. **Tool Identification**: Each tool identified by unique name (`EditToolName`, `WriteToolName`, etc.)
6. **Working Directory Scoping**: If file is within `config.WorkingDirectory()`, permission is scoped to entire working directory

### Safety Mechanisms

**Figure: Edit Tool Safety Checks**

```mermaid
graph TB
    subgraph "Pre-execution Checks"
        PathAbs["Check filepath.IsAbs()<br/>Convert relative to absolute"]
        FileExists["Check os.Stat()<br/>Verify file exists"]
        LastRead["Check getLastReadTime()<br/>Verify file was read"]
        ModTime["Compare fileInfo.ModTime()<br/>Against lastReadTime"]
    end
    
    subgraph "Edit-specific Checks"
        UniqueMatch["Check strings.Index() == strings.LastIndex()<br/>Ensure old_string appears once"]
        ContentMatch["Check strings.Index() != -1<br/>Verify old_string exists"]
    end
    
    subgraph "Safety Errors"
        NotReadErr["Error: must read file before editing"]
        ModifiedErr["Error: file modified since last read"]
        NotFoundErr["Error: old_string not found"]
        MultipleErr["Error: old_string appears multiple times"]
    end
    
    PathAbs --> FileExists
    FileExists --> LastRead
    LastRead -->|zero time| NotReadErr
    LastRead --> ModTime
    ModTime -->|after lastRead| ModifiedErr
    
    ModTime --> ContentMatch
    ContentMatch -->|not found| NotFoundErr
    ContentMatch --> UniqueMatch
    UniqueMatch -->|multiple| MultipleErr
```

The file system tools implement multiple safety mechanisms:

- **File Modification Checks**: Validates files haven't been modified since last read by comparing `fileInfo.ModTime()` against `getLastReadTime(filePath)` stored in `lastReadTimes` map
- **Read-before-write Enforcement**: `editTool` and `writeTool` require files to have been read via `viewTool` before modification
- **Unique Match Validation**: `editTool` uses `strings.Index()` and `strings.LastIndex()` to ensure `old_string` appears exactly once in file content
- **Parent Directory Creation**: Tools call `os.MkdirAll(dir, 0o755)` to safely create necessary directory structure
- **Absolute Path Requirement**: Tools check `filepath.IsAbs()` and convert relative paths using `config.WorkingDirectory()`
- **Directory vs File Validation**: Checks `fileInfo.IsDir()` to prevent operations on directories
- **Permission Denial Handling**: Returns `permission.ErrorPermissionDenied` which propagates to LLM as tool error
- **Error Recovery**: All file system errors wrapped with context using `fmt.Errorf()` for debugging

Sources: [internal/llm/tools/edit.go:266-277](), [internal/llm/tools/edit.go:385-396](), [internal/llm/tools/edit.go:405-413](), [internal/llm/tools/write.go:119-131]()

## Usage Patterns

### Common Tool Combinations

1. **Code Exploration**: `glob` → `view` → `grep` → `edit`
2. **File Creation**: `view` (check location) → `write` (create file)
3. **Bulk Modifications**: `grep` (find targets) → `edit` (modify each)
4. **Project Analysis**: `glob` (find files) → `grep` (search content) → `view` (examine details)

### Best Practices

- Always use `view` before `edit` or `write` to understand file context
- Use `glob` to discover files before searching with `grep`
- Provide sufficient context in `edit` operations for unique matching
- Leverage LSP diagnostics to verify code correctness after modifications

Sources: [internal/llm/tools/edit.go:45-91](), [internal/llm/tools/write.go:44-72](), [internal/llm/tools/view.go:38-68]()

---

# Page: Shell and Network Tools

# System Integration Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/config/config.go](internal/config/config.go)

</details>



This document covers the system integration tools available to LLM agents in OpenCode, focusing on tools that interact with the operating system, execute shell commands, and fetch external resources. These tools provide agents with capabilities to run system commands, make HTTP requests, and integrate with external services while maintaining proper security controls.

For information about file manipulation tools, see [File System Tools](#6.1). For information about Model Context Protocol (MCP) and other external tool integrations, see [MCP and External Tools](#6.3).

## Bash Tool

The `BashTool` provides LLM agents with the ability to execute shell commands in a persistent shell session. This tool is implemented in the `bashTool` struct and offers comprehensive command execution capabilities with built-in security measures.

### Bash Tool Architecture

```mermaid
graph TB
    subgraph "bashTool Implementation"
        bashTool["bashTool struct"]
        BashParams["BashParams struct"]
        BashPermissionsParams["BashPermissionsParams struct"]
        BashResponseMetadata["BashResponseMetadata struct"]
    end
    
    subgraph "Security Layer"
        permissionService["permission.Service"]
        bannedCommands["bannedCommands []string"]
        safeReadOnlyCommands["safeReadOnlyCommands []string"]
    end
    
    subgraph "Shell Management"
        GetPersistentShell["shell.GetPersistentShell()"]
        PersistentShell["PersistentShell struct"]
        Exec["PersistentShell.Exec()"]
    end
    
    subgraph "Tool Interface"
        BaseTool["BaseTool interface"]
        ToolInfo["ToolInfo struct"]
        ToolResponse["ToolResponse struct"]
    end
    
    bashTool --> BashParams
    bashTool --> permissionService
    bashTool --> GetPersistentShell
    bashTool --> BaseTool
    
    BashParams --> BashPermissionsParams
    bashTool --> bannedCommands
    bashTool --> safeReadOnlyCommands
    
    GetPersistentShell --> PersistentShell
    PersistentShell --> Exec
    BaseTool --> ToolInfo
    BaseTool --> ToolResponse
    
    bashTool --> BashResponseMetadata
```

Sources: [internal/llm/tools/bash.go:1-348](), [internal/llm/tools/shell/shell.go:1-328]()

### Command Security and Validation

The bash tool implements a multi-layered security approach:

| Security Layer | Description | Implementation |
|---|---|---|
| Banned Commands | Commands that are completely prohibited | `bannedCommands` slice [internal/llm/tools/bash.go:41-45]() |
| Safe Read-Only Commands | Commands that bypass permission checks | `safeReadOnlyCommands` slice [internal/llm/tools/bash.go:47-55]() |
| Permission System | Runtime permission validation | `permission.Service.Request()` [internal/llm/tools/bash.go:270-284]() |
| Output Truncation | Limits output size to prevent resource exhaustion | `MaxOutputLength` constant [internal/llm/tools/bash.go:38]() |

The banned commands include network tools like `curl`, `wget`, and browser commands to prevent unauthorized network access. Safe read-only commands include basic system utilities like `ls`, `pwd`, `git status`, and `go version` that can execute without explicit permission.

Sources: [internal/llm/tools/bash.go:41-55](), [internal/llm/tools/bash.go:246-285]()

### Persistent Shell Implementation

The bash tool maintains a persistent shell session using the `PersistentShell` struct from the `shell` package, which provides stateful command execution with proper session management.

### PersistentShell Architecture

```mermaid
graph TB
    subgraph "PersistentShell Structure"
        PersistentShell["PersistentShell struct"]
        cmd["cmd *exec.Cmd"]
        stdin["stdin *os.File"]
        isAlive["isAlive bool"]
        cwd["cwd string"]
        commandQueue["commandQueue chan *commandExecution"]
        mu["mu sync.Mutex"]
    end
    
    subgraph "Command Execution System"
        commandExecution["commandExecution struct"]
        commandResult["commandResult struct"]
        processCommands["processCommands() goroutine"]
        execCommand["execCommand()"]
    end
    
    subgraph "Shell Configuration"
        configGet["config.Get()"]
        shellPath["cfg.Shell.Path"]
        shellArgs["cfg.Shell.Args"]
        newPersistentShell["newPersistentShell()"]
    end
    
    subgraph "Process Management"
        killChildren["killChildren()"]
        pgrep["pgrep -P command"]
        SIGTERM["SIGTERM signal"]
    end
    
    PersistentShell --> cmd
    PersistentShell --> stdin
    PersistentShell --> isAlive
    PersistentShell --> cwd
    PersistentShell --> commandQueue
    PersistentShell --> mu
    
    commandQueue --> commandExecution
    commandExecution --> commandResult
    commandQueue --> processCommands
    processCommands --> execCommand
    
    newPersistentShell --> configGet
    configGet --> shellPath
    configGet --> shellArgs
    
    execCommand --> killChildren
    killChildren --> pgrep
    killChildren --> SIGTERM
```

The `PersistentShell` ensures:

- **State Persistence**: Environment variables, current directory, and shell state persist between commands
- **Asynchronous Execution**: Commands execute through a queued system with goroutines
- **Process Management**: Child processes are tracked and can be terminated on timeout
- **Shell Configuration**: Configurable shell path and arguments through the config system

Sources: [internal/llm/tools/shell/shell.go:18-130](), [internal/llm/tools/shell/shell.go:271-302]()

### Command Execution Flow

```mermaid
graph TB
    subgraph "Command Validation"
        ValidateCommand["Validate Command Security"]
        CheckBannedCommands["Check bannedCommands"]
        CheckSafeCommands["Check safeReadOnlyCommands"]
        CheckPermissions["Check Permissions"]
    end
    
    subgraph "Shell Execution"
        GetPersistentShell["shell.GetPersistentShell()"]
        commandQueue["commandQueue <- &commandExecution"]
        execCommand["execCommand()"]
        TempFiles["Create temp files for stdout/stderr/status"]
    end
    
    subgraph "Process Management"
        ShellCommand["Execute shell command"]
        MonitorTimeout["Monitor timeout & cancellation"]
        killChildren["killChildren() if interrupted"]
        ReadResults["Read output files"]
    end
    
    subgraph "Response Processing"
        truncateOutput["truncateOutput()"]
        BashResponseMetadata["BashResponseMetadata"]
        WithResponseMetadata["WithResponseMetadata()"]
    end
    
    ValidateCommand --> CheckBannedCommands
    CheckBannedCommands --> CheckSafeCommands
    CheckSafeCommands --> CheckPermissions
    CheckPermissions --> GetPersistentShell
    
    GetPersistentShell --> commandQueue
    commandQueue --> execCommand
    execCommand --> TempFiles
    
    TempFiles --> ShellCommand
    ShellCommand --> MonitorTimeout
    MonitorTimeout --> killChildren
    MonitorTimeout --> ReadResults
    
    ReadResults --> truncateOutput
    truncateOutput --> BashResponseMetadata
    BashResponseMetadata --> WithResponseMetadata
```

Sources: [internal/llm/tools/bash.go:287-327](), [internal/llm/tools/shell/shell.go:132-244]()

### Shell Command Execution Implementation

The `PersistentShell.execCommand()` method uses a sophisticated approach to handle command execution:

1. **Temporary File System**: Creates unique temporary files for stdout, stderr, exit status, and working directory tracking [internal/llm/tools/shell/shell.go:151-156]()

2. **Shell Script Generation**: Constructs a shell script that redirects outputs and captures the exit code [internal/llm/tools/shell/shell.go:164-175]()

3. **Concurrent Monitoring**: Uses goroutines to monitor for context cancellation and timeout while polling for completion [internal/llm/tools/shell/shell.go:190-217]()

4. **Process Cleanup**: Terminates child processes using `pgrep` and `SIGTERM` when commands are interrupted [internal/llm/tools/shell/shell.go:246-269]()

Sources: [internal/llm/tools/shell/shell.go:139-244](), [internal/llm/tools/shell/shell.go:246-269]()

### Special Handling for Git Operations

The bash tool includes extensive built-in guidance for git operations, particularly for creating commits and pull requests. The tool description contains detailed workflows for:

- **Git Commits**: Multi-step process including status checks, diff analysis, and commit message generation [internal/llm/tools/bash.go:97-152]()
- **Pull Requests**: Integration with GitHub CLI (`gh` command) for PR creation [internal/llm/tools/bash.go:153-202]()

Sources: [internal/llm/tools/bash.go:97-202]()

## Fetch Tool

The `fetchTool` enables agents to retrieve content from HTTP/HTTPS URLs with support for multiple output formats. This tool is designed for accessing external documentation, APIs, and web content.

### Fetch Tool Architecture

```mermaid
graph TB
    subgraph "fetchTool Implementation"
        fetchTool["fetchTool struct"]
        httpClient["http.Client"]
        FetchParams["FetchParams struct"]
        FetchPermissionsParams["FetchPermissionsParams struct"]
    end
    
    subgraph "Content Processing"
        extractTextFromHTML["extractTextFromHTML()"]
        convertHTMLToMarkdown["convertHTMLToMarkdown()"]
        mdNewConverter["md.NewConverter()"]
        goqueryNewDocumentFromReader["goquery.NewDocumentFromReader()"]
    end
    
    subgraph "Security and Validation"
        permissionService["permission.Service"]
        URLValidation["URL Protocol Validation"]
        maxSize["maxSize = 5MB"]
        TimeoutControl["client.Timeout"]
    end
    
    subgraph "HTTP Processing"
        httpNewRequestWithContext["http.NewRequestWithContext()"]
        clientDo["client.Do()"]
        ioLimitReader["io.LimitReader()"]
        UserAgent["User-Agent: opencode/1.0"]
    end
    
    fetchTool --> httpClient
    fetchTool --> FetchParams
    fetchTool --> permissionService
    
    FetchParams --> FetchPermissionsParams
    
    fetchTool --> extractTextFromHTML
    fetchTool --> convertHTMLToMarkdown
    
    extractTextFromHTML --> goqueryNewDocumentFromReader
    convertHTMLToMarkdown --> mdNewConverter
    
    fetchTool --> URLValidation
    fetchTool --> maxSize
    fetchTool --> TimeoutControl
    
    fetchTool --> httpNewRequestWithContext
    httpNewRequestWithContext --> UserAgent
    httpNewRequestWithContext --> clientDo
    clientDo --> ioLimitReader
```

Sources: [internal/llm/tools/fetch.go:1-228]()

### Content Format Support

The fetch tool supports three output formats:

| Format | Use Case | Processing |
|---|---|---|
| `text` | Plain text extraction from HTML | Uses `goquery` to extract text content [internal/llm/tools/fetch.go:178-184]() |
| `markdown` | Formatted content rendering | Converts HTML to Markdown using `html-to-markdown` [internal/llm/tools/fetch.go:188-196]() |
| `html` | Raw HTML structure | Returns content as-is [internal/llm/tools/fetch.go:198-199]() |

### Security Controls

The fetch tool implements several security measures:

- **Protocol Restriction**: Only HTTP/HTTPS URLs are allowed [internal/llm/tools/fetch.go:115-117]()
- **Size Limiting**: Responses are limited to 5MB [internal/llm/tools/fetch.go:167-168]()
- **Timeout Control**: Configurable timeouts with a 2-minute maximum [internal/llm/tools/fetch.go:140-148]()
- **Permission Integration**: Requires explicit permission for each fetch operation [internal/llm/tools/fetch.go:124-137]()

Sources: [internal/llm/tools/fetch.go:115-148](), [internal/llm/tools/fetch.go:167-168]()

## Permission System Integration

Both system integration tools rely heavily on the permission system to control access and ensure security. The permission system provides a unified approach to access control across all tools.

### Permission Request Flow

```mermaid
graph TB
    subgraph "Permission Request Process"
        ToolExecution["Tool Execution Request"]
        GetContextValues["GetContextValues(ctx)"]
        CreatePermissionRequest["CreatePermissionRequest struct"]
        permissionServiceRequest["permissionService.Request()"]
    end
    
    subgraph "Permission Validation"
        sessionID["sessionID string"]
        messageID["messageID string"] 
        autoApproveSessions["autoApproveSessions []string"]
        sessionPermissions["sessionPermissions []PermissionRequest"]
        UserApproval["User Approval Dialog"]
    end
    
    subgraph "Permission Storage"
        permissionRequest["PermissionRequest struct"]
        pendingRequests["pendingRequests sync.Map"]
        pubsubBroker["pubsub.Broker[PermissionRequest]"]
        respCh["respCh chan bool"]
    end
    
    subgraph "Permission Service Methods"
        Grant["Grant()"]
        GrantPersistant["GrantPersistant()"]
        Deny["Deny()"]
        AutoApproveSession["AutoApproveSession()"]
    end
    
    ToolExecution --> GetContextValues
    GetContextValues --> sessionID
    GetContextValues --> messageID
    
    sessionID --> CreatePermissionRequest
    messageID --> CreatePermissionRequest
    CreatePermissionRequest --> permissionServiceRequest
    
    permissionServiceRequest --> autoApproveSessions
    permissionServiceRequest --> sessionPermissions
    permissionServiceRequest --> UserApproval
    
    UserApproval --> permissionRequest
    permissionRequest --> pendingRequests
    permissionServiceRequest --> pubsubBroker
    pendingRequests --> respCh
    
    Grant --> respCh
    GrantPersistant --> respCh
    Deny --> respCh
```

Sources: [internal/permission/permission.go:74-108](), [internal/llm/tools/bash.go:265-284](), [internal/llm/tools/fetch.go:119-137]()

### Permission Request Structure

The `CreatePermissionRequest` struct standardizes permission requests across all tools:

```go
type CreatePermissionRequest struct {
    SessionID   string `json:"session_id"`
    ToolName    string `json:"tool_name"` 
    Description string `json:"description"`
    Action      string `json:"action"`
    Params      any    `json:"params"`
    Path        string `json:"path"`
}
```

Each tool creates specific parameter structures for permission tracking:
- `BashPermissionsParams` for bash commands [internal/llm/tools/bash.go:20-23]()
- `FetchPermissionsParams` for HTTP requests [internal/llm/tools/fetch.go:24-28]()

Sources: [internal/permission/permission.go:16-23](), [internal/llm/tools/bash.go:20-23](), [internal/llm/tools/fetch.go:24-28]()

## Tool Interface Implementation

All system integration tools implement the `BaseTool` interface, providing a consistent API for the agent system.

### Common Tool Implementation Pattern

```mermaid
graph TB
    subgraph "BaseTool Interface"
        Info["Info() ToolInfo"]
        Run["Run(ctx, call) (ToolResponse, error)"]
    end
    
    subgraph "Tool Implementation Pattern"
        jsonUnmarshal["json.Unmarshal(call.Input, &params)"]
        ParameterValidation["Validate Input Parameters"]
        PermissionCheck["Permission System Check"]
        CoreExecution["Execute Core Functionality"]
        ResponseGeneration["Generate ToolResponse"]
    end
    
    subgraph "Common Utilities"
        GetContextValues["tools.GetContextValues(ctx)"]
        NewTextResponse["tools.NewTextResponse()"]
        NewTextErrorResponse["tools.NewTextErrorResponse()"]
        WithResponseMetadata["tools.WithResponseMetadata()"]
    end
    
    subgraph "Tool Registration"
        ToolInfo["ToolInfo struct"]
        toolsName["Name string"]
        toolsDescription["Description string"]
        toolsParameters["Parameters map[string]any"]
        toolsRequired["Required []string"]
    end
    
    Info --> ToolInfo
    Run --> jsonUnmarshal
    jsonUnmarshal --> ParameterValidation
    ParameterValidation --> PermissionCheck
    PermissionCheck --> CoreExecution
    CoreExecution --> ResponseGeneration
    
    jsonUnmarshal --> GetContextValues
    ResponseGeneration --> NewTextResponse
    ResponseGeneration --> NewTextErrorResponse
    ResponseGeneration --> WithResponseMetadata
    
    ToolInfo --> toolsName
    ToolInfo --> toolsDescription
    ToolInfo --> toolsParameters
    ToolInfo --> toolsRequired
```

Sources: [internal/llm/tools/bash.go:206-327](), [internal/llm/tools/fetch.go:68-204]()

### Tool Registration and Discovery

System integration tools are registered through the agent system and made available to LLM providers. The `ToolInfo` structure provides metadata for tool discovery:

- **Name**: Unique identifier for the tool
- **Description**: Comprehensive usage documentation
- **Parameters**: JSON schema for input validation
- **Required**: List of mandatory parameters

Sources: [internal/llm/tools/bash.go:212-228](), [internal/llm/tools/fetch.go:77-98]()

---

# Page: MCP and External Tools

# MCP and External Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/root.go](cmd/root.go)
- [internal/app/app.go](internal/app/app.go)
- [internal/config/config.go](internal/config/config.go)

</details>



## Purpose and Scope

This document describes the Model Context Protocol (MCP) integration in OpenCode, which enables the AI assistant to connect to external tools and services through a standardized protocol. MCP extends OpenCode's capabilities beyond built-in tools by allowing communication with external server processes.

For information about built-in file system tools (edit, write, view, etc.), see [File System Tools](#6.1). For shell execution and network requests, see [Shell and Network Tools](#6.2). For the overall tool system architecture, see [Tool System](#6).

---

## MCP Protocol Overview

The Model Context Protocol (MCP) provides a standardized interface for AI assistants to interact with external tools and services. In OpenCode, MCP enables the agent to:

- Discover tools from external MCP servers
- Execute tool operations through standardized communication channels
- Extend functionality without modifying core code
- Integrate with third-party services and custom tool implementations

OpenCode supports two MCP communication protocols:
- **stdio**: Communication via standard input/output with subprocess
- **SSE**: Communication via Server-Sent Events over HTTP

**Sources:** [README.md:529-541](), [internal/config/config.go:18-35]()

---

## MCP Configuration

### MCPServer Configuration Structure

MCP servers are configured in the `mcpServers` section of the configuration file. Each server has a unique name (map key) and configuration properties:

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `type` | `MCPType` | Communication protocol: `stdio` or `sse` | No (defaults to `stdio`) |
| `command` | `string` | Executable path for stdio servers | For stdio |
| `args` | `[]string` | Command-line arguments | No |
| `env` | `[]string` | Environment variables | No |
| `url` | `string` | Endpoint URL for SSE servers | For SSE |
| `headers` | `map[string]string` | HTTP headers for SSE servers | No |

**Sources:** [internal/config/config.go:28-35]()

### Configuration Example

```json
{
  "mcpServers": {
    "filesystem": {
      "type": "stdio",
      "command": "/usr/local/bin/mcp-filesystem",
      "args": ["--root", "/workspace"],
      "env": ["MCP_LOG_LEVEL=info"]
    },
    "web-search": {
      "type": "sse",
      "url": "https://api.example.com/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_TOKEN",
        "X-API-Version": "1.0"
      }
    }
  }
}
```

**Sources:** [README.md:546-564](), [internal/config/config.go:466-471]()

---

## MCP Server Types

### MCPType Enum

```mermaid
classDiagram
    class MCPType {
        <<enumeration>>
        MCPStdio
        MCPSse
    }
    
    class MCPServer {
        +Command string
        +Env []string
        +Args []string
        +Type MCPType
        +URL string
        +Headers map[string]string
    }
    
    MCPServer --> MCPType : uses
```

**Diagram: MCPType enumeration and MCPServer structure**

The `MCPType` constant defines the communication protocol:
- `MCPStdio` = `"stdio"` - Process-based communication
- `MCPSse` = `"sse"` - HTTP Server-Sent Events

**Sources:** [internal/config/config.go:18-35]()

### Default Type Application

When the `type` field is omitted from configuration, it defaults to `stdio`:

```go
// Set default MCP type if not specified
for k, v := range cfg.MCPServers {
    if v.Type == "" {
        v.Type = MCPStdio
        cfg.MCPServers[k] = v
    }
}
```

**Sources:** [internal/config/config.go:466-471]()

---

## MCP Initialization Process

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Main as "cmd/root.go"
    participant App as "app.App"
    participant Agent as "agent.GetMcpTools"
    participant MCP as "MCP Servers"
    participant Perm as "Permissions Service"
    
    Main->>App: New(ctx, conn)
    Main->>Main: initMCPTools(ctx, app)
    
    Note over Main: Goroutine starts
    Main->>Agent: GetMcpTools(ctx, permissions)
    
    loop "For each MCP server"
        Agent->>MCP: Connect to server
        MCP-->>Agent: Tool definitions
        Agent->>Agent: Register tools
    end
    
    Agent->>Perm: Register with permissions
    Agent-->>Main: Initialization complete
    
    Note over Main: Ready for agent use
```

**Diagram: MCP initialization sequence during application startup**

**Sources:** [cmd/root.go:195-207](), [internal/app/app.go:42-80]()

### Initialization Function

The `initMCPTools` function runs in a background goroutine during application startup:

```go
func initMCPTools(ctx context.Context, app *app.App) {
    go func() {
        defer logging.RecoverPanic("MCP-goroutine", nil)
        
        // Create a context with timeout for the initial MCP tools fetch
        ctxWithTimeout, cancel := context.WithTimeout(ctx, 30*time.Second)
        defer cancel()
        
        // Set this up once with proper error handling
        agent.GetMcpTools(ctxWithTimeout, app.Permissions)
        logging.Info("MCP message handling goroutine exiting")
    }()
}
```

Key characteristics:
- Runs asynchronously to avoid blocking application startup
- 30-second timeout for tool discovery
- Panic recovery to prevent crashes
- Initialized early for both interactive and non-interactive modes

**Sources:** [cmd/root.go:195-207](), [cmd/root.go:108-109]()

---

## Tool Discovery Process

### Discovery Flow

```mermaid
graph TB
    Start["Application Startup"] --> InitMCP["initMCPTools() called"]
    InitMCP --> Timeout["Create 30s timeout context"]
    Timeout --> GetTools["agent.GetMcpTools(ctx, permissions)"]
    
    GetTools --> LoadConfig["Load mcpServers from config"]
    LoadConfig --> Loop["For each MCP server"]
    
    Loop --> CheckType{"Server Type?"}
    CheckType -->|stdio| StartProc["Start subprocess"]
    CheckType -->|sse| ConnectHTTP["Connect to HTTP endpoint"]
    
    StartProc --> Handshake1["Protocol handshake"]
    ConnectHTTP --> Handshake2["Protocol handshake"]
    
    Handshake1 --> ListTools["Request tool list"]
    Handshake2 --> ListTools
    
    ListTools --> ParseTools["Parse tool definitions"]
    ParseTools --> RegisterTools["Register tools with agent"]
    
    RegisterTools --> CheckMore{"More servers?"}
    CheckMore -->|Yes| Loop
    CheckMore -->|No| Complete["Discovery complete"]
    
    Complete --> Ready["MCP tools available to agent"]
```

**Diagram: MCP tool discovery process flow**

**Sources:** [cmd/root.go:195-207](), [internal/config/config.go:87-96]()

---

## Communication Protocols

### Stdio Protocol

The stdio protocol communicates with MCP servers by spawning a subprocess and using standard input/output streams for message exchange.

**Configuration fields for stdio:**
- `command`: Path to the executable
- `args`: Command-line arguments array
- `env`: Environment variables array

**Communication characteristics:**
- Synchronous request/response model
- JSON-formatted messages over stdin/stdout
- Process lifecycle managed by OpenCode
- Isolated process per MCP server

**Example stdio server configuration:**

| Field | Value |
|-------|-------|
| `type` | `"stdio"` |
| `command` | `"npx"` |
| `args` | `["-y", "@modelcontextprotocol/server-filesystem", "/workspace"]` |
| `env` | `["NODE_ENV=production"]` |

**Sources:** [README.md:546-555](), [internal/config/config.go:28-35]()

### SSE Protocol

The SSE (Server-Sent Events) protocol communicates with MCP servers over HTTP using server-sent events for streaming responses.

**Configuration fields for SSE:**
- `url`: HTTP endpoint URL
- `headers`: Optional HTTP headers map

**Communication characteristics:**
- HTTP-based communication
- Server-sent events for streaming responses
- Stateless or session-based depending on server implementation
- Custom headers support for authentication

**Example SSE server configuration:**

| Field | Value |
|-------|-------|
| `type` | `"sse"` |
| `url` | `"https://api.example.com/mcp"` |
| `headers` | `{"Authorization": "Bearer token"}` |

**Sources:** [README.md:555-563](), [internal/config/config.go:28-35]()

---

## Integration with Tool System

### Tool Registration Architecture

```mermaid
graph TB
    subgraph "MCP Layer"
        MCPServers["MCP Servers<br/>(Configured)"]
        GetMcpTools["agent.GetMcpTools()"]
        MCPTools["MCP Tool Instances"]
    end
    
    subgraph "Agent Layer"
        ToolRegistry["Tool Registry"]
        AgentService["agent.Service"]
    end
    
    subgraph "Execution Layer"
        PermService["permission.Service"]
        Execute["Tool Execute()"]
    end
    
    MCPServers --> GetMcpTools
    GetMcpTools --> MCPTools
    MCPTools --> ToolRegistry
    ToolRegistry --> AgentService
    
    AgentService --> Execute
    Execute --> PermService
    PermService --> MCPTools
    MCPTools -.->|"RPC call"| MCPServers
```

**Diagram: MCP tool integration with agent tool system**

MCP tools are registered alongside built-in tools (edit, write, bash, etc.) and follow the same execution pattern:
1. Agent selects tool based on LLM decision
2. Permission system validates operation
3. Tool executes via appropriate MCP protocol
4. Result returned to agent

**Sources:** [cmd/root.go:195-207](), [internal/app/app.go:63-74]()

### Agent Tool Integration

When creating the coder agent, MCP tools are included in the tool set:

```go
app.CoderAgent, err = agent.NewAgent(
    config.AgentCoder,
    app.Sessions,
    app.Messages,
    agent.CoderAgentTools(
        app.Permissions,
        app.Sessions,
        app.Messages,
        app.History,
        app.LSPClients,
    ), // This includes MCP tools
)
```

The `CoderAgentTools` function returns all available tools, including those discovered from MCP servers.

**Sources:** [internal/app/app.go:63-74]()

---

## Permission System Integration

### Permission Flow for MCP Tools

```mermaid
sequenceDiagram
    participant Agent as "CoderAgent"
    participant LLM as "LLM Provider"
    participant Tool as "MCP Tool"
    participant Perm as "Permission Service"
    participant User as "User/TUI"
    participant MCP as "MCP Server"
    
    Agent->>LLM: Request with tools
    LLM-->>Agent: Tool call decision
    
    Agent->>Tool: Execute(params)
    Tool->>Perm: RequestPermission()
    
    alt "Interactive Mode"
        Perm->>User: Show permission dialog
        User-->>Perm: Approve/Deny
    else "Non-Interactive Mode"
        Note over Perm: Auto-approve
    end
    
    alt "Approved"
        Perm-->>Tool: Permission granted
        Tool->>MCP: Execute RPC
        MCP-->>Tool: Result
        Tool-->>Agent: ToolResponse
    else "Denied"
        Perm-->>Tool: Permission denied
        Tool-->>Agent: Error response
    end
```

**Diagram: Permission flow for MCP tool execution**

**Sources:** [README.md:540-541](), [internal/app/app.go:129]()

### Auto-Approval in Non-Interactive Mode

In non-interactive mode (when using the `-p` flag), all permissions are automatically approved for the session:

```go
// Automatically approve all permission requests for this non-interactive session
a.Permissions.AutoApproveSession(sess.ID)
```

This ensures that MCP tools can execute without blocking when running OpenCode as a command-line utility.

**Sources:** [internal/app/app.go:129](), [README.md:307]()

---

## Error Handling and Recovery

### Panic Recovery

MCP initialization includes panic recovery to prevent crashes from misbehaving external servers:

```go
defer logging.RecoverPanic("MCP-goroutine", nil)
```

If an MCP server crashes or behaves unexpectedly during initialization:
- Error is logged but doesn't crash OpenCode
- Other MCP servers continue initialization
- Agent operates with available tools only

**Sources:** [cmd/root.go:197]()

### Timeout Protection

Tool discovery has a 30-second timeout to prevent indefinite blocking:

```go
ctxWithTimeout, cancel := context.WithTimeout(ctx, 30*time.Second)
defer cancel()

agent.GetMcpTools(ctxWithTimeout, app.Permissions)
```

If discovery exceeds this timeout:
- Context cancellation propagates to MCP servers
- Partial tool discovery is acceptable
- Application startup continues

**Sources:** [cmd/root.go:200-201]()

---

## Lifecycle Management

### Initialization Timing

```mermaid
graph LR
    AppStart["Application Start"] --> LoadConfig["Load Configuration"]
    LoadConfig --> ConnectDB["Connect Database"]
    ConnectDB --> CreateApp["Create App Instance"]
    
    CreateApp --> InitLSP["Initialize LSP<br/>(background)"]
    CreateApp --> InitMCP["Initialize MCP<br/>(background)"]
    CreateApp --> CreateAgent["Create CoderAgent"]
    
    InitMCP -.->|"registers tools"| CreateAgent
    
    CreateAgent --> CheckMode{"Mode?"}
    CheckMode -->|Interactive| StartTUI["Start TUI"]
    CheckMode -->|Non-Interactive| RunPrompt["Run Prompt"]
```

**Diagram: MCP initialization in application startup sequence**

MCP tools are initialized:
1. **Early in startup**: Before TUI or prompt execution
2. **In parallel**: Alongside LSP client initialization
3. **Before agent use**: Tools registered before first agent invocation
4. **For both modes**: Interactive and non-interactive

**Sources:** [cmd/root.go:108-115](), [internal/app/app.go:42-80]()

### Shutdown

While MCP servers are initialized at startup, the codebase does not show explicit MCP server shutdown logic in the provided files. The subprocess-based stdio servers would be terminated when the parent process exits.

**Sources:** [internal/app/app.go:164-186]()

---

## Configuration Validation

### Default Type Assignment

During configuration validation, missing type specifications default to stdio:

```go
func applyDefaultValues() {
    // Set default MCP type if not specified
    for k, v := range cfg.MCPServers {
        if v.Type == "" {
            v.Type = MCPStdio
            cfg.MCPServers[k] = v
        }
    }
}
```

This ensures backward compatibility when type is not specified in older configurations.

**Sources:** [internal/config/config.go:464-472]()

### Configuration Loading Order

MCP server configuration follows the standard config hierarchy:

1. Environment variables (`OPENCODE_*`)
2. Global config: `~/.opencode.json`
3. XDG config: `$XDG_CONFIG_HOME/opencode/.opencode.json`
4. Local config: `./.opencode.json` (project-specific)

Local project configurations can override global MCP server definitions or add project-specific MCP servers.

**Sources:** [internal/config/config.go:140-149](), [internal/config/config.go:451-461]()

---

## Usage Patterns

### Extending Agent Capabilities

MCP enables extending OpenCode's agent without modifying core code:

1. **Custom file systems**: Integrate with cloud storage, version control, or specialized file systems
2. **External APIs**: Connect to web services, databases, or proprietary systems
3. **Domain-specific tools**: Add industry-specific analysis or generation tools
4. **Development tools**: Integrate with build systems, test runners, or deployment pipelines

### Example Use Cases

| Use Case | MCP Server Type | Example |
|----------|----------------|---------|
| Cloud storage access | stdio | Google Drive, Dropbox MCP server |
| Database queries | sse | SQL database HTTP gateway |
| API integration | sse | REST API proxy server |
| Build system | stdio | Make, Gradle, or custom build tool wrapper |
| Testing framework | stdio | Test runner with result parsing |

**Sources:** [README.md:534-541]()

---

## Summary

MCP integration in OpenCode provides:

- **Extensibility**: Add tools without core modifications
- **Standardization**: Common protocol for external integrations
- **Flexibility**: Support for both subprocess (stdio) and HTTP (SSE) communication
- **Safety**: Permission system controls tool execution
- **Reliability**: Timeout protection and panic recovery
- **Configurability**: Per-project and global MCP server definitions

MCP tools appear to the agent as first-class tools alongside built-in capabilities, enabling seamless integration with external services and custom tool implementations.

**Sources:** [README.md:529-569](), [internal/config/config.go:18-35](), [cmd/root.go:195-207](), [internal/app/app.go:42-80]()

---

# Page: Security and Permissions

# Security and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/llm/tools/edit.go](internal/llm/tools/edit.go)
- [internal/llm/tools/write.go](internal/llm/tools/write.go)
- [internal/tui/tui.go](internal/tui/tui.go)

</details>



## Purpose and Scope

This document details the permission system that controls access to file operations, shell execution, and network requests. The system ensures that AI agents cannot modify files or execute commands without explicit user approval. For information about tool execution mechanics, see [Tool System](#6). For file modification tools specifically, see [File System Tools](#6.1).

The permission system operates across three modes: interactive approval with dialogs, session-wide approval for repeated operations, and automatic approval for non-interactive execution.

---

## Permission Architecture

The permission system consists of four primary components: the `permission.Service` interface that manages approval logic, permission request structures created by tools, the permission dialog UI component, and a pub-sub event system for communication between layers.

```mermaid
graph TB
    subgraph "Tool Layer"
        EditTool["editTool"]
        WriteTool["writeTool"]
        PatchTool["patchTool"]
        BashTool["bashTool"]
        FetchTool["fetchTool"]
    end
    
    subgraph "Permission Service"
        PermService["permission.Service"]
        Request["CreatePermissionRequest"]
        Response["Grant/Deny/GrantPersistent"]
    end
    
    subgraph "Communication Layer"
        PubSub["pubsub.Event[permission.PermissionRequest]"]
    end
    
    subgraph "UI Layer"
        PermDialog["dialog.PermissionDialogCmp"]
        UserDecision["User Input"]
        ResponseMsg["dialog.PermissionResponseMsg"]
    end
    
    subgraph "App Orchestration"
        AppPerms["app.Permissions"]
        AppUpdate["appModel.Update"]
    end
    
    EditTool --> Request
    WriteTool --> Request
    PatchTool --> Request
    BashTool --> Request
    FetchTool --> Request
    
    Request --> PermService
    PermService --> PubSub
    
    PubSub --> AppUpdate
    AppUpdate --> PermDialog
    
    PermDialog --> UserDecision
    UserDecision --> ResponseMsg
    
    ResponseMsg --> AppUpdate
    AppUpdate --> AppPerms
    AppPerms --> Response
    Response --> PermService
    
    style PermService fill:#f9f9f9
    style PermDialog fill:#f9f9f9
    style PubSub fill:#f9f9f9
```

**Permission System Architecture**

The `permission.Service` interface provides three methods: `Request()` which blocks until permission is granted or denied, `Grant()` which approves a single request, and `GrantPersistent()` which approves all similar requests for the session. Tools create permission requests by calling `permissions.Request()` with a `CreatePermissionRequest` structure that includes session context, file paths, tool names, actions, and operation previews.

Sources: [internal/llm/tools/edit.go:94-99](), [internal/tui/tui.go:275-289]()

---

## Permission Request Structure

Each permission request contains structured information about the operation requiring approval. The request includes identifiers (session ID, tool name), the target path, the action type (read, write, execute), a human-readable description, and tool-specific parameters.

| Field | Type | Purpose |
|-------|------|---------|
| `SessionID` | `string` | Links permission to conversation context |
| `Path` | `string` | Target file or directory path |
| `ToolName` | `string` | Identifies requesting tool (e.g., "edit", "write", "bash") |
| `Action` | `string` | Operation type: "read", "write", "execute" |
| `Description` | `string` | Human-readable operation summary |
| `Params` | `interface{}` | Tool-specific data (e.g., diff preview) |

For file modification tools, the `Params` field contains structured data including the full file path and a unified diff preview of the changes:

```go
type EditPermissionsParams struct {
    FilePath string `json:"file_path"`
    Diff     string `json:"diff"`
}
```

The permission path is strategically selected to control access granularity. For files within the working directory, the permission path is set to the working directory root, granting broader access. For files outside the working directory, permissions are requested per parent directory.

Sources: [internal/llm/tools/edit.go:26-29](), [internal/llm/tools/edit.go:199-216](), [internal/llm/tools/write.go:25-28](), [internal/llm/tools/write.go:164-181]()

---

## Permission Request Lifecycle

```mermaid
sequenceDiagram
    participant Tool as "Tool (edit/write/bash)"
    participant PermSvc as "permission.Service"
    participant PubSub as "pubsub System"
    participant TUI as "appModel"
    participant Dialog as "PermissionDialogCmp"
    participant User
    
    Tool->>Tool: "Validate operation parameters"
    Tool->>Tool: "Generate diff preview (file tools)"
    Tool->>Tool: "Determine permission path"
    
    Tool->>PermSvc: "Request(CreatePermissionRequest)"
    Note over PermSvc: "Blocks until user responds"
    
    PermSvc->>PubSub: "Publish PermissionRequest event"
    PubSub->>TUI: "Event[permission.PermissionRequest]"
    
    TUI->>TUI: "Set showPermissions = true"
    TUI->>Dialog: "SetPermissions(payload)"
    Dialog->>Dialog: "Render permission UI"
    
    Dialog->>User: "Display diff + options"
    User->>Dialog: "Select: Allow/Allow Session/Deny"
    
    Dialog->>TUI: "PermissionResponseMsg"
    
    alt "PermissionAllow"
        TUI->>PermSvc: "Grant(permission)"
        Note over PermSvc: "Unblocks Request() with approval"
        PermSvc-->>Tool: "return true"
        Tool->>Tool: "Execute operation"
    else "PermissionAllowForSession"
        TUI->>PermSvc: "GrantPersistent(permission)"
        Note over PermSvc: "Future requests auto-approved"
        PermSvc-->>Tool: "return true"
        Tool->>Tool: "Execute operation"
    else "PermissionDeny"
        TUI->>PermSvc: "Deny(permission)"
        Note over PermSvc: "Unblocks Request() with denial"
        PermSvc-->>Tool: "return false"
        Tool->>Tool: "Return ErrorPermissionDenied"
    end
    
    TUI->>TUI: "Set showPermissions = false"
```

**Permission Request Flow**

The `Request()` method blocks the calling goroutine until a response is received, ensuring tools cannot proceed without explicit approval. The pub-sub system decouples the permission service from the UI layer, allowing the same permission logic to work in both interactive and non-interactive modes.

Sources: [internal/tui/tui.go:275-289](), [internal/llm/tools/edit.go:204-219](), [internal/llm/tools/write.go:169-184]()

---

## Approval Modes

The permission system supports three distinct approval modes optimized for different usage contexts:

### Interactive Mode (Default)

In interactive mode, each permission request triggers a dialog displaying the operation details and diff preview. Users must explicitly approve or deny each request. This is the default mode when running OpenCode with the TUI.

```mermaid
flowchart LR
    Request["Tool Requests Permission"]
    Dialog["Show Permission Dialog"]
    User["User Decides"]
    Grant["Grant Permission"]
    Deny["Deny Permission"]
    Execute["Execute Tool"]
    Error["Return Error"]
    
    Request --> Dialog
    Dialog --> User
    User -->|"Allow (a)"| Grant
    User -->|"Deny (d)"| Deny
    Grant --> Execute
    Deny --> Error
```

**Interactive Approval Flow**

Sources: [internal/tui/tui.go:275-289]()

### Session-Wide Approval

Users can grant persistent approval for a specific permission path and tool combination by selecting "Allow for session" (keyboard shortcut: `A`). Subsequent requests matching the same session ID, path, and tool name are automatically approved without showing the dialog.

This mode is useful when the AI agent needs to make multiple similar edits across many files or perform repeated operations. The approval persists only for the current session and does not carry over to new sessions.

Sources: [internal/tui/tui.go:283-285](), [README.md:393]()

### Auto-Approval (Non-Interactive Mode)

When running with the `-p` flag for non-interactive prompt execution, all permissions are automatically approved. This enables automated scripting and CI/CD integration without user interaction.

```bash
# All permissions auto-approved in this mode
opencode -p "fix all linting errors"
```

The auto-approval decision is made at the application initialization level, configuring the permission service to grant all requests immediately.

Sources: [README.md:307]()

---

## Permission Dialog UI

The permission dialog component displays operation details and provides three approval options with keyboard shortcuts:

| Shortcut | Action | Behavior |
|----------|--------|----------|
| `a` | Allow | Approve this single request |
| `A` | Allow for session | Approve all similar requests in this session |
| `d` | Deny | Reject this request |
| `←` / `→` / `tab` | Navigate | Switch between options |
| `Enter` / `space` | Confirm | Execute selected option |

The dialog renders at the center of the terminal, overlaying the main chat interface. It displays:

1. **Operation description** - Human-readable summary (e.g., "Replace content in file X")
2. **File path** - Absolute path to target file or directory
3. **Diff preview** - Side-by-side or unified diff showing proposed changes
4. **Tool name** - Identifies which tool is requesting permission

The dialog blocks all other keyboard input until a decision is made, preventing accidental operations while the user reviews the changes.

Sources: [README.md:387-394](), [internal/tui/tui.go:599-607](), [internal/tui/tui.go:711-724]()

---

## Safety Mechanisms

The permission system implements multiple safety mechanisms to prevent unintended file modifications and ensure data integrity.

### Read-Before-Write Enforcement

File modification tools (edit, write, patch) require that files be read using the `view` tool before modifications are allowed. This ensures the AI agent has current file context and prevents blind modifications.

```mermaid
flowchart TD
    ViewTool["View Tool"]
    RecordRead["recordFileRead(path)"]
    ReadTime["Store read timestamp"]
    EditTool["Edit/Write Tool"]
    CheckRead{"getLastReadTime(path)\n!= zero?"}
    ModCheck{"File modified\nsince read?"}
    Error1["Error: Must read file first"]
    Error2["Error: File modified,\nread again"]
    Continue["Proceed with edit"]
    
    ViewTool --> RecordRead
    RecordRead --> ReadTime
    EditTool --> CheckRead
    CheckRead -->|"No"| Error1
    CheckRead -->|"Yes"| ModCheck
    ModCheck -->|"Yes"| Error2
    ModCheck -->|"No"| Continue
```

**Read-Before-Write Safety Check**

The implementation stores read timestamps in an in-memory map, keyed by file path. When a modification is attempted, the tool checks both that the file was read and that its modification time hasn't changed since the read.

Sources: [internal/llm/tools/edit.go:266-277](), [internal/llm/tools/edit.go:385-396](), [internal/llm/tools/write.go:125-130]()

### Modification Time Verification

Before executing file modifications, tools compare the file's current modification time against the recorded read time. If the file has been modified externally (by the user or another process), the operation is rejected with an error message showing both timestamps:

```
file X has been modified since it was last read
(mod time: 2024-01-15T10:30:00Z, last read: 2024-01-15T10:25:00Z)
```

This prevents the AI agent from overwriting manual user edits or changes from concurrent processes.

Sources: [internal/llm/tools/edit.go:270-277](), [internal/llm/tools/edit.go:389-396](), [internal/llm/tools/write.go:125-130]()

### Uniqueness Verification for Edits

The `edit` tool requires that the `old_string` parameter uniquely identifies the content to be replaced within the file. The tool performs two checks:

1. **Existence check**: Verifies that `old_string` exists in the file
2. **Uniqueness check**: Verifies that `old_string` appears exactly once

```go
index := strings.Index(oldContent, oldString)
if index == -1 {
    return NewTextErrorResponse("old_string not found in file...")
}

lastIndex := strings.LastIndex(oldContent, oldString)
if index != lastIndex {
    return NewTextErrorResponse("old_string appears multiple times...")
}
```

If multiple instances exist, the tool returns an error instructing the AI to provide more context. This prevents accidental modification of the wrong code section.

Sources: [internal/llm/tools/edit.go:286-294](), [internal/llm/tools/edit.go:405-413]()

### Diff Preview Generation

Before requesting permission, file modification tools generate a unified diff preview showing the exact changes. The diff includes:

- Line numbers for context
- Additions marked with `+` prefix
- Removals marked with `-` prefix
- Unchanged context lines for clarity

The diff is included in the permission request parameters and displayed in the permission dialog, allowing users to review the exact changes before approval.

Sources: [internal/llm/tools/edit.go:194-198](), [internal/llm/tools/edit.go:304-308](), [internal/llm/tools/edit.go:425-429](), [internal/llm/tools/write.go:158-162]()

---

## Tool-Specific Permission Handling

Different tool categories have varying permission requirements based on their potential impact:

### File Modification Tools

The `edit`, `write`, and `patch` tools all follow the same permission pattern:

1. Generate diff preview of proposed changes
2. Set permission path (working directory or parent directory)
3. Request permission with action="write"
4. Block until user responds
5. Execute operation only if granted

Permission requests for files within the working directory use the root directory as the permission path, granting broader access. Files outside the working directory require per-directory approval.

```go
rootDir := config.WorkingDirectory()
permissionPath := filepath.Dir(filePath)
if strings.HasPrefix(filePath, rootDir) {
    permissionPath = rootDir
}
```

Sources: [internal/llm/tools/edit.go:199-216](), [internal/llm/tools/edit.go:310-327](), [internal/llm/tools/edit.go:430-447](), [internal/llm/tools/write.go:164-181]()

### Shell Execution Tool

The `bash` tool requests permission with action="execute" for shell command execution. The permission request includes the full command string, allowing users to review exactly what will be executed. Shell commands do not include diff previews since they don't modify specific files.

### Network Tools

The `fetch` tool requests permission for HTTP/HTTPS requests with action="read". The permission request includes the target URL and request method, allowing users to control network access.

### Read-Only Tools

Tools that only read data (`view`, `glob`, `grep`, `ls`, `diagnostics`) do not require permission approval. These tools access the filesystem read-only and cannot cause data loss or unintended modifications.

---

## Permission Denial Handling

When a permission request is denied, tools return a special error value that the agent system recognizes:

```go
if !p {
    return ToolResponse{}, permission.ErrorPermissionDenied
}
```

The `permission.ErrorPermissionDenied` error signals to the agent that the operation was blocked by user decision rather than a technical failure. The agent receives a tool result message indicating the denial and can adjust its strategy accordingly (e.g., explaining why it needed the permission or attempting an alternative approach).

In non-interactive mode with auto-approval, permissions are never denied, so this error path is not triggered.

The TUI displays denied permissions by closing the dialog without executing the tool. No error message is shown to the user since the denial was their explicit choice. The agent conversation continues normally, with the tool result indicating the operation did not complete.

Sources: [internal/llm/tools/edit.go:217-219](), [internal/llm/tools/write.go:182-184](), [internal/tui/tui.go:285-289]()

---

## Integration with File History

The permission system integrates with the file history service to track all approved modifications. After a permission is granted and a file modification executes successfully, the tool records the change in the history service:

```mermaid
flowchart LR
    Permission["Permission Granted"]
    Execute["Execute File Modification"]
    CheckHistory["Check if file in history"]
    CreateHistory["Create file history entry"]
    CheckIntermediate["Old content != stored content?"]
    StoreIntermediate["Store intermediate version"]
    StoreNew["Store new version"]
    
    Permission --> Execute
    Execute --> CheckHistory
    CheckHistory -->|"Not found"| CreateHistory
    CheckHistory -->|"Found"| CheckIntermediate
    CreateHistory --> StoreNew
    CheckIntermediate -->|"Yes"| StoreIntermediate
    CheckIntermediate -->|"No"| StoreNew
    StoreIntermediate --> StoreNew
```

**File History Recording After Permission Grant**

This tracking enables:
- Session-based file change review
- Rollback capabilities
- Detection of manual user edits between agent operations
- Audit trail for troubleshooting

The history system stores the original content before modification and each new version after modification, allowing reconstruction of the complete change sequence.

Sources: [internal/llm/tools/edit.go:227-238](), [internal/llm/tools/edit.go:338-358](), [internal/llm/tools/edit.go:457-477](), [internal/llm/tools/write.go:192-211]()

---

# Page: Language Server Protocol

# Language Server Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/root.go](cmd/root.go)
- [internal/app/app.go](internal/app/app.go)
- [internal/config/config.go](internal/config/config.go)

</details>



OpenCode integrates with Language Server Protocol (LSP) servers to provide code intelligence features to AI agents. The system manages multiple concurrent LSP clients, each connected to a different language server (e.g., `gopls` for Go, `typescript-language-server` for TypeScript). LSP diagnostics are exposed to the AI through the `diagnostics` tool, enabling context-aware code assistance.

For information about how AI agents access LSP data, see the `diagnostics` tool in [File System Tools](#6.1). For details about permission requirements for LSP operations, see [Security and Permissions](#7).

## System Overview

The LSP integration operates as a background service layer that starts during application initialization and runs throughout the session. The system architecture consists of three core subsystems:

1. **Configuration and Initialization** - LSP servers are configured in `.opencode.json` and initialized in background goroutines during app startup
2. **Client Management** - Each `lsp.Client` manages a single language server process with RPC communication
3. **Workspace Watching** - The `WorkspaceWatcher` monitors filesystem changes and maintains file synchronization with LSP servers

**Sources:** [README.md:570-608](), [internal/config/config.go:64-70](), [internal/app/app.go:33-60]()

### Configuration and Initialization Flow

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigFile[".opencode.json"]
        LSPConfig["config.LSPConfig<br/>{Command, Args, Options}"]
        ConfigLoad["config.Load()"]
    end
    
    subgraph "Application Initialization"
        AppNew["app.New()"]
        initLSPClients["initLSPClients(ctx)"]
        GoRoutine["Background goroutine<br/>per language"]
    end
    
    subgraph "Client Lifecycle"
        createAndStartLSPClient["createAndStartLSPClient()"]
        NewClient["lsp.NewClient()"]
        InitializeLSPClient["InitializeLSPClient()"]
        WaitForServerReady["WaitForServerReady()"]
    end
    
    subgraph "Runtime State"
        AppLSPClients["App.LSPClients<br/>map[string]*lsp.Client"]
        Client["lsp.Client<br/>{conn, openFiles, diagnostics}"]
        WorkspaceWatcher["watcher.WorkspaceWatcher"]
    end
    
    subgraph "External Processes"
        LSPServer["Language Server Process<br/>(gopls, typescript-language-server, etc.)"]
    end
    
    ConfigFile --> ConfigLoad
    ConfigLoad --> LSPConfig
    
    AppNew --> initLSPClients
    LSPConfig --> initLSPClients
    initLSPClients --> GoRoutine
    GoRoutine --> createAndStartLSPClient
    
    createAndStartLSPClient --> NewClient
    createAndStartLSPClient --> InitializeLSPClient
    createAndStartLSPClient --> WaitForServerReady
    createAndStartLSPClient --> WorkspaceWatcher
    
    NewClient --> LSPServer
    InitializeLSPClient --> LSPServer
    
    createAndStartLSPClient --> AppLSPClients
    AppLSPClients --> Client
    Client --> LSPServer
    
    WorkspaceWatcher --> Client
```

The initialization process follows this sequence:

1. **Configuration Loading** - `config.Load()` reads `lsp` section from `.opencode.json`, creating `LSPConfig` entries for each language
2. **Background Initialization** - `app.New()` calls `initLSPClients()` which spawns a goroutine for each configured language server
3. **Client Creation** - Each goroutine calls `createAndStartLSPClient()` to spawn the LSP server process and establish communication
4. **Handshake** - `InitializeLSPClient()` performs the LSP initialization handshake with 30-second timeout
5. **Ready Validation** - `WaitForServerReady()` verifies server responsiveness with ping requests
6. **Storage** - Successfully initialized clients are stored in `App.LSPClients` map, keyed by language name

**Sources:** [internal/config/config.go:64-70](), [internal/app/app.go:42-80](), [cmd/root.go:100-105]()

## Client Management

The `lsp.Client` struct manages bidirectional communication with a single language server process. Each client maintains its own connection, file state, and diagnostic cache.

### Client Structure and State

The `lsp.Client` maintains several concurrent-safe data structures:

| Field | Type | Purpose |
|-------|------|---------|
| `openFiles` | `map[string]*OpenFileInfo` | Tracks open files with version numbers for change notifications |
| `diagnostics` | `map[protocol.DocumentUri][]protocol.Diagnostic` | Caches diagnostic messages received from server |
| `handlers` | `map[int32]chan *Message` | Correlates LSP responses to pending requests |
| `nextID` | `atomic.Int32` | Generates unique request IDs for RPC calls |
| `serverState` | `atomic.Value` | Tracks lifecycle state (Starting, Ready, Error) |
| `conn` | `*jsonrpc2.Conn` | JSON-RPC connection over stdin/stdout pipes |

The `OpenFileInfo` struct tracks per-file state:
- `URI` - Document URI in LSP format (`file:///path/to/file`)
- `Version` - Monotonically increasing version number for change notifications
- `Content` - Last known file content
- `LanguageID` - Language identifier (e.g., "go", "typescript")

**Sources:** [internal/lsp/client.go:22-53]()

### Lifecycle Phases

```mermaid
stateDiagram-v2
    [*] --> Creating: NewClient()
    Creating --> Initializing: Process spawned
    Initializing --> Handshaking: InitializeLSPClient()
    Handshaking --> Validating: initialize response
    Validating --> Ready: WaitForServerReady()
    Ready --> Operating: File operations
    Operating --> Operating: textDocument/* notifications
    Operating --> Shutdown: Close()
    Shutdown --> [*]: Process terminated
    
    Handshaking --> Error: Timeout (30s)
    Validating --> Error: Timeout (30s)
    Error --> [*]
```

| Phase | Function | Operations | Timeout |
|-------|----------|------------|---------|
| **Creating** | `NewClient()` | Spawns server process via `exec.Command()`, establishes stdin/stdout pipes | None |
| **Initializing** | `InitializeLSPClient()` | Sends `initialize` request with workspace root, receives server capabilities | 30s |
| **Validating** | `WaitForServerReady()` | Sends ping requests to verify server responsiveness | 30s |
| **Operating** | File operations | `OpenFile()`, `NotifyChange()`, `CloseFile()`, `GetDiagnostics()` | None |
| **Shutdown** | `Close()` | Sends `shutdown` and `exit` requests, terminates process | 2s |

**Sources:** [internal/lsp/client.go:55-115](), [internal/lsp/client.go:129-231](), [internal/lsp/client.go:287-341]()

### Server-Specific Optimizations

The system detects server types through `detectServerType()` which examines the command path to identify the language server. Different servers have different performance characteristics and benefit from different file loading strategies:

```mermaid
graph TB
    detectServerType["detectServerType(command)"]
    
    subgraph "Detection Logic"
        detectServerType --> CheckGo["Contains 'gopls'?"]
        CheckGo -->|Yes| ServerTypeGo["ServerTypeGo"]
        CheckGo -->|No| CheckTS["Contains 'typescript'<br/>or 'vtsls' or 'tsserver'?"]
        CheckTS -->|Yes| ServerTypeTypeScript["ServerTypeTypeScript"]
        CheckTS -->|No| CheckRust["Contains 'rust-analyzer'?"]
        CheckRust -->|Yes| ServerTypeRust["ServerTypeRust"]
        CheckRust -->|No| CheckPython["Contains 'pyright'<br/>or 'pylsp'?"]
        CheckPython -->|Yes| ServerTypePython["ServerTypePython"]
        CheckPython -->|No| ServerTypeGeneric["ServerTypeGeneric"]
    end
    
    subgraph "Loading Strategies"
        ServerTypeGo --> GoStrategy["Lazy load<br/>Max 50 files<br/>Priority: go.mod, go.sum"]
        ServerTypeTypeScript --> TSStrategy["Preload enabled<br/>Max 100 files<br/>Priority: tsconfig.json, package.json"]
        ServerTypeRust --> RustStrategy["Lazy load<br/>Max 50 files<br/>Priority: Cargo.toml, lib.rs"]
        ServerTypePython --> PythonStrategy["Lazy load<br/>Max 50 files<br/>Priority: pyproject.toml, __init__.py"]
        ServerTypeGeneric --> GenericStrategy["No preload<br/>On-demand only"]
    end
```

| Server Type | Preload Strategy | Max Files | Key Config Files |
|-------------|------------------|-----------|------------------|
| `ServerTypeGo` | Lazy | 50 | `go.mod`, `go.sum`, `main.go` |
| `ServerTypeTypeScript` | Eager | 100 | `tsconfig.json`, `package.json`, `index.ts` |
| `ServerTypeRust` | Lazy | 50 | `Cargo.toml`, `Cargo.lock`, `lib.rs`, `main.rs` |
| `ServerTypePython` | Lazy | 50 | `pyproject.toml`, `setup.py`, `__init__.py` |
| `ServerTypeGeneric` | None | 0 | None |

TypeScript's eager preloading helps with project-wide type checking, while Go and Rust perform better with lazy loading due to their different analysis models.

**Sources:** [internal/lsp/client.go:344-418]()

## Workspace Watching

The `watcher.WorkspaceWatcher` monitors filesystem changes and maintains file synchronization with LSP servers. It implements pattern-based filtering, debounced event handling, and server-specific file loading strategies.

### Watcher Architecture

```mermaid
graph TB
    subgraph "Initialization"
        WatchWorkspace["WatchWorkspace(ctx)"]
        fsnotifyNew["fsnotify.NewWatcher()"]
        watcherAdd["watcher.Add(workspaceRoot)"]
    end
    
    subgraph "Registration Processing"
        AddRegistrations["AddRegistrations(registrations)"]
        shouldPreloadFiles["shouldPreloadFiles(serverType)"]
        openHighPriorityFiles["openHighPriorityFiles(pattern)"]
        openMatchingFile["openMatchingFile(pattern)"]
    end
    
    subgraph "Event Loop"
        fsnotifyEvents["fsnotify.Event channel"]
        isPathWatched["isPathWatched(path, registration)"]
        debounceHandleFileEvent["debounceHandleFileEvent(event)"]
        handleFileEvent["handleFileEvent(event)"]
    end
    
    subgraph "Client Notification"
        notifyFileEvent["notifyFileEvent(uri, kind)"]
        ClientOpenFile["client.OpenFile(uri)"]
        ClientNotifyChange["client.NotifyChange(uri)"]
        ClientCloseFile["client.CloseFile(uri)"]
    end
    
    subgraph "Pattern Matching"
        matchesPattern["matchesPattern(path, globPattern)"]
        matchesGlob["matchesGlob(path, pattern)"]
        matchesSimpleGlob["matchesSimpleGlob(path, pattern)"]
    end
    
    WatchWorkspace --> fsnotifyNew
    fsnotifyNew --> watcherAdd
    WatchWorkspace --> AddRegistrations
    
    AddRegistrations --> shouldPreloadFiles
    shouldPreloadFiles --> openHighPriorityFiles
    shouldPreloadFiles --> openMatchingFile
    openHighPriorityFiles --> ClientOpenFile
    openMatchingFile --> ClientOpenFile
    
    watcherAdd --> fsnotifyEvents
    fsnotifyEvents --> isPathWatched
    isPathWatched --> matchesPattern
    matchesPattern --> matchesGlob
    matchesPattern --> matchesSimpleGlob
    
    isPathWatched --> debounceHandleFileEvent
    debounceHandleFileEvent --> handleFileEvent
    handleFileEvent --> notifyFileEvent
    
    notifyFileEvent --> ClientOpenFile
    notifyFileEvent --> ClientNotifyChange
    notifyFileEvent --> ClientCloseFile
```

The watcher implements a debouncing mechanism with 300ms delay to prevent excessive notifications during rapid file changes (e.g., during git operations or builds). The `debounceMap` stores pending timers indexed by file URI.

**Sources:** [internal/lsp/watcher/watcher.go:44-195](), [internal/lsp/watcher/watcher.go:306-450]()

### File Registration and Preloading

When LSP servers request file watching through `workspace/didChangeWatchedFiles` capability negotiation, the watcher receives glob patterns and decides whether to proactively open matching files:

```mermaid
graph TB
    AddRegistrations["AddRegistrations(registrations)"]
    
    subgraph "Decision Logic"
        shouldPreloadFiles["shouldPreloadFiles()"]
        CheckServerType["Check serverType"]
        CheckServerType --> IsTypeScript["ServerTypeTypeScript?"]
        IsTypeScript -->|Yes| PreloadTrue["Return true<br/>Eager loading"]
        IsTypeScript -->|No| PreloadFalse["Return false<br/>Lazy loading"]
    end
    
    subgraph "Preload Execution"
        PreloadTrue --> openHighPriorityFiles["openHighPriorityFiles(pattern)"]
        PreloadTrue --> openMatchingFile["openMatchingFile(pattern, maxFiles)"]
        openHighPriorityFiles --> WalkFS["filepath.WalkDir()"]
        openMatchingFile --> WalkFS
        WalkFS --> FilterFiles["Filter by pattern, size, extension"]
        FilterFiles --> ClientOpenFile["client.OpenFile(uri)"]
    end
    
    subgraph "Lazy Loading"
        PreloadFalse --> RegisterOnly["Store pattern only"]
        RegisterOnly --> OnDemandLater["Open on first diagnostic request"]
    end
    
    AddRegistrations --> shouldPreloadFiles
    shouldPreloadFiles --> CheckServerType
```

The preloading system enforces limits to prevent memory issues:
- Maximum file size: 5MB for watcher operations, 1MB for preloaded files
- Maximum files per pattern: 50-100 depending on server type
- Excluded directories: `node_modules`, `.git`, `dist`, `build`, `__pycache__`
- Excluded extensions: `.swp`, `.tmp`, `.log`, `.o`, `.so`, binary formats

**Sources:** [internal/lsp/watcher/watcher.go:197-304](), [internal/lsp/watcher/watcher.go:718-733](), [internal/lsp/watcher/watcher.go:933-987]()

## File State Synchronization

The `lsp.Client` provides methods for managing file lifecycle and content synchronization with language servers.

### File Lifecycle Operations

```mermaid
stateDiagram-v2
    [*] --> Closed: File not tracked
    Closed --> Open: OpenFile(path)
    Open --> Open: NotifyChange(path)
    Open --> Closed: CloseFile(path)
    
    note right of Open
        textDocument/didOpen sent
        Version = 1
        Content cached
    end note
    
    note right of Open
        textDocument/didChange sent
        Version incremented
        Content updated
    end note
    
    note left of Closed
        textDocument/didClose sent
        Removed from openFiles map
    end note
```

| Method | LSP Notification | Purpose | Version Handling |
|--------|------------------|---------|------------------|
| `OpenFile(path)` | `textDocument/didOpen` | Reads file content, adds to `openFiles` map, notifies server | Sets version to 1 |
| `NotifyChange(path)` | `textDocument/didChange` | Detects content changes, updates `openFiles`, notifies server | Increments version |
| `CloseFile(path)` | `textDocument/didClose` | Removes from `openFiles` map, notifies server | N/A |
| `OpenFileOnDemand(path)` | Same as `OpenFile` | Opens file only if not already open | Checks `openFiles` first |

The version number in `OpenFileInfo` is critical for LSP protocol compliance - servers use it to validate that change notifications correspond to the expected document state.

**Sources:** [internal/lsp/client.go:583-625](), [internal/lsp/client.go:627-664](), [internal/lsp/client.go:666-695](), [internal/lsp/client.go:744-754]()

### File Filtering

The watcher implements exclusion rules to prevent opening inappropriate files:

```mermaid
graph TB
    IncomingFile["File Event"]
    
    subgraph "Directory Checks"
        shouldExcludeDir["shouldExcludeDir(path)"]
        HiddenDir["Starts with '.'?"]
        ExcludedDirName["In excludedDirNames?"]
    end
    
    subgraph "File Checks"
        shouldExcludeFile["shouldExcludeFile(path)"]
        DotFile["Starts with '.'?"]
        ExcludedExt["In excludedFileExtensions?"]
        BinaryExt["In largeBinaryExtensions?"]
        FileSize["Size > maxFileSize?"]
    end
    
    subgraph "Exclusion Lists"
        excludedDirNames["excludedDirNames:<br/>node_modules, .git, dist,<br/>build, __pycache__, target"]
        excludedFileExtensions["excludedFileExtensions:<br/>.swp, .tmp, .log,<br/>.o, .so, .pyc"]
        largeBinaryExtensions["largeBinaryExtensions:<br/>.png, .jpg, .zip,<br/>.pdf, .exe, .dll"]
    end
    
    IncomingFile --> shouldExcludeDir
    shouldExcludeDir --> HiddenDir
    shouldExcludeDir --> ExcludedDirName
    ExcludedDirName --> excludedDirNames
    
    IncomingFile --> shouldExcludeFile
    shouldExcludeFile --> DotFile
    shouldExcludeFile --> ExcludedExt
    shouldExcludeFile --> BinaryExt
    shouldExcludeFile --> FileSize
    
    ExcludedExt --> excludedFileExtensions
    BinaryExt --> largeBinaryExtensions
    
    HiddenDir -->|Yes| Exclude["Exclude from watching"]
    ExcludedDirName -->|Yes| Exclude
    DotFile -->|Yes| Exclude
    ExcludedExt -->|Yes| Exclude
    BinaryExt -->|Yes| Exclude
    FileSize -->|Yes| Exclude
    
    HiddenDir -->|No| Include["Include in watching"]
    ExcludedDirName -->|No| Include
    DotFile -->|No| Include
    ExcludedExt -->|No| Include
    BinaryExt -->|No| Include
    FileSize -->|No| Include
```

Size limits prevent memory exhaustion:
- `maxFileSize` constant: 5MB for watcher file operations
- Preload file size limit: 1MB (enforced in `openMatchingFile()`)
- No limit on files opened by AI tools (those use on-demand loading)

**Sources:** [internal/lsp/watcher/watcher.go:737-854]()

## Diagnostic System

LSP servers publish diagnostics (errors, warnings, hints) through the `textDocument/publishDiagnostics` notification. The client caches these diagnostics and exposes them to AI tools through the `diagnostics` tool.

### Diagnostic Flow

```mermaid
sequenceDiagram
    participant LSPServer as "LSP Server"
    participant Client as "lsp.Client"
    participant DiagnosticsCache as "diagnostics map"
    participant Tool as "diagnostics tool"
    participant Agent as "AI Agent"
    
    LSPServer->>Client: textDocument/publishDiagnostics
    Note over LSPServer,Client: Server sends diagnostics<br/>asynchronously
    
    Client->>DiagnosticsCache: Store diagnostics<br/>by URI
    Note over Client,DiagnosticsCache: diagnostics[uri] = []Diagnostic
    
    Agent->>Tool: Execute diagnostics tool
    Tool->>Client: GetDiagnosticsForFile(path)
    
    alt File not open
        Client->>Client: OpenFileOnDemand(path)
        Client->>LSPServer: textDocument/didOpen
        LSPServer-->>Client: publishDiagnostics
        Client->>DiagnosticsCache: Update cache
    end
    
    Client->>DiagnosticsCache: Retrieve diagnostics
    DiagnosticsCache-->>Client: []Diagnostic
    Client-->>Tool: Return diagnostics
    Tool-->>Agent: Format as tool result
```

The diagnostic cache structure:
- Key: `protocol.DocumentUri` (e.g., `file:///path/to/file.go`)
- Value: `[]protocol.Diagnostic` containing severity, message, range, source, and code

Each `protocol.Diagnostic` includes:
- `Range` - Start/end line and character positions
- `Severity` - Error (1), Warning (2), Information (3), Hint (4)
- `Message` - Human-readable diagnostic message
- `Source` - Language server name (e.g., "gopls", "eslint")
- `Code` - Optional error code

**Sources:** [internal/lsp/client.go:732-785]()

### Diagnostic Access Methods

| Method | Behavior | Use Case |
|--------|----------|----------|
| `GetFileDiagnostics(uri)` | Returns cached diagnostics for URI, empty slice if not found | Quick lookup without side effects |
| `GetDiagnosticsForFile(path)` | Ensures file is open, waits briefly for diagnostics, returns results | AI tool queries needing guaranteed diagnostics |
| `ClearDiagnosticsForURI(uri)` | Removes diagnostics from cache | File deletion or major changes |

The `GetDiagnosticsForFile()` method implements a brief wait after opening files to allow servers to publish initial diagnostics, improving AI agent experience.

**Sources:** [internal/lsp/client.go:732-785]()

## Integration Points

The LSP system integrates with other OpenCode components through several key interfaces:

### Application Integration

The `App` manages LSP clients through coordinated lifecycle management with panic recovery and restart capabilities:

```mermaid
graph TB
    App["App"]
    
    subgraph "Client Management"
        initLSPClients["initLSPClients()"]
        createAndStartLSPClient["createAndStartLSPClient()"]
        runWorkspaceWatcher["runWorkspaceWatcher()"]
        restartLSPClient["restartLSPClient()"]
    end
    
    subgraph "Synchronization"
        watcherWG["watcherWG (WaitGroup)"]
        watcherCancelFuncs["watcherCancelFuncs []context.CancelFunc"]
        clientsMutex["clientsMutex sync.RWMutex"]
        LSPClients["LSPClients map[string]*Client"]
    end
    
    subgraph "Error Handling"
        RecoverPanic["logging.RecoverPanic()"]
        RestartLogic["Client restart logic"]
    end
    
    App --> initLSPClients
    initLSPClients --> createAndStartLSPClient
    createAndStartLSPClient --> runWorkspaceWatcher
    createAndStartLSPClient --> watcherWG
    createAndStartLSPClient --> watcherCancelFuncs
    createAndStartLSPClient --> clientsMutex
    createAndStartLSPClient --> LSPClients
    
    runWorkspaceWatcher --> RecoverPanic
    RecoverPanic --> restartLSPClient
    restartLSPClient --> RestartLogic
```

Key functions and their responsibilities:
- `initLSPClients()` - Iterates through configuration and starts all LSP clients in parallel goroutines
- `createAndStartLSPClient()` - Handles individual client lifecycle with 30-second initialization timeout
- `runWorkspaceWatcher()` - Manages workspace watching with panic recovery and automatic restart
- `restartLSPClient()` - Handles client failures, cleanup, and restart with 5-second shutdown timeout

**Sources:** [internal/app/lsp.go:13-126]()

### Configuration Integration

LSP clients are configured through the main configuration system with entries defining:
- Command path and arguments
- Server-specific settings
- Debug options (`DebugLSP` flag enables detailed logging)

The system supports multiple concurrent LSP servers, each with independent configuration and lifecycle management.

**Sources:** [internal/lsp/watcher/watcher.go:46-47](), [internal/app/lsp.go:14]()

---

# Page: Build and Release System

# Build and Release System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [README.md](README.md)
- [scripts/release](scripts/release)
- [scripts/snapshot](scripts/snapshot)

</details>



## Purpose and Scope

This document covers the automated build and release pipeline for OpenCode, including version management, cross-compilation, packaging, and distribution across multiple channels. The system uses GoReleaser as the primary build tool, orchestrated through GitHub Actions workflows and shell scripts.

For information about development setup and building from source for local development, see [Overview](#1). For information about configuration after installation, see [Configuration System](#2).

---

## Overview

The build and release system automates the entire pipeline from version tagging to distribution across five package managers. The system consists of three main components:

1. **Version Management Scripts** - Shell scripts for semantic versioning and Git tag creation
2. **GoReleaser Configuration** - Declarative configuration for compilation, packaging, and distribution
3. **GitHub Actions Workflows** - CI/CD automation for continuous builds and tagged releases

The system produces static binaries with no external dependencies (`CGO_ENABLED=0`) and supports multiple platforms: Linux and macOS on both AMD64 and ARM64 architectures.

**Sources:** [.goreleaser.yml:1-77](), [.github/workflows/release.yml:1-41](), [.github/workflows/build.yml:1-38]()

---

## Version Management

### Release Script

The version management system uses a shell script at [scripts/release:1-44]() that implements semantic versioning for the project.

```mermaid
flowchart TD
    Start["scripts/release execution"] --> ParseArgs["Parse command line args<br/>--minor flag"]
    ParseArgs --> FetchTags["git fetch --force --tags"]
    FetchTags --> GetLatest["Get latest tag<br/>git tag --sort=committerdate"]
    GetLatest --> CheckExists{Tag exists?}
    CheckExists -->|No| Exit["Exit with error"]
    CheckExists -->|Yes| ParseVersion["Parse version<br/>Split on '.'"]
    ParseVersion --> CheckMinor{--minor flag?}
    CheckMinor -->|Yes| IncrMinor["Increment minor<br/>Reset patch to 0"]
    CheckMinor -->|No| IncrPatch["Increment patch"]
    IncrMinor --> NewVersion["Construct new version"]
    IncrPatch --> NewVersion
    NewVersion --> CreateTag["git tag $new_version"]
    CreateTag --> PushTag["git push --tags"]
    PushTag --> End["Trigger release workflow"]
```

**Version Increment Logic:**

| Flag | Version Change | Example |
|------|---------------|---------|
| (none) | Patch increment | `v0.1.5` → `v0.1.6` |
| `--minor` | Minor increment, patch reset | `v0.1.5` → `v0.2.0` |

The script performs the following operations:

1. Fetches all Git tags from the remote repository [scripts/release:12]()
2. Identifies the latest semantic version tag [scripts/release:15]()
3. Parses the version into major, minor, and patch components [scripts/release:26]()
4. Increments the version based on the `--minor` flag [scripts/release:28-38]()
5. Creates and pushes the new Git tag [scripts/release:42-43]()

The act of pushing a new tag automatically triggers the release workflow via GitHub Actions [.github/workflows/release.yml:5-7]().

**Sources:** [scripts/release:1-44]()

### Snapshot Builds

The snapshot script provides local build capability without creating releases:

[scripts/snapshot:1-4]() executes `goreleaser build --clean --snapshot --skip validate`, which:
- Builds for all configured platforms
- Does not create a release or push to package managers
- Uses version `0.0.0-<timestamp>` [.goreleaser.yml:35]()
- Useful for local testing and validation

**Sources:** [scripts/snapshot:1-4](), [.goreleaser.yml:34-35]()

---

## GoReleaser Configuration

The `.goreleaser.yml` file is the declarative configuration that defines how OpenCode is built, packaged, and distributed.

### Build Configuration

```mermaid
graph TB
    Config[".goreleaser.yml"] --> BuildConfig["builds section"]
    BuildConfig --> Env["Environment<br/>CGO_ENABLED=0"]
    BuildConfig --> Platforms["Target platforms<br/>linux, darwin"]
    BuildConfig --> Arches["Architectures<br/>amd64, arm64"]
    BuildConfig --> LDFlags["ldflags<br/>-s -w -X version.Version"]
    
    Env --> StaticBinary["Static binaries<br/>No libc dependency"]
    LDFlags --> VersionInject["Version injection<br/>internal/version.Version"]
    
    Platforms --> Matrix["Build matrix<br/>4 combinations"]
    Arches --> Matrix
```

The build configuration [.goreleaser.yml:6-16]() specifies:

| Setting | Value | Purpose |
|---------|-------|---------|
| `CGO_ENABLED` | `0` | Produces static binaries without C library dependencies |
| `goos` | `linux`, `darwin` | Target operating systems |
| `goarch` | `amd64`, `arm64` | Target architectures |
| `ldflags` | `-s -w -X ...Version={{.Version}}` | Strip debug info and inject version string |

The version is injected into `github.com/opencode-ai/opencode/internal/version.Version` at build time [.goreleaser.yml:15](), allowing the binary to report its version at runtime.

**Sources:** [.goreleaser.yml:6-16]()

### Archive Configuration

```mermaid
graph LR
    Binary["Built binary<br/>opencode"] --> Archive["archives section"]
    Archive --> Format["Format selection"]
    Format --> TarGz["tar.gz<br/>Linux, macOS"]
    Format --> Zip["zip<br/>Windows"]
    
    Archive --> Naming["Name template"]
    Naming --> OSName["OS mapping<br/>darwin→mac<br/>linux→linux"]
    Naming --> ArchName["Arch mapping<br/>amd64→x86_64"]
    
    TarGz --> Final["opencode-linux-x86_64.tar.gz"]
    Zip --> FinalWin["opencode-windows-x86_64.zip"]
```

Archive configuration [.goreleaser.yml:18-31]() defines:

1. **Archive Format**: `tar.gz` for Unix-like systems, `zip` for Windows [.goreleaser.yml:19-31]()
2. **Naming Template**: Produces names like `opencode-linux-x86_64.tar.gz` or `opencode-mac-arm64.tar.gz` [.goreleaser.yml:20-28]()
3. **Checksum Generation**: Creates `checksums.txt` for all archives [.goreleaser.yml:32-33]()

**Sources:** [.goreleaser.yml:18-33]()

---

## Distribution Channels

GoReleaser automatically publishes to five distribution channels on each release:

```mermaid
graph TB
    Release["Git tag push<br/>triggers release"] --> GoReleaser["goreleaser release --clean"]
    GoReleaser --> GitHub["GitHub Releases"]
    GoReleaser --> Homebrew["Homebrew Tap"]
    GoReleaser --> AUR["Arch User Repository"]
    GoReleaser --> Deb["Debian Packages"]
    GoReleaser --> RPM["RPM Packages"]
    
    GitHub --> GHAssets["Release assets<br/>Archives + checksums"]
    Homebrew --> HBTap["opencode-ai/homebrew-tap"]
    AUR --> AURPkg["opencode-ai-bin"]
    Deb --> DebFile[".deb files"]
    RPM --> RPMFile[".rpm files"]
```

### GitHub Releases

All archives and checksums are automatically uploaded as GitHub release assets [.goreleaser.yml:32-33](). Users can download platform-specific archives directly from the releases page.

**Sources:** [.goreleaser.yml:32-33]()

### Homebrew Tap

The Homebrew configuration [.goreleaser.yml:51-54]() publishes formulas to the `opencode-ai/homebrew-tap` repository. Users install via:

```bash
brew install opencode-ai/tap/opencode
```

The tap repository is automatically updated with each release using the `HOMEBREW_GITHUB_TOKEN` secret [.github/workflows/release.yml:39]().

**Sources:** [.goreleaser.yml:51-54](), [.github/workflows/release.yml:39]()

### Arch User Repository (AUR)

The AUR configuration [.goreleaser.yml:36-50]() defines:

| Field | Value |
|-------|-------|
| Package Name | `opencode-ai-bin` |
| Repository | `ssh://aur@aur.archlinux.org/opencode-ai-bin.git` |
| Provides | `opencode` |
| Conflicts | `opencode` |

The package is published using the `AUR_KEY` secret for SSH authentication [.github/workflows/release.yml:40](). Users install via:

```bash
yay -S opencode-ai-bin
# or
paru -S opencode-ai-bin
```

**Sources:** [.goreleaser.yml:36-50](), [.github/workflows/release.yml:40]()

### Native Packages (Debian and RPM)

The `nfpms` section [.goreleaser.yml:55-64]() generates native packages for Debian-based and Red Hat-based distributions:

- **Debian (`.deb`)**: For Ubuntu, Debian, and derivatives
- **RPM (`.rpm`)**: For Fedora, CentOS, RHEL, and derivatives

Package file names follow the pattern: `opencode-linux-amd64.deb` or `opencode-linux-arm64.rpm` [.goreleaser.yml:61-64]().

**Sources:** [.goreleaser.yml:55-64]()

---

## GitHub Actions Workflows

### Release Workflow

The release workflow [.github/workflows/release.yml:1-41]() is triggered by:
- Manual dispatch (workflow_dispatch)
- Git tag pushes matching any pattern [.github/workflows/release.yml:4-7]()

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Script as scripts/release
    participant Git as Git Repository
    participant GHA as GitHub Actions
    participant GoReleaser
    participant Dist as Distribution Channels
    
    Dev->>Script: Execute release script
    Script->>Git: Create and push tag
    Git->>GHA: Trigger release.yml
    GHA->>GHA: Checkout code
    GHA->>GHA: Setup Go 1.23.2+
    GHA->>GHA: Download dependencies
    GHA->>GoReleaser: Run goreleaser release --clean
    GoReleaser->>GoReleaser: Build for all platforms
    GoReleaser->>GoReleaser: Create archives
    GoReleaser->>GoReleaser: Generate checksums
    GoReleaser->>Dist: Publish to 5 channels
    Dist-->>Dev: Release complete
```

**Workflow Steps:**

1. **Checkout**: Fetches full Git history with tags [.github/workflows/release.yml:19-21]()
2. **Force Tag Fetch**: Ensures all tags are available [.github/workflows/release.yml:23]()
3. **Go Setup**: Installs Go 1.23.2 or higher with dependency caching [.github/workflows/release.yml:25-29]()
4. **Dependencies**: Downloads Go modules [.github/workflows/release.yml:31]()
5. **Release**: Executes `goreleaser release --clean` [.github/workflows/release.yml:33-40]()

**Secrets Required:**

| Secret | Purpose |
|--------|---------|
| `HOMEBREW_GITHUB_TOKEN` | Push to Homebrew tap repository |
| `AUR_KEY` | SSH authentication for AUR |

**Sources:** [.github/workflows/release.yml:1-41]()

### Build Workflow

The build workflow [.github/workflows/build.yml:1-38]() runs on every push to the `main` branch [.github/workflows/build.yml:5-7]().

```mermaid
graph LR
    Push["Push to main branch"] --> Trigger["build.yml workflow"]
    Trigger --> Checkout["Checkout code"]
    Checkout --> Setup["Setup Go"]
    Setup --> Deps["Download dependencies"]
    Deps --> Build["goreleaser build --snapshot"]
    Build --> Artifacts["Snapshot artifacts<br/>0.0.0-timestamp"]
```

This workflow provides continuous validation by:
- Building for all platforms on every commit to `main`
- Using `--snapshot` flag to avoid creating releases [.github/workflows/build.yml:37]()
- Generating snapshot binaries with version `0.0.0-<timestamp>` [.goreleaser.yml:35]()

The snapshot artifacts are not published or uploaded, serving only as build validation.

**Sources:** [.github/workflows/build.yml:1-38](), [.goreleaser.yml:34-35]()

---

## Build Artifacts

### Binary Naming and Versioning

Each build produces binaries named `opencode` without platform suffixes in the archive. The archive names encode the platform information:

| Platform | Archive Name |
|----------|-------------|
| Linux AMD64 | `opencode-linux-x86_64.tar.gz` |
| Linux ARM64 | `opencode-linux-arm64.tar.gz` |
| macOS AMD64 | `opencode-mac-x86_64.tar.gz` |
| macOS ARM64 | `opencode-mac-arm64.tar.gz` |

Version information is embedded in the binary via ldflags at build time [.goreleaser.yml:15]().

**Sources:** [.goreleaser.yml:18-28]()

### Checksums

The `checksums.txt` file [.goreleaser.yml:32-33]() contains SHA256 hashes for all archives, enabling users to verify download integrity:

```
<sha256>  opencode-linux-x86_64.tar.gz
<sha256>  opencode-linux-arm64.tar.gz
<sha256>  opencode-mac-x86_64.tar.gz
<sha256>  opencode-mac-arm64.tar.gz
```

**Sources:** [.goreleaser.yml:32-33]()

---

## Changelog Generation

GoReleaser automatically generates release notes from Git commit messages [.goreleaser.yml:66-76](). The changelog:

- Sorts commits in ascending order [.goreleaser.yml:67]()
- Excludes commits with specific prefixes: `docs:`, `doc:`, `test:`, `ci:`, `ignore:`, `example:`, `wip:` [.goreleaser.yml:69-76]()

This ensures release notes focus on user-facing changes and bug fixes.

**Sources:** [.goreleaser.yml:66-76]()

---

## Installation Methods

The multi-channel distribution enables users to install OpenCode through their preferred package manager:

```mermaid
graph TB
    User["User installation"] --> Method{Installation method?}
    
    Method -->|Script| InstallScript["curl install script"]
    Method -->|Homebrew| Brew["brew install opencode-ai/tap/opencode"]
    Method -->|AUR| AURInstall["yay -S opencode-ai-bin"]
    Method -->|Direct| GitHub["Download from GitHub Releases"]
    Method -->|Go| GoInstall["go install github.com/opencode-ai/opencode@latest"]
    
    InstallScript --> Detect["Detect OS and arch"]
    Detect --> Download["Download appropriate archive"]
    Download --> Extract["Extract and install"]
    
    Brew --> BrewTap["opencode-ai/homebrew-tap"]
    AURInstall --> AURRepo["AUR: opencode-ai-bin"]
    GitHub --> Manual["Manual download<br/>Verify checksums"]
```

Each installation method is documented in the README [README.md:42-74]().

**Sources:** [README.md:42-74]()

---

## Key Features

### Static Binary Compilation

The use of `CGO_ENABLED=0` [.goreleaser.yml:7]() ensures binaries are statically linked, with several benefits:

1. **No external dependencies**: Binaries work without libc or other shared libraries
2. **Portability**: Same binary runs on any Linux distribution or macOS version
3. **Simplified deployment**: No package conflicts or missing dependencies

**Sources:** [.goreleaser.yml:7]()

### Cross-Platform Support

The build matrix produces four binary combinations:
- `linux/amd64`
- `linux/arm64`
- `darwin/amd64` (Intel Macs)
- `darwin/arm64` (Apple Silicon Macs)

This covers the vast majority of development environments [.goreleaser.yml:8-12]().

**Sources:** [.goreleaser.yml:8-12]()

### Automated Distribution

The entire release process, from version increment to package manager updates, is fully automated:

1. Developer runs `scripts/release` (optionally with `--minor`)
2. Script creates and pushes Git tag
3. GitHub Actions detects tag and triggers release workflow
4. GoReleaser builds, packages, and distributes to all channels
5. Users can install updates through their preferred package manager

This automation ensures consistent releases and reduces manual effort.

**Sources:** [scripts/release:1-44](), [.github/workflows/release.yml:1-41](), [.goreleaser.yml:1-77]()

---

# Page: Dependencies and Utilities

# Dependencies and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/diff/diff.go](internal/diff/diff.go)

</details>



## Overview

OpenCode relies on a carefully selected set of external dependencies and internal utilities that provide core functionality across the system. Key dependencies include Bubble Tea for terminal UI, Anthropic/OpenAI/Gemini SDKs for LLM integration, and Chroma for syntax highlighting. The primary utility system is the diff rendering engine in `internal/diff`, which provides sophisticated side-by-side diff visualization with syntax highlighting and theme integration for displaying file changes throughout the application.

## Dependency Categories

OpenCode's dependencies are organized into functional categories:

| Category | Key Dependencies | Purpose |
|----------|------------------|---------|
| **Terminal Interface** | `bubbletea`, `lipgloss`, `bubbles`, `glamour` | Interactive TUI framework, styling, components, markdown rendering |
| **LLM SDKs** | `anthropic-sdk-go`, `openai-go`, `google.golang.org/genai` | Integration with Claude, GPT, and Gemini models |
| **Diff & Syntax** | `chroma/v2`, `go-udiff`, `sergi/go-diff` | Syntax highlighting and diff generation |
| **CLI Framework** | `cobra`, `viper` | Command-line interface and configuration |
| **Database** | `go-sqlite3`, `goose/v3` | SQLite integration and schema migrations |
| **External Integration** | `mcp-go` | Model Context Protocol for external tools |
| **File Operations** | `doublestar/v4`, `fsnotify` | Pattern matching and file system watching |
| **Utilities** | `uuid`, `ansi`, `reflow` | ID generation, ANSI processing, text formatting |

Sources: [go.mod:5-34](), [internal/diff/diff.go:1-21]()

## Key Dependencies Overview

#### Terminal Interface Stack (Charm)
The Charm ecosystem provides OpenCode's terminal UI foundation:

| Package | Version | Purpose |
|---------|---------|---------|
| `bubbletea` | v1.3.5 | Core TUI framework implementing the Elm architecture |
| `lipgloss` | v1.1.0 | Declarative styling and layout for terminal output |
| `bubbles` | v0.21.0 | Reusable TUI components (viewport, list, text input, etc.) |
| `glamour` | v0.9.1 | Markdown rendering with style support |
| `x/ansi` | v0.8.0 | ANSI sequence parsing and manipulation |

#### LLM Provider SDKs
Official SDKs for AI model integration:

| Package | Version | Provider | Usage |
|---------|---------|----------|-------|
| `anthropic-sdk-go` | v1.4.0 | Anthropic | Claude models, streaming, tool calling |
| `openai-go` | v0.1.0-beta.2 | OpenAI | GPT models, O1/O3 reasoning models |
| `google.golang.org/genai` | v1.3.0 | Google | Gemini models with native SDK |

#### Diff and Syntax Highlighting
Core utilities for code visualization:

| Package | Version | Purpose |
|---------|---------|---------|
| `chroma/v2` | v2.15.0 | Syntax highlighting engine with 200+ language lexers |
| `go-udiff` | v0.2.0 | Unified diff generation following Git format |
| `go-diff/diffmatchpatch` | v1.3.2 | Character-level diff algorithm for intra-line changes |

Sources: [go.mod:5-34](), [go.mod:14-18](), [go.mod:10](), [go.mod:28](), [go.mod:124](), [go.mod:9](), [go.mod:11](), [go.mod:30]()

## Diff Rendering Utility (`internal/diff`)

The `internal/diff` package is OpenCode's primary utility for visualizing file changes. It provides unified diff parsing, syntax highlighting, and side-by-side rendering with intra-line change detection.

#### Core Diff Processing Flow
```mermaid
graph TD
    FileContent["beforeContent, afterContent"] -->|GenerateDiff| UdiffCall["udiff.Unified()"]
    UdiffCall --> UnifiedText["Unified Diff String"]
    UnifiedText -->|ParseUnifiedDiff| DiffResult["DiffResult{Hunks}"]
    DiffResult --> HunkProc["Hunk Processing"]
    HunkProc -->|HighlightIntralineChanges| DMP["diffmatchpatch.DiffMain()"]
    DMP --> Segments["Segment[] (character ranges)"]
    Segments -->|RenderSideBySideHunk| ChromaHighlight["SyntaxHighlight() via Chroma"]
    ChromaHighlight --> ApplyIntra["applyHighlighting() for segments"]
    ApplyIntra --> Formatted["ANSI-colored side-by-side output"]
    Formatted --> TUI["Terminal Display"]
```

Sources: [internal/diff/diff.go:849-873](), [internal/diff/diff.go:131-230](), [internal/diff/diff.go:232-291](), [internal/diff/diff.go:804-832]()

## Core Diff Data Structures

The diff system uses several key data structures to represent parsed diff information:

#### Primary Types
| Type | Description |
|------|-------------|
| `LineType` | Enumeration for line kinds: `LineContext`, `LineAdded`, `LineRemoved` |
| `DiffLine` | Represents a single line with old/new line numbers, content, and segments |
| `Segment` | Intra-line highlighting segment with start/end positions and type |
| `Hunk` | Section of changes with header and collection of `DiffLine` objects |
| `DiffResult` | Complete parsed diff with old/new file paths and hunks |

#### DiffLine Structure
```mermaid
graph LR
    DiffLine --> OldLineNo["OldLineNo int"]
    DiffLine --> NewLineNo["NewLineNo int"] 
    DiffLine --> Kind["Kind LineType"]
    DiffLine --> Content["Content string"]
    DiffLine --> Segments["Segments []Segment"]
    
    Segments --> Segment1["Start/End positions"]
    Segments --> Segment2["Type LineType"]
    Segments --> Segment3["Text string"]
```

Sources: [internal/diff/diff.go:27-71](), [internal/diff/diff.go:36-51](), [internal/diff/diff.go:53-64]()

## Diff Generation API

The `internal/diff` package provides several key functions for diff generation and formatting:

#### Core Functions
- `GenerateDiff()`: Creates unified diff from file contents with addition/removal counts
- `ParseUnifiedDiff()`: Parses unified diff text into structured `DiffResult`
- `FormatDiff()`: Creates side-by-side formatted view from diff text
- `RenderSideBySideHunk()`: Renders individual hunk with syntax highlighting
- `HighlightIntralineChanges()`: Adds character-level highlighting using `diffmatchpatch`
- `SyntaxHighlight()`: Applies language-specific syntax highlighting using Chroma

#### Diff Generation Sequence
```mermaid
sequenceDiagram
    participant Tool as "File Tool"
    participant Diff as "internal/diff"
    participant UDiff as "go-udiff"
    participant Chroma as "chroma/v2"
    
    Tool->>Diff: "GenerateDiff(before, after, filename)"
    Diff->>UDiff: "udiff.Unified()"
    UDiff-->>Diff: "unified diff string"
    Diff->>Diff: "Count additions/removals"
    Diff-->>Tool: "diff text, additions, removals"
    
    Tool->>Diff: "FormatDiff(diffText)"
    Diff->>Diff: "ParseUnifiedDiff()"
    Diff->>Diff: "HighlightIntralineChanges()"
    Diff->>Chroma: "SyntaxHighlight()"
    Chroma-->>Diff: "highlighted content"
    Diff-->>Tool: "formatted side-by-side diff"
```

Sources: [internal/diff/diff.go:849-873](), [internal/diff/diff.go:131-230](), [internal/diff/diff.go:834-847](), [internal/diff/diff.go:804-832](), [internal/diff/diff.go:232-291](), [internal/diff/diff.go:325-532]()

## Syntax Highlighting System

OpenCode implements comprehensive syntax highlighting using the Chroma library. The system dynamically generates theme definitions based on the current terminal theme and supports file type detection.

#### Syntax Highlighting Flow
```mermaid
flowchart TD
    A["File Content + Name"] --> B["lexers.Match(fileName)"]
    B -->|"No Match"| C["lexers.Analyse(source)"]
    C -->|"No Match"| D["lexers.Fallback"]
    B -->|"Match Found"| E["Language Lexer"]
    C -->|"Match Found"| E
    D --> E
    E --> F["chroma.Coalesce()"]
    F --> G["Dynamic Theme Generation"]
    G --> H["formatters.Get('terminal16m')"]
    H --> I["Tokenize Source"]
    I --> J["Format with Theme"]
    J --> K["ANSI-colored Output"]
```

#### Theme Integration
The syntax highlighting system integrates with OpenCode's theme system by:
- Dynamically generating Chroma XML theme definitions
- Mapping theme colors to syntax token types
- Supporting both light and dark terminal backgrounds
- Preserving ANSI sequences for terminal compatibility

Sources: [internal/diff/diff.go:325-532](), [internal/diff/diff.go:542-550](), [internal/diff/diff.go:534-540](), [internal/diff/diff.go:346-508]()

## Side-by-Side Diff Rendering

The diff system provides sophisticated side-by-side rendering with configurable options and intra-line highlighting. The rendering system handles column layout, line pairing, and visual styling.

#### Rendering Configuration
| Configuration | Description | Default |
|---------------|-------------|---------|
| `SideBySideConfig.TotalWidth` | Total width for side-by-side view | 160 |
| `ParseConfig.ContextSize` | Number of context lines to include | Configurable |

#### Side-by-Side Rendering Architecture
```mermaid
graph TD
    A["RenderSideBySideHunk()"] --> B["NewSideBySideConfig()"]
    B --> C["HighlightIntralineChanges()"]
    C --> D["pairLines()"]
    D --> E["Calculate Column Widths"]
    E --> F["renderLeftColumn()"]
    E --> G["renderRightColumn()"]
    F --> H["Line Number + Marker"]
    G --> I["Line Number + Marker"]
    F --> J["SyntaxHighlight()"]
    G --> K["SyntaxHighlight()"]
    J --> L["applyHighlighting()"]
    K --> M["applyHighlighting()"]
    L --> N["ANSI Truncation"]
    M --> O["ANSI Truncation"]
    N --> P["Formatted Left Side"]
    O --> Q["Formatted Right Side"]
    P --> R["Combined Output"]
    Q --> R
```

#### Line Pairing Logic
The `pairLines()` function converts flat diff lines into pairs for side-by-side display:
- Removed + Added lines are paired together
- Context lines appear on both sides
- Orphaned additions/removals get paired with empty space

Sources: [internal/diff/diff.go:804-832](), [internal/diff/diff.go:98-125](), [internal/diff/diff.go:293-319](), [internal/diff/diff.go:680-738](), [internal/diff/diff.go:740-798]()

## Intra-line Change Detection

The diff system provides character-level change detection within modified lines using the `diffmatchpatch` algorithm. This enables precise highlighting of exactly what changed within a line.

#### Intra-line Highlighting Process
```mermaid
graph TD
    A["HighlightIntralineChanges()"] --> B["Identify Removed + Added Pairs"]
    B --> C["diffmatchpatch.New()"]
    C --> D["dmp.DiffMain(oldContent, newContent)"]
    D --> E["dmp.DiffCleanupSemantic()"]
    E --> F["dmp.DiffCleanupMerge()"]
    F --> G["dmp.DiffCleanupEfficiency()"]
    G --> H["Generate Segments"]
    H --> I["DiffDelete -> LineRemoved Segment"]
    H --> J["DiffInsert -> LineAdded Segment"]
    H --> K["DiffEqual -> No Highlighting"]
    I --> L["Update DiffLine.Segments"]
    J --> L
```

#### Highlighting Application
The `applyHighlighting()` function processes ANSI-colored content and applies background highlighting to specific segments:
- Preserves existing syntax highlighting
- Applies background colors for changed segments
- Maintains ANSI sequence integrity
- Handles terminal color compatibility

Sources: [internal/diff/diff.go:232-291](), [internal/diff/diff.go:578-678](), [go.mod:30]()

## Configuration and Options System

The diff system provides flexible configuration through option functions that modify configuration structs. This allows customization of parsing behavior and rendering appearance.

#### Configuration Pattern
```mermaid
flowchart TD
    A["User Code"] --> B["WithContextSize(3)"]
    A --> C["WithTotalWidth(120)"]
    B --> D["ParseOption func(*ParseConfig)"]
    C --> E["SideBySideOption func(*SideBySideConfig)"]
    D --> F["ParseUnifiedDiff() with options"]
    E --> G["FormatDiff() with options"]
    F --> H["Configured Parser"]
    G --> I["Configured Renderer"]
```

#### Available Configuration Options
| Option Function | Purpose | Configuration Target |
|----------------|---------|---------------------|
| `WithContextSize(size int)` | Sets number of context lines | `ParseConfig` |
| `WithTotalWidth(width int)` | Sets total width for side-by-side view | `SideBySideConfig` |

#### Default Configurations
- `ParseConfig`: No specific defaults, context size must be provided
- `SideBySideConfig.TotalWidth`: 160 characters

Sources: [internal/diff/diff.go:76-91](), [internal/diff/diff.go:97-125](), [internal/diff/diff.go:105-116](), [internal/diff/diff.go:118-125]()

## Terminal Integration and Dependencies

The diff system integrates with several external libraries to provide comprehensive diff and highlighting capabilities:

#### Key Dependencies
| Library | Purpose | Usage |
|---------|---------|-------|
| `github.com/aymanbagabas/go-udiff` | Unified diff generation | Creates standard unified diff format |
| `github.com/sergi/go-diff/diffmatchpatch` | Character-level diff algorithm | Intra-line change detection |
| `github.com/alecthomas/chroma/v2` | Syntax highlighting | Language-aware code highlighting |
| `github.com/charmbracelet/lipgloss` | Terminal styling | Color and style management |
| `github.com/charmbracelet/x/ansi` | ANSI processing | Text truncation with ANSI preservation |

#### Terminal Color Management
The diff system adapts to terminal capabilities and theme settings:
- Detects dark/light background using `lipgloss.HasDarkBackground()`
- Maps theme colors to hex values for Chroma integration
- Preserves existing ANSI sequences while adding highlights
- Supports 16M color terminals through `terminal16m` formatter

Sources: [go.mod:15](), [go.mod:30](), [go.mod:11](), [go.mod:17](), [go.mod:18](), [internal/diff/diff.go:534-540](), [internal/diff/diff.go:566-576]()

## File Path Handling and Working Directory

The diff system includes intelligent file path handling to ensure consistent diff output across different environments and working directories.

#### Path Normalization in GenerateDiff
```mermaid
flowchart TD
    A["GenerateDiff(before, after, fileName)"] --> B["config.WorkingDirectory()"]
    B --> C["strings.TrimPrefix(fileName, cwd)"]
    C --> D["strings.TrimPrefix(result, '/')"]
    D --> E["Normalized relative path"]
    E --> F["udiff.Unified('a/' + fileName, 'b/' + fileName)"]
    F --> G["Standard Git-style diff headers"]
```

This normalization:
- Removes current working directory prefix from file paths
- Ensures relative paths in diff headers
- Prevents absolute path leakage in different environments
- Maintains consistency with Git diff format (`a/` and `b/` prefixes)

Sources: [internal/diff/diff.go:849-873](), [internal/diff/diff.go:851-855]()

## Usage Patterns and Integration

The diff system is designed to be used throughout OpenCode for various development tasks:

#### Common Usage Patterns
```mermaid
graph TD
    A["File Edit Tool"] -->|"Before/After Content"| B["GenerateDiff()"]
    B --> C["Unified Diff + Stats"]
    C --> D["Display in Terminal"]
    C --> E["Send to LLM"]
    
    F["TUI Components"] -->|"Raw Diff Text"| G["FormatDiff()"]
    G --> H["Side-by-Side View"]
    H --> I["Terminal Display"]
    
    J["Code Review"] -->|"File Changes"| K["RenderSideBySideHunk()"]
    K --> L["Syntax Highlighted Diff"]
    L --> M["Interactive Review"]
```

#### Integration Points
- **File Tools**: Generate diffs when editing files
- **LLM Communication**: Include diff context in prompts
- **Terminal UI**: Display formatted diffs to users
- **Code Intelligence**: Combine with LSP diagnostics for comprehensive file analysis

Sources: [internal/diff/diff.go:849-873](), [internal/diff/diff.go:834-847](), [internal/diff/diff.go:804-832]()

## Performance and Memory Considerations

The diff system is designed for efficiency when processing code files and displaying results in the terminal:

#### Memory Management
- Diff parsing creates structured data but avoids unnecessary copies
- Syntax highlighting uses streaming tokenization
- ANSI sequence processing minimizes string allocations
- Intra-line highlighting works on character ranges rather than full content duplication

#### Processing Efficiency
- Uses `go-udiff` for efficient unified diff generation
- Leverages Chroma's built-in caching for syntax highlighting
- Applies highlighting selectively based on line types
- Truncates output to terminal width to avoid unnecessary processing

#### Resource Usage Patterns
- Small files: Full processing with all highlighting features
- Large files: Efficient streaming and selective highlighting
- Terminal rendering: Width-aware truncation with ANSI preservation

Sources: [internal/diff/diff.go:849-873](), [internal/diff/diff.go:325-532](), [internal/diff/diff.go:578-678](), [internal/diff/diff.go:731-737]()

## Development Tool Patterns

OpenCode implements several key patterns for development tools:

#### Functional Configuration Pattern
- Uses option functions to modify configuration structs
- Provides sensible defaults with override capabilities
- Enables composable configuration through multiple options

#### Stream Processing Pattern
- Processes content through sequential transformation stages
- Maintains ANSI sequences throughout the pipeline
- Applies highlighting and formatting in coordinated steps

#### Adaptive Theming Pattern
- Detects terminal capabilities and background colors
- Generates dynamic theme definitions based on current settings
- Maintains consistency across different syntax highlighting contexts

#### Structured Data Flow
- Converts between different representations (text → structured → formatted)
- Preserves metadata (line numbers, change types) throughout processing
- Enables flexible rendering based on structured diff data

Sources: [internal/diff/diff.go:76-91](), [internal/diff/diff.go:325-532](), [internal/diff/diff.go:534-540](), [internal/diff/diff.go:131-230]()

## Summary

The logging and diagnostics system in OpenCode provides comprehensive tracking of events, errors, and diagnostic information. It uses a publish-subscribe pattern for real-time updates and provides a user-friendly interface for viewing and analyzing logs. The system also integrates with LSP clients to display diagnostic information for code files and tracks token usage and costs for LLM interactions.