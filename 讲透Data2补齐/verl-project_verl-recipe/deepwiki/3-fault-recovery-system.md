<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · page 3 Fault Recovery System · fetched 2026-11-22 -->

# Fault Recovery System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [async_flow/agent_loop/agent_loop.py](async_flow/agent_loop/agent_loop.py)
- [async_flow/agent_loop/single_turn_agent_loop.py](async_flow/agent_loop/single_turn_agent_loop.py)
- [async_flow/async_flow_trainer.py](async_flow/async_flow_trainer.py)
- [async_flow/config.py](async_flow/config.py)
- [async_flow/config/async_grpo.yaml](async_flow/config/async_grpo.yaml)
- [async_flow/utils/cluster_trace/log_parser.py](async_flow/utils/cluster_trace/log_parser.py)
- [async_flow/utils/cluster_trace/trace_logger.py](async_flow/utils/cluster_trace/trace_logger.py)
- [async_flow/vllm_rollout/vllm_async_server.py](async_flow/vllm_rollout/vllm_async_server.py)
- [async_flow/workers/actor_fwd_worker.py](async_flow/workers/actor_fwd_worker.py)
- [async_flow/workers/actor_train_worker.py](async_flow/workers/actor_train_worker.py)
- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)

</details>



The Fault Recovery System provides automatic failure detection and recovery for distributed RL training workloads. It enables training to resume from failures without regenerating expensive rollout data by implementing a token checkpointing system that continuously saves generation progress. This system handles rollout worker failures, training infrastructure failures, and full cluster failures through a hierarchy of recovery strategies.

**Scope**: This document covers the fault recovery infrastructure's architecture, token checkpointing mechanism, failure detection, and recovery strategies. For information about training algorithms that use this infrastructure, see [Training Algorithms](#5). For rollout infrastructure details, see [vLLM Rollout System](#4.3). For configuration parameters, see [Configuration Options](#3.4).

---

## Architecture Overview

The fault recovery system operates as a coordinator that wraps existing training components with monitoring and recovery capabilities. It consists of persistent state management actors, background monitoring tasks, and wrapped training components.

### Core Component Architecture

```mermaid
graph TB
    subgraph "Coordinator"
        FaultMgr["FaultMgr (Singleton Class)<br/>fault_manager.py:220"]
    end
    
    subgraph "Persistent State Management"
        TokensDict["TokensDict Ray Actor<br/>fault_manager.py:26<br/>- Thread-safe token storage<br/>- Auto-save to disk"]
        TokensQueue["tokens_queue Ray Queue<br/>fault_manager.py:232<br/>- Inter-process communication"]
    end
    
    subgraph "Monitoring Infrastructure"
        CatchTokensTask["catch_rollout_tokens<br/>fault_manager.py:332<br/>- Background Ray task<br/>- Consumes queue"]
        NodeWorkerActors["NodeWorker Ray Actors<br/>fault_manager.py:156<br/>- GPU/NPU monitoring"]
    end
    
    subgraph "Wrapped Training Components"
        FRAgentLoop["FaultRecoverAgentLoopManager<br/>fault_recover_agent_loop.py:106<br/>- Wrapped generate_sequences"]
        FRvLLMReplica["FaultRecovervLLMReplica<br/>- Token reporting to queue"]
        FRServerMgr["FaultRecoverAsyncLLMServerManager<br/>fault_recover_agent_loop.py:31<br/>- Injects global_id tracking"]
    end
    
    FaultMgr -->|"init_tokens_queue()"| TokensQueue
    FaultMgr -->|"Creates"| TokensDict
    FaultMgr -->|"Spawns"| CatchTokensTask
    FaultMgr -->|"Creates if enabled"| NodeWorkerActors
    
    FRAgentLoop -->|"Manages"| FRvLLMReplica
    FRAgentLoop -->|"Uses"| FRServerMgr
    
    FRServerMgr -->|"generate() puts ids"| TokensQueue
    FRvLLMReplica -->|"Completion puts data"| TokensQueue
    CatchTokensTask -->|"Consumes from"| TokensQueue
    CatchTokensTask -->|"update_datas()"| TokensDict
```

**Diagram: Fault Recovery Component Architecture and Data Flow**

For a deep dive into the coordination logic and individual actor roles, see [Architecture and Components](#3.1).

**Sources**: [fault_recover/fault_manager.py:26-346](), [fault_recover/agent_loop/fault_recover_agent_loop.py:31-138]()

---

## Token Checkpointing System

The token checkpointing system enables recovery from rollout failures by continuously saving generation progress to disk. This eliminates the need to regenerate tokens when failures occur during or after the rollout phase.

### TokensDict and Auto-Save

The `TokensDict` actor provides thread-safe persistent storage for token generation state. It maintains a dictionary mapping `global_id` (batch index) to token information [fault_recover/fault_manager.py:26-50]().

*   **Atomic Writes**: The system uses `torch.save()` to a temporary path followed by `os.replace()` to ensure atomic writes that cannot be corrupted by mid-write failures [fault_recover/fault_manager.py:139-140]().
*   **Daemon Thread**: An internal `_auto_save` thread runs every `save_interval` seconds to persist state [fault_recover/fault_manager.py:130-152]().
*   **Step Persistence**: When a batch completes, a `global_step_{iteration}.pt` file is created to provide a stable recovery point for that training step [fault_recover/fault_manager.py:146-151]().

For details on checkpoint file formats and recovery logic, see [Token Checkpointing](#3.2).

**Sources**: [fault_recover/fault_manager.py:26-153]()

---

## Failure Detection Mechanisms

The system implements multiple complementary detection mechanisms operating at different layers of the training pipeline.

### Monitoring Hierarchy

```mermaid
graph TB
    OriginalMethod["AgentLoopManager.generate_sequences"]
    
    TimeoutDecorator["timeout() decorator<br/>fault_manager.py:391<br/>- SIGALRM signal handler<br/>- Chip monitoring"]
    
    CatchFaultDecorator["catch_rollout_fault() decorator<br/>fault_manager.py:349<br/>- Exception catching<br/>- Rebuild triggering"]
    
    WrappedMethod["FaultRecoverAgentLoopManager.generate_sequences"]
    
    OriginalMethod -->|"Wrapped by"| CatchFaultDecorator
    CatchFaultDecorator -->|"Wrapped by"| TimeoutDecorator
    TimeoutDecorator --> WrappedMethod
```

**Diagram: Decorator Wrapping Hierarchy**

*   **Exception Detection**: The `catch_rollout_fault` decorator catches `RayActorError` or network failures during rollout and initiates recovery [fault_recover/fault_manager.py:349-388]().
*   **Silent Failure Detection**: The `timeout` decorator uses `SIGALRM` and hardware utilization checks via `NodeWorker` to detect hung processes [fault_recover/fault_manager.py:391-450]().
*   **Hardware Monitoring**: `NodeWorker` actors poll chip core utilization (GPU/NPU) to verify if a timeout is legitimate or a false positive [fault_recover/fault_manager.py:156-217]().

For details on detection thresholds and timeout logic, see [Failure Detection and Recovery](#3.3).

**Sources**: [fault_recover/fault_manager.py:156-450]()

---

## Recovery Strategies

The system implements a three-tier recovery hierarchy, progressing from lightweight to heavyweight approaches based on failure severity.

| Level | Strategy | Trigger | Action |
| :--- | :--- | :--- | :--- |
| **1** | `rebuild_wg` | Rollout exception / Timeout | Recreates worker groups and reinits models [fault_recover/fault_manager.py:296-329](). |
| **2** | `rebuild_manager` | Persistent wg failure | Kills old workers, recreates `AgentLoopManager`, and reloads model weights [fault_recover/fault_manager.py:556-589](). |
| **3** | `reschedule` | Initialization failure | Full `ray.shutdown()` and cluster restart [fault_recover/fault_manager.py:265-293](). |

Before any rebuild, the system performs safety checks to verify that model checkpoints exist and that the Ray cluster has sufficient available resources [fault_recover/fault_manager.py:604-631]().

For a detailed walkthrough of the rebuild process, see [Failure Detection and Recovery](#3.3).

**Sources**: [fault_recover/fault_manager.py:265-631]()

---

## Configuration and Usage

Fault recovery is integrated via Hydra configuration and specialized entry points.

### Configuration Overview
The system is controlled by the `fault_manager` block in the trainer configuration. Key parameters include `max_rebuild_times`, `timeout_chip_free`, and `tokens_save_interval` [fault_recover/README.md:48-67]().

For a full list of parameters and their effects, see [Configuration Options](#3.4).

### Basic Usage
To enable fault recovery in a recipe, the `fault_manager.enable=True` flag must be set, and the `fault_recover_single_turn_agent` must be specified as the default agent loop [fault_recover/run_qwen2_5_0.5b_megatron.sh:27-28]().

For step-by-step instructions and troubleshooting tips, see [Usage and Examples](#3.5).

**Sources**: [fault_recover/README.md:48-67](), [fault_recover/run_qwen2_5_0.5b_megatron.sh:27-59]()

---

