<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/dsh-superagent-prototype · page 1 Overview · fetched 2026-11-19 -->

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

