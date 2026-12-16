<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · page 1 Overview · fetched 2026-12-14 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [LICENSE-STATUS.md](LICENSE-STATUS.md)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [SECURITY.md](SECURITY.md)
- [docs/MiniMax_Code_Technical_Report.pdf](docs/MiniMax_Code_Technical_Report.pdf)
- [docs/MiniMax_Code_Technical_Report_ZH.pdf](docs/MiniMax_Code_Technical_Report_ZH.pdf)
- [docs/README.md](docs/README.md)
- [docs/assets/download.svg](docs/assets/download.svg)
- [docs/assets/node.svg](docs/assets/node.svg)
- [docs/assets/technical-report-overview.png](docs/assets/technical-report-overview.png)
- [docs/installation.md](docs/installation.md)
- [docs/open-source-status.md](docs/open-source-status.md)
- [docs/release-audit.md](docs/release-audit.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/telemetry.md](docs/telemetry.md)
- [docs/verification.md](docs/verification.md)
- [package.json](package.json)
- [packages/agent-runtime/package.json](packages/agent-runtime/package.json)
- [packages/local-runtime-v2/package.json](packages/local-runtime-v2/package.json)
- [packages/tui/package.json](packages/tui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/source-inventory.mjs](scripts/source-inventory.mjs)

</details>



MiniMax Code (`mcode`) is a terminal-based coding agent and AI assistant shipped as an interactive Command Line Interface (CLI), Terminal User Interface (TUI), programmatic SDKs, and a plugin ecosystem [README.md:1-10](), [package.json:2-6](). It allows developers to understand codebases, write and edit files, execute tests, and manage workflows directly from their terminals using MiniMax models or custom API providers [README.md:9-10]().

The codebase is organized as a monorepo containing application packages, vendor forks, scripts, documentation, examples, and validation schemas [package.json:1-36](), [release/public-source.json:1-99](). It establishes strict source boundaries to isolate core agent logic, runtime hosts, user interfaces, and third-party integrations [docs/open-source-status.md:18-25]().

### Diagram: Natural Language Space to Code Entity Space (Entry & Control Flow)

```mermaid
graph TD
subgraph "Natural Language Space"
    A["User Prompt / CLI Invocation: mcode login or mcode fix bug"]
end
subgraph "Code Entity Space"
    B["CLI Entrypoint: packages/tui/src/index.ts"] --> C["TUI Controller: packages/tui/src/chat/tui-chat-controller.ts"]
    B --> D["Headless Runner: packages/tui/src/headless/runner.ts"]
    C --> E["Local Runtime V2: packages/local-runtime-v2/src/local/index.ts"]
    D --> E
    E --> F["Agent Core Engine: packages/agent-core/src/pi-turn-runner/agent.ts"]
end
A --> B
```
Sources: [README.md:34-139](), [packages/tui/package.json:14-20](), [docs/open-source-status.md:18-25]()

For detailed information on getting started, repository structure, and feature surfaces, refer to the following child pages:
- For installation guides, building from source, and quick starts, see [Getting Started and Installation](#1.1).
- For monorepo layout, `@mavis/*` workspace conventions, and source boundaries, see [Repository Layout and Source Boundaries](#1.2).
- For user-facing feature specs, CLI flags, configuration blocks, and status protocols, see [TUI Capabilities Reference](#1.3).

Sources: [README.md:1-10](), [package.json:1-36](), [release/public-source.json:1-99](), [docs/open-source-status.md:18-25]()

## 1.1. Getting Started and Installation

MiniMax Code provides flexible installation paths including official platform-specific installation scripts, global installation via `npm`, and building directly from source using `pnpm` [README.md:34-60](), [docs/installation.md:3-58](). Supported runtime environments require Node.js (`>=22.19 <23 || >=24.2 <27`) and `pnpm` [package.json:7-10](). 

Users can authenticate via MiniMax OAuth (`mcode login`) or configure custom model providers via Bring-Your-Own-Key (`BYOK`) mechanisms [README.md:69-105](). Execution modes range from interactive TUI sessions to headless execution (`mcode exec`) and Agent Client Protocol (ACP) integrations [README.md:143-149](). For complete walkthroughs, environment checks, and quick start samples, see [Getting Started and Installation](#1.1).

Sources: [README.md:34-149](), [package.json:7-10](), [docs/installation.md:3-58]()

## 1.2. Repository Layout and Source Boundaries

The repository is structured as a monorepo managed via `pnpm` workspaces [package.json:7](), [pnpm-lock.yaml:1-21](). It partitions source code across `packages/`, `third_party/`, `scripts/`, `docs/`, `examples/`, and `schemas/` [release/public-source.json:1-99](). Internal workspace packages adhere to the `@mavis/*` naming convention, enforcing unidirectional dependency rules where user interfaces and runtimes consume core agent modules [packages/tui/package.json:22-45](), [scripts/source-inventory.mjs:70-90]().

Public distribution boundaries are strictly governed by `release/public-source.json` and verification scripts (`scripts/source-inventory.mjs`) which validate licenses, workspace exports, and vendored components such as `third_party/pi-mono` and `third_party/sandbox-runtime` [scripts/source-inventory.mjs:70-116](), [docs/open-source-status.md:18-25](). For detailed directory inventories and architectural boundaries, see [Repository Layout and Source Boundaries](#1.2).

### Diagram: Natural Language Space to Code Entity Space (Monorepo Layout)

```mermaid
graph TD
subgraph "Natural Language Space"
    A["Monorepo Source Layout and Workspace Boundaries"]
end
subgraph "Code Entity Space"
    B["Workspace Packages: packages/"] --> B1["TUI Application: packages/tui"]
    B --> B2["Runtime Services: packages/local-runtime-v2"]
    B --> B3["Agent Core: packages/agent-core"]
    C["Vendor and Third Party: third_party/"] --> C1["Agent Infrastructure: third_party/pi-mono"]
    C --> C2["Sandbox Environment: third_party/sandbox-runtime"]
    D["Automation and Schemas: schemas/ and scripts/"] --> D1["Plugin Contracts: schemas/plugins/"]
    D --> D2["Source Verification: scripts/source-inventory.mjs"]
end
A --> B
A --> C
A --> D
```
Sources: [release/public-source.json:1-99](), [scripts/source-inventory.mjs:70-116](), [docs/open-source-status.md:18-25]()

Sources: [package.json:7-10](), [release/public-source.json:1-99](), [scripts/source-inventory.mjs:70-116](), [docs/open-source-status.md:18-25]()

## 1.3. TUI Capabilities Reference

The TUI feature surface encompasses interactive session controls, real-time output speed calculations, terminal title templating, and `OSC 7501` program status reporting (`idle`, `working`, `done`, `error`, or blocked states) [docs/tui-capabilities.md:5-34](). Presentation layers and notifications are configurable via YAML blocks (`config.yaml`) under the `tui:` namespace [docs/tui-capabilities.md:40-57]().

Advanced capabilities include Programmatic Tool Calling (PTC), side conversations, request media budgets, and secure diagnostic upload integrations [docs/tui-capabilities.md:5-92](). For complete specifications on terminal integration flags, notification routing, and evidence baselines, see [TUI Capabilities Reference](#1.3).

Sources: [docs/tui-capabilities.md:5-92]()

---

