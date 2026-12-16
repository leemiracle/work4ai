<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 13 Performance Optimization · fetched 2026-11-13 -->

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advance/dpo_extension.rst](docs/advance/dpo_extension.rst)
- [docs/advance/fsdp_extension.rst](docs/advance/fsdp_extension.rst)
- [docs/advance/megatron_extension.rst](docs/advance/megatron_extension.rst)
- [docs/examples/ppo_code_architecture.rst](docs/examples/ppo_code_architecture.rst)
- [docs/hybrid_flow.rst](docs/hybrid_flow.rst)
- [docs/perf/perf_tuning.rst](docs/perf/perf_tuning.rst)

</details>



## Purpose and Scope

This document covers performance optimization techniques in `verl` that improve computational efficiency and throughput during training and inference. It details padding removal, dynamic batching strategies, fused kernel implementations, profiling tools, and specialized optimizations for large-scale MoE, MTP, and quantized models.

For memory optimization strategies (offloading, activation checkpointing), see page 12 (Memory Management). For distributed training configuration, see page 6 (Training Engines). For hardware-specific optimizations, see page 14 (Hardware Support).

---

## 13.1 Remove Padding Optimization

### Overview

Remove padding optimization (sequence packing) eliminates wasted computation on padding tokens by converting padded sequences to jagged (packed) tensors. This is particularly effective for RL training where response lengths vary significantly across the batch, as it removes the need to compute attention over padding tokens [docs/perf/perf_tuning.rst:12-13]().

**Title: Padding Removal Data Flow**

```mermaid
graph TB
    subgraph "InputStage"
        PaddedInput["PaddedInput_batch_size_max_seq_len"]
        AttentionMask["AttentionMask_batch_size_max_seq_len"]
    end
    
    subgraph "verl.models.transformers.monkey_patch"
        UnpadFunc["apply_monkey_patch_use_remove_padding_True"]
        Indices["Indices_valid_token_positions"]
        CuSeqlens["CuSeqlens_cumulative_lengths"]
    end
    
    subgraph "ModelForward"
        JaggedTensor["input_ids_rmpad_1_total_nnz"]
        FlashAttn["FlashAttention_cu_seqlens_q_cu_seqlens_k"]
        OutputRmpad["output_rmpad_total_nnz_hidden_size"]
    end
    
    subgraph "PostProcessing"
        PadFunc["pad_input_restore_dynamic_batch"]
        PaddedOutput["PaddedOutput_batch_size_max_seq_len"]
    end
    
    PaddedInput --> UnpadFunc
    AttentionMask --> UnpadFunc
    UnpadFunc --> Indices
    UnpadFunc --> CuSeqlens
    
    Indices --> JaggedTensor
    CuSeqlens --> FlashAttn
    JaggedTensor --> FlashAttn
    FlashAttn --> OutputRmpad
    
    OutputRmpad --> PadFunc
    Indices --> PadFunc
    PadFunc --> PaddedOutput
```
Sources: [docs/perf/perf_tuning.rst:12-13](), [docs/perf/perf_tuning.rst:67-75]()

### Configuration

Enable this optimization by setting `use_remove_padding=True` for the actor and critic models [docs/perf/perf_tuning.rst:70-73](). This is configured in `EngineConfig` [verl/workers/config/engine.py:110]() and can be overridden in specific engine configurations like `McoreEngineConfig` [verl/trainer/config/engine/megatron.yaml:98]() or `VeOmniEngine` [verl/workers/engine/veomni/transformer_impl.py:120]().

```yaml
actor_rollout_ref:
  model:
    use_remove_padding: true
critic:
  model:
    use_remove_padding: true
```

For details, see [Remove Padding Optimization](#13.1).

Sources: [docs/perf/perf_tuning.rst:70-83](), [verl/workers/config/engine.py:110](), [verl/trainer/config/engine/megatron.yaml:98](), [verl/workers/engine/veomni/transformer_impl.py:120]()

---

## 13.2 Dynamic Batching

### Problem Statement

Variable-length sequences create computational imbalance across GPUs in data-parallel training. Without balancing, some GPUs process short sequences quickly while others handle long sequences, creating pipeline bubbles and reducing overall throughput.

### Sequence Length Balancing

`verl` implements sequence balancing to ensure each GPU processes a similar number of tokens in a single forward pass, even if the actual number of sequences (batch size) differs. This is achieved by tuning `*micro_batch_size_per_gpu` parameters [docs/perf/perf_tuning.rst:89-93](). The `EngineConfig` includes `use_dynamic_bsz`, `max_token_len_per_gpu`, and `micro_batch_size_per_gpu` for both training and inference [verl/workers/config/engine.py:99-106]().

**Title: Dynamic Batching Logic in verl**

```mermaid
graph TB
    subgraph "InputData"
        DataProto["DataProto_TensorDict"]
        MaxTokens["max_token_len_per_gpu"]
    end
    
    subgraph "verl.workers.engine_workers"
        CheckDyn["use_dynamic_bsz_True"]
        Balance["prepare_micro_batches"]
    end
    
    subgraph "verl.utils.seqlen_balancing"
        WorkloadCalc["calculate_workload"]
        LDM["karmarkar_karp_LDM_Algorithm"]
    end
    
    subgraph "DistributedBackendExecution"
        EngineWorker["ActorRolloutRefWorker_TrainingWorker"]
        LocalMicro["Local_micro_batch_size_per_GPU"]
    end
    
    DataProto --> CheckDyn
    CheckDyn -->|Yes| Balance
    Balance --> WorkloadCalc
    WorkloadCalc --> LDM
    LDM --> EngineWorker
    EngineWorker --> LocalMicro
```
Sources: [docs/perf/perf_tuning.rst:89-93](), [verl/workers/config/engine.py:99-106]()

### Configuration and Tuning

In `verl`, performance-related parameters like micro-batch size are local to the worker, while algorithmic metrics are global [docs/perf/perf_tuning.rst:92-98](). Key tuning tips include:
- **Gradient Checkpointing**: Enable `enable_gradient_checkpointing` for actor and critic [docs/perf/perf_tuning.rst:111-113]().
- **Micro-batch Size**: Increase `*micro_batch_size_per_gpu` up to the normalized `mini_batch_size` [docs/perf/perf_tuning.rst:114-115]().
- **Forward-only Parameters**: Forward-only micro-batch sizes can be larger than training-related ones [docs/perf/perf_tuning.rst:116-119]().
- **Critic/Reward Models**: Critic and Reward models can often handle larger micro-batch sizes due to smaller vocab sizes [docs/perf/perf_tuning.rst:120-122]().
- **Activation Offloading**: Enable `enable_activation_offload` for FSDP backend [docs/perf/perf_tuning.rst:123-127]().

For details, see [Dynamic Batching](#13.2).

Sources: [docs/perf/perf_tuning.rst:90-128]()

---

## 13.3 Fused Kernels and Flash Attention

### Overview

`verl` utilizes fused kernels and Flash Attention to reduce memory bandwidth bottlenecks and improve GPU utilization. The `EngineConfig` includes a `use_fused_kernels` flag [verl/workers/config/engine.py:108](). Specific engine configurations like `VeOmniEngineConfig` allow detailed control over attention implementation (e.g., `flash_attention_2`, `veomni_flash_attention_2_with_sp`) and MoE implementation (`eager` or `fused`) [verl/trainer/config/engine/veomni.yaml:69-72]().

### Features
- **LigerKernel**: Integrated for SFT performance optimization and fused linear cross entropy [docs/perf/perf_tuning.rst:20]().
- **Flash Attention**: Core dependency for efficient attention computation [verl/utils/experimental/torch_functional.py:28-31]().
- **Ulysses Sequence Parallel**: Utilized for long context training performance [docs/perf/perf_tuning.rst:18]().
- **Forward Prefetch**: Available in the `FSDPEngine` training backend to overlap communication and computation [docs/perf/perf_tuning.rst:22]().

**Title: Fused Linear for PPO Function Dispatch**

```mermaid
graph TD
    A["FusedLinearForPPOFunction_forward"] --> B{{"_LIGER_FUSED_LINEAR_SCALED_CROSS_ENTROPY_available"}}
    B -- Yes --> C["LigerKernel_liger_kernel_ops"]
    B -- No --> D{{"_FLASH_ATTN_CROSS_ENTROPY_AVAILABLE_available"}}
    D -- Yes --> E["FlashAttention_cross_entropy_loss"]
    D -- No --> F["PyTorch_fallback_logits_log_softmax"]
    C --> G["token_log_probs_entropy"]
    E --> G
    F --> G
```
Sources: [docs/perf/perf_tuning.rst:18-24](), [verl/workers/config/engine.py:108](), [verl/trainer/config/engine/veomni.yaml:69-72]()

For details, see [Fused Kernels and Flash Attention](#13.3).

---

## 13.4 Profiling and Performance Metrics

### Tools and Capabilities
`verl` provides several tools to identify bottlenecks across the RL pipeline:
- **FlopsCounter**: Estimates achieved FLOPS for various architectures to calculate Model Flops Utilization (MFU).
- **Theoretical Peak**: Provides theoretical peak FLOPS for NVIDIA, AMD, and Ascend hardware.
- **Logging**: Detailed rollout statistics can be enabled via `actor_rollout_ref.rollout.disable_log_stats=False` [docs/perf/perf_tuning.rst:33-34]().
- **Nsys Profiling**: Supports NVIDIA Nsys profiling via `global_profiler.tool` and `TaskRunnerV1` options [verl/trainer/main_ppo.py:83-95](). Profiling can be enabled via `PROFILE_ENABLE` in scripts [tests/special_e2e/run_ppo_trainer_megatron.sh:161]().

For details, see [Profiling and Performance Metrics](#13.4).

Sources: [docs/perf/perf_tuning.rst:31-34](), [verl/trainer/main_ppo.py:83-95](), [tests/special_e2e/run_ppo_trainer_megatron.sh:161]()

---

## 13.5 Prefix Caching and Request Management

### Rollout Generation Tuning
Inference throughput is optimized via rollout backends (vLLM/SGLang):
- **Memory Utilization**: Set `gpu_memory_utilization` (typically 0.5-0.7) [docs/perf/perf_tuning.rst:35-43]().
- **Max Sequences/Tokens**: Adjust `max_num_seqs` or `max_num_batched_tokens` [docs/perf/perf_tuning.rst:45-49]().
- **TP vs DP Trade-off**: Smaller tensor parallel size spawns more vLLM replicas [docs/perf/perf_tuning.rst:50-55]().
- **CUDA Graph**: `cudagraph_capture_sizes` speeds up execution [docs/perf/perf_tuning.rst:56-61]().

For details, see [Prefix Caching and Request Management](#13.5).

Sources: [docs/perf/perf_tuning.rst:31-65]()

---

## 13.6 Router Replay for MoE Models

For Mixture-of-Experts (MoE) models, `verl` supports consistent routing by recording expert routing decisions during rollout and replaying them during training updates. This is configured via `EngineRouterReplayConfig` [verl/workers/config/engine.py:47-67](), which specifies `mode` (e.g., `R2`, `R3`), `record_file`, and `replay_file`. This configuration is integrated into `EngineConfig` [verl/workers/config/engine.py:115]() and specific engine configurations like `VeOmniEngineConfig` [verl/trainer/config/engine/veomni.yaml:123-135]() and `McoreEngineConfig` [verl/trainer/config/engine/megatron.yaml:119-136]().

**Title: MoE Router Replay Workflow**

```mermaid
graph TD
    A[Rollout Backend] --> B{Record Routing Decisions};
    B -- R3 Mode --> C[Save to record_file];
    C --> D[Training Engine];
    D --> E{Load from replay_file};
    E --> F[Replay Routing Decisions];
    F --> G[MoE Model Forward Pass];
    
    subgraph "R2 Mode"
        H[Compute Log Prob (Forward-only)] --> I{Record Top-K Indices};
        I --> J[Actor Update];
        J --> F;
    end
```
Sources: [verl/workers/config/engine.py:47-67](), [verl/workers/config/engine.py:115](), [verl/trainer/config/engine/veomni.yaml:123-135](), [verl/trainer/config/engine/megatron.yaml:119-136]()

For details, see [Router Replay for MoE Models](#13.6).

---

## 13.7 Multi-Token Prediction (MTP)

MTP support is integrated for advanced models like `mimo-7B-RL` via an MTP patch mechanism to handle multi-token prediction heads.

For details, see [Multi-Token Prediction (MTP)](#13.7).

Sources: [docs/perf/perf_tuning.rst:1-10]()

---

## 13.8 Quantization-Aware Training (QAT) and Low Precision

`verl` supports QAT infrastructure for deploying quantized models:
- **ModelOpt Integration**: Supports NVFP4/W4A16 quantization strategies [verl/trainer/config/engine/fsdp.yaml:91-93]().
- **Backend Patches**: Includes `megatron_qat_patch` and `vllm_modelopt_patch`.
- **Configuration**: `QATEngineConfig` [verl/workers/config/engine.py:127-146]() allows enabling QAT, setting the `mode` (e.g., "fp8", "nvfp4"), `group_size`, `ignore_patterns`, and `activation_observer`. This is integrated into `McoreEngineConfig` [verl/trainer/config/engine/megatron.yaml:139-151]().

For details, see [Quantization-Aware Training (QAT) and Low Precision](#13.8).

Sources: [verl/trainer/config/engine/fsdp.yaml:85-97](), [verl/workers/config/engine.py:127-146](), [verl/trainer/config/engine/megatron.yaml:139-151]()

---

## 13.9 SkipManager and Debug Utilities

The `SkipManager` framework allows developers to skip selected pipeline steps during development and is initialized within `RayPPOTrainer` [verl/trainer/ppo/ray_trainer.py:70]().

For details, see [SkipManager and Debug Utilities](#13.9).

Sources: [verl/trainer/ppo/ray_trainer.py:70]()

---

## 13.10 Shared Prefix Optimization (PrefixGrouper)

For algorithms like GRPO, `PrefixGrouper` optimizes training by grouping samples with shared prompts, decomposing self-attention into prefix self-attention and suffix concat-attention.

**Title: PrefixGrouper Optimization**

```mermaid
graph LR
    subgraph "StandardGRPO"
        PromptA1["PromptA_Resp1"]
        PromptA2["PromptA_Resp2"]
        PromptA3["PromptA_Resp3"]
    end
    
    subgraph "PrefixGrouper"
        PrefixA["SharedPromptA"]
        Suffix1["Resp1"]
        Suffix2["Resp2"]
        Suffix3["Resp3"]
        PG_Forward["pg_forward"]
    end
    
    PromptA1 -.-> PrefixA
    PromptA2 -.-> PrefixA
    PromptA3 -.-> PrefixA
    
    PrefixA --> PG_Forward
    Suffix1 --> PG_Forward
    Suffix2 --> PG_Forward
    Suffix3 --> PG_Forward
```
Sources: [docs/perf/perf_tuning.rst:1-10]()

---

