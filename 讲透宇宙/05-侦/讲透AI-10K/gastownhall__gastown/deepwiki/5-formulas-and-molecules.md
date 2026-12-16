<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/gastown · page 5 Formulas and Molecules · fetched 2026-11-19 -->

# Formulas and Molecules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/formula.go](internal/cmd/formula.go)
- [internal/cmd/formula_test.go](internal/cmd/formula_test.go)
- [internal/cmd/hooks_init.go](internal/cmd/hooks_init.go)
- [internal/cmd/rig_helpers.go](internal/cmd/rig_helpers.go)
- [internal/formula/formulas/mol-deacon-patrol.formula.toml](internal/formula/formulas/mol-deacon-patrol.formula.toml)
- [internal/formula/formulas/mol-polecat-work-monorepo-tdd.formula.toml](internal/formula/formulas/mol-polecat-work-monorepo-tdd.formula.toml)
- [internal/formula/formulas/mol-refinery-patrol.formula.toml](internal/formula/formulas/mol-refinery-patrol.formula.toml)
- [internal/formula/formulas/mol-witness-patrol.formula.toml](internal/formula/formulas/mol-witness-patrol.formula.toml)
- [internal/formula/formulas/tdd-cycle.formula.toml](internal/formula/formulas/tdd-cycle.formula.toml)
- [internal/formula/integration_test.go](internal/formula/integration_test.go)
- [internal/formula/parallel_test.go](internal/formula/parallel_test.go)
- [internal/formula/parser.go](internal/formula/parser.go)
- [internal/formula/parser_test.go](internal/formula/parser_test.go)
- [internal/formula/patrol_backoff_test.go](internal/formula/patrol_backoff_test.go)
- [internal/formula/types.go](internal/formula/types.go)

</details>



The **Formula and Molecule** system provides a structured framework for defining and executing multi-step agent workflows. While individual beads represent discrete units of work, Formulas act as reusable templates that define how these units relate, depend on one another, and are dispatched to agents. When a Formula is instantiated for execution, it becomes a **Molecule**—a live, stateful Directed Acyclic Graph (DAG) of work items.

## System Overview

The system bridges the gap between high-level intent (Natural Language Space) and concrete execution (Code Entity Space) by transforming TOML-defined templates into tracked beads and inter-agent communication.

### Code Entity Mapping

The following diagrams illustrate how the system concepts map to specific implementation entities and how the execution pipeline transforms a static definition into a live process.

**Diagram: Formula to Molecule Translation**
```mermaid
graph TD
    subgraph "Natural Language Space (Authoring)"
        [Formula_TOML] --> |"defines steps/legs"| [formula.Formula]
    end

    subgraph "Code Entity Space (Execution)"
        [formula.Formula] --> |"gt_formula_run"| [Molecule_Root_Bead]
        [Molecule_Root_Bead] --> |"contains"| [attached_molecule_ID]
        [Molecule_Root_Bead] --> |"parents"| [Step_Beads]
        [Step_Beads] --> |"assigned to"| [Polecat_Worktree]
    end

    [formula.Formula]:::code
    [Molecule_Root_Bead]:::code
    [Step_Beads]:::code
    
    classDef code font-family:monospace,font-weight:bold;
```
Sources: [internal/formula/types.go:28-58](), [internal/formula/parser.go:23-37](), [internal/cmd/formula.go:104-140]()

**Diagram: The Cook-Wisp-Bond Pipeline**
```mermaid
graph LR
    subgraph "Preparation"
        [TOML_File] --> |"ParseFile"| [formula.Formula]
        [formula.Formula] --> |"Cook"| [Wisp_Definition]
    end

    subgraph "Dispatch"
        [Wisp_Definition] --> |"gt_sling"| [Molecule_Bead]
        [Molecule_Bead] --> |"Bond"| [Polecat_Session]
    end

    [formula.Formula]:::code
    [Wisp_Definition]:::code
    [Molecule_Bead]:::code
    
    classDef code font-family:monospace,font-weight:bold;
```
Sources: [internal/formula/types.go:34-34](), [internal/formula/parser.go:13-20](), [internal/cmd/formula.go:40-68]()

## Core Concepts

### Formulas
A **Formula** is a static definition of a workflow, typically stored as a `.formula.toml` file. It specifies the type of orchestration, required input variables, and the sequence of steps or parallel "legs" to be executed.
*   **Types**: Supported types include `convoy` (parallel legs with synthesis), `workflow` (sequential steps), `expansion` (template-based), and `aspect` (multi-perspective analysis) [internal/formula/types.go:16-25]().
*   **Composition**: Formulas can inherit steps via `extends` and modify them using `compose` rules like `expand` [internal/formula/types.go:50-52]().
*   **Validation**: The parser performs cycle detection and dependency verification during the `Validate()` phase [internal/formula/parser.go:59-83](), [internal/formula/parser.go:213-230]().
*   **Agent Precedence**: Agent selection follows a strict hierarchy: Per-leg override > CLI flag (`--agent`) > Formula-level default > Rig/Town default [internal/cmd/formula.go:124-129](), [internal/cmd/formula_test.go:193-222]().

### Molecules
A **Molecule** is the runtime instance of a Formula. It consists of a "Root Bead" (the parent issue) and multiple "Step Beads" (child issues).
*   **State Tracking**: Agents track their progress through a molecule using the `gt hook` and `gt prime` commands, which materialize the formula steps as an interactive checklist.
*   **Wisp Lifecycle**: Ephemeral molecules (wisps) are used for orchestration. The **Swim Lane Rule** dictates that agents (like the Witness) may only close wisps they created to avoid killing active work molecules owned by other agents [internal/formula/formulas/mol-witness-patrol.formula.toml:23-34]().

## Workflow Orchestration

The system supports different orchestration models depending on the `FormulaType` [internal/formula/types.go:14-25]().

| Type | Execution Pattern | Use Case |
| :--- | :--- | :--- |
| **Workflow** | Sequential steps with `needs` dependencies [internal/formula/types.go:19-20](). | Standard agent tasks and multi-stage repairs (e.g., `mol-polecat-work`). |
| **Convoy** | Parallel "legs" followed by a `synthesis` step [internal/formula/types.go:17-18](). | Distributed reviews or broad code changes across rigs. |
| **Expansion** | Generates steps dynamically based on a template [internal/formula/types.go:21-22](). | Repeating a pattern across multiple files or targets. |
| **Aspect** | Parallel analysis from different perspectives [internal/formula/types.go:23-24](). | PRD or Implementation Plan reviews. |

## Patrol Automation Loops

A specialized class of formulas, known as **Patrol Formulas**, drive the background automation of Gas Town. These formulas define the infinite loops for infrastructure agents.

*   **`mol-deacon-patrol`**: The town-level watchdog loop. Handles heartbeats via `gt deacon heartbeat`, inbox callbacks, and orphan process cleanup [internal/formula/formulas/mol-deacon-patrol.formula.toml:1-101]().
*   **`mol-witness-patrol`**: Per-rig supervisor. Monitors polecat health, nudges stuck workers, and manages the persistent polecat lifecycle [internal/formula/formulas/mol-witness-patrol.formula.toml:1-50]().
*   **`mol-refinery-patrol`**: The merge queue processor. Verifies branches, runs tests, and merges code to target branches [internal/formula/formulas/mol-refinery-patrol.formula.toml:1-42]().

### Backoff and Abbreviated Mode
All patrol formulas implement an **Abbreviated Patrol Mode** to conserve tokens when the town is idle. When the `await-signal` or `await-event` command detects low activity (determined by `idle_cycles >= {{idle_effort_threshold}}`), agents skip intensive steps and burn ~10% of the tokens used in a full patrol [internal/formula/formulas/mol-deacon-patrol.formula.toml:38-73](), [internal/formula/patrol_backoff_test.go:17-31]().

## Child Pages

For detailed technical implementation and specific automation loops, see the following child pages:

*   **[Formula System: Authoring and Execution](#5.1)**: Detailed guide on the TOML format, variable interpolation, `TopologicalSort` logic, and the `gt formula` CLI commands [internal/formula/types.go:1-176](), [internal/formula/parser.go:275-300]().
*   **[Patrol Formulas: Witness, Refinery, and Deacon Loops](#5.2)**: Analysis of the core automation molecules that drive Gas Town's autonomous behavior, including step-by-step sequences, backoff mechanisms, and the "Discovery over Tracking" philosophy [internal/formula/formulas/mol-witness-patrol.formula.toml:1-100](), [internal/formula/patrol_backoff_test.go:8-70]().

Sources: [internal/formula/types.go:1-187](), [internal/formula/parser.go:1-274](), [internal/formula/formulas/mol-witness-patrol.formula.toml:1-200](), [internal/formula/formulas/mol-deacon-patrol.formula.toml:1-100](), [internal/formula/formulas/mol-refinery-patrol.formula.toml:1-108](), [internal/cmd/formula.go:1-215](), [internal/formula/patrol_backoff_test.go:1-133]()

---

