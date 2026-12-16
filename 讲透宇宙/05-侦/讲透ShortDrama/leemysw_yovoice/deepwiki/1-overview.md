<!-- source: DeepWiki mcp.deepwiki.com · repo leemysw/yovoice · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- README_zh.md
- internal/workbench/workbench.go
- internal/workbench/workbench_test.go
- web/src/shared/workbench.ts

</details>



yovoice is an open-source, local-first desktop audio and music creation workbench designed for macOS and Windows [README.md:32-35](). It provides a unified environment to transform text into expressive speech, cloned voices, vocal songs, and multi-track MIDI scores [README.md:34](). The system architecture integrates a Go backend service [internal/workbench/workbench.go:22-43](), a React/TypeScript web UI (`web/src`), native desktop shells, and the C++ [audio.cpp](https://github.com/0xShug0/audio.cpp) inference engine [README.md:44]().

Sources: [README.md:32-44](), [internal/workbench/workbench.go:22-43]()

## High-Level System Architecture

The following diagram maps the high-level functional components of yovoice to their corresponding codebase paths and entities.

Title: System Component Architecture Map

```mermaid
graph TD
    UI[""React Web UI (web/src)""] -->|HTTP / SSE / RPC| API[""Go HTTP & Desktop Server (internal/desktop, internal/remote)""]
    API --> WB[""Workbench Service (internal/workbench/workbench.go)""]
    WB --> ST[""SQLite Store & State (internal/store)""]
    WB --> ENG[""Audio Engine Wrapper (internal/engine)""]
    ENG --> CXX[""audio.cpp C++ Binary (audiocpp_server)""]
    WB --> SC[""Score Engine & MIDI (internal/score)""]
    WB --> LLM[""AI Provider Client (internal/llm)""]
    
    subgraph Desktop Shells
        MAC[""macOS Host (internal/desktop/darwin)""]
        WIN[""Windows Host (internal/desktop/windows)""]
    end
    
    MAC -.-> API
    WIN -.-> API
```

Sources: [internal/workbench/workbench.go:22-43](), [web/src/shared/workbench.ts:32-33]()

---

## Architecture and Process Topology

The desktop host manages the lifecycle of the `yovoice-service` Go backend, which runs as a local HTTP and RPC server [internal/workbench/workbench.go:45-74](). The web UI communicates with the backend via loopback HTTP and Server-Sent Events (SSE) for real-time task state updates and activity tracking. Audio generation and model execution are offloaded to the standalone `audiocpp_server` inference engine.

For detailed information on process supervision, data roots, authentication tokens, loopback binding, and SSE state channels, see [Architecture and Process Topology](#1.1).

Sources: [internal/workbench/workbench.go:45-74](), [internal/workbench/workbench.go:102-202]()

---

## Getting Started and Development Workflow

Local development relies on a standard Go and pnpm toolchain managed through a central `Makefile`. Developers use `make install` and `make app-run` to build dependencies and launch the workbench [README_zh.md:140-143](). Code quality and formatting are enforced via CI check pipelines and strict repository conventions outlined in development guides.

For instructions on setting up your local environment, running browser tests, and executing CI checks, see [Getting Started and Development Workflow](#1.2).

Sources: [README_zh.md:140-145](), [CHANGELOG.md:151-152]()

---

## Release History and Feature Evolution

yovoice has evolved rapidly from early single-file state management (`state.json`) toward a robust transactional SQLite store with automated backups and migration routines [CHANGELOG.md:14-23](). Recent releases added comprehensive score projects, MIDI import/export workflows, remote speech services with MCP support, and direct model downloads from Hugging Face and ModelScope [CHANGELOG.md:11-32]().

For a complete breakdown of version milestones, schema upgrades, and feature deprecations, see [Release History and Feature Evolution](#1.3).

Sources: [CHANGELOG.md:7-46]()

---

## Control and Data Flow Entity Mapping

The following diagram illustrates how user actions in the interface trace through the Go backend service to storage and execution modules.

Title: Request and Control Flow Entity Map

```mermaid
graph LR
    User[""Web UI Action""] -->|SaveDraft() / StartGeneration()| WB[""Workbench.begin() (internal/workbench/workbench.go)""]
    WB -->|Update State| ST[""Store.Update() (internal/store)""]
    WB -->|Build Inference Request| EG[""engine.BuildRequest() (internal/workbench/workbench_test.go)""]
    EG -->|Subprocess / IPC| CLI[""audiocpp_server""]
    ST -->|Persist Metadata| SQL[""SQLite DB (yovoice.db)""]
```

Sources: [internal/workbench/workbench.go:77-80](), [internal/workbench/workbench_test.go:31-74]()

---

