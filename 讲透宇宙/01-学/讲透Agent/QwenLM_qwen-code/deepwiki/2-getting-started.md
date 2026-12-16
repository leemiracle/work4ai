<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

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

</details>



This page serves as the entry point for new users and provides a brief orientation to Qwen Code. It outlines the foundational steps required to begin using the tool: installing the binary, authenticating with an LLM provider, and executing your first interactive or headless session.

Detailed technical coverage of each step is delegated to child pages: installation details are covered in [Installation and Setup](#2.1), authentication options and configuration flows are in [Authentication Setup](#2.2), and day-to-day interactive workflows are in [Basic Usage](#2.3). For information on the underlying configuration system, see [Configuration System](#3).

---

## What Is Qwen Code?

Qwen Code is an open-source AI coding agent optimized for the terminal, editor, desktop, browser, and chat platforms [README.md:10-10](). It runs as a CLI process (`qwen`), communicates with an LLM backend over a provider API, and exposes built-in tools (file editing, shell execution, web search, MCP) that allow the model to act directly on your workspace code [README.md:23-24](). It natively supports Qwen models while remaining compatible with any OpenAI-compatible, Anthropic, or Gemini endpoint [README.md:25-27](), [docs/users/configuration/auth.md:108-110]().

| Execution Mode | Description |
|---|---|
| Interactive | Full terminal UI (`qwen`) supporting prompts, tool execution confirmations, and slash commands [README.md:67-68]() |
| Headless | Single-prompt execution (`qwen -p "..."`) designed for scripts, automation, and CI/CD pipelines [README.md:82-82](), [docs/users/features/headless.md:22-25]() |
| IDE-integrated | VS Code, Zed, or JetBrains integration where the CLI is spawned via the Agent Communication Protocol (ACP) [README.md:83-83](), [docs/users/overview.md:59-60]() |
| Daemon | Shared persistent agent sessions over HTTP and Server-Sent Events (SSE) via `qwen serve` [README.md:85-85]() |

Sources: [README.md:10-27](), [docs/users/configuration/auth.md:108-110](), [docs/users/features/headless.md:22-25](), [docs/users/overview.md:59-60]()

---

## Prerequisites

| Requirement | Minimum Specification |
|---|---|
| Node.js | Version 22.0.0 or later (required for manual or npm-based installations) [README.md:5-5](), [README.md:51-51]() |
| Operating System | Linux, macOS, or Windows [README.md:34-43]() |
| Network Access | Required for communicating with LLM provider APIs [docs/users/configuration/auth.md:20-20]() |

Sources: [README.md:5-43](), [docs/users/configuration/auth.md:20-20]()

---

## How Startup Works

The startup sequence initializes configuration, parses arguments, checks sandbox confinement, and delegates execution based on the requested mode. 

**Qwen Code Startup Flow (Code Entity View)**

```mermaid
flowchart TD
    Entry["packages/cli/src/gemini.tsx"] --> LoadSettings["loadSettings()"]
    Entry --> ParseArgs["parseArguments()"]
    LoadSettings --> SandboxCheck{"sandbox configured?"}
    ParseArgs --> SandboxCheck
    SandboxCheck -- "yes" --> StartSandbox["start_sandbox()"]
    SandboxCheck -- "no" --> LoadConfig["loadCliConfig()"]
    StartSandbox --> LoadConfig
    LoadConfig --> InitApp["initializeApp()"]
    InitApp --> ModeCheck{"execution mode"}
    ModeCheck -- "interactive" --> InteractiveUI["startInteractiveUI()"]
    ModeCheck -- "--prompt" --> NonInteractive["runNonInteractive()"]
    ModeCheck -- "ACP" --> AcpAgent["runAcpAgent()"]
```

Sources: [README.md:67-86](), [docs/users/quickstart.md:90-97](), [docs/users/features/headless.md:9-16]()

---

## The Three Steps to Get Running

```mermaid
flowchart LR
    S1["1. Install\n(npm / brew / script)"] --> S2["2. Authenticate\n(/auth or settings.json)"]
    S2 --> S3["3. Use\n(qwen in your project)"]
```

### 2.1 Installation and Setup

The fastest path to get started is via the standalone installer scripts, which bundle a private Node.js runtime to avoid local version conflicts [README.md:34-46](). For detailed instructions covering system requirements, npm/Homebrew installs, Docker sandbox setups, and binary verification, see [Installation and Setup](#2.1).

Sources: [README.md:34-65](), [docs/users/quickstart.md:19-54]()

---

### 2.2 Authentication Setup

Qwen Code requires connection to an LLM provider. Authentication state is stored in configuration settings and validated upon startup [docs/users/configuration/auth.md:73-102](). Supported methods include QwenCloud token plans, standard API keys, Alibaba ModelStudio, and third-party or custom OpenAI-compatible providers [docs/users/configuration/auth.md:3-9](). For complete details on configuration keys, environment variables, and the interactive `AuthDialog` flow, see [Authentication Setup](#2.2).

> [!warning]
> **Qwen OAuth free tier was discontinued on April 15, 2026.** Users must migrate to supported API key or Coding Plan methods [docs/users/configuration/auth.md:9-17](), [docs/users/quickstart.md:78-79]().

Sources: [README.md:69-72](), [docs/users/configuration/auth.md:1-152](), [docs/users/quickstart.md:55-84]()

---

### 2.3 Basic Usage

Once installed and authenticated, start an interactive session inside your project workspace [docs/users/quickstart.md:95-104]():

```bash
cd your-project/
qwen
```

For a thorough walkthrough of day-to-day workflows, entering prompts, utilizing common slash commands, and referencing files via `@`-syntax, see [Basic Usage](#2.3).

Sources: [README.md:67-80](), [docs/users/overview.md:36-51](), [docs/users/quickstart.md:93-125]()

---

## Configuration File Locations

Configuration values are resolved by merging settings files across hierarchical scopes before constructing the core configuration instance [docs/users/configuration/auth.md:73-102]().

**Configuration Resolution Hierarchy (Code Entity View)**

```mermaid
flowchart TD
    SysDefault["system-defaults.json"] --> UserScope
    UserScope["~/.qwen/settings.json"] --> WorkspaceScope
    WorkspaceScope[".qwen/settings.json"] --> EnvVars["Environment variables"]
    EnvVars --> CliFlags["CLI flags"]
    CliFlags --> ConfigClass["packages/core/src/config/config.ts"]
```

| File Path / Location | Scope | Description |
|---|---|---|
| `~/.qwen/settings.json` | User (Global) | User-level preferences including `modelProviders`, `env`, and `security.auth` [docs/users/configuration/auth.md:73-102]() |
| `.qwen/settings.json` | Workspace (Local) | Project-specific overrides for the current repository [docs/users/configuration/auth.md:73-102]() |
| `~/.qwen/projects/<hash>/chats` | History | Project-scoped persistent storage for conversation history [docs/users/features/headless.md:58-59]() |

Sources: [docs/users/configuration/auth.md:73-102](), [docs/users/features/headless.md:58-59]()

---

## What's Next

| Child Page | Topics Covered |
|---|---|
| [Installation and Setup](#2.1) | Installer scripts, standalone binaries, npm/Homebrew packages, and Docker sandbox preparation. |
| [Authentication Setup](#2.2) | Supported authentication providers, environment variables, settings schemas, and the `AuthDialog` sequence. |
| [Basic Usage](#2.3) | Interactive shell workflows, slash commands, file references, and clean session termination. |

---

