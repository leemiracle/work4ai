<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/envharness · page 6 Orchestration · fetched 2026-11-24 -->

# Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/orchestration/__init__.py](envharness/orchestration/__init__.py)
- [envharness/orchestration/orchestrator.py](envharness/orchestration/orchestrator.py)
- [envharness/orchestration/runner.py](envharness/orchestration/runner.py)

</details>



The orchestration layer drives the feedback-driven search loop of EnvHarness. It manages the lifecycle of environment mutation by coordinating between the `HarnessAgent` (the designer), the `EpisodeRunner` (the executor), and the `MutationObjective` (the evaluator). 

The primary goal of this layer is to automate the discovery of environment perturbations that meet specific difficulty or behavior criteria, typically defined by a target Success Rate (SR) band or specific failure modes.

### The Orchestration Loop

The system operates in an outer loop over tasks and an inner search loop over candidates. The `Orchestrator` manages this process, ensuring that every candidate proposed by the agent is rigorously evaluated through multiple rollouts to account for policy variance.

```mermaid
graph TD
    subgraph "Orchestration Loop (orchestrator.py)"
        Start["Start Task"] --> Baseline["Baseline Phase (K-Rollouts)"]
        Baseline --> Propose["HarnessAgent.propose()"]
        Propose --> KRollout["K-Rollout Evaluation (Runner)"]
        KRollout --> Decide["HarnessAgent.decide()"]
        Decide -->|REFINE| Propose
        Decide -->|ACCEPT/REJECT| EndTask["End Task & Log"]
    end

    subgraph "Code Entities"
        Orchestrator["class Orchestrator"]
        Runner["class EpisodeRunner"]
        HAgent["class HarnessAgent"]
        Objective["class MutationObjective"]
    end

    Orchestrator -- "drives" --> HAgent
    Orchestrator -- "executes via" --> Runner
    Decide -- "evaluates via" --> Objective
```
**Sources:** [envharness/orchestration/orchestrator.py:29-43](), [envharness/orchestration/orchestrator.py:204-268]()

---

### Core Subsystems

#### Orchestrator
The `Orchestrator` is the central controller. It manages task iteration, handles the transition between baseline and mutation phases, and implements the `propose -> decide -> refine` lifecycle. It supports concurrency for rollouts and provides structured logging to `orchestrator.jsonl` for experiment tracking.
*   **Key Class:** `Orchestrator` [envharness/orchestration/orchestrator.py:204-204]()
*   **Checkpointing:** Automatically generates `Checkpoint` objects to save the state of accepted mutations [envharness/orchestration/orchestrator.py:69-78]().
*   For details, see [Orchestrator](#6.1).

#### Episode Runner
The `EpisodeRunner` is responsible for executing a single episode of a policy acting within a specific environment stack. It handles the construction of the harness stack (Setup → Rules → Base Env) and executes the step-by-step interaction loop.
*   **Runners:** Supports `InProcessRunner` for speed/testing and `SubprocessRunner` for isolation [envharness/orchestration/runner.py:47-54]().
*   **Function:** `run_episode` implements the core loop, ensuring `env.close()` is called to clean up external resources like Docker or Playwright [envharness/orchestration/runner.py:171-180]().
*   For details, see [Episode Runner](#6.2).

#### Objectives and Budget
This subsystem defines what a "good" mutation looks like and how much effort should be spent finding it.
*   **Objectives:** The `MutationObjective` (e.g., `DifficultyZone`) translates `Trace` results into an `ObjectiveSignal` (FAIL, LOW, MATCH, HIGH) [envharness/orchestration/objectives.py:53-73]().
*   **Budget:** The `BudgetPolicy` (e.g., `CappedAdaptiveBudget`) determines when the search for a specific task should terminate to prevent infinite loops or excessive API costs [envharness/orchestration/budget.py:30-45]().
*   For details, see [Objectives and Budget](#6.3).

---

### Execution Flow: Natural Language to Code

This diagram maps the logical steps of the orchestration process to the specific classes and functions in the codebase.

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant R as EpisodeRunner
    participant H as HarnessAgent
    participant Obj as MutationObjective

    Note over O, Obj: Task Initialization
    O->>R: run_episode(BaselineSpec)
    R->>R: build_env_stack()
    Note right of R: [envharness/orchestration/runner.py:129]
    R-->>O: Trace (Baseline)

    Note over O, Obj: Mutation Search Loop
    O->>H: propose(context)
    H-->>O: Candidate (rules_code)
    
    loop K-Rollouts
        O->>R: run_episode(MutationSpec)
        R-->>O: Trace
    end

    O->>Obj: evaluate(Traces)
    Note right of Obj: [envharness/orchestration/objectives.py:64]
    Obj-->>O: ObjectiveSignal

    O->>H: decide(Candidate, Traces, Signal)
    H-->>O: DecideResult (ACCEPT/REFINE/REJECT)
```
**Sources:** [envharness/orchestration/orchestrator.py:315-380](), [envharness/orchestration/runner.py:171-200](), [envharness/orchestration/objectives.py:53-73]()

### Data Persistence
The orchestration layer ensures that all meaningful events are persisted for downstream analysis (such as Skill Induction).
*   **Traces:** Full step-by-step trajectories are stored in the `TraceStore` [envharness/orchestration/storage.py:33-40]().
*   **Checkpoints:** Successful mutations are saved as `Checkpoint` models, which can be reloaded to recreate the exact environment state [envharness/persistence/checkpoint.py:34-45]().

**Sources:** [envharness/orchestration/orchestrator.py:38-42](), [envharness/orchestration/orchestrator.py:69-78]()

---

