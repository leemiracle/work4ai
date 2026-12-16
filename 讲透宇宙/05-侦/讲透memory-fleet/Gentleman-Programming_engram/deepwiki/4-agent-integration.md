<!-- source: DeepWiki mcp.deepwiki.com · repo Gentleman-Programming/engram · page 4 Agent Integration · fetched 2026-11-19 -->

# Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AGENT-SETUP.md](docs/AGENT-SETUP.md)
- [docs/RELEASE-POLICY.md](docs/RELEASE-POLICY.md)
- [docs/SESSION-OWNED-RELEASE-PAIR.md](docs/SESSION-OWNED-RELEASE-PAIR.md)
- [internal/setup/pi_install.go](internal/setup/pi_install.go)
- [internal/setup/pi_install_boundary_test.go](internal/setup/pi_install_boundary_test.go)
- [internal/setup/pi_release_preparation_test.go](internal/setup/pi_release_preparation_test.go)
- [internal/setup/setup.go](internal/setup/setup.go)
- [internal/setup/setup_test.go](internal/setup/setup_test.go)
- [plugin/pi/cli.js](plugin/pi/cli.js)
- [plugin/pi/package-lock.json](plugin/pi/package-lock.json)
- [plugin/pi/package.json](plugin/pi/package.json)
- [plugin/pi/test/package-contract.test.mjs](plugin/pi/test/package-contract.test.mjs)

</details>



## Purpose and scope

Engram integrates with coding agents through agent-specific plugins and configuration, native Pi tools, or the generic MCP interface. This page maps those integration styles and points to the detailed guides; it does not document individual hooks or tool parameters. For details on protocol behavior, see [Memory Protocol](#2.2). For the MCP server, see [MCP Server (Agent Interface)](#3.2).

Sources: [docs/AGENT-SETUP.md:5-15](), [internal/setup/setup.go:1-14]()

---

## Integration overview

`engram setup <agent>` installs or configures supported integrations. Most integrations register Engram as an MCP server; Pi instead uses native `mem_*` tools. Setup is designed to preserve unrelated configuration, and cloud enrollment remains a separate, manual CLI workflow. For installation and agent-specific setup details, see [Installation and Setup](#4.1).

| Integration style | Examples | High-level role | Details |
|---|---|---|---|
| Agent plugin | OpenCode, Claude Code | Connects agent lifecycle or plugin features to Engram | [OpenCode Plugin](#4.2), [Claude Code Integration](#4.3) |
| Config-based | Gemini CLI, Codex | Registers MCP and supplies agent-specific instructions or hooks | [Gemini CLI and Codex](#4.4) |
| Generic MCP | Other MCP-compatible clients | Connects through the `engram mcp` stdio server | [Generic MCP-Compatible Agents](#4.5) |
| Native agent package | Pi | Uses Pi-native `mem_*` tools rather than Engram MCP registration | [Pi Agent Plugin](#4.6) |

Sources: [docs/AGENT-SETUP.md:5-15](), [docs/AGENT-SETUP.md:17-41](), [internal/setup/setup.go:1-14]()

### Agent names map to setup and runtime entities

This diagram connects user-facing agent names to setup entry points and the integration entities named in the codebase.

**Agent setup paths**

```mermaid
flowchart LR
    User["Agent user"] --> Setup["engram setup"]
    Setup --> OpenCode["opencode"]
    Setup --> Claude["claude-code"]
    Setup --> Gemini["gemini-cli"]
    Setup --> Codex["codex"]
    Setup --> Pi["pi"]
    OpenCode --> Plugin["plugin/opencode/engram.ts"]
    Claude --> Marketplace["Gentleman-Programming/engram"]
    Gemini --> Settings["~/.gemini/settings.json"]
    Codex --> Config["~/.codex/config.toml"]
    Pi --> Package["gentle-engram"]
    Pi --> NativeTools["mem_* tools"]
```

Sources: [docs/AGENT-SETUP.md:17-35](), [internal/setup/setup.go:1-14](), [internal/setup/setup.go:92-109]()

---

## Setup and configuration ownership

Setup uses different configuration owners depending on the agent. OpenCode, Gemini CLI, and Codex receive MCP configuration through their agent config; Claude Code setup delegates plugin and user-scope MCP registration to the Claude CLI. Pi setup installs the `gentle-engram` package and does not create or modify `mcpServers.engram`. If that key already exists in Pi’s `mcp.json`, setup warns that native-only writes are not guaranteed until the key is manually removed. For supported agents, setup behavior, and manual configuration, see [Installation and Setup](#4.1).

Setup installs integrations only; it does not automatically run `engram cloud config`, `engram cloud enroll`, or `engram cloud upgrade`. For the Pi extension’s behavior and transport, see [Pi Agent Plugin](#4.6).

Sources: [docs/AGENT-SETUP.md:7-15](), [internal/setup/setup.go:1-14](), [plugin/pi/cli.js:25-33](), [plugin/pi/cli.js:87-105]()

---

## Protocol delivery and enforcement

The Memory Protocol is supplied to agents through host-specific mechanisms. The setup package defines shared protocol instructions, while integrations determine how those instructions reach an agent. The protocol directs agents to use the tools exposed by their host; tool discovery and naming are host-dependent rather than universal. For protocol rules and adapter-specific delivery, see [Memory Protocol](#2.2) and the relevant integration guide.

**Protocol instructions connect agent behavior to tool identifiers**

```mermaid
flowchart LR
    Instructions["memoryProtocolMarkdown"] --> Host["Agent host"]
    Host --> Discovery["Host-specific tool discovery"]
    Discovery --> Save["mem_save"]
    Discovery --> Search["mem_search"]
    Discovery --> Context["mem_context"]
    Discovery --> Summary["mem_session_summary"]
    Setup["engram setup"] --> Instructions
```

Sources: [internal/setup/setup.go:153-164]()

---

## Agent runtime paths

The integrations converge on Engram memory operations, but use different runtime paths. MCP-compatible agents can connect to `engram mcp`; Pi’s package exposes native memory tools and has its own setup utility. For MCP profiles and lifecycle, see [MCP Server (Agent Interface)](#3.2). For tool names and parameters, see [Memory Tools Reference](#4.7).

**Agent-facing interfaces and code entities**

```mermaid
flowchart LR
    Generic["MCP-compatible agent"] --> MCP["engram mcp"]
    MCP --> AgentTools["--tools=agent"]
    Gemini["Gemini CLI"] --> GeminiSetup["injectGeminiMCP"]
    Codex["Codex"] --> CodexSetup["injectCodexMCP"]
    OpenCode["OpenCode"] --> OpenCodePlugin["plugin/opencode/engram.ts"]
    Pi["Pi agent"] --> Extension["plugin/pi/index.ts"]
    Pi --> PiCLI["pi-engram"]
    Pi --> Native["mem_* tools"]
```

Sources: [internal/setup/setup.go:1-14](), [internal/setup/setup.go:139-151](), [plugin/pi/package.json:14-18](), [plugin/pi/package.json:40-45]()

---

## Supported integration guides

The child pages provide the operational details for each integration area:

- [Installation and Setup](#4.1) — `engram setup`, supported agent registrations, and setup behavior.
- [OpenCode Plugin](#4.2) — OpenCode plugin and its runtime integration.
- [Claude Code Integration](#4.3) — Marketplace installation, hooks, and skills.
- [Gemini CLI and Codex](#4.4) — Configuration-based integrations and Codex hook dispatch.
- [Generic MCP-Compatible Agents](#4.5) — Connecting an MCP client to `engram mcp`.
- [Pi Agent Plugin](#4.6) — Pi extension, native tools, and `pi-engram`.
- [Memory Tools Reference](#4.7) — MCP and native `mem_*` tool reference.
- [Agent and Runtime Contracts](#4.8) — Versioned agent/runtime contracts and adapter qualification.

Sources: [docs/AGENT-SETUP.md:17-41](), [internal/setup/setup.go:1-14](), [plugin/pi/package.json:14-18](), [plugin/pi/package.json:40-58]()

---

