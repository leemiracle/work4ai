<!-- source: DeepWiki mcp.deepwiki.com · repo GeeeekExplorer/nano-vllm · page 6 Developer Reference · fetched 2026-11-19 -->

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

