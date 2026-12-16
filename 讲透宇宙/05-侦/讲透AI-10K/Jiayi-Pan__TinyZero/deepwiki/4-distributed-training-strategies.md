<!-- source: DeepWiki mcp.deepwiki.com · repo Jiayi-Pan/TinyZero · page 4 Distributed Training Strategies · fetched 2026-11-19 -->

# Distributed Training Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advance/fsdp_extension.rst](docs/advance/fsdp_extension.rst)
- [docs/advance/megatron_extension.rst](docs/advance/megatron_extension.rst)
- [docs/experiment/ppo.rst](docs/experiment/ppo.rst)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [verl/utils/flops_counter.py](verl/utils/flops_counter.py)
- [verl/workers/critic/megatron_critic.py](verl/workers/critic/megatron_critic.py)
- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)

</details>



TinyZero implements multiple distributed training strategies to enable efficient scaling of large language model training across multiple GPUs and nodes. The system supports two primary approaches:

1. **FSDP Strategy** - Fully Sharded Data Parallelism using PyTorch's native FSDP implementation
2. **Megatron Strategy** - Multi-dimensional parallelism including tensor, pipeline, and sequence parallelism

These strategies are implemented within the Ray-based distributed training framework and integrated with the PPO training pipeline. Each strategy provides different trade-offs between memory efficiency, computational performance, and implementation complexity.

For detailed implementation of each strategy, see [FSDP Strategy](#4.1) and [Megatron Strategy](#4.2).

## Overview of Distributed Training in TinyZero

TinyZero's distributed training infrastructure is built on top of PyTorch's distributed libraries and is designed to efficiently train large language models using reinforcement learning with PPO. The system uses Ray for coordinating workers and manages different parallelism strategies for actors, critics, and reward models.

```mermaid
flowchart TD
    subgraph "TinyZero Distributed Architecture"
        Driver["Driver Process"] --> ResourcePool["Resource Pool Manager"]
        ResourcePool --> RayPool["Ray Resource Pool"]
        
        Driver --> WorkerGroups["Ray Worker Groups"]
        
        WorkerGroups --> ActorWorkers["Actor/Rollout Workers"]
        WorkerGroups --> CriticWorkers["Critic Workers"]
        WorkerGroups --> RewardWorkers["Reward Model Workers"]
        
        ActorWorkers --> ParallelismStrategy["Parallelism Strategy"]
        CriticWorkers --> ParallelismStrategy
        RewardWorkers --> ParallelismStrategy
        
        ParallelismStrategy --> FSDP["FSDP Strategy"]
        ParallelismStrategy --> Megatron["Megatron Strategy"]
        
        FSDP --> FS["Full Model Sharding"]
        FSDP --> PS["Parameter Offloading"]
        FSDP --> GS["Gradient Offloading"]
        FSDP --> OS["Optimizer Offloading"]
        
        Megatron --> TP["Tensor Parallelism"]
        Megatron --> PP["Pipeline Parallelism"]
        Megatron --> SP["Sequence Parallelism"]
    end
```

Sources:
- [verl/workers/fsdp_workers.py:41-46]()
- [verl/workers/fsdp_workers.py:60-76]()
- [verl/workers/fsdp_workers.py:250-282]()

## FSDP Strategy Overview

The FSDP (Fully Sharded Data Parallelism) strategy uses PyTorch's native FSDP implementation to shard model parameters, gradients, and optimizer states across multiple GPUs. This approach provides memory efficiency by distributing the model state while maintaining simplicity in deployment.

### Key Implementation Classes

TinyZero implements FSDP through two main worker classes:

| Worker Class | Purpose | Key Methods |
|--------------|---------|-------------|
| `ActorRolloutRefWorker` | Handles actor policy, rollout generation, and reference policy | `init_model()`, `update_actor()`, `generate_sequences()` |
| `CriticWorker` | Manages critic model training and value computation | `init_model()`, `compute_values()`, `update_critic()` |

### FSDP Worker Architecture

```mermaid
graph TB
    subgraph "FSDP Implementation"
        ARRF["ActorRolloutRefWorker"] --> DevMesh["device_mesh"]
        ARRF --> USM["ulysses_sharding_manager"]
        ARRF --> ActorFSDP["actor_module_fsdp"]
        
        CW["CriticWorker"] --> DevMesh2["device_mesh"]
        CW --> USM2["ulysses_sharding_manager"]
        CW --> CriticFSDP["critic_module_fsdp"]
        
        ActorFSDP --> FSDPWrap["FSDP Wrapper"]
        CriticFSDP --> FSDPWrap
        
        FSDPWrap --> ShardStrat["ShardingStrategy.FULL_SHARD"]
        FSDPWrap --> MixedPrec["MixedPrecision"]
        FSDPWrap --> AutoWrap["auto_wrap_policy"]
        
        USM --> FSDPUlysses["FSDPUlyssesShardingManager"]
        USM2 --> FSDPUlysses
    end
```

### Memory Optimization Features

FSDP supports several memory optimization techniques:

- **Parameter Offloading**: CPU offloading for parameters when not in use
- **Gradient Offloading**: CPU offloading for gradients between backward passes  
- **Optimizer Offloading**: CPU offloading for optimizer states
- **Mixed Precision**: Different precision types for parameters, gradients, and buffers

For detailed FSDP configuration and implementation, see [FSDP Strategy](#4.1).

Sources:
- [verl/workers/fsdp_workers.py:47-110]()
- [verl/workers/fsdp_workers.py:507-540]()
- [verl/workers/fsdp_workers.py:84-94]()

## Megatron Strategy Overview

The Megatron strategy provides multi-dimensional parallelism for training very large language models that exceed single-GPU memory limits. This approach supports tensor parallelism, pipeline parallelism, and sequence parallelism in combination with data parallelism.

### Key Implementation Classes

TinyZero implements Megatron-based distributed training through specialized worker classes:

| Component | Purpose | Key Features |
|-----------|---------|-------------|
| `MegatronPPOCritic` | Critic model with Megatron parallelism | Pipeline parallel forward/backward, distributed optimizer |
| `DistributedOptimizer` | Megatron optimizer | Gradient synchronization across parallel ranks |
| `get_forward_backward_func` | Pipeline execution | Handles micro-batch scheduling and gradient accumulation |

### Megatron Parallelism Dimensions

```mermaid
graph TB
    subgraph "Megatron Parallelism Strategy"
        MegatronModel["Megatron Model"] --> ParallelDims["Parallelism Dimensions"]
        
        ParallelDims --> TP["Tensor Parallelism<br/>split attention & MLP"]
        ParallelDims --> PP["Pipeline Parallelism<br/>split across layers"]
        ParallelDims --> SP["Sequence Parallelism<br/>split sequence dimension"]
        ParallelDims --> DP["Data Parallelism<br/>replicate model"]
        
        TP --> TPConfig["tensor_model_parallel_size"]
        PP --> PPConfig["pipeline_parallel_size"]
        SP --> SPConfig["sequence_parallel"]
        DP --> DPConfig["data_parallel_size"]
        
        MegatronCritic["MegatronPPOCritic"] --> ForwardBackward["forward_backward_func"]
        MegatronCritic --> DistOpt["DistributedOptimizer"]
        MegatronCritic --> MicroBatch["Micro-batch Processing"]
        
        ForwardBackward --> PPStages["Pipeline Stages"]
        PPStages --> FirstStage["First Stage"]
        PPStages --> MiddleStage["Middle Stages"]
        PPStages --> LastStage["Last Stage"]
    end
```

### Model Requirements

To use Megatron strategy, models must implement:

1. **Megatron-compatible architecture** with proper parallelism support
2. **Checkpoint utilities** for loading full checkpoints into partitioned models
3. **Weight loaders** for synchronizing between Megatron and rollout models

Currently supported: Llama model with all parallelism dimensions and sequence packing optimization.

For detailed Megatron configuration and implementation, see [Megatron Strategy](#4.2).

Sources:
- [verl/workers/critic/megatron_critic.py:41-76]()
- [verl/workers/critic/megatron_critic.py:113-202]()
- [docs/advance/megatron_extension.rst:7-25]()

## Distributed Worker Architecture

TinyZero distributes training across multiple worker types, each responsible for specific aspects of the PPO training process. Workers can be deployed across multiple GPUs and nodes using Ray's distributed computing framework.

### Worker Role Distribution

```mermaid
graph TB
    subgraph "Ray Distributed Training"
        RayTrainer["RayPPOTrainer<br/>(Driver Process)"] --> ResourcePool["Ray Resource Pool"]
        RayTrainer --> WorkerGroups["Ray Worker Groups"]
        
        WorkerGroups --> ActorWorkers["Actor Workers"]
        WorkerGroups --> CriticWorkers["Critic Workers"] 
        WorkerGroups --> RewardWorkers["Reward Model Workers"]
        
        ActorWorkers --> ActorRole["Actor Role<br/>Policy Updates"]
        ActorWorkers --> RolloutRole["Rollout Role<br/>Sequence Generation"]
        ActorWorkers --> RefRole["Reference Role<br/>KL Computation"]
        
        CriticWorkers --> CriticRole["Critic Role<br/>Value Estimation"]
        RewardWorkers --> RewardRole["Reward Role<br/>Score Computation"]
    end
```

### Worker Communication Protocol

```mermaid
sequenceDiagram
    participant Driver as "RayPPOTrainer"
    participant ActorWorker as "ActorRolloutRefWorker"
    participant CriticWorker as "CriticWorker"
    participant RewardWorker as "RewardModelWorker"
    
    Driver->>ActorWorker: init_model()
    Driver->>CriticWorker: init_model()
    Driver->>RewardWorker: init_model()
    
    loop "Training Iteration"
        Driver->>ActorWorker: generate_sequences(prompts)
        ActorWorker-->>Driver: "DataProto with sequences"
        
        Driver->>RewardWorker: compute_rewards(sequences)
        RewardWorker-->>Driver: "DataProto with rewards"
        
        Driver->>CriticWorker: compute_values(sequences)
        CriticWorker-->>Driver: "DataProto with values"
        
        Driver->>CriticWorker: update_critic(data)
        CriticWorker-->>Driver: "DataProto with metrics"
        
        Driver->>ActorWorker: update_actor(data)
        ActorWorker-->>Driver: "DataProto with metrics"
    end
```

### Worker Method Mapping

| Worker Class | Role | Key Methods | Data Protocol |
|-------------|------|-------------|---------------|
| `ActorRolloutRefWorker` | Actor/Rollout/Ref | `generate_sequences()`, `update_actor()`, `compute_ref_log_prob()` | `DataProto` with sequences, log probs |
| `CriticWorker` | Critic | `compute_values()`, `update_critic()` | `DataProto` with values, advantages |
| `RewardModelWorker` | Reward Model | `compute_rewards()` | `DataProto` with reward scores |

Sources:
- [verl/workers/fsdp_workers.py:47-83]()
- [verl/workers/fsdp_workers.py:355-398]()
- [verl/workers/fsdp_workers.py:400-446]()
- [verl/workers/fsdp_workers.py:507-540]()

## Performance Monitoring and Optimization

TinyZero provides built-in performance monitoring tools to help optimize distributed training configurations and track training efficiency.

### FlopsCounter Integration

The `FlopsCounter` class measures model efficiency by estimating FLOPs and calculating MFU (Model FLOPs Utilization):

```mermaid
graph LR
    subgraph "Performance Monitoring"
        FlopsCounter["FlopsCounter"] --> EstimateFlops["estimate_flops()"]
        EstimateFlops --> EstimatedFlops["estimated_flops"]
        EstimateFlops --> PromisedFlops["promised_flops"]
        
        BatchSeqLens["batch_seqlens"] --> EstimateFlops
        DeltaTime["delta_time"] --> EstimateFlops
        
        EstimatedFlops --> MFU["MFU Calculation"]
        PromisedFlops --> MFU
        WorldSize["world_size"] --> MFU
        Epochs["epochs"] --> MFU
    end
```

### Performance Metrics Integration

| Metric | Implementation | Location | Purpose |
|--------|---------------|----------|---------|
| MFU | `estimated_flops * epochs / promised_flops / world_size` | Actor/Critic workers | Hardware utilization efficiency |
| Throughput | `global_token_num / delta_time` | Timer-based measurement | Tokens processed per second |
| GPU Memory | `log_gpu_memory_usage()` | Memory checkpoints | Peak memory usage tracking |
| Learning Rate | `lr_scheduler.get_last_lr()` | Optimizer step | Training progress monitoring |

### Performance Optimization Features

1. **Memory Usage Tracking**: GPU memory monitoring at key training stages
2. **Throughput Measurement**: Token processing rates across distributed workers
3. **MFU Calculation**: Hardware utilization efficiency for different GPU types
4. **Timer Integration**: Precise timing measurements for training iterations

Sources:
- [verl/utils/flops_counter.py:51-123]()
- [verl/workers/fsdp_workers.py:374-383]()
- [verl/workers/fsdp_workers.py:712-724]()

## Model Support and Extensibility

TinyZero supports multiple model architectures for distributed training, with different levels of support for each parallelism strategy.

### Supported Model Architectures

#### FSDP Strategy Support
Models with dtensor weight loader support (recommended for memory efficiency):

| Model Family | Specific Models | Weight Loader Status |
|-------------|-----------------|---------------------|
| GPT | GPT2, GPTBigCode | dtensor loader available |
| LLaMA | LLaMA, LLaMAForCausalLM | dtensor loader available |
| Mistral | MistralForCausalLM | dtensor loader available |
| Qwen | Qwen2ForCausalLM | dtensor loader available |
| Gemma | GemmaForCausalLM, Gemma2ForCausalLM | dtensor loader available |
| Others | InternLM, Aquila, Phi3, Starcoder2, DeepseekV2 | dtensor loader available |

#### Megatron Strategy Support
Currently supported: Llama model with full parallelism support including:
- Tensor parallelism (attention heads and MLP blocks)
- Pipeline parallelism (layer-wise model splitting)
- Sequence parallelism (sequence dimension splitting)
- Remove padding optimization (sequence packing)

### Extension Requirements

To add new model support:

1. **FSDP Extension**: Implement dtensor weight loader in `dtensor_weight_loaders.py`
2. **Megatron Extension**: Implement model in Megatron-compatible format with checkpoint utilities

See [FSDP Strategy](#4.1) and [Megatron Strategy](#4.2) for detailed extension procedures.

Sources:
- [docs/advance/fsdp_extension.rst:14-30]()
- [docs/advance/megatron_extension.rst:7-25]()

## Best Practices and Recommendations

Based on TinyZero's implementation, here are some best practices for distributed training:

1. **Memory Optimization**: Use parameter, gradient, and optimizer offloading for very large models
2. **Mixed Precision**: Enable mixed precision training with appropriate precision types
3. **Parallelism Strategy Selection**:
   - Use FSDP for simpler deployment and memory efficiency
   - Use Megatron for very large models requiring multiple parallelism dimensions
4. **Batch Size Adaptation**: Adjust batch sizes based on the distributed strategy and number of GPUs
5. **Performance Monitoring**: Use FlopsCounter to monitor efficiency and optimize configurations

Sources:
- [verl/workers/fsdp_workers.py:85-94]()
- [verl/workers/fsdp_workers.py:182-192]()
- [docs/experiment/ppo.rst:10-32]()

---

