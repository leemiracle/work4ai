<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · page 8 Skills, Memory & Background Work · fetched 2026-11-13 -->

# Skills, Memory & Background Work

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/acl/acl-store.ts](src/acl/acl-store.ts)
- [src/api/app-skills.ts](src/api/app-skills.ts)
- [src/skills/skill-store.ts](src/skills/skill-store.ts)
- [test/skill-grant-autoload.test.ts](test/skill-grant-autoload.test.ts)
- [test/skills-visible.test.ts](test/skills-visible.test.ts)

</details>



This section covers the four primary capability systems that empower agents to operate autonomously, persistently, and collaboratively within QM. While the core orchestrator manages the turn lifecycle, these subsystems provide the agent with specialized tools, long-term context, scheduled triggers, and loop-driven execution workflows.

## System Overview

The interaction between these systems allows an agent to transition from a stateless chat interface to a persistent teammate equipped with specialized capabilities and background autonomy. 

*   **Skills** provide the "verbs"—pre-defined capabilities and workflows that agents can discover and execute [src/skills/skill-store.ts:80-96]().
*   **Memory** provides the "context"—a durable record of facts, preferences, and history isolated by scope.
*   **Crons, Monitors & Triggers** provide the "autonomy"—the ability to schedule tasks, watch background processes, and wake agents based on environmental changes.
*   **Loops, Inbox & Ship Gate** provide the "coordination"—structured recurring workflows, item ledgers, and gated publishing mechanisms.

### Natural Language to Code Entity Mapping

The following diagram bridges how high-level agent concepts map to specific code entities within the runtime.

**Concept to Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Learn a new skill""]
        B[""Remember this fact""]
        C[""Run this every morning""]
        D[""Run a recurring loop""]
    end

    subgraph "Code Entity Space"
        A1["SkillStore"]
        A2["SkillPackStore"]
        B1["MemoryService"]
        B2["NotebookGrammar"]
        C1["Scheduler"]
        C2["CronStore"]
        D1["LoopStore"]
        D2["LoopRunner"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    D --> D1
    D --> D2
```
**Sources:** [src/skills/skill-store.ts:80-96](), [src/acl/acl-store.ts:37-77]()

---

## Skills System

The Skills system is the mechanism for extending agent capabilities. Unlike raw sandbox tools, skills are structured packages containing prompts, tool definitions, and metadata. They follow a formal lifecycle from draft to published status and can be aggregated into "Skill Packs" imported via Git [src/api/app-skills.ts:98-104]().

QM distinguishes between built-in "seed skills" and user-defined skills. The system handles collision detection and materialization of these skills into the agent's prompt space based on the current scope's permissions [test/skills-visible.test.ts:39-48]().

For details on the skill lifecycle, frontmatter parsing, `SkillStore`, `PackStore`, and Git-based synchronization, see **[Skills System](#8.1)**.

**Skill Component Relationships**
```mermaid
flowchart LR
    subgraph "Storage"
        SS["SkillStore"]
        SPS["SkillPackStore"]
        SBS["SkillBundleStore"]
    end

    subgraph "Processing"
        SP["SkillPackFetcher"]
        SE["SkillSyncEngine"]
    end

    SP --> SPS
    SPS --> SE
    SE --> SS
    SS --> SBS
```
**Sources:** [src/skills/skill-store.ts:80-96](), [src/api/app-skills.ts:98-104]()

---

## Memory System

Memory in QM is structured as a "Notebook" of facts. The `MemoryService` manages how agents capture and recall information using a bullet-fact grammar [test/skill-grant-autoload.test.ts:28-70](). 

Memory is strictly isolated by `ScopeId`. A fact remembered in a private session is not visible in a shared channel unless explicitly promoted. The system supports various strategies, including per-turn capture and periodic consolidation, alongside provider relays [test/skills-visible.test.ts:39-48]().

For details on the notebook grammar, memory strategies, Postgres backend, and providers, see **[Memory System](#8.2)** and **[Memory Providers & Memorable Relay](#8.2.1)**.

**Memory Flow**
```mermaid
sequenceDiagram
    participant A as AgentOrchestrator
    participant M as MemoryService
    participant DB as PostgresMemoryStore

    A->>M: recall(scopeId)
    M->>DB: queryFacts
    DB-->>M: factsList
    M-->>A: formattedNotebook

    Note over A, M: Turn Execution

    A->>M: capture(newFacts)
    M->>M: parseNotebookGrammar
    M->>DB: upsertConsolidate
```
**Sources:** [src/skills/skill-store.ts:80-96](), [test/skills-visible.test.ts:39-48]()

---

## Crons, Monitors & Triggers

Background work allows QM to function as an active participant rather than a reactive responder. This is handled by interconnected components that schedule, monitor, and deliver notifications:

1.  **Crons:** Scheduled jobs managed by the `Scheduler` and backed by `pg-boss`.
2.  **Monitors:** A broker system that watches background processes using pattern matching.
3.  **Triggers & Delivery:** Mechanisms to wake the agent, routing results through the `DeliveryStore` to notify users across surfaces.

For details on the scheduler tick loop, job queuing, wake routing, and ambient surface cache, see **[Crons, Monitors & Triggers](#8.3)**.

**Background Execution Architecture**
```mermaid
graph TD
    subgraph "Core Process"
        SCH["SchedulerTick"]
        MB["MonitorBroker"]
    end

    subgraph "Queue and Persistence"
        PGB["pgBossQueue"]
        CS["CronStore"]
        DS["DeliveryStore"]
    end

    SCH --> PGB
    PGB --> CS
    MB --> DS
    DS -->|Wake| ORC["AgentOrchestrator"]
```
**Sources:** [src/skills/skill-store.ts:80-96](), [src/acl/acl-store.ts:37-77]()

---

## Loops, Inbox & Ship Gate

The `src/loops` subsystem provides structured execution loops, item ledgers, and deployment gating. It enables agents to run continuous background loops (such as inbox ingestion, review loops, or maintenance tasks) with safety governors and explicit output stores [src/api/app-skills.ts:98-104]().

Key components include the loop store and fire mechanism, runner daemon, governor policies, item ledgers, output stores, and ship gate grants that control when agent-produced code or artifacts can be deployed or published to production surfaces.

For details on loop execution, item views, real-time inbox synchronization, ship gates, and the web-ui inbox surface, see **[Loops, Inbox & Ship Gate](#8.4)**.

**Loop and Ship Gate Flow**
```mermaid
graph TD
    subgraph "Loop Subsystem"
        LS["LoopStore"]
        LR["LoopRunner"]
        GV["Governor"]
    end

    subgraph "Gating & Output"
        IL["ItemLedger"]
        OS["OutputStore"]
        SG["ShipGateGrants"]
    end

    LS --> LR
    LR --> GV
    GV --> IL
    IL --> OS
    OS --> SG
```
**Sources:** [src/skills/skill-store.ts:80-96](), [src/api/app-skills.ts:98-104]()

---

