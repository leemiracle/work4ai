<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/envharness · page 11 Reinforcement Learning Integration (rl/) · fetched 2026-11-24 -->

# Reinforcement Learning Integration (rl/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [envharness/bridges/alfworld/bridge.py](envharness/bridges/alfworld/bridge.py)

</details>



The `rl/` directory provides the integration layer between the EnvHarness mutation framework and Reinforcement Learning (RL) training pipelines, specifically targeting the **GRPO (Group Relative Policy Optimization)** algorithm via the `verl` framework. This integration allows models to be trained not just on static benchmarks, but on the dynamic, reshaped environments produced by the `HarnessAgent`.

The RL subsystem bridges the gap between the high-level "Natural Language Space" of environment mutations (Rules) and the "Code Entity Space" of RL worker nodes and training scripts.

## System Overview: RL Integration Flow

The following diagram illustrates how EnvHarness components are adapted for RL training.

### RL Training Data and Environment Flow
```mermaid
graph TD
    subgraph "Data Preparation"
        A["Mutation Corpus (YAML/JSONL)"] -- "corpus.py" --> B["Rules Corpus"]
    end

    subgraph "verl Training Loop"
        C["run_grpo.sh"] --> D["verl-agent Trainer"]
        D --> E["EnvharnessAlfworldWorker"]
    end

    subgraph "EnvHarness Execution"
        E -- "wraps" --> F["AlfworldEnv"]
        E -- "applies" --> G["Rules Harness"]
        G -- "loads" --> H["_Rules subclass"]
    end

    B -.->|"Loaded by"| E
    H -.->|"Generated from"| B
```
**Sources:** [README.md:50-51](), [envharness/bridges/alfworld/bridge.py:114-115]()

## Key Components

### 1. verl-agent GRPO Adapter
The integration utilizes a patched version of `verl-agent` to support EnvHarness environments. This adapter allows the GRPO trainer to instantiate `EnvharnessAlfworldWorker` nodes, which serve as the bridge between the `verl` rollout process and the `ActionableEnv` interface.

*   **fetch_verl_agent.sh**: A script to retrieve and prepare the external `verl` dependencies.
*   **verl_agent_env_manager.patch**: Modifications to the `verl` environment manager to support the dynamic loading of EnvHarness rules during RL rollouts.
*   **run_grpo.sh**: The primary entry point for starting training, supporting configurations for model selection (`MODEL`) and mutation corpora (`MUTATION_CORPUS`).

For details, see [verl-agent GRPO Adapter](#11.1).

### 2. envharness_rl Package
The `envharness_rl` Python package contains the logic for converting EnvHarness artifacts into RL-ready formats and managing the worker-side environment lifecycle.

| Module | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| `corpus.py` | Converts legacy `MutationLayer` data into the standard `Rules` corpus format. | `convert_corpus_to_rules` |
| `alfworld/envs.py` | Implements the worker environment that the RL trainer interacts with. | `EnvharnessAlfworldWorker` |
| `alfworld/projection.py` | Handles state and action projections between the RL agent and the environment. | `AlfworldProjection` |

For details, see [envharness_rl Package](#11.2).

## Mapping Natural Language to Code Entities

The RL integration translates abstract "Mutations" (described in natural language by the `HarnessAgent`) into executable Python code that constrains or modifies the RL agent's environment.

### Mutation to RL Worker Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL["'Make the kitchen dark'"] 
    end

    subgraph "Logic / Code Space"
        RC["rules_code (Python)"]
        RH["Rules Harness"]
    end

    subgraph "RL Worker Space"
        WORKER["EnvharnessAlfworldWorker"]
        ENV["AlfworldEnv"]
    end

    NL -->|LLMHarnessAgent| RC
    RC -->|load_rules_subclass| RH
    RH -->|Wraps| ENV
    WORKER -->|Manages| RH
```
**Sources:** [README.md:57-60](), [envharness/bridges/alfworld/bridge.py:32-34](), [envharness/bridges/alfworld/bridge.py:90-111]()

## Workflow Summary

1.  **Corpus Conversion**: Existing environment mutations (Candidates) are collected into a corpus using `envharness_rl.corpus`.
2.  **Environment Setup**: The `fetch_verl_agent.sh` script prepares the training environment.
3.  **Training Execution**: `run_grpo.sh` is executed, which launches the `verl` trainer.
4.  **Dynamic Rollouts**: During training, the `EnvharnessAlfworldWorker` selects a mutation from the corpus, compiles the `rules_code` into a `_Rules` class, and wraps the `AlfworldEnv` with a `Rules` harness to challenge the policy.

**Sources:** [README.md:39-44](), [envharness/bridges/alfworld/bridge.py:114-118]()

---

