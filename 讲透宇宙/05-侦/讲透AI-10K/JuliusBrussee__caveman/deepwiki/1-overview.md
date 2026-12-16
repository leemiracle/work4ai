<!-- source: DeepWiki mcp.deepwiki.com · repo JuliusBrussee/caveman · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [docs/AUTO-BENCHMARK.md](docs/AUTO-BENCHMARK.md)
- [docs/HONEST-NUMBERS.md](docs/HONEST-NUMBERS.md)
- [docs/README.md](docs/README.md)
- [docs/technical/sdks-and-packages.md](docs/technical/sdks-and-packages.md)
- [gemini-extension.json](gemini-extension.json)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [installer/lib/package-runner.js](installer/lib/package-runner.js)
- [installer/lib/provider-skills.js](installer/lib/provider-skills.js)
- [package.json](package.json)
- [packages/sdk/python/AGENTS.md](packages/sdk/python/AGENTS.md)
- [packages/sdk/python/CLAUDE.md](packages/sdk/python/CLAUDE.md)
- [packages/sdk/python/README.md](packages/sdk/python/README.md)
- [packages/sdk/python/caveman_cloud/middleware/__init__.py](packages/sdk/python/caveman_cloud/middleware/__init__.py)
- [packages/sdk/python/pyproject.toml](packages/sdk/python/pyproject.toml)
- [packages/sdk/python/tests/test_middleware.py](packages/sdk/python/tests/test_middleware.py)
- [packages/sdk/typescript/AGENTS.md](packages/sdk/typescript/AGENTS.md)
- [packages/sdk/typescript/CLAUDE.md](packages/sdk/typescript/CLAUDE.md)
- [packages/sdk/typescript/README.md](packages/sdk/typescript/README.md)
- [packages/sdk/typescript/src/index.ts](packages/sdk/typescript/src/index.ts)
- [packages/sdk/typescript/src/middleware/index.ts](packages/sdk/typescript/src/middleware/index.ts)
- [plugins/caveman/.codex-plugin/plugin.json](plugins/caveman/.codex-plugin/plugin.json)
- [skills/caveman/README.md](skills/caveman/README.md)
- [skills/megacave/README.md](skills/megacave/README.md)
- [skills/ultracave/README.md](skills/ultracave/README.md)
- [tests/hooks/plugin-json-windows-hook-path.test.mjs](tests/hooks/plugin-json-windows-hook-path.test.mjs)
- [tests/installer/bun-powershell.test.mjs](tests/installer/bun-powershell.test.mjs)
- [tests/installer/bun-runtime.test.mjs](tests/installer/bun-runtime.test.mjs)
- [tests/installer/ps1-pipe.test.mjs](tests/installer/ps1-pipe.test.mjs)
- [tests/installer/shim-npm-version.test.mjs](tests/installer/shim-npm-version.test.mjs)
- [tests/installer/shim-security.test.mjs](tests/installer/shim-security.test.mjs)
- [tests/installer/skill-status-wording.test.mjs](tests/installer/skill-status-wording.test.mjs)

</details>



The **caveman** project is a multi-layered token-reduction system designed for AI coding agents across 30+ platforms [README.md:11](). It reduces LLM costs and latency through prompt styling, structural engine compression, and traffic interception [README.md:75-88]().

The system operates across three primary layers:
1. **Skill Layer:** A controlled-English prompt style (`SKILL.md`) that makes agents write shorter responses while preserving code, commands, paths, and errors [README.md:102-111]().
2. **Engine Layer:** A Go-based structural compression engine that shrinks inputs (JSON, logs, tool outputs, source files) before they reach the model [README.md:79-82](), [CLAUDE.md:89]().
3. **Proxy/CLI Layer:** A byte-safe reverse proxy (`proxy/`) and CLI wrapper (`packages/cli/`) that handle routing, caching, and token metering [CLAUde.md:84-89]().

### System Architecture & Code Mapping

The following diagram bridges natural language configuration to the underlying codebase entities.

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        A["caveman-mode"] --> B["/caveman-trigger"]
        C["Token-Savings"] --> D["/caveman-stats"]
    end

    subgraph "Code-Entity-Space"
        E["skills/caveman/SKILL.md"]
        F["engine/"]
        G["proxy/"]
        H["installer/install.js"]
        I["src/hooks/caveman-activate.js"]
        J[".claude-plugin/plugin.json"]
    end

    B --> I
    J --> I
    I --> E
    E --> G
    G --> F
    H --> I

    style E stroke-width:4px
    style F stroke-width:4px
```
Sources: [README.md:75-88](), [CLAUDE.md:60-121](), [.claude-plugin/plugin.json:10-21]()

---

### Three-Layer Compression Model

Caveman optimizes both the agent's output and its input context using distinct mechanisms:

| Layer | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Skill Layer** | Output prose reduction | `skills/caveman/SKILL.md`, `src/hooks/caveman-activate.js` [CLAUDE.md:78-121]() |
| **Engine Layer** | Input structural compression | `engine/detect.go`, `engine/compressors/` [CLAUDE.md:89]() |
| **Proxy & CLI Layer** | Traffic interception & routing | `proxy/`, `packages/cli/`, `installer/install.js` [CLAUDE.md:60-89]() |

Sources: [CLAUDE.md:60-89](), [CLAUDE.md:121]()

---

### Navigation & Child Pages

To explore specific subsystems in detail, consult the child pages:

- **[Getting Started](#1.1)** — Installation shims (`install.sh`, `install.ps1`), unified Node installer (`installer/install.js`), and agent onboarding. See [INSTALL.md:1-36](), [install.sh:1-30](), [install.ps1:1-30]().
- **[Core Concept: Token Compression](#1.2)** — Prompt compression philosophy, prompt intensity levels (`caveman`, `ultracave`, `megacave`), and the `Auto-Clarity` safety override. See [README.md:102-111](), [skills/caveman/README.md:1-35]().
- **[Repository Layout & Build Registries](#1.3)** — Monorepo layout (`engine/`, `proxy/`, `packages/`, `skills/`, `installer/`), compiled registries, and synchronization patterns. See [CLAUDE.md:46-122]().

Sources: [INSTALL.md:1-36](), [README.md:102-111](), [CLAUDE.md:46-122]()

---

### Operational Flow

The following sequence illustrates how a user request traverses the prompt and engine layers.

```mermaid
sequenceDiagram
    participant User
    participant Agent as "Claude Code / Cursor"
    participant Proxy as "proxy/"
    participant Engine as "engine/"
    participant LLM as "Anthropic / OpenAI"

    User->>Agent: "Fix bug in auth.js"
    Agent->>Proxy: "Request (Context + Prompt)"
    Proxy->>Engine: "detect.go / Compressors"
    Note over Engine: Structural compression (JSON/Code)
    Engine-->>Proxy: "Compressed Payload"
    Proxy->>LLM: "Payload + SKILL.md Instructions"
    LLM-->>Proxy: "Terse Caveman Response"
    Proxy-->>Agent: "Terse Response"
    Agent-->>User: "Terse Response"
```
Sources: [README.md:75-88](), [CLAUDE.md:84-90]()

---

### Key Performance Indicators

- **Output Token Reduction:** ~3% to 35%+ depending on the mode (`caveman` vs `ultracave` vs `megacave`) [skills/caveman/README.md:10]().
- **Input Token Reduction:** ~33.2% fewer input tokens across benchmarked session fixtures [README.md:16]().
- **Code Fidelity:** 100% preservation of code blocks, paths, numbers, and error messages [README.md:111]().

Sources: [README.md:16](), [README.md:111](), [skills/caveman/README.md:10]()

---

