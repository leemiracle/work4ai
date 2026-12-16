<!-- source: DeepWiki mcp.deepwiki.com · repo assistant-ui/assistant-ui · page 7 Developer Tools and CLI · fetched 2026-11-19 -->

# Developer Tools and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/CHANGELOG.md](packages/cli/CHANGELOG.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/create-assistant-ui/CHANGELOG.md](packages/create-assistant-ui/CHANGELOG.md)
- [packages/create-assistant-ui/package.json](packages/create-assistant-ui/package.json)
- [packages/react-devtools/package.json](packages/react-devtools/package.json)

</details>



This section documents the developer tooling ecosystem that supports the assistant-ui framework, including the CLI for project scaffolding and component installation, codemods for version migrations, the registry system for distributing components, and evaluation harnesses for agent guidance.

For detailed usage of specific CLI commands, see [CLI Tool (assistant-ui)](#7.1). For migration workflows, see [Codemods and Migration Tools](#7.2). For registry architecture details, see [Component Registry System](#7.3). For the browser extension and documentation server, see [DevTools and MCP Docs Server](#7.4). For the prompt evaluation framework and agent skills, see [Prompt Evals and Agent Guidance](#7.5).

## Overview

The developer tools ecosystem consists of five main components:

| Component           | Package                           | Purpose                                                     |
|---------------------|---------------------------------|-------------------------------------------------------------|
| **CLI Tool**        | `assistant-ui`                  | Project scaffolding, component installation, MCP setup, agent launcher, and diagnostics [packages/cli/package.json:2-19]() |
| **Create Wrapper**  | `create-assistant-ui`           | Convenience wrapper that delegates to `assistant-ui create` [packages/create-assistant-ui/package.json:2-31]() |
| **Component Registry** | `apps/registry`                | shadcn/ui-style component distribution system [packages/cli/CHANGELOG.md:65-67]() |
| **DevTools**        | `@assistant-ui/react-devtools`  | Browser extension and React components for state inspection [packages/react-devtools/package.json:2-10]() |
| **Agent Launcher**  | `@assistant-ui/agent-launcher`  | Logic for launching coding agents with specialized skills [packages/cli/package.json:35-35]() |

This suite equips developers to scaffold new projects, add components easily, migrate codebases, inspect runtime state via DevTools, configure MCP servers, and author or test specialized agent behaviors (skills).

Sources: [packages/cli/package.json:1-73](), [packages/create-assistant-ui/package.json:1-51](), [packages/react-devtools/package.json:1-11]()

## CLI Architecture

The `assistant-ui` CLI is the primary command-line interface tool that coordinates project scaffolding, initialization in existing projects, component installation, code upgrades, diagnostics, and agent launching. It is implemented using the `commander` framework [packages/cli/package.json:39-39]() for declarative command definitions and enables both interactive and non-interactive workflows.

### From Natural Language Command to Code Entities

```mermaid
graph TB
    subgraph "Entry Points"
        MainCLI["assistant-ui CLI<br/>bin/assistant-ui.js"]
    end
    
    subgraph "CLI Commands (Commander)"
        CreateCmd["'create' command<br/>Scaffolding"]
        InitCmd["'init' command<br/>Project setup"]
        AddCmd["'add' command<br/>Component install"]
        MCPCmd["'mcp' command<br/>MCP server config"]
        AgentCmd["'agent' command<br/>Claude Code launcher"]
        UpdateCmd["'update' command<br/>Pkg updates"]
        UpgradeCmd["'upgrade' command<br/>Codemods"]
        InfoCmd["'info' command<br/>Diagnostics"]
    end
    
    subgraph "Core Utilities & Dependencies"
        Giget["'giget'<br/>Template download"]
        Clack["'@clack/prompts'<br/>Interactive UI"]
        JSCodeshift["'jscodeshift'<br/>AST transforms"]
        DetectPM["'detect-package-manager'<br/>PM detection"]
        CrossSpawn["'cross-spawn'<br/>Process execution"]
    end
    
    subgraph "External Integrations"
        Registry["'apps/registry'<br/>Component source"]
        GitHub["GitHub monorepo<br/>Source of truth"]
        AgentLauncher["'@assistant-ui/agent-launcher'<br/>Agent logic"]
    end
    
    MainCLI --> CreateCmd
    MainCLI --> InitCmd
    MainCLI --> AddCmd
    MainCLI --> MCPCmd
    MainCLI --> AgentCmd
    MainCLI --> UpdateCmd
    MainCLI --> UpgradeCmd
    MainCLI --> InfoCmd
    
    CreateCmd --> Giget
    CreateCmd --> Clack
    InitCmd --> Giget
    InitCmd --> Clack
    AddCmd --> Registry
    MCPCmd --> Clack
    AgentCmd --> AgentLauncher
    UpdateCmd --> Registry
    UpgradeCmd --> JSCodeshift
    
    CreateCmd --> DetectPM
    InitCmd --> DetectPM
    
    CreateCmd --> CrossSpawn
    InitCmd --> CrossSpawn
    
    Giget --> GitHub
```

- The CLI binary entry point `bin/assistant-ui.js` [packages/cli/package.json:18-18]() coordinates all commands.
- Commands like `create` and `init` use `giget` [packages/cli/package.json:43-43]() to download templates/examples from the GitHub monorepo.
- Interactive prompts use `@clack/prompts` [packages/cli/package.json:36-36]() for UI appeal and usability.
- `cross-spawn` [packages/cli/package.json:40-40]() handles sub-processes for package installs or scaffolding tasks.
- `jscodeshift` [packages/cli/package.json:45-45]() supports codemod `upgrade` commands to migrate codebases, such as the `v0-15/aui-accessor-calls-to-properties` transform [packages/cli/CHANGELOG.md:38-38]().
- The `agent` command launches AI coding agents via `@assistant-ui/agent-launcher` [packages/cli/package.json:35-35]().

Sources: [packages/cli/package.json:34-48](), [packages/cli/CHANGELOG.md:21-79]()

## Command Overview

### Command Matrix

The `assistant-ui` CLI provides a comprehensive suite of commands for building, maintaining, and debugging assistant-ui projects.

| Command   | Purpose                                  | Interactive | Reference |
|-----------|------------------------------------------|-------------|-----------|
| `create`  | Scaffold new project from templates/examples | ✓           | [packages/cli/CHANGELOG.md:9-9]() |
| `init`    | Initialize assistant-ui in existing projects | ✓           | [packages/cli/CHANGELOG.md:65-65]() |
| `add`     | Install components from the registry      | ✓           | [packages/cli/CHANGELOG.md:67-67]() |
| `mcp`     | Configure MCP server for IDE integration  | ✓           | [packages/cli/CHANGELOG.md:73-73]() |
| `agent`   | Launch specialized coding agents          | ✓           | [packages/cli/package.json:35-35]() |
| `update`  | Update assistant-ui packages and validate | —           | [packages/cli/CHANGELOG.md:13-13]() |
| `upgrade` | Run migration codemods using jscodeshift  | —           | [packages/cli/CHANGELOG.md:38-38]() |
| `info`    | Print environment and version info        | —           | [packages/cli/CHANGELOG.md:21-21]() |

Sources: [packages/cli/package.json:1-73](), [packages/cli/CHANGELOG.md:7-80]()

### Template and Example Scaffolding

Templates and examples are sourced from the monorepo via the `giget` downloader.

```mermaid
graph LR
    subgraph "CLI Scaffolding"
        CreateCmd["'create' / 'init'"]
        Giget["'giget' downloader"]
    end
    
    subgraph "Template Sources"
        Templates["Templates<br/>(Core starters)"]
        Examples["Examples<br/>(Feature demos)"]
    end
    
    subgraph "Available Examples"
        WithResumable["'with-resumable-stream'"]
        WithOpenUI["'with-openui'"]
        WithVoice["'voice' & 'interactables'"]
    end
    
    subgraph "Monorepo Code Space"
        RepoDir["GitHub: assistant-ui/assistant-ui"]
    end
    
    CreateCmd --> Templates
    CreateCmd --> Examples
    
    Examples --> WithResumable
    Examples --> WithOpenUI
    Examples --> WithVoice
    
    Templates --> Giget
    Examples --> Giget
    
    Giget --> RepoDir
```

- The CLI supports various styles including `base-` flavored registry components during `init` [packages/cli/CHANGELOG.md:65-67]().
- Examples such as `with-resumable-stream` [packages/cli/CHANGELOG.md:75-75]() and `with-openui` [packages/cli/CHANGELOG.md:9-9]() showcase specific integrations.
- To support usage outside the monorepo, workspace path aliases (like `@/components/ui/base/*`) are stripped during project materialization to prevent dangling references [packages/cli/CHANGELOG.md:77-79]().
- The `create` flow handles `tsconfig` sanitization and accepts JSONC syntax for configuration files [packages/cli/CHANGELOG.md:50-50], [packages/cli/CHANGELOG.md:80-80]().

Sources: [packages/cli/CHANGELOG.md:9-80](), [packages/cli/package.json:43-46]()

## Diagnostics and DevTools

- The CLI helps diagnose duplicate package installations and validates peer dependency versions using proper SemVer rules [packages/cli/CHANGELOG.md:52-54], [packages/cli/CHANGELOG.md:71-71]().
- The `info` command includes the running CLI version and identifies declared `assistant-ui` packages in the project [packages/cli/CHANGELOG.md:44-44], [packages/cli/CHANGELOG.md:69-69]().
- The CLI includes enhanced error messaging for MCP installation/configuration parsing to guide users in setup [packages/cli/CHANGELOG.md:73-73]().
- `@assistant-ui/react-devtools` provides specialized React development tools for debugging and state inspection [packages/react-devtools/package.json:2-10]().

Sources: [packages/cli/CHANGELOG.md:7-80](), [packages/react-devtools/package.json:1-80]()

## Related Documentation

- For command-line usage and user-focused examples, see [CLI Tool (assistant-ui)](#7.1)
- For code migration workflows and codemod usage, see [Codemods and Migration Tools](#7.2)
- For registry insights and component packaging, see [Component Registry System](#7.3)
- For development tooling including the DevTools browser extension and MCP server, see [DevTools and MCP Docs Server](#7.4)
- For evaluation of agent guidance and prompt testing, see [Prompt Evals and Agent Guidance](#7.5)

---

This page provides a high-level view of the developer tooling landscape for assistant-ui, enabling developers to efficiently bootstrap projects, migrate codebases, inspect running state, distribute components, and test AI agent skills.

Sources:  
[packages/cli/package.json:1-73](),  
[packages/create-assistant-ui/package.json:1-51](),  
[packages/cli/CHANGELOG.md:7-80](),
[packages/react-devtools/package.json:1-80]()

---

