<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/ida-mcp · page 4 Agent Plugin Manifests · fetched 2026-11-16 -->

# Agent Plugin Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.github/plugin/plugin.json](.github/plugin/plugin.json)

</details>



## Purpose and Scope
This section provides a high-level overview of the per-agent plugin descriptors used by `ida-mcp` to integrate with AI coding assistants (Claude Code, Codex CLI, and GitHub Copilot CLI). These manifests define metadata, server invocation strategies via Model Context Protocol (`mcpServers`), and execution hooks (`PreToolUse`) that inject session transcript metadata [^1]. 

As a parent page, this document outlines the shared architectural shape of these manifests. For deep configuration specifics, see the individual child pages:
- [Claude Code Plugin](#4.1)
- [Codex CLI Plugin](#4.2)
- [GitHub Copilot CLI Plugin](#4.3)

Sources: [.claude-plugin/plugin.json:1-39](), [.codex-plugin/plugin.json:1-38](), [.github/plugin/plugin.json:1-22]()

---

## Shared Manifest Architecture

All agent integrations in `ida-mcp` adhere to a consistent structural pattern comprising three core pillars:
1. **Metadata**: Identification attributes such as `name`, `version`, `description`, `author`, and `license` [.codex-plugin/plugin.json:1-17] [.github/plugin/plugin.json:1-18].
2. **MCP Server Descriptors (`mcpServers`)**: Declarative commands or file references pointing to how the `ida-mcp` process is spawned via `uv run` over a standard I/O (stdio) transport, alongside environment variable pass-through [.claude-plugin/plugin.json:5-23] [.codex-plugin/plugin.json:36-36] [.github/plugin/plugin.json:20-20].
3. **PreToolUse Hooks (`hooks`)**: Event interceptors configured to trigger session hook scripts (`ida-mcp hook <agent>`) prior to tool execution [.claude-plugin/plugin.json:26-38] [.codex-plugin/plugin.json:37-37] [.github/plugin/plugin.json:21-21].

### Architectural Overview

```mermaid
graph TD
    subgraph "Agent Runtimes"
        Claude["Claude Code Runtime"]
        Codex["Codex CLI Runtime"]
        Copilot["Copilot CLI Runtime"]
    end

    subgraph "Manifest Files"
        ClaudePlugin[".claude-plugin/plugin.json"]
        CodexPlugin[".codex-plugin/plugin.json"]
        CodexMcp["mcp.json / hooks.json"]
        CopilotPlugin[".github/plugin/plugin.json"]
        CopilotMcp["mcp.json / hooks.json"]
    end

    subgraph "CLI Entrypoints"
        StdioServer["ida-mcp stdio --agent=<name>"]
        HookCmd["ida-mcp hook <name>"]
    end

    Claude --> ClaudePlugin
    Codex --> CodexPlugin
    Copilot --> CopilotPlugin

    CodexPlugin --> CodexMcp
    CopilotPlugin --> CopilotMcp

    ClaudePlugin --> StdioServer
    CodexMcp --> StdioServer
    CopilotMcp --> StdioServer

    ClaudePlugin --> HookCmd
    CodexMcp --> HookCmd
    CopilotMcp --> HookCmd
```
*Sources: [.claude-plugin/plugin.json:1-39](), [.codex-plugin/plugin.json:1-38](), [.github/plugin/plugin.json:1-22]()*

---

## Summary of Agent Targets

The codebase supports three primary agent environments, each managing manifests either inline or via decoupled configuration files:

| Agent Platform | Manifest Path | Server Invocation Strategy | Hook Mechanism |
| -------------- | ------------- | -------------------------- | -------------- |
| **Claude Code** | `.claude-plugin/plugin.json` [.claude-plugin/plugin.json:1-39]() | Inline `uv run` with `${CLAUDE_PLUGIN_ROOT}` [.claude-plugin/plugin.json:7-16]() | Inline `PreToolUse` matcher [.claude-plugin/plugin.json:26-37]() |
| **Codex CLI** | `.codex-plugin/plugin.json` [.codex-plugin/plugin.json:1-38]() | Split `mcp.json` reference [.codex-plugin/plugin.json:36-36]() | Split `hooks.json` reference [.codex-plugin/plugin.json:37-37]() |
| **GitHub Copilot CLI** | `.github/plugin/plugin.json` [.github/plugin/plugin.json:1-22]() | Split `mcp.json` reference [.github/plugin/plugin.json:20-20]() | Split `hooks.json` reference [.github/plugin/plugin.json:21-21]() |

Sources: [.claude-plugin/plugin.json:1-39](), [.codex-plugin/plugin.json:1-38](), [.github/plugin/plugin.json:1-22]()

---

## Child Pages

- **[Claude Code Plugin](#4.1)**: Details `.claude-plugin/plugin.json`, inline `mcpServers` configuration using `uv run --project ${CLAUDE_PLUGIN_ROOT} ida-mcp stdio --agent=claude`, and session reporting hooks.
- **[Codex CLI Plugin](#4.2)**: Details `.codex-plugin/plugin.json`, split `mcp.json` and `hooks.json` files, interface prompts, capabilities, and codex hooks.
- **[GitHub Copilot CLI Plugin](#4.3)**: Details `.github/plugin/plugin.json`, stdio server configuration, and Copilot session hooks.

---

