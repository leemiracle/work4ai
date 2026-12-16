<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/One-RL-to-See-Them-All · page 5 Model Infrastructure · fetched 2026-12-14 -->

# Model Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/models/README.md](verl/models/README.md)
- [verl/models/__init__.py](verl/models/__init__.py)
- [verl/models/llama/__init__.py](verl/models/llama/__init__.py)

</details>



This document covers the VERL model infrastructure that enables distributed training of large Vision-Language Models within the V-Triune framework. The model infrastructure provides optimized, parallelizable implementations of Hugging Face models adapted for packed input processing and multi-GPU training scenarios.

For information about training configuration and execution, see [Training Configuration and Execution](#6.1). For details about model merging and deployment conversion, see [Model Merging and Conversion](#6.2).

## Architecture Overview

The VERL model infrastructure follows a modular design that adapts standard Hugging Face transformers for high-performance distributed training. The system focuses on three key optimizations: packed input processing, native PyTorch parallelism, and efficient memory management.

### VERL Model System Architecture

```mermaid
graph TB
    subgraph "Hugging Face Integration"
        HF_MODEL["HuggingFace Model<br/>transformers.models.*"]
        COPY_PROCESS["Model Copying Process<br/>HF → verl/models/hf"]
        PACKED_ADAPT["Packed Input Adaptation<br/>Remove inference, add cu_seqlens"]
    end
    
    subgraph "VERL Model Layer"
        VERL_BASE["VERL Base Model<br/>verl/models/hf/*"]
        INPUT_FORMAT["Packed Input Format<br/>input_ids, cu_seqlens, max_seqlen"]
        FLASH_ATTN["Flash Attention<br/>Causal mask support"]
    end
    
    subgraph "Parallelism Layer"
        TENSOR_PAR["Tensor Parallelism<br/>torch.distributed.tensor"]
        DATA_PAR["Data Parallelism<br/>FSDP2 APIs"]
        PIPELINE_PAR["Pipeline Parallelism<br/>PyTorch 2.4+"]
    end
    
    subgraph "Model Registry"
        LLAMA_IMPL["Llama Implementation<br/>verl/models/llama/"]
        MODEL_REGISTRY["Model Registration<br/>Parallelism configs"]
        TEST_SUITE["Test Infrastructure<br/>tests/models/hf"]
    end
    
    HF_MODEL --> COPY_PROCESS
    COPY_PROCESS --> PACKED_ADAPT
    PACKED_ADAPT --> VERL_BASE
    
    VERL_BASE --> INPUT_FORMAT
    INPUT_FORMAT --> FLASH_ATTN
    
    VERL_BASE --> TENSOR_PAR
    VERL_BASE --> DATA_PAR
    VERL_BASE --> PIPELINE_PAR
    
    TENSOR_PAR --> LLAMA_IMPL
    DATA_PAR --> LLAMA_IMPL
    PIPELINE_PAR --> LLAMA_IMPL
    
    LLAMA_IMPL --> MODEL_REGISTRY
    MODEL_REGISTRY --> TEST_SUITE
```

Sources: [verl/models/README.md:1-36]()

## Hugging Face Model Adaptation Process

The VERL model system transforms standard Hugging Face models into optimized, parallelizable versions through a systematic five-step process. This adaptation enables efficient distributed training with packed inputs and native PyTorch parallelism.

### Model Conversion Pipeline

```mermaid
flowchart LR
    subgraph "Step 1: Model Copy"
        HF_SOURCE["transformers/models/<model>"]
        VERL_TARGET["verl/models/hf/<model>"]
        COPY_OP["Copy ONLY model file<br/>No tokenizer/config"]
    end
    
    subgraph "Step 2: Packed Input Adaptation"
        REMOVE_INF["Remove inference code<br/>KV cache elimination"]
        MODIFY_INPUTS["Modify input format<br/>input_ids, cu_seqlens, max_seqlen"]
        FLASH_REQ["Require Flash Attention<br/>Causal mask support"]
    end
    
    subgraph "Step 2.5: Testing"
        ADD_TESTS["Add comparison tests<br/>tests/models/hf"]
        VERIFY_EQUIV["Verify equivalence<br/>HF vs VERL versions"]
    end
    
    subgraph "Step 3: Tensor Parallelism"
        TP_CONFIG["TP Configuration<br/>Parameter resharding"]
        TP_HOOKS["Register hooks<br/>Input/output resharding"]
        NATIVE_TP["torch.distributed.tensor<br/>Non-auto parallelism"]
    end
    
    subgraph "Step 4: Data Parallelism"
        FSDP2_API["FSDP2 APIs<br/>torch.distributed.fsdp"]
        DP_SETUP["Data parallel setup<br/>Model sharding"]
    end
    
    HF_SOURCE --> COPY_OP
    COPY_OP --> VERL_TARGET
    VERL_TARGET --> REMOVE_INF
    REMOVE_INF --> MODIFY_INPUTS
    MODIFY_INPUTS --> FLASH_REQ
    FLASH_REQ --> ADD_TESTS
    ADD_TESTS --> VERIFY_EQUIV
    VERIFY_EQUIV --> TP_CONFIG
    TP_CONFIG --> TP_HOOKS
    TP_HOOKS --> NATIVE_TP
    NATIVE_TP --> FSDP2_API
    FSDP2_API --> DP_SETUP
```

Sources: [verl/models/README.md:3-35]()

### Packed Input Format Specification

The VERL model system uses a packed input format that eliminates padding and enables efficient batch processing across variable-length sequences.

| Input Component | Shape | Description |
|-----------------|-------|-------------|
| `input_ids` | `(total_nnz,)` | Concatenated token IDs from all sequences |
| `cu_seqlens` | `(batch_size + 1,)` | Cumulative sequence lengths for unpacking |
| `max_seqlen_in_batch` | `int` | Maximum sequence length in current batch |

The packed format requires Flash Attention with causal masking to properly handle attention computation across variable-length sequences without cross-sequence attention leakage.

Sources: [verl/models/README.md:8-14]()

## Parallelism Strategy Implementation

The VERL model infrastructure implements three forms of parallelism using native PyTorch APIs rather than automated parallelization systems. This approach provides fine-grained control over model sharding and communication patterns.

### Tensor Parallelism Architecture

```mermaid
graph TB
    subgraph "Tensor Parallelism Configuration"
        TP_SPEC["Parallelism Specification<br/>Parameter resharding configs"]
        HOOK_REG["Hook Registration<br/>Input/output resharding"]
        MANUAL_CONFIG["Manual Configuration<br/>NOT auto-parallelism"]
    end
    
    subgraph "PyTorch TP APIs"
        DIST_TENSOR["torch.distributed.tensor.parallel<br/>Core TP framework"]
        TP_TUTORIAL["TP Tutorial Implementation<br/>pytorch.org/tutorials"]
        PARAM_RESHARD["Parameter Resharding<br/>Before/after forward"]
    end
    
    subgraph "FSDP2 Integration"
        FSDP2_API["FSDP2 APIs<br/>Data parallelism layer"]
        TORCHTITAN["TorchTitan Integration<br/>parallelize_llama.py"]
        COMBINED_PAR["Combined Parallelism<br/>TP + DP + PP"]
    end
    
    subgraph "Pipeline Parallelism (Future)"
        PYTORCH_24["PyTorch 2.4+ Support<br/>Pipeline parallelism"]
        ALPHA_STATUS["Currently Alpha<br/>Nightly version only"]
        TORCHTITAN_REF["TorchTitan Reference<br/>Implementation guide"]
    end
    
    TP_SPEC --> HOOK_REG
    HOOK_REG --> MANUAL_CONFIG
    MANUAL_CONFIG --> DIST_TENSOR
    
    DIST_TENSOR --> TP_TUTORIAL
    TP_TUTORIAL --> PARAM_RESHARD
    
    PARAM_RESHARD --> FSDP2_API
    FSDP2_API --> TORCHTITAN
    TORCHTITAN --> COMBINED_PAR
    
    COMBINED_PAR --> PYTORCH_24
    PYTORCH_24 --> ALPHA_STATUS
    ALPHA_STATUS --> TORCHTITAN_REF
```

Sources: [verl/models/README.md:20-35]()

### Model Parallelism Implementation Strategy

The implementation follows a systematic approach to applying multiple parallelism strategies:

1. **Tensor Parallelism (Step 3)**: Uses `torch.distributed.tensor.parallel` APIs with manual configuration of parameter resharding. The system registers hooks to perform input/output resharding before and after model forward passes.

2. **Data Parallelism (Step 4)**: Implements FSDP2 APIs for efficient data-parallel training, following the TorchTitan reference implementation in `parallelize_llama.py:413`.

3. **Pipeline Parallelism (Step 5)**: Planned for PyTorch 2.4+ integration, currently available only in alpha nightly versions with TorchTitan providing reference implementations.

Sources: [verl/models/README.md:20-35]()

## Testing and Validation Infrastructure

The VERL model system includes comprehensive testing infrastructure to ensure equivalence between Hugging Face and VERL model implementations. The testing framework validates both functional correctness and performance characteristics.

### Test Infrastructure Organization

```mermaid
graph LR
    subgraph "Test Structure"
        TEST_BASE["tests/models/hf/<model>/"]
        COMPARE_TEST["Comparison Tests<br/>HF vs VERL equivalence"]
        INFRA_TEST["Infrastructure Tests<br/>Parallelism validation"]
    end
    
    subgraph "Validation Process"
        FUNC_EQUIV["Functional Equivalence<br/>Output comparison"]
        PERF_VALIDATE["Performance Validation<br/>Speed/memory checks"]
        PARALLEL_TEST["Parallelism Testing<br/>Multi-GPU validation"]
    end
    
    subgraph "Model Registry"
        LLAMA_REG["Llama Registration<br/>verl/models/llama/"]
        CONFIG_REG["Configuration Registry<br/>Parallelism configs"]
        VALIDATION["Validation Results<br/>Test outcomes"]
    end
    
    TEST_BASE --> COMPARE_TEST
    COMPARE_TEST --> INFRA_TEST
    
    COMPARE_TEST --> FUNC_EQUIV
    INFRA_TEST --> PERF_VALIDATE
    PERF_VALIDATE --> PARALLEL_TEST
    
    FUNC_EQUIV --> LLAMA_REG
    PARALLEL_TEST --> CONFIG_REG
    CONFIG_REG --> VALIDATION
```

Sources: [verl/models/README.md:16-18]()

The testing infrastructure ensures that VERL model implementations maintain mathematical equivalence with their Hugging Face counterparts while providing the performance benefits of packed input processing and distributed parallelism. Each adapted model must pass equivalence tests before integration into the training pipeline.

Sources: [verl/models/README.md:1-36](), [verl/models/__init__.py:1-14](), [verl/models/llama/__init__.py:1-14]()

---

