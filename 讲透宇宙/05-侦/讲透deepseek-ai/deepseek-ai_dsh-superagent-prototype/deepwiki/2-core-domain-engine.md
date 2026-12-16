<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/dsh-superagent-prototype · page 2 Core Domain Engine · fetched 2026-11-19 -->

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

