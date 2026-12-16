<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 1 OpenHuman Overview · fetched 2026-11-16 -->

# OpenHuman Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-full.yml](.github/workflows/ci-full.yml)
- [.github/workflows/ci-lite.yml](.github/workflows/ci-lite.yml)
- [.github/workflows/e2e-reusable.yml](.github/workflows/e2e-reusable.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [app/package.json](app/package.json)
- [docs/README.de.md](docs/README.de.md)
- [docs/README.ja-JP.md](docs/README.ja-JP.md)
- [docs/README.ko.md](docs/README.ko.md)
- [docs/README.ur-pk.md](docs/README.ur-pk.md)
- [docs/README.zh-CN.md](docs/README.zh-CN.md)
- [package.json](package.json)
- [scripts/kernel-floor.limits](scripts/kernel-floor.limits)

</details>



OpenHuman is an open-source, local-first personal AI superintelligence designed to integrate deeply with a user's digital ecosystem while maintaining strict local privacy [README.md:27-29](). It combines a React and Tauri v2 desktop shell with a high-performance Rust core engine, offering a unified interface for managing local AI models, multi-agent orchestration, and persistent long-term memory [AGENTS.md:3-5]().

This page serves as the parent overview of the OpenHuman codebase and architecture. For deep technical dives into specific subsystems, consult the child sections and specialized documentation pages linked throughout.

## Architectural Pillars

OpenHuman's capabilities are built upon four foundational pillars:

1. **The Brain & Memory Tree:** A local knowledge base that compresses user data into scored Markdown trees stored in SQLite and mirrored as an Obsidian vault [README.md:66-68](). It incorporates auto-fetching from over 100 OAuth integrations and compression via `TokenJuice` [README.md:69-72]().
2. **Multi-Agent Orchestration (`tinyagents`):** An advanced agent harness running checkpointed, durable graph executions on open-source libraries [README.md:74-78](). It supports sub-agent delegation, parallel fan-out, and continuous steering [AGENTS.md:17-19]().
3. **Deep Research & Doer Tools:** A robust extensibility layer supporting built-in tools, sandboxed JavaScript/Python skill runtimes, Composio OAuth connectors, and MCP (Model Context Protocol) client-server integrations [README.md:69-72]().
4. **Privacy-First Local Inference:** On-device model execution supporting Ollama, LM Studio, and native runtimes alongside strict sandboxing policies (bubblewrap, firejail, or Docker) for untrusted tool executions [AGENTS.md:134-144]().

### Diagram: Natural Language to Code Architecture

Title: System Components and Code Mapping

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        UI["Desktop Assistant UI"]
        Memory["Memory Tree & Obsidian Vault"]
        Orchestrator["Agent Orchestration Engine"]
    end

    subgraph CodeSpace["Code Entity Space"]
        TauriHost["crates/openhuman-app"]
        CoreEngine["crates/openhuman-core"]
        MemoryVendor["vendor/tinymemory"]
        RpcShared["crates/openhuman-rpc"]
    end

    UI --> TauriHost
    TauriHost -- "JSON-RPC / IPC" --> RpcShared
    RpcShared --> CoreEngine
    Memory --> MemoryVendor
    Orchestrator --> CoreEngine
```
Sources: [Cargo.toml:1-19](), [AGENTS.md:11-23]()

## Workspace Layout & Monorepo Structure

OpenHuman is structured as a pnpm workspace and Cargo virtual workspace monorepo [Cargo.toml:10-19](), [package.json:1-4](). The separation of concerns isolates the frontend shell, shared RPC contracts, core business logic, and terminal interfaces [AGENTS.md:11-24]().

| Path | Description |
| :--- | :--- |
| `crates/openhuman-core/` | Package `openhuman`: Core business domains under `src/<domain>/`, RPC dispatch, and runtime composition under `src/core/` [AGENTS.md:17-19]() |
| `crates/openhuman-app/` | Thin Tauri v2 desktop host (excluded from root Cargo workspace to segregate GTK/WebKit dependencies) [Cargo.toml:4-6](), [AGENTS.md:16-16]() |
| `crates/openhuman-rpc/` | Shared JSON-RPC contracts, response decoding, and HTTP client shared by the app and TUI [Cargo.toml:3-3](), [AGENTS.md:22-22]() |
| `crates/openhuman-embed/` | Typed library facade for embedding the OpenHuman core engine into external programs [Cargo.toml:2-2](), [AGENTS.md:21-21]() |
| `crates/openhuman-tui/` | Standalone Rust terminal user interface client [Cargo.toml:3-4](), [AGENTS.md:23-23]() |
| `app/` | Vite + React frontend application (`openhuman-app`) [app/package.json:1-4](), [AGENTS.md:15-15]() |
| `vendor/` | Recursive git submodules containing vendored `tiny*` library dependencies [AGENTS.md:27-27]() |

### Diagram: Core Process and RPC Lifecycle

Title: Core Runtime Process and IPC Lifecycle

```mermaid
graph TD
    subgraph Frontend["Frontend Client"]
        ReactApp["app/src/App.tsx"]
        RpcClient["coreRpcClient"]
    end

    subgraph TauriLayer["Tauri Desktop Shell"]
        CoreProc["crates/openhuman-app/src/core_process.rs"]
    end

    subgraph RustCore["Rust Core Engine"]
        AxumServer["crates/openhuman-core/src/core/jsonrpc.rs"]
        Dispatch["RegisteredController"]
    end

    ReactApp --> RpcClient
    RpcClient -- "POST /rpc with Bearer Token" --> CoreProc
    CoreProc -- "Spawns / Manages Tokio Task" --> AxumServer
    AxumServer --> Dispatch
```
Sources: [AGENTS.md:41-45](), [app/package.json:73-102]()

Sources: [Cargo.toml:1-19](), [app/package.json:1-102](), [AGENTS.md:1-46]()

## Major Documentation Sections & Child Pages

For comprehensive details on each part of the system, refer to the respective child documentation pages:

- [Getting Started & Installation](#1.1) — Desktop installers, install scripts (`install.sh`/`install.ps1`), CLI packaging, and environment setup [README.md:57-61]().
- [Repository Layout & Development Setup](#1.2) — Monorepo layout, workspace commands, feature gating, and developer tooling [AGENTS.md:11-28]().
- [Documentation Set (gitbooks & docs)](#1.3) — Guide to in-repo documentation sources under `gitbooks/`, `docs/`, and module READMEs [AGENTS.md:25-26]().

### Additional Core Architecture Guides
- **Clients & Shells:** Tauri desktop shell, mobile hosts, terminal UI (`openhuman-tui`), and embeddable library facade (`openhuman-embed`) [AGENTS.md:16-23]().
- **Rust Core Engine:** JSON-RPC server, controller registry, configuration, security policy, and event bus [AGENTS.md:17-19]().
- **Loadable Modules & tiny* Libraries:** Pluggable native module architecture, tinybus ABI, and vendored submodules [AGENTS.md:27-27]().
- **Agent System:** Session management, turn execution, multi-agent definitions, TokenJuice compression, and model routing [AGENTS.md:17-18]().
- **Memory & the Brain:** Markdown Memory Tree, Obsidian vault synchronization, retrieval scoring, and intelligence UI [README.md:66-73]().
- **Skills, Tools & Integrations:** Tool registry, sandboxed runtimes, Composio connectors, MCP clients, and messaging channels [README.md:69-70]().
- **Local AI, Voice & Desktop Intelligence:** Ollama/LM Studio runtimes, Whisper voice pipeline, dictation, and accessibility tools [README.md:82-85]().
- **React Frontend:** Vite/React boot sequence, App Shell, Redux store slices, assistant-ui integration, and i18n [app/package.json:1-102]().
- **Workflows, Cron & Automation:** tinyflows engine, visual flow builder, webhook routing, and background heartbeat loops [README.md:74-76]().
- **Wallet, Web3 & Payments:** Multi-chain crypto wallet, agent DeFi tools, and x402 micropayments.
- **Orchestration, Medulla & Coordination:** Medulla client/worker split, peer agent pairing, and encrypted team messaging.
- **Build, Release & CI/CD:** GitHub Actions pipelines (`ci-lite`, `ci-full`), code signing, auto-updater, and container deployment [.github/workflows/ci-lite.yml:1-42](), [.github/workflows/ci-full.yml:1-18]().
- **Testing Strategy:** Layered unit tests, Vitest frontend specs, Rust mock suites, and Playwright/WDIO E2E tests [AGENTS.md:91-125]().
- **Developer Tooling & Scripts:** AI code review workflows, benchmarking tools, profiling utilities, and release scripts [package.json:8-71]().
- **Glossary:** Definitions of codebase-specific terms, acronyms, and domain concepts.

Sources: [README.md:57-85](), [AGENTS.md:11-46](), [.github/workflows/ci-lite.yml:1-42](), [.github/workflows/ci-full.yml:1-18]()

---

