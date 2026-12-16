<!-- source: DeepWiki mcp.deepwiki.com · repo RLinf/RLinf · page 4 Training Orchestration · fetched 2026-11-13 -->

# Training Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/agentic/searchr1/qwen2.5.rst](docs/source-en/rst_source/examples/agentic/searchr1/qwen2.5.rst)
- [docs/source-zh/rst_source/examples/agentic/searchr1/qwen2.5.rst](docs/source-zh/rst_source/examples/agentic/searchr1/qwen2.5.rst)
- [examples/agent/searchr1/train.py](examples/agent/searchr1/train.py)
- [rlinf/agents/searchr1/searchr1_agent_loop.py](rlinf/agents/searchr1/searchr1_agent_loop.py)
- [rlinf/runners/agent_runner.py](rlinf/runners/agent_runner.py)
- [rlinf/runners/reasoning_runner.py](rlinf/runners/reasoning_runner.py)
- [rlinf/workers/agent/agent_loop.py](rlinf/workers/agent/agent_loop.py)

</details>



Training orchestration in RLinf coordinates distributed worker groups, training loop execution, data channel management, and metric logging. Runners serve as the top-level orchestration layer bridging actor workers (`FSDPActor` in [rlinf/workers/actor/fsdp_actor_worker.py]()), rollout workers (`MultiStepRolloutWorker` in [rlinf/workers/rollout/hf/huggingface_worker.py]()), environment workers (`EnvWorker` in [rlinf/workers/env/env_worker.py]()), agent loop workers (`AgentLoopWorker` in [rlinf/workers/agent/agent_loop.py]()), and optional critic or reward workers [rlinf/runners/embodied_runner.py:60-71](), [rlinf/runners/agent_runner.py:43-59]().

As a PARENT page, this document provides a high-level overview of training orchestration and links to dedicated child pages for deep technical details:
- **Runner Architecture ([Runner Architecture](#4.1))**: Details `EmbodiedRunner`, `ReasoningRunner`, `AgentRunner` [rlinf/runners/agent_runner.py:43](), `SFTRunner`, `OfflineRunner`, evaluation runners, and worker orchestration [rlinf/runners/embodied_runner.py:57-71]().
- **Synchronous vs Asynchronous Execution ([Synchronous vs Asynchronous Execution](#4.2))**: Compares execution modes, asynchronous runner implementations, and worker throughput trade-offs.
- **Weight Synchronization Strategies ([Weight Synchronization Strategies](#4.3))**: Covers blocking/non-blocking sync, bucket/patch syncers, and NCCL transfers [rlinf/workers/rollout/hf/huggingface_worker.py:130-138]().

---

## Overview of Runner Responsibilities

Runners are responsible for worker lifecycle management, executing training sequences, managing channel-based communication, and handling metric collection and checkpoint resumption [rlinf/runners/embodied_runner.py:57-125](), [rlinf/runners/reasoning_runner.py:54-156]().

The core runner classes implemented across different domains include:
*   **`EmbodiedRunner`**: Orchestrates embodied RL tasks like robotic control using algorithms such as PPO, GRPO, SAC, and NFT [rlinf/runners/embodied_runner.py:57-71]().
*   **`ReasoningRunner`**: Orchestrates agentic and reasoning tasks leveraging inference backends like SGLang and vLLM [rlinf/runners/reasoning_runner.py:54-73]().
*   **`AgentRunner`**: Orchestrates agentic RL training with multi-turn tool interactions, built on top of `ReasoningRunner` [rlinf/runners/agent_runner.py:43-71]().
*   **`SFTRunner`**: Coordinates supervised fine-tuning workflows for policy and reward models.
*   **`OfflineRunner`**: Handles offline reinforcement learning workflows where actors train on local datasets while env/rollout handle evaluation.

### Runner Mapping

| Role | Code Entity |
| :--- | :--- |
| **Embodied Orchestrator** | `EmbodiedRunner` [rlinf/runners/embodied_runner.py:57]() |
| **Reasoning Orchestrator** | `ReasoningRunner` [rlinf/runners/reasoning_runner.py:54]() |
| **Agent Orchestrator** | `AgentRunner` [rlinf/runners/agent_runner.py:43]() |
| **SFT Orchestrator** | `SFTRunner` |
| **Offline Orchestrator** | `OfflineRunner` |
| **Actor Worker** | `FSDPActor` [rlinf/workers/actor/fsdp_actor_worker.py:100]() |
| **Rollout Worker** | `MultiStepRolloutWorker` [rlinf/workers/rollout/hf/huggingface_worker.py:48]() |
| **Agent Loop Worker** | `AgentLoopWorker` [rlinf/workers/agent/agent_loop.py:82]() |
| **Env Worker** | `EnvWorker` [rlinf/workers/env/env_worker.py:46]() |

Title: "Runner-to-Worker Orchestration Topology"
```mermaid
graph TB
    EmbodiedRunner["EmbodiedRunner (rlinf/runners/embodied_runner.py)"] --> FSDPActor["FSDPActor (rlinf/workers/actor/fsdp_actor_worker.py)"]
    EmbodiedRunner --> MultiStepRolloutWorker["MultiStepRolloutWorker (rlinf/workers/rollout/hf/huggingface_worker.py)"]
    EmbodiedRunner --> EnvWorker["EnvWorker (rlinf/workers/env/env_worker.py)"]

    AgentRunner["AgentRunner (rlinf/runners/agent_runner.py)"] --> ReasoningRunner["ReasoningRunner (rlinf/runners/reasoning_runner.py)"]
    AgentRunner --> MAMegatronActor["MAMegatronActor (rlinf/workers/actor/ma_megatron_actor_worker.py)"]
    AgentRunner --> AgentLoopWorker["AgentLoopWorker (rlinf/workers/agent/agent_loop.py)"]
    AgentRunner --> ToolWorker["ToolWorker (rlinf/workers/agent/tool_worker.py)"]

    SFTRunner["SFTRunner (rlinf/runners/sft_runner.py)"] --> FSDPSftWorker["FSDPSftWorker (rlinf/workers/sft/fsdp_sft_worker.py)"]

    OfflineRunner["OfflineRunner (rlinf/runners/offline_runner.py)"] --> OActor["FSDPActor (rlinf/workers/actor/fsdp_actor_worker.py)"]
    OfflineRunner --> ORollout["MultiStepRolloutWorker (rlinf/workers/rollout/hf/huggingface_worker.py)"]
```
Sources: [rlinf/runners/embodied_runner.py:57-71](), [rlinf/runners/reasoning_runner.py:54-73](), [rlinf/runners/agent_runner.py:43-71](), [rlinf/workers/actor/fsdp_actor_worker.py:100](), [rlinf/workers/rollout/hf/huggingface_worker.py:48](), [rlinf/workers/env/env_worker.py:46](), [rlinf/workers/agent/agent_loop.py:82]()

---

## 4.1 Runner Architecture

The runner architecture establishes clean boundaries between model training (actors/critics) and environment/agent interaction (rollout/env/tool workers). Specialized runners manage distinct execution modalities, such as `EmbodiedRunner` for robotics, `ReasoningRunner` for LLM reasoning, and `AgentRunner` for multi-turn tool-augmented agent workflows [rlinf/runners/agent_runner.py:43-71](), while handling initialization, checkpoint discovery via `parse_global_step_from_checkpoint_path` [rlinf/utils/checkpoint.py:30]() and auto-resume utilities [rlinf/runners/embodied_runner.py:188-191]().

Title: "Agent Runner Code Entity Mapping"
```mermaid
graph LR
    AgentRunnerClass["AgentRunner (rlinf/runners/agent_runner.py)"] --> Searchr1AgentLoopWorker["Searchr1AgentLoopWorker (rlinf/agents/searchr1/searchr1_agent_loop.py)"]
    Searchr1AgentLoopWorker --> SearchToolWorker["SearchToolWorker (rlinf/agents/searchr1/search_tool_worker.py)"]
    AgentRunnerClass --> MAMegatronActor["MAMegatronActor (rlinf/workers/actor/ma_megatron_actor_worker.py)"]
```
Sources: [rlinf/runners/agent_runner.py:43-71](), [rlinf/agents/searchr1/searchr1_agent_loop.py:32](), [rlinf/agents/searchr1/search_tool_worker.py]()

For detailed coverage of runner subclasses, worker coordination responsibilities, and resume mechanisms, see [Runner Architecture](#4.1).

Sources: [rlinf/runners/embodied_runner.py:188-191](), [rlinf/utils/checkpoint.py:30](), [rlinf/runners/agent_runner.py:43-71]()

---

## 4.2 Synchronous vs Asynchronous Execution

Runners support both strict synchronous iterations and flexible asynchronous execution modes. Synchronous runners step sequentially through weight synchronization, trajectory collection, and policy updates. In contrast, asynchronous runners overlap environment bootstrapping, rollout generation, and training steps using background threads and asynchronous queues to maximize hardware utilization and throughput. For example, asynchronous runners leverage decoupled workers (`AsyncEnvWorker` and `AsyncMultiStepRolloutWorker`) to hide latency between simulation and model updates. The `EmbodiedRunner` can be configured to overlap environment bootstrapping via `overlap_env_bootstrap` [rlinf/runners/embodied_runner.py:79-81]().

For detailed analysis of throughput trade-offs, pipeline stages, and asynchronous worker variants, see [Synchronous vs Asynchronous Execution](#4.2).

Sources: [rlinf/runners/embodied_runner.py:79-81]()

---

## 4.3 Weight Synchronization Strategies

Weight synchronization bridges training engines and rollout/inference engines. Runners control when and how model parameters are transferred from actors to rollout workers using interval configurations (`runner.weight_sync_interval`) [rlinf/runners/embodied_runner.py:78]() and dedicated weight synchronization utilities [rlinf/workers/rollout/hf/huggingface_worker.py:130-138](). Strategies range from blocking transfers to non-blocking background syncs and EMA-based soft updates.

Title: "Weight Synchronization Dataflow and Channel Interaction"
```mermaid
graph LR
    FSDPActor["FSDPActor (rlinf/workers/actor/fsdp_actor_worker.py)"] -- "sync_model_to_rollout()" --> Channel["Channel (rlinf/scheduler/channel.py)"]
    Channel -- "sync_model_from_actor()" --> MultiStepRolloutWorker["MultiStepRolloutWorker (rlinf/workers/rollout/hf/huggingface_worker.py)"]
    MultiStepRolloutWorker -- "metric_logger.log()" --> MetricLogger["MetricLogger (rlinf/utils/metric_logger.py)"]
```
Sources: [rlinf/runners/embodied_runner.py:78](), [rlinf/workers/rollout/hf/huggingface_worker.py:130-138]()

For detailed mechanics on bucket syncers, NCCL transfers, and staleness thresholds, see [Weight Synchronization Strategies](#4.3).

Sources: [rlinf/runners/embodied_runner.py:78](), [rlinf/workers/rollout/hf/huggingface_worker.py:130-138]()

---

