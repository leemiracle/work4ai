<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)

</details>



ArtCraft is an open-source "IDE for artists" desktop application designed for interactive AI image, video, and audio creation [README.md:1-30](). It enables artists to compose in 2D, stage scenes in 3D, and interface with multiple AI models and providers with precise visual tooling [README.md:30]().

This repository houses the client-side ecosystem of ArtCraft, comprising a Tauri desktop application, a React/Nx frontend, a pure-Rust native `egui` application, and shared Rust API client and schema crates that communicate with the remote hosted ArtCraft backend services.

For detailed information on specific subsystems, refer to the child pages:
- **System Components**: [System Components](#1.1) — Major architectural components and remote service communication.
- **Monorepo Structure**: [Monorepo Structure](#1.2) — Cargo workspace layout and Nx/npm frontend workspace organization.
- **Technology Stack**: [Technology Stack](#1.3) — Core technologies including Rust, Tauri 2, React, Three.js, and SQLite.
- **Developer Setup & Local Tooling**: [Developer Setup & Local Tooling](#1.4) — Build prerequisites, local launchers, and environment configuration.

**Sources:** [README.md:1-30]()

---

## High-Level System Architecture

ArtCraft bridges creative user interfaces with external AI providers and hosted backend services. The client architecture divides into two primary desktop clients (the Tauri/React desktop app and the pure-Rust `artcraft-native` client) which share underlying API client and schema crates.

```mermaid
graph TB
    subgraph "Client Applications"
        TauriApp["Tauri Desktop App<br/>crates/desktop/artcraft"]
        ReactFrontend["React Frontend<br/>frontend/"]
        NativeApp["Pure-Rust Native App<br/>artcraft-native/"]
    end

    subgraph "Shared Foundation"
        ApiClients["API Client Crates<br/>crates/api_clients/"]
        SchemaLibs["Schema & Library Crates<br/>crates/schema/, crates/lib/"]
    end

    subgraph "Remote Services"
        ArtCraftBackend["Hosted ArtCraft Backend<br/>(Remote Service)"]
        AIProviders["External AI Providers<br/>(Grok, Midjourney, Sora, WorldLabs, FAL)"]
    end

    TauriApp --> ReactFrontend
    TauriApp --> ApiClients
    NativeApp --> ApiClients
    ApiClients --> ArtCraftBackend
    ApiClients --> AIProviders
    TauriApp --> SchemaLibs
    NativeApp --> SchemaLibs
```

**Sources:** [README.md:1-30](), [ROADMAP.md:1-47]()

---

## Summary of Subsystems

| Subsystem | Location | Description | Child Page Link |
|-----------|----------|-------------|-----------------|
| **System Components** | `crates/desktop/artcraft`, `frontend/`, `artcraft-native/` | Tauri desktop app, React shell, pure-Rust native client, and API clients | [System Components](#1.1) |
| **Monorepo Structure** | Workspace root, `frontend/` | Cargo workspace crates and Nx/npm frontend project layout | [Monorepo Structure](#1.2) |
| **Technology Stack** | Across workspace | Rust, Tauri 2, React, Vite, Nx, Zustand, Tailwind, Three.js, SQLite + sqlx | [Technology Stack](#1.3) |
| **Developer Setup** | `script/artcraft/unix_dev.sh`, `_docs/` | Build scripts, launchers, offline compilation, and developer tooling | [Developer Setup & Local Tooling](#1.4) |

**Sources:** [README.md:1-30](), [NOTICE:1-51]()

---

## Roadmap and Vision

ArtCraft is actively evolving toward robust, high-performance local and remote creative workflows, aiming to surpass model aggregation sites by providing tactile computing surfaces for video and image direction [ROADMAP.md:1-20](). For details on the architectural roadmap, see [ROADMAP.md:28-35]().

**Sources:** [ROADMAP.md:1-47]()

---

