<!-- source: DeepWiki mcp.deepwiki.com · repo eyaltoledano/claude-task-master · page 8 Configuration Management · fetched 2026-11-19 -->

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

