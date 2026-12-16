<!-- source: DeepWiki mcp.deepwiki.com · repo github/copilot-cli · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)
- [container/README.md](container/README.md)

</details>



## Purpose and Scope

GitHub Copilot CLI is a terminal-native AI coding assistant that brings the capabilities of GitHub's Copilot coding agent directly to the command line [README.md:1-5](). It enables developers to build, debug, and understand code through natural language conversations while staying deeply integrated with their local environment and GitHub workflow [README.md:12-20](). Powered by an agentic harness, it allows for autonomous task execution while maintaining a "human-in-the-loop" approach through explicit approval mechanisms [README.md:5-18](), [README.md:20-21]().

The CLI acts as a bridge between the local shell environment and large language models, providing a structured way to execute tools, manage session history, and interact with GitHub services like Issues and Pull Requests [README.md:14-20](), [changelog.md:10-10]().

Sources: [README.md:1-21](), [changelog.md:10-10]()

## Core Capabilities

The CLI provides an agentic harness that transforms a standard terminal into an AI-augmented development environment [README.md:5-15]().

| Capability | Description | Key Code Entities / Features |
|------------|-------------|------------------------------|
| **Agentic Workflow** | Autonomous task execution with planning and multi-step reasoning | `Autopilot`, `Plan`, `Fleet` modes [README.md:135-136](), [changelog.md:57-57]() |
| **Tool Execution** | AI can interact with the system via shell, file operations, and APIs | `Built-in Tools`, `MCP Tools`, `Extension Tools` [changelog.md:10-10](), [changelog.md:23-23](), [changelog.md:37-37]() |
| **GitHub Integration** | Native access to GitHub data (Issues, PRs, Code Search) | `GitHub MCP Server`, `copilot app` [README.md:17-17](), [changelog.md:10-10](), [changelog.md:16-16]() |
| **Extensibility** | Support for custom capabilities via external protocols | `MCP` (Model Context Protocol), `LSP` (Language Server Protocol) [README.md:141-155](), [changelog.md:9-10](), [changelog.md:154-154]() |
| **Context Awareness** | Intelligent management of conversation history and repository state | `Compaction`, `/instructions`, `/context` [changelog.md:45-45](), [changelog.md:58-58](), [changelog.md:243-243]() |

Sources: [README.md:12-23](), [README.md:141-155](), [changelog.md:9-58](), [changelog.md:154-243]()

## Distribution Channels

GitHub Copilot CLI is distributed across multiple channels to support diverse development workflows and hosting environments:

- **Install Script (macOS & Linux)**: Automated shell installation via `curl -fsSL https://gh.io/copilot-install | bash` supporting custom `PREFIX` and `VERSION` parameters [README.md:41-64]().
- **Homebrew (macOS & Linux)**: Package management distribution via `brew install copilot-cli` or `brew install copilot-cli@prerelease` [README.md:66-74]().
- **WinGet (Windows)**: Windows package manager distribution via `winget install GitHub.Copilot` and `winget install GitHub.Copilot.Prerelease` [README.md:77-85]().
- **npm (Cross-platform)**: Node package manager distribution via `npm install -g @github/copilot` and `@github/copilot@prerelease` [README.md:88-96]().
- **Container Image (Headless Server)**: Published to `ghcr.io/github/copilot-cli` for `linux/amd64` and `linux/arm64` architectures, allowing `Copilot SDK` clients to connect over TCP [container/README.md:1-17]().

Sources: [README.md:40-98](), [container/README.md:1-17]()

## System Architecture

The following diagram bridges the **Natural Language Space** (User Input) to the **Code Entity Space** (Internal Components).

### High-Level Architecture Overview

```mermaid
graph TB
    subgraph "User Environment"
        User["Developer"]
        Terminal["Terminal Emulator<br/>(Alt-screen / Normal Mode)"]
        LocalFS["Local File System<br/>(Code Repositories)"]
    end
    
    subgraph "GitHub Copilot CLI Subsystems"
        AgentOrchestrator["AgentOrchestrator<br/>(Interactive, Autopilot, Plan, Fleet)"]
        ToolRegistry["ToolRegistry<br/>(Built-in, MCP, Plugin Tools)"]
        SessionState["SessionStateManager<br/>(settings.json / cache)"]
        PermissionSystem["PermissionSystem<br/>(--yolo, Approval Mechanisms)"]
    end
    
    subgraph "External Services"
        CopilotAPI["CopilotAPIRouter<br/>(api.githubcopilot.com)"]
        GitHubAPI["GitHubServices<br/>(Issues, PRs, Search)"]
        Models["AIModels<br/>(Claude 3.5 Sonnet, GPT-4o, Gemini 1.5 Pro)"]
    end
    
    subgraph "Extension Layer"
        MCPServers["MCPServers<br/>(GitHub, Custom, Remote)"]
        LSPServers["LSPServers<br/>(lsp-config.json)"]
        Plugins["PluginsAndSkills<br/>(Marketplace / Local)"]
    end

    User -->|runs 'copilot'| Terminal
    Terminal --> AgentOrchestrator
    AgentOrchestrator -->|requests completion| CopilotAPI
    CopilotAPI -->|routes to| Models
    
    AgentOrchestrator -->|invokes| ToolRegistry
    ToolRegistry -->|checks| PermissionSystem
    PermissionSystem -->|executes| MCPServers
    PermissionSystem -->|executes| LocalFS
    
    ToolRegistry -->|queries| GitHubAPI
    AgentOrchestrator -->|persists| SessionState
    
    AgentOrchestrator -->|loads| Plugins
    AgentOrchestrator -->|queries| LSPServers
```

Sources: [README.md:1-20](), [README.md:122-123](), [README.md:141-155](), [changelog.md:9-12](), [changelog.md:17-17](), [changelog.md:37-37](), [changelog.md:47-47]()

## Data Flow: Natural Language to Tool Execution

This diagram illustrates how a natural language prompt is transformed into executable code entities within the CLI.

```mermaid
sequenceDiagram
    participant U as User
    participant AO as AgentOrchestrator
    participant MC as ModelClient
    participant TR as ToolRegistry
    participant PS as PermissionSystem
    participant ET as ExternalTools

    U->>AO: "Find all TODOs in this repo"
    AO->>MC: Request completion with Session History
    MC-->>AO: Return ToolCall: "read_file" or "execute_command"
    AO->>TR: Dispatch Tool via ToolRegistry
    TR->>PS: Validate Permissions (e.g., disableBypassPermissionsMode)
    PS-->>U: Request Approval (Plan/Command Confirmation)
    U->>PS: Approved (or --yolo)
    PS->>ET: Execute via local shell or MCP Server
    ET-->>TR: Return Tool Output (JSON/Text)
    TR-->>AO: Process Output (Compaction/Truncation if needed)
    AO->>MC: Send Tool Result for Next Turn
    MC-->>AO: Return Final Answer
    AO-->>U: Display streamed markdown in Timeline
```

Sources: [changelog.md:10-10](), [changelog.md:22-23](), [changelog.md:30-30](), [changelog.md:35-36](), [changelog.md:45-45]()

## Key Subsystems

### Agent Orchestration
The CLI uses a multi-mode agentic harness. Users can cycle through these modes using `Shift+Tab` [README.md:135-136]().
- **Interactive**: Standard chat-based assistance for quick queries.
- **Autopilot**: Autonomous mode that continues working, adapting model selection as the task evolves [README.md:135-136](), [changelog.md:47-47]().
- **Plan/Fleet**: Advanced modes for multi-turn task delegation and subagent spawning [changelog.md:57-57]().
- **Custom Agents**: Specialized agents contributed by plugins or defined by the user [changelog.md:37-37](), [changelog.md:53-53]().

### Tool Execution & Permissions
Tools are the primary mechanism for system interaction.
- **MCP (Model Context Protocol)**: Support for the Model Context Protocol specification, including STDIO, SSE, and remote servers protected by Entra ID [changelog.md:10-12]().
- **Built-in Tools**: Native capabilities like `read_agent` for turn history and GitHub integration [changelog.md:22-22]().
- **Permissions**: The permission engine handles `defaultPermissionMode`, `allow-all` revokes, and enterprise-managed policies that can force sandboxing [changelog.md:17-17](), [changelog.md:35-35](), [changelog.md:55-56]().

### State & Context Management
- **Session Lifecycle**: Supports restoring sessions after crashes or restarts and fast resumption by loading recent history first [changelog.md:14-14](), [changelog.md:45-45]().
- **Context Management**: Handles `traceparent` for OpenTelemetry correlation across hooks and subagents [changelog.md:11-11](), [changelog.md:23-23]().
- **Instruction Management**: Loads user-specific instruction files from the configuration directory [changelog.md:58-58]().

Sources: [README.md:124-137](), [changelog.md:10-17](), [changelog.md:22-23](), [changelog.md:35-37](), [changelog.md:45-58]()

## Configuration Hierarchy

The CLI configuration is resolved through a cascading hierarchy:

1. **Environment Variables**: `GH_TOKEN`, `GITHUB_TOKEN`, `PREFIX`, `VERSION`, and `PLUGINS_DASHBOARD` [README.md:55-60](), [README.md:116-117](), [changelog.md:9-9]().
2. **Enterprise Policies**: Managed settings for `enabledPlugins`, `extraKnownMarketplaces`, and `disableBypassPermissionsMode` [changelog.md:29-30](), [changelog.md:59-59]().
3. **User Settings**: `settings.json` (accessible via `/settings`) [changelog.md:17-17](), [changelog.md:20-20]().
4. **LSP Config**: `~/.copilot/lsp-config.json` (user-level) or `.github/lsp.json` (repository-level) [README.md:160-163]().
5. **Workspace Config**: MCP servers and extensions loaded from the local repository [changelog.md:26-26](), [README.md:162-163]().

Sources: [README.md:55-163](), [changelog.md:9-9](), [changelog.md:20-20](), [changelog.md:29-30](), [changelog.md:59-59]()

---

