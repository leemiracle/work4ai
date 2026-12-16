<!-- source: DeepWiki mcp.deepwiki.com · repo callstack/agent-device · page 7 Replay, Testing, and Observability · fetched 2026-11-16 -->

# Replay, Testing, and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/maestro/src/internal/__tests__/export-navigation.test.ts](packages/maestro/src/internal/__tests__/export-navigation.test.ts)
- [packages/maestro/src/internal/export-flow.ts](packages/maestro/src/internal/export-flow.ts)
- [packages/maestro/src/internal/export-navigation.ts](packages/maestro/src/internal/export-navigation.ts)
- [packages/maestro/src/internal/export-types.ts](packages/maestro/src/internal/export-types.ts)
- [src/cli/commands/__tests__/replay-maestro-export.test.ts](src/cli/commands/__tests__/replay-maestro-export.test.ts)
- [src/commands/replay/index.test.ts](src/commands/replay/index.test.ts)
- [src/commands/replay/index.ts](src/commands/replay/index.ts)
- [website/docs/docs/replay-e2e.md](website/docs/docs/replay-e2e.md)

</details>



This page provides an overview of the execution engine for automated tests and scripts, compatibility with external tools like Maestro, performance profiling capabilities, and the observability stack used for debugging and diagnostics.

For deep technical details, refer to the following child pages:
- [Replay Engine and Test Runner](#7.1) — The `.ad` script format, script execution, test suites, sharding, and retry logic.
- [Maestro Compatibility Layer](#7.2) — YAML flow parsing, command mapping, assertions, and variable scopes.
- [Performance Profiling and Tracing](#7.3) — Profiling commands, `xctrace`, `simpleperf`/`perfetto`, and tracing backends.
- [Observability: Logs, Network, and Screenshot Diff](#7.4) — Log streaming, network traffic capture, and visual regression snapshot comparison.

## Replay Engine and Test Runner

The Replay Engine is responsible for executing `.ad` scripts (the agent-device native execution format) and YAML-based flows. It features a robust test runner capable of discovery, sharding, and parallel or serial execution across multiple target devices [website/docs/docs/replay-e2e.md:1-126](). 

Users work in two passes: exploring and recording actions via snapshots and interactions, and subsequently replaying the recorded `.ad` scripts for deterministic validation [website/docs/docs/replay-e2e.md:11-17](). The `replay` command handles single script runs, while `test` processes folders or globs of scripts as an E2E suite [src/commands/replay/index.ts:38-45]().

For details, see [Replay Engine and Test Runner](#7.1).

### Test Execution Flow

The following diagram illustrates the high-level transition from CLI command input to script execution.

```mermaid
graph TD
    subgraph "CLI Space"
        CLI["index.ts"] -- "reads input" --> Reader["replayCliReader"]
    end

    subgraph "Daemon Space"
        Reader -- "writes request" --> Writer["replayDaemonWriter"]
    end

    subgraph "Replay Runtime"
        Writer -- "interprets" --> Script[".ad script file"]
    end

    linkStyle 0,1,2 stroke-width:2px;
```
Sources: [src/commands/replay/index.ts:38-75]()

---

## Maestro Compatibility Layer

Agent-device provides a native compatibility layer for **Maestro**, allowing users to run existing Maestro YAML flows directly on agent-device infrastructure [website/docs/docs/replay-e2e.md:9](). This layer translates Maestro-specific commands, assertions, and app configurations into the underlying agent-device command surface and runtime operations [packages/maestro/src/internal/export-flow.ts:51-99]().

For details, see [Maestro Compatibility Layer](#7.2).

---

## Performance Profiling and Tracing

The performance subsystem provides tooling for measuring application responsiveness, frame rates, and resource utilization during test execution. It integrates with platform-native diagnostic engines such as `xctrace` on Apple platforms and `simpleperf`/`perfetto` on Android.

For details, see [Performance Profiling and Tracing](#7.3).

---

## Observability: Logs, Network, and Screenshot Diff

To simplify failure analysis, the platform captures a wide array of telemetry and artifacts during sessions. This includes real-time log streaming from system daemons (`syslog`, `logcat`), network traffic capture, and automated screenshot diffing leveraging OCR and region-based splitting.

For details, see [Observability: Logs, Network, and Screenshot Diff](#7.4).

### Observability Entity Mapping

```mermaid
graph LR
    subgraph "Observability Concept"
        NET["Network Traffic"]
        VIS["Visual Regression"]
    end

    subgraph "Code Implementation"
        NET_C["replay-e2e.md"]
        VIS_C["export-flow.ts"]
    end

    NET --- NET_C
    VIS --- VIS_C
```
Sources: [website/docs/docs/replay-e2e.md:113-122](), [packages/maestro/src/internal/export-flow.ts:51-99]()

---

### Comparison of Replay Modes

| Feature | .ad (Native) | Maestro YAML |
| :--- | :--- | :--- |
| **Parser** | Native script parser | Maestro YAML Parser |
| **Interactions** | Standard Command Surface | `packages/maestro` Runtime |
| **Variables** | Environment/Shell (`AD_VAR_`) | YAML Env / Context |

Sources: [src/commands/replay/index.ts:31-35](), [packages/maestro/src/internal/export-flow.ts:1-20]()

---

