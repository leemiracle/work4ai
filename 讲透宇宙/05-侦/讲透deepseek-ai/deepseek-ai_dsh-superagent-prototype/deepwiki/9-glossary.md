<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/dsh-superagent-prototype · page 9 Glossary · fetched 2026-11-19 -->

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