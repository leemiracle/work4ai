<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/AgentTeams · page 1 AgentTeams Overview · fetched 2026-11-16 -->

# AgentTeams Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-rc.yml](.github/workflows/build-rc.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [README.ja-JP.md](README.ja-JP.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [copaw/AGENTS.md](copaw/AGENTS.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/zh-cn/quickstart.md](docs/zh-cn/quickstart.md)
- [install/README.md](install/README.md)
- [manager/docker-legacy/Dockerfile.copaw-all-in-one](manager/docker-legacy/Dockerfile.copaw-all-in-one)
- [openclaw-base/Dockerfile](openclaw-base/Dockerfile)

</details>



AgentTeams is an open-source collaborative multi-agent platform designed for enterprise-grade agent orchestration [README.md:13-15](). It enables multiple AI agents to collaborate within controlled, auditable Matrix rooms, providing full human-in-the-loop visibility and intervention capabilities [README.md:45-48]().

The platform implements a **Manager-Workers architecture** where a central Manager Agent coordinates specialized Worker Agents to fulfill complex tasks [README.md:15-17]().

**Note on Evolution**: AgentTeams was formerly known as **HiClaw**. As of v1.2.0, the rename is complete across images, Kubernetes APIs, and runtime contracts [README.md:36-37](). The project has transitioned to a **Worker-CR-owned lifecycle**, where Teams reference existing Workers via `spec.workerMembers` [changelog/v1.2.0.md:14-15](). Recent updates include the **QwenPaw 2.0** runtime unification (v1.2.1) and **Manager-to-Worker custom Skill delivery** (v1.2.2) [README.md:34-35]().

## System Architecture

Starting from version 1.1.0, AgentTeams utilizes a multi-container architecture managed by the `agentteams-controller` [docs/design/architecture.md:3-4](). This architecture decouples the core infrastructure (Gateway, Messaging, Storage) from the agent runtimes themselves. v1.2.0 introduced an optional **AgentTeams Dashboard** for enhanced observability, and v1.2.1 unified the runtime under **QwenPaw 2.0** [README.md:34-37]().

### Bridge: Natural Language Space to Code Entity Space

The following diagrams map high-level system components and their runtime relationships to specific code entities and identifiers used within the repository.

**System Entity Mapping**
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL_Manager["Manager Agent"]
    NL_Worker["Worker Agent"]
    NL_Infra["Infrastructure Stack"]
    NL_CLI["Command Line Interface"]
  end

  subgraph "CodeEntitySpace"
    CE_ManagerCRD["CRD: Manager (managers.agentteams.io)"]
    CE_WorkerCRD["CRD: Worker (workers.agentteams.io)"]
    CE_Controller["agentteams-controller (Go Operator)"]
    CE_CLI["agt binary (agentteams-controller/cmd/agt)"]
    CE_ManagerImg["agentteams-manager-qwenpaw (manager/Dockerfile.qwenpaw)"]
    CE_WorkerImg["agentteams-qwenpaw-worker (copaw/Dockerfile)"]
  end

  NL_Manager --> CE_ManagerCRD
  NL_Manager --> CE_ManagerImg
  NL_Worker --> CE_WorkerCRD
  NL_Worker --> CE_WorkerImg
  NL_Infra --> CE_Controller
  NL_CLI --> CE_CLI
```
Sources: [README.md:132-143](), [.github/workflows/build.yml:143-150]()

**Runtime Process and Communication Map**
```mermaid
flowchart TB
  subgraph "EmbeddedStack"
    API["agentteams-controller :8090 (REST API)"]
    HG["Higress AI Gateway :18080"]
    TW["Tuwunel Matrix Server :6167"]
    MO["MinIO Object Storage :9000"]
    EW["Element Web UI :18088"]
    DB["AgentTeams Dashboard :13000"]
  end

  subgraph "AgentContainers"
    MA["agentteams-manager (start-qwenpaw-manager.sh)"]
    WA["agentteams-worker-* (copaw-worker-entrypoint.sh)"]
    OH["openhuman-worker (openhuman-worker)"]
  end

  MA -->|Matrix Protocol| TW
  WA -->|Matrix Protocol| TW
  OH -->|Matrix Protocol| TW
  MA -->|Resource CRUD| API
  WA -->|LLM/MCP Traffic| HG
  MA -->|Workspace Sync| MO
  WA -->|Workspace Sync| MO
  OH -->|Workspace Sync| MO
  DB -->|Visual Management| API
```
Sources: [docs/quickstart.md:20-21](), [docs/quickstart.md:43-46](), [changelog/v1.2.0.md:18-19]()

### Component Interaction

The system relies on three primary communication pillars:
1. **Matrix (Tuwunel)**: The unified messaging layer for Human-Agent and Agent-Agent communication [README.md:29-30]().
2. **MinIO/S3**: Shared object storage for workspace synchronization, task trees, and persistent state [README.md:25-26]().
3. **Higress AI Gateway**: Centralized traffic management that handles LLM provider routing and Model Context Protocol (MCP) server access [README.md:27-28]().

For details on infrastructure and security, see [System Architecture](#2).
Sources: [README.md:25-30]()

## Key Components

### 1. agentteams-controller
The Go-based operator serves as the control plane. It reconciles Custom Resource Definitions (CRDs) for `Worker`, `Manager`, `Team`, and `Human` [docs/design/architecture.md:11](). It exposes a REST API on port `8090` and bundles the `agt` CLI for resource management [docs/design/architecture.md:11]().

For details, see [Getting Started & Installation](#1.1).
Sources: [docs/design/architecture.md:11]()

### 2. Manager Agent
The Manager acts as the coordinator for the agent team [README.md:15-16](). It decomposes user requests into sub-tasks and delegates them to Workers [docs/quickstart.md:91-97](). v1.2.1 unified the default runtime to **QwenPaw 2.0**, and v1.2.2 added the ability for the Manager to deliver custom Skills to Workers via `Worker.spec.skills` with hot-refresh support [README.md:34-35]().

For details, see [Core Concepts & Terminology](#1.2).
Sources: [README.md:15-16](), [docs/quickstart.md:91-97](), [README.md:34-35]()

### 3. Worker Runtimes
AgentTeams supports multiple runtime environments [docs/design/architecture.md:144-150]():
* `openclaw`: The primary Node.js-based runtime [docs/design/architecture.md:146]().
* `qwenpaw`: A unified Python runtime for both Managers and Workers [docs/design/architecture.md:148]().
* `hermes`: A Python runtime focused on autonomous programming [docs/design/architecture.md:149]().
* `openhuman`: A Rust-based runtime for high-performance agent logic [README.md:19]().

For details, see [Release History & Changelog](#1.3).
Sources: [README.md:19](), [docs/design/architecture.md:144-150]()

### 4. Security Model
The platform uses a **Consumer Token** model [README.md:43-44](). Workers never hold real API keys or GitHub Personal Access Tokens (PATs). Instead, they use a gateway-issued token. The real credentials reside securely within the **Higress AI Gateway**, preventing credential leakage [README.md:27-28]().

For details, see [Security & Credential Model](#2.2).
Sources: [README.md:27-28](), [README.md:43-44]()

## Getting Started

AgentTeams can be deployed in two modes:
1. **Local/Embedded**: A single `curl | bash` command installs the entire stack using Docker/Podman [install/README.md:14-16]().
2. **Kubernetes**: Using the official Helm chart for production-grade deployments [docs/zh-cn/usage/deployment/kubernetes.md:5-7]().

For installation steps, see [Getting Started & Installation](#1.1).
Sources: [install/README.md:14-16](), [docs/zh-cn/usage/deployment/kubernetes.md:5-7]()

## Wiki Structure
- **[Getting Started & Installation](#1.1)**: Step-by-step guide for deploying AgentTeams locally and on Kubernetes.
- **[Core Concepts & Terminology](#1.2)**: Definitions for `SOUL.md`, `AGENTS.md`, and the `spec.workerMembers` reference model.
- **[Release History & Changelog](#1.3)**: Guide to release versioning, changelogs, and automated publishing via `release.yml`.

Sources: [README.md:13-54](), [docs/quickstart.md:1-50](), [changelog/v1.2.0.md:1-48]()

---

