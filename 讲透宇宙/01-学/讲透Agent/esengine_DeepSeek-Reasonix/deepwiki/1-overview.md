<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cmd/signpath-contract/studio_latest_test.go](cmd/signpath-contract/studio_latest_test.go)
- [docs/GUIDE.md](docs/GUIDE.md)
- [docs/GUIDE.zh-CN.md](docs/GUIDE.zh-CN.md)
- [docs/MIGRATING.md](docs/MIGRATING.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/SPEC.md](docs/SPEC.md)
- [reasonix.example.toml](reasonix.example.toml)
- [scripts/studio-release-flags.sh](scripts/studio-release-flags.sh)
- [scripts/studio-release-flags.test.mjs](scripts/studio-release-flags.test.mjs)

</details>



Reasonix is a ground-up rewrite in Go of the original AI coding agent, engineered as a high-performance, config-driven tool harness bridging Large Language Models (LLMs) and local or remote development environments [README.md:1-48](). The engine is optimized for **DeepSeek's prefix-cache** architecture, maintaining stable system prompts and context structures across execution turns to minimize token costs [README.md:1-3]().

Sources: [README.md:1-48]()

## Release Lines: 1.x vs 2.x Studio

Reasonix operates across two primary release lines to balance stability and active feature delivery [docs/MIGRATING.md:17-26]():

- **Reasonix 1.x (`main-v2`):** Maintenance and stable line. Powers the legacy desktop app and 1.x CLI installations via npm/Homebrew [docs/MIGRATING.md:19-24]().
- **Reasonix 2.x / Studio (`studio`):** Active development line. Delivers **Reasonix Studio** (Electron-based desktop application) alongside the unified `reasonix` CLI (`studio-v2.*` releases) [docs/MIGRATING.md:19-24](), [docs/ROADMAP.md:17-22]().

Both release lines share the same configuration root at `~/.reasonix` on macOS/Linux and `%APPDATA%\reasonix` on Windows, ensuring compatibility for global configuration (`config.toml`), provider credentials (`.env`), skills, slash commands, and memory stores [docs/MIGRATING.md:27-39]().

Sources: [docs/MIGRATING.md:17-39](), [docs/ROADMAP.md:17-22]()

## Architecture & Frontends

Reasonix follows a kernel-and-frontend architecture where a single Go core manages the agent run loop, tool execution, and provider communication. Multiple frontends drive this core through a transport-agnostic controller (`control.Controller`), ensuring uniform behavior across all interaction channels [docs/SPEC.md:11-14]().

**System Assembly Diagram**
```mermaid
graph TD
    subgraph "Frontends"
        CLI["CLI / TUI (internal/cli)"]
        DSK["Desktop (desktop/electron)"]
        SRV["HTTP/SSE Server (internal/frontend/serve)"]
        ACP["ACP Protocol (internal/frontend/acp)"]
        REM["Remote SSH (internal/platform/remote)"]
        AND["Android Shell (android)"]
    end

    subgraph "Kernel Assembly (internal/assembly/boot)"
        CFG["config.LoadForRoot"]
        PROV["provider.New"]
        REG["tool.Registry"]
        GATE["permission.Gate"]
        BOOT["boot.Build"]
    end

    CLI --> BOOT
    DSK --> BOOT
    SRV --> BOOT
    ACP --> BOOT
    REM --> BOOT
    AND --> BOOT

    BOOT --> CFG
    BOOT --> PROV
    BOOT --> REG
    BOOT --> GATE
    
    BOOT --> CTRL["control.Controller"]
```
Sources: [README.md:42-45](), [docs/SPEC.md:11-14]()

This design allows the single Go kernel to serve diverse UI and client types:
- **CLI / TUI:** Full-featured terminal user interface built on Bubbletea (`internal/cli`) [docs/ROADMAP.md:53-56]().
- **Electron Studio Desktop:** React-based graphical interface communicating via IPC bridge (`desktop/`) [README.md:78-83]().
- **HTTP Serve Hub:** REST and SSE endpoints backing web clients and desktop remote views (`internal/frontend/serve`) [docs/SPEC.md:35-52]().
- **ACP Protocol:** Agent Client Protocol for editor integrations like VS Code (`internal/frontend/acp`) [README.md:11-16]().
- **Remote & Mobile:** SSH remote bootstrap (`internal/platform/remote`) and Android mobile shell (`android/`) embedding the Go core as `libreasonix.so`.

Sources: [README.md:78-91](), [docs/SPEC.md:35-52]()

## Key Design Philosophy

### 1. Config-Driven Extensibility
Reasonix is defined entirely by configuration files. Providers, enabled tools, and MCP plugins are declared in TOML files rather than hardcoded in Go source [docs/SPEC.md:9-11](). The configuration resolution merges global defaults, user-global config (`~/.reasonix/config.toml`), and project-local overrides (`./reasonix.toml`) [docs/GUIDE.md:36-43]().

### 2. Prefix-Cache Optimization
System prompts are composed with stable, static instructions preceding dynamic project memory (`REASONIX.md`). This byte-level stability across turns allows DeepSeek and compatible providers to maintain warm prefix caches, substantially reducing token consumption and latency [README.md:1-3]().

### 3. Model Context Protocol (MCP) & Extensibility
Reasonix integrates external tool servers via JSON-RPC over standard input/output (`stdio`) or HTTP transports, isolating tool namespaces to extend kernel capabilities dynamically beyond built-in tools [docs/SPEC.md:130-138]().

Sources: [docs/GUIDE.md:36-43](), [docs/SPEC.md:9-11,130-138]()

## Code Entity Map Bridging Natural Language to Code

### Configuration to Execution Entity Relationship
```mermaid
graph LR
    subgraph "Configuration Space (TOML)"
        CE["[[providers]]"]
        CT["[agent]"]
        CP["[[plugins]]"]
    end

    subgraph "Code Entity Space (Go Runtime)"
        PE["config.ProviderEntry"]
        AC["config.AgentConfig"]
        PI["config.PluginEntry"]
        
        AG["agent.Agent"]
        CL["control.Controller"]
        TR["tool.Registry"]
    end

    CE -.-> PE
    CT -.-> AC
    CP -.-> PI

    PE --> AG
    AC --> CL
    PI --> TR
    AG --> CL
```
Sources: [docs/SPEC.md:64-118]()

### Bootstrap Execution Flow from Frontend to Controller
```mermaid
sequenceDiagram
    participant FE as Frontend (CLI/Desktop)
    participant BOOT as internal/assembly/boot.Build
    participant CFG as internal/config.LoadForRoot
    participant CTRL as control.Controller
    participant AG as agent.Agent

    FE->>BOOT: Start with boot.Options
    BOOT->>CFG: Load & merge TOML configs
    BOOT->>AG: Initialize agent with provider(s)
    BOOT->>CTRL: Wrap Agent in Controller
    FE->>CTRL: Submit requests; receive events
```
Sources: [docs/SPEC.md:27-52]()

## Wiki Navigation

This documentation wiki is structured hierarchically to navigate from high-level summaries down to implementation internals:

- For installation, environment variables, configuration paths, and migration from 1.x, see [Getting Started](#1.1).
- For details on Go kernel layering, session management, and boot assembly, see [Architecture Overview](#1.2).
- For contributor guidelines, Makefile targets, linting rules, and code style requirements, see [Contributing & Project Standards](#1.3).

Sources: [docs/GUIDE.md:1-25](), [docs/MIGRATING.md:1-25]()

---

**Child Pages:**
* [Getting Started](#1.1)
* [Architecture Overview](#1.2)
* [Contributing & Project Standards](#1.3)

---

