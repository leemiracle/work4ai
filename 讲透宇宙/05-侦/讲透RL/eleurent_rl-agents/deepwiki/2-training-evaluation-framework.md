<!-- source: DeepWiki mcp.deepwiki.com · repo eleurent/rl-agents · page 2 Training & Evaluation Framework · fetched 2026-12-07 -->

# Training & Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/trainer/evaluation.py](rl_agents/trainer/evaluation.py)
- [rl_agents/trainer/logger.py](rl_agents/trainer/logger.py)
- [scripts/experiments.py](scripts/experiments.py)
- [scripts/planners_evaluation.py](scripts/planners_evaluation.py)
- [scripts/planners_robust_evaluation.py](scripts/planners_robust_evaluation.py)

</details>



The training and evaluation framework in `rl-agents` provides a structured environment for orchestrating interactions between agents and environments. It manages the lifecycle of experiments, including environment stepping, agent planning, performance monitoring, and result persistence.

## System Architecture

The framework bridges the gap between high-level experiment scripts and the low-level execution of reinforcement learning loops. It relies on the `Evaluation` class to handle the core logic of running episodes.

### Code Entity Mapping

The following diagram illustrates how natural language experiment concepts map to specific classes and functions within the codebase.

**Experiment Orchestration Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Experiment["Experiment / Benchmark"]
        TrainingLoop["Training Loop"]
        Persistence["Result Persistence"]
        Monitoring["Real-time Monitoring"]
    end

    subgraph "Code Entity Space"
        scripts_exp["scripts/experiments.py"]
        eval_class["rl_agents.trainer.evaluation.Evaluation"]
        writer["tensorboardX.SummaryWriter"]
        reward_view["rl_agents.trainer.graphics.RewardViewer"]
        metadata["metadata.json / data.csv"]
    end

    Experiment --> scripts_exp
    TrainingLoop --> eval_class
    Persistence --> metadata
    Monitoring --> writer
    Monitoring --> reward_view

    scripts_exp -- "instantiates" --> eval_class
    eval_class -- "uses" --> writer
    eval_class -- "writes" --> metadata
```
**Sources:** [rl_agents/trainer/evaluation.py:23-47](), [scripts/experiments.py:48-82]()

## Core Components

### The Evaluation Class
The `Evaluation` class is the central orchestrator. It is responsible for:
*   **Mode Management**: Switching between `train()` and `test()` modes [rl_agents/trainer/evaluation.py:115-138]().
*   **Episode Control**: Running single episodes via `run_episodes()` or batched execution for agents supporting parallel environments [rl_agents/trainer/evaluation.py:139-162]().
*   **Step Execution**: Calling `agent.plan()` to retrieve actions and `env.step()` to progress the simulation [rl_agents/trainer/evaluation.py:163-182]().
*   **Checkpointing**: Periodically saving agent models and tracking the "best" model based on performance [rl_agents/trainer/evaluation.py:93-99]().

For a deep dive into the `Evaluation` lifecycle and directory structures, see **[Evaluation Class](#2.1)**.

### Experiment Scripts
The framework provides several entry-point scripts for different types of analysis:
*   `experiments.py`: The primary CLI for running standard training or testing runs and benchmarks across multiple agents and environments [scripts/experiments.py:39-46]().
*   `planners_evaluation.py`: Specialized for comparing tree-search planners across different computational budgets and calculating regret [scripts/planners_evaluation.py:127-199]().
*   `planners_robust_evaluation.py`: Used for evaluating agents under model uncertainty, often comparing against an "oracle" agent [scripts/planners_robust_evaluation.py:68-146]().

For details on CLI arguments and parallel execution, see **[Experiment Scripts](#2.2)**.

### Logging and Monitoring
The framework ensures reproducibility and visibility through:
*   **Tensorboard**: Automatic logging of rewards, episode lengths, and agent-specific metrics via `SummaryWriter` [rl_agents/trainer/evaluation.py:88-90]().
*   **Metadata**: Generation of `metadata.json` files containing the full configuration of the agent and environment used in a run [rl_agents/trainer/evaluation.py:31-32]().
*   **Visualizers**: Real-time reward plotting via `RewardViewer` and agent-specific graphics dispatched through `AgentGraphics` [rl_agents/trainer/evaluation.py:100-112]().

For details on logger configuration and visualization tools, see **[Monitoring & Logging](#2.3)**.

## Framework Interaction Flow

The following diagram shows the sequence of operations during a typical evaluation run.

**Execution Sequence**
```mermaid
sequenceDiagram
    participant S as scripts/experiments.py
    participant E as Evaluation Class
    participant A as AbstractAgent
    participant Env as Environment

    S->>E: __init__(env, agent)
    E->>E: write_metadata()
    S->>E: train() or test()
    loop num_episodes
        E->>Env: reset()
        loop until terminal
            E->>A: plan(observation)
            A-->>E: actions
            E->>Env: step(action)
            Env-->>E: transition (s', r, d, info)
            E->>A: record(transition) [if training]
        end
        E->>E: save_checkpoint()
    end
```
**Sources:** [rl_agents/trainer/evaluation.py:139-162](), [rl_agents/trainer/evaluation.py:163-182](), [scripts/experiments.py:76-81]()

---

