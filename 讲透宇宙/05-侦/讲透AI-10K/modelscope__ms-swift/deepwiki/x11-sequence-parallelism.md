<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · extra page Sequence Parallelism · fetched 2026-11-19 -->

# Sequence Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/megatron/rlhf/gkd/opsd.sh](examples/megatron/rlhf/gkd/opsd.sh)
- [examples/train/rlhf/opsd/opsd.sh](examples/train/rlhf/opsd/opsd.sh)
- [examples/train/rlhf/opsd/opsd_plugin.py](examples/train/rlhf/opsd/opsd_plugin.py)
- [examples/train/sequence_parallel/sequence_parallel_qwen3_5.sh](examples/train/sequence_parallel/sequence_parallel_qwen3_5.sh)
- [swift/dataloader/dispatcher.py](swift/dataloader/dispatcher.py)
- [swift/dataset/packing.py](swift/dataset/packing.py)
- [swift/megatron/trainers/vocab_parallel_utils.py](swift/megatron/trainers/vocab_parallel_utils.py)
- [swift/sequence_parallel/__init__.py](swift/sequence_parallel/__init__.py)
- [swift/sequence_parallel/ring_utils.py](swift/sequence_parallel/ring_utils.py)
- [swift/sequence_parallel/sequence_parallel.py](swift/sequence_parallel/sequence_parallel.py)
- [swift/sequence_parallel/ulysses.py](swift/sequence_parallel/ulysses.py)
- [swift/sequence_parallel/utils.py](swift/sequence_parallel/utils.py)
- [swift/sequence_parallel/zigzag_ring_attn.py](swift/sequence_parallel/zigzag_ring_attn.py)
- [swift/sequence_parallel/zigzag_ring_attn_npu.py](swift/sequence_parallel/zigzag_ring_attn_npu.py)
- [tests/general/test_packing_multiprocessing_context.py](tests/general/test_packing_multiprocessing_context.py)
- [tests/megatron/test_vocab_parallel_grad.py](tests/megatron/test_vocab_parallel_grad.py)
- [tests/sequence_parallel/test_moe_aux_loss.py](tests/sequence_parallel/test_moe_aux_loss.py)
- [tests/sequence_parallel/test_sp_loss_grad_parity.py](tests/sequence_parallel/test_sp_loss_grad_parity.py)
- [tests/sequence_parallel/test_zigzag_ring_attn.py](tests/sequence_parallel/test_zigzag_ring_attn.py)
- [tests/sequence_parallel/test_zigzag_ring_attn_cuda_e2e.py](tests/sequence_parallel/test_zigzag_ring_attn_cuda_e2e.py)
- [tests/sequence_parallel/test_zigzag_ring_attn_npu.py](tests/sequence_parallel/test_zigzag_ring_attn_npu.py)
- [tests/sequence_parallel/test_zigzag_ring_attn_npu_e2e.py](tests/sequence_parallel/test_zigzag_ring_attn_npu_e2e.py)
- [tests/test_align/test_template/test_spark.py](tests/test_align/test_template/test_spark.py)
- [tests/train/test_chunked_cross_entropy.py](tests/train/test_chunked_cross_entropy.py)
- [tests/train/test_sp_sampling_options.py](tests/train/test_sp_sampling_options.py)
- [tests/train/test_sp_token_stats.py](tests/train/test_sp_token_stats.py)

</details>



Sequence Parallelism is a distributed training optimization technique in `ms-swift` that splits long sequences across multiple GPUs to handle sequences that exceed single-GPU memory capacity. Unlike tensor parallelism (which splits model layers) or pipeline parallelism (which splits layer stages), sequence parallelism divides the sequence dimension itself across devices.

This page documents the sequence parallelism implementation in the standard training path. For large-scale distributed training with Megatron-SWIFT including context parallelism (CP), see [4.5.1]().

---

## Purpose and Scope

Sequence parallelism in `ms-swift` enables:
- **Long sequence training**: Process sequences longer than single-GPU memory limits by partitioning them.
- **Memory optimization**: Distribute activation memory across GPUs within a sequence parallel group.
- **Efficiency**: Seamlessly combine with **padding-free** training and **packing** to maximize GPU throughput.
- **Hybrid Parallelism**: Support for **DeepSpeed Ulysses** (All-to-All based) and **Ring Attention** (P2P based) mechanisms to scale context length across both CUDA and Ascend NPU hardware.

It is currently supported in standard training workflows including SFT (Supervised Fine-Tuning), PT (Pre-training), and RLHF (GRPO/DPO).

Sources: [swift/sequence_parallel/ulysses.py:95-147](), [swift/sequence_parallel/sequence_parallel.py:64-78](), [swift/trainers/seq2seq_trainer.py:104-106]()

---

## Architecture and Data Flow

The sequence parallelism implementation bridges the gap between high-level user arguments and low-level tensor operations via a specialized data loading and hook-based execution system.

### System Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space (User Config)"
        U1[""sequence_parallel_size""]
        U2[""packing""]
        U3[""padding_free""]
    end

    subgraph "Code Entity Space (Implementation)"
        Args["BaseArguments<br/>sequence_parallel_size"]
        SPClass["SequenceParallel Class<br/>(swift/sequence_parallel/sequence_parallel.py)"]
        
        subgraph "Data Layer"
            PackDS["PackingDataset<br/>(swift/dataset/packing.py)"]
            CalcGroup["calculate_matched_group<br/>(Binpacking strategy)"]
        end

        subgraph "Execution Layer"
            DistAttn["DistributedAttention<br/>(swift/sequence_parallel/ulysses.py)"]
            SeqAllToAll["_SeqAllToAll<br/>(Autograd All-to-All)"]
            ZigZag["zigzag_ring_flash_attn_varlen_func<br/>(Ring Attention impl)"]
            LossSP["per_token_loss_func_sp<br/>(swift/trainers/utils.py)"]
        end
    end

    U1 --> Args
    U2 --> PackDS
    U3 --> PackDS
    Args --> SPClass
    PackDS --> CalcGroup
    SPClass --> DistAttn
    DistAttn --> SeqAllToAll
    DistAttn --> ZigZag
    SPClass --> LossSP
```

**Diagram: Mapping User Concepts to Code Entities**

Sources: [swift/arguments/base_args/base_args.py:106-110](), [swift/sequence_parallel/sequence_parallel.py:64-78](), [swift/sequence_parallel/ulysses.py:74-93](), [swift/dataset/packing.py:87-103](), [swift/trainers/seq2seq_trainer.py:104-106]()

---

## Key Features

### 1. Packing and Padding-free Support
In multimodal training or long-text tasks, sequences vary in length. `ms-swift` uses `PackingDataset` to minimize wasted computation.

- **Packing**: Concatenates multiple short sequences into a single `packing_length` sequence. It uses a `binpack` strategy (best-fit-decreasing) or `sequential` strategy (next-fit) [swift/dataset/packing.py:53-84]().
- **Padding-free**: When `packing` is enabled, `padding_free` is automatically set to `True` [swift/dataset/packing.py:104-105](). This ensures the model processes only valid tokens, typically using `flash_attn` varlen kernels.
- **Multiprocessing**: Packing supports multi-process execution with configurable contexts (`spawn` vs `fork`) to avoid deadlocks when CUDA or `torch.distributed` is already initialized [swift/dataset/packing.py:16-33]().

Sources: [swift/dataset/packing.py:53-84](), [swift/dataset/packing.py:87-114](), [swift/arguments/base_args/base_args.py:106-110]()

### 2. Sequence Parallel Execution and Tensor Gathering
When `sequence_parallel_size > 1`, the training loop shards the sequence dimension across the sequence parallel (SP) group. To manage distributed unpadded tensors and loss computation, specialized autograd functions are provided in `swift/sequence_parallel/utils.py`.

- **`GatherTensor`**: Autograd-supported function that gathers sharded tensors across the sequence parallel group, handling positional offsets or padding when required [swift/sequence_parallel/utils.py:13-28]().
- **`GatherLoss`**: Gathers loss and label tensors from sequence groups during distributed evaluation or per-token loss calculations [swift/sequence_parallel/utils.py:30-63]().
- **Per-Token Loss**: Standard cross-entropy is replaced by distributed-aware loss functions to compute accurate token-level statistics across sharded sequences [swift/trainers/seq2seq_trainer.py:21]().

Sources: [swift/sequence_parallel/utils.py:13-63](), [swift/trainers/seq2seq_trainer.py:101-106]()

---

## Implementation Details

### Distributed Attention Mechanisms
The `DistributedAttention` module (found in `swift/sequence_parallel/ulysses.py`) wraps local attention to enable multi-GPU context scaling.

- **Ulysses Parallelism**: Uses `all_to_all_single` to redistribute the sequence dimension across the head dimension before local attention, and reverses the operation after [swift/sequence_parallel/ulysses.py:56-71]().
- **Ring Attention**: Integrates `zigzag_ring_flash_attn_varlen_func` which implements a P2P communication ring for Q, K, and V tensors under CUDA [swift/sequence_parallel/zigzag_ring_attn.py:165-189]().
- **NPU Optimization**: For Ascend NPU hardware, specialized kernels like `npu_fusion_attention` and `npu_fusion_attention_grad` are utilized within `swift/sequence_parallel/zigzag_ring_attn_npu.py` to maintain high performance [swift/sequence_parallel/zigzag_ring_attn_npu.py:112-147]().

### Data Flow and Autograd Architecture

```mermaid
graph TB
    subgraph "Execution Pipeline Space"
        Input["Token Inputs / Embeddings"] --> Prep["SequenceParallel.prepare_inputs()"]
        Prep --> DistAttn["DistributedAttention.forward()"]
        
        subgraph "Attention Sharding"
            DistAttn -->|Sp World Size > 1| Ulysses["_SeqAllToAll (Ulysses)"]
            DistAttn -->|Ring World Size > 1| Ring["zigzag_ring_flash_attn_varlen_func"]
        end
        
        Ulysses --> LocalAttn["Local Attention Computation"]
        Ring --> LocalAttn
        
        LocalAttn --> LossComp["Per-Token Loss Function"]
        LossComp --> Gather["GatherLoss / GatherTensor"]
        Gather --> Backprop["Backward Pass & Gradient Split"]
    end
```

**Diagram: Sequence Parallel Data Flow and Execution Pipeline**

Sources: [swift/sequence_parallel/ulysses.py:110-147](), [swift/sequence_parallel/utils.py:13-63](), [swift/sequence_parallel/sequence_parallel.py:64-78]()

### Masking and Position IDs
Sequence parallelism requires careful handling of causal masks and position IDs:
- **Mask Patcher**: `SequenceParallel` patches `transformers.masking_utils` to ensure that causal masks are correctly generated for the full global sequence even when local ranks only see shards [swift/sequence_parallel/sequence_parallel.py:85-151]().
- **Position IDs**: Real position IDs are managed to support `mrope` (multimodal RoPE) and other specialized embeddings that depend on the absolute position in the sequence [swift/sequence_parallel/sequence_parallel.py:81-83]().

Sources: [swift/sequence_parallel/sequence_parallel.py:81-151](), [swift/sequence_parallel/ulysses.py:123-137]()

---

## Configuration Summary

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `sequence_parallel_size` | `int` | `1` | Number of GPUs to split a single sequence across. |
| `packing` | `bool` | `False` | Whether to pack multiple sequences into one `max_length` buffer. |
| `packing_strategy` | `str` | `'binpack'` | Algorithm for packing: `binpack` or `sequential`. |
| `packing_num_proc` | `int` | `1` | Number of processes used for the packing stage. |
| `attn_impl` | `str` | `None` | Attention implementation; `flash_attn` is recommended for SP. |

Sources: [swift/arguments/base_args/base_args.py:106-110](), [swift/dataset/packing.py:90-103]()

---

