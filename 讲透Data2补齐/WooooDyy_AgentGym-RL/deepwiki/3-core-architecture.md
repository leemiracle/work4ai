<!-- source: DeepWiki mcp.deepwiki.com · repo WooooDyy/AgentGym-RL · page 3 Core Architecture · fetched 2026-11-22 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/hybrid_flow.rst](AgentGym-RL/docs/hybrid_flow.rst)

</details>



This document explains the fundamental architectural design of the verl framework, focusing on the core HybridFlow pattern that enables flexible reinforcement learning training for large language models. 

For detailed information about specific implementations of the HybridFlow pattern, see [HybridFlow Framework](#3.1). For Ray-specific distributed computing details, see [Distributed Computing with Ray](#3.2). For PPO-specific implementation details, see [PPO Implementation](#3.3).

## Architectural Overview

The verl framework implements the HybridFlow architecture, which fundamentally separates control flow from computation flow to enable flexible, scalable RL training. This separation allows algorithm developers to write simple single-process control logic while leveraging distributed multi-process computation transparently.

```mermaid
graph TB
    subgraph "Control Flow - Single Process"
        MainTask["main_task()"]
        RayPPOTrainer["RayPPOTrainer"]
        RewardManager["RewardManager"]
    end
    
    subgraph "Computation Flow - Distributed Workers"
        subgraph "ActorRolloutRef Workers"
            ARW1["ActorRolloutRefWorker"]
            ARW2["ActorRolloutRefWorker"]
        end
        
        subgraph "Critic Workers" 
            CW1["CriticWorker"]
            CW2["CriticWorker"]
        end
        
        subgraph "Reward Workers"
            RW1["RewardModelWorker"] 
            RW2["RewardModelWorker"]
        end
    end
    
    subgraph "Resource Management"
        RayResourcePool["RayResourcePool"]
        GPUMapping["Worker-to-GPU Mapping"]
    end
    
    MainTask --> RayPPOTrainer
    RayPPOTrainer --> RewardManager
    RayPPOTrainer --> ARW1
    RayPPOTrainer --> ARW2
    RayPPOTrainer --> CW1
    RayPPOTrainer --> CW2
    RayPPOTrainer --> RW1
    RayPPOTrainer --> RW2
    
    RayResourcePool --> GPUMapping
    GPUMapping --> ARW1
    GPUMapping --> ARW2
    GPUMapping --> CW1
    GPUMapping --> CW2
    GPUMapping --> RW1
    GPUMapping --> RW2
```

**Title:** HybridFlow Control and Computation Separation

Sources: [verl/trainer/main_ppo.py:91-98](), [verl/trainer/ppo/ray_trainer.py:99-108](), [docs/hybrid_flow.rst:79-86]()

## Design Principles

The verl architecture is built on three core principles that address the challenges of scaling RL training to large language models:

### Two-Level Dataflow Problem

Reinforcement learning presents a fundamentally different dataflow challenge compared to standard neural network training:

| Aspect | Neural Network Training | Reinforcement Learning |
|--------|------------------------|----------------------|
| **Node Operations** | Low-level operators (+, -, matmul, softmax) | High-level operators (rollout, model forward) |
| **Edge Data** | Tensor movement | Data movement |
| **Execution Model** | Single dataflow graph | Two-level dataflow |

The two levels are:
- **Control Flow**: Defines execution order of high-level RL operations (rollout → advantage computation → training)
- **Computation Flow**: Defines neural network dataflow (forward/backward/optimizer steps)

Sources: [docs/hybrid_flow.rst:25-47]()

### Separation of Concerns

The HybridFlow architecture separates control flow (single process) from computation flow (multi-process) to achieve:

**Advantages:**
- **Code Reusability**: Computation flows can be swapped without modifying control logic
- **Algorithm Simplicity**: New RL algorithms require only single-process control code
- **Backend Flexibility**: Mix and match training backends (FSDP/Megatron) with inference backends (vLLM/TGI)

**Trade-offs:**
- **Communication Overhead**: Additional data transfer between controller and workers
- **Memory Usage**: Data must be serialized for inter-process communication

Sources: [docs/hybrid_flow.rst:49-77]()

## Worker Management System

The verl framework organizes distributed computation through a hierarchical worker management system that maps directly to code entities:

```mermaid
graph TB
    subgraph "Controller Process"
        RayPPOTrainer["RayPPOTrainer.fit()"]
        DataLoader["DataLoader"]
    end
    
    subgraph "Worker Groups"
        ARWG["actor_rollout_ref_wg<br/>WorkerGroup"]
        CWG["critic_wg<br/>WorkerGroup"] 
        RWG["reward_wg<br/>WorkerGroup"]
    end
    
    subgraph "Individual Workers"
        subgraph "FSDP Backend"
            FSDP_ARW["fsdp_workers.py<br/>ActorRolloutRefWorker"]
            FSDP_CW["fsdp_workers.py<br/>CriticWorker"]
            FSDP_RW["fsdp_workers.py<br/>RewardModelWorker"]
        end
        
        subgraph "Megatron Backend"
            MEG_ARW["megatron_workers.py<br/>ActorRolloutRefWorker"]
            MEG_CW["megatron_workers.py<br/>CriticWorker"] 
            MEG_RW["megatron_workers.py<br/>RewardModelWorker"]
        end
    end
    
    subgraph "Resource Pools"
        ActorPool["Actor Resource Pool<br/>GPUs 0-3"]
        CriticPool["Critic Resource Pool<br/>GPUs 4-7"]
        RewardPool["Reward Resource Pool<br/>GPUs 8-11"]
    end
    
    RayPPOTrainer --> DataLoader
    RayPPOTrainer --> ARWG
    RayPPOTrainer --> CWG  
    RayPPOTrainer --> RWG
    
    ARWG --> FSDP_ARW
    ARWG --> MEG_ARW
    CWG --> FSDP_CW
    CWG --> MEG_CW
    RWG --> FSDP_RW
    RWG --> MEG_RW
    
    ActorPool --> FSDP_ARW
    ActorPool --> MEG_ARW
    CriticPool --> FSDP_CW
    CriticPool --> MEG_CW
    RewardPool --> FSDP_RW
    RewardPool --> MEG_RW
```

**Title:** Worker Management Hierarchy and Code Mapping

### WorkerGroup Abstraction

Each `WorkerGroup` serves as a proxy between the controller and distributed workers, managing:

- **Worker Lifecycle**: Construction, initialization, and resource binding
- **Data Dispatch**: Splitting controller data across workers
- **Result Collection**: Gathering and concatenating worker outputs

The three primary worker groups in PPO are:
- **ActorRolloutRef**: Manages policy models (actor), sequence generation (rollout), and reference policy
- **Critic**: Manages value function estimation
- **Reward**: Manages reward model scoring

Sources: [docs/hybrid_flow.rst:110-122](), [verl/trainer/ppo/ray_trainer.py]()

## Communication Pattern and Data Flow

The framework implements a decorator-based system that simplifies distributed method calls through the `@register` pattern:

```mermaid
graph LR
    subgraph "Controller Process"
        Controller["RayPPOTrainer"]
        Data["Input Data<br/>DataProto"]
    end
    
    subgraph "WorkerGroup Proxy"
        WG["WorkerGroup"]
        Dispatcher["@register(dispatch_mode=<br/>Dispatch.DP_COMPUTE_PROTO)"]
        DataSplit["Split into<br/>DP chunks"]
    end
    
    subgraph "Distributed Workers"
        W1["Worker 1<br/>GPU 0"]
        W2["Worker 2<br/>GPU 1"] 
        W3["Worker N<br/>GPU N"]
    end
    
    subgraph "Result Collection"
        Concat["Concatenate<br/>Results"]
        Output["Output Data<br/>DataProto"]
    end
    
    Controller --> Data
    Data --> WG
    WG --> Dispatcher
    Dispatcher --> DataSplit
    DataSplit --> W1
    DataSplit --> W2
    DataSplit --> W3
    
    W1 --> Concat
    W2 --> Concat
    W3 --> Concat
    Concat --> Output
    Output --> Controller
```

**Title:** Data Dispatch and Collection Pattern

### Method Registration System

The `@register` decorator encapsulates the three-step process of distributed method calls:

1. **Data Splitting**: Partition input based on data parallel size
2. **Method Dispatch**: Send method calls with data chunks to workers via `worker.method.remote()`
3. **Result Collection**: Use `ray.get()` to collect and concatenate results

Example worker method decoration:
```python
@register(dispatch_mode=Dispatch.DP_COMPUTE_PROTO)
def generate_sequences(self, data):
    # Worker-specific computation
    pass
```

Controller usage:
```python
# Simple single-line call that internally handles distribution
output = actor_rollout_ref_wg.generate_sequences(data)
```

Sources: [docs/hybrid_flow.rst:158-175](), [verl/workers/protocol.py]()

## PPO Training Loop Integration

The HybridFlow architecture enables expressing the complete PPO algorithm as a simple single-process control flow:

```mermaid
graph TD
    subgraph "PPO Control Flow - Single Process"
        Start["Data Loader<br/>Prompts"]
        Generate["actor_rollout_ref_wg.<br/>generate_sequences()"]
        LogProb["actor_rollout_ref_wg.<br/>compute_log_prob()"]
        RefLogProb["actor_rollout_ref_wg.<br/>compute_ref_log_prob()"]
        Values["critic_wg.<br/>compute_values()"]
        Rewards["reward_wg.<br/>compute_scores()"]
        Advantages["compute_advantages()<br/>(Controller Process)"]
        UpdateActor["actor_rollout_ref_wg.<br/>update_actor()"]
        UpdateCritic["critic_wg.<br/>update_critic()"]
        End["Next Iteration"]
    end
    
    Start --> Generate
    Generate --> LogProb
    LogProb --> RefLogProb
    RefLogProb --> Values
    Values --> Rewards
    Rewards --> Advantages
    Advantages --> UpdateActor
    UpdateActor --> UpdateCritic
    UpdateCritic --> End
    End --> Start
```

**Title:** PPO Algorithm Control Flow Mapping

This control flow directly maps to the implementation in the main training loop, where each method call transparently distributes work across the appropriate worker groups while maintaining simple, readable algorithm logic.

Sources: [docs/hybrid_flow.rst:178-200](), [verl/trainer/ppo/ray_trainer.py]()

## Backend Flexibility Architecture

The separation of control and computation flows enables seamless backend switching through configuration without code changes:

| Component | FSDP Backend | Megatron Backend | vLLM Backend |
|-----------|-------------|------------------|--------------|
| **Actor Training** | `fsdp_workers.py` | `megatron_workers.py` | N/A |
| **Critic Training** | `fsdp_workers.py` | `megatron_workers.py` | N/A |
| **Rollout Generation** | `fsdp_workers.py` | `megatron_workers.py` | `vllm_rollout.py` |
| **Weight Synchronization** | `fsdp_vllm.py` | `megatron_vllm.py` | N/A |

The framework provides `3D-HybridEngine` components for efficient model weight resharding between different backends, enabling optimal performance combinations like Megatron training with vLLM inference.

Sources: [verl/workers/sharding_manager/](), [docs/hybrid_flow.rst:207-264]()

---

