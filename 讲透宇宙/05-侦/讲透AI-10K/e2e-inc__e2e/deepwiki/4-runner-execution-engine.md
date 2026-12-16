<!-- source: DeepWiki mcp.deepwiki.com · repo e2e-inc/e2e · page 4 Runner & Execution Engine · fetched 2026-11-19 -->

# Runner & Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/reporters.mdx](docs/reference/reporters.mdx)
- [packages/e2e/src/report/list-model.ts](packages/e2e/src/report/list-model.ts)
- [packages/e2e/src/report/list.ts](packages/e2e/src/report/list.ts)
- [packages/e2e/src/report/running-tree.ts](packages/e2e/src/report/running-tree.ts)
- [packages/e2e/src/run/events.ts](packages/e2e/src/run/events.ts)
- [packages/e2e/src/run/runner.ts](packages/e2e/src/run/runner.ts)
- [packages/e2e/src/run/steps.ts](packages/e2e/src/run/steps.ts)
- [packages/e2e/tests/unit/report-list.test.ts](packages/e2e/tests/unit/report-list.test.ts)
- [packages/e2e/tests/unit/step-progress.test.ts](packages/e2e/tests/unit/step-progress.test.ts)

</details>



## Purpose and Scope

The Runner & Execution Engine subsystem is responsible for orchestrating the complete lifecycle of an `e2e` test run [packages/e2e/src/run/runner.ts:1-12](). It bridges static configuration [packages/e2e/src/config/resolve.ts:10-12](), test collection [packages/e2e/src/collect/collect.ts:13-13](), selection/sharding [packages/e2e/src/collect/select.ts:15-24](), concurrent scheduling [packages/e2e/src/run/scheduler.ts:54-54](), step execution recording [packages/e2e/src/run/steps.ts:1-2](), the structured event spine [packages/e2e/src/run/events.ts:1-19](), artifact management [packages/e2e/src/run/artifacts.ts:63-63](), and output reporting [packages/e2e/src/report/list.ts:1-8](). 

As a parent page, this document provides a high-level architectural overview of the orchestration pipeline. For deep technical specifications, refer to the child sections linked below.

```mermaid
graph TD
    Config["discoverConfig() & resolveConfig()"] --> Collect["collect() & select()"]
    Collect --> Plan["Plan Generation"]
    Plan --> Sched["runUnits() (Scheduler)"]
    Sched --> Worker["childProcessSpawner / Worker Protocol"]
    Worker --> Steps["StepRecorder & Event Spine"]
    Steps --> Report["ListReporter / buildReport()"]

    sub5["packages/e2e/src/run/runner.ts"]
    sub6["packages/e2e/src/run/scheduler.ts"]
    sub7["packages/e2e/src/run/events.ts"]
    sub8["packages/e2e/src/report/list.ts"]
```
*Diagram: High-level runner execution pipeline mapping orchestration stages to core source modules.*

Sources: `packages/e2e/src/run/runner.ts:1-57`, `packages/e2e/src/run/scheduler.ts:54-54`, `packages/e2e/src/run/events.ts:1-19`, `packages/e2e/src/report/list.ts:1-8`.

---

## Sub-Topics and Child Navigation

The execution engine is partitioned into five specialized areas. Each topic handles a distinct phase or cross-cutting concern of run orchestration.

### 4.1 Collection, Selection and Scheduling

The runner begins by discovering test files across the workspace and registering test modules (`collect`) [packages/e2e/src/collect/collect.ts:13-13](). Once collected, tests are refined via filtering flags, tags, grep patterns, and sharding parameters (`select`) [packages/e2e/src/collect/select.ts:15-24](). The resulting units of work are handed to the scheduler (`runUnits`), which groups serial tests, manages worker slot bindings, and enforces parallelism constraints across multiple targets.

For details, see [Collection, Selection and Scheduling](#4.1).

Sources: `packages/e2e/src/run/runner.ts:13-24`, `packages/e2e/src/run/scheduler.ts:54-54`.

### 4.2 Sessions, Artifacts and Processes

Managing external dependencies, browser sessions, and mobile device pools requires robust process lifecycle handling. The session and artifact subsystem provisions managed app processes [packages/e2e/src/run/managed-process.ts:74-75](), allocates ports [packages/e2e/src/run/app-ports.ts:51-51](), maintains session envelopes [packages/e2e/src/run/sessions.ts:58-58](), and cleans up execution directories or handles rerun artifact pruning [packages/e2e/src/run/artifacts.ts:63-63]().

For details, see [Sessions, Artifacts and Processes](#4.2).

Sources: `packages/e2e/src/run/runner.ts:51-64`, `packages/e2e/src/run/managed-process.ts:74-75`.

### 4.3 Events, Steps and Reporting

All runtime actions are captured through a unified event stream called the event spine [packages/e2e/src/run/events.ts:1-19](). `StepRecorder` tracks step timelines, metrics, and semantic actions [packages/e2e/src/run/steps.ts:1-2](). These events are consumed concurrently by real-time output formatters like `ListReporter` [packages/e2e/src/report/list.ts:1-8] and live TTY windows [packages/e2e/src/report/running-tree.ts:1-7], as well as persisted document reporters (JSON, JUnit, Markdown).

For details, see [Events, Steps and Reporting](#4.3).

Sources: `packages/e2e/src/run/events.ts:1-19`, `packages/e2e/src/run/steps.ts:1-2`, `packages/e2e/src/report/list.ts:1-8`, `packages/e2e/src/report/running-tree.ts:1-7`.

### 4.4 Secrets, Redaction and Security Model

Security invariants are enforced centrally via static secret ledgers [packages/e2e/src/run/secrecy.ts:62-62] and secret handles. The execution engine automatically redacts sensitive parameter values, authorization tokens, and private data from process outputs, console logs, model prompts, and transcript traces before they hit disk or network transports.

For details, see [Secrets, Redaction and Security Model](#4.4).

Sources: `packages/e2e/src/run/runner.ts:62-67`, `packages/e2e/src/run/secrecy.ts:62-62`.

### 4.5 Test Filters & Decision Models

To optimize developer velocity and CI resource usage, the runner integrates test filter mechanisms and dynamic decision models [packages/e2e/src/run/test-filters.ts:76-76] (such as `--changed-since` git diff evaluation and specialized decision executors). These components dynamically prune unneeded work prior to scheduling.

For details, see [Test Filters & Decision Models](#4.5).

Sources: `packages/e2e/src/run/runner.ts:76-76`, `packages/e2e/src/run/test-filters.ts:76-76`.

---

## Architectural Interaction

```mermaid
graph TB
    subgraph "Orchestration Layer"
        Runner["runner.ts"]
        Scheduler["scheduler.ts"]
    end

    subgraph "State & Security"
        Secrets["secrecy.ts"]
        Sessions["sessions.ts"]
        Artifacts["artifacts.ts"]
    end

    subgraph "Observation & Reporting"
        Steps["steps.ts (StepRecorder)"]
        Events["events.ts (RunEventSink)"]
        ListRep["list.ts (ListReporter)"]
    end

    Runner --> Scheduler
    Runner --> Sessions
    Scheduler --> Steps
    Steps --> Events
    Events --> ListRep
    Runner --> Secrets
    Runner --> Artifacts
```
*Diagram: Interaction between the runner orchestration layer, state/security managers, and reporting infrastructure using module identifiers.*

Sources: `packages/e2e/src/run/runner.ts:1-64`, `packages/e2e/src/run/scheduler.ts:54-54`, `packages/e2e/src/run/events.ts:1-50`, `packages/e2e/src/report/list.ts:1-10`.

---

