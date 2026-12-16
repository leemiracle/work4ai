<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page Partial Rollout Recipe · fetched 2026-11-22 -->

# Partial Rollout Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dance_grpo/dance_grpo_fsdp/config/dance_ppo_trainer.yaml](dance_grpo/dance_grpo_fsdp/config/dance_ppo_trainer.yaml)
- [dance_grpo/dance_grpo_mindspeed_mm/config/dance_ppo_trainer.yaml](dance_grpo/dance_grpo_mindspeed_mm/config/dance_ppo_trainer.yaml)
- [dance_grpo/dance_grpo_mindspeed_mm/dance_ray_trainer.py](dance_grpo/dance_grpo_mindspeed_mm/dance_ray_trainer.py)
- [dapo/dapo_transfer_queue/dapo_ray_trainer.py](dapo/dapo_transfer_queue/dapo_ray_trainer.py)
- [partial_rollout/README.md](partial_rollout/README.md)
- [partial_rollout/README_zh.md](partial_rollout/README_zh.md)
- [partial_rollout/REQUIRED_VERL.txt](partial_rollout/REQUIRED_VERL.txt)
- [partial_rollout/__init__.py](partial_rollout/__init__.py)
- [partial_rollout/agent_loop/__init__.py](partial_rollout/agent_loop/__init__.py)
- [partial_rollout/agent_loop/agent_loop.py](partial_rollout/agent_loop/agent_loop.py)
- [partial_rollout/llm_server.py](partial_rollout/llm_server.py)
- [partial_rollout/main_ppo.py](partial_rollout/main_ppo.py)
- [partial_rollout/prompt_manager.py](partial_rollout/prompt_manager.py)
- [partial_rollout/ray_trainer.py](partial_rollout/ray_trainer.py)
- [specRL/histoSpec/ray_trainer.py](specRL/histoSpec/ray_trainer.py)

</details>



The **Partial Rollout Recipe** provides a specialized reinforcement learning pipeline for synchronous RL training (PPO/GRPO) designed to reclaim GPU bubbles caused by **long-tail response lengths**. In standard synchronous training, the entire GPU cluster idles while waiting for a small fraction (~3%) of extremely long responses to finish. This recipe implements **sample supplementation** and **mid-generation interruption with cross-step resume** to convert these bubbles into useful computation on subsequent prompts [partial_rollout/README.md:1-24]().

## Overview and Background

RL training datasets often exhibit a right-skewed distribution in response length. Long-tail samples are frequently the most informative but stall the training loop. This recipe addresses this by:
1.  **Sample Supplementation**: Feeding new prompts to faster workers as soon as they finish, rather than waiting for the batch to complete [partial_rollout/README.md:19-20]().
2.  **Mid-generation Interruption**: Pausing long-tail samples at the training step boundary, caching their state, and resuming them in the next step with the updated model weights [partial_rollout/README.md:20-21]().
3.  **Off-policy Correction**: Using token-level importance sampling (IS) to correct for the weight-version drift incurred by resumed samples [partial_rollout/README.md:20-21]().

### When to Use
*   **Long-tailed distributions**: When a few samples drag down the step time significantly [partial_rollout/README.md:32-33]().
*   **Synchronous Loops**: This is intended for synchronous `rollout -> train` loops, not fully asynchronous frameworks [partial_rollout/README.md:7-8]().
*   **Multi-turn/Tool-use**: Highly effective for agentic workloads where response lengths vary wildly [partial_rollout/README.md:35-36]().

Sources: [partial_rollout/README.md:1-42]()

## Core Architecture

The architecture bridges the synchronous trainer with a continuous-flow rollout system using a central coordinator, the `RolloutPromptManager`.

### System Data Flow
The diagram below illustrates the transition of prompts from the trainer through the scheduling and execution layers.

**Partial Rollout Data Flow**
```mermaid
graph TD
    subgraph "Trainer Space"
        Trainer["PartialRolloutRayPPOTrainer"]
    end

    subgraph "Coordination Layer"
        RPM["RolloutPromptManager (Ray Actor)"]
        Pending["pending_queue"]
        Ongoing["ongoing_set"]
        Done["done_queue"]
    end

    subgraph "Execution Layer"
        Worker["PartialRolloutAgentLoopWorker"]
        Client["FullyAsyncLLMServerClient"]
        vLLM["PartialRolloutvLLMReplica"]
    end

    Trainer -- "push_batch()" --> RPM
    RPM -- "Internal Move" --> Pending
    Worker -- "pull_prompts()" --> RPM
    RPM -- "pending -> ongoing" --> Ongoing
    Worker -- "generate_for_prompt()" --> Client
    Client -- "HTTP generate" --> vLLM
    vLLM -- "Result" --> Worker
    Worker -- "push_prompts()" --> RPM
    RPM -- "ongoing -> done" --> Done
    Trainer -- "pull_batch()" --> RPM
    RPM -- "assemble_batch" --> Trainer
```
Sources: [partial_rollout/README.md:47-79](), [partial_rollout/prompt_manager.py:52-73]()

### Key Components

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Trainer** | `PartialRolloutRayPPOTrainer` | Orchestrates the `fit` loop, pushes prompts, and pulls completed batches [partial_rollout/ray_trainer.py:35-36](). |
| **Coordinator** | `RolloutPromptManager` | A single-threaded Ray actor managing three queues: `pending`, `ongoing`, and `done` [partial_rollout/prompt_manager.py:52-73](). |
| **Worker** | `PartialRolloutAgentLoopWorker` | Runs a `run_continuous` loop to pull prompts and execute rollouts [partial_rollout/README.md:77-77](). |
| **LLM Server** | `PartialRolloutLLMServerManager` | Manages vLLM replicas and forces the use of `FullyAsyncLLMServerClient` [partial_rollout/llm_server.py:26-42](). |
| **Client** | `FullyAsyncLLMServerClient` | Handles the transparent retry logic when a generation is aborted due to a step boundary [partial_rollout/llm_server.py:53-56](). |

Sources: [partial_rollout/README.md:73-79](), [partial_rollout/ray_trainer.py:35-113](), [partial_rollout/prompt_manager.py:52-101](), [partial_rollout/llm_server.py:26-74]()

## Implementation Details

### PartialRolloutRayPPOTrainer
The trainer overrides the standard PPO generation flow to interact with the `RolloutPromptManager`.

*   **Initialization**: It monkey-patches `LLMServerManager` with `PartialRolloutLLMServerManager` to ensure the correct server and client classes are used [partial_rollout/ray_trainer.py:102-107]().
*   **Generation Loop (`_fit_generate`)**: Instead of generating a batch directly, it pushes prompts into the `RolloutPromptManager` and then calls `pull_batch` which blocks until a full batch of size `gen_batch_size` is ready [partial_rollout/ray_trainer.py:114-150]().
*   **Weight Updates**: It wraps weight updates with `cancel()` and `resume()` calls to the `llm_server_manager` to safely pause rollouts during the parameter sync [partial_rollout/README.md:84-85]().

Sources: [partial_rollout/ray_trainer.py:35-150](), [partial_rollout/llm_server.py:58-62]()

### RolloutPromptManager
The manager acts as the source of truth for prompt states.

*   **Atomic Transitions**: Ray actors are single-threaded, ensuring transitions like `pending -> ongoing` are atomic without explicit locks [partial_rollout/prompt_manager.py:71-72]().
*   **Backpressure**: `push_batch` returns a boolean indicating if the manager can accept more prompts, calculated using a `_PREFETCH_FACTOR` (default 2x batch size) [partial_rollout/prompt_manager.py:27-31](), [partial_rollout/prompt_manager.py:108-115]().
*   **Event-based Synchronization**: Uses `asyncio.Event` (`_batch_ready` and `_prompts_pending`) to avoid busy polling during `pull_batch` and `pull_prompts` [partial_rollout/prompt_manager.py:90-101]().

Sources: [partial_rollout/prompt_manager.py:52-145]()

### Mid-Generation Interruption (APRIL Approach)
The recipe implements the interruption logic via a Python-side gate in the vLLM server wrapper.

**Interruption and Resume Mechanism**
```mermaid
sequenceDiagram
    participant T as Trainer
    participant LSM as PartialRolloutLLMServerManager
    participant C as FullyAsyncLLMServerClient
    participant R as PartialRolloutvLLMReplica

    T->>LSM: cancel()
    LSM->>R: replica.cancel()
    Note over R: Set _resume_event = False<br/>Call abort_all_requests()
    R-->>C: HTTP 499 / Aborted
    Note over C: Caught by retry loop<br/>Wait for resume
    T->>T: update_weights()
    T->>LSM: resume()
    LSM->>R: replica.resume()
    Note over R: Set _resume_event = True
    C->>R: retry generate()
    R-->>C: Success (New Weight Version)
```
Sources: [partial_rollout/README.md:17-24](), [partial_rollout/llm_server.py:58-62](), [partial_rollout/README_zh.md:76-77]()

### Continuous Worker Loop
The `PartialRolloutAgentLoopWorker` runs a persistent loop `run_continuous`. It paces pulls based on **trajectories** rather than prompts.

*   **Trajectory-grained Pacing**: A worker can pull a new prompt as soon as `inflight_traj + n <= max_inflight_prompts * n`. This means a long-tail trajectory from a previous prompt does not block new prompts from entering the pipeline [partial_rollout/README.md:77-77](), [partial_rollout/README_zh.md:86-86]().
*   **Weight Versioning**: The trainer writes the current `global_steps` into `gen_batch.meta_info`. The `FullyAsyncLLMServerClient` records the actual weight version active when the generation successfully completes, enabling precise Importance Sampling correction [partial_rollout/README_zh.md:85-85]().

Sources: [partial_rollout/README_zh.md:81-90](), [partial_rollout/prompt_manager.py:82-89]()

## Configuration

Key Hydra overrides required for this recipe:

| Parameter | Value / Role |
| :--- | :--- |
| `+async_training.partial_rollout` | `True` (Enables retry logic in `FullyAsyncLLMServerClient`) [partial_rollout/llm_server.py:36-38](). |
| `actor_rollout_ref.rollout.mode` | `async` (Required for the manager to use async clients) [dance_grpo/dance_grpo_fsdp/config/dance_ppo_trainer.yaml:189-189](). |
| `trainer.total_epochs` | Configures the number of passes over the dataset [partial_rollout/ray_trainer.py:155-155](). |

Sources: [partial_rollout/llm_server.py:26-42](), [partial_rollout/README_zh.md:113-115]()

---

