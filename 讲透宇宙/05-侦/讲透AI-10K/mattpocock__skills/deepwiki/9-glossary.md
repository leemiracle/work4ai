<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/skills · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/software-factory-skill.md](.changeset/software-factory-skill.md)
- [GLOSSARY.md](GLOSSARY.md)
- [README.md](README.md)
- [skills/engineering/README.md](skills/engineering/README.md)
- [skills/engineering/ask-matt/SKILL.md](skills/engineering/ask-matt/SKILL.md)
- [skills/in-progress/software-factory/EXAMPLE-TASKS.md](skills/in-progress/software-factory/EXAMPLE-TASKS.md)
- [skills/in-progress/software-factory/GIT-HOSTS.md](skills/in-progress/software-factory/GIT-HOSTS.md)
- [skills/in-progress/software-factory/OBSERVABILITY-PLATFORMS.md](skills/in-progress/software-factory/OBSERVABILITY-PLATFORMS.md)
- [skills/in-progress/software-factory/RUNNERS.md](skills/in-progress/software-factory/RUNNERS.md)
- [skills/in-progress/software-factory/SKILL.md](skills/in-progress/software-factory/SKILL.md)
- [skills/in-progress/software-factory/TICKET-TRACKERS.md](skills/in-progress/software-factory/TICKET-TRACKERS.md)

</details>



This glossary defines codebase-specific terms, architectural patterns, and specialized jargon used across the `skills` repository [README.md:92-94](). These terms form a **Ubiquitous Language** used by human maintainers and AI agents to ensure exact communication alignment during development, triage, and execution [README.md:131-135]().

---

## Core Architectural Concepts

The following terms govern module shape, testability, and architectural refinement as defined across engineering and design skills [README.md:111-164]().

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Deep Module** | A module with a small interface hiding a large amount of powerful behavior (high leverage). | [README.md:111-164]() |
| **Module** | Anything with an interface and an implementation (function, class, package, slice). | [skills/engineering/README.md:31-31]() |
| **Interface** | Everything a caller must know to use the module: types, invariants, error modes, ordering. | [skills/engineering/README.md:31-31]() |
| **Depth** | Leverage at the interface: a lot of behaviour behind a small interface. **Deep** = high leverage. | [README.md:111-164]() |
| **Shallow** | An anti-pattern where a module's interface is nearly as complex as its implementation. | [README.md:111-164]() |
| **Seam** | A place where you can alter behaviour without editing in that place; the location of an interface. | [README.md:111-164]() |
| **Adapter** | A concrete thing that satisfies an interface at a seam (e.g., a Postgres repo or an in-memory fake). | [README.md:111-164]() |
| **Leverage** | What callers get from depth: more capability per unit of interface they learn. | [README.md:111-164]() |
| **Locality** | Concentration of change, bugs, and knowledge in one place rather than spreading across callers. | [README.md:111-164]() |
| **Deepening Opportunity** | An area in the codebase identified by `/improve-codebase-architecture` where applying deep module principles would yield significant benefits. | [skills/engineering/ask-matt/SKILL.md:52-52]() |
| **Deletion Test** | A thought experiment: imagine deleting the module. If complexity vanishes, it was a pass-through. If it reappears across N callers, it was earning its keep. | [README.md:111-164]() |

### Code Entity Space: Architectural Relationships

The diagram below bridges natural language definitions to the conceptual roles they play in code structuring as defined in the `codebase-design` and `tdd` skills [README.md:111-164]().

```mermaid
graph TD
    subgraph "Module"
        Interface["Interface"]
        Implementation["Implementation"]
    end

    Caller["Caller_/_Test"] -- "Interacts_via" --> Interface
    Interface -- "Hides" --> Implementation

    Seam["Seam"] -- "Hosts" --> Interface
    Adapter["Adapter"] -- "Satisfies" --> Interface
    Adapter -- "Lives_at" --> Seam

    subgraph "Qualities"
        Depth["Depth"]
        Leverage["Leverage"]
        Locality["Locality"]
    end

    Interface -- "If_small_for_complex_logic" --> Depth
    Depth -- "Provides" --> Leverage
    Depth -- "Provides" --> Locality

    DeletionTest["Deletion_Test"] -- "Evaluates" --> Module
    DeepeningOpportunity["Deepening_Opportunity_[skills/engineering/ask-matt/SKILL.md:52-52]"] -- "Identifies_potential_for" --> Depth
```
Sources: [README.md:111-164](), [skills/engineering/ask-matt/SKILL.md:52-52]()

---

## Skills Framework & Execution

Terms regarding how skills are structured, distributed, and invoked within coding agents [README.md:25-97]().

*   **Skill**: A modular capability, typically Markdown-based with frontmatter, consumed by coding agents [README.md:1-1]().
*   **Flow**: A defined path through a sequence of skills (such as the idea-to-ship flow) [skills/engineering/ask-matt/SKILL.md:13-13]().
*   **Bucket**: A directory folder under `skills/` categorizing capabilities (e.g., `engineering/`, `productivity/`, `in-progress/`, `misc/`, `deprecated/`) [README.md:26-97]().
*   **Promoted / Non-promoted**: Promoted skills are stable and shipped as part of the core plugin distribution (`engineering/`, `productivity/`), whereas non-promoted skills reside in experimental or auxiliary buckets (`misc/`, `in-progress/`, `deprecated/`) [README.md:26-97]().
*   **User-invoked vs Model-invoked**: User-invoked skills can only be triggered by the human typing their exact name (`disable-model-invocation: true`), while model-invoked skills contain rich trigger phrasing allowing autonomous activation by the model [skills/engineering/ask-matt/SKILL.md:4-4](), [skills/engineering/README.md:5-23]().
*   **Smart Zone**: The context window (~150k tokens on state-of-the-art models) within which the model reasons sharply before degradation occurs [skills/engineering/ask-matt/SKILL.md:40-40]().
*   **Phase Boundary**: A logical stopping point (grilling, implementation, QA) where context should be evaluated (continue, clear, handoff, compact, subagent) [skills/engineering/ask-matt/SKILL.md:20-20]().
*   **Handoff**: A compact state document (portable markdown) used to bridge context windows or move work between isolated directories [skills/engineering/ask-matt/SKILL.md:20-23]().

Sources: [README.md:25-97](), [skills/engineering/ask-matt/SKILL.md:4-4](), [skills/engineering/README.md:5-23]()

---

## Grilling & Planning Primitives

Terms related to requirement gathering, specification refinement, and execution mapping [skills/engineering/ask-matt/SKILL.md:15-35]().

*   **Grilling**: A relentless interview loop that stress-tests an idea, plan, or decision before implementation begins [README.md:111-129]().
*   **Design Tree**: A model of a subject where high-level decisions branch into dependent sub-decisions during grilling [skills/engineering/ask-matt/SKILL.md:15-35]().
*   **Frontier**: The set of decisions whose prerequisites are all settled; the active set of questions to pose in a grilling session [skills/engineering/ask-matt/SKILL.md:27-27]().
*   **Round**: One full pass of asking the entire frontier at once in a numbered format during a grilling session [skills/engineering/ask-matt/SKILL.md:15-35]().
*   **Confirmation Gate**: The explicit user confirmation required at the end of a grilling session to lock in shared understanding before proceeding to downstream tasks [README.md:111-129]().
*   **Decision Ticket**: A `wayfinder` unit holding a question whose resolution is a decision, rather than a code slice to execute [GLOSSARY.md:15-16]().
*   **Tracer-bullet ticket**: A ticket representing a vertical slice of implementation cutting through all system layers to provide early feedback [skills/engineering/ask-matt/SKILL.md:25-26]().
*   **Task Graph**: A representation of tickets with blocking edges, where the completion of one ticket unblocks subsequent work, orchestrating parallel execution [skills/engineering/ask-matt/SKILL.md:27-27]().
*   **Integration Branch**: A single dedicated branch where all parallel work from implementer subagents is merged [skills/engineering/ask-matt/SKILL.md:27-27]().
*   **Spec**: A detailed specification of work synthesized from a conversation and published to the issue tracker via `/to-spec` [skills/engineering/ask-matt/SKILL.md:25-25]().

Sources: [README.md:111-129](), [skills/engineering/ask-matt/SKILL.md:15-35](), [GLOSSARY.md:15-16]()

---

## Documentation & Repository Lifecycle

Terms covering project documentation conventions, decision records, and release workflows [README.md:130-164]().

*   **GLOSSARY.md**: A project-specific glossary (formerly `CONTEXT.md`) that defines domain jargon and enforces vocabulary concision for agents [README.md:115-129](), [GLOSSARY.md:1-3]().
*   **GLOSSARY-MAP.md**: A file used in multi-context repositories to route and point to several bound `GLOSSARY.md` files [skills/engineering/ask-matt/SKILL.md:1-65]().
*   **ADR (Architectural Decision Record)**: A permanent record capturing hard-to-reverse or domain-specific architectural choices [README.md:131-132](), [skills/engineering/README.md:10-30]().
*   **Out-of-scope record**: A documented rationale explaining why an inbound issue or request was marked won't-fix or out of scope [skills/engineering/ask-matt/SKILL.md:46-48]().
*   **Changeset**: A metadata record tracking modifications to the skills repository for release management and versioning [.changeset/software-factory-skill.md:1-3]().
*   **Graduation**: The promotion lifecycle process by which a skill transitions from an experimental or in-progress bucket into a stable promoted bucket (`engineering/` or `productivity/`) [skills/engineering/ask-matt/SKILL.md:1-65]().

Sources: [README.md:115-164](), [GLOSSARY.md:1-3](), [.changeset/software-factory-skill.md:1-3]()

---

## Execution, Operational Jargon & Software Factory

Terms describing runtime utilities, risk assessment, verification primitives, and the software factory architecture model [skills/engineering/README.md:21-34](), [skills/in-progress/software-factory/SKILL.md:1-50]().

*   **Prototype Variant**: A structurally distinct version of a UI or logic prototype, typically toggled via a `PrototypeSwitcher` bar [skills/engineering/README.md:25-26]().
*   **Wizard Stage**: A step in an interactive bash script generated by the `/wizard` skill, guiding humans through manual infrastructure or configuration procedures [skills/engineering/README.md:34-34]().
*   **Merge Danger / One-Way Door / Blast Radius**: Risk assessment vectors used in pull requests. A **one-way door** is an irreversible or destructive change, a **two-way door** is easily reversible, and **blast radius** measures the extent of potential impact if faults occur [skills/engineering/README.md:33-33]().
*   **Primary vs Secondary Source**: Primary sources are authoritative originals (source code, committed tests, explicit user requirements) used to resolve contradictions; secondary sources are derived interpretations that carry lower priority [skills/engineering/README.md:21-34]().
*   **Software Factory**: A system of agents that turns tickets, PRs, and schedules into merged code deployed on remote infrastructure [skills/in-progress/software-factory/SKILL.md:7-8]().
  * **Task**: A kind of work the factory performs, defined once and run many times (e.g., review, explore, implement, ratchet) [skills/in-progress/software-factory/SKILL.md:11-13]().
  * **Run**: One execution of a task on one runner, from its trigger to its finish, treated as a black box [skills/in-progress/software-factory/SKILL.md:18-20]().
  * **Runner**: The disposable machine a run executes on; nothing survives the run [skills/in-progress/software-factory/SKILL.md:22-24]().
  * **Orchestrator**: The component that receives triggers, starts runs on runners, and records which runs are queued, in flight, or finished [skills/in-progress/software-factory/SKILL.md:40-42]().

### Code Entity Space: Triage and Documentation Workflow

The diagram below maps operational records and artifacts to their underlying issue tracking and structural components [GLOSSARY.md:7-20]().

```mermaid
graph TD
    Setup["/setup-matt-pocock-skills_[skills/engineering/README.md:13-13]"] -- "Configures" --> IssueTracker["Issue_Tracker_[GLOSSARY.md:7-8]"]
    Setup -- "Maps" --> TriageRole["Triage_Role_[GLOSSARY.md:18-19]"]

    IssueTracker -- "Hosts" --> Issue["Issue_[GLOSSARY.md:11-13]"]
    Issue -- "Can_be_a" --> DecisionTicket["Decision_Ticket_[GLOSSARY.md:15-16]"]
    Issue -- "Can_be_a" --> TracerBulletTicket["Tracer-bullet_Ticket_[skills/engineering/ask-matt/SKILL.md:25-26]"]
    Issue -- "May_result_in" --> OutOfScopeRecord["Out-of-scope_Record_[skills/engineering/ask-matt/SKILL.md:46-48]"]

    GlossaryMD["GLOSSARY.md_[GLOSSARY.md:1-3]"] -- "Unifies_Jargon_for" --> Issue
    GlossaryMapMD["GLOSSARY-MAP.md_[skills/engineering/ask-matt/SKILL.md:1-65]"] -- "Resolves_Contexts_to" --> GlossaryMD
    ADR["ADR_[skills/engineering/README.md:10-30]"] -- "Documents_Decisions_for" --> Issue
    Spec["Spec_[skills/engineering/ask-matt/SKILL.md:25-25]"] -- "Outlines_Work_for" --> Issue
    TaskGraph["Task_Graph_[skills/engineering/ask-matt/SKILL.md:27-27]"] -- "Structures" --> Issue
```
Sources: [GLOSSARY.md:7-20](), [skills/engineering/README.md:10-34](), [skills/engineering/ask-matt/SKILL.md:25-48](), [skills/in-progress/software-factory/SKILL.md:7-42]()