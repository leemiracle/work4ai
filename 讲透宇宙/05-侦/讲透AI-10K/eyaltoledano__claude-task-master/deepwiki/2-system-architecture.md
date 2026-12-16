<!-- source: DeepWiki mcp.deepwiki.com · repo eyaltoledano/claude-task-master · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/architecture.mdc](.cursor/rules/architecture.mdc)
- [.cursor/rules/commands.mdc](.cursor/rules/commands.mdc)
- [.cursor/rules/mcp.mdc](.cursor/rules/mcp.mdc)
- [.cursor/rules/new_features.mdc](.cursor/rules/new_features.mdc)
- [.cursor/rules/utilities.mdc](.cursor/rules/utilities.mdc)
- [CHANGELOG.md](CHANGELOG.md)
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

</details>



This document provides a high-level overview of Task Master AI's system architecture, covering the monorepo structure, major components, execution models, and architectural patterns. For detailed information about specific aspects, see:
- Core component responsibilities: [Core Components](#2.1)
- Storage modes and configuration: [Operating Modes](#2.2)
- Data flow and storage implementation: [Data Flow and Storage](#2.3)
- Authentication mechanisms: [Authentication and User Context](#2.4)

## Monorepo Organization

Task Master AI is organized as a monorepo with npm workspaces, containing multiple applications and shared packages. The workspace structure separates user-facing applications, server applications, and reusable libraries.

```mermaid
graph TB
    subgraph "Workspace Root"
        ROOT["task-master-ai<br/>(root package.json)"]
    end
    
    subgraph "apps/*"
        CLI["@tm/cli<br/>CLI Application"]
        MCP["@tm/mcp<br/>MCP Server"]
        EXT["extension<br/>VS Code Extension"]
        DOCS["docs<br/>Mintlify Documentation"]
    end
    
    subgraph "packages/*"
        CORE["@tm/core<br/>Shared Business Logic"]
        BUILD["@tm/build-config<br/>Build Tooling"]
        GROK["@tm/ai-sdk-provider-grok-cli<br/>Custom AI Provider"]
        CLAUDE_PLUGIN["@tm/claude-code-plugin<br/>Claude Code Plugin"]
    end
    
    subgraph "dist/"
        DIST_CLI["task-master.js<br/>CLI Binary"]
        DIST_MCP["mcp-server.js<br/>MCP Server Binary"]
        MCPB["taskmaster.mcpb<br/>MCP Bundle"]
    end
    
    ROOT --> CLI
    ROOT --> MCP
    ROOT --> EXT
    ROOT --> DOCS
    ROOT --> CORE
    ROOT --> BUILD
    ROOT --> GROK
    ROOT --> CLAUDE_PLUGIN
    
    CLI --> CORE
    MCP --> CORE
    EXT --> CORE
    
    CLI -.builds to.-> DIST_CLI
    MCP -.builds to.-> DIST_MCP
    DIST_MCP -.bundles to.-> MCPB
```

**Sources:**
- [package.json:1-179]()
- [package-lock.json:11-16]()
- [apps/cli/package.json:1-146]()
- [apps/extension/package.json:1-226]()
- [apps/docs/package.json:1-13]()

The root package defines three binary entry points:

| Binary | Entry Point | Purpose |
|--------|-------------|---------|
| `task-master` | [dist/task-master.js]() | CLI for human developers |
| `task-master-mcp` | [dist/mcp-server.js]() | MCP server for AI agents |
| `task-master-ai` | [dist/mcp-server.js]() | Alias for MCP server |

**Sources:** [package.json:7-11]()

## Component Architecture

Task Master AI follows a layered architecture where multiple user-facing applications share a common core library (`@tm/core`), enabling consistent behavior across different execution contexts.

```mermaid
graph TB
    subgraph "Execution Layers"
        HUMAN["Human Developers<br/>(Terminal/IDE)"]
        AI["AI Agents<br/>(Claude Code, Cursor)"]
        VSCODE_USER["VS Code Users<br/>(Extension UI)"]
    end
    
    subgraph "Application Layer"
        CLI_APP["CLI Application<br/>scripts/modules/commands.js<br/>registerAllCommands()"]
        MCP_APP["MCP Server<br/>mcp-server/src/tools/<br/>registerTaskMasterTools()"]
        EXT_APP["VS Code Extension<br/>apps/extension/src/extension.ts<br/>Webview Provider"]
    end
    
    subgraph "Core Library Layer"
        TMCORE["@tm/core<br/>packages/tm-core/src/"]
    end
    
    subgraph "Storage Layer"
        FILE_STORAGE["FileStorage<br/>scripts/modules/utils.js<br/>readJSON/writeJSON"]
        API_STORAGE["ApiStorage<br/>Supabase/Hamster"]
    end
    
    subgraph "AI Provider Layer"
        AI_UNIFIED["ai-services-unified.js<br/>generateObjectService()<br/>generateTextService()"]
        PROVIDERS["20+ AI Providers<br/>Anthropic, OpenAI, etc."]
    end
    
    HUMAN --> CLI_APP
    AI --> MCP_APP
    VSCODE_USER --> EXT_APP
    
    CLI_APP --> TMCORE
    MCP_APP --> TMCORE
    EXT_APP --> MCP_APP
    
    TMCORE --> FILE_STORAGE
    TMCORE --> API_STORAGE
    TMCORE --> AI_UNIFIED
    
    AI_UNIFIED --> PROVIDERS
```

**Sources:**
- [.cursor/rules/architecture.mdc:12-85]()
- [apps/extension/package.json:14-61]()

## Dual Execution Model

Task Master AI implements two distinct execution paths that converge at the core logic layer, enabling both human-driven CLI workflows and AI-driven MCP tool invocations.

### CLI Execution Path

The CLI path uses the Commander.js framework to parse commands and route them to task management functions.

```mermaid
graph LR
    USER["User Terminal"]
    BIN["dist/task-master.js<br/>#!/usr/bin/env node"]
    RUNCLI["Commander.js Registry<br/>scripts/modules/commands.js"]
    COMMANDS["Command Handlers<br/>parse-prd, expand, loop"]
    TMCORE["Core Logic<br/>scripts/modules/task-manager.js"]
    
    USER --> BIN
    BIN --> RUNCLI
    RUNCLI --> COMMANDS
    COMMANDS --> TMCORE
```

**Sources:**
- [package.json:7-11]()
- [.cursor/rules/architecture.mdc:12-19]()

### MCP Execution Path

The MCP path uses the FastMCP framework to expose task operations as tools that AI agents can invoke.

```mermaid
graph LR
    AI_AGENT["AI Agent<br/>(Claude Code)"]
    MCP_BIN["dist/mcp-server.js<br/>FastMCP Protocol"]
    TOOLS["MCP Tools<br/>mcp-server/src/tools/"]
    DIRECT_FNS["Direct Functions<br/>mcp-server/src/core/direct-functions/"]
    TMCORE["Core Logic<br/>scripts/modules/task-manager.js"]
    
    AI_AGENT --> MCP_BIN
    MCP_BIN --> TOOLS
    TOOLS --> DIRECT_FNS
    DIRECT_FNS --> TMCORE
```

**Sources:**
- [.cursor/rules/architecture.mdc:71-81]()
- [.cursor/rules/mcp.mdc:10-16]()

### VS Code Extension Integration

The VS Code extension acts as a visual interface that communicates with the MCP server to provide a Kanban board.

```mermaid
graph LR
    VSCODE["VS Code Extension<br/>Webview UI"]
    MCP_CMD["taskmaster.mcp.command<br/>node dist/mcp-server.js"]
    TOOLS["MCP Tools<br/>get_tasks, update_task"]
    TMCORE["Core Logic"]
    
    VSCODE --> MCP_CMD
    MCP_CMD --> TOOLS
    TOOLS --> TMCORE
```

**Sources:**
- [apps/extension/package.json:65-92]()

## Storage Abstraction

Task Master AI abstracts storage behind a unified interface, supporting both file-based storage (Solo Mode) and API-based storage (Team Mode).

```mermaid
graph TB
    subgraph "Application Code"
        TMCORE["Task Manager Logic<br/>task-manager.js"]
    end
    
    subgraph "Solo Mode (Local)"
        FILE_STORAGE["File Storage<br/>scripts/modules/utils.js"]
        TASKS_JSON["tasks.json"]
        FILE_LOCK["withFileLockSync()<br/>proper-lockfile"]
    end
    
    subgraph "Team Mode (Cloud)"
        API_STORAGE["API Storage<br/>Supabase/Hamster"]
        AUTH["AuthManager<br/>OAuth/JWT"]
    end
    
    TMCORE --> FILE_STORAGE
    TMCORE --> API_STORAGE
    
    FILE_STORAGE --> FILE_LOCK
    FILE_LOCK --> TASKS_JSON
    
    API_STORAGE --> AUTH
```

**Sources:**
- [.cursor/rules/architecture.mdc:20-30]()
- [CHANGELOG.md:92-99]()

## AI Provider Architecture

Task Master AI integrates with 20+ AI providers through a unified service layer (`ai-services-unified.js`) that abstracts provider-specific implementations using the Vercel AI SDK.

```mermaid
graph TB
    subgraph "Application Layer"
        PARSE["parse-prd"]
        EXPAND["expand"]
        LOOP["loop"]
    end
    
    subgraph "Unified AI Service"
        GEN_OBJ["generateObjectService()"]
        GEN_TEXT["generateTextService()"]
        FALLBACK["Fallback & Retry Logic"]
    end
    
    subgraph "AI Providers"
        ANTHROPIC["@ai-sdk/anthropic"]
        OPENAI["@ai-sdk/openai"]
        GOOGLE["@ai-sdk/google"]
        CUSTOM["Custom CLI Providers<br/>Claude Code, Gemini CLI"]
    end
    
    PARSE --> GEN_OBJ
    EXPAND --> GEN_OBJ
    LOOP --> GEN_TEXT
    
    GEN_OBJ --> FALLBACK
    GEN_TEXT --> FALLBACK
    
    FALLBACK --> ANTHROPIC
    FALLBACK --> OPENAI
    FALLBACK --> GOOGLE
    FALLBACK --> CUSTOM
```

**Sources:**
- [.cursor/rules/architecture.mdc:39-52]()
- [package.json:64-76]()

## Key Architectural Patterns

### Concurrency Safety
File-based storage uses cross-process file locking via `proper-lockfile` to prevent concurrent write collisions, especially important when multiple AI agents (e.g., multiple Claude Code windows) access the same project.
**Sources:** [CHANGELOG.md:92-99]()

### Tagged Task System
The system uses a "Tagged Task Lists" architecture where `tasks.json` contains multiple named task lists (e.g., "master", branch names). A resolution layer provides backward compatibility for legacy single-list formats.
**Sources:** [.cursor/rules/architecture.mdc:86-109]()

### Model Role Configuration
Users can configure specific models for different roles: `main` for standard tasks, `research` for web-enabled search, and `fallback` for reliability.
**Sources:** [.cursor/rules/architecture.mdc:43-45]()

### MCP Tool Selective Loading
The MCP server supports loading specific toolsets (core, standard, all) via the `TASK_MASTER_TOOLS` environment variable to manage context window usage.
**Sources:** [CHANGELOG.md:37-38]()

---

