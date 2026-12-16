<!-- source: DeepWiki mcp.deepwiki.com · repo mcp-use/mcp-use · page 5 Development Tools · fetched 2026-11-19 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/typescript/README.md](libraries/typescript/README.md)
- [libraries/typescript/packages/cli/README.md](libraries/typescript/packages/cli/README.md)
- [libraries/typescript/packages/cli/src/index.ts](libraries/typescript/packages/cli/src/index.ts)
- [libraries/typescript/packages/create-mcp-use-app/README.md](libraries/typescript/packages/create-mcp-use-app/README.md)
- [libraries/typescript/packages/create-mcp-use-app/TESTING.md](libraries/typescript/packages/create-mcp-use-app/TESTING.md)
- [libraries/typescript/packages/create-mcp-use-app/src/index.ts](libraries/typescript/packages/create-mcp-use-app/src/index.ts)
- [libraries/typescript/packages/create-mcp-use-app/test-cli.sh](libraries/typescript/packages/create-mcp-use-app/test-cli.sh)
- [libraries/typescript/packages/inspector/README.md](libraries/typescript/packages/inspector/README.md)

</details>



## Purpose and Scope

This document provides an overview of the development tools ecosystem for the `mcp-use` framework. These tools are designed to streamline the entire lifecycle of Model Context Protocol (MCP) development, from initial project scaffolding to real-time debugging and production deployment.

The ecosystem consists of four primary pillars:
1.  **MCP Inspector** — A web-based debugging interface for inspecting and testing MCP servers.
2.  **Build CLI (mcp-use)** — A unified command-line tool for building, running, and managing servers.
3.  **Project Scaffolding (create-mcp-use-app)** — A utility for generating new projects from optimized templates.
4.  **AI Coding Agent Skills** — Specialized guidance files that provide structured instructions for AI agents (Cursor, Claude Code, etc.) to build MCP-compliant servers.

For detailed documentation on each tool, see [MCP Inspector](#5.1), [Build CLI (mcp-use)](#5.2), [Project Scaffolding (create-mcp-use-app)](#5.3), and [AI Coding Agent Skills](#5.4).

## Tool Ecosystem Overview

The development tools form an integrated pipeline. The CLI acts as the orchestrator, managing the lifecycle of servers and providing access to the Inspector and scaffolding utilities.

### Package and Binary Mapping

| Package | Binary | Purpose | Auto-Integration |
| :--- | :--- | :--- | :--- |
| `@mcp-use/inspector` | `mcp-inspect` | Web debugger for MCP servers | Exported as `mcp-inspect` binary [libraries/typescript/packages/inspector/package.json:38-40]() |
| `@mcp-use/cli` | `mcp-use` | Build tool (dev/build/start) | Exported as `mcp-use` binary [libraries/typescript/packages/cli/package.json:22-24]() |
| `create-mcp-use-app` | `create-mcp-use-app` | Project scaffolding | Generates projects with one command [libraries/typescript/packages/create-mcp-use-app/package.json:28-30]() |

### System Architecture: Natural Language to Code Entity Space

The following diagram bridges conceptual developer intent with the specific code entities and binaries that implement them.

```mermaid
graph TB
    subgraph "Natural Language Space (Developer Intent)"
        INIT["'Create a new MCP server'"]
        DEBUG["'Debug my tool outputs'"]
        DEPLOY["'Run with a public tunnel'"]
        SKILL["'Help my AI agent build this'"]
    end
    
    subgraph "Code Entity Space (Implementation)"
        BIN_SCAFFOLD["create-mcp-use-app binary"]
        BIN_CLI["mcp-use binary"]
        BIN_INSPECT["mcp-inspect binary"]
        
        CMD_DEV["mcp-use dev"]
        CMD_START_TUNNEL["mcp-use start --tunnel"]
        
        SKILLS_DIR["skills/ directory"]
        SKILLS_LOADER["internal/skills-loader.ts"]
        
        INSPECTOR_CLIENT["@mcp-use/inspector/client"]
        INSPECTOR_SERVER["src/server/server.ts"]
    end
    
    INIT --> BIN_SCAFFOLD
    
    DEBUG --> BIN_INSPECT
    DEBUG --> CMD_DEV
    CMD_DEV --> BIN_CLI
    
    DEPLOY --> CMD_START_TUNNEL
    CMD_START_TUNNEL --> BIN_CLI
    
    SKILL --> SKILLS_DIR
    SKILLS_DIR --> SKILLS_LOADER
    SKILLS_LOADER --> BIN_CLI
```

**Sources:**
- [libraries/typescript/packages/cli/package.json:22-24]()
- [libraries/typescript/packages/inspector/package.json:38-40]()
- [libraries/typescript/packages/cli/package.json:30-33]()
- [libraries/typescript/packages/cli/CHANGELOG.md:98-100]()

## Tool Relationships and Data Flow

The development lifecycle moves from scaffolding to active development (with HMR and inspection) to production execution.

```mermaid
graph LR
    subgraph "Stage 1: Scaffolding"
        SCAFFOLD["create-mcp-use-app"]
    end
    
    subgraph "Stage 2: Development"
        CLI_DEV["mcp-use dev"]
        INSPECTOR["MCP Inspector"]
        HMR["Vite HMR"]
    end
    
    subgraph "Stage 3: Execution"
        CLI_START["mcp-use start"]
        CLI_TUNNEL["--tunnel"]
    end
    
    SCAFFOLD -->|Generates project| CLI_DEV
    CLI_DEV -->|Orchestrates| INSPECTOR
    CLI_DEV -->|Triggers| HMR
    INSPECTOR -->|Debugs server| CLI_START
    CLI_START -->|Exposes server| CLI_TUNNEL
```

**Sources:**
- [libraries/typescript/packages/cli/CHANGELOG.md:31-35]()
- [libraries/typescript/packages/cli/CHANGELOG.md:139-142]()
- [libraries/typescript/packages/create-mcp-use-app/package.json:2-5]()

## Component Overview

### MCP Inspector
The Inspector is a web-based tool for inspecting and debugging MCP servers. It allows developers to manually trigger tools, view resources, and test prompts.
*   **Exported Components**: Now exports connection settings forms and state hooks from `@mcp-use/inspector/client` for consumer integration [libraries/typescript/packages/inspector/CHANGELOG.md:7-8]().
*   **Protocol Support**: Surfaces protocol version selection in the connection form, supporting the transition between protocol generations [libraries/typescript/packages/inspector/CHANGELOG.md:48-49]().
*   **Session Management**: Provides unique IDs for chat sessions to support concurrent streaming and persistence [libraries/typescript/packages/inspector/CHANGELOG.md:20-21]().

For details, see [MCP Inspector](#5.1).

### Build CLI (`mcp-use`)
The CLI (`@mcp-use/cli`) is the primary interface for the framework's build pipeline and runtime management.
*   **Development Server**: `mcp-use dev` reconciles server and view changes as coherent project generations, using immutable view snapshots to prevent stale updates [libraries/typescript/packages/cli/CHANGELOG.md:109-110]().
*   **Tunneling**: Bundles an authenticated WebSocket tunnel client for `mcp-use dev/start --tunnel`, removing the need for native tunnel binaries [libraries/typescript/packages/cli/CHANGELOG.md:105-108]().
*   **Skills Integration**: Includes experimental support for automatic `skills/` discovery and development reloads [libraries/typescript/packages/cli/CHANGELOG.md:98-100]().

For details, see [Build CLI (mcp-use)](#5.2).

### Project Scaffolding (`create-mcp-use-app`)
This utility bootstraps new MCP projects using curated templates. The `create-mcp-use-app` command is defined in [libraries/typescript/packages/create-mcp-use-app/src/index.ts:1-1149]().
*   **Canary Support**: Automatically installs canary SDK versions when the scaffold itself is a canary release [libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md:7-8]().
*   **Sanitization**: Handles project name sanitization, stripping leading underscores to ensure compatibility with npm package naming rules [libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md:19-21]().
*   **Interactive Mode**: The CLI supports an interactive mode to prompt for project name, template, package manager, and skill installation [libraries/typescript/packages/create-mcp-use-app/README.md:83-98]().
*   **Template Options**: Allows specifying templates via `--template` flag, including GitHub repositories [libraries/typescript/packages/create-mcp-use-app/README.md:110-118]().

For details, see [Project Scaffolding (create-mcp-use-app)](#5.3).

### AI Coding Agent Skills
The framework provides "skills" located in the `skills/` directory that provide structured guidance for AI coding agents.
*   **Skills Loader**: The CLI contains a specialized `skills-loader` to bridge these markdown-based instructions into the MCP server environment [libraries/typescript/packages/cli/package.json:30-33]().
*   **Discovery**: Supports automatic discovery of skills in the project root, enabling AI agents to assist in building complex tool schemas and MCP Apps [libraries/typescript/packages/cli/CHANGELOG.md:98-100]().

For details, see [AI Coding Agent Skills](#5.4).

## Dependency and Build Integration

The tools share internal workspace dependencies and are built using `tsup` and `Vite`.

```mermaid
graph TD
    subgraph "Build Tooling"
        TSUP["tsup (Bundler)"]
        VITE["Vite (Frontend)"]
    end

    subgraph "Packages"
        PKG_CLI["@mcp-use/cli"]
        PKG_INSPECT["@mcp-use/inspector"]
        PKG_SERVER["mcp-use (Server)"]
    end

    PKG_CLI --> TSUP
    PKG_INSPECT --> VITE
    PKG_CLI -- "peerDependency" --> PKG_INSPECT
    PKG_SERVER -- "workspace:*" --> PKG_CLI
    PKG_SERVER -- "workspace:*" --> PKG_INSPECT
```

**Sources:**
- [libraries/typescript/packages/cli/package.json:52-61]()
- [libraries/typescript/packages/server/package.json:119-121]()
- [libraries/typescript/packages/inspector/package.json:185-189]()

---

