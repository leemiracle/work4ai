<!-- source: DeepWiki mcp.deepwiki.com · repo WooooDyy/AgentGym-RL · page 9 Performance Optimization · fetched 2026-11-22 -->

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/perf/perf_tuning.rst](AgentGym-RL/docs/perf/perf_tuning.rst)

</details>



This document provides comprehensive guidance for optimizing verl performance across all stages of the RL training pipeline. It covers rollout generation throughput, training efficiency optimizations, memory management, and advanced techniques for scaling to production workloads.

For algorithm-specific training details, see [PPO Training](#5.1). For backend configuration, see [Training and Inference Backends](#4).

## Optimization Overview

The verl framework has multiple optimization points across the distributed training pipeline, from data loading through model updates:

```mermaid
graph TB
    subgraph "Performance Optimization Areas"
        ROLLOUT["Rollout Generation<br/>vLLM/TGI Backends"]
        TRAINING["Training Pipeline<br/>FSDP/Megatron Backends"] 
        MEMORY["Memory Optimization<br/>Sequence Packing & Dynamic Batching"]
        CONTEXT["Long Context<br/>Ulysses Sequence Parallel"]
        ADVANCED["Advanced Optimizations<br/>LigerKernel & Flash Attention"]
    end
    
    subgraph "Key Configuration Parameters"
        GPU_MEM["gpu_memory_utilization"]
        MAX_SEQS["max_num_seqs"]
        BATCH_SIZE["micro_batch_size_per_gpu"]
        REMOVE_PAD["use_remove_padding"]
        DYN_BSZ["use_dynamic_bsz"] 
        ULYSSES["ulysses_sequence_parallel_size"]
    end
    
    subgraph "Performance Monitoring"
        STATS["disable_log_stats=False"]
        METRICS["GPU Cache Utilization"]
        THROUGHPUT["Tokens/Second Metrics"]
    end
    
    ROLLOUT --> GPU_MEM
    ROLLOUT --> MAX_SEQS
    TRAINING --> BATCH_SIZE
    MEMORY --> REMOVE_PAD
    MEMORY --> DYN_BSZ
    CONTEXT --> ULYSSES
    
    STATS --> METRICS
    METRICS --> THROUGHPUT
```

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:1-165]()

## Rollout Generation Optimization

### vLLM Backend Tuning

The rollout generation phase typically represents the performance bottleneck in RL training. verl supports optimizing vLLM-based rollout through several key parameters:

```mermaid
graph LR
    subgraph "vLLM Optimization Pipeline"
        CONFIG["actor_rollout_ref.rollout"]
        MEMORY["gpu_memory_utilization<br/>0.5-0.7 recommended"]
        BATCH["max_num_seqs<br/>max_num_batched_tokens"]
        PARALLEL["tensor_parallel_size<br/>Balance TP vs DP"]
        CACHE["KVCache Utilization<br/>Monitor via logs"]
    end
    
    subgraph "Performance Monitoring"
        STATS["disable_log_stats=False"]
        LOGS["Rollout Statistics"]
        UTIL["GPU Cache Utilization"]
    end
    
    CONFIG --> MEMORY
    CONFIG --> BATCH  
    CONFIG --> PARALLEL
    MEMORY --> CACHE
    BATCH --> CACHE
    
    STATS --> LOGS
    LOGS --> UTIL
    UTIL --> CACHE
    
    subgraph "Trade-offs"
        TP_VS_DP["TP: Lower Memory<br/>DP: Higher Throughput"]
        BATCH_VS_MEM["Larger Batches vs<br/>Memory Constraints"]
    end
    
    PARALLEL --> TP_VS_DP
    BATCH --> BATCH_VS_MEM
```

#### Key Parameters

| Parameter | Purpose | Recommended Values |
|-----------|---------|-------------------|
| `gpu_memory_utilization` | Pre-allocates GPU KVCache memory | 0.5-0.7 (balance throughput vs OOM risk) |
| `max_num_seqs` | Maximum concurrent sequences per batch | Increase if cache utilization is low |
| `max_num_batched_tokens` | Maximum tokens processed per batch | > 2048 for higher throughput |
| `tensor_parallel_size` | Tensor parallelism degree | Smaller values enable more replicas |

#### Optimization Process

1. **Enable logging**: Set `actor_rollout_ref.rollout.disable_log_stats=False` 
2. **Monitor cache utilization**: Check GPU cache usage in logs
3. **Increase batch parameters**: If utilization is low, increase `max_num_seqs` or `max_num_batched_tokens`
4. **Balance parallelism**: Prefer data parallelism over tensor parallelism when memory allows

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:20-44]()

### Backend Upgrade Considerations

Performance can be significantly improved by upgrading vLLM versions. The framework supports upgrading from v0.6.3 to v0.7 for enhanced throughput.

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:45]()

## Training Pipeline Optimization

### Sequence Packing (Remove Padding)

Sequence packing eliminates padding tokens and improves GPU utilization by concatenating multiple sequences:

```mermaid
graph TB
    subgraph "Sequence Packing Support"
        SUPPORTED["Supported Models<br/>llama, mistral, gemma1, qwen"]
        CONFIG["use_remove_padding=True"]
        TRANSFORMERS["transformers library<br/>sequence packing implementation"]
    end
    
    subgraph "Model Registration Process"
        TEST["tests/model/test_transformer.py"]
        REGISTRY["verl/models/registry.py"]
        VALIDATE["pytest validation"]
    end
    
    subgraph "Performance Benefits"
        UTIL["Higher GPU Utilization"]
        THROUGHPUT["Increased Training Throughput"]
        MEMORY["Reduced Memory Waste"]
    end
    
    SUPPORTED --> CONFIG
    CONFIG --> TRANSFORMERS
    TRANSFORMERS --> UTIL
    UTIL --> THROUGHPUT
    UTIL --> MEMORY
    
    TEST --> VALIDATE
    VALIDATE --> REGISTRY
    REGISTRY --> CONFIG
```

#### Adding New Models

To enable sequence packing for additional models:

1. Add model config to [tests/model/test_transformer.py:24]()
2. Run validation: `pytest -s tests/model/test_transformer.py`
3. If tests pass, add to [verl/models/registry.py:24]()

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:47-63]()

### Batch Size Optimization

verl uses a hierarchical batching system with global algorithmic parameters and local performance parameters:

```mermaid
graph TB
    subgraph "Batch Size Architecture"
        GLOBAL["Global Parameters<br/>train_batch_size<br/>ppo_mini_batch_size"]
        LOCAL["Local Parameters<br/>*micro_batch_size_per_gpu<br/>*max_token_len_per_gpu"]
        NORM["Normalization Logic<br/>Per-worker distribution"]
    end
    
    subgraph "Worker Types & Batch Sizes"
        ACTOR["Actor Workers<br/>actor.ppo_micro_batch_size_per_gpu"]
        CRITIC["Critic Workers<br/>critic.ppo_micro_batch_size_per_gpu"]
        REF["Reference Workers<br/>ref.log_prob_micro_batch_size_per_gpu"]
        REWARD["Reward Workers<br/>reward_model.forward_micro_batch_size_per_gpu"]
    end
    
    subgraph "Optimization Guidelines"
        GRAD_CKPT["enable_gradient_checkpointing=True"]
        FWD_ONLY["Forward-only: 2x larger batches"]
        VOCAB_SIZE["Critic/Reward: Larger than Actor<br/>Due to vocab size differences"]
    end
    
    GLOBAL --> NORM
    NORM --> ACTOR
    NORM --> CRITIC
    NORM --> REF
    NORM --> REWARD
    
    GRAD_CKPT --> ACTOR
    GRAD_CKPT --> CRITIC
    FWD_ONLY --> REF
    FWD_ONLY --> REWARD
    VOCAB_SIZE --> CRITIC
    VOCAB_SIZE --> REWARD
```

#### Batch Size Tuning Strategy

| Component | Parameter | Optimization Approach |
|-----------|-----------|----------------------|
| Actor Training | `actor.ppo_micro_batch_size_per_gpu` | Increase until equals normalized mini-batch size |
| Critic Training | `critic.ppo_micro_batch_size_per_gpu` | Can be larger than actor (no vocab size constraint) |
| Reference Forward | `ref.log_prob_micro_batch_size_per_gpu` | 2x larger than training batches |
| Rollout Forward | `rollout.log_prob_micro_batch_size_per_gpu` | 2x larger than training batches |

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:66-101](), [AgentGym-RL/verl/workers/fsdp_workers.py:120-127]()

## Dynamic Batch Size Optimization

Dynamic batching processes a consistent number of tokens per forward pass while varying the actual batch size:

```mermaid
graph TB
    subgraph "Dynamic Batch Size Configuration"
        ENABLE["use_dynamic_bsz=True"]
        TOKEN_LIMITS["Token-based Parameters<br/>Replace micro_batch_size_per_gpu"]
    end
    
    subgraph "Token Limit Parameters"
        ACTOR_BWD["actor.ppo_max_token_len_per_gpu<br/>Forward + Backward"]
        CRITIC_BWD["critic.ppo_max_token_len_per_gpu<br/>Forward + Backward"] 
        REF_FWD["ref.log_prob_max_token_len_per_gpu<br/>Forward Only"]
        ROLLOUT_FWD["rollout.log_prob_max_token_len_per_gpu<br/>Forward Only"]
        REWARD_FWD["reward_model.forward_max_token_len_per_gpu<br/>Forward Only"]
    end
    
    subgraph "Sizing Guidelines"
        BASE_SIZE["Base: 2-3x (prompt + response) length"]
        FWD_MULTIPLIER["Forward-only: 2x backward limits"]
        CRITIC_MULTIPLIER["Critic/Reward: 2-4x actor limits"]
    end
    
    ENABLE --> TOKEN_LIMITS
    TOKEN_LIMITS --> ACTOR_BWD
    TOKEN_LIMITS --> CRITIC_BWD
    TOKEN_LIMITS --> REF_FWD
    TOKEN_LIMITS --> ROLLOUT_FWD
    TOKEN_LIMITS --> REWARD_FWD
    
    BASE_SIZE --> ACTOR_BWD
    BASE_SIZE --> CRITIC_BWD
    FWD_MULTIPLIER --> REF_FWD
    FWD_MULTIPLIER --> ROLLOUT_FWD
    CRITIC_MULTIPLIER --> REWARD_FWD
```

### Dynamic Batch Size Benefits

- **Memory efficiency**: Consistent token processing regardless of sequence length variation
- **Higher throughput**: Better GPU utilization across varying sequence lengths  
- **Simplified tuning**: Focus on token limits rather than batch sizes

### Parameter Relationships

The token limits follow this hierarchy:
- `actor.ppo_max_token_len_per_gpu` (base limit)
- `ref/rollout.log_prob_max_token_len_per_gpu` ≥ 2x actor limit
- `critic.ppo_max_token_len_per_gpu` ≥ 2x actor limit  
- `reward_model.forward_max_token_len_per_gpu` ≥ 2x actor limit

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:103-139](), [AgentGym-RL/examples/ppo_trainer/run_qwen2-7b_rm_seq_balance.sh:25-40]()

## Long Context Training Optimization

### Ulysses Sequence Parallel

For training with sequences longer than 32k tokens, Ulysses Sequence Parallel distributes attention computation across multiple GPUs:

```mermaid
graph TB
    subgraph "Ulysses Sequence Parallel Architecture"
        CONFIG["ulysses_sequence_parallel_size > 1"]
        MODELS["Per-Model Configuration<br/>actor, ref, critic, reward"]
        FLEXIBLE["Different sizes per model type"]
    end
    
    subgraph "Long Context Adaptations"
        REDUCE_BATCH["Decrease micro_batch_size_per_gpu"]
        REDUCE_TOKENS["Decrease max_token_len_per_gpu"] 
        AVOID_OOM["Prevent Out-of-Memory"]
    end
    
    subgraph "Attention Distribution"
        SEQ_SPLIT["Sequence Dimension Splitting"]
        MULTI_GPU["Multi-GPU Attention Compute"]
        COMMUNICATION["Inter-GPU Communication"]
    end
    
    CONFIG --> MODELS
    MODELS --> FLEXIBLE
    CONFIG --> SEQ_SPLIT
    SEQ_SPLIT --> MULTI_GPU
    MULTI_GPU --> COMMUNICATION
    
    CONFIG --> REDUCE_BATCH
    CONFIG --> REDUCE_TOKENS
    REDUCE_BATCH --> AVOID_OOM
    REDUCE_TOKENS --> AVOID_OOM
```

### Configuration Strategy

When enabling Ulysses Sequence Parallel:

1. **Set parallel size**: Configure `ulysses_sequence_parallel_size` for each model type
2. **Reduce batch parameters**: Lower `micro_batch_size_per_gpu` and `max_token_len_per_gpu` 
3. **Balance memory vs parallelism**: Higher parallel sizes reduce per-GPU memory but increase communication overhead

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:140-148]()

## Advanced Optimizations

### LigerKernel for SFT

LigerKernel provides high-performance kernels specifically optimized for Supervised Fine-Tuning:

```mermaid
graph LR
    subgraph "LigerKernel Integration"
        INSTALL["pip3 install liger-kernel"]
        CONFIG["use_liger: True"]
        SFT_CONFIG["verl/trainer/config/sft_trainer.yaml"]
    end
    
    subgraph "Performance Benefits"
        KERNEL_OPT["Optimized Kernel Operations"]
        SFT_PERF["Improved SFT Training Efficiency"]
        MEMORY_EFF["Better Memory Utilization"]
    end
    
    INSTALL --> CONFIG
    CONFIG --> SFT_CONFIG
    CONFIG --> KERNEL_OPT
    KERNEL_OPT --> SFT_PERF
    KERNEL_OPT --> MEMORY_EFF
```

#### Configuration

In your SFT configuration file:

```yaml
model:
  use_liger: True  # Enable LigerKernel optimizations
```

LigerKernel is particularly effective for SFT scenarios and should be enabled when training efficiency is critical.

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:149-164]()

### Additional Optimization Features

The framework includes several other performance optimizations:

| Feature | Purpose | Configuration |
|---------|---------|---------------|
| Gradient Checkpointing | Reduce memory usage during backpropagation | `enable_gradient_checkpointing=True` |
| Flash Attention | Accelerated attention computation | Automatically enabled when available |
| Sequence Packing | Eliminate padding overhead | `use_remove_padding=True` |
| Sleep Mode | Reduce GPU idle time in vLLM | Built into vLLM backend |

## Performance Monitoring

### Key Metrics to Track

Monitor these metrics to assess optimization effectiveness:

- **Rollout throughput**: Tokens/second during generation
- **GPU cache utilization**: From vLLM statistics  
- **Memory utilization**: Per-GPU memory usage
- **Training throughput**: Samples/second during policy updates

### Debugging Performance Issues

1. **Enable detailed logging**: Set `disable_log_stats=False` for all components
2. **Check resource utilization**: Monitor GPU memory and compute usage
3. **Profile bottlenecks**: Use tools like `nvidia-smi` and Ray dashboard
4. **Validate configurations**: Ensure batch sizes and token limits are appropriate

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:25]()

---

