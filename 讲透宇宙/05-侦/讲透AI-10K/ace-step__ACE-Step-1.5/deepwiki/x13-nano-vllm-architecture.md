<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · extra page nano-vllm Architecture · fetched 2026-11-19 -->

# nano-vllm Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/codeql-config.yml](.github/codeql-config.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [acestep/__init__.py](acestep/__init__.py)
- [acestep/llm_inference_enforce_eager_test.py](acestep/llm_inference_enforce_eager_test.py)
- [acestep/third_parts/nano-vllm/nanovllm/config.py](acestep/third_parts/nano-vllm/nanovllm/config.py)
- [acestep/third_parts/nano-vllm/nanovllm/distributed.py](acestep/third_parts/nano-vllm/nanovllm/distributed.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/block_manager.py](acestep/third_parts/nano-vllm/nanovllm/engine/block_manager.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py](acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py](acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/scheduler.py](acestep/third_parts/nano-vllm/nanovllm/engine/scheduler.py)
- [acestep/third_parts/nano-vllm/nanovllm/layers/activation.py](acestep/third_parts/nano-vllm/nanovllm/layers/activation.py)
- [acestep/third_parts/nano-vllm/nanovllm/layers/attention.py](acestep/third_parts/nano-vllm/nanovllm/layers/attention.py)
- [acestep/third_parts/nano-vllm/nanovllm/layers/embed_head.py](acestep/third_parts/nano-vllm/nanovllm/layers/embed_head.py)
- [acestep/third_parts/nano-vllm/nanovllm/layers/layernorm.py](acestep/third_parts/nano-vllm/nanovllm/layers/layernorm.py)
- [acestep/third_parts/nano-vllm/nanovllm/layers/linear.py](acestep/third_parts/nano-vllm/nanovllm/layers/linear.py)
- [acestep/third_parts/nano-vllm/nanovllm/layers/rotary_embedding.py](acestep/third_parts/nano-vllm/nanovllm/layers/rotary_embedding.py)
- [acestep/third_parts/nano-vllm/nanovllm/layers/sampler.py](acestep/third_parts/nano-vllm/nanovllm/layers/sampler.py)
- [acestep/third_parts/nano-vllm/nanovllm/models/qwen3.py](acestep/third_parts/nano-vllm/nanovllm/models/qwen3.py)
- [acestep/third_parts/nano-vllm/nanovllm/utils/compat.py](acestep/third_parts/nano-vllm/nanovllm/utils/compat.py)
- [acestep/third_parts/nano-vllm/nanovllm/utils/compat_test.py](acestep/third_parts/nano-vllm/nanovllm/utils/compat_test.py)
- [acestep/third_parts/nano-vllm/nanovllm/utils/context.py](acestep/third_parts/nano-vllm/nanovllm/utils/context.py)
- [acestep/third_parts/nano-vllm/nanovllm/utils/loader.py](acestep/third_parts/nano-vllm/nanovllm/utils/loader.py)
- [acestep/third_parts/nano-vllm/pyproject.toml](acestep/third_parts/nano-vllm/pyproject.toml)
- [close_api_server.sh](close_api_server.sh)
- [pyproject.toml](pyproject.toml)
- [requirements-rocm-linux.txt](requirements-rocm-linux.txt)
- [requirements-rocm.txt](requirements-rocm.txt)
- [requirements-xpu.txt](requirements-xpu.txt)
- [requirements.txt](requirements.txt)
- [run_api_server.sh](run_api_server.sh)
- [start_gradio_ui_rocm.bat](start_gradio_ui_rocm.bat)

</details>



This page provides a technical deep dive into the nano-vllm inference backend architecture, covering its core components, memory management strategies, and integration with ACE-Step's LM inference system. nano-vllm is a lightweight vLLM implementation built from scratch that provides optimized language model inference on CUDA GPUs.

For backend selection logic and compatibility checks, see [Backend Selection & Configuration](#3.5.2). For the broader LM inference system that uses nano-vllm, see [LLMHandler - Language Model](#3.3).

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:1-745](), [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:1-150]()

## Overview

nano-vllm is an optional inference backend for the 5Hz Language Model (LM) that provides significant performance improvements over the PyTorch baseline through:

- **Paged KV Cache**: Efficient memory management using block-based key-value caching.
- **CUDA Graph Capture**: Eliminates kernel launch overhead during autoregressive decode.
- **Flash Attention 2**: Hardware-optimized attention kernels for Ampere+ GPUs.
- **Distributed Inference**: Tensor parallelism support for multi-GPU setups using Gloo (Windows) or NCCL (Linux).

nano-vllm is automatically selected when a CUDA device is available, Flash Attention 2 is installed (requires compute capability ≥ 8.0), and sufficient free VRAM is detected. When these conditions are not met, the system falls back to the PyTorch backend.

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:124-140](), [acestep/third_parts/nano-vllm/nanovllm/utils/compat.py:24-70](), [pyproject.toml:53-54]()

## System Architecture

```mermaid
graph TB
    subgraph "Engine Layer"
        LLMEngine["LLMEngine"]
        Scheduler["Scheduler"]
        BlockManager["BlockManager"]
    end
    
    subgraph "Execution Layer"
        ModelRunner["ModelRunner (Rank 0)"]
        WorkerProcess["Worker Process (Rank N)"]
        ModelRunnerN["ModelRunner (Rank N)"]
    end
    
    subgraph "Model & Layers"
        Qwen3["Qwen3ForCausalLM"]
        Attention["PagedAttention / FlashAttention"]
        Sampler["Sampler"]
    end
    
    subgraph "Memory & Buffers"
        KVCache["KV Cache (Paged)"]
        CUDAGraphs["CUDA Graph Pool"]
        SharedMem["Shared Memory IPC"]
    end
    
    LLMEngine --> Scheduler
    Scheduler --> BlockManager
    LLMEngine --> ModelRunner
    LLMEngine -- "spawn" --> WorkerProcess
    WorkerProcess --> ModelRunnerN
    
    ModelRunner --> Qwen3
    ModelRunner --> Sampler
    ModelRunner --> CUDAGraphs
    
    Qwen3 --> Attention
    Attention --> KVCache
    
    ModelRunner -- "IPC" --> SharedMem
    SharedMem -- "IPC" --> ModelRunnerN
```

**nano-vllm Core Architecture and Process Model**

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:16-49](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:109-180]()

## Core Components

### LLMEngine

The `LLMEngine` is the primary entry point for the nano-vllm backend. It manages the lifecycle of the scheduler and model runners.

**Key Features:**
- **Thread Safety**: Implements a `_generate_lock` to prevent concurrent corruption of scheduler state and CUDA graph buffers during API or Gradio serving [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:24-32]().
- **Process Management**: Spawns worker processes for tensor parallelism using the `spawn` context [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:33-39]().
- **State Recovery**: Includes a `reset()` method to deallocate blocks and clear prefix caches if an exception occurs during generation [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:97-116]().

### ModelRunner

`ModelRunner` orchestrates the actual GPU execution. Each rank (GPU) in a distributed setup runs its own instance.

| Feature | Implementation Detail |
| :--- | :--- |
| **Precision** | Automatically detects `bfloat16` support based on GPU compute capability (>= 8.0); falls back to `float16` [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:134-168](). |
| **Graph Capture** | Captures scalar outputs via `torch._dynamo.config.capture_scalar_outputs` to avoid graph breaks [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:112-113](). |
| **Distributed** | Uses `gloo` backend on Windows and `nccl` on Linux [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:127-129](). |

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:109-173](), [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:33-40]()

## Memory & KV Cache Management

nano-vllm implements a paged KV cache system to maximize memory efficiency.

### Block-Based Allocation
Memory is divided into fixed-size blocks (defined by `kvcache_block_size`). The `BlockManager` tracks physical block availability and maps them to logical sequences.

### Distributed IPC
For multi-GPU inference, nano-vllm uses a custom Shared Memory (SHM) transport mechanism instead of standard pickle to avoid arbitrary code execution and reduce latency.

```mermaid
graph LR
    subgraph "IPC Mechanism"
        Encoder["_encode_for_shm (JSON)"]
        Decoder["_decode_from_shm (JSON)"]
        SHM["SharedMemory Buffer"]
    end

    Rank0["Rank 0 (Master)"] -- "method_name, *args" --> Encoder
    Encoder --> SHM
    SHM --> Decoder
    Decoder -- "Reconstructed Sequence" --> RankN["Rank N (Worker)"]
```

**Shared Memory IPC Flow**

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:29-81](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:124-130]()

## Execution Optimization

### CUDA Graph Capture
To eliminate CPU-side overhead during the decode phase, nano-vllm captures the model execution into CUDA Graphs. 
- It captures graphs for various batch sizes.
- It uses pre-allocated buffers to feed data into the captured graphs without re-allocating tensors.

### Conditional Generation (CFG)
The engine supports Classifier-Free Guidance (CFG) by pairing conditional and unconditional sequences.
- If `cfg_scale > 1.0`, the `LLMEngine` creates a `paired_seq` link between the prompt and the unconditional prompt [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:59-79]().
- The scheduler ensures both sequences are processed together to compute the guided logits.

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:56-82](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:112-113]()

## Platform Compatibility

The architecture includes a compatibility layer to handle environment-specific limitations.

| Platform | Optimization Strategy |
| :--- | :--- |
| **Windows (NVIDIA)** | Uses `triton-windows` for kernel fusion and `gloo` for distributed [acestep/third_parts/nano-vllm/pyproject.toml:16](). |
| **Linux (NVIDIA)** | Uses `nccl` for distributed and standard `triton` [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:128](). |
| **AMD ROCm** | Bypasses `nano-vllm` optimizations by forcing the PyTorch (`pt`) backend [start_gradio_ui_rocm.bat:14](). |
| **macOS (Apple)** | Uses `MLX` instead of `nano-vllm` [pyproject.toml:45-46](). |

### `maybe_compile` Decorator
The system uses a `maybe_compile` utility that only applies `torch.compile` if the Triton backend is available, ensuring the code remains runnable even without kernel-fusion speedups [acestep/third_parts/nano-vllm/nanovllm/utils/compat.py:24-70]().

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/utils/compat.py:1-70](), [start_gradio_ui_rocm.bat:14](), [pyproject.toml:53-54]()

## Data Flow: Request to Token

```mermaid
sequenceDiagram
    participant API as LLMHandler
    participant Engine as LLMEngine
    participant Sched as Scheduler
    participant Runner as ModelRunner
    
    API->>Engine: generate(prompts, sampling_params)
    Note over Engine: Acquire _generate_lock
    Engine->>Sched: add_request(prompt)
    loop until finished
        Engine->>Sched: schedule()
        Sched-->>Engine: batch_sequences, is_prefill
        Engine->>Runner: call("run", seqs, is_prefill)
        Runner->>Runner: execute (Graph or Eager)
        Runner-->>Engine: token_ids
        Engine->>Sched: postprocess(token_ids)
    end
    Note over Engine: Release _generate_lock
    Engine-->>API: list[str] (generated text)
```

**Inference Loop and Thread Synchronization**

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:84-92](), [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:118-130]()

---

