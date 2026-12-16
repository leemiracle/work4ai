# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/000-philosophy.md](docs/000-philosophy.md)
- [docs/005-panel.md](docs/005-panel.md)
- [docs/007-architecture.md](docs/007-architecture.md)
- [docs/008-cookbook.md](docs/008-cookbook.md)
- [src/infra/environment.ts](src/infra/environment.ts)
- [tests/environment.spec.ts](tests/environment.spec.ts)
- [tests/fixtures/git.ts](tests/fixtures/git.ts)
- [tests/runtime.spec.ts](tests/runtime.spec.ts)

</details>



`dsh-superagent` is a self-hosted orchestration engine running inside DeepSeek Harness that transforms external events from platforms like Feishu and GitHub into authorized, managed agent work [README.md:1-10](), [docs/007-architecture.md:1-8](). It operates with a minimal human-attention footprint, delegating routine implementation details to coding agents while preserving human oversight for critical authorization decisions and policy gates [docs/000-philosophy.md:1-15]().

### System Composition and Code Mappings

The conceptual architecture maps directly onto the primary application and core engine modules.

```mermaid
flowchart TB
  subgraph NL["Natural_Language_Space"]
    direction TB
    A["Orchestration Engine"] --> B["Source Integration"]
    A --> C["Evaluation and Admission"]
    A --> D["Worker Execution"]
  end
  subgraph CE["Code_Entity_Space"]
    direction TB
    RT["Runtime (src/app/runtime.ts)"] --> EN["Engine (src/core/engine.ts)"]
    EN --> ST["Store (src/app/store.ts)"]
    EN --> SR["SourceRegistry (src/sources/kind.ts)"]
    EN --> EX["DshExecutor (src/executor/dsh.ts)"]
  end
```
Sources: [docs/007-architecture.md:27-46](), [tests/runtime.spec.ts:10-10]()

The runtime host composition root is instantiated via `Runtime` (`src/app/runtime.ts`), which manages locking, state initialization, and service lifetimes, whereas the transactional single-writer domain logic resides entirely within `Engine` (`src/core/engine.ts`) [docs/007-architecture.md:27-46]().

### End-to-End Execution Flow

Events ingested from external channels flow through distinct boundaries from trigger collection to final response delivery.

```mermaid
flowchart LR
  src["Source (src/sources/)"] -->|"Trigger"| engine["Engine (src/core/engine.ts)"]
  engine -->|"Eval"| eval["MasterAssessor"]
  eval -->|"Accept"| ticket["Ticket (src/core/model.ts)"]
  ticket -->|"Assignment"| exec["DshExecutor"]
  exec -->|"Reply / Outbox"| outbox["Outbox (src/app/outbox.ts)"]
```
Sources: [docs/007-architecture.md:44-61](), [docs/001-domain.md:7-19]()

Incoming webhooks or polling events are translated into immutable `Trigger` records, fanned out across subscribed `Thread` structures, evaluated via admission policy gates, and converted into authorized `Ticket` objects that drive worker assignments [docs/001-domain.md:7-38](), [docs/007-architecture.md:54-61]().

---

## 1.1 Getting Started and Setup

For installation instructions, the full `SETUP.md` interactive walkthrough, setup probes (`src/setup.ts`, `src/app/setup.ts`), service scripting (`scripts/dsh-superagent`), and details on required CLIs and accounts, see [Getting Started and Setup](#1.1).

Sources: [README.md:11-18](), [docs/007-architecture.md:37-39]()

---

## 1.2 System Architecture Tour

For a detailed walkthrough of the end-to-end data flow (`source -> trigger -> evaluation -> decision -> ticket -> assignment -> reply`) and module boundaries within the composition root (`Runtime`), see [System Architecture Tour](#1.2).

Sources: [docs/007-architecture.md:1-43](), [docs/001-domain.md:5-20]()

---

# Page: Getting Started and Setup

# Getting Started and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SETUP.md](SETUP.md)
- [docs/006-deployment.md](docs/006-deployment.md)
- [scripts/dsh-superagent](scripts/dsh-superagent)
- [src/app/setup.ts](src/app/setup.ts)
- [src/core/errors.ts](src/core/errors.ts)
- [src/setup.ts](src/setup.ts)
- [tests/service-script.spec.ts](tests/service-script.spec.ts)

</details>



## Purpose and Scope

This page covers the installation, machine configuration, account prerequisites, and startup probes required to run `dsh-superagent`. It details the automated setup verification pipeline implemented in `src/setup.ts` and `src/app/setup.ts`, the structured error handling (`SetupError`), and the Python-based service orchestration script (`scripts/dsh-superagent`) used to manage the isolated DeepSeek Harness profile.

Sources: [docs/006-deployment.md:1-12](), [src/setup.ts:1-39](), [src/app/setup.ts:1-42](), [scripts/dsh-superagent:1-8]()

---

## Prerequisites, Accounts, and CLIs

Running `dsh-superagent` requires specific host runtimes, isolated CLI environments for accounts, and permissions configuration. 

### Host Prerequisites
- **Runtimes & Tools:** Node.js 22.19+ or 24+, `pnpm`, `git` 2.32+, Python 3.8+, `tmux`, and GitHub CLI (`gh`) 2.48+ [docs/006-deployment.md:23-24]().
- **DeepSeek Harness:** A pinned version of `@deepseek-ai/dsh` satisfying `engines.dsh` package requirements [docs/006-deployment.md:76,83]().

### Account Isolation Wrappers
The agent acts through dedicated account identities to avoid mixing operator credentials with agent-authored commits and pull requests [docs/006-deployment.md:7-9]().
- **Agent GitHub Account:** Configured via a wrapper (`gh-agent`) pointing `GH_CONFIG_DIR` to an isolated path (`~/.config/gh-agent`) [docs/006-deployment.md:34-45]().
- **Feishu Bot (Optional):** Configured via an isolated `lark-client` configuration directory (`~/.lark-cli-dsh-superagent`) enforcing strict bot mode (`lark-cli config strict-mode bot --global`) [docs/006-deployment.md:52-63]().

Sources: [docs/006-deployment.md:21-69](), [SETUP.md:16-30]()

---

## Installation and Machine Configuration

The system runs inside a dedicated DeepSeek Harness profile named `superagent` to isolate it from personal developer sessions [docs/006-deployment.md:7-10]().

1. **Package Installation and Plugin Link:** Install the DeepSeek Harness CLI, build the bundle, create the `superagent` profile from the web template, and link the plugin repository [docs/006-deployment.md:75-81]().
2. **Machine Configuration Patching:** Copy `examples/profile.cordis.patch.yml` to `~/.dsh/profiles/superagent/cordis.patch.yml` to configure the state directory (`stateDir`), machine limits (`promptMaxChars`, `admissionContextMaxPages`), and web server ports [docs/006-deployment.md:90-98]().

Sources: [docs/006-deployment.md:71-98]()

---

## Setup Probes and Validation (`src/setup.ts` & `src/app/setup.ts`)

When the runtime starts or settings change, the validation pipeline probes the local environment, verifies GitHub repository accessibility, checks Feishu bot readiness, and writes isolated command shims.

### Setup Errors and Codes
Configuration and probe failures throw `SetupError`, carrying a `SetupCode` mapped to a specific UI place (`deployment`, `github`, or `feishu`) [src/setup.ts:4-22](). The `SETUP_PROBLEMS` registry maps error keys to templated validation messages [src/setup.ts:5-22]().

```typescript
// Example error code mapping structure in src/setup.ts
export const SETUP_PROBLEMS = {
  gitTooOld: ['deployment', 'git does not read the github.com credential configuration...'],
  repositoryUnset: ['github', 'The GitHub Source names no repository.'],
  agentCliSignedOut: ['github', 'The agent GitHub CLI cannot read its account.'],
  feishuBotNotReady: ['feishu', 'The bot identity of app {app} is {status}...'],
} as const;
```
*[src/setup.ts:5-22]*

### Setup Host and Runtime Loop
The `Setup` class orchestrates environment provisioning and validation inside `src/app/setup.ts`:
- **`Setup.run(settings)`**: Probes GitHub/Feishu deployment states, writes command shims via `writeEnvironment()`, applies environment variables via `applyEnvironment()`, and verifies operational state via `verifyEnvironment()` [src/app/setup.ts:45-52, 76-98]().
- **`Setup.checkAccounts()`**: Validates specific source blocks prior to saving updates [src/app/setup.ts:61-66]().

### Diagram: Setup Probe & Resolution Data Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
    SetupHost["SetupHost"] -->|"run(settings)"| SetupRun["Setup.run()"]
    SetupRun --> SetupProbe["Setup.probe()"]
    SetupProbe --> ResolveDep["resolveDeployment()"]
    SetupProbe --> ResolveFeishu["resolveFeishuBot()"]
    ResolveDep --> WriteEnv["writeEnvironment()"]
    ResolveFeishu --> WriteEnv
    WriteEnv --> ApplyEnv["applyEnvironment()"]
    ApplyEnv --> VerifyEnv["verifyEnvironment()"]
    VerifyEnv -->|"Success"| DeploymentReady["Deployment Ready"]
    VerifyEnv -->|"Failure"| ThrowSetupError["SetupError (SetupPlace, SetupCode)"]
    ThrowSetupError --> SetupProblemRecord["SetupProblem record"]
```
Sources: [src/setup.ts:1-39](), [src/app/setup.ts:1-99]()

---

## Service Lifecycle Management Script (`scripts/dsh-superagent`)

The Python service script `scripts/dsh-superagent` manages the daemon lifecycle inside a dedicated `tmux` session (`dsh-superagent`) without interfering with other DSH profiles or operator sessions [scripts/dsh-superagent:1-8, 102-108]().

### Subcommands and Exit Codes
The script returns precise integer exit codes reflecting daemon health:
- `0`: Running normally and healthy (`runtime_up` is true, no component errors or setup blocks) [scripts/dsh-superagent:4-5, 114-119]().
- `1`: Stopped, duplicated instance found, or unreachable [scripts/dsh-superagent:4]().
- `2`: Running, but a background component (e.g., a Source plugin) reports an error (`PART_ERROR`) [scripts/dsh-superagent:5, 98, 119]().
- `3`: Running, but waiting for setup configuration (`SETUP_WAITS`) [scripts/dsh-superagent:6, 99, 116-117]().

### Core Functions
- **`processes(profile)`**: Scans process lists using `ps` to find active service instances matching the target profile [scripts/dsh-superagent:71-79]().
- **`state(url)`**: Queries `/orchestrator/api/state` via HTTP to retrieve component health and setup problem codes [scripts/dsh-superagent:81-96]().
- **`stop(args)`**: Sends `SIGINT` for graceful shutdown, polling until all tracked worker processes exit or time out [scripts/dsh-superagent:132-149]().

### Diagram: Service Lifecycle Script Execution Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
    CLICommand["scripts/dsh-superagent start|stop|status"] --> ProcessesFn["processes(profile)"]
    ProcessesFn -->|"Active PIDs found"| StateFn["state(url)"]
    StateFn --> OutcomeFn["outcome(pids, current)"]
    OutcomeFn -->|"Health OK"| ExitCode0["Exit Code 0"]
    OutcomeFn -->|"Unhealthy / Stopped"| ExitCode1["Exit Code 1"]
    OutcomeFn -->|"Component Error"| ExitCode2["Exit Code 2 (PART_ERROR)"]
    OutcomeFn -->|"Setup Required"| ExitCode3["Exit Code 3 (SETUP_WAITS)"]
```
Sources: [scripts/dsh-superagent:1-149](), [tests/service-script.spec.ts:1-106]()

---

# Page: System Architecture Tour

# System Architecture Tour

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/001-domain.md](docs/001-domain.md)
- [docs/007-architecture.md](docs/007-architecture.md)
- [src/app/effects.ts](src/app/effects.ts)
- [src/app/runtime.ts](src/app/runtime.ts)
- [src/app/settings.ts](src/app/settings.ts)
- [src/core/assignments.ts](src/core/assignments.ts)
- [src/core/engine.ts](src/core/engine.ts)
- [src/core/part.ts](src/core/part.ts)
- [src/infra/environment.ts](src/infra/environment.ts)
- [tests/environment.spec.ts](tests/environment.spec.ts)
- [tests/fixtures/git.ts](tests/fixtures/git.ts)
- [tests/runtime.spec.ts](tests/runtime.spec.ts)

</details>



## Purpose and Scope
This document outlines the end-to-end execution flow of `dsh-superagent`—from external event ingestion through evaluation, decision-making, ticket creation, execution, and outbox delivery—along with an inspection of the composition root (`Runtime`) (`src/app/runtime.ts`) and core module boundaries.

Sources: `docs/007-architecture.md:1-28`, `src/app/runtime.ts:54-58`

---

## 1. End-to-End Execution Flow

The system processes events deterministically across decoupled boundaries. External platforms (Feishu, GitHub) produce raw events, which source plugins translate into immutable `Trigger` objects. The domain engine (`Engine`) (`src/core/engine.ts`) records these triggers, associates them with threads, evaluates conditions against policy schemas, manages tickets and assignments, and queues outgoing replies via the durable outbox (`src/app/outbox.ts`).

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace ["Natural Language & System Domain"]
        Source["External Platform / Source"] -->|Event| TriggerObj["Trigger Ingestion"]
        TriggerObj --> ThreadEval["Thread & Evaluation Lifecycle"]
        ThreadEval --> DecisionType["Decision: Accept / Stop / Ignore"]
        DecisionType --> TicketLifecycle["Ticket & Mandate Binding"]
        TicketLifecycle --> AssignmentExec["Assignment & Worker Execution"]
        AssignmentExec --> ReplyOutbox["Channel Reply Generation"]
    end

    subgraph CodeEntitySpace ["Code Entity Implementation"]
        SourcePlugins["SourceRegistry / feishuKind / githubKind"] -->|receive(trigger)| EngineReceive["Engine.receive() src/core/engine.ts"]
        EngineReceive --> PassesLoop["Passes.ts src/app/passes.ts"]
        PassesLoop --> MasterAssessorEval["MasterAssessor / Evals src/app/assessment.ts"]
        MasterAssessorEval --> TicketPart["Tickets / Evals src/core/"]
        TicketPart --> DshExecutorLaunch["DshExecutor src/executor/dsh.ts"]
        DshExecutorLaunch --> OutboxDelivery["Outbox src/app/outbox.ts"]
    end
```
Sources: `docs/001-domain.md:5-19`, `docs/007-architecture.md:46-69`, `src/app/runtime.ts:60-72`

---

## 2. Composition Root: `Runtime` and Module Boundaries

The `Runtime` class (`src/app/runtime.ts`) serves as the application composition root. It contains no domain logic; instead, it coordinates service initialization, state directory locking, SQLite database lifecycle management, and hook registration for the DeepSeek Harness environment.

```mermaid
flowchart TB
    subgraph CompositionRoot ["Composition Root src/app/runtime.ts"]
        RuntimeSvc["Runtime class"] --> StoreInit["Store src/app/store.ts"]
        RuntimeSvc --> SetupInit["Setup src/app/setup.ts"]
        RuntimeSvc --> EffectsQueue["Effects src/app/effects.ts"]
        RuntimeSvc --> SourceReg["SourceRegistry src/sources/registry.ts"]
        RuntimeSvc --> EngineCore["Engine src/core/engine.ts"]
        RuntimeSvc --> PassManager["Passes src/app/passes.ts"]
        RuntimeSvc --> OutboxPort["Outbox src/app/outbox.ts"]
        RuntimeSvc --> ExecutorTier["DshExecutor src/executor/dsh.ts"]
    end

    subgraph Boundaries ["Core & Infrastructure Modules"]
        EngineCore --> RepositoriesStore["Repositories / SQLite Store"]
        EffectsQueue --> DurableDb["effect table"]
        ExecutorTier --> WorkerShims["writeEnvironment src/infra/environment.ts"]
    end
```
Sources: `docs/007-architecture.md:27-43`, `src/app/runtime.ts:54-80`, `src/app/effects.ts:46-60`

---

## 3. Component Interactions and Lifecycle Phases

### Startup and Initialization
1. **Locking**: `Runtime` acquires an exclusive advisory lock on the state directory via `lockSync` to prevent concurrent writes or migrations [src/app/runtime.ts:90-94]().
2. **Persistence**: Opens the SQLite database via `Store` (`src/app/store.ts`), verifying schema versions [tests/runtime.spec.ts:17]().
3. **Setup and Probes**: `Setup` (`src/app/setup.ts`) probes worker CLI environments (`gh`, `lark-cli`), writes command shims, and applies isolation configurations [docs/007-architecture.md:39]().
4. **Daemon Loops**: Starts background worker loops, including `Passes` (`src/app/passes.ts`) which periodically evaluates due effects and triggers [docs/007-architecture.md:40]().

Sources: `docs/007-architecture.md:29-35`, `src/app/runtime.ts:87-118`

### Shutdown Sequence
1. Cancels active turns and aborts ongoing asynchronous cycles via an internal `AbortController` [src/app/runtime.ts:78]().
2. Awaits termination of running passes, effect handlers, and worker agent sessions [docs/007-architecture.md:35]().
3. Restores process environment overrides, closes the SQLite database connection, and releases the state directory lock [docs/007-architecture.md:35]().

Sources: `docs/007-architecture.md:29-35`, `src/app/runtime.ts:78-82`

---
Sources: `docs/007-architecture.md:1-69`, `src/app/runtime.ts:1-255`, `src/app/effects.ts:1-114`, `docs/001-domain.md:1-56`

---

# Page: Core Domain Engine

# Core Domain Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/assignments.ts](src/core/assignments.ts)
- [src/core/engine.ts](src/core/engine.ts)
- [src/core/index.ts](src/core/index.ts)
- [src/core/part.ts](src/core/part.ts)
- [src/core/ports.ts](src/core/ports.ts)

</details>



The `src/core` package serves as the single-writer transactional heart of the `dsh-superagent` orchestration engine. It coordinates external platform events (from Feishu and GitHub), manages agent lifecycles, evaluates incoming triggers against system policies, and orchestrates worker sessions inside synchronous repository transactions while queuing side effects through abstract ports.

Sources: [src/core/engine.ts:1-24](), [src/core/index.ts:1-10]()

---

### 2.1 Domain Model and State

The core domain model defines the fundamental data structures and state machines that drive the orchestration engine. Specified primarily in `src/core/model.ts`, these types include `Trigger`, `Thread`, `Decision`, `Mandate`, `Ticket`, and `Assignment`. Stage classification logic (`src/core/stage.ts`) categorizes tickets into active, waiting, or completed stages, while deterministic ID generation (`src/core/ids.ts`) and structured error handling (`src/core/errors.ts`) ensure consistency across transactional boundaries.

For details, see [Domain Model and State](#2.1).

Sources: [src/core/model.ts:1-30](), [src/core/stage.ts:1-11](), [src/core/ids.ts:1-5]()

---

### 2.2 Intake and Evaluation

External events enter the system via the `Intake` engine part (`src/core/intake.ts`), which handles trigger deduplication, thread fan-out, and initial subscription routing. The `Evals` subsystem manages the evaluation lifecycle, incorporating debounce windows, timeouts, requeues, and admission gates. The central `Engine` class coordinates these flows through atomic repository transactions.

Title: Intake and Evaluation Flow
```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_TRIGGER["External Event / Trigger"] --> NL_INTAKE["Intake Fan-out"]
    NL_INTAKE --> NL_EVAL["Evaluation & Assessment"]
  end
  subgraph "Code Entity Space"
    CE_TRIGGER["Trigger in src/core/model.ts"] --> CE_INTAKE["Intake.receive() in src/core/intake.ts"]
    CE_INTAKE --> CE_EVAL["Evals.start() in src/core/evals.ts"]
    CE_EVAL --> CE_ENGINE["Engine.evaluateDue() in src/core/engine.ts"]
  end
  NL_TRIGGER -.-> CE_TRIGGER
  NL_INTAKE -.-> CE_INTAKE
  NL_EVAL -.-> CE_EVAL
```
Sources: [src/core/engine.ts:30-37](), [src/core/part.ts:24-63]()

For details, see [Intake and Evaluation](#2.2).

---

### 2.3 Tickets and Assignments

Tickets represent durable units of agent work governed by a `Mandate`. The `Tickets` engine part (`src/core/tickets.ts`) manages ticket creation, thread binding, attachments, stops, retries, and wakes. Concurrently, the `Assignments` component (`src/core/assignments.ts`) tracks the runtime execution state reported by workers, managing worker reports, human questions, and recovery protocols following host interruptions.

Title: Ticket and Assignment Architecture
```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_TICKET["Agent Ticket Creation"] --> NL_ASSIGN["Worker Assignment & Run"]
    NL_ASSIGN --> NL_REPORT["Worker Status Report"]
  end
  subgraph "Code Entity Space"
    CE_TICKET["Tickets in src/core/tickets.ts"] --> CE_ASSIGN["Assignments in src/core/assignments.ts"]
    CE_ASSIGN --> CE_REPORT["Assignments.report() in src/core/assignments.ts"]
    CE_REPORT --> CE_EXECOUT["ExecutorPort in src/core/ports.ts"]
  end
  NL_TICKET -.-> CE_TICKET
  NL_ASSIGN -.-> CE_ASSIGN
  NL_REPORT -.-> CE_REPORT
```
Sources: [src/core/tickets.ts:1-30](), [src/core/assignments.ts:24-43](), [src/core/ports.ts:1-20]()

For details, see [Tickets and Assignments](#2.3).

---

### 2.4 Replies and Outbox

Communication back to external messaging channels and users is coordinated by the `Replies` engine part (`src/core/replies.ts`). The core generates reply requests based on ticket outcomes, user questions, or execution decisions, ensuring that delivery receipts, delivery failures, and outbox synchronization are reliably maintained across agent actions.

For details, see [Replies and Outbox](#2.4).

Sources: [src/core/replies.ts:1-25](), [src/core/engine.ts:26-34]()

---

### 2.5 Authorization, Policy, and Admission

Authorization and admission control within the core are driven by `Mandates`, mandate bases, and policy schemas defined across `src/policy.ts` and domain ports. The engine evaluates incoming triggers and candidate actions against these policies to determine admission tables, apply safety rules, and govern autonomous agent behavior.

For details, see [Authorization, Policy, and Admission](#2.5).

Sources: [src/core/engine.ts:75-85](), [src/core/part.ts:5-18]()

---

# Page: Domain Model and State

# Domain Model and State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/evals.ts](src/core/evals.ts)
- [src/core/ids.ts](src/core/ids.ts)
- [src/core/model.ts](src/core/model.ts)
- [src/core/reasons.ts](src/core/reasons.ts)
- [src/core/stage.ts](src/core/stage.ts)
- [tests/stage.spec.ts](tests/stage.spec.ts)

</details>



## Purpose and Scope
This page details the core domain model, state definitions, identifiers, stage classification rules, reasons, and error structures defined in `src/core/model.ts`, `src/core/stage.ts`, `src/core/reasons.ts`, `src/core/ids.ts`, and `src/core/evals.ts`. The domain engine operates independently of specific source adapters, policy executors, or persistence backends, establishing a transactional state model for proactive agent operations.

---

## Core Domain Entities and Types

The core domain model represents actors, threads, communication channels, triggers, dispositions, and mandate bases as immutable or state-managed TypeScript interfaces.

### Identifiers and References
- `ActorRef`: Identifies an actor within a source's vocabulary (`source`, `id`) [src/core/model.ts:5]().
- `ThreadRef`: Identifies a conversation thread where rules derive the identifier from native source events (`source`, `id`) [src/core/model.ts:7]().
- `ChannelRef`: Specifies a write-only address on a thread (`source`, `thread`, `address`) [src/core/model.ts:9]().
- `threadKey`: Computes a stable key string across the domain from a `ThreadRef` (`source:id`) [src/core/model.ts:11-12]().
- `isoTime`: Normalizes timestamps to `Date#toISOString` form for lexicographical comparison in memory and SQL [src/core/model.ts:17-20]().

### Triggers and Dispositions
- `Trigger`: Represents an immutable event produced by a source, containing untrusted external text and metadata, timestamps, human classification, and addressability flags [src/core/model.ts:23-39]().
- `TriggerDisposition`: Tracks where a trigger routed after intake, recording rejections, eval/decision IDs, fan-out subscription lists, context lists, re-queues, hand-backs, and acknowledgements [src/core/model.ts:42-61]().
- `followupOwners`: Determines which ticket workers decide a human follow-up message based on stored ticket, thread, and trigger disposition state [src/core/model.ts:75-88]().
- `settled`: Evaluates whether a `Decision` successfully settled a person's message request (excluding stops, unavailables, or routing markers) [src/core/model.ts:93-94]().

```mermaid
graph TD
    Trigger["Trigger (src/core/model.ts)"] --> ThreadRef["ThreadRef (src/core/model.ts)"]
    Trigger --> ActorRef["ActorRef (src/core/model.ts)"]
    Trigger --> ChannelRef["ChannelRef (src/core/model.ts)"]
    Trigger --> TriggerDisposition["TriggerDisposition (src/core/model.ts)"]
    TriggerDisposition --> followupOwners["followupOwners (src/core/model.ts)"]
```
Sources: `[src/core/model.ts:5-61](), [src/core/model.ts:75-88]()`

### Mandate Basis and Admission
- `MandateBasis`: Describes how an intake gate admitted a trigger, recording origin source, receiving scope, admission row, allowed sender, and acceptance mode (`addressed`, `followup`, `admission`, `listed`) [src/core/model.ts:116-119]().
- `AcceptMode`: Defines proactive candidate assessment policies (`off`, `observe`, `auto`) [src/core/model.ts:103]().

Sources: `[src/core/model.ts:103-119]()`

---

## Content-Derived Identifiers

Content-derived identifiers are computed using SHA-256 hashes truncated to 32 hexadecimal characters. The `key` utility function guarantees that identical inputs consistently produce the same entity identifier [src/core/ids.ts:1-5]().

```mermaid
graph TD
    Inputs["Raw Input Strings"] --> key["key() (src/core/ids.ts)"]
    key --> SHA256["crypto.createHash('sha256')"]
    SHA256 --> Hex["Digest Hex & Slice 32"]
    Hex --> StableId["Stable Domain Identifier"]
```
Sources: `[src/core/ids.ts:1-5]()`

---

## Ticket Stage Classification and Retry Logic

Ticket lifecycle progression and execution stage categorization are implemented in `src/core/stage.ts`, following priority rules aligned with domain specification `docs/003`.

- `TicketStage`: Classifies open or ended tickets into distinct operational stages: waiting on a person (`person` with actions `delivery`, `answer`, `review`, `blocked`, `failed`), actively executing or queued (`working`), idle between turns (`idle`), or finished (`ended`) [src/core/stage.ts:4-6]().
- `ticketStage`: Evaluates ticket attributes in order (ended state, undelivered payloads, attention flags, assignment report states, and human follow-ups) to return the current `TicketStage` [src/core/stage.ts:9-21]().
- `canRetry`: Determines whether an open ticket is eligible for retry when stalled on failed/blocked reports or encountering input delivery errors [src/core/stage.ts:24-26]().

```mermaid
graph TD
    Ticket["Ticket (src/core/model.ts)"] --> ticketStage["ticketStage (src/core/stage.ts)"]
    ticketStage --> CheckEnded["ticket.ended?"]
    CheckEnded -->|Yes| StageEnded["stage: ended"]
    CheckEnded -->|No| CheckDelivery["ticket.delivery?"]
    CheckDelivery -->|Yes| StageDelivery["stage: person, action: delivery"]
    CheckDelivery -->|No| CheckAttention["ticket.attention?"]
    CheckAttention -->|Yes| StageAnswer["stage: person, action: answer"]
    CheckAttention -->|No| CheckReport["latestAssignment report state"]
    CheckReport -->|ready| StageReview["stage: person, action: review"]
    CheckReport -->|blocked/failed + human follow-up| StageBlocked["stage: person, action: blocked/failed"]
    CheckReport -->|pending or none| StageQueued["stage: working, action: queued"]
    CheckReport -->|waiting or assignment ended| StageIdle["stage: idle"]
    CheckReport -->|running or progress| StageWorking["stage: working"]
    canRetry["canRetry (src/core/stage.ts)"] --> Ticket
```
Sources: `[src/core/stage.ts:1-26]()`

---

## Reasons and User Errors

The engine manages diagnostic feedback, user-facing error reporting, and system reasons using structured types and translation templates.

### Reasons (`src/core/reasons.ts`)
- `REASONS`: A dictionary mapping literal reason codes to descriptive English message templates [src/core/reasons.ts:5-26]().
- `Reason`: Interface encapsulating a `code`, template interpolation `values`, and an optional `triggerId` [src/core/reasons.ts:29]().
- `reasonText`: Formats reasons into readable English strings for agent consumption [src/core/reasons.ts:32-38]().

Sources: `[src/core/reasons.ts:5-38]()`

---

# Page: Intake and Evaluation

# Intake and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/admission.md](prompts/admission.md)
- [src/app/assessment.ts](src/app/assessment.ts)
- [src/core/evals.ts](src/core/evals.ts)
- [src/core/intake.ts](src/core/intake.ts)
- [src/core/model.ts](src/core/model.ts)
- [src/core/stage.ts](src/core/stage.ts)
- [tests/assessment.spec.ts](tests/assessment.spec.ts)
- [tests/followups.spec.ts](tests/followups.spec.ts)
- [tests/stage.spec.ts](tests/stage.spec.ts)

</details>



## Purpose and Scope
This page documents the intake and evaluation subsystem (`src/core/intake.ts` and `src/core/evals.ts`), which acts as the core gateway for external events (`Trigger` models). It covers trigger normalization, scope filtering, thread correlation, subscription fan-out, follow-up ownership logic, evaluation (`Eval`) lifecycles, timeout handling, debouncing, requeues, and admission gating decisions.

Sources: `src/core/intake.ts:1-63` [src/core/intake.ts:1-63](), `src/core/evals.ts:1-115` [src/core/evals.ts:1-115]()

---

## 1. Trigger Ingestion and Scope Filtering

When an external event arrives from a source adapter, the engine delegates ingestion to the `Intake` class via `Intake.receive()` [src/core/intake.ts:16-19](). 

### Processing Steps
1. **Timestamp Normalization:** Timestamps are normalized using `isoTime()` to guarantee canonical ISO-8601 strings that sort correctly in memory and SQL storage [src/core/intake.ts:21]().
2. **Duplication Check:** Triggers are checked against existing repository records; duplicates return `'duplicate'` [src/core/intake.ts:23]().
3. **Scope Filtering:** The trigger is passed through `this.options.scope.scope(trigger)` to check source scope parameters [src/core/intake.ts:25](). If `listened` is false, the trigger is stored with a filtered disposition and ingestion halts [src/core/intake.ts:26-29]().

Title: Natural Language Space to Code Entity Space: Trigger Intake Gateway
```mermaid
graph TD
    ExternalEvent[""External Event Gateway""] -->|calls| IntakeReceive[""Intake.receive(received: Trigger)""]
    IntakeReceive -->|normalizes via| IsoTime[""isoTime(received.at)""]
    IsoTime --> DuplicateCheck[""repo.triggers.get(trigger.id)""]
    DuplicateCheck -->|Exists| ReturnDup[""Return 'duplicate'""]
    DuplicateCheck -->|New| ScopeFilter[""options.scope.scope(trigger)""]
    ScopeFilter --> FilteredCheck{""filter.listened?"}
    FilteredCheck -->|No| SaveFiltered[""repo.triggers.saveDisposition() & Return 'filtered'""]
    FilteredCheck -->|Yes| SaveTrigger[""repo.triggers.save(trigger)""]
```
Sources: `src/core/intake.ts:16-30` [src/core/intake.ts:16-30]()

---

## 2. Subscription Fan-Out and Thread Correlation

Once a trigger passes scope validation, `Intake` correlates it across all listed threads and fans it out to subscribed tickets [src/core/intake.ts:31-55]().

### Fan-Out Mechanics
* **Thread Updates:** For each `ThreadRef` in the trigger, the thread's `lastAt` timestamp is updated and cross-correlated with other thread keys [src/core/intake.ts:34-37]().
* **Subscription Lookups:** The engine evaluates `thread.subscriptions` to find active tickets [src/core/intake.ts:38]().
* **Resume Evaluation:** Human messages on non-context threads can resume ended tickets (unless ended explicitly by a human) [src/core/intake.ts:43]().
* **Input Injection:** Valid targets receive the trigger via `Tickets.addInput()`, creating an input record with metadata flags (`human`, `context`) [src/core/intake.ts:49-52]().

Title: Natural Language Space to Code Entity Space: Fan-Out & Correlation Engine
```mermaid
graph TD
    CodeSpace[""Subscription Fan-out Architecture""] --> IntakeClass[""Intake (src/core/intake.ts)""]
    IntakeClass -->|Reads Thread| ThreadLookup[""thread(ref) / threadKey()""]
    IntakeClass -->|Iterates Subscriptions| Subscriptions[""thread.subscriptions""]
    Subscriptions -->|Validates Ticket| LiveOrResume[""liveTicket(ticket) or Resumption Rules""]
    LiveOrResume -->|Adds Input| TicketsAddInput[""Tickets.addInput()""]
    TicketsAddInput -->|Wakes Worker| TicketsWake[""Tickets.wake(ticketId)""]
```
Sources: `src/core/intake.ts:31-60` [src/core/intake.ts:31-60]()

---

## 3. Follow-Up Ownership and Routing

When a human replies on an existing thread, `followupOwners()` determines whether an active ticket worker owns the follow-up message directly without routing it through an `Eval` [src/core/model.ts:75-88]().

### Ownership Rules (`followupOwners`)
* **Human-Only:** Non-human triggers (bots, CI) never have follow-up owners and always go to evaluation [src/core/model.ts:76]().
* **Disposition Checks:** If a trigger was explicitly requeued (`disposition.requeued`), it bypasses ticket ownership [src/core/model.ts:78]().
* **Exclusions:** Triggers handed back by a worker or associated with an active thread evaluation are excluded [src/core/model.ts:80-82]().
* **Ticket State:** Reached tickets must be either live (`liveTicket`) or recently ended by a non-human source with an undelivered trigger input waiting to resume [src/core/model.ts:83-87]().

Sources: `src/core/model.ts:75-88` [src/core/model.ts:75-88](), `tests/followups.spec.ts:1-34` [tests/followups.spec.ts:1-34]()

---

## 4. Evaluation Lifecycle, Debounce, and Timeouts

When a trigger does not belong to an active ticket owner, `Intake` queues it for thread-level evaluation via `queueForEval()` [src/core/intake.ts:58](). The `Evals` class manages this lifecycle [src/core/evals.ts:27-115]().

### Evals Lifecycle States and Functions
* **`start()`:** Batches queued triggers on a thread, evaluates gating policies (`policy.gate()`), selects the strongest trigger basis, and initializes an `Evaluating` state object with a deadline [src/core/evals.ts:71-113]().
* **`delivered()`:** Marks an evaluation as delivered to the assessor session, resetting the deadline countdown using `policy.evalTimeoutMs` [src/core/evals.ts:48-55]().
* **`due()`:** Periodically checks deadlines. Handles processing pauses (`policy.paused`) by shifting deadlines forward by the paused duration [src/core/evals.ts:35-46]().

Title: Evaluation Lifecycle State Flow
```mermaid
graph TD
    EvalStart[""Evals.start()""] -->|Batch Pending Triggers| GateCheck[""policy.gate()""]
    GateCheck -->|Admissible| SetEvaluating[""Thread.evaluating initialized""]
    SetEvaluating -->|Assessor Receives| EvalDelivered[""Evals.delivered()""]
    EvalDelivered -->|Timeout Countdown Active| EvalDue[""Evals.due()""]
    EvalDue -->|Deadline Reached| EvalExpire[""Evals.expire()""]
```
Sources: `src/core/evals.ts:27-113` [src/core/evals.ts:27-113]()

---

## 5. Requeues and Expiry Mechanics

If an evaluation times out before the assessor responds, `Evals.expire()` handles retry attempts [src/core/evals.ts:60-69]().

### Expiry and Requeue Logic
* **Retry Counter:** Each expiration increments `thread.expired` [src/core/evals.ts:61]().
* **Threshold (`REQUEUES = 2`):** If expired more than twice (`REQUEUES`), the evaluation is finalized with an `unavailable` decision and a timeout code [src/core/evals.ts:62]().
* **Requeue Flow:** Otherwise, evaluating triggers are moved back into `thread.pending` for a fresh evaluation pass, and the assessor session is released [src/core/evals.ts:63-68]().

Sources: `src/core/evals.ts:18-69` [src/core/evals.ts:18-69]()

---

## 6. Admission Decisions and Gates

Gates assess whether triggers are admissible based on sender reputation, addressing mode, and policy configuration.

### Mandate Basis and Admission Categories
* **`MandateBasis` Types:** Records how a trigger was admitted (`addressed`, `followup`, `admission`, `listed`) [src/core/model.ts:116-119]().
* **Acceptance Modes (`AcceptMode`):** Governs proactive candidates (`auto`, `observe`, `would_accept`, `off`) [src/core/model.ts:100-103]().
* **Settlement:** `settled()` verifies whether a decision resolved a person's request or whether it requires further routing [src/core/model.ts:93-94]().

Sources: `src/core/model.ts:93-119` [src/core/model.ts:93-119](), `src/core/evals.ts:95-101` [src/core/evals.ts:95-101]()

---

# Page: Tickets and Assignments

# Tickets and Assignments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/assignments.ts](src/core/assignments.ts)
- [src/core/engine.ts](src/core/engine.ts)
- [src/core/part.ts](src/core/part.ts)
- [src/core/tickets.ts](src/core/tickets.ts)
- [tests/core-engine.spec.ts](tests/core-engine.spec.ts)

</details>



## Purpose and Scope

This page documents the core domain engine mechanics governing tickets and assignments within `dsh-superagent`. It details the ticket lifecycle—including creation from accepted evaluations, binding to discussion threads, attaching incoming triggers, waking paused or ended instances, and handling stops, retries, notes, and follows. Furthermore, it covers assignment states, input delivery tracking, host restart recovery, and worker status reporting (`WorkerReport`).

Sources: `src/core/tickets.ts:1-111` [src/core/tickets.ts:1-111](), `src/core/assignments.ts:1-116` [src/core/assignments.ts:1-116](), `src/core/engine.ts:1-118` [src/core/engine.ts:1-118]()

---

## 1. Ticket Lifecycle: Creation, Binding, Attaching, and Waking

Tickets represent units of authorized agent work instantiated from accepted evaluation outcomes. The `Tickets` class [src/core/tickets.ts:29-29]() coordinates these operations within transactional boundaries managed by the `Engine` [src/core/engine.ts:24-38]().

### Creation and Initialization
When an evaluation results in an `accept` outcome, `Tickets.create()` is invoked [src/core/tickets.ts:37-56](). It sets up the initial `Ticket` aggregate with a mandate, associated channels, subscriptions to trigger threads, and the first worker assignment before queueing execution via `EngineOptions.executor.start()` [src/core/tickets.ts:50-54]().

### Thread Binding and Follows
Open tickets can bind to additional threads using `Tickets.bind()` [src/core/tickets.ts:61-72](). Re-binding an existing thread reopens it if it was previously closed. Conversely, when a monitored thread closes, `Tickets.threadClosed()` evaluates whether the ticket's work is complete via `Tickets.followsDone()` [src/core/tickets.ts:77-101]().

### Trigger Attachment
Triggers arriving while a ticket is active can be attached via `Engine.attach()` [src/core/engine.ts:109-118]() and validated through `Tickets.attachable()` [src/core/tickets.ts:106-111](). Attached triggers are injected as worker inputs, and the ticket is woken if it was previously settled or ended.

Diagram: Ticket Creation to Code Entity Mapping
```mermaid
graph TD
    "AcceptedEvaluation" -->|Triggers| Tickets_create["Tickets.create(id, decisionId, mandate, evaluation, outcome, at)\nsrc/core/tickets.ts"]
    Tickets_create -->|Instantiates| TicketAggregate["Ticket Aggregate\nsrc/core/model.ts"]
    TicketAggregate -->|Delegates Launch| Executor_start["Executor.start(ticket, assignment)\nsrc/core/engine.ts"]
    TriggerArrival -->|Invokes| Engine_attach["Engine.attach(ticketId, triggerId, note)\nsrc/core/engine.ts"]
    Engine_attach -->|Validates| Tickets_attachable["Tickets.attachable(ticketId, triggerId)\nsrc/core/tickets.ts"]
    Engine_attach -->|Wakes Ticket| Tickets_wake["Tickets.wake(ticketId)\nsrc/core/tickets.ts"]
```
Sources: `src/core/tickets.ts:37-111` [src/core/tickets.ts:37-111](), `src/core/engine.ts:109-118` [src/core/engine.ts:109-118]()

---

## 2. Ticket Operations: Stopping, Retrying, Notes, and Follows

Tickets support administrative and operational controls throughout their execution span:

- **Stopping:** A ticket can be explicitly stopped by human intervention, which withdraws its mandate and terminates active assignments.
- **Retrying and Restarting:** Failed or interrupted tickets can be retried or restarted when policy conditions and stage classifications permit (`canRetry`) [src/core/stage.ts:1-10]().
- **Thread Closing Reconciliation:** The method `Tickets.threadClosed()` checks whether all owned or followed threads have concluded, ending the ticket automatically when `followsDone()` resolves [src/core/tickets.ts:77-101]().

Sources: `src/core/tickets.ts:77-101` [src/core/tickets.ts:77-101](), `src/core/engine.ts:109-118` [src/core/engine.ts:109-118]()

---

## 3. Assignment States, Delivery, and Reports

Assignments track the execution of a ticket by a worker session. Managed by the `Assignments` class [src/core/assignments.ts:30-30](), they handle runtime events, input queuing, and status reporting.

### Assignment Lifecycle Methods
- `Assignments.started()`: Marks an assignment as `running`, records `startedAt`, and flushes pending undelivered inputs [src/core/assignments.ts:34-43]().
- `Assignments.delivered()`: Records input delivery to the worker assignment [src/core/assignments.ts:48-58]().
- `Assignments.read()`: Tracks when the worker session ingests delivered inputs into a step [src/core/assignments.ts:59-65]().
- `Assignments.interrupted()`: Handles host restart interruptions by issuing recovery notes or flushing waiting inputs [src/core/assignments.ts:83-92]().
- `Assignments.report()`: Processes worker status reports containing state updates, questions for humans, and answers [src/core/assignments.ts:99-116]().

### Worker Report Schema (`WorkerReport`)
Workers report status updates conforming to the `WorkerReport` interface:

| Field | Type | Description |
| :--- | :--- | :--- |
| `state` | `ReportState` | Current execution state (e.g., `running`, `ready`, `waiting`, `blocked`, `failed`) [src/core/model.ts:1-50](). |
| `summary` | `string` | Textual description of progress or current roadblock. |
| `question` | `string \| null \| undefined` | Open question directed to a human participant. |
| `askedBy` | `string \| undefined` | Trigger ID associated with the person's request prompting the question. |
| `answers` | `string \| undefined` | ID of the person's question being answered by the worker. |

Diagram: Assignment Reporting and Recovery Code Mapping
```mermaid
graph TD
    "WorkerProcess" -->|Submits Report| Assignments_report["Assignments.report(ticketId, report)\nsrc/core/assignments.ts"]
    Assignments_report -->|Validates Asker| PersonValidation["person(report.askedBy, channel)\nsrc/core/assignments.ts"]
    Assignments_report -->|Updates Assignment| RunningAssignment["runningAssignment(ticket)\nsrc/core/model.ts"]
    HostRestartEvent -->|Triggers| Assignments_interrupted["Assignments.interrupted(ticketId, assignmentId)\nsrc/core/assignments.ts"]
    Assignments_interrupted -->|Evaluates Settlement| Tickets_restart["Tickets.restart(ticket, running, reason, note)\nsrc/core/tickets.ts"]
```
Sources: `src/core/assignments.ts:11-116` [src/core/assignments.ts:11-116](), `src/core/tickets.ts:77-101` [src/core/tickets.ts:77-101]()

---

# Page: Replies and Outbox

# Replies and Outbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/delivery.ts](src/app/delivery.ts)
- [src/app/outbox.ts](src/app/outbox.ts)
- [src/core/replies.ts](src/core/replies.ts)
- [src/infra/health.ts](src/infra/health.ts)
- [tests/delivery.spec.ts](tests/delivery.spec.ts)
- [tests/health.spec.ts](tests/health.spec.ts)
- [tests/outbox.spec.ts](tests/outbox.spec.ts)

</details>



This page documents the reply generation logic in the core domain engine (`src/core/replies.ts`) and reliable outbound message delivery handled by the application layer's Outbox (`src/app/outbox.ts`). It details how the engine constructs replies based on strict rule enforcement, how outbound messages are tracked via persistent receipts, how delivery failures interact with retry intervals, and how runtime health monitors message dispatch.

---

## 1. Core Reply Generation (`src/core/replies.ts`)

The core engine generates messages destined for external channels through the `Replies` class, which extends `EnginePart` [src/core/replies.ts:7-26]. The requests are encapsulated in the `ReplyRequest` union type, which supports four primary purposes: `acknowledgement`, `answer`, `result`, and `attention` [src/core/replies.ts:14-18].

### Reply Request Types and Validation
- **`acknowledgement`**: Issued when an executor acknowledges a human's request. It checks whether the ticket is live (`liveTicket`) and whether the trigger belongs to a human in a valid channel [src/core/replies.ts:48-58].
- **`answer`**: Responds to a user's question, validating that the ticket has recorded the trigger in its `answers` list [src/core/replies.ts:64-82].
- **`result`**: Returns a ticket's outcome (`merged`, `completed`, `dropped`) or a ready report status [src/core/replies.ts:69-74].
- **`attention`**: Sends a ticket's current open question back to the conversation [src/core/replies.ts:75-77].

```mermaid
graph TD
  A["ReplyRequest"] --> B["acknowledge"]
  A --> C["answer"]
  A --> D["result"]
  A --> E["attention"]
  B --> F["EnginePart:require"]
  C --> G["repo.triggers.get"]
  D --> H["ticketOutcome"]
  E --> I["ticket.attention"]
  F --> J["OutboxPort:send"]
  G --> J
  H --> J
  I --> J
```
*Diagram 1: Core reply routing from `Replies.reply()` to the `OutboxPort`.*

Sources: [src/core/replies.ts:14-95]()

---

## 2. Outbox Delivery and Persistence (`src/app/outbox.ts`)

The application layer implements the core `Outbox` port via the `Outbox` class [src/app/outbox.ts:22-25]. It coordinates reliable delivery using persistent store receipts and an effects queue.

### Key Operations in `Outbox`
- **`send(message)`**: Validates message lengths (e.g., Feishu IM text checks via `checkedImText`), writes a persistent receipt atomically, and enqueues an asynchronous `reply` effect [src/app/outbox.ts:26-32].
- **`deliver(id)`**: Executed via the effects queue with automatic retry policies `[5000, 300_000]` [src/app/outbox.ts:24]. It verifies source enabled status, respects ticket ordering buffers (`FAILURES_BEFORE_ERROR`), checks channel permissions, and invokes `sources.send()` [src/app/outbox.ts:39-51].

```mermaid
graph TD
  O["Outbox:send"] --> S["Store:atomic"]
  S --> R["Store.receipts.add"]
  S --> E["Effects:enqueue"]
  E --> D["Outbox:deliver"]
  D --> V["Sources.instance"]
  D --> B["Store.receipts.behind"]
  D --> P["Sources.send"]
  P --> C["Store.receipts.settle"]
```
*Diagram 2: Outbox send, buffering, and delivery lifecycle.*

Sources: [src/app/outbox.ts:22-52](), [tests/outbox.spec.ts:1-42]()

---

## 3. Delivery Receipts and Status Transitions

Receipts track the lifecycle of outbound messages within the database store. The status of a receipt can be queried via `Outbox.status(id)` [src/app/outbox.ts:33].

| Receipt Status | Description |
| :--- | :--- |
| `pending` | The message is queued or waiting for retry / unpaused state. |
| `sent` | Successfully transmitted to the target channel via `SourceRegistry`. |
| `channelIgnored` | The target channel is disallowed by configuration or policy. |
| `channelGone` | The target conversation or resource is permanently unreachable (e.g., deleted issue or recalled message). |

When messages become obsolete (such as a replacement question replacing an older one), `Outbox.withdraw(id)` cancels the pending delivery effect and updates receipt states [src/app/outbox.ts:34-37].

Sources: [src/app/outbox.ts:33-51](), [tests/outbox.spec.ts:17-42]()

---

## 4. Delivery Failures and Runtime Health

The runtime monitors delivery health across components like `relay`, `reply`, and `notice`. If an effect fails repeatedly (e.g., throwing errors due to busy sessions or API timeouts), health checks transition from ready to error states [tests/health.spec.ts:18-49].

- **Retry Throttling**: Effects use backoff intervals defined in the effects engine [src/app/outbox.ts:24].
- **Health Probing**: The runtime health object reflects component failure counts and details [tests/health.spec.ts:23-40]. When subsequent deliveries succeed, health statuses automatically recover to `ready` [tests/health.spec.ts:27,43].

Sources: [tests/health.spec.ts:1-62]()

---

# Page: Authorization, Policy, and Admission

# Authorization, Policy, and Admission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/002-authorization.md](docs/002-authorization.md)
- [prompts/admission.md](prompts/admission.md)
- [src/app/assessment.ts](src/app/assessment.ts)
- [src/policy.ts](src/policy.ts)
- [src/sources/admission-context.ts](src/sources/admission-context.ts)
- [tests/admission-context.spec.ts](tests/admission-context.spec.ts)
- [tests/assessment.spec.ts](tests/assessment.spec.ts)
- [tests/policy.spec.ts](tests/policy.spec.ts)

</details>



This page documents the authorization engine, policy definitions, admission matrices, mandate basis handling, and evaluation protocols implemented in `src/policy.ts`, `src/admission.ts`, `prompts/admission.md`, and `src/app/assessment.ts` [src/policy.ts:1-4](), [src/admission.ts:1-7](), [prompts/admission.md:1-5](), [src/app/assessment.ts:1-86](). The subsystem governs who may originate work, how incoming triggers are assessed against configurable rules, and how admission decisions are determined per source scope.

---

## 1. Authorization Overview and Paths

Authorization determines whether a trigger or message can initiate new agent work or interact with an existing thread. The host enforces allowed lists, configurable rules, and mandates [docs/002-authorization.md:1-5](). 

Incoming activity splits into two primary paths:
1. **Eval Path (Evaluation)**: Unhandled or new triggers pass through the `policy.gate` function (`src/policy.ts`) to determine admission strength (`explicit` or `inferred`) before undergoing LLM-based evaluation or being ignored [docs/002-authorization.md:7-17]().
2. **Subscriptions Path (Continuing Work)**: Messages on subscribed threads reach active tickets directly as context, bypassing the gate while remaining bound by the ticket's existing mandate [docs/002-authorization.md:18-21]().

Sources maintain independent identity lists (e.g., Feishu OpenIDs vs. GitHub usernames); the policy never maps a person across disparate sources [src/policy.ts:1-4]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      IncomingEvent["Incoming Event / Trigger"] --> SourceCheck{"Addressed / Subscribed?"}
    end
    subgraph "CodeEntitySpace"
      SourceCheck -->|No Ticket / New| GateEval["policy.gate() in src/policy.ts"]
      SourceCheck -->|Active Ticket Thread| DirectDelivery["Direct Delivery to Executor"]
      GateEval --> GateStrength{"Gate Strength"}
      GateStrength -->|Explicit| DirectAccept["Direct Acceptance / Evaluation"]
      GateStrength -->|Inferred| Assessor["MasterAssessor in src/app/assessment.ts"]
      GateStrength -->|Not Admitted| Ignored["Ignored / Dropped"]
      Assessor --> Outcome["assessmentOutcome() in src/policy.ts"]
      Outcome -->|Accept| CreateTicket["Create Ticket / Mandate"]
      Outcome -->|Ignore| RecordDecision["Record Decision"]
    end
    
    classDef default stroke:#000,fill:none;
```
**Sources:** `src/policy.ts:1-4`, `src/app/assessment.ts:84-86`, `docs/002-authorization.md:7-22`

---

## 2. Gate Strength and Admission Rules

The gate evaluates triggers against configured source policies via `policy.gate`, checking whether the actor is listed, whether the message addresses the agent, and whether a thread has active tickets [tests/policy.spec.ts:53-80]().

### Strength Classifications
- **`explicit`**: A listed sender addresses the agent directly, or follows up on a thread that already possesses an active ticket. Additionally, an explicit admission table cell can assign this strength [docs/002-authorization.md:46-50]().
- **`inferred`**: An unlisted person follows up on a thread with a ticket (unless governed by an explicit cell), or an admission table cell classifies the scenario as inferred. Bots listed in the source configuration producing matching signals also yield inferred strength [docs/002-authorization.md:51]().
- **Not Admitted**: Unlisted bots, ignored table entries, and inferred candidates evaluated while `eval.mode` is set to `off` [docs/002-authorization.md:52]().

```mermaid
graph TD
    subgraph "SourceAndPolicySpace"
      SenderCheck["allowedSender() in src/policy.ts"] -->|Member Match| ExplicitGate["Explicit Gate"]
      SenderCheck -->|Non-Member| TableEval["AdmissionTable Evaluation"]
    end
    subgraph "GateEvaluationLogic"
      ExplicitGate -->|Addressed| Strength1["Strength: explicit"]
      TableEval -->|Table Cell: explicit| Strength2["Strength: explicit"]
      TableEval -->|Table Cell: inferred| Strength3["Strength: inferred"]
      TableEval -->|Table Cell: ignore| Strength4["Strength: not admitted"]
    end
    
    classDef default stroke:#000,fill:none;
```
**Sources:** `src/policy.ts:1-87`, `tests/policy.spec.ts:53-80`, `docs/002-authorization.md:46-55`

---

## 3. Policy Schemas, Mandates, and Rules (`src/policy.ts`)

Runtime settings schemas for policies, rules, mandate basis records, and evaluation parameters are defined using Zod in `src/policy.ts`.

### Key Schemas and Types
- **`RuleSchema`**: Validates individual assessment rules containing an `id` (matching `RuleIdSchema`), `name`, `enabled` status, and `instruction` text [src/policy.ts:13-68]().
- **`SourcePolicySchema`**: Combines allowed sender lists (`AllowedSchema`) with per-source admission tables (`AdmissionTableSchema`) [src/policy.ts:73-78]().
- **`EvalConfigSchema`**: Controls evaluation mode (`off`, `observe`, `auto`), timeout bounds (`timeoutSeconds`), and the assigned `RoleModel` [src/policy.ts:83-87]().
- **Mandate Basis**: Captures the foundational authorization details (via `MandateBasis`), tracking whether work was initiated via an explicit address, follow-up, or admission rule match [tests/policy.spec.ts:3-3]().

```typescript
// Core structural schema references in src/policy.ts
export const PolicyConfigSchema = z.object({
  rules: z.array(RuleSchema).refine(rules => new Set(rules.map(rule => rule.id)).size === rules.length, 'Duplicate rule IDs').default(DEFAULT_RULES),
  sources: z.record(z.string().regex(/^[a-z][a-z0-9-]*$/), SourcePolicySchema).default({}),
}).strict()
```
*Cited from [src/policy.ts:79-82]()*

**Sources:** `src/policy.ts:1-87`, `tests/policy.spec.ts:1-23`

---

## 4. Admission Tables (`src/admission.ts`)

Each source policy incorporates an admission matrix that classifies messages based on scope cells (`AdmissionCell`): `listedUnaddressed`, `unlistedAddressed`, and `unlistedUnaddressed` [src/admission.ts:1-13]().

| Admission Cell | Permitted Choices | Default Value | Description |
| --- | --- | --- | --- |
| `listedUnaddressed` | `inferred`, `ignore` | `inferred` | Messages from authorized senders that do not explicitly mention the agent [docs/002-authorization.md:65-69]() |
| `unlistedAddressed` | `explicit`, `inferred`, `ignore` | `ignore` | Messages from unknown senders addressing the agent [docs/002-authorization.md:65-69]() |
| `unlistedUnaddressed` | `inferred`, `ignore` | `ignore` | Background messages from unknown senders [docs/002-authorization.md:65-69]() |

```mermaid
graph LR
    subgraph "AdmissionCellEvaluation"
      IncomingMsg["Incoming Message"] --> SenderListed{"Sender Listed?"}
      SenderListed -->|Yes| AddressedAgent{"Addressed Agent?"}
      AddressedAgent -->|Yes| ExplicitReq["Explicit Request (Bypasses Table)"]
      AddressedAgent -->|No| Cell1["listedUnaddressed Cell (Default: inferred)"]
      SenderListed -->|No| UnlistedAddressed{"Addressed Agent?"}
      UnlistedAddressed -->|Yes| Cell2["unlistedAddressed Cell (Default: ignore)"]
      UnlistedAddressed -->|No| Cell3["unlistedUnaddressed Cell (Default: ignore)"]
    end
    
    classDef default stroke:#000,fill:none;
```
**Sources:** `src/admission.ts:1-13`, `src/policy.ts:73-78`, `docs/002-authorization.md:56-75`

---

## 5. Assessment Prompts and Proactive Evaluation (`src/app/assessment.ts`)

Proactive evaluation runs inside the main session via `MasterAssessor` [src/app/assessment.ts:84-86](). It relays candidate cards, serves bounded context reads, and validates outcomes against system rules [src/app/assessment.ts:1-16](). Assessment instructions are governed by the prompt templates defined in `prompts/admission.md`, which mandate strict read-only evaluation, requirement of concrete change intent, and structured rule assessments [prompts/admission.md:1-63]().

### Assessment Data Flow
1. **Trigger Reception**: An eligible trigger generates an evaluation task in the engine.
2. **Context Assembly**: `admissionContext` reads bounded message windows and thread structures [src/sources/admission-context.ts:18-42]().
3. **Tool Interaction**: The main session uses `orchestrator_eval_read` to fetch specific messages, files, or thread cursors, and `orchestrator_eval_decide` to record its conclusion [src/app/assessment.ts:52-80](), guided by prompt standards in `prompts/admission.md:1-63`().
4. **Outcome Validation**: `assessmentOutcome` (`src/policy.ts`) checks rule assessment coverage, verifies direction allowance, and enforces `intent_evidence` requirements for acceptance [src/policy.ts:40-61]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      PromptInstructions["prompts/admission.md instructions"] --> MasterEval["Main Session Evaluation"]
    end
    subgraph "CodeEntitySpace"
      MasterEval --> AssessorHost["MasterAssessor in src/app/assessment.ts"]
      AssessorHost --> ReadTool["orchestrator_eval_read()"]
      AssessorHost --> DecideTool["orchestrator_eval_decide()"]
      DecideTool --> ParseOutcome["AssessmentSchema parse"]
      ParseOutcome --> OutcomeFunc["assessmentOutcome() in src/policy.ts"]
      OutcomeFunc --> FinalDecision{"Decision Type"}
      FinalDecision -->|Accept| TicketCreated["Ticket and Mandate Generated"]
      FinalDecision -->|Ignore| DecisionRecorded["Decision Logged"]
    end
    
    classDef default stroke:#000,fill:none;
```
**Sources:** `src/app/assessment.ts:21-86`, `src/policy.ts:40-61`, `prompts/admission.md:1-63`, `tests/assessment.spec.ts:1-61`

---

# Page: Application Layer (src/app)

# Application Layer (src/app)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/001-domain.md](docs/001-domain.md)
- [src/app/effects.ts](src/app/effects.ts)
- [src/app/runtime.ts](src/app/runtime.ts)
- [src/app/sessions.ts](src/app/sessions.ts)
- [src/app/settings.ts](src/app/settings.ts)

</details>



The application layer (`src/app`) serves as the runtime host and composition root for `dsh-superagent`. It bridges the core domain engine (`src/core`) with external channels, persistence, configuration blocks, background effects, management HTTP APIs, and agent tools. It acts as the orchestration layer that coordinates state transitions, process execution, and service lifecycles [src/app/runtime.ts:54-58]().

### Runtime Composition and Subsystems

Title: Runtime Composition and Subsystems

```mermaid
graph TD
  subgraph NaturalLanguageSpace
    NL_Startup["RuntimeHostStartup"]
    NL_Store["StoreAccess"]
    NL_Effects["AsyncEffects"]
    NL_Settings["ConfigValidation"]
  end
  subgraph CodeEntitySpace
    CE_Runtime["Runtime in src/app/runtime.ts"]
    CE_Store["Store in src/app/store.ts"]
    CE_Effects["Effects in src/app/effects.ts"]
    CE_Settings["Settings in src/app/settings.ts"]
  end
  NL_Startup --> CE_Runtime
  NL_Store --> CE_Store
  NL_Effects --> CE_Effects
  NL_Settings --> CE_Settings
  CE_Runtime --> CE_Store
  CE_Runtime --> CE_Effects
  CE_Runtime --> CE_Settings
  classDef default stroke:#000,fill:#fff;
```
Sources: [src/app/runtime.ts:59-88](), [src/app/store.ts:1-50](), [src/app/effects.ts:46-60](), [src/app/settings.ts:82-90](), [src/app/http.ts:1-50]()

---

## 3.1 Runtime Composition and Lifecycle

The runtime composition root [src/app/runtime.ts:59-88]() initializes and links core subsystems, including database locking, startup probes, pass scheduling, and graceful shutdown handling. For full details on the runtime service, state directory locking via `proper-lockfile`, retry-health tracking, and version management, see [Runtime Composition and Lifecycle](#3.1).

Sources: [src/app/runtime.ts:59-88]()

---

## 3.2 Persistence: Store and Migrations

Persistence is anchored by SQLite via [src/app/store.ts](), providing atomic block-scoped updates, memory repositories, key-value stores (`KV`), and automated schema migrations. For details on SQLite store read-paths, memory caching, and migration passes, see [Persistence: Store and Migrations](#3.2).

Sources: [src/app/store.ts:1-60]()

---

## 3.3 Effects Queue and Delivery

Side effects—such as asynchronous assessments, ticket launches, delivery callbacks, and outbox replies—are managed through a durable SQLite-backed queue [src/app/effects.ts:43-59](). The queue handles concurrency limits, exponential backoff, and the `Later` control signal when worker slots are full. For details on effect kinds, retry parameters, and notices, see [Effects Queue and Delivery](#3.3).

Title: Effects Queue and Delivery Dispatch

```mermaid
graph TD
  subgraph NaturalLanguageSpace
    NL_Enqueue["EnqueueSideEffect"]
    NL_Run["RunPayloadHandler"]
    NL_Rate["RateLimitBackoff"]
  end
  subgraph CodeEntitySpace
    CE_Effects["Effects in src/app/effects.ts"]
    CE_Enqueue["enqueue method"]
    CE_Dispatch["dispatch method"]
  end
  NL_Enqueue --> CE_Enqueue
  NL_Run --> CE_Dispatch
  NL_Rate --> CE_Effects
  CE_Enqueue --> CE_Effects
  CE_Dispatch --> CE_Effects
  classDef default stroke:#000,fill:#fff;
```
Sources: [src/app/effects.ts:43-85]()

---

## 3.4 Settings and Configuration Blocks

Block-scoped settings validation, optimistic concurrency controls, and origin guards are implemented in `Settings` [src/app/settings.ts:82-90](). It handles policy synchronization across sources and environment adjustments. For details on settings history, optimistic revisions, and policy versioning, see [Settings and Configuration Blocks](#3.4).

Sources: [src/app/settings.ts:82-107]()

---

## 3.5 Model Surface: Resources, Cards, and Views

The application layer exposes structured views, card projections, and markdown resources under `src/app/views` and `src/app/cards.ts`. These render system states for the management panel and session contexts. For details on `readResource` routes, view renderers, and text caching, see [Model Surface: Resources, Cards, and Views](#3.5).

Sources: [src/app/runtime.ts:117-122]()

---

## 3.6 HTTP API and Panel Server

Management routes are hosted under `/orchestrator/api`, providing the backend contract for the embedded React management panel, link generation, and client navigation [src/app/http.ts](). For details on API endpoints, request handling, and navigation contracts, see [HTTP API and Panel Server](#3.6).

Sources: [src/app/runtime.ts:32-32](), [src/app/http.ts:1-50]()

---

# Page: Runtime Composition and Lifecycle

# Runtime Composition and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/001-domain.md](docs/001-domain.md)
- [src/app/effects.ts](src/app/effects.ts)
- [src/app/passes.ts](src/app/passes.ts)
- [src/app/retry-health.ts](src/app/retry-health.ts)
- [src/app/runtime.ts](src/app/runtime.ts)
- [src/app/settings.ts](src/app/settings.ts)
- [src/app/versions.ts](src/app/versions.ts)
- [tests/passes.spec.ts](tests/passes.spec.ts)
- [tests/retry-health.spec.ts](tests/retry-health.spec.ts)

</details>



The `Runtime` service acts as the central composition root for `dsh-superagent`, initializing and wiring up persistent storage, background processing loops, source registries, execution tiers, and API services. This section details the startup sequence, process-level locking, the orchestration passes scheduler, graceful shutdown protocols, runtime health diagnostics, versioned snapshot management, and model retry tracking.

---

## 1. The `Runtime` Service and Composition Root

The application host is encapsulated by the `Runtime` class, which extends the Cordis framework's `Service` class and implements the `SourceHost` interface [src/app/runtime.ts:59-59](). It aggregates core components like `Store`, `Setup`, `Engine`, `SourceRegistry`, `Effects`, `Outbox`, `Passes`, `Sessions`, `Settings`, `Prompts`, `DshExecutor`, and `MasterAssessor` [src/app/runtime.ts:55-72]().

```mermaid
graph TD
    subgraph subcode["Code Entity Space"]
        Runtime["Runtime (src/app/runtime.ts)"] --> Store["Store (src/app/store.ts)"]
        Runtime --> Setup["Setup (src/app/setup.ts)"]
        Runtime --> Engine["Engine (src/core/index.ts)"]
        Runtime --> Passes["Passes (src/app/passes.ts)"]
        Runtime --> Effects["Effects (src/app/effects.ts)"]
        Runtime --> Sessions["Sessions (src/app/sessions.ts)"]
        Runtime --> Settings["Settings (src/app/settings.ts)"]
        Runtime --> DshExecutor["DshExecutor (src/executor/dsh.ts)"]
    end
    subgraph subnl["Natural Language Space"]
        NL_Root["Orchestration Composition Root"] -.-> Runtime
        NL_Store["SQLite State Database"] -.-> Store
        NL_Passes["Periodic & On-Demand Loop"] -.-> Passes
    end

    style Runtime fill:none,stroke:#000,stroke-width:2px
    style Store fill:none,stroke:#000,stroke-width:2px
    style Passes fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Bridging architectural components in `Runtime` to code modules.*

Sources: [src/app/runtime.ts:55-72](), [src/app/store.ts:1](), [src/app/setup.ts:1](), [src/app/passes.ts:1]()

---

## 2. State Directory Locking and Concurrency Guard

To prevent multiple instances from writing to or migrating the SQLite database concurrently, `Runtime` secures an exclusive file lock on the state directory prior to opening the storage layer [src/app/runtime.ts:90-94]().

- **Directory Creation**: `mkdirSync()` ensures the state directory exists with restricted permissions (`0o700`) [src/app/runtime.ts:91-91]().
- **Process Locking**: `lockSync()` from `proper-lockfile` acquires an exclusive lease on the state directory with a 30-second stale timeout [src/app/runtime.ts:15-15](), [src/app/runtime.ts:93-93]().
- **Compromise Handling**: If the lock is compromised, the failure callback updates the runtime health board state to `error` and aborts the global `lifetime` signal [src/app/runtime.ts:92-92]().

```mermaid
sequenceDiagram
    participant OS as "OS Filesystem"
    participant RT as "Runtime (src/app/runtime.ts)"
    participant LK as "proper-lockfile"
    participant ST as "Store (src/app/store.ts)"

    RT->>OS: "mkdirSync(machine.stateDir)"
    RT->>LK: "lockSync(machine.stateDir)"
    alt Lock Acquired
        LK-->>RT: "releaseLock()"
        RT->>ST: "new Store(orchestrator.sqlite)"
    else Lock Failed / Compromised
        LK-->>RT: "onCompromised(error)"
        RT->>RT: "runtimeHealth.set(error)"
        RT->>RT: "stopped.abort()"
    end
```
*Figure 2: State directory locking and initialization sequence.*

Sources: [src/app/runtime.ts:90-95]()

---

## 3. Startup Probes and Setup Verification

Before execution loops process events, `Setup` evaluates whether the deployment meets all prerequisites (such as API keys, CLI binaries, and account validation) [src/app/runtime.ts:99-102](). 

- **Configuration Probes**: `setup.configured()` checks if the system has valid deployment parameters [src/app/runtime.ts:100-101]().
- **Environment Assembly**: If unconfigured, execution environments and active passes are deferred until configuration updates trigger a restart [src/app/passes.ts:57-58]().
- **Health State**: The runtime initializes health entries under a central `HealthBoard` instance, tracking startup status (`starting` -> `ready` or `error`) [src/app/runtime.ts:74-75](), [src/infra/health.ts:15-35]().

Sources: [src/app/runtime.ts:99-102](), [src/app/passes.ts:57-58](), [src/infra/health.ts:15-35]()

---

## 4. The Passes Scheduler (`Passes`)

The `Passes` class coordinates both periodic (interval-based) and on-demand orchestration passes that drive due effects and engine evaluations [src/app/passes.ts:1-22]().

```mermaid
graph TD
    subgraph subcode["Code Entity Space"]
        Trigger["External Trigger (src/core/index.ts)"] -->|receive| Passes["Passes.receive (src/app/passes.ts)"]
        Settings["Settings Save / Tool Call"] -->|request| Passes
        Timer["setInterval (2000ms)"] -->|request| Passes
        
        Passes --> Pump["Passes.pump (src/app/passes.ts)"]
        Pump --> Kick["Effects.kick (src/app/effects.ts)"]
        Pump --> Eval["Engine.evaluateDue (src/core/index.ts)"]
    end
    subgraph subnl["Natural Language Space"]
        NL_PassScheduler["Periodic & On-Demand Orchestration Passes"] -.-> Passes
    end

    style Passes fill:none,stroke:#000,stroke-width:2px
    style Pump fill:none,stroke:#000,stroke-width:2px
    style Engine fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Orchestration pass scheduling and execution flow.*

- **Pass Triggers**: Passes are initiated via periodic timers (every 2 seconds) [src/app/passes.ts:28-28](), incoming triggers [src/app/passes.ts:34-39](), tool actions, or settings mutations [src/app/settings.ts:73-73]().
- **Concurrency Coalescing**: Concurrent requests are coalesced into a single follow-up pass via `pump()` to prevent redundant evaluations [src/app/passes.ts:55-62]().
- **Error Propagation**: If a pass throws an error, the runtime health entry captures the failure; subsequent successful passes clear the error state [src/app/passes.ts:40-46]().

Sources: [src/app/passes.ts:1-69](), [src/app/settings.ts:73-73]()

---

## 5. Lifecycle Management and Graceful Shutdown

Graceful shutdown ensures that running effects, asynchronous queues, and file locks terminate cleanly without corrupting state.

- **Drain Protocol**: When stopping, `Runtime` halts incoming triggers and invokes `effects.drain()` to await completion of running background tasks [src/app/effects.ts:99-102]().
- **Pass Cancellation**: `Passes.stop()` clears timers and awaits pending pump promises [src/app/passes.ts:29-33]().
- **Lock Release**: Finally, the directory lock release function (`releaseLock()`) is executed to clean up process markers [src/app/runtime.ts:80-80]().

Sources: [src/app/runtime.ts:78-82](), [src/app/effects.ts:99-102](), [src/app/passes.ts:29-33]()

---

## 6. Retry-Health Tracking (`RetryHealth`)

Model budget limitations and rate limits can cause LLM execution steps to retry. `RetryHealth` projects active budget retry waits from session event streams without altering underlying retry policies [src/app/retry-health.ts:1-29]().

- **Event Observation**: `RetryHealth.observe()` listens to session event structures (`llm/retry`, `turn/start`, `assistant/message`) [src/app/retry-health.ts:53-90]().
- **Budget Failure Parsing**: `budgetFailure()` detects structural error metadata and plain-text budget exhaustion strings (e.g., `Budget has been exceeded!`) without leaking secret payloads or excessive context data [src/app/retry-health.ts:9-23]().
- **Sanitized Status**: The projected status exposes provider names, attempt counts, and timestamps (`BudgetRetryStatus`) to monitoring widgets and ticket cards while filtering sensitive text [src/app/retry-health.ts:3-3](), [src/app/retry-health.ts:27-28]().

Sources: [src/app/retry-health.ts:1-91]()

---

## 7. Versioned Snapshot Storage (`Versions`)

The `Versions` class manages numbered snapshots of versioned records (such as settings history and prompt configurations) backed by the `Store` key-value table [src/app/versions.ts:1-10]().

- **Atomic Saves**: Each save increments the active revision pointer and writes a new immutable snapshot inside an atomic transaction [src/app/versions.ts:21-28]().
- **History Retrieval**: `list()` fetches historical revisions sorted by descending revision number up to an optional limit [src/app/versions.ts:31-33]().

Sources: [src/app/versions.ts:1-34]()

---

# Page: Persistence: Store and Migrations

# Persistence: Store and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/migration.ts](src/app/migration.ts)
- [src/app/store-read.ts](src/app/store-read.ts)
- [src/app/store.ts](src/app/store.ts)
- [src/core/memory.ts](src/core/memory.ts)
- [src/kv.ts](src/kv.ts)
- [src/sources/feishu-channel.ts](src/sources/feishu-channel.ts)
- [tests/migration.spec.ts](tests/migration.spec.ts)
- [tests/store.spec.ts](tests/store.spec.ts)

</details>



This page details the persistence layer of `dsh-superagent`, which is built on Node.js native SQLite (`DatabaseSync`), an in-memory repository fallback for testing, a typed key-value storage system, and robust transactional schema migration routines. 

Sources: [src/app/store.ts:1-52](), [src/app/store-read.ts:1-6](), [src/core/memory.ts:1-10](), [src/kv.ts:1-12](), [src/app/migration.ts:1-25]()

---

## 1. SQLite Store and Working Sets

The `Store` class implements the domain `Repositories` port [src/app/store.ts:51-52](). It manages database initialization, permissions hardening, SQLite pragmas, atomic transactions, and performance-optimizing generated columns.

### Initialization and Hardening
When instantiated, `Store` creates parent directories with `0o700` permissions, opens a `DatabaseSync` connection, enforces `0o600` file permissions, enables `WAL` mode and `synchronous=FULL`, and ensures the key-value table exists [src/app/store.ts:58-64](). 

It checks the database version via `KV.store.schema` [src/app/store.ts:65](). If a database predates `OLDEST_SCHEMA` (10), it throws an error requiring a new state directory [src/app/store.ts:67](). If the schema is newer than `SCHEMA_VERSION` (11), it rejects the file [src/app/store.ts:66]().

### Working-Set Generated Columns
To avoid scanning entire tables during engine passes, `Store` defines computed working sets (`SETS`) using SQLite generated columns [src/app/store.ts:30-44](). For instance:
* `ticket.open`: Indexes tickets where `value -> '$.ended'` is `NULL` [src/app/store.ts:31-32]().
* `ticket.active`: Indexes tickets with undelivered inputs or active assignments (`pending` or `running`) [src/app/store.ts:33-35]().
* `thread.active`: Indexes threads with pending items or active evaluations [src/app/store.ts:37-38]().

### Diagram: SQLite Store Architecture and Lifecycle

```mermaid
graph TD
    StorePath["Store path"] --> StoreCtor["Store Constructor src/app/store.ts"]
    StoreCtor --> DB["DatabaseSync src/app/store.ts"]
    DB --> Pragmas["Pragma WAL / Sync FULL src/app/store.ts"]
    Pragmas --> CheckSchema["Check KV.store.schema src/kv.ts"]
    CheckSchema -->|Version < 10| ThrowOld["Throw tooOld error src/app/migration.ts"]
    CheckSchema -->|Version 10| Migrate["migrateTo11 src/app/migration.ts"]
    CheckSchema -->|Version 11| Ready["Ready atomic() execution src/app/store.ts"]
    Migrate --> Ready
    
    subgraph "Working Sets SETS"
        TicketOpen["ticket open/active src/app/store.ts"]
        ThreadActive["thread active/subscribed src/app/store.ts"]
        OutboxDropped["outbox dropped/pending src/app/store.ts"]
    end
    Ready --> TicketOpen
    Ready --> ThreadActive
    Ready --> OutboxDropped
```
Sources: [src/app/store.ts:30-91](), [src/app/migration.ts:20-26](), [src/kv.ts:21-24]()

---

## 2. Read-Only Query Surface (`storeReads`)

Read-only projections used by the management panel, background workers, and sources are encapsulated within `storeReads` [src/app/store-read.ts:1-6](). 

Key methods provided by `storeReads`:
* `recentTriggers`: Queries triggers ordered by `rowid DESC` [src/app/store-read.ts:9-10]().
* `triggerStats`: Aggregates received and filtered trigger counts per source [src/app/store-read.ts:12-17]().
* `flow`: Calculates judged and accepted trigger metrics within time windows [src/app/store-read.ts:22-27]().
* `threadTriggers`: Returns time-ordered timelines of triggers associated with a specific thread key [src/app/store-read.ts:33-38]().
* `neighbours`: Locates adjacent non-CI triggers on a thread timeline [src/app/store-read.ts:41-48]().
* `failingReplies`: Queries outbox records whose `reply` effect has exceeded error thresholds [src/app/store-read.ts:69-71]().

Sources: [src/app/store-read.ts:1-71]()

---

## 3. In-Memory Repositories (`MemoryRepositories`)

For unit testing and ephemeral engine runs, `MemoryRepositories` provides a fully in-memory implementation of the `Repositories` port [src/core/memory.ts:1-10](). 

It uses `Map` instances for triggers, dispositions, threads, tickets, and decisions [src/core/memory.ts:11-15](). All read and write operations deep-clone objects using `structuredClone` to prevent caller mutations from leaking into stored state [src/core/memory.ts:5](). Transactional rollback is implemented via state snapshotting and restoration upon caught errors [src/core/memory.ts:16-24]().

Sources: [src/core/memory.ts:1-50]()

---

## 4. Typed Key-Value Store (`src/kv.ts`)

The orchestrator maintains miscellaneous configuration, runtime state, and cursors in a typed key-value table (`kv`). The `KV` object organizes keys into strongly typed families [src/kv.ts:1-13]().

### KV Structure and Families
* `KV.store.schema`: Tracks database version number [src/kv.ts:23]().
* `KV.settings`: Tracks revisions, block revisions, and saved settings snapshots [src/kv.ts:25-27]().
* `KV.prompts`: Manages prompt revisions, saved versions, and built-in fallbacks [src/kv.ts:28-31]().
* `KV.runtime.masterId`: Stores the main session identifier [src/kv.ts:33]().
* `KV.sessions.prompts`: Tracks prompt revisions utilized by active sessions [src/kv.ts:34-35]().
* `KV.sources`: Maps display names and custom namespace labels [src/kv.ts:39-40]().
* `KV.github` & `KV.feishu`: Hold integration-specific synchronization cursors, stream offsets, and retry buffers [src/kv.ts:42-57]().

### Diagram: KV Store and Repositories Architecture

```mermaid
graph TD
    RuntimeHost["Application Runtime host"] --> Store["Store src/app/store.ts"]
    RuntimeHost --> MemoryRepos["MemoryRepositories src/core/memory.ts"]
    Store -->|Implements| RepositoriesPort["Repositories src/core/index.ts"]
    MemoryRepos -->|Implements| RepositoriesPort
    Store --> KVTable["KV Table src/app/store.ts"]
    KVTable --> KVDefs["KV Definitions src/kv.ts"]
    
    subgraph "KV Namespaces src/kv.ts"
        KVDefs --> KVSchema["KV.store.schema src/kv.ts"]
        KVDefs --> KVSettings["KV.settings.version src/kv.ts"]
        KVDefs --> KVPrompts["KV.prompts.version src/kv.ts"]
        KVDefs --> KVGithub["KV.github.cursor src/kv.ts"]
        KVDefs --> KVFeishu["KV.feishu.chats src/kv.ts"]
    end
```
Sources: [src/kv.ts:1-58](), [src/app/store.ts:51-52](), [src/core/memory.ts:10-11]()

---

## 5. Schema Migrations (`src/app/migration.ts`)

The migration engine transitions schema 10 databases to schema 11 in a single atomic transaction [src/app/store.ts:54](), [src/app/migration.ts:1-36](). Databases older than schema 10 cannot be migrated and are rejected [src/app/migration.ts:21-25]().

### Migration Pipeline (`migrateTo11`)
The `migrateTo11` function executes a series of ordered transformation steps [src/app/migration.ts:36-91]():
1. `migrateSettingsRecords`: Normalizes historic configuration versions.
2. `migratePrompts`: Converts stored prompt versions.
3. Ticket & Decision rewriting: Adjusts JSON structures for mandates, removes legacy fields, and ensures proper encoding [src/app/migration.ts:46-54]().
4. Thread Activity Backfill: Recomputes activity horizons across conversation threads [src/app/migration.ts:59]().
5. Path renaming: Migrates worker-readable inputs from `task/` to `ticket/` keys [src/app/migration.ts:60-65]().
6. Outbox receipt sanitization: Converts legacy prose failure reasons into localized reason codes (`channelGone`, `channelIgnored`) [src/app/migration.ts:71-76]().
7. Timestamp normalization: Converts trigger and thread timestamps to fixed-width millisecond ISO strings to guarantee correct lexicographical sorting [src/app/migration.ts:92-105]().

Sources: [src/app/migration.ts:1-105](), [src/app/store.ts:54-91]()

---

# Page: Effects Queue and Delivery

# Effects Queue and Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/subscriptions.md](prompts/subscriptions.md)
- [src/app/delivery.ts](src/app/delivery.ts)
- [src/app/notices.ts](src/app/notices.ts)
- [src/app/tools/executor.ts](src/app/tools/executor.ts)
- [tests/delivery.spec.ts](tests/delivery.spec.ts)
- [tests/effects.spec.ts](tests/effects.spec.ts)
- [tests/queue.spec.ts](tests/queue.spec.ts)

</details>



## Purpose and Scope
This page details the implementation of the durable effects queue, background notice orchestration, and idempotent agent message delivery mechanisms in `dsh-superagent`. The effects subsystem ensures that side-effects (such as database writes, outbound notifications, and agent steering messages) are durably queued within transactions, executed with per-kind concurrency limits, retried with exponential backoff, and safely delivered across session restarts.

---

## 1. Durable Effect Queue Kinds and Concurrency

The durable effect queue manages background operations, notifications, and worker task launches. Effects are enqueued inside database transactions (`Store.atomic`), ensuring that side-effects are only scheduled if the transaction successfully commits [tests/effects.spec.ts:29-37](). If a transaction rolls back, its enqueued effects are discarded [tests/effects.spec.ts:29-37]().

Effects support key-based coalescing: enqueueing a new payload with an existing key replaces the unsent waiting payload, maintaining its position in the queue while ensuring only the latest state is processed [tests/effects.spec.ts:39-49](). Furthermore, handlers can be configured with per-kind concurrency limits (`limit` functions) and ordered execution (`ordered: true`), which restricts concurrent execution or forces strict FIFO sequencing [tests/effects.spec.ts:51-68](), [tests/effects.spec.ts:137-142]().

```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
    ENQ["Transactional Enqueue"]
    COAL["Key Coalescing"]
    LIMIT["Concurrency & Ordering Rules"]
  end
  subgraph CodeEntitySpace ["Code Entity Space"]
    STORE["Store.atomic tests/effects.spec.ts:32"] --> ENQ_FX["Effects.enqueue tests/effects.spec.ts:32"]
    ENQ_FX --> HANDLE["Effects.handle tests/effects.spec.ts:31"]
    HANDLE --> BOARD["HealthBoard tests/effects.spec.ts:21"]
  end
  ENQ --> STORE
  COAL --> ENQ_FX
  LIMIT --> HANDLE
```

Sources: [tests/effects.spec.ts:29-68](), [tests/effects.spec.ts:137-142]()

---

## 2. Retries, Exponential Backoff, and the `Later` Exception

When an effect handler throws an error, the queue catches the failure and schedules a retry using an exponential backoff schedule [tests/effects.spec.ts:85-103](). Health metrics are updated via `HealthBoard`, reflecting queue states such as `'ready'` or `'error'` when failures exceed thresholds [tests/effects.spec.ts:85-103]().

Handlers can also intentionally defer execution without registering a failure by throwing a `Later` exception [tests/effects.spec.ts:122-135](). This pauses execution for the duration specified by the retry policy before redispatching the effect [tests/effects.spec.ts:122-135]().

```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
    EX["Effect Execution"]
    ERR["Handler Error / Failure"]
    LAT["Explicit Deferral via Later"]
  end
  subgraph CodeEntitySpace ["Code Entity Space"]
    EX --> RUN["run handler tests/effects.spec.ts:87"]
    ERR --> RETRY["Exponential Backoff Retry tests/effects.spec.ts:85"]
    RETRY --> HB["HealthBoard tests/effects.spec.ts:91"]
    LAT --> LATER_CLS["Later class tests/effects.spec.ts:124"]
    LATER_CLS --> DELAY["Delayed Redispatch tests/effects.spec.ts:122"]
  end
```

Sources: [tests/effects.spec.ts:85-135]()

---

## 3. Agent Message Delivery and Idempotency

The `AgentDelivery` class (`[src/app/delivery.ts:31]`) handles message transmission to DSH agents (`Agent`), ensuring that messages are delivered at most once per request ID across active sessions and after session restarts [src/app/delivery.ts:27-31]().

`AgentDelivery` tracks message delivery state (`Seen`) by listening to session events (`session/event`), inspecting persisted session history via `sessionPersistence.open`, and checking pending inboxes (`agent.inbox.nextTurn`, `agent.inbox.nextStep`) [src/app/delivery.ts:34-64](). Messages are tagged with a specialized source identifier (`dsh-superagent`), distinguishing orchestrator relays and notices from direct human input [src/app/delivery.ts:27-29](), [src/app/delivery.ts:76-78]().

```mermaid
sequenceDiagram
    participant Eng as "Engine / Caller"
    participant Del as "AgentDelivery src/app/delivery.ts:31"
    participant Hist as "SessionPersistence src/app/delivery.ts:45"
    participant Ag as "Agent"
    Eng->>Del: send(agent, requestId, text, mode)
    Del->>Hist: history(agent) src/app/delivery.ts:40
    Hist-->>Del: Replay event log pages
    Del->>Del: Check seen.ids & inbox tests/delivery.spec.ts:61
    alt Message Not Delivered
        Del->>Ag: steer / followup / inject src/app/delivery.ts:79
        Del->>Hist: flush src/app/delivery.ts:84
    end
```

Sources: [src/app/delivery.ts:31-86](), [tests/delivery.spec.ts:1-132]()

---

## 4. Notices, Relays, and Main-Session Communication

Background events, configuration saves, and unhandled domain events are packaged into `Notice` and `Relay` structures and routed to the main session through the effect queue (`[src/app/notices.ts:1]`).

Key helper functions construct distinct notice types:
* `promptsNotice(revision)`: Coalesces under `'prompts'` when prompt configurations are updated [src/app/notices.ts:16-17]().
* `settingsNotice(block, changed)`: Coalesces per setting block (`settings:<block>`) to notify the agent of setting mutations [src/app/notices.ts:22-24]().
* `receiptNotice(value, summary)`: Generates one-off receipts with unique random UUID keys (`key('receipt', randomUUID())`) to prevent coalescing duplicate events [src/app/notices.ts:38-39]().
* `eventNotice(event)`: Translates unsolicited domain events (such as `ticket.ended`, `trigger.requeued`, or `thread.unsubscribed`) into actionable main-session notices [src/app/notices.ts:48-68]().

Sources: [src/app/notices.ts:1-103]()

---

# Page: Settings and Configuration Blocks

# Settings and Configuration Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/001-domain.md](docs/001-domain.md)
- [src/app/effects.ts](src/app/effects.ts)
- [src/app/execution-environment.ts](src/app/execution-environment.ts)
- [src/app/runtime.ts](src/app/runtime.ts)
- [src/app/settings-history.ts](src/app/settings-history.ts)
- [src/app/settings.ts](src/app/settings.ts)
- [src/app/views/overview.ts](src/app/views/overview.ts)
- [src/app/views/settings.ts](src/app/views/settings.ts)
- [src/client/draft.tsx](src/client/draft.tsx)
- [src/client/execution.tsx](src/client/execution.tsx)
- [src/client/overview.tsx](src/client/overview.tsx)
- [src/client/settings-kit.tsx](src/client/settings-kit.tsx)
- [src/client/settings.tsx](src/client/settings.tsx)
- [tests/draft.spec.ts](tests/draft.spec.ts)

</details>



The settings and configuration subsystem governs the dynamic operational parameters of `dsh-superagent`. It handles schema validation, block-scoped persistence, optimistic concurrency control, origin guards, configuration history tracking, policy synchronization across external sources, and worker execution environment injection.

---

### 3.4.1 Block-Scoped Architecture and Validation

Settings are organized into discrete logical blocks rather than managed as a monolithic configuration file. The core settings engine is implemented in `Settings` [src/app/settings.ts:82-268] and backed by SQLite storage through `Store` [src/app/settings.ts:57]. 

Each block is governed by a dedicated `Block` interface [src/app/settings.ts:27-31] defining its parsing rules, merging behavior, and optional origin guards. The system defines four primary block kinds within the `BLOCKS` registry [src/app/settings.ts:32-53]:
- `policy`: Validates routing rules, sender constraints, and source-specific policies using `PolicyConfigSchema` [src/app/settings.ts:33-39].
- `eval`: Controls evaluation timeouts, modes, and model parameters using `EvalConfigSchema` [src/app/settings.ts:40].
- `executor`: Controls worker capacities, working directories, prepare scripts, and blocked command lists using `ExecutorConfigSchema` [src/app/settings.ts:41-46].
- `source`: Manages per-source enablement switches and instance configurations [src/app/settings.ts:47-52].

Title: "Block-Scoped Settings Validation and Persistence Flow"
```mermaid
graph TD
    UI["Management Panel UI"] -->|PUT /orchestrator/api/settings/:block| HTTP["HTTP API Route Layer"]
    HTTP -->|Settings.save| SET["Settings Class src/app/settings.ts"]
    SET -->|Validate via Block.parse| ZOD["Zod Schemas src/policy.ts"]
    SET -->|Check Block.guard| OGN["Origin Guards"]
    SET -->|Persist Revision| STR["Store src/app/store.ts"]
    STR -->|Notify Engine| ENG["Engine src/core/index.ts"]

    subgraph "Code Entity Space"
        SET
        ZOD
        STR
        ENG
    end

    Sources: src/app/settings.ts:27-53, src/app/settings.ts:82-107
```

Sources: `[src/app/settings.ts:27-53]`, `[src/app/settings.ts:82-107]`

---

### 3.4.2 Optimistic Concurrency and Three-Way Merging

To prevent race conditions during concurrent updates from the management panel or background workers, settings updates rely on block revisions and optimistic concurrency control. 

When a save operation is initiated, the client submits the current block revision alongside the payload. If the revision stored in SQLite does not match the submitted revision, `Settings.save` throws a `SettingsConflict` error [src/app/settings.ts:18-21], which the HTTP API translates into an HTTP `409 Conflict` status code.

Client-side draft management is handled by `useBlockDraft` [src/client/settings-kit.tsx:33-42] and the `draftReducer` state machine [src/client/draft.tsx:80-108]. When concurrent modifications arrive from polling updates (`revisionArrived`), the client executes a three-way merge via `merge3` [src/client/draft.tsx:21-36] using the last known base state, local edits (`mine`), and remote updates (`theirs`).

Title: "Client Draft State Machine and Three-Way Merge Flow"
```mermaid
graph TD
    CLEAN["Phase: clean"] -->|Edit Action| EDIT["Phase: editing"]
    EDIT -->|Submit Action| SAVING["Phase: saving"]
    SAVING -->|Server Success| WAIT["Phase: awaitingRevision"]
    WAIT -->|Poll Revision Matches| CLEAN
    EDIT -->|Remote Revision Arrives| MERGE["merge3 src/client/draft.tsx"]
    MERGE -->|No Conflict| EDIT
    MERGE -->|Conflict Detected| CONFLICT["Conflict Flag and Notice"]

    subgraph "Code Entity Space"
        EDIT
        SAVING
        MERGE
        CONFLICT
    end

    Sources: src/client/draft.tsx:80-108, src/client/settings-kit.tsx:33-42
```

Sources: `[src/client/draft.tsx:80-108]`, `[src/client/settings-kit.tsx:33-42]`

---

### 3.4.3 Origin Guards and Security Enforcement

Certain critical configuration blocks restrict modifications based on the invocation origin (such as whether an update originated from the web management panel versus automated internal tools or API clients). 

The `Block` interface supports an optional `guard` method [src/app/settings.ts:30]:
- **Executor Guard**: Ensures that only the management panel (`origin === 'panel'`) can modify shell execution paths, prepare scripts, or blocked commands, throwing `UserError('panelOnlyEnvironment')` otherwise [src/app/settings.ts:44-46].
- **Source Account Guard**: Restricts switching underlying service accounts or sensitive connection details to panel origins, throwing `UserError('panelOnlyAccounts')` if setup parameters are altered by non-panel callers [src/app/settings.ts:50-52].

Sources: `[src/app/settings.ts:27-53]`

---

### 3.4.4 Settings History and Diff Computation

The system maintains an audit trail of configuration changes across saved revisions. Computed diffs are generated by `settingsChanges` and `policyHistory` [src/app/settings-history.ts:47-83]. 

Changes are classified into structured `SettingsChange` objects carrying localization codes (`SettingsChangeCode`) [src/app/settings-history.ts:9-17]:
- **Rule Changes**: Tracks additions, renames, instruction modifications, and enablement toggles for policy rules [src/app/settings-history.ts:49-56].
- **Field and Row Modifications**: Iterates over source-specific configuration fields, computing item-level additions, removals, and updates for tabular inputs (`sourceRowsAdded`, `sourceRowsRemoved`, `sourceRowsChanged`) [src/app/settings-history.ts:19-39].
- **Global Settings Diffs**: Monitors shifts in evaluation modes, timeouts, model bindings, worker capacities, pause states, and command restrictions [src/app/settings-history.ts:65-74].

Sources: `[src/app/settings-history.ts:47-83]`

---

### 3.4.5 Source Policy Synchronization

External source integrations often require membership lists, webhook subscriptions, or label mappings to synchronize with the orchestrator's policy definitions. 

The `Settings` class manages background synchronization loops for source policies:
- **Health Reporting**: Each source sync routine reports its status to the health board under the key `sync:<id>` [src/app/settings.ts:61-62, 101-105].
- **Exponential Backoff Retries**: Failed synchronizations trigger an automatic backoff schedule starting at 1 minute, scaling up to a maximum wait duration of 1 hour (`3,600,000 ms`) [src/app/settings.ts:85-100]. When the application lifetime signal aborts, pending sync timers are cleared cleanly [src/app/settings.ts:88].

Sources: `[src/app/settings.ts:56-105]`

---

### 3.4.6 Execution Environment and Variables

The execution environment defines the system variables and environment constraints injected into worker execution slots and shell prepare commands [src/app/execution-environment.ts:1-16].

- **Environment Root**: Computed via `executionRoot`, defaulting to the state directory's `work` subdirectory if no custom directory path is specified in executor settings [src/app/execution-environment.ts:18].
- **Built-in Executor Variables**: Managed in `EXECUTOR_VARIABLES` [src/app/execution-environment.ts:10-15], including:
  - `DSH_SUPERAGENT_DIR`: Absolute path to the active ticket working directory [src/app/execution-environment.ts:11].
  - `DSH_SUPERAGENT_NAME`: Short name of the ticket [src/app/execution-environment.ts:12].
  - `DSH_SUPERAGENT_TICKET`: Unique identifier of the executing ticket [src/app/execution-environment.ts:13].
  - `DSH_SUPERAGENT_BLOCKED_COMMANDS`: Space-separated list of commands restricted within the environment [src/app/execution-environment.ts:14].
- **Credential Protection**: The environment builder guarantees that sensitive tokens, secrets, and credentials are strictly excluded from environment variable exposures passed to subprocess executors [src/app/execution-environment.ts:1].

Sources: `[src/app/execution-environment.ts:1-46]`

---

# Page: Model Surface: Resources, Cards, and Views

# Model Surface: Resources, Cards, and Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/cache.ts](src/app/cache.ts)
- [src/app/cards.ts](src/app/cards.ts)
- [src/app/resources.ts](src/app/resources.ts)
- [src/app/views/records.ts](src/app/views/records.ts)
- [src/app/views/text.ts](src/app/views/text.ts)
- [src/app/views/threads.ts](src/app/views/threads.ts)
- [src/app/views/tickets.ts](src/app/views/tickets.ts)
- [src/client/markdown.ts](src/client/markdown.ts)
- [src/client/rows.tsx](src/client/rows.tsx)
- [src/client/ticket.tsx](src/client/ticket.tsx)
- [tests/cache.spec.ts](tests/cache.spec.ts)
- [tests/cards.spec.ts](tests/cards.spec.ts)
- [tests/docs.spec.ts](tests/docs.spec.ts)
- [tests/markdown.spec.ts](tests/markdown.spec.ts)
- [tests/model-surface.spec.ts](tests/model-surface.spec.ts)
- [tests/views.spec.ts](tests/views.spec.ts)

</details>



The model surface and application view layer provides bounded, paginated text and structured data projections for both LLM sessions (via `orchestrator_read` resource reads) and the embedded React management panel (via `src/app/views` and `src/client` renderers). This architecture ensures that large payloads remain out of model prompt contexts until explicitly requested, while web UIs receive rich, localized projections.

---

## 1. Resource Routing and `orchestrator_read`

The orchestrator and worker agents access large data repositories through paginated resource endpoints managed in `src/app/resources.ts`. The `RESOURCES` registry enumerates all available resource templates, access constraints, and descriptions [src/app/resources.ts:24-55]().

```mermaid
graph TD
    NL[""NaturalLanguage: Read Ticket Transcript""] -->|"calls tool"| Route[""ResourceRoute: ticket/<id>/transcript""]
    Route -->|"invokes"| MainCheck[""Main Guard function: main()""]
    MainCheck -->|"resolves host"| Host[""Interface: ResourceHost / MainResourceHost""]
    Host -->|"fetches via"| Store[""Store API: store.tickets.get()""]
```
*Sources: [src/app/resources.ts:23-86]()*

Worker sessions are restricted from accessing main-session-only administrative endpoints (such as `/settings` or global session metrics) via the `main()` guard helper [src/app/resources.ts:82-86]():

```typescript
const main = ({ host, ticketId }: Read): MainResourceHost => {
  if (ticketId || !('settings' in host)) throw new Error('This resource belongs to the main Session')
  return host as MainResourceHost
}
```
*Sources: [src/app/resources.ts:82-86]()*

| Resource Pattern | Description | Worker Access |
| :--- | :--- | :--- |
| `tickets` | Ticket cards, newest first with execution states | No [src/app/resources.ts:25]() |
| `ticket/<id>` | Ticket card, triggers, decisions, assignments, inputs | Yes [src/app/resources.ts:31-32]() |
| `ticket/<id>/transcript` | Executor session message history | Yes [src/app/resources.ts:38]() |
| `settings/<block>` | Individual settings configuration block | No [src/app/resources.ts:46]() |
| `prompts/<revision>` | Specific prompt version configuration | Yes [src/app/resources.ts:48]() |

*Sources: [src/app/resources.ts:24-55]()*

Sources: [src/app/resources.ts:23-86]()

---

## 2. Compact Model Projections (Cards)

To protect model context budgets, core domain entities are serialized into concise JSON cards via `src/app/cards.ts` [src/app/cards.ts:1-7](). These cards omit verbose text bodies and supply `read` resource pointers for on-demand expansion.

```mermaid
graph TD
    NL2[""NaturalLanguage Entity Projection""] -->|"serializes"| Card[""Function: ticketCard / triggerCard""]
    Card -->|"bounded JSON"| CardsModule[""Module: src/app/cards.ts""]
    NL2 -->|"renders view"| View[""Function: ticketDetail / threadDetail""]
    View -->|"builds Snapshot"| SnapshotModule[""Function: snapshot() in src/app/views/records.ts""]
```
*Sources: [src/app/cards.ts:9-87]*, [src/app/views/records.ts:46-68]*

Key projection functions include:
* `triggerCard()`: Returns trigger ID, source, actor, preview string, character length, and read link [src/app/cards.ts:9-15]().
* `ticketCard()`: Encapsulates ticket state across `TICKET_STATES`, PR numbers, ended status, and preview text [src/app/cards.ts:17-33]().
* `ticketDetails()`: Combines ticket cards, active batch triggers, decision IDs, and paginated assignment/input feeds [src/app/cards.ts:59-69]().

*Sources: [src/app/cards.ts:9-87]()*

Sources: [src/app/cards.ts:1-96](), [src/app/views/records.ts:46-68]()

---

## 3. Panel View Renderers (`src/app/views`)

The application layer translates raw SQLite storage records into hierarchical view models suitable for API consumption and panel rendering (`src/app/views/records.ts`, `src/app/views/threads.ts`, `src/app/views/tickets.ts`) [src/app/views/records.ts:1-3](), [src/app/views/threads.ts:1-3](), [src/app/views/tickets.ts:1-3]().

```mermaid
classDiagram
    direction LR
    class Store {
        +tickets
        +threads
        +triggers
        +decisions
    }
    class Snapshot {
        +threadsOf(ticketId)
        +rule(id)
        +actor(actorRef, human)
        +owners(trigger)
    }
    class ViewHost {
        +Store store
        +SourceRegistry sources
        +LinkTarget links
    }
    Store --> ViewHost : "queries"
    ViewHost --> Snapshot : "snapshot(host)"
    Snapshot --> TicketDetailView : "ticketDetail()"
    Snapshot --> ThreadDetailView : "threadDetail()"
    Snapshot --> TriggerView : "triggerView()"
```
*Sources: [src/app/views/records.ts:13-68]*, [src/app/views/threads.ts:29-53]*, [src/app/views/tickets.ts:56-87]*

### Core View Modules

| Module Path | Primary Functions | Description |
| :--- | :--- | :--- |
| `src/app/views/records.ts` | `snapshot()`, `triggerView()`, `ownersOf()` | Resolves sender names against policy allowlists, tracks trigger dispositions and handbacks [src/app/views/records.ts:27-68](). |
| `src/app/views/threads.ts` | `threadList()`, `threadDetail()`, `search()` | Builds threaded conversation timelines, chronological triggers, and multi-entity search results [src/app/views/threads.ts:9-88](). |
| `src/app/views/tickets.ts` | `ticketList()`, `ticketDetail()`, `basisFacts()` | Formats mandate admission criteria, running assignment turn durations, and input delivery status [src/app/views/tickets.ts:18-86](). |

*Sources: [src/app/views/records.ts:1-111]*, [src/app/views/threads.ts:1-96]*, [src/app/views/tickets.ts:1-87]*

Sources: [src/app/views/records.ts:1-111](), [src/app/views/threads.ts:1-95](), [src/app/views/tickets.ts:1-87]()

---

## 4. Text, Markup, and Markdown Parsing

Client-side rendering relies on lightweight markdown parsing routines located in `src/client/markdown.ts` to process agent reports, questions, and descriptions without invoking heavy or insecure HTML interpreters [src/client/markdown.ts:1-3]().

```typescript
export function inlines(text: string): Inline[] {
  return text.split(/(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\(https?:\/\/[^)\s]+\))/).flatMap((part): Inline[] => {
    if (/^\*\*[^*]+\*\*$/.test(part)) return [{ kind: 'bold', text: part.slice(2, -2) }]
    if (/^`[^`]+`$/.test(part)) return [{ kind: 'code', text: part.slice(1, -1) }]
    const link = /^\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)$/.exec(part)
    return link ? [{ kind: 'link', text: link[1]!, url: link[2]! }] : linkify(part)
  })
}
```
*Sources: [src/client/markdown.ts:18-25]()*

Features include:
* **`linkify()`**: Automatically detects bare URLs, shortens host paths for compact layout representation, and separates trailing punctuation [src/client/markdown.ts:6-17]().
* **`markdownBlocks()`**: Identifies headings (`#`), paragraphs, and lists (ordered and unordered) line by line [src/client/markdown.ts:26-42]().

*Sources: [src/client/markdown.ts:1-42]*

Sources: [src/client/markdown.ts:1-42]()

---

## 5. Caching and Performance

To avoid redundant parsing and formatting overhead when serving repeated requests for paginated context resources, the host utilizes `TextCache` structures (`src/app/cache.ts`) [src/app/resources.ts:59-71](). Text slices and cached markdown pages are indexed by resource path and revision offsets, guaranteeing retrieval performance for static historical transcripts and prompt specifications.

*Sources: [src/app/resources.ts:59-71]*, [tests/cache.spec.ts:1-1]*

Sources: [src/app/resources.ts:59-71](), [tests/cache.spec.ts:1-1]()

---

# Page: HTTP API and Panel Server

# HTTP API and Panel Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/api.ts](src/app/api.ts)
- [src/app/http.ts](src/app/http.ts)
- [src/app/links.ts](src/app/links.ts)
- [src/app/tools/main.ts](src/app/tools/main.ts)
- [src/client/api.ts](src/client/api.ts)
- [src/sources/feishu-trigger.ts](src/sources/feishu-trigger.ts)
- [tests/fixtures/panel-server.ts](tests/fixtures/panel-server.ts)
- [tests/http.spec.ts](tests/http.spec.ts)

</details>



## Purpose and Scope

The HTTP API and Panel Server component establishes the management control plane for `dsh-superagent`. Implemented in `[src/app/http.ts:1-79]()` and typed via `[src/app/api.ts:1-52]()`, this layer provides loopback-only, same-origin enforced HTTP endpoints that power the embedded React management panel UI and CLI status utilities (`[src/app/http.ts:1-79]()`, `[src/client/api.ts:1-117]()`). It handles request body deserialization via `readBody` (`[src/app/http.ts:62-71]()`), Zod-based validation, structured error mapping through `failure` (`[src/app/http.ts:80-91]()`), and view projection rendering for system state, threads, triggers, tickets, prompts, and settings.

Sources: `[src/app/http.ts:1-79]`, `[src/app/api.ts:1-53]`, `[src/client/api.ts:1-117]()`

---

## The Management API Contract (`src/app/api.ts`)

The management API contract is defined as a TypeScript type map interface `Api` in `[src/app/api.ts:20-46]()`, decoupling the client panel package from host runtime code. Routes are organized into functional resource groups:

| Category | Endpoint Routes | Payload / Query Contract | Description |
| :--- | :--- | :--- | :--- |
| **System & Setup** | `GET state`, `GET overview`, `GET models`, `POST setup/check` | Query/Body optional; Response: `StateView`, `OverviewView`, `ModelCatalog` | Master instance health, load metrics, model catalog, setup status probes (`[src/app/api.ts:21-42]()`). |
| **Search & Sources** | `GET search`, `GET sources`, `POST sources/:id/labels`, `GET settings`, `PUT settings/:block` | Query `q`, body `{ value, revision }` | Global search across threads/tickets, source status, label sync, and block settings (`[src/app/api.ts:23-38]()`). |
| **Threads & Triggers** | `GET threads`, `GET threads/:key`, `POST threads/:key/unsubscribe`, `POST triggers/:id/requeue` | Paged filters, message key paths | Thread subscription management, inbox thread inspection, and trigger requeuing (`[src/app/api.ts:27-30]()`). |
| **Decisions & History** | `GET decisions`, `POST decisions/:id/dismiss`, `GET policy/history`, `POST policy-sync/:id` | Filter windows, pagination | Evaluation decision history, audit logs, and policy synchronization (`[src/app/api.ts:31-40]()`). |
| **Tickets & Executor** | `GET tickets`, `GET tickets/:id`, `POST tickets/:id/retry`, `POST tickets/:id/stop`, `POST executor/pause` | Worker load, session states, retry/stop controls | Ticket stage inspection, worker intervention, and executor throttling (`[src/app/api.ts:33-37]()`). |
| **Prompts** | `GET prompts`, `PUT prompts`, `POST prompts/preview` | Body `{ config, baseRevision }` | Versioned prompt configuration editing, revision history, and live previews (`[src/app/api.ts:43-45]()`). |

Sources: `[src/app/api.ts:20-46]()`

---

## HTTP Server Implementation (`src/app/http.ts`)

The server is registered onto the host webserver via `registerHttp`, binding handlers under the `/orchestrator/api/` prefix (`[src/app/http.ts:31-74]()`). The host capabilities are defined by the `HttpHost` interface (`[src/app/http.ts:31-56]()`).

### Request Processing & Security Guards
Incoming requests undergo strict security and content checks before reaching domain handlers:
1. **Payload Parsing**: `readBody` reads incoming chunks up to a strict limit of 128 KiB (`[src/app/http.ts:62-71]()`), throwing a `RouteError(400)` if the limit is exceeded or JSON parsing fails.
2. **Same-Origin Enforcement**: `sameOrigin` validates that requests originate exclusively from the loopback interface (`127.0.0.1` or `localhost`), carry the `x-orchestrator-request: 1` header, and match the expected `origin` header (`[src/app/http.ts:75-79]()`, `[tests/http.spec.ts:70-81]()`).

```mermaid
graph TD
    IncomingReq["IncomingMessage req"] --> HostCheck["sameOrigin(req, port)"]
    HostCheck -->|Fail| Forbidden["return 403 Forbidden"]
    HostCheck -->|Success| BodyParse["readBody(req, 128KB)"]
    BodyParse -->|Invalid JSON| BadReq["throw new RouteError(400)"]
    BodyParse -->|Valid JSON| RouteHandler["Route Handler / stateView()"]
    RouteHandler --> ResponseSerializer["json(res, status, value)"]

    style IncomingReq fill:none,stroke:#000,stroke-width:2px
    style HostCheck fill:none,stroke:#000,stroke-width:2px
    style Forbidden fill:none,stroke:#000,stroke-width:2px
    style BodyParse fill:none,stroke:#000,stroke-width:2px
    style BadReq fill:none,stroke:#000,stroke-width:2px
    style RouteHandler fill:none,stroke:#000,stroke-width:2px
    style ResponseSerializer fill:none,stroke:#000,stroke-width:2px
```
Sources: `[src/app/http.ts:62-79]`, `[tests/http.spec.ts:70-81]()`

### Error Translation Cascade (`failure`)

Domain errors thrown during API execution are caught by `failure()` and translated into standard HTTP status codes and structured diagnostic JSON payloads (`[src/app/http.ts:80-91]()`):

```mermaid
graph TD
    DomainError["Exception caught in failure(error)"] --> ErrorType{{"Check Error Instance"}}
    ErrorType -->|z.ZodError| Zod["return 400 + issues[]"]
    ErrorType -->|SetupError| Setup["return 400 + setup problem payload"]
    ErrorType -->|RouteError| Route["return status + message"]
    ErrorType -->|UserError| User["return 404/400 + user error code & values"]
    ErrorType -->|SettingsConflict / PromptConflict| Conflict["return 409 + conflict details"]
    ErrorType -->|Generic Error| ServerErr["return 500 Internal Server Error"]

    style DomainError fill:none,stroke:#000,stroke-width:2px
    style ErrorType fill:none,stroke:#000,stroke-width:2px
    style Zod fill:none,stroke:#000,stroke-width:2px
    style Setup fill:none,stroke:#000,stroke-width:2px
    style Route fill:none,stroke:#000,stroke-width:2px
    style User fill:none,stroke:#000,stroke-width:2px
    style Conflict fill:none,stroke:#000,stroke-width:2px
    style ServerErr fill:none,stroke:#000,stroke-width:2px
```
Sources: `[src/app/http.ts:80-91]`, `[tests/http.spec.ts:28-53]()`

---

## Client API Contract and Polling (`src/client/api.ts`)

The management panel interacts with the HTTP API via typed helper functions implemented in `[src/client/api.ts:1-117]()`.

### The `caller` and `api` Clients
* `api<T>()`: Executes `fetch` against `/orchestrator/api/${path}`, injects the `x-orchestrator-request: 1` header, parses JSON responses, and translates non-ok HTTP statuses into structured `ApiError` instances (`[src/client/api.ts:32-58]()`).
* `ApiError`: Extends `Error` to encapsulate HTTP status codes, validation issues, setup problems, user error details, and an `unreachable` flag set when the host server is completely down (`[src/client/api.ts:16-24]()`).
* `caller()`: Generates a type-safe router function matching keys from the `Api` interface to concrete URL path interpolation and query string serialization (`[src/client/api.ts:108-117]()`).

### Visibility-Aware Polling (`usePoll`)
The `usePoll` hook continuously synchronizes panel views with backend state (`[src/client/api.ts:67-97]()`):
* Serializes concurrent fetch requests using a promise queue (`[src/client/api.ts:76-88]()`).
* Compares incoming data with previous state via `same()` to avoid unnecessary React re-renders (`[src/client/api.ts:61, 81]()`).
* Implements exponential/hidden backoff: multiplies the polling interval by `HIDDEN_FACTOR` (6x) when `document.hidden` is true (`[src/client/api.ts:60, 85]()`).

```mermaid
graph TD
    CallerFn["caller(messages) route call"] --> ApiFetch["api() fetch('/orchestrator/api/...')"]
    ApiFetch --> HttpRoute["registerHttp route handler in src/app/http.ts"]
    HttpRoute --> EngineStore["Store and Engine Execution"]
    HttpRoute -->|Response JSON| ApiFetch
    ApiFetch -->|Parsed Data or ApiError| UsePoll["usePoll hook syncs React View state"]

    style CallerFn fill:none,stroke:#000,stroke-width:2px
    style ApiFetch fill:none,stroke:#000,stroke-width:2px
    style HttpRoute fill:none,stroke:#000,stroke-width:2px
    style EngineStore fill:none,stroke:#000,stroke-width:2px
    style UsePoll fill:none,stroke:#000,stroke-width:2px
```
Sources: `[src/app/api.ts:1-53]`, `[src/client/api.ts:32-117]`, `[src/app/http.ts:31-74]()`

---

# Page: Agent Sessions, Tools, and Prompts

# Agent Sessions, Tools, and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/004-prompts.md](docs/004-prompts.md)
- [src/app/context.ts](src/app/context.ts)
- [src/app/prompts.ts](src/app/prompts.ts)
- [src/app/sessions.ts](src/app/sessions.ts)

</details>



This section provides an overview of how the orchestration engine constructs, decorates, and governs DeepSeek Harness (DSH) sessions for both the master orchestrator and worker executors. The system separates responsibilities strictly: the orchestrator handles routing, intake evaluation, and ticket management without blocking or executing heavy code, while isolated worker sessions handle ticket execution, verification, and code changes under strict tool and environment constraints [src/app/sessions.ts:93-106].

For deeper technical details, refer to the child pages:
- [Prompt Assembly](#4.1) — Details on `src/app/prompts.ts`, context building, Markdown sources (`prompts/`), role models, and skill files.
- [Tool Surface](#4.2) — Details on main-session and executor-session tools, the tool framework, execution budgets, and contract tests.
- [Prompt Editing in the Panel](#4.3) — Details on `src/client/prompts.tsx`, revisions, and prompt draft validations.

---

## Overview of Agent Sessions

The `Sessions` class [src/app/sessions.ts:93-106] manages the lifecycle, prompt injection, tool registration, and message delivery for all DSH agent sessions. Sessions are initialized using specific agent presets—`ROUTER_PRESET` for the orchestrator and `WORKER_PRESET` for worker executors [src/app/sessions.ts:47-48]. 

The orchestrator session acts as a central router. It receives triggers and relays, processes evaluations through `MasterAssessor`, and issues assignments. Conversely, worker sessions (`DshExecutor`) run inside isolated worker slots to implement code modifications, execute shell commands, and manage background jobs using a restricted tool surface [src/app/sessions.ts:60-62].

Title: Session Construction and Prompt Composition Pipeline bridging Natural Language to Code
```mermaid
graph TD
    TeamConfig["TeamMarkdownFiles"] -->|PromptConfigSchema| PromptsFile["src/app/prompts.ts"]
    PromptsFile -->|builtInParts| ContextFiles["src/app/context.ts"]
    ContextFiles -->|SessionsHost| SessionsEngine["src/app/sessions.ts:Sessions"]
    SessionsEngine --> OrchestratorSession["OrchestratorSession:ROUTER_PRESET"]
    SessionsEngine --> WorkerSession["WorkerSession:WORKER_PRESET"]
```
Sources: `src/app/prompts.ts:35-70`, `src/app/context.ts:6-19`, `src/app/sessions.ts:47-106`

---

## 4.1 Prompt Assembly

The prompt assembly engine manages versioned role prompts, behavioral guidelines, and operational skills independently of access controls [src/app/prompts.ts:1-2]. Teams can override designated parts while the system preserves core functional guardrails enforced by code [docs/004-prompts.md:36].

The system prompt is assembled dynamically from modular parts including shared instructions, team sections (`communication`, `scope`, `delivery`), role-specific guidance (`dispatch` for orchestrators, `work` for workers), admissions policies, and environment variables [docs/004-prompts.md:46-56].

For details, see [Prompt Assembly](#4.1).

Sources: `src/app/prompts.ts:1-84`, `docs/004-prompts.md:1-82`

---

## 4.2 Tool Surface and Execution Guards

DSH sessions are provisioned with distinct tool surfaces depending on their execution context. Worker sessions are constrained to `WORK_TOOLS` (file manipulation, search, shell execution, web fetching, skills, and subagents) while excluding profile-altering or user-prompting tools [src/app/sessions.ts:60-62].

To prevent the orchestrator from stalling intake evaluations and routing, the `noWait` guard inspects tool calls such as `bash` or `job_output` [src/app/sessions.ts:77-86]. It intercepts long timeouts, sleep commands, or excessive wait durations, forcing the session to end its turn instead of blocking new candidates [src/app/sessions.ts:77-86].

Title: Tool Surface Enforcement and noWait Guard
```mermaid
graph TD
    ToolReq["ToolCallRequest"] --> GuardFunc["src/app/sessions.ts:noWait()"]
    GuardFunc -->|SleepOrLongTimeout| RefuseCall["RefuseOrReturnNoWait"]
    GuardFunc -->|JobOutputWaitExceeded| RefuseCall
    GuardFunc -->|ValidToolCall| AllowedTools["src/app/sessions.ts:WORK_TOOLS"]
```
Sources: `src/app/sessions.ts:60-86`

For details, see [Tool Surface](#4.2).

---

## 4.3 Prompt Editing in the Panel

The management panel exposes interfaces for editing prompt configurations, reviewing revision histories, and validating prompt drafts against schema constraints [src/app/prompts.ts:35-38]. Edits made in the panel are durably stored and checked against built-in base parts to track upgrades and surface differences [docs/004-prompts.md:40].

For details, see [Prompt Editing in the Panel](#4.3).

Sources: `src/app/prompts.ts:29-41`, `docs/004-prompts.md:38-42`

---

# Page: Prompt Assembly

# Prompt Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/004-prompts.md](docs/004-prompts.md)
- [locale/en.json](locale/en.json)
- [locale/zh.json](locale/zh.json)
- [prompts/dispatch.md](prompts/dispatch.md)
- [prompts/handoff-orchestrator.md](prompts/handoff-orchestrator.md)
- [prompts/handoff-worker.md](prompts/handoff-worker.md)
- [prompts/handoff.md](prompts/handoff.md)
- [prompts/orchestrator.md](prompts/orchestrator.md)
- [prompts/replies.md](prompts/replies.md)
- [prompts/shared.md](prompts/shared.md)
- [prompts/team/communication.md](prompts/team/communication.md)
- [prompts/team/delivery.md](prompts/team/delivery.md)
- [prompts/team/scope.md](prompts/team/scope.md)
- [prompts/work.md](prompts/work.md)
- [prompts/worker.md](prompts/worker.md)
- [src/app/context.ts](src/app/context.ts)
- [src/app/prompts.ts](src/app/prompts.ts)
- [src/app/role-models.ts](src/app/role-models.ts)
- [src/app/skill-files.ts](src/app/skill-files.ts)
- [tests/role-models.spec.ts](tests/role-models.spec.ts)

</details>



## Overview and Scope

The prompt assembly subsystem manages versioned role prompts, behavioral guidelines, operational policies, and bundled skills independently of repository access settings or user configuration. It loads foundational Markdown files from the `prompts/` directory, merges them with team-editable overrides, injects dynamic runtime state (such as execution environments and active policy rules), and provisions sessions for both orchestrator and worker roles within DeepSeek Harness (DSH).

Sources: [src/app/prompts.ts:1-12](), [src/app/context.ts:1-25](), [docs/004-prompts.md:1-8]().

---

## Markdown Sources and Core Context Structure

The orchestrator and worker agents derive their behavioral models from version-controlled Markdown source files located under the `prompts/` directory. These files are loaded at runtime by `src/app/context.ts` using `promptFile()` and exposed as immutable string constants or configuration maps.

```mermaid
graph TD
    subgraph "Natural Language Space"
        P1["prompts/shared.md"]
        P2["prompts/orchestrator.md"]
        P3["prompts/worker.md"]
        P4["prompts/dispatch.md"]
        P5["prompts/work.md"]
        P6["prompts/team/*.md"]
    end

    subgraph "Code Entity Space"
        C1["src/app/context.ts : sharedPrompt"]
        C2["src/app/context.ts : masterPrompt"]
        C3["src/app/context.ts : workerPrompt"]
        C4["src/app/context.ts : guides.dispatch"]
        C5["src/app/context.ts : guides.work"]
        C6["src/app/context.ts : teamDefaults"]
        P7["src/app/prompts.ts : builtInParts()"]
    end

    P1 --> C1
    P2 --> C2
    P3 --> C3
    P4 --> C4
    P5 --> C5
    P6 --> C6
    C1 --> P7
    C2 --> P7
    C3 --> P7
    C4 --> P7
    C5 --> P7
    C6 --> P7
```
*Figure 1: Mapping natural language prompt markdown sources to code entities in `src/app/context.ts` and `src/app/prompts.ts`.*

Sources: [src/app/context.ts:6-24](), [src/app/prompts.ts:55-70](), [docs/004-prompts.md:5-17]().

---

## Team Sections, Schemas, and Overrides

Teams can customize specific operational aspects of the agent harness by providing overrides for designated team sections and built-in system parts. The three editable team sections are communication rules (`communication`), ticket scope boundaries (`scope`), and delivery requirements (`delivery`) [src/app/prompts.ts:14-17](), [docs/004-prompts.md:5-15]().

The configuration is validated using strict Zod schemas:

- `TEAM_SECTIONS`: Restricts team configuration to `communication`, `scope`, and `delivery` [src/app/prompts.ts:14]().
- `SkillNameSchema`: Validates custom skill names using regex `SKILL_NAME = /^[a-z][a-z0-9-]*$/` and checks against built-in skill collision [src/app/prompts.ts:18-22]().
- `PromptConfigSchema`: Enforces the shape of prompt settings, ensuring required sections and optional overrides conform to `OverrideSchema` [src/app/prompts.ts:35-38]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        S1["src/app/prompts.ts : TEAM_SECTIONS"]
        S2["src/app/prompts.ts : PromptConfigSchema"]
        S3["src/app/prompts.ts : builtInParts()"]
        S4["src/app/prompts.ts : builtIn()"]
    end

    subgraph "Data Processing"
        V1["Validate team config input"]
        V2["Lookup override table"]
        V3["Fallback to built-in part text"]
    end

    S1 --> V1
    S2 --> V1
    V1 --> S3
    S3 --> V2
    V2 --> S4
```
*Figure 2: Validation and override resolution flow mapping `PromptConfigSchema` and `builtInParts()`.*

Sources: [src/app/prompts.ts:13-38](), [src/app/prompts.ts:55-78](), [docs/004-prompts.md:18-43]().

---

## Context Building and Variable Injection

Dynamic system state—such as execution environment variables, policy versions, accept modes, and enabled rules—is injected into templates via placeholder substitution. 

The prompt assembly engine maintains a template filling utility `fill()` that replaces bracketed tokens in a single pass without re-evaluating nested placeholders [src/app/prompts.ts:80-81]().

```typescript
// Example placeholder structure in builtInParts()
'runtime/environment': { 
  roles: BOTH, 
  text: `${ENVIRONMENT_HEADING}\n{variables}`, 
  placeholders: ['{variables}'] 
}
```
[src/app/prompts.ts:64]()

The environment section formats system variables using `environmentSection(config, variables)` [src/app/prompts.ts:83-84](). Similarly, policy sections inject active rules and admission states dynamically on every model request [docs/004-prompts.md:59]().

Sources: [src/app/prompts.ts:79-84](), [src/app/context.ts:28-33](), [docs/004-prompts.md:44-64]().

---

## Role Models and Skill Integration

Skills and role models define specialized capabilities loaded dynamically by the orchestrator and worker sessions. Built-in skills like Feishu and GitHub integrations are registered with the prefix defined by `SKILL_PREFIX` (`dsh-superagent-`) [src/app/prompts.ts:19-20]() to prevent namespace collisions.

- `src/app/role-models.ts`: Defines role-specific configuration constraints and model parameters.
- `src/app/skill-files.ts`: Loads bundled skill definitions (`bundledSkills`) and maps source documentation [src/app/context.ts:2]().
- `transcriptEntry(event)`: Cleans session events by filtering out reasoning blocks and unneeded metadata for transcript projections [src/app/context.ts:28-33]().

Sources: [src/app/prompts.ts:18-22](), [src/app/context.ts:2-15](), [src/app/context.ts:28-33]().

---

# Page: Tool Surface

# Tool Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/subscriptions.md](prompts/subscriptions.md)
- [src/app/cards.ts](src/app/cards.ts)
- [src/app/notices.ts](src/app/notices.ts)
- [src/app/resources.ts](src/app/resources.ts)
- [src/app/tools/executor.ts](src/app/tools/executor.ts)
- [src/app/tools/main.ts](src/app/tools/main.ts)
- [src/app/tools/tool.ts](src/app/tools/tool.ts)
- [src/app/views/threads.ts](src/app/views/threads.ts)
- [src/app/views/tickets.ts](src/app/views/tickets.ts)
- [tests/cards.spec.ts](tests/cards.spec.ts)
- [tests/fixtures/panel-server.ts](tests/fixtures/panel-server.ts)
- [tests/model-surface.spec.ts](tests/model-surface.spec.ts)
- [tests/prompts.spec.ts](tests/prompts.spec.ts)
- [tests/tools.spec.ts](tests/tools.spec.ts)

</details>



This page covers the tool framework, main-session tools, executor-session tools, paginated resource read grammars, operational budgets, and model-surface contract tests implemented in `dsh-superagent-prototype`.

---

## 1. Tool Framework and Primitives

The superagent tool framework defines a typed interface wrapping Zod schemas for LLM-driven agent interactions. Defined in `src/app/tools/tool.ts`, a `Tool` encapsulates a name, description, Zod schema `S`, and an asynchronous execution callback [src/app/tools/tool.ts:6-11]().

```typescript
export interface Tool<S extends z.ZodType = z.ZodType> {
  name: string
  description: string
  schema: S
  execute: (args: z.infer<S>, signal: AbortSignal) => Promise<unknown>
}
```

The helper `tool()` enforces type safety during tool registration [src/app/tools/tool.ts:13](). Shared validation constants like `AcknowledgementSchema` constrain human-facing acknowledgements to strict word counts via `IM_WORDS` text utility boundaries [src/app/tools/tool.ts:16-17]().

Title: Tool Framework Data Flow
```mermaid
graph TD
    LLMCall["LLM Model Call"] -->|JSON Arguments| ZodValidation["Zod Schema Validation<br/>src/app/tools/tool.ts"]
    ZodValidation -->|Parsed Typed Args| ToolExec["Tool Execution Callback<br/>execute()"]
    ToolExec --> EngineCommand["Engine Domain Command / Store Mutator"]
    
    style LLMCall fill:none,stroke:#000,stroke-width:1px
    style ZodValidation fill:none,stroke:#000,stroke-width:1px
    style ToolExec fill:none,stroke:#000,stroke-width:1px
    style EngineCommand fill:none,stroke:#000,stroke-width:1px
```

Sources: [src/app/tools/tool.ts:1-35]()

---

## 2. Main Session Tools

Main Session tools allow the orchestrator agent to govern event intake, route candidates, update system prompts, and manage global settings. These tools are defined in `src/app/tools/main.ts` [src/app/tools/main.ts:1]().

### Routing and Decision Engine Integration
The `orchestrator_route` tool processes batches of candidates via `RouteItemSchema`, which validates actions such as `accept`, `attach`, `ignore`, or `stop` [src/app/tools/main.ts:47-56](). 

Each item is checked against `FIELDS`, ensuring that required parameters (like `ticket_id` for `attach`/`stop`, or `acknowledgement` and `title` for `accept`) are present and within boundary lengths (e.g., titles under 200 characters, reasons under 500 characters) [src/app/tools/main.ts:61-82]().

Title: Main Session Routing Natural Language to Code Entity Mapping
```mermaid
graph TD
    NaturalLanguageSpace["Natural Language Prompt Space"] -->|LLM Tool Call| RouteTool["orchestrator_route in src/app/tools/main.ts"]
    RouteTool -->|Zod Validation| RouteItemSchema["RouteItemSchema & FIELDS"]
    RouteItemSchema -->|Executes Domain Action| EngineDecide["EngineForMainSession decide() / attach()"]
    EngineDecide -->|Schedules Pass| RequestPass["requestPass()"]

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style RouteTool fill:none,stroke:#000,stroke-width:1px
    style RouteItemSchema fill:none,stroke:#000,stroke-width:1px
    style EngineDecide fill:none,stroke:#000,stroke-width:1px
    style RequestPass fill:none,stroke:#000,stroke-width:1px
```

Sources: [src/app/tools/main.ts:1-99]()

---

## 3. Executor Session Tools

Executor Session tools run within isolated worker runtimes (`src/executor/dsh.ts`), enabling a worker session to read context, acknowledge human prompts, manage thread relationships, and report status. They are constructed via `executorTools()` in `src/app/tools/executor.ts` [src/app/tools/executor.ts:1-23]().

### Key Executor Tools
* **`orchestrator_read`**: Reads paginated ticket-scoped resources through `readResource()` [src/app/tools/executor.ts:26-27]().
* **`orchestrator_ack`**: Posts an immediate human-facing acknowledgement before performing substantial execution steps [src/app/tools/executor.ts:28-39]().
* **`orchestrator_thread_unrelated`**: Drops tracking on an attached thread that is irrelevant to the active ticket [src/app/tools/executor.ts:42-49]().
* **`orchestrator_thread_follow`**: Follows a related issue or pull request for context without granting execution authority [src/app/tools/executor.ts:51-64]().
* **`orchestrator_trigger_handback`**: Returns out-of-scope requests to the main orchestrator for reassessment [src/app/tools/executor.ts:66-73]().
* **`orchestrator_report`**: Reports progress updates, blockers, completion states, or PR links, triggering atomic state updates and session relays [src/app/tools/executor.ts:75-103]().

Title: Executor Session Report Natural Language to Code Entity Mapping
```mermaid
graph TD
    WorkerModelSpace["Worker Agent Model Space"] -->|Calls Report Tool| ReportTool["orchestrator_report in src/app/tools/executor.ts"]
    ReportTool -->|Validates Active Ticket| LiveTicket["liveTicket() check"]
    LiveTicket -->|Atomic Commit| StoreAtomic["Store.atomic() & EngineForExecutor.report()"]
    StoreAtomic -->|Relays Message| SessionRelay["Sessions.relay()"]

    style WorkerModelSpace fill:none,stroke:#000,stroke-width:1px
    style ReportTool fill:none,stroke:#000,stroke-width:1px
    style LiveTicket fill:none,stroke:#000,stroke-width:1px
    style StoreAtomic fill:none,stroke:#000,stroke-width:1px
    style SessionRelay fill:none,stroke:#000,stroke-width:1px
```

Sources: [src/app/tools/executor.ts:1-105]()

---

## 4. Resource Read Grammar and Budgets

Resource reading across both sessions relies on `readTool` and `readResource`, which expose a constrained grammar for inspecting system state, settings, prompts, tickets, and thread histories [src/app/resources.ts:1-58]().

### Operational Budgets and Pagination
* **Resource Descriptors**: Defined in `RESOURCES` under `src/app/resources.ts`, controlling which entities are available to orchestrator and worker sessions (`executor?: true`) [src/app/resources.ts:24-55]().
* **Text Limits**: Text resources are sliced using `textPage()` to maintain bounded payload sizes [src/app/cards.ts:88-92]().
* **Item Pagination**: List resources use `list()` enforcing default page sizes and upper bounds [src/app/resources.ts:88-92]().
* **Offset Navigation**: Callers traverse sequential resource chunks via `next_offset` and `next_resource` metadata [src/app/tools/executor.ts:26-27]().

Sources: [src/app/resources.ts:1-95](), [src/app/cards.ts:88-92]()

---

## 5. Model Surface Contract Tests and Verification

Tool interfaces, validation rules, system prompts, skills, and session inputs are verified by comprehensive test suites under `tests/tools.spec.ts` and `tests/model-surface.spec.ts` [tests/tools.spec.ts:1-86](), [tests/model-surface.spec.ts:1-4]().

### Verification Suites
* **Role Budgets**: `BUDGET` enforces combined character limits for system prompts and tool definitions per role (orchestrator: 59,000; worker: 40,500) [tests/model-surface.spec.ts:37-40]().
* **Resource Routing**: Asserts correct resource scoping and filtering constraints for `orchestrator_read` [tests/tools.spec.ts:19-57]().
* **Prompt Overrides**: Validates prompt override schemas and handles schema error rejections [tests/tools.spec.ts:59-86]().
* **Settings Boundaries**: Enforces strict settings block boundaries and revision increments [tests/tools.spec.ts:35-44]().

Sources: [tests/tools.spec.ts:1-86](), [tests/model-surface.spec.ts:1-40]()

---

# Page: Prompt Editing in the Panel

# Prompt Editing in the Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/prompt-config.ts](src/client/prompt-config.ts)
- [src/client/prompts.tsx](src/client/prompts.tsx)
- [tests/panel-prompts.spec.tsx](tests/panel-prompts.spec.tsx)
- [tests/prompt-config.spec.ts](tests/prompt-config.spec.ts)

</details>



This page details the implementation of prompt editing, revision management, validation, and optimistic draft handling within the DeepSeek Superagent management panel, centered around `src/client/prompts.tsx`, `src/client/prompt-config.ts`, and the draft hook infrastructure.

---

## 1. Component Structure and Editor Views

The prompt settings interface is anchored by `PromptsPage`, which fetches initial prompt view payloads via `GET prompts` and delegates rendering to `PromptsEditor` [src/client/prompts.tsx:20-27](). 

The editor manages three primary tabs [src/client/prompts.tsx:13, 54-55]():
* `edit`: Section-by-section and skill-by-skill navigator (`PromptSections`) allowing targeted modifications of team rules, built-in prompt parts via overrides, and custom team skills [src/client/prompts.tsx:61, 70-101]().
* `full`: Composed prompt preview showing all parts in the exact execution order read by the session, complete with live line-level diffing against saved versions or defaults [src/client/prompts.tsx:62]().
* `history`: Historical revision browser allowing rollbacks or loading past configurations into the active draft [src/client/prompts.tsx:63-64]().

```mermaid
graph TD
    PromptsPage["PromptsPage"] -->|"GET prompts"| PromptsEditor["PromptsEditor"]
    PromptsEditor --> PromptSections["PromptSections"]
    PromptsEditor --> FullPrompt["FullPrompt"]
    PromptsEditor --> PromptHistory["PromptHistory"]
    PromptsEditor --> SaveBar["SaveBar"]
    PromptSections -->|"onEdit"| UseDraft["useDraft"]
    FullPrompt -->|"onEdit"| UseDraft
    PromptHistory -->|"onLoad"| UseDraft
    UseDraft -->|"PUT prompts"| BackendServer["BackendServer"]
```
Sources: `src/client/prompts.tsx:20-68`

---

## 2. Optimistic Draft State and Three-Way Merging

Prompt edits are managed optimistically via the `useDraft` hook and state machine, which persists drafts locally and resolves concurrent remote modifications using revision tracking [src/client/prompts.tsx:32-38]().

### Draft Lifecycle and Actions

When a remote revision arrives while local edits are pending, the editor handles version conflicts by rebasing the draft section by section rather than as an atomic block [tests/panel-prompts.spec.tsx:33-43](). Users can save, discard, or review diffs against saved versions or defaults [src/client/prompts.tsx:65-66]().

```mermaid
graph TD
    Clean["clean"] -->|"edit action"| Editing["editing"]
    Editing -->|"submit action"| Saving["saving"]
    Saving -->|"saved action"| Awaiting["awaitingRevision"]
    Awaiting -->|"revision matches sent"| Clean
    Editing -->|"revision mismatch"| Conflict["editing with conflict notice"]
    Conflict -->|"edit or discard"| Clean
```
Sources: `src/client/prompts.tsx:32-67`, `tests/panel-prompts.spec.tsx:33-43`

---

## 3. Configuration Helpers, Overrides, and Validation

Prompt parsing, section resolution, and diff computations are implemented as pure functions in `src/client/prompt-config.ts`.

### Key Functions and Modules
* `sectionText(config, name)`: Resolves text for team sections, skills (`skill/<name>`), or built-in overrides (`part/<key>`) [src/client/prompt-config.ts:13-16]().
* `withOverride(config, part, text, rebase)`: Manages built-in part overrides, tracking the base text it was edited from and pruning overrides that match the built-in default [src/client/prompt-config.ts:30-34]().
* `changedSections(config, saved)`: Computes the exact set of modified sections, skills, and rebased overrides [src/client/prompt-config.ts:43-46]().
* `skillNameFree(name, config, view)`: Validates new team skill names against built-in constraints and existing identifiers [src/client/prompt-config.ts:49-50]().
* `lineDiff(before, after)`: Computes line-by-line diffs, automatically folding runs of more than four unchanged lines [src/client/prompt-config.ts:57-78]().

```mermaid
graph TD
    PromptConfigModel["PromptConfig"] -->|"sectionText"| SectionResolver["sectionText"]
    PromptConfigModel -->|"withOverride"| OverrideManager["withOverride"]
    PromptConfigModel -->|"changedSections"| DiffCalculator["changedSections"]
    PromptConfigModel -->|"lineDiff"| FoldedDiff["lineDiff"]
    PromptConfigModel -->|"skillNameFree"| NameValidator["skillNameFree"]
```
Sources: `src/client/prompt-config.ts:1-78`, `tests/prompt-config.spec.ts:1-38`

---

## 4. End-to-End Data Flow: Natural Language Space to Code Entity Space

The following diagrams bridge user panel interactions in the natural language prompt domain to the underlying client and server code entities.

### Natural Language UI to Client State

```mermaid
graph TD
    UserPromptInput["UserTextAreaInput"] -->|"types text"| PromptBody["PromptBodyText"]
    PromptBody -->|"event dispatch"| PromptsEditor["PromptsEditor"]
    PromptsEditor -->|"invoke action"| UseDraftHook["useDraft"]
    UseDraftHook -->|"persist state"| SessionStorage["sessionStorage"]
    PromptsEditor -->|"helper call"| WithOverride["withOverride"]
    WithOverride -->|"update config"| PromptConfigStruct["PromptConfig"]
    PromptsEditor -->|"HTTP request"| CallPUT["call('PUT prompts')"]
```
Sources: `src/client/prompts.tsx:34-38`, `src/client/prompt-config.ts:30-34`

### Configuration Diffing and Validation Pipeline

```mermaid
graph TD
    SavedConfig["saved: PromptConfig"] -->|"diff input"| ChangedSectionsFn["changedSections"]
    DraftConfig["config: PromptConfig"] -->|"diff input"| ChangedSectionsFn
    ChangedSectionsFn -->|"returns modified list"| PromptsEditorView["PromptsEditor"]
    NewSkillInput["UserInput: skillName"] -->|"validation check"| SkillNameFreeFn["skillNameFree"]
    SkillNameFreeFn -->|"evaluates against view"| BuiltinCheck["view.builtin & view.skillName"]
    BuiltinCheck -->|"boolean result"| SkillAddAction["PromptSections AddHandler"]
```
Sources: `src/client/prompts.tsx:45`, `src/client/prompt-config.ts:43-50`, `tests/prompt-config.spec.ts:11-14`

---

# Page: Executor and Worker Sessions

# Executor and Worker Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/003-execution.md](docs/003-execution.md)
- [src/executor/dsh.ts](src/executor/dsh.ts)
- [tests/runtime-concurrency.spec.ts](tests/runtime-concurrency.spec.ts)

</details>



The execution tier of `dsh-superagent` is responsible for running accepted tickets as isolated DeepSeek Harness (DSH) worker sessions. Defined primarily in `src/executor/dsh.ts` and `src/executor/background.ts`, this tier bridges abstract domain decisions (such as `accept` outcomes) with concrete OS-level execution, workspace directory provisioning, tool invocation, and background job coordination.

---

## 5.1. DshExecutor and Concurrency

`DshExecutor` implements the `Executor` port (`[src/core/ports.ts:59-69]()`) to manage persistent worker sessions (`worker-<ticketId>`) and individual workspace directories [src/executor/dsh.ts:1-24](). It coordinates the full ticket execution lifecycle: launching new sessions, delivering subsequent inputs, handling transient network or model-provider failures via `transient()` [src/executor/dsh.ts:50-55](), managing worker slots, and handling process restarts or handoffs.

```mermaid
graph TD
    Engine["Engine"] -->|start/deliver| DshExecutor["DshExecutor"]
    DshExecutor -->|acquireSlot| WorkerSlots["WorkerSlots"]
    DshExecutor -->|workerSessionId| Sessions["Sessions"]
    DshExecutor -->|spawnPrepare| Subprocess["SubprocessService"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: `DshExecutor` control flow interacting with core concurrency and session primitives (`src/executor/dsh.ts`).*

> **Sources:** `[src/executor/dsh.ts:1-82]`, `[src/core/ports.ts:59-69]`, `[docs/003-execution.md:23-59]()`

For details, see [DshExecutor and Concurrency](#5.1).

---

## 5.2. Background Jobs and Subagents

Managed via `src/executor/background.ts`, worker sessions can execute long-running shell commands and delegate tasks to subagents without blocking the main event loop. Foreground shell commands automatically transition to background jobs if they exceed short time thresholds, allowing workers to receive new messages promptly [docs/003-execution.md:27-35](). 

Background work is bound by a strict time limit (`BACKGROUND_LIMIT_MS`, defaulting to 30 minutes) [src/executor/dsh.ts:32-35](), after which unresponsive shell jobs are terminated. Subagents and background tasks report their results back to the session on subsequent turns.

```mermaid
graph TD
    WorkerSession["WorkerSession"] -->|spawnShellJob| RunningJobs["runningJobs"]
    RunningJobs -->|exceedsLimit| KillJobs["killJobs"]
    RunningJobs -->|completes| WakeWorker["wakeWorker"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Background job lifecycle and time enforcement managed by `src/executor/background.ts`.*

> **Sources:** `[src/executor/background.ts:1-50]`, `[src/executor/dsh.ts:20-36]`, `[docs/003-execution.md:31-48]()`

For details, see [Background Jobs and Subagents](#5.2).

---

## 5.3. Worker Environment Isolation

Worker environments are configured using `src/infra/environment.ts`, which sets up workspace paths, environment variables (`executionRoot`, `Variable`), and tool shims (`gh`, `lark-cli`) [src/executor/dsh.ts:11-78](). Git worktrees are isolated per ticket [docs/003-execution.md:25-53](), and blocked commands are explicitly restricted to prevent unauthorized operations.

```mermaid
graph TD
    Exec["DshExecutor"] -->|runAsWorker| RunAsWorker["runAsWorker"]
    RunAsWorker -->|verifyDirectory| VerifyDirectory["verifyDirectory"]
    RunAsWorker -->|injectShims| Shims["gh/lark-cli shims"]
    RunAsWorker -->|applyEnv| Vars["Variable"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Environment isolation and setup flow handled by `src/infra/environment.ts`.*

> **Sources:** `[src/infra/environment.ts:1-60]`, `[src/executor/dsh.ts:77-80]`, `[docs/003-execution.md:63-81]()`

For details, see [Worker Environment Isolation](#5.3).

---

# Page: DshExecutor and Concurrency

# DshExecutor and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/003-execution.md](docs/003-execution.md)
- [src/executor/dsh.ts](src/executor/dsh.ts)
- [src/limits.ts](src/limits.ts)
- [tests/runtime-concurrency.spec.ts](tests/runtime-concurrency.spec.ts)

</details>



The `DshExecutor` component manages the execution tier of the orchestration engine, mapping accepted tickets to dedicated DeepSeek Harness worker sessions, managing persistent workspace directories, and regulating concurrency, background jobs, transient failures, and life-cycle handoffs.

---

## 1. Launch, Deliver, and Stop Lifecycle

Each accepted ticket is assigned an isolated workspace directory and a persistent worker session identified by `worker-<ticketId>`, generated via `workerSessionId()` [src/executor/dsh.ts:24](). The executor operates through the `Executor` port interface defined in core, handling asynchronous primitives: start, deliver, and stop.

When a ticket is accepted, the executor prepares its execution environment using variables from `ExecutorHost.environment` [src/executor/dsh.ts:77-78]() and creates a worktree-backed workspace directory named using `ticketWorktreeName()` [src/executor/dsh.ts:56-57](). If the directory requires setup, a shell prepare command runs with a 10-minute timeout limit (`PREPARE_TIMEOUT_MS`) [src/executor/dsh.ts:28]().

```mermaid
graph TD
  subgraph "src/core"
    Engine["EngineForExecutor"]
  end

  subgraph "src/executor/dsh.ts"
    Host["ExecutorHost"]
    Exec["DshExecutor"]
    Slots["WorkerSlots"]
    WId["workerSessionId()"]
    TName["ticketWorktreeName()"]
  end

  subgraph "DSH Tier"
    Session["Session worker-<ticketId>"]
    SessionManager["Sessions"]
  end

  Engine -->|"start(ticket, assignment)"| Exec
  Exec -->|"acquire()"| Slots
  Slots -->|"Ready"| Host
  WId -->|"worker-<ticketId>"| SessionManager
  TName -->|"Worktree Path"| Host
  Host -->|"ensure() & prompt()"| SessionManager
  SessionManager -->|"Session Instance"| Session

  style Engine fill:none,stroke:#000,stroke-width:1px
  style Exec fill:none,stroke:#000,stroke-width:1px
  style Slots fill:none,stroke:#000,stroke-width:1px
  style Session fill:none,stroke:#000,stroke-width:1px
```

Sources: [src/executor/dsh.ts:23-82](), [docs/003-execution.md:23-54]()

---

## 2. WorkerSlots and Concurrency Control

Concurrency across worker turns and workspace preparations is governed by the `WorkerSlots` mechanism. A ticket acquires a worker slot at the start of a launch (including directory preparation) or upon receiving an input that wakes an idle executor. It retains this slot throughout its active turn [docs/003-execution.md:56-57]().

The system enforces a maximum concurrent worker slot limit. However, human-generated inputs (such as direct text messages or explicit trigger interventions) are prioritized: they can bypass standard slot exhaustion by acquiring a reserved extra slot or taking the next available slot ahead of new queued launches [docs/003-execution.md:58-60]().

```mermaid
graph TD
  Request["Ticket Launch or Input Wake"] --> CheckSlots{"Are WorkerSlots Available?"}
  
  CheckSlots -->|"Yes"| Acquire["WorkerSlots.acquire()"]
  CheckSlots -->|"No"| CheckHuman{"fromPerson(input)"}
  
  CheckHuman -->|"Yes"| ExtraSlot["Use Reserved Extra Slot"]
  CheckHuman -->|"No"| Wait["Wait in working/queued (SLOT_WAIT_MS = 5000)"]
  
  ExtraSlot --> Acquire
  Wait --> CheckSlots
  
  Acquire --> Run["Execute Turn / Prepare Workspace"]

  style Request fill:none,stroke:#000,stroke-width:1px
  style CheckSlots fill:none,stroke:#000,stroke-width:1px
  style Acquire fill:none,stroke:#000,stroke-width:1px
  style Run fill:none,stroke:#000,stroke-width:1px
```

Sources: [tests/runtime-concurrency.spec.ts:6-10](), [src/executor/dsh.ts:35-36](), [docs/003-execution.md:56-62]()

---

## 3. Transient Retries and Backoff

Intermittent errors encountered during session prompt delivery or agent turns are intercepted by transient error detection [src/executor/dsh.ts:50-55](). The helper function `transient(error)` classifies HTTP status codes (408, 429, 5xx) and connection errors (`ECONNRESET`, `ETIMEDOUT`, `fetch failed`, etc.) as retryable.

- **Retry Limits**: Up to `TRANSIENT_TRIES` (3 attempts) are permitted [src/executor/dsh.ts:30]().
- **Backoff Timing**: Failed turns apply an initial backoff delay (`TRANSIENT_BACKOFF_MS` = 15,000 ms) before attempting recovery [src/executor/dsh.ts:30]().
- **Workspace Failures**: Workspace preparation failures throw `PrepareFailed`, which bypasses automatic transient retries to prevent corrupted checkouts from being treated as valid workspaces [src/executor/dsh.ts:40-43]().

```mermaid
graph TD
  Execution["Executor Turn / Prompt Delivery"] --> ErrorCheck{"Error Thrown?"}
  ErrorCheck -->|"No"| Success["Complete Operation"]
  ErrorCheck -->|"Yes"| Classify{"transient(error)? / PrepareFailed"}
  
  Classify -->|"PrepareFailed"| FailImmediately["Mark Ticket Failed / Terminate"]
  Classify -->|"True"| CountCheck{"Tries < TRANSIENT_TRIES (3)?"}
  Classify -->|"False"| FailImmediately
  
  CountCheck -->|"Yes"| Backoff["Wait TRANSIENT_BACKOFF_MS (15000ms)"]
  CountCheck -->|"No"| MaxExceeded["Exhausted Retries: Fail Assignment"]
  
  Backoff --> Execution

  style Execution fill:none,stroke:#000,stroke-width:1px
  style ErrorCheck fill:none,stroke:#000,stroke-width:1px
  style Classify fill:none,stroke:#000,stroke-width:1px
  style Backoff fill:none,stroke:#000,stroke-width:1px
```

Sources: [src/executor/dsh.ts:28-55](), [docs/003-execution.md:11-12]()

---

## 4. Handoff, Shutdown, and Resume After Restart

When an agent turn ends with background shell jobs or subagents still running, the ticket maintains its worker slot without triggering a waiting report [docs/003-execution.md:32-34](). Background work is constrained by `BACKGROUND_LIMIT_MS` (30 minutes), after which active shell jobs are terminated and the ticket is marked waiting [src/executor/dsh.ts:32](), [docs/003-execution.md:35-36]().

### Handoff and Shutdown
- **Human Handoff**: Review-ready reports or blocking questions immediately release the worker slot back to the pool [docs/003-execution.md:37]().
- **Graceful Stop**: Stopping the orchestration engine triggers `SHUTDOWN_STOP_MS` (10,000 ms) to allow active worker background processes to settle before process termination [src/executor/dsh.ts:34](), [docs/003-execution.md:43-45]().
- **Restart Recovery**: Uncommitted inputs and queued effect states preserved in the SQLite store allow interrupted assignments to resume safely upon system restart [docs/003-execution.md:43-45]().

```mermaid
graph TD
  TurnEnd["Agent Turn Ends"] --> HasBackground{"runningJobs() / subagents active?"}
  
  HasBackground -->|"Yes"| RetainSlot["Retain Worker Slot (Up to BACKGROUND_LIMIT_MS)"]
  HasBackground -->|"No"| ReleaseSlot["Release Slot / Report Waiting"]
  
  RetainSlot --> TimerCheck{"Exceeds BACKGROUND_LIMIT_MS (30m)?"}
  TimerCheck -->|"Yes"| KillJobs["stopBackground() / killJobs() & Report"]
  TimerCheck -->|"No"| JobComplete["collectJob() / Wake Worker"]

  style TurnEnd fill:none,stroke:#000,stroke-width:1px
  style HasBackground fill:none,stroke:#000,stroke-width:1px
  style RetainSlot fill:none,stroke:#000,stroke-width:1px
  style TimerCheck fill:none,stroke:#000,stroke-width:1px
```

Sources: [src/executor/dsh.ts:20-34](), [docs/003-execution.md:31-48]()

---

# Page: Background Jobs and Subagents

# Background Jobs and Subagents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/executor/background.ts](src/executor/background.ts)
- [tests/background.spec.ts](tests/background.spec.ts)

</details>



This page details the background jobs and subagents subsystem implemented in `src/executor/background.ts`. It covers how DeepSeek Harness (DSH) worker sessions manage long-running shell jobs (`ctx.jobs`) and hierarchical child subagents (`ctx.subagents`), how they keep workers active after a primary turn concludes, and the mechanics of cleanup, timeouts, and process teardown.

---

## 1. Subsystem Architecture & Core Interfaces

The background work management layer interacts directly with DSH context services. It defines internal abstractions for job registries and subagent orchestration:

- **`Jobs` interface**: Manages shell jobs owned by a session. Provides methods to `list` jobs, `wait` for completion with a timeout, `kill` a job, and subscribe to job lifecycle events (`settled`, `removed`) [src/executor/background.ts:10-15]().
- **`Subagents` interface**: Manages hierarchical child agents spawned by a parent session. Provides `waitForChildren`, `listChildren`, and `drainChildren` [src/executor/background.ts:16-21]().

```mermaid
graph TD
  subgraph "Natural_Language_Space"
  NL_Jobs["ShellJobManagement"]
  NL_Subagents["SubagentOrchestration"]
  end

  subgraph "Code_Entity_Space"
  BG["src/executor/background.ts"]
  JobsInterface["Jobs Interface (ctx.jobs)"]
  SubagentsInterface["Subagents Interface (ctx.subagents)"]
  UntilQuiet["untilQuiet(ctx, agent, signal, except)"]
  KillJobs["killJobs(ctx, sessionId, reason, except)"]
  end

  NL_Jobs --> JobsInterface
  NL_Subagents --> SubagentsInterface
  BG --> JobsInterface
  BG --> SubagentsInterface
  BG --> UntilQuiet
  BG --> KillJobs

  JobsInterface -->|"list(), wait(), kill(), events.subscribe()"| DSHJobRegistry["DSH Job Registry"]
  SubagentsInterface -->|"waitForChildren(), drainChildren()"| DSHSubagentRegistry["DSH Subagents"]
```
*Figure 1: Architectural relationship bridging natural language concepts to code entities in `src/executor/background.ts`.*

Sources: `src/executor/background.ts:1-21`

---

## 2. Waiting Mechanics and Quiet State (`untilQuiet`)

When a worker session's turn ends, it may still have background processes running. Rather than prematurely reporting the ticket as waiting, the executor enters a monitoring loop using `untilQuiet` [src/executor/background.ts:96-104]().

### Key Functions
- `until<T>(work, signal, ms)`: Races a promise against an abort signal and an optional timeout timer, ensuring unref'd timers don't leak process lifetimes [src/executor/background.ts:36-44]().
- `runningJobs(ctx, sessionId, except)`: Filters active shell jobs owned by the session, mapping them to stable names using the first line of their labels [src/executor/background.ts:58-64]().
- `untilQuiet(ctx, agent, signal, except)`: Continuously monitors child subagents and shell jobs. It subscribes to job event streams (`settled` or `removed`) so that noisy job output does not unnecessarily wake the polling loop; only state changes trigger re-evaluation [src/executor/background.ts:70-104](), [tests/background.spec.ts:41-52]().

```mermaid
graph TD
  subgraph "Code_Entity_Space"
  UQ["untilQuiet(ctx, agent, signal, except)"]
  CE["childrenEnd(subagents, agent)"]
  JE["jobsEnd(ctx, sessionId, signal, except)"]
  SubSub["subagentsOf(ctx)"]
  RegSub["registry(ctx)"]
  end

  UQ --> SubSub
  SubSub -->|"Present"| CE
  UQ --> RegSub
  RegSub -->|"Present"| JE
  CE -->|"Waits for child agents"| SubagentWait["subagents.waitForChildren(agent)"]
  JE -->|"Subscribes to job events"| JobEventSub["jobs.events.subscribe()"]
  
  JE -->|"Job settled/removed"| CheckQuiet{"Any jobs/subagents running?"}
  CheckQuiet -->|"Yes"| UQ
  CheckQuiet -->|"No"| ReturnTrue["Returns true (Quiet)"]
```
*Figure 2: Execution flow of `untilQuiet` validating background completion.*

Sources: `src/executor/background.ts:36-104`, `tests/background.spec.ts:19-64`

---

## 3. Termination, Cleanup, and Timeouts

When assignments end, or when background limits are reached, jobs and subagents must be terminated cleanly.

### Cleanup Functions
- `killJobs(ctx, sessionId, reason, except)`: Terminates active shell jobs. It pre-registers collection promises (`jobs.wait`) before issuing `jobs.kill` commands to ensure exit statuses are consumed without waking the worker session unnecessarily [src/executor/background.ts:110-119]().
- `stopSubagents(ctx, agent)`: Drains child subagents with a strict timeout (`DRAIN_LIMIT_MS` = 10 seconds) [src/executor/background.ts:25](). If draining hangs, it cancels the agent turn using `agent.cancel({ kind: 'user' }, { keepInbox: false })` and tracks the cancellation in a weak set (`cancelled`) [src/executor/background.ts:46](), [tests/background.spec.ts:65-77]().

```mermaid
graph TD
  subgraph "Code_Entity_Space"
  KJ["killJobs(ctx, sessionId, reason, except)"]
  SS["stopSubagents(ctx, agent)"]
  Drain["subagents.drainChildren(agent, ids)"]
  AgentCancel["agent.cancel()"]
  end

  KJ -->|"Pre-registers wait"| JobWait["jobs.wait(id, KILL_WAIT_MS, sessionId)"]
  KJ -->|"Issues kill"| JobKill["jobs.kill(id, sessionId, reason)"]
  
  SS --> Drain
  Drain -->|"Exceeds 10s DRAIN_LIMIT_MS"| AgentCancel
  AgentCancel --> MarkedCancelled["Registered in cancelled WeakSet"]
```
*Figure 3: Data flow during job killing and subagent draining.*

Sources: `src/executor/background.ts:22-28`, `src/executor/background.ts:46-48`, `src/executor/background.ts:110-119`, `tests/background.spec.ts:65-77`

---

## 4. Integration with Execution Engine (`DshExecutor`)

Background job management directly supports the lifecycle requirements of worker execution:
- **Foreground to Background Promotion**: Presets automatically move foreground shell commands running longer than threshold limits into background jobs.
- **Slot Retention**: Tickets retain worker slots while background jobs or subagents are active, preventing premature idle transitions.
- **Hard Timeouts**: Shell jobs exceeding background limits are terminated via `killJobs`, while subagents are permitted to continue until handoff.

Sources: `src/executor/background.ts:1-166`, `tests/background.spec.ts:1-78`

---

# Page: Worker Environment Isolation

# Worker Environment Isolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/007-architecture.md](docs/007-architecture.md)
- [src/infra/commands.ts](src/infra/commands.ts)
- [src/infra/environment.ts](src/infra/environment.ts)
- [src/infra/paths.ts](src/infra/paths.ts)
- [src/infra/text.ts](src/infra/text.ts)
- [tests/commands.spec.ts](tests/commands.spec.ts)
- [tests/deployment.spec.ts](tests/deployment.spec.ts)
- [tests/environment.spec.ts](tests/environment.spec.ts)
- [tests/fixtures/git.ts](tests/fixtures/git.ts)
- [tests/fixtures/host.ts](tests/fixtures/host.ts)
- [tests/runtime.spec.ts](tests/runtime.spec.ts)
- [tsconfig.json](tsconfig.json)
- [tsdown.config.ts](tsdown.config.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



## Purpose and Scope

Worker processes execute under the operator's host operating system user. Consequently, isolation relies on default-path guardrails, environment sanitization, and CLI shims rather than strict OS-level containerization [src/infra/environment.ts:1-5](). The subsystem manages isolated paths, locks down global configurations, restricts git repositories, and exposes a controlled execution wrapper via `Commands` [src/infra/environment.ts:1-110, src/infra/commands.ts:59-116]().

Sources: [src/infra/environment.ts:1-5](), [src/infra/commands.ts:59-115]()

---

## Worker Environment and Shims

`writeEnvironment` atomically constructs worker CLI shims and isolated git configurations within the deployment's state directory (`workerBin`) [src/infra/environment.ts:79-82](). It verifies existing entries against foreign file modifications using a strict file marker (`MARKER`) and legacy project identifiers (`LEGACY_MARKERS`) [src/infra/environment.ts:14-16, 61-73]().

### Diagram: Worker Shim Generation Architecture
```mermaid
flowchart TB
  subgraph "Natural Language & Process Space"
    Agent["Worker Process"] -->|Executes command| Shim["Worker Shim (gh / lark-cli)"]
  end
  subgraph "Code Entity Space"
    Shim -->|"writeEnvironment()"| WriteEnv["src/infra/environment.ts:writeEnvironment"]
    WriteEnv -->|"workerBin(stateDir)"| BinDir["stateDir/worker-bin"]
    BinDir -->|"Validates marker"| Written["src/infra/environment.ts:written"]
    WriteEnv -->|"atomic rename"| Shims["gh, lark-cli, blocked binaries"]
  end
```
Sources: [src/infra/environment.ts:14-110]()

To prevent infinite loops when a wrapper resolves binaries by name, each generated shim strips its own directory from `PATH` prior to `exec` [src/infra/environment.ts:77-78, 93-97](). Blocked commands are similarly shimmed to exit with an informative error message directing agents to use `gh` [src/infra/environment.ts:102-104]().

Sources: [src/infra/environment.ts:77-104]()

---

## Git Isolation and Variable Sanitization

Workers inherit a tightly controlled environment via `agentVariables` to avoid leakage of host credentials, operator identity overrides, or ambient tokens [src/infra/environment.ts:45-58]().

### Diagram: Environment Sanitization Mapping
```mermaid
flowchart TB
  subgraph "Natural Language & Process Space"
    Env["Host Environment Variables"] -->|Sanitized by| AgentVars["agentVariables()"]
  end
  subgraph "Code Entity Space"
    AgentVars -->|"Clears sensitive tokens"| Tokens["GH_TOKEN, GITHUB_TOKEN"]
    AgentVars -->|"Strips git navigation"| GitLoc["GIT_LOCATION (GIT_DIR, GIT_WORK_TREE, etc.)"]
    AgentVars -->|"Enforces config bounds"| GitConfig["GIT_CONFIG_GLOBAL=workerGitConfig(stateDir)"]
    AgentVars -->|"Disables interactive prompts"| AskPass["GIT_ASKPASS='', GIT_TERMINAL_PROMPT='0'"]
    AgentVars -->|"Resets commit identity"| Author["GIT_AUTHOR_NAME, GIT_COMMITTER_NAME"]
  end
```
Sources: [src/infra/environment.ts:38-58]()

`GIT_CONFIG_GLOBAL` points directly to `workerGitConfig(stateDir)`, which disables credential helpers by default and forces explicit user configuration rules without referencing the operator's global git settings [src/infra/environment.ts:50, 106-110]().

Sources: [src/infra/environment.ts:45-110]()

---

## Commands Runner

The `Commands` class executes `gh`, `lark-cli`, and `git` subprocesses utilizing the deployment configuration, abort signals, and scoped environment maps [src/infra/commands.ts:59-64]().

### Diagram: Subprocess Execution and Error Flow
```mermaid
flowchart TB
  subgraph "Natural Language & Process Space"
    Engine[Engine & Workers] -->|Calls API or CLI| CommandsClass["Commands class"]
  end
  subgraph "Code Entity Space"
    CommandsClass -->|"run()"| Exec["node:child_process.execFile"]
    Exec -->|"Timeout / Stderr catch"| CommandError["src/infra/commands.ts:commandError"]
    CommandError -->|"Parses diagnostics"| CliError["src/infra/commands.ts:CliError"]
    CommandsClass -->|"api()"| RepoPath["Commands.path()"]
    CommandsClass -->|"lark()"| LarkBot["Feishu lark-cli execution"]
  end
```
Sources: [src/infra/commands.ts:14-107]()

`Commands.run` enforces a default timeout (`TIMEOUT_MS = 90_000`), a 16MB max buffer limit, and disables update notifiers [src/infra/commands.ts:9, 68-74](). `commandError` parses subprocess failures to generate a sanitized `CliError` containing exit statuses and API error codes without leaking sensitive argument strings into logs [src/infra/commands.ts:17-32]().

Sources: [src/infra/commands.ts:9-74]()

---

## Paths and Limits

`packageRoot` and `packagePath` resolve compiled or source asset locations by searching upward for the `dsh-superagent` manifest [src/infra/paths.ts:7-20](). Resource limits and admission boundaries are managed across configuration schema definitions.

Sources: [src/infra/paths.ts:7-20]()

---

# Page: Sources and Channels

# Sources and Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/sources.spec.ts](tests/sources.spec.ts)

</details>



The Sources and Channels subsystem serves as the plugin framework bridging external collaboration platforms (such as Feishu and GitHub) to the core single-writer orchestration engine. It defines a pluggable architecture where individual platform integrations are encapsulated as `SourceKind` implementations [src/sources/kind.ts:85](), managed dynamically by the `SourceRegistry` [src/sources/registry.ts:13](), and exposed to safe application contexts via `SourceContext` [src/sources/host.ts:31]().

As a parent page, this document outlines the high-level boundaries of the source subsystem. For detailed technical implementations, see the child pages:
- [Source Registry and Host Contract](#6.1)
- [Feishu Integration](#6.2)
- [GitHub Integration](#6.3)

---

## 6.1 Source Registry and Host Contract

The `SourceRegistry` manages installed `SourceKind` plugins, validates their configurations against Zod schemas, tracks instance health through the `HealthBoard`, and implements the `SourceScope` interface required by the core engine [src/sources/registry.ts:10](). Each plugin declares its own configuration schema, user interface fields, health entry identifiers, and optional outbound channel or thread context readers [src/sources/kind.ts:85]().

The `SourceContext` interface isolates platform plugins from direct database access, providing scoped access to state storage, thread metadata, ticket binding utilities, notification outboxes, and health reporting [src/sources/host.ts:31]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        SR["SourceRegistry (src/sources/registry.ts:13)"] -->|manages| SK["SourceKind (src/sources/kind.ts:85)"]
        SK -->|supplies| SC["SourceContext (src/sources/host.ts:31)"]
        SC -->|reports health to| HB["HealthBoard (src/infra/health.ts)"]
        SK -->|defines channel| CH["SourceChannel (src/sources/kind.ts:46)"]
        SK -->|defines context| TC["ThreadContext (src/sources/kind.ts:65)"]
    end
```
Sources: [src/sources/registry.ts:13-35](), [src/sources/kind.ts:85-102](), [src/sources/host.ts:31-66]()

For detailed information on instance lifecycles, health reporting rules, polling helpers, and host contracts, see [Source Registry and Host Contract](#6.1).

---

## 6.2 Feishu Integration

The Feishu platform integration (`feishuKind`) connects the orchestration engine to Feishu chat groups and direct messages via subprocess wrappers and event subscription loops. It handles incoming webhook events, backfills thread messages, normalizes conversation attachments, and manages thread-specific channel messaging [tests/sources.spec.ts:3]() [tests/sources.spec.ts:6]().

```mermaid
graph TD
    subgraph "Natural Language to Code Space"
        FEI["Feishu Webhook or CLI"] -->|consumes events| FK["feishuKind (src/sources/feishu.ts)"]
        FK -->|reads thread| TC["ThreadContext (src/sources/kind.ts:65)"]
        FK -->|sends reply| CH["SourceChannel (src/sources/kind.ts:46)"]
    end
```
Sources: [tests/sources.spec.ts:3-7](), [src/sources/kind.ts:46-75]()

For detailed information on the Feishu event consumption loop, thread reading, image attachments, and skill documentation, see [Feishu Integration](#6.2).

---

## 6.3 GitHub Integration

The GitHub platform integration (`githubKind`) bridges repository events—such as issues, pull requests, comments, and CI workflow runs—into the orchestrator's trigger evaluation loop [tests/sources.spec.ts:8]() [tests/sources.spec.ts:11](). It executes periodic polling rounds, observes pull request lifecycles, and interacts with GitHub APIs through configured command-line tools.

```mermaid
graph TD
    subgraph "Natural Language to Code Space"
        GHE["GitHub Webhook or API"] -->|polls rounds| GK["githubKind (src/sources/github.ts)"]
        GK -->|creates trigger| ENG["Engine (src/core/index.ts)"]
        GK -->|claims pull| TCK["Ticket (src/core/model.ts)"]
    end
```
Sources: [tests/sources.spec.ts:8-12](), [src/sources/registry.ts:46-49]()

For detailed information on polling passes, notification ingestion, pull request observation, and repository context handling, see [GitHub Integration](#6.3).

---

# Page: Source Registry and Host Contract

# Source Registry and Host Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/source-context.ts](src/app/source-context.ts)
- [src/app/views/sources.ts](src/app/views/sources.ts)
- [src/client/source.tsx](src/client/source.tsx)
- [src/sources/host.ts](src/sources/host.ts)
- [src/sources/kind.ts](src/sources/kind.ts)
- [src/sources/poll.ts](src/sources/poll.ts)
- [src/sources/registry.ts](src/sources/registry.ts)
- [tests/panel-source.spec.tsx](tests/panel-source.spec.tsx)
- [tests/registry.spec.ts](tests/registry.spec.ts)

</details>



## Purpose and Scope
This page details the source plugin framework in `dsh-superagent`, which serves as the abstraction layer bridging external platforms (such as Feishu and GitHub) to the single-writer transactional core engine. It covers the `SourceKind` plugin specification (`[src/sources/kind.ts:85-115]()`), the `SourceRegistry` container (`[src/sources/registry.ts:13-104]()`), the isolated runtime context (`SourceContext` in `[src/sources/host.ts:31-66]()`), host health text (`[src/sources/host.ts:11-22]()`), polling utilities (`[src/sources/poll.ts:1-40]()`), and the corresponding panel views and UI components (`[src/client/source.tsx:1-119]()`).

---

## 1. Source Plugins and Configuration Contract (`SourceKind`)

The plugin architecture relies on the `SourceKind` interface (`[src/sources/kind.ts:85-115]()`). Every integrated communication platform or event provider implements this contract, defining its configuration schema via Zod, UI form layouts, policy schemas, outbound channel adapters, and bounded thread context readers.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["External Platform Integration"]
      B["Configuration & Form Schema"]
      C["Outbound Channel Delivery"]
      D["Thread Context & Attachment Reader"]
    end

    subgraph "Code Entity Space"
      SK["SourceKind<C> interface \n src/sources/kind.ts:85-115"] -->|Schema Definition| FS["schema: z.ZodType<C> \n src/sources/kind.ts:93"]
      SK -->|UI Layouts| FPS["fields: FieldSpec[] \n src/sources/kind.ts:94"]
      SK -->|Outbound Adapter| SC["channel?: SourceChannel<C> \n src/sources/kind.ts:100"]
      SK -->|Bounded Reader| TC["threadContext?: ThreadContext<C> \n src/sources/kind.ts:101"]
    end

    A --> SK
    B --> FS
    B --> FPS
    C --> SC
    D --> TC
```

- **`schema` & `fields`**: `[src/sources/kind.ts:93-94]()` defines how user inputs from the management panel are validated and rendered (supporting switches, selects, numbers, text inputs, read-only facts, and repeating row tables).
- **`health`**: `[src/sources/kind.ts:96]()` lists the exact health entry keys owned by the kind, preventing overlap or unauthorized reporting.
- **`channel`**: `[src/sources/kind.ts:100]()` provides outbound message delivery (`send`), address filtering (`allowed`), and deep-linking (`link`).
- **`threadContext`**: `[src/sources/kind.ts:101]()` supplies thread message retrieval (`read`), ID extraction, and attachment/image fetching.

Sources: `[src/sources/kind.ts:1-115]()`

---

## 2. Registry Management and Scoped Execution (`SourceRegistry`)

The `SourceRegistry` class (`[src/sources/registry.ts:13-104]()`) manages registered `SourceKind` instances, validates configuration changes against Zod schemas, tracks health states via `HealthBoard`, and coordinates outbound dispatches.

```mermaid
graph TD
    subgraph "Natural Language Space"
      NL_REG["Source Registration & Validation"]
      NL_HLT["Health Board Claiming"]
      NL_DIS["Outbound Message Dispatch"]
    end

    subgraph "Code Entity Space"
      SR["SourceRegistry class \n src/sources/registry.ts:13-104"] -->|Registers Kind| SK["register(kind: SourceKind) \n src/sources/registry.ts:20-35"]
      SR -->|Claims Health Entries| HB["HealthBoard.claim \n src/infra/health.ts"]
      SR -->|Validates Settings| ZD["validate(id, value) \n src/sources/registry.ts:54-58"]
      SR -->|Dispatches Outbound| OM["send(message, commands) \n src/sources/registry.ts:95-99"]
    end

    NL_REG --> SR
    NL_HLT --> HB
    NL_DIS --> OM
```

### Key Responsibilities of `SourceRegistry`
1. **Registration and Health Claiming**: When `register(kind)` (`[src/sources/registry.ts:20-35]()`) is called, the registry validates health names (rejecting reserved `sync:` prefixes and duplicate ownership) and acquires health descriptors on the runtime `HealthBoard`.
2. **Instance Resolution**: `instances()` and `instance(id)` (`[src/sources/registry.ts:45-53]()`) merge active registry definitions with stored settings, identifying orphaned plugins where code is missing.
3. **Outbound Dispatch**: `send(message, commands)` (`[src/sources/registry.ts:95-99]()`) delegates message transmission to the target source's channel adapter or returns `'waiting'` / `'gone'`.

Sources: `[src/sources/registry.ts:1-139]`, `[tests/registry.spec.ts:1-162]()`

---

## 3. Isolated Source Execution (`SourceContext` and `sourceContextOf`)

To prevent plugins from arbitrarily mutating core database stores or bypassing security controls, sources interact with the host exclusively through the `SourceContext` interface (`[src/sources/host.ts:31-66]()`). The runtime factory `sourceContextOf` (`[src/app/source-context.ts:33-72]()`) constructs this scoped dependency injection container.

```mermaid
graph TD
    SK2["SourceKind"] -->|Interacts via| SCX["SourceContext \n src/sources/host.ts:31"]
    SCX -->|Writes Health| HB2["HealthBoard \n src/infra/health.ts"]
    SCX -->|Ingests Triggers| ENG["Engine.receive \n src/core/index.ts"]
    SCX -->|Accesses Store| ST["Store / KV \n src/app/store.ts"]

    subgraph "Code Entity Space"
      SK2["SourceKind (src/sources/kind.ts:85)"]
      SCX["sourceContextOf (src/app/source-context.ts:33)"]
      HB2["HealthBoard"]
      ENG["EngineForSources"]
      ST["Store"]
    end
```

### Context Capabilities
- **Trigger Ingestion**: `receive(trigger)` (`[src/app/source-context.ts:46]()`) hands incoming events into the evaluation engine.
- **State & KV**: `state.get`, `state.set`, `state.keys` (`[src/app/source-context.ts:48-52]()`) provide source-scoped key-value persistence (e.g., read cursors).
- **Thread and Ticket Linkage**: `threads.describe`, `tickets.bindThread` (`[src/app/source-context.ts:56-62]()`) bind active orchestration tickets to external communication threads.
- **Scoped Health Reporting**: `report(entry, health)` (`[src/app/source-context.ts:67-70]()`) restricts plugins to reporting only their declared health entries.

Sources: `[src/sources/host.ts:1-67]`, `[src/app/source-context.ts:1-72]()`

---

## 4. Health Monitoring Text and State Machine

Status and diagnostic information exposed to the management interface rely on standardized health templates defined in `src/sources/host.ts` (`[src/sources/host.ts:11-22]()`) and translated into view models by `src/app/views/sources.ts` (`[src/app/views/sources.ts:13-57]()`).

```mermaid
graph TD
    HT["HEALTH_TEXT \n src/sources/host.ts:11"] -->|Maps Codes| HC["HealthCode \n src/sources/host.ts:18"]
    HC -->|Produces Health Object| HZ["health() helper \n src/sources/host.ts:20"]
    HZ -->|Aggregates Status| SS["sourcesStatus() \n src/app/views/sources.ts:41"]
    SS -->|Resolves State| SSt["sourceState() \n src/app/views/sources.ts:33"]

    subgraph "Code Entity Space"
      HT
      HC
      HZ
      SS
      SSt
    end
```

- **`HEALTH_TEXT`**: `[src/sources/host.ts:11-17]()` maps diagnostic codes (e.g., `pollFailures`) to interpolation strings.
- **`sourcesStatus`**: Evaluates aggregate 24-hour trigger counts, filter statistics, recent dropped replies, and active configuration problems per instance (`[src/sources/host.ts:1-67]`, `[src/app/views/sources.ts:41-57]()`).

Sources: `[src/sources/host.ts:1-67]`, `[src/app/views/sources.ts:1-70]()`

---

## 5. Polling Helpers and Horizon Management (`poll.ts`)

Polling-based sources (such as GitHub) utilize shared time-window and cursor management primitives (`[src/sources/poll.ts:1-40]()`).

- **`POLL_HORIZON_MS`**: Limits historical polling reach (14 days) for inactive threads (`[src/sources/poll.ts:6]()`).
- **`polled()`**: Determines whether a subscribed thread has an active ticket or recent message activity within the poll horizon (`[src/sources/poll.ts:8-14]()`).
- **`cursorAt()`**: Steps start timestamps back by 5 seconds to prevent race conditions with late-arriving remote events (`[src/sources/poll.ts:16]()`).
- **`pollThreads()`**: Iterates through subscribed threads, invoking per-thread fetch logic while handling error state patches (`[src/sources/poll.ts:18-31]()`).

Sources: `[src/sources/poll.ts:1-40]()`

---

## 6. Management Panel Integration and Views

The web console renders source status and configuration cards via `src/client/source.tsx` (`[src/client/source.tsx:1-119]()`), backed by orchestration API routes.

- **`SourceCard`**: Renders editable form fields, schema validation warnings, advanced configuration disclosure panels, and restart impact notices (`[src/client/source.tsx:14-59]()`).
- **`DroppedReplies`**: Displays recently dropped outbound messages with links to their associated tickets or threads (`[src/client/source.tsx:70-94]()`).
- **`SourceRow`**: Summarizes real-time metrics (received counts, filtered counts, latest activity timestamp, and active health warnings) (`[src/client/source.tsx:95-119]()`).

Sources: `[src/client/source.tsx:1-157]`, `[tests/panel-source.spec.tsx:1-286]()`

---

# Page: Feishu Integration

# Feishu Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/cli.md](prompts/cli.md)
- [skills/dsh-superagent-feishu/SKILL.md](skills/dsh-superagent-feishu/SKILL.md)
- [src/app/migration.ts](src/app/migration.ts)
- [src/sources/feishu-channel.ts](src/sources/feishu-channel.ts)
- [src/sources/feishu-image.ts](src/sources/feishu-image.ts)
- [src/sources/feishu-loops.ts](src/sources/feishu-loops.ts)
- [src/sources/feishu-read.ts](src/sources/feishu-read.ts)
- [src/sources/feishu.ts](src/sources/feishu.ts)
- [tests/feishu-image.spec.ts](tests/feishu-image.spec.ts)
- [tests/feishu-read.spec.ts](tests/feishu-read.spec.ts)
- [tests/migration.spec.ts](tests/migration.spec.ts)

</details>



The Feishu source integration bridges the Feishu/Lark platform to the `dsh-superagent` orchestration engine. It handles live event streaming via bot CLI processes, background backfill loops, chat and thread context reads, image attachment extraction during evaluation, outbound threaded reply delivery, and provides the specialized agent skill definition required for model interactions.

---

### 1. Feishu Source Kind Definition and Configuration

The integration is registered through `feishuKind`, which defines configuration schemas, scopes of listening, and policy extensions `[src/sources/feishu.ts:31-70]()`. The `FeishuConfigSchema` validates bot credentials, read page sizes, link timeouts, and allowed chat lists `[src/sources/feishu.ts:21-30]()`.

The source kind provides routing predicates via its `scope` function, which determines whether an incoming event is listened to or observed based on chat membership configuration and mention constraints (`@ only` vs `all` messages) `[src/sources/feishu.ts:54-59]()`. Outbound channel bindings leverage `sendFeishu` and `feishuLink` for message dispatch and deeplink generation `[src/sources/feishu.ts:61-65]()`.

```mermaid
graph TD
  subgraph "Code Entity Space"
    SK["feishuKind src/sources/feishu.ts"] --> SC["FeishuConfigSchema src/sources/feishu.ts"]
    SK --> SCP["scope function src/sources/feishu.ts"]
    SK --> CH["channel sendFeishu src/sources/feishu-channel.ts"]
  end

  subgraph "Natural Language Space"
    NC["Feishu Source Configuration"] --> SC
    NC --> SCP
    NC --> CH
  end

  classDef default stroke:#000,fill:#fff;
```
Title: "Feishu Kind Configuration and Routing"

Sources: `[src/sources/feishu.ts:1-84]()`

---

### 2. Event Consume Loop and Background Processing

Background loops for the Feishu source are managed by `runFeishu`, which runs concurrent tasks including event stream consumption (`watch`), history backfill, chat name synchronization, and subscribed thread polling `[src/sources/feishu-loops.ts:18-19]()`.

The live event consumer `watch` verifies configuration readiness via `available` and spawns the `lark` CLI event stream consumer using `consume` `[src/sources/feishu-loops.ts:43-73]()`. 

```mermaid
graph TD
  subgraph "Code Entity Space"
    RF["runFeishu src/sources/feishu-loops.ts"] --> W["watch src/sources/feishu-loops.ts"]
    W --> C["consume src/sources/feishu-loops.ts"]
    C --> SP["spawn lark-cli src/sources/feishu-loops.ts"]
    SP --> RC["receive trigger src/sources/feishu-loops.ts"]
  end

  subgraph "Natural Language Space"
    LS["Live Event Stream"] --> C
    C --> RC
  end

  classDef default stroke:#000,fill:#fff;
```
Title: "Feishu Event Consume Loop Lifecycle"

The `consume` function spawns the bot CLI process (`lark event consume im.message.receive_v1 --as bot`), reads standard output line-by-line, parses incoming events into triggers via `feishuTrigger`, updates cache states, and invokes `ctx.receive(trigger)` `[src/sources/feishu-loops.ts:70-96]()`. Retry backoff behaviors are governed by `consumerRetry` `[src/sources/feishu-loops.ts:68-69]()`. Chat names are periodically refreshed via `refreshChatNames` `[src/sources/feishu-loops.ts:107-117]()`.

Sources: `[src/sources/feishu-loops.ts:1-117]()`

---

### 3. Thread Reads, Context, and Pagination

When agents require context on a trigger, `readFeishu` fetches bounded topic pages, root messages, parent messages, or surrounding chat context `[src/sources/feishu-read.ts:69-93]()`. Resource identifiers follow the pattern `feishu/<trigger-id>/<section>[/<cursor>]` parsed by `feishuResource` `[src/sources/feishu-read.ts:47-53]()`.

Pagination for thread messages uses opaque page tokens (`next_resource`) returned alongside validated message arrays `[src/sources/feishu-read.ts:75-88]()`. Single message links are retrievable via `readFeishuLink` `[src/sources/feishu-read.ts:30-37]()`.

```mermaid
graph TD
  subgraph "Code Entity Space"
    FR["readFeishu src/sources/feishu-read.ts"] --> FRes["feishuResource src/sources/feishu-read.ts"]
    FR --> SO["sourceOf src/sources/feishu-read.ts"]
    SO --> LCMD["commands.lark src/sources/feishu-read.ts"]
    FR --> THR["threadSchema parse src/sources/feishu-read.ts"]
  end

  subgraph "Natural Language Space"
    MR["Model Resource Read Request"] --> FRes
    FRes --> SO
    SO --> LCMD
  end

  classDef default stroke:#000,fill:#fff;
```
Title: "Feishu Resource Reader Data Flow"

Sources: `[src/sources/feishu-read.ts:1-93]()`, `[tests/feishu-read.spec.ts:1-78]()`

---

### 4. Admission Images and Attachment Handling

During trigger evaluation, image attachments embedded in Feishu messages can be processed and downloaded via `readAdmissionImage` `[src/sources/feishu-image.ts:22-55]()`. 

```mermaid
graph TD
  subgraph "Code Entity Space"
    RAI["readAdmissionImage src/sources/feishu-image.ts"] --> AIK["admissionImageKeys src/sources/feishu-image.ts"]
    RAI --> LLM["llm.resolveModelInfo src/sources/feishu-image.ts"]
    RAI --> DL["commands.lark download src/sources/feishu-image.ts"]
    RAI --> SAV["attachments.saveImage src/sources/feishu-image.ts"]
  end

  subgraph "Natural Language Space"
    IMG["Message Image Key Extraction"] --> AIK
    AIK --> RAI
    DL --> SAV
  end

  classDef default stroke:#000,fill:#fff;
```
Title: "Admission Image Download and Attachment Pipeline"

`admissionImageKeys` extracts valid `img_*` keys from message text `[src/sources/feishu-image.ts:12-14]()`. `readAdmissionImage` validates model modality support for image inputs, downloads the resource into a temporary directory using the lark CLI (`im +messages-resources-download`), validates file paths, enforces size constraints, and commits the result via the attachment service `[src/sources/feishu-image.ts:22-51]()`.

Sources: `[src/sources/feishu-image.ts:1-55]()`, `[tests/feishu-image.spec.ts:1-73]()`

---

### 5. Channel Sending and Outbound Replies

Outbound delivery of agent responses is handled by `sendFeishu` in `src/sources/feishu-channel.ts` `[src/sources/feishu-channel.ts:19-30]()`. 

Messages are posted as threaded replies using the lark CLI command `im +messages-reply` with `--reply-in-thread` and an idempotency key corresponding to the outbound message ID `[src/sources/feishu-channel.ts:23]()`. Errors resulting from revoked, withdrawn, or missing target messages are handled by the `gone` check helper, classifying permanent failures separately from transient network issues `[src/sources/feishu-channel.ts:16-28]()`. Fallback chat deep links are constructed via `feishuChatLink` `[src/sources/feishu-channel.ts:10-11]()`.

```mermaid
graph TD
  subgraph "Code Entity Space"
    SF["sendFeishu src/sources/feishu-channel.ts"] --> CIT["checkedImText src/sources/feishu-channel.ts"]
    SF --> LCMD2["commands.lark reply src/sources/feishu-channel.ts"]
    SF --> GNE["gone error check src/sources/feishu-channel.ts"]
  end

  subgraph "Natural Language Space"
    OM["Outbound Message"] --> CIT
    CIT --> LCMD2
    LCMD2 --> GNE
  end

  classDef default stroke:#000,fill:#fff;
```
Title: "Outbound Feishu Reply Delivery"

Sources: `[src/sources/feishu-channel.ts:1-35]()`

---

### 6. Skill Documentation and Agent Capabilities

The skill file `skills/dsh-superagent-feishu/SKILL.md` instructs worker agents on how to interact with Feishu contexts `[skills/dsh-superagent-feishu/SKILL.md:1-12]()`. 

It outlines resource conventions (`feishu/<trigger-id>/message`, `/root`, `/parent`, `/thread`, `/around`), message object attributes (`id`, `from`, `at`, `text`, `reply_to`, `url`), pagination rules via `next_resource`, and instructions for handling attachments and links within bot access permissions `[skills/dsh-superagent-feishu/SKILL.md:6-12]()`.

Sources: `[skills/dsh-superagent-feishu/SKILL.md:1-12]()`

---

# Page: GitHub Integration

# GitHub Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dsh-superagent-github/SKILL.md](skills/dsh-superagent-github/SKILL.md)
- [src/sources/github-channel.ts](src/sources/github-channel.ts)
- [src/sources/github-pull.ts](src/sources/github-pull.ts)
- [src/sources/github-read.ts](src/sources/github-read.ts)
- [src/sources/github-trigger.ts](src/sources/github-trigger.ts)
- [src/sources/github.ts](src/sources/github.ts)
- [tests/github-read.spec.ts](tests/github-read.spec.ts)

</details>



## Purpose and Scope

This page details the implementation of the GitHub integration plugin (`githubKind`) within `dsh-superagent`. The integration bridges external GitHub platform activity—including issues, pull requests, review comments, conversations, CI check runs, and repository updates—into the orchestrator's single-writer transactional engine (`Engine`). It covers configuration schemas, polling loops, trigger normalization, pull request observation and claiming, read operations for workers, and outbound delivery channels.

---

## 1. Source Definition and Configuration Schema

The GitHub source plugin is defined via `githubKind` in `src/sources/github.ts`. It registers configuration options, account bindings, scoping rules, and channel handlers within the `SourceRegistry`.

The configuration is validated using `GithubConfigSchema`, which extends repository definitions with polling intervals (`pollSeconds`), failure thresholds (`failuresBeforeError`), and observation flags for issues, pull requests, comments, and CI checks (`src/sources/github.ts:25-28`).

Title: GitHub Source Configuration and Scope Mapping
```mermaid
graph TD
    GithubConfigSchema["GithubConfigSchema"] --> GithubConfig["GithubConfig"]
    GithubConfig --> GithubScope["githubKind.scope"]
    GithubScope --> ScopeOf["src/sources/github.ts: scopeOf"]
    ScopeOf --> ObservedFlags["observeIssues / observePulls / observeComments / observeCi"]
```
Sources: `src/sources/github.ts:25-62`

- `githubKind`: Defines the source identifier `SOURCE` (`github`), localized titles, schema, advanced fields, and handlers for thread context lookup and channel communication (`src/sources/github.ts:38-65`).
- `scopeOf(meta)`: Classifies trigger metadata into conversational or observational scopes (`observeIssues`, `observePulls`, `observeComments`, `observeCi`) to determine admission eligibility (`src/sources/github.ts:32-37`).

Sources: `src/sources/github.ts:25-77`

---

## 2. Polling Rounds and Notifications

The GitHub integration maintains background loops that periodically poll the GitHub REST API using `gh` CLI commands to check for new notifications, subscribed threads, and default-branch CI statuses.

- **Polling Logic**: Polling rounds utilize intervals defined in `GithubConfig.pollSeconds` (`src/sources/github.ts:25`). Failures are tracked via `failuresBeforeError` to suppress transient network interruptions (`src/sources/github.ts:26`).
- **Notifications**: The agent's notifications are fetched via `NotificationSchema`, extracting repository full names and subject API URLs (`src/sources/github.ts:21-23`).

Title: Natural Language Space to Code Entity Space: GitHub Intake & Polling
```mermaid
graph TD
    GithubNotifications["GitHub Platform Notifications & API"] -->|Poll Loop| PollRound["src/sources/github.ts: pollThreads"]
    PollRound -->|Raw Payload| Normalize["src/sources/github-trigger.ts: commentTrigger"]
    Normalize -->|Domain Trigger| EngineReceive["src/core/index.ts: Engine"]
    EngineReceive -->|Single-Writer Transaction| StoreState["src/app/store.ts: Store"]
```
Sources: `src/sources/github.ts:21-23`, `src/sources/github-trigger.ts:65-77`, `src/core/index.ts:1-10`

Sources: `src/sources/github.ts:21-37`, `src/sources/poll.ts:1-20`

---

## 3. Trigger Normalization

Raw GitHub payloads (issues, pull requests, comments, reviews, and CI runs) are normalized into domain `Trigger` objects inside `src/sources/github-trigger.ts`.

- **`githubChannel`**: Generates a `ChannelRef` pointing to a specific issue or pull request thread, optionally preserving review discussion URLs (`src/sources/github-trigger.ts:8-10`).
- **`isHumanLogin`**: Validates whether an account login corresponds to a human user rather than a bot or GitHub App, ensuring automated accounts do not authorize work (`src/sources/github-trigger.ts:46-47`).
- **`commentTrigger`, `issueTrigger`, `pullTrigger`**: Construct normalized triggers containing actor information, timestamps, text bodies, mention detection (`addressed: 'mention'`), and metadata (`src/sources/github-trigger.ts:65-96`).
- **`branchCiTrigger`**: Builds triggers for default-branch CI state transitions without an associated IM reply channel (`src/sources/github-trigger.ts:98-102`).

Title: Trigger Normalization Pipeline
```mermaid
graph TD
    RawPayload["Raw GitHub Payload"] --> PayloadType{Payload Type}
    PayloadType -->|Issue Opened| IssueTrig["src/sources/github-trigger.ts: issueTrigger"]
    PayloadType -->|PR Opened| PullTrig["src/sources/github-trigger.ts: pullTrigger"]
    PayloadType -->|Comment / Review| CommentTrig["src/sources/github-trigger.ts: commentTrigger"]
    PayloadType -->|CI Status Change| CiTrig["src/sources/github-trigger.ts: branchCiTrigger"]
    IssueTrig --> TriggerObj["Trigger Object"]
    PullTrig --> TriggerObj
    CommentTrig --> TriggerObj
    CiTrig --> TriggerObj
```
Sources: `src/sources/github-trigger.ts:65-102`

Sources: `src/sources/github-trigger.ts:1-109`

---

## 4. Pull Observation and Claiming

Pull request lifecycles, branch associations, and binding logic are managed in `src/sources/github-pull.ts`.

- **`claimPull`**: Validates and binds an open PR to a ticket when the PR is either the ticket's origin PR or an agent-authored PR residing on the ticket's branch (`src/sources/github-pull.ts:35-50`).
- **`observePull`**: Reconciles polled PR open, merged, or closed states and auto-merge indicators against active tickets (`src/sources/github-pull.ts:57-69`).
- **`pullEndNotices`**: Constructs idempotent outbound notices for IM conversations when a ticket terminates alongside its PR (`src/sources/github-pull.ts:90-101`).

Title: Natural Language Space to Code Entity Space: Pull Request Claiming and Observation
```mermaid
graph TD
    PullEvent["GitHub Pull Request Lifecycle Event"] -->|Observe State| ObservePull["src/sources/github-pull.ts: observePull"]
    ObservePull -->|Validate Ownership| ClaimPull["src/sources/github-pull.ts: claimPull"]
    ClaimPull -->|Check Ticket State| ActiveTicket["src/core/index.ts: Ticket"]
    ActiveTicket -->|Bind Thread & Patch Metadata| StoreBind["src/app/store.ts: Store"]
```
Sources: `src/sources/github-pull.ts:35-75`, `src/core/index.ts:1-50`

Sources: `src/sources/github-pull.ts:1-106`

---

## 5. Repository and Context Reads

Read-only inspection of repositories, conversation threads, and CI checks for assessments and workers is implemented in `src/sources/github-read.ts` and supported by worker skills (`skills/dsh-superagent-github/SKILL.md`).

- **`readRepositoryPath`**: Inspects non-hidden files or directory listings from the repository's default branch via the GitHub API, rejecting hidden paths and `node_modules` (`src/sources/github-read.ts:48-57`).
- **`pullChecks`**: Queries check runs and commit statuses for a specific commit SHA, returning a normalized `CiSnapshot` (`src/sources/github-read.ts:60-70`).
- **`ciCounts` and `ciSummary`**: Compute failure and running metrics for CI checks to generate human-readable summaries and thread facts (`src/sources/github-read.ts:16-36`).
- **Worker Integration**: Workers leverage orchestrator read shortcuts (`github/issues/<number>`, `github/pulls/<number>/checks`, etc.) as documented in `skills/dsh-superagent-github/SKILL.md:6-15`.

Title: Repository Read and CI Inspection Flow
```mermaid
graph TD
    WorkerReq["Worker / Assessor Request"] --> ReadPath["src/sources/github-read.ts: readRepositoryPath"]
    WorkerReq --> PullChecks["src/sources/github-read.ts: pullChecks"]
    PullChecks --> Snapshot["CiSnapshot"]
    Snapshot --> Counts["src/sources/github-read.ts: ciCounts"]
    Snapshot --> Summary["src/sources/github-read.ts: ciSummary"]
    Counts --> Fact["ThreadFact"]
    Summary --> ModelCtx["Model Context"]
```
Sources: `src/sources/github-read.ts:16-70`

Sources: `src/sources/github-read.ts:1-178`, `skills/dsh-superagent-github/SKILL.md:1-15`

---

## 6. Outbound Channel and Delivery

Outbound messages generated by the orchestrator or worker sessions are delivered to GitHub through `src/sources/github-channel.ts`.

- **`sendGithub`**: Posts issue or pull request comments and review-thread replies under the agent account. It embeds an HTML marker (`<!-- dsh-superagent:<messageId> -->`) to guarantee idempotency across delivery retries (`src/sources/github-channel.ts:18-40`).
- **Error Handling**: Handles permanent terminal errors (`gone`), such as deleted (410) or locked (403) issues, while allowing temporary 404 errors to be retried (`src/sources/github-channel.ts:14-16`).
- **`githubLink`**: Formats channel links for management panel projections, distinguishing standard issue references from inline review discussions (`src/sources/github-channel.ts:46-52`).

Title: Outbound Delivery Channel Pipeline
```mermaid
graph TD
    OutMsg["OutboundMessage"] --> SendGithub["src/sources/github-channel.ts: sendGithub"]
    SendGithub --> CheckComments{Check Existing Comments}
    CheckComments -->|Marker Found| ReturnSent["Return 'sent'"]
    CheckComments -->|No Marker| PostComment["POST /issues or /pulls comments"]
    PostComment --> HandleResult["Return 'sent' / Handle Gone Error"]
```
Sources: `src/sources/github-channel.ts:18-45`

Sources: `src/sources/github-channel.ts:1-53`

---

# Page: Management Panel (Client)

# Management Panel (Client)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/app.tsx](src/client/app.tsx)
- [src/client/route.ts](src/client/route.ts)
- [src/navigation.ts](src/navigation.ts)
- [tests/navigation.spec.ts](tests/navigation.spec.ts)

</details>



The management panel client is an embedded React single-page application hosted inside the orchestration runtime. It exposes a reactive UI for inspecting threads, evaluating admission decisions, monitoring ticket execution pipelines, and configuring system parameters and source integrations. 

For full details on sub-components, see the respective child pages:
- [Panel Shell, Routing, and Providers](#7.1) — `src/client/app.tsx`, `src/client/route.ts`, `src/client/provider.tsx`, navigation, index entry and bundle patching.
- [UI Primitives and Styling](#7.2) — `src/client/controls.tsx` components, widgets, `client.css` design tokens, marks, class-doc tests.
- [Panel Screens](#7.3) — Overview, execution, eval, thread/trigger, ticket/rows, settings, deployment screens.
- [Localization](#7.4) — `src/client/locales.ts` bilingual dictionary, `GLOSSARY` groupings, locale JSON dictionaries, text helpers.

Sources: [src/client/app.tsx:1-25](), [src/client/route.ts:1-25]()

---

## 7.1 Panel Shell, Routing, and Providers

The panel entry point initializes the root React component tree inside `src/client/app.tsx`, wrapping the application with data-fetching providers and context state managers defined in `src/client/provider.tsx`. Routing logic, URL synchronization, and session history preservation are managed in `src/client/route.ts` and `src/navigation.ts`, ensuring that tab states and query parameters persist across navigation actions and reloads.

```mermaid
graph TD
  A["AppShell[src/client/app.tsx]"] --> B["PanelProvider[src/client/provider.tsx]"]
  B --> C["RouteParser[src/client/route.ts]"]
  C --> D["Navigation[src/navigation.ts]"]
```
Sources: [src/client/app.tsx:1-19](), [src/client/route.ts:1-10](), [src/navigation.ts:1-15]()

For details, see [Panel Shell, Routing, and Providers](#7.1).

---

## 7.2 UI Primitives and Styling

Interface controls, interactive elements, and layout frames are constructed from modular components within `src/client/controls.tsx` and accompanying widgets. Visual styling relies on design tokens and class definitions declared in CSS stylesheets (`client.css`), supporting both light and dark display contexts and maintaining semantic accessibility markers.

```mermaid
graph TD
  A["ControlComponents[src/client/controls.tsx]"] --> B["Widgets[src/client/widgets.tsx]"]
  B --> C["DesignTokens[src/client/client.css]"]
```
Sources: [src/client/app.tsx:4-20]()

For details, see [UI Primitives and Styling](#7.2).

---

## 7.3 Panel Screens

The client organizes its functional areas into distinct views spanning overview dashboards, execution streams, evaluation monitors, thread triggers, ticket row breakdowns, and deployment settings. Each screen binds directly to orchestrator API endpoints to fetch live status updates and drive administrative mutations.

```mermaid
graph TD
  A["OverviewPage[src/client/overview.tsx]"] --> B["ExecutionScreen[src/client/execution.tsx]"]
  A --> C["EvalScreen[src/client/eval.tsx]"]
  A --> D["TriggerScreen[src/client/trigger.tsx]"]
  A --> E["TicketScreen[src/client/ticket.tsx]"]
  A --> F["SettingsScreen[src/client/settings.tsx]"]
```
Sources: [src/client/app.tsx:10-19]()

For details, see [Panel Screens](#7.3).

---

## 7.4 Localization

The management panel features full bilingual support for English and Chinese, powered by the dictionary structures and lookup helpers in `src/client/locales.ts`. Domain nomenclature and glossary mappings are structured into groups (`GLOSSARY`), allowing runtime translation of status keys, UI elements, and domain entities.

```mermaid
graph TD
  A["LocalesDictionary[src/client/locales.ts]"] --> B["GlossaryMappings[src/client/app.tsx]"]
  A --> C["TextHelpers[src/client/text.ts]"]
```
Sources: [src/client/app.tsx:9-16](), [src/client/route.ts:1-6]()

For details, see [Localization](#7.4).

---

# Page: Panel Shell, Routing, and Providers

# Panel Shell, Routing, and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/app.tsx](src/client/app.tsx)
- [src/client/index.tsx](src/client/index.tsx)
- [src/client/provider.tsx](src/client/provider.tsx)
- [src/client/route.ts](src/client/route.ts)
- [src/index.ts](src/index.ts)
- [src/navigation.ts](src/navigation.ts)
- [tests/bundle-patch.spec.ts](tests/bundle-patch.spec.ts)
- [tests/index.spec.ts](tests/index.spec.ts)
- [tests/navigation.spec.ts](tests/navigation.spec.ts)
- [tests/panel-deployment.spec.tsx](tests/panel-deployment.spec.tsx)
- [tests/panel-panel.spec.tsx](tests/panel-panel.spec.tsx)

</details>



### Purpose and Scope
This section details the client-side architecture of the management panel for `dsh-superagent`. It covers the root application shell (`src/client/app.tsx`), browser entry and slot registration (`src/client/index.tsx`), typed routing and session storage persistence (`src/client/route.ts`), reactive contexts and state polling (`src/client/provider.tsx`), session workspace navigation (`src/navigation.ts`), and the server-side plugin entry point and bundle configuration patching (`src/index.ts`).

Sources: `src/client/app.tsx:1-25`, `src/client/index.tsx:1-18`, `src/client/route.ts:1-10`, `src/client/provider.tsx:1-18`, `src/navigation.ts:1-12`, `src/index.ts:1-10`

---

## Panel Shell Architecture and App Component

The panel UI is embedded within the DeepSeek Harness (DSH) workspace as a main panel slot and a sidebar entry. The browser entry point registers localization dictionaries, injects the main panel component via `Mounted`, and configures the sidebar icon [src/client/index.tsx:50-58]().

The root component wrapper (`Mounted`) manages abort controllers for workspace session navigation and instantiates page forms [src/client/index.tsx:31-46](). The application layout (`App`) orchestrates global state, headers, live search execution, the glossary modal, and top-level navigation tabs (`overview`, `source`, `trigger`, `eval`, `execution`, `settings`) [src/client/app.tsx:1-19](), [src/client/route.ts:7-8]().

```mermaid
graph TD
  subgraph Natural_Language_Space ["Natural Language Space"]
    SidebarIcon["Sidebar Hammer Icon"]
    MainPanel["Main Management Panel"]
    GlossaryModal["Glossary & Legend Modal"]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    IndexApply["src/client/index.tsx:apply()"]
    MountedComp["src/client/index.tsx:Mounted()"]
    AppComp["src/client/app.tsx:App"]
    HeaderComp["src/client/app.tsx:Header()"]
    GlossaryComp["src/client/app.tsx:Glossary()"]
    SearchResultsComp["src/client/app.tsx:SearchResults()"]
  end

  SidebarIcon -->|Registers slot| IndexApply
  MainPanel -->|Renders via slot| MountedComp
  MountedComp -->|Passes props| AppComp
  AppComp -->|Renders root layout| HeaderComp
  HeaderComp -->|Toggles| GlossaryModal
  GlossaryModal --> GlossaryComp
  HeaderComp -->|Executes query| SearchResultsComp

  classDef ns fill:#f9f9f9,stroke:#333,stroke-width:2px;
  class Natural_Language_Space,Code_Entity_Space ns;
```
*Diagram 1: Association between UI concepts and code entities for panel shell rendering.*

Sources: `src/client/index.tsx:31-58`, `src/client/app.tsx:1-119`, `src/client/route.ts:7-17`

---

## Routing and Navigation

Panel routing is strongly typed via the `Route` union type in `src/client/route.ts`, supporting paths for overview, sources, triggers, evaluation decisions, execution tickets, and settings sub-groups [src/client/route.ts:11-17]().

```mermaid
graph TD
  subgraph Natural_Language_Space ["Natural Language Space"]
    RouteStorage["Session Storage Route Persistence"]
    RouteValidation["Route Validation & Sanitization"]
    SessionJump["DSH Session Workspace Jump"]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    RouteType["src/client/route.ts:Route"]
    ParseRoute["src/client/route.ts:parseRoute()"]
    InitialLocation["src/client/route.ts:initialLocation()"]
    RememberLoc["src/client/route.ts:remember()"]
    OpenKnownSession["src/navigation.ts:openKnownSession()"]
  end

  RouteStorage -->|Reads/Writes JSON| InitialLocation
  InitialLocation -->|Sanitizes via| ParseRoute
  ParseRoute -->|Validates against| RouteType
  RouteValidation --> RememberLoc
  SessionJump -->|Ensures catalog ready| OpenKnownSession

  classDef ns fill:#f9f9f9,stroke:#333,stroke-width:2px;
  class Natural_Language_Space,Code_Entity_Space ns;
```
*Diagram 2: Routing data flow and session navigation mapping.*

### Route Definition and Validation
The `parseRoute` function validates and normalizes untrusted stored routes from `sessionStorage`, dropping unrecognized query filters or obsolete tabs (such as the legacy `policy` tab) [src/client/route.ts:32-47](). Location history is preserved across reloads via `remember` and `initialLocation` [src/client/route.ts:53-67]().

### Session Workspace Navigation
When navigating to an active worker or orchestrator session, `openKnownSession` checks the session catalog state (`sessions.list`), triggers a refresh if not ready, and ensures the target session exists before calling the workspace opener callback [src/navigation.ts:14-23](). If the catalog fails or lists no such session, a `SessionNavigationError` is thrown with code `'not-ready'` or `'not-listed'` [src/navigation.ts:9-20]().

Sources: `src/client/route.ts:1-67`, `src/navigation.ts:1-23`

---

## Providers, State Polling, and Action Framework

State synchronization and context injection are handled by `PanelProvider` in `src/client/provider.tsx`. It provides two React contexts: `Panel` (static context containing navigation, caller utilities, and toast notifications) and `PanelState` (dynamic state containing current server state, errors, reload triggers, and active run counts) [src/client/provider.tsx:9-40]().

### State Polling and Restart Detection
`PanelProvider` polls the backend `/state` endpoint at a configurable interval (default 5000ms) [src/client/provider.tsx:74-89](). When a restart occurs (detected via network failure), polling frequency dynamically increases to 1000ms until the host answers again, incrementing the `restarts` counter so dependent views refetch [src/client/provider.tsx:85-93]().

### Action Runner Hook
The `useAction` hook wraps asynchronous mutations with re-entrancy protection (`running.current`), busy state tracking (`setBusy`), automatic reloading, and error notification via toast banners [src/client/provider.tsx:42-56]().

Sources: `src/client/provider.tsx:1-108`

---

## Plugin Registration and Bundle Patching

### Server-Side Initialization
The backend entry point `src/index.ts` exports the Cordis plugin definition for `dsh-superagent` [src/index.ts:7-10](). It disables DSH's auto-generated settings page (`ctx.settings.configure({ auto: false }, ctx.fiber)`) because the embedded React management panel provides its own configuration UI [src/index.ts:12-13]().

### Restart and Configuration Lifecycle
Volatile settings update in place without restarts, while structural account updates trigger a Cordis fiber restart (`ctx.fiber.restart()`) [src/index.ts:14-20](). Upon recovery, `describe()` is called to keep open configuration forms synchronized [src/index.ts:18-20]().

### Bundle Presets (`cordis.patch.yml`)
Bundle patching defines isolated agent execution environments (`WORKER_PRESET` and `ROUTER_PRESET`) with constrained sandbox timeouts, disabled interactive tools (`@deepseek-ai/dsh-tool-ask-user`, `@deepseek-ai/dsh-tool-present`), and tailored file-system access permissions [tests/bundle-patch.spec.ts:29-73]().

Sources: `src/index.ts:1-27`, `tests/bundle-patch.spec.ts:29-73`

---

# Page: UI Primitives and Styling

# UI Primitives and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/client.css](src/client/client.css)
- [src/client/controls.tsx](src/client/controls.tsx)
- [src/client/css.d.ts](src/client/css.d.ts)
- [src/client/marks.ts](src/client/marks.ts)
- [src/client/widgets.tsx](src/client/widgets.tsx)
- [tests/class-docs.spec.ts](tests/class-docs.spec.ts)
- [tests/client.spec.tsx](tests/client.spec.tsx)
- [tests/controls.spec.tsx](tests/controls.spec.tsx)
- [tests/fixtures/panel.tsx](tests/fixtures/panel.tsx)
- [tests/marks.spec.ts](tests/marks.spec.ts)
- [tests/styles.spec.ts](tests/styles.spec.ts)

</details>



## Purpose and Scope

This page documents the UI primitive layer, styling architecture, and design tokens of the `dsh-superagent` management panel. The UI system is structured to decouple context-free design elements from context-aware panel widgets, utilizing DeepSeek Harness (DSH) design tokens (`--dsw-alias-*`) for native visual integration. The scope covers low-level control primitives (`src/client/controls.tsx`), shared domain widgets (`src/client/widgets.tsx`), design token styling (`src/client/client.css`), domain-to-visual state mappers (`src/client/marks.ts`), and rigorous style/documentation validation tests (`tests/styles.spec.ts`, `tests/controls.spec.tsx`, `tests/class-docs.spec.ts`).

Sources: [src/client/controls.tsx:1-4](), [src/client/widgets.tsx:1-8](), [src/client/client.css:1-2](), [src/client/marks.ts:1-5]()

---

## 1. Context-Free UI Primitives (`controls.tsx`)

The primitives layer provides unopinionated, accessible, and context-free UI building blocks. It mirrors DSH UI primitives markup and keyboard navigation conventions without creating a hard runtime dependency on internal package APIs, verified by `tests/controls.spec.tsx` [tests/controls.spec.tsx:12-18]().

### Key Component Architecture
* **`Icon` & `IconName`**: Renders SVG icons from a centralized path lookup map (`ICON_PATHS`) with configurable sizing [src/client/controls.tsx:11-52]().
* **`Button`**: Supports variants (`primary`, `ghost`, `outline`) and sizes (`md`, `sm`) with optional leading icons [src/client/controls.tsx:54-60]().
* **`Tag` & `Pill`**: Categorization tags and toggleable filter pills supporting states like `outline`, `neutral`, `success`, `warning`, `danger` [src/client/controls.tsx:62-70]().
* **`SegmentedTabs` & `SegmentedControl`**: Implement keyboard navigation via `walk(...)`, handling arrow keys (`ArrowLeft`, `ArrowRight`, `Home`, `End`) with automatic tab wrapping and focus management [src/client/controls.tsx:72-119]().

```mermaid
graph TD
    A["User Input Keyboard Event"] --> B["walk [src/client/controls.tsx:72-82]"]
    B --> C["SegmentedTabs [src/client/controls.tsx:85-112]"]
    B --> D["SegmentedControl [src/client/controls.tsx:113-119]"]
    C --> E["DOM Focus via requestAnimationFrame"]
    D --> E
    
    Sources: [src/client/controls.tsx:72-119]()
```

Sources: [src/client/controls.tsx:1-119](), [tests/controls.spec.tsx:12-18]()

---

## 2. Shared Domain Widgets (`widgets.tsx`)

Domain-aware widgets consume panel contexts and domain data structures to render high-level layout elements, metadata blocks, and confirmation flows.

### Widget Surface
* **`Section` & `Hint`**: Standardized card section wrappers supporting optional counters, hint icons (`InfoTip`), badges, and action toolbars [src/client/widgets.tsx:24-36]().
* **`MarkdownLite`**: Safely parses a constrained subset of Markdown (headings, lists, paragraphs, bold, inline code, and links) utilizing `src/client/markdown.ts` blocks without parsing raw HTML strings [src/client/widgets.tsx:51-60]().
* **`ConfirmButton`**: Wraps dangerous actions in a modal dialog prompt backed by `useAction` state management [src/client/widgets.tsx:75-90]().
* **`When`**: Renders precise timestamps mapped through localization routines (`when`, `fullTime`) [src/client/widgets.tsx:12-15]().

```mermaid
graph TD
    A["Markdown Input String"] --> B["readableMarkers [src/client/widgets.tsx:54]"]
    B --> C["markdownBlocks [src/client/widgets.tsx:54]"]
    C --> D["Inlines Parsing [src/client/widgets.tsx:55]"]
    D --> E["Safe HTML Element Output"]
    
    Sources: [src/client/widgets.tsx:51-60]()
```

Sources: [src/client/widgets.tsx:1-121]()

---

## 3. Styling, Layout, and Design Tokens (`client.css`)

Panel styling relies entirely on DSH design tokens prefixed with `--dsw-alias-*` [src/client/client.css:1-2](). Layout structures utilize CSS container queries (`container-type: inline-size`) to ensure responsive scaling inside embedded Plugin Manager views (`.dt-embedded`) or standalone pages (`.dt-page`) [src/client/client.css:2-7]().

### Style Architecture Rules
* **Strict Formatting Rules**: Verified by `tests/styles.spec.ts`, CSS rules must adhere to a single-line property format and selectors cannot be duplicated within the same block [tests/styles.spec.ts:17-29]().
* **Dead Code Elimination**: The style test suite ensures that every `.dt-*` class defined in `client.css` is actively referenced by code or template literal prefixes within the client sources [tests/styles.spec.ts:9-15]().

Sources: [src/client/client.css:1-71](), [tests/styles.spec.ts:1-29]()

---

## 4. Domain State Markers (`marks.ts`)

Domain entities (Tickets, Threads, Sources, and Decisions) do not render their visual status directly. Instead, `src/client/marks.ts` supplies pure mappers (`Mark` interfaces) that translate backend states into UI indicators consisting of localization keys, tag tones (`TagTone`), dot states (`DotState`), and icons (`IconName`) [src/client/marks.ts:1-57]().

### Mapping Functions
* **`ticketMark`**: Evaluates `TicketStage` and `ended` outcome parameters to assign warning, danger, or neutral tones [src/client/marks.ts:9-23]().
* **`threadMark`**: Maps thread lifecycle stages (`error`, `evaluating`, `queued`, `subscribed`, `dormant`, `unsubscribed`) to icon-dot pairs with item counts [src/client/marks.ts:27-38]().
* **`sourceMark`**: Evaluates source states (`missing`, `off`, `error`, `setup`, `starting`, `paused`, `ready`) [src/client/marks.ts:40-46]().
* **`decisionMark`**: Maps decision outcomes (`accept`, `reopen`, `stop`, `ignore`, `unavailable`, `wouldAccept`), highlighting observe-mode overrides (`wouldAccept`) [src/client/marks.ts:49-57]().

```mermaid
graph TD
    A["Backend Domain Model"] -->|TicketStage| B["ticketMark [src/client/marks.ts:9]"]
    A -->|ThreadRow| C["threadMark [src/client/marks.ts:35]"]
    A -->|SourceStatusRow| D["sourceMark [src/client/marks.ts:46]"]
    A -->|DecisionOutcome| E["decisionMark [src/client/marks.ts:55]"]
    
    B --> F["UI Mark Object: { label, tone, dot, icon }"]
    C --> F
    D --> F
    E --> F
    
    Sources: [src/client/marks.ts:9-57]()
```

Sources: [src/client/marks.ts:1-57](), [tests/marks.spec.ts:1-37]()

---

## 5. Verification and Contract Tests

The UI subsystem is protected by rigorous automated tests validating dependency boundaries, JSDoc coverage, and styling standards.

* **`tests/class-docs.spec.ts`**: Ensures that every `class` declaration in `src` includes a preceding JSDoc block [tests/class-docs.spec.ts:1-19]().
* **`tests/controls.spec.tsx`**: Verifies accessibility contracts (such as focus restoration, Tab trapping in `Modal` [tests/controls.spec.tsx:41-81](), arrow key navigation in `SegmentedTabs` [tests/controls.spec.tsx:83-98]()), and ensures no direct imports of `@deepseek-ai/dsh-client-ui-primitives` runtime packages occur [tests/controls.spec.tsx:12-18]().
* **`tests/client.spec.tsx`**: Tests async polling (`usePoll`) behavior, error boundaries, and locale bindings [tests/client.spec.tsx:1-123]().

```mermaid
graph TD
    A["Test Runner Vitest"] --> B["class-docs.spec.ts [tests/class-docs.spec.ts:9]"]
    A --> C["controls.spec.tsx [tests/controls.spec.tsx:12]"]
    A --> D["styles.spec.ts [tests/styles.spec.ts:9]"]
    A --> E["client.spec.tsx [tests/client.spec.tsx:52]"]
    
    B --> F["JSDoc Verification"]
    C --> G["DOM Accessibility & Focus Traps"]
    D --> H["CSS Token & Selector Linting"]
    E --> I["API Polling & Panel Rendering"]
    
    Sources: [tests/class-docs.spec.ts:1-19](), [tests/controls.spec.tsx:1-98](), [tests/styles.spec.ts:1-29](), [tests/client.spec.tsx:1-123]()
```

Sources: [tests/class-docs.spec.ts:1-19](), [tests/controls.spec.tsx:1-98](), [tests/styles.spec.ts:1-29](), [tests/client.spec.tsx:1-123]()

---

# Page: Panel Screens

# Panel Screens

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/admission.ts](src/admission.ts)
- [src/app/execution-environment.ts](src/app/execution-environment.ts)
- [src/app/views/overview.ts](src/app/views/overview.ts)
- [src/app/views/records.ts](src/app/views/records.ts)
- [src/client/deployment.tsx](src/client/deployment.tsx)
- [src/client/eval.tsx](src/client/eval.tsx)
- [src/client/execution.tsx](src/client/execution.tsx)
- [src/client/overview.tsx](src/client/overview.tsx)
- [src/client/rows.tsx](src/client/rows.tsx)
- [src/client/thread.tsx](src/client/thread.tsx)
- [src/client/ticket.tsx](src/client/ticket.tsx)
- [src/client/trigger.tsx](src/client/trigger.tsx)
- [src/deployment.ts](src/deployment.ts)
- [tests/panel-eval.spec.tsx](tests/panel-eval.spec.tsx)
- [tests/panel-execution.spec.tsx](tests/panel-execution.spec.tsx)
- [tests/panel-overview.spec.tsx](tests/panel-overview.spec.tsx)
- [tests/panel-settings.spec.tsx](tests/panel-settings.spec.tsx)
- [tests/panel-trigger.spec.tsx](tests/panel-trigger.spec.tsx)
- [tests/settings.spec.ts](tests/settings.spec.ts)
- [tests/timeline.spec.ts](tests/timeline.spec.ts)

</details>



The management panel user interface is an embedded React single-page application located under `src/client/` [tests/panel-overview.spec.tsx:4-5](). It provides operators with live visibility and administrative control over the `dsh-superagent` orchestrator engine, surfacing triggers, evaluation decisions, ticket lifecycles, executor status, policy rules, and system deployments.

---

## 1. Overview Screen

The overview screen serves as the primary dashboard (`OverviewPage`), aggregating urgent human-action items, system operational health issues, 24-hour flow counters, and executor slot utilization [src/client/overview.tsx:61-103]().

### Implementation & Data Flow
`OverviewPage` polls the backend API via `usePoll` targeting the `GET overview` endpoint [src/client/overview.tsx:64](). The view renders four primary sections:
1. **Pending Tickets (`pendingTickets`)**: List of tickets currently requiring human intervention (`data.person`), rendering each via `TicketLine` with question contexts and immediate retry, stop, or external channel links [src/client/overview.tsx:75-78]().
2. **System Problems (`problems`)**: Active issues (`data.problems`) processed by `ProblemLine`, ranging from misconfigured deployment probes and paused executor states to dead source pollers and unjudged evaluation timeouts [src/client/overview.tsx:11-59, 80-83]().
3. **24-Hour Flow Metrics (`lastDay`)**: Counters reflecting received, filtered, judged, accepted, and dropped triggers over the past 24 hours [src/client/overview.tsx:84-93]().
4. **Executor Load (`term.executor`)**: Current worker slot consumption metrics (`running`, `maxWorkers`, `queued`, `idle`) [src/client/overview.tsx:94-101]().

```mermaid
graph TD
  A["OverviewPage"] --> B["usePoll('GET overview')"]
  B --> C["data.person (TicketLine)"]
  B --> D["data.problems (ProblemLine)"]
  B --> E["data.flow (24h Stats)"]
  B --> F["data.executor (Worker Slots)"]
  D --> G["POST triggers/:id/requeue"]
  D --> H["POST decisions/:id/dismiss"]
  D --> I["POST executor/pause"]
  
  classDef default stroke:#000,fill:none;
```
Sources: `src/client/overview.tsx:61-103`, `tests/panel-overview.spec.tsx:9-36`

---

## 2. Execution and Ticket Screens

The execution tier screen (`ExecutionPage`) and individual ticket inspection screen (`TicketPage`) expose the runtime state of worker sessions and ticket progressions [tests/panel-execution.spec.tsx:10-110]().

### Ticket Lifecycle and Views
* **Execution Status**: Displays worker pool statistics (`running / maxWorkers`, `queued`, `idle`) and lists tickets categorized by their current operational state (`open`, `idle`, `ended`) [tests/panel-execution.spec.tsx:10-26]().
* **Ticket Detail (`TicketPage`)**: Accessible via `TicketLine` navigation, `TicketPage` renders stage markers, input history (`InputList`), assignment history (`Assignments`), and security mandate specifics (`MandateDetails`) [src/client/ticket.tsx:1-103]().
* **Input Folding**: `InputList` uses `automatedRuns` to fold consecutive automated messages from identical bot senders, presenting the newest entry with an expandable history of older events [src/client/ticket.tsx:32-38]().

```mermaid
graph TD
  A["ExecutionPage"] -->|GET tickets?state=open| B["TicketRow List"]
  B -->|Click Ticket Title| C["TicketPage"]
  C --> D["MandateDetails (src/client/ticket.tsx)"]
  C --> E["InputList (automatedRuns)"]
  C --> F["Assignments (Running/Ended Workers)"]
  C --> G["POST tickets/:id/stop"]
  C --> H["POST tickets/:id/retry"]
  
  classDef default stroke:#000,fill:none;
```
Sources: `src/client/execution.tsx`, `src/client/ticket.tsx:1-103`, `tests/panel-execution.spec.tsx:10-51`

---

## 3. Eval Screen and Policy Configuration

The evaluation screen (`EvalStatus`) functions as the system's decision log, while its associated settings tabs manage orchestrator policy rules and source admission configurations [src/client/eval.tsx:1-39]().

### Decision Log and Filters
`EvalStatus` queries the `GET decisions` endpoint, supporting query parameter filters defined in `DECISION_FILTERS` (e.g., `work`, `ignore`, `stop`, `reopen`) and 24-hour window constraints [src/client/eval.tsx:15-19](). 
* **Policy Rule Editor (`RuleRow`)**: Manages structured instruction blocks, dynamic rule renaming, duplication, removal, and enable/disable switches [src/client/eval.tsx:41-68]().
* **Source Admission Tables (`AdmissionTable`)**: Renders row views for source channels and permits fine-grained matrix configurations across cells like `listedUnaddressed`, `unlistedAddressed`, and `unlistedUnaddressed` [src/client/eval.tsx:70-112]().

```mermaid
graph TD
  A["EvalStatus"] -->|GET decisions| B["DecisionLog List"]
  B --> C["DecisionLine (src/client/rows.tsx)"]
  A --> D["Settings Block: Policy Rules"]
  D --> E["RuleRow (Instruction/Name)"]
  A --> F["Settings Block: Admission Tables"]
  F --> G["AdmissionTable (Cell Matrix)"]
  
  classDef default stroke:#000,fill:none;
```
Sources: `src/client/eval.tsx:15-112`, `src/client/rows.tsx:78-102`

---

## 4. Thread and Trigger Screens

The thread management and trigger timeline screens (`ThreadPage`) render chronological sequences of events across external channels with gap-free pagination [src/client/thread.tsx:1-117]().

### Timeline Pagination (`useThreadTimeline`)
The hook `useThreadTimeline` manages pagination and synchronization for thread events:
* Polls the newest thread page via `GET threads/:key` with a limit [src/client/thread.tsx:75]().
* Detects gaps between polled pages and deep-linked target triggers using `gapBetween` and `mergeTimeline` [src/client/thread.tsx:61-66]().
* Automatically fetches historical items via `around` or `before` cursor parameters when a deep-linked trigger or older page is requested [src/client/thread.tsx:80-107]().
* Renders disposition tags (`dispositionQueued`, `dispositionEvaluating`, `tagFiltered`, decision outcomes) via `triggerTags` [src/client/thread.tsx:12-26]().

```mermaid
graph TD
  A["ThreadPage"] --> B["useThreadTimeline(key, target)"]
  B -->|GET threads/:key?limit=50| C["Newest Poll Data"]
  C --> D{Gap or Missing Target?}
  D -->|Yes| E["GET threads/:key?around=target"]
  D -->|Back Pagination| F["GET threads/:key?before=cursor"]
  B --> G["TriggerItem List (Timeline)"]
  G --> H["POST triggers/:id/requeue"]
  
  classDef default stroke:#000,fill:none;
```
Sources: `src/client/thread.tsx:57-115`, `tests/panel-trigger.spec.tsx:10-76`

---

## 5. Settings and Deployment Screens

Configuration blocks and machine deployment parameters are edited via specialized settings forms equipped with optimistic concurrency guards and drafting state hooks [src/client/eval.tsx:8-11]().

* **Draft Management (`useBlockDraft`)**: Preserves user edits across remounts, syncing modifications locally and merging server-side revision conflicts [tests/panel-eval.spec.tsx:27-58]().
* **Deployment Validation**: Surfaces configuration errors, CLI paths, repository permissions, and probe statuses for external tools like `gh` and Feishu bots [src/deployment.ts:87-103]().

```mermaid
graph TD
  A["Settings Screen"] --> B["useBlockDraft (Local Storage)"]
  B --> C["Optimistic Concurrency Check (Revision)"]
  C -->|Success| D["PUT settings/:block"]
  C -->|Conflict| E["SettingsConflict Error Handler"]
  A --> F["Policy Sync Trigger"]
  F --> G["POST policy-sync/:id"]
  
  classDef default stroke:#000,fill:none;
```
Sources: `src/client/eval.tsx:8-11`, `tests/settings.spec.ts:18-42`

---

# Page: Localization

# Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locale/en.json](locale/en.json)
- [locale/zh.json](locale/zh.json)
- [prompts/worker.md](prompts/worker.md)
- [src/client/locales.ts](src/client/locales.ts)
- [src/client/text.ts](src/client/text.ts)
- [tests/locales.spec.ts](tests/locales.spec.ts)

</details>



This page documents the localization architecture of `dsh-superagent`, covering the bilingual dictionaries (`[zh, en]`), glossary groupings, JSON locale overrides, and text utility helpers that format messages, reasons, and timestamps across the management panel UI.

## Overview and Architecture

The localization layer bridges the system's core domain and UI primitives with native language support for Chinese (`zh`) and English (`en`). It relies on structured dictionaries, helper functions for pluralization/placeholders, and specialized formatters for system reasons and health checks.

Title: Localization Subsystem Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["src/client/locales.ts"] -->|Defines| B["DshSuperagentKey"]
        C["src/client/text.ts"] -->|Consumes T, reasonLabel| B
        D["tests/locales.spec.ts"] -->|Validates Keys & Placeholders| A
        E["locale/zh.json & locale/en.json"] -->|Metadata Overrides| F["Panel Runtime"]
    end

    subgraph "Natural Language Space"
        G["Bilingual UI Dictionaries [zh, en]"]
        H["Reason and Error Formatting"]
        I["Relative Timestamp Formatting"]
    end

    A --> G
    C --> H
    C --> I

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[src/client/locales.ts:1-7]`, `[src/client/text.ts:1-9]`, `[tests/locales.spec.ts:1-13]`

---

## Bilingual Dictionaries (`locales.ts`)

The central dictionary is defined in `src/client/locales.ts` and exports bilingual string tuples in the format `[zh, en]`. These map keys (`DshSuperagentKey`) to their corresponding localized strings.

Title: Dictionary Aggregation Architecture
```mermaid
graph LR
    subgraph "Code Entity Space"
        K["src/client/locales.ts"] -->|Exports| L["zh / en dictionaries"]
        M["src/core/errors.ts"] -->|USER_ERRORS| K
        N["src/setup.ts"] -->|SETUP_PROBLEMS| K
        O["src/sources/host.ts"] -->|HEALTH_TEXT| K
    end

    subgraph "Natural Language Space"
        P["UI Translations"]
        Q["Error Codes"]
        R["System Health Messages"]
    end

    L --> P
    M --> Q
    O --> R

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[src/client/locales.ts:1-7]`, `[src/client/locales.ts:4-6]()`

### Structure of Dictionaries
* **Shared Actions & States:** Common UI elements such as `title`, `close`, `cancel`, `confirm`, `loading`, `offline`, and `serverError` `[src/client/locales.ts:8-32]()`.
* **Decision & Mode Tokens:** Mappings for actions like `'decision.accept'`, `'decision.reopen'`, and execution modes (`'mode.off'`, `'mode.observe'`, `'mode.auto'`) `[src/client/locales.ts:22-31]()`.
* **Health & Source Indicators:** Status labels for integrations (`'source.feishu'`, `'source.github'`) and component health metrics (`'health.runtime'`, `'health.models'`, `'health.evals'`) `[src/client/locales.ts:32-47]()`.

Sources: `[src/client/locales.ts:1-127]()`

---

## Text Helpers and Formatting (`text.ts`)

The `src/client/text.ts` module provides utility functions that consume translation functions (`T`) to normalize strings, format reasons, clean message markers, and compute relative timestamps.

Title: Text Processing Pipeline
```mermaid
graph TD
    subgraph "Code Entity Space"
        T1["src/client/text.ts:localized()"] -->|Selects zh/en| U1["Localized String"]
        T2["src/client/text.ts:reasonLabel()"] -->|Translates Reason Codes| U2["Formatted Reason String"]
        T3["src/client/text.ts:readableMarkers()"] -->|Cleans Placeholders| U3["Cleaned Markdown/Text"]
        T4["src/client/text.ts:when()"] -->|Intl.RelativeTimeFormat| U4["Relative/Absolute Date"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[src/client/text.ts:11-63]`

### Key Functions
* `localized(t, text)`: Resolves a `Localized` object or string based on the active language (`'zh'` or `'en'`) `[src/client/text.ts:11-12]()`.
* `actorName(t, actor)`: Returns the localized actor name or defaults to an automated notice string `[src/client/text.ts:13-14]()`.
* `reasonLabel(t, reason)`: Formats single or structured reasons (and reason batches) into user-facing text, truncating multi-line errors to 140 characters `[src/client/text.ts:22-33]()`.
* `readableMarkers(t, text)`: Replaces Feishu/GitHub internal placeholders (e.g., images, chat cards, media, and unknown user mentions) with localized labels `[src/client/text.ts:37-43]()`.
* `when(value, lang)`: Formats timestamps relative to current time using `Intl.RelativeTimeFormat` for recent events (< 24 hours) or full localized date strings otherwise `[src/client/text.ts:45-59]()`.

Sources: `[src/client/text.ts:1-64]`

---

## JSON Locale Overrides (`locale/*.json`)

Additional metadata and global configuration texts are stored in standalone JSON files under the `locale/` directory.

* `locale/zh.json`: Contains meta descriptions and application titles in Chinese `[locale/zh.json:1-6]()`.
* `locale/en.json`: Contains meta descriptions and application titles in English `[locale/en.json:1-6]()`.

Sources: `[locale/zh.json:1-6]`, `[locale/en.json:1-6]`

---

## Testing and Validation (`locales.spec.ts`)

To ensure dictionary integrity, `tests/locales.spec.ts` enforces contract tests that verify localization completeness across languages:

1. **Placeholder Consistency:** Verifies that both Chinese and English dictionary entries contain identical template placeholders (e.g., `{count}`, `{status}`) `[tests/locales.spec.ts:9-13]()`.
2. **Exhaustiveness Checks:** Asserts that every core reason code, user error code, and system health status has a corresponding translation in both languages `[tests/locales.spec.ts:27-42]()`.

Sources: `[tests/locales.spec.ts:1-47]`

---

# Page: Build, Testing, and Deployment

# Build, Testing, and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)

</details>



## Purpose and Scope

This page provides a high-level overview of the build tooling, test suite architecture, and operational deployment flows for `dsh-superagent`. The orchestration engine relies on a standardized build pipeline using `tsdown`, comprehensive test fixtures covering integration and contract domains, and robust operational scripts for lifecycle management inside DeepSeek Harness (DSH). 

For detailed implementation and configuration instructions, refer to the child pages:
- [Build and Tooling](#8.1) — covers `package.json` scripts, bundler/compiler configurations, patch files, and licensing.
- [Test Suite and Fixtures](#8.2) — covers test layout, mock fixtures, and contract verifications for prompts, docs, and styles.
- [Deployment and Operations](#8.3) — covers service scripts, deployment modules, health monitors, and upgrade flows.

---

## 8.1 Build and Tooling

The build system compiles TypeScript sources into a distributable bundle compatible with DeepSeek Harness plugin architectures. Package management and task execution are driven by `pnpm` [package.json:57](), utilizing `tsdown` for bundling library and client entry points [package.json:48](). Machine configuration and plugin wiring are controlled via profile patch files such as `cordis.patch.yml` [package.json:32]().

```mermaid
graph TD
    Pkg["package.json"] -->|pnpm build| Builder["tsdown"]
    Builder --> Artifacts["lib/index.js"]
    Artifacts --> Bundle["cordis.patch.yml"]
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: [package.json:31-33](), [package.json:47-48](), [package.json:57]*

For complete details on bundler configurations, dependency requirements, and compiler targets, see [Build and Tooling](#8.1).

---

## 8.2 Test Suite and Fixtures

Testing validation combines unit tests, integration suites, and contract assertions executed via `vitest` [package.json:50](). The test environment relies on modular fixtures covering host states, panel integrations, git environments, deployment state machines, and asynchronous concurrency runners to ensure deterministic evaluation loops.

For complete details on test layouts, fixture definitions, and prompt contract validations, see [Test Suite and Fixtures](#8.2).

---

## 8.3 Deployment and Operations

Operational management revolves around the service control script `scripts/dsh-superagent` and dedicated DSH profiles. The deployment workflow enforces strict isolation guidelines, prerequisite checks (`gh`, `lark-cli`, `tmux`), and state directory configurations to maintain robust background execution.

```mermaid
graph TD
    Script["scripts/dsh-superagent"] -->|start| Harness["dsh"]
    Harness --> App["src/app"]
    App --> Health["status"]
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: [package.json:1-125]*

For complete details on installation procedures, service start/stop commands, health monitoring, and migration steps, see [Deployment and Operations](#8.3).

---

# Page: Build and Tooling

# Build and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [cordis.patch.yml](cordis.patch.yml)
- [package.json](package.json)
- [src/infra/paths.ts](src/infra/paths.ts)
- [tsconfig.json](tsconfig.json)
- [tsdown.config.ts](tsdown.config.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



## Purpose and Scope

This page covers the build pipeline, project configuration, compilation tooling, test framework setup, Cordis bundle integration patches, and infrastructure path resolution for the `dsh-superagent` prototype. It details how source code written in TypeScript (`src/`) is type-checked via `tsc` [package.json:49-49](), bundled via `tsdown` [package.json:48-48]() into Node.js ESM libraries and browser-compatible CJS client chunks [tsdown.config.ts:10-13](), tested via `vitest` [package.json:50-50](), and injected into the DeepSeek Harness (DSH) runtime via Cordis configuration patches [cordis.patch.yml:1-3]().

Sources: [package.json:1-125](), [tsconfig.json:1-29](), [tsdown.config.ts:1-14](), [cordis.patch.yml:1-157]()

---

## 1. Package Configuration and Scripts

The project defines its package metadata, dependency boundaries, and build scripts in `package.json`. The codebase is structured as a private ES module (`"type": "module"`) targeting Node.js (`^22.19.0 || >=24.0.0`) and DSH runtime version `^0.2.1-alpha.2` [package.json:5-8,53-56]().

### NPM Scripts
The `scripts` section defines four core commands executed during development, continuous integration, and pre-release verification:
* `build`: Invokes `tsdown` to compile code and assets [package.json:48-48]().
* `typecheck`: Runs the TypeScript compiler (`tsc --noEmit`) to validate types across the codebase [package.json:49-49]().
* `test`: Executes test suites via `vitest run` [package.json:50-50]().
* `check`: Combines type checking, testing, and building into a single verification pipeline (`pnpm typecheck && pnpm test && pnpm build`) [package.json:51-51]().

### Dependencies and Peer Dependencies
* **Core Dependencies**: Includes `proper-lockfile` for file concurrency locking and `zod` for schema validation [package.json:58-61]().
* **Peer and Dev Dependencies**: Relies extensively on `@deepseek-ai/*` ecosystem packages (`dsh-agent`, `dsh-session`, `cordis`, `schemastery`, etc.) for runtime orchestration, session control, UI components, and tool registries [package.json:62-124]().

Sources: [package.json:1-125]()

```mermaid
graph TD
    A["pnpm check"] --> B["tsc --noEmit"]
    A --> C["vitest run"]
    A --> D["tsdown"]

    subgraph "Code Entity Verification"
    B
    C
    D
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Verification and Build Pipeline Mapping to Compilation Commands (`package.json` scripts)*
Sources: [package.json:47-52]()

---

## 2. Compilation and Bundling Pipeline

### TypeScript Compiler Configuration (`tsconfig.json`)
The project uses strict TypeScript compiler settings tailored for modern Node.js and React environments:
* **Target & Module**: `ES2024` target with `NodeNext` module resolution and `verbatimModuleSyntax` enabled [tsconfig.json:3-5]().
* **JSX**: Configured with `react-jsx` for React 18 component rendering [tsconfig.json:20-20]().
* **Scope**: Includes `src/`, `tests/`, and `tsdown.config.ts` [tsconfig.json:22-28]().

### Bundling Configuration (`tsdown.config.ts`)
`tsdown` handles production bundling across two distinct compilation targets [tsdown.config.ts:9-14]():
1. **Node.js ESM Target**: Compiles `src/index.ts`, `src/sources/github.ts`, and `src/sources/feishu.ts` into ESM modules under `lib/` with generated declaration files (`dts: true`), excluding external `@deepseek-ai/`, `zod`, and `proper-lockfile` dependencies from the bundle [tsdown.config.ts:10-10]().
2. **Browser Client Target**: Bundles `src/client/index.tsx` into a browser-compatible CJS format (`lib/client.js`), wrapping output in a module loader factory (`window.__ModuleLoader__.load(...)`) and employing a custom `raw` Vite-like plugin to import `.css` or text files as raw strings via `?raw` [tsdown.config.ts:5-13]().

Sources: [tsconfig.json:1-29](), [tsdown.config.ts:1-14]()

```mermaid
graph TD
    TS["src/**/*.ts"] --> TSDown["tsdown.config.ts"]
    TSX["src/client/index.tsx"] --> TSDown
    
    TSDown --> NodeLib["lib/index.js"]
    TSDown --> Sources["lib/github-watch.js & feishu-watch.js"]
    TSDown --> BrowserClient["lib/client.js"]

    style TS fill:none,stroke:#000,stroke-width:1px
    style TSX fill:none,stroke:#000,stroke-width:1px
    style TSDown fill:none,stroke:#000,stroke-width:2px
    style NodeLib fill:none,stroke:#000,stroke-width:1px
    style Sources fill:none,stroke:#000,stroke-width:1px
    style BrowserClient fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Bundling Architecture Mapping Source Files (`src/`) to Tsdown Targets (`lib/`) via `tsdown.config.ts`*
Sources: [tsdown.config.ts:9-14]()

---

## 3. Cordis Bundle Integration (`cordis.patch.yml`)

The `cordis.patch.yml` file acts as the DSH bundle configuration layer, defining how plugins and agent presets are injected into the runtime without manual configuration [cordis.patch.yml:1-3]().

### Injected Components
* **Plugins**: Inserts `dsh-superagent`, `dsh-superagent-github`, and optionally `dsh-superagent-feishu` (disabled by default) [cordis.patch.yml:4-12]().
* **Worker Preset (`dsh-superagent-worker-preset`)**: Configures `@deepseek-ai/dsh-agent-preset` for execution sessions. It restricts available tools (filesystem, shell, compaction, git, job waiting) and sets a 5-second timeout on foreground shell commands (`bash-sandbox`, `pwsh-sandbox`) before transferring them to background jobs [cordis.patch.yml:20-120]().
* **Router Preset (`dsh-superagent-router-preset`)**: Configures the main orchestrator session preset with minimal routing-only tools and a 5-second shell/job timeout, omitting subagents, web browsing, and file writing capabilities [cordis.patch.yml:121-157]().

Sources: [cordis.patch.yml:1-157]()

---

## 4. Test Suite and Runtime Path Resolution

### Test Configuration (`vitest.config.ts`)
Vitest is configured to run all test files matching `tests/**/*.spec.{ts,tsx}` [vitest.config.ts:3-3](). It shares a single React instance across DSH client packages and test suites via resolution deduplication (`dedupe: ['react', 'react-dom']`) to prevent React hook context errors during DOM testing [vitest.config.ts:2-3]().

### Asset Path Resolution (`src/infra/paths.ts`)
To locate packaged assets (prompts, skills, and configuration schemas) whether running from the TypeScript source tree or the compiled `lib/` directory, `src/infra/paths.ts` implements a root-detection mechanism [src/infra/paths.ts:1-20]().

* `packageRoot()`: Resolves the directory containing the package manifest by climbing up to 6 parent directories from `import.meta.url` and validating `package.json` name equality (`dsh-superagent`) [src/infra/paths.ts:7-19]().
* `packagePath(...parts)`: Combines the package root with relative asset paths [src/infra/paths.ts:20-20]().

Sources: [vitest.config.ts:1-3](), [src/infra/paths.ts:1-20]()

---

## 5. Licensing

The project is distributed under the MIT License, permitting free use, modification, and distribution subject to copyright and license notice retention [LICENSE:1-21]().

Sources: [LICENSE:1-21]()

---

# Page: Test Suite and Fixtures

# Test Suite and Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/views/text.ts](src/app/views/text.ts)
- [src/client/client.css](src/client/client.css)
- [src/client/controls.tsx](src/client/controls.tsx)
- [src/client/markdown.ts](src/client/markdown.ts)
- [src/infra/commands.ts](src/infra/commands.ts)
- [tests/client.spec.tsx](tests/client.spec.tsx)
- [tests/commands.spec.ts](tests/commands.spec.ts)
- [tests/controls.spec.tsx](tests/controls.spec.tsx)
- [tests/deployment.spec.ts](tests/deployment.spec.ts)
- [tests/docs.spec.ts](tests/docs.spec.ts)
- [tests/fixtures/async.ts](tests/fixtures/async.ts)
- [tests/fixtures/deployment.ts](tests/fixtures/deployment.ts)
- [tests/fixtures/host.ts](tests/fixtures/host.ts)
- [tests/fixtures/panel.tsx](tests/fixtures/panel.tsx)
- [tests/markdown.spec.ts](tests/markdown.spec.ts)
- [tests/styles.spec.ts](tests/styles.spec.ts)

</details>



The test suite and fixtures module provides a testing harness built on Vitest, utilizing specialized fixtures, mock CLI binaries, JSDOM environments, and asynchronous coordination utilities to test the orchestration engine, application layer, UI panels, and subprocess infrastructure without external network dependencies.

Sources: [tests/deployment.spec.ts:1-41](), [tests/fixtures/host.ts:1-20](), [tests/fixtures/async.ts:1-18]()

---

## 1. Test Suite Layout and Organization

The test files reside in the `tests/` directory and are partitioned into unit, integration, and UI component tests. Key test files include:
- `tests/deployment.spec.ts`: Verifies deployment resolution, configuration schemas, and mock CLI execution (`gh`, `lark-cli`) [tests/deployment.spec.ts:42-101]().
- `tests/commands.spec.ts`: Validates the `Commands` subprocess wrapper, environment isolation, and error handling for GitHub and Feishu integrations [tests/commands.spec.ts:1-61]().
- `tests/client.spec.tsx`: Runs under a JSDOM environment to test panel navigation, search behaviors, localization, and fallback states [tests/client.spec.tsx:1-60]().
- `tests/docs.spec.ts`: Enforces documentation conventions, consecutive numbering, and architectural module table integrity [tests/docs.spec.ts:37-68]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        DeploymentConfig["Deployment Configuration & Setup"]
        SubprocessOperations["Account-Isolated Subprocess Runs"]
        PanelComponentTests["React UI Component Rendering"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        tests_deployment_spec["tests/deployment.spec.ts"]
        tests_commands_spec["tests/commands.spec.ts"]
        tests_client_spec["tests/client.spec.tsx"]
        src_infra_commands_Commands["src/infra/commands.ts:Commands"]
        src_deployment_resolveDeployment["src/deployment.ts:resolveDeployment"]
    end

    DeploymentConfig --> tests_deployment_spec
    tests_deployment_spec --> src_deployment_resolveDeployment
    SubprocessOperations --> tests_commands_spec
    tests_commands_spec --> src_infra_commands_Commands
    PanelComponentTests --> tests_client_spec

    classDef default stroke:#000,fill:none;
```
Sources: [tests/deployment.spec.ts:1-41](), [tests/commands.spec.ts:1-21](), [tests/client.spec.tsx:1-12](), [tests/docs.spec.ts:37-68]()

---

## 2. Core Test Fixtures

Test fixtures encapsulate stateful subsystems, asynchronous coordination, and mock services required to test complex orchestration workflows.

### Host and Agent Fixtures
`tests/fixtures/host.ts` sets up an in-memory DSH host running a configured `Runtime` instance with Feishu and GitHub sources, providing mock agents, a background job registry (`jobRegistry`), and subagent execution runtimes (`subagentRuntime`) [tests/fixtures/host.ts:1-118]().
- `feishu(id, text, overrides)`: Generates structured Feishu mention triggers from test users [tests/fixtures/host.ts:25-29]().
- `jobRegistry(owner)`: Simulates DSH's job tools, maintaining bash jobs, execution statuses, output signals, and wake/kill lifecycles [tests/fixtures/host.ts:48-86]().
- `subagentRuntime(agents)`: Implements subagent spawning, child session management, and descendant draining [tests/fixtures/host.ts:94-118]().

Sources: [tests/fixtures/host.ts:1-118]()

### Deployment and Machine Fixtures
`tests/fixtures/deployment.ts` defines default machine configurations and mock deployment properties for testing [tests/fixtures/deployment.ts:1-19]().
- `Config(overrides)`: Validates state directories and basic setup parameters [tests/deployment.spec.ts:43-52]().
- `machineOf(config)`: Resolves active runtime limits and configuration references [tests/deployment.spec.ts:20]().
- `testDeployment(overrides)`: Supplies a `Deployment` object configured with mock paths for `gh` and `lark-cli` [tests/commands.spec.ts:15]().

Sources: [tests/deployment.spec.ts:42-57](), [tests/fixtures/deployment.ts:1-19]()

### Asynchronous Coordination
`tests/fixtures/async.ts` provides promise-based utilities for managing timing and concurrency in asynchronous test blocks [tests/fixtures/async.ts:1-18]().
- `deferred<T>()`: Creates an externally resolvable promise with decoupled `resolve` and `reject` callbacks [tests/fixtures/async.ts:5-10]().
- `track(promise)`: Observes whether a promise has settled without awaiting it inline [tests/fixtures/async.ts:11-16]().
- `sleep(ms)`: A simple timeout wrapper [tests/fixtures/async.ts:17]().
- `waitUntil(check, timeout)`: Polls a condition function until it evaluates to true using `vi.waitFor` [tests/fixtures/async.ts:18]().

Sources: [tests/fixtures/async.ts:1-18]()

---

## 3. Subprocess and Command Testing

The `Commands` wrapper (`src/infra/commands.ts`) executes `gh`, `lark-cli`, and `git` subprocesses under configured deployment accounts [tests/commands.spec.ts:19-23](). Tests in `tests/commands.spec.ts` and `tests/deployment.spec.ts` use temporary directories containing shell script shims to simulate CLI behaviors, exit codes, and error payloads without invoking real external binaries [tests/deployment.spec.ts:13-36](), [tests/commands.spec.ts:18-61]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        SubprocessSimulation["Mock CLI Subprocess Interaction"]
        ErrorMapping["Command Error and Exit Parsing"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        tests_commands_spec["tests/commands.spec.ts"]
        tests_deployment_spec["tests/deployment.spec.ts"]
        src_infra_commands_Commands["src/infra/commands.ts:Commands"]
        src_infra_commands_commandError["src/infra/commands.ts:commandError"]
        src_sources_feishu_feishuKind["src/sources/feishu.ts:feishuKind"]
    end

    SubprocessSimulation --> tests_commands_spec
    tests_commands_spec --> src_infra_commands_Commands
    tests_deployment_spec --> src_infra_commands_Commands
    ErrorMapping --> tests_commands_spec
    tests_commands_spec --> src_infra_commands_commandError
    src_infra_commands_Commands --> src_sources_feishu_feishuKind

    classDef default stroke:#000,fill:none;
```
Sources: [tests/deployment.spec.ts:10-36](), [tests/commands.spec.ts:18-61](), [src/infra/commands.ts:1-58]()

---

## 4. UI, Markdown, and Component Tests

Panel component tests in `tests/client.spec.tsx` and `tests/controls.spec.tsx` run in a simulated `jsdom` environment [tests/client.spec.tsx:1-11](), [tests/controls.spec.tsx:1-10](). They verify client-side search behavior, glossary rendering, route persistence, accessibility keyboard navigation (such as Escape key closures and Tab wrapping in modals), and fallback states when the backend orchestrator server is unreachable [tests/client.spec.tsx:43-50](), [tests/controls.spec.tsx:41-81](). Markdown parser tests in `tests/markdown.spec.ts` validate block-level and inline linkification rules [tests/markdown.spec.ts:4-29]().

Sources: [tests/client.spec.tsx:1-123](), [tests/controls.spec.tsx:1-98](), [tests/markdown.spec.ts:1-29]()

---

## 5. Contract Tests for Documentation, Styles, and Code Organization

The test suite validates contract consistency across several dimensions:
- `tests/docs.spec.ts`: Checks that all markdown documents in `docs/` are numbered consecutively from `000`, local links resolve correctly, and module tables match existing files in `src/` and `tests/` [tests/docs.spec.ts:37-68]().
- `tests/styles.spec.ts`: Enforces that `src/client/client.css` contains only styles utilized by components, adheres to a strict single-rule-per-line format, and maintains unique selectors within blocks [tests/styles.spec.ts:9-29]().
- `tests/controls.spec.tsx`: Verifies import boundaries, ensuring panel modules do not import deepseek runtime packages directly (type-only imports allowed) and verifying cyclic dependency avoidance across client files [tests/controls.spec.tsx:12-34]().

Sources: [tests/docs.spec.ts:37-68](), [tests/styles.spec.ts:9-29](), [tests/controls.spec.tsx:12-34]()

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SETUP.md](SETUP.md)
- [docs/006-deployment.md](docs/006-deployment.md)
- [scripts/dsh-superagent](scripts/dsh-superagent)
- [src/client/deployment.tsx](src/client/deployment.tsx)
- [src/deployment.ts](src/deployment.ts)
- [src/infra/health.ts](src/infra/health.ts)
- [tests/service-script.spec.ts](tests/service-script.spec.ts)

</details>



This page details the service management script, deployment configuration schema, startup verification probes, health monitoring registry, and operations UI for `dsh-superagent`. It covers how the orchestrator service is controlled, configured, verified, and monitored across upgrades and runtime operations.

## 8.3.1 Service Script and Lifecycle Management (`scripts/dsh-superagent`)

The orchestrator service lifecycle is managed by a standalone Python utility script, `scripts/dsh-superagent` [scripts/dsh-superagent:1-7](). This script interacts with DeepSeek Harness (DSH) profiles, local tmux sessions, and the management HTTP API without disrupting other active tmux instances [scripts/dsh-superagent:2-3]().

### Core Functions and State Machine

The script defines several operational verbs and diagnostic helpers:
- `control(profile)`: Resolves and initializes the local control directory under `.artifacts/profiles/{profile}` [scripts/dsh-superagent:30-34]().
- `stopped(profile)`: Checks whether an intentional stop marker exists (`manually-stopped`) [scripts/dsh-superagent:37-39]().
- `processes(profile)`: Scans active system processes using `ps` to find running `node` or `dsh` instances serving the specified profile [scripts/dsh-superagent:71-79]().
- `state(url)`: Queries the management API endpoint `/orchestrator/api/state` with an `x-orchestrator-request` header to retrieve component health and setup error codes [scripts/dsh-superagent:81-96]().
- `outcome(pids, current)`: Computes CLI exit codes based on process counts and API states [scripts/dsh-superagent:113-120]().

Exit codes returned by `status`, `start`, and `restart`:
- `0`: Service is running normally and healthy.
- `1`: Stopped, duplicated, unreachable, or reporting a runtime error [scripts/dsh-superagent:4-5]().
- `2` (`PART_ERROR`): Running, but a non-runtime component (such as a Source integration) reports an error [scripts/dsh-superagent:5, 98, 107-110]().
- `3` (`SETUP_WAITS`): Running and awaiting operator setup [scripts/dsh-superagent:6, 99, 116-117]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language / User Commands"]
        UserStart["scripts/dsh-superagent start"]
        UserStatus["scripts/dsh-superagent status"]
        UserStop["scripts/dsh-superagent stop"]
    end

    subgraph CodeEntitySpace["Code Entities in scripts/dsh-superagent"]
        ProcFn["processes(profile)"]
        StateFn["state(url)"]
        OutcomeFn["outcome(pids, current)"]
        StopFn["stop(args, intentional)"]
    end

    UserStart --> ProcFn
    UserStatus --> StateFn
    StateFn --> OutcomeFn
    UserStop --> StopFn

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Title: Service Management Command Routing*  
*Sources: [scripts/dsh-superagent:30-149](), [tests/service-script.spec.ts:1-106]()*

---

## 8.3.2 Deployment Configuration and Startup Probes (`src/deployment.ts`)

Plugin configuration and deployment verification are handled by `src/deployment.ts` [src/deployment.ts:1-1](). This module validates machine limits, absolute directory paths, and GitHub CLI identities.

### Configuration Schema

The plugin configuration is defined using Schemastery (`s`) and Zod (`z`) [src/deployment.ts:5-7](). The main `Config` object specifies core parameters:
- `stateDir`: Absolute path required for the database, locks, worker shims, git configuration, and ticket working directories [src/deployment.ts:15-16]().
- `promptMaxChars`: Volatile integer bounding saved prompt configurations [src/deployment.ts:17-18]().
- `admissionContextMaxPages`: Volatile integer limiting thread pages read during trigger assessments [src/deployment.ts:19-20]().
- `admissionContextTimeoutMs`: Volatile timeout limit for context reads [src/deployment.ts:21-23]().

The `machineOf()` function validates configuration keys against the schema, rejecting unknown properties and mapping deprecated configuration keys to their new locations [src/deployment.ts:37-43]().

### Startup Probes and CLI Resolution

Before fully activating, the engine runs deployment verification checks using `resolveDeployment()` [src/deployment.ts:87-103](). It executes verification steps via a `workerProbe` wrapper that invokes commands through DSH's subprocess runtime with isolated environment paths [src/deployment.ts:71-76]().

```mermaid
graph TD
    subgraph NaturalLanguageConcept["Deployment Verification Concepts"]
        ValidateConfig["Validate Machine Settings"]
        ResolveAgentCLI["Resolve Agent CLI Binaries"]
        VerifyUser["Verify GitHub Account & Permissions"]
    end

    subgraph CodeEntitySpace["src/deployment.ts Functions"]
        ConfigValid["machineOf(config)"]
        ResolveDep["resolveDeployment(machine, github, probe, path)"]
        ExecCheck["executable(accounts.cli, path, workerBin)"]
        ProbeUser["probe([cli, 'api', 'user'])"]
        ProbeRepo["probe([cli, 'api', repos/remote])"]
    end

    ValidateConfig --> ConfigValid
    ResolveAgentCLI --> ResolveDep
    ResolveDep --> ExecCheck
    ExecCheck --> ProbeUser
    ProbeUser --> ProbeRepo

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Title: Deployment Verification and CLI Resolution Flow*  
*Sources: [src/deployment.ts:37-103](), [src/setup.ts:1-39]()*

---

## 8.3.3 Health Monitoring and Health Board (`src/infra/health.ts`)

Component health reporting across the orchestrator engine is coordinated through a central `HealthBoard` registry located in `src/infra/health.ts` [src/infra/health.ts:1-15]().

### Implementation and Single-Writer Ownership

The `HealthBoard` enforces a single-writer ownership model per entry name to prevent conflicting state updates [src/infra/health.ts:12-15](). 
- `claim(name, initial)`: Registers a component name, returning a `HealthEntry` handle with `get()`, `set(health)`, and `release()` methods [src/infra/health.ts:18-33]().
- Claimed components include the core Runtime, Effects queue, Sessions, `DshExecutor`, Settings, and `SourceRegistry` [src/infra/health.ts:13]().
- Health entries track states such as `ready`, `paused`, `loading`, `unavailable`, and `error` [scripts/dsh-superagent:91-92](), [src/client/deployment.tsx:49-51]().

Sources: [src/infra/health.ts:1-35]()

---

## 8.3.4 Operations Panel, Settings, and Upgrades (`src/client/deployment.tsx`)

Management of deployment parameters and host-level settings is exposed through the embedded React panel UI in `src/client/deployment.tsx` [src/client/deployment.tsx:1-10]().

### Panel Views and Draft State Management

The UI uses `DeploymentPage` and `usePageForm` to bind DSH configuration forms to editable control elements [src/client/deployment.tsx:26-84]().
- `MACHINE_LIMITS` restricts edits to `promptMaxChars`, `admissionContextMaxPages`, and `admissionContextTimeoutMs` [src/client/deployment.tsx:20-21]().
- The `useDraft` hook manages local editing states, optimistic updates, revisions, and mutation diff operations (`set` / `unset`) against the DSH config store [src/client/deployment.tsx:38-46]().
- Read-only modes are automatically enforced when running in remote memory modes or while configuration forms are loading or unavailable [src/client/deployment.tsx:48-51]().

Sources: [src/client/deployment.tsx:1-98](), [docs/006-deployment.md:1-112](), [SETUP.md:1-75]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/007-architecture.md](docs/007-architecture.md)
- [src/client/locales.ts](src/client/locales.ts)
- [src/core/evals.ts](src/core/evals.ts)
- [src/core/model.ts](src/core/model.ts)
- [src/core/stage.ts](src/core/stage.ts)
- [src/infra/environment.ts](src/infra/environment.ts)
- [tests/environment.spec.ts](tests/environment.spec.ts)
- [tests/fixtures/git.ts](tests/fixtures/git.ts)
- [tests/runtime.spec.ts](tests/runtime.spec.ts)
- [tests/stage.spec.ts](tests/stage.spec.ts)

</details>



## Purpose and Scope

This page defines the core domain terms, infrastructural primitives, and architectural concepts used across the `dsh-superagent` codebase. It serves as a reference manual bridging natural language domain concepts (`docs/001-domain.md`) to their concrete representations in the TypeScript source tree under `src/core/` and `src/app/`.

Sources: [docs/001-domain.md:1-56](), [docs/007-architecture.md:1-25]()

---

## Core Domain Terms

### Trigger
An immutable event produced by an external source (such as Feishu or GitHub). It contains untrusted external data, timestamps, actor references, and source-native metadata.
- **Code Definition:** `Trigger` interface in [src/core/model.ts:23-39]()
- **Role:** The atomic unit of intake, idempotence, and audit.

Sources: [src/core/model.ts:23-39]()

### Thread
A time-ordered sequence of triggers belonging to a single logical conversation or issue stream (defined by the source). Threads maintain evaluation states, subscription lists, and decision histories.
- **Code Definition:** `ThreadRef` and thread key derivation in [src/core/model.ts:7-12]()
- **Role:** Provides evaluation boundaries and contextual grouping for incoming events.

Sources: [src/core/model.ts:7-12](), [docs/001-domain.md:29]()

### Mandate
An immutable authorization record generated when an evaluation accepts work. It records the policy version, scopes, strength, matched rules, and the originating sender's identity.
- **Code Definition:** `Mandate` and `MandateBasis` types in [src/core/model.ts:116-120]()
- **Role:** Separates authorization from context, specifying why an agent may perform work and how far that work may extend.

Sources: [src/core/model.ts:116-120](), [docs/001-domain.md:34]()

### Eval
The thread-level assessment of queued triggers performed by the assessor layer in two parts: a deterministic gate check and an LLM-based assessment.
- **Code Definition:** `Evals` class in [src/core/evals.ts:27-28]()
- **Role:** Decides whether new work starts, continues, or stops based on current policy and trigger batches.

Sources: [src/core/evals.ts:27-28](), [docs/001-domain.md:33]()

### Decision
The outcome of an evaluation. It determines whether the system accepts work, stops an active assignment, ignores triggers, or returns an unavailable status.
- **Code Definition:** `Decision` and `DecisionKind` types in [src/core/model.ts:93-94](), [src/core/evals.ts:13-14]()
- **Role:** Captures the concrete instruction resulting from an `Eval`.

Sources: [src/core/model.ts:93-94](), [src/core/evals.ts:13-14]()

### Ticket
A durable unit of authorized work managed by the core engine. Tickets track their own lifecycle stages independently of underlying execution runtimes, owning channels, inputs, and assignments.
- **Code Definition:** `Ticket` model and stage utilities in [src/core/stage.ts:9-21]()
- **Role:** Encapsulates the execution state and audit trail of a discrete agent task.

Sources: [src/core/stage.ts:9-21](), [docs/001-domain.md:35]()

### Assignment
The runtime binding of a ticket to an executor instance. Assignments track execution states (`pending`, `running`, `ended`) and capture worker reports and questions.
- **Code Definition:** `Assignment` and report structures in [tests/stage.spec.ts:4-5]()
- **Role:** Bridges the core domain ticket to external worker execution environments.

Sources: [tests/stage.spec.ts:4-5](), [docs/001-domain.md:36]()

Sources: [src/core/model.ts:23-120](), [src/core/evals.ts:13-28](), [src/core/stage.ts:9-21](), [docs/001-domain.md:27-36]()

---

## Architectural and Operational Primitives

### Worker Slot
A concurrency allocation slot managed by `DshExecutor` that limits how many parallel DeepSeek Harness sessions execute tickets simultaneously.
- **Code Definition:** Active session tracking in [tests/runtime.spec.ts:40]()

Sources: [tests/runtime.spec.ts:40]()

### Effect
A durable background action queued by core engine components or runtimes (such as sending messages or synchronization tasks) and processed asynchronously.
- **Code Definition:** Effect queue processing in [docs/007-architecture.md:41-43]()

Sources: [docs/007-architecture.md:41-43]()

### Outbox
The engine's reliable delivery port. It writes delivery receipts and queues reply effects in a single transaction, guaranteeing at-least-once delivery semantics via source registries.
- **Code Definition:** Outbox handler in [docs/007-architecture.md:41]()

Sources: [docs/007-architecture.md:41]()

### Disposition
The routing and processing record of a stored trigger, capturing whether it was filtered, evaluated, fanned out, or handed back.
- **Code Definition:** `TriggerDisposition` interface in [src/core/model.ts:42-61]()

Sources: [src/core/model.ts:42-61]()

### Fan-out
The automatic distribution of a trigger to all tickets subscribed to its target threads.
- **Code Definition:** Fan-out processing logic in [src/core/model.ts:51]() and [docs/001-domain.md:37]()

Sources: [src/core/model.ts:51](), [docs/001-domain.md:37]()

### Handback
An action where an executor rejects a trigger or follow-up as outside the scope of its assigned ticket, returning it to the thread evaluation queue.
- **Code Definition:** Handback tracking in [src/core/model.ts:57]()

Sources: [src/core/model.ts:57]()

### Pass
A periodic heartbeat loop executed by `Runtime` every few seconds to process due effects, evaluate pending thread triggers, and advance asynchronous workflows.
- **Code Definition:** Pass scheduler in [docs/007-architecture.md:40]()

Sources: [docs/007-architecture.md:40]()

### Source Kind
A pluggable integration driver defining how raw external events are consumed, authenticated, normalized into triggers, and replied to.
- **Code Definition:** Source plugin contracts in [docs/001-domain.md:27]()

Sources: [docs/001-domain.md:27]()

### Shim
A wrapper script written into the worker state directory to bind native CLIs (`gh`, `lark-cli`, `git`) to deployment-specific credentials while blocking disallowed commands.
- **Code Definition:** Environment writer and shim generator in [src/infra/environment.ts:75-78]()

Sources: [src/infra/environment.ts:75-78]()

Sources: [docs/007-architecture.md:40-43](), [src/core/model.ts:42-61](), [src/infra/environment.ts:75-78]()

---

## Natural Language Space to Code Entity Space Mappings

To assist developers in navigating the codebase, the following diagrams bridge abstract system components and domain terms to their precise implementation identifiers and file paths.

### Diagram 1: Domain Aggregates to Source Code Modules

```mermaid
flowchart TB
    subgraph NaturalLanguage["NaturalLanguageSpace"]
        Trigger["TriggerEvent"]
        Thread["ConversationThread"]
        Eval["EvaluationGateAndAssessor"]
        Ticket["AuthorizedWorkTicket"]
        Assignment["ExecutorAssignment"]
    end

    subgraph CodeSpace["CodeEntitySpace"]
        ModelTs["src/core/model.ts"]
        EvalsTs["src/core/evals.ts"]
        TicketsTs["src/core/tickets.ts"]
        EngineTs["src/core/engine.ts"]
    end

    Trigger -->|"defined by Trigger interface"| ModelTs
    Thread -->|"Thread & ThreadRef types"| ModelTs
    Eval -->|"Evals class & due()"| EvalsTs
    Ticket -->|"Ticket lifecycle methods"| TicketsTs
    Assignment -->|"Engine orchestration"| EngineTs
```
Sources: [src/core/model.ts:23-39](), [src/core/evals.ts:27-46](), [docs/007-architecture.md:46-60]()

### Diagram 2: Operational Subsystems to Runtime Classes

```mermaid
flowchart TB
    subgraph OpsLanguage["OperationalSpace"]
        PassScheduler["PeriodicPassesLoop"]
        OutboxPort["OutboxAndDeliveryReceipts"]
        EnvironmentShim["WorkerShimsAndIsolation"]
        CompositionRoot["RuntimeServiceHost"]
    end

    subgraph RuntimeCode["CodeEntitySpace"]
        PassesTs["src/app/passes.ts"]
        OutboxTs["src/app/outbox.ts"]
        EnvTs["src/infra/environment.ts"]
        RuntimeTs["src/app/runtime.ts"]
    end

    PassScheduler -->|"runPasses()"| PassesTs
    OutboxPort -->|"Outbox class"| OutboxTs
    EnvironmentShim -->|"writeEnvironment()"| EnvTs
    CompositionRoot -->|"Runtime class"| RuntimeTs
```
Sources: [docs/007-architecture.md:27-41](), [src/infra/environment.ts:75-78]()