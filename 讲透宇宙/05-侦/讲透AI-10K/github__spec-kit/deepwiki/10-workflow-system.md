<!-- source: DeepWiki mcp.deepwiki.com · repo github/spec-kit · page 10 Workflow System · fetched 2026-11-19 -->

# Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/workflows.md](docs/reference/workflows.md)
- [src/specify_cli/bundler/services/references.py](src/specify_cli/bundler/services/references.py)
- [src/specify_cli/workflows/__init__.py](src/specify_cli/workflows/__init__.py)
- [src/specify_cli/workflows/_commands.py](src/specify_cli/workflows/_commands.py)
- [src/specify_cli/workflows/base.py](src/specify_cli/workflows/base.py)
- [src/specify_cli/workflows/catalog.py](src/specify_cli/workflows/catalog.py)
- [src/specify_cli/workflows/engine.py](src/specify_cli/workflows/engine.py)
- [src/specify_cli/workflows/steps/gate/__init__.py](src/specify_cli/workflows/steps/gate/__init__.py)
- [src/specify_cli/workflows/steps/shell/__init__.py](src/specify_cli/workflows/steps/shell/__init__.py)
- [tests/test_workflow_run_without_project.py](tests/test_workflow_run_without_project.py)
- [tests/test_workflows.py](tests/test_workflows.py)
- [tests/unit/test_bundler_references.py](tests/unit/test_bundler_references.py)
- [workflows/ARCHITECTURE.md](workflows/ARCHITECTURE.md)
- [workflows/PUBLISHING.md](workflows/PUBLISHING.md)
- [workflows/README.md](workflows/README.md)
- [workflows/speckit/workflow.yml](workflows/speckit/workflow.yml)
- [workflows/step-catalog.community.json](workflows/step-catalog.community.json)
- [workflows/step-catalog.json](workflows/step-catalog.json)

</details>



The **Workflow System** (introduced in v0.7.0) is a multi-step, resumable automation pipeline that orchestrates Spec Kit commands, AI interactions, and shell operations. It enables end-to-end Spec-Driven Development (SDD) cycles by defining sequences of steps in YAML, including control flow (loops, conditionals) and human review gates [workflows/README.md:1-24]().

### High-Level Architecture

The system is built around a `WorkflowEngine` that executes a `WorkflowDefinition` [src/specify_cli/workflows/engine.py:37-40](). Execution state is persisted to disk as `RunState`, allowing long-running processes to be paused and resumed across CLI sessions [src/specify_cli/workflows/engine.py:1-9](). The engine validates workflows against a schema (v1.0) before execution, checking for required fields like `workflow.id`, `workflow.name`, and `workflow.version` [src/specify_cli/workflows/engine.py:124-157]().

#### System Components Mapping

The following diagrams bridge the conceptual workflow steps to the internal code entities that handle them.

**Workflow Execution Logic**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Run["'specify workflow run'"]
        Resume["'specify workflow resume'"]
        Expr["'{{ inputs.spec }}'"]
        Context["'context.run_id'"]
    end

    subgraph "Code Entity Space"
        Engine["WorkflowEngine [src/specify_cli/workflows/engine.py]"]
        Def["WorkflowDefinition [src/specify_cli/workflows/engine.py]"]
        State["RunStatus [src/specify_cli/workflows/base.py]"]
        Eval["evaluate_expression() [src/specify_cli/workflows/expressions.py]"]
        Namespace["_build_namespace() [src/specify_cli/workflows/expressions.py]"]
        Registry["STEP_REGISTRY [src/specify_cli/workflows/__init__.py]"]
    end

    Run --> Engine
    Resume --> Engine
    Engine --> Def
    Engine --> State
    Def --> Eval
    Eval --> Namespace
    Namespace --> Context
    Engine --> Registry
```
Sources: [src/specify_cli/workflows/engine.py:1-9](), [src/specify_cli/workflows/engine.py:37-40](), [src/specify_cli/workflows/base.py:28-36](), [src/specify_cli/workflows/expressions.py:134-163](), [src/specify_cli/workflows/expressions.py:166-186](), [tests/test_workflows.py:97-101]()

**Step Type Implementation Mapping**
```mermaid
flowchart LR
    subgraph "YAML Step Type"
        S1["'command'"]
        S2["'gate'"]
        S3["'if'"]
        S4["'fan-out'"]
        S5["'while'"]
        S6["'init'"]
        S7["'shell'"]
    end

    subgraph "Code Entity (StepBase Subclasses)"
        C1["CommandStep [src/specify_cli/workflows/steps/command.py]"]
        C2["GateStep [src/specify_cli/workflows/steps/gate/__init__.py]"]
        C3["IfThenStep [src/specify_cli/workflows/steps/if_then.py]"]
        C4["FanOutStep [src/specify_cli/workflows/steps/fan_out.py]"]
        C5["WhileStep [src/specify_cli/workflows/steps/while_loop.py]"]
        C6["InitStep [src/specify_cli/workflows/steps/init/__init__.py]"]
        C7["ShellStep [src/specify_cli/workflows/steps/shell/__init__.py]"]
    end

    S1 --> C1
    S2 --> C2
    S3 --> C3
    S4 --> C4
    S5 --> C5
    S6 --> C6
    S7 --> C7
```
Sources: [workflows/README.md:81-239](), [tests/test_workflows.py:102-113](), [src/specify_cli/workflows/steps/gate/__init__.py:20-32](), [src/specify_cli/workflows/steps/init/__init__.py:28-72](), [src/specify_cli/workflows/steps/shell/__init__.py:15-21]()

### Key Concepts

*   **Resumability**: Every workflow run persists its state. If a step fails or hits a `gate`, the workflow enters a `paused` or `failed` state and can be restarted from the last successful step using `specify workflow resume <run_id>` [docs/reference/workflows.md:59-72](), [src/specify_cli/workflows/base.py:28-36]().
*   **Expression Engine**: A sandboxed evaluator supports Jinja2-like syntax `{{ }}` to access `inputs`, `steps` outputs, and `context` metadata (like `context.run_id`) [src/specify_cli/workflows/expressions.py:1-6](), [src/specify_cli/workflows/expressions.py:166-186](). It supports filters such as `default`, `join`, `map`, `contains`, and `from_json` [src/specify_cli/workflows/expressions.py:19-25]().
*   **Step Registry**: A central `STEP_REGISTRY` maps YAML step keys to implementation classes. The engine ships with 11 built-in types [tests/test_workflows.py:102-113]().
*   **Overlays**: Project-local customizations can extend or override installed workflows without editing the original files, using `insert_after`, `replace`, or `remove` operations [docs/reference/workflows.md:118-157]().
*   **Standalone Execution**: Workflows can be run from local YAML files without a pre-initialized project; in this mode, state is stored in a `.specify` directory relative to the workflow file [tests/test_workflow_run_without_project.py:12-50]().

### Workflow Lifecycle

Workflows transition through several states managed by the `RunStatus` and `StepStatus` enums [src/specify_cli/workflows/base.py:17-36]().

**State Transition Diagram**
```mermaid
stateDiagram-v2
    [*] --> CREATED: "workflow run"
    CREATED --> RUNNING: "Engine execution"
    RUNNING --> PAUSED: "GateStep / Error"
    PAUSED --> RUNNING: "workflow resume"
    RUNNING --> FAILED: "Exception / Non-zero exit"
    FAILED --> RUNNING: "workflow resume"
    RUNNING --> COMPLETED: "All steps finished"
    RUNNING --> ABORTED: "User cancel / Gate reject"
    COMPLETED --> [*]
    ABORTED --> [*]
```
Sources: [src/specify_cli/workflows/base.py:17-36](), [tests/test_workflows.py:183-202]()

### Feature Overview

| Feature | Description | Reference |
| :--- | :--- | :--- |
| **Step Types** | 11 built-in types including `command`, `prompt`, `shell`, `gate`, `if`, `switch`, `while`, `do-while`, `fan-out`, `fan-in`, and `init`. | [Workflow Step Types](#10.2) |
| **Resumability** | Workflows can be resumed from the exact point of interruption, with the ability to update inputs during resume. | [docs/reference/workflows.md:59-76]() |
| **Overlays** | Safe project-level overrides for installed workflows via `.specify/workflows/overlays/`. | [docs/reference/workflows.md:118-133]() |
| **Catalog** | Discovery and installation system for workflows and custom step types. | [src/specify_cli/workflows/catalog.py:1-9]() |
| **Custom Steps** | Ability to load community-installed step types from `.specify/workflows/steps/`. | [src/specify_cli/workflows/__init__.py:83-112]() |

---

### Child Pages

#### [Using Workflows](#10.1)
Guide for running, resuming, and managing workflows via the `specify workflow` command group. Covers the built-in `speckit` SDD cycle, input handling, and run status monitoring [docs/reference/workflows.md:5-94]().
*   **Key Files**: [docs/reference/workflows.md](), [workflows/README.md:28-78](), [src/specify_cli/workflows/_commands.py]()

#### [Workflow Step Types](#10.2)
Detailed documentation of the 11 built-in step types and the expression engine syntax. Explains how to use filters like `from_json` and access runtime context variables [src/specify_cli/workflows/expressions.py:19-25]().
*   **Key Files**: [src/specify_cli/workflows/expressions.py](), [workflows/README.md:79-254](), [src/specify_cli/workflows/steps/]()

#### [Workflow Architecture](#10.3)
Technical deep dive into the `WorkflowEngine`, `StepRegistry`, and `RunState` persistence. Covers recursive execution of nested steps and the `StepContext` data model [src/specify_cli/workflows/engine.py:1-9](), [src/specify_cli/workflows/base.py:39-83]().
*   **Key Files**: [src/specify_cli/workflows/engine.py](), [src/specify_cli/workflows/base.py](), [src/specify_cli/workflows/catalog.py]()

#### [Creating and Publishing Workflows](#10.4)
Instructions for authoring `workflow.yml` files, validating them against the schema, and submitting them to the community catalog [workflows/PUBLISHING.md:1-57]().
*   **Key Files**: [src/specify_cli/workflows/engine.py](), [workflows/PUBLISHING.md]()

---

