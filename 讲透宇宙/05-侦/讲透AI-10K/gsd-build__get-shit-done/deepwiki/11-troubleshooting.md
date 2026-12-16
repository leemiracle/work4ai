<!-- source: DeepWiki mcp.deepwiki.com · repo gsd-build/get-shit-done · page 11 Troubleshooting · fetched 2026-11-19 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/gsd/health.md](commands/gsd/health.md)
- [commands/gsd/ns-context.md](commands/gsd/ns-context.md)
- [commands/gsd/ns-ideate.md](commands/gsd/ns-ideate.md)
- [commands/gsd/ns-manage.md](commands/gsd/ns-manage.md)
- [commands/gsd/ns-project.md](commands/gsd/ns-project.md)
- [commands/gsd/ns-review.md](commands/gsd/ns-review.md)
- [commands/gsd/ns-workflow.md](commands/gsd/ns-workflow.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/README.md](docs/README.md)
- [docs/RELEASE-v1.42.1.md](docs/RELEASE-v1.42.1.md)
- [docs/RELEASE-v1.42.3.md](docs/RELEASE-v1.42.3.md)
- [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- [get-shit-done/bin/lib/context-utilization.cjs](get-shit-done/bin/lib/context-utilization.cjs)
- [get-shit-done/workflows/health.md](get-shit-done/workflows/health.md)
- [tests/enh-2446-milestones-drift.test.cjs](tests/enh-2446-milestones-drift.test.cjs)
- [tests/enh-2792-namespace-skills.test.cjs](tests/enh-2792-namespace-skills.test.cjs)

</details>



This page provides diagnostic procedures and solutions for common issues encountered when installing, configuring, and operating GSD across its supported runtimes. The focus is on systematic problem identification and resolution using GSD's diagnostic commands and configuration options.

For details on setup, see [Getting Started](#2). For runtime-specific configuration, see [Multi-Runtime Support](#2.2). For workflow execution patterns, see [Development Lifecycle](#3.2).

---

## Diagnostic Commands Overview

GSD provides dedicated diagnostic workflows accessible via `/gsd:` commands. These tools validate directory integrity, investigate gaps, and report project health.

| Command | Purpose | Output |
|---------|---------|--------|
| `/gsd:health` | Validates `.planning/` directory integrity [get-shit-done/workflows/health.md:1-3]() | Integrity report with `--repair` option [get-shit-done/workflows/health.md:82-134]() |
| `/gsd:verify-work` | Validates built features via goal-backward verification [docs/FEATURES.md:15]() | `VERIFICATION.md` and `UAT.md` tracking results [docs/USER-GUIDE.md:179-181]() |
| `/gsd:debug` | Systematic debugging using scientific method [docs/COMMANDS.md:213-214]() | Debug session via `gsd-debugger` agent [docs/AGENTS.md:27-28]() |
| `/gsd:progress` | Reports current position and session memory [docs/COMMANDS.md:209-211]() | Status report derived from `STATE.md` [docs/USER-GUIDE.md:92]() |

### Health Check Logic
The health command performs primary validation checks (E001-E005, W001-W019) to ensure the planning environment is functional [get-shit-done/workflows/health.md:162-183](). It checks for the existence of core files like `PROJECT.md`, `ROADMAP.md`, and `STATE.md`, and can detect drift in archived milestones [tests/enh-2446-milestones-drift.test.cjs:30-46]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User runs /gsd:health"]
        Status["Status: HEALTHY | DEGRADED | BROKEN"]
        ContextReport["Context utilization: NN% (state)"]
    end

    subgraph "Code Entity Space"
        HealthWorkflow["get-shit-done/workflows/health.md"]
        GsdSdkQuery["gsd-sdk query validate.health"]
        GsdSdkContext["gsd-sdk query validate.context"]
        ConfigJson[".planning/config.json"]
        StateMd[".planning/STATE.md"]
        RoadmapMd[".planning/ROADMAP.md"]
        ProjectMd[".planning/PROJECT.md"]
    end

    User --> HealthWorkflow
    HealthWorkflow -->|"Normal Mode"| GsdSdkQuery
    HealthWorkflow -->|"--context flag"| GsdSdkContext
    GsdSdkQuery -->|"Check E001"| Dir[".planning/ directory"]
    GsdSdkQuery -->|"Check E002"| ProjectMd
    GsdSdkQuery -->|"Check E003"| RoadmapMd
    GsdSdkQuery -->|"Check E004"| StateMd
    GsdSdkQuery -->|"Check E005"| ConfigJson
    GsdSdkContext --> ContextReport
    GsdSdkQuery --> Status
```
**Sources:** [get-shit-done/workflows/health.md:63-77](), [get-shit-done/workflows/health.md:162-183](), [tests/enh-2446-milestones-drift.test.cjs:30-46]()

---

## Installation and Update Issues

### Runtime Detection and Configuration Issues
**Symptom:** Commands are not recognized or agents fail to resolve the correct model.

1.  **Runtime-Aware Profiles:** GSD uses `model_profile` and `model_overrides` to resolve model IDs [docs/CONFIGURATION.md:139-141](). Profiles like `opus`, `sonnet`, and `haiku` resolve to runtime-native model IDs [docs/CONFIGURATION.md:140]().
2.  **Slash Formatting:** v1.42.3 introduced `runtime-slash.cjs` to ensure emitted commands match the runtime's routing shape (e.g., `/gsd-` for Claude, `$` for Codex) [docs/RELEASE-v1.42.3.md:38-46]().
3.  **Installer Migration:** The installer includes a migration framework with baseline scanning and user-owned artifact preservation [docs/RELEASE-v1.42.1.md:37-44]().

**Resolution:** For detailed troubleshooting of installation failures and update conflicts, see [Installation and Update Issues](#11.1).

**Sources:** [docs/CONFIGURATION.md:139-141](), [docs/RELEASE-v1.42.3.md:38-46](), [docs/RELEASE-v1.42.1.md:37-44]()

---

## Execution and Checkpoint Issues

### Executor Failures and State Drift
**Symptom:** The execution phase stalls, or the system reports state inconsistency.

*   **STATE.md Synchronization:** GSD maintains session state in `STATE.md`. v1.42.1 improved idempotency to ensure phase completion doesn't leave stale progress or focus fields [docs/RELEASE-v1.42.1.md:111-115]().
*   **Quota Recovery:** Execution now classifies provider quota failures (e.g., `429`, `RESOURCE_EXHAUSTED`) and guides users through wait-and-resume paths [docs/RELEASE-v1.42.1.md:73-76]().
*   **Worktree Isolation:** Executors are forbidden from using `git stash` to prevent violating worktree isolation during parallel execution [docs/RELEASE-v1.42.3.md:107-110]().

**Resolution:** For detailed troubleshooting of executor failures and checkpoint handling, see [Execution and Checkpoint Issues](#11.2).

**Sources:** [docs/RELEASE-v1.42.1.md:111-115](), [docs/RELEASE-v1.42.1.md:73-76](), [docs/RELEASE-v1.42.3.md:107-110]()

---

## Verification Failures

### Goal-Backward Gaps
**Symptom:** `/gsd:verify-work` identifies discrepancies between implementation and requirements.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Verification["Verifier finds goal-backward gaps"]
    end

    subgraph "Code Entity Space"
        GsdVerifier["gsd-verifier"]
        NyquistAuditor["gsd-nyquist-auditor"]
        VerificationMd["VERIFICATION.md"]
        UatMd["UAT.md"]
        RequirementsMd["REQUIREMENTS.md"]
    end

    Verification --> GsdVerifier
    GsdVerifier -->|"Check against"| RequirementsMd
    GsdVerifier -->|"Generate"| VerificationMd
    GsdVerifier -->|"Trigger"| NyquistAuditor
    NyquistAuditor -->|"Validate Test Coverage"| Codebase["Codebase"]
    Verification --> UatMd
```

GSD uses a goal-backward methodology where the `gsd-verifier` checks implementation against `REQUIREMENTS.md` [docs/AGENTS.md:24](). `Nyquist Validation` ensures that implementation logic is mirrored by corresponding test coverage [docs/FEATURES.md:26]().

**Resolution:** For troubleshooting verification failures and gap closure loops, see [Verification Failures](#11.3).

**Sources:** [docs/AGENTS.md:24](), [docs/FEATURES.md:26](), [docs/USER-GUIDE.md:179-181]()

---

## Context and Performance

### Context Utilization and Bloat
**Symptom:** Performance slows down or reasoning quality degrades as the session progresses.

*   **Namespace Meta-Skills:** v1.40 introduced hierarchical routing to reduce cold-start system-prompt overhead from ~2,150 tokens to ~120 tokens [docs/COMMANDS.md:17-19]().
*   **Context Monitoring:** `/gsd:health --context` provides a dedicated check for session context utilization, recommending `/gsd:thread` if utilization exceeds 60% [commands/gsd/health.md:15-22]().
*   **Skill Surface Budgeting:** Users can toggle skill clusters via `/gsd:surface` to reduce the active toolset and save context [docs/RELEASE-v1.42.1.md:31-35]().

**Resolution:** For details on managing context exhaustion and performance, see [Context and Performance](#11.4).

**Sources:** [docs/COMMANDS.md:17-19](), [commands/gsd/health.md:15-22](), [docs/RELEASE-v1.42.1.md:31-35]()

---

