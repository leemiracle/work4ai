<!-- source: DeepWiki mcp.deepwiki.com · repo OpenNMT/CTranslate2 · page 10 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/faq.md](docs/faq.md)
- [docs/guides/transformers.md](docs/guides/transformers.md)
- [docs/installation.md](docs/installation.md)
- [docs/quantization.md](docs/quantization.md)
- [docs/translation.md](docs/translation.md)
- [include/ctranslate2/decoding.h](include/ctranslate2/decoding.h)
- [include/ctranslate2/layers/attention.h](include/ctranslate2/layers/attention.h)
- [include/ctranslate2/layers/transformer.h](include/ctranslate2/layers/transformer.h)
- [include/ctranslate2/models/model.h](include/ctranslate2/models/model.h)
- [include/ctranslate2/models/transformer.h](include/ctranslate2/models/transformer.h)
- [include/ctranslate2/ops/ops.h](include/ctranslate2/ops/ops.h)
- [include/ctranslate2/translator.h](include/ctranslate2/translator.h)
- [include/ctranslate2/utils.h](include/ctranslate2/utils.h)
- [python/cpp/module.cc](python/cpp/module.cc)
- [python/cpp/module.h](python/cpp/module.h)
- [python/ctranslate2/converters/converter.py](python/ctranslate2/converters/converter.py)
- [python/ctranslate2/converters/fairseq.py](python/ctranslate2/converters/fairseq.py)
- [python/ctranslate2/converters/opennmt_py.py](python/ctranslate2/converters/opennmt_py.py)
- [python/ctranslate2/converters/opennmt_tf.py](python/ctranslate2/converters/opennmt_tf.py)
- [python/ctranslate2/converters/transformers.py](python/ctranslate2/converters/transformers.py)
- [python/ctranslate2/converters/utils.py](python/ctranslate2/converters/utils.py)
- [python/ctranslate2/models/__init__.py](python/ctranslate2/models/__init__.py)
- [python/ctranslate2/specs/__init__.py](python/ctranslate2/specs/__init__.py)
- [python/ctranslate2/specs/attention_spec.py](python/ctranslate2/specs/attention_spec.py)
- [python/ctranslate2/specs/model_spec.py](python/ctranslate2/specs/model_spec.py)
- [python/ctranslate2/specs/transformer_spec.py](python/ctranslate2/specs/transformer_spec.py)
- [python/ctranslate2/version.py](python/ctranslate2/version.py)
- [python/setup.py](python/setup.py)
- [src/decoding.cc](src/decoding.cc)
- [src/layers/attention.cc](src/layers/attention.cc)
- [src/layers/transformer.cc](src/layers/transformer.cc)
- [src/models/model.cc](src/models/model.cc)
- [src/models/transformer.cc](src/models/transformer.cc)
- [src/translator.cc](src/translator.cc)
- [src/utils.cc](src/utils.cc)
- [tests/attention_test.cc](tests/attention_test.cc)
- [tests/translator_test.cc](tests/translator_test.cc)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and domain concepts used within CTranslate2. It is intended to help onboarding engineers navigate the intersection of high-performance C++ implementation and Transformer deep learning theory.

## Core Concepts & API Entities

### Replica
A `Replica` is an instance of a model (e.g., `SequenceToSequenceReplica`, `GeneratorReplica`) tied to a specific device. CTranslate2 uses a replica pool pattern to allow multiple batches to be processed in parallel. Each replica maintains its own state and can be executed on different CPU cores or GPUs.

*   **Implementation:** `ReplicaPool` class in [include/ctranslate2/replica_pool.h]().
*   **Specializations:** `EncoderDecoderReplica` in [src/models/transformer.cc:89](), `DecoderReplica` in [src/models/transformer.cc:118]().

### Translator / Generator
The high-level user interfaces for inference. `Translator` is used for encoder-decoder models (like NLLB or Whisper), while `Generator` is used for decoder-only models (like Llama or GPT).

*   **Code Pointers:** `Translator` in [src/translator.cc:26](), `Generator` in [src/generator.cc:132]().

### StorageView
The foundational tensor abstraction in CTranslate2. It manages memory allocation, shape, and data types across different devices (CPU/CUDA/ROCm).

*   **Code Pointers:** [src/storage_view.cc:222](), [include/ctranslate2/storage_view.h]().

## Hardware & Optimization

### Backend
A hardware-specific implementation of mathematical primitives (GEMM, Softmax, etc.). CTranslate2 supports multiple backends that can be toggled at compile-time and dispatched at runtime.

| Backend | Description | CMake Option |
| --- | --- | --- |
| **MKL** | Intel Math Kernel Library for x86 CPUs | `WITH_MKL` |
| **oneDNN** | Intel Deep Neural Network Library | `WITH_DNNL` |
| **OpenBLAS** | Open source BLAS library | `WITH_OPENBLAS` |
| **Ruy** | Lightweight matrix multiplication for ARM/Mobile | `WITH_RUY` |
| **CUDA** | NVIDIA GPU acceleration | `WITH_CUDA` |
| **HIP** | AMD GPU acceleration (ROCm) | `WITH_HIP` |

*   **Code Pointers:** [src/cpu/backend.cc:119](), [CMakeLists.txt:10-17]().

### ComputeType / Quantization
The precision used for weights and computations. CTranslate2 supports several schemes to reduce memory and increase speed.

*   **INT8 / INT16:** Integer quantization for weights and/or activations. [README.md:87-90]().
*   **AWQ (Activation-aware Weight Quantization):** A 4-bit quantization method for LLMs. [README.md:29]().
*   **ComputeType Resolution:** The process of determining the best execution precision based on the model's saved type and the hardware's capabilities.
*   **Code Pointers:** `resolve_compute_type` in [src/models/model.cc:184](), `compute_type_to_data_type` in [src/models/model.cc:195]().

### ISA Dispatch
The mechanism that detects CPU features (like AVX2, AVX512, or NEON) at runtime and selects the most efficient kernel implementation.

*   **Code Pointers:** `ENABLE_CPU_DISPATCH` in [CMakeLists.txt:19](), `src/cpu/cpu_isa.cc:121]().

## Model Architecture & Attention

### Multi-Query / Grouped-Query Attention (MQA/GQA)
Variants of Multi-Head Attention where the number of Key and Value heads is smaller than the number of Query heads, reducing the KV cache size.

*   **Code Pointers:** Attention logic in [src/layers/attention.cc]().

### Rotary Positional Embedding (RoPE)
A method of encoding positional information by rotating query and key representations. It is widely used in modern LLMs like Llama and Mistral.

*   **Code Pointers:** `Rotary` op in [src/ops/rotary.cc:190](), `RotaryScalingType` in [python/ctranslate2/converters/transformers.py:42]().

### KV Cache
A mechanism that stores Key and Value tensors from previous decoding steps to avoid redundant computations during autoregressive generation.

*   **Code Pointers:** Managed within `layers::Decoder` in [src/layers/decoder.cc:137]().

## Decoding Terminology

### Beam Search
A heuristic search algorithm that explores multiple hypotheses (beams) simultaneously to find the most likely sequence.

*   **Code Pointers:** `initialize_beam_scores` in [src/decoding.cc:84](), `gather_beam_flat` in [src/decoding.cc:15]().

### Sampling (Top-k / Top-p)
Stochastic decoding methods. `Top-k` limits candidates to the $k$ most likely tokens; `Top-p` (Nucleus sampling) limits candidates to a set whose cumulative probability exceeds $p$.

*   **Code Pointers:** `src/sampling.cc:220](), `ops::TopK` in [src/ops/topk.cc:203](), `ops::TopPMask` in [src/ops/topp_mask.cc:205]().

### Penalties
Adjustments to logits to influence generation behavior.
*   **Coverage Penalty:** Penalizes sequences that fail to attend to all source tokens. [src/decoding.cc:176]().
*   **Length Penalty:** Normalizes scores by sequence length to prevent bias against long/short outputs. [src/decoding.cc:4]().

## System Architecture Diagrams

### From Python API to C++ Execution
This diagram shows how a high-level Python call flows through the pybind11 layer into the C++ replica pool.

```mermaid
graph TD
    subgraph "Python Space"
        PY_TRANS["ctranslate2.Translator"] -- "translate_batch()" --> PY_BIND["pybind11 wrapper"]
    end

    subgraph "C++ Entity Space"
        PY_BIND -- "translate_batch_async()" --> CPP_TRANS["ctranslate2::Translator"]
        CPP_TRANS -- "post_examples()" --> RP["ctranslate2::ReplicaPool"]
        RP -- "run_translation()" --> REPLICA["ctranslate2::models::SequenceToSequenceReplica"]
        REPLICA -- "forward()" --> MODEL["ctranslate2::models::TransformerModel"]
    end

    subgraph "Execution Space"
        MODEL -- "execute op" --> OPS["ctranslate2::ops::Gemm"]
        OPS -- "dispatch" --> BACKEND["MKL / CUDA / oneDNN"]
    end
```
**Sources:** [src/translator.cc:62](), [include/ctranslate2/translator.h:26](), [python/setup.py:58](), [src/models/transformer.cc:82]().

### Model Loading and Conversion Flow
This diagram illustrates the relationship between training frameworks, the conversion pipeline, and the binary model format.

```mermaid
graph LR
    subgraph "Framework Space"
        HF["HF Transformers"]
        ONMT_PY["OpenNMT-py"]
    end

    subgraph "Conversion Pipeline"
        HF -- "convert()" --> T_CONV["TransformersConverter"]
        ONMT_PY -- "convert()" --> PY_CONV["OpenNMT-py Converter"]
        T_CONV -- "populates" --> SPEC["ctranslate2::specs::TransformerSpec"]
        SPEC -- "serialize()" --> BIN["model.bin"]
    end

    subgraph "Runtime Loading"
        BIN -- "read()" --> M_READER["ctranslate2::models::ModelReader"]
        M_READER -- "initialize()" --> M_FACTORY["ctranslate2::models::ModelFactory"]
        M_FACTORY -- "instantiates" --> M_OBJ["ctranslate2::models::Model"]
    end
```
**Sources:** [python/ctranslate2/converters/transformers.py:67](), [src/models/model.cc:19](), [src/models/model_factory.cc:145](), [python/ctranslate2/specs/transformer_spec.py]().

## Conversion Concepts

### ModelSpec
A Python-side definition of the model architecture used during conversion. It maps framework-specific weights to the CTranslate2 expected naming convention.

*   **Code Pointers:** `TransformerSpec` in [python/ctranslate2/specs/transformer_spec.py](), `ModelSpec` base class in [python/ctranslate2/specs/model_spec.py]().

### Variable Alias
A mechanism used to maintain backward compatibility with older model versions by mapping old variable names to new ones.

*   **Code Pointers:** `register_variable_alias` in [src/models/transformer.cc:69]().

### Activation Smoothing (SmoothQuant)
A technique where weights are rescaled using pre-computed activation scales to improve INT8 quantization accuracy.

*   **Code Pointers:** `smooth_activation` in [python/ctranslate2/converters/transformers.py:165]().

## Miscellaneous Jargon

*   **Vocabulary Map:** A feature to restrict the output vocabulary based on the source text, accelerating decoding. [src/vocabulary_map.cc:228]().
*   **Batch Reordering:** An optimization where sequences in a batch are sorted by length to minimize padding and then reordered to the original sequence after inference. [README.md:7]().
*   **Tensor Parallelism:** Splitting large models across multiple GPUs using NCCL/MPI. [CMakeLists.txt:24](), [src/ops/nccl_ops.cc:208]().

**Sources:**
*   `Translator` / `Generator`: [src/translator.cc:26](), [src/generator.cc:132]()
*   `ReplicaPool`: [include/ctranslate2/replica_pool.h]()
*   Backends / ISA: [CMakeLists.txt:10-25](), [src/cpu/cpu_isa.cc:121]()
*   Quantization / AWQ: [README.md:29](), [src/models/model.cc:184]()
*   Attention / RoPE: [src/layers/attention.cc](), [python/ctranslate2/converters/transformers.py:42]()
*   Decoding / Search: [src/decoding.cc:1-139](), [src/sampling.cc:220]()
*   Model Conversion: [python/ctranslate2/converters/transformers.py:67](), [python/ctranslate2/specs/transformer_spec.py]()