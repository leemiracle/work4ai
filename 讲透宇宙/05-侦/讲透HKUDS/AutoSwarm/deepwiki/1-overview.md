<!-- source: DeepWiki mcp.deepwiki.com · repo HKUDS/AutoSwarm · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/architecture.zh-CN.md](docs/architecture.zh-CN.md)

</details>



AutoSwarm is a multi-agent orchestration layer designed to unify fragmented AI coding assistants (such as Codex, Claude Code, Cursor, OpenCode, GitHub Copilot CLI, Meta Muse Code, CodeBuddy, Hermes, Nanobot, DSH, Grok Build, and Kimi Code) and coordinate them as a cohesive swarm [README.md:65-81](), [docs/architecture.md:3-5](). Instead of forcing users to manually switch interfaces, copy-paste context, and combine subtasks, AutoSwarm delegates tasks into native CLI invocations and routes the results back to the main conversation that initiated them [docs/architecture.md:3-5]().

---

## High-Level Architecture and Repository Layout

AutoSwarm operates through a decoupled design consisting of a lightweight plugin core, a collection of native adapters, and an optional desktop GUI layer [docs/architecture.md:5-20](). The codebase is organized into distinct directories separating the core orchestration engine, the Electron desktop application, and legacy archives [CONTRIBUTING.md:3-5](), [docs/architecture.md:27-29]().

```mermaid
graph TD
    UserTask[""User Request / Natural Language Space""] --> HostEntry[""Host Entry: assets/skill-template.md & setup.py""]
    HostEntry --> UnifiedTool[""Unified Tool Layer: cli.py & engine.py""]
    UnifiedTool --> NativeAdapters[""Native Adapters: providers.py, native.py, acp.py""]
    NativeAdapters --> RunnerExecution[""Execution & Records: runner.py, records.py""]
    
    classDef default stroke:#333,fill:#fff;
```
*Diagram 1: Bridging natural language task dispatch to core code entities.*

Sources: [docs/architecture.md:11-19](), [assets/skill-template.md:1-1]()

The repository layout divides responsibilities across the core package, desktop interface, and historical implementations:

```mermaid
graph TD
    RepoRoot[""Repository Root: HKUDS/AutoSwarm""] --> CorePkg[""Core Package: src/autoswarm/""]
    RepoRoot --> DeskApp[""Electron Desktop: desktop/""]
    RepoRoot --> LegacyArch[""Legacy Archive: autoswarm-v1.0.0/""]
    
    CorePkg --> DeskBackend[""Desk Backend: src/autoswarm/desk/""]
    CorePkg --> EngineCore[""Core Engine: engine.py, runner.py, records.py""]
    
    classDef default stroke:#333,fill:#fff;
```
*Diagram 2: High-level repository structure mapping directories to architectural roles.*

Sources: [CONTRIBUTING.md:3-6](), [docs/architecture.md:27-29]()

---

## Child Pages Overview

As a parent page, this document provides a high-level summary of AutoSwarm's architecture. Detailed technical specifications, installation workflows, and localized assets are documented in the following child pages:

- **[Getting Started and Installation](#1.1)** — Covers environment setup using `uv`/`pip`, running `autoswarm setup --host <provider>`, skill installation, `config.json` layout, upgrade procedures, and running `autoswarm doctor` diagnostics.
- **[Localization and Documentation Assets](#1.2)** — Details bilingual documentation files (such as `README.zh-CN.md` and `docs/architecture.zh-CN.md`), capability maps, asset locations (`docs/assets/`), and repository governance files (`LICENSE`, `SECURITY`, `CODE_OF_CONDUCT`).
- **[Legacy v1.0.0 Archive (OpenOPC)](#1.3)** — Explains the frozen `autoswarm-v1.0.0/` source archive, its layered `opc/` architecture (`layer0` through `layer6`, plugins, channels, and skills), separate installation instructions, and its architectural isolation from the v2 codebase.

For deep dives into the plugin core, execution runners, provider integration layers, and the desktop workspace, refer to the subsequent core architecture sections and child pages.

---

