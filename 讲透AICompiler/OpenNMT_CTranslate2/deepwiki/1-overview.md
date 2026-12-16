<!-- source: DeepWiki mcp.deepwiki.com · repo OpenNMT/CTranslate2 · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [cmake/ctranslate2Config.cmake](cmake/ctranslate2Config.cmake)
- [docs/conversion.md](docs/conversion.md)
- [docs/faq.md](docs/faq.md)
- [docs/guides/opennmt_py.md](docs/guides/opennmt_py.md)
- [docs/index.rst](docs/index.rst)
- [docs/installation.md](docs/installation.md)
- [docs/memory.md](docs/memory.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/speech_recognition.md](docs/speech_recognition.md)
- [docs/translation.md](docs/translation.md)
- [include/ctranslate2/ops/ops.h](include/ctranslate2/ops/ops.h)
- [include/ctranslate2/utils.h](include/ctranslate2/utils.h)
- [python/ctranslate2/converters/marian.py](python/ctranslate2/converters/marian.py)
- [python/ctranslate2/version.py](python/ctranslate2/version.py)
- [python/setup.py](python/setup.py)
- [python/tests/conftest.py](python/tests/conftest.py)
- [python/tests/test_fairseq.py](python/tests/test_fairseq.py)
- [python/tests/test_marian.py](python/tests/test_marian.py)
- [src/utils.cc](src/utils.cc)
- [tests/data/marian/vocab.expected.txt](tests/data/marian/vocab.expected.txt)
- [tests/data/marian/vocab.yml](tests/data/marian/vocab.yml)

</details>



CTranslate2 is a C++ and Python library for efficient inference with Transformer models. The project implements a custom runtime that applies performance optimization techniques including weights quantization, layers fusion, batch reordering, padding removal, caching mechanisms, and in-place operations to accelerate inference and reduce memory usage on CPU and GPU [README.md:5-7](), [README.md:28]().

The library exposes high-level Python and C++ APIs through classes like `ctranslate2.Translator`, `ctranslate2.Generator`, `ctranslate2.models.Whisper`, and `ctranslate2.Encoder`. For details on these components, see [Core Components](#2).

Sources: [README.md:5-7](), [README.md:28]()

## Key Features and Capabilities

CTranslate2 provides several key features that distinguish it from general-purpose deep learning frameworks:

| Feature | Description |
|---------|-------------|
| Fast execution | Significantly faster and requires less resources than general-purpose frameworks through optimizations like layer fusion, padding removal, and caching [README.md:28]() |
| Quantization | Supports reduced precision (FP16, BF16, INT16, INT8, INT4/AWQ) to reduce memory usage and increase speed [README.md:29]() |
| Multiple architectures | Supports x86-64 and AArch64/ARM64 processors with optimized backends like Intel MKL, oneDNN, OpenBLAS, Ruy, and Apple Accelerate [README.md:30]() |
| Automatic CPU dispatch | Selects optimal backend and instruction set (AVX, AVX2, AVX512, NEON) at runtime based on CPU capabilities [README.md:31](), [src/utils.cc:34-45]() |
| Parallel execution | Processes multiple batches in parallel using multiple GPUs or CPU cores [README.md:32]() |
| Dynamic memory | Adjusts memory usage based on request size while maintaining performance via caching allocators [README.md:33]() |
| Simple integration | Exposes clean APIs in Python and C++ for easy integration [README.md:35]() |
| Tensor parallelism | Supports distributed inference for very large models across multiple GPUs using NCCL/MPI [README.md:37](), [CMakeLists.txt:24]() |

Sources: [README.md:5-37](), [src/utils.cc:34-45](), [CMakeLists.txt:24]()

## Supported Model Types

CTranslate2 supports three categories of Transformer models:

* **Encoder-decoder models**: Transformer base/big, M2M-100, NLLB, BART, mBART, Pegasus, T5, Whisper, T5Gemma, T5Gemma2, MADLAD-400 [README.md:11]()
* **Decoder-only models**: GPT-2, GPT-J, GPT-NeoX, OPT, BLOOM, MPT, Llama (1, 2, 3), Mistral, Gemma (1, 2, 3, 4), CodeGen, GPTBigCode, Falcon, Qwen (2, 2.5, 3) [README.md:12](), [CHANGELOG.md:11-102]()
* **Encoder-only models**: BERT, DistilBERT, XLM-RoBERTa [README.md:13]()

Models must be converted from training frameworks into CTranslate2's optimized binary format. The library includes converters for:
- Hugging Face Transformers (`ct2-transformers-converter`)
- OpenNMT-py (`ct2-opennmt-py-converter`)
- OpenNMT-tf (`ct2-opennmt-tf-converter`)
- Fairseq (`ct2-fairseq-converter`)
- Marian (`ct2-marian-converter`)
- OPUS-MT (`ct2-opus-mt-converter`)
- Eole (`eoleconv`) [CHANGELOG.md:126]()

Sources: [README.md:9-22](), [python/setup.py:111-119](), [CHANGELOG.md:11-126]()

## System Architecture

**High-Level System Architecture**

CTranslate2 follows a layered architecture with clear separation between user interfaces, model conversion, inference execution, and hardware backends:

```mermaid
graph TB
    subgraph UserInterface["User Interface Layer"]
        PythonAPI["ctranslate2.Translator<br/>ctranslate2.Generator<br/>ctranslate2.models.Whisper<br/>ctranslate2.Encoder"]
        CLI["ct2-translator<br/>ct2-*-converter"]
    end
    
    subgraph Conversion["Model Conversion Pipeline"]
        Frameworks["Hugging Face Models<br/>OpenNMT-py/tf<br/>Fairseq, Marian"]
        Converters["TransformersConverter<br/>OpenNMTConverter<br/>FairseqConverter"]
        ModelSpec["ModelSpec<br/>TransformerSpec<br/>LayerSpec"]
        BinaryFormat["model.bin<br/>config.json<br/>vocabulary files"]
    end
    
    subgraph Engine["C++ Inference Engine"]
        ModelLoader["models::Model<br/>models::ModelReader"]
        Replicas["EncoderDecoderReplica<br/>DecoderReplica<br/>WhisperReplica"]
        Layers["TransformerEncoder<br/>TransformerDecoder<br/>AttentionLayer<br/>FeedForwardNetwork"]
        Ops["ops::Gemm<br/>ops::Conv1D<br/>ops::LayerNorm<br/>ops::Softmax"]
    end
    
    subgraph Backends["Hardware Backends"]
        CPU["Intel MKL<br/>oneDNN<br/>OpenBLAS<br/>Ruy<br/>Apple Accelerate"]
        GPU["CUDA + cuBLAS<br/>cuDNN<br/>ROCm/HIP<br/>Flash Attention"]
    end
    
    subgraph Data["Data Management"]
        StorageView["StorageView<br/>Multi-dimensional tensors"]
        Allocators["CPU/GPU Allocators<br/>Caching strategies"]
    end
    
    PythonAPI --> ModelLoader
    CLI --> ModelLoader
    Frameworks --> Converters
    Converters --> ModelSpec
    ModelSpec --> BinaryFormat
    BinaryFormat --> ModelLoader
    
    ModelLoader --> Replicas
    Replicas --> Layers
    Layers --> Ops
    
    Ops --> CPU
    Ops --> GPU
    Ops --> StorageView
    StorageView --> Allocators
    CPU --> Allocators
    GPU --> Allocators
```

Sources: [README.md:5-7](), [CMakeLists.txt:113-228](), [docs/conversion.md:60-66](), [CHANGELOG.md:59]()

## Model Lifecycle

**Model Lifecycle: From Training to Inference**

The model lifecycle spans three phases: conversion, loading, and execution:

```mermaid
flowchart TD
    subgraph Training["Training Frameworks"]
        HF["Hugging Face<br/>Transformers"]
        ONMT["OpenNMT-py/tf"]
        FSQ["Fairseq"]
        Others["Marian<br/>OPUS-MT<br/>Eole"]
    end
    
    subgraph Conversion["Conversion Phase"]
        ConvSelect["Converter Selection"]
        LoadWeights["Load Model Weights<br/>Load Vocabulary<br/>Load Config"]
        PopulateSpec["Populate ModelSpec<br/>TransformerSpec<br/>LayerSpec"]
        Optimize["Optimization<br/>Variable aliasing<br/>Quantization (int8/int16/float16/awq)"]
        Serialize["Serialize to<br/>model.bin<br/>config.json<br/>vocabulary files"]
    end
    
    subgraph Loading["Runtime Loading"]
        Reader["models::ModelReader<br/>Parse binary format<br/>Version checks"]
        CreateModel["Create Model Instance<br/>models::TransformerModel<br/>models::WhisperModel"]
        Initialize["Initialize Components<br/>Load vocabularies<br/>Set compute type<br/>Device placement"]
        CreateReplica["Create Replicas<br/>ReplicaPool"]
    end
    
    subgraph Execution["Inference Execution"]
        Pool["ReplicaPool<br/>Parallel execution<br/>Batch management"]
        Decode["Decoding Strategies<br/>BeamSearch<br/>GreedySearch<br/>Sampling"]
        Results["TranslationResult<br/>GenerationResult"]
    end
    
    HF --> ConvSelect
    ONMT --> ConvSelect
    FSQ --> ConvSelect
    Others --> ConvSelect
    
    ConvSelect --> LoadWeights
    LoadWeights --> PopulateSpec
    PopulateSpec --> Optimize
    Optimize --> Serialize
    
    Serialize --> Reader
    Reader --> CreateModel
    CreateModel --> Initialize
    Initialize --> CreateReplica
    
    CreateReplica --> Pool
    Pool --> Decode
    Decode --> Results
```

**Conversion Phase**: Framework-specific loaders read model weights and configuration, populate a `ModelSpec` object hierarchy, apply optimizations (quantization, variable aliasing), and serialize to CTranslate2's binary format [docs/conversion.md:52-66]().

**Loading Phase**: `models::ModelReader` parses the binary format, performs version compatibility checks, creates the appropriate `Model` subclass instance, and instantiates model replicas for concurrent execution [docs/conversion.md:71-79](), [CONTRIBUTING.md:117]().

**Execution Phase**: `ReplicaPool` manages a thread pool of model replicas, executes decoding strategies (beam search, greedy search, sampling), and returns results [CONTRIBUTING.md:118](), [src/translator.cc:224]().

Sources: [docs/conversion.md:1-79](), [CONTRIBUTING.md:108-118](), [src/translator.cc:224]()

## Core Abstraction Layers

CTranslate2 is organized into abstraction layers, from lowest to highest level [CONTRIBUTING.md:108-118]():

| Layer | Description | Examples |
|-------|-------------|----------|
| **Kernels** | Low-level compute functions | CUDA implementations in [src/cuda/primitives.cu](), CPU kernels in [src/cpu/kernels.cc]() |
| **Primitives** | Basic vector/matrix functions | Array addition, vectorized operations in [src/cpu/primitives.cc]() |
| **Operations** | Neural network ops | `ops::Gemm`, `ops::Softmax`, `ops::LayerNorm`, `ops::Conv1D` in [src/ops/]() |
| **Layers** | Stateful NN layers | `layers::Dense`, `layers::AttentionLayer`, `layers::Transformer` in [src/layers/]() |
| **Models** | Layer collections | `models::TransformerModel`, `models::WhisperModel` in [src/models/]() |
| **Replicas** | Runnable model instances | Instances managed by `ReplicaPool` |
| **Replica Pools** | Thread pool management | `ReplicaPool` for parallel execution |

Sources: [CONTRIBUTING.md:108-118](), [CMakeLists.txt:113-228]()

## Memory Management and Data Structures

**StorageView: Core Tensor Abstraction**

CTranslate2 uses `StorageView` as its core data structure for multi-dimensional arrays. It acts as a tensor representation but without mathematical semantics, serving as a convenience wrapper for data buffers [CONTRIBUTING.md:99-102]().

- **Row-major storage**: Default memory layout [CONTRIBUTING.md:99]().
- **Efficient resizing**: No reallocation when resizing to a smaller size [CONTRIBUTING.md:105]().
- **Caching allocators**: Used on both CPU and GPU to reuse previously allocated buffers [CONTRIBUTING.md:106](), [README.md:33]().

```mermaid
classDiagram
    class StorageView {
        +DataType dtype()
        +Device device()
        +Shape shape()
        +void* data()
        +void reshape(Shape)
        +void resize(Shape)
    }
    
    class Allocator {
        +void* allocate(size_t)
        +void free(void*)
    }
    
    class CPUAllocator {
    }
    
    class CUDAAllocator {
    }
    
    StorageView --> Allocator : uses
    Allocator <|-- CPUAllocator
    Allocator <|-- CUDAAllocator
```

Sources: [CONTRIBUTING.md:99-107](), [src/storage_view.cc:222](), [src/allocator.cc:115]()

## Hardware Backend Abstraction

**Hardware Dispatch Mechanism**

CTranslate2 abstracts hardware differences through a multi-level dispatch system. One binary can include multiple backends and instruction set architectures (ISA) that are automatically selected at runtime [README.md:31]().

- **CPU Backends**: Supports Intel MKL, oneDNN, OpenBLAS, Ruy, and Apple Accelerate [README.md:30](). ISA dispatch covers AVX, AVX2, AVX512, and NEON [src/utils.cc:34-45]().
- **GPU Backends**: Supports NVIDIA CUDA (with cuBLAS/cuDNN) and AMD ROCm/HIP [README.md:37](), [CHANGELOG.md:59]().
- **Dynamic Loading**: CUDA libraries can be dynamically loaded at runtime to avoid hard dependencies [CMakeLists.txt:18](), [CONTRIBUTING.md:150-155]().

Sources: [README.md:30-37](), [src/utils.cc:34-45](), [CMakeLists.txt:10-25](), [CHANGELOG.md:59]()

## Navigation

For detailed information, please see the following child pages:
- [Getting Started](#1.1) — Installation (pip, Docker, source), quickstart, and environment setup.
- [Changelog and Versioning](#1.2) — Release history and backward compatibility policy.

For technical deep-dives:
- [Core Components](#2) — Translator, Generator, and Whisper APIs.
- [Model Architecture](#3) — Internal model representation and Transformer layers.
- [Hardware Optimization](#6) — CPU/GPU backends and Quantization details.

---

