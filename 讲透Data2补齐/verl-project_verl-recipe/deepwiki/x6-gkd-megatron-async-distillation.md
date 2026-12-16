<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page GKD Megatron Async Distillation · fetched 2026-11-22 -->

# GKD Megatron Async Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gkd/megatron/README.md](gkd/megatron/README.md)
- [gkd/megatron/config/on_policy_distill_trainer.yaml](gkd/megatron/config/on_policy_distill_trainer.yaml)
- [gkd/megatron/config/runtime_env.yaml](gkd/megatron/config/runtime_env.yaml)
- [gkd/megatron/main_gkd.py](gkd/megatron/main_gkd.py)
- [gkd/megatron/megatron_distill_losses.py](gkd/megatron/megatron_distill_losses.py)
- [gkd/megatron/megatron_kl_loss.py](gkd/megatron/megatron_kl_loss.py)
- [gkd/megatron/megatron_utils.py](gkd/megatron/megatron_utils.py)
- [gkd/megatron/megatron_workers.py](gkd/megatron/megatron_workers.py)
- [gkd/megatron/ray_trainer.py](gkd/megatron/ray_trainer.py)
- [gkd/megatron/run_moonlight_dsv3_training.sh](gkd/megatron/run_moonlight_dsv3_training.sh)
- [gkd/megatron/teacher/__init__.py](gkd/megatron/teacher/__init__.py)

</details>



This recipe implements an **Async On-Policy Knowledge Distillation (GKD)** pipeline using the Megatron-LM backend. It trains a student policy to imitate a stronger teacher model by generating on-policy rollouts and optimizing against the teacher's soft token distributions using a sparse KL objective [gkd/megatron/README.md:1-15]().

## Overview and Objective

The core objective is to encourage the student probability distribution $Q$ to match the teacher's modes $P$ using a token-wise KL divergence $\mathrm{KL}(P \| Q)$ computed over the teacher's top-k support [gkd/megatron/README.md:17-27]().

Key components include:
*   **Teacher Signal**: Top-k log-probabilities and token indices provided for every valid token position [gkd/megatron/README.md:23-23]().
*   **Student Objective**: Sparse KL divergence loss implemented to handle vocab-parallel logits in Megatron [gkd/megatron/megatron_distill_losses.py:47-133]().
*   **Async Scheduling**: Overlapping of rollout generation, teacher querying, and model updates to eliminate GPU bubbles [gkd/megatron/README.md:30-55]().

Sources: [gkd/megatron/README.md:1-27](), [gkd/megatron/megatron_distill_losses.py:47-133]()

## System Architecture

The pipeline is orchestrated by the `OnPolicyDistillTrainer`, which manages Ray worker groups for the Actor (Megatron training) and Rollout (vLLM inference) [gkd/megatron/ray_trainer.py:110-151]().

### Data and Control Flow

The `TaskRunner` driver initializes the Ray cluster and starts the training loop [gkd/megatron/main_gkd.py:97-113]().

**Control Flow Diagram**
```mermaid
graph TD
    subgraph Driver ["TaskRunner (Ray Actor)"]
        A["Trainer.fit()"] --> B["init_workers()"]
        B --> C["continuous_iterator()"]
        C --> D["Scheduler Loop"]
    end

    subgraph Workers ["Worker Groups"]
        D --> E["Actor Workers (Megatron)"]
        D --> F["Rollout Workers (vLLM)"]
    end

    subgraph Teacher ["Teacher Service"]
        G["Teacher Server (ZMQ)"]
    end

    F -- "Generate Sequences" --> D
    D -- "Query Top-K" --> G
    G -- "Return Soft Targets" --> D
    D -- "Train (Forward/Backward)" --> E
```
Sources: [gkd/megatron/README.md:78-97](), [gkd/megatron/ray_trainer.py:110-151]()

### Code Entity Mapping
This diagram maps the conceptual distillation steps to the specific classes and functions in the codebase.

```mermaid
graph LR
    subgraph Logic ["Distillation Logic"]
        Gen["Rollout Generation"]
        Teach["Teacher Knowledge"]
        Loss["KL Optimization"]
    end

    subgraph Code ["Code Entities"]
        Gen --> RolloutWorker["MegatronOnPolicyDistillRolloutWorker"]
        Teach --> TClient["TeacherClient"]
        Loss --> LossFn["build_vocab_parallel_distill_loss"]
    end

    subgraph Files ["Source Files"]
        RolloutWorker --- F1["megatron_workers.py"]
        TClient --- F2["teacher/client.py"]
        LossFn --- F3["megatron_distill_losses.py"]
    end
```
Sources: [gkd/megatron/megatron_workers.py:105-108](), [gkd/megatron/teacher/__init__.py:15-17](), [gkd/megatron/megatron_distill_losses.py:2-10]()

## Async Schedulers

To maximize throughput, the trainer supports different scheduling modes to overlap computation and communication [gkd/megatron/README.md:30-55]().

| Scheduler | Description | Overlap Pattern |
| :--- | :--- | :--- |
| **Zero-Step (Sync)** | Serial execution. | Generation → Teacher Query → Actor Update. |
| **One-Step-Off** | Overlaps rollout with actor update. | `sync_rollout_weights` while `wait_prev_teacher`. |
| **Two-Step-Off** | Maximum overlap. | Rollout and Actor update occur while Teacher retrieves. |

The `Two-Step-Off` scheduler is recommended when teacher inference time is significantly higher than weight synchronization time [gkd/megatron/README.md:53-54]().

Sources: [gkd/megatron/README.md:30-55](), [gkd/megatron/run_moonlight_dsv3_training.sh:119-119]()

## Megatron Integration and KL Loss

The distillation loss is computed in a vocab-parallel manner to support large-scale models across tensor-parallel (TP) ranks [gkd/megatron/megatron_distill_losses.py:47-50]().

### KL Loss Implementation
The `_VocabParallelKLDivergence` class (a `torch.autograd.Function`) implements the sparse KL divergence [gkd/megatron/megatron_distill_losses.py:47-130]():
1.  **Forward**:
    *   Computes `calculate_logits_max` and performs `all_reduce` to get global max [gkd/megatron/megatron_distill_losses.py:53-58]().
    *   Calculates local student probabilities `Q_full` [gkd/megatron/megatron_distill_losses.py:69-70]().
    *   Maps global teacher top-k indices to local partition indices using `VocabUtility` [gkd/megatron/megatron_distill_losses.py:72-81]().
    *   Computes $\sum P_k (\log P_k - \log Q_k)$ locally and `all_reduce` the result [gkd/megatron/megatron_distill_losses.py:105-110]().
2.  **Backward**:
    *   The gradient with respect to student logits $z$ is simplified to $\frac{\partial KL}{\partial z} = Q - P_{sparse}$ [gkd/megatron/megatron_distill_losses.py:120-126]().

Sources: [gkd/megatron/megatron_distill_losses.py:47-130](), [gkd/megatron/megatron_kl_loss.py:38-145]()

### Weight Synchronization
The recipe optimizes weight sync between the Actor (training) and Rollout (inference) workers [gkd/megatron/README.md:70-77]():
*   **Batch-and-Bulk**: Parameter tensors are bundled and issued in a single batched load to the rollout engine, providing a ~3x speedup [gkd/megatron/README.md:73-74]().
*   **Gather-to-Root**: Instead of an all-gather, parameter shards are gathered to actor rank 0, which then broadcasts to rollout ranks, yielding an additional ~4x speedup [gkd/megatron/README.md:75-76]().

Sources: [gkd/megatron/README.md:70-77](), [gkd/megatron/megatron_utils.py:119-128]()

## Configuration and Usage

Training is configured via Hydra YAML files. Key parameters include the distillation loss type and the scheduler mode [gkd/megatron/config/on_policy_distill_trainer.yaml:98-119]().

### Example Execution
The following shell command demonstrates running the recipe for DeepSeek-V3 distillation using the `two_step_off` scheduler [gkd/megatron/run_moonlight_dsv3_training.sh:71-123]():

```bash
python3 -m main_gkd --config-name on_policy_distill_trainer \
    actor_rollout_ref.model.path=$HF_MODEL_PATH \
    +actor_rollout_ref.actor.distill_loss.name=kl \
    actor_rollout_ref.teacher.server_ip=$TEACHER_SERVER_HOST \
    actor_rollout_ref.teacher.server_port=$TEACHER_SERVER_PORT \
    trainer.scheduler="two_step_off" \
    trainer.total_epochs=10
```

Sources: [gkd/megatron/run_moonlight_dsv3_training.sh:71-123](), [gkd/megatron/config/on_policy_distill_trainer.yaml:1-123]()

---

