<!-- source: DeepWiki mcp.deepwiki.com · repo Zfinix/eleven · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [README_ar.md](README_ar.md)
- [README_de.md](README_de.md)
- [README_es.md](README_es.md)
- [README_fa.md](README_fa.md)
- [README_fr.md](README_fr.md)
- [README_id.md](README_id.md)
- [README_it.md](README_it.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_pl.md](README_pl.md)
- [app/package.json](app/package.json)
- [app/script/fast](app/script/fast)
- [app/src/engine/apk.ts](app/src/engine/apk.ts)
- [app/src/engine/apple.ts](app/src/engine/apple.ts)
- [app/src/workbench/Dock.tsx](app/src/workbench/Dock.tsx)
- [app/src/workbench/ResourceView.tsx](app/src/workbench/ResourceView.tsx)
- [app/tests/apple-bundles.test.ts](app/tests/apple-bundles.test.ts)

</details>



Eleven is an agent-first reverse-engineering desktop application (a READE) designed for macOS, Windows, and Linux [README.md:12]. It pairs native GUI performance—rendered via React on GPUI (`@gpuix/react`) [README.md:26]—with the Agent Client Protocol (ACP) and Model Context Protocol (MCP) [README.md:24, AGENTS.md:20]. This architecture enables autonomous and semi-autonomous coding agents to inspect binaries, modify types, trace control-flow graphs, and suggest byte patches while the user oversees actions in real time [README.md:24].

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & Subsystems"]
        AppShell["Application Shell & Routing"]
        EngineSub["Analysis Backends (Ghidra, Rizin, jadx)"]
        AgentSub["Agent Registry & MCP Bridge"]
        WorkbenchSub["Analysis Workbench & Code Views"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AppTSX["app/src/App.tsx & app/src/Shell.tsx"]
        EngineREA["app/src/engine/rea.ts & procedures.ts"]
        BridgeMCP["app/src/bridge/mcp.ts & app/src/agents/"]
        WorkbenchDir["app/src/workbench/"]
    end

    AppShell --> AppTSX
    EngineSub --> EngineREA
    AgentSub --> BridgeMCP
    WorkbenchSub --> WorkbenchDir

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
*Sources: [README.md:24-26](), [AGENTS.md:8-21]()*

---

## Major Subsystems & Child Pages

Eleven's codebase is structured into modular subsystems covering target ingestion, backend analysis management, workbench rendering, agent orchestration, and platform packaging. Because this is a parent overview page, detailed architectural breakdowns are delegated to the following child pages:

- **1.1 Getting Started & Development Workflow** — Covers installation prerequisites, environment variables (`GHIDRA_INSTALL_DIR`, `ELEVEN_*`), Bun build scripts (`dev`, `start`, `fast`, `typecheck`), repository layout, and contributor conventions [README.md:51-112, app/package.json:5-11].
- **1.2 Application Startup & Shell** — Details the bootstrap sequence in `src/main.tsx`, screen routing in `App.tsx`, the frosted window wrapper in `Shell.tsx`, theme context configuration, error boundaries, and telemetry [AGENTS.md:9-11].
- **1.3 Onboarding / Welcome Flow** — Explains the setup wizard execution steps, engine detection procedures, agent configuration, keymap selection, and decompiler checks [README.md:69-74, AGENTS.md:15].

```mermaid
graph TD
    subgraph StartupFlow["Application Bootstrap & Setup"]
        MainEntry["Bootstrap Entry Point"] --> AppRouter["Screen Router"]
        AppRouter --> ShellWrapper["Shell & Theme Wrapper"]
        ShellWrapper --> WelcomeWizard["Onboarding & Engine Detector"]
    end

    subgraph SymbolMapping["Code Identifiers & Files"]
        S1["app/src/main.tsx"]
        S2["app/src/App.tsx"]
        S3["app/src/Shell.tsx"]
        S4["app/src/welcome/"]
    end

    MainEntry -.-> S1
    AppRouter -.-> S2
    ShellWrapper -.-> S3
    WelcomeWizard -.-> S4

    style StartupFlow fill:none,stroke:#000,stroke-width:1px
    style SymbolMapping fill:none,stroke:#000,stroke-width:1px
```
*Sources: [AGENTS.md:9-15](), [app/package.json:6-7]()*

---

## Big Picture Architecture

At runtime, Eleven bridges binary analysis infrastructure (such as Ghidra via REA or Rizin) with modern LLM agents through a dedicated MCP tool server (`src/bridge/`) [README.md:26, AGENTS.md:20]. User interface components leverage GPUIX primitives for high-performance GPU-accelerated rendering, while project states and transactions are managed through reactive stores and transaction logs (`src/engine/edits.ts`) [README.md:26].

Sources: [README.md:24-40](), [AGENTS.md:8-22]()

---

