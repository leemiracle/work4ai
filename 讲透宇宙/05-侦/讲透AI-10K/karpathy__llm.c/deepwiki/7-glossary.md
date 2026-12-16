<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/llm.c · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [dev/cuda/common.h](dev/cuda/common.h)
- [dev/cuda/layernorm_backward.cu](dev/cuda/layernorm_backward.cu)
- [dev/data/data_common.py](dev/data/data_common.py)
- [dev/data/fineweb.py](dev/data/fineweb.py)
- [llmc/mfu.h](llmc/mfu.h)
- [llmc/utils.h](llmc/utils.h)
- [llmc/zero.cuh](llmc/zero.cuh)
- [test_gpt2_fp32.cu](test_gpt2_fp32.cu)
- [train_gpt2.c](train_gpt2.c)
- [train_gpt2.cu](train_gpt2.cu)
- [train_gpt2.py](train_gpt2.py)
- [train_gpt2_fp32.cu](train_gpt2_fp32.cu)
- [train_llama3.py](train_llama3.py)

</details>



This page provides a technical glossary of terms, abbreviations, and implementation-specific jargon used throughout the `llm.c` codebase. It serves as a bridge between high-level LLM concepts and their specific C/CUDA implementations.

## Tensor and Dimension Abbreviations

The codebase uses a consistent set of single-letter or short abbreviations for tensor dimensions and loops.

| Abbreviation | Definition | Description |
| :--- | :--- | :--- |
| **B** | Batch Size | Number of independent sequences processed in parallel. |
| **T** | Sequence Length | Number of tokens in a single sequence (also called `block_size` or `max_seq_len`). |
| **C** | Channels | The embedding dimensionality (e.g., 768 for GPT-2 small). |
| **V** | Vocab Size | Number of unique tokens in the tokenizer. |
| **Vp** | Padded Vocab Size | `V` rounded up to a multiple (e.g., 128) for kernel efficiency. |
| **L** | Layers | Number of transformer blocks in the model. |
| **NH** | Number of Heads | Number of attention heads. |
| **HS** | Head Size | Dimensionality of each head (`C / NH`). |
| **OC** | Output Channels | Used in matmuls to denote the output feature dimension. |

**Sources:** [train_gpt2.cu:87-94](), [train_gpt2.c:33-33]()

---

## Data Structures and Memory Layout

### ParameterTensors vs. ActivationTensors
The model state is split into two primary structs in the CUDA implementation to manage memory efficiently.

*   **`ParameterTensors`**: Holds the weights and biases of the model. These are typically persistent and updated by the optimizer. [train_gpt2.cu:98-115]()
*   **`ActivationTensors`**: Holds the intermediate values (hidden states) produced during the forward pass. These are required for the backward pass to calculate gradients. [train_gpt2.cu:170-193]()

### Flat Memory Layout
Unlike framework-based implementations that use complex objects, `llm.c` often allocates one large contiguous block of memory and points individual tensor pointers into it. This minimizes allocation overhead and simplifies serialization.

**Diagram: Memory Allocation to Code Entity Space**

```mermaid
graph TD
    subgraph "Allocation Logic"
        M1["cudaMalloc (Total Bytes)"] -- "Contiguous Block" --> M2["params_memory"]
    end

    subgraph "Code Entity Space (ParameterTensors)"
        M2 --> P1["wte: (V, C)"]
        M2 --> P2["wpe: (maxT, C)"]
        M2 --> P3["ln1w: (L, C)"]
        M2 --> P4["...others"]
    end

    subgraph "Functions"
        F1["malloc_and_point_parameters"] -- "initializes" --> P1
        F1 -- "initializes" --> P2
    end
```
**Sources:** [train_gpt2.cu:147-168](), [train_gpt2.cu:243-268]()

---

## Precision Modes and Types

The codebase supports multiple precision levels, toggled via `PRECISION` flags in the `Makefile`.

*   **`floatX`**: A type alias used throughout the kernels. It resolves to `float` (FP32), `__nv_bfloat16` (BF16), or `half` (FP16) depending on the build configuration. [dev/cuda/common.h:186-187]()
*   **`floatN`**: Typically used for "Native" precision, often matching `floatX` but sometimes used for master weights in mixed-precision training.
*   **Mixed Precision**: Training where activations and gradients are in 16-bit (BF16/FP16) while the optimizer states and master weights remain in 32-bit (FP32) for stability. [train_gpt2.cu:315-325]()

**Sources:** [dev/cuda/common.h:184-192](), [Makefile:109-127]()

---

## Distributed Training (ZeRO)

`llm.c` implements Zero Redundancy Optimizer (ZeRO) techniques to scale training across multiple GPUs using NCCL.

*   **`MultiGpuConfig`**: A struct containing the process rank, total processes, and NCCL communicators. [llmc/zero.cuh:61-79]()
*   **ZeRO-1 (OSS)**: Optimizer State Sharding. Each GPU only stores and updates a fraction (1/N) of the optimizer states (m, v) and master weights. [llmc/zero.cuh:68-68]()
*   **ReduceScatter / AllGather**: Collective operations used to synchronize gradients and weights across shards. [llmc/zero.cuh:70-70]()

**Sources:** [llmc/zero.cuh:61-83](), [train_gpt2.cu:65-71]()

---

## Kernel Optimization Techniques

### Packed128 / Vectorization
A technique to force the CUDA compiler to use 128-bit load/store instructions (`LDG.128`, `STS.128`).
*   **`Packed128<T>`**: A struct aligned to 16 bytes that wraps multiple elements of type `T`. [dev/cuda/common.h:108-150]()
*   **`load128` / `store128`**: Inline functions to perform vectorized memory access. [dev/cuda/common.h:156-174]()

### Warp and Block Reductions
Efficiently summing values across threads without global memory bottlenecks.
*   **`warpReduceSum`**: Uses `__shfl_xor_sync` to sum values within a 32-thread warp. [dev/cuda/common.h:16-21]()
*   **`blockReduce`**: A template function that combines warp-level shuffles with shared memory to reduce an entire thread block. [dev/cuda/common.h:29-54]()

### Streaming Hints
*   **`.cs` (Streaming Cache Hint)**: Used in `__ldcs` and `__stcs` to tell the GPU that data is accessed once and should not pollute the L1/L2 caches, preserving cache for frequently reused data like weights. [train_gpt2_fp32.cu:155-160]()

**Sources:** [dev/cuda/common.h:108-174](), [dev/cuda/common.h:16-54](), [train_gpt2_fp32.cu:155-160]()

---

## Model Architecture Components

### Positional Embeddings
*   **WTE (Weight Token Embedding)**: Map token IDs to vectors. [train_gpt2.c:40-40]()
*   **WPE (Weight Positional Embedding)**: Map token positions to vectors (used in GPT-2). [train_gpt2.c:41-41]()
*   **RoPE (Rotary Positional Embedding)**: A relative encoding scheme used in LLaMA-3.1 that rotates query/key vectors. [train_llama3.py:6-6](), [train_llama3.py:104-114]()

### Attention Variants
*   **Causal Self-Attention**: Standard attention with a triangular mask to prevent looking at future tokens. [train_gpt2.py:48-86]()
*   **GQA (Grouped Query Attention)**: Used in LLaMA-3.1 where multiple query heads share a single key/value head to reduce memory bandwidth. [train_llama3.py:7-7](), [train_llama3.py:59-68]()
*   **Flash Attention**: An IO-aware attention algorithm. `llm.c` integrates this via `cuDNN`. [train_gpt2.cu:52-54](), [README.md:120-121]()

**Sources:** [train_gpt2.c:35-58](), [train_llama3.py:104-114](), [train_llama3.py:159-180]()

---

## Data Pipeline Conventions

### Binary Shard Format
Data is stored in `.bin` files with a specific header:
1.  **Magic Number**: `0x4c4c4d43` (LLMC in ASCII).
2.  **Version**: Integer version of the format.
3.  **Header**: 1024 bytes containing metadata (token count, etc.).
4.  **Tokens**: Contiguous stream of `uint16_t` (GPT-2) or `uint32_t` (LLaMA) token IDs.

**Sources:** [dev/data/fineweb.py:91-94](), [README.md:94-94]()

**Diagram: Data Flow from Raw Text to Training Tokens**

```mermaid
graph LR
    subgraph "Preprocessing (Python)"
        T1["Raw Text (FineWeb)"] -- "tiktoken / AutoTokenizer" --> T2["Token IDs"]
        T2 -- "write_datafile" --> T3["Shard .bin Files"]
    end

    subgraph "Loading (C/CUDA)"
        T3 -- "fopenCheck / freadCheck" --> L1["DataLoader"]
        L1 -- "dataloader_next_batch" --> L2["GPU Input Buffer (inp)"]
    end

    subgraph "Training Loop"
        L2 --> K1["encoder_forward"]
        K1 --> K2["Transformer Blocks"]
    end
```
**Sources:** [dev/data/fineweb.py:79-90](), [llmc/dataloader.h:28-29](), [train_gpt2.cu:17-20]()