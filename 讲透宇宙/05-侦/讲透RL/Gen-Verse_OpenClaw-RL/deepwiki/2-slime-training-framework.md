<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/OpenClaw-RL · page 2 slime Training Framework · fetched 2026-11-13 -->

# slime Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/README.md](Megatron-LM/README.md)

</details>



The `slime` framework is the core LLM post-training engine that powers all Reinforcement Learning (RL) projects within the OpenClaw-RL repository. It is designed to handle large-scale, distributed RL training by orchestrating high-performance training backends with efficient inference engines for data generation.

`slime` provides a standardized infrastructure for "on-policy" and "online" RL, where a model generates its own training data (trajectories) through environment interaction, evaluates that data via reward models or ground-truth feedback, and updates its parameters using policy gradient methods like PPO or GRPO.

## Core Architecture

The framework utilizes a decoupled architecture to maximize GPU utilization and throughput. It separates the heavy-duty gradient computation (Training Actor) from the high-throughput sequence generation (Rollout Engine).

### System Components and Data Flow

The following diagram illustrates the relationship between the primary code entities and the flow of data during a training iteration.

**slime System Entity Map**
```mermaid
graph TD
    subgraph "Training Infrastructure (Ray Cluster)"
        A["train.py / train_async.py"] -- "Orchestrates" --> B["Ray Placement Groups"]
        B -- "Spawns" --> C["Training Actor (Megatron/FSDP)"]
        B -- "Spawns" --> D["Rollout Manager (SGLang)"]
    end

    subgraph "Data Loop"
        E["DataSource"] -- "Provides Prompts" --> D
        D -- "generate_hub()" --> F["SGLang Engine"]
        F -- "Trajectories" --> G["Rollout Buffer"]
        G -- "Samples" --> C
        C -- "Weight Sync" --> D
    end

    subgraph "Reward Logic"
        D -- "rm_hub()" --> H["Reward Models / Verifiers"]
        H -- "Scores/Advantages" --> G
    end
```
Sources: [Megatron-LM/README.md:3-9](), [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:104-110]()

### Key Components
*   **Training Actor**: Managed primarily through Megatron-LM or FSDP, this component handles the forward and backward passes, optimizer steps, and gradient synchronization. Megatron-LM provides the high-performance backbone for these operations [Megatron-LM/README.md:3-6]().
*   **Rollout Manager**: An abstraction that wraps inference engines (typically SGLang) to generate responses from the current policy.
*   **DataSource**: A unified interface for loading prompts and initial contexts from various datasets or environment generators.
*   **Weight Synchronization**: A critical mechanism that periodically pushes updated weights from the Training Actor to the Rollout Engine to ensure the data being collected reflects the latest policy.

For details on the execution flow and Ray integration, see [Core Architecture and Training Loop](#2.1).

## Training Backends and Plugins

`slime` is designed to be backend-agnostic, supporting multiple high-performance libraries through a plugin system. This allows users to switch between Megatron-LM for massive-scale model parallelism or FSDP for simpler distributed setups.

| Backend | Primary Use Case | Key Plugin/Bridge |
| :--- | :--- | :--- |
| **Megatron-LM** | Multi-node, Tensor/Pipeline/Context Parallelism | `megatron_bridge` |
| **FSDP** | PyTorch Native Sharded Data Parallelism | `mbridge` |
| **SGLang** | High-throughput Rollout / Generation | `sglang_models` |

The `slime_plugins` system allows for seamless integration of external models and custom rollout buffers, ensuring the framework can adapt to new RL algorithms or model architectures. Megatron-LM specifically supports experimental features through its dev branch to accelerate this iteration [Megatron-LM/README.md:48-51]().

For details on backend integration and weight syncing, see [Backends: Megatron, FSDP, and SGLang Integration](#2.3).

## Rollout and Reward Infrastructure

The "Post-Training" aspect of `slime` relies on its ability to interact with environments and score the resulting trajectories.

1.  **Generation**: The `generate_hub` abstraction manages how the model samples tokens, supporting various decoding strategies (greedy, sampling, beam search) across distributed inference nodes.
2.  **Reward Modeling**: The framework supports both sequence-level rewards (Outcome Reward Models) and step-wise rewards (Process Reward Models).
3.  **Advantage Estimation**: `slime` implements advanced RL objectives, including Group Relative Policy Optimization (GRPO) and PPO-style clipped surrogates, to compute advantages from raw rewards.

For details on data generation, see [Rollout and Data Generation](#2.2).
For details on scoring and advantage calculation, see [Reward Modeling and Advantage Estimation](#2.4).

## Extension via Examples

The framework is extended by various sub-projects (GUI-RL, SWE-RL, etc.) that implement specific `DataSource` and `Reward` logic. These sub-projects leverage the `slime` core to handle the complexities of distributed training while focusing on domain-specific agentic tasks.

**Extension Architecture**
```mermaid
classDiagram
    class SlimeCore {
        +train_loop()
        +sync_weights()
    }
    class DataSource {
        <<interface>>
        +get_prompts()
    }
    class RewardModel {
        <<interface>>
        +score_trajectory()
    }
    class GUIRL_DataSource {
        +get_screenshots()
    }
    class SWERL_Reward {
        +run_unit_tests()
    }

    SlimeCore --> DataSource
    SlimeCore --> RewardModel
    DataSource <|-- GUIRL_DataSource
    RewardModel <|-- SWERL_Reward
```
Sources: [Megatron-LM/README.md:48-61]()

For a survey of available implementations and how to build your own, see [slime Examples and Plugins](#2.5).

---

