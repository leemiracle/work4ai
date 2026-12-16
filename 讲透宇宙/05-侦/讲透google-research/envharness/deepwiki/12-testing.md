<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/envharness · page 12 Testing · fetched 2026-11-24 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/bridges/toy24/bridge.py](envharness/bridges/toy24/bridge.py)
- [envharness/core/types.py](envharness/core/types.py)
- [envharness/harnesses/rules.py](envharness/harnesses/rules.py)
- [envharness/orchestration/objectives.py](envharness/orchestration/objectives.py)
- [envharness/persistence/checkpoint.py](envharness/persistence/checkpoint.py)

</details>



The EnvHarness test suite is designed to be **GPU-free, Docker-free, and API-key-free**, allowing for rapid local development and continuous integration without external dependencies. It achieves this by leveraging the `Toy24Env` bridge for environment logic and `ScriptedClient` for deterministic agent behavior.

The suite focuses on verifying the core architectural contracts: the A/T/O/S0 mutation axes, the harness stacking mechanism, code-loading safety, and the persistence of environment states.

## Test Organization and Patterns

Tests are organized by functional area, primarily targeting the `envharness/core` and `envharness/harnesses` logic. Most integration tests follow a standard pattern:
1.  Initialize a `Toy24Env` [envharness/bridges/toy24/bridge.py:91-92]().
2.  Wrap it in one or more `EnvHarness` layers (e.g., `Rules`, `Setup`).
3.  Drive the environment using a `ScriptedClient` to verify specific mutation effects.

### Bridge Test Template: Toy24
The `Toy24Env` serves as the reference implementation for all bridge tests. It demonstrates how to implement the `ActionableEnv` interface, including `reset`, `step`, `observe`, and `evaluate` [envharness/bridges/toy24/bridge.py:108-176](). Developers adding new bridges should use the `Toy24Env` test structure as a template to ensure their bridge correctly exposes `Toy24State` [envharness/bridges/toy24/bridge.py:71-87]() for harness hooks to consume.

For details on specific test files and implementation patterns, see **[Test Coverage and Patterns](#12.1)**.

## Core Verification Areas

The test suite validates the following critical subsystems:

| Subsystem | Primary Verification Goal | Key Entities |
| :--- | :--- | :--- |
| **Harness Stacking** | Ensure `EnvHarness` wrappers correctly pass through calls while applying local mutations. | `EnvHarness`, `Rules`, `Setup` |
| **Code Loading** | Verify that LLM-generated Python strings are safely compiled into `_Rules` subclasses. | `code_loader`, `load_rules_subclass` |
| **Persistence** | Guarantee that the `Checkpoint` mechanism can serialize and reconstruct an entire harness stack. | `Checkpoint`, `save_state`, `from_state` |
| **Objectives** | Confirm that `DifficultyZone` and `RedTeam` objectives correctly calculate signals from traces. | `MutationObjective`, `ObjectiveSignal` |

### System Mapping: Testing Infrastructure
The following diagram maps the testing infrastructure components to their corresponding code entities.

**Testing Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Test Runner"]
        B["Mock LLM"]
        C["Reference Environment"]
        D["State Validator"]
    end

    subgraph "Code Entity Space"
        A1["pytest"]
        B1["ScriptedClient"]
        C1["Toy24Env"]
        D1["Checkpoint.from_dict()"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    
    B1 -- "injects actions into" --> C1
    C1 -- "serializes via" --> D1
```
Sources: [envharness/bridges/toy24/bridge.py:91-92](), [envharness/persistence/checkpoint.py:105-105]()

## Running the Suite

The suite is designed to run with standard `pytest`. Because it avoids heavy dependencies like Docker or browser engines, the entire suite typically completes in seconds.

**Execution Command:**
```bash
pytest tests/
```

### Verification Flow
The diagram below illustrates how a typical test case verifies a mutation hook using the `Rules` harness.

**Mutation Hook Verification Flow**
```mermaid
sequenceDiagram
    participant T as Test Case
    participant R as Rules Harness
    participant E as Toy24Env
    
    T->>R: step(Action(name="combine", ...))
    Note over R: Executes filter_action()
    R->>R: filter_action(action, env_state)
    alt Action is Blocked
        R-->>T: EnvResponse(info={"blocked_reason": "..."})
    else Action is Allowed
        R->>E: step(filtered_action)
        E-->>R: EnvResponse(raw_observation, ...)
        Note over R: Executes modify_transition()
        R->>R: filter_observation(obs, post_state)
        R-->>T: EnvResponse(transformed_observation)
    end
```
Sources: [envharness/harnesses/rules.py:93-105](), [envharness/harnesses/rules.py:124-161]()

## Third-Party and Vendored Code
A subset of tests covers the `envharness/third_party/` directory, ensuring that vendored components like `ReasoningBank` prompts and `OfficeQA` evaluators integrate correctly with the core `ActionableEnv` types.

For details on vendored code testing, see **[Third-Party Vendored Code](#12.2)**.

***

**Child Pages:**
- **[Test Coverage and Patterns](#12.1)**: Detailed breakdown of individual test files (Composition, Code Loader, Objectives, etc.).
- **[Third-Party Vendored Code](#12.2)**: Documentation for tests covering ALFWorld configs, ReasoningBank, and SkillOpt evaluators.

---

