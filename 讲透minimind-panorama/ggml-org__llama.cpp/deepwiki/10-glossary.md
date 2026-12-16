<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.cpp · page 10 Glossary · fetched 2026-11-26 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/arg.cpp](common/arg.cpp)
- [common/common.cpp](common/common.cpp)
- [common/common.h](common/common.h)
- [common/http.h](common/http.h)
- [conversion/__init__.py](conversion/__init__.py)
- [conversion/base.py](conversion/base.py)
- [convert_hf_to_gguf.py](convert_hf_to_gguf.py)
- [convert_hf_to_gguf_update.py](convert_hf_to_gguf_update.py)
- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-impl.h](ggml/src/ggml-impl.h)
- [ggml/src/ggml.c](ggml/src/ggml.c)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [gguf-py/gguf/gguf_writer.py](gguf-py/gguf/gguf_writer.py)
- [gguf-py/gguf/tensor_mapping.py](gguf-py/gguf/tensor_mapping.py)
- [include/llama.h](include/llama.h)
- [src/llama-arch.cpp](src/llama-arch.cpp)
- [src/llama-arch.h](src/llama-arch.h)
- [src/llama-hparams.cpp](src/llama-hparams.cpp)
- [src/llama-hparams.h](src/llama-hparams.h)
- [src/llama-model-saver.cpp](src/llama-model-saver.cpp)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/llama-vocab.cpp](src/llama-vocab.cpp)
- [src/llama-vocab.h](src/llama-vocab.h)
- [src/llama.cpp](src/llama.cpp)
- [src/models/models.h](src/models/models.h)
- [tests/fusion/MTL.csv](tests/fusion/MTL.csv)
- [tests/test-alloc.cpp](tests/test-alloc.cpp)
- [tests/test-llama-archs.cpp](tests/test-llama-archs.cpp)
- [tools/cli/README.md](tools/cli/README.md)
- [tools/cli/cli.cpp](tools/cli/cli.cpp)
- [tools/completion/README.md](tools/completion/README.md)
- [tools/server/README.md](tools/server/README.md)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-context.h](tools/server/server-context.h)
- [tools/server/server-cors-proxy.h](tools/server/server-cors-proxy.h)
- [tools/server/server-http.cpp](tools/server/server-http.cpp)
- [tools/server/server-http.h](tools/server/server-http.h)
- [tools/server/server-models.cpp](tools/server/server-models.cpp)
- [tools/server/server-models.h](tools/server/server-models.h)
- [tools/server/server-task.cpp](tools/server/server-task.cpp)
- [tools/server/server-task.h](tools/server/server-task.h)
- [tools/server/server.cpp](tools/server/server.cpp)
- [tools/server/tests/unit/test_proxy.py](tools/server/tests/unit/test_proxy.py)
- [tools/server/tests/unit/test_router.py](tools/server/tests/unit/test_router.py)
- [tools/server/tests/unit/test_security.py](tools/server/tests/unit/test_security.py)
- [tools/server/tests/utils.py](tools/server/tests/utils.py)

</details>



## Purpose and Scope

This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout `llama.cpp` and `GGML`. It grounds high-level architecture concepts, file formats, quantization types, samplers, tokenizers, and hardware backends directly into concrete code entities and file paths. 

Sources: [include/llama.h:1-162](), [common/common.h:120-191](), [src/llama-model.cpp:43-181]()

---

## Core Library Entities

### GGUF — Model-File Container and Metadata Source

`GGUF` (GGML Universal File format) is the binary file format used by `llama.cpp` to store model weights, hyper-parameters, tokenizers, and metadata. The format is defined and manipulated via the `gguf` Python package and C/C++ loader utilities. Metadata keys are organized under namespaces such as `Keys::General` and `Keys::LLM` in `gguf-py/gguf/constants.py` [gguf-py/gguf/constants.py:21-135]().

| Term / Key | Implementation Code Symbol | Meaning / Description |
|---|---|---|
| Magic Number | `GGUF_MAGIC` | Binary magic constant (`0x46554747` / `"GGUF"`) [gguf-py/gguf/constants.py:10-10]() |
| Version | `GGUF_VERSION` | Format specification version (currently `3`) [gguf-py/gguf/constants.py:11-11]() |
| Alignment | `GGUF_DEFAULT_ALIGNMENT` | Default byte alignment for tensor data (`32` bytes) [gguf-py/gguf/constants.py:12-12]() |
| Architecture Key | `Keys::General::ARCHITECTURE` | Metadata key (`general.architecture`) defining the model family [gguf-py/gguf/constants.py:23-24]() |
| File Type Key | `Keys::General::FILE_TYPE` | Metadata key (`general.file_type`) tracking quantization/storage ftype [gguf-py/gguf/constants.py:26-27]() |

Sources: [gguf-py/gguf/constants.py:21-135](), [tools/mtmd/mtmd-model.cpp:32-81]()

### GGML — Tensor Substrate and Graph Engine

`GGML` is the underlying tensor library providing multi-dimensional tensor representations (`ggml_tensor`), computation graphs (`ggml_cgraph`), dynamic memory allocation (`ggml-alloc`), and hardware backend routing (`ggml-backend`). 

| Term | Implementation Code Symbol | Description |
|---|---|---|
| Tensor | `ggml_tensor` | Core tensor struct supporting up to `GGML_MAX_DIMS` (`4`) dimensions [ggml/include/ggml.h:43-53]() |
| Computation Graph | `ggml_cgraph` | Directed acyclic graph of tensor operations executed by backends [src/llama-graph.h:16-18]() |
| Quantization Version | `GGML_QNT_VERSION` | Version constant tracking quantization layout updates (`2`) [gguf-py/gguf/constants.py:13-13]() |

Sources: [ggml/include/ggml.h:43-53](), [ggml/src/ggml-backend.cpp:32-71]()

---

## Quantization Formats and File Types

Model weights can be stored in various floating-point and quantized representations. These are enumerated in `llama_ftype` within `include/llama.h`:

| File Type Enum | Description |
|---|---|
| `LLAMA_FTYPE_ALL_F32` | Unquantized 32-bit floating point (`f32`) [include/llama.h:118-119]() |
| `LLAMA_FTYPE_MOSTLY_F16` | 16-bit floating point (`f16`) for weights, excluding 1D tensors [include/llama.h:120-120]() |
| `LLAMA_FTYPE_MOSTLY_BF16` | 16-bit bfloat (`bf16`) representation [include/llama.h:151-151]() |
| `LLAMA_FTYPE_MOSTLY_Q4_0` | 4-bit quantization type `Q4_0` [include/llama.h:121-121]() |
| `LLAMA_FTYPE_MOSTLY_Q8_0` | 8-bit quantization type `Q8_0` [include/llama.h:126-126]() |
| `LLAMA_FTYPE_MOSTLY_IQ2_XXS` | Extremely low-bit Importance Matrix (IQ) quantization (`IQ2_XXS`) [include/llama.h:138-138]() |
| `LLAMA_FTYPE_MOSTLY_F8_E4M3` | 8-bit floating point (`f8_e4m3`) quantization [include/llama.h:161-161]() |

Sources: [include/llama.h:118-162]()

---

## Tokenizer Types

`llama.cpp` supports multiple vocabulary and tokenization algorithms, defined in `llama_vocab_type`:

| Vocab Type Enum | Algorithm / Tokenizer Family | Code Symbol |
|---|---|---|
| `LLAMA_VOCAB_TYPE_SPM` | Byte-level BPE with byte fallback (SentencePiece) [include/llama.h:74-74]() | `LLAMA_VOCAB_TYPE_SPM` |
| `LLAMA_VOCAB_TYPE_BPE` | GPT-2 style byte-level BPE [include/llama.h:75-75]() | `LLAMA_VOCAB_TYPE_BPE` |
| `LLAMA_VOCAB_TYPE_WPM` | WordPiece tokenizer (BERT) [include/llama.h:76-76]() | `LLAMA_VOCAB_TYPE_WPM` |
| `LLAMA_VOCAB_TYPE_UGM` | Unigram tokenizer (T5) [include/llama.h:77-77]() | `LLAMA_VOCAB_TYPE_UGM` |
| `LLAMA_VOCAB_TYPE_RWKV` | Greedy tokenizer for RWKV [include/llama.h:78-78]() | `LLAMA_VOCAB_TYPE_RWKV` |
| `LLAMA_VOCAB_TYPE_PLAMO2` | PLaMo-2 Aho-Corasick dynamic programming tokenizer [include/llama.h:79-79]() | `LLAMA_VOCAB_TYPE_PLAMO2` |

Sources: [include/llama.h:72-82]()

---

## Model Architecture Abbreviations

Models are registered under specific architecture enums (`llm_arch`) mapped inside `llama_model_mapping` in `src/llama-model.cpp`. Over 100 architectures are supported, including:

| Architecture Abbreviation / Enum | Model Family / Class Mapping | Code Reference |
|---|---|---|
| `LLM_ARCH_LLAMA` | Standard LLaMA / LLaMA-2 / LLaMA-3 (`llama_model_llama`) | [src/llama-model.cpp:47-48]() |
| `LLM_ARCH_LLAMA4` | LLaMA-4 architecture (`llama_model_llama4`) | [src/llama-model.cpp:49-50]() |
| `LLM_ARCH_QWEN2` | Qwen-2 transformer architecture (`llama_model_qwen2`) | [src/llama-model.cpp:99-100]() |
| `LLM_ARCH_GEMMA2` | Google Gemma 2 transformer (`llama_model_gemma2`) | [src/llama-model.cpp:161-162]() |
| `LLM_ARCH_MAMBA` / `MAMBA2` | State Space Models (SSM) (`llama_model_mamba`) | [src/llama-model.cpp:177-180]() |
| `LLM_ARCH_BERT` | BERT encoder models (`llama_model_bert`) | [src/llama-model.cpp:71-72]() |

Sources: [src/llama-model.cpp:43-181]()

---

## Token Sampling Terms

Sampling strategies control how the next token is chosen from output logits. They are configured via `common_sampler_type` in `common/common.h`:

| Sampler Type Enum | Strategy Name | Description |
|---|---|---|
| `COMMON_SAMPLER_TYPE_DRY` | DRY | Don't Repeat Yourself penalty implementation [common/common.h:122-122]() |
| `COMMON_SAMPLER_TYPE_TOP_K` | Top-K | Restricts sampling to the $K$ most likely tokens [common/common.h:123-123]() |
| `COMMON_SAMPLER_TYPE_TOP_P` | Top-P (Nucleus) | Samples from cumulative probability threshold $P$ [common/common.h:124-124]() |
| `COMMON_SAMPLER_TYPE_MIN_P` | Min-P | Discards tokens whose probability is below a fraction of the top token's probability [common/common.h:125-125]() |
| `COMMON_SAMPLER_TYPE_TEMPERATURE` | Temperature | Scales logits prior to softmax calculation [common/common.h:128-128]() |
| `COMMON_SAMPLER_TYPE_XTC` | XTC (Exclusion Top-Cut) | Removes tokens above a certain probability threshold under conditions [common/common.h:129-129]() |

Sources: [common/common.h:120-134]()

---

## Specialized Terms and Features

### KV Cache and Memory Variants
The Key-Value (KV) cache stores past attention keys and values to avoid recomputation during autoregressive generation. Advanced cache variants implemented in `src/llama-model.cpp` include:
* **ISWA**: Interleaved Sliding Window Attention (`llama_kv_cache_iswa_context`) [src/llama-model.cpp:11-12]()
* **DSA / DSV4**: Compressed and dynamic sparse cache structures (`llama_kv_cache_dsv4`) [src/llama-model.cpp:13-16]()
* **Hybrid Memory**: Combining recurrent and attention states (`llama_memory_hybrid`) [src/llama-model.cpp:17-20]()

Sources: [src/llama-model.cpp:11-21]()

### MoE Cache
Mixture of Experts (MoE) caching (`llama_moe_cache`) optimizes memory bandwidth by caching frequently accessed expert layers in device memory using a Combined Recency and Frequency (CRF) LRU eviction policy [src/llama-moe-cache.h:12-61](), [src/llama-moe-cache.cpp:21-28]().

Sources: [src/llama-moe-cache.h:12-61](), [src/llama-moe-cache.cpp:21-28]()

### Flash Attention
Flash Attention is an IO-aware exact attention algorithm reducing memory reads/writes. It is configured via graph-level fused operations (`LLM_FUSED_OP_FLASH_ATTN`) and runtime flags (`llama_flash_attn_type_name`) [src/llama.cpp:38-48](), [src/llama-graph.h:49-57]().

Sources: [src/llama.cpp:38-48](), [src/llama-graph.h:49-57]()

### Speculative Decoding and MTP
Speculative decoding accelerates generation by using a smaller draft model or Multi-Token Prediction (MTP) head to propose multiple tokens, verified in parallel by the target model. Speculative variants are enumerated in `common_speculative_type`:
* `COMMON_SPECULATIVE_TYPE_DRAFT_SIMPLE`: Standard draft model [common/common.h:178-178]()
* `COMMON_SPECULATIVE_TYPE_DRAFT_EAGLE3`: Eagle3 speculative decoding [common/common.h:179-179]()
* `COMMON_SPECULATIVE_TYPE_DRAFT_MTP`: Multi-token prediction [common/common.h:180-180]()
* `COMMON_SPECULATIVE_TYPE_DFLASH`: DFlash decoding [common/common.h:181-181]()

Sources: [common/common.h:176-191]()

### Projector Types
In multimodal architectures (e.g., Llava, Qwen2VL), visual or audio features are projected into the LLM embedding space using project types like `PROJECTOR_TYPE_MLP` and `PROJECTOR_TYPE_MLP_NORM` [tools/mtmd/models/llava.cpp:150-187]().

Sources: [tools/mtmd/models/llava.cpp:150-187]()

---

## Backend Acronyms and Hardware Terms

`llama.cpp` interfaces with hardware accelerators through the `ggml-backend` plugin system:
* **CUDA**: NVIDIA GPU backend (`ggml-backend-cuda`) supporting custom kernels (`mmq`, `mmvq`) and Flash Attention.
* **Metal**: Apple Silicon acceleration via Metal Shading Language (MSL) shaders and residency sets.
* **Vulkan**: Cross-platform compute backend using GLSL-to-SPIR-V shaders.
* **SYCL / oneAPI**: Intel hardware acceleration backend.
* **RPC**: Distributed execution backend allowing tensor offloading over network sockets via `--rpc` [tools/server/README.md:73-73]().

Sources: [src/llama.cpp:102-116](), [tools/server/README.md:73-73]()

---

## Diagrams Bridging Natural Language Concepts to Code Entities

### GGUF Metadata to Model Architecture Loading

Title: "GGUFMetadataMappingToLlamaModel"
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["ModelFile"]
        B["ArchitectureString"]
        C["ModelInstance"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        D["gguf_init_from_file"]
        E["Keys::General::ARCHITECTURE"]
        F["llm_arch"]
        G["llama_model_mapping"]
        H["llama_model_llama"]
    end

    A --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> C
```
Sources: [gguf-py/gguf/constants.py:21-25](), [src/llama-model.cpp:43-48]()

### Speculative Decoding and Sampling Pipeline

Title: "SpeculativeDecodingPipeline"
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["DraftTokens"]
        B["TargetModelVerification"]
        C["AcceptedTokens"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        D["common_speculative_type"]
        E["common_sampler"]
        F["common_sampler_sample"]
        G["common_sampler_accept"]
    end

    A --> D
    D --> E
    E --> F
    F --> G
    G --> C
```
Sources: [common/common.h:176-191](), [tools/server/server-context.cpp:84-91]()

Sources: [common/common.h:176-191](), [tools/server/server-context.cpp:84-91]()