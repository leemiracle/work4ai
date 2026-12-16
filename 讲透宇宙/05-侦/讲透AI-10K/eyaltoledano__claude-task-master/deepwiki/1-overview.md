<!-- source: DeepWiki mcp.deepwiki.com · repo eyaltoledano/claude-task-master · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/dev_workflow.mdc](.cursor/rules/dev_workflow.mdc)
- [.cursor/rules/taskmaster.mdc](.cursor/rules/taskmaster.mdc)
- [CHANGELOG.md](CHANGELOG.md)
- [README-task-master.md](README-task-master.md)
- [README.md](README.md)
- [apps/cli/CHANGELOG.md](apps/cli/CHANGELOG.md)
- [apps/docs/CHANGELOG.md](apps/docs/CHANGELOG.md)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/extension/CHANGELOG.md](apps/extension/CHANGELOG.md)
- [apps/extension/package.json](apps/extension/package.json)
- [apps/mcp/CHANGELOG.md](apps/mcp/CHANGELOG.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/ai-sdk-provider-grok-cli/CHANGELOG.md](packages/ai-sdk-provider-grok-cli/CHANGELOG.md)
- [packages/build-config/CHANGELOG.md](packages/build-config/CHANGELOG.md)
- [packages/claude-code-plugin/CHANGELOG.md](packages/claude-code-plugin/CHANGELOG.md)
- [packages/claude-code-plugin/package.json](packages/claude-code-plugin/package.json)
- [packages/tm-core/CHANGELOG.md](packages/tm-core/CHANGELOG.md)
- [scripts/dev.js](scripts/dev.js)
- [scripts/init.js](scripts/init.js)

</details>



Task Master AI is a task management system designed for AI-driven development workflows. It provides a structured approach to breaking down product requirements into executable tasks, managing dependencies, and tracking progress through both human-operated CLI commands and AI agent MCP (Model Context Protocol) integrations.

This page provides a high-level introduction to the system architecture, core components, and execution models. For detailed information on specific subsystems, see:
- Installation and setup procedures: [Installation and Setup](#1.1)
- Core concepts like operating modes and tagged task lists: [Key Concepts](#1.2)
- Detailed package organization: [Monorepo Structure](#1.3)

## System Purpose

Task Master AI serves three primary functions:

1. **Requirements Processing**: Parse Product Requirement Documents (PRDs) into structured, dependency-aware task hierarchies using AI models. [package.json:4-4](), [.cursor/rules/taskmaster.mdc:46-59]()
2. **Task Management**: Maintain task state across local file storage (solo mode) or cloud storage (team mode) with support for tagged contexts. [.cursor/rules/taskmaster.mdc:14-14](), [scripts/init.js:216-231]()
3. **AI Agent Integration**: Expose task operations to AI development tools (Cursor, Claude Code, Windsurf) through the MCP protocol while providing CLI commands for direct human interaction. [README.md:97-149](), [.cursor/rules/taskmaster.mdc:1-12]()

The system operates as a monorepo containing four user-facing applications and multiple core library packages. [package.json:16-16]()

**Sources**: [package.json:1-179](), [README.md:1-149](), [.cursor/rules/taskmaster.mdc:1-59]()

## Architecture Overview

Task Master AI utilizes a monorepo structure where shared logic resides in packages and specific interfaces reside in apps.

```mermaid
graph TB
    subgraph Applications["User-Facing Applications"]
        CLI["@tm/cli<br/>apps/cli/"]
        MCP["@tm/mcp<br/>apps/mcp/"]
        EXT["extension<br/>apps/extension/"]
        DOCS["docs<br/>apps/docs/"]
    end
    
    subgraph Libraries["Core Libraries"]
        CORE["@tm/core<br/>packages/tm-core/"]
        BUILD["@tm/build-config<br/>packages/build-config/"]
    end
    
    subgraph Providers["AI Provider Packages"]
        GROK["@tm/ai-sdk-provider-grok-cli<br/>packages/ai-sdk-provider-grok-cli/"]
        CLAUDE_PLUGIN["@tm/claude-code-plugin<br/>packages/claude-code-plugin/"]
    end
    
    subgraph Artifacts["Distribution"]
        DIST_CLI["dist/task-master.js"]
        DIST_MCP["dist/mcp-server.js"]
        MCPB["taskmaster.mcpb"]
    end
    
    subgraph Users["User Interfaces"]
        HUMAN["Developer<br/>Terminal"]
        AI_AGENT["AI Agent<br/>Cursor, Claude Code"]
        VSCODE_USER["VS Code User"]
    end
    
    subgraph Storage["Storage Backends"]
        FILE["FileStorage<br/>.taskmaster/tasks.json<br/>withFileLock()"]
        API["ApiStorage<br/>Supabase/Hamster Cloud"]
    end
    
    HUMAN --> CLI
    AI_AGENT --> MCP
    VSCODE_USER --> EXT
    
    CLI --> CORE
    MCP --> CORE
    EXT --> MCP
    
    CORE --> FILE
    CORE --> API
    
    CLI --> DIST_CLI
    MCP --> DIST_MCP
    DIST_MCP --> MCPB
    
    BUILD -.->|Build tooling| CLI
    BUILD -.->|Build tooling| MCP
    GROK -.->|AI provider| CORE
    CLAUDE_PLUGIN -.->|AI provider| CORE
```

**Task Master AI Monorepo Architecture**: Applications depend on `@tm/core` which abstracts storage backends (file-based or cloud-based). The MCP server acts as a bridge between AI agents and the task management system, while the CLI provides direct human interaction.

**Sources**: [package.json:16-16](), [apps/extension/package.json:1-13](), [apps/docs/package.json:1-13](), [CHANGELOG.md:13-17]()

## Core Components

### Package Structure

| Package | Location | Purpose | Key Exports |
|---------|----------|---------|-------------|
| `@tm/cli` | `apps/cli/` | Human-operated CLI commands | Command handlers, UI utilities |
| `@tm/mcp` | `apps/mcp/` | MCP server for AI agents | FastMCP server, tool implementations |
| `@tm/core` | `packages/tm-core/` | Shared business logic | `AuthManager`, `findProjectRoot` |
| `@tm/build-config` | `packages/build-config/` | Build tooling | Shared configurations |
| `extension` | `apps/extension/` | VS Code Kanban board | Webview components, MCP client |

```mermaid
graph TB
    subgraph CoreExports["@tm/core Key Exports"]
        AuthManager["AuthManager singleton<br/>OAuth + session mgmt"]
        ProjectRoot["findProjectRoot()"]
    end
    
    subgraph CLIConsumers["CLI Consumers"]
        InitScript["scripts/init.js<br/>task-master init"]
        DevScript["scripts/dev.js<br/>CLI entry point"]
        Commands["scripts/modules/commands.js<br/>runCLI()"]
    end
    
    subgraph MCPConsumers["MCP Consumers"]
        MCPServer["dist/mcp-server.js<br/>FastMCP server"]
    end
    
    subgraph ExtConsumers["Extension Consumers"]
        ExtMain["apps/extension/src/extension.ts"]
        MCPClient["taskmaster.mcp.* settings"]
    end
    
    AuthManager --> CLIConsumers
    AuthManager --> MCPConsumers
    ProjectRoot --> CLIConsumers
    
    MCPServer --> ExtMain
```

**Core Package Dependencies**: The `@tm/core` package provides centralized business logic. CLI and MCP both use these core utilities for authentication and project discovery. [scripts/dev.js:12-13](), [scripts/init.js:20-21]()

**Sources**: [package.json:16-16](), [scripts/init.js:20-21](), [scripts/dev.js:12-13](), [apps/extension/package.json:65-92]()

### Dual Execution Model

Task Master implements two distinct execution paths that converge at the shared core:

**CLI Execution Path**:
- Entry: [scripts/dev.js:1-58]()
- Command routing: [scripts/modules/commands.js]() via `runCLI()`
- Configuration: Reads `.env` from project root [scripts/dev.js:24-27]()
- Use case: Direct developer interaction via terminal [README-task-master.md:72-89]()

**MCP Execution Path**:
- Entry: `dist/mcp-server.js` [package.json:9-10]()
- Tool exposure: FastMCP server [package.json:100-100]()
- Configuration: Reads `mcp.json` environment block [README.md:101-127]()
- Use case: AI agent integration (Cursor, Claude Code, Windsurf, etc.) [README.md:97-149]()

**Sources**: [scripts/dev.js:1-58](), [package.json:7-11](), [README.md:96-169](), [README-task-master.md:72-89]()

## Operating Modes

| Mode | Storage Backend | Configuration | Use Case |
|------|----------------|---------------|----------|
| **Solo** | Local file storage (`tasks.json`) | Local `.env` + `config.json` | Individual developers, local version control |
| **Team** | API-based storage (Hamster/Supabase) | OAuth + organization context | Team collaboration, cloud sync |

**Mode Selection**: Determined during `task-master init`. [scripts/init.js:287-459](). Solo mode uses cross-process file locking to prevent race conditions. [CHANGELOG.md:92-100]()

**Sources**: [scripts/init.js:287-459](), [README.md:76-94](), [CHANGELOG.md:92-100]()

## Key Features

### Tagged Task Lists
Task Master supports isolated task contexts using a tagging system:
- **Isolation**: Maintain separate lists for features, branches, or experiments. [.cursor/rules/taskmaster.mdc:14-14]()
- **Migration**: Existing projects are migrated to a default `master` tag. [.cursor/rules/taskmaster.mdc:14-14]()
- **Workflow**: Create tags from Git branches to avoid merge conflicts. [.cursor/rules/dev_workflow.mdc:60-66]()

### AI Integration
Task Master utilizes a unified AI service layer supporting over 20 providers (Anthropic, OpenAI, Google, etc.). [package.json:63-76]().

**Model Roles**:
- **Main**: Primary model for task generation. [.cursor/rules/taskmaster.mdc:69-69]()
- **Research**: Web-enabled model for fresh information. [.cursor/rules/taskmaster.mdc:70-70]()
- **Fallback**: Backup model if the primary fails. [.cursor/rules/taskmaster.mdc:71-71]()

**AI-Powered Commands**:
- `parse-prd`: Bootstrap tasks from requirements. [.cursor/rules/taskmaster.mdc:46-59]()
- `expand`: Break complex tasks into subtasks. [.cursor/rules/dev_workflow.mdc:43-43]()
- `analyze-complexity`: Score tasks to guide breakdown. [.cursor/rules/dev_workflow.mdc:39-39]()

**Sources**: [package.json:63-124](), [.cursor/rules/taskmaster.mdc:62-83](), [.cursor/rules/dev_workflow.mdc:31-47]()

## Technology Stack

- **Runtime**: Node.js ≥20.0.0. [package.json:130-132]()
- **Monorepo**: Turbo build system. [package.json:176-176]()
- **AI SDK**: Vercel AI SDK (`ai` package) with multiple provider adapters. [package.json:63-87]()
- **MCP**: FastMCP for server implementation. [package.json:100-100]()
- **CLI**: Commander.js, Inquirer, and Chalk for the terminal interface. [package.json:91-107]()

**Sources**: [package.json:1-179]()

## Entry Points

| Command | Purpose | Implementation |
|-------------|---------|----------------|
| `task-master` | CLI for human operators | [scripts/dev.js]() |
| `task-master-ai` | MCP server for AI agents | `dist/mcp-server.js` |
| `task-master init` | Project initialization | [scripts/init.js]() |

**Binary Configuration**: Defined in [package.json:7-11](), mapping command names to bundled JavaScript files.

**Sources**: [package.json:7-11](), [scripts/dev.js:1-58](), [scripts/init.js:1-886]()

---

