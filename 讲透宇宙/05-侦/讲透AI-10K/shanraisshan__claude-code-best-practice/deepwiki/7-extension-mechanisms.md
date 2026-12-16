<!-- source: DeepWiki mcp.deepwiki.com · repo shanraisshan/claude-code-best-practice · page 7 Extension Mechanisms · fetched 2026-11-19 -->

# Extension Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/HOOKS-README.md](.claude/hooks/HOOKS-README.md)
- [.claude/hooks/config/hooks-config.json](.claude/hooks/config/hooks-config.json)
- [.claude/hooks/scripts/hooks.py](.claude/hooks/scripts/hooks.py)
- [.claude/hooks/sounds/precompact/precompact.mp3](.claude/hooks/sounds/precompact/precompact.mp3)
- [.claude/hooks/sounds/precompact/precompact.wav](.claude/hooks/sounds/precompact/precompact.wav)
- [.claude/rules/markdown-docs.md](.claude/rules/markdown-docs.md)
- [.claude/settings.json](.claude/settings.json)
- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [LICENSE](LICENSE)
- [best-practice/claude-mcp.md](best-practice/claude-mcp.md)

</details>



**Purpose**: This page provides an overview of the four primary extensibility systems in Claude Code: Hooks for lifecycle automation, MCP Servers for external tool integration, Plugins for distributable bundles, and Codex CLI for cross-model verification. These systems enable customization and capability expansion without modifying core Claude Code functionality.

**Scope**: This page covers the architectural relationship between extension mechanisms and how they integrate with the orchestration layer. For detailed implementation guides, see:
- Hooks System implementation: [Hooks System](#7.1)
- MCP Servers configuration: [MCP Servers](#7.2)
- Plugin architecture: [Plugins and Distribution](#7.3)
- Codex CLI integration: [Codex CLI Integration](#7.4)

---

## Extension Architecture Overview

Claude Code provides four complementary extension mechanisms that operate at different layers of the system.

Title: Extension Mechanism Interaction Architecture
```mermaid
graph TB
    subgraph "CoreSystem"["Core System"]
        ["Orchestration"] --> ["Tools"]
        ["Orchestration"] --> ["Subagents"]
    end
    
    subgraph "ExtensionMechanisms"["Extension Mechanisms"]
        ["Hooks"]
        ["MCP"]
        ["Plugins"]
        ["Codex_CLI"]
    end
    
    subgraph "CodeEntities"["Code Entities"]
        ["settings.json"]
        ["mcp.json"]
        ["hooks.py"]
        ["config.toml"]
    end

    ["settings.json"] -- "configures" --> ["Hooks"]
    ["mcp.json"] -- "defines" --> ["MCP"]
    ["config.toml"] -- "configures" --> ["Codex_CLI"]
    
    ["Plugins"] -- "bundles" --> ["Hooks"]
    ["Plugins"] -- "bundles" --> ["MCP"]
    
    ["Hooks"] -- "intercepts" --> ["Orchestration"]
    ["MCP"] -- "provides tools to" --> ["Orchestration"]
    ["Codex_CLI"] -- "verifies" --> ["Orchestration"]
    
    ["hooks.py"] -- "implements" --> ["Hooks"]
```

**Extension Mechanism Comparison**

| Mechanism | Configuration | Execution Context | Distribution | Use Case |
|-----------|--------------|-------------------|--------------|----------|
| **Hooks** | `.claude/settings.json` [[.claude/settings.json:86-87]()] | Deterministic scripts outside agentic loop | Project or Plugin | Audio feedback, logging, validation, approval gates |
| **MCP Servers** | `.mcp.json` [[.mcp.json:1-2]()] | Process spawned on demand (stdio/http) | Project or User | Browser automation, web search, library documentation |
| **Plugins** | `~/.claude/plugins/` | Combined bundle (Skills + Agents + Hooks) | Plugin marketplace | Reusable complex workflows |
| **Codex CLI** | `.codex/config.toml` | External verification process | Local Project | Multi-model QA, implementation verification, plan review |

**Sources**: [.claude/settings.json:86-258](), [.mcp.json:1-25](), [.claude/hooks/HOOKS-README.md:4-35](), [best-practice/claude-mcp.md:33-43]()

---

## Hooks System Overview

Hooks are deterministic scripts that execute at 27 lifecycle events [[.claude/hooks/HOOKS-README.md:4-35]()] running **outside the agentic loop** to provide predictable behavior. They are configured in `settings.json` [[.claude/settings.json:87-258]()] and can be globally disabled via `disableAllHooks` [[.claude/settings.json:2]()]. The system also supports agent-specific hooks for 6 core events [[.claude/hooks/HOOKS-README.md:46]()].

### Hook Configuration Structure

Title: Hook Lifecycle Mapping to Code
```mermaid
graph LR
    subgraph "LifecycleEvents"["Lifecycle Events"]
        ["PreToolUse"]
        ["PostToolUse"]
        ["SessionStart"]
        ["SubagentStart"]
        ["Elicitation"]
    end
    
    subgraph "Implementation"
        ["hooks.py"]
    end
    
    subgraph "Configuration"
        ["settings.json"]
        ["hooks-config.json"]
    end

    ["settings.json"] -- "maps event to" --> ["hooks.py"]
    ["hooks-config.json"] -- "toggles" --> ["hooks.py"]
    ["PreToolUse"] -. "triggers" .-> ["hooks.py"]
    ["PostToolUse"] -. "triggers" .-> ["hooks.py"]
    ["Elicitation"] -. "triggers" .-> ["hooks.py"]
```

**Key Hook Event Categories**

| Category | Events | Common Use Cases |
|----------|--------|------------------|
| **Tool Lifecycle** | `PreToolUse`, `PostToolUse`, `PermissionRequest` | Sound effects for tool calls, git commit detection [[.claude/hooks/scripts/hooks.py:32-35]()] [[.claude/hooks/scripts/hooks.py:75-77]()] |
| **Session Lifecycle** | `SessionStart`, `SessionEnd`, `PreCompact` | Environment initialization, audio feedback [[.claude/hooks/scripts/hooks.py:41-44]()] |
| **MCP Integration** | `Elicitation`, `ElicitationResult` | Handling user input requests from MCP servers [[.claude/hooks/scripts/hooks.py:53-54]()] |
| **Agent Lifecycle** | `SubagentStart`, `SubagentStop` | Monitoring autonomous task progress [[.claude/hooks/scripts/hooks.py:39-40]()] |

For details, see [Hooks System](#7.1).

**Sources**: [.claude/settings.json:2-258](), [.claude/hooks/HOOKS-README.md:7-35](), [.claude/hooks/scripts/hooks.py:29-77](), [.claude/hooks/config/hooks-config.json:1-28]()

---

## MCP Servers Overview

Model Context Protocol (MCP) servers extend Claude Code with external tools through `stdio` or `http` transport [[best-practice/claude-mcp.md:37-43]()]. MCP tools follow the `mcp__<server>__<tool>` naming convention for permission rules [[.claude/settings.json:11-19]()].

### MCP Configuration and Permissions

Title: MCP Tool Permission Flow
```mermaid
graph TD
    subgraph "UserInput"["User Input"]
        ["Prompt"]
    end
    
    subgraph "ClaudeCodeLogic"["Claude Code Logic"]
        ["PermissionChecker"]
    end
    
    subgraph "MCPInfrastructure"["MCP Infrastructure"]
        ["playwright_server"]
        ["context7_server"]
        ["deepwiki_server"]
    end

    ["Prompt"] --> ["PermissionChecker"]
    ["PermissionChecker"] -- "allows mcp__playwright__*" --> ["playwright_server"]
    ["PermissionChecker"] -- "allows mcp__context7__*" --> ["context7_server"]
    ["PermissionChecker"] -- "allows mcp__deepwiki__*" --> ["deepwiki_server"]
```

**Recommended MCP Servers**: [[.mcp.json:1-25]()]
- **Playwright**: Browser automation for implementation and UI testing [[best-practice/claude-mcp.md:24]()]
- **Context7**: Fetches up-to-date library documentation [[best-practice/claude-mcp.md:23]()]
- **DeepWiki**: Architecture and relationship documentation for GitHub repos [[best-practice/claude-mcp.md:26]()]

**Auto-Approval Settings**:
- `enableAllProjectMcpServers`: Auto-approve all servers in `.mcp.json` without prompting [[.claude/settings.json:85]()].

For details, see [MCP Servers](#7.2).

**Sources**: [.mcp.json:1-25](), [.claude/settings.json:11-19](), [.claude/settings.json:85](), [best-practice/claude-mcp.md:17-28](), [best-practice/claude-mcp.md:82-90]()

---

## Plugins and Distribution Overview

Plugins are distributable bundles that package skills, agents, hooks, and MCP servers into a single unit. They enable sharing complete autonomous behaviors across teams.

**Plugin Components**:
- **Bundling**: Packages skills, agents, and hooks defined in the `.claude/` directory structure [[.claude/rules/markdown-docs.md:15-22]()].
- **Lifecycle Integration**: Hooks bundled in plugins can intercept session events to provide specialized feedback or logging [[.claude/hooks/scripts/hooks.py:10-13]()].
- **Management**: Handled via the `/plugin` slash command.

For details, see [Plugins and Distribution](#7.3).

**Sources**: [.claude/settings.json:87-258](), [.claude/hooks/scripts/hooks.py:10-13](), [best-practice/claude-mcp.md:113-124]()

---

## Codex CLI Integration Overview

Codex CLI provides a complementary extension layer focused on multi-model verification. While Claude Code handles the implementation, Codex CLI (often running different models like GPT-4o) provides independent QA and plan review.

**Key Integration Points**:
- **Directory Structure**: Uses a `.codex/` directory for configuration and hooks.
- **Session Injection**: Uses `SessionStart` hooks to inject project context or instructions into the Claude session [[.claude/hooks/HOOKS-README.md:20-21]()].
- **Cross-Model Workflow**: Claude Code (Implementer) <-> Codex CLI (Reviewer/Verifier).

For details, see [Codex CLI Integration](#7.4).

**Sources**: [.claude/hooks/HOOKS-README.md:20-21](), [.claude/hooks/scripts/hooks.py:43-44]()

---

