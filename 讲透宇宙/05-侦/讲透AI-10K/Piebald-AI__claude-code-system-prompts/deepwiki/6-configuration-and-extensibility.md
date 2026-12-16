<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · page 6 Configuration and Extensibility · fetched 2026-11-19 -->

# Configuration and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-prompts/agent-prompt-code-review-part-2-low-effort-minimum-findings-mode.md](system-prompts/agent-prompt-code-review-part-2-low-effort-minimum-findings-mode.md)
- [system-prompts/data-claude-code-live-documentation-sources.md](system-prompts/data-claude-code-live-documentation-sources.md)
- [system-prompts/data-claude-tag-claude-in-slack-reference.md](system-prompts/data-claude-tag-claude-in-slack-reference.md)
- [system-prompts/data-governed-github-cli-shim-header.md](system-prompts/data-governed-github-cli-shim-header.md)
- [system-prompts/data-governed-github-cli-shim-routing.md](system-prompts/data-governed-github-cli-shim-routing.md)
- [system-prompts/skill-claude-code-configuration-guide.md](system-prompts/skill-claude-code-configuration-guide.md)
- [system-prompts/skill-stuck-slash-command.md](system-prompts/skill-stuck-slash-command.md)
- [system-prompts/skill-update-claude-code-config.md](system-prompts/skill-update-claude-code-config.md)
- [system-prompts/skill-update-config-7-step-verification-flow.md](system-prompts/skill-update-config-7-step-verification-flow.md)
- [system-prompts/system-prompt-hooks-configuration.md](system-prompts/system-prompt-hooks-configuration.md)

</details>



This page documents Claude Code's configuration and extensibility mechanisms. These systems enable users to customize behavior through settings files, automate workflows with event-driven hooks, extend capabilities via Model Context Protocol (MCP), and modify system prompts directly through tweakcc.

For information about session-specific configuration like session notes and context management, see [Session and Context Management](#8). For tool-specific configuration, see [Tool Ecosystem](#2.3).

## Configuration Architecture

Claude Code's configuration system operates through a hierarchical file structure with distinct scopes and override behavior.

**Configuration File Hierarchy**

```mermaid
graph TB
    subgraph "Configuration Layers"
        UserSettings["~/.claude/settings.json<br/>User-level configuration"]
        ProjectSettings[".claude/settings.json<br/>Project-level configuration"]
        LocalSettings[".claude/settings.local.json<br/>Local overrides (gitignored)"]
    end
    
    subgraph "Configuration Access Methods"
        ConfigTool["Config Tool<br/>Simple settings only"]
        DirectEdit["Direct Edit<br/>Complex configuration"]
        UpdateSkill["skill-update-claude-code-config<br/>Guided orchestration"]
    end
    
    subgraph "Configuration Types"
        SimpleSettings["Simple Settings<br/>theme, editorMode, model"]
        Hooks["hooks object<br/>Event-driven automation"]
        Permissions["permissions.allow/deny<br/>Tool access control"]
        Environment["env object<br/>Environment variables"]
        MCPServers["mcpServers object<br/>MCP server definitions"]
    end
    
    UserSettings --> |"Overridden by"| ProjectSettings
    ProjectSettings --> |"Overridden by"| LocalSettings
    
    ConfigTool --> SimpleSettings
    DirectEdit --> Hooks
    DirectEdit --> Permissions
    DirectEdit --> Environment
    DirectEdit --> MCPServers
    UpdateSkill --> |"Orchestrates"| ConfigTool
    UpdateSkill --> |"Orchestrates"| DirectEdit
```

### Configuration File Resolution

| File Path | Scope | Priority | Version Control |
|-----------|-------|----------|-----------------|
| `~/.claude/settings.json` | User-level (all projects) | Lowest | Not tracked |
| `.claude/settings.json` | Project-level | Medium | Typically tracked |
| `.claude/settings.local.json` | Local overrides | Highest | Gitignored |

Settings cascade from user → project → local. Later files override earlier ones. Arrays merge by default unless overridden. For details, see [Configuration Management](#6.2).

**Sources:** [system-prompts/skill-update-claude-code-config.md:36-49](), [system-prompts/skill-update-claude-code-config.md:80]()

## Hooks System

The hooks system provides an event-driven extension mechanism that intercepts specific lifecycle events and executes custom logic before, during, or after Claude Code operations.

### Hook Events and Trigger Points

```mermaid
stateDiagram-v2
    [*] --> SessionStart: "Session begins"
    
    SessionStart --> UserPromptSubmit: "User submits prompt"
    UserPromptSubmit --> PermissionRequest: "Tool requires permission"
    
    PermissionRequest --> PreToolUse: "Permission granted"
    PermissionRequest --> [*]: "Permission denied"
    
    PreToolUse --> ToolExecution: "continue: true"
    PreToolUse --> [*]: "continue: false (blocked)"
    
    ToolExecution --> PostToolUse: "Success"
    ToolExecution --> PostToolUseFailure: "Failure"
    
    PostToolUse --> UserPromptSubmit
    PostToolUseFailure --> UserPromptSubmit
    
    UserPromptSubmit --> PreCompact: "manual/auto compaction"
    PreCompact --> Compaction
    Compaction --> UserPromptSubmit
    
    UserPromptSubmit --> Stop: "Session ends/clears"
    Stop --> [*]
    
    UserPromptSubmit --> Notification: "System notification"
    Notification --> UserPromptSubmit
```

**Sources:** [system-prompts/system-prompt-hooks-configuration.md:31-45]()

### Hook Event Types

| Event Name | Matcher | When It Fires | Can Block |
|------------|---------|---------------|-----------|
| `SessionStart` | None | When a new session begins | No |
| `UserPromptSubmit` | None | When user submits a prompt | No |
| `PermissionRequest` | Tool name | Before permission prompt displays | Yes |
| `PreToolUse` | Tool name | Before tool executes | Yes |
| `PostToolUse` | Tool name | After tool succeeds | No |
| `PostToolUseFailure` | Tool name | After tool fails | No |
| `PreCompact` | `"manual"` or `"auto"` | Before conversation compaction | Yes |
| `Stop` | None | When Claude stops (clear, resume, compact) | No |
| `Notification` | Notification type | On system notifications | No |

For details on hook implementation and verification, see [Hooks System](#6.1).

**Sources:** [system-prompts/system-prompt-hooks-configuration.md:31-45]()

## Configuration Management

### Tool Selection: Config Tool vs Direct Edit

Claude distinguishes between simple UI-driven configuration and complex structural configuration requiring direct file edits.

| Category | Settings | Method |
|----------|----------|--------|
| **Simple** | `theme`, `editorMode`, `verbose`, `model`, `language`, `alwaysThinkingEnabled`, `permissions.defaultMode` | `/config` command |
| **Complex** | `hooks`, `permissions.allow/deny`, `env`, `mcpServers`, `plugins` | Direct `settings.json` edit |

**Sources:** [system-prompts/skill-update-claude-code-config.md:39-50]()

### Critical: Read-Before-Write Pattern

The `Update Config Skill` enforces a strict read-before-write pattern to prevent accidental data loss. It requires reading the existing file, merging new keys (especially arrays), and then writing the result back. For details, see [Configuration Management](#6.2).

**Sources:** [system-prompts/skill-update-claude-code-config.md:26-28](), [system-prompts/skill-update-claude-code-config.md:59-80]()

## Model Context Protocol (MCP)

Claude Code integrates with the Model Context Protocol (MCP) to dynamically load external tools and capabilities from MCP servers, such as Playwright for browser automation or GitHub CLI shims.

### MCP Integration Architecture

```mermaid
graph TB
    subgraph "Claude Code Runtime"
        MainAgent["Main Agent"]
        ToolSearch["ToolSearch tool"]
    end
    
    subgraph "MCP Configuration"
        MCPServers["settings.json:<br/>mcpServers object"]
        MCPJson[".mcp.json<br/>Server definitions"]
    end
    
    subgraph "External MCP Servers"
        FilesystemServer["@modelcontextprotocol/<br/>server-filesystem"]
        GitHubShim["Governed GitHub CLI Shim"]
        CustomServer["Custom MCP Server"]
    end
    
    MainAgent --> |"Invoke"| ToolSearch
    ToolSearch --> MCPServers
    ToolSearch --> MCPJson
    
    MCPServers --> FilesystemServer
    MCPServers --> GitHubShim
    MCPServers --> CustomServer
    
    FilesystemServer --> |"Tool definitions"| MainAgent
    GitHubShim --> |"Tool definitions"| MainAgent
    CustomServer --> |"Tool definitions"| MainAgent
```

**Sources:** [system-prompts/skill-claude-code-configuration-guide.md:31](), [system-prompts/data-governed-github-cli-shim-routing.md:34-38]()

### Governed GitHub CLI Shim

Claude Code uses a governed `gh` shim to route GitHub traffic. It detects `github.com` targets and routes them through an agent proxy while allowing GitHub Enterprise (GHE) traffic to bypass the relay, ensuring credentials never transit unnecessary tunnels. For details, see [Model Context Protocol (MCP)](#6.3).

**Sources:** [system-prompts/data-governed-github-cli-shim-header.md:7-14](), [system-prompts/data-governed-github-cli-shim-routing.md:28-38]()

## Customization with Tweakcc

[Tweakcc](https://github.com/Piebald-AI/tweakcc) is a utility for patching local Claude Code installations with modified system prompts. It allows developers to customize the internal logic of agents, tool descriptions, and behavioral guidelines by extracting the minified prompts, allowing edits, and repatching the binary. For details, see [Customization with Tweakcc](#6.4).

**Sources:** [system-prompts/skill-claude-code-configuration-guide.md:32]()

## Troubleshooting and Diagnostics

Claude Code includes specialized skills for diagnosing issues within the configuration or the session itself.

- **`/stuck` Command**: Diagnoses frozen or slow sessions by scanning for high CPU usage, uninterruptible sleep states (`D`), or hung child processes like `git`.
- **`Update Config Verification`**: A 7-step flow that includes "Pipe-testing" raw commands and "Dedup checks" to ensure new hooks don't conflict with existing ones.

**Sources:** [system-prompts/skill-stuck-slash-command.md:6-21](), [system-prompts/skill-update-config-7-step-verification-flow.md:8-42]()

---

