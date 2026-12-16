<!-- source: DeepWiki mcp.deepwiki.com · repo liguobao/ds-harness-remote · page 1 Overview · fetched 2026-11-13 -->

# 1. Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release-notes.md](.github/release-notes.md)
- [AGENTS.md](AGENTS.md)
- [README.en.md](README.en.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [docs/CHANGELOG.md](docs/CHANGELOG.md)
- [docs/README.md](docs/README.md)
- [docs/TODO.md](docs/TODO.md)
- [packages/plugin/README.md](packages/plugin/README.md)

</details>



## Purpose and Scope
`ds-harness-remote` provides secure, end-to-end encrypted (E2EE) remote access to DeepSeek Harness instances, allowing users to connect to their local workspaces, terminals, and AI sessions from mobile devices, web browsers, or secondary computers without exposing listening ports or public IP addresses [README.md:30-51](). 

This parent page introduces the high-level architecture, monorepo layout, and core concepts of the codebase. Detailed technical specifications are delegated to child pages covering installation, monorepo tooling, protocols, and design documents.

Sources: `README.md:30-51`, `docs/README.md:5-13`

---

## High-Level Architecture and Core Concepts

The system operates across a host-client model where a Host running inside DeepSeek Harness ([packages/plugin]()) coordinates with remote clients via an adaptive transport layer ([packages/webrtc]()) secured by Noise protocol encryption ([packages/crypto]()). The self-hosted or managed relay server ([apps/server]()) acts strictly as a blind packet forwarder, preserving end-to-end cryptographic isolation.

```mermaid
graph TD
    Client["Client App (apps/android, apps/vscode, Web)"] -->| "Noise_IK Secure Channel" | Transport["Adaptive Transport (packages/webrtc)"]
    Transport -->| "Control & Data Frames" | HostPlugin["Host Plugin Runtime (packages/plugin)"]
    HostPlugin -->| "Typert Carrier / Session V3" | HarnessCore["DeepSeek Harness Core"]
    HostPlugin -->| "ACP Gateway" | AgentBackends["Agent Backends (CodeX, Cursor, Antigravity)"]
    
    subgraph "Blind Relay Plane"
      Server["Relay / Signaling Server (apps/server)"]
    end
    
    Transport -.->| "Encrypted Signaling / Relay" | Server
```
*Figure 1: High-level architectural flow connecting client interfaces to the host plugin runtime through cryptographic and transport layers.*

Sources: `README.md:181-185`, `docs/README.md:5-17`

---

## Monorepo Layout and Core Packages

The project is structured as a pnpm workspace containing shared core packages under `packages/` and client/server applications under `apps/`. 

```mermaid
graph LR
    Root["ds-harness-remote Root"] --> Pkg["packages/"]
    Root --> App["apps/"]
    
    Pkg --> Proto["protocol/"]
    Pkg --> Crypto["crypto/"]
    Pkg --> WebRTC["webrtc/"]
    Pkg --> Core["client-core/"]
    Pkg --> Plugin["plugin/"]
    
    App --> Server["server/"]
    App --> Android["android/"]
    App --> VSCode["vscode/"]
    App --> Browser["browser/"]
```
*Figure 2: Monorepo workspace hierarchy mapping directory structures to functional entities.*

Sources: `docs/README.md:5-13`

---

## Child Pages and Navigation

For comprehensive details on specific system boundaries, refer to the following child pages:

- [Installation and Getting Started](#1.1) — Covers plugin installation via `dsh`, the `install.sh` setup script, Node.js environment baselines, and version compatibility matrices. For details, see [README.md:88-105]() and `docs/CHANGELOG.md:7-11`.
- [Repository Layout and Monorepo Tooling](#1.2) — Details pnpm workspaces, package manifests, Cordis integration patches, build scripts, and mock-host test fixtures. For details, see `docs/README.md:5-15`.
- [Design Documents and Roadmap](#1.3) — Summarizes architectural design docs, functional requirements, changelogs, and the development roadmap. For details, see `docs/README.md:18-36` and `docs/CHANGELOG.md:1-25`.

Sources: `README.md:88-105`, `docs/README.md:5-36`, `docs/CHANGELOG.md:1-25`

---

