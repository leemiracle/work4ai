<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 8 Background Services · fetched 2026-11-13 -->

# Background Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/rate-status-burst.test.mjs](tests/rate-status-burst.test.mjs)
- [v3/@claude-flow/cli/__tests__/daemon-ai-workers-optin-2661.test.ts](v3/@claude-flow/cli/__tests__/daemon-ai-workers-optin-2661.test.ts)
- [v3/@claude-flow/cli/__tests__/daemon-start-flag-keys.test.ts](v3/@claude-flow/cli/__tests__/daemon-start-flag-keys.test.ts)
- [v3/@claude-flow/cli/__tests__/daemon-status-ttl-4238.test.ts](v3/@claude-flow/cli/__tests__/daemon-status-ttl-4238.test.ts)
- [v3/@claude-flow/cli/__tests__/lucene-bm25-porter-step4-3859.test.ts](v3/@claude-flow/cli/__tests__/lucene-bm25-porter-step4-3859.test.ts)
- [v3/@claude-flow/cli/__tests__/rate-limiter-stats-3856.test.ts](v3/@claude-flow/cli/__tests__/rate-limiter-stats-3856.test.ts)
- [v3/@claude-flow/cli/__tests__/services/ai-job-dedup.test.ts](v3/@claude-flow/cli/__tests__/services/ai-job-dedup.test.ts)
- [v3/@claude-flow/cli/__tests__/services/git-workspace-identity.test.ts](v3/@claude-flow/cli/__tests__/services/git-workspace-identity.test.ts)
- [v3/@claude-flow/cli/__tests__/services/worker-daemon-resource-thresholds.test.ts](v3/@claude-flow/cli/__tests__/services/worker-daemon-resource-thresholds.test.ts)
- [v3/@claude-flow/cli/src/commands/daemon.ts](v3/@claude-flow/cli/src/commands/daemon.ts)
- [v3/@claude-flow/cli/src/memory/lucene-bm25.ts](v3/@claude-flow/cli/src/memory/lucene-bm25.ts)
- [v3/@claude-flow/cli/src/production/rate-limiter.ts](v3/@claude-flow/cli/src/production/rate-limiter.ts)
- [v3/@claude-flow/cli/src/services/ai-job-dedup.ts](v3/@claude-flow/cli/src/services/ai-job-dedup.ts)
- [v3/@claude-flow/cli/src/services/git-workspace-identity.ts](v3/@claude-flow/cli/src/services/git-workspace-identity.ts)
- [v3/@claude-flow/cli/src/services/worker-daemon.ts](v3/@claude-flow/cli/src/services/worker-daemon.ts)
- [v3/@claude-flow/shared/src/events/event-store-pagination.test.ts](v3/@claude-flow/shared/src/events/event-store-pagination.test.ts)
- [v3/@claude-flow/shared/src/events/event-store.test.ts](v3/@claude-flow/shared/src/events/event-store.test.ts)
- [v3/@claude-flow/shared/src/events/event-store.ts](v3/@claude-flow/shared/src/events/event-store.ts)

</details>



This document describes the background services architecture in Ruflo, including the daemon system, background workers, statusline monitoring, and their orchestration. These services provide continuous monitoring, optimization, and metric collection that power the real-time statusline display and enable self-learning capabilities.

For information about the hooks system that triggers these workers, see [Hooks and Intelligence](#7). For metrics storage and retrieval, see [Memory System](#5).

## Overview Architecture

The background services architecture consists of four layers: daemon orchestration, worker scheduling, specialized workers, and the statusline display system. In Ruflo V3, the background services are managed via a dedicated `WorkerDaemon` service [v3/@claude-flow/cli/src/services/worker-daemon.ts:2-12]() and a centralized CLI daemon command [v3/@claude-flow/cli/src/commands/daemon.ts:1-8](). The system uses a persistent daemon system to maintain real-time updates and monitor codebase health across staggered intervals [v3/@claude-flow/cli/src/services/worker-daemon.ts:139-149]().

### Background Services Architecture

```mermaid
graph TB
    subgraph "Display Layer"
        Statusline["statusline.cjs<br/>Node.js UI Generator"]
        Autopilot["autopilot-state.json<br/>Context Monitor"]
    end
    
    subgraph "Orchestration Layer"
        DaemonCmd["daemon.ts<br/>CLI Command Handler"]
        WorkerDaemon["WorkerDaemon.ts<br/>Node.js Service"]
        Supervisor["RepoSupervisorRegistry<br/>Multi-Worktree Arbiter"]
    end
    
    subgraph "Background Workers"
        Audit["audit<br/>Security Scanner"]
        Optimize["optimize<br/>Performance Tuner"]
        Consolidate["consolidate<br/>Memory Distiller"]
        Map["map<br/>Codebase Grapher"]
        TestGaps["testgaps<br/>Coverage Analysis"]
    end
    
    subgraph "Safety & Governance"
        AIBudget["GlobalAiBudget<br/>Cost Circuit Breaker"]
        HeadlessExec["HeadlessWorkerExecutor<br/>Claude --print Sandbox"]
        LeaseRegistry["WorkspaceLeaseRegistry<br/>Lock Management"]
    end
    
    DaemonCmd --> WorkerDaemon
    WorkerDaemon --> Supervisor
    WorkerDaemon --> AIBudget
    WorkerDaemon --> HeadlessExec
    
    WorkerDaemon --> Audit
    WorkerDaemon --> Map
    WorkerDaemon --> Consolidate
    
    Statusline --> Autopilot
    Statusline --> WorkerDaemon
```

Sources: [v3/@claude-flow/cli/src/services/worker-daemon.ts:55-131](), [v3/@claude-flow/cli/src/commands/daemon.ts:17-47](), [v3/@claude-flow/cli/src/services/repo-supervisor.ts:9-16]().

## Statusline System

The statusline is the primary user-facing interface for background services, displaying real-time metrics in a compact format. In Ruflo V3, the previous Bash-based statusline has been replaced by an optimized Node.js delegation script `statusline.cjs` [v3/@claude-flow/cli/.claude/helpers/statusline.cjs:3-9](). This script delegates to the CLI `hooks statusline --json` command to query `AgentDB` and report real vector counts and intelligence scores [v3/@claude-flow/cli/.claude/helpers/statusline.cjs:9-11]().

The statusline utilizes a multi-tier cache to prevent terminal flickering and resource exhaustion, including a 300s data cache [v3/@claude-flow/cli/.claude/helpers/statusline.cjs:62-63]() and a tighter 20s rotation for insights [v3/@claude-flow/cli/.claude/helpers/statusline.cjs:78-79](). The statusline can display various metrics such as DDD progress, swarm status, security CVEs, cost, performance, and intelligence scores [v3/@claude-flow/cli/.claude/statusline.sh:3-3]().

For details, see [Statusline and Metrics](#8.1).

### Statusline Components and Data Flow

```mermaid
graph LR
    subgraph "Data Sources"
        AgentDB["AgentDB / SQLite<br/>Memory Persistence"]
        Autopilot["autopilot-state.json<br/>Token Usage"]
        Distill["DistillReport<br/>Memory Patterns"]
        V3Metrics["v3-progress.json<br/>DDD Progress"]
        SecurityAudit["audit-status.json<br/>Security CVEs"]
        PerformanceMetrics["performance.json<br/>Performance Metrics"]
        SwarmActivity["swarm-activity.json<br/>Active Agents"]
    end
    
    subgraph "Code Entities"
        StatusCJS["statusline.cjs<br/>Node.js Helper"]
        StatusSH["statusline.sh<br/>Bash Generator"]
        Generator["statusline-generator.ts<br/>Configurator"]
        CLI_Hooks["hooks statusline --json<br/>CLI Command"]
    end
    
    subgraph "Display Output"
        Header["RuFlo V3 ● user │ branch"]
        DDDLine["🏗️ DDD Domains [●●○○○] 2/5"]
        SwarmLine["🤖 Swarm ◉ [ 5/15] │ 🟢 CVE 3/3"]
        VectorLine["📊 AgentDB Vectors ●3104⚡"]
        PerfLine["⚡ Perf: 2.49x-7.47x"]
        SecurityLine["🔒 Security: 3 CVEs Fixed"]
    end
    
    AgentDB --> CLI_Hooks
    Distill --> CLI_Hooks
    CLI_Hooks --> StatusCJS
    Autopilot --> StatusCJS
    V3Metrics --> StatusSH
    SecurityAudit --> StatusSH
    PerformanceMetrics --> StatusSH
    SwarmActivity --> StatusSH

    StatusSH --> Header
    StatusSH --> DDDLine
    StatusSH --> SwarmLine
    StatusSH --> VectorLine
    StatusSH --> PerfLine
    StatusSH --> SecurityLine
    
    StatusCJS --> StatusSH
```

Sources: [v3/@claude-flow/cli/.claude/helpers/statusline.cjs:29-43](), [v3/@claude-flow/cli/src/init/statusline-generator.ts:68-76](), [v3/@claude-flow/cli/src/services/worker-daemon.ts:32-37](), [.claude/statusline.sh:3-3](), [.claude/statusline.sh:15-17](), [.claude/statusline.sh:70-73](), [.claude/statusline.sh:85-88](), [.claude/statusline.sh:93-94](), [.claude/statusline.sh:125-130]().

## Background Workers

The worker system consists of specialized background workers defined in the `WorkerDaemon` [v3/@claude-flow/cli/src/services/worker-daemon.ts:39-53](). In V3, workers are categorized into **Local Workers** (running locally without AI costs) and **Headless Workers** (invoking Claude Code via `--print`) [v3/@claude-flow/cli/src/services/headless-worker-executor.ts:38-51]().

A significant V3 addition is the `consolidate` worker, which performs real memory distillation (ADR-174) by converting memory entries into episodes and reasoning patterns [v3/@claude-flow/cli/src/services/worker-daemon.ts:9-10](). The `plugin-creator` example also demonstrates how plugins can register their own workers using `WorkerBuilder` and `WorkerFactory` [v3/@claude-flow/plugins/examples/plugin-creator/index.ts:21-22]().

For details, see [Background Workers](#8.2).

### Worker Configuration and Scheduling

| Worker | Type | Interval | Purpose |
|:-------|:-----|:---------|:--------|
| **map** | Local | 15 min | Codebase mapping and graph generation [v3/@claude-flow/cli/src/services/worker-daemon.ts:140](). |
| **audit** | Headless | 10 min | Security analysis and CVE scanning [v3/@claude-flow/cli/src/services/worker-daemon.ts:141](). |
| **optimize** | Headless | 15 min | Performance optimization and resource tuning [v3/@claude-flow/cli/src/services/worker-daemon.ts:142](). |
| **consolidate**| Local | 30 min | Memory distillation (ADR-174) [v3/@claude-flow/cli/src/services/worker-daemon.ts:143](). |
| **testgaps** | Headless | 20 min | Test coverage analysis and gap detection [v3/@claude-flow/cli/src/services/worker-daemon.ts:144](). |
| **backup** | Local | 24 hours | WAL-safe memory DB rotation [v3/@claude-flow/cli/src/services/worker-daemon.ts:145](). |
| **harness** | Local | 6 hours | Self-optimizing harness loop [v3/@claude-flow/cli/src/services/worker-daemon.ts:146](). |
| **ultralearn** | Headless | 1h | Continuous learning and pattern extraction [v3/@claude-flow/mcp/.claude/settings.json:167-167]() |
| **deepdive** | Headless | 4h | In-depth analysis of complex changes [v3/@claude-flow/mcp/.claude/settings.json:168-168]() |
| **document** | Headless | 1h | Automated documentation generation [v3/@claude-flow/mcp/.claude/settings.json:169-169]() |
| **refactor** | Headless | N/A | Code refactoring suggestions and execution [v3/@claude-flow/mcp/.claude/settings.json:170-170]() |
| **benchmark** | Headless | N/A | Performance benchmarking and regression detection [v3/@claude-flow/mcp/.claude/settings.json:171-171]() |

Sources: [v3/@claude-flow/cli/src/services/worker-daemon.ts:139-149](), [v3/@claude-flow/cli/src/services/worker-daemon.ts:32-33](), [v3/@claude-flow/plugins/examples/plugin-creator/index.ts:21-22](), [v3/@claude-flow/mcp/.claude/settings.json:167-171]().

## Daemon Management

The `ruflo daemon` command manages the lifecycle of the background process, supporting both foreground and background (detached) modes [v3/@claude-flow/cli/src/commands/daemon.ts:29-30](). It implements resource threshold monitoring for CPU load and free memory to ensure workers do not impact host performance [v3/@claude-flow/cli/src/commands/daemon.ts:37-38](). The daemon can be configured to autostart via the `SessionStart` hook [v3/@claude-flow/mcp/.claude/settings.json:85-93]().

For details, see [Daemon Management](#8.3).

### Daemon Operations and Scoping
*   **Multi-Worktree Election**: The `RepoSupervisorRegistry` elects one daemon per repository to own the recurring AI schedule, preventing redundant launches across worktrees [v3/@claude-flow/cli/src/services/repo-supervisor.ts:9-16]().
*   **Self-Termination**: Daemons include a TTL (Time-To-Live) mechanism (default 12h) to ensure forgotten background processes gracefully shut down [v3/@claude-flow/cli/src/commands/daemon.ts:41]().
*   **Headless Consent**: AI workers require explicit opt-in via `--headless`; by default, the daemon only runs local workers to prevent unauthorized model calls [v3/@claude-flow/cli/src/commands/daemon.ts:31-35]().
*   **Distillation Control**: The `consolidate` worker's distillation pass can be temporarily disabled using the `--no-distill` flag [v3/@claude-flow/cli/src/commands/daemon.ts:27]().
*   **PID Management**: The daemon manages its process ID (PID) to allow for proper `start`, `stop`, and `status` commands.
*   **Git Workspace Identity**: The daemon identifies itself with the current Git workspace to ensure correct context and prevent cross-project interference.
*   **Worker Orchestration**: The daemon orchestrates the execution of various background workers based on their schedules and triggers defined in `settings.json` [v3/@claude-flow/mcp/.claude/settings.json:173-205]().

Sources: [v3/@claude-flow/cli/src/commands/daemon.ts:17-47](), [v3/@claude-flow/cli/src/services/worker-daemon.ts:105-131](), [v3/@claude-flow/cli/src/services/worker-daemon.ts:155-163](), [v3/@claude-flow/mcp/.claude/settings.json:85-93](), [v3/@claude-flow/mcp/.claude/settings.json:173-205]().

---

