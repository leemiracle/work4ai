<!-- source: DeepWiki mcp.deepwiki.com · repo ShadowSwaps/REA-Reconstruction-Companion · extra page Blueprint, Implementation & Reconstruction Methods · fetched 2026-11-16 -->

# Blueprint, Implementation & Reconstruction Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/rea-reconstruction-companion/references/blueprint.md](skills/rea-reconstruction-companion/references/blueprint.md)
- [skills/rea-reconstruction-companion/references/implementation.md](skills/rea-reconstruction-companion/references/implementation.md)
- [skills/rea-reconstruction-companion/references/reconstruction-methods.md](skills/rea-reconstruction-companion/references/reconstruction-methods.md)
- [skills/rea-reconstruction-companion/references/research-basis.md](skills/rea-reconstruction-companion/references/research-basis.md)

</details>



## Purpose and Scope

This page details the reference manuals governing specification, architectural decomposition, and systematic rebuilding workflows within the `REA-Reconstruction-Companion` skill: `skills/rea-reconstruction-companion/references/blueprint.md`, `skills/rea-reconstruction-companion/references/implementation.md`, and `skills/rea-reconstruction-companion/references/reconstruction-methods.md`. These files provide structured methodologies for product investigation, finding ledgers, incremental implementation slices, boundary validation, and empirical test oracles.

Sources: `skills/rea-reconstruction-companion/references/blueprint.md:1-79`, `skills/rea-reconstruction-companion/references/implementation.md:1-60`, `skills/rea-reconstruction-companion/references/reconstruction-methods.md:1-49`

---

## 1. Specification Structure and Blueprint Design (`blueprint.md`)

The blueprint specification workflow structures investigation findings, functional requirements, and architecture design into separate views before code is written [skills/rea-reconstruction-companion/references/blueprint.md:1-58](). 

### Product Mapping and Finding Ledgers
Investigations begin by capturing user roles, triggers, and execution chains:
```
trigger -> handler -> domain logic/state -> API/IPC/storage/job -> result -> user-visible outcome
```
Observed facts and inferences are tracked using a finding ledger containing local finding IDs, REA Evidence IDs, precision file/function locations, supporting/conflicting evidence, and the remaining uncertainty [skills/rea-reconstruction-companion/references/blueprint.md:21-34].

### Requirements, Architecture, and Roadmap
Requirements are decoupled from incidental implementation details using stable IDs, preconditions, inputs, expected behaviors, and testable acceptance criteria [skills/rea-reconstruction-companion/references/blueprint.md:38-48]. Architecture views separate original components from proposed reconstruction components across modules, runtime processes, deployment boundaries, and persistent data flows [skills/rea-reconstruction-companion/references/blueprint.md:54-58].

```mermaid
graph TD
    subgraph "Natural Language Space"
      NL_UserJourney["User Jobs & Workflows"]
      NL_Requirements["Product Acceptance Criteria"]
    end

    subgraph "Code Entity Space"
      BP_Doc["blueprint.md"]
      BP_Ledger["Finding Ledger & Evidence IDs"]
      BP_Arch["Architecture Views & Contracts"]
      IMPL_Slice["Implementation Slices"]
    end

    NL_UserJourney --> BP_Doc
    NL_Requirements --> BP_Ledger
    BP_Doc --> BP_Arch
    BP_Arch --> IMPL_Slice

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Translating Natural Language Product Requirements into Structured Blueprint Entities.*

Sources: `skills/rea-reconstruction-companion/references/blueprint.md:1-79`

---

## 2. Incremental Implementation Strategy (`implementation.md`)

Once a blueprint is established, implementation proceeds via vertical slices rather than monolithic rewrites [skills/rea-reconstruction-companion/references/implementation.md:5-8].

### Coherent Increments
For applications or features, development initiates with a small vertical slice through the real entry point, domain logic, required dependencies, and observable result [skills/rea-reconstruction-companion/references/implementation.md:7-13]:
1. Select requirement IDs and acceptance scenarios.
2. Define or refine interfaces, state transitions, and data invariants.
3. Implement coherent behavior with normal development tools.
4. Run focused tests and inspect actual behavior through the relevant entry point.
5. Compare against specifications and reference behaviors.
6. Fix mismatches, update decisions, traceability, and implementation status.

### Parity and Completion Matrix
Parity is managed across three distinct dimensions to prevent code generation from being mistaken for verification [skills/rea-reconstruction-companion/references/implementation.md:47-56]:
- **Scope/design**: Required for parity, intentional difference, or out of scope.
- **Implementation**: Not started, partial, implemented, or blocked.
- **Verification**: Verified against reference; tested against proposed specification; partially tested; untested; or failed.

| Dimension | States | Purpose |
| :--- | :--- | :--- |
| **Scope/Design** | Required, Intentional Difference, Out of Scope | Defines boundary alignment with original system. |
| **Implementation** | Not Started, Partial, Implemented, Blocked | Tracks current code generation progress. |
| **Verification** | Verified, Tested, Partially Tested, Untested, Failed | Establishes empirical evidence of correctness. |

Sources: `skills/rea-reconstruction-companion/references/implementation.md:1-60`

---

## 3. Behavioral Verification & Reconstruction Methods (`reconstruction-methods.md`)

Verification relies on repeatable observations, decompiler assumptions, state recovery, and rigorous test oracles [skills/rea-reconstruction-companion/references/reconstruction-methods.md:1-49].

### Repeatable Observation and Decompiler Assumptions
Every experiment requires a scenario ID capturing tool versions, launch arguments, initial states, configuration, and environment contexts [skills/rea-reconstruction-companion/references/reconstruction-methods.md:5-10]. Decompiled pseudocode is treated as a tool-produced interpretation; function boundaries, signatures, data layouts, and analysis warnings must be validated against lower-level evidence or bounded runtime observations [skills/rea-reconstruction-companion/references/reconstruction-methods.md:17-20].

### Comparison and Test Oracles
Test oracles establish whether reconstruction outputs are acceptable [skills/rea-reconstruction-companion/references/reconstruction-methods.md:35-44]:
- **Reference Comparison**: Replay equivalent inputs against original and rebuild using differential testing [skills/rea-reconstruction-companion/references/reconstruction-methods.md:39].
- **Independent Specification/Model**: Test against documented contracts or domain models [skills/rea-reconstruction-companion/references/reconstruction-methods.md:40].
- **Properties and Metamorphic Relations**: Test justified relationships between related runs (e.g., lossless export/import roundtrips) [skills/rea-reconstruction-companion/references/reconstruction-methods.md:41].
- **Stateful Testing**: Generate action sequences and compare state invariants after each step [skills/rea-reconstruction-companion/references/reconstruction-methods.md:42].

```mermaid
graph TD
    subgraph "Natural Language Space"
      NL_Hypothesis["Behavioral Hypothesis & Scenario"]
    end

    subgraph "Code Entity Space"
      RM_Obs["reconstruction-methods.md: Repeatable Observation"]
      RM_Oracle["Test Oracle Selection"]
      Val_Ref["Reference Comparison / Differential Testing"]
      Val_State["Stateful Sequence Testing"]
    end

    NL_Hypothesis --> RM_Obs
    RM_Obs --> RM_Oracle
    RM_Oracle --> Val_Ref
    RM_Oracle --> Val_State

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Data Flow from Natural Language Behavioral Hypotheses to Code-Level Verification Oracles.*

Sources: `skills/rea-reconstruction-companion/references/reconstruction-methods.md:1-49`, `skills/rea-reconstruction-companion/references/research-basis.md:29-46`

---

