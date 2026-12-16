<!-- source: DeepWiki mcp.deepwiki.com · repo GeeeekExplorer/nano-vllm · page 2 Core Engine Components · fetched 2026-11-19 -->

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

