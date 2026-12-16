<!-- source: DeepWiki mcp.deepwiki.com · repo GeeeekExplorer/nano-vllm · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [nanovllm/llm.py](nanovllm/llm.py)

</details>



## Purpose and Scope

This document introduces Nano-vLLM, a lightweight implementation of vLLM built from scratch in approximately 1,200 lines of Python code. It covers the system's design philosophy, high-level architecture, core optimization techniques, and key components. For detailed implementation information about specific components, see [Core Engine Components](#2). For installation and usage instructions, see [Getting Started](#1.1).

## What is Nano-vLLM

Nano-vLLM is a high-performance offline inference engine for large language models that achieves comparable speeds to vLLM while maintaining a simple, readable codebase. The system implements a complete inference stack including:

- **Request orchestration** via `LLMEngine` for managing multiple concurrent generation requests.
- **Memory management** with a paged KV cache system through `BlockManager`.
- **Batch scheduling** using `Scheduler` to optimize GPU utilization.
- **Distributed execution** supporting tensor parallelism across multiple GPUs.
- **Model execution** with CUDA graph optimization and FlashAttention integration.

The primary API is the `LLM` class, which inherits from `LLMEngine` [nanovllm/llm.py:4-5]() and provides a simple interface for generating text:

```python
from nanovllm import LLM, SamplingParams
llm = LLM("/model/path", tensor_parallel_size=1)
outputs = llm.generate(["Hello"], SamplingParams(temperature=0.6))
```

**Sources:** [README.md:9-44](), [nanovllm/llm.py:1-6]()

## Design Philosophy

Nano-vLLM prioritizes **code clarity and readability** over feature completeness. The entire inference stack—from tokenization to distributed execution—fits in a compact codebase that developers can understand and modify. Key design principles include:

| Principle | Implementation |
|-----------|----------------|
| **Minimalism** | Core inference in ~1,200 lines; no unnecessary abstractions [README.md:16]() |
| **Performance** | Matches or exceeds vLLM throughput through careful optimization [README.md:15]() |
| **Transparency** | Direct implementation without hidden complexity layers |
| **Modularity** | Clean separation between engine, model, and infrastructure layers |

The system supports the **Qwen3** architecture as a reference implementation, demonstrating all major optimizations (prefix caching, tensor parallelism, CUDA graphs) without the generalization overhead required for production systems.

**Sources:** [README.md:11-17]()

## System Architecture

### Component Hierarchy

The system is organized into logical layers that process inference requests from user input to generated tokens. The following diagram bridges the high-level system names to their specific code entities.

**Code Entity Map: System Layers**
```mermaid
graph TB
    subgraph "UserInterfaceLayer"
        ["class LLM"] -- "nanovllm/llm.py" --> LLM
        ["class SamplingParams"] -- "nanovllm/sampler.py" --> SP
    end
    
    subgraph "InferenceEngineLayer"
        ["class LLMEngine"] -- "nanovllm/engine/llm_engine.py" --> Engine
        ["AutoTokenizer"] -- "transformers" --> Tokenizer
        ["class Scheduler"] -- "nanovllm/engine/scheduler.py" --> Scheduler
    end
    
    subgraph "MemoryManagementLayer"
        ["class BlockManager"] -- "nanovllm/engine/block_manager.py" --> BlockMgr
        ["class Sequence"] -- "nanovllm/sequence.py" --> Seq
        ["class Block"] -- "nanovllm/engine/block_manager.py" --> Block
    end
    
    subgraph "ModelExecutionLayer"
        ["class ModelRunner"] -- "nanovllm/engine/model_runner.py" --> MR
        ["class Qwen3ForCausalLM"] -- "nanovllm/models/qwen3.py" --> Model
        ["class Sampler"] -- "nanovllm/sampler.py" --> Sampler
    end
    
    LLM --> Engine
    LLM --> SP
    Engine --> Scheduler
    Engine --> Tokenizer
    Engine --> MR
    Scheduler --> BlockMgr
    Scheduler --> Seq
    BlockMgr --> Block
    MR --> Model
    MR --> Sampler
```

**Sources:** [nanovllm/llm.py:1-6](), [nanovllm/engine/llm_engine.py:1-10](), [nanovllm/engine/model_runner.py:1-10](), [nanovllm/engine/scheduler.py:1-10](), [nanovllm/engine/block_manager.py:1-10]()

### Request Processing Pipeline

Each inference request flows through the system following this execution path, utilizing specific methods within the core classes.

**Code Entity Map: Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant LLM as "LLM.generate()"
    participant Engine as "LLMEngine.step()"
    participant Scheduler as "Scheduler.schedule()"
    participant BlockMgr as "BlockManager.allocate()"
    participant ModelRunner as "ModelRunner.run()"
    participant Model as "Qwen3ForCausalLM.forward()"
    
    User->>LLM: "generate(prompts, sampling_params)"
    LLM->>Engine: "Internal loop calls step()"
    
    Engine->>Scheduler: "schedule()"
    Scheduler->>BlockMgr: "allocate() or may_append()"
    Scheduler-->>Engine: "List[SequenceGroup]"
    
    Engine->>ModelRunner: "run(seq_groups)"
    ModelRunner->>Model: "forward(input_ids, positions, ...)"
    Model-->>ModelRunner: "logits"
    ModelRunner->>ModelRunner: "Sampler.sample(logits)"
    ModelRunner-->>Engine: "Dict[seq_id, token_id]"
    
    Engine->>Scheduler: "update_seq_group_status()"
    Engine-->>LLM: "RequestOutput"
    LLM-->>User: "Final text"
```

**Execution Phases:**
1. **Scheduling**: `Scheduler` determines which sequences to process (prefill vs. decode) based on resource availability.
2. **Memory Allocation**: `BlockManager` allocates or extends KV cache blocks for selected sequences.
3. **Model Execution**: `ModelRunner` performs the forward pass and samples next tokens.
4. **State Update**: `LLMEngine` updates sequence states and detects finished generations.

For details, see [Architecture Overview](#1.2).

**Sources:** [nanovllm/engine/llm_engine.py:1-100](), [nanovllm/engine/scheduler.py:1-50](), [nanovllm/engine/model_runner.py:1-50]()

## Core Optimization Techniques

Nano-vLLM implements four major optimizations that enable high-throughput inference:

### 1. Prefix Caching (Automatic KV Cache Reuse)
The `BlockManager` implements content-addressable caching by hashing token sequences (using `xxhash`) and maintaining a `hash_to_block` mapping. When multiple sequences share identical prefixes, they reference the same physical KV cache blocks, reducing memory usage and enabling reuse of previous computation.

### 2. Tensor Parallelism (Multi-GPU Scaling)
The system shards model weights across multiple GPUs. Sharding occurs along the **head dimension** for attention and **hidden dimension** for MLP layers using components like `ColumnParallelLinear` and `RowParallelLinear`. Coordination uses `torch.distributed` with the NCCL backend.

### 3. CUDA Graphs (Kernel Launch Optimization)
For **decode phase** operations, `ModelRunner` captures the computation graph once and replays it repeatedly, eliminating per-iteration kernel launch overhead. This significantly reduces CPU overhead for small batch sizes.

### 4. Torch Compilation (Kernel Fusion)
Selected components use `torch.compile()` to fuse operations, such as `RMSNorm` with residual connections, reducing memory traffic and improving execution speed.

**Sources:** [README.md:17](), [nanovllm/engine/model_runner.py:1-100](), [nanovllm/engine/block_manager.py:1-50]()

## Key Components Overview

| Functionality | Primary Class | Purpose |
|--------------|---------------|---------|
| **User API** | `LLM` | Main interface for text generation [nanovllm/llm.py:4]() |
| **Request Orchestration** | `LLMEngine` | Coordinates tokenization, scheduling, and execution [nanovllm/engine/llm_engine.py:10]() |
| **Batch Scheduling** | `Scheduler` | Manages sequence lifecycle and batching [nanovllm/engine/scheduler.py:12]() |
| **Memory Management** | `BlockManager` | Allocates/frees KV cache blocks and handles prefix caching [nanovllm/engine/block_manager.py:48]() |
| **Model Execution** | `ModelRunner` | Executes model with TP and CUDA graph optimizations [nanovllm/engine/model_runner.py:23]() |
| **Neural Network** | `Qwen3ForCausalLM` | Transformer model implementation [nanovllm/models/qwen3.py:261]() |

For details, see [Architecture Overview](#1.2).

## Performance Characteristics

Nano-vLLM achieves competitive performance with vLLM through careful optimization. Benchmark results on RTX 4070 Laptop (8GB) with Qwen3-0.6B:

| Metric | Nano-vLLM | vLLM | Improvement |
|--------|-----------|------|-------------|
| **Throughput** | 1,434 tokens/s | 1,362 tokens/s | +5.3% |
| **Latency** | 93.41s | 98.37s | -5.0% |

For benchmarking methodology and additional results, see [Performance and Benchmarking](#1.3).

**Sources:** [README.md:46-62]()

---

