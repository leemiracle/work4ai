<!-- source: DeepWiki mcp.deepwiki.com · repo Purewhiter/mobilegym · page 4 Benchmark Layer (bench_env) · fetched 2026-12-07 -->

# Benchmark Layer (bench_env)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/designing-bench-task/SKILL.md](.claude/skills/designing-bench-task/SKILL.md)
- [.claude/skills/testing-bench-task/SKILL.md](.claude/skills/testing-bench-task/SKILL.md)
- [.claude/skills/writing-bench-task-judge/SKILL.md](.claude/skills/writing-bench-task-judge/SKILL.md)
- [.gitignore](.gitignore)

</details>



The `bench_env` layer is the evaluation and orchestration framework of MobileGym. It provides the Python-based infrastructure required to run autonomous agents against the simulated mobile environment, verify their actions through a rigorous judging system, and manage large-scale benchmark execution.

While the **OS Layer** and **Apps Layer** provide the "world," `bench_env` provides the "exam" and the "proctor." It abstracts away the complexity of browser automation (via Playwright) and state snapshotting, allowing researchers to focus on agent performance and task design.

### Core Architecture

The benchmark layer operates as a closed-loop system where the **Runner** orchestrates the lifecycle of an episode, the **Agent** interacts with the environment, and the **Judge** evaluates the outcome based on state diffs.

#### System Flow Diagram
The following diagram illustrates how Python-side entities in `bench_env` interact with the TypeScript-side simulator.

**Benchmark Orchestration Flow**
```mermaid
graph TD
    subgraph "Python Space (bench_env)"
        Runner["Runner (bench_env.run)"]
        Agent["BaseAgent (bench_env.agent)"]
        Task["BaseTask (bench_env.task)"]
        Judge["Judge System"]
    end

    subgraph "Simulator Space (Browser)"
        Sim["__SIM__ (Window API)"]
        OS["__OS__ (OS Layer)"]
        Apps["App Stores (Zustand)"]
    end

    Runner -->|1. Setup| Task
    Task -->|2. _prepare()| Sim
    Runner -->|3. Loop| Agent
    Agent -->|4. act()| Sim
    Sim -->|5. Update| OS
    OS -->|6. Update| Apps
    Runner -->|7. Final State| Judge
    Judge -->|8. check_goals()| Task
    Task -->|9. Score| Runner
```
**Sources:** [.claude/skills/writing-bench-task-judge/SKILL.md:10-60](), [bench_env/docs/REFERENCE.md]()

---

### Key Subsystems

#### 1. Running Benchmarks
The orchestration engine handles task sampling, agent-environment loops, and result persistence. It supports multiple execution modes, including serial, parallel, and multi-process runners to scale evaluation across hundreds of tasks.
*   **Key Entities:** `bench_env.run` CLI, `Runner` classes, `results.jsonl`.
*   **For details, see [Running Benchmarks](#4.1)**.

#### 2. Task Authoring
Tasks are defined using a "design-before-code" workflow. Each task inherits from base classes like `CriteriaTask` or `AnswerTask` and implements hooks for environment preparation and state sampling. Tasks are categorized by difficulty (L1-L4) and capability tags.
*   **Key Entities:** `BaseTask`, `_prepare()`, `_sample()`, `app.py` accessors.
*   **For details, see [Task Authoring](#4.2)**.

#### 3. Judge System
The judging system uses a **CRUD (Create, Read, Update, Delete)** strategy to evaluate agent success. It compares the `initial_state` (before agent action) with the `final_state` to detect changes, using fuzzy matchers for natural language answers and structured data.
*   **Key Entities:** `JudgeInput`, `JudgeResult`, `check_goals()`, `match_value()`.
*   **For details, see [Judge System](#4.3)**.

#### 4. Task Testing
To ensure judge reliability, MobileGym enforces a strict offline testing matrix. Every task must have paired positive and negative cases that exercise realistic failure modes (e.g., partial completion, wrong target, or "hallucinated" answers).
*   **Key Entities:** `OFFLINE_JUDGE_POSITIVE_CASES`, `OFFLINE_JUDGE_NEGATIVE_CASES`.
*   **For details, see [Task Testing](#4.4)**.

#### 5. Agent Adapters
Agents are integrated via a unified `BaseAgent` interface. This abstraction allows the same benchmark to run against diverse models (OpenAI, local LLMs) or specialized mobile agents (AutoGLM, UI-TARS) by mapping their outputs to a standard `Action` enum.
*   **Key Entities:** `BaseAgent`, `Action` (CLICK, TYPE, etc.), `LLMClient`.
*   **For details, see [Agent Adapters](#4.5)**.

#### 6. Task Splits & Catalogue
MobileGym includes a canonical set of 416 tasks across various app suites and cross-app scenarios. The split system manages whitelists for training, testing, and high-risk (payment) evaluation.
*   **Key Entities:** `bench_env/splits/`, `task_listing.py`, `--list-md`.
*   **For details, see [Task Splits & Catalogue](#4.6)**.

---

### Entity Mapping: Natural Language to Code

This table maps benchmark concepts to their implementation counterparts in the `bench_env` directory.

| Concept | Code Entity | Purpose |
| :--- | :--- | :--- |
| **The Prover** | `check_goals()` | Method in task classes that returns `passed=True/False`. |
| **The Evidence** | `JudgeInput` | Container for `apps_init` and `apps` (final) state snapshots. |
| **The Delta** | `expected_changes` | List of state paths allowed to change during a task. |
| **The Actor** | `BaseAgent.act()` | Method where agents receive observations and return actions. |
| **The Environment** | `Playwright` | Used by runners to bridge Python to the browser runtime. |

**Entity Association Diagram**
```mermaid
classDiagram
    class BaseTask {
        +_prepare()
        +_sample()
        +check_goals(input: JudgeInput)
    }
    class JudgeInput {
        +dict apps_init
        +dict apps
        +str answer
    }
    class BaseAgent {
        +act(obs)
        +parse_response(res)
    }
    class Runner {
        +run_episode()
        +save_trajectory()
    }

    BaseTask <|-- CriteriaTask
    BaseTask <|-- AnswerTask
    Runner --> BaseTask : configures
    Runner --> BaseAgent : invokes
    BaseTask --> JudgeInput : consumes
```
**Sources:** [.claude/skills/writing-bench-task-judge/SKILL.md:23-35](), [.claude/skills/designing-bench-task/SKILL.md:18-24](), [bench_env/docs/REFERENCE.md]()

---

