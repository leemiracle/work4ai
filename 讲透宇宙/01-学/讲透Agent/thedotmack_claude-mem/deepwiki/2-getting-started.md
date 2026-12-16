<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [cursor-hooks/QUICKSTART.md](cursor-hooks/QUICKSTART.md)
- [cursor-hooks/README.md](cursor-hooks/README.md)
- [cursor-hooks/STANDALONE-SETUP.md](cursor-hooks/STANDALONE-SETUP.md)
- [docs/public/cmem-pro-headless.mdx](docs/public/cmem-pro-headless.mdx)
- [docs/public/docs.json](docs/public/docs.json)
- [docs/public/grok-bot/index.mdx](docs/public/grok-bot/index.mdx)
- [docs/public/installation.mdx](docs/public/installation.mdx)
- [docs/public/introduction.mdx](docs/public/introduction.mdx)
- [src/npx-cli/cmem-pro-costs.ts](src/npx-cli/cmem-pro-costs.ts)
- [src/npx-cli/commands/install.ts](src/npx-cli/commands/install.ts)
- [src/shared/pro-promo.ts](src/shared/pro-promo.ts)
- [src/ui/viewer/constants/promo.ts](src/ui/viewer/constants/promo.ts)

</details>



This page provides an overview of setting up `claude-mem` for the first time. It covers the installation process, initial configuration, and verification steps needed to get the system operational across various IDEs and platforms.

For detailed installation steps, see [Installation](#2.1). For configuration options, see [Configuration](#2.2). For AI provider authentication, see [AI Provider Setup](#2.3).

---

## Prerequisites

Claude-mem requires the following components:

| Dependency | Purpose | Installation Method |
|------------|---------|-------------------|
| **Node.js** >=20.12.0 | JS runtime for hooks and CLI (required for `util.parseEnv`) | Manual (https://nodejs.org) |
| **Bun** | High-performance JS runtime for worker service | Auto-installed by `setup-runtime.js` |
| **uv** | Python manager for ChromaDB support | Auto-installed by `setup-runtime.js` |
| **Claude Code** | Primary IDE integration (optional) | Manual (`npm install -g @anthropic-ai/claude-code`) |
| **SQLite 3** | Persistent structured storage | Bundled with Bun (`bun:sqlite`) |

The installation process automatically handles **Bun** and **uv** installation if they are not detected in your environment [src/npx-cli/commands/install.ts:18-19](). Node.js 20.12.0 is the minimum floor to prevent credential-load failures.

Sources: [src/npx-cli/commands/install.ts:18-23](), [docs/public/installation.mdx:65-72]()

---

## Installation Flow

The installation process is designed to be automated, whether triggered via Claude Code's plugin system or the standalone NPX CLI (`npx claude-mem install`) [docs/public/installation.mdx:27-28]().

### System Installation Diagram
The following diagram bridges the natural language steps to the code entities responsible for setup and runtime configuration (`src/npx-cli/commands/install.ts`, `setup-runtime.js`).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI["CLI Install Command"]
        PluginMarketplace["Plugin Marketplace Add"]
    end

    subgraph "CodeEntitySpace"
        InstallCommand["src/npx-cli/commands/install.ts"] --> SetupRuntime["setup-runtime.js"]
        SetupRuntime --> EnsureBun["ensureBun()"]
        SetupRuntime --> EnsureUv["ensureUv()"]
        SetupRuntime --> InstallDeps["installPluginDependencies()"]
        InstallCommand --> SettingsMgr["SettingsDefaultsManager"]
        InstallCommand --> EnvMgr["EnvManager"]
    end

    CLI --> InstallCommand
    PluginMarketplace --> InstallCommand
```
Sources: [src/npx-cli/commands/install.ts:11-23](), [docs/public/installation.mdx:26-57]()

**Installation Entry Points:**

1. **NPX CLI (Recommended)** — Run `npx claude-mem install` to launch the interactive multi-stage wizard [docs/public/installation.mdx:27-35]().
2. **Claude Code Marketplace** — Install directly via plugin marketplace commands [docs/public/installation.mdx:54-57]().
3. **Alternative IDEs** — Support for Grok Bot (`--ide grok-bot`), Cursor, Windsurf, and other supported platforms [docs/public/installation.mdx:17-20]().

Sources: [src/npx-cli/commands/install.ts:15-23](), [docs/public/installation.mdx:26-64]()

---

## Worker Service Initialization

The Worker Service acts as the central background daemon managing memory sessions, background queues, and HTTP API endpoints.

### Worker Startup Sequence
This diagram bridges the startup trigger to the backend service spawner (`src/services/worker-spawner.js`) and SQLite storage (`claude-mem.db`).

```mermaid
sequenceDiagram
    participant CLI as "install.ts"
    participant Spawner as "worker-spawner.js"
    participant Daemon as "WorkerService"
    participant DB as "SQLite_DB"

    CLI->>Spawner: ensureWorkerStarted()
    Spawner->>Daemon: spawnHidden()
    Daemon->>DB: initializeSchema()
    Daemon->>Daemon: Listen on Port (Default 37777)
    Daemon-->>CLI: WorkerStartResult
```
Sources: [src/npx-cli/commands/install.ts:15-16](), [docs/public/installation.mdx:113-118]()

**Key Components:**
- **Default Port** — Runs on `37700 + (uid % 100)` or standard port assignments [docs/public/introduction.mdx:70-70]().
- **Data Directory** — Defaults to `~/.claude-mem/` containing `claude-mem.db`, `settings.json`, and `.worker.pid` [docs/public/installation.mdx:113-118]().

Sources: [src/npx-cli/commands/install.ts:15-16](), [docs/public/installation.mdx:113-118](), [docs/public/introduction.mdx:70-72]()

---

## Configuration System

Configuration is managed through a strict priority system:

1. **Environment Variables**: Prefix `CLAUDE_MEM_` (e.g., `CLAUDE_MEM_DATA_DIR`) [docs/public/installation.mdx:120-123]().
2. **User Settings**: Stored in `~/.claude-mem/settings.json` and managed via `SettingsDefaultsManager` [src/npx-cli/commands/install.ts:11-12]().
3. **Credentials Management**: Handled via `EnvManager` for secure storage [src/npx-cli/commands/install.ts:14-14]().

Sources: [src/npx-cli/commands/install.ts:11-14](), [docs/public/installation.mdx:118-123]()

---

## AI Provider Setup

Claude-mem requires an AI provider for observation extraction and summarization. The system supports multiple options:

| Provider | Setting Value | Key Configuration |
| :--- | :--- | :--- |
| **CMEM Pro** | `cmem` | Managed hosted inference via `CMEM_PRO_BASE_URL` [src/npx-cli/cmem-pro-costs.ts:49-50]() |
| **Claude** | `claude` | Native Anthropic plan integration [docs/public/installation.mdx:43-43]() |
| **Gemini** | `gemini` | `CLAUDE_MEM_GEMINI_API_KEY` [cursor-hooks/STANDALONE-SETUP.md:65-65]() |
| **OpenRouter** | `openrouter` | `CLAUDE_MEM_OPENROUTER_API_KEY` [cursor-hooks/STANDALONE-SETUP.md:83-83]() |

Sources: [src/npx-cli/cmem-pro-costs.ts:48-50](), [docs/public/installation.mdx:38-45](), [cursor-hooks/STANDALONE-SETUP.md:63-87]()

---

## Next Steps

- For detailed installation steps, see [Installation](#2.1).
- For configuration options, see [Configuration](#2.2).
- For AI provider authentication, see [AI Provider Setup](#2.3).

---

