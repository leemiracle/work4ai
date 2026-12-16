<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 8 CLI Tools (ctx7) · fetched 2026-11-19 -->

# CLI Tools (ctx7)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/clients/cli.mdx](docs/clients/cli.mdx)
- [packages/cli/src/__tests__/setup-auth.test.ts](packages/cli/src/__tests__/setup-auth.test.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/setup/auth.ts](packages/cli/src/setup/auth.ts)
- [skills/context7-cli/references/setup.md](skills/context7-cli/references/setup.md)

</details>



The `ctx7` CLI is a command-line interface for managing AI coding skills and querying library documentation from the Context7 ecosystem. It enables developers to search, install, and generate reusable prompt instructions (skills) across multiple AI coding assistants, as well as fetch up-to-date documentation directly in the terminal.

For details on the underlying protocol, see [MCP Server Implementation](#2.2). For programmatic access, see [TypeScript SDK](#6).

## Overview

The CLI serves as a unified entry point for interacting with Context7. It supports over 30 MCP clients by managing skills in specific directories (e.g., `.cursor/skills/`, `.claude/skills/`, `.agents/skills/`, and `.agent/skills/`) and provides a streamlined setup process for configuring MCP servers. It adheres to the XDG Base Directory specification for storing configuration and state.

**Sources:** [packages/cli/src/index.ts:20-22]()

## Architecture

The CLI is built using the `commander` framework and organized into functional command groups. It bridges the gap between the local file system (IDE configuration files) and the Context7 cloud registry.

```mermaid
graph TB
    User["User"]

    subgraph "CLI Entry Point [packages/cli/src/index.ts]"
        Bin["ctx7 bin"]
        Commander["commander.js"]
    end

    subgraph "Command Groups"
        DocsCmds["Documentation<br/>(library, docs) [packages/cli/src/commands/docs.ts]"]
        SkillCmds["Skills Management<br/>(generate, search, install, list, remove, suggest, info) [packages/cli/src/commands/skill.ts]"]
        AuthCmds["Authentication<br/>(login, logout, whoami) [packages/cli/src/commands/auth.ts]"]
        SetupCmd["Setup & Cleanup<br/>(setup, remove) [packages/cli/src/commands/setup.ts]"]
        UpgradeCmd["Upgrade<br/>(upgrade) [packages/cli/src/commands/upgrade.ts]"]
    end

    subgraph "External Systems"
        Registry["Context7 API<br/>/v2/libs, /v2/context"]
        AuthServer["OAuth 2.0 Server<br/>(Device Flow)"]
        FileSystem["Local IDE Configs<br/>.cursor/, .claude/, .agents/, .agent/"]
    end

    User --> Bin
    Bin --> Commander

    Commander --> DocsCmds
    Commander --> SkillCmds
    Commander --> AuthCmds
    Commander --> SetupCmd
    Commander --> UpgradeCmd

    DocsCmds <--- Registry
    SkillCmds <--- Registry
    SkillCmds ---> FileSystem
    AuthCmds <--- AuthServer
    SetupCmd ---> FileSystem
    SetupCmd <--- Registry
    UpgradeCmd <--- Registry
```

**Sources:** [packages/cli/src/index.ts:4-9](), [packages/cli/src/index.ts:59-65]()

## Installation

The CLI requires Node.js 18 or higher. It can be run on-demand via `npx` or installed globally for persistent access. The CLI also includes an update-check mechanism to notify users of newer versions.

| Method | Command |
|--------|---------|
| **npx** (Recommended) | `npx ctx7 <command>` |
| **Global Install** | `npm install -g ctx7` |

For details, see [Installation](#8.1).

**Sources:** [docs/clients/cli.mdx:13-38](), [packages/cli/src/index.ts:31-35]()

## Documentation Commands

The CLI allows users to query documentation without leaving the terminal. This is powered by the same engine that drives the MCP server.

- **`ctx7 library <query>`**: Searches the Context7 index by name and returns matching libraries. It can be refined with a `query` parameter to rank results by relevance.
- **`ctx7 docs <libraryId> <query>`**: Takes a library ID (e.g., `/facebook/react`) and a natural-language question, returning relevant code snippets and explanations.

For details, see [Documentation Commands](#8.2).

**Sources:** [docs/clients/cli.mdx:42-102]()

## Skills Management

Skills are reusable prompt templates following the [Agent Skills](https://agentskills.io) standard. The CLI manages the lifecycle of these skills across different environments. Note that direct skill commands are currently deprecated in favor of automated setup-installed skills.

### Supported Targets
The CLI automatically detects and manages skills for:
- **Universal**: `.agents/skills/` (supports Amp, Codex, Gemini CLI, GitHub Copilot, OpenCode)
- **Claude Code**: `.claude/skills/`
- **Cursor**: `.cursor/skills/`
- **Antigravity**: `.agent/skills/`

### Key Operations
- **Search & Install**: Find skills in the registry and install them locally or globally (`--global`).
- **AI Generation**: Use `ctx7 skills generate` to create custom skills using an interactive AI flow.
- **Project Suggestion**: `ctx7 skills suggest` recommends skills based on project dependencies.

For details, see [Skills Management](#8.3) and [Skills Commands Reference](#8.4).

**Sources:** [packages/cli/src/commands/skill.ts:4-4]()

## Setup and Configuration

The `ctx7 setup` command automates the configuration of Context7. It supports two primary modes:
1. **MCP Server Mode**: Registers the Context7 MCP server in agent-specific configs (e.g., `mcp.json` for Claude, Cursor, OpenCode). This mode allows the agent to call `resolve-library-id` and `query-docs` tools natively.
2. **CLI + Skills Mode**: Installs a `docs` skill that guides the agent to use the `ctx7` CLI directly via `ctx7 library` and `ctx7 docs` commands.

The CLI uses the **OAuth 2.0 Device Authorization Flow (RFC 8628)** for authentication, making it compatible with headless environments, SSH, and remote containers. If an existing API key is not provided, the setup process will initiate this flow to obtain one.

For details, see [Authentication Commands](#8.5) and [Skill Generation Workflow](#8.6).

**Sources:** [docs/clients/cli.mdx:106-151](), [skills/context7-cli/references/setup.md:5-7](), [skills/context7-cli/references/setup.md:35-43](), [packages/cli/src/setup/auth.ts:10-11]()

## Command Workflow: Natural Language to Code Context

This diagram illustrates how CLI commands translate user intent into structured documentation context by interacting with the `resolve-library-id` and `query-docs` logic.

```mermaid
graph LR
    NL["'How do I use hooks in React?'"]

    subgraph "CLI Command Space [packages/cli/src/commands/docs.ts]"
        LibraryCmd["ctx7 library react 'How to use hooks'"]
        DocsCmd["ctx7 docs /facebook/react 'useEffect examples'"]
    end

    subgraph "Code Entity Space [packages/cli/src/commands/docs.ts]"
        LibID["Library ID<br/>(/facebook/react)"]
        Snippets["Documentation Result<br/>(CodeSnippet | InfoSnippet)"]
    end

    NL --> LibraryCmd
    LibraryCmd --> LibID
    LibID --> DocsCmd
    DocsCmd --> Snippets
```

**Sources:** [docs/clients/cli.mdx:42-84](), [packages/cli/src/commands/docs.ts:1-1]()

---

