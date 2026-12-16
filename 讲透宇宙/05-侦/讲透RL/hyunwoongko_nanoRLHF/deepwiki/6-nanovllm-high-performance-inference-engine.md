<!-- source: DeepWiki mcp.deepwiki.com · repo hyunwoongko/nanoRLHF · page 6 nanovllm: High-Performance Inference Engine · fetched 2026-12-07 -->

# nanovllm: High-Performance Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)
- [nanorlhf/nanovllm/core/llm_engine.py](nanorlhf/nanovllm/core/llm_engine.py)
- [nanorlhf/nanovllm/core/model_runner.py](nanorlhf/nanovllm/core/model_runner.py)
- [nanorlhf/nanovllm/utils/config.py](nanorlhf/nanovllm/utils/config.py)
- [tests/nanovllm/test_llm_engine.py](tests/nanovllm/test_llm_engine.py)

</details>



## Purpose and Scope

`nanovllm` is a minimal, educational implementation of a high-performance inference engine for large language models. It provides fast text generation through key optimizations including paged KV cache management, continuous batching, and CUDA graph acceleration. The module is inspired by [vLLM](https://github.com/vllm-project/vllm) and [nano-vllm](https://github.com/GeeeekExplorer/nano-vllm), focusing on clarity over production features.

This page covers the overall architecture and integration of `nanovllm` within the nanoRLHF system. For detailed explanations of specific subsystems:
- **LLM Engine and Model Runner Architecture** → [6.1](#6.1)
- **Sequence Scheduling and Lifecycle** → [6.2](#6.2)
- **Paged KV Cache and Context Management** → [6.3](#6.3)

`nanovllm` is primarily used by `nanoverl` ([7](#7)) for fast rollout generation during RLHF training, but can also be used standalone for inference tasks.

**Sources:** [README.md:72-79](), [nanorlhf/nanovllm/core/llm_engine.py:1-254]()

---

## System Architecture Overview

The `nanovllm` inference engine consists of three hierarchical layers that coordinate to provide efficient distributed LLM inference:

```mermaid
graph TB
    User["User/Application"]
    
    subgraph "Orchestration Layer"
        LLMEngine["LLMEngine<br/>(Driver Process)"]
        Scheduler1["Scheduler (DP=0)"]
        Scheduler2["Scheduler (DP=1)"]
    end
    
    subgraph "Execution Layer - Data Parallel Rank 0"
        MR0_0["ModelRunner<br/>(DP=0, TP=0)"]
        MR0_1["ModelRunner<br/>(DP=0, TP=1)"]
    end
    
    subgraph "Execution Layer - Data Parallel Rank 1"
        MR1_0["ModelRunner<br/>(DP=1, TP=0)"]
        MR1_1["ModelRunner<br/>(DP=1, TP=1)"]
    end
    
    subgraph "Model Layer"
        Model0["TensorParallel<br/>Wrapped Model"]
        Model1["TensorParallel<br/>Wrapped Model"]
    end
    
    User -->|"generate(prompts)"| LLMEngine
    LLMEngine -->|"manages"| Scheduler1
    LLMEngine -->|"manages"| Scheduler2
    
    Scheduler1 -->|"schedule()"| MR0_0
    Scheduler1 -->|"schedule()"| MR0_1
    Scheduler2 -->|"schedule()"| MR1_0
    Scheduler2 -->|"schedule()"| MR1_1
    
    MR0_0 -->|"run(sequences)"| Model0
    MR0_1 -->|"run(sequences)"| Model0
    MR1_0 -->|"run(sequences)"| Model1
    MR1_1 -->|"run(sequences)"| Model1
    
    MR0_0 -.->|"NCCL all_gather"| MR0_1
    MR1_0 -.->|"NCCL all_gather"| MR1_1
```

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:16-119](), [nanorlhf/nanovllm/core/model_runner.py:15-82]()

---

## Core Components and Responsibilities

| Component | Type | Location | Responsibility |
|-----------|------|----------|----------------|
| `LLMEngine` | Driver Class | [nanorlhf/nanovllm/core/llm_engine.py:16-254]() | Orchestrates distributed inference, manages schedulers, coordinates ModelRunners |
| `ModelRunner` | `@nanoray.remote` Actor | [nanorlhf/nanovllm/core/model_runner.py:15-567]() | Executes model forward passes, manages local KV cache, handles prefill/decode |
| `Scheduler` | Per-DP-Rank Class | Referenced in [llm_engine.py:42]() | Manages sequence lifecycle, allocates KV cache blocks, schedules prefill/decode |
| `Sequence` | Data Class | Referenced in [llm_engine.py:12]() | Tracks individual generation request state |
| `NanoVLLMConfig` | Configuration | [nanorlhf/nanovllm/utils/config.py:12-42]() | Defines model path, parallelism, memory limits, batch sizes |

The division of labor follows a clear pattern:
- **LLMEngine** handles high-level coordination and user-facing API
- **Scheduler** handles sequence state management and resource allocation
- **ModelRunner** handles low-level model execution and sampling

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:16-254](), [nanorlhf/nanovllm/core/model_runner.py:15-567](), [nanorlhf/nanovllm/utils/config.py:12-42]()

---

## Integration with nanoRLHF Stack

`nanovllm` builds on multiple lower-level modules to provide high-performance inference:

```mermaid
graph TB
    subgraph "nanovllm Components"
        LLMEngine["LLMEngine"]
        ModelRunner["ModelRunner"]
    end
    
    subgraph "nanoray: Distributed Runtime"
        Session["nanoray.Session"]
        Remote["@nanoray.remote"]
        PlacementGroup["PlacementGroup"]
    end
    
    subgraph "nanotron: Model Parallelism"
        TensorParallel["TensorParallel"]
        MPU["MPU"]
        Collectives["Collectives"]
    end
    
    subgraph "kernels: GPU Optimizations"
        FlashAttnDecode["flash_attn_decode_paged"]
        FlashAttnVarlen["flash_attn_varlen_func"]
        StoreKVCache["store_kvcache"]
        PatchKernel["patch_kernel"]
    end
    
    LLMEngine -->|"nanoray.init()"| Session
    LLMEngine -->|"create_placement_group()"| PlacementGroup
    ModelRunner -->|"decorated with"| Remote
    
    ModelRunner -->|"model = TensorParallel(model, mpu)"| TensorParallel
    ModelRunner -->|"self.mpu = MPU(...)"| MPU
    ModelRunner -->|"all_gather logits"| Collectives
    
    ModelRunner -->|"patch_kernel(model)"| PatchKernel
    ModelRunner -->|"prefill attention"| FlashAttnVarlen
    ModelRunner -->|"decode attention"| FlashAttnDecode
    ModelRunner -->|"KV cache writes"| StoreKVCache
```

### Dependency Details

1. **nanoray ([3](#3))**: `LLMEngine` uses `nanoray.init()` to spawn distributed workers and `PlacementGroup` to co-locate tensor parallel replicas. `ModelRunner` is decorated with `@nanoray.remote` to become a distributed actor.

2. **nanotron ([4](#4))**: `ModelRunner` wraps the HuggingFace model with `TensorParallel` to enable tensor parallelism. The `MPU` (Model Parallel Unit) coordinates process groups, and `Collectives` handles all-gather for logits.

3. **kernels ([5](#5))**: Custom Triton kernels are patched into attention modules via `patch_kernel()`. Variable-length flash attention is used for prefill, and paged flash attention with split-K parallelization is used for decode.

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:37-89](), [nanorlhf/nanovllm/core/model_runner.py:26-82](), [nanorlhf/nanovllm/core/model_runner.py:529-563]()

---

## Basic Usage Pattern

The primary user-facing API is the `LLM` class wrapper (likely aliased from `LLMEngine` in the public API). Here's a typical inference workflow:

```python
from nanorlhf.nanovllm import LLM, SamplingParams

# Initialize engine with model
engine = LLM("Qwen/Qwen3-0.6B-base")

# Define generation parameters
params = SamplingParams(
    max_tokens=32,
    temperature=0.7,
    top_p=0.9
)

# Generate text for multiple prompts
prompts = ["What is the capital of France?", "Explain quantum physics."]
outputs = engine.generate(prompts, sampling_params=params)

# Access results
for output in outputs:
    print(output['text'])          # Generated text
    print(output['token_ids'])     # Token IDs
    print(output['finish_reason']) # Why generation stopped
```

The `generate()` method handles:
1. Tokenizing prompts
2. Creating `Sequence` objects
3. Round-robin distribution across data parallel ranks
4. Continuous batching of prefill and decode
5. Returning results when all sequences finish

**Sources:** [tests/nanovllm/test_llm_engine.py:19-30](), [nanorlhf/nanovllm/core/llm_engine.py:197-253]()

---

## Execution Flow: From Request to Response

The following diagram traces a single generation request through the system:

```mermaid
sequenceDiagram
    participant User
    participant Engine as "LLMEngine"
    participant Sched as "Scheduler"
    participant MR as "ModelRunner<br/>(nanoray.remote)"
    participant Model as "TensorParallel Model"
    
    Note over User,Model: Request Submission
    User->>Engine: generate(prompts, params)
    Engine->>Engine: tokenize prompts
    loop For each prompt
        Engine->>Sched: add_request(Sequence)
    end
    
    Note over User,Model: Prefill Phase
    Engine->>Sched: schedule()
    Sched->>Sched: select WAITING sequences<br/>allocate KV cache blocks
    Sched-->>Engine: sequences, is_prefill=True
    Engine->>MR: run.remote(sequences, True)
    MR->>MR: prepare_prefill()<br/>pack input_ids, position_ids<br/>set flash_attn context
    MR->>Model: forward(packed_input)
    Model->>Model: flash_attn_varlen_func
    Model-->>MR: logits
    MR->>MR: sample(logits)
    MR-->>Engine: token_ids
    Engine->>Sched: postprocess(sequences, tokens)
    Sched->>Sched: append tokens<br/>transition to RUNNING
    
    Note over User,Model: Decode Phase (Loop)
    loop Until all sequences finish
        Engine->>Sched: schedule()
        Sched->>Sched: select RUNNING sequences
        Sched-->>Engine: sequences, is_prefill=False
        Engine->>MR: run.remote(sequences, False)
        MR->>MR: prepare_decode()<br/>or fill_decode_graph_vars()
        alt CUDA Graph Decode
            MR->>MR: graph.replay()
        else Eager Decode
            MR->>Model: forward(single_tokens)
            Model->>Model: flash_attn_decode_paged
        end
        MR->>MR: sample(logits)
        MR-->>Engine: token_ids
        Engine->>Sched: postprocess(sequences, tokens)
        Sched->>Sched: check EOS or max_tokens<br/>mark FINISHED if done
    end
    
    Engine-->>User: outputs (text, tokens, finish_reason)
```

Key phases:
1. **Request Submission**: Prompts are tokenized and wrapped in `Sequence` objects, then distributed to schedulers
2. **Prefill Phase**: All prompt tokens are processed at once using variable-length flash attention
3. **Decode Phase**: One token is generated per iteration using paged flash attention or CUDA graphs
4. **Continuous Batching**: New sequences can be added while others are decoding

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:156-186](), [nanorlhf/nanovllm/core/model_runner.py:515-566]()

---

## Distributed Parallelism Strategy

`nanovllm` supports two orthogonal dimensions of parallelism:

### Tensor Parallelism (TP)

Splits model weights across GPUs within the same data parallel group. All tensor parallel replicas process the same sequences synchronously and use NCCL all-gather to combine logits.

```python
# Configuration
config = NanoVLLMConfig(
    model="Qwen/Qwen3-0.6B-base",
    tensor_parallel_size=2,  # Split across 2 GPUs
    data_parallel_size=1
)

# ModelRunner initialization
self.mpu = MPU(
    tensor_parallel_size=tensor_parallel_size,
    # ... other params
)
self.model = TensorParallel(model, self.mpu, is_rollout=True)
```

### Data Parallelism (DP)

Replicates the entire model across independent groups that process different sequences. Load is distributed via round-robin across data parallel ranks.

```python
# Example with DP=2, TP=2 (4 GPUs total)
# DP group 0: GPU 0 (TP rank 0), GPU 1 (TP rank 1)
# DP group 1: GPU 2 (TP rank 0), GPU 3 (TP rank 1)

def add_request(self, prompt, sampling_params):
    # Round-robin across data parallel ranks
    data_parallel_rank = self.round_robin_counter
    self.round_robin_counter = (self.round_robin_counter + 1) % self.data_parallel_size
    self.schedulers[data_parallel_rank].add(sequence)
```

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:30-32](), [nanorlhf/nanovllm/core/llm_engine.py:140-154](), [nanorlhf/nanovllm/core/model_runner.py:56-76]()

---

## Memory Management: Paged KV Cache

Traditional KV cache implementations allocate contiguous memory for each sequence's maximum length, leading to significant fragmentation and waste. `nanovllm` uses paged memory inspired by virtual memory systems:

```mermaid
graph LR
    subgraph "Logical View"
        Seq1["Sequence 1<br/>tokens: [1,2,3,4,5]<br/>block_table: [7,3]"]
        Seq2["Sequence 2<br/>tokens: [10,11,12]<br/>block_table: [1]"]
    end
    
    subgraph "Physical KV Cache"
        Block0["Block 0<br/>(256 slots)<br/>EMPTY"]
        Block1["Block 1<br/>(256 slots)<br/>Seq2: [10,11,12]"]
        Block2["Block 2<br/>(256 slots)<br/>EMPTY"]
        Block3["Block 3<br/>(256 slots)<br/>Seq1: [4,5]"]
        Block7["Block 7<br/>(256 slots)<br/>Seq1: [1,2,3]"]
    end
    
    Seq1 -->|"maps to"| Block7
    Seq1 -->|"maps to"| Block3
    Seq2 -->|"maps to"| Block1
```

### Implementation Details

```python
# Allocate global KV cache during ModelRunner initialization
self.kv_cache = torch.empty(
    2,                              # key and value
    num_hidden_layers,
    num_kvcache_blocks,             # Computed based on GPU memory
    block_size,                     # Default 256 tokens per block
    num_kv_heads // tensor_parallel_size,
    head_dim,
    device="cuda",
    dtype=torch.bfloat16
)

# Reference cache in each attention layer
for module in self.model.modules():
    if "Attention" in module.__class__.__qualname__:
        module.key_cache = self.kv_cache[0, layer_id]
        module.value_cache = self.kv_cache[1, layer_id]
```

The `BlockManager` (part of `Scheduler`) allocates blocks on-demand as sequences grow, avoiding memory waste from pre-allocation.

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:156-201]()

---

## Performance Optimizations

### 1. CUDA Graph Capture for Decode

Decode operations are repetitive and small (batch × 1 token). CUDA graphs eliminate kernel launch overhead by recording and replaying the entire computation graph:

```python
# Capture graphs for different batch size buckets
def capture_decode_cudagraphs(self):
    for batch_size_cap in [1, 2, 4, 8, 16, 32, 64, 128, 256, 512]:
        # Allocate static tensors
        input_ids = torch.zeros((batch_size_cap, 1), device="cuda", dtype=torch.int64)
        # ... other tensors
        
        # Warm up
        _ = self.model(input_ids, attention_mask, position_ids, use_cache=False).logits
        
        # Capture
        graph = torch.cuda.CUDAGraph()
        with torch.cuda.graph(graph, pool=self.graph_pool):
            logits = self.model(input_ids, attention_mask, position_ids, use_cache=False).logits
            last_logits.copy_(logits[:, -1, :])
        
        self.graphs[batch_size_cap] = graph
```

At inference time, the engine selects the smallest bucket that fits the batch size and replays the corresponding graph.

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:387-443](), [nanorlhf/nanovllm/core/model_runner.py:493-512]()

### 2. Continuous Batching

Unlike static batching (waiting for all sequences to finish), continuous batching:
- Adds new sequences as soon as GPU capacity is available
- Removes finished sequences immediately
- Maximizes GPU utilization by keeping the batch full

The `Scheduler` manages this by maintaining separate queues for WAITING, RUNNING, and FINISHED sequences.

### 3. Split-K Paged Attention

The custom `flash_attn_decode_paged` kernel splits attention computation across multiple CUDA thread blocks (split-K parallelization) for better load balancing during decode:

```python
# During decode, attention uses paged kernel
def prepare_decode(self, sequences):
    # Compute slot_mapping for last token of each sequence
    for sequence in sequences:
        offset_in_block = (len(sequence) - 1) % self.block_size
        slot_mapping.append(sequence.block_table[-1] * self.block_size + offset_in_block)
    
    # Set context for paged attention kernel
    set_context(False, slot_mapping, context_lens, block_tables)
```

The kernel accesses KV cache via `block_tables` and `slot_mapping`, avoiding memory copies.

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:297-326]()

---

## Configuration Reference

The `NanoVLLMConfig` dataclass controls all aspects of inference behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | str | *required* | HuggingFace model name or path |
| `max_num_batched_tokens` | int | 65536 | Maximum tokens processed in one forward pass |
| `max_num_seqs` | int | 1024 | Maximum concurrent sequences |
| `max_model_len` | int | 8192 | Maximum sequence length (capped by model's context length) |
| `gpu_memory_utilization` | float | 0.9 | Fraction of GPU memory to use for KV cache |
| `kvcache_block_size` | int | 256 | Tokens per KV cache block (must be multiple of 256) |
| `enforce_eager` | bool | False | Disable CUDA graphs (useful for debugging) |
| `tensor_parallel_size` | int | 1 | Number of GPUs for tensor parallelism (1-8) |
| `data_parallel_size` | int | 1 | Number of independent model replicas |
| `backend` | str | "nccl" | Communication backend for tensor parallelism |

Example configuration for high-throughput serving:

```python
config = NanoVLLMConfig(
    model="Qwen/Qwen3-0.6B-base",
    max_num_batched_tokens=131072,   # Large prefill budget
    max_num_seqs=2048,                # Many concurrent requests
    max_model_len=4096,               # Reasonable context length
    gpu_memory_utilization=0.95,      # Maximize KV cache
    tensor_parallel_size=2,           # 2-way TP
    data_parallel_size=4,             # 4 DP groups = 8 GPUs total
)
```

**Sources:** [nanorlhf/nanovllm/utils/config.py:12-42]()

---

## Integration with RLHF Training

While `nanovllm` can be used standalone, its primary purpose in nanoRLHF is to accelerate rollout generation during RL training. The `RolloutWorkerGroup` in `nanoverl` ([7.3](#7.3)) wraps `LLMEngine` to generate policy responses:

```python
# RolloutWorkerGroup creates LLMEngine instances
class RolloutWorkerGroup:
    def __init__(self, config):
        self.llm_engines = [
            LLMEngine(
                model=config.model_name,
                tensor_parallel_size=config.rollout_tensor_parallel_size,
                data_parallel_size=config.rollout_data_parallel_size,
                # ... other config
            )
            for _ in range(num_rollout_groups)
        ]
    
    def generate(self, prompts):
        # Async generation with continuous batching
        return self.llm_engines[0].generate(prompts, sampling_params)
```

This allows the RLHF trainer to generate thousands of responses efficiently during each training iteration, with the paged KV cache preventing memory fragmentation across diverse prompt lengths.

---

## Design Rationale

### Why nanoray for Distribution?

Using `@nanoray.remote` actors instead of manual process spawning provides:
- Clean separation of concerns (driver vs worker logic)
- Automatic RPC handling for method calls
- PlacementGroup support for GPU co-location
- Consistent API with the rest of nanoRLHF

### Why Separate Prefill and Decode?

Prefill and decode have fundamentally different characteristics:
- **Prefill**: Compute-bound, processes many tokens per sequence, benefits from large batches
- **Decode**: Memory-bound, processes one token per sequence, benefits from small batches and CUDA graphs

Scheduling them separately allows optimal batch sizes and kernel selection for each phase.

### Why Paged KV Cache?

Memory efficiency is critical for serving many concurrent requests. Paged KV cache:
- Eliminates fragmentation from varying sequence lengths
- Enables dynamic memory allocation as sequences grow
- Allows higher batch sizes within the same memory budget

### Why CUDA Graphs?

Decode's small batch size and single-token processing creates high kernel launch overhead. CUDA graphs reduce this overhead by 30-50%, significantly improving decode throughput.

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:45-78](), [nanorlhf/nanovllm/core/model_runner.py:387-443]()

---

## Relationship to Child Pages

This page provides an architectural overview of `nanovllm`. For implementation details:

- **[6.1 LLM Engine and Model Runner Architecture](#6.1)**: Detailed walkthrough of `LLMEngine` initialization, `ModelRunner` actor creation, tensor parallelism setup, and the `generate()` entrypoint.

- **[6.2 Sequence Scheduling and Lifecycle](#6.2)**: In-depth explanation of the `Scheduler` class, `Sequence` state machine (WAITING → RUNNING → FINISHED), `BlockManager` for KV cache allocation, and preemption policies.

- **[6.3 Paged KV Cache and Context Management](#6.3)**: Technical details of paged memory architecture, `block_table` mapping, `slot_mapping` computation, the global `Context` state, and prefill/decode execution paths.

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:1-254](), [nanorlhf/nanovllm/core/model_runner.py:1-567]()

---

