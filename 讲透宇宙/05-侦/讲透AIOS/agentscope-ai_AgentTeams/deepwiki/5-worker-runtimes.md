<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/AgentTeams · page 5 Worker Runtimes · fetched 2026-11-16 -->

# Worker Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager/agent/skills/worker-management/references/worker-openclaw.json.tmpl](manager/agent/skills/worker-management/references/worker-openclaw.json.tmpl)
- [manager/configs/manager-openclaw.json.tmpl](manager/configs/manager-openclaw.json.tmpl)
- [manager/scripts/init/start-manager-agent.sh](manager/scripts/init/start-manager-agent.sh)
- [tests/test-22-delete-worker-cleanup.sh](tests/test-22-delete-worker-cleanup.sh)
- [tests/test-23-runtime-switch.sh](tests/test-23-runtime-switch.sh)
- [tests/test-25-name-validation.sh](tests/test-25-name-validation.sh)
- [worker/scripts/worker-entrypoint.sh](worker/scripts/worker-entrypoint.sh)

</details>



Worker Runtimes are the execution environments where AgentTeams workers perform their assigned tasks. While the Manager Agent (coordinator) orchestrates work, the Workers provide domain-specific capabilities such as coding, data analysis, and research. 

AgentTeams supports a heterogeneous runtime model, allowing different agents to run on different technology stacks (Node.js, Python, Rust) while adhering to a unified communication and file synchronization protocol [manager/agent/skills/worker-management/SKILL.md:13-23](). The platform supports multiple runtime architectures, providing migration paths from legacy runtimes to unified frameworks.

Sources: [manager/agent/skills/worker-management/SKILL.md:13-23](), [worker/Dockerfile:1-80]()

### Common Entrypoint Pattern

All worker runtimes follow a standardized startup sequence defined in their respective entrypoint scripts. This ensures that regardless of the underlying language, every worker initializes its environment, pulls its configuration from MinIO, and starts the file synchronization loop.

1.  **Environment Bootstrap**: Sources shared shell libraries (e.g., `agentteams-env.sh`) to prepare the container environment [worker/Dockerfile:58-59]().
2.  **Storage Configuration**: Configures the `mc` (MinIO Client) alias using controller-issued storage credentials or static environment variables [worker/Dockerfile:61-63]().
3.  **Config Pull**: Synchronizes the worker's workspace (containing configuration, `SOUL.md`, and `AGENTS.md`) from the centralized storage prefix `${AGENTTEAMS_STORAGE_PREFIX}/agents/${WORKER_NAME}/` [worker/Dockerfile:75-80]().
4.  **Runtime Initialization**: The specific runtime binary or daemon starts, loading its configuration files [worker/Dockerfile:80-80]().
5.  **File Sync Activation**: Launches the sync loop to handle bidirectional file updates between the container and MinIO [worker/Dockerfile:67-68]().

Sources: [worker/Dockerfile:1-80](), [manager/Dockerfile:1-86]()

### Runtime Comparison Table

Admin users can select the runtime during worker creation via the `agt create worker --runtime <type>` flag [manager/agent/skills/worker-management/SKILL.md:10-23]().

| Runtime | Language | RAM | Best For | Key Code Entity |
| :--- | :--- | :--- | :--- | :--- |
| **`openclaw`** | Node.js 22 | ~500MB | General tasks (Default) | `agentteams/openclaw-base` image [worker/Dockerfile:13-25]() |
| **`copaw`** | Python | ~150MB | Python/AgentScope tasks | `copaw-worker` package [manager/agent/skills/worker-management/SKILL.md:18-18]() |
| **`qwenpaw`** | Python | ~150MB | QwenPaw 2.0 plugins | `qwenpaw-worker` package [manager/agent/skills/worker-management/SKILL.md:19-19]() |
| **`hermes`** | Python | ~200MB | hermes-agent framework | `hermes-worker` package [manager/agent/skills/worker-management/SKILL.md:20-20]() |
| **`openhuman`** | Rust | ~300MB | Native Matrix / E2EE | `openhuman-worker` binary [manager/agent/skills/worker-management/SKILL.md:21-21]() |

Sources: [manager/agent/skills/worker-management/SKILL.md:13-23](), [worker/Dockerfile:13-25]()

### Architecture: Natural Language to Code Entity Mapping

The following diagrams bridge the conceptual "Natural Language Space" of agent instructions to the "Code Entity Space" of the worker runtime.

**Diagram: Worker Configuration and Execution Flow**
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["CreateWorkerAlice"] --> B["AGENTS.md Instructions"]
        C["SOUL.md Identity"] --> B
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["worker-entrypoint.sh"] -- "Pulls" --> E["MinIO Prefix Agents Alice"]
        E -- "Loads" --> F["openclaw.json"]
        F -- "Starts Daemon" --> G["openclaw.mjs"]
        G -- "Uses Native SDK" --> H["matrix-sdk-crypto"]
        H -- "Listens for" --> I["Matrix Mentions"]
        I -- "Triggers" --> J["mcporter CLI"]
    end

    B -.->|Materialized by Controller| E
    G -.->|Linked to| K["/usr/local/bin/openclaw"]
    H -.->|Native Addon| L["matrix-sdk-crypto.node"]
    J -.->|Invokes| M["MCP Server Tools"]
```
Sources: [worker/Dockerfile:65-80](), [manager/agent/skills/worker-management/SKILL.md:31-50]()

**Diagram: Synchronization Entity Mapping**
```mermaid
graph LR
    subgraph LocalContainerRuntime ["Local Container Runtime"]
        W["WORKSPACE root dir"]
        S["SCRIPTS lib dir"]
        SK["SKILLS worker dir"]
    end

    subgraph ObjectStorageMinIO ["Object Storage MinIO"]
        M_CFG["AGENTTEAMS STORAGE PREFIX agents worker name"]
        M_SHR["AGENTTEAMS STORAGE PREFIX shared"]
    end

    W -- "mc-mirror-push" --> M_CFG
    M_CFG -- "mc-mirror-pull" --> W
    SK -- "push-worker-skills.sh" --> M_CFG
    S -- "agentteams-env.sh" --> W
```
Sources: [worker/Dockerfile:58-64](), [manager/agent/skills/worker-management/scripts/push-worker-skills.sh:35-55]()

### The Runtimes

#### 5.1 OpenClaw Runtime (Node.js)
The default runtime for standard workers based on the `openclaw-base` image, providing Node.js 22 and core process management. It handles session states via `.jsonl` files and coordinates through standard entrypoint scripts and configuration merging utilities.
For details, see [OpenClaw Runtime (Node.js)](#5.1).

#### 5.2 CoPaw Runtime (Python)
A Python-based worker environment designed for integration with AgentScope and matrix channel communication. It features dedicated lifecycle management, message history injection, and synchronization hooks.
For details, see [CoPaw Runtime (Python)](#5.2).

#### 5.3 QwenPaw Runtime (Python/QwenPaw)
A unified Python runtime integrating with the TeamHarness and WorkerFlow plugin architectures. It operates as a daemon supporting desired-state apply loops via `runtime.yaml` and heartbeat reporting.
For details, see [QwenPaw Runtime (Python/QwenPaw)](#5.3).

#### 5.4 Hermes Runtime (Python/hermes-agent)
A streamlined Python runtime wrapping the `hermes-agent` framework. It utilizes a custom `matrix-nio` adapter and integrates with SQLite-backed state management while maintaining policy parity with CoPaw.
For details, see [Hermes Runtime (Python/hermes-agent)](#5.4).

#### 5.5 OpenHuman Runtime (Rust)
A high-performance Rust implementation featuring native Matrix support, end-to-end encryption capabilities, and MinIO storage synchronization integrated with the `agt` CLI.
For details, see [OpenHuman Runtime (Rust)](#5.5).

#### 5.6 DeepSeek Harness Runtime (Experimental)
An experimental worker harness providing specialized entrypoint scripts, helper modules for runtime environment projection, and custom matrix bridging test suites.
For details, see [DeepSeek Harness Runtime (Experimental)](#5.6).

Sources: [worker/Dockerfile:1-80](), [manager/agent/skills/worker-management/SKILL.md:13-23]()

---

