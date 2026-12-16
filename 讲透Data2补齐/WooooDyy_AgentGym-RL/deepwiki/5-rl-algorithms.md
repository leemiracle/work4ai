<!-- source: DeepWiki mcp.deepwiki.com · repo WooooDyy/AgentGym-RL · page 5 RL Algorithms · fetched 2026-11-22 -->

# RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/advance/dpo_extension.rst](AgentGym-RL/docs/advance/dpo_extension.rst)
- [AgentGym-RL/docs/experiment/ppo.rst](AgentGym-RL/docs/experiment/ppo.rst)

</details>



This document provides an overview of the reinforcement learning algorithms implemented in the verl framework. It covers the available algorithms, their integration with the HybridFlow architecture, and the patterns for extending to new algorithms.

For detailed implementation of PPO training, see [PPO Training](#5.1). For guidance on implementing new algorithms, see [Algorithm Extensions](#5.2). For the core architectural concepts that enable flexible algorithm implementation, see [Core Architecture](#3).

## Available Algorithms

verl implements several state-of-the-art reinforcement learning algorithms for LLM post-training:

| Algorithm | Full Name | Implementation Status | Key Features |
|-----------|-----------|---------------------|--------------|
| PPO | Proximal Policy Optimization | ✅ Production Ready | Actor-critic, clipped surrogate objective |
| GRPO | Generalized Preference Optimization | ✅ Production Ready | Group-wise preference learning |  
| ReMax | Reward Model Maximization | ✅ Production Ready | Direct reward maximization |
| DPO | Direct Preference Optimization | 🔧 Extension Example | Preference-based training without reward model |

## Algorithm Architecture Integration

The following diagram shows how RL algorithms integrate with verl's HybridFlow architecture:

```mermaid
graph TB
    subgraph "Single Controller Process"
        MainTrainer["main_ppo.py<br/>RayPPOTrainer"]
        AlgorithmLogic["Algorithm Logic<br/>PPO/DPO/GRPO Updates"]
        DataFlow["Data Orchestration<br/>Prompt → Response → Reward"]
    end
    
    subgraph "Distributed Worker Groups"
        subgraph "Actor Components"
            ActorRollout["ActorRolloutRef<br/>@ray.remote<br/>generate_sequences()"]
            ActorUpdate["PPOActor<br/>@ray.remote<br/>update_policy()"]
        end
        
        subgraph "Critic Components" 
            CriticUpdate["PPOCritic<br/>@ray.remote<br/>update_value()"]
            CriticRollout["CriticRolloutRef<br/>@ray.remote<br/>compute_values()"]
        end
        
        subgraph "Reward Components"
            RewardWorker["RewardManager<br/>@ray.remote<br/>compute_rewards()"]
        end
    end
    
    subgraph "Algorithm Extension Pattern"
        DPOExample["DPO Extension<br/>SampleGenerator<br/>ReferencePolicy<br/>DPOActor"]
    end
    
    MainTrainer --> AlgorithmLogic
    AlgorithmLogic --> DataFlow
    DataFlow --> ActorRollout
    DataFlow --> ActorUpdate
    DataFlow --> CriticUpdate
    DataFlow --> CriticRollout
    DataFlow --> RewardWorker
    
    AlgorithmLogic --> DPOExample
    
    ActorRollout --> AlgorithmLogic
    ActorUpdate --> AlgorithmLogic
    CriticUpdate --> AlgorithmLogic
    CriticRollout --> AlgorithmLogic
    RewardWorker --> AlgorithmLogic
```

**Sources:** [AgentGym-RL/docs/advance/dpo_extension.rst:1-272]()

## PPO Algorithm Implementation

PPO is the flagship algorithm in verl, demonstrating the full capabilities of the HybridFlow framework:

```mermaid
graph LR
    subgraph "PPO Training Loop"
        Prompts["Prompts<br/>DataLoader"]
        Generation["Response Generation<br/>ActorRolloutRef.generate_sequences()"]
        Rewards["Reward Computation<br/>RewardManager.compute_rewards()"]
        Values["Value Estimation<br/>CriticRolloutRef.compute_values()"]
        Updates["Policy & Value Updates<br/>PPOActor.update_policy()<br/>PPOCritic.update_value()"]
    end
    
    subgraph "PPO Components"
        ActorModel["Actor Model<br/>FSDP/Megatron Backend"]
        CriticModel["Critic Model<br/>FSDP/Megatron Backend"]
        RewardFunction["Reward Function<br/>Rule-based/Model-based"]
    end
    
    Prompts --> Generation
    Generation --> Rewards
    Generation --> Values
    Rewards --> Updates
    Values --> Updates
    Updates --> ActorModel
    Updates --> CriticModel
    Updates --> Generation
    
    ActorModel --> Generation
    CriticModel --> Values
    RewardFunction --> Rewards
```

### Experimental Results

PPO training on GSM8K demonstrates significant improvements over base models:

| Model | Method | Test Score | Improvement |
|-------|--------|------------|-------------|
| `google/gemma-2-2b-it` | Pretrained | 23.9% | - |
| `google/gemma-2-2b-it` | SFT | 52.06% | +28.16% |
| `google/gemma-2-2b-it` | SFT + PPO | 64.02% | +40.12% |
| `Qwen/Qwen2.5-0.5B-Instruct` | Pretrained | 36.4% | - |
| `Qwen/Qwen2.5-0.5B-Instruct` | PPO | 56.7% | +20.3% |
| `deepseek-ai/deepseek-llm-7b-chat` | PPO | 69.5% | - |

**Sources:** [AgentGym-RL/docs/experiment/ppo.rst:1-46]()

## Algorithm Extension Pattern

verl provides a systematic approach for implementing new RL algorithms. The pattern follows three key steps:

### Step 1: Multi-Process Computation Design

Identify the distributed computations needed for your algorithm:

```mermaid
graph TB
    subgraph "Algorithm Components"
        PolicyModel["Policy Model<br/>@ray.remote<br/>class PolicyWorker"]
        ReferenceModel["Reference Model<br/>@ray.remote<br/>class ReferenceWorker"]
        SampleGenerator["Sample Generator<br/>@ray.remote<br/>class SampleGenerator"]
    end
    
    subgraph "Required APIs"
        GenerateAPI["generate_sequences()<br/>@register(dispatch_mode=...)"]
        UpdateAPI["update_policy()<br/>@register(dispatch_mode=...)"]
        InferAPI["compute_log_prob()<br/>@register(dispatch_mode=...)"]
    end
    
    PolicyModel --> UpdateAPI
    PolicyModel --> InferAPI
    ReferenceModel --> InferAPI
    SampleGenerator --> GenerateAPI
```

### Step 2: Data Communication Patterns

Use verl's `@register` decorator system for data distribution:

```python
from verl.single_controller.base.decorator import register, Dispatch

@register(dispatch_mode=Dispatch.DP_COMPUTE_PROTO)
def generate_sequences(self, data: DataProto) -> DataProto:
    # Implementation handles data parallelism automatically
    pass
```

### Step 3: Control Flow Implementation

Implement the main training loop as a Ray remote function:

```python
@ray.remote(num_cpus=1)
def main_task(config):
    # Initialize worker groups
    sample_gen = RayWorkerGroup(resource_pool, ray_cls)
    ref_policy = RayWorkerGroup(resource_pool, ray_cls)
    dpo_policy = RayWorkerGroup(resource_pool, ray_cls)
    
    # Training loop
    for data in dataloader:
        data = sample_gen.generate_sequences(data)
        data.batch['ref_log_prob'] = ref_policy.infer(data)
        dpo_policy.update(data)
```

**Sources:** [AgentGym-RL/docs/advance/dpo_extension.rst:26-272]()

## Advanced Algorithm Features

### GRPO Implementation
- Group-wise preference optimization for better sample efficiency
- Supports both on-policy and off-policy training modes
- Achieved 89% accuracy on GSM8K with `Qwen/Qwen2-7B-Instruct`

### ReMax Implementation  
- Direct reward model maximization without policy gradients
- Optimized for high-reward scenarios
- Achieved 97% accuracy on GSM8K with `Qwen/Qwen2.5-7B-Instruct`

### Algorithm-Agnostic Components

verl's design allows algorithms to share common components:

| Component | Reusability | Algorithms Using |
|-----------|-------------|------------------|
| `ActorRolloutRef` | High | PPO, GRPO, ReMax |
| `RewardManager` | High | PPO, GRPO, ReMax |
| `RayResourcePool` | Universal | All algorithms |
| `RayWorkerGroup` | Universal | All algorithms |

**Sources:** [AgentGym-RL/docs/experiment/ppo.rst:38-43](), [AgentGym-RL/docs/advance/dpo_extension.rst:115-125]()

---

