<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/developers/roadmap.md](docs/developers/roadmap.md)
- [docs/index.md](docs/index.md)
- [docs/users/common-workflow.md](docs/users/common-workflow.md)
- [docs/users/configuration/_meta.ts](docs/users/configuration/_meta.ts)
- [docs/users/configuration/auth.md](docs/users/configuration/auth.md)
- [docs/users/configuration/model-providers.md](docs/users/configuration/model-providers.md)
- [docs/users/configuration/qwen-ignore.md](docs/users/configuration/qwen-ignore.md)
- [docs/users/configuration/themes.md](docs/users/configuration/themes.md)
- [docs/users/configuration/trusted-folders.md](docs/users/configuration/trusted-folders.md)
- [docs/users/features/headless.md](docs/users/features/headless.md)
- [docs/users/features/sandbox.md](docs/users/features/sandbox.md)
- [docs/users/ide-integration/ide-integration.md](docs/users/ide-integration/ide-integration.md)
- [docs/users/integration-github-action.md](docs/users/integration-github-action.md)
- [docs/users/overview.md](docs/users/overview.md)
- [docs/users/quickstart.md](docs/users/quickstart.md)
- [docs/users/support/Uninstall.md](docs/users/support/Uninstall.md)
- [docs/users/support/tos-privacy.md](docs/users/support/tos-privacy.md)
- [docs/users/support/troubleshooting.md](docs/users/support/troubleshooting.md)
- [package.json](package.json)
- [packages/channels/base/package.json](packages/channels/base/package.json)
- [packages/channels/dingtalk/package.json](packages/channels/dingtalk/package.json)
- [packages/channels/plugin-example/package.json](packages/channels/plugin-example/package.json)
- [packages/channels/telegram/package.json](packages/channels/telegram/package.json)
- [packages/channels/weixin/package.json](packages/channels/weixin/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/vscode-ide-companion/package.json](packages/vscode-ide-companion/package.json)
- [packages/web-templates/package.json](packages/web-templates/package.json)

</details>



This document provides a high-level introduction to the Qwen Code codebase, its architecture, and its primary components [README.md:10-20](). Qwen Code is an open-source, terminal-first AI coding assistant optimized for Qwen series models, built as a TypeScript monorepo using npm workspaces [package.json:8-11]().

For detailed information about specific subsystems, refer to the child pages:
- **Package Structure** — Detailed monorepo layout, package roles, and dependency graph. For details, see [Package Structure](#1.1).
- **Architecture Overview** — High-level narrative of system flow, LLM integration, and tool execution. For details, see [Architecture Overview](#1.2).

Sources: [README.md:10-20](), [package.json:8-11]()

## What is Qwen Code?

Qwen Code is an AI-powered terminal agent that helps developers understand codebases, automate tasks, and accelerate development workflows [README.md:10-11](). It combines natural language interaction with tool execution capabilities, allowing users to query their code, make edits, run commands, and integrate with external services—all from the command line [README.md:67-80]().

**Key characteristics:**

- **Terminal-first**: The primary interface is an interactive CLI built with `ink` for React-based terminal rendering [packages/cli/package.json:79]().
- **Model-agnostic**: Supports multiple LLM providers including OpenAI, Anthropic, Gemini, and Qwen APIs, with first-class support for Qwen models via Alibaba Cloud Coding Plan [README.md:28](), [packages/core/package.json:110-158]().
- **Agentic Workflow**: Features built-in "Auto-Memory", "Auto-Skills", "SubAgents", and "Agent Teams" to handle complex delegated tasks [README.md:26]().
- **Secure Isolation**: Optional sandboxing using Docker/Podman to execute code safely [package.json:38-39](), [package.json:89-92]().
- **IDE Friendly**: Includes an Agent Client Protocol (ACP) bridge for integration with VS Code, Zed, and JetBrains [packages/cli/package.json:46](), [packages/vscode-ide-companion/package.json:1-13]().

Sources: [README.md:10-29](), [package.json:38-39, 89-92](), [packages/cli/package.json:46, 79](), [packages/core/package.json:110-158](), [packages/vscode-ide-companion/package.json:1-13]()

## Monorepo Structure

The codebase is organized as an npm/pnpm workspace monorepo [package.json:5-12](). It contains multiple packages under `packages/` and `integrations/` [package.json:10-31](). For details on individual packages and dependencies, see [Package Structure](#1.1).

### Package Dependency Graph

```mermaid
graph TB
  subgraph "Entry Points"
    cli["@qwen-code/qwen-code<br/>(packages/cli)"]
    vscode["qwen-code-vscode-ide-companion<br/>(packages/vscode-ide-companion)"]
    desktop["@qwen-code/desktop<br/>(packages/desktop)"]
    sdk_ts["@qwen-code/sdk<br/>(packages/sdk-typescript)"]
    sdk_py["@qwen-code/sdk-python<br/>(packages/sdk-python)"]
  end

  subgraph "Core Logic & UI"
    core["@qwen-code/qwen-code-core<br/>(packages/core)"]
    web_shell["@qwen-code/web-shell<br/>(packages/web-shell)"]
    web_templates["@qwen-code/web-templates<br/>(packages/web-templates)"]
  end

  subgraph "Communication & Bridges"
    acp_bridge["@qwen-code/acp-bridge<br/>(packages/acp-bridge)"]
    channel_base["@qwen-code/channel-base<br/>(packages/channels/base)"]
  end

  cli --> core
  cli --> web_templates
  cli --> acp_bridge
  cli --> channel_base

  vscode --> core
  vscode --> acp_bridge

  web_shell --> sdk_ts
  core --> sdk_ts
```
Sources: [package.json:10-31](), [packages/cli/package.json:43-66](), [packages/core/package.json:2-189]()

**Package roles:**

| Package | npm Name | Purpose | Entry Point |
|---------|----------|---------|-------------|
| **CLI** | `@qwen-code/qwen-code` | Terminal UI (Ink), slash commands, and main binary | [packages/cli/package.json:11-15]() |
| **Core** | `@qwen-code/qwen-code-core` | LLM clients, tool registry, and execution logic | [packages/core/package.json:10-15]() |
| **VS Code** | `qwen-code-vscode-ide-companion` | IDE extension and ACP server | [packages/vscode-ide-companion/package.json:2-6]() |
| **Web Shell** | `@qwen-code/web-shell` | React web application and component library | [packages/web-templates/package.json:28]() |
| **Web Templates** | `@qwen-code/web-templates` | Bundled web templates for UI components | [packages/web-templates/package.json:11-12]() |
| **Channels** | `@qwen-code/channel-*` | Adapters for Telegram, WeChat, DingTalk, etc. | [packages/channels/telegram/package.json:2-11]() |
| **ACP Bridge** | `@qwen-code/acp-bridge` | Agent Client Protocol (ACP) implementation | [packages/cli/package.json:46]() |
| **SDKs** | `@qwen-code/sdk` | Programmatic TypeScript interface | [packages/cli/package.json:65]() |

Sources: [package.json:10-31](), [packages/cli/package.json:11-66](), [packages/core/package.json:10-15](), [packages/vscode-ide-companion/package.json:2-6](), [packages/web-templates/package.json:11-28](), [packages/channels/telegram/package.json:2-11]()

## High-Level Architecture

Qwen Code bridges the gap between natural language prompts and code-space actions using a reactive orchestration layer [README.md:10-11](). For details, see [Architecture Overview](#1.2).

### From Prompt to Action

```mermaid
graph TD
  subgraph "Natural Language Space"
    userInput["User Input Prompt"]
    slashCmd["Slash Commands (/auth, /model)"]
  end

  subgraph "Orchestration (packages/core)"
    contentGen["ContentGenerator<br/>(packages/core/src/llm/content-generator.ts)"]
    turn["Turn<br/>(packages/core/src/llm/turn.ts)"]
    toolRegistry["ToolRegistry<br/>(packages/core/src/tool/tool-registry.ts)"]
  end

  subgraph "Code Entity Space"
    shellTool["ShellTool<br/>(packages/core/src/tool/builtin/shell.ts)"]
    editTool["EditTool<br/>(packages/core/src/tool/builtin/edit.ts)"]
    mcpClient["McpClient<br/>(packages/core/src/tool/mcp/mcp-client.ts)"]
    ideClient["IdeClient<br/>(packages/core/src/ide/ide-client.ts)"]
  end

  userInput --> contentGen
  contentGen --> turn
  turn --> toolRegistry

  toolRegistry --> shellTool
  toolRegistry --> editTool
  toolRegistry --> mcpClient
  toolRegistry --> ideClient
```
Sources: [packages/core/package.json:10-88](), [packages/cli/package.json:43-114]()

**Key architectural components:**
- `ContentGenerator`: An abstraction layer that converts internal messages to provider-specific formats (OpenAI, Anthropic, Gemini) [packages/core/package.json:110-177]().
- `Turn`: Orchestrates a single LLM interaction, including streaming and tool call collection.
- `ToolRegistry`: Aggregates all available tools from built-ins and MCP servers.
- `IdeClient`: Facilitates communication with integrated development environments like VS Code.

Sources: [packages/core/package.json:110-177](), [packages/cli/package.json:43-114]()

## Authentication and Model Providers

The system supports a variety of authentication methods to access Qwen and other LLMs [README.md:26](). For details, see [Authentication Setup](#2.2) and [Model Selection and Providers](#3.4).

**Authentication types:**
- **Alibaba Cloud Coding Plan**: A subscription-based model providing access to Qwen models [packages/vscode-ide-companion/package.json:189-197]().
- **API Key**: Support for custom OpenAI-compatible providers, Anthropic, and Google GenAI [packages/vscode-ide-companion/package.json:198-204]().
- **OAuth**: Browser-based authentication flows for specific providers [README.md:76]().

Sources: [README.md:26-76](), [packages/vscode-ide-companion/package.json:189-204]()

## Primary Use Cases

| Category | Description |
|----------|-------------|
| **Interactive Coding** | Real-time chat with file editing and shell execution in the terminal [README.md:69-74](). |
| **Headless Scripting** | Batch processing and CI/CD integration using the `--prompt` flag [README.md:105](). |
| **IDE Companion** | Deep integration with VS Code for diff previews and workspace awareness [README.md:100](). |
| **Multi-Channel** | Deploying the agent as a bot for Telegram, WeChat, or DingTalk [README.md:101](). |
| **Daemon Mode** | Running a shared agent session over HTTP/SSE for multiple clients [README.md:107](). |

Sources: [README.md:69-107]()

## Development and Build System

The project uses `esbuild` for bundling and `vitest` for its testing suite [package.json:40-64](). For details, see [Build System and Scripts](#9.1) and [Testing Infrastructure](#9.3).
- **Build**: `npm run build` triggers package-specific builds via scripts [package.json:50]().
- **Sandbox**: A dedicated Docker image is used for isolated tool execution [package.json:38-39]().
- **SDKs**: The repository includes SDKs for TypeScript, Python, and Java [README.md:106]().

Sources: [package.json:38-64](), [README.md:106]()

---

