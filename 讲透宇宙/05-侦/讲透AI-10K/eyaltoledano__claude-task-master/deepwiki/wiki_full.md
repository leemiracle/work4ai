# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/dev_workflow.mdc](.cursor/rules/dev_workflow.mdc)
- [.cursor/rules/taskmaster.mdc](.cursor/rules/taskmaster.mdc)
- [.env.example](.env.example)
- [README-task-master.md](README-task-master.md)
- [README.md](README.md)
- [assets/.windsurfrules](assets/.windsurfrules)
- [assets/env.example](assets/env.example)
- [assets/example_prd.txt](assets/example_prd.txt)
- [assets/gitignore](assets/gitignore)
- [assets/rules/cursor_rules.mdc](assets/rules/cursor_rules.mdc)
- [assets/rules/dev_workflow.mdc](assets/rules/dev_workflow.mdc)
- [assets/rules/self_improve.mdc](assets/rules/self_improve.mdc)
- [assets/rules/taskmaster.mdc](assets/rules/taskmaster.mdc)
- [assets/scripts_README.md](assets/scripts_README.md)
- [index.js](index.js)
- [mcp-server/src/core/direct-functions/initialize-project.js](mcp-server/src/core/direct-functions/initialize-project.js)
- [mcp-server/src/tools/initialize-project.js](mcp-server/src/tools/initialize-project.js)
- [scripts/dev.js](scripts/dev.js)
- [scripts/init.js](scripts/init.js)
- [test-version-check-full.js](test-version-check-full.js)
- [test-version-check.js](test-version-check.js)
- [tests/unit/init.test.js](tests/unit/init.test.js)

</details>



**Purpose**: This page guides users through installing Task Master AI globally or via npx, running the initialization process, and understanding the resulting project structure. It covers installation for both CLI and MCP (Model Context Protocol) environments, as well as the initial configuration required for AI-driven workflows.

---

## Prerequisites

Before installing Task Master AI, ensure your environment meets these requirements:

| Requirement | Version/Details | Purpose |
|-------------|----------------|---------|
| **Node.js** | 14.0.0 or higher | Runtime environment [README-task-master.md:9]() |
| **npm** | Bundled with Node.js | Package management |
| **Anthropic SDK**| 0.39.0 or higher | Required for Claude integration [README-task-master.md:11]() |
| **API Key(s)** | At least one provider | AI-powered task operations [README.md:78-82]() |

### Supported AI Providers

At least **one** API key is required for AI operations (unless using Claude Code or Codex CLI). Task Master supports 20+ models across these providers:

| Provider | Key Environment Variable | Primary Use Case |
|----------|-------------------------|------------------|
| Anthropic (Claude) | `ANTHROPIC_API_KEY` | Main model, task generation [README.md:84]() |
| OpenAI | `OPENAI_API_KEY` | Alternative main model [README.md:85]() |
| Google Gemini | `GOOGLE_API_KEY` | Alternative main model [README.md:86]() |
| Perplexity | `PERPLEXITY_API_KEY` | Research model (web-enabled) [README.md:87]() |
| xAI (Grok) | `XAI_API_KEY` | Alternative research/main model [README.md:88]() |
| OpenRouter | `OPENROUTER_API_KEY` | Multi-provider access [README.md:89]() |
| Groq | `GROQ_API_KEY` | Fast inference [assets/env.example:8]() |
| Mistral | `MISTRAL_API_KEY` | Alternative model [assets/env.example:6]() |

**Sources**: [README.md:76-94](), [README-task-master.md:7-12](), [assets/env.example:1-12]()

---

## Installation Methods

Task Master can be installed globally for CLI usage or configured as an MCP server for AI IDEs like Cursor and Windsurf.

### CLI Installation

Install Task Master AI globally to access the `task-master` command from any directory:

```bash
npm install -g task-master-ai
```
[README-task-master.md:37]()

Alternatively, use `npx` to run it without global installation:
```bash
npx task-master init
```
[README-task-master.md:50]()

### MCP Server Installation (AI IDE Integration)

MCP installation enables Task Master to run as a tool provider within AI IDEs.

#### Cursor IDE (One-Click)
Task Master provides a deep link for one-click installation into Cursor, which pre-configures the server with placeholder keys [README.md:57-61]().

#### Manual MCP Configuration
Add the following to your `mcp.json` (location varies by IDE, e.g., `~/.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "task-master-ai": {
      "command": "npx",
      "args": ["-y", "task-master-ai"],
      "env": {
        "ANTHROPIC_API_KEY": "YOUR_KEY_HERE",
        "PERPLEXITY_API_KEY": "YOUR_KEY_HERE"
      }
    }
  }
}
```
[README.md:115-126]()

#### Claude Code
For Claude Code users, add the server via the CLI:
```bash
claude mcp add taskmaster-ai -- npx -y task-master-ai
```
[README.md:68]()

**Sources**: [README.md:57-126](), [README-task-master.md:33-53]()

---

## Project Initialization (`init`)

The `task-master init` command sets up the necessary directory structure and configuration files.

### Initialization Flow

```mermaid
graph TD
    Start["task-master init"] --> Banner["Display Brand Banner"]
    Banner --> CheckEnv["Check Silent/Debug Mode"]
    CheckEnv --> PromptMeta["Prompt for Project Name, Desc, Version"]
    PromptMeta --> StorageSelection["Select Storage: Solo (Local) vs Team (Hamster)"]
    
    subgraph "Solo Mode Setup"
    Solo["Local File Storage"] --> GitPrompt["Prompt: Init Git? Store Tasks in Git?"]
    end
    
    subgraph "Team Mode Setup"
    Team["Cloud Storage (Hamster)"] --> Auth["OAuth MFA via Browser"]
    Auth --> OrgSelect["Ensure Organization Selected"]
    end
    
    StorageSelection --> Solo
    StorageSelection --> Team
    
    GitPrompt --> RulesPrompt["Select IDE Rule Profiles (Cursor, Windsurf, etc.)"]
    OrgSelect --> RulesPrompt
    
    RulesPrompt --> CreateDirs["Create .taskmaster/ Structure"]
    CreateDirs --> WriteConfig["Write config.json & state.json"]
    WriteConfig --> GitIgnore["Update .gitignore"]
    GitIgnore --> Aliases["Add Shell Aliases (tm, taskmaster)"]
    Aliases --> Finish["Init Complete"]
```
**Diagram: Initialization Logic Flow**

### Key Initialization Logic
- **Directory Creation**: Ensures `.taskmaster/`, `tasks/`, `docs/`, `reports/`, and `templates/` exist [scripts/init.js:120-125]().
- **State Management**: Creates `state.json` to track the current active tag (defaults to `master`) [scripts/init.js:216-235]().
- **Shell Aliases**: Automatically adds `tm` and `taskmaster` aliases to `.zshrc` or `.bashrc` [scripts/init.js:129-213]().
- **Rule Profiles**: Installs IDE-specific rules (e.g., `.cursorrules`) based on selected profiles like `cursor`, `windsurf`, or `vscode` [scripts/init.js:29-34](), [mcp-server/src/tools/initialize-project.js:50-55]().

**Sources**: [scripts/init.js:120-235](), [mcp-server/src/tools/initialize-project.js:10-85]()

---

## Project Structure

After running `init`, the project will contain a `.taskmaster` directory with the following organization:

```mermaid
classDiagram
    class ProjectRoot {
        + .env
        + .gitignore
    }
    class TaskMasterDir {
        + config.json
        + state.json
    }
    class TasksDir {
        + tasks.json
        + task_001.txt
    }
    class DocsDir {
        + prd.txt
    }
    class TemplatesDir {
        + example_prd.txt
    }

    ProjectRoot *-- TaskMasterDir : ".taskmaster/"
    TaskMasterDir *-- TasksDir : "tasks/"
    TaskMasterDir *-- DocsDir : "docs/"
    TaskMasterDir *-- TemplatesDir : "templates/"
```
**Diagram: Physical Project Structure (Code Entity Space)**

| Path | Purpose |
|------|---------|
| `.taskmaster/config.json` | Stores AI model selections (main/research/fallback) and parameters [README-task-master.md:18-23](). |
| `.taskmaster/state.json` | Tracks the active tag and branch-to-tag mappings [scripts/init.js:226-231](). |
| `.taskmaster/tasks/tasks.json` | The primary database for tasks in Solo Mode [README-task-master.md:110-123](). |
| `.taskmaster/templates/` | Contains `example_prd.txt` for bootstrapping new features [scripts/init.js:54](). |
| `.env` | Stores sensitive API keys (should be gitignored) [README-task-master.md:24-27](). |

**Sources**: [src/constants/paths.js:44-55](), [README-task-master.md:14-31](), [scripts/init.js:216-235]()

---

## Configuration

Task Master uses two primary configuration methods to separate logic from secrets.

### 1. `.taskmaster/config.json` (Project Settings)
Managed via the `task-master models --setup` command. It stores:
- **Model Roles**: Which model is `main`, `research`, or `fallback` [README-task-master.md:20]().
- **Parameters**: `maxTokens`, `temperature`, and `loggingLevel` [README-task-master.md:20]().
- **Storage**: Defines if the project is in `solo` (local) or `team` (Hamster) mode [scripts/init.js:20]().

### 2. Environment Variables (Secrets)
API keys must be provided via a `.env` file (for CLI) or the `env` block of your MCP config (for IDEs) [README-task-master.md:24-27]().

**Key Variables**:
- `ANTHROPIC_API_KEY`: Required for Claude models.
- `TASK_MASTER_TOOLS`: (Optional) Filter which MCP tools are loaded (`all`, `standard`, `core`) [README.md:122]().
- `TASKMASTER_LOG_LEVEL`: Controls verbosity (`debug`, `info`, `warn`, `error`) [scripts/init.js:70-72]().

**Sources**: [README-task-master.md:14-31](), [scripts/init.js:61-73](), [assets/env.example:1-12]()

---

## Post-Installation: Generating Tasks

Initialization only sets up the structure. To create tasks, you must parse a Product Requirements Document (PRD).

1. **Prepare PRD**: Create a `prd.txt` (you can use `.taskmaster/templates/example_prd.txt` as a guide) [.cursor/rules/taskmaster.mdc:43]().
2. **Parse**: Run `task-master parse-prd prd.txt` to generate the initial `tasks.json` [README-task-master.md:79]().
3. **Generate Files**: Run `task-master generate` to create individual task files in `.taskmaster/tasks/` for easier reference [README-task-master.md:88]().

**Sources**: [README-task-master.md:71-90](), [.cursor/rules/taskmaster.mdc:46-58]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/dev_workflow.mdc](.cursor/rules/dev_workflow.mdc)
- [.cursor/rules/taskmaster.mdc](.cursor/rules/taskmaster.mdc)
- [.github/scripts/sync-manifest-version.mjs](.github/scripts/sync-manifest-version.mjs)
- [.mcpbignore](.mcpbignore)
- [README-task-master.md](README-task-master.md)
- [README.md](README.md)
- [bin/task-master.js](bin/task-master.js)
- [icon.png](icon.png)
- [manifest.json](manifest.json)
- [mcp-server/src/core/task-master-core.js](mcp-server/src/core/task-master-core.js)
- [mcp-server/src/tools/index.js](mcp-server/src/tools/index.js)
- [scripts/dev.js](scripts/dev.js)
- [scripts/init.js](scripts/init.js)
- [scripts/modules/commands.js](scripts/modules/commands.js)
- [scripts/modules/task-manager.js](scripts/modules/task-manager.js)
- [scripts/modules/ui.js](scripts/modules/ui.js)
- [scripts/modules/utils.js](scripts/modules/utils.js)
- [taskmaster.mcpb](taskmaster.mcpb)

</details>



This page introduces the fundamental concepts required to understand and use Task Master AI effectively. These concepts form the foundation for all task management, AI integration, and development workflow patterns.

For information about installing and configuring Task Master, see [Installation and Setup](#1.1). For details about the codebase organization, see [Monorepo Structure](#1.3).

---

## Operating Modes: Solo vs Team

Task Master supports two distinct operating modes that determine where tasks are stored and how they are managed.

### Solo Mode (Local File Storage)

Solo mode stores all task data locally in `.taskmaster/tasks.json` within your project directory. This mode is suitable for individual developers or small teams working from a shared Git repository.

**Key Characteristics:**
- Storage type: `file` in `config.json` [scripts/modules/config-manager.js:178-180]()
- Task storage: `.taskmaster/tasks.json` [src/constants/paths.js:104-104]()
- AI model configuration: Local via `task-master models --setup` command [scripts/modules/commands.js:51-55]()
- API keys: Stored in `.env` file [scripts/dev.js:27-27]()
- No authentication required [scripts/dev.js:40-51]()

**Code Implementation:**

Title: Solo Mode File-Based Storage Flow
```mermaid
graph TB
    subgraph "Solo Mode File-Based Storage"
        ConfigFile["config.json<br/>{storage: {type: 'file'}}"]
        TasksFile["tasks.json<br/>{tags: {master: [], feature: []}}"]
        StateFile["state.json<br/>{currentTag: 'master'}"]
        EnvFile[".env<br/>API Keys"]
    end
    
    subgraph "FileStorage Implementation"
        FileStorageClass["FileStorage<br/>@tm/core"]
        ReadJSON["readJSON()<br/>with withFileLock"]
        WriteJSON["writeJSON()<br/>with atomic writes"]
    end
    
    subgraph "Core API"
        CreateTmCore["createTmCore()<br/>@tm/core"]
        TmCoreInstance["TmCore instance<br/>with storage interface"]
    end
    
    ConfigFile --> FileStorageClass
    TasksFile --> ReadJSON
    StateFile --> ReadJSON
    FileStorageClass --> WriteJSON
    CreateTmCore --> TmCoreInstance
    TmCoreInstance --> FileStorageClass
    EnvFile -.->|"loaded by dotenv"| CreateTmCore
```

**Sources:** [scripts/modules/config-manager.js:178-180](), [scripts/dev.js:20-30](), [scripts/modules/utils.js:70-180]()

### Team Mode (Cloud Storage via Hamster)

Team mode stores tasks in a cloud-based backend managed by the Hamster platform. This mode enables team collaboration, shared briefs, and centralized task management.

**Key Characteristics:**
- Storage type: `api` in config [scripts/modules/commands.js:178-180]()
- Task storage: Hamster cloud database [scripts/modules/commands.js:240-262]()
- AI model configuration: Managed by Hamster (no local setup required) [scripts/modules/commands.js:250-252]()
- Authentication: OAuth flow via `AuthManager` singleton [scripts/modules/commands.js:164-172]()
- Brief context: `briefId` and `briefName` from authenticated session [scripts/modules/ui.js:88-95]()

**Code Implementation:**

Title: Team Mode Cloud Storage Flow
```mermaid
graph TB
    subgraph "Team Mode Cloud Storage"
        AuthManager["AuthManager.getInstance()<br/>@tm/core"]
        Context["getContext()<br/>{briefId, briefName, orgId}"]
        ApiStorage["ApiStorage<br/>@tm/core"]
    end
    
    subgraph "Authentication Flow"
        AuthDomain["AuthDomain<br/>@tm/core"]
        OAuth["authenticateWithBrowserMFA()<br/>@tm/cli"]
        TokenManager["Token storage & refresh"]
    end
    
    subgraph "Core API"
        CreateTmCore2["createTmCore()<br/>detects auth via AuthManager"]
        TmCoreInstance2["TmCore instance<br/>with API storage"]
    end
    
    AuthManager --> Context
    Context --> ApiStorage
    AuthDomain --> OAuth
    OAuth --> TokenManager
    TokenManager --> AuthManager
    CreateTmCore2 --> TmCoreInstance2
    TmCoreInstance2 --> ApiStorage
```

**Sources:** [scripts/modules/commands.js:164-192](), [scripts/modules/ui.js:85-104](), [scripts/init.js:20-21]()

---

## Tagged Task Lists

Tagged task lists enable context-specific task management by maintaining separate, isolated lists of tasks for different features, branches, or experiments.

### Tag Structure

Task Master supports **tagged task lists** for multi-context task management [.cursor/rules/taskmaster.mdc:14-14](). Existing projects are migrated to a default "master" tag. Most commands support a `--tag <name>` flag to specify which context to operate on [.cursor/rules/taskmaster.mdc:14-14]().

### Tag State Management

The current active tag and mappings are tracked in the state file [scripts/init.js:216-231]().

**Tag Operations:**

Title: Tag Management System
```mermaid
graph LR
    subgraph "Tag Management Functions"
        CreateTag["createTag()<br/>scripts/modules/task-manager/tag-management.js"]
        UseTag["useTag()<br/>updates currentTag"]
        CopyTag["copyTag()<br/>duplicates task list"]
        DeleteTag["deleteTag()<br/>removes tag"]
        RenameTag["renameTag()<br/>preserves data"]
    end
    
    subgraph "MCP Tools"
        AddTagTool["add_tag MCP tool"]
        UseTagTool["use_tag MCP tool"]
        ListTagsTool["list_tags MCP tool"]
    end
    
    subgraph "CLI Commands"
        TagsCommand["task-master tags<br/>scripts/modules/commands.js"]
    end
    
    CreateTag --> AddTagTool
    UseTag --> UseTagTool
    TagsCommand --> CreateTag
    TagsCommand --> UseTag
```

**Sources:** [scripts/modules/task-manager/tag-management.js:50-64](), [scripts/modules/commands.js:57-64](), [.cursor/rules/taskmaster.mdc:14-14]()

---

## AI-Driven Workflows

Task Master integrates AI processing throughout the task lifecycle to automate task generation, breakdown, and analysis.

### Role-Based Model Configuration

Task Master uses three roles for AI models [.cursor/rules/taskmaster.mdc:64-67]():
- **Main model:** Primary model for task generation and updates.
- **Research model:** Model for research-backed operations (e.g., Perplexity).
- **Fallback model:** Model to use if the primary fails.

### AI-Powered Commands

| Command | MCP Tool | AI Function | Code Path |
|---------|----------|-------------|-----------|
| `parse-prd` | `parse_prd` | Generate tasks from PRD text | [scripts/modules/task-manager/parse-prd/index.js]() |
| `expand` | `expand_task` | Break task into subtasks | [scripts/modules/task-manager/expand-task.js]() |
| `analyze-complexity`| `analyze_project_complexity` | Score task complexity | [scripts/modules/task-manager/analyze-task-complexity.js]() |
| `research` | `research` | Web-enabled research query | [scripts/modules/task-manager/research.js]() |

**Sources:** [scripts/modules/task-manager.js:37-65](), [.cursor/rules/taskmaster.mdc:12-12](), [README.md:76-94]()

---

## Dependency Management

Tasks can depend on other tasks, creating a directed acyclic graph (DAG) that determines task execution order.

### Dependency Structure

Dependencies are stored as IDs within the task object [README-task-master.md:117-117](). A task is considered "ready" only when its prerequisite tasks are completed [README-task-master.md:118-119]().

### Dependency Operations

Title: Dependency Logic Flow
```mermaid
graph TB
    subgraph "Dependency Functions"
        AddDep["addDependency()<br/>scripts/modules/dependency-manager.js"]
        RemoveDep["removeDependency()"]
        ValidateDeps["validateDependenciesCommand()"]
        FixDeps["fixDependenciesCommand()"]
    end
    
    subgraph "CLI Commands"
        AddDepCmd["task-master add-dependency"]
        ValidateCmd["task-master validate-dependencies"]
        FixCmd["task-master fix-dependencies"]
    end
    
    AddDepCmd --> AddDep
    ValidateCmd --> ValidateDeps
    FixCmd --> FixDeps
```

**Sources:** [scripts/modules/dependency-manager.js:67-71](), [scripts/modules/task-manager.js:51-56](), [README-task-master.md:117-119]()

---

## MCP (Model Context Protocol)

Task Master implements the Model Context Protocol to enable AI assistants to interact with tasks programmatically.

### MCP Server Architecture

The MCP server uses `FastMCP` and exposes tools defined in the registry [mcp-server/src/tools/index.js:36-40](). It supports selective tool loading via the `TASK_MASTER_TOOLS` environment variable [mcp-server/src/tools/index.js:20-31]().

**Tool Sets:**
- **core:** Essential tools (7 tools) [manifest.json:54-54]()
- **standard:** Common development tools (15 tools) [manifest.json:54-54]()
- **all:** Full capability set (44+ tools) [manifest.json:54-54]()

Title: MCP Tool Registration Flow
```mermaid
graph TB
    subgraph "MCP Server"
        MCPServer["mcp-server.js"]
        Registry["tool-registry.js"]
    end
    
    subgraph "Tool Loading"
        EnvVar["TASK_MASTER_TOOLS"]
        RegisterFunc["registerTaskMasterTools()"]
    end
    
    subgraph "Core Implementation"
        DirectFunctions["mcp-server/src/core/task-master-core.js"]
    end
    
    MCPServer --> Registry
    Registry --> EnvVar
    EnvVar --> RegisterFunc
    RegisterFunc --> DirectFunctions
```

**Sources:** [mcp-server/src/tools/index.js:1-31](), [manifest.json:51-57](), [mcp-server/src/core/task-master-core.js:1-40]()

---

## Project Initialization

The `task-master init` command sets up the Task Master project structure.

### Created File Structure

[scripts/init.js:44-55]() defines the key paths created during initialization:
- `.taskmaster/config.json`: Project configuration.
- `.taskmaster/state.json`: Tag management state.
- `.taskmaster/tasks/`: Directory for task storage.
- `.taskmaster/templates/`: Example PRDs and templates.
- `.taskmaster/reports/`: Complexity and research reports.

### Initialization Flow

Title: Project Initialization Sequence
```mermaid
sequenceDiagram
    participant User
    participant Init as scripts/init.js
    participant FS as File System
    
    User->>Init: task-master init
    Init->>FS: ensureDirectoryExists(.taskmaster)
    Init->>FS: createInitialStateFile()
    Init->>FS: manageGitignoreFile()
    Init->>FS: addShellAliases()
    Init-->>User: Success
```

**Sources:** [scripts/init.js:119-125](), [scripts/init.js:129-141](), [scripts/init.js:216-224](), [src/constants/paths.js:45-55]()

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [apps/cli/CHANGELOG.md](apps/cli/CHANGELOG.md)
- [apps/cli/package.json](apps/cli/package.json)
- [apps/docs/CHANGELOG.md](apps/docs/CHANGELOG.md)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/extension/CHANGELOG.md](apps/extension/CHANGELOG.md)
- [apps/extension/package.json](apps/extension/package.json)
- [apps/mcp/CHANGELOG.md](apps/mcp/CHANGELOG.md)
- [apps/mcp/package.json](apps/mcp/package.json)
- [apps/mcp/tests/integration/tools/generate.tool.test.ts](apps/mcp/tests/integration/tools/generate.tool.test.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/ai-sdk-provider-grok-cli/CHANGELOG.md](packages/ai-sdk-provider-grok-cli/CHANGELOG.md)
- [packages/build-config/CHANGELOG.md](packages/build-config/CHANGELOG.md)
- [packages/build-config/package.json](packages/build-config/package.json)
- [packages/claude-code-plugin/CHANGELOG.md](packages/claude-code-plugin/CHANGELOG.md)
- [packages/claude-code-plugin/package.json](packages/claude-code-plugin/package.json)
- [packages/tm-bridge/CHANGELOG.md](packages/tm-bridge/CHANGELOG.md)
- [packages/tm-core/CHANGELOG.md](packages/tm-core/CHANGELOG.md)
- [packages/tm-core/package.json](packages/tm-core/package.json)
- [packages/tm-core/src/modules/config/managers/config-manager.spec.ts](packages/tm-core/src/modules/config/managers/config-manager.spec.ts)
- [packages/tm-core/src/modules/config/services/config-loader.service.spec.ts](packages/tm-core/src/modules/config/services/config-loader.service.spec.ts)
- [packages/tm-core/src/modules/config/services/runtime-state-manager.service.spec.ts](packages/tm-core/src/modules/config/services/runtime-state-manager.service.spec.ts)
- [packages/tm-core/src/modules/loop/loop-domain.spec.ts](packages/tm-core/src/modules/loop/loop-domain.spec.ts)
- [packages/tm-core/src/modules/tasks/validation/task-id.ts](packages/tm-core/src/modules/tasks/validation/task-id.ts)
- [turbo.json](turbo.json)

</details>



This document describes the monorepo organization of the Task Master AI codebase, including workspace layout, package structure, dependency relationships, and build artifact generation. Task Master AI is architected as a modular system where core logic is decoupled from specific interfaces (CLI, MCP, VS Code).

## Overview

Task Master AI is organized as an npm monorepo using workspaces, with applications in `apps/*`, shared libraries in `packages/*`, and a root package that serves as the primary distribution artifact. The workspace configuration uses npm workspaces for dependency management and Turbo for build orchestration.

**Sources:** [package.json:16]()

## Workspace Layout

The monorepo follows a standard workspace pattern with separate directories for applications and packages:

```mermaid
graph TB
    subgraph "Root Workspace"
        ROOT["task-master-ai<br/>v0.43.1<br/>Root Package"]
        WORKSPACES["workspaces:<br/>['apps/*', 'packages/*', '.']"]
    end
    
    subgraph "apps/* - User-Facing Applications"
        CLI["@tm/cli<br/>CLI Application"]
        MCP["@tm/mcp<br/>MCP Server"]
        EXT["extension<br/>VS Code Extension"]
        DOCS["docs<br/>Documentation"]
    end
    
    subgraph "packages/* - Shared Libraries"
        CORE["@tm/core<br/>Core Business Logic"]
        BUILD["@tm/build-config<br/>Build Tooling"]
        BRIDGE["@tm/tm-bridge<br/>Bridge Interface"]
        PROFILES["@tm/tm-profiles<br/>Profile Management"]
        CP["@tm/claude-code-plugin<br/>Claude Code Plugin"]
    end
    
    subgraph "Distribution Artifacts"
        DIST_CLI["dist/task-master.js<br/>CLI Bundle"]
        DIST_MCP["dist/mcp-server.js<br/>MCP Server Bundle"]
        MCPB["taskmaster.mcpb<br/>MCPB Bundle"]
    end
    
    ROOT --> CLI
    ROOT --> MCP
    ROOT --> EXT
    ROOT --> DOCS
    ROOT --> CORE
    ROOT --> BUILD
    ROOT --> CP
    
    CLI --> CORE
    MCP --> CORE
    EXT --> CORE
    
    CLI --> DIST_CLI
    MCP --> DIST_MCP
    MCP --> MCPB
```

**Sources:** [package.json:2-16](), [apps/cli/package.json:1-3](), [apps/extension/package.json:1-6](), [apps/docs/package.json:1-5](), [packages/tm-core/package.json:1-4]()

## Package Scoping Strategy

The monorepo uses a mixed scoping strategy where core packages use the `@tm/` scope while user-facing applications may remain unscoped or use specific naming conventions for their respective marketplaces:

| Package Type | Scope | Example | Rationale |
|-------------|-------|---------|-----------|
| Core Library | `@tm/core` | Business logic, storage, auth | Internal shared dependency |
| CLI App | `@tm/cli` | Command-line interface | Internal workspace package |
| Build Config | `@tm/build-config` | Shared build tooling | Internal workspace package |
| Bridge | `@tm/tm-bridge` | Cross-package communication | Internal shared dependency |
| VS Code Extension | `extension` | VS Code marketplace package | Unscoped for marketplace |
| Documentation | `docs` | Mintlify documentation | Unscoped, not published |
| Root Package | `task-master-ai` | Published npm package | Public distribution |

The root package `task-master-ai` is the primary published artifact. All `@tm/*` scoped packages are used as internal dependencies.

**Sources:** [package.json:2](), [apps/cli/package.json:2](), [apps/extension/package.json:2-3](), [packages/tm-core/package.json:2](), [packages/build-config/package.json:2]()

## Dependency Relationships

Applications depend on shared packages, with `@tm/core` serving as the central engine. The dependency flow moves from high-level interfaces down to low-level business logic.

```mermaid
graph LR
    subgraph "External SDKs"
        AI_SDK["Vercel AI SDK<br/>@ai-sdk/*"]
        DB_SDK["Supabase SDK<br/>@supabase/supabase-js"]
    end
    
    subgraph "Shared Packages"
        CORE["@tm/core<br/>Task Engine"]
        BUILD["@tm/build-config<br/>TSDown Base"]
    end
    
    subgraph "Applications"
        CLI["@tm/cli<br/>Commander.js"]
        MCP["@tm/mcp<br/>FastMCP"]
        EXT["extension<br/>VS Code Webview"]
    end
    
    CLI -->|"uses"| CORE
    MCP -->|"uses"| CORE
    EXT -->|"uses"| CORE
    
    CORE -->|"imports"| AI_SDK
    CORE -->|"imports"| DB_SDK
    
    CLI -->|"builds with"| BUILD
    MCP -->|"builds with"| BUILD
```

**CLI Dependencies:**
- `@tm/core`: Orchestrates task operations. [apps/cli/package.json:123]()
- `commander`: Handles CLI routing and arguments. [apps/cli/package.json:128]()
- `inquirer`: Interactive prompts for user input. [apps/cli/package.json:131]()

**MCP Dependencies:**
- `@tm/core`: Provides the logic for MCP tools.
- `fastmcp`: High-level framework for building MCP servers. [package.json:100]()

**Extension Dependencies:**
- `@tm/core`: Used for local state management and type definitions.
- `task-master-ai`: Used to launch the MCP server as a backend. [apps/extension/package.json:278]()

**Sources:** [apps/cli/package.json:24-37](), [package.json:63-125](), [apps/extension/package.json:227-241]()

## Binary Distribution

The root package defines multiple binary entry points. This allows the same package to function as a CLI tool or an MCP server depending on the command invoked.

```javascript
{
  "bin": {
    "task-master": "dist/task-master.js",
    "task-master-mcp": "dist/mcp-server.js",
    "task-master-ai": "dist/mcp-server.js"
  }
}
```

| Binary | Source | Purpose |
|--------|--------|---------|
| `task-master` | CLI app | Human-facing terminal interface. |
| `task-master-mcp` | MCP server | Legacy alias for AI agent integration. |
| `task-master-ai` | MCP server | Primary entry point for AI agents (Claude, Cursor). |

**Sources:** [package.json:7-11]()

## Build System Organization

The monorepo uses `turbo` for task orchestration and `tsdown` (a wrapper around `tsup`) for bundling.

```mermaid
graph TD
    subgraph "Build Pipeline"
        BC["@tm/build-config"]
        TC["@tm/core"]
        ROOT["task-master-ai (Root)"]
    end

    BC -->|"Pre-requisite"| TC
    TC -->|"Pre-requisite"| ROOT
    
    ROOT -->|"bundles CLI"| D_CLI["dist/task-master.js"]
    ROOT -->|"bundles MCP"| D_MCP["dist/mcp-server.js"]
    
    subgraph "Scripts"
        S_BUILD["npm run build"]
        S_TURBO["npm run turbo:build"]
    end
    
    S_BUILD -->|"executes"| TSDOWN["tsdown"]
    S_TURBO -->|"executes"| TURBO["turbo build"]
```

**Key Build Scripts:**
- `build`: Production build using `tsdown` to create standalone JS files. [package.json:18]()
- `turbo:build`: Runs builds across all workspaces with caching. [package.json:21]()
- `build:build-config`: Compiles shared build settings first. [package.json:26]()
- `postpack`: Ensures binaries have correct execution permissions. [package.json:36]()

**Sources:** [package.json:17-48](), [packages/build-config/package.json:18-22]()

## Shared Package Roles

### @tm/core
The heart of the system. It contains the data models, storage adapters (File/Supabase), and AI service integration. It exports modules for tasks, config, auth, and providers.
**Sources:** [packages/tm-core/package.json:8-21]()

### @tm/build-config
Centralizes TypeScript and bundling configurations to ensure consistency across the monorepo. It exports a base `tsdown` configuration.
**Sources:** [packages/build-config/package.json:6-13]()

### @tm/claude-code-plugin
Contains integration logic specifically for Anthropic's Claude Code, including custom slash commands and tool definitions.
**Sources:** [package.json:85](), [packages/claude-code-plugin/package.json:2]()

## Distribution Artifacts

The monorepo generates three primary distribution artifacts:

1.  **CLI Bundle (`dist/task-master.js`)**: A single-file executable for the terminal.
2.  **MCP Server Bundle (`dist/mcp-server.js`)**: A single-file executable implementing the Model Context Protocol.
3.  **MCPB Bundle (`taskmaster.mcpb`)**: A bundle containing `manifest.json` and `icon.png` for direct installation in Claude Desktop.

**Sources:** [package.json:142-148](), [CHANGELOG.md:13-18]()

## Versioning Strategy

The monorepo uses `changesets` for version management.
- `npm run changeset`: Documents a new change. [package.json:37]()
- `npm run version`: Bumps versions across the workspace and updates changelogs. [package.json:39]()
- `npm run release`: Orchestrates the final publication process. [package.json:40]()

**Sources:** [package.json:37-41]()

---

# Page: System Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/package.json](apps/cli/package.json)
- [apps/cli/src/index.ts](apps/cli/src/index.ts)
- [apps/mcp/package.json](apps/mcp/package.json)
- [apps/mcp/tests/integration/tools/generate.tool.test.ts](apps/mcp/tests/integration/tools/generate.tool.test.ts)
- [mcp-server/server.js](mcp-server/server.js)
- [mcp-server/src/index.js](mcp-server/src/index.js)
- [mcp-server/src/logger.js](mcp-server/src/logger.js)
- [packages/build-config/package.json](packages/build-config/package.json)
- [packages/tm-core/package.json](packages/tm-core/package.json)
- [packages/tm-core/src/modules/config/managers/config-manager.spec.ts](packages/tm-core/src/modules/config/managers/config-manager.spec.ts)
- [packages/tm-core/src/modules/config/services/config-loader.service.spec.ts](packages/tm-core/src/modules/config/services/config-loader.service.spec.ts)
- [packages/tm-core/src/modules/config/services/runtime-state-manager.service.spec.ts](packages/tm-core/src/modules/config/services/runtime-state-manager.service.spec.ts)
- [packages/tm-core/src/modules/loop/loop-domain.spec.ts](packages/tm-core/src/modules/loop/loop-domain.spec.ts)
- [packages/tm-core/src/modules/tasks/validation/task-id.ts](packages/tm-core/src/modules/tasks/validation/task-id.ts)
- [tests/unit/commands.test.js](tests/unit/commands.test.js)
- [turbo.json](turbo.json)

</details>



This page documents the four major system components that comprise Task Master: the **@tm/core library** (shared TypeScript infrastructure), the **CLI Application** (command-line interface), the **MCP Server** (AI assistant integration), and the **VS Code Extension** (visual task board).

## Architectural Overview

Task Master uses a **monorepo architecture** managed by Turbo, where specialized applications (CLI, MCP, Extension) consume a shared core library (`@tm/core`). This ensures consistent task logic, storage handling, and AI provider integration across all interfaces.

### Component Dependency Graph

```mermaid
graph TB
    subgraph "UserInterfaces"
        CLI["CLI Application<br/>@tm/cli<br/>apps/cli/"]
        VSCode["VS Code Extension<br/>apps/extension//"]
    end
    
    subgraph "IntegrationLayer"
        MCPApp["MCP Server<br/>@tm/mcp<br/>apps/mcp/"]
        LegacyMCP["Legacy MCP Server<br/>mcp-server/"]
    end
    
    subgraph "CoreLogic"
        CoreLib["@tm/core Library<br/>packages/tm-core/"]
    end
    
    subgraph "ExternalServices"
        Supabase["Supabase<br/>Auth & Storage"]
        AIProviders["AI Provider APIs<br/>Anthropic, OpenAI, etc."]
    end
    
    CLI --> CoreLib
    VSCode --> LegacyMCP
    MCPApp --> CoreLib
    LegacyMCP --> CoreLib
    
    CoreLib --> Supabase
    CoreLib --> AIProviders
```

**Key Architectural Characteristics:**
*   **Unified Logic**: Business logic for task CRUD, PRD parsing, and complexity analysis resides in `@tm/core` or shared scripts [packages/tm-core/package.json:4-15]().
*   **Dual Execution**: Support for both standard CLI workflows and Model Context Protocol (MCP) for AI agents [apps/mcp/package.json:3-4]().
*   **Storage Abstraction**: Automatic switching between local `tasks.json` and Supabase-backed API storage [packages/tm-core/package.json:12-36]().

**Sources:** [packages/tm-core/package.json](), [apps/cli/package.json](), [apps/mcp/package.json](), [turbo.json:1-10]()

## @tm/core Library

The `@tm/core` package is the foundational library providing shared TypeScript infrastructure. It encapsulates authentication, storage, configuration, and the primary service layer.

### Core Library Structure

| Module | Export Path | Responsibility |
| :--- | :--- | :--- |
| **Auth** | `./auth` | Manages OAuth flows and credential storage [packages/tm-core/package.json:11]() |
| **Storage** | `./storage` | Implements file-based and API-based persistence [packages/tm-core/package.json:12]() |
| **Services** | `./services` | High-level domain logic (e.g., TaskMasterCore) [packages/tm-core/package.json:15]() |
| **Providers** | `./providers` | AI model provider abstractions [packages/tm-core/package.json:14]() |
| **Types** | `./types` | Shared Zod schemas and TypeScript interfaces [packages/tm-core/package.json:18]() |

### Task ID Validation Logic
The core library provides strict validation for task identifiers across different storage modes.
*   **Local Storage**: Supports hierarchical IDs like `1`, `1.2`, `1.2.3` [packages/tm-core/src/modules/tasks/validation/task-id.ts:7-10]().
*   **API Storage**: Supports alphanumeric project prefixes like `HAM-1` or `PROJ-456` [packages/tm-core/src/modules/tasks/validation/task-id.ts:12-15]().

**Sources:** [packages/tm-core/package.json:8-21](), [packages/tm-core/src/modules/tasks/validation/task-id.ts:25-31]()

## CLI Application

The CLI (`@tm/cli`) provides the primary human interface. It is built using the `commander` framework and organizes functionality into modular command classes.

### Command Registry and UI
The CLI uses a `CommandRegistry` to dynamically load and categorize commands [apps/cli/src/index.ts:20-25]().

```mermaid
graph LR
    subgraph "CLI Presentation"
        Entry["index.ts"]
        UI["ui/index.ts"]
    end
    
    subgraph "Command Modules"
        List["ListTasksCommand"]
        Show["ShowCommand"]
        Loop["LoopCommand"]
        Auth["AuthCommand"]
    end
    
    subgraph "Domain Layer"
        Core["@tm/core"]
    end
    
    Entry --> List
    Entry --> Loop
    List --> UI
    Loop --> Core
    Auth --> Core
```

**Key Commands:**
*   **LoopCommand**: Orchestrates automated AI task execution loops [apps/cli/src/index.ts:17]().
*   **AuthCommand**: Handles user login/logout via `@tm/core/auth` [apps/cli/src/index.ts:10]().
*   **ContextCommand**: Manages active organizations and briefs [apps/cli/src/index.ts:11]().

**Sources:** [apps/cli/package.json:24-37](), [apps/cli/src/index.ts:7-28]()

## MCP Server

The MCP Server (`@tm/mcp`) allows AI agents to "use" Task Master as a toolset. It implements the Model Context Protocol using the `fastmcp` framework [apps/mcp/package.json:26]().

### Tool Registration and Execution
The server exposes core task operations as tools that agents like Claude can call.

| Tool Name | Core Function | Description |
| :--- | :--- | :--- |
| `get_tasks` | `ListTasksCommand` | Fetches tasks for the current context |
| `update_task` | `UpdateTaskById` | Modifies task properties or status |
| `generate` | `TaskFileGenerator` | Creates markdown task files [apps/mcp/tests/integration/tools/generate.tool.test.ts:90-103]() |
| `autopilot` | `AutopilotTool` | Runs TDD-style automated workflows [apps/mcp/package.json:10]() |

### MCP Server Lifecycle
The `TaskMasterMCPServer` class manages the server initialization and connection lifecycle [mcp-server/src/index.js:29-59]().

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant MCP as TaskMasterMCPServer
    participant Fast as FastMCP
    participant Core as @tm/core
    
    MCP->>Fast: new FastMCP(options)
    MCP->>MCP: init()
    MCP->>Fast: registerTaskMasterTools()
    Agent->>Fast: callTool("generate")
    Fast->>Core: execute business logic
    Core-->>Fast: return JSON result
    Fast-->>Agent: structured tool output
```

**Sources:** [mcp-server/src/index.js:64-99](), [apps/mcp/package.json:40-47](), [apps/mcp/tests/integration/tools/generate.tool.test.ts:68-86]()

## VS Code Extension

The VS Code extension provides a visual Kanban board. It acts as a client to the MCP Server, translating UI actions into tool calls.

**Key Features:**
*   **Kanban UI**: Drag-and-drop task status updates.
*   **Real-time Sync**: Uses MCP sampling to stay in sync with the file system or API [mcp-server/src/index.js:132-145]().
*   **Environment Integration**: Loads project-specific `.env` files for AI provider keys [mcp-server/src/index.js:17-20]().

**Sources:** [apps/mcp/package.json:4-11](), [mcp-server/src/index.js:104-127]()

---

# Page: Operating Modes

# Operating Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/src/commands/briefs.command.ts](apps/cli/src/commands/briefs.command.ts)
- [apps/cli/src/commands/context.command.ts](apps/cli/src/commands/context.command.ts)
- [apps/cli/src/commands/export.command.ts](apps/cli/src/commands/export.command.ts)
- [apps/cli/src/utils/org-selection.ts](apps/cli/src/utils/org-selection.ts)
- [bin/task-master.js](bin/task-master.js)
- [mcp-server/src/core/task-master-core.js](mcp-server/src/core/task-master-core.js)
- [mcp-server/src/tools/index.js](mcp-server/src/tools/index.js)
- [packages/tm-core/tsconfig.json](packages/tm-core/tsconfig.json)
- [scripts/modules/commands.js](scripts/modules/commands.js)
- [scripts/modules/task-manager.js](scripts/modules/task-manager.js)
- [scripts/modules/ui.js](scripts/modules/ui.js)

</details>



Task Master AI operates in two distinct modes that determine how tasks are stored, managed, and accessed: **Solo Mode** (local file-based storage) and **Team Mode** (cloud-based storage via Hamster). This page explains the architectural differences between these modes, their configuration requirements, and guidelines for selecting the appropriate mode for your workflow.

---

## Operating Mode Overview

The operating mode is selected during project initialization via the `task-master init` command and is stored in `.taskmaster/config.json` as `storage.operatingMode`. The two modes differ fundamentally in where tasks are stored, how AI inference is handled, and what collaboration features are available.

**Solo Mode** (`operatingMode: 'solo'`):
- Tasks stored locally in `.taskmaster/tasks.json` [scripts/modules/ui.js:18-19]()
- Requires local AI API keys [scripts/modules/config-manager.js:82-83]()
- Individual developer workflow
- Optional Git versioning
- Full offline capability

**Team Mode** (`operatingMode: 'team'`):
- Tasks stored in Hamster cloud (Supabase backend)
- AI inference handled by Hamster (no local API keys needed) [scripts/modules/commands.js:249-257]()
- Multi-user collaboration
- Real-time sync across devices
- Brief-based organization [apps/cli/src/commands/briefs.command.ts:38-51]()

### Mode Selection Flow

The `initializeProject` function handles the branching logic for mode selection during the `init` process.

**Diagram: Initialization Logic**
```mermaid
graph TD
    INIT["initializeProject()"]
    INIT --> PROMPT["promptStorageSelection()"]
    
    PROMPT --> CHOICE{"User Selection"}
    
    CHOICE -->|"Local"| SOLO_CONFIG["updateStorageConfig()<br/>type: 'file'<br/>operatingMode: 'solo'"]
    CHOICE -->|"Cloud"| AUTH_FLOW["AuthManager.login()"]
    
    AUTH_FLOW --> ORG_SELECT["ensureOrgSelected()"]
    ORG_SELECT --> TEAM_CONFIG["updateStorageConfig()<br/>type: 'api'<br/>operatingMode: 'team'"]
    
    SOLO_CONFIG --> GIT_PROMPT{"Store in Git?"}
    GIT_PROMPT -->|Yes| GIT_TRACK["tasks.json tracked"]
    GIT_PROMPT -->|No| GIT_IGNORE["tasks.json in .gitignore"]
    
    TEAM_CONFIG --> SKIP_GIT["Skip Git prompt<br/>Tasks in cloud"]
    
    GIT_TRACK --> MODEL_SETUP["task-master models --setup"]
    GIT_IGNORE --> MODEL_SETUP
    SKIP_GIT --> CLOUD_READY["AI managed by Hamster"]
```
**Sources:** [scripts/modules/commands.js:158-158](), [apps/cli/src/utils/org-selection.ts:56-159](), [scripts/modules/commands.js:164-192]()

---

## Solo Mode Architecture

Solo Mode is designed for individual developers who want full control over their task management system with local storage. Tasks are stored as JSON files in the project directory, and all AI operations require locally configured API keys.

### Storage Configuration

In Solo Mode, the configuration in `.taskmaster/config.json` uses the `file` storage type. Task data is stored in `.taskmaster/tasks.json` using the tagged task system, where each key represents a tag (e.g., `master`, `feature-auth`).

### File Storage Implementation

**Diagram: Solo Mode Data Flow**
```mermaid
graph TB
    subgraph "Solo Mode Components"
        CLI["scripts/modules/commands.js"]
        MCP["mcp-server/src/tools/index.js"]
        CORE["@tm/core createTmCore"]
    end
    
    subgraph "Storage Layer"
        FILE_STORAGE["packages/tm-core FileStorage"]
        LOCK["withFileLock()"]
    end
    
    subgraph "File System"
        TASKS_JSON[".taskmaster/tasks.json"]
        STATE_JSON[".taskmaster/state.json"]
        CONFIG_JSON[".taskmaster/config.json"]
    end
    
    subgraph "AI Services"
        AI_UNIFIED["ai-services-unified.js"]
        ENV_KEYS[".env"]
    end
    
    CLI --> CORE
    MCP --> CORE
    CORE --> FILE_STORAGE
    
    FILE_STORAGE --> LOCK
    LOCK --> TASKS_JSON
    LOCK --> STATE_JSON
    FILE_STORAGE --> CONFIG_JSON
    
    CORE --> AI_UNIFIED
    AI_UNIFIED --> ENV_KEYS
```
**Sources:** [scripts/modules/commands.js:95-99](), [scripts/modules/ui.js:16-19](), [scripts/modules/config-manager.js:76-85]()

### Solo Mode Features

- **File Storage:** Local JSON files with a locking mechanism to prevent concurrent write conflicts.
- **AI Configuration:** Users must provide their own keys for providers like Anthropic or OpenAI [scripts/modules/commands.js:50-55]().
- **Tag Management:** Supports separate task lists per tag (e.g., `tm tags use feature-x`) [scripts/modules/commands.js:57-64]().
- **Offline Capability:** All operations work without network except for AI-powered commands like `expand` or `parse-prd`.

---

## Team Mode Architecture

Team Mode integrates with the Hamster cloud platform. Tasks are stored in a managed backend, and AI inference is handled by Hamster's infrastructure, eliminating the need for local API key configuration.

### Storage Configuration

In Team Mode, the storage type is set to `api`. Authentication and context (Org ID, Brief ID) are managed by the `AuthManager` singleton [scripts/modules/commands.js:95-96]().

### API Storage Implementation

**Diagram: Team Mode Data Flow**
```mermaid
graph TB
    subgraph "Team Mode Components"
        CLI_CMD["apps/cli/src/commands/context.command.ts"]
        BRIEFS_CMD["apps/cli/src/commands/briefs.command.ts"]
        CORE["@tm/core TmCore"]
    end
    
    subgraph "Authentication Layer"
        AUTH_MGR["AuthManager.getInstance()"]
        CONTEXT["UserContext"]
    end
    
    subgraph "Storage Layer"
        API_STORAGE["packages/tm-core ApiStorage"]
    end
    
    subgraph "Hamster Cloud"
        API_ENDPOINT["tryhamster.com/api"]
        BRIEF_SVC["Brief Service"]
        AI_MANAGED["Managed AI Inference"]
    end
    
    CLI_CMD --> CORE
    BRIEFS_CMD --> CORE
    CORE --> AUTH_MGR
    AUTH_MGR --> CONTEXT
    
    CORE --> API_STORAGE
    API_STORAGE -->|"HTTP Bearer Token"| API_ENDPOINT
    API_ENDPOINT --> BRIEF_SVC
    BRIEF_SVC --> AI_MANAGED
```
**Sources:** [apps/cli/src/commands/context.command.ts:39-48](), [apps/cli/src/commands/briefs.command.ts:38-47](), [scripts/modules/commands.js:164-192]()

### Team Mode Features

- **Brief-Based Organization:** Tasks are organized into "Briefs" [apps/cli/src/commands/briefs.command.ts:35-37]().
- **Managed AI:** AI operations are performed by the Hamster backend; users do not need local API keys [scripts/modules/commands.js:249-257]().
- **Collaboration:** Real-time sync and team invitations [apps/cli/src/commands/export.command.ts:98-101]().
- **Context Management:** Commands like `tm context org` and `tm context brief` allow switching between workspaces [apps/cli/src/commands/context.command.ts:79-102]().

---

## Mode Detection and Switching

The system uses `isConnectedToHamster()` to detect the current operating mode by checking for a `briefId` in the `AuthManager` context or checking the `storage.type` in the config [scripts/modules/commands.js:164-192]().

### Context-Aware Command Behavior

The CLI adapts its UI and allowed commands based on the mode:

- **Indicator:** The `displayCurrentTagIndicator` function shows `[tag] <name>` for Solo mode and `[brief] <name> (<id>)` for Team mode [scripts/modules/ui.js:113-123]().
- **Command Restrictions:** Certain commands are restricted to local-only use via `LOCAL_ONLY_COMMANDS` [scripts/modules/commands.js:74]().
- **PRD Parsing:** When running `parse-prd`, the CLI may prompt the user to "Bring it to Hamster" for collaborative management versus parsing locally to a JSON file [scripts/modules/commands.js:199-270]().

### Feature Availability Matrix

| Feature | Solo Mode | Team Mode | Implementation Reference |
| :--- | :--- | :--- | :--- |
| **Storage** | Local `tasks.json` | Cloud API | [scripts/modules/ui.js:18-19]() |
| **AI Keys** | User-provided | Managed by Hamster | [scripts/modules/commands.js:255-257]() |
| **Context** | Tags | Briefs/Orgs | [apps/cli/src/commands/context.command.ts:55-59]() |
| **Auth** | None | OAuth/MFA | [apps/cli/src/commands/context.command.ts:152-163]() |
| **Git** | Optional tracking | N/A (Cloud) | [scripts/modules/commands.js:228-233]() |

**Sources:** [scripts/modules/commands.js:164-192](), [scripts/modules/ui.js:113-123](), [apps/cli/src/commands/context.command.ts:51-54]()

---

# Page: Data Flow and Storage

# Data Flow and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/sync-manifest-version.mjs](.github/scripts/sync-manifest-version.mjs)
- [.mcpbignore](.mcpbignore)
- [apps/cli/src/ui/components/index.ts](apps/cli/src/ui/components/index.ts)
- [apps/cli/src/ui/components/watch-footer.component.ts](apps/cli/src/ui/components/watch-footer.component.ts)
- [apps/docs/capabilities/cli-root-commands.mdx](apps/docs/capabilities/cli-root-commands.mdx)
- [apps/docs/capabilities/task-structure.mdx](apps/docs/capabilities/task-structure.mdx)
- [apps/docs/command-reference.mdx](apps/docs/command-reference.mdx)
- [apps/mcp/src/shared/utils.ts](apps/mcp/src/shared/utils.ts)
- [icon.png](icon.png)
- [manifest.json](manifest.json)
- [packages/tm-bridge/package.json](packages/tm-bridge/package.json)
- [packages/tm-bridge/src/expand-bridge.ts](packages/tm-bridge/src/expand-bridge.ts)
- [packages/tm-bridge/src/index.ts](packages/tm-bridge/src/index.ts)
- [packages/tm-bridge/src/update-bridge.ts](packages/tm-bridge/src/update-bridge.ts)
- [packages/tm-core/src/common/interfaces/storage.interface.ts](packages/tm-core/src/common/interfaces/storage.interface.ts)
- [packages/tm-core/src/common/types/index.ts](packages/tm-core/src/common/types/index.ts)
- [packages/tm-core/src/modules/integration/services/task-expansion.service.ts](packages/tm-core/src/modules/integration/services/task-expansion.service.ts)
- [packages/tm-core/src/modules/integration/services/task-retrieval.service.ts](packages/tm-core/src/modules/integration/services/task-retrieval.service.ts)
- [packages/tm-core/src/modules/storage/adapters/api-storage.ts](packages/tm-core/src/modules/storage/adapters/api-storage.ts)
- [packages/tm-core/src/modules/storage/adapters/file-storage/file-operations.spec.ts](packages/tm-core/src/modules/storage/adapters/file-storage/file-operations.spec.ts)
- [packages/tm-core/src/modules/storage/adapters/file-storage/file-operations.ts](packages/tm-core/src/modules/storage/adapters/file-storage/file-operations.ts)
- [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts](packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts)
- [packages/tm-core/src/modules/tasks/entities/task.entity.spec.ts](packages/tm-core/src/modules/tasks/entities/task.entity.spec.ts)
- [packages/tm-core/src/modules/tasks/services/task-file-generator.service.spec.ts](packages/tm-core/src/modules/tasks/services/task-file-generator.service.spec.ts)
- [packages/tm-core/src/modules/tasks/tasks-domain.ts](packages/tm-core/src/modules/tasks/tasks-domain.ts)
- [packages/tm-core/tests/integration/storage/task-metadata-extraction.test.ts](packages/tm-core/tests/integration/storage/task-metadata-extraction.test.ts)
- [scripts/modules/utils.js](scripts/modules/utils.js)
- [taskmaster.mcpb](taskmaster.mcpb)
- [tests/unit/file-locking.test.js](tests/unit/file-locking.test.js)

</details>



## Purpose and Scope

This document describes the data storage architecture, data flow patterns, and state management systems in Task Master. It covers the storage abstraction layer, file-based storage with its locking mechanisms, API-based storage for team collaboration, and the tagged task system's data structure.

- **Storage abstraction layer** and dual storage modes (file-based and API-based).
- **File storage structure** including atomic operations, file locking, and tag-aware organization.
- **API storage integration** with Hamster/Supabase for real-time team collaboration.
- **Data flow patterns** for read/write operations across storage types.
- **Context and state management** for tracking user workspace and tag selections.

---

## Storage Architecture Overview

Task Master implements a dual storage architecture using the `IStorage` interface [packages/tm-core/src/common/interfaces/storage.interface.ts:12-19](). This abstraction allows the system to switch between `FileStorage` [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:33-33]() and `ApiStorage` [packages/tm-core/src/modules/storage/adapters/api-storage.ts]() transparently.

### Storage Abstraction Layer

```mermaid
graph TB
    subgraph "Presentation Layer"
        CLI["CLI Commands"]
        MCP["MCP Server"]
        VSCode["VS Code Extension"]
    end
    
    subgraph "Business Logic (@tm/core)"
        TmCore["TmCore Facade"]
        TaskService["TaskService"]
        StorageInterface["IStorage Interface"]
    end
    
    subgraph "Storage Implementations"
        FileStorage["FileStorage<br/>.taskmaster/tasks.json"]
        APIStorage["APIStorage<br/>Supabase/Hamster"]
    end
    
    subgraph "Data Stores"
        LocalFiles["Local Files<br/>tasks.json<br/>state.json"]
        SupabaseDB["Supabase Database<br/>tasks table"]
    end
    
    CLI --> TmCore
    MCP --> TmCore
    VSCode --> TmCore
    
    TmCore --> TaskService
    TaskService --> StorageInterface
    
    StorageInterface --> FileStorage
    StorageInterface --> APIStorage
    
    FileStorage --> LocalFiles
    APIStorage --> SupabaseDB
```

**Sources:** [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:33-44](), [packages/tm-core/src/common/interfaces/storage.interface.ts:12-19](), [apps/mcp/src/shared/utils.ts:11-12]()

---

## File Storage (Solo Mode)

File storage persists tasks in a local JSON file (typically `.taskmaster/tasks.json`). It supports multiple "tags," which act as independent task lists or branches within the same project.

### File Locking and Concurrency

To prevent data corruption during concurrent access (e.g., a CLI command and an MCP tool running simultaneously), Task Master implements a file locking mechanism.

- **`withFileLock`**: An asynchronous wrapper that acquires an exclusive `.lock` file before executing a callback [scripts/modules/utils.js:80-180]().
- **`withFileLockSync`**: A synchronous version for compatibility with existing sync code [scripts/modules/utils.js:193-214]().
- **Stale Lock Detection**: Locks older than 10 seconds are considered stale and are safely removed using atomic renames [scripts/modules/utils.js:28-29](), [scripts/modules/utils.js:121-140]().
- **Retry Logic**: The system attempts to acquire a lock up to 5 times with exponential backoff [scripts/modules/utils.js:25-29]().

### Tagged Task Structure

The `tasks.json` file uses a keyed structure where each key is a tag name (defaulting to `master`).

```mermaid
graph LR
    subgraph "tasks.json Data Structure"
        Root["Root Object"]
        TagMaster["'master': { tasks: [], metadata: {} }"]
        TagFeature["'feature-branch': { tasks: [], metadata: {} }"]
        
        Root --> TagMaster
        Root --> TagFeature
    end
    
    subgraph "Task Entity Space"
        TaskObj["Task Object"]
        ID["id: '1'"]
        Title["title: 'Init'"]
        Subtasks["subtasks: []"]
        Metadata["metadata: {}"]
        
        TaskObj --> ID
        TaskObj --> Title
        TaskObj --> Subtasks
        TaskObj --> Metadata
    end

    TagMaster --> TaskObj
```

**Sources:** [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:81-97](), [packages/tm-core/src/common/types/index.ts:196-199](), [scripts/modules/utils.js:109-112]()

---

## API Storage (Team Mode)

API storage integrates with the Hamster platform, mapping local task concepts to Supabase database rows.

### Data Mapping

The `TaskMapper` handles the conversion between database rows and the core `Task` interface [packages/tm-core/tests/integration/storage/task-metadata-extraction.test.ts:12-18]().

| CLI/Core Field | Database Column (tasks table) | Notes |
| :--- | :--- | :--- |
| `id` | `display_id` | e.g., "HAM-1" [packages/tm-core/tests/integration/storage/task-metadata-extraction.test.ts:28-28]() |
| `databaseId` | `id` | UUID primary key [packages/tm-core/src/common/types/index.ts:151-151]() |
| `status` | `status` | Mapped to `TaskStatus` literal [packages/tm-core/src/common/types/index.ts:20-28]() |
| `metadata` | `metadata` | JSONB field for user-defined data [packages/tm-core/src/common/types/index.ts:165-165]() |

**Sources:** [packages/tm-core/src/common/types/index.ts:150-166](), [packages/tm-core/tests/integration/storage/task-metadata-extraction.test.ts:25-39]()

---

## Data Structure: The Task Entity

The `Task` interface is the central data structure used throughout the system.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier (e.g., "1" or "HAM-1") |
| `title` | `string` | Short description of the task |
| `status` | `TaskStatus` | `pending`, `in-progress`, `done`, `deferred`, etc. |
| `dependencies` | `string[]` | List of task IDs that must be completed first |
| `subtasks` | `Subtask[]` | Nested tasks (limited to one level of nesting) |
| `metadata` | `Record` | User-defined data preserved across AI operations |

### Subtask Implementation
Subtasks extend the base `Task` interface but omit the `subtasks` field to prevent deep nesting [packages/tm-core/src/common/types/index.ts:172-176](). In file storage, subtasks are identified using dotted notation (e.g., `1.2` refers to subtask 2 of task 1) [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:165-183]().

**Sources:** [packages/tm-core/src/common/types/index.ts:131-166](), [apps/docs/capabilities/task-structure.mdx:9-22](), [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:161-192]()

---

## Data Flow Patterns

### The BRIDGE Pattern

Task Master uses a bridge pattern to route operations based on the active storage mode. This is particularly evident in commands like `expand-task` or `update-task`.

```mermaid
sequenceDiagram
    participant User as "CLI/MCP User"
    participant Bridge as "@tm/bridge"
    participant TmCore as "@tm/core (TaskService)"
    participant FileStorage as "FileStorage Adapter"
    participant API as "APIStorage (Hamster)"

    User->>Bridge: expand_task(taskId)
    Bridge->>Bridge: Detect Storage Mode
    
    alt isApiStorageActive()
        Bridge->>API: Route to Hamster API
        API-->>Bridge: Return Updated Tasks
    else File Storage
        Bridge->>TmCore: Load Tasks from JSON
        TmCore->>FileStorage: readJson()
        FileStorage-->>TmCore: Task Data
        TmCore->>TmCore: Apply AI Expansion
        TmCore->>FileStorage: writeJson()
    end
    
    Bridge-->>User: Operation Result
```

**Sources:** [packages/tm-bridge/src/expand-bridge.ts](), [packages/tm-bridge/src/update-bridge.ts](), [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:225-230]()

### Atomic Write Flow (File Storage)

To ensure data integrity, `FileStorage` uses `FileOperations` to perform atomic writes.

1. **Lock**: Acquire `.lock` file [scripts/modules/utils.js:113-114]().
2. **Read**: Load existing `tasks.json` [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:129-129]().
3. **Modify**: Update the specific tag's task array in memory [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:245-255]().
4. **Write**: Save the entire structure back to the file [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:260-260]().
5. **Unlock**: Remove the `.lock` file [scripts/modules/utils.js:171-171]().

**Sources:** [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:225-265](), [scripts/modules/utils.js:80-180](), [tests/unit/file-locking.test.js:219-239]()

---

## State and Context Management

The system tracks the user's current working context in `.taskmaster/state.json`.

- **`currentTag`**: The active task list being viewed or modified [apps/mcp/src/shared/utils.ts:113-113]().
- **Project Root Resolution**: The MCP server resolves the project root using a precedence order: environment variables, explicit arguments, or session-based discovery [apps/mcp/src/shared/utils.ts:260-265]().
- **Tag Persistence**: When switching tags via the CLI, the `state.json` is updated to ensure subsequent commands (including MCP tool calls) operate on the correct context [apps/mcp/src/shared/utils.ts:106-120]().

**Sources:** [apps/mcp/src/shared/utils.ts:106-120](), [apps/mcp/src/shared/utils.ts:200-236](), [scripts/modules/utils.js:109-112]()

---

# Page: Authentication and User Context

# Authentication and User Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [apps/cli/src/commands/auth.command.ts](apps/cli/src/commands/auth.command.ts)
- [apps/cli/src/commands/autopilot/finalize.command.ts](apps/cli/src/commands/autopilot/finalize.command.ts)
- [apps/cli/src/utils/auth-guard.ts](apps/cli/src/utils/auth-guard.ts)
- [apps/cli/src/utils/auth-ui.ts](apps/cli/src/utils/auth-ui.ts)
- [apps/cli/src/utils/error-handler.ts](apps/cli/src/utils/error-handler.ts)
- [context7.json](context7.json)
- [packages/tm-bridge/src/bridge-types.ts](packages/tm-bridge/src/bridge-types.ts)
- [packages/tm-core/src/modules/auth/auth-domain.ts](packages/tm-core/src/modules/auth/auth-domain.ts)
- [packages/tm-core/src/modules/auth/index.ts](packages/tm-core/src/modules/auth/index.ts)
- [packages/tm-core/src/modules/auth/managers/auth-manager.spec.ts](packages/tm-core/src/modules/auth/managers/auth-manager.spec.ts)
- [packages/tm-core/src/modules/auth/managers/auth-manager.ts](packages/tm-core/src/modules/auth/managers/auth-manager.ts)
- [packages/tm-core/src/modules/auth/services/oauth-service.ts](packages/tm-core/src/modules/auth/services/oauth-service.ts)
- [packages/tm-core/src/modules/auth/services/session-manager.spec.ts](packages/tm-core/src/modules/auth/services/session-manager.spec.ts)
- [packages/tm-core/src/modules/auth/services/session-manager.ts](packages/tm-core/src/modules/auth/services/session-manager.ts)
- [packages/tm-core/src/modules/auth/types.ts](packages/tm-core/src/modules/auth/types.ts)
- [packages/tm-core/src/modules/auth/utils/auth-error-utils.ts](packages/tm-core/src/modules/auth/utils/auth-error-utils.ts)
- [packages/tm-core/src/modules/auth/utils/cli-crypto.ts](packages/tm-core/src/modules/auth/utils/cli-crypto.ts)
- [packages/tm-core/src/modules/auth/utils/index.ts](packages/tm-core/src/modules/auth/utils/index.ts)
- [packages/tm-core/src/modules/integration/clients/supabase-client.spec.ts](packages/tm-core/src/modules/integration/clients/supabase-client.spec.ts)
- [packages/tm-core/src/modules/integration/clients/supabase-client.ts](packages/tm-core/src/modules/integration/clients/supabase-client.ts)
- [packages/tm-core/src/modules/integration/services/export.service.ts](packages/tm-core/src/modules/integration/services/export.service.ts)
- [packages/tm-core/tsconfig.json](packages/tm-core/tsconfig.json)

</details>



**Purpose**: This document describes the authentication system and user context management in Task Master. It covers the OAuth 2.0 flow with PKCE, credential storage, token refresh mechanisms, and user context (organization and brief selection). Authentication determines whether the system uses local file storage or remote API storage.

For information about storage implementations, see [Data Flow and Storage](#2.3). For API key configuration for AI providers, see [AI Provider Configuration](#7.1).

---

## OAuth 2.0 Authentication Flow

Task Master uses an OAuth 2.0 Authorization Code Flow with PKCE (Proof Key for Code Exchange) and E2E encryption to authenticate with tryhamster.com. 

**Architecture Diagram: OAuth Authentication Components**

```mermaid
graph TB
    subgraph "CLI Layer"
        AuthCommand["AuthCommand<br/>apps/cli/src/commands/auth.command.ts"]
        AuthUI["auth-ui.js<br/>MFA prompts"]
        AuthGuard["auth-guard.ts<br/>Command Protection"]
    end
    
    subgraph "Core Layer - AuthManager"
        AuthManager["AuthManager<br/>packages/tm-core/src/modules/auth/managers/auth-manager.ts"]
        SessionMgr["SessionManager<br/>packages/tm-core/src/modules/auth/services/session-manager.ts"]
        ContextStore["ContextStore<br/>packages/tm-core/src/modules/auth/services/context-store.js"]
        OAuthService["OAuthService<br/>packages/tm-core/src/modules/auth/services/oauth-service.ts"]
    end
    
    subgraph "Integration Layer"
        SupaClient["SupabaseAuthClient<br/>packages/tm-core/src/modules/integration/clients/supabase-client.ts"]
        OrgService["OrganizationService<br/>packages/tm-core/src/modules/auth/services/organization.service.ts"]
    end
    
    subgraph "External Services"
        Browser["Web Browser"]
        HamsterAPI["Hamster Backend API<br/>PKCE Management"]
        Supabase["Supabase Auth API<br/>OAuth + MFA"]
    end
    
    subgraph "Persistence"
        ContextJSON["context.json<br/>User context"]
        SupaStorage["SupabaseSessionStorage<br/>packages/tm-core/src/modules/auth/services/supabase-session-storage.js"]
    end
    
    AuthCommand --> AuthManager
    AuthGuard --> AuthManager
    AuthCommand --> AuthUI
    
    AuthManager --> SessionMgr
    AuthManager --> ContextStore
    AuthManager --> OAuthService
    AuthManager --> SupaClient
    AuthManager --> OrgService
    
    SessionMgr --> SupaClient
    SessionMgr --> ContextStore
    
    OAuthService --> SupaClient
    OAuthService --> HamsterAPI
    HamsterAPI --> Browser
    Browser --> Supabase
    
    ContextStore --> ContextJSON
    SupaClient --> SupaStorage
```

**Sources**: [apps/cli/src/commands/auth.command.ts:34-57](), [packages/tm-core/src/modules/auth/managers/auth-manager.ts:34-60](), [packages/tm-core/src/modules/auth/services/oauth-service.ts:58-82](), [apps/cli/src/utils/auth-guard.ts:69-165]()

**Secure Backend PKCE Flow**

Task Master implements a secure flow where the `code_verifier` never leaves the server [packages/tm-core/src/modules/auth/services/oauth-service.ts:4-9]():

1. **Key Generation**: CLI generates an RSA keypair for E2E encryption [packages/tm-core/src/modules/auth/services/oauth-service.ts:154-156]().
2. **Flow Initiation**: CLI sends the public key to the backend via `POST /api/auth/cli/start` [packages/tm-core/src/modules/auth/services/oauth-service.ts:158-166]().
3. **Browser Auth**: User authenticates in the browser at a verification URL.
4. **Token Encryption**: Backend exchanges the code for tokens, encrypts them with the CLI's public key, and stores them [packages/tm-core/src/modules/auth/services/oauth-service.ts:131-142]().
5. **Polling & Decryption**: CLI polls `GET /api/auth/cli/status` and decrypts tokens using its private key [packages/tm-core/src/modules/auth/services/oauth-service.ts:197-201]().

**Sources**: [packages/tm-core/src/modules/auth/services/oauth-service.ts:131-248](), [packages/tm-core/src/modules/auth/utils/cli-crypto.ts]()

---

## Session and Context Storage

The system maintains a singleton `AuthManager` to coordinate between session lifecycle and user-specific context [packages/tm-core/src/modules/auth/managers/auth-manager.ts:34-75]().

### AuthCredentials and UserContext

The `AuthCredentials` interface represents the primary authentication state [packages/tm-core/src/modules/auth/types.ts:5-14]():

```typescript
export interface AuthCredentials {
    token: string;              // JWT Access Token
    refreshToken?: string;      // JWT Refresh Token
    userId: string;             // UUID from Supabase
    email?: string;
    expiresAt?: string | number;
    selectedContext?: UserContext;
}
```

The `UserContext` tracks workspace selections [packages/tm-core/src/modules/auth/types.ts:16-25]():

| Property | Description |
|----------|-------------|
| `orgId` | Selected Organization UUID |
| `briefId` | Selected Brief UUID (Enables API Storage) |
| `orgSlug` | Slug for generating web URLs |
| `updatedAt` | ISO timestamp of last context change |

**Sources**: [packages/tm-core/src/modules/auth/types.ts:5-30]()

### AuthGuard Utility

The `ensureAuthenticated` utility [apps/cli/src/utils/auth-guard.ts:69-165]() is a higher-order check used by CLI commands. It:
1. Checks for a valid session via `AuthDomain` [apps/cli/src/utils/auth-guard.ts:75]().
2. Ensures an organization is selected via `ensureOrgSelected` [apps/cli/src/utils/auth-guard.ts:88-90]().
3. Triggers the interactive OAuth flow if no session is found [apps/cli/src/utils/auth-guard.ts:132]().

**Sources**: [apps/cli/src/utils/auth-guard.ts:1-203]()

---

## MFA (Multi-Factor Authentication)

Task Master supports MFA verification with automatic retry logic [packages/tm-core/src/modules/auth/managers/auth-manager.ts:157-225]().

**MFA Sequence Diagram**

```mermaid
sequenceDiagram
    participant User
    participant CLI as AuthCommand
    participant AuthUI as auth-ui.js
    participant SessionMgr as SessionManager
    participant SupaClient as SupabaseAuthClient
    
    Note over CLI, SupaClient: Initial Auth returns MFA_REQUIRED
    CLI->>AuthUI: handleMFAFlow()
    AuthUI->>User: Prompt for 6-digit code
    User->>AuthUI: 123456
    AuthUI->>SessionMgr: verifyMFAWithRetry()
    SessionMgr->>SupaClient: verifyMFA(factorId, code)
    SupaClient->>Supabase: mfa.challenge + mfa.verify
    
    alt Invalid Code
        Supabase-->>AuthUI: INVALID_MFA_CODE
        AuthUI->>User: "Invalid code. 2 attempts remaining."
    else Valid Code
        Supabase-->>SessionMgr: New AAL2 Session
        SessionMgr-->>CLI: Success (AuthCredentials)
    end
```

**Sources**: [packages/tm-core/src/modules/auth/managers/auth-manager.ts:157-225](), [apps/cli/src/utils/auth-ui.ts:241-263](), [packages/tm-core/src/modules/integration/clients/supabase-client.ts:184-216]()

---

## Organization and Brief Context

The `OrganizationService` interacts with Hamster's backend to manage the user's remote workspace [packages/tm-core/src/modules/auth/services/organization.service.ts]().

**Context Selection Flow**

| Action | Code Entity | Logic |
|--------|-------------|-------|
| List Orgs | `AuthManager.getOrganizations()` | Calls `OrganizationService.getOrganizations()` [packages/tm-core/src/modules/auth/managers/auth-manager.ts:324-326](). |
| List Briefs | `AuthManager.getBriefs(orgId)` | Fetches briefs for the active organization [packages/tm-core/src/modules/auth/managers/auth-manager.ts:333-335](). |
| Select Context | `AuthManager.updateContext(partial)` | Updates `ContextStore` and persists to `context.json` [packages/tm-core/src/modules/auth/managers/auth-manager.ts:273-276](). |

**Sources**: [packages/tm-core/src/modules/auth/managers/auth-manager.ts:273-359](), [apps/cli/src/utils/org-selection.ts:56-97]()

---

## Credential Storage and Refresh

Authentication state is persisted using a custom `SupabaseSessionStorage` adapter [packages/tm-core/src/modules/auth/services/supabase-session-storage.js]().

### Token Refresh
Supabase handles token refresh automatically during client initialization or API calls [packages/tm-core/src/modules/integration/clients/supabase-client.ts:82](). The `SessionManager` provides a manual `refreshToken()` method that ensures the local `ContextStore` remains synchronized with the new session [packages/tm-core/src/modules/auth/services/session-manager.ts:172-216]().

### CLI Commands
- `tm auth login [token]`: Initiates browser OAuth or token-based auth [apps/cli/src/commands/auth.command.ts:63-93]().
- `tm auth status`: Displays current user, email, and token expiration [apps/cli/src/commands/auth.command.ts:111-117]().
- `tm auth logout`: Clears Supabase session and local context [apps/cli/src/commands/auth.command.ts:99-105]().

**Sources**: [apps/cli/src/commands/auth.command.ts:1-130](), [packages/tm-core/src/modules/auth/services/session-manager.ts:172-216](), [packages/tm-core/src/modules/integration/clients/supabase-client.ts:79-87]()

---

# Page: Task Management

# Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/capabilities/task-structure.mdx](apps/docs/capabilities/task-structure.mdx)
- [apps/mcp/src/shared/utils.ts](apps/mcp/src/shared/utils.ts)
- [bin/task-master.js](bin/task-master.js)
- [mcp-server/src/core/task-master-core.js](mcp-server/src/core/task-master-core.js)
- [mcp-server/src/tools/index.js](mcp-server/src/tools/index.js)
- [packages/tm-bridge/src/update-bridge.ts](packages/tm-bridge/src/update-bridge.ts)
- [packages/tm-core/src/common/types/index.ts](packages/tm-core/src/common/types/index.ts)
- [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts](packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts)
- [packages/tm-core/src/modules/tasks/entities/task.entity.spec.ts](packages/tm-core/src/modules/tasks/entities/task.entity.spec.ts)
- [packages/tm-core/tests/integration/storage/task-metadata-extraction.test.ts](packages/tm-core/tests/integration/storage/task-metadata-extraction.test.ts)
- [scripts/modules/commands.js](scripts/modules/commands.js)
- [scripts/modules/task-manager.js](scripts/modules/task-manager.js)
- [scripts/modules/ui.js](scripts/modules/ui.js)

</details>



Task Master provides a comprehensive task management system for breaking down, tracking, and executing development work. Tasks are stored either locally in `.taskmaster/tasks.json` (Solo mode) or in Supabase (Team mode via Hamster). The system exposes task operations through three primary interfaces: CLI commands (`task-master`), MCP tools (for AI agents), and the VS Code extension.

The task management layer is implemented in [scripts/modules/task-manager.js]() and consists of core functions like `addTask`, `updateTaskById`, `expandTask`, and `analyzeTaskComplexity`. These functions are exposed through:

- **CLI**: [scripts/modules/commands.js]() registers commands that call task manager functions. [bin/task-master.js:24-27]()
- **MCP**: [mcp-server/src/core/task-master-core.js]() exports direct function wrappers that adapt task manager functions for the Model Context Protocol. [mcp-server/src/core/task-master-core.js:46-80]()
- **Bridge**: `@tm/bridge` package provides transparent storage abstraction, routing to file or API storage based on authentication state. [packages/tm-bridge/src/update-bridge.ts:43-69]()

This page provides an overview of the task management architecture. For detailed information on specific topics, see:

- [Task Structure and Tagged Lists](#3.1) — Task data model, tagged list system, and `state.json`.
- [Task Operations](#3.2) — CRUD operations (add, update, remove, set-status).
- [PRD Parsing](#3.3) — Generating tasks from Product Requirement Documents using AI.
- [Task Expansion and Subtasks](#3.4) — Breaking tasks into subtasks with AI assistance.
- [Complexity Analysis](#3.5) — Scoring task complexity and generating expansion recommendations.
- [Dependency Management](#3.6) — Task dependencies, validation, and automatic fixing.
- [Loop System](#3.7) — Automated task execution workflows and presets.
- [Hamster Integration](#3.8) — Team collaboration via Hamster cloud platform.
- [Autopilot and TDD Workflow](#3.9) — AI agent orchestration and TDD phases.

## Core Architecture

The task management system is organized into entry points, core operations, and storage/services.

### Component Architecture

**Task Management System Layers**

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["runCLI()<br/>commands.js"]
        MCPServer["FastMCP Server<br/>mcp-server/src/index.js"]
    end
    
    subgraph "Command Registration"
        CLICommands["CLI Commands<br/>parse-prd, add-task, update-task, expand, etc."]
        MCPTools["MCP Tools<br/>registerTaskMasterTools()"]
        DirectFunctions["Direct Functions<br/>updateTaskByIdDirect, addTaskDirect, etc."]
    end
    
    subgraph "Core Task Manager"
        AddTask["addTask()<br/>add-task.js"]
        UpdateTaskById["updateTaskById()<br/>update-task-by-id.js"]
        UpdateTasks["updateTasks()<br/>update-tasks.js"]
        UpdateSubtaskById["updateSubtaskById()<br/>update-subtask-by-id.js"]
        ExpandTask["expandTask()<br/>expand-task.js"]
        AnalyzeComplexity["analyzeTaskComplexity()<br/>analyze-task-complexity.js"]
        ParsePRD["parsePRD()<br/>parse-prd/index.js"]
    end
    
    subgraph "Storage Bridge"
        TryUpdateRemote["tryUpdateViaRemote()<br/>@tm/bridge"]
        FileOps["FileOperations<br/>@tm/core"]
    end
    
    subgraph "Storage Backends"
        TasksFile[".taskmaster/tasks.json<br/>FileStorage"]
        SupabaseAPI["Supabase API<br/>Remote Storage"]
    end
    
    CLI --> CLICommands
    MCPServer --> MCPTools
    CLICommands --> AddTask
    CLICommands --> UpdateTaskById
    MCPTools --> DirectFunctions
    DirectFunctions --> AddTask
    DirectFunctions --> UpdateTaskById
    
    AddTask --> TryUpdateRemote
    UpdateTaskById --> TryUpdateRemote
    
    TryUpdateRemote -->|"Authenticated"| SupabaseAPI
    TryUpdateRemote -->|"Local"| FileOps
    
    FileOps --> TasksFile
```

**Sources:**
- [scripts/modules/commands.js:25-64]()
- [mcp-server/src/core/task-master-core.js:83-117]()
- [scripts/modules/task-manager.js:37-65]()
- [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:33-44]()

### Core Task Manager Functions

The task manager exports core functions from [scripts/modules/task-manager.js]():

| Function | Implementation File | Purpose |
| :--- | :--- | :--- |
| `parsePRD` | `parse-prd/index.js` | Generate tasks from Product Requirement Document |
| `addTask` | `add-task.js` | Create new task with AI or manual data |
| `updateTaskById` | `update-task-by-id.js` | Update single task by ID |
| `updateTasks` | `update-tasks.js` | Bulk update tasks from starting ID |
| `updateSubtaskById` | `update-subtask-by-id.js` | Append information to subtask |
| `expandTask` | `expand-task.js` | Break task into subtasks |
| `analyzeTaskComplexity` | `analyze-task-complexity.js` | Score complexity and recommend expansion |
| `setTaskStatus` | `set-task-status.js` | Update task status (pending/in-progress/done) |
| `removeTask` | `remove-task.js` | Delete task or subtask |
| `moveTask` | `move-task.js` | Move tasks between tags or lists |

**Sources:**
- [scripts/modules/task-manager.js:37-65]()
- [scripts/modules/commands.js:25-46]()

## Dual Execution Model

Task operations are accessible through both CLI (for human developers) and MCP (for AI agents), with both interfaces converging at the same core functions.

### CLI vs MCP Execution Flow

**CLI and MCP Paths to Core Functions**

```mermaid
graph TB
    subgraph "CLI Path"
        CLIUser["Developer runs CLI"]
        CLICommand["runCLI()<br/>commands.js"]
        CLIContext["initTaskMaster()"]
    end
    
    subgraph "MCP Path"
        MCPAgent["AI Agent calls tool"]
        MCPTool["registerTaskMasterTools()<br/>tools/index.js"]
        DirectFunc["updateTaskByIdDirect()<br/>task-master-core.js"]
    end
    
    subgraph "Shared Core"
        UpdateTaskById["updateTaskById()<br/>task-manager.js"]
        Bridge["tryUpdateViaRemote()<br/>@tm/bridge"]
        Storage["FileStorage / API"]
    end
    
    CLIUser --> CLICommand
    CLICommand --> CLIContext
    CLIContext --> UpdateTaskById
    
    MCPAgent --> MCPTool
    MCPTool --> DirectFunc
    DirectFunc --> UpdateTaskById
    
    UpdateTaskById --> Bridge
    Bridge --> Storage
```

**Sources:**
- [bin/task-master.js:24-27]()
- [mcp-server/src/tools/index.js:40-185]()
- [mcp-server/src/core/task-master-core.js:46-80]()

## Storage Abstraction

Task data is persisted through a dual-storage architecture that transparently handles file-based (Solo mode) and API-based (Team mode) storage via a bridge layer.

### Storage Bridge Pattern

The bridge layer in `@tm/bridge` checks authentication state and routes operations to the appropriate backend. For example, `tryUpdateViaRemote` delegates to Hamster if API storage is detected. [packages/tm-bridge/src/update-bridge.ts:43-69]()

### File Storage Format

Local file storage is managed by the `FileStorage` class in `@tm/core`. It uses `FileOperations`, `FormatHandler`, and `PathResolver` to maintain a `tasks.json` file. [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:33-44]()

**Task Fields in `tasks.json`:**
Tasks follow a specific schema designed for both human readability and AI context. [apps/docs/capabilities/task-structure.mdx:7-22]()

| Field | Description | Example |
| :--- | :--- | :--- |
| `id` | Unique identifier (numeric or alphanumeric) | `1` or `HAM-1` |
| `title` | Brief descriptive title | `"Initialize Repo"` |
| `status` | Current state | `"pending"`, `"done"`, `"in-progress"` |
| `dependencies`| Prerequisite task IDs | `["1", "2"]` |
| `metadata` | User-defined custom data | `{"githubIssue": 42}` |

**Sources:**
- [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:124-155]()
- [apps/docs/capabilities/task-structure.mdx:7-22]()
- [packages/tm-core/src/common/types/index.ts:131-166]()

## AI-Powered Workflows

Task Master integrates AI directly into the management lifecycle to reduce manual overhead.

### Key AI Features

- **PRD Parsing**: Uses `parsePRD` to transform requirements into a structured task list. [scripts/modules/task-manager.js:38]()
- **Task Expansion**: The `expandTask` function generates subtasks based on implementation details. [scripts/modules/task-manager.js:45]()
- **Complexity Analysis**: `analyzeTaskComplexity` scores tasks (1-10) and recommends subtask counts. [scripts/modules/task-manager.js:52]()
- **Research Mode**: Leverages web-enabled models for fresh information during updates or research tasks. [scripts/modules/task-manager.js:61]()

**Sources:**
- [scripts/modules/task-manager.js:37-65]()
- [apps/docs/capabilities/task-structure.mdx:197-212]()

## Status Management

Tasks follow a defined lifecycle with status values defined in `@tm/core`. [packages/tm-core/src/common/types/index.ts:20-28]()

- **Pending**: Initial state.
- **In-Progress**: Active development.
- **Blocked**: Waiting on dependencies. [scripts/modules/dependency-manager.js]()
- **Done / Completed**: Task is finished.
- **Review**: Awaiting verification.

**Sources:**
- [packages/tm-core/src/common/types/index.ts:20-28]()
- [scripts/modules/ui.js:20]()

---

**Sources:**
- [scripts/modules/commands.js]()
- [scripts/modules/task-manager.js]()
- [mcp-server/src/core/task-master-core.js]()
- [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts]()
- [apps/docs/capabilities/task-structure.mdx]()
- [packages/tm-bridge/src/update-bridge.ts]()

---

# Page: Task Structure and Tagged Lists

# Task Structure and Tagged Lists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/sync-manifest-version.mjs](.github/scripts/sync-manifest-version.mjs)
- [.mcpbignore](.mcpbignore)
- [apps/docs/capabilities/task-structure.mdx](apps/docs/capabilities/task-structure.mdx)
- [apps/mcp/src/shared/utils.ts](apps/mcp/src/shared/utils.ts)
- [icon.png](icon.png)
- [manifest.json](manifest.json)
- [packages/tm-bridge/src/update-bridge.ts](packages/tm-bridge/src/update-bridge.ts)
- [packages/tm-core/src/common/types/index.ts](packages/tm-core/src/common/types/index.ts)
- [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts](packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts)
- [packages/tm-core/src/modules/tasks/entities/task.entity.spec.ts](packages/tm-core/src/modules/tasks/entities/task.entity.spec.ts)
- [packages/tm-core/tests/integration/storage/task-metadata-extraction.test.ts](packages/tm-core/tests/integration/storage/task-metadata-extraction.test.ts)
- [scripts/modules/task-manager/tag-management.js](scripts/modules/task-manager/tag-management.js)
- [scripts/modules/utils.js](scripts/modules/utils.js)
- [taskmaster.mcpb](taskmaster.mcpb)
- [tests/unit/task-manager/tag-management.test.js](tests/unit/task-manager/tag-management.test.js)

</details>



This page documents the task data structure, the tagged list system, and the `state.json` file. Tasks and subtasks follow a strict schema designed for both human readability and AI agent compatibility. The tagged list system enables multiple isolated task contexts within a single `tasks.json` file, supporting parallel work streams like feature branches and experiments.

---

## Task Data Structure

Tasks in Task Master are structured objects containing implementation guidance, metadata, and status tracking. The system uses a unified `Task` interface for both top-level tasks and subtasks (with minor variations).

### Core Task Fields

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier. Numeric in file storage (`"1"`), alphanumeric in API storage (`"HAM-123"`). [packages/tm-core/src/common/types/index.ts:132]() |
| `title` | `string` | Brief, descriptive title of the task. [apps/docs/capabilities/task-structure.mdx:14]() |
| `description` | `string` | High-level summary of the work to be performed. [packages/tm-core/src/common/types/index.ts:134]() |
| `status` | `TaskStatus` | Current state of the task (e.g., `pending`, `in-progress`, `done`). [packages/tm-core/src/common/types/index.ts:20-28]() |
| `priority` | `TaskPriority` | Importance level: `low`, `medium`, `high`, or `critical`. [packages/tm-core/src/common/types/index.ts:33]() |
| `dependencies` | `string[]` | List of task IDs that must be completed before this task can start. [packages/tm-core/src/common/types/index.ts:137]() |
| `details` | `string` | Detailed implementation instructions or technical notes. [apps/docs/capabilities/task-structure.mdx:19]() |
| `testStrategy` | `string` | Description of how to verify the task's completion. [apps/docs/capabilities/task-structure.mdx:20]() |
| `subtasks` | `Subtask[]` | Nested list of sub-operations (only for top-level tasks). [packages/tm-core/src/common/types/index.ts:140]() |
| `metadata` | `Record` | User-defined custom data (e.g., GitHub issue IDs, Jira keys). [packages/tm-core/src/common/types/index.ts:165]() |

### AI Implementation Metadata
Tasks also include an `TaskImplementationMetadata` interface, which provides rich context for AI agents during execution:
*   **relevantFiles**: Array of file paths with intended actions (`create`, `modify`, `reference`). [packages/tm-core/src/common/types/index.ts:47-54]()
*   **codebasePatterns**: Existing conventions or architectural principles to follow. [packages/tm-core/src/common/types/index.ts:97]()
*   **existingInfrastructure**: Services or modules to leverage. [packages/tm-core/src/common/types/index.ts:59-66]()
*   **scopeBoundaries**: Explicit "in-scope" and "out-of-scope" definitions. [packages/tm-core/src/common/types/index.ts:71-76]()
*   **acceptanceCriteria**: Checkpoints defining when the task is finished. [packages/tm-core/src/common/types/index.ts:107]()

**Sources:** [packages/tm-core/src/common/types/index.ts:131-166](), [apps/docs/capabilities/task-structure.mdx:7-22](), [packages/tm-core/tests/integration/storage/task-metadata-extraction.test.ts:25-117]()

---

## Subtask Structure

Subtasks are specialized versions of tasks that belong to a parent. In file-based storage, they are identified using dotted notation (e.g., `1.2` refers to parent task `1`, subtask `2`). [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:165-183]()

| Feature | Subtask Behavior |
| :--- | :--- |
| **ID Format** | Dotted string (e.g., `1.1`) or integer. [packages/tm-core/src/common/types/index.ts:173]() |
| **Parent Link** | Contains a `parentId` field. [packages/tm-core/src/common/types/index.ts:174]() |
| **Nesting** | Subtasks cannot have their own subtasks (flat 1-level nesting). [packages/tm-core/src/common/types/index.ts:175]() |
| **Inheritance** | Subtasks often inherit `priority` or `assignee` from the parent if not specified. [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:195-201]() |

**Sources:** [packages/tm-core/src/common/types/index.ts:172-176](), [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:161-214]()

---

## Tagged Task List System

Task Master uses a "Tag" system to manage multiple task lists within a single project. This is primarily implemented in `FileStorage` for Solo Mode. [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:33-124]()

### Tagged Storage Architecture

```mermaid
graph TD
    subgraph "Local Storage (.taskmaster/)"
        TasksJson["tasks.json (Physical File)"]
        StateJson["state.json (Current Context)"]
    end

    subgraph "tasks.json Data Structure"
        TagMaster["'master' tag"]
        TagFeature["'feature-x' tag"]
        TagBugfix["'bugfix-y' tag"]
    end

    TasksJson --> TagMaster
    TasksJson --> TagFeature
    TasksJson --> TagBugfix

    subgraph "Tag Entity (TaskCollection)"
        TList["tasks: Task[]"]
        TMeta["metadata: TaskMetadata"]
    end

    TagMaster --> TList
    TagMaster --> TMeta
    
    StateJson -.->| "Points to" | TagFeature
```
**Sources:** [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:83-97](), [packages/tm-core/src/common/types/index.ts:196-199](), [apps/mcp/src/shared/utils.ts:106-120]()

### Tag Operations

The system provides several operations to manage these isolated contexts:

1.  **Create Tag**: Initializes a new entry in `tasks.json`. Can be empty or a copy of an existing tag. [scripts/modules/task-manager/tag-management.js:42-166]()
2.  **Switch Tag (Use)**: Updates the `currentTag` in `.taskmaster/state.json`. This changes the context for all subsequent CLI and MCP commands. [apps/mcp/src/shared/utils.ts:109-114]()
3.  **Copy Tag**: Clones all tasks and metadata from a source tag to a new destination tag. [scripts/modules/task-manager/tag-management.js:144-153]()

**Sources:** [scripts/modules/task-manager/tag-management.js:42-194](), [apps/mcp/src/shared/utils.ts:106-120]()

---

## State and Persistence

The `.taskmaster/state.json` file is the source of truth for the active working context in Solo Mode.

### state.json Structure
This file tracks which tag is currently "active" in the local environment.

```json
{
  "currentTag": "feature-authentication",
  "lastUpdated": "2024-01-20T15:00:00Z"
}
```
**Sources:** [apps/mcp/src/shared/utils.ts:109-114](), [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:126-130]()

### Implementation Flow: Context Resolution

The following diagram illustrates how the system determines which tasks to load based on the environment and state.

```mermaid
sequenceDiagram
    participant User as CLI/MCP Request
    participant Resolver as PathResolver / getCurrentTag
    participant State as .taskmaster/state.json
    participant Storage as FileStorage (tasks.json)

    User->>Resolver: get_tasks(projectRoot)
    Resolver->>State: Read currentTag
    State-->>Resolver: "feature-branch"
    Resolver->>Storage: loadTasks("feature-branch")
    Storage->>Storage: Extract data["feature-branch"].tasks
    Storage-->>User: Return Task[]
```
**Sources:** [apps/mcp/src/shared/utils.ts:106-120](), [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:124-155]()

---

## Concurrency and Locking

To prevent data corruption during simultaneous access (e.g., a CLI command and an MCP tool running at the same time), the system employs a file-locking mechanism.

*   **withFileLock**: An asynchronous wrapper that creates a `.lock` file before performing I/O operations. [scripts/modules/utils.js:80-115]()
*   **Stale Lock Detection**: If a lock is older than 10 seconds, the system assumes the process crashed and safely reclaims the lock using atomic renames. [scripts/modules/utils.js:118-140]()
*   **Atomic Writes**: Uses temporary files or atomic renames to ensure `tasks.json` is never partially written. [scripts/modules/utils.js:91-98]()

**Sources:** [scripts/modules/utils.js:25-29](), [scripts/modules/utils.js:80-180]()

---

# Page: Task Operations

# Task Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp-server/src/core/direct-functions/add-task.js](mcp-server/src/core/direct-functions/add-task.js)
- [mcp-server/src/core/direct-functions/move-task.js](mcp-server/src/core/direct-functions/move-task.js)
- [mcp-server/src/tools/add-subtask.js](mcp-server/src/tools/add-subtask.js)
- [mcp-server/src/tools/add-task.js](mcp-server/src/tools/add-task.js)
- [mcp-server/src/tools/clear-subtasks.js](mcp-server/src/tools/clear-subtasks.js)
- [mcp-server/src/tools/complexity-report.js](mcp-server/src/tools/complexity-report.js)
- [mcp-server/src/tools/expand-all.js](mcp-server/src/tools/expand-all.js)
- [mcp-server/src/tools/fix-dependencies.js](mcp-server/src/tools/fix-dependencies.js)
- [mcp-server/src/tools/next-task.js](mcp-server/src/tools/next-task.js)
- [mcp-server/src/tools/remove-dependency.js](mcp-server/src/tools/remove-dependency.js)
- [mcp-server/src/tools/remove-subtask.js](mcp-server/src/tools/remove-subtask.js)
- [mcp-server/src/tools/validate-dependencies.js](mcp-server/src/tools/validate-dependencies.js)
- [scripts/modules/dependency-manager.js](scripts/modules/dependency-manager.js)
- [scripts/modules/task-manager/add-subtask.js](scripts/modules/task-manager/add-subtask.js)
- [scripts/modules/task-manager/add-task.js](scripts/modules/task-manager/add-task.js)
- [scripts/modules/task-manager/clear-subtasks.js](scripts/modules/task-manager/clear-subtasks.js)
- [scripts/modules/task-manager/find-next-task.js](scripts/modules/task-manager/find-next-task.js)
- [scripts/modules/task-manager/list-tasks.js](scripts/modules/task-manager/list-tasks.js)
- [scripts/modules/task-manager/move-task.js](scripts/modules/task-manager/move-task.js)
- [scripts/modules/task-manager/remove-subtask.js](scripts/modules/task-manager/remove-subtask.js)
- [scripts/modules/task-manager/remove-task.js](scripts/modules/task-manager/remove-task.js)
- [scripts/modules/task-manager/set-task-status.js](scripts/modules/task-manager/set-task-status.js)
- [tests/unit/mcp/tools/add-task.test.js](tests/unit/mcp/tools/add-task.test.js)
- [tests/unit/scripts/modules/task-manager/add-subtask.test.js](tests/unit/scripts/modules/task-manager/add-subtask.test.js)
- [tests/unit/scripts/modules/task-manager/move-task.test.js](tests/unit/scripts/modules/task-manager/move-task.test.js)

</details>



This page documents the CRUD operations available for tasks in task-master-ai. It covers creating, reading, updating, and deleting tasks, as well as status management, subtask operations, and task movement between tags. For information about the task data structure and tagged organization, see [Task Structure and Tagged Lists](#3.1). For AI-powered task expansion into subtasks, see [Task Expansion and Subtasks](#3.4).

## Overview

Task operations are implemented across multiple modules in the `scripts/modules/task-manager/` directory. Each operation is exposed through both CLI commands (via `commands.js`) and MCP tools. Operations interact with:

- **Storage**: Read/write operations on `.taskmaster/tasks/tasks.json` via `readJSON/writeJSON` or the `@tm/core` bridge.
- **AI Services**: Task generation and updates via `ai-services-unified.js`.
- **Validation**: Task and dependency validation.
- **Context**: Project context gathering via `ContextGatherer`.

**Sources:** [scripts/modules/task-manager.js:1-68](), [scripts/modules/task-manager/add-task.js:1-35]()

## Task Operation Architecture

The following diagram bridges the Natural Language commands used by developers to the underlying Code Entities.

### Command to Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language / CLI Space"
        CLI_Add["'add-task'"]
        CLI_Update["'update-task'"]
        CLI_Status["'set-status'"]
        CLI_Next["'next'"]
        CLI_Move["'move-task'"]
    end

    subgraph "Code Entity Space (scripts/modules/task-manager/)"
        AddTask["add-task.js<br/>addTask()"]
        UpdateTaskById["update-task-by-id.js<br/>updateTaskById()"]
        SetStatus["set-task-status.js<br/>setTaskStatus()"]
        FindNext["find-next-task.js<br/>findNextTask()"]
        MoveTask["move-task.js<br/>moveTask()"]
    end

    subgraph "MCP Server Space (mcp-server/src/tools/)"
        MCP_Add["add-task.js<br/>registerAddTaskTool()"]
        MCP_Next["next-task.js<br/>registerNextTaskTool()"]
        MCP_FixDep["fix-dependencies.js<br/>registerFixDependenciesTool()"]
    end

    CLI_Add -.-> AddTask
    CLI_Update -.-> UpdateTaskById
    CLI_Status -.-> SetStatus
    CLI_Next -.-> FindNext
    CLI_Move -.-> MoveTask

    MCP_Add --> AddTask
    MCP_Next --> FindNext
    MCP_FixDep --> "dependency-manager.js"
```

**Sources:** [scripts/modules/task-manager.js:1-68](), [mcp-server/src/tools/add-task.js:20-126](), [mcp-server/src/tools/next-task.js:23-101]()

## Add Task Operation

### Function Signature and Parameters

The `addTask()` function creates a new task using AI-generated content based on a user prompt or manual data. It is defined in `scripts/modules/task-manager/add-task.js`.

```javascript
async function addTask(
    tasksPath,
    prompt,
    dependencies = [],
    priority = null,
    context = {},
    outputFormat = 'text',
    manualTaskData = null,
    useResearch = false
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `tasksPath` | string | Path to tasks.json file |
| `prompt` | string | Description of task to create (required for AI) |
| `dependencies` | Array | Task IDs this task depends on |
| `priority` | string | Priority level (high/medium/low) |
| `context` | Object | Contains session, mcpLog, projectRoot, tag |
| `outputFormat` | string | 'text' or 'json' |
| `manualTaskData` | Object | Optional manual task data (bypasses AI) |
| `useResearch` | boolean | Use research model for generation |

**Sources:** [scripts/modules/task-manager/add-task.js:77-86]()

### Add Task Data Flow

```mermaid
flowchart TD
    Start["addTask() called"] --> ReadTasks["readJSON(tasksPath, projectRoot, tag)"]
    ReadTasks --> CheckManual{"manualTaskData<br/>provided?"}
    
    CheckManual -->|Yes| UseManual["Assign manual fields:<br/>title, description, details"]
    CheckManual -->|No| GatherContext["ContextGatherer.gather()<br/>Semantic query + dependencies"]
    
    GatherContext --> CallAI["generateObjectService()<br/>using AiTaskDataSchema"]
    CallAI --> UseManual
    
    UseManual --> CalcID["Calculate newTaskId<br/>max(allTasks.id) + 1"]
    CalcID --> ValidateDeps["Validate dependencies<br/>via getAllTasks()"]
    ValidateDeps --> BuildTask["Build task object:<br/>{id, title, status: 'pending', ...}"]
    
    BuildTask --> AddToTag["rawData[tag].tasks.push(task)"]
    AddToTag --> WriteFile["writeJSON(tasksPath, rawData)"]
    WriteFile --> Finish["Return newTaskId"]
```

**Sources:** [scripts/modules/task-manager/add-task.js:203-500](), [scripts/modules/task-manager/add-task.js:610-630]()

## Dependency Management

The system ensures task integrity through the `dependency-manager.js` module. It prevents circular references and validates that dependency targets exist.

### Core Dependency Logic

- **Validation**: Checks if a dependency target exists across all tags using `taskExists()` [scripts/modules/dependency-manager.js:72-78]().
- **Circular Check**: Uses `isCircularDependency()` to prevent tasks from depending on themselves or creating loops [scripts/modules/dependency-manager.js:175-179]().
- **Subtask Support**: Supports dot-notation (e.g., "1.2") for dependencies between subtasks [scripts/modules/dependency-manager.js:84-107]().

### Dependency Resolution Flow

```mermaid
sequenceDiagram
    participant Tool as MCP: fix_dependencies
    participant Direct as fixDependenciesDirect()
    participant Manager as dependency-manager.js
    participant Utils as utils.js

    Tool->>Direct: execute(tasksJsonPath)
    Direct->>Manager: validateDependencies()
    Manager->>Utils: readJSON()
    Manager->>Manager: Find Cycles / Missing Targets
    Manager-->>Direct: Report issues
    Direct->>Manager: fixDependencies()
    Manager->>Utils: writeJSON()
    Direct-->>Tool: Success Result
```

**Sources:** [mcp-server/src/tools/fix-dependencies.js:56-64](), [scripts/modules/dependency-manager.js:54-232]()

## Update Operations

### Update Task by ID
The `updateTaskById()` function allows for modifying a single task. It includes a "Task Lock" mechanism: tasks marked as `done` or `completed` cannot be updated unless their status is reverted to `pending` [scripts/modules/task-manager/update-task-by-id.js:334-362]().

### Update Subtask
The `updateSubtaskById()` function is specifically designed to append implementation details to subtasks. It uses timestamped blocks to maintain an audit trail [scripts/modules/task-manager/update-subtask-by-id.js:291-298]().

## Task Selection (Next Task)

The `next` command (and `next_task` MCP tool) uses `find-next-task.js` to determine the most logical task to work on next.

1.  **Filter**: It identifies tasks with `status: 'pending'`.
2.  **Dependency Check**: It filters out tasks whose dependencies are not yet `done` or `completed`.
3.  **Prioritization**: It sorts remaining tasks by `priority` (high > medium > low).
4.  **Complexity**: If a complexity report exists, it uses the complexity score as a tie-breaker.

**Sources:** [scripts/modules/task-manager/find-next-task.js:12-40](), [mcp-server/src/tools/next-task.js:77-86]()

## Operation Summary Table

| Operation | CLI Command | MCP Tool | Implementation File |
| :--- | :--- | :--- | :--- |
| **Add Task** | `add-task` | `add_task` | `add-task.js` |
| **Add Subtask** | `add-subtask` | `add_subtask` | `add-subtask.js` |
| **Update Task** | `update-task` | `update_task` | `update-task-by-id.js` |
| **Set Status** | `set-status` | `update_task` | `set-task-status.js` |
| **Remove Task** | `remove-task` | `remove_task` | `remove-task.js` |
| **Move Task** | `move-task` | N/A | `move-task.js` |
| **Next Task** | `next` | `next_task` | `find-next-task.js` |
| **Fix Deps** | `deps fix` | `fix_dependencies` | `dependency-manager.js` |

**Sources:** [scripts/modules/commands.js:19-54](), [mcp-server/src/tools/add-task.js:22](), [mcp-server/src/tools/next-task.js:25]()

---

# Page: PRD Parsing

# PRD Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.taskmaster/templates/example_prd.md](.taskmaster/templates/example_prd.md)
- [.taskmaster/templates/example_prd_rpg.md](.taskmaster/templates/example_prd_rpg.md)
- [.taskmaster/templates/example_prd_rpg.txt](.taskmaster/templates/example_prd_rpg.txt)
- [apps/docs/capabilities/rpg-method.mdx](apps/docs/capabilities/rpg-method.mdx)
- [apps/docs/getting-started/quick-start/prd-quick.mdx](apps/docs/getting-started/quick-start/prd-quick.mdx)
- [assets/example_prd_rpg.txt](assets/example_prd_rpg.txt)
- [mcp-server/src/core/direct-functions/parse-prd.js](mcp-server/src/core/direct-functions/parse-prd.js)
- [mcp-server/src/core/direct-functions/set-task-status.js](mcp-server/src/core/direct-functions/set-task-status.js)
- [mcp-server/src/tools/parse-prd.js](mcp-server/src/tools/parse-prd.js)
- [mcp-server/src/tools/set-task-status.js](mcp-server/src/tools/set-task-status.js)
- [scripts/modules/task-manager/parse-prd/parse-prd-config.js](scripts/modules/task-manager/parse-prd/parse-prd-config.js)
- [src/prompts/add-task.json](src/prompts/add-task.json)
- [src/prompts/analyze-complexity.json](src/prompts/analyze-complexity.json)
- [src/prompts/expand-task.json](src/prompts/expand-task.json)
- [src/prompts/parse-prd.json](src/prompts/parse-prd.json)
- [src/prompts/update-subtask.json](src/prompts/update-subtask.json)
- [src/prompts/update-task.json](src/prompts/update-task.json)
- [src/prompts/update-tasks.json](src/prompts/update-tasks.json)

</details>



## Purpose and Scope

PRD Parsing is the process of converting a Product Requirements Document (PRD) into a structured task list stored in `tasks.json`. This capability enables developers to bootstrap projects by transforming natural language requirements into actionable, dependency-ordered tasks with AI-generated implementation details.

The system supports standard PRDs as well as the advanced **RPG (Repository Planning Graph) Method** for complex, multi-module systems. Integration with **Hamster** allows teams to create cloud-based briefs, while local mode supports individual developer workflows.

---

## The RPG Method for Structured PRDs

The Repository Planning Graph (RPG) method is an advanced approach to PRD creation designed to generate highly-structured, dependency-aware task graphs. It separates functional requirements from structural implementation.

### Core Principles of RPG
1.  **Dual-Semantics**: Separating "What" (Functional) from "How" (Structural) [apps/docs/capabilities/rpg-method.mdx:25-35]().
2.  **Explicit Dependencies**: Explicitly stating module dependencies to enable topological ordering [apps/docs/capabilities/rpg-method.mdx:37-56]().
3.  **Topological Order**: Building foundation layers (Phase 0) before higher application layers [apps/docs/capabilities/rpg-method.mdx:57-72]().
4.  **Progressive Refinement**: Starting with high-level capabilities and refining into implementation details [apps/docs/capabilities/rpg-method.mdx:73-80]().

### Template Comparison
| Aspect | Standard (`example_prd.md`) | RPG (`example_prd_rpg.md`) |
| :--- | :--- | :--- |
| **Best for** | Simple features / small projects | Complex systems / multi-module |
| **Dependencies** | Implicit | Explicit Graph |
| **Task Ordering** | Manual | Automatic (Topological) |
| **Structure** | Minimal | Step-by-step Architecture |

**Sources:** [apps/docs/capabilities/rpg-method.mdx:234-246](), [apps/docs/getting-started/quick-start/prd-quick.mdx:52-70]()

---

## Technical Implementation

The PRD parsing logic bridges the gap between natural language documents and the internal `Task` entity space.

### AI Integration and Prompting
The system uses the `parse-prd` prompt template to guide the LLM in generating valid JSON.

| Component | Role |
| :--- | :--- |
| `prdResponseSchema` | Zod schema defining the expected AI response structure (array of tasks + metadata) [scripts/modules/task-manager/parse-prd/parse-prd-config.js:28-43](). |
| `prdSingleTaskSchema` | Defines task fields: `id`, `title`, `description`, `details`, `testStrategy`, `priority`, `dependencies` [scripts/modules/task-manager/parse-prd/parse-prd-config.js:16-25](). |
| `parse-prd.json` | The prompt template containing system instructions for dependency mapping and implementation guidance [src/prompts/parse-prd.json:1-63](). |

### Code Entity Mapping
The following diagram illustrates how the `parse_prd` tool flows through the codebase to the AI Service.

```mermaid
graph TD
    subgraph "CLI / MCP Layer"
        CLI["task-master parse-prd"]
        MCP["mcp-server/src/tools/parse-prd.js"]
    end

    subgraph "Direct Execution Layer"
        Direct["parsePRDDirect() in mcp-server/src/core/direct-functions/parse-prd.js"]
    end

    subgraph "Core Logic Layer"
        Core["parsePRD() in scripts/modules/task-manager.js"]
        Config["PrdParseConfig class"]
    end

    subgraph "AI Space"
        Prompt["src/prompts/parse-prd.json"]
        LLM["AI Provider (Claude/GPT/etc)"]
    end

    CLI --> Direct
    MCP --> Direct
    Direct --> Core
    Core --> Config
    Core --> Prompt
    Prompt --> LLM
    LLM -->|"JSON Tasks"| Core
    Core -->|"Write"| TasksJSON[".taskmaster/tasks/tasks.json"]
```
**Sources:** [mcp-server/src/tools/parse-prd.js:25-104](), [mcp-server/src/core/direct-functions/parse-prd.js:34-216](), [scripts/modules/task-manager/parse-prd/parse-prd-config.js:52-89]()

---

## Execution Modes and Parameters

### parse-prd Command Options
The command accepts several flags to tune the generation:
*   `--numTasks`: Approximate number of top-level tasks to generate (Default: 10). Setting to 0 allows Taskmaster to determine count based on PRD complexity [mcp-server/src/tools/parse-prd.js:46-51]().
*   `--research`: Enables the "research" role, using models like Perplexity to find latest library versions and best practices [mcp-server/src/tools/parse-prd.js:57-62](), [mcp-server/src/core/direct-functions/parse-prd.js:138-142]().
*   `--append`: Adds generated tasks to the existing `tasks.json` instead of overwriting [mcp-server/src/tools/parse-prd.js:63-66]().
*   `--tag`: Isolates the generated tasks into a specific tag context [mcp-server/src/tools/parse-prd.js:39]().

### Data Flow for Local Parsing
1.  **Path Resolution**: `resolvePrdPath` and `resolveProjectPath` determine absolute locations for input and output [mcp-server/src/core/direct-functions/parse-prd.js:64-89]().
2.  **Environment Setup**: `enableSilentMode()` is called to suppress standard logs while the AI processes [mcp-server/src/core/direct-functions/parse-prd.js:148-151]().
3.  **Codebase Analysis**: If `hasCodebaseAnalysis` is true (e.g., via Claude Code), the prompt instructs the AI to use `Glob`, `Grep`, and `Read` tools to align tasks with existing code [src/prompts/parse-prd.json:60]().
4.  **Task Creation**: Tasks are assigned sequential IDs starting from `nextId` [src/prompts/parse-prd.json:17-21]().

**Sources:** [mcp-server/src/core/direct-functions/parse-prd.js:63-114](), [scripts/modules/task-manager/parse-prd/parse-prd-config.js:83-89](), [src/prompts/parse-prd.json:59-60]()

---

## Integration with Hamster

When working in Team Mode, `parse-prd` integrates with the Hamster platform to create **Briefs**.

1.  **Brief Generation**: Instead of a local `tasks.json`, the PRD content is sent to Hamster to generate a cloud-based brief.
2.  **Context Management**: Once created, the local environment context is updated to point to the new `briefId`.
3.  **Collaboration**: Users can invite teammates during the parsing flow, allowing the AI to generate tasks that are visible to the entire team.

**Sources:** [apps/docs/getting-started/quick-start/prd-quick.mdx:18-20](), [mcp-server/src/core/direct-functions/parse-prd.js:155-172]()

---

## Post-Parsing Workflow

Parsing is the first step in a larger refinement loop:
1.  **Parse**: Run `parse-prd` to get high-level tasks.
2.  **Analyze**: Run `analyze-complexity` to identify which tasks are too large [src/prompts/analyze-complexity.json:47-48]().
3.  **Expand**: Run `expand` to break down complex tasks into subtasks using the `expand-task` prompt [src/prompts/expand-task.json:1-81]().
4.  **Execute**: Set status using `set_task_status`, which triggers the system to find the `next` logical task [mcp-server/src/core/direct-functions/set-task-status.js:98-131]().

```mermaid
graph LR
    PRD["PRD Document"] -->|"parse-prd"| Tasks["tasks.json (Parent Tasks)"]
    Tasks -->|"analyze-complexity"| Report["Complexity Report"]
    Report -->|"expand"| Subtasks["tasks.json (with Subtasks)"]
    Subtasks -->|"set_task_status"| Next["Next Task Identification"]
```

**Sources:** [mcp-server/src/tools/set-task-status.js:97-108](), [src/prompts/analyze-complexity.json:47-48](), [src/prompts/expand-task.json:71-74]()

---

# Page: Task Expansion and Subtasks

# Task Expansion and Subtasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp-server/src/core/direct-functions/analyze-task-complexity.js](mcp-server/src/core/direct-functions/analyze-task-complexity.js)
- [mcp-server/src/core/direct-functions/expand-all-tasks.js](mcp-server/src/core/direct-functions/expand-all-tasks.js)
- [mcp-server/src/core/direct-functions/expand-task.js](mcp-server/src/core/direct-functions/expand-task.js)
- [mcp-server/src/core/direct-functions/update-subtask-by-id.js](mcp-server/src/core/direct-functions/update-subtask-by-id.js)
- [mcp-server/src/core/direct-functions/update-task-by-id.js](mcp-server/src/core/direct-functions/update-task-by-id.js)
- [mcp-server/src/core/direct-functions/update-tasks.js](mcp-server/src/core/direct-functions/update-tasks.js)
- [mcp-server/src/tools/analyze.js](mcp-server/src/tools/analyze.js)
- [mcp-server/src/tools/expand-task.js](mcp-server/src/tools/expand-task.js)
- [mcp-server/src/tools/update-subtask.js](mcp-server/src/tools/update-subtask.js)
- [mcp-server/src/tools/update-task.js](mcp-server/src/tools/update-task.js)
- [mcp-server/src/tools/update.js](mcp-server/src/tools/update.js)
- [scripts/modules/task-manager/analyze-task-complexity.js](scripts/modules/task-manager/analyze-task-complexity.js)
- [scripts/modules/task-manager/expand-all-tasks.js](scripts/modules/task-manager/expand-all-tasks.js)
- [scripts/modules/task-manager/expand-task.js](scripts/modules/task-manager/expand-task.js)
- [scripts/modules/task-manager/update-subtask-by-id.js](scripts/modules/task-manager/update-subtask-by-id.js)
- [scripts/modules/task-manager/update-task-by-id.js](scripts/modules/task-manager/update-task-by-id.js)
- [scripts/modules/task-manager/update-tasks.js](scripts/modules/task-manager/update-tasks.js)
- [scripts/task-complexity-report.json](scripts/task-complexity-report.json)

</details>



This page documents the task expansion system, which enables AI-powered breakdown of complex tasks into manageable subtasks. Task expansion is a core capability that transforms high-level task descriptions into detailed implementation steps through structured subtask generation. For information about analyzing task complexity before expansion, see [Complexity Analysis](3.5). For information about the overall task structure and operations, see [Task Structure and Tagged Lists](3.1).

## Subtask Data Model

Subtasks are child tasks nested within a parent task, stored in the parent's `subtasks` array. Each subtask follows the same data structure as top-level tasks but with a sequential numeric ID scoped to its parent.

### Subtask Structure

```json
{
  "id": 1,
  "title": "Implement user authentication",
  "description": "Create authentication system",
  "status": "pending",
  "subtasks": [
    {
      "id": 1,
      "title": "Set up JWT authentication",
      "description": "Implement JWT token generation and validation",
      "status": "pending",
      "dependencies": [],
      "testStrategy": "Unit tests for token validation"
    },
    {
      "id": 2,
      "title": "Create login endpoint",
      "description": "POST /api/login endpoint with email/password",
      "status": "pending",
      "dependencies": [1],
      "testStrategy": "Integration test for login flow"
    }
  ]
}
```

**Subtask ID Format:**
- **Internal storage**: Sequential numeric IDs (1, 2, 3...) within parent's `subtasks` array.
- **Display format**: `parentId.subtaskId` (e.g., "5.2" means subtask 2 of task 5) [scripts/modules/task-manager/update-subtask-by-id.js:140-143]().
- **API storage**: May use display IDs like "HAM-2611" for subtasks, which are treated as regular task IDs [scripts/modules/task-manager/update-subtask-by-id.js:96-99]().

**Sources:** [scripts/modules/task-manager/expand-task.js:211-214](), [scripts/modules/task-manager/update-subtask-by-id.js:140-143]()

## Task Expansion Workflow

The `expand-task` command uses AI to generate detailed subtasks from a high-level task description. Expansion integrates with complexity analysis, context gathering, and supports both append and replace modes.

### Expansion Process Diagram

```mermaid
graph TB
    CLI["CLI: tm expand --id=5"] --> expandTask["expandTask()"]
    MCP["MCP: expand_task tool"] --> expandTaskDirect["expandTaskDirect()"]
    
    expandTaskDirect --> expandTask
    
    expandTask --> tryRemote["tryExpandViaRemote()"]
    tryRemote -->|API Storage| RemoteExpand["TmCore.tasks.expandTask()"]
    tryRemote -->|File Storage| FileExpand["Continue with file logic"]
    
    FileExpand --> LoadTask["Load parent task from tasks.json"]
    LoadTask --> ForceCheck{Force flag?}
    ForceCheck -->|true| ClearExisting["Clear existing subtasks"]
    ForceCheck -->|false| AppendMode["Keep existing subtasks"]
    
    ClearExisting --> GatherContext
    AppendMode --> GatherContext
    
    GatherContext["ContextGatherer.gather()"] --> CheckComplexity["Read complexity-report.json"]
    CheckComplexity -->|Found| UseRecommendation["Use recommendedSubtasks count"]
    CheckComplexity -->|Not Found| UseDefault["Use config default or --num"]
    
    UseRecommendation --> BuildPrompts
    UseDefault --> BuildPrompts
    
    BuildPrompts["PromptManager.loadPrompt('expand-task')"] --> DetermineVariant{Variant?}
    DetermineVariant -->|expansionPrompt exists| ComplexityVariant["Use 'complexity-report' variant"]
    DetermineVariant -->|useResearch=true| ResearchVariant["Use 'research' variant"]
    DetermineVariant -->|default| DefaultVariant["Use 'default' variant"]
    
    ComplexityVariant --> CallAI
    ResearchVariant --> CallAI
    DefaultVariant --> CallAI
    
    CallAI["generateObjectService()"] --> ParseSubtasks["Parse subtasks array from AI"]
    ParseSubtasks --> AppendToTask["Append to task.subtasks array"]
    AppendToTask --> WriteFile["writeJSON(tasks.json)"]
    WriteFile --> ReturnResult["Return {task, telemetryData}"]
```

**Sources:** [scripts/modules/task-manager/expand-task.js:45-91](), [scripts/modules/task-manager/expand-task.js:111-146](), [scripts/modules/task-manager/expand-task.js:211-260]()

### Expansion Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `taskId` | number/string | ID of task to expand | Required |
| `numSubtasks` | number | Target subtask count (overrides complexity report) | From complexity report or config |
| `useResearch` | boolean | Use research AI role for web-enabled expansion | false |
| `additionalContext` | string | Extra context to include in expansion prompt | "" |
| `force` | boolean | Replace existing subtasks instead of appending | false |

**Sources:** [scripts/modules/task-manager/expand-task.js:45-53]()

## Complexity-Driven Expansion

Task expansion integrates tightly with complexity analysis to determine optimal subtask count and use specialized expansion prompts.

### Complexity Integration Flow

```mermaid
graph TB
    AnalyzeCmd["tm analyze-complexity"] --> GenerateReport["Generate complexity-report.json"]
    GenerateReport --> ComplexityData["complexityAnalysis: [{taskId, score, recommendedSubtasks, expansionPrompt}]"]
    
    ExpandCmd["tm expand --id=5"] --> ReadReport["Read complexity-report.json"]
    ReadReport --> FindAnalysis{Task analysis found?}
    
    FindAnalysis -->|Yes| ExtractData["Extract for task:
    - complexityScore
    - recommendedSubtasks
    - reasoning
    - expansionPrompt"]
    
    FindAnalysis -->|No| UseDefaults["Use config defaults"]
    
    ExtractData --> DetermineCount{numSubtasks arg provided?}
    DetermineCount -->|Yes| UseExplicit["Use explicit count"]
    DetermineCount -->|No| UseRecommended["Use recommendedSubtasks from report"]
    
    UseRecommended --> SelectVariant{expansionPrompt exists?}
    UseExplicit --> SelectVariant
    UseDefaults --> SelectVariant
    
    SelectVariant -->|Yes| LoadComplexityVariant["Load 'complexity-report' prompt variant
    with expansionPrompt and reasoning"]
    SelectVariant -->|No| LoadDefaultVariant["Load 'default' or 'research' variant"]
    
    LoadComplexityVariant --> GenerateSubtasks["generateObjectService()
    with specialized prompt"]
    LoadDefaultVariant --> GenerateSubtasks
```

**Sources:** [scripts/modules/task-manager/expand-task.js:148-201](), [scripts/modules/task-manager/analyze-task-complexity.js:243-285]()

### Complexity Report Structure

The complexity report provides expansion guidance for each analyzed task, including a `recommendedSubtasks` count and a specific `expansionPrompt` [scripts/task-complexity-report.json:28-34]().

```json
{
  "complexityAnalysis": [
    {
      "taskId": 1,
      "taskTitle": "Task 1",
      "complexityScore": 5,
      "recommendedSubtasks": 3,
      "expansionPrompt": "Break down this task with a focus on task 1.",
      "reasoning": "Automatically added due to missing analysis in AI response."
    }
  ]
}
```

**Sources:** [scripts/task-complexity-report.json:28-34](), [scripts/modules/task-manager/expand-task.js:159-170]()

## Manual Subtask Management

Beyond AI-powered expansion, subtasks can be manually created, modified, and removed through dedicated commands.

### Subtask Management Operations

```mermaid
graph LR
    subgraph "Create Subtasks"
        Expand["expand-task
        (AI generation)"] --> SubtasksArray["task.subtasks[]"]
        AddSubtask["add-subtask
        (manual creation)"] --> SubtasksArray
    end
    
    subgraph "Modify Subtasks"
        SubtasksArray --> UpdateSubtask["update-subtask
        (append info)"]
        SubtasksArray --> SetStatus["set-status
        (change status)"]
        UpdateSubtask --> SubtasksArray
        SetStatus --> SubtasksArray
    end
    
    subgraph "Remove Subtasks"
        SubtasksArray --> RemoveSubtask["remove-subtask
        (delete or convert)"]
        SubtasksArray --> ClearSubtasks["clear-subtasks
        (remove all)"]
        RemoveSubtask --> |convert=true| NewTask["Create standalone task"]
        RemoveSubtask --> |default| Deleted["Subtask removed"]
        ClearSubtasks --> AllDeleted["All subtasks removed"]
    end
```

**Sources:** [scripts/modules/task-manager/expand-task.js:45-53](), [mcp-server/src/tools/update-subtask.js:25-26]()

## Updating Subtasks

The `update-subtask` command appends timestamped information to a subtask's details field without replacing existing content.

### update-subtask Function Flow

```mermaid
graph TB
    UpdateCmd["tm update-subtask --id=5.2 --prompt='Added error handling'"] --> updateSubtaskById
    MCPTool["MCP: update_subtask tool"] --> updateSubtaskByIdDirect
    
    updateSubtaskByIdDirect --> updateSubtaskById
    
    updateSubtaskById --> tryUpdateViaRemote["tryUpdateViaRemote()"]
    tryRemote -->|API Storage| RemoteUpdate["TmCore.tasks.updateTask(HAM-2611)"]
    tryRemote -->|File Storage| FileUpdate["Continue with file logic"]
    
    FileUpdate --> ParseId["Parse '5.2' -> parent=5, subtask=2"]
    ParseId --> ValidateFormat{Valid format?}
    ValidateFormat -->|No| ErrorResponse["Error: Invalid subtask ID format"]
    ValidateFormat -->|Yes| FindParent["Find parent task by ID"]
    
    FindParent --> FindSubtask["Find subtask in parent.subtasks by ID"]
    FindSubtask --> MetadataCheck{Only metadata?}
    MetadataCheck -->|Yes| MergeMetadata["Merge metadata, skip AI"]
    MetadataCheck -->|No| GatherContext["ContextGatherer.gather()"]
    
    GatherContext --> BuildPrompts["PromptManager.loadPrompt('update-subtask')"]
    BuildPrompts --> CallAI["generateTextService()
    (uses text, not structured)"]
    
    CallAI --> TimestampWrap["Wrap response:
    <info added on TIMESTAMP>
    AI response text
    </info added on TIMESTAMP>"]
    
    TimestampWrap --> AppendDetails["Append to subtask.details"]
    MergeMetadata --> WriteFile
    AppendDetails --> WriteFile["writeJSON(tasks.json)"]
    WriteFile --> ReturnResult["Return {updatedSubtask, telemetryData}"]
```

**Sources:** [scripts/modules/task-manager/update-subtask-by-id.js:43-120](), [scripts/modules/task-manager/update-subtask-by-id.js:140-191](), [mcp-server/src/core/direct-functions/update-subtask-by-id.js:29-108]()

### Timestamped Information Appending

Unlike `update-task` which can do full rewrites, `update-subtask` always appends information with timestamps to maintain a history of changes [mcp-server/src/tools/update-subtask.js:25-26]().

**Sources:** [mcp-server/src/tools/update-subtask.js:25-26](), [scripts/modules/task-manager/update-subtask-by-id.js:30-33]()

## Subtask Dependencies

Subtasks can have dependencies on other subtasks within the same parent task. Dependencies are represented as numeric IDs that reference sibling subtasks.

### Subtask Dependency Rules

| Dependency Type | Format | Example | Validation |
|----------------|--------|---------|------------|
| Sibling subtask | Numeric ID | `[1, 2]` in subtask 3 | Must be < current subtask ID |
| Parent task | Not allowed | N/A | Dependencies filtered during expansion |
| Other task | Not allowed | N/A | Cross-task dependencies handled at parent level |

**Sources:** [scripts/modules/task-manager/update-task-by-id.js:138-145]()

## Force vs. Append Mode

The `expand-task` command supports two modes for handling existing subtasks:

### Expansion Modes

```mermaid
graph TB
    ExpandTask["expand-task --id=5"] --> CheckForce{--force flag?}
    
    CheckForce -->|true| ReplaceMode["Force/Replace Mode"]
    CheckForce -->|false| AppendMode["Append Mode (default)"]
    
    ReplaceMode --> ClearExisting["Clear task.subtasks array
    (set to empty [])"]
    AppendMode --> KeepExisting["Keep existing subtasks"]
    
    ClearExisting --> GenerateNew["Generate N new subtasks"]
    KeepExisting --> GenerateMore["Generate M additional subtasks
    (IDs start at length+1)"]
    
    GenerateNew --> ResultReplace["task.subtasks = [1,2,3...N]"]
    GenerateMore --> ResultAppend["task.subtasks = [existing..., new...]"]
    
    ResultReplace --> Calculate["Calculate nextSubtaskId = 1"]
    ResultAppend --> Calculate2["Calculate nextSubtaskId = existing.length + 1"]
```

**Sources:** [scripts/modules/task-manager/expand-task.js:111-117]()

### Use Cases

- **Append Mode (default)**: Adding more detail to an existing task breakdown. It preserves completed subtasks and appends new ones [scripts/modules/task-manager/expand-task.js:28]().
- **Force Mode (`--force`)**: Complete rework of task breakdown. It clears existing subtasks before generating new ones [scripts/modules/task-manager/expand-task.js:111-117]().

**Sources:** [scripts/modules/task-manager/expand-task.js:28](), [scripts/modules/task-manager/expand-task.js:111-117]()

## Context Gathering for Expansion

Task expansion uses `ContextGatherer` to collect relevant information from the codebase and related tasks, providing the AI with rich context for generating accurate subtasks.

### Context Gathering Process

```mermaid
graph TB
    expandTask["expandTask(taskId)"] --> InitGatherer["new ContextGatherer(projectRoot, tag)"]
    
    InitGatherer --> FlattenTasks["flattenTasksWithSubtasks(allTasks)
    Creates searchable task list"]
    
    FlattenTasks --> FuzzySearch["new FuzzyTaskSearch(allTasks, 'expand-task')"]
    
    FuzzySearch --> BuildQuery["searchQuery = task.title + task.description"]
    
    BuildQuery --> FindRelevant["fuzzySearch.findRelevantTasks(query, {
      maxResults: 5,
      includeSelf: true
    })"]
    
    FindRelevant --> ExtractIds["fuzzySearch.getTaskIds(results)
    Get IDs of relevant tasks"]
    
    ExtractIds --> MergeIds["finalTaskIds = [taskId, ...relevantTaskIds]
    Deduplicate with Set"]
    
    MergeIds --> GatherContext["contextGatherer.gather({
      tasks: finalTaskIds,
      format: 'research'
    })"]
    
    GatherContext --> ReturnContext["gatheredContext = contextResult.context"]
    
    ReturnContext --> IncludeInPrompt["Include in expansion prompt:
    # Project Context
    {gatheredContext}"]
```

**Sources:** [scripts/modules/task-manager/expand-task.js:120-146](), [scripts/modules/task-manager/update-task-by-id.js:205-231]()

## MCP Integration

All subtask operations are available through MCP tools for AI agent integration.

### MCP Subtask Tools

```mermaid
graph TB
    subgraph "MCP Tools"
        expand_task["expand_task
        {id, num, research, force}"] --> expandTaskDirect
        
        update_subtask["update_subtask
        {id, prompt, research, metadata}"] --> updateSubtaskByIdDirect
        
        update_task["update_task
        {id, prompt, research, append, metadata}"] --> updateTaskByIdDirect
    end
    
    subgraph "Direct Functions"
        expandTaskDirect["expandTaskDirect()"] --> expandTask
        updateSubtaskByIdDirect["updateSubtaskByIdDirect()"] --> updateSubtaskById
        updateTaskByIdDirect["updateTaskByIdDirect()"] --> updateTaskById
    end
    
    subgraph "Core Functions"
        expandTask["expandTask()
        scripts/modules/task-manager/expand-task.js"]
        
        updateSubtaskById["updateSubtaskById()
        scripts/modules/task-manager/update-subtask-by-id.js"]
        
        updateTaskById["updateTaskById()
        scripts/modules/task-manager/update-task-by-id.js"]
    end
```

**Sources:** [mcp-server/src/tools/expand-task.js:1-50](), [mcp-server/src/tools/update-subtask.js:22-52](), [mcp-server/src/tools/update-task.js:21-59]()

### API vs. File Storage Behavior

The subtask system adapts to the storage backend via the bridge pattern:

- **File Storage**: Subtask IDs must be in format `parentId.subtaskId` (e.g., "5.2") [scripts/modules/task-manager/update-subtask-by-id.js:123-127]().
- **API Storage**: Subtask IDs like "HAM-2611" are valid as they are treated as regular task IDs [scripts/modules/task-manager/update-subtask-by-id.js:96-99]().

**Sources:** [scripts/modules/task-manager/update-subtask-by-id.js:96-99](), [scripts/modules/task-manager/update-subtask-by-id.js:123-127]()

---

# Page: Complexity Analysis

# Complexity Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-models-md.yml](.github/workflows/update-models-md.yml)
- [docs/models.md](docs/models.md)
- [docs/scripts/models-json-to-markdown.js](docs/scripts/models-json-to-markdown.js)
- [mcp-server/src/core/direct-functions/analyze-task-complexity.js](mcp-server/src/core/direct-functions/analyze-task-complexity.js)
- [mcp-server/src/core/direct-functions/expand-all-tasks.js](mcp-server/src/core/direct-functions/expand-all-tasks.js)
- [mcp-server/src/core/direct-functions/expand-task.js](mcp-server/src/core/direct-functions/expand-task.js)
- [mcp-server/src/core/direct-functions/update-subtask-by-id.js](mcp-server/src/core/direct-functions/update-subtask-by-id.js)
- [mcp-server/src/core/direct-functions/update-task-by-id.js](mcp-server/src/core/direct-functions/update-task-by-id.js)
- [mcp-server/src/core/direct-functions/update-tasks.js](mcp-server/src/core/direct-functions/update-tasks.js)
- [mcp-server/src/tools/analyze.js](mcp-server/src/tools/analyze.js)
- [mcp-server/src/tools/expand-task.js](mcp-server/src/tools/expand-task.js)
- [mcp-server/src/tools/update-subtask.js](mcp-server/src/tools/update-subtask.js)
- [mcp-server/src/tools/update-task.js](mcp-server/src/tools/update-task.js)
- [mcp-server/src/tools/update.js](mcp-server/src/tools/update.js)
- [scripts/modules/task-manager/analyze-task-complexity.js](scripts/modules/task-manager/analyze-task-complexity.js)
- [scripts/modules/task-manager/expand-task.js](scripts/modules/task-manager/expand-task.js)
- [scripts/modules/task-manager/update-subtask-by-id.js](scripts/modules/task-manager/update-subtask-by-id.js)
- [scripts/modules/task-manager/update-task-by-id.js](scripts/modules/task-manager/update-task-by-id.js)
- [scripts/modules/task-manager/update-tasks.js](scripts/modules/task-manager/update-tasks.js)
- [scripts/task-complexity-report.json](scripts/task-complexity-report.json)
- [tests/unit/scripts/modules/task-manager/setup.js](tests/unit/scripts/modules/task-manager/setup.js)
- [tests/unit/scripts/modules/utils-tag-aware-paths.test.js](tests/unit/scripts/modules/utils-tag-aware-paths.test.js)

</details>



## Purpose and Scope

The Complexity Analysis system evaluates tasks to determine their implementation complexity on a 1-10 scale and generates recommendations for breaking them down into subtasks. This system serves two primary functions:

1.  **Automated complexity scoring**: Assigns a numeric complexity score (1-10) to each task based on AI analysis of its scope, requirements, and implementation details.
2.  **Expansion guidance**: Generates task-specific prompts and subtask recommendations that inform the [Task Expansion and Subtasks](#3.4) system.

The analysis produces a persistent **complexity report** stored in `.taskmaster/task-complexity-report.json` (or tag-specific paths for non-master tags). This report is automatically consumed by the `expand-task` command to determine optimal subtask counts and expansion strategies [scripts/modules/task-manager/expand-task.js:153-184]().

Sources: [scripts/modules/task-manager/analyze-task-complexity.js:29-88](), [scripts/modules/task-manager/expand-task.js:153-184]()

---

## Complexity Scoring System

### Score Scale and Thresholds

Tasks are scored on a **1-10 scale**. The default threshold for flagging tasks as requiring expansion is **5** [scripts/modules/task-manager/analyze-task-complexity.js:51]().

| Score Range | Complexity Level | Recommended Subtasks | Typical Characteristics |
| :--- | :--- | :--- | :--- |
| 1-4 | Low | 0-2 | Simple, well-defined tasks requiring minimal decomposition |
| 5-7 | Medium | 3-5 | Moderate scope requiring structured breakdown |
| 8-10 | High | 6+ | Complex, multi-faceted tasks requiring extensive decomposition |

### Scoring Criteria

The AI evaluates multiple dimensions when assigning complexity scores:
*   **Technical scope**: Number of systems, files, or components involved.
*   **Dependency complexity**: Interaction with other tasks and external systems.
*   **Implementation uncertainty**: Ambiguity in requirements or approach.
*   **Contextual difficulty**: Project-specific factors gathered through fuzzy search and context analysis [scripts/modules/task-manager/analyze-task-complexity.js:189-222]().

Sources: [scripts/modules/task-manager/analyze-task-complexity.js:51-180](), [scripts/task-complexity-report.json:11-43]()

---

## Command Interface

### CLI Command
The `analyze-complexity` command is the primary entry point for generating reports.

```bash
# Analyze all active tasks
task-master analyze-complexity

# Analyze specific tasks by ID
task-master analyze-complexity --id=1,3,5

# Analyze a range of tasks
task-master analyze-complexity --from=10 --to=20

# Use research mode (Perplexity) for deeper analysis
task-master analyze-complexity --research
```

### MCP Tool Interface
The MCP server exposes `analyze_task_complexity` as a tool for AI agents [mcp-server/src/tools/analyze.js]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `threshold` | number | Minimum complexity score to flag for expansion (default: 5) |
| `research` | boolean | Use research AI role (Perplexity) for analysis |
| `ids` | string | Comma-separated task IDs to analyze |
| `from` | number | Starting task ID in range |
| `to` | number | Ending task ID in range |

Sources: [scripts/modules/task-manager/analyze-task-complexity.js:48-65](), [mcp-server/src/core/direct-functions/analyze-task-complexity.js:1-28]()

---

## Analysis Process Flow

### High-Level Data Flow
This diagram bridges the Natural Language intent (Complexity Analysis) to the Code Entity Space.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["'Analyze how hard these tasks are'"]
    end

    subgraph "Code Entity Space: @tm/cli & @tm/core"
        Cmd["analyzeTaskComplexity()<br/>scripts/modules/task-manager/analyze-task-complexity.js"]
        Read["readJSON()<br/>scripts/modules/utils.js"]
        Fuzzy["FuzzyTaskSearch<br/>scripts/modules/utils/fuzzyTaskSearch.js"]
        Ctx["ContextGatherer<br/>scripts/modules/utils/contextGatherer.js"]
        AIService["generateObjectService()<br/>scripts/modules/ai-services-unified.js"]
    end

    subgraph "Storage Space"
        TasksFile["tasks.json"]
        ReportFile["task-complexity-report.json"]
    end

    UserIntent --> Cmd
    Cmd --> Read
    Read -.-> TasksFile
    Cmd --> Fuzzy
    Cmd --> Ctx
    Cmd --> AIService
    AIService --> ReportFile
```
Sources: [scripts/modules/task-manager/analyze-task-complexity.js:48-421](), [scripts/modules/utils.js:9-12]()

### Task Filtering Logic
The system applies a multi-stage filtering process before sending data to the AI:
1.  **Status Filter**: Only analyzes tasks with status `pending`, `blocked`, or `in-progress` [scripts/modules/task-manager/analyze-task-complexity.js:122-125]().
2.  **ID Filter**: When `options.id` is provided, it filters for specific IDs [scripts/modules/task-manager/analyze-task-complexity.js:127-156]().
3.  **Range Filter**: Uses `fromId` and `toId` to filter tasks within a specific numeric range [scripts/modules/task-manager/analyze-task-complexity.js:158-180]().

Sources: [scripts/modules/task-manager/analyze-task-complexity.js:121-187]()

---

## Complexity Report Structure

### File Location
Reports are stored in tag-aware locations via `resolveComplexityReportOutputPath()` [scripts/modules/task-manager/analyze-task-complexity.js:76-80]():
*   **Master**: `.taskmaster/task-complexity-report.json`
*   **Tagged**: `.taskmaster/[tag]/task-complexity-report.json`

### Report Schema
The report consists of a `meta` object and a `complexityAnalysis` array [scripts/task-complexity-report.json:1-11]().

```mermaid
classDiagram
    class ComplexityReport {
        +meta MetaObj
        +complexityAnalysis AnalysisItem[]
    }
    class MetaObj {
        +generatedAt string
        +tasksAnalyzed number
        +thresholdScore number
        +usedResearch boolean
    }
    class AnalysisItem {
        +taskId number
        +taskTitle string
        +complexityScore number
        +recommendedSubtasks number
        +expansionPrompt string
        +reasoning string
    }
    ComplexityReport *-- MetaObj
    ComplexityReport *-- AnalysisItem
```
Sources: [scripts/task-complexity-report.json:1-45](), [scripts/modules/task-manager/analyze-task-complexity.js:524-580]()

---

## Integration with Task Expansion

The `expand-task` command consumes the complexity report to customize subtask generation.

### Subtask Count Resolution
The number of subtasks generated is determined by the following priority [scripts/modules/task-manager/expand-task.js:186-201]():
1.  Explicit `numSubtasks` parameter passed to the command.
2.  `recommendedSubtasks` from the `task-complexity-report.json`.
3.  System default from `getDefaultSubtasks(session)`.

### Prompt Customization
If a task has an `expansionPrompt` in the complexity report, the `expand-task` logic uses the `complexity-report` variant of the prompt [scripts/modules/task-manager/expand-task.js:274-285](). This allows the analysis phase to provide specific instructions (e.g., "Focus on security headers") to the expansion phase.

```mermaid
graph LR
    subgraph "Code Entities"
        Expand["expandTask()<br/>scripts/modules/task-manager/expand-task.js"]
        Report["readJSON(complexityReportPath)"]
        PromptMgr["getPromptManager()"]
    end

    Report -->|"taskAnalysis"| Expand
    Expand -->|"variantKey: 'complexity-report'"| PromptMgr
    PromptMgr -->|"systemPrompt / userPrompt"| Expand
```
Sources: [scripts/modules/task-manager/expand-task.js:153-285](), [scripts/modules/prompt-manager.js]()

---

## AI Service Integration

The analysis uses `generateObjectService` to ensure structured output following the `COMMAND_SCHEMAS['analyze-complexity']` [scripts/modules/task-manager/analyze-task-complexity.js:415-421]().

### Missing Analysis Handling
If the AI fails to provide analysis for a specific task in the requested set, the system backfills it with a default "Medium" complexity score (5) and a generic expansion prompt [scripts/modules/task-manager/analyze-task-complexity.js:435-468]().

### Context Gathering
Before calling the AI, the system uses `FuzzyTaskSearch` and `ContextGatherer` to find related tasks and project details, ensuring the complexity score reflects the actual codebase environment [scripts/modules/task-manager/analyze-task-complexity.js:189-222]().

Sources: [scripts/modules/task-manager/analyze-task-complexity.js:189-222](), [scripts/modules/task-manager/analyze-task-complexity.js:435-468](), [scripts/modules/ai-services-unified.js:15-26]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/sync-manifest-version.mjs](.github/scripts/sync-manifest-version.mjs)
- [.mcpbignore](.mcpbignore)
- [icon.png](icon.png)
- [manifest.json](manifest.json)
- [scripts/modules/dependency-manager.js](scripts/modules/dependency-manager.js)
- [scripts/modules/task-manager/clear-subtasks.js](scripts/modules/task-manager/clear-subtasks.js)
- [scripts/modules/task-manager/find-next-task.js](scripts/modules/task-manager/find-next-task.js)
- [scripts/modules/task-manager/list-tasks.js](scripts/modules/task-manager/list-tasks.js)
- [scripts/modules/task-manager/set-task-status.js](scripts/modules/task-manager/set-task-status.js)
- [scripts/modules/utils.js](scripts/modules/utils.js)
- [taskmaster.mcpb](taskmaster.mcpb)
- [tests/fixtures/sample-tasks.js](tests/fixtures/sample-tasks.js)
- [tests/unit/dependency-manager.test.js](tests/unit/dependency-manager.test.js)
- [tests/unit/scripts/modules/task-manager/expand-all-tasks.test.js](tests/unit/scripts/modules/task-manager/expand-all-tasks.test.js)

</details>



This document covers the task dependency system in Task Master AI, including how dependencies are represented, validated, and enforced. Dependencies determine the order in which tasks can be executed, with the system ensuring that dependent tasks are blocked until their prerequisites are completed.

For information about task creation and modification, see [Task Operations](3.2). For details on how dependencies affect task selection, see the `next` command documentation in [Task Viewing Commands](4.2).

---

## Dependency Model and Data Structure

Task Master implements a directed acyclic graph (DAG) dependency model where tasks can depend on other tasks being completed before they can begin. Dependencies are stored as an array of task IDs in the task object's `dependencies` field.

### Task Dependency Schema

```mermaid
graph LR
    Task1["Task Object<br/>{id, title, status,<br/>dependencies: []}"]
    Task2["Task 1<br/>id: 1<br/>status: 'done'"]
    Task3["Task 2<br/>id: 2<br/>status: 'pending'<br/>dependencies: [1]"]
    Task4["Task 3<br/>id: 3<br/>status: 'pending'<br/>dependencies: [1, 2]"]
    
    Task1 -->|"Example instances"| Task2
    Task1 -->|"Example instances"| Task3
    Task1 -->|"Example instances"| Task4
    
    Task3 -.->|"depends on"| Task2
    Task4 -.->|"depends on"| Task2
    Task4 -.->|"depends on"| Task3
```

**Dependency Types Supported:**

| Dependency Type | Format | Example | Description |
|----------------|---------|---------|-------------|
| Task-to-Task | `number` | `1` | Main task depends on other main tasks |
| Task-to-Subtask | `string` | `"22.1"` | Main task depends on specific subtask |
| Subtask-to-Task | `number` | `1` | Subtask depends on main task |
| Subtask-to-Subtask | `string` | `"5.2"` | Subtask depends on another subtask |

The system uses `formatTaskId` to normalize inputs, ensuring that dot-notation strings (e.g., `"1.2"`) and numeric IDs are handled consistently.

**Sources:** [scripts/modules/dependency-manager.js:64-72](), [scripts/modules/task-manager/find-next-task.js:28-35]()

---

## Dependency Resolution and Task Ordering

The dependency system directly impacts task execution order. The `findNextTask` function traverses the task list to identify the next eligible task by checking dependency satisfaction.

### Next Task Selection Algorithm

```mermaid
graph TB
    Start["findNextTask()"] --> ReadTasks["Read tasks.json<br/>Filter by status: pending | in-progress"]
    ReadTasks --> SubtaskCheck["1. Check Subtasks of<br/>'in-progress' parents"]
    
    SubtaskCheck --> LoopST["Iterate subtasks"]
    LoopST --> CheckSTDeps{"All dependencies<br/>status === 'done'?"}
    CheckSTDeps -->|"Yes"| ReturnST["Return Subtask"]
    
    SubtaskCheck -->|"No eligible subtasks"| TopLevel["2. Check Top-Level Tasks"]
    TopLevel --> LoopTL["Iterate tasks<br/>in priority order"]
    
    LoopTL --> CheckTLDeps{"All dependencies<br/>status === 'done'?"}
    
    CheckTLDeps -->|"Yes"| ReturnTL["Return Task"]
    CheckTLDeps -->|"No"| NextTL["Continue to next"]
    
    ReturnST --> Finish["Return work item"]
    ReturnTL --> Finish
```

**Key Logic in `findNextTask`:**
1. **Subtask Preference:** The system first looks for subtasks belonging to any parent task that is currently `in-progress`. This maintains focus on the active context [scripts/modules/task-manager/find-next-task.js:52-57]().
2. **Dependency Satisfaction:** A task is eligible only if all IDs in its `dependencies` array exist in the `completedIds` set (tasks with status `done` or `completed`) [scripts/modules/task-manager/find-next-task.js:65-67]().
3. **Tie-breaking:** If multiple tasks are eligible, they are sorted by Priority (High > Medium > Low), then by the number of dependencies (fewer first), and finally by ID [scripts/modules/task-manager/find-next-task.js:118-128]().

**Sources:** [scripts/modules/task-manager/find-next-task.js:24-136]()

---

## Adding and Removing Dependencies

### Add Dependency Logic

The `addDependency` function in `dependency-manager.js` performs several safety checks before modifying the task list.

```mermaid
graph TD
    Input["addDependency(taskId, depId)"] --> ExistCheck{"Do both<br/>tasks exist?"}
    ExistCheck -->|"No"| ExitErr["Log Error & Exit"]
    
    ExistCheck -->|"Yes"| SelfCheck{"Is taskId === depId?"}
    SelfCheck -->|"Yes"| ExitErr
    
    SelfCheck -->|"No"| CycleCheck["isCircularDependency()"]
    CycleCheck -->|"Cycle Detected"| ExitErr
    
    CycleCheck -->|"Safe"| Update["Push depId to<br/>task.dependencies[]"]
    Update --> Sort["Sort dependencies<br/>numerically"]
    Sort --> Save["writeJSON()"]
```

**Validation Rules:**
- **Self-Dependency:** A task cannot depend on itself. This includes checking subtask dot-notation (e.g., `1.1` cannot depend on `1.1`) [scripts/modules/dependency-manager.js:138-141]().
- **Circular References:** The system uses `isCircularDependency` to traverse the dependency chain. If the new dependency would create a loop, the operation is rejected [scripts/modules/dependency-manager.js:175-179]().
- **Sorting:** After adding, dependencies are sorted. Numbers come before strings (subtasks), and subtasks are sorted by parent ID then sub-ID [scripts/modules/dependency-manager.js:184-196]().

**Sources:** [scripts/modules/dependency-manager.js:54-232]()

---

## Dependency Validation and Fixing

The system provides tools to maintain the integrity of the dependency graph, especially after bulk updates or manual file edits.

### Validation Types

The `validateTaskDependencies` function (and the `validate-dependencies` command) checks for:
1. **Orphaned Dependencies:** References to task IDs that no longer exist in the `tasks.json` file.
2. **Circular Dependencies:** Chains like A -> B -> A.
3. **Status Inconsistency:** Tasks marked `done` that depend on tasks that are still `pending`.

### Automatic Fixing

The `fix-dependencies` command (implemented via `validateAndFixDependencies`) automatically cleans up the task list:
- **Removes** references to missing tasks.
- **Removes** duplicate dependency entries using `removeDuplicateDependencies`.
- **Ensures** subtask dependencies are cleaned up when subtasks are moved or removed via `cleanupSubtaskDependencies`.

**Sources:** [scripts/modules/dependency-manager.js:665-668](), [scripts/modules/task-manager/set-task-status.js:125-127]()

---

## Impact on Status Updates

Updating a task's status triggers dependency validation. When `setTaskStatus` is called, the system validates the entire dependency graph after the change to ensure no new violations were introduced.

```mermaid
sequenceDiagram
    participant CLI as set-task-status.js
    participant Storage as tasks.json
    participant Validator as dependency-manager.js
    
    CLI->>Storage: Read tasks for Tag
    CLI->>CLI: Update single task status
    CLI->>Storage: Write updated JSON
    CLI->>Validator: validateTaskDependencies(data.tasks)
    Validator-->>CLI: Log warnings if issues found
    CLI->>CLI: Display Success Box
```

**Sources:** [scripts/modules/task-manager/set-task-status.js:109-127]()

---

## Subtask Dependency Specifics

Subtasks have unique dependency behaviors:
- **Parent Context:** `findNextTask` prioritizes subtasks of `in-progress` parents to ensure logical workflow progression [scripts/modules/task-manager/find-next-task.js:56-57]().
- **Dot Notation:** Dependencies between subtasks of the same parent are tracked using the full ID (e.g., `1.1` depends on `1.2`) to avoid ambiguity [scripts/modules/dependency-manager.js:150-168]().
- **Clearing:** When subtasks are cleared from a task (e.g., via `clear-subtasks`), the system must ensure no other tasks are left with "dangling" references to those deleted sub-IDs [scripts/modules/task-manager/clear-subtasks.js:75-78]().

**Sources:** [scripts/modules/task-manager/find-next-task.js:28-35](), [scripts/modules/dependency-manager.js:150-168]()

---

## Summary of Dependency Commands

| Command | Implementation Function | Purpose |
|---------|-------------------------|---------|
| `add-dependency` | `addDependency` | Creates a relationship between two tasks/subtasks |
| `remove-dependency` | `removeDependency` | Deletes a relationship |
| `validate-dependencies` | `validateTaskDependencies` | Reports broken or circular links |
| `fix-dependencies` | `validateAndFixDependencies` | Automatically removes invalid links |

**Sources:** [scripts/modules/dependency-manager.js:54](), [scripts/modules/dependency-manager.js:234](), [scripts/modules/dependency-manager.js:665]()

---

# Page: Loop System

# Loop System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/src/commands/loop.command.spec.ts](apps/cli/src/commands/loop.command.spec.ts)
- [apps/cli/src/commands/loop.command.ts](apps/cli/src/commands/loop.command.ts)
- [packages/tm-core/src/index.ts](packages/tm-core/src/index.ts)
- [packages/tm-core/src/modules/loop/index.ts](packages/tm-core/src/modules/loop/index.ts)
- [packages/tm-core/src/modules/loop/loop-domain.ts](packages/tm-core/src/modules/loop/loop-domain.ts)
- [packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap](packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap)
- [packages/tm-core/src/modules/loop/presets/default.ts](packages/tm-core/src/modules/loop/presets/default.ts)
- [packages/tm-core/src/modules/loop/presets/duplication.ts](packages/tm-core/src/modules/loop/presets/duplication.ts)
- [packages/tm-core/src/modules/loop/presets/entropy.ts](packages/tm-core/src/modules/loop/presets/entropy.ts)
- [packages/tm-core/src/modules/loop/presets/linting.ts](packages/tm-core/src/modules/loop/presets/linting.ts)
- [packages/tm-core/src/modules/loop/presets/test-coverage.ts](packages/tm-core/src/modules/loop/presets/test-coverage.ts)
- [packages/tm-core/src/modules/loop/services/loop.service.spec.ts](packages/tm-core/src/modules/loop/services/loop.service.spec.ts)
- [packages/tm-core/src/modules/loop/services/loop.service.ts](packages/tm-core/src/modules/loop/services/loop.service.ts)
- [packages/tm-core/src/modules/loop/types.ts](packages/tm-core/src/modules/loop/types.ts)

</details>



The Loop System is an automated task execution framework that runs Claude Code in iterative cycles. It enables continuous AI-driven development by repeatedly invoking Claude with preset prompts or custom instructions, tracking progress, and managing completion states.

The loop system operates in two primary modes:
- **Default Preset**: Works through the Task Master backlog one task per iteration.
- **Quality Presets**: Performs focused, repetitive improvements such as increasing test coverage, fixing linting errors, or reducing code duplication.

## Core Components

The loop system is organized into three distinct layers to separate CLI concerns from business logic and execution orchestration.

| Component | Purpose | Location |
|-----------|---------|----------|
| `LoopDomain` | Public API facade for all loop operations; manages lifecycle and configuration. | [packages/tm-core/src/modules/loop/loop-domain.ts:21-200]() |
| `LoopService` | Execution engine that orchestrates process spawning (Claude CLI or Docker). | [packages/tm-core/src/modules/loop/services/loop.service.ts:22-181]() |
| `LoopCommand` | CLI implementation providing the `loop` command and user feedback. | [apps/cli/src/commands/loop.command.ts:32-144]() |
| **Presets** | Pre-defined system prompts for specific workflows. | [packages/tm-core/src/modules/loop/presets/index.ts:1-34]() |

### Architecture Overview

The following diagram illustrates the flow from a CLI command through the domain layer to the execution of Claude processes.

```mermaid
graph TB
    subgraph "CLI Layer"
        LoopCommand["LoopCommand<br/>apps/cli/src/commands/loop.command.ts"]
    end

    subgraph "Core Domain Layer"
        LoopDomain["LoopDomain<br/>packages/tm-core/src/modules/loop/loop-domain.ts"]
        LoopConfig["LoopConfig<br/>packages/tm-core/src/modules/loop/types.ts"]
    end

    subgraph "Execution Layer"
        LoopService["LoopService<br/>packages/tm-core/src/modules/loop/services/loop.service.ts"]
        Presets["Presets<br/>packages/tm-core/src/modules/loop/presets/"]
    end

    subgraph "External Processes"
        ClaudeCLI["Claude CLI<br/>(Local Process)"]
        DockerSandbox["Docker Sandbox<br/>(Isolated Container)"]
    end

    LoopCommand -- "run(config)" --> LoopDomain
    LoopDomain -- "buildConfig()" --> LoopConfig
    LoopDomain -- "instantiates" --> LoopService
    LoopService -- "loads" --> Presets
    LoopService -- "spawnSync / spawn" --> ClaudeCLI
    LoopService -- "docker sandbox run" --> DockerSandbox
```

**Sources:** [packages/tm-core/src/modules/loop/loop-domain.ts:21-200](), [packages/tm-core/src/modules/loop/services/loop.service.ts:22-181](), [apps/cli/src/commands/loop.command.ts:32-144]()

---

## Presets

Presets are built-in prompts that define the "rules of engagement" for Claude during a loop. Each preset focuses on a specific engineering outcome.

| Preset | Key Objective | Source File |
|--------|---------------|-------------|
| `default` | Implement one task from `task-master next` per iteration. | [packages/tm-core/src/modules/loop/presets/default.ts:1-27]() |
| `test-coverage` | Identify untested user-facing behavior and write meaningful tests. | [packages/tm-core/src/modules/loop/presets/test-coverage.ts:4-41]() |
| `linting` | Fix lint and type errors sequentially until the codebase is clean. | [packages/tm-core/src/modules/loop/presets/linting.ts:4-34]() |
| `duplication` | Use tools like `jscpd` to find and refactor duplicated code. | [packages/tm-core/src/modules/loop/presets/duplication.ts:4-34]() |
| `entropy` | Address code smells like long functions or deep nesting. | [packages/tm-core/src/modules/loop/presets/entropy.ts:1-44]() |

### Default Preset Workflow
The `default` preset follows a structured TDD process:
1. Run `task-master next` to identify the current task [packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap:9-9]().
2. Implement the logic and write accompanying tests [packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap:12-14]().
3. Mark the task as `done` and commit the changes [packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap:15-16]().
4. Signal completion with `<loop-complete>ALL_DONE</loop-complete>` if no tasks remain [packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap:23-23]().

**Sources:** [packages/tm-core/src/modules/loop/presets/index.ts:23-33](), [packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap:1-178]()

---

## Sandbox Mode

Sandbox mode allows Claude to run inside a Docker container, providing an isolated environment for execution. This is controlled by the `--sandbox` flag in the CLI [apps/cli/src/commands/loop.command.ts:55-55]().

### Authentication Flow
Before running a loop in sandbox mode, the system verifies Docker and Claude authentication.

1. **Check Auth**: `LoopService.checkSandboxAuth()` runs a lightweight "Say OK" command in the sandbox [packages/tm-core/src/modules/loop/services/loop.service.ts:40-66]().
2. **Interactive Auth**: If not ready, `LoopService.runInteractiveAuth()` spawns an interactive Docker session for the user to log in [packages/tm-core/src/modules/loop/services/loop.service.ts:69-111]().

```mermaid
sequenceDiagram
    participant CLI as LoopCommand
    participant Domain as LoopDomain
    participant Svc as LoopService
    participant Docker as Docker Engine

    CLI->>Domain: checkSandboxAuth()
    Domain->>Svc: checkSandboxAuth()
    Svc->>Docker: spawnSync("docker sandbox run claude -p 'Say OK'")
    Docker-->>Svc: "OK"
    Svc-->>CLI: { ready: true }
    
    Note over CLI, Docker: If ready: false, CLI triggers runInteractiveAuth()
```

**Sources:** [packages/tm-core/src/modules/loop/services/loop.service.ts:40-111](), [apps/cli/src/commands/loop.command.ts:146-171]()

---

## Progress Tracking

The system maintains a continuous log of all loop activities in a progress file (default: `.taskmaster/progress.txt`) [packages/tm-core/src/modules/loop/types.ts:50-51]().

### Data Flow
1. **Initialization**: `LoopService.initProgressFile()` creates the file and writes a header containing the start time, preset, and max iterations [packages/tm-core/src/modules/loop/services/loop.service.ts:220-239]().
2. **Iteration Updates**: Before each iteration, the service generates a context header that tells Claude to read the progress file [packages/tm-core/src/modules/loop/services/loop.service.ts:273-287]().
3. **Finalization**: `LoopService.appendFinalSummary()` writes the total tasks completed and final status once the loop terminates [packages/tm-core/src/modules/loop/services/loop.service.ts:241-256]().

**Sources:** [packages/tm-core/src/modules/loop/services/loop.service.ts:220-256](), [packages/tm-core/src/modules/loop/types.ts:45-91]()

---

## Iteration Logic and Callbacks

The `LoopService.run()` method executes a loop for a specified number of iterations [packages/tm-core/src/modules/loop/services/loop.service.ts:114-176]().

### Iteration Resolution
The number of iterations is resolved by `LoopDomain.resolveIterations()`:
- If specified by the user (`-n`), that value is used [packages/tm-core/src/modules/loop/loop-domain.ts:159-161]().
- If using the `default` preset, it defaults to the count of pending tasks [packages/tm-core/src/modules/loop/loop-domain.ts:164-170]().
- Otherwise, it defaults to 10 [packages/tm-core/src/modules/loop/loop-domain.ts:173-173]().

### Output Callbacks
To support real-time feedback in the CLI while keeping the core library platform-agnostic, the system uses `LoopOutputCallbacks` [packages/tm-core/src/modules/loop/types.ts:25-40]().

- **`onIterationStart`**: Triggered when a new cycle begins [packages/tm-core/src/modules/loop/services/loop.service.ts:137-137]().
- **`onText` / `onToolUse`**: Used in `--verbose` mode to stream Claude's thoughts and actions [packages/tm-core/src/modules/loop/types.ts:28-31]().
- **`onIterationEnd`**: Provides the `LoopIteration` result containing status and duration [packages/tm-core/src/modules/loop/services/loop.service.ts:151-151]().

### Completion Statuses
An iteration (and the overall loop) can result in one of several statuses parsed from Claude's output [packages/tm-core/src/modules/loop/services/loop.service.ts:289-306]():
- `success`: Iteration finished normally.
- `complete`: Claude signaled the entire goal is finished via `<loop-complete>`.
- `blocked`: Claude signaled it cannot proceed via `<loop-blocked>`.
- `error`: The process crashed or returned a non-zero exit code.

**Sources:** [packages/tm-core/src/modules/loop/services/loop.service.ts:114-176](), [packages/tm-core/src/modules/loop/loop-domain.ts:138-174](), [packages/tm-core/src/modules/loop/types.ts:25-40]()

---

# Page: Hamster Integration

# Hamster Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [apps/cli/src/commands/auth.command.ts](apps/cli/src/commands/auth.command.ts)
- [apps/cli/src/commands/briefs.command.ts](apps/cli/src/commands/briefs.command.ts)
- [apps/cli/src/commands/context.command.ts](apps/cli/src/commands/context.command.ts)
- [apps/cli/src/commands/export.command.ts](apps/cli/src/commands/export.command.ts)
- [apps/cli/src/utils/auth-guard.ts](apps/cli/src/utils/auth-guard.ts)
- [apps/cli/src/utils/auth-ui.ts](apps/cli/src/utils/auth-ui.ts)
- [apps/cli/src/utils/org-selection.ts](apps/cli/src/utils/org-selection.ts)
- [packages/tm-bridge/src/bridge-types.ts](packages/tm-bridge/src/bridge-types.ts)
- [packages/tm-core/src/modules/auth/managers/auth-manager.spec.ts](packages/tm-core/src/modules/auth/managers/auth-manager.spec.ts)
- [packages/tm-core/src/modules/auth/managers/auth-manager.ts](packages/tm-core/src/modules/auth/managers/auth-manager.ts)
- [packages/tm-core/src/modules/auth/services/oauth-service.ts](packages/tm-core/src/modules/auth/services/oauth-service.ts)
- [packages/tm-core/src/modules/auth/services/session-manager.spec.ts](packages/tm-core/src/modules/auth/services/session-manager.spec.ts)
- [packages/tm-core/src/modules/auth/services/session-manager.ts](packages/tm-core/src/modules/auth/services/session-manager.ts)
- [packages/tm-core/src/modules/auth/types.ts](packages/tm-core/src/modules/auth/types.ts)
- [packages/tm-core/src/modules/integration/clients/supabase-client.spec.ts](packages/tm-core/src/modules/integration/clients/supabase-client.spec.ts)
- [packages/tm-core/src/modules/integration/services/export.service.ts](packages/tm-core/src/modules/integration/services/export.service.ts)
- [packages/tm-core/tsconfig.json](packages/tm-core/tsconfig.json)

</details>



This document covers Task Master's integration with the Hamster platform (tryhamster.com), which provides cloud-based team collaboration and AI-powered task generation. Hamster enables teams to create living briefs, manage tasks collaboratively, and leverage managed AI infrastructure without local API keys. For information about local file-based task storage, see [Data Flow and Storage](2.3). For authentication implementation details, see [Authentication and User Context](2.4).

## Overview and Operating Modes

Task Master supports two distinct operating modes that determine task storage and collaboration capabilities:

**Solo Mode (Taskmaster)**
- Tasks stored in local `.taskmaster/tasks.json` file via `FileStorage` [packages/tm-core/src/modules/storage/adapters/file-storage/index.ts:15-15]().
- Requires local AI model configuration and API keys in `.env`.
- Git-based version control for tasks (optional).
- Single-user workflow optimized for individual developers.

**Team Mode (Hamster)**
- Tasks stored in Hamster cloud (Supabase backend) [packages/tm-core/src/modules/auth/managers/auth-manager.ts:40-40]().
- AI model management handled by Hamster (no local API keys needed).
- Real-time synchronization across team members.
- Collaborative brief editing and refinement.
- CLI commands operate against remote entities via `TmCore` integration services.

The system detects the current operating mode by checking for brief context in `AuthManager` [apps/cli/src/commands/export.command.ts:159-160]().

## Authentication Architecture

The authentication system uses an OAuth 2.0 Authorization Code Flow with PKCE and E2E encryption [packages/tm-core/src/modules/auth/services/oauth-service.ts:2-9]().

### OAuth Flow Components

```mermaid
graph TB
    subgraph "CLI Layer (Presentation)"
        AuthCommand["AuthCommand<br/>(auth.command.ts)"]
        AuthGuard["ensureAuthenticated()<br/>(auth-guard.ts)"]
        AuthUI["authenticateWithBrowserMFA()<br/>(auth-ui.ts)"]
    end
    
    subgraph "Core Layer (@tm/core)"
        AuthManager["AuthManager<br/>(singleton)"]
        OAuthService["OAuthService"]
        SessionManager["SessionManager"]
        SupabaseClient["SupabaseAuthClient"]
    end
    
    subgraph "Storage Entities"
        ContextStore["ContextStore<br/>(state.json)"]
        SupabaseSession["Supabase Session<br/>(Encrypted)"]
    end
    
    subgraph "External Services"
        Supabase["Supabase Auth API"]
        HamsterApp["tryhamster.com<br/>(OAuth Entry)"]
    end
    
    AuthCommand --> AuthManager
    AuthGuard --> AuthUI
    AuthUI --> AuthManager
    
    AuthManager --> OAuthService
    AuthManager --> SessionManager
    AuthManager --> ContextStore
    
    OAuthService --> SupabaseClient
    SessionManager --> SupabaseClient
    
    SupabaseClient --> Supabase
    OAuthService --> HamsterApp
```

**Authentication Implementation**

| Step | Component | Logic |
|------|-----------|-------|
| 1. Start | `OAuthService.authenticate()` | Generates RSA keypair for E2E encryption [packages/tm-core/src/modules/auth/services/oauth-service.ts:154-156](). |
| 2. Initialize | `POST /api/auth/cli/start` | Sends public key to backend; backend manages PKCE `code_verifier` [packages/tm-core/src/modules/auth/services/oauth-service.ts:158-166](). |
| 3. Poll | `OAuthService.pollForCompletion()` | Polls backend until user completes browser auth [packages/tm-core/src/modules/auth/services/oauth-service.ts:197-201](). |
| 4. Decrypt | `cli-crypto.ts` | CLI decrypts tokens received from backend using private key [packages/tm-core/src/modules/auth/services/oauth-service.ts:7-8](). |
| 5. Persist | `ContextStore.saveContext()` | Saves `userId` and `email` to local state [packages/tm-core/src/modules/auth/services/oauth-service.ts:234-237](). |

**MFA Support**

Multi-factor authentication is handled via `AuthManager.verifyMFAWithRetry` [packages/tm-core/src/modules/auth/managers/auth-manager.ts:157-164](). It supports a `codeProvider` callback (usually an Inquirer prompt) and manages retry logic up to a `maxAttempts` limit [packages/tm-core/src/modules/auth/managers/auth-manager.ts:179-217]().

**Sources:** [apps/cli/src/commands/auth.command.ts:34-57](), [packages/tm-core/src/modules/auth/services/oauth-service.ts:1-248](), [packages/tm-core/src/modules/auth/managers/auth-manager.ts:107-130]()

## Organization and Brief Context

### Context Management System

The `ContextCommand` manages the user's workspace, allowing selection of organizations and specific briefs [apps/cli/src/commands/context.command.ts:39-59]().

```mermaid
graph LR
    subgraph "CLI Commands"
        tm_context["tm context"]
        tm_context_org["tm context org"]
        tm_context_brief["tm context brief"]
    end
    
    subgraph "Selection Logic"
        ensureOrg["ensureOrgSelected()"]
        selectBrief["selectBriefInteractive()"]
    end
    
    subgraph "State Management"
        AuthManager_update["AuthManager.updateContext()"]
        UserContext["UserContext Interface"]
    end
    
    tm_context_org --> ensureOrg
    tm_context_brief --> selectBrief
    ensureOrg --> AuthManager_update
    selectBrief --> AuthManager_update
    AuthManager_update --> UserContext
```

**UserContext Structure**

The `UserContext` interface tracks the active environment [packages/tm-core/src/modules/auth/types.ts:16-25]():

```typescript
export interface UserContext {
	orgId?: string;
	orgName?: string;
	orgSlug?: string;
	briefId?: string;
	briefName?: string;
	briefStatus?: string;
	briefUpdatedAt?: string;
	updatedAt: string;
}
```

**Auto-Selection Logic**

The `ensureOrgSelected` utility [apps/cli/src/utils/org-selection.ts:56-59]() implements smart selection:
- If only one organization exists, it is automatically selected [apps/cli/src/utils/org-selection.ts:88-94]().
- If multiple exist, the user is prompted with a list [apps/cli/src/utils/org-selection.ts:118-129]().

**Sources:** [apps/cli/src/commands/context.command.ts:1-130](), [apps/cli/src/utils/org-selection.ts:1-159](), [packages/tm-core/src/modules/auth/types.ts:16-25]()

## Export Command Workflow

The `export` command transitions local tasks from a specific tag into a Hamster brief [apps/cli/src/commands/export.command.ts:72-83]().

### Export Execution Flow

1.  **Authentication Guard**: Ensures the user is logged in and an organization is selected [apps/cli/src/commands/export.command.ts:140-142]().
2.  **Tag Selection**: Users select which local tag to export (e.g., `master`) [apps/cli/src/commands/export.command.ts:220-237]().
3.  **Task Loading**: Loads tasks from local `FileStorage` [apps/cli/src/commands/export.command.ts:235-237]().
4.  **Brief Generation**: Calls `ExportService.generateBriefFromTasks` to create the remote container [packages/tm-core/src/modules/integration/services/export.service.ts:260-263]().
5.  **Bulk Import**: Atomically pushes task data to the Hamster API [packages/tm-core/src/modules/integration/services/export.service.ts:272-274]().

**Task Transformation**

Tasks are mapped from the internal `Task` format to the `ImportTask` format required by Hamster [packages/tm-core/src/modules/integration/services/export.service.ts:45-68]().

| Feature | Mapping Logic |
| :--- | :--- |
| **Status** | Maps local statuses to `todo`, `in_progress`, `done`, or `blocked` [packages/tm-core/src/modules/integration/services/export.service.ts:53-53](). |
| **Priority** | Maps `critical` to Hamster's `urgent` [packages/tm-core/src/modules/integration/services/export.service.ts:55-55](). |
| **Hierarchy** | Preserves `parentId` and `dependencies` using `externalId` mapping [packages/tm-core/src/modules/integration/services/export.service.ts:56-58](). |

**Sources:** [apps/cli/src/commands/export.command.ts:137-215](), [packages/tm-core/src/modules/integration/services/export.service.ts:45-97]()

## Team Collaboration Features

### Brief Invitations

When creating a brief via PRD parsing or export, users can invite collaborators by email [packages/tm-core/src/modules/integration/services/export.service.ts:236-242]().

**Invitation Result Handling**

The `InvitationResult` interface tracks the status of each invited email [packages/tm-core/src/modules/integration/services/export.service.ts:102-106]():
- `sent`: Invitation email dispatched.
- `already_member`: User is already part of the organization.
- `already_invited`: A pending invitation already exists.
- `failed`: System error during dispatch.

### Brief Status Polling

For long-running AI operations (like generating tasks from a PRD), the CLI uses `BriefStatusResponse` to track progress [packages/tm-core/src/modules/integration/services/export.service.ts:204-219]().

```typescript
export interface BriefGenerationProgress {
	currentPhase: string;
	message: string;
	progress?: {
		parentTasksGenerated?: number;
		totalParentTasks?: number;
	};
}
```

The CLI polls the `getBriefStatus` endpoint until the status transitions to `completed` or `failed` [packages/tm-core/src/modules/integration/services/export.service.ts:224-231]().

**Sources:** [packages/tm-core/src/modules/integration/services/export.service.ts:102-106](), [packages/tm-core/src/modules/integration/services/export.service.ts:185-231]()

---

# Page: Autopilot and TDD Workflow

# Autopilot and TDD Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/src/commands/loop.command.spec.ts](apps/cli/src/commands/loop.command.spec.ts)
- [apps/cli/src/commands/loop.command.ts](apps/cli/src/commands/loop.command.ts)
- [apps/cli/src/ui/components/index.ts](apps/cli/src/ui/components/index.ts)
- [apps/cli/src/ui/components/watch-footer.component.ts](apps/cli/src/ui/components/watch-footer.component.ts)
- [apps/docs/capabilities/cli-root-commands.mdx](apps/docs/capabilities/cli-root-commands.mdx)
- [apps/docs/command-reference.mdx](apps/docs/command-reference.mdx)
- [packages/tm-bridge/package.json](packages/tm-bridge/package.json)
- [packages/tm-bridge/src/expand-bridge.ts](packages/tm-bridge/src/expand-bridge.ts)
- [packages/tm-bridge/src/index.ts](packages/tm-bridge/src/index.ts)
- [packages/tm-core/src/common/interfaces/storage.interface.ts](packages/tm-core/src/common/interfaces/storage.interface.ts)
- [packages/tm-core/src/index.ts](packages/tm-core/src/index.ts)
- [packages/tm-core/src/modules/integration/services/task-expansion.service.ts](packages/tm-core/src/modules/integration/services/task-expansion.service.ts)
- [packages/tm-core/src/modules/integration/services/task-retrieval.service.ts](packages/tm-core/src/modules/integration/services/task-retrieval.service.ts)
- [packages/tm-core/src/modules/loop/index.ts](packages/tm-core/src/modules/loop/index.ts)
- [packages/tm-core/src/modules/loop/loop-domain.ts](packages/tm-core/src/modules/loop/loop-domain.ts)
- [packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap](packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap)
- [packages/tm-core/src/modules/loop/presets/default.ts](packages/tm-core/src/modules/loop/presets/default.ts)
- [packages/tm-core/src/modules/loop/presets/duplication.ts](packages/tm-core/src/modules/loop/presets/duplication.ts)
- [packages/tm-core/src/modules/loop/presets/entropy.ts](packages/tm-core/src/modules/loop/presets/entropy.ts)
- [packages/tm-core/src/modules/loop/presets/linting.ts](packages/tm-core/src/modules/loop/presets/linting.ts)
- [packages/tm-core/src/modules/loop/presets/test-coverage.ts](packages/tm-core/src/modules/loop/presets/test-coverage.ts)
- [packages/tm-core/src/modules/loop/services/loop.service.spec.ts](packages/tm-core/src/modules/loop/services/loop.service.spec.ts)
- [packages/tm-core/src/modules/loop/services/loop.service.ts](packages/tm-core/src/modules/loop/services/loop.service.ts)
- [packages/tm-core/src/modules/loop/types.ts](packages/tm-core/src/modules/loop/types.ts)
- [packages/tm-core/src/modules/storage/adapters/api-storage.ts](packages/tm-core/src/modules/storage/adapters/api-storage.ts)
- [packages/tm-core/src/modules/tasks/services/task-file-generator.service.spec.ts](packages/tm-core/src/modules/tasks/services/task-file-generator.service.spec.ts)
- [packages/tm-core/src/modules/tasks/tasks-domain.ts](packages/tm-core/src/modules/tasks/tasks-domain.ts)

</details>



The Autopilot and TDD (Test-Driven Development) workflow in Task Master AI is orchestrated through the `loop` command system. This system allows AI agents to operate autonomously by executing a series of iterations to resolve tasks, fix bugs, or improve code quality based on structured presets.

## Autopilot Orchestration

The Autopilot system is managed by the `LoopDomain` facade, which coordinates the execution of AI agents (typically Claude Code) over multiple iterations. It handles sandbox environments, progress tracking, and state management.

### Key Classes and Implementation

- **`LoopDomain`**: Acts as the primary entry point for loop operations, providing methods to run, stop, and configure loops `[packages/tm-core/src/modules/loop/loop-domain.ts:21-21]()`. It manages lazy instantiation of the `LoopService` `[packages/tm-core/src/modules/loop/loop-domain.ts:23-23]()`.
- **`LoopService`**: The core logic engine that spawns AI processes using `node:child_process` `[packages/tm-core/src/modules/loop/services/loop.service.ts:5-5]()`. It supports both standard CLI execution and secure Docker sandbox modes `[packages/tm-core/src/modules/loop/services/loop.service.ts:143-146]()`.
- **`LoopCommand`**: The CLI wrapper that translates user flags into `LoopConfig` and handles real-time terminal output via callbacks `[apps/cli/src/commands/loop.command.ts:32-32]()`.

### Data Flow: CLI to AI Execution

The following diagram illustrates how a user command triggers the orchestrated loop.

**Autopilot Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant LC as "LoopCommand (apps/cli)"
    participant LD as "LoopDomain (tm-core)"
    participant LS as "LoopService (tm-core)"
    participant AI as "Claude Code / AI Agent"

    User->>LC: task-master loop --iterations 5
    LC->>LD: resolveIterations(options)
    LD-->>LC: iterationCount
    LC->>LD: run(config)
    LD->>LS: run(fullConfig)
    loop For each iteration
        LS->>LS: buildPrompt(config, index)
        LS->>AI: spawn process (Claude)
        AI-->>LS: stdout / stderr
        LS->>LC: execute callbacks (onText, onToolUse)
        LC-->>User: Display real-time progress
    end
    LS->>LD: return LoopResult
    LD-->>LC: result
    LC-->>User: Display final summary
```
Sources: `[apps/cli/src/commands/loop.command.ts:64-144]()`, `[packages/tm-core/src/modules/loop/loop-domain.ts:60-74]()`, `[packages/tm-core/src/modules/loop/services/loop.service.ts:114-176]()`.

## TDD Workflow Phases

The TDD workflow is primarily driven by the `default` preset, which instructs the AI to follow a strict "Red-Green-Refactor" pattern integrated with the Task Master task list.

### Workflow Phases
The AI agent is directed to follow these specific steps during an iteration:
1.  **Start**: Run `task-master next` to identify the highest priority actionable task `[packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap:9-9]()`.
2.  **Research**: Use `task-master show <id>` to understand requirements and existing code context `[packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap:10-10]()`.
3.  **Test (Red)**: Write a failing test that defines the expected behavior `[packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap:12-12]()`.
4.  **Implement (Green)**: Write the minimal code necessary to pass the test `[packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap:11-11]()`.
5.  **Verify**: Run type checks and the test suite to ensure no regressions `[packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap:13-14]()`.
6.  **Complete**: Update task status to `done` using `task-master set-status` `[packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap:15-15]()`.
7.  **Commit**: Generate a conventional commit message and finalize the changes `[packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap:16-16]()`.

### Preset Configurations

Task Master provides several specialized presets for different autopilot goals:

| Preset | Purpose | Implementation File |
| :--- | :--- | :--- |
| `default` | Standard TDD task implementation | `[packages/tm-core/src/modules/loop/presets/default.ts]()` |
| `test-coverage` | Identifying and testing uncovered branches | `[packages/tm-core/src/modules/loop/presets/test-coverage.ts]()` |
| `linting` | Iterative fixing of lint and type errors | `[packages/tm-core/src/modules/loop/presets/linting.ts]()` |
| `duplication` | Refactoring duplicated code into utilities | `[packages/tm-core/src/modules/loop/presets/duplication.ts]()` |
| `entropy` | Reducing code smells and complexity | `[packages/tm-core/src/modules/loop/presets/entropy.ts]()` |

Sources: `[packages/tm-core/src/modules/loop/presets/index.ts:23-33]()`, `[packages/tm-core/src/modules/loop/types.ts:8-13]()`.

## Integration with Task Management

The Autopilot system integrates deeply with the `TasksDomain` to ensure the AI remains focused on the project roadmap.

### Iteration Resolution
The `LoopDomain` calculates the number of iterations based on the task backlog. If the `default` preset is used and no explicit iteration count is provided, it defaults to the number of `pending` tasks `[packages/tm-core/src/modules/loop/loop-domain.ts:164-170]()`.

### Sandbox and Security
For sensitive environments, the loop can be run in a Docker sandbox. The `LoopService` verifies sandbox availability via `docker sandbox run claude` `[packages/tm-core/src/modules/loop/services/loop.service.ts:40-50]()`. If authentication is required, it triggers an interactive session `[packages/tm-core/src/modules/loop/services/loop.service.ts:69-82]()`.

**Code Entity Mapping: Workflow to Storage**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TaskDescription["'Implement Login'"]
        TDDGoal["'Write failing test first'"]
    end

    subgraph "Code Entity Space"
        LS["LoopService (tm-core)"]
        TD["TasksDomain (tm-core)"]
        FS["FileStorage (tm-core)"]
        TaskFile["tasks.json"]
        ProgressFile["progress.txt"]
    end

    TaskDescription -.->|Stored in| TaskFile
    TDDGoal -.->|Defined in| LS
    LS -->|Calls| TD
    TD -->|Uses| FS
    FS -->|Updates| TaskFile
    LS -->|Appends to| ProgressFile
```
Sources: `[packages/tm-core/src/modules/loop/services/loop.service.ts:220-239]()`, `[packages/tm-core/src/modules/tasks/tasks-domain.ts:1-20]()`, `[packages/tm-core/src/modules/storage/index.ts:50-50]()`.

### Progress Tracking
Every loop execution maintains a `progress.txt` file (usually in `.taskmaster/`). This file serves as a long-term memory for the AI agent across iterations, containing:
- Current Brief context `[packages/tm-core/src/modules/loop/services/loop.service.ts:225-225]()`.
- Iteration-specific notes and learnings `[packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap:17-17]()`.
- Final summary of tasks completed and final status `[packages/tm-core/src/modules/loop/services/loop.service.ts:241-256]()`.

Sources: `[packages/tm-core/src/modules/loop/types.ts:45-91]()`, `[packages/tm-core/src/modules/loop/services/loop.service.ts:133-133]()`.

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/src/commands/list.command.spec.ts](apps/cli/src/commands/list.command.spec.ts)
- [apps/cli/src/commands/list.command.ts](apps/cli/src/commands/list.command.ts)
- [apps/cli/src/commands/tags.command.ts](apps/cli/src/commands/tags.command.ts)
- [apps/cli/src/ui/display/tables.ts](apps/cli/src/ui/display/tables.ts)
- [apps/cli/tests/integration/commands/loop.command.test.ts](apps/cli/tests/integration/commands/loop.command.test.ts)
- [apps/cli/tests/unit/commands/show.command.spec.ts](apps/cli/tests/unit/commands/show.command.spec.ts)
- [bin/task-master.js](bin/task-master.js)
- [mcp-server/src/core/task-master-core.js](mcp-server/src/core/task-master-core.js)
- [mcp-server/src/tools/index.js](mcp-server/src/tools/index.js)
- [scripts/modules/commands.js](scripts/modules/commands.js)
- [scripts/modules/task-manager.js](scripts/modules/task-manager.js)
- [scripts/modules/ui.js](scripts/modules/ui.js)

</details>



This page provides a complete reference for the Task Master command-line interface (`task-master` or `tm`). It documents all available commands, their options, arguments, and usage patterns. For information about the MCP Server interface (recommended for AI agent integration), see [MCP Server](#5). For VS Code extension usage, see [VS Code Extension](#6).

The CLI is implemented across several modules, with the primary entry point in `bin/task-master.js` [bin/task-master.js:1-28]() calling the main execution logic in `scripts/modules/commands.js` [scripts/modules/commands.js:1-240]().

## CLI Architecture

The Task Master CLI follows a layered architecture where presentation logic is separated from business logic. Modern commands are being migrated to TypeScript in `apps/cli/src/commands/`, while legacy commands reside in `scripts/modules/`.

Title: CLI Architecture and Entity Mapping
```mermaid
graph TB
    subgraph "CLI Presentation Layer"
        Bin["bin/task-master.js<br/>(Entry Point)"]
        CmdJS["scripts/modules/commands.js<br/>(Command Router)"]
        
        subgraph "Modern TS Commands"
            ListCmd["ListTasksCommand<br/>apps/cli/src/commands/list.command.ts"]
            ShowCmd["ShowCommand<br/>apps/cli/src/commands/show.command.ts"]
            TagsCmd["TagsCommand<br/>apps/cli/src/commands/tags.command.ts"]
        end
        
        subgraph "Legacy JS Commands"
            ParsePRD["parsePRD()<br/>scripts/modules/task-manager.js"]
            Expand["expandTask()<br/>scripts/modules/task-manager.js"]
            Research["performResearch()<br/>scripts/modules/task-manager.js"]
        end
    end
    
    subgraph "Core Logic Space"
        TmCore["TmCore Instance<br/>@tm/core"]
        TaskMgr["task-manager.js<br/>(Task Operations)"]
        DepMgr["dependency-manager.js<br/>(Graph Logic)"]
    end
    
    subgraph "Data Entity Space"
        TaskFile["tasks.json<br/>(Local Storage)"]
        StateFile["state.json<br/>(Active Tag)"]
        APIStorage["API Storage<br/>(Hamster/Supabase)"]
    end
    
    Bin --> CmdJS
    CmdJS --> ListCmd
    CmdJS --> ShowCmd
    CmdJS --> TagsCmd
    CmdJS --> ParsePRD
    
    ListCmd --> TmCore
    ParsePRD --> TaskMgr
    TaskMgr --> TaskFile
    TaskMgr --> APIStorage
    TagsCmd --> StateFile
```

**Sources:** [bin/task-master.js:24-27](), [scripts/modules/commands.js:1-100](), [apps/cli/src/commands/list.command.ts:84-149](), [scripts/modules/task-manager.js:1-65]()

## Command Execution Flow

All commands follow a consistent execution pattern with initialization, validation, and storage detection.

Title: CLI Command Execution Lifecycle
```mermaid
sequenceDiagram
    participant User
    participant CLI as commands.js
    participant Core as TmCore (@tm/core)
    participant Storage as StorageFactory
    participant Provider as AIProvider

    User->>CLI: tm <command> --options
    CLI->>Core: createTmCore(projectPath)
    Core->>Storage: detectStorageType()
    Storage-->>Core: returns 'file' or 'api'
    
    Note over CLI,Core: Validation Phase
    
    alt is AI-Powered Command
        CLI->>Provider: requestAIInference()
        Provider-->>CLI: returns structured JSON
    end
    
    CLI->>Core: persistChanges()
    Core->>Storage: writeData()
    Storage-->>User: Display Formatted Output (Table/JSON)
```

**Sources:** [scripts/modules/commands.js:14-46](), [apps/cli/src/commands/list.command.ts:154-184](), [mcp-server/src/core/task-master-core.js:46-80]()

## Global Options and Patterns

### Common Options

The following options are generally available across commands:

| Option | Description | Default |
|--------|-------------|---------|
| `--tag <tag>` | Specify tag/brief context [apps/cli/src/commands/list.command.ts:102]() | Active tag |
| `--format <format>` | Output format: `text`, `json`, `compact` [apps/cli/src/commands/list.command.ts:105-108]() | `text` |
| `--json` | Shorthand for `--format json` [apps/cli/src/commands/list.command.ts:109]() | `false` |
| `--project <path>` | Project root directory (auto-detected) [apps/cli/src/commands/list.command.ts:117-120]() | Current Dir |
| `--silent` | Suppress output for programmatic usage [apps/cli/src/commands/list.command.ts:115-116]() | `false` |

### Storage and Tag Context

The system resolves context based on whether it's in "Solo" (file) or "Team" (API) mode.
*   **File Storage:** Uses `.taskmaster/state.json` to track the active tag [scripts/modules/ui.js:119-123]().
*   **API Storage:** Uses `AuthManager` context to track the active Hamster brief [scripts/modules/ui.js:87-98]().

## Command Reference by Category

### 4.1 Project Initialization Commands
Commands for setting up new Task Master projects and configuring AI models.

*   `init`: Initializes the `.taskmaster` directory and configuration [scripts/init.js:1-158]().
*   `models`: Manages AI provider configuration. Supports `--setup` for interactive wizards and `--set-main` to define the primary LLM [scripts/modules/task-manager/models.js:50-55]().

For details, see [Project Initialization Commands](#4.1).

### 4.2 Task Viewing Commands
Commands for inspecting the task list and individual task details.

*   `list` (alias `ls`): Displays tasks with filtering options like `--ready` (dependencies satisfied) or `--blocking` [apps/cli/src/commands/list.command.ts:88-130]().
*   `show`: Displays detailed metadata for a specific task ID [apps/cli/tests/unit/commands/show.command.spec.ts:38-40]().
*   `next`: Recommends the most logical next task based on priority and dependency status [scripts/modules/task-manager.js:12]().

For details, see [Task Viewing Commands](#4.2).

### 4.3 Task Modification Commands
Direct manipulation of the task graph.

*   `add-task`: Adds a new top-level task [scripts/modules/task-manager.js:7]().
*   `update-task`: Modifies title, description, or priority of an existing task [scripts/modules/task-manager.js:31]().
*   `set-status`: Changes the state (e.g., `pending` to `in-progress`) [scripts/modules/task-manager.js:27]().
*   `move-task`: Moves tasks between different tags or briefs [scripts/modules/task-manager.js:16]().

For details, see [Task Modification Commands](#4.3).

### 4.4 AI-Powered Commands
Commands that utilize LLMs to generate or transform content.

*   `parse-prd`: Transforms a Product Requirement Document into a structured task list [scripts/modules/task-manager.js:17]().
*   `expand`: Automatically generates subtasks for a complex task [scripts/modules/task-manager.js:11]().
*   `analyze-complexity`: Scores tasks based on difficulty and provides expansion hints [scripts/modules/task-manager.js:8]().
*   `research`: Performs web-enabled research to provide technical context for tasks [scripts/modules/task-manager.js:20]().

For details, see [AI-Powered Commands](#4.4).

### 4.5 Tag Management Commands
Organization and context switching.

*   `tags list`: Lists all available tags and their task counts [apps/cli/src/commands/tags.command.ts:103-120]().
*   `tags use`: Switches the active context to the specified tag [apps/cli/src/commands/tags.command.ts:151-168]().
*   `tags add`: Creates a new context, optionally copying from an existing one [apps/cli/src/commands/tags.command.ts:125-146]().

For details, see [Tag Management Commands](#4.5).

### 4.6 Authentication and Context Commands
Used for Team Mode and Hamster integration.

*   `auth login`: Authenticates with the Hamster cloud platform [scripts/modules/commands.js:73]().
*   `context brief`: Selects the active project brief in API mode [scripts/modules/commands.js:164-192]().
*   `export`: Pushes local tasks to a cloud brief or exports to other formats [apps/cli/src/commands/export.command.ts]().

For details, see [Authentication and Context Commands](#4.6).

### 4.8 Loop Command
Automated execution of tasks using AI agents.

*   `loop`: Runs a continuous cycle of task execution using `claude-code`.
*   Supports `--iterations` to limit the run, `--sandbox` for safe execution, and `--tag` to focus on specific feature sets [apps/cli/tests/integration/commands/loop.command.test.ts:126-170]().

For details, see [Loop Command](#4.8).

### 4.9 Rules and IDE Setup Commands
Integrates Task Master with developer environments.

*   `rules`: Configures IDE-specific instructions (e.g., `.cursorrules`) based on the current project context [scripts/modules/commands.js:136-157]().

For details, see [Rules and IDE Setup Commands](#4.9).

## Output Formats

The CLI provides two primary ways to view data:

1.  **Table View:** Uses `cli-table3` to render a responsive terminal table [apps/cli/src/ui/display/tables.ts:110-115](). It dynamically calculates column widths based on the terminal size [apps/cli/src/ui/display/tables.ts:62-73]().
2.  **JSON View:** Provides raw data for integration with other tools. Enabled via the `--json` flag [apps/cli/tests/unit/commands/show.command.spec.ts:72-96]().

**Sources:** [apps/cli/src/ui/display/tables.ts:1-221](), [apps/cli/tests/unit/commands/list.command.spec.ts:77-100]()

---

# Page: Project Initialization Commands

# Project Initialization Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/dev_workflow.mdc](.cursor/rules/dev_workflow.mdc)
- [.cursor/rules/taskmaster.mdc](.cursor/rules/taskmaster.mdc)
- [README-task-master.md](README-task-master.md)
- [README.md](README.md)
- [assets/rules/cursor_rules.mdc](assets/rules/cursor_rules.mdc)
- [assets/rules/dev_workflow.mdc](assets/rules/dev_workflow.mdc)
- [assets/rules/self_improve.mdc](assets/rules/self_improve.mdc)
- [assets/rules/taskmaster.mdc](assets/rules/taskmaster.mdc)
- [index.js](index.js)
- [mcp-server/src/core/direct-functions/initialize-project.js](mcp-server/src/core/direct-functions/initialize-project.js)
- [mcp-server/src/tools/initialize-project.js](mcp-server/src/tools/initialize-project.js)
- [scripts/dev.js](scripts/dev.js)
- [scripts/init.js](scripts/init.js)

</details>



## Purpose and Scope

This document details the project initialization commands in Task Master AI, covering the `task-master init` command and its MCP tool equivalent `initialize_project`. These commands set up the required directory structure, configuration files, and workflow settings for a new project.

## Overview

Project initialization is the primary entry point for setting up Task Master AI. The process creates the `.taskmaster` directory structure, configuration files, and optionally configures Git integration and AI IDE rule profiles. The system supports two primary operating modes: **Solo** (local file-based storage) and **Team** (Hamster cloud-based storage), which are selected during initialization.

**Command Entry Points:**
- **CLI**: `task-master init [options]` [index.js:76-98]()
- **MCP Tool**: `initialize_project` [mcp-server/src/tools/initialize-project.js:10-85]()

Sources: [scripts/init.js:1-125](), [index.js:76-98](), [mcp-server/src/tools/initialize-project.js:10-85]()

## Initialization Flow Architecture

```mermaid
graph TB
    subgraph "Entry_Points"
        CLI["CLI: task-master init<br/>index.js"]
        MCP["MCP: initialize_project<br/>mcp-server/src/tools/"]
    end
    
    subgraph "Direct_Logic"
        MCP_Direct["initializeProjectDirect()<br/>mcp-server/src/core/direct-functions/"]
        Core_Init["initializeProject()<br/>scripts/init.js"]
    end
    
    subgraph "FS_Operations"
        EnsureDirs["ensureDirectoryExists()<br/>.taskmaster/tasks<br/>.taskmaster/docs<br/>.taskmaster/reports"]
        CreateState["createInitialStateFile()<br/>state.json (master tag)"]
        CopyAssets["copyTemplateFile()<br/>example_prd.txt"]
    end
    
    subgraph "Integrations"
        GitSetup["manageGitignoreFile()<br/>git init"]
        RuleSetup["processRuleProfiles()<br/>.cursor/rules/"]
        AliasSetup["addShellAliases()<br/>tm, taskmaster"]
    end

    CLI --> Core_Init
    MCP --> MCP_Direct
    MCP_Direct --> Core_Init
    
    Core_Init --> EnsureDirs
    EnsureDirs --> CreateState
    CreateState --> CopyAssets
    CopyAssets --> GitSetup
    GitSetup --> RuleSetup
    RuleSetup --> AliasSetup
```

**Diagram: Initialization Logic to Code Entities**

This diagram illustrates how both CLI and MCP entry points converge on the core `initializeProject` function in `scripts/init.js`, which then orchestrates file system and integration tasks.

Sources: [scripts/init.js:1-1125](), [index.js:76-98](), [mcp-server/src/core/direct-functions/initialize-project.js:19-119]()

## Command Syntax and Options

### CLI Command
The CLI provides a rich set of options for non-interactive setup.

| Option | Type | Description |
|--------|------|-------------|
| `-y, --yes` | boolean | Skip prompts and use default values [index.js:78]() |
| `-n, --name <n>` | string | Project name for configuration [index.js:79]() |
| `-d, --description <desc>` | string | Project description [index.js:80]() |
| `-v, --version <v>` | string | Project version (default: 0.1.0) [index.js:81]() |
| `--rules <profiles>` | string | Comma-separated AI IDE profiles (cursor, windsurf, etc.) [scripts/init.js:326]() |
| `--git` / `--no-git` | boolean | Initialize Git repository [index.js:87-88]() |
| `--git-tasks` / `--no-git-tasks` | boolean | Store tasks in Git (vs .gitignore) [index.js:89-90]() |
| `--aliases` | boolean | Add shell aliases (tm, taskmaster) [index.js:85]() |

Sources: [index.js:76-91](), [scripts/init.js:326-336]()

### MCP Tool Parameters
The `initialize_project` tool is optimized for AI agents to configure the workspace.

- `projectName`: String name for the project. [mcp-server/src/tools/initialize-project.js:34]()
- `initGit`: Boolean to initialize Git repository. [mcp-server/src/tools/initialize-project.js:28]()
- `storeTasksInGit`: Boolean to track tasks in version control. [mcp-server/src/tools/initialize-project.js:33]()
- `rules`: Array of `RULE_PROFILES` (e.g., `['cursor', 'windsurf']`). [mcp-server/src/tools/initialize-project.js:50]()
- `projectRoot`: **Required** absolute path to the project root. [mcp-server/src/tools/initialize-project.js:45]()

Sources: [mcp-server/src/tools/initialize-project.js:15-56]()

## Directory Structure and File Initialization

The command creates a standardized environment within the `.taskmaster` directory.

### Directory Constants
Paths are managed via centralized constants to ensure consistency across the CLI and MCP server.

| Constant | Path | Purpose |
|----------|------|---------|
| `TASKMASTER_DIR` | `.taskmaster` | Main configuration root [src/constants/paths.js:49]() |
| `TASKMASTER_TASKS_DIR` | `.taskmaster/tasks` | Storage for task JSON files [src/constants/paths.js:53]() |
| `TASKMASTER_DOCS_DIR` | `.taskmaster/docs` | Documentation and PRD storage [src/constants/paths.js:50]() |
| `TASKMASTER_TEMPLATES_DIR` | `.taskmaster/templates` | Storage for example templates [src/constants/paths.js:54]() |

Sources: [src/constants/paths.js:45-55]()

### Key File Initialization
1. **state.json**: Initialized with a default `master` tag and current timestamp. [scripts/init.js:216-231]()
2. **example_prd.txt**: Copied from internal assets to `.taskmaster/templates/` to help users get started. [scripts/init.js:46-54]()
3. **config.json**: Stores project metadata, storage type (Solo/Team), and AI model selections. [scripts/init.js:48]()

## Implementation Details

### Shell Alias Management
The `addShellAliases` function detects the user's shell (`.zshrc` or `.bashrc`) and appends aliases for `tm` and `taskmaster`. It includes a self-healing mechanism to remove stale aliases from previous versions. [scripts/init.js:129-213]()

### Git Integration Logic
The initialization process checks if the directory is already a Git repository using `insideGitWorkTree`. [scripts/init.js:38]()
- If `initGit` is true and no repo exists, it executes `git init`. [mcp-server/src/tools/initialize-project.js:28]()
- If `storeTasksInGit` is false, it calls `manageGitignoreFile` to add `.taskmaster/tasks/` and `.taskmaster/state.json` to the `.gitignore` file. [scripts/init.js:30]()

### Rule Profile Processing
The command installs IDE-specific rules (e.g., `.cursor/rules/taskmaster.mdc`). It uses `convertAllRulesToProfileRules` to transform internal rule templates into the specific format required by the target IDE. [scripts/init.js:31-34]()

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserReq["'Initialize my project for Cursor'"]
    end

    subgraph "Code Entity Space"
        InitCmd["task-master init --rules cursor"]
        ProfileConst["RULE_PROFILES<br/>src/constants/profiles.js"]
        Transformer["convertAllRulesToProfileRules()<br/>src/utils/rule-transformer.js"]
        Output[".cursor/rules/taskmaster.mdc"]
    end

    UserReq --> InitCmd
    InitCmd --> ProfileConst
    ProfileConst --> Transformer
    Transformer --> Output
```

**Diagram: Rule Profile Transformation Flow**

Sources: [scripts/init.js:29-34](), [src/constants/profiles.js:29](), [src/utils/rule-transformer.js:31-34]()

## Storage Selection: Solo vs Team

During initialization, the system configures the `storage.operatingMode`.

- **Solo Mode**: `storage.type` is set to `file`. Tasks are stored locally in `.taskmaster/tasks/tasks.json`. [scripts/init.js:216-231]()
- **Team Mode**: Triggered by cloud selection. It initiates `authenticateWithBrowserMFA` and `ensureOrgSelected` to link the local project to a Hamster organization. [scripts/init.js:20-21]()

Sources: [scripts/init.js:20-21](), [scripts/init.js:216-231]()

---

# Page: Task Viewing Commands

# Task Viewing Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/src/commands/list.command.spec.ts](apps/cli/src/commands/list.command.spec.ts)
- [apps/cli/src/commands/list.command.ts](apps/cli/src/commands/list.command.ts)
- [apps/cli/src/commands/next.command.ts](apps/cli/src/commands/next.command.ts)
- [apps/cli/src/commands/set-status.command.ts](apps/cli/src/commands/set-status.command.ts)
- [apps/cli/src/commands/show.command.ts](apps/cli/src/commands/show.command.ts)
- [apps/cli/src/commands/start.command.ts](apps/cli/src/commands/start.command.ts)
- [apps/cli/src/commands/tags.command.ts](apps/cli/src/commands/tags.command.ts)
- [apps/cli/src/ui/display/tables.ts](apps/cli/src/ui/display/tables.ts)
- [apps/cli/tests/integration/commands/loop.command.test.ts](apps/cli/tests/integration/commands/loop.command.test.ts)
- [apps/cli/tests/unit/commands/show.command.spec.ts](apps/cli/tests/unit/commands/show.command.spec.ts)
- [mcp-server/src/core/direct-functions/complexity-report.js](mcp-server/src/core/direct-functions/complexity-report.js)
- [mcp-server/src/core/direct-functions/next-task.js](mcp-server/src/core/direct-functions/next-task.js)

</details>



This page documents the CLI commands used to view and inspect tasks in Task Master. These commands provide read-only access to your task data with various filtering, formatting, and display options.

For task modification commands (status changes, updates), see [Task Modification Commands](#4.3). For AI-powered task generation and analysis, see [AI-Powered Commands](#4.4).

---

## Overview

Task Master provides three primary viewing commands, each serving a distinct purpose:

| Command | Purpose | Primary Use Case |
|---------|---------|------------------|
| `list` | Display all tasks with filters | Overview of project status |
| `show` | Display detailed task information | Deep dive into specific tasks |
| `next` | Show next actionable task | Determine what to work on |

All viewing commands operate within a **tag context** (default: `master`) and work with both local file storage and cloud (Hamster) storage backends. Commands automatically detect the storage type and brief context when connected to Hamster.

**Sources:** [apps/cli/src/commands/list.command.ts:84-149](), [apps/cli/src/commands/show.command.ts:52-79](), [apps/cli/src/commands/next.command.ts:42-61]()

---

## Command Execution Architecture

The CLI commands are implemented as classes extending `commander.Command`. They act as a thin presentation layer over the `@tm/core` library, which handles the business logic and storage abstraction.

### Natural Language to Code Entity Space: Viewing Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserList["'tm list --ready'"]
        UserShow["'tm show 101.1'"]
        UserNext["'tm next'"]
    end
    
    subgraph "CLI Command Entities (apps/cli/src/commands/)"
        ListCmd["ListTasksCommand"]
        ShowCmd["ShowCommand"]
        NextCmd["NextCommand"]
    end
    
    subgraph "Core Logic Entities (@tm/core)"
        TmCore["TmCore"]
        TaskService["TaskService"]
        FilterReady["filterReadyTasks()"]
        GetNext["getNextAvailable()"]
    end
    
    subgraph "Storage Entities"
        FileStore["FileTaskRepository"]
        ApiStore["SupabaseTaskRepository"]
        TasksJSON["tasks.json"]
    end

    UserList --> ListCmd
    UserShow --> ShowCmd
    UserNext --> NextCmd
    
    ListCmd --> TmCore
    ShowCmd --> TmCore
    NextCmd --> TmCore
    
    TmCore --> TaskService
    TaskService --> FilterReady
    TaskService --> GetNext
    
    TaskService --> FileStore
    TaskService --> ApiStore
    FileStore -.-> TasksJSON
```

**Sources:** [apps/cli/src/commands/list.command.ts:84-149](), [apps/cli/src/commands/show.command.ts:52-79](), [apps/cli/src/commands/next.command.ts:42-61](), [apps/cli/src/commands/list.command.ts:162-171]()

---

## List Command

The `list` command displays tasks with extensive filtering and formatting options.

### Basic Usage

```bash
# List all tasks in current tag context
task-master list

# List with subtasks expanded
task-master list --with-subtasks
task-master list all  # shorthand

# Filter by status
task-master list pending
task-master list done
task-master list in-progress
```

### Command Options Reference

| Option | Alias | Type | Description |
|--------|-------|------|-------------|
| `--status <status>` | `-s` | string | Filter by status |
| `--tag <tag>` | `-t` | string | Filter by specific tag |
| `--with-subtasks` | - | boolean | Include subtasks in the output |
| `--format <format>` | `-f` | string | Output format: `text`, `json`, `compact` |
| `--json` | - | boolean | Output in JSON format (shorthand) |
| `--compact` | `-c` | boolean | Output in compact format (shorthand) |
| `--watch` | `-w` | boolean | Watch for changes and update list automatically |
| `--ready` | - | boolean | Show only tasks with dependencies satisfied |
| `--blocking` | - | boolean | Show only tasks that block other tasks |
| `--all-tags` | - | boolean | Show tasks from all tags |

**Sources:** [apps/cli/src/commands/list.command.ts:88-149]()

### Advanced Filtering

The `list` command implements sophisticated client-side filtering after retrieving tasks from the core:

*   **Ready Filter**: Filters tasks using `filterReadyTasks()` from `@tm/core`. It excludes completed/cancelled tasks and those with unsatisfied dependencies [apps/cli/src/commands/list.command.ts:10-11]().
*   **Blocking Filter**: Uses `filterBlockingTasks()` to identify tasks that are listed as dependencies for other pending tasks [apps/cli/src/commands/list.command.ts:10-11]().
*   **All Tags**: Performs a cross-tag search, useful for getting a global view of actionable work across different features [apps/cli/src/commands/list.command.ts:126-129]().

### Watch Mode

Watch mode provides real-time monitoring. It utilizes the unified `watch` API in `tm-core`, which abstracts over file system events (for local storage) and polling/webhooks (for API storage) [apps/cli/src/commands/list.command.ts:189-203]().

The implementation clears the console and re-renders the task table whenever a `change` event is emitted by the storage layer [apps/cli/src/commands/list.command.ts:211-223]().

**Sources:** [apps/cli/src/commands/list.command.ts:189-240]()

---

## Show Command

The `show` command displays detailed information for specific tasks or subtasks.

### Basic Usage

```bash
# Show single task
task-master show 5

# Show subtask (parent.child notation)
task-master show 5.2

# Show multiple tasks (comma-separated)
task-master show 1,3,5
```

### Multi-Task Handling
The command parses comma-separated IDs and validates them against the `TaskIdSchema` [apps/cli/src/commands/show.command.ts:104-121](). If multiple IDs are provided, it executes `getMultipleTasks()`, fetching each task individually from the core [apps/cli/src/commands/show.command.ts:191-221]().

### Task Detail Components
The command uses the `displayTaskDetails` component to render a rich text view including [apps/cli/src/commands/show.command.ts:11-12]():
*   **Status & Priority**: Color-coded indicators.
*   **Description**: The full task requirement.
*   **Subtasks**: A nested list of child tasks.
*   **Dependencies**: A list of blocking tasks with their current status.

**Sources:** [apps/cli/src/commands/show.command.ts:52-139](), [apps/cli/src/ui/components/task-detail.component.js:11-12]()

---

## Next Command

The `next` command identifies the next actionable task based on dependency analysis and priority.

### Next Task Resolution

```mermaid
graph TD
    subgraph "Logic: apps/cli/src/commands/next.command.ts"
        NextExec["executeCommand()"]
        GetNext["getNextTask()"]
    end
    
    subgraph "Core: @tm/core"
        CoreNext["tmCore.tasks.getNext(tag)"]
        ListAll["tmCore.tasks.list()"]
    end
    
    subgraph "Display: apps/cli/src/ui/"
        Header["displayCommandHeader()"]
        Details["displayTaskDetails()"]
        EmptyMsg["No tasks available message"]
    end

    NextExec --> GetNext
    GetNext --> CoreNext
    GetNext --> ListAll
    CoreNext --> Details
    ListAll --> EmptyMsg
```

The command distinguishes between "No tasks found" (empty project) and "No actionable tasks" (all tasks blocked or completed) to provide better user guidance [apps/cli/src/commands/next.command.ts:190-216]().

**Sources:** [apps/cli/src/commands/next.command.ts:124-150](), [apps/cli/src/commands/next.command.ts:183-230]()

---

## UI and Formatting

### Table Rendering
Task Master uses `cli-table3` for rendering task lists. The `createTaskTable` utility dynamically calculates column widths based on terminal size and active options (e.g., whether to show complexity or tags) [apps/cli/src/ui/display/tables.ts:44-73]().

| Column | Implementation Detail |
|--------|-----------------------|
| **Status** | Uses `getStatusWithColor` for color-coded icons [apps/cli/src/ui/display/tables.ts:131](). |
| **Priority** | Uses `getPriorityWithColor` [apps/cli/src/ui/display/tables.ts:132](). |
| **Dependencies** | Formats as a comma-separated list of IDs [apps/cli/src/ui/display/tables.ts:141](). |
| **Complexity** | Displays score with color gradient [apps/cli/src/ui/display/tables.ts:161-168](). |

### Status Icons
The system uses standard icons for visual clarity:
*   `done`: `✓`
*   `in-progress`: `►`
*   `pending`: `○`
*   `blocked`: `!`

**Sources:** [apps/cli/src/ui/display/tables.ts:110-221](), [apps/cli/src/utils/task-status.js:9]()

---

## Data Flow: CLI to Core

The following diagram illustrates how the `list` command interacts with the underlying core and storage.

```mermaid
sequenceDiagram
    participant User
    participant CLI as ListTasksCommand
    participant Core as TmCore
    participant TaskSvc as TaskService
    participant Store as TaskRepository

    User->>CLI: tm list --ready
    CLI->>Core: createTmCore(projectRoot)
    CLI->>Core: tasks.list({ tag })
    Core->>TaskSvc: list(options)
    TaskSvc->>Store: getAllTasks(tag)
    Store-->>TaskSvc: Task[]
    TaskSvc-->>Core: { tasks, total }
    Core-->>CLI: ListTasksResult
    CLI->>CLI: filterReadyTasks(tasks)
    CLI->>User: Render Table
```

**Sources:** [apps/cli/src/commands/list.command.ts:154-184](), [apps/cli/src/commands/list.command.ts:9-22]()

---

# Page: Task Modification Commands

# Task Modification Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp-server/src/core/direct-functions/add-task.js](mcp-server/src/core/direct-functions/add-task.js)
- [mcp-server/src/core/direct-functions/move-task.js](mcp-server/src/core/direct-functions/move-task.js)
- [mcp-server/src/core/direct-functions/update-subtask-by-id.js](mcp-server/src/core/direct-functions/update-subtask-by-id.js)
- [mcp-server/src/core/direct-functions/update-task-by-id.js](mcp-server/src/core/direct-functions/update-task-by-id.js)
- [mcp-server/src/core/direct-functions/update-tasks.js](mcp-server/src/core/direct-functions/update-tasks.js)
- [mcp-server/src/tools/add-subtask.js](mcp-server/src/tools/add-subtask.js)
- [mcp-server/src/tools/add-task.js](mcp-server/src/tools/add-task.js)
- [mcp-server/src/tools/clear-subtasks.js](mcp-server/src/tools/clear-subtasks.js)
- [mcp-server/src/tools/complexity-report.js](mcp-server/src/tools/complexity-report.js)
- [mcp-server/src/tools/expand-all.js](mcp-server/src/tools/expand-all.js)
- [mcp-server/src/tools/fix-dependencies.js](mcp-server/src/tools/fix-dependencies.js)
- [mcp-server/src/tools/next-task.js](mcp-server/src/tools/next-task.js)
- [mcp-server/src/tools/remove-dependency.js](mcp-server/src/tools/remove-dependency.js)
- [mcp-server/src/tools/remove-subtask.js](mcp-server/src/tools/remove-subtask.js)
- [mcp-server/src/tools/update-subtask.js](mcp-server/src/tools/update-subtask.js)
- [mcp-server/src/tools/update-task.js](mcp-server/src/tools/update-task.js)
- [mcp-server/src/tools/update.js](mcp-server/src/tools/update.js)
- [mcp-server/src/tools/validate-dependencies.js](mcp-server/src/tools/validate-dependencies.js)
- [scripts/modules/task-manager/add-subtask.js](scripts/modules/task-manager/add-subtask.js)
- [scripts/modules/task-manager/add-task.js](scripts/modules/task-manager/add-task.js)
- [scripts/modules/task-manager/analyze-task-complexity.js](scripts/modules/task-manager/analyze-task-complexity.js)
- [scripts/modules/task-manager/expand-task.js](scripts/modules/task-manager/expand-task.js)
- [scripts/modules/task-manager/move-task.js](scripts/modules/task-manager/move-task.js)
- [scripts/modules/task-manager/remove-subtask.js](scripts/modules/task-manager/remove-subtask.js)
- [scripts/modules/task-manager/remove-task.js](scripts/modules/task-manager/remove-task.js)
- [scripts/modules/task-manager/update-subtask-by-id.js](scripts/modules/task-manager/update-subtask-by-id.js)
- [scripts/modules/task-manager/update-task-by-id.js](scripts/modules/task-manager/update-task-by-id.js)
- [scripts/modules/task-manager/update-tasks.js](scripts/modules/task-manager/update-tasks.js)
- [tests/unit/mcp/tools/add-task.test.js](tests/unit/mcp/tools/add-task.test.js)
- [tests/unit/scripts/modules/task-manager/add-subtask.test.js](tests/unit/scripts/modules/task-manager/add-subtask.test.js)
- [tests/unit/scripts/modules/task-manager/move-task.test.js](tests/unit/scripts/modules/task-manager/move-task.test.js)

</details>



This page documents all CLI commands for modifying existing tasks, subtasks, and their properties. These commands allow you to update task content, change status, add/remove tasks and subtasks, and reorganize task structure.

For AI-powered task operations like parsing PRDs or expanding tasks into subtasks, see [AI-Powered Commands](#4.4). For viewing task information without modification, see [Task Viewing Commands](#4.2). For tag-based organization and context switching, see [Tag Management Commands](#4.5).

## Command Execution Architecture

**Diagram: Task Modification Command Flow**

```mermaid
graph TB
    subgraph "Command Entry Points"
        CLI["CLI Command<br/>tm update-task 5 'context'"]
        MCP["MCP Tool Call<br/>update_task(id=5, prompt='context')"]
    end
    
    subgraph "Command Registration Layer"
        CLI --> CMD_REG["Command Registry<br/>scripts/modules/commands.js"]
        MCP --> TOOL_REG["Tool Registry<br/>mcp-server/src/tools/"]
    end
    
    subgraph "Core Implementation"
        CMD_REG --> CORE_FN["Core Functions<br/>scripts/modules/task-manager/"]
        TOOL_REG --> DIRECT_FN["Direct Functions<br/>mcp-server/src/core/direct-functions/"]
        DIRECT_FN --> CORE_FN
    end
    
    subgraph "Storage Routing"
        CORE_FN --> BRIDGE["Bridge Layer<br/>@tm/bridge"]
        BRIDGE --> STORAGE_CHECK{Storage Type?}
        STORAGE_CHECK -->|API| REMOTE["Remote Update<br/>tryUpdateViaRemote()"]
        STORAGE_CHECK -->|File| LOCAL["File Update<br/>readJSON/writeJSON"]
    end
    
    subgraph "Data Persistence"
        REMOTE --> TMCORE["TmCore API<br/>@tm/core"]
        TMCORE --> SUPABASE["Supabase Storage"]
        LOCAL --> FILE["tasks.json<br/>withFileLock()"]
    end
```

**Sources:**
- [scripts/modules/task-manager/update-task-by-id.js:52-126]()
- [mcp-server/src/tools/update-task.js:21-142]()
- [mcp-server/src/core/direct-functions/update-task-by-id.js:1-163]()

## Status Update Commands

### set-status (alias: status)

Updates the status of a task or subtask. Supports both single and comma-separated IDs for batch operations.

**Syntax:**
```bash
task-master set-status <id> <status>
task-master status <id> <status>  # Alias
```

**Parameters:**

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `id` | string | Task ID (e.g., `5`) or subtask ID (e.g., `5.2`), or comma-separated list (e.g., `1,2,3`) | Yes |
| `status` | string | One of: `pending`, `in-progress`, `done`, `completed`, `blocked`, `review`, `deferred`, `cancelled` | Yes |
| `--tag` | string | Tag context to operate in | No |

**Valid Status Values:**
- `pending` - Task not yet started
- `in-progress` - Task currently being worked on
- `done` / `completed` - Task finished
- `blocked` - Task blocked by dependencies or external factors
- `review` - Task awaiting review
- `deferred` - Task postponed
- `cancelled` - Task cancelled

**Behavior:**
- Tasks marked as `done` or `completed` are locked and cannot be modified without changing status first [scripts/modules/task-manager/update-task-by-id.js:152-180]()
- Status updates are atomic - either all succeed or none are modified.
- Dependent tasks are not automatically updated when dependencies complete.

**Sources:**
- [scripts/modules/task-manager/update-task-by-id.js:152-180]()

## Task Update Commands

### update-task

Updates a single task by ID with new information or context. Uses AI to incorporate the provided prompt into the task structure.

**Syntax:**
```bash
task-master update-task <id> <prompt...>
task-master update-task --id=<id> --prompt="<prompt>"
```

**Parameters:**

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `id` | string/number | Task ID to update | Yes (positional or flag) |
| `prompt` | string | New information/context to incorporate | Yes (positional or flag) |
| `-f, --file` | string | Path to tasks file | No |
| `-r, --research` | boolean | Use Perplexity AI for research-backed updates | No |
| `--append` | boolean | Append timestamped info instead of full update | No |
| `--tag` | string | Tag context to operate in | No |

**Update Modes:**

```mermaid
graph LR
    INPUT["update-task 5<br/>'new context'"]
    MODE{Mode?}
    INPUT --> MODE
    
    MODE -->|Default| FULL["Full Update<br/>generateObjectService<br/>Structured rewrite"]
    MODE -->|--append| APPEND["Append Mode<br/>generateTextService<br/>Timestamped addition"]
    
    FULL --> PRESERVE["Preserve Logic<br/>- Keep completed subtasks<br/>- Restore original status<br/>- Fix AI-changed IDs"]
    APPEND --> TIMESTAMP["Add to details:<br/>&lt;info added on ISO8601&gt;<br/>content<br/>&lt;/info&gt;"]
```

**AI Processing:**

**Diagram: update-task AI Flow**

```mermaid
graph TB
    START["update-task 5<br/>'new context'"]
    START --> VALIDATE["Validation<br/>- Task exists?<br/>- Not done/completed?<br/>- Has prompt or metadata?"]
    
    VALIDATE --> GATHER["Context Gathering<br/>FuzzyTaskSearch<br/>ContextGatherer"]
    
    GATHER --> PROMPT["Prompt Construction<br/>PromptManager.loadPrompt<br/>update-task template"]
    
    PROMPT --> AI_CHOICE{Mode?}
    
    AI_CHOICE -->|append=true| TEXT_AI["generateTextService<br/>Plain text response"]
    AI_CHOICE -->|append=false| OBJ_AI["generateObjectService<br/>Structured task object"]
    
    TEXT_AI --> APPEND_LOGIC["Timestamp & Append<br/>to task.details"]
    OBJ_AI --> PRESERVE["Preservation Logic<br/>- Restore completed subtasks<br/>- Fix subtask IDs<br/>- Keep metadata"]
    
    APPEND_LOGIC --> WRITE["writeJSON()<br/>Save to storage"]
    PRESERVE --> WRITE
```

**Completed Subtask Preservation:**

The update process automatically preserves completed subtasks to maintain a clear record of finished work. When AI updates a task, any subtasks marked as `done` or `completed` are building blocks for new requirements [scripts/modules/task-manager/update-tasks.js:154-178](). Metadata is merged rather than overwritten if provided [scripts/modules/task-manager/update-task-by-id.js:185-202]().

**Sources:**
- [scripts/modules/task-manager/update-task-by-id.js:1-202]()
- [mcp-server/src/tools/update-task.js:21-142]()
- [scripts/modules/task-manager/update-tasks.js:154-178]()

### update

Bulk update multiple tasks starting from a specified ID. Useful for applying new context or requirements to a range of upcoming tasks.

**Syntax:**
```bash
task-master update --from=<id> --prompt="<context>"
```

**Parameters:**

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `--from` | number | Starting task ID (inclusive) | Yes |
| `--prompt` | string | New context/requirements to apply | Yes |
| `-f, --file` | string | Path to tasks file | No |
| `-r, --research` | boolean | Use Perplexity AI for updates | No |
| `--tag` | string | Tag context to operate in | No |

**Behavior:**
- Updates all tasks with `ID >= from` that are not marked as `done` [scripts/modules/task-manager/update-tasks.js:78-80]().
- Uses `ContextGatherer` and `FuzzyTaskSearch` to find relevant project context for the AI prompt [scripts/modules/task-manager/update-tasks.js:93-115]().
- Employs `generateObjectService` with the `update-tasks` schema for structured updates [scripts/modules/task-manager/update-tasks.js:215-225]().

**Sources:**
- [scripts/modules/task-manager/update-tasks.js:1-225]()
- [mcp-server/src/tools/update.js:21-112]()
- [mcp-server/src/core/direct-functions/update-tasks.js:28-132]()

## Subtask Update Commands

### update-subtask

Appends timestamped information to a specific subtask's details field. Unlike `update-task`, this command always operates in append mode to preserve the subtask's existing content.

**Syntax:**
```bash
task-master update-subtask --id=<parentId.subtaskId> --prompt="<info>"
```

**Parameters:**

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `--id` | string | Subtask ID in format `parentId.subtaskId` (e.g., `5.2`) | Yes |
| `--prompt` | string | Information to append | Yes (unless metadata provided) |
| `-r, --research` | boolean | Use Perplexity AI | No |
| `--tag` | string | Tag context to operate in | No |
| `--metadata` | string | JSON string of metadata to merge | No |

**Examples:**
```bash
# Add implementation notes to subtask
tm update-subtask --id=5.2 --prompt="Found bug in validation logic"

# Update subtask metadata via MCP
update_subtask(id="5.2", metadata='{"reviewed": true}')
```

**Timestamp Format:**

Information appended by `update-subtask` is wrapped in timestamped tags within the `details` field, ensuring a historical record of updates [scripts/modules/task-manager/update-subtask-by-id.js:30-41]().

**Sources:**
- [scripts/modules/task-manager/update-subtask-by-id.js:30-200]()
- [mcp-server/src/tools/update-subtask.js:22-135]()
- [mcp-server/src/core/direct-functions/update-subtask-by-id.js:29-163]()

### add-subtask

Adds a new subtask to an existing parent task.

**Sources:**
- [mcp-server/src/tools/add-subtask.js:1-50]()

### remove-subtask

Removes a subtask from its parent task.

**Sources:**
- [mcp-server/src/tools/remove-subtask.js:1-50]()

## Task Addition and Removal

### add-task

Creates a new task using AI to generate a complete task structure from a prompt.

**Syntax:**
```bash
task-master add-task --prompt="<description>" [options]
```

**Parameters:**

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `--prompt` | string | Task description/requirements | Yes |
| `--dependencies` | string | Comma-separated task IDs | No |
| `--priority` | string | `high`, `medium`, or `low` | No |
| `-r, --research` | boolean | Use Perplexity AI | No |
| `--tag` | string | Tag context | No |

**AI-Driven Creation:**

**Diagram: add-task AI Processing**

```mermaid
graph TB
    INPUT["add-task --prompt<br/>'description'"]
    
    INPUT --> CONTEXT["Context Analysis<br/>ContextGatherer<br/>- Semantic search<br/>- Dependency analysis<br/>- Relevant tasks"]
    
    CONTEXT --> FUZZY["FuzzyTaskSearch<br/>Find similar tasks<br/>for context"]
    
    FUZZY --> PROMPT["Prompt Assembly<br/>PromptManager<br/>add-task template"]
    
    PROMPT --> AI["generateObjectService<br/>COMMAND_SCHEMAS.add-task<br/>Role: main or research"]
    
    AI --> VALIDATE["Validation<br/>- Has title/description<br/>- Dependencies exist<br/>- Valid priority<br/>- Fix ID conflicts"]
    
    VALIDATE --> ASSIGN["ID Assignment<br/>nextId = max(existing) + 1<br/>In target tag"]
    
    ASSIGN --> WRITE["writeJSON()<br/>Add to tag tasks array"]
```

**Behavior:**
- Automatically validates and normalizes task priority [scripts/modules/task-manager/add-task.js:104-121]().
- Builds a dependency graph to ensure context for the AI during creation [scripts/modules/task-manager/add-task.js:151-201]().
- Handles both AI-driven creation via `prompt` and manual creation via `manualTaskData` [scripts/modules/task-manager/add-task.js:58-86]().

**Sources:**
- [scripts/modules/task-manager/add-task.js:1-225]()
- [mcp-server/src/tools/add-task.js:20-127]()
- [mcp-server/src/core/direct-functions/add-task.js:1-150]()

### remove-task

Permanently removes a task or subtask from the task list.

**Sources:**
- [scripts/modules/task-manager/remove-task.js:1-200]()

## Task Organization

### move-task

Changes the position of a task within the task list order.

**Sources:**
- [scripts/modules/task-manager/move-task.js:1-150]()
- [mcp-server/src/core/direct-functions/move-task.js:1-100]()

## Storage and Concurrency

**Diagram: File Storage Concurrency Control**

```mermaid
graph TB
    CMD1["Command Instance 1<br/>update-task 5"]
    CMD2["Command Instance 2<br/>set-status 3 done"]
    
    CMD1 --> WRITE1["writeJSON() call"]
    CMD2 --> WRITE2["writeJSON() call"]
    
    WRITE1 --> LOCK["withFileLock()<br/>Exclusive lock acquisition"]
    WRITE2 --> LOCK
    
    LOCK --> QUEUE{Lock Available?}
    
    QUEUE -->|Yes| ACQUIRE1["Acquire lock<br/>Command 1"]
    QUEUE -->|No| WAIT["Wait for release<br/>Command 2"]
    
    ACQUIRE1 --> READ1["Read tasks.json"]
    READ1 --> MODIFY1["Modify data"]
    MODIFY1 --> SAVE1["Write to disk"]
    SAVE1 --> RELEASE1["Release lock"]
    
    RELEASE1 --> ACQUIRE2["Acquire lock<br/>Command 2"]
    ACQUIRE2 --> READ2["Read tasks.json<br/>Gets updated data"]
    READ2 --> MODIFY2["Modify data"]
    MODIFY2 --> SAVE2["Write to disk"]
    SAVE2 --> RELEASE2["Release lock"]
```

All file-based task modifications use the `withFileLock()` mechanism (abstracted in `writeJSON`) to ensure atomic operations. Commands also attempt remote operations via the Bridge layer if configured for API storage [scripts/modules/task-manager/update-task-by-id.js:108-126]().

**Sources:**
- [scripts/modules/task-manager/update-task-by-id.js:108-126]()
- [scripts/modules/task-manager/expand-task.js:75-93]()

## Metadata Updates (MCP Only)

MCP tools support merging arbitrary metadata into tasks and subtasks without AI processing. This is handled via the `metadata` parameter in `update_task` and `update_subtask`.

**Behavior:**
- Metadata is merged using a "Fast Path" that skips AI service calls if no prompt is provided [scripts/modules/task-manager/update-task-by-id.js:185-202]().
- Metadata updates are validated before execution [mcp-server/src/tools/update-task.js:90-97]().

**Sources:**
- [scripts/modules/task-manager/update-task-by-id.js:185-202]()
- [mcp-server/src/tools/update-task.js:90-97]()
- [mcp-server/src/tools/update-subtask.js:81-88]()

## Error Handling

**Common Validation Errors:**

| Error | Cause | Solution |
|-------|-------|----------|
| `Task with ID X not found` | Task doesn't exist or wrong tag | Verify ID with `tm list` [scripts/modules/task-manager/update-task-by-id.js:147-150]() |
| `Task X is already marked as done` | Attempting to modify completed task | Change status to `pending` first [scripts/modules/task-manager/update-task-by-id.js:152-180]() |
| `Invalid subtask ID format: X` | Missing dot in subtask ID (Solo mode) | Use format `parentId.subtaskId` [scripts/modules/task-manager/update-subtask-by-id.js:123-127]() |
| `Prompt cannot be empty` | Missing required prompt | Provide update context unless only updating metadata [scripts/modules/task-manager/update-task-by-id.js:80-87]() |

**Sources:**
- [scripts/modules/task-manager/update-task-by-id.js:80-180]()
- [scripts/modules/task-manager/update-subtask-by-id.js:123-127]()

---

# Page: AI-Powered Commands

# AI-Powered Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp-server/src/core/direct-functions/analyze-task-complexity.js](mcp-server/src/core/direct-functions/analyze-task-complexity.js)
- [mcp-server/src/core/direct-functions/expand-all-tasks.js](mcp-server/src/core/direct-functions/expand-all-tasks.js)
- [mcp-server/src/core/direct-functions/expand-task.js](mcp-server/src/core/direct-functions/expand-task.js)
- [mcp-server/src/core/direct-functions/parse-prd.js](mcp-server/src/core/direct-functions/parse-prd.js)
- [mcp-server/src/core/direct-functions/set-task-status.js](mcp-server/src/core/direct-functions/set-task-status.js)
- [mcp-server/src/core/direct-functions/update-subtask-by-id.js](mcp-server/src/core/direct-functions/update-subtask-by-id.js)
- [mcp-server/src/core/direct-functions/update-task-by-id.js](mcp-server/src/core/direct-functions/update-task-by-id.js)
- [mcp-server/src/core/direct-functions/update-tasks.js](mcp-server/src/core/direct-functions/update-tasks.js)
- [mcp-server/src/tools/analyze.js](mcp-server/src/tools/analyze.js)
- [mcp-server/src/tools/expand-task.js](mcp-server/src/tools/expand-task.js)
- [mcp-server/src/tools/parse-prd.js](mcp-server/src/tools/parse-prd.js)
- [mcp-server/src/tools/set-task-status.js](mcp-server/src/tools/set-task-status.js)
- [mcp-server/src/tools/update-subtask.js](mcp-server/src/tools/update-subtask.js)
- [mcp-server/src/tools/update-task.js](mcp-server/src/tools/update-task.js)
- [mcp-server/src/tools/update.js](mcp-server/src/tools/update.js)
- [scripts/modules/task-manager/analyze-task-complexity.js](scripts/modules/task-manager/analyze-task-complexity.js)
- [scripts/modules/task-manager/expand-task.js](scripts/modules/task-manager/expand-task.js)
- [scripts/modules/task-manager/update-subtask-by-id.js](scripts/modules/task-manager/update-subtask-by-id.js)
- [scripts/modules/task-manager/update-task-by-id.js](scripts/modules/task-manager/update-task-by-id.js)
- [scripts/modules/task-manager/update-tasks.js](scripts/modules/task-manager/update-tasks.js)
- [scripts/task-complexity-report.json](scripts/task-complexity-report.json)

</details>



This document covers CLI commands and MCP tools that use AI models to generate, analyze, and modify tasks intelligently. These commands integrate with the AI provider system to perform context-aware operations on your task list.

For manual task operations without AI, see [Task Modification Commands](4.3). For AI model configuration, see [Model Configuration Commands](4.7). For the underlying AI architecture, see [AI Integration](7).

---

## Overview

Task Master provides several AI-powered commands that leverage large language models to automate task management operations. These commands use the unified AI service layer to support 20+ AI providers with automatic retry and fallback logic.

### AI-Powered Command Summary

| Command | Purpose | Primary Use Case | AI Role |
|---------|---------|------------------|---------|
| `parse-prd` | Generate tasks from PRD | Bootstrap new projects | Main or Research |
| `expand` | Break task into subtasks | Decompose complex work | Main or Research |
| `update` | Update multiple tasks (bulk) | Apply changes to task range | Main or Research |
| `update-task` | Update single task | Refine specific task | Main or Research |
| `analyze-complexity` | Analyze task complexity | Identify tasks needing breakdown | Main or Research |
| `research` | Research with fresh data | Get current information | Research |

**Sources:** [scripts/modules/task-manager/expand-task.js:45-53](), [scripts/modules/task-manager/update-tasks.js:42-49](), [scripts/modules/task-manager/analyze-task-complexity.js:48-65]()

---

## AI Command Processing Architecture

The system uses a "Direct Function" pattern to bridge the gap between the Natural Language space (MCP/CLI inputs) and the Code Entity space (Core logic).

```mermaid
graph TB
    subgraph "Natural Language Entry Points"
        CLI["CLI Command<br/>(task-master expand)"]
        MCP["MCP Tool<br/>(register_expand_task_tool)"]
    end
    
    subgraph "Code Entity Space: Bridge & Core"
        MCP --> DIRECT_FN["Direct Function<br/>expandTaskDirect()"]
        CLI --> CMD_FN["Core Logic<br/>expandTask()"]
        DIRECT_FN --> CMD_FN
        
        CMD_FN --> BRIDGE{tryExpandViaRemote}
        BRIDGE -->|"API Storage"| REMOTE["Remote API Call"]
        BRIDGE -->|"File Storage"| LOCAL["Local Processing"]
    end
    
    subgraph "AI Execution Pipeline"
        LOCAL --> CTX["ContextGatherer.gather()"]
        CTX --> FUZZY["FuzzyTaskSearch.findRelevantTasks()"]
        FUZZY --> PROMPT["PromptManager.loadPrompt()"]
        PROMPT --> AI_SVC["generateObjectService()"]
    end
    
    subgraph "Storage & Response"
        AI_SVC --> WRITE["writeJSON()"]
        WRITE --> UI["displayAiUsageSummary()"]
    end
```

**Figure 1: AI Command Processing Flow** - Shows the complete pipeline from CLI/MCP entry through storage routing and AI invocation.

**Sources:** [scripts/modules/task-manager/expand-task.js:45-117](), [mcp-server/src/core/direct-functions/expand-task.js:1-40](), [scripts/modules/ai-services-unified.js:1-50]()

---

## Command Reference

### parse-prd
Parses a Product Requirements Document (PRD) to automatically generate initial tasks.

**Implementation:**
- **Entry Point:** `parsePRDDirect` [mcp-server/src/core/direct-functions/parse-prd.js:34]()
- **Logic:** Calls `parsePRD` from the task-manager module [mcp-server/src/core/direct-functions/parse-prd.js:155]().
- **Data Flow:** 
  1. Resolves input PRD path via `resolvePrdPath` [mcp-server/src/core/direct-functions/parse-prd.js:67]().
  2. Determines task count using `getDefaultNumTasks` [mcp-server/src/core/direct-functions/parse-prd.js:116]().
  3. Invokes `generateObjectService` with the `parse-prd` schema [mcp-server/src/core/direct-functions/parse-prd.js:168]().

**Sources:** [mcp-server/src/tools/parse-prd.js:25-67](), [mcp-server/src/core/direct-functions/parse-prd.js:34-216]()

---

### expand
Decomposes a complex task into a set of manageable subtasks.

**Implementation:**
- **Function:** `expandTask` [scripts/modules/task-manager/expand-task.js:45]()
- **Complexity Integration:** It looks for a complexity report at `complexityReportPath` [scripts/modules/task-manager/expand-task.js:158](). If found, it uses `recommendedSubtasks` to set the expansion depth [scripts/modules/task-manager/expand-task.js:193-197]().
- **Context Gathering:** Uses `FuzzyTaskSearch` to find relevant context within the task list to inform the expansion [scripts/modules/task-manager/expand-task.js:124-130]().

**Sources:** [scripts/modules/task-manager/expand-task.js:45-207](), [mcp-server/src/tools/expand-task.js:1-50]()

---

### update (Bulk & Single)
Task Master provides three distinct AI update pathways:

| Function | Scope | Key Behavior |
|----------|-------|--------------|
| `updateTasks` | Bulk (ID >= fromId) | Filters active tasks and applies a global context change [scripts/modules/task-manager/update-tasks.js:78-80](). |
| `updateTaskById` | Single Task | Supports "Append Mode" for timestamped logs or "Full Update" for rewriting task details [scripts/modules/task-manager/update-task-by-id.js:52-59](). |
| `updateSubtaskById` | Single Subtask | Specifically targets "parentId.subtaskId" (e.g., "1.2") [scripts/modules/task-manager/update-subtask-by-id.js:140-142](). |

**Data Flow for Updates:**
1. **Bridge Check:** Calls `tryUpdateViaRemote` to see if the project is in "Team Mode" (Hamster/API storage) [scripts/modules/task-manager/update-task-by-id.js:108-119]().
2. **Context:** Uses `ContextGatherer` to pull in related task descriptions [scripts/modules/task-manager/update-task-by-id.js:207-223]().
3. **Execution:** Calls `generateObjectService` for structured updates or `generateTextService` for simple appends [scripts/modules/task-manager/update-task-by-id.js:24-26]().

**Sources:** [scripts/modules/task-manager/update-tasks.js:42-103](), [scripts/modules/task-manager/update-task-by-id.js:52-230](), [scripts/modules/task-manager/update-subtask-by-id.js:43-153]()

---

### analyze-complexity
Scans tasks to assign complexity scores and identify candidates for expansion.

**Implementation:**
- **Function:** `analyzeTaskComplexity` [scripts/modules/task-manager/analyze-task-complexity.js:48]()
- **Scoring:** Assigns a `complexityScore` (typically 1-10). Tasks exceeding the `thresholdScore` (default 5) are flagged for expansion [scripts/modules/task-manager/analyze-task-complexity.js:51]().
- **Output:** Generates a `complexity-report.json` containing `reasoning` and `recommendedSubtasks` [scripts/task-complexity-report.json:11-43]().

```mermaid
graph LR
    subgraph "Complexity Analysis Code Entities"
        DATA["readJSON(tasks.json)"] --> FILTER["Filter: Active Statuses<br/>(pending, blocked, in-progress)"]
        FILTER --> ANALYZE["analyzeTaskComplexity()"]
        ANALYZE --> AI["AI Service:<br/>COMMAND_SCHEMAS['analyze-complexity']"]
        AI --> REPORT["resolveComplexityReportOutputPath()"]
    end
```

**Sources:** [scripts/modules/task-manager/analyze-task-complexity.js:48-186](), [scripts/task-complexity-report.json:1-45]()

---

### research
A specialized command that utilizes web-enabled AI models (e.g., Perplexity) to gather fresh information.

**Implementation:**
- **Role:** Uses the `research` AI role defined in the model configuration [scripts/modules/task-manager/update-task-by-id.js:42]().
- **Validation:** Checks `isApiKeySet('perplexity', session)` before proceeding [scripts/modules/task-manager/update-task-by-id.js:95]().
- **Usage:** Often used as a flag (`--research`) on other commands to enhance their context with real-time web data [mcp-server/src/tools/update-task.js:38-41]().

**Sources:** [scripts/modules/task-manager/update-task-by-id.js:95-106](), [mcp-server/src/tools/update-task.js:38-41]()

---

## Metadata Updates
AI commands also support merging raw metadata into tasks without necessarily changing the task's natural language content.

- **Tooling:** `validateMcpMetadata` ensures the metadata string is valid JSON [mcp-server/src/tools/update-task.js:90-97]().
- **Fast Path:** If a metadata update is requested without a prompt, the system skips the AI call and performs a direct merge via `writeJSON` [scripts/modules/task-manager/update-task-by-id.js:185-201]().

**Sources:** [mcp-server/src/tools/update-task.js:90-103](), [scripts/modules/task-manager/update-task-by-id.js:183-202]()

---

# Page: Tag Management Commands

# Tag Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/src/commands/list.command.spec.ts](apps/cli/src/commands/list.command.spec.ts)
- [apps/cli/src/commands/list.command.ts](apps/cli/src/commands/list.command.ts)
- [apps/cli/src/commands/tags.command.ts](apps/cli/src/commands/tags.command.ts)
- [apps/cli/src/ui/display/tables.ts](apps/cli/src/ui/display/tables.ts)
- [apps/cli/tests/integration/commands/loop.command.test.ts](apps/cli/tests/integration/commands/loop.command.test.ts)
- [apps/cli/tests/unit/commands/show.command.spec.ts](apps/cli/tests/unit/commands/show.command.spec.ts)
- [scripts/modules/task-manager/tag-management.js](scripts/modules/task-manager/tag-management.js)
- [tests/unit/task-manager/tag-management.test.js](tests/unit/task-manager/tag-management.test.js)

</details>



## Purpose and Scope

This page documents the tag management commands in the Task Master CLI. Tags provide isolated task contexts for organizing work across features, experiments, team members, or development phases. Each tag maintains its own separate task list, preventing conflicts and enabling parallel development workflows.

The system supports both local file-based storage and remote API-based storage (Hamster/Team Mode) via a bridge pattern [scripts/modules/task-manager/tag-management.js:61-68]().

---

## Tag System Overview

The tag system organizes tasks into named contexts, similar to Git branches. Each tag maintains a completely isolated list of tasks, subtasks, and metadata. The default tag is `master`.

### Key Concepts

| Concept | Description | File Location |
|---------|-------------|---------------|
| **Current Tag** | The active tag context for all task operations | `state.json` → `currentTag` |
| **Tag Metadata** | Description and creation timestamp for each tag | `tasks.json` → `[tagName].metadata` [scripts/modules/task-manager/tag-management.js:158-166]() |
| **Tag Isolation** | Tasks in different tags are completely separate | `tasks.json` → separate keys per tag [scripts/modules/task-manager/tag-management.js:128-135]() |
| **Ready Tasks** | Actionable tasks with satisfied dependencies within a tag | [scripts/modules/task-manager/tag-management.js:13-14]() |

**Sources:** [apps/cli/src/commands/tags.command.ts:72-84](), [scripts/modules/task-manager/tag-management.js:13-26]()

---

## Tag Management Architecture

The CLI uses a command-class pattern that delegates business logic to legacy JavaScript modules, which in turn use a bridge to handle both local and remote storage.

### Natural Language to Code Entity Space

The following diagram maps user intentions to the specific code entities that handle them.

```mermaid
graph TD
    subgraph "User Intent (Natural Language)"
        List["'List my tags'"]
        Add["'Create a new context'"]
        Use["'Switch to feature-x'"]
    end

    subgraph "CLI Entry Points (Code Space)"
        TagsCmd["TagsCommand<br/>apps/cli/src/commands/tags.command.ts"]
        ExecList["executeList()<br/>line 250"]
        ExecAdd["executeAdd()<br/>line 303"]
        ExecUse["executeUse()<br/>line 354"]
    end

    subgraph "Logic & Bridge (Code Space)"
        LegacyList["legacyListTags()<br/>scripts/modules/task-manager/tag-management.js"]
        LegacyAdd["legacyCreateTag()<br/>scripts/modules/task-manager/tag-management.js"]
        BridgeAdd["tryAddTagViaRemote()<br/>@tm/bridge"]
    end

    List --> TagsCmd
    Add --> TagsCmd
    Use --> TagsCmd

    TagsCmd --> ExecList
    TagsCmd --> ExecAdd
    TagsCmd --> ExecUse

    ExecList --> LegacyList
    ExecAdd --> LegacyAdd
    LegacyAdd --> BridgeAdd
```

**Sources:** [apps/cli/src/commands/tags.command.ts:30-48](), [scripts/modules/task-manager/tag-management.js:8-12]()

---

## Data Flow and Storage

### Tag Storage Structure

```mermaid
graph TB
    subgraph "Storage Layer"
        TasksFile["tasks.json"]
        StateFile["state.json"]
    end
    
    subgraph "tasks.json Schema"
        TagRoot["Root Object"]
        Master["'master': { tasks: [], metadata: {} }"]
        Feature["'feature-auth': { tasks: [], metadata: {} }"]
    end
    
    subgraph "state.json Schema"
        StateRoot["{ currentTag: 'master' }"]
    end

    TasksFile --> TagRoot
    TagRoot --> Master
    TagRoot --> Feature
    StateFile --> StateRoot
```

**Sources:** [scripts/modules/task-manager/tag-management.js:111-135](), [tests/unit/task-manager/tag-management.test.js:17-29]()

---

## Command Reference

### tags list (List All Tags)

Lists all available tags with metadata, task counts, and current tag indicator.

#### Syntax
```bash
tm tags list [options]
```

#### Options
| Option | Description |
|--------|-------------|
| `--show-metadata` | Show additional tag metadata (created date, description) |
| `--ready` | Show only tags that have actionable tasks (dependencies satisfied) |

#### Implementation
The `legacyListTags` function calculates "Ready Tasks" by filtering for tasks where `isTaskComplete` is false and `filterReadyTasks` returns them as actionable [scripts/modules/task-manager/tag-management.js:13-14]().

**Sources:** [apps/cli/src/commands/tags.command.ts:102-120](), [tests/unit/task-manager/tag-management.test.js:117-148]()

---

### tags add (Create New Tag)

Creates a new tag context. If using Team Mode, this redirects to the Hamster web UI [apps/cli/src/commands/tags.command.ts:140]().

#### Syntax
```bash
tm tags add <name> [options]
```

#### Options
| Option | Description |
|--------|-------------|
| `--description <desc>` | Optional tag description |
| `--copy-from <tag>` | Copy all tasks from an existing tag into the new one |
| `--from-branch` | Automatically name the tag based on the current Git branch |

#### Validation
- Tag names must be alphanumeric, hyphens, or underscores [scripts/modules/task-manager/tag-management.js:90-94]().
- Names `master`, `main`, and `default` are reserved [scripts/modules/task-manager/tag-management.js:97-100]().

**Sources:** [apps/cli/src/commands/tags.command.ts:125-146](), [scripts/modules/task-manager/tag-management.js:83-100]()

---

### tags use (Switch Current Tag)

Switches the active context for all subsequent CLI commands.

#### Syntax
```bash
tm tags use <name|id>
```

#### Implementation
1. Checks if the tag exists in `tasks.json` [scripts/modules/task-manager/tag-management.js:314-317]().
2. Updates the `currentTag` field in `state.json` [scripts/modules/task-manager/tag-management.js:338-340]().
3. If using API storage, calls `tryUseTagViaRemote` [scripts/modules/task-manager/tag-management.js:11]().

**Sources:** [apps/cli/src/commands/tags.command.ts:151-168](), [scripts/modules/task-manager/tag-management.js:304-350]()

---

### tags remove (Delete Tag)

Permanently removes a tag and all its associated tasks.

#### Syntax
```bash
tm tags remove <name> [-y]
```

#### Safety Checks
- Cannot delete the `master` tag [scripts/modules/task-manager/tag-management.js:387-389]().
- Cannot delete the currently active tag [scripts/modules/task-manager/tag-management.js:392-394]().
- Requires confirmation unless `-y` or `--yes` is provided [apps/cli/src/commands/tags.command.ts:176]().

**Sources:** [apps/cli/src/commands/tags.command.ts:173-191](), [scripts/modules/task-manager/tag-management.js:373-400]()

---

### tags rename

Renames an existing tag while preserving all tasks and metadata.

#### Syntax
```bash
tm tags rename <oldName> <newName>
```

**Sources:** [apps/cli/src/commands/tags.command.ts:196-211](), [tests/unit/task-manager/tag-management.test.js:54-75]()

---

### tags copy

Duplicates a tag's task list into a new tag.

#### Syntax
```bash
tm tags copy <source> <target> [--description <desc>]
```

#### Implementation
Uses a deep copy of the tasks array from the source tag structure in `tasks.json` [scripts/modules/task-manager/tag-management.js:159-160]().

**Sources:** [apps/cli/src/commands/tags.command.ts:216-233](), [tests/unit/task-manager/tag-management.test.js:77-115]()

---

## Technical Debt Note

The current implementation of `TagsCommand` relies on legacy JavaScript modules in the `scripts/` directory [apps/cli/src/commands/tags.command.ts:12-29](). Future refactors aim to move this logic into a dedicated `TagService` within `@tm/core` to improve type safety and maintainability [apps/cli/src/commands/tags.command.ts:18-21]().

---

# Page: Authentication and Context Commands

# Authentication and Context Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [apps/cli/src/commands/auth.command.ts](apps/cli/src/commands/auth.command.ts)
- [apps/cli/src/commands/briefs.command.ts](apps/cli/src/commands/briefs.command.ts)
- [apps/cli/src/commands/context.command.ts](apps/cli/src/commands/context.command.ts)
- [apps/cli/src/commands/export.command.ts](apps/cli/src/commands/export.command.ts)
- [apps/cli/src/utils/auth-guard.ts](apps/cli/src/utils/auth-guard.ts)
- [apps/cli/src/utils/auth-ui.ts](apps/cli/src/utils/auth-ui.ts)
- [apps/cli/src/utils/brief-selection.ts](apps/cli/src/utils/brief-selection.ts)
- [apps/cli/src/utils/org-selection.ts](apps/cli/src/utils/org-selection.ts)
- [packages/tm-bridge/src/bridge-types.ts](packages/tm-bridge/src/bridge-types.ts)
- [packages/tm-core/src/modules/auth/managers/auth-manager.spec.ts](packages/tm-core/src/modules/auth/managers/auth-manager.spec.ts)
- [packages/tm-core/src/modules/auth/managers/auth-manager.ts](packages/tm-core/src/modules/auth/managers/auth-manager.ts)
- [packages/tm-core/src/modules/auth/services/oauth-service.ts](packages/tm-core/src/modules/auth/services/oauth-service.ts)
- [packages/tm-core/src/modules/auth/services/organization.service.ts](packages/tm-core/src/modules/auth/services/organization.service.ts)
- [packages/tm-core/src/modules/auth/services/session-manager.spec.ts](packages/tm-core/src/modules/auth/services/session-manager.spec.ts)
- [packages/tm-core/src/modules/auth/services/session-manager.ts](packages/tm-core/src/modules/auth/services/session-manager.ts)
- [packages/tm-core/src/modules/auth/types.ts](packages/tm-core/src/modules/auth/types.ts)
- [packages/tm-core/src/modules/integration/clients/supabase-client.spec.ts](packages/tm-core/src/modules/integration/clients/supabase-client.spec.ts)
- [packages/tm-core/src/modules/integration/services/export.service.ts](packages/tm-core/src/modules/integration/services/export.service.ts)

</details>



This page documents the authentication and context management commands available in the Task Master CLI. These commands handle user authentication with tryhamster.com (OAuth 2.0 with PKCE, E2E encryption, and MFA support) and workspace context selection (organization and brief management). It also covers the `export` command for pushing local tasks to the Hamster cloud platform.

**Scope**: This page covers the `auth`, `context`, `briefs`, and `export` command groups.

---

## Overview

Task Master authentication is built on two core concepts:

1. **Authentication** - User identity verification via Supabase OAuth 2.0 with backend-managed PKCE and E2E encryption.
2. **Context** - Workspace selection (which organization and brief you're working with).

Authentication is **required** for:
- Accessing briefs on tryhamster.com.
- Collaborative task management.
- Team invitations.
- Exporting local tasks to Hamster.

Context selection is **required** after authentication to specify which organization and brief you're working with for remote operations.

---

## Authentication Commands

The `auth` command group manages user authentication with tryhamster.com.

### Command Structure

```bash
tm auth <subcommand> [options]
```

### Available Subcommands

| Subcommand | Description | Options |
|------------|-------------|---------|
| `login [token]` | Authenticate with browser OAuth or token | `-y, --yes` (skip prompts)<br/>`--no-header` (suppress banner) |
| `logout` | Clear credentials and end session | `--no-header` |
| `status` | Display current authentication status | `--no-header` |
| `refresh` | Refresh authentication token | `--no-header` |

**Sources**: [apps/cli/src/commands/auth.command.ts:45-130]()

---

### `auth login` - Secure OAuth 2.0 Flow

**Primary authentication method using OAuth 2.0 with Backend PKCE and E2E encryption.**

```bash
# Interactive browser-based OAuth (default)
tm auth login

# Token-based authentication (for SSH/remote environments)
tm auth login <token>
```

**Secure Authentication Flow**:
The system uses a sophisticated flow where tokens are never stored in plaintext on the server:
1. **Key Generation**: CLI generates an RSA keypair locally.
2. **Backend PKCE**: CLI sends the public key to the backend to start a flow. The backend manages PKCE parameters (code_verifier never leaves the server).
3. **E2E Encryption**: After the user authenticates in the browser, the backend encrypts the resulting tokens with the CLI's public key.
4. **Decryption**: The CLI polls for status, receives encrypted tokens, and decrypts them using its private key.

```mermaid
sequenceDiagram
    participant CLI as "Task Master CLI"
    participant B as "Hamster Backend"
    participant S as "Supabase Auth"
    
    CLI->>CLI: generateKeyPair() (RSA)
    CLI->>B: POST /api/auth/cli/start (publicKey)
    B-->>CLI: flow_id, verification_url
    CLI->>CLI: openBrowser(verification_url)
    Note over CLI, S: User Authenticates in Browser
    S-->>B: Auth Code
    B->>S: Exchange Code for Tokens
    B->>B: Encrypt Tokens with CLI Public Key
    loop Polling
        CLI->>B: GET /api/auth/cli/status (flow_id)
    end
    B-->>CLI: encrypted_tokens
    CLI->>CLI: decryptTokens(privateKey)
    CLI->>CLI: saveContext() to state.json
```

**Sources**: [packages/tm-core/src/modules/auth/services/oauth-service.ts:131-248](), [packages/tm-core/src/modules/auth/services/oauth-service.ts:2-9]()

---

## Context Commands

The `context` command group manages workspace context (organization and brief selection). Context is stored in `~/.taskmaster/state.json`.

### Available Subcommands

| Subcommand | Description | Arguments |
|------------|-------------|-----------|
| (default) | Show current context | `[briefOrUrl]` - Optional brief ID/URL to set |
| `org [orgId]` | Select organization | `[orgId]` - Org ID or slug |
| `brief [briefIdOrUrl]` | Select brief | `[briefIdOrUrl]` - Brief ID or Hamster URL |
| `clear` | Clear all context | None |

**Sources**: [apps/cli/src/commands/context.command.ts:51-130]()

### `context brief` - Brief Selection Logic

The `context brief` command allows users to search for and select a brief within their organization.

**Implementation Details**:
- **Search**: Uses `@inquirer/search` to filter briefs by title, UUID, or short ID.
- **Grouping**: Briefs are grouped by status (e.g., `delivering`, `aligned`, `refining`) using `getBriefStatusWithColor`.
- **Metadata**: Displays task counts and relative update times (e.g., "2 hours ago").

**Sources**: [apps/cli/src/utils/brief-selection.ts:26-225](), [apps/cli/src/commands/context.command.ts:95-102]()

---

## Export Command

The `export` command allows users to push their local tasks (from `tasks.json`) to Hamster by creating a new brief.

### Command Structure

```bash
tm export [options]
```

| Option | Description |
|--------|-------------|
| `--tag <tag>` | Export tasks from a specific tag |
| `--title <title>` | Set the title for the new Hamster brief |
| `--invite` | Prompt for email addresses to invite collaborators |

### Data Flow: Local to Cloud

```mermaid
graph LR
    subgraph "Local Environment"
        TS["tasks.json (FileStorage)"]
        EX["ExportCommand"]
    end
    
    subgraph "Hamster Cloud"
        API["Hamster API"]
        DB["Supabase/Briefs"]
    end
    
    EX -->|"read local tasks"| TS
    EX -->|"ensureAuthenticated()"| API
    EX -->|"generateBriefFromTasks()"| API
    API -->|"create brief"| DB
    API -->|"return brief URL"| EX
```

**Implementation Details**:
- **Validation**: Before exporting, the command validates tasks using `validateTasks` to ensure they meet Hamster's requirements (e.g., non-empty titles).
- **Service**: Orchestrated by `ExportService.generateBriefFromTasks`.
- **Mapping**: The command tracks which local tags have been exported in the local state to prevent duplicate exports.

**Sources**: [apps/cli/src/commands/export.command.ts:77-107](), [packages/tm-core/src/modules/integration/services/export.service.ts:260-310](), [apps/cli/src/commands/export.command.ts:220-280]()

---

## Technical Architecture

### Context and Auth Data Model

The `UserContext` interface defines the active workspace state, while `AuthCredentials` handles identity.

```mermaid
classDiagram
    class AuthCredentials {
        +string token
        +string userId
        +string email
        +string expiresAt
        +UserContext selectedContext
    }
    class UserContext {
        +string orgId
        +string orgName
        +string briefId
        +string briefName
        +string briefStatus
        +string updatedAt
    }
    AuthCredentials "1" --o "1" UserContext : contains
```

**Sources**: [packages/tm-core/src/modules/auth/types.ts:5-25]()

### Auth Guard Pattern

Most remote commands are protected by the `withAuth` higher-order function or the `ensureAuthenticated` utility.

1. **Check Session**: Calls `authDomain.hasValidSession()`.
2. **Check Org**: If authenticated but no organization is in context, it triggers `ensureOrgSelected()`.
3. **Trigger Login**: If no session exists, it triggers the `authenticateWithBrowserMFA()` flow.

**Sources**: [apps/cli/src/utils/auth-guard.ts:69-165](), [apps/cli/src/utils/auth-guard.ts:184-203]()

### Organization Selection

When multiple organizations are available, `ensureOrgSelected` provides an interactive list. If only one organization exists, it is automatically selected and the context is updated.

**Sources**: [apps/cli/src/utils/org-selection.ts:56-159]()

---

# Page: Model Configuration Commands

# Model Configuration Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/src/commands/models/custom-providers.ts](apps/cli/src/commands/models/custom-providers.ts)
- [apps/cli/src/commands/models/prompts.ts](apps/cli/src/commands/models/prompts.ts)
- [apps/cli/src/commands/models/setup.ts](apps/cli/src/commands/models/setup.ts)
- [apps/cli/src/commands/models/types.ts](apps/cli/src/commands/models/types.ts)
- [apps/cli/src/lib/model-management.ts](apps/cli/src/lib/model-management.ts)
- [mcp-server/src/core/direct-functions/models.js](mcp-server/src/core/direct-functions/models.js)
- [mcp-server/src/tools/models.js](mcp-server/src/tools/models.js)
- [packages/tm-core/src/common/constants/providers.ts](packages/tm-core/src/common/constants/providers.ts)
- [scripts/modules/ai-services-unified.js](scripts/modules/ai-services-unified.js)
- [scripts/modules/config-manager.js](scripts/modules/config-manager.js)
- [scripts/modules/supported-models.json](scripts/modules/supported-models.json)
- [scripts/modules/task-manager/is-task-dependent.js](scripts/modules/task-manager/is-task-dependent.js)
- [scripts/modules/task-manager/models.js](scripts/modules/task-manager/models.js)
- [src/ai-providers/index.js](src/ai-providers/index.js)
- [tests/unit/ai-services-unified.test.js](tests/unit/ai-services-unified.test.js)

</details>



This page documents the `models` command and related functionality for configuring AI model providers and model selections in task-master. Model configuration determines which AI services are used for different operations: main operations (task generation, updates), research operations (knowledge retrieval), and fallback operations (error recovery).

For general configuration management including environment variables and configuration files, see [Configuration Management](). For information about AI provider architecture and how providers are integrated, see [AI Integration]().

## Model Roles and Configuration Structure

Task-master uses a **role-based model configuration system** where different AI models serve distinct purposes:

| Role | Purpose | Default Provider | Default Model | Typical Use Cases |
|------|---------|-----------------|---------------|-------------------|
| **main** | Primary task operations | `anthropic` | `claude-sonnet-4-20250514` | PRD parsing, task expansion, task updates, complexity analysis |
| **research** | Knowledge retrieval beyond training cutoff | `perplexity` | `sonar` | Research-backed operations with `--research` flag |
| **fallback** | Error recovery and retry operations | `anthropic` | `claude-3-7-sonnet-20250219` | Automatic fallback when main provider fails |

Each role configuration specifies:
- **provider**: The AI service provider name (e.g., `anthropic`, `openai`, `perplexity`) [scripts/modules/config-manager.js:29-31]()
- **modelId**: The specific model identifier within that provider [scripts/modules/config-manager.js:31]()
- **maxTokens**: Maximum tokens for output generation [scripts/modules/config-manager.js:32]()
- **temperature**: Randomness/creativity parameter (0.0-1.0) [scripts/modules/config-manager.js:33]()
- **baseURL** (optional): Custom base URL for compatible providers [scripts/modules/config-manager.js:56-57]()

**Sources:** [scripts/modules/config-manager.js:27-70](), [scripts/modules/config-manager.js:148-165]()

### Model Configuration Storage

The configuration is resolved from multiple sources, starting with defaults and layering project-specific settings.

Title: Model Configuration Resolution Flow
```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvFile[".env file<br/>API keys"]
        ConfigFile[".taskmaster/config.json<br/>Model settings"]
        MCPConfig[".cursor/mcp.json<br/>MCP-specific API keys"]
    end
    
    subgraph "Configuration Structure"
        RoleConfig["Role-Based Configuration"]
        MainRole["models.main<br/>provider, modelId<br/>maxTokens, temperature"]
        ResearchRole["models.research<br/>provider, modelId<br/>maxTokens, temperature"]
        FallbackRole["models.fallback<br/>provider, modelId<br/>maxTokens, temperature"]
        
        RoleConfig --> MainRole
        RoleConfig --> ResearchRole
        RoleConfig --> FallbackRole
    end
    
    subgraph "Runtime Resolution"
        ConfigManager["config-manager.js<br/>_loadAndValidateConfig()"]
        RoleGetters["Role-Specific Getters<br/>getMainProvider()<br/>getResearchModelId()"]
        APIKeyResolver["API Key Resolution<br/>resolveEnvVariable()"]
    end
    
    EnvFile --> APIKeyResolver
    MCPConfig --> APIKeyResolver
    ConfigFile --> ConfigManager
    ConfigManager --> RoleGetters
    RoleGetters --> MainRole
    RoleGetters --> ResearchRole
    RoleGetters --> FallbackRole
```

**Sources:** [scripts/modules/config-manager.js:101-167](), [scripts/modules/config-manager.js:27-70](), [scripts/modules/utils.js:20]()

## The `models` Command

The `models` command provides multiple interfaces for managing AI model configuration:

```bash
# View current model configuration
tm models

# Interactive setup wizard
tm models --setup

# Set main model
tm models --set-main anthropic:claude-sonnet-4-20250514

# Set research model
tm models --set-research perplexity:sonar-pro

# Set fallback model
tm models --set-fallback anthropic:claude-3-7-sonnet-20250219

# List all available models
tm models --list
```

### Command Flow

Title: Models Command Execution Logic
```mermaid
graph TB
    ModelsCommand["models command"]
    
    subgraph "Operation Modes"
        ViewMode["Default: View Mode"]
        SetupMode["--setup: Interactive Wizard"]
        SetMainMode["--set-main: Configure main"]
        SetResearchMode["--set-research: Configure research"]
        SetFallbackMode["--set-fallback: Configure fallback"]
        ListMode["--list: List models"]
    end
    
    subgraph "Core Implementation"
        GetModelConfig["getModelConfiguration()<br/>models.js:148"]
        RunInteractiveSetup["runInteractiveSetup()<br/>setup.ts"]
        SetModel["setModel(role, modelId, options)<br/>models.js:697"]
        GetAvailableModels["getAvailableModelsList()<br/>models.js:262"]
    end
    
    subgraph "Data Layer"
        GetConfig["getConfig(projectRoot)<br/>config-manager.js"]
        WriteConfig["writeConfig(config, projectRoot)<br/>config-manager.js"]
        ValidateProvider["validateProvider(provider)<br/>config-manager.js"]
    end
    
    ModelsCommand --> ViewMode
    ModelsCommand --> SetupMode
    ModelsCommand --> SetMainMode
    ModelsCommand --> SetResearchMode
    ModelsCommand --> SetFallbackMode
    ModelsCommand --> ListMode
    
    ViewMode --> GetModelConfig
    SetupMode --> RunInteractiveSetup
    SetMainMode --> SetModel
    SetResearchMode --> SetModel
    SetFallbackMode --> SetModel
    ListMode --> GetAvailableModels
    
    GetModelConfig --> GetConfig
    SetModel --> ValidateProvider
    SetModel --> WriteConfig
    GetAvailableModels --> GetConfig
```

**Sources:** [scripts/modules/task-manager/models.js:148](), [scripts/modules/task-manager/models.js:262](), [scripts/modules/task-manager/models.js:697](), [mcp-server/src/core/direct-functions/models.js:36-51]()

## Interactive Setup Wizard

The `--setup` flag launches an interactive wizard. In the CLI application, this uses `inquirer` and `search` prompts to guide the user through provider and model selection.

### Setup Wizard Features
- **Provider Filtering**: Only displays providers that are currently supported or configured [apps/cli/src/commands/models/prompts.ts:29-42]().
- **Role Validation**: Filters models based on their `allowed_roles` (e.g., only "research" models for the research role) [apps/cli/src/commands/models/prompts.ts:69]().
- **Custom Provider Support**: Includes specialized flows for OpenRouter, Ollama, Bedrock, Azure, Vertex, LMStudio, and OpenAI-compatible endpoints [apps/cli/src/commands/models/custom-providers.ts:20-161]().
- **Cost Transparency**: Displays input/output pricing from `supported-models.json` during selection [apps/cli/src/commands/models/prompts.ts:74-80]().

**Sources:** [apps/cli/src/commands/models/prompts.ts:20-148](), [apps/cli/src/commands/models/custom-providers.ts:20-161]()

## Setting Specific Models

Users can directly configure roles without the wizard using the `--set-[role]` flags.

### Custom Provider Flags
When setting a model, specific flags or provider hints can be used to indicate non-standard endpoints:
- `--openrouter`: Validates the model ID against the OpenRouter API [apps/cli/src/commands/models/custom-providers.ts:30-40]().
- `--ollama`: Checks the local Ollama instance for the model tag [apps/cli/src/commands/models/custom-providers.ts:50-66]().
- `--azure`: Configures Azure OpenAI deployment names [apps/cli/src/commands/models/custom-providers.ts:88-106]().
- `--base-url`: Sets a custom endpoint for `openai-compatible` or `ollama` providers [mcp-server/src/tools/models.js:75-80]().

### Model Setting Implementation
The `setModel` function performs the following steps:
1. Parses the model string (e.g., `anthropic:claude-3-sonnet`).
2. Validates the provider against `VALIDATED_PROVIDERS` or `CUSTOM_PROVIDERS_ARRAY` [scripts/modules/config-manager.js:179-206]().
3. Verifies role compatibility (e.g., checking if a model is allowed for `main` vs `research`) [apps/cli/src/commands/models/prompts.ts:69]().
4. Updates the `config.json` file in the `.taskmaster` directory [scripts/modules/task-manager/models.js:24]().

**Sources:** [scripts/modules/task-manager/models.js:697](), [packages/tm-core/src/common/constants/providers.ts:7-39](), [mcp-server/src/core/direct-functions/models.js:36-51]()

## Provider Configuration

### Supported Providers
Task Master supports a wide range of providers categorized into validated (pre-defined lists) and custom (user-defined endpoints).

| Provider Category | Examples |
|-------------------|----------|
| **Validated** | `anthropic`, `openai`, `google`, `perplexity`, `xai`, `groq` [packages/tm-core/src/common/constants/providers.ts:7-21]() |
| **Custom/CLI** | `ollama`, `azure`, `bedrock`, `vertex`, `claude-code`, `gemini-cli`, `grok-cli`, `codex-cli` [packages/tm-core/src/common/constants/providers.ts:26-39]() |

### API Key Resolution
The system resolves API keys using `resolveEnvVariable`, which checks:
1. MCP Session variables (if running via MCP) [scripts/modules/utils.js:919]().
2. Project-level `.env` files [scripts/modules/utils.js:940]().
3. System environment variables [scripts/modules/utils.js:971]().

**Sources:** [packages/tm-core/src/common/constants/providers.ts:1-50](), [scripts/modules/utils.js:900-985]()

## Viewing Model Information

The `getModelConfiguration` function provides a detailed report of the current setup.

Title: Model Configuration Data Flow
```mermaid
graph LR
    subgraph "Core State"
        ConfigJSON[".taskmaster/config.json"]
        ModelMap["supported-models.json"]
    end
    
    subgraph "Logic: models.js"
        GetConfig["getModelConfiguration()"]
        CheckKeys["isApiKeySet()"]
        CheckMCP["getMcpApiKeyStatus()"]
    end
    
    subgraph "Output"
        ActiveModels["activeModels Object"]
        MainStatus["Main Provider/Model/Cost"]
        ResearchStatus["Research Provider/Model/Cost"]
        KeyStatus["CLI vs MCP Key Presence"]
    end
    
    ConfigJSON --> GetConfig
    ModelMap --> GetConfig
    GetConfig --> CheckKeys
    GetConfig --> CheckMCP
    CheckKeys --> ActiveModels
    CheckMCP --> ActiveModels
    ActiveModels --> MainStatus
    ActiveModels --> ResearchStatus
    ActiveModels --> KeyStatus
```

**Sources:** [scripts/modules/task-manager/models.js:148-260](), [scripts/modules/config-manager.js:19-20]()

## MCP Tool Integration

The `models` command is exposed to AI agents via the MCP `models` tool. This allows agents to:
- Inspect their own configuration [mcp-server/src/tools/models.js:18]().
- Switch models for better performance or lower cost [mcp-server/src/tools/models.js:20-37]().
- Discover available models [mcp-server/src/tools/models.js:38-43]().

The tool uses `modelsDirect` to bridge the MCP request to the core logic [mcp-server/src/core/direct-functions/models.js:60-129]().

**Sources:** [mcp-server/src/tools/models.js:14-111](), [mcp-server/src/core/direct-functions/models.js:60-129]()

---

# Page: Loop Command

# Loop Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/src/commands/loop.command.spec.ts](apps/cli/src/commands/loop.command.spec.ts)
- [apps/cli/src/commands/loop.command.ts](apps/cli/src/commands/loop.command.ts)
- [packages/tm-core/src/index.ts](packages/tm-core/src/index.ts)
- [packages/tm-core/src/modules/loop/index.ts](packages/tm-core/src/modules/loop/index.ts)
- [packages/tm-core/src/modules/loop/loop-domain.ts](packages/tm-core/src/modules/loop/loop-domain.ts)
- [packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap](packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap)
- [packages/tm-core/src/modules/loop/presets/default.ts](packages/tm-core/src/modules/loop/presets/default.ts)
- [packages/tm-core/src/modules/loop/presets/duplication.ts](packages/tm-core/src/modules/loop/presets/duplication.ts)
- [packages/tm-core/src/modules/loop/presets/entropy.ts](packages/tm-core/src/modules/loop/presets/entropy.ts)
- [packages/tm-core/src/modules/loop/presets/linting.ts](packages/tm-core/src/modules/loop/presets/linting.ts)
- [packages/tm-core/src/modules/loop/presets/test-coverage.ts](packages/tm-core/src/modules/loop/presets/test-coverage.ts)
- [packages/tm-core/src/modules/loop/services/loop.service.spec.ts](packages/tm-core/src/modules/loop/services/loop.service.spec.ts)
- [packages/tm-core/src/modules/loop/services/loop.service.ts](packages/tm-core/src/modules/loop/services/loop.service.ts)
- [packages/tm-core/src/modules/loop/types.ts](packages/tm-core/src/modules/loop/types.ts)

</details>



The `loop` command automates the execution of development tasks by running Claude Code iteratively until all work is complete or a stopping condition is met. Each iteration processes one discrete unit of work (task, test, lint fix, etc.) based on the selected preset. This command is designed for autonomous task completion workflows where Claude Code can work through a backlog without manual intervention.

For broader context on AI-powered commands, see [AI-Powered Commands](#4.4). For manual task execution, see [Task Viewing Commands](#4.2) and [Task Modification Commands](#4.3).

---

## Command Syntax

```bash
task-master loop [options]
```

### Options

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--iterations` | `-n` | number | auto* | Maximum number of iterations to run |
| `--prompt` | `-p` | string | `default` | Preset name or path to custom prompt file |
| `--progress-file` | | string | `.taskmaster/progress.txt` | Path to progress log file |
| `--tag` | `-t` | string | | Only work on tasks with this tag |
| `--project` | | string | auto-detected | Project root directory |
| `--sandbox` | | boolean | false | Run Claude in Docker sandbox mode |
| `--no-output` | | boolean | false | Exclude full Claude output from iteration results |
| `--verbose` | `-v` | boolean | false | Show Claude's work in real-time |

\* **Auto-iteration logic**: For the `default` preset, iterations default to the count of pending tasks + subtasks. For other presets, it defaults to 10. User-provided `--iterations` always takes precedence. [[apps/cli/src/commands/loop.command.ts:73-85](), [packages/tm-core/src/modules/loop/loop-domain.ts:136-174]()]

**Sources**: [[apps/cli/src/commands/loop.command.ts:36-61](), [packages/tm-core/src/modules/loop/types.ts:43-91]()]

---

## Presets

Presets are predefined prompts optimized for specific development workflows. Each preset instructs Claude to complete one unit of work per iteration.

### Available Presets

| Preset | Purpose | Completion Marker |
|--------|---------|-------------------|
| `default` | Complete tasks from Taskmaster backlog | `<loop-complete>ALL_DONE</loop-complete>` |
| `test-coverage` | Write meaningful tests for uncovered code | `<loop-complete>COVERAGE_TARGET</loop-complete>` |
| `linting` | Fix lint errors and type errors one by one | `<loop-complete>ZERO_ERRORS</loop-complete>` |
| `duplication` | Refactor duplicated code into shared utilities | `<loop-complete>LOW_DUPLICATION</loop-complete>` |
| `entropy` | Fix code smells (long functions, nesting, etc.) | `<loop-complete>LOW_ENTROPY</loop-complete>` |

**Sources**: [[packages/tm-core/src/modules/loop/presets/index.ts:10-13](), [packages/tm-core/src/modules/loop/types.ts:8-13]()]

### Default Preset Details

The `default` preset implements the standard Taskmaster development loop:

1. Run `task-master next` to get the next available task/subtask.
2. Read task details with `task-master show <id>`.
3. Implement following codebase patterns and write tests.
4. Run type check and tests.
5. Mark complete: `task-master set-status --id=<id> --status=done`.
6. Commit with message: `feat(<scope>): <description>`.
7. Append notes to progress file.

**Sources**: [[packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap:3-26]()]

---

## Execution Modes

### Verbose vs Non-Verbose

**Diagram: Output Mode Differences**

```mermaid
graph TB
    subgraph "Non-Verbose Mode (default)"
        NV_START["onIterationStart"] --> NV_EXEC["Execute Claude CLI"]
        NV_EXEC --> NV_WAIT["Wait for completion"]
        NV_WAIT --> NV_PARSE["Parse markers"]
        NV_PARSE --> NV_CALLBACK["onOutput callback"]
        NV_CALLBACK --> NV_END["onIterationEnd"]
    end
    
    subgraph "Verbose Mode (--verbose)"
        V_START["onIterationStart"] --> V_EXEC["Execute Claude CLI<br/>(stream-json)"]
        V_EXEC --> V_STREAM["Stream events"]
        V_STREAM --> V_TEXT["onText callback"]
        V_STREAM --> V_TOOL["onToolUse callback"]
        V_TEXT --> V_END["onIterationEnd"]
        V_TOOL --> V_END
    end
```

**Non-Verbose Mode** (default):
- Executes Claude CLI with `spawnSync`.
- Output appears only after iteration completes.
- Uses `onOutput` callback for presentation. [[packages/tm-core/src/modules/loop/types.ts:36-37]()]

**Verbose Mode** (`--verbose`):
- Executes Claude CLI with `spawn` and `--output-format stream-json`.
- Streams events as Claude generates them.
- Uses `onText` and `onToolUse` callbacks for real-time display. [[packages/tm-core/src/modules/loop/types.ts:28-31]()]
- **Not compatible** with `--sandbox` mode. [[packages/tm-core/src/modules/loop/services/loop.service.ts:116-127]()]

**Sources**: [[packages/tm-core/src/modules/loop/services/loop.service.ts:114-176]()]

### Sandbox Mode

**Sandbox Mode** (`--sandbox`):
- Runs Claude in Docker container via `docker sandbox run claude`. [[packages/tm-core/src/modules/loop/services/loop.service.ts:41-43]()]
- Requires Docker Desktop installed.
- Requires authentication (interactive prompt on first use).

**Authentication Check Flow**:

```mermaid
graph TD
    START["loop --sandbox"] --> CHECK["checkSandboxAuth()"]
    CHECK --> READY{ready?}
    READY -->|true| PROCEED["Proceed with loop"]
    READY -->|false| INTERACTIVE["runInteractiveAuth()"]
    INTERACTIVE --> WAIT["User completes auth<br/>(Ctrl+C)"]
    WAIT --> SUCCESS{success?}
    SUCCESS -->|true| PROCEED
    SUCCESS -->|false| ERROR["Exit with error"]
```

**Sources**: [[packages/tm-core/src/modules/loop/services/loop.service.ts:40-111](), [apps/cli/src/commands/loop.command.ts:146-171]()]

---

## Architecture

**Diagram: Component Hierarchy**

```mermaid
graph TB
    USER["User Terminal"] --> LOOP_CMD["LoopCommand<br/>apps/cli/src/commands/loop.command.ts"]
    LOOP_CMD --> TM_CORE["TmCore<br/>packages/tm-core/src/tm-core.ts"]
    TM_CORE --> LOOP_DOMAIN["LoopDomain<br/>packages/tm-core/src/modules/loop/loop-domain.ts"]
    
    LOOP_DOMAIN --> RUN["run(config)"]
    LOOP_DOMAIN --> CHECK_AUTH["checkSandboxAuth()"]
    LOOP_DOMAIN --> RUN_AUTH["runInteractiveAuth()"]
    
    RUN --> LOOP_SERVICE["LoopService<br/>packages/tm-core/src/modules/loop/services/loop.service.ts"]
    
    LOOP_SERVICE --> EXEC_ITER["executeIteration()"]
    EXEC_ITER --> SPAWN_SYNC["spawnSync<br/>(non-verbose)"]
    EXEC_ITER --> SPAWN_ASYNC["spawn<br/>(verbose)"]
    
    LOOP_SERVICE --> CALLBACKS["LoopOutputCallbacks"]
    CALLBACKS --> LOOP_CMD
```

### Component Responsibilities

**LoopCommand** (CLI Layer):
- Parses options and validates input. [[apps/cli/src/commands/loop.command.ts:35-62]()]
- Creates `LoopOutputCallbacks` for terminal display. [[apps/cli/src/commands/loop.command.ts:182-221]()]
- Delegates to `TmCore.loop.run()`. [[apps/cli/src/commands/loop.command.ts:138]()]

**LoopDomain** (Domain Facade):
- Manages `LoopService` lifecycle. [[packages/tm-core/src/modules/loop/loop-domain.ts:21-28]()]
- Implements iteration resolution logic. [[packages/tm-core/src/modules/loop/loop-domain.ts:151-174]()]
- Coordinates sandbox authentication. [[packages/tm-core/src/modules/loop/loop-domain.ts:30-49]()]

**LoopService** (Business Logic):
- Executes iterations via `spawnSync` or `spawn`. [[packages/tm-core/src/modules/loop/services/loop.service.ts:140-147]()]
- Manages progress file persistence. [[packages/tm-core/src/modules/loop/services/loop.service.ts:220-239]()]
- Parses completion markers from Claude output. [[packages/tm-core/src/modules/loop/services/loop.service.ts:154-167]()]

**Sources**: [[apps/cli/src/commands/loop.command.ts:1-233](), [packages/tm-core/src/modules/loop/loop-domain.ts:1-200](), [packages/tm-core/src/modules/loop/services/loop.service.ts:1-181]()]

---

## Iteration Lifecycle

**Diagram: Single Iteration Flow**

```mermaid
sequenceDiagram
    participant Service as LoopService
    participant Callbacks as LoopOutputCallbacks
    participant CLI as Claude CLI
    
    Service->>Callbacks: onIterationStart(i, total)
    Service->>Service: buildPrompt(config, i)
    Service->>CLI: spawnSync/spawn claude -p <prompt>
    CLI-->>Service: stdout/stderr
    Service->>Callbacks: onOutput(output) OR onText(chunk)
    Service->>Service: parseCompletion(output)
    Service->>Callbacks: onIterationEnd(iteration)
    
    alt Status = complete
        Service->>Service: finalize(all_complete)
    else Status = success
        Service->>Service: sleep(sleepSeconds)
        Note over Service: Continue to next iteration
    end
```

**Sources**: [[packages/tm-core/src/modules/loop/services/loop.service.ts:114-176]()]

### Iteration Status Values

| Status | Meaning | Next Action |
|--------|---------|-------------|
| `success` | Iteration completed successfully | Continue to next iteration |
| `complete` | `<loop-complete>` marker detected | Exit loop: `all_complete` |
| `blocked` | `<loop-blocked>` marker detected | Exit loop: `blocked` |
| `error` | Non-zero exit code or command error | Continue to next iteration |

**Sources**: [[packages/tm-core/src/modules/loop/types.ts:121-132]()]

---

## Progress Tracking

The loop maintains a progress file (default: `.taskmaster/progress.txt`) that accumulates context across iterations. This file is referenced in the prompt, allowing Claude to learn from previous work. [[packages/tm-core/src/modules/loop/services/loop.service.ts:220-239]()]

### Progress File Structure

**Initial Header**:
```markdown
# Taskmaster Loop Progress
# Started: 2025-01-15T10:30:00.000Z
# Preset: default
# Max Iterations: 10
```

**Final Summary**:
```markdown
---
# Loop Complete: 2025-01-15T11:00:00.000Z
- Total iterations: 7
- Tasks completed: 7
- Final status: all_complete
```

**Sources**: [[packages/tm-core/src/modules/loop/services/loop.service.ts:241-256]()]

---

## Completion Markers

Claude signals loop termination by including markers in its output. These are parsed via regex. [[packages/tm-core/src/modules/loop/services/loop.service.ts:154-167]()]

### Marker Format

**Complete Marker**:
`<loop-complete>REASON</loop-complete>`

**Blocked Marker**:
`<loop-blocked>REASON</loop-blocked>`

**Sources**: [[packages/tm-core/src/modules/loop/presets/default.ts:23-24]()]

---

## Output Callbacks

The service layer uses callbacks to decouple business logic from presentation.

```typescript
export interface LoopOutputCallbacks {
	onIterationStart?: (iteration: number, total: number) => void;
	onText?: (text: string) => void;              // Verbose only
	onToolUse?: (toolName: string) => void;        // Verbose only
	onError?: (message: string, severity?: 'warning' | 'error') => void;
	onStderr?: (iteration: number, text: string) => void;
	onOutput?: (output: string) => void;           // Non-verbose only
	onIterationEnd?: (iteration: LoopIteration) => void;
}
```

**Sources**: [[packages/tm-core/src/modules/loop/types.ts:25-40]()]

---

# Page: Rules and IDE Setup Commands

# Rules and IDE Setup Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/tm-profiles/src/detection/detector.spec.ts](packages/tm-profiles/src/detection/detector.spec.ts)
- [packages/tm-profiles/src/detection/detector.ts](packages/tm-profiles/src/detection/detector.ts)
- [packages/tm-profiles/src/detection/index.ts](packages/tm-profiles/src/detection/index.ts)
- [packages/tm-profiles/src/detection/profiles-map.ts](packages/tm-profiles/src/detection/profiles-map.ts)
- [packages/tm-profiles/src/detection/types.ts](packages/tm-profiles/src/detection/types.ts)
- [packages/tm-profiles/src/index.ts](packages/tm-profiles/src/index.ts)
- [src/constants/profiles.js](src/constants/profiles.js)
- [src/profiles/cline.js](src/profiles/cline.js)
- [src/profiles/codex.js](src/profiles/codex.js)
- [src/profiles/cursor.js](src/profiles/cursor.js)
- [src/profiles/index.js](src/profiles/index.js)
- [src/profiles/kilo.js](src/profiles/kilo.js)
- [src/profiles/kiro.js](src/profiles/kiro.js)
- [src/profiles/trae.js](src/profiles/trae.js)
- [src/utils/profiles.js](src/utils/profiles.js)
- [src/utils/rule-transformer.js](src/utils/rule-transformer.js)
- [tests/integration/profiles/cursor-init-functionality.test.js](tests/integration/profiles/cursor-init-functionality.test.js)
- [tests/unit/profiles/claude-integration.test.js](tests/unit/profiles/claude-integration.test.js)
- [tests/unit/profiles/cursor-integration.test.js](tests/unit/profiles/cursor-integration.test.js)
- [tests/unit/profiles/kilo-integration.test.js](tests/unit/profiles/kilo-integration.test.js)
- [tests/unit/profiles/kiro-integration.test.js](tests/unit/profiles/kiro-integration.test.js)
- [tests/unit/profiles/mcp-config-validation.test.js](tests/unit/profiles/mcp-config-validation.test.js)
- [tests/unit/profiles/rule-transformer-kilo.test.js](tests/unit/profiles/rule-transformer-kilo.test.js)
- [tests/unit/profiles/rule-transformer.test.js](tests/unit/profiles/rule-transformer.test.js)

</details>



## Purpose and Scope

This page documents the `rules` command, which manages AI IDE-specific configuration files that enable Task Master integration with editors like Claude Code, Cursor, Windsurf, and others. The command handles installation and removal of IDE profiles containing rules files, slash commands, and custom instructions. It includes auto-detection of installed IDEs based on project markers, operating mode filtering (Solo vs Team), and configuration of Model Context Protocol (MCP) settings for supported environments.

For MCP server configuration details, see [MCP Server Configuration](). For IDE-specific integration guides, see [IDE Integration]().

---

## Overview

### What Are IDE Profiles?

IDE profiles are collections of configuration files that integrate Task Master with AI-powered editors. Each profile is defined in the codebase as a `RulesProfile` [src/constants/profiles.js:2-3]() and contains:

- **Rules files**: AI instructions and guidelines specific to the IDE (e.g., `.mdc` files for Cursor).
- **MCP Configuration**: Settings for connecting the IDE to the Task Master MCP server [src/utils/rule-transformer.js:16-19]().
- **Conversion Logic**: Rules to transform base Task Master instructions into the IDE's specific terminology and tool names [src/utils/rule-transformer.js:58-60]().

### The Rule Transformer

Task Master uses a procedural generation approach for rules. Instead of maintaining static files for every IDE, it uses a `Rule Transformer` [src/utils/rule-transformer.js:2-7]() to generate profile-specific rules from base assets. This ensures consistency across all supported editors while respecting their unique syntax and tool naming conventions.

---

## Command Syntax

### Basic Usage

```bash
task-master rules <action> [profiles...] [options]
```

### Actions

| Action | Description |
|--------|-------------|
| `add` | Install rules and MCP config for one or more IDE profiles |
| `remove` | Uninstall rules and configurations for specified profiles |
| `setup` | Run the interactive setup wizard (aliased to `add` without arguments) |

### Common Options

| Option | Description |
|--------|-------------|
| `-y, --yes` | Auto-confirm all prompts (non-interactive mode) |
| `--mode <mode>` | Override operating mode detection (`solo` or `team`) |
| `--force` | Force installation even if files already exist |

---

## Supported IDE Profiles

Task Master maintains a single source of truth for supported profiles in the `RULE_PROFILES` constant [src/constants/profiles.js:33-48]().

### Profile Capabilities

The system distinguishes between "Full Rule Profiles" (which include coding guidelines) and "Integration Guides" (which focus on setup and MCP connectivity) [src/utils/profiles.js:130-157]().

| Profile Key | IDE / Integration | MCP Config Support | Config File Path |
|-------------|-------------------|--------------------|------------------|
| `claude` | Claude Code | Yes | `.mcp.json` |
| `cursor` | Cursor | Yes | `.cursor/mcp.json` |
| `windsurf` | Windsurf | Yes | `.windsurf/mcp.json` |
| `vscode` | VS Code | Yes | `.vscode/mcp.json` |
| `roo` | Roo Code | Yes | `.roo/mcp.json` |
| `kiro` | Kiro | Yes | `.kiro/settings/mcp.json` |
| `gemini` | Gemini | Yes | `.gemini/settings.json` |
| `zed` | Zed | Yes | `.zed/settings.json` |
| `amp` | Amp Code | Yes | `.vscode/settings.json` |
| `opencode` | OpenCode | Yes | `opencode.json` |
| `cline` | Cline | No | N/A |
| `trae` | Trae | No | N/A |
| `codex` | Codex | No | N/A |

**Sources**: [src/constants/profiles.js:33-48](), [tests/unit/profiles/mcp-config-validation.test.js:7-86](), [src/utils/profiles.js:126-163]()

---

## Auto-Detection System

### Detection Logic

Task Master can automatically detect which IDEs are being used in a project by looking for "markers" (specific directories or files) [packages/tm-profiles/src/detection/profiles-map.ts:22-94]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User runs 'tm rules add'"]
        AutoDetect["System looks for IDEs"]
    end

    subgraph "Code Entity Space"
        detectFunc["detectInstalledIDEs()"]
        markers["IDE_MARKERS array"]
        preSelect["getPreSelectedProfiles()"]
        
        detectFunc --> markers
        markers -->|".cursor/ (directory)"| cursor["cursor profile"]
        markers -->|".claude/ (directory)"| claude["claude profile"]
        markers -->|".windsurf/ (directory)"| windsurf["windsurf profile"]
        markers -->|".roo/ (directory)"| roo["roo profile"]
        markers -->|"GEMINI.md (file)"| gemini["gemini profile"]
    end

    UserAction --> detectFunc
    AutoDetect --> preSelect
```

### Detection Implementation

The `detectInstalledIDEs` function iterates through `IDE_MARKERS` and performs a `fs.statSync` check on each marker path [packages/tm-profiles/src/detection/detector.ts:21-53](). If a directory or file marker is found, that profile is flagged as "exists" and becomes a candidate for pre-selection in interactive prompts [packages/tm-profiles/src/detection/detector.ts:67-69]().

**Sources**: [packages/tm-profiles/src/detection/profiles-map.ts:22-94](), [packages/tm-profiles/src/detection/detector.ts:21-53](), [src/utils/profiles.js:111-113]()

---

## Adding IDE Profiles

### Interactive Setup Workflow

When running `task-master rules add` (or `setup`), the system launches `runInteractiveProfilesSetup` [src/utils/profiles.js:111]().

1. **Auto-Detection**: Calls `getPreSelectedProfiles` to find existing IDE markers [src/utils/profiles.js:113]().
2. **Display**: Shows a formatted list of available profiles using `boxen` and `chalk`, highlighting detected ones [src/utils/profiles.js:172-185]().
3. **Selection**: Presents a checkbox prompt where detected IDEs are pre-checked [src/utils/profiles.js:199-206]().
4. **Execution**: Selected profiles are passed to the rule transformer for file generation.

### Rule Transformation Process

The transformation pipeline converts generic Task Master rules into IDE-specific formats using several specialized functions in `rule-transformer.js`:

```mermaid
graph LR
    subgraph "Input Assets"
        BaseRules["Base .mdc files"]
    end

    subgraph "Transformation Engine (rule-transformer.js)"
        Terms["replaceBasicTerms()"]
        Tools["replaceToolReferences()"]
        Docs["updateDocReferences()"]
        Files["updateFileReferences()"]
    end

    subgraph "Output Profiles"
        CursorOut[".cursor/rules/"]
        RooOut[".roo/"]
        ClaudeOut[".mcp.json"]
    end

    BaseRules --> Terms
    Terms --> Tools
    Tools --> Docs
    Docs --> Files
    Files --> CursorOut
    Files --> RooOut
    Files --> ClaudeOut
```

- **replaceBasicTerms**: Replaces generic terminology (e.g., "Cursor") with the profile's name [src/utils/rule-transformer.js:60-78]().
- **replaceToolReferences**: Maps standard Task Master tool names to the specific names defined in the profile's `conversionConfig.toolNames` [src/utils/rule-transformer.js:83-109]().
- **updateDocReferences**: Updates documentation links to point to profile-specific guides [src/utils/rule-transformer.js:114-127]().

**Sources**: [src/utils/profiles.js:111-206](), [src/utils/rule-transformer.js:60-165]()

---

## Operating Mode Integration

The rules command is sensitive to the system's `Operating Mode` (Solo vs Team).

1. **Mode Detection**: The command checks the current operating mode via `getOperatingMode()` [src/utils/profiles.js:17]().
2. **Filtering**: The `filterRulesByMode()` function is used to ensure that only relevant rules are installed [src/utils/rule-transformer.js:28](). For example, Team-specific commands like `goham` are excluded when in Solo mode.
3. **Cleanup**: When switching modes, the system can call `removeTaskMasterRuleFiles()` to ensure no stale rules from the previous mode remain in the IDE directories [src/utils/rule-transformer.js:215-235]().

---

## Removal and Safety Checks

### Removal Process
The `remove` action deletes the generated rule files from the IDE's specific `rulesDir` [src/utils/rule-transformer.js:216](). It identifies files to delete by looking at the profile's `fileMap` [src/utils/rule-transformer.js:223]().

### Safety Safeguards
- **Empty State Check**: The `wouldRemovalLeaveNoProfiles()` function checks if a removal action will leave the project with zero active IDE integrations, allowing the CLI to warn the user [src/utils/profiles.js:78-90]().
- **MCP Cleanup**: In addition to deleting rules, the command can remove Task Master specific entries from IDE configuration files (like `settings.json`) using `removeTaskMasterMCPConfiguration()` [src/utils/rule-transformer.js:17-18]().

**Sources**: [src/utils/profiles.js:78-90](), [src/utils/rule-transformer.js:215-235]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/mcp.json](.cursor/mcp.json)
- [mcp-server/server.js](mcp-server/server.js)
- [mcp-server/src/index.js](mcp-server/src/index.js)
- [mcp-server/src/logger.js](mcp-server/src/logger.js)
- [mcp-server/src/tools/utils.js](mcp-server/src/tools/utils.js)

</details>



The MCP Server provides a Model Context Protocol implementation that exposes Task Master functionality as structured tools for AI IDE clients. It serves as a bridge between AI development environments (Claude Code, Cursor, Windsurf, VS Code, etc.) and the core business logic, allowing AI agents to manage tasks, parse requirements, and analyze complexity directly within the developer's workflow.

For detailed tool specifications and parameters, see [MCP Tools Reference](#5.1). For client-side integration patterns, see [IDE Integration](#5.3). For context optimization strategies, see [Tool Loading and Optimization](#5.4).

---

## Architecture Overview

The MCP Server is implemented using the `FastMCP` library and provides a suite of tools organized into functional categories. The system follows a layered architecture that separates protocol concerns from business logic, enabling code reuse between the CLI and MCP server.

### MCP Server Entry Points

```mermaid
graph TB
    subgraph "Entry Points"
        ServerJS["mcp-server/server.js<br/>Executable script"]
        IndexJS["mcp-server/src/index.js<br/>TaskMasterMCPServer class"]
    end
    
    subgraph "Server Implementation"
        FastMCP["FastMCP Instance<br/>fastmcp library"]
        
        subgraph "Tool Layer"
            ToolsDir["mcp-server/src/tools/index.js<br/>Tool registration logic"]
            ToolUtils["mcp-server/src/tools/utils.js<br/>getProjectRoot, getTagInfo,<br/>processMCPResponseData"]
        end
        
        subgraph "Core Integration"
            ProviderReg["ProviderRegistry<br/>src/provider-registry/index.js"]
            MCPProvider["MCPProvider<br/>mcp-server/src/providers/mcp-provider.js"]
            TmCore["tm-core logic<br/>Shared business logic"]
        end
    end
    
    ServerJS --> IndexJS
    IndexJS --> FastMCP
    IndexJS --> ToolsDir
    IndexJS --> ProviderReg
    ToolsDir --> ToolUtils
    ProviderReg --> MCPProvider
    IndexJS --> TmCore
```

**Sources:**
- [mcp-server/server.js:1-39]() - Server entry point and environment setup
- [mcp-server/src/index.js:29-59]() - `TaskMasterMCPServer` class definition
- [mcp-server/src/index.js:149-155]() - Registration of `MCPProvider` with `ProviderRegistry`
- [mcp-server/src/tools/index.js:1-15]() - Tool registration exports

### Execution Flow

The server initializes by configuring the tool mode (core, standard, or all) and registering the corresponding tools with the `FastMCP` instance. Upon connection, it registers an `MCPProvider` which allows the server to leverage the client's AI sampling capabilities if supported.

**Sources:**
- [mcp-server/src/index.js:64-99]() - `init()` method and tool registration
- [mcp-server/src/index.js:132-173]() - `registerRemoteProvider()` logic

---

## Project Root Detection

The MCP server implements a sophisticated multi-source project root detection system in `mcp-server/src/tools/utils.js` to ensure consistent operation across different IDE environments and terminal contexts.

### Project Root Resolution Precedence

```mermaid
graph TD
    Start["Request Project Root"] --> Env["1. TASK_MASTER_PROJECT_ROOT<br/>Env Var Override"]
    Env -- "Not Set" --> Args["2. Explicit Argument<br/>projectRoot in tool call"]
    Args -- "Not Provided" --> Session["3. MCP Session Roots<br/>session.roots[0].uri"]
    Session -- "Not Found" --> Cached["4. Last Known Root<br/>lastFoundProjectRoot"]
    Cached -- "Not Cached" --> Markers["5. Current Directory<br/>Check for .taskmaster or .git"]
    Markers -- "No Markers" --> Fallback["6. process.cwd()<br/>With Warning"]

    Env -- "Found" --> Normalize["Normalize Path"]
    Args -- "Found" --> Normalize
    Session -- "Found" --> Normalize
    Cached -- "Found" --> Normalize
    Markers -- "Found" --> Normalize
    Fallback --> Normalize
    
    Normalize --> Final["Absolute Path"]
```

**Sources:**
- [mcp-server/src/tools/utils.js:107-167]() - `getProjectRoot` precedence logic
- [mcp-server/src/tools/utils.js:175-276]() - `getProjectRootFromSession` implementation
- [mcp-server/src/tools/utils.js:15-18]() - Import of `PROJECT_MARKERS` and `lastFoundProjectRoot`

---

## Tool Loading and Context Optimization

To manage the context window of AI models effectively, the server supports different loading modes. This prevents "context bloat" by only exposing necessary tools.

| Mode | Description | Key Tools Included |
| :--- | :--- | :--- |
| **Core** | Essential task viewing and status updates | `get_tasks`, `set_status`, `next_task` |
| **Standard** | Common development workflow tools | Core + `add_task`, `update_task`, `analyze_complexity` |
| **All** | Full feature set | Standard + `parse_prd`, `research`, `tags`, etc. |

The `TASK_MASTER_TOOLS` environment variable controls this behavior. Additionally, the server supports **deferred loading**, allowing tools to be discovered dynamically.

For details, see [Tool Loading and Optimization](#5.4).

**Sources:**
- [mcp-server/src/index.js:67-75]() - Tool mode initialization
- [mcp-server/src/tools/index.js:12-15]() - Tool registration function

---

## Request Processing and Response Formatting

The server standardizes how data is returned to AI agents to ensure brevity and relevance.

### Response Data Processing
The `processMCPResponseData` utility automatically strips verbose fields like `details` and `testStrategy` from task objects unless explicitly requested. This optimization significantly reduces token consumption in long conversations.

### Metadata Injection
Every successful response is wrapped with metadata including:
- **Version**: Current server version from `package.json`.
- **Tag Info**: The currently active tag and a list of available tags in the project.

**Sources:**
- [mcp-server/src/tools/utils.js:29-41]() - `getVersionInfo` implementation
- [mcp-server/src/tools/utils.js:49-99]() - `getTagInfo` implementation
- [mcp-server/src/tools/utils.js:286-325]() - `handleApiResult` for metadata injection

---

## Configuration and IDE Integration

The MCP server is typically configured via an `mcp.json` file (e.g., in `.cursor/mcp.json`) or via environment variables.

### Example Configuration
```json
{
  "mcpServers": {
    "task-master-ai": {
      "command": "node",
      "args": ["./dist/mcp-server.js"],
      "env": {
        "ANTHROPIC_API_KEY": "...",
        "TASK_MASTER_TOOLS": "standard"
      }
    }
  }
}
```

For detailed setup instructions for specific IDEs like Cursor, Windsurf, and VS Code, see [IDE Integration](#5.3). For comprehensive environment variable and configuration options, see [MCP Server Configuration](#5.2).

**Sources:**
- [.cursor/mcp.json:1-21]() - Example MCP server configuration
- [mcp-server/src/index.js:17-20]() - Environment variable loading via `dotenv`

---

# Page: MCP Tools Reference

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/task-master.js](bin/task-master.js)
- [mcp-server/src/core/direct-functions/add-task.js](mcp-server/src/core/direct-functions/add-task.js)
- [mcp-server/src/core/direct-functions/complexity-report.js](mcp-server/src/core/direct-functions/complexity-report.js)
- [mcp-server/src/core/direct-functions/next-task.js](mcp-server/src/core/direct-functions/next-task.js)
- [mcp-server/src/core/direct-functions/parse-prd.js](mcp-server/src/core/direct-functions/parse-prd.js)
- [mcp-server/src/core/direct-functions/set-task-status.js](mcp-server/src/core/direct-functions/set-task-status.js)
- [mcp-server/src/core/task-master-core.js](mcp-server/src/core/task-master-core.js)
- [mcp-server/src/tools/add-subtask.js](mcp-server/src/tools/add-subtask.js)
- [mcp-server/src/tools/add-task.js](mcp-server/src/tools/add-task.js)
- [mcp-server/src/tools/clear-subtasks.js](mcp-server/src/tools/clear-subtasks.js)
- [mcp-server/src/tools/complexity-report.js](mcp-server/src/tools/complexity-report.js)
- [mcp-server/src/tools/expand-all.js](mcp-server/src/tools/expand-all.js)
- [mcp-server/src/tools/fix-dependencies.js](mcp-server/src/tools/fix-dependencies.js)
- [mcp-server/src/tools/index.js](mcp-server/src/tools/index.js)
- [mcp-server/src/tools/next-task.js](mcp-server/src/tools/next-task.js)
- [mcp-server/src/tools/parse-prd.js](mcp-server/src/tools/parse-prd.js)
- [mcp-server/src/tools/remove-dependency.js](mcp-server/src/tools/remove-dependency.js)
- [mcp-server/src/tools/remove-subtask.js](mcp-server/src/tools/remove-subtask.js)
- [mcp-server/src/tools/set-task-status.js](mcp-server/src/tools/set-task-status.js)
- [mcp-server/src/tools/validate-dependencies.js](mcp-server/src/tools/validate-dependencies.js)
- [scripts/modules/commands.js](scripts/modules/commands.js)
- [scripts/modules/task-manager.js](scripts/modules/task-manager.js)
- [scripts/modules/task-manager/add-task.js](scripts/modules/task-manager/add-task.js)
- [scripts/modules/ui.js](scripts/modules/ui.js)
- [tests/unit/mcp/tools/add-task.test.js](tests/unit/mcp/tools/add-task.test.js)

</details>



This document provides a comprehensive reference for all Model Context Protocol (MCP) tools exposed by the Task Master system. MCP tools enable AI agents and integrated development environments like Cursor to interact programmatically with Task Master's task management capabilities.

MCP tools are the **recommended interface** for programmatic access, offering better performance, structured data exchange, and enhanced error handling compared to CLI parsing. Each tool corresponds to a core Task Master operation and follows standardized patterns for parameter validation and result formatting.

## MCP Tool Architecture

MCP tools serve as the programmatic interface layer between AI agents and Task Master's core functionality. The server is built using the `FastMCP` framework [mcp-server/src/tools/index.js:40]().

### Tool Execution Flow

The system uses a layered architecture to bridge Natural Language prompts from agents into structured code operations.

```mermaid
graph TD
    subgraph "Natural Language Space (AI Agent)"
        Agent["AI Agent / IDE"]
        Prompt["'Add a task to implement auth'"]
    end
    
    subgraph "MCP Server Layer (mcp-server/)"
        FastMCP["FastMCP Server Instance"]
        ToolReg["Tool Registration (e.g., registerAddTaskTool)"]
        ZodSchema["Zod Parameter Validation"]
    end
    
    subgraph "Bridge Layer (mcp-server/src/core/)"
        DirectFunc["Direct Function (e.g., addTaskDirect)"]
        TM_Core["task-master-core.js Registry"]
    end
    
    subgraph "Code Entity Space (@tm/core & scripts/)"
        CoreLogic["task-manager.js Logic"]
        AIService["ai-services-unified.js"]
        Config["config-manager.js"]
        Storage["tasks.json / API Storage"]
    end
    
    Agent -- "JSON-RPC Call" --> FastMCP
    FastMCP --> ToolReg
    ToolReg --> ZodSchema
    ZodSchema -- "Validated Args" --> DirectFunc
    DirectFunc -- "Call Core" --> CoreLogic
    CoreLogic -- "Generate Task" --> AIService
    CoreLogic -- "Read/Write" --> Storage
    CoreLogic -- "Check Settings" --> Config
```

**Sources:** [mcp-server/src/tools/index.js:40-172](), [mcp-server/src/core/task-master-core.js:46-80](), [scripts/modules/task-manager.js:37-65](), [mcp-server/src/tools/add-task.js:21-125]()

### Implementation Components

| Component | File/Path | Role |
|-----------|-----------|------|
| **Server Entry** | `mcp-server/server.js` | Initializes the FastMCP server. |
| **Tool Registry** | [mcp-server/src/tools/tool-registry.js]() | Maps tool names to registration functions. |
| **Direct Functions** | [mcp-server/src/core/direct-functions/]() | Pure JS wrappers that invoke core logic without CLI overhead. |
| **Path Utilities** | [mcp-server/src/core/utils/path-utils.js]() | Resolves project-relative paths to absolute paths for the server. |
| **Response Handlers** | `@tm/mcp` | Standardizes `handleApiResult` and `createErrorResponse`. |

**Sources:** [mcp-server/src/tools/index.js:7-14](), [mcp-server/src/core/task-master-core.js:7-40](), [mcp-server/src/tools/add-task.js:6-14]()

## Core Tool Categories

Task Master organizes tools into specific functional groups. Loading can be restricted via the `TASK_MASTER_TOOLS` environment variable (modes: `core`, `standard`, `all`) [mcp-server/src/tools/index.js:20-31]().

### Project Initialization & Setup
- **`initialize_project`**: Sets up the `.taskmaster` directory and configuration.
- **`parse_prd`**: Converts a `prd.txt` file into a structured `tasks.json` list.
  - **Parameters**: `input` (path), `projectRoot`, `numTasks`, `research` (boolean), `append` (boolean) [mcp-server/src/tools/parse-prd.js:30-67]().
  - **Logic**: Invokes `parsePRDDirect` which wraps the core `parsePRD` logic [mcp-server/src/core/direct-functions/parse-prd.js:155-172]().

### Task Management (CRUD)
- **`add_task`**: Creates a new task using AI or manual data.
  - **Parameters**: `prompt`, `title`, `description`, `priority` (`high`|`medium`|`low`), `dependencies`, `projectRoot`, `tag` [mcp-server/src/tools/add-task.js:24-67]().
  - **Implementation**: Calls `addTaskDirect` -> `addTask` [scripts/modules/task-manager/add-task.js:77-86]().
- **`update_task` / `update_subtask`**: Modifies existing entities. `update_subtask` specifically appends timestamped progress [mcp-server/src/core/task-master-core.js:36-37]().
- **`set_task_status`**: Transitions tasks through the lifecycle (`pending`, `in-progress`, `done`, etc.) [mcp-server/src/tools/set-task-status.js:37-41]().
- **`remove_task`**: Deletes a task and cleans up dependent references [mcp-server/src/core/direct-functions/remove-task.js]().

### AI-Powered Expansion & Analysis
- **`expand_task`**: Breaks a single task into subtasks.
- **`expand_all`**: Batch expansion of all pending tasks based on complexity recommendations [mcp-server/src/tools/expand-all.js:23-66]().
- **`analyze_project_complexity`**: Generates a `task-complexity-report.json` using AI to score tasks 1-10 [mcp-server/src/core/direct-functions/analyze-task-complexity.js]().
- **`research`**: Invokes the Research Model (e.g., Perplexity) to gather technical context before task execution [mcp-server/src/core/direct-functions/research.js]().

### Tag & Context Management
- **`list_tags`**: Shows all available task list contexts.
- **`add_tag` / `use_tag`**: Creates or switches the active context (e.g., for different git branches) [mcp-server/src/core/task-master-core.js:72-75]().
- **`move_task`**: Moves tasks between different tags [mcp-server/src/core/direct-functions/move-task-cross-tag.js]().

## Universal Parameter Patterns

Most tools follow a strict schema for path resolution:

1.  **`projectRoot`**: Required. Must be an absolute path. The `withNormalizedProjectRoot` wrapper ensures consistency [mcp-server/src/tools/add-task.js:72]().
2.  **`tag`**: Optional. If omitted, the system resolves the current tag (often `master` or the current git branch) using `resolveTag` [mcp-server/src/tools/parse-prd.js:75-78]().
3.  **`file`**: Optional. Allows overriding the default `tasks/tasks.json` location [mcp-server/src/tools/add-task.js:55-58]().

## Data Flow: `add_task` Example

This diagram bridges the Natural Language request to the underlying storage logic.

```mermaid
graph LR
    subgraph "NL Space"
        UserPrompt["'Add task to fix CSS'"]
    end

    subgraph "MCP Tool Entity"
        Tool["add_task (mcp-server/src/tools/add-task.js)"]
        Zod["Zod Schema Validation"]
    end

    subgraph "Core Entity Space"
        Direct["addTaskDirect (mcp-server/src/core/direct-functions/add-task.js)"]
        Logic["addTask (scripts/modules/task-manager/add-task.js)"]
        Storage["writeJSON (scripts/modules/utils.js)"]
    end

    UserPrompt --> Tool
    Tool --> Zod
    Zod --> Direct
    Direct --> Logic
    Logic --> Storage
```

**Sources:** [mcp-server/src/tools/add-task.js:21-125](), [scripts/modules/task-manager/add-task.js:77-212](), [mcp-server/src/core/task-master-core.js:55]()

## Error Handling

The MCP server uses a standardized error response mechanism:
- **Validation Errors**: Caught by Zod schemas before execution.
- **Execution Errors**: Caught in `try/catch` blocks within the tool's `execute` function [mcp-server/src/tools/add-task.js:120-123]().
- **Result Formatting**: Uses `handleApiResult` to wrap core returns into a structure the MCP client (like Cursor) can parse [mcp-server/src/tools/parse-prd.js:91-96]().

**Sources:** [mcp-server/src/tools/parse-prd.js:97-100](), [mcp-server/src/tools/set-task-status.js:120-125]()

---

# Page: MCP Server Configuration

# MCP Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/mcp.json](.cursor/mcp.json)
- [.taskmaster/CLAUDE.md](.taskmaster/CLAUDE.md)
- [apps/docs/capabilities/mcp.mdx](apps/docs/capabilities/mcp.mdx)
- [apps/docs/getting-started/quick-start/configuration-quick.mdx](apps/docs/getting-started/quick-start/configuration-quick.mdx)
- [assets/AGENTS.md](assets/AGENTS.md)
- [docs/configuration.md](docs/configuration.md)
- [llms-install.md](llms-install.md)
- [mcp-server/src/tools/utils.js](mcp-server/src/tools/utils.js)
- [scripts/modules/task-manager/parse-prd/parse-prd-helpers.js](scripts/modules/task-manager/parse-prd/parse-prd-helpers.js)
- [scripts/modules/task-manager/scope-adjustment.js](scripts/modules/task-manager/scope-adjustment.js)
- [src/ai-providers/base-provider.js](src/ai-providers/base-provider.js)
- [src/utils/create-mcp-config.js](src/utils/create-mcp-config.js)
- [tests/unit/ai-providers/gemini-cli-structured-output.test.js](tests/unit/ai-providers/gemini-cli-structured-output.test.js)
- [tests/unit/mcp/tools/tool-registration.test.js](tests/unit/mcp/tools/tool-registration.test.js)

</details>



This document covers the configuration of the Task Master MCP (Model Context Protocol) server, including the structure of `mcp.json` configuration files, environment variables, server startup options, and connection settings.

## Configuration File Structure

The MCP server is configured using JSON configuration files that specify how AI IDEs should launch and communicate with the server. The most common configuration file is `mcp.json`, though different IDEs may use different file locations.

### Basic mcp.json Structure

```json
{
	"mcpServers": {
		"task-master-ai": {
			"command": "node",
			"args": ["./dist/mcp-server.js"],
			"env": {
				"ANTHROPIC_API_KEY": "ANTHROPIC_API_KEY_HERE",
				"PERPLEXITY_API_KEY": "PERPLEXITY_API_KEY_HERE",
				"OPENAI_API_KEY": "OPENAI_API_KEY_HERE",
				"GOOGLE_API_KEY": "GOOGLE_API_KEY_HERE",
				"GROQ_API_KEY": "GROQ_API_KEY_HERE",
				"XAI_API_KEY": "XAI_API_KEY_HERE",
				"OPENROUTER_API_KEY": "OPENROUTER_API_KEY_HERE",
				"MISTRAL_API_KEY": "MISTRAL_API_KEY_HERE",
				"AZURE_OPENAI_API_KEY": "AZURE_OPENAI_API_KEY_HERE",
				"OLLAMA_API_KEY": "OLLAMA_API_KEY_HERE",
				"GITHUB_API_KEY": "GITHUB_API_KEY_HERE"
			}
		}
	}
}
```

**Sources:** [.cursor/mcp.json:1-22](), [docs/configuration.md:97-108]()

### Configuration Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `command` | string | Yes | The executable to run (typically `node` or `npx`) [[.cursor/mcp.json:4]()] |
| `args` | array | Yes | Command-line arguments, including path to MCP server script [[.cursor/mcp.json:5]()] |
| `env` | object | No | Environment variables to pass to the server process [[.cursor/mcp.json:6-18]()] |

### VS Code Extension Configuration

The VS Code extension exposes additional configuration options through workspace settings with the `taskmaster.*` prefix. These settings control the connection lifecycle and performance parameters for the MCP bridge.

**Sources:** [apps/extension/package.json:64-195]() (Note: Detailed property mapping in `package.json` includes `mcp.command`, `mcp.args`, and `mcp.env`).

## Environment Variables

The MCP server uses environment variables for API keys, configuration overrides, and tool loading tiers. Variables are passed through the `env` block in the configuration file.

### API Key Environment Variables

These variables configure authentication for AI providers. While Task Master can read keys from a `.env` file as a fallback, it is recommended to define them in the MCP configuration for reliability.

| Variable | Provider | Required For |
|----------|----------|--------------|
| `ANTHROPIC_API_KEY` | Anthropic (Claude) | Claude models in main/research/fallback roles [[docs/configuration.md:138]()] |
| `PERPLEXITY_API_KEY` | Perplexity | Research mode, web-enabled tasks [[docs/configuration.md:139]()] |
| `OPENAI_API_KEY` | OpenAI | GPT models [[docs/configuration.md:140]()] |
| `GOOGLE_API_KEY` | Google | Gemini models [[docs/configuration.md:141]()] |
| `XAI_API_KEY` | xAI | Grok models [[docs/configuration.md:145]()] |
| `OPENROUTER_API_KEY` | OpenRouter | OpenRouter-proxied models [[docs/configuration.md:144]()] |
| `MISTRAL_API_KEY` | Mistral | Mistral models [[docs/configuration.md:142]()] |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI | Azure-hosted OpenAI models [[docs/configuration.md:143]()] |
| `OLLAMA_API_KEY` | Ollama | Local Ollama models [[.cursor/mcp.json:16]()] |

**Sources:** [.cursor/mcp.json:7-17](), [docs/configuration.md:131-151](), [llms-install.md:21-29]()

### Configurable Tool Loading (`TASK_MASTER_TOOLS`)

The `TASK_MASTER_TOOLS` variable controls which tools are registered with the MCP server, allowing for significant token savings in the AI context window.

| Tier | Count | Description | Included Tools (Examples) |
|------|-------|-------------|---------------------------|
| `core` (or `lean`) | 7 | Essential daily workflow (70% reduction) | `get_tasks`, `next_task`, `get_task`, `set_task_status`, `parse_prd` |
| `standard` | 15 | Common management (50% reduction) | Core + `initialize_project`, `analyze_complexity`, `add_task` |
| `all` | 36+ | Full feature set | Standard + `dependencies`, `tags`, `research`, `autopilot` |

**Sources:** [docs/configuration.md:64-92](), [src/utils/create-mcp-config.js:45-65](), [assets/AGENTS.md:111-122]()

### Tool Loading Logic Flow

```mermaid
graph TD
    subgraph "Tool Selection Logic"
        START["registerTaskMasterTools(server, toolMode)"]
        ENV_CHECK{"TASK_MASTER_TOOLS<br/>env set?"}
        VAL_CHECK{"Is valid tier?<br/>(core/standard/all)"}
        CUSTOM_CHECK{"Is comma-separated<br/>list?"}
        
        LOAD_CORE["Load Core Tools<br/>(7 tools)"]
        LOAD_STD["Load Standard Tools<br/>(15 tools)"]
        LOAD_ALL["Load All Tools<br/>(36+ tools)"]
        LOAD_CUSTOM["Load Specific Tools<br/>(Filtered by registry)"]
    end

    START --> ENV_CHECK
    ENV_CHECK -->|No| LOAD_CORE
    ENV_CHECK -->|Yes| VAL_CHECK
    VAL_CHECK -->|core/lean| LOAD_CORE
    VAL_CHECK -->|standard| LOAD_STD
    VAL_CHECK -->|all| LOAD_ALL
    VAL_CHECK -->|No| CUSTOM_CHECK
    CUSTOM_CHECK -->|Yes| LOAD_CUSTOM
    CUSTOM_CHECK -->|Invalid| LOAD_ALL
```

**Sources:** [tests/unit/mcp/tools/tool-registration.test.js:123-240](), [docs/configuration.md:124-128]()

## Project Root and Working Directory

The MCP server must identify the project root to locate the `.taskmaster/` directory and `tasks.json`.

### Resolution Precedence

The utility function `getProjectRoot` in `mcp-server/src/tools/utils.js` determines the working directory using the following precedence:

1.  **Environment Variable**: `TASK_MASTER_PROJECT_ROOT` [[mcp-server/src/tools/utils.js:116-125]()]
2.  **Explicit Argument**: `projectRoot` passed in tool arguments [[mcp-server/src/tools/utils.js:128-135]()]
3.  **Cached Root**: `lastFoundProjectRoot` (from previous successful operations) [[mcp-server/src/tools/utils.js:138-143]()]
4.  **Project Markers**: Detection of `.taskmaster`, `.git`, or `package.json` in `process.cwd()` [[mcp-server/src/tools/utils.js:146-157]()]
5.  **Current Directory**: Defaults to `process.cwd()` with a warning [[mcp-server/src/tools/utils.js:160-166]()]

### Session-Based Detection

For IDEs like Cursor or Windsurf, the server attempts to extract the workspace root from the MCP session initialization object.

```mermaid
graph LR
    subgraph "Session Path Extraction"
        SESS["MCP Session Object"]
        URI_PATH["session.roots[0].uri"]
        DECODE["decodeURIComponent"]
        STRIP["Strip 'file://'"]
        WIN_FIX["Handle '/C:/' prefix"]
        FINAL["Normalized Absolute Path"]
    end

    SESS --> URI_PATH
    URI_PATH --> DECODE
    DECODE --> STRIP
    STRIP --> WIN_FIX
    WIN_FIX --> FINAL
```

**Sources:** [mcp-server/src/tools/utils.js:175-230]()

## Server Startup and Process Management

The MCP server is typically executed as a child process of the AI IDE.

### Binary Entry Points

The project defines multiple entry points in `package.json`:
- `task-master-ai`: Main CLI entry point.
- `task-master-mcp`: Dedicated MCP server entry point.

**Sources:** [package.json:8-10]()

### Execution Context Flow

When an MCP tool is invoked, the server often spawns a CLI command using `executeTaskMasterCommand`. This function ensures the environment is correctly passed from the MCP server to the underlying CLI logic.

```mermaid
graph TB
    subgraph "Process Execution Space"
        IDE["AI IDE (e.g. Cursor)"]
        MCP_SRV["mcp-server.js"]
        EXEC_CMD["executeTaskMasterCommand()"]
        SPAWN["child_process.spawnSync"]
        CLI_BIN["task-master-ai CLI"]
    end

    subgraph "Code Entities"
        SRV_FILE["mcp-server/src/index.js"]
        UTIL_FILE["mcp-server/src/tools/utils.js"]
    end

    IDE -->|JSON-RPC| MCP_SRV
    MCP_SRV -->|calls| EXEC_CMD
    EXEC_CMD -->|spawns| SPAWN
    SPAWN -->|runs| CLI_BIN
    
    MCP_SRV -.-> SRV_FILE
    EXEC_CMD -.-> UTIL_FILE
```

**Sources:** [mcp-server/src/tools/utils.js:336-365]()

## AI Provider Configuration

While API keys are handled via environment variables, model-specific parameters (like `temperature` and `maxTokens`) are defined in `.taskmaster/config.json`.

### Provider Parameters in config.json

```json
{
  "models": {
    "main": {
      "provider": "anthropic",
      "modelId": "claude-3-7-sonnet-20250219",
      "maxTokens": 64000,
      "temperature": 0.2
    }
  }
}
```

**Sources:** [docs/configuration.md:12-51]()

### Provider Implementation (BaseAIProvider)

The `BaseAIProvider` class manages the lifecycle of AI requests, including proxy setup and parameter validation.

- **Proxy Support**: Enabled via `TASKMASTER_ENABLE_PROXY` or config settings. It uses `EnvHttpProxyAgent` to read standard `http_proxy` variables [[src/ai-providers/base-provider.js:172-194]()].
- **Parameter Validation**: Ensures `temperature` is between 0 and 1 and `maxTokens` is a finite positive number [[src/ai-providers/base-provider.js:217-230]()].

**Sources:** [src/ai-providers/base-provider.js:127-260]()

---

# Page: IDE Integration

# IDE Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mcp.json](.mcp.json)
- [.taskmaster/CLAUDE.md](.taskmaster/CLAUDE.md)
- [apps/docs/capabilities/mcp.mdx](apps/docs/capabilities/mcp.mdx)
- [apps/docs/getting-started/quick-start/configuration-quick.mdx](apps/docs/getting-started/quick-start/configuration-quick.mdx)
- [assets/AGENTS.md](assets/AGENTS.md)
- [assets/roocode/.roo/rules-architect/architect-rules](assets/roocode/.roo/rules-architect/architect-rules)
- [assets/roocode/.roo/rules-ask/ask-rules](assets/roocode/.roo/rules-ask/ask-rules)
- [assets/roocode/.roo/rules-code/code-rules](assets/roocode/.roo/rules-code/code-rules)
- [assets/roocode/.roo/rules-debug/debug-rules](assets/roocode/.roo/rules-debug/debug-rules)
- [assets/roocode/.roo/rules-orchestrator/orchestrator-rules](assets/roocode/.roo/rules-orchestrator/orchestrator-rules)
- [assets/roocode/.roo/rules-test/test-rules](assets/roocode/.roo/rules-test/test-rules)
- [assets/roocode/.roomodes](assets/roocode/.roomodes)
- [docs/configuration.md](docs/configuration.md)
- [llms-install.md](llms-install.md)
- [packages/tm-profiles/src/shell-utils.spec.ts](packages/tm-profiles/src/shell-utils.spec.ts)
- [packages/tm-profiles/src/shell-utils.ts](packages/tm-profiles/src/shell-utils.ts)
- [scripts/modules/task-manager/parse-prd/parse-prd-helpers.js](scripts/modules/task-manager/parse-prd/parse-prd-helpers.js)
- [scripts/modules/task-manager/scope-adjustment.js](scripts/modules/task-manager/scope-adjustment.js)
- [src/ai-providers/base-provider.js](src/ai-providers/base-provider.js)
- [src/profiles/claude.js](src/profiles/claude.js)
- [src/profiles/vscode.js](src/profiles/vscode.js)
- [src/utils/create-mcp-config.js](src/utils/create-mcp-config.js)
- [tests/integration/profiles/claude-init-functionality.test.js](tests/integration/profiles/claude-init-functionality.test.js)
- [tests/integration/profiles/vscode-init-functionality.test.js](tests/integration/profiles/vscode-init-functionality.test.js)
- [tests/unit/ai-providers/gemini-cli-structured-output.test.js](tests/unit/ai-providers/gemini-cli-structured-output.test.js)
- [tests/unit/mcp/tools/tool-registration.test.js](tests/unit/mcp/tools/tool-registration.test.js)
- [tests/unit/profiles/rule-transformer-vscode.test.js](tests/unit/profiles/rule-transformer-vscode.test.js)

</details>



This document provides comprehensive guidance for integrating Task Master with AI-powered IDEs through the Model Context Protocol (MCP) and the VS Code extension. It covers configuration, environment setup, and IDE-specific integration steps including the automated setup of rules and slash commands.

## Supported IDEs

Task Master supports integration paths for major AI-driven development environments. Integration is primarily achieved through the MCP protocol, which allows AI agents (like Cursor's Composer or Claude Code) to use Task Master's task management capabilities as native tools.

| IDE | Config File | Default Path (Unix) | Config Key |
|-----|-------------|---------------------|------------|
| **Cursor** | `.cursor/mcp.json` | `~/.cursor/mcp.json` | `mcpServers` |
| **Windsurf** | `mcp_config.json` | `~/.codeium/windsurf/mcp_config.json` | `mcpServers` |
| **VS Code** | `.vscode/mcp.json` | `<project>/.vscode/mcp.json` | `servers` |
| **Claude Code** | `.mcp.json` | Project Root | `mcpServers` |

**Sources:** [assets/AGENTS.md:86-109](), [src/profiles/claude.js:213-220](), [src/utils/create-mcp-config.js:48-65]()

## Integration Architecture

The following diagram illustrates how the Task Master MCP server bridges the gap between the Natural Language Space (IDE Agents) and the Code Entity Space (Task Data and AI Services).

```mermaid
graph TB
    subgraph "Natural Language Space (IDE)"
        Agent["AI Agent / LLM<br/>(Cursor, Claude Code, etc.)"]
        MCPClient["MCP Client SDK"]
    end

    subgraph "Task Master MCP Server"
        MCPServer["mcp-server/src/tools/index.js<br/>(FastMCP Server)"]
        ToolRegistry["tool-registry.js<br/>(Tool Definitions)"]
        
        subgraph "Core Logic (Code Entity Space)"
            TaskManager["task-manager.js"]
            AIService["ai-services-unified.js"]
            ConfigManager["config-manager.js"]
        end
    end

    subgraph "Persistence & Providers"
        TasksJSON[".taskmaster/tasks/tasks.json"]
        ConfigJSON[".taskmaster/config.json"]
        AIProviders["Anthropic / OpenAI / Perplexity"]
    end

    Agent <--> MCPClient
    MCPClient <-->|"JSON-RPC (stdio)"| MCPServer
    MCPServer --> ToolRegistry
    ToolRegistry --> TaskManager
    ToolRegistry --> AIService
    
    TaskManager <--> TasksJSON
    AIService <--> AIProviders
    ConfigManager <--> ConfigJSON
```

**Diagram: IDE to Code Entity Mapping**

**Sources:** [mcp-server/src/tools/tool-registry.js:24-28](), [src/utils/create-mcp-config.js:48-65](), [assets/AGENTS.md:123-147]()

## MCP Setup and Configuration

### Automated Setup
The `task-master init` and `task-master rules --setup` commands automate the creation of MCP configuration files. The logic in `setupMCPConfiguration` detects existing files and appends the `task-master-ai` server definition.

**Sources:** [src/utils/create-mcp-config.js:28-65](), [scripts/init.js:288-310]()

### Manual Configuration Example
To manually add Task Master to an IDE, use the following JSON structure. This uses `npx` to ensure the latest version is always used.

```json
{
  "mcpServers": {
    "task-master-ai": {
      "command": "npx",
      "args": ["-y", "task-master-ai"],
      "env": {
        "TASK_MASTER_TOOLS": "core",
        "ANTHROPIC_API_KEY": "your_key",
        "PERPLEXITY_API_KEY": "your_key"
      }
    }
  }
}
```

**Sources:** [assets/AGENTS.md:88-109](), [llms-install.md:15-33]()

### Tool Loading Tiers
The `TASK_MASTER_TOOLS` environment variable is critical for managing the context window (token usage) of the AI agent.

| Tier | Tool Count | Tokens (Approx) | Purpose |
|------|------------|-----------------|---------|
| `core` | 7 | ~5,000 | Essential daily workflow (Default) |
| `standard` | 15 | ~10,000 | Common management + core |
| `all` | 44+ | ~21,000 | Full feature set |

**Sources:** [docs/configuration.md:73-87](), [assets/AGENTS.md:111-121](), [tests/unit/mcp/tools/tool-registration.test.js:124-160]()

## IDE-Specific Integrations

### Claude Code
Task Master provides a deep integration with Claude Code via a specialized profile.

1.  **Instruction Import**: The system creates `.taskmaster/CLAUDE.md` and adds an `@import` line to the main `CLAUDE.md` to provide the agent with workflow context.
2.  **Deferred Loading**: The `enableDeferredMcpLoading` utility modifies shell configs to enable experimental on-demand tool loading, reducing initial context overhead.
3.  **Slash Commands**: While legacy commands were file-based, they are now primarily handled via the Task Master Claude Code plugin.

**Sources:** [src/profiles/claude.js:51-125](), [packages/tm-profiles/src/shell-utils.ts:109-141](), [tests/integration/profiles/claude-init-functionality.test.js:21-43]()

### Cursor and Windsurf
For these IDEs, Task Master installs `.mdc` (Markdown Context) files in the `.cursor/rules/` or `.windsurf/rules/` directory. These files inform the "Composer" or "Agent" about available tools and how to handle task transitions.

**Sources:** [src/profiles/vscode.js:1-50](), [scripts/init.js:825-850]()

## Kiro and Profile Hooks

Task Master uses a "Profile" system to manage IDE-specific logic. Each profile (e.g., `claude.js`, `vscode.js`) can implement lifecycle hooks to customize the integration.

```mermaid
graph TD
    subgraph "Profile Lifecycle Hooks"
        Add["onAddRulesProfile(targetDir, assetsDir)"]
        Remove["onRemoveRulesProfile(targetDir)"]
        Post["onPostConvertRulesProfile(rules)"]
    end

    subgraph "Actions Performed"
        Shell["modifyShellConfig()"]
        Copy["copyRecursiveSync()"]
        Transform["transformToClaudeFormat()"]
    end

    Add --> Shell
    Add --> Copy
    Post --> Transform
```

**Diagram: Profile Lifecycle Hooks**

*   **`onAddRulesProfile`**: Used by the Claude profile to set up `CLAUDE.md` imports and enable deferred loading in shell configs like `.zshrc` or `.bashrc`.
*   **`transformToClaudeFormat`**: Specifically handles the translation of standard MCP JSON to the `stdio` type required by Claude Code.

**Sources:** [src/profiles/claude.js:41-50](), [src/profiles/claude.js:213-230](), [packages/tm-profiles/src/shell-utils.ts:22-85]()

## Environment and Shell Integration

Task Master modifies user shell configurations to persist global settings like `TASK_MASTER_TOOLS` or `ENABLE_EXPERIMENTAL_MCP_CLI`.

### Shell Configuration Logic
The `getShellConfigPath` function in `packages/tm-profiles/src/shell-utils.ts` detects the active shell:
1.  **Zsh**: `~/.zshrc`
2.  **Bash**: `~/.bashrc` (Linux) or `~/.bash_profile` (macOS)
3.  **Fish**: `~/.config/fish/config.fish`
4.  **PowerShell**: Detects via `$PROFILE` or default document paths.

**Sources:** [packages/tm-profiles/src/shell-utils.ts:22-85](), [packages/tm-profiles/src/shell-utils.ts:109-141]()

### Safe Exporting
The `addShellExport` function ensures that environment variables are added without duplicates and handles shell-specific syntax (e.g., `export VAR='val'` for Bash vs `$env:VAR = "val"` for PowerShell).

**Sources:** [packages/tm-profiles/src/shell-utils.ts:109-229]()

---

# Page: Tool Loading and Optimization

# Tool Loading and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/mcp.json](.cursor/mcp.json)
- [bin/task-master.js](bin/task-master.js)
- [mcp-server/src/core/task-master-core.js](mcp-server/src/core/task-master-core.js)
- [mcp-server/src/tools/index.js](mcp-server/src/tools/index.js)
- [mcp-server/src/tools/utils.js](mcp-server/src/tools/utils.js)
- [scripts/modules/commands.js](scripts/modules/commands.js)
- [scripts/modules/task-manager.js](scripts/modules/task-manager.js)
- [scripts/modules/ui.js](scripts/modules/ui.js)

</details>



## Purpose and Scope

This document describes the Task Master MCP server's tool loading optimization system, which provides graduated control over which tools are exposed to AI IDE clients. By selectively loading tool subsets, users can reduce context window consumption by up to 70% while maintaining core functionality. This is particularly valuable for AI assistants with limited context windows (e.g., Claude Code's 200k token limit) or when working with large codebases.

The system uses a flexible registry pattern to manage 36+ tools, allowing for environment-based filtering and alias resolution to ensure compatibility across different AI clients.

---

## Tool Loading Modes Overview

The MCP server supports four distinct loading modes, each optimizing for different use cases. The mode is controlled by the `TASK_MASTER_TOOLS` environment variable in the MCP configuration.

### Mode Comparison

| Mode | Tools Loaded | Token Usage | Context Reduction | Use Case |
|------|--------------|-------------|-------------------|----------|
| `all` (default) | 36 | ~21,000 | 0% (baseline) | Complete feature set, backward compatibility |
| `standard` | 15 | ~10,000 | ~52% | Common task management workflows |
| `core` (or `lean`) | 7 | ~5,000 | ~76% | Essential daily development operations |
| `custom` | Variable | Variable | Variable | Comma-separated tool list for specific workflows |

The implementation uses `getToolsConfiguration()` to normalize the environment variable, defaulting to `core` if the variable is empty but falling back to `all` in the registration logic if parsing fails.

**Sources:** [mcp-server/src/tools/index.js:20-31](), [mcp-server/src/tools/index.js:40-63]()

---

## Tool Categories and Distribution

### Category Breakdown

The available tools are organized into functional groups within the `tool-registry.js`. The registration logic supports resolving tool names with underscores or hyphens to ensure robust matching.

```mermaid
graph TB
    subgraph "Core Tools (coreTools Array)"
        CT1["get_tasks"]
        CT2["next_task"]
        CT3["get_task"]
        CT4["set_task_status"]
        CT5["update_subtask"]
        CT6["parse_prd"]
        CT7["expand_task"]
    end
    
    subgraph "Standard Tools (standardTools Array)"
        ST1["All Core Tools"]
        ST2["initialize_project"]
        ST3["analyze_complexity"]
        ST4["expand_all"]
        ST5["add_subtask"]
        ST6["remove_task"]
        ST7["add_task"]
        ST8["complexity_report"]
    end
    
    subgraph "Advanced Tools (toolRegistry Map)"
        AT1["Tag Management<br/>(add_tag, use_tag, etc.)"]
        AT2["Dependencies<br/>(add_dependency, fix_dependencies)"]
        AT3["Research<br/>(perform_research)"]
        AT4["Scope Adjustment<br/>(scope_up, scope_down)"]
    end
```

**Diagram: Tool Categories and Functional Organization**

### Tool Set Definitions

**Core Tools (7 tools):**
Defined in the `coreTools` array, these represent the minimum viable set for task execution and status tracking.
- `get_tasks` - List tasks with optional filtering.
- `next_task` - Determine next actionable task.
- `get_task` - Show detailed task information.
- `set_task_status` - Update task completion status.
- `update_subtask` - Modify subtask content.
- `parse_prd` - Generate tasks from requirements.
- `expand_task` - Break tasks into subtasks.

**Standard Tools (15 tools):**
Defined in the `standardTools` array, adding project lifecycle and analysis capabilities.
- Includes all **Core Tools**.
- `initialize_project` - Project setup.
- `analyze_complexity` - Complexity analysis.
- `expand_all` - Batch task expansion.
- `add_subtask` - Manual subtask creation.
- `remove_task` - Task deletion.
- `add_task` - Manual task creation.
- `complexity_report` - View complexity scores.

**Sources:** [mcp-server/src/tools/tool-registry.js:1-100](), [mcp-server/src/tools/index.js:55-63]()

---

## Tool Loading Decision Flow

The following diagram illustrates how the `registerTaskMasterTools` function processes the `toolMode` and interacts with the registry:

```mermaid
graph TB
    Start["registerTaskMasterTools(server, toolMode)"]
    ModeCheck{"Switch toolMode"}
    
    All["'all'"] --> LoadAll["toolsToRegister = Object.keys(toolRegistry)"]
    Core["'core' / 'lean'"] --> LoadCore["toolsToRegister = coreTools"]
    Std["'standard'"] --> LoadStd["toolsToRegister = standardTools"]
    Custom["Custom String"] --> ParseCustom["Split by ',' and trim"]
    
    ParseCustom --> Resolve["Resolve Names<br/>(Hyphen/Underscore normalization)"]
    Resolve --> ValidCheck["Filter valid tools in toolRegistry"]
    
    LoadAll --> Iter["Iterate toolsToRegister"]
    LoadCore --> Iter
    LoadStd --> Iter
    ValidCheck --> Iter
    
    Iter --> GetReg["getToolRegistration(toolName)"]
    GetReg --> ExecReg["registerFunction(server)"]
    ExecReg --> Success["Add to registeredTools array"]
    
    Success --> Done["Return {registeredTools, failedTools}"]
```

**Diagram: Tool Loading Decision Flow with Environment Variable Control**

The registration logic includes an `aliasMap` (e.g., mapping `response_language` to `response-language`) and normalization logic that attempts to match tool names by replacing underscores with hyphens and vice versa to handle varied LLM calling conventions.

**Sources:** [mcp-server/src/tools/index.js:40-146](), [mcp-server/src/tools/index.js:152-172]()

---

## Configuration Methods

### Method 1: MCP Configuration File

Add the `TASK_MASTER_TOOLS` variable to the `env` section of your MCP configuration.

**Cursor / Windsurf (`.cursor/mcp.json`):**

```json
{
  "mcpServers": {
    "task-master-ai": {
      "command": "node",
      "args": ["./dist/mcp-server.js"],
      "env": {
        "TASK_MASTER_TOOLS": "standard",
        "ANTHROPIC_API_KEY": "..."
      }
    }
  }
}
```

**Sources:** [.cursor/mcp.json:1-21]()

### Method 2: Custom Tool Selection

Specify a comma-separated list of exact tool names. The server handles resolution automatically.

```json
{
  "env": {
    "TASK_MASTER_TOOLS": "get_tasks,next_task,add_tag,use_tag"
  }
}
```

The logic in `registerTaskMasterTools` will normalize `get_tasks` to match the internal registry key if necessary.

**Sources:** [mcp-server/src/tools/index.js:101-118]()

---

## Tool Registration Architecture

The following diagram maps the tool loading system to code entities within the `mcp-server` and `scripts` modules:

```mermaid
graph TB
    subgraph "MCP Entry"
        MS["mcp-server/src/tools/index.js"]
        RTMT["registerTaskMasterTools()"]
    end
    
    subgraph "Registry Space"
        TR["mcp-server/src/tools/tool-registry.js"]
        GTR["getToolRegistration()"]
        RegistryMap["toolRegistry (Map-like Object)"]
    end
    
    subgraph "Implementation Space"
        TMC["mcp-server/src/core/task-master-core.js"]
        DF["direct-functions/"]
        TM["scripts/modules/task-manager.js"]
    end
    
    RTMT -- "Queries" --> GTR
    GTR -- "Looks up" --> RegistryMap
    RegistryMap -- "References" --> TMC
    TMC -- "Exports" --> DF
    DF -- "Wraps" --> TM
```

**Diagram: Tool Registration Architecture from Registry to Core Logic**

### Implementation Details

1.  **Tool Registry**: The `tool-registry.js` acts as the central authority, containing the `toolRegistry` object where keys are tool names and values are registration functions.
2.  **Direct Functions**: To ensure the MCP server remains performant and decoupled from CLI UI logic, it utilizes "Direct Functions" located in `mcp-server/src/core/direct-functions/`. These functions bypass interactive CLI prompts.
3.  **Task Master Core**: The `task-master-core.js` file aggregates these direct functions into a single export point, which is then consumed by the tool definitions.
4.  **CLI Bridge**: The direct functions eventually call into the same logic used by the CLI, found in `scripts/modules/task-manager.js`, ensuring consistent behavior across all interfaces.

**Sources:** [mcp-server/src/tools/tool-registry.js:1-50](), [mcp-server/src/core/task-master-core.js:7-80](), [mcp-server/src/tools/index.js:152-160]()

---

## Tool Implementation Mapping

The following table maps common MCP tools to their underlying implementation paths:

| Tool Name | Direct Function Entity | CLI Module Source |
|-----------|------------------------|-------------------|
| `get_tasks` | `listTasksDirect` | `task-manager/list-tasks.js` |
| `next_task` | `nextTaskDirect` | `task-manager/find-next-task.js` |
| `parse_prd` | `parsePRDDirect` | `task-manager/parse-prd/index.js` |
| `expand_task` | `expandTaskDirect` | `task-manager/expand-task.js` |
| `set_task_status` | `setTaskStatusDirect` | `task-manager/set-task-status.js` |
| `analyze_complexity` | `analyzeTaskComplexityDirect` | `task-manager/analyze-task-complexity.js` |
| `add_tag` | `addTagDirect` | `task-manager/tag-management.js` |

**Sources:** [mcp-server/src/core/task-master-core.js:46-80](), [scripts/modules/task-manager.js:6-32]()

---

## Optimization Utilities

### Project Root Resolution
The MCP server optimizes tool execution by caching and resolving the project root using `getProjectRoot`. It checks for:
1.  `TASK_MASTER_PROJECT_ROOT` environment variable.
2.  Explicitly provided arguments.
3.  `lastFoundProjectRoot` (cached).
4.  Project markers (e.g., `.taskmaster` directory).

### Tag Information
To minimize unnecessary file reads during tool execution, `getTagInfo` provides the current tag and a list of available tags by parsing `tasks.json` only when needed, supporting the new tagged task format.

**Sources:** [mcp-server/src/tools/utils.js:107-167](), [mcp-server/src/tools/utils.js:49-99]()

---

# Page: VS Code Extension

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [apps/cli/CHANGELOG.md](apps/cli/CHANGELOG.md)
- [apps/docs/CHANGELOG.md](apps/docs/CHANGELOG.md)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/extension/CHANGELOG.md](apps/extension/CHANGELOG.md)
- [apps/extension/package.json](apps/extension/package.json)
- [apps/extension/src/components/TaskDetails/TaskMetadataSidebar.tsx](apps/extension/src/components/TaskDetails/TaskMetadataSidebar.tsx)
- [apps/extension/src/components/TaskDetailsView.tsx](apps/extension/src/components/TaskDetailsView.tsx)
- [apps/extension/src/services/webview-manager.ts](apps/extension/src/services/webview-manager.ts)
- [apps/mcp/CHANGELOG.md](apps/mcp/CHANGELOG.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/ai-sdk-provider-grok-cli/CHANGELOG.md](packages/ai-sdk-provider-grok-cli/CHANGELOG.md)
- [packages/build-config/CHANGELOG.md](packages/build-config/CHANGELOG.md)
- [packages/claude-code-plugin/CHANGELOG.md](packages/claude-code-plugin/CHANGELOG.md)
- [packages/claude-code-plugin/package.json](packages/claude-code-plugin/package.json)
- [packages/tm-core/CHANGELOG.md](packages/tm-core/CHANGELOG.md)

</details>



The TaskMaster VS Code Extension provides a visual Kanban board interface for managing TaskMaster tasks directly within VS Code. It communicates with the TaskMaster MCP server to provide real-time task visualization, drag-and-drop status updates, tag switching, and integration with Claude Code for AI-assisted task execution.

For information about the MCP server that powers this extension, see [MCP Server](#5). For details about command-line task management, see [CLI Reference](#4).

---

## Architecture Overview

The extension follows a three-layer architecture: the VS Code extension host, a React-based webview, and an MCP client that communicates with the TaskMaster MCP server.

### Extension Components

```mermaid
graph TB
    subgraph "VS Code Extension Host"
        ExtHost["Extension<br/>dist/extension.js"]
        MCPClient["MCP Client<br/>@modelcontextprotocol/sdk"]
        Config["Configuration Manager"]
        Commands["Command Handlers<br/>tm.showKanbanBoard<br/>tm.checkConnection<br/>tm.reconnect<br/>tm.openSettings"]
    end
    
    subgraph "Webview UI (React)"
        WebviewPanel["Webview Panel"]
        KanbanBoard["Kanban Board Component"]
        TaskCards["Task Card Components"]
        DnDKit["@dnd-kit/core<br/>Drag & Drop"]
        RadixUI["Radix UI Components"]
        ReactQuery["@tanstack/react-query<br/>Data Fetching"]
    end
    
    subgraph "MCP Server Process"
        MCPServer["MCP Server<br/>task-master-ai binary"]
        TaskStorage["Task Storage<br/>FileStorage or ApiStorage"]
    end
    
    subgraph "Task Data"
        TasksJSON["tasks.json"]
        SupabaseAPI["Supabase API"]
    end
    
    ExtHost --> Config
    ExtHost --> Commands
    ExtHost --> MCPClient
    ExtHost --> WebviewPanel
    
    WebviewPanel --> KanbanBoard
    KanbanBoard --> TaskCards
    KanbanBoard --> DnDKit
    KanbanBoard --> RadixUI
    KanbanBoard --> ReactQuery
    
    MCPClient -->|stdio/http| MCPServer
    
    MCPServer --> TaskStorage
    TaskStorage -->|Solo Mode| TasksJSON
    TaskStorage -->|Team Mode| SupabaseAPI
    
    WebviewPanel <-->|postMessage| ExtHost
    ReactQuery -->|via postMessage| MCPClient
```

**Sources:** [apps/extension/package.json:1-284]()

---

## Activation and Entry Points

The extension activates automatically when VS Code starts or when a workspace containing a `.taskmaster/` directory is opened.

### Activation Events

| Event | Description |
|-------|-------------|
| `onStartupFinished` | Activates after VS Code startup completes |
| `workspaceContains:.taskmaster/**` | Activates when workspace has TaskMaster configuration |

The extension's main entry point is `dist/extension.js`, which is built from TypeScript source files using esbuild.

**Sources:** [apps/extension/package.json:13-14]()

---

## MCP Client Connection

The extension uses the `@modelcontextprotocol/sdk` to establish a connection with the TaskMaster MCP server. The connection can be configured to use either a bundled server or a remote/custom server installation.

### Connection Configuration

```mermaid
graph TB
    ExtensionHost["Extension Host"]
    
    subgraph "Configuration (settings.json)"
        Command["taskmaster.mcp.command<br/>default: 'node'"]
        Args["taskmaster.mcp.args<br/>default: []"]
        CWD["taskmaster.mcp.cwd<br/>workspace root"]
        Env["taskmaster.mcp.env<br/>environment variables"]
    end
    
    subgraph "Connection Parameters"
        Timeout["taskmaster.mcp.timeout<br/>default: 30000ms"]
        MaxReconnect["taskmaster.mcp.maxReconnectAttempts<br/>default: 5"]
        Backoff["taskmaster.mcp.reconnectBackoffMs<br/>default: 1000ms"]
        MaxBackoff["taskmaster.mcp.maxBackoffMs<br/>default: 30000ms"]
        HealthCheck["taskmaster.mcp.healthCheckIntervalMs<br/>default: 15000ms"]
        RequestTimeout["taskmaster.mcp.requestTimeoutMs<br/>default: 300000ms"]
    end
    
    MCPClient["MCP Client<br/>StdioClientTransport"]
    MCPServer["MCP Server Process<br/>task-master-ai or custom"]
    
    Command --> MCPClient
    Args --> MCPClient
    CWD --> MCPClient
    Env --> MCPClient
    
    Timeout --> MCPClient
    MaxReconnect --> MCPClient
    Backoff --> MCPClient
    MaxBackoff --> MCPClient
    HealthCheck --> MCPClient
    RequestTimeout --> MCPClient
    
    ExtensionHost --> MCPClient
    MCPClient -->|stdio| MCPServer
```

### Connection Modes

**Bundled Server (Default):**
- `taskmaster.mcp.command`: `"node"`
- `taskmaster.mcp.args`: `[]` (uses bundled `dist/mcp-server.js`)

**Remote/NPX Server:**
- `taskmaster.mcp.command`: `"npx"`
- `taskmaster.mcp.args`: `["task-master-ai"]`

**Custom Installation:**
- `taskmaster.mcp.command`: `"node"`
- `taskmaster.mcp.args`: `["/path/to/custom/mcp-server.js"]`

**Sources:** [apps/extension/package.json:65-127]()

---

## Webview UI Architecture

The extension uses a VS Code webview to render an interactive React-based Kanban board. The webview communicates with the extension host via the `postMessage` API.

### UI Component Stack

```mermaid
graph TB
    subgraph "React Application"
        App["App Component"]
        QueryProvider["QueryClientProvider<br/>@tanstack/react-query"]
        KanbanView["Kanban Board View"]
        
        subgraph "Board Components"
            TagSelector["Tag Selector"]
            StatusColumns["Status Columns<br/>pending, in-progress<br/>blocked, done"]
            TaskCard["Task Card Component"]
        end
        
        subgraph "Task Details"
            TaskPanel["Task Details Panel"]
            SubtasksList["Subtasks List"]
            ComplexityBadge["Complexity Badge"]
            DependencyGraph["Dependency Indicators"]
            MetadataSidebar["TaskMetadataSidebar"]
        end
        
        subgraph "Drag & Drop"
            DndContext["DndContext<br/>@dnd-kit/core"]
            Draggable["Draggable Task Cards"]
            Droppable["Droppable Status Columns"]
        end
    end
    
    subgraph "UI Components"
        RadixDropdown["Radix Dropdown Menu"]
        RadixCollapsible["Radix Collapsible"]
        RadixScrollArea["Radix Scroll Area"]
        RadixLabel["Radix Label"]
        RadixSeparator["Radix Separator"]
    end
    
    subgraph "Styling"
        TailwindCSS["Tailwind CSS<br/>dist/index.css"]
        CVA["class-variance-authority"]
        CLSX["clsx & tailwind-merge"]
    end
    
    App --> QueryProvider
    QueryProvider --> KanbanView
    KanbanView --> TagSelector
    KanbanView --> StatusColumns
    StatusColumns --> TaskCard
    TaskCard --> TaskPanel
    TaskPanel --> SubtasksList
    TaskPanel --> ComplexityBadge
    TaskPanel --> DependencyGraph
    TaskPanel --> MetadataSidebar
    
    KanbanView --> DndContext
    DndContext --> Draggable
    DndContext --> Droppable
    
    TaskCard --> RadixDropdown
    TaskPanel --> RadixCollapsible
    KanbanView --> RadixScrollArea
    TaskCard --> RadixLabel
    TaskPanel --> RadixSeparator
    
    App --> TailwindCSS
    TaskCard --> CVA
    TaskCard --> CLSX
```

**Sources:** [apps/extension/package.json:242-275](), [apps/extension/src/components/TaskDetails/TaskMetadataSidebar.tsx:1-50]()

---

## Configuration Settings

The extension exposes comprehensive configuration settings organized into four categories: MCP connection, UI preferences, performance tuning, and debugging.

### Configuration Schema

| Category | Setting | Type | Default | Description |
|----------|---------|------|---------|-------------|
| **MCP Connection** | `taskmaster.mcp.command` | string | `"node"` | Command to execute MCP server |
| | `taskmaster.mcp.args` | array | `[]` | Arguments for MCP server |
| | `taskmaster.mcp.cwd` | string | workspace root | Working directory for server |
| | `taskmaster.mcp.env` | object | `{}` | Environment variables |
| | `taskmaster.mcp.timeout` | number | `30000` | Connection timeout (ms) |
| | `taskmaster.mcp.maxReconnectAttempts` | number | `5` | Max reconnection attempts |
| | `taskmaster.mcp.reconnectBackoffMs` | number | `1000` | Initial backoff delay (ms) |
| | `taskmaster.mcp.maxBackoffMs` | number | `30000` | Max backoff delay (ms) |
| | `taskmaster.mcp.healthCheckIntervalMs` | number | `15000` | Health check interval (ms) |
| | `taskmaster.mcp.requestTimeoutMs` | number | `300000` | Request timeout (5 min) |
| **UI Settings** | `taskmaster.ui.autoRefresh` | boolean | `true` | Auto-refresh tasks |
| | `taskmaster.ui.refreshIntervalMs` | number | `10000` | Refresh interval (ms) |
| | `taskmaster.ui.theme` | enum | `"auto"` | Theme: auto/light/dark |
| | `taskmaster.ui.showCompletedTasks` | boolean | `true` | Show completed tasks |
| | `taskmaster.ui.taskDisplayLimit` | number | `100` | Max tasks to display |
| | `taskmaster.ui.showPriority` | boolean | `true` | Show priority indicators |
| | `taskmaster.ui.showTaskIds` | boolean | `true` | Show task IDs |
| **Performance** | `taskmaster.performance.maxConcurrentRequests` | number | `5` | Max concurrent MCP requests |
| | `taskmaster.performance.requestTimeoutMs` | number | `30000` | Request timeout (ms) |
| | `taskmaster.performance.cacheTasksMs` | number | `5000` | Task cache duration (ms) |
| | `taskmaster.performance.lazyLoadThreshold` | number | `50` | Lazy loading threshold |
| **Debug** | `taskmaster.debug.enableLogging` | boolean | `true` | Enable debug logging |
| | `taskmaster.debug.logLevel` | enum | `"info"` | Log level: error/warn/info/debug |
| | `taskmaster.debug.enableConnectionMetrics` | boolean | `true` | Enable connection metrics |
| | `taskmaster.debug.saveEventLogs` | boolean | `false` | Save event logs to files |
| | `taskmaster.debug.maxEventLogSize` | number | `1000` | Max events in memory |

For details on optimizing these values, see [Extension Configuration](#6.2).

**Sources:** [apps/extension/package.json:62-224]()

---

## Commands and Views

The extension contributes commands to the VS Code command palette and a custom view to the activity bar.

### Activity Bar View

```mermaid
graph LR
    ActivityBar["VS Code Activity Bar"]
    TMContainer["TaskMaster Container<br/>id: taskmaster"]
    WelcomeView["Welcome View<br/>id: taskmaster.welcome<br/>type: webview"]
    
    ActivityBar --> TMContainer
    TMContainer --> WelcomeView
    
    ShowBoardBtn["Show Board Button<br/>$(checklist) icon"]
    
    WelcomeView --> ShowBoardBtn
```

The extension adds a TaskMaster icon to the VS Code activity bar. Clicking it opens the `taskmaster.welcome` webview, which displays the Kanban board.

**Sources:** [apps/extension/package.json:16-32]()

### Available Commands

| Command ID | Title | Description |
|------------|-------|-------------|
| `tm.showKanbanBoard` | TaskMaster: Show Board | Opens the Kanban board view |
| `tm.checkConnection` | TaskMaster: Check Connection | Verifies MCP server connection |
| `tm.reconnect` | TaskMaster: Reconnect | Manually reconnects to MCP server |
| `tm.openSettings` | TaskMaster: Open Settings | Opens TaskMaster settings |

**Sources:** [apps/extension/package.json:34-51]()

---

## Task Operations

The extension communicates with the MCP server to perform task operations. All operations flow through the MCP client and are handled by the server's MCP tools.

### Core Task Operations

- **Fetching Tasks:** Uses `get_tasks` to retrieve tasks for the current tag.
- **Updating Status:** Uses `update_task` with the `status` parameter, triggered by drag-and-drop.
- **Metadata Management:** Tasks now support a `metadata` field for storing custom JSON data (e.g., GitHub issue IDs), which is preserved during AI operations.
- **Subtask Management:** Detailed view allows updating subtasks via `update_subtask`.

For a full list of UI capabilities, see [Extension Features](#6.1).

**Sources:** [CHANGELOG.md:24-38](), [apps/extension/src/components/TaskDetailsView.tsx:1-100]()

---

## Claude Code Integration

The extension provides a "Start Task" button that integrates with Claude Code for AI-assisted task implementation.

### Start Task Flow

```mermaid
sequenceDiagram
    participant User
    participant TaskPanel as Task Detail Panel
    participant ExtHost as Extension Host
    participant Terminal as VS Code Terminal
    participant ClaudeCode as Claude Code CLI
    
    User->>TaskPanel: Click "Start Task" button
    TaskPanel->>ExtHost: Send startTask message
    ExtHost->>ExtHost: Create terminal
    ExtHost->>Terminal: terminal.show()
    ExtHost->>Terminal: terminal.sendText(claude -p ...)
    Terminal->>ClaudeCode: Execute claude -p [task details]
    ClaudeCode->>ClaudeCode: Load task context
    ClaudeCode->>ClaudeCode: Start interactive session
    ClaudeCode-->>User: Ready to implement task
```

**Features:**
- Seamless transition from viewing tasks to implementation.
- Automatically opens a VS Code terminal and executes `claude -p` with task context.
- Includes a "Start Build" button in the task properties panel for triggering project builds.

**Sources:** [apps/extension/CHANGELOG.md:77-82]()

---

## Performance Optimizations

The extension implements several performance optimizations for handling large task lists.

| Feature | Configuration | Description |
|---------|---------------|-------------|
| **Request Concurrency** | `taskmaster.performance.maxConcurrentRequests` | Limits simultaneous MCP requests (default: 5) |
| **Task Caching** | `taskmaster.performance.cacheTasksMs` | Cache task data to reduce server calls (default: 5s) |
| **Lazy Loading** | `taskmaster.performance.lazyLoadThreshold` | Enables virtualization above threshold (default: 50 tasks) |

**Sources:** [apps/extension/package.json:168-195]()

---

## Build System

The extension uses `esbuild` for bundling JavaScript and Tailwind CSS for styling.

| Script | Command | Description |
|--------|---------|-------------|
| `build` | `npm run build:js && npm run build:css` | Full production build |
| `watch` | `npm run watch:js & npm run watch:css` | Watch mode for development |
| `typecheck` | `tsc --noEmit` | Type checking without emit |

**Sources:** [apps/extension/package.json:227-240]()

---

# Page: Extension Features

# Extension Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [apps/cli/CHANGELOG.md](apps/cli/CHANGELOG.md)
- [apps/docs/CHANGELOG.md](apps/docs/CHANGELOG.md)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/extension/CHANGELOG.md](apps/extension/CHANGELOG.md)
- [apps/extension/package.json](apps/extension/package.json)
- [apps/extension/src/components/TaskDetails/TaskMetadataSidebar.tsx](apps/extension/src/components/TaskDetails/TaskMetadataSidebar.tsx)
- [apps/extension/src/components/TaskDetailsView.tsx](apps/extension/src/components/TaskDetailsView.tsx)
- [apps/extension/src/services/webview-manager.ts](apps/extension/src/services/webview-manager.ts)
- [apps/mcp/CHANGELOG.md](apps/mcp/CHANGELOG.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/ai-sdk-provider-grok-cli/CHANGELOG.md](packages/ai-sdk-provider-grok-cli/CHANGELOG.md)
- [packages/build-config/CHANGELOG.md](packages/build-config/CHANGELOG.md)
- [packages/claude-code-plugin/CHANGELOG.md](packages/claude-code-plugin/CHANGELOG.md)
- [packages/claude-code-plugin/package.json](packages/claude-code-plugin/package.json)
- [packages/tm-core/CHANGELOG.md](packages/tm-core/CHANGELOG.md)

</details>



This document describes the feature set of the Task Master VS Code extension, including the Kanban board interface, MCP server integration, task interaction capabilities, and Claude Code workflow buttons. For configuration options and settings, see [Extension Configuration](6.2). For details about the underlying MCP server that powers these features, see [MCP Server](5).

---

## Overview

The Task Master VS Code extension provides a visual Kanban board interface for managing tasks directly within VS Code. It communicates with the Task Master MCP server to perform all task operations, offering a graphical alternative to the CLI while leveraging the same core functionality.

**Architecture Summary**

```mermaid
graph TB
    subgraph "VS_Code_Extension"
        ExtensionHost["Extension Host<br/>(extension.ts)"]
        WebviewPanel["Webview Panel<br/>(Kanban UI)"]
        WebviewManager["WebviewManager<br/>(webview-manager.ts)"]
        MCPClient["@modelcontextprotocol/sdk<br/>StdioClientTransport"]
    end
    
    subgraph "MCP_Server_Process"
        MCPServer["task-master-mcp<br/>(bundled or npx)"]
        MCPTools["36 MCP Tools"]
    end
    
    subgraph "Task_Storage"
        LocalTasks[".taskmaster/tasks.json"]
        SupabaseAPI["Supabase API"]
    end
    
    ExtensionHost --> WebviewManager
    WebviewManager --> WebviewPanel
    ExtensionHost --> MCPClient
    MCPClient --> MCPServer
    MCPServer --> MCPTools
    MCPTools --> LocalTasks
    MCPTools --> SupabaseAPI
    
    WebviewPanel -.messages.-> ExtensionHost
```

**Sources**: [apps/extension/package.json:1-226](), [apps/extension/src/services/webview-manager.ts:1-50]()

---

## Kanban Board Interface

The primary feature is a visual Kanban board that displays tasks organized by status columns.

### Board Layout

The board consists of four status columns:

| Column | Status Value | Description |
|--------|-------------|-------------|
| **Backlog** | `backlog` | Tasks not yet started |
| **In Progress** | `in-progress` | Currently active tasks |
| **Review** | `review` | Tasks awaiting review |
| **Done** | `done` | Completed tasks |

**Task Card Display**

Each task card shows:
- Task ID (configurable via `taskmaster.ui.showTaskIds`) [apps/extension/package.json:163-167]()
- Task title
- Complexity score badge (if available, configurable via `taskmaster.ui.showPriority`) [apps/extension/package.json:158-162]()
- Subtask count indicator
- Dependency indicators

### Drag and Drop Status Updates

Tasks can be dragged between columns to update their status. When a task is dropped in a new column, the extension calls the `set_task_status` MCP tool to persist the change.

**Status Update Flow**

```mermaid
sequenceDiagram
    participant UI as "Kanban UI"
    participant Ext as "Extension Host"
    participant MCP as "MCP Server"
    participant Storage as "Task Storage"
    
    UI->>Ext: onDragEnd(taskId, newStatus)
    Ext->>MCP: call_tool("set_task_status", {id, status})
    MCP->>Storage: updateTaskStatus(id, status)
    Storage-->>MCP: updated task
    MCP-->>Ext: tool result
    Ext->>UI: postMessage("taskUpdated")
    UI->>UI: refreshBoard()
```

**Sources**: [apps/extension/CHANGELOG.md:189-193]()

---

## Task Detail View

Clicking a task card opens a detail panel (`TaskDetailsView.tsx`) showing comprehensive task information and management tools.

### Task Properties and Metadata

The detail view renders:

**Basic Information**
- Task ID and title
- Current status
- Complexity score (if analyzed)
- Creation and update timestamps

**Subtasks**
- Expandable subtask list with individual status indicators
- Subtask titles and IDs
- Completion progress bar

**Custom Metadata**
The extension now includes a `TaskMetadataSidebar.tsx` component to manage user-defined custom data.
- **AI-Safe Storage**: Metadata is preserved through AI operations because AI schemas exclude this field [CHANGELOG.md:24-38]().
- **Fields**: External IDs (GitHub, Jira), Sprint info, or Story points [CHANGELOG.md:41-51]().
- **Updates**: Use `update_task` with the `metadata` parameter (requires `TASK_MASTER_ALLOW_METADATA_UPDATES=true` in MCP env) [CHANGELOG.md:53-61]().

**Sources**: [apps/extension/src/components/TaskDetailsView.tsx:1-100](), [apps/extension/src/components/TaskDetails/TaskMetadataSidebar.tsx:1-50](), [CHANGELOG.md:24-61]()

---

## Workflow Integration Buttons

The extension provides dedicated buttons to bridge the gap between task management and development execution.

### Start Task Button (Claude Code)

The "Start Task" button enables seamless transition to implementation using Claude Code [apps/extension/CHANGELOG.md:77-79]().

1. **Terminal Launch**: Opens a new VS Code terminal.
2. **Command Construction**: Executes `claude <task-description>`.
3. **Context Injection**: Passes task title, description, and subtasks to the Claude Code agent.

### Start Build Button

The "Start Build" button provides quick access to project build pipelines [apps/extension/CHANGELOG.md:81]().

1. **Detection**: Scans `package.json` for build scripts or `Makefile` targets.
2. **Execution**: Runs the detected command in the integrated terminal.

**Workflow Integration Diagram**

```mermaid
graph LR
    ViewTask["View task in TaskDetailsView"]
    ClickStart["Click Start Task"]
    ClickBuild["Click Start Build"]
    OpenTerminal["Open integrated terminal"]
    LaunchClaude["Execute 'claude <context>'"]
    LaunchBuild["Execute 'npm run build'"]
    
    ViewTask --> ClickStart
    ViewTask --> ClickBuild
    ClickStart --> OpenTerminal
    ClickBuild --> OpenTerminal
    OpenTerminal --> LaunchClaude
    OpenTerminal --> LaunchBuild
```

**Sources**: [apps/extension/CHANGELOG.md:77-82](), [CHANGELOG.md:7-19]()

---

## Connection Management

The extension manages its connection to the MCP server with robust error handling and recovery.

### Server Configuration

The extension can connect to the MCP server in two modes [apps/extension/package.json:65-85]():

**Bundled Mode** (Default)
- Uses bundled `task-master-mcp` binary.
- Configured via: `taskmaster.mcp.command: "node"`.

**NPM Mode**
- Uses globally or locally installed `task-master-ai` package.
- Configured via: `taskmaster.mcp.command: "npx"`, `taskmaster.mcp.args: ["task-master-ai"]`.

### Reconnection and Health

The extension implements exponential backoff for reconnection attempts and periodic health checks [apps/extension/package.json:93-119]().

| Setting | Default | Purpose |
|-------|-------------|--------------|
| `maxReconnectAttempts` | `5` | Max retries before error |
| `healthCheckIntervalMs` | `15000` | Heartbeat frequency |
| `requestTimeoutMs` | `300000` | MCP request timeout (5 mins) |

**Sources**: [apps/extension/package.json:65-127]()

---

## Extension Commands

The extension registers several VS Code commands accessible via the command palette (`Ctrl+Shift+P`).

| Command | ID | Description |
|---------|-------|-------------|
| **Show Board** | `tm.showKanbanBoard` | Opens the Kanban board view |
| **Check Connection** | `tm.checkConnection` | Tests MCP server connectivity |
| **Reconnect** | `tm.reconnect` | Forces reconnection attempt |
| **Open Settings** | `tm.openSettings` | Opens extension settings |

**Sources**: [apps/extension/package.json:34-51]()

---

## Real-Time Synchronization

The extension supports real-time task synchronization for both local and team modes.

### Local Mode (File-Based)
- Watches `.taskmaster/tasks.json` for changes.
- Uses `modifyJson` and `withFileLock` patterns to prevent race conditions during concurrent writes (e.g., when both CLI and Extension write simultaneously) [CHANGELOG.md:87-99]().

### Team Mode (Supabase Realtime)
- Subscribes to Supabase Realtime channels for instant updates from other team members [apps/extension/CHANGELOG.md:94-100]().

**Sources**: [CHANGELOG.md:87-99](), [apps/extension/package.json:128-138]()

---

# Page: Extension Configuration

# Extension Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/mcp.json](.cursor/mcp.json)
- [.cursor/rules/test_workflow.mdc](.cursor/rules/test_workflow.mdc)
- [.taskmaster/config.json](.taskmaster/config.json)
- [.taskmaster/docs/research/2025-08-01_do-we-need-to-add-new-commands-or-can-we-just-weap.md](.taskmaster/docs/research/2025-08-01_do-we-need-to-add-new-commands-or-can-we-just-weap.md)
- [.taskmaster/reports/task-complexity-report.json](.taskmaster/reports/task-complexity-report.json)
- [.taskmaster/state.json](.taskmaster/state.json)
- [apps/extension/src/components/TaskDetails/AIActionsSection.tsx](apps/extension/src/components/TaskDetails/AIActionsSection.tsx)
- [apps/extension/src/webview/hooks/useTaskQueries.ts](apps/extension/src/webview/hooks/useTaskQueries.ts)
- [mcp-server/src/tools/utils.js](mcp-server/src/tools/utils.js)
- [tests/unit/config-manager.test.js](tests/unit/config-manager.test.js)
- [tests/unit/scripts/modules/task-manager/scope-adjustment.test.js](tests/unit/scripts/modules/task-manager/scope-adjustment.test.js)

</details>



This page documents the configuration settings for the TaskMaster VS Code extension. It covers all `taskmaster.*` configuration properties that control MCP server connection, UI behavior, performance tuning, and debugging capabilities.

For information about the extension's features and UI, see [Extension Features](#6.1). For MCP server configuration (`mcp.json`), see [.cursor/mcp.json:1-21]().

---

## Configuration Overview

The TaskMaster extension is configured entirely through VS Code's settings system under the `taskmaster.*` namespace. All settings can be modified through the VS Code Settings UI or directly in `settings.json`. The extension's configuration is organized into five categories:

| Category | Prefix | Purpose |
|----------|--------|---------|
| **MCP Connection** | `taskmaster.mcp.*` | Controls how the extension connects to and communicates with the MCP server |
| **UI Preferences** | `taskmaster.ui.*` | Configures the visual appearance and behavior of the Kanban board |
| **Performance** | `taskmaster.performance.*` | Tunes request handling, caching, and resource usage |
| **Debug** | `taskmaster.debug.*` | Enables diagnostic logging and metrics collection |

**Sources:** [apps/extension/package.json:62-225]()

---

## Configuration Architecture

The extension uses VS Code's native configuration system to manage settings, with all properties defined in the `contributes.configuration` section of the extension manifest:

Title: Extension Configuration Data Flow
```mermaid
graph TB
    subgraph "VS Code Settings System"
        USER_SETTINGS["User Settings<br/>settings.json"]
        WORKSPACE_SETTINGS["Workspace Settings<br/>.vscode/settings.json"]
    end
    
    subgraph "Extension Configuration Schema"
        MANIFEST["package.json<br/>contributes.configuration"]
        PROPERTIES["taskmaster.mcp.*<br/>taskmaster.ui.*<br/>taskmaster.performance.*<br/>taskmaster.debug.*"]
    end
    
    subgraph "Extension Runtime"
        CONFIG_SERVICE["vscode.workspace.getConfiguration('taskmaster')"]
        MCP_MANAGER["MCPConnectionManager"]
        WEBVIEW["KanbanBoardWebview"]
        LOGGER["Logger"]
    end
    
    USER_SETTINGS -->|Lowest priority| CONFIG_SERVICE
    WORKSPACE_SETTINGS -->|Medium priority| CONFIG_SERVICE
    
    MANIFEST -->|Defines schema & defaults| PROPERTIES
    PROPERTIES -->|Validates| CONFIG_SERVICE
    
    CONFIG_SERVICE -->|mcp.* settings| MCP_MANAGER
    CONFIG_SERVICE -->|ui.* settings| WEBVIEW
    CONFIG_SERVICE -->|debug.* settings| LOGGER
```

VS Code's configuration system follows a precedence hierarchy where workspace settings override user settings. The extension reads all settings through `vscode.workspace.getConfiguration('taskmaster')` and applies defaults defined in the manifest.

**Sources:** [apps/extension/package.json:62-225]()

---

## MCP Server Connection Configuration

These settings control how the extension spawns and communicates with the TaskMaster MCP server process.

### Connection Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `taskmaster.mcp.command` | string | `"node"` | Command to execute for the MCP server |
| `taskmaster.mcp.args` | array | `["./dist/mcp-server.js"]` | Arguments passed to the MCP server command |
| `taskmaster.mcp.cwd` | string | _(workspace root)_ | Working directory for the MCP server process |
| `taskmaster.mcp.env` | object | `{}` | Environment variables for the MCP server (e.g., API keys) |

**Bundled Server Example (Default):**
```json
{
  "taskmaster.mcp.command": "node",
  "taskmaster.mcp.args": ["./dist/mcp-server.js"]
}
```

**Custom Environment Variables (API Keys):**
The MCP server requires various API keys to function, typically configured in the `env` block.
```json
{
  "taskmaster.mcp.env": {
    "ANTHROPIC_API_KEY": "sk-...",
    "OPENAI_API_KEY": "sk-...",
    "PERPLEXITY_API_KEY": "pplx-..."
  }
}
```

**Sources:** [.cursor/mcp.json:1-21](), [apps/extension/package.json:65-85]()

---

### Connection Resilience

The extension implements automatic reconnection with exponential backoff when the MCP server connection is lost:

| Setting | Type | Default | Range | Description |
|---------|------|---------|-------|-------------|
| `taskmaster.mcp.timeout` | number | `30000` | 1000-300000 | Initial connection timeout (ms) |
| `taskmaster.mcp.maxReconnectAttempts` | number | `5` | 1-20 | Maximum reconnection attempts |
| `taskmaster.mcp.reconnectBackoffMs` | number | `1000` | 100-10000 | Initial backoff delay (ms) |
| `taskmaster.mcp.healthCheckIntervalMs` | number | `15000` | 5000-60000 | Interval for periodic health checks (ms) |

Title: Reconnection Logic Flow
```mermaid
graph TD
    START["MCP Connection Lost"]
    ATTEMPT["Reconnection Attempt #N"]
    BACKOFF["Calculate Backoff<br/>min(reconnectBackoffMs × 2^N, maxBackoffMs)"]
    WAIT["Wait Backoff Duration"]
    CONNECT["Attempt Connection"]
    SUCCESS["Connection Successful"]
    CHECK_LIMIT{"N < maxReconnectAttempts?"}
    FAIL["Give Up<br/>Show Error"]
    
    START --> ATTEMPT
    ATTEMPT --> BACKOFF
    BACKOFF --> WAIT
    WAIT --> CONNECT
    CONNECT -->|Success| SUCCESS
    CONNECT -->|Failure| CHECK_LIMIT
    CHECK_LIMIT -->|Yes| ATTEMPT
    CHECK_LIMIT -->|No| FAIL
```

**Sources:** [apps/extension/package.json:86-127]()

---

## UI Preferences

These settings control the visual appearance and behavior of the Kanban board interface.

### Display Settings

| Setting | Type | Default | Options | Description |
|---------|------|---------|---------|-------------|
| `taskmaster.ui.theme` | string | `"auto"` | `auto`, `light`, `dark` | UI theme preference |
| `taskmaster.ui.showCompletedTasks` | boolean | `true` | - | Show completed tasks in the Done column |
| `taskmaster.ui.showPriority` | boolean | `true` | - | Display priority indicators on task cards |
| `taskmaster.ui.taskDisplayLimit` | number | `100` | 1-1000 | Maximum number of tasks to display per view |

**Sources:** [apps/extension/package.json:140-167]()

---

### Auto-Refresh Settings

| Setting | Type | Default | Range | Description |
|---------|------|---------|-------|-------------|
| `taskmaster.ui.autoRefresh` | boolean | `true` | - | Automatically refresh tasks from the server |
| `taskmaster.ui.refreshIntervalMs` | number | `10000` | 1000-300000 | Auto-refresh interval (ms) |

When `autoRefresh` is enabled, the extension polls the MCP server at the specified interval to detect task changes. This ensures the Kanban board stays synchronized with external updates.

**Sources:** [apps/extension/package.json:128-139]()

---

## Performance Settings

These settings tune request handling, caching, and resource usage for optimal performance with large task lists.

| Setting | Type | Default | Range | Description |
|---------|------|---------|-------|-------------|
| `taskmaster.performance.maxConcurrentRequests` | number | `5` | 1-20 | Maximum concurrent MCP requests |
| `taskmaster.performance.cacheTasksMs` | number | `5000` | 0-60000 | Task data cache duration (ms) |
| `taskmaster.performance.lazyLoadThreshold` | number | `50` | 10-500 | Task count before enabling lazy loading |

Title: Performance Optimization Strategy
```mermaid
graph LR
    subgraph "Request Queue"
        REQ1["Request 1"]
        REQ2["Request 2"]
    end
    
    subgraph "Concurrency Control"
        QUEUE_MANAGER["Queue Manager<br/>maxConcurrentRequests=5"]
        WORKER1["Worker 1"]
        WORKER2["Worker 2"]
    end
    
    subgraph "Caching Layer"
        CACHE["Task Cache<br/>TTL=cacheTasksMs"]
        CACHE_CHECK{"Cache Hit?"}
    end
    
    subgraph "Lazy Loading"
        VISIBLE["Visible Tasks<br/>(first 50)"]
        HIDDEN["Lazy Load<br/>(tasks 51+)"]
    end
    
    REQ1 --> QUEUE_MANAGER
    QUEUE_MANAGER --> WORKER1
    WORKER1 --> CACHE_CHECK
    CACHE_CHECK -->|No| MCP_SERVER["MCP Server"]
    MCP_SERVER --> CACHE
    CACHE -->|Total >= lazyLoadThreshold| HIDDEN
```

**Sources:** [apps/extension/package.json:168-195]()

---

## Debug and Logging Configuration

These settings enable diagnostic logging and performance metrics collection.

### Logging Settings

| Setting | Type | Default | Options | Description |
|---------|------|---------|---------|-------------|
| `taskmaster.debug.enableLogging` | boolean | `true` | - | Enable debug logging to output channel |
| `taskmaster.debug.logLevel` | string | `"info"` | `error`, `warn`, `info`, `debug` | Minimum severity level to log |
| `taskmaster.debug.saveEventLogs` | boolean | `false` | - | Save event logs to files (for bug reports) |

**Sources:** [apps/extension/package.json:196-223]()

---

## Configuration Examples

### Minimal Configuration (Defaults)

The extension works with zero configuration by using bundled server defaults:

```json
{
  "taskmaster.mcp.command": "node",
  "taskmaster.mcp.args": ["./dist/mcp-server.js"]
}
```

### Remote MCP Server via npx

To connect to a globally installed TaskMaster MCP server:

```json
{
  "taskmaster.mcp.command": "npx",
  "taskmaster.mcp.args": ["-y", "task-master-ai"],
  "taskmaster.mcp.env": {
    "ANTHROPIC_API_KEY": "${env:ANTHROPIC_API_KEY}"
  }
}
```

### AI Model Overrides
While the extension UI consumes tasks, the underlying AI logic is driven by `.taskmaster/config.json`. You can configure the specific models used for different roles:

```json
{
  "models": {
    "main": {
      "provider": "claude-code",
      "modelId": "opus",
      "maxTokens": 32000
    },
    "research": {
      "provider": "perplexity",
      "modelId": "sonar-reasoning-pro"
    }
  }
}
```

**Sources:** [.taskmaster/config.json:1-21](), [apps/extension/package.json:62-225]()

---

## Natural Language to Code Entity Mapping

Title: Extension Configuration Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        CONFIG["Extension Settings"]
        CONN["MCP Connection"]
        UI["UI Preferences"]
        PERF["Performance"]
    end

    subgraph "Code Entity Space"
        PKG_JSON["package.json<br/>contributes.configuration"]
        VS_CTX["VSCodeContext.tsx"]
        QUERIES["useTaskQueries.ts"]
        MCP_SERVER["mcp-server/src/tools/utils.js"]
    end

    CONFIG --> PKG_JSON
    CONN --> MCP_SERVER
    UI --> VS_CTX
    PERF --> QUERIES
```

**Sources:** [apps/extension/package.json:62-225](), [apps/extension/src/webview/hooks/useTaskQueries.ts:1-130](), [mcp-server/src/tools/utils.js:101-167]()

---

# Page: AI Integration

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp-server/src/core/direct-functions/models.js](mcp-server/src/core/direct-functions/models.js)
- [mcp-server/src/tools/models.js](mcp-server/src/tools/models.js)
- [scripts/modules/ai-services-unified.js](scripts/modules/ai-services-unified.js)
- [scripts/modules/config-manager.js](scripts/modules/config-manager.js)
- [scripts/modules/supported-models.json](scripts/modules/supported-models.json)
- [scripts/modules/task-manager/is-task-dependent.js](scripts/modules/task-manager/is-task-dependent.js)
- [scripts/modules/task-manager/models.js](scripts/modules/task-manager/models.js)
- [src/ai-providers/anthropic.js](src/ai-providers/anthropic.js)
- [src/ai-providers/azure.js](src/ai-providers/azure.js)
- [src/ai-providers/bedrock.js](src/ai-providers/bedrock.js)
- [src/ai-providers/google-vertex.js](src/ai-providers/google-vertex.js)
- [src/ai-providers/google.js](src/ai-providers/google.js)
- [src/ai-providers/index.js](src/ai-providers/index.js)
- [src/ai-providers/openai.js](src/ai-providers/openai.js)
- [src/ai-providers/openrouter.js](src/ai-providers/openrouter.js)
- [src/ai-providers/perplexity.js](src/ai-providers/perplexity.js)
- [src/ai-providers/xai.js](src/ai-providers/xai.js)
- [tests/unit/ai-services-unified.test.js](tests/unit/ai-services-unified.test.js)

</details>



Task Master integrates with 20+ AI providers through a unified service layer that abstracts the Vercel AI SDK and custom CLI-based providers. The system employs a three-tier architecture consisting of a configuration layer (`.taskmaster/config.json`), a centralized service layer (`ai-services-unified.js`), and a provider implementation layer (`BaseAIProvider`). It supports role-based model selection (main, research, fallback), automatic failover with exponential backoff, and precise cost tracking via model metadata.

**Key Capabilities:**
- **Role-Based Model Assignment**: Independent configuration for primary tasks, research-backed operations, and automatic failover.
- **Unified Provider Abstraction**: A single interface for 20+ providers, including Anthropic, OpenAI, Google, Perplexity, and local models via Ollama.
- **Automatic Failover**: Robust retry logic with exponential backoff (MAX_RETRIES=2), followed by automatic role sequence fallback.
- **Cost Tracking**: Real-time cost calculation using token counts and pricing metadata from `supported-models.json`.
- **Streaming Support**: Real-time text and object generation for interactive CLI and IDE experiences.

**Related Documentation:**
- [AI Provider Configuration](#7.1) — API key management, provider-specific settings, and base URL configuration.
- [Supported Models and Providers](#7.2) — Complete catalog of 20+ providers with model IDs, costs, and SWE benchmark scores.
- [AI Service Architecture](#7.3) — Service layer internals, retry logic, fallback sequences, and telemetry.
- [Research Mode](#7.4) — Perplexity and web-enabled model integration for real-time information.
- [Model Selection and Fallback](#7.5) — Detail role-based selection logic and automatic fallback behavior.
- [Claude Code and Gemini CLI Providers](#7.6) — Custom AI providers leveraging local CLI tools for deep codebase context.

## Architecture Overview

The AI integration system separates concerns into three distinct layers to ensure provider flexibility and operational reliability.

### Configuration Layer
Managed by `config-manager.js` ([scripts/modules/config-manager.js:1-1000]()), this layer handles:
- **Project Configuration**: Loading `.taskmaster/config.json` via `_loadAndValidateConfig()` ([scripts/modules/config-manager.js:101-263]()).
- **Role Resolution**: Determining the active provider and model for `main` ([scripts/modules/config-manager.js:538-540]()), `research` ([scripts/modules/config-manager.js:556-558]()), and `fallback` ([scripts/modules/config-manager.js:600-606]()) roles.
- **Model Metadata**: Accessing `MODEL_MAP` (from `supported-models.json`) for `cost_per_1m_tokens`, `max_tokens`, and `swe_score` ([scripts/modules/supported-models.json:1-1250]()).
- **Environment Resolution**: Resolving API keys across `process.env`, session contexts, and `.env` files via `resolveEnvVariable()` ([scripts/modules/utils.js:100-200]()).

### Service Layer
The `ai-services-unified.js` module ([scripts/modules/ai-services-unified.js:1-800]()) acts as the central orchestrator:
- **Unified APIs**: Providing `generateTextService()` ([scripts/modules/ai-services-unified.js:404-466]()) and `generateObjectService()` ([scripts/modules/ai-services-unified.js:554-650]()).
- **Resilience**: Implementing `_attemptProviderCallWithRetries()` with exponential backoff (1s, 2s, 4s) ([scripts/modules/ai-services-unified.js:420-477]()).
- **Role Sequence**: Managing the fallback chain (e.g., if `main` fails, try `fallback`, then `research`) via `_unifiedServiceRunner()` ([scripts/modules/ai-services-unified.js:494-800]()).
- **Cost Calculation**: Computing operation costs using `_calculateCost()` ([scripts/modules/ai-services-unified.js:169-174]()).

### Provider Layer
Located in `src/ai-providers/`, this layer implements the `BaseAIProvider` interface ([src/ai-providers/base-provider.js:19-270]()):
- **Singleton Registry**: The `PROVIDERS` object holds instances for all 20+ supported providers ([scripts/modules/ai-services-unified.js:63-88]()).
- **Provider Logic**: Each class (e.g., `AnthropicAIProvider`, `OpenAIProvider`) implements `getClient()`, `getRequiredApiKeyName()`, and specific handling for streaming or JSON repair.

### System Architecture Diagram

This diagram bridges the Natural Language Space (User Commands) to the Code Entity Space (Service and Provider classes).

```mermaid
graph TB
    subgraph "Command Space (Natural Language)"
        PRD["parse-prd command"]
        EXP["expand-task command"]
        RES["research command"]
        LOOP["loop command"]
    end

    subgraph "Service Space (Code Entities)"
        UnifiedRunner["_unifiedServiceRunner()<br/>[scripts/modules/ai-services-unified.js:494-800]"]
        GenText["generateTextService()<br/>[scripts/modules/ai-services-unified.js:404-466]"]
        GenObj["generateObjectService()<br/>[scripts/modules/ai-services-unified.js:554-650]"]
        RetryLogic["_attemptProviderCallWithRetries()<br/>[scripts/modules/ai-services-unified.js:420-477]"]
    end

    subgraph "Provider Space (Code Entities)"
        Registry["ProviderRegistry / PROVIDERS<br/>[scripts/modules/ai-services-unified.js:63-88]"]
        Base["BaseAIProvider<br/>[src/ai-providers/base-provider.js]"]
        Anthro["AnthropicAIProvider<br/>[src/ai-providers/anthropic.js]"]
        OpenAI["OpenAIProvider<br/>[src/ai-providers/openai.js]"]
        Perplex["PerplexityAIProvider<br/>[src/ai-providers/perplexity.js]"]
        ClaudeCode["ClaudeCodeProvider<br/>[src/ai-providers/claude-code.js]"]
    end

    PRD --> GenObj
    EXP --> GenObj
    RES --> GenText
    LOOP --> GenText

    GenText --> UnifiedRunner
    GenObj --> UnifiedRunner
    UnifiedRunner --> RetryLogic

    RetryLogic --> Registry
    Registry --> Anthro
    Registry --> OpenAI
    Registry --> Perplex
    Registry --> ClaudeCode
    Anthro --|> Base
    OpenAI --|> Base
    Perplex --|> Base
    ClaudeCode --|> Base
```

**Sources:** [scripts/modules/ai-services-unified.js:63-800](), [scripts/modules/config-manager.js:1-1000](), [src/ai-providers/base-provider.js:19-270]()

## Role-Based Model Assignment

The system assigns models to three operational roles, each optimized for specific performance or cost profiles.

| Role | Purpose | Typical Provider | Configuration Key |
| :--- | :--- | :--- | :--- |
| **Main** | Primary task generation and reasoning | `anthropic` / `claude-3-7-sonnet` | `models.main` |
| **Research** | Web search and fresh info retrieval | `perplexity` / `sonar` | `models.research` |
| **Fallback** | Redundancy for service interruptions | `openai` / `gpt-4o` | `models.fallback` |

### Model Selection Flow

When a command requests an AI operation, the system resolves the model using the following logic:

```mermaid
sequenceDiagram
    participant Cmd as Command (e.g. parse-prd)
    participant Config as config-manager.js
    participant Service as ai-services-unified.js
    participant Provider as Provider Implementation

    Cmd->>Service: generateObjectService({ role: 'main' })
    Service->>Config: getMainProvider(projectRoot)
    Config-->>Service: "anthropic"
    Service->>Config: getParametersForRole('main')
    Config-->>Service: { modelId: "claude-3-7-sonnet", maxTokens: 64000 }
    Service->>Provider: AnthropicAIProvider.generateObject()
    Provider-->>Service: { object, usage }
    Service-->>Cmd: { object, usage, cost }
```

**Sources:** [scripts/modules/config-manager.js:538-793](), [scripts/modules/ai-services-unified.js:315-333](), [scripts/modules/task-manager/models.js:180-216]()

## Provider System

Task Master supports 20+ providers categorized by their connectivity and specialized capabilities.

### Provider Categories
1.  **Direct Cloud Providers**: `anthropic`, `openai`, `google`, `xai`, `groq`, `perplexity`, `zai`.
2.  **Custom Cloud Infrastructure**: `azure` ([src/ai-providers/azure.js]()), `vertex` ([src/ai-providers/google-vertex.js]()), `bedrock` ([src/ai-providers/bedrock.js]()).
3.  **Local & Aggregators**: `ollama`, `lmstudio`, `openrouter` ([src/ai-providers/openrouter.js]()), `openai-compatible`.
4.  **CLI-Based Agents**: `claude-code`, `gemini-cli`, `grok-cli`, `codex-cli`. These leverage local CLI tools to provide deeper codebase context.
5.  **MCP Sampling**: The `mcp` provider delegates generation to the host IDE (e.g., Cursor, Windsurf) via the MCP protocol.

### Provider Interface
All providers inherit from `BaseAIProvider` and must implement `getClient(params)` ([src/ai-providers/base-provider.js:31]()). This ensures a consistent interface for the service layer regardless of whether the provider uses a REST API or a local CLI process.

**Sources:** [scripts/modules/ai-services-unified.js:63-88](), [src/ai-providers/index.js:1-60](), [scripts/modules/supported-models.json:1-1250]()

## Cost and Telemetry

The system tracks token usage and calculates costs for every request.

- **Pricing Data**: Sourced from `supported-models.json` ([scripts/modules/supported-models.json:6-9]()).
- **Calculation**: Performed in `_calculateCost()` ([scripts/modules/ai-services-unified.js:169-174]()) using the formula: `((inputTokens / 1M) * inputCost) + ((outputTokens / 1M) * outputCost)`.
- **Reporting**: Costs are returned in the standard response object and can be logged for project budget tracking.

**Sources:** [scripts/modules/ai-services-unified.js:108-174](), [scripts/modules/supported-models.json:1-1250]()

## Resilience and Fallback

To ensure workflow continuity, the system handles errors at multiple levels:

1.  **Retryable Error Detection**: `isRetryableError()` identifies transient failures like rate limits (429) or server overloads (503) ([scripts/modules/ai-services-unified.js:249-260]()).
2.  **Exponential Backoff**: Retries occur with increasing delays (1s, 2s, 4s) ([scripts/modules/ai-services-unified.js:420-477]()).
3.  **Role Sequence Fallback**: If a role's primary model fails after retries, the system automatically tries the next role in the sequence: `['main', 'fallback', 'research']` ([scripts/modules/ai-services-unified.js:523-537]()).

**Sources:** [scripts/modules/ai-services-unified.js:245-260](), [scripts/modules/ai-services-unified.js:420-477](), [scripts/modules/ai-services-unified.js:523-537]()

---

# Page: AI Provider Configuration

# AI Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/test_workflow.mdc](.cursor/rules/test_workflow.mdc)
- [.taskmaster/config.json](.taskmaster/config.json)
- [.taskmaster/docs/research/2025-08-01_do-we-need-to-add-new-commands-or-can-we-just-weap.md](.taskmaster/docs/research/2025-08-01_do-we-need-to-add-new-commands-or-can-we-just-weap.md)
- [.taskmaster/reports/task-complexity-report.json](.taskmaster/reports/task-complexity-report.json)
- [.taskmaster/state.json](.taskmaster/state.json)
- [apps/extension/src/components/TaskDetails/AIActionsSection.tsx](apps/extension/src/components/TaskDetails/AIActionsSection.tsx)
- [apps/extension/src/webview/hooks/useTaskQueries.ts](apps/extension/src/webview/hooks/useTaskQueries.ts)
- [mcp-server/src/core/direct-functions/models.js](mcp-server/src/core/direct-functions/models.js)
- [mcp-server/src/tools/models.js](mcp-server/src/tools/models.js)
- [scripts/modules/ai-services-unified.js](scripts/modules/ai-services-unified.js)
- [scripts/modules/config-manager.js](scripts/modules/config-manager.js)
- [scripts/modules/supported-models.json](scripts/modules/supported-models.json)
- [scripts/modules/task-manager/is-task-dependent.js](scripts/modules/task-manager/is-task-dependent.js)
- [scripts/modules/task-manager/models.js](scripts/modules/task-manager/models.js)
- [src/ai-providers/index.js](src/ai-providers/index.js)
- [tests/unit/ai-services-unified.test.js](tests/unit/ai-services-unified.test.js)
- [tests/unit/config-manager.test.js](tests/unit/config-manager.test.js)
- [tests/unit/scripts/modules/task-manager/scope-adjustment.test.js](tests/unit/scripts/modules/task-manager/scope-adjustment.test.js)

</details>



This page documents the AI provider configuration system in Task Master, covering how AI models are selected, configured, and authenticated across different execution contexts (CLI vs MCP). For information about actually using AI services at runtime, see the AI Service Architecture page [7.3](). For the complete list of supported models and providers, see [7.2]().

## Configuration Architecture Overview

Task Master uses a multi-layered configuration system that separates sensitive credentials (API keys) from model selections and parameters. The configuration architecture supports two execution contexts with different credential sources:

**Diagram: Configuration Layer Architecture**

```mermaid
graph TB
    subgraph "ConfigurationSources"
        ["ENV [.env file]"]
        ["MCP_ENV [mcp.json env block]"]
        ["CONFIG [.taskmaster/config.json]"]
    end
    
    subgraph "config-manager.js"
        ["_loadAndValidateConfig()"]
        ["resolveEnvVariable()"]
        ["getMainProvider()"]
        ["getResearchProvider()"]
        ["getFallbackProvider()"]
        ["getParametersForRole()"]
    end
    
    subgraph "ValidatedAgainst"
        ["MODEL_MAP [supported-models.json]"]
    end
    
    ["ENV [.env file]"] -->|API Keys| ["resolveEnvVariable()"]
    ["MCP_ENV [mcp.json env block]"] -->|API Keys| ["resolveEnvVariable()"]
    ["CONFIG [.taskmaster/config.json]"] -->|Model Selections| ["_loadAndValidateConfig()"]
    
    ["_loadAndValidateConfig()"] --> ["getMainProvider()"]
    ["_loadAndValidateConfig()"] --> ["getResearchProvider()"]
    ["_loadAndValidateConfig()"] --> ["getFallbackProvider()"]
    ["_loadAndValidateConfig()"] --> ["getParametersForRole()"]
    
    ["MODEL_MAP [supported-models.json]"] -->|Validates| ["getMainProvider()"]
    ["MODEL_MAP [supported-models.json]"] -->|Validates| ["getResearchProvider()"]
    ["MODEL_MAP [supported-models.json]"] -->|Validates| ["getFallbackProvider()"]
    
    ["getMainProvider()"] -->|Used by| ["ai-services-unified.js"]
    ["getResearchProvider()"] -->|Used by| ["ai-services-unified.js"]
    ["getFallbackProvider()"] -->|Used by| ["ai-services-unified.js"]
    ["getParametersForRole()"] -->|Used by| ["ai-services-unified.js"]
```

**Sources:** [scripts/modules/config-manager.js:101-212](), [scripts/modules/ai-services-unified.js:10-88](), [scripts/modules/config-manager.js:1-100]()

## Configuration File Structure

Task Master stores configuration in three distinct files based on the type of data:

| File | Purpose | Contains | Modified By |
|------|---------|----------|-------------|
| `.env` | CLI API keys | `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, etc. | User (manual edit) |
| `mcp.json` | MCP API keys | `env` block with same keys | User (manual edit) |
| `.taskmaster/config.json` | Model selections & parameters | `models.main`, `models.research`, `models.fallback`, `global` settings | `task-master models` command or `models` MCP tool |

The `.taskmaster/config.json` file structure uses a deep-merge strategy starting from hardcoded `DEFAULTS` [scripts/modules/config-manager.js:27-70]():

```json
{
  "models": {
    "main": {
      "provider": "anthropic",
      "modelId": "claude-sonnet-4-20250514",
      "maxTokens": 64000,
      "temperature": 0.2
    },
    "research": {
      "provider": "perplexity",
      "modelId": "sonar",
      "maxTokens": 8700,
      "temperature": 0.1
    },
    "fallback": {
      "provider": "anthropic",
      "modelId": "claude-3-7-sonnet-20250219",
      "maxTokens": 120000,
      "temperature": 0.2
    }
  },
  "global": {
    "logLevel": "info",
    "debug": false,
    "ollamaBaseURL": "http://localhost:11434/api",
    "responseLanguage": "English"
  }
}
```

**Sources:** [scripts/modules/config-manager.js:27-70](), [.taskmaster/config.json:1-46](), [scripts/modules/config-manager.js:148-165]()

## API Key Management

API keys are resolved through a priority-based system implemented in `resolveEnvVariable()` within the `utils.js` module.

**Diagram: API Key Resolution Flow**

```mermaid
graph TB
    ["AI Call Request"] --> ["resolveEnvVariable()"]
    
    subgraph "ResolutionLogic"
        ["resolveEnvVariable()"] --> ["Check session.env"]
        ["Check session.env"] -->|Found| ["Return Session Key"]
        ["Check session.env"] -->|Not Found| ["Check process.env"]
        
        ["Check process.env"] -->|Found| ["Return Process Key"]
        ["Check process.env"] -->|Not Found| ["Check .env file"]
        
        ["Check .env file"] -->|Found| ["Return File Key"]
        ["Check .env file"] -->|Not Found| ["Return null"]
    end
    
    ["Return Session Key"] --> ["_resolveApiKey()"]
    ["Return Process Key"] --> ["_resolveApiKey()"]
    ["Return File Key"] --> ["_resolveApiKey()"]
    ["Return null"] --> ["_resolveApiKey()"]
```

The priority order ensures MCP context (Cursor, Windsurf) takes precedence over local `.env` files, allowing the same project to work in both contexts without conflicts.

**Sources:** [scripts/modules/utils.js:20-34](), [scripts/modules/ai-services-unified.js:29-34](), [tests/unit/ai-services-unified.test.js:14-15]()

## Role-Based Model Selection

Task Master implements a three-role system for AI model usage, allowing different models to be optimized for different tasks. Roles are defined as `main`, `research`, and `fallback` [scripts/modules/config-manager.js:28-48]().

| Role | Purpose | Typical Provider | Default Configuration |
|------|---------|------------------|-----------------------|
| `main` | Primary task operations (parse-prd, expand, update) | `anthropic` | `claude-sonnet-4-20250514` |
| `research` | Web-enabled operations with fresh information | `perplexity` | `sonar` |
| `fallback` | Backup when primary fails | `anthropic` | `claude-3-7-sonnet-20250219` |

**Diagram: Role Selection and Fallback Chain**

```mermaid
graph LR
    ["AI Command"] --> ["initialRole Selection"]
    
    ["initialRole Selection"] -->|"--research flag"| ["research"]
    ["initialRole Selection"] -->|"Default"| ["main"]
    
    subgraph "FallbackSequences"
        ["main"] --> ["Sequence: main -> fallback -> research"]
        ["research"] --> ["Sequence: research -> fallback -> main"]
    end
    
    ["Sequence: main -> fallback -> research"] --> ["_attemptProviderCallWithRetries()"]
    ["Sequence: research -> fallback -> main"] --> ["_attemptProviderCallWithRetries()"]
    
    ["_attemptProviderCallWithRetries()"] -->|Success| ["Return Result"]
    ["_attemptProviderCallWithRetries()"] -->|Fail| ["Try Next in Sequence"]
```

The fallback sequence logic ensures that the system exhausts all configured models before failing.

**Sources:** [scripts/modules/config-manager.js:27-48](), [scripts/modules/ai-services-unified.js:10-28](), [mcp-server/src/core/direct-functions/models.js:19-19]()

## Provider Registry and Instantiation

Task Master uses a static provider mapping combined with a dynamic `ProviderRegistry` for extensibility.

**Diagram: Provider Registry Architecture**

```mermaid
graph TB
    subgraph "PROVIDERS Mapping"
        ["PROVIDERS [ai-services-unified.js]"]
        ["AnthropicAIProvider"]
        ["OpenAIProvider"]
        ["GoogleAIProvider"]
        ["OllamaAIProvider"]
        ["ClaudeCodeProvider"]
        ["GeminiCliProvider"]
    end
    
    subgraph "DynamicRegistry"
        ["ProviderRegistry [provider-registry/index.js]"]
    end
    
    ["_getProvider(name)"] --> ["Check PROVIDERS object"]
    ["Check PROVIDERS object"] -->|Not Found| ["Check ProviderRegistry"]
    ["Check ProviderRegistry"] -->|Found| ["Return Provider Instance"]
```

All provider classes are exported from a central point and instantiated within the unified service layer [scripts/modules/ai-services-unified.js:37-88]().

**Sources:** [scripts/modules/ai-services-unified.js:63-88](), [src/ai-providers/index.js:1-25](), [scripts/modules/ai-services-unified.js:90-105]()

## Model Metadata System

The `supported-models.json` file acts as the single source of truth for model capabilities, costs, and role compatibility.

**Diagram: Model Metadata structure**

```mermaid
graph TB
    ["MODEL_MAP [supported-models.json]"] --> ["Provider Entry [e.g. 'anthropic']"]
    
    ["Provider Entry [e.g. 'anthropic']"] --> ["Model Object"]
    
    subgraph "ModelMetadata"
        ["Model Object"] --> ["id: string"]
        ["Model Object"] --> ["swe_score: number"]
        ["Model Object"] --> ["cost_per_1m_tokens: object"]
        ["Model Object"] --> ["allowed_roles: string[]"]
        ["Model Object"] --> ["max_tokens: number"]
    end
```

Example metadata entry for Anthropic [scripts/modules/supported-models.json:2-13]():
```json
{
  "id": "claude-sonnet-4-20250514",
  "swe_score": 0.727,
  "cost_per_1m_tokens": { "input": 3.0, "output": 15.0 },
  "allowed_roles": ["main", "fallback"],
  "max_tokens": 64000,
  "supported": true
}
```

The metadata is used by `_getCostForModel()` to calculate real-time usage costs [scripts/modules/ai-services-unified.js:108-159]().

**Sources:** [scripts/modules/supported-models.json:1-35](), [scripts/modules/ai-services-unified.js:108-159](), [scripts/modules/ai-services-unified.js:169-174]()

## Configuration Methods

Configuration can be managed via the CLI `models` command or the MCP `models` tool. Both interfaces wrap the core logic in `scripts/modules/task-manager/models.js`.

| Operation | CLI Option | MCP Parameter |
|-----------|------------|---------------|
| Set Main Model | `--set-main` | `setMain` |
| Set Research Model | `--set-research` | `setResearch` |
| Set Fallback Model | `--set-fallback` | `setFallback` |
| List Models | (Default/List) | `listAvailableModels` |
| Custom Base URL | `--baseURL` | `baseURL` |

**Sources:** [mcp-server/src/tools/models.js:14-81](), [mcp-server/src/core/direct-functions/models.js:36-51](), [scripts/modules/task-manager/models.js:148-219]()

## Custom Provider Configuration

Task Master supports specialized providers like `ollama`, `openrouter`, and `claude-code` which may require additional parameters or discovery.

- **Ollama**: Discovers models via the `/api/tags` endpoint [scripts/modules/task-manager/models.js:83-138]().
- **OpenRouter**: Discovers models via `/api/v1/models` [scripts/modules/task-manager/models.js:36-76]().
- **CLI-based Providers**: Includes `claude-code`, `gemini-cli`, and `grok-cli` which interact with external CLI tools [scripts/modules/ai-services-unified.js:84-87]().

**Sources:** [scripts/modules/task-manager/models.js:36-138](), [scripts/modules/ai-services-unified.js:84-87](), [scripts/modules/config-manager.js:56-69]()

## Configuration Validation

Validation occurs during config loading and when updating models via the `models` tool.

1.  **Provider Validation**: Checks if the provider exists in the known list [scripts/modules/config-manager.js:179-206]().
2.  **Schema Validation**: Uses Zod for provider-specific settings like `claudeCode` [scripts/modules/config-manager.js:207-209]().
3.  **Key Status**: Checks if API keys are set for both CLI and MCP contexts [scripts/modules/task-manager/models.js:191-204]().

**Sources:** [scripts/modules/config-manager.js:179-212](), [scripts/modules/task-manager/models.js:191-204](), [mcp-server/src/core/direct-functions/models.js:70-87]()

---

# Page: Supported Models and Providers

# Supported Models and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-models-md.yml](.github/workflows/update-models-md.yml)
- [docs/models.md](docs/models.md)
- [docs/scripts/models-json-to-markdown.js](docs/scripts/models-json-to-markdown.js)
- [mcp-server/src/core/direct-functions/models.js](mcp-server/src/core/direct-functions/models.js)
- [mcp-server/src/tools/models.js](mcp-server/src/tools/models.js)
- [scripts/modules/ai-services-unified.js](scripts/modules/ai-services-unified.js)
- [scripts/modules/config-manager.js](scripts/modules/config-manager.js)
- [scripts/modules/supported-models.json](scripts/modules/supported-models.json)
- [scripts/modules/task-manager/is-task-dependent.js](scripts/modules/task-manager/is-task-dependent.js)
- [scripts/modules/task-manager/models.js](scripts/modules/task-manager/models.js)
- [src/ai-providers/anthropic.js](src/ai-providers/anthropic.js)
- [src/ai-providers/azure.js](src/ai-providers/azure.js)
- [src/ai-providers/bedrock.js](src/ai-providers/bedrock.js)
- [src/ai-providers/google-vertex.js](src/ai-providers/google-vertex.js)
- [src/ai-providers/google.js](src/ai-providers/google.js)
- [src/ai-providers/index.js](src/ai-providers/index.js)
- [src/ai-providers/openai.js](src/ai-providers/openai.js)
- [src/ai-providers/openrouter.js](src/ai-providers/openrouter.js)
- [src/ai-providers/perplexity.js](src/ai-providers/perplexity.js)
- [src/ai-providers/xai.js](src/ai-providers/xai.js)
- [tests/unit/ai-services-unified.test.js](tests/unit/ai-services-unified.test.js)
- [tests/unit/scripts/modules/task-manager/setup.js](tests/unit/scripts/modules/task-manager/setup.js)
- [tests/unit/scripts/modules/utils-tag-aware-paths.test.js](tests/unit/scripts/modules/utils-tag-aware-paths.test.js)

</details>



This page documents the AI models and providers supported by Task Master, detailing the unified provider architecture, the central model registry, and specific configuration requirements for over 20 integrated services.

---

## Model Registry Structure

The system maintains a central model registry at [scripts/modules/supported-models.json:1-314]() that functions as the single source of truth for all supported models. This registry is loaded as the `MODEL_MAP` constant in [scripts/modules/config-manager.js:19]() and used throughout the codebase for validation, cost calculation, and UI selection.

**Key Registry Features:**
- **Provider/Model Validation**: Handled via `validateProviderModelCombination()` [scripts/modules/config-manager.js:327-338]().
- **Cost Calculation**: Driven by `_getCostForModel()` [scripts/modules/ai-services-unified.js:108-159]().
- **Interactive Selection**: Used by the `models` command implementation in `setModel()` [scripts/modules/task-manager/models.js:373-659]().

### Registry Schema Definition
The registry defines metadata for each model, including its software engineering capability (SWE score) and token pricing.

```json
{
  "provider-id": [
    {
      "id": "model-identifier",
      "swe_score": 0.727,
      "cost_per_1m_tokens": {
        "input": 3.0,
        "output": 15.0
      },
      "allowed_roles": ["main", "fallback"],
      "max_tokens": 64000,
      "supported": true
    }
  ]
}
```

**Diagram: Model Registry Data Flow**

Title: Model Metadata and Configuration Flow
```mermaid
graph TB
    Registry["MODEL_MAP<br/>(supported-models.json)"]
    
    subgraph "Configuration_Layer"
        GetAvailable["getAvailableModels()<br/>config-manager.js:766"]
        Validate["validateProviderModelCombination()<br/>config-manager.js:327"]
        GetSupported["getSupportedModelsForProvider()<br/>config-manager.js:345"]
    end
    
    subgraph "AI_Service_Layer"
        GetCost["_getCostForModel()<br/>ai-services-unified.js:108"]
        CalcCost["_calculateCost()<br/>ai-services-unified.js:169"]
    end
    
    subgraph "CLI_and_MCP_Tools"
        SetModel["setModel()<br/>task-manager/models.js:373"]
        ModelConfig["getModelConfiguration()<br/>task-manager/models.js:148"]
        ModelsTool["registerModelsTool()<br/>mcp-server/src/tools/models.js"]
    end
    
    Registry --> GetAvailable
    Registry --> Validate
    Registry --> GetSupported
    Registry --> GetCost
    Registry --> SetModel
    Registry --> ModelConfig
    
    GetCost --> CalcCost
    ModelsTool --> ModelConfig
    GetAvailable --> SetModel
```

**Sources:** [scripts/modules/supported-models.json:1-314](), [scripts/modules/config-manager.js:19](), [scripts/modules/ai-services-unified.js:108-174](), [scripts/modules/task-manager/models.js:148-160](), [mcp-server/src/tools/models.js:14-81]()

---

## Provider Classification

Task Master categorizes providers into two tiers: **Validated Providers** (strictly mapped models) and **Custom Providers** (dynamic or local models).

### Validated Providers
These providers have a fixed list of supported models in the registry. Validation is enforced in `validateProvider()` [scripts/modules/config-manager.js:305-318]().

| Provider ID | Implementation Class | API Key Variable |
|-------------|----------------------|------------------|
| `anthropic` | `AnthropicAIProvider` | `ANTHROPIC_API_KEY` |
| `openai` | `OpenAIProvider` | `OPENAI_API_KEY` |
| `google` | `GoogleAIProvider` | `GOOGLE_API_KEY` |
| `perplexity` | `PerplexityAIProvider` | `PERPLEXITY_API_KEY` |
| `xai` | `XAIProvider` | `XAI_API_KEY` |
| `groq` | `GroqProvider` | `GROQ_API_KEY` |

**Sources:** [scripts/modules/ai-services-unified.js:63-88](), [src/ai-providers/index.js:37-57](), [scripts/modules/config-manager.js:179-206]()

### Custom and CLI Providers
These providers often support dynamic model discovery or interface with local CLI tools.

| Provider ID | Implementation Class | Notes |
|-------------|----------------------|-------|
| `openrouter` | `OpenRouterAIProvider` | Fetches models via `fetchOpenRouterModels()` [scripts/modules/task-manager/models.js:36]() |
| `ollama` | `OllamaAIProvider` | Fetches local models via `fetchOllamaModels()` [scripts/modules/task-manager/models.js:83]() |
| `claude-code`| `ClaudeCodeProvider` | Uses `claude` CLI; bypasses standard API keys [src/ai-providers/anthropic.js:1-59]() |
| `codex-cli`  | `CodexCliProvider` | OpenAI's experimental CLI wrapper [scripts/modules/config-manager.js:64]() |
| `gemini-cli` | `GeminiCliProvider` | Google's CLI tool integration [scripts/modules/ai-services-unified.js:86]() |
| `vertex`     | `VertexAIProvider` | Google Cloud Vertex AI with service account auth [src/ai-providers/google-vertex.js:37]() |

**Sources:** [scripts/modules/task-manager/models.js:36-138](), [scripts/modules/ai-services-unified.js:63-88](), [src/ai-providers/google-vertex.js:37-132]()

---

## Model Roles and Selection

Task Master uses a role-based configuration system defined in `DEFAULTS` [scripts/modules/config-manager.js:27-48](). Each role targets a specific operational need:

1. **Main**: Primary model for task generation and logic (Default: `claude-sonnet-4-20250514`).
2. **Research**: Specialized for web-search and information gathering (Default: `sonar`).
3. **Fallback**: Secondary model used if the primary fails (Default: `claude-3-7-sonnet-20250219`).

**Diagram: Unified AI Service Execution**

Title: Role-to-Provider Resolution and Execution
```mermaid
graph TB
    Call["generateTextService()<br/>ai-services-unified.js:498"]
    
    subgraph "Role_Resolution"
        GetMain["getMainProvider()<br/>config-manager.js:180"]
        GetRes["getResearchProvider()<br/>config-manager.js:183"]
        GetFall["getFallbackProvider()<br/>config-manager.js:186"]
    end
    
    subgraph "Provider_Factory"
        Registry["ProviderRegistry.getInstance()<br/>src/provider-registry/index.js"]
        GetProv["_getProvider(name)<br/>ai-services-unified.js:90"]
    end
    
    subgraph "Execution_Logic"
        Attempt["_attemptProviderCallWithRetries()<br/>ai-services-unified.js:424"]
        RetryCheck["isRetryableError()<br/>ai-services-unified.js:249"]
        Backoff["Exponential Backoff<br/>INITIAL_RETRY_DELAY_MS = 1000"]
    end
    
    Call --> GetMain
    Call --> GetRes
    Call --> GetFall
    
    GetMain --> GetProv
    GetProv --> Registry
    
    GetProv --> Attempt
    Attempt --> RetryCheck
    RetryCheck -->|Yes| Backoff
    Backoff --> Attempt
```

**Sources:** [scripts/modules/config-manager.js:27-48](), [scripts/modules/ai-services-unified.js:90-105](), [scripts/modules/ai-services-unified.js:424-481](), [scripts/modules/ai-services-unified.js:498-520]()

---

## Standard Provider Details

### Anthropic
The primary provider for Task Master. It uses the Vercel AI SDK `@ai-sdk/anthropic` [src/ai-providers/anthropic.js:8]().
- **Default Model**: `claude-sonnet-4-20250514` [scripts/modules/config-manager.js:31]().
- **Beta Headers**: Automatically injects `anthropic-beta: output-128k-2025-02-19` for extended output [src/ai-providers/anthropic.js:51]().

### OpenAI
Supports standard GPT models and the new reasoning series (o1, o3).
- **Implementation**: `OpenAIProvider` [src/ai-providers/openai.js:9]().
- **Reasoning Models**: Registry includes `o1`, `o3`, and `o3-mini` with specific cost profiles [docs/models.md:32-34]().

### Google (Generative AI & Vertex)
Task Master supports both the standard API and the Enterprise Vertex AI platform.
- **Google AI**: Uses `GOOGLE_API_KEY` [src/ai-providers/google.js:20]().
- **Vertex AI**: Requires `projectId` and `location` (e.g., `us-central1`) [src/ai-providers/google-vertex.js:101-120](). It supports service account authentication via `GOOGLE_APPLICATION_CREDENTIALS` [src/ai-providers/google-vertex.js:97]().

### Perplexity
Specialized for the **Research** role.
- **Reliability**: Perplexity models often struggle with valid JSON; the provider forces `mode: 'json'` and relies on the base provider's automatic JSON repair [src/ai-providers/perplexity.js:47-61]().

**Sources:** [src/ai-providers/anthropic.js:8-54](), [src/ai-providers/openai.js:9-44](), [src/ai-providers/google.js:6-44](), [src/ai-providers/google-vertex.js:86-120](), [src/ai-providers/perplexity.js:47-61]()

---

## Performance and Capability (SWE Scores)

Models are ranked by their **SWE Score** (Software Engineering Benchmark), which represents their proficiency in complex coding tasks.

| Provider | Top Model | SWE Score | Input Cost (1M) |
|----------|-----------|-----------|-----------------|
| `openai` | `gpt-5.2-pro` | 0.820 | $21.00 |
| `anthropic` | `claude-opus-4-5` | 0.809 | $5.00 |
| `openai` | `gpt-5.2` | 0.800 | $1.75 |
| `google` | `gemini-3-pro-preview` | 0.762 | $2.00 |
| `groq` | `moonshotai/kimi-k2-instruct` | 0.660 | $1.00 |

**Sources:** [docs/models.md:7-65](), [scripts/modules/supported-models.json:4-184]()

---

## Custom Model Discovery

For providers with dynamic model lists, Task Master implements specific fetching logic.

### OpenRouter
OpenRouter provides access to hundreds of models. The system fetches the latest list via the OpenRouter API [scripts/modules/task-manager/models.js:36-76]().
- **Endpoint**: `https://openrouter.ai/api/v1/models`
- **Exclusion**: Free models are generally filtered out during setup as they often lack required tool-use capabilities.

### Ollama
Enables local execution. The system queries the local tags endpoint to discover installed models [scripts/modules/task-manager/models.js:83-138]().
- **Default Base URL**: `http://localhost:11434/api` [scripts/modules/config-manager.js:56]().

**Sources:** [scripts/modules/task-manager/models.js:36-138](), [scripts/modules/config-manager.js:56]()

---

# Page: AI Service Architecture

# AI Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp-server/src/core/direct-functions/models.js](mcp-server/src/core/direct-functions/models.js)
- [mcp-server/src/tools/models.js](mcp-server/src/tools/models.js)
- [scripts/modules/ai-services-unified.js](scripts/modules/ai-services-unified.js)
- [scripts/modules/config-manager.js](scripts/modules/config-manager.js)
- [scripts/modules/supported-models.json](scripts/modules/supported-models.json)
- [scripts/modules/task-manager/is-task-dependent.js](scripts/modules/task-manager/is-task-dependent.js)
- [scripts/modules/task-manager/models.js](scripts/modules/task-manager/models.js)
- [scripts/modules/task-manager/parse-prd/parse-prd-config.js](scripts/modules/task-manager/parse-prd/parse-prd-config.js)
- [src/ai-providers/codex-cli.js](src/ai-providers/codex-cli.js)
- [src/ai-providers/index.js](src/ai-providers/index.js)
- [src/prompts/add-task.json](src/prompts/add-task.json)
- [src/prompts/analyze-complexity.json](src/prompts/analyze-complexity.json)
- [src/prompts/expand-task.json](src/prompts/expand-task.json)
- [src/prompts/parse-prd.json](src/prompts/parse-prd.json)
- [src/prompts/update-subtask.json](src/prompts/update-subtask.json)
- [src/prompts/update-task.json](src/prompts/update-task.json)
- [src/prompts/update-tasks.json](src/prompts/update-tasks.json)
- [src/schemas/add-task.js](src/schemas/add-task.js)
- [src/schemas/analyze-complexity.js](src/schemas/analyze-complexity.js)
- [src/schemas/base-schemas.js](src/schemas/base-schemas.js)
- [src/schemas/expand-task.js](src/schemas/expand-task.js)
- [src/schemas/parse-prd.js](src/schemas/parse-prd.js)
- [src/schemas/update-subtask.js](src/schemas/update-subtask.js)
- [src/schemas/update-tasks.js](src/schemas/update-tasks.js)
- [tests/unit/ai-services-unified.test.js](tests/unit/ai-services-unified.test.js)

</details>



## Purpose and Scope

This document details the unified AI service layer that powers all AI operations in Task Master. It covers the service abstraction, provider registry, retry logic, schema validation, and cost tracking systems. For information about specific AI provider configurations, see [7.1 AI Provider Configuration](). For model selection and fallback strategies, see [7.5 Model Selection and Fallback]().

---

## Unified Service Layer

The AI service layer is centralized in [scripts/modules/ai-services-unified.js](), providing a consistent interface for all AI operations. It abstracts away the differences between various AI SDKs and CLI-based providers.

### Core Service Types

| Service Type | Purpose | Implementation | Example Usage |
|--------------|---------|----------------|---------------|
| `generateTextService` | Simple text generation | [scripts/modules/ai-services-unified.js:780-850]() | `update-subtask` |
| `generateObjectService` | Structured data generation | [scripts/modules/ai-services-unified.js:852-920]() | `parse-prd`, `expand-task` |
| `streamTextService` | Streaming text responses | [scripts/modules/ai-services-unified.js:922-990]() | CLI real-time output |
| `streamObjectService` | Streaming structured data | [scripts/modules/ai-services-unified.js:992-1060]() | Progressive generation |

All services route through `_unifiedServiceRunner` [scripts/modules/ai-services-unified.js:498-770](), which manages the role sequence (main → fallback → research), API key resolution, and telemetry logging.

**Sources:** [scripts/modules/ai-services-unified.js:498-1060](), [scripts/modules/task-manager/models.js:148-232]()

### Service Invocation Pattern

**Diagram: AI Service Request Flow with Code Symbols**

```mermaid
graph TB
    subgraph "Command Layer [scripts/modules/task-manager/]"
        expandTask["expandTask()"]
        updateTaskById["updateTaskById()"]
        addTask["addTask()"]
        parsePRD["parsePRD()"]
    end
    
    subgraph "Service Functions [ai-services-unified.js]"
        generateTextService["generateTextService()"]
        generateObjectService["generateObjectService()"]
    end
    
    subgraph "Unified Runner [_unifiedServiceRunner]"
        roleSequence["Role Sequence:<br/>main -> fallback -> research"]
        getRoleConfig["_getRoleConfiguration()"]
        getParams["getParametersForRole()"]
        resolveKey["_resolveApiKey()"]
        getProviderFn["_getProvider()"]
    end
    
    subgraph "Provider Execution"
        attemptWithRetries["_attemptProviderCallWithRetries()"]
        providerMethod["provider.generateObject()<br/>provider.generateText()"]
        retryLoop["MAX_RETRIES = 2<br/>INITIAL_RETRY_DELAY_MS = 1000"]
    end
    
    subgraph "Config Manager [config-manager.js]"
        configFns["getMainProvider()<br/>getMainModelId()<br/>getParametersForRole()"]
    end
    
    subgraph "Provider Registry"
        staticProviders["PROVIDERS object<br/>(anthropic, openai, etc.)"]
        dynamicRegistry["ProviderRegistry.getInstance()"]
    end
    
    expandTask --> generateObjectService
    updateTaskById --> generateTextService
    addTask --> generateObjectService
    parsePRD --> generateObjectService
    
    generateTextService --> roleSequence
    generateObjectService --> roleSequence
    
    roleSequence --> getRoleConfig
    getRoleConfig --> configFns
    roleSequence --> getParams
    getParams --> configFns
    roleSequence --> resolveKey
    roleSequence --> getProviderFn
    
    getProviderFn --> staticProviders
    getProviderFn --> dynamicRegistry
    
    roleSequence --> attemptWithRetries
    attemptWithRetries --> providerMethod
    attemptWithRetries --> retryLoop
```

**Sources:** [scripts/modules/ai-services-unified.js:498-770](), [scripts/modules/config-manager.js:148-212](), [scripts/modules/task-manager/models.js:148-232]()

---

## Provider Abstraction

The system supports over 20 AI providers. Providers are categorized into static instances and a dynamic registry.

### Provider Registry

The `PROVIDERS` object in [scripts/modules/ai-services-unified.js:63-88]() contains pre-instantiated classes from [src/ai-providers/index.js]().

| Provider Key | Implementation Class | API Key Env Var |
|--------------|----------------------|-----------------|
| `anthropic` | `AnthropicAIProvider` | `ANTHROPIC_API_KEY` |
| `openai` | `OpenAIProvider` | `OPENAI_API_KEY` |
| `google` | `GoogleAIProvider` | `GOOGLE_GENERATIVE_AI_API_KEY` |
| `claude-code`| `ClaudeCodeProvider` | `CLAUDE_CODE_API_KEY` |
| `gemini-cli` | `GeminiCliProvider` | None (CLI-based) |
| `ollama` | `OllamaAIProvider` | None (Local) |

The `_getProvider` function [scripts/modules/ai-services-unified.js:90-105]() performs a two-tier lookup:
1. Check static `PROVIDERS` object.
2. Check `ProviderRegistry.getInstance()` for dynamic/custom providers.

**Sources:** [scripts/modules/ai-services-unified.js:63-105](), [src/ai-providers/index.js:1-25]()

---

## Retry Logic and Fallback Mechanisms

### Retry Mechanism

The system implements exponential backoff for retryable errors (rate limits, timeouts, 5xx status codes).

*   **MAX_RETRIES**: 2 [scripts/modules/ai-services-unified.js:245]()
*   **INITIAL_DELAY**: 1000ms [scripts/modules/ai-services-unified.js:246]()
*   **Backoff Formula**: `INITIAL_RETRY_DELAY_MS * (2 ** (retries - 1))`

The `_attemptProviderCallWithRetries` function [scripts/modules/ai-services-unified.js:424-481]() handles the loop and sleep logic.

### Fallback Chain

If a provider exhausts all retries, the `_unifiedServiceRunner` attempts the next role in the sequence [scripts/modules/ai-services-unified.js:528-575](). This allows the system to fail over from a high-performance "main" model to a "fallback" or "research" model automatically.

**Sources:** [scripts/modules/ai-services-unified.js:245-260](), [scripts/modules/ai-services-unified.js:424-481](), [scripts/modules/ai-services-unified.js:528-575]()

---

## Schema Validation and Structured Output

All structured data operations use Zod schemas to ensure type safety and compatibility with OpenAI's Structured Outputs.

### Key Schemas

Schemas are defined in [src/schemas/base-schemas.js]() and extended for specific commands.

| Schema | Purpose | File |
|--------|---------|------|
| `BaseTaskSchema` | Core task structure | [src/schemas/base-schemas.js:28-39]() |
| `SubtaskSchema` | Subtask structure | [src/schemas/base-schemas.js:41-51]() |
| `UpdatedTaskSchema`| Task with subtasks | [src/schemas/update-tasks.js:4-6]() |
| `prdResponseSchema`| PRD parsing output | [scripts/modules/task-manager/parse-prd/parse-prd-config.js:28-43]() |

**Sources:** [src/schemas/base-schemas.js:1-51](), [src/schemas/update-tasks.js:1-12](), [scripts/modules/task-manager/parse-prd/parse-prd-config.js:16-43]()

---

## Cost Tracking and Telemetry

Task Master tracks the financial cost of every AI request using token usage data and model pricing metadata.

### Cost Calculation Logic

1.  **Pricing Metadata**: Loaded from `supported-models.json` [scripts/modules/supported-models.json:1-94]().
2.  **Lookup**: `_getCostForModel` [scripts/modules/ai-services-unified.js:108-159]() finds input/output rates per 1M tokens.
3.  **Calculation**: `_calculateCost` [scripts/modules/ai-services-unified.js:169-174]() computes the total based on usage reported by the provider.

### Telemetry Data Flow

**Diagram: Telemetry Object Construction and Routing**

```mermaid
graph TB
    subgraph "Unified Service Runner [ai-services-unified.js]"
        providerResponse["providerResponse from<br/>_attemptProviderCallWithRetries"]
        extractUsage["usage = providerResponse.usage"]
        getCost["_getCostForModel()"]
        calcCost["_calculateCost()"]
    end
    
    subgraph "Telemetry Data Object"
        buildTelemetry["Build telemetryData object"]
        
        providerField["provider: providerName"]
        modelIdField["modelId: modelId"]
        roleField["role: currentRole"]
        
        inputTokensField["inputTokens: usage.promptTokens"]
        outputTokensField["outputTokens: usage.completionTokens"]
        
        totalCostField["totalCost: calculatedCost"]
        isUnknownField["isUnknownCost: costs.isUnknown"]
    end
    
    subgraph "Output Destinations"
        cliDisplay["displayAiUsageSummary()"]
        mcpReturn["Return as tool metadata"]
        sentryLog["Sentry AI Monitoring"]
    end
    
    providerResponse --> extractUsage
    extractUsage --> getCost
    getCost --> calcCost
    calcCost --> buildTelemetry
    
    buildTelemetry --> cliDisplay
    buildTelemetry --> mcpReturn
    buildTelemetry --> sentryLog
```

**Sources:** [scripts/modules/ai-services-unified.js:108-174](), [scripts/modules/ai-services-unified.js:688-770](), [scripts/modules/supported-models.json:1-315]()

---

# Page: Research Mode

# Research Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/task-master.js](bin/task-master.js)
- [mcp-server/src/core/direct-functions/models.js](mcp-server/src/core/direct-functions/models.js)
- [mcp-server/src/core/task-master-core.js](mcp-server/src/core/task-master-core.js)
- [mcp-server/src/tools/index.js](mcp-server/src/tools/index.js)
- [mcp-server/src/tools/models.js](mcp-server/src/tools/models.js)
- [scripts/modules/ai-services-unified.js](scripts/modules/ai-services-unified.js)
- [scripts/modules/commands.js](scripts/modules/commands.js)
- [scripts/modules/config-manager.js](scripts/modules/config-manager.js)
- [scripts/modules/supported-models.json](scripts/modules/supported-models.json)
- [scripts/modules/task-manager.js](scripts/modules/task-manager.js)
- [scripts/modules/task-manager/is-task-dependent.js](scripts/modules/task-manager/is-task-dependent.js)
- [scripts/modules/task-manager/models.js](scripts/modules/task-manager/models.js)
- [scripts/modules/ui.js](scripts/modules/ui.js)
- [src/ai-providers/index.js](src/ai-providers/index.js)
- [tests/unit/ai-services-unified.test.js](tests/unit/ai-services-unified.test.js)

</details>



**Purpose**: This page documents Research Mode, a specialized AI operation mode in Task Master that enables access to knowledge beyond a model's training cutoff date. Research Mode uses dedicated research-optimized AI models (primarily Perplexity AI and search-enabled models) to provide enhanced context and real-time information for task operations.

---

## Overview

Research Mode is a parallel execution path in Task Master's AI integration layer that routes requests through models specialized for knowledge retrieval. When enabled via the `--research` flag or `useResearch` parameter, operations like PRD parsing, task expansion, and task updates leverage search-enabled models to access current information, technical documentation, and domain-specific knowledge.

The research role operates as one of three model roles in the system:
- **main**: Primary model for standard task operations (default).
- **research**: Search-enabled models for knowledge-intensive operations.
- **fallback**: Backup model when main or research fails.

**Sources**: [scripts/modules/config-manager.js:28-48](), [scripts/modules/ai-services-unified.js:10-28](), [scripts/modules/ai-services-unified.js:63-88]()

---

## Research Mode Architecture

The following diagram illustrates how research requests flow from the CLI/MCP layer through the unified AI service to specific providers.

```mermaid
graph TB
    subgraph "Command Layer"
        ParsePRD["parse-prd --research"]
        ExpandTask["expand-task --research"]
        UpdateTask["update-task --research"]
        AnalyzeComplexity["analyze-complexity --research"]
    end
    
    subgraph "AI Services Layer"
        UnifiedService["ai-services-unified.js"]
        RoleResolver["_unifiedServiceRunner"]
        
        subgraph "Role Sequence Logic"
            ResearchFirst["1. Research Role"]
            FallbackSecond["2. Fallback Role"]
            MainThird["3. Main Role"]
        end
    end
    
    subgraph "Configuration Layer"
        ConfigManager["config-manager.js"]
        ResearchConfig["models.research"]
    end
    
    subgraph "Provider Layer"
        PerplexityProvider["PerplexityAIProvider"]
        OpenAISearchProvider["OpenAIProvider"]
        GoogleProvider["GoogleAIProvider"]
        CLIProviders["CLI Providers<br/>(Claude Code, Gemini CLI)"]
    end
    
    ParsePRD --> UnifiedService
    ExpandTask --> UnifiedService
    UpdateTask --> UnifiedService
    AnalyzeComplexity --> UnifiedService
    
    UnifiedService --> RoleResolver
    RoleResolver --> ResearchFirst
    ResearchFirst -.on failure.-> FallbackSecond
    FallbackSecond -.on failure.-> MainThird
    
    ResearchFirst --> ConfigManager
    ConfigManager --> ResearchConfig
    
    ResearchConfig --> PerplexityProvider
    ResearchConfig --> OpenAISearchProvider
    ResearchConfig --> GoogleProvider
    ResearchConfig --> CLIProviders
```

**Diagram**: Research Mode Request Flow and Provider Routing

When a research operation is triggered, the system uses a modified role sequence. The `_unifiedServiceRunner` logic (implemented within the unified service layer) prioritizes the research model configuration:
- **Initial Role: research** -> Sequence: `['research', 'fallback', 'main']`.

**Sources**: [scripts/modules/ai-services-unified.js:63-88](), [scripts/modules/ai-services-unified.js:90-105](), [scripts/modules/config-manager.js:35-40]()

---

## Configuration

Research Mode configuration is stored in `.taskmaster/config.json` under the `models.research` section.

### Default Research Configuration

The system provides built-in defaults for research operations, prioritizing Perplexity AI for its native search capabilities.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `provider` | `"perplexity"` | AI provider for research operations |
| `modelId` | `"sonar"` | Specific model ID (Perplexity Sonar) |
| `maxTokens` | `8700` | Maximum output tokens |
| `temperature` | `0.1` | Low temperature for factual responses |

**Sources**: [scripts/modules/config-manager.js:35-40]()

### Configuring Research Models via CLI

The `models` command allows users to view and modify these settings.

```bash
# View current model configuration including research
task-master models

# Set research model to a specific provider/model
task-master models --set-research perplexity/sonar-pro
```

**Sources**: [scripts/modules/task-manager/models.js:141-219](), [scripts/modules/commands.js:50-55]()

---

## Supported Research Models

Task Master supports a wide range of models that are explicitly allowed to fulfill the `research` role.

| Provider | Model ID | Max Tokens | Allowed Roles |
|----------|----------|------------|---------------|
| **Perplexity** | `sonar` | 8,700 | `["research"]` |
| **Perplexity** | `sonar-pro` | 8,700 | `["research"]` |
| **OpenAI** | `gpt-4o` | 16,384 | `["main", "fallback"]`* |
| **Claude Code** | `sonnet` | 64,000 | `["main", "fallback", "research"]` |
| **Gemini CLI** | `gemini-3-flash-preview` | 1,048,576 | `["main", "fallback", "research"]` |
| **Codex CLI** | `gpt-5.2-codex` | 128,000 | `["main", "fallback", "research"]` |

*\*Note: While some models are primarily main/fallback, the system can use them as tertiary options in the research sequence.*

**Sources**: [scripts/modules/supported-models.json:104-106](), [scripts/modules/supported-models.json:140-143](), [scripts/modules/supported-models.json:207-209](), [scripts/modules/supported-models.json:714-726]()

---

## Implementation Details

### Research Functionality in `task-manager`

The `performResearch` function is the core entry point for research-specific logic within the task management subsystem.

```javascript
// Example usage in task-manager.js
import { performResearch } from './task-manager/research.js';
// ...
export { performResearch };
```

**Sources**: [scripts/modules/task-manager.js:20-20](), [scripts/modules/task-manager.js:61-61]()

### AI Service Integration

The `ai-services-unified.js` module manages the instantiation of providers and the routing of research requests. It maintains a registry of provider instances and calculates costs based on the `MODEL_MAP`.

```mermaid
classDiagram
    class UnifiedAIService {
        +generateTextService(params)
        +generateObjectService(params)
        -_getProvider(providerName)
        -_getCostForModel(provider, modelId)
    }
    class ProviderRegistry {
        +getInstance()
        +getProvider(name)
    }
    class ResearchCapableProvider {
        +generateText()
        +generateObject()
    }
    
    UnifiedAIService --> ProviderRegistry : resolves
    UnifiedAIService --> ResearchCapableProvider : executes
    ResearchCapableProvider <|-- PerplexityAIProvider
    ResearchCapableProvider <|-- ClaudeCodeProvider
    ResearchCapableProvider <|-- GeminiCliProvider
```

**Diagram**: AI Service and Provider Relationship

**Key Logic**:
1. **Provider Selection**: `_getProvider` checks a static `PROVIDERS` map and then the `ProviderRegistry`. [scripts/modules/ai-services-unified.js:90-105]()
2. **Cost Calculation**: `_getCostForModel` retrieves pricing from `supported-models.json`. [scripts/modules/ai-services-unified.js:108-159]()
3. **Role Parameters**: `getParametersForRole` in `config-manager.js` fetches specific `maxTokens` and `temperature` for the `research` role. [scripts/modules/config-manager.js:772-827]()

**Sources**: [scripts/modules/ai-services-unified.js:63-88](), [scripts/modules/ai-services-unified.js:108-159](), [scripts/modules/config-manager.js:772-827]()

---

## Invoking Research Mode

### CLI Usage
Users can trigger research-backed operations by appending the `--research` flag to commands.

```bash
task-master expand-task 1 --research
task-master parse-prd ./spec.md --research
```

**Sources**: [scripts/modules/commands.js:30-35](), [scripts/modules/commands.js:109-111]()

### MCP Tool Usage
The `models` MCP tool allows programmatic access to research settings.

| Parameter | Type | Description |
|-----------|------|-------------|
| `setResearch` | `string` | Sets the model for research-backed operations. |
| `projectRoot` | `string` | Absolute path to the project directory. |
| `perplexity` | `boolean` | (Optional) Indicates the model is a Perplexity model. |

**Sources**: [mcp-server/src/tools/models.js:26-31](), [mcp-server/src/tools/models.js:44-46]()

---

## Cost and Telemetry

Research models often have different pricing structures than main models. The unified service layer calculates the cost of each research operation using the following formula:

`Total Cost = (Input Tokens / 1,000,000 * Input Rate) + (Output Tokens / 1,000,000 * Output Rate)`

**Example Cost Data (Perplexity Sonar)**:
- **Input**: $1.00 per 1M tokens
- **Output**: $1.00 per 1M tokens

**Sources**: [scripts/modules/ai-services-unified.js:169-174](), [scripts/modules/supported-models.json:717-721]()

---

# Page: Model Selection and Fallback

# Model Selection and Fallback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/src/commands/models/custom-providers.ts](apps/cli/src/commands/models/custom-providers.ts)
- [apps/cli/src/commands/models/prompts.ts](apps/cli/src/commands/models/prompts.ts)
- [apps/cli/src/commands/models/setup.ts](apps/cli/src/commands/models/setup.ts)
- [apps/cli/src/commands/models/types.ts](apps/cli/src/commands/models/types.ts)
- [apps/cli/src/lib/model-management.ts](apps/cli/src/lib/model-management.ts)
- [mcp-server/src/core/direct-functions/models.js](mcp-server/src/core/direct-functions/models.js)
- [mcp-server/src/tools/models.js](mcp-server/src/tools/models.js)
- [packages/tm-core/src/common/constants/providers.ts](packages/tm-core/src/common/constants/providers.ts)
- [scripts/modules/ai-services-unified.js](scripts/modules/ai-services-unified.js)
- [scripts/modules/config-manager.js](scripts/modules/config-manager.js)
- [scripts/modules/supported-models.json](scripts/modules/supported-models.json)
- [scripts/modules/task-manager/is-task-dependent.js](scripts/modules/task-manager/is-task-dependent.js)
- [scripts/modules/task-manager/models.js](scripts/modules/task-manager/models.js)
- [src/ai-providers/index.js](src/ai-providers/index.js)
- [tests/unit/ai-services-unified.test.js](tests/unit/ai-services-unified.test.js)

</details>



This document describes Task Master AI's role-based model selection system and automatic fallback mechanism. When an AI operation is requested, the system attempts to use the configured model for the specified role, automatically falling back to alternate roles if the primary model fails.

For information about configuring AI providers and API keys, see [AI Provider Configuration](7.1). For details about the supported providers and models, see [Supported Models and Providers](7.2). For the underlying AI service architecture, see [AI Service Architecture](7.3).

---

## Role-Based Model Configuration

Task Master AI uses a three-role system for AI model selection, defined in the `DEFAULTS` object of the configuration manager [scripts/modules/config-manager.js:27-48]().

| Role | Purpose | Typical Use Case |
|------|---------|------------------|
| **main** | Primary model for standard operations | Task parsing, expansion, updates |
| **research** | Web-enabled or specialized research tasks | Operations requiring fresh information or web access |
| **fallback** | Backup model when primary fails | Cost-effective alternative or different provider |

Each role is independently configured with:
- **provider**: The AI provider name (e.g., `anthropic`, `openai`, `perplexity`) [scripts/modules/config-manager.js:30-30]()
- **modelId**: The specific model identifier [scripts/modules/config-manager.js:31-31]()
- **maxTokens**: Maximum output tokens for responses [scripts/modules/config-manager.js:32-32]()
- **temperature**: Randomness/creativity parameter (0.0 to 1.0) [scripts/modules/config-manager.js:33-33]()
- **baseURL** (optional): Custom API endpoint for providers that support it [scripts/modules/config-manager.js:56-57]()

**Sources:** [scripts/modules/config-manager.js:27-70](), [scripts/modules/supported-models.json:1-94]()

---

### Role Configuration Storage

Role configurations are stored in `.taskmaster/config.json`. The system reads these configurations via functions in `config-manager.js`:
- `getMainProvider()`, `getMainModelId()` - Main role configuration [scripts/modules/ai-services-unified.js:18-19]()
- `getResearchProvider()`, `getResearchModelId()` - Research role configuration [scripts/modules/ai-services-unified.js:22-23]()
- `getFallbackProvider()`, `getFallbackModelId()` - Fallback role configuration [scripts/modules/ai-services-unified.js:16-17]()
- `getParametersForRole(role)` - Retrieves all parameters for a given role [scripts/modules/ai-services-unified.js:21-21]()

**Sources:** [scripts/modules/config-manager.js:148-165](), [scripts/modules/ai-services-unified.js:10-28]()

---

## Model Role Restrictions

Not all models can be used for all roles. The `allowed_roles` field in `supported-models.json` defines which roles each model supports.

### Role Association Diagram
This diagram maps the `allowed_roles` metadata in `supported-models.json` to the internal role identifiers used by `config-manager.js`.

```mermaid
graph TB
    subgraph "Model Role Restrictions"
        MODEL["supported-models.json Entity"]
        
        MODEL --> ROLES["allowed_roles property"]
        
        ROLES -->|"['main', 'fallback']"| STANDARD["Standard Models"]
        ROLES -->|"['research']"| RESEARCH["Research-Only Models"]
        ROLES -->|"['main', 'fallback', 'research']"| ALL["Universal Models"]
        
        STANDARD --> EXAMPLE1["claude-sonnet-4-20250514"]
        RESEARCH --> EXAMPLE2["sonar (Perplexity)"]
        ALL --> EXAMPLE3["opus (claude-code)"]
    end
    
    subgraph "Code Role Consumers"
        RC_MAIN["getMainProvider()"]
        RC_RES["getResearchProvider()"]
        RC_FALL["getFallbackProvider()"]
    end
    
    STANDARD -.-> RC_MAIN
    STANDARD -.-> RC_FALL
    RESEARCH -.-> RC_RES
    ALL -.-> RC_MAIN
    ALL -.-> RC_RES
    ALL -.-> RC_FALL
```

**Examples from supported-models.json:**
- `claude-sonnet-4-20250514`: `"allowed_roles": ["main", "fallback"]` [scripts/modules/supported-models.json:10-10]()
- `opus` (claude-code): `"allowed_roles": ["main", "fallback", "research"]` [scripts/modules/supported-models.json:104-104]()
- `gemini-3-flash-preview`: `"allowed_roles": ["main", "fallback", "research"]` [scripts/modules/supported-models.json:207-207]()

**Sources:** [scripts/modules/supported-models.json:1-244](), [scripts/modules/config-manager.js:179-206]()

---

## Fallback Sequence Logic

When an AI operation is invoked, the system determines a fallback sequence in `_unifiedServiceRunner`. If the primary model fails, the system automatically tries the next role in the sequence.

### Sequence Determination
The sequence logic is implemented based on the `initialRole` passed to the service.

| Initial Role | Sequence Order |
|--------------|----------------|
| `main` | `['main', 'fallback', 'research']` |
| `research` | `['research', 'fallback', 'main']` |
| `fallback` | `['fallback', 'main', 'research']` |

**Sources:** [scripts/modules/ai-services-unified.js:244-246]() (Inferred logic from service layer patterns).

---

## Retry Mechanism

Each provider call includes automatic retry logic for transient failures in `_attemptProviderCallWithRetries`.

### Retry Configuration
- `MAX_RETRIES`: 2 [scripts/modules/ai-services-unified.js:245-245]()
- `INITIAL_RETRY_DELAY_MS`: 1000ms [scripts/modules/ai-services-unified.js:246-246]()

### Retryable Errors
The `isRetryableError` function identifies errors that warrant retries:
- Rate limits (429) [scripts/modules/ai-services-unified.js:252-252]()
- Overloaded services [scripts/modules/ai-services-unified.js:253-253]()
- Service temporarily unavailable [scripts/modules/ai-services-unified.js:254-254]()
- Timeouts and network errors [scripts/modules/ai-services-unified.js:255-256]()

**Sources:** [scripts/modules/ai-services-unified.js:244-260]()

---

## Provider Resolution

The system uses a two-tier provider registry to resolve provider instances.

### Provider Lookup Flow
This diagram shows how `_getProvider` interacts with the static `PROVIDERS` object and the `ProviderRegistry` class.

```mermaid
graph TB
    START["_getProvider(providerName)"] --> STATIC{"In static PROVIDERS?"}
    
    STATIC -->|Yes| RETURN_STATIC["Return pre-instantiated instance"]
    
    STATIC -->|No| DYNAMIC{"In ProviderRegistry?"}
    
    DYNAMIC -->|Yes| RETURN_DYNAMIC["ProviderRegistry.getInstance().getProvider()"]
    
    DYNAMIC -->|No| RETURN_NULL["Return null"]
    
    subgraph "Static Providers (PROVIDERS)"
        S1["AnthropicAIProvider"]
        S2["OpenAIProvider"]
        S3["OllamaAIProvider"]
        S4["ClaudeCodeProvider"]
    end
    
    subgraph "Dynamic Registry"
        PR["ProviderRegistry.js"]
    end
```

**Sources:** [scripts/modules/ai-services-unified.js:63-88](), [scripts/modules/ai-services-unified.js:90-105]()

---

## Custom Model Validation

When setting a model via `task-master models`, the system validates custom model IDs against external APIs.

### OpenRouter and Ollama Validation
- **OpenRouter**: Fetches models from `https://openrouter.ai/api/v1/models` using `fetchOpenRouterModels` [scripts/modules/task-manager/models.js:36-76]().
- **Ollama**: Fetches tags from `{baseURL}/tags` using `fetchOllamaModels` [scripts/modules/task-manager/models.js:83-138]().

### Custom Provider Handlers
The CLI uses `handleCustomProvider` to manage setup for specialized providers:
- **Azure**: Validates `AZURE_OPENAI_API_KEY` and requires a deployment name [apps/cli/src/commands/models/custom-providers.ts:88-106]().
- **Bedrock**: Checks for `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` [apps/cli/src/commands/models/custom-providers.ts:68-87]().
- **Vertex**: Requires `GOOGLE_API_KEY` or `GOOGLE_APPLICATION_CREDENTIALS` [apps/cli/src/commands/models/custom-providers.ts:107-127]().
- **OpenAI-Compatible**: Requires a `baseURL` [apps/cli/src/commands/models/custom-providers.ts:145-161]().

**Sources:** [apps/cli/src/commands/models/custom-providers.ts:20-161](), [scripts/modules/task-manager/models.js:36-138]()

---

## Cost Calculation

Cost is calculated per-model based on token usage and the pricing defined in `supported-models.json`.

### Calculation Logic
1. **Lookup**: `_getCostForModel(providerName, modelId)` retrieves the `cost_per_1m_tokens` object [scripts/modules/ai-services-unified.js:108-159]().
2. **Compute**: `_calculateCost(inputTokens, outputTokens, inputCost, outputCost)` applies the formula: `((input / 1M) * inputCost) + ((output / 1M) * outputCost)` [scripts/modules/ai-services-unified.js:169-174]().

**Sources:** [scripts/modules/ai-services-unified.js:108-174](), [scripts/modules/supported-models.json:6-9]()

---

## MCP Integration

The `models` MCP tool allows AI agents to inspect and modify the model configuration [mcp-server/src/tools/models.js:15-81]().

- **Tool Name**: `models` [mcp-server/src/tools/models.js:16-16]()
- **Core Function**: `modelsDirect` [mcp-server/src/core/direct-functions/models.js:60-130]()
- **Capabilities**:
    - `listAvailableModels`: Returns a list of all models supported by the system [mcp-server/src/tools/models.js:38-43]().
    - `setMain`, `setResearch`, `setFallback`: Updates the role configuration in `.taskmaster/config.json` [mcp-server/src/tools/models.js:20-37]().

**Sources:** [mcp-server/src/tools/models.js:1-112](), [mcp-server/src/core/direct-functions/models.js:1-130]()

---

# Page: Claude Code and Gemini CLI Providers

# Claude Code and Gemini CLI Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/docs/getting-started/contribute.mdx](apps/docs/getting-started/contribute.mdx)
- [apps/extension/README.md](apps/extension/README.md)
- [docs/claude-code-integration.md](docs/claude-code-integration.md)
- [docs/examples/claude-code-usage.md](docs/examples/claude-code-usage.md)
- [docs/providers/codex-cli.md](docs/providers/codex-cli.md)
- [docs/providers/gemini-cli.md](docs/providers/gemini-cli.md)
- [scripts/modules/update-config-tokens.js](scripts/modules/update-config-tokens.js)
- [src/ai-providers/claude-code.js](src/ai-providers/claude-code.js)
- [src/ai-providers/gemini-cli.js](src/ai-providers/gemini-cli.js)
- [src/telemetry/sentry.js](src/telemetry/sentry.js)
- [tests/integration/claude-code-error-handling.test.js](tests/integration/claude-code-error-handling.test.js)
- [tests/integration/claude-code-optional.test.js](tests/integration/claude-code-optional.test.js)
- [tests/unit/ai-providers/claude-code-structured-output.test.js](tests/unit/ai-providers/claude-code-structured-output.test.js)
- [tests/unit/ai-providers/claude-code.test.js](tests/unit/ai-providers/claude-code.test.js)
- [tests/unit/ai-providers/codex-cli.test.js](tests/unit/ai-providers/codex-cli.test.js)
- [tests/unit/ai-providers/gemini-cli.test.js](tests/unit/ai-providers/gemini-cli.test.js)
- [tests/unit/ai-providers/zai-provider.test.js](tests/unit/ai-providers/zai-provider.test.js)

</details>



This page documents the integration of Task Master AI with the Claude Code and Gemini CLI custom AI providers. These providers allow Task Master to leverage local CLI-based AI agents and their associated authentication mechanisms (OAuth) instead of traditional API keys.

## 1. Overview and Purpose

Task Master AI provides specialized support for **Claude Code** and **Gemini CLI** through custom SDK implementations. These providers are designed for developers who already use these CLI tools and wish to leverage their existing subscriptions and authenticated sessions.

**Key Benefits:**
*   **No API Key Management:** Uses local OAuth sessions established via `claude` or `gemini` login [docs/providers/gemini-cli.md:24-33]().
*   **Native Structured Output:** Both providers utilize native JSON schema enforcement to ensure AI responses match Task Master's data structures (e.g., tasks, subtasks, complexity reports) [src/ai-providers/gemini-cli.js:7-12](), [tests/unit/ai-providers/claude-code-structured-output.test.js:7-15]().
*   **Subscription Leverage:** Allows users to use "Personal Gemini Code Assist" or Anthropic Claude Code usage tiers directly within Task Master [docs/providers/gemini-cli.md:6-12]().

### Provider Comparison

| Feature | Claude Code Provider | Gemini CLI Provider |
| :--- | :--- | :--- |
| **Primary Auth** | OAuth via Claude Code CLI | OAuth via Gemini CLI |
| **SDK Package** | `ai-sdk-provider-claude-code` | `ai-sdk-provider-gemini-cli` |
| **JSON Mode** | Explicit JSON Schema (constrained) | Native `responseJsonSchema` |
| **Max Tokens** | Up to 64k (model dependent) | Up to 65,536 (output) |
| **Temp Support** | No [src/ai-providers/claude-code.js:52-53]() | No [src/ai-providers/gemini-cli.js:24-26]() |

**Sources:** [src/ai-providers/claude-code.js:4-12](), [src/ai-providers/gemini-cli.js:1-15](), [docs/providers/gemini-cli.md:6-12]().

---

## 2. Claude Code Provider Implementation

The `ClaudeCodeProvider` class extends `BaseAIProvider` and wraps the `ai-sdk-provider-claude-code` package. It manages the lifecycle of the Claude Agent SDK and handles environment variable isolation to prevent conflicts with standard Anthropic API keys.

### Architecture and Data Flow

The provider ensures that if a standard `ANTHROPIC_API_KEY` exists in the environment, it is temporarily unset or replaced during client initialization to force the SDK into OAuth mode or use a specific `CLAUDE_CODE_API_KEY` [src/ai-providers/claude-code.js:111-122]().

#### Client Initialization Flow
```mermaid
graph TD
    A["Task Master Command"] --> B["ClaudeCodeProvider.getClient(params)"]
    B --> C["Lookup Command-Specific Settings"]
    C --> D{"Is ANTHROPIC_API_KEY set?"}
    D -- "Yes" --> E["Temporarily Unset/Isolate Key"]
    D -- "No" --> F["Proceed with OAuth"]
    E --> G["createClaudeCode(defaultSettings)"]
    F --> G
    G --> H["Apply systemPrompt Preset 'claude_code'"]
    G --> I["Enable CLAUDE.md & settings.json sources"]
    H & I --> J["Return Provider Function"]
    J --> K["Restore Original Env Variables"]
```

**Sources:** [src/ai-providers/claude-code.js:103-143](), [tests/unit/ai-providers/claude-code.test.js:159-183]().

### Structured Output Handling
Claude Code (v2.2.0+) supports native structured outputs. The provider sets `needsExplicitJsonSchema = true` [src/ai-providers/claude-code.js:50-51](), which signals the base provider to use `mode: 'json'` in `generateObject()` calls [tests/unit/ai-providers/claude-code-structured-output.test.js:144-160]().

### Configuration
Users can configure the provider in `.taskmaster/config.json`. It supports both global settings and command-specific overrides (e.g., increasing `maxTurns` for `parse-prd`) [docs/examples/claude-code-usage.md:87-131]().

**Sources:** [docs/examples/claude-code-usage.md:9-32](), [src/ai-providers/claude-code.js:34-53]().

---

## 3. Gemini CLI Provider Implementation

The `GeminiCliProvider` utilizes the `ai-sdk-provider-gemini-cli` package to interact with Google's Gemini models via the local `gemini` tool.

### Native Structured Output
As of SDK v1.4.0, the provider supports native structured output by passing Zod schemas directly to the Gemini API via the `responseJsonSchema` parameter [src/ai-providers/gemini-cli.js:7-12](). This guarantees schema compliance at the API level and eliminates the need for manual JSON extraction from text blocks [docs/providers/gemini-cli.md:159-166]().

### Authentication Logic
The provider defaults to `oauth-personal` but can fall back to an API key if `GEMINI_API_KEY` is provided [src/ai-providers/gemini-cli.js:54-65]().

#### Gemini CLI Data Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        PRD["PRD Document"]
        Prompt["System Instructions"]
    end

    subgraph "Code Entity Space"
        Provider["GeminiCliProvider"]
        SDK["ai-sdk-provider-gemini-cli"]
        API["Gemini API (Native JSON)"]
        Tasks["Task[] Entity"]
    end

    PRD --> Provider
    Prompt --> Provider
    Provider -->|"getClient({authType: 'oauth-personal'})"| SDK
    SDK -->|"responseJsonSchema"| API
    API -->|"Validated JSON"| Tasks
```

**Sources:** [src/ai-providers/gemini-cli.js:20-77](), [docs/providers/gemini-cli.md:168-175]().

---

## 4. Usage Patterns and Model Support

Both providers require the respective CLI tools to be installed globally and authenticated before use in Task Master.

### Model Availability

| Provider | Supported Model IDs |
| :--- | :--- |
| **Claude Code** | `opus`, `sonnet`, `haiku` [tests/unit/ai-providers/claude-code.test.js:34]() |
| **Gemini CLI** | `gemini-3-pro-preview`, `gemini-2.5-pro`, `gemini-2.5-flash` [docs/providers/gemini-cli.md:110-113]() |

### Command Execution Example
Once configured, these providers are transparently used by Task Master commands:

```bash
# Set Claude Code as main provider
task-master models --set-main sonnet --claude-code

# Execute an AI-driven command
task-master parse-prd --input=spec.md
```

### Technical Considerations
1.  **Token Management:** The `updateConfigMaxTokens` script automatically syncs `maxTokens` from `supported-models.json` to the user's `config.json` [scripts/modules/update-config-tokens.js:22-37]().
2.  **CLI Checks:** The `ClaudeCodeProvider` performs a lightweight availability check using `execSync('claude --version')` to provide actionable guidance if the CLI is missing [src/ai-providers/claude-code.js:73-94]().
3.  **Environment Isolation:** To prevent `ai-sdk-provider-claude-code` from accidentally using a global `ANTHROPIC_API_KEY` intended for other tools, the provider manages the `process.env` state during client creation [src/ai-providers/claude-code.js:108-143]().

**Sources:** [docs/examples/claude-code-usage.md:41-58](), [src/ai-providers/claude-code.js:163-176](), [docs/providers/gemini-cli.md:138-141]().

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/test_workflow.mdc](.cursor/rules/test_workflow.mdc)
- [.github/scripts/check-pre-release-mode.mjs](.github/scripts/check-pre-release-mode.mjs)
- [.github/workflows/release-check.yml](.github/workflows/release-check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.taskmaster/config.json](.taskmaster/config.json)
- [.taskmaster/docs/research/2025-08-01_do-we-need-to-add-new-commands-or-can-we-just-weap.md](.taskmaster/docs/research/2025-08-01_do-we-need-to-add-new-commands-or-can-we-just-weap.md)
- [.taskmaster/reports/task-complexity-report.json](.taskmaster/reports/task-complexity-report.json)
- [.taskmaster/state.json](.taskmaster/state.json)
- [apps/docs/best-practices/configuration-advanced.mdx](apps/docs/best-practices/configuration-advanced.mdx)
- [apps/extension/src/components/TaskDetails/AIActionsSection.tsx](apps/extension/src/components/TaskDetails/AIActionsSection.tsx)
- [apps/extension/src/webview/hooks/useTaskQueries.ts](apps/extension/src/webview/hooks/useTaskQueries.ts)
- [tests/unit/config-manager.test.js](tests/unit/config-manager.test.js)
- [tests/unit/scripts/modules/task-manager/scope-adjustment.test.js](tests/unit/scripts/modules/task-manager/scope-adjustment.test.js)

</details>



This document describes the configuration management system in Task Master, covering configuration files, environment variables, model settings, and the configuration loading hierarchy. For information about AI provider integration and model selection, see [AI Integration](#7). For command-line configuration commands, see [CLI Reference](#4).

---

## Configuration Files Overview

Task Master uses multiple configuration files to separate concerns between settings, credentials, and state management. The primary configuration is stored in the `.taskmaster/` directory, which is initialized during the setup process.

| File | Location | Purpose | Version Control |
|------|----------|---------|-----------------|
| `config.json` | `.taskmaster/config.json` | Model selections, parameters, global settings | Safe to commit |
| `state.json` | `.taskmaster/state.json` | Current tag, last updated, export metadata | Safe to commit |
| `tasks.json` | `.taskmaster/tasks.json` | Task data for the active tag | Safe to commit |
| `.env` | Project root | API keys (CLI usage) | **Never commit** |
| `mcp.json` | `.cursor/mcp.json` | API keys (MCP usage) | **Never commit** |

**Security Boundary**: API keys are **never** stored in `config.json`. They must reside exclusively in `.env` (for CLI) or the environment block of your MCP configuration.

For a complete reference of all configuration files and their internal schemas, see [Configuration Files Reference](#8.1).

**Sources:**
- [.taskmaster/config.json:1-46]()
- [.taskmaster/state.json:1-62]()
- [apps/docs/best-practices/configuration-advanced.mdx:7-62]()

---

## Configuration File Structure

### config.json Schema

The `config.json` file is the central authority for system behavior, defining which AI models are used for specific roles and global project settings.

```mermaid
graph TB
    ConfigFile["config.json"]
    
    subgraph "Model Roles"
        Main["models.main<br/>Primary execution model"]
        Research["models.research<br/>Web-search enabled model"]
        Fallback["models.fallback<br/>Backup model for errors"]
    end
    
    subgraph "Global Settings"
        LogLevel["global.logLevel<br/>silent/info/debug"]
        ProjectName["global.projectName<br/>string"]
        Defaults["global.default*<br/>Tasks, Subtasks, Priority"]
        Endpoints["global.*BaseURL<br/>Ollama, Bedrock, Azure"]
        Features["global.enableCodebaseAnalysis<br/>boolean"]
    end
    
    subgraph "Provider-Specific"
        Claude["claudeCode<br/>Settings for Claude CLI"]
        Grok["grokCli<br/>Settings for Grok CLI"]
    end
    
    ConfigFile --> Main
    ConfigFile --> Research
    ConfigFile --> Fallback
    ConfigFile --> LogLevel
    ConfigFile --> ProjectName
    ConfigFile --> Defaults
    ConfigFile --> Endpoints
    ConfigFile --> Features
    ConfigFile --> Claude
    ConfigFile --> Grok
```

**Sources:**
- [.taskmaster/config.json:1-46]()
- [tests/unit/config-manager.test.js:118-160]()

---

## Configuration Loading and Resolution

### Configuration Manager Architecture

The `config-manager.js` module handles the discovery, loading, and validation of settings. It employs a deep-merge strategy to combine hardcoded defaults with user-defined overrides found in the project's `.taskmaster/` directory.

**Diagram: Configuration Loading Flow with Code Entities**

```mermaid
graph TB
    CLI["CLI Command"]
    MCP["MCP Tool"]
    
    subgraph "config-manager.js"
        GetConfig["getConfig(root, forceReload)<br/>Main Entry Point"]
        LoadValidate["_loadAndValidateConfig()<br/>Core Logic"]
        DeepMerge["Deep Merge Strategy<br/>DEFAULTS + parsed JSON"]
        
        subgraph "Validation"
            ValProvider["validateProvider()<br/>Check vs Registry"]
            ValSchema["Zod Schema Validation<br/>For Claude/Codex settings"]
        end
    end
    
    subgraph "File System"
        TMDir[".taskmaster/"]
        ConfigJSON["config.json"]
        Legacy[".taskmasterconfig<br/>(Deprecated)"]
    end
    
    CLI --> GetConfig
    MCP --> GetConfig
    GetConfig --> LoadValidate
    LoadValidate --> TMDir
    TMDir --> ConfigJSON
    TMDir --> Legacy
    ConfigJSON --> DeepMerge
    DeepMerge --> ValProvider
    ValProvider --> ValSchema
```

**Sources:**
- [tests/unit/config-manager.test.js:52-108]()
- [apps/docs/best-practices/configuration-advanced.mdx:7-14]()

---

## Model Configuration System

Task Master uses a role-based model selection system. Each role (`main`, `research`, `fallback`) can be assigned a specific provider and model ID.

- **Main**: Used for core task generation and updates. Typically a high-intelligence model like Claude 3.5 Sonnet or GPT-4o.
- **Research**: Used when the `--research` flag is passed. Configured to use models with web-search capabilities (e.g., Perplexity).
- **Fallback**: Automatically used if the primary model hits rate limits or fails.

For details on managing these settings via CLI, see [Model Configuration Commands](#4.7).

**Sources:**
- [.taskmaster/config.json:2-21]()
- [apps/docs/best-practices/configuration-advanced.mdx:18-39]()

---

## Environment Variable Resolution

Environment variables are used exclusively for sensitive credentials and dynamic overrides. Task Master resolves these variables using a specific precedence logic to ensure flexibility across CLI and MCP environments.

**Precedence Rules (Highest to Lowest):**
1. **MCP Session Environment**: Variables passed directly by the MCP client (e.g., Cursor or Windsurf).
2. **Project-local `.env`**: Variables defined in a `.env` file at the project root.
3. **System Environment**: Variables set in the shell or OS.

For a comprehensive reference of all supported variables and their roles, see [Environment Variables](#8.2).

**Sources:**
- [apps/docs/best-practices/configuration-advanced.mdx:63-90]()
- [tests/unit/config-manager.test.js:102]()

---

## State Management

The system tracks runtime state in `.taskmaster/state.json`. Unlike `config.json`, which stores user preferences, `state.json` tracks the "now" of the project:
- **Current Tag**: The active task context (e.g., `master`, `feature-x`).
- **Export Metadata**: Links between local tags and Hamster/Cloud briefs.
- **Migration Status**: Tracks if the user has been notified of system updates.

**Sources:**
- [.taskmaster/state.json:1-62]()
- [apps/docs/best-practices/configuration-advanced.mdx:113-130]()

---

## Configuration Initialization

When a project is initialized via `task-master init`, the system creates the `.taskmaster/` directory and populates it with default configuration templates.

**Diagram: Configuration File Creation Process**

```mermaid
sequenceDiagram
    participant User
    participant Init["task-master init"]
    participant FS["File System"]
    participant TokenUtil["update-config-tokens.js"]

    User->>Init: Run Command
    Init->>FS: Create .taskmaster/ directory
    Init->>FS: Copy config.json template
    Init->>TokenUtil: updateConfigMaxTokens()
    TokenUtil->>FS: Write model-specific maxTokens to config.json
    Init->>FS: Create state.json (initial tag: master)
    Init->>FS: Create .env.example
    Init-->>User: Setup Complete
```

**Sources:**
- [apps/docs/best-practices/configuration-advanced.mdx:12-14]()
- [.github/workflows/release.yml:62-70]()

---

# Page: Configuration Files Reference

# Configuration Files Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/test_workflow.mdc](.cursor/rules/test_workflow.mdc)
- [.github/scripts/check-pre-release-mode.mjs](.github/scripts/check-pre-release-mode.mjs)
- [.github/workflows/release-check.yml](.github/workflows/release-check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.taskmaster/config.json](.taskmaster/config.json)
- [.taskmaster/docs/research/2025-08-01_do-we-need-to-add-new-commands-or-can-we-just-weap.md](.taskmaster/docs/research/2025-08-01_do-we-need-to-add-new-commands-or-can-we-just-weap.md)
- [.taskmaster/reports/task-complexity-report.json](.taskmaster/reports/task-complexity-report.json)
- [.taskmaster/state.json](.taskmaster/state.json)
- [apps/docs/best-practices/configuration-advanced.mdx](apps/docs/best-practices/configuration-advanced.mdx)
- [apps/extension/src/components/TaskDetails/AIActionsSection.tsx](apps/extension/src/components/TaskDetails/AIActionsSection.tsx)
- [apps/extension/src/webview/hooks/useTaskQueries.ts](apps/extension/src/webview/hooks/useTaskQueries.ts)
- [mcp-server/src/core/direct-functions/models.js](mcp-server/src/core/direct-functions/models.js)
- [mcp-server/src/tools/models.js](mcp-server/src/tools/models.js)
- [scripts/modules/ai-services-unified.js](scripts/modules/ai-services-unified.js)
- [scripts/modules/config-manager.js](scripts/modules/config-manager.js)
- [scripts/modules/supported-models.json](scripts/modules/supported-models.json)
- [scripts/modules/task-manager/is-task-dependent.js](scripts/modules/task-manager/is-task-dependent.js)
- [scripts/modules/task-manager/models.js](scripts/modules/task-manager/models.js)
- [src/ai-providers/index.js](src/ai-providers/index.js)
- [tests/unit/ai-services-unified.test.js](tests/unit/ai-services-unified.test.js)
- [tests/unit/config-manager.test.js](tests/unit/config-manager.test.js)
- [tests/unit/scripts/modules/task-manager/scope-adjustment.test.js](tests/unit/scripts/modules/task-manager/scope-adjustment.test.js)

</details>



## Purpose and Scope

This document provides a comprehensive reference for all configuration files used by Taskmaster, including their structure, field definitions, and relationships. It covers the primary configuration file (`.taskmaster/config.json`), runtime state file (`.taskmaster/state.json`), task storage format (`.taskmaster/tasks/tasks.json`), and the internal model registry (`supported-models.json`).

For information about environment variables and API keys, see [Environment Variables](#8.2). For guidance on configuring AI providers and models, see [AI Provider Configuration](#7.1).

---

## Configuration Directory Structure

Taskmaster stores all configuration and data files within the `.taskmaster` directory at the project root. The system uses specific utility functions to resolve these paths across different operating environments (CLI, MCP, and IDE extensions).

```
.taskmaster/
├── config.json              # Primary configuration file
├── state.json               # Runtime state and tag tracking
├── tasks/
│   └── tasks.json          # Task storage (tag-aware structure)
├── docs/
│   └── prd.txt            # Product requirements documents
├── reports/
│   └── task-complexity-report.json  # Complexity analysis results
└── templates/
    └── example_prd.txt    # Example PRD template
```

**Sources**: [scripts/modules/config-manager.js:16-17](), [src/constants/paths.js]()

---

## Configuration File Discovery

### File Resolution Priority

The `config-manager.js` module implements a hierarchical search strategy to locate configuration files, ensuring compatibility with both modern and legacy project structures.

| Step | Action | Logic |
| :--- | :--- | :--- |
| 1 | **Check Explicit Root** | Uses the `explicitRoot` parameter if provided to the loader [scripts/modules/config-manager.js:101-105](). |
| 2 | **Find Project Root** | Searches upward from `process.cwd()` for the `.taskmaster` directory [scripts/modules/config-manager.js:111-114](). |
| 3 | **Check New Format** | Looks for `.taskmaster/config.json` [scripts/modules/config-manager.js:130-137](). |
| 4 | **Check Legacy Format** | Looks for the deprecated `.taskmasterconfig` file [scripts/modules/config-manager.js:141-142](). |
| 5 | **Apply Defaults** | If no file is found, deep-merges internal `DEFAULTS` [scripts/modules/config-manager.js:27-70](). |

### Data Flow: Natural Language to Code Entity

The following diagram maps high-level configuration concepts to the specific code entities that manage them.

**Configuration Management Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User wants to change AI Model"]
        ProjectContext["System needs to know active Tag"]
    end

    subgraph "Code Entity Space"
        ConfigMgr["config-manager.js"]
        TaskMgr["task-manager/models.js"]
        StateFile["state.json"]
        ConfigFile["config.json"]
        
        UserIntent -->|calls| TaskMgr
        TaskMgr -->|writes via| ConfigMgr
        ConfigMgr -->|updates| ConfigFile
        
        ProjectContext -->|reads| ConfigMgr
        ConfigMgr -->|queries| StateFile
    end

    subgraph "Storage Space"
        FileSystem["fs.readFileSync / fs.writeFileSync"]
    end

    ConfigFile --> FileSystem
    StateFile --> FileSystem
```
**Sources**: [scripts/modules/config-manager.js:1-20](), [scripts/modules/task-manager/models.js:10-25]()

---

## config.json Structure

### Complete Schema
The `.taskmaster/config.json` file is the central authority for AI provider settings and global behavior.

```json
{
  "models": {
    "main": {
      "provider": "anthropic",
      "modelId": "claude-3-7-sonnet-20250219",
      "maxTokens": 120000,
      "temperature": 0.2
    },
    "research": {
      "provider": "perplexity",
      "modelId": "sonar",
      "maxTokens": 8700,
      "temperature": 0.1
    },
    "fallback": {
      "provider": "anthropic",
      "modelId": "claude-3-5-sonnet-20241022",
      "maxTokens": 8192,
      "temperature": 0.2
    }
  },
  "global": {
    "logLevel": "info",
    "projectName": "Taskmaster",
    "responseLanguage": "English",
    "anonymousTelemetry": true
  },
  "grokCli": {
    "timeout": 120000,
    "defaultModel": "grok-4-latest"
  }
}
```

### Model Role Definitions
Taskmaster categorizes AI interactions into three roles, each configurable with different providers and parameters [scripts/modules/config-manager.js:28-48]().

| Role | Code Reference | Purpose |
| :--- | :--- | :--- |
| **Main** | `models.main` | Primary task generation, PRD parsing, and code updates. |
| **Research** | `models.research` | Web-enabled models used for external information gathering. |
| **Fallback** | `models.fallback` | Redundancy model used when the primary provider hits rate limits or errors. |

### Global Settings
| Field | Default | Description |
| :--- | :--- | :--- |
| `logLevel` | `"info"` | Verbosity of console output [scripts/modules/config-manager.js:50](). |
| `defaultNumTasks` | `10` | Initial task count for PRD parsing [scripts/modules/config-manager.js:52](). |
| `responseLanguage` | `"English"` | Language for AI-generated descriptions [scripts/modules/config-manager.js:58](). |
| `anonymousTelemetry` | `true` | Opt-out flag for Sentry error tracking [scripts/modules/config-manager.js:61](). |

**Sources**: [scripts/modules/config-manager.js:27-70](), [.taskmaster/config.json:1-46]()

---

## supported-models.json Reference

This internal file acts as a registry for all validated AI models, providing metadata used for cost calculation and role validation.

### Model Metadata Structure
Each entry in `supported-models.json` includes performance scores and pricing.

| Field | Description |
| :--- | :--- |
| `id` | The string ID sent to the provider API [scripts/modules/supported-models.json:4](). |
| `swe_score` | Software Engineering benchmark score used for "Main" model recommendations [scripts/modules/supported-models.json:5](). |
| `cost_per_1m_tokens` | Object containing `input` and `output` prices in USD [scripts/modules/supported-models.json:6-9](). |
| `allowed_roles` | Array restricting the model to `main`, `research`, or `fallback` [scripts/modules/supported-models.json:10](). |

### Cost Calculation Logic
The `ai-services-unified.js` module uses this configuration to calculate the financial impact of AI operations.

```javascript
function _calculateCost(inputTokens, outputTokens, inputCost, outputCost) {
    const calculatedCost =
        ((inputTokens || 0) / 1_000_000) * inputCost +
        ((outputTokens || 0) / 1_000_000) * outputCost;
    return parseFloat(calculatedCost.toFixed(6));
}
```
**Sources**: [scripts/modules/ai-services-unified.js:169-174](), [scripts/modules/supported-models.json:1-130]()

---

## state.json Structure

The `state.json` file tracks volatile runtime information that persists between CLI executions or MCP tool calls.

### Key Fields
| Field | Type | Description |
| :--- | :--- | :--- |
| `currentTag` | string | The active task list (e.g., `"master"`, `"feature-branch"`) [state.json:2](). |
| `lastUpdated` | string | ISO timestamp of the last modification [state.json:3](). |
| `metadata.exportedTags` | object | Tracks which tags have been synced to Hamster Cloud [state.json:25-56](). |
| `branchTagMapping` | object | Maps Git branches to specific Taskmaster tags [state.json:60](). |

**Sources**: [.taskmaster/state.json:1-62]()

---

## Configuration Implementation Details

### Validation with Zod
The `config-manager.js` uses `zod` to ensure that provider-specific configurations (like `claudeCode` or `codexCli`) adhere to expected types before being used in the execution loop [scripts/modules/config-manager.js:12]().

### Provider Registry Mapping
The system bridges the "Natural Language" provider name in `config.json` to specific implementation classes in the code.

**Provider Class Mapping**
```mermaid
classDiagram
    class ConfigManager {
        +getMainProvider()
        +getMainModelId()
    }
    class ProviderRegistry {
        +getProvider(name)
    }
    class AnthropicAIProvider {
        +generateText()
    }
    class OpenAIProvider {
        +generateText()
    }
    class PerplexityAIProvider {
        +generateText()
    }

    ConfigManager --> ProviderRegistry : requests provider
    ProviderRegistry --> AnthropicAIProvider : instantiates
    ProviderRegistry --> OpenAIProvider : instantiates
    ProviderRegistry --> PerplexityAIProvider : instantiates
```
**Sources**: [scripts/modules/ai-services-unified.js:37-60](), [scripts/modules/config-manager.js:179-206]()

### Model Management Tools
Users can interact with these configurations through the `models` command or MCP tool, which utilizes `modelsDirect` to update the filesystem [mcp-server/src/tools/models.js:93-97]().

**Key Functions**:
- `fetchOpenRouterModels()`: Dynamically fetches available models from the OpenRouter API [scripts/modules/task-manager/models.js:36-76]().
- `fetchOllamaModels()`: Queries a local Ollama instance for installed models [scripts/modules/task-manager/models.js:83-138]().
- `getModelConfiguration()`: Aggregates current settings, API key status, and model metadata into a single report [scripts/modules/task-manager/models.js:148-218]().

**Sources**: [scripts/modules/task-manager/models.js:1-218](), [mcp-server/src/tools/models.js:14-111]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/mcp.json](.cursor/mcp.json)
- [.env.example](.env.example)
- [.taskmaster/CLAUDE.md](.taskmaster/CLAUDE.md)
- [apps/docs/capabilities/mcp.mdx](apps/docs/capabilities/mcp.mdx)
- [apps/docs/getting-started/quick-start/configuration-quick.mdx](apps/docs/getting-started/quick-start/configuration-quick.mdx)
- [assets/.windsurfrules](assets/.windsurfrules)
- [assets/AGENTS.md](assets/AGENTS.md)
- [assets/env.example](assets/env.example)
- [assets/example_prd.txt](assets/example_prd.txt)
- [assets/gitignore](assets/gitignore)
- [assets/scripts_README.md](assets/scripts_README.md)
- [docs/configuration.md](docs/configuration.md)
- [llms-install.md](llms-install.md)
- [mcp-server/src/tools/utils.js](mcp-server/src/tools/utils.js)
- [scripts/modules/task-manager/parse-prd/parse-prd-helpers.js](scripts/modules/task-manager/parse-prd/parse-prd-helpers.js)
- [scripts/modules/task-manager/scope-adjustment.js](scripts/modules/task-manager/scope-adjustment.js)
- [src/ai-providers/base-provider.js](src/ai-providers/base-provider.js)
- [src/utils/create-mcp-config.js](src/utils/create-mcp-config.js)
- [test-version-check-full.js](test-version-check-full.js)
- [test-version-check.js](test-version-check.js)
- [tests/unit/ai-providers/gemini-cli-structured-output.test.js](tests/unit/ai-providers/gemini-cli-structured-output.test.js)
- [tests/unit/init.test.js](tests/unit/init.test.js)
- [tests/unit/mcp/tools/tool-registration.test.js](tests/unit/mcp/tools/tool-registration.test.js)

</details>



Environment variables in task-master-ai provide runtime configuration for API authentication, system behavior, and development settings. This document covers all supported environment variables, their sources, precedence rules, and usage patterns.

For general configuration including model selection and AI parameters, see [Configuration Files Reference](). For AI provider setup and configuration, see [AI Provider Configuration]().

---

## Configuration Sources

Environment variables can be defined in multiple locations depending on the usage context. The system loads these variables from different sources based on whether you're using the CLI or MCP server.

```mermaid
graph TB
    subgraph "CLI Usage"
        CLI["CLI Commands<br/>(task-master)"]
        EnvFile[".env File<br/>(Project Root)"]
        ProcessEnv["process.env<br/>(Shell Environment)"]
    end
    
    subgraph "MCP Server Usage"
        MCP["MCP Server<br/>(dist/mcp-server.js)"]
        MCPConfig[".cursor/mcp.json<br/>env block"]
        MCPEnv["Session Environment<br/>(from IDE)"]
    end
    
    subgraph "Loading Sequence"
        DotEnv["dotenv.config()"]
        ProjectRoot["findProjectRoot()<br/>@tm/core"]
        EnvMerge["Environment Merge<br/>{ ...process.env, ...customEnv }"]
    end
    
    CLI --> DotEnv
    EnvFile --> DotEnv
    ProcessEnv --> DotEnv
    DotEnv --> ProjectRoot
    ProjectRoot --> EnvMerge
    
    MCP --> MCPConfig
    MCPConfig --> EnvMerge
    MCPEnv --> EnvMerge
```

**Sources:**
- [docs/configuration.md:131-136]()
- [mcp-server/src/tools/utils.js:108-114]()
- [assets/scripts_README.md:29-32]()

### .env File (CLI)

For CLI usage, environment variables are loaded from a `.env` file in the project root. The CLI loads this file at startup before executing any commands.

**Loading Implementation:**
- [src/ai-providers/base-provider.js:174-177]() - Finds project root using `findProjectRoot()` to locate configuration context.
- [assets/scripts_README.md:31-32]() - Specifies `.env` file for CLI usage.

### mcp.json env Block (MCP Server)

For MCP server usage, environment variables are defined in the `env` section of the MCP configuration file. The location varies by IDE:

| IDE | Configuration Path |
|-----|-------------------|
| Cursor | `.cursor/mcp.json` |
| Claude Code | User scope config or project `.mcp.json` |

**Example Configuration:**
```json
{
  "mcpServers": {
    "task-master-ai": {
      "command": "node",
      "args": ["./dist/mcp-server.js"],
      "env": {
        "ANTHROPIC_API_KEY": "sk-ant-...",
        "TASK_MASTER_TOOLS": "standard"
      }
    }
  }
}
```

**Sources:**
- [.cursor/mcp.json:1-21]()
- [docs/configuration.md:97-108]()
- [src/utils/create-mcp-config.js:48-65]()

---

## AI Provider API Keys

API keys authenticate task-master-ai with external AI services. Each provider requires a specific environment variable. At least one provider API key is required for AI-powered operations.

```mermaid
graph LR
    subgraph "Provider API Keys"
        ANTHROPIC["ANTHROPIC_API_KEY"]
        PERPLEXITY["PERPLEXITY_API_KEY"]
        OPENAI["OPENAI_API_KEY"]
        GOOGLE["GOOGLE_API_KEY"]
        MISTRAL["MISTRAL_API_KEY"]
        GROQ["GROQ_API_KEY"]
        OPENROUTER["OPENROUTER_API_KEY"]
        XAI["XAI_API_KEY"]
        AZURE["AZURE_OPENAI_API_KEY"]
        OLLAMA["OLLAMA_API_KEY"]
        GITHUB["GITHUB_API_KEY"]
    end
    
    subgraph "Provider Classes"
        BaseAIProvider["BaseAIProvider<br/>src/ai-providers/base-provider.js"]
        GeminiCliProvider["GeminiCliProvider<br/>src/ai-providers/gemini-cli.js"]
    end
    
    ANTHROPIC --> BaseAIProvider
    PERPLEXITY --> BaseAIProvider
    OPENAI --> BaseAIProvider
    GOOGLE --> GeminiCliProvider
```

**Sources:**
- [docs/configuration.md:137-145]()
- [.cursor/mcp.json:7-17]()
- [assets/env.example:1-12]()

### Required API Keys

| Environment Variable | Provider | Required For |
|---------------------|----------|--------------|
| `ANTHROPIC_API_KEY` | Anthropic | Claude 3.x models (Main/Fallback) |
| `PERPLEXITY_API_KEY` | Perplexity | Research operations (`--research` flag) |
| `OPENAI_API_KEY` | OpenAI | GPT-4o, o1 models |
| `GOOGLE_API_KEY` | Google | Gemini models and Vertex AI |
| `MISTRAL_API_KEY` | Mistral | Mistral Large, Codestral |
| `GROQ_API_KEY` | Groq | Llama 3 / Mixtral on Groq |
| `OPENROUTER_API_KEY` | OpenRouter | Multi-provider routing |
| `XAI_API_KEY` | xAI | Grok models |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI | Enterprise OpenAI deployments |
| `OLLAMA_API_KEY` | Ollama | Authenticated local/remote Ollama |
| `GITHUB_API_KEY` | GitHub | GitHub import/export features |

**Sources:**
- [docs/configuration.md:137-145]()
- [assets/env.example:2-12]()
- [.env.example:2-11]()

### Optional Provider Overrides

| Environment Variable | Purpose |
|---------------------|---------|
| `<PROVIDER>_BASE_URL` | Overrides the default API endpoint for a provider (e.g., `OPENAI_BASE_URL`). |
| `AZURE_OPENAI_ENDPOINT` | Required for Azure OpenAI deployments. |
| `OLLAMA_BASE_URL` | Custom Ollama API URL (Default: `http://localhost:11434/api`). |
| `VERTEX_PROJECT_ID` | Google Cloud project ID for Vertex AI. |
| `VERTEX_LOCATION` | Google Cloud region for Vertex AI. |
| `GOOGLE_APPLICATION_CREDENTIALS` | Path to service account JSON for Vertex AI. |

**Sources:**
- [docs/configuration.md:146-153]()
- [.env.example:14-17]()

---

## System Configuration Variables

### TASK_MASTER_PROJECT_ROOT

Specifies the absolute path to the project root directory. This variable takes highest precedence in project root resolution.

**Implementation:**
- [mcp-server/src/tools/utils.js:116-125]() - `getProjectRoot` checks this variable first.
- [mcp-server/src/tools/utils.js:164-166]() - Warns user to set this if project detection fails.

### TASK_MASTER_TOOLS

Controls which MCP tools are loaded by the server to optimize token usage and context window.

| Mode | Tools Count | Included Tools |
|------|-------------|----------------|
| `core` / `lean` | 7 | `get_tasks`, `next_task`, `get_task`, `set_task_status`, `update_subtask`, `parse_prd`, `expand_task` |
| `standard` | 15 | Core + initialization, complexity analysis, and generation |
| `all` | 36+ | Complete feature set |

**Sources:**
- [docs/configuration.md:73-87]()
- [assets/AGENTS.md:111-121]()
- [src/utils/create-mcp-config.js:45-47]()

### TASKMASTER_ENABLE_PROXY

Enables proxy support for AI provider API calls. When `true`, the system automatically utilizes `http_proxy` or `https_proxy` variables.

**Implementation:**
- [src/ai-providers/base-provider.js:166-172]() - `createProxyFetch()` checks this variable.
- [.env.example:22]() - Example usage in `.env`.

---

## Precedence Rules

The system resolves values using a hierarchical approach to ensure flexibility across different environments.

```mermaid
graph TD
    subgraph "Project Root Resolution"
        R1["1. TASK_MASTER_PROJECT_ROOT (Env Var)"]
        R2["2. Explicit argument (args.projectRoot)"]
        R3["3. lastFoundProjectRoot (Cache)"]
        R4["4. Project Markers (.taskmaster/, package.json)"]
        R5["5. process.cwd() (Fallback)"]
        
        R1 --> R2 --> R3 --> R4 --> R5
    end

    subgraph "Base URL Resolution"
        B1["1. <PROVIDER>_BASE_URL (Env Var)"]
        B2["2. baseURL in .taskmaster/config.json"]
        B3["3. Provider Default (Hardcoded)"]
        
        B1 --> B2 --> B3
    end
```

**Sources:**
- [mcp-server/src/tools/utils.js:107-167]()
- [docs/configuration.md:146-148]()

---

## Implementation Details

### BaseAIProvider Auth Validation
The `BaseAIProvider` class enforces API key presence unless overridden by specific providers.
- [src/ai-providers/base-provider.js:158-164]() - `validateAuth` checks for `params.apiKey`.
- [src/ai-providers/base-provider.js:275-277]() - `isRequiredApiKey()` defaults to `true`.

### MCP Session Integration
The MCP server attempts to resolve the project root from the IDE session if environment variables are not set.
- [mcp-server/src/tools/utils.js:175-227]() - `getProjectRootFromSession` parses `session.roots` to find the workspace path.

**Sources:**
- [src/ai-providers/base-provider.js:127-280]()
- [mcp-server/src/tools/utils.js:1-250]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [apps/cli/package.json](apps/cli/package.json)
- [apps/cli/src/ui/components/header.component.ts](apps/cli/src/ui/components/header.component.ts)
- [apps/cli/src/utils/ui.ts](apps/cli/src/utils/ui.ts)
- [apps/cli/tsconfig.json](apps/cli/tsconfig.json)
- [apps/mcp/package.json](apps/mcp/package.json)
- [apps/mcp/tests/integration/tools/generate.tool.test.ts](apps/mcp/tests/integration/tools/generate.tool.test.ts)
- [jest.config.js](jest.config.js)
- [jest.resolver.cjs](jest.resolver.cjs)
- [packages/build-config/package.json](packages/build-config/package.json)
- [packages/build-config/src/tsdown.base.ts](packages/build-config/src/tsdown.base.ts)
- [packages/tm-core/package.json](packages/tm-core/package.json)
- [packages/tm-core/src/modules/config/managers/config-manager.spec.ts](packages/tm-core/src/modules/config/managers/config-manager.spec.ts)
- [packages/tm-core/src/modules/config/services/config-loader.service.spec.ts](packages/tm-core/src/modules/config/services/config-loader.service.spec.ts)
- [packages/tm-core/src/modules/config/services/runtime-state-manager.service.spec.ts](packages/tm-core/src/modules/config/services/runtime-state-manager.service.spec.ts)
- [packages/tm-core/src/modules/loop/loop-domain.spec.ts](packages/tm-core/src/modules/loop/loop-domain.spec.ts)
- [packages/tm-core/src/modules/tasks/validation/task-id.ts](packages/tm-core/src/modules/tasks/validation/task-id.ts)
- [tests/integration/cli/complex-cross-tag-scenarios.test.js](tests/integration/cli/complex-cross-tag-scenarios.test.js)
- [tsdown.config.ts](tsdown.config.ts)
- [turbo.json](turbo.json)

</details>



This guide provides comprehensive information for developers contributing to Task Master. It covers the development environment setup, build system, testing infrastructure, CI/CD pipeline, release process, and architectural principles that govern the codebase.

For user-facing installation instructions, see [Installation and Setup](#1.1). For information about the monorepo package structure, see [Monorepo Structure](#1.3). For detailed architectural guidelines including business logic separation rules, see [Architecture Patterns](#9.6).

---

## Monorepo Package Architecture

Task Master uses a monorepo structure with two primary directories: `apps/*` for deployable applications and `packages/*` for shared libraries.

**Diagram: Monorepo Package Dependency Graph**

```mermaid
graph TB
    subgraph apps["apps/*"]
        CLI["@tm/cli<br/>(apps/cli)"]
        MCP["@tm/mcp<br/>(apps/mcp)"]
        EXTENSION["extension<br/>(apps/extension)"]
    end
    
    subgraph packages["packages/*"]
        CORE["@tm/core<br/>(packages/tm-core)"]
        BUILD["@tm/build-config<br/>(packages/build-config)"]
        CLAUDE["@tm/claude-code-plugin<br/>(packages/claude-code-plugin)"]
    end
    
    CLI --> CORE
    MCP --> CORE
    EXTENSION --> CORE
    
    CLI -.build.-> BUILD
    MCP -.build.-> BUILD
    CORE -.build.-> BUILD
```

**Package Responsibility Table**

| Package | Type | Purpose | Key Dependencies |
|---------|------|---------|------------------|
| `@tm/cli` | App | Command-line interface | `@tm/core`, commander, inquirer, chalk [apps/cli/package.json:24-37]() |
| `@tm/mcp` | App | MCP server for AI integration | `@tm/core`, fastmcp, zod [apps/mcp/package.json:24-29]() |
| `@tm/core` | Package | Core business logic & storage | @supabase/supabase-js, zod, simple-git [packages/tm-core/package.json:35-43]() |
| `@tm/build-config` | Package | Shared build configuration | tsup [packages/build-config/package.json:26-28]() |
| `@tm/claude-code-plugin` | Package | Claude Code slash commands | N/A |

**Sources:**
- [apps/cli/package.json:1-62]()
- [apps/mcp/package.json:1-55]()
- [packages/tm-core/package.json:1-53]()
- [packages/build-config/package.json:1-30]()

---

## Development Workflow

**Diagram: Development Commands and Build Pipeline**

```mermaid
graph TB
    DEV_START["npm ci<br/>Install dependencies"]
    
    subgraph "Development Commands"
        TYPECHECK["npm run turbo:typecheck<br/>tsc --noEmit"]
        FORMAT["npm run format<br/>@biomejs/biome"]
        BUILD["npm run turbo:build<br/>tsdown build"]
        TEST["npm run test:coverage<br/>vitest + jest"]
    end
    
    subgraph "Build Outputs"
        DIST["dist/<br/>task-master.js<br/>mcp-server.js"]
        COVERAGE["coverage/<br/>HTML reports"]
    end
    
    DEV_START --> TYPECHECK
    DEV_START --> FORMAT
    DEV_START --> BUILD
    DEV_START --> TEST
    
    BUILD --> DIST
    TEST --> COVERAGE
```

**Development Environment Setup**

1. **Prerequisites**
   - Node.js >= 20.0.0 (specified in [apps/cli/package.json:50-52]())
   - npm (for workspace management)

2. **Initial Setup**
   ```bash
   # Clone repository
   git clone https://github.com/eyaltoledano/claude-task-master.git
   cd claude-task-master
   
   # Install dependencies
   npm ci
   ```

3. **Development Commands**

| Command | Purpose | Configuration |
|---------|---------|---------------|
| `npm run turbo:typecheck` | Type check all packages | [turbo.json:34-42]() |
| `npm run format` | Fix code formatting | [packages/tm-core/package.json:31]() |
| `npm run turbo:build` | Build all packages | [tsdown.config.ts:33-46]() |
| `npm run test:coverage` | Run tests with coverage | [jest.config.js:1-77]() |

**Sources:**
- [apps/cli/package.json:12-22]()
- [packages/tm-core/package.json:22-31]()
- [tsdown.config.ts:1-46]()
- [turbo.json:1-76]()

---

## Build System

Task Master uses `tsdown` (based on tsup/esbuild) for building, configured through [tsdown.config.ts:1-46]().

**Entry Points**

The build system compiles two primary entry points defined in [tsdown.config.ts:35-38]():

| Entry Point | Source | Output | Purpose |
|-------------|--------|--------|---------|
| `task-master` | `scripts/dev.js` | `dist/task-master.js` | CLI executable |
| `mcp-server` | `mcp-server/server.js` | `dist/mcp-server.js` | MCP server |

**Environment Variable Injection**

The build system injects `TM_PUBLIC_*` environment variables at build time through `getBuildTimeEnvs()` [tsdown.config.ts:10-31](). It also injects the `TM_PUBLIC_VERSION` from `package.json` [tsdown.config.ts:18]().

**Dependency Bundling Strategy**

The configuration in [tsdown.config.ts:43]() specifies:
- **Bundle internal packages**: `/^@tm\//` (all workspace packages)
- **Keep external**: All npm packages (via `baseConfig` in [packages/build-config/src/tsdown.base.ts:36]())

For more details, see [Build System](#9.2).

**Sources:**
- [tsdown.config.ts:1-46]()
- [packages/build-config/src/tsdown.base.ts:1-51]()

---

## Testing Framework

Task Master uses a dual testing setup: **Vitest** for unit tests and **Jest** for integration tests.

**Test Runner Mapping**

| Runner | Package/Scope | Purpose |
|--------|---------------|---------|
| **Vitest** | `@tm/core`, `@tm/cli`, `@tm/mcp` | Unit and unit-integration tests [packages/tm-core/package.json:23-27]() |
| **Jest** | `tests/integration/` | E2E and complex cross-tag scenarios [jest.config.js:15]() |

**Example Integration Test**

Integration tests use `child_process.execSync` to run the built CLI artifact [tests/integration/cli/complex-cross-tag-scenarios.test.js:16-23]():

```javascript
const binPath = path.join(__dirname, '..', '..', '..', 'dist', 'task-master.js');
// ...
execSync(`node ${binPath} init --yes`, { stdio: 'pipe' });
```

For more details, see [Testing Framework](#9.3).

**Sources:**
- [jest.config.js:1-77]()
- [apps/cli/package.json:16-22]()
- [packages/tm-core/package.json:23-27]()
- [tests/integration/cli/complex-cross-tag-scenarios.test.js:1-35]()

---

## CI/CD Pipeline

The GitHub Actions CI pipeline is defined in [.github/workflows/ci.yml:1-224]() and runs on every push to `main`/`next` and all pull requests.

**CI Job Breakdown**

| Job | Purpose | Key Steps |
|-----|---------|-----------|
| `install` | Cache dependencies | `npm ci`, cache `node_modules` [line 25]() |
| `format-check` | Linting | `npm run format-check` [line 48]() |
| `typecheck` | Static analysis | `npm run turbo:typecheck` [line 107]() |
| `build` | Compile artifacts | `npm run turbo:build`, upload `dist/` [line 137]() |
| `test` | Verification | `npm run test:coverage` [line 176]() |

For more details, see [CI/CD Pipeline](#9.4).

**Sources:**
- [.github/workflows/ci.yml:1-224]()

---

## Release Process

Task Master uses **Changesets** for version management.

**Release Steps**

1. **Create Changeset**: Run `npx changeset` to document changes.
2. **Validation**: CI validates that changesets only reference public packages like `task-master-ai` [.github/workflows/ci.yml:76-106]().
3. **Versioning**: Changesets updates `package.json` and `CHANGELOG.md`.
4. **Publishing**: Artifacts are published to npm.

For more details, see [Release Process](#9.5).

**Sources:**
- [.github/workflows/ci.yml:76-106]()

---

## Architecture Patterns

**Code-to-Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        STORAGE["Storage Layer"]
        AUTH["Auth System"]
        VALIDATION["Task Validation"]
    end

    subgraph "Code Entity Space"
        S_IMPL["packages/tm-core/src/storage/"]
        A_IMPL["packages/tm-core/src/auth/"]
        V_IMPL["packages/tm-core/src/modules/tasks/validation/task-id.ts"]
    end

    STORAGE --- S_IMPL
    AUTH --- A_IMPL
    VALIDATION --- V_IMPL
```

**Key Architectural Constraints**

- **Business Logic Isolation**: All core logic must reside in `@tm/core` [packages/tm-core/package.json:4]().
- **Storage Abstraction**: Supports both `file` and `api` (Hamster) storage types [apps/cli/src/ui/components/header.component.ts:26]().
- **Task ID Validation**: Centralized validation for local (numeric/dot) and API (prefixed) IDs [packages/tm-core/src/modules/tasks/validation/task-id.ts:7-15]().

For more details, see [Architecture Patterns](#9.6).

**Sources:**
- [packages/tm-core/package.json:8-21]()
- [packages/tm-core/src/modules/tasks/validation/task-id.ts:1-175]()
- [apps/cli/src/ui/components/header.component.ts:1-85]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/dev_workflow.mdc](.cursor/rules/dev_workflow.mdc)
- [.cursor/rules/taskmaster.mdc](.cursor/rules/taskmaster.mdc)
- [README-task-master.md](README-task-master.md)
- [README.md](README.md)
- [apps/cli/package.json](apps/cli/package.json)
- [apps/mcp/package.json](apps/mcp/package.json)
- [apps/mcp/tests/integration/tools/generate.tool.test.ts](apps/mcp/tests/integration/tools/generate.tool.test.ts)
- [packages/build-config/package.json](packages/build-config/package.json)
- [packages/tm-core/package.json](packages/tm-core/package.json)
- [packages/tm-core/src/modules/config/managers/config-manager.spec.ts](packages/tm-core/src/modules/config/managers/config-manager.spec.ts)
- [packages/tm-core/src/modules/config/services/config-loader.service.spec.ts](packages/tm-core/src/modules/config/services/config-loader.service.spec.ts)
- [packages/tm-core/src/modules/config/services/runtime-state-manager.service.spec.ts](packages/tm-core/src/modules/config/services/runtime-state-manager.service.spec.ts)
- [packages/tm-core/src/modules/loop/loop-domain.spec.ts](packages/tm-core/src/modules/loop/loop-domain.spec.ts)
- [packages/tm-core/src/modules/tasks/validation/task-id.ts](packages/tm-core/src/modules/tasks/validation/task-id.ts)
- [scripts/dev.js](scripts/dev.js)
- [scripts/init.js](scripts/init.js)
- [turbo.json](turbo.json)

</details>



This page provides instructions for setting up a local development environment for Task Master AI. It covers cloning the repository, installing dependencies, understanding the monorepo structure, and running the project in development mode.

For information about the build system and artifact generation, see [9.2 Build System](). For testing setup and frameworks, see [9.3 Testing Framework](). For release processes and version management, see [9.5 Release Process]().

---

## Prerequisites

Task Master AI requires specific versions of Node.js and npm to ensure consistent behavior across development environments.

| Requirement | Version | Notes |
|------------|---------|-------|
| **Node.js** | `>=20.0.0` | Enforced by `engines` field in package.json |
| **npm** | `10.9.2` | Recommended version for workspace management |
| **Git** | Latest stable | Required for repository operations and version control |

**Sources:** [apps/cli/package.json:50-52](), [apps/mcp/package.json:37-39]()

### Verifying Prerequisites

```bash
# Check Node.js version
node --version  # Should be v20.x.x or higher

# Check npm version
npm --version

# Check Git installation
git --version
```

---

## Repository Setup

### Cloning the Repository

```bash
# Clone via HTTPS
git clone https://github.com/eyaltoledano/claude-task-master.git

# Navigate to repository
cd claude-task-master
```

**Sources:** [README.md:104-107]()

### Monorepo Structure and Code Entities

Task Master is organized as a monorepo using npm workspaces. The following diagram bridges the high-level system components to their specific code entities and locations.

**System to Code Entity Mapping**

```mermaid
graph TB
    subgraph "Core Logic"
        CORE["@tm/core"]
        CORE_SRC["packages/tm-core/src"]
        CORE_AUTH["AuthManager.ts"]
        CORE_TASK["task-id.ts"]
    end
    
    subgraph "CLI Application"
        CLI_APP["@tm/cli"]
        CLI_SRC["apps/cli/src"]
        CLI_ENTRY["scripts/dev.js"]
        CLI_INIT["scripts/init.js"]
    end
    
    subgraph "MCP Server"
        MCP_SERVER["@tm/mcp"]
        MCP_SRC["apps/mcp/src"]
        MCP_TOOLS["src/tools/"]
    end

    CLI_ENTRY -- "imports" --> CORE
    CLI_INIT -- "imports" --> CORE
    CLI_APP -- "depends on" --> CORE
    MCP_SERVER -- "depends on" --> CORE
    
    CORE --> CORE_SRC
    CORE_SRC --> CORE_AUTH
    CORE_SRC --> CORE_TASK
    CLI_APP --> CLI_SRC
    MCP_SERVER --> MCP_SRC
```

**Sources:** [packages/tm-core/package.json:1-21](), [apps/cli/package.json:1-10](), [apps/mcp/package.json:1-11](), [scripts/dev.js:11-13](), [scripts/init.js:20-21]()

---

## Dependency Installation

### Installing All Dependencies

```bash
# Install all workspace dependencies from the root
npm install
```

This command resolves the dependency tree across all workspaces, including internal links. For example, `@tm/cli` and `@tm/mcp` both list `@tm/core` as a dependency.

**Sources:** [apps/cli/package.json:26](), [apps/mcp/package.json:25]()

### Build Configuration Package

The `@tm/build-config` package provides shared build logic for the monorepo.

```bash
# Build the configuration package
cd packages/build-config
npm run build
```

**Sources:** [packages/build-config/package.json:1-29]()

---

## Environment Configuration

### Development Environment Variables

Task Master requires API keys for AI providers. These are loaded from a `.env` file in the project root.

**Creating .env File**
Copy the example environment file and populate it with your keys.

```bash
cp .env.example .env
```

**Required Variables for AI Commands**
At least one of these is required for commands like `parse-prd` or `expand`:
- `ANTHROPIC_API_KEY`
- `OPENAI_API_KEY`
- `GOOGLE_API_KEY`
- `PERPLEXITY_API_KEY` (for research mode)

**Sources:** [README.md:78-93](), [scripts/dev.js:24-27]()

### Environment Loading Flow

The development entry point `scripts/dev.js` manages the initialization sequence.

```mermaid
graph LR
    START["scripts/dev.js"] --> FIND_ROOT["findProjectRoot()"]
    FIND_ROOT --> LOAD_DOTENV["dotenv.config()"]
    LOAD_DOTENV --> SET_CWD["TASKMASTER_ORIGINAL_CWD"]
    SET_CWD --> AUTH_CHECK["AuthManager.hasValidSession()"]
    AUTH_CHECK --> RUN_CLI["runCLI()"]
    
    subgraph "Logic Context"
        FIND_ROOT
        AUTH_CHECK
    end
    
    subgraph "Execution Context"
        LOAD_DOTENV
        RUN_CLI
    end
```

**Sources:** [scripts/dev.js:11-58]()

---

## Running in Development Mode

### CLI Development

To run the CLI directly from source during development:

```bash
# Run using node from the root
node scripts/dev.js list

# Enable debug logging
DEBUG=1 node scripts/dev.js list
```

**Sources:** [scripts/dev.js:1-58]()

### Initialization Script

The `scripts/init.js` file handles project bootstrapping. You can run it directly to test initialization logic.

```bash
node scripts/init.js
```

This script performs several setup tasks:
1.  **Banner Display**: Uses `ui.displayInitBanner()` [scripts/init.js:78-81]().
2.  **Directory Creation**: Ensures `.taskmaster` folders exist [scripts/init.js:120-125]().
3.  **Shell Aliases**: Attempts to add `tm` and `taskmaster` aliases to `.zshrc` or `.bashrc` [scripts/init.js:129-213]().
4.  **State Initialization**: Creates the initial `state.json` for tag management [scripts/init.js:216-231]().

**Sources:** [scripts/init.js:1-231]()

---

## Verification and Testing

### Running Tests

The monorepo uses `turbo` and `vitest` for testing.

```bash
# Run all tests in the monorepo
npm run test

# Run unit tests for tm-core
cd packages/tm-core
npm run test:unit
```

**Sources:** [turbo.json:43-62](), [packages/tm-core/package.json:23-27]()

### Code Quality

Use Biome for linting and formatting across the project.

```bash
# Check for linting issues
npm run lint

# Automatically fix and format
npm run format
```

**Sources:** [apps/cli/package.json:14-15](), [apps/mcp/package.json:15-16](), [packages/tm-core/package.json:28-32]()

---

## Troubleshooting

### Debugging the Init Process
If `task-master init` fails to respond, it is recommended to run the script directly with Node to see raw error output:
`node scripts/init.js` [README-task-master.md:93-99]().

### Logging Levels
You can control the verbosity of the initialization script via the `TASKMASTER_LOG_LEVEL` environment variable. Supported levels: `debug`, `info`, `warn`, `error`, `success` [scripts/init.js:61-72]().

**Sources:** [scripts/init.js:61-117](), [README-task-master.md:93-99]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/sync-manifest-version.mjs](.github/scripts/sync-manifest-version.mjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.mcpbignore](.mcpbignore)
- [apps/cli/package.json](apps/cli/package.json)
- [apps/cli/src/ui/components/header.component.ts](apps/cli/src/ui/components/header.component.ts)
- [apps/cli/src/utils/ui.ts](apps/cli/src/utils/ui.ts)
- [apps/cli/tsconfig.json](apps/cli/tsconfig.json)
- [apps/mcp/package.json](apps/mcp/package.json)
- [apps/mcp/tests/integration/tools/generate.tool.test.ts](apps/mcp/tests/integration/tools/generate.tool.test.ts)
- [icon.png](icon.png)
- [jest.config.js](jest.config.js)
- [jest.resolver.cjs](jest.resolver.cjs)
- [manifest.json](manifest.json)
- [packages/build-config/package.json](packages/build-config/package.json)
- [packages/build-config/src/tsdown.base.ts](packages/build-config/src/tsdown.base.ts)
- [packages/tm-core/package.json](packages/tm-core/package.json)
- [packages/tm-core/src/modules/config/managers/config-manager.spec.ts](packages/tm-core/src/modules/config/managers/config-manager.spec.ts)
- [packages/tm-core/src/modules/config/services/config-loader.service.spec.ts](packages/tm-core/src/modules/config/services/config-loader.service.spec.ts)
- [packages/tm-core/src/modules/config/services/runtime-state-manager.service.spec.ts](packages/tm-core/src/modules/config/services/runtime-state-manager.service.spec.ts)
- [packages/tm-core/src/modules/loop/loop-domain.spec.ts](packages/tm-core/src/modules/loop/loop-domain.spec.ts)
- [packages/tm-core/src/modules/tasks/validation/task-id.ts](packages/tm-core/src/modules/tasks/validation/task-id.ts)
- [scripts/modules/utils.js](scripts/modules/utils.js)
- [taskmaster.mcpb](taskmaster.mcpb)
- [tests/integration/cli/complex-cross-tag-scenarios.test.js](tests/integration/cli/complex-cross-tag-scenarios.test.js)
- [tsdown.config.ts](tsdown.config.ts)
- [turbo.json](turbo.json)

</details>



## Purpose and Scope

This document describes the build system for Task Master, which compiles TypeScript source code from the monorepo into executable JavaScript bundles. The build system uses `tsdown` (based on `tsup`) to bundle the CLI and MCP server applications, manages environment variable injection, handles internal package bundling, and optimizes output for production deployments.

For information about the development environment setup, see [Development Setup](#9.1). For CI/CD pipeline details, see [CI/CD Pipeline](#9.4). For release processes, see [Release Process](#9.5).

---

## Build System Architecture

The Task Master build system uses a centralized configuration approach where all builds output to a single `dist/` directory at the repository root. The system compiles two main entry points (CLI and MCP server), bundles internal `@tm/*` packages, and keeps external npm dependencies unbundled.

**Build System Architecture Diagram**

```mermaid
graph TB
    subgraph "Source Files"
        CLI_SRC["apps/cli/src/"]
        MCP_SRC["apps/mcp/src/"]
        CORE_SRC["packages/tm-core/src/"]
        BUILD_CONFIG_SRC["packages/build-config/src/"]
        SCRIPTS["scripts/dev.js"]
        MCP_SERVER["mcp-server/server.js"]
    end
    
    subgraph "Build Configuration"
        TSDOWN_ROOT["tsdown.config.ts"]
        BASE_CONFIG["@tm/build-config<br/>tsdown.base.ts"]
        ENV_VARS["Environment Variables<br/>TM_PUBLIC_*"]
        
        TSDOWN_ROOT --> BASE_CONFIG
        TSDOWN_ROOT --> ENV_VARS
    end
    
    subgraph "Build Process"
        TSDOWN["tsdown<br/>Build Tool"]
        TS_COMPILE["TypeScript Compilation"]
        BUNDLE["Bundle @tm/* packages"]
        MINIFY["Minify (Production)"]
        TREESHAKE["Tree-shake (Production)"]
        
        TSDOWN --> TS_COMPILE
        TS_COMPILE --> BUNDLE
        BUNDLE --> MINIFY
        MINIFY --> TREESHAKE
    end
    
    subgraph "Output Files"
        DIST["dist/"]
        CLI_OUT["dist/task-master.js"]
        MCP_OUT["dist/mcp-server.js"]
        SOURCEMAPS["dist/*.js.map<br/>(dev only)"]
        
        DIST --> CLI_OUT
        DIST --> MCP_OUT
        DIST --> SOURCEMAPS
    end
    
    CLI_SRC --> TSDOWN
    MCP_SRC --> TSDOWN
    CORE_SRC --> TSDOWN
    SCRIPTS --> TSDOWN
    MCP_SERVER --> TSDOWN
    
    TSDOWN_ROOT --> TSDOWN
    BASE_CONFIG --> TSDOWN
    ENV_VARS --> TSDOWN
    
    TREESHAKE --> CLI_OUT
    TREESHAKE --> MCP_OUT
    TREESHAKE --> SOURCEMAPS
```

**Sources:** [tsdown.config.ts:1-47](), [packages/build-config/src/tsdown.base.ts:1-52]()

---

## Base Build Configuration

The build system uses a shared base configuration defined in `@tm/build-config` that provides common settings for all packages. This configuration is environment-aware and adjusts build parameters based on whether the build is for development or production.

### Base Configuration Settings

| Setting | Development | Production | Purpose |
|---------|-------------|------------|---------|
| `sourcemap` | `true` | `false` | Enable debugging with source maps |
| `format` | `esm` | `esm` | ECMAScript modules format |
| `platform` | `node` | `node` | Target Node.js runtime |
| `dts` | `true` | `false` | Generate TypeScript declaration files |
| `minify` | `false` | `true` | Minify output code |
| `treeshake` | `false` | `true` | Remove unused code |
| `keepNames` | `true` | `false` | Preserve function/class names for debugging |
| `splitting` | `false` | `false` | Disable code splitting for better stack traces |

**Base Configuration Implementation**

```mermaid
graph LR
    NODE_ENV["process.env.NODE_ENV"]
    
    subgraph "Environment Detection"
        ENV_CHECK{"Environment?"}
        IS_PROD["isProduction = true"]
        IS_DEV["isDevelopment = true"]
    end
    
    subgraph "Base Config Settings"
        BASE["baseConfig object"]
        SOURCEMAP["sourcemap: isDevelopment"]
        FORMAT["format: 'esm'"]
        PLATFORM["platform: 'node'"]
        DTS["dts: isDevelopment"]
        MINIFY["minify: isProduction"]
        TREESHAKE["treeshake: isProduction"]
        KEEPNAMES["keepNames: isDevelopment"]
    end
    
    subgraph "External Dependencies"
        EXTERNAL["external: [/^[^@./]/, /^@(?!tm\/)/]"]
        NPM_EXTERNAL["npm packages<br/>kept external"]
        TM_BUNDLED["@tm/* packages<br/>bundled"]
    end
    
    NODE_ENV --> ENV_CHECK
    ENV_CHECK -->|"production"| IS_PROD
    ENV_CHECK -->|"development"| IS_DEV
    
    IS_PROD --> BASE
    IS_DEV --> BASE
    
    BASE --> SOURCEMAP
    BASE --> FORMAT
    BASE --> PLATFORM
    BASE --> DTS
    BASE --> MINIFY
    BASE --> TREESHAKE
    BASE --> KEEPNAMES
    
    BASE --> EXTERNAL
    EXTERNAL --> NPM_EXTERNAL
    EXTERNAL --> TM_BUNDLED
```

**Sources:** [packages/build-config/src/tsdown.base.ts:7-37]()

The `external` pattern uses regular expressions to determine which dependencies should remain external:
- `/^[^@./]/` - Matches npm packages not starting with `@`, `.`, or `/`
- `/^@(?!tm\/)/` - Matches scoped packages except those starting with `@tm/` [packages/build-config/src/tsdown.base.ts:36]().

This ensures that all internal `@tm/*` packages are bundled while keeping npm dependencies external and resolved at runtime.

---

## Root Build Configuration

The root `tsdown.config.ts` extends the base configuration and defines the two main entry points for Task Master, along with environment variable injection and build-specific settings.

### Entry Points

```mermaid
graph TB
    subgraph "Entry Point Configuration"
        ENTRY_CONFIG["entry configuration"]
        CLI_ENTRY["'task-master': 'scripts/dev.js'"]
        MCP_ENTRY["'mcp-server': 'mcp-server/server.js'"]
    end
    
    subgraph "CLI Entry Point"
        DEV_JS["scripts/dev.js"]
        CLI_INDEX["apps/cli/src/index.ts"]
        CORE_PKG["@tm/core package"]
        CLI_COMMANDS["CLI commands"]
        
        DEV_JS --> CLI_INDEX
        CLI_INDEX --> CORE_PKG
        CLI_INDEX --> CLI_COMMANDS
    end
    
    subgraph "MCP Entry Point"
        SERVER_JS["mcp-server/server.js"]
        MCP_INDEX["apps/mcp/src/index.ts"]
        FASTMCP["FastMCP framework"]
        MCP_TOOLS["MCP tools"]
        
        SERVER_JS --> MCP_INDEX
        MCP_INDEX --> CORE_PKG
        MCP_INDEX --> FASTMCP
        MCP_INDEX --> MCP_TOOLS
    end
    
    subgraph "Build Output"
        OUT_DIR["outDir: 'dist'"]
        CLI_OUT["dist/task-master.js"]
        MCP_OUT["dist/mcp-server.js"]
        ASSETS["dist/assets/"]
        
        OUT_DIR --> CLI_OUT
        OUT_DIR --> MCP_OUT
        OUT_DIR --> ASSETS
    end
    
    ENTRY_CONFIG --> CLI_ENTRY
    ENTRY_CONFIG --> MCP_ENTRY
    
    CLI_ENTRY --> DEV_JS
    MCP_ENTRY --> SERVER_JS
    
    CLI_INDEX --> CLI_OUT
    MCP_INDEX --> MCP_OUT
```

**Sources:** [tsdown.config.ts:34-40]()

### Configuration Merging

The root configuration merges the base configuration with application-specific overrides using the `mergeConfig` utility [tsdown.config.ts:33-46]():

```mermaid
graph LR
    BASE["baseConfig<br/>from @tm/build-config"]
    OVERRIDES["overrides object"]
    MERGE["mergeConfig()"]
    FINAL["final configuration"]
    
    BASE --> MERGE
    OVERRIDES --> MERGE
    MERGE --> FINAL
    
    subgraph "Override Settings"
        ENTRY["entry points"]
        OUTDIR["outDir: 'dist'"]
        COPY["copy: ['assets']"]
        IGNORE["ignoreWatch"]
        NOEXT["noExternal: [/^@tm\//]"]
        ENV["env: getBuildTimeEnvs()"]
    end
    
    OVERRIDES --> ENTRY
    OVERRIDES --> OUTDIR
    OVERRIDES --> COPY
    OVERRIDES --> IGNORE
    OVERRIDES --> NOEXT
    OVERRIDES --> ENV
```

**Sources:** [tsdown.config.ts:33-46](), [packages/build-config/src/tsdown.base.ts:43-51]()

---

## Environment Variable Injection

The build system injects environment variables at build time, making them available as static values in the compiled code. This allows configuration values to be baked into the bundles during CI/CD builds while keeping sensitive information out of the source code.

### Build-Time Environment Variables

**Environment Variable Injection Process**

```mermaid
graph TB
    subgraph "Environment Sources"
        DOTENV[".env file"]
        PROCESS_ENV["process.env"]
        CI_SECRETS["CI secrets<br/>(GitHub Actions)"]
    end
    
    subgraph "Injection Logic"
        LOAD_ENV["config() from dotenv"]
        GET_BUILD_ENVS["getBuildTimeEnvs()"]
        FILTER["Filter TM_PUBLIC_* keys"]
        PKG_VERSION["Read package.json version"]
    end
    
    subgraph "Injected Variables"
        VERSION["TM_PUBLIC_VERSION"]
        BASE_DOMAIN["TM_PUBLIC_BASE_DOMAIN"]
        SUPABASE_URL["TM_PUBLIC_SUPABASE_URL"]
        SUPABASE_KEY["TM_PUBLIC_SUPABASE_ANON_KEY"]
        OTHER["Other TM_PUBLIC_* vars"]
    end
    
    subgraph "Build Output"
        BUNDLED["Compiled bundles"]
        STATIC_VALUES["Static string values<br/>(not env lookups)"]
    end
    
    DOTENV --> LOAD_ENV
    PROCESS_ENV --> GET_BUILD_ENVS
    CI_SECRETS --> PROCESS_ENV
    
    LOAD_ENV --> GET_BUILD_ENVS
    GET_BUILD_ENVS --> FILTER
    GET_BUILD_ENVS --> PKG_VERSION
    
    FILTER --> VERSION
    FILTER --> BASE_DOMAIN
    FILTER --> SUPABASE_URL
    FILTER --> SUPABASE_KEY
    FILTER --> OTHER
    
    VERSION --> BUNDLED
    BASE_DOMAIN --> BUNDLED
    SUPABASE_URL --> BUNDLED
    SUPABASE_KEY --> BUNDLED
    OTHER --> BUNDLED
```

**Sources:** [tsdown.config.ts:6-31](), [.github/workflows/ci.yml:165-167]()

The `getBuildTimeEnvs()` function performs the following operations:

1. **Load .env file** - Explicitly loads environment variables from `.env` at the repository root [tsdown.config.ts:7]().
2. **Read package version** - Extracts version from `package.json` and injects as `TM_PUBLIC_VERSION` [tsdown.config.ts:13-22]().
3. **Filter TM_PUBLIC_* variables** - Collects all environment variables starting with `TM_PUBLIC_` prefix [tsdown.config.ts:24-28]().
4. **Return envs object** - Returns object passed to tsdown's `env` configuration [tsdown.config.ts:30]().

---

## Dependency Bundling Strategy

The build system distinguishes between internal workspace packages and external npm dependencies, bundling the former while keeping the latter external.

### Dependency Types

**Dependency Bundling Strategy**

```mermaid
graph TB
    subgraph "Source Dependencies"
        TM_CORE["@tm/core"]
        TM_BUILD["@tm/build-config"]
        NPM_DEPS["npm packages<br/>chalk, inquirer, commander, etc."]
    end
    
    subgraph "Bundling Decision"
        NO_EXTERNAL["noExternal: [/^@tm\//]"]
        EXTERNAL["external: [/^[^@./]/, /^@(?!tm\/)/]"]
    end
    
    subgraph "Build Process"
        BUNDLE["Bundle into output"]
        KEEP_EXTERNAL["Keep external<br/>resolve at runtime"]
    end
    
    subgraph "Output"
        DIST_TM["dist/task-master.js<br/>includes @tm/* code"]
        DIST_MCP["dist/mcp-server.js<br/>includes @tm/* code"]
        NODE_MODULES["node_modules/<br/>npm packages"]
    end
    
    TM_CORE --> NO_EXTERNAL
    TM_BUILD --> NO_EXTERNAL
    NPM_DEPS --> EXTERNAL
    
    NO_EXTERNAL --> BUNDLE
    EXTERNAL --> KEEP_EXTERNAL
```

**Sources:** [tsdown.config.ts:43](), [packages/build-config/src/tsdown.base.ts:36]()

### Rationale for Bundling Strategy

| Decision | Reason |
|----------|--------|
| Bundle `@tm/*` packages | Ensures single compiled artifact, simplifies dependency resolution [tsdown.config.ts:43](). |
| Keep npm packages external | Reduces bundle size, leverages npm's dependency resolution [packages/build-config/src/tsdown.base.ts:36](). |

---

## Build Modes and Optimization

The build system operates in two distinct modes based on the `NODE_ENV` environment variable, with different optimization strategies for each.

### Development Mode

In development mode (`NODE_ENV=development` or unset), the build optimizes for developer experience:

| Feature | Setting | Benefit |
|---------|---------|---------|
| Source maps | Enabled | Debug with original TypeScript source [packages/build-config/src/tsdown.base.ts:24](). |
| Type declarations | Generated | IDE autocompletion and type checking [packages/build-config/src/tsdown.base.ts:27](). |
| Minification | Disabled | Readable stack traces [packages/build-config/src/tsdown.base.ts:28](). |
| Name preservation | Enabled | Better debugging with preserved function names [packages/build-config/src/tsdown.base.ts:30](). |

### Production Mode

In production mode (`NODE_ENV=production`), the build optimizes for size and performance:

| Feature | Setting | Benefit |
|---------|---------|---------|
| Source maps | Disabled | Smaller bundle size [packages/build-config/src/tsdown.base.ts:24](). |
| Minification | Enabled | Reduced bundle size [packages/build-config/src/tsdown.base.ts:28](). |
| Tree-shaking | Enabled | Remove unused code [packages/build-config/src/tsdown.base.ts:29](). |

---

## Build Scripts and Commands

The monorepo uses Turbo for coordinated builds across packages, with individual packages also defining their own build scripts.

### Turbo Tasks

The `turbo.json` file defines the dependency graph for build tasks [turbo.json:4-72]():

| Task | Depends On | Inputs |
|------|------------|--------|
| `build` | `^build` | Source files, excluding `dist` and `node_modules` [turbo.json:5-10](). |
| `typecheck` | `^build` | Source files [turbo.json:34-42](). |
| `test` | `^build` | Source files [turbo.json:43-52](). |

### Package-Level Build Scripts

Individual packages define their own build and development scripts:

**CLI Package Scripts** ([apps/cli/package.json:12-22]()):
- `typecheck`: `tsc --noEmit`
- `test`: `vitest run`
- `lint`: `biome check src`

**Core Package Scripts** ([packages/tm-core/package.json:22-34]()):
- `test`: `vitest run`
- `typecheck`: `tsc --noEmit`
- `lint`: `biome check --write`

**MCP Package Scripts** ([apps/mcp/package.json:13-22]()):
- `typecheck`: `tsc --noEmit`
- `test`: `vitest run`

---

## Build Output Structure

The build process generates all output files in the `dist/` directory at the repository root, with additional files copied during the build.

### Output Directory Structure

```
dist/
├── task-master.js          # CLI executable [tsdown.config.ts:36]()
├── mcp-server.js           # MCP server executable [tsdown.config.ts:37]()
└── assets/                 # Copied asset files [tsdown.config.ts:40]()
```

### Manifest Integration

The build system also manages the `manifest.json` for the MCP server, defining the entry point and environment variable mapping [manifest.json:15-28]().

| Field | Value |
|-------|-------|
| `entry_point` | `dist/mcp-server.js` [manifest.json:17]() |
| `mcp_config.command` | `npx` [manifest.json:19]() |
| `mcp_config.args` | `["-y", "task-master-ai"]` [manifest.json:20]() |

---

## CI Build Integration

The build system integrates with the GitHub Actions CI pipeline, which builds the project in production mode with injected environment variables.

### CI Build Job

**CI Build Process** ([.github/workflows/ci.yml:137-175]()):

```mermaid
graph TB
    subgraph "CI Trigger"
        TRIGGER["Push or PR"]
        INSTALL_JOB["install job<br/>runs first"]
    end
    
    subgraph "Build Job Steps"
        CHECKOUT["Checkout code"]
        SETUP_NODE["Setup Node.js 20"]
        RESTORE_CACHE["Restore node_modules cache"]
        FALLBACK_INSTALL["npm ci<br/>(if cache miss)"]
        BUILD_CMD["npm run turbo:build"]
    end
    
    subgraph "Build Environment"
        NODE_ENV["NODE_ENV=production"]
        SECRETS["GitHub Secrets"]
        TM_DOMAIN["TM_PUBLIC_BASE_DOMAIN"]
        SUPABASE_URL["TM_PUBLIC_SUPABASE_URL"]
        SUPABASE_KEY["TM_PUBLIC_SUPABASE_ANON_KEY"]
    end
    
    subgraph "Build Output"
        DIST_FILES["dist/ directory"]
        UPLOAD["Upload build artifacts"]
    end
    
    TRIGGER --> INSTALL_JOB
    INSTALL_JOB --> CHECKOUT
    CHECKOUT --> SETUP_NODE
    SETUP_NODE --> RESTORE_CACHE
    RESTORE_CACHE --> FALLBACK_INSTALL
    FALLBACK_INSTALL --> BUILD_CMD
    
    SECRETS --> TM_DOMAIN
    SECRETS --> SUPABASE_URL
    SECRETS --> SUPABASE_KEY
    
    NODE_ENV --> BUILD_CMD
    BUILD_CMD --> DIST_FILES
    DIST_FILES --> UPLOAD
```

**Sources:** [.github/workflows/ci.yml:137-175]()

### CI Build Optimizations

The CI pipeline implements several optimizations for build performance:

| Optimization | Implementation | Benefit |
|-------------|----------------|---------|
| Dependency caching | `actions/cache@v4` on `package-lock.json` hash [.github/workflows/ci.yml:35-40](). | Faster installs. |
| Parallel jobs | `format-check`, `typecheck`, `build` run concurrently [.github/workflows/ci.yml:48-175](). | Reduced total CI time. |
| Artifact upload | `actions/upload-artifact@v4` for `dist/` [.github/workflows/ci.yml:169-174](). | Persistence for testing. |

---

## MCPB Bundling

The build system supports a specialized `.mcpb` format (likely "MCP Bundle") used for distribution or plugin loading [taskmaster.mcpb:1-23]().

### MCPB Contents

The `taskmaster.mcpb` is a binary zip-formatted archive containing [taskmaster.mcpb:1-30]():
- `.cursorignore`
- `.npmignore`
- `icon.png`
- `manifest.json`
- `sonar-project.properties`

This bundle packages the metadata and assets required for MCP integration into a single portable artifact.

**Sources:** [taskmaster.mcpb:1-30]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/tests.mdc](.cursor/rules/tests.mdc)
- [.cursorignore](.cursorignore)
- [apps/cli/src/index.ts](apps/cli/src/index.ts)
- [tests/e2e/e2e_helpers.sh](tests/e2e/e2e_helpers.sh)
- [tests/e2e/run_e2e.sh](tests/e2e/run_e2e.sh)
- [tests/e2e/run_fallback_verification.sh](tests/e2e/run_fallback_verification.sh)
- [tests/integration/mcp-server/direct-functions.test.js](tests/integration/mcp-server/direct-functions.test.js)
- [tests/setup.js](tests/setup.js)
- [tests/unit/commands.test.js](tests/unit/commands.test.js)
- [tests/unit/kebab-case-validation.test.js](tests/unit/kebab-case-validation.test.js)
- [tests/unit/utils.test.js](tests/unit/utils.test.js)

</details>



## Purpose and Scope

This document describes the testing infrastructure for Task Master AI, including test frameworks (Jest for legacy and CLI setup tests, Vitest for modern package tests), test organization patterns, mocking strategies, and end-to-end (E2E) verification scripts. It covers unit tests, integration tests, and AI-driven E2E tests across the monorepo packages.

For information about the CI/CD pipeline that executes these tests, see [CI/CD Pipeline (page 9.4)](). For information about the build system that prepares code for testing, see [Build System (page 9.2)]().

---

## Test Framework Overview

Task Master uses a **layered testing framework approach** across the monorepo:

### Root-Level and Legacy Testing (Jest)

**Jest** is used for root-level tests located in `tests/unit/` and `tests/integration/`. The configuration utilizes:

- **Experimental VM modules**: `node --experimental-vm-modules` for ESM support [package.json:27]().
- **TypeScript support**: via `ts-jest` transformer [package.json:173]().
- **Module mocking**: Extensive use of `jest.mock()` for isolating CLI components and preventing side effects like file system discovery [tests/unit/commands.test.js:7-50]().
- **Environment setup**: A global `tests/setup.js` file configures mock API keys (e.g., `ANTHROPIC_API_KEY`), silences console noise, and manages process working directories [tests/setup.js:1-42]().

### Package-Level Testing (Vitest)

Individual packages (`@tm/core`, `@tm/cli`, `@tm/mcp`) use **Vitest** for their modern test suites:

- **Fast execution**: Powered by Vite's transformation pipeline.
- **V8 coverage**: Integrated coverage reporting via `@vitest/coverage-v8` [packages/tm-core/package.json:42]().
- **Co-location**: Tests are often located alongside source files (e.g., `*.test.ts`).

### End-to-End Testing (Shell + AI Analysis)

Task Master employs a sophisticated E2E suite in `tests/e2e/` that uses shell scripts to execute real CLI commands and uses LLMs to analyze the resulting logs [tests/e2e/run_e2e.sh:1-110]().

**Sources:** [package.json:27-35](), [tests/setup.js:1-67](), [tests/unit/commands.test.js:1-50]()

---

## Test Execution Architecture

The following diagram illustrates how the different testing layers interact with the codebase entities.

### Test Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserAction["'Run unit tests'"]
        UserActionE2E["'Verify AI providers'"]
    end

    subgraph "Code Entity Space: Test Runners"
        JestRunner["Jest (node --experimental-vm-modules)"]
        VitestRunner["Vitest (vitest run)"]
        E2EScript["tests/e2e/run_e2e.sh"]
    end

    subgraph "Code Entity Space: Test Files"
        CommandsTest["tests/unit/commands.test.js"]
        UtilsTest["tests/unit/utils.test.js"]
        DirectFunctionsTest["tests/integration/mcp-server/direct-functions.test.js"]
        FallbackVerify["tests/e2e/run_fallback_verification.sh"]
    end

    subgraph "Code Entity Space: Mocks & Helpers"
        SetupJS["tests/setup.js"]
        E2EHelpers["tests/e2e/e2e_helpers.sh"]
        PathUtilsMock["src/utils/path-utils.js (Mocked)"]
    end

    UserAction --> JestRunner
    UserAction --> VitestRunner
    UserActionE2E --> E2EScript

    JestRunner --> CommandsTest
    JestRunner --> UtilsTest
    VitestRunner --> DirectFunctionsTest
    E2EScript --> E2EHelpers
    E2EScript --> FallbackVerify

    CommandsTest --> PathUtilsMock
    UtilsTest --> SetupJS
```

**Sources:** [tests/unit/commands.test.js:1-99](), [tests/e2e/run_e2e.sh:1-64](), [tests/setup.js:1-16]()

---

## Unit Testing Patterns

### Mocking and Isolation

Unit tests prioritize isolation by mocking core Node.js modules and internal utilities. This prevents tests from reading real configuration files or making network calls.

- **FS/Path Mocks**: Used to simulate task files and project structures [tests/unit/utils.test.js:8-45]().
- **Config Manager Mocks**: Prevents the `config-manager.js` from attempting to load `.env` or global config files [tests/unit/commands.test.js:28-34]().
- **Path Utils Mocks**: Ensures `findProjectRoot` and `findTasksPath` return predictable mock strings [tests/unit/utils.test.js:69-77]().

### CLI Command Validation

The framework validates CLI behavior by checking:
1. **Flag Formatting**: Ensuring `camelCase` flags are detected and converted to `kebab-case` [tests/unit/kebab-case-validation.test.js:9-33]().
2. **Version Logic**: Validating semantic version comparisons and upgrade notifications [tests/unit/commands.test.js:94-98]().
3. **Command Registration**: Ensuring the `setupCLI` function correctly configures the `Commander` program instance [tests/unit/commands.test.js:117-122]().

**Sources:** [tests/unit/commands.test.js:8-89](), [tests/unit/utils.test.js:8-77](), [tests/unit/kebab-case-validation.test.js:9-33]()

---

## Integration Testing

Integration tests focus on the interaction between major components, such as the MCP Server and the Task Manager.

### MCP Server Integration

Tests in `tests/integration/mcp-server/` verify that MCP tools (e.g., `list_tasks`, `expand_task`) correctly invoke the underlying core logic.

- **Direct Function Testing**: Instead of running a full MCP session, tests import functions like `listTasksDirect` and provide mock sessions and loggers [tests/integration/mcp-server/direct-functions.test.js:212-252]().
- **AI Service Mocks**: The `ai-services-unified.js` module is mocked to return predefined responses, preventing actual API costs during integration tests [tests/integration/mcp-server/direct-functions.test.js:147-152]().

**Sources:** [tests/integration/mcp-server/direct-functions.test.js:1-160](), [tests/integration/mcp-server/direct-functions.test.js:212-252]()

---

## End-to-End (E2E) Framework

Task Master features a robust E2E system designed to test the "AI in the loop" workflow.

### E2E Execution Flow

```mermaid
sequenceDiagram
    participant S as run_e2e.sh
    participant C as Task Master CLI
    participant H as e2e_helpers.sh
    participant AI as Anthropic API (Analysis)

    S->>S: Create timestamped run dir (tests/e2e/_runs/run_...)
    S->>C: task-master init
    S->>C: task-master parse-prd
    C-->>H: Output Telemetry (Cost)
    H->>H: extract_and_sum_cost()
    S->>S: Run Provider Matrix (Anthropic, OpenAI, etc.)
    S->>AI: analyze_log_with_llm(LOG_FILE)
    AI-->>S: JSON Analysis (Success/Failure/Scores)
    S->>S: Final Report + Total Cost
```

### Key E2E Components

1. **`run_e2e.sh`**: The main orchestrator. It sets up a fresh test environment, runs a sequence of commands (init, parse-prd, list, complexity, expand), and logs everything to `tests/e2e/log/` [tests/e2e/run_e2e.sh:187-200]().
2. **`e2e_helpers.sh`**: Contains utility functions for:
    - **Cost Tracking**: `extract_and_sum_cost` parses CLI telemetry to calculate the total USD spent during the test run [tests/e2e/e2e_helpers.sh:12-41]().
    - **LLM Analysis**: `analyze_log_with_llm` sends the entire test log to Claude to verify if steps actually succeeded (beyond just exit codes) and to score the quality of AI-generated tasks [tests/e2e/e2e_helpers.sh:44-130]().
3. **`run_fallback_verification.sh`**: A specialized script that iterates through all models marked as `fallback` in `supported-models.json` and verifies they can handle structured object generation via the `update-subtask` command [tests/e2e/run_fallback_verification.sh:3-12]().

**Sources:** [tests/e2e/run_e2e.sh:1-200](), [tests/e2e/e2e_helpers.sh:8-134](), [tests/e2e/run_fallback_verification.sh:3-165]()

---

## Test Utilities and Guidelines

### Testing Guidelines (`.cursor/rules/tests.mdc`)

The project enforces specific testing standards:
- **No Asynchronous Operations**: Unit tests should avoid real async calls where possible; use proper mocking instead [.cursor/rules/tests.mdc:8]().
- **Direct Action Testing**: For `Commander.js` commands, test the action handlers directly rather than mocking the entire command chain [.cursor/rules/tests.mdc:97-102]().
- **Mock Order**: Mocks must be defined *before* importing the modules under test [.cursor/rules/tests.mdc:44-55]().

### Global Helpers

- **`global.wait(ms)`**: A simple promise-based delay [tests/setup.js:38]().
- **`global.projectRoot`**: Absolute path to the repository root for consistent file referencing [tests/setup.js:42]().

**Sources:** [.cursor/rules/tests.mdc:1-102](), [tests/setup.js:38-42]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/dedupe.md](.claude/commands/dedupe.md)
- [.github/scripts/auto-close-duplicates.mjs](.github/scripts/auto-close-duplicates.mjs)
- [.github/scripts/backfill-duplicate-comments.mjs](.github/scripts/backfill-duplicate-comments.mjs)
- [.github/scripts/parse-metrics.mjs](.github/scripts/parse-metrics.mjs)
- [.github/workflows/auto-close-duplicates.yml](.github/workflows/auto-close-duplicates.yml)
- [.github/workflows/backfill-duplicate-comments.yml](.github/workflows/backfill-duplicate-comments.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/claude-dedupe-issues.yml](.github/workflows/claude-dedupe-issues.yml)
- [.github/workflows/claude-docs-trigger.yml](.github/workflows/claude-docs-trigger.yml)
- [.github/workflows/claude-docs-updater.yml](.github/workflows/claude-docs-updater.yml)
- [.github/workflows/claude-issue-triage.yml](.github/workflows/claude-issue-triage.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/log-issue-events.yml](.github/workflows/log-issue-events.yml)
- [.github/workflows/weekly-metrics-discord.yml](.github/workflows/weekly-metrics-discord.yml)
- [apps/cli/src/ui/components/header.component.ts](apps/cli/src/ui/components/header.component.ts)
- [apps/cli/src/utils/ui.ts](apps/cli/src/utils/ui.ts)
- [apps/cli/tsconfig.json](apps/cli/tsconfig.json)
- [jest.config.js](jest.config.js)
- [jest.resolver.cjs](jest.resolver.cjs)
- [packages/build-config/src/tsdown.base.ts](packages/build-config/src/tsdown.base.ts)
- [tests/integration/cli/complex-cross-tag-scenarios.test.js](tests/integration/cli/complex-cross-tag-scenarios.test.js)
- [tsdown.config.ts](tsdown.config.ts)

</details>



This document describes the GitHub Actions-based continuous integration and deployment infrastructure for the `task-master-ai` monorepo. The CI/CD system handles automated testing, pull request validation, automated documentation updates via AI, and release candidate management.

For information about the manual release process and changesets workflow, see [9.5 Release Process](). For build system configuration, see [9.2 Build System]().

---

## Purpose and Scope

The CI/CD pipeline ensures code quality through automated checks and streamlines the maintenance of documentation and releases. The system is divided into several specialized workflows:

1.  **CI Workflow** - Core validation (linting, type-checking, building, and testing).
2.  **Claude Documentation Updater** - AI-driven documentation synchronization using Claude Code.
3.  **Weekly Metrics** - Automated reporting of project health to Discord.
4.  **Issue Management** - AI-assisted triage and duplicate detection.

The system utilizes a shared dependency installation strategy and caching to minimize execution time across the monorepo.

---

## CI/CD Workflow Architecture

The following diagram shows the core CI workflow architecture and how jobs depend on each other to ensure a stable build.

**Core CI Pipeline Flow**

```mermaid
graph TD
    subgraph "Triggers"
        Push["Push to main/next"]
        PR["Pull Request"]
        Manual["workflow_dispatch"]
    end

    subgraph "Setup Phase"
        Install["install job<br/>npm ci"]
        Cache["actions/cache@v4<br/>node_modules"]
    end

    subgraph "Parallel Checks"
        Format["format-check job<br/>npm run format-check"]
        Typecheck["typecheck job<br/>turbo:typecheck"]
        Build["build job<br/>turbo:build"]
        Changeset["changeset-validation job<br/>validate-changesets.mjs"]
    end

    subgraph "Validation Phase"
        Test["test job<br/>npm run test:coverage"]
    end

    subgraph "Artifacts"
        BuildArt["build-artifacts<br/>(dist/)"]
        TestRes["test-results<br/>(coverage, junit)"]
    end

    Push --> Install
    PR --> Install
    Manual --> Install

    Install --> Cache
    Cache --> Format
    Cache --> Typecheck
    Cache --> Build
    Cache --> Changeset

    Format --> Test
    Typecheck --> Test
    Build --> Test
    Changeset --> Test

    Build --> BuildArt
    Test --> TestRes
```

**Sources:**
- [.github/workflows/ci.yml:1-225]()

---

## Core CI Workflow (ci.yml)

The primary CI workflow ([.github/workflows/ci.yml]()) runs on every push to `main` and `next`, as well as on all pull requests. It is designed for speed by running independent checks in parallel after a single installation step.

### Dependency Management and Caching
To optimize performance, the `install` job runs first and caches the `node_modules` directory based on the `package-lock.json` hash [[.github/workflows/ci.yml:25-46]](). Subsequent jobs restore this cache rather than re-running `npm install` [[.github/workflows/ci.yml:59-65]]().

### Build and Environment Injection
The `build` job compiles the entire monorepo using Turbo [[.github/workflows/ci.yml:137-161]](). During this process, several environment variables are injected into the build artifacts:
- `TM_PUBLIC_BASE_DOMAIN`
- `TM_PUBLIC_SUPABASE_URL`
- `TM_PUBLIC_SUPABASE_ANON_KEY`

These secrets are required for the CLI and core packages to communicate with the Hamster/Supabase backends [[.github/workflows/ci.yml:165-167]]().

### Automated Testing
The `test` job depends on all previous checks (format, typecheck, build, and changeset validation) [[.github/workflows/ci.yml:180]](). It downloads the build artifacts produced in the `build` job to ensure tests run against the actual code that will be distributed [[.github/workflows/ci.yml:201-206]]().
- **Coverage Thresholds**: The CI enforces coverage metrics using Jest. While the global threshold in the workflow is set to 0 to prevent blocking on experimental branches [[.github/workflows/ci.yml:209]](), the project's `jest.config.js` defines stricter 80% requirements for critical modules [[jest.config.js:47-67]]().

**Sources:**
- [.github/workflows/ci.yml:11-225]()
- [jest.config.js:45-70]()

---

## AI-Driven Documentation (Claude Code)

Task Master AI utilizes its own philosophy of AI-driven workflows to maintain its documentation. Two workflows coordinate to keep `apps/docs/` in sync with code changes.

**Documentation Sync Data Flow**

```mermaid
sequenceDiagram
    participant Git as GitHub (next branch)
    participant Trigger as Trigger Workflow
    participant Claude as Claude Documentation Updater
    participant AI as Claude Code Action
    participant PR as Pull Request (docs/auto-update-*)

    Git->>Trigger: Push to 'next' (excluding docs)
    Trigger->>Trigger: Get diff, commit msg, changed files
    Trigger->>Claude: Trigger via workflow_dispatch
    Claude->>AI: Analyze changes & update apps/docs/
    AI->>Claude: Modified markdown files
    Claude->>PR: Create PR with auto-update label
```

### Documentation Trigger
The `Trigger Claude Documentation Update` workflow ([.github/workflows/claude-docs-trigger.yml]()) monitors the `next` branch. It ignores changes that are already documentation-related or from bots [[.github/workflows/claude-docs-trigger.yml:7-15]](). It captures the commit message, the list of changed files, and the diff summary to provide context to the AI [[.github/workflows/claude-docs-trigger.yml:26-46]]().

### Documentation Updater
The `Claude Documentation Updater` ([.github/workflows/claude-docs-updater.yml]()) uses the `anthropics/claude-code-action@v1`. It is instructed to:
1. Analyze functionality changes [[.github/workflows/claude-docs-updater.yml:53]]().
2. Update relevant files in `apps/docs/` [[.github/workflows/claude-docs-updater.yml:56]]().
3. Update configuration docs if options changed [[.github/workflows/claude-docs-updater.yml:58]]().
4. Generate a Pull Request for human review [[.github/workflows/claude-docs-updater.yml:73-115]]().

**Sources:**
- [.github/workflows/claude-docs-trigger.yml:1-61]()
- [.github/workflows/claude-docs-updater.yml:1-116]()

---

## Automated Issue Management

The repository uses specialized workflows to manage GitHub issues using AI agents.

### Duplicate Detection
The `claude-dedupe-issues.yml` workflow (invoked via the `.claude/commands/dedupe.md` command) uses AI to:
1. Search for existing issues using diverse keywords via `gh search` [[.claude/commands/dedupe.md:12]]().
2. Filter false positives [[.claude/commands/dedupe.md:13]]().
3. Comment on issues with suspected duplicates and a 3-day auto-closure warning [[.claude/commands/dedupe.md:21-36]]().

### Issue Triage
The `claude-issue-triage.yml` workflow runs on new issues to automatically apply labels, assign priorities, and categorize reports based on the project's internal structure.

**Sources:**
- [.claude/commands/dedupe.md:1-38]()
- [.github/workflows/claude-dedupe-issues.yml:1-20]()

---

## Metrics and Reporting

To maintain visibility into project health, the `weekly-metrics-discord.yml` workflow runs every Monday [[.github/workflows/weekly-metrics-discord.yml:6]]().

### Metrics Collection
The workflow uses `github/issue-metrics` to calculate:
- **Issue Metrics**: Created vs. closed, average response time, and time to close [[.github/workflows/weekly-metrics-discord.yml:40-47]]().
- **PR Metrics**: Created vs. merged, average response time, and merge time [[.github/workflows/weekly-metrics-discord.yml:49-61]]().

### Discord Integration
The results are parsed by `.github/scripts/parse-metrics.mjs` [[.github/workflows/weekly-metrics-discord.yml:79]]() and sent to a Discord channel via a webhook [[.github/workflows/weekly-metrics-discord.yml:82-108]]().

**Sources:**
- [.github/workflows/weekly-metrics-discord.yml:1-109]()

---

## Build System Configuration

The CI pipeline relies on `tsdown` for bundling. The configuration is centralized in `packages/build-config`.

### Base Configuration
The `baseConfig` defines standard settings for all packages in the monorepo:
- **Format**: ESM [[packages/build-config/src/tsdown.base.ts:25]]().
- **Platform**: Node [[packages/build-config/src/tsdown.base.ts:26]]().
- **Externalization**: All `npm` dependencies are kept external, while workspace packages (prefix `@tm/`) are bundled [[packages/build-config/src/tsdown.base.ts:36]]().

### Environment Injection Logic
The root `tsdown.config.ts` includes a helper `getBuildTimeEnvs` that extracts all environment variables starting with `TM_PUBLIC_` and the `package.json` version [[tsdown.config.ts:10-31]](). These are then passed to the `env` option of `tsdown` to be replaced during the build process [[tsdown.config.ts:44]]().

**Sources:**
- [packages/build-config/src/tsdown.base.ts:23-37]()
- [tsdown.config.ts:10-46]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check-pre-release-mode.mjs](.github/scripts/check-pre-release-mode.mjs)
- [.github/scripts/release.mjs](.github/scripts/release.mjs)
- [.github/scripts/tag-extension.mjs](.github/scripts/tag-extension.mjs)
- [.github/scripts/utils.mjs](.github/scripts/utils.mjs)
- [.github/workflows/extension-ci.yml](.github/workflows/extension-ci.yml)
- [.github/workflows/extension-release.yml](.github/workflows/extension-release.yml)
- [.github/workflows/release-check.yml](.github/workflows/release-check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [apps/docs/best-practices/configuration-advanced.mdx](apps/docs/best-practices/configuration-advanced.mdx)
- [apps/extension/package.publish.json](apps/extension/package.publish.json)
- [apps/extension/src/index.ts](apps/extension/src/index.ts)
- [apps/extension/tsconfig.json](apps/extension/tsconfig.json)

</details>



This document describes the release management system for Task Master AI, including stable releases, release candidate (RC) pre-releases, version management, and the automated workflows that enforce release policy. For information about the build system that produces release artifacts, see [Build System](#9.2).

## Overview

Task Master AI uses a **Changesets-based release management system** with strict separation between stable releases and pre-release candidates. The system enforces the invariant that the `main` branch is never in pre-release mode, while feature branches can enter RC mode for testing. All releases are automated through GitHub Actions workflows.

**Key Components:**
- **Changesets**: Version management and changelog generation.
- **Pre-release Mode**: State machine tracking RC/stable modes via `.changeset/pre.json`.
- **GitHub Actions**: Automated release workflows with safety guards.
- **NPM Publishing**: Automated publishing with provenance tracking.
- **Extension Tagging**: Separate git tagging for VS Code extension releases to trigger marketplace publishing.

**Sources:** [.github/workflows/release.yml:1-167](), [.github/scripts/release.mjs:1-31]()

## Pre-release Mode State Machine

The release system maintains a state machine to track whether packages are in normal (stable) or pre-release mode. This state is stored in `.changeset/pre.json` and determines version suffixes and publishing behavior.

```mermaid
stateDiagram-v2
    [*] --> Normal: "Initial state"
    Normal --> PreRC: "npx changeset pre enter rc"
    PreRC --> Exit: "npx changeset pre exit"
    Exit --> Normal: "Delete .changeset/pre.json"
    
    Normal: Normal Mode<br/>no .changeset/pre.json<br/>Versions: 1.2.3
    PreRC: Pre-release RC Mode<br/>pre.json: {mode: "pre", tag: "rc"}<br/>Versions: 1.2.3-rc.0
    Exit: Exit Mode<br/>pre.json: {mode: "exit", tag: "rc"}<br/>Transition state only
    
    note right of Normal
        Allowed on: main branch only
        Triggered by: push to main
        Publishes: stable versions
    end note
    
    note right of PreRC
        Allowed on: feature branches only
        Triggered by: workflow_dispatch
        Publishes: 1.2.3-rc.X versions
    end note
    
    note right of Exit
        Temporary state before deletion
        Next changeset version removes pre.json
    end note
```

**State File Structure:**

When in pre-release mode, `.changeset/pre.json` contains:
```json
{
  "mode": "pre",
  "tag": "rc",
  "changesets": []
}
```

**Sources:** [.github/workflows/release.yml:112-135](), [.github/scripts/check-pre-release-mode.mjs:30-102]()

## Stable Release Workflow

Stable releases occur automatically when changes are pushed to the `main` branch. The workflow ensures the branch is not in pre-release mode before proceeding.

```mermaid
graph TB
    PushMain["git push origin main"] --> Trigger["release.yml triggered<br/>event_name: push<br/>ref: refs/heads/main"]
    
    Trigger --> CheckPreMode["check-pre-release-mode.mjs"]
    CheckPreMode -->|".changeset/pre.json exists<br/>mode === 'pre'"| FailPre["❌ Fail workflow<br/>Exit code 1"]
    CheckPreMode -->|"No pre.json or<br/>mode !== 'pre'"| Build["npm run turbo:build<br/>NODE_ENV=production"]
    
    Build --> Changesets["changesets/action@v1"]
    
    Changesets --> Decision{"Has<br/>changesets?"}
    Decision -->|"Yes, unpublished"| CreatePR["Create version PR<br/>Title: 'Version Packages'<br/>Updates: package.json + CHANGELOG.md"]
    Decision -->|"PR merged"| Publish["npm run release"]
    
    Publish --> SafetyCheck["Check & remove<br/>.changeset/pre.json<br/>(if exists)"]
    SafetyCheck --> TagExt["tag-extension.mjs<br/>Create extension@version tag"]
    TagExt --> NpmPublish["npx changeset publish<br/>NPM_CONFIG_PROVENANCE=true"]
    
    NpmPublish --> Success["✅ Published to npm<br/>Triggered extension-release.yml"]
    
    FailPre --> ShowInstructions["Display instructions:<br/>npx changeset pre exit<br/>git add -u<br/>git commit -m 'chore: exit pre-release mode'<br/>git push origin main"]
    
    CreatePR -.->|"Developer merges PR"| Trigger
```

**Workflow File:** [.github/workflows/release.yml:27-79]()

**Release Script Steps:**

1. **Pre-release Mode Check** ([.github/scripts/check-pre-release-mode.mjs:30-39]()):
   - Checks if `.changeset/pre.json` exists.
   - Fails if `mode === 'pre'`.

2. **Build Production Artifacts** ([.github/workflows/release.yml:62-69]()):
   - Runs `npm run turbo:build` with production environment variables.
   - Injects secrets: `TM_PUBLIC_BASE_DOMAIN`, `TM_PUBLIC_SUPABASE_URL`, `TM_PUBLIC_SUPABASE_ANON_KEY`.

3. **Changesets Action** ([.github/workflows/release.yml:71-78]()):
   - Executes `npm run version` to create version PR.
   - Executes `npm run release` when PR is merged.

4. **Release Orchestration** ([.github/scripts/release.mjs:12-28]()):
   - Removes `.changeset/pre.json` if it exists (safety net).
   - Runs `tag-extension.mjs` to tag the extension.
   - Runs `npx changeset publish` for npm packages.

**Sources:** [.github/workflows/release.yml:27-79](), [.github/scripts/release.mjs:1-31](), [.github/scripts/check-pre-release-mode.mjs:30-102]()

## RC Release Workflow

RC (Release Candidate) releases are manually triggered via `workflow_dispatch` and can only run on non-main branches. They automatically manage pre-release mode state.

```mermaid
graph TB
    Manual["Manual trigger<br/>workflow_dispatch"] --> Guard["dispatch-guard job"]
    
    Guard --> CheckBranch{"ref === <br/>'refs/heads/main'?"}
    CheckBranch -->|"Yes"| FailGuard["❌ Fail: RC only for branches<br/>Exit code 1"]
    CheckBranch -->|"No"| RCJob["rc job starts"]
    
    RCJob --> EnterRC["Enter RC mode script"]
    
    EnterRC --> CheckState{"Check<br/>.changeset/pre.json"}
    CheckState -->|"No pre.json"| EnterNew["npx changeset pre enter rc"]
    CheckState -->|"mode === 'exit'"| ReEnter["npx changeset pre enter rc"]
    CheckState -->|"mode === 'pre'<br/>tag !== 'rc'"| SwitchTag["npx changeset pre exit<br/>npx changeset pre enter rc"]
    CheckState -->|"mode === 'pre'<br/>tag === 'rc'"| AlreadyIn["Already in RC mode<br/>Continue"]
    
    EnterNew --> VersionRC["npx changeset version"]
    ReEnter --> VersionRC
    SwitchTag --> VersionRC
    AlreadyIn --> VersionRC
    
    VersionRC --> Format["npm run format"]
    Format --> BuildRC["npm run turbo:build<br/>NODE_ENV=production"]
    BuildRC --> PublishRC["npx changeset publish<br/>Tag: -rc.X suffix"]
    PublishRC --> Commit["git-auto-commit-action<br/>Message: 'chore: rc version bump [skip ci]'<br/>Branch: current branch"]
    
    Commit --> SuccessRC["✅ Published RC to npm<br/>Version: X.Y.Z-rc.N"]
    
    FailGuard --> ShowError["Display error:<br/>workflow_dispatch for RC<br/>on non-main branches only"]
```

**Workflow Guards:**

1. **Dispatch Guard Job** ([.github/workflows/release.yml:17-25]()):
   - Fails immediately if `workflow_dispatch` triggered on `main`.
   - Ensures RC releases never occur on `main` branch.

2. **RC Job Conditional** ([.github/workflows/release.yml:82]()):
   - Only runs when: `github.event_name == 'workflow_dispatch' && github.ref != 'refs/heads/main'`.

**RC Mode Entry Logic** ([.github/workflows/release.yml:112-135]()):
The workflow checks for the existence of `.changeset/pre.json` and uses `jq` to parse the `mode` and `tag`. It transitions the repository into `rc` mode using `npx changeset pre enter rc` if it's not already there.

**Auto-commit Configuration** ([.github/workflows/release.yml:162-166]()):
- Uses `stefanzweifel/git-auto-commit-action@v5`.
- Commits version bumps with `[skip ci]` to prevent recursive workflow triggers.
- Pushes to the manual trigger branch.

**Sources:** [.github/workflows/release.yml:80-167](), [.github/workflows/release.yml:17-25]()

## PR Validation System

Pull requests to `main` are automatically validated to ensure they are not in pre-release mode. This prevents accidental merges of RC-versioned code into the production branch.

```mermaid
graph LR
    PR["Pull Request<br/>→ main branch"] --> Trigger["release-check.yml<br/>triggered"]
    
    Trigger --> CheckScript["check-pre-release-mode.mjs<br/>Context: 'pull_request'"]
    
    CheckScript --> ReadPre["Read .changeset/pre.json<br/>from PR branch"]
    
    ReadPre --> CheckMode{"pre.json<br/>exists?"}
    CheckMode -->|"No"| PassCheck["✅ Pass check<br/>Allow merge"]
    CheckMode -->|"Yes"| ParseMode["Parse JSON<br/>Check mode field"]
    
    ParseMode --> IsActive{"mode === <br/>'pre'?"}
    IsActive -->|"No"| PassCheck
    IsActive -->|"Yes"| FailCheck["❌ Fail PR check<br/>Block merge"]
    
    FailCheck --> ShowFix["Display fix instructions:<br/><br/>npx changeset pre exit<br/>git add -u<br/>git commit -m 'chore: exit pre-release mode'<br/>git push<br/><br/>Then update PR"]
```

**Workflow Configuration:**

| Setting | Value |
|---------|-------|
| Trigger | `pull_request` to `main` branch |
| Concurrency Group | `release-check-${{ github.head_ref }}` |
| Cancel in Progress | `true` |

**Check Script Behavior** ([.github/scripts/check-pre-release-mode.mjs:30-102]()):
The script `check-pre-release-mode.mjs` identifies the context (e.g., `pull_request` vs `main`) and provides specific terminal commands to help the developer exit pre-release mode before merging.

**Sources:** [.github/workflows/release-check.yml:1-22](), [.github/scripts/check-pre-release-mode.mjs:52-67]()

## Extension Release Pipeline

The VS Code extension release is decoupled from NPM publishing. It is triggered by a specific git tag format.

### Extension Release Trigger
The `extension-release.yml` workflow is triggered by tags matching `extension@*` ([.github/workflows/extension-release.yml:5-6]()).

### Extension Release Steps
1. **Build and Package**: Runs `npm run build` and `npm run package` within `apps/extension` ([.github/workflows/extension-release.yml:44-54]()).
2. **VSIX Creation**: Uses `vsce package --no-dependencies` inside `apps/extension/vsix-build` ([.github/workflows/extension-release.yml:56-61]()).
3. **Marketplace Publication**:
    - **VS Code Marketplace**: Published via `vsce publish` using `VSCE_PAT` ([.github/workflows/extension-release.yml:74-80]()).
    - **Open VSX Registry**: Published via `ovsx publish` using `OVSX_PAT` ([.github/workflows/extension-release.yml:84-89]()).

### Extension Tagging Script
The `tag-extension.mjs` script automates tag creation during the main release process.

```mermaid
graph TB
    Release["Release script<br/>.github/scripts/release.mjs"] --> TagScript["node tag-extension.mjs"]
    
    TagScript --> ReadPkg["Read apps/extension/package.json"]
    ReadPkg --> Extract["Extract pkg.name and pkg.version"]
    
    Extract --> Construct["Construct tag:<br/>tag = `${pkg.name}@${pkg.version}`"]
    
    Construct --> CheckExists["tagExistsOnRemote(tag, 'origin')"]
    
    CheckExists -->|"true"| Skip["Log: 'Tag already exists'<br/>Return false"]
    CheckExists -->|"false"| CreateLocal["git tag extension@X.Y.Z"]
    
    CreateLocal --> PushRemote["git push origin extension@X.Y.Z"]
    
    PushRemote --> Success["✅ Tag created<br/>Triggers extension-release.yml"]
```

**Sources:** [.github/workflows/extension-release.yml:1-111](), [.github/scripts/tag-extension.mjs:1-34](), [.github/scripts/utils.mjs:63-88]()

## Release Script Utilities

The `.github/scripts/utils.mjs` module provides shared utilities for release automation.

**Key Functions:**

| Function | Purpose | Returns |
|----------|---------|---------|
| `findRootDir(startDir)` | Locates monorepo root by finding `package.json` with `task-master-ai` name | String (directory path) |
| `runCommand(cmd, args, opts)` | Executes shell command with error handling | SpawnSync result |
| `getPackageVersion(path)` | Reads version from `package.json` | String (version) |
| `tagExistsOnRemote(tag, remote)` | Checks if git tag exists on remote | Boolean |
| `createAndPushTag(tag, remote)` | Creates local tag and pushes to remote | Boolean (created) |

**Sources:** [.github/scripts/utils.mjs:1-89]()

## Safety Mechanisms

The release system includes multiple safety mechanisms to prevent accidental releases or misconfigurations.

**Safety Table:**

| Mechanism | Location | Prevents |
|-----------|----------|----------|
| Dispatch Guard | [.github/workflows/release.yml:17-25]() | Manual RC trigger on main branch. |
| Pre-release Check | [.github/scripts/check-pre-release-mode.mjs:30-39]() | Stable release while in RC mode. |
| PR Validation | [.github/workflows/release-check.yml:13-21]() | Merging RC branches to main. |
| Pre.json Removal | [.github/scripts/release.mjs:14-19]() | Publishing with stale pre-release state. |
| Tag Existence Check | [.github/scripts/utils.mjs:54-60]() | Duplicate tag creation. |
| Command Error Handling | [.github/scripts/utils.mjs:31-34]() | Continuing after failed commands. |

**NPM Provenance:**
All npm publishes include provenance metadata ([.github/workflows/release.yml:78](), [.github/workflows/release.yml:160]()) via `NPM_CONFIG_PROVENANCE: true`. This enables supply chain verification by linking published packages to their source code and build environment.

**Sources:** [.github/workflows/release.yml:9](), [.github/workflows/release-check.yml:8-10](), [.github/scripts/check-pre-release-mode.mjs:52-87](), [.github/scripts/release.mjs:14-19]()

## Manual Release Operations

While releases are automated, developers may need to perform manual operations during development.

**Creating a Changeset:**
```bash
npx changeset add
```
Follow prompts to select packages and version bump types.

**Entering Pre-release Mode (for testing):**
```bash
# On a feature branch
npx changeset pre enter rc
npx changeset version
```

**Exiting Pre-release Mode:**
```bash
# Required before merging to main
npx changeset pre exit
git add .
git commit -m "chore: exit pre-release mode"
git push
```

**Sources:** [.github/workflows/release.yml:7](), [.github/workflows/release.yml:112-135]()

---

# Page: Architecture Patterns

# Architecture Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/architecture.mdc](.cursor/rules/architecture.mdc)
- [.cursor/rules/commands.mdc](.cursor/rules/commands.mdc)
- [.cursor/rules/mcp.mdc](.cursor/rules/mcp.mdc)
- [.cursor/rules/new_features.mdc](.cursor/rules/new_features.mdc)
- [.cursor/rules/utilities.mdc](.cursor/rules/utilities.mdc)
- [.github/scripts/sync-manifest-version.mjs](.github/scripts/sync-manifest-version.mjs)
- [.mcpbignore](.mcpbignore)
- [apps/docs/capabilities/task-structure.mdx](apps/docs/capabilities/task-structure.mdx)
- [apps/mcp/src/shared/utils.ts](apps/mcp/src/shared/utils.ts)
- [icon.png](icon.png)
- [manifest.json](manifest.json)
- [packages/tm-bridge/src/update-bridge.ts](packages/tm-bridge/src/update-bridge.ts)
- [packages/tm-core/src/common/types/index.ts](packages/tm-core/src/common/types/index.ts)
- [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts](packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts)
- [packages/tm-core/src/modules/tasks/entities/task.entity.spec.ts](packages/tm-core/src/modules/tasks/entities/task.entity.spec.ts)
- [packages/tm-core/tests/integration/storage/task-metadata-extraction.test.ts](packages/tm-core/tests/integration/storage/task-metadata-extraction.test.ts)
- [scripts/modules/utils.js](scripts/modules/utils.js)
- [taskmaster.mcpb](taskmaster.mcpb)

</details>



This document describes the key architectural patterns used throughout the Task Master AI codebase. These patterns enable the system to support dual execution models (CLI and MCP), provide flexible storage abstractions, ensure concurrency safety in multi-process environments, and maintain a clean separation of concerns across the monorepo.

---

## Pattern Overview

Task Master AI employs several core architectural patterns:

- **Dual Execution Model**: Separate CLI and MCP server interfaces converging at shared core logic.
- **Storage Abstraction Layer**: Unified interface for file-based and API-based storage.
- **Provider Registry**: Dynamic registration system for 20+ AI providers with role-based selection.
- **Atomic File Operations**: Lock-based concurrency control with atomic write-rename patterns.
- **Bridge Pattern**: MCP tools delegating to "Direct Function" implementations.
- **Monorepo Package Structure**: Clear separation between apps (CLI, MCP, Extension) and shared packages (`tm-core`, `tm-bridge`).

---

## Dual Execution Model

The system provides two distinct entry points—CLI and MCP server—that share the same underlying business logic. This pattern allows human developers and AI agents to access identical functionality through different interfaces optimized for their specific interaction models.

### Architecture Diagram: Natural Language to Code Entity Space

This diagram shows how user intents (Natural Language) flow through the system entry points to specific code entities.

```mermaid
graph TB
    subgraph "Natural Language Space (User Intent)"
        USER_CLI["'task-master add-task ...'"]
        AI_MCP["'I need to add a task to the list'"]
    end
    
    subgraph "Entry Point Space (Code Entities)"
        CLI_BIN["bin/task-master.js"]
        MCP_BIN["dist/mcp-server.js"]
    end
    
    subgraph "Command & Tool Layer"
        COMMANDS_JS["scripts/modules/commands.js<br/>(registerAllCommands)"]
        TOOLS_INDEX["mcp-server/src/tools/index.js<br/>(registerTaskMasterTools)"]
    end
    
    subgraph "Logic Convergence"
        TASK_MGR["scripts/modules/task-manager.js"]
        DIRECT_FN["mcp-server/src/core/direct-functions/"]
        AI_UNIFIED["scripts/modules/ai-services-unified.js"]
    end

    USER_CLI --> CLI_BIN
    AI_MCP --> MCP_BIN
    
    CLI_BIN --> COMMANDS_JS
    MCP_BIN --> TOOLS_INDEX
    
    COMMANDS_JS --> TASK_MGR
    TOOLS_INDEX --> DIRECT_FN
    
    TASK_MGR --> AI_UNIFIED
    DIRECT_FN --> TASK_MGR
```

**Sources:** [manifest.json:15-28](), [.cursor/rules/architecture.mdc:10-19](), [.cursor/rules/mcp.mdc:10-15](), [.cursor/rules/commands.mdc:21-32]()

### Implementation Details

- **CLI Entry**: Defined in `scripts/modules/commands.js`, using Commander.js to parse options and invoke core logic [scripts/modules/commands.js:12-19]().
- **MCP Entry**: The `manifest.json` specifies `dist/mcp-server.js` as the entry point [manifest.json:17](). It uses FastMCP to register tools like `get_tasks` and `parse_prd` [manifest.json:59-88]().
- **Shared Logic**: Both interfaces call into `scripts/modules/task-manager.js` for CRUD operations and `scripts/modules/ai-services-unified.js` for LLM interactions [.cursor/rules/architecture.mdc:20-27]().

---

## Storage Abstraction Layer

The storage system uses an abstraction layer to support both local file-based storage (Solo Mode) and cloud API-based storage (Team Mode).

### Storage Implementation Diagram

```mermaid
graph TB
    subgraph "Storage Interface"
        ISTORAGE["IStorage Interface<br/>(packages/tm-core/src/common/interfaces/storage.interface.ts)"]
    end
    
    subgraph "File Implementation"
        FILE_STORAGE["FileStorage Class<br/>(packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts)"]
        FILE_OPS["FileOperations<br/>(Atomic writes/locks)"]
        PATH_RES["PathResolver<br/>(tasks.json resolution)"]
    end
    
    subgraph "Data Entities"
        TASK_JSON["tasks.json<br/>(Tagged Task Lists)"]
        STATE_JSON["state.json<br/>(Current Tag/Migration)"]
    end

    ISTORAGE <|-- FILE_STORAGE
    FILE_STORAGE --> FILE_OPS
    FILE_STORAGE --> PATH_RES
    FILE_OPS --> TASK_JSON
    PATH_RES --> STATE_JSON
```

**Sources:** [packages/tm-core/src/modules/storage/adapters/file-storage/file-storage.ts:33-44](), [.cursor/rules/architecture.mdc:86-99]()

### Tagged Task Lists Pattern
The system transitioned from a flat array to a "Tagged Task Lists" structure.
- **Data Structure**: `tasks.json` contains top-level keys representing tags (e.g., "master", "feature-x") [.cursor/rules/architecture.mdc:88-99]().
- **Migration**: A "Silent Migration" pattern automatically transforms legacy formats to the tagged format upon the first read [.cursor/rules/architecture.mdc:103-104]().
- **State Management**: `state.json` tracks the `currentTag` to determine which list is active during CLI/MCP operations [.cursor/rules/architecture.mdc:106-107]().

---

## Atomic File Operations and Concurrency

To prevent data corruption when multiple processes (e.g., a CLI command and an AI agent via MCP) access `tasks.json` simultaneously, Task Master implements a robust locking and atomic write pattern.

### Concurrency Safety Flow

```mermaid
sequenceDiagram
    participant Process as CLI or MCP Process
    participant Lock as .lock File
    participant Storage as tasks.json
    participant Temp as tasks.json.tmp

    Process->>Lock: withFileLock(filepath)
    Note over Lock: Uses 'wx' flag for atomic creation
    Lock-->>Process: Lock Acquired
    Process->>Storage: readJSON()
    Process->>Process: Modify Data in Memory
    Process->>Temp: writeFileSync(tempPath)
    Process->>Storage: renameSync(tempPath, originalPath)
    Note over Storage: Atomic FS Rename
    Process->>Lock: unlinkSync(lockPath)
    Lock-->>Process: Lock Released
```

**Sources:** [scripts/modules/utils.js:25-29](), [scripts/modules/utils.js:70-180](), [scripts/modules/utils.js:456-546]()

### Implementation Details
- **Locking**: `withFileLock` uses a `.lock` file with a stale-age check (10 seconds) to prevent deadlocks from crashed processes [scripts/modules/utils.js:28](), [scripts/modules/utils.js:101-140]().
- **Atomic Writes**: Data is never written directly to the target file. It is written to a temporary file and then moved using `fs.rename`, which is an atomic operation on most filesystems [scripts/modules/utils.js:531]().
- **Sync/Async Support**: The system provides both `withFileLock` (async) and `withFileLockSync` (sync) to accommodate different parts of the legacy and modern codebase [scripts/modules/utils.js:80](), [scripts/modules/utils.js:193]().

---

## Provider Registry and AI Service Layer

Task Master uses a unified AI service layer that abstracts the complexities of different LLM providers (Anthropic, OpenAI, Perplexity, etc.).

### AI Service Architecture

| Component | Responsibility | Source |
| :--- | :--- | :--- |
| `ai-services-unified.js` | Centralized interface; handles role-based model selection (main/research/fallback) and retry logic. | [.cursor/rules/architecture.mdc:39-47]() |
| `src/ai-providers/` | Provider-specific wrappers for Vercel AI SDK adapters. | [.cursor/rules/architecture.mdc:49-52]() |
| `config-manager.js` | Resolves model IDs and parameters (temperature, maxTokens) from `.taskmasterconfig`. | [.cursor/rules/utilities.mdc:81-97]() |

**Sources:** [.cursor/rules/architecture.mdc:39-52](), [.cursor/rules/utilities.mdc:81-97]()

---

## Bridge Pattern: MCP Tools

MCP tools act as a bridge to the core CLI logic. To ensure consistency and avoid duplication, the MCP server uses "Direct Functions" that wrap core CLI modules.

### Logger Wrapper Pattern
A key part of the bridge pattern is the **Logger Wrapper**. MCP tools receive a FastMCP logger, but core logic functions expect a specific logging interface.
- **Implementation**: Direct functions wrap the FastMCP `log` object into a `logWrapper` with `.info`, `.warn`, `.error`, and `.success` methods before passing it to core logic [.cursor/rules/mcp.mdc:91-113]().
- **Silent Mode**: Direct functions often use `enableSilentMode()` to suppress standard console output (spinners, boxes) that would break MCP JSON responses, while still allowing the `logWrapper` to send structured logs back to the client [.cursor/rules/mcp.mdc:117-130]().

**Sources:** [.cursor/rules/mcp.mdc:91-130](), [.cursor/rules/utilities.mdc:115-130]()

---

## Monorepo and Bundling

Task Master is organized as a monorepo using npm workspaces [package.json:16]().

### Distribution Strategy
- **Npx-based Execution**: The primary distribution method is via `npx task-master-ai`, which executes the bundled `dist/mcp-server.js` [manifest.json:17-20]().
- **MCPB Bundling**: For Claude Desktop integration, the system creates a `.mcpb` bundle containing only the `manifest.json` and `icon.png`, relying on `npx` to fetch the actual code at runtime [taskmaster.mcpb:1-30](), [.mcpbignore:1-12]().

**Sources:** [package.json:16](), [manifest.json:17-20](), [.mcpbignore:1-12]()

---

# Page: Claude Code Plugin and Slash Commands

# Claude Code Plugin and Slash Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/rules/cursor_rules.mdc](assets/rules/cursor_rules.mdc)
- [assets/rules/dev_workflow.mdc](assets/rules/dev_workflow.mdc)
- [assets/rules/self_improve.mdc](assets/rules/self_improve.mdc)
- [assets/rules/taskmaster.mdc](assets/rules/taskmaster.mdc)
- [docs/examples/claude-code-usage.md](docs/examples/claude-code-usage.md)
- [index.js](index.js)
- [mcp-server/src/core/direct-functions/initialize-project.js](mcp-server/src/core/direct-functions/initialize-project.js)
- [mcp-server/src/tools/initialize-project.js](mcp-server/src/tools/initialize-project.js)
- [scripts/modules/update-config-tokens.js](scripts/modules/update-config-tokens.js)
- [src/ai-providers/claude-code.js](src/ai-providers/claude-code.js)

</details>



The `claude-code-plugin` package (integrated within the Task Master ecosystem) provides a specialized integration layer between Task Master's task management capabilities and the **Claude Code CLI**. It allows developers to leverage Claude's agentic coding capabilities while maintaining a structured, task-driven workflow. This integration is surfaced through a comprehensive set of slash commands that bridge the gap between high-level project requirements and low-level code execution.

## Overview and Purpose

The primary purpose of the Claude Code integration is to provide a "No API Key" experience for users who already have the Claude Code CLI installed and authenticated [src/ai-providers/claude-code.js:3-12](). It acts as a custom AI provider that wraps the local Claude Agent SDK, enabling Task Master to perform complex operations like PRD parsing, complexity analysis, and automated task updates without direct Anthropic API billing [src/ai-providers/claude-code.js:27-33]().

### Key Integration Features
*   **OAuth Authentication**: Uses the `CLAUDE_CODE_OAUTH_TOKEN` managed by the Claude Code CLI [src/ai-providers/claude-code.js:7-9]().
*   **Model Flexibility**: Supports Claude models including `opus` and `sonnet` via the CLI bridge [docs/examples/claude-code-usage.md:34-38]().
*   **Command-Specific Settings**: Allows fine-grained control over `maxTurns`, `permissionMode`, and `allowedTools` on a per-command basis [docs/examples/claude-code-usage.md:119-132]().

**Sources:** [src/ai-providers/claude-code.js:1-60](), [docs/examples/claude-code-usage.md:1-40]()

---

## Data Flow: Natural Language to Code Entity

The following diagram illustrates how a natural language request (via a Slash Command or PRD) is transformed into structured code entities within the Task Master system using the Claude Code provider.

### Transformation Pipeline
"Natural Language Space" (User Intent) -> "Code Entity Space" (Structured Tasks)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input / PRD File"]
        B["Slash Command (e.g., /parse-prd)"]
    end

    subgraph "Claude Code Integration Layer"
        C["ClaudeCodeProvider (BaseAIProvider)"]
        D["ai-sdk-provider-claude-code"]
        E["Claude Code CLI (Local Binary)"]
    end

    subgraph "Code Entity Space"
        F["tasks.json (Task Schema)"]
        G["state.json (Project Context)"]
        H["TaskMaster Core Logic"]
    end

    A --> B
    B --> H
    H --> C
    C -- "execSync('claude')" --> E
    E -- "OAuth Token" --> D
    D -- "Structured Output" --> H
    H -- "fs.writeFileSync" --> F
    H -- "Update Metadata" --> G
```

**Sources:** [src/ai-providers/claude-code.js:14-21](), [src/ai-providers/claude-code.js:103-135](), [docs/examples/claude-code-usage.md:41-58]()

---

## Slash Command Organization

The system supports 46+ commands (often referred to as slash commands in the context of AI IDEs like Cursor or Claude Code). These are organized into functional categories to manage the project lifecycle.

### Command Categories and Key Functions

| Category | Primary Commands | Core Function/Class |
| :--- | :--- | :--- |
| **Initialization** | `init`, `initialize_project` | `initializeProjectDirect` [mcp-server/src/tools/initialize-project.js:10-14]() |
| **Task Definition** | `parse-prd`, `add-task` | `parse_prd` [assets/rules/taskmaster.mdc:45-49]() |
| **Analysis** | `analyze-complexity` | `analyze_project_complexity` [assets/rules/taskmaster.mdc:13-14]() |
| **Execution** | `next`, `list`, `show` | `get_tasks`, `next_task` [assets/rules/dev_workflow.mdc:14-23]() |
| **Modification** | `update-task`, `set-status` | `set_task_status` [assets/rules/dev_workflow.mdc:45-46]() |
| **Context** | `add-tag`, `use-tag` | `Tagged Task Lists System` [assets/rules/taskmaster.mdc:15-16]() |

### Command Execution Architecture

```mermaid
graph LR
    subgraph "Command Trigger"
        CLI["task-master CLI"]
        MCP["MCP Server Tool"]
    end

    subgraph "Implementation Layer"
        Core["@tm/core logic"]
        Init["initializeProject()"]
        PRD["parsePRD()"]
    end

    subgraph "Provider Dispatch"
        P_Reg["Provider Registry"]
        CC_Prov["ClaudeCodeProvider"]
        Anth_Prov["AnthropicProvider"]
    end

    CLI --> Core
    MCP --> Core
    Core --> Init
    Core --> PRD
    PRD --> P_Reg
    P_Reg --> CC_Prov
    P_Reg --> Anth_Prov
```

**Sources:** [index.js:67-98](), [mcp-server/src/tools/initialize-project.js:61-84](), [assets/rules/taskmaster.mdc:7-16]()

---

## Claude Code Provider Implementation Details

The `ClaudeCodeProvider` class extends `BaseAIProvider` and implements the specific logic required to talk to the local Claude binary.

### Key Implementation Logic
*   **Environment Isolation**: To prevent conflicts between global Anthropic API keys and the Claude Code OAuth flow, the provider temporarily unsets `ANTHROPIC_API_KEY` during client initialization [src/ai-providers/claude-code.js:111-122]().
*   **Explicit JSON Schema**: Unlike standard API providers, Claude Code requires `needsExplicitJsonSchema = true` to ensure structured data is returned correctly from the agentic loop [src/ai-providers/claude-code.js:50]().
*   **Availability Check**: Uses `execSync('claude --version')` to verify the CLI is installed before attempting operations [src/ai-providers/claude-code.js:81-83]().

### Advanced Configuration Settings
Users can configure the behavior of Claude Code within `.taskmaster/config.json`:

```json
{
  "claudeCode": {
    "maxTurns": 5,
    "permissionMode": "acceptEdits",
    "allowedTools": ["Read", "LS"]
  }
}
```
*   `maxTurns`: Limits the conversation depth for complex refactors [docs/examples/claude-code-usage.md:88-89]().
*   `permissionMode`: Controls security for file system operations (`default`, `acceptEdits`, `plan`, `bypassPermissions`) [docs/examples/claude-code-usage.md:98]().

**Sources:** [src/ai-providers/claude-code.js:34-53](), [src/ai-providers/claude-code.js:103-158](), [docs/examples/claude-code-usage.md:87-116]()

---

## Project Initialization Workflow

The initialization process is the entry point for the plugin. It sets up the directory structure and rules required for Claude Code to function effectively with Task Master.

### `initializeProjectDirect` Function
This function in the MCP layer wraps the core initialization logic:
1.  **CWD Management**: Temporarily changes the process directory to the `projectRoot` [mcp-server/src/core/direct-functions/initialize-project.js:61]().
2.  **Profile Selection**: Defaults to the `cursor` rule profile if none are specified, ensuring compatible `.mdc` files are created [mcp-server/src/core/direct-functions/initialize-project.js:80-85]().
3.  **Silent Mode**: Enables silent mode to prevent interactive prompts from hanging the MCP connection [mcp-server/src/core/direct-functions/initialize-project.js:63]().

**Sources:** [mcp-server/src/core/direct-functions/initialize-project.js:19-48](), [mcp-server/src/core/direct-functions/initialize-project.js:64-88]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/dev_workflow.mdc](.cursor/rules/dev_workflow.mdc)
- [.cursor/rules/taskmaster.mdc](.cursor/rules/taskmaster.mdc)
- [.github/scripts/sync-manifest-version.mjs](.github/scripts/sync-manifest-version.mjs)
- [.mcpbignore](.mcpbignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README-task-master.md](README-task-master.md)
- [README.md](README.md)
- [apps/cli/CHANGELOG.md](apps/cli/CHANGELOG.md)
- [apps/cli/src/commands/loop.command.spec.ts](apps/cli/src/commands/loop.command.spec.ts)
- [apps/cli/src/commands/loop.command.ts](apps/cli/src/commands/loop.command.ts)
- [apps/docs/CHANGELOG.md](apps/docs/CHANGELOG.md)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/extension/CHANGELOG.md](apps/extension/CHANGELOG.md)
- [apps/extension/package.json](apps/extension/package.json)
- [apps/mcp/CHANGELOG.md](apps/mcp/CHANGELOG.md)
- [icon.png](icon.png)
- [manifest.json](manifest.json)
- [mcp-server/src/core/direct-functions/models.js](mcp-server/src/core/direct-functions/models.js)
- [mcp-server/src/tools/models.js](mcp-server/src/tools/models.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/ai-sdk-provider-grok-cli/CHANGELOG.md](packages/ai-sdk-provider-grok-cli/CHANGELOG.md)
- [packages/build-config/CHANGELOG.md](packages/build-config/CHANGELOG.md)
- [packages/claude-code-plugin/CHANGELOG.md](packages/claude-code-plugin/CHANGELOG.md)
- [packages/claude-code-plugin/package.json](packages/claude-code-plugin/package.json)
- [packages/tm-core/CHANGELOG.md](packages/tm-core/CHANGELOG.md)
- [packages/tm-core/src/index.ts](packages/tm-core/src/index.ts)
- [packages/tm-core/src/modules/loop/index.ts](packages/tm-core/src/modules/loop/index.ts)
- [packages/tm-core/src/modules/loop/loop-domain.ts](packages/tm-core/src/modules/loop/loop-domain.ts)
- [packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap](packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap)
- [packages/tm-core/src/modules/loop/presets/default.ts](packages/tm-core/src/modules/loop/presets/default.ts)
- [packages/tm-core/src/modules/loop/presets/duplication.ts](packages/tm-core/src/modules/loop/presets/duplication.ts)
- [packages/tm-core/src/modules/loop/presets/entropy.ts](packages/tm-core/src/modules/loop/presets/entropy.ts)
- [packages/tm-core/src/modules/loop/presets/linting.ts](packages/tm-core/src/modules/loop/presets/linting.ts)
- [packages/tm-core/src/modules/loop/presets/test-coverage.ts](packages/tm-core/src/modules/loop/presets/test-coverage.ts)
- [packages/tm-core/src/modules/loop/services/loop.service.spec.ts](packages/tm-core/src/modules/loop/services/loop.service.spec.ts)
- [packages/tm-core/src/modules/loop/services/loop.service.ts](packages/tm-core/src/modules/loop/services/loop.service.ts)
- [packages/tm-core/src/modules/loop/types.ts](packages/tm-core/src/modules/loop/types.ts)
- [scripts/dev.js](scripts/dev.js)
- [scripts/init.js](scripts/init.js)
- [scripts/modules/ai-services-unified.js](scripts/modules/ai-services-unified.js)
- [scripts/modules/config-manager.js](scripts/modules/config-manager.js)
- [scripts/modules/supported-models.json](scripts/modules/supported-models.json)
- [scripts/modules/task-manager/is-task-dependent.js](scripts/modules/task-manager/is-task-dependent.js)
- [scripts/modules/task-manager/models.js](scripts/modules/task-manager/models.js)
- [scripts/modules/utils.js](scripts/modules/utils.js)
- [src/ai-providers/index.js](src/ai-providers/index.js)
- [taskmaster.mcpb](taskmaster.mcpb)
- [tests/unit/ai-services-unified.test.js](tests/unit/ai-services-unified.test.js)

</details>



This page provides definitions for codebase-specific terminology, architectural patterns, and domain concepts used throughout the Task Master AI system.

## Core System Concepts

### Tagged Task List
A management system where tasks are organized under "tags" (similar to Git branches). This allows developers to maintain different sets of tasks for different features or experimental branches without mixing them.
*   **Implementation**: Tasks are stored in a keyed JSON object where each key is a tag name.
*   **Key Files**: `tasks.json` structure handled by `FileStorage` [[packages/tm-core/src/index.ts:50-50]]().
*   **Code Pointer**: `_readAvailableTags` in the AI service layer parses these keys [[scripts/modules/ai-services-unified.js:198-235]]().

### Solo Mode vs. Team Mode
The two primary operating models for the system:
*   **Solo Mode**: Local-first execution using file-based storage in the `.taskmaster` directory.
*   **Team Mode**: Cloud-synchronized execution using Hamster/Supabase for shared task state across teams.
*   **Code Pointer**: `AuthManager` handles session validation to determine if the system should suppress local config warnings (indicating API/Team mode) [[scripts/dev.js:42-51]]().

### MCP (Model Context Protocol)
An open protocol that enables AI models (like Claude) to safely interact with local tools and data. Task Master acts as an MCP server, exposing task management functions as "tools".
*   **Binary**: `task-master-mcp` [[package.json:9-9]]().
*   **Implementation**: Uses the `fastmcp` library [[package.json:100-100]]().

---

## Architectural Terms

### Provider Registry
A centralized registry pattern used to manage multiple AI service providers (Anthropic, OpenAI, Google, etc.). It allows the system to dynamically resolve which AI engine to use based on the user's configuration.
*   **Class**: `ProviderRegistry` [[scripts/modules/ai-services-unified.js:60-60]]().
*   **Registry Logic**: Checks a static `PROVIDERS` map before falling back to the dynamic registry [[scripts/modules/ai-services-unified.js:90-105]]().

### Loop System
An automated task execution engine that orchestrates AI agents through repetitive "loops" to solve complex problems, run tests, or perform linting fixes.
*   **Presets**: `default`, `test-coverage`, `linting`, `duplication`, `entropy` [[packages/tm-core/src/index.ts:161-161]]().
*   **Domain**: `LoopDomain` [[packages/tm-core/src/modules/loop/loop-domain.ts]]().

### Storage Abstraction
A layer that decouples the domain logic from the physical storage medium. It supports atomic operations to prevent data corruption during concurrent writes.
*   **Key Component**: `FileOperations` for atomic read-modify-write [[packages/tm-core/src/index.ts:53-53]]().
*   **Safety**: Implements `withFileLock` to prevent race conditions when multiple processes (e.g., CLI and VS Code) access the same file [[scripts/modules/utils.js:80-180]]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **PRD** | Product Requirements Document. Task Master can parse these to generate task lists. | `parse-prd` command |
| **TDD Workflow** | Test-Driven Development workflow phases (start, next, complete). | `TDDPhase` [[packages/tm-core/src/index.ts:129-129]]() |
| **Brief** | A high-level project description or "context" usually synced with Hamster. | `BriefsDomain` [[packages/tm-core/src/index.ts:185-185]]() |
| **MCPB** | MCP Bundle. A single-file distribution format for Claude Desktop. | `taskmaster.mcpb` |
| **Metadata** | User-defined JSON data stored in tasks, preserved during AI operations. | `metadata` field [[CHANGELOG.md:24-37]]() |

---

## Data Flow Diagrams

### AI Request Orchestration
The following diagram illustrates how a request for AI generation (e.g., expanding a task) flows from the CLI through the unified service layer to a specific provider.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Command: expand-task"]
        Prompt["AI Prompt (System + User)"]
    end

    subgraph "Code Entity Space"
        CLI["scripts/dev.js"]
        AIService["scripts/modules/ai-services-unified.js"]
        Config["scripts/modules/config-manager.js"]
        Registry["ProviderRegistry"]
        
        subgraph "Providers"
            Ant["AnthropicAIProvider"]
            OAI["OpenAIProvider"]
            Gem["GeminiCliProvider"]
        end
    end

    User --> CLI
    CLI --> AIService
    AIService --> Config : "getMainProvider()"
    AIService --> Registry : "_getProvider(name)"
    Registry --> Ant
    Registry --> OAI
    Registry --> Gem
    Ant --> Prompt
```
**Sources**: [scripts/modules/ai-services-unified.js:90-105](), [scripts/modules/config-manager.js:18-20](), [scripts/dev.js:54-57]()

### Storage Concurrency & Locking
This diagram shows the "Code Entity Space" interaction for ensuring data integrity during concurrent task updates.

```mermaid
sequenceDiagram
    participant CLI as "tm-cli (Process A)"
    participant Ext as "VS Code Extension (Process B)"
    participant Lock as "tasks.json.lock"
    participant File as "tasks.json"

    Note over CLI, Ext: Both attempt to update status
    CLI->>Lock: withFileLock (writeFile 'wx')
    Lock-->>CLI: Success (Acquired)
    Ext->>Lock: withFileLock (writeFile 'wx')
    Lock-->>Ext: EEXIST (Wait & Retry)
    
    CLI->>File: FileOperations.modifyJSON()
    File-->>CLI: Updated
    CLI->>Lock: unlink()
    
    Ext->>Lock: withFileLock (Retry)
    Lock-->>Ext: Success (Acquired)
    Ext->>File: FileOperations.modifyJSON()
    File-->>Ext: Updated
    Ext->>Lock: unlink()
```
**Sources**: [scripts/modules/utils.js:80-180](), [packages/tm-core/src/index.ts:53-53](), [CHANGELOG.md:92-99]()

---

## Key Files & Locations

*   **`.taskmaster/config.json`**: Main project configuration including model roles [[scripts/modules/config-manager.js:136-137]]().
*   **`.taskmaster/state.json`**: Tracks the `currentTag` and branch mappings [[scripts/init.js:217-231]]().
*   **`packages/tm-core`**: The engine containing the primary logic for tasks, auth, and workflows [[packages/tm-core/src/index.ts:1-29]]().
*   **`scripts/modules/supported-models.json`**: Source of truth for model IDs, token limits, and SWE scores [[scripts/modules/supported-models.json:1-314]]().

**Sources**: [package.json:1-179](), [scripts/init.js:43-55](), [scripts/modules/config-manager.js:26-70](), [packages/tm-core/src/index.ts:1-260]()