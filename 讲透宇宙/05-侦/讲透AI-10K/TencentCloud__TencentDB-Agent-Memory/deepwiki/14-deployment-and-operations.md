<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 14 Deployment and Operations · fetched 2026-11-19 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [MemoryCore/Dockerfile](MemoryCore/Dockerfile)

</details>



This section provides a high-level overview of the deployment strategies and operational tools available for TencentDB Agent Memory. The system supports multiple integration modes, ranging from direct plugin usage in OpenClaw to a sidecar-assisted deployment for Hermes Agent, and a multi-service Docker stack for simplified orchestration.

## Deployment Options

TencentDB Agent Memory is designed to be host-neutral, allowing it to run in various environments through specialized adapters and sidecar processes.

### 1. Docker Three-Piece Stack
The primary production deployment utilizes a three-service architecture managed via Docker. This includes `memory-core` (the memory gateway on port 8420), `memory-hub` (a combined UI and knowledge service on ports 8125/8424), and `memory-proxy` (the LLM request interceptor on port 8096).
- **Key Files**: [MemoryCore/Dockerfile:1-164]()
- **For details, see [Docker Deployment](#14.1)**.

### 2. OpenClaw Plugin
In the OpenClaw environment, the system runs as a standard Node.js plugin. It hooks into the agent lifecycle to perform memory recall and capture.
- **For details, see [OpenClaw Plugin Integration](#10.1)**.

### 3. Hermes Sidecar (Gateway Mode)
For the Python-based Hermes Agent, the system operates as a "Sidecar." A Node.js **Gateway** server ([src/gateway/server.ts]()) runs the core memory logic, while a Python plugin communicates with it via a local HTTP REST API.
- **Key Component**: `GatewaySupervisor` manages the Node.js process lifecycle, including auto-discovery of the server path and health monitoring.
- **For details, see [Hermes Gateway (Standalone HTTP Server)](#10.2)**.

---

## Operational Tooling

The codebase includes several scripts and CLI utilities to manage the deployment lifecycle, configuration, and data maintenance.

### System Architecture and Code Entities
The following diagram maps the operational components to their respective code entities and roles within the containerized environment.

**Operational Component Mapping**
```mermaid
graph TD
    subgraph "Shell_Space"
        A["memory-tencentdb-ctl.sh"]
        B["install_hermes_memory_tencentdb.sh"]
        C["setup-offload.sh"]
        D["verify.sh"]
        E["start-all.sh"]
        F["start-all-mongo.sh"]
    end

    subgraph "Code_Entity_Space"
        G["src/gateway/server.ts"]
        H["src/cli/index.ts"]
        I["MemoryCore/Dockerfile"]
        J["src/offload/engine.ts"]
        K[".env.example"]
    end

    A -- "Controls" --> G
    B -- "Configures" --> G
    C -- "Patches/Enables" --> J
    A -- "Invokes" --> H
    D -- "Pre-check" --> I
    E -- "Deploys" --> I
    F -- "Deploys with MongoDB" --> I
    E -- "Configures" --> K
    F -- "Configures" --> K
```
Sources: [MemoryCore/Dockerfile:156-157](), [MemoryCore/Dockerfile:164-164](), [INSTALL.md:26-27](), [INSTALL.md:80-81]()

### Deployment Lifecycle Overview
The deployment process typically follows a sequence of installation, configuration, and service management. The production Docker image uses `tini` as PID 1 to ensure proper signal propagation to Node.js and its pipeline workers [MemoryCore/Dockerfile:161-162](). The image is built using a multi-stage approach to minimize size, omitting development and optional dependencies like `openclaw` or `node-llama-cpp` [MemoryCore/Dockerfile:75-88](). The `start-all.sh` script provides an interactive flow for initial setup, including LLM connectivity probes and `.env` configuration [INSTALL.md:29-37](). For MongoDB as a storage backend, `start-all-mongo.sh` is used, which sets `MEMORY_CORE_STORE_MODE=mongodb` in `.env` [INSTALL.md:80-84]().

**Deployment Flow**
```mermaid
sequenceDiagram
    participant User
    participant Script as "start-all.sh / start-all-mongo.sh"
    participant Dockerfile as "MemoryCore/Dockerfile"
    participant Container as "MemoryCore Container"
    participant Gateway as "src/gateway/server.ts"

    User->>Script: Execute Deployment Script
    Script->>Script: Copy .env.example to .env (if needed)
    Script->>Script: Prompt for LLM configs (interactive)
    Script->>Script: Probe LLM connectivity
    Script->>Script: Write configs to .env
    Script->>Dockerfile: Build/Run Docker Image
    Dockerfile->>Container: Install dependencies (deps-builder stage)
    Dockerfile->>Container: Copy app (runtime stage)
    Container->>Container: Create /data/tdai-memory, /data/config
    Container->>Gateway: Start Gateway (via tini)
    Container->>Container: Expose port 8420
    Container->>Container: Run HEALTHCHECK (curl http://127.0.0.1:8420/health)
    Note over Container: MemoryCore service running
    Script->>Script: Call init-admin, generate .admin-key
    Script->>Script: Verify admin key via POST /v3/meta/auth/verify
    Script->>User: Print export ANTHROPIC_BASE_URL...
```
Sources: [MemoryCore/Dockerfile:75-88](), [MemoryCore/Dockerfile:138-147](), [MemoryCore/Dockerfile:156-164](), [INSTALL.md:29-53]()

---

## Detailed Operations Documentation

For specific operational tasks, refer to the following child pages:

### [Docker Deployment](#14.1)
Documents the three-service stack (`memory-core:8420`, `memory-hub:8125/8424`, `proxy:8096`), multi-arch image builds (`linux/amd64` and `linux/arm64`), and the `panel-knowledge-combined` unified image. It explains how to use `verify.sh` for LLM path pre-checks and volume mounts for `/data/tdai-memory` and `/data/config` [MemoryCore/Dockerfile:138-140](). It also covers the `start-all.sh` and `start-all-mongo.sh` scripts for deploying with SQLite or MongoDB backends respectively [INSTALL.md:26-27](), [INSTALL.md:80-81]().

### [Installation and Setup Scripts](#14.2)
Covers the automated deployment logic in `install_hermes_memory_tencentdb.sh`, including directory layout conventions, legacy path migration, and Node.js dependency setup. It also details `setup-offload.sh` for enabling context offloading, `install-openclaw-plugin.sh`, `install-hermes-plugin.sh`, and the various modes of `memory-tencentdb-ctl.sh`.

### [Admin CLI and Data Tools](#14.3)
Covers the admin CLI in `src/cli/` including `seed` for bulk imports, `query`, and `stats`. It also documents `read-local-memory` for inspecting local memory stores, `seed-v2.mjs` for historical batch imports, `export-tencent-vdb`, and `import-opik-to-memory-core/-skill-py` scripts.

### [Data Migration](#14.4)
Explains the toolchain for migrating local SQLite-based memories to Tencent Cloud VectorDB (TCVDB). This includes `cli-entry.ts`, `sqlite-to-tcvdb.ts`, `config-write.ts`, and `manifest-write.ts`. It also covers the `VDB-Off` revert mode and Python scripts for upgrading legacy v2 schemas to v3. The `.dockerignore` file specifically excludes migration scripts from the production runtime image to maintain a slim footprint [MemoryCore/.dockerignore:22-22]().

Sources: [MemoryCore/Dockerfile:75-88](), [MemoryCore/Dockerfile:138-147](), [MemoryCore/Dockerfile:156-164](), [MemoryCore/.dockerignore:22-22](), [INSTALL.md:26-27](), [INSTALL.md:80-81]()

---

