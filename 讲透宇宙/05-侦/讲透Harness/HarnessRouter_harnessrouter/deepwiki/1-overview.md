<!-- source: DeepWiki mcp.deepwiki.com · repo HarnessRouter/harnessrouter · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docs/images/02-first-screen-v2.png](docs/images/02-first-screen-v2.png)
- [docs/images/task-run.png](docs/images/task-run.png)
- [docs/self-hosting-guide.md](docs/self-hosting-guide.md)
- [gateway/app.py](gateway/app.py)
- [runner/server.py](runner/server.py)
- [ui/public/logos/deepseek.png](ui/public/logos/deepseek.png)
- [ui/src/app/(app)/integrations/page.tsx](ui/src/app/(app)/integrations/page.tsx)
- [ui/src/lib/harness.ts](ui/src/lib/harness.ts)

</details>



**HarnessRouter Community Edition (CE)** is a self-hosted, all-in-one distribution of the **Unified Harness Protocol (UHP)** [README.md:27-28](). It provides a unified API and management console to run agent harnesses—such as **Claude Code**, **Codex**, and **Hermes**—on local hardware without external cloud dependencies [README.md:20-28]().

For deployment instructions, environment variables, and initial setup, see [Getting Started](#1.1). For an in-depth breakdown of fundamental domain objects, see [Core Concepts and Terminology](#1.2).

Sources: [README.md:20-28]()

## System Architecture

HarnessRouter CE operates via a three-process container architecture managed by an entrypoint script [docker/entrypoint.sh:2-9](). The services communicate over loopback within a single container [docker/entrypoint.sh:54-56]():
*   **Console (UI)**: Next.js frontend application [Dockerfile:30-44]().
*   **Gateway**: Python FastAPI control plane implementing UHP orchestration (`gateway/app.py`) [gateway/app.py:1-13]().
*   **Runner**: In-sandbox execution engine managing agent CLI processes (`runner/server.py`) [runner/server.py:1-42]().

### Process Communication and Code Entities

Diagram illustrating the mapping between system components and their underlying code implementations.

```mermaid
graph TD
    subgraph "Container Processes"
        UI["Console UI (Next.js)"] -->|"harnessFetch() ui/src/lib/harness.ts"| GW["Gateway (gateway/app.py)"]
        GW -->|"Proxy Turn Request"| RN["Runner (runner/server.py)"]
        RN -->|"Spawns Agent CLI"| CLI["Agent CLI Process"]
        GW -->|"Persistence"| DB["SQLite DB / Files (/data)"]
    end
    CLI -->|"Model API Calls"| MP["Model Providers"]
```
Sources: [gateway/app.py:1-13](), [runner/server.py:1-42](), [ui/src/lib/harness.ts:1-14](), [docker/entrypoint.sh:2-9]()

For deep technical details on the gateway and runner subsystems, see [Gateway](#2.1) and [Runner](#2.2).

Sources: [gateway/app.py:1-13](), [runner/server.py:1-42](), [docker/entrypoint.sh:2-9]()

## Core Concepts and Terminology

The domain model revolves around configuration and execution primitives defined across the gateway and UI layers [ui/src/lib/harness.ts:15-71](). 

### Core Domain Objects and Code Structures

Diagram linking domain abstractions to TypeScript interfaces in the codebase.

```mermaid
erDiagram
    "CustomHarness" ||--o{ "McpServer" : configures
    "CustomHarness" }o--|| "OobHarness" : extends
    "OobHarness" ||--o{ "Base" : implements
```
Sources: [ui/src/lib/harness.ts:15-60]()

For complete definitions of Harness, Task, Session, Turn, Workspace, Base, and Skill, see [Core Concepts and Terminology](#1.2). For deployment guides, see [Getting Started](#1.1).

Sources: [ui/src/lib/harness.ts:15-71]()

## Media and Document Subsystems

HarnessRouter includes auxiliary planes for document rendering and multi-modal generation:
*   **Document Preview**: Headless **LibreOffice** processes render office documents (`.docx`, `.pptx`, `.xlsx`) into viewable PDF artifacts [Dockerfile:68-79]().
*   **Media Plane**: Integrates `ffmpeg` and `ffprobe` for asset assembly and media generation pipelines [Dockerfile:85-90]().

For configuration and architecture of media pipelines, see [Media Generation (Media Plane)](#5).

Sources: [Dockerfile:68-90]()

---

