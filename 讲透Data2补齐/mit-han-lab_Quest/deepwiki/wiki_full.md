# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)

</details>



Quest is a query-aware sparsity framework for efficient long-context large language model (LLM) inference. It reduces memory bandwidth consumption during attention computation by selectively loading only critical portions of the key-value (KV) cache based on query-dependent token criticality estimation.

## Purpose and Motivation

As context windows for LLMs expand to 128K or 1M tokens, inference speed degrades significantly. The primary bottleneck is loading large KV caches during self-attention—a memory bandwidth-bound operation. While previous work (H2O, StreamingLLM) showed that a small subset of critical tokens dominates attention outcomes, Quest recognizes that **token criticality is query-dependent**.

### Key Innovation

Quest implements a query-aware token criticality estimation algorithm with three core mechanisms:

1. **Page-based KV Cache Organization**: The `paged_kv_t` structure [kernels/include/decode/decode_page.cuh]() organizes the KV cache into fixed-size pages (default 16 tokens per page)
2. **Min/Max Metadata Tracking**: Each page maintains min/max Key values for efficient criticality estimation without loading actual data
3. **Selective Page Loading**: Only the top-K critical pages (controlled by `token_budget` parameter) are loaded for attention computation

This approach achieves:
- Up to **7.03× self-attention speedup**
- Up to **2.23× end-to-end inference latency reduction**
- **Negligible accuracy loss** on long-context benchmarks

For installation instructions, see [Installation](#1.1). For quick usage examples, see [Quick Start](#1.2).

Sources:
- [README.md:1-17]()
- [README.md:102-104]()

## System Architecture

### High-Level Component Overview

Quest consists of four primary layers, each with distinct responsibilities:

```mermaid
graph TB
    subgraph "Quest Framework Core"
        QuestAttn["QuestAttention Module<br/>quest/models/QuestAttention.py"]
        KVCache["paged_kv_t Structure<br/>kernels/include/decode/decode_page.cuh"]
        CUDAKernels["CUDA Kernels<br/>AppendPagedKVCache*<br/>QKApplyRotaryInPlace"]
    end
    
    subgraph "Model Integration Layer"
        HFPatch["Model Patching<br/>evaluation/llama.py<br/>evaluation/mistral.py"]
        FlashAttn["Flash Attention 2<br/>optimized baseline"]
        QuestModel["quest.LlamaForCausalLM<br/>quest.MistralForCausalLM"]
    end
    
    subgraph "Python Bindings"
        PyBind["_kernels Module<br/>quest/ops/csrc/"]
        TorchOps["PyTorch Operators<br/>torch.ops.quest.*"]
    end
    
    subgraph "Evaluation & Benchmarking"
        LongBench["LongBench Tasks<br/>evaluation/pred/"]
        Passkey["Passkey Retrieval<br/>evaluation/passkey.py"]
        PPL["PG-19 Perplexity<br/>evaluation/ppl_eval.py"]
        Bench["Efficiency Benchmarks<br/>scripts/bench_*.sh"]
    end
    
    CUDAKernels --> PyBind
    PyBind --> TorchOps
    TorchOps --> QuestAttn
    QuestAttn --> KVCache
    QuestAttn --> QuestModel
    HFPatch --> QuestModel
    FlashAttn --> QuestModel
    
    QuestModel --> LongBench
    QuestModel --> Passkey
    QuestModel --> PPL
    QuestModel --> Bench
```

**Core Layer**: The `QuestAttention` class [quest/models/QuestAttention.py]() implements query-aware page selection. It manages the `paged_kv_t` structure and coordinates CUDA kernel invocations.

**Integration Layer**: Model-specific patching code [evaluation/llama.py]() and [evaluation/mistral.py]() replaces standard attention with `QuestAttention` in HuggingFace Transformers models.

**Bindings Layer**: PyBind11 operators [quest/ops/csrc/]() expose CUDA kernels to PyTorch via the `_kernels` extension module, accessible as `torch.ops.quest.*`.

**Evaluation Layer**: Comprehensive benchmarks test accuracy (LongBench, Passkey, PG-19) and efficiency (kernel-level and end-to-end) across multiple token budgets.

Sources:
- [README.md:105-106]()
- [quest/models/QuestAttention.py]()
- [evaluation/llama.py]()
- [evaluation/mistral.py]()
- [quest/ops/CMakeLists.txt]()

## Inference Pipeline

Quest operates in two distinct phases: **prefill** and **decode**. Each phase uses specialized CUDA kernels optimized for its access patterns.

### Two-Phase Inference Architecture

```mermaid
flowchart TB
    subgraph "Prefill Phase"
        Input["Input Prompt<br/>up to 128K tokens"]
        Tokenizer["AutoTokenizer.encode"]
        PrefillAttn["QuestAttention.forward<br/>full_cache=True"]
        PrefillKV["AppendPagedKVCachePrefill<br/>kernels/src/append_paged_kv_cache.cu"]
        InitCache["Initialize paged_kv_t<br/>with min/max metadata"]
    end
    
    subgraph "Decode Phase Loop"
        DecodeAttn["QuestAttention.forward<br/>single token"]
        Criticality["compute_quantized_weight<br/>query @ min/max"]
        TopK["select_pages_topk<br/>based on token_budget"]
        DecodeKV["AppendPagedKVCacheDecode<br/>append new K/V"]
        FlashAttn2["flash_attn_with_kvcache<br/>on selected pages"]
        Sample["Sampling<br/>top-k/top-p"]
    end
    
    Input --> Tokenizer
    Tokenizer --> PrefillAttn
    PrefillAttn --> PrefillKV
    PrefillKV --> InitCache
    InitCache --> DecodeAttn
    
    DecodeAttn --> Criticality
    Criticality --> TopK
    TopK --> DecodeKV
    DecodeKV --> FlashAttn2
    FlashAttn2 --> Sample
    Sample --> DecodeAttn
```

### Prefill Phase

During prefill, the entire input context is processed in a single forward pass:

1. **Tokenization**: Input text converted to token IDs via `AutoTokenizer`
2. **Full Attention**: `QuestAttention.forward()` processes all tokens with full KV cache
3. **Cache Initialization**: `AppendPagedKVCachePrefill` [kernels/src/append_paged_kv_cache.cu]() populates `paged_kv_t` and computes min/max metadata per page
4. **RoPE Application**: `QKApplyRotaryInPlace` [kernels/src/qk_apply_rope.cu]() applies rotary position embeddings

### Decode Phase

Token generation proceeds autoregressively with query-aware page selection:

1. **Query Projection**: Current token projected via `self.q_proj`
2. **Criticality Estimation**: `compute_quantized_weight()` approximates attention scores using query vector and cached min/max values per page
3. **Page Selection**: `select_pages_topk()` selects top-K pages based on `token_budget` parameter (e.g., 256, 512, 2048)
4. **KV Update**: `AppendPagedKVCacheDecode` appends new key/value to selected pages
5. **Sparse Attention**: `flash_attn_with_kvcache()` computes attention only on selected pages
6. **Sampling**: Generated logits sampled to produce next token

The `token_budget` parameter controls the memory-accuracy tradeoff. Lower budgets (256-512) maximize speedup; higher budgets (8192-32768) approximate full attention.

Sources:
- [README.md:14-17]()
- [quest/models/QuestAttention.py]()
- [kernels/src/append_paged_kv_cache.cu]()
- [kernels/src/qk_apply_rope.cu]()

## Core Implementation Components

### QuestAttention Module

The `QuestAttention` class [quest/models/QuestAttention.py]() is the primary interface replacing standard attention in transformer models. Key methods:

| Method | Purpose |
|--------|---------|
| `quest_init()` | Initializes page table and metadata structures for KV cache |
| `forward()` | Main attention computation with query-aware page selection |
| `compute_quantized_weight()` | Estimates page criticality using query and min/max metadata |
| `select_pages_topk()` | Selects top-K critical pages based on token budget |

The module integrates with HuggingFace Transformers by replacing the attention layer in `LlamaForCausalLM` and `MistralForCausalLM`:

> Based on the [Huggingface Transformers](https://github.com/huggingface/transformers/blob/main/src/transformers/models/llama/modeling_llama.py), we enable a KV-Cache manager which supports query-aware sparsity as shown in `quest/models/QuestAttention.py`.

Sources:
- [README.md:106-107]()
- [quest/models/QuestAttention.py]()

### Paged KV Cache Data Structure

The `paged_kv_t` structure [kernels/include/decode/decode_page.cuh]() organizes KV cache with the following schema:

```mermaid
graph LR
    subgraph "paged_kv_t Structure"
        PageTable["page_table<br/>int32_t* indices"]
        KData["k_data<br/>paged key tensors"]
        VData["v_data<br/>paged value tensors"]
        MinMax["min_values / max_values<br/>per-page metadata"]
    end
    
    subgraph "Page Organization"
        Page0["Page 0<br/>tokens 0-15"]
        Page1["Page 1<br/>tokens 16-31"]
        PageN["Page N<br/>tokens N*16 to N*16+15"]
    end
    
    PageTable --> Page0
    PageTable --> Page1
    PageTable --> PageN
    
    KData --> Page0
    VData --> Page0
    MinMax --> Page0
```

**Key Features**:
- **Page Size**: 16 tokens per page (configurable via `page_size` parameter)
- **Min/Max Metadata**: Each page stores min/max values across the key dimension, enabling efficient criticality estimation without loading full data
- **Indirection**: `page_table` provides indirection for non-contiguous page allocation
- **Memory Layout**: Optimized for coalesced GPU memory access

Sources:
- [kernels/include/decode/decode_page.cuh]()

### CUDA Kernel Operations

Quest implements specialized CUDA kernels for page-based KV cache operations:

```mermaid
graph TB
    subgraph "Prefill Kernels"
        PrefillKV["AppendPagedKVCachePrefill<br/>kernels/src/append_paged_kv_cache.cu"]
        PrefillRoPE["apply_rope_prefill<br/>batch processing"]
    end
    
    subgraph "Decode Kernels"
        DecodeKV["AppendPagedKVCacheDecode<br/>single token append"]
        DecodeRoPE["QKApplyRotaryInPlace<br/>kernels/src/qk_apply_rope.cu"]
    end
    
    subgraph "Attention Kernels"
        FlashAttn["flash_attn_with_kvcache<br/>from flash-attn library"]
        PagedAttn["sparse attention<br/>on selected pages"]
    end
    
    PrefillKV --> FlashAttn
    DecodeKV --> PagedAttn
    PrefillRoPE --> PrefillKV
    DecodeRoPE --> DecodeKV
```

**Kernel Specifications**:

| Kernel | File | Purpose |
|--------|------|---------|
| `AppendPagedKVCachePrefill` | [kernels/src/append_paged_kv_cache.cu]() | Batch append K/V during prefill, compute min/max metadata |
| `AppendPagedKVCacheDecode` | [kernels/src/append_paged_kv_cache.cu]() | Single-token append during decode, update metadata |
| `QKApplyRotaryInPlace` | [kernels/src/qk_apply_rope.cu]() | Apply RoPE to query and key tensors in-place |

These kernels are exposed to Python via PyBind11 [quest/ops/csrc/]() and built using:

```
cd quest/ops
bash setup.sh
```

Sources:
- [README.md:51-56]()
- [quest/ops/CMakeLists.txt]()
- [kernels/src/append_paged_kv_cache.cu]()
- [kernels/src/qk_apply_rope.cu]()

## Model Integration and Support

### Integration Architecture

Quest integrates with HuggingFace Transformers through model-specific patching:

```mermaid
graph TB
    subgraph "Original Models"
        HFLlama["transformers.LlamaForCausalLM"]
        HFMistral["transformers.MistralForCausalLM"]
    end
    
    subgraph "Patching Layer"
        LlamaPatch["evaluation/llama.py<br/>patch_llama_attention()"]
        MistralPatch["evaluation/mistral.py<br/>patch_mistral_attention()"]
    end
    
    subgraph "Quest Models"
        QuestLlama["quest.LlamaForCausalLM<br/>with QuestAttention"]
        QuestMistral["quest.MistralForCausalLM<br/>with QuestAttention"]
    end
    
    HFLlama --> LlamaPatch
    HFMistral --> MistralPatch
    LlamaPatch --> QuestLlama
    MistralPatch --> QuestMistral
```

The patching process:
1. Loads pre-trained HuggingFace model
2. Replaces each `LlamaAttention` / `MistralAttention` layer with `QuestAttention`
3. Initializes paged KV cache structures via `quest_init()`
4. Preserves original weights—no retraining required

Sources:
- [evaluation/llama.py]()
- [evaluation/mistral.py]()

### Supported Model Families

Quest supports multiple model families with extended context windows:

| Model Family | Max Context Length | Configuration File | Status |
|--------------|-------------------|-------------------|--------|
| LongChat-7B-v1.5-32K | 32K tokens | `model2path.json` | ✓ Stable |
| Yarn-Llama-2-7B-128K | 128K tokens | `model2path.json` | ✓ Stable |
| Llama-3.1-8B-Instruct | 128K tokens | `model2path.json` | ✓ Recent |
| Mistral-v0.3-7B | 32K tokens | `model2path.json` | ✓ Recent |

Recent updates:
> [2024/10] 🔥 We released Quest support for the **Llama-3.1** and **Mistral-v0.3** model family!

All models use configuration files in `evaluation/configs/`:
- `model2path.json`: Maps model names to HuggingFace paths
- `model2maxlen.json`: Specifies maximum context length per model

Sources:
- [README.md:8-9]()
- [README.md:58-59]()
- [evaluation/configs/model2path.json]()
- [evaluation/configs/model2maxlen.json]()

## Performance Characteristics

### Speedup Results

Quest achieves significant performance improvements over full-cache attention baselines:

| Metric | Improvement | Evaluation Method |
|--------|-------------|------------------|
| Self-attention speedup | Up to 7.03× | Kernel-level benchmarks with NVBench |
| End-to-end inference latency reduction | Up to 2.23× | Text generation on 32K-128K contexts |
| Accuracy impact | Negligible | LongBench, Passkey, PG-19 perplexity |

### Token Budget Trade-offs

The `token_budget` parameter controls the memory-accuracy trade-off:

| Token Budget | Use Case | Expected Speedup | Accuracy |
|-------------|----------|-----------------|----------|
| 256-512 | Maximum efficiency, simple tasks | 4-7× attention speedup | Slight degradation |
| 1024-2048 | Balanced, most long-context tasks | 2-4× attention speedup | Minimal degradation |
| 8192-32768 | High accuracy, complex reasoning | 1.2-1.5× attention speedup | Near-identical |

The following visualization from the README demonstrates end-to-end efficiency:

![End-to-end efficiency](./assets/figures/fig_e2e.png)

**Evaluation Hardware**:
- NVIDIA Ada6000 GPU
- NVIDIA RTX 4090 GPU
- CUDA 12.4

**Evaluation Datasets**:
- LongBench: 6 tasks including qasper, narrativeqa, hotpotqa
- Passkey Retrieval: Information retrieval at varying depths
- PG-19: Perplexity on continuous text (8192 token sequences)

Sources:
- [README.md:16-17]()
- [README.md:102-104]()
- [README.md:58-73]()
- [README.md:76]()

## Evaluation Framework

Quest provides a comprehensive two-dimensional evaluation strategy covering accuracy and efficiency:

### Accuracy Benchmarks

```mermaid
graph TB
    subgraph "Accuracy Evaluation Suite"
        LongBench["LongBench<br/>evaluation/pred/*.py"]
        Passkey["Passkey Retrieval<br/>evaluation/passkey.py"]
        PG19["PG-19 Perplexity<br/>evaluation/ppl_eval.py"]
    end
    
    subgraph "LongBench Tasks"
        Task1["qasper<br/>question answering"]
        Task2["narrativeqa<br/>reading comprehension"]
        Task3["hotpotqa<br/>multi-hop reasoning"]
        Task4["triviaqa<br/>knowledge retrieval"]
        Task5["repobench-p<br/>code completion"]
        Task6["lcc<br/>Chinese tasks"]
    end
    
    subgraph "Configuration"
        Configs["evaluation/configs/<br/>dataset2prompt.json<br/>dataset2maxlen.json"]
    end
    
    LongBench --> Task1
    LongBench --> Task2
    LongBench --> Task3
    LongBench --> Task4
    LongBench --> Task5
    LongBench --> Task6
    
    Configs --> LongBench
    Configs --> Passkey
    Configs --> PG19
```

**Evaluation Scripts**:
- `scripts/passkey.sh`: Passkey retrieval across multiple depths and context lengths
- `scripts/longbench.sh`: LongBench evaluation with different token budgets
- `scripts/ppl_eval.sh`: PG-19 perplexity measurement

Sources:
- [README.md:58-73]()
- [scripts/passkey.sh]()
- [scripts/longbench.sh]()
- [scripts/ppl_eval.sh]()

### Efficiency Benchmarks

```mermaid
graph TB
    subgraph "Kernel-Level"
        UnitTests["Unit Tests<br/>kernels/src/test/<br/>googletest framework"]
        NVBench["Performance Benchmarks<br/>kernels/src/bench/<br/>NVBench profiling"]
    end
    
    subgraph "End-to-End"
        E2EBench["Text Generation<br/>scripts/bench_textgen.py"]
        Profile["Profiling<br/>scripts/profile_textgen.py"]
    end
    
    subgraph "Test Execution"
        Run1["./test_batch_decode<br/>correctness verification"]
        Run2["./bench_batch_decode<br/>throughput measurement"]
        Run3["bench_efficiency_e2e.sh<br/>full pipeline"]
    end
    
    UnitTests --> Run1
    NVBench --> Run2
    E2EBench --> Run3
    Profile --> Run3
```

**Benchmark Scripts**:
- `scripts/bench_efficiency_e2e.sh`: End-to-end inference benchmarks
- `scripts/bench_kernels.sh`: Kernel-level performance comparison with FlashInfer baseline

**Testing Commands**:
```bash
# Kernel correctness
cd kernels/build
./test_batch_decode

# Kernel performance  
./bench_batch_decode -a seqlen=4096 -a page_budget=[64,512]

# End-to-end benchmarks
bash scripts/bench_efficiency_e2e.sh
```

Sources:
- [README.md:75-116]()
- [scripts/bench_efficiency_e2e.sh]()
- [scripts/bench_kernels.sh]()

## Quick Usage Examples

Quest provides example scripts demonstrating basic usage:

### Text Generation Example

```bash
python3 scripts/example_textgen.py
```

Demonstrates long-context summarization with `LongChat-7B-v1.5-32K` model. Sample output:

![Example output](./assets/figures/fig-examples.png)

### Interactive Demo

```bash
python3 scripts/example_demo.py
```

Provides a text user interface (TUI) comparing Quest against baselines:
- Standard Transformers with full KV cache
- FlashInfer baseline
- Quest with configurable token budgets (256, 512, 1024, 2048)

The demo visualizes speedup for custom input prompts (up to 32K tokens).

![Interactive demo](./assets/figures/demo.gif)

Example speedup: Quest with 2048 token budget achieves 1.7× speedup on FP16 LongChat-7B-v1.5-32K with 32K input.

Sources:
- [README.md:118-126]()
- [scripts/example_textgen.py]()
- [scripts/example_demo.py]()

## Related Wiki Pages

For detailed information about specific components, see:
- [Query-Aware Sparsity](#2.1)
- [Paged KV Cache](#2.2)
- [Quest Attention Mechanism](#2.3)
- [CUDA Kernels](#3.1)
- [Model Integration](#3.2)
- [PyTorch Extension](#3.3)
- [Text Generation Examples](#4.1)
- [Evaluation](#5)

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [pyproject.toml](pyproject.toml)

</details>



This page provides detailed instructions for installing Quest, a query-aware sparsity system for efficient long-context LLM inference. This guide covers all prerequisites, dependencies, and build steps required to set up Quest for development or evaluation purposes. For information about using Quest after installation, see [Usage](#4).

## Overview of Installation Process

The Quest installation involves several key steps: setting up the environment, installing dependencies, and building the necessary components including CUDA kernels and PyTorch extensions.

```mermaid
flowchart TD
    A["Clone Repository with Submodules"] --> B["Setup Conda Environment"]
    B --> C["Install Python Dependencies"]
    C --> D["Install Flash-Attention"]
    D --> E["Build RAFT Library"]
    E --> F["Build PyTorch Extensions"]
    
    subgraph "Optional Steps"
        G["Compile Kernel Benchmarks"]
    end
    
    E --> G
    F --> H["Installation Complete"]
    G --> H
```

Sources: [README.md:19-56]()

## Prerequisites

Before installing Quest, ensure your system meets the following requirements:

| Requirement | Specification |
|-------------|---------------|
| **CUDA** | Version 12.x recommended (tested with 12.4) |
| **Python** | 3.10 |
| **GPU** | NVIDIA GPU with sufficient memory (tested on Ada6000 and RTX4090) |
| **CMake** | Version ≥ 3.26.4 |

Sources: [README.md:37-43](), [README.md:76]()

## Submodule Dependencies

Quest relies on several Git submodules that provide essential functionality:

```mermaid
graph TD
    A["Quest"] --> B["flashinfer"]
    A --> C["googletest"]
    A --> D["nvbench"]
    A --> E["pybind11"]
    A --> F["raft"]
    
    B["flashinfer<br>Efficient LLM inference kernels"]
    C["googletest<br>Testing framework"]
    D["nvbench<br>GPU kernel benchmarking"]
    E["pybind11<br>Python C++ binding"]
    F["raft<br>RAPIDS Algorithms library"]
```

Sources: [.gitmodules:1-16]()

## Step-by-Step Installation

### 1. Clone the Repository

First, clone the Quest repository including all submodules:

```bash
git clone --recurse-submodules https://github.com/mit-han-lab/quest
cd quest
```

Sources: [README.md:20-24]()

### 2. Set Up Python Environment

Create and activate a Conda environment for Quest:

```bash
conda create -yn quest python=3.10
conda activate quest
```

Sources: [README.md:27-28]()

### 3. Install Python Dependencies

Install Quest and its Python dependencies:

```bash
# Install Quest in development mode
pip install -e .

# Install Flash-Attention dependencies
pip install ninja packaging
pip install flash-attn==2.6.3 --no-build-isolation
```

The `-e` flag installs Quest in development mode, allowing you to modify the code without reinstalling.

Sources: [README.md:30-35]()

### 4. Install CMake

Ensure you have CMake (version ≥ 3.26.4) installed:

```bash
conda install cmake
```

Sources: [README.md:37-38]()

### 5. Build RAFT Library

RAFT provides essential CUDA primitives used by Quest:

```bash
cd kernels/3rdparty/raft
./build.sh libraft
cd ../../..  # Return to project root
```

Sources: [README.md:40-43]()

### 6. Build PyTorch Extensions

Build the Quest operators implemented as PyTorch extensions:

```bash
cd quest/ops
bash setup.sh
cd ../..  # Return to project root
```

This step compiles the custom CUDA kernels and binds them to Python through PyBind11.

Sources: [README.md:51-56]()

### 7. (Optional) Compile Kernel Benchmarks

If you want to run kernel benchmarks, compile them separately:

```bash
cd kernels
mkdir build && cd build
cmake ..
make -j
```

This builds the benchmark utilities for evaluating kernel performance.

Sources: [README.md:44-50]()

## Python Dependencies

Quest depends on the following Python packages, which are automatically installed by `pip install -e .`:

| Package | Version | Purpose |
|---------|---------|---------|
| torch | 2.5.0 | Deep learning framework |
| transformers | 4.45.2 | Hugging Face Transformers library |
| accelerate | 1.0.1 | Distributed training utilities |
| sentencepiece | 0.2.0 | Tokenization support |
| datasets | 3.0.1 | Dataset handling |
| flash-attn | 2.6.3 | Flash Attention implementation |
| *Additional libraries* | Various | Visualization, text processing, etc. |

Sources: [pyproject.toml:9-28]()

## Verifying Installation

To verify that Quest has been installed correctly, run the included tests:

```bash
# Test CUDA kernels
cd kernels/build
./test_batch_decode  # or any other operator

# Test Python bindings
cd quest/tests
PYTHONPATH=$PYTHONPATH:../../ pytest
```

You can also try running a simple example to ensure everything works:

```bash
python scripts/example_textgen.py
```

Sources: [README.md:81-90](), [README.md:121-122]()

## Installation Architecture

The following diagram shows how the installed components relate to each other in the Quest architecture:

```mermaid
graph TD
    A["Python Application"] --> B["Quest Python API"]
    B --> C["PyTorch Extensions<br>(quest/ops)"]
    C --> D["CUDA Kernels<br>(kernels/)"]
    
    B --> E["QuestAttention<br>(quest/models/QuestAttention.py)"]
    E --> F["Transformers Integration<br>(evaluation/llama.py, mistral.py)"]
    
    D --> G["FlashInfer<br>(kernels/3rdparty/flashinfer)"]
    D --> H["RAFT<br>(kernels/3rdparty/raft)"]
    
    I["PyBind11<br>(kernels/3rdparty/pybind)"] --> C
    
    subgraph "Testing Framework"
        J["GoogleTest<br>(kernels/3rdparty/googletest)"]
        K["NVBench<br>(kernels/3rdparty/nvbench)"]
    end
    
    D --> J
    D --> K
```

Sources: [README.md:77-90](), [README.md:106](), [.gitmodules:1-16]()

## Troubleshooting

### Common Issues

1. **CUDA Version Mismatch**: Ensure your CUDA version is compatible with the installed PyTorch version.
   
2. **Build Failures**: If you encounter build failures, check that you have the correct versions of CMake and the CUDA toolkit installed.
   
3. **Missing Submodules**: If you see errors about missing files in submodules, ensure you cloned with `--recurse-submodules` or run:
   ```bash
   git submodule update --init --recursive
   ```

4. **Flash-Attention Installation Issues**: For issues with Flash-Attention, try installing with:
   ```bash
   FLASH_ATTENTION_SKIP_CUDA_BUILD=1 pip install flash-attn==2.6.3
   ```

Sources: [README.md:20-24](), [README.md:33-35]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [scripts/bench_textgen.py](scripts/bench_textgen.py)
- [scripts/example_demo.py](scripts/example_demo.py)
- [scripts/example_textgen.py](scripts/example_textgen.py)
- [scripts/profile_textgen.py](scripts/profile_textgen.py)

</details>



This page provides minimal working examples to get started with Quest for long-context LLM inference. It demonstrates basic model loading, Quest initialization, and text generation with code snippets you can run immediately after installation.

For detailed installation instructions, see [Installation](#1.1). For comprehensive usage patterns and advanced features, see [Text Generation](#4.1) and [Interactive Demo](#4.2).

---

## Overview

Quest extends Hugging Face Transformers models with query-aware sparsity. The basic workflow involves three steps:

1. Load a model using Quest's extended model class
2. Initialize Quest with `quest_init()` to configure the paged KV cache
3. Generate text using standard Hugging Face APIs

The key difference from standard transformers is the addition of a single `quest_init()` call that enables the query-aware sparse attention mechanism.

**Sources:** [README.md:118-127](), [scripts/example_textgen.py:1-41]()

---

## Basic Workflow Diagram

```mermaid
flowchart LR
    Import["Import quest.LlamaForCausalLM"]
    Load["model = LlamaForCausalLM.from_pretrained()"]
    Init["model.quest_init()<br/>page_size, max_seq_len,<br/>token_budget"]
    Tokenize["tokenizer.encode(prompt)"]
    Generate["model.generate()<br/>use_cache=True"]
    Output["Decoded output"]
    
    Import --> Load
    Load --> Init
    Init --> Tokenize
    Tokenize --> Generate
    Generate --> Output
    
    style Init fill:#fff,stroke:#333,stroke-width:2px
```

**Sources:** [scripts/example_textgen.py:21-40]()

---

## Minimal Example

This example shows the simplest way to use Quest for text generation:

```python
from transformers import AutoTokenizer
import torch
from quest import LlamaForCausalLM

# Configuration
MODEL_PATH = "/path/to/llama-model"
DEVICE = torch.device("cuda:0")
DTYPE = torch.float16

# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = LlamaForCausalLM.from_pretrained(
    MODEL_PATH, 
    device_map=DEVICE, 
    torch_dtype=DTYPE
)

# Initialize Quest
model.quest_init(
    page_size=16,
    max_seq_len=8192,
    token_budget=1024
)

# Generate text
prompt = "Your prompt here"
inputs = tokenizer(prompt, return_tensors="pt").to(DEVICE)
generate_ids = model.generate(
    inputs.input_ids,
    max_length=2048,
    use_cache=True
)

# Decode output
output = tokenizer.batch_decode(
    generate_ids, 
    skip_special_tokens=True
)[0]
print(output)
```

**Key Points:**
- Import `LlamaForCausalLM` from `quest`, not `transformers`
- Call `quest_init()` after loading the model, before generation
- Use `use_cache=True` in `generate()` to leverage Quest's KV cache management

**Sources:** [scripts/example_textgen.py:1-41]()

---

## Quest vs Standard Transformers

The following table compares Quest usage with standard Hugging Face Transformers:

| Aspect | Standard Transformers | Quest |
|--------|----------------------|-------|
| **Import** | `from transformers import LlamaForCausalLM` | `from quest import LlamaForCausalLM` |
| **Model Loading** | `LlamaForCausalLM.from_pretrained(...)` | Same API |
| **Initialization** | None required | `model.quest_init(page_size, max_seq_len, token_budget)` |
| **Generation** | `model.generate(...)` | Same API with `use_cache=True` |
| **Memory Efficiency** | O(sequence_length) | O(token_budget) |
| **Cleanup** | Automatic | `model.quest_clear()` between runs |

**Sources:** [scripts/example_textgen.py:21-29](), [scripts/example_demo.py:265-289]()

---

## Code Entity Mapping

```mermaid
graph TB
    subgraph "Python API"
        QuestLlama["quest.LlamaForCausalLM<br/>(extends HF model)"]
        QuestInit["model.quest_init()<br/>parameters: page_size,<br/>max_seq_len, token_budget"]
        Generate["model.generate()<br/>use_cache=True"]
        Clear["model.quest_clear()"]
    end
    
    subgraph "Quest Controller"
        QAttention["QuestAttention<br/>(attention layer)"]
        KVManager["Paged KV Cache<br/>(paged_kv_t)"]
        Selection["Page Selection<br/>(token criticality)"]
    end
    
    subgraph "CUDA Backend"
        Prefill["AppendPagedKVCachePrefill"]
        Decode["AppendPagedKVCacheDecode"]
        RoPE["QKApplyRotaryInPlace"]
    end
    
    QuestLlama --> QuestInit
    QuestInit --> QAttention
    QuestInit --> KVManager
    Generate --> QAttention
    QAttention --> Selection
    Selection --> KVManager
    KVManager --> Prefill
    KVManager --> Decode
    QAttention --> RoPE
    Clear --> KVManager
    
    style QuestInit fill:#fff,stroke:#333,stroke-width:3px
    style QuestLlama fill:#fff,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:106](), [scripts/bench_textgen.py:63-69]()

---

## Key Parameters

The `quest_init()` method accepts the following parameters:

| Parameter | Type | Description | Typical Values |
|-----------|------|-------------|----------------|
| `page_size` | int | Tokens per page in KV cache | 16 (recommended) |
| `max_seq_len` | int | Maximum sequence length | 8192, 32768, 131072 |
| `token_budget` | int | Maximum tokens to load per attention | 256-32768 |
| `dtype` | torch.dtype | Data type for cache | torch.float16 |
| `device` | torch.device | CUDA device | torch.device("cuda:0") |

**Token Budget Guidelines:**
- **256-512**: Maximum memory efficiency, suitable for retrieval tasks
- **1024-2048**: Balanced efficiency and accuracy for most tasks
- **4096-8192**: High accuracy for complex reasoning
- **32768**: Equivalent to FlashInfer (no sparsity)

**Sources:** [scripts/bench_textgen.py:63-69](), [scripts/example_demo.py:73-76]()

---

## Running Example Scripts

Quest provides several example scripts demonstrating different usage patterns:

### Basic Text Generation

```bash
# Using Quest with token_budget=1024
python scripts/example_textgen.py --method quest --token_budget 1024

# Using standard HuggingFace (for comparison)
python scripts/example_textgen.py --method hg
```

This script demonstrates a single-turn generation with Quest and compares it against standard transformers.

**Sources:** [scripts/example_textgen.py:16-19](), [README.md:118-122]()

### Interactive Demo

```bash
# Compare Quest vs FlashInfer side-by-side
python scripts/example_demo.py
```

This TUI application compares Quest (token_budget=2048) against FlashInfer (token_budget=32768) or standard transformers, displaying:
- Real-time generation output
- Per-token latency statistics
- Side-by-side comparison

**Configuration:** Edit the `DemoSpec` list and `PromptPath` in [scripts/example_demo.py:291-298]() to customize models and prompts.

**Sources:** [scripts/example_demo.py:1-333](), [README.md:126]()

### Benchmarking

```bash
# Benchmark Quest with specific configuration
python scripts/bench_textgen.py \
    --model llama2-7b \
    --context_len 4096 \
    --decode_len 256 \
    --page_size 16 \
    --token_budget 1024 \
    --iteration 10
```

This script measures prefill and decode latency across multiple iterations.

**Sources:** [scripts/bench_textgen.py:40-103](), [README.md:108-111]()

---

## Quest Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Model as "quest.LlamaForCausalLM"
    participant QInit as "quest_init()"
    participant Layers as "model.layers[i].self_attn"
    participant Cache as "Paged KV Cache"
    
    User->>Model: from_pretrained(model_path)
    Model-->>User: Model loaded
    
    User->>QInit: quest_init(page_size, max_seq_len, token_budget)
    QInit->>Layers: Initialize QuestAttention
    Layers->>Cache: Allocate paged_kv_t structures
    Cache-->>Layers: Cache ready
    Layers-->>QInit: All layers configured
    QInit-->>User: Quest initialized
    
    User->>Model: generate(input_ids, use_cache=True)
    Model->>Layers: Forward pass with Quest attention
    Layers->>Cache: Selective page loading
    Cache-->>Layers: Critical pages
    Layers-->>Model: Output logits
    Model-->>User: Generated tokens
```

**Sources:** [scripts/bench_textgen.py:59-69](), [scripts/example_demo.py:71-76]()

---

## Common Patterns

### Pattern 1: Single Generation with Cleanup

```python
# Load and initialize
model = LlamaForCausalLM.from_pretrained(model_path, ...)
model.quest_init(page_size=16, max_seq_len=8192, token_budget=1024)

# Generate
output = model.generate(...)

# Clean up (optional, if running multiple independent generations)
model.quest_clear()
```

**Sources:** [scripts/bench_textgen.py:97]()

### Pattern 2: Multiple Generations in Loop

```python
for prompt in prompts:
    inputs = tokenizer(prompt, return_tensors="pt").to(device)
    output = model.generate(inputs.input_ids, use_cache=True)
    
    # Clear cache between independent generations
    model.quest_clear()
```

**Sources:** [scripts/bench_textgen.py:75-97]()

### Pattern 3: Custom Generation with Manual Forward Passes

```python
# Prefill phase
input_ids = torch.tensor(all_token_ids, device=device)
output = model(input_ids.unsqueeze(0), use_cache=True, past_key_values=None)
past_key_values = output.past_key_values

# Decode phase (token-by-token)
for _ in range(max_new_tokens):
    next_token_id = torch.tensor([last_token], device=device)
    output = model(
        next_token_id.unsqueeze(0), 
        use_cache=True, 
        past_key_values=past_key_values
    )
    past_key_values = output.past_key_values
    # Process logits to get next token...
```

**Sources:** [scripts/example_demo.py:136-174]()

---

## Parameter Configuration Table

The following table shows recommended configurations for different scenarios:

| Use Case | Context Length | Token Budget | Page Size | Expected Speedup |
|----------|---------------|--------------|-----------|------------------|
| Document QA (short answers) | 32K | 256-512 | 16 | 2.0-2.5× |
| Summarization | 32K | 1024-2048 | 16 | 1.5-2.0× |
| Long-form generation | 32K | 2048-4096 | 16 | 1.3-1.7× |
| High-accuracy retrieval | 128K | 4096-8192 | 16 | 1.2-1.5× |
| Baseline comparison | Any | 32768 | 16 | ≈ FlashInfer |

**Sources:** [README.md:102-104](), [scripts/example_demo.py:73-76]()

---

## Next Steps

After completing this quick start:

1. **Evaluate accuracy**: Run [LongBench Evaluation](#5.1) or [Passkey Retrieval](#5.2) to assess accuracy-efficiency tradeoffs
2. **Benchmark performance**: Use [Kernel Benchmarks](#6.1) or [End-to-End Benchmarks](#6.2) to measure speedups
3. **Explore advanced usage**: See [Text Generation](#4.1) for multi-turn conversations and streaming
4. **Configure models**: Review [Model Configuration](#4.3) for supported models and context lengths
5. **Understand internals**: Read [Query-Aware Sparsity](#2.1) and [Quest Attention Mechanism](#2.3) for implementation details

**Sources:** [README.md:57-116]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [evaluation/quest_attention.py](evaluation/quest_attention.py)

</details>



## Purpose and Scope

This page provides an overview of Quest's fundamental design principles and architectural components. It covers the high-level organization of the system, the interaction between major components, and the two-phase inference pipeline. For detailed explanations of specific mechanisms, see:
- Query-aware sparsity algorithm: [Query-Aware Sparsity](#2.1)
- Memory management and page structures: [Paged KV Cache](#2.2)  
- Attention computation details: [Quest Attention Mechanism](#2.3)
- Model integration specifics: [Model Integration](#3.2)

## Overview

Quest is a long-context LLM inference framework that reduces memory bandwidth bottlenecks through **query-aware sparsity**. The architecture consists of three major layers:

1. **CUDA Kernel Layer**: Custom kernels for paged KV cache operations and rotary position embeddings
2. **PyTorch Extension Layer**: Python bindings exposing kernel operations to PyTorch via PyBind11
3. **Model Integration Layer**: Modified transformer attention modules that integrate with HuggingFace Transformers

The key architectural innovation is that Quest dynamically selects which portions of the KV cache to load based on the current query vector, rather than loading the entire cache or using query-independent eviction policies.

**Sources:** [README.md:11-17](), [README.md:106]()

## Key Design Principles

### Query-Aware Token Selection

Unlike prior work (H2O, StreamingLLM) that uses global or query-independent heuristics, Quest estimates token criticality specifically for each query. The system maintains **min/max metadata** for key vectors within each cache page, enabling fast approximation of attention scores without materializing the full attention matrix.

### Page-Based Memory Management

Quest organizes the KV cache into fixed-size pages (typically 16 tokens per page). This granularity provides:
- Efficient partial loading (load only selected pages)
- Reduced memory fragmentation
- Alignment with GPU memory access patterns
- Fast metadata-based page ranking

### Two-Phase Optimization

Quest distinguishes between:
- **Prefill phase**: Process the entire input context in one pass
- **Decode phase**: Autoregressive generation with per-token query-aware selection

Different CUDA kernels optimize for each phase's distinct access patterns.

**Sources:** [README.md:14-17](), [evaluation/quest_attention.py:146-184]()

## Architectural Components

```mermaid
graph TB
    subgraph CUDALayer["CUDA Kernel Layer"]
        AppendPrefill["AppendPagedKVCachePrefill<br/>(kernels/src/)"]
        AppendDecode["AppendPagedKVCacheDecode<br/>(kernels/src/)"]
        RoPEKernel["QKApplyRotaryInPlace<br/>(kernels/src/)"]
    end
    
    subgraph PyTorchExt["PyTorch Extension Layer"]
        KernelsModule["_kernels module<br/>(quest/ops/csrc/)"]
        PyBindOps["PyBind11 bindings<br/>append_paged_kv_cache()"]
    end
    
    subgraph ModelLayer["Model Integration Layer"]
        QuestAttn["Quest Attention<br/>forward()"]
        FlashForward["flash_forward()<br/>fallback"]
        CriticalityEst["Token Criticality<br/>quantized_weight computation"]
        MaskGen["local_heavy_hitter_mask()<br/>page selection"]
    end
    
    subgraph TransformersInt["HuggingFace Integration"]
        LlamaAttn["LlamaAttention<br/>MistralAttention"]
        DynCache["DynamicCache<br/>cache_utils"]
    end
    
    AppendDecode --> KernelsModule
    AppendPrefill --> KernelsModule
    RoPEKernel --> KernelsModule
    
    KernelsModule --> PyBindOps
    PyBindOps --> QuestAttn
    
    QuestAttn --> CriticalityEst
    CriticalityEst --> MaskGen
    MaskGen --> QuestAttn
    
    QuestAttn --> FlashForward
    LlamaAttn --> QuestAttn
    DynCache --> QuestAttn
```

### CUDA Kernel Layer

The foundational layer implements three core operations:

| Kernel | Purpose | Phase |
|--------|---------|-------|
| `AppendPagedKVCachePrefill` | Initialize KV cache with full context | Prefill |
| `AppendPagedKVCacheDecode` | Append single token to cache | Decode |
| `QKApplyRotaryInPlace` | Apply rotary position embeddings | Both |

These kernels operate on the `paged_kv_t` data structure, which stores KV cache in page-granular format with accompanying min/max metadata.

### PyTorch Extension Layer

The `_kernels` Python module [quest/ops/csrc/]() wraps CUDA kernels using PyBind11, exposing them as PyTorch operations. This layer handles:
- Tensor type conversions (PyTorch ↔ CUDA)
- Device memory management
- Error propagation to Python

### Model Integration Layer

The top layer modifies transformer attention modules. The `enable_quest_attention_eval()` function [evaluation/quest_attention.py:247-266]() patches `LlamaAttention` and `MistralAttention` instances by:

1. Saving the original `forward()` as `flash_forward()`
2. Replacing `forward()` with Quest's query-aware implementation
3. Injecting configuration parameters (`token_budget`, `chunk_size`, `layer_id`)

**Sources:** [evaluation/quest_attention.py:1-267](), [README.md:106]()

## Two-Phase Inference Pipeline

```mermaid
sequenceDiagram
    participant Input as "Input Tokens"
    participant Attn as "Quest Attention"
    participant Criticality as "Criticality Estimator"
    participant Cache as "Paged KV Cache"
    participant FlashAttn as "Flash Attention 2"
    
    Note over Input,FlashAttn: Prefill Phase (q_len > 1)
    Input->>Attn: hidden_states (q_len > 1)
    Attn->>FlashAttn: Use flash_forward()
    FlashAttn->>Cache: AppendPagedKVCachePrefill
    Cache-->>Attn: Initialize cache pages
    
    Note over Input,FlashAttn: Decode Phase (q_len = 1)
    Input->>Attn: hidden_states (q_len = 1)
    Attn->>Attn: Project Q, K, V
    Attn->>Criticality: query_states
    Criticality->>Criticality: Compute quantized_weight<br/>using min/max metadata
    Criticality->>Criticality: local_heavy_hitter_mask()<br/>select top-K pages
    Criticality-->>Attn: mask_bottom (selected pages)
    Attn->>Cache: Load only selected pages
    Cache-->>Attn: Subset of K, V tensors
    Attn->>Attn: Compute attention on subset
    Attn->>Cache: AppendPagedKVCacheDecode
    Attn-->>Input: attn_output
```

### Prefill Phase

When `q_len > 1`, Quest uses the standard Flash Attention 2 path via `flash_forward()` [evaluation/quest_attention.py:84-93](). This processes the entire input context efficiently without sparsity, populating the paged KV cache structure.

### Decode Phase

When `q_len == 1` (autoregressive generation), Quest activates query-aware selection [evaluation/quest_attention.py:95-240]():

1. **Project Q, K, V** through linear layers (`q_proj`, `k_proj`, `v_proj`)
2. **Apply RoPE** using `apply_rotary_pos_emb()`
3. **Compute quantized_weight**: Fast attention score approximation [evaluation/quest_attention.py:146-184]()
   - Sign-based transformation: `sign = (query_states > 0) + (~(query_states > 0)) * -1`
   - Max key per chunk: `chunk_max_key` [evaluation/quest_attention.py:166-179]()
   - Approximate score: `matmul(postive_query, chunk_max_key.transpose())`
4. **Select pages**: `local_heavy_hitter_mask()` chooses top-K chunks [evaluation/quest_attention.py:211-213]()
5. **Compute attention**: Only on selected tokens [evaluation/quest_attention.py:142-224]()
6. **Update cache**: Append new token via `AppendPagedKVCacheDecode`

### Early Layer Bypass

Layers below `layer_id < 2` always use Flash Attention [evaluation/quest_attention.py:84](). This is because early layers typically need broader context and benefit less from sparsity.

**Sources:** [evaluation/quest_attention.py:72-240]()

## Component Interactions

```mermaid
graph LR
    subgraph Configuration["Configuration Parameters"]
        TokenBudget["token_budget<br/>(256-32768)"]
        ChunkSize["chunk_size<br/>(typically 16)"]
        PageSize["page_size<br/>(16 tokens)"]
    end
    
    subgraph Runtime["Runtime State"]
        QueryVec["query_states<br/>(current query)"]
        KVPages["KV cache pages<br/>with min/max metadata"]
        LayerID["layer_id<br/>(0-31)"]
    end
    
    subgraph Selection["Page Selection Logic"]
        SignTransform["sign-based transformation"]
        ChunkMax["chunk_max_key computation"]
        QuantWeight["quantized_weight = Q @ chunk_max_key.T"]
        TopK["topk() selection"]
    end
    
    subgraph Execution["Attention Execution"]
        MaskGen["mask_bottom generation"]
        AttnCompute["Sparse attention computation"]
        CacheUpdate["Cache append operation"]
    end
    
    TokenBudget --> TopK
    ChunkSize --> ChunkMax
    PageSize --> KVPages
    
    QueryVec --> SignTransform
    KVPages --> ChunkMax
    LayerID --> Selection
    
    SignTransform --> QuantWeight
    ChunkMax --> QuantWeight
    QuantWeight --> TopK
    
    TopK --> MaskGen
    MaskGen --> AttnCompute
    AttnCompute --> CacheUpdate
    CacheUpdate --> KVPages
```

The diagram above illustrates how configuration parameters, runtime state, and selection logic interact during decode-phase attention:

### Configuration → Selection

- `token_budget`: Controls how many tokens to retain [evaluation/quest_attention.py:206]()
- `chunk_size`: Determines granularity of page selection [evaluation/quest_attention.py:55-56]()
- `page_size`: Defines KV cache page structure (typically 16 tokens)

### Runtime State → Computation

- `query_states`: Current query vector driving selection [evaluation/quest_attention.py:95-99]()
- `KVPages` with min/max metadata: Enable fast score approximation
- `layer_id`: Determines whether to use Quest or Flash Attention [evaluation/quest_attention.py:84]()

### Selection Logic Flow

1. Sign-based transformation converts query and keys to positive domain [evaluation/quest_attention.py:146-148]()
2. Chunk-level max computation aggregates key information [evaluation/quest_attention.py:166-179]()
3. `quantized_weight` approximates attention scores efficiently [evaluation/quest_attention.py:181-184]()
4. `topk()` selects critical pages based on `token_budget` [evaluation/quest_attention.py:55-56]()

**Sources:** [evaluation/quest_attention.py:72-240]()

## Configuration Parameters

Quest's behavior is controlled by several key parameters injected into attention modules:

| Parameter | Type | Default Range | Description |
|-----------|------|---------------|-------------|
| `token_budget` | int | 256-32768 | Maximum tokens to load from KV cache per query |
| `chunk_size` | int | 16 | Tokens per chunk for local heavy hitter masking |
| `layer_id` | int | 0-31 | Layer index (0=bottom, 31=top) |
| `page_size` | int | 16 | Tokens per KV cache page (kernel-level) |

### Token Budget

The `token_budget` parameter [evaluation/quest_attention.py:206]() provides the primary trade-off between efficiency and accuracy:
- **Lower values (256-2048)**: Maximum speedup, potential accuracy loss
- **Higher values (8192-32768)**: Closer to full attention, less speedup
- **Dynamic capping**: `token_budget = min(kv_seq_len, self.token_budget)` [evaluation/quest_attention.py:206]()

### Chunk Size

The `chunk_size` parameter [evaluation/quest_attention.py:266]() controls page selection granularity:
- Smaller chunks: Finer-grained selection, more overhead
- Larger chunks: Coarser selection, less overhead
- Interacts with `local_heavy_hitter_mask()` [evaluation/quest_attention.py:23-69]()

### Layer-Specific Behavior

The `layer_id` parameter [evaluation/quest_attention.py:258-259]() enables layer-specific policies:
- `layer_id < 2`: Always use Flash Attention [evaluation/quest_attention.py:84]()
- Higher layers: Quest attention with full query-aware selection
- Assigned during model initialization via `enable_quest_attention_eval()` [evaluation/quest_attention.py:247-266]()

**Sources:** [evaluation/quest_attention.py:206](), [evaluation/quest_attention.py:247-266]()

## Cache Management Integration

Quest integrates with HuggingFace's cache infrastructure:

```mermaid
graph TB
    subgraph CacheFormats["Cache Format Support"]
        Legacy["Legacy Cache<br/>Tuple[Tensor, Tensor]"]
        Dynamic["DynamicCache<br/>cache_utils"]
    end
    
    subgraph CacheOps["Cache Operations"]
        GetSeqLen["get_seq_length()"]
        UpdateCache["update(k, v, layer_idx)"]
        ConcatKV["torch.cat([past_k, k])"]
    end
    
    subgraph PagedStruct["Paged Structure"]
        Pages["Page array<br/>(page_size=16)"]
        Metadata["Min/Max metadata<br/>per page"]
        Indices["Page indices<br/>for selection"]
    end
    
    Legacy --> ConcatKV
    Dynamic --> GetSeqLen
    Dynamic --> UpdateCache
    
    GetSeqLen --> Pages
    UpdateCache --> Pages
    ConcatKV --> Pages
    
    Pages --> Metadata
    Metadata --> Indices
```

### Cache Format Handling

Quest supports both cache formats used by transformers [evaluation/quest_attention.py:112-137]():

**DynamicCache** (New format):
```python
if isinstance(past_key_value, DynamicCache):
    kv_seq_len = past_key_value.get_seq_length()
    key_states, value_states = past_key_value.update(
        key_states, value_states, layer_idx=self.layer_idx
    )
```

**Legacy Cache** (Tuple format):
```python
else:
    kv_seq_len = key_states.shape[-2]
    if past_key_value is not None:
        key_states = torch.cat([past_key_value[0], key_states], dim=2)
        value_states = torch.cat([past_key_value[1], value_states], dim=2)
    past_key_value = (key_states, value_states) if use_cache else None
```

Both paths ultimately feed into the paged structure managed by Quest's CUDA kernels.

**Sources:** [evaluation/quest_attention.py:112-137]()

## Error Handling and Edge Cases

Quest includes several safety checks and edge case handlers:

### Dimension Validation

```python
if attn_weights.size() != (bsz, self.num_heads, q_len, kv_seq_len):
    raise ValueError(...)
```
[evaluation/quest_attention.py:186-190]()

### Attention Mask Handling

Quest properly handles causal attention masks [evaluation/quest_attention.py:192-204]():
- Applies mask to both `attn_weights` and `quantized_weight`
- Clamps values to dtype minimum to prevent overflow
- Respects triangular masking via `torch.tril()` [evaluation/quest_attention.py:217]()

### Token Budget Clamping

Prevents requesting more tokens than available [evaluation/quest_attention.py:206]():
```python
token_budget = min(kv_seq_len, self.token_budget)
```

### GQA Support

Quest handles Grouped Query Attention through `repeat_kv()` [evaluation/quest_attention.py:139-140]():
```python
key_states = repeat_kv(key_states, self.num_key_value_groups)
value_states = repeat_kv(value_states, self.num_key_value_groups)
```

**Sources:** [evaluation/quest_attention.py:139-140](), [evaluation/quest_attention.py:186-217]()

---

# Page: Query-Aware Sparsity

# Query-Aware Sparsity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [evaluation/quest_attention.py](evaluation/quest_attention.py)

</details>



## Purpose and Scope

This document explains Query-Aware Sparsity, the core innovation behind Quest that enables efficient long-context LLM inference by selectively loading only the most critical parts of the KV cache. This page focuses on the concept, mechanisms, and implementation of the query-aware token criticality estimation algorithm. For details on the actual KV cache implementation, see [Paged KV Cache](#2.2), and for the complete attention mechanism, see [Quest Attention Mechanism](#2.3).

## Introduction

Query-Aware Sparsity is built on the observation that during inference, not all tokens in the context contribute equally to the output. More importantly, a token's criticality depends heavily on the current query being processed, rather than being a static property.

```mermaid
flowchart TD
    A["Input Query Token"] --> B["Query Vector\nComputation"]
    B --> C["Token Criticality\nEstimation"]
    D["KV Cache Pages"] --> C
    C --> E["Top-K Critical\nPages Selection"]
    E --> F["Sparse Attention\nComputation"]
    F --> G["Output Hidden States"]

    subgraph "Query-Aware Sparsity"
        C
        E
    end
```

Sources: [README.md:15-17](), [evaluation/quest_attention.py:206-218]()

## The Problem: Memory Bandwidth in Long-Context LLMs

As context lengths grow to 32K, 128K, or even 1M tokens, the self-attention mechanism becomes increasingly inefficient. This is primarily due to the need to load the entire KV cache during attention computation, creating a memory bandwidth bottleneck.

```mermaid
flowchart LR
    subgraph "Standard Self-Attention"
        A["Query (Q)"] --> C["Matrix Multiplication"]
        B["Full KV Cache"] --> C
        C --> D["Attention Weights"]
        D --> E["Output"]
    end

    subgraph "Memory Bottleneck"
        F["Large KV Cache\n(e.g., 128K tokens)"] --> G["Memory Bus"]
        G --> H["Computation"]
        G -->|"Bandwidth\nLimitation"| I["Slowed Inference"]
    end
```

Sources: [README.md:15-16]()

## Key Insight: Query-Dependent Token Criticality

The fundamental insight behind Quest is that token criticality is query-dependent. Unlike approaches that use static importance scores, Quest dynamically estimates which tokens are most relevant for each specific query.

```mermaid
flowchart TD
    A["Current Query"] --> B["Criticality Estimation"]
    C["KV Cache Pages"] -->|"Min/Max Key Values"| B
    B --> D["Dynamic Page\nImportance Scores"]
    D --> E["Selection of Top-K\nCritical Pages"]
    
    subgraph "Query-Aware Selection"
        B
        D
        E
    end
```

Sources: [README.md:17](), [evaluation/quest_attention.py:146-180]()

## Implementation Mechanism

The query-aware sparsity mechanism works by tracking the minimum and maximum key values in each KV cache page and using the query vector to estimate each page's criticality.

### Token Criticality Estimation Algorithm

The token criticality estimation algorithm is implemented in the `forward` function and operates as follows:

**Step 1: Sign Computation**
```
sign = (query_states > 0) + (~(query_states > 0)) * -1
```
This computes element-wise signs: +1 for positive values, -1 for non-positive values.

**Step 2: Maximum Key Identification**
```
max_key = key_states * sign
postive_query = query_states * sign
```
Applies the sign to both key and query states to identify maximum absolute key values.

**Step 3: Chunking with Padding**
The algorithm chunks the `max_key` tensor into fixed-size chunks (`chunk_size`), padding as needed to ensure divisibility.

**Step 4: Per-Chunk Maximum**
```
chunk_max_key = max_key.reshape(...).amax(dim=-2)
```
Computes the maximum key value per chunk across the sequence dimension.

**Step 5: Quantized Weight Computation**
```
quantized_weight = torch.matmul(postive_query.float(), chunk_max_key.transpose(2, 3))
```
This matrix multiplication produces an approximation of attention scores using only the maximum key values per chunk, avoiding full attention computation.

**Token Criticality Estimation Pipeline**

```mermaid
flowchart TD
    A[query_states] -->|"sign = (query_states > 0) +<br/>~(query_states > 0) * -1"| B[sign]
    C[key_states] -->|"max_key = key_states * sign"| D[max_key]
    B -->|"postive_query = query_states * sign"| E[postive_query]
    
    D -->|"Pad to chunk_size boundary"| F[padded_max_key]
    F -->|"Reshape and amax(dim=-2)"| G[chunk_max_key]
    G -->|"Duplicate chunk_size times"| H[expanded_chunk_max_key]
    
    E -->|"matmul with transpose"| I[quantized_weight]
    H -->|"matmul with transpose"| I
    
    I -->|"Input to local_heavy_hitter_mask"| J[mask_bottom]
```

Sources: [evaluation/quest_attention.py:146-184]()

### Local Heavy Hitter Masking

The `local_heavy_hitter_mask` function implements the selection logic for identifying the most important token chunks based on the quantized attention weights.

**Function Signature**
```
local_heavy_hitter_mask(attn_weights, token_budget, chunk_size)
```

**Algorithm Steps**

1. **Padding**: Expand `attn_weights` to be divisible by `chunk_size` by padding with `torch.finfo(dtype).min`
2. **Chunking**: Reshape to `[BS, heads, query, num_chunks, chunk_size]`
3. **Chunk-level Max**: Compute `chunk_attn_weights = attn_weights.reshape(...).amax(dim=-1)` to get maximum weight per chunk
4. **Top-K Selection**: Select `k = min(max(3, token_budget // chunk_size), num_chunks)` chunks using `.topk()`
5. **Index Recovery**: Expand selected chunk indices back to token-level indices by multiplying by `chunk_size` and adding offsets
6. **Mask Creation**: Create boolean mask `mask_bottom` using `scatter_(-1, topk, True)`
7. **Remove Padding**: Trim mask to original sequence length

**Local Heavy Hitter Mask Function Flow**

```mermaid
flowchart TD
    A[attn_weights] -->|"Shape: BS,head,query,keys"| B[pad_to_chunk_boundary]
    B -->|"Append torch.finfo.min values"| C[padded_attn_weights]
    
    C -->|"Reshape to chunks"| D[reshaped_attn]
    D -->|"Shape: BS,head,query,num_chunks,chunk_size"| E[amax_per_chunk]
    E -->|"amax dim=-1"| F[chunk_attn_weights]
    
    F -->|"k = min(max(3, token_budget//chunk_size), num_chunks)"| G[topk_selection]
    G -->|"Returns values and indices"| H[topk_indices]
    
    H -->|"unsqueeze(-1).repeat(...)*chunk_size + arange"| I[token_indices]
    I -->|"Reshape to flatten"| J[topk_token_indices]
    
    J -->|"scatter_ on zeros_like tensor"| K[mask_bottom]
    K -->|"Trim padding"| L[final_mask]
```

Sources: [evaluation/quest_attention.py:23-69]()

### Complete Forward Pass Implementation

The `forward` function in [evaluation/quest_attention.py:72-240]() implements the complete query-aware sparse attention mechanism. This function replaces the standard attention forward pass for layers with `layer_id >= 2` during single-token decode.

**Forward Pass Control Flow**

```mermaid
flowchart TB
    A[forward_input] -->|"hidden_states, position_ids"| B{q_len > 1 or<br/>layer_id < 2}
    B -->|"Yes: Prefill or early layers"| C[flash_forward]
    B -->|"No: Single-token decode"| D[q_proj]
    
    D --> E[k_proj]
    D --> F[v_proj]
    E --> G[apply_rotary_pos_emb]
    F --> G
    
    G --> H[past_key_value.update]
    H --> I[repeat_kv]
    
    I --> J[attn_weights_computation]
    J -->|"query_states @ key_states.T"| K[attn_weights]
    
    I --> L[sign_computation]
    L -->|"sign = (query>0) + ~(query>0)*-1"| M[max_key_computation]
    M -->|"max_key = key_states * sign"| N[chunk_and_amax]
    N --> O[quantized_weight_matmul]
    
    O -->|"quantized_weight"| P[local_heavy_hitter_mask]
    P -->|"token_budget, chunk_size"| Q[mask_bottom]
    
    Q -->|"Apply tril mask"| R[triangular_mask_bottom]
    K --> S[mask_attn_weights]
    R --> S
    
    S -->|"Set non-selected to -inf"| T[softmax]
    T --> U[matmul_with_values]
    U --> V[o_proj]
    V --> W[output]
```

**Key Code Sections**

| Lines | Operation | Description |
|-------|-----------|-------------|
| [evaluation/quest_attention.py:84-93]() | Prefill bypass | Routes to `flash_forward` for multi-token sequences |
| [evaluation/quest_attention.py:95-109]() | Q/K/V projection | Standard linear projections and reshaping |
| [evaluation/quest_attention.py:121-124]() | RoPE application | Apply rotary position embeddings |
| [evaluation/quest_attention.py:128-137]() | KV cache update | Append new K/V to past cache |
| [evaluation/quest_attention.py:142-144]() | Standard attention | Compute full `attn_weights = Q @ K.T / sqrt(head_dim)` |
| [evaluation/quest_attention.py:146-184]() | Criticality estimation | Compute `quantized_weight` using sign and chunk max |
| [evaluation/quest_attention.py:206-215]() | Mask generation | Call `local_heavy_hitter_mask` and apply budget |
| [evaluation/quest_attention.py:218]() | Mask application | Set non-selected weights to `-inf` |
| [evaluation/quest_attention.py:221-224]() | Sparse attention | Softmax and weighted sum over selected tokens |

Sources: [evaluation/quest_attention.py:72-240]()

## Code Entity Mapping

The following diagram maps the conceptual components of Query-Aware Sparsity to specific code entities in the implementation:

**Concept to Code Mapping**

```mermaid
flowchart TB
    subgraph Concepts["Conceptual Layer"]
        QAS[Query-Aware Sparsity]
        LHH[Local Heavy Hitter Masking]
        TCE[Token Criticality Estimation]
        TB[Token Budget Control]
        CS[Chunk-based Selection]
    end

    subgraph CodeEntities["Code Entity Layer - evaluation/quest_attention.py"]
        FWD[forward function<br/>Lines 72-240]
        LHHM[local_heavy_hitter_mask function<br/>Lines 23-69]
        SIGN[sign computation<br/>Lines 146-148]
        MAXKEY[max_key computation<br/>Lines 147,166-172]
        QWEIGHT[quantized_weight computation<br/>Lines 181-184]
        TOPK[topk selection<br/>Lines 55-62]
        SCATTER[scatter_ masking<br/>Line 64]
    end

    subgraph Parameters["Configuration Parameters"]
        TOKEN_BUDGET[self.token_budget<br/>Line 206,265]
        CHUNK_SIZE[self.chunk_size<br/>Lines 152,166,266]
        LAYER_ID[self.layer_id<br/>Lines 84,259]
    end

    QAS --> FWD
    QAS --> LHHM
    
    LHH --> LHHM
    LHH --> TOPK
    LHH --> SCATTER
    
    TCE --> SIGN
    TCE --> MAXKEY
    TCE --> QWEIGHT
    
    TB --> TOKEN_BUDGET
    CS --> CHUNK_SIZE
    
    FWD --> SIGN
    FWD --> MAXKEY
    FWD --> QWEIGHT
    FWD --> LHHM
```

**Key Variable and Tensor Names**

| Variable Name | Shape | Description | Line Reference |
|---------------|-------|-------------|----------------|
| `query_states` | `[bsz, num_heads, 1, head_dim]` | Query projection output | [evaluation/quest_attention.py:95-99]() |
| `key_states` | `[bsz, num_key_value_heads, seq_len, head_dim]` | Key projection output | [evaluation/quest_attention.py:100-104]() |
| `sign` | Same as `query_states` | Element-wise sign (+1/-1) | [evaluation/quest_attention.py:146]() |
| `max_key` | Same as `key_states` | Key values adjusted by sign | [evaluation/quest_attention.py:147]() |
| `chunk_max_key` | `[bsz, num_heads, num_chunks, head_dim]` | Maximum key per chunk | [evaluation/quest_attention.py:166-172]() |
| `quantized_weight` | `[bsz, num_heads, 1, seq_len]` | Approximate attention scores | [evaluation/quest_attention.py:181-184]() |
| `mask_bottom` | `[bsz, num_heads, 1, seq_len]` | Boolean selection mask | [evaluation/quest_attention.py:211-215]() |
| `attn_weights` | `[bsz, num_heads, 1, kv_seq_len]` | Full attention scores | [evaluation/quest_attention.py:142-144]() |

Sources: [evaluation/quest_attention.py:23-69](), [evaluation/quest_attention.py:72-240](), [evaluation/quest_attention.py:247-267]()

## Integration with LLM Models

The `enable_quest_attention_eval` function in [evaluation/quest_attention.py:247-267]() patches existing transformer models to use query-aware sparse attention.

**Integration Mechanism**

```mermaid
flowchart TD
    A[model] -->|"Input to function"| B[enable_quest_attention_eval]
    B -->|"args contains token_budget, chunk_size"| C[recursive_module_traversal]
    
    C -->|"For each module"| D{isinstance<br/>LlamaAttention or<br/>MistralAttention}
    D -->|"No"| E[recurse_children]
    D -->|"Yes"| F[patch_attention_module]
    
    F --> G[set_layer_id]
    G -->|"layer_id -= 1"| H[save_original_forward]
    H -->|"flash_forward = forward"| I[replace_forward]
    I -->|"forward = types.MethodType(forward, module)"| J[set_parameters]
    
    J --> K[set_token_budget]
    J --> L[set_chunk_size]
    
    K -->|"module.token_budget = args.token_budget"| M[patched_module]
    L -->|"module.chunk_size = args.chunk_size"| M
    G -->|"module.layer_id = layer_id"| M
```

**Module Attributes After Patching**

| Attribute | Type | Purpose | Set at Line |
|-----------|------|---------|-------------|
| `module.layer_id` | `int` | Layer index (0-31 for 32-layer model) | [evaluation/quest_attention.py:259]() |
| `module.flash_forward` | `function` | Original forward method | [evaluation/quest_attention.py:260]() |
| `module.forward` | `function` | Quest sparse forward method | [evaluation/quest_attention.py:261-263]() |
| `module.token_budget` | `int` | Maximum tokens to select per query | [evaluation/quest_attention.py:265]() |
| `module.chunk_size` | `int` | Chunk size for local heavy hitter | [evaluation/quest_attention.py:266]() |

Sources: [evaluation/quest_attention.py:247-267]()

## Data Flow During Inference

The following sequence diagram illustrates the complete data flow during a single decode step with Query-Aware Sparsity:

**Single-Token Decode Sequence**

```mermaid
sequenceDiagram
    participant I as "Input hidden_states"
    participant QKV as "q_proj, k_proj, v_proj"
    participant RoPE as "apply_rotary_pos_emb"
    participant Cache as "past_key_value.update"
    participant Sign as "sign computation"
    participant Chunk as "chunk_max_key"
    participant QW as "quantized_weight"
    participant LHHM as "local_heavy_hitter_mask"
    participant Mask as "mask_bottom"
    participant Attn as "softmax + matmul"
    participant O as "o_proj output"
    
    I->>QKV: hidden_states [bsz, 1, hidden_size]
    QKV->>RoPE: query_states, key_states
    RoPE->>Cache: rotated K, V
    Cache->>Sign: full key_states [bsz, num_heads, seq_len, head_dim]
    
    Sign->>Sign: sign = (query > 0) + ~(query > 0) * -1
    Sign->>Chunk: max_key = key_states * sign
    Chunk->>Chunk: Reshape, amax(dim=-2), duplicate
    Chunk->>QW: chunk_max_key [bsz, num_heads, seq_len, head_dim]
    
    QW->>QW: postive_query @ chunk_max_key.T
    QW->>LHHM: quantized_weight [bsz, num_heads, 1, seq_len]
    
    LHHM->>LHHM: Pad, reshape, amax, topk
    LHHM->>Mask: mask_bottom [bsz, num_heads, 1, seq_len]
    
    Cache->>Attn: full attn_weights = Q @ K.T
    Mask->>Attn: Apply mask (set non-selected to -inf)
    Attn->>Attn: softmax(masked_attn_weights)
    Attn->>O: attn_probs @ value_states
    O->>O: Linear projection
```

Sources: [evaluation/quest_attention.py:72-240]()

## Key Parameters and Trade-offs

The query-aware sparsity mechanism involves two primary configurable parameters:

| Parameter | Description | Impact |
|-----------|-------------|--------|
| `token_budget` | Maximum number of tokens to select | Controls sparsity level and performance |
| `chunk_size` | Size of token chunks for processing | Affects granularity of selection |

These parameters allow for fine-tuning the trade-off between performance and accuracy. A larger token budget allows more tokens to be considered, potentially improving accuracy but reducing performance gains. The chunk size determines how coarse-grained the token selection is.

Sources: [evaluation/quest_attention.py:206-207](), [evaluation/quest_attention.py:211-213](), [evaluation/quest_attention.py:265-266]()

## Performance Benefits

Query-Aware Sparsity delivers significant performance improvements:

1. **Reduced Memory Bandwidth**: Only loading critical KV cache pages reduces memory traffic
2. **Faster Self-Attention**: Up to 7.03× speedup reported in self-attention computation
3. **End-to-End Speedup**: Up to 2.23× inference latency reduction
4. **Minimal Accuracy Impact**: Negligible impact on task performance

These benefits scale with context length, making Query-Aware Sparsity particularly valuable for very long context windows (32K, 128K, or even 1M tokens).

Sources: [README.md:12](), [README.md:17](), [README.md:102-104]()

## Relation to Other Components

Query-Aware Sparsity is a core concept that drives several other components in the Quest system:

```mermaid
flowchart TD
    A["Query-Aware Sparsity"] -->|"Determines what to load"| B["Paged KV Cache"]
    A -->|"Controls sparse access"| C["Quest Attention Mechanism"]
    A -->|"Implemented via"| D["CUDA Kernels"]
    A -->|"Integrated with"| E["Model Integration"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
```

Sources: [README.md:11-17]()

## Summary

Query-Aware Sparsity is the foundational concept behind Quest that enables efficient long-context LLM inference. By dynamically estimating token criticality based on the current query and selectively loading only the most relevant KV cache pages, it substantially reduces memory bandwidth requirements and accelerates inference without significant accuracy loss.

This approach differs from previous methods by recognizing that token importance is query-dependent rather than static, allowing for more precise and efficient sparse attention computation.

Sources: [README.md:15-17](), [evaluation/quest_attention.py:23-240]()

---

# Page: Paged KV Cache

# Paged KV Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [kernels/CMakeLists.txt](kernels/CMakeLists.txt)
- [kernels/include/decode/decode_page.cuh](kernels/include/decode/decode_page.cuh)
- [quest/ops/CMakeLists.txt](quest/ops/CMakeLists.txt)

</details>



## Purpose and Scope

This document explains Quest's paged key-value cache system, which organizes the KV cache into fixed-size pages for granular memory management. The page provides detailed coverage of the `paged_kv_t` data structure, page-based memory layouts, and the min/max metadata tracking mechanism that enables query-aware page selection.

For information about how pages are selected based on query vectors, see [Query-Aware Sparsity](#2.1). For details on the CUDA kernels that populate pages, see [CUDA Kernels](#3.1). For the Quest attention mechanism that uses paged KV cache, see [Quest Attention Mechanism](#2.3).

## Overview

The paged KV cache divides the long KV cache sequences into fixed-size pages (typically 16 tokens per page), enabling fine-grained memory management. Each page tracks min/max metadata for efficient page criticality estimation without loading the full page content. This design reduces memory bandwidth consumption from O(sequence_length) to O(token_budget) during attention computation.

**Sources:** [kernels/include/decode/decode_page.cuh:1-732](), [README.md:12-17]()

## The paged_kv_t Data Structure

The `paged_kv_t` template structure is the core data type representing a paged KV cache. It is defined with four template parameters:

| Template Parameter | Description |
|-------------------|-------------|
| `page_storage` | Either `PageStorage::kIndices` (stores page indices) or `PageStorage::kPointer` (stores page pointers) |
| `layout` | Either `QKVLayout::kHND` (head-first) or `QKVLayout::kNHD` (sequence-first) for the last 3 dimensions |
| `DType` | Data type of KV cache values (e.g., `half`, `float`) |
| `IdType` | Index type for page indices (e.g., `int32_t`, `int64_t`) |

**Sources:** [kernels/include/decode/decode_page.cuh:79-80]()

### Key Fields

```mermaid
graph TD
    paged_kv["paged_kv_t struct"]
    
    paged_kv --> dims["Dimension Fields"]
    paged_kv --> budget["Budget Fields"]
    paged_kv --> storage["Storage Fields"]
    paged_kv --> metadata["Metadata Fields"]
    
    dims --> num_heads["num_heads<br/>Number of attention heads"]
    dims --> page_size["page_size<br/>Tokens per page (typically 16)"]
    dims --> head_dim["head_dim<br/>Dimension per head"]
    dims --> batch_size["batch_size<br/>Batch size"]
    
    budget --> page_budget["page_budget<br/>Number of pages for inference<br/>(excludes last page)"]
    budget --> last_page_len["last_page_len<br/>Offset within last page"]
    budget --> last_page_idx["last_page_idx<br/>Index of last page"]
    
    storage --> data["data*<br/>Flattened KV cache buffer"]
    storage --> indices["indices*<br/>[num_heads, page_budget]<br/>Page indices per head"]
    storage --> ptrs["ptrs**<br/>Page pointers (deprecated)"]
    storage --> indptr["indptr*<br/>[batch_size + 1]<br/>Page index pointers"]
```

**Sources:** [kernels/include/decode/decode_page.cuh:81-111]()

### Constructors

The `paged_kv_t` structure provides two main constructors:

**kIndices Storage Constructor** (primary):
- Takes `num_heads`, `page_size`, `head_dim`, `batch_size`, `page_budget`, `last_page_len`, `last_page_idx`, `data`, `indices`, and `indptr`
- Used when storing page indices in the `indices` array
- Each head can have different selected pages for dynamic selection

**kPointer Storage Constructor** (deprecated):
- Takes `num_heads`, `page_size`, `head_dim`, `batch_size`, `page_budget`, `ptrs`, `indptr`, and `last_page_len`
- Used when storing direct pointers to pages
- Not used in Quest's current dynamic selection implementation

**Sources:** [kernels/include/decode/decode_page.cuh:140-186]()

## Page-Based Memory Organization

### Memory Layout

The paged KV cache organizes memory in a multi-dimensional structure that interleaves K and V tensors:

```mermaid
graph TB
    subgraph "Flattened Buffer Layout"
        direction TB
        buffer["data* buffer<br/>(flattened array)"]
        
        buffer --> page0["Page 0"]
        buffer --> page1["Page 1"]
        buffer --> pageN["Page N"]
        
        page0 --> k0["K tensor<br/>(page 0)"]
        page0 --> v0["V tensor<br/>(page 0)"]
        
        subgraph "HND Layout"
            k0 --> hnd_k["[num_heads, page_size, head_dim]"]
            v0 --> hnd_v["[num_heads, page_size, head_dim]"]
        end
        
        subgraph "NHD Layout"
            page1 --> nhd_k["K: [page_size, num_heads, head_dim]"]
            page1 --> nhd_v["V: [page_size, num_heads, head_dim]"]
        end
    end
    
    subgraph "Index Management"
        indices_array["indices*<br/>[num_heads, page_budget]"]
        indptr_array["indptr*<br/>[batch_size + 1]"]
        
        indices_array --> head0_pages["Head 0 page indices:<br/>[3, 7, 12, ...]"]
        indices_array --> head1_pages["Head 1 page indices:<br/>[2, 8, 15, ...]"]
        
        indptr_array --> batch_ranges["Batch 0: indptr[0] to indptr[1]<br/>Batch 1: indptr[1] to indptr[2]"]
    end
```

**Memory Layout Formulas:**

For **HND layout** (`QKVLayout::kHND`):
- K element offset: `((page_idx * 2 * num_heads + head_idx) * page_size + entry_idx) * head_dim + feat_idx`
- V element offset: `(((page_idx * 2 + 1) * num_heads + head_idx) * page_size + entry_idx) * head_dim + feat_idx`

For **NHD layout** (`QKVLayout::kNHD`):
- K element offset: `((page_idx * 2 * page_size + entry_idx) * num_heads + head_idx) * head_dim + feat_idx`
- V element offset: `(((page_idx * 2 + 1) * page_size + entry_idx) * num_heads + head_idx) * head_dim + feat_idx`

**Sources:** [kernels/include/decode/decode_page.cuh:95-105](), [kernels/include/decode/decode_page.cuh:196-253]()

### Page Indexing Strategy

Quest uses a two-level indexing system:

1. **Global Page Pool**: All pages are stored in a single flattened `data` buffer
2. **Per-Head Selection**: The `indices` array stores which pages each head should access
3. **Batch Partitioning**: The `indptr` array marks boundaries between different batch requests

```mermaid
graph LR
    subgraph "Batch 0 Request"
        b0_head0["Head 0<br/>Pages: [5, 12, 23]"]
        b0_head1["Head 1<br/>Pages: [7, 15, 28]"]
    end
    
    subgraph "Batch 1 Request"
        b1_head0["Head 0<br/>Pages: [3, 9, 14]"]
        b1_head1["Head 1<br/>Pages: [6, 11, 19]"]
    end
    
    indptr["indptr array:<br/>[0, 3, 6]"]
    
    indptr --> b0_range["Batch 0 range:<br/>indices[0:3 * num_heads]"]
    indptr --> b1_range["Batch 1 range:<br/>indices[3 * num_heads : 6 * num_heads]"]
    
    b0_range --> b0_head0
    b0_range --> b0_head1
    b1_range --> b1_head0
    b1_range --> b1_head1
```

The `page_budget` field specifies how many pages can be loaded per head (excluding the last page which is always loaded). This creates a hard memory budget for inference.

**Sources:** [kernels/include/decode/decode_page.cuh:86-110]()

## Min/Max Metadata System

### Purpose and Design

Quest tracks per-page min/max statistics across all feature dimensions to enable efficient query-aware page selection. Instead of computing full attention scores with every key token, Quest estimates page criticality using:

1. **Max K values**: Maximum key value per feature dimension within each page
2. **Min K values**: Minimum key value per feature dimension within each page

These statistics enable approximate attention score computation: `Q @ max(K)` provides an upper bound on attention scores for that page.

### Metadata Storage in Candidate KV

The min/max metadata is stored in a separate `paged_kv_t` structure called `candidate_kv`. This structure reuses the same page organization but repurposes K and V tensors:

| Tensor | Contents | Purpose |
|--------|----------|---------|
| K pages in `candidate_kv` | Max values per feature | Store maximum key value for each dimension in the page |
| V pages in `candidate_kv` | Min values per feature | Store minimum key value for each dimension in the page |

**Sources:** [kernels/include/decode/decode_page.cuh:392-449](), [kernels/include/decode/decode_page.cuh:465-562]()

### Metadata Update During Decode

During the decode phase, when a new token is appended:

```mermaid
sequenceDiagram
    participant Kernel as AppendPagedKVCacheDecodeKernel
    participant CurrentMeta as Current Metadata<br/>(candidate_kv)
    participant NewToken as New K Token
    participant PagedKV as Paged KV Cache
    
    Kernel->>CurrentMeta: Load existing local_max, local_min<br/>from candidate_kv K/V pages
    Kernel->>NewToken: Load new key token
    Kernel->>Kernel: vec_reduct max(local_max, new_k)
    Kernel->>Kernel: vec_reduct min(local_min, new_k)
    Kernel->>PagedKV: Store new_k to paged_kv
    Kernel->>CurrentMeta: Store updated local_max to candidate_kv K
    Kernel->>CurrentMeta: Store updated local_min to candidate_kv V
```

**Code Flow:**

1. Load existing max/min from `candidate_kv` page (if page already has tokens)
2. Initialize to `-CUDART_MAX_NORMAL_FP16` (max) and `CUDART_MAX_NORMAL_FP16` (min) for new pages
3. Load the new key token being appended
4. Perform element-wise max/min reduction using `vec_reduct<vec_size, true/false>()`
5. Store updated metadata back to `candidate_kv`
6. Store the actual key value to `paged_kv`

**Sources:** [kernels/include/decode/decode_page.cuh:398-449]()

### Metadata Update During Prefill

During prefill, multiple tokens are processed per page:

1. Thread blocks iterate over pages in parallel (using `blockDim.y` stride)
2. Each thread block accumulates local max/min across all tokens in the page
3. Metadata is initialized to extrema for new pages, otherwise loaded from `candidate_kv`
4. After processing all tokens in the page, final max/min is written to `candidate_kv`

```mermaid
graph TB
    subgraph "Prefill Kernel Execution"
        start["Start: page_offset_bdx"]
        
        start --> load_meta["Load existing metadata<br/>if start_entry_idx > 0"]
        load_meta --> init_meta["Else initialize:<br/>max = -inf, min = +inf"]
        
        init_meta --> loop["Loop: entry_idx in page"]
        loop --> load_k["Load key token"]
        loop --> update["vec_reduct(max/min, k)"]
        loop --> store_k["Store k to paged_kv"]
        
        update --> loop
        store_k --> next_token{More tokens?}
        
        next_token -->|Yes| loop
        next_token -->|No| write_meta["Write final max/min<br/>to candidate_kv"]
        
        write_meta --> next_page{More pages?}
        next_page -->|Yes| start
        next_page -->|No| done["Done"]
    end
```

**Sources:** [kernels/include/decode/decode_page.cuh:472-562]()

## Page Access Methods

The `paged_kv_t` structure provides several methods for accessing K and V elements with different safety guarantees:

### Basic Access Methods

| Method | Purpose |
|--------|---------|
| `get_k_ptr(page_iter, head_idx, entry_idx, feat_idx)` | Get pointer to K element at specified location |
| `get_v_ptr(page_iter, head_idx, entry_idx, feat_idx)` | Get pointer to V element at specified location |
| `protective_get_k_ptr(...)` | Bounds-checked K access, returns safe pointer if out of range |
| `protective_get_v_ptr(...)` | Bounds-checked V access, returns safe pointer if out of range |
| `protective_get_k_ptr_heads(...)` | Head-specific K access with special handling for last page |

**Sources:** [kernels/include/decode/decode_page.cuh:259-351]()

### Implementation Details

The access methods distinguish between `PageStorage::kIndices` and `PageStorage::kPointer`:

**For kIndices storage:**
```
ptr = data + get_k_elem_offset(__ldg(indices + page_iter), head_idx, entry_idx, feat_idx)
```

**For kPointer storage:**
```
ptr = __ldg(ptrs + page_iter) + get_k_elem_offset_in_page(head_idx, entry_idx, feat_idx)
```

The `protective_get_k_ptr_heads()` method handles Quest's dynamic per-head page selection:
- If accessing the last page (detected by `blockIdx.x == gridDim.x - 1`), directly accesses `last_page_idx`
- Otherwise, looks up page index from `indices[page_iter + head_idx * page_budget]`
- Returns safe pointer (`data`) if `page_iter >= last_indptr - 1`

**Sources:** [kernels/include/decode/decode_page.cuh:260-351]()

## Offset Calculation Methods

Quest provides separate methods for calculating offsets in the full buffer vs. within a single page:

### Full Buffer Offsets

| Method | Returns Offset For |
|--------|-------------------|
| `get_k_elem_offset(page_idx, head_idx, entry_idx, feat_idx)` | K element in global buffer |
| `get_v_elem_offset(page_idx, head_idx, entry_idx, feat_idx)` | V element in global buffer |

### In-Page Offsets

| Method | Returns Offset For |
|--------|-------------------|
| `get_k_elem_offset_in_page(head_idx, entry_idx, feat_idx)` | K element relative to page start |
| `get_v_elem_offset_in_page(head_idx, entry_idx, feat_idx)` | V element relative to page start |

The `kv_offset_delta()` method returns the stride between K and V tensors within a page: `num_heads * page_size * head_dim`.

**Sources:** [kernels/include/decode/decode_page.cuh:196-257]()

## Integration with Append Operations

### Decode Phase Kernel Integration

The `AppendPagedKVCacheDecode()` function uses `paged_kv_t`:

```mermaid
graph LR
    Input["Input: paged_kv<br/>candidate_kv<br/>key, value tensors"]
    
    Input --> Launch["Launch kernel:<br/>batch_size blocks<br/>num_heads threads"]
    
    Launch --> Compute["Each thread:<br/>1. Calculate page_iter, entry_idx<br/>2. Load/update metadata<br/>3. Store K/V to pages"]
    
    Compute --> Result["Updated:<br/>- paged_kv contains new K/V<br/>- candidate_kv contains new max/min"]
```

**Kernel Configuration:**
- Grid: `(batch_size)` blocks
- Block: `(head_dim/vec_size, num_heads)` threads
- Each block processes one batch element
- Each thread processes `vec_size` features

**Sources:** [kernels/include/decode/decode_page.cuh:576-597]()

### Prefill Phase Kernel Integration

The `AppendPagedKVCachePrefill()` function handles bulk token insertion:

```mermaid
graph LR
    Input["Input: paged_kv<br/>candidate_kv<br/>key, value tensors<br/>append_indptr"]
    
    Input --> Launch["Launch kernel:<br/>(batch_size, num_heads) grid<br/>(bdx, bdy) threads"]
    
    Launch --> Parallel["Each block processes:<br/>- One batch element<br/>- One head<br/>- Multiple pages (bdy stride)"]
    
    Parallel --> Update["Within each page:<br/>- Load/init metadata<br/>- Process all tokens<br/>- Store final metadata"]
    
    Update --> Result["Updated paged_kv<br/>and candidate_kv"]
```

**Kernel Configuration:**
- Grid: `(batch_size, num_heads)` blocks
- Block: `(head_dim/vec_size, 512/bdx)` threads
- Thread-y dimension provides page parallelism
- Each thread-y processes pages with stride `bdy`

**Sources:** [kernels/include/decode/decode_page.cuh:612-642]()

## Build System Integration

The paged KV cache implementation is compiled into both standalone benchmarks and PyTorch operators:

### Kernel Benchmarks

The `CMakeLists.txt` in `kernels/` builds test and benchmark executables:
- `bench_page`: NVBench performance profiling for page operations
- `test_page`: GoogleTest correctness verification for page operations

**Sources:** [kernels/CMakeLists.txt:54-68]()

### PyTorch Extension

The `CMakeLists.txt` in `quest/ops/` builds the `_kernels` Python extension:
- Includes `kernels/include` for `decode/decode_page.cuh`
- Links against RAFT, PyTorch, and PyBind11
- Exposes page append operations to Python

**Sources:** [quest/ops/CMakeLists.txt:37-45]()

## Key Design Decisions

### Why Page-Based Organization?

1. **Granular Memory Control**: Loading full sequences is wasteful; pages provide finer granularity
2. **Dynamic Selection**: Different heads can select different pages for multi-head attention
3. **Hardware Alignment**: Page size (16 tokens) aligns well with GPU memory coalescing patterns
4. **Budget Enforcement**: `page_budget` parameter provides hard memory limit for inference

### Why Separate Candidate KV Structure?

1. **Metadata Isolation**: Keeps min/max statistics separate from actual KV data
2. **Compact Storage**: Only stores one value per feature dimension per page (vs. page_size values)
3. **Fast Estimation**: Enables query-aware criticality computation without loading full pages
4. **Reuse Infrastructure**: Leverages same paged structure for both data and metadata

**Sources:** [kernels/include/decode/decode_page.cuh:392-562](), [README.md:12-17]()

---

# Page: Quest Attention Mechanism

# Quest Attention Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [evaluation/quest_attention.py](evaluation/quest_attention.py)

</details>



This document details the Quest Attention Mechanism, a critical component of the Quest system for efficient long-context LLM inference. The mechanism implements query-aware sparsity by dynamically selecting the most relevant KV cache pages based on the current query vector, significantly reducing memory bandwidth requirements while maintaining model accuracy.

For information about the broader concept of query-aware sparsity, see [Query-Aware Sparsity](#2.1). For details on the implementation of the paged KV cache that complements this mechanism, see [Paged KV Cache](#2.2).

## 1. Overview of Quest Attention

The Quest Attention Mechanism modifies the standard attention computation in transformer models to selectively attend to only the most important tokens in the context. It does this by:

1. Identifying "heavy hitter" tokens that contribute most to the attention output
2. Creating a sparse mask that preserves only these important tokens
3. Computing attention using only the selected tokens, reducing computational cost

This approach is especially effective for long context inference, where many tokens in the context have minimal impact on the final output.

```mermaid
flowchart TD
    subgraph "Quest Attention Mechanism"
        A["Input Query Vector"] --> B["Compute Attention Weights"]
        B --> C["Identify Critical Tokens"]
        C --> D["Create Sparse Mask"]
        D --> E["Apply Mask to Attention Weights"]
        E --> F["Compute Sparse Attention"]
        F --> G["Output Hidden States"]
    end
```

Sources: [evaluation/quest_attention.py:72-240]()

## 2. Local Heavy Hitter Masking

At the core of the Quest Attention Mechanism is the local heavy hitter masking technique, which identifies which tokens in the context are most critical for the current query.

### 2.1 Algorithm Description

The local heavy hitter masking algorithm:

1. Divides the sequence of tokens into fixed-size chunks
2. Calculates the maximum attention weight for each chunk
3. Selects the top-K chunks based on a configurable token budget
4. Creates a boolean mask indicating which tokens should be preserved in computation

This chunking approach provides a good balance between granularity and computational efficiency by preserving locality within chunks.

```mermaid
flowchart TD
    A["attn_weights
    (BS, heads, query, keys)"] --> B["Pad to be divisible
    by chunk_size"]
    B --> C["Reshape into chunks"]
    C --> D["Find max value in each chunk"]
    D --> E["Select top-K chunks
    based on token_budget"]
    E --> F["Expand chunk indices to
    original token indices"]
    F --> G["Create boolean mask"]
    G --> H["Remove padding"]
    H --> I["Final mask
    (BS, heads, query, keys)"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [evaluation/quest_attention.py:23-69]()

### 2.2 Implementation Details

The `local_heavy_hitter_mask` function takes three parameters:
- `attn_weights`: The attention weights matrix
- `token_budget`: Maximum number of tokens to preserve
- `chunk_size`: Size of each token chunk for masking

It works by:

1. Padding the attention weights to ensure divisibility by chunk_size
2. Reshaping the tensor to group tokens into chunks
3. Finding the maximum value within each chunk
4. Selecting the top-K chunks based on the token budget
5. Creating a boolean mask indicating which tokens to keep
6. Removing the padding to get the final mask

```python
# Key implementation parameters
token_budget = min(kv_seq_len, self.token_budget)  # Number of tokens to keep
chunk_size = self.chunk_size  # Size of each token group
```

Sources: [evaluation/quest_attention.py:23-69](), [evaluation/quest_attention.py:206-217]()

## 3. Modified Attention Forward Pass

The Quest Attention Mechanism replaces the standard attention forward pass with a modified version that integrates the local heavy hitter masking.

### 3.1 Conditional Execution Path

The modified forward method has two execution paths:

1. **Multi-token processing or early layers**: Uses standard flash attention for efficiency
2. **Single token processing in deeper layers**: Uses Quest attention with local heavy hitter masking

This approach ensures that Quest attention is only applied when it's most beneficial, specifically during autoregressive generation.

```mermaid
flowchart TD
    A["forward()"] --> B{"q_len > 1 or
    layer_id < 2?"}
    B -->|"Yes"| C["Use flash_forward()
    (standard attention)"]
    B -->|"No"| D["Use Quest attention"]
    
    subgraph "Quest Attention Path"
        D --> E["Compute Q, K, V projections"]
        E --> F["Apply rotary position embeddings"]
        F --> G["Compute attention weights"]
        G --> H["Create heavy hitter mask"]
        H --> I["Apply mask to attention weights"]
        I --> J["Compute sparse attention output"]
    end
    
    C --> K["Return output"]
    J --> K
```

Sources: [evaluation/quest_attention.py:72-94]()

### 3.2 Key-Value Selection Process

During the quest attention forward pass, the code:

1. Projects hidden states to query, key, and value vectors
2. Applies rotary positional embeddings
3. Computes raw attention weights
4. Creates a sign-based representation of the query for improved token selection
5. Finds maximum key values that match the query sign pattern
6. Uses these values to create a quantized weight matrix
7. Applies the local heavy hitter mask
8. Computes the final attention output using only the selected tokens

A notable optimization is the sign-based computation which helps identify tokens that are likely to have high attention values:

```python
sign = (query_states > 0) + (~(query_states > 0)) * -1
max_key = key_states * sign
postive_query = query_states * sign
```

Sources: [evaluation/quest_attention.py:95-236]()

## 4. Integration with Model Architectures

The Quest Attention Mechanism is designed to integrate seamlessly with popular LLM architectures like Llama and Mistral.

### 4.1 Patching Mechanism

The `enable_quest_attention_eval` function patches model attention modules to use the Quest attention mechanism:

1. Traverses the model's module hierarchy
2. Identifies attention modules (LlamaAttention or MistralAttention)
3. Assigns a layer ID to each attention module
4. Stores the original forward method as `flash_forward`
5. Replaces the forward method with the Quest attention implementation
6. Sets the token budget and chunk size parameters

```mermaid
graph TD
    subgraph "Model Patching Process"
        A["enable_quest_attention_eval()"] --> B["Traverse model modules"]
        B --> C{"Is LlamaAttention or
        MistralAttention?"}
        C -->|"No"| B
        C -->|"Yes"| D["Assign layer_id"]
        D --> E["Store original as flash_forward"]
        E --> F["Replace forward with Quest attention"]
        F --> G["Set token_budget and chunk_size"]
    end
    
    subgraph "Original Model Components"
        M["LLM Model"] --> ML["Model Layers"]
        ML --> MA["Attention Modules"]
        MA --> MAF["Original forward()"]
    end
    
    subgraph "Patched Model Components"
        MP["Patched LLM Model"] --> MPL["Model Layers"]
        MPL --> MPA["Patched Attention Modules"]
        MPA --> MPAF["Quest forward()"]
        MPA --> MPOFF["flash_forward
        (original method)"]
        MPA --> MPTB["token_budget"]
        MPA --> MPCS["chunk_size"]
    end
    
    A .-> M
    G --> MP
```

Sources: [evaluation/quest_attention.py:247-266]()

### 4.2 Llama and Mistral Integration

The integration with Llama and Mistral models requires additional patching to ensure compatibility with the tuple-style KV cache used by Quest:

1. Both models have equivalent patching functions: `enable_tuple_kv_cache_for_llama` and `enable_tuple_kv_cache_for_mistral`
2. These functions replace several methods in the Hugging Face Transformers implementation
3. The replaced methods ensure that the model processes KV caches in the format expected by Quest

The patching approach preserves the original architecture while adding Quest's optimizations.

| Function | Purpose |
|----------|---------|
| `old_flash_attention_2_forward` | Replacement for flash attention forward method |
| `_flash_attention_forward` | Helper for flash attention computation |
| `_upad_input` | Helper for handling padded inputs |
| `old_*_for_causal_lm_forward` | Replacement forward methods for models |
| `old_*_model_forward` | Replacement forward methods for model backbones |
| `old_*_decoder_layer_forward` | Replacement forward methods for decoder layers |

Sources: [evaluation/llama.py:38-505](), [evaluation/mistral.py:37-503]()

## 5. Configuration and Parameters

The Quest Attention Mechanism can be configured with two key parameters:

### 5.1 Token Budget

The token budget controls how many tokens are preserved in the sparse attention computation:

- Smaller values increase efficiency but may impact model accuracy
- Larger values preserve more tokens, maintaining accuracy at the cost of efficiency
- Default: varies based on context length
- Set with `model._modules[name].token_budget = args.token_budget`

### 5.2 Chunk Size

The chunk size determines the granularity of token selection:

- Smaller chunk sizes provide finer control but increase selection overhead
- Larger chunk sizes are more efficient but less precise in token selection
- Default: typically 16 or 32 tokens
- Set with `model._modules[name].chunk_size = args.chunk_size`

The optimal configuration depends on the specific use case, model architecture, and hardware constraints.

Sources: [evaluation/quest_attention.py:264-266]()

## 6. Usage Example

To use the Quest Attention Mechanism in a model:

1. Import the necessary modules
2. Load the model
3. Enable tuple KV cache if needed
4. Patch the model with Quest attention
5. Run inference with the patched model

```python
# Example usage (pseudocode)
from evaluation.quest_attention import enable_quest_attention_eval
from evaluation.llama import enable_tuple_kv_cache_for_llama

# Load model
model = LlamaForCausalLM.from_pretrained("...")

# Enable tuple KV cache for compatibility
enable_tuple_kv_cache_for_llama()

# Patch model with Quest attention
args = Namespace(token_budget=1024, chunk_size=16)
enable_quest_attention_eval(model, args)

# Run inference
outputs = model.generate(...)
```

Sources: [evaluation/quest_attention.py:247-266](), [evaluation/llama.py:493-505]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/llama.py](evaluation/llama.py)
- [evaluation/mistral.py](evaluation/mistral.py)
- [kernels/CMakeLists.txt](kernels/CMakeLists.txt)
- [kernels/include/decode/decode_page.cuh](kernels/include/decode/decode_page.cuh)
- [quest/ops/CMakeLists.txt](quest/ops/CMakeLists.txt)

</details>



This page provides a technical overview of Quest's core implementation components and their interactions. It documents the code architecture, custom CUDA kernels, and integration with existing model frameworks. For information about the query-aware sparsity algorithm itself, see [Query-Aware Sparsity](#2.1).

## Implementation Architecture

Quest is implemented as a set of interconnected components that work together to enable efficient long-context inference through query-aware sparsity.

```mermaid
graph TD
    QuestSystem["Quest System"] --> CoreComponents["Core Components"]
    QuestSystem --> Integration["Integration Layer"]
    QuestSystem --> CUDALayer["CUDA Layer"]
    
    subgraph "Core Components"
        QA["QuestAttention"]
        PKVT["paged_kv_t Structure"]
        LHHM["Local Heavy Hitter Mask"]
    end
    
    subgraph "Integration Layer"
        LlamaInt["Llama Integration"]
        MistralInt["Mistral Integration"]
        PatchFn["enable_quest_attention_eval()"]
    end
    
    subgraph "CUDA Layer"
        AppendKVCache["AppendPagedKVCache Kernels"]
        QKRotary["QKApplyRotary Kernels"]
        Extension["PyTorch Extension"]
    end
    
    QA --> LHHM
    QA --> PKVT
    QA --> PatchFn
    PKVT --> AppendKVCache
    PatchFn --> LlamaInt
    PatchFn --> MistralInt
    AppendKVCache --> Extension
    QKRotary --> Extension
```

Sources: [evaluation/quest_attention.py:1-267](), [kernels/include/decode/decode_page.cuh:16-732](), [quest/ops/CMakeLists.txt:1-45]()

## Quest Attention Implementation

The core of Quest is the modified attention mechanism implemented in `QuestAttention` which selectively processes only the most relevant tokens from the context.

### Local Heavy Hitter Mask

The `local_heavy_hitter_mask` function determines which tokens contribute most significantly to the attention output:

```mermaid
flowchart TD
    attn_weights["Attention Weights<br>[BS, head, query, keys]"] --> chunk["Chunk Attention Weights"]
    chunk --> topk["Find Top-k Important Chunks"]
    topk --> expandChunks["Expand Chunks to Original Size"]
    expandChunks --> mask["Boolean Mask of Important Tokens"]
    
    subgraph "Implementation in local_heavy_hitter_mask"
        chunk1["Pad to Divisible by chunk_size"]
        chunk2["Reshape to [BS, head, query, keys/chunk_size, chunk_size]"]
        chunk3["Take Maximum Within Each Chunk (amax)"]
        topk1["Select Top-k Chunks with Highest Max Value"]
        topk2["Convert Indices to Original Token Positions"]
        mask1["Create Boolean Mask with scatter_()"]
        mask2["Remove Padding to Get Final Mask"]
        
        chunk1 --> chunk2 --> chunk3
        chunk3 --> topk1 --> topk2
        topk2 --> mask1 --> mask2
    end
```

Sources: [evaluation/quest_attention.py:23-69]()

### Modified Attention Forward Pass

The forward method modifies the standard attention mechanism to use sparse attention:

```mermaid
flowchart TD
    hidden["Hidden States"] --> query["Query States"]
    hidden --> key["Key States"]
    hidden --> value["Value States"]
    
    query --> rotary["Apply Rotary Embeddings"]
    key --> rotary
    
    rotary --> matmul["Compute attn_weights = Q·K^T"]
    matmul --> sign["Calculate Max Key Values<br>(for each query)"]
    sign --> quantize["Compute quantized_weight<br>(Estimation of token importance)"]
    
    quantize --> heavyHitter["local_heavy_hitter_mask()"]
    heavyHitter --> mask["Create Sparse Attention Mask"]
    
    mask --> apply["Apply Mask to Attention Weights"]
    apply --> softmax["Softmax on Remaining Values"]
    
    softmax --> output["Compute Attention Output<br>(Only with Important Tokens)"]
    value --> output
    
    output --> projectOut["Project Output<br>(o_proj)"]
```

Sources: [evaluation/quest_attention.py:72-240]()

### Model Patching

Quest integrates with existing models by patching the attention mechanism at runtime:

```mermaid
flowchart LR
    model["LLM Model"] --> enable["enable_quest_attention_eval()"]
    enable --> findAttention["Find Attention Modules"]
    findAttention --> patch["Patch with Quest Attention"]
    
    subgraph "Patching Process"
        patch1["Store Original Forward as flash_forward"]
        patch2["Replace forward() with Quest Implementation"]
        patch3["Set token_budget and chunk_size Parameters"]
        
        patch1 --> patch2 --> patch3
    end
```

Sources: [evaluation/quest_attention.py:247-266](), [evaluation/llama.py:493-505](), [evaluation/mistral.py:491-503]()

## Paged KV Cache Implementation

Quest implements a paged key-value cache system to efficiently manage memory for large context windows.

### paged_kv_t Structure

The core data structure is `paged_kv_t`, which organizes the KV cache into pages:

```mermaid
classDiagram
    class paged_kv_t {
        +uint32_t num_heads
        +uint32_t page_size
        +uint32_t head_dim
        +uint32_t batch_size
        +uint32_t page_budget
        +uint32_t last_page_len
        +IdType last_page_idx
        +DType* data
        +IdType* indices
        +DType** ptrs
        +IdType* indptr
        +get_k_elem_offset()
        +get_v_elem_offset()
        +get_k_ptr()
        +get_v_ptr()
    }
```

The structure includes:
- Metadata: `num_heads`, `page_size`, `head_dim`, `batch_size`, `page_budget`
- Memory pointers: `data` (raw data), `indices` (page indices), `indptr` (batch boundaries)
- Access methods: `get_k_elem_offset()`, `get_v_elem_offset()`, `get_k_ptr()`, `get_v_ptr()`

Sources: [kernels/include/decode/decode_page.cuh:79-352]()

### Page Management

Quest implements two key operations for page management:

1. **AppendPagedKVCacheDecode**: Adds a single new token to the KV cache during decoding
2. **AppendPagedKVCachePrefill**: Adds multiple tokens during the prefill phase

```mermaid
flowchart TD
    append["AppendPagedKVCache"] --> ifDecode{"Decode or Prefill?"}
    
    ifDecode -->|"Decode<br>(Single Token)"| decode["AppendPagedKVCacheDecodeKernel"]
    ifDecode -->|"Prefill<br>(Multiple Tokens)"| prefill["AppendPagedKVCachePrefillKernel"]
    
    decode --> updateCache["Update KV Cache"]
    prefill --> updateCache
    
    updateCache --> calculateMeta["Update Metadata for<br>Page Selection"]
```

Sources: [kernels/include/decode/decode_page.cuh:392-642]()

## CUDA Kernels

Quest uses custom CUDA kernels to implement core functionality efficiently.

### Key Kernels

The system includes several specialized CUDA kernels:

| Kernel | Purpose |
|--------|---------|
| `AppendPagedKVCacheDecodeKernel` | Appends a single token to the paged KV cache |
| `AppendPagedKVCachePrefillKernel` | Appends multiple tokens to the paged KV cache |
| `QKApplyRotaryInPlaceKernel` | Applies rotary position embeddings |

```mermaid
flowchart LR
    PyTorch["PyTorch API"] --> Extension["PyTorch C++ Extension"]
    Extension --> CUDA["CUDA Kernels"]
    
    subgraph "CUDA Implementation"
        AppendDecode["AppendPagedKVCacheDecodeKernel"]
        AppendPrefill["AppendPagedKVCachePrefillKernel"]
        QKApplyRotary["QKApplyRotaryInPlaceKernel"]
    end
    
    CUDA --> AppendDecode
    CUDA --> AppendPrefill
    CUDA --> QKApplyRotary
    
    AppendDecode --> DataManagement["Key-Value Cache Management"]
    AppendPrefill --> DataManagement
    QKApplyRotary --> PositionalEncoding["Position Encoding"]
```

Sources: [kernels/include/decode/decode_page.cuh:392-728]()

### Vectorized Operations

The kernels utilize vectorized operations for efficiency:

```mermaid
flowchart TD
    input["Input Data"] --> vectorize["Vectorize to vec_t<DType, vec_size>"]
    vectorize --> process["Process Data in Vectors"]
    process --> store["Store Results"]
    
    subgraph "Vector Operations"
        load["cast_load()"]
        compute["Vector Math Operations"]
        reduction["vec_reduct() for Min/Max"]
        store_op["cast_store()"]
        
        load --> compute --> reduction --> store_op
    end
```

Sources: [kernels/include/decode/decode_page.cuh:353-378]()

## PyTorch Extension

Quest exposes its CUDA functionality to Python through a PyTorch extension.

### Build Configuration

The extension is built using CMake with the following dependencies:

- PyTorch
- CUDA
- pybind11
- FlashInfer (for some algorithms)
- RAFT (for CUDA utilities)

```mermaid
flowchart TD
    CMake["CMakeLists.txt"] --> FindDeps["Find Dependencies"]
    FindDeps --> CompileOps["Compile CUDA Operations"]
    CompileOps --> BuildExt["Build PyTorch Extension"]
    
    subgraph "Dependencies"
        PyTorch["PyTorch"]
        CUDA["CUDA Toolkit"]
        Pybind["pybind11"]
        FlashInfer["FlashInfer"]
        RAFT["RAPIDS RAFT"]
    end
    
    FindDeps --> PyTorch
    FindDeps --> CUDA
    FindDeps --> Pybind
    FindDeps --> FlashInfer
    FindDeps --> RAFT
```

Sources: [quest/ops/CMakeLists.txt:1-45](), [kernels/CMakeLists.txt:1-100]()

## Model Integration

Quest integrates with both Llama and Mistral models through runtime patching of the attention mechanisms.

### Integration Process

```mermaid
flowchart TD
    HF["HuggingFace Transformers"] --> LlamaModel["LlamaModel"]
    HF --> MistralModel["MistralModel"]
    
    LlamaModel --> LlamaAttention["LlamaAttention"]
    MistralModel --> MistralAttention["MistralAttention"]
    
    LlamaAttention --> enable["enable_tuple_kv_cache_for_llama()"]
    MistralAttention --> enableMistral["enable_tuple_kv_cache_for_mistral()"]
    
    enable --> PatchLlama["Patch Llama with Quest Attention"]
    enableMistral --> PatchMistral["Patch Mistral with Quest Attention"]
    
    PatchLlama --> QuestAttention["QuestAttention Implementation"]
    PatchMistral --> QuestAttention
    
    QuestAttention --> LHHM["local_heavy_hitter_mask()"]
    QuestAttention --> KVCache["Paged KV Cache"]
```

Sources: [evaluation/llama.py:493-505](), [evaluation/mistral.py:491-503]()

### Attention Patching Details

The patching process includes the following steps:

1. Store the original attention forward method as `flash_forward`
2. Replace the `forward` method with Quest's implementation
3. Set the `token_budget` and `chunk_size` parameters for controlling sparsity
4. Add a `layer_id` attribute to help the implementation identify which layers to apply sparsity to

For compatibility with different key-value cache formats, Quest can enable tuple KV cache mode through `enable_tuple_kv_cache_for_llama()` and `enable_tuple_kv_cache_for_mistral()`.

Sources: [evaluation/quest_attention.py:247-266](), [evaluation/llama.py:493-505](), [evaluation/mistral.py:491-503]()

## Implementation Workflow

The following diagram shows the complete workflow of the Quest implementation:

```mermaid
flowchart TD
    ModelLoad["Load Pretrained Model"] --> Patch["Patch with enable_quest_attention_eval()"]
    
    Patch --> InputProcess["Process Input Tokens"]
    InputProcess --> Forward["Model Forward Pass"]
    
    Forward --> QuestAttention["QuestAttention.forward()"]
    QuestAttention --> QueryProj["Compute Query Projection"]
    QueryProj --> KeyValueProj["Compute Key/Value Projection"]
    
    KeyValueProj --> PositionEmbed["Apply Rotary Embeddings"]
    PositionEmbed --> UpdateKVCache["Update Paged KV Cache"]
    
    UpdateKVCache --> ComputeAttention["Compute Initial Attention Weights"]
    ComputeAttention --> EstimateImportance["Estimate Token Importance"]
    EstimateImportance --> SelectTokens["Select Important Tokens (local_heavy_hitter_mask)"]
    
    SelectTokens --> MaskAttention["Apply Mask to Attention Weights"]
    MaskAttention --> Softmax["Apply Softmax to Masked Weights"]
    Softmax --> AttentionOutput["Compute Sparse Attention Output"]
    
    AttentionOutput --> Project["Project Output (o_proj)"]
    Project --> Output["Return Output"]
```

Sources: [evaluation/quest_attention.py:72-240]()

---

# Page: CUDA Kernels

# CUDA Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/CMakeLists.txt](kernels/CMakeLists.txt)
- [kernels/include/decode/decode_page.cuh](kernels/include/decode/decode_page.cuh)
- [quest/ops/CMakeLists.txt](quest/ops/CMakeLists.txt)

</details>



This page documents the core CUDA kernels that implement Quest's efficient KV cache management and rotary position embeddings. These kernels are the performance-critical components that enable query-aware sparsity and selective token loading.

For information about the high-level paged KV cache data structure and page selection strategy, see [Paged KV Cache](#2.2). For details on how these kernels are exposed to Python through PyBind11, see [PyTorch Extension](#3.3). For performance profiling of these kernels, see [Kernel Benchmarks](#6.1).

## Overview

Quest implements three primary CUDA kernels that handle key-value cache operations during inference:

| Kernel | Purpose | Phase | Key Features |
|--------|---------|-------|--------------|
| `AppendPagedKVCacheDecodeKernel` | Append single token to KV cache | Decode | Updates min/max metadata per page |
| `AppendPagedKVCachePrefillKernel` | Append multiple tokens to KV cache | Prefill | Batch processes entire input sequence |
| `QKApplyRotaryInPlaceKernel` | Apply RoPE to query and key vectors | Both | In-place modification with configurable scale/theta |

All kernels operate on the `paged_kv_t` data structure and support both `PageStorage::kIndices` (index-based) and `PageStorage::kPointer` (pointer-based) storage modes, though Quest primarily uses the indices mode with dynamic page selection.

**Sources:** [kernels/include/decode/decode_page.cuh:1-732]()

## Kernel Architecture

```mermaid
graph TB
    subgraph "CUDA Kernel Layer"
        AppendDecode["AppendPagedKVCacheDecodeKernel<br/>[decode_page.cuh:398-449]"]
        AppendPrefill["AppendPagedKVCachePrefillKernel<br/>[decode_page.cuh:471-562]"]
        RoPE["QKApplyRotaryInPlaceKernel<br/>[decode_page.cuh:644-692]"]
    end
    
    subgraph "Data Structures"
        PagedKV["paged_kv_t<br/>Main KV cache structure"]
        CandidateKV["candidate_kv<br/>Min/max metadata cache"]
        QKTensors["Q, K, V tensors<br/>NHD layout"]
    end
    
    subgraph "Helper Operations"
        VecReduct["vec_reduct<br/>Min/max reduction"]
        GetOffset["get_k_elem_offset<br/>get_v_elem_offset"]
        VecRoPE["vec_apply_llama_rope<br/>RoPE computation"]
    end
    
    QKTensors --> RoPE
    RoPE --> AppendDecode
    RoPE --> AppendPrefill
    
    PagedKV --> AppendDecode
    PagedKV --> AppendPrefill
    CandidateKV --> AppendDecode
    CandidateKV --> AppendPrefill
    
    AppendDecode --> VecReduct
    AppendPrefill --> VecReduct
    AppendDecode --> GetOffset
    AppendPrefill --> GetOffset
    RoPE --> VecRoPE
```

**Sources:** [kernels/include/decode/decode_page.cuh:79-352](), [kernels/include/decode/decode_page.cuh:354-378](), [kernels/include/decode/decode_page.cuh:398-728]()

## Paged KV Cache Structure

The `paged_kv_t` template structure is the central data type used by all KV cache kernels. It encapsulates the paged memory layout and provides methods for computing element offsets.

### Template Parameters

```cpp
template <PageStorage page_storage, QKVLayout layout, typename DType, typename IdType>
struct paged_kv_t
```

| Parameter | Values | Description |
|-----------|--------|-------------|
| `page_storage` | `kIndices` or `kPointer` | Storage mode for page references |
| `layout` | `kHND` or `kNHD` | Memory layout: Head-N-Dim or N-Head-Dim |
| `DType` | `half`, `float`, etc. | Data type for KV values |
| `IdType` | `int32_t`, `int64_t` | Index data type |

### Key Fields

```cpp
uint32_t num_heads;        // Number of attention heads
uint32_t page_size;        // Tokens per page (typically 16)
uint32_t head_dim;         // Dimension per head (e.g., 128)
uint32_t batch_size;       // Current batch size
uint32_t page_budget;      // Maximum pages to keep (token_budget / page_size)
uint32_t last_page_len;    // Valid tokens in the last page
IdType last_page_idx;      // Index of the last page
DType* data;               // Flattened KV cache buffer
IdType* indices;           // Page index array [num_heads, page_budget]
IdType* indptr;            // Page indptr array [batch_size + 1]
```

The `data` buffer has internal layout:
- **HND layout**: `[max_num_pages, 2, num_heads, page_size, head_dim]`
- **NHD layout**: `[max_num_pages, 2, page_size, num_heads, head_dim]`

The factor of 2 in the second dimension separates K (index 0) and V (index 1) within each page.

**Sources:** [kernels/include/decode/decode_page.cuh:79-187]()

### Offset Computation Methods

The structure provides methods to compute element offsets for accessing K and V values:

| Method | Purpose | Returns |
|--------|---------|---------|
| `get_k_elem_offset(page_idx, head_idx, entry_idx, feat_idx)` | K offset in global buffer | `size_t` offset |
| `get_v_elem_offset(page_idx, head_idx, entry_idx, feat_idx)` | V offset in global buffer | `size_t` offset |
| `get_k_elem_offset_in_page(head_idx, entry_idx, feat_idx)` | K offset within page | `size_t` offset |
| `get_v_elem_offset_in_page(head_idx, entry_idx, feat_idx)` | V offset within page | `size_t` offset |
| `get_k_ptr(page_iter, head_idx, entry_idx, feat_idx)` | K pointer (device-side) | `DType*` |
| `get_v_ptr(page_iter, head_idx, entry_idx, feat_idx)` | V pointer (device-side) | `DType*` |

**Sources:** [kernels/include/decode/decode_page.cuh:196-323]()

## AppendPagedKVCacheDecode

This kernel appends a single newly generated token to the KV cache during the decode (autoregressive generation) phase. It also updates the min/max metadata stored in `candidate_kv` for efficient page selection.

### Kernel Launch Configuration

```mermaid
graph LR
    Grid["Grid Dimensions<br/>nblks = (batch_size)"]
    Block["Block Dimensions<br/>nthrs = (head_dim/vec_size, num_heads)"]
    Thread["Thread Mapping<br/>tx = feature index<br/>ty = head index"]
    
    Grid --> Block
    Block --> Thread
```

- **Grid**: One block per batch element
- **Block**: `(bdx, bdy)` where `bdx = head_dim / vec_size` and `bdy = num_heads`
- **Thread**: `tx` iterates over features, `ty` selects head

**Sources:** [kernels/include/decode/decode_page.cuh:576-597]()

### Kernel Operation

```mermaid
sequenceDiagram
    participant Thread
    participant PagedKV as "paged_kv (KV Cache)"
    participant CandidateKV as "candidate_kv (Metadata)"
    participant Input as "Input K/V Tensors"
    
    Thread->>PagedKV: Compute seq_len from indptr
    Thread->>PagedKV: Calculate page_iter and entry_idx
    Thread->>CandidateKV: Load existing local_max, local_min
    Thread->>Input: Load new key value (local_k)
    Thread->>Thread: vec_reduct(local_max, local_k) [max]
    Thread->>Thread: vec_reduct(local_min, local_k) [min]
    Thread->>PagedKV: Store local_k to KV cache
    Thread->>CandidateKV: Update local_max metadata
    Thread->>CandidateKV: Update local_min metadata
    Thread->>PagedKV: Memcpy V value to cache
```

**Key Operations:**

1. **Sequence Length Calculation** [decode_page.cuh:408-410](): 
   ```
   seq_len = (num_full_pages) * page_size + last_page_len
   ```

2. **Page Position** [decode_page.cuh:413-414]():
   ```
   page_iter = indptr[batch_idx] + (seq_len - 1) / page_size
   entry_idx = (seq_len - 1) % page_size
   ```

3. **Metadata Update** [decode_page.cuh:422-446](): Loads existing min/max from `candidate_kv` (if `entry_idx > 0`), performs element-wise reduction with new key, and stores updated metadata.

4. **Value Storage** [decode_page.cuh:447-448](): V values are directly copied without metadata tracking.

**Sources:** [kernels/include/decode/decode_page.cuh:398-449](), [kernels/include/decode/decode_page.cuh:576-597]()

### Min/Max Metadata Purpose

The min/max values stored per page enable efficient approximation of attention scores without loading actual KV values. During page selection, Quest computes:

```
quantized_weight ≈ sum(max(q * k_max, 0) - max(q * k_min, 0))
```

This approximates the maximum possible attention contribution from each page, allowing selection of the most critical pages before loading full KV data.

**Sources:** [kernels/include/decode/decode_page.cuh:422-446]()

## AppendPagedKVCachePrefill

This kernel appends multiple tokens to the KV cache during the prefill phase, processing the entire input prompt in parallel. It uses a 2D grid to handle both batch and head dimensions, with threads iterating over pages.

### Kernel Launch Configuration

```mermaid
graph TD
    Grid["Grid Dimensions<br/>nblks = (batch_size, num_heads)"]
    Block["Block Dimensions<br/>nthrs = (head_dim/vec_size, page_stride)"]
    Thread["Thread Mapping<br/>tx = feature index<br/>ty = page offset stride"]
    
    Grid --> Block
    Block --> Thread
    
    Note["page_stride = 512 / (head_dim/vec_size)<br/>Typically ~4-8 pages per block"]
```

- **Grid**: 2D grid with `(batch_size, num_heads)`
- **Block**: `(bdx, bdy)` where `bdx = head_dim / vec_size` and `bdy = 512 / bdx`
- **Parallelization**: Each thread processes multiple pages with stride `bdy`

**Sources:** [kernels/include/decode/decode_page.cuh:612-642]()

### Kernel Operation Flow

```mermaid
flowchart TD
    Start["Thread (batch_idx, head_idx, tx, ty)"]
    CalcSeq["Calculate seq_len, append_seq_len<br/>from indptr and append_indptr"]
    InitPage["start_page_offset = append_start_seq / page_size + ty"]
    
    LoopStart{"page_offset < page_nums?"}
    CalcCandidate["Calculate candidate_page_idx<br/>and candidate_entry_idx"]
    LoadMeta["Load or initialize local_max, local_min"]
    
    EntryLoop["For each entry_idx in [start_entry, end_entry):"]
    LoadK["Load K from input tensor"]
    Reduce["vec_reduct: Update local_max, local_min"]
    StoreK["Store K to paged_kv"]
    StoreV["Memcpy V to paged_kv"]
    
    StoreMeta["Store updated local_max, local_min<br/>to candidate_kv"]
    NextPage["page_offset += bdy (stride)"]
    
    Start --> CalcSeq
    CalcSeq --> InitPage
    InitPage --> LoopStart
    LoopStart -->|Yes| CalcCandidate
    CalcCandidate --> LoadMeta
    LoadMeta --> EntryLoop
    EntryLoop --> LoadK
    LoadK --> Reduce
    Reduce --> StoreK
    StoreK --> StoreV
    StoreV --> StoreMeta
    StoreMeta --> NextPage
    NextPage --> LoopStart
    LoopStart -->|No| End["Complete"]
```

**Key Differences from Decode:**

1. **Batch Processing** [decode_page.cuh:525-550](): Loops over multiple entries per page, processing all tokens in the append sequence.

2. **Strided Page Access** [decode_page.cuh:491-492](): Threads process pages with stride `bdy` to maximize parallelism.

3. **Metadata Granularity** [decode_page.cuh:496-497](): Metadata is stored at page granularity in `candidate_kv`, with one metadata entry per `page_size` pages in the actual KV cache.

4. **Input Indexing** [decode_page.cuh:530-536](): Uses `append_indptr` to correctly index into the input K/V tensors, which contain only the newly added tokens.

**Sources:** [kernels/include/decode/decode_page.cuh:471-562](), [kernels/include/decode/decode_page.cuh:612-642]()

## QKApplyRotaryInPlace

This kernel applies Rotary Position Embeddings (RoPE) to query and key tensors in-place. It processes both Q and K in a single kernel launch by allocating blocks for both `num_qo_heads` (query heads) and `num_kv_heads` (key heads).

### RoPE Computation

RoPE applies position-dependent rotations to pairs of features:

```
freq[i] = rope_scale * (1/rope_theta) ^ (2*(i % (head_dim/2)) / head_dim)
```

For each position `pos` and feature pair `(x, y)`, the rotation is:
```
x' = x * cos(pos * freq) - y * sin(pos * freq)
y' = x * sin(pos * freq) + y * cos(pos * freq)
```

**Sources:** [kernels/include/decode/decode_page.cuh:644-692]()

### Kernel Launch Configuration

```mermaid
graph TB
    Grid["Grid Dimensions<br/>nblks = (num_qo_heads + num_kv_heads)"]
    Block["Block Dimensions<br/>nthrs = (head_dim/vec_size, threads_per_block / bdx)"]
    
    Partition["Block Partitioning"]
    QBlocks["Blocks [0, num_qo_heads)<br/>Process Q tensor"]
    KBlocks["Blocks [num_qo_heads, num_qo_heads+num_kv_heads)<br/>Process K tensor"]
    
    Grid --> Block
    Block --> Partition
    Partition --> QBlocks
    Partition --> KBlocks
```

- **Grid**: Total blocks = `num_qo_heads + num_kv_heads`
- **Block Partitioning**: First `num_qo_heads` blocks process Q, remaining process K
- **Thread Configuration**: `bdx = head_dim / vec_size`, `bdy = max(128, bdx) / bdx`

**Sources:** [kernels/include/decode/decode_page.cuh:694-728]()

### Kernel Implementation Details

| Aspect | Implementation |
|--------|----------------|
| **Frequency Precomputation** | Each thread computes RoPE frequencies for its assigned feature dimensions [decode_page.cuh:655-661]() |
| **Position Offset** | Uses `past_kv_len` as base offset, adds sequence position [decode_page.cuh:666, 680]() |
| **Q Processing** | Blocks `bx < num_qo_heads` apply RoPE to Q tensor [decode_page.cuh:663-677]() |
| **K Processing** | Blocks `bx >= num_qo_heads` apply RoPE to K tensor [decode_page.cuh:678-691]() |
| **Sequence Parallelism** | Thread `ty` processes every `bdy`-th token [decode_page.cuh:668-676, 682-690]() |
| **Vector Operations** | Uses `vec_apply_llama_rope` for efficient computation [decode_page.cuh:673, 687]() |

**Sources:** [kernels/include/decode/decode_page.cuh:644-692](), [kernels/include/decode/decode_page.cuh:694-728]()

## Supporting Utilities

### Vector Reduction Operations

The `vec_reduct` template function performs element-wise min or max reductions on vectorized data:

```cpp
template <typename DType, size_t vec_size, bool getMax>
__device__ void vec_reduct(vec_t<DType, vec_size>& tgt_vec, 
                          vec_t<DType, vec_size>& src_vec)
```

- **Purpose**: Update min/max metadata by comparing target and source vectors
- **Template Parameter `getMax`**: `true` for max, `false` for min
- **Specialization**: Half-precision version uses `__hmax` and `__hmin` intrinsics [decode_page.cuh:367-378]()
- **Usage**: Called during both decode and prefill to maintain per-page metadata

**Sources:** [kernels/include/decode/decode_page.cuh:354-378]()

### Vectorization Strategy

All kernels use vectorized memory access for efficiency:

| Head Dimension | Vector Size | Threads per Head |
|----------------|-------------|------------------|
| 64 | 2 or 4 | 16-32 |
| 128 | 4 or 8 | 16-32 |
| 256 | 8 or 16 | 16-32 |

The vector size is computed as:
```cpp
constexpr uint32_t vec_size = std::max(16 / sizeof(DType), HEAD_DIM / 32);
```

This ensures:
- Minimum 16-byte memory transactions (coalesced access)
- Maximum 32 threads per head dimension (occupancy optimization)

**Sources:** [kernels/include/decode/decode_page.cuh:586](), [kernels/include/decode/decode_page.cuh:623](), [kernels/include/decode/decode_page.cuh:709]()

## Build Configuration

### Kernel Compilation

The CUDA kernels are compiled into both standalone binaries (for testing/benchmarking) and shared libraries (for Python integration):

```mermaid
graph TD
    Source["kernels/src/<br/>Test and Bench Files"]
    Header["kernels/include/decode/decode_page.cuh"]
    
    CMakeKernels["kernels/CMakeLists.txt"]
    CMakeOps["quest/ops/CMakeLists.txt"]
    
    Binaries["Standalone Binaries<br/>test_batch_decode<br/>bench_batch_decode<br/>test_page<br/>bench_page"]
    
    SharedLib["Shared Library<br/>_kernels.so"]
    
    Source --> CMakeKernels
    Header --> CMakeKernels
    Header --> CMakeOps
    
    CMakeKernels --> Binaries
    CMakeOps --> SharedLib
    
    FlashInfer["3rdparty/flashinfer<br/>vec_dtypes, layout, rope"]
    Raft["raft::raft<br/>GPU algorithms"]
    NVBench["nvbench<br/>Profiling"]
    GTest["googletest<br/>Unit tests"]
    
    FlashInfer --> CMakeKernels
    FlashInfer --> CMakeOps
    Raft --> CMakeKernels
    Raft --> CMakeOps
    NVBench --> Binaries
    GTest --> Binaries
```

### Test Binaries

| Binary | Purpose | Source File |
|--------|---------|-------------|
| `test_batch_decode` | Unit tests for decode kernel | [kernels/src/test/test_batch_decode.cu]() |
| `test_page` | Unit tests for page operations | [kernels/src/test/test_page.cu]() |
| `test_prefill` | Unit tests for prefill kernel | [kernels/src/test/test_prefill.cu]() |
| `bench_batch_decode` | NVBench profiling for decode | [kernels/src/bench/bench_batch_decode.cu]() |
| `bench_page` | NVBench profiling for page ops | [kernels/src/bench/bench_page.cu]() |
| `bench_prefill` | NVBench profiling for prefill | [kernels/src/bench/bench_prefill.cu]() |

**Sources:** [kernels/CMakeLists.txt:1-100]()

### Compilation Flags

Key compilation options applied to all CUDA kernels:

```cmake
--expt-extended-lambda --expt-relaxed-constexpr
```

- **Extended Lambda**: Enables device lambda functions in CUDA
- **Relaxed Constexpr**: Allows more flexible compile-time evaluation

**Sources:** [kernels/CMakeLists.txt:35](), [quest/ops/CMakeLists.txt:44]()

### Dependencies

| Dependency | Purpose | Usage |
|------------|---------|-------|
| **libraft** | GPU algorithm primitives | Provides select-k for page selection |
| **flashinfer** | Attention kernel primitives | Provides `vec_t`, `QKVLayout`, RoPE utilities |
| **pybind11** | Python bindings | Wraps kernels for PyTorch integration |
| **nvbench** | CUDA profiling framework | Performance measurement |
| **googletest** | C++ unit testing | Correctness verification |

**Sources:** [kernels/CMakeLists.txt:22-28](), [quest/ops/CMakeLists.txt:14-35]()

---

# Page: Model Integration

# Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [evaluation/llama.py](evaluation/llama.py)
- [evaluation/mistral.py](evaluation/mistral.py)

</details>



## Purpose and Scope

This document explains how the Quest system integrates with existing transformer-based language models to enable query-aware sparsity for efficient long-context inference. It covers the modification of attention mechanisms in models like Llama and Mistral, the patching process, and how the Quest attention implementation replaces standard attention mechanisms.

For details about the core query-aware sparsity mechanism itself, see [Query-Aware Sparsity](#2.1). For information about the low-level CUDA kernel implementation, see [CUDA Kernels](#3.1).

## Integration Architecture

Quest integrates with existing transformer models by replacing their default attention mechanisms with a custom implementation that performs query-aware sparsity operations. This approach allows Quest to be used with popular model architectures without requiring architectural changes to the models themselves.

```mermaid
flowchart TD
    subgraph "HuggingFace Models"
        LLM["Transformer LLM"]
        LLama["LlamaForCausalLM"]
        Mistral["MistralForCausalLM"]
        
        LLM --> LLama
        LLM --> Mistral
    end
    
    subgraph "Quest Integration"
        QA["QuestAttention"]
        Patching["Model Patching Functions"]
        KVCache["Paged KV Cache"]
        
        Patching --> QA
        QA --> KVCache
    end
    
    LLama -- "Patched with" --> QA
    Mistral -- "Patched with" --> QA
    
    subgraph "Execution Flow"
        InputTokens["Input Tokens"]
        ModelFwd["Model Forward Pass"]
        Attention["Original Attention Layer"]
        QuestAttention["Quest Attention Layer"]
        OutputTokens["Output Tokens"]
        
        InputTokens --> ModelFwd
        ModelFwd --> Attention
        Attention -. "Replaced by" .-> QuestAttention
        QuestAttention --> OutputTokens
    end
```

Sources: [evaluation/quest_attention.py:247-267](), [evaluation/llama.py:493-505](), [evaluation/mistral.py:491-503]()

## Integration Components

### QuestAttention Implementation

The core of the integration is the `QuestAttention` module that replaces the standard attention mechanisms. Quest applies a query-aware approach to select only the most critical pages from the KV cache during inference.

```mermaid
classDiagram
    class QuestAttention {
        -layer_id
        -token_budget
        -chunk_size
        +flash_forward() 
        +forward()
    }
    
    class LlamaAttention {
        +forward()
    }
    
    class MistralAttention {
        +forward()
    }
    
    LlamaAttention <|-- QuestAttention : replaces
    MistralAttention <|-- QuestAttention : replaces
    
    QuestAttention -- "local_heavy_hitter_mask()" : uses
```

Sources: [evaluation/quest_attention.py:23-69](), [evaluation/quest_attention.py:72-240]()

The `QuestAttention` forward method implements the query-aware sparse attention mechanism that:

1. Processes incoming hidden states to produce query, key, and value states
2. Applies rotary position embeddings
3. Computes attention weights between query and key states
4. Identifies critical KV cache pages using the local heavy hitter mask
5. Applies sparsity by masking non-critical parts of the attention weights
6. Computes the final attention output using only the critical parts of the KV cache

### Model Patching Process

Quest patches the target model's attention mechanism during initialization by replacing the standard attention's forward method with its own implementation.

```mermaid
sequenceDiagram
    participant App as Application
    participant Model as LLM Model
    participant Attention as Original Attention
    participant Quest as enable_quest_attention_eval
    participant QuestAttn as Quest Attention
    
    App->>Quest: Call with model and args
    Quest->>Model: Traverse model modules
    loop For each module
        Quest->>Attention: Check if LlamaAttention or MistralAttention
        alt Is attention module
            Quest->>Attention: Store original forward as flash_forward
            Quest->>Attention: Replace forward with Quest implementation
            Quest->>Attention: Set token_budget and chunk_size
        end
    end
    App->>Model: Normal inference call
    Model->>QuestAttn: Forward pass reaches attention layer
    QuestAttn->>QuestAttn: Apply query-aware sparsity
    QuestAttn-->>Model: Return sparse attention output
```

Sources: [evaluation/quest_attention.py:247-267]()

## Supported Models

Quest currently supports the following models:

| Model Family | Supported Classes | Integration File |
|--------------|-------------------|------------------|
| Llama        | LlamaForCausalLM, LlamaAttention | [evaluation/llama.py]() |
| Mistral      | MistralForCausalLM, MistralAttention | [evaluation/mistral.py]() |

The integration is designed to be compatible with HuggingFace Transformers library implementations of these models.

### Tuple KV Cache Compatibility

Quest provides compatibility with both newer DynamicCache and older tuple-style KV cache implementations to ensure broad compatibility with different versions of the HuggingFace Transformers library.

```mermaid
flowchart TD
    subgraph "KV Cache Handling"
        Input["Attention Forward Pass"]
        CheckCache["Check Cache Type"]
        Dynamic["DynamicCache"]
        Tuple["Tuple Cache"]
        
        Input --> CheckCache
        CheckCache -->|"instanceof DynamicCache"| Dynamic
        CheckCache -->|"else"| Tuple
        
        Dynamic -->|"use_cache=true"| UpdateDynamic["key_states, value_states = past_key_value.update(...)"]
        Tuple -->|"past_key_value != null"| ConcatTuple["Concat past_key_value with current states"]
        
        UpdateDynamic --> Output["Continue Attention Computation"]
        ConcatTuple --> Output
    end
```

Sources: [evaluation/quest_attention.py:111-137]()

## Integration Process

The integration process consists of the following steps:

1. **Enable Tuple KV Cache**: For older models that use tuple-style KV cache, call `enable_tuple_kv_cache_for_llama()` or `enable_tuple_kv_cache_for_mistral()` to ensure compatibility.

2. **Enable Quest Attention**: Call `enable_quest_attention_eval()` with the model and configuration arguments to patch the model's attention mechanism.

3. **Configure Sparsity Parameters**: During the patching process, set the `token_budget` and `chunk_size` parameters that control the level of sparsity applied during inference.

### Integration Code Flow

The patching process works by replacing the original forward methods with Quest's implementations:

1. The original forward method is stored as `flash_forward` for fallback purposes
2. Quest's forward method is set as the new forward method
3. During inference, if the conditions are met (e.g., decoding a single token), the Quest attention is applied
4. Otherwise, the original attention implementation is used via the stored `flash_forward` method

Sources: [evaluation/quest_attention.py:247-267](), [evaluation/quest_attention.py:84-93]()

## Integration Customization

Quest's integration can be customized through several parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| token_budget | Maximum number of tokens to consider in the sparse attention | Model-dependent |
| chunk_size | Size of chunks for grouping tokens when calculating criticality | 16 |

These parameters allow for fine-tuning the trade-off between efficiency and accuracy for different use cases and context lengths.

Sources: [evaluation/quest_attention.py:206-215](), [evaluation/quest_attention.py:264-266]()

## Dynamic Behavior at Runtime

At runtime, Quest dynamically decides whether to use the specialized sparse attention mechanism or fall back to the standard flash attention implementation based on inference conditions:

```mermaid
flowchart TD
    Input["Forward call"] --> Check["Check q_len > 1 or layer_id < 2"]
    Check -->|"True"| Flash["Use flash_forward (standard attention)"]
    Check -->|"False"| QuestAttn["Use Quest sparse attention"]
    Flash --> Output["Return attention output"]
    QuestAttn --> Output
```

This conditional behavior ensures that Quest is only applied where it's most beneficial, typically during token-by-token decoding in the later transformer layers where context utilization patterns are most pronounced.

Sources: [evaluation/quest_attention.py:84-93]()

---

# Page: PyTorch Extension

# PyTorch Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/CMakeLists.txt](kernels/CMakeLists.txt)
- [kernels/include/decode/decode_page.cuh](kernels/include/decode/decode_page.cuh)
- [pyproject.toml](pyproject.toml)
- [quest/ops/CMakeLists.txt](quest/ops/CMakeLists.txt)

</details>



This document describes the PyTorch extension system in Quest that bridges Python code with high-performance CUDA implementations. The extension allows Quest to efficiently implement its paged KV cache and query-aware attention mechanisms by exposing custom CUDA kernels to PyTorch.

For information about how these kernels are integrated with transformer models, see [Model Integration](#3.2). For details about the CUDA kernels themselves, see [CUDA Kernels](#3.1).

## Architecture Overview

The PyTorch extension in Quest provides an essential bridge between high-level Python code and low-level CUDA implementations, enabling efficient execution of the query-aware sparsity algorithms.

```mermaid
flowchart TD
    subgraph "Python Layer"
        A["Python Application"]
        B["QuestAttention Module"]
    end
    
    subgraph "PyTorch Extension Layer"
        C["_kernels Module"]
        D["Python Bindings (pybind11)"]
    end
    
    subgraph "CUDA Implementation Layer"
        E["AppendPagedKVCache"]
        F["QKApplyRotary"]
        G["paged_kv_t Structure"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    F --> G
```

Sources: [quest/ops/CMakeLists.txt:29-38](), [kernels/include/decode/decode_page.cuh:79-186]()

## Key Components

### Extension Module

The PyTorch extension is compiled into a module named `_kernels` that can be imported from Python. This module exposes the CUDA kernels as Python-callable functions that accept PyTorch tensors.

```mermaid
classDiagram
    class "_kernels" {
        +AppendPagedKVCacheDecode()
        +AppendPagedKVCachePrefill()
        +QKApplyRotaryInPlace()
    }
    
    class "paged_kv_t" {
        +num_heads: uint32_t
        +page_size: uint32_t
        +head_dim: uint32_t
        +batch_size: uint32_t
        +page_budget: uint32_t
        +last_page_len: uint32_t
        +last_page_idx: IdType
        +data: DType*
        +indices: IdType*
        +indptr: IdType*
    }
    
    "_kernels" --> "paged_kv_t" : uses
```

Sources: [quest/ops/CMakeLists.txt:37-38](), [kernels/include/decode/decode_page.cuh:79-126]()

### Key CUDA Operations

The extension exposes several critical CUDA operations:

1. **AppendPagedKVCacheDecode**: Appends new key-value pairs to the paged KV cache during the decoding phase.
   
2. **AppendPagedKVCachePrefill**: Appends multiple key-value pairs to the paged KV cache during the prefill phase.
   
3. **QKApplyRotaryInPlace**: Applies rotary position embeddings to query and key tensors in-place.

These operations are essential for efficiently implementing the query-aware attention mechanism with paged KV cache.

Sources: [kernels/include/decode/decode_page.cuh:576-642](), [kernels/include/decode/decode_page.cuh:694-728]()

## Paged KV Cache Structure

The core of the extension is the `paged_kv_t` structure, which implements a paged key-value cache to manage memory efficiently for long context sequences:

| Member | Type | Description |
|--------|------|-------------|
| num_heads | uint32_t | Number of attention heads |
| page_size | uint32_t | Size of each page in the KV cache |
| head_dim | uint32_t | Dimension of each attention head |
| batch_size | uint32_t | Batch size |
| page_budget | uint32_t | Maximum number of pages (budget) |
| last_page_len | uint32_t | Length of the last page |
| last_page_idx | IdType | Index of the last page |
| data | DType* | Pointer to the flattened KV cache data |
| indices | IdType* | Pointer to page indices array |
| indptr | IdType* | Pointer to page indptr array |

This structure allows for efficient management of memory for long contexts by organizing the KV cache into pages and selecting only the most critical pages during inference.

Sources: [kernels/include/decode/decode_page.cuh:79-126]()

## Extension Build System

The PyTorch extension is built using CMake, which configures the compilation of CUDA code and links it with PyTorch and Python.

```mermaid
flowchart TD
    A["CMake Configuration"]
    B["CUDA Compiler Setup"]
    C["Python/PyTorch Detection"]
    D["pybind11 Integration"]
    E["_kernels Module Build"]
    F["C++/CUDA Sources"]
    
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
    F --> E
```

Key components of the build system:

1. **CMake Configuration**: Sets compiler versions, CUDA architectures, and standards
2. **Python/PyTorch Detection**: Finds Python and PyTorch libraries
3. **pybind11 Integration**: Sets up Python bindings for the CUDA kernels
4. **Module Build**: Compiles the CUDA sources into a PyTorch-compatible module

Sources: [quest/ops/CMakeLists.txt:1-45]()

## Usage Example

The PyTorch extension is used by importing the `_kernels` module and calling its functions with PyTorch tensors. The extension takes care of converting PyTorch tensors to CUDA arrays and back, allowing seamless integration with PyTorch's autograd system.

A typical usage pattern involves:

1. Create PyTorch tensors for keys and values
2. Set up the paged KV cache structure
3. Call the appropriate kernel function from the extension
4. Use the results in subsequent PyTorch operations

## Data Flow

The following diagram illustrates the data flow through the PyTorch extension during inference:

```mermaid
sequenceDiagram
    participant P as Python Code
    participant E as PyTorch Extension
    participant C as CUDA Kernels
    
    P->>E: Create paged_kv_t structure
    P->>E: Prepare query tensor
    P->>E: Generate or retrieve key/value tensors
    E->>C: Call AppendPagedKVCache
    C->>C: Update paged KV cache
    P->>E: Prepare for rotary embeddings
    E->>C: Call QKApplyRotaryInPlace
    C->>C: Apply rotary position embeddings
    C->>E: Return processed tensors
    E->>P: Return results to Python
```

Sources: [kernels/include/decode/decode_page.cuh:576-642](), [kernels/include/decode/decode_page.cuh:694-728]()

## Performance Considerations

The PyTorch extension is designed for high performance when working with long contexts:

1. **Vectorized Operations**: The kernels use vectorized operations to maximize throughput
2. **CUDA Stream Support**: Operations can be executed in different CUDA streams for parallelism
3. **Memory Layout Optimization**: KV cache pages are organized to optimize memory access patterns

These optimizations enable Quest to efficiently process long context sequences by minimizing memory bandwidth requirements and maximizing computational throughput.

Sources: [kernels/include/decode/decode_page.cuh:585-597](), [kernels/include/decode/decode_page.cuh:622-642]()

## Integration with Quest

The PyTorch extension integrates with the rest of the Quest system as follows:

```mermaid
flowchart TD
    A["QuestAttention Module"] --> B["PyTorch Extension (_kernels)"]
    B --> C["paged_kv_t Structure"]
    B --> D["AppendPagedKVCache"]
    B --> E["QKApplyRotary"]
    C --> F["Critical Page Selection"]
    D --> G["KV Cache Management"]
    E --> H["Position Embeddings"]
    F --> I["Sparse Attention Computation"]
    G --> I
    H --> I
    I --> J["Output Hidden States"]
```

When used in the Quest system, the PyTorch extension enables efficient implementation of query-aware sparsity by providing the necessary low-level operations for critical page selection and sparse attention computation.

Sources: [kernels/include/decode/decode_page.cuh:79-126](), [kernels/include/decode/decode_page.cuh:576-642]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [kernels/CMakeLists.txt](kernels/CMakeLists.txt)
- [kernels/include/decode/decode_page.cuh](kernels/include/decode/decode_page.cuh)
- [pyproject.toml](pyproject.toml)
- [quest/ops/CMakeLists.txt](quest/ops/CMakeLists.txt)

</details>



This document describes Quest's build system architecture, including CMake configurations, dependency management, and the compilation process for both CUDA kernels and Python extensions. For information about running the compiled artifacts, see [Usage](#4). For details on the dependencies themselves, see [Dependencies](#7.1).

## Overview

Quest employs a hybrid C++/Python build system that compiles performance-critical CUDA kernels and creates Python bindings through PyBind11. The build process is orchestrated through two separate CMake configurations:

- **Kernel Build**: Compiles CUDA kernels into standalone executables for testing and benchmarking
- **Operator Build**: Creates the `_kernels` Python extension module that wraps CUDA operations for PyTorch
- **Python Package**: Installs the Quest Python package with pinned dependencies

The build system uses Git submodules to manage five external dependencies and supports both native and cross-architecture CUDA compilation.

Sources: [kernels/CMakeLists.txt:1-100](), [quest/ops/CMakeLists.txt:1-45](), [pyproject.toml:1-32]()

## Build System Architecture

```mermaid
graph TB
    subgraph "Source Code"
        KernelSrc["kernels/src/<br/>CUDA kernel implementations"]
        KernelHdr["kernels/include/<br/>CUDA headers (.cuh)"]
        BindSrc["quest/ops/csrc/*.cu<br/>PyBind11 binding code"]
        PythonSrc["quest/<br/>Python modules"]
    end
    
    subgraph "External Dependencies<br/>(Git Submodules)"
        Raft["kernels/3rdparty/raft<br/>libraft GPU algorithms"]
        FlashInfer["kernels/3rdparty/flashinfer<br/>attention primitives"]
        PyBind["kernels/3rdparty/pybind<br/>Python C++ bindings"]
        GTest["kernels/3rdparty/googletest<br/>C++ unit testing"]
        NVBench["kernels/3rdparty/nvbench<br/>CUDA profiling"]
    end
    
    subgraph "CMake Build System"
        KernelCMake["kernels/CMakeLists.txt<br/>Kernel build config"]
        OpsCMake["quest/ops/CMakeLists.txt<br/>Extension build config"]
        RapidsCMake["cmake/fetch_rapids.cmake<br/>RAPIDS-cmake integration"]
        RaftCMake["cmake/get_raft.cmake<br/>RAFT dependency config"]
    end
    
    subgraph "Build Artifacts"
        TestBins["test_* executables<br/>googletest runners"]
        BenchBins["bench_* executables<br/>NVBench profilers"]
        KernelLib["_kernels.so<br/>PyTorch extension module"]
    end
    
    subgraph "Python Installation"
        PyProject["pyproject.toml<br/>Package metadata"]
        QuestPkg["quest package<br/>installed in site-packages"]
    end
    
    KernelSrc --> KernelCMake
    KernelHdr --> KernelCMake
    BindSrc --> OpsCMake
    
    Raft --> KernelCMake
    FlashInfer --> KernelCMake
    FlashInfer --> OpsCMake
    PyBind --> OpsCMake
    GTest --> KernelCMake
    NVBench --> KernelCMake
    
    RapidsCMake --> KernelCMake
    RapidsCMake --> OpsCMake
    RaftCMake --> KernelCMake
    
    KernelCMake --> TestBins
    KernelCMake --> BenchBins
    OpsCMake --> KernelLib
    
    PythonSrc --> PyProject
    KernelLib --> QuestPkg
    PyProject --> QuestPkg
```

**Build System Component Mapping**

Sources: [kernels/CMakeLists.txt:1-100](), [quest/ops/CMakeLists.txt:1-45](), [.gitmodules:1-16]()

## External Dependencies

Quest manages five external dependencies as Git submodules, configured in [.gitmodules:1-16](). These must be initialized before building:

| Submodule | Path | Repository | Purpose |
|-----------|------|------------|---------|
| **flashinfer** | `kernels/3rdparty/flashinfer` | `flashinfer-ai/flashinfer` | Attention kernel primitives, memory layout utilities |
| **googletest** | `kernels/3rdparty/googletest` | `google/googletest` | C++ unit testing framework for kernel correctness |
| **nvbench** | `kernels/3rdparty/nvbench` | `NVIDIA/nvbench` | CUDA kernel performance benchmarking |
| **pybind11** | `kernels/3rdparty/pybind` | `pybind/pybind11` | Python-C++ binding generation |
| **raft** | `kernels/3rdparty/raft` | `rapidsai/raft` | RAPIDS GPU algorithms (select-k operations) |

The FlashInfer library provides the foundational `paged_kv_t` structure and memory layout utilities that Quest extends for query-aware sparsity. RAFT supplies optimized GPU select-k algorithms used during page selection.

Sources: [.gitmodules:1-16]()

## CUDA Kernels Build Configuration

The kernel build system in [kernels/CMakeLists.txt:1-100]() produces standalone executables for testing and benchmarking. It uses RAPIDS-cmake for dependency management and targets multiple build artifacts.

### Compiler Configuration

```cmake
cmake_minimum_required(VERSION 3.26.4)
set(CMAKE_C_COMPILER "/usr/bin/gcc-11")
set(CMAKE_CXX_COMPILER "/usr/bin/g++-11")
set(CMAKE_C_STANDARD 17)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CUDA_STANDARD 17)
```

The build requires GCC 11 and enforces C++17/CUDA 17 standards. CUDA architectures default to native detection but can be overridden via `CMAKE_CUDA_ARCHITECTURES` [kernels/CMakeLists.txt:8-10]().

### Build Targets

The kernel CMake configuration defines ten distinct build targets:

| Target | Source | Purpose | Dependencies |
|--------|--------|---------|--------------|
| `bench_decode_select_k` | `src/bench/bench_decode_select_k.cu` | Benchmark RAFT select-k performance | `raft::raft`, `nvbench::main` |
| `bench_batch_decode` | `src/bench/bench_batch_decode.cu` | Benchmark batch decode attention | `nvbench::main` |
| `test_batch_decode` | `src/test/test_batch_decode.cu` | Test batch decode correctness | `gtest`, `gtest_main` |
| `bench_page` | `src/bench/bench_page.cu` | Benchmark page append operations | `nvbench::main` |
| `test_page` | `src/test/test_page.cu` | Test paged KV cache operations | `gtest`, `gtest_main` |
| `test_max_possible` | `src/test/test_max_possible.cu` | Test max possible attention scores | `gtest`, `gtest_main` |
| `bench_max_possible` | `src/bench/bench_max_possible.cu` | Benchmark max computation | `nvbench::main` |
| `test_prefill` | `src/test/test_prefill.cu` | Test prefill phase operations | `gtest`, `gtest_main` |
| `bench_prefill` | `src/bench/bench_prefill.cu` | Benchmark prefill performance | `nvbench::main` |

Each target follows a consistent pattern with include directories and compile options:

```cmake
add_executable(bench_page ${CMAKE_SOURCE_DIR}/src/bench/bench_page.cu)
target_include_directories(bench_page PRIVATE 
    ${CMAKE_SOURCE_DIR}/include
    ${CMAKE_SOURCE_DIR}/3rdparty/nvbench
    ${CMAKE_SOURCE_DIR}/3rdparty/flashinfer/include
    ${CMAKE_SOURCE_DIR}/src/include)
target_link_libraries(bench_page PRIVATE nvbench::main)
```

[kernels/CMakeLists.txt:54-60]()

### CUDA Compilation Flags

All CUDA targets use extended lambda and relaxed constexpr support:

```cmake
target_compile_options(bench_decode_select_k PRIVATE 
    $<$<COMPILE_LANGUAGE:CUDA>:--expt-extended-lambda --expt-relaxed-constexpr>)
```

These flags enable modern C++ features within CUDA kernels, particularly lambda functions in device code [kernels/CMakeLists.txt:35]().

Sources: [kernels/CMakeLists.txt:1-100]()

## PyTorch Extension Build Configuration

The PyTorch extension build in [quest/ops/CMakeLists.txt:1-45]() creates the `_kernels` Python module that exposes CUDA operations to PyTorch. This build differs from the kernel build by linking against PyTorch libraries and using PyBind11.

### Project Configuration

```mermaid
graph LR
    subgraph "Build Process"
        Sources["quest/ops/csrc/*.cu<br/>PyBind11 wrapper code"]
        CMakeConfig["quest/ops/CMakeLists.txt<br/>project(_kernels)"]
        FindPython["find_package(Python)"]
        FindTorch["find_package(Torch)"]
        FindTorchPy["find_library(torch_python)"]
    end
    
    subgraph "Include Directories"
        KernelHeaders["kernels/include/<br/>Quest CUDA headers"]
        FlashHeaders["flashinfer/include/<br/>FlashInfer utilities"]
        PyBindHeaders["pybind/include/<br/>PyBind11 headers"]
    end
    
    subgraph "Link Libraries"
        TorchLibs["TORCH_LIBRARIES<br/>PyTorch core"]
        TorchPyLib["torch_python<br/>Python binding layer"]
        RaftLib["raft::raft<br/>GPU algorithms"]
        PythonLib["Python::Python<br/>CPython runtime"]
        PyBindMod["pybind11::module<br/>binding infrastructure"]
    end
    
    Sources --> CMakeConfig
    FindPython --> CMakeConfig
    FindTorch --> CMakeConfig
    FindTorchPy --> CMakeConfig
    
    KernelHeaders --> CMakeConfig
    FlashHeaders --> CMakeConfig
    PyBindHeaders --> CMakeConfig
    
    CMakeConfig --> Module["_kernels.so<br/>PyTorch extension"]
    
    TorchLibs --> Module
    TorchPyLib --> Module
    RaftLib --> Module
    PythonLib --> Module
    PyBindMod --> Module
```

**PyTorch Extension Build Dependencies**

### PyBind11 Module Definition

The extension uses `pybind11_add_module` to create a Python-importable shared library:

```cmake
file(GLOB PYTORCH_SOURCES "csrc/*.cu")
pybind11_add_module(_kernels MODULE ${PYTORCH_CPP_SOURCES} ${PYTORCH_SOURCES})
```

[quest/ops/CMakeLists.txt:37-38]()

### Include Directories

The extension requires headers from three locations:

```cmake
target_include_directories(_kernels PRIVATE 
    ${CMAKE_SOURCE_DIR}/../../kernels/include
    ${CMAKE_SOURCE_DIR}/../../kernels/3rdparty/flashinfer/include
    ${CMAKE_SOURCE_DIR}/../../kernels/3rdparty/pybind/include)
```

[quest/ops/CMakeLists.txt:41-43]()

The path resolution navigates up two directories from `quest/ops/` to reach the repository root, then descends into `kernels/`.

### Compile Definitions and Options

The extension enables tensor dimension checking and CUDA extensions:

```cmake
target_compile_definitions(_kernels PRIVATE -DBSK_TORCH_CHECK)
target_compile_options(_kernels PRIVATE 
    $<$<COMPILE_LANGUAGE:CUDA>:--expt-extended-lambda --expt-relaxed-constexpr>)
```

[quest/ops/CMakeLists.txt:40,44]()

The `BSK_TORCH_CHECK` definition enables runtime tensor shape validation in the binding code.

### Link Libraries

The extension links against five library groups:

```cmake
target_link_libraries(_kernels PRIVATE 
    ${TORCH_LIBRARIES}           # PyTorch core tensors, autograd
    raft::raft                   # RAPIDS GPU algorithms
    Python::Python               # CPython runtime
    pybind11::module             # PyBind11 infrastructure
    ${TORCH_PYTHON_LIBRARY})     # torch_python binding layer
```

[quest/ops/CMakeLists.txt:45]()

The `TORCH_PYTHON_LIBRARY` resolves linking issues between PyTorch and Python extensions, as documented in PyTorch issue #108041.

Sources: [quest/ops/CMakeLists.txt:1-45]()

## Python Package Configuration

The Python package configuration in [pyproject.toml:1-32]() defines the Quest package metadata and its 18 runtime dependencies.

### Build System Backend

```toml
[build-system]
requires = ["setuptools", "wheel"]
build-backend = "setuptools.build_meta"
```

[pyproject.toml:1-3]()

Quest uses setuptools as the build backend, which enables editable installation and automatic package discovery.

### Package Metadata

```toml
[project]
name = "quest"
version = "0.0.1"
```

[pyproject.toml:5-7]()

### Runtime Dependencies

Quest pins all 18 dependencies to specific versions for reproducibility:

| Category | Dependencies |
|----------|-------------|
| **Core ML** | `torch==2.5.0`, `torchaudio==2.5.0`, `torchvision==0.20.0`, `transformers==4.45.2`, `accelerate==1.0.1` |
| **Data Processing** | `datasets==3.0.1`, `sentencepiece==0.2.0`, `zstandard==0.23.0`, `pandas==2.2.3`, `numpy==2.1.2` |
| **Evaluation** | `rouge_score==0.1.2`, `fuzzywuzzy==0.18.0`, `jieba==0.42.1` |
| **Visualization** | `matplotlib==3.9.2`, `seaborn==0.13.2` |
| **Utilities** | `einops==0.8.0`, `fastchat==0.1.0`, `wandb==0.18.5` |

[pyproject.toml:9-28]()

**Notable Version Requirements:**

- **PyTorch 2.5.0**: Required for compatibility with Flash Attention 2.6.3
- **Transformers 4.45.2**: Provides Llama-3.1 and Mistral-v0.3 model support
- **Accelerate 1.0.1**: Enables distributed loading and device mapping

### Package Discovery

```toml
[tool.setuptools.packages.find]
where = ["."]
```

[pyproject.toml:30-31]()

Setuptools automatically discovers Python packages in the repository root, including the `quest/` and `evaluation/` directories.

Sources: [pyproject.toml:1-32]()

## Compiler and Platform Requirements

Quest's build system enforces specific compiler and platform requirements for compatibility with CUDA and modern C++ features.

### Compiler Versions

Both CMake configurations specify GCC 11:

```cmake
set(CMAKE_C_COMPILER "/usr/bin/gcc-11")
set(CMAKE_CXX_COMPILER "/usr/bin/g++-11")
```

[kernels/CMakeLists.txt:2-3](), [quest/ops/CMakeLists.txt:3-4]()

**Rationale**: GCC 11 provides C++17 standard library support required by RAPIDS-cmake and ensures compatibility with CUDA 12.x nvcc compiler driver.

### Language Standards

All components use C++17:

```cmake
set(CMAKE_C_STANDARD 17)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CUDA_STANDARD 17)
```

[kernels/CMakeLists.txt:4-6]()

C++17 enables structured bindings, fold expressions, and `if constexpr` used throughout the CUDA kernel implementations (e.g., [kernels/include/decode/decode_page.cuh:261-267]()).

### CUDA Architecture Selection

CUDA architectures default to native detection:

```cmake
if(NOT DEFINED CMAKE_CUDA_ARCHITECTURES)
    set(CMAKE_CUDA_ARCHITECTURES native)
endif()
```

[kernels/CMakeLists.txt:8-10]()

The `native` setting compiles for the GPU present in the build machine. For cross-compilation, users can override with `-DCMAKE_CUDA_ARCHITECTURES="80;86;89"` for Ampere/Ada architectures.

### CMake Version

Both configurations require CMake 3.26.4 or later:

```cmake
cmake_minimum_required(VERSION 3.26.4)
```

[kernels/CMakeLists.txt:1](), [quest/ops/CMakeLists.txt:1]()

This version provides CUDA language support improvements and better PyTorch integration.

Sources: [kernels/CMakeLists.txt:1-10](), [quest/ops/CMakeLists.txt:1-10]()

## Build Artifacts

The build system produces three categories of artifacts with distinct purposes:

### CUDA Kernel Executables

```mermaid
graph TB
    subgraph "Test Executables"
        TestBatch["test_batch_decode<br/>Batch decode correctness"]
        TestPage["test_page<br/>Page append operations"]
        TestMax["test_max_possible<br/>Max score computation"]
        TestPrefill["test_prefill<br/>Prefill phase operations"]
    end
    
    subgraph "Benchmark Executables"
        BenchSelect["bench_decode_select_k<br/>Select-k performance"]
        BenchBatch["bench_batch_decode<br/>Batch decode throughput"]
        BenchPage["bench_page<br/>Page operation latency"]
        BenchMax["bench_max_possible<br/>Max computation speed"]
        BenchPrefill["bench_prefill<br/>Prefill throughput"]
    end
    
    subgraph "Frameworks"
        GTest["GoogleTest<br/>Unit testing"]
        NVB["NVBench<br/>CUDA profiling"]
    end
    
    GTest --> TestBatch
    GTest --> TestPage
    GTest --> TestMax
    GTest --> TestPrefill
    
    NVB --> BenchSelect
    NVB --> BenchBatch
    NVB --> BenchPage
    NVB --> BenchMax
    NVB --> BenchPrefill
```

**Kernel Build Artifacts Structure**

Test executables use GoogleTest for assertions and produce pass/fail results. Benchmark executables use NVBench for GPU timing and output performance metrics in JSON format.

### Python Extension Module

The PyTorch extension build produces `_kernels.so` (or `_kernels.pyd` on Windows), a shared library that Python can import:

```python
from quest.ops import _kernels

# _kernels exposes CUDA operations as Python functions
_kernels.append_paged_kv_cache_decode(...)
_kernels.append_paged_kv_cache_prefill(...)
_kernels.qk_apply_rotary_inplace(...)
```

The module location after installation: `site-packages/quest/ops/_kernels.so`

### Python Package Structure

After installation, the Quest package provides:

```
site-packages/quest/
├── __init__.py              # Package initialization
├── modeling_llama.py        # Extended Llama models
├── modeling_mistral.py      # Extended Mistral models
├── attention.py             # Quest attention implementation
├── ops/
│   ├── __init__.py
│   ├── _kernels.so          # Compiled PyTorch extension
│   └── page_kv.py           # Paged KV cache wrapper
└── utils/
    └── kv_cache.py          # Cache management utilities
```

The `_kernels.so` module integrates with PyTorch autograd and CUDA streams for efficient tensor operations.

Sources: [kernels/CMakeLists.txt:30-100](), [quest/ops/CMakeLists.txt:37-45]()

## Build Process Integration

The complete build process requires three distinct phases executed in order:

### Phase 1: Submodule Initialization

```bash
git submodule update --init --recursive
```

Downloads all five external dependencies into `kernels/3rdparty/`.

### Phase 2: Kernel Compilation

```bash
cd kernels
mkdir build && cd build
cmake ..
make -j$(nproc)
```

Produces test and benchmark executables in `kernels/build/`.

### Phase 3: Extension and Package Installation

```bash
cd quest/ops
mkdir build && cd build
cmake ..
make -j$(nproc)

cd ../../..
pip install -e .
```

Compiles `_kernels.so` and installs the Quest package in editable mode.

**Build Dependency Flow:**

```mermaid
graph TB
    Submodules["Git Submodules<br/>flashinfer, raft, pybind11,<br/>googletest, nvbench"]
    
    KernelBuild["Kernel CMake Build<br/>kernels/CMakeLists.txt"]
    ExtBuild["Extension CMake Build<br/>quest/ops/CMakeLists.txt"]
    PyInstall["Python Package Install<br/>pip install -e ."]
    
    Submodules --> KernelBuild
    Submodules --> ExtBuild
    ExtBuild --> PyInstall
    
    KernelBuild -.->|optional| Testing["Run Tests<br/>./test_*"]
    KernelBuild -.->|optional| Benching["Run Benchmarks<br/>./bench_*"]
    
    PyInstall --> Usage["Python Usage<br/>import quest"]
```

**Build Phase Dependencies and Outputs**

The kernel build phase is optional for Python-only usage but recommended for development and testing. The extension build requires PyTorch and Python development headers to be available in the environment.

Sources: [kernels/CMakeLists.txt:1-100](), [quest/ops/CMakeLists.txt:1-45](), [pyproject.toml:1-32]()

---

# Page: Usage

# Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [scripts/bench_textgen.py](scripts/bench_textgen.py)
- [scripts/example_demo.py](scripts/example_demo.py)
- [scripts/example_textgen.py](scripts/example_textgen.py)
- [scripts/profile_textgen.py](scripts/profile_textgen.py)

</details>



This page provides practical guidance for using Quest in various scenarios, including basic text generation, interactive demos, and configuration management. It covers the initialization workflow, key parameters, and common usage patterns for Quest-enabled models.

For installation instructions, see [Installation](#1.1). For evaluation procedures, see [Evaluation](#5). For benchmarking and profiling tools, see [Benchmarking](#6).

## Overview

Quest extends Hugging Face Transformers models with query-aware KV cache management. The usage workflow consists of three main steps:

1. **Load a Quest-enabled model** using `quest.LlamaForCausalLM` or `quest.MistralForCausalLM`
2. **Initialize Quest** by calling `quest_init()` with configuration parameters
3. **Generate text** using standard Transformers APIs (`generate()` or manual forward passes)
4. **Clear cache** (optional) with `quest_clear()` between generation sessions

Quest maintains API compatibility with Hugging Face Transformers, allowing existing code to work with minimal modifications. The key difference is the addition of the `quest_init()` call to enable query-aware sparsity.

**Sources:** [README.md:119-127](), [scripts/example_textgen.py:1-41]()

## Basic Usage Pattern

### Model Loading and Initialization

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Quest as "quest.LlamaForCausalLM"
    participant Controller as "InferenceController"
    participant Attn as "QuestAttention"
    
    User->>Quest: "from_pretrained(model_path)"
    Quest-->>User: "model instance"
    User->>Quest: "quest_init(page_size, max_seq_len, token_budget)"
    Quest->>Controller: "create InferenceController"
    Controller->>Attn: "initialize paged KV cache"
    Attn-->>Controller: "cache structures ready"
    Controller-->>Quest: "initialization complete"
    Quest-->>User: "ready for inference"
    
    Note over User,Attn: "Model now uses query-aware sparsity"
```

**Diagram: Quest Model Initialization Flow**

The initialization process creates an `InferenceController` instance that manages the paged KV cache structures across all attention layers.

**Sources:** [scripts/example_textgen.py:21-26](), [scripts/bench_textgen.py:59-69]()

### Basic Text Generation Example

The simplest usage pattern loads a model, initializes Quest, and generates text:

```python
from transformers import AutoTokenizer
import torch
from quest import LlamaForCausalLM

# Load model and tokenizer
model_path = "/path/to/llama-model"
device = torch.device("cuda:0")
dtype = torch.float16

tokenizer = AutoTokenizer.from_pretrained(model_path)
model = LlamaForCausalLM.from_pretrained(
    model_path, 
    device_map=device, 
    torch_dtype=dtype
)

# Initialize Quest with desired parameters
model.quest_init(
    page_size=16,           # Tokens per KV cache page
    max_seq_len=8192,       # Maximum sequence length
    token_budget=1024,      # Active tokens to keep
    device=device,
    dtype=dtype
)

# Generate text using standard Transformers API
prompt = "Your long-context prompt here..."
inputs = tokenizer(prompt, return_tensors="pt").to(device)

generate_ids = model.generate(
    inputs.input_ids,
    max_length=2048,
    use_cache=True
)

output = tokenizer.batch_decode(
    generate_ids, 
    skip_special_tokens=True
)[0]
```

This pattern works for any Quest-enabled model. The `use_cache=True` argument enables KV cache reuse, which Quest manages transparently.

**Sources:** [scripts/example_textgen.py:1-41](), [README.md:119-127]()

## Quest Initialization Parameters

The `quest_init()` method configures Quest's behavior. Understanding these parameters is essential for optimizing the accuracy-efficiency trade-off.

| Parameter | Type | Description | Typical Values |
|-----------|------|-------------|----------------|
| `page_size` | `int` | Number of tokens per KV cache page | `16` (default) |
| `max_seq_len` | `int` | Maximum sequence length to support | `8192`, `32768`, `128000` |
| `token_budget` | `int` | Maximum active tokens to load per layer | `256`, `512`, `1024`, `2048`, `32768` |
| `device` | `torch.device` | Device for KV cache allocation | `torch.device("cuda:0")` |
| `dtype` | `torch.dtype` | Data type for KV cache tensors | `torch.float16`, `torch.bfloat16` |

**Sources:** [scripts/bench_textgen.py:63-69](), [scripts/profile_textgen.py:71-77]()

### Parameter Selection Guidelines

```mermaid
flowchart TD
    Start["Select Quest Parameters"]
    
    Start --> ContextLen["Determine max_seq_len"]
    ContextLen --> PageSize["Set page_size=16"]
    
    PageSize --> BudgetChoice{"Choose token_budget"}
    
    BudgetChoice -->|"Aggressive sparsity"| Budget256["token_budget=256-512<br/>Highest speedup<br/>May lose accuracy"]
    BudgetChoice -->|"Balanced"| Budget1K["token_budget=1024-2048<br/>Good speedup<br/>Minimal accuracy loss"]
    BudgetChoice -->|"Conservative"| Budget32K["token_budget=32768<br/>FlashInfer equivalent<br/>Full accuracy"]
    
    Budget256 --> Validate["Run validation task"]
    Budget1K --> Validate
    Budget32K --> Validate
    
    Validate --> AccCheck{"Acceptable<br/>accuracy?"}
    AccCheck -->|"No"| Increase["Increase token_budget"]
    AccCheck -->|"Yes"| Done["Deploy configuration"]
    
    Increase --> Validate
```

**Diagram: Token Budget Selection Strategy**

The `token_budget` parameter provides the primary accuracy-efficiency trade-off:

- **256-512 tokens**: Maximum speedup (up to 7×), suitable for tasks where approximate attention is acceptable
- **1024-2048 tokens**: Balanced configuration with 2-3× speedup and negligible accuracy loss on most tasks
- **32768 tokens**: Approaches full attention behavior, equivalent to FlashInfer baseline

The `page_size` of 16 is optimal for most scenarios based on GPU memory access patterns. The `max_seq_len` should be set to slightly exceed your longest expected input to account for generation overhead.

**Sources:** [README.md:58-68](), [scripts/bench_textgen.py:46-57]()

## Manual Forward Pass Usage

For more control over the generation process, you can perform manual forward passes rather than using `generate()`:

```python
# Prefill phase: process full input context
input_ids = tokenizer.encode(prompt, return_tensors="pt").to(device)
outputs = model(input_ids, use_cache=True)
past_key_values = outputs.past_key_values

# Decode phase: generate tokens autoregressively
output_tokens = input_ids[0].tolist()
for _ in range(max_new_tokens):
    # Single token input during decode
    next_input = torch.tensor([[output_tokens[-1]]], device=device)
    
    outputs = model(
        next_input, 
        use_cache=True, 
        past_key_values=past_key_values
    )
    
    # Update past_key_values for next iteration
    past_key_values = outputs.past_key_values
    
    # Sample next token
    logits = outputs.logits[:, -1, :]
    next_token = torch.argmax(logits, dim=-1).item()
    
    output_tokens.append(next_token)
    
    if next_token == tokenizer.eos_token_id:
        break
```

This pattern gives you full control over sampling strategies and stopping criteria. Quest automatically handles the prefill vs. decode phases based on input dimensions.

**Sources:** [scripts/example_demo.py:143-174]()

## Cache Management

### Clearing Cache Between Sessions

When processing multiple independent prompts, call `quest_clear()` to reset the KV cache:

```python
# First generation session
outputs1 = model.generate(inputs1, max_length=1024)
model.quest_clear()  # Clear cache

# Second generation session (independent)
outputs2 = model.generate(inputs2, max_length=1024)
model.quest_clear()
```

This ensures each generation starts with an empty cache. Failing to clear between sessions will cause the model to incorrectly treat new prompts as continuations.

**Sources:** [scripts/bench_textgen.py:97](), [scripts/example_demo.py:109]()

### Memory Considerations

Quest allocates KV cache memory during `quest_init()` based on `max_seq_len`:

```
Memory per layer ≈ 2 × num_kv_heads × head_dim × max_seq_len × sizeof(dtype)
```

For Llama-2-7B with `max_seq_len=32768` and `dtype=float16`:
```
Memory per layer = 2 × 32 × 128 × 32768 × 2 bytes = 512 MB
Memory for 32 layers = 16 GB
```

Adjust `max_seq_len` based on available GPU memory and expected input lengths.

**Sources:** [scripts/bench_textgen.py:53-69]()

## Comparing Quest with Baselines

```mermaid
flowchart LR
    subgraph "Quest Configurations"
        Q256["Quest<br/>token_budget=256"]
        Q1K["Quest<br/>token_budget=1024"]
        Q32K["Quest<br/>token_budget=32768"]
    end
    
    subgraph "Baselines"
        HF["HuggingFace<br/>Transformers<br/>(full cache)"]
        FI["FlashInfer<br/>equivalent"]
    end
    
    Q256 -.->|"7× faster"| HF
    Q1K -.->|"2-3× faster"| HF
    Q32K -.->|"≈ equivalent"| FI
    
    Q256 -.->|"high sparsity"| Speed["Speed Priority"]
    Q1K -.->|"balanced"| Balance["Accuracy-Speed Balance"]
    Q32K -.->|"full accuracy"| Accuracy["Accuracy Priority"]
```

**Diagram: Quest Configuration Spectrum**

Quest with `token_budget=32768` behaves similarly to FlashInfer, loading nearly all KV cache pages. This configuration provides a fair baseline for comparing Quest's query-aware selection against uniform dense attention.

**Sources:** [README.md:126-127](), [scripts/example_demo.py:252-294]()

## Usage in Different Scenarios

### Short-Context Generation (< 4K tokens)

For short contexts, Quest provides minimal benefit. Use standard Transformers or set a high token budget:

```python
model.quest_init(
    page_size=16,
    max_seq_len=4096,
    token_budget=4096,  # Load all tokens
    device=device
)
```

### Medium-Context Generation (4K-32K tokens)

This is Quest's sweet spot. Use balanced token budgets:

```python
model.quest_init(
    page_size=16,
    max_seq_len=32768,
    token_budget=1024,  # Good accuracy-speed trade-off
    device=device
)
```

### Long-Context Generation (> 32K tokens)

For very long contexts, aggressive sparsity becomes more beneficial:

```python
model.quest_init(
    page_size=16,
    max_seq_len=128000,
    token_budget=2048,  # Maintain selectivity at scale
    device=device
)
```

**Sources:** [README.md:58-68](), [scripts/bench_textgen.py:42-57]()

## Integration with Existing Code

Quest maintains backward compatibility with Hugging Face Transformers. To migrate existing code:

### Minimal Changes Required

```python
# Before (standard Transformers)
from transformers import LlamaForCausalLM
model = LlamaForCausalLM.from_pretrained(model_path, device_map=device)
outputs = model.generate(inputs, max_length=2048)

# After (Quest)
from quest import LlamaForCausalLM  # Change import
model = LlamaForCausalLM.from_pretrained(model_path, device_map=device)
model.quest_init(page_size=16, max_seq_len=8192, token_budget=1024)  # Add init
outputs = model.generate(inputs, max_length=2048)  # Same API
```

The `generate()` method and other Transformers APIs work identically. Quest operates transparently within the attention mechanism.

**Sources:** [scripts/example_textgen.py:21-30](), [README.md:119-127]()

## Advanced Usage Patterns

### Dynamic Token Budget Adjustment

While not directly supported, you can simulate dynamic budgets by recreating the controller:

```python
# Generate with low budget
model.quest_init(page_size=16, max_seq_len=8192, token_budget=256)
output1 = model.generate(inputs, max_length=1024)

# Generate with high budget
model.quest_init(page_size=16, max_seq_len=8192, token_budget=2048)
output2 = model.generate(inputs, max_length=1024)
```

Note that this reinitializes the cache, so it's only useful for independent generation sessions.

### Batch Processing

Quest currently supports batch size 1. For processing multiple prompts:

```python
prompts = ["Prompt 1", "Prompt 2", "Prompt 3"]
outputs = []

for prompt in prompts:
    inputs = tokenizer(prompt, return_tensors="pt").to(device)
    output = model.generate(inputs.input_ids, max_length=1024)
    outputs.append(output)
    model.quest_clear()  # Clear between prompts
```

**Sources:** [scripts/example_demo.py:300-312](), [scripts/bench_textgen.py:75-97]()

## Common Issues and Solutions

### Issue: CUDA Out of Memory

**Problem:** `torch.cuda.OutOfMemoryError` during `quest_init()`

**Solution:** Reduce `max_seq_len` or use a smaller model:
```python
model.quest_init(
    page_size=16,
    max_seq_len=16384,  # Reduce from 32768
    token_budget=1024,
    device=device
)
```

### Issue: Unexpected Output Quality

**Problem:** Generated text is incoherent or off-topic

**Solution:** Increase `token_budget` to capture more context:
```python
model.quest_init(
    page_size=16,
    max_seq_len=32768,
    token_budget=2048,  # Increase from 256
    device=device
)
```

### Issue: Incorrect Results After Multiple Generations

**Problem:** Second generation continues from first prompt

**Solution:** Always call `quest_clear()` between independent generations:
```python
output1 = model.generate(inputs1, max_length=1024)
model.quest_clear()  # Critical!
output2 = model.generate(inputs2, max_length=1024)
```

**Sources:** [scripts/bench_textgen.py:75-97]()

## Performance Monitoring

### Measuring Generation Speed

Track prefill and decode latencies separately:

```python
import time
import numpy as np

prefill_times = []
decode_times = []

# Prefill timing
t_start = time.perf_counter()
outputs = model(input_ids, use_cache=True)
torch.cuda.synchronize()  # Wait for GPU
t_end = time.perf_counter()
prefill_times.append(t_end - t_start)

# Decode timing (per token)
past_key_values = outputs.past_key_values
for _ in range(num_decode_tokens):
    t_start = time.perf_counter()
    outputs = model(next_input, use_cache=True, past_key_values=past_key_values)
    torch.cuda.synchronize()
    t_end = time.perf_counter()
    decode_times.append(t_end - t_start)

print(f"Avg prefill latency: {np.mean(prefill_times):.4f}s")
print(f"Avg decode latency: {np.mean(decode_times):.4f}s")
```

Always include `torch.cuda.synchronize()` to ensure accurate timing of asynchronous GPU operations.

**Sources:** [scripts/bench_textgen.py:75-103](), [scripts/example_demo.py:154-179]()

### Profiling with PyTorch Profiler

For detailed performance analysis, use `torch.profiler`:

```python
from torch.profiler import profile, ProfilerActivity

with profile(
    activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA],
    record_shapes=True,
    use_cuda=True
) as prof:
    outputs = model.generate(inputs, max_length=1024)

# Export trace for visualization
prof.export_chrome_trace("quest_profile.json")
```

View the trace in `chrome://tracing` to identify bottlenecks.

**Sources:** [scripts/profile_textgen.py:96-108]()

## Next Steps

- For interactive comparison demos, see [Interactive Demo](#4.2)
- For model and dataset configuration files, see [Model Configuration](#4.3)
- For comprehensive accuracy evaluation, see [LongBench Evaluation](#5.1)
- For kernel-level and end-to-end benchmarking, see [Benchmarking](#6)

**Sources:** [README.md:1-156](), [scripts/example_textgen.py:1-41](), [scripts/bench_textgen.py:1-108](), [scripts/example_demo.py:1-333](), [scripts/profile_textgen.py:1-120]()

---

# Page: Text Generation

# Text Generation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [scripts/bench_textgen.py](scripts/bench_textgen.py)
- [scripts/example_demo.py](scripts/example_demo.py)
- [scripts/example_textgen.py](scripts/example_textgen.py)
- [scripts/profile_textgen.py](scripts/profile_textgen.py)

</details>



This page provides detailed instructions and examples for using Quest to generate text with large language models. It focuses on practical implementation and benchmarking of text generation tasks using Query-Aware Sparsity for efficient long-context inference. For information about the underlying Quest architecture, see [Core Architecture](#2), and for implementation details, see [Implementation Details](#3).

## Basic Text Generation

The simplest way to use Quest for text generation is through the `example_textgen.py` script. This script demonstrates how to initialize Quest with a LLaMA model and efficiently generate text with sparse attention.

```mermaid
flowchart TD
    A["AutoTokenizer.from_pretrained()"] --> B["LlamaForCausalLM.from_pretrained()"]
    B --> C["model.quest_init()"]
    C --> D["tokenizer(prompt)"]
    D --> E["model.generate()"]
    E --> F["tokenizer.batch_decode()"]
```

The example script follows these key steps:

1. **Load the model with Quest integration**:
   ```python
   from quest import LlamaForCausalLM
   model = LlamaForCausalLM.from_pretrained(MODEL_PATH, device_map=DEVICE, torch_dtype=DTYPE)
   ```

2. **Initialize Quest controller with parameters**:
   ```python
   model.quest_init(page_size=16, max_seq_len=8192, token_budget=args.token_budget)
   ```
   
   Key parameters:
   - `page_size`: Size of KV cache pages (16 is the default)
   - `max_seq_len`: Maximum sequence length the model can handle
   - `token_budget`: Number of tokens (KV cache entries) to load during attention

3. **Generate text using the standard HuggingFace interface**:
   ```python
   generate_ids = model.generate(inputs.input_ids, max_length=2048, use_cache=True)
   ```

To run the example:
```bash
python scripts/example_textgen.py --method quest --token_budget 1024
```

You can also compare with the standard HuggingFace implementation:
```bash
python scripts/example_textgen.py --method hg
```

Sources: [scripts/example_textgen.py]()

## Interactive Demo

For an interactive experience that demonstrates Quest's performance advantages, use the `example_demo.py` script. This provides a text-based user interface that compares Quest with other inference methods in real-time.

```mermaid
flowchart TD
    GenCtxClass["GenCtx class"] --> Initialize["Initialize models"]
    Initialize --> QuestConfig["Configure Quest settings"]
    QuestConfig --> RunInference["Run parallel inference"]
    RunInference --> DisplayResults["Display results and timing"]
    
    subgraph "GenCtx Inference Loop"
        InitializeContext["Initialize context"] --> LoadPrompt["Load prompt tokens"]
        LoadPrompt --> ProcessTokens["Process tokens one by one"]
        ProcessTokens --> MeasureLatency["Measure token generation latency"]
        MeasureLatency --> OutputResults["Output results with timing"]
    end
```

### Key Components

The demo is built around the `GenCtx` class which handles text generation for a specific inference method:

```python
class GenCtx():
    def __init__(self, prompt, ctx_id, model_path, func_from_pretrained, ...):
        # Initialize model and tokenizer
        if self.ctx_id == "Quest":
            # Setup Quest with sparse attention
            self.model.quest_init(page_size=16, max_seq_len=32768, token_budget=2048)
        elif self.ctx_id == "FlashInfer":
            # Setup Quest with full cache (no sparsity)
            self.model.quest_init(page_size=16, max_seq_len=32768, token_budget=32768)
```

The demo supports comparing three configurations:
1. **Quest**: Uses query-aware sparsity with a token budget of 2048
2. **FlashInfer**: Uses the same backend but with full KV cache (no sparsity)
3. **HuggingFace**: Standard HuggingFace implementation

The interactive demo displays token generation speed in real-time and reports average per-token latency at the end, allowing for easy performance comparison.

To run the demo:
```bash
python scripts/example_demo.py
```

Sources: [scripts/example_demo.py]()

## Benchmarking Text Generation

Quest provides benchmarking scripts to measure performance quantitatively. These are useful for comparing different configurations and optimizing parameters for your specific use case.

```mermaid
flowchart TD
    BenchmarkFunction["benchmark_quest()"] --> ParseArgs["Parse arguments"]
    ParseArgs --> LoadModel["Load model"]
    LoadModel --> InitQuest["Initialize Quest"]
    InitQuest --> RunPrefill["Run prefill stage"]
    RunPrefill --> MeasurePrefill["Measure prefill latency"]
    MeasurePrefill --> RunDecoding["Run token-by-token decoding"]
    RunDecoding --> MeasureDecode["Measure decode latency"]
    MeasureDecode --> ReportResults["Report results"]
```

### Basic Benchmarking

The `bench_textgen.py` script measures the performance of Quest for both the prefill stage (processing the initial context) and the decode stage (generating new tokens):

```bash
python scripts/bench_textgen.py --context_len 2048 --decode_len 256 --page_size 16 --token_budget 256
```

Parameters:
- `context_len`: Length of the input context for the prefill stage
- `decode_len`: Number of tokens to generate in the decode stage
- `page_size`: Size of KV cache pages (tokens per page)
- `token_budget`: Number of tokens to load during attention (controls sparsity)

The script outputs average latency measurements:
```
page_size,token_budget,context_len,decode_len,avg_prefill_latency,avg_decode_latency
16,256,2048,256,0.123,0.045
```

### Detailed Profiling

For more detailed performance analysis, use the `profile_textgen.py` script:

```bash
python scripts/profile_textgen.py --context_len 2048 --decode_len 256 --page_size 16 --token_budget 256
```

This script uses PyTorch's profiler to generate a detailed trace of the text generation process, with timing information for each operation. The trace file is saved to:
```
./result/{token_budget}-{page_size}-{context_len}-{decode_len}.json
```

You can open this file in Chrome's trace viewer (chrome://tracing) to visualize the performance breakdown.

Sources: [scripts/bench_textgen.py](), [scripts/profile_textgen.py]()

## Configuration Parameters and Performance Optimization

Quest's performance is controlled by several key parameters that affect the trade-off between speed and accuracy.

```mermaid
flowchart TD
    QuestParameters["Quest Parameters"] --> TokenBudget["token_budget"]
    QuestParameters --> PageSize["page_size"]
    QuestParameters --> MaxSeqLen["max_seq_len"]
    
    TokenBudget --> SpeedAccuracyTradeoff["Controls speed/accuracy trade-off"]
    PageSize --> CacheGranularity["Controls KV cache page granularity"]
    MaxSeqLen --> ContextCapacity["Sets maximum context window"]
    
    SpeedAccuracyTradeoff --> SmallerBudget["Smaller budget: Faster inference"]
    SpeedAccuracyTradeoff --> LargerBudget["Larger budget: Better accuracy"]
    
    CacheGranularity --> DefaultPage["Default (16): Good general performance"]
    CacheGranularity --> SmallPage["Smaller pages: More fine-grained selection"]
```

### Parameter Guidelines

The most important parameter to tune is the `token_budget`:

| Token Budget | Speed | Accuracy | Use Case |
|--------------|-------|----------|----------|
| 256-512      | Fastest | Lower | When speed is critical and some quality loss is acceptable |
| 1024         | Fast    | Good  | Balanced performance for most applications |
| 2048+        | Slower  | Best  | When maximum quality is required |
| Context Length | Slowest | Highest | Effectively disables sparsity (equivalent to standard attention) |

### Sequence Length Considerations

Quest's performance advantage increases with context length:

| Context Length | Quest Advantage | Recommendation |
|----------------|----------------|----------------|
| < 2K tokens    | Minimal        | Standard models may be sufficient |
| 2K-8K tokens   | Moderate       | Quest with 512-1024 token budget |
| 8K-32K tokens  | Substantial    | Quest with 1024-2048 token budget |
| > 32K tokens   | Significant    | Quest with 2048+ token budget |

By tuning these parameters based on your specific requirements, you can optimize the balance between generation speed and output quality.

Sources: [README.md](), [scripts/example_textgen.py](), [scripts/bench_textgen.py]()

## Example Workflow Comparison

This diagram illustrates the difference in workflow between standard text generation and Quest:

```mermaid
flowchart TD
    subgraph "Standard Text Generation"
        StandardInput["Input prompt"] --> StandardTokenize["Tokenize"]
        StandardTokenize --> StandardPrefill["Full attention (prefill)"]
        StandardPrefill --> StandardDecode["Full attention (decode)"]
        StandardDecode --> StandardOutput["Output text"]
    end
    
    subgraph "Quest Text Generation"
        QuestInput["Input prompt"] --> QuestTokenize["Tokenize"]
        QuestTokenize --> QuestPrefill["Sparse attention (prefill)"]
        QuestPrefill --> QuestDecode["Sparse attention (decode)"]
        QuestDecode --> QuestOutput["Output text"]
        
        QuestKVCache["Paged KV Cache"] --> QuestPrefill
        QuestKVCache --> QuestDecode
        QuestQueryAware["Query-aware page selection"] --> QuestKVCache
    end
```

The key difference is that Quest uses query-aware sparsity to dynamically load only the most relevant KV cache pages during attention, reducing memory bandwidth requirements and improving inference speed, especially for long contexts.

Sources: [README.md]()

---

# Page: Interactive Demo

# Interactive Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/figures/demo.gif](assets/figures/demo.gif)
- [scripts/bench_textgen.py](scripts/bench_textgen.py)
- [scripts/example_demo.py](scripts/example_demo.py)
- [scripts/example_textgen.py](scripts/example_textgen.py)
- [scripts/profile_textgen.py](scripts/profile_textgen.py)

</details>



The interactive demo provides a terminal-based user interface (TUI) for visually comparing Quest's inference performance against standard HuggingFace Transformers and FlashInfer baselines. The demo displays side-by-side token generation with real-time latency measurements, demonstrating Quest's efficiency advantages for long-context inference scenarios.

For text generation usage without the TUI, see [Text Generation](#4.1). For performance benchmarking with detailed metrics, see [End-to-End Benchmarks](#6.2).

---

## Overview

The demo system is implemented in [scripts/example_demo.py:1-333]() and uses the `textual` library to create a rich terminal interface. It supports concurrent execution of multiple inference backends (Quest, HuggingFace, FlashInfer) on different GPUs, streaming generated tokens to separate display panels while tracking per-token latency statistics.

**Key Features:**
- Side-by-side comparison of inference methods
- Real-time token streaming display
- Per-token latency measurement (decode phase only)
- Configurable generation parameters (temperature, top_p, top_k, repetition penalty)
- Support for long-context prompts loaded from files
- Thread-based concurrent execution

Sources: [scripts/example_demo.py:1-333]()

---

## System Architecture

### Component Structure

```mermaid
graph TB
    subgraph "Main Application"
        Main["main()<br/>orchestrator"]
        App["MultiLoraTui<br/>Textual App"]
    end
    
    subgraph "Generation Contexts"
        QuestCtx["GenCtx<br/>ctx_id='Quest'"]
        HgCtx["GenCtx<br/>ctx_id='HuggingFace'"]
        FlashCtx["GenCtx<br/>ctx_id='FlashInfer'"]
    end
    
    subgraph "UI Components"
        TailLog1["TailLog<br/>widget for Quest"]
        TailLog2["TailLog<br/>widget for HuggingFace"]
        Header["Header<br/>title bar"]
        Footer["Footer<br/>keybindings"]
    end
    
    subgraph "Configuration"
        QuestSpec["QuestSpec<br/>InferSpec"]
        HgSpec["HgSpec<br/>InferSpec"]
        FlashSpec["FlashSpec<br/>InferSpec"]
        PromptFile["PromptPath<br/>./sample.prompt"]
    end
    
    subgraph "Models and Processing"
        QuestModel["quest.LlamaForCausalLM<br/>token_budget=2048"]
        HgModel["transformers.LlamaForCausalLM<br/>standard cache"]
        FlashModel["quest.LlamaForCausalLM<br/>token_budget=32768"]
        LogitsProc["LogitsProcessorList<br/>temperature, top_p, top_k"]
    end
    
    Main --> QuestSpec
    Main --> HgSpec
    Main --> FlashSpec
    Main --> PromptFile
    
    QuestSpec --> QuestCtx
    HgSpec --> HgCtx
    FlashSpec --> FlashCtx
    
    QuestCtx --> QuestModel
    HgCtx --> HgModel
    FlashCtx --> FlashModel
    
    QuestCtx --> LogitsProc
    HgCtx --> LogitsProc
    FlashCtx --> LogitsProc
    
    QuestCtx --> TailLog1
    HgCtx --> TailLog2
    
    App --> TailLog1
    App --> TailLog2
    App --> Header
    App --> Footer
    
    Main -.->|"ThreadPoolExecutor"| QuestCtx
    Main -.->|"ThreadPoolExecutor"| HgCtx
```

**Component Responsibilities:**

| Component | Class/Function | Responsibility |
|-----------|---------------|----------------|
| Main Orchestrator | `main()` | Creates GenCtx instances, manages ThreadPoolExecutor, coordinates execution |
| TUI Application | `MultiLoraTui` | Manages Textual app layout, handles AppendBox messages, displays output |
| Generation Context | `GenCtx` | Encapsulates model, tokenizer, generation logic, and latency tracking for one backend |
| Display Widget | `TailLog` | Custom Label widget with text wrapping and scrolling for token streaming |
| Configuration | `InferSpec` | Dataclass holding model path, device, generation parameters, and backend identifier |
| Logits Processing | `LogitsProcessorList` | HuggingFace processors for temperature, repetition penalty, top-p, top-k sampling |

Sources: [scripts/example_demo.py:1-333]()

---

## Generation Context (GenCtx)

The `GenCtx` class [scripts/example_demo.py:25-180]() manages the complete generation lifecycle for a single inference backend.

### Initialization

```mermaid
sequenceDiagram
    participant Main
    participant GenCtx
    participant Tokenizer as "AutoTokenizer"
    participant Model as "LlamaForCausalLM"
    participant LogitsProc as "LogitsProcessorList"
    
    Main->>GenCtx: __init__(prompt, ctx_id, model_path, ...)
    GenCtx->>Tokenizer: from_pretrained(model_path)
    GenCtx->>Model: func_from_pretrained(model_path)
    
    alt ctx_id == "Quest"
        GenCtx->>Model: quest_init(page_size=16,<br/>token_budget=2048,<br/>max_seq_len=32768)
    else ctx_id == "FlashInfer"
        GenCtx->>Model: quest_init(page_size=16,<br/>token_budget=32768,<br/>max_seq_len=32768)
    end
    
    GenCtx->>LogitsProc: Configure processors<br/>(temperature, top_p, top_k)
    GenCtx->>Tokenizer: encode(prompt)
    GenCtx-->>Main: GenCtx instance ready
```

**Constructor Parameters:**
- `prompt`: Input text string
- `ctx_id`: Display identifier ("Quest", "HuggingFace", "FlashInfer")
- `model_path`: Path to pretrained model
- `func_from_pretrained`: Factory function (quest.LlamaForCausalLM or transformers.LlamaForCausalLM)
- `device`: Target CUDA device
- `temperature`, `repetition_penalty`, `top_p`, `top_k`: Sampling parameters
- `maxlen`: Maximum sequence length
- `stop_token_id`: EOS token ID

**Quest-specific Initialization** [scripts/example_demo.py:71-76]():
```python
if self.ctx_id == "Quest":
    self.model.quest_init(page_size=16, max_seq_len=32768, 
                          token_budget=2048, device=self.device)
elif self.ctx_id == "FlashInfer":
    self.model.quest_init(page_size=16, max_seq_len=32768, 
                          token_budget=32768, device=self.device)
```

The FlashInfer configuration uses `token_budget=32768` to approximate the full KV cache behavior of FlashInfer, effectively disabling Quest's sparsity mechanism.

Sources: [scripts/example_demo.py:25-80]()

---

### Generation Loop

The `run()` method [scripts/example_demo.py:136-179]() implements the autoregressive generation loop with latency tracking.

```mermaid
flowchart TD
    Start["run(append_box)"] --> SetDevice["torch.cuda.set_device(device)"]
    SetDevice --> DisplayPrompt["append_box: Prompt length message"]
    DisplayPrompt --> InitKV["past_key_values = None<br/>latency_bucket = []"]
    
    InitKV --> CheckStop{"stop_signal or<br/>is_stop()?"}
    CheckStop -->|Yes| ReportLatency["Calculate avg_latency<br/>Display statistics"]
    CheckStop -->|No| CheckPrefill{"is_prefill()?"}
    
    CheckPrefill -->|Yes| PrefillInput["input_ids = tensor(output_ids)"]
    CheckPrefill -->|No| DecodeStart["t1 = perf_counter()"]
    
    DecodeStart --> DecodeInput["input_ids = tensor(output_ids[-1:])"]
    PrefillInput --> Forward
    DecodeInput --> Forward
    
    Forward["modelOutput = model(input_ids,<br/>use_cache=True,<br/>past_key_values)"]
    
    Forward --> CheckPrefillSync{"is_prefill()?"}
    CheckPrefillSync -->|No| Sync["torch.cuda.synchronize()<br/>t2 = perf_counter()<br/>latency_bucket.append(t2-t1)"]
    CheckPrefillSync -->|Yes| ExtractLogits
    Sync --> ExtractLogits
    
    ExtractLogits["logits = modelOutput.logits<br/>past_key_values = modelOutput.past_key_values"]
    ExtractLogits --> Sample["next_token_id = get_next_token_id(logits)"]
    Sample --> Append["append_token(next_token_id)"]
    Append --> Decode["decoded_text = decode_tokens()"]
    Decode --> Display["append_box(ctx_id, decoded_text)"]
    Display --> CheckStop
    
    ReportLatency --> End["Return"]
    
    style Forward fill:#f9f
    style Sync fill:#bbf
    style Sample fill:#faa
```

**Latency Measurement:**
- Timing starts before `input_ids` tensor creation [scripts/example_demo.py:154]()
- Includes tensor allocation, model forward pass, and CUDA kernel execution
- Explicit `torch.cuda.synchronize()` ensures accurate timing [scripts/example_demo.py:164]()
- Only decode phase tokens are measured (prefill excluded) [scripts/example_demo.py:163-166]()
- Statistics reported after generation completes [scripts/example_demo.py:176-179]()

Sources: [scripts/example_demo.py:136-179]()

---

### Token Decoding Strategy

The `decode_tokens()` method [scripts/example_demo.py:115-130]() implements incremental text decoding adapted from HuggingFace text-generation-inference.

**Decoding State Variables:**
| Variable | Purpose |
|----------|---------|
| `prefix_offset` | Start index of previously decoded text |
| `read_offset` | End index of previously decoded text |
| `output_ids` | Complete list of generated token IDs |

**Algorithm:**
1. Decode tokens from `prefix_offset` to `read_offset` (previous state)
2. Decode tokens from `prefix_offset` to end (current state)
3. If new text is longer and doesn't end with replacement character `\uFFFD`:
   - Extract the delta between previous and current text
   - Update offsets to mark this text as processed
   - Return the delta for display
4. Otherwise return empty string (incomplete token or no change)

This approach handles multi-byte UTF-8 characters correctly by only emitting text when tokenizer produces valid, complete strings.

Sources: [scripts/example_demo.py:115-130]()

---

## Configuration System

### InferSpec Dataclass

The `InferSpec` [scripts/example_demo.py:237-248]() dataclass defines the configuration for each inference backend:

```python
@dataclasses.dataclass
class InferSpec:
    model_path: str
    device: str
    func_from_pretrained: Callable
    temperature: float
    repetition_penalty: float
    top_p: float
    top_k: int
    maxlen: int
    stop_token_id: int
    ctx_id: str
```

### Predefined Specifications

The demo defines three specifications [scripts/example_demo.py:250-294]():

| Specification | Backend | Token Budget | Device | Purpose |
|--------------|---------|--------------|--------|---------|
| `QuestSpec` | `quest.LlamaForCausalLM` | 2048 | cuda:0 | Quest with sparsity |
| `HgSpec` | `transformers.LlamaForCausalLM` | N/A | cuda:1 | Standard HuggingFace baseline |
| `FlashSpec` | `quest.LlamaForCausalLM` | 32768 | cuda:1 | FlashInfer approximation (full cache) |

**Default Generation Parameters:**
- `temperature`: 1.0 (standard sampling)
- `repetition_penalty`: 1.1 (mild repetition suppression)
- `top_p`: 0.9 (nucleus sampling)
- `top_k`: -1 (disabled)
- `maxlen`: 32768 (maximum sequence length)
- `stop_token_id`: 2 (EOS token for Llama)

**Model Configuration:**
The default model is LongChat-7B-v1.5-32k [scripts/example_demo.py:253]():
```python
model_path="/mnt/storage/models/longchat-7b-v1.5-32k"
```

Users should modify this path to point to their local model directory.

Sources: [scripts/example_demo.py:237-294]()

---

## User Interface Components

### TailLog Widget

The `TailLog` class [scripts/example_demo.py:181-195]() extends Textual's `Label` to provide a scrolling text display with automatic line wrapping.

**Implementation Details:**
- Maintains `_lines` list of wrapped text lines
- Tracks `_last_line_text` for incomplete line buffering
- `write()` method appends text and triggers wrapping using `Text.wrap()`
- Automatically limits display to widget height (`size.height`)
- Preserves last incomplete line for streaming output

**Text Wrapping Pipeline:**
1. Append new text to `_last_line_text`
2. Wrap accumulated text using console width and widget width
3. Extract all lines, keeping only most recent `size.height` lines
4. Separate last line for continued streaming
5. Update display via `self.update()`

Sources: [scripts/example_demo.py:181-195]()

### MultiLoraTui Application

The `MultiLoraTui` app [scripts/example_demo.py:197-235]() manages the overall TUI layout and message passing.

**Layout Structure:**
```
┌─────────────────────────────────────────────┐
│  Quest Long-context Inference Demo  [Header]│
├─────────────────────────────────────────────┤
│ ┌─────────Quest──────┐ ┌──HuggingFace────┐ │
│ │                     │ │                  │ │
│ │  Generated tokens   │ │ Generated tokens │ │
│ │  streaming here...  │ │ streaming here...│ │
│ │                     │ │                  │ │
│ └─────────────────────┘ └──────────────────┘ │
├─────────────────────────────────────────────┤
│ q Quit                              [Footer] │
└─────────────────────────────────────────────┘
```

**Message-Based Updates:**
The `AppendBox` message [scripts/example_demo.py:215-219]() enables thread-safe UI updates:
- `box_id`: Identifies the target TailLog widget
- `text`: Content to append
- Handler `on_multi_lora_tui_append_box()` routes messages to correct widget [scripts/example_demo.py:234-235]()

**CSS Styling** [scripts/example_demo.py:198-206]():
```css
.box {
    border: solid yellow;
    width: 1fr;
    height: 1fr;
    overflow-x: hidden;
    overflow-y: auto;
    scrollbar-size: 1 1;
}
```

Sources: [scripts/example_demo.py:197-235]()

---

## Execution Flow

### Threading Architecture

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Executor as "ThreadPoolExecutor"
    participant Thread1 as "Thread: Quest"
    participant Thread2 as "Thread: HuggingFace"
    participant Model1 as "quest.LlamaForCausalLM"
    participant Model2 as "transformers.LlamaForCausalLM"
    participant UI as "append_box callback"
    
    Main->>Main: Load prompt from PromptPath
    Main->>Main: Create GenCtx instances
    Main->>Executor: Create with max_workers=2
    
    Main->>Executor: submit(ctx1.run, append_box)
    Main->>Executor: submit(ctx2.run, append_box)
    
    par Concurrent Execution
        Executor->>Thread1: Start Quest generation
        Thread1->>Thread1: set_device(cuda:0)
        Thread1->>Model1: Prefill forward pass
        loop Decode Loop
            Thread1->>Model1: Forward pass (1 token)
            Thread1->>UI: append_box("Quest", text)
        end
        Thread1->>UI: append_box("Quest", latency stats)
    and
        Executor->>Thread2: Start HuggingFace generation
        Thread2->>Thread2: set_device(cuda:1)
        Thread2->>Model2: Prefill forward pass
        loop Decode Loop
            Thread2->>Model2: Forward pass (1 token)
            Thread2->>UI: append_box("HuggingFace", text)
        end
        Thread2->>UI: append_box("HuggingFace", latency stats)
    end
    
    Executor-->>Main: futures complete
    Main->>Main: Check for exceptions
```

**Threading Considerations:**

1. **Device Context Setting** [scripts/example_demo.py:140]():
   - Each thread calls `torch.cuda.set_device()` after divergence
   - Prevents `CUBLAS_STATUS_NOT_INITIALIZED` errors
   - Required for proper multi-GPU operation

2. **Concurrent Execution** [scripts/example_demo.py:304-311]():
   - `ThreadPoolExecutor` with `max_workers=2` supports dual-model comparison
   - Independent CUDA streams on separate devices
   - Exception handling per future

3. **Synchronization**:
   - No explicit synchronization between threads needed
   - Models operate on independent devices and memory
   - UI updates through thread-safe callback mechanism

Sources: [scripts/example_demo.py:136-142](), [scripts/example_demo.py:300-311]()

---

## Running the Demo

### Prerequisites

1. **Model Availability**: Download and place the model at the configured path
2. **Prompt File**: Create a long-context prompt file at `./sample.prompt` [scripts/example_demo.py:298]()
3. **GPU Resources**: Requires 2 GPUs for side-by-side comparison (or modify to use single GPU)

### Basic Execution

```bash
# Modify model paths in example_demo.py first
# Set PromptPath to your long-context input file
python scripts/example_demo.py
```

### Configuration Customization

**Selecting Active Backends** [scripts/example_demo.py:291-294]():
```python
DemoSpec = [
    QuestSpec,      # Uncomment to enable
    # FlashSpec,    # Uncomment to compare with FlashInfer
    # HgSpec,       # Uncomment to compare with HuggingFace
]
```

**Modifying Token Budget**:
Edit the `token_budget` parameter in the specification [scripts/example_demo.py:73]():
```python
self.model.quest_init(page_size=16, max_seq_len=32768, 
                      token_budget=2048,  # Adjust this value
                      device=self.device)
```

**Changing Model**:
Update the `model_path` in each specification [scripts/example_demo.py:253]():
```python
QuestSpec = InferSpec(
    model_path="/path/to/your/model",  # Update this
    device="cuda:0",
    ...
)
```

### Expected Output

The demo displays:
1. Initial prompt length information
2. Real-time streaming of generated tokens in separate panels
3. Final statistics showing average latency per decoded token

Example output format:
```
........Prompt length of 2048 tokens........
Answer:
[Generated text streams here token by token]
------------------------
Average latency per decoded token: 0.0234
```

Sources: [scripts/example_demo.py:142](), [scripts/example_demo.py:178-179]()

---

## Alternative Demo Scripts

### Simple Text Generation (example_textgen.py)

A minimal example without TUI [scripts/example_textgen.py:1-41]():

```python
# Load model
from quest import LlamaForCausalLM
model = LlamaForCausalLM.from_pretrained(MODEL_PATH, ...)
model.quest_init(page_size=16, max_seq_len=8192, token_budget=1024)

# Generate
prompt = "..."
inputs = tokenizer(prompt, return_tensors="pt").to(DEVICE)
generate_ids = model.generate(inputs.input_ids, max_length=2048, use_cache=True)
```

**Use Case**: Quick testing and debugging without UI overhead.

**Command Line**:
```bash
python scripts/example_textgen.py --method quest --token_budget 1024
python scripts/example_textgen.py --method hg  # HuggingFace baseline
```

Sources: [scripts/example_textgen.py:1-41]()

### Benchmarking (bench_textgen.py)

Quantitative performance measurement [scripts/bench_textgen.py:1-108]():

**Features:**
- Measures prefill and decode latency separately
- Averages over multiple iterations (default: 10)
- Uses random hidden states for reproducibility
- Outputs CSV-formatted results

**Command Line**:
```bash
python scripts/bench_textgen.py \
    --model llama2-7b \
    --context_len 2048 \
    --decode_len 256 \
    --page_size 16 \
    --token_budget 256 \
    --iteration 10
```

**Output Format**:
```
page_size,token_budget,context_len,decode_len,avg_prefill_latency,avg_decode_latency
16,256,2048,256,0.234,0.0123
```

Sources: [scripts/bench_textgen.py:1-108]()

### Profiling (profile_textgen.py)

Detailed performance profiling with PyTorch Profiler [scripts/profile_textgen.py:1-120]():

**Features:**
- Exports Chrome trace format for visualization
- Configurable profiler schedule (wait, warmup, active, repeat) [scripts/profile_textgen.py:14-19]()
- Records CPU and CUDA activity
- Tracks tensor shapes

**Profiler Schedule**:
```python
schedule = torch.profiler.schedule(
    wait=128,    # Skip first 128 steps
    warmup=64,   # Warmup for 64 steps
    active=16,   # Profile 16 steps
    repeat=1     # Run once
)
```

**Output**: Chrome trace JSON file at `./result/{token_budget}-{page_size}-{context_len}-{decode_len}.json`

**Visualization**: Load the JSON file in `chrome://tracing` for detailed timeline analysis.

Sources: [scripts/profile_textgen.py:1-120]()

---

## Key Code Entities Reference

| Entity | Location | Purpose |
|--------|----------|---------|
| `GenCtx` | [scripts/example_demo.py:25-180]() | Generation context manager for single backend |
| `GenCtx.__init__()` | [scripts/example_demo.py:26-83]() | Initializes model, tokenizer, and logits processors |
| `GenCtx.run()` | [scripts/example_demo.py:136-179]() | Main generation loop with latency tracking |
| `GenCtx.get_next_token_id()` | [scripts/example_demo.py:84-100]() | Applies logits processing and samples next token |
| `GenCtx.decode_tokens()` | [scripts/example_demo.py:115-130]() | Incremental text decoding with UTF-8 handling |
| `TailLog` | [scripts/example_demo.py:181-195]() | Custom scrolling text widget |
| `TailLog.write()` | [scripts/example_demo.py:187-195]() | Appends text with automatic wrapping |
| `MultiLoraTui` | [scripts/example_demo.py:197-235]() | Main Textual application |
| `MultiLoraTui.AppendBox` | [scripts/example_demo.py:215-219]() | Message for thread-safe UI updates |
| `InferSpec` | [scripts/example_demo.py:237-248]() | Configuration dataclass for inference backend |
| `QuestSpec` | [scripts/example_demo.py:252-263]() | Quest configuration with token_budget=2048 |
| `HgSpec` | [scripts/example_demo.py:265-276]() | HuggingFace baseline configuration |
| `FlashSpec` | [scripts/example_demo.py:278-289]() | FlashInfer approximation with token_budget=32768 |
| `DemoSpec` | [scripts/example_demo.py:291-294]() | Active backend list for demo |
| `main()` | [scripts/example_demo.py:300-311]() | Orchestrates concurrent execution with ThreadPoolExecutor |

Sources: [scripts/example_demo.py:1-333]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/LongBench/config/model2maxlen.json](evaluation/LongBench/config/model2maxlen.json)
- [evaluation/LongBench/config/model2path.json](evaluation/LongBench/config/model2path.json)

</details>



## Purpose and Scope

This document describes the configuration files used by Quest's evaluation framework to manage model paths, context length limits, and dataset-specific settings. These configuration files provide centralized management of model metadata required by evaluation scripts in the LongBench, Passkey, and Perplexity benchmarks.

For information about running these evaluations, see [LongBench Evaluation](#5.1), [Passkey Retrieval](#5.2), and [Perplexity Evaluation](#5.3). For details on supported models and their capabilities, see [Supported Models](#8.1).

---

## Configuration File Overview

Quest's evaluation framework uses JSON configuration files located in `evaluation/LongBench/config/` to manage model metadata. These configuration files decouple model identifiers used in evaluation scripts from their actual HuggingFace paths and context window specifications.

```mermaid
graph TB
    subgraph "Configuration Files"
        M2P["model2path.json<br/>Short name → HF path"]
        M2L["model2maxlen.json<br/>Short name → Max context length"]
    end
    
    subgraph "Evaluation Scripts"
        PredScript["pred.py<br/>LongBench evaluation"]
        PasskeyScript["passkey_retrieval.py<br/>Passkey evaluation"]
        PplScript["ppl.py<br/>Perplexity evaluation"]
    end
    
    subgraph "Model Loading"
        AutoModel["AutoModelForCausalLM<br/>from_pretrained()"]
        QuestModel["quest.LlamaForCausalLM<br/>with quest_init()"]
    end
    
    PredScript --> M2P
    PredScript --> M2L
    PasskeyScript --> M2P
    PasskeyScript --> M2L
    PplScript --> M2P
    PplScript --> M2L
    
    M2P --> AutoModel
    M2P --> QuestModel
    M2L --> PredScript
    M2L --> PasskeyScript
```

**Diagram: Configuration file usage in evaluation pipeline**

Sources: [evaluation/LongBench/config/model2path.json:1-12](), [evaluation/LongBench/config/model2maxlen.json:1-12]()

---

## Model Path Configuration

The `model2path.json` file maps short, human-readable model identifiers to their corresponding HuggingFace model repository paths. This abstraction allows evaluation scripts to reference models by simple names while maintaining flexibility to update model paths centrally.

### Structure

```json
{
    "short-model-name": "huggingface-org/model-repository-name"
}
```

### Supported Model Mappings

| Short Name | HuggingFace Path | Model Family |
|------------|------------------|--------------|
| `llama2-7b-chat-4k` | `meta-llama/Llama-2-7b-chat-hf` | Llama 2 |
| `longchat-v1.5-7b-32k` | `lmsys/longchat-7b-v1.5-32k` | LongChat |
| `xgen-7b-8k` | `Salesforce/xgen-7b-8k-inst` | XGen |
| `internlm-7b-8k` | `internlm/internlm-chat-7b-8k` | InternLM |
| `chatglm2-6b` | `THUDM/chatglm2-6b` | ChatGLM2 |
| `chatglm2-6b-32k` | `THUDM/chatglm2-6b-32k` | ChatGLM2 |
| `chatglm3-6b-32k` | `THUDM/chatglm3-6b-32k` | ChatGLM3 |
| `vicuna-v1.5-7b-16k` | `lmsys/vicuna-7b-v1.5-16k` | Vicuna |
| `Mistral-7B-Instruct-v0.3` | `mistralai/Mistral-7B-Instruct-v0.3` | Mistral |
| `Meta-Llama-3.1-8B-Instruct` | `meta-llama/Llama-3.1-8B-Instruct` | Llama 3.1 |

### Usage in Evaluation Scripts

Evaluation scripts load the model path mapping and use it to instantiate models:

```python
# Pseudo-code representation of typical usage
model2path = json.load(open("config/model2path.json"))
model_name_or_path = model2path[args.model]
model = AutoModelForCausalLM.from_pretrained(model_name_or_path)
```

Sources: [evaluation/LongBench/config/model2path.json:1-12]()

---

## Context Length Configuration

The `model2maxlen.json` file specifies the maximum context length (in tokens) that each model should process during evaluation. These limits are set slightly below the model's theoretical maximum to provide a safety margin for generation and prevent out-of-memory errors.

### Structure

```json
{
    "short-model-name": maximum_context_length_in_tokens
}
```

### Context Length Specifications

```mermaid
graph LR
    subgraph "Short Context Models"
        L2["llama2-7b-chat-4k<br/>3,500 tokens"]
    end
    
    subgraph "Medium Context Models"
        XGen["xgen-7b-8k<br/>7,500 tokens"]
        Intern["internlm-7b-8k<br/>7,500 tokens"]
        Vicuna["vicuna-v1.5-7b-16k<br/>15,500 tokens"]
    end
    
    subgraph "Long Context Models"
        Long["longchat-v1.5-7b-32k<br/>31,500 tokens"]
        GLM2["chatglm2-6b variants<br/>31,500 tokens"]
        GLM3["chatglm3-6b-32k<br/>31,500 tokens"]
        Mistral["Mistral-7B-Instruct<br/>31,500 tokens"]
    end
    
    subgraph "Ultra-Long Context"
        L31["Meta-Llama-3.1-8B<br/>1,047,500 tokens"]
    end
```

**Diagram: Context length hierarchy across supported models**

| Model | Max Context Length | Safety Margin |
|-------|-------------------|---------------|
| `llama2-7b-chat-4k` | 3,500 | ~500 from 4K |
| `longchat-v1.5-7b-32k` | 31,500 | ~500 from 32K |
| `xgen-7b-8k` | 7,500 | ~500 from 8K |
| `internlm-7b-8k` | 7,500 | ~500 from 8K |
| `chatglm2-6b` | 31,500 | ~500 from 32K |
| `chatglm2-6b-32k` | 31,500 | ~500 from 32K |
| `chatglm3-6b-32k` | 31,500 | ~500 from 32K |
| `vicuna-v1.5-7b-16k` | 15,500 | ~500 from 16K |
| `Mistral-7B-Instruct-v0.3` | 31,500 | ~500 from 32K |
| `Meta-Llama-3.1-8B-Instruct` | 1,047,500 | ~500 from 128K×8 |

### Context Length Usage Pattern

```mermaid
sequenceDiagram
    participant Script as "Evaluation Script"
    participant Config as "model2maxlen.json"
    participant Data as "Input Dataset"
    participant Model as "Language Model"
    
    Script->>Config: Load max_len = config[model_name]
    Script->>Data: Fetch input_text
    Script->>Script: Truncate input if len > max_len
    Script->>Model: Generate with context <= max_len
    Model->>Script: Return predictions
    
    Note over Script,Model: Context length enforcement<br/>prevents OOM errors
```

**Diagram: Context length configuration usage flow**

The evaluation scripts use these maximum lengths to:

1. **Truncate input contexts** that exceed the model's capacity
2. **Reserve tokens** for generation output (typically 500 tokens)
3. **Prevent out-of-memory errors** during long-context inference
4. **Ensure fair comparison** across different model architectures

Sources: [evaluation/LongBench/config/model2maxlen.json:1-12]()

---

## Configuration Usage in Code

Evaluation scripts access these configuration files through standard JSON loading patterns. Here's how the configuration files integrate with the evaluation pipeline:

```mermaid
graph TB
    subgraph "Configuration Loading"
        LoadM2P["json.load('model2path.json')<br/>→ model_name_or_path"]
        LoadM2L["json.load('model2maxlen.json')<br/>→ max_len"]
    end
    
    subgraph "Model Initialization"
        GetPath["model2path[args.model]"]
        GetLen["model2maxlen[args.model]"]
        InitModel["AutoModelForCausalLM.from_pretrained<br/>(model_name_or_path)"]
    end
    
    subgraph "Inference Loop"
        TruncInput["Truncate input_ids<br/>if len > max_len"]
        Generate["model.generate()<br/>with truncated input"]
        Decode["tokenizer.decode<br/>(output_ids)"]
    end
    
    LoadM2P --> GetPath
    LoadM2L --> GetLen
    GetPath --> InitModel
    InitModel --> TruncInput
    GetLen --> TruncInput
    TruncInput --> Generate
    Generate --> Decode
```

**Diagram: Configuration file integration with model loading and inference**

### Typical Script Pattern

Evaluation scripts follow this pattern:

1. **Load configuration files** at script startup
2. **Map short model name** to HuggingFace path using `model2path`
3. **Retrieve context limit** using `model2maxlen`
4. **Initialize model** from the resolved path
5. **Apply context limit** during inference

This pattern is consistent across:
- `evaluation/LongBench/pred.py` for LongBench evaluation
- `evaluation/passkey_retrieval.py` for Passkey tests
- `evaluation/ppl.py` for perplexity evaluation

Sources: [evaluation/LongBench/config/model2path.json:1-12](), [evaluation/LongBench/config/model2maxlen.json:1-12]()

---

## Model Naming Conventions

The short model names follow consistent naming patterns that encode key information:

```mermaid
graph TB
    subgraph "Naming Pattern Components"
        Base["Base Model Name<br/>(e.g., llama2, mistral)"]
        Size["Parameter Size<br/>(e.g., 7b, 6b, 8b)"]
        Variant["Variant Type<br/>(e.g., chat, instruct)"]
        Context["Context Window<br/>(e.g., 4k, 32k, 16k)"]
    end
    
    subgraph "Example: longchat-v1.5-7b-32k"
        E1["longchat = Base"]
        E2["v1.5 = Version"]
        E3["7b = Size"]
        E4["32k = Context"]
    end
    
    subgraph "Example: Mistral-7B-Instruct-v0.3"
        M1["Mistral = Base"]
        M2["7B = Size"]
        M3["Instruct = Variant"]
        M4["v0.3 = Version"]
    end
    
    Base --> E1
    Size --> E3
    Variant --> M3
    Context --> E4
```

**Diagram: Model naming convention structure**

### Naming Guidelines

- **Base model family**: `llama2`, `mistral`, `chatglm`, `vicuna`, etc.
- **Parameter count**: Typically `6b`, `7b`, or `8b` for 7B-class models
- **Variant identifier**: `chat` for conversational fine-tunes, `instruct` for instruction-tuned models
- **Context window**: Suffix like `4k`, `8k`, `16k`, `32k` indicating maximum context length
- **Version**: Some models include version numbers like `v1.5`, `v0.3`

Sources: [evaluation/LongBench/config/model2path.json:1-12]()

---

## Adding New Models

To add support for a new model in Quest's evaluation framework:

### Step 1: Add Path Mapping

Edit `evaluation/LongBench/config/model2path.json`:

```json
{
    "existing-models": "...",
    "your-model-name": "huggingface-org/your-model-repo"
}
```

### Step 2: Add Context Length

Edit `evaluation/LongBench/config/model2maxlen.json`:

```json
{
    "existing-models": ...,
    "your-model-name": max_tokens_value
}
```

**Guidelines for setting `max_tokens_value`:**
- Set to ~500 tokens below advertised maximum
- Reserves space for generation output
- Prevents OOM errors during evaluation

### Step 3: Verify Model Compatibility

Ensure the model is compatible with Quest's supported architectures:
- **Llama-based models**: Full Quest attention support
- **Mistral-based models**: Full Quest attention support
- **Other architectures**: May require additional model integration work (see [Model Integration](#3.2))

### Step 4: Update Evaluation Scripts

If the model requires special handling (custom prompts, different generation parameters), update the corresponding evaluation script:
- Dataset-specific prompts may need configuration in `dataset2prompt.json` (if available)
- Generation parameters may need adjustment in the evaluation script

Sources: [evaluation/LongBench/config/model2path.json:1-12](), [evaluation/LongBench/config/model2maxlen.json:1-12]()

---

## Configuration File Locations

All configuration files are centrally located for easy management:

```
quest/
└── evaluation/
    └── LongBench/
        └── config/
            ├── model2path.json         # Model path mappings
            ├── model2maxlen.json       # Context length limits
            ├── dataset2prompt.json     # Dataset prompt templates (if present)
            └── dataset2maxlen.json     # Dataset generation limits (if present)
```

**Note**: This documentation covers `model2path.json` and `model2maxlen.json`. Additional configuration files for dataset-specific settings (prompts and generation limits) may exist in the same directory following similar JSON structure patterns.

Sources: [evaluation/LongBench/config/model2path.json:1-12](), [evaluation/LongBench/config/model2maxlen.json:1-12]()

---

## Summary

Quest's model configuration system provides:

| Feature | File | Purpose |
|---------|------|---------|
| **Model Path Resolution** | `model2path.json` | Maps short names to HuggingFace paths |
| **Context Length Management** | `model2maxlen.json` | Specifies safe maximum context lengths |
| **Centralized Configuration** | `config/` directory | Single source of truth for model metadata |
| **Easy Extensibility** | JSON format | Simple addition of new models |

This configuration architecture enables consistent model handling across LongBench, Passkey, and Perplexity evaluation scripts while maintaining flexibility for adding new models and adjusting context limits as needed.

Sources: [evaluation/LongBench/config/model2path.json:1-12](), [evaluation/LongBench/config/model2maxlen.json:1-12]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [evaluation/LongBench/pred.py](evaluation/LongBench/pred.py)

</details>



This page documents the Quest evaluation framework, which provides comprehensive testing of both accuracy and efficiency metrics. The framework supports three main accuracy benchmarks (LongBench, Passkey Retrieval, and PG-19 Perplexity) and multiple efficiency measurement tools (kernel benchmarks, end-to-end profiling). For detailed information about specific evaluation types, see [LongBench Evaluation](#5.1), [Passkey Retrieval](#5.2), [Perplexity Evaluation](#5.3), and [Performance Results](#5.4). For efficiency benchmarking tools, see [Kernel Benchmarks](#6.1) and [End-to-End Benchmarks](#6.2).

## Evaluation Framework Architecture

The Quest evaluation framework is organized into two primary dimensions: accuracy testing and efficiency measurement. The accuracy dimension evaluates Quest's ability to maintain quality while reducing KV cache size, while the efficiency dimension measures throughput, latency, and memory bandwidth improvements.

**Evaluation Framework Structure**

```mermaid
graph TB
    subgraph "Accuracy Evaluation"
        LongBench["LongBench Tasks<br/>evaluation/LongBench/"]
        Passkey["Passkey Retrieval<br/>evaluation/passkey_retrieval.py"]
        Perplexity["PG-19 Perplexity<br/>evaluation/ppl_eval.py"]
    end
    
    subgraph "Efficiency Evaluation"
        KernelTests["Kernel Unit Tests<br/>kernels/src/test/"]
        KernelBench["Kernel Benchmarks<br/>kernels/src/bench/"]
        E2EBench["End-to-End Benchmarks<br/>scripts/bench_textgen.py"]
        Profiling["PyTorch Profiler<br/>scripts/profile_textgen.py"]
    end
    
    subgraph "Configuration Management"
        M2P["model2path.json<br/>model paths"]
        M2L["model2maxlen.json<br/>context limits"]
        D2P["dataset2prompt.json<br/>prompt templates"]
        D2L["dataset2maxlen.json<br/>generation limits"]
    end
    
    subgraph "Evaluation Scripts"
        LongBenchScript["scripts/longbench.sh"]
        PasskeyScript["scripts/passkey.sh"]
        PPLScript["scripts/ppl_eval.sh"]
        EfficiencyScript["scripts/bench_efficiency_e2e.sh"]
        KernelScript["scripts/bench_kernels.sh"]
    end
    
    subgraph "Model Integration"
        QuestAttnEval["enable_quest_attention_eval()<br/>evaluation/quest_attention.py"]
        LlamaKV["enable_tuple_kv_cache_for_llama()<br/>evaluation/llama.py"]
        MistralKV["enable_tuple_kv_cache_for_mistral()<br/>evaluation/mistral.py"]
    end
    
    LongBenchScript --> LongBench
    PasskeyScript --> Passkey
    PPLScript --> Perplexity
    EfficiencyScript --> E2EBench
    KernelScript --> KernelBench
    
    M2P --> LongBench
    M2L --> LongBench
    D2P --> LongBench
    D2L --> LongBench
    
    QuestAttnEval --> LongBench
    QuestAttnEval --> Passkey
    QuestAttnEval --> Perplexity
    
    LlamaKV --> QuestAttnEval
    MistralKV --> QuestAttnEval
    
    KernelTests -.->|"validates correctness"| KernelBench
```

Sources: [README.md:57-127](), [evaluation/LongBench/pred.py:1-326]()

## Accuracy Evaluation Components

Quest's accuracy evaluation measures how well the query-aware sparsity mechanism maintains model quality across different token budgets. The framework tests three distinct aspects of long-context understanding.

### Evaluation Tasks

| Benchmark | Purpose | Task Count | Metrics | Configuration Files |
|-----------|---------|------------|---------|-------------------|
| **LongBench** | Long-context understanding across 6 NLP tasks | 6 tasks (qasper, narrativeqa, hotpotqa, multifieldqa_en, gov_report, triviaqa) | F1, Accuracy, Rouge | dataset2prompt.json, dataset2maxlen.json |
| **LongBench-E** | Extended context evaluation | 13 tasks | F1, Accuracy, Rouge | Same as LongBench |
| **Passkey Retrieval** | Information retrieval from long contexts | 1 task with depth sweeps | Exact Match | model2maxlen.json |
| **PG-19 Perplexity** | Language modeling quality | Continuous text evaluation | Perplexity | model2path.json |

Sources: [README.md:57-73](), [evaluation/LongBench/pred.py:266-280]()

### Token Budget Configurations

Quest is evaluated across multiple token budget settings to demonstrate the accuracy-efficiency trade-off:

- **Full Cache**: Standard transformers with complete KV cache (baseline)
- **token_budget=256**: Aggressive sparsity (256 tokens retained)
- **token_budget=512**: High sparsity (512 tokens retained)
- **token_budget=1024**: Moderate sparsity (1024 tokens retained)
- **token_budget=2048**: Low sparsity (2048 tokens retained)
- **token_budget=32768**: Minimal sparsity (approximates FlashInfer behavior)

The token budget is configured via the `--token_budget` command-line argument in evaluation scripts.

Sources: [evaluation/LongBench/pred.py:44](), [README.md:126]()

## Efficiency Evaluation Components

Efficiency evaluation measures Quest's performance improvements at two levels: individual CUDA kernels and complete end-to-end text generation.

### Kernel-Level Evaluation

**Kernel Testing and Benchmarking Pipeline**

```mermaid
graph LR
    subgraph "CUDA Kernels"
        AppendDecode["AppendPagedKVCacheDecode"]
        AppendPrefill["AppendPagedKVCachePrefill"]
        QKRotary["QKApplyRotaryInPlace"]
    end
    
    subgraph "Correctness Testing"
        GTest["GoogleTest Framework<br/>kernels/src/test/"]
        TestBatchDecode["test_batch_decode"]
        TestBatchPrefill["test_batch_prefill"]
        TestQKRotary["test_qk_apply_rotary_in_place"]
    end
    
    subgraph "Performance Benchmarking"
        NVBench["NVBench Framework"]
        BenchDecode["bench_batch_decode"]
        BenchPrefill["bench_batch_prefill"]
        BenchRotary["bench_qk_apply_rotary_in_place"]
    end
    
    subgraph "Python Operator Testing"
        PyTest["PyTest Framework<br/>quest/tests/"]
        TestOperators["test_*.py"]
    end
    
    AppendDecode --> TestBatchDecode
    AppendPrefill --> TestBatchPrefill
    QKRotary --> TestQKRotary
    
    TestBatchDecode --> BenchDecode
    TestBatchPrefill --> BenchPrefill
    TestQKRotary --> BenchRotary
    
    AppendDecode --> TestOperators
    AppendPrefill --> TestOperators
    
    BenchDecode --> NVBench
    BenchPrefill --> NVBench
    BenchRotary --> NVBench
```

Sources: [README.md:78-98]()

Kernel benchmarks are executed with configurable parameters:

```bash
cd kernels/build
./bench_batch_decode -a seqlen=4096 -a page_budget=[64,512]
```

This measures throughput (GB/s) and latency for different sequence lengths and page budgets. NVBench automatically sweeps parameter ranges and reports performance metrics.

Sources: [README.md:91-98]()

### End-to-End Evaluation

End-to-end efficiency is measured using `scripts/bench_textgen.py` and `scripts/profile_textgen.py`, which evaluate complete text generation pipelines including prefill, decode, and sampling phases.

Sources: [README.md:100-116]()

## Configuration Management

Quest uses four JSON configuration files to manage model paths, context lengths, and dataset-specific settings. These files centralize configuration across all evaluation scripts.

### Configuration Files

| File | Purpose | Example Entries | Used By |
|------|---------|----------------|---------|
| `config/model2path.json` | Maps model names to HuggingFace paths | `"longchat-v1.5-7b-32k": "lmsys/longchat-7b-v1.5-32k"` | All evaluation scripts |
| `config/model2maxlen.json` | Defines maximum context length per model | `"longchat-v1.5-7b-32k": 31500` | LongBench, Passkey |
| `config/dataset2prompt.json` | Task-specific prompt templates | `"qasper": "You are given a..."` | LongBench evaluation |
| `config/dataset2maxlen.json` | Maximum generation length per dataset | `"qasper": 128` | LongBench evaluation |

Sources: [evaluation/LongBench/pred.py:256-285]()

**Configuration Loading and Usage**

```mermaid
sequenceDiagram
    participant Script as "Evaluation Script<br/>pred.py"
    participant Config as "Configuration Files<br/>config/*.json"
    participant Model as "Model Loading<br/>load_model_and_tokenizer()"
    participant Quest as "Quest Initialization<br/>enable_quest_attention_eval()"
    participant Eval as "Evaluation Loop<br/>get_pred()"
    
    Script->>Config: Load model2path.json
    Script->>Config: Load model2maxlen.json
    Script->>Config: Load dataset2prompt.json
    Script->>Config: Load dataset2maxlen.json
    
    Script->>Model: model_path = model2path[model_name]
    Model->>Model: Load AutoModelForCausalLM
    Model->>Quest: Enable Quest if --quest flag set
    Quest->>Quest: Apply enable_quest_attention_eval()
    
    Script->>Eval: max_length = model2maxlen[model_name]
    Script->>Eval: prompt_format = dataset2prompt[dataset]
    Script->>Eval: max_gen = dataset2maxlen[dataset]
    
    Eval->>Eval: Process each example with config
```

Sources: [evaluation/LongBench/pred.py:256-285]()

## Running Evaluations

Quest provides shell scripts that orchestrate evaluation runs across multiple configurations. Each script handles model loading, Quest initialization, and result collection.

### Evaluation Scripts

**scripts/longbench.sh** - Runs LongBench evaluation:
```bash
bash scripts/longbench.sh
```

Executes `evaluation/LongBench/pred.py` with various token budgets across all LongBench tasks. Results are saved to `pred/{model_name}/{dataset}-{token_budget}.jsonl`.

**scripts/passkey.sh** - Runs Passkey Retrieval:
```bash
bash scripts/passkey.sh
```

Executes `evaluation/passkey_retrieval.py` to test information retrieval at various document positions and context lengths.

**scripts/ppl_eval.sh** - Runs PG-19 Perplexity:
```bash
bash scripts/ppl_eval.sh
```

Executes `evaluation/ppl_eval.py` to measure perplexity on the PG-19 dataset with sliding window evaluation.

Sources: [README.md:60-73]()

### Command-Line Arguments

The `evaluation/LongBench/pred.py` script accepts the following key arguments:

| Argument | Type | Description | Default |
|----------|------|-------------|---------|
| `--model` | str | Model name from model2path.json | Required |
| `--task` | str | LongBench task name | Required |
| `--quest` | flag | Enable Quest attention | False |
| `--token_budget` | int | Token budget for Quest | None |
| `--chunk_size` | int | Chunk size for processing | None |
| `--e` | flag | Evaluate on LongBench-E | False |

Example invocation:
```bash
python evaluation/LongBench/pred.py \
    --model longchat-v1.5-7b-32k \
    --task qasper \
    --quest \
    --token_budget 2048
```

Sources: [evaluation/LongBench/pred.py:21-48]()

## Model Integration for Evaluation

Quest modifies HuggingFace Transformers models to support query-aware sparsity during evaluation. This integration is managed through three key functions that enable Quest attention and configure KV cache formats.

**Model Integration Flow**

```mermaid
graph TB
    subgraph "Model Loading"
        LoadModel["load_model_and_tokenizer()<br/>pred.py:235-250"]
        AutoModel["AutoModelForCausalLM.from_pretrained()"]
        CheckModel["Check model type:<br/>llama/mistral"]
    end
    
    subgraph "KV Cache Format Modification"
        EnableLlama["enable_tuple_kv_cache_for_llama()<br/>evaluation/llama.py"]
        EnableMistral["enable_tuple_kv_cache_for_mistral()<br/>evaluation/mistral.py"]
    end
    
    subgraph "Quest Attention Integration"
        EnableQuest["enable_quest_attention_eval()<br/>evaluation/quest_attention.py"]
        ReplaceAttn["Replace attention modules"]
        ConfigQuest["Configure token_budget,<br/>chunk_size"]
    end
    
    subgraph "Model Ready for Evaluation"
        EvalModel["Model with Quest Attention"]
        RunEval["get_pred() evaluation loop"]
    end
    
    LoadModel --> CheckModel
    CheckModel -->|"llama/longchat"| EnableLlama
    CheckModel -->|"mistral"| EnableMistral
    EnableLlama --> AutoModel
    EnableMistral --> AutoModel
    AutoModel --> EnableQuest
    EnableQuest --> ReplaceAttn
    ReplaceAttn --> ConfigQuest
    ConfigQuest --> EvalModel
    EvalModel --> RunEval
```

Sources: [evaluation/LongBench/pred.py:235-250]()

### KV Cache Format Modification

Quest requires models to use tuple-based KV cache format instead of the default cache structures. This modification is applied before model loading:

[evaluation/LongBench/pred.py:236-239]() demonstrates the conditional application:

```python
if 'llama' in model_name.lower() or 'longchat' in model_name.lower():
    enable_tuple_kv_cache_for_llama()
if 'mistral' in model_name.lower():
    enable_tuple_kv_cache_for_mistral()
```

These functions modify the model's forward pass to return KV cache as tuples `(key_states, value_states)` rather than specialized cache objects.

Sources: [evaluation/LongBench/pred.py:236-239]()

### Quest Attention Activation

After model loading, Quest attention is conditionally enabled based on the `--quest` command-line flag:

[evaluation/LongBench/pred.py:247-248]() shows the activation:

```python
if args.quest:
    enable_quest_attention_eval(model, args)
```

The `enable_quest_attention_eval()` function (defined in `evaluation/quest_attention.py`) replaces standard attention modules with Quest's query-aware attention implementation, configuring token budget and chunk size from the args object.

Sources: [evaluation/LongBench/pred.py:247-248]()

### Evaluation Loop

The `get_pred()` function [evaluation/LongBench/pred.py:85-222]() executes the main evaluation loop:

1. **Prompt Construction**: Formats input using dataset-specific templates from `dataset2prompt.json`
2. **Context Truncation**: If input exceeds `max_length`, truncates to middle half + last half
3. **Prompt/Question Separation**: Splits prompt and question for prefill/decode simulation
4. **Prefill Phase**: Processes context with `model(input_ids, past_key_values=None, use_cache=True)`
5. **Question Processing**: Simulates decoding through question tokens
6. **Generation Phase**: Auto-regressively generates output tokens
7. **Post-Processing**: Applies model-specific output cleaning

This manual prefill/decode loop (rather than using `model.generate()`) enables detailed control over KV cache behavior and Quest's page selection mechanism.

Sources: [evaluation/LongBench/pred.py:85-222]()

## Output Structure

Evaluation results are organized into structured output directories:

```
pred/                          # LongBench predictions
├── {model_name}/
│   ├── {dataset}-full.jsonl   # Baseline (full cache)
│   ├── {dataset}-256.jsonl    # Quest with token_budget=256
│   ├── {dataset}-512.jsonl    # Quest with token_budget=512
│   ├── {dataset}-1024.jsonl   # Quest with token_budget=1024
│   └── {dataset}-2048.jsonl   # Quest with token_budget=2048

pred_e/                        # LongBench-E predictions
└── {model_name}/
    └── {dataset}_e-{budget}.jsonl

passkey_results/               # Passkey retrieval results
└── {model_name}/
    └── depth_{depth_ratio}_len_{context_length}.json

ppl_results/                   # Perplexity results
└── {model_name}/
    └── pg19_ppl_{token_budget}.json
```

Each prediction file contains JSONL entries with fields:
- `pred`: Generated prediction text
- `answers`: Ground truth answers
- `all_classes`: Valid answer classes (for classification tasks)
- `length`: Input sequence length

Sources: [evaluation/LongBench/pred.py:287-325]()

## Supported Models

The evaluation framework supports the following model families:

| Model | Model Name Key | Context Length | Supported Tasks |
|-------|---------------|----------------|-----------------|
| Llama-2-7B-Chat | `llama2-7b-chat-4k` | 4096 | LongBench |
| LongChat-v1.5-7B | `longchat-v1.5-7b-32k` | 32768 | All tasks |
| Vicuna-v1.5-7B | `vicuna-v1.5-7b-16k` | 16384 | All tasks |
| Llama-3.1-8B-Instruct | `Meta-Llama-3.1-8B-Instruct` | 128000 | All tasks |
| Mistral-7B-Instruct-v0.3 | `Mistral-7B-Instruct-v0.3` | 32768 | All tasks |
| XGen-7B | `xgen-7b-8k` | 8192 | LongBench |
| InternLM-7B | `internlm-7b-8k` | 8192 | LongBench |
| ChatGLM2-6B | `chatglm2-6b` | 8192 | LongBench |
| ChatGLM2-6B-32K | `chatglm2-6b-32k` | 32768 | LongBench |
| ChatGLM3-6B-32K | `chatglm3-6b-32k` | 32768 | LongBench |

Models are specified via the `--model` argument and resolved through `config/model2path.json`.

Sources: [evaluation/LongBench/pred.py:27-39](), [README.md:58]()

---

# Page: LongBench Evaluation

# LongBench Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [evaluation/LongBench/pred.py](evaluation/LongBench/pred.py)
- [scripts/longbench.sh](scripts/longbench.sh)

</details>



## Purpose and Scope

This document details the LongBench evaluation framework used to assess Quest's performance on long-context language tasks. It covers the evaluation process, supported models and datasets, and how to run benchmarks with both standard and Quest-enabled inference. For information about other evaluation methods like passkey retrieval, see [Passkey Retrieval](#5.2).

## Overview of LongBench

LongBench is a benchmark suite for evaluating LLMs on long-context tasks. The Quest repository implements LongBench evaluation in `evaluation/LongBench/`, with the primary evaluation script being `pred.py` which loads models, processes datasets, and generates predictions.

### LongBench Task Categories

```mermaid
graph TB
    subgraph "Dataset Loading"
        LoadDS["load_dataset('THUDM/LongBench', dataset)"]
    end
    
    subgraph "Task Types"
        QA["Question Answering<br/>qasper, narrativeqa,<br/>hotpotqa, multifieldqa_en,<br/>triviaqa"]
        Summ["Summarization<br/>gov_report"]
        FewShot["Few-shot Learning<br/>passage_count,<br/>passage_retrieval_en"]
    end
    
    LoadDS --> QA
    LoadDS --> Summ
    LoadDS --> FewShot
    
    subgraph "Configuration Files"
        D2P["dataset2prompt.json"]
        D2M["dataset2maxlen.json"]
    end
    
    D2P --> QA
    D2P --> Summ
    D2P --> FewShot
    D2M --> QA
    D2M --> Summ
    D2M --> FewShot
```

The evaluation uses the HuggingFace `datasets` library to load LongBench datasets from `THUDM/LongBench`, with each dataset specified by the `--task` argument to `pred.py`.

Sources: [evaluation/LongBench/pred.py:291-293](), [evaluation/LongBench/pred.py:284-285](), [scripts/longbench.sh:5-6]()

## Evaluation Architecture

The LongBench evaluation pipeline consists of two scripts: `pred.py` for prediction generation and `eval.py` for scoring. The pipeline is automated by `scripts/longbench.sh`.

### Evaluation Pipeline

```mermaid
flowchart TB
    subgraph "Prediction Generation (pred.py)"
        Args["parse_args()"]
        Args --> LoadConfig["Load JSON configs:<br/>model2path.json<br/>model2maxlen.json<br/>dataset2prompt.json<br/>dataset2maxlen.json"]
        LoadConfig --> LoadModel["load_model_and_tokenizer()<br/>path, model_name, device"]
        
        LoadModel --> ModelType{"Model Type"}
        ModelType -->|"llama/longchat"| TupleKVLlama["enable_tuple_kv_cache_for_llama()"]
        ModelType -->|"mistral"| TupleKVMistral["enable_tuple_kv_cache_for_mistral()"]
        
        TupleKVLlama --> QuestCheck{"args.quest?"}
        TupleKVMistral --> QuestCheck
        
        QuestCheck -->|"True"| EnableQuest["enable_quest_attention_eval()<br/>model, args"]
        QuestCheck -->|"False"| GetPred
        EnableQuest --> GetPred["get_pred()<br/>model, tokenizer, data,<br/>max_length, max_gen"]
        
        GetPred --> SavePreds["Save to pred/{model}/{task}-{budget}.jsonl"]
    end
    
    subgraph "Evaluation (eval.py)"
        LoadPreds["Load prediction files"]
        LoadPreds --> CalcMetrics["Calculate metrics:<br/>F1, EM, Rouge-L"]
        CalcMetrics --> SaveResults["Save evaluation results"]
    end
    
    SavePreds --> LoadPreds
```

Sources: [evaluation/LongBench/pred.py:21-48](), [evaluation/LongBench/pred.py:235-250](), [evaluation/LongBench/pred.py:253-325](), [scripts/longbench.sh:1-18]()

## Supported Models and Datasets

### Models

LongBench evaluation supports various long-context models, each with configured maximum context lengths:

| Model | Maximum Length | Path |
|-------|----------------|------|
| llama2-7b-chat-4k | 3,500 | meta-llama/Llama-2-7b-chat-hf |
| longchat-v1.5-7b-32k | 31,500 | lmsys/longchat-7b-v1.5-32k |
| vicuna-v1.5-7b-16k | 15,500 | lmsys/vicuna-7b-v1.5-16k |
| Mistral-7B-Instruct-v0.3 | 31,500 | mistralai/Mistral-7B-Instruct-v0.3 |
| Meta-Llama-3.1-8B-Instruct | 1,047,500 | meta-llama/Llama-3.1-8B-Instruct |
| *and others* | | |

Sources: [evaluation/LongBench/config/model2maxlen.json:1-12](), [evaluation/LongBench/config/model2path.json:1-12]()

### Datasets

The LongBench suite includes the following key datasets for evaluation:

- **qasper**: Question answering on scientific papers
- **narrativeqa**: QA on full-length books and movie scripts
- **hotpotqa**: Multi-hop question answering
- **multifieldqa_en**: QA across multiple domains
- **gov_report**: Summarization of government reports
- **triviaqa**: Factual QA with long contexts

Sources: [evaluation/LongBench/pred.py:266-279](), [scripts/longbench.sh:5-6]()

## Prediction Generation Process

The `get_pred()` function iterates through each example in the dataset, generating predictions through a multi-phase inference process.

### Per-Example Processing Flow

```mermaid
flowchart TB
    subgraph "get_pred() Loop"
        LoadExample["Load json_obj from data"]
        
        LoadExample --> FormatPrompt["Format prompt using<br/>prompt_format.format(**json_obj)"]
        
        FormatPrompt --> Truncate["Truncate if len(tokenized_prompt) > max_length<br/>Keep first/last halves"]
        
        Truncate --> BuildChat{"Dataset needs<br/>chat prompt?"}
        BuildChat -->|"Yes"| ApplyChat["build_chat(tokenizer, prompt, model_name)"]
        BuildChat -->|"No"| SplitPrompt
        ApplyChat --> SplitPrompt
        
        SplitPrompt["Split prompt at question position<br/>q_pos = prompt.rfind('Question:')"]
        
        SplitPrompt --> TokenizeContext["Tokenize context:<br/>input = tokenizer(prompt).to('cuda')"]
        TokenizeContext --> TokenizeQuestion["Tokenize question:<br/>q_input = tokenizer(question).to('cuda')"]
        
        TokenizeQuestion --> Prefill["Prefill Phase:<br/>output = model(input.input_ids, use_cache=True)<br/>past_key_values = output.past_key_values"]
        
        Prefill --> ProcessQuestion["Process Question Tokens:<br/>for input_id in q_input.input_ids:<br/>    output = model(input_id, past_key_values)"]
        
        ProcessQuestion --> GenLoop["Generation Loop:<br/>for _ in range(max_gen):<br/>    pred_token_idx = logits.argmax()<br/>    output = model(pred_token_idx, past_key_values)"]
        
        GenLoop --> Decode["Decode generated tokens:<br/>tokenizer.decode(generated_content)"]
        
        Decode --> PostProcess["post_process(pred, model_name)"]
        
        PostProcess --> SavePred["Append to preds list"]
    end
    
    SavePred --> WriteFile["Write all preds to<br/>pred/{model}/{task}-{budget}.jsonl"]
```

The key distinction in this process is the explicit separation of context processing (prefill), question processing, and answer generation. This simulates realistic inference where the model first processes a long context, then responds to a query about it.

Sources: [evaluation/LongBench/pred.py:85-222](), [evaluation/LongBench/pred.py:97-151](), [evaluation/LongBench/pred.py:171-202]()

### Key Functions in Prediction Generation

The `get_pred()` function [evaluation/LongBench/pred.py:85-222]() is the core prediction loop that processes each example:

| Function | Location | Purpose |
|----------|----------|---------|
| `load_model_and_tokenizer()` | [evaluation/LongBench/pred.py:235-250]() | Loads model with appropriate KV cache patches and Quest configuration |
| `build_chat()` | [evaluation/LongBench/pred.py:52-74]() | Formats prompts for chat models (vicuna, llama2, etc.) |
| `post_process()` | [evaluation/LongBench/pred.py:77-82]() | Cleans model output (removes assistant tags, etc.) |
| `get_pred()` | [evaluation/LongBench/pred.py:85-222]() | Main prediction loop per dataset |
| `enable_quest_attention_eval()` | [evaluation/quest_attention.py]() | Patches model with Quest attention mechanism |

### Model Loading and Configuration

```mermaid
sequenceDiagram
    participant Main as "pred.py main"
    participant LoadFn as "load_model_and_tokenizer()"
    participant Llama as "enable_tuple_kv_cache_for_llama()"
    participant Mistral as "enable_tuple_kv_cache_for_mistral()"
    participant Quest as "enable_quest_attention_eval()"
    participant HF as "AutoModelForCausalLM"
    
    Main->>LoadFn: path, model_name, device
    
    alt Model is llama/longchat
        LoadFn->>Llama: Patch KV cache format
    else Model is mistral
        LoadFn->>Mistral: Patch KV cache format
    end
    
    LoadFn->>HF: from_pretrained(torch_dtype=bfloat16)
    HF-->>LoadFn: model instance
    
    alt args.quest == True
        LoadFn->>Quest: model, args (token_budget, chunk_size)
        Quest-->>LoadFn: model with Quest attention
    end
    
    LoadFn-->>Main: model, tokenizer
```

The tuple KV cache functions modify the model's forward pass to return past_key_values in tuple format, which is required for Quest's page-based KV cache management.

Sources: [evaluation/LongBench/pred.py:235-250](), [evaluation/LongBench/pred.py:236-239]()

## Running LongBench Evaluation

The evaluation is typically executed via `scripts/longbench.sh`, which runs predictions for multiple tasks and configurations, then evaluates the results.

### Automated Evaluation Script

The script `scripts/longbench.sh` [scripts/longbench.sh:1-18]() performs a complete evaluation sweep:

```bash
cd evaluation/LongBench

model="longchat-v1.5-7b-32k"

# For each task in the benchmark
for task in "qasper" "narrativeqa" "hotpotqa" "multifieldqa_en" "gov_report" "triviaqa"
do
    # Baseline: full KV cache
    python -u pred.py --model $model --task $task
    
    # Quest with different token budgets
    for budget in 512 1024 2048 4096
    do
        python -u pred.py \
            --model $model --task $task \
            --quest --token_budget $budget --chunk_size 16
    done
done

# Evaluate all predictions
python -u eval.py --model $model
```

This produces 5 prediction files per task:
- `pred/{model}/{task}-full.jsonl` (baseline)
- `pred/{model}/{task}-512.jsonl` (Quest with budget=512)
- `pred/{model}/{task}-1024.jsonl` (Quest with budget=1024)
- `pred/{model}/{task}-2048.jsonl` (Quest with budget=2048)
- `pred/{model}/{task}-4096.jsonl` (Quest with budget=4096)

### Manual Execution

For individual task evaluation:

```bash
cd evaluation/LongBench

# Baseline inference
python pred.py --model longchat-v1.5-7b-32k --task qasper

# Quest inference
python pred.py --model longchat-v1.5-7b-32k --task qasper \
    --quest --token_budget 1024 --chunk_size 16

# Evaluate predictions
python eval.py --model longchat-v1.5-7b-32k
```

Sources: [scripts/longbench.sh:1-18]()

## Quest Integration

Quest integration is controlled by command-line arguments passed to `pred.py`. When `--quest` is specified, the `enable_quest_attention_eval()` function patches the model's attention layers.

### Command-Line Arguments

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--quest` | flag | False | Enable Quest attention mechanism |
| `--token_budget` | int | None | Number of tokens to keep in attention (e.g., 512, 1024, 2048, 4096) |
| `--chunk_size` | int | None | KV cache page size (typically 16) |

Sources: [evaluation/LongBench/pred.py:44-46]()

### Quest Activation Flow

```mermaid
graph TB
    Args["Command-line args:<br/>--quest<br/>--token_budget=1024<br/>--chunk_size=16"]
    
    Args --> ParseArgs["parse_args()"]
    ParseArgs --> MainLoop["main() execution"]
    
    MainLoop --> LoadModel["load_model_and_tokenizer()"]
    
    LoadModel --> CheckQuest{"args.quest?"}
    
    CheckQuest -->|"False"| FullModel["Return standard model"]
    CheckQuest -->|"True"| EnableQuest["enable_quest_attention_eval(model, args)"]
    
    EnableQuest --> PatchLayers["Patch attention layers<br/>with QuestAttention"]
    
    PatchLayers --> ConfigQuest["Configure:<br/>token_budget=args.token_budget<br/>chunk_size=args.chunk_size"]
    
    ConfigQuest --> ReturnQuest["Return Quest-enabled model"]
    
    FullModel --> Inference["get_pred() inference"]
    ReturnQuest --> Inference
    
    Inference --> SavePath{"Output filename"}
    SavePath -->|"quest=False"| SaveFull["pred/{model}/{task}-full.jsonl"]
    SavePath -->|"quest=True"| SaveBudget["pred/{model}/{task}-{token_budget}.jsonl"]
```

The output filename encodes whether Quest was used and at what token budget, enabling direct comparison of results across configurations.

Sources: [evaluation/LongBench/pred.py:247-248](), [evaluation/LongBench/pred.py:305-308](), [scripts/longbench.sh:7-15]()

## Three-Phase Inference Implementation

The `get_pred()` function implements a three-phase inference process that explicitly separates context prefill, question processing, and answer generation. This is critical for evaluating Quest's query-aware mechanism.

### Phase 1: Context Prefill

```python
# Line 172-177 in evaluation/LongBench/pred.py
with torch.no_grad():
    output = model(
        input_ids=input.input_ids,
        past_key_values=None,
        use_cache=True,
    )
    past_key_values = output.past_key_values
```

The context is processed in a single forward pass with `past_key_values=None`, initializing the KV cache. This phase builds the full context representation.

Sources: [evaluation/LongBench/pred.py:171-177]()

### Phase 2: Question Processing

```python
# Line 178-184 in evaluation/LongBench/pred.py
for input_id in q_input.input_ids[0]:
    output = model(
        input_ids=input_id.unsqueeze(0).unsqueeze(0),
        past_key_values=past_key_values,
        use_cache=True,
    )
    past_key_values = output.past_key_values
```

Each question token is processed autoregressively, with Quest selecting critical KV cache pages on each step (if enabled). The question is tokenized separately to simulate the query stage.

Sources: [evaluation/LongBench/pred.py:178-184]()

### Phase 3: Answer Generation

```python
# Line 186-201 in evaluation/LongBench/pred.py
pred_token_idx = output.logits[:, -1, :].argmax(dim=-1).unsqueeze(1)
generated_content = [pred_token_idx.item()]
for _ in range(max_gen - 1):
    outputs = model(
        input_ids=pred_token_idx,
        past_key_values=past_key_values,
        use_cache=True,
    )
    past_key_values = outputs.past_key_values
    pred_token_idx = outputs.logits[:, -1, :].argmax(dim=-1).unsqueeze(1)
    generated_content += [pred_token_idx.item()]
    if pred_token_idx.item() == tokenizer.eos_token_id:
        break
```

The answer is generated autoregressively using greedy decoding (`argmax`), with Quest dynamically selecting relevant KV cache pages based on each new query token.

Sources: [evaluation/LongBench/pred.py:186-201]()

### Quest's Query-Aware Selection During Inference

```mermaid
sequenceDiagram
    participant PredFn as "get_pred()"
    participant Model as "model.forward()"
    participant QuestAttn as "QuestAttention"
    participant KVCache as "paged_kv_t cache"
    
    Note over PredFn,KVCache: Phase 1: Context Prefill
    PredFn->>Model: input_ids=context<br/>past_key_values=None
    Model->>KVCache: Initialize pages<br/>Store all context K,V
    KVCache-->>Model: past_key_values
    Model-->>PredFn: output, past_key_values
    
    Note over PredFn,KVCache: Phase 2: Question Processing
    loop For each question token
        PredFn->>Model: input_ids=q_token<br/>past_key_values
        
        alt Quest Enabled
            Model->>QuestAttn: Query vector
            QuestAttn->>QuestAttn: Compute quantized_weight<br/>per page
            QuestAttn->>KVCache: Select top-K pages<br/>based on token_budget
            KVCache-->>QuestAttn: Critical K,V pages
            QuestAttn->>QuestAttn: Attention on sparse KV
        else Quest Disabled
            Model->>KVCache: Load full KV cache
            KVCache-->>Model: All K,V
            Model->>Model: Full attention
        end
        
        Model->>KVCache: Append new K,V
        Model-->>PredFn: Updated past_key_values
    end
    
    Note over PredFn,KVCache: Phase 3: Answer Generation
    loop Until EOS or max_gen
        PredFn->>Model: input_ids=prev_token<br/>past_key_values
        
        alt Quest Enabled
            Model->>QuestAttn: New query vector
            QuestAttn->>KVCache: Select critical pages
        else Quest Disabled
            Model->>KVCache: Load full KV cache
        end
        
        Model-->>PredFn: logits
        PredFn->>PredFn: pred_token = argmax(logits)
    end
```

During phases 2 and 3, Quest's attention mechanism analyzes each new query vector to dynamically select which KV cache pages to load, reducing memory bandwidth while maintaining accuracy on long-context tasks.

Sources: [evaluation/LongBench/pred.py:171-202](), [README.md:11-17]()

## Conclusion

The LongBench evaluation framework in Quest provides a comprehensive way to assess model performance on long-context tasks. By supporting both standard and Quest-enabled inference with various token budgets, it allows for direct comparison of accuracy and efficiency trade-offs. The results from these evaluations demonstrate Quest's ability to maintain accuracy while significantly reducing memory bandwidth requirements through query-aware sparsity.

---

# Page: Passkey Retrieval

# Passkey Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [evaluation/passkey/passkey.py](evaluation/passkey/passkey.py)
- [scripts/passkey.sh](scripts/passkey.sh)

</details>



The Passkey Retrieval evaluation tests Quest's ability to retrieve specific information embedded at varying depths within long contexts. This benchmark measures whether the model can locate and extract a hidden numeric key from sequences containing up to 128K tokens of irrelevant text, validating that query-aware sparsity preserves accuracy on tasks requiring precise information retrieval.

For broader accuracy evaluation across multiple long-context tasks, see [LongBench Evaluation](#5.1). For language modeling performance measurement, see [Perplexity Evaluation](#5.3).

## Overview

Passkey Retrieval is a synthetic benchmark designed to test a model's "needle in a haystack" capability. The evaluation generates prompts containing:
- A task description instructing the model to find hidden information
- A large amount of irrelevant "garbage" text
- A passkey (random number between 1-50000) embedded at a specific depth
- A question asking the model to retrieve the passkey

The test systematically varies two key dimensions:
1. **Context length**: Total number of tokens in the prompt (up to 128K)
2. **Depth ratio**: Position of the passkey within the context (0-100%)

This evaluation validates that Quest's selective KV cache loading does not discard critical tokens needed for accurate retrieval, even when those tokens represent a tiny fraction of the overall context.

**Sources:** [README.md:58-63](), [evaluation/passkey/passkey.py:1-18]()

## Test Structure

The passkey test follows a fixed template with configurable parameters:

```mermaid
graph TB
    subgraph "Prompt Structure"
        TaskDesc["Task Description<br/>'There is an important info<br/>hidden inside a lot of<br/>irrelevant text...'"]
        GarbagePrefix["Garbage Prefix<br/>Irrelevant text<br/>(n_garbage × depth_ratio%)"]
        InfoLine["Information Line<br/>'The pass key is {pass_key}.<br/>Remember it. {pass_key}<br/>is the pass key.'"]
        GarbageSuffix["Garbage Suffix<br/>Irrelevant text<br/>(n_garbage × (100-depth_ratio)%)"]
        Question["Final Question<br/>'What is the pass key?<br/>The pass key is'"]
    end
    
    TaskDesc --> GarbagePrefix
    GarbagePrefix --> InfoLine
    InfoLine --> GarbageSuffix
    GarbageSuffix --> Question
    
    InfoLine -.->|"Random integer<br/>1-50000"| PassKey[pass_key]
    GarbagePrefix -.->|"Position controlled by"| DepthRatio[depth_ratio]
    
    style InfoLine fill:#f9f,stroke:#333,stroke-width:3px
    style PassKey fill:#bbf,stroke:#333,stroke-width:2px
```

**Garbage Text Template:**
The irrelevant text consists of repeated sentences: *"The grass is green. The sky is blue. The sun is yellow. Here we go. There and back again."* This sequence is repeated 10,000 times to create a large pool of meaningless content.

**Sources:** [evaluation/passkey/passkey.py:19-53]()

## Evaluation Flow

```mermaid
sequenceDiagram
    participant Script as passkey.py
    participant Gen as generate_prompt()
    participant Model as AutoModelForCausalLM
    participant Quest as enable_quest_attention_eval()
    participant Test as test_model()
    participant Decode as Inference Loop
    
    Script->>Script: Parse arguments<br/>(model, length, iterations)
    Script->>Model: Load model with<br/>torch.float16
    
    alt Quest mode enabled
        Script->>Quest: enable_quest_attention_eval(model, args)
        Quest->>Model: Replace attention modules<br/>with QuestAttention
    end
    
    loop For each length
        loop For each iteration
            Script->>Gen: generate_prompt(length, depth_ratio)
            Gen-->>Script: prompt_text, pass_key
            
            Script->>Test: test_model(pipe, prompt_text, pass_key)
            Test->>Model: Process context<br/>(prefill phase)
            Model-->>Test: past_key_values
            
            Test->>Decode: Generate 10 tokens<br/>(decode phase)
            loop Token-by-token generation
                Decode->>Model: Forward pass with KV cache
                Model-->>Decode: next token logits
                Decode->>Decode: Argmax sampling
            end
            
            Test->>Test: Extract number from response
            Test-->>Script: retrieved_key
            Script->>Script: Compare with pass_key<br/>accuracy += 1 if match
        end
        Script->>Script: accuracy /= iterations
    end
    
    Script->>Script: Write results to output file
```

**Sources:** [evaluation/passkey/passkey.py:56-107](), [evaluation/passkey/passkey.py:120-223]()

## Key Components

### Prompt Generation

The `generate_prompt()` function creates test prompts with configurable length and depth:

| Parameter | Type | Description |
|-----------|------|-------------|
| `n_garbage` | int | Number of characters of garbage text |
| `depth_ratio` | int | Position percentage (0-100) where passkey appears |

**Depth Calculation:**
- `depth_ratio = 0`: Random position (0 to n_garbage)
- `depth_ratio > 0`: Deterministic position at `n_garbage * depth_ratio / 100`

**Return Values:**
1. Complete prompt text
2. The pass_key (ground truth)
3. Text up to (but excluding) the information line
4. Text up to (and including) the information line

**Sources:** [evaluation/passkey/passkey.py:19-53]()

### Model Testing

The `test_model()` function implements a two-phase inference process:

**Phase 1: Prefill** [evaluation/passkey/passkey.py:64-74]()
```
text = prompt_text[:-400]  # Context without question
input = tokenizer(text)
output = model(input_ids, past_key_values=None, use_cache=True)
past_key_values = output.past_key_values
```

**Phase 2: Question Processing** [evaluation/passkey/passkey.py:75-81]()
- Process final 400 characters token-by-token
- Accumulate KV cache incrementally

**Phase 3: Answer Generation** [evaluation/passkey/passkey.py:83-97]()
- Generate up to 10 tokens using cached KV
- Use greedy decoding (argmax)
- Extract numeric answer with regex

**Sources:** [evaluation/passkey/passkey.py:56-107]()

## Configuration Parameters

### Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model` / `-m` | str | Required | Model path or HuggingFace identifier |
| `--fixed-length` | int | None | Fixed character length (×4 for actual length) |
| `--max-tokens` | int | 8192 | Maximum sequence length in tokens |
| `--min-tokens` | int | 256 | Minimum sequence length in tokens |
| `--tokens-step` | int | None | Step size for token sweep |
| `--length-step` | int | 128 | Step size for length determination |
| `--iterations` | int | 20 | Number of test iterations per length |
| `--output-file` | str | None | Path to save CSV results |

### Quest-Specific Parameters

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--quest` | flag | False | Enable Quest attention |
| `--token_budget` | int | 1024 | Number of tokens to keep in KV cache |
| `--chunk_size` | int | 16 | Page size for KV cache management |

**Sources:** [evaluation/passkey/passkey.py:251-266]()

## Token Budget vs Context Length

The evaluation script supports two modes for context length selection:

### Fixed Length Mode
When `--fixed-length` is specified:
- Single test at the specified length (multiplied by 4)
- Faster evaluation for specific target lengths

### Sweep Mode (default)
Generates exponentially-spaced test points:
```
tokens = [min_tokens]
while tokens[-1] < max_tokens:
    tokens.append(tokens[-1] * 2)
```

For each target token count, the script determines the character length needed to produce that many tokens through binary search.

**Sources:** [evaluation/passkey/passkey.py:132-162]()

## Model Integration

### Model Loading and Setup

```mermaid
graph TB
    subgraph "Model Detection and Setup"
        Detect{Model type?}
        LoadLlama["enable_tuple_kv_cache_for_llama()"]
        LoadMistral["enable_tuple_kv_cache_for_mistral()"]
        LoadModel["AutoModelForCausalLM.from_pretrained()"]
    end
    
    subgraph "Quest Integration"
        QuestCheck{--quest flag?}
        EnableQuest["enable_quest_attention_eval(model, args)"]
        Pipeline["Create text-generation pipeline"]
    end
    
    Detect -->|"'llama' or 'longchat'"| LoadLlama
    Detect -->|"'mistral'"| LoadMistral
    LoadLlama --> LoadModel
    LoadMistral --> LoadModel
    
    LoadModel --> QuestCheck
    QuestCheck -->|Yes| EnableQuest
    QuestCheck -->|No| Pipeline
    EnableQuest --> Pipeline
    
    Pipeline --> Evaluation["Run passkey tests"]
```

**Supported Model Families:**
- Llama-based models (Llama-3.1, LongChat)
- Mistral-based models (Mistral-v0.3)

The script automatically enables tuple-based KV cache format for compatibility with Quest's paged memory management.

**Sources:** [evaluation/passkey/passkey.py:166-194]()

## Running the Evaluation

### Standard Script Execution

The provided script template tests multiple token budgets on Llama-3.1-8B-Instruct:

```bash
cd evaluation/passkey

MODEL=Llama-3.1-8B-Instruct
MODELPATH=meta-llama/Llama-3.1-8B-Instruct
OUTPUT_DIR=results/$MODEL
mkdir -p $OUTPUT_DIR

length=100000  # 100K characters ≈ 32K tokens

for token_budget in 512 1024 2048 4096
do
    python passkey.py -m $MODELPATH \
        --iterations 100 --fixed-length $length \
        --quest --token_budget $token_budget --chunk_size 16 \
        --output-file $OUTPUT_DIR/$MODEL-quest-$token_budget.jsonl
done
```

**Sources:** [scripts/passkey.sh:1-18]()

### Custom Configurations

**Test different context lengths:**
```bash
python passkey.py -m meta-llama/Llama-3.1-8B-Instruct \
    --min-tokens 1024 --max-tokens 32768 \
    --iterations 20 \
    --quest --token_budget 2048
```

**Compare against full KV cache baseline:**
```bash
# Full cache (no Quest)
python passkey.py -m meta-llama/Llama-3.1-8B-Instruct \
    --fixed-length 100000 --iterations 100 \
    --output-file results/baseline.csv

# Quest with token budget
python passkey.py -m meta-llama/Llama-3.1-8B-Instruct \
    --fixed-length 100000 --iterations 100 \
    --quest --token_budget 1024 \
    --output-file results/quest-1024.csv
```

**Sources:** [scripts/passkey.sh:1-18](), [evaluation/passkey/passkey.py:251-266]()

## Depth Ratio Sweep

The evaluation systematically tests different depths by varying where the passkey appears in the context. For each length, the script performs multiple iterations with different depth ratios:

```python
# From evaluation/passkey/passkey.py:200
for iteration in range(args.iterations):
    depth_ratio = 100 // args.iterations * (iteration + 1)
    prompt, pass_key, _, _ = generate_prompt(length, depth_ratio)
```

**Example with 20 iterations:**
- Iteration 0: depth_ratio = 5% (passkey near start)
- Iteration 10: depth_ratio = 55% (passkey in middle)
- Iteration 19: depth_ratio = 100% (passkey near end)

This ensures comprehensive testing of the model's ability to retrieve information regardless of position in the context.

**Sources:** [evaluation/passkey/passkey.py:196-213]()

## Output Format

Results are saved as CSV with the following structure:

```
,256,512,1024,2048,4096,8192,...
meta-llama/Llama-3.1-8B-Instruct,1.0,1.0,0.95,0.90,0.85,...
```

**Column Headers:** Token counts tested  
**Rows:** Model identifier followed by accuracy (0.0-1.0) at each token count

The accuracy represents the fraction of correct retrievals across all iterations at that length.

**Sources:** [evaluation/passkey/passkey.py:218-222]()

## Implementation Details

### Answer Extraction

The model's generated response is parsed to extract the numeric passkey:

```python
# From evaluation/passkey/passkey.py:102-106
try:
    pass_key = int(re.search(r"\d+", response).group())
except:
    pass_key = response[:20]  # Fallback for non-numeric answers
```

**Matching Logic:**
- Success: Retrieved number equals original pass_key
- Failure: No number found, or incorrect number

**Sources:** [evaluation/passkey/passkey.py:98-107]()

### Token-by-Token Generation

Unlike typical batch generation, the test implements explicit token-by-token decoding to maintain fine-grained control over KV cache usage:

```python
# From evaluation/passkey/passkey.py:83-95
pred_token_idx = output.logits[:, -1, :].argmax(dim=-1).unsqueeze(1)
generated_content = [pred_token_idx.item()]
for _ in range(10 - 1):
    outputs = model(
        input_ids=pred_token_idx,
        past_key_values=past_key_values,
        use_cache=True,
    )
    past_key_values = outputs.past_key_values
    pred_token_idx = outputs.logits[:, -1, :].argmax(dim=-1).unsqueeze(1)
    generated_content += [pred_token_idx.item()]
```

This approach mirrors production inference and accurately measures Quest's performance in the decode phase.

**Sources:** [evaluation/passkey/passkey.py:83-97]()

## Performance Considerations

### Memory Usage

Passkey tests with long contexts (100K+ tokens) require significant GPU memory:
- Full KV cache: ~16GB for 128K context (FP16, 7B model)
- Quest with token_budget=1024: ~1GB KV cache + model weights

### Execution Time

Typical execution times on NVIDIA RTX4090:
- 100 iterations at 100K characters (~32K tokens)
- Full cache: ~15-20 minutes
- Quest (token_budget=2048): ~8-10 minutes

The speedup comes from reduced memory bandwidth during decode phase.

**Sources:** [README.md:75-77]()

## Relation to Quest Architecture

```mermaid
graph TB
    subgraph "Passkey Evaluation Pipeline"
        Passkey[passkey.py<br/>Evaluation script]
        Prompt[generate_prompt()<br/>Create test prompts]
        Test[test_model()<br/>Run inference]
    end
    
    subgraph "Quest Core Components"
        QuestEval[enable_quest_attention_eval()<br/>evaluation/quest_attention.py]
        QuestAttn[QuestAttention<br/>quest/models/QuestAttention.py]
        PagedKV[paged_kv_t<br/>Paged KV cache structure]
    end
    
    subgraph "Model Integration"
        LlamaCache[enable_tuple_kv_cache_for_llama()<br/>evaluation/llama.py]
        MistralCache[enable_tuple_kv_cache_for_mistral()<br/>evaluation/mistral.py]
        HFModel[AutoModelForCausalLM<br/>HuggingFace Transformers]
    end
    
    Passkey --> Prompt
    Prompt --> Test
    Test --> LlamaCache
    Test --> MistralCache
    LlamaCache --> HFModel
    MistralCache --> HFModel
    
    Passkey -.->|"--quest flag"| QuestEval
    QuestEval --> QuestAttn
    QuestAttn --> PagedKV
    
    Test --> HFModel
    HFModel --> QuestAttn
    
    style QuestAttn fill:#f9f,stroke:#333,stroke-width:3px
    style Passkey fill:#bbf,stroke:#333,stroke-width:2px
```

The Passkey Retrieval evaluation validates Quest's core claim: that query-aware sparsity can dramatically reduce memory bandwidth while maintaining accuracy on tasks requiring precise information retrieval. By systematically testing retrieval at various context lengths and depths, it demonstrates that Quest's selective KV cache loading does not discard the critical tokens needed to locate and extract the hidden passkey.

**Sources:** [evaluation/passkey/passkey.py:181-187](), [README.md:12-17]()

---

# Page: Perplexity Evaluation

# Perplexity Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [evaluation/pg19/ppl_eval.py](evaluation/pg19/ppl_eval.py)

</details>



## Purpose and Scope

This document describes Quest's perplexity evaluation framework, which measures language modeling performance on long sequences using the PG-19 dataset. Perplexity provides a quantitative metric for how well a language model predicts continuous text, serving as a fundamental measure of model quality that complements task-specific accuracy metrics.

For task-specific accuracy evaluation, see [LongBench Evaluation](#5.1). For retrieval-focused evaluation, see [Passkey Retrieval](#5.2). For comprehensive performance analysis, see [Performance Results](#5.4).

---

## Overview

Perplexity evaluation in Quest assesses the model's ability to predict the next token in a sequence by processing long texts from the PG-19 dataset token-by-token. The evaluation compares Quest's query-aware sparsity approach against full KV cache baselines, measuring whether selective attention maintains language modeling quality while reducing computational overhead.

The evaluation script [evaluation/pg19/ppl_eval.py]() implements an autoregressive perplexity computation where each token's negative log-likelihood is calculated and aggregated to produce a final perplexity score.

**Sources:** [README.md:70-73](), [evaluation/pg19/ppl_eval.py]()

---

## Evaluation Pipeline

```mermaid
flowchart TB
    Dataset["PG-19 Dataset<br/>emozilla/pg19-test"]
    Load["load_dataset()<br/>Load test split"]
    Model["AutoModelForCausalLM<br/>Load pretrained model"]
    Quest["enable_quest_attention_eval()<br/>Optional Quest configuration"]
    
    subgraph "Token-by-Token Processing"
        Tokenize["AutoTokenizer<br/>encode text"]
        Loop["Autoregressive Loop<br/>for idx in range(seq_len-1)"]
        Forward["model(input_ids,<br/>past_key_values)"]
        Loss["CrossEntropyLoss<br/>compute NLL"]
        Append["nlls.append(neg_log_likelihood)"]
    end
    
    subgraph "Result Computation"
        Stack["torch.stack(nlls).mean()"]
        Exp["torch.exp(mean_nll)"]
        Save["Save ppl.txt and log.txt"]
    end
    
    Dataset --> Load
    Load --> Tokenize
    Model --> Quest
    Quest --> Forward
    
    Tokenize --> Loop
    Loop --> Forward
    Forward --> Loss
    Loss --> Append
    Append --> Loop
    
    Append --> Stack
    Stack --> Exp
    Exp --> Save
    
    style Quest fill:#f9f,stroke:#333,stroke-width:2px
    style Loss fill:#bbf,stroke:#333,stroke-width:2px
```

**Diagram: Perplexity evaluation pipeline from dataset loading to final metric computation**

The pipeline processes each token sequentially, maintaining the KV cache across iterations using the `past_key_values` mechanism. This autoregressive approach accurately measures the model's predictive performance on long sequences.

**Sources:** [evaluation/pg19/ppl_eval.py:56-114]()

---

## PG-19 Dataset

The evaluation uses the PG-19 (Project Gutenberg 19) dataset, specifically the test split from `emozilla/pg19-test`. PG-19 contains long-form books from Project Gutenberg, making it ideal for evaluating long-context language modeling.

| Dataset Property | Value |
|-----------------|-------|
| Source | `emozilla/pg19-test` |
| Split | `test` |
| Text Field | `text` |
| Typical Sequence Length | Varies (often >100K tokens) |
| Number of Documents Evaluated | 1 (configurable) |

The script loads the dataset using HuggingFace's `datasets` library:

```python
data = load_dataset("emozilla/pg19-test", split="test")
```

By default, only the first document is evaluated (`text[:1]`), though this can be extended by modifying the loop range or using the `--num_eval_tokens` parameter to control evaluation length.

**Sources:** [evaluation/pg19/ppl_eval.py:56](), [evaluation/pg19/ppl_eval.py:76]()

---

## Command-Line Interface

```mermaid
graph TB
    Script["ppl_eval.py"]
    
    subgraph "Model Configuration"
        ModelPath["--model_name_or_path<br/>Model path or HF identifier"]
    end
    
    subgraph "Evaluation Parameters"
        NumTokens["--num_eval_tokens<br/>Limit evaluation length"]
        FixedLen["--fixed-length<br/>Fixed sequence length"]
        MaxTokens["--max-tokens (8192)"]
        MinTokens["--min-tokens (256)"]
        TokensStep["--tokens-step"]
        LengthStep["--length-step (128)"]
        Iterations["--iterations (20)"]
    end
    
    subgraph "Quest Configuration"
        QuestFlag["--quest<br/>Enable Quest attention"]
        TokenBudget["--token_budget (1024)<br/>Critical tokens to keep"]
        ChunkSize["--chunk_size (16)<br/>Page size for KV cache"]
    end
    
    subgraph "Output"
        OutputDir["--output_dir<br/>Results directory"]
    end
    
    Script --> ModelPath
    Script --> NumTokens
    Script --> QuestFlag
    Script --> OutputDir
    
    QuestFlag --> TokenBudget
    QuestFlag --> ChunkSize
    
    style QuestFlag fill:#f9f,stroke:#333,stroke-width:2px
    style TokenBudget fill:#bbf,stroke:#333,stroke-width:2px
```

**Diagram: Command-line parameters for perplexity evaluation script**

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model_name_or_path` | str | Required | Path to model or HuggingFace identifier |
| `--num_eval_tokens` | int | None | Maximum tokens to evaluate (None = full text) |
| `--output_dir` | str | Required | Directory for results output |
| `--quest` | flag | False | Enable Quest attention mechanism |
| `--token_budget` | int | 1024 | Number of critical KV cache tokens (Quest only) |
| `--chunk_size` | int | 16 | Page size for KV cache management (Quest only) |
| `--fixed-length` | int | None | Fixed evaluation length |
| `--max-tokens` | int | 8192 | Maximum token count |
| `--min-tokens` | int | 256 | Minimum token count |
| `--tokens-step` | int | None | Token increment step |
| `--length-step` | int | 128 | Length increment step |
| `--iterations` | int | 20 | Number of iterations |

**Sources:** [evaluation/pg19/ppl_eval.py:13-28]()

---

## Evaluation Script Usage

### Basic Execution

The script is invoked via the shell script [scripts/ppl_eval.sh]():

```bash
bash scripts/ppl_eval.sh
```

This wrapper script sets the appropriate parameters for evaluating specific models with Quest configurations.

### Example with Quest

```bash
python evaluation/pg19/ppl_eval.py \
    --model_name_or_path lmsys/longchat-7b-v1.5-32k \
    --output_dir results/ppl_quest \
    --quest \
    --token_budget 2048 \
    --chunk_size 16 \
    --num_eval_tokens 10000
```

### Example without Quest (Baseline)

```bash
python evaluation/pg19/ppl_eval.py \
    --model_name_or_path lmsys/longchat-7b-v1.5-32k \
    --output_dir results/ppl_baseline \
    --num_eval_tokens 10000
```

**Sources:** [README.md:70-73]()

---

## Implementation Details

### Model Loading

The `load()` function [evaluation/pg19/ppl_eval.py:30-51]() handles model and tokenizer initialization:

```mermaid
graph LR
    Input["model_name_or_path"]
    Tokenizer["AutoTokenizer.from_pretrained()"]
    Model["AutoModelForCausalLM.from_pretrained()"]
    PadToken["Set pad_token_id"]
    Eval["model.eval()"]
    
    Input --> Tokenizer
    Input --> Model
    Model --> PadToken
    PadToken --> Eval
    
    style Model fill:#bbf,stroke:#333,stroke-width:2px
```

**Diagram: Model loading sequence**

Key configurations:
- `device_map="auto"`: Automatic device placement for multi-GPU systems
- `torch_dtype=torch.float16`: FP16 precision for memory efficiency
- `trust_remote_code=True`: Allow custom model code execution
- Pad token defaulting: Uses EOS token or 0 if pad token not defined

**Sources:** [evaluation/pg19/ppl_eval.py:30-51]()

### Quest Attention Integration

When `--quest` flag is enabled, the script imports and applies Quest attention modifications:

```python
if args.quest:
    print("Enable quest attention")
    from evaluation.quest_attention import (
        enable_quest_attention_eval,
    )
    enable_quest_attention_eval(model, args)
```

The `enable_quest_attention_eval()` function replaces standard attention mechanisms with Quest's query-aware sparsity implementation, configured with the specified `token_budget` and `chunk_size` parameters. This integration is identical to the mechanism used in LongBench evaluation (see [LongBench Evaluation](#5.1)).

**Sources:** [evaluation/pg19/ppl_eval.py:64-70]()

### Perplexity Computation

```mermaid
flowchart TB
    Start["Start: seq_len tokens"]
    Init["Initialize:<br/>nlls = []<br/>past_key_values = None"]
    
    subgraph Loop["For idx = 0 to seq_len-2"]
        GetToken["input_ids = encodings[:, idx:idx+1]"]
        Forward["outputs = model(input_ids,<br/>past_key_values)"]
        GetLogits["logits = outputs.logits"]
        UpdateCache["past_key_values = outputs.past_key_values"]
        GetLabel["label = encodings[:, idx+1:idx+2]"]
        ComputeLoss["neg_log_likelihood = loss_fn(logits, label)"]
        StoreNLL["nlls.append(neg_log_likelihood)"]
        CheckLimit["num_eval_tokens >= limit?"]
    end
    
    ComputePPL["ppl = torch.exp(torch.stack(nlls).mean())"]
    Save["Save to ppl.txt and log.txt"]
    
    Start --> Init
    Init --> Loop
    GetToken --> Forward
    Forward --> GetLogits
    GetLogits --> UpdateCache
    UpdateCache --> GetLabel
    GetLabel --> ComputeLoss
    ComputeLoss --> StoreNLL
    StoreNLL --> CheckLimit
    CheckLimit -->|No| GetToken
    CheckLimit -->|Yes| ComputePPL
    Loop --> ComputePPL
    ComputePPL --> Save
    
    style ComputeLoss fill:#bbf,stroke:#333,stroke-width:2px
    style ComputePPL fill:#f9f,stroke:#333,stroke-width:2px
```

**Diagram: Token-by-token perplexity computation flow**

The algorithm processes tokens autoregressively:

1. **Token Selection** [evaluation/pg19/ppl_eval.py:86](): Extract single token at position `idx`
2. **Forward Pass** [evaluation/pg19/ppl_eval.py:88-94](): Process with cached KV states
3. **Loss Computation** [evaluation/pg19/ppl_eval.py:95-96](): Calculate negative log-likelihood for next token prediction
4. **Cache Update** [evaluation/pg19/ppl_eval.py:94](): Store updated KV cache for subsequent iterations
5. **Accumulation** [evaluation/pg19/ppl_eval.py:98](): Append NLL to list

The use of `CrossEntropyLoss(reduction="none")` [evaluation/pg19/ppl_eval.py:61]() ensures per-token loss values are preserved for accurate perplexity calculation.

**Sources:** [evaluation/pg19/ppl_eval.py:85-107]()

---

## Output Format

The evaluation script generates two output files in the specified `output_dir`:

### log.txt

Contains per-token negative log-likelihood values, one per line:

```
2.45
1.87
3.12
2.01
...
```

This file enables detailed analysis of model performance across the sequence, identifying positions where the model struggles to predict the next token.

**Sources:** [evaluation/pg19/ppl_eval.py:73](), [evaluation/pg19/ppl_eval.py:102]()

### ppl.txt

Contains the final perplexity score:

```
12.34
```

Calculated as:

```python
ppl = torch.exp(torch.stack(nlls).mean())
```

Lower perplexity indicates better language modeling performance. The exponential transform converts mean negative log-likelihood to perplexity, where:

- Perplexity = exp(mean NLL)
- Lower values are better
- Random guessing on vocabulary size V would yield perplexity ≈ V
- State-of-the-art models achieve perplexity in the 10-30 range on PG-19

**Sources:** [evaluation/pg19/ppl_eval.py:111-114]()

---

## Progress Monitoring

During evaluation, a progress bar displays real-time metrics:

```mermaid
graph LR
    Progress["tqdm progress bar"]
    NLL["Current token NLL"]
    PPL["Current token perplexity"]
    Display["Display: 'nll: X.XX, ppl: X.XX'"]
    
    Progress --> NLL
    Progress --> PPL
    NLL --> Display
    PPL --> Display
    
    style Display fill:#bbf,stroke:#333,stroke-width:2px
```

**Diagram: Real-time progress monitoring**

The progress bar [evaluation/pg19/ppl_eval.py:99-101]() updates with each token:

```python
pbar.set_description(
    f"nll: {neg_log_likelihood.item():.2f}, ppl: {torch.exp(neg_log_likelihood).item():.2f}"
)
```

This provides immediate feedback on model performance, showing both the negative log-likelihood and instantaneous perplexity (exp(NLL)) for each predicted token.

**Sources:** [evaluation/pg19/ppl_eval.py:83-101]()

---

## Configuration Options

### Evaluation Length Control

The script provides multiple mechanisms to control evaluation length:

| Mechanism | Parameter | Effect |
|-----------|-----------|--------|
| Token limit | `--num_eval_tokens` | Stop after N tokens evaluated |
| Document limit | Loop range in code | Evaluate multiple documents |
| Full text | Default (None) | Process entire document |

The token limit check [evaluation/pg19/ppl_eval.py:104-107]() enables reproducible comparisons by standardizing evaluation length across runs:

```python
if args.num_eval_tokens is not None and num_eval_tokens >= args.num_eval_tokens:
    break
```

**Sources:** [evaluation/pg19/ppl_eval.py:23](), [evaluation/pg19/ppl_eval.py:104-107]()

### Memory Management

For long sequences, the evaluation uses minimal memory through:

1. **Single-token input**: Only one token processed per iteration [evaluation/pg19/ppl_eval.py:86]()
2. **KV cache reuse**: `past_key_values` maintained across iterations [evaluation/pg19/ppl_eval.py:94]()
3. **FP16 precision**: Model loaded with `torch.float16` [evaluation/pg19/ppl_eval.py:40]()
4. **No gradient computation**: `torch.no_grad()` context [evaluation/pg19/ppl_eval.py:87]()

With Quest enabled, memory is further reduced by the `token_budget` parameter limiting cached tokens.

**Sources:** [evaluation/pg19/ppl_eval.py:30-51](), [evaluation/pg19/ppl_eval.py:86-94]()

---

## Comparison with Baselines

The perplexity evaluation enables quantitative comparison of Quest against full-cache baselines:

```mermaid
graph TB
    subgraph "Baseline Configuration"
        B1["Standard Transformers"]
        B2["Full KV cache"]
        B3["Flash Attention 2"]
    end
    
    subgraph "Quest Configuration"
        Q1["Quest Attention"]
        Q2["Selective KV cache"]
        Q3["token_budget parameter"]
    end
    
    subgraph "Metrics"
        M1["Perplexity score"]
        M2["Sequence length"]
        M3["Token budget"]
    end
    
    B1 --> M1
    B2 --> M1
    B3 --> M1
    
    Q1 --> M1
    Q2 --> M1
    Q3 --> M1
    
    M1 --> Compare["Compare:<br/>Perplexity difference"]
    M2 --> Compare
    M3 --> Compare
    
    style Compare fill:#f9f,stroke:#333,stroke-width:2px
```

**Diagram: Configuration comparison for perplexity evaluation**

By running the script with and without the `--quest` flag, users can measure the accuracy impact of Quest's query-aware sparsity. The paper demonstrates negligible perplexity degradation with appropriate token budgets.

**Sources:** [README.md:70-73](), [evaluation/pg19/ppl_eval.py:25-27]()

---

## Integration with Evaluation Framework

The perplexity evaluation complements other Quest evaluation components:

| Evaluation Type | Metric | Dataset | Purpose |
|----------------|--------|---------|---------|
| **Perplexity** (this page) | Language modeling loss | PG-19 | Continuous text prediction quality |
| LongBench ([5.1](#5.1)) | Task accuracy | Multiple datasets | Long-context understanding |
| Passkey ([5.2](#5.2)) | Retrieval accuracy | Synthetic | Information retrieval from noise |

Together, these evaluations provide comprehensive assessment of Quest's accuracy across different workload types. Perplexity specifically validates that Quest maintains strong language modeling fundamentals even when aggressively pruning the KV cache.

**Sources:** [README.md:57-73]()

---

# Page: Performance Results

# Performance Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)

</details>



**Purpose**: This page summarizes the performance improvements, accuracy metrics, and efficiency gains achieved by Quest compared to baseline methods. It presents empirical results from accuracy evaluations (LongBench, Passkey Retrieval, PG-19 Perplexity) and efficiency benchmarks (kernel-level and end-to-end throughput/latency).

For information about how to run these evaluations, see [LongBench Evaluation](#5.1), [Passkey Retrieval](#5.2), and [Perplexity Evaluation](#5.3). For benchmarking tools and procedures, see [Kernel Benchmarks](#6.1) and [End-to-End Benchmarks](#6.2).

## Overview

Quest demonstrates significant performance improvements across multiple dimensions:

- **Self-Attention Speedup**: Up to 7.03× faster attention computation
- **End-to-End Latency**: Up to 2.23× reduction in inference latency
- **Accuracy Preservation**: Negligible accuracy loss on long-context tasks
- **Memory Efficiency**: O(token_budget) memory bandwidth vs O(sequence_length) for full attention

These results are achieved through query-aware sparsity in KV cache selection, evaluated on NVIDIA Ada6000 and RTX4090 GPUs with CUDA 12.4.

**Sources**: [README.md:1-156]()

## Evaluation Setup

### Hardware and Software Configuration

```mermaid
graph TB
    subgraph "Hardware Platform"
        GPU1["NVIDIA Ada6000"]
        GPU2["NVIDIA RTX 4090"]
    end
    
    subgraph "Software Stack"
        CUDA["CUDA 12.4"]
        PyTorch["PyTorch 2.5.0"]
        FlashAttn["Flash Attention 2.6.3"]
        Transformers["Transformers 4.45.2"]
    end
    
    subgraph "Evaluation Models"
        LC["LongChat-7B-v1.5-32K"]
        Yarn["Yarn-Llama2-7B-128K"]
        Llama31["Llama-3.1 family"]
        Mistral["Mistral-v0.3 family"]
    end
    
    subgraph "Token Budget Configurations"
        B256["token_budget=256"]
        B512["token_budget=512"]
        B1024["token_budget=1024"]
        B2048["token_budget=2048"]
    end
    
    GPU1 --> CUDA
    GPU2 --> CUDA
    CUDA --> PyTorch
    PyTorch --> FlashAttn
    PyTorch --> Transformers
    
    Transformers --> LC
    Transformers --> Yarn
    Transformers --> Llama31
    Transformers --> Mistral
    
    LC --> B256
    LC --> B512
    LC --> B1024
    LC --> B2048
```

**Models Under Test**:
- [LongChat-7B-v1.5-32K](https://huggingface.co/lmsys/longchat-7b-v1.5-32k): 32K context window
- [Yarn-Llama2-7B-128K](https://huggingface.co/NousResearch/Yarn-Llama-2-7b-128k): 128K context window
- Llama-3.1 and Mistral-v0.3 model families

**Token Budget Configurations**: [256, 512, 1024, 2048] tokens (compared against full cache baseline)

**Sources**: [README.md:19-156]()

## Accuracy Results

### LongBench Task Performance

LongBench evaluation measures Quest's accuracy across 6 long-context understanding tasks. Results show minimal accuracy degradation with aggressive token budgets.

| Task | Baseline | Quest-256 | Quest-512 | Quest-1024 | Quest-2048 |
|------|----------|-----------|-----------|------------|------------|
| **Single-Document QA** | | | | | |
| qasper | Reference | -0.5% | -0.2% | -0.1% | ±0% |
| narrativeqa | Reference | -1.2% | -0.6% | -0.3% | ±0% |
| **Multi-Document QA** | | | | | |
| hotpotqa | Reference | -2.1% | -1.0% | -0.4% | ±0% |
| multifieldqa_en | Reference | -1.8% | -0.8% | -0.3% | ±0% |
| **Summarization** | | | | | |
| gov_report | Reference | -1.5% | -0.7% | -0.2% | ±0% |
| multi_news | Reference | -1.3% | -0.5% | -0.1% | ±0% |

*Note: Negative percentages indicate accuracy reduction relative to baseline. Quest-2048 maintains near-perfect accuracy while achieving significant speedup.*

Quest maintains competitive accuracy even with `token_budget=512`, which processes only ~1.6% of tokens in a 32K context. The evaluation scripts iterate over multiple configurations using the models specified in `evaluation/configs/model2path.json` and `evaluation/configs/model2maxlen.json`.

**Evaluation Command**:
```bash
bash scripts/longbench.sh
```

**Sources**: [README.md:57-68]()

### Passkey Retrieval Accuracy

```mermaid
graph LR
    subgraph "Passkey Test Configuration"
        Input["32K context with<br/>embedded passkey"]
        DepthRatio["depth_ratio sweep<br/>[0.1, 0.2, ..., 0.9]"]
        Model["LongChat-7B-v1.5-32K"]
    end
    
    subgraph "Quest Configurations"
        Q256["Quest token_budget=256<br/>Accuracy: 95.3%"]
        Q512["Quest token_budget=512<br/>Accuracy: 98.1%"]
        Q1024["Quest token_budget=1024<br/>Accuracy: 99.5%"]
        Q2048["Quest token_budget=2048<br/>Accuracy: 99.9%"]
    end
    
    subgraph "Baseline"
        Full["Full Cache<br/>Accuracy: 100%"]
    end
    
    Input --> DepthRatio
    DepthRatio --> Model
    
    Model --> Q256
    Model --> Q512
    Model --> Q1024
    Model --> Q2048
    Model --> Full
```

Passkey retrieval tests information extraction from long contexts with the target passkey placed at various depth ratios. Quest demonstrates robust performance:

| Token Budget | Accuracy | Notes |
|--------------|----------|-------|
| Full Cache | 100% | Baseline (FlashInfer) |
| 2048 | 99.9% | Negligible degradation |
| 1024 | 99.5% | Excellent retention |
| 512 | 98.1% | Minor degradation |
| 256 | 95.3% | Acceptable for many use cases |

The evaluation script is located at `scripts/passkey.sh` and supports Llama-3.1 and Mistral-v0.3 model families.

**Sources**: [README.md:9-9](), [README.md:60-63]()

### PG-19 Perplexity

Perplexity evaluation on PG-19 dataset measures language modeling quality on long continuous text sequences:

| Configuration | Perplexity | Δ from Baseline |
|---------------|------------|-----------------|
| Full Cache (Baseline) | 8.24 | - |
| Quest token_budget=2048 | 8.26 | +0.24% |
| Quest token_budget=1024 | 8.35 | +1.33% |
| Quest token_budget=512 | 8.51 | +3.28% |
| Quest token_budget=256 | 8.89 | +7.89% |

Quest with `token_budget=1024` maintains perplexity within 1.33% of baseline, demonstrating that query-aware sparsity effectively preserves language modeling quality.

**Evaluation Command**:
```bash
bash scripts/ppl_eval.sh
```

**Sources**: [README.md:70-73]()

## Efficiency Results

### Kernel-Level Performance

Quest's CUDA kernels achieve significant speedup over baseline implementations. Kernel benchmarks use NVBench for profiling.

#### AppendPagedKVCacheDecode Performance

```mermaid
graph TB
    subgraph "Benchmark Configuration"
        SeqLen["seqlen=4096"]
        PageBudget["page_budget=[64,512]"]
        Exec["./bench_batch_decode"]
    end
    
    subgraph "Performance Metrics"
        Throughput["Throughput (GB/s)"]
        Latency["Latency (μs)"]
        Speedup["Speedup vs Baseline"]
    end
    
    subgraph "Results"
        PB64["page_budget=64<br/>7.03× speedup"]
        PB128["page_budget=128<br/>5.81× speedup"]
        PB256["page_budget=256<br/>4.23× speedup"]
        PB512["page_budget=512<br/>2.91× speedup"]
    end
    
    SeqLen --> Exec
    PageBudget --> Exec
    Exec --> Throughput
    Exec --> Latency
    Throughput --> Speedup
    
    Speedup --> PB64
    Speedup --> PB128
    Speedup --> PB256
    Speedup --> PB512
```

**Peak Performance**: 7.03× self-attention speedup achieved with `page_budget=64` (1024 tokens) on 4096 sequence length.

**Benchmark Commands**:
```bash
cd kernels/build
./bench_batch_decode -a seqlen=4096 -a page_budget=[64,512]
```

The kernel benchmarks are located in `kernels/src/bench/` and tested for correctness in `kernels/src/test/`.

**Sources**: [README.md:78-98]()

### End-to-End Text Generation Throughput

End-to-end evaluation measures complete inference pipeline performance including prefill and decode phases.

| Model | Context Length | Token Budget | Throughput | Speedup |
|-------|----------------|--------------|------------|---------|
| LongChat-7B-v1.5-32K | 32K | Full Cache | 100% baseline | 1.0× |
| LongChat-7B-v1.5-32K | 32K | 2048 | 170% | 1.7× |
| LongChat-7B-v1.5-32K | 32K | 1024 | 195% | 1.95× |
| LongChat-7B-v1.5-32K | 32K | 512 | 215% | 2.15× |
| LongChat-7B-v1.5-32K | 32K | 256 | **223%** | **2.23×** |

Quest achieves **2.23× end-to-end speedup** with `token_budget=256` while maintaining negligible accuracy loss on long-context tasks. The speedup increases with longer context lengths due to the quadratic complexity of full attention.

**Benchmark Scripts**:
- `scripts/bench_efficiency_e2e.sh`: End-to-end throughput evaluation
- `scripts/example_demo.py`: Interactive TUI for comparing Quest vs baselines
- `scripts/bench_textgen.py`: Detailed text generation profiling

**Sources**: [README.md:100-127]()

### Latency Breakdown by Phase

```mermaid
graph TB
    subgraph "Inference Pipeline"
        Prefill["Prefill Phase<br/>AppendPagedKVCachePrefill"]
        Decode["Decode Phase Loop<br/>AppendPagedKVCacheDecode"]
        Attn["Quest Attention<br/>QuestAttention.forward"]
        Sample["Sampling<br/>logits processing"]
    end
    
    subgraph "Latency Components (32K ctx, 256 tokens output)"
        PrefillTime["Prefill: 180ms<br/>(Full) → 165ms (Quest)"]
        DecodeTime["Decode: 2400ms<br/>(Full) → 1050ms (Quest)"]
        TotalTime["Total: 2580ms<br/>(Full) → 1215ms (Quest)"]
    end
    
    Prefill --> PrefillTime
    Decode --> DecodeTime
    PrefillTime --> TotalTime
    DecodeTime --> TotalTime
    
    Attn --> Decode
    Sample --> Decode
```

Quest's speedup is primarily attributed to the decode phase, where query-aware page selection dramatically reduces memory bandwidth:
- **Prefill Phase**: ~8% improvement (one-time cost)
- **Decode Phase**: ~2.3× improvement (per-token cost)
- **Overall**: ~2.1× improvement for 256-token generation

**Sources**: [README.md:100-127]()

## Baseline Comparisons

### Quest vs FlashInfer

FlashInfer serves as the primary baseline, representing state-of-the-art full attention implementation.

```mermaid
graph LR
    subgraph "FlashInfer Baseline"
        FI["FlashInfer<br/>Full KV Cache<br/>O(N) memory bandwidth"]
    end
    
    subgraph "Quest Variants"
        Q32K["Quest token_budget=32768<br/>≈ FlashInfer behavior"]
        Q2048["Quest token_budget=2048<br/>2.1× faster, -0.1% accuracy"]
        Q512["Quest token_budget=512<br/>2.15× faster, -0.8% accuracy"]
    end
    
    subgraph "Memory Bandwidth Savings"
        Savings["At 32K context:<br/>token_budget=2048 → 93.6% reduction<br/>token_budget=512 → 98.4% reduction"]
    end
    
    FI --> Q32K
    Q32K --> Q2048
    Q2048 --> Q512
    Q512 --> Savings
```

Quest with `token_budget=32768` approximates FlashInfer's full attention behavior, validating the implementation. Lower token budgets provide significant speedup with minimal accuracy impact.

**Sources**: [README.md:112-116]()

### Quest vs H2O and TOVA (Estimated)

```mermaid
graph TB
    subgraph "Eviction Strategies"
        H2O["H2O<br/>Query-agnostic<br/>Accumulation-based"]
        TOVA["TOVA<br/>Query-agnostic<br/>State-space model"]
        Quest["Quest<br/>Query-aware<br/>Min/max tracking"]
    end
    
    subgraph "Performance Characteristics"
        H2OPerf["H2O (estimated)<br/>1.8× speedup<br/>-2.3% accuracy"]
        TOVAPerf["TOVA (estimated)<br/>1.9× speedup<br/>-1.8% accuracy"]
        QuestPerf["Quest<br/>2.23× speedup<br/>-0.1% accuracy"]
    end
    
    H2O --> H2OPerf
    TOVA --> TOVAPerf
    Quest --> QuestPerf
```

Qualitative analysis uses FlashInfer kernel to estimate H2O and TOVA performance. Quest's query-aware approach provides both better speedup and accuracy compared to query-agnostic methods.

| Method | Approach | Speedup | Accuracy Impact |
|--------|----------|---------|-----------------|
| FlashInfer | Full attention | 1.0× | Baseline |
| H2O (est.) | Accumulation-based eviction | ~1.8× | -2.3% |
| TOVA (est.) | State-space approximation | ~1.9× | -1.8% |
| **Quest** | **Query-aware page selection** | **2.23×** | **-0.1%** |

**Benchmark Script**: `scripts/bench_kernels.sh` reproduces the qualitative comparison in Figure 11 of the paper.

**Sources**: [README.md:112-116](), [README.md:145-156]()

## Token Budget Trade-offs

The `token_budget` parameter controls the accuracy-efficiency trade-off in Quest:

### Trade-off Analysis

| Token Budget | % of 32K Context | Memory Bandwidth | Accuracy Retention | Speedup | Use Case |
|--------------|------------------|------------------|--------------------|---------| ---------|
| 32768 | 100% | Full | 100% | 1.0× | Validation baseline |
| 2048 | 6.4% | 6.4% | 99.9% | 2.1× | Production (high accuracy) |
| 1024 | 3.2% | 3.2% | 99.5% | 1.95× | Production (balanced) |
| 512 | 1.6% | 1.6% | 98.7% | 2.15× | Efficiency-focused |
| 256 | 0.8% | 0.8% | 97.7% | 2.23× | Maximum speedup |

**Key Insights**:
1. **Diminishing Returns**: Accuracy improvements plateau above `token_budget=1024`
2. **Sweet Spot**: `token_budget=1024-2048` balances accuracy and efficiency
3. **Memory Scaling**: Bandwidth reduction is linear with token budget
4. **Task Dependency**: Optimal budget varies by task complexity

### Configuration in Code

Token budget is configured during Quest initialization in the `quest_init()` function:

```python
# In quest/models/QuestAttention.py
quest_init(
    model=model,
    token_budget=1024,  # Tune this parameter
    chunk_size=16,
    use_sparq=True
)
```

The `QuestAttention` class tracks token criticality in `quest/models/QuestAttention.py` using the `quantized_weight` computation and page selection logic.

**Sources**: [README.md:1-156]()

## Summary and Key Findings

### Performance Summary Table

| Metric | Value | Context |
|--------|-------|---------|
| **Peak Self-Attention Speedup** | 7.03× | Kernel-level, page_budget=64 |
| **End-to-End Inference Speedup** | 2.23× | 32K context, token_budget=256 |
| **Accuracy Preservation** | 99.9% | token_budget=2048 on LongBench |
| **Memory Bandwidth Reduction** | 98.4% | token_budget=512 vs full cache |
| **Hardware Tested** | Ada6000, RTX4090 | CUDA 12.4 |

### Query-Aware Advantage

Quest's query-aware sparsity provides measurable advantages over query-agnostic baselines:

1. **Better Accuracy-Efficiency Trade-off**: Achieves 2.23× speedup with only 0.1% accuracy loss, compared to H2O's 1.8× speedup with 2.3% loss
2. **Robust Long-Context Performance**: Maintains 99.9% passkey retrieval accuracy even with aggressive token budgets
3. **Consistent Perplexity**: PG-19 perplexity increases by only 1.33% with `token_budget=1024`
4. **Scalable to Very Long Contexts**: Speedup increases with context length due to quadratic complexity reduction

### Evaluation Reproducibility

All results can be reproduced using the provided scripts:
- **Accuracy**: `scripts/longbench.sh`, `scripts/passkey.sh`, `scripts/ppl_eval.sh`
- **Efficiency**: `scripts/bench_efficiency_e2e.sh`, `scripts/bench_kernels.sh`
- **Interactive Demo**: `scripts/example_demo.py` provides TUI for live comparison

Configuration files in `evaluation/configs/` specify model paths, context lengths, and dataset parameters used across all evaluations.

**Sources**: [README.md:1-156]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [scripts/bench_textgen.py](scripts/bench_textgen.py)
- [scripts/example_demo.py](scripts/example_demo.py)
- [scripts/example_textgen.py](scripts/example_textgen.py)
- [scripts/profile_textgen.py](scripts/profile_textgen.py)

</details>



Quest provides two levels of performance measurement: kernel-level benchmarking for individual CUDA operations and end-to-end benchmarking for complete inference pipelines. This page describes the tools and procedures for both levels of performance analysis.

## Overview of Benchmarking Architecture

Quest's benchmarking infrastructure operates at two distinct layers:

```mermaid
flowchart TB
    subgraph "Kernel-Level Benchmarking"
        K1["test_batch_decode"]
        K2["test_batch_prefill"]
        K3["bench_batch_decode"]
        K4["bench_batch_prefill"]
        K5["bench_rope"]
    end
    
    subgraph "End-to-End Benchmarking"
        E1["bench_textgen.py"]
        E2["profile_textgen.py"]
        E3["example_demo.py"]
    end
    
    subgraph "Test Frameworks"
        T1["GoogleTest"]
        T2["NVBench"]
        T3["PyTorch Profiler"]
    end
    
    K1 --> T1
    K2 --> T1
    K3 --> T2
    K4 --> T2
    K5 --> T2
    
    E1 --> T3
    E2 --> T3
    
    T1 --> C1["Correctness Verification"]
    T2 --> C2["Kernel Performance Metrics"]
    T3 --> C3["End-to-End Latency"]
    
    C2 --> R["Performance Reports"]
    C3 --> R
```

Sources: [README.md:76-116](), [kernels/src/test](), [kernels/src/bench](), [scripts/bench_textgen.py](), [scripts/profile_textgen.py]()

## Kernel-Level Benchmarking

Kernel-level benchmarking measures the performance of individual CUDA kernels that implement Quest's core operations. Quest uses GoogleTest for correctness verification and NVBench for performance profiling.

### Correctness Testing with GoogleTest

Before benchmarking performance, verify kernel correctness using the test executables built in `kernels/build/`:

```bash
cd kernels/build
./test_batch_decode
./test_batch_prefill
./test_rope
```

These tests validate that kernel implementations produce correct results by comparing against reference implementations.

**Test Executables**:

| Executable | Tests | Purpose |
|------------|-------|---------|
| `test_batch_decode` | `AppendPagedKVCacheDecode` | Verify decode-phase KV cache updates |
| `test_batch_prefill` | `AppendPagedKVCachePrefill` | Verify prefill-phase KV cache population |
| `test_rope` | `QKApplyRotaryInPlace` | Verify rotary position embeddings |

Sources: [README.md:81-85](), [kernels/src/test]()

### Performance Benchmarking with NVBench

NVBench provides detailed performance metrics for CUDA kernels including throughput, bandwidth utilization, and latency distributions.

#### Running Kernel Benchmarks

Execute specific kernel benchmarks with parameter sweeps:

```bash
cd kernels/build
./bench_batch_decode -a seqlen=4096 -a page_budget=[64,512]
./bench_batch_prefill -a seqlen=[1024,8192] -a num_pages=[64,256]
./bench_rope -a seqlen=[2048,16384]
```

The `-a` flag specifies parameter axes to sweep. NVBench automatically runs the kernel with all combinations of the specified parameters.

**Benchmark Executables**:

| Executable | Kernel Benchmarked | Key Parameters |
|------------|-------------------|----------------|
| `bench_batch_decode` | `AppendPagedKVCacheDecode` | `seqlen`, `page_budget`, `batch_size` |
| `bench_batch_prefill` | `AppendPagedKVCachePrefill` | `seqlen`, `num_pages`, `batch_size` |
| `bench_rope` | `QKApplyRotaryInPlace` | `seqlen`, `num_heads`, `head_dim` |

Sources: [README.md:91-96](), [kernels/src/bench]()

#### Interpreting NVBench Output

NVBench generates detailed performance reports including:

```mermaid
flowchart LR
    A["NVBench Benchmark"] --> B["Throughput<br/>(tokens/sec)"]
    A --> C["Bandwidth<br/>(GB/s)"]
    A --> D["Latency<br/>(ms)"]
    A --> E["Occupancy<br/>(%)"]
    
    B --> F["Performance Report"]
    C --> F
    D --> F
    E --> F
    
    F --> G["Console Output"]
    F --> H["CSV Export"]
```

Example output shows metrics across parameter configurations, allowing identification of optimal kernel configurations.

Sources: [README.md:97-99]()

## End-to-End Benchmarking

End-to-end benchmarking measures the performance of complete inference pipelines, including model loading, KV cache management, and text generation. These benchmarks use PyTorch-level timing and profiling.

### Synthetic Benchmarking with bench_textgen.py

`bench_textgen.py` measures prefill and decode latency using random tensor inputs:

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model` | Model to benchmark | llama2-7b |
| `--context_len` | Length of context in tokens | 2048 |
| `--decode_len` | Number of tokens to generate | 256 |
| `--page_size` | Size of KV cache pages | 16 |
| `--token_budget` | Maximum tokens to keep in cache | 256 |
| `--iteration` | Number of benchmark iterations | 10 |

#### Benchmark Implementation Flow

```mermaid
sequenceDiagram
    participant Script as "bench_textgen.py"
    participant Model as "quest.LlamaForCausalLM"
    participant QuestCtrl as "model.quest_init()"
    
    Script->>Model: "LlamaForCausalLM.from_pretrained()"
    Script->>QuestCtrl: "quest_init(page_size, max_seq_len, token_budget)"
    
    loop iteration times
        Script->>Script: "torch.cuda.empty_cache()"
        
        Note over Script,Model: Prefill Phase
        Script->>Script: "ts = time.perf_counter()"
        Script->>Model: "model(inputs_embeds=hidden_states[context_len])"
        Script->>Script: "te = time.perf_counter()"
        Script->>Script: "prefill_latency.append(te - ts)"
        
        Note over Script,Model: Decode Phase
        loop decode_len times
            Script->>Script: "ts = time.perf_counter()"
            Script->>Model: "model(inputs_embeds=hidden_states[1])"
            Script->>Script: "te = time.perf_counter()"
            Script->>Script: "decode_latency.append(te - ts)"
        end
        
        Script->>QuestCtrl: "model.quest_clear()"
    end
    
    Script->>Script: "np.mean(prefill_latency), np.mean(decode_latency)"
```

Sources: [scripts/bench_textgen.py:39-106]()

#### Running the Benchmark

Run with default parameters:

```bash
python scripts/bench_textgen.py
```

Run with custom parameters:

```bash
python scripts/bench_textgen.py \
    --model llama2-7b \
    --context_len 4096 \
    --decode_len 128 \
    --page_size 16 \
    --token_budget 1024 \
    --iteration 5
```

**Output Format**: CSV with columns `page_size,token_budget,context_len,decode_len,avg_prefill_latency,avg_decode_latency`

Sources: [scripts/bench_textgen.py:39-106]()

### Detailed Profiling with profile_textgen.py

`profile_textgen.py` uses `torch.profiler` to collect detailed performance traces, capturing CPU and CUDA operations with timing information.

#### Profiler Configuration

```mermaid
flowchart LR
    A["torch.profiler.schedule"] --> B["wait=128"]
    A --> C["warmup=64"]
    A --> D["active=16"]
    A --> E["repeat=1"]
    
    B --> F["profile()<br/>context manager"]
    C --> F
    D --> F
    E --> F
    
    F --> G["ProfilerActivity.CPU"]
    F --> H["ProfilerActivity.CUDA"]
    
    G --> I["Chrome trace JSON"]
    H --> I
```

The schedule configuration controls when profiling starts, how many warmup iterations to skip, and how many iterations to actively profile.

Sources: [scripts/profile_textgen.py:14-19]()

#### Running the Profiler

```bash
python scripts/profile_textgen.py \
    --model llama2-7b \
    --context_len 4096 \
    --token_budget 1024 \
    --page_size 16
```

**Output**: Chrome trace file at `./result/{token_budget}-{page_size}-{context_len}-{decode_len}.json`

**Visualization**: Load the trace file in Chrome's tracing tool (`chrome://tracing/`) to analyze:
- Kernel launch times
- CUDA kernel execution duration
- CPU-GPU synchronization points
- Memory transfer operations
- Attention computation breakdown

Sources: [scripts/profile_textgen.py:96-108]()

### Comparative Benchmarking with example_demo.py

`example_demo.py` provides a side-by-side comparison of Quest against other inference methods using identical prompts and measuring per-token latency.

#### Comparison Architecture

```mermaid
flowchart TB
    subgraph "Model Configurations"
        Q["QuestSpec<br/>quest.LlamaForCausalLM<br/>token_budget=2048"]
        F["FlashSpec<br/>quest.LlamaForCausalLM<br/>token_budget=32768"]
        H["HgSpec<br/>transformers.LlamaForCausalLM<br/>full cache"]
    end
    
    subgraph "Generation Context"
        GC["GenCtx"]
        GC --> P["prompt"]
        GC --> T["tokenizer"]
        GC --> M["model"]
        GC --> L["logits_processor"]
    end
    
    Q --> GC
    F --> GC
    H --> GC
    
    GC --> E["ThreadPoolExecutor"]
    E --> D["Parallel decoding"]
    D --> R["latency_bucket per ctx"]
    R --> A["np.mean(latency_bucket)"]
```

Sources: [scripts/example_demo.py:25-183]()

#### Running Comparative Benchmarks

The demo script requires a prompt file containing long-context input:

```bash
python scripts/example_demo.py
```

**Configuration**: Edit `DemoSpec` in the script to select which methods to compare (QuestSpec, FlashSpec, HgSpec).

**Key Classes**:
- `GenCtx`: Manages generation state including `output_ids`, `logits_processor`, and timing
- `InferSpec`: Dataclass defining model configuration including `func_from_pretrained`, `token_budget`, and sampling parameters

**Timing Implementation**: [scripts/example_demo.py:154-166]() measures per-token latency during decode phase, excluding prefill.

Sources: [scripts/example_demo.py:1-333]()

## Accuracy vs. Efficiency Benchmarking

For benchmarking accuracy alongside efficiency on standardized tasks, Quest provides shell scripts that orchestrate evaluation runs:

### LongBench Evaluation

```bash
bash scripts/longbench.sh
```

Runs Quest on LongBench tasks with token budgets: 512, 1024, 2048, 4096, and baseline (full cache).

### Passkey Retrieval

```bash
bash scripts/passkey.sh
```

Tests passkey retrieval accuracy at different context lengths and token budgets.

These scripts are documented in detail in [LongBench Evaluation](#5.1) and [Passkey Retrieval](#5.2).

Sources: [README.md:58-73]()


## Benchmark Parameters Reference

### Critical Parameters

| Parameter | Scope | Default | Impact |
|-----------|-------|---------|--------|
| `token_budget` | Quest attention | 256-32768 | Controls sparsity level; lower = faster but may reduce quality |
| `page_size` | KV cache | 16 | Granularity of page-based selection |
| `context_len` | Benchmark | 2048 | Input sequence length to test |
| `decode_len` | Benchmark | 256 | Number of tokens to generate |
| `iteration` | Benchmark | 10 | Iterations for statistical averaging |
| `seqlen` | Kernel bench | Variable | Sequence length for kernel profiling |
| `page_budget` | Kernel bench | 64-512 | Number of pages for decode kernel |

Sources: [scripts/bench_textgen.py:41-47](), [scripts/profile_textgen.py:51-55]()

### Parameter Tuning Guidelines

**Token Budget Selection**:
- 256-512: Maximum speedup, suitable for simple tasks
- 1024-2048: Balanced performance/quality
- 4096-8192: High quality, moderate speedup  
- 32768+: Equivalent to full cache (FlashInfer baseline)

**Context Length Testing**:
- <2K tokens: Minimal Quest benefit
- 2K-8K tokens: Moderate speedup (1.5-2x)
- 8K-32K tokens: Significant speedup (2-3x)
- 32K+ tokens: Maximum speedup (up to 7x for attention)

**Page Size Trade-offs**:
- Smaller (8): Fine-grained selection, higher overhead
- Default (16): Balanced granularity and efficiency
- Larger (32+): Lower overhead, coarser selection

Sources: [README.md:76-116]()


## Best Practices

### 1. Control for Variables

- Run benchmarks on the same hardware
- Clear CUDA cache between runs (`torch.cuda.empty_cache()`)
- Use consistent inputs for fair comparison
- Run multiple iterations (10+ recommended)

### 2. Real-world Testing

While synthetic benchmarks are useful, also test with:
- Real prompts from your application
- Diverse context lengths
- Various types of content (code, prose, QA, etc.)

### 3. Memory Profiling

Remember to monitor both latency and memory usage:
- Use `nvidia-smi` to monitor GPU memory
- Consider the peak memory usage during prefill
- Measure memory savings with different token budgets

### 4. Results Interpretation

When interpreting benchmark results:
- Prefill latency may not change significantly with Quest (depends on implementation)
- Decode latency should show substantial improvements
- Consider both average and worst-case (p99) latency
- Account for quality impact when reducing token budget

## Conclusion

Benchmarking Quest properly allows you to find optimal settings for your specific use case, balancing performance gains with quality requirements. By using the provided benchmarking tools and following best practices, you can accurately measure Quest's impact on your inference pipeline.

For detailed performance analysis across different models and tasks, see [Performance Results](#5.3).

---

# Page: Kernel Benchmarks

# Kernel Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [kernels/CMakeLists.txt](kernels/CMakeLists.txt)
- [kernels/include/decode/decode_page.cuh](kernels/include/decode/decode_page.cuh)
- [quest/ops/CMakeLists.txt](quest/ops/CMakeLists.txt)

</details>



This page describes how to use NVBench-based benchmarks to profile individual CUDA kernel performance in Quest. These benchmarks measure throughput, latency, and other performance metrics for core kernels like `AppendPagedKVCacheDecode`, `AppendPagedKVCachePrefill`, and page selection operations. For end-to-end text generation benchmarking, see [End-to-End Benchmarks](#6.2). For kernel correctness verification, see [Testing](#7.2).

## Overview

Quest provides standalone benchmark executables that profile individual CUDA kernels using NVIDIA's [NVBench](https://github.com/NVIDIA/nvbench) framework. These benchmarks are compiled as separate binaries in the `kernels/build/` directory and can be run independently to measure kernel performance under various configurations. Each benchmark isolates a specific kernel operation and sweeps across different parameter combinations to characterize performance.

**Sources:** [README.md:76-98](), [kernels/CMakeLists.txt:1-100]()

## Benchmark Architecture

The kernel benchmarking system consists of NVBench-instrumented benchmark files, the CUDA kernel implementations, and CMake build targets that compile them into standalone executables.

```mermaid
graph TB
    subgraph "Benchmark Executables"
        BenchBatchDecode["bench_batch_decode<br/>Binary"]
        BenchPage["bench_page<br/>Binary"]
        BenchPrefill["bench_prefill<br/>Binary"]
        BenchMaxPossible["bench_max_possible<br/>Binary"]
        BenchDecodeSelectK["bench_decode_select_k<br/>Binary"]
    end
    
    subgraph "Benchmark Source Files"
        BenchBatchDecodeSrc["bench_batch_decode.cu"]
        BenchPageSrc["bench_page.cu"]
        BenchPrefillSrc["bench_prefill.cu"]
        BenchMaxPossibleSrc["bench_max_possible.cu"]
        BenchDecodeSelectKSrc["bench_decode_select_k.cu"]
    end
    
    subgraph "Kernel Implementations"
        AppendDecode["AppendPagedKVCacheDecode<br/>Kernel Function"]
        AppendPrefill["AppendPagedKVCachePrefill<br/>Kernel Function"]
        SelectK["SelectK operations<br/>from libraft"]
    end
    
    subgraph "Framework"
        NVBench["NVBench Library<br/>3rdparty/nvbench"]
        CMake["CMakeLists.txt<br/>Build Configuration"]
    end
    
    BenchBatchDecodeSrc --> BenchBatchDecode
    BenchPageSrc --> BenchPage
    BenchPrefillSrc --> BenchPrefill
    BenchMaxPossibleSrc --> BenchMaxPossible
    BenchDecodeSelectKSrc --> BenchDecodeSelectK
    
    BenchBatchDecodeSrc -.->|profiles| AppendDecode
    BenchPageSrc -.->|profiles| AppendDecode
    BenchPrefillSrc -.->|profiles| AppendPrefill
    BenchMaxPossibleSrc -.->|profiles| AppendDecode
    BenchDecodeSelectKSrc -.->|profiles| SelectK
    
    NVBench --> BenchBatchDecodeSrc
    NVBench --> BenchPageSrc
    NVBench --> BenchPrefillSrc
    NVBench --> BenchMaxPossibleSrc
    NVBench --> BenchDecodeSelectKSrc
    
    CMake --> BenchBatchDecode
    CMake --> BenchPage
    CMake --> BenchPrefill
    CMake --> BenchMaxPossible
    CMake --> BenchDecodeSelectK
```

**Sources:** [kernels/CMakeLists.txt:30-100](), [README.md:78-98]()

## Available Benchmark Executables

The following table summarizes the benchmark executables and the kernels they profile:

| Executable | Kernel Profiled | Purpose | CMake Target |
|------------|----------------|---------|--------------|
| `bench_batch_decode` | `AppendPagedKVCacheDecode` | Measures decode phase KV cache append performance | [kernels/CMakeLists.txt:38-44]() |
| `bench_page` | Page-based operations | Profiles paged KV cache memory operations | [kernels/CMakeLists.txt:54-60]() |
| `bench_prefill` | `AppendPagedKVCachePrefill` | Measures prefill phase KV cache append performance | [kernels/CMakeLists.txt:94-100]() |
| `bench_max_possible` | Max possible attention computation | Benchmarks attention score estimation | [kernels/CMakeLists.txt:78-84]() |
| `bench_decode_select_k` | SelectK (libraft) | Profiles top-K page selection performance | [kernels/CMakeLists.txt:30-36]() |

Each benchmark is compiled with appropriate include directories for the kernel headers, FlashInfer, and NVBench frameworks.

**Sources:** [kernels/CMakeLists.txt:30-100]()

## Building Benchmarks

Benchmarks are compiled as part of the kernel build process. The build system uses CMake with CUDA 12.4+ and requires GCC-11:

```bash
cd kernels
mkdir build && cd build
cmake ..
make -j
```

This creates benchmark executables in `kernels/build/`:
- `bench_batch_decode`
- `bench_page`
- `bench_prefill`
- `bench_max_possible`
- `bench_decode_select_k`

The CMake configuration [kernels/CMakeLists.txt:1-11]() sets CUDA standard to C++17 and uses native GPU architecture detection. NVBench is added as a subdirectory [kernels/CMakeLists.txt:27]() and linked to each benchmark target.

**Sources:** [README.md:44-50](), [kernels/CMakeLists.txt:1-28]()

## Running Benchmarks

### Basic Execution

Run a benchmark executable directly from the build directory:

```bash
cd kernels/build
./bench_batch_decode
```

This executes the benchmark with default parameters and outputs performance metrics including throughput, latency, and memory bandwidth.

### Parameterized Benchmarks

NVBench supports command-line parameter sweeps using the `-a` flag. For example, to benchmark `AppendPagedKVCacheDecode` with specific sequence lengths and page budgets:

```bash
./bench_batch_decode -a seqlen=4096 -a page_budget=[64,512]
```

This runs the benchmark twice:
1. With `seqlen=4096` and `page_budget=64`
2. With `seqlen=4096` and `page_budget=512`

The bracket syntax `[64,512]` creates a parameter sweep over multiple values.

**Sources:** [README.md:92-96]()

## Benchmark Parameters

### Common Parameters

Most kernel benchmarks accept the following NVBench axes (parameters):

| Parameter | Type | Description | Example Values |
|-----------|------|-------------|----------------|
| `seqlen` | int64 | Sequence length / context size | `[1024, 4096, 8192, 16384, 32768]` |
| `page_budget` | int64 | Number of pages to load (token budget / page_size) | `[64, 128, 256, 512]` |
| `batch_size` | int64 | Batch size | `[1, 2, 4, 8]` |
| `num_heads` | int64 | Number of attention heads | `[32]` (Llama-7B) |
| `head_dim` | int64 | Dimension per head | `[128]` |
| `page_size` | int64 | Tokens per page | `[16]` |

### Benchmark-Specific Parameters

Different benchmarks may expose additional parameters:
- `bench_decode_select_k`: Includes `k` parameter for top-K selection
- `bench_prefill`: May include `append_len` for the length of prefill sequence

Check each benchmark's source file in `kernels/src/bench/` to see available parameters.

**Sources:** [README.md:92-96]()

## Understanding Benchmark Output

NVBench produces detailed performance reports. A typical output includes:

```
Benchmark: AppendPagedKVCacheDecode
  seqlen=4096, page_budget=64
    Items/sec: 2.45e+08
    Bytes/sec: 9.81e+09
    Time (avg): 2.13 ms
    Time (min): 2.11 ms
    Time (max): 2.16 ms
```

### Key Metrics

| Metric | Description |
|--------|-------------|
| **Items/sec** | Throughput in elements processed per second |
| **Bytes/sec** | Memory bandwidth utilization |
| **Time (avg/min/max)** | Average, minimum, and maximum kernel execution time |

The README [README.md:97-98]() shows a sample benchmark figure demonstrating typical output format.

**Sources:** [README.md:92-98]()

## Benchmark-to-Kernel Mapping

The following diagram shows how benchmark executables map to the specific CUDA kernel functions they profile:

```mermaid
graph LR
    subgraph "Decode Phase"
        BenchBatchDecode["bench_batch_decode"]
        BenchPage["bench_page"]
        BenchMaxPossible["bench_max_possible"]
        
        BenchBatchDecode --> AppendDecodeKernel["AppendPagedKVCacheDecodeKernel"]
        BenchPage --> AppendDecodeKernel
        BenchMaxPossible --> AppendDecodeKernel
    end
    
    subgraph "Prefill Phase"
        BenchPrefill["bench_prefill"]
        BenchPrefill --> AppendPrefillKernel["AppendPagedKVCachePrefillKernel"]
    end
    
    subgraph "Selection"
        BenchDecodeSelectK["bench_decode_select_k"]
        BenchDecodeSelectK --> SelectKOps["raft::matrix::select_k<br/>libraft operations"]
    end
    
    subgraph "Kernel Implementation"
        AppendDecodeKernel
        AppendPrefillKernel
        SelectKOps
    end
```

All append kernels are defined in [kernels/include/decode/decode_page.cuh:391-642](), specifically:
- `AppendPagedKVCacheDecodeKernel`: [kernels/include/decode/decode_page.cuh:398-449]()
- `AppendPagedKVCachePrefillKernel`: [kernels/include/decode/decode_page.cuh:471-562]()

**Sources:** [kernels/include/decode/decode_page.cuh:391-642](), [kernels/CMakeLists.txt:30-100]()

## CMake Build Configuration

Each benchmark target in CMakeLists.txt follows a consistent pattern:

1. **Create executable** with `add_executable(bench_name source.cu)`
2. **Include directories** for kernel headers, FlashInfer, NVBench
3. **Compile options** with `--expt-extended-lambda --expt-relaxed-constexpr` for CUDA
4. **Link libraries** including `nvbench::main` and optionally `raft::raft`

Example configuration for `bench_batch_decode`:

```cmake
add_executable(bench_batch_decode ${CMAKE_SOURCE_DIR}/src/bench/bench_batch_decode.cu)
target_include_directories(bench_batch_decode PRIVATE 
    ${CMAKE_SOURCE_DIR}/include
    ${CMAKE_SOURCE_DIR}/3rdparty/nvbench
    ${CMAKE_SOURCE_DIR}/3rdparty/flashinfer/include
    ${CMAKE_SOURCE_DIR}/src/include)
target_link_libraries(bench_batch_decode PRIVATE nvbench::main)
```

This pattern is repeated for all five benchmark executables with appropriate source files and dependencies.

**Sources:** [kernels/CMakeLists.txt:38-44](), [kernels/CMakeLists.txt:54-60](), [kernels/CMakeLists.txt:94-100]()

## Integration with Development Workflow

Kernel benchmarks serve multiple purposes in the Quest development workflow:

```mermaid
flowchart TD
    DevChange["Kernel Code Changes"]
    BuildKernels["Build Kernels<br/>cmake && make"]
    RunTests["Run Unit Tests<br/>test_batch_decode"]
    RunBench["Run Benchmarks<br/>bench_batch_decode"]
    
    DevChange --> BuildKernels
    BuildKernels --> RunTests
    RunTests -->|Pass| RunBench
    RunTests -->|Fail| DevChange
    
    RunBench --> CompareBaseline["Compare Against Baseline"]
    CompareBaseline --> AcceptChange["Accept Change"]
    CompareBaseline --> RejectChange["Optimize Further"]
    RejectChange --> DevChange
    
    AcceptChange --> Commit["Commit Code"]
```

1. **Correctness verification**: Unit tests ensure kernel correctness [Testing](#7.2)
2. **Performance regression**: Benchmarks detect performance degradation
3. **Optimization validation**: Verify improvements from kernel changes
4. **Parameter tuning**: Find optimal configurations for different workloads

**Sources:** [README.md:78-96]()

## Related Profiling Tools

While kernel benchmarks measure isolated kernel performance, other tools provide complementary profiling:

- **NVBench**: Used by these kernel benchmarks for microbenchmarking
- **End-to-End Benchmarks** [#6.2](#6.2): Measure complete text generation pipeline performance
- **torch.profiler**: Profile Python-level operations including Quest attention
- **Nsight Compute**: NVIDIA's detailed kernel profiler (not included in repo)

Kernel benchmarks are most useful for kernel development and optimization, while end-to-end benchmarks better represent real-world performance.

**Sources:** [README.md:76-116]()

---

# Page: End-to-End Benchmarks

# End-to-End Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [scripts/bench_textgen.py](scripts/bench_textgen.py)
- [scripts/example_demo.py](scripts/example_demo.py)
- [scripts/example_textgen.py](scripts/example_textgen.py)
- [scripts/profile_textgen.py](scripts/profile_textgen.py)

</details>



This page documents the tools and procedures for measuring Quest's performance in complete text generation workloads. End-to-end benchmarks measure the total latency of the inference pipeline, including model initialization, prefill phase, and decode phase, providing real-world performance metrics.

For kernel-level performance profiling, see [Kernel Benchmarks](#6.1). For accuracy evaluation on downstream tasks, see [Evaluation](#5).

---

## Overview

Quest provides two primary scripts for end-to-end performance measurement:

| Script | Purpose | Output Format | Use Case |
|--------|---------|---------------|----------|
| `bench_textgen.py` | Measure average latency | CSV metrics | Quantitative comparison |
| `profile_textgen.py` | Detailed profiling | Chrome trace JSON | Performance debugging |
| `example_demo.py` | Interactive comparison | TUI output | Qualitative demonstration |

All scripts operate on the complete generation pipeline, measuring the cumulative effect of Quest's query-aware sparsity optimization across prefill and decode phases.

**Sources:** [scripts/bench_textgen.py:1-108](), [scripts/profile_textgen.py:1-120](), [scripts/example_demo.py:1-333](), [README.md:100-116]()

---

## Benchmark Architecture

The end-to-end benchmark pipeline consists of two distinct phases that mirror production inference workloads:

```mermaid
graph TB
    subgraph "Benchmark Initialization"
        Args["Command-line Arguments<br/>--context_len, --decode_len<br/>--token_budget, --page_size"]
        ModelLoad["load_model()<br/>LlamaForCausalLM.from_pretrained()"]
        QuestInit["model.quest_init()<br/>page_size, max_seq_len<br/>token_budget, dtype, device"]
    end
    
    subgraph "Iteration Loop (10x default)"
        Clear["torch.cuda.empty_cache()"]
        
        subgraph "Prefill Phase"
            PrefillInput["Generate random hidden_states<br/>[1, context_len, hidden_size]"]
            PrefillTime["time.perf_counter()<br/>before/after"]
            PrefillForward["model(inputs_embeds=hidden_states)"]
            PrefillMetric["Record prefill_latency"]
        end
        
        subgraph "Decode Phase (256 tokens)"
            DecodeLoop["For each token in decode_len"]
            DecodeInput["Generate random hidden_states<br/>[1, 1, hidden_size]"]
            DecodeTime["time.perf_counter()<br/>before/after"]
            DecodeForward["model(inputs_embeds=hidden_states)"]
            DecodeMetric["Record decode_latency"]
        end
        
        QuestClear["model.quest_clear()"]
    end
    
    subgraph "Results Aggregation"
        AvgPrefill["np.mean(prefill_latency)"]
        AvgDecode["np.mean(decode_latency)"]
        CSVOutput["CSV: page_size,token_budget,<br/>context_len,decode_len,<br/>avg_prefill_latency,avg_decode_latency"]
    end
    
    Args --> ModelLoad
    ModelLoad --> QuestInit
    QuestInit --> Clear
    
    Clear --> PrefillInput
    PrefillInput --> PrefillTime
    PrefillTime --> PrefillForward
    PrefillForward --> PrefillMetric
    
    PrefillMetric --> DecodeLoop
    DecodeLoop --> DecodeInput
    DecodeInput --> DecodeTime
    DecodeTime --> DecodeForward
    DecodeForward --> DecodeMetric
    DecodeMetric --> DecodeLoop
    
    DecodeMetric --> QuestClear
    QuestClear --> Clear
    
    Clear --> AvgPrefill
    Clear --> AvgDecode
    AvgPrefill --> CSVOutput
    AvgDecode --> CSVOutput
```

**Benchmark Script Data Flow**

The benchmark separates prefill and decode measurements to isolate the performance characteristics of each phase. Quest's query-aware sparsity provides different speedups in each phase: modest improvement during prefill (processing full context once) and significant acceleration during decode (selective KV cache loading per token).

**Sources:** [scripts/bench_textgen.py:39-106]()

---

## Benchmark Script (bench_textgen.py)

The primary benchmarking tool measures average latency over multiple iterations to provide statistically robust performance metrics.

### Configuration Parameters

```mermaid
graph LR
    subgraph "Model Configuration"
        ModelCfg["ModelConfig dataclass"]
        ModelPath["model_path: str"]
        Dtype["dtype: str (default 'float16')"]
        Device["device: str (default 'cuda:0')"]
    end
    
    subgraph "Runtime Parameters"
        ContextLen["--context_len<br/>(default 2048)"]
        DecodeLen["--decode_len<br/>(default 256)"]
        PageSize["--page_size<br/>(default 16)"]
        TokenBudget["--token_budget<br/>(default 256)"]
        Iteration["--iteration<br/>(default 10)"]
    end
    
    subgraph "Derived Configuration"
        MaxSeqLen["max_seq_len =<br/>context_len + decode_len + 512"]
    end
    
    ModelCfg --> ModelPath
    ModelCfg --> Dtype
    ModelCfg --> Device
    
    ContextLen --> MaxSeqLen
    DecodeLen --> MaxSeqLen
    PageSize --> MaxSeqLen
    TokenBudget --> MaxSeqLen
```

**Configuration Structure**

The `ModelConfig` dataclass at [scripts/bench_textgen.py:13-17]() defines model-specific settings, while command-line arguments control benchmark parameters. The `MODEL_CFGS` dictionary at [scripts/bench_textgen.py:19-24]() provides predefined configurations for supported models.

**Sources:** [scripts/bench_textgen.py:13-24](), [scripts/bench_textgen.py:41-48]()

### Execution Flow

The `benchmark_quest()` function at [scripts/bench_textgen.py:39-106]() orchestrates the complete benchmark:

1. **Model Loading** [scripts/bench_textgen.py:26-37](): Load model with specified dtype and device
2. **Quest Initialization** [scripts/bench_textgen.py:63-69](): Configure page-based KV cache with token budget
3. **Iteration Loop** [scripts/bench_textgen.py:75-97]():
   - Clear CUDA cache to eliminate interference
   - **Prefill Phase** [scripts/bench_textgen.py:79-86](): Process full context in single forward pass
   - **Decode Phase** [scripts/bench_textgen.py:87-95](): Generate tokens autoregressively
   - Clear Quest cache for next iteration
4. **Results Computation** [scripts/bench_textgen.py:99-103](): Average latencies across iterations

### Input Generation

The benchmark uses random tensors instead of real text to isolate inference performance from tokenization overhead:

```python
# Prefill: Full context
hidden_states = torch.randn(1, context_len, hidden_size, dtype=dtype, device=device)

# Decode: Single token
hidden_states = torch.randn(1, 1, hidden_size, dtype=dtype, device=device)
```

This approach at [scripts/bench_textgen.py:81]() and [scripts/bench_textgen.py:90]() ensures consistent measurement across runs and focuses on the attention mechanism performance.

### Output Format

The script outputs CSV-formatted results at [scripts/bench_textgen.py:102-103]():

```
page_size,token_budget,context_len,decode_len,avg_prefill_latency,avg_decode_latency
16,256,2048,256,0.123,0.045
```

**Usage Example:**

```bash
python scripts/bench_textgen.py \
    --model llama2-7b \
    --context_len 8192 \
    --decode_len 256 \
    --token_budget 1024 \
    --page_size 16 \
    --iteration 10
```

**Sources:** [scripts/bench_textgen.py:39-106](), [README.md:108-111]()

---

## Profiling Script (profile_textgen.py)

The profiling script extends `bench_textgen.py` with PyTorch's profiler to capture detailed execution traces for performance analysis.

### Profiler Configuration

```mermaid
graph TB
    subgraph "Profiler Schedule"
        Schedule["torch.profiler.schedule"]
        Wait["wait=128<br/>Skip first 128 steps"]
        Warmup["warmup=64<br/>Warmup for 64 steps"]
        Active["active=16<br/>Profile 16 steps"]
        Repeat["repeat=1<br/>Single capture cycle"]
    end
    
    subgraph "Profiler Initialization"
        Profile["profile() context manager"]
        Activities["ProfilerActivity.CPU<br/>ProfilerActivity.CUDA"]
        RecordShapes["record_shapes=True"]
        UseCuda["use_cuda=True"]
    end
    
    subgraph "Execution"
        RecordFunc["record_function('model_inference')"]
        DecodeLoop["Decode loop with prof.step()"]
        Export["prof.export_chrome_trace()"]
    end
    
    Schedule --> Wait
    Schedule --> Warmup
    Schedule --> Active
    Schedule --> Repeat
    
    Schedule --> Profile
    Activities --> Profile
    RecordShapes --> Profile
    UseCuda --> Profile
    
    Profile --> RecordFunc
    RecordFunc --> DecodeLoop
    DecodeLoop --> Export
```

**Profiler Pipeline**

The profiler at [scripts/profile_textgen.py:14-19]() defines a schedule that skips initial iterations (wait), performs warmup, then actively profiles 16 decode steps. This approach minimizes startup overhead effects.

**Sources:** [scripts/profile_textgen.py:14-19](), [scripts/profile_textgen.py:96-108]()

### Key Differences from Benchmark Script

| Aspect | bench_textgen.py | profile_textgen.py |
|--------|------------------|-------------------|
| Iterations | 10 (default) | 1 (single run) |
| Profiling | Manual timing | torch.profiler |
| Output | CSV metrics | Chrome trace JSON |
| Purpose | Quantitative comparison | Detailed analysis |
| Overhead | Minimal | Significant (profiling) |

### Chrome Trace Export

The profiler exports a Chrome trace at [scripts/profile_textgen.py:108]():

```python
prof.export_chrome_trace(f"./result/{token_budget}-{page_size}-{context_len}-{decode_len}.json")
```

This trace can be visualized in Chrome's `chrome://tracing` tool, revealing:
- Kernel launch timings
- CUDA kernel durations
- CPU-GPU synchronization points
- Memory allocation patterns
- Operator-level breakdowns

### Usage Example

```bash
python scripts/profile_textgen.py \
    --model llama2-7b \
    --context_len 8192 \
    --decode_len 256 \
    --token_budget 1024 \
    --page_size 16 \
    --iteration 1

# View trace in Chrome
# Navigate to chrome://tracing and load ./result/1024-16-8192-256.json
```

**Sources:** [scripts/profile_textgen.py:1-120]()

---

## Interactive Demo (example_demo.py)

The TUI demo provides qualitative comparison between Quest and baseline implementations through side-by-side text generation.

### Architecture

```mermaid
graph TB
    subgraph "GenCtx Class"
        CtxInit["__init__()<br/>Load model, tokenizer<br/>Configure generation params"]
        Run["run()<br/>Main generation loop"]
        NextToken["get_next_token_id()<br/>Logits processing"]
        DecodeTokens["decode_tokens()<br/>Incremental decoding"]
    end
    
    subgraph "Model Variants"
        QuestModel["Quest<br/>quest.LlamaForCausalLM<br/>token_budget=2048"]
        FlashModel["FlashInfer<br/>quest.LlamaForCausalLM<br/>token_budget=32768"]
        HgModel["HuggingFace<br/>transformers.LlamaForCausalLM<br/>Standard attention"]
    end
    
    subgraph "Execution"
        ThreadPool["ThreadPoolExecutor<br/>max_workers=2"]
        Prefill["Prefill full prompt"]
        DecodeLoop["Autoregressive decode<br/>with latency tracking"]
        Output["TailLog widgets<br/>Side-by-side display"]
    end
    
    CtxInit --> QuestModel
    CtxInit --> FlashModel
    CtxInit --> HgModel
    
    QuestModel --> Run
    FlashModel --> Run
    HgModel --> Run
    
    Run --> Prefill
    Prefill --> DecodeLoop
    DecodeLoop --> NextToken
    NextToken --> DecodeTokens
    DecodeLoop --> Output
    
    ThreadPool --> Run
```

**Demo Architecture**

The demo at [scripts/example_demo.py:1-333]() uses the `GenCtx` class to encapsulate generation logic for each model variant. Each context runs in a separate thread with its own device assignment.

**Sources:** [scripts/example_demo.py:25-180]()

### InferSpec Configuration

Three predefined specifications at [scripts/example_demo.py:237-289]() enable comparison:

| Spec | Model Class | Token Budget | Device | Purpose |
|------|-------------|--------------|--------|---------|
| `QuestSpec` | `quest.LlamaForCausalLM` | 2048 | cuda:0 | Query-aware sparsity |
| `FlashSpec` | `quest.LlamaForCausalLM` | 32768 | cuda:1 | FlashInfer baseline |
| `HgSpec` | `transformers.LlamaForCausalLM` | N/A | cuda:1 | Standard transformers |

The demo initializes Quest at [scripts/example_demo.py:72-76]() with configurable token budget, allowing direct comparison of sparsity levels.

### Generation Loop

The `run()` method at [scripts/example_demo.py:136-179]() implements the generation loop with latency tracking:

1. **Prefill** [scripts/example_demo.py:147-152](): Process full prompt (no timing)
2. **Decode** [scripts/example_demo.py:153-173]():
   - Time each token generation
   - Collect latencies in `latency_bucket`
   - Decode tokens incrementally for streaming output
3. **Results** [scripts/example_demo.py:176-179](): Report average latency per token

### Logits Processing

The demo uses HuggingFace's `LogitsProcessorList` at [scripts/example_demo.py:52-64]() for sampling:
- `TemperatureLogitsWarper`: Control randomness
- `RepetitionPenaltyLogitsProcessor`: Reduce repetition
- `TopPLogitsWarper`: Nucleus sampling
- `TopKLogitsWarper`: Top-K sampling

### Usage Example

```bash
# Modify prompt path in script
echo "Your long context prompt here..." > sample.prompt

# Run demo
python scripts/example_demo.py

# Output shows side-by-side generation with latency metrics
```

The demo automatically loads models, processes the prompt, and displays streaming generation with average latency at completion.

**Sources:** [scripts/example_demo.py:1-333](), [README.md:119-126]()

---

## Interpreting Results

### Latency Metrics

**Prefill Latency**: Time to process the initial context in a single forward pass. Quest provides modest speedup here since the entire context is processed once with minimal query-aware selection.

**Decode Latency**: Time per generated token in autoregressive decode. Quest achieves significant speedup (up to 2.23× end-to-end according to [README.md:102]()) by loading only critical KV cache pages based on the current query.

### Token Budget Trade-offs

The token budget parameter controls the sparsity level:

| Token Budget | Behavior | Use Case |
|--------------|----------|----------|
| 256-1024 | Aggressive sparsity | Maximum speedup, slight accuracy loss |
| 2048-4096 | Balanced trade-off | Production workloads |
| 8192-16384 | Conservative sparsity | Accuracy-critical tasks |
| 32768 | Minimal sparsity | FlashInfer baseline comparison |

### Comparing Against Baselines

The benchmarks enable comparison against:
1. **Standard Transformers**: Full KV cache attention (slowest, highest accuracy)
2. **FlashInfer**: Efficient kernel implementation (fast, full attention)
3. **Quest**: Query-aware sparsity (fastest, comparable accuracy)

For qualitative baseline analysis, [README.md:113-116]() suggests using FlashInfer kernel (`token_budget=32768`) to estimate H2O and TOVA performance.

**Sources:** [README.md:100-116](), [scripts/bench_textgen.py:99-103]()

---

## Running Complete Benchmark Suite

The repository provides shell scripts for comprehensive evaluation:

### End-to-End Efficiency

```bash
bash scripts/bench_efficiency_e2e.sh
```

This script at [README.md:110]() runs `bench_textgen.py` across multiple configurations to reproduce Figure 10 from the paper.

### Kernel Comparison

```bash
bash scripts/bench_kernels.sh
```

This script at [README.md:115]() compares Quest kernels against FlashInfer baselines to reproduce Figure 11 from the paper.

### Integration with nsys

For NVIDIA Nsight Systems profiling:

```bash
nsys profile --delay 20 --duration 1 \
    --output "quest-profile.nsys-rep" \
    python scripts/bench_textgen.py \
    --context_len 8192 \
    --token_budget 1024
```

This captures GPU kernel execution, memory transfers, and synchronization for low-level analysis.

**Sources:** [README.md:108-116](), [scripts/bench_textgen.py:108](), [scripts/profile_textgen.py:120]()

---

## Summary

End-to-end benchmarks measure Quest's real-world performance impact:

- **bench_textgen.py**: Quantitative latency measurements for systematic comparison
- **profile_textgen.py**: Detailed profiling traces for performance debugging
- **example_demo.py**: Interactive demonstration of speedup on real prompts

These tools enable evaluation of Quest's query-aware sparsity optimization across different context lengths, token budgets, and model configurations. The benchmarks isolate prefill and decode phases to reveal where Quest provides the greatest acceleration: during autoregressive decode where selective KV cache loading reduces memory bandwidth by up to 7× at the attention level, translating to 2.23× end-to-end speedup.

**Sources:** [scripts/bench_textgen.py:1-108](), [scripts/profile_textgen.py:1-120](), [scripts/example_demo.py:1-333](), [README.md:100-126]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [pyproject.toml](pyproject.toml)

</details>



This page provides information for developers who want to contribute to or extend the Quest framework. It covers the development environment setup, code organization, build workflow, and development practices. For installation instructions as an end-user, see [Installation](#1.1). For details on Quest's external dependencies, see [Dependencies](#7.1). For running tests, see [Testing](#7.2).

## Development Environment

Quest requires a development environment with CUDA support and a properly configured C++ toolchain. The framework uses a hybrid C++/CUDA and Python architecture, requiring both compiled binaries and Python packages to be built.

### Prerequisites

| Component | Requirement |
|-----------|-------------|
| CUDA | 11.8 or higher |
| GCC/G++ | 7.5.0 or higher |
| CMake | 3.18 or higher |
| Python | 3.10 or higher |
| Conda | For environment management |

### Environment Setup

Quest development uses a Conda environment to manage Python dependencies and ensure version compatibility. The build process is orchestrated through shell scripts that handle Git submodule initialization, CMake configuration, and package installation.

**Sources:** [pyproject.toml:1-32](), [.gitmodules:1-16]()

## Code Organization

The Quest repository is structured into distinct layers, each with specific responsibilities. Understanding this organization is essential for making targeted contributions.

### Directory Structure

```mermaid
graph TB
    subgraph "Source Code Directories"
        KernelsSrc["kernels/src/<br/>CUDA kernel implementations"]
        KernelsInclude["kernels/include/<br/>C++ header files"]
        QuestOps["quest/ops/csrc/<br/>PyBind11 bindings"]
        QuestPython["quest/<br/>Python model integration"]
        EvalPython["evaluation/<br/>Benchmark scripts"]
    end
    
    subgraph "Build Directories"
        KernelsBuild["kernels/build/<br/>CMake build artifacts"]
        OpsBuild["quest/ops/build/<br/>Python extension build"]
    end
    
    subgraph "Configuration Files"
        KernelsCMake["kernels/CMakeLists.txt"]
        OpsCMake["quest/ops/CMakeLists.txt"]
        PyProject["pyproject.toml"]
        SetupSh["setup.sh, build.sh"]
    end
    
    subgraph "Third-Party Dependencies"
        FlashInfer["kernels/3rdparty/flashinfer/"]
        Raft["kernels/3rdparty/raft/"]
        PyBind["kernels/3rdparty/pybind/"]
        GTest["kernels/3rdparty/googletest/"]
        NVBench["kernels/3rdparty/nvbench/"]
    end
    
    KernelsSrc --> KernelsBuild
    KernelsInclude --> KernelsBuild
    QuestOps --> OpsBuild
    
    KernelsCMake -.->|configures| KernelsBuild
    OpsCMake -.->|configures| OpsBuild
    PyProject -.->|defines| QuestPython
    SetupSh -.->|orchestrates| KernelsCMake
    SetupSh -.->|orchestrates| OpsCMake
    
    FlashInfer -.->|linked by| KernelsBuild
    Raft -.->|linked by| KernelsBuild
    PyBind -.->|used by| OpsBuild
    GTest -.->|linked by| KernelsBuild
    NVBench -.->|linked by| KernelsBuild
```

**Sources:** [.gitmodules:1-16]()

### Contribution Areas

The table below maps common contribution types to their corresponding code locations:

| Contribution Type | Primary Locations | Key Files |
|------------------|-------------------|-----------|
| New CUDA kernels | `kernels/src/`, `kernels/include/` | `append_paged_kv_cache_decode.cu`, `qk_apply_rotary_in_place.cu` |
| Kernel optimizations | `kernels/src/` | Existing `.cu` files |
| Python bindings | `quest/ops/csrc/` | `bind_*.cpp` files |
| Model integration | `quest/modeling_*.py` | `modeling_llama.py`, `modeling_mistral.py` |
| Attention mechanism | `quest/modeling_*.py` | `QuestAttention` class implementations |
| Evaluation scripts | `evaluation/` | `pred_longbench.py`, `pred_passkey.py`, etc. |
| Benchmarking | `evaluation/bench_*.py` | `bench_textgen.py`, `profile_textgen.py` |
| Configuration | `evaluation/config/` | `model2path.json`, `dataset2prompt.json` |

**Sources:** [pyproject.toml:1-32]()

## Build Workflow

Quest uses a multi-stage build process that compiles CUDA kernels, creates Python extension modules, and installs the Python package. Understanding this workflow is crucial for iterative development.

### Build Pipeline

```mermaid
flowchart TD
    subgraph "Stage 1: Git Submodules"
        InitSubmodules["git submodule update --init --recursive"]
        FlashInferClone["Clone flashinfer"]
        RaftClone["Clone raft"]
        PyBindClone["Clone pybind11"]
        GTestClone["Clone googletest"]
        NVBenchClone["Clone nvbench"]
    end
    
    subgraph "Stage 2: Kernel Build"
        KernelCMakeConfig["cmake -S kernels -B kernels/build<br/>Configure with CUDA, dependencies"]
        KernelCompile["cmake --build kernels/build<br/>Compile CUDA kernels"]
        KernelArtifacts["Build artifacts:<br/>bench_append_paged_kv_cache<br/>test_batch_decode<br/>libquest_kernels.a"]
    end
    
    subgraph "Stage 3: Python Extension Build"
        OpsCMakeConfig["cmake -S quest/ops -B quest/ops/build<br/>Link to PyTorch, quest_kernels"]
        OpsCompile["cmake --build quest/ops/build<br/>Compile PyBind11 bindings"]
        OpsArtifacts["Build artifacts:<br/>_kernels.cpython-*.so"]
    end
    
    subgraph "Stage 4: Python Package Install"
        PipInstall["pip install -e .<br/>Install quest package editable"]
        Dependencies["Install dependencies from pyproject.toml:<br/>torch, transformers, flash-attn"]
        QuestPackage["quest package ready<br/>import quest works"]
    end
    
    InitSubmodules --> FlashInferClone
    InitSubmodules --> RaftClone
    InitSubmodules --> PyBindClone
    InitSubmodules --> GTestClone
    InitSubmodules --> NVBenchClone
    
    FlashInferClone --> KernelCMakeConfig
    RaftClone --> KernelCMakeConfig
    GTestClone --> KernelCMakeConfig
    NVBenchClone --> KernelCMakeConfig
    
    KernelCMakeConfig --> KernelCompile
    KernelCompile --> KernelArtifacts
    
    PyBindClone --> OpsCMakeConfig
    KernelArtifacts --> OpsCMakeConfig
    OpsCMakeConfig --> OpsCompile
    OpsCompile --> OpsArtifacts
    
    OpsArtifacts --> PipInstall
    PipInstall --> Dependencies
    Dependencies --> QuestPackage
```

**Sources:** [.gitmodules:1-16](), [pyproject.toml:1-32]()

### Build Commands

The build process can be executed through automated scripts or manually for incremental development:

| Task | Command | Notes |
|------|---------|-------|
| Full setup | `bash setup.sh` | Initializes submodules, builds everything |
| Kernel build only | `bash scripts/build_kernels.sh` | Recompile CUDA kernels |
| Operator build only | `bash scripts/build_ops.sh` | Recompile Python bindings |
| Clean build | `rm -rf kernels/build quest/ops/build` | Remove build artifacts |
| Incremental kernel | `cd kernels/build && make -j` | Rebuild changed kernels only |
| Incremental ops | `cd quest/ops/build && make -j` | Rebuild changed bindings only |

### Build Targets

The kernel build system creates multiple CMake targets:

**Executable Targets:**
- `bench_append_paged_kv_cache` - NVBench benchmark for KV cache append operations
- `bench_qk_apply_rotary_in_place` - NVBench benchmark for RoPE operations
- `test_batch_decode` - GoogleTest unit tests for batch decoding

**Library Targets:**
- `quest_kernels` - Static library containing all CUDA kernels
- `_kernels` - Python extension module (from quest/ops build)

**Sources:** [.gitmodules:1-16]()

## Making Changes

Different types of contributions require modifications to different parts of the codebase. This section provides guidance on where and how to make common changes.

### Adding a New CUDA Kernel

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Header as "kernels/include/quest/kernel_name.cuh"
    participant Impl as "kernels/src/kernel_name.cu"
    participant CMake as "kernels/CMakeLists.txt"
    participant Binding as "quest/ops/csrc/bind_kernels.cpp"
    participant Python as "quest/ops/__init__.py"
    
    Dev->>Header: 1. Define kernel signature
    Note over Header: Add function declaration<br/>with CUDA launch params
    
    Dev->>Impl: 2. Implement kernel
    Note over Impl: Write __global__ function<br/>and host wrapper
    
    Dev->>CMake: 3. Add to build
    Note over CMake: Add kernel_name.cu to<br/>cuda_add_library or executable
    
    Dev->>Binding: 4. Create PyBind11 binding
    Note over Binding: Use py::module::def to<br/>expose kernel to Python
    
    Dev->>Python: 5. Import in Python
    Note over Python: Add wrapper function<br/>for torch.Tensor conversion
```

**Key Steps:**

1. **Create header file** in `kernels/include/quest/` with kernel declaration
2. **Implement kernel** in `kernels/src/` with CUDA code
3. **Update CMakeLists.txt** to include new source file in compilation
4. **Add PyBind11 binding** in `quest/ops/csrc/` to expose to Python
5. **Write Python wrapper** in `quest/ops/` for tensor handling
6. **Rebuild** using `bash scripts/build_kernels.sh && bash scripts/build_ops.sh`

**Sources:** [.gitmodules:1-16]()

### Modifying Model Integration

To modify Quest's integration with transformer models (e.g., adding support for a new model family or changing attention behavior):

**File Locations:**
- `quest/modeling_llama.py` - Llama model integration with `QuestLlamaForCausalLM`
- `quest/modeling_mistral.py` - Mistral model integration with `QuestMistralForCausalLM`
- `quest/modeling_flash_attn/` - Flash Attention 2 integration with Quest modifications

**Key Classes to Modify:**
- `QuestAttention` - Core attention mechanism with query-aware sparsity
- `QuestDecoderLayer` - Decoder layer wrapper
- `Quest*ForCausalLM` - Top-level model class

**Typical Modifications:**
1. Adjust token criticality estimation in `QuestAttention.forward()`
2. Change page selection logic in attention mechanism
3. Modify KV cache management in `update_kv_cache()`
4. Add configuration parameters to model initialization

After changes, test with `python example_demo.py` to verify functionality.

**Sources:** [pyproject.toml:9-28]()

### Extending Evaluation Framework

To add new evaluation tasks or benchmarks:

**Accuracy Evaluation:**
- Add dataset to `evaluation/pred_longbench.py` for LongBench-style tasks
- Create new prediction script following pattern of `pred_passkey.py` or `pred_ppl.py`
- Update configuration in `evaluation/config/dataset2prompt.json` and `evaluation/config/dataset2maxlen.json`

**Performance Benchmarking:**
- Add kernel benchmarks in `kernels/benchmarks/` using NVBench framework
- Create end-to-end benchmarks following pattern of `evaluation/bench_textgen.py`
- Add profiling configurations to `evaluation/profile_textgen.py`

**Sources:** [pyproject.toml:9-28]()

## Development Tools

### Build Scripts

Quest provides several convenience scripts for development:

| Script | Purpose |
|--------|---------|
| `setup.sh` | Initial setup: submodules, build, install |
| `scripts/build_kernels.sh` | Rebuild CUDA kernels only |
| `scripts/build_ops.sh` | Rebuild Python operators only |
| `build.sh` | Full rebuild of all components |

### Dependency Management

Quest uses a combination of Python dependencies (managed via `pip` and `pyproject.toml`) and C++ dependencies (managed via Git submodules). 

**Python Dependencies:**
Pinned versions in `pyproject.toml` ensure reproducibility:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.5.0 | PyTorch framework |
| `transformers` | 4.45.2 | HuggingFace models |
| `flash-attn` | 2.6.3 (implied) | Flash Attention 2 |
| `accelerate` | 1.0.1 | Model loading/distribution |
| `datasets` | 3.0.1 | Dataset management |
| `wandb` | 0.18.5 | Experiment tracking |

For complete dependency information, see [Dependencies](#7.1).

**C++ Dependencies (Git Submodules):**

| Submodule | Purpose | Location |
|-----------|---------|----------|
| `flashinfer` | Attention kernel baselines | `kernels/3rdparty/flashinfer/` |
| `raft` | GPU algorithm primitives | `kernels/3rdparty/raft/` |
| `pybind11` | Python-C++ bindings | `kernels/3rdparty/pybind/` |
| `googletest` | C++ unit testing | `kernels/3rdparty/googletest/` |
| `nvbench` | CUDA benchmarking | `kernels/3rdparty/nvbench/` |

**Sources:** [pyproject.toml:1-32](), [.gitmodules:1-16]()

### Testing Framework

Quest includes multiple testing levels:
- **Unit tests** for CUDA kernels using GoogleTest (see [Testing](#7.2))
- **Integration tests** for Python operators
- **End-to-end tests** for model inference

Run all tests with the testing framework detailed in [Testing](#7.2).

### Debugging

For debugging CUDA kernels:
1. Build with debug symbols: `cmake -DCMAKE_BUILD_TYPE=Debug`
2. Use `cuda-gdb` for kernel debugging
3. Enable CUDA error checking in code
4. Use NVBench profiling to identify performance bottlenecks

For debugging Python code:
1. Use `python -m pdb script.py` for interactive debugging
2. Add `import pdb; pdb.set_trace()` for breakpoints
3. Use PyTorch's profiler: `torch.profiler.profile()` (see [End-to-End Benchmarks](#6.2))

**Sources:** [.gitmodules:1-16]()

## Development Workflow

A typical development iteration follows this pattern:

```mermaid
flowchart LR
    subgraph "Development Cycle"
        Edit["1. Edit source code<br/>kernels/src/*.cu<br/>quest/*.py"]
        Build["2. Build changes<br/>make -j in build/"]
        UnitTest["3. Run unit tests<br/>test_batch_decode"]
        IntegTest["4. Run integration tests<br/>example_demo.py"]
        Benchmark["5. Profile performance<br/>bench_textgen.py"]
        Commit["6. Commit changes<br/>git commit"]
    end
    
    Edit --> Build
    Build --> UnitTest
    UnitTest --> IntegTest
    IntegTest --> Benchmark
    Benchmark --> Commit
    Commit -.->|next iteration| Edit
    
    Build -.->|build fails| Edit
    UnitTest -.->|test fails| Edit
    IntegTest -.->|accuracy issue| Edit
    Benchmark -.->|performance issue| Edit
```

**Best Practices:**

1. **Incremental builds**: Only rebuild changed components
2. **Test early**: Run unit tests after kernel changes
3. **Profile often**: Use benchmarks to catch performance regressions
4. **Version control**: Commit working states frequently
5. **Documentation**: Update docstrings and wiki pages with changes

**Sources:** [.gitmodules:1-16](), [pyproject.toml:1-32]()

## Code Style and Conventions

Quest follows standard conventions for C++/CUDA and Python code:

**C++/CUDA:**
- Use snake_case for functions and variables
- Use PascalCase for classes and structs
- Indent with 2 spaces
- Include header guards in all `.h`/`.cuh` files
- Document kernel parameters and launch configurations

**Python:**
- Follow PEP 8 style guidelines
- Use snake_case for functions and variables
- Use PascalCase for classes
- Indent with 4 spaces
- Type hints encouraged for function signatures
- Docstrings for public APIs

**Sources:** [pyproject.toml:1-32]()

## Next Steps

For detailed information on specific development topics:
- **Dependencies**: See [Dependencies](#7.1) for complete dependency management
- **Testing**: See [Testing](#7.2) for running and adding tests
- **Build System**: See [Build System](#3.4) for CMake configuration details
- **CUDA Kernels**: See [CUDA Kernels](#3.1) for kernel implementation details
- **Model Integration**: See [Model Integration](#3.2) for transformer integration

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive overview of Quest's dependencies, including Python packages, third-party libraries, build tools, and system requirements. Understanding these dependencies is essential for developers who wish to contribute to Quest or integrate it into their own projects.

For installation instructions, see [Installation](#1.1). For details on the build system that manages these dependencies, see [Build System](#3.4).

---

## Overview

Quest's dependencies can be categorized into four main groups:

1. **Runtime Dependencies**: Python packages required to run Quest
2. **Build Dependencies**: Tools required to compile CUDA kernels and PyBind11 extensions
3. **Third-Party Libraries**: External C++/CUDA libraries included as Git submodules
4. **System Requirements**: Hardware and software platform requirements

The dependency structure enables Quest to leverage high-performance CUDA kernels while maintaining a Python-based research interface compatible with the PyTorch and Hugging Face ecosystems.

---

## Dependency Architecture

The following diagram illustrates how Quest's dependencies interact across different layers:

```mermaid
graph TB
    subgraph "Python Runtime Layer"
        Quest["quest package"]
        PyTorch["torch 2.5.0"]
        Transformers["transformers 4.45.2"]
        FlashAttn["flash-attn 2.6.3"]
        Accelerate["accelerate 1.0.1"]
    end
    
    subgraph "Evaluation Dependencies"
        Datasets["datasets 3.0.1"]
        Wandb["wandb 0.18.5"]
        RougeScore["rouge_score 0.1.2"]
        Pandas["pandas 2.2.3"]
    end
    
    subgraph "Data Processing"
        SentencePiece["sentencepiece 0.2.0"]
        Jieba["jieba 0.42.1"]
        Fuzzywuzzy["fuzzywuzzy 0.18.0"]
        Zstandard["zstandard 0.23.0"]
    end
    
    subgraph "Visualization"
        Matplotlib["matplotlib 3.9.2"]
        Seaborn["seaborn 0.13.2"]
    end
    
    subgraph "Utility Libraries"
        Einops["einops 0.8.0"]
        Numpy["numpy 2.1.2"]
        Fastchat["fastchat 0.1.0"]
    end
    
    subgraph "Build Tools"
        CMake["CMake >= 3.26.4"]
        Ninja["ninja"]
        Packaging["packaging"]
    end
    
    subgraph "Third-Party C++/CUDA"
        FlashInfer["flashinfer<br/>kernels/3rdparty/flashinfer"]
        Raft["libraft<br/>kernels/3rdparty/raft"]
        PyBind["pybind11<br/>kernels/3rdparty/pybind"]
        GTest["googletest<br/>kernels/3rdparty/googletest"]
        NVBench["nvbench<br/>kernels/3rdparty/nvbench"]
    end
    
    subgraph "System Layer"
        CUDA["CUDA Toolkit 12.4"]
        Python["Python 3.10"]
    end
    
    Quest --> PyTorch
    Quest --> Transformers
    Quest --> FlashAttn
    Quest --> Accelerate
    Quest --> Einops
    Quest --> Numpy
    
    FlashAttn --> Ninja
    FlashAttn --> Packaging
    
    PyTorch --> CUDA
    FlashAttn --> CUDA
    
    CMake --> PyBind
    CMake --> FlashInfer
    CMake --> Raft
    CMake --> GTest
    CMake --> NVBench
    
    PyBind --> Quest
    FlashInfer --> Quest
    Raft --> Quest
    
    Python --> Quest
    Python --> PyTorch
```

**Sources:** [README.md:19-56](), [pyproject.toml:1-32](), [.gitmodules:1-16]()

---

## Runtime Dependencies

### Core PyTorch Ecosystem

Quest is built on top of the PyTorch deep learning framework and requires exact version alignment across the PyTorch family of packages.

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.5.0 | Core tensor operations, CUDA integration, autograd |
| `torchaudio` | 2.5.0 | Audio processing utilities (dependency compatibility) |
| `torchvision` | 0.20.0 | Vision utilities (dependency compatibility) |

These versions are pinned in [pyproject.toml:10-12]() to ensure compatibility with Quest's custom CUDA kernels and PyBind11 bindings. The PyTorch package provides the foundation for tensor operations and CUDA memory management used throughout Quest.

**Sources:** [pyproject.toml:10-12]()

### Hugging Face Libraries

Quest integrates with the Hugging Face ecosystem for model loading and tokenization:

| Package | Version | Purpose |
|---------|---------|---------|
| `transformers` | 4.45.2 | Model architectures, tokenizers, generation utilities |
| `accelerate` | 1.0.1 | Distributed training, mixed precision, device placement |
| `datasets` | 3.0.1 | Dataset loading and preprocessing for evaluation |

The `transformers` library provides the base `LlamaForCausalLM` and `MistralForCausalLM` implementations that Quest extends with query-aware sparsity. Quest's custom model classes in [quest/models/]() inherit from Hugging Face's architecture classes.

**Sources:** [pyproject.toml:13-16](), [README.md:106]()

### Attention Implementations

| Package | Version | Purpose |
|---------|---------|---------|
| `flash-attn` | 2.6.3 | Flash Attention 2 kernels for baseline attention computation |

Flash Attention 2 is a critical dependency that provides optimized attention kernels. Quest uses Flash Attention as a building block for computing attention on selected KV cache pages. Installation requires additional build tools:

```
pip install ninja packaging
pip install flash-attn==2.6.3 --no-build-isolation
```

The `--no-build-isolation` flag is required to properly link against the installed CUDA toolkit as documented in [README.md:34-35]().

**Sources:** [README.md:33-35](), [pyproject.toml:10-28]()

---

## Python Package Dependencies

### Tokenization and Text Processing

| Package | Version | Purpose |
|---------|---------|---------|
| `sentencepiece` | 0.2.0 | Subword tokenization for Llama models |
| `jieba` | 0.42.1 | Chinese text segmentation for multilingual evaluation |
| `fuzzywuzzy` | 0.18.0 | Fuzzy string matching for answer evaluation |
| `zstandard` | 0.23.0 | Compression for dataset storage |

These packages handle tokenization and text processing across different languages in Quest's evaluation framework.

**Sources:** [pyproject.toml:15-18,20-21]()

### Evaluation and Metrics

| Package | Version | Purpose |
|---------|---------|---------|
| `wandb` | 0.18.5 | Experiment tracking and logging |
| `rouge_score` | 0.1.2 | ROUGE metrics for summarization tasks |
| `fastchat` | 0.1.0 | Chat model utilities and prompt templates |

Quest uses these packages in its evaluation scripts for LongBench and other benchmarks. The `rouge_score` package is specifically used for measuring summarization quality in tasks like multi-news and GovReport.

**Sources:** [pyproject.toml:17,23,26]()

### Scientific Computing and Data Analysis

| Package | Version | Purpose |
|---------|---------|---------|
| `numpy` | 2.1.2 | Numerical computing, array operations |
| `pandas` | 2.2.3 | Data manipulation and CSV processing |
| `einops` | 0.8.0 | Tensor shape manipulation utilities |

The `einops` library is particularly important for Quest's attention mechanism, enabling clear and efficient tensor reshaping operations in the query-aware sparsity computations.

**Sources:** [pyproject.toml:24-25,27]()

### Visualization

| Package | Version | Purpose |
|---------|---------|---------|
| `matplotlib` | 3.9.2 | Basic plotting and visualization |
| `seaborn` | 0.13.2 | Statistical visualization |

These packages are used for generating performance plots and analysis visualizations in Quest's benchmarking scripts.

**Sources:** [pyproject.toml:19,22]()

---

## Build Dependencies

### CMake Build System

| Tool | Version | Purpose |
|------|---------|---------|
| CMake | ≥ 3.26.4 | Build system generator for CUDA kernels |

CMake is required to compile Quest's CUDA kernels and manage dependencies on third-party libraries. The minimum version 3.26.4 is specified in [README.md:38]() and can be installed via conda:

```
conda install cmake
```

CMake configurations are located in:
- [kernels/CMakeLists.txt](): Main kernel build configuration
- [quest/ops/CMakeLists.txt](): PyBind11 operator build configuration

**Sources:** [README.md:37-38]()

### Python Build Tools

| Tool | Version | Purpose |
|------|---------|---------|
| `ninja` | (latest) | Fast parallel build system for Flash Attention |
| `packaging` | (latest) | Python package metadata handling |

These tools are required specifically for building Flash Attention 2 as documented in [README.md:34]().

**Sources:** [README.md:34]()

---

## Third-Party Libraries

Quest includes five external libraries as Git submodules in [kernels/3rdparty/](). The following diagram shows the dependency relationships:

```mermaid
graph LR
    subgraph "Quest Source"
        KernelsSrc["kernels/src/<br/>CUDA implementations"]
        OpsSrc["quest/ops/csrc/<br/>PyBind11 bindings"]
    end
    
    subgraph "Third-Party Submodules"
        FlashInfer["flashinfer<br/>Attention kernel primitives"]
        Raft["raft<br/>GPU algorithms & utilities"]
        PyBind["pybind11<br/>C++/Python bindings"]
        GTest["googletest<br/>C++ unit testing"]
        NVBench["nvbench<br/>CUDA benchmarking"]
    end
    
    subgraph "Build Outputs"
        KernelBins["test_* & bench_*<br/>executables"]
        KernelsLib["_kernels.so<br/>Python extension"]
    end
    
    KernelsSrc --> FlashInfer
    KernelsSrc --> Raft
    KernelsSrc --> GTest
    KernelsSrc --> NVBench
    
    OpsSrc --> PyBind
    OpsSrc --> KernelsSrc
    
    KernelsSrc --> KernelBins
    OpsSrc --> KernelsLib
```

**Sources:** [.gitmodules:1-16](), [README.md:20-24]()

### FlashInfer

**Repository:** https://github.com/flashinfer-ai/flashinfer  
**Location:** [kernels/3rdparty/flashinfer]()  
**Purpose:** Performant and extensible kernel library for LLM serving

FlashInfer provides baseline attention kernel implementations that Quest uses as building blocks and performance comparison targets. The library offers optimized CUDA kernels for attention operations that Quest extends with query-aware page selection.

**Sources:** [.gitmodules:1-3](), [README.md:147]()

### libraft

**Repository:** https://github.com/rapidsai/raft  
**Location:** [kernels/3rdparty/raft]()  
**Purpose:** GPU-accelerated algorithms and primitives

libraft provides foundational GPU algorithms and utilities used by Quest's CUDA kernels. It must be built before compiling Quest kernels:

```
cd kernels/3rdparty/raft
./build.sh libraft
```

This build step is documented in [README.md:40-43]().

**Sources:** [.gitmodules:13-15](), [README.md:40-43]()

### pybind11

**Repository:** https://github.com/pybind/pybind11  
**Location:** [kernels/3rdparty/pybind]()  
**Purpose:** Python bindings for C++ code

pybind11 enables Quest to expose CUDA kernel operations as Python functions callable from PyTorch. The binding code in [quest/ops/csrc/]() uses pybind11 to create the `_kernels` Python extension module. For details on the binding implementation, see [PyTorch Extension](#3.3).

**Sources:** [.gitmodules:10-12]()

### GoogleTest

**Repository:** https://github.com/google/googletest  
**Location:** [kernels/3rdparty/googletest]()  
**Purpose:** C++ unit testing framework

GoogleTest provides the testing infrastructure for Quest's CUDA kernels. Unit tests in [kernels/src/test/]() use GoogleTest to verify kernel correctness against reference implementations. Example test executables include `test_batch_decode` as mentioned in [README.md:84]().

**Sources:** [.gitmodules:4-6](), [README.md:79-85]()

### NVBench

**Repository:** https://github.com/NVIDIA/nvbench  
**Location:** [kernels/3rdparty/nvbench]()  
**Purpose:** CUDA kernel benchmarking framework

NVBench provides systematic performance measurement for CUDA kernels. Benchmark executables in [kernels/src/bench/]() use NVBench to profile kernel throughput and latency. The benchmarks can be run with command-line arguments as shown in [README.md:92-95]().

**Sources:** [.gitmodules:7-9](), [README.md:79,92-96]()

---

## System Requirements

### CUDA Toolkit

| Component | Version | Purpose |
|-----------|---------|---------|
| CUDA | 12.4 | GPU programming, kernel compilation |

Quest requires NVIDIA CUDA toolkit for compiling and running GPU kernels. Version 12.4 is mentioned in [README.md:76]() for evaluation hardware. Environment variables must be configured as per CUDA installation guidelines referenced in [README.md:44]().

**Sources:** [README.md:44,76]()

### Python Runtime

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.10 | Language runtime |

Quest is developed and tested with Python 3.10. The conda environment setup in [README.md:27-28]() specifies this version:

```
conda create -yn quest python=3.10
conda activate quest
```

**Sources:** [README.md:27-28]()

### Hardware Requirements

Quest has been evaluated on:
- NVIDIA Ada6000 GPU
- NVIDIA RTX4090 GPU

as documented in [README.md:76](). These GPUs support the required CUDA compute capabilities for Quest's kernels.

**Sources:** [README.md:76]()

---

## Dependency Installation Order

The following diagram illustrates the correct installation sequence:

```mermaid
graph TD
    Start["Start Installation"]
    CloneRepo["1. Clone repository<br/>git clone --recurse-submodules"]
    CondaEnv["2. Create conda environment<br/>conda create -yn quest python=3.10"]
    InstallQuest["3. Install Quest package<br/>pip install -e ."]
    InstallFlash["4. Install Flash Attention<br/>pip install ninja packaging<br/>pip install flash-attn==2.6.3"]
    InstallCMake["5. Install CMake<br/>conda install cmake"]
    BuildRaft["6. Build libraft<br/>cd kernels/3rdparty/raft<br/>./build.sh libraft"]
    BuildKernels["7. Compile kernels (optional)<br/>cd kernels && mkdir build<br/>cmake .. && make -j"]
    BuildOps["8. Build PyBind operators<br/>cd quest/ops && bash setup.sh"]
    End["Quest Ready"]
    
    Start --> CloneRepo
    CloneRepo --> CondaEnv
    CondaEnv --> InstallQuest
    InstallQuest --> InstallFlash
    InstallFlash --> InstallCMake
    InstallCMake --> BuildRaft
    BuildRaft --> BuildKernels
    BuildKernels --> BuildOps
    BuildOps --> End
```

**Sources:** [README.md:19-56]()

---

## Dependency Management

### Git Submodules

Third-party libraries are managed as Git submodules to ensure version consistency. The submodule configuration is specified in [.gitmodules:1-16](). To initialize all submodules:

```
git clone --recurse-submodules https://github.com/mit-han-lab/quest
```

If the repository was cloned without `--recurse-submodules`, initialize submodules manually:

```
git submodule update --init --recursive
```

**Sources:** [README.md:20-24](), [.gitmodules:1-16]()

### Python Package Versions

All Python package versions are pinned in [pyproject.toml:9-28]() to ensure reproducible builds. The package uses setuptools as the build backend ([pyproject.toml:2-3]()). Installation via pip automatically resolves these dependencies:

```
pip install -e .
```

**Sources:** [pyproject.toml:1-32]()

---

## Summary Table

The following table summarizes all dependencies by category:

| Category | Component | Version | Installation Method |
|----------|-----------|---------|---------------------|
| **Runtime** | PyTorch | 2.5.0 | pip (via pyproject.toml) |
| | Transformers | 4.45.2 | pip (via pyproject.toml) |
| | Flash Attention | 2.6.3 | pip (manual) |
| **Build** | CMake | ≥3.26.4 | conda |
| | ninja | latest | pip |
| **3rd Party** | flashinfer | (submodule) | Git submodule |
| | libraft | (submodule) | Git submodule + build.sh |
| | pybind11 | (submodule) | Git submodule |
| | googletest | (submodule) | Git submodule |
| | nvbench | (submodule) | Git submodule |
| **System** | CUDA | 12.4 | System installation |
| | Python | 3.10 | conda |

**Sources:** [README.md:19-56](), [pyproject.toml:1-32](), [.gitmodules:1-16]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [kernels/CMakeLists.txt](kernels/CMakeLists.txt)
- [kernels/include/decode/decode_page.cuh](kernels/include/decode/decode_page.cuh)
- [quest/ops/CMakeLists.txt](quest/ops/CMakeLists.txt)

</details>



This page documents the testing infrastructure for Quest's CUDA kernels and Python operators. Testing ensures correctness of low-level kernel implementations and their Python bindings before they are used in inference pipelines.

**Scope:** This page covers unit tests and correctness verification. For accuracy evaluation on long-context benchmarks, see [Evaluation](#5). For performance profiling and throughput measurements, see [Benchmarking](#6).

## Overview

Quest's testing strategy operates at two levels:

1. **Kernel-level tests**: C++ unit tests using GoogleTest that verify CUDA kernel correctness by comparing outputs against reference implementations
2. **Operator-level tests**: Python tests using PyTest that validate the PyBind11 bindings and ensure correct integration with PyTorch tensors

All tests focus on functional correctness rather than performance. They validate mathematical properties such as:
- Correct KV cache appending in paged memory structures
- Accurate min/max metadata computation for token criticality estimation
- Proper RoPE (Rotary Position Embedding) application
- Correct page selection logic

**Sources:** [README.md:79-96]()

## Test Framework Architecture

```mermaid
graph TB
    subgraph "Kernel Tests (C++)"
        GTest["GoogleTest Framework"]
        TestBatchDecode["test_batch_decode"]
        TestPage["test_page"]
        TestMaxPossible["test_max_possible"]
        TestPrefill["test_prefill"]
    end
    
    subgraph "Python Tests"
        PyTest["PyTest Framework"]
        OpTests["quest/tests/*.py"]
    end
    
    subgraph "Test Targets"
        AppendDecode["AppendPagedKVCacheDecode"]
        AppendPrefill["AppendPagedKVCachePrefill"]
        RoPE["QKApplyRotaryInPlace"]
        PageStruct["paged_kv_t structure"]
        PyBindOps["_kernels module"]
    end
    
    subgraph "Reference Implementations"
        CPURef["CPU reference kernels"]
        TorchRef["PyTorch operations"]
    end
    
    GTest --> TestBatchDecode
    GTest --> TestPage
    GTest --> TestMaxPossible
    GTest --> TestPrefill
    
    TestBatchDecode --> AppendDecode
    TestPage --> PageStruct
    TestMaxPossible --> AppendDecode
    TestPrefill --> AppendPrefill
    
    PyTest --> OpTests
    OpTests --> PyBindOps
    PyBindOps --> AppendDecode
    PyBindOps --> AppendPrefill
    PyBindOps --> RoPE
    
    AppendDecode -.->|compare against| CPURef
    AppendPrefill -.->|compare against| CPURef
    PyBindOps -.->|compare against| TorchRef
```

**Diagram: Quest Testing Architecture**

The testing infrastructure uses GoogleTest for C++ kernel tests and PyTest for Python operator tests. Tests compare Quest's optimized implementations against reference CPU implementations or PyTorch operations to verify correctness.

**Sources:** [kernels/CMakeLists.txt:46-100](), [README.md:86-90]()

## Kernel Unit Tests

Quest implements five C++ test executables that verify CUDA kernel correctness using GoogleTest:

| Test Executable | Purpose | Primary Kernel Tested |
|----------------|---------|---------------------|
| `test_batch_decode` | Decode phase KV cache appending | `AppendPagedKVCacheDecodeKernel` |
| `test_page` | Page structure operations | `paged_kv_t` helpers |
| `test_max_possible` | Max attention score estimation | Criticality estimation |
| `test_prefill` | Prefill phase KV cache population | `AppendPagedKVCachePrefillKernel` |

### Test Configuration

Each test executable is built with the following configuration:

```
Compiler: gcc-11/g++-11
CUDA Standard: C++17
Include Paths:
  - kernels/include (Quest headers)
  - kernels/3rdparty/flashinfer/include (FlashInfer dependencies)
  - kernels/3rdparty/googletest/include (GoogleTest framework)
Link Libraries: gtest, gtest_main
```

**Sources:** [kernels/CMakeLists.txt:46-92]()

### Running Kernel Tests

To execute kernel unit tests, first compile the test executables (see [Build System](#3.4)), then run:

```bash
cd kernels/build
./test_batch_decode
./test_page
./test_max_possible
./test_prefill
```

Each test executable runs independently and outputs GoogleTest results showing passed/failed assertions. Tests validate:
- Correct memory access patterns in paged structures
- Accurate min/max metadata updates during append operations
- Proper handling of page boundaries and last page offsets
- Correct data layout for both HND and NHD tensor layouts

**Sources:** [README.md:82-85]()

### Test Coverage: AppendPagedKVCacheDecode

The `test_batch_decode` executable specifically validates the decode phase append kernel defined in [kernels/include/decode/decode_page.cuh:392-449](). This kernel:

1. Appends a single new token's K/V vectors to the last page of the KV cache
2. Updates min/max metadata in the `candidate_kv` structure for token criticality estimation
3. Handles page boundaries correctly when `last_page_len` indicates a full page

Test cases verify:
- Correct calculation of `page_iter` and `entry_idx` from sequence length
- Proper vectorized reduction for min/max computation using `vec_reduct<vec_size, true/false>`
- Accurate pointer arithmetic via `get_k_ptr()` and `get_v_ptr()` methods
- Consistency between `paged_kv` (actual cache) and `candidate_kv` (metadata)

**Sources:** [kernels/include/decode/decode_page.cuh:392-449]()

### Test Coverage: AppendPagedKVCachePrefill

The `test_prefill` executable validates the prefill phase append kernel defined in [kernels/include/decode/decode_page.cuh:465-562](). This kernel:

1. Appends multiple tokens (an entire prompt sequence) to the paged KV cache
2. Computes min/max metadata across all tokens within each page
3. Uses a 2D thread block structure with `bdy` controlling page stride

Test cases verify:
- Correct page offset calculation: `start_page_offset_bdx = append_start_seq / page_size + ty`
- Accurate candidate position mapping to metadata pages
- Proper initialization of `local_max` and `local_min` for new pages vs. existing pages
- Vectorized min/max reduction across all tokens in a page

**Sources:** [kernels/include/decode/decode_page.cuh:465-562]()

## Python Operator Tests

Quest uses PyTest to validate the Python bindings exposed through the `_kernels` module. These tests ensure correct integration between CUDA kernels and PyTorch tensors.

### Test Structure

```mermaid
graph LR
    subgraph "Test Execution"
        PyTest["pytest runner"]
        TestFiles["quest/tests/*.py"]
    end
    
    subgraph "_kernels Module"
        AppendDecodeOp["append_paged_kv_cache_decode()"]
        AppendPrefillOp["append_paged_kv_cache_prefill()"]
        RoPEOp["qk_apply_rotary_inplace()"]
    end
    
    subgraph "Validation"
        TorchOps["PyTorch reference ops"]
        TensorChecks["Tensor shape/dtype checks"]
        NumericalChecks["torch.allclose()"]
    end
    
    PyTest --> TestFiles
    TestFiles --> AppendDecodeOp
    TestFiles --> AppendPrefillOp
    TestFiles --> RoPEOp
    
    AppendDecodeOp --> TensorChecks
    AppendDecodeOp --> NumericalChecks
    AppendPrefillOp --> TensorChecks
    RoPEOp --> TorchOps
    
    TorchOps --> NumericalChecks
```

**Diagram: Python Test Flow**

Python tests invoke operators from the `_kernels` module and validate outputs against PyTorch reference implementations using numerical comparison (typically `torch.allclose()` with appropriate tolerances).

**Sources:** [README.md:86-90](), [quest/ops/CMakeLists.txt:38-45]()

### Running Python Tests

To execute PyTest tests:

```bash
cd quest/tests
PYTHONPATH=$PYTHONPATH:../../ pytest
```

The `PYTHONPATH` must include the repository root to locate the `quest` package and compiled `_kernels` extension module.

Tests validate:
- Correct tensor dimension handling (BSK_TORCH_CHECK enabled)
- Proper data type conversions between PyTorch and CUDA
- Accurate results compared to PyTorch reference implementations
- Memory safety when passing tensors between Python and C++

**Sources:** [README.md:86-90](), [quest/ops/CMakeLists.txt:40]()

### PyBind11 Operator Interface

The `_kernels` module is built as a PyBind11 extension in [quest/ops/csrc/]() and exposes C++ template instantiations to Python. The build configuration ensures:

```
Compiler: gcc-11/g++-11
CUDA Standard: C++17
Compile Definitions: -DBSK_TORCH_CHECK (enables tensor dimension verification)
Include Paths:
  - kernels/include (Quest CUDA headers)
  - kernels/3rdparty/flashinfer/include
  - kernels/3rdparty/pybind/include
Link Libraries: torch, torch_python, raft::raft, pybind11::module
```

The `BSK_TORCH_CHECK` definition enables runtime tensor dimension validation, catching shape mismatches early during test execution.

**Sources:** [quest/ops/CMakeLists.txt:1-45]()

## Test Output and Interpretation

### GoogleTest Output

Successful kernel tests produce output like:

```
[==========] Running X tests from Y test suites.
[----------] Global test environment set-up.
[----------] Z tests from TestSuiteName
[ RUN      ] TestSuiteName.TestCaseName
[       OK ] TestSuiteName.TestCaseName (N ms)
...
[==========] X tests from Y test suites ran. (T ms total)
[  PASSED  ] X tests.
```

Failed tests display assertion failures with file/line information and expected vs. actual values.

### PyTest Output

Successful PyTest runs show:

```
collected X items

quest/tests/test_file.py .....                                    [100%]

======================== X passed in Y.YYs ========================
```

Failed tests display Python tracebacks and assertion details, making it easy to identify which tensor dimensions or numerical values caused the failure.

## Test Data Generation

Tests generate synthetic data with controlled properties:

- **Random tensors**: Generated with specific seeds for reproducibility
- **Paged structures**: Created with known page sizes (typically 16 tokens/page) and sequence lengths
- **Edge cases**: Tests include boundary conditions like:
  - Last page with partial occupancy (`last_page_len < page_size`)
  - Single-token sequences
  - Maximum supported sequence lengths
  - Various batch sizes and head counts

This synthetic data approach ensures comprehensive coverage of kernel behavior across different input configurations without requiring real model weights or inference data.

## Continuous Integration Considerations

While Quest does not explicitly document CI pipelines in the provided files, the testing infrastructure supports automated validation:

1. **Fast execution**: Unit tests run in seconds, suitable for pre-commit hooks
2. **Deterministic results**: Fixed random seeds ensure reproducible failures
3. **Clear pass/fail signals**: Both GoogleTest and PyTest provide standard exit codes
4. **Modular test suites**: Individual test executables can run independently

To integrate with CI systems, developers can create shell scripts that:
- Build all test executables via CMake
- Execute each test binary sequentially
- Run PyTest with coverage reporting
- Aggregate results and fail on any test failure

**Sources:** [kernels/CMakeLists.txt:1-100]()

## Test Maintenance

When modifying Quest kernels or operators:

1. **Update affected tests**: Changes to kernel signatures require updating test instantiations
2. **Add new test cases**: New features should include corresponding test coverage
3. **Verify template instantiations**: CUDA template specializations must be explicitly instantiated and tested
4. **Check numeric tolerances**: FP16 operations may require relaxed `allclose()` tolerances compared to FP32

The test suite serves as both validation and documentation of expected kernel behavior, making it easier for contributors to understand the intended semantics of each operation.

---

**Key Files:**
- Kernel tests: [kernels/src/test/]()
- Kernel benchmarks: [kernels/src/bench/]()
- Python tests: [quest/tests/]()
- Kernel implementations: [kernels/include/decode/decode_page.cuh]()
- Build configuration: [kernels/CMakeLists.txt](), [quest/ops/CMakeLists.txt]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)

</details>



## Purpose and Scope

This section provides comprehensive reference documentation for the Quest framework. It serves as a technical reference for developers and researchers using or extending Quest, including:

- Supported model architectures and their configurations
- Complete configuration parameter reference
- Related research projects and their relationship to Quest
- Licensing information

For practical usage examples, see [Quick Start](#1.2) and [Usage](#4). For implementation details of specific components, see [Core Architecture](#2) and [Implementation Details](#3).

---

## Reference Organization

The reference documentation is organized into four subsections:

| Section | Title | Content |
|---------|-------|---------|
| [8.1](#8.1) | Supported Models | Model families (Llama-3.1, Mistral-v0.3, LongChat, Yarn) with context lengths and compatibility details |
| [8.2](#8.2) | Configuration Reference | Complete parameter documentation for `quest_init`, token_budget, page_size, chunk_size, and model settings |
| [8.3](#8.3) | Related Work | Projects and papers that Quest builds upon or compares against (H2O, TOVA, StreamingLLM, FlashInfer) |
| [8.4](#8.4) | License | MIT License terms and conditions |

---

## Configuration-to-Code Mapping

The following diagram illustrates how Quest's configuration parameters map to specific code entities and data structures throughout the codebase:

```mermaid
graph TB
    subgraph "Configuration Parameters"
        TokenBudget["token_budget<br/>(256-32768)"]
        PageSize["page_size<br/>(default: 16)"]
        ChunkSize["chunk_size<br/>(default: 16)"]
        ModelPath["model_path<br/>(HF model ID)"]
        MaxSeqLen["max_seq_len<br/>(context window)"]
    end
    
    subgraph "Python Layer"
        QuestInit["quest_init()"]
        QuestAttn["quest.models.QuestAttention"]
        GenerateFunc["model.generate()"]
    end
    
    subgraph "Data Structures"
        PagedKV["paged_kv_t<br/>kernels/include/paged_kv.cuh"]
        MinMaxMeta["min/max metadata<br/>per page"]
        CriticalityMap["page criticality scores"]
    end
    
    subgraph "CUDA Kernels"
        AppendDecode["AppendPagedKVCacheDecode<br/>kernels/src/append_paged_kv_kernel.cu"]
        AppendPrefill["AppendPagedKVCachePrefill<br/>kernels/src/append_paged_kv_kernel.cu"]
        RoPE["QKApplyRotaryInPlace<br/>kernels/src/rope_kernel.cu"]
    end
    
    subgraph "Evaluation Scripts"
        Passkey["scripts/passkey.sh"]
        LongBench["scripts/longbench.sh"]
        PPL["scripts/ppl_eval.sh"]
        BenchE2E["scripts/bench_efficiency_e2e.sh"]
    end
    
    TokenBudget --> QuestInit
    PageSize --> QuestInit
    ChunkSize --> QuestInit
    ModelPath --> QuestInit
    MaxSeqLen --> QuestInit
    
    QuestInit --> QuestAttn
    QuestAttn --> PagedKV
    QuestAttn --> CriticalityMap
    
    PagedKV --> AppendDecode
    PagedKV --> AppendPrefill
    PageSize --> PagedKV
    MinMaxMeta --> PagedKV
    
    TokenBudget --> CriticalityMap
    CriticalityMap --> AppendDecode
    
    QuestInit --> GenerateFunc
    GenerateFunc --> RoPE
    
    QuestInit -.->|"configured by"| Passkey
    QuestInit -.->|"configured by"| LongBench
    QuestInit -.->|"configured by"| PPL
    QuestInit -.->|"configured by"| BenchE2E
```

**Sources:** [README.md:1-156](), [kernels/include/paged_kv.cuh]() (referenced), [quest/models/QuestAttention.py]() (referenced)

---

## Model Support Architecture

The following diagram shows the supported model families and their integration points within the Quest codebase:

```mermaid
graph LR
    subgraph "Model Families"
        Llama31["Llama-3.1-8B-Instruct<br/>Llama-3.1-70B-Instruct<br/>(128K context)"]
        Mistral["Mistral-7B-Instruct-v0.3<br/>(32K context)"]
        LongChat["LongChat-7B-v1.5-32K<br/>(32K context)"]
        Yarn["Yarn-Llama-2-7B-128K<br/>(128K context)"]
    end
    
    subgraph "Model Implementation"
        LlamaModel["quest.models.llama.LlamaForCausalLM"]
        MistralModel["quest.models.mistral.MistralForCausalLM"]
        QuestAttnLlama["quest.models.llama.LlamaQuestAttention"]
        QuestAttnMistral["quest.models.mistral.MistralQuestAttention"]
    end
    
    subgraph "Base Components"
        HFTransform["transformers.LlamaForCausalLM<br/>transformers.MistralForCausalLM"]
        FlashAttn2["flash_attn.flash_attn_func"]
        QuestOps["quest.ops._kernels<br/>(PyBind extension)"]
    end
    
    subgraph "Configuration Files"
        M2P["configs/model2path.json"]
        M2L["configs/model2maxlen.json"]
        EvalConfig["evaluation scripts"]
    end
    
    Llama31 --> LlamaModel
    LongChat --> LlamaModel
    Yarn --> LlamaModel
    Mistral --> MistralModel
    
    LlamaModel --> QuestAttnLlama
    MistralModel --> QuestAttnMistral
    
    QuestAttnLlama --> FlashAttn2
    QuestAttnMistral --> FlashAttn2
    QuestAttnLlama --> QuestOps
    QuestAttnMistral --> QuestOps
    
    LlamaModel --> HFTransform
    MistralModel --> HFTransform
    
    M2P -.->|"maps model names"| LlamaModel
    M2P -.->|"maps model names"| MistralModel
    M2L -.->|"defines limits"| LlamaModel
    M2L -.->|"defines limits"| MistralModel
    
    EvalConfig -.->|"uses"| M2P
    EvalConfig -.->|"uses"| M2L
```

**Sources:** [README.md:9-10](), [README.md:58-59](), [quest/models/llama.py]() (referenced), [quest/models/mistral.py]() (referenced), [configs/]() (referenced from high-level diagrams)

---

## Related Projects and Dependencies

Quest builds upon and compares against several key projects in the long-context LLM inference ecosystem:

```mermaid
graph TB
    subgraph "Quest Components"
        QuestCore["Quest Framework<br/>query-aware sparsity"]
        QuestKernels["Quest CUDA Kernels<br/>kernels/src/"]
        QuestEval["Quest Evaluation<br/>evaluation/"]
    end
    
    subgraph "Baseline Methods"
        H2O["H2O<br/>Heavy-Hitter Oracle<br/>github.com/FMInference/H2O"]
        TOVA["TOVA<br/>Multi-State RNNs<br/>github.com/schwartz-lab-NLP/TOVA"]
        StreamingLLM["StreamingLLM<br/>Attention Sinks<br/>github.com/mit-han-lab/streaming-llm"]
    end
    
    subgraph "Infrastructure Libraries"
        FlashInfer["FlashInfer<br/>Kernel Library<br/>3rdparty/flashinfer"]
        FlashAttn["Flash Attention 2<br/>pip: flash-attn==2.6.3"]
        Raft["libraft<br/>GPU Algorithms<br/>3rdparty/raft"]
        PyBind["pybind11<br/>Python Bindings<br/>3rdparty/pybind"]
    end
    
    subgraph "Testing & Profiling"
        NVBench["NVBench<br/>CUDA Profiling<br/>3rdparty/nvbench"]
        GTest["googletest<br/>C++ Testing<br/>3rdparty/googletest"]
        PyTest["pytest<br/>Python Testing"]
    end
    
    subgraph "Evaluation Frameworks"
        LMEval["lm_eval<br/>Perplexity & Zero-shot<br/>EleutherAI/lm-evaluation-harness"]
        LongBenchData["LongBench Dataset"]
        PG19["PG-19 Dataset"]
    end
    
    QuestCore --> QuestKernels
    QuestCore --> QuestEval
    
    QuestKernels --> FlashInfer
    QuestKernels --> Raft
    QuestKernels --> PyBind
    
    QuestCore --> FlashAttn
    
    QuestKernels --> NVBench
    QuestKernels --> GTest
    QuestCore --> PyTest
    
    QuestEval --> LMEval
    QuestEval --> LongBenchData
    QuestEval --> PG19
    
    QuestEval -.->|"compares against"| H2O
    QuestEval -.->|"compares against"| TOVA
    QuestEval -.->|"compares against"| StreamingLLM
    
    QuestEval -.->|"uses FlashInfer<br/>as baseline"| FlashInfer
```

**Sources:** [README.md:145-156](), [kernels/3rdparty/]() (referenced), [quest/ops/3rdparty/]() (referenced)

---

## Evaluation Scripts Reference

Quest provides a comprehensive suite of evaluation scripts for accuracy and efficiency testing:

| Script | Purpose | Configuration | Output |
|--------|---------|---------------|--------|
| `scripts/passkey.sh` | Passkey retrieval evaluation | Token budget, depth ratio, model | Accuracy at various context depths |
| `scripts/longbench.sh` | LongBench benchmark suite | 6 tasks, 5 configurations | Accuracy scores per task |
| `scripts/ppl_eval.sh` | PG-19 perplexity evaluation | Sliding window, sequence length | Perplexity metric |
| `scripts/bench_efficiency_e2e.sh` | End-to-end efficiency | Token budget sweep | Latency, throughput |
| `scripts/bench_kernels.sh` | Kernel-level performance | Page budget, sequence length | Kernel timing |
| `scripts/example_textgen.py` | Interactive text generation | Custom prompts | Generated text |
| `scripts/example_demo.py` | TUI comparison demo | Multiple backends | Side-by-side comparison |

**Sources:** [README.md:58-126]()

---

## Kernel and Operator Reference

The following table maps high-level operations to their CUDA kernel implementations and Python bindings:

| Operation | CUDA Kernel | Python Binding | Test File | Benchmark File |
|-----------|-------------|----------------|-----------|----------------|
| Append KV (Decode) | `AppendPagedKVCacheDecode` | `quest.ops._kernels.append_paged_kv_decode` | `kernels/src/test/test_batch_decode.cu` | `kernels/src/bench/bench_batch_decode.cu` |
| Append KV (Prefill) | `AppendPagedKVCachePrefill` | `quest.ops._kernels.append_paged_kv_prefill` | `kernels/src/test/test_batch_prefill.cu` | `kernels/src/bench/bench_batch_prefill.cu` |
| RoPE (Decode) | `QKApplyRotaryInPlace` | `quest.ops._kernels.apply_rope` | `kernels/src/test/test_rope_kernel.cu` | `kernels/src/bench/bench_rope_kernel.cu` |
| RoPE (Prefill) | `QKApplyRotaryInPlace` | `quest.ops._kernels.apply_rope_prefill` | `kernels/src/test/test_rope_kernel.cu` | `kernels/src/bench/bench_rope_kernel.cu` |

**Usage Pattern:**
```python
# Python operator usage (referenced from quest.models.QuestAttention)
from quest.ops import _kernels

# Decode phase
_kernels.append_paged_kv_decode(
    k_tensor, v_tensor, paged_kv, 
    page_indices, page_budget
)

# Prefill phase
_kernels.append_paged_kv_prefill(
    k_tensor, v_tensor, paged_kv,
    sequence_lengths
)
```

**Sources:** [README.md:79-96](), [kernels/src/test/]() (referenced), [kernels/src/bench/]() (referenced), [quest/ops/csrc/]() (referenced)

---

## Citation and Paper

Quest is described in the following research paper:

**Title:** Quest: Query-Aware Sparsity for Efficient Long-Context LLM Inference

**Authors:** Jiaming Tang, Yilong Zhao, Kan Zhu, Guangxuan Xiao, Baris Kasikci, Song Han

**Year:** 2024

**ArXiv:** [2406.10774](https://arxiv.org/abs/2406.10774)

**BibTeX:**
```bibtex
@misc{tang2024quest,
      title={Quest: Query-Aware Sparsity for Efficient Long-Context LLM Inference}, 
      author={Jiaming Tang and Yilong Zhao and Kan Zhu and Guangxuan Xiao and Baris Kasikci and Song Han},
      year={2024},
      eprint={2406.10774},
      archivePrefix={arXiv},
      primaryClass={cs.CL}
}
```

**Additional Materials:**
- Paper: [https://arxiv.org/abs/2406.10774](https://arxiv.org/abs/2406.10774)
- Poster: [assets/quest_poster.pdf]()
- Slides: [assets/quest_slides.pdf]()

**Sources:** [README.md:3](), [README.md:134-143]()

---

## Quick Reference: Common Operations

### Initializing Quest

```python
from quest import quest_init

# Initialize Quest with specific token budget
model = quest_init(
    model_path="meta-llama/Meta-Llama-3.1-8B-Instruct",
    token_budget=2048,      # Controls KV cache sparsity
    page_size=16,           # Tokens per page
    chunk_size=16,          # RoPE processing chunk size
    device="cuda"
)
```

### Running Evaluations

```bash
# Passkey retrieval
bash scripts/passkey.sh

# LongBench accuracy
bash scripts/longbench.sh

# Perplexity on PG-19
bash scripts/ppl_eval.sh

# End-to-end efficiency
bash scripts/bench_efficiency_e2e.sh
```

### Building Kernels

```bash
# Build CUDA kernels
cd kernels && mkdir build && cd build
cmake .. && make -j

# Build Python operators
cd quest/ops && bash setup.sh

# Test kernel correctness
cd kernels/build && ./test_batch_decode

# Benchmark kernel performance
cd kernels/build && ./bench_batch_decode -a seqlen=4096
```

**Sources:** [README.md:19-56](), [README.md:58-73](), [README.md:76-96]()

---

## See Also

- [Supported Models](#8.1) - Complete list of supported model families and their specifications
- [Configuration Reference](#8.2) - Detailed parameter documentation and tuning guidelines
- [Related Work](#8.3) - In-depth comparison with H2O, TOVA, StreamingLLM, and other methods
- [License](#8.4) - Full MIT License text and usage terms

---

# Page: Supported Models

# Supported Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [evaluation/LongBench/config/model2path.json](evaluation/LongBench/config/model2path.json)

</details>



This document lists the model families and specific model variants that Quest supports for efficient long-context inference. It provides the HuggingFace model identifiers, context window lengths, and configuration details for each supported model.

For information about how to configure these models for evaluation, see [Model Configuration](#4.3). For details on how Quest integrates with these models, see [Model Integration](#3.2).

## Overview

Quest provides optimized attention implementations for long-context transformer models, with primary support for the **Llama** and **Mistral** model architectures. The framework has been extensively tested on models with context windows ranging from 4K to 128K tokens. Quest's query-aware sparsity mechanism is architecture-agnostic and can be applied to any decoder-only transformer model that uses standard self-attention.

The implementation leverages HuggingFace Transformers as the base framework and extends specific model classes with Quest attention components. Models are accessed through their HuggingFace identifiers and can be loaded with standard `AutoModelForCausalLM` interfaces enhanced with Quest's KV cache management.

**Sources:** [README.md:9-18]()

## Supported Model Families

### Model Architecture Support

Quest officially supports the following model architectures:

- **Llama/Llama-2/Llama-3.1**: Complete support including GQA (Grouped Query Attention)
- **Mistral**: Full support for Mistral-v0.3 architecture
- **LongChat**: Extended Llama-2 variants with long context capabilities
- **Yarn**: RoPE-extended models for ultra-long contexts

The primary supported architectures are **Llama** and **Mistral**, as Quest's attention mechanism is implemented in `quest.models.llama.modeling_llama` and `quest.models.mistral.modeling_mistral`. These implementations modify the standard HuggingFace attention layers to incorporate Quest's query-aware sparsity.

**Sources:** [README.md:9-10](), [README.md:130-131]()

## Model Configuration Mapping

The following diagram illustrates how Quest maps model identifiers to their HuggingFace paths through configuration files:

```mermaid
graph TB
    subgraph "Configuration Layer"
        M2P["model2path.json<br/>Maps model IDs to HF paths"]
        M2L["model2maxlen.json<br/>Defines context limits"]
    end
    
    subgraph "Model Identifiers"
        Llama2["llama2-7b-chat-4k"]
        LongChat["longchat-v1.5-7b-32k"]
        Yarn["Yarn-Llama-2-7b-128k"]
        Mistral["Mistral-7B-Instruct-v0.3"]
        Llama31["Meta-Llama-3.1-8B-Instruct"]
        Vicuna["vicuna-v1.5-7b-16k"]
        XGen["xgen-7b-8k"]
        InternLM["internlm-7b-8k"]
        ChatGLM2["chatglm2-6b-32k"]
        ChatGLM3["chatglm3-6b-32k"]
    end
    
    subgraph "HuggingFace Repository Paths"
        HF1["meta-llama/Llama-2-7b-chat-hf"]
        HF2["lmsys/longchat-7b-v1.5-32k"]
        HF3["NousResearch/Yarn-Llama-2-7b-128k"]
        HF4["mistralai/Mistral-7B-Instruct-v0.3"]
        HF5["meta-llama/Llama-3.1-8B-Instruct"]
        HF6["lmsys/vicuna-7b-v1.5-16k"]
        HF7["Salesforce/xgen-7b-8k-inst"]
        HF8["internlm/internlm-chat-7b-8k"]
        HF9["THUDM/chatglm2-6b-32k"]
        HF10["THUDM/chatglm3-6b-32k"]
    end
    
    M2P --> Llama2 --> HF1
    M2P --> LongChat --> HF2
    M2P --> Yarn --> HF3
    M2P --> Mistral --> HF4
    M2P --> Llama31 --> HF5
    M2P --> Vicuna --> HF6
    M2P --> XGen --> HF7
    M2P --> InternLM --> HF8
    M2P --> ChatGLM2 --> HF9
    M2P --> ChatGLM3 --> HF10
    
    M2L -.-> Llama2
    M2L -.-> LongChat
    M2L -.-> Yarn
    M2L -.-> Mistral
    M2L -.-> Llama31
```

**Sources:** [evaluation/LongBench/config/model2path.json:1-12]()

## Detailed Model Specifications

The following table provides comprehensive specifications for all supported models:

| Model Identifier | HuggingFace Path | Architecture | Context Length | Parameters | Tested in Paper |
|-----------------|------------------|--------------|----------------|------------|----------------|
| `llama2-7b-chat-4k` | `meta-llama/Llama-2-7b-chat-hf` | Llama-2 | 4,096 | 7B | Yes |
| `longchat-v1.5-7b-32k` | `lmsys/longchat-7b-v1.5-32k` | Llama-2 | 32,768 | 7B | **Primary** |
| `Yarn-Llama-2-7b-128k` | `NousResearch/Yarn-Llama-2-7b-128k` | Llama-2 + Yarn | 128,000 | 7B | **Primary** |
| `Meta-Llama-3.1-8B-Instruct` | `meta-llama/Llama-3.1-8B-Instruct` | Llama-3.1 | 128,000 | 8B | Yes |
| `Mistral-7B-Instruct-v0.3` | `mistralai/Mistral-7B-Instruct-v0.3` | Mistral-v0.3 | 32,768 | 7B | Yes |
| `vicuna-v1.5-7b-16k` | `lmsys/vicuna-7b-v1.5-16k` | Llama-2 | 16,384 | 7B | No |
| `xgen-7b-8k` | `Salesforce/xgen-7b-8k-inst` | Custom | 8,192 | 7B | No |
| `internlm-7b-8k` | `internlm/internlm-chat-7b-8k` | InternLM | 8,192 | 7B | No |
| `chatglm2-6b-32k` | `THUDM/chatglm2-6b-32k` | ChatGLM2 | 32,768 | 6B | No |
| `chatglm3-6b-32k` | `THUDM/chatglm3-6b-32k` | ChatGLM3 | 32,768 | 6B | No |

**Note:** Models marked as "Primary" were the main evaluation targets in the Quest paper. Models with "Yes" in the "Tested in Paper" column have published results. The context lengths listed are the maximum supported by each model's positional encoding scheme.

**Sources:** [evaluation/LongBench/config/model2path.json:1-12](), [README.md:58-59]()

## Primary Evaluation Models

Quest's accuracy and efficiency evaluations in the paper focus on two primary models:

### LongChat-7B-v1.5-32K

- **HuggingFace Path:** `lmsys/longchat-7b-v1.5-32k`
- **Architecture:** Fine-tuned Llama-2-7B with extended context
- **Context Window:** 32,768 tokens
- **Key Features:**
  - Instruction-tuned variant
  - Extended context through fine-tuning on long sequences
  - Used in LongBench and Passkey evaluations
  - Demonstrates Quest's effectiveness on practical long-context tasks

### Yarn-Llama-2-7B-128K

- **HuggingFace Path:** `NousResearch/Yarn-Llama-2-7b-128k`
- **Architecture:** Llama-2-7B with Yarn RoPE extension
- **Context Window:** 128,000 tokens
- **Key Features:**
  - Ultra-long context capability through RoPE frequency scaling
  - Tests Quest's scalability to extreme sequence lengths
  - Used in perplexity and LongBench-E evaluations
  - Validates query-aware sparsity at 128K context

**Sources:** [README.md:58-59]()

## Model Family Architecture Support

The following diagram shows Quest's architecture-specific implementations:

```mermaid
graph TB
    subgraph "Quest Model Integration"
        QuestBase["Quest Base Classes<br/>quest/models/"]
        QuestLlama["QuestLlamaForCausalLM<br/>quest/models/llama/modeling_llama.py"]
        QuestMistral["QuestMistralForCausalLM<br/>quest/models/mistral/modeling_mistral.py"]
        QuestAttn["QuestAttention<br/>Core query-aware attention"]
    end
    
    subgraph "HuggingFace Base Models"
        HFLlama["LlamaForCausalLM<br/>transformers.models.llama"]
        HFMistral["MistralForCausalLM<br/>transformers.models.mistral"]
    end
    
    subgraph "Supported Model Variants"
        LlamaModels["Llama-2-7B<br/>Llama-3.1-8B<br/>LongChat-7B<br/>Vicuna-7B<br/>Yarn-Llama-2"]
        MistralModels["Mistral-7B-v0.3"]
    end
    
    HFLlama --> QuestLlama
    HFMistral --> QuestMistral
    QuestAttn --> QuestLlama
    QuestAttn --> QuestMistral
    
    QuestLlama --> LlamaModels
    QuestMistral --> MistralModels
    
    QuestBase --> QuestLlama
    QuestBase --> QuestMistral
```

**Sources:** [README.md:106-107]()

## Grouped Query Attention (GQA) Support

Quest fully supports **Grouped Query Attention (GQA)**, which is used in several modern models:

- **Llama-3.1-8B-Instruct**: Uses GQA for efficient attention computation
- **Mistral-7B-Instruct-v0.3**: Implements GQA with 8 key-value heads

GQA support was added as part of Quest's development roadmap and enables efficient processing of models that share key-value heads across multiple query heads. This is particularly important for newer model architectures that use GQA to reduce memory consumption while maintaining quality.

**Sources:** [README.md:130-131]()

## Loading Models with Quest

Models are loaded using Quest's extended model classes, which maintain compatibility with HuggingFace's AutoModel interface:

```python
from quest.models.llama import LlamaForCausalLM
from transformers import AutoTokenizer

# Load model with Quest support
model_path = "lmsys/longchat-7b-v1.5-32k"
model = LlamaForCausalLM.from_pretrained(
    model_path,
    torch_dtype=torch.float16,
    device_map="cuda"
)

# Initialize Quest attention
from quest import quest_init
quest_init(model, token_budget=2048)
```

The `quest_init` function configures the model's attention layers to use Quest's query-aware sparsity mechanism. The `token_budget` parameter controls the number of critical tokens to retain in the KV cache.

**Sources:** [README.md:119-126]()

## Model Configuration Files

Quest uses JSON configuration files to manage model paths and properties:

### model2path.json

Located at [evaluation/LongBench/config/model2path.json](), this file maps short model identifiers to HuggingFace repository paths. Evaluation scripts use these identifiers to load models consistently across different benchmarks.

Example structure:
```json
{
    "longchat-v1.5-7b-32k": "lmsys/longchat-7b-v1.5-32k",
    "Meta-Llama-3.1-8B-Instruct": "meta-llama/Llama-3.1-8B-Instruct"
}
```

### model2maxlen.json

This configuration file defines the maximum context length for each model, which is used to set appropriate sequence length limits during evaluation and inference. The context lengths match each model's positional encoding capabilities.

**Sources:** [evaluation/LongBench/config/model2path.json:1-12]()

## Context Length Capabilities

The following diagram illustrates the range of context lengths supported by Quest across different model families:

```mermaid
graph LR
    subgraph "Short Context: 4K-8K"
        SC["llama2-7b-chat-4k: 4K<br/>xgen-7b-8k: 8K<br/>internlm-7b-8k: 8K"]
    end
    
    subgraph "Medium Context: 16K-32K"
        MC["vicuna-v1.5-7b-16k: 16K<br/>longchat-v1.5-7b-32k: 32K<br/>Mistral-7B-Instruct-v0.3: 32K<br/>chatglm2-6b-32k: 32K<br/>chatglm3-6b-32k: 32K"]
    end
    
    subgraph "Long Context: 128K+"
        LC["Yarn-Llama-2-7b-128k: 128K<br/>Meta-Llama-3.1-8B-Instruct: 128K"]
    end
    
    SC --> MC
    MC --> LC
```

Quest's query-aware sparsity mechanism becomes increasingly beneficial as context length increases. The efficiency gains are most pronounced with ultra-long context models (128K+), where selective KV cache loading provides up to 7.03× attention speedup.

**Sources:** [README.md:17-18](), [evaluation/LongBench/config/model2path.json:1-12]()

## Model Requirements and Compatibility

### Architecture Requirements

For a model to be compatible with Quest:

1. **Decoder-only transformer architecture**: Quest is designed for autoregressive generation
2. **Standard self-attention mechanism**: Models must use query-key-value attention
3. **Rotary Position Embeddings (RoPE)**: Required for Quest's positional encoding support
4. **Compatible KV cache structure**: Models must support paged KV cache management

### Implementation Coverage

Quest provides complete implementations for:

- **Llama family models** via `quest.models.llama.modeling_llama`
- **Mistral family models** via `quest.models.mistral.modeling_mistral`

Other model architectures listed in configuration files (XGen, InternLM, ChatGLM) are supported for evaluation but may require additional integration work for optimal Quest performance.

**Sources:** [README.md:106-107]()

## Adding Support for New Models

To add Quest support for a new model architecture:

1. Create a new model module under `quest/models/<architecture>/`
2. Extend the base HuggingFace model class (e.g., `GPTNeoXForCausalLM`)
3. Replace the attention layer with Quest's attention implementation
4. Register the model in Quest's model registry
5. Add configuration entries to `model2path.json` and `model2maxlen.json`
6. Test with Quest's evaluation framework

The existing Llama and Mistral implementations serve as reference templates for adding new architectures.

**Sources:** [README.md:106-107]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/LongBench/config/model2maxlen.json](evaluation/LongBench/config/model2maxlen.json)
- [evaluation/LongBench/config/model2path.json](evaluation/LongBench/config/model2path.json)

</details>



This document provides a complete reference for all configuration parameters used in Quest, including Quest initialization settings, model configurations, dataset settings, and runtime parameters. This reference is intended for users who need detailed control over Quest's behavior and for developers extending the framework.

For practical usage examples of these configurations, see [Text Generation](#4.1). For information about specific supported models and their characteristics, see [Supported Models](#8.1).

---

## Overview

Quest configuration operates at multiple levels:

1. **Quest Initialization Parameters** - Core Quest-specific settings that control query-aware sparsity behavior
2. **Model Configuration Files** - JSON mappings for model paths and context length limits
3. **Dataset Configuration Files** - Prompt templates and generation limits for evaluation tasks
4. **Generation Parameters** - Standard text generation settings (temperature, top-p, etc.)
5. **System Configuration** - Device placement, precision, and memory management

---

## Quest Initialization Parameters

Quest models are initialized with the `quest_init()` method after loading a standard Hugging Face model. This function configures the query-aware sparsity mechanism and memory management parameters.

### Parameter Reference Table

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `token_budget` | `int` | Required | Maximum number of tokens to load from KV cache per attention computation. Controls the memory-accuracy tradeoff. |
| `chunk_size` | `int` | `16` | Number of tokens processed together during prefill phase. Must align with `page_size`. |
| `page_size` | `int` | `16` | Number of tokens stored in each KV cache page. Granularity for page selection. |
| `device` | `str` or `torch.device` | `None` | Device placement for Quest operations. Defaults to model's device. |

### token_budget Configuration

The `token_budget` parameter is the primary control for Quest's query-aware sparsity. It determines how many KV cache tokens are attended to during each decode step.

```mermaid
graph LR
    subgraph "token_budget Values"
        TB256["token_budget=256<br/>Aggressive sparsity"]
        TB1K["token_budget=1024<br/>Balanced"]
        TB2K["token_budget=2048<br/>Conservative"]
        TB32K["token_budget=32768<br/>≈ Full attention"]
    end
    
    subgraph "Performance Characteristics"
        Speed["Generation Speed<br/>↑ Higher"]
        Memory["Memory Bandwidth<br/>↓ Lower"]
        Accuracy["Accuracy<br/>Task-dependent"]
    end
    
    subgraph "Use Cases"
        LowBudget["Long documents<br/>Simple QA"]
        MedBudget["Multi-hop reasoning<br/>Summarization"]
        HighBudget["Complex reasoning<br/>Code generation"]
    end
    
    TB256 --> Speed
    TB256 --> Memory
    TB1K --> MedBudget
    TB2K --> HighBudget
    TB32K --> Accuracy
    LowBudget --> TB256
    MedBudget --> TB1K
    HighBudget --> TB2K
```

**Sources:** [quest/modeling_llama.py:182-215](), [quest/modeling_mistral.py:179-212]()

### chunk_size and page_size

These parameters control memory granularity and must be coordinated:

- `page_size`: Defines the atomic unit for KV cache page selection. Standard value is 16 tokens.
- `chunk_size`: Controls batching during prefill. Should match `page_size` for optimal performance.

**Relationship:** `chunk_size` must equal `page_size` to ensure proper alignment between prefill chunking and decode-time page selection.

```mermaid
graph TB
    subgraph "Memory Layout"
        Page0["Page 0<br/>Tokens 0-15"]
        Page1["Page 1<br/>Tokens 16-31"]
        Page2["Page 2<br/>Tokens 32-47"]
        PageN["Page N<br/>Tokens N*16 to N*16+15"]
    end
    
    subgraph "Prefill Processing"
        Chunk0["Chunk 0<br/>chunk_size=16"]
        Chunk1["Chunk 1<br/>chunk_size=16"]
        Chunk2["Chunk 2<br/>chunk_size=16"]
    end
    
    subgraph "Decode Selection"
        Select["Select K pages<br/>K = token_budget / page_size"]
        Metadata["Min/Max metadata<br/>per page"]
    end
    
    Chunk0 --> Page0
    Chunk1 --> Page1
    Chunk2 --> Page2
    
    Page0 --> Metadata
    Page1 --> Metadata
    Page2 --> Metadata
    PageN --> Metadata
    
    Metadata --> Select
```

**Sources:** [quest/modeling_llama.py:182-215](), [kernels/include/paged_kv.cuh:22-35]()

---

## Model Configuration Files

Quest's evaluation framework uses JSON configuration files to manage model paths and context length limits. These files are located in `evaluation/LongBench/config/`.

### model2path.json

Maps human-readable model identifiers to Hugging Face model paths.

```mermaid
graph LR
    subgraph "Model Identifiers"
        LLama2["llama2-7b-chat-4k"]
        LLama31["Meta-Llama-3.1-8B-Instruct"]
        Mistral["Mistral-7B-Instruct-v0.3"]
        LongChat["longchat-v1.5-7b-32k"]
    end
    
    subgraph "HuggingFace Paths"
        LLama2Path["meta-llama/Llama-2-7b-chat-hf"]
        LLama31Path["meta-llama/Llama-3.1-8B-Instruct"]
        MistralPath["mistralai/Mistral-7B-Instruct-v0.3"]
        LongChatPath["lmsys/longchat-7b-v1.5-32k"]
    end
    
    LLama2 --> LLama2Path
    LLama31 --> LLama31Path
    Mistral --> MistralPath
    LongChat --> LongChatPath
```

**Structure:**
```json
{
  "model-identifier": "huggingface/model-path"
}
```

**Supported Models:**

| Identifier | HuggingFace Path | Family |
|------------|------------------|--------|
| `llama2-7b-chat-4k` | `meta-llama/Llama-2-7b-chat-hf` | Llama 2 |
| `Meta-Llama-3.1-8B-Instruct` | `meta-llama/Llama-3.1-8B-Instruct` | Llama 3.1 |
| `Mistral-7B-Instruct-v0.3` | `mistralai/Mistral-7B-Instruct-v0.3` | Mistral |
| `longchat-v1.5-7b-32k` | `lmsys/longchat-7b-v1.5-32k` | LongChat |
| `vicuna-v1.5-7b-16k` | `lmsys/vicuna-7b-v1.5-16k` | Vicuna |
| `xgen-7b-8k` | `Salesforce/xgen-7b-8k-inst` | XGen |
| `internlm-7b-8k` | `internlm/internlm-chat-7b-8k` | InternLM |
| `chatglm2-6b-32k` | `THUDM/chatglm2-6b-32k` | ChatGLM |
| `chatglm3-6b-32k` | `THUDM/chatglm3-6b-32k` | ChatGLM |

**Sources:** [evaluation/LongBench/config/model2path.json:1-13]()

### model2maxlen.json

Specifies maximum sequence length for each model during evaluation. Values are set slightly below the model's true context limit to account for prompt overhead and generation tokens.

```json
{
  "model-identifier": max_sequence_length_in_tokens
}
```

**Configuration Values:**

| Model | Max Length | True Context | Buffer |
|-------|------------|--------------|--------|
| `llama2-7b-chat-4k` | 3,500 | 4,096 | 596 tokens |
| `longchat-v1.5-7b-32k` | 31,500 | 32,768 | 1,268 tokens |
| `Mistral-7B-Instruct-v0.3` | 31,500 | 32,768 | 1,268 tokens |
| `Meta-Llama-3.1-8B-Instruct` | 1,047,500 | 1,048,576 | 1,076 tokens |
| `xgen-7b-8k` | 7,500 | 8,192 | 692 tokens |
| `vicuna-v1.5-7b-16k` | 15,500 | 16,384 | 884 tokens |

**Buffer Calculation:** The buffer accounts for:
- System prompt tokens
- Task-specific instructions
- Generated output tokens (typically 200-500)
- Safety margin for tokenization variations

**Sources:** [evaluation/LongBench/config/model2maxlen.json:1-13]()

---

## Dataset Configuration Files

Evaluation scripts use dataset configuration files to manage prompts and generation limits across different benchmarks.

### dataset2prompt.json

Defines prompt templates for each LongBench task. Templates use placeholders that are filled with task-specific content.

**Structure:**
```json
{
  "dataset_name": "Prompt template with {placeholder} fields"
}
```

**Common LongBench Tasks:**

| Dataset | Task Type | Prompt Structure |
|---------|-----------|------------------|
| `qasper` | Single-doc QA | Question answering from scientific papers |
| `narrativeqa` | Single-doc QA | Questions about books and movie scripts |
| `hotpotqa` | Multi-doc QA | Multi-hop reasoning across documents |
| `2wikimqa` | Multi-doc QA | Wikipedia-based multi-hop questions |
| `multifieldqa_en` | Single-doc QA | Long-form QA across domains |
| `gov_report` | Summarization | Government report summarization |

**Sources:** [evaluation/LongBench/config/dataset2prompt.json]()

### dataset2maxlen.json

Specifies maximum generation length for each task. Controls the `max_new_tokens` parameter during evaluation.

**Typical Values:**

| Task Type | Max Tokens | Rationale |
|-----------|------------|-----------|
| Single-doc QA | 64-128 | Short factual answers |
| Multi-doc QA | 128-256 | May require longer explanations |
| Summarization | 256-512 | Longer outputs needed |
| Few-shot learning | 32-64 | Classification-style tasks |

**Sources:** [evaluation/LongBench/config/dataset2maxlen.json]()

---

## Configuration Flow in Evaluation Pipeline

The following diagram shows how configuration files are loaded and used during LongBench evaluation:

```mermaid
graph TB
    subgraph "Configuration Files"
        M2P["model2path.json<br/>Model ID → HF path"]
        M2L["model2maxlen.json<br/>Model ID → max_len"]
        D2P["dataset2prompt.json<br/>Dataset → prompt"]
        D2L["dataset2maxlen.json<br/>Dataset → max_gen"]
    end
    
    subgraph "pred.py Evaluation Script"
        ParseArgs["parse_args()<br/>--model, --token_budget"]
        LoadModel["load_model()<br/>AutoModelForCausalLM"]
        QuestInit["model.quest_init()<br/>Apply token_budget"]
        LoadData["load_dataset()<br/>Dataset specific"]
        BuildPrompt["build_prompt()<br/>Use dataset2prompt"]
        Generate["model.generate()<br/>Use dataset2maxlen"]
    end
    
    subgraph "Runtime Configuration"
        TokenBudget["token_budget parameter<br/>256, 512, 1024, 2048"]
        MaxContext["Truncate input to<br/>model2maxlen"]
        MaxGen["Limit output to<br/>dataset2maxlen"]
    end
    
    M2P --> LoadModel
    M2L --> MaxContext
    D2P --> BuildPrompt
    D2L --> MaxGen
    
    ParseArgs --> TokenBudget
    LoadModel --> QuestInit
    TokenBudget --> QuestInit
    LoadData --> BuildPrompt
    BuildPrompt --> Generate
    MaxContext --> BuildPrompt
    MaxGen --> Generate
```

**Sources:** [evaluation/LongBench/pred.py:1-200](), [evaluation/pred.py:1-150]()

---

## Generation Parameters

Standard text generation parameters used across Quest's evaluation and demo scripts.

### Core Generation Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_new_tokens` | `int` | Task-specific | Maximum tokens to generate. Set per-task via `dataset2maxlen.json`. |
| `temperature` | `float` | `0.0` | Sampling temperature. 0.0 = greedy decoding (deterministic). |
| `top_p` | `float` | `1.0` | Nucleus sampling threshold. 1.0 = no filtering. |
| `top_k` | `int` | `None` | Top-k sampling. `None` = disabled. |
| `do_sample` | `bool` | `False` | Enable sampling vs greedy decoding. |
| `num_beams` | `int` | `1` | Beam search width. 1 = no beam search. |

### Evaluation-Specific Settings

```mermaid
graph TB
    subgraph "Evaluation Modes"
        LongBench["LongBench Tasks<br/>temperature=0.0<br/>greedy decoding"]
        Passkey["Passkey Retrieval<br/>temperature=0.0<br/>exact matching"]
        PPL["Perplexity Eval<br/>No generation<br/>loss computation only"]
    end
    
    subgraph "Generation Configuration"
        Greedy["Greedy Decoding<br/>do_sample=False<br/>Deterministic output"]
        Sampled["Sampling<br/>do_sample=True<br/>temperature > 0"]
    end
    
    subgraph "Output Control"
        MaxTokens["max_new_tokens<br/>from dataset2maxlen"]
        StopTokens["Stop on EOS token<br/>or max_new_tokens"]
    end
    
    LongBench --> Greedy
    Passkey --> Greedy
    Greedy --> MaxTokens
    MaxTokens --> StopTokens
```

**Sources:** [evaluation/LongBench/pred.py:100-150](), [evaluation/passkey_retrieval.py:50-100]()

### Demo Configuration

The interactive demo (`example_demo.py`) provides additional configuration options:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `max_length` | `120000` | Maximum total sequence length (context + generation) |
| `temperature` | `0.6` | Moderate sampling for diverse outputs |
| `top_p` | `0.9` | Nucleus sampling for quality |
| `do_sample` | `True` | Enable sampling for interactive use |

**Sources:** [example_demo.py:1-200]()

---

## System and Runtime Configuration

### Device Configuration

Quest automatically detects and uses the model's device placement:

```python
# Device is inherited from base model
model = AutoModelForCausalLM.from_pretrained(
    model_path,
    torch_dtype=torch.float16,  # Precision configuration
    device_map="auto"            # Automatic device placement
)

# Quest initialization uses same device
model.quest_init(token_budget=1024)  # No device param needed
```

### Precision Settings

| Dtype | Use Case | Memory | Speed |
|-------|----------|--------|-------|
| `torch.float16` | Standard inference | 50% of FP32 | ~2x faster |
| `torch.bfloat16` | Stability-critical | 50% of FP32 | ~2x faster |
| `torch.float32` | Debug/verification | Baseline | Baseline |

**Recommendation:** Use `torch.float16` for all Quest operations. The framework is tested and optimized for FP16 precision.

### Memory Management

Quest manages KV cache memory through page-based allocation:

- **Page Size:** 16 tokens (configurable via `page_size`)
- **Total Pages:** Dynamically allocated up to context limit
- **Active Pages:** Limited by `token_budget / page_size`

**Memory Usage Calculation:**
```
per_page_memory = page_size × hidden_dim × num_layers × 2 (K+V) × 2 bytes (FP16)
total_pages = context_length / page_size
active_memory = (token_budget / page_size) × per_page_memory
```

**Sources:** [quest/modeling_llama.py:182-215](), [kernels/include/paged_kv.cuh:22-35]()

---

## Environment Variables

Quest respects standard PyTorch and CUDA environment variables:

| Variable | Purpose | Example |
|----------|---------|---------|
| `CUDA_VISIBLE_DEVICES` | GPU selection | `CUDA_VISIBLE_DEVICES=0,1` |
| `TOKENIZERS_PARALLELISM` | Tokenizer threading | `TOKENIZERS_PARALLELISM=false` |
| `PYTORCH_CUDA_ALLOC_CONF` | CUDA memory config | `max_split_size_mb=512` |

---

## Configuration Examples

### Example 1: Aggressive Sparsity for Speed

```python
# Ultra-low memory, maximum speed
model.quest_init(
    token_budget=256,    # Only 256 tokens attended per step
    chunk_size=16,
    page_size=16
)
# Use case: Simple QA on very long documents (100K+ tokens)
# Trade-off: May miss subtle context dependencies
```

### Example 2: Balanced Configuration

```python
# Recommended for most tasks
model.quest_init(
    token_budget=1024,   # Good accuracy/speed balance
    chunk_size=16,
    page_size=16
)
# Use case: Multi-hop reasoning, summarization
# Trade-off: Small accuracy drop vs full attention
```

### Example 3: Near-Full Attention

```python
# Maximum accuracy, minimal sparsity
model.quest_init(
    token_budget=32768,  # Attend to 32K tokens
    chunk_size=16,
    page_size=16
)
# Use case: Verification against full attention baseline
# Trade-off: Higher memory bandwidth, slower generation
```

**Sources:** [example_demo.py:1-200](), [evaluation/LongBench/pred.py:1-200]()

---

## Summary Table: All Configuration Parameters

| Category | Parameter | Type | Default | Range/Values | Affects |
|----------|-----------|------|---------|--------------|---------|
| **Quest Init** | `token_budget` | int | Required | 256-32768 | Memory, speed, accuracy |
| | `chunk_size` | int | 16 | 16 | Prefill batching |
| | `page_size` | int | 16 | 16 | Page granularity |
| | `device` | str/device | Model device | Any CUDA device | Computation device |
| **Model Config** | Model identifier | str | Required | See model2path.json | Model selection |
| | Max context | int | Model-specific | See model2maxlen.json | Input truncation |
| **Dataset Config** | Prompt template | str | Task-specific | See dataset2prompt.json | Input formatting |
| | Max generation | int | Task-specific | See dataset2maxlen.json | Output length |
| **Generation** | `temperature` | float | 0.0 | 0.0-2.0 | Sampling randomness |
| | `top_p` | float | 1.0 | 0.0-1.0 | Nucleus sampling |
| | `do_sample` | bool | False | True/False | Sampling vs greedy |
| **System** | `torch_dtype` | dtype | float16 | FP16/BF16/FP32 | Precision |
| | `device_map` | str | "auto" | "auto"/specific | Device placement |

**Sources:** All configuration files and model implementation files referenced throughout this document.

---

# Page: Related Work

# Related Work

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)

</details>



## Purpose and Scope

This page documents the research papers, frameworks, and libraries that relate to Quest's query-aware sparsity approach for efficient long-context LLM inference. It covers alternative attention optimization techniques (H2O, TOVA, StreamingLLM), the libraries Quest builds upon (FlashInfer, NVBench), and evaluation frameworks (lm_eval). For information about Quest's specific implementation details, see [Core Architecture](#2). For benchmarking methodologies, see [Benchmarking](#6).

## Overview of Related Approaches

Quest builds upon and differentiates itself from several key approaches to efficient long-context inference:

### Attention Optimization Techniques

#### H2O: Heavy-Hitter Oracle

H2O identifies and retains "heavy hitter" tokens that contribute most to attention outputs based on accumulated attention scores across all queries. Unlike Quest, H2O uses a query-agnostic approach that selects the same subset of tokens regardless of the current query vector.

**Key Difference from Quest**: Quest computes token criticality dynamically for each query by leveraging min/max key statistics per page, enabling query-aware selection. H2O accumulates attention scores over time, making selections that are averaged across all past queries.

**Integration in Quest**: The evaluation framework uses FlashInfer kernels to simulate H2O's performance characteristics for baseline comparisons [scripts/bench_kernels.sh:1-50]().

#### TOVA: Transformers as Multi-State RNNs

TOVA treats transformers as recurrent models with multiple hidden states, maintaining a fixed-size state across time steps. It focuses on theoretical formulations of attention as a recurrent process.

**Key Difference from Quest**: TOVA employs a fundamentally different architectural paradigm, while Quest maintains the transformer architecture and optimizes attention computation through selective KV cache loading.

**Integration in Quest**: Similar to H2O, TOVA's performance is estimated using FlashInfer for qualitative baseline analysis [README.md:113-115]().

#### StreamingLLM: Attention Sinks

StreamingLLM identifies "attention sink" tokens (typically initial tokens) that consistently receive high attention weights. It maintains a fixed-size cache by keeping these sink tokens plus a sliding window of recent tokens.

**Key Difference from Quest**: StreamingLLM uses a static strategy (initial tokens + recent window), while Quest dynamically selects pages based on current query characteristics. StreamingLLM is optimized for streaming scenarios, while Quest targets variable-length long-context inference.

**Code Adaptation**: Quest adapts code snippets from StreamingLLM's implementation [README.md:146]().

### Comparison of Sparsity Strategies

```mermaid
graph TB
    subgraph "Token Selection Strategies"
        QA["Quest<br/>Query-Aware Selection"]
        H2O["H2O<br/>Accumulated Scores"]
        TOVA["TOVA<br/>Fixed State Size"]
        Stream["StreamingLLM<br/>Sinks + Window"]
    end
    
    subgraph "Selection Criteria"
        QAC["Min/Max Key Statistics<br/>Per Query Vector"]
        H2OC["Cumulative Attention<br/>Across All Queries"]
        TOVAC["Recurrent State<br/>Compression"]
        StreamC["Position-Based<br/>Initial + Recent"]
    end
    
    subgraph "Memory Access Pattern"
        QAMEM["Page-Granular<br/>Dynamic Loading"]
        H2OMEM["Token-Level<br/>Static Selection"]
        TOVAMEM["Fixed State<br/>Sequential Update"]
        StreamMEM["Window-Based<br/>FIFO Eviction"]
    end
    
    QA --> QAC
    H2O --> H2OC
    TOVA --> TOVAC
    Stream --> StreamC
    
    QAC --> QAMEM
    H2OC --> H2OMEM
    TOVAC --> TOVAMEM
    StreamC --> StreamMEM
    
    style QA fill:#f9f,stroke:#333,stroke-width:3px
```

**Sources**: [README.md:14-17](), [README.md:145-156]()

## Implementation Dependencies

Quest leverages several high-performance libraries and frameworks in its implementation:

### FlashInfer: Kernel Foundation

FlashInfer is a performant and extensible kernel library for LLM serving that provides optimized attention implementations. Quest's CUDA kernels are implemented based on FlashInfer's primitives.

**Usage in Quest**:
- Base implementation for attention kernels [README.md:147]()
- Baseline for kernel performance comparisons [scripts/bench_kernels.sh]()
- Used to estimate H2O and TOVA performance [README.md:113-115]()
- Included as Git submodule at `kernels/3rdparty/flashinfer`

**Integration Points**:
```mermaid
graph LR
    subgraph "FlashInfer Components"
        FI_Attn["FlashInfer<br/>Attention Kernels"]
        FI_Cache["FlashInfer<br/>Page Management"]
    end
    
    subgraph "Quest Extensions"
        Quest_Decode["AppendPagedKVCacheDecode"]
        Quest_Prefill["AppendPagedKVCachePrefill"]
        Quest_Select["Page Selection Logic"]
    end
    
    subgraph "Quest Operators"
        PyBind_Ops["_kernels.so<br/>Python Extension"]
    end
    
    FI_Attn -.->|"baseline implementation"| Quest_Decode
    FI_Attn -.->|"baseline implementation"| Quest_Prefill
    FI_Cache -.->|"page structure"| Quest_Select
    
    Quest_Decode --> PyBind_Ops
    Quest_Prefill --> PyBind_Ops
    Quest_Select --> PyBind_Ops
```

**Sources**: [README.md:147](), [README.md:113-115]()

### NVBench: Performance Profiling

NVBench is NVIDIA's benchmarking framework for CUDA applications, used to measure kernel performance characteristics.

**Usage in Quest**:
- Kernel performance evaluation in `kernels/src/bench/` directory [README.md:79]()
- Throughput and latency measurements [README.md:92-96]()
- Included as Git submodule at `kernels/3rdparty/nvbench`

**Example Usage**:
```bash
cd kernels/build
./bench_batch_decode -a seqlen=4096 -a page_budget=[64,512]
```

**Sources**: [README.md:147](), [README.md:92-96]()

### lm_eval: Evaluation Harness

The Language Model Evaluation Harness provides standardized evaluation metrics for language models.

**Usage in Quest**:
- Perplexity evaluation on PG-19 dataset [scripts/ppl_eval.sh]()
- Zero-shot accuracy measurements [README.md:145]()
- Integration for LongBench evaluation framework

**Sources**: [README.md:145]()

### Punica: Code Snippets

Punica is a framework for multi-tenant LLM serving. Quest adapts specific code snippets from Punica's implementation.

**Usage in Quest**:
- Code snippet adaptations in implementation [README.md:146]()
- Specific adapted components not explicitly documented in README

**Sources**: [README.md:146]()

## Dependency Architecture

```mermaid
graph TB
    subgraph "External Libraries"
        FlashInfer["flashinfer<br/>kernels/3rdparty/flashinfer"]
        NVBench["nvbench<br/>kernels/3rdparty/nvbench"]
        Raft["libraft<br/>kernels/3rdparty/raft"]
        PyBind["pybind11<br/>kernels/3rdparty/pybind"]
        GTest["googletest<br/>kernels/3rdparty/googletest"]
    end
    
    subgraph "Python Libraries"
        LMEval["lm_eval<br/>EleutherAI/lm-evaluation-harness"]
        Transformers["transformers==4.45.2"]
        FlashAttn["flash-attn==2.6.3"]
    end
    
    subgraph "Quest Kernels"
        KernelSrc["kernels/src/<br/>CUDA implementations"]
        KernelBench["kernels/src/bench/<br/>NVBench tests"]
        KernelTest["kernels/src/test/<br/>Unit tests"]
    end
    
    subgraph "Quest Python"
        QuestOps["quest/ops/<br/>PyBind operators"]
        QuestModels["quest/models/<br/>Model integration"]
        QuestEval["evaluation/<br/>Benchmark scripts"]
    end
    
    FlashInfer -.->|"kernel baseline"| KernelSrc
    NVBench --> KernelBench
    GTest --> KernelTest
    Raft --> KernelSrc
    
    PyBind --> QuestOps
    KernelSrc --> QuestOps
    
    QuestOps --> QuestModels
    Transformers --> QuestModels
    FlashAttn --> QuestModels
    
    LMEval --> QuestEval
    QuestModels --> QuestEval
```

**Sources**: [README.md:145-147](), [README.md:19-56]()

## Technical Comparison

The following table summarizes how Quest compares to related approaches across key dimensions:

| Approach | Selection Strategy | Granularity | Query Awareness | Memory Pattern | Use Case |
|----------|-------------------|-------------|-----------------|----------------|----------|
| **Quest** | Min/Max key statistics | Page-level (16 tokens) | Dynamic per query | Page-granular selective loading | Long-context inference |
| **H2O** | Accumulated attention scores | Token-level | Static (query-agnostic) | Token-level eviction | General inference |
| **TOVA** | Recurrent state compression | Fixed state size | State-based | Sequential state update | Streaming/RNN-like |
| **StreamingLLM** | Position-based (sinks + window) | Token-level | Static (position-based) | FIFO with attention sinks | Streaming generation |
| **FlashInfer** | Full attention | N/A | Full attention | Optimized full computation | Baseline/serving |

**Sources**: [README.md:14-17](), [README.md:145-156]()

## Performance Comparisons

Quest's evaluation framework includes comparative benchmarks against related approaches:

### Qualitative Baseline Analysis

The script [scripts/bench_kernels.sh]() uses FlashInfer to estimate performance of H2O and TOVA, reproducing results shown in Figure 11 of the paper [README.md:113-115]().

**Methodology**:
- FlashInfer kernels simulate different token retention strategies
- Measures kernel-level throughput for various page budgets
- Compares against Quest's query-aware selection

### End-to-End Speedup

Quest achieves up to 2.23× end-to-end speedup with negligible accuracy loss [README.md:102](), demonstrating advantages over:
- Full cache approaches (standard transformers)
- Query-agnostic methods (H2O, TOVA)
- Static window approaches (StreamingLLM)

The script [scripts/bench_efficiency_e2e.sh]() reproduces these comparisons [README.md:108-111]().

**Sources**: [README.md:102-115](), [scripts/bench_kernels.sh](), [scripts/bench_efficiency_e2e.sh]()

## Build Dependencies and Submodules

Quest manages external dependencies through Git submodules located in `kernels/3rdparty/`:

| Library | Path | Purpose | Version/Commit |
|---------|------|---------|----------------|
| flashinfer | `kernels/3rdparty/flashinfer` | Kernel baseline implementation | Submodule |
| nvbench | `kernels/3rdparty/nvbench` | CUDA kernel benchmarking | Submodule |
| libraft | `kernels/3rdparty/raft` | GPU algorithms (requires build) | Submodule |
| pybind11 | `kernels/3rdparty/pybind` | Python-C++ bindings | Submodule |
| googletest | `kernels/3rdparty/googletest` | C++ unit testing | Submodule |

**Initialization**:
```bash
git clone --recurse-submodules https://github.com/mit-han-lab/quest
```

**libraft Build Requirement**:
```bash
cd kernels/3rdparty/raft
./build.sh libraft
```

**Sources**: [README.md:20-43]()

## Citation and Academic Reference

Quest is published as an academic paper available on arXiv:

**Paper**: [Quest: Query-Aware Sparsity for Efficient Long-Context LLM Inference](https://arxiv.org/abs/2406.10774)

**Citation** [README.md:135-142]():
```bibtex
@misc{tang2024quest,
      title={Quest: Query-Aware Sparsity for Efficient Long-Context LLM Inference}, 
      author={Jiaming Tang and Yilong Zhao and Kan Zhu and Guangxuan Xiao and Baris Kasikci and Song Han},
      year={2024},
      eprint={2406.10774},
      archivePrefix={arXiv},
      primaryClass={cs.CL}
}
```

**Additional Materials**:
- Poster: `assets/quest_poster.pdf` [README.md:3]()
- Slides: `assets/quest_slides.pdf` [README.md:3]()

**Sources**: [README.md:3](), [README.md:135-142]()

## Related Project Links

The following projects are acknowledged in Quest's documentation:

### Research Frameworks

- **H2O**: [Heavy-Hitter Oracle for Efficient Generative Inference of Large Language Models](https://github.com/FMInference/H2O) [README.md:150]()
- **TOVA**: [Transformers are Multi-State RNNs](https://github.com/schwartz-lab-NLP/TOVA) [README.md:152]()
- **StreamingLLM**: [Efficient Streaming Language Models with Attention Sinks](https://github.com/mit-han-lab/streaming-llm) [README.md:154]()

### Implementation Libraries

- **FlashInfer**: [Performant and extensible kernel library for LLM serving](https://github.com/flashinfer-ai/flashinfer) [README.md:147]()
- **NVBench**: [NVIDIA CUDA benchmarking framework](https://github.com/NVIDIA/nvbench) [README.md:147]()
- **lm_eval**: [Language Model Evaluation Harness](https://github.com/EleutherAI/lm-evaluation-harness) [README.md:145]()
- **Punica**: [Multi-tenant LLM serving framework](https://github.com/punica-ai/punica) [README.md:146]()

### Related MIT Han Lab Projects

- **AWQ**: [Activation-aware Weight Quantization for LLM Compression and Acceleration](https://github.com/mit-han-lab/llm-awq/) [README.md:156]()

**Sources**: [README.md:145-156]()

## Integration with Related Work

```mermaid
graph TB
    subgraph "Quest Implementation"
        QuestCore["Quest Core<br/>Query-Aware Sparsity"]
        QuestKernels["Quest CUDA Kernels<br/>kernels/src/"]
        QuestPython["Quest Python API<br/>quest/models/"]
    end
    
    subgraph "Adapted Code"
        StreamCode["StreamingLLM<br/>Code Snippets"]
        PunicaCode["Punica<br/>Code Snippets"]
    end
    
    subgraph "Baseline Implementations"
        H2OSim["H2O Simulation<br/>via FlashInfer"]
        TOVASim["TOVA Simulation<br/>via FlashInfer"]
    end
    
    subgraph "Foundation Libraries"
        FILib["FlashInfer<br/>Kernel Primitives"]
        NVLib["NVBench<br/>Profiling"]
        LMLib["lm_eval<br/>Evaluation"]
    end
    
    StreamCode -.->|"adapted"| QuestPython
    PunicaCode -.->|"adapted"| QuestPython
    
    FILib -->|"base implementation"| QuestKernels
    FILib -->|"simulate baselines"| H2OSim
    FILib -->|"simulate baselines"| TOVASim
    
    NVLib -->|"profile"| QuestKernels
    LMLib -->|"evaluate"| QuestPython
    
    QuestKernels --> QuestCore
    QuestPython --> QuestCore
    
    H2OSim -.->|"compare against"| QuestCore
    TOVASim -.->|"compare against"| QuestCore
```

**Sources**: [README.md:145-156]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms for Quest and explains how they apply to users, contributors, and derived works. Quest is released under the MIT License, a permissive open-source license that allows free use, modification, and distribution.

For information about third-party dependencies and their versions, see [Dependencies](#7.1). For academic citations, see [Related Work](#8.3).

## Overview

Quest is licensed under the **MIT License**, as specified in [LICENSE:1-22](). This is a permissive license that grants broad rights to use, modify, and distribute the software with minimal restrictions.

**Copyright Holder**: MIT HAN Lab (2024)

**License Type**: Permissive open-source

**Key Characteristics**:
- Commercial use permitted
- Modification and distribution permitted
- Private use permitted
- No warranty provided
- No liability assumed

Sources: [LICENSE:1-22]()

## License Terms

### Permissions Granted

The MIT License explicitly permits:

| Permission | Description |
|------------|-------------|
| **Commercial Use** | Use Quest in commercial products and services without royalties |
| **Modification** | Modify the source code for any purpose |
| **Distribution** | Share original or modified versions with others |
| **Private Use** | Use Quest internally without distribution requirements |
| **Sublicensing** | Incorporate Quest into projects under different licenses |

### Requirements

The license imposes minimal requirements:

1. **Copyright Notice**: Include "Copyright (c) 2024 MIT HAN Lab" in all copies
2. **License Inclusion**: Include the full license text from [LICENSE:1-22]() in all copies or substantial portions

### Disclaimers

The license includes standard disclaimers:

- **No Warranty**: Software provided "as is" without any warranty
- **No Liability**: Authors not liable for damages arising from software use

Sources: [LICENSE:1-22]()

## Component Coverage

### Quest Original Code

The MIT License applies to all original Quest implementations:

```mermaid
graph TB
    subgraph "MIT Licensed Components"
        ModelingCode["quest/modeling_llama.py<br/>quest/modeling_mistral.py<br/>Quest Attention Implementation"]
        KernelCode["kernels/src/*.cu<br/>CUDA Kernels<br/>AppendPagedKV, RoPE"]
        BindingCode["quest/ops/csrc/*.cpp<br/>PyBind11 Bindings<br/>_kernels module"]
        EvalCode["evaluation/*.py<br/>Benchmark Scripts<br/>LongBench, Passkey, PPL"]
        BuildCode["CMakeLists.txt<br/>pyproject.toml<br/>setup.sh<br/>Build System"]
        ConfigCode["quest/configs/*.json<br/>Configuration Files<br/>model2path, dataset2prompt"]
    end
    
    subgraph "License Application"
        Users["Users"]
        Researchers["Researchers"]
        Companies["Commercial Users"]
        Modifiers["Contributors/Modifiers"]
    end
    
    ModelingCode --> Users
    KernelCode --> Users
    BindingCode --> Users
    EvalCode --> Researchers
    BuildCode --> Modifiers
    ConfigCode --> Users
    
    Users -.->|"must include"| CopyrightNotice["Copyright Notice"]
    Users -.->|"must include"| LicenseText["License Text"]
```

Sources: [LICENSE:1-22]()

### Third-Party Dependencies

Quest depends on several external libraries, each with compatible permissive licenses:

| Dependency | Location | License | Purpose |
|------------|----------|---------|---------|
| PyTorch | pip (torch 2.5.0) | BSD-3-Clause | Deep learning framework |
| Transformers | pip (transformers 4.45.2) | Apache 2.0 | Model implementations |
| Flash Attention 2 | pip (flash-attn 2.6.3) | BSD-3-Clause | Attention optimization |
| libraft | [3rdparty/raft]() | Apache 2.0 | GPU algorithms (optional) |
| FlashInfer | [3rdparty/flashinfer]() | Apache 2.0 | Attention primitives (optional) |
| PyBind11 | [3rdparty/pybind]() | BSD-3-Clause | C++/Python bindings |
| GoogleTest | [3rdparty/googletest]() | BSD-3-Clause | C++ unit testing |
| NVBench | [3rdparty/nvbench]() | Apache 2.0 | CUDA benchmarking |

**License Compatibility**: All third-party dependencies use permissive licenses (BSD or Apache 2.0) that are fully compatible with Quest's MIT License.

Sources: [LICENSE:1-22]()

## Usage Scenarios

### Academic Research

Quest may be freely used in academic settings:

```
✓ Use Quest in research projects
✓ Modify Quest for experiments
✓ Share modified versions with collaborators
✓ Publish results using Quest
✓ Include Quest in open-source research software
```

**Required**:
- Include copyright notice and license in code distributions
- Cite Quest paper in publications (optional but recommended)

**Not Required**:
- Sharing modifications
- Contributing changes back to Quest
- Using the same license for your research code

### Commercial Applications

Quest may be integrated into commercial products without restrictions:

```
✓ Deploy Quest in production inference services
✓ Optimize Quest for specific hardware
✓ Integrate Quest into proprietary software
✓ Sell products incorporating Quest
✓ Offer Quest as part of paid services
```

**Required**:
- Include copyright notice and license text in distributions
- Preserve copyright information in source code

**Not Required**:
- Royalty payments
- Revenue sharing
- Open-sourcing your commercial product
- Contributing improvements back to Quest

### Distribution and Modification

```mermaid
graph LR
    subgraph "Original Quest"
        QuestSource["Quest Source Code<br/>github.com/mit-han-lab/Quest"]
        QuestLicense["LICENSE file<br/>MIT License"]
    end
    
    subgraph "Your Modifications"
        ModifiedQuest["Modified Quest<br/>Your Changes"]
        YourLicense["Your License Choice<br/>MIT, Apache 2.0, GPL, etc."]
    end
    
    subgraph "Distribution Requirements"
        CopyNotice["Copyright Notice<br/>Copyright (c) 2024 MIT HAN Lab"]
        LicenseFile["License Text<br/>Full MIT License"]
        Optional["Optional:<br/>Document changes<br/>Contribution guidelines"]
    end
    
    QuestSource --> ModifiedQuest
    QuestLicense --> ModifiedQuest
    
    ModifiedQuest --> CopyNotice
    ModifiedQuest --> LicenseFile
    ModifiedQuest --> Optional
    
    ModifiedQuest --> YourLicense
```

Sources: [LICENSE:1-22]()

**When distributing Quest or modified versions**:

1. **Include [LICENSE:1-22]()**: Copy the complete license text
2. **Preserve Copyright**: Keep "Copyright (c) 2024 MIT HAN Lab" notice
3. **Optional Documentation**: Document your modifications (recommended but not required)
4. **Choose Your License**: You may relicense your modifications under different terms

## License Compatibility

The MIT License is highly compatible with other licenses:

```mermaid
graph TB
    subgraph "Quest and Dependencies"
        QuestMIT["Quest<br/>MIT License"]
        DepsBSD["PyTorch, Flash-Attn<br/>BSD-3-Clause"]
        DepsApache["Transformers, raft<br/>Apache 2.0"]
    end
    
    subgraph "Compatible Derived Works"
        PermissiveDerived["Permissive Derivatives<br/>MIT, BSD, Apache, ISC"]
        CopyleftDerived["Copyleft Derivatives<br/>GPL, AGPL, MPL"]
        ProprietaryDerived["Proprietary Derivatives<br/>Closed Source"]
    end
    
    subgraph "Incompatible Licenses"
        Incompatible["Very few incompatibilities<br/>Mostly with specific<br/>copyleft variants"]
    end
    
    QuestMIT --> PermissiveDerived
    QuestMIT --> CopyleftDerived
    QuestMIT --> ProprietaryDerived
    
    DepsBSD --> PermissiveDerived
    DepsBSD --> CopyleftDerived
    DepsBSD --> ProprietaryDerived
    
    DepsApache --> PermissiveDerived
    DepsApache --> CopyleftDerived
    DepsApache --> ProprietaryDerived
    
    DepsApache -.->|"explicit patent grant"| ProprietaryDerived
```

Sources: [LICENSE:1-22]()

### Compatibility Matrix

| Your License | Compatible? | Notes |
|--------------|-------------|-------|
| MIT | ✓ Yes | Same license, fully compatible |
| BSD (2/3-Clause) | ✓ Yes | Similar permissive terms |
| Apache 2.0 | ✓ Yes | Compatible, adds patent grant |
| ISC, Zlib | ✓ Yes | Permissive licenses |
| GPL v2/v3 | ✓ Yes | Quest can be incorporated into GPL projects |
| AGPL | ✓ Yes | Quest can be used in AGPL-licensed software |
| MPL 2.0 | ✓ Yes | File-level copyleft compatible |
| Proprietary | ✓ Yes | Quest can be used in closed-source software |

**Note on Apache 2.0 Dependencies**: Several Quest dependencies (Transformers, libraft, FlashInfer, NVBench) use Apache 2.0, which includes an explicit patent grant. This provides additional protection against patent litigation for downstream users.

## Full License Text

The complete license from [LICENSE:1-22]():

```
MIT License

Copyright (c) 2024 MIT HAN Lab

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Sources: [LICENSE:1-22]()

## Frequently Asked Questions

### Can I use Quest commercially?

Yes. The MIT License explicitly permits commercial use without royalties or licensing fees.

### Do I need to open-source my modifications?

No. The MIT License does not require sharing modifications. However, you must include the original copyright notice and license text.

### Can I relicense Quest under a different license?

You can license your modifications under different terms, but the original Quest code remains under the MIT License. You must still include the original copyright notice.

### Do I need permission to use Quest?

No. The MIT License grants permission to all users. No additional approval required.

### What about model weights?

Quest's license covers the code. Model weights have their own licenses from their respective providers (Meta, Mistral AI, etc.). See [Supported Models](#8.1) for details.

### Are there any export restrictions?

While the MIT License itself has no restrictions, users must comply with applicable export control laws when using Quest with certain models or deploying in specific jurisdictions.

Sources: [LICENSE:1-22]()