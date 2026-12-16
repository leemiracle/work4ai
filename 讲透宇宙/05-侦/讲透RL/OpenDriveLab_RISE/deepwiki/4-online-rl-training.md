<!-- source: DeepWiki mcp.deepwiki.com · repo OpenDriveLab/RISE · page 4 Online RL Training · fetched 2026-11-13 -->

# Online RL Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/online_training.md](docs/online_training.md)
- [policy_and_value/policy_online/rlinf/config.py](policy_and_value/policy_online/rlinf/config.py)
- [policy_and_value/policy_online/rlinf/runners/__init__.py](policy_and_value/policy_online/rlinf/runners/__init__.py)

</details>



The Online RL Training pipeline in RISE is built upon **RLinf**, a high-performance distributed reinforcement learning framework designed for large-scale Vision-Language-Action (VLA) models. This system enables training embodied agents through interaction with either physical environments or high-fidelity world models. The architecture decouples training, rollout, and environment simulation into distinct worker groups to maximize GPU utilization and throughput.

### System Architecture

The pipeline consists of three primary logical components that can be distributed across a cluster using various placement strategies:
1.  **Actor Workers**: Handle the optimization of the policy (e.g., PPO/GRPO) and compute log-probabilities for importance sampling.
2.  **Rollout Workers**: Manage high-throughput trajectory generation using optimized inference backends like vLLM or SGLang.
3.  **Environment (RoborlEnv)**: Simulates the world or interfaces with datasets, often integrating a Dynamics Model (World Model) and Reward Model to provide feedback.

#### Component Interaction and Data Flow
The following diagram illustrates how these entities interact through the RLinf scheduler and collective communication.

**RISE Online RL Pipeline**
```mermaid
graph TD
    subgraph "Cluster Management (RLinf Scheduler)"
        SCHED["Scheduler [rlinf/scheduler/cluster.py]"]
    end

    subgraph "Actor Workers [Megatron/FSDP]"
        ACT["ActorWorker [rlinf/worker/actor_worker.py]"]
        OPT["Optimizer Step"]
        ACT --> OPT
    end

    subgraph "Rollout Workers [vLLM/SGLang]"
        ROLL["RolloutWorker [rlinf/worker/rollout_worker.py]"]
        INFER["Inference Engine"]
        ROLL --> INFER
    end

    subgraph "Environment Subsystem"
        ENV["RoborlEnv [rlinf/env/roborl_env.py]"]
        WM["Dynamics Model (World Model)"]
        RM["Reward Model"]
        ENV --> WM
        ENV --> RM
    end

    SCHED -- "Resource Allocation" --> ACT
    SCHED -- "Resource Allocation" --> ROLL
    ROLL -- "Trajectories" --> ACT
    ACT -- "Updated Weights" --> ROLL
    ROLL -- "Actions" --> ENV
    ENV -- "Observations/Rewards" --> ROLL
```
**Sources:** [policy_and_value/policy_online/rlinf/scheduler/cluster.py:29-30](), [docs/online_training.md:18-28]()

---

### Core Subsystems

#### [Actor Workers: Training and Inference](#4.1)
The Actor is responsible for the heavy lifting of model updates. It supports multiple training backends including **Megatron-LM** (for 3D parallelism) and **PyTorch FSDP**. Beyond training, the Actor often performs "inference-for-training" tasks, such as re-computing log-probabilities of sampled actions to ensure mathematical consistency during the PPO update phase.
*   **Backends**: Megatron, FSDP [policy_and_value/policy_online/rlinf/config.py:43]().
*   **Features**: Weight resharding, memory offloading, and support for `torch.compile` [docs/online_training.md:14-14]().

For details, see [Actor Workers: Training and Inference](#4.1).

#### [Rollout Workers and Environment](#4.2)
Rollout workers generate the experience data needed for RL. They wrap high-performance inference engines to generate action chunks from visual observations. The environment layer, `RoborlEnv`, abstracts the complexity of embodied tasks, handling observation normalization and interfacing with the **Dynamics Model** to simulate future states in a "Dreamer"-style training setup.
*   **Inference Backends**: `sglang`, `vllm` [policy_and_value/policy_online/rlinf/config.py:41]().
*   **Task Type**: Embodied [policy_and_value/policy_online/rlinf/config.py:42]().

For details, see [Rollout Workers and Environment](#4.2).

#### [Distributed Scheduler and Cluster Management](#4.3)
The RLinf scheduler manages the lifecycle of distributed workers across one or more nodes. It allows for flexible GPU allocation, supporting "Partial Sharing", "Complete Sharing", or "Complete Separation" of GPUs between the Actor, Rollout, and Env components.
*   **Placement Strategies**: Defined in the YAML configuration under the `cluster` key [docs/online_training.md:18-50]().
*   **Multi-Node**: Scales by adjusting `num_nodes` and using Ray-based unified launchers [docs/online_training.md:54-63]().

For details, see [Distributed Scheduler and Cluster Management](#4.3).

#### [RL Algorithms: PPO, Advantages, and Loss Functions](#4.4)
RISE implements standard and modified RL algorithms tailored for VLA models. This includes PPO (Proximal Policy Optimization) and GRPO. The framework uses a registry pattern to allow developers to swap loss functions and advantage estimation methods (like GAE) easily.
*   **Key Parameters**: `advantage_scale`, `rollout_ema_decay`, and `importance_sampling_fix` [docs/online_training.md:87-95](), [policy_and_value/policy_online/rlinf/config.py:186-188]().

For details, see [RL Algorithms: PPO, Advantages, and Loss Functions](#4.4).

---

### Configuration and Execution

Online training is driven by YAML configurations that specify everything from model architecture to hardware placement.

| Parameter | Code Reference | Description |
| :--- | :--- | :--- |
| `model_arch` | `config.py:38-40` | Architecture type (e.g., `openpi`). |
| `rollout_backend` | `config.py:182` | Engine for generation (`sglang` or `vllm`). |
| `training_backend` | `config.py:43` | Backend for Actor (`megatron` or `fsdp`). |
| `component_placement` | `docs/online_training.md:24` | GPU mapping for Env, Rollout, and Actor. |

**Example Execution:**
To start a training run, use the provided embodiment script:
```bash
bash policy_and_value/policy_online/examples/embodiment/run_embodiment.sh YOUR_CONFIG_NAME
```
**Sources:** [policy_and_value/policy_online/rlinf/config.py:38-43](), [docs/online_training.md:4-12]()

---

### Data Types and Precision
The pipeline supports various numerical precisions to balance performance and memory, including `bf16`, `fp16`, and `fp32`. The `torch_dtype_from_precision` utility maps configuration strings to PyTorch types.

**Precision Mapping Logic**
```mermaid
graph LR
    subgraph "Config String"
        BF["'bf16'"]
        FP16["'fp16'"]
        FP32["'fp32'"]
    end

    subgraph "Torch Dtype [rlinf/config.py]"
        TBF["torch.bfloat16"]
        T16["torch.float16"]
        T32["torch.float32"]
    end

    BF --> TBF
    FP16 --> T16
    FP32 --> T32
```
**Sources:** [policy_and_value/policy_online/rlinf/config.py:47-59]()

---

