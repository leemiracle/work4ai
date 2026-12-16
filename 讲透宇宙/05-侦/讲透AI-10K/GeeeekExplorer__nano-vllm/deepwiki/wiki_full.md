# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [example.py](example.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides a technical guide for installation and basic usage of **nano-vllm**, a lightweight vLLM implementation built from scratch [README.md:9-11](). It covers the environment setup, the core `LLM` class interface, and the data flow for generating text with sampling parameters. The library is designed for fast offline inference with a readable codebase of approximately 1,200 lines of Python [README.md:15-16]().

## Installation

Nano-vllm requires Python 3.10 to 3.12 [pyproject.toml:13](). It depends on several high-performance libraries including `torch`, `triton`, and `flash-attn` to support its optimization suite [pyproject.toml:14-20]().

### 1. Install via Pip
You can install the package directly from the GitHub repository:
```bash
pip install git+https://github.com/GeeeekExplorer/nano-vllm.git
```
[README.md:21-23]()

### 2. Download Model Weights
The engine is designed to work with Hugging Face formatted weights, specifically optimized for the Qwen3 architecture [README.md:29-32]().
```bash
huggingface-cli download --resume-download Qwen/Qwen3-0.6B \
  --local-dir ~/huggingface/Qwen3-0.6B/ \
  --local-dir-use-symlinks False
```
[README.md:27-32]()

## Basic Usage of the LLM Class

The `LLM` class serves as the primary entry point for users. It encapsulates the `LLMEngine`, `Tokenizer`, and resource management [README.md:36-39]().

### Initialization Parameters
When instantiating `LLM`, several key parameters control the execution environment [example.py:9]():
*   **`model_path`**: The local directory containing `config.json` and `safetensors` files [example.py:7-9]().
*   **`enforce_eager`**: If `True`, disables CUDA graph capture, which is useful for debugging but slower [README.md:39]().
*   **`tensor_parallel_size`**: Defines the number of GPUs to shard the model across using Tensor Parallelism [README.md:39]().

### Text Generation Data Flow
The following diagram bridges the high-level user API to the internal code entities.

**API to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["User Prompt String"]
        PARAMS["Generation Settings"]
    end

    subgraph "Code Entity Space (nanovllm)"
        LLM_OBJ["LLM Class"]
        SAMP_OBJ["SamplingParams Class"]
        GEN_METH["LLM.generate()"]
        TOK["AutoTokenizer"]
    end

    PROMPT --> TOK
    TOK -->|chat_template| LLM_OBJ
    PARAMS --> SAMP_OBJ
    SAMP_OBJ --> GEN_METH
    LLM_OBJ --> GEN_METH
    GEN_METH -->|Dict| OUT["output['text']"]
```
Sources: [example.py:8-24](), [README.md:36-43]()

## Simple Generation Example

The typical workflow involves preparing prompts with a chat template and passing them to the `LLM.generate` method [example.py:12-24]().

### Implementation Example
```python
import os
from nanovllm import LLM, SamplingParams
from transformers import AutoTokenizer

# 1. Initialize the model
path = os.path.expanduser("~/huggingface/Qwen3-0.6B/")
llm = LLM(path, enforce_eager=True, tensor_parallel_size=1)

# 2. Set sampling parameters
sampling_params = SamplingParams(temperature=0.6, max_tokens=256)

# 3. Prepare formatted prompts using AutoTokenizer
tokenizer = AutoTokenizer.from_pretrained(path)
prompts = ["introduce yourself"]
formatted_prompts = [
    tokenizer.apply_chat_template(
        [{"role": "user", "content": p}],
        tokenize=False,
        add_generation_prompt=True,
    )
    for p in prompts
]

# 4. Generate
outputs = llm.generate(formatted_prompts, sampling_params)
print(outputs[0]["text"])
```
Sources: [example.py:1-29](), [README.md:36-44]()

## Technical Data Flow

The generation process involves a transition from the high-level `LLM` wrapper down to the distributed execution engine.

**Internal Component Interaction**
```mermaid
sequenceDiagram
    participant U as User Script
    participant L as LLM (nanovllm)
    participant E as LLMEngine
    participant S as Scheduler
    participant R as ModelRunner

    U->>L: generate(prompts, sampling_params)
    L->>E: add_request(prompt, sampling_params)
    loop until all sequences finished
        E->>S: schedule()
        S->>R: execute_model(scheduled_batch)
        R-->>E: return new_tokens
        E->>E: check_finished_requests()
    end
    E-->>L: return List[Dict]
    L-->>U: return outputs
```
Sources: [README.md:15-17](), [example.py:24]()

## Key Sampling Parameters

The `SamplingParams` class allows fine-tuning the output generation. It is passed directly to the `LLM.generate` method [example.py:11, 24]():

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `temperature` | `1.0` | Controls randomness; lower is more deterministic [README.md:40](). |
| `max_tokens` | `16` | The maximum number of tokens to generate per request [README.md:40](). |
| `top_p` | `1.0` | Nucleus sampling threshold. |
| `top_k` | `-1` | Limits vocabulary to top K most likely tokens. |

Sources: [example.py:11](), [README.md:40-42]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/engine/block_manager.py](nanovllm/engine/block_manager.py)
- [nanovllm/engine/llm_engine.py](nanovllm/engine/llm_engine.py)
- [nanovllm/engine/model_runner.py](nanovllm/engine/model_runner.py)
- [nanovllm/engine/scheduler.py](nanovllm/engine/scheduler.py)

</details>



This document provides a high-level overview of nano-vllm's system architecture, explaining how the core components interact to process inference requests. It describes the layered organization of the system and the flow of data through the inference pipeline.

## System Organization

Nano-vllm is organized into four logical layers that separate concerns and enable modular development:

| Layer | Primary Components | Responsibility |
|-------|-------------------|----------------|
| **User Interface** | `LLM`, `SamplingParams` | API entrypoint and configuration |
| **Inference Engine** | `LLMEngine`, `Scheduler`, `AutoTokenizer` | Request orchestration, batching, tokenization |
| **Model Execution** | `ModelRunner`, `Qwen3ForCausalLM`, `Sampler` | Distributed model execution and token generation |
| **Memory Management** | `BlockManager`, `Sequence` | KV cache allocation and lifecycle tracking |

### Component Interaction Diagram

This diagram maps high-level system responsibilities to specific code entities within the `nanovllm` namespace.

```mermaid
graph TB
    subgraph UserLayer["User Interface Layer"]
        LLM["LLM<br/>(nanovllm/llm.py)"]
        SP["SamplingParams<br/>(nanovllm/sampling_params.py)"]
    end
    
    subgraph EngineLayer["Inference Engine Core"]
        Engine["LLMEngine<br/>(nanovllm/engine/llm_engine.py)"]
        Scheduler["Scheduler<br/>(nanovllm/engine/scheduler.py)"]
        Tokenizer["AutoTokenizer<br/>(transformers)"]
    end
    
    subgraph ExecutionLayer["Model Execution Layer"]
        Runner["ModelRunner<br/>(nanovllm/engine/model_runner.py)"]
        Model["Qwen3ForCausalLM<br/>(nanovllm/models/qwen3.py)"]
        Sampler["Sampler<br/>(nanovllm/layers/sampler.py)"]
    end
    
    subgraph MemoryLayer["Memory Management"]
        BlockMgr["BlockManager<br/>(nanovllm/engine/block_manager.py)"]
        Seq["Sequence<br/>(nanovllm/engine/sequence.py)"]
    end
    
    subgraph Infrastructure["Infrastructure"]
        MP["torch.multiprocessing"]
        NCCL["torch.distributed"]
        SHM["SharedMemory"]
    end
    
    LLM --> Engine
    SP --> Seq
    
    Engine --> Scheduler
    Engine --> Tokenizer
    Engine --> Runner
    
    Scheduler --> BlockMgr
    Scheduler --> Seq
    
    Runner --> Model
    Runner --> Sampler
    Runner --> MP
    Runner --> NCCL
    Runner --> SHM
    
    BlockMgr --> Seq
```

**Sources:** [nanovllm/engine/llm_engine.py:15-35](), [nanovllm/engine/model_runner.py:15-48](), [nanovllm/engine/scheduler.py:8-17]()

## Core Components

### LLMEngine - Request Orchestrator

The `LLMEngine` class serves as the main orchestrator, initializing all subsystems and managing the request lifecycle. It creates worker processes for tensor parallel execution, initializes the `ModelRunner`, tokenizer, and `Scheduler`, and coordinates the generation loop.

**Key responsibilities:**
- Initialize distributed execution environment with `torch.multiprocessing` [nanovllm/engine/llm_engine.py:24-30]()
- Convert prompts to token IDs via `AutoTokenizer` [nanovllm/engine/llm_engine.py:44-46]()
- Coordinate scheduling and execution in the generation loop [nanovllm/engine/llm_engine.py:49-55]()
- Manage engine termination and worker cleanup [nanovllm/engine/llm_engine.py:37-41]()

### ModelRunner - Distributed Execution Engine

The `ModelRunner` handles all aspects of model execution including distributed coordination, memory management, and CUDA graph optimization. Each GPU rank runs its own `ModelRunner` instance.

**Key responsibilities:**
- Initialize NCCL process group for distributed communication [nanovllm/engine/model_runner.py:26]()
- Load model weights and allocate KV cache based on free memory [nanovllm/engine/model_runner.py:31-35](), [nanovllm/engine/model_runner.py:103-121]()
- Prepare inputs for prefill and decode phases [nanovllm/engine/model_runner.py:129-180]()
- Execute model forward passes with optional CUDA graph support [nanovllm/engine/model_runner.py:189-214]()
- Coordinate workers via `SharedMemory` for multi-GPU execution [nanovllm/engine/model_runner.py:61-89]()

### Scheduler - Batch Manager

The `Scheduler` manages the lifecycle of `Sequence` objects, determining which sequences to process in each iteration based on resource constraints and execution phase (prefill vs. decode).

**Key responsibilities:**
- Maintain waiting and running queues [nanovllm/engine/scheduler.py:16-17]()
- Schedule sequences for prefill or decode phases [nanovllm/engine/scheduler.py:25-73]()
- Coordinate with `BlockManager` for resource allocation [nanovllm/engine/scheduler.py:36-45]()
- Handle sequence preemption under resource pressure [nanovllm/engine/scheduler.py:75-79]()
- Update sequence state after token generation [nanovllm/engine/scheduler.py:81-93]()

### BlockManager - Memory Allocator

The `BlockManager` implements a paged KV cache system, allocating and deallocating memory blocks as sequences progress through inference.

**Key responsibilities:**
- Track free and used KV cache blocks [nanovllm/engine/block_manager.py:32-33]()
- Allocate blocks during prefill phase [nanovllm/engine/block_manager.py:75-93]()
- Extend sequences during decode phase via `may_append` [nanovllm/engine/block_manager.py:106-108]()
- Implement reference counting for block sharing [nanovllm/engine/block_manager.py:84-88](), [nanovllm/engine/block_manager.py:97-99]()
- Support content-addressable caching for prefix reuse using `xxhash` [nanovllm/engine/block_manager.py:36-41](), [nanovllm/engine/block_manager.py:110-121]()

**Sources:** [nanovllm/engine/scheduler.py:1-93](), [nanovllm/engine/llm_engine.py:15-90](), [nanovllm/engine/model_runner.py:15-252](), [nanovllm/engine/block_manager.py:26-121]()

## Request Execution Flow

The following diagram illustrates the complete execution flow from a user's generate request to the final output:

```mermaid
sequenceDiagram
    participant User
    participant LLM
    participant LLMEngine
    participant Scheduler
    participant BlockManager
    participant ModelRunner
    participant Model as Qwen3ForCausalLM
    
    User->>LLM: "generate(prompts, sampling_params)"
    LLM->>LLMEngine: "generate(prompts, sampling_params)"
    
    Note over LLMEngine: "Tokenization Phase"
    loop "For each prompt"
        LLMEngine->>LLMEngine: "tokenizer.encode(prompt)"
        LLMEngine->>Scheduler: "add(Sequence(token_ids))"
    end
    
    Note over LLMEngine,ModelRunner: "Iterative Generation Loop"
    loop "Until all sequences finished"
        LLMEngine->>Scheduler: "schedule()"
        
        alt "Prefill Phase"
            Scheduler->>BlockManager: "can_allocate(seq)"
            BlockManager-->>Scheduler: "num_cached_blocks"
            Scheduler->>BlockManager: "allocate(seq, num_cached_blocks)"
            Scheduler-->>LLMEngine: "[prefill_seqs], is_prefill=True"
        else "Decode Phase"
            Scheduler->>BlockManager: "can_append(seq)"
            BlockManager-->>Scheduler: "true/false"
            Scheduler->>BlockManager: "may_append(seq)"
            Scheduler-->>LLMEngine: "[decode_seqs], is_prefill=False"
        end
        
        LLMEngine->>ModelRunner: "call('run', seqs, is_prefill)"
        
        ModelRunner->>ModelRunner: "prepare_prefill() or prepare_decode()"
        ModelRunner->>Model: "forward(input_ids, positions)"
        Model-->>ModelRunner: "hidden_states"
        ModelRunner->>Model: "compute_logits(hidden_states)"
        Model-->>ModelRunner: "logits"
        ModelRunner->>ModelRunner: "sampler(logits, temperatures)"
        ModelRunner-->>LLMEngine: "token_ids"
        
        LLMEngine->>Scheduler: "postprocess(seqs, token_ids)"
        Scheduler->>Scheduler: "seq.append_token(token_id)"
        
        alt "Sequence finished"
            Scheduler->>BlockManager: "deallocate(seq)"
        end
    end
    
    Note over LLMEngine: "Decoding Phase"
    LLMEngine->>LLMEngine: "tokenizer.decode(token_ids)"
    LLMEngine-->>LLM: "outputs (text + token_ids)"
    LLM-->>User: "generated text"
```

**Sources:** [nanovllm/engine/llm_engine.py:43-90](), [nanovllm/engine/scheduler.py:25-93](), [nanovllm/engine/model_runner.py:189-214]()

### Execution Phases

Nano-vllm distinguishes between two execution modes:

| Phase | Description | Input | Output |
|-------|-------------|-------|--------|
| **Prefill** | Processes all prompt tokens to populate KV cache | Full prompt token sequence | Hidden states for all positions |
| **Decode** | Generates one token per sequence | Last generated token | Next token logits |

The scheduler prioritizes prefill operations over decode operations [nanovllm/engine/scheduler.py:25-56](), ensuring new requests are processed before continuing generation for existing requests.

## Context Propagation

The system uses a global `Context` object to propagate execution metadata across layers without passing arguments through all function calls.

```mermaid
graph LR
    subgraph "Context Setup"
        Runner["ModelRunner"]
        SetCtx["set_context()"]
        Runner --> SetCtx
    end
    
    subgraph "Context Fields"
        Ctx["Context<br/>(nanovllm/utils/context.py)"]
        
        Prefill["is_prefill: bool"]
        CuSeqQ["cu_seqlens_q: Tensor"]
        CuSeqK["cu_seqlens_k: Tensor"]
        MaxQ["max_seqlen_q: int"]
        MaxK["max_seqlen_k: int"]
        Slot["slot_mapping: Tensor"]
        CtxLen["context_lens: Tensor"]
        BlockTab["block_tables: Tensor"]
        
        Ctx --> Prefill
        Ctx --> CuSeqQ
        Ctx --> CuSeqK
        Ctx --> MaxQ
        Ctx --> MaxK
        Ctx --> Slot
        Ctx --> CtxLen
        Ctx --> BlockTab
    end
    
    subgraph "Context Consumers"
        Attn["Attention Layers"]
        KVCache["KV Cache Ops"]
        GetCtx["get_context()"]
        
        GetCtx --> Attn
        GetCtx --> KVCache
    end
    
    SetCtx --> Ctx
    Ctx --> GetCtx
    
    subgraph "Context Cleanup"
        Reset["reset_context()"]
        Runner2["ModelRunner"]
        Runner2 --> Reset
    end
```

The `Context` utility is accessed via:
- `set_context()` - Called by `ModelRunner` before execution [nanovllm/engine/model_runner.py:11](), [nanovllm/engine/model_runner.py:161-179]()
- `get_context()` - Called by model layers during forward pass [nanovllm/engine/model_runner.py:195]()
- `reset_context()` - Called after execution completes [nanovllm/engine/model_runner.py:213-242]()

**Sources:** [nanovllm/utils/context.py:1-28](), [nanovllm/engine/model_runner.py:129-214]()

## Distributed Execution Architecture

For tensor parallel execution (when `tensor_parallel_size > 1`), the system employs a main-worker architecture:

```mermaid
graph TB
    subgraph Rank0["Rank 0 (Main Process)"]
        Engine0["LLMEngine"]
        Runner0["ModelRunner"]
        Sched0["Scheduler"]
        Engine0 --> Runner0
        Engine0 --> Sched0
    end
    
    subgraph Rank1["Rank 1 (Worker)"]
        Runner1["ModelRunner<br/>loop()"]
    end
    
    subgraph RankN["Rank N-1 (Worker)"]
        RunnerN["ModelRunner<br/>loop()"]
    end
    
    subgraph CommMech["Communication"]
        SHM["SharedMemory<br/>'nanovllm'"]
        Events["Event objects"]
        NCCL["torch.distributed"]
    end
    
    Runner0 -->|"write_shm() + event.set()"| SHM
    SHM -->|"read_shm() + event.wait()"| Runner1
    SHM -->|"read_shm() + event.wait()"| RunnerN
    
    Runner0 -.->|"NCCL operations"| NCCL
    Runner1 -.->|"NCCL operations"| NCCL
    RunnerN -.->|"NCCL operations"| NCCL
```

**Key implementation details:**

1. **Process spawning**: Worker processes are created in [nanovllm/engine/llm_engine.py:25-29]() using `torch.multiprocessing` spawn context.
2. **SharedMemory communication**: Rank 0 writes method calls as pickled data [nanovllm/engine/model_runner.py:76-83](), workers read and execute [nanovllm/engine/model_runner.py:68-74]().
3. **Worker loop**: Workers continuously wait for commands [nanovllm/engine/model_runner.py:61-66]() until receiving an "exit" signal.
4. **Rank-specific behavior**: Only Rank 0 performs token sampling [nanovllm/engine/model_runner.py:210-212](), workers purely execute model forward passes.

**Sources:** [nanovllm/engine/llm_engine.py:17-41](), [nanovllm/engine/model_runner.py:17-89]()

## Memory Management System

The KV cache uses a paged architecture where each `Sequence` maintains a `block_table` mapping logical token positions to physical cache blocks:

| Component | Size | Description |
|-----------|------|-------------|
| Block | 256 tokens (default) | Physical unit of KV cache [nanovllm/config.py:17]() |
| Block Table | Variable length list | Maps sequence positions to block IDs [nanovllm/engine/sequence.py:34]() |
| KV Cache Tensor | `[2, layers, blocks, block_size, heads, dim]` | Physical GPU memory allocation [nanovllm/engine/model_runner.py:115]() |

The physical KV cache is allocated in [nanovllm/engine/model_runner.py:103-121](), with block count determined by available GPU memory after model loading. Each decoder layer receives views into this tensor [nanovllm/engine/model_runner.py:119-120]().

**Sources:** [nanovllm/engine/model_runner.py:103-121](), [nanovllm/config.py:7-26]()

## Optimization Techniques

The system employs several optimizations to maximize throughput:

| Optimization | When Applied | Implementation |
|-------------|--------------|----------------|
| **CUDA Graphs** | Decode batches | Captured in [nanovllm/engine/model_runner.py:217-251]() |
| **Eager Execution** | Prefill or forced | Used when graph not applicable [nanovllm/engine/model_runner.py:191-192]() |
| **Continuous Batching** | All phases | Scheduler dynamically batches sequences [nanovllm/engine/scheduler.py:25-73]() |
| **Tensor Parallelism** | Multi-GPU | Shards weights across devices [nanovllm/engine/model_runner.py:26,110]() |
| **Prefix Caching** | Prefill | Identifies shared prefixes via hashing [nanovllm/engine/block_manager.py:58-73]() |

CUDA graphs are particularly effective for decode: the system pre-captures computation graphs for different batch sizes [nanovllm/engine/model_runner.py:228-240]() and replays them during execution [nanovllm/engine/model_runner.py:194-206](), eliminating kernel launch overhead.

**Sources:** [nanovllm/engine/model_runner.py:189-251](), [nanovllm/engine/scheduler.py:25-73](), [nanovllm/engine/block_manager.py:58-73]()

---

# Page: Performance and Benchmarking

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [bench.py](bench.py)

</details>



This document covers nano-vllm's performance characteristics, benchmarking methodology, and optimization techniques. It provides guidance on measuring throughput, memory efficiency, and comparing performance against vLLM.

## Benchmarking Methodology

Nano-vllm includes a dedicated benchmarking script `bench.py` that measures inference throughput under realistic workload conditions by simulating concurrent requests with varying sequence lengths.

### Benchmark Configuration

The primary benchmark harness in `bench.py` uses the following default configuration to simulate production-like traffic:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `num_seqs` | 256 | Simulates high concurrent request load [bench.py:10]() |
| `max_input_len` | 1024 tokens | Tests prefill performance and memory pressure [bench.py:11]() |
| `max_ouput_len` | 1024 tokens | Tests decode performance and KV cache growth [bench.py:12]() |
| Model | Qwen3-0.6B | Standard reference model for testing [bench.py:14]() |
| `max_model_len` | 4096 tokens | Context window limit for the engine [bench.py:15]() |

The benchmark generates randomized workloads to ensure the engine handles varying offsets and block allocations:

Title: Benchmark Generation Logic
```mermaid
flowchart TD
    START["Benchmark Start"] --> SETUP["Setup Phase"]
    SETUP --> WARMUP["Warmup Run [bench.py:22]"]
    WARMUP --> GENERATE["Generate Random Workload"]
    GENERATE --> EXECUTE["Execute Batch Inference [bench.py:24]"]
    EXECUTE --> MEASURE["Measure Performance"]
    MEASURE --> REPORT["Report Metrics"]
    
    GENERATE --> PROMPTS["Random Prompt Lengths<br/>(100-1024 tokens) [bench.py:17]"]
    GENERATE --> PARAMS["Random Output Lengths<br/>(100-1024 tokens) [bench.py:18]"]
    
    MEASURE --> TIME["Total Execution Time"]
    MEASURE --> TOKENS["Total Output Tokens"]
    MEASURE --> THROUGHPUT["Tokens/Second Calculation [bench.py:27]"]
    
    SETUP --> CONFIG["LLM(path, enforce_eager=False) [bench.py:15]"]
```

**Sources:** [bench.py:8-32](), [README.md:50-55]()

### Benchmark Execution Flow

The execution flow bridges the high-level `LLM` interface with the internal `LLMEngine` and `ModelRunner` components:

Title: System Execution Flow
```mermaid
sequenceDiagram
    participant Bench as "bench.py"
    participant LLM as "nanovllm.LLM"
    participant Engine as "nanovllm.LLMEngine"
    participant Runner as "nanovllm.ModelRunner"
    
    Bench->>LLM: "generate(prompt_token_ids, sampling_params) [bench.py:24]"
    LLM->>Engine: "add_request()"
    
    loop "while has_unfinished_requests"
        Engine->>Engine: "step()"
        Engine->>Runner: "execute_model(seq_group_metadata_list)"
        Note over Runner: Prefill or Decode kernels
        Runner-->>Engine: "sampler_output"
    end
    
    Engine-->>LLM: "List[RequestOutput]"
    LLM-->>Bench: "outputs"
    
    Note over Bench: "throughput = total_tokens / t [bench.py:27]"
```

**Sources:** [bench.py:24-28](), [README.md:38-43]()

## Performance Results

Nano-vllm is designed to achieve parity with vLLM's inference speeds. Based on internal testing with the Qwen3-0.6B model on an RTX 4070 Laptop (8GB), nano-vllm demonstrates competitive throughput, even slightly exceeding vLLM in specific randomized batch scenarios.

| Inference Engine | Output Tokens | Time (s) | Throughput (tokens/s) |
|----------------|-------------|----------|-----------------------|
| vLLM           | 133,966     | 98.37    | 1361.84               |
| **Nano-vLLM**  | 133,966     | 93.41    | **1434.13**           |

**Sources:** [README.md:57-61]()

## Optimization Suite

Nano-vllm implements several critical optimizations to achieve high throughput and low latency.

### 1. Prefix Caching and Paged KV Cache
The system utilizes a paged KV cache system to manage memory efficiently. By implementing content-addressable caching (prefix caching), the engine can identify identical prompt prefixes and reuse existing blocks, significantly reducing redundant computation during the prefill phase [README.md:17]().

### 2. CUDA Graph Optimization
When `enforce_eager=False` is passed to the `LLM` constructor [bench.py:15](), the system utilizes CUDA graphs. This optimization captures the GPU kernel launch sequence for the decode phase, eliminating the CPU-side overhead of launching multiple small kernels during autoregressive generation [README.md:17]().

### 3. Torch Compilation
Nano-vllm leverages `torch.compile` to optimize the model's computational graph. This enables operator fusion (e.g., merging RMSNorm and residual additions) and generates optimized kernels for specific hardware targets [README.md:17]().

### 4. Tensor Parallelism
To handle larger models or increase throughput, nano-vllm supports Tensor Parallelism (TP). By setting `tensor_parallel_size` [README.md:39](), weights are sharded across multiple GPUs using specialized linear layers (`ColumnParallelLinear`, `RowParallelLinear`), allowing for distributed execution and increased aggregate memory bandwidth.

Title: Optimization Architecture
```mermaid
graph TD
    subgraph "Optimization Layer"
        TP["Tensor Parallelism<br/>(sharded weights) [README.md:17]"]
        CG["CUDA Graphs<br/>(decode replay) [bench.py:15]"]
        TC["Torch Compile<br/>(operator fusion) [README.md:17]"]
    end
    
    subgraph "Memory Layer"
        PC["Prefix Caching<br/>(hash-based reuse) [README.md:17]"]
        PA["Paged Attention<br/>(non-contiguous KV)"]
    end

    TP --> Performance
    CG --> Performance
    TC --> Performance
    PC --> Efficiency
    PA --> Efficiency
    
    Performance["High Throughput [README.md:15]"]
    Efficiency["Low VRAM Usage"]
```

**Sources:** [README.md:13-17](), [bench.py:15]()

## Benchmarking Against vLLM

To compare nano-vllm directly against vLLM, `bench.py` provides a structure that can be easily toggled.

### Compatibility Adjustments
The `prompt_token_ids` format in nano-vllm is a simple list of lists, whereas vLLM often expects a dictionary format. `bench.py` includes the necessary conversion logic for vLLM testing:

```python
# From bench.py:19-20
# prompt_token_ids = [dict(prompt_token_ids=p) for p in prompt_token_ids]
```

### Performance Best Practices
For accurate benchmarking:
1. **Disable TQDM**: Use `use_tqdm=False` in `llm.generate` to avoid terminal I/O bottlenecks during high-throughput measurements [bench.py:24]().
2. **Warmup**: Always run a single generation before starting the timer to ensure kernels are compiled and CUDA graphs are captured [bench.py:22]().
3. **Eager vs. Graph**: Set `enforce_eager=False` to enable the full optimization suite, including CUDA graphs [bench.py:15]().

**Sources:** [bench.py:1-33](), [README.md:36-44]()

---

# Page: Core Engine Components

# Core Engine Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/engine/block_manager.py](nanovllm/engine/block_manager.py)
- [nanovllm/engine/llm_engine.py](nanovllm/engine/llm_engine.py)
- [nanovllm/engine/model_runner.py](nanovllm/engine/model_runner.py)
- [nanovllm/engine/scheduler.py](nanovllm/engine/scheduler.py)

</details>



## Purpose and Scope

This page provides an overview of the four primary engine components that orchestrate LLM inference in nano-vLLM: `LLMEngine`, `ModelRunner`, `Scheduler`, and `BlockManager`. These components form the core execution pipeline, coordinating request lifecycle management, distributed model execution, memory allocation, and token generation.

For detailed information about each component, see:
- **LLMEngine orchestration**: [LLMEngine - Main Orchestrator](#2.1)
- **Distributed execution**: [ModelRunner - Distributed Execution Engine](#2.2)
- **Request scheduling**: [Scheduler - Request Management](#2.3)
- **Memory management**: [BlockManager - Memory Management](#2.4)

For information about the neural network architecture, see [Model Architecture](#3). For configuration, see [Configuration System](#4.1).

---

## Component Architecture

The four core engine components operate in a hierarchical orchestration pattern:

**Component Hierarchy**
```mermaid
graph TB
    subgraph "Control Plane - Rank 0 Only"
        LLMEngine["LLMEngine"]
        Scheduler["Scheduler"]
        BlockManager["BlockManager"]
        Tokenizer["AutoTokenizer"]
    end
    
    subgraph "Execution Plane - All Ranks"
        ModelRunner0["ModelRunner (Rank 0)"]
        ModelRunner1["ModelRunner (Rank 1)"]
        ModelRunnerN["ModelRunner (Rank N-1)"]
    end
    
    subgraph "Model Layer - All Ranks"
        Model0["Qwen3ForCausalLM (Rank 0)"]
        Model1["Qwen3ForCausalLM (Rank 1)"]
        ModelN["Qwen3ForCausalLM (Rank N-1)"]
        Sampler0["Sampler (Rank 0 only)"]
    end
    
    LLMEngine --> Tokenizer
    LLMEngine --> Scheduler
    LLMEngine --> ModelRunner0
    
    Scheduler --> BlockManager
    
    ModelRunner0 --> Model0
    ModelRunner0 --> Sampler0
    ModelRunner0 -.->|"SharedMemory + Events"| ModelRunner1
    ModelRunner0 -.->|"SharedMemory + Events"| ModelRunnerN
    
    ModelRunner1 --> Model1
    ModelRunnerN --> ModelN
    
    Model0 -.->|"NCCL all_reduce/gather"| Model1
    Model0 -.->|"NCCL all_reduce/gather"| ModelN
```

**Sources**: [nanovllm/engine/llm_engine.py:15-34](), [nanovllm/engine/model_runner.py:15-48]()

---

## Core Component Responsibilities

| Component | Location | Rank Scope | Primary Responsibilities |
|-----------|----------|------------|--------------------------|
| `LLMEngine` | [nanovllm/engine/llm_engine.py:15-16]() | Rank 0 only | Request orchestration, tokenization, generation loop coordination |
| `ModelRunner` | [nanovllm/engine/model_runner.py:15-16]() | All ranks | Model execution, CUDA graph optimization, KV cache management, distributed coordination |
| `Scheduler` | [nanovllm/engine/scheduler.py:8-9]() | Rank 0 only | Batch formation, prefill/decode scheduling, sequence lifecycle management |
| `BlockManager` | [nanovllm/engine/block_manager.py:26-27]() | Rank 0 only | KV cache block allocation/deallocation, prefix caching via content hashing |

**Sources**: [nanovllm/engine/llm_engine.py:15-90](), [nanovllm/engine/model_runner.py:15-60](), [nanovllm/engine/scheduler.py:8-93](), [nanovllm/engine/block_manager.py:26-121]()

---

## Class Structure and Key Methods

**Core Engine Classes**
```mermaid
classDiagram
    class LLMEngine {
        +Config config
        +ModelRunner model_runner
        +Scheduler scheduler
        +AutoTokenizer tokenizer
        +list~Process~ ps
        +list~Event~ events
        +__init__(model, kwargs)
        +add_request(prompt, sampling_params)
        +step() tuple
        +is_finished() bool
        +generate(prompts, sampling_params) list
        +exit()
    }
    
    class ModelRunner {
        +Config config
        +int rank
        +int world_size
        +Qwen3ForCausalLM model
        +Sampler sampler
        +Tensor kv_cache
        +SharedMemory shm
        +dict graphs
        +__init__(config, rank, event)
        +run(seqs, is_prefill) list
        +prepare_prefill(seqs) tuple
        +prepare_decode(seqs) tuple
        +run_model(input_ids, positions, is_prefill) Tensor
        +capture_cudagraph()
        +loop()
        +call(method_name, args)
        +exit()
    }
    
    class Scheduler {
        +Config config
        +BlockManager block_manager
        +deque waiting
        +deque running
        +add(seq)
        +schedule() tuple
        +postprocess(seqs, token_ids)
        +is_finished() bool
    }
    
    class BlockManager {
        +int block_size
        +deque free_block_ids
        +set used_block_ids
        +dict hash_to_block_id
        +can_allocate(seq) int
        +allocate(seq, num_cached_blocks)
        +can_append(seq) bool
        +may_append(seq)
        +deallocate(seq)
        +hash_blocks(seq)
    }
    
    LLMEngine --> ModelRunner : coordinates
    LLMEngine --> Scheduler : manages requests
    Scheduler --> BlockManager : allocates memory
    ModelRunner --> Qwen3ForCausalLM : executes
    ModelRunner --> Sampler : samples tokens
```

**Sources**: [nanovllm/engine/llm_engine.py:15-90](), [nanovllm/engine/model_runner.py:15-60](), [nanovllm/engine/scheduler.py:8-93](), [nanovllm/engine/block_manager.py:26-121]()

---

## System Initialization Flow

The initialization process establishes distributed execution infrastructure before serving requests:

**Initialization Sequence**
```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant LLMEngine
    participant MPContext as "mp.spawn context"
    participant Worker1 as "Worker Process (Rank 1)"
    participant WorkerN as "Worker Process (Rank N-1)"
    participant MR0 as "ModelRunner (Rank 0)"
    participant MR1 as "ModelRunner (Rank 1)"
    participant MRN as "ModelRunner (Rank N-1)"
    
    Main->>LLMEngine: __init__(model, tensor_parallel_size=N)
    
    Note over LLMEngine: Parse config, create Events
    
    loop For ranks 1 to N-1
        LLMEngine->>MPContext: Process(target=ModelRunner, args=(config, rank, event))
        MPContext->>Worker1: spawn process
        Worker1->>MR1: __init__(config, rank=1, event)
        MPContext->>WorkerN: spawn process
        WorkerN->>MRN: __init__(config, rank=N-1, event)
    end
    
    LLMEngine->>MR0: __init__(config, rank=0, events)
    
    par Parallel Initialization - All Ranks
        MR0->>MR0: dist.init_process_group("nccl")
        MR0->>MR0: Load Qwen3ForCausalLM model
        MR0->>MR0: warmup_model()
        MR0->>MR0: allocate_kv_cache()
        MR0->>MR0: capture_cudagraph()
        
        MR1->>MR1: dist.init_process_group("nccl")
        MR1->>MR1: Load Qwen3ForCausalLM model
        MR1->>MR1: warmup_model()
        MR1->>MR1: allocate_kv_cache()
        MR1->>MR1: capture_cudagraph()
        
        MRN->>MRN: dist.init_process_group("nccl")
        MRN->>MRN: Load Qwen3ForCausalLM model
        MRN->>MRN: warmup_model()
        MRN->>MRN: allocate_kv_cache()
        MRN->>MRN: capture_cudagraph()
    end
    
    alt tensor_parallel_size > 1
        MR0->>MR0: SharedMemory.create(name="nanovllm")
        MR0->>MR0: dist.barrier()
        
        MR1->>MR1: dist.barrier()
        MR1->>MR1: SharedMemory.attach(name="nanovllm")
        MR1->>MR1: loop() - Enter worker loop
        
        MRN->>MRN: dist.barrier()
        MRN->>MRN: SharedMemory.attach(name="nanovllm")
        MRN->>MRN: loop() - Enter worker loop
    end
    
    LLMEngine->>LLMEngine: Load AutoTokenizer
    LLMEngine->>LLMEngine: Create Scheduler
    
    LLMEngine-->>Main: Ready for requests
```

Key initialization steps:

1. **Process Spawning** [nanovllm/engine/llm_engine.py:23-30](): `LLMEngine.__init__` spawns `N-1` worker processes using `torch.multiprocessing` with "spawn" context, one for each tensor parallel rank beyond rank 0.

2. **Distributed Setup** [nanovllm/engine/model_runner.py:26-27](): Each `ModelRunner` initializes NCCL process group with `dist.init_process_group("nccl", "tcp://localhost:2333")`, setting up GPU communication channels.

3. **Model Loading** [nanovllm/engine/model_runner.py:31-32](): All ranks load the same `Qwen3ForCausalLM` model structure, with weights automatically sharded across ranks via tensor parallel linear layers.

4. **Memory Allocation** [nanovllm/engine/model_runner.py:103-121](): `allocate_kv_cache()` measures available GPU memory after warmup and allocates KV cache blocks, storing references in each attention layer's `k_cache` and `v_cache` attributes.

5. **CUDA Graph Capture** [nanovllm/engine/model_runner.py:36-37](): If eager mode is disabled, `capture_cudagraph()` records decode execution for predefined batch sizes, enabling fast replay during generation.

6. **Worker Loop Entry** [nanovllm/engine/model_runner.py:61-66](): Worker ranks (>0) enter `loop()`, waiting on shared memory events for method calls from rank 0.

7. **Control Plane Setup** [nanovllm/engine/llm_engine.py:31-34](): Rank 0 initializes `AutoTokenizer` and `Scheduler`, which creates `BlockManager` for KV cache management.

**Sources**: [nanovllm/engine/llm_engine.py:17-34](), [nanovllm/engine/model_runner.py:17-48](), [nanovllm/engine/model_runner.py:103-121]()

---

## Request Processing Pipeline

The generation loop coordinates all components to process requests efficiently:

**Generation Loop Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant LLMEngine
    participant Tokenizer
    participant Scheduler
    participant BlockMgr as "BlockManager"
    participant MR0 as "ModelRunner (Rank 0)"
    participant MR1 as "ModelRunner (Rank 1+)"
    
    User->>LLMEngine: generate(prompts, sampling_params)
    
    loop For each prompt
        LLMEngine->>Tokenizer: encode(prompt)
        Tokenizer-->>LLMEngine: token_ids
        LLMEngine->>Scheduler: add(Sequence(token_ids, sampling_params))
    end
    
    loop Until scheduler.is_finished()
        LLMEngine->>LLMEngine: step()
        
        Note over LLMEngine,BlockMgr: Scheduling Phase (Rank 0 only)
        LLMEngine->>Scheduler: schedule()
        
        alt Has waiting sequences needing prefill
            Scheduler->>BlockMgr: can_allocate(seq)
            BlockMgr-->>Scheduler: num_cached_blocks
            Scheduler->>BlockMgr: allocate(seq, num_cached_blocks)
            Scheduler-->>LLMEngine: prefill_seqs, is_prefill=True
        else Has running sequences in decode
            Scheduler->>BlockMgr: can_append(seq)
            BlockMgr-->>Scheduler: True/False
            Scheduler->>BlockMgr: may_append(seq)
            Scheduler-->>LLMEngine: decode_seqs, is_prefill=False
        end
        
        Note over MR0,MR1: Execution Phase (All ranks)
        LLMEngine->>MR0: model_runner.call("run", seqs, is_prefill)
        
        alt world_size > 1
            MR0->>MR0: write_shm(method_name, args)
            MR0->>MR1: event.set()
            MR1->>MR1: read_shm()
        end
        
        par Parallel Execution
            MR0->>MR0: prepare_prefill/decode()
            MR0->>MR0: set_context(is_prefill, tensors)
            MR0->>MR0: run_model(input_ids, positions, is_prefill)
            
            MR1->>MR1: prepare_prefill/decode()
            MR1->>MR1: set_context(is_prefill, tensors)
            MR1->>MR1: run_model(input_ids, positions, is_prefill)
        end
        
        Note over MR0,MR1: NCCL Communication
        MR0->>MR1: dist.all_reduce (RowParallelLinear)
        MR0->>MR1: dist.gather (LMHead logits)
        
        MR0->>MR0: sampler(logits, temperatures)
        MR0-->>LLMEngine: token_ids
        
        Note over LLMEngine,BlockMgr: Postprocessing Phase (Rank 0)
        LLMEngine->>Scheduler: postprocess(seqs, token_ids)
        Scheduler->>BlockMgr: hash_blocks(seq)
        Scheduler->>Scheduler: seq.append_token(token_id)
        
        alt Sequence finished (EOS or max_tokens)
            Scheduler->>BlockMgr: deallocate(seq)
            LLMEngine->>Tokenizer: decode(completion_token_ids)
            Tokenizer-->>LLMEngine: output_text
            LLMEngine-->>User: output (incremental)
        end
    end
    
    LLMEngine-->>User: All outputs completed
```

**Core Loop Steps**:

1. **Request Addition** [nanovllm/engine/llm_engine.py:43-47](): `add_request()` tokenizes prompts and creates `Sequence` objects, passing them to `Scheduler.add()`.

2. **Scheduling** [nanovllm/engine/llm_engine.py:50](): `Scheduler.schedule()` returns either prefill or decode batches based on resource availability. Prefill sequences utilize `BlockManager.can_allocate()` to check for prefix hits and `BlockManager.allocate()` for physical allocation [nanovllm/engine/scheduler.py:36-45]().

3. **Distributed Execution** [nanovllm/engine/llm_engine.py:52](), [nanovllm/engine/model_runner.py:85-89](): `ModelRunner.call("run", seqs, is_prefill)` broadcasts the method call to all ranks via SharedMemory if `world_size > 1`.

4. **Input Preparation** [nanovllm/engine/model_runner.py:129-162](): `prepare_prefill()` and `prepare_decode()` build the necessary metadata tensors (`slot_mapping`, `block_tables`, `cu_seqlens`) required for PagedAttention kernels.

5. **Model Execution** [nanovllm/engine/model_runner.py:190-206](): `run_model()` produce logits, utilizing the global `Context` for attention metadata.

6. **Token Sampling** [nanovllm/engine/model_runner.py:212](): Rank 0 uses the `Sampler` to select tokens.

7. **Postprocessing** [nanovllm/engine/llm_engine.py:53](): `Scheduler.postprocess()` updates sequence state and calls `BlockManager.hash_blocks(seq)` to enable future prefix caching [nanovllm/engine/scheduler.py:83]().

**Sources**: [nanovllm/engine/llm_engine.py:43-90](), [nanovllm/engine/model_runner.py:85-89](), [nanovllm/engine/scheduler.py:25-93](), [nanovllm/engine/block_manager.py:75-121]()

---

## Inter-Component Communication Mechanisms

The system uses three distinct communication mechanisms:

### 1. Direct Method Calls (Rank 0 Control Plane)

`LLMEngine` directly invokes methods on `Scheduler`, `BlockManager`, and `Tokenizer` since all components run on the same process (rank 0).
- `Scheduler.schedule()`, `Scheduler.postprocess()` [nanovllm/engine/llm_engine.py:50-53]()
- `BlockManager.allocate()`, `BlockManager.deallocate()` [nanovllm/engine/scheduler.py:45, 91]()

### 2. SharedMemory + Events (Rank 0 → Worker Ranks)

**SharedMemory Communication**
```mermaid
flowchart LR
    subgraph Rank0["Rank 0 Process"]
        MR0["ModelRunner"]
        SHM0["SharedMemory.buf"]
        Events0["events[0..N-2]"]
    end
    
    subgraph Rank1["Rank 1 Process"]
        MR1["ModelRunner"]
        SHM1["SharedMemory.buf"]
        Event1["event"]
    end
    
    subgraph RankN["Rank N-1 Process"]
        MRN["ModelRunner"]
        SHMN["SharedMemory.buf"]
        EventN["event"]
    end
    
    MR0 -->|"write_shm()<br/>pickle.dumps([method, args])"| SHM0
    MR0 -->|"event.set()"| Events0
    
    SHM0 -.->|"Shared<br/>name='nanovllm'"| SHM1
    SHM0 -.->|"Shared<br/>name='nanovllm'"| SHMN
    
    Events0 -.->|"IPC signal"| Event1
    Events0 -.->|"IPC signal"| EventN
    
    Event1 -->|"event.wait()<br/>unblocks"| MR1
    MR1 -->|"read_shm()<br/>pickle.loads()"| SHM1
    
    EventN -->|"event.wait()<br/>unblocks"| MRN
    MRN -->|"read_shm()<br/>pickle.loads()"| SHMN
```

Rank 0 coordinates method execution across workers:
- **Write** [nanovllm/engine/model_runner.py:76-83](): Serializes data and triggers events.
- **Read** [nanovllm/engine/model_runner.py:68-74](): Workers wait on events and deserialize the call.

**Sources**: [nanovllm/engine/model_runner.py:61-89]()

### 3. NCCL Collective Operations (Cross-GPU Tensor Communication)

All ranks participate in distributed tensor operations during model execution, such as `all_reduce` in parallel linear layers and `gather` for logits [nanovllm/engine/model_runner.py:26]().

---

## Memory and Execution Context Propagation

The system uses a global `Context` object to propagate execution metadata across components without explicit parameter passing:

**Context Propagation Pattern**
```mermaid
flowchart TD
    PrepPhase["prepare_prefill() or<br/>prepare_decode()"]
    SetCtx["set_context(<br/>is_prefill,<br/>cu_seqlens_q,<br/>cu_seqlens_k,<br/>slot_mapping,<br/>context_lens,<br/>block_tables)"]
    
    GetCtx1["Qwen3Attention:<br/>get_context()"]
    GetCtx2["paged_attn kernel:<br/>get_context()"]
    
    ResetCtx["reset_context()"]
    
    PrepPhase -->|"Build tensors"| SetCtx
    SetCtx -->|"Global storage"| CtxStore["thread_local _context"]
    
    CtxStore --> GetCtx1
    CtxStore --> GetCtx2
    
    GetCtx1 -->|"Read metadata"| Execution["Model Execution"]
    GetCtx2 -->|"Read metadata"| Execution
    
    Execution --> ResetCtx
    ResetCtx -->|"Clear for<br/>next step"| CtxStore
```

**Sources**: [nanovllm/engine/model_runner.py:161-180](), [nanovllm/utils/context.py]()

---

## Component Lifecycle and Cleanup

Proper shutdown ensures resource deallocation across all processes:

1. **atexit Registration** [nanovllm/engine/llm_engine.py:35](): Ensures cleanup on termination.
2. **Exit Signal** [nanovllm/engine/llm_engine.py:38](): Broadcasts "exit" command.
3. **SharedMemory Cleanup** [nanovllm/engine/model_runner.py:50-55](): Closes and unlinks the shared memory segment.
4. **CUDA Resource Release** [nanovllm/engine/model_runner.py:58-59](): Synchronizes and destroys the process group.

**Sources**: [nanovllm/engine/llm_engine.py:35-41](), [nanovllm/engine/model_runner.py:50-66]()

---

## Summary

The core engine components implement a layered architecture: `LLMEngine` provides the API, `ModelRunner` executes the model, `Scheduler` manages batches, and `BlockManager` manages the Paged KV Cache. This separation enables efficient prefix caching, tensor parallelism, and optimized memory utilization.

**Sources**: [nanovllm/engine/llm_engine.py:15-90](), [nanovllm/engine/model_runner.py:15-60](), [nanovllm/engine/scheduler.py:8-93](), [nanovllm/engine/block_manager.py:26-121]()

---

# Page: LLMEngine - Main Orchestrator

# LLMEngine - Main Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/engine/llm_engine.py](nanovllm/engine/llm_engine.py)

</details>



## Purpose and Scope

The `LLMEngine` class serves as the primary orchestrator for the nano-vllm inference system. It provides the main public interface for LLM inference operations and coordinates all major subsystems including distributed model execution, request scheduling, memory management, and tokenization [nanovllm/engine/llm_engine.py:15-35](). This document covers the engine's architecture, initialization process, request handling workflow, and multiprocessing coordination.

For distributed model execution details, see [ModelRunner - Distributed Execution Engine](2.2). For request scheduling mechanics, see [Scheduler - Request Management](2.3). For configuration management, see [Configuration System](4.1).

## Architecture Overview

The `LLMEngine` acts as the central coordinator that integrates multiple subsystems into a cohesive inference pipeline. It manages the lifecycle of inference requests from tokenization through distributed execution to final text generation.

### LLMEngine System Integration

```mermaid
graph TB
    subgraph "LLMEngine Orchestration"
        ENGINE["LLMEngine"]
        CONFIG["Config"]
        TOKENIZER["AutoTokenizer"]
    end
    
    subgraph "Process Management"
        MAINPROC["Main Process (Rank 0)"]
        WORKER1["Worker Process (Rank 1)"]
        WORKERN["Worker Process (Rank N)"]
        EVENTS["Synchronization Events"]
    end
    
    subgraph "Core Subsystems"
        SCHEDULER["Scheduler"]
        MODELRUNNER["ModelRunner (Rank 0)"]
        WORKERRUNNERS["ModelRunner Workers"]
    end
    
    subgraph "Request Processing"
        PROMPT["User Prompts"]
        SEQUENCE["Sequence Objects"]
        OUTPUTS["Generated Text"]
    end
    
    ENGINE --> CONFIG
    ENGINE --> TOKENIZER
    ENGINE --> SCHEDULER
    ENGINE --> MODELRUNNER
    
    ENGINE --> MAINPROC
    MAINPROC --> WORKER1
    MAINPROC --> WORKERN
    MAINPROC --> EVENTS
    
    MODELRUNNER --> WORKERRUNNERS
    WORKERRUNNERS --> WORKER1
    WORKERRUNNERS --> WORKERN
    
    PROMPT --> TOKENIZER
    TOKENIZER --> SEQUENCE
    SEQUENCE --> SCHEDULER
    SCHEDULER --> MODELRUNNER
    MODELRUNNER --> OUTPUTS
```

Sources: [nanovllm/engine/llm_engine.py:15-35]()

## Initialization and Setup Process

The `LLMEngine` initialization involves several critical setup phases that establish the distributed inference environment.

### Initialization Workflow

```mermaid
flowchart TD
    START["LLMEngine.__init__()"]
    
    CONFIGPARSE["Parse Config Fields"]
    CONFIGCREATE["Create Config Object"]
    
    MPSETUP["Setup Multiprocessing Context"]
    SPAWNWORKERS["Spawn Worker Processes"]
    CREATEEVENTS["Create Synchronization Events"]
    
    MAINRUNNER["Create ModelRunner Rank 0"]
    TOKENIZER["Initialize AutoTokenizer"]
    SCHEDULER["Create Scheduler"]
    
    ATEXIT["Register Exit Handler"]
    READY["Engine Ready"]
    
    START --> CONFIGPARSE
    CONFIGPARSE --> CONFIGCREATE
    CONFIGCREATE --> MPSETUP
    
    MPSETUP --> SPAWNWORKERS
    SPAWNWORKERS --> CREATEEVENTS
    CREATEEVENTS --> MAINRUNNER
    
    MAINRUNNER --> TOKENIZER
    TOKENIZER --> SCHEDULER
    SCHEDULER --> ATEXIT
    ATEXIT --> READY
```

The initialization process performs these key operations:

| Phase | Code Location | Description |
|-------|---------------|-------------|
| Config Setup | [nanovllm/engine/llm_engine.py:18-21]() | Extracts configuration parameters and creates `Config` object; sets global `Sequence.block_size` |
| Process Spawning | [nanovllm/engine/llm_engine.py:24-30]() | Spawns worker processes for tensor parallelism using `mp.get_context("spawn")` |
| Main Components | [nanovllm/engine/llm_engine.py:31-34]() | Creates `ModelRunner` (Rank 0), `AutoTokenizer`, and `Scheduler` instances |
| Cleanup Registration | [nanovllm/engine/llm_engine.py:35]() | Registers `atexit` handler for proper resource cleanup |

Sources: [nanovllm/engine/llm_engine.py:17-35]()

## Request Processing Workflow

The `LLMEngine` provides both low-level step-by-step control and high-level batch generation capabilities for processing inference requests.

### Request Lifecycle

```mermaid
sequenceDiagram
    participant USER as "User Code"
    participant ENGINE as "LLMEngine"
    participant TOKENIZER as "AutoTokenizer"
    participant SCHEDULER as "Scheduler"
    participant MODELRUNNER as "ModelRunner"
    
    USER->>ENGINE: add_request(prompt, sampling_params)
    ENGINE->>TOKENIZER: encode(prompt)
    TOKENIZER-->>ENGINE: token_ids
    ENGINE->>ENGINE: create Sequence object
    ENGINE->>SCHEDULER: add(sequence)
    
    USER->>ENGINE: step()
    ENGINE->>SCHEDULER: schedule()
    SCHEDULER-->>ENGINE: (seqs, is_prefill)
    ENGINE->>MODELRUNNER: call("run", seqs, is_prefill)
    MODELRUNNER-->>ENGINE: token_ids
    ENGINE->>SCHEDULER: postprocess(seqs, token_ids)
    ENGINE-->>USER: (outputs, num_tokens)
```

### Core API Methods

The `LLMEngine` exposes several key methods for request management:

| Method | Purpose | Code Location |
|--------|---------|---------------|
| `add_request()` | Tokenizes prompts and adds them to scheduler queue as `Sequence` objects | [nanovllm/engine/llm_engine.py:43-47]() |
| `step()` | Orchestrates one iteration: schedules sequences, executes model, and post-processes results | [nanovllm/engine/llm_engine.py:49-55]() |
| `generate()` | High-level batch generation with `tqdm` progress tracking and throughput reporting | [nanovllm/engine/llm_engine.py:60-90]() |
| `is_finished()` | Checks if the scheduler has no more pending or active sequences | [nanovllm/engine/llm_engine.py:57-58]() |

Sources: [nanovllm/engine/llm_engine.py:43-58](), [nanovllm/engine/llm_engine.py:60-90]()

## Multiprocessing Coordination

The `LLMEngine` manages a multiprocess architecture for tensor parallelism, coordinating between the main process and worker processes.

### Process Architecture

```mermaid
graph TB
    subgraph "Main Process (Rank 0)"
        LLMENGINE["LLMEngine"]
        MAINMODELRUNNER["ModelRunner(config, 0, events)"]
        SCHEDULER["Scheduler"]
        TOKENIZER["AutoTokenizer"]
    end
    
    subgraph "Worker Processes"
        WORKER1["Process 1: ModelRunner(config, 1, event)"]
        WORKER2["Process 2: ModelRunner(config, 2, event)"]
        WORKERN["Process N: ModelRunner(config, N, event)"]
    end
    
    subgraph "Synchronization"
        EVENTS["mp.Event objects"]
        CONTEXT["mp.get_context('spawn')"]
    end
    
    LLMENGINE --> MAINMODELRUNNER
    LLMENGINE --> SCHEDULER
    LLMENGINE --> TOKENIZER
    
    LLMENGINE --> CONTEXT
    CONTEXT --> WORKER1
    CONTEXT --> WORKER2
    CONTEXT --> WORKERN
    
    EVENTS --> MAINMODELRUNNER
    EVENTS --> WORKER1
    EVENTS --> WORKER2
    EVENTS --> WORKERN
    
    MAINMODELRUNNER -.-> WORKER1
    MAINMODELRUNNER -.-> WORKER2
    MAINMODELRUNNER -.-> WORKERN
```

The multiprocessing setup involves:

- **Process Spawning**: Creates `config.tensor_parallel_size - 1` worker processes using the "spawn" context [nanovllm/engine/llm_engine.py:24-29]().
- **Event Coordination**: Each worker process is passed a dedicated `mp.Event` for synchronization [nanovllm/engine/llm_engine.py:26-30]().
- **Rank 0 Authority**: The main process runs the Rank 0 `ModelRunner`, which coordinates with workers [nanovllm/engine/llm_engine.py:31]().
- **Cleanup Handling**: The `exit()` method signals workers to terminate and joins their processes [nanovllm/engine/llm_engine.py:37-41]().

Sources: [nanovllm/engine/llm_engine.py:22-31](), [nanovllm/engine/llm_engine.py:37-41]()

## Performance Monitoring and Batch Generation

The `generate()` method provides comprehensive batch processing with real-time performance monitoring.

### Generation Pipeline Features

| Feature | Implementation | Code Location |
|---------|----------------|---------------|
| Progress Tracking | Uses `tqdm` for visual progress indication | [nanovllm/engine/llm_engine.py:66]() |
| Throughput Metrics | Calculates prefill and decode throughput separately using `perf_counter` | [nanovllm/engine/llm_engine.py:74-83]() |
| Flexible Parameters | Supports per-request or shared `SamplingParams` | [nanovllm/engine/llm_engine.py:67-68]() |
| Result Ordering | Maintains original request order by sorting by `seq_id` | [nanovllm/engine/llm_engine.py:88]() |
| Text Decoding | Converts token IDs back to text using `tokenizer.decode` | [nanovllm/engine/llm_engine.py:89]() |

The generation process distinguishes between:
- **Prefill Phase**: Initial prompt processing (where `num_tokens` is positive) [nanovllm/engine/llm_engine.py:51]().
- **Decode Phase**: Incremental token generation (where `num_tokens` is negative, representing `-len(seqs)`) [nanovllm/engine/llm_engine.py:51]().

Sources: [nanovllm/engine/llm_engine.py:51](), [nanovllm/engine/llm_engine.py:60-90]()

## Resource Management and Cleanup

The `LLMEngine` implements comprehensive resource management to ensure proper cleanup of distributed processes and GPU resources.

### Cleanup Mechanism

```mermaid
flowchart TD
    TRIGGER["Engine Destruction or Program Exit"]
    ATEXIT["atexit.register(self.exit)"]
    MODELCALL["model_runner.call('exit')"]
    DELRUNNER["del self.model_runner"]
    JOINPROCS["Join all worker processes"]
    CLEANUP["Resources Cleaned Up"]
    
    TRIGGER --> ATEXIT
    ATEXIT --> MODELCALL
    MODELCALL --> DELRUNNER
    DELRUNNER --> JOINPROCS
    JOINPROCS --> CLEANUP
```

The cleanup process ensures:
- Worker processes receive exit signals through `self.model_runner.call("exit")` [nanovllm/engine/llm_engine.py:38]().
- The main `ModelRunner` is explicitly deleted [nanovllm/engine/llm_engine.py:39]().
- All worker processes are joined to prevent zombie processes [nanovllm/engine/llm_engine.py:40-41]().
- Automatic cleanup occurs via `atexit` registration [nanovllm/engine/llm_engine.py:35]().

Sources: [nanovllm/engine/llm_engine.py:35-41]()

---

# Page: ModelRunner - Distributed Execution Engine

# ModelRunner - Distributed Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/engine/model_runner.py](nanovllm/engine/model_runner.py)

</details>



## Purpose and Scope

The `ModelRunner` is the distributed execution engine responsible for running the neural network model across multiple GPUs using tensor parallelism. It manages CUDA graph optimization, KV cache allocation, input preparation for prefill and decode phases, and inter-process communication for distributed inference.

This page covers the `ModelRunner` class implementation, its lifecycle, and coordination mechanisms. For the model architecture details, see **3.1 Qwen3 Model Architecture**. For KV cache allocation strategy by the scheduler, see **2.4 BlockManager - Memory Management**. For the context propagation system, see **4.4 Context Management**.

**Sources**: [nanovllm/engine/model_runner.py:15-252]()

---

## Core Responsibilities

The `ModelRunner` serves four primary functions:

| Responsibility | Description |
|---------------|-------------|
| **Distributed Coordination** | Manages tensor parallel execution across multiple GPU ranks using NCCL and SharedMemory. |
| **KV Cache Management** | Allocates and manages physical KV cache tensors shared with attention layers. |
| **Execution Optimization** | Captures and replays CUDA graphs for decode batches to minimize kernel launch overhead. |
| **Input Preparation** | Transforms sequence state into model-ready tensors for prefill and decode phases. |

**Sources**: [nanovllm/engine/model_runner.py:15-252]()

---

## Initialization and Setup

### Process Group Initialization

The `ModelRunner.__init__` method establishes the distributed environment and prepares all execution resources:

**ModelRunner Initialization Flow**
```mermaid
flowchart TD
    Init["ModelRunner.__init__(config, rank, event)"] --> InitDist["dist.init_process_group('nccl')<br/>Set CUDA device to rank"]
    InitDist --> SetDtype["torch.set_default_dtype(hf_config.dtype)<br/>torch.set_default_device('cuda')"]
    SetDtype --> LoadModel["model = Qwen3ForCausalLM(hf_config)<br/>load_model(self.model, config.model)"]
    LoadModel --> CreateSampler["sampler = Sampler()"]
    CreateSampler --> Warmup["warmup_model()"]
    Warmup --> AllocKV["allocate_kv_cache()"]
    AllocKV --> CheckEager{enforce_eager?}
    CheckEager -->|No| CaptureCUDA["capture_cudagraph()"]
    CheckEager -->|Yes| ResetDevice
    CaptureCUDA --> ResetDevice["torch.set_default_device('cpu')"]
    ResetDevice --> CheckTP{world_size > 1?}
    CheckTP -->|Yes, rank==0| CreateSHM["SharedMemory(name='nanovllm',<br/>create=True, size=2^20)"]
    CheckTP -->|Yes, rank>0| AttachSHM["SharedMemory(name='nanovllm')<br/>+ loop()"]
    CheckTP -->|No| Done[Done]
    CreateSHM --> Done
    AttachSHM --> WorkerLoop["Worker enters infinite loop<br/>waiting for commands"]
```

**Key initialization steps**:

1.  **NCCL Setup** ([nanovllm/engine/model_runner.py:26-27]()): Initializes process group on `tcp://localhost:2333` with world size from `config.tensor_parallel_size`.
2.  **Device Configuration** ([nanovllm/engine/model_runner.py:27-30]()): Sets CUDA device to match rank and configures default dtype.
3.  **Model Loading** ([nanovllm/engine/model_runner.py:31-32]()): Instantiates `Qwen3ForCausalLM` and loads weights via `load_model()`.
4.  **Resource Preparation** ([nanovllm/engine/model_runner.py:34-37]()): Performs warmup, allocates KV cache, captures CUDA graphs (unless `enforce_eager=True`).
5.  **Distributed Communication** ([nanovllm/engine/model_runner.py:41-48]()): Rank 0 creates `SharedMemory`, workers attach and enter the command `loop()`.

**Sources**: [nanovllm/engine/model_runner.py:17-48]()

### KV Cache Allocation

The `allocate_kv_cache()` method dynamically calculates available GPU memory and allocates KV cache blocks:

**KV Cache Allocation Strategy**
```mermaid
flowchart LR
    Start["allocate_kv_cache()"] --> Warmup["Run warmup_model() first<br/>to measure peak memory"]
    Warmup --> GetMem["torch.cuda.mem_get_info()<br/>Get free and total memory"]
    GetMem --> CalcPeak["Get peak and current<br/>allocation from memory_stats()"]
    CalcPeak --> CalcBlocks["num_kvcache_blocks =<br/>(total * gpu_memory_utilization<br/>- used - peak + current)<br/>÷ block_bytes"]
    CalcBlocks --> AllocTensor["kv_cache = torch.empty(<br/>2, num_layers, num_blocks,<br/>block_size, num_kv_heads, head_dim)"]
    AllocTensor --> AssignLayers["For each attention layer:<br/>module.k_cache = kv_cache[0, layer_id]<br/>module.v_cache = kv_cache[1, layer_id]"]
```

**Allocation formula** ([nanovllm/engine/model_runner.py:112-113]()):

```
num_kvcache_blocks = int(total * gpu_memory_utilization - used - peak + current) // block_bytes

where block_bytes = 2 * num_hidden_layers * block_size * num_kv_heads * head_dim * dtype_size
```

The factor of 2 accounts for both key and value caches. KV heads are sharded across tensor parallel ranks ([nanovllm/engine/model_runner.py:110]()).

**Sources**: [nanovllm/engine/model_runner.py:103-121]()

### CUDA Graph Capture

For decode batches ≤512 sequences, CUDA graphs eliminate kernel launch overhead by pre-recording the execution trace:

**CUDA Graph Capture Process**
```mermaid
flowchart TD
    Start["capture_cudagraph()"] --> AllocVars["Allocate max-sized tensors:<br/>input_ids[max_bs]<br/>positions[max_bs]<br/>slot_mapping[max_bs]<br/>context_lens[max_bs]<br/>block_tables[max_bs, max_num_blocks]<br/>outputs[max_bs, hidden_size]"]
    AllocVars --> DefineBS["graph_bs = [1, 2, 4, 8, 16, 32, ..., max_bs]"]
    DefineBS --> LoopBS{For each bs<br/>in reverse}
    LoopBS --> CreateGraph["graph = torch.cuda.CUDAGraph()"]
    CreateGraph --> SetCtx["set_context(False, slot_mapping[:bs],<br/>context_lens[:bs], block_tables[:bs])"]
    SetCtx --> Warmup["outputs[:bs] = model(input_ids[:bs], positions[:bs])<br/>Run once for warmup"]
    Warmup --> Capture["with torch.cuda.graph(graph, pool):<br/>    outputs[:bs] = model(input_ids[:bs], positions[:bs])"]
    Capture --> SaveGraph["graphs[bs] = graph"]
    SaveGraph --> NextBS{More batch sizes?}
    NextBS -->|Yes| LoopBS
    NextBS -->|No| SaveVars["graph_vars = dict(<br/>input_ids, positions,<br/>slot_mapping, context_lens,<br/>block_tables, outputs)"]
```

The captured graphs share a memory pool ([nanovllm/engine/model_runner.py:238-239]()) to minimize memory overhead. During inference, the smallest graph with `bs >= actual_batch_size` is replayed ([nanovllm/engine/model_runner.py:196]()).

**Sources**: [nanovllm/engine/model_runner.py:216-251]()

---

## Distributed Execution Architecture

### Main-Worker Pattern

The distributed architecture uses a coordinator-worker model where Rank 0 orchestrates execution and workers execute model shards:

**Distributed Coordination Architecture**
```mermaid
graph TB
    subgraph Rank0["Rank 0 (Main Process)"]
        Engine["LLMEngine<br/>Schedules sequences"]
        MR0["ModelRunner<br/>rank=0"]
        SHMWrite["write_shm(method_name, *args)<br/>Pickle and write to SharedMemory"]
        Sampler0["Sampler<br/>Performs token selection"]
    end
    
    subgraph Rank1["Rank 1 (Worker)"]
        MR1["ModelRunner<br/>rank=1"]
        Loop1["loop()<br/>while True:<br/>    method_name, args = read_shm()<br/>    call(method_name, *args)"]
    end
    
    subgraph RankN["Rank N-1 (Worker)"]
        MRN["ModelRunner<br/>rank=N-1"]
        LoopN["loop()<br/>Similar to Rank 1"]
    end
    
    subgraph Communication["Communication Layer"]
        SHM["SharedMemory<br/>name='nanovllm'<br/>size=1MB"]
        Events["Event objects<br/>One per worker rank"]
        NCCL["NCCL via torch.distributed<br/>all_reduce, gather, barrier"]
    end
    
    Engine --> MR0
    MR0 --> SHMWrite
    SHMWrite -->|"Serialize (method, args)"| SHM
    SHM -->|"event.set()"| Events
    Events -->|"event.wait()"| Loop1
    Events -->|"event.wait()"| LoopN
    Loop1 --> MR1
    LoopN --> MRN
    
    MR0 <---|"Tensor operations"---> NCCL
    MR1 <---|"Tensor operations"---> NCCL
    MRN <---|"Tensor operations"---> NCCL
    
    MR0 --> Sampler0
```

**Key components**:

- **Rank 0 Role** ([nanovllm/engine/model_runner.py:42-44]()): Creates `SharedMemory`, executes scheduler logic, performs sampling.
- **Worker Role** ([nanovllm/engine/model_runner.py:45-48]()): Attaches to `SharedMemory`, enters `loop()` to wait for commands.
- **Command Execution** ([nanovllm/engine/model_runner.py:61-66]()): Workers continuously read method calls via `read_shm()` and execute via `call()`.

**Sources**: [nanovllm/engine/model_runner.py:41-89]()

### SharedMemory Communication Protocol

The `write_shm()` and `read_shm()` methods implement a simple IPC protocol:

```mermaid
sequenceDiagram
    participant R0 as "Rank 0"
    participant SHM as "SharedMemory Buffer"
    participant Event as "Event[1...N-1]"
    participant Worker as "Rank 1...N-1"
    
    Note over R0,Worker: Command Dispatch
    R0->>R0: "data = pickle.dumps([method_name, *args])"
    R0->>SHM: "buf[0:4] = len(data).to_bytes(4)"
    R0->>SHM: "buf[4:4+n] = data"
    R0->>Event: "for event in events: event.set()"
    
    Note over Worker,Event: Worker Response
    Worker->>Event: "event.wait()"
    Worker->>SHM: "n = int.from_bytes(buf[0:4])"
    Worker->>SHM: "method_name, args = pickle.loads(buf[4:n+4])"
    Worker->>Event: "event.clear()"
    Worker->>Worker: "call(method_name, *args)"
```

**Protocol details**:

1.  **Message Format** ([nanovllm/engine/model_runner.py:78-81]()): `[4-byte length][pickled data]`.
2.  **Synchronization** ([nanovllm/engine/model_runner.py:82-83]()): Rank 0 sets all worker events simultaneously.
3.  **Worker Blocking** ([nanovllm/engine/model_runner.py:70]()): Workers block on `self.event.wait()` until Rank 0 dispatches.
4.  **Event Clearing** ([nanovllm/engine/model_runner.py:73]()): Workers clear event after reading to prepare for the next command.

**Sources**: [nanovllm/engine/model_runner.py:68-83]()

---

## Execution Modes and Phases

### Prefill vs Decode Decision Tree

The `run()` method routes execution based on the generation phase:

**ModelRunner Execution Logic**
```mermaid
flowchart TD
    Run["run(seqs, is_prefill)"] --> CheckPhase{is_prefill?}
    CheckPhase -->|True| PreparePrefill["prepare_prefill(seqs)<br/>- Extract uncached tokens<br/>- Build cu_seqlens_q, cu_seqlens_k<br/>- Create slot_mapping<br/>- Handle prefix caching"]
    CheckPhase -->|False| PrepareDecode["prepare_decode(seqs)<br/>- Extract last token per seq<br/>- Build context_lens<br/>- Create slot_mapping<br/>- Prepare block_tables"]
    
    PreparePrefill --> PrepareTemp
    PrepareDecode --> PrepareTemp["prepare_sample(seqs)<br/>Extract temperatures<br/>(only on rank 0)"]
    
    PrepareTemp --> RunModel["run_model(input_ids, positions, is_prefill)"]
    RunModel --> ExecMode{Execution mode?}
    
    ExecMode -->|"is_prefill or<br/>enforce_eager or<br/>batch_size > 512"| Eager["Eager Execution:<br/>model.compute_logits(model(input_ids, positions))"]
    ExecMode -->|"Decode and<br/>batch_size ≤ 512"| Graph["CUDA Graph Replay:<br/>1. Copy to graph_vars<br/>2. graph.replay()<br/>3. Extract outputs[:bs]"]
    
    Eager --> Sample
    Graph --> Sample["sampler(logits, temperatures)<br/>(only on rank 0)"]
    Sample --> Reset["reset_context()"]
    Reset --> Return["return token_ids"]
```

**Sources**: [nanovllm/engine/model_runner.py:189-214]()

### Prefill Input Preparation

The `prepare_prefill()` method handles prompt processing with prefix caching support:

**Prefill Input Preparation Flow**
```mermaid
flowchart TD
    Start["prepare_prefill(seqs)"] --> InitVars["input_ids = []<br/>positions = []<br/>cu_seqlens_q = [0]<br/>cu_seqlens_k = [0]<br/>slot_mapping = []"]
    InitVars --> LoopSeqs{For each seq}
    LoopSeqs --> ExtractTokens["Extract tokens from<br/>seq.num_cached_tokens to end"]
    ExtractTokens --> AppendIDs["input_ids.extend(tokens)<br/>positions.extend(range(num_cached, seqlen))"]
    AppendIDs --> CalcLens["seqlen_q = seq.num_scheduled_tokens<br/>seqlen_k = seqlen"]
    CalcLens --> UpdateCU["cu_seqlens_q.append(cu_seqlens_q[-1] + seqlen_q)<br/>cu_seqlens_k.append(cu_seqlens_k[-1] + seqlen_k)"]
    UpdateCU --> BuildSlots["Calculate slot_mapping based on<br/>block_table and block_size"]
    BuildSlots --> NextSeq{More seqs?}
    NextSeq -->|Yes| LoopSeqs
    NextSeq -->|No| CheckPrefix{cu_seqlens_k > cu_seqlens_q?}
    CheckPrefix -->|Yes| PrepBlocks["block_tables = prepare_block_tables(seqs)<br/>Indicates prefix caching active"]
    CheckPrefix -->|No| SetContext["set_context(is_prefill=True,<br/>cu_seqlens_q, cu_seqlens_k,<br/>max_seqlen_q, max_seqlen_k,<br/>slot_mapping, block_tables)"]
    PrepBlocks --> SetContext
    SetContext --> Return["return input_ids, positions"]
```

**Prefix caching detection** ([nanovllm/engine/model_runner.py:163-164]()): When `cu_seqlens_k[-1] > cu_seqlens_q[-1]`, it indicates that some tokens are already cached, requiring `block_tables` for attention to access cached KV values.

**Sources**: [nanovllm/engine/model_runner.py:129-168]()

### Decode Input Preparation

The `prepare_decode()` method prepares single-token generation:

**Decode Input Preparation Flow**
```mermaid
flowchart TD
    Start["prepare_decode(seqs)"] --> InitVars["input_ids = []<br/>positions = []<br/>slot_mapping = []<br/>context_lens = []"]
    InitVars --> LoopSeqs{For each seq}
    LoopSeqs --> Extract["input_ids.append(seq.last_token)<br/>positions.append(len(seq) - 1)<br/>context_lens.append(len(seq))"]
    Extract --> CalcSlot["slot = seq.block_table[-1] * block_size<br/>        + seq.last_block_num_tokens - 1"]
    CalcSlot --> AppendSlot["slot_mapping.append(slot)"]
    AppendSlot --> NextSeq{More seqs?}
    NextSeq -->|Yes| LoopSeqs
    NextSeq -->|No| PrepBlocks["block_tables = prepare_block_tables(seqs)"]
    PrepBlocks --> ToTensor["Convert all to tensors<br/>with pin_memory=True"]
    ToTensor --> SetContext["set_context(is_prefill=False,<br/>slot_mapping, context_lens, block_tables)"]
    SetContext --> Return["return input_ids, positions"]
```

**Key differences from prefill**:

- **Single Token**: Each sequence contributes exactly one token ([nanovllm/engine/model_runner.py:170]()).
- **Slot Calculation** ([nanovllm/engine/model_runner.py:173-174]()): Points to the exact index in the physical KV cache where the new token's KV should be stored.
- **Context Length**: Used by paged attention to determine how many cached tokens to attend to ([nanovllm/engine/model_runner.py:172]()).

**Sources**: [nanovllm/engine/model_runner.py:164-180]()

### CUDA Graph Replay for Decode

During decode with small batches, `run_model()` uses captured graphs for maximum efficiency:

**CUDA Graph Execution Logic**
```mermaid
flowchart TD
    RunModel["run_model(input_ids, positions, is_prefill)"] --> CheckMode{is_prefill or<br/>enforce_eager or<br/>batch_size > 512?}
    CheckMode -->|Yes| Eager["return model.compute_logits(<br/>    model(input_ids, positions))"]
    CheckMode -->|No| GetBS["bs = input_ids.size(0)"]
    GetBS --> GetContext["context = get_context()"]
    GetContext --> SelectGraph["Find smallest graph_bs where graph_bs >= bs"]
    SelectGraph --> CopyVars["graph_vars['input_ids'][:bs] = input_ids<br/>graph_vars['positions'][:bs] = positions"]
    CopyVars --> CopySlots["graph_vars['slot_mapping'].fill_(-1)<br/>graph_vars['slot_mapping'][:bs] = context.slot_mapping"]
    CopySlots --> CopyContext["graph_vars['context_lens'].zero_()<br/>graph_vars['context_lens'][:bs] = context.context_lens"]
    CopyContext --> CopyBlocks["graph_vars['block_tables'][:bs, :width] = context.block_tables"]
    CopyBlocks --> Replay["graph.replay()"]
    Replay --> Extract["return model.compute_logits(<br/>    graph_vars['outputs'][:bs])"]
```

**Graph selection** ([nanovllm/engine/model_runner.py:196]()): Uses `next(x for x in self.graph_bs if x >= bs)` to find the smallest pre-captured graph that can accommodate the current batch size.

**Variable padding** ([nanovllm/engine/model_runner.py:200-204]()): Fills unused portions with sentinel values (-1 for `slot_mapping`, 0 for `context_lens`) to ensure deterministic behavior.

**Sources**: [nanovllm/engine/model_runner.py:189-206]()

---

## Helper Methods

### Block Table Preparation

The `prepare_block_tables()` method creates a padded tensor of block indices:

| Input | Output |
|-------|--------|
| `seqs[0].block_table = [0, 5, 2]` | `[[0, 5, 2],` |
| `seqs[1].block_table = [3, 7]` | ` [3, 7, -1],` |
| `seqs[2].block_table = [1, 4, 8, 9]` | ` [1, 4, 8, 9]]` |

Padding with -1 ensures all sequences have the same-length block tables for efficient batched operations ([nanovllm/engine/model_runner.py:123-127]()).

**Sources**: [nanovllm/engine/model_runner.py:123-127]()

### Sample Temperature Preparation

The `prepare_sample()` method extracts sampling temperatures from sequences (only executed on Rank 0):

```python
# From nanovllm/engine/model_runner.py:182-187
temperatures = []
for seq in seqs:
    temperatures.append(seq.temperature)
temperatures = torch.tensor(temperatures, dtype=torch.float32, pin_memory=True).cuda(non_blocking=True)
```

This allows per-sequence temperature control during sampling ([nanovllm/engine/model_runner.py:182-187]()).

**Sources**: [nanovllm/engine/model_runner.py:182-187]()

---

## Lifecycle and Cleanup

### Worker Loop

Worker processes execute an infinite loop waiting for commands from Rank 0:

**Worker Execution Loop**
```mermaid
flowchart TD
    Start[["Worker Process Start<br/>(rank > 0)"]] --> Loop{loop()}
    Loop --> ReadSHM["method_name, args = read_shm()<br/>Blocks on event.wait()"]
    ReadSHM --> Call["call(method_name, *args)<br/>Execute method locally"]
    Call --> CheckExit{method_name == 'exit'?}
    CheckExit -->|No| Loop
    CheckExit -->|Yes| Exit[["Break loop and cleanup"]]
```

**Sources**: [nanovllm/engine/model_runner.py:61-66]()

### Cleanup Process

The `exit()` method performs distributed cleanup:

```mermaid
sequenceDiagram
    participant R0 as "Rank 0"
    participant Workers as "Rank 1...N-1"
    participant NCCL as "NCCL Process Group"
    
    Note over R0,Workers: Shutdown Sequence
    R0->>Workers: "call('exit')"
    
    alt world_size > 1
        Workers->>Workers: "shm.close()"
        R0->>R0: "shm.close()"
        Workers->>NCCL: "dist.barrier()"
        R0->>NCCL: "dist.barrier()"
        R0->>R0: "shm.unlink()"
    end
    
    alt not enforce_eager
        Workers->>Workers: "del graphs, graph_pool"
        R0->>R0: "del graphs, graph_pool"
    end
    
    Workers->>Workers: "torch.cuda.synchronize()"
    R0->>R0: "torch.cuda.synchronize()"
    Workers->>NCCL: "dist.destroy_process_group()"
    R0->>NCCL: "dist.destroy_process_group()"
```

**Key cleanup steps** ([nanovllm/engine/model_runner.py:50-59]()):
1.  Close `SharedMemory` handles.
2.  Synchronize with barrier.
3.  Unlink `SharedMemory` (Rank 0 only).
4.  Delete CUDA graph resources (`self.graphs`, `self.graph_pool`).
5.  Synchronize CUDA streams.
6.  Destroy NCCL process group.

**Sources**: [nanovllm/engine/model_runner.py:50-59]()

---

## Integration with System Components

### ModelRunner in the Inference Pipeline

**System-Wide Execution Flow**
```mermaid
graph TB
    LLMEngine["LLMEngine<br/>generate()"]
    Scheduler["Scheduler<br/>schedule()"]
    MR["ModelRunner<br/>call('run', seqs, is_prefill)"]
    
    subgraph "ModelRunner Execution"
        Prepare["prepare_prefill() or<br/>prepare_decode()"]
        SetCtx["set_context()"]
        Model["Qwen3ForCausalLM<br/>forward() + compute_logits()"]
        Sampler["Sampler<br/>forward()"]
        ResetCtx["reset_context()"]
    end
    
    LLMEngine -->|"1. Get scheduled sequences"| Scheduler
    Scheduler -->|"2. prefill_seqs or decode_seqs"| LLMEngine
    LLMEngine -->|"3. Execute model"| MR
    MR --> Prepare
    Prepare --> SetCtx
    SetCtx --> Model
    Model --> Sampler
    Sampler --> ResetCtx
    ResetCtx -->|"4. token_ids"| MR
    MR -->|"5. Return samples"| LLMEngine
    LLMEngine -->|"6. Postprocess"| Scheduler
```

**Call signature**: `LLMEngine` invokes `ModelRunner.call("run", seqs, is_prefill)`, which transparently handles distributed execution if `world_size > 1`.

**Sources**: [nanovllm/engine/model_runner.py:85-89](), [nanovllm/engine/model_runner.py:208-214]()

---

## Summary Table: Key Methods

| Method | Purpose | Phase | Rank |
|--------|---------|-------|------|
| `__init__` | Initialize runner, model, KV cache, CUDA graphs | Setup | All |
| `warmup_model()` | Measure peak memory usage for KV allocation | Setup | All |
| `allocate_kv_cache()` | Allocate physical KV cache tensors | Setup | All |
| `capture_cudagraph()` | Pre-record decode execution traces | Setup | All |
| `prepare_prefill()` | Build prefill inputs with prefix caching | Runtime | All |
| `prepare_decode()` | Build decode inputs with context lengths | Runtime | All |
| `run_model()` | Execute model via eager or CUDA graph | Runtime | All |
| `run()` | Main execution entrypoint | Runtime | All |
| `call()` | Distributed method dispatch | Runtime | All |
| `write_shm()` | Send commands to workers | Runtime | Rank 0 |
| `read_shm()` | Receive commands from Rank 0 | Runtime | Workers |
| `loop()` | Worker command loop | Runtime | Workers |
| `exit()` | Cleanup resources and process group | Shutdown | All |

**Sources**: [nanovllm/engine/model_runner.py:1-252]()

---

# Page: Scheduler - Request Management

# Scheduler - Request Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/engine/scheduler.py](nanovllm/engine/scheduler.py)

</details>



## Purpose and Scope

The Scheduler component is responsible for managing sequence lifecycles and coordinating resource allocation for inference requests in nano-vllm. It orchestrates the flow of requests from arrival to completion, managing two primary queues (`waiting` and `running`) and working closely with the `BlockManager` to ensure efficient memory utilization through paged KV cache allocation.

This document covers request queueing, scheduling algorithms (including chunked prefill), resource allocation coordination, and preemption mechanisms.

## System Overview

The `Scheduler` class [nanovllm/engine/scheduler.py:8-17]() serves as the central coordinator for request management, implementing a scheduling algorithm that balances throughput and latency while respecting memory constraints.

### Scheduler Architecture

```mermaid
graph TB
    subgraph "Scheduler_Entity [nanovllm/engine/scheduler.py]"
        SCHED["Scheduler"]
        WAITING["waiting: deque[Sequence]"]
        RUNNING["running: deque[Sequence]"]
        BLOCKMAN["BlockManager [nanovllm/engine/block_manager.py]"]
    end
    
    subgraph "Configuration_Space [nanovllm/config.py]"
        CONFIG["Config"]
        MAXSEQS["max_num_seqs"]
        MAXTOKENS["max_num_batched_tokens"]
        EOS["eos"]
    end
    
    subgraph "Sequence_Entity [nanovllm/engine/sequence.py]"
        SEQ["Sequence"]
        STATUS["SequenceStatus"]
        TOKENS["token_ids: list[int]"]
    end
    
    subgraph "Core_Logic_Functions"
        ADD["add()"]
        SCHEDULE["schedule()"]
        PREEMPT["preempt()"]
        POST["postprocess()"]
    end
    
    CONFIG --> SCHED
    SCHED --> WAITING
    SCHED --> RUNNING
    SCHED --> BLOCKMAN
    
    ADD --> WAITING
    SCHEDULE --> WAITING
    SCHEDULE --> RUNNING
    PREEMPT --> WAITING
    POST --> RUNNING
    
    SEQ --> STATUS
    SEQ --> TOKENS
```

**Sources:** [nanovllm/engine/scheduler.py:8-17](), [nanovllm/engine/sequence.py:14-21]()

## Queue Management

The Scheduler maintains two primary queues implemented as deques for efficient operations:

| Queue | Type | Purpose | Operations |
|-------|------|---------|------------|
| `waiting` | `deque[Sequence]` | Holds sequences awaiting initial prefill or resumed after preemption. | `append()`, `appendleft()`, `popleft()` |
| `running` | `deque[Sequence]` | Holds sequences currently in the decoding phase. | `append()`, `extendleft()`, `popleft()`, `pop()`, `remove()` |

### Queue State Transitions

```mermaid
stateDiagram-v2
    [*] --> WAITING: "add(seq)"
    WAITING --> RUNNING: "schedule() -> prefill complete"
    RUNNING --> WAITING: "preempt() -> resource pressure"
    RUNNING --> FINISHED: "postprocess() -> EOS/Max Tokens"
    FINISHED --> [*]
    
    note right of WAITING: "SequenceStatus.WAITING"
    note right of RUNNING: "SequenceStatus.RUNNING"
    note right of FINISHED: "SequenceStatus.FINISHED"
```

**Sources:** [nanovllm/engine/scheduler.py:16-17](), [nanovllm/engine/scheduler.py:22-23](), [nanovllm/engine/scheduler.py:48-51](), [nanovllm/engine/scheduler.py:75-79](), [nanovllm/engine/scheduler.py:89-92]()

## Scheduling Algorithm

The `schedule()` method [nanovllm/engine/scheduler.py:25]() implements a prioritized scheduling algorithm. It first attempts to fill a batch with sequences from the `waiting` queue (Prefill Phase). If no sequences are waiting, it schedules sequences from the `running` queue (Decode Phase).

### Prefill Phase & Chunked Prefill
The scheduler supports **Chunked Prefill**, allowing a large prompt to be split across multiple steps if it exceeds `max_num_batched_tokens`.

1.  **Prefix Caching Check:** Before allocation, it calls `block_manager.can_allocate(seq)` [nanovllm/engine/scheduler.py:36](). If this returns a non-negative integer, it indicates how many blocks were found in the prefix cache.
2.  **Token Budget:** Calculates `num_tokens` required for the current step. For new sequences, it subtracts cached blocks [nanovllm/engine/scheduler.py:39](). For existing sequences being chunked, it subtracts `num_cached_tokens` [nanovllm/engine/scheduler.py:41]().
3.  **Allocation:** If the sequence has no block table yet, it calls `self.block_manager.allocate(seq, num_cached_blocks)` [nanovllm/engine/scheduler.py:45]().
4.  **Chunking Logic:** Only the first sequence in a batch is allowed to be chunked if its length exceeds the remaining `max_num_batched_tokens` [nanovllm/engine/scheduler.py:42]().
5.  **Transition:** A sequence moves to `RUNNING` status and the `running` queue only once `num_cached_tokens + num_scheduled_tokens` equals the total `num_tokens` [nanovllm/engine/scheduler.py:48-51]().

### Decode Phase
If the `waiting` queue is empty, the scheduler processes the `running` queue:
1.  **Append Check:** Checks if `block_manager.can_append(seq)` is possible [nanovllm/engine/scheduler.py:60]().
2.  **Preemption:** If memory is full, it calls `preempt()` on the last sequence in the `running` queue (or the current sequence if no others exist) to free blocks [nanovllm/engine/scheduler.py:61-65]().
3.  **Slot Reservation:** Calls `block_manager.may_append(seq)` to reserve a physical slot for the next generated token [nanovllm/engine/scheduler.py:69]().

### Scheduling Flow

```mermaid
flowchart TD
    START["schedule()"] --> PREFILL_START["Phase 1: Prefill (waiting queue)"]
    
    PREFILL_START --> PREFILL_LOOP{"waiting not empty AND<br/>batch < max_num_seqs?"}
    PREFILL_LOOP -- Yes --> BUDGET{"Check Token Budget &<br/>block_manager.can_allocate()"}
    BUDGET -- Success --> ALLOC["block_manager.allocate(seq)<br/>Set num_scheduled_tokens"]
    ALLOC --> FULL_PREFILL{"All tokens scheduled?"}
    FULL_PREFILL -- Yes --> TO_RUNNING["Move to running queue<br/>status = RUNNING"]
    FULL_PREFILL -- No --> PREFILL_LOOP
    TO_RUNNING --> PREFILL_LOOP
    
    PREFILL_LOOP -- No --> HAS_PREFILL{"Any seqs scheduled?"}
    HAS_PREFILL -- Yes --> RETURN_PREFILL["Return (seqs, is_prefill=True)"]
    
    HAS_PREFILL -- No --> DECODE_START["Phase 2: Decode (running queue)"]
    DECODE_START --> DECODE_LOOP{"running not empty AND<br/>batch < max_num_seqs?"}
    DECODE_LOOP -- Yes --> CAN_APP{"block_manager.can_append()?"}
    CAN_APP -- No --> PREEMPT["preempt(seq)<br/>(Free memory)"]
    PREEMPT --> DECODE_LOOP
    CAN_APP -- Yes --> SCHED_DEC["seq.num_scheduled_tokens = 1<br/>block_manager.may_append(seq)"]
    SCHED_DEC --> DECODE_LOOP
    
    DECODE_LOOP -- No --> RETURN_DECODE["Return (seqs, is_prefill=False)"]
```

**Sources:** [nanovllm/engine/scheduler.py:25-73]()

## Preemption Mechanism

When the `BlockManager` cannot provide enough blocks for a decoding step, the Scheduler must free memory by preempting active sequences.

The `preempt()` method [nanovllm/engine/scheduler.py:75-79]():
1.  Reverts `seq.status` to `SequenceStatus.WAITING`.
2.  Sets `seq.is_prefill = True` to ensure it undergoes the prefill logic (re-computation) when resumed.
3.  Calls `self.block_manager.deallocate(seq)` to release all physical KV cache blocks associated with the sequence.
4.  Places the sequence at the **front** of the `waiting` queue (`appendleft`) to ensure it is the first to be resumed when memory becomes available.

**Sources:** [nanovllm/engine/scheduler.py:60-65](), [nanovllm/engine/scheduler.py:75-79]()

## Postprocessing and Completion

After the `ModelRunner` executes a batch, the `LLMEngine` calls `scheduler.postprocess()` to update sequence states based on the generated tokens.

### Postprocessing Logic
1.  **Prefix Caching:** Calls `block_manager.hash_blocks(seq)` to update the content-addressable cache with the newly completed blocks [nanovllm/engine/scheduler.py:83]().
2.  **Prefill Handling:** Updates `num_cached_tokens`. If it was a partial chunked prefill, the function continues to the next sequence without appending a token [nanovllm/engine/scheduler.py:84-87]().
3.  **Token Integration:** Calls `seq.append_token(token_id)` once a full prefill or decode step is complete [nanovllm/engine/scheduler.py:88]().
4.  **Termination Check:** A sequence is marked `FINISHED` and its blocks are deallocated if:
    *   The `token_id` matches `config.eos` (and `ignore_eos` is false) [nanovllm/engine/scheduler.py:89]().
    *   `num_completion_tokens` reaches `max_tokens` [nanovllm/engine/scheduler.py:89]().

### Completion Table

| Condition | Logic | Action |
| :--- | :--- | :--- |
| **EOS Detected** | `token_id == self.eos` | `status = FINISHED`, `deallocate()`, `running.remove()` |
| **Length Limit** | `seq.num_completion_tokens == seq.max_tokens` | `status = FINISHED`, `deallocate()`, `running.remove()` |
| **Partial Prefill** | `seq.num_cached_tokens < seq.num_tokens` | Keep in `waiting` queue, `num_scheduled_tokens = 0` |

**Sources:** [nanovllm/engine/scheduler.py:81-93]()

## Resource Coordination with BlockManager

The Scheduler does not manage memory directly; it queries and commands the `BlockManager`.

```mermaid
graph LR
    subgraph "Scheduler_Logic [nanovllm/engine/scheduler.py]"
        S_SCHED["schedule()"]
        S_PRE["preempt()"]
        S_POST["postprocess()"]
    end
    
    subgraph "BlockManager_Interface [nanovllm/engine/block_manager.py]"
        B_CAN_A["can_allocate(seq)"]
        B_ALLOC["allocate(seq)"]
        B_CAN_P["can_append(seq)"]
        B_MAY_P["may_append(seq)"]
        B_DEAL["deallocate(seq)"]
        B_HASH["hash_blocks(seq)"]
    end
    
    S_SCHED -- "Check budget & cache" --> B_CAN_A
    S_SCHED -- "Initial prefill" --> B_ALLOC
    S_SCHED -- "Check decode space" --> B_CAN_P
    S_SCHED -- "Reserve decode slot" --> B_MAY_P
    S_PRE -- "Release memory" --> B_DEAL
    S_POST -- "Release on finish" --> B_DEAL
    S_POST -- "Update prefix cache" --> B_HASH
```

**Sources:** [nanovllm/engine/scheduler.py:36](), [nanovllm/engine/scheduler.py:45](), [nanovllm/engine/scheduler.py:60](), [nanovllm/engine/scheduler.py:69](), [nanovllm/engine/scheduler.py:78](), [nanovllm/engine/scheduler.py:83](), [nanovllm/engine/scheduler.py:91]()

---

# Page: BlockManager - Memory Management

# BlockManager - Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/engine/block_manager.py](nanovllm/engine/block_manager.py)

</details>



## Purpose and Scope

The `BlockManager` implements a paged memory management system for the KV (key-value) cache in nano-vllm. It allocates physical GPU memory blocks to sequences, implements content-addressable caching for prefix sharing, and uses reference counting to enable multiple sequences to share identical cached blocks. This document covers the `Block` and `BlockManager` classes, their allocation/deallocation strategies, and integration with the scheduling system.

For information about how sequences use block tables, see [Sequence Management](). For scheduler operations that invoke the BlockManager, see [Scheduler - Request Management]().

---

## Architecture Overview

The memory management system consists of two primary components:

| Component | Responsibility |
|-----------|---------------|
| `Block` | Represents a single physical memory block containing up to `block_size` tokens [[nanovllm/engine/block_manager.py:8-15]()] |
| `BlockManager` | Manages the pool of blocks, tracking free/used blocks and implementing prefix caching [[nanovllm/engine/block_manager.py:26-33]()] |

The system operates on a paging model where:
- Each block stores a fixed number of tokens (defined by `block_size`) [[nanovllm/engine/block_manager.py:29-30]()]
- Sequences maintain a `block_table` mapping logical positions to physical block IDs [[nanovllm/engine/block_manager.py:89-91]()]
- Multiple sequences can reference the same block via reference counting [[nanovllm/engine/block_manager.py:84-86]()]
- Content-addressable hashing enables automatic prefix detection and sharing [[nanovllm/engine/block_manager.py:64-68]()]

```mermaid
graph TB
    subgraph "BlockManager State"
        BM["BlockManager<br/>block_size: int<br/>num_blocks: int"]
        FreeQ["free_block_ids<br/>deque[int]"]
        UsedSet["used_block_ids<br/>set[int]"]
        HashDict["hash_to_block_id<br/>dict[int, int]"]
        BlockList["blocks<br/>list[Block]"]
    end
    
    subgraph "Block Objects"
        B0["Block(0)<br/>ref_count: int<br/>hash: int<br/>token_ids: list[int]"]
        B1["Block(1)<br/>ref_count: int<br/>hash: int<br/>token_ids: list[int]"]
        BN["Block(N-1)<br/>..."]
    end
    
    subgraph "Sequence Objects"
        Seq1["Sequence<br/>block_table: [0, 3, 5]<br/>num_cached_tokens: 512"]
        Seq2["Sequence<br/>block_table: [0, 3, 7]<br/>num_cached_tokens: 512"]
    end
    
    BM --> FreeQ
    BM --> UsedSet
    BM --> HashDict
    BM --> BlockList
    
    BlockList --> B0
    BlockList --> B1
    BlockList --> BN
    
    Seq1 -.->|"references block_id 0"| B0
    Seq2 -.->|"references block_id 0"| B0
    
    HashDict -.->|"maps hash -> block_id"| B0
```

**Diagram: BlockManager Architecture and State Tracking**

**Sources:** [nanovllm/engine/block_manager.py:26-33]()

---

## Block Class

The `Block` class represents a single physical memory block in the KV cache system [[nanovllm/engine/block_manager.py:8-15]()].

### Block Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `block_id` | `int` | Unique identifier for this block (index in `BlockManager.blocks`) [[nanovllm/engine/block_manager.py:11]()] |
| `ref_count` | `int` | Number of sequences currently referencing this block [[nanovllm/engine/block_manager.py:12]()] |
| `hash` | `int` | Content hash of `token_ids` (−1 if block is not hashed) [[nanovllm/engine/block_manager.py:13]()] |
| `token_ids` | `list[int]` | Token IDs stored in this block (up to `block_size`) [[nanovllm/engine/block_manager.py:14]()] |

### Block Methods

**`update(self, hash: int, token_ids: list[int])`** [[nanovllm/engine/block_manager.py:16-18]()]
Updates the block's content hash and token IDs. Called when a block is finalized (typically after prefill or during decode growth).

**`reset(self)`** [[nanovllm/engine/block_manager.py:20-23]()]
Resets the block to a clean state with `ref_count=1`, `hash=-1`, and empty `token_ids`. Used when allocating a fresh block.

### Block State Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Free: "Initialize block_id"
    
    Free --> Allocated: "_allocate_block()<br/>ref_count = 1<br/>hash = -1<br/>token_ids = []"
    
    Allocated --> Immutable: "hash_blocks(seq)<br/>update(hash, token_ids)"
    
    Immutable --> Shared: "Another sequence<br/>references same content<br/>ref_count += 1"
    
    Shared --> Immutable: "Dereference<br/>ref_count -= 1<br/>ref_count > 0"
    
    Immutable --> Free: "Last reference released<br/>ref_count = 0<br/>_deallocate_block()"
    
    Allocated --> Free: "Deallocated before hashing<br/>ref_count = 0"
    
    note right of Immutable
        hash != -1
        Can be found via
        hash_to_block_id
    end note
```

**Diagram: Block State Transitions**

**Sources:** [nanovllm/engine/block_manager.py:8-24](), [nanovllm/engine/block_manager.py:43-51]()

---

## BlockManager Class

The `BlockManager` orchestrates the allocation and deallocation of blocks across all sequences [[nanovllm/engine/block_manager.py:26-33]()].

### BlockManager Initialization

**`__init__(self, num_blocks: int, block_size: int)`** [[nanovllm/engine/block_manager.py:28-33]()]

Creates a `BlockManager` with the specified capacity:
- **`block_size`**: Number of tokens per block.
- **`blocks`**: List of `num_blocks` `Block` objects.
- **`hash_to_block_id`**: Dictionary mapping content hashes to block IDs for prefix caching.
- **`free_block_ids`**: Deque of available block IDs (FIFO allocation).
- **`used_block_ids`**: Set of currently allocated block IDs.

### Hash Computation

**`compute_hash(cls, token_ids: list[int], prefix: int = -1)`** [[nanovllm/engine/block_manager.py:36-41]()]

Computes a content hash for a block using `xxhash.xxh64`. The `prefix` parameter enables chained hashing: each block's hash incorporates the previous block's hash, creating a structure where the hash represents the entire prefix up to that point [[nanovllm/engine/block_manager.py:38-39]()].

**Sources:** [nanovllm/engine/block_manager.py:28-41]()

---

## Allocation and Prefix Caching

### can_allocate

**`can_allocate(self, seq: Sequence) -> int`** [[nanovllm/engine/block_manager.py:58-73]()]

Determines if a sequence can be allocated and identifies how many blocks can be shared from the existing cache.
1. It iterates through the sequence's blocks, computing chained hashes [[nanovllm/engine/block_manager.py:62-64]()].
2. It checks `hash_to_block_id` to see if a block with that content already exists [[nanovllm/engine/block_manager.py:65]()].
3. It counts `num_cached_blocks` and calculates `num_new_blocks` required [[nanovllm/engine/block_manager.py:61, 68]()].
4. Returns `-1` if there aren't enough free blocks, otherwise returns `num_cached_blocks` [[nanovllm/engine/block_manager.py:71-73]()].

### allocate

**`allocate(self, seq: Sequence, num_cached_blocks: int)`** [[nanovllm/engine/block_manager.py:75-92]()]

Performs the actual allocation:
1. For cached blocks: Increments the `ref_count` and adds the block ID to the sequence's `block_table`. If the block was in the cache but not currently "used" (i.e., it was a ghost entry in `hash_to_block_id`), it is moved from `free_block_ids` to `used_block_ids` [[nanovllm/engine/block_manager.py:83-88]()].
2. For new blocks: Calls `_allocate_block()` to get fresh blocks from the free pool [[nanovllm/engine/block_manager.py:90-91]()].
3. Updates `seq.num_cached_tokens` based on the number of shared blocks [[nanovllm/engine/block_manager.py:92]()].

### hash_blocks

**`hash_blocks(self, seq: Sequence)`** [[nanovllm/engine/block_manager.py:110-121]()]

Finalizes blocks by computing their hashes and registering them in the global cache. This is typically called after the prefill phase finishes for the newly generated blocks [[nanovllm/engine/block_manager.py:111-112]()]. It ensures that only fully computed blocks are available for prefix sharing [[nanovllm/engine/block_manager.py:119-120]()].

```mermaid
flowchart TD
    Start["allocate(seq, num_cached)"] --> Shared["Process i < num_cached"]
    Shared --> Lookup["Get block_id from hash_to_block_id"]
    Lookup --> IsUsed{"In used_block_ids?"}
    IsUsed -->|Yes| IncrRef["ref_count += 1"]
    IsUsed -->|No| MoveFree["ref_count = 1<br/>Remove from free_block_ids<br/>Add to used_block_ids"]
    IncrRef --> TableShared["Append to block_table"]
    MoveFree --> TableShared
    
    TableShared --> New["Process i >= num_cached"]
    New --> AllocNew["_allocate_block()"]
    AllocNew --> TableNew["Append to block_table"]
    
    TableNew --> End["Set num_cached_tokens"]
```

**Diagram: Allocation Flow with Cache Reclaim**

**Sources:** [nanovllm/engine/block_manager.py:58-92](), [nanovllm/engine/block_manager.py:110-121]()

---

## Deallocation and Reference Counting

### deallocate

**`deallocate(self, seq: Sequence)`** [[nanovllm/engine/block_manager.py:94-101]()]

Releases all blocks associated with a sequence. It iterates through the `block_table` in reverse, decrementing the `ref_count` of each block [[nanovllm/engine/block_manager.py:95-97]()]. If a block's `ref_count` reaches zero, it is returned to the free pool via `_deallocate_block()` [[nanovllm/engine/block_manager.py:98-99]()].

### Internal Block Management

**`_allocate_block(self) -> int`** [[nanovllm/engine/block_manager.py:43-51]()]
Pops a block from `free_block_ids`, resets its state, and adds it to `used_block_ids`. If the block previously had a hash, it removes that entry from `hash_to_block_id` to prevent stale cache hits [[nanovllm/engine/block_manager.py:47-48]()].

**`_deallocate_block(self, block_id: int)`** [[nanovllm/engine/block_manager.py:53-56]()]
Moves a block ID from `used_block_ids` back to the `free_block_ids` deque.

```mermaid
graph LR
    subgraph "Reference Counting"
        S1["Sequence 1<br/>block_table: [10, 11]"]
        S2["Sequence 2<br/>block_table: [10, 12]"]
    end
    
    subgraph "Block Pool"
        B10["Block 10<br/>ref_count: 2"]
        B11["Block 11<br/>ref_count: 1"]
        B12["Block 12<br/>ref_count: 1"]
    end
    
    S1 -.-> B10
    S1 -.-> B11
    S2 -.-> B10
    S2 -.-> B12
    
    DeallocS1["deallocate(S1)"] --> Decr10["Block 10: ref_count=1"]
    DeallocS1 --> Free11["Block 11: ref_count=0<br/>_deallocate_block()"]
```

**Diagram: Reference Counting and Deallocation**

**Sources:** [nanovllm/engine/block_manager.py:43-56](), [nanovllm/engine/block_manager.py:94-101]()

---

## Append Operations (Decode Phase)

During the decode phase, the sequence grows token-by-token. The `BlockManager` manages the allocation of new blocks when the current block capacity is exceeded.

### can_append

**`can_append(self, seq: Sequence) -> bool`** [[nanovllm/engine/block_manager.py:103-104]()]
Checks if there is enough space to add one more token. A new block is only required if the current length of the sequence is a multiple of `block_size` (meaning the next token will start a new block) [[nanovllm/engine/block_manager.py:104]()].

### may_append

**`may_append(self, seq: Sequence)`** [[nanovllm/engine/block_manager.py:106-108]()]
If the sequence length indicates a new block is needed (`len(seq) % block_size == 1`), it allocates a fresh block and appends it to the sequence's `block_table` [[nanovllm/engine/block_manager.py:107-108]()].

**Sources:** [nanovllm/engine/block_manager.py:103-108]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/layers/attention.py](nanovllm/layers/attention.py)
- [nanovllm/layers/linear.py](nanovllm/layers/linear.py)
- [nanovllm/models/qwen3.py](nanovllm/models/qwen3.py)

</details>



This document provides an overview of the neural network model implementation in nano-vLLM. It covers the `Qwen3ForCausalLM` architecture, including its decoder layers, attention mechanisms, and supporting components. The model is implemented in [nanovllm/models/qwen3.py]() and integrates with the engine's execution pipeline described in [Architecture Overview](#1.2).

For detailed information about specific components:
- Model structure and integration: [Qwen3 Model Architecture](#3.1)
- Attention implementation and KV cache: [Attention Mechanism](#3.2)
- Distributed weight sharding: [Linear Layers and Tensor Parallelism](#3.3)
- Feed-forward layers: [MLP and Activation Functions](#3.4)
- Input/output layers: [Embeddings and Language Model Head](#3.5)
- Normalization implementation: [Normalization Layers](#3.6)

## Model Overview

The model implementation follows a standard transformer decoder architecture adapted for causal language modeling. The `Qwen3ForCausalLM` class serves as the top-level interface, exposing two primary methods:
- `forward()` - Processes input tokens and returns hidden states [nanovllm/models/qwen3.py:205-212]()
- `compute_logits()` - Converts hidden states to vocabulary logits [nanovllm/models/qwen3.py:214-216]()

The architecture is designed for tensor parallel execution, with weights automatically sharded across multiple GPUs when `tp_size > 1`. All parallel linear layers coordinate through NCCL collectives to maintain mathematical equivalence with single-GPU execution [nanovllm/layers/linear.py:154-155]().

**Sources:** [nanovllm/models/qwen3.py:186-216](), [nanovllm/layers/linear.py:1-157]()

## Model Class Hierarchy

The following diagram shows the class structure and composition relationships in the model implementation:

```mermaid
classDiagram
    class Qwen3ForCausalLM {
        +Qwen3Model model
        +ParallelLMHead lm_head
        +dict packed_modules_mapping
        +forward(input_ids, positions) Tensor
        +compute_logits(hidden_states) Tensor
    }
    
    class Qwen3Model {
        +VocabParallelEmbedding embed_tokens
        +ModuleList layers
        +RMSNorm norm
        +forward(input_ids, positions) Tensor
    }
    
    class Qwen3DecoderLayer {
        +Qwen3Attention self_attn
        +Qwen3MLP mlp
        +RMSNorm input_layernorm
        +RMSNorm post_attention_layernorm
        +forward(positions, hidden_states, residual) tuple
    }
    
    class Qwen3Attention {
        +QKVParallelLinear qkv_proj
        +RowParallelLinear o_proj
        +BaseRotaryEmbedding rotary_emb
        +Attention attn
        +RMSNorm q_norm
        +RMSNorm k_norm
        +forward(positions, hidden_states) Tensor
    }
    
    class Qwen3MLP {
        +MergedColumnParallelLinear gate_up_proj
        +RowParallelLinear down_proj
        +SiluAndMul act_fn
        +forward(x) Tensor
    }
    
    class VocabParallelEmbedding {
        +Parameter weight
        +forward(input_ids) Tensor
    }
    
    class ParallelLMHead {
        +Parameter weight
        +forward(hidden_states) Tensor
    }
    
    Qwen3ForCausalLM *-- Qwen3Model
    Qwen3ForCausalLM *-- ParallelLMHead
    Qwen3Model *-- VocabParallelEmbedding
    Qwen3Model *-- Qwen3DecoderLayer
    Qwen3Model *-- RMSNorm
    Qwen3DecoderLayer *-- Qwen3Attention
    Qwen3DecoderLayer *-- Qwen3MLP
    Qwen3DecoderLayer *-- RMSNorm
    Qwen3Attention *-- QKVParallelLinear
    Qwen3Attention *-- RowParallelLinear
    Qwen3Attention *-- Attention
    Qwen3MLP *-- MergedColumnParallelLinear
    Qwen3MLP *-- RowParallelLinear
```

**Sources:** [nanovllm/models/qwen3.py:14-216]()

## Forward Pass Data Flow

The model processes tokens through a sequential pipeline. The following diagram illustrates the data flow through `Qwen3ForCausalLM.forward()` and `compute_logits()`:

```mermaid
flowchart TD
    input_ids["input_ids: Tensor"]
    positions["positions: Tensor"]
    
    subgraph Qwen3Model["Qwen3Model.forward()"]
        embed["VocabParallelEmbedding.embed_tokens"]
        hidden1["hidden_states"]
        residual["residual = None"]
        
        subgraph DecoderLoop["for layer in layers"]
            subgraph Qwen3DecoderLayer["Qwen3DecoderLayer.forward()"]
                ln1["RMSNorm.input_layernorm"]
                
                subgraph Qwen3Attention["Qwen3Attention"]
                    qkv["QKVParallelLinear.qkv_proj"]
                    split["split into q, k, v"]
                    qknorm["Optional: q_norm, k_norm"]
                    rope["RotaryEmbedding.rotary_emb"]
                    attn["Attention.attn"]
                    o_proj["RowParallelLinear.o_proj"]
                end
                
                ln2["RMSNorm.post_attention_layernorm"]
                
                subgraph Qwen3MLP["Qwen3MLP"]
                    gate_up["MergedColumnParallelLinear.gate_up_proj"]
                    silu["SiluAndMul.act_fn"]
                    down["RowParallelLinear.down_proj"]
                end
            end
        end
        
        final_norm["RMSNorm.norm"]
        hidden_final["hidden_states"]
    end
    
    logits_compute["Qwen3ForCausalLM.compute_logits()"]
    lm_head["ParallelLMHead.lm_head"]
    logits["logits"]
    
    input_ids --> embed
    positions --> rope
    embed --> hidden1
    hidden1 --> residual
    residual --> ln1
    ln1 --> qkv
    qkv --> split
    split --> qknorm
    qknorm --> rope
    rope --> attn
    attn --> o_proj
    o_proj --> ln2
    ln2 --> gate_up
    gate_up --> silu
    silu --> down
    down --> DecoderLoop
    DecoderLoop --> final_norm
    final_norm --> hidden_final
    hidden_final --> logits_compute
    logits_compute --> lm_head
    lm_head --> logits
```

**Sources:** [nanovllm/models/qwen3.py:72-88, 113-117, 146-159, 173-183, 205-216]()

## Component Summary

### Top-Level Model Classes

| Class | File Location | Purpose |
|-------|--------------|---------|
| `Qwen3ForCausalLM` | [nanovllm/models/qwen3.py:186-216]() | Top-level model interface. Exposes `forward()` for hidden state computation and `compute_logits()` for vocabulary projection. Contains `packed_modules_mapping` for weight loading. |
| `Qwen3Model` | [nanovllm/models/qwen3.py:162-183]() | Core transformer stack. Manages embeddings, decoder layers, and final normalization. |
| `Qwen3DecoderLayer` | [nanovllm/models/qwen3.py:120-159]() | Individual transformer block. Implements pre-normalization architecture with attention and MLP sub-layers, fused residual connections. |

See [Qwen3 Model Architecture](#3.1) for detailed documentation of these classes and their integration with the engine.

**Sources:** [nanovllm/models/qwen3.py:120-216]()

### Attention Components

The `Qwen3Attention` class ([nanovllm/models/qwen3.py:14-88]()) implements multi-head attention with grouped query attention (GQA) support. Key features:

- **QKV Projection**: Single `QKVParallelLinear` layer projects to query, key, and value simultaneously [nanovllm/models/qwen3.py:42-48]().
- **Optional Q/K Normalization**: When `qkv_bias=False`, applies `RMSNorm` to queries and keys ([nanovllm/models/qwen3.py:68-70, 82-84]()).
- **RoPE Embeddings**: Rotary positional embeddings applied to queries and keys ([nanovllm/models/qwen3.py:56-61, 85]()).
- **FlashAttention**: Core attention computation with KV cache management through a custom Triton kernel `store_kvcache_kernel` ([nanovllm/layers/attention.py:11-31, 62-63]()).
- **Output Projection**: `RowParallelLinear` with all-reduce for tensor parallelism ([nanovllm/models/qwen3.py:49-53, 87]()).

The attention mechanism handles both prefill (processing all prompt tokens) and decode (processing one token) phases transparently using `flash_attn_varlen_func` and `flash_attn_with_kvcache` [nanovllm/layers/attention.py:64-74](). See [Attention Mechanism](#3.2) for implementation details.

**Sources:** [nanovllm/models/qwen3.py:14-88](), [nanovllm/layers/attention.py:11-75]()

### MLP Components

The `Qwen3MLP` class ([nanovllm/models/qwen3.py:91-117]()) implements the feed-forward network with SwiGLU activation:

```
gate_up_proj: hidden_size → [intermediate_size, intermediate_size]
act_fn: gate * silu(up)
down_proj: intermediate_size → hidden_size
```

The `gate_up_proj` uses `MergedColumnParallelLinear` to compute gate and up projections in a single operation, reducing memory overhead [nanovllm/models/qwen3.py:100-104](). The `down_proj` applies `RowParallelLinear` with all-reduce to aggregate results across tensor parallel ranks [nanovllm/models/qwen3.py:105-109](). See [MLP and Activation Functions](#3.4) for details.

**Sources:** [nanovllm/models/qwen3.py:91-117]()

### Embedding and Head Layers

Input and output layers handle vocabulary mapping with tensor parallelism:

| Layer | Location | Sharding Strategy |
|-------|----------|-------------------|
| `VocabParallelEmbedding` | [nanovllm/models/qwen3.py:169]() | Vocabulary dimension sharded across `tp_size` ranks |
| `ParallelLMHead` | [nanovllm/models/qwen3.py:201]() | Vocabulary dimension sharded, requires gather for full logits |

When `tie_word_embeddings=True` in the model config, the `lm_head.weight` parameter shares storage with `embed_tokens.weight` ([nanovllm/models/qwen3.py:202-203]()). This reduces memory usage while maintaining mathematical equivalence. See [Embeddings and Language Model Head](#3.5) for implementation details.

**Sources:** [nanovllm/models/qwen3.py:169, 201-203]()

### Normalization

All normalization uses `RMSNorm` ([nanovllm/models/qwen3.py:8]()), which implements Root Mean Square Layer Normalization. The implementation supports fused residual connections to minimize memory traffic:

```python
# Without residual
hidden_states = norm(hidden_states)

# With residual (fused)
hidden_states, residual = norm(hidden_states, residual)
```

Each `Qwen3DecoderLayer` contains two `RMSNorm` instances: `input_layernorm` (pre-attention) and `post_attention_layernorm` (pre-MLP) ([nanovllm/models/qwen3.py:143-144]()). The `Qwen3Model` has a final `norm` layer ([nanovllm/models/qwen3.py:171]()). See [Normalization Layers](#3.6) for technical details.

**Sources:** [nanovllm/models/qwen3.py:8, 69-70, 143-144, 171]()

## Key Architecture Features

### Tensor Parallelism Integration

The model architecture is designed for seamless tensor parallel execution. Key design choices:

1. **Head Sharding**: Attention heads are divided evenly across ranks ([nanovllm/models/qwen3.py:29-35]())
   ```python
   self.num_heads = self.total_num_heads // tp_size
   self.num_kv_heads = self.total_num_kv_heads // tp_size
   ```

2. **Vocabulary Sharding**: Embeddings and LM head are sharded along vocabulary dimension ([nanovllm/models/qwen3.py:169, 201]())

3. **Communication Patterns**: 
   - Column-parallel layers: No communication needed [nanovllm/layers/linear.py:72-73]()
   - Row-parallel layers: All-reduce after computation ([nanovllm/layers/linear.py:154-155]())
   - LM head: Gather operation to rank 0 (handled by `ModelRunner`)

See [Linear Layers and Tensor Parallelism](#3.3) for detailed communication patterns.

**Sources:** [nanovllm/models/qwen3.py:29-35, 169, 201](), [nanovllm/layers/linear.py:72-73, 154-155]()

### Weight Packing for Efficient Loading

The `packed_modules_mapping` dictionary ([nanovllm/models/qwen3.py:187-193]()) enables efficient weight loading from checkpoints that store weights separately:

```python
packed_modules_mapping = {
    "q_proj": ("qkv_proj", "q"),      # Query projection
    "k_proj": ("qkv_proj", "k"),      # Key projection
    "v_proj": ("qkv_proj", "v"),      # Value projection
    "gate_proj": ("gate_up_proj", 0), # Gate projection
    "up_proj": ("gate_up_proj", 1),   # Up projection
}
```

This mapping instructs the weight loader to pack separate `q_proj`, `k_proj`, and `v_proj` weights into a single `qkv_proj` tensor, and similarly for `gate_proj` and `up_proj` into `gate_up_proj`. See [Model Loading and Weight Management](#5.1) for loading details.

**Sources:** [nanovllm/models/qwen3.py:187-193]()

### Configuration and Initialization

The model is initialized from a `Qwen3Config` object, which provides:

- Model dimensions: `hidden_size`, `intermediate_size`, `num_hidden_layers` [nanovllm/models/qwen3.py:128-142]()
- Attention configuration: `num_attention_heads`, `num_key_value_heads`, `head_dim` [nanovllm/models/qwen3.py:129-134]()
- Normalization: `rms_norm_eps` [nanovllm/models/qwen3.py:132]()
- RoPE parameters: `rope_theta`, `rope_scaling`, `max_position_embeddings` [nanovllm/models/qwen3.py:131, 135-136]()
- Additional flags: `attention_bias`, `tie_word_embeddings`, `hidden_act` [nanovllm/models/qwen3.py:133, 141, 202]()

The configuration system is documented in [Configuration System](#4.1).

**Sources:** [nanovllm/models/qwen3.py:124-142, 163-170, 195-203]()

## Integration with Execution Pipeline

The model integrates with the execution pipeline through the `ModelRunner` ([ModelRunner - Distributed Execution Engine](#2.2)):

1. **Input Preparation**: `ModelRunner` constructs `input_ids` and `positions` tensors.
2. **Forward Pass**: `model.forward(input_ids, positions)` computes hidden states [nanovllm/models/qwen3.py:205-212]().
3. **Logits Computation**: `model.compute_logits(hidden_states)` projects to vocabulary [nanovllm/models/qwen3.py:214-216]().
4. **Distributed Gathering**: If `tp_size > 1`, logits are gathered to rank 0.
5. **Token Sampling**: The `Sampler` selects next tokens from logits.

This separation allows the model to remain agnostic to batching, KV cache management, and distributed coordination, which are handled by the `ModelRunner` and `Context` system ([Context Management](#4.4)).

**Sources:** [nanovllm/models/qwen3.py:205-216]()

---

# Page: Qwen3 Model Architecture

# Qwen3 Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/models/qwen3.py](nanovllm/models/qwen3.py)

</details>



## Purpose and Scope

This document describes the implementation of the Qwen3 transformer model architecture in nano-vLLM. It covers the structure of `Qwen3ForCausalLM`, `Qwen3Model`, and `Qwen3DecoderLayer`, including how decoder layers are stacked, how residual connections are managed, and how the model integrates with the inference engine.

For details on specific components:
- Attention mechanism implementation: see [3.2]()
- Parallel linear layers and tensor parallelism: see [3.3]()
- MLP structure and activation functions: see [3.4]()
- Embedding and language model head: see [3.5]()
- Normalization layers: see [3.6]()
- Model execution in the engine: see [2.2]()

## Architecture Overview

The Qwen3 model follows a standard transformer decoder architecture with three main class levels:

| Class | Purpose | Location |
|-------|---------|----------|
| `Qwen3ForCausalLM` | Top-level model with language modeling head | [nanovllm/models/qwen3.py:186-216]() |
| `Qwen3Model` | Core transformer with embeddings and decoder layers | [nanovllm/models/qwen3.py:162-183]() |
| `Qwen3DecoderLayer` | Individual transformer block (attention + MLP) | [nanovllm/models/qwen3.py:120-159]() |

### Class Hierarchy Diagram

```mermaid
graph TD
    QFCLM["Qwen3ForCausalLM"]
    QM["Qwen3Model"]
    VPE["VocabParallelEmbedding<br/>(embed_tokens)"]
    Layers["nn.ModuleList<br/>(layers)"]
    Norm["RMSNorm<br/>(norm)"]
    PLMH["ParallelLMHead<br/>(lm_head)"]
    
    QDL1["Qwen3DecoderLayer[0]"]
    QDL2["Qwen3DecoderLayer[1]"]
    QDLN["Qwen3DecoderLayer[N-1]"]
    
    QA["Qwen3Attention<br/>(self_attn)"]
    QMLP["Qwen3MLP<br/>(mlp)"]
    InNorm["RMSNorm<br/>(input_layernorm)"]
    PostNorm["RMSNorm<br/>(post_attention_layernorm)"]
    
    QFCLM --> QM
    QFCLM --> PLMH
    
    QM --> VPE
    QM --> Layers
    QM --> Norm
    
    Layers --> QDL1
    Layers --> QDL2
    Layers --> QDLN
    
    QDL1 --> QA
    QDL1 --> QMLP
    QDL1 --> InNorm
    QDL1 --> PostNorm
```

**Sources:** [nanovllm/models/qwen3.py:1-216]()

## Qwen3ForCausalLM - Top-Level Model

`Qwen3ForCausalLM` is the top-level model class that wraps the core transformer (`Qwen3Model`) and adds the language modeling head (`ParallelLMHead`). This class is instantiated by the `ModelRunner` and serves as the primary interface for forward passes.

### Initialization and Configuration

The model is initialized from a `Qwen3Config` object (from Hugging Face Transformers) which specifies architecture parameters:

```python
# From nanovllm/models/qwen3.py:195-203
def __init__(
    self,
    config: Qwen3Config
) -> None:
    super().__init__()
    self.model = Qwen3Model(config)
    self.lm_head = ParallelLMHead(config.vocab_size, config.hidden_size)
    if config.tie_word_embeddings:
        self.lm_head.weight.data = self.model.embed_tokens.weight.data
```

Key features:
- **Weight Tying**: When `config.tie_word_embeddings` is `True`, the language model head shares weights with the embedding layer, reducing total parameters [nanovllm/models/qwen3.py:202-203]().
- **Vocabulary Sharding**: Both `embed_tokens` and `lm_head` use vocabulary parallelism (see [3.5]()).

### Packed Modules Mapping

The `packed_modules_mapping` class attribute defines how individual weight tensors from Hugging Face checkpoints map to merged tensors in the optimized implementation:

```python
# From nanovllm/models/qwen3.py:187-193
packed_modules_mapping = {
    "q_proj": ("qkv_proj", "q"),
    "k_proj": ("qkv_proj", "k"),
    "v_proj": ("qkv_proj", "v"),
    "gate_proj": ("gate_up_proj", 0),
    "up_proj": ("gate_up_proj", 1),
}
```

This mapping tells the weight loader (see [5.1]()) that:
- `q_proj`, `k_proj`, `v_proj` weights should be packed into `qkv_proj` [nanovllm/models/qwen3.py:188-190]().
- `gate_proj` and `up_proj` weights should be packed into `gate_up_proj` [nanovllm/models/qwen3.py:191-192]().

### Forward Pass and Logits Computation

The forward pass is split into two methods to support efficient execution:

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `forward()` | Compute hidden states through transformer | `input_ids`, `positions` | `hidden_states` |
| `compute_logits()` | Project hidden states to vocabulary | `hidden_states` | `logits` |

```python
# From nanovllm/models/qwen3.py:205-212
def forward(
    self,
    input_ids: torch.Tensor,
    positions: torch.Tensor,
) -> torch.Tensor:
    return self.model(input_ids, positions)

def compute_logits(self, hidden_states: torch.Tensor) -> torch.Tensor:
    return self.lm_head(hidden_states)
```

**Rationale for Separation**: The `ModelRunner` calls `forward()` and `compute_logits()` separately to enable sampling only the last token's logits in the decode phase, avoiding unnecessary computation for earlier tokens. See [2.2]() for execution details.

**Sources:** [nanovllm/models/qwen3.py:186-216]()

## Qwen3Model - Core Transformer

`Qwen3Model` implements the core transformer architecture, consisting of:
1. **Token Embedding Layer** (`embed_tokens`) [nanovllm/models/qwen3.py:169]()
2. **Stack of Decoder Layers** (`layers`) [nanovllm/models/qwen3.py:170]()
3. **Final Normalization** (`norm`) [nanovllm/models/qwen3.py:171]()

### Structure and Initialization

```python
# From nanovllm/models/qwen3.py:164-171
def __init__(
    self,
    config: Qwen3Config,
) -> None:
    super().__init__()
    self.embed_tokens = VocabParallelEmbedding(config.vocab_size, config.hidden_size)
    self.layers = nn.ModuleList([Qwen3DecoderLayer(config) for _ in range(config.num_hidden_layers)])
    self.norm = RMSNorm(config.hidden_size, eps=config.rms_norm_eps)
```

Configuration parameters from `Qwen3Config`:
- `vocab_size`: Size of vocabulary.
- `hidden_size`: Model dimension.
- `num_hidden_layers`: Number of decoder layers.
- `rms_norm_eps`: Epsilon for numerical stability in normalization.

### Forward Pass Flow

```mermaid
graph LR
    InputIDs["input_ids<br/>positions"]
    Embed["VocabParallelEmbedding<br/>(embed_tokens)"]
    HS0["hidden_states<br/>residual=None"]
    
    Layer0["Qwen3DecoderLayer[0]"]
    HS1["hidden_states<br/>residual"]
    Layer1["Qwen3DecoderLayer[1]"]
    HS2["hidden_states<br/>residual"]
    
    LayerN["Qwen3DecoderLayer[N-1]"]
    HSN["hidden_states<br/>residual"]
    
    FinalNorm["RMSNorm<br/>(norm)"]
    Output["hidden_states"]
    
    InputIDs --> Embed
    Embed --> HS0
    HS0 --> Layer0
    Layer0 --> HS1
    HS1 --> Layer1
    Layer1 --> HS2
    HS2 -.-> LayerN
    LayerN --> HSN
    HSN --> FinalNorm
    FinalNorm --> Output
```

The forward method implements this flow:

```python
# From nanovllm/models/qwen3.py:173-183
def forward(
    self,
    input_ids: torch.Tensor,
    positions: torch.Tensor,
) -> torch.Tensor:
    hidden_states = self.embed_tokens(input_ids)
    residual = None
    for layer in self.layers:
        hidden_states, residual = layer(positions, hidden_states, residual)
    hidden_states, _ = self.norm(hidden_states, residual)
    return hidden_states
```

**Key Design Choices**:
- **Residual Stream**: Each layer returns both updated `hidden_states` and a `residual` tensor, enabling efficient residual connection handling [nanovllm/models/qwen3.py:181]().
- **Position Encoding**: Position indices are passed separately and applied within attention layers using RoPE (see [3.2]()).
- **Final Normalization**: The final `norm` layer merges the last residual connection and normalizes the output [nanovllm/models/qwen3.py:182]().

**Sources:** [nanovllm/models/qwen3.py:162-183]()

## Qwen3DecoderLayer - Transformer Block

Each `Qwen3DecoderLayer` implements a standard transformer decoder block with pre-normalization and dual residual connections.

### Layer Structure Diagram

```mermaid
graph TB
    Input["Input:<br/>positions<br/>hidden_states<br/>residual"]
    
    subgraph "First Residual Connection"
        InNorm["RMSNorm<br/>(input_layernorm)"]
        Attn["Qwen3Attention<br/>(self_attn)"]
    end
    
    subgraph "Second Residual Connection"
        PostNorm["RMSNorm<br/>(post_attention_layernorm)"]
        MLP["Qwen3MLP<br/>(mlp)"]
    end
    
    Output["Output:<br/>hidden_states<br/>residual"]
    
    Input --> InNorm
    InNorm -->|"normalized_states"| Attn
    InNorm -->|"residual"| PostNorm
    Attn -->|"attn_output"| PostNorm
    PostNorm -->|"normalized_states"| MLP
    PostNorm -->|"residual"| Output
    MLP -->|"mlp_output"| Output
```

### Initialization

The layer initializes `Qwen3Attention`, `Qwen3MLP`, and two `RMSNorm` instances [nanovllm/models/qwen3.py:127-144]().

### Residual Connection Handling

The forward pass implements efficient residual connections using a two-state system:

```python
# From nanovllm/models/qwen3.py:146-159
def forward(
    self,
    positions: torch.Tensor,
    hidden_states: torch.Tensor,
    residual: torch.Tensor | None,
) -> tuple[torch.Tensor, torch.Tensor]:
    if residual is None:
        hidden_states, residual = self.input_layernorm(hidden_states), hidden_states
    else:
        hidden_states, residual = self.input_layernorm(hidden_states, residual)
    hidden_states = self.self_attn(positions, hidden_states)
    hidden_states, residual = self.post_attention_layernorm(hidden_states, residual)
    hidden_states = self.mlp(hidden_states)
    return hidden_states, residual
```

**Residual Connection Flow**:

| Step | Operation | `hidden_states` | `residual` |
|------|-----------|-----------------|------------|
| Input | First layer or continuing | Previous output | Previous residual or `None` |
| Line 153/155 | `input_layernorm` | Normalized input | Original input (saved) |
| Line 156 | `self_attn` | Attention output | Unchanged |
| Line 157 | `post_attention_layernorm` | Normalized (attn_out + residual) | attn_out + residual (saved) |
| Line 158 | `mlp` | MLP output | Unchanged |
| Output | Return to next layer | MLP output | Residual stream |

**Sources:** [nanovllm/models/qwen3.py:120-159]()

## Qwen3Attention and Qwen3MLP Components

### Qwen3Attention

The attention module handles:
- **QKV Projection**: Combined projection of queries, keys, values using `QKVParallelLinear` [nanovllm/models/qwen3.py:42-48]().
- **Optional QK Normalization**: When `qkv_bias=False`, normalizes Q and K separately using `RMSNorm` [nanovllm/models/qwen3.py:68-70, 82-84]().
- **Rotary Position Embeddings**: Applied via `rotary_emb` before attention [nanovllm/models/qwen3.py:85]().
- **Attention Computation**: Delegated to `Attention` class with FlashAttention [nanovllm/models/qwen3.py:86]().
- **Output Projection**: `RowParallelLinear` projects attention output back to hidden size [nanovllm/models/qwen3.py:49-53, 87]().

### Qwen3MLP

The MLP module implements a gated feedforward network:
- **Gate-Up Projection**: `MergedColumnParallelLinear` computes gate and up projections together [nanovllm/models/qwen3.py:100-104]().
- **SwiGLU Activation**: `SiluAndMul` applies the activation function [nanovllm/models/qwen3.py:111, 115]().
- **Down Projection**: `RowParallelLinear` projects back to hidden size [nanovllm/models/qwen3.py:105-109, 116]().

**Component Configuration Table**:

| Component | Input Size | Output Size | Parallel Type | Bias |
|-----------|------------|-------------|---------------|------|
| `qkv_proj` | `hidden_size` | `(num_heads + 2*num_kv_heads) * head_dim` | QKV-parallel | Optional |
| `o_proj` | `num_heads * head_dim` | `hidden_size` | Row-parallel | No |
| `gate_up_proj` | `hidden_size` | `2 * intermediate_size` | Column-parallel (merged) | No |
| `down_proj` | `intermediate_size` | `hidden_size` | Row-parallel | No |

**Sources:** [nanovllm/models/qwen3.py:14-117]()

## Engine Integration

### ModelRunner Interaction

The `ModelRunner` (see [2.2]()) interacts with `Qwen3ForCausalLM` through a two-phase execution pattern:

```mermaid
sequenceDiagram
    participant MR as ModelRunner
    participant Model as Qwen3ForCausalLM
    participant Core as Qwen3Model
    participant Head as ParallelLMHead
    
    Note over MR: Prefill or Decode Phase
    
    MR->>Model: forward(input_ids, positions)
    Model->>Core: forward(input_ids, positions)
    
    loop For each decoder layer
        Core->>Core: layer(positions, hidden_states, residual)
    end
    
    Core-->>Model: hidden_states
    Model-->>MR: hidden_states
    
    Note over MR: Select relevant tokens<br/>(last tokens in decode)
    
    MR->>Model: compute_logits(hidden_states)
    Model->>Head: forward(hidden_states)
    
    Head-->>Model: logits
    Model-->>MR: logits
```

**Sources:** [nanovllm/models/qwen3.py:1-216]()

---

# Page: Attention Mechanism

# Attention Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/layers/attention.py](nanovllm/layers/attention.py)
- [nanovllm/layers/rotary_embedding.py](nanovllm/layers/rotary_embedding.py)
- [nanovllm/models/qwen3.py](nanovllm/models/qwen3.py)

</details>



## Purpose and Scope

This document describes the attention mechanism implementation in `nano-vllm`, covering the `Attention` class [nanovllm/layers/attention.py:43-75](), RoPE (Rotary Position Embeddings) [nanovllm/layers/rotary_embedding.py:17-48](), KV cache storage via Triton kernels [nanovllm/layers/attention.py:11-31](), and integration with FlashAttention. It details the differentiation between prefill (processing prompts) and decode (generating tokens) phases and how paged KV cache is managed.

For information about how attention layers fit into the overall model architecture, see **3.1 Qwen3 Model Architecture**. For details on distributed execution, see **3.3 Linear Layers and Tensor Parallelism**.

---

## Attention Architecture Overview

The attention mechanism implements multi-head attention (MHA) or Grouped-Query Attention (GQA) with optimizations for LLM inference:

1.  **FlashAttention** integration for memory-efficient computation [nanovllm/layers/attention.py:6-6, 67-74]().
2.  **Paged KV cache** storage using Triton kernels for fast, non-contiguous writes [nanovllm/layers/attention.py:11-31]().
3.  **RoPE** (Rotary Position Embeddings) for positional information [nanovllm/layers/rotary_embedding.py:17-48]().
4.  **Dual-mode operation** distinguishing prefill and decode phases via the `Context` object [nanovllm/layers/attention.py:60, 64-74]().

**Diagram: Attention System Architecture**

```mermaid
graph TB
    subgraph "Input Processing"
        Hidden["hidden_states<br/>(num_tokens, hidden_size)"]
        Pos["positions<br/>(num_tokens,)"]
    end

    subgraph "Qwen3Attention Module"
        QKVProj["QKVParallelLinear<br/>qkv_proj"]
        RMS["RMSNorm<br/>q_norm, k_norm"]
        RoPE["RotaryEmbedding<br/>rotary_emb"]
    end

    subgraph "Attention Core"
        AttnClass["Attention<br/>nn.Module"]
        TritonKV["store_kvcache_kernel<br/>@triton.jit"]
        FlashPrefill["flash_attn_varlen_func<br/>(Prefill)"]
        FlashDecode["flash_attn_with_kvcache<br/>(Decode)"]
    end

    Hidden --> QKVProj
    QKVProj --> RMS
    RMS --> RoPE
    Pos --> RoPE
    RoPE --> AttnClass

    AttnClass --> TritonKV
    TritonKV -->|"Store"| KVCache["KV Cache Buffers"]
    
    AttnClass -->|"is_prefill=True"| FlashPrefill
    AttnClass -->|"is_prefill=False"| FlashDecode
    
    KVCache -.->|"Read"| FlashDecode
```

**Sources:** [nanovllm/models/qwen3.py:14-88](), [nanovllm/layers/attention.py:43-75]()

---

## Core Components

### Attention Class

The `Attention` class [nanovllm/layers/attention.py:43-75]() is the interface for attention computation. It maintains KV cache buffers and delegates to FlashAttention implementations based on the execution mode provided by `get_context()` [nanovllm/layers/attention.py:60]().

**Key attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `num_heads` | `int` | Number of query attention heads (local to TP rank) [nanovllm/layers/attention.py:53]() |
| `head_dim` | `int` | Dimension of each attention head [nanovllm/layers/attention.py:54]() |
| `scale` | `float` | Attention scaling factor [nanovllm/layers/attention.py:55]() |
| `num_kv_heads` | `int` | Number of KV heads (local to TP rank) [nanovllm/layers/attention.py:56]() |
| `k_cache`/`v_cache` | `torch.Tensor` | Paged KV cache buffers [nanovllm/layers/attention.py:57]() |

**Sources:** [nanovllm/layers/attention.py:43-58]()

### RoPE (Rotary Position Embeddings)

The `RotaryEmbedding` class [nanovllm/layers/rotary_embedding.py:17-48]() applies positional encoding by rotating the query and key vectors.

1.  **Initialization**: It precomputes a `cos_sin_cache` based on `max_position_embeddings` and `base` (theta) [nanovllm/layers/rotary_embedding.py:29-35]().
2.  **Forward Pass**: It uses the `positions` tensor to index into the cache [nanovllm/layers/rotary_embedding.py:44]() and applies the rotation using `apply_rotary_emb` [nanovllm/layers/rotary_embedding.py:6-14]().
3.  **Optimization**: The forward pass is decorated with `@torch.compile` [nanovllm/layers/rotary_embedding.py:37]() for kernel fusion.

**Sources:** [nanovllm/layers/rotary_embedding.py:1-60]()

### KV Cache Storage via Triton Kernel

To support paged memory, `nano-vllm` uses a Triton kernel to store KV tensors into non-contiguous physical slots.

**Diagram: KV Cache Mapping**

```mermaid
flowchart LR
    subgraph "Logical Space"
        K["Key Tensor<br/>(N, num_kv_heads, head_dim)"]
        V["Value Tensor<br/>(N, num_kv_heads, head_dim)"]
    end

    subgraph "Mapping"
        SM["slot_mapping<br/>(N,)"]
    end

    subgraph "Physical Space (GPU Memory)"
        KCache["k_cache<br/>(num_slots, D)"]
        VCache["v_cache<br/>(num_slots, D)"]
    end

    K --> SM
    V --> SM
    SM --> KCache
    SM --> VCache
```

The `store_kvcache_kernel` [nanovllm/layers/attention.py:11-31]() performs the following:
- Loads the physical `slot` for the current token from `slot_mapping_ptr` [nanovllm/layers/attention.py:22]().
- If `slot == -1`, the token is ignored [nanovllm/layers/attention.py:23]().
- Otherwise, it stores the key and value vectors into the calculated physical offset in the cache buffers [nanovllm/layers/attention.py:24-30]().

**Sources:** [nanovllm/layers/attention.py:10-41]()

---

## Prefill vs. Decode Modes

The `Attention.forward` method branches based on `context.is_prefill` [nanovllm/layers/attention.py:64]().

### Prefill Mode
Used for processing the initial prompt.
- **Function**: `flash_attn_varlen_func` [nanovllm/layers/attention.py:67]().
- **Mechanism**: Processes variable-length sequences using cumulative sequence lengths (`cu_seqlens_q`, `cu_seqlens_k`) [nanovllm/layers/attention.py:68-69]().
- **Prefix Caching**: If `context.block_tables` is present, it can read from the cache for shared prefixes [nanovllm/layers/attention.py:65-66]().

### Decode Mode
Used for generating tokens one-by-one.
- **Function**: `flash_attn_with_kvcache` [nanovllm/layers/attention.py:72]().
- **Mechanism**: The query is unsqueezed to add a sequence dimension of 1 [nanovllm/layers/attention.py:72](). It uses the `block_table` to retrieve historical KV values from the paged cache [nanovllm/layers/attention.py:73]().

**Sources:** [nanovllm/layers/attention.py:59-75]()

---

## Implementation in Qwen3

The `Qwen3Attention` module [nanovllm/models/qwen3.py:14-88]() coordinates the projections and embeddings:

1.  **Projections**: Uses `QKVParallelLinear` [nanovllm/models/qwen3.py:42-48]() to project `hidden_states` into `q`, `k`, and `v`.
2.  **Normalization**: Optionally applies `RMSNorm` to `q` and `k` if `qkv_bias` is false [nanovllm/models/qwen3.py:69-70, 82-84]().
3.  **Positional Encoding**: Calls `self.rotary_emb(positions, q, k)` [nanovllm/models/qwen3.py:85]().
4.  **Attention**: Invokes the `Attention` layer [nanovllm/models/qwen3.py:86]().
5.  **Output**: Projects the result back to `hidden_size` using `RowParallelLinear` (`o_proj`) [nanovllm/models/qwen3.py:49-53, 87]().

**Sources:** [nanovllm/models/qwen3.py:14-88]()

---

# Page: Linear Layers and Tensor Parallelism

# Linear Layers and Tensor Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/layers/linear.py](nanovllm/layers/linear.py)

</details>



## Purpose and Scope

This document describes the linear layer implementations in `nano-vllm` that enable **tensor parallelism** across multiple GPUs. Tensor parallelism is a key optimization technique that shards model weights across devices, allowing models larger than single-GPU memory to be executed efficiently by distributing the computation load.

This page covers the linear layer classes defined in [nanovllm/layers/linear.py](), their weight sharding strategies, and how they coordinate through distributed communication primitives.

**Sources:** [nanovllm/layers/linear.py:1-157]()

---

## Tensor Parallelism Overview

Tensor parallelism partitions model weights across multiple GPUs (ranks), with each rank computing on a shard of the full weight matrix. The system uses `torch.distributed` for coordination and NCCL for efficient GPU-to-GPU communication.

### Parallelism Strategies

```mermaid
graph TD
    subgraph "Input"
        X["Input Tensor<br/>shape: [batch, input_size]"]
    end
    
    subgraph "Column Parallel"
        CP["ColumnParallelLinear"]
        W0["Weight Shard 0<br/>[output_size/tp_size, input_size]"]
        W1["Weight Shard 1<br/>[output_size/tp_size, input_size]"]
        WN["Weight Shard N-1<br/>[output_size/tp_size, input_size]"]
        Y0["Output Shard 0<br/>[batch, output_size/tp_size]"]
        Y1["Output Shard 1<br/>[batch, output_size/tp_size]"]
        YN["Output Shard N-1<br/>[batch, output_size/tp_size]"]
    end
    
    subgraph "Row Parallel"
        RP["RowParallelLinear"]
        U0["Weight Shard 0<br/>[output_size, input_size/tp_size]"]
        U1["Weight Shard 1<br/>[output_size, input_size/tp_size]"]
        UN["Weight Shard N-1<br/>[output_size, input_size/tp_size]"]
        X0["Input Shard 0<br/>[batch, input_size/tp_size]"]
        X1["Input Shard 1<br/>[batch, input_size/tp_size]"]
        XN["Input Shard N-1<br/>[batch, input_size/tp_size]"]
        Z["dist.all_reduce<br/>sum across ranks"]
        Out["Output<br/>[batch, output_size]"]
    end
    
    X -->|"replicated to all ranks"| W0
    X -->|"replicated to all ranks"| W1
    X -->|"replicated to all ranks"| WN
    
    W0 --> Y0
    W1 --> Y1
    WN --> YN
    
    Y0 -.->|"NO communication<br/>outputs stay sharded"| CP
    Y1 -.-> CP
    YN -.-> CP
    
    X0 --> U0
    X1 --> U1
    XN --> UN
    
    U0 --> Z
    U1 --> Z
    UN --> Z
    
    Z --> Out
```

**Column Parallel:** Shards the output dimension (dimension 0). Each rank computes a portion of the output features. No communication is needed after the forward pass since subsequent layers (like Gated MLP or Attention) can operate on sharded inputs. [nanovllm/layers/linear.py:54-73]()

**Row Parallel:** Shards the input dimension (dimension 1). Each rank processes a portion of the input features and produces partial outputs. An `all_reduce` operation sums partial results across ranks to produce the final output. [nanovllm/layers/linear.py:131-156]()

**Sources:** [nanovllm/layers/linear.py:54-73](), [nanovllm/layers/linear.py:131-156]()

---

## Class Hierarchy

```mermaid
classDiagram
    class LinearBase {
        +int tp_dim
        +int tp_rank
        +int tp_size
        +Parameter weight
        +Parameter bias
        +__init__(input_size, output_size, bias, tp_dim)
        +forward(x) Tensor
        +weight_loader(param, loaded_weight)*
    }
    
    class ReplicatedLinear {
        +__init__(input_size, output_size, bias)
        +weight_loader(param, loaded_weight)
        +forward(x) Tensor
    }
    
    class ColumnParallelLinear {
        +__init__(input_size, output_size, bias)
        +weight_loader(param, loaded_weight)
        +forward(x) Tensor
    }
    
    class MergedColumnParallelLinear {
        +list output_sizes
        +__init__(input_size, output_sizes, bias)
        +weight_loader(param, loaded_weight, loaded_shard_id)
    }
    
    class QKVParallelLinear {
        +int head_size
        +int num_heads
        +int num_kv_heads
        +__init__(hidden_size, head_size, total_num_heads, total_num_kv_heads, bias)
        +weight_loader(param, loaded_weight, loaded_shard_id)
    }
    
    class RowParallelLinear {
        +__init__(input_size, output_size, bias)
        +weight_loader(param, loaded_weight)
        +forward(x) Tensor
    }
    
    LinearBase <|-- ReplicatedLinear
    LinearBase <|-- ColumnParallelLinear
    LinearBase <|-- RowParallelLinear
    ColumnParallelLinear <|-- MergedColumnParallelLinear
    ColumnParallelLinear <|-- QKVParallelLinear
```

All linear layers inherit from `LinearBase`, which provides common infrastructure for weight management and distributed coordination. Specialized subclasses implement different sharding strategies.

**Sources:** [nanovllm/layers/linear.py:12-157]()

---

## LinearBase - Common Infrastructure

The `LinearBase` class [nanovllm/layers/linear.py:12-34]() provides shared functionality for all parallel linear layers.

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `tp_dim` | `int \| None` | Dimension along which weights are sharded (0 for output, 1 for input). [nanovllm/layers/linear.py:22]() |
| `tp_rank` | `int` | Current process rank in the distributed group. [nanovllm/layers/linear.py:23]() |
| `tp_size` | `int` | Total number of processes (GPUs) in the distributed group. [nanovllm/layers/linear.py:24]() |
| `weight` | `Parameter` | Weight matrix, sized according to the sharding strategy. [nanovllm/layers/linear.py:25]() |
| `bias` | `Parameter \| None` | Optional bias vector. [nanovllm/layers/linear.py:28-31]() |

### Weight Loader Pattern

Each `Parameter` object has a custom `weight_loader` attribute assigned [nanovllm/layers/linear.py:26-29]():

```python
self.weight.weight_loader = self.weight_loader
```

This allows the model loading system to call the appropriate sharding logic when loading checkpoint weights. Each subclass implements its own `weight_loader` method to handle its specific sharding strategy.

**Sources:** [nanovllm/layers/linear.py:12-34]()

---

## ReplicatedLinear - No Parallelism

`ReplicatedLinear` [nanovllm/layers/linear.py:37-51]() is a standard linear layer with no tensor parallelism. Each rank maintains a complete copy of the weights.

- **Weight shape:** `[output_size, input_size]` (full size on each rank).
- **Communication:** None.
- **Weight Loader:** Simply copies the `loaded_weight` into the parameter data [nanovllm/layers/linear.py:47-48]().

**Sources:** [nanovllm/layers/linear.py:37-51]()

---

## ColumnParallelLinear - Output Dimension Sharding

`ColumnParallelLinear` [nanovllm/layers/linear.py:54-73]() shards the output dimension (dim 0) across ranks.

### Implementation Details
- **Constructor:** Divides the `output_size` by `tp_size` and sets `tp_dim` to 0 [nanovllm/layers/linear.py:62-63]().
- **Weight Loader:** Uses `narrow` to extract the specific slice of the weight matrix corresponding to the current rank [nanovllm/layers/linear.py:65-70]().
- **Forward Pass:** Executes a standard `F.linear` without any cross-rank communication [nanovllm/layers/linear.py:72-73]().

**Sources:** [nanovllm/layers/linear.py:54-73]()

---

## MergedColumnParallelLinear - Multiple Output Projections

`MergedColumnParallelLinear` [nanovllm/layers/linear.py:76-93]() is used for layers where multiple projections are packed into one weight matrix (e.g., the `gate_proj` and `up_proj` in an MLP).

### Weight Loading with Shard ID
The `weight_loader` takes a `loaded_shard_id` [nanovllm/layers/linear.py:87](). It calculates the `shard_offset` within the parameter based on the `output_sizes` list and uses `chunk` to slice the incoming `loaded_weight` by `tp_size` [nanovllm/layers/linear.py:88-93]().

**Sources:** [nanovllm/layers/linear.py:76-93]()

---

## QKVParallelLinear - Attention Projections

`QKVParallelLinear` [nanovllm/layers/linear.py:96-128]() is a specialized column-parallel layer for Query, Key, and Value projections. It is designed to handle Grouped Query Attention (GQA) where the number of KV heads may be smaller than the number of Query heads.

### Key Logic
- **Head Calculation:** It computes `num_heads` and `num_kv_heads` per rank by dividing the total counts by `tp_size` [nanovllm/layers/linear.py:109-110]().
- **Weight Loader:** Maps the `loaded_shard_id` ("q", "k", or "v") to the correct internal offset and size [nanovllm/layers/linear.py:114-126](). It then chunks the loaded weight to assign the correct rank's portion [nanovllm/layers/linear.py:127-128]().

**Sources:** [nanovllm/layers/linear.py:96-128]()

---

## RowParallelLinear - Input Dimension Sharding

`RowParallelLinear` [nanovllm/layers/linear.py:131-156]() shards the input dimension (dim 1) across ranks.

### Forward Pass and AllReduce
The forward pass computes a partial result. If `tp_size > 1`, it performs a `dist.all_reduce` to sum these partial results across all ranks [nanovllm/layers/linear.py:154-155]().

```python
def forward(self, x: torch.Tensor) -> torch.Tensor:
    y = F.linear(x, self.weight, self.bias if self.tp_rank == 0 else None)
    if self.tp_size > 1:
        dist.all_reduce(y)
    return y
```
*Note: The bias is only applied on `tp_rank == 0` to avoid double-counting during the reduction [nanovllm/layers/linear.py:153]().*

### Weight Loading
The `weight_loader` shards along dimension 1 [nanovllm/layers/linear.py:140](). It handles 1D parameters (like bias) by replicating them across all ranks [nanovllm/layers/linear.py:144-146]().

**Sources:** [nanovllm/layers/linear.py:131-156]()

---

## Communication Patterns

The system typically follows a **ColumnParallel → RowParallel** pattern to minimize communication.

```mermaid
sequenceDiagram
    participant Input
    participant Rank0_CP as "ColumnParallelLinear (Rank 0)"
    participant Rank1_CP as "ColumnParallelLinear (Rank 1)"
    participant Rank0_RP as "RowParallelLinear (Rank 0)"
    participant Rank1_RP as "RowParallelLinear (Rank 1)"
    participant NCCL as "dist.all_reduce (NCCL)"

    Input->>Rank0_CP: x (replicated)
    Input->>Rank1_CP: x (replicated)
    
    Note over Rank0_CP, Rank1_CP: Local F.linear computation
    Rank0_CP->>Rank0_RP: y_shard_0 (sharded)
    Rank1_CP->>Rank1_RP: y_shard_1 (sharded)
    
    Note over Rank0_RP, Rank1_RP: Local F.linear partial sums
    
    Rank0_RP->>NCCL: partial_sum_0
    Rank1_RP->>NCCL: partial_sum_1
    
    NCCL-->>Rank0_RP: final_sum (replicated)
    NCCL-->>Rank1_RP: final_sum (replicated)
```

1. **ColumnParallelLinear** (e.g., `qkv_proj` or `gate_up_proj`) takes a replicated input and produces sharded outputs.
2. **Intermediate Layers** (like Attention kernels or SiLU) operate on these shards locally.
3. **RowParallelLinear** (e.g., `o_proj` or `down_proj`) takes the sharded inputs and performs an `all_reduce` to produce a replicated output for the next block.

**Sources:** [nanovllm/layers/linear.py:54-156]()

---

# Page: MLP and Activation Functions

# MLP and Activation Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/layers/activation.py](nanovllm/layers/activation.py)
- [nanovllm/models/qwen3.py](nanovllm/models/qwen3.py)

</details>



## Purpose and Scope

This document describes the feedforward Multi-Layer Perceptron (MLP) components used in the Qwen3 decoder layers. The MLP implements a gated activation mechanism (SwiGLU) with tensor parallel weight sharding. This page covers the `Qwen3MLP` class, the `SiluAndMul` activation function, weight packing strategies, and how these components integrate with distributed execution.

For information about the parallel linear layer primitives used within the MLP, see [3.3 Linear Layers and Tensor Parallelism](). For the overall decoder layer architecture that contains the MLP, see [3.1 Qwen3 Model Architecture]().

## MLP Architecture Overview

The MLP block in Qwen3 implements a SwiGLU (Swish-Gated Linear Unit) architecture, which consists of three linear transformations:

1.  **Gate Projection**: Projects hidden states to intermediate dimension, used as the gating mechanism.
2.  **Up Projection**: Projects hidden states to intermediate dimension, used as the value to be gated.
3.  **Down Projection**: Projects back from intermediate dimension to hidden dimension.

These projections work together with the SiLU activation function to create a gated feedforward network that enhances model expressiveness.

### MLP Structure in Decoder Layer

```mermaid
graph TD
    Input["Input<br/>(hidden_states)<br/>[batch, hidden_size]"]
    
    subgraph "Qwen3MLP"
        GateUp["gate_up_proj<br/>MergedColumnParallelLinear<br/>Splits input:<br/>- gate: [batch, intermediate_size]<br/>- up: [batch, intermediate_size]"]
        
        Chunk["chunk(2, dim=-1)<br/>Split into gate and up"]
        
        Silu["F.silu(gate)<br/>Apply SiLU activation"]
        
        Mul["gate * up<br/>Element-wise multiply"]
        
        Down["down_proj<br/>RowParallelLinear<br/>[batch, intermediate_size]<br/>→ [batch, hidden_size]"]
    end
    
    Output["Output<br/>(hidden_states)<br/>[batch, hidden_size]"]
    
    Input --> GateUp
    GateUp --> Chunk
    Chunk --> Silu
    Chunk --> Mul
    Silu --> Mul
    Mul --> Down
    Down --> Output
```

**Sources**: [nanovllm/models/qwen3.py:91-117](), [nanovllm/layers/activation.py:6-12]()

## Qwen3MLP Implementation

The `Qwen3MLP` class located at [nanovllm/models/qwen3.py:91-117]() implements the feedforward network with gated activation. It consists of two tensor parallel layers and a custom activation function.

### Class Structure

| Component | Type | Input Dimension | Output Dimension | Tensor Parallel |
| :--- | :--- | :--- | :--- | :--- |
| `gate_up_proj` | `MergedColumnParallelLinear` | `hidden_size` | `2 * intermediate_size` | Column-wise |
| `down_proj` | `RowParallelLinear` | `intermediate_size` | `hidden_size` | Row-wise |
| `act_fn` | `SiluAndMul` | `2 * intermediate_size` | `intermediate_size` | Element-wise |

### Constructor Parameters

The `Qwen3MLP.__init__()` method [nanovllm/models/qwen3.py:93-112]() accepts:

*   **`hidden_size`**: Model hidden dimension.
*   **`intermediate_size`**: MLP intermediate dimension.
*   **`hidden_act`**: Activation function name, must be `"silu"` [nanovllm/models/qwen3.py:110]().

The constructor initializes the gate and up projections as a single merged layer for efficiency [nanovllm/models/qwen3.py:100-104]():

```python
self.gate_up_proj = MergedColumnParallelLinear(
    hidden_size,
    [intermediate_size] * 2,
    bias=False,
)
```

This merges the gate and up projections into a single weight matrix, reducing kernel launches and improving memory bandwidth utilization.

### Forward Pass

The `forward()` method [nanovllm/models/qwen3.py:113-117]() executes a three-step computation:

1.  **Gate-Up Projection**: Apply the merged column-parallel linear layer [nanovllm/models/qwen3.py:114]().
2.  **Gated Activation**: Apply `SiluAndMul` to compute `silu(gate) * up` [nanovllm/models/qwen3.py:115]().
3.  **Down Projection**: Apply row-parallel linear layer [nanovllm/models/qwen3.py:116]().

**Sources**: [nanovllm/models/qwen3.py:91-117]()

## SiluAndMul Activation Function

The `SiluAndMul` class [nanovllm/layers/activation.py:6-12]() implements the gating operation that combines SiLU (Swish) activation with element-wise multiplication. This is a key component of the SwiGLU architecture.

### Implementation Details

```mermaid
graph LR
    Input["Input Tensor<br/>[..., 2*D]"]
    
    Split["chunk(2, dim=-1)"]
    
    X["x<br/>[..., D]"]
    Y["y<br/>[..., D]"]
    
    SiLU["F.silu(x)<br/>x * sigmoid(x)"]
    
    Mul["Element-wise<br/>multiply<br/>silu(x) * y"]
    
    Output["Output<br/>[..., D]"]
    
    Input --> Split
    Split --> X
    Split --> Y
    X --> SiLU
    SiLU --> Mul
    Y --> Mul
    Mul --> Output
```

The `forward()` method [nanovllm/layers/activation.py:8-11]() is decorated with `@torch.compile`, enabling PyTorch's compilation for improved performance:

```python
@torch.compile
def forward(self, x: torch.Tensor) -> torch.Tensor:
    x, y = x.chunk(2, -1)
    return F.silu(x) * y
```

### Mathematical Definition

The SiLU function (also known as Swish) is defined as:

$$\text{SiLU}(x) = x \cdot \sigma(x) = \frac{x}{1 + e^{-x}}$$

The complete `SiluAndMul` operation for input tensor with last dimension `2D` produces:

$$\text{SiluAndMul}([x; y]) = \text{SiLU}(x) \odot y$$

where $\odot$ denotes element-wise multiplication.

**Sources**: [nanovllm/layers/activation.py:6-12]()

## Weight Packing and Loading

The MLP weights are stored in a packed format in the safetensors checkpoint files. The system uses a mapping to load the separate `gate_proj` and `up_proj` weights into the merged `gate_up_proj` layer.

### Packed Modules Mapping

The `Qwen3ForCausalLM` class defines [nanovllm/models/qwen3.py:187-193]():

```python
packed_modules_mapping = {
    "gate_proj": ("gate_up_proj", 0),
    "up_proj": ("gate_up_proj", 1),
}
```

This mapping indicates:
*   Checkpoint weight `gate_proj` → Layer `gate_up_proj`, shard index 0 [nanovllm/models/qwen3.py:191]().
*   Checkpoint weight `up_proj` → Layer `gate_up_proj`, shard index 1 [nanovllm/models/qwen3.py:192]().

### Weight Loading Process

```mermaid
graph TD
    subgraph "Checkpoint Files (.safetensors)"
        GP["gate_proj<br/>[hidden_size, intermediate_size]"]
        UP["up_proj<br/>[hidden_size, intermediate_size]"]
    end
    
    subgraph "Qwen3ForCausalLM"
        Map["packed_modules_mapping"]
    end
    
    subgraph "Model Parameters"
        GUP["gate_up_proj.weight<br/>[2*intermediate_size // tp_size, hidden_size]"]
    end
    
    GP --> Map
    UP --> Map
    Map --> GUP
```

**Sources**: [nanovllm/models/qwen3.py:187-193]()

## Tensor Parallelism Integration

The MLP layers are distributed across GPUs using tensor parallelism.

### Weight Sharding Strategy

```mermaid
graph TB
    subgraph "Rank 0 GPU"
        GU0["gate_up_proj.weight<br/>Local Shard"]
        D0["down_proj.weight<br/>Local Shard"]
    end
    
    subgraph "Rank 1 GPU"
        GU1["gate_up_proj.weight<br/>Local Shard"]
        D1["down_proj.weight<br/>Local Shard"]
    end
    
    Input["Input<br/>Replicated on all ranks"]
    
    Input --> GU0
    Input --> GU1
    
    GU0 --> Act0["SiluAndMul<br/>Local"]
    GU1 --> Act1["SiluAndMul<br/>Local"]
    
    Act0 --> D0
    Act1 --> D1
    
    D0 --> AR["All-Reduce<br/>Sum across ranks"]
    D1 --> AR
    
    AR --> Output["Output<br/>Replicated on all ranks"]
```

### Communication Pattern

| Layer | Type | Communication | Description |
| :--- | :--- | :--- | :--- |
| `gate_up_proj` | Column Parallel | None | Each rank computes partial outputs independently [nanovllm/models/qwen3.py:100-104](). |
| `act_fn` | Element-wise | None | Applied locally on each rank's partial results [nanovllm/models/qwen3.py:115](). |
| `down_proj` | Row Parallel | All-Reduce | Combines partial results via sum across all ranks [nanovllm/models/qwen3.py:105-109](). |

**Sources**: [nanovllm/models/qwen3.py:91-117]()

## Forward Pass Flow

The complete execution flow through the MLP, including tensor shapes and operations at each step:

```mermaid
graph TD
    Input["Input: hidden_states<br/>Shape: [num_tokens, hidden_size]"]
    
    GateUp["gate_up_proj.forward(x)<br/>MergedColumnParallelLinear"]
    
    GateUpOut["gate_up output<br/>Shape: [num_tokens, 2*intermediate_size//tp_size]"]
    
    ActIn["act_fn.forward(gate_up)<br/>SiluAndMul"]
    
    Chunk["x, y = x.chunk(2, -1)"]
    
    Silu["F.silu(x)"]
    
    Mul["silu_x * y"]
    
    ActOut["Activation output<br/>Shape: [num_tokens, intermediate_size//tp_size]"]
    
    Down["down_proj.forward(x)<br/>RowParallelLinear"]
    
    Output["Output: hidden_states<br/>Shape: [num_tokens, hidden_size]"]
    
    Input --> GateUp
    GateUp --> GateUpOut
    GateUpOut --> ActIn
    ActIn --> Chunk
    Chunk --> Silu
    Silu --> Mul
    Mul --> ActOut
    ActOut --> Down
    Down --> Output
```

**Sources**: [nanovllm/models/qwen3.py:113-117](), [nanovllm/layers/activation.py:9-11]()

## Integration with Decoder Layer

The MLP is instantiated within each `Qwen3DecoderLayer` [nanovllm/models/qwen3.py:138-142]() and called after the attention mechanism:

```python
self.mlp = Qwen3MLP(
    hidden_size=config.hidden_size,
    intermediate_size=config.intermediate_size,
    hidden_act=config.hidden_act,
)
```

During the decoder layer's forward pass [nanovllm/models/qwen3.py:146-159](), the MLP processes hidden states after post-attention normalization:

1.  Self-attention computation [nanovllm/models/qwen3.py:156]().
2.  Post-attention normalization [nanovllm/models/qwen3.py:157]().
3.  **MLP computation** [nanovllm/models/qwen3.py:158]().

**Sources**: [nanovllm/models/qwen3.py:120-159]()

---

# Page: Embeddings and Language Model Head

# Embeddings and Language Model Head

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/layers/embed_head.py](nanovllm/layers/embed_head.py)
- [nanovllm/models/qwen3.py](nanovllm/models/qwen3.py)

</details>



## Purpose and Scope

This document describes the embedding and language model head layers in nano-vllm, specifically the `VocabParallelEmbedding` and `ParallelLMHead` classes. These layers handle the conversion between token IDs and hidden states at the input and output boundaries of the neural network, implementing vocabulary sharding for tensor parallelism.

The embedding layer maps input token IDs to dense vector representations, while the language model head performs the inverse operation, projecting hidden states to vocabulary logits for token prediction. Both layers use distributed sharding to partition the vocabulary across multiple GPUs, enabling models with large vocabularies to fit within available memory.

**Sources:** [nanovllm/layers/embed_head.py:9-67]()

---

## VocabParallelEmbedding Architecture

### Vocabulary Sharding Strategy

The `VocabParallelEmbedding` class implements vocabulary-parallel embedding, where the embedding weight matrix is partitioned along the vocabulary dimension across tensor parallel ranks. Each rank owns a contiguous shard of the vocabulary.

```mermaid
graph TB
    subgraph "VocabParallelEmbedding_Structure"
        InputTokens["Input_Token_IDs<br/>shape:_[num_tokens]"]
        
        subgraph "Rank_0"
            VocabRange0["Vocabulary_Range<br/>vocab_start_idx:_0<br/>vocab_end_idx:_32000"]
            Weight0["self.weight<br/>shape:_[32000,_4096]"]
            Mask0["Mask:_(x_>=_0)_&_(x_<_32000)"]
            Embed0["F.embedding()"]
        end
        
        subgraph "Rank_1"
            VocabRange1["Vocabulary_Range<br/>vocab_start_idx:_32000<br/>vocab_end_idx:_64000"]
            Weight1["self.weight<br/>shape:_[32000,_4096]"]
            Mask1["Mask:_(x_>=_32000)_&_(x_<_64000)"]
            Embed1["F.embedding()"]
        end
        
        AllReduce["dist.all_reduce()<br/>Sum_embeddings_across_ranks"]
        Output["Output_Embeddings<br/>shape:_[num_tokens,_4096]"]
    end
    
    InputTokens --> Mask0
    InputTokens --> Mask1
    
    Mask0 --> Embed0
    Mask1 --> Embed1
    
    Weight0 --> Embed0
    Weight1 --> Embed1
    
    Embed0 --> AllReduce
    Embed1 --> AllReduce
    
    AllReduce --> Output
```
**Figure 1: Vocabulary Sharding Across Tensor Parallel Ranks**

The sharding configuration is determined at initialization [nanovllm/layers/embed_head.py:11-24]():

| Parameter | Description | Computation |
|-----------|-------------|-------------|
| `num_embeddings` | Total vocabulary size | From model configuration |
| `num_embeddings_per_partition` | Shard size per rank | `num_embeddings // self.tp_size` [nanovllm/layers/embed_head.py:21]() |
| `vocab_start_idx` | Start of local vocabulary range | `self.num_embeddings_per_partition * self.tp_rank` [nanovllm/layers/embed_head.py:22]() |
| `vocab_end_idx` | End of local vocabulary range (exclusive) | `self.vocab_start_idx + self.num_embeddings_per_partition` [nanovllm/layers/embed_head.py:23]() |
| `weight` | Local embedding matrix | Shape: `[num_embeddings_per_partition, embedding_dim]` [nanovllm/layers/embed_head.py:24]() |

**Sources:** [nanovllm/layers/embed_head.py:11-25]()

---

### Forward Pass with Masking

The forward pass implements a selective embedding lookup strategy. Since each rank only owns a subset of vocabulary embeddings, it must:

1. **Identify relevant tokens**: Create a boolean mask indicating which input tokens fall within the local vocabulary range [nanovllm/layers/embed_head.py:36]().
2. **Remap indices**: Subtract `vocab_start_idx` from token IDs to get local indices [nanovllm/layers/embed_head.py:37]().
3. **Compute embeddings**: Use `F.embedding` with the local weight matrix [nanovllm/layers/embed_head.py:38]().
4. **Zero out irrelevant embeddings**: Multiply by the mask to zero embeddings for tokens outside the local range [nanovllm/layers/embed_head.py:40]().
5. **Aggregate across ranks**: Use `dist.all_reduce` to sum partial embeddings from all ranks [nanovllm/layers/embed_head.py:41]().

The implementation [nanovllm/layers/embed_head.py:34-42]() ensures that out-of-range tokens contribute zero vectors after masking, which sum correctly during `all_reduce`.

**Sources:** [nanovllm/layers/embed_head.py:34-42]()

---

### Weight Loading

The `weight_loader` method handles loading pre-trained embedding weights during model initialization [nanovllm/layers/embed_head.py:27-32]():

```python
def weight_loader(self, param: nn.Parameter, loaded_weight: torch.Tensor):
    param_data = param.data
    shard_size = param_data.size(0)
    start_idx = self.tp_rank * shard_size
    loaded_weight = loaded_weight.narrow(0, start_idx, shard_size)
    param_data.copy_(loaded_weight)
```

This custom loader extracts the appropriate vocabulary shard from the full checkpoint using `torch.narrow`, copying only the slice `[start_idx:start_idx+shard_size]` to the local parameter [nanovllm/layers/embed_head.py:31-32]().

**Sources:** [nanovllm/layers/embed_head.py:25-32]()

---

## ParallelLMHead: Language Model Output Layer

### Class Structure and Inheritance

The `ParallelLMHead` class extends `VocabParallelEmbedding` to implement the final projection layer that computes vocabulary logits [nanovllm/layers/embed_head.py:45-54]():

```python
class ParallelLMHead(VocabParallelEmbedding):
    def __init__(self, num_embeddings: int, embedding_dim: int, bias: bool = False):
        assert not bias
        super().__init__(num_embeddings, embedding_dim)
```

By inheriting from `VocabParallelEmbedding`, `ParallelLMHead` reuses the same weight sharding logic and weight matrix, enabling weight tying [nanovllm/models/qwen3.py:202-203]().

**Sources:** [nanovllm/layers/embed_head.py:45-54](), [nanovllm/models/qwen3.py:201-203]()

---

### Forward Pass: Logits Computation

The `ParallelLMHead.forward` method computes vocabulary logits with context-aware token selection and distributed gathering.

```mermaid
graph TB
    Input["Hidden_States<br/>shape:_[num_tokens,_hidden_dim]"]
    
    CheckPhase{"Context:<br/>is_prefill?"}
    
    SelectLast["Select_Last_Tokens<br/>last_indices_=_context.cu_seqlens_q[1:]_-_1<br/>x_=_x[last_indices]"]
    UseAll["Use_All_Tokens<br/>(Decode_mode)"]
    
    LinearProj["Linear_Projection<br/>logits_=_F.linear(x,_self.weight)"]
    
    CheckTP{"tp_size_>_1?"}
    
    GatherRank0["Rank_0:<br/>dist.gather(logits,_all_logits,_0)"]
    GatherOther["Ranks_1+:<br/>dist.gather(logits,_None,_0)"]
    
    ConcatRank0["Rank_0:<br/>logits_=_torch.cat(all_logits,_-1)"]
    
    Input --> CheckPhase
    CheckPhase -- "True" --> SelectLast
    CheckPhase -- "False" --> UseAll
    
    SelectLast --> LinearProj
    UseAll --> LinearProj
    
    LinearProj --> CheckTP
    CheckTP -- "True" --> GatherRank0
    CheckTP -- "True" --> GatherOther
    
    GatherRank0 --> ConcatRank0
```
**Figure 2: ParallelLMHead Forward Pass Flow**

#### 1. Prefill Token Selection
During prefill, only the last token of each sequence is needed for prediction. The LM head uses the global `Context` to extract these indices [nanovllm/layers/embed_head.py:57-60]():

```python
context = get_context()
if context.is_prefill:
    last_indices = context.cu_seqlens_q[1:] - 1
    x = x[last_indices].contiguous()
```

#### 2. Distributed Logits Gathering
In tensor parallel mode, each rank computes partial logits over its vocabulary shard. The LM head gathers these to rank 0 [nanovllm/layers/embed_head.py:62-65]():

```python
if self.tp_size > 1:
    all_logits = [torch.empty_like(logits) for _ in range(self.tp_size)] if self.tp_rank == 0 else None
    dist.gather(logits, all_logits, 0)
    logits = torch.cat(all_logits, -1) if self.tp_rank == 0 else None
```

Only rank 0 holds the complete logits tensor after gathering, as it is the rank responsible for sampling.

**Sources:** [nanovllm/layers/embed_head.py:56-66](), [nanovllm/utils/context.py:6]()

---

## Weight Tying

Weight tying is implemented in `Qwen3ForCausalLM` by assigning the embedding weight data to the LM head weight data if `config.tie_word_embeddings` is enabled [nanovllm/models/qwen3.py:202-203]():

```python
if config.tie_word_embeddings:
    self.lm_head.weight.data = self.model.embed_tokens.weight.data
```

This ensures both the `VocabParallelEmbedding` in `Qwen3Model` [nanovllm/models/qwen3.py:169]() and the `ParallelLMHead` [nanovllm/models/qwen3.py:201]() share the same underlying memory.

**Sources:** [nanovllm/models/qwen3.py:169-203]()

---

## Integration and Data Flow

The following diagram bridges the Natural Language Space (Tokens) to the Code Entity Space.

```mermaid
graph LR
    Tokens["Input_Tokens"] --> Embed["VocabParallelEmbedding<br/>nanovllm/layers/embed_head.py"]
    Embed --> Decoder["Qwen3DecoderLayer<br/>nanovllm/models/qwen3.py"]
    Decoder --> Head["ParallelLMHead<br/>nanovllm/layers/embed_head.py"]
    Head --> Sampler["Sampler<br/>nanovllm/model_executor/sampler.py"]
    
    subgraph "Weight_Management"
        WL["weight_loader<br/>nanovllm/layers/embed_head.py:27"]
        WL -.->|"Loads_Shards"| Embed
        WL -.->|"Loads_Shards"| Head
    end
    
    subgraph "Runtime_Context"
        CTX["Context<br/>nanovllm/utils/context.py"]
        CTX -.->|"is_prefill"| Head
        CTX -.->|"cu_seqlens_q"| Head
    end
```
**Figure 3: System Component Integration**

**Sources:** [nanovllm/layers/embed_head.py:1-67](), [nanovllm/models/qwen3.py:162-203](), [nanovllm/utils/context.py:1-10]()

---

# Page: Normalization Layers

# Normalization Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/layers/layernorm.py](nanovllm/layers/layernorm.py)
- [nanovllm/models/qwen3.py](nanovllm/models/qwen3.py)

</details>



## Purpose and Scope

This document covers the normalization layer implementations in `nano-vllm`, specifically the `RMSNorm` (Root Mean Square Normalization) module. RMSNorm is a critical component of the Qwen3 architecture, used to stabilize hidden states across decoder layers. This page details the implementation in `nanovllm/layers/layernorm.py`, its integration with residual connections, and optimizations via `torch.compile`.

**Sources**: [nanovllm/layers/layernorm.py:1-51](), [nanovllm/models/qwen3.py:120-184]()

---

## RMSNorm Overview

The codebase implements Root Mean Square Normalization (RMSNorm) as the primary normalization mechanism. Unlike standard LayerNorm, RMSNorm does not perform mean-centering, which reduces computational overhead while maintaining similar performance characteristics for large-scale language models.

The `RMSNorm` class in [nanovllm/layers/layernorm.py:5-51]() provides a unified interface for both standalone normalization and fused residual-add normalization.

### Key Features
- **Fused Residual Support**: Combines `x = x + residual` and `norm(x)` to reduce memory round-trips [nanovllm/layers/layernorm.py:29-40]().
- **Torch Compile Optimization**: Methods are decorated with `@torch.compile` to trigger kernel fusion [nanovllm/layers/layernorm.py:16, 28]().
- **Numerical Stability**: Internal calculations are performed in `float32` regardless of input precision [nanovllm/layers/layernorm.py:22, 35]().

**Sources**: [nanovllm/layers/layernorm.py:16-40]()

---

## Mathematical Formulation

RMSNorm scales the input tensor $x$ by the reciprocal of its root mean square:

$$ \text{RMS}(x) = \frac{x}{\sqrt{\text{mean}(x^2) + \epsilon}} \cdot \gamma $$

Where:
- $x$ is the input hidden state.
- $\epsilon$ (epsilon) is a small constant for numerical stability (default `1e-6`) [nanovllm/layers/layernorm.py:10, 13]().
- $\gamma$ (gamma) is the learnable `weight` parameter [nanovllm/layers/layernorm.py:14]().

In the fused variant `add_rms_forward` [nanovllm/layers/layernorm.py:29-40](), the operation becomes:
1. $x_{new} = x + residual$ [nanovllm/layers/layernorm.py:35]()
2. $\text{Output} = \text{RMS}(x_{new})$ [nanovllm/layers/layernorm.py:37-39]()
3. Return $(\text{Output}, x_{new})$ [nanovllm/layers/layernorm.py:40]()

**Sources**: [nanovllm/layers/layernorm.py:22-25](), [nanovllm/layers/layernorm.py:35-39]()

---

## Class Structure and Logic Flow

The following diagram maps the `RMSNorm` class structure and its internal logic paths.

```mermaid
classDiagram
    class RMSNorm {
        +float eps
        +nn.Parameter weight
        +forward(x, residual)
        +rms_forward(x)
        +add_rms_forward(x, residual)
    }

    RMSNorm : +__init__(hidden_size, eps)
    RMSNorm : +forward(torch.Tensor x, torch.Tensor residual)
    
    note for RMSNorm "Optimized with @torch.compile\nlocated in nanovllm/layers/layernorm.py"
```

### Data Flow: Natural Language to Code Entity

This diagram bridges the conceptual "Normalization with Residual" to the specific code entities in `nanovllm`.

```mermaid
flowchart TD
    subgraph "Natural Language Concept"
        A["Input Hidden States"]
        B["Residual Connection"]
        C["RMS Normalization"]
    end

    subgraph "Code Entity Space (nanovllm)"
        direction LR
        E["RMSNorm.forward()"]
        F["add_rms_forward()"]
        G["rms_forward()"]
        H["x.float().add_(residual.float())"]
        I["x.pow(2).mean()"]
    end

    A --> E
    B --> E
    E -- "residual is NOT None" --> F
    E -- "residual is None" --> G
    F --> H
    H --> I
    G --> I

    style E stroke-width:2px
    style F stroke-width:2px
```

**Sources**: [nanovllm/layers/layernorm.py:5-51]()

---

## Implementation Details

### Standalone Normalization (`rms_forward`)
The `rms_forward` method [nanovllm/layers/layernorm.py:17-26]() handles cases where no residual addition is required (e.g., the final model norm or Q/K normalization in some attention variants).

1. **Cast to Float**: Converts input to `float32` for precision [nanovllm/layers/layernorm.py:22]().
2. **Variance**: Calculates `mean(x^2)` over the last dimension [nanovllm/layers/layernorm.py:23]().
3. **Normalize**: Multiplies by `rsqrt(var + eps)` in-place [nanovllm/layers/layernorm.py:24]().
4. **Scale**: Casts back to original dtype and applies learnable `weight` [nanovllm/layers/layernorm.py:25]().

### Fused Residual Normalization (`add_rms_forward`)
The `add_rms_forward` method [nanovllm/layers/layernorm.py:29-40]() is the primary path used within decoder layers to minimize memory access.

- **Addition**: Performs `x + residual` in `float32` [nanovllm/layers/layernorm.py:35]().
- **Residual Update**: Saves the sum as the new `residual` to be returned to the caller [nanovllm/layers/layernorm.py:36]().
- **Normalization**: Proceeds with standard RMS calculation on the summed result [nanovllm/layers/layernorm.py:37-39]().

**Sources**: [nanovllm/layers/layernorm.py:17-40]()

---

## Integration in Qwen3 Architecture

The `RMSNorm` module is instantiated multiple times within the model hierarchy.

### Decoder Layer Integration
In `Qwen3DecoderLayer`, two instances are used to wrap the Attention and MLP blocks:
- `input_layernorm`: Normalizes the input before the self-attention mechanism [nanovllm/models/qwen3.py:143]().
- `post_attention_layernorm`: Normalizes the output of the attention block before the MLP [nanovllm/models/qwen3.py:144]().

In the `forward` pass of the decoder layer [nanovllm/models/qwen3.py:146-159](), the residual is passed through the norm layers to update both the hidden states and the residual stream.

### Model-Level Integration
- **Final Norm**: A global `self.norm` instance in `Qwen3Model` normalizes the final hidden states before the LM head [nanovllm/models/qwen3.py:171, 182]().
- **Q/K Norm**: `Qwen3Attention` uses `RMSNorm` instances (`q_norm`, `k_norm`) to normalize Query and Key tensors if `qkv_bias` is disabled [nanovllm/models/qwen3.py:69-70, 83-84]().

**Sources**: [nanovllm/models/qwen3.py:69-70](), [nanovllm/models/qwen3.py:83-84](), [nanovllm/models/qwen3.py:143-144](), [nanovllm/models/qwen3.py:152-157](), [nanovllm/models/qwen3.py:171]()

---

## Optimization via torch.compile

The use of the `@torch.compile` decorator on `rms_forward` [nanovllm/layers/layernorm.py:16]() and `add_rms_forward` [nanovllm/layers/layernorm.py:28]() is a key performance feature of `nano-vllm`.

| Optimization Target | Mechanism | Benefit |
| :--- | :--- | :--- |
| **Kernel Fusion** | `torch.compile` fuses addition, mean, and multiplication. | Reduces GPU memory bandwidth bottlenecks. |
| **In-place Operations** | Use of `.mul_()` and `.add_()`. | Minimizes temporary tensor allocations [nanovllm/layers/layernorm.py:24, 35](). |
| **Precision Management** | Explicit `.float()` and `.to(orig_dtype)`. | Ensures stability in `bfloat16` regimes while optimizing throughput [nanovllm/layers/layernorm.py:22, 25, 35, 39](). |

**Sources**: [nanovllm/layers/layernorm.py:16-40]()

---

# Page: Configuration and State Management

# Configuration and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/config.py](nanovllm/config.py)
- [nanovllm/engine/sequence.py](nanovllm/engine/sequence.py)
- [nanovllm/sampling_params.py](nanovllm/sampling_params.py)
- [nanovllm/utils/context.py](nanovllm/utils/context.py)

</details>



This document provides an overview of how nano-vllm manages configuration and runtime state across its components. The system uses a combination of static configuration (model parameters, resource limits), dynamic sequence state (token generation progress), sampling parameters (generation behavior), and execution context (shared runtime information).

For detailed information about specific components:
- **Configuration System**: Detail the `Config` dataclass, its parameters, validation logic, and integration with Hugging Face configs. See [Configuration System](#4.1).
- **Sequence Management**: Explain the `Sequence` class, `SequenceStatus` lifecycle, block tables, and how sequences track their state. See [Sequence Management](#4.2).
- **Sampling Parameters and Token Selection**: Document `SamplingParams` configuration and the Sampler implementation. See [Sampling Parameters and Token Selection](#4.3).
- **Context Management**: Explain the global `Context` utility for propagating runtime parameters across components. See [Context Management](#4.4).

## Configuration and State Components

Nano-vllm's configuration and state management system consists of four primary components:

| Component | Purpose | Lifecycle | Primary Location |
|-----------|---------|-----------|------------------|
| `Config` | Static system configuration (model path, batch limits, memory settings, tensor parallelism) | Created at initialization, immutable throughout execution | [nanovllm/config.py:7-18]() |
| `Sequence` | Per-request state tracking (token IDs, generation progress, KV cache mappings) | Created when request starts, exists until completion | [nanovllm/engine/sequence.py:14-31]() |
| `SamplingParams` | Per-request generation parameters (temperature, max_tokens, stop conditions) | Created with request, attached to `Sequence` | [nanovllm/sampling_params.py:5-8]() |
| `Context` | Global runtime execution state (prefill/decode mode, attention metadata, slot mappings) | Set before each model execution step, reset after completion | [nanovllm/utils/context.py:6-14]() |

Sources: [nanovllm/config.py:1-26](), [nanovllm/engine/sequence.py:1-83](), [nanovllm/sampling_params.py:1-12](), [nanovllm/utils/context.py:1-28]()

## System Configuration Architecture

```mermaid
graph TB
    subgraph "Initialization Time"
        UserConfig["User Configuration<br/>model path, tp_size,<br/>memory limits"]
        ConfigClass["Config dataclass<br/>nanovllm/config.py"]
        HFConfig["AutoConfig.from_pretrained<br/>model architecture params"]
        
        UserConfig --> ConfigClass
        ConfigClass --> HFConfig
        ConfigClass --> Validation["__post_init__ validation<br/>- Directory exists<br/>- Block size divisible by 256<br/>- TP size in 1-8<br/>- Max model len check"]
    end
    
    subgraph "Config Distribution"
        Validation --> LLMEngine["LLMEngine<br/>receives config"]
        Validation --> Scheduler["Scheduler<br/>extracts batch limits"]
        Validation --> BlockManager["BlockManager<br/>extracts cache params"]
        Validation --> ModelRunner["ModelRunner<br/>extracts TP, model path"]
    end
    
    subgraph "Key Config Parameters"
        BatchLimits["max_num_seqs: 512<br/>max_num_batched_tokens: 16384"]
        MemoryParams["gpu_memory_utilization: 0.9<br/>kvcache_block_size: 256<br/>num_kvcache_blocks: -1 (auto)"]
        TPParams["tensor_parallel_size: 1-8"]
        ModelParams["max_model_len: 4096<br/>eos token ID<br/>enforce_eager: false"]
    end
    
    Scheduler --> BatchLimits
    BlockManager --> MemoryParams
    ModelRunner --> TPParams
    LLMEngine --> ModelParams
```

**Diagram: Configuration Initialization and Distribution Flow**

The `Config` dataclass serves as the central configuration authority. At initialization, it accepts user-specified parameters, loads the Hugging Face model configuration via `AutoConfig.from_pretrained`, and performs validation in `__post_init__` [nanovllm/config.py:20-26](). The validated configuration is then distributed to all engine components.

Sources: [nanovllm/config.py:1-26]()

## Runtime State Management

```mermaid
graph LR
    subgraph "Request Creation"
        Prompt["User Prompt"]
        TokenIDs["Tokenized IDs"]
        SP["SamplingParams<br/>temperature<br/>max_tokens<br/>ignore_eos"]
        
        Prompt --> TokenIDs
        TokenIDs --> SeqCreation
        SP --> SeqCreation
        SeqCreation["Sequence(token_ids,<br/>sampling_params)"]
    end
    
    subgraph "Sequence State"
        SeqCreation --> SeqObj["Sequence Object<br/>- token_ids: list[int]<br/>- status: SequenceStatus<br/>- block_table: list[int]<br/>- num_cached_tokens: int"]
        
        StatusEnum["SequenceStatus Enum<br/>WAITING<br/>RUNNING<br/>FINISHED"]
        SeqObj --> StatusEnum
    end
    
    subgraph "Execution Context"
        SeqObj --> CtxBuild["Context Building<br/>ModelRunner.prepare_*"]
        CtxBuild --> SetCtx["set_context()<br/>is_prefill, cu_seqlens,<br/>slot_mapping, block_tables"]
        SetCtx --> CtxObj["Global _CONTEXT<br/>accessible via get_context()"]
        
        CtxObj --> ModelExec["Model Execution<br/>Attention layers read context"]
        ModelExec --> ResetCtx["reset_context()"]
    end
    
    subgraph "State Updates"
        ResetCtx --> PostProcess["Scheduler.postprocess<br/>seq.append_token(token_id)"]
        PostProcess --> StatusUpdate["Update status if finished"]
    end
    
    StatusUpdate -.->|"Next iteration"| CtxBuild
```

**Diagram: Runtime State Lifecycle**

Runtime state flows through three layers. **Sequence State** tracks per-request progress including token IDs and KV cache block mappings [nanovllm/engine/sequence.py:14-31](). **Execution Context** provides shared metadata for model execution—before each forward pass, the system builds context parameters and calls `set_context()` to populate the global `_CONTEXT` variable [nanovllm/utils/context.py:21-23](). Model layers access this context via `get_context()`. **State Updates** occur after execution when new tokens are appended to sequences [nanovllm/engine/sequence.py:66-69]().

Sources: [nanovllm/engine/sequence.py:1-83](), [nanovllm/utils/context.py:1-28]()

## Configuration Parameter Reference

The `Config` dataclass [nanovllm/config.py:7-18]() contains the following parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `model` | `str` | Required | Path to model directory |
| `max_num_batched_tokens` | `int` | 16384 | Maximum total tokens in a batch |
| `max_num_seqs` | `int` | 512 | Maximum number of sequences in a batch |
| `max_model_len` | `int` | 4096 | Maximum sequence length |
| `gpu_memory_utilization` | `float` | 0.9 | Fraction of GPU memory for KV cache |
| `tensor_parallel_size` | `int` | 1 | Number of GPUs for tensor parallelism (1-8) |
| `enforce_eager` | `bool` | False | Disable CUDA graph optimization |
| `kvcache_block_size` | `int` | 256 | Tokens per KV cache block (must be multiple of 256) |

**Validation Rules** (enforced in `__post_init__`):
- Model directory must exist [nanovllm/config.py:21]().
- `kvcache_block_size` must be divisible by 256 [nanovllm/config.py:22]().
- `tensor_parallel_size` must be between 1 and 8 [nanovllm/config.py:23]().
- `max_model_len` is capped by model's `max_position_embeddings` [nanovllm/config.py:25]().

Sources: [nanovllm/config.py:1-26]()

## Context Management System

The `Context` dataclass provides a mechanism for propagating execution metadata across model layers without passing parameters through every function call.

```mermaid
graph TB
    subgraph "Context Fields - nanovllm/utils/context.py"
        CtxDC["Context dataclass"]
        
        PhaseFlag["is_prefill: bool<br/>Distinguishes prefill vs decode"]
        AttentionMeta["Attention Metadata<br/>cu_seqlens_q: Tensor<br/>cu_seqlens_k: Tensor"]
        CacheMeta["KV Cache Metadata<br/>slot_mapping: Tensor<br/>block_tables: Tensor"]
        
        CtxDC --> PhaseFlag
        CtxDC --> AttentionMeta
        CtxDC --> CacheMeta
    end
    
    subgraph "Global State"
        GlobalVar["_CONTEXT: Context<br/>Module-level variable"]
    end
    
    subgraph "Access Functions"
        GetFn["get_context() -> Context"]
        SetFn["set_context(...)"]
        ResetFn["reset_context()"]
    end
    
    CtxDC --> GlobalVar
    GlobalVar --> GetFn
    GlobalVar --> SetFn
    GlobalVar --> ResetFn
```

**Diagram: Context Management Implementation**

The context system uses a module-level `_CONTEXT` variable [nanovllm/utils/context.py:16]() that holds a `Context` instance. Three functions provide access: `get_context()` returns the current context [nanovllm/utils/context.py:18](), `set_context()` updates it with new values [nanovllm/utils/context.py:21](), and `reset_context()` clears it [nanovllm/utils/context.py:25]().

Sources: [nanovllm/utils/context.py:1-28]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/config.py](nanovllm/config.py)

</details>



The Configuration System provides a centralized `Config` dataclass that manages all runtime parameters for nano-vllm inference. It integrates with Hugging Face's `AutoConfig` to load model-specific settings and implements validation logic to ensure parameter consistency across batching limits, memory utilization, tensor parallelism, and KV cache management.

For information about sequence-specific parameters and sampling configuration, see page 4.3.

## Config Dataclass Overview

The `Config` dataclass in `nanovllm/config.py` serves as the single source of truth for all inference engine parameters. It is a Python dataclass decorated with `@dataclass(slots=True)` that combines explicit user parameters with auto-loaded Hugging Face model configurations.

**Config Dataclass Structure**
```mermaid
graph TB
    Config["Config (nanovllm/config.py:7)"]
    
    subgraph "Model Parameters"
        model["model: str<br/>(required)"]
        hf_config["hf_config: AutoConfig | None<br/>= None"]
        eos["eos: int<br/>= -1"]
        max_model_len["max_model_len: int<br/>= 4096"]
    end
    
    subgraph "Batching Parameters"
        max_num_batched_tokens["max_num_batched_tokens: int<br/>= 16384"]
        max_num_seqs["max_num_seqs: int<br/>= 512"]
    end
    
    subgraph "Memory Parameters"
        gpu_memory_utilization["gpu_memory_utilization: float<br/>= 0.9"]
        kvcache_block_size["kvcache_block_size: int<br/>= 256"]
        num_kvcache_blocks["num_kvcache_blocks: int<br/>= -1"]
    end
    
    subgraph "Distributed Parameters"
        tensor_parallel_size["tensor_parallel_size: int<br/>= 1"]
    end
    
    subgraph "Performance Parameters"
        enforce_eager["enforce_eager: bool<br/>= False"]
    end
    
    post_init["__post_init__() (nanovllm/config.py:20)<br/>Validation Logic"]
    
    Config --> model
    Config --> hf_config
    Config --> eos
    Config --> max_model_len
    Config --> max_num_batched_tokens
    Config --> max_num_seqs
    Config --> gpu_memory_utilization
    Config --> kvcache_block_size
    Config --> num_kvcache_blocks
    Config --> tensor_parallel_size
    Config --> enforce_eager
    Config --> post_init
```

Sources: [nanovllm/config.py:6-18]()

## Configuration Parameters

The `Config` dataclass defines parameters organized into five functional categories:

### Model Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | *Required* | Path to model directory containing Hugging Face model files |
| `hf_config` | `AutoConfig \| None` | `None` | Hugging Face model config (auto-populated in `__post_init__`) |
| `eos` | `int` | `-1` | End-of-sequence token ID (typically auto-detected from model) |
| `max_model_len` | `int` | `4096` | Maximum sequence length, capped by `hf_config.max_position_embeddings` |

### Batching Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_num_batched_tokens` | `int` | `16384` | Maximum tokens processed in a single batch iteration |
| `max_num_seqs` | `int` | `512` | Maximum number of concurrent sequences in a batch |

### Memory Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `gpu_memory_utilization` | `float` | `0.9` | Fraction of GPU memory to allocate (0.0-1.0) |
| `kvcache_block_size` | `int` | `256` | Number of tokens per KV cache block (must be divisible by 256) |
| `num_kvcache_blocks` | `int` | `-1` | Total KV cache blocks (-1 for auto-calculation based on GPU memory) |

### Distributed Computing Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tensor_parallel_size` | `int` | `1` | Number of GPUs for tensor parallelism (range: 1-8) |

### Performance Optimization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enforce_eager` | `bool` | `False` | If `True`, disable CUDA graph optimization for debugging |

Sources: [nanovllm/config.py:7-18]()

## Parameter Relationships

Several parameters have interdependencies that are enforced during validation:

**Parameter Constraint Relationships**
```mermaid
graph LR
    subgraph "User-Specified"
        model["model"]
        max_model_len["max_model_len"]
        max_num_batched_tokens["max_num_batched_tokens"]
        kvcache_block_size["kvcache_block_size"]
        tensor_parallel_size["tensor_parallel_size"]
    end
    
    subgraph "Auto-Loaded"
        hf_config["hf_config (AutoConfig)"]
        max_position_embeddings["max_position_embeddings"]
    end
    
    subgraph "Constraints"
        constraint1["max_model_len ≤ max_position_embeddings"]
        constraint2["max_num_batched_tokens ≥ max_model_len"]
        constraint3["kvcache_block_size % 256 == 0"]
        constraint4["1 ≤ tensor_parallel_size ≤ 8"]
        constraint5["os.path.isdir(model) == True"]
    end
    
    model --> hf_config
    hf_config --> max_position_embeddings
    max_position_embeddings --> constraint1
    max_model_len --> constraint1
    max_model_len --> constraint2
    max_num_batched_tokens --> constraint2
    kvcache_block_size --> constraint3
    tensor_parallel_size --> constraint4
    model --> constraint5
```

Sources: [nanovllm/config.py:20-26]()

## Validation Logic

The `Config` dataclass implements validation in its `__post_init__` method [nanovllm/config.py:20](), which executes automatically after the dataclass is instantiated. This method performs validation checks and integrates with Hugging Face model configuration.

**Validation Flow in `__post_init__`**
```mermaid
flowchart TD
    Start["__post_init__ invoked (nanovllm/config.py:20)"]
    
    Check1["assert os.path.isdir(self.model) (nanovllm/config.py:21)"]
    Err1["AssertionError:<br/>Model directory does not exist"]
    
    Check2["assert self.kvcache_block_size % 256 == 0 (nanovllm/config.py:22)"]
    Err2["AssertionError:<br/>Block size not divisible by 256"]
    
    Check3["assert 1 <= self.tensor_parallel_size <= 8 (nanovllm/config.py:23)"]
    Err3["AssertionError:<br/>Tensor parallel size out of range"]
    
    LoadHF["self.hf_config = AutoConfig.from_pretrained(self.model) (nanovllm/config.py:24)"]
    
    CapLen["self.max_model_len = min(<br/>self.max_model_len,<br/>self.hf_config.max_position_embeddings) (nanovllm/config.py:25)"]
    
    Check4["assert self.max_num_batched_tokens >= self.max_model_len (nanovllm/config.py:26)"]
    Err4["AssertionError:<br/>Batch token capacity insufficient"]
    
    Done["Validation complete"]
    
    Start --> Check1
    Check1 -->|Fail| Err1
    Check1 -->|Pass| Check2
    Check2 -->|Fail| Err2
    Check2 -->|Pass| Check3
    Check3 -->|Fail| Err3
    Check3 -->|Pass| LoadHF
    LoadHF --> CapLen
    CapLen --> Check4
    Check4 -->|Fail| Err4
    Check4 -->|Pass| Done
```

Sources: [nanovllm/config.py:20-26]()

### Validation Details

#### 1. Model Directory Validation
```python
assert os.path.isdir(self.model)
```
Verifies that the `model` parameter points to an existing directory. This directory should contain Hugging Face model files including `config.json`, model weights, and tokenizer files.

**Location**: [nanovllm/config.py:21]()

#### 2. KV Cache Block Size Alignment
```python
assert self.kvcache_block_size % 256 == 0
```
Ensures the KV cache block size is a multiple of 256 tokens. This constraint is required for memory alignment and efficient GPU memory access patterns. The default value of 256 is already compliant.

**Location**: [nanovllm/config.py:22]()

#### 3. Tensor Parallel Size Range
```python
assert 1 <= self.tensor_parallel_size <= 8
```
Restricts tensor parallelism to 1-8 GPUs. The upper limit of 8 is an implementation constraint based on typical multi-GPU configurations. Single GPU inference uses `tensor_parallel_size=1`.

**Location**: [nanovllm/config.py:23]()

#### 4. Hugging Face Configuration Loading
```python
self.hf_config = AutoConfig.from_pretrained(self.model)
```
Loads the model's Hugging Face configuration from the model directory. The `AutoConfig.from_pretrained()` method reads `config.json` and instantiates the appropriate config class. This config provides model-specific parameters like `max_position_embeddings`, `hidden_size`, `num_attention_heads`, etc.

**Location**: [nanovllm/config.py:24]()

#### 5. Model Length Capping
```python
self.max_model_len = min(self.max_model_len, self.hf_config.max_position_embeddings)
```
Caps `max_model_len` to the model's maximum positional embedding size. If a user specifies `max_model_len=8192` but the model only supports 4096 positions, this constraint ensures the config respects the model's architectural limit.

**Location**: [nanovllm/config.py:25]()

#### 6. Batch Capacity Validation
```python
assert self.max_num_batched_tokens >= self.max_model_len
```
Ensures that the maximum batch token capacity can accommodate at least one full-length sequence. This prevents configuration errors where `max_num_batched_tokens` is set too low to process any single sequence.

**Location**: [nanovllm/config.py:26]()

Sources: [nanovllm/config.py:20-26]()

## System Integration

The Configuration System integrates with multiple components throughout the nano-vllm architecture:

```mermaid
graph LR
    subgraph "Configuration Sources"
        config_py["config.py"]
        hf_config["HuggingFace AutoConfig"]
    end
    
    subgraph "Config Instance"
        config_obj["Config (nanovllm/config.py:7)"]
    end
    
    subgraph "Consuming Components"
        llm_engine["LLMEngine"]
        model_runner["ModelRunner"]
        block_manager["BlockManager"]
        scheduler["Scheduler"]
    end
    
    config_py --> config_obj
    hf_config --> config_obj
    
    config_obj --> llm_engine
    config_obj --> model_runner
    config_obj --> block_manager
    config_obj --> scheduler
```

The configuration flows through the system hierarchy:
- **LLMEngine**: Uses configuration for engine initialization and coordination.
- **ModelRunner**: Consumes tensor parallel and memory utilization settings.
- **BlockManager**: Uses KV cache block configuration for memory allocation.
- **Scheduler**: Applies sequence and batch limits for request management.

Sources: [nanovllm/config.py:6-26]()

---

# Page: Sequence Management

# Sequence Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/engine/sequence.py](nanovllm/engine/sequence.py)

</details>



## Purpose and Scope

This document describes the `Sequence` system in nano-vllm, which is the fundamental data structure for tracking individual text generation requests throughout their lifecycle. A `Sequence` object encapsulates all state needed to process a request: token IDs (both prompt and generated), KV cache block mappings, sampling parameters, and lifecycle status.

For information about how sequences are scheduled and batched for execution, see [Scheduler - Request Management](). For details on how the physical KV cache blocks are allocated and managed, see [BlockManager - Memory Management](). For sampling configuration, see [Sampling Parameters and Token Selection]().

Sources: [nanovllm/engine/sequence.py:1-84]()

---

## Overview

The `Sequence` class serves as the state container for each text generation request. It tracks:

- **Token IDs**: Both the original prompt tokens and generated completion tokens.
- **Block Table**: Logical-to-physical mapping for KV cache storage.
- **Status**: Lifecycle state (`WAITING`, `RUNNING`, `FINISHED`).
- **Sampling Configuration**: Temperature, `max_tokens`, and EOS handling.
- **Cached Token Count**: Number of tokens with valid KV cache entries.

Each sequence is assigned a unique ID and progresses through distinct lifecycle states as it is processed by the scheduler and model runner.

Sources: [nanovllm/engine/sequence.py:14-31]()

---

## Sequence Class Structure

### Core Attributes

The `Sequence` class maintains the following core state:

| Attribute | Type | Description |
|-----------|------|-------------|
| `seq_id` | `int` | Unique identifier assigned from global `itertools.count` [nanovllm/engine/sequence.py:16-19]() |
| `status` | `SequenceStatus` | Current lifecycle state (WAITING, RUNNING, FINISHED) [nanovllm/engine/sequence.py:20]() |
| `token_ids` | `list[int]` | Complete list of token IDs (prompt + completion) [nanovllm/engine/sequence.py:21]() |
| `last_token` | `int` | Most recently added token ID (optimization for decode phase) [nanovllm/engine/sequence.py:22]() |
| `num_tokens` | `int` | Total number of tokens in sequence [nanovllm/engine/sequence.py:23]() |
| `num_prompt_tokens` | `int` | Number of tokens in original prompt (immutable) [nanovllm/engine/sequence.py:24]() |
| `num_cached_tokens` | `int` | Tokens that don't need prefill (prefix caching) [nanovllm/engine/sequence.py:25]() |
| `num_scheduled_tokens` | `int` | Tokens currently scheduled for processing [nanovllm/engine/sequence.py:26]() |
| `is_prefill` | `bool` | Flag indicating if the sequence is in prefill phase [nanovllm/engine/sequence.py:27]() |
| `block_table` | `list[int]` | Mapping from logical block index to physical block ID [nanovllm/engine/sequence.py:28]() |
| `temperature` | `float` | Sampling temperature from `SamplingParams` [nanovllm/engine/sequence.py:29]() |
| `max_tokens` | `int` | Maximum completion tokens to generate [nanovllm/engine/sequence.py:30]() |
| `ignore_eos` | `bool` | Whether to ignore EOS tokens during generation [nanovllm/engine/sequence.py:31]() |

Sources: [nanovllm/engine/sequence.py:14-31]()

### Class Diagram

```mermaid
classDiagram
    class SequenceStatus {
        <<enumeration>>
        WAITING
        RUNNING
        FINISHED
    }
    
    class Sequence {
        +int seq_id
        +SequenceStatus status
        +list~int~ token_ids
        +int last_token
        +int num_tokens
        +int num_prompt_tokens
        +int num_cached_tokens
        +int num_scheduled_tokens
        +bool is_prefill
        +list~int~ block_table
        +float temperature
        +int max_tokens
        +bool ignore_eos
        
        +__init__(token_ids, sampling_params)
        +append_token(token_id)
        +block(i) list~int~
        
        +is_finished bool
        +num_completion_tokens int
        +prompt_token_ids list~int~
        +completion_token_ids list~int~
        +num_blocks int
        +last_block_num_tokens int
    }
    
    class SamplingParams {
        +float temperature
        +int max_tokens
        +bool ignore_eos
    }
    
    Sequence --> SequenceStatus : "status"
    Sequence --> SamplingParams : "initialized from"
```

Sources: [nanovllm/engine/sequence.py:8-31]()

---

## Sequence Lifecycle States

### SequenceStatus Enumeration

Sequences progress through three distinct states defined by the `SequenceStatus` enum:

| State | Value | Description |
|-------|-------|-------------|
| `WAITING` | `auto()` | Newly created, queued for prefill phase, awaiting KV cache allocation. |
| `RUNNING` | `auto()` | Actively processing (either prefilling prompt or decoding tokens). |
| `FINISHED` | `auto()` | Generation complete (EOS token or max_tokens reached). |

Sources: [nanovllm/engine/sequence.py:8-11]()

### State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> WAITING : "Sequence.__init__()"
    
    WAITING --> RUNNING : "Scheduler.schedule()"
    
    state RUNNING {
        [*] --> Prefill : "is_prefill == True"
        Prefill --> Decode : "is_prefill set to False"
        Decode --> Decode : "append_token()"
    }
    
    RUNNING --> FINISHED : "is_finished == True"
    
    FINISHED --> [*] : "Cleanup"
    
    note right of WAITING
        "block_table: []"
        "num_cached_tokens: 0"
    end note
    
    note right of RUNNING
        "block_table: [physical_ids]"
        "num_cached_tokens: increasing"
    end note
```

Sources: [nanovllm/engine/sequence.py:8-11, 20, 27, 39-41]()

---

## Token Management

### Token ID Tracking

The `Sequence` class distinguishes between **prompt tokens** (input) and **completion tokens** (generated output):

```mermaid
graph LR
    subgraph "token_ids_list"
        P1["Prompt Token 1"]
        P2["Prompt Token 2"]
        PN["Prompt Token N"]
        C1["Completion Token 1"]
        CM["Completion Token M"]
    end
    
    PP["prompt_token_ids"] -.-> P1
    PP -.-> PN
    
    CP["completion_token_ids"] -.-> C1
    CP -.-> CM
    
    LT["last_token"] -.-> CM
```

Sources: [nanovllm/engine/sequence.py:21-24, 48-53]()

### Token Accounting Properties

The `Sequence` class provides computed properties for token management:

| Property | Calculation | Purpose |
|----------|-------------|---------|
| `num_completion_tokens` | `self.num_tokens - self.num_prompt_tokens` | Count of generated tokens [nanovllm/engine/sequence.py:44-45]() |
| `prompt_token_ids` | `self.token_ids[:self.num_prompt_tokens]` | Original input tokens [nanovllm/engine/sequence.py:48-49]() |
| `completion_token_ids` | `self.token_ids[self.num_prompt_tokens:]` | Generated output tokens [nanovllm/engine/sequence.py:52-53]() |

The `append_token()` method updates state when a new token is generated:
```python
def append_token(self, token_id: int):
    self.token_ids.append(token_id)
    self.last_token = token_id
    self.num_tokens += 1
```
Sources: [nanovllm/engine/sequence.py:67-70]()

---

## Block Table and KV Cache Mapping

### Block Organization

The KV cache system uses a **paged memory model** with a fixed `block_size` (default: 256) [nanovllm/engine/sequence.py:15]().

```mermaid
graph TB
    subgraph "Sequence_Logical_View"
        S["Sequence (650 tokens)"]
        BT["block_table: [3, 7, 12]"]
    end
    
    subgraph "Logical_Blocks"
        T0["Block 0 (0-255)"]
        T1["Block 1 (256-511)"]
        T2["Block 2 (512-649)"]
    end
    
    subgraph "Physical_KV_Cache"
        B3["Physical Block 3"]
        B7["Physical Block 7"]
        B12["Physical Block 12"]
    end
    
    S --> BT
    BT --> T0
    BT --> T1
    BT --> T2
    
    T0 -.-> B3
    T1 -.-> B7
    T2 -.-> B12
```

Sources: [nanovllm/engine/sequence.py:15, 28, 56-65]()

### Block Calculation Properties

| Property | Formula | Description |
|----------|---------|-------------|
| `num_blocks` | `(self.num_tokens + self.block_size - 1) // self.block_size` | Total blocks needed [nanovllm/engine/sequence.py:56-57]() |
| `last_block_num_tokens` | `self.num_tokens - (self.num_blocks - 1) * self.block_size` | Tokens in the last block [nanovllm/engine/sequence.py:60-61]() |

The `block(i)` method returns the specific token IDs belonging to logical block `i`:
```python
def block(self, i):
    assert 0 <= i < self.num_blocks
    return self.token_ids[i*self.block_size: (i+1)*self.block_size]
```
Sources: [nanovllm/engine/sequence.py:63-65]()

---

## Serialization and IPC Optimization

### Custom State Management

The `Sequence` class implements `__getstate__` and `__setstate__` to optimize inter-process communication (IPC) for tensor parallelism. 

When a sequence is in the **decode phase** (already processed the initial prompt), the full `token_ids` list is omitted from serialization to save bandwidth. Instead, only the `last_token` is transmitted, as the workers already have the preceding tokens in their KV caches.

```python
def __getstate__(self):
    last_state = self.last_token if not self.is_prefill else self.token_ids
    return (self.num_tokens, self.num_prompt_tokens, self.num_cached_tokens, self.num_scheduled_tokens, self.block_table, last_state)

def __setstate__(self, state):
    self.num_tokens, self.num_prompt_tokens, self.num_cached_tokens, self.num_scheduled_tokens, self.block_table, last_state = state
    if isinstance(last_state, list):
        self.token_ids = last_state
        self.last_token = self.token_ids[-1]
    else:
        self.token_ids = []
        self.last_token = last_state
```

Sources: [nanovllm/engine/sequence.py:72-84]()

### IPC Data Flow

```mermaid
graph TD
    subgraph "Main_Process_Rank_0"
        S1["Sequence Object"]
        GS["__getstate__"]
    end
    
    subgraph "Worker_Process_Rank_N"
        SS["__setstate__"]
        S2["Sequence Proxy"]
    end
    
    S1 --> GS
    GS -- "Serialized Tuple" --> SS
    SS --> S2
    
    note bottom of GS
        "Optimization: Only sends last_token"
        "during decode phase (is_prefill=False)"
    end note
```

Sources: [nanovllm/engine/sequence.py:72-84]()

---

# Page: Sampling Parameters and Token Selection

# Sampling Parameters and Token Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/layers/sampler.py](nanovllm/layers/sampler.py)
- [nanovllm/sampling_params.py](nanovllm/sampling_params.py)
- [nanovllm/utils/context.py](nanovllm/utils/context.py)

</details>



## Purpose and Scope

This document describes how nano-vllm configures token generation behavior through `SamplingParams` and performs token selection through the `Sampler` implementation. These components control the stochastic nature of text generation, determining which tokens are selected from the model's output probability distributions.

**Scope**: This page covers the user-facing generation configuration (`SamplingParams`) and the internal token selection mechanism (`Sampler`) featuring temperature scaling and Gumbel-Max sampling.

---

## SamplingParams Configuration

The `SamplingParams` dataclass provides user-configurable parameters that control text generation behavior. It is passed alongside prompts during request creation and persists with each sequence throughout its lifecycle.

### Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `temperature` | `float` | `1.0` | Controls randomness in token selection. Lower values make output more deterministic, higher values increase diversity. |
| `max_tokens` | `int` | `64` | Maximum number of tokens to generate per sequence. |
| `ignore_eos` | `bool` | `False` | If `True`, generation continues even after producing an end-of-sequence token, until `max_tokens` is reached. |

**Sources**: [nanovllm/sampling_params.py:5-9]()

### Validation Logic

The `SamplingParams` class enforces constraints during initialization through its `__post_init__` method:

```python
def __post_init__(self):
    assert self.temperature > 1e-10, "greedy sampling is not permitted"
```

This constraint prevents `temperature=0.0` (pure greedy decoding), requiring users to use near-zero values (e.g., `1e-5`) instead. This design choice ensures that the sampling implementation always follows a consistent stochastic path using the Gumbel-Max approach without needing special-case branching for greedy logic.

**Sources**: [nanovllm/sampling_params.py:10-11]()

---

## Token Selection Process

Token selection occurs after the model produces logits (unnormalized log-probabilities) for the next token position. The process transforms these logits into discrete token IDs through temperature scaling and stochastic sampling.

### Pipeline Integration

The following diagram bridges the high-level generation flow to the specific code entities involved in token selection.

```mermaid
sequenceDiagram
    participant MR as "ModelRunner"
    participant PH as "ParallelLMHead"
    participant S as "Sampler"
    participant C as "Context"

    MR->>PH: "forward(hidden_states)"
    PH-->>MR: "logits [batch, vocab_size]"
    
    Note over MR: "Extract temperatures from<br/>SamplingParams in batch"
    
    MR->>S: "forward(logits, temperatures)"
    
    Note over S: "1. Scale by temperature"
    Note over S: "2. Softmax"
    Note over S: "3. Gumbel-Max Sampling"
    
    S-->>MR: "sample_tokens [batch]"
    
    MR->>C: "Update context/state"
```

**Diagram: Token Selection Pipeline.** This diagram shows the interaction between the `ModelRunner`, the `ParallelLMHead` (which produces logits), and the `Sampler` which performs the final selection.

**Sources**: [nanovllm/layers/sampler.py:5-12](), [nanovllm/utils/context.py:5-15]()

---

## Sampler Implementation

The `Sampler` class implements efficient stochastic token selection using temperature scaling and the Gumbel-Max trick. The implementation is optimized with `torch.compile` for kernel fusion and fast execution.

### Architecture

The `Sampler` is a stateless `nn.Module` that performs a single forward operation. It has no learnable parameters and serves purely as a computational utility within the `ModelRunner`.

**Sources**: [nanovllm/layers/sampler.py:5-7]()

### Forward Pass Logic

The `forward` method implements three sequential transformations:

**1. Temperature Scaling**
```python
logits = logits.float().div_(temperatures.unsqueeze(dim=1))
```
- **Float conversion**: `logits.float()` ensures numerical stability by converting to FP32 before division, regardless of the model's internal precision (e.g., BF16). [nanovllm/layers/sampler.py:9-9]()
- **Broadcasting**: The `temperatures` tensor (shape `[batch]`) is unsqueezed to `[batch, 1]` to divide the logits (shape `[batch, vocab]`) element-wise. [nanovllm/layers/sampler.py:9-9]()
- **Effect**: Lower temperatures sharpen the distribution (making the highest logit much more likely), while higher temperatures flatten it.

**2. Softmax Normalization**
```python
probs = torch.softmax(logits, dim=-1)
```
- Converts scaled logits to a probability distribution over the vocabulary. [nanovllm/layers/sampler.py:10-10]()

**3. Gumbel-Max Sampling**
```python
sample_tokens = probs.div_(torch.empty_like(probs).exponential_(1).clamp_min_(1e-10)).argmax(dim=-1)
```
- **Mechanism**: Instead of standard multinomial sampling, nano-vllm uses the Gumbel-Max trick.
- **Implementation**: It generates exponential noise using `exponential_(1)`, clamps it to avoid division by zero, and divides the probabilities by this noise before taking the `argmax`. [nanovllm/layers/sampler.py:11-11]()
- **Advantage**: This approach is highly efficient on GPUs and integrates seamlessly with `torch.compile`. [nanovllm/layers/sampler.py:7-7]()

**Sources**: [nanovllm/layers/sampler.py:8-12]()

### Detailed Data Flow

The following diagram maps the mathematical operations to the specific PyTorch functions used in the `Sampler.forward` method.

```mermaid
flowchart TD
    subgraph InputSpace["Input Tensors"]
        L["logits: torch.Tensor"]
        T["temperatures: torch.Tensor"]
    end

    subgraph SamplerLogic["Sampler.forward() [@torch.compile]"]
        F["logits.float()"]
        U["temperatures.unsqueeze(dim=1)"]
        D1["div_ (Scaling)"]
        SM["torch.softmax(dim=-1)"]
        
        subgraph Gumbel["Gumbel-Max Logic"]
            E["torch.empty_like(probs).exponential_(1)"]
            C["clamp_min_(1e-10)"]
            D2["probs.div_ (Noise Application)"]
            AM["argmax(dim=-1)"]
        end
    end

    L --> F
    T --> U
    F --> D1
    U --> D1
    D1 --> SM
    SM --> E
    E --> C
    C --> D2
    SM --> D2
    D2 --> AM
    AM --> Out["sample_tokens"]
```

**Diagram: Sampler Internal Data Flow.** This diagram traces how `logits` and `temperatures` are transformed into `sample_tokens` using in-place operations and Gumbel-Max sampling.

**Sources**: [nanovllm/layers/sampler.py:8-12]()

---

## Summary of Components

| Component | Code Entity | Role |
|:---|:---|:---|
| **Configuration** | `SamplingParams` | Holds `temperature`, `max_tokens`, and `ignore_eos` settings for a sequence. |
| **Execution** | `Sampler.forward` | Executes the mathematical sampling logic (Temperature + Gumbel-Max). |
| **Optimization** | `@torch.compile` | Applied to the `Sampler.forward` to optimize the sequence of tensor operations. |
| **State Propagation** | `Context` | Holds runtime metadata that might influence the generation environment. |

**Sources**: [nanovllm/sampling_params.py:5-9](), [nanovllm/layers/sampler.py:5-12](), [nanovllm/utils/context.py:5-15]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/sampling_params.py](nanovllm/sampling_params.py)
- [nanovllm/utils/context.py](nanovllm/utils/context.py)

</details>



## Purpose and Scope

This document explains the global `Context` utility system used in nano-vLLM for propagating runtime execution parameters across components during model inference. The `Context` acts as a centralized state holder that carries metadata about the current execution phase, sequence organization, and KV cache mappings.

For information about the sequence lifecycle and status management, see [4.2 Sequence Management](). For details on the scheduler that prepares execution batches, see [2.3 Scheduler - Request Management](). For the model execution engine that sets and consumes context, see [2.2 ModelRunner - Distributed Execution Engine]().

**Sources**: [nanovllm/utils/context.py:1-28]()

---

## Overview

The context management system solves a key architectural challenge: many model components (attention layers, KV cache operations, normalization layers) need access to shared execution metadata, but explicitly passing these parameters through every function call would create unwieldy interfaces. Instead, nano-vLLM uses a global `Context` object that components can access on-demand.

The context distinguishes between two execution modes:
- **Prefill mode**: Processing multiple tokens per sequence (entire prompts or prompt chunks).
- **Decode mode**: Processing exactly one token per sequence (autoregressive generation).

Each mode requires different metadata structures, which the context encapsulates in a unified interface.

**Sources**: [nanovllm/utils/context.py:5-15](), [nanovllm/utils/context.py:21-23]()

---

## Context Data Structure

The `Context` class is a dataclass using `slots=True` for memory efficiency, containing eight fields that describe the current execution batch.

### Diagram: Context Data Structure (Code Entity Space)

```mermaid
classDiagram
    class Context {
        +bool is_prefill
        +Tensor cu_seqlens_q
        +Tensor cu_seqlens_k
        +int max_seqlen_q
        +int max_seqlen_k
        +Tensor slot_mapping
        +Tensor context_lens
        +Tensor block_tables
    }
    
    class GlobalState {
        <<Singleton>>
        +"_CONTEXT" Context
        +get_context() Context
        +set_context(...) void
        +reset_context() void
    }

    GlobalState o-- Context : "manages"
```

**Sources**: [nanovllm/utils/context.py:5-28]()

### Field Descriptions

| Field | Type | Purpose | Used In |
|-------|------|---------|---------|
| `is_prefill` | `bool` | Execution mode flag: `True` for prefill, `False` for decode. [nanovllm/utils/context.py:7]() | All components to branch behavior. |
| `cu_seqlens_q` | `torch.Tensor` | Cumulative query sequence lengths for FlashAttention. [nanovllm/utils/context.py:8]() | Prefill mode attention. |
| `cu_seqlens_k` | `torch.Tensor` | Cumulative key/value sequence lengths for FlashAttention. [nanovllm/utils/context.py:9]() | Prefill mode attention. |
| `max_seqlen_q` | `int` | Maximum query sequence length in the current batch. [nanovllm/utils/context.py:10]() | Prefill mode attention. |
| `max_seqlen_k` | `int` | Maximum key/value sequence length in the current batch. [nanovllm/utils/context.py:11]() | Prefill mode attention. |
| `slot_mapping` | `torch.Tensor` | Maps token positions to physical KV cache slots. [nanovllm/utils/context.py:12]() | Triton paged attention kernels. |
| `context_lens` | `torch.Tensor` | Number of tokens already in the KV cache per sequence. [nanovllm/utils/context.py:13]() | Decode mode attention. |
| `block_tables` | `torch.Tensor` | Physical block IDs for each sequence's KV cache. [nanovllm/utils/context.py:14]() | Triton paged attention kernels. |

**Sources**: [nanovllm/utils/context.py:5-15]()

---

## Global Context Pattern

The context management system implements a module-level singleton pattern to provide global access within a single process (typically one process per GPU rank).

### Implementation Details

1. **`get_context()`**: Returns the current global `_CONTEXT` instance. Components call this to read execution parameters. [nanovllm/utils/context.py:18-19]()
2. **`set_context(...)`**: Replaces the global `_CONTEXT` with a new `Context` instance containing the provided parameters. [nanovllm/utils/context.py:21-23]()
3. **`reset_context()`**: Resets `_CONTEXT` to a default empty state. [nanovllm/utils/context.py:25-27]()

**Design Rationale**: The singleton pattern avoids threading context through deeply nested function calls (e.g., from `Model.forward` down to `Attention.forward` and custom kernels). This is safe because nano-vLLM processes one batch at a time in a single-threaded execution loop within each GPU process.

**Sources**: [nanovllm/utils/context.py:16-27]()

---

## Context Lifecycle

The context follows a strict lifecycle within each iteration of the generation loop, managed by the `ModelRunner`.

### Diagram: Context Lifecycle Flow (System Interaction)

```mermaid
sequenceDiagram
    participant MR as "ModelRunner"
    participant Ctx as "nanovllm.utils.context"
    participant Model as "Qwen3ForCausalLM"
    participant Attn as "Qwen3Attention"
    
    Note over MR: "Prepare batch metadata"
    MR->>Ctx: "set_context(is_prefill, cu_seqlens, slot_mapping, ...)"
    
    MR->>Model: "forward(input_ids, positions)"
    
    Model->>Attn: "forward(...)"
    Attn->>Ctx: "get_context()"
    Ctx-->>Attn: "context_obj"
    
    Note over Attn: "If context_obj.is_prefill:"<br/>"Use flash_attn_varlen"<br/>"Else:"<br/>"Use paged_attention"
    
    MR->>Ctx: "reset_context()"
    Note over Ctx: "_CONTEXT = Context()"
```

**Sources**: [nanovllm/utils/context.py:18-27]()

### Lifecycle Stages

1. **Preparation**: `ModelRunner` prepares execution metadata based on scheduled sequences. It calculates cumulative sequence lengths for prefill or context lengths for decode.
2. **Context Setting**: `ModelRunner` calls `set_context()` with all prepared metadata before invoking the model's `forward` method. [nanovllm/utils/context.py:21-23]()
3. **Model Execution**: Model layers access context via `get_context()`. Attention layers read the execution mode to select between `flash_attn_varlen_func` (prefill) and Triton `paged_attention` (decode). [nanovllm/utils/context.py:18-19]()
4. **Context Reset**: `ModelRunner` calls `reset_context()` after the forward pass and before sampling to clear stale metadata. [nanovllm/utils/context.py:25-27]()

**Sources**: [nanovllm/utils/context.py:21-27]()

---

## Prefill vs Decode Context

The context structure is populated differently depending on the execution phase:

### Context Comparison Table

| Aspect | Prefill Mode | Decode Mode |
|--------|--------------|-------------|
| **`is_prefill`** | `True` | `False` |
| **`cu_seqlens_q`** | Cumulative uncached token counts | `None` |
| **`cu_seqlens_k`** | Cumulative total token counts (cached + uncached) | `None` |
| **`slot_mapping`** | Shape: `[total_uncached_tokens]` | Shape: `[num_sequences]` |
| **`context_lens`** | `None` | Shape: `[num_sequences]` |
| **`block_tables`** | Mapping for all blocks in the batch | Mapping for all blocks in the batch |

**Sources**: [nanovllm/utils/context.py:5-15]()

### Prefill Mode Details
In prefill mode, `cu_seqlens_q` and `cu_seqlens_k` are used to handle variable-length sequences in a packed batch. `slot_mapping` [nanovllm/utils/context.py:12]() provides the exact physical memory locations in the KV cache where the new keys and values should be stored for every token in the prompt.

### Decode Mode Details
In decode mode, `context_lens` [nanovllm/utils/context.py:13]() tells the attention kernel how many tokens are already present in the KV cache for each sequence. `slot_mapping` contains only one slot per sequence, representing the destination for the single new token being generated.

**Sources**: [nanovllm/utils/context.py:7-14]()

---

## Thread Safety and Concurrency

The global context pattern is safe in nano-vLLM's execution model due to the following constraints:

1. **Single-threaded execution within each rank**: Each GPU process runs a sequential generation loop. Only one batch executes at a time, so no concurrent context access occurs within a process.
2. **Process Isolation**: Each tensor parallel rank maintains its own separate Python process with isolated global state.
3. **Clear Lifecycle Boundaries**: Context is set immediately before model execution and reset immediately after via `reset_context()`. [nanovllm/utils/context.py:25-27]()

**Sources**: [nanovllm/utils/context.py:16-17]()

---

# Page: Utilities and Infrastructure

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/__init__.py](nanovllm/__init__.py)
- [nanovllm/utils/loader.py](nanovllm/utils/loader.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page documents the utility functions and infrastructure components that support the core nano-vLLM system. The primary focus is on **model loading and weight management**, which handles loading pre-trained models from disk using the `safetensors` format and managing complex weight structures through custom loading mechanisms. It also covers the foundational project requirements, dependency management, and build system.

For details on the specific loading implementation, see [Model Loading and Weight Management](#5.1). For information on dependencies and project organization, see [Project Structure and Dependencies](#5.2).

---

## Overview

The utilities and infrastructure layer provides the necessary glue to transform static weight files into a functional, distributed model.

| Category | Purpose | Key Components |
|----------|---------|----------------|
| **Model Loading** | Load pre-trained weights from disk | `load_model`, `default_weight_loader` [nanovllm/utils/loader.py:8-12]() |
| **Weight Management** | Handle complex weight structures | `packed_modules_mapping`, per-parameter `weight_loader` [nanovllm/utils/loader.py:13-28]() |
| **Package Initialization** | Expose public API | `__init__.py` exports [nanovllm/__init__.py:1-2]() |
| **Project Infrastructure** | Define build and dependencies | `pyproject.toml` [pyproject.toml:1-28]() |

The infrastructure is designed to be lightweight, relying on standard libraries like `torch` and `safetensors` while providing hooks for the complex sharding required by tensor parallelism.

**Sources**: [nanovllm/utils/loader.py:8-28](), [nanovllm/__init__.py:1-2](), [pyproject.toml:1-28]()

---

## Model Loading Architecture

The model loading system uses a flexible, extensible architecture that supports both simple parameter copying and complex weight transformations (e.g., sharding QKV weights).

### Loading Flow

The `load_model` function iterates through `safetensors` files and maps checkpoint keys to model parameters. It uses a `packed_modules_mapping` defined on the model to handle cases where a single weight file entry maps to a specific shard of a model parameter.

```mermaid
flowchart TD
    Start["load_model(model, path)"] --> GetMapping["Retrieve model.packed_modules_mapping"]
    GetMapping --> GlobFiles["glob(path/*.safetensors)"]
    
    GlobFiles --> OpenFile["safe_open(file, 'pt', 'cpu')"]
    
    OpenFile --> IterWeights["For each weight_name in f.keys()"]
    
    IterWeights --> CheckPacked{"Is weight_name in<br/>packed_modules_mapping?"}
    
    CheckPacked -->|Yes| UnpackLogic["Extract (v, shard_id) from mapping"]
    UnpackLogic --> ReplaceKey["param_name = weight_name.replace(k, v)"]
    ReplaceKey --> GetParam1["param = model.get_parameter(param_name)"]
    GetParam1 --> GetLoader1["weight_loader = param.weight_loader"]
    GetLoader1 --> CallLoader1["weight_loader(param, tensor, shard_id)"]
    
    CheckPacked -->|No| GetParam2["param = model.get_parameter(weight_name)"]
    GetParam2 --> GetLoader2["weight_loader = getattr(param, 'weight_loader', default_weight_loader)"]
    GetLoader2 --> CallLoader2["weight_loader(param, tensor)"]
    
    CallLoader1 --> NextWeight{"More weights?"}
    CallLoader2 --> NextWeight
    
    NextWeight -->|Yes| IterWeights
    NextWeight -->|No| NextFile{"More files?"}
    NextFile -->|Yes| OpenFile
    NextFile -->|No| End["Model loaded"]
```

**Sources**: [nanovllm/utils/loader.py:12-28]()

For details on how specific shards are handled during this process, see [Model Loading and Weight Management](#5.1).

---

## Project Infrastructure and Dependencies

The project is structured as a standard Python package using `setuptools`. It targets modern Python environments (>=3.10) and requires several high-performance libraries for LLM inference.

### Core Dependencies

The system relies on a specific stack of libraries to achieve high-performance inference:

| Dependency | Purpose | Version Requirement |
|------------|---------|---------------------|
| `torch` | Primary compute and tensor framework | `>=2.4.0` [pyproject.toml:15]() |
| `triton` | Custom GPU kernels for KV cache and attention | `>=3.0.0` [pyproject.toml:16]() |
| `transformers` | Tokenization and configuration management | `>=4.51.0` [pyproject.toml:17]() |
| `flash-attn` | High-performance attention implementation | (Latest) [pyproject.toml:18]() |
| `xxhash` | Fast hashing for prefix caching | (Latest) [pyproject.toml:19]() |

### Codebase Organization

The codebase is organized into functional modules exposed through a central entry point in `nanovllm/__init__.py`.

```mermaid
graph TD
    subgraph "Public API Entry"
        Init["nanovllm/__init__.py"]
    end
    
    subgraph "Core Components"
        LLM["nanovllm/llm.py"]
        SP["nanovllm/sampling_params.py"]
    end
    
    subgraph "Infrastructure"
        Loader["nanovllm/utils/loader.py"]
        Config["pyproject.toml"]
    end
    
    Init --> LLM
    Init --> SP
    LLM -.-> Loader
    Config -.-> Init
```

**Sources**: [nanovllm/__init__.py:1-2](), [pyproject.toml:25-27]()

For a full breakdown of the file structure and build requirements, see [Project Structure and Dependencies](#5.2).

---

## Integration with Core Systems

The utilities layer integrates with the broader nano-vLLM architecture by providing the weights that the `ModelRunner` executes. The `LLM` class serves as the primary entry point for users, which internally utilizes these utilities.

```mermaid
flowchart TB
    subgraph "Natural Language Space (API)"
        User["User Script"]
        LLMClass["LLM class"]
    end
    
    subgraph "Code Entity Space (Infrastructure)"
        LoadFn["load_model()"]
        SafeT["safetensors.safe_open"]
        PMM["packed_modules_mapping"]
        DWL["default_weight_loader"]
    end
    
    User -->|"Instantiates"| LLMClass
    LLMClass -->|"Calls"| LoadFn
    LoadFn -->|"Reads"| SafeT
    LoadFn -->|"Checks"| PMM
    LoadFn -->|"Executes"| DWL
    DWL -->|"Copies data to"| Param["nn.Parameter"]
```

**Sources**: [nanovllm/utils/loader.py:8-28](), [nanovllm/__init__.py:1-2]()

---

## Child Pages

- [Model Loading and Weight Management](#5.1) — Document the `load_model` function, `safetensors` format handling, `packed_modules_mapping` for complex weight structures, and custom `weight_loader` functions.
- [Project Structure and Dependencies](#5.2) — Document the project structure, dependency requirements (`torch`, `triton`, `transformers`, `flash-attn`, `xxhash`), build system, and licensing.

---

# Page: Model Loading and Weight Management

# Model Loading and Weight Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/__init__.py](nanovllm/__init__.py)
- [nanovllm/utils/loader.py](nanovllm/utils/loader.py)

</details>



## Purpose and Scope

This document describes the model loading system in nano-vLLM, which handles reading pre-trained weights from disk and distributing them across tensor parallel ranks. The system uses the `safetensors` format for efficient loading and implements a flexible weight loader mechanism that allows each layer type to customize how its weights are loaded and sharded.

---

## Weight Loading Pipeline

The model loading system is centered around the `load_model` function in [nanovllm/utils/loader.py:12-29](), which orchestrates the entire loading process. The function iterates through safetensors files in the model directory, extracts weight tensors, and dispatches them to the appropriate parameters using custom weight loader functions.

### Loading Process Flow

Model Loading Control Flow: `load_model`
```mermaid
flowchart TD
    Start["load_model(model, path)"] --> GetMapping["Get model.packed_modules_mapping"]
    GetMapping --> GlobFiles["glob(path/*.safetensors)"]
    
    GlobFiles --> ForEachFile{"For each file"}
    ForEachFile -->|Done| End["Model weights loaded"]
    ForEachFile -->|Next file| OpenFile["safe_open(file, 'pt', 'cpu')"]
    
    OpenFile --> ForEachWeight{"For each weight_name"}
    ForEachWeight -->|Done| ForEachFile
    ForEachWeight -->|Next weight| CheckPacked{"weight_name in packed_modules_mapping?"}
    
    CheckPacked -->|Yes| ResolvePacked["v, shard_id = mapping[k]<br/>param_name = weight_name.replace(k, v)"]
    CheckPacked -->|No| DirectParam["param = model.get_parameter(weight_name)"]
    
    ResolvePacked --> GetPackedParam["param = model.get_parameter(param_name)"]
    GetPackedParam --> GetPackedLoader["weight_loader = getattr(param, 'weight_loader')"]
    GetPackedLoader --> CallPackedLoader["weight_loader(param, f.get_tensor(weight_name), shard_id)"]
    
    DirectParam --> GetLoader{"param has weight_loader?"}
    GetLoader -->|Yes| CallCustomLoader["weight_loader(param, f.get_tensor(weight_name))"]
    GetLoader -->|No| CallDefaultLoader["default_weight_loader(param, f.get_tensor(weight_name))"]
    
    CallPackedLoader --> ForEachWeight
    CallCustomLoader --> ForEachWeight
    CallDefaultLoader --> ForEachWeight
```

**Sources:** [nanovllm/utils/loader.py:12-29]()

---

## Safetensors Format

Nano-vLLM uses the `safetensors` format for weight storage, which provides safe, fast loading of PyTorch tensors. The loading process uses `safe_open` from the `safetensors` library to memory-map weight files and extract tensors on-demand [nanovllm/utils/loader.py:15-16]().

Key characteristics of the safetensors loading:
- Tensors are loaded to CPU memory initially (`"cpu"` device) [nanovllm/utils/loader.py:15]().
- Memory-mapped access avoids loading entire files into memory.
- Weight names in the file keys correspond to parameter paths in the model [nanovllm/utils/loader.py:16-28]().
- Multiple `.safetensors` files are processed sequentially using `glob` [nanovllm/utils/loader.py:14]().

**Sources:** [nanovllm/utils/loader.py:12-29]()

---

## Weight Loader Functions

The weight loading system implements a dispatch mechanism where each parameter can have a custom `weight_loader` function attached as an attribute. This allows different layer types to implement specialized loading logic for tensor parallelism.

### Default Weight Loader

The `default_weight_loader` performs a simple copy operation [nanovllm/utils/loader.py:8-9]():

```python
def default_weight_loader(param: nn.Parameter, loaded_weight: torch.Tensor):
    param.data.copy_(loaded_weight)
```

This loader is used when a parameter does not define a custom `weight_loader` attribute [nanovllm/utils/loader.py:27-28]().

### Weight Loader Dispatch

Entity Association: Weight Loader Specializations
```mermaid
flowchart LR
    Param["nn.Parameter"] --> CheckAttr{"Has 'weight_loader'?"}
    
    CheckAttr -->|No| DefaultLoader["default_weight_loader"]
    CheckAttr -->|Yes| CustomLoader["Custom weight_loader"]
    
    DefaultLoader --> Copy["param.data.copy_(loaded_weight)"]
    
    CustomLoader --> Replicated["ReplicatedLinear.weight_loader"]
    CustomLoader --> Column["ColumnParallelLinear.weight_loader"]
    CustomLoader --> Row["RowParallelLinear.weight_loader"]
    CustomLoader --> QKV["QKVParallelLinear.weight_loader"]
    CustomLoader --> Merged["MergedColumnParallelLinear.weight_loader"]
```

**Sources:** [nanovllm/utils/loader.py:8-29]()

---

## Packed Modules Mapping

Some model architectures store multiple conceptual parameters in a single physical tensor (e.g., Q, K, V projections in a single weight matrix). The `packed_modules_mapping` attribute on the model provides a mapping from physical weight names to logical parameter names [nanovllm/utils/loader.py:13]().

### Mapping Structure

The mapping is a dictionary where:
- **Key**: Substring that appears in the physical weight name in the safetensors file [nanovllm/utils/loader.py:18]().
- **Value**: Tuple of `(logical_parameter_path, shard_id)` [nanovllm/utils/loader.py:19]().
  - `logical_parameter_path`: The actual parameter name in the model [nanovllm/utils/loader.py:20]().
  - `shard_id`: An identifier passed to the weight loader to specify which shard to load [nanovllm/utils/loader.py:23]().

### Resolution Process

Entity Association: `packed_modules_mapping` Resolution
```mermaid
flowchart TD
    WeightName["weight_name (from safetensors)"]
    
    WeightName --> Scan["Scan packed_modules_mapping keys"]
    
    Scan --> Match["Match k in weight_name"]
    
    Match --> Replace["param_name = weight_name.replace(k, v)"]
    
    Replace --> GetParam["param = model.get_parameter(param_name)"]
    
    GetParam --> GetLoader["weight_loader = param.weight_loader"]
    
    GetLoader --> Call["weight_loader(param, tensor, shard_id)"]
```

**Sources:** [nanovllm/utils/loader.py:13-24]()

---

# Page: Project Structure and Dependencies

# Project Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the `nano-vllm` project structure, dependency requirements, build system configuration, and licensing. For runtime configuration of the inference engine, see [Configuration System](#4.1).

## Project Overview

`nano-vllm` is a lightweight vLLM implementation built from scratch, packaged as a Python library. The project is organized as a single Python package `nanovllm` containing modular components for LLM inference with advanced optimizations.

| Property | Value |
|----------|-------|
| Package Name | `nano-vllm` [pyproject.toml:6]() |
| Version | 0.2.0 [pyproject.toml:7]() |
| Python Requirement | >=3.10, <3.13 [pyproject.toml:13]() |
| License | MIT License [pyproject.toml:9]() |
| Repository | https://github.com/GeeeekExplorer/nano-vllm [pyproject.toml:23]() |

**Sources:** [pyproject.toml:5-23]()

## Package Structure

The `nano-vllm` codebase is organized into a single Python package with logically separated modules. The build system is configured to include all packages starting with `nanovllm` [pyproject.toml:27]().

### Code Entity Map

The following diagram maps high-level system components to their respective implementation files and primary classes/functions.

```mermaid
graph TD
    subgraph "nanovllm Package [nanovllm/]"
        INIT["__init__.py<br/>(LLM, SamplingParams)"]
        
        subgraph "Core Engine"
            ENGINE["llm_engine.py<br/>(class LLMEngine)"]
            RUNNER["model_runner.py<br/>(class ModelRunner)"]
            SCHEDULER["scheduler.py<br/>(class Scheduler)"]
            BLOCKMGR["block_manager.py<br/>(class BlockManager, class Block)"]
        end
        
        subgraph "Model Architecture"
            MODEL["model.py<br/>(class Qwen3ForCausalLM)"]
            ATTENTION["attention.py<br/>(class Attention)"]
            LINEAR["linear.py<br/>(class ColumnParallelLinear, etc)"]
            MLP["mlp.py<br/>(class MLP, class SiluAndMul)"]
            EMBEDDING["embedding.py<br/>(class VocabParallelEmbedding)"]
            NORM["norm.py<br/>(class RMSNorm)"]
        end
        
        subgraph "Configuration & State"
            CONFIG["config.py<br/>(class Config)"]
            SEQUENCE["sequence.py<br/>(class Sequence, enum SequenceStatus)"]
            SAMPLING["sampling_params.py<br/>(class SamplingParams)"]
            SAMPLER["sampler.py<br/>(class Sampler)"]
            CONTEXT["context.py<br/>(class Context)"]
        end
        
        subgraph "Utilities"
            LOADER["loader.py<br/>(def load_model)"]
            KERNELS["triton_kernels.py<br/>(Triton kernels)"]
        end
    end
    
    INIT --> ENGINE
    ENGINE --> RUNNER
    ENGINE --> SCHEDULER
    SCHEDULER --> BLOCKMGR
    RUNNER --> MODEL
    MODEL --> ATTENTION
    MODEL --> MLP
    MODEL --> LINEAR
    MODEL --> EMBEDDING
    MODEL --> NORM
```

**Sources:** [pyproject.toml:25-27]()

## Dependencies

`nano-vllm` has five core dependencies that enable its high-performance inference capabilities. These are defined in the `[project.dependencies]` section of the build configuration [pyproject.toml:14-20]().

### Dependency Graph

This diagram illustrates how external libraries are integrated into the `nanovllm` code entities.

```mermaid
graph TB
    subgraph "External Dependencies"
        TORCH["torch >= 2.4.0"]
        TRITON["triton >= 3.0.0"]
        TRANSFORMERS["transformers >= 4.51.0"]
        FLASH["flash-attn"]
        XXHASH["xxhash"]
    end

    subgraph "nanovllm Implementation"
        MR["model_runner.py<br/>(CUDA Graphs, Dist)"]
        TK["triton_kernels.py<br/>(KV Storing)"]
        ATTN["attention.py<br/>(FlashAttention)"]
        BM["block_manager.py<br/>(Prefix Caching)"]
        CONF["config.py<br/>(HF Integration)"]
    end

    TORCH --> MR
    TRITON --> TK
    FLASH --> ATTN
    TRANSFORMERS --> CONF
    XXHASH --> BM
```

**Sources:** [pyproject.toml:14-20]()

### Core Dependencies

#### PyTorch (`torch>=2.4.0`)
PyTorch serves as the foundational deep learning framework. The minimum version 2.4.0 [pyproject.toml:15]() is required to support specific features:
* **CUDA Graphs**: Used in `ModelRunner` to reduce CPU overhead during the decode phase.
* **torch.compile**: Utilized for optimizing layers like `RMSNorm`.
* **Distributed**: `torch.distributed` manages NCCL communication for Tensor Parallelism.

#### Triton (`triton>=3.0.0`)
Triton provides GPU kernel programming capabilities [pyproject.toml:16](). It is primarily used in `triton_kernels.py` to implement efficient `store_kv_cache` operations, which handle the writing of key and value tensors into the paged memory blocks managed by the `BlockManager`.

#### Transformers (`transformers>=4.51.0`)
The Hugging Face Transformers library is used for metadata and preprocessing [pyproject.toml:17]():
* **Configuration**: Loading model architecture parameters from standard `config.json` files.
* **Tokenization**: Utilizing `AutoTokenizer` for prompt encoding and output decoding.

#### Flash Attention (`flash-attn`)
`flash-attn` provides high-performance attention kernels [pyproject.toml:18](). The `Attention` class integrates FlashAttention-2 to achieve memory-efficient execution during both prefill (variable length) and decode (fixed length) operations.

#### xxHash (`xxhash`)
`xxhash` is a fast non-cryptographic hashing library [pyproject.toml:19](). It is the engine behind **Prefix Caching** in the `BlockManager`. By hashing token sequences, the system can identify and reuse KV cache blocks that have already been computed for identical prefixes.

## Build System and Licensing

### Build Configuration
The project uses `setuptools` as the build backend [pyproject.toml:1-3]().
* **Python Compatibility**: The package targets Python versions between 3.10 and 3.13 [pyproject.toml:13]().
* **Package Discovery**: The build system automatically finds the `nanovllm` package and its submodules [pyproject.toml:25-27]().

### Licensing
`nano-vllm` is released under the **MIT License** [pyproject.toml:9](). This permissive license allows for:
* Commercial and private use.
* Modification and distribution.
* Sublicensing.

The full license text is included in the root `LICENSE` file [LICENSE:1-22]().

### Repository Hygiene
The project includes an extensive `.gitignore` file that ensures the repository remains clean by excluding:
* Python byte-code and `__pycache__` [.gitignore:1-4]().
* Build artifacts like `dist/`, `build/`, and `*.egg-info/` [.gitignore:11-24]().
* Virtual environments (`.venv/`, `env/`) [.gitignore:132-135]().
* IDE-specific metadata for VS Code, PyCharm, and Cursor [.gitignore:164-195]().

**Sources:** [pyproject.toml:1-13](), [LICENSE:1-22](), [.gitignore:1-195]()

---

# Page: Developer Reference

# Developer Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench.py](bench.py)
- [example.py](example.py)

</details>



## Purpose and Scope

This section provides technical information for developers who want to work on, extend, or contribute to `nano-vllm`. It covers the development environment, codebase structure, architectural patterns, and extension points. 

For basic library usage, see [Example Usage and Benchmarking](#6.1). For understanding codebase-specific terms and domain concepts, see [Glossary](#6.2).

---

## Development Environment

### Python and Core Dependencies

The project requires Python 3.10 through 3.12 and depends on several key libraries as defined in the project metadata.

| Dependency | Minimum Version | Purpose |
|------------|----------------|---------|
| `torch` | 2.4.0 | Neural network execution and tensor operations |
| `triton` | 3.0.0 | Custom CUDA kernels for KV cache operations |
| `transformers` | 4.51.0 | Model configuration loading and tokenization |
| `flash-attn` | (latest) | Optimized attention computation |
| `xxhash` | (latest) | Fast hashing for prefix caching |

### Installation for Development

```bash
# Clone the repository
git clone https://github.com/GeeeekExplorer/nano-vllm
cd nano-vllm

# Install in editable mode with dependencies
pip install -e .
```

---

## Codebase Structure

### Directory Organization

```mermaid
graph TB
    Root["nano-vllm/"]
    
    Root --> NanoVLLM["nanovllm/"]
    Root --> Bench["bench.py"]
    Root --> Example["example.py"]
    
    NanoVLLM --> API["__init__.py"]
    NanoVLLM --> Models["models/"]
    
    Models --> Qwen["qwen3.py"]
    Models --> Layers["layers.py"]
    Models --> Attn["attention.py"]
    
    style NanoVLLM stroke-width:2px
    style Models stroke-width:2px
```

The package structure follows a flat hierarchy with core components in `nanovllm/` and model-specific code in `nanovllm/models/`.

---

## Key Architectural Patterns

### Multi-Process Tensor Parallelism

The system uses a main-worker pattern for distributed execution. This bridges the high-level request handling with low-level GPU execution.

```mermaid
sequenceDiagram
    participant LLM as "LLM Class (nanovllm/__init__.py)"
    participant Runner as "ModelRunner (Rank 0)"
    participant Worker as "Worker Process (Rank 1..N)"
    participant NCCL as "NCCL Backend"
    
    LLM->>Runner: generate(prompts)
    Note over Runner,Worker: Coordination via SharedMemory (SHM)
    
    par Parallel Execution
        Runner->>Runner: "execute_model()"
        Worker->>Worker: "execute_model()"
    end
    
    Note over Runner,Worker: Tensor Parallelism in layers.py
    Runner->>NCCL: "all_reduce" (RowParallelLinear)
    Worker->>NCCL: "all_reduce" (RowParallelLinear)
    
    Runner->>LLM: return outputs
```

**Sources**: [example.py:9](), [bench.py:15]()

### Paged KV Cache and Prefix Caching

The memory management system uses a block-based architecture. This bridges the `Sequence` logical state to the physical `KVCache` memory.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Prompt1["'introduce yourself'"]
        Prompt2["'list all prime numbers'"]
    end

    subgraph "Code Entity Space"
        Seq1["Sequence (nanovllm/sequence.py)"]
        Seq2["Sequence (nanovllm/sequence.py)"]
        BM["BlockManager (nanovllm/block_manager.py)"]
        KVC["KVCache Tensor"]
    end

    Prompt1 --> Seq1
    Prompt2 --> Seq2
    
    Seq1 --> BM
    Seq2 --> BM
    
    BM -- "manages" --> KVC
    
    Note over BM: Uses xxhash for Prefix Caching
```

**Sources**: [example.py:13-14](), [bench.py:10-12]()

---

## Performance and Benchmarking

Developers can evaluate the system using the provided benchmarking script. This script allows for testing throughput (tokens/second) across varying input and output lengths.

### Benchmarking Workflow
The `bench.py` script initializes the `LLM` engine and generates synthetic requests to measure performance.

```python
# Example benchmarking setup in bench.py
llm = LLM(path, enforce_eager=False, max_model_len=4096) [bench.py:15]()
prompt_token_ids = [[randint(0, 10000) for _ in range(randint(100, max_input_len))] for _ in range(num_seqs)] [bench.py:17]()
llm.generate(prompt_token_ids, sampling_params, use_tqdm=False) [bench.py:24]()
```

For detailed guidance on interpreting results, see [Example Usage and Benchmarking](#6.1).

**Sources**: [bench.py:10-28]()

---

## Extension Points

### Adding New Model Architectures
To add support for a new model family, developers typically need to:
1. Define the model structure in `nanovllm/models/`.
2. Implement tensor-parallel versions of linear layers using `ColumnParallelLinear` and `RowParallelLinear`.
3. Integrate with the `ModelRunner` for weight loading and execution.

### Custom Sampling
The `SamplingParams` class allows for configuring generation behavior.

```python
# Configuration in example.py
sampling_params = SamplingParams(temperature=0.6, max_tokens=256) [example.py:11]()
```

For a full list of supported parameters and their definitions, see [Glossary](#6.2).

**Sources**: [example.py:11](), [bench.py:18]()

---

## Child Pages

For more specific information, please refer to the following sub-pages:

*   **[Example Usage and Benchmarking](#6.1)**: Complete code examples for inference and performance testing scripts.
*   **[Glossary](#6.2)**: Technical definitions for internal components like `PagedAttention`, `BlockManager`, and `CUDA Graph`.

---

# Page: Example Usage and Benchmarking

# Example Usage and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench.py](bench.py)
- [example.py](example.py)

</details>



## Purpose and Scope

This page provides practical examples of using `nano-vllm` for LLM inference and guidance on benchmarking the system's performance. It demonstrates basic usage patterns, configuration options, and methodology for measuring throughput. The library is designed to be a lightweight implementation of vLLM, supporting features like CUDA graph optimization, tensor parallelism, and paged KV caching.

---

## Basic Usage Example

The `example.py` file demonstrates the fundamental usage pattern for `nano-vllm`: initializing the `LLM` engine, preparing prompts with chat templates, and generating completions [example.py:1-34]().

### Initialization and Setup

```python
# Import required components
from nanovllm import LLM, SamplingParams
from transformers import AutoTokenizer

# Initialize tokenizer and LLM
path = "~/huggingface/Qwen3-0.6B/"
tokenizer = AutoTokenizer.from_pretrained(path)
llm = LLM(path, enforce_eager=True, tensor_parallel_size=1)
```

**Key Parameters:**
- `enforce_eager`: When `True`, disables CUDA graph optimization and `torch.compile`, which is useful for debugging or when dealing with highly variable batch sizes [example.py:9]().
- `tensor_parallel_size`: Number of GPUs for tensor parallelism. Set to 1 for single-GPU execution [example.py:9]().

### Prompt Preparation and Generation

The example demonstrates applying chat templates to format prompts correctly using the `transformers` tokenizer:

```python
# Define raw prompts
prompts = [
    "introduce yourself",
    "list all prime numbers within 100",
]

# Apply chat template for proper formatting
prompts = [
    tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}],
        tokenize=False,
        add_generation_prompt=True,
    )
    for prompt in prompts
]

# Configure sampling and generate
sampling_params = SamplingParams(temperature=0.6, max_tokens=256)
outputs = llm.generate(prompts, sampling_params)
```

### Example Execution Flow

The following diagram maps the high-level execution in `example.py` to the underlying engine components.

**Natural Language Space to Code Entity Space: Generation Flow**

```mermaid
flowchart TD
    subgraph "User Script (example.py)"
        Start["User Code"] --> InitLLM["LLM(path, enforce_eager=True)<br/>[example.py:9]"]
        InitLLM --> PrepPrompt["tokenizer.apply_chat_template()<br/>[example.py:17-23]"]
        PrepPrompt --> CallGen["llm.generate(prompts, sampling_params)<br/>[example.py:24]"]
    end

    subgraph "Engine Core (nanovllm)"
        CallGen --> Engine["LLMEngine.generate()"]
        Engine --> Tokenize["Tokenizer.encode()"]
        Tokenize --> AddReq["LLMEngine.add_request()"]
        AddReq --> Loop["while engine.has_unfinished_requests():"]
        Loop --> Step["LLMEngine.step()"]
        Step --> Scheduler["Scheduler.schedule()"]
        Scheduler --> Runner["ModelRunner.execute_model()"]
    end
    
    subgraph "Output Processing"
        Runner --> Detokenize["Tokenizer.decode()"]
        Detokenize --> Return["Return List[Dict]<br/>[example.py:24]"]
        Return --> Print["print(output['text'])<br/>[example.py:29]"]
    end
```

**Sources:** [example.py:1-34](), [bench.py:1-33]()

---

## Output Format

The `LLM.generate()` method returns a list of dictionaries, one per input prompt [example.py:24](). Each dictionary contains:

| Key | Type | Description |
|-----|------|-------------|
| `text` | `str` | The generated completion text [example.py:29]() |
| `token_ids` | `List[int]` | Generated token IDs (excluding prompt) |
| `prompt` | `str` | The original input prompt |
| `prompt_token_ids` | `List[int]` | Tokenized prompt IDs |

**Sources:** [example.py:24-29]()

---

## Benchmarking Methodology

The `bench.py` file provides a standardized benchmark for measuring throughput under realistic workload conditions [bench.py:1-33]().

### Benchmark Configuration

The benchmark uses randomized input and output lengths to simulate real-world variability [bench.py:17-18]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `num_seqs` | 256 | Number of concurrent sequences [bench.py:10]() |
| `max_input_len` | 1024 | Maximum prompt length in tokens [bench.py:11]() |
| `max_output_len` | 1024 | Maximum generation length in tokens [bench.py:12]() |
| `temperature` | 0.6 | Sampling temperature [bench.py:18]() |
| `ignore_eos` | True | Continue generation until `max_tokens` [bench.py:18]() |

```python
# Generate random token sequences for stress testing
prompt_token_ids = [[randint(0, 10000) for _ in range(randint(100, max_input_len))] for _ in range(num_seqs)]

# Create per-sequence sampling parameters
sampling_params = [SamplingParams(temperature=0.6, ignore_eos=True, max_tokens=randint(100, max_output_len)) for _ in range(num_seqs)]
```

### Benchmark Execution Flow

The benchmark includes a warmup phase to ensure CUDA kernels and graphs are fully initialized before timing.

**Natural Language Space to Code Entity Space: Benchmark Lifecycle**

```mermaid
flowchart TD
    subgraph "Setup Phase"
        BStart["bench.py main()"] --> BInit["LLM(enforce_eager=False)<br/>[bench.py:15]"]
        BInit --> Warmup["Warmup Run<br/>llm.generate(['Benchmark: '])<br/>[bench.py:22]"]
    end

    subgraph "Timing Phase"
        Warmup --> StartTimer["t = time.time()<br/>[bench.py:23]"]
        StartTimer --> MainBench["llm.generate(prompt_token_ids, sampling_params)<br/>[bench.py:24]"]
        MainBench --> StopTimer["t = time.time() - t<br/>[bench.py:25]"]
    end

    subgraph "Metrics Calculation"
        StopTimer --> Calc["total_tokens / t<br/>[bench.py:27]"]
        Calc --> Report["Print Throughput (tok/s)<br/>[bench.py:28]"]
    end
```

**Sources:** [bench.py:8-28]()

---

## Comparing with vLLM

The benchmark is designed for direct comparison with vLLM. To benchmark vLLM instead, the script includes commented-out code to adapt the imports and input format [bench.py:5, 20]().

### Performance Comparison

`nano-vllm` aims to achieve performance parity with vLLM by implementing the same core optimizations (PagedAttention, CUDA Graphs, and `torch.compile`). 

**Observed Performance (Example):**
On an RTX 4070 Laptop (8GB) with Qwen3-0.6B:
- **vLLM Throughput**: ~1361.84 tok/s
- **Nano-vLLM Throughput**: ~1434.13 tok/s

**Sources:** [bench.py:5-20](), [example.py:9]()

---

## Advanced Usage Patterns

### Token ID Input
For applications that pre-tokenize inputs or work directly with token IDs, `nano-vllm` accepts nested lists of integers directly [bench.py:17, 24](). This bypasses the tokenizer overhead and is the preferred method for high-performance benchmarking.

### Per-Sequence Sampling Parameters
The `LLM.generate` method accepts a list of `SamplingParams` objects [bench.py:24](). This allows each sequence in a batch to have unique generation constraints, such as different `max_tokens` or `temperature` [bench.py:18]().

### Graph Optimization
By setting `enforce_eager=False` [bench.py:15](), the `ModelRunner` will attempt to capture the execution trace into CUDA Graphs. This significantly reduces CPU overhead during the decode phase for fixed batch sizes.

**Sources:** [bench.py:15-24](), [example.py:9]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/engine/block_manager.py](nanovllm/engine/block_manager.py)
- [nanovllm/engine/model_runner.py](nanovllm/engine/model_runner.py)
- [nanovllm/engine/sequence.py](nanovllm/engine/sequence.py)
- [nanovllm/layers/attention.py](nanovllm/layers/attention.py)
- [nanovllm/layers/layernorm.py](nanovllm/layers/layernorm.py)
- [nanovllm/layers/linear.py](nanovllm/layers/linear.py)
- [nanovllm/sampling_params.py](nanovllm/sampling_params.py)
- [nanovllm/utils/context.py](nanovllm/utils/context.py)

</details>



This glossary defines technical terms, architectural concepts, and domain-specific jargon used within the `nano-vllm` codebase. It serves as a reference for understanding the implementation details of the high-performance inference engine.

## Core Engine Concepts

### LLMEngine
The top-level orchestrator of the system. It manages the lifecycle of requests, coordinates between the `Scheduler` and `ModelRunner`, and handles the tokenization/detokenization process.
- **Implementation**: `LLMEngine` (defined in `nanovllm/engine/llm_engine.py`).
- **Data Flow**: Receives prompts, creates `Sequence` objects, and enters a generation loop that calls `step()` until all sequences are finished.

### ModelRunner
The component responsible for actual GPU execution. It handles model loading, KV cache allocation, and distributed execution across multiple GPUs.
- **Implementation**: `ModelRunner` class in [nanovllm/engine/model_runner.py:15-15]().
- **Key Roles**: Manages `CUDA Graph` captures [nanovllm/engine/model_runner.py:37-37](), initializes `NCCL` for tensor parallelism [nanovllm/engine/model_runner.py:26-26](), and executes the forward pass.

### Scheduler
Manages the `waiting` and `running` queues of sequences. It decides which sequences to include in the next batch based on token budgets and memory availability.
- **Implementation**: `Scheduler` class in [nanovllm/engine/scheduler.py:8-8]().
- **Key Functions**: `schedule()` [nanovllm/engine/scheduler.py:24-24]() determines if the next step is a `Prefill` or `Decode` phase.

### BlockManager
The physical memory manager for the Paged KV Cache. It tracks block usage, handles allocation/deallocation, and manages the mapping between logical sequence blocks and physical GPU memory.
- **Implementation**: `BlockManager` class in [nanovllm/engine/block_manager.py:26-26]().
- **Data Structures**: Uses a `free_block_ids` deque and a `hash_to_block_id` dictionary for prefix caching [nanovllm/engine/block_manager.py:31-32]().

### Sequence & SequenceStatus
A `Sequence` represents a single request's state. `SequenceStatus` tracks its lifecycle: `WAITING`, `RUNNING`, or `FINISHED`.
- **Implementation**: `Sequence` and `SequenceStatus` in [nanovllm/engine/sequence.py:8-14]().

---

## Memory & Attention Mechanisms

### KV Cache
Key-Value Cache stores the keys and values of previous tokens to avoid redundant computations during the `Decode` phase.
- **Allocation**: Performed in `ModelRunner.allocate_kv_cache` [nanovllm/engine/model_runner.py:103-103]().
- **Storage**: A 6D tensor of shape `[2, layers, blocks, block_size, heads, head_dim]` [nanovllm/engine/model_runner.py:115-115]().

### PagedAttention
A memory management technique that allows KV caches to be stored in non-contiguous memory blocks, similar to virtual memory in operating systems.
- **Implementation**: Managed by the `BlockManager` [nanovllm/engine/block_manager.py:26-26]() and accessed via `block_tables` in the attention kernel.

### Block Table
A mapping for a specific sequence that translates logical block indices to physical block IDs in the KV cache.
- **Usage**: Prepared in `ModelRunner.prepare_block_tables` [nanovllm/engine/model_runner.py:123-123]() and passed to the GPU via the `Context`.

### Slot Mapping
A flattened array of indices mapping every token in the current batch to its specific "slot" (location) within the physical KV cache blocks.
- **Implementation**: Calculated during `prepare_prefill` [nanovllm/engine/model_runner.py:136-162]() and `prepare_decode` [nanovllm/engine/model_runner.py:195-201]().

### Prefix Caching
An optimization where the KV cache of common prompt prefixes (e.g., system prompts) is shared across different sequences to save memory and computation.
- **Mechanism**: `BlockManager.compute_hash` [nanovllm/engine/block_manager.py:36-36]() uses `xxhash` to identify identical token blocks [nanovllm/engine/block_manager.py:65-81]().

### Context
A global utility used to propagate runtime metadata (like `is_prefill`, `slot_mapping`, and `block_tables`) from the engine down to the individual model layers without modifying layer signatures.
- **Implementation**: `Context` dataclass in [nanovllm/utils/context.py:6-14]().

**System Architecture and Code Entity Mapping**
```mermaid
graph TD
    subgraph "Engine Space"
        LE["LLMEngine"] -- "manages" --> SCH["Scheduler"]
        LE -- "calls" --> MR["ModelRunner"]
        SCH -- "allocates via" --> BM["BlockManager"]
    end

    subgraph "Code Entities"
        SCH_C["nanovllm/engine/scheduler.py"]
        MR_C["nanovllm/engine/model_runner.py"]
        BM_C["nanovllm/engine/block_manager.py"]
        CTX_C["nanovllm/utils/context.py"]
    end

    subgraph "Data Structures"
        SEQ["Sequence (nanovllm/engine/sequence.py)"]
        BT["block_table (List[int])"]
        SM["slot_mapping (torch.Tensor)"]
    end

    LE --> SCH_C
    MR --> MR_C
    SCH --> BM_C
    BM --> SEQ
    SEQ --> BT
    MR_C -- "updates" --> CTX_C
    CTX_C -- "provides SM/BT to" --> ATN["Attention Kernel"]
```
Sources: [nanovllm/engine/model_runner.py:15-15](), [nanovllm/engine/scheduler.py:8-8](), [nanovllm/engine/block_manager.py:26-26](), [nanovllm/utils/context.py:6-14]()

---

## Execution Phases & Optimizations

### Prefill
The initial phase of inference where the entire input prompt is processed in parallel to populate the KV cache.
- **Detection**: Indicated by `is_prefill=True` in the `Context` [nanovllm/utils/context.py:7-7]().

### Decode
The phase where tokens are generated one by one. Each step uses the KV cache from previous tokens.
- **Handling**: Managed in `ModelRunner.prepare_decode` [nanovllm/engine/model_runner.py:186-186]().

### Chunked Prefill
An optimization where long prompts are split into smaller chunks and processed over multiple steps to prevent exceeding the `max_num_batched_tokens` limit.
- **Logic**: Handled in `Scheduler.schedule` [nanovllm/engine/scheduler.py:39-45]() and `Scheduler.postprocess` [nanovllm/engine/scheduler.py:73-77]().

### Preemption
The act of pausing a running sequence and freeing its KV cache blocks to make room for higher-priority tasks (usually new prefills).
- **Implementation**: `Scheduler.preempt` [nanovllm/engine/scheduler.py:66-69]() moves a sequence from `running` back to `waiting`.

### CUDA Graph
A feature that records a sequence of CUDA kernels and replays them with minimal CPU overhead.
- **Implementation**: `ModelRunner.capture_cudagraph` [nanovllm/engine/model_runner.py:37-37](). Used only for the `Decode` phase where execution patterns are highly predictable.

### enforce_eager
A configuration flag that disables `CUDA Graph` and `torch.compile` optimizations, forcing the model to run in standard PyTorch eager mode.
- **Implementation**: Checked in `ModelRunner.__init__` [nanovllm/engine/model_runner.py:36-37]().

---

## Distributed & Model Layers

### Tensor Parallelism (TP)
A parallelization strategy where model weights and computations are split across multiple GPUs.
- **Terms**:
    - `tp_rank`: The index of the current GPU process [nanovllm/layers/linear.py:23-23]().
    - `tp_size`: The total number of GPUs in the TP group [nanovllm/layers/linear.py:24-24]().
- **Communication**: Uses `dist.all_reduce` in `RowParallelLinear` [nanovllm/layers/linear.py:155-155]().

### SharedMemory (SHM)
Used for Inter-Process Communication (IPC) between the master process (Rank 0) and worker processes in a multi-GPU setup.
- **Implementation**: `SharedMemory` with name `"nanovllm"` [nanovllm/engine/model_runner.py:43-47](). It passes method names and arguments to workers [nanovllm/engine/model_runner.py:76-83]().

### weight_loader
A custom attribute assigned to parameters that defines how to load and shard weights from a checkpoint into a specific TP rank.
- **Implementation**: Assigned in `LinearBase` [nanovllm/layers/linear.py:26-26]() and implemented in specific linear layers like `ColumnParallelLinear.weight_loader` [nanovllm/layers/linear.py:65-70]().

### cu_seqlens
"Cumulative Sequence Lengths". A tensor used by FlashAttention kernels to identify the boundaries of individual sequences within a packed batch.
- **Types**: `cu_seqlens_q` (for queries) and `cu_seqlens_k` (for keys) [nanovllm/utils/context.py:8-9]().

**Tensor Parallelism Data Flow**
```mermaid
graph LR
    subgraph "Rank 0 (Master)"
        M_IN["Input Tokens"] --> M_COL["ColumnParallelLinear"]
        M_COL --> M_ROW["RowParallelLinear"]
    end

    subgraph "Rank 1 (Worker)"
        W_IN["Input Tokens"] --> W_COL["ColumnParallelLinear"]
        W_COL --> W_ROW["RowParallelLinear"]
    end

    M_ROW <--> |"dist.all_reduce"| W_ROW
    M_ROW --> M_OUT["Final Hidden States"]
    W_ROW --> W_OUT["Final Hidden States"]

    subgraph "IPC via SHM"
        M_CTRL["ModelRunner.write_shm"] -.-> W_CTRL["ModelRunner.read_shm"]
    end
```
Sources: [nanovllm/layers/linear.py:54-157](), [nanovllm/engine/model_runner.py:41-49](), [nanovllm/engine/model_runner.py:76-83]()

---

## Sampling & Architecture

### Gumbel-Max Sampling
A method for sampling from a categorical distribution by adding Gumbel noise to logits and taking the argmax.
- **Implementation**: In `Sampler.forward`, calculated as `probs.div_(exponential_noise).argmax()` [nanovllm/layers/sampler.py:11-11]().

### SamplingParams
A configuration object defining how tokens should be sampled (temperature, max tokens, etc.).
- **Implementation**: `SamplingParams` dataclass in [nanovllm/sampling_params.py:5-8]().

### RMSNorm
Root Mean Square Layer Normalization.
- **Implementation**: `RMSNorm` in [nanovllm/layers/layernorm.py:5-5](). Includes optimized `rms_forward` [nanovllm/layers/layernorm.py:16-26]() and `add_rms_forward` [nanovllm/layers/layernorm.py:28-40]() for residual connections, both decorated with `@torch.compile`.

### RoPE (Rotary Positional Embedding)
A type of positional embedding that encodes relative positions via a rotation matrix in the attention mechanism.
- **Implementation**: `rotary_emb` in `Qwen3Attention` [nanovllm/models/qwen3.py:56-61]().

### GQA (Grouped Query Attention)
An attention variant where multiple query heads share a single KV head to reduce memory bandwidth.
- **Configuration**: Managed via `num_kv_heads` vs `num_heads` in the `QKVParallelLinear` layer [nanovllm/layers/linear.py:102-110]().

### SiluAndMul
The activation function used in the Gated Linear Unit (GLU) of the MLP.
- **Implementation**: `SiluAndMul` in `nanovllm/layers/activation.py`. It processes the `gate_up_proj` output by splitting it and multiplying the SiLU-activated gate with the up-projection [nanovllm/models/qwen3.py:113-116]().

Sources: [nanovllm/layers/sampler.py:5-12](), [nanovllm/sampling_params.py:5-8](), [nanovllm/layers/layernorm.py:5-40](), [nanovllm/layers/linear.py:96-129](), [nanovllm/models/qwen3.py:113-116]()