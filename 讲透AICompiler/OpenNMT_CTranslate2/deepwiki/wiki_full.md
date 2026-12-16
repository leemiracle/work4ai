# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [SECURITY.md](SECURITY.md)
- [cmake/ctranslate2Config.cmake](cmake/ctranslate2Config.cmake)
- [docs/conversion.md](docs/conversion.md)
- [docs/decoding.md](docs/decoding.md)
- [docs/environment_variables.md](docs/environment_variables.md)
- [docs/faq.md](docs/faq.md)
- [docs/generation.md](docs/generation.md)
- [docs/guides/opennmt_py.md](docs/guides/opennmt_py.md)
- [docs/index.rst](docs/index.rst)
- [docs/installation.md](docs/installation.md)
- [docs/memory.md](docs/memory.md)
- [docs/performance.md](docs/performance.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/speech_recognition.md](docs/speech_recognition.md)
- [docs/translation.md](docs/translation.md)
- [examples/llama2/README.md](examples/llama2/README.md)
- [examples/llama2/chat.py](examples/llama2/chat.py)
- [examples/llama2/requirements.txt](examples/llama2/requirements.txt)
- [examples/llama3/README.md](examples/llama3/README.md)
- [examples/llama3/chat.py](examples/llama3/chat.py)
- [examples/llama3/requirements.txt](examples/llama3/requirements.txt)
- [python/ctranslate2/version.py](python/ctranslate2/version.py)
- [python/setup.py](python/setup.py)
- [src/cuda/allocator.cc](src/cuda/allocator.cc)

</details>



CTranslate2 is an efficient inference engine for Transformer models, designed to provide high-performance execution across various hardware backends. This guide covers the initial setup, installation methods, and basic usage for translation and text generation.

## Installation

CTranslate2 can be installed via pre-built binaries, containerized environments, or compiled from source for specific hardware optimizations.

### Pip (Python)
The easiest way to install CTranslate2 is via `pip`. Binary wheels are provided for Linux, macOS, and Windows.

```bash
pip install ctranslate2
```

**Requirements:**
* **OS:** Linux (x86-64, AArch64), macOS (x86-64, ARM64), Windows (x86-64) [docs/installation.md:13-13]().
* **Python:** >= 3.9 [python/setup.py:104-104]().
* **GPU Support:** Requires CUDA 12.x. For models with convolutional layers (e.g., Whisper), cuDNN 9 is required [docs/installation.md:17-21](), [CHANGELOG.md:134-134]().

### Docker
Official images include optimized libraries (cuBLAS, cuDNN) and the C++ library.

```bash
docker pull ghcr.io/opennmt/ctranslate2:latest-ubuntu22.04-cuda12.8
```
The image entrypoint is the `translator` command-line executable [docs/installation.md:29-43]().

### From Source
Building from source allows for specific backend selection (e.g., Intel MKL, oneDNN, OpenBLAS).

1. **Clone Repository:**
   ```bash
   git clone --recursive https://github.com/OpenNMT/CTranslate2.git
   ```
2. **Build C++ Library:**
   ```bash
   mkdir build && cd build
   cmake -DWITH_MKL=ON -DWITH_CUDA=ON ..
   make -j4 && sudo make install
   ```
3. **Build Python Wrapper:**
   ```bash
   cd ../python
   pip install -r install_requirements.txt
   python setup.py bdist_wheel
   pip install dist/*.whl
   ```
Sources: [docs/installation.md:52-85](), [python/setup.py:58-66]()

---

## Model Conversion Workflow

CTranslate2 uses a custom binary format. Models from frameworks like Hugging Face Transformers, OpenNMT, or Fairseq must be converted using the provided CLI tools [docs/conversion.md:7-14]().

**Example: Converting a Llama-2 model**
```bash
ct2-transformers-converter --model meta-llama/Llama-2-7b-chat-hf \
    --output_dir llama-2-7b-ct2 --quantization float16
```
Sources: [examples/llama2/README.md:23-25](), [python/setup.py:110-120]()

---

## Quickstart Examples

### Translation
The `Translator` class handles sequence-to-sequence models.

```python
import ctranslate2
import transformers

# Initialize translator
translator = ctranslate2.Translator("model_path/", device="cuda")

# Translate a batch of tokens
results = translator.translate_batch(
    [[" Hello", " world", "!"]],
    beam_size=5,
    max_decoding_length=50
)

print(results[0].hypotheses[0])
```
Sources: [docs/decoding.md:11-35](), [docs/translation.md]()

### Text Generation
The `Generator` class is optimized for causal language models (GPT, Llama, etc.).

```python
import ctranslate2

generator = ctranslate2.Generator("llama-2-7b-ct2/", device="cuda")

# Token streaming example
step_results = generator.generate_tokens(
    ["<s>", " What", " is", " the", " meaning", " of", " life", "?"],
    max_length=100,
    sampling_temperature=0.7
)

for step_result in step_results:
    print(step_result.token, end="", flush=True)
```
Sources: [docs/generation.md:3-33](), [examples/llama2/chat.py:42-48]()

---

## Technical Architecture

The system bridges a high-level Python API with a high-performance C++ core using `pybind11`.

### Data Flow and Entity Mapping
The following diagram illustrates how Python-level requests (Natural Language Space) map to C++ implementation entities (Code Entity Space).

**Inference Request Flow**
```mermaid
graph TD
    subgraph "Python (Natural Language Space)"
        A["ctranslate2.Translator"] --> B["translate_batch()"]
        C["ctranslate2.Generator"] --> D["generate_tokens()"]
    end

    subgraph "C++ (Code Entity Space)"
        B --> E["ctranslate2::ReplicaPool::run_translation()"]
        D --> F["ctranslate2::ReplicaPool::run_generation()"]
        E --> G["ctranslate2::models::SequenceToSequenceModel"]
        F --> H["ctranslate2::models::LanguageModel"]
        G --> I["ctranslate2::layers::Transformer"]
        H --> I
    end
    
    subgraph "Hardware Layer"
        I --> J["ctranslate2::ops::Gemm"]
        J --> K["cuBLAS / Intel MKL"]
    end
```
Sources: [python/setup.py:58-66](), [docs/generation.md:3-10](), [docs/installation.md:109-117]()

### Memory and Execution Logic
CTranslate2 manages memory via specialized allocators and utilizes a replica-based threading model for concurrency.

**Memory Management and Device Dispatch**
```mermaid
graph LR
    subgraph "Allocation Logic"
        direction TB
        L["ctranslate2::get_allocator&lt;Device::CUDA&gt;()"]
        M["ctranslate2::cuda::resolve_cuda_allocator()"]
        N["CT2_CUDA_ALLOCATOR (Env Var)"]
        
        N --> M
        M --> L
        L --> O["ctranslate2::cuda::CudaAsyncAllocator"]
        L --> P["ctranslate2::cuda::CubCachingAllocator"]
    end

    subgraph "Execution"
        Q["ctranslate2::StorageView"] -- "Manages" --> R["Memory Buffer"]
        R -- "Backend Dispatch" --> S["ctranslate2::ops::Op"]
    end
```
Sources: [src/cuda/allocator.cc:144-185](), [docs/installation.md:107-117]()

---

## Configuration

### Environment Variables
Key variables for tuning performance:
* `CT2_CUDA_ALLOCATOR`: Set to `cub_caching` or `cuda_malloc_async` [src/cuda/allocator.cc:146-149]().
* `CT2_PACKED_GEMM`: Set to `1` (default on Intel) to enable packed GEMM for MKL [docs/performance.md:11-11]().
* `CTRANSLATE2_ROOT`: Path to C++ library if installed in a custom location [python/setup.py:32-42]().

### FAQ & Troubleshooting
* **CUDA Errors:** Ensure the version of CUDA matches the wheel requirements (CUDA 12.x for latest) [docs/installation.md:18-18]().
* **Performance:** Use `int8` or `int8_float16` quantization to reduce memory and increase speed [docs/performance.md:7-7]().
* **Compatibility:** Models converted with newer versions of CTranslate2 may not load in older versions [docs/conversion.md:39-43]().

Sources: [docs/performance.md](), [docs/conversion.md](), [src/cuda/allocator.cc]()

---

# Page: Changelog and Versioning

# Changelog and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [SECURITY.md](SECURITY.md)
- [docs/faq.md](docs/faq.md)
- [docs/installation.md](docs/installation.md)
- [docs/translation.md](docs/translation.md)
- [docs/versioning.md](docs/versioning.md)
- [python/ctranslate2/converters/__init__.py](python/ctranslate2/converters/__init__.py)
- [python/ctranslate2/version.py](python/ctranslate2/version.py)
- [python/setup.py](python/setup.py)

</details>



CTranslate2 follows a structured versioning and release process to ensure stability for production inference while rapidly integrating support for new Transformer architectures and hardware optimizations.

## Versioning Policy

The project adheres to [Semantic Versioning 2.0.0](https://semver.org/) [docs/versioning.md:1-1](). This policy ensures that users can predict the impact of updates based on the version number:

*   **MAJOR**: Incremented for incompatible API changes.
*   **MINOR**: Incremented for adding functionality in a backwards-compatible manner (e.g., new model support like Gemma 4 or Qwen 3).
*   **PATCH**: Incremented for backwards-compatible bug fixes.

### Backward Compatibility Guarantees
CTranslate2 guarantees backward compatibility for specific high-level interfaces to minimize disruption for downstream applications. These include:

| Interface Type | Covered Symbols / Components |
| --- | --- |
| **Model Format** | Previously converted models remain compatible with newer engine versions [docs/versioning.md:5-5](). |
| **Python API** | All symbols under `ctranslate2.*` and `ctranslate2.converters.*` [docs/versioning.md:7-9](). |
| **C++ API** | Core classes: `Translator`, `Generator`, `Encoder`, and their associated `Options` and `Result` structures [docs/versioning.md:10-21](). |
| **CLI** | Options for the C++ translation client and Python converter scripts [docs/versioning.md:6-22](). |

Sources: [docs/versioning.md:1-25]()

## Release Tracking

The project maintains a detailed `CHANGELOG.md` at the root of the repository. It categorizes changes into "New features" and "Fixes and improvements" for every release [CHANGELOG.md:1-20]().

### Version Definition in Code
The version string is centrally defined in the Python source and synchronized with the build system.

*   **Source of Truth**: The version is defined in `python/ctranslate2/version.py` [python/ctranslate2/version.py:3-3]().
*   **Build Integration**: The `python/setup.py` script reads this file via `_get_project_version()` to populate the package metadata for PyPI [python/setup.py:23-29]().

### Version Flow Diagram
This diagram illustrates how the version information flows from the source code to the distributed packages.

**Version Distribution Architecture**
```mermaid
graph TD
    subgraph "Source Space"
        V_PY["python/ctranslate2/version.py"]
        C_LOG["CHANGELOG.md"]
    end

    subgraph "Build Space"
        S_PY["python/setup.py"]
        C_MAKE["CMakeLists.txt"]
    end

    subgraph "Distribution Space"
        WHL["Python Wheel (.whl)"]
        SO["libctranslate2.so / .dll"]
        PYPI["PyPI Package"]
    end

    V_PY -- "exec()" --> S_PY
    S_PY -- "version=" --> PYPI
    S_PY -- "metadata" --> WHL
    V_PY -- "hardcoded string" --> WHL
    C_LOG -- "release notes" --> PYPI
```
Sources: [python/ctranslate2/version.py:1-4](), [python/setup.py:23-29](), [CHANGELOG.md:1-10]()

## Notable Release History

Recent releases highlight the project's focus on hardware expansion (AMD ROCm) and support for the latest LLM architectures.

| Version | Key Changes |
| --- | --- |
| **v4.8.1** | Support for Gemma4 12B; fixed model load heap overflow [CHANGELOG.md:7-19](). |
| **v4.8.0** | Support for T5Gemma2; enabled `PACKED_GEMM` by default for Intel MKL [CHANGELOG.md:21-27](). |
| **v4.7.0** | **Major Hardware Update**: Introduced AMD GPU support via ROCm HIP [CHANGELOG.md:55-59](). |
| **v4.6.0** | Python 3.13 support; dropped Python 3.8; support for Qwen2 [CHANGELOG.md:118-125](). |
| **v4.5.0** | Upgraded to cuDNN 9; dropped cuDNN 8 support [CHANGELOG.md:133-142](). |
| **v4.4.0** | Removed Flash Attention from Python package to reduce size (remains in C++) [CHANGELOG.md:146-149](). |

Sources: [CHANGELOG.md:7-149]()

## Tracking Breaking Changes

Breaking changes are typically announced in the `CHANGELOG.md` with a "Note" or "Removed" tag.

### System Dependency Evolution
The project periodically updates its hardware and software requirements to leverage modern optimizations.

**Code to Hardware Dependency Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        CU_LOAD["CUDA_DYNAMIC_LOADING"]
        MKL_OPT["PACKED_GEMM"]
        ROCM_HIP["WITH_HIP"]
    end

    subgraph "External Hardware/Drivers"
        CUDA_12["NVIDIA CUDA 12.x"]
        MKL["Intel oneMKL"]
        ROCM["AMD ROCm 7.2+"]
    end

    CU_LOAD -.-> CUDA_12
    MKL_OPT -.-> MKL
    ROCM_HIP -.-> ROCM
```
Sources: [docs/installation.md:103-117](), [CHANGELOG.md:26-26](), [CHANGELOG.md:59-59]()

### Security and Support
Security fixes are only provided for the latest release series [SECURITY.md:3-5](). Vulnerabilities should be reported privately to the maintainers as specified in the security policy [SECURITY.md:7-12]().

Sources: [SECURITY.md:1-26]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [SECURITY.md](SECURITY.md)
- [docs/faq.md](docs/faq.md)
- [docs/installation.md](docs/installation.md)
- [docs/translation.md](docs/translation.md)
- [include/ctranslate2/encoder.h](include/ctranslate2/encoder.h)
- [include/ctranslate2/generation.h](include/ctranslate2/generation.h)
- [include/ctranslate2/translation.h](include/ctranslate2/translation.h)
- [python/cpp/encoder.cc](python/cpp/encoder.cc)
- [python/cpp/generator.cc](python/cpp/generator.cc)
- [python/cpp/replica_pool.h](python/cpp/replica_pool.h)
- [python/cpp/translator.cc](python/cpp/translator.cc)
- [python/cpp/wav2vec2.cc](python/cpp/wav2vec2.cc)
- [python/ctranslate2/version.py](python/ctranslate2/version.py)
- [python/setup.py](python/setup.py)
- [python/tests/test_translator.py](python/tests/test_translator.py)
- [src/encoder.cc](src/encoder.cc)
- [src/models/language_model.cc](src/models/language_model.cc)

</details>



This page documents the primary high-level components of CTranslate2 that users directly interact with when performing inference with transformer models. These components serve as the main entry points for translation, text generation, and other related tasks.

For details about the underlying model architecture, see [Model Architecture](#3). For information about low-level operations and optimizations, see [Data Structures and Operations](#4).

## Component Overview

CTranslate2 provides several core components, each designed for specific types of inference tasks with different transformer model architectures. The Python interface uses `ReplicaPoolHelper` [python/cpp/replica_pool.h:39-194]() to wrap the C++ core classes, providing features like model loading, unloading, and thread management.

### Architecture Mapping: Natural Language to Code Entities

The following diagram maps high-level inference concepts to their corresponding C++ and Python classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Translate Text"]
        B["Generate Text"]
        C["Transcribe Speech"]
        D["Extract Features"]
    end

    subgraph "Code Entity Space (C++)"
        A --> T["Translator"]
        B --> G["Generator"]
        C --> W["Whisper"]
        D --> E["Encoder"]
    end

    subgraph "Python Binding Layer"
        T --> TW["TranslatorWrapper"]
        G --> GW["GeneratorWrapper"]
        W --> WW["WhisperWrapper"]
        E --> EW["EncoderWrapper"]
    end

    TW -- "inherits" --> RPH["ReplicaPoolHelper"]
    GW -- "inherits" --> RPH
    WW -- "inherits" --> RPH
    EW -- "inherits" --> RPH
```
Sources: [python/cpp/translator.cc:24-25](), [python/cpp/generator.cc:10-11](), [python/cpp/replica_pool.h:39-40]()

## Translator

The `Translator` component is primarily used for sequence-to-sequence translation tasks. It works with encoder-decoder models like Transformer, BART, T5, M2M-100, and NLLB. For details, see [Translator](#2.1).

```mermaid
sequenceDiagram
    participant C as Python Client
    participant TW as TranslatorWrapper
    participant RP as ReplicaPool
    participant R as TranslatorReplica
    
    C->>TW: translate_batch(source, target_prefix, options)
    TW->>RP: translate_batch_async(source, options)
    RP->>R: run_translation(batch, options)
    
    Note over R: Performs Beam Search / Greedy Search
    
    R-->>RP: TranslationResult
    RP-->>TW: std::future<TranslationResult>
    TW-->>C: list of TranslationResult objects
```
Sources: [python/cpp/translator.cc:120-212](), [include/ctranslate2/translation.h:88-146]()

### Key Methods
- `translate_batch()`: Translates batches of tokenized text [python/cpp/translator.cc:122-212]().
- `score_batch()`: Scores existing translations against source text [python/cpp/translator.cc:214-230]().
- `translate_file()`: Processes entire text files for translation [python/cpp/translator.cc:32-118]().

## Generator

The `Generator` component is used for text generation with decoder-only language models like GPT-2, BLOOM, OPT, Llama, and Gemma. For details, see [Generator](#2.2).

### Key Methods
- `generate_batch()`: Generates text from tokenized prompts [python/cpp/generator.cc:16-79]().
- `score_batch()`: Scores existing text sequences [python/cpp/generator.cc:81-96]().
- `forward_batch()`: Performs a forward pass through the model to get logits or log-probs [python/cpp/generator.cc:98-121]().

Sources: [python/cpp/generator.cc:1-125](), [include/ctranslate2/generation.h:14-78]()

## Whisper

The `Whisper` component provides functionality for Whisper speech recognition models, supporting transcription and translation from audio features. For details, see [Whisper](#2.3).

### Key Methods
- `generate()`: Transcribes or translates audio features to text.
- `detect_language()`: Detects the language of the audio input.
- `align()`: Performs timestamp alignment for generated tokens.

Sources: [CHANGELOG.md:17-17](), [python/cpp/wav2vec2.cc:1-80]()

## Encoder

The `Encoder` component is used for encoder-only models like BERT, DistilBERT, and Wav2Vec2. It is primarily used to extract representations (embeddings) from text or audio. For details, see [Encoder](#2.4).

### Key Methods
- `forward_batch()`: Runs the encoder on tokenized input and returns hidden states [python/cpp/encoder.cc:16-43]().

Sources: [python/cpp/encoder.cc:1-70](), [include/ctranslate2/encoder.h:1-50]()

## Common Decoding Infrastructure

All core components rely on shared decoding infrastructure for generating sequences. The `DecodingOptions` [include/ctranslate2/decoding.h:120-176]() are mapped from user-facing `TranslationOptions` [include/ctranslate2/translation.h:11-86]() and `GenerationOptions` [include/ctranslate2/generation.h:14-78]().

### Search Strategies
- **Beam Search**: Controlled by `beam_size` and `patience` [include/ctranslate2/translation.h:13-16]().
- **Greedy Search**: Activated when `beam_size` is 1 [include/ctranslate2/generation.h:15-16]().
- **Sampling**: Supports `sampling_topk`, `sampling_topp` (nucleus), and `sampling_temperature` [include/ctranslate2/generation.h:44-49]().

## Asynchronous Processing

All core components support asynchronous processing through methods that return `AsyncResult` (a wrapper around `std::future`). This allows for non-blocking execution and efficient utilization of multiple model replicas.

```mermaid
classDiagram
    class ReplicaPoolHelper {
        <<template>>
        #std::unique_ptr~T~ _pool
        #std::shared_mutex _mutex
        +load_model(keep_cache)
        +unload_model(to_cpu)
        +assert_model_is_ready()
    }
    ReplicaPoolHelper <|-- TranslatorWrapper
    ReplicaPoolHelper <|-- GeneratorWrapper
```
Sources: [python/cpp/replica_pool.h:39-194](), [python/cpp/translator.cc:24-25]()

## Shared Options and Patterns

The core components share many common options and patterns:
1. **Batch Processing**: All components support processing multiple examples via `max_batch_size` and `batch_type` ("examples" or "tokens") [python/cpp/translator.cc:156-157]().
2. **Compute Type Control**: Precision can be set to `int8`, `float16`, `bfloat16`, etc., via the `compute_type` argument [python/cpp/replica_pool.h:59-59]().
3. **Device Placement**: Supports `cpu` and `cuda` (and `hip` for AMD) with specific `device_index` [python/cpp/replica_pool.h:57-58]().
4. **Parallel Execution**: Managed via `inter_threads` (number of replicas) and `intra_threads` (OpenMP threads per replica) [python/cpp/replica_pool.h:60-64]().

Sources: [python/cpp/replica_pool.h:1-198](), [python/cpp/translator.cc:120-212](), [include/ctranslate2/translation.h:11-86]()

---

# Page: Translator

# Translator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/buffered_translation_wrapper.h](include/ctranslate2/buffered_translation_wrapper.h)
- [include/ctranslate2/decoding.h](include/ctranslate2/decoding.h)
- [include/ctranslate2/models/sequence_to_sequence.h](include/ctranslate2/models/sequence_to_sequence.h)
- [include/ctranslate2/scoring.h](include/ctranslate2/scoring.h)
- [include/ctranslate2/translator.h](include/ctranslate2/translator.h)
- [src/buffered_translation_wrapper.cc](src/buffered_translation_wrapper.cc)
- [src/decoding.cc](src/decoding.cc)
- [src/models/sequence_to_sequence.cc](src/models/sequence_to_sequence.cc)
- [src/scoring.cc](src/scoring.cc)
- [src/translator.cc](src/translator.cc)
- [tests/translator_test.cc](tests/translator_test.cc)

</details>



## Purpose and Overview

The `Translator` class is the high-level component responsible for performing sequence-to-sequence translation in CTranslate2. It provides a user-friendly API for translating text using neural machine translation models with support for various decoding strategies, batching, and asynchronous processing. It inherits from `ReplicaPool` to manage multiple model instances across hardware resources.

Sources: [include/ctranslate2/translator.h:24-27](), [src/translator.cc:1-28]()

## Architecture and Components

The `Translator` class is a specialized implementation of the `ReplicaPool` template for `models::SequenceToSequenceReplica`. It manages model replicas to efficiently process translation and scoring requests in parallel.

### Class Hierarchy

```mermaid
classDiagram
    class "ReplicaPool<models::SequenceToSequenceReplica>" {
        +post_examples()
        +load_examples()
    }
    
    class "Translator" {
        +translate_batch()
        +translate_batch_async()
        +score_batch()
        +score_batch_async()
        +translate_text_file()
        +score_text_file()
    }
    
    class "SequenceToSequenceReplica" {
        <<abstract>>
        +translate()
        +score()
        #run_translation()*
        #run_scoring()*
    }
    
    class "EncoderDecoderReplica" {
        -Encoder encoder
        -Decoder decoder
        +run_translation()
        +run_scoring()
    }
    
    "ReplicaPool<models::SequenceToSequenceReplica>" <|-- "Translator"
    "SequenceToSequenceReplica" <|-- "EncoderDecoderReplica"
    "Translator" ..> "SequenceToSequenceReplica" : manages
```

Sources: [include/ctranslate2/translator.h:26-29](), [include/ctranslate2/models/sequence_to_sequence.h:45-101](), [include/ctranslate2/models/sequence_to_sequence.h:101-156]()

### Component Interactions

The `Translator` coordinates data flow between the client, the model replicas, and the underlying decoding logic.

```mermaid
sequenceDiagram
    participant Client
    participant Translator
    participant Seq2SeqReplica as models::SequenceToSequenceReplica
    participant Encoder as layers::Encoder
    participant Decoder as layers::Decoder
    participant Search as SearchStrategy
    
    Client->>Translator: translate_batch(source, options)
    Translator->>Translator: translate_batch_async()
    Translator->>Seq2SeqReplica: post_examples(batch, run_translation)
    
    Seq2SeqReplica->>Encoder: encode(source_ids)
    Encoder-->>Seq2SeqReplica: memory (storage_view)
    
    Seq2SeqReplica->>Decoder: update_output_layer()
    
    Seq2SeqReplica->>Search: decode(decoder, state, options)
    
    loop Decoding Steps
        Search->>Decoder: operator()(input, state, logits)
        Decoder-->>Search: logits
        Search->>Search: apply penalties/sampling
    end
    
    Search-->>Seq2SeqReplica: DecodingResult
    Seq2SeqReplica-->>Translator: TranslationResult
    Translator-->>Client: vector<TranslationResult>
```

Sources: [src/translator.cc:15-28](), [src/models/sequence_to_sequence.cc:304-432](), [src/decoding.cc:117-130]()

## Translation and Scoring

The `Translator` supports two primary operations: generating new sequences (Translation) and evaluating existing pairs (Scoring).

### Translation Flow
Translation uses `TranslationOptions` to control the search space. The core logic resides in `run_translation` within the model replica, which triggers the encoder-decoder loop.

- **Batching**: Supports `BatchType::Examples` or `BatchType::Tokens`.
- **Prefixes**: Users can provide `target_prefix` to constrain the start of the translation.

Sources: [src/translator.cc:15-28](), [include/ctranslate2/translator.h:30-52]()

### Scoring Flow
Scoring calculates the log-probability of a target sequence given a source sequence.

- **`score_batch`**: Takes source and target pairs and returns `ScoringResult`.
- **Token Scores**: Can return scores for every individual token in the target sequence.
- **Implementation**: Uses `score_sequences` which performs a single forward pass through the decoder using the provided target as input.

Sources: [src/translator.cc:30-43](), [src/scoring.cc:5-68](), [include/ctranslate2/scoring.h:18-32]()

## API Reference

### Key Methods

| Method | Scope | Description |
|--------|-------|-------------|
| `translate_batch` | Batch | Synchronous translation of multiple sequences. |
| `translate_batch_async` | Batch | Returns `std::future<TranslationResult>` for non-blocking execution. |
| `score_batch` | Batch | Computes log-probabilities for provided source-target pairs. |
| `translate_text_file` | File | Stream-based translation supporting raw text or tokenized files. |
| `score_text_file` | File | Evaluates translations stored in files. |

Sources: [include/ctranslate2/translator.h:30-151]()

### Execution Statistics
Methods processing files return `ExecutionStats`, tracking performance metrics.
- `num_tokens`: Total tokens processed.
- `num_examples`: Total sequences processed.
- `total_time_in_ms`: Wall-clock time for the operation.

Sources: [include/ctranslate2/translator.h:9-13]()

## Decoding Strategies

Decoding is abstracted via the `SearchStrategy` class in `ctranslate2/decoding.h`.

### Beam Search
Maintains `beam_size` candidates. It supports:
- **Length Penalty**: `(5 + L)^hp / (5 + 1)^hp` to favor longer sequences.
- **Coverage Penalty**: Uses attention history to ensure all source tokens are "covered".
- **Prefix Biasing**: Biases the search towards a specific prefix using `prefix_bias_beta`.

Sources: [src/decoding.cc:411-720](), [include/ctranslate2/decoding.h:54-86]()

### Greedy Search
A special case where `beam_size=1`. It is highly optimized for speed as it does not require hypothesis tracking or complex pruning.

Sources: [src/decoding.cc:723-814](), [include/ctranslate2/decoding.h:107-136]()

## Buffered Translation

For high-throughput scenarios (e.g., web servers), the `BufferedTranslationWrapper` can be used to collect individual requests into optimal batches.

```mermaid
graph LR
    Req1[Request 1] --> Buffer[Buffer]
    Req2[Request 2] --> Buffer
    ReqN[Request N] --> Buffer
    Buffer -->|Timeout OR Max Size| Flush[Flush Batch]
    Flush --> Trans[Translator::translate_batch_async]
```

- **`buffer_timeout_in_micros`**: Maximum time an example stays in the buffer.
- **`max_buffer_size`**: Triggers a flush when reached.

Sources: [src/buffered_translation_wrapper.cc:5-18](), [include/ctranslate2/buffered_translation_wrapper.h:15-46]()

## Performance Considerations

### Batch Types
- `BatchType::Examples`: Batching based on the number of sentences.
- `BatchType::Tokens`: Batching based on the total number of tokens (useful for maximizing GPU utilization with variable length sequences).

Sources: [src/translator.cc:11-20]()

### Asynchronous Execution
`translate_batch_async` posts examples to the `ReplicaPool` queue. Replicas on different devices or threads pick up these batches, allowing for maximum hardware saturation.

Sources: [src/translator.cc:21-28]()

## Usage Examples

### Synchronous Batch Translation
```cpp
auto model = models::Model::load("model/", Device::CUDA);
Translator translator(model);

std::vector<std::vector<std::string>> source = {{" Hello", " world", "!"}};
TranslationOptions options;
options.beam_size = 5;

auto results = translator.translate_batch(source, options);
// results[0].output() contains the best hypothesis
```
Sources: [tests/translator_test.cc:102-114]()

### Scoring a Translation
```cpp
std::vector<std::vector<std::string>> source = {{" Hello"}};
std::vector<std::vector<std::string>> target = {{" Bonjour"}};
ScoringOptions s_options;

auto scores = translator.score_batch(source, target, s_options);
float score = scores[0].normalized_score();
```
Sources: [src/translator.cc:75-82](), [include/ctranslate2/scoring.h:26-31]()

---

# Page: Generator

# Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/generation.md](docs/generation.md)
- [examples/llama2/README.md](examples/llama2/README.md)
- [examples/llama2/chat.py](examples/llama2/chat.py)
- [examples/llama2/requirements.txt](examples/llama2/requirements.txt)
- [examples/llama3/README.md](examples/llama3/README.md)
- [examples/llama3/chat.py](examples/llama3/chat.py)
- [examples/llama3/requirements.txt](examples/llama3/requirements.txt)
- [include/ctranslate2/generation.h](include/ctranslate2/generation.h)
- [include/ctranslate2/models/language_model.h](include/ctranslate2/models/language_model.h)
- [include/ctranslate2/thread_pool.h](include/ctranslate2/thread_pool.h)
- [include/ctranslate2/translation.h](include/ctranslate2/translation.h)
- [python/cpp/generator.cc](python/cpp/generator.cc)
- [python/cpp/translator.cc](python/cpp/translator.cc)
- [python/tests/test_translator.py](python/tests/test_translator.py)
- [src/models/language_model.cc](src/models/language_model.cc)
- [src/thread_pool.cc](src/thread_pool.cc)

</details>



## Purpose and Scope

The `Generator` is a core component in CTranslate2 designed for efficient text generation with decoder-only language models such as GPT, LLaMA, BLOOM, and other similar architectures. It provides an interface for generating text from language models with various decoding strategies, including beam search and sampling techniques.

Unlike the `Translator` [python/cpp/translator.cc:24-273]() which focuses on sequence-to-sequence translation, the `Generator` is specifically built for auto-regressive text generation tasks. For audio processing and speech recognition, see the `Whisper` component.

## Overview

The `Generator` provides a high-level API for generating text from language models. It encapsulates the complexity of model inference, decoding strategies, and generation parameters, offering an intuitive interface for text generation tasks.

### Natural Language to Code Entity Space: Generation Flow
This diagram maps the conceptual text generation process to the specific C++ classes and methods implemented in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Prompt / Start Tokens"]
        Strategy["Sampling / Beam Search"]
        Output["Generated Text"]
    end

    subgraph "Code Entity Space"
        Input --> GeneratorWrapper["GeneratorWrapper::generate_batch"]
        GeneratorWrapper --> ReplicaPool["ReplicaPool::generate_batch_async"]
        ReplicaPool --> DecoderReplica["models::DecoderReplica::run_generation"]
        DecoderReplica --> Decoder["layers::Decoder::forward_step"]
        Strategy --> DecodingOptions["DecodingOptions"]
        DecodingOptions --> DecodingProcess["decoding::decode"]
        DecodingProcess --> OutputResult["GenerationResult"]
        OutputResult --> Output
    end
```

Sources:
- [python/cpp/generator.cc:10-122]()
- [src/models/language_model.cc:55-101]()
- [include/ctranslate2/generation.h:14-117]()

## Generator Construction and Initialization

The `Generator` is initialized with a model path and various configuration options. The construction process involves loading the model, configuring the compute environment, and setting up execution parameters.

### System Mapping: Initialization
This diagram bridges the system-level initialization to the internal CTranslate2 class hierarchy.

```mermaid
sequenceDiagram
    participant Client as "Python/C++ Client"
    participant Wrapper as "GeneratorWrapper (generator.cc)"
    participant Pool as "ReplicaPool<Generator>"
    participant Model as "models::LanguageModel"
    participant Replica as "models::DecoderReplica"
    
    Client->>Wrapper: init(model_path, device, ...)
    Wrapper->>Pool: create_replicas()
    Pool->>Model: load_from_binary()
    Model-->>Pool: LanguageModel instance
    Pool->>Replica: create(LanguageModel, Decoder)
    Replica-->>Wrapper: initialized replicas
```

### Constructor Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model_path` | Path to the CTranslate2 model directory | Required |
| `device` | Device to use (cpu, cuda, auto) | "cpu" |
| `device_index` | Device IDs to place the generator on | 0 |
| `compute_type` | Model computation type (int8, float16, etc.) | "default" |
| `inter_threads` | Maximum number of parallel generations | 1 |
| `intra_threads` | Number of OpenMP threads per generator | 0 (auto) |
| `max_queued_batches` | Maximum numbers of batches in the queue | 0 (auto) |
| `flash_attention` | Use flash attention 2 for self-attention layer | false |
| `tensor_parallel` | Run model with tensor parallel mode | false |

Sources:
- [python/cpp/generator.cc:137-169]()
- [include/ctranslate2/models/language_model.h:87-110]()

## Text Generation Methods

The `Generator` provides several methods for text generation, each suited for different use cases.

### generate_batch
The `generate_batch` method generates text from a batch of start tokens. It is the primary method for high-throughput batch text generation [python/cpp/generator.cc:16-79]().

### generate_tokens
The `generate_tokens` method provides token-by-token generation, returning a generator that yields tokens as soon as they are produced. This is implemented as a convenience method using the internal `callback` mechanism [docs/generation.md:12-58]().

### score_batch
The `score_batch` method computes the log probabilities of token sequences. This is useful for evaluating the quality of generated text or comparing alternative completions [src/models/language_model.cc:39-53]().

### forward_batch
The `forward_batch` method runs a forward pass through the model for a batch of tokens, returning the raw `StorageView` logits or log probabilities [python/cpp/generator.cc:98-121]().

Sources:
- [python/cpp/generator.cc:16-121]()
- [src/models/language_model.cc:39-102]()
- [docs/generation.md:3-10]()

## Generation Options

The `Generator` supports a wide range of options to control the generation process. These options are specified through the `GenerationOptions` structure.

| Option | Description | Default |
|--------|-------------|---------|
| `beam_size` | Beam size for beam search (1 for greedy search) | 1 |
| `patience` | Beam search patience factor [arxiv.org/abs/2204.05424] | 1 |
| `max_length` | Maximum generation length | 512 |
| `min_length` | Minimum generation length | 0 |
| `sampling_topk` | Sample from top K candidates | 1 |
| `sampling_topp` | Nucleus sampling threshold | 1 |
| `sampling_temperature` | Sampling temperature | 1 |
| `repetition_penalty` | Penalty applied to previously generated tokens | 1 |
| `static_prompt` | Static (system) prompt to prefix all inputs | Empty |
| `cache_static_prompt` | Cache model state after static prompt | true |
| `callback` | Function called for each generated token | nullptr |

Sources:
- [include/ctranslate2/generation.h:14-78]()
- [python/cpp/generator.cc:47-73]()

## Advanced Features

### Prompt Caching
The `Generator` optimizes handling of static prompts (like system prompts in chat models) through caching. When `static_prompt` is provided and `cache_static_prompt=true`, the `LanguageModel` maintains a `DecoderStateCache` to reuse the model state across requests [include/ctranslate2/models/language_model.h:21-29]().

### Token Streaming and Callbacks
Token streaming is achieved via a `callback` function of type `std::function<bool(GenerationStepResult)>`. If the callback returns `true`, the current generation is stopped early [include/ctranslate2/generation.h:75-77]().

### Result Structures
*   **GenerationResult**: Contains `sequences` (strings), `sequences_ids` (IDs), `scores`, and `logits` [include/ctranslate2/generation.h:80-93]().
*   **GenerationStepResult**: Contains per-step metadata including `token`, `token_id`, `score`, and `is_last` [include/ctranslate2/generation.h:95-117]().

Sources:
- [include/ctranslate2/generation.h:80-117]()
- [src/models/language_model.cc:8-19]()
- [docs/generation.md:64-96]()

## Example Usage

### Python: Chat with Llama 2
```python
import ctranslate2
import sentencepiece as spm

generator = ctranslate2.Generator("llama-2-7b-chat-ct2/", device="cuda")
step_results = generator.generate_tokens(
    prompt_tokens,
    max_length=512,
    sampling_temperature=0.6,
    sampling_topk=20,
)

for step_result in step_results:
    print(step_result.token, end="", flush=True)
```

Sources:
- [examples/llama2/chat.py:42-48]()
- [docs/generation.md:18-50]()

---

# Page: Whisper

# Whisper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/layers/whisper.h](include/ctranslate2/layers/whisper.h)
- [include/ctranslate2/models/whisper.h](include/ctranslate2/models/whisper.h)
- [include/ctranslate2/ops/conv1d.h](include/ctranslate2/ops/conv1d.h)
- [python/cpp/whisper.cc](python/cpp/whisper.cc)
- [python/ctranslate2/specs/whisper_spec.py](python/ctranslate2/specs/whisper_spec.py)
- [python/tests/requirements.txt](python/tests/requirements.txt)
- [python/tests/test_transformers.py](python/tests/test_transformers.py)
- [src/dtw.cc](src/dtw.cc)
- [src/dtw.h](src/dtw.h)
- [src/layers/whisper.cc](src/layers/whisper.cc)
- [src/models/whisper.cc](src/models/whisper.cc)
- [src/ops/conv1d.cc](src/ops/conv1d.cc)
- [src/ops/conv1d_cpu.cc](src/ops/conv1d_cpu.cc)
- [src/ops/conv1d_cudnn_gpu.cu](src/ops/conv1d_cudnn_gpu.cu)
- [src/ops/conv1d_gpu.cu](src/ops/conv1d_gpu.cu)

</details>



This document provides detailed information about the Whisper component in CTranslate2, which implements OpenAI's Whisper speech recognition model. The Whisper component is designed for efficient and accurate transcription of audio, featuring multilingual capabilities, language detection, and text-audio alignment.

## Overview

The Whisper component in CTranslate2 is a C++ implementation of OpenAI's Whisper speech recognition model, providing optimized inference for audio transcription tasks. It supports both the multilingual and English-only versions of the model, with capabilities for language detection, timestamp prediction, and audio-text alignment.

```mermaid
flowchart LR
    subgraph "Audio Processing"
        Audio["Audio Input"] --> Features["Mel Spectrogram"]
        Features --> Encoder["WhisperEncoder"]
        Encoder --> EncodedFeatures["Encoded Features"]
    end

    subgraph "Text Generation"
        EncodedFeatures --> Decoder["WhisperDecoder"]
        Prompts["Prompts<br>(Task Tokens)"] --> Decoder
        Decoder --> TranscriptionOutput["Transcription Output"]
    end

    subgraph "Advanced Features"
        EncodedFeatures --> LangDetection["Language Detection"]
        EncodedFeatures --> TextAlignment["Text-Audio Alignment"]
    end
```

Sources:
- [include/ctranslate2/models/whisper.h:11-189]()
- [src/models/whisper.cc:17-849]()

## Architecture

Whisper follows the general architecture pattern of other CTranslate2 models, with a model class hierarchy and a replica pool for parallel processing.

```mermaid
classDiagram
    class Model {
        +variables
        +device()
        +compute_type()
    }
    
    class WhisperModel {
        +get_vocabulary()
        +is_quantizable()
        +is_linear_weight()
        +clone()
    }
    
    class ModelReplica {
        +forward()
    }
    
    class WhisperReplica {
        +encode()
        +generate()
        +detect_language()
        +align()
        +is_multilingual()
        +n_mels()
        +num_languages()
    }
    
    class ReplicaPool {
        +post()
        +post_batch()
    }
    
    class Whisper {
        +encode()
        +generate()
        +detect_language()
        +align()
        +is_multilingual()
        +n_mels()
        +num_languages()
    }
    
    Model <|-- WhisperModel
    ModelReplica <|-- WhisperReplica
    ReplicaPool <|-- Whisper
    WhisperModel -- WhisperReplica : creates
    Whisper *-- WhisperReplica : manages
```

Sources:
- [include/ctranslate2/models/whisper.h:82-189]()
- [src/models/whisper.cc:49-102]()

### Key Components

1.  **`WhisperModel`**: Extends the base `Model` class, providing Whisper-specific model operations like vocabulary loading and quantization logic [include/ctranslate2/models/whisper.h:82-100]().
2.  **`WhisperReplica`**: Contains the `WhisperEncoder` and `WhisperDecoder` components, performing the actual inference [src/models/whisper.cc:59-78]().
3.  **`Whisper`**: Manages a pool of replicas (`ReplicaPool<WhisperReplica>`) for parallel processing of multiple requests [include/ctranslate2/models/whisper.h:158-188]().
4.  **`WhisperOptions`**: Configuration options for generation, including beam size, penalties, and sampling parameters [include/ctranslate2/models/whisper.h:11-59]().
5.  **`WhisperGenerationResult`**: Contains transcription results, including token sequences, scores, and "no speech" probabilities [include/ctranslate2/models/whisper.h:61-75]().

Sources:
- [include/ctranslate2/models/whisper.h:11-189]()
- [src/models/whisper.cc:17-102]()

## Core Functionality

### Audio Encoding

The `WhisperEncoder` processes Mel spectrogram features. It consists of two 1D convolutional layers followed by a series of Transformer encoder layers [src/layers/whisper.cc:8-23]().

```mermaid
flowchart LR
    Features["Mel Spectrogram"] --> Conv1["Conv1D (stride=1)"]
    Conv1 --> Conv2["Conv1D (stride=2)"]
    Conv2 --> Transpose["Transpose"]
    Transpose --> PosEmbedding["PositionEmbedding"]
    PosEmbedding --> TransformerLayers["TransformerEncoderLayers"]
    TransformerLayers --> LayerNorm["LayerNorm"]
    LayerNorm --> EncoderOutput["Encoder Output"]
```

Sources:
- [src/layers/whisper.cc:8-61]()
- [include/ctranslate2/layers/whisper.h:8-53]()
- [src/models/whisper.cc:80-105]()

### Speech Transcription

The `generate` method transcribes audio to text. It can take initial prompts (task tokens) and uses the `WhisperDecoder` to predict subsequent tokens [src/models/whisper.cc:121-130]().

```mermaid
sequenceDiagram
    participant Client
    participant WhisperReplica
    participant WhisperEncoder
    participant WhisperDecoder
    participant DecodingEngine

    Client->>WhisperReplica: generate(features, prompts, options)
    WhisperReplica->>WhisperReplica: maybe_encode(features)
    WhisperReplica->>WhisperDecoder: initial_state()
    
    alt prompts provided
        WhisperReplica->>WhisperDecoder: forward_prompt(prompts, state)
    end
    
    WhisperReplica->>DecodingEngine: decode(decoder, state, start_tokens, options)
    DecodingEngine->>WhisperDecoder: multiple forward steps
    DecodingEngine-->>WhisperReplica: results
    WhisperReplica-->>Client: WhisperGenerationResult
```

Sources:
- [src/models/whisper.cc:229-368]()
- [src/layers/whisper.cc:64-74]()

### Language Detection

For multilingual models, Whisper detects the language by scoring language-specific tokens in a single decoder pass after the Start-of-Transcript (`SOT`) token [src/models/whisper.cc:569-638]().

Sources:
- [src/models/whisper.cc:569-638]()

### Audio-Text Alignment

The `align` function computes the correspondence between text tokens and audio frames using Dynamic Time Warping (DTW) on the cross-attention weights from the decoder [src/models/whisper.cc:420-567]().

Sources:
- [src/models/whisper.cc:420-567]()
- [src/dtw.h:1-20]()

## Implementation Details

### Convolutional Layers

The `WhisperEncoder` utilizes `Conv1D` operations. CTranslate2 provides multiple implementations for `Conv1D`:
*   **CPU**: Uses `oneDNN` (DNNL) for optimized execution [src/ops/conv1d_cpu.cc:17-114]().
*   **GPU**: Uses `cuDNN` or a custom GEMM-based implementation [src/ops/conv1d_cudnn_gpu.cu:8-140]() [src/ops/conv1d_gpu.cu:56-115]().

Sources:
- [src/ops/conv1d.cc:8-55]()
- [include/ctranslate2/ops/conv1d.h:9-52]()

### Timestamp Rules

The `ApplyTimestampRules` class (internal to `whisper.cc`) ensures that timestamp tokens are generated according to the model's logic: they must appear in pairs and be monotonically increasing [src/models/whisper.cc:727-847]().

Sources:
- [src/models/whisper.cc:727-847]()

## Python Interface

The `Whisper` class is exposed to Python via `WhisperWrapper` in the `pybind11` module.

```mermaid
flowchart TD
    subgraph "Natural Language Space (Python)"
        PyWhisper["ctranslate2.Whisper"]
        PyGenRes["WhisperGenerationResult"]
    end
    
    subgraph "Code Entity Space (C++)"
        WhisperWrapper["WhisperWrapper"]
        WhisperPool["models::Whisper"]
        WhisperReplica["models::WhisperReplica"]
        WhisperEncoder["layers::WhisperEncoder"]
        WhisperDecoder["layers::WhisperDecoder"]
    end
    
    PyWhisper -- "calls" --> WhisperWrapper
    WhisperWrapper -- "manages" --> WhisperPool
    WhisperPool -- "posts tasks to" --> WhisperReplica
    WhisperReplica -- "uses" --> WhisperEncoder
    WhisperReplica -- "uses" --> WhisperDecoder
```

Sources:
- [python/cpp/whisper.cc:10-114]()
- [python/cpp/whisper.cc:159-368]()

### Configuration Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `beam_size` | 5 | Beam size for search (1 for greedy) [include/ctranslate2/models/whisper.h:13]() |
| `patience` | 1.0 | Beam search patience factor [include/ctranslate2/models/whisper.h:17]() |
| `length_penalty` | 1.0 | Exponential length penalty [include/ctranslate2/models/whisper.h:20]() |
| `max_length` | 448 | Maximum generation length [include/ctranslate2/models/whisper.h:30]() |
| `suppress_blank` | true | Suppress blank outputs at start [include/ctranslate2/models/whisper.h:54]() |
| `return_no_speech_prob` | false | Return probability of the `<|nospeech|>` token [include/ctranslate2/models/whisper.h:48]() |

Sources:
- [include/ctranslate2/models/whisper.h:11-59]()
- [python/cpp/whisper.cc:52-71]()

---

# Page: Encoder

# Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/encoder.h](include/ctranslate2/encoder.h)
- [include/ctranslate2/layers/encoder.h](include/ctranslate2/layers/encoder.h)
- [include/ctranslate2/layers/wav2vec2.h](include/ctranslate2/layers/wav2vec2.h)
- [include/ctranslate2/layers/wav2vec2bert.h](include/ctranslate2/layers/wav2vec2bert.h)
- [include/ctranslate2/models/wav2vec2.h](include/ctranslate2/models/wav2vec2.h)
- [python/cpp/encoder.cc](python/cpp/encoder.cc)
- [python/cpp/replica_pool.h](python/cpp/replica_pool.h)
- [python/cpp/wav2vec2.cc](python/cpp/wav2vec2.cc)
- [python/ctranslate2/specs/wav2vec2_spec.py](python/ctranslate2/specs/wav2vec2_spec.py)
- [python/ctranslate2/specs/wav2vec2bert_spec.py](python/ctranslate2/specs/wav2vec2bert_spec.py)
- [src/encoder.cc](src/encoder.cc)
- [src/layers/wav2vec2.cc](src/layers/wav2vec2.cc)
- [src/layers/wav2vec2bert.cc](src/layers/wav2vec2bert.cc)
- [src/models/wav2vec2.cc](src/models/wav2vec2.cc)
- [src/models/wav2vec2bert.cc](src/models/wav2vec2bert.cc)
- [tests/model_test.cc](tests/model_test.cc)

</details>



## Purpose and Scope

The `Encoder` class provides efficient inference for encoder-only transformer models such as BERT, RoBERTa, DistilBERT, and similar architectures. These models encode input token sequences into contextualized hidden state representations, which can be used for downstream tasks like sentence classification, token classification, named entity recognition, and feature extraction.

For sequence-to-sequence translation with encoder-decoder models, see [Translator](#2.1). For text generation with decoder-only language models, see [Generator](#2.2). For speech recognition with the Whisper model, see [Whisper](#2.3).

**Sources:** [include/ctranslate2/encoder.h:8-25](), [python/cpp/encoder.cc:65-74]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Python Layer"
        EncoderPy["ctranslate2.Encoder"]
        InputTokens["Token IDs<br/>List[List[int]]"]
        Output["EncoderForwardOutput<br/>- last_hidden_state<br/>- pooler_output"]
    end
    
    subgraph "C++ Replica Pool"
        ReplicaPool["ReplicaPool<br/>&lt;SequenceEncoderReplica&gt;"]
        Replica1["SequenceEncoderReplica 1"]
        Replica2["SequenceEncoderReplica 2"]
        ReplicaPool --> Replica1
        ReplicaPool --> Replica2
    end
    
    subgraph "Model Components"
        EncoderLayer["layers::Encoder"]
        PoolerDense["layers::Dense<br/>(pooler_dense)"]
        Embeddings["Token + Position<br/>Embeddings"]
    end
    
    subgraph "Output Computation"
        HiddenStates["Hidden States<br/>[batch, seq_len, hidden_dim]"]
        Pooled["Pooled Output<br/>[batch, hidden_dim]"]
    end
    
    InputTokens --> EncoderPy
    EncoderPy --> ReplicaPool
    Replica1 --> EncoderLayer
    Replica2 --> EncoderLayer
    
    EncoderLayer --> Embeddings
    Embeddings --> HiddenStates
    HiddenStates --> PoolerDense
    PoolerDense --> Pooled
    
    HiddenStates --> Output
    Pooled --> Output
    Output --> EncoderPy
    
    style EncoderPy fill:#ffffff
    style EncoderLayer fill:#ffffff
    style Output fill:#ffffff
```

**Encoder System Flow**: Input tokens flow through the Python API wrapper to the `ReplicaPool`, where available `SequenceEncoderReplica` instances process batches through transformer encoder layers and optional pooling, returning hidden states.

**Sources:** [include/ctranslate2/encoder.h:9-25](), [python/cpp/encoder.cc:10-45](), [python/cpp/replica_pool.h:39-194]()

---

## Python API

### Encoder Class

The `Encoder` class is instantiated by loading a converted CTranslate2 model from disk. It manages a pool of encoder replicas that can process batches concurrently.

```python
import ctranslate2

# Initialize encoder
encoder = ctranslate2.Encoder(
    model_path,
    device="cpu",
    device_index=0,
    compute_type="default",
    inter_threads=1,
    intra_threads=0
)
```

**Initialization Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_path` | `str` | Path to the CTranslate2 model directory |
| `device` | `str` | Device to use: `"cpu"`, `"cuda"`, or `"auto"` |
| `device_index` | `int` or `List[int]` | Device IDs for model placement |
| `compute_type` | `str` or `dict` | Computation type (e.g., `"int8"`, `"float16"`, `"float32"`) |
| `inter_threads` | `int` | Number of parallel workers (replicas) |
| `intra_threads` | `int` | OpenMP threads per worker (0 for automatic) |

**Sources:** [python/cpp/encoder.cc:76-108](), [python/cpp/replica_pool.h:41-70]()

---

### Forward Pass

The primary method for encoder inference is `forward_batch`, which encodes a batch of token sequences into hidden state representations.

```python
# Prepare token IDs
ids = [tokenizer(text).input_ids for text in texts]

# Forward pass
outputs = encoder.forward_batch(ids)

# Access outputs
last_hidden_state = outputs.last_hidden_state  # [batch, seq_len, hidden_dim]
pooler_output = outputs.pooler_output          # [batch, hidden_dim] (if available)
```

**Method Signature:**
- **Input:** `inputs` (Batch of string tokens, token IDs, or a dense `StorageView`)
- **Returns:** `EncoderForwardOutput` with attributes:
  - `last_hidden_state`: Hidden states from the final encoder layer
  - `pooler_output`: Optional pooled representation (typically from `[CLS]` token)

**Sources:** [python/cpp/encoder.cc:14-44](), [python/cpp/encoder.cc:125-144]()

---

## C++ Implementation Architecture

```mermaid
graph TB
    subgraph "Base Classes"
        ModelReplica["ModelReplica<br/>Base replica"]
        SequenceEncoderReplica["SequenceEncoderReplica<br/>Encoder replica interface"]
    end
    
    subgraph "Encoder Implementation"
        EncoderReplica["EncoderReplica"]
        EncoderLayer["_encoder<br/>std::unique_ptr&lt;layers::Encoder&gt;"]
        PoolerDense["_pooler_dense<br/>std::unique_ptr&lt;layers::Dense&gt;"]
    end
    
    subgraph "Forward Methods"
        ForwardBatchAsync["forward_batch_async<br/>(tokens/ids)"]
        ReplicaPool["ReplicaPool&lt;T&gt;"]
    end
    
    subgraph "Output"
        EncoderOutput["EncoderForwardOutput<br/>- last_hidden_state<br/>- pooler_output"]
    end
    
    ModelReplica --> SequenceEncoderReplica
    ReplicaPool --> ForwardBatchAsync
    SequenceEncoderReplica --> EncoderReplica
    
    EncoderReplica --> EncoderLayer
    EncoderReplica --> PoolerDense
    
    ForwardBatchAsync --> EncoderOutput
    
    style EncoderReplica fill:#ffffff
    style EncoderLayer fill:#ffffff
    style EncoderOutput fill:#ffffff
```

**Encoder Replica Class Hierarchy**: The encoder implementation follows a layered architecture where `SequenceEncoderReplica` provides the interface for processing batches, which is then utilized by the `ReplicaPool` to manage asynchronous execution.

**Sources:** [include/ctranslate2/encoder.h:9-25](), [python/cpp/encoder.cc:10-45]()

---

## Replica Classes

### SequenceEncoderReplica

Abstract base class for encoder model replicas. It provides the low-level implementation for the `Encoder` class to dispatch batches to specific hardware resources.

### Wav2Vec2Replica

A specialized replica for `Wav2Vec2` models. Unlike the general BERT-like `Encoder`, it focuses on audio feature encoding.

**Forward Implementation (`encode`):**

```cpp
StorageView encode(StorageView features, const bool to_cpu)
```

**Processing Steps:**
1. Sets the scoped device and resolves data types [src/models/wav2vec2.cc:75-77]().
2. Moves input features to the target device [src/models/wav2vec2.cc:78]().
3. Invokes the `Wav2Vec2Encoder` layer: `(*_encoder)(features, encoder_output)` [src/models/wav2vec2.cc:81]().
4. Optionally transfers the output back to CPU [src/models/wav2vec2.cc:83-88]().
5. Synchronizes the execution stream to ensure data integrity [src/models/wav2vec2.cc:91]().

**Sources:** [include/ctranslate2/models/wav2vec2.h:48-59](), [src/models/wav2vec2.cc:50-94]()

---

## Output Structure

### EncoderForwardOutput

The encoder returns an `EncoderForwardOutput` structure containing the model's representations:

```cpp
struct EncoderForwardOutput {
    StorageView last_hidden_state;  // [batch_size, sequence_length, hidden_size]
    StorageView pooler_output;      // [batch_size, hidden_size] (optional)
}
```

#### last_hidden_state

Contextualized hidden state representations from the final encoder layer for all input tokens.

**Shape:** `[batch_size, sequence_length, hidden_size]`

**Sources:** [python/cpp/encoder.cc:49-53]()

#### pooler_output

Optional sentence-level representation, typically computed by extracting the hidden state of the first token (`[CLS]`) and applying a dense layer.

**Shape:** `[batch_size, hidden_size]`

**Sources:** [python/cpp/encoder.cc:54-55]()

---

## Specialized Encoder Models

### Wav2Vec2

CTranslate2 provides specialized support for the `Wav2Vec2` architecture, which is used for speech-to-text and audio feature extraction.

```cpp
// C++ initialization
auto model = models::Model::load(model_path);
auto wav2vec2 = std::make_unique<models::Wav2Vec2Replica>(model);

// Encoding raw features
StorageView output = wav2vec2->encode(features, /*to_cpu=*/true);
```

**Implementation Details:**
- **Wav2Vec2Encoder**: Handles the multi-stage feature extraction including `Wav2Vec2LayerNormConvLayer`, `Wav2Vec2PosConvLayer`, and standard `TransformerEncoderLayer` [include/ctranslate2/layers/wav2vec2.h:55-98]().
- **Feature Projection**: Includes optional linear projection (`_fp_ff`) and layer normalization (`_fp_norm`) [src/layers/wav2vec2.cc:98-99]().
- **LM Head**: If present, the encoder can return logits directly for CTC decoding [src/layers/wav2vec2.cc:107-110]().

**Sources:** [src/layers/wav2vec2.cc:48-125](), [include/ctranslate2/layers/wav2vec2.h:55-98](), [src/models/wav2vec2.cc:68-94]()

### Wav2Vec2-BERT

CTranslate2 also implements the `Wav2Vec2BertEncoder`, which incorporates `EncoderLayer` and `AdapterLayer` for more complex speech-text modeling.

**Sources:** [src/layers/wav2vec2bert.cc:166-167]()

---

## Performance Considerations

### Replica Pool Management

The `Encoder` class inherits from `ReplicaPool`, allowing it to scale inference across multiple threads and devices.

- **Asynchronous Execution**: `forward_batch_async` returns a `std::future`, allowing the caller to continue execution while the model processes the batch [include/ctranslate2/encoder.h:13-24]().
- **Model Unloading**: Replicas can be moved to CPU or fully unloaded to free up GPU memory without losing the model context [python/cpp/replica_pool.h:110-139]().

**Sources:** [include/ctranslate2/encoder.h:9-25](), [python/cpp/replica_pool.h:39-194]()

---

## Relationship to Other Components

```mermaid
graph LR
    subgraph "Core APIs"
        Translator["Translator<br/>(EncoderDecoderReplica)"]
        Generator["Generator<br/>(DecoderReplica)"]
        Encoder["Encoder<br/>(SequenceEncoderReplica)"]
        Wav2Vec2["Wav2Vec2<br/>(Wav2Vec2Replica)"]
    end
    
    subgraph "Layer Components"
        EncoderLayer["layers::Encoder"]
        Wav2Vec2Encoder["layers::Wav2Vec2Encoder"]
    end
    
    subgraph "Base Classes"
        Model["Model"]
        ModelReplica["ModelReplica"]
    end
    
    Model --> ModelReplica
    ModelReplica --> Encoder
    ModelReplica --> Wav2Vec2
    
    Encoder --> EncoderLayer
    Wav2Vec2 --> Wav2Vec2Encoder
    
    style Encoder fill:#ffffff
```

**Component Relationships**: The `Encoder` and `Wav2Vec2` classes provide high-level interfaces for contextual embedding extraction, leveraging the specialized `layers::Encoder` implementations.

**Sources:** [include/ctranslate2/encoder.h:9](), [include/ctranslate2/models/wav2vec2.h:48-67](), [src/models/wav2vec2.cc:60-65]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/logging.h](include/ctranslate2/logging.h)
- [include/ctranslate2/models/model.h](include/ctranslate2/models/model.h)
- [include/ctranslate2/models/model_factory.h](include/ctranslate2/models/model_factory.h)
- [include/ctranslate2/models/transformer.h](include/ctranslate2/models/transformer.h)
- [src/logging.cc](src/logging.cc)
- [src/models/model.cc](src/models/model.cc)
- [src/models/model_factory.cc](src/models/model_factory.cc)
- [src/models/transformer.cc](src/models/transformer.cc)

</details>



This page documents the model architecture in CTranslate2, explaining how models are represented, loaded, and executed within the framework. The architecture forms the core foundation of CTranslate2, providing a structure for representing and manipulating Transformer-based models efficiently.

For information about model loading processes, binary versions, and compute type resolution, see [Model Loading and Initialization](#3.1). For details on the class hierarchy and the replica pattern, see [Model Types and Replicas](#3.2). For implementation details of the neural network components, see [Transformer Layers and Attention](#3.3).

## Overview

The model architecture in CTranslate2 follows a well-structured hierarchy that enables efficient inference across different model types while sharing common infrastructure. All models derive from a base `Model` class that provides functionality for loading weights, managing variables, and handling device placement.

### Model Hierarchy and Replica Association

The following diagram bridges the high-level model definitions to their corresponding runtime replicas used by the inference engines.

```mermaid
classDiagram
    class Model {
        <<Abstract>>
        +config: json
        +set_device(Device, index)
        +get_variable(name): StorageView
        +set_compute_type(ComputeType)
        +as_sequence_to_sequence()*
        +as_sequence_generator()*
        +as_sequence_encoder()*
    }
    
    class TransformerModel {
        +as_sequence_to_sequence() SequenceToSequenceReplica
    }
    
    class TransformerDecoderModel {
        +as_sequence_generator() SequenceGeneratorReplica
    }
    
    class TransformerEncoderModel {
        +as_sequence_encoder() SequenceEncoderReplica
    }

    class WhisperModel {
        +as_sequence_generator() SequenceGeneratorReplica
    }
    
    Model <|-- TransformerModel
    Model <|-- TransformerDecoderModel
    Model <|-- TransformerEncoderModel
    Model <|-- LanguageModel
    LanguageModel <|-- TransformerDecoderModel
    LanguageModel <|-- WhisperModel

    class SequenceToSequenceReplica {
        +forward()
    }
    
    class SequenceGeneratorReplica {
        +forward()
    }
    
    class SequenceEncoderReplica {
        +forward()
    }
    
    TransformerModel ..> SequenceToSequenceReplica : creates
    TransformerDecoderModel ..> SequenceGeneratorReplica : creates
    WhisperModel ..> SequenceGeneratorReplica : creates
    TransformerEncoderModel ..> SequenceEncoderReplica : creates
```

Sources: 
- [include/ctranslate2/models/model.h:30-49]()
- [include/ctranslate2/models/transformer.h:11-49]()
- [src/models/transformer.cc:82-90]()
- [src/models/transformer.cc:111-119]()
- [src/models/transformer.cc:134-142]()

## Base Model

The `Model` class [include/ctranslate2/models/model.h:30-30]() serves as the base for all model types. It manages model variables (weights and parameters), handles device placement, and provides a common interface for model-specific transformations.

### Model Variables and Storage

Model variables are stored as `StorageView` objects in an internal map `_variable_index` [include/ctranslate2/models/model.h:193-193](). These variables encompass weights, biases, and quantization scales. The `Model` class provides methods like `get_variable` [include/ctranslate2/models/model.h:122-122]() and `register_variable` [include/ctranslate2/models/model.h:166-166]() to manage this lifecycle.

```mermaid
classDiagram
    class Model {
        -unordered_map~string_shared_ptr_StorageView~ _variable_index
        -Device _device
        -ComputeType _effective_compute_type
        +register_variable(string name, StorageView variable)
        +get_variable(string name) StorageView
    }
    
    class StorageView {
        +device() Device
        +dtype() DataType
        +to(Device) StorageView
    }
    
    Model "1" o-- "*" StorageView : indexes
```

Sources:
- [include/ctranslate2/models/model.h:121-145]()
- [include/ctranslate2/models/model.h:193-193]()
- [src/models/model.cc:92-99]()

## Model Loading and Initialization

Models are instantiated through a `ModelFactory` [include/ctranslate2/models/model_factory.h:8-8]() and loaded via the static `Model::load` method [include/ctranslate2/models/model.h:32-37](). This process involves:

1.  **Serialization**: Reading the binary `model.bin` file using a `ModelReader` [src/models/model.cc:19-19]().
2.  **Versioning**: Validating the `binary_version` [include/ctranslate2/models/model.h:20-20]() and `spec_revision` [include/ctranslate2/models/model.h:57-59]().
3.  **Compute Resolution**: Resolving the effective `ComputeType` (e.g., INT8, FLOAT16) based on hardware support and user request [src/models/model.cc:184-187]().
4.  **Device Placement**: Moving variables to the target `Device` (CPU or CUDA) [src/models/model.cc:172-176]().

For a deep dive into the loading logic, see [Model Loading and Initialization](#3.1).

Sources:
- [src/models/model.cc:178-191]()
- [src/models/model_factory.cc:13-29]()

## Model Types and Replicas

CTranslate2 uses a **Replica pattern** to facilitate concurrent inference. While the `Model` object holds the heavy weights in memory, multiple `ModelReplica` instances (like `EncoderDecoderReplica` or `DecoderReplica`) are created to perform actual computation.

*   **SequenceToSequenceModel**: For translation tasks, implemented by `TransformerModel` [include/ctranslate2/models/transformer.h:11-11]().
*   **LanguageModel**: For text generation, implemented by `TransformerDecoderModel` [include/ctranslate2/models/transformer.h:29-29]() and `WhisperModel`.
*   **Encoder-only**: For feature extraction, implemented by `TransformerEncoderModel` [include/ctranslate2/models/transformer.h:41-41]().

For more information on the class hierarchy and threading model, see [Model Types and Replicas](#3.2).

Sources:
- [src/models/transformer.cc:82-90]()
- [src/models/transformer.cc:111-119]()

## Transformer Layers and Attention

The internal logic of the models is composed of high-level layers defined in the `ctranslate2::layers` namespace.

*   **Encoder/Decoder**: `TransformerEncoder` and `TransformerDecoder` [src/models/transformer.cc:85-86]() encapsulate the stack of transformer blocks.
*   **Attention Mechanisms**: Support for Multi-Head Attention (MHA), Multi-Query Attention (MQA), and Grouped-Query Attention (GQA).
*   **Positional Encodings**: Implementation of Sinusoidal, Rotary (RoPE), and ALiBi encodings.

For implementation details of these layers, see [Transformer Layers and Attention](#3.3).

Sources:
- [src/models/transformer.cc:3-3]()
- [src/models/transformer.cc:85-86]()

## Weight Quantization and Optimization

The architecture is designed to support various quantization schemes to optimize inference speed and memory footprint.

| Type | Description | File Reference |
| :--- | :--- | :--- |
| **INT8 / INT16** | Integer quantization with scaling factors. | [src/models/model.cc:21-41]() |
| **AWQ** | Activation-aware Weight Quantization (4-bit). | [include/ctranslate2/models/model.h:14-18]() |
| **Flash Attention** | Optimized attention kernels for GPU. | [include/ctranslate2/models/model.h:95-97]() |

Quantization is applied during `set_compute_type` [src/models/model.cc:178-178](), where weights are converted and, if necessary, linear weights are processed for optimization [src/models/model.cc:192-200]().

Sources:
- [src/models/model.cc:178-200]()
- [include/ctranslate2/models/model.h:14-18]()

## Summary

The CTranslate2 Model Architecture provides a robust foundation for high-performance Transformer inference. By separating weight management (`Model`) from execution logic (`Replica`) and providing a flexible layer abstraction, it supports a wide variety of modern architectures (Transformer, Whisper, Wav2Vec2) across multiple hardware backends.

---

# Page: Model Loading and Initialization

# Model Loading and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/logging.h](include/ctranslate2/logging.h)
- [include/ctranslate2/models/model.h](include/ctranslate2/models/model.h)
- [include/ctranslate2/models/model_factory.h](include/ctranslate2/models/model_factory.h)
- [include/ctranslate2/models/model_reader.h](include/ctranslate2/models/model_reader.h)
- [include/ctranslate2/models/transformer.h](include/ctranslate2/models/transformer.h)
- [include/ctranslate2/types.h](include/ctranslate2/types.h)
- [src/logging.cc](src/logging.cc)
- [src/models/model.cc](src/models/model.cc)
- [src/models/model_factory.cc](src/models/model_factory.cc)
- [src/models/model_reader.cc](src/models/model_reader.cc)
- [src/models/transformer.cc](src/models/transformer.cc)
- [src/type_dispatch.h](src/type_dispatch.h)
- [src/types.cc](src/types.cc)

</details>



## Purpose and Scope

This document details the process of loading and initializing CTranslate2 models from their binary format into memory, including version validation, compute type resolution, device placement, variable deserialization, and post-load processing. This covers the core loading mechanisms in the `Model` class and the `ModelLoader` helper class.

For information about how models are converted to CTranslate2 binary format, see [Conversion Pipeline and ModelSpec](#5.1). For details about model replicas and execution, see [Model Types and Replicas](#3.2). For quantization strategies applied during conversion, see [Quantization](#6.3).

---

## Model Loading Overview

The model loading process transforms a serialized binary model into an in-memory `Model` instance ready for inference. This involves several stages: reading the binary format, validating version compatibility, deserializing variables, resolving compute types, and applying device-specific optimizations.

### Entry Points

CTranslate2 provides two primary mechanisms for loading models:

| Entry Point | Purpose | Primary Use Case |
|------------|---------|------------------|
| `Model::load()` | Static factory method that loads a single model instance | Direct model loading from path or `ModelReader` |
| `ModelLoader` | Helper class for loading multiple replicas across devices | Production deployments with multiple GPUs or replicas |

**Sources:** [include/ctranslate2/models/model.h:32-43](), [include/ctranslate2/models/model.h:211-227]()

---

## Model Loading Flow

```mermaid
flowchart TD
    Start["Model::load()"]
    Start --> CheckDevice["Validate device and device_index<br/>via set_device_index()"]
    CheckDevice --> OpenBinary["Open model.bin via<br/>ModelReader::get_required_file()"]
    OpenBinary --> ReadHeader["Read binary header:<br/>- binary_version (uint32)<br/>- spec name (string, v2+)<br/>- spec_revision (uint32, v2+)"]
    ReadHeader --> CheckVersion["check_version():<br/>Compare saved vs current versions"]
    CheckVersion --> CreateModel["create_model(spec):<br/>Factory creates typed Model instance"]
    CreateModel --> ReadConfig["Parse config.json<br/>into model->config (JSON)"]
    ReadConfig --> ReadVars["Deserialize variables:<br/>Loop num_variables times"]
    
    ReadVars --> VarLoop["For each variable:<br/>- name (string)<br/>- rank (uint8)<br/>- dimensions (uint32[])<br/>- dtype (uint8, v4+)<br/>- data bytes"]
    VarLoop --> TensorParallel{tensor_parallel<br/>enabled?}
    TensorParallel -->|Yes| SplitVar["classify_variable():<br/>Split attention/FFN weights<br/>across world_size ranks"]
    TensorParallel -->|No| RegisterVar["register_variable()"]
    SplitVar --> RegisterVar
    
    RegisterVar --> MoreVars{More variables?}
    MoreVars -->|Yes| VarLoop
    MoreVars -->|No| SetCompute["set_compute_type():<br/>Quantize/dequantize to match<br/>requested compute type"]
    
    SetCompute --> SetDevice["set_device():<br/>Move variables to target device"]
    SetDevice --> Aliases["Register variable aliases<br/>(binary_version >= 3)"]
    Aliases --> ProcessWeights["process_linear_weights():<br/>- Pack weights for GEMM<br/>- Compute u8s8s32 compensation"]
    ProcessWeights --> Initialize["Model-specific initialize()"]
    Initialize --> Return["Return shared_ptr<const Model>"]
```

**Diagram: Model Loading Sequence**

**Sources:** [src/models/model.cc:548-779]()

---

## Binary Format Structure

CTranslate2 models are stored in a binary format optimized for fast loading and minimal parsing overhead. The format has evolved through six versions, with backward compatibility maintained through version checks.

### Binary Format Layout (Version 6)

```mermaid
graph LR
    subgraph "model.bin"
        BV["binary_version<br/>(uint32)"]
        Spec["spec<br/>(string, v2+)"]
        Rev["spec_revision<br/>(uint32, v2+)"]
        NumVars["num_variables<br/>(uint32)"]
        
        subgraph "Variable Block (repeated)"
            VName["name<br/>(string)"]
            VRank["rank<br/>(uint8)"]
            VDims["dimensions<br/>(uint32[rank])"]
            VType["dtype_id<br/>(uint8, v4+)"]
            VBytes["num_bytes<br/>(uint32)"]
            VData["data<br/>(char[num_bytes])"]
        end
        
        NumAlias["num_aliases<br/>(uint32, v3+)"]
        
        subgraph "Alias Block (repeated, v3+)"
            AName["alias<br/>(string)"]
            ATarget["variable_name<br/>(string)"]
        end
    end
    
    subgraph "config.json"
        Config["JSON configuration<br/>architecture parameters"]
    end
    
    BV --> Spec
    Spec --> Rev
    Rev --> NumVars
    NumVars --> VName
    VName --> VRank
    VRank --> VDims
    VDims --> VType
    VType --> VBytes
    VBytes --> VData
    VData --> NumAlias
    NumAlias --> AName
    AName --> ATarget
```

**Diagram: Binary Format Structure**

### File Components

| File | Purpose | Format |
|------|---------|--------|
| `model.bin` | Model weights and architecture metadata | Binary (custom format) |
| `config.json` | Human-readable configuration | JSON |
| Vocabulary files | Source/target vocabularies (optional) | Text (one token per line) or JSON |

### Version Compatibility

The version check mechanism ensures forward compatibility. Models with a `binary_version` higher than the current executable's `current_binary_version` (v6) will trigger a runtime error.

**Binary version evolution:**
- **v1**: Initial format with basic variable storage.
- **v2**: Added `spec` name and `spec_revision` fields.
- **v3**: Added variable aliasing support.
- **v4**: Added explicit `dtype` field (previously inferred from item size).
- **v5**: Enabled `round_before_cast_in_quantization()` [include/ctranslate2/models/model.h:87-89]().
- **v6**: Current version [include/ctranslate2/models/model.h:20]().

**Sources:** [src/models/model.cc:19-20](), [src/models/model.cc:455-467](), [include/ctranslate2/models/model.h:20]()

---

## Variable Deserialization

Variables are the fundamental storage units containing model parameters. Each variable is deserialized from the binary stream into a `StorageView` instance.

### Deserialization Process

```mermaid
flowchart LR
    subgraph "Binary Stream"
        Name["Variable name<br/>(string)"]
        Rank["rank (uint8)"]
        Dims["dimensions[]<br/>(uint32[rank])"]
        Dtype["dtype (uint8)"]
        NumBytes["num_bytes<br/>(uint32)"]
        Data["raw data<br/>(char[])"]
    end
    
    subgraph "Variable Construction"
        Shape["Shape<br/>(std::vector<dim_t>)"]
        Storage["StorageView<br/>(shape, dtype)"]
        Buffer["Copy data to<br/>StorageView::buffer()"]
    end
    
    subgraph "Registration"
        Index["_variable_index<br/>(unordered_map)"]
        Shared["shared_ptr<StorageView>"]
    end
    
    Name --> Shape
    Rank --> Shape
    Dims --> Shape
    Dtype --> Storage
    Shape --> Storage
    Data --> Buffer
    Storage --> Buffer
    Buffer --> Shared
    Name --> Index
    Shared --> Index
```

**Diagram: Variable Deserialization Process**

### Variable Index Structure

The `Model` class maintains variables in a hash map for efficient lookup:

```cpp
// From include/ctranslate2/models/model.h:193
std::unordered_map<std::string, std::shared_ptr<StorageView>> _variable_index;
```

The use of `shared_ptr` enables variable aliasing (multiple names pointing to the same data), which is crucial for backward compatibility across spec revisions and memory efficiency.

**Sources:** [src/models/model.cc:636-656](), [include/ctranslate2/models/model.h:193]()

---

## Compute Type Resolution

Compute type determines the precision of model weights and activations during inference. CTranslate2 resolves the effective compute type by considering the saved model format, the requested type, and hardware capabilities.

### Compute Type Resolution Flow

```mermaid
flowchart TD
    Start["set_compute_type()"]
    Start --> InferSaved["infer_compute_type():<br/>Scan _variable_index<br/>to determine saved type"]
    InferSaved --> Resolve["resolve_compute_type():<br/>_requested_compute_type,<br/>_saved_compute_type,<br/>device, device_index"]
    Resolve --> SetEffective["Set _effective_compute_type"]
    SetEffective --> UpdateWeights{update_weight<br/>parameter?}
    
    UpdateWeights -->|No| Done["Skip weight conversion"]
    UpdateWeights -->|Yes| GetDTypes["compute_type_to_data_type():<br/>weight_dtype, float_dtype"]
    
    GetDTypes --> LoopVars["For each variable in _variable_index"]
    LoopVars --> CheckQuant{is_quantizable(name)?}
    
    CheckQuant -->|Yes| EnsureDtype["ensure_dtype():<br/>Quantize/dequantize<br/>to weight_dtype"]
    CheckQuant -->|No| CheckConvert{is_float and<br/>needs conversion?}
    CheckConvert -->|Yes| ConvertFloat["Convert to float_dtype"]
    CheckConvert -->|No| NextVar
    
    EnsureDtype --> NextVar["Next variable"]
    ConvertFloat --> NextVar
    NextVar --> MoreVars{More variables?}
    MoreVars -->|Yes| LoopVars
    MoreVars -->|No| Done
```

**Diagram: Compute Type Resolution Algorithm**

### Quantization Operations During Resolution

When the effective compute type differs from the saved type, variables undergo quantization or dequantization. The quantization scale is stored as a separate variable with suffix `_scale`. If a scale is missing for `INT16`, a global default scale is used for backward compatibility [src/models/model.cc:305-319]().

**Sources:** [src/models/model.cc:176-232](), [src/models/model.cc:302-367](), [src/types.cc:156-227]()

---

## Device Placement

After deserialization and compute type resolution, variables are transferred to the target device (CPU or GPU).

### Device Transfer Strategy

```mermaid
flowchart TD
    SetDevice["set_device(device, index)"]
    SetDevice --> MoveVars["move_variables():<br/>src_device, src_index<br/>→ dst_device, dst_index"]
    
    MoveVars --> CheckSame{Same device<br/>and index?}
    CheckSame -->|Yes| Skip["Skip transfer"]
    CheckSame -->|No| CheckSrcToCPU{src != CPU<br/>&& dst == CPU?}
    
    CheckSrcToCPU -->|Yes| ScopedSrc1["ScopedDeviceSetter<br/>(src_device, src_index)"]
    ScopedSrc1 --> ToCPU["move_variables_to_device<br/>(variables, Device::CPU)"]
    ToCPU --> Sync
    
    CheckSrcToCPU -->|No| CheckCPUToDst{src == CPU<br/>&& dst != CPU?}
    CheckCPUToDst -->|Yes| ScopedDst["ScopedDeviceSetter<br/>(dst_device, dst_index)"]
    ScopedDst --> ToDevice["move_variables_to_device<br/>(variables, dst_device)"]
    ToDevice --> Sync
    
    CheckCPUToDst -->|No| Sync["synchronize_device():<br/>Wait for async deallocations"]
    Sync --> Update["Update _device<br/>and _device_index"]
```

**Diagram: Device Transfer Algorithm**

Variables are transferred using `StorageView::to()`. Scalar variables remain on CPU as they are attributes used for configuration rather than heavy computation [src/models/model.cc:95-97]().

**Sources:** [src/models/model.cc:90-123](), [src/models/model.cc:172-176]()

---

## Tensor Parallelism

When `tensor_parallel` is enabled, model variables are automatically split across multiple GPU ranks during loading.

### Variable Splitting Strategy

```mermaid
flowchart TD
    LoadVar["Load variable from binary"]
    LoadVar --> CheckTP{tensor_parallel<br/>enabled?}
    CheckTP -->|No| Register["register_variable()"]
    CheckTP -->|Yes| Classify["classify_variable(name):<br/>Match regex patterns"]
    
    Classify --> VarType{Variable Type?}
    
    VarType -->|"self_attention/linear_1/weight<br/>attention/linear_2/weight<br/>ffn/linear_1/weight"| SplitDim1["Split on inner_dim<br/>(column-wise)"]
    
    VarType -->|"self_attention/linear_0/*"| SplitQKV["Split Q, K, V heads:<br/>Handle multi_query_attention"]
    
    VarType -->|"attention/linear_1/*"| SplitKV["Split K, V"]
    
    VarType -->|"ffn/linear_0/*"| SplitDim0["Split on outer_dim<br/>(row-wise)"]
    
    VarType -->|OTHERS| NoSplit["No splitting"]
    
    SplitDim1 --> SelectRank["Select partition<br/>for current_rank"]
    SplitQKV --> SelectRank
    SplitKV --> SelectRank
    SplitDim0 --> SelectRank
    NoSplit --> Register
    SelectRank --> Register
```

**Diagram: Tensor Parallelism Variable Splitting**

For models with multi-query attention (MQA), the query heads are split across ranks while key/value heads are handled specifically to ensure correct replication or splitting [src/models/model.cc:680-706]().

**Sources:** [src/models/model.cc:469-546](), [src/models/model.cc:657-738]()

---

## Post-Load Initialization

After variables are loaded, the model undergoes additional initialization steps to prepare for efficient inference.

### Linear Weight Processing

```mermaid
flowchart LR
    subgraph "process_linear_weights()"
        Check["Check device == CPU"]
        Check --> LoopVars["For each linear weight"]
        LoopVars --> PackCheck{pack_gemm_weights()<br/>returns true?}
        
        PackCheck -->|Yes| Pack["ops::Gemm::pack_b_input():<br/>Pack for BLAS library format"]
        Pack --> RegisterPacked["register_variable<br/>(name + '_packed')"]
        RegisterPacked --> RemoveOrig["remove_variable(name)"]
        
        PackCheck -->|No| U8Check{dtype == INT8<br/>&& prefer_u8s8s32?}
        U8Check -->|Yes| Compensate["ops::Gemm::compensate_u8_input():<br/>Compute u8s8s32 compensation term"]
        Compensate --> RegisterComp["register_variable<br/>(name + '_compensation')"]
    end
```

**Diagram: Linear Weight Processing**

### Weight Packing and Compensation

Weight packing is a CPU backend optimization that rearranges linear layer weights into the format preferred by the underlying BLAS library (e.g., MKL, Ruy). For `INT8` models on backends preferring unsigned-signed integer multiplication, a compensation term is precomputed using `ops::Gemm::compensate_u8_input` [src/models/model.cc:407-413]().

### Model-Specific Initialization

Each model type overrides `initialize()` to perform architecture-specific setup. For example, `TransformerModel` registers backward-compatible aliases for various attributes if the `spec_revision` is low [src/models/transformer.cc:64-80]().

**Sources:** [src/models/model.cc:386-422](), [src/models/transformer.cc:61-80](), [src/models/transformer.cc:101-109]()

---

## ModelLoader Class

`ModelLoader` is a helper class that simplifies loading multiple model replicas across devices. It optimizes memory by loading the model once per device and using `copy_to()` for subsequent replicas [src/models/model.cc:853-865]().

### ModelLoader Class Hierarchy

```mermaid
classDiagram
    class ModelLoader {
        +shared_ptr~ModelReader~ model_reader
        +Device device
        +vector~int~ device_indices
        +size_t num_replicas_per_device
        +ComputeType compute_type
        +load() vector~shared_ptr~const Model~~
    }
    
    class ModelReader {
        <<interface>>
        +get_file(filename) unique_ptr~istream~
        +get_required_file(filename, binary) unique_ptr~istream~
        +get_model_id() string
    }
    
    class ModelFileReader {
        -string _model_dir
        +get_file(filename) unique_ptr~istream~
        +get_model_id() string
    }
    
    ModelLoader --> ModelReader
    ModelReader <|-- ModelFileReader
```

**Diagram: ModelLoader Class Hierarchy**

**Sources:** [src/models/model.cc:812-886](), [include/ctranslate2/models/model.h:211-227](), [src/models/model_reader.cc:18-36]()

---

## Variable Aliasing

Variable aliasing enables multiple names to reference the same underlying `StorageView`. This is implemented by sharing `shared_ptr<StorageView>` in the `_variable_index` map [src/models/model.cc:275-280]().

### Alias Registration

```mermaid
flowchart LR
    subgraph "Binary Format v3+"
        NumAliases["num_aliases (uint32)"]
        AliasLoop["For each alias"]
        AliasName["alias name (string)"]
        VarName["target variable (string)"]
    end
    
    subgraph "Registration Process"
        Lookup["Find target in _variable_index"]
        Found{Target exists?}
        SharePtr["Share same shared_ptr<StorageView>"]
        AlsoAlias["Also alias:<br/>- alias + '_scale'<br/>- alias + '_zero'"]
    end
    
    NumAliases --> AliasLoop
    AliasLoop --> AliasName
    AliasName --> VarName
    VarName --> Lookup
    Lookup --> Found
    Found -->|Yes| SharePtr
    SharePtr --> AlsoAlias
```

**Diagram: Variable Alias Registration**

**Sources:** [src/models/model.cc:762-772](), [src/models/model.cc:275-280]()

---

## Model Class Hierarchy

CTranslate2 uses a factory pattern to instantiate the correct model class based on the `spec` name found in the binary file.

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +load() shared_ptr~const Model~
        #initialize(ModelReader)
        #register_variable(name, variable)
    }
    
    class SequenceToSequenceModel {
        #initialize(ModelReader)
    }
    
    class LanguageModel {
        #initialize(ModelReader)
    }
    
    class TransformerModel {
        +current_spec_revision() 7
        +as_sequence_to_sequence() EncoderDecoderReplica
    }
    
    class TransformerDecoderModel {
        +current_spec_revision() 8
        +as_sequence_generator() DecoderReplica
    }
    
    Model <|-- SequenceToSequenceModel
    Model <|-- LanguageModel
    SequenceToSequenceModel <|-- TransformerModel
    LanguageModel <|-- TransformerDecoderModel
```

**Diagram: Model Class Hierarchy**

The `ModelFactory` maintains a registry of supported models, including `TransformerModel`, `TransformerDecoderModel`, and `WhisperModel` [src/models/model_factory.cc:13-29]().

**Sources:** [include/ctranslate2/models/model.h:30-47](), [include/ctranslate2/models/transformer.h:11-50](), [src/models/model_factory.cc:13-29]()

---

# Page: Model Types and Replicas

# Model Types and Replicas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/devices.h](include/ctranslate2/devices.h)
- [include/ctranslate2/models/language_model.h](include/ctranslate2/models/language_model.h)
- [include/ctranslate2/models/model.h](include/ctranslate2/models/model.h)
- [include/ctranslate2/models/sequence_to_sequence.h](include/ctranslate2/models/sequence_to_sequence.h)
- [include/ctranslate2/models/transformer.h](include/ctranslate2/models/transformer.h)
- [include/ctranslate2/replica_pool.h](include/ctranslate2/replica_pool.h)
- [include/ctranslate2/thread_pool.h](include/ctranslate2/thread_pool.h)
- [src/cuda/nccl_stub.cc](src/cuda/nccl_stub.cc)
- [src/cuda/random.cu](src/cuda/random.cu)
- [src/cuda/random.h](src/cuda/random.h)
- [src/devices.cc](src/devices.cc)
- [src/models/model.cc](src/models/model.cc)
- [src/models/sequence_to_sequence.cc](src/models/sequence_to_sequence.cc)
- [src/models/transformer.cc](src/models/transformer.cc)
- [src/thread_pool.cc](src/thread_pool.cc)

</details>



## Purpose and Scope

This page explains the Model class hierarchy in CTranslate2 and the Replica pattern used for concurrent inference. CTranslate2 supports different model architectures through specialized model classes (`SequenceToSequenceModel`, `LanguageModel`, `WhisperModel`) that extend the base `Model` class. Each model type creates corresponding replica instances that handle the actual inference execution. The replica pattern enables efficient concurrent processing by allowing multiple replicas to share the same model weights while maintaining independent execution state. For information about loading models from disk, see page 3.1.

## Model Class Hierarchy

CTranslate2 uses a class hierarchy starting with the base `Model` class that specializes into different model categories and concrete implementations.

### Model Type Hierarchy Diagram

```mermaid
classDiagram
    class Model {
        +config: nlohmann::json
        +_variable_index: unordered_map
        +_device: Device
        +get_variable(name) StorageView
        +as_sequence_to_sequence() SequenceToSequenceReplica
        +as_sequence_generator() SequenceGeneratorReplica
        +as_sequence_encoder() SequenceEncoderReplica
        +set_compute_type(type, device)
        +set_device(device, index)
        +load(path, device) shared_ptr~Model~
    }
    
    class SequenceToSequenceModel {
        +_source_vocabularies: vector
        +_target_vocabulary: shared_ptr
        +get_source_vocabulary(index) Vocabulary
        +get_target_vocabulary() Vocabulary
        +with_source_bos() bool
        +with_source_eos() bool
        +decoder_start_token() string*
    }
    
    class LanguageModel {
        +_vocabulary: shared_ptr
        +_state_cache: shared_ptr
        +get_vocabulary() Vocabulary
        +get_state_cache() DecoderStateCache
    }
    
    class TransformerModel {
        +_num_heads: size_t
        +as_sequence_to_sequence() unique_ptr
        +current_spec_revision() size_t
    }
    
    class TransformerDecoderModel {
        +as_sequence_generator() unique_ptr
        +current_spec_revision() size_t
    }
    
    class TransformerEncoderModel {
        +as_sequence_encoder() unique_ptr
        +current_spec_revision() size_t
    }
    
    Model <|-- SequenceToSequenceModel
    Model <|-- LanguageModel
    SequenceToSequenceModel <|-- TransformerModel
    LanguageModel <|-- TransformerDecoderModel
    LanguageModel <|-- TransformerEncoderModel
```

Sources: [include/ctranslate2/models/model.h:30-197](), [include/ctranslate2/models/transformer.h:11-49](), [include/ctranslate2/models/sequence_to_sequence.h:13-42](), [include/ctranslate2/models/language_model.h:14-29]()

## Base Model Class

The `Model` class (defined in [include/ctranslate2/models/model.h]()) is the foundation of all model types in CTranslate2. It provides:

1. Variable management - stores model weights and parameters in `_variable_index` [include/ctranslate2/models/model.h:193]().
2. Device placement - moves model variables to CPU or GPU via `set_device` [src/models/model.cc:172-176]().
3. Compute type control - handles quantization and precision settings via `set_compute_type` [src/models/model.cc:178-232]().
4. Common functionality for all model types, including metadata like `binary_version` and `spec_revision` [include/ctranslate2/models/model.h:53-59]().

Key methods in the `Model` class include:

- `get_variable(name)`: Retrieves a specific variable (weight/bias/etc.) by name [include/ctranslate2/models/model.h:122]().
- `set_device(device, index)`: Moves model variables to a specified device [src/models/model.cc:172-176]().
- `set_compute_type(type)`: Sets computation precision (float32, int8, etc.) and updates weights if necessary [src/models/model.cc:178-232]().
- Factory methods to create specific model interfaces:
  - `as_sequence_to_sequence()` [include/ctranslate2/models/model.h:45]()
  - `as_sequence_generator()` [include/ctranslate2/models/model.h:46]()
  - `as_sequence_encoder()` [include/ctranslate2/models/model.h:47]()

Sources: [src/models/model.cc:147-232](), [include/ctranslate2/models/model.h:30-197]()

## Transformer Model Types

CTranslate2 implements three primary Transformer model architectures:

```mermaid
graph TD
    subgraph "Model Types"
        TM["TransformerModel"]
        TDM["TransformerDecoderModel"] 
        TEM["TransformerEncoderModel"]
    end
    
    subgraph "Architecture"
        ED["Encoder-Decoder"]
        DO["Decoder-Only"]
        EO["Encoder-Only"]
    end
    
    subgraph "Use Cases"
        MT["Machine Translation"]
        TG["Text Generation/LLMs"]
        TE["Embeddings/Encodings"]
    end
    
    TM --> ED
    TDM --> DO
    TEM --> EO
    
    ED --> MT
    DO --> TG
    EO --> TE
```

Sources: [src/models/transformer.cc](), [include/ctranslate2/models/transformer.h]()

### TransformerModel (Encoder-Decoder)

The `TransformerModel` implements the encoder-decoder Transformer architecture:

| Property | Value |
|----------|-------|
| Base class | `SequenceToSequenceModel` |
| Architecture | Encoder-Decoder |
| Replica type | `EncoderDecoderReplica` |
| Layer components | `TransformerEncoder` + `TransformerDecoder` |
| Used by | `Translator` |

The `as_sequence_to_sequence()` method creates an `EncoderDecoderReplica` [src/models/transformer.cc:82-90]() containing:
- `layers::TransformerEncoder` for processing source sequences.
- `layers::TransformerDecoder` for generating target sequences.

Sources: [src/models/transformer.cc:82-90](), [include/ctranslate2/models/transformer.h:11-26]()

### TransformerDecoderModel (Decoder-Only)

The `TransformerDecoderModel` implements decoder-only architectures for autoregressive generation:

| Property | Value |
|----------|-------|
| Base class | `LanguageModel` |
| Architecture | Decoder-Only |
| Replica type | `DecoderReplica` |
| Layer components | `TransformerDecoder` |
| Used by | `Generator` |

The `as_sequence_generator()` method creates a `DecoderReplica` [src/models/transformer.cc:111-119]() that uses a `layers::TransformerDecoder`.

Sources: [src/models/transformer.cc:111-119](), [include/ctranslate2/models/transformer.h:29-38]()

### TransformerEncoderModel (Encoder-Only)

The `TransformerEncoderModel` implements encoder-only architectures:

| Property | Value |
|----------|-------|
| Base class | `LanguageModel` |
| Architecture | Encoder-Only |
| Replica type | `EncoderReplica` |
| Layer components | `TransformerEncoder` |
| Used by | `Encoder` |

The `as_sequence_encoder()` method creates an `EncoderReplica` [src/models/transformer.cc:134-142]() using a `layers::TransformerEncoder`.

Sources: [src/models/transformer.cc:134-142](), [include/ctranslate2/models/transformer.h:41-49]()

## The Replica Pattern

CTranslate2 uses the Replica pattern to enable efficient concurrent inference. A replica is a lightweight execution context that references shared model weights but maintains independent inference state.

### Replica Class Hierarchy

```mermaid
classDiagram
    class ModelReplica {
        -_model: shared_ptr~const Model~
        +model() shared_ptr~const Model~
    }
    
    class SequenceToSequenceReplica {
        +score(source, target, options) vector~ScoringResult~
        +translate(source, target_prefix, options) vector~TranslationResult~
        #run_scoring(source, target, options) vector~ScoringResult~
        #run_translation(source, target_prefix, options) vector~TranslationResult~
    }
    
    class SequenceGeneratorReplica {
        +generate(start_tokens, options) vector~GenerationResult~
        +score(tokens, options) vector~ScoringResult~
        +forward(tokens, return_log_probs) StorageView
    }
    
    class SequenceEncoderReplica {
        +forward(tokens, token_type_ids) EncoderForwardOutput
    }
    
    class EncoderDecoderReplica {
        -_model: shared_ptr~SequenceToSequenceModel~
        -_encoder: unique_ptr~Encoder~
        -_decoder: unique_ptr~Decoder~
    }
    
    class DecoderReplica {
        -_model: shared_ptr~LanguageModel~
        -_decoder: unique_ptr~Decoder~
    }
    
    class EncoderReplica {
        -_model: shared_ptr~LanguageModel~
        -_encoder: unique_ptr~Encoder~
    }
    
    ModelReplica <|-- SequenceToSequenceReplica
    ModelReplica <|-- SequenceGeneratorReplica
    ModelReplica <|-- SequenceEncoderReplica
    SequenceToSequenceReplica <|-- EncoderDecoderReplica
    SequenceGeneratorReplica <|-- DecoderReplica
    SequenceEncoderReplica <|-- EncoderReplica
```

Sources: [include/ctranslate2/models/sequence_to_sequence.h:45-156](), [include/ctranslate2/models/language_model.h:33-162]()

### How Replicas Enable Concurrent Inference

The replica pattern separates **model weights** (shared, immutable) from **inference state** (per-replica, mutable):

| Aspect | Model | Replica |
|--------|-------|---------|
| **Weights** | Stored once in `_variable_index` | References `_model` weights |
| **Device placement** | Set at load time via `set_device` | Inherits from model |
| **Thread safety** | Immutable after loading | Independent per thread |
| **Created by** | `Model::load()` | `model->as_*()` factory methods |

Each replica instance contains:
- A shared pointer to the const `Model` [include/ctranslate2/models/language_model.h:82]().
- Unique instances of layer objects (`Encoder`, `Decoder`) that maintain execution state [include/ctranslate2/models/sequence_to_sequence.h:154-155]().

This design allows multiple replicas to execute concurrently on the same model without contention. The `ReplicaPool` class manages a pool of these replicas across threads [include/ctranslate2/replica_pool.h:24-154]().

Sources: [include/ctranslate2/models/sequence_to_sequence.h:133-156](), [include/ctranslate2/models/language_model.h:87-110](), [include/ctranslate2/replica_pool.h:24-154]()

### Device and Thread Management

Replicas are often associated with specific devices and threads. The `ScopedDeviceSetter` class ensures that operations within a replica occur on the correct device [include/ctranslate2/devices.h:32-53]().

For multi-GPU or multi-node execution, CTranslate2 supports **Tensor Parallelism** via `ScopedMPISetter` and NCCL integration [include/ctranslate2/devices.h:59-80]().

Sources: [src/devices.cc:141-229](), [include/ctranslate2/devices.h:32-80]()

## Model Implementation Details

### Variable Naming and Revisioning

Models support variable aliasing and name mapping to maintain compatibility across different specification revisions. For example, `TransformerModel` maps V1 variable names to the current naming convention [src/models/transformer.cc:16-33]().

### Linear Weight Processing

The model system identifies linear weights for specialized optimizations like quantization and packing. The `is_linear_weight` and `is_packable` virtual methods allow each model type to define which variables are candidates for these optimizations [src/models/transformer.cc:44-53]().

Sources: [src/models/transformer.cc:16-53](), [include/ctranslate2/models/model.h:152-162]()

---

# Page: Transformer Layers and Attention

# Transformer Layers and Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/layers/attention.h](include/ctranslate2/layers/attention.h)
- [include/ctranslate2/layers/attention_layer.h](include/ctranslate2/layers/attention_layer.h)
- [include/ctranslate2/layers/decoder.h](include/ctranslate2/layers/decoder.h)
- [include/ctranslate2/layers/flash_attention.h](include/ctranslate2/layers/flash_attention.h)
- [include/ctranslate2/layers/transformer.h](include/ctranslate2/layers/transformer.h)
- [include/ctranslate2/ops/alibi_add.h](include/ctranslate2/ops/alibi_add.h)
- [include/ctranslate2/ops/flash-attention/softmax.h](include/ctranslate2/ops/flash-attention/softmax.h)
- [include/ctranslate2/ops/flash_attention.h](include/ctranslate2/ops/flash_attention.h)
- [include/ctranslate2/ops/rotary.h](include/ctranslate2/ops/rotary.h)
- [python/ctranslate2/specs/attention_spec.py](python/ctranslate2/specs/attention_spec.py)
- [python/ctranslate2/specs/transformer_spec.py](python/ctranslate2/specs/transformer_spec.py)
- [src/layers/attention.cc](src/layers/attention.cc)
- [src/layers/attention_layer.cc](src/layers/attention_layer.cc)
- [src/layers/decoder.cc](src/layers/decoder.cc)
- [src/layers/flash_attention.cc](src/layers/flash_attention.cc)
- [src/layers/transformer.cc](src/layers/transformer.cc)
- [src/ops/alibi_add.cc](src/ops/alibi_add.cc)
- [src/ops/alibi_add_cpu.cc](src/ops/alibi_add_cpu.cc)
- [src/ops/alibi_add_gpu.cu](src/ops/alibi_add_gpu.cu)
- [src/ops/flash_attention.cc](src/ops/flash_attention.cc)
- [src/ops/flash_attention_gpu.cu](src/ops/flash_attention_gpu.cu)
- [src/ops/rotary.cc](src/ops/rotary.cc)
- [src/ops/rotary_cpu.cc](src/ops/rotary_cpu.cc)
- [src/ops/rotary_gpu.cu](src/ops/rotary_gpu.cu)
- [tools/benchmark_tensor_parallel/benchmark.py](tools/benchmark_tensor_parallel/benchmark.py)

</details>



## Purpose and Scope

This document describes the implementation of Transformer neural network layers and attention mechanisms in CTranslate2. It covers the core building blocks used by encoder-decoder models (e.g., BART, T5), decoder-only language models (e.g., GPT, Llama), and encoder-only models (e.g., BERT).

For information about how models are loaded and initialized, see [Model Loading and Initialization](3.1). For information about the high-level model types that use these layers, see [Model Types and Replicas](3.2). For details on hardware-optimized operations that these layers call, see [Operations Layer](4.2).

---

## Transformer Architecture Components

CTranslate2 implements the standard Transformer architecture with several modern variations. The main components are organized hierarchically:

### Code Entity Relationship Diagram
This diagram maps high-level Transformer concepts to the specific C++ classes and files implementing them.

```mermaid
graph TB
    subgraph "Transformer Models"
        TE["TransformerEncoder<br/>include/ctranslate2/layers/transformer.h"]
        TD["TransformerDecoder<br/>include/ctranslate2/layers/transformer.h"]
    end
    
    subgraph "Layer Building Blocks"
        TEL["TransformerEncoderLayer<br/>src/layers/transformer.cc"]
        TDL["TransformerDecoderLayer<br/>src/layers/transformer.cc"]
        FFN["FeedForwardNetwork<br/>src/layers/transformer.cc"]
    end
    
    subgraph "Attention Mechanisms"
        MHA["MultiHeadAttention<br/>src/layers/attention.cc"]
        FMHA["FlashMultiHeadAttention<br/>src/layers/flash_attention.cc"]
    end
    
    subgraph "Positional Encodings"
        RPE["RotaryEmbeddings<br/>src/layers/attention_layer.cc"]
        Alibi["Alibi<br/>src/layers/attention_layer.cc"]
        PE["PositionEncoder<br/>src/layers/common.cc"]
    end
    
    subgraph "Core Layers"
        Dense["Dense<br/>src/layers/common.cc"]
        LN["LayerNorm<br/>src/layers/common.cc"]
        Emb["Embeddings<br/>src/layers/common.cc"]
    end
    
    TE --> TEL
    TD --> TDL
    TEL --> MHA
    TEL --> FFN
    TDL --> MHA
    TDL --> FFN
    MHA --> RPE
    MHA --> Alibi
    TEL --> PE
    TDL --> PE
    FFN --> Dense
    MHA --> Dense
    MHA --> LN
    FFN --> LN
    TE --> Emb
    TD --> Emb
```

**Sources:** [include/ctranslate2/layers/transformer.h:136-234](), [src/layers/transformer.cc:54-147](), [include/ctranslate2/layers/attention.h:22-111](), [src/layers/attention.cc:1-165]()

---

## Multi-Head Attention

### Attention Variants

CTranslate2 supports three attention variants that differ in how keys and values are projected:

| Variant | Description | `num_heads_kv` | Use Case |
|---------|-------------|----------------|----------|
| **MHA** (Multi-Head Attention) | Separate K/V heads for each query head | `num_heads` | Standard Transformer models (BART, T5) |
| **MQA** (Multi-Query Attention) | Single K/V head shared across all query heads | `1` | Fast inference (GPT-BigCode, Falcon) |
| **GQA** (Grouped-Query Attention) | K/V heads grouped with multiple query heads | `< num_heads` | Balance between MHA and MQA (Llama 2) |

The attention variant is determined by the `_num_heads_kv` member variable in the `AttentionLayer` base class [include/ctranslate2/layers/attention_layer.h:68](). Multi-query attention is explicitly flagged via `_multi_query` [include/ctranslate2/layers/attention_layer.h:67]().

**Sources:** [src/layers/attention_layer.cc:134-140](), [python/ctranslate2/specs/attention_spec.py:17-108]()

### Attention Computation Flow

The `MultiHeadAttention` class implements the core attention mechanism:

```mermaid
graph TB
    Input["Input Tensor<br/>[batch, time, d_model]"]
    
    subgraph "Query/Key/Value Projection"
        QProj["Q Projection<br/>_linear[0]"]
        KVProj["K/V Projection<br/>_linear[1]"]
        Split["Split Heads<br/>split_heads()"]
    end
    
    subgraph "Optional Normalization"
        QNorm["Query Norm<br/>_q_norm"]
        KNorm["Key Norm<br/>_k_norm"]
    end
    
    subgraph "Optional Position Encoding"
        Rotary["Rotary Embeddings<br/>_rotary_embeddings"]
        AlibiAdd["ALiBi Bias<br/>_alibi"]
        RelPos["Relative Position<br/>_relative_position_keys"]
    end
    
    subgraph "Attention Computation"
        MatMul1["Q @ K^T<br/>ops::MatMul"]
        Softmax["Softmax<br/>ops::SoftMax"]
        MatMul2["Attn @ V<br/>ops::MatMul"]
    end
    
    subgraph "Output Projection"
        Combine["Combine Heads<br/>combine_heads()"]
        OutProj["Output Projection<br/>_linear[-1]"]
    end
    
    Input --> QProj
    Input --> KVProj
    QProj --> Split
    KVProj --> Split
    Split --> QNorm
    Split --> KNorm
    QNorm --> Rotary
    KNorm --> Rotary
    Rotary --> MatMul1
    MatMul1 --> AlibiAdd
    AlibiAdd --> RelPos
    RelPos --> Softmax
    Softmax --> MatMul2
    MatMul2 --> Combine
    Combine --> OutProj
    OutProj --> Output["Output Tensor"]
```

**Sources:** [src/layers/attention.cc:178-284](), [include/ctranslate2/layers/attention.h:82-96]()

### Key Implementation Details

#### Head Splitting and Combining
The `split_heads` function reshapes tensors from `[batch, time, depth]` to `[batch, num_heads, time, head_dim]` [include/ctranslate2/layers/attention.h:82-85](). The inverse operation `combine_heads` restores the original shape for output projection [include/ctranslate2/layers/attention.h:87-90]().

#### Cross-Attention Processing
The `process_cross_attention` method handles encoder-decoder attention where queries come from the decoder and keys/values come from the encoder [include/ctranslate2/layers/attention.h:69-79]().

#### Merged Encoder Attention
For performance, some models use `merged_encoder_attention` where the encoder memory's K and V projections are fused into a single `_memory_kv` dense layer [include/ctranslate2/layers/attention.h:51-53](), [include/ctranslate2/layers/attention.h:110]().

---

## Positional Encodings

### Rotary Position Embeddings (RoPE)

The `RotaryEmbeddings` class applies rotary position embeddings to query and key projections. It supports various scaling types defined in `RotaryScalingType` [include/ctranslate2/layers/attention_layer.h:72-77]():

- `Linear`: Standard linear scaling [include/ctranslate2/layers/attention_layer.h:74]().
- `Su`: Scaling as described in Su et al [include/ctranslate2/layers/attention_layer.h:75]().
- `Llama3`: Specific scaling logic for Llama 3 models [include/ctranslate2/layers/attention_layer.h:76]().

**Sources:** [src/layers/attention_layer.cc:68-109](), [include/ctranslate2/layers/attention_layer.h:79-134]()

### ALiBi (Attention with Linear Biases)

The `Alibi` class adds position-dependent biases directly to attention scores. It can use positive positions and supports scaling the bias values [include/ctranslate2/layers/attention_layer.h:137-150](). The `build_alibi` helper computes the slopes for each head based on powers of 2 [src/layers/attention_layer.cc:13-52]().

### Relative Position Encodings

CTranslate2 supports several relative position variants:
- **Symmetric**: `make_relative_positions` [src/layers/attention.cc:16-32]().
- **Asymmetric**: `make_asymmetric_relative_positions` [src/layers/attention.cc:34-49]().
- **T5-style**: `compute_relative_bias` which uses log-spaced buckets [src/layers/attention.cc:102-126]().

---

## Feed-Forward Networks

The `FeedForwardNetwork` class implements the position-wise feed-forward network found in Transformer layers [src/layers/transformer.cc:8-51]().

### Gated Linear Units (GLU)
If the model uses GLU (e.g., SwiGLU), a second linear layer `_ff1_noact` is initialized [src/layers/transformer.cc:16](). During execution, the output of `_ff1` (with activation) is multiplied by the output of `_ff1_noact` (without activation) [src/layers/transformer.cc:33-37]().

### Tensor Parallelism
If tensor parallelism is enabled, the FFN output is synchronized across ranks using a `ReduceAll` sum operation [src/layers/transformer.cc:41-47]().

**Sources:** [src/layers/transformer.cc:8-51](), [include/ctranslate2/layers/transformer.h:13-39]()

---

## Encoder and Decoder Layers

### TransformerEncoderLayer
The `TransformerEncoderLayer` class encapsulates a self-attention layer and a feed-forward network [include/ctranslate2/layers/transformer.h:41-76](). It supports a "pre-post layer norm" pattern (common in models like Gemma) where norms are applied both before and after sub-layers [src/layers/transformer.cc:87-130]().

### TransformerDecoderLayer
The `TransformerDecoderLayer` adds cross-attention (encoder attention) functionality [include/ctranslate2/layers/transformer.h:78-134]().

#### KV Caching
During iterative decoding, the decoder maintains state for keys and values. The `Decoder` base class provides `update_state` and `replicate_state` methods to manage these buffers during beam search or greedy decoding [src/layers/decoder.cc:33-63]().

**Sources:** [src/layers/transformer.cc:150-171](), [include/ctranslate2/layers/decoder.h:14-113]()

---

## Flash Attention Integration

CTranslate2 integrates Flash Attention via the `FlashMultiHeadAttention` class [src/layers/flash_attention.cc:1](). This utilizes the `FlashAttention` op which dispatches to optimized GPU kernels [src/ops/flash_attention.cc:28-30]().

### Configuration
The `Flash_fwd_params` struct is used to pass parameters like `softmax_scale`, `window_size`, and causal flags to the CUDA kernels [src/ops/flash_attention_gpu.cu:18-118](). It supports sliding window attention via `window_size_left` [src/ops/flash_attention_gpu.cu:112-114]().

**Sources:** [src/ops/flash_attention.cc:7-31](), [src/ops/flash_attention_gpu.cu:18-160]()

---

## Model Specifications

The Transformer architecture is configured through Python `LayerSpec` classes during conversion:

- `TransformerEncoderSpec`: Defines layers, heads, and positional encoding type for the encoder [python/ctranslate2/specs/transformer_spec.py:10-114]().
- `TransformerDecoderSpec`: Defines decoder-specific properties like `with_encoder_attention` and `alibi` [python/ctranslate2/specs/transformer_spec.py:117-286]().
- `MultiHeadAttentionSpec`: Detailed attention configuration including RoPE scaling factors and QK normalization [python/ctranslate2/specs/attention_spec.py:17-108]().

**Sources:** [python/ctranslate2/specs/transformer_spec.py:1-286](), [python/ctranslate2/specs/attention_spec.py:1-108]()

---

# Page: Data Structures and Operations

# Data Structures and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/layers/common.h](include/ctranslate2/layers/common.h)
- [include/ctranslate2/storage_view.h](include/ctranslate2/storage_view.h)
- [python/ctranslate2/specs/common_spec.py](python/ctranslate2/specs/common_spec.py)
- [src/layers/common.cc](src/layers/common.cc)
- [src/storage_view.cc](src/storage_view.cc)
- [tests/ops_test.cc](tests/ops_test.cc)
- [tests/storage_view_test.cc](tests/storage_view_test.cc)

</details>



## Purpose and Scope

This page provides an overview of the foundational data structures and operation primitives that power model execution in CTranslate2. The system is organized into three layers:

1. **StorageView**: The core tensor abstraction for managing multi-dimensional data with device and type information.
2. **Operations Layer**: Primitive operations (GEMM, convolutions, activations) with device dispatch.
3. **Neural Network Layers**: High-level components (Dense, LayerNorm, Embeddings) built on operations.

For information about specific hardware backends and optimizations, see [Hardware Optimization](#6). For model architecture components that use these layers, see [Model Architecture](#3).

---

## System Architecture

The data structures and operations form a three-tier architecture where higher-level abstractions are built on lower-level primitives:

```mermaid
graph TB
    subgraph "Model Architecture (Page 3)"
        TransformerLayers["TransformerEncoder<br/>TransformerDecoder<br/>MultiHeadAttention"]
    end
    
    subgraph "Neural Network Layers (Page 4.3)"
        Dense["layers::Dense<br/>src/layers/common.cc"]
        LayerNorm["layers::LayerNorm<br/>src/layers/common.cc"]
        Embeddings["layers::Embeddings<br/>src/layers/common.cc"]
        Conv1D["layers::Conv1D<br/>src/layers/common.cc"]
    end
    
    subgraph "Operations Layer (Page 4.2)"
        Gemm["ops::Gemm<br/>include/ctranslate2/ops/gemm.h"]
        LayerNormOp["ops::LayerNorm<br/>include/ctranslate2/ops/layer_norm.h"]
        Gather["ops::Gather<br/>include/ctranslate2/ops/gather.h"]
        Conv1DOp["ops::Conv1D<br/>include/ctranslate2/ops/conv1d.h"]
        Quantize["ops::Quantize<br/>ops::Dequantize"]
        Transpose["ops::Transpose"]
        Softmax["ops::SoftMax"]
    end
    
    subgraph "StorageView (Page 4.1)"
        StorageView["StorageView<br/>include/ctranslate2/storage_view.h<br/>Multi-dimensional tensor<br/>Device: CPU/CUDA<br/>Type: float32/float16/int8/etc"]
    end
    
    subgraph "Hardware Backends (Page 6)"
        CPUBackends["CPU: MKL, DNNL, OpenBLAS"]
        GPUBackends["GPU: cuBLAS, cuDNN, Flash Attention"]
    end
    
    TransformerLayers --> Dense
    TransformerLayers --> LayerNorm
    TransformerLayers --> Embeddings
    
    Dense --> Gemm
    Dense --> Quantize
    LayerNorm --> LayerNormOp
    Embeddings --> Gather
    Embeddings --> Quantize
    Conv1D --> Conv1DOp
    
    Gemm --> StorageView
    LayerNormOp --> StorageView
    Gather --> StorageView
    Conv1DOp --> StorageView
    Quantize --> StorageView
    
    Gemm --> CPUBackends
    Gemm --> GPUBackends
    LayerNormOp --> CPUBackends
    Conv1DOp --> CPUBackends
    Conv1DOp --> GPUBackends
```

**Sources:** [include/ctranslate2/storage_view.h:53-250](), [include/ctranslate2/layers/common.h:1-193](), [include/ctranslate2/ops/ops.h:1-47]()

---

## StorageView: Tensor Abstraction

`StorageView` ([include/ctranslate2/storage_view.h:53-250]()) is the fundamental data structure representing multi-dimensional tensors. It combines memory management, shape information, device location, and data type.

### Key Capabilities

| Capability | Methods | Description |
|------------|---------|-------------|
| **Memory Management** | `reserve()`, `resize()`, `release()`, `owns_data()` | Allocation, deallocation, ownership tracking |
| **Shape Operations** | `reshape()`, `expand_dims()`, `squeeze()` | Dimension manipulation |
| **Device Transfer** | `to(Device)`, `move_to()` | CPU ↔ GPU transfers |
| **Type Conversion** | `to(DataType)`, `to_float16()`, `to_float32()` | Type casting (float32 ↔ float16 ↔ bfloat16) |
| **Data Access** | `data<T>()`, `at()`, `index()`, `scalar_at()` | Typed data pointers and element access |
| **Copy Operations** | `copy_from()`, `shallow_copy()`, `sync_copy()` | Deep and shallow copying |
| **View Operations** | `view()` | Create views over existing memory |

### StorageView Structure

```mermaid
classDiagram
    class StorageView {
        -DataType _dtype
        -Device _device
        -int _device_index
        -Allocator* _allocator
        -void* _data
        -dim_t _allocated_size
        -dim_t _size
        -Shape _shape
        +StorageView(Shape, DataType, Device)
        +to(Device) StorageView
        +to(DataType) StorageView
        +reshape(Shape) StorageView
        +resize(Shape) StorageView
        +data~T~() T*
        +copy_from(StorageView) StorageView
        +device() Device
        +dtype() DataType
        +shape() Shape
        +size() dim_t
    }
    
    class DataType {
        <<enumeration>>
        FLOAT32
        FLOAT16
        BFLOAT16
        INT8
        INT16
        INT32
    }
    
    class Device {
        <<enumeration>>
        CPU
        CUDA
    }
    
    class Allocator {
        <<interface>>
        +allocate(size, device_index) void*
        +free(ptr, device_index) void
    }
    
    StorageView --> DataType
    StorageView --> Device
    StorageView --> Allocator
```

**Sources:** [include/ctranslate2/storage_view.h:53-250](), [src/storage_view.cc:11-140]()

### Construction and Initialization

StorageView supports multiple construction patterns, from raw buffer views to initialized vectors:

```cpp
// From shape (uninitialized memory)
StorageView a({4, 512}, DataType::FLOAT32, Device::CPU);

// From shape with initialization value
StorageView b({64, 64}, static_cast<float>(0.0), Device::CPU);

// From shape and data vector (copy)
StorageView c({2, 4}, std::vector<float>{1, 2, 3, 4, 5, 6, 7, 8}, Device::CPU);

// Scalar storage
StorageView scalar(3.14f, Device::CPU);

// View over existing memory (no copy)
float* existing_buffer = ...;
StorageView view({256, 768}, existing_buffer, Device::CPU);
```

**Sources:** [src/storage_view.cc:11-64](), [tests/storage_view_test.cc:4-18]()

---

## Operations Layer

The operations layer provides primitive computational kernels that are device-agnostic at the API level but dispatch to optimized implementations based on device and data type.

### Core Operations

Operations are organized into several categories:

**Linear Algebra**
- `ops::Gemm` - General matrix multiplication with optional bias, activation, and residual.
- `ops::MatMul` - Matrix multiplication.
- `ops::Conv1D` - 1D convolution.

**Tensor Manipulation**
- `ops::Transpose` - Tensor transposition.
- `ops::Concat` - Concatenation along an axis.
- `ops::Split` - Split tensor along an axis.
- `ops::Gather` - Gather elements by indices.
- `ops::Squeeze` / `ops::Unsqueeze` - Dimension manipulation.

**Normalization and Activation**
- `ops::LayerNorm` - Layer normalization.
- `ops::SoftMax` - Softmax with optional masking.
- `ops::GELU`, `ops::ReLU`, `ops::Swish`, `ops::Tanh` - Activation functions.

**Quantization**
- `ops::Quantize` - Convert float to int8/int16 with scaling.
- `ops::Dequantize` - Convert int8/int16 to float with scaling.

**Sources:** [include/ctranslate2/ops/ops.h:1-47](), [tests/ops_test.cc:6-119]()

### Operation Dispatch Mechanism

Operations use a dispatch system to select implementations based on device and data type:

```mermaid
graph LR
    subgraph "User Code"
        Call["ops::Gemm(alpha, beta)(a, b, c)"]
    end
    
    subgraph "Operation Class"
        OpGemm["ops::Gemm::operator()<br/>Runtime dispatch point"]
    end
    
    subgraph "Device Dispatch"
        DeviceSwitch["DEVICE_AND_TYPE_DISPATCH<br/>macro expands to:<br/>if (device == CPU) {...}<br/>else if (device == CUDA) {...}"]
    end
    
    subgraph "Type Dispatch"
        TypeSwitch["Template instantiation:<br/>T = float, float16_t, int8_t, etc."]
    end
    
    subgraph "Backend Implementations"
        CPUImpl["CPU: primitives~Device::CPU~::gemm<br/>Calls MKL/DNNL/OpenBLAS"]
        GPUImpl["GPU: primitives~Device::CUDA~::gemm<br/>Calls cuBLAS"]
    end
    
    Call --> OpGemm
    OpGemm --> DeviceSwitch
    DeviceSwitch --> TypeSwitch
    TypeSwitch --> CPUImpl
    TypeSwitch --> GPUImpl
```

**Sources:** [src/layers/common.cc:169-174](), [src/storage_view.cc:99-117]()

---

## Neural Network Layers

Neural network layers are high-level components that combine operations with model parameters to implement common architectural patterns.

### Layer Hierarchy

```mermaid
classDiagram
    class Layer {
        <<interface>>
        +output_type() DataType
        +output_size() dim_t
    }
    
    class Embeddings {
        -StorageView _embeddings
        -StorageView* _qscale
        -ops::Gather _gather_op
        +operator()(ids, output)
    }
    
    class Dense {
        -StorageView _weight
        -StorageView* _bias
        -StorageView* _qscale
        -ops::Gemm _gemm_op
        -ops::Quantize _quantize_op
        -ops::Dequantize _dequantize_op
        +operator()(input, output)
        +select_weights(index)
    }
    
    class LayerNorm {
        -StorageView _gamma
        -StorageView* _beta
        -float _epsilon
        +operator()(input, output)
    }
    
    class Conv1D {
        -StorageView _weight
        -StorageView* _bias
        -ops::Conv1D _conv_op
        +operator()(input, output)
    }
    
    class PositionEncoder {
        <<abstract>>
        #get_position_encoding(max_time) StorageView
        +operator()(input, index)
    }
    
    Layer <|-- Embeddings
    Layer <|-- Dense
    Layer <|-- LayerNorm
    Layer <|-- Conv1D
    Layer <|-- PositionEncoder
```

**Sources:** [include/ctranslate2/layers/common.h:46-193]()

### Dense Layer

The `layers::Dense` class implements fully-connected linear transformations. It handles both floating-point and quantized execution paths (INT8/INT16/AWQ) by wrapping `ops::Gemm` and quantization primitives.

**Sources:** [include/ctranslate2/layers/common.h:125-155]()

### Embeddings Layer

The `layers::Embeddings` class ([src/layers/common.cc:49-81]()) handles token lookup. It supports:
- Standard float lookup via `ops::Gather`.
- Quantized lookup (INT8/INT16) with automatic dequantization using stored `_qscale` values.

**Sources:** [src/layers/common.cc:49-81](), [include/ctranslate2/layers/common.h:53-65]()

### Position Encoders

The system provides multiple ways to inject positional information:
- `PositionEmbedding`: Learnable encodings loaded from the model ([src/layers/common.cc:182-185]()).
- `SinusoidalPositionEncoder`: Fixed encodings computed via sine/cosine functions ([src/layers/common.cc:204-210]()).

**Sources:** [src/layers/common.cc:151-210](), [include/ctranslate2/layers/common.h:89-123]()

---

## Memory Management

`StorageView` manages memory through device-specific allocators. It distinguishes between the logical size of the tensor and the physical allocated memory.

**Key behaviors:**
- `reserve(size)`: Reallocates only if the requested size exceeds `_allocated_size` ([src/storage_view.cc:161-171]()).
- `release()`: Frees the buffer and resets shape information ([src/storage_view.cc:151-159]()).
- `reshape(new_shape)`: Updates the shape without reallocating, provided the total size remains consistent ([src/storage_view.cc:183-217]()).

**Sources:** [src/storage_view.cc:141-217](), [include/ctranslate2/storage_view.h:104-114]()

---

## Type System and Quantization

CTranslate2 supports multiple data types with transparent conversions. `StorageView::to(DataType)` handles conversions between FLOAT32, FLOAT16, and BFLOAT16 using optimized primitives ([src/storage_view.cc:95-123]()).

For low-bit inference, the `ops::Quantize` and `ops::Dequantize` primitives are used to move between floating-point and integer domains (INT8/INT16) ([tests/ops_test.cc:109-119]()).

**Sources:** [src/storage_view.cc:95-123](), [include/ctranslate2/types.h:1-20](), [python/ctranslate2/specs/common_spec.py:27-33]()

---

# Page: StorageView

# StorageView

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/storage_view.h](include/ctranslate2/storage_view.h)
- [include/ctranslate2/types.h](include/ctranslate2/types.h)
- [python/cpp/storage_view.cc](python/cpp/storage_view.cc)
- [python/ctranslate2/__init__.py](python/ctranslate2/__init__.py)
- [python/install_requirements.txt](python/install_requirements.txt)
- [python/tests/test_spec.py](python/tests/test_spec.py)
- [python/tests/test_storage_view.py](python/tests/test_storage_view.py)
- [python/tests/test_utils.py](python/tests/test_utils.py)
- [src/storage_view.cc](src/storage_view.cc)
- [src/type_dispatch.h](src/type_dispatch.h)
- [src/types.cc](src/types.cc)
- [tests/storage_view_test.cc](tests/storage_view_test.cc)

</details>



The `StorageView` is a fundamental data structure in CTranslate2 that provides a tensor abstraction with memory management. It serves as a lightweight wrapper around allocated memory buffers with shape information and is used throughout the codebase to store and manipulate model weights, activations, and other tensor data.

## Overview

`StorageView` provides memory management capabilities with the following key features:

- Manages tensors with arbitrary shapes and dimensions.
- Supports multiple data types (`FLOAT32`, `FLOAT16`, `BFLOAT16`, `INT8`, `INT16`, `INT32`).
- Works across different devices (`CPU` and `CUDA`).
- Provides methods for reshaping, resizing, and data type conversion.
- Enables zero-copy operations with NumPy and PyTorch via array interfaces.

The `StorageView` class is a core component that underpins most operations in CTranslate2, serving as the primary tensor representation throughout the model inference process.

Sources: [include/ctranslate2/storage_view.h:46-53](), [python/cpp/storage_view.cc:114-141]()

## Class Architecture

```mermaid
classDiagram
    class StorageView {
        -DataType _dtype
        -Device _device
        -int _device_index
        -Allocator* _allocator
        -void* _data
        -dim_t _allocated_size
        -dim_t _size
        -Shape _shape
        +StorageView(DataType, Device)
        +StorageView(Shape, DataType, Device)
        +device() Device
        +dtype() DataType
        +shape() Shape
        +size() dim_t
        +rank() dim_t
        +dim(dim_t) dim_t
        +to(Device) StorageView
        +to(DataType) StorageView
        +resize(Shape) StorageView
        +reshape(Shape) StorageView
        +copy_from(StorageView) StorageView
        +release() StorageView
    }
```

The diagram above shows the key members and methods of the `StorageView` class. The private members store information about the tensor's data type, device, shape, and the actual memory buffer, while the public methods provide interfaces to access and manipulate this data.

Sources: [include/ctranslate2/storage_view.h:53-250]()

## Memory Management

`StorageView` implements a memory management system that handles allocation, deallocation, and reuse of memory buffers for tensor operations.

```mermaid
flowchart TD
    subgraph "Memory Operations"
        Constructor["StorageView(shape, type, device)"] --> |"Allocate memory"| Reserve["reserve(size)"]
        Reserve --> |"Request memory"| Allocator["_allocator->allocate()"]
        Allocator --> |"Return pointer"| Data["_data pointer"]
        Resize["resize(new_shape)"] --> |"If needed"| Reserve
        Release["release()"] --> |"Free memory"| AllocatorFree["_allocator->free()"]
        AllocatorFree --> |"Nullify"| Data
    end
    
    subgraph "Memory Ownership"
        External["External data"] --> |"view(data, shape)"| NoOwnership["No ownership (_allocator = nullptr)"]
        Constructor --> |"Set"| Ownership["Ownership (_allocator points to device allocator)"]
        NoOwnership --> |"Check with"| OwnsData["owns_data()"]
        Ownership --> |"Check with"| OwnsData
    end
```

Key aspects of `StorageView` memory management:
- Memory allocation happens on construction or when explicitly calling `reserve`. [src/storage_view.cc:161-171]()
- The `_allocator` pointer indicates ownership of the memory; if it is `nullptr`, the `StorageView` is a non-owning view. [src/storage_view.cc:173-175]()
- Memory is released when the `StorageView` is destroyed or when `release()` is called. [src/storage_view.cc:86-88](), [src/storage_view.cc:151-159]()
- Allocations are aligned by default to 64 bytes. [include/ctranslate2/storage_view.h:52-52]()

Sources: [src/storage_view.cc:86-171](), [include/ctranslate2/storage_view.h:104-114]()

## Creating StorageView Objects

`StorageView` provides multiple constructors to create tensors with different initializations:

| Constructor | Description |
|-------------|-------------|
| `StorageView(DataType, Device)` | Creates an empty storage with specified type and device. [src/storage_view.cc:11-15]() |
| `StorageView(Shape, DataType, Device)` | Creates a storage with specified shape, type, and device (uninitialized). [src/storage_view.cc:23-28]() |
| `StorageView(Shape, T init, Device)` | Creates and initializes with a scalar value. [src/storage_view.cc:30-37]() |
| `StorageView(Shape, std::vector<T>, Device)` | Creates and initializes from a vector (copy). [src/storage_view.cc:48-55]() |
| `StorageView(Shape, T* data, Device)` | Creates a view over existing data (no ownership). [src/storage_view.cc:57-63]() |
| `StorageView(const StorageView&)` | Copy constructor. [src/storage_view.cc:65-71]() |
| `StorageView(StorageView&&)` | Move constructor (transfer of ownership). [src/storage_view.cc:73-84]() |

Sources: [src/storage_view.cc:11-84](), [include/ctranslate2/storage_view.h:56-79]()

## Reshaping and Resizing

The `StorageView` class provides several methods to change the shape or size of a tensor:

```mermaid
flowchart LR
    subgraph "Shape Operations"
        Reshape["reshape(new_shape)"] --> |"Reinterpret existing data"| SameSize["Same total size"]
        Resize["resize(new_shape)"] --> |"Allocate if needed"| NewSize["New total size"]
        ExpandDims["expand_dims(dim)"] --> |"Insert dimension of size 1"| NewRank["Increase rank"]
        Squeeze["squeeze(dim)"] --> |"Remove dimension of size 1"| LowerRank["Decrease rank"]
    end
```

Key differences:
- `reshape(Shape)`: Changes shape without changing the total number of elements. It supports `-1` for a single dimension to infer its size. [src/storage_view.cc:183-217]()
- `resize(Shape)`: Can change both shape and size, potentially triggering a reallocation via `reserve`. [src/storage_view.cc:243-247]()
- `expand_dims(dim)`: Adds a dimension of size 1 at the specified position. [src/storage_view.cc:219-228]()
- `squeeze(dim)`: Removes a dimension of size 1 at the specified position. [src/storage_view.cc:230-241]()

Sources: [src/storage_view.cc:183-269](), [tests/storage_view_test.cc:27-62]()

## Device and Type Conversions

`StorageView` supports converting tensors between different devices (CPU/GPU) and data types.

```mermaid
flowchart TD
    subgraph "Device Conversion"
        CPU["StorageView (Device::CPU)"] --> |"to(Device::CUDA)"| GPU["StorageView (Device::CUDA)"]
        GPU --> |"to(Device::CPU)"| CPU
    end
    
    subgraph "Type Conversion"
        FLOAT32["DataType::FLOAT32"] --> |"to(DataType::FLOAT16)"| FLOAT16["DataType::FLOAT16"]
        FLOAT16 --> |"to(DataType::FLOAT32)"| FLOAT32
        FLOAT32 --> |"to(DataType::BFLOAT16)"| BFLOAT16["DataType::BFLOAT16"]
        BFLOAT16 --> |"to(DataType::FLOAT32)"| FLOAT32
    end
```

Conversion methods:
- `to(Device)`: Creates a copy of the `StorageView` on the specified device. [src/storage_view.cc:90-93]()
- `to(DataType)`: Creates a copy with the specified data type. It uses `DEVICE_DISPATCH` and `primitives<D>::convert` for the actual transformation. [src/storage_view.cc:95-123]()
- `move_to(Device, DataType)`: Converts in-place (reassigning `*this`) to the specified device and type. [src/storage_view.cc:133-139]()

Sources: [src/storage_view.cc:90-139](), [tests/storage_view_test.cc:67-80]()

## Data Access and Manipulation

`StorageView` provides several methods for accessing and manipulating tensor data:

| Method | Description |
|--------|-------------|
| `buffer()` | Returns a raw `void*` pointer to the data. [include/ctranslate2/storage_view.h:174-175]() |
| `data<T>()` | Returns a typed pointer `T*` to the raw data. [include/ctranslate2/storage_view.h:177-180]() |
| `index<T>(indices)` | Returns a pointer to the element at the given `std::initializer_list` of indices. [include/ctranslate2/storage_view.h:186-189]() |
| `at<T>(index)` | Returns a reference to the element at a flat index. [include/ctranslate2/storage_view.h:191-202]() |
| `as_scalar<T>()` | Returns the single value for a scalar tensor (rank 0, size 1). [include/ctranslate2/storage_view.h:215-221]() |
| `fill<T>(value)` | Fills the tensor with a scalar value using `primitives<D>::fill`. [src/storage_view.cc:327-331]() |
| `copy_from(...)` | Copies data from another `StorageView` or raw buffer, handling cross-device transfers. [src/storage_view.cc:368-429]() |

Sources: [include/ctranslate2/storage_view.h:174-237](), [src/storage_view.cc:316-429]()

## Python Integration

`StorageView` is exposed to Python via `pybind11`, allowing zero-copy interoperability with NumPy and PyTorch.

```mermaid
flowchart LR
    subgraph "Natural Language / User Space"
        NP["NumPy Array"]
        PT["PyTorch Tensor"]
    end

    subgraph "Code Entity Space (python/cpp/storage_view.cc)"
        FArray["create_view_from_array()"]
        SView["StorageView class"]
        Intf["get_array_interface()"]
    end

    NP --> |"ctranslate2.StorageView.from_array()"| FArray
    PT --> |"ctranslate2.StorageView.from_array()"| FArray
    FArray --> |"view(ptr, shape)"| SView
    SView --> |"__array_interface__"| Intf
    Intf --> |"Dictionary"| NP
```

Key Python features:
- `StorageView.from_array(array)`: Creates a `StorageView` from an object implementing the `__array_interface__` (CPU) or `__cuda_array_interface__` (CUDA). [python/cpp/storage_view.cc:58-85]()
- `__array_interface__`: Exposes CPU data to NumPy. [python/cpp/storage_view.cc:175-180]()
- `__cuda_array_interface__`: Exposes CUDA data to PyTorch/Numba. [python/cpp/storage_view.cc:182-187]()
- `dtype` and `device`: Properties to inspect the tensor metadata in Python. [python/cpp/storage_view.cc:160-173]()

Sources: [python/cpp/storage_view.cc:58-239](), [python/tests/test_storage_view.py:10-137]()

## Usage in CTranslate2

`StorageView` is the primary data structure for:
1. **Model Parameters**: Weights and biases loaded from binary files are stored in `StorageView`.
2. **Intermediate Activations**: The output of each layer (e.g., `Dense`, `Softmax`) is a `StorageView`.
3. **Cross-Device Transfer**: Models use `to(Device)` to move weights from CPU to GPU during initialization. [src/storage_view.cc:90-93]()

Its integration with `TYPE_DISPATCH` and `DEVICE_DISPATCH` allows for generic operation primitives that work across all supported types and hardwares.

Sources: [src/storage_view.cc:100-116](), [src/type_dispatch.h:60-68]()

---

# Page: Operations Layer

# Operations Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/layers/common.h](include/ctranslate2/layers/common.h)
- [include/ctranslate2/ops/activation.h](include/ctranslate2/ops/activation.h)
- [include/ctranslate2/ops/gather.h](include/ctranslate2/ops/gather.h)
- [include/ctranslate2/ops/gemm.h](include/ctranslate2/ops/gemm.h)
- [include/ctranslate2/ops/layer_norm.h](include/ctranslate2/ops/layer_norm.h)
- [include/ctranslate2/ops/matmul.h](include/ctranslate2/ops/matmul.h)
- [include/ctranslate2/ops/median_filter.h](include/ctranslate2/ops/median_filter.h)
- [include/ctranslate2/ops/multinomial.h](include/ctranslate2/ops/multinomial.h)
- [include/ctranslate2/ops/relu.h](include/ctranslate2/ops/relu.h)
- [include/ctranslate2/ops/rms_norm.h](include/ctranslate2/ops/rms_norm.h)
- [include/ctranslate2/ops/softmax.h](include/ctranslate2/ops/softmax.h)
- [include/ctranslate2/ops/tile.h](include/ctranslate2/ops/tile.h)
- [python/ctranslate2/specs/common_spec.py](python/ctranslate2/specs/common_spec.py)
- [src/layers/common.cc](src/layers/common.cc)
- [src/ops/activation.cc](src/ops/activation.cc)
- [src/ops/add.cc](src/ops/add.cc)
- [src/ops/gather.cc](src/ops/gather.cc)
- [src/ops/gather_cpu.cc](src/ops/gather_cpu.cc)
- [src/ops/gather_gpu.cu](src/ops/gather_gpu.cu)
- [src/ops/gemm.cc](src/ops/gemm.cc)
- [src/ops/layer_norm.cc](src/ops/layer_norm.cc)
- [src/ops/layer_norm_cpu.cc](src/ops/layer_norm_cpu.cc)
- [src/ops/layer_norm_gpu.cu](src/ops/layer_norm_gpu.cu)
- [src/ops/matmul.cc](src/ops/matmul.cc)
- [src/ops/mean_gpu.cu](src/ops/mean_gpu.cu)
- [src/ops/median_filter.cc](src/ops/median_filter.cc)
- [src/ops/median_filter_cpu.cc](src/ops/median_filter_cpu.cc)
- [src/ops/median_filter_gpu.cu](src/ops/median_filter_gpu.cu)
- [src/ops/mul.cc](src/ops/mul.cc)
- [src/ops/multinomial.cc](src/ops/multinomial.cc)
- [src/ops/multinomial_cpu.cc](src/ops/multinomial_cpu.cc)
- [src/ops/multinomial_gpu.cu](src/ops/multinomial_gpu.cu)
- [src/ops/relu.cc](src/ops/relu.cc)
- [src/ops/rms_norm.cc](src/ops/rms_norm.cc)
- [src/ops/rms_norm_cpu.cc](src/ops/rms_norm_cpu.cc)
- [src/ops/rms_norm_gpu.cu](src/ops/rms_norm_gpu.cu)
- [src/ops/softmax.cc](src/ops/softmax.cc)
- [src/ops/softmax_cpu.cc](src/ops/softmax_cpu.cc)
- [src/ops/softmax_gpu.cu](src/ops/softmax_gpu.cu)
- [src/ops/sub.cc](src/ops/sub.cc)
- [src/ops/tile.cc](src/ops/tile.cc)
- [src/ops/topk.cc](src/ops/topk.cc)
- [src/ops/topk_cpu.cc](src/ops/topk_cpu.cc)
- [src/ops/transpose.cc](src/ops/transpose.cc)
- [src/sampling.cc](src/sampling.cc)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/ops_test.cc](tests/ops_test.cc)

</details>



The Operations Layer provides a comprehensive set of device-agnostic primitives that power neural network computation in CTranslate2. These operations abstract away hardware-specific implementations and provide a unified interface for tensor computations on both CPU and GPU. The layer uses sophisticated dispatch mechanisms to select optimal implementations based on runtime device and compile-time data type.

For information about higher-level neural network layer abstractions built on top of operations, see [Neural Network Layers](#4.3). For details on StorageView tensor management, see [StorageView](#4.1). For hardware-specific optimizations, see [CPU Backends and ISA Dispatch](#6.1) and [GPU Acceleration](#6.2).

## Operation Primitives Overview

CTranslate2 implements over 40 distinct operation primitives, organized by functionality. All operations follow a consistent interface pattern where inputs and outputs are `StorageView` tensors, and device-specific implementations are selected automatically at runtime.

**Operation Categories:**

| Category | Operations | Header Files |
|----------|-----------|--------------|
| **Matrix Operations** | `Gemm`, `Matmul` | `gemm.h`, `matmul.h` |
| **Normalization** | `LayerNorm`, `RMSNorm`, `Softmax`, `LogSoftMax` | `layer_norm.h`, `rms_norm.h`, `softmax.h` |
| **Convolution** | `Conv1D` | `conv1d.h` |
| **Quantization** | `Quantize`, `Dequantize` | `quantize.h`, `dequantize.h` |
| **Activation** | `GELU`, `ReLU`, `Swish`, `Tanh`, `Sigmoid` | `activation.h` |
| **Element-wise** | `Add`, `Mul`, `Sub`, `BiasAdd` | `add.h`, `mul.h`, `sub.h`, `bias_add.h` |
| **Data Manipulation** | `Concat`, `Split`, `Transpose`, `Gather`, `Tile` | `concat.h`, `split.h`, `transpose.h`, `gather.h`, `tile.h` |
| **Sampling/Selection** | `TopK`, `Multinomial` | `topk.h`, `multinomial.h` |
| **Utility** | `Squeeze`, `Unsqueeze`, `MedianFilter` | `ops.h`, `median_filter.h` |

Sources: [include/ctranslate2/ops/ops.h:1-10](), [tests/ops_test.cc:4-33](), [include/ctranslate2/layers/common.h:125-190]()

### Operation Interface Pattern

All operations in CTranslate2 follow a consistent design pattern:

```mermaid
graph TB
    subgraph "Operation Base Pattern"
        OpClass["Operation Class<br/>(e.g., ops::Gemm, ops::LayerNorm)"]
        Params["Constructor Parameters<br/>(e.g., alpha, beta, epsilon)"]
        CallOp["operator() Overloads<br/>(StorageView inputs/outputs)"]
    end
    
    subgraph "Implementation Selection"
        Device["Device Selection<br/>(CPU or CUDA)"]
        Type["Type Selection<br/>(float32, float16, int8, int16)"]
        Dispatch["DEVICE_AND_FLOAT_DISPATCH<br/>or DEVICE_DISPATCH"]
    end
    
    subgraph "Backend Execution"
        CPUKernel["CPU C++ Implementation<br/>(src/ops/op_cpu.cc)"]
        GPUKernel["CUDA/HIP Kernels<br/>(src/ops/op_gpu.cu)"]
    end
    
    OpClass --> Params
    Params --> CallOp
    CallOp --> Device
    Device --> Type
    Type --> Dispatch
    
    Dispatch --> CPUKernel
    Dispatch --> GPUKernel
```

Sources: [src/ops/softmax.cc:28-47](), [src/ops/gemm.cc:50-77](), [src/ops/softmax_gpu.cu:18-31]()

## Core Operations

### Matrix Operations

#### Gemm (General Matrix Multiply)

The `ops::Gemm` operation performs general matrix multiplication with optional scaling, bias, and activation fusion: `C = alpha * op(A) * op(B) + beta * C + bias`. [include/ctranslate2/ops/gemm.h:15-30]()

**Key Features:**
- Supports transposed inputs (`trans_a`, `trans_b`). [include/ctranslate2/ops/gemm.h:19-20]()
- Optional bias addition and residual connection. [include/ctranslate2/ops/gemm.h:29-30]()
- Fused activation functions (GELU, ReLU, etc.). [src/ops/gemm.cc:76-77]()
- Pre-packed weight support for inference optimization. [src/ops/gemm.cc:109-140]()
- INT8/INT16 quantized GEMM with dynamic dequantization. [src/ops/gemm.cc:53-62]()

**Constructor Parameters:**
```cpp
Gemm(float alpha = 1,
     float beta = 1,
     bool trans_a = false,
     bool trans_b = false,
     bool a_is_packed = false,
     bool b_is_packed = false,
     const ActivationType* activation_type = nullptr)
```
Sources: [include/ctranslate2/ops/gemm.h:17-23](), [src/ops/gemm.cc:28-43]()

#### Matmul

A higher-level matrix multiplication interface that handles dimension broadcasting and batching.
Sources: [include/ctranslate2/ops/matmul.h:1-20]()

### Normalization Operations

#### LayerNorm

The `ops::LayerNorm` operation implements layer normalization: `output = gamma * (input - mean) / sqrt(variance + epsilon) + beta`. [include/ctranslate2/layers/common.h:157-169]()

**Implementation Paths:**
- **CPU**: Dispatched to `LayerNorm::compute<Device::CPU, T>`. [src/ops/layer_norm.cc:1-50]()
- **GPU**: Uses specialized CUDA kernels (`LayerNormForwardCUDAKernel`) adapted from PyTorch. [src/ops/layer_norm_gpu.cu:43-65]()

Sources: [src/ops/layer_norm_gpu.cu:85-160](), [include/ctranslate2/ops/layer_norm.h:1-30]()

#### Softmax and LogSoftMax

The `ops::SoftMax` operation normalizes logits to probabilities. The `ops::LogSoftMax` variant computes log-probabilities directly. [src/ops/softmax.cc:8-14]()

**Features:**
- Masking support via `lengths` parameter to handle variable-length sequences. [src/ops/softmax.cc:24-27]()
- GPU implementation uses `cub::BlockReduce` for efficient parallel reduction. [src/ops/softmax_gpu.cu:46-121]()

Sources: [src/ops/softmax.cc:28-47](), [src/ops/softmax_gpu.cu:18-31]()

### Quantization Operations

#### Quantize and Dequantize

The `ops::Quantize` and `ops::Dequantize` operations convert between floating-point and integer representations (INT8 or INT16). [tests/ops_test.cc:109-119]()

**Usage in Dense Layer:**
The `Dense` layer uses these ops to perform quantized matrix multiplication. [include/ctranslate2/layers/common.h:150-152]()

Sources: [src/layers/common.cc:64-81](), [include/ctranslate2/layers/common.h:150-152]()

### Activation Functions

CTranslate2 provides a unified `ActivationType` enum and a `get_activation_op` factory. [src/ops/gemm.cc:23-24]()

| Operation | Type | Source |
|-----------|------|--------|
| `ReLU` | `ActivationType::RELU` | [include/ctranslate2/ops/relu.h]() |
| `GELU` | `ActivationType::GELU` | [include/ctranslate2/ops/activation.h]() |
| `Swish` | `ActivationType::SWISH` | [include/ctranslate2/ops/activation.h]() |
| `Sigmoid` | `ActivationType::Sigmoid` | [include/ctranslate2/ops/activation.h]() |

Sources: [python/ctranslate2/specs/common_spec.py:7-16](), [src/ops/gemm.cc:11-25]()

### Data Manipulation Operations

#### Gather

Selects elements from input tensor using indices. Essential for embedding lookups. [src/layers/common.cc:64-81]()

**Optimization:**
GPU implementation uses `thrust::gather` and `thrust::transform_iterator` for parallel indexing. [src/ops/gather_gpu.cu:42-50]()

Sources: [src/ops/gather_gpu.cu:52-91](), [include/ctranslate2/ops/gather.h:1-25]()

#### Split and Concat

- `ops::Split`: Divides a tensor along an axis. [tests/ops_test.cc:35-55]()
- `ops::Concat`: Merges tensors along an axis. [src/layers/common.cc:139-142]()

Sources: [tests/ops_test.cc:226-341](), [src/layers/common.cc:139-142]()

## Device and Type Dispatch Mechanism

CTranslate2 uses a macro-based dispatch system to resolve the correct `compute` function based on the runtime `Device` and `DataType`.

```mermaid
graph LR
    subgraph "Code Entity Space"
        SV["StorageView"]
        DS["DEVICE_AND_FLOAT_DISPATCH"]
        Comp["Op::compute&lt;D, T&gt;"]
        Prim["primitives&lt;D&gt;::gemm"]
    end

    subgraph "Natural Language Space"
        Data["Tensor Data"]
        Logic["Dispatch Logic"]
        Impl["Device Implementation"]
        Backend["Hardware Backend"]
    end

    SV --- Data
    DS --- Logic
    Comp --- Impl
    Prim --- Backend

    SV --> DS
    DS --> Comp
    Comp --> Prim
```

### Dispatch Macros

1. **`DEVICE_DISPATCH`**: Dispatches based on device only. [src/ops/gemm.cc:55]()
2. **`DEVICE_AND_FLOAT_DISPATCH`**: Dispatches based on device and floating-point types (float32, float16, bfloat16). [src/ops/softmax.cc:46]()
3. **`DEVICE_AND_TYPE_DISPATCH`**: Full dispatch for all supported types. [src/layers/common.cc:169]()

Sources: [src/ops/gemm.cc:53-74](), [src/ops/softmax.cc:46-47](), [src/layers/common.cc:169-173]()

## Usage Patterns in Neural Network Layers

### Pattern: Fused Operations

The `ops::Gemm` implementation often fuses bias addition and activation to reduce memory bandwidth. [src/ops/gemm.cc:11-25]()

```cpp
// Logic from src/ops/gemm.cc
void apply_bias_and_activation(StorageView& x,
                               const StorageView* bias,
                               const ActivationType* activation_type,
                               const StorageView* residual,
                               const dim_t axis) {
  if (bias) {
    const BiasAdd bias_add_op(activation_type, axis);
    bias_add_op(x, *bias, x, residual);
  } else {
    if (residual) Add()(*residual, x, x);
    if (activation_type) get_activation_op(*activation_type)(x, x);
  }
}
```
Sources: [src/ops/gemm.cc:11-25](), [include/ctranslate2/ops/gemm.h:9-13]()

### Pattern: Embedding Lookup

The `Embeddings` layer uses `ops::Gather` to retrieve vectors. If weights are quantized, it follows the lookup with a `Dequantize` operation. [src/layers/common.cc:64-81]()

Sources: [src/layers/common.cc:64-81](), [include/ctranslate2/layers/common.h:53-65]()

## Specialized Operations

### Multinomial Sampling

Used in decoding, the `ops::Multinomial` operation samples indices. The GPU version uses `curand` for random number generation and `cub::BlockScan` for cumulative probability calculation. [src/ops/multinomial_gpu.cu:33-71]()

Sources: [src/ops/multinomial_gpu.cu:1-108](), [include/ctranslate2/ops/multinomial.h:1-20]()

### Median Filter

Used in Whisper models for alignment smoothing. [tests/ops_test.cc:128-147]()
Sources: [src/ops/median_filter.cc:1-50](), [include/ctranslate2/ops/median_filter.h:1-20]()

### TopK

Computes the largest $k$ elements. CPU implementation is optimized for sequence decoding. [src/ops/topk_cpu.cc:1-50]()
Sources: [include/ctranslate2/ops/topk.h:1-20](), [src/ops/topk.cc:1-30]()

---

# Page: Neural Network Layers

# Neural Network Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/layers/common.h](include/ctranslate2/layers/common.h)
- [include/ctranslate2/layers/whisper.h](include/ctranslate2/layers/whisper.h)
- [include/ctranslate2/ops/conv1d.h](include/ctranslate2/ops/conv1d.h)
- [include/ctranslate2/padder.h](include/ctranslate2/padder.h)
- [include/ctranslate2/vocabulary.h](include/ctranslate2/vocabulary.h)
- [include/ctranslate2/vocabulary_map.h](include/ctranslate2/vocabulary_map.h)
- [python/ctranslate2/specs/common_spec.py](python/ctranslate2/specs/common_spec.py)
- [src/layers/common.cc](src/layers/common.cc)
- [src/layers/whisper.cc](src/layers/whisper.cc)
- [src/ops/conv1d.cc](src/ops/conv1d.cc)
- [src/ops/conv1d_cpu.cc](src/ops/conv1d_cpu.cc)
- [src/ops/conv1d_cudnn_gpu.cu](src/ops/conv1d_cudnn_gpu.cu)
- [src/ops/conv1d_gpu.cu](src/ops/conv1d_gpu.cu)
- [src/padder.cc](src/padder.cc)
- [src/vocabulary.cc](src/vocabulary.cc)
- [src/vocabulary_map.cc](src/vocabulary_map.cc)
- [tests/layers_test.cc](tests/layers_test.cc)
- [tests/ops_test.cc](tests/ops_test.cc)

</details>



## Purpose and Scope

This document details the high-level layer abstractions in CTranslate2 that implement neural network components. These layers build on top of the operations primitives (covered in page 4.2) and provide reusable building blocks for constructing neural network models.

Layers in CTranslate2 are C++ classes that encapsulate specific neural network functionality, handling weight management, forward pass computation, and integration with the model system. They are instantiated from model specifications during model loading (covered in page 3.1).

## Overview

Neural network layers in CTranslate2 follow a consistent architecture pattern:

```mermaid
graph TB
    subgraph "Layer Architecture"
        Layer["Layer (Base Class)<br/>output_type(), output_size()"]
        
        CommonLayers["Common Layers"]
        PositionLayers["Position Encoders"]
        AttentionLayers["Attention Layers"]
        TransformerLayers["Transformer Composite Layers"]
        
        Layer --> CommonLayers
        Layer --> PositionLayers
        Layer --> AttentionLayers
        Layer --> TransformerLayers
        
        CommonLayers --> Dense["Dense<br/>Linear transformation"]
        CommonLayers --> Embeddings["Embeddings<br/>Token embeddings"]
        CommonLayers --> LayerNorm["LayerNorm<br/>Normalization"]
        CommonLayers --> Conv1D["Conv1D<br/>1D convolution"]
        
        PositionLayers --> PositionEmbedding["PositionEmbedding<br/>Learned positions"]
        PositionLayers --> SinusoidalPositionEncoder["SinusoidalPositionEncoder<br/>Sinusoidal positions"]
        
        AttentionLayers --> MultiHeadAttention["MultiHeadAttention<br/>MHA/MQA/GQA"]
        
        TransformerLayers --> FeedForwardNetwork["FeedForwardNetwork<br/>FFN block"]
        TransformerLayers --> TransformerEncoderLayer["TransformerEncoderLayer<br/>Full encoder layer"]
        TransformerLayers --> TransformerDecoderLayer["TransformerDecoderLayer<br/>Full decoder layer"]
    end
    
    subgraph "Dependencies"
        Operations["Operations<br/>(ops::Gemm, ops::LayerNorm, etc.)"]
        StorageView["StorageView<br/>(Tensor storage)"]
        Model["models::Model<br/>(Weight provider)"]
    end
    
    Layer -.-> Operations
    Layer -.-> StorageView
    Layer -.-> Model
```

Sources: [include/ctranslate2/layers/common.h:46-51](), [include/ctranslate2/layers/transformer.h:1-234]()

## Layer Base Class and Interface

All neural network layers in CTranslate2 inherit from the abstract `Layer` base class, which defines a minimal interface:

```mermaid
classDiagram
    class Layer {
        <<interface>>
        +output_type() DataType
        +output_size() dim_t
    }
    
    class Dense {
        -StorageView& _weight
        -StorageView* _bias
        -ops::Gemm _gemm_op
        +operator()(input, output)
        +select_weights(index, extra_bias)
    }
    
    class Embeddings {
        -StorageView& _embeddings
        -ops::Gather _gather_op
        +operator()(ids, output)
    }
    
    class LayerNorm {
        -StorageView* _beta
        -StorageView& _gamma
        -float _epsilon
        +operator()(input, output)
    }
    
    class MultiHeadAttention {
        -std::vector~Dense~ _linear
        -dim_t _num_heads
        -dim_t _num_heads_kv
        +operator()(queries, values, ...)
    }
    
    Layer <|-- Dense
    Layer <|-- Embeddings
    Layer <|-- LayerNorm
    Layer <|-- MultiHeadAttention
```

The `output_type()` and `output_size()` methods allow layers to be composed together, with each layer declaring the data type and dimensionality of its output. Layers are typically constructed from a `models::Model` reference and a scope string that identifies where to find the layer's weights.

Sources: [include/ctranslate2/layers/common.h:46-51]()

## Common Layers

### Dense Layer

The `Dense` layer implements a fully-connected (linear) transformation, performing the computation `y = xW^T + b` with optional activation functions. It supports quantization (INT8/INT16) and AWQ quantization.

**Key Features:**
- Quantized and unquantized weight formats.
- Optional bias term and activation function (GELU, ReLU, etc.).
- Integration with multiple BLAS backends via `ops::Gemm`.
- Dynamic weight selection via `select_weights` for conditional computation [include/ctranslate2/layers/common.h:135-135]().

**Forward Pass:**
```cpp
void operator()(const StorageView& input, 
                StorageView& output, 
                const StorageView* residual = nullptr) const
```
The implementation handles quantization by checking model compute types and weight data types. If the weights are quantized (INT8/INT16), it uses `ops::Quantize` and `ops::Dequantize` around the core GEMM operation [src/layers/common.cc:266-437]().

Sources: [include/ctranslate2/layers/common.h:125-155](), [src/layers/common.cc:266-437]()

### Embeddings Layer

The `Embeddings` layer converts token IDs to dense vectors. It uses `ops::Gather` to retrieve rows from the embedding matrix [src/layers/common.cc:70-79]().

**Key Features:**
- Efficient gather operation using `_gather_op` [include/ctranslate2/layers/common.h:61-61]().
- Support for quantized embeddings with automatic dequantization during the forward pass [src/layers/common.cc:67-77]().
- `ParallelEmbeddings` wrapper to merge multiple features (e.g., tokens + factors) using `Concat` or `Add` strategies [include/ctranslate2/layers/common.h:73-87]().

Sources: [include/ctranslate2/layers/common.h:53-87](), [src/layers/common.cc:49-148]()

### LayerNorm

The `LayerNorm` layer performs normalization across the feature dimension. It supports both standard Layer Normalization and RMS Normalization (Root Mean Square Layer Normalization) [include/ctranslate2/layers/common.h:157-169]().

**Constructor:**
```cpp
LayerNorm(const models::Model& model, const std::string& scope)
```
It loads gamma from `scope + "/gamma"` and optionally beta from `scope + "/beta"`. If beta is absent, it defaults to RMSNorm behavior [src/layers/common.cc:440-467]().

Sources: [include/ctranslate2/layers/common.h:157-169](), [src/layers/common.cc:440-467]()

### Conv1D

The `Conv1D` layer implements 1D convolution, frequently used in speech models like Whisper.

**Key Features:**
- Configurable stride, padding, dilation, and groups [include/ctranslate2/layers/common.h:175-179]().
- CPU implementation using oneDNN (DNNL) or GEMM-based `im2col` [src/ops/conv1d_cpu.cc:10-140]().
- GPU implementation using a custom `im2col_transposed_kernel` followed by `gemm_batch_strided` [src/ops/conv1d_gpu.cu:11-115]().

Sources: [include/ctranslate2/layers/common.h:171-189](), [src/ops/conv1d.cc:8-53]()

## Position Encoders

Position encoders add sequence order information to embeddings.

### PositionEncoder Interface

The base class provides an `operator()` that adds encodings to an input tensor at a specific time `index` [include/ctranslate2/layers/common.h:92-93]().

### Implementations

1.  **PositionEmbedding**: Loads learned position embeddings from `scope + "/encodings"` [include/ctranslate2/layers/common.h:99-109]().
2.  **SinusoidalPositionEncoder**: Dynamically generates fixed sinusoidal encodings based on the Transformer architecture [include/ctranslate2/layers/common.h:112-123]().

Sources: [src/layers/common.cc:151-251](), [include/ctranslate2/layers/common.h:89-123]()

## Application and Utilities

### Sequence Input Preparation

The `make_sequence_inputs` utility converts a batch of token IDs into a 2D `StorageView` tensor, handling padding and sequence length tracking [src/layers/common.cc:12-46]().

### Layer Building Helpers

CTranslate2 uses template helpers to instantiate layers based on model scopes:
- `build_optional_layer`: Instantiates a layer only if its scope exists in the model [include/ctranslate2/layers/common.h:17-23]().
- `build_layers_list`: Iteratively builds a list of layers (e.g., `layer_0`, `layer_1`) until a scope is not found [include/ctranslate2/layers/common.h:26-44]().

### Data Flow Example: Embedding to Dense

The following diagram bridges the Natural Language space (tokens) to the code entities that process them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Tokens["Tokens: [ 'Hello', 'world' ]"]
    end

    subgraph "Code Entity Space"
        Vocab["Vocabulary::to_ids()"]
        SeqInp["make_sequence_inputs()"]
        Emb["Embeddings::operator()"]
        PosEnc["PositionEncoder::operator()"]
        DenseLayer["Dense::operator()"]
    end

    Tokens --> Vocab
    Vocab --> SeqInp
    SeqInp -->|"ids (StorageView)"| Emb
    Emb -->|"embeddings (StorageView)"| PosEnc
    PosEnc -->|"encoded_input"| DenseLayer
```

Sources: [src/layers/common.cc:12-81](), [include/ctranslate2/vocabulary.h:33-37]()

## Summary of Specifications

The Python interface mirrors these layers in `ModelSpec` classes to facilitate conversion from other frameworks:

| Python Spec | C++ Layer | Role |
| :--- | :--- | :--- |
| `LinearSpec` | `Dense` | Weight/Bias container for linear layers |
| `EmbeddingsSpec` | `Embeddings` | Token lookup table |
| `LayerNormSpec` | `LayerNorm` | Normalization parameters |
| `Conv1DSpec` | `Conv1D` | Convolution weights/scales |

Sources: [python/ctranslate2/specs/common_spec.py:35-67]()

---

# Page: Model Conversion

# Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cmake/ctranslate2Config.cmake](cmake/ctranslate2Config.cmake)
- [docs/conversion.md](docs/conversion.md)
- [docs/guides/opennmt_py.md](docs/guides/opennmt_py.md)
- [docs/index.rst](docs/index.rst)
- [docs/memory.md](docs/memory.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/speech_recognition.md](docs/speech_recognition.md)
- [python/ctranslate2/converters/converter.py](python/ctranslate2/converters/converter.py)
- [python/ctranslate2/converters/fairseq.py](python/ctranslate2/converters/fairseq.py)
- [python/ctranslate2/converters/opennmt_py.py](python/ctranslate2/converters/opennmt_py.py)
- [python/ctranslate2/converters/opennmt_tf.py](python/ctranslate2/converters/opennmt_tf.py)
- [python/ctranslate2/converters/utils.py](python/ctranslate2/converters/utils.py)
- [python/ctranslate2/specs/__init__.py](python/ctranslate2/specs/__init__.py)
- [python/ctranslate2/specs/model_spec.py](python/ctranslate2/specs/model_spec.py)

</details>



Model conversion is the entry point to using CTranslate2. It transforms models from training frameworks into CTranslate2's optimized binary format, enabling efficient inference across different hardware backends. The conversion process reads model weights and architecture from the source framework, maps them to CTranslate2's internal representation through `ModelSpec` classes, applies optimizations like quantization and weight aliasing, and serializes the result to disk [docs/conversion.md:1-4]().

For details on the conversion pipeline internals, see [Conversion Pipeline and ModelSpec](#5.1). For framework-specific conversion details, see [Transformers Converter](#5.2) and [Other Converters](#5.3). For using converted models at runtime, see [Model Loading and Initialization](#3.1).

## Supported Frameworks

CTranslate2 provides converters for the following training frameworks:

| Framework | Converter Class | Primary Use Case |
|-----------|----------------|------------------|
| Hugging Face Transformers | `TransformersConverter` | Wide variety of architectures (BART, T5, GPT, Llama, etc.) |
| OpenNMT-py | `OpenNMTPyConverter` | PyTorch-based sequence-to-sequence models [python/ctranslate2/converters/opennmt_py.py:163-164]() |
| OpenNMT-tf | `OpenNMTTFConverter` | TensorFlow-based sequence-to-sequence models [python/ctranslate2/converters/opennmt_tf.py:18-19]() |
| Fairseq | `FairseqConverter` | Facebook's sequence modeling toolkit [python/ctranslate2/converters/fairseq.py:104-105]() |
| Marian | Via `TransformersConverter` | Neural machine translation models |
| OPUS-MT | Via `TransformersConverter` | Pre-trained translation models [docs/quickstart.md:94-94]() |

Each converter implements the abstract `Converter` base class defined in [python/ctranslate2/converters/converter.py:11-109]().

Sources: [python/ctranslate2/converters/converter.py:11-109](), [python/ctranslate2/converters/opennmt_py.py:163-175](), [python/ctranslate2/converters/opennmt_tf.py:18-70](), [python/ctranslate2/converters/fairseq.py:104-140](), [docs/conversion.md:5-15]()

## Conversion Workflow

Title: High-level model conversion workflow from source framework to CTranslate2 format

```mermaid
flowchart TB
    subgraph Input["Source Model"]
        Framework["Framework Model<br/>(PyTorch, TensorFlow, etc.)"]
        Weights["Model Weights"]
        Vocab["Vocabularies"]
        Config["Configuration"]
    end

    subgraph Conversion["Conversion Process"]
        Converter["Converter._load()"]
        ModelSpec["ModelSpec hierarchy<br/>(TransformerSpec, etc.)"]
        Validate["ModelSpec.validate()"]
        Optimize["ModelSpec.optimize()"]
    end

    subgraph Output["CTranslate2 Model"]
        Binary["model.bin"]
        JSON["config.json"]
        VocabFiles["vocabulary files"]
    end

    Framework --> Converter
    Weights --> Converter
    Config --> Converter
    Vocab --> Converter
    
    Converter --> ModelSpec
    ModelSpec --> Validate
    Validate --> Optimize
    
    Optimize --> Binary
    Optimize --> JSON
    Optimize --> VocabFiles
```

The conversion follows these steps:

1. **Load**: The converter's `_load()` method reads the source model, extracting weights, configuration, and vocabularies [python/ctranslate2/converters/converter.py:89-89]().
2. **Map**: Model parameters are mapped to a `ModelSpec` hierarchy that defines CTranslate2's expected variable layout [python/ctranslate2/specs/model_spec.py:1-4]().
3. **Validate**: The `validate()` method ensures all required weights are set and types are correct [python/ctranslate2/specs/model_spec.py:101-141]().
4. **Optimize**: The `optimize()` method applies quantization and variable aliasing to reduce model size and improve performance [python/ctranslate2/specs/model_spec.py:262-273]().
5. **Serialize**: The `save()` method writes the binary model file and configuration to the output directory [python/ctranslate2/specs/model_spec.py:364-380]().

Sources: [python/ctranslate2/converters/converter.py:57-105](), [python/ctranslate2/specs/model_spec.py:101-141](), [python/ctranslate2/specs/model_spec.py:169-273](), [python/ctranslate2/specs/model_spec.py:364-380]()

## Converter and ModelSpec Classes

Title: Converter class hierarchy and relationship to ModelSpec classes

```mermaid
classDiagram
    class Converter {
        <<abstract>>
        +convert(output_dir, vmap, quantization, force) str
        +convert_from_args(args) str
        #_load() ModelSpec
    }
    
    class OpenNMTPyConverter {
        -_model_path: str
        +__init__(model_path)
        #_load() ModelSpec
    }
    
    class OpenNMTTFConverter {
        -_model
        +from_config(config, ...) OpenNMTTFConverter
        #_load() ModelSpec
    }
    
    class FairseqConverter {
        -_model_path: str
        -_data_dir: str
        +__init__(model_path, data_dir, ...)
        #_load() ModelSpec
    }
    
    class ModelSpec {
        <<abstract>>
        +name: str
        +revision: int
        +config: ModelConfig
        +validate() void
        +optimize(quantization) void
        +save(output_dir) void
    }
    
    class SequenceToSequenceModelSpec {
        #_vocabularies: dict
        +register_source_vocabulary(tokens)
        +register_target_vocabulary(tokens)
    }
    
    class LanguageModelSpec {
        #_vocabulary: list
        +register_vocabulary(tokens)
    }
    
    class TransformerSpec {
        +encoder: TransformerEncoderSpec
        +decoder: TransformerDecoderSpec
    }
    
    Converter <|-- OpenNMTPyConverter
    Converter <|-- OpenNMTTFConverter
    Converter <|-- FairseqConverter
    
    ModelSpec <|-- SequenceToSequenceModelSpec
    ModelSpec <|-- LanguageModelSpec
    SequenceToSequenceModelSpec <|-- TransformerSpec
    
    OpenNMTPyConverter ..> ModelSpec : creates
    OpenNMTTFConverter ..> ModelSpec : creates
    FairseqConverter ..> ModelSpec : creates
```

Each `Converter` subclass:
- Loads models from its specific framework format via `_load()` [python/ctranslate2/converters/converter.py:107-109]().
- Maps weights to the appropriate `ModelSpec` subclass.
- Handles framework-specific parameter naming and transformations like fusing linear layers [python/ctranslate2/converters/utils.py:4-36]().

Each `ModelSpec` subclass:
- Defines the expected variable layout for a model type [python/ctranslate2/specs/model_spec.py:1-4]().
- Stores model weights as nested `LayerSpec` hierarchies [python/ctranslate2/specs/model_spec.py:98-100]().
- Manages vocabularies and configuration [python/ctranslate2/specs/model_spec.py:323-374]().

Sources: [python/ctranslate2/converters/converter.py:11-109](), [python/ctranslate2/specs/model_spec.py:98-100](), [python/ctranslate2/specs/model_spec.py:323-618](), [python/ctranslate2/converters/utils.py:4-36]()

## Key Conversion Concepts

### ModelSpec Hierarchy

The `ModelSpec` class hierarchy defines the expected variable layout. In the Python code, a model specification is represented as nested `LayerSpec` objects, where intermediate objects define weight scopes and leaf objects define weight names and values [docs/conversion.md:63-65]().

Title: ModelSpec class hierarchy for different model architectures

```mermaid
graph TB
    LayerSpec["LayerSpec<br/>Base class for all specifications"]
    
    ModelSpec["ModelSpec<br/>Top-level specification"]
    
    SeqToSeq["SequenceToSequenceModelSpec<br/>Encoder-decoder models"]
    LM["LanguageModelSpec<br/>Decoder-only models"]
    
    TransSpec["TransformerSpec<br/>Transformer encoder-decoder"]
    TransDecSpec["TransformerDecoderModelSpec<br/>Transformer decoder-only"]
    WhisperSpec["WhisperSpec<br/>Speech recognition"]
    
    LayerSpec --> ModelSpec
    ModelSpec --> SeqToSeq
    ModelSpec --> LM
    
    SeqToSeq --> TransSpec
    SeqToSeq --> WhisperSpec
    LM --> TransDecSpec
```

The spec hierarchy allows for complex architectures. For example, `TransformerSpec` contains `TransformerEncoderSpec` and `TransformerDecoderSpec` [python/ctranslate2/specs/transformer_spec.py](). See [Conversion Pipeline and ModelSpec](#5.1) for details on the spec structure and variable management.

Sources: [python/ctranslate2/specs/model_spec.py:98-278](), [python/ctranslate2/specs/model_spec.py:323-618](), [python/ctranslate2/specs/__init__.py:1-19]()

### Weight Mapping and Fusing

Converters map source framework weights to CTranslate2's variable names. This often involves transformations like fusing separate linear layers into one to optimize execution [python/ctranslate2/converters/utils.py:4-36](). For example, `fuse_linear` can concatenate multiple projection weights (like Q, K, V) into a single tensor [python/ctranslate2/converters/utils.py:17-17]().

Sources: [python/ctranslate2/converters/utils.py:4-36](), [python/ctranslate2/converters/opennmt_py.py:289-315]()

### Optimization

The `ModelSpec.optimize()` method applies two key optimizations before saving [python/ctranslate2/specs/model_spec.py:262-273]():

1. **Variable Aliasing**: Identifies duplicate weights (e.g., shared embeddings) and creates aliases to save disk space and memory [python/ctranslate2/specs/model_spec.py:169-189]().
2. **Weight Quantization**: Converts weights to lower precision formats (e.g., INT8, FP16) [python/ctranslate2/specs/model_spec.py:191-260]().

Sources: [python/ctranslate2/specs/model_spec.py:169-273]()

## Quantization Options

The converters support several quantization schemes to reduce model size and accelerate execution [docs/conversion.md:31-33](). Supported types include:

| Type | Description |
|------|-------------|
| `int8` | 8-bit integer quantization |
| `int16` | 16-bit integer quantization |
| `float16` | Half-precision floating point |
| `bfloat16` | Brain floating point |
| `int8_float16` | INT8 weights with FP16 compute |

Quantization is applied during the `optimize()` phase of conversion [python/ctranslate2/specs/model_spec.py:191-260](). For details, see [Quantization](#6.3).

Sources: [python/ctranslate2/specs/model_spec.py:27-36](), [python/ctranslate2/specs/model_spec.py:191-260]()

## Output Directory Structure

The conversion produces a directory containing everything needed for inference [docs/conversion.md:16-18]():

- `model.bin`: Optimized binary weights and architecture [docs/conversion.md:22-22]().
- `config.json`: Model configuration and metadata [docs/conversion.md:21-21]().
- `source_vocabulary.json` / `target_vocabulary.json`: Vocabulary files for the model [docs/conversion.md:23-24]().

Title: Files created during model conversion and their purposes

```mermaid
graph TB
    OutputDir["output_dir/"]
    
    ModelBin["model.bin<br/>Binary weights and architecture"]
    ConfigJson["config.json<br/>Runtime configuration"]
    
    Vocab["Vocabulary files"]
    SourceVocab["source_vocabulary.json"]
    TargetVocab["target_vocabulary.json"]
    SharedVocab["shared_vocabulary.json"]
    
    OutputDir --> ModelBin
    OutputDir --> ConfigJson
    OutputDir --> Vocab
    
    Vocab --> SourceVocab
    Vocab --> TargetVocab
    Vocab --> SharedVocab
```

The binary file uses a simple serialization format defined by `CURRENT_BINARY_VERSION = 6` [python/ctranslate2/specs/model_spec.py:25](). See [Conversion Pipeline and ModelSpec](#5.1) for serialization details.

Sources: [docs/conversion.md:16-25](), [python/ctranslate2/specs/model_spec.py:25](), [python/ctranslate2/specs/model_spec.py:364-380]()

---

# Page: Conversion Pipeline and ModelSpec

# Conversion Pipeline and ModelSpec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/versioning.md](docs/versioning.md)
- [python/ctranslate2/converters/__init__.py](python/ctranslate2/converters/__init__.py)
- [python/ctranslate2/converters/converter.py](python/ctranslate2/converters/converter.py)
- [python/ctranslate2/converters/fairseq.py](python/ctranslate2/converters/fairseq.py)
- [python/ctranslate2/converters/opennmt_py.py](python/ctranslate2/converters/opennmt_py.py)
- [python/ctranslate2/converters/opennmt_tf.py](python/ctranslate2/converters/opennmt_tf.py)
- [python/ctranslate2/converters/utils.py](python/ctranslate2/converters/utils.py)
- [python/ctranslate2/specs/__init__.py](python/ctranslate2/specs/__init__.py)
- [python/ctranslate2/specs/model_spec.py](python/ctranslate2/specs/model_spec.py)

</details>



## Overview

The conversion pipeline transforms models from training frameworks (Hugging Face Transformers, OpenNMT-py, Fairseq, etc.) into CTranslate2's optimized binary format. The `ModelSpec` hierarchy defines the expected weight layout for CTranslate2 models, and converters populate these specifications by mapping weights from source frameworks.

This page covers the conversion architecture, the `ModelSpec` class hierarchy, variable management, optimization techniques (aliasing and quantization), and the binary serialization format.

**Sources:** [python/ctranslate2/specs/model_spec.py:1-4](), [python/ctranslate2/converters/converter.py:11-12]()

## Conversion Pipeline Flow

The conversion process follows a multi-stage pipeline that transforms trained models into the optimized CTranslate2 binary format.

Title: Conversion Data Flow
```mermaid
flowchart TD
    subgraph "Training Framework"
        TFModel["Trained Model<br/>(PyTorch, TensorFlow)"]
        Checkpoint["Model Checkpoint<br/>.pt, .h5, etc."]
        Vocab["Vocabularies<br/>tokens, dictionaries"]
    end
    
    subgraph "Converter Layer"
        ConverterClass["Converter.convert()"]
        LoadMethod["Converter._load()"]
        FrameworkReader["Framework-Specific Reader<br/>OpenNMTPyConverter<br/>TransformersConverter"]
    end
    
    subgraph "ModelSpec Population"
        CreateSpec["Create ModelSpec Instance<br/>TransformerSpec<br/>TransformerDecoderModelSpec"]
        MapWeights["Map Weights to Spec<br/>set_transformer_encoder()<br/>set_transformer_decoder()"]
        RegisterVocab["Register Vocabularies<br/>register_source_vocabulary()<br/>register_target_vocabulary()"]
    end
    
    subgraph "Validation & Optimization"
        Validate["spec.validate()<br/>Check required attributes"]
        Optimize["spec.optimize(quantization)<br/>_alias_variables()<br/>_quantize()"]
    end
    
    subgraph "Serialization"
        Serialize["spec.save(output_dir)<br/>_serialize(model.bin)<br/>config.save_as_json()"]
        Output["CTranslate2 Model<br/>model.bin<br/>config.json<br/>vocabulary files"]
    end
    
    TFModel --> ConverterClass
    Checkpoint --> LoadMethod
    Vocab --> RegisterVocab
    
    ConverterClass --> LoadMethod
    LoadMethod --> FrameworkReader
    FrameworkReader --> CreateSpec
    CreateSpec --> MapWeights
    MapWeights --> RegisterVocab
    
    RegisterVocab --> Validate
    Validate --> Optimize
    Optimize --> Serialize
    Serialize --> Output
```
**Sources:** [python/ctranslate2/converters/converter.py:57-105](), [python/ctranslate2/specs/model_spec.py:364-415]()

The conversion flow consists of five stages:

| Stage | Component | Purpose |
|-------|-----------|---------|
| **Loading** | `Converter._load()` | Framework-specific loading of model weights and configuration |
| **Spec Creation** | `ModelSpec.__init__()` | Instantiate appropriate spec class based on model type |
| **Weight Mapping** | `set_*` functions | Map framework weights to spec attributes |
| **Validation** | `spec.validate()` | Verify all required weights are present |
| **Optimization** | `spec.optimize()` | Apply aliasing and quantization |
| **Serialization** | `spec.save()` | Write binary format to disk |

**Sources:** [python/ctranslate2/converters/converter.py:57-105]()

## ModelSpec Hierarchy

The `ModelSpec` hierarchy defines the expected variable layout for different model types. All specs inherit from `LayerSpec`, which provides the fundamental weight declaration and validation framework.

Title: ModelSpec Class Relationships
```mermaid
classDiagram
    class LayerSpec {
        +validate() void
        +variables(prefix, ordered) Dict
        +optimize(quantization) void
        -_alias_variables() void
        -_quantize(quantization) void
        -_visit(fn) void
    }
    
    class ModelSpec {
        +name str
        +revision int
        +config ModelConfig
        +get_default_config() ModelConfig
        +register_file(path, filename) void
        +save(output_dir) void
        -_serialize(path) void
        -_files Dict
    }
    
    class SequenceToSequenceModelSpec {
        +get_source_vocabulary_size() int
        +get_target_vocabulary_size() int
        +register_source_vocabulary(tokens) void
        +register_target_vocabulary(tokens) void
        +register_vocabulary_mapping(path) void
        -_vocabularies Dict
    }
    
    class LanguageModelSpec {
        +get_vocabulary_size() int
        +register_vocabulary(tokens) void
        -_vocabulary List
    }
    
    class TransformerSpec {
        +encoder TransformerEncoderSpec
        +decoder TransformerDecoderSpec
    }
    
    class TransformerDecoderModelSpec {
        +decoder TransformerDecoderSpec
    }
    
    class WhisperSpec {
        +encoder WhisperEncoderSpec
        +decoder WhisperDecoderSpec
    }
    
    LayerSpec <|-- ModelSpec
    ModelSpec <|-- SequenceToSequenceModelSpec
    ModelSpec <|-- LanguageModelSpec
    SequenceToSequenceModelSpec <|-- TransformerSpec
    SequenceToSequenceModelSpec <|-- WhisperSpec
    LanguageModelSpec <|-- TransformerDecoderModelSpec
```
**Sources:** [python/ctranslate2/specs/model_spec.py:98-324](), [python/ctranslate2/specs/model_spec.py:464-617]()

### LayerSpec
`LayerSpec` is the foundational class for all specifications. It declares the weights that should be set by converters and provides validation and optimization methods.

Key features:
- **Frozen attributes**: Uses `FrozenMeta` and `FrozenAttr` to prevent typos (setting non-existent attributes raises `AttributeError`) [python/ctranslate2/specs/model_spec.py:84-97]().
- **Recursive traversal**: `visit_spec()` recursively traverses nested specs and lists of specs [python/ctranslate2/specs/model_spec.py:57-69]().
- **Validation**: `validate()` checks that all required attributes are set and handles type conversions for `np.ndarray`, `torch.Tensor`, `bool`, and `str` [python/ctranslate2/specs/model_spec.py:101-142]().

### Specialized Model Specs

| Class | Base | Purpose | Key Methods |
|-------|------|---------|-------------|
| `SequenceToSequenceModelSpec` | `ModelSpec` | Encoder-decoder models | `register_source_vocabulary()`, `register_target_vocabulary()` |
| `LanguageModelSpec` | `ModelSpec` | Decoder-only models | `register_vocabulary()` |
| `TransformerSpec` | `SequenceToSequenceModelSpec` | Standard Transformer | Contains `encoder` and `decoder` specs |
| `TransformerDecoderModelSpec` | `LanguageModelSpec` | Decoder-only Transformer | Contains `decoder` spec |
| `WhisperSpec` | `SequenceToSequenceModelSpec` | Whisper speech model | Contains `encoder` and `decoder` |

**Sources:** [python/ctranslate2/specs/model_spec.py:426-617](), [python/ctranslate2/specs/__init__.py:1-19]()

## Variable Abstraction

The `Variable` abstract class provides a framework-agnostic interface for model weights. Converters can work with weights from different frameworks (NumPy arrays, PyTorch tensors) through a unified interface.

Title: Variable Interface Implementation
```mermaid
classDiagram
    class Variable {
        <<abstract>>
        +shape List~int~
        +dtype str
        +is_scalar() bool
        +to(dtype) Variable
        +numpy() ndarray
        +equal(other) bool
        +num_bytes() int
        +to_bytes() bytes
        -_to(dtype) Variable*
        -_equal(other) bool*
    }
    
    class NumpyVariable {
        +array ndarray
        +shape List~int~
        +dtype str
        +numpy() ndarray
        +num_bytes() int
        +to_bytes() bytes
        -_to(dtype) Variable
        -_equal(other) bool
    }
    
    class PyTorchVariable {
        +tensor Tensor
        +shape List~int~
        +dtype str
        +from_numpy(array) PyTorchVariable
        +numpy() ndarray
        +num_bytes() int
        +to_bytes() bytes
        -_to(dtype) Variable
        -_equal(other) bool
    }
    
    Variable <|-- NumpyVariable
    Variable <|-- PyTorchVariable
```
**Sources:** [python/ctranslate2/specs/model_spec.py:627-768]()

### PyTorchVariable Large Tensor Handling
`PyTorchVariable` includes specialized logic in `to_bytes()` to handle tensors larger than 2GB by chunking memory access using `ctypes.string_at`, bypassing Python's `bytes` object limitations [python/ctranslate2/specs/model_spec.py:752-768]().

## Spec Population and Weight Mapping

Converters populate `ModelSpec` instances by mapping weights from training frameworks. 

### Weight Fusion
The `fuse_linear()` utility in `ctranslate2.converters.utils` combines multiple linear layers (e.g., Query, Key, Value) into a single weight matrix for optimized inference [python/ctranslate2/converters/utils.py:4-36]().

### Configuration Checking
The `ConfigurationChecker` class is used throughout converters (e.g., Fairseq, OpenNMT-tf) to validate that the source model configuration is compatible with CTranslate2 features before attempting conversion [python/ctranslate2/converters/utils.py:117-128]().

## Optimization: Aliasing and Quantization

The `optimize()` method applies variable aliasing and quantization [python/ctranslate2/specs/model_spec.py:262-278]().

### Variable Aliasing
`_alias_variables()` identifies duplicate variables (identical shape and values) and replaces them with a string reference to the first occurrence. This is common for shared embeddings or tied weights [python/ctranslate2/specs/model_spec.py:169-190]().

### Quantization Schemes
CTranslate2 supports multiple quantization types defined in `ACCEPTED_MODEL_TYPES` [python/ctranslate2/specs/model_spec.py:27-36]():
- `int8`, `int8_float16`, `int8_bfloat16`, `int8_float32`
- `int16`
- `float16`, `bfloat16`, `float32`

`_quantize()` computes scales for `int8` and `int16` per-channel or per-layer and transforms the underlying `Variable` data [python/ctranslate2/specs/model_spec.py:191-260]().

## Binary Serialization Format

The `_serialize()` method writes the model to a single binary file (usually `model.bin`) [python/ctranslate2/specs/model_spec.py:382-415]().

Title: model.bin Binary Layout
```mermaid
flowchart TD
    Header["Header"]
    Version["Binary Version (uint32)"]
    ModelName["Model Name (string)"]
    Revision["Model Revision (uint32)"]
    
    VarSection["Variables Section"]
    NumVars["Number of Variables (uint32)"]
    VarLoop["For each variable:"]
    VarName["Variable Name (string)"]
    VarRank["Rank/Dimensions (uint8)"]
    VarShape["Shape (uint32 × rank)"]
    VarType["Data Type ID (uint8)"]
    VarSize["Size in Bytes (uint32)"]
    VarData["Raw Variable Data"]
    
    AliasSection["Aliases Section"]
    NumAliases["Number of Aliases (uint32)"]
    AliasLoop["For each alias:"]
    AliasName["Alias Name (string)"]
    TargetName["Target Variable Name (string)"]
    
    Header --> Version
    Version --> ModelName
    ModelName --> Revision
    
    Revision --> VarSection
    VarSection --> NumVars
    NumVars --> VarLoop
    VarLoop --> VarName
    VarName --> VarRank
    VarRank --> VarShape
    VarShape --> VarType
    VarType --> VarSize
    VarSize --> VarData
    
    VarData --> AliasSection
    AliasSection --> NumAliases
    NumAliases --> AliasLoop
    AliasLoop --> AliasName
    AliasName --> TargetName
```
**Sources:** [python/ctranslate2/specs/model_spec.py:382-415]()

### Serialization Details
- **Binary Version**: Defined by `CURRENT_BINARY_VERSION` (currently 6) [python/ctranslate2/specs/model_spec.py:25]().
- **String Encoding**: Strings are written as `uint16` length followed by UTF-8 bytes and a null terminator [python/ctranslate2/specs/model_spec.py:394-398]().
- **Config**: A `config.json` is generated containing special tokens and model parameters using `json.dump` [python/ctranslate2/specs/model_spec.py:378-381]().

**Sources:** [python/ctranslate2/specs/model_spec.py:364-415]()

---

# Page: Transformers Converter

# Transformers Converter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/transformers.md](docs/guides/transformers.md)
- [include/ctranslate2/models/whisper.h](include/ctranslate2/models/whisper.h)
- [python/cpp/whisper.cc](python/cpp/whisper.cc)
- [python/ctranslate2/converters/transformers.py](python/ctranslate2/converters/transformers.py)
- [python/tests/requirements.txt](python/tests/requirements.txt)
- [python/tests/test_transformers.py](python/tests/test_transformers.py)
- [src/models/whisper.cc](src/models/whisper.cc)
- [tests/attention_test.cc](tests/attention_test.cc)

</details>



The Transformers Converter is a component within CTranslate2 that enables users to convert models from the Hugging Face Transformers library into CTranslate2's optimized format. This conversion is a crucial first step before using any Transformer model with the CTranslate2 runtime.

## Overview

The Transformers Converter provides a streamlined process for converting pre-trained models from the popular Hugging Face Transformers library into CTranslate2's specialized format. This conversion is necessary to leverage CTranslate2's optimized inference capabilities, including quantization, model optimization, and hardware acceleration.

```mermaid
graph LR
    HFModel["Hugging Face\nTransformers Model"] --> Converter["TransformersConverter"]
    Tokenizer["Hugging Face\nTokenizer"] --> Converter
    Converter --> CT2Model["CTranslate2 Model"]
    
    subgraph "Conversion Process"
        Converter
    end
    
    subgraph "Input"
        HFModel
        Tokenizer
    end
    
    subgraph "Output"
        CT2Model
    end
```

Sources: [python/ctranslate2/converters/transformers.py:67-162]()

## Architecture

The Transformers Converter is built around an extensible registration-based system that maps Hugging Face model configurations to appropriate model loaders. Each loader is responsible for converting a specific model architecture to the corresponding CTranslate2 specification.

```mermaid
classDiagram
    class TransformersConverter {
        +__init__(model_name_or_path, activation_scales, etc.)
        +_load()
        +load_model()
        +load_tokenizer()
        +get_model_file()
    }
    
    class ModelLoader {
        <<abstract>>
        +architecture_name
        +get_model_spec(model)
        +__call__(model, tokenizer)
        +get_vocabulary(model, tokenizer)
        +set_vocabulary(spec, tokens)
        +set_config(config, model, tokenizer)
    }
    
    TransformersConverter --> ModelLoader : uses
    
    ModelLoader <|-- BartLoader
    ModelLoader <|-- MarianMTLoader
    ModelLoader <|-- OPTLoader
    ModelLoader <|-- GPT2Loader
    ModelLoader <|-- WhisperLoader
    
    BartLoader <|-- MBartLoader
    BartLoader <|-- PegasusLoader
    BartLoader <|-- M2M100Loader
```

Sources: [python/ctranslate2/converters/transformers.py:67-162](), [python/ctranslate2/converters/transformers.py:199-252]()

## Conversion Process

The conversion process follows these main steps:

1. Load the model and tokenizer from Hugging Face Transformers.
2. Determine the appropriate model loader based on the configuration class name.
3. Convert the model weights and structure to a CTranslate2 specification (e.g., `TransformerSpec`).
4. Handle additional features like activation smoothing (for SmoothQuant).
5. Save the converted model to disk using the base `Converter` logic.

```mermaid
sequenceDiagram
    participant User
    participant TConverter as TransformersConverter
    participant HFTransformers as Hugging Face Transformers
    participant ModelLoader
    participant CT2Spec as CTranslate2 Model Spec
    
    User->>TConverter: instantiate(model_name_or_path)
    User->>TConverter: convert(output_dir)
    
    TConverter->>HFTransformers: AutoConfig.from_pretrained()
    HFTransformers-->>TConverter: config
    
    TConverter->>TConverter: Find matching loader in _MODEL_LOADERS
    
    TConverter->>HFTransformers: load model and tokenizer
    HFTransformers-->>TConverter: model, tokenizer
    
    TConverter->>ModelLoader: __call__(model, tokenizer)
    
    ModelLoader->>ModelLoader: get_model_spec(model)
    ModelLoader->>ModelLoader: set_config(spec, model, tokenizer)
    ModelLoader->>ModelLoader: get_vocabulary(model, tokenizer)
    ModelLoader->>ModelLoader: set_vocabulary(spec, tokens)
    
    ModelLoader-->>TConverter: spec
    
    TConverter->>ModelLoader: smooth_activation(spec, activation_scales)
    TConverter->>CT2Spec: register_file(filename)
    
    TConverter-->>User: Return converted model spec
```

Sources: [python/ctranslate2/converters/transformers.py:106-171]()

## Supported Models

The Transformers Converter supports a wide range of architectures. CTranslate2 uses a registry `_MODEL_LOADERS` to map configuration names to their respective loaders.

| Model Architecture | Loader Class | Supported Configs (Examples) |
|-------------------|--------------|-----------------------------|
| BART | `BartLoader` | BartConfig, MBartConfig |
| BERT | `BertLoader` | BertConfig |
| BLOOM | `BloomLoader` | BloomConfig |
| CodeGen | `CodeGenLoader` | CodeGenConfig |
| Falcon | `FalconLoader` | FalconConfig |
| Gemma | `GemmaLoader` | GemmaConfig, Gemma2Config |
| GPT-2 | `GPT2Loader` | GPT2Config |
| Llama | `LlamaLoader` | LlamaConfig |
| OPT | `OPTLoader` | OPTConfig |
| Qwen | `Qwen2Loader` | Qwen2Config, Qwen2_5Config |
| T5 | `T5Loader` | T5Config, MT5Config |
| Whisper | `WhisperLoader` | WhisperConfig |

Sources: [docs/guides/transformers.md:3-32](), [python/ctranslate2/converters/transformers.py:54-64]()

## Usage

### Basic Usage

The converter can be invoked via the `ct2-transformers-converter` command or through the Python API.

#### Python API

```python
import ctranslate2
converter = ctranslate2.converters.TransformersConverter("Helsinki-NLP/opus-mt-en-de")
converter.convert("ct2_model")
```

#### Command-line Interface

```bash
ct2-transformers-converter --model facebook/m2m100_418M --output_dir ct2_model
```

### Advanced Options

| Option | Description |
|--------|-------------|
| `activation_scales` | Path to pre-computed activation scales for SmoothQuant. |
| `copy_files` | List of filenames to copy to the converted directory. |
| `load_as_float16` | Load model weights in FP16 during conversion. |
| `low_cpu_mem_usage` | Reduce CPU RAM usage during model loading. |
| `trust_remote_code` | Allow custom code execution for community models. |

Sources: [python/ctranslate2/converters/transformers.py:70-97]()

## Internal Components

### TransformersConverter Class

The `TransformersConverter` class is the main entry point. It manages the lifecycle of loading Hugging Face assets and mapping them to CTranslate2 specifications.

- `_load()`: Coordinates the full conversion logic [python/ctranslate2/converters/transformers.py:106-171]().
- `get_model_file()`: Handles downloading or locating specific files (like tokenizers) from the local path or HF Hub [python/ctranslate2/converters/transformers.py:179-196]().

### ModelLoader Class

The `ModelLoader` is an abstract base class [python/ctranslate2/converters/transformers.py:199](). Subclasses must implement `get_model_spec` to define the target `ModelSpec`.

### Weight Mapping and Smoothing

CTranslate2 supports activation smoothing (SmoothQuant) to improve INT8 accuracy. If `activation_scales` are provided, the loader calls `smooth_activation` to rescale weights [python/ctranslate2/converters/transformers.py:165]().

```mermaid
graph TD
    subgraph "Weight Mapping"
        HF_W["HF Linear Weight"]
        HF_S["Activation Scales"]
        CT2_W["CT2 Linear Weight"]
        
        HF_W -->|Rescale| CT2_W
        HF_S -->|Apply| CT2_W
    end
```

Sources: [python/ctranslate2/converters/transformers.py:161-165]()

## Feature Support

### Activation Functions
CTranslate2 maps Hugging Face activation strings to `common_spec.Activation` enums:
- `gelu`, `gelu_python` -> `GELU`
- `gelu_fast`, `gelu_new`, `gelu_pytorch_tanh` -> `GELUTanh`
- `quick_gelu` -> `GELUSigmoid`
- `silu`, `swish` -> `SWISH`

Sources: [python/ctranslate2/converters/transformers.py:30-40]()

### Rotary Scaling (RoPE)
The converter supports various RoPE scaling strategies:
- `linear` -> `RotaryScalingType.Linear`
- `su`, `longrope` -> `RotaryScalingType.Su`
- `llama3` -> `RotaryScalingType.Llama3`

Sources: [python/ctranslate2/converters/transformers.py:42-47]()

## Specialized Architectures

### Whisper
The `WhisperLoader` converts OpenAI Whisper models. The C++ implementation in `WhisperModel` [src/models/whisper.cc:17-46]() and `WhisperReplica` [src/models/whisper.cc:59-78]() handles specialized decoding features like timestamp suppression and language detection.

### BERT/Encoder-only
For BERT and DistilBERT, CTranslate2 implements the core Transformer encoder and pooling layer [docs/guides/transformers.md:92-93](). Task-specific heads (like classification) are typically handled in the training framework (e.g., PyTorch) using the CTranslate2 `Encoder` output.

Sources: [docs/guides/transformers.md:88-129](), [docs/guides/transformers.md:154-162]()

---

# Page: Other Converters

# Other Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [python/ctranslate2/converters/converter.py](python/ctranslate2/converters/converter.py)
- [python/ctranslate2/converters/eole_ct2.py](python/ctranslate2/converters/eole_ct2.py)
- [python/ctranslate2/converters/fairseq.py](python/ctranslate2/converters/fairseq.py)
- [python/ctranslate2/converters/marian.py](python/ctranslate2/converters/marian.py)
- [python/ctranslate2/converters/opennmt_py.py](python/ctranslate2/converters/opennmt_py.py)
- [python/ctranslate2/converters/opennmt_tf.py](python/ctranslate2/converters/opennmt_tf.py)
- [python/ctranslate2/converters/utils.py](python/ctranslate2/converters/utils.py)
- [python/ctranslate2/specs/__init__.py](python/ctranslate2/specs/__init__.py)
- [python/ctranslate2/specs/model_spec.py](python/ctranslate2/specs/model_spec.py)
- [python/tests/conftest.py](python/tests/conftest.py)
- [python/tests/requirements-legacy.txt](python/tests/requirements-legacy.txt)
- [python/tests/test_fairseq.py](python/tests/test_fairseq.py)
- [python/tests/test_marian.py](python/tests/test_marian.py)
- [python/tests/test_opennmt_py.py](python/tests/test_opennmt_py.py)
- [python/tests/test_opennmt_tf.py](python/tests/test_opennmt_tf.py)
- [python/tools/prepare_build_environment_windows_rocm.sh](python/tools/prepare_build_environment_windows_rocm.sh)
- [tests/data/marian/vocab.expected.txt](tests/data/marian/vocab.expected.txt)
- [tests/data/marian/vocab.yml](tests/data/marian/vocab.yml)

</details>



This page documents the model converters for OpenNMT-py, OpenNMT-tf, Fairseq, Marian, OPUS-MT, and Eole models. These converters transform models from their respective training frameworks into CTranslate2's optimized binary format.

For Hugging Face Transformers models, see page 5.2.

## Converter Base Class

All converters inherit from the abstract `Converter` class defined in [python/ctranslate2/converters/converter.py:11-110](), which provides the common conversion workflow.

### Base Converter Interface

```mermaid
classDiagram
    class Converter {
        <<abstract>>
        +declare_arguments(parser)*
        +convert_from_args(args)
        +convert(output_dir, vmap, quantization, force)
        #_load()* ModelSpec
    }
    
    class OpenNMTPyConverter {
        -_model_path: str
        +__init__(model_path)
        #_load() ModelSpec
    }
    
    class OpenNMTTFConverter {
        -_model: opennmt.models.Model
        +from_config(config, auto_config, checkpoint_path, model)*
        +__init__(model)
        #_load() ModelSpec
    }
    
    class FairseqConverter {
        -_model_path: str
        -_data_dir: str
        -_source_lang: str
        -_target_lang: str
        +__init__(model_path, data_dir, ...)
        #_load() ModelSpec
    }

    class EoleConverter {
        -_model_path: str
        +__init__(model_path)
        #_load() ModelSpec
    }
    
    Converter <|-- OpenNMTPyConverter
    Converter <|-- OpenNMTTFConverter
    Converter <|-- FairseqConverter
    Converter <|-- EoleConverter
```

Sources: [python/ctranslate2/converters/converter.py:11-110](), [python/ctranslate2/converters/opennmt_py.py:163-173](), [python/ctranslate2/converters/opennmt_tf.py:18-78](), [python/ctranslate2/converters/fairseq.py:104-136](), [python/ctranslate2/converters/eole_ct2.py:151-161]()

### Common Conversion Workflow

**Title: Converter.convert() Workflow**

```mermaid
graph TD
    A["Converter.convert()"] --> B["Check output_dir exists"]
    B --> C["Call _load()"]
    C --> D["Register vmap if provided\nModelSpec.register_vocabulary_mapping()"]
    D --> E["ModelSpec.validate()"]
    E --> F["ModelSpec.optimize(quantization)"]
    F --> G["ModelSpec._alias_variables()"]
    F --> H["ModelSpec._quantize()"]
    G --> I["Create output_dir"]
    H --> I
    I --> J["ModelSpec.save()"]
    J --> K["ModelSpec._serialize(model.bin)"]
    J --> L["ModelConfig.save_as_json(config.json)"]
    J --> M["Copy vocabulary files"]
```

Sources: [python/ctranslate2/converters/converter.py:57-105](), [python/ctranslate2/specs/model_spec.py:262-273](), [python/ctranslate2/specs/model_spec.py:364-414]()

## Available Converters

| Converter | Source Framework | CLI Tool | Output Spec Types |
|-----------|------------------|----------|-------------------|
| OpenNMT-py | OpenNMT-py (PyTorch) | `ct2-opennmt-py-converter` | `TransformerSpec`, `TransformerDecoderModelSpec` |
| OpenNMT-tf | OpenNMT-tf (TensorFlow) | `ct2-opennmt-tf-converter` | `TransformerSpec`, `TransformerDecoderModelSpec` |
| Fairseq | Fairseq (PyTorch) | `ct2-fairseq-converter` | `TransformerSpec`, `TransformerDecoderModelSpec` |
| Marian | Marian NMT | `ct2-marian-converter` | `TransformerSpec` |
| OPUS-MT | OPUS-MT (Marian) | `ct2-opus-mt-converter` | `TransformerSpec` |
| Eole | Eole / OpenNMT-py | N/A | `TransformerSpec`, `TransformerDecoderModelSpec` |

Sources: [python/ctranslate2/converters/opennmt_py.py:163-209](), [python/ctranslate2/converters/opennmt_tf.py:80-88](), [python/ctranslate2/converters/fairseq.py:137-198](), [python/ctranslate2/converters/eole_ct2.py:151-197]()

## OpenNMT-py Converter

The `OpenNMTPyConverter` class in [python/ctranslate2/converters/opennmt_py.py:163-209]() converts OpenNMT-py PyTorch models to CTranslate2 format.

### Supported Configuration

**Activation Functions:**
- `gelu` → `common_spec.Activation.GELU`
- `fast_gelu` → `common_spec.Activation.GELUTanh`
- `relu` → `common_spec.Activation.RELU`
- `silu` → `common_spec.Activation.SWISH`

**Positional Encoding:**
- Standard embeddings (`max_relative_positions=0`)
- Relative positions (`max_relative_positions > 0`)
- Rotary embeddings (`max_relative_positions=-1`)
- ALiBi (`max_relative_positions=-2`)

Sources: [python/ctranslate2/converters/opennmt_py.py:7-12](), [python/ctranslate2/converters/opennmt_py.py:20-55]()

### Conversion Process

**Title: OpenNMTPyConverter._load() Execution Flow**

```mermaid
graph TD
    A["OpenNMTPyConverter._load()"] --> B["torch.load(checkpoint)"]
    B --> C["get_vocabs(checkpoint['vocab'])"]
    C --> D["check_opt(checkpoint['opt'])"]
    D --> E{"checkpoint['opt'].decoder_type"}
    E -->|"'transformer'"| F["_get_model_spec_seq2seq()"]
    E -->|"'transformer_lm'"| G["_get_model_spec_lm()"]
    F --> H["TransformerSpec.from_config()"]
    G --> I["TransformerDecoderModelSpec.from_config()"]
    H --> J["set_transformer_spec(spec, variables)"]
    I --> K["set_transformer_decoder(spec, variables)"]
    J --> L["spec.register_source_vocabulary()"]
    J --> M["spec.register_target_vocabulary()"]
    K --> N["spec.register_vocabulary()"]
```

Sources: [python/ctranslate2/converters/opennmt_py.py:174-209](), [python/ctranslate2/converters/opennmt_py.py:58-96](), [python/ctranslate2/converters/opennmt_py.py:99-140]()

## OpenNMT-tf Converter

The `OpenNMTTFConverter` class in [python/ctranslate2/converters/opennmt_tf.py:18-89]() converts OpenNMT-tf TensorFlow models to CTranslate2 format.

### Initialization Methods

The converter provides two initialization paths:

1. **from_config()** - Class method that loads models from YAML configuration.
2. **__init__()** - Direct initialization with an OpenNMT-tf model instance.

Sources: [python/ctranslate2/converters/opennmt_tf.py:22-78]()

### Spec Builder Pattern

The converter uses a builder pattern with specialized classes for translation and language models.

**Title: OpenNMT-tf Spec Builder Mapping**

```mermaid
graph LR
    subgraph "Framework Logic"
        M["opennmt.models.Model"]
    end
    
    subgraph "Spec Builders"
        TSB["TransformerSpecBuilder"]
        TDSB["TransformerDecoderSpecBuilder"]
    end
    
    subgraph "CTranslate2 Specs"
        TS["TransformerSpec"]
        TDMS["TransformerDecoderModelSpec"]
    end
    
    M -- "is LanguageModel" --> TDSB
    M -- "is Transformer" --> TSB
    TSB --> TS
    TDSB --> TDMS
```

Sources: [python/ctranslate2/converters/opennmt_tf.py:80-89](), [python/ctranslate2/converters/opennmt_tf.py:91-320]()

## Fairseq Converter

The `FairseqConverter` class in [python/ctranslate2/converters/fairseq.py:104-199]() converts Fairseq PyTorch models to CTranslate2 format.

### Supported Architectures

The converter checks the model name from `fairseq.models.ARCH_MODEL_NAME_REGISTRY`:

| Architecture | Model Name | Output Spec |
|--------------|------------|-------------|
| `bart` | bart | `TransformerSpec` |
| `multilingual_transformer` | multilingual_transformer | `TransformerSpec` |
| `transformer` | transformer | `TransformerSpec` |
| `transformer_lm` | transformer_lm | `TransformerDecoderModelSpec` |

Sources: [python/ctranslate2/converters/fairseq.py:10-16](), [python/ctranslate2/converters/fairseq.py:31-40]()

### Vocabulary Handling

Fairseq uses a special vocabulary format where `<pad>` is renamed to `<blank>`:

```python
def _get_vocab(dictionary):
    return ["<blank>" if token == "<pad>" else token for token in dictionary.symbols]
```

Sources: [python/ctranslate2/converters/fairseq.py:100-101]()

## Marian and OPUS-MT Converters

The `MarianConverter` in [python/ctranslate2/converters/marian.py:22-108]() handles models trained with Marian NMT, which are stored in `.npz` format.

### Marian Configuration Validation

The converter validates the Marian model configuration stored in the `special:model.yml` key of the `.npz` file [python/ctranslate2/converters/marian.py:111-115]().

**Supported Marian Settings:**
- `type`: must be `transformer` [python/ctranslate2/converters/marian.py:45]().
- `transformer-decoder-autoreg`: must be `self-attention` [python/ctranslate2/converters/marian.py:47-49]().
- `transformer-ffn-activation`: `gelu` (GELUSigmoid), `relu`, `swish` [python/ctranslate2/converters/marian.py:13-17]().

Sources: [python/ctranslate2/converters/marian.py:40-64]()

## Eole Converter

The `EoleConverter` in [python/ctranslate2/converters/eole_ct2.py:151-197]() is designed for Eole models (a fork/evolution of OpenNMT-py).

### Model Spec Creation

It identifies the model type via `config.model.decoder.decoder_type` and dispatches to either `_get_model_spec_lm` or `_get_model_spec_seq2seq` [python/ctranslate2/converters/eole_ct2.py:174-189]().

**Activation Functions:**
- `gelu` → `common_spec.Activation.GELU`
- `fast_gelu` → `common_spec.Activation.GELUTanh`
- `relu` → `common_spec.Activation.RELU`
- `gated-silu` → `common_spec.Activation.SWISH` (used with `ffn_glu=True`)

Sources: [python/ctranslate2/converters/eole_ct2.py:12-17](), [python/ctranslate2/converters/eole_ct2.py:58](), [python/ctranslate2/converters/eole_ct2.py:115]()

## Common Converter Utilities

The `ctranslate2.converters.utils` module provides shared logic for weight manipulation during conversion.

### Linear Layer Fusion

Converters often fuse separate Q, K, and V weights into a single matrix for performance. `fuse_linear` handles concatenation of weights and optional biases [python/ctranslate2/converters/utils.py:4-36]().

### Activation Smoothing

The `smooth_activation` function implements techniques from SmoothQuant to reduce quantization error by scaling weights based on activation scales [python/ctranslate2/converters/utils.py:78-105]().

### Rotary Permutation

`permute_for_sliced_rotary` rearranges weights to match the internal sliced rotary implementation requirements [python/ctranslate2/converters/utils.py:57-75]().

Sources: [python/ctranslate2/converters/utils.py:4-105]()

## Common Converter Options

All converters support the following command-line options declared in `Converter.declare_arguments()`:

### Required Arguments

**--output_dir**: Output directory for the converted model.
```bash
--output_dir /path/to/ct2_model
```

### Optional Arguments

**--quantization**: Weight quantization scheme (e.g., `int8`, `int16`, `float16`).
```bash
--quantization int8
```

**--force**: Overwrite output directory if it exists.
```bash
--force
```

Sources: [python/ctranslate2/converters/converter.py:14-38]()

### Quantization Schemes

The `--quantization` option accepts types defined in `ACCEPTED_MODEL_TYPES` [python/ctranslate2/specs/model_spec.py:27-36](). Quantization logic is implemented in `ModelSpec._quantize()` [python/ctranslate2/specs/model_spec.py:191-260]().

| Type | Description |
|------|-------------|
| `int8` | 8-bit integer quantization |
| `int16` | 16-bit integer quantization |
| `float16` | 16-bit floating point |
| `bfloat16` | Brain float 16-bit |

Sources: [python/ctranslate2/specs/model_spec.py:27-36](), [python/ctranslate2/specs/model_spec.py:191-260]()

---

# Page: Hardware Optimization

# Hardware Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [include/ctranslate2/ops/ops.h](include/ctranslate2/ops/ops.h)
- [include/ctranslate2/utils.h](include/ctranslate2/utils.h)
- [src/cpu/backend.cc](src/cpu/backend.cc)
- [src/cpu/backend.h](src/cpu/backend.h)
- [src/cpu/cpu_info.cc](src/cpu/cpu_info.cc)
- [src/cpu/cpu_info.h](src/cpu/cpu_info.h)
- [src/cpu/cpu_isa.cc](src/cpu/cpu_isa.cc)
- [src/cpu/cpu_isa.h](src/cpu/cpu_isa.h)
- [src/cuda/utils.cc](src/cuda/utils.cc)
- [src/cuda/utils.h](src/cuda/utils.h)
- [src/ops/topk_gpu.cu](src/ops/topk_gpu.cu)
- [src/utils.cc](src/utils.cc)

</details>



This page documents the hardware optimization techniques and capabilities of CTranslate2, which enable efficient model inference across different computing platforms. Understanding these optimizations will help you achieve maximum performance from the library.

## Overview

CTranslate2 implements several hardware optimization techniques to accelerate Transformer model inference, including:

1. **CPU-specific optimizations** - Support for various backends (MKL, oneDNN, OpenBLAS, Ruy, Accelerate), architecture detection, and instruction set optimizations. For details, see [CPU Backends and ISA Dispatch](#6.1).
2. **GPU acceleration** - CUDA support, cuBLAS, cuDNN integration, and Flash Attention. For details, see [GPU Acceleration](#6.2).
3. **Quantization** - Reduced precision for weights (INT8, INT16, FP16, BF16, AWQ). For details, see [Quantization](#6.3).
4. **Memory optimization** - Dynamic memory management and caching allocators.
5. **Tensor parallelism** - Ability to split large models across multiple GPUs.

### Hardware Optimization Strategy

```mermaid
flowchart TD
    subgraph "Hardware Optimization Strategy"
        ModelLoading["Model Loading"] --> OptimizationConfig["Optimization Configuration"]
        OptimizationConfig --> HardwareDetection["Hardware Detection"]
        HardwareDetection --> BackendSelection["Backend Selection"]
        BackendSelection --> |"CPU"| CPUOptimization["CPU Optimizations"]
        BackendSelection --> |"GPU"| GPUOptimization["GPU Optimizations"]
        
        CPUOptimization --> CPUISAOptimization["ISA-Specific Code<br>(AVX/AVX2/AVX512/NEON)"]
        CPUOptimization --> CPUBackendDispatch["Backend Dispatch<br>(MKL/DNNL/OpenBLAS/etc.)"]
        
        GPUOptimization --> CUDALibraries["CUDA Libraries<br>(cuBLAS/cuDNN)"]
        GPUOptimization --> TensorParallelism["Tensor Parallelism"]
        GPUOptimization --> FlashAttention["Flash Attention"]
        
        MemoryOptimization["Memory Optimization"]
        QuantizationOptimization["Quantization"]
    end
```
**Sources:** [src/utils.cc:22-72](), [CMakeLists.txt:10-26]()

## Hardware Detection and Configuration

CTranslate2 detects the underlying hardware at runtime and automatically configures itself for optimal performance. This is primarily handled in `src/utils.cc` via `log_system_config()` [src/utils.cc:28-71]().

### CPU Architecture Detection

The library automatically detects the CPU architecture and available instruction sets:
- **x86-64**: Checks for SSE4.1, AVX, AVX2, and AVX512 support [src/cpu/cpu_info.cc:14-40]().
- **ARM64**: Checks for NEON support [src/cpu/cpu_info.cc:50-58]().

When `ENABLE_CPU_DISPATCH` is enabled in CMake [CMakeLists.txt:19](), the library selects the appropriate ISA implementation at runtime using the `CPU_ISA_DISPATCH` macro [src/cpu/cpu_isa.h:42-83]().

```mermaid
flowchart LR
    CPU["cpu::get_cpu_isa()"] --> ISACheck["ISA Capabilities Check"]
    ISACheck --> |"x86-64"| X86Features["cpu_supports_avx512/avx2/avx"]
    ISACheck --> |"ARM64"| ARMFeatures["cpu_supports_neon"]
    
    X86Features --> ISASelection["Optimal CpuIsa Selection"]
    ARMFeatures --> ISASelection
    
    ISASelection --> Dispatch["CPU_ISA_DISPATCH"]
    
    subgraph "ISA-specific Kernels"
        Kernel_GENERIC["CpuIsa::GENERIC"]
        Kernel_AVX["CpuIsa::AVX"]
        Kernel_AVX2["CpuIsa::AVX2"]
        Kernel_AVX512["CpuIsa::AVX512"]
        Kernel_NEON["CpuIsa::NEON"]
    end
    
    Dispatch --> Kernel_GENERIC
    Dispatch --> Kernel_AVX
    Dispatch --> Kernel_AVX2
    Dispatch --> Kernel_AVX512
    Dispatch --> Kernel_NEON
```
**Sources:** [src/cpu/cpu_info.cc:1-62](), [src/cpu/cpu_isa.h:1-84](), [src/utils.cc:34-46]()

### Build Configuration Options

CTranslate2 provides several build-time options to enable or disable specific hardware backends in `CMakeLists.txt` [CMakeLists.txt:10-25]():

| Option | Description | Default |
|--------|-------------|---------|
| `WITH_MKL` | Compile with Intel MKL backend | ON |
| `WITH_DNNL` | Compile with oneDNN backend | OFF |
| `WITH_ACCELERATE` | Compile with Apple Accelerate backend | OFF |
| `WITH_OPENBLAS` | Compile with OpenBLAS backend | OFF |
| `WITH_RUY` | Compile with Ruy backend | OFF |
| `WITH_CUDA` | Compile with CUDA backend | OFF |
| `WITH_CUDNN` | Compile with cuDNN backend | OFF |
| `WITH_TENSOR_PARALLEL` | Compile with NCCL and MPI for distributed inference | OFF |
| `WITH_FLASH_ATTN` | Compile with Flash Attention 2 support | OFF |

## CPU Optimization

CTranslate2 supports several optimized CPU backends for matrix multiplication (GEMM). The selection logic is defined in `cpu::get_gemm_backend` [src/cpu/backend.cc:50-90]().

| Backend | Implementation | Target Hardware |
|---------|----------------|-----------------|
| **Intel MKL** | `GemmBackend::MKL` | Intel CPUs (preferred for Intel) |
| **oneDNN** | `GemmBackend::DNNL` | Intel CPUs |
| **OpenBLAS** | `GemmBackend::OPENBLAS` | Generic x86 CPUs |
| **Ruy** | `GemmBackend::RUY` | ARM CPUs (AArch64) |
| **Accelerate** | `GemmBackend::ACCELERATE` | Apple Silicon / macOS |

For more details on runtime selection and threading, see [CPU Backends and ISA Dispatch](#6.1).

**Sources:** [src/cpu/backend.cc:33-90](), [src/utils.cc:47-57]()

## GPU Acceleration

GPU acceleration is implemented via CUDA (and HIP for AMD ROCm). Key features include:

- **cuBLAS & cuDNN**: Used for GEMM and convolution operations [src/cuda/utils.cc:100-154]().
- **Flash Attention**: Optimized attention kernels for reduced memory bandwidth [src/layers/flash_attention.cc:1-151]().
- **Dynamic Loading**: Option to load CUDA libraries at runtime [CMakeLists.txt:18]().
- **Tensor Parallelism**: Distributed inference across multiple GPUs using NCCL [src/cuda/utils.h:59-66]().

For more details on device management and compute capabilities, see [GPU Acceleration](#6.2).

**Sources:** [src/cuda/utils.cc:1-203](), [src/cuda/utils.h:1-145](), [src/ops/topk_gpu.cu:1-54]()

## Quantization

CTranslate2 supports a wide range of quantization schemes to reduce memory footprint and increase throughput [README.md:29-34]().

- **Integer Quantization**: INT8, INT16, and AWQ (INT4) [src/cpu/backend.cc:51-54]().
- **Floating Point Precision**: FP16 and BF16 for GPU acceleration [src/utils.cc:65-68]().
- **Mixed Precision**: Ability to use different precisions for weights and computation (e.g., `INT8_FLOAT16`) [src/cpu/backend.cc:53]().

For detailed explanations of scaling and hardware requirements, see [Quantization](#6.3).

**Sources:** [src/cpu/backend.cc:50-60](), [src/utils.cc:48-57](), [src/cuda/utils.h:110-113]()

## Memory Optimization

CTranslate2 uses specialized allocators to manage memory dynamically and efficiently:
- **CPU Allocator**: Implemented in `src/cpu/allocator.cc` [CMakeLists.txt:118]().
- **CUDA Caching Allocator**: Implemented in `src/cuda/allocator.cc` to minimize allocation overhead [CMakeLists.txt:231]().

The library also supports **Weight Packing** [src/cpu/backend.cc:101-106]() to reorganize weights into a layout that is optimal for specific GEMM backends like Intel MKL.

**Sources:** [src/allocator.cc:1-229](), [src/cpu/backend.cc:101-106](), [src/utils.cc:33]()

---

# Page: CPU Backends and ISA Dispatch

# CPU Backends and ISA Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/primitives.h](include/ctranslate2/primitives.h)
- [src/cpu/backend.cc](src/cpu/backend.cc)
- [src/cpu/backend.h](src/cpu/backend.h)
- [src/cpu/cpu_info.cc](src/cpu/cpu_info.cc)
- [src/cpu/cpu_info.h](src/cpu/cpu_info.h)
- [src/cpu/cpu_isa.cc](src/cpu/cpu_isa.cc)
- [src/cpu/cpu_isa.h](src/cpu/cpu_isa.h)
- [src/cpu/kernels.cc](src/cpu/kernels.cc)
- [src/cpu/kernels.h](src/cpu/kernels.h)
- [src/cpu/parallel.cc](src/cpu/parallel.cc)
- [src/cpu/parallel.h](src/cpu/parallel.h)
- [src/cpu/primitives.cc](src/cpu/primitives.cc)
- [src/cpu/vec.h](src/cpu/vec.h)
- [src/cpu/vec_avx.h](src/cpu/vec_avx.h)
- [src/cpu/vec_avx512.h](src/cpu/vec_avx512.h)
- [src/cpu/vec_neon.h](src/cpu/vec_neon.h)
- [src/cuda/helpers.h](src/cuda/helpers.h)
- [src/cuda/primitives.cu](src/cuda/primitives.cu)
- [src/ops/quantize_cpu.cc](src/ops/quantize_cpu.cc)
- [tests/benchmark_ops.cc](tests/benchmark_ops.cc)
- [tests/primitives_test.cc](tests/primitives_test.cc)
- [third_party/BS_thread_pool.hpp](third_party/BS_thread_pool.hpp)
- [third_party/avx_mathfun.h](third_party/avx_mathfun.h)
- [third_party/neon_mathfun.h](third_party/neon_mathfun.h)

</details>



This page documents the CPU acceleration backends supported by CTranslate2, how they are integrated into the system, and how they optimize performance for neural network inference on CPU hardware. For GPU acceleration features, see [GPU Acceleration](#6.2).

## Overview of CPU Backends

CTranslate2 supports multiple CPU backend libraries to optimize mathematical operations, particularly matrix multiplications (GEMM) that form the core of Transformer model inference. These backends provide highly optimized implementations tailored to specific CPU architectures and instruction sets.

```mermaid
flowchart LR
    subgraph "CTranslate2 CPU Backends"
        direction TB
        MKL["Intel MKL"] --> |"x86_64"| CPUOps["CPU Operations"]
        DNNL["oneDNN/DNNL"] --> |"x86_64"| CPUOps
        OpenBLAS --> |"x86_64/ARM"| CPUOps
        Ruy["Google Ruy"] --> |"ARM/x86"| CPUOps
        Accelerate["Apple Accelerate"] --> |"macOS/iOS"| CPUOps
    end
    
    subgraph "CPU Operations [primitives.cc]"
        CPUOps --> MatMul["GEMM (Matrix Mult)"]
        CPUOps --> ActFuncs["Activation Functions"]
        CPUOps --> LayerNorm["Layer Normalization"]
        CPUOps --> VecOps["Vector Operations"]
    end
    
    MatMul --> TransformerLayers["Transformer Layers"]
    ActFuncs --> TransformerLayers
    LayerNorm --> TransformerLayers
    VecOps --> TransformerLayers
    
    TransformerLayers --> ModelExecution["Model Execution"]
```

Sources: [src/cpu/backend.cc:33-48](), [src/cpu/primitives.cc:8-26](), [src/cpu/kernels.h:10-131]()

## Supported CPU Backends

CTranslate2 can be built with support for multiple backends and selects the most appropriate one at runtime based on the `ComputeType` and hardware capabilities.

| Backend | Code Identifier | Description |
|---------|-----------------|-------------|
| Intel MKL | `GemmBackend::MKL` | Intel's Math Kernel Library, highly optimized for Intel CPUs. Supports FP32, INT16, and INT8. |
| oneDNN | `GemmBackend::DNNL` | Intel's Deep Neural Network Library. Used for FP32 and INT8 operations. |
| OpenBLAS | `GemmBackend::OPENBLAS` | Open-source BLAS implementation for x86 and ARM. |
| Ruy | `GemmBackend::RUY` | Google's matrix multiplication library, optimized for ARM (used for INT8/FP32). |
| Accelerate | `GemmBackend::ACCELERATE` | Apple's performance libraries for macOS/iOS devices. |

The selection logic resides in `get_gemm_backend` [src/cpu/backend.cc:50-90](), which prioritizes MKL on Genuine Intel CPUs [src/cpu/backend.cc:57-62]().

Sources: [src/cpu/backend.cc:10-31](), [src/cpu/backend.cc:50-90](), [src/cpu/primitives.cc:115-124]()

## CPU Instruction Set Optimization (ISA Dispatch)

CTranslate2 implements CPU-specific optimizations by detecting and utilizing advanced instruction sets (ISA) at runtime. The `CPU_ISA_DISPATCH` macro is used throughout `src/cpu/primitives.cc` to call the best available implementation [src/cpu/primitives.cc:88-145]().

```mermaid
flowchart TD
    subgraph "ISA Selection [kernels.cc]"
        direction TB
        Check["__AVX512F__ defined?"]
        Check -->|Yes| UseAVX512["CpuIsa::AVX512"]
        Check -->|No| CheckAVX2["__AVX2__ defined?"]
        CheckAVX2 -->|Yes| UseAVX2["CpuIsa::AVX2"]
        CheckAVX2 -->|No| CheckAVX["__AVX__ defined?"]
        CheckAVX -->|Yes| UseAVX["CpuIsa::AVX"]
        CheckAVX -->|No| CheckNEON["__ARM_NEON defined?"]
        CheckNEON -->|Yes| UseNEON["CpuIsa::NEON"]
        CheckNEON -->|No| UseGeneric["CpuIsa::GENERIC"]
    end
    
    UseAVX512 --> VecOps["Vec<T, AVX512>"]
    UseAVX2 --> VecOps["Vec<T, AVX2>"]
    UseNEON --> VecOps["Vec<T, NEON>"]
    UseGeneric --> VecOps["Vec<T, GENERIC>"]
```

Sources: [src/cpu/kernels.cc:5-20](), [src/cpu/cpu_info.cc:22-40](), [src/cpu/cpu_isa.h:5-15]()

## Vec<T, ISA> Template Class System

The `Vec<T, ISA>` template class provides a unified abstraction for SIMD (Single Instruction, Multiple Data) operations.

| ISA Type | Width (float) | Implementation File |
|----------|---------------|---------------------|
| `GENERIC` | 1 | [src/cpu/vec.h]() |
| `AVX` / `AVX2` | 8 | [src/cpu/vec_avx.h]() |
| `AVX512` | 16 | [src/cpu/vec_avx512.h]() |
| `NEON` | 4 | [src/cpu/vec_neon.h]() |

### Key Class Members
The `Vec` class defines static methods that map to architecture-specific intrinsics:
- `load(ptr)`: Loads data into a vector register [src/cpu/vec_avx.h:53-55]().
- `store(val, ptr)`: Stores vector register to memory [src/cpu/vec_avx.h:85-87]().
- `mul_add(a, b, c)`: Performs Fused Multiply-Add (FMA) if supported [src/cpu/vec_avx.h:176-182]().
- `exp(a)`, `tanh(a)`, `erf(a)`: Optimized transcendental functions [src/cpu/vec_avx.h:128-150]().

Sources: [src/cpu/vec.h:13-151](), [src/cpu/vec_avx.h:42-203](), [src/cpu/vec_avx512.h:11-159]()

## Vectorized Kernels and Transformations

Vectorized operations are implemented using higher-order functions that handle the iteration logic and remainder processing.

### Vectorized Transform Pattern
The functions `vectorized_unary_transform` and `vectorized_binary_transform` process data in chunks of `Vec<T, ISA>::width` [src/cpu/kernels.cc:47-83]().

```mermaid
flowchart TD
    Start["Array Size N"] --> CalcRem["remaining = N % width"]
    CalcRem --> Loop["For i = 0 to N-remaining step width"]
    Loop --> Load["Vec::load(x + i)"]
    Load --> Op["Apply Function (e.g., gelu_func)"]
    Op --> Store["Vec::store(res, y + i)"]
    Store --> Loop
    Loop --> Remainder{"remaining > 0?"}
    Remainder -->|Yes| LoadTail["Vec::load(x + N-rem, rem)"]
    LoadTail --> OpTail["Apply Function"]
    OpTail --> StoreTail["Vec::store(res, y + N-rem, rem)"]
```

### Supported Kernels
- **Activations**: ReLU, GELU (standard, tanh, and sigmoid variants), Swish, Sigmoid [src/cpu/kernels.cc:147-198]().
- **Reductions**: `reduce_sum`, `reduce_max`, `reduce_amax` [src/cpu/kernels.cc:284-315]().
- **Normalization**: `layer_norm` and `rms_norm` [src/cpu/kernels.cc:398-490]().
- **Quantization**: `quantize_s8` for INT8 conversion [src/cpu/kernels.cc:492-540]().

Sources: [src/cpu/kernels.cc:47-124](), [src/cpu/kernels.cc:147-540](), [src/cpu/kernels.h:10-122]()

## Parallel Execution Model

CPU operations are parallelized using either **OpenMP** or a built-in **lightweight thread pool** (`BS::light_thread_pool`) [src/cpu/parallel.h:5-9]().

- **`parallel_for`**: Dispatches a loop across multiple threads based on a `grain_size` [src/cpu/parallel.h:39-86]().
- **Grain Size**: The `GRAIN_SIZE` constant (default 32768) prevents over-parallelization of small arrays [src/cpu/parallel.h:22]().
- **Thread Management**: Users can control threading via `OMP_NUM_THREADS` or the `ctranslate2::cpu::set_num_threads` function [src/cpu/parallel.h:32]().

Sources: [src/cpu/parallel.h:17-86](), [src/cpu/parallel.cc:1-40]()

## Runtime Configuration and Environment Variables

The CPU backend behavior can be tuned via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `CT2_USE_MKL` | Auto | Set to `0` to disable MKL even on Intel CPUs [src/cpu/backend.cc:11-26](). |
| `CT2_PACKED_GEMM` | `true` | Enables weight packing for MKL GEMM to improve performance [src/cpu/backend.cc:101-106](). |
| `OMP_NUM_THREADS` | System | Controls OpenMP thread count. |

Sources: [src/cpu/backend.cc:11-31](), [src/cpu/backend.cc:101-106](), [src/cpu/parallel.h:55-68]()

---

# Page: GPU Acceleration

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/devices.h](include/ctranslate2/devices.h)
- [include/ctranslate2/layers/attention_layer.h](include/ctranslate2/layers/attention_layer.h)
- [include/ctranslate2/layers/flash_attention.h](include/ctranslate2/layers/flash_attention.h)
- [include/ctranslate2/ops/flash-attention/softmax.h](include/ctranslate2/ops/flash-attention/softmax.h)
- [include/ctranslate2/ops/flash_attention.h](include/ctranslate2/ops/flash_attention.h)
- [include/ctranslate2/primitives.h](include/ctranslate2/primitives.h)
- [include/ctranslate2/replica_pool.h](include/ctranslate2/replica_pool.h)
- [src/cpu/primitives.cc](src/cpu/primitives.cc)
- [src/cuda/cublas_stub.cc](src/cuda/cublas_stub.cc)
- [src/cuda/helpers.h](src/cuda/helpers.h)
- [src/cuda/nccl_stub.cc](src/cuda/nccl_stub.cc)
- [src/cuda/primitives.cu](src/cuda/primitives.cu)
- [src/cuda/random.cu](src/cuda/random.cu)
- [src/cuda/random.h](src/cuda/random.h)
- [src/cuda/utils.cc](src/cuda/utils.cc)
- [src/cuda/utils.h](src/cuda/utils.h)
- [src/devices.cc](src/devices.cc)
- [src/layers/attention_layer.cc](src/layers/attention_layer.cc)
- [src/layers/flash_attention.cc](src/layers/flash_attention.cc)
- [src/ops/flash_attention.cc](src/ops/flash_attention.cc)
- [src/ops/flash_attention_gpu.cu](src/ops/flash_attention_gpu.cu)
- [src/ops/topk_gpu.cu](src/ops/topk_gpu.cu)
- [tests/primitives_test.cc](tests/primitives_test.cc)
- [tools/benchmark_tensor_parallel/benchmark.py](tools/benchmark_tensor_parallel/benchmark.py)

</details>



This page documents how CTranslate2 leverages GPU hardware to accelerate inference for transformer models. It covers the CUDA backend architecture, supported precision modes, performance optimizations like Flash Attention, and multi-GPU capabilities. For information about CPU optimization, see [CPU Backends and ISA Dispatch](#6.1).

## GPU Backend Architecture

CTranslate2's GPU acceleration is built on NVIDIA's CUDA platform, with support for various precision modes and optimizations. The system intelligently dispatches operations to the appropriate CUDA implementations based on the device, precision, and available hardware capabilities.

```mermaid
graph TD
    subgraph "GPU Architecture"
        Device["Device Selection"] --> DeviceManagement["Device Management"]
        DeviceManagement --> CudaBackend["CUDA Backend"]
        CudaBackend --> CudaOperations["CUDA Operations"]
        
        subgraph "CUDA Operations"
            CudaOperations --> MatMul["Matrix Multiplication (cuBLAS)"]
            CudaOperations --> Kernels["Custom CUDA Kernels"]
            CudaOperations --> ConvOps["Convolution Operations (cuDNN)"]
            CudaOperations --> FlashAttn["Flash Attention"]
        end
        
        CudaBackend --> CudaResources["CUDA Resources"]
        
        subgraph "CUDA Resources"
            CudaResources --> Streams["CUDA Streams"]
            CudaResources --> Handles["cuBLAS/cuDNN Handles"]
            CudaResources --> Memory["GPU Memory Management"]
        end
        
        CudaBackend --> MultiGPU["Multi-GPU Support"]
        
        subgraph "Multi-GPU Support"
            MultiGPU --> TensorParallel["Tensor Parallelism"]
            TensorParallel --> NCCL["NCCL Communication"]
        end
    end
```

### Device Management

The library uses a dual-device architecture that abstracts the underlying hardware through the `Device` enum defined in [include/ctranslate2/devices.h:13-16]().

```mermaid
classDiagram
    class Device {
        <<enum>>
        CPU
        CUDA
    }
    
    class DeviceFunctions {
        str_to_device(string)
        device_to_str(Device)
        get_device_count(Device)
        get_device_index(Device)
        set_device_index(Device, int)
    }
    
    class ScopedDeviceSetter {
        Device _device
        int _prev_index
        int _new_index
        ScopedDeviceSetter(Device, int)
        ~ScopedDeviceSetter()
    }
    
    Device <-- DeviceFunctions : uses
    ScopedDeviceSetter --> Device : manages
```

The `ScopedDeviceSetter` class provides a convenient way to temporarily switch between GPU devices within a specific scope [include/ctranslate2/devices.h:32-53](). When the object goes out of scope, the previous device is automatically restored via its destructor [include/ctranslate2/devices.h:43-47]().

Sources: [include/ctranslate2/devices.h:1-81](), [src/devices.cc:1-300]()

### CUDA Resources Management

CTranslate2 manages CUDA resources like streams and handles in a thread-local manner, ensuring thread safety when processing multiple requests concurrently. The library assigns the default CUDA stream to the main thread while child threads create their own streams [src/cuda/utils.cc:70-85]().

```mermaid
classDiagram
    class CudaStream {
        int _device
        cudaStream_t _stream
        CudaStream()
        ~CudaStream()
        cudaStream_t get()
    }
    
    class CublasHandle {
        int _device
        cublasHandle_t _handle
        CublasHandle()
        ~CublasHandle()
        cublasHandle_t get()
    }
    
    class CudaUtils {
        cudaStream_t get_cuda_stream()
        cublasHandle_t get_cublas_handle()
        get_device_properties(int)
        gpu_supports_int8(int)
        gpu_has_fp16_tensor_cores(int)
    }
    
    CudaUtils --> CudaStream : creates
    CudaUtils --> CublasHandle : creates
```

Each thread gets its own CUDA stream via `get_cuda_stream()` [src/cuda/utils.cc:122-125]() and cuBLAS handle via `get_cublas_handle()` [src/cuda/utils.cc:127-130](). If compiled with cuDNN, a `CudnnHandle` is similarly managed [src/cuda/utils.cc:132-155]().

Sources: [src/cuda/utils.cc:70-173](), [src/cuda/utils.h:100-105]()

## GPU Detection and Capability Checking

CTranslate2 performs automatic GPU detection and capability checking to determine the optimal configurations. The function `has_gpu()` returns true if `cudaGetDeviceCount` returns at least one device [src/cuda/utils.cc:175-185]().

The system checks for specific hardware features:
*   **Compute Capability**: Retrieved via `cudaGetDeviceProperties` [src/cuda/utils.cc:187-203]().
*   **INT8 Support**: Checked via `gpu_supports_int8` [src/cuda/utils.cc:225-228]().
*   **Tensor Cores**: Detected for INT8 [src/cuda/utils.cc:230-233]() and FP16 [src/cuda/utils.cc:235-238]().

Sources: [src/cuda/utils.cc:175-238](), [src/devices.cc:24-29]()

## Precision Modes

CTranslate2 supports multiple precision modes on GPU to balance performance and memory usage. Precision is mapped to cuDNN types via `get_cudnn_data_type` [src/cuda/utils.cc:157-172]().

| Precision Mode | C++ Type | CUDA/HIP Mapping |
|----------------|----------|------------------|
| FP32 | `float` | `CUDA_R_32F` |
| FP16 | `float16_t` | `__half` / `CUDA_R_16F` |
| BF16 | `bfloat16_t` | `__nv_bfloat16` / `CUDA_R_16BF` |
| INT8 | `int8_t` | `CUDA_R_8I` |

The library provides a `device_cast` helper to map CTranslate2 types to internal CUDA types like `__half` or `__nv_bfloat16` [src/cuda/helpers.h:44-71]().

Sources: [src/cuda/utils.cc:157-172](), [src/cuda/helpers.h:44-71](), [src/cuda/primitives.cu:11-26]()

## Performance Optimizations

### Flash Attention

CTranslate2 integrates Flash Attention to optimize memory usage and speed for transformer attention layers. The `AttentionLayer` class can be initialized with `is_flash_attn=true` [src/layers/attention_layer.cc:112-119](). When using Flash Attention, rotary embeddings are handled differently (without transposing) compared to standard attention [src/layers/attention_layer.cc:129]().

Sources: [src/layers/attention_layer.cc:112-140](), [include/ctranslate2/layers/attention.h]()

### CUDA Kernels and Primitives

Low-level operations are implemented in `primitives<Device::CUDA>`. These use a combination of:
1.  **Thrust**: For standard algorithms like `fill`, `copy`, and `reduce` [src/cuda/primitives.cu:50-140]().
2.  **cuBLAS**: For matrix multiplications (GEMM) [src/cuda/primitives.cu:11-26]().
3.  **Custom Kernels**: For domain-specific logic like `TopK` [src/ops/topk_gpu.cu:28-50]().

The `TopK` implementation on GPU uses an adaptation of kernels from FasterTransformer and MarianNMT, utilizing `cub::BlockReduce` for efficient parallel reduction [src/ops/topk_gpu.cu:181-195]().

Sources: [src/cuda/primitives.cu:40-184](), [src/ops/topk_gpu.cu:1-195](), [include/ctranslate2/primitives.h:10-11]()

## Multi-GPU Support

### Tensor Parallelism

CTranslate2 supports tensor parallelism to split model weights across multiple GPUs. This is managed via the `ScopedMPISetter` which initializes MPI and NCCL [src/devices.cc:141-164]().

```mermaid
flowchart TD
    subgraph "Tensor Parallelism Initialization"
        MPI_Init["MPI_Init"] --> Rank["MPI_Comm_rank"]
        Rank --> Size["MPI_Comm_size"]
        Size --> Hash["Get Host Hash"]
        Hash --> NCCL_Init["ncclCommInitRank"]
    end
    
    subgraph "Execution"
        NCCL_Init --> Layer["Parallel Layer Execution"]
        Layer --> AllReduce["ncclAllReduce (via getNcclComm)"]
    end
```

The library uses NCCL for communication between shards [src/devices.cc:188-203](). Tensor parallelism is enabled by setting `tensor_parallel=true` in the `ModelLoader` or `ReplicaPool` [include/ctranslate2/replica_pool.h:37-43]().

Sources: [src/devices.cc:134-230](), [include/ctranslate2/devices.h:55-80](), [include/ctranslate2/replica_pool.h:28-45]()

### HIP Support (AMD GPUs)

CTranslate2 includes a compatibility layer for AMD GPUs via ROCm/HIP. Macros in `src/cuda/utils.h` and `src/cuda/primitives.cu` map standard CUDA calls (e.g., `cudaMalloc`, `cublasSgemm`) to their HIP equivalents (e.g., `hipMalloc`, `hipblasSgemm`) [src/cuda/utils.cc:13-36](), [src/cuda/primitives.cu:3-26]().

Sources: [src/cuda/utils.cc:13-36](), [src/cuda/primitives.cu:3-26](), [src/cuda/utils.h:5-29]()

---

# Page: Quantization

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/quantization.md](docs/quantization.md)
- [include/ctranslate2/ops/awq/gemm.h](include/ctranslate2/ops/awq/gemm.h)
- [include/ctranslate2/ops/awq/gemv.h](include/ctranslate2/ops/awq/gemv.h)
- [include/ctranslate2/ops/dequantize.h](include/ctranslate2/ops/dequantize.h)
- [include/ctranslate2/ops/quantize.h](include/ctranslate2/ops/quantize.h)
- [python/cpp/module.cc](python/cpp/module.cc)
- [python/cpp/module.h](python/cpp/module.h)
- [python/ctranslate2/models/__init__.py](python/ctranslate2/models/__init__.py)
- [src/ops/awq/gemm.cc](src/ops/awq/gemm.cc)
- [src/ops/awq/gemv.cc](src/ops/awq/gemv.cc)
- [src/ops/bias_add_gpu.cu](src/ops/bias_add_gpu.cu)
- [src/ops/dequantize.cc](src/ops/dequantize.cc)
- [src/ops/dequantize_cpu.cc](src/ops/dequantize_cpu.cc)
- [src/ops/dequantize_gpu.cu](src/ops/dequantize_gpu.cu)
- [src/ops/quantize.cc](src/ops/quantize.cc)
- [src/ops/quantize_gpu.cu](src/ops/quantize_gpu.cu)

</details>



Quantization is a technique used in CTranslate2 to reduce model size and accelerate inference with minimal impact on accuracy. This document details the supported quantization schemes, implementation of quantization and dequantization operations, runtime compute type resolution, and hardware backend support.

## Overview

Quantization reduces the precision of model weights and/or activations. CTranslate2 separates the **storage type** (quantization applied during conversion) from the **compute type** (precision used during runtime execution). This flexibility allows models to be stored in highly compressed formats while executing in the most efficient precision supported by the target hardware.

**Sources:** [docs/quantization.md:3-10](), [docs/quantization.md:36-38](), [docs/quantization.md:73-75]()

## Supported Quantization Schemes

CTranslate2 supports the following precision types for storage and computation:

| Type | Description | Hardware Support |
| :--- | :--- | :--- |
| `int8` | 8-bit integer weights with per-channel scaling. | NVIDIA GPU (CC 6.1, >=7.0), Intel MKL/oneDNN, ARM Ruy. |
| `int16` | 16-bit integer weights with 10-bit precision. | Intel CPU with MKL. |
| `float16` | 16-bit half-precision floating point. | NVIDIA GPU (CC >= 7.0). |
| `bfloat16` | 16-bit brain floating point. | NVIDIA GPU (CC >= 8.0). |
| `int8_float32` | INT8 weights, FP32 activations/compute. | Broad CPU/GPU support via dequantization. |
| `int8_float16` | INT8 weights, FP16 activations/compute. | NVIDIA GPU (CC >= 7.0). |
| `int8_bfloat16` | INT8 weights, BF16 activations/compute. | NVIDIA GPU (CC >= 8.0). |
| `awq` | 4-bit Activation-aware Weight Quantization. | NVIDIA GPU (CC >= 7.5). |

**Sources:** [docs/quantization.md:5-9](), [docs/quantization.md:108-172](), [python/cpp/module.cc:14-45]()

## Quantization Implementation

### INT8 Symmetric Quantization
For `int8`, CTranslate2 applies symmetric quantization to the weights of embedding and linear layers. The implementation uses per-row (per-channel) scaling factors.

The quantization formula is:
```text
scale[i] = 127 / max(abs(W[i,:]))
WQ[i,j] = round(scale[i] * W[i,j])
```

In the CUDA implementation, this is handled by `quantize_kernel` which performs a block reduction to find the absolute maximum of a row before applying the scale and rounding.

**Sources:** [docs/quantization.md:116-126](), [src/ops/quantize_gpu.cu:57-85](), [src/ops/quantize.cc:35-43]()

### INT16 Quantization
For `int16`, a global scale (or per-layer scale) is used to map weights to a 10-bit range (leaving bits for accumulation).
```text
scale = 2^10 / max(abs(W))
```
The `Quantize` op defaults to a global scale of 1000 for INT16.

**Sources:** [docs/quantization.md:140-146](), [src/ops/quantize.cc:8-19]()

### AWQ (4-bit)
AWQ quantization stores weights in half-precision (`float16`) but quantized to 4-bit representations. Scale and zero-point parameters are stored as `int32`. Compute is performed in `float16`.

**Sources:** [docs/quantization.md:166-173]()

## Operations and Data Flow

The `ops::Quantize` and `ops::Dequantize` classes manage the transformation between floating-point and integer domains.

### Quantization Process
The `ops::Quantize` operator takes a floating-point `StorageView` and produces a quantized `StorageView` along with a `StorageView` containing the scales.

```mermaid
graph LR
    subgraph "ops::Quantize::operator()"
        Input["StorageView (FP32/FP16)"] --> Dispatch["DEVICE_AND_FLOAT_DISPATCH"]
        Dispatch --> QuantKern["quantize_kernel (CUDA/CPU)"]
        QuantKern --> Output["StorageView (INT8/INT16)"]
        QuantKern --> Scales["StorageView (Scales)"]
    end
```
**Sources:** [include/ctranslate2/ops/quantize.h:8-35](), [src/ops/quantize.cc:21-50](), [src/ops/quantize_gpu.cu:87-105]()

### Dequantization and GEMM Integration
Dequantization occurs either as a standalone operation or fused with GEMM output. The `ops::Dequantize` operator can rescale `int32` GEMM outputs directly to the target floating-point type, optionally fusing bias addition and activation functions (ReLU, GELU, Swish, etc.).

```mermaid
graph TD
    subgraph "DequantizeGemmOutput (Fused Logic)"
        C["GEMM Output (INT32)"]
        AScale["A Scales (FP32)"]
        BScale["B Scales (FP32)"]
        Bias["Bias (FP16/FP32/BF16)"]
        
        C --> Rescale["v = c[i] / (a_scale * b_scale)"]
        AScale --> Rescale
        BScale --> Rescale
        Rescale --> AddBias["v = v + bias"]
        Bias --> AddBias
        AddBias --> Act["Activation(v)"]
        Act --> Y["Output (FP16/FP32/BF16)"]
    end
```
**Sources:** [include/ctranslate2/ops/dequantize.h:17-24](), [src/ops/dequantize_gpu.cu:30-54](), [src/ops/dequantize_gpu.cu:70-121]()

## Runtime Compute Type Resolution

When a model is loaded, the `compute_type` parameter determines how the model is executed. If the requested type is not supported by the hardware, the runtime performs implicit conversion.

### Implicit Type Conversion Logic
The library queries hardware capabilities via functions like `mayiuse_int8` and `mayiuse_float16` to determine the optimal fallback.

**On CPU (x86-64/ARM64):**
- `int16` falls back to `float32` if MKL is not available.
- `float16`/`bfloat16` typically fall back to `float32`.

**On GPU (NVIDIA):**
- CC < 7.0: `float16` falls back to `float32`.
- CC < 8.0: `bfloat16` falls back to `float32`.
- CC < 6.1: `int8` falls back to `float32`.

**Sources:** [docs/quantization.md:77-98](), [python/cpp/module.cc:14-45]()

### User Interface for Type Querying
The Python API provides `ctranslate2.get_supported_compute_types(device, device_index)` to allow users to inspect available optimizations at runtime.

**Sources:** [python/cpp/module.cc:59-74]()

## Summary Table: Quantization on Model Loading

| `compute_type` | Behavior |
| :--- | :--- |
| `default` | Use the type specified during model conversion. |
| `auto` | Select the fastest supported type for the current hardware. |
| `int8_*` | Force 8-bit weights with specific activation precision. |
| `float16` | Force 16-bit floating point compute. |

**Sources:** [docs/quantization.md:52-66]()

---

# Page: Python Interface

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/generation.h](include/ctranslate2/generation.h)
- [include/ctranslate2/translation.h](include/ctranslate2/translation.h)
- [python/cpp/generator.cc](python/cpp/generator.cc)
- [python/cpp/storage_view.cc](python/cpp/storage_view.cc)
- [python/cpp/translator.cc](python/cpp/translator.cc)
- [python/ctranslate2/__init__.py](python/ctranslate2/__init__.py)
- [python/install_requirements.txt](python/install_requirements.txt)
- [python/tests/test_spec.py](python/tests/test_spec.py)
- [python/tests/test_storage_view.py](python/tests/test_storage_view.py)
- [python/tests/test_translator.py](python/tests/test_translator.py)
- [python/tests/test_utils.py](python/tests/test_utils.py)
- [src/models/language_model.cc](src/models/language_model.cc)

</details>



This page documents the Python bindings for CTranslate2, which provide access to the core C++ functionality through a high-level, Pythonic API. This interface enables direct usage of CTranslate2's optimized model inference in Python applications, with seamless integration into the Python ecosystem.

For information about the internal binding logic, threading, and the `ReplicaPool` helper, see [Python Bindings Architecture](#7.1). For details on defining model specifications in Python for conversion, see [Model Specifications](#7.2).

## Architecture Overview

The Python interface is implemented as a Python extension module (`_ext`) that wraps the C++ library using **pybind11**. This architecture allows Python code to benefit from the performance optimizations in the C++ implementation while maintaining a user-friendly interface.

### System to Code Mapping
The following diagram bridges the high-level Python concepts to the underlying C++ entities defined in the bindings.

```mermaid
graph TD
    subgraph "Python User Space"
        User["Python Script"]
        PyModule["ctranslate2 module"]
    end
    
    subgraph "pybind11 Glue Layer (python/cpp/)"
        Wrapper["ReplicaPoolHelper&lt;T&gt;"]
        TransWrap["TranslatorWrapper"]
        GenWrap["GeneratorWrapper"]
    end
    
    subgraph "C++ Core Space (src/)"
        Pool["ReplicaPool"]
        CppTrans["ctranslate2::Translator"]
        CppGen["ctranslate2::Generator"]
    end

    User --> PyModule
    PyModule --> TransWrap
    PyModule --> GenWrap
    TransWrap --> Wrapper
    GenWrap --> Wrapper
    Wrapper --> Pool
    Pool --> CppTrans
    Pool --> CppGen
```
Sources: [python/ctranslate2/__init__.py:24-45](), [python/cpp/translator.cc:24-27](), [python/cpp/generator.cc:10-12]()

## Core Components

The Python interface exposes several high-level classes for different model types and inference needs. Most of these classes inherit from `ReplicaPoolHelper` to manage concurrent execution across multiple engine replicas.

```mermaid
classDiagram
    class Translator {
        +translate_batch()
        +translate_iterable()
        +score_batch()
        +translate_file()
        +generate_tokens()
    }
    
    class Generator {
        +generate_batch()
        +generate_iterable()
        +score_batch()
        +forward_batch()
    }
    
    class StorageView {
        +dtype
        +device
        +shape
        +from_array()
        +to_device()
    }
    
    class ReplicaPoolHelper~T~ {
        #_pool: unique_ptr~ReplicaPool~
        #_mutex: shared_mutex
        +num_replicas()
    }

    Translator --|> ReplicaPoolHelper
    Generator --|> ReplicaPoolHelper
    Translator ..> StorageView : uses
    Generator ..> StorageView : uses
```
Sources: [python/cpp/translator.cc:24-25](), [python/cpp/generator.cc:10-11](), [python/cpp/storage_view.cc:114-141]()

### Main Interface Classes

| Class | Purpose | Key File |
| --- | --- | --- |
| `Translator` | Sequence-to-sequence tasks (NMT, etc.) | [python/cpp/translator.cc:152-190]() |
| `Generator` | Causal language modeling (GPT, Llama) | [python/cpp/generator.cc:14-42]() |
| `StorageView` | Tensor abstraction for zero-copy data exchange | [python/cpp/storage_view.cc:114-141]() |
| `Encoder` | Encoder-only feature extraction | [python/ctranslate2/__init__.py:30-30]() |

### StorageView
The `StorageView` class offers a view of an N-dimensional array. It implements the `__array_interface__` and `__cuda_array_interface__`, enabling zero-copy operations with NumPy and PyTorch [python/cpp/storage_view.cc:175-187]().

## Data Flow and Execution

When a user calls a method like `translate_batch`, the Python interface handles the conversion of Python lists (tokens) into C++ structures, releases the Global Interpreter Lock (GIL), and dispatches the work to the C++ `ReplicaPool`.

```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant Wrap as "GeneratorWrapper"
    participant Pool as "ReplicaPool"
    participant Cpp as "Generator Replica"
    
    App->>Wrap: generate_batch(tokens, async=True)
    Note over Wrap: Convert tokens to BatchTokens
    Wrap->>Pool: generate_batch_async(tokens, options)
    Pool-->>Wrap: return std::future
    Wrap-->>App: return AsyncGenerationResult
    
    Note over Cpp: C++ Execution (No GIL)
    Cpp-->>Pool: computation finished
    
    App->>App: result.result()
    Note over App: Blocks until future is ready
```
Sources: [python/cpp/generator.cc:74-78](), [python/cpp/translator.cc:152-160]()

## Device and Type Management

CTranslate2 supports fine-grained control over hardware utilization directly from the Python constructors:

*   **Device Selection**: Supports `cpu`, `cuda`, and `auto` [python/cpp/generator.cc:154-155]().
*   **Compute Types**: Supports various precisions including `int8`, `int16`, `float16`, and `bfloat16` [python/cpp/storage_view.cc:100-107]().
*   **Parallelism**: Controlled via `inter_threads` (number of replicas) and `intra_threads` (OpenMP threads per replica) [python/cpp/generator.cc:143-144]().

## Integration with Ecosystem

The `StorageView` class is the primary bridge for interoperability:

```python
import numpy as np
import ctranslate2

# Zero-copy from NumPy
x = np.ones((2, 4), dtype=np.int32)
view = ctranslate2.StorageView.from_array(x)

# Zero-copy back to NumPy
y = np.array(view)
```
Sources: [python/cpp/storage_view.cc:58-85](), [python/tests/test_storage_view.py:26-35]()

## Utility Functions

The module provides several global utilities for environment inspection and control:
*   `get_cuda_device_count()`: Returns number of detected GPUs [python/ctranslate2/__init__.py:42-42]().
*   `get_supported_compute_types(device)`: Queries backend capabilities [python/ctranslate2/__init__.py:43-43]().
*   `contains_model(path)`: Validates a model directory [python/ctranslate2/__init__.py:41-41]().
*   `set_random_seed(seed)`: Ensures deterministic sampling [python/ctranslate2/__init__.py:44-44]().

For further details, see the child pages:
*   [Python Bindings Architecture](#7.1) — Deep dive into `pybind11` and the threading model.
*   [Model Specifications](#7.2) — How to define model structures for the conversion pipeline.

---

# Page: Python Bindings Architecture

# Python Bindings Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/quantization.md](docs/quantization.md)
- [include/ctranslate2/batch_reader.h](include/ctranslate2/batch_reader.h)
- [include/ctranslate2/encoder.h](include/ctranslate2/encoder.h)
- [include/ctranslate2/generation.h](include/ctranslate2/generation.h)
- [include/ctranslate2/translation.h](include/ctranslate2/translation.h)
- [python/cpp/encoder.cc](python/cpp/encoder.cc)
- [python/cpp/generation_result.cc](python/cpp/generation_result.cc)
- [python/cpp/generator.cc](python/cpp/generator.cc)
- [python/cpp/module.cc](python/cpp/module.cc)
- [python/cpp/module.h](python/cpp/module.h)
- [python/cpp/replica_pool.h](python/cpp/replica_pool.h)
- [python/cpp/storage_view.cc](python/cpp/storage_view.cc)
- [python/cpp/translation_result.cc](python/cpp/translation_result.cc)
- [python/cpp/translator.cc](python/cpp/translator.cc)
- [python/cpp/wav2vec2.cc](python/cpp/wav2vec2.cc)
- [python/ctranslate2/__init__.py](python/ctranslate2/__init__.py)
- [python/ctranslate2/extensions.py](python/ctranslate2/extensions.py)
- [python/ctranslate2/models/__init__.py](python/ctranslate2/models/__init__.py)
- [python/install_requirements.txt](python/install_requirements.txt)
- [python/tests/test_misc.py](python/tests/test_misc.py)
- [python/tests/test_spec.py](python/tests/test_spec.py)
- [python/tests/test_storage_view.py](python/tests/test_storage_view.py)
- [python/tests/test_translator.py](python/tests/test_translator.py)
- [python/tests/test_utils.py](python/tests/test_utils.py)
- [src/batch_reader.cc](src/batch_reader.cc)
- [src/encoder.cc](src/encoder.cc)
- [src/models/language_model.cc](src/models/language_model.cc)
- [tests/batching_test.cc](tests/batching_test.cc)

</details>



## Purpose and Scope

This document describes the architecture of CTranslate2's Python bindings, which expose the high-performance C++ inference engine through a Pythonic API. The bindings use `pybind11` to bridge Python and C++, providing wrapper classes that manage model replicas, handle asynchronous execution, and coordinate multi-threaded inference while managing the Python Global Interpreter Lock (GIL).

## Architecture Overview

The Python bindings follow a layered architecture where Python API classes delegate to C++ wrapper classes, which in turn manage pools of model replicas for concurrent execution.

Title: Python to C++ Core Bridge
```mermaid
graph TB
    subgraph "Python Layer (ctranslate2/__init__.py)"
        PyTranslator["ctranslate2.Translator<br/>(Python class)"]
        PyGenerator["ctranslate2.Generator<br/>(Python class)"]
    end
    
    subgraph "pybind11 Bindings Layer (python/cpp/)"
        TranslatorWrapper["TranslatorWrapper<br/>inherits ReplicaPoolHelper&lt;Translator&gt;"]
        GeneratorWrapper["GeneratorWrapper<br/>inherits ReplicaPoolHelper&lt;Generator&gt;"]
    end
    
    subgraph "ReplicaPoolHelper Template (python/cpp/replica_pool.h)"
        HelperInit["Constructor: create model, setup replicas"]
        HelperExec["Execution methods:<br/>- maybe_wait_on_futures<br/>- assert_model_is_ready"]
    end
    
    subgraph "C++ Core (src/)"
        ReplicaPool["ReplicaPool&lt;ReplicaT&gt;<br/>Thread pool management"]
        Translator["ctranslate2::Translator<br/>(C++ class)"]
        Generator["ctranslate2::Generator<br/>(C++ class)"]
    end
    
    PyTranslator --> TranslatorWrapper
    PyGenerator --> GeneratorWrapper
    
    TranslatorWrapper --> HelperInit
    TranslatorWrapper --> HelperExec
    GeneratorWrapper --> HelperInit
    
    HelperInit --> ReplicaPool
    HelperExec --> ReplicaPool
    
    ReplicaPool --> Translator
    ReplicaPool --> Generator
```
Sources: [python/ctranslate2/__init__.py:24-45](), [python/cpp/translator.cc:24-27](), [python/cpp/generator.cc:10-12]()

## pybind11 Integration and Module Structure

CTranslate2 uses `pybind11` to create a native Python extension module named `ctranslate2._ext`. The build configuration compiles C++ source files in `python/cpp/` into a shared library.

### Module Registration

Each major component registers its Python bindings in a dedicated source file using the `register_*` pattern. These are called by the main module entry point.

*   **`translator.cc`**: Registers `ctranslate2.Translator` with methods like `translate_batch` and `score_batch` [python/cpp/translator.cc:274-536]().
*   **`generator.cc`**: Registers `ctranslate2.Generator` with `generate_batch`, `score_batch`, and `forward_batch` [python/cpp/generator.cc:125-357]().
*   **`storage_view.cc`**: Registers `ctranslate2.StorageView`, `ctranslate2.DataType`, and `ctranslate2.Device` [python/cpp/storage_view.cc:99-113]().

### Python-side Extensions

After the C++ extension is loaded, `ctranslate2.extensions.register_extensions()` is called to inject high-level Python logic into the C++ classes [python/ctranslate2/__init__.py:46-49](). This includes:
*   **Iterable processing**: Adding `translate_iterable` and `generate_iterable` to handle large streams of data efficiently [python/ctranslate2/extensions.py:19-27]().
*   **Token streaming**: Adding `generate_tokens` to provide a generator-based interface for token-by-token output [python/ctranslate2/extensions.py:204-220]().

Sources: [python/ctranslate2/__init__.py:24-45](), [python/ctranslate2/extensions.py:19-27]()

## Wrapper Class Pattern

The wrapper classes (`TranslatorWrapper`, `GeneratorWrapper`) serve as intermediaries. They map Python-friendly types (like `List[str]`) to C++ internal structures (like `ctranslate2::TranslationOptions`).

### Options Mapping

The wrappers convert keyword arguments into C++ option structs:
*   **`TranslationOptions`**: Maps beam size, penalties, and decoding constraints [python/cpp/translator.cc:157-185]().
*   **`GenerationOptions`**: Maps sampling parameters (`sampling_topk`, `sampling_topp`), length constraints, and callbacks [python/cpp/generator.cc:47-73]().

### Example: GeneratorWrapper.generate_batch

Title: Execution Flow for generate_batch
```mermaid
graph LR
    subgraph "Python"
        PyCall["generator.generate_batch(tokens, ... )"]
    end
    
    subgraph "GeneratorWrapper (C++ Bindings)"
        Parse["Convert batch_type_str to BatchType"]
        Populate["Populate GenerationOptions struct"]
        Lock["Acquire shared_lock on _mutex"]
        AsyncCall["_pool->generate_batch_async()"]
    end
    
    subgraph "ReplicaPoolHelper"
        Wait["maybe_wait_on_futures()"]
    end
    
    PyCall --> Parse
    Parse --> Populate
    Populate --> Lock
    Lock --> AsyncCall
    AsyncCall --> Wait
    Wait --> PyCall
```
Sources: [python/cpp/generator.cc:16-79](), [python/cpp/replica_pool.h:1-50]()

## Threading and Concurrency Model

CTranslate2 achieves high throughput by releasing the Python Global Interpreter Lock (GIL) and using a pool of model replicas.

### GIL Management

The bindings use `py::call_guard<py::gil_scoped_release>()` on almost all execution methods [python/cpp/generator.cc:215](), [python/cpp/translator.cc:368](). This allows:
1.  Multiple Python threads to call into the same `Translator` or `Generator` instance.
2.  The C++ `ReplicaPool` to process batches in parallel on different CPU cores or GPU devices without being blocked by Python execution.

### ReplicaPoolHelper Template

The `ReplicaPoolHelper<T>` base class manages the thread-safe lifecycle of the underlying C++ pool.

| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **Thread Safety** | Uses `std::shared_mutex _mutex` for pool access. | [python/cpp/replica_pool.h]() |
| **Model Readiness** | `assert_model_is_ready()` checks if the pool is initialized. | [python/cpp/replica_pool.h]() |
| **Model Management** | `unload_model()` and `load_model()` allow swapping models in/out of memory. | [python/cpp/generator.cc:333-356]() |

Sources: [python/cpp/replica_pool.h](), [python/cpp/generator.cc:10-12]()

## Async Execution Support

CTranslate2 supports non-blocking execution through the `asynchronous=True` parameter in batch methods.

### Future Handling

When `asynchronous` is true, the `maybe_wait_on_futures` helper returns a list of `AsyncResult` objects instead of the concrete results [python/cpp/generator.cc:78]().

*   **`AsyncTranslationResult`**, **`AsyncGenerationResult`**: These Python classes wrap a `std::future`.
*   **`.result()`**: Calling this on the Python object triggers `future.get()`, which blocks until the specific batch is finished.
*   **`.done()`**: Returns immediately, indicating if the computation is finished.

Sources: [python/ctranslate2/__init__.py:25-27](), [python/cpp/generator.cc:14-15](), [python/cpp/translator.cc:120-121]()

## Type Conversions and StorageView

The bindings handle the transition between Python sequences and C++ tensors.

### StorageView Interop

`ctranslate2.StorageView` implements the array interface, allowing zero-copy sharing with NumPy and PyTorch.

*   **`from_array`**: Uses `__array_interface__` (CPU) or `__cuda_array_interface__` (GPU) to create a view of existing memory [python/cpp/storage_view.cc:58-85]().
*   **Data Types**: Maps Python/NumPy typestrings (e.g., `<f4`) to `ctranslate2::DataType` (e.g., `FLOAT32`) [python/cpp/storage_view.cc:14-34]().

### Token Processing

The C++ core works with `std::vector<std::string>` (Tokens). The bindings handle:
*   **`BatchTokens`**: `std::vector<std::vector<std::string>>`.
*   **`BatchIds`**: `std::vector<std::vector<size_t>>`.
*   **`finalize_optional_batch`**: Converts Python lists with `None` into empty C++ vectors for optional target prefixes [python/cpp/translator.cc:12-22]().

Sources: [python/cpp/storage_view.cc:58-85](), [python/cpp/translator.cc:122-152]()

## Data Flow: Python Iterable to C++ Batch

The `extensions.py` module provides the logic for the `*_iterable` methods, which bridge high-level Python iterators to the C++ batch API.

Title: Iterable Data Flow
```mermaid
graph TD
    Source["Python Iterable<br/>(e.g. file lines)"]
    Stream["_process_iterable<br/>(extensions.py)"]
    Batching["Batching Logic<br/>(max_batch_size)"]
    Rebatch["rebatch_input<br/>(src/batch_reader.cc)"]
    CPool["ReplicaPool::*_async"]
    
    Source --> Stream
    Stream --> Batching
    Batching --> Rebatch
    Rebatch --> CPool
```
1.  **`_process_iterable`**: Consumes the Python iterable without materializing the whole stream in memory [python/ctranslate2/extensions.py:38-46]().
2.  **`rebatch_input`**: In the C++ core, this function reorders examples by length (sorting) to minimize padding and improve efficiency [src/batch_reader.cc:175-199]().
3.  **Execution**: Batches are submitted to the `ReplicaPool` workers.

Sources: [python/ctranslate2/extensions.py:30-88](), [src/batch_reader.cc:174-200]()

---

# Page: Model Specifications

# Model Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/layers/attention.h](include/ctranslate2/layers/attention.h)
- [include/ctranslate2/layers/transformer.h](include/ctranslate2/layers/transformer.h)
- [include/ctranslate2/layers/wav2vec2.h](include/ctranslate2/layers/wav2vec2.h)
- [include/ctranslate2/layers/wav2vec2bert.h](include/ctranslate2/layers/wav2vec2bert.h)
- [include/ctranslate2/models/wav2vec2.h](include/ctranslate2/models/wav2vec2.h)
- [python/ctranslate2/converters/converter.py](python/ctranslate2/converters/converter.py)
- [python/ctranslate2/converters/fairseq.py](python/ctranslate2/converters/fairseq.py)
- [python/ctranslate2/converters/opennmt_py.py](python/ctranslate2/converters/opennmt_py.py)
- [python/ctranslate2/converters/opennmt_tf.py](python/ctranslate2/converters/opennmt_tf.py)
- [python/ctranslate2/converters/utils.py](python/ctranslate2/converters/utils.py)
- [python/ctranslate2/specs/__init__.py](python/ctranslate2/specs/__init__.py)
- [python/ctranslate2/specs/attention_spec.py](python/ctranslate2/specs/attention_spec.py)
- [python/ctranslate2/specs/model_spec.py](python/ctranslate2/specs/model_spec.py)
- [python/ctranslate2/specs/transformer_spec.py](python/ctranslate2/specs/transformer_spec.py)
- [python/ctranslate2/specs/wav2vec2_spec.py](python/ctranslate2/specs/wav2vec2_spec.py)
- [python/ctranslate2/specs/wav2vec2bert_spec.py](python/ctranslate2/specs/wav2vec2bert_spec.py)
- [python/ctranslate2/specs/whisper_spec.py](python/ctranslate2/specs/whisper_spec.py)
- [src/layers/attention.cc](src/layers/attention.cc)
- [src/layers/transformer.cc](src/layers/transformer.cc)
- [src/layers/wav2vec2.cc](src/layers/wav2vec2.cc)
- [src/layers/wav2vec2bert.cc](src/layers/wav2vec2bert.cc)
- [src/models/wav2vec2.cc](src/models/wav2vec2.cc)
- [src/models/wav2vec2bert.cc](src/models/wav2vec2bert.cc)

</details>



## Purpose and Scope

This document describes the Python `ModelSpec` system that defines the expected variable layout and configuration for CTranslate2 models. `ModelSpec` classes serve as an intermediate representation during model conversion, bridging training frameworks (Hugging Face Transformers, OpenNMT-py, Fairseq, etc.) to the CTranslate2 binary format.

For information about the actual model conversion process and converters, see [5.1 Conversion Pipeline and ModelSpec](). For details on how converted models are loaded and executed in C++, see [3.1 Model Loading and Initialization]().

Sources: [python/ctranslate2/specs/model_spec.py:1-100]()

## Overview

`ModelSpec` classes declare the structure and weights that converters must populate for each model architecture. They provide:

1.  **Schema definition** - Declare which variables (weights, biases, etc.) are required.
2.  **Validation** - Verify all required weights are set before serialization via `validate()` [python/ctranslate2/specs/model_spec.py:101-142]().
3.  **Optimization** - Apply variable aliasing and quantization via `optimize()` [python/ctranslate2/specs/model_spec.py:144-167]().
4.  **Serialization** - Convert to CTranslate2 binary format (`model.bin`) and `config.json` [python/ctranslate2/specs/model_spec.py:280-414]().

### Model Conversion Data Flow

Title: Conversion Flow from Framework to Specification
```mermaid
graph TB
    subgraph "Training Framework"
        TFModel["Framework Model<br/>(PyTorch, TensorFlow)"]
    end
    
    subgraph "Python Converter"
        Converter["Converter Class<br/>OpenNMTTFConverter<br/>OpenNMTPyConverter<br/>FairseqConverter"]
        Populate["Populate ModelSpec<br/>Set weights/biases<br/>Register vocabularies"]
    end
    
    subgraph "ModelSpec System"
        Spec["ModelSpec Instance<br/>TransformerSpec<br/>TransformerDecoderModelSpec<br/>WhisperSpec"]
        Validate["validate()<br/>Check all required<br/>variables are set"]
        Optimize["optimize()<br/>Alias duplicates<br/>Quantize weights"]
    end
    
    subgraph "Output"
        Binary["model.bin<br/>Serialized variables"]
        Config["config.json<br/>Model configuration"]
        Vocab["vocabulary files<br/>source/target tokens"]
    end
    
    TFModel --> Converter
    Converter --> Populate
    Populate --> Spec
    Spec --> Validate
    Validate --> Optimize
    Optimize --> Binary
    Optimize --> Config
    Optimize --> Vocab
```
Sources: [python/ctranslate2/specs/model_spec.py:1-25](), [python/ctranslate2/converters/converter.py:57-105](), [python/ctranslate2/converters/opennmt_tf.py:18-70]()

## Class Hierarchy

The `ModelSpec` system uses a class hierarchy with metaclass enforcement to ensure specifications are immutable after initialization.

Title: Model Specification Entity Relationships
```mermaid
classDiagram
    class FrozenAttr {
        +__setattr__(key, value)
    }
    
    class FrozenMeta {
        +__call__(*args, **kwargs)
    }
    
    class LayerSpec {
        +validate()
        +variables(prefix, ordered)
        +optimize(quantization)
        -_alias_variables()
        -_quantize(quantization)
    }
    
    class ModelSpec {
        +name str
        +revision int
        +config ModelConfig
        +save(output_dir)
    }
    
    class SequenceToSequenceModelSpec {
        +register_source_vocabulary(tokens)
        +register_target_vocabulary(tokens)
    }
    
    class LanguageModelSpec {
        +register_vocabulary(tokens)
    }
    
    FrozenAttr <|-- LayerSpec
    FrozenMeta <|-- LayerSpec
    LayerSpec <|-- ModelSpec
    ModelSpec <|-- SequenceToSequenceModelSpec
    ModelSpec <|-- LanguageModelSpec
```

### Key Base Classes

*   **`LayerSpec`**: Base class for all layer specifications [python/ctranslate2/specs/model_spec.py:98](). It uses `FrozenMeta` to prevent adding new attributes after instantiation [python/ctranslate2/specs/model_spec.py:84-96]().
*   **`ModelSpec`**: Top-level specification with serialization capabilities [python/ctranslate2/specs/model_spec.py:276](). It holds the model `name`, `revision`, and a `ModelConfig` instance.
*   **`SequenceToSequenceModelSpec`**: Specialized for encoder-decoder architectures like `TransformerSpec` [python/ctranslate2/specs/model_spec.py:426]().
*   **`LanguageModelSpec`**: Specialized for decoder-only architectures [python/ctranslate2/specs/model_spec.py:578]().

Sources: [python/ctranslate2/specs/model_spec.py:84-324](), [python/ctranslate2/specs/transformer_spec.py:381-420]()

## Variable System

`ModelSpec` uses a `Variable` abstraction to handle data from different sources (NumPy, PyTorch) and prepare them for binary serialization.

Title: Variable Abstraction and Entity Space
```mermaid
classDiagram
    class Variable {
        <<abstract>>
        +shape
        +dtype
        +numpy()
        +to_bytes()
    }
    
    class NumpyVariable {
        +array ndarray
    }
    
    class PyTorchVariable {
        +tensor Tensor
    }
    
    Variable <|-- NumpyVariable
    Variable <|-- PyTorchVariable
    
    LayerSpec o-- Variable : contains
```

### Variable Operations

*   **Validation**: During `validate()`, Python primitives (float, bool, str) are converted to `Variable` types [python/ctranslate2/specs/model_spec.py:114-133]().
*   **Aliasing**: `_alias_variables()` identifies duplicate tensors (e.g., shared embeddings) and replaces the redundant copies with the name of the original variable to save space [python/ctranslate2/specs/model_spec.py:169-190]().
*   **Quantization**: `_quantize()` converts `float32` variables to `int8`, `int16`, `float16`, or `bfloat16` based on the requested type [python/ctranslate2/specs/model_spec.py:191-273]().

Sources: [python/ctranslate2/specs/model_spec.py:627-768](), [python/ctranslate2/specs/model_spec.py:101-142]()

## Transformer Specifications

The `TransformerSpec` and its sub-layers define the standard Transformer architecture.

### Transformer Layer Specifications

| Class | Purpose | Key Attributes |
| :--- | :--- | :--- |
| `TransformerEncoderSpec` | Full encoder stack | `embeddings`, `position_encodings`, `layer` (list of `TransformerEncoderLayerSpec`) |
| `TransformerDecoderSpec` | Full decoder stack | `embeddings`, `position_encodings`, `layer` (list of `TransformerDecoderLayerSpec`) |
| `TransformerEncoderLayerSpec` | Single encoder layer | `self_attention`, `ffn` |
| `TransformerDecoderLayerSpec` | Single decoder layer | `self_attention`, `encoder_attention`, `ffn` |
| `MultiHeadAttentionSpec` | Attention mechanism | `queries_scale`, `layer_norm`, `linear` (Q, K, V projections) |

Sources: [python/ctranslate2/specs/transformer_spec.py:10-114](), [python/ctranslate2/specs/transformer_spec.py:117-213](), [python/ctranslate2/specs/attention_spec.py:17-108]()

### Positional Encodings and Attention Variants

The specifications support multiple modern Transformer variants:
*   **Relative Positions**: Supported via `relative_position_keys` and `relative_position_values` in `MultiHeadAttentionSpec` [python/ctranslate2/specs/attention_spec.py:56-59]().
*   **Rotary Embeddings (RoPE)**: Configured via `rotary_dim`, `rotary_base`, and `rotary_scaling_type` [python/ctranslate2/specs/attention_spec.py:78-95]().
*   **ALiBi**: Supported in `TransformerDecoderSpec` via the `alibi` flag [python/ctranslate2/specs/transformer_spec.py:134-136]().
*   **Multi-Query/Grouped-Query Attention**: Controlled by `num_heads_kv` in attention specs [python/ctranslate2/specs/attention_spec.py:96-97]().

Sources: [python/ctranslate2/specs/attention_spec.py:56-108](), [python/ctranslate2/specs/transformer_spec.py:134-150]()

## Serialization Format

### Binary Format (`model.bin`)

The `save()` method serializes the model to a custom binary format [python/ctranslate2/specs/model_spec.py:326-339]().

| Field | Size | Description |
| :--- | :--- | :--- |
| `magic_version` | 4 bytes | `CURRENT_BINARY_VERSION` (currently 6) |
| `model_name` | variable | String identifying the spec type |
| `model_revision` | 4 bytes | Version of the specification |
| `num_variables` | 4 bytes | Total number of unique tensors |
| `variables` | variable | Sequence of variable metadata and raw data |
| `num_aliases` | 4 bytes | Total number of aliased variables |
| `aliases` | variable | Sequence of alias name to target name mappings |

Sources: [python/ctranslate2/specs/model_spec.py:25](), [python/ctranslate2/specs/model_spec.py:341-414]()

### Configuration (`config.json`)

Model hyperparameters and special token IDs are stored in a JSON file.

```python
# Example of configuration attributes in TransformerSpec
self.config.add_source_bos = False
self.config.add_source_eos = True
self.config.layer_norm_epsilon = 1e-6
```

Sources: [python/ctranslate2/specs/model_spec.py:426-462](), [python/ctranslate2/converters/opennmt_tf.py:193-195]()

## Conversion Utilities

Converters use helper functions to map complex weights into the `ModelSpec` structure.

*   **`fuse_linear`**: Concatenates multiple linear layers (e.g., Q, K, V) into a single projection for optimized execution [python/ctranslate2/converters/utils.py:4-36]().
*   **`permute_for_sliced_rotary`**: Rearranges weights to match the internal RoPE implementation requirements [python/ctranslate2/converters/utils.py:57-75]().
*   **`smooth_activation`**: Applies SmoothQuant-style scaling to weights and layer norms to reduce quantization error [python/ctranslate2/converters/utils.py:78-105]().

Sources: [python/ctranslate2/converters/utils.py:1-128]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [include/ctranslate2/ops/ops.h](include/ctranslate2/ops/ops.h)
- [include/ctranslate2/utils.h](include/ctranslate2/utils.h)
- [python/tools/prepare_build_environment_linux.sh](python/tools/prepare_build_environment_linux.sh)
- [python/tools/prepare_build_environment_macos.sh](python/tools/prepare_build_environment_macos.sh)
- [python/tools/prepare_build_environment_windows.sh](python/tools/prepare_build_environment_windows.sh)
- [src/utils.cc](src/utils.cc)

</details>



CTranslate2 uses a CMake-based build system to compile the C++ inference engine and Python bindings across multiple platforms and hardware backends. The project provides three primary distribution channels: Python wheels on PyPI, Docker images on GitHub Container Registry, and source builds for custom configurations. This page provides an overview of the build and deployment architecture.

## Build System Architecture

CTranslate2's build system is centered around CMake with platform-specific dependency preparation scripts and Python wheel packaging via `cibuildwheel`.

**Build System Components and File Mapping**

```mermaid
graph TB
    subgraph "Build Configuration"
        CMAKE["CMakeLists.txt<br/>Lines 1-778"] --> OPTIONS["Build Options<br/>WITH_CUDA, WITH_MKL<br/>Lines 10-25"]
        CMAKE --> SOURCES["C++ Sources<br/>Lines 113-227"]
        CMAKE --> CUDA_SRC["CUDA Sources<br/>Lines 230-257"]
    end
    
    subgraph "Platform Prep Scripts"
        LINUX["prepare_build_environment_linux.sh"] --> LINUX_DEPS["CUDA 12.8<br/>Intel oneAPI MKL<br/>oneDNN 3.1.1<br/>OpenMPI 4.1.6"]
        MACOS["prepare_build_environment_macos.sh"] --> MACOS_DEPS["libomp<br/>Intel MKL<br/>oneDNN 3.1.1"]
        WINDOWS["prepare_build_environment_windows.sh"] --> WINDOWS_DEPS["CUDA 12.8<br/>cuDNN 9.10<br/>Intel oneAPI<br/>oneDNN 3.1.1"]
    end
    
    subgraph "Packaging"
        WHEEL["Python Wheel Build<br/>python/setup.py"] --> CIBUILD["cibuildwheel<br/>ci.yml lines 212-223"]
        DOCKER["Docker Multi-stage Build<br/>docker/Dockerfile"] --> DOCKERIMG["Container Images"]
    end
    
    OPTIONS --> LINUX
    OPTIONS --> MACOS
    OPTIONS --> WINDOWS
    
    LINUX_DEPS --> WHEEL
    MACOS_DEPS --> WHEEL
    WINDOWS_DEPS --> WHEEL
    
    SOURCES --> WHEEL
    CUDA_SRC --> WHEEL
```

Sources: [CMakeLists.txt:1-778](), [python/tools/prepare_build_environment_linux.sh:1-77](), [python/tools/prepare_build_environment_macos.sh:1-78](), [python/tools/prepare_build_environment_windows.sh:1-64](), [.github/workflows/ci.yml:212-223]()

## Distribution Channels

CTranslate2 artifacts are distributed through three main channels, each serving different deployment scenarios:

**Distribution Flow**

```mermaid
graph LR
    subgraph "Source Code"
        REPO["GitHub Repository<br/>OpenNMT/CTranslate2"]
    end
    
    subgraph "Build Process"
        CI["GitHub Actions CI<br/>ci.yml workflow"] --> CPPTEST["C++ Tests<br/>x86_64 & ARM64"]
        CI --> WHEELBUILD["Python Wheel Build<br/>cibuildwheel"]
        CI --> DOCKERBUILD["Docker Image Build<br/>docker/Dockerfile"]
    end
    
    subgraph "Distribution"
        WHEELBUILD --> PYPI["PyPI<br/>pip install ctranslate2"]
        DOCKERBUILD --> GHCR["GitHub Container Registry"]
        REPO --> SOURCEBUILD["Source Build<br/>cmake && make install"]
    end
    
    subgraph "End Users"
        PYPI --> PYTHONAPP["Python Applications"]
        GHCR --> CONTAINER["Containerized Deployments"]
        SOURCEBUILD --> CUSTOM["Custom Integrations<br/>C++ Applications"]
    end
```

Sources: [.github/workflows/ci.yml:1-183](), [README.md:41-59](), [docker/Dockerfile:1-106]()

| Channel | Artifacts | Platforms | Use Case |
|---------|-----------|-----------|----------|
| **PyPI** | Pre-compiled Python wheels | Linux (x86_64, aarch64), Windows (x86_64), macOS (x86_64, arm64) | Python applications, data science workflows |
| **GHCR** | Docker images with CUDA support | Linux x86_64 | Production services, containerized inference, GPU workloads |
| **Source** | Built from repository | Any supported platform | Custom hardware, specific optimization flags, C++ integration |

Sources: [.github/workflows/ci.yml:183-196](), [README.md:41-47]()

## Platform and Hardware Support Matrix

CTranslate2 builds are configured for multiple platforms and hardware backends through CMake options and CI matrix configurations.

**Platform and Backend Support**

| Platform | Architecture | CPU Backends | GPU Support | Build Configuration |
|----------|-------------|--------------|-------------|---------------------|
| **Linux** | x86_64 | MKL (default), oneDNN | CUDA 12.8, cuDNN, NCCL | [CMakeLists.txt:10-18](), [python/tools/prepare_build_environment_linux.sh:23-37]() |
| **Linux** | aarch64 | OpenBLAS, Ruy | No | [python/tools/prepare_build_environment_linux.sh:8-19]() |
| **macOS** | x86_64 | MKL, oneDNN | No | [python/tools/prepare_build_environment_macos.sh:30-60]() |
| **macOS** | arm64 | Accelerate, Ruy | No | [python/tools/prepare_build_environment_macos.sh:26-29]() |
| **Windows** | x86_64 | MKL, oneDNN | CUDA 12.8, cuDNN 9.10 | [python/tools/prepare_build_environment_windows.sh:6-31]() |

**ISA Dispatch and Optimization Flags**

On x86_64 platforms, CTranslate2 compiles kernels for multiple instruction set architectures (ISA) when `ENABLE_CPU_DISPATCH=ON`:

```mermaid
graph LR
    subgraph "CPU ISA Compilation"
        DISPATCH["ENABLE_CPU_DISPATCH<br/>CMakeLists.txt:19"] --> AVX["AVX Kernels"]
        DISPATCH --> AVX2["AVX2 Kernels"]
        DISPATCH --> AVX512["AVX512 Kernels"]
    end
    
    subgraph "Runtime Selection"
        RUNTIME["src/utils.cc<br/>log_system_config"] --> SELECT["Dispatch to best ISA<br/>cpu/cpu_isa.cc"]
    end
    
    AVX --> RUNTIME
    AVX2 --> RUNTIME
    AVX512 --> RUNTIME
```

Sources: [CMakeLists.txt:19](), [src/utils.cc:28-46](), [src/cpu/cpu_isa.cc:1-20]()

**GPU Build Configuration**

For CUDA-enabled builds, additional options control GPU feature support:

| CMake Option | Purpose | Requirement |
|--------------|---------|-------------|
| `WITH_CUDA=ON` | Enable CUDA backend | CUDA 11.0+ toolkit |
| `WITH_CUDNN=ON` | Enable cuDNN optimized convolutions | cuDNN libraries |
| `WITH_TENSOR_PARALLEL=ON` | Enable multi-GPU tensor parallelism | NCCL, OpenMPI |
| `WITH_FLASH_ATTN=ON` | Enable Flash Attention 2 kernels | CUDA compute capability 8.0+ |
| `CUDA_DYNAMIC_LOADING=ON` | Load CUDA libraries at runtime | Reduces wheel size |

Sources: [CMakeLists.txt:15-25](), [python/tools/prepare_build_environment_linux.sh:69-70]()

## CI/CD Pipeline Overview

The CI/CD pipeline orchestrates building, testing, and deploying CTranslate2 artifacts across multiple platforms and architectures.

**GitHub Actions Workflow Structure**

```mermaid
graph TB
    subgraph "C++ Testing"
        PUSH["Push/PR"] --> CPPX86["build-and-test-cpp-x86_64<br/>MKL & DNNL backends"]
        PUSH --> CPPARM["build-and-test-cpp-arm64<br/>OpenBLAS & Ruy"]
        PUSH --> ASAN["build-and-test-cpp-x86_64-address_sanitizer"]
    end
    
    subgraph "Python Wheels"
        PUSH --> WHEELBUILD["build-python-wheels<br/>cibuildwheel"]
    end
    
    subgraph "Release Deployment"
        WHEELBUILD --> TAG{"Tag v*?"}
        TAG -->|Yes| PYPIPUSH["Publish to PyPI"]
    end
```

Sources: [.github/workflows/ci.yml:1-223]()

## Build Pipeline Flow

The build pipeline transforms source code into deployable artifacts through environment preparation, compilation, testing, and packaging stages.

**Python Wheel Build Pipeline**

```mermaid
sequenceDiagram
    participant CI as "GitHub Actions"
    participant PREP as "prepare_build_environment_*.sh"
    participant CMAKE as "CMakeLists.txt"
    participant CIBW as "cibuildwheel"
    
    CI->>PREP: Execute script
    Note over PREP: Install CUDA, MKL, oneDNN
    PREP->>CMAKE: Configure with options
    CMAKE->>CIBW: Build Python bindings
    CIBW->>CI: Upload .whl artifact
```

Sources: [.github/workflows/ci.yml:212-223](), [python/tools/prepare_build_environment_linux.sh:64-74]()

**Docker Image Build Pipeline**

The Docker build uses a multi-stage approach to create minimal runtime images:

```mermaid
graph TB
    subgraph "Stage 1: Builder"
        BASE1["cuda:12.8.1-cudnn-devel"] --> DEPS["Install MKL, oneDNN, OpenMPI"]
        DEPS --> BUILD["Build CTranslate2 & Wheel"]
    end
    
    subgraph "Stage 2: Runtime"
        BASE2["cuda:12.8.1-base"] --> RUNTIME["Install libcublas, libnccl, etc."]
        BUILD --> COPY["Copy binary & wheel"]
        COPY --> FINAL["Final image"]
    end
```

Sources: [docker/Dockerfile:1-106]()

## Deployment Examples

### Python Deployment

Basic deployment in a Python application:

```python
import ctranslate2

# Initialize translator
translator = ctranslate2.Translator(
    "path/to/model",
    device="cuda",
    compute_type="int8"
)

# Translate tokens
results = translator.translate_batch(tokens)
```

Sources: [README.md:51-57]()

### Docker Deployment

Using the Docker image:

```bash
docker run --gpus all --rm -v /path/to/model:/model \
    ctranslate2:latest \
    --model /model --device cuda
```

Sources: [docker/Dockerfile:105-105]()

## Detailed Sub-pages

For in-depth instructions, refer to the following child pages:

* **[Building from Source](#8.1)**: Detailed CMake options, dependency installation for all platforms, and manual wheel building.
* **[Docker Deployment](#8.2)**: Comprehensive guide on multi-stage Docker builds, ROCm support, and runtime optimization in containers.
* **[CI/CD Pipeline](#8.3)**: Technical documentation of the GitHub Actions workflows, `cibuildwheel` configuration, and automated testing strategies.

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cli/CMakeLists.txt](cli/CMakeLists.txt)
- [cli/translator.cc](cli/translator.cc)
- [docker/Dockerfile](docker/Dockerfile)
- [include/ctranslate2/ops/ops.h](include/ctranslate2/ops/ops.h)
- [include/ctranslate2/utils.h](include/ctranslate2/utils.h)
- [python/tools/prepare_build_environment_linux.sh](python/tools/prepare_build_environment_linux.sh)
- [python/tools/prepare_build_environment_macos.sh](python/tools/prepare_build_environment_macos.sh)
- [python/tools/prepare_build_environment_windows.sh](python/tools/prepare_build_environment_windows.sh)
- [src/utils.cc](src/utils.cc)

</details>



This page provides detailed instructions for building CTranslate2 from source. Building from source allows customization of supported backends, optimization for specific hardware, and access to the latest development features. Pre-built packages are available via pip and Docker - see the main README for those installation methods. [README.md:43-47]()

Building from source involves two main components: the C++ library (`libctranslate2`) and the Python bindings (`ctranslate2` Python package).

## Build Process Overview

The build process typically follows a standard CMake workflow, followed by a Python wheel build if the Python interface is required.

### Build Data Flow

```mermaid
graph TD
    subgraph "Source Space"
        SRC["C++ Source Files<br/>(src/*.cc, src/*.cu)"]
        CM["CMakeLists.txt"]
        PY["python/setup.py"]
    end

    subgraph "Build Space (CMake)"
        CONFIG["cmake -DOPTIONS..."]
        MAKE["make -j$(nproc)"]
        INSTALL_CPP["make install"]
    end

    subgraph "Python Packaging"
        WHEEL["python setup.py bdist_wheel"]
    end

    subgraph "Output Artifacts"
        LIB["libctranslate2.so/dll"]
        BIN["ct2-translator"]
        WH_FILE["ctranslate2-*.whl"]
    end

    SRC --> CONFIG
    CM --> CONFIG
    CONFIG --> MAKE
    MAKE --> INSTALL_CPP
    INSTALL_CPP --> LIB
    INSTALL_CPP --> BIN
    LIB --> WHEEL
    PY --> WHEEL
    WHEEL --> WH_FILE
```

Sources: [CMakeLists.txt:1-25](), [python/tools/prepare_build_environment_linux.sh:64-72](), [docker/Dockerfile:65-78]()

## Prerequisites

### Required Tools

- **C++17 Compiler**: GCC 7+, Clang 5+, MSVC 2019+ [CMakeLists.txt:64-64]()
- **CMake**: Version 3.7 or greater [CMakeLists.txt:1-1]()
- **Git**: For cloning the repository with submodules

### System Requirements by Platform

| Platform | Architectures | Default Backend | Notes |
| --- | --- | --- | --- |
| Linux | x86-64, AArch64 | Intel MKL | Primary platform for CUDA [python/tools/prepare_build_environment_linux.sh:21-42]() |
| macOS | x86-64, ARM64 | Accelerate | Use Ruy for ARM64 performance [python/tools/prepare_build_environment_macos.sh:26-28]() |
| Windows | x86-64 | Intel MKL | Requires Visual Studio 2019+ [CMakeLists.txt:87-102]() |

Sources: [README.md:30-31](), [CMakeLists.txt:64-105]()

## Cloning the Repository

Clone the repository with all submodules (required for dependencies like `spdlog` and `cxxopts`): [cli/CMakeLists.txt:1-5]()

```bash
git clone --recursive https://github.com/OpenNMT/CTranslate2.git
cd CTranslate2
```

## Installing Dependencies

### Backend Search Paths
The CMake configuration searches for Intel MKL in the following order:
1. `$INTELROOT` environment variable [CMakeLists.txt:36-37]()
2. `$ONEAPI_ROOT/..` [CMakeLists.txt:38-39]()
3. `$MKLROOT` paths (platform dependent) [CMakeLists.txt:40-46]()
4. `/opt/intel` (default on Linux) [CMakeLists.txt:53-53]()

### Linux Dependencies
For a full-featured build on Ubuntu 22.04:
- **Intel MKL**: `intel-oneapi-mkl-devel` [python/tools/prepare_build_environment_linux.sh:42-42]()
- **oneDNN**: Compiled from source as a static library [python/tools/prepare_build_environment_linux.sh:44-51]()
- **CUDA/cuDNN**: NVIDIA repository packages (e.g., `cuda-nvcc-12-8`, `libcudnn9-devel`) [python/tools/prepare_build_environment_linux.sh:23-37]()
- **MPI/NCCL**: Required for `WITH_TENSOR_PARALLEL` [python/tools/prepare_build_environment_linux.sh:35-59]()

### Windows Dependencies
- **CUDA Toolkit**: Version 12.8 recommended [python/tools/prepare_build_environment_windows.sh:6-10]()
- **cuDNN**: Version 9.10+ [python/tools/prepare_build_environment_windows.sh:12-31]()
- **oneAPI MKL**: Component `intel.oneapi.win.mkl.devel` [python/tools/prepare_build_environment_windows.sh:33-39]()

## CMake Build Options

Options are set using `-DOPTION_NAME=VALUE` during the configuration step.

### Backend Selection Options

| Option | Default | Description |
| --- | --- | --- |
| `WITH_MKL` | ON | Compile with Intel MKL backend [CMakeLists.txt:10-10]() |
| `WITH_DNNL` | OFF | Compile with oneDNN (formerly MKLDNN) backend [CMakeLists.txt:11-11]() |
| `WITH_ACCELERATE` | OFF | Compile with Apple Accelerate backend [CMakeLists.txt:12-12]() |
| `WITH_OPENBLAS` | OFF | Compile with OpenBLAS backend [CMakeLists.txt:13-13]() |
| `WITH_RUY` | OFF | Compile with Google Ruy backend [CMakeLists.txt:14-14]() |
| `WITH_CUDA` | OFF | Compile with NVIDIA CUDA backend [CMakeLists.txt:15-15]() |
| `WITH_HIP` | OFF | Compile with AMD ROCm/HIP backend [CMakeLists.txt:17-17]() |

### Feature and Optimization Options

| Option | Default | Description |
| --- | --- | --- |
| `ENABLE_CPU_DISPATCH` | ON | Runtime dispatch for multiple ISAs (AVX, AVX2, etc.) [CMakeLists.txt:19-19]() |
| `CUDA_DYNAMIC_LOADING` | OFF | Load CUDA libs at runtime via `dlopen` [CMakeLists.txt:18-18]() |
| `WITH_TENSOR_PARALLEL` | OFF | Enable NCCL and MPI for distributed inference [CMakeLists.txt:24-24]() |
| `WITH_FLASH_ATTN` | OFF | Compile with Flash Attention 2 support [CMakeLists.txt:25-25]() |
| `BUILD_CLI` | ON | Compile the `ct2-translator` client [CMakeLists.txt:21-21]() |
| `BUILD_TESTS` | OFF | Compile the test suite [CMakeLists.txt:22-22]() |
| `ENABLE_PROFILING` | OFF | Compile with `CT2_ENABLE_PROFILING` [CMakeLists.txt:20-34]() |

## Building the C++ Library

### Linux/macOS Build Example
```bash
mkdir build && cd build
cmake -DCMAKE_BUILD_TYPE=Release \
      -DWITH_MKL=ON \
      -DWITH_CUDA=ON \
      -DWITH_DNNL=ON \
      -DOPENMP_RUNTIME=COMP \
      ..
make -j$(nproc) install
```
Sources: [python/tools/prepare_build_environment_linux.sh:64-72](), [docker/Dockerfile:65-71]()

### Windows Build Example
Using `cmake --build` is recommended for multi-processor builds:
```bash
mkdir build && cd build
cmake -G "Visual Studio 17 2022" -A x64 \
      -DWITH_MKL=ON \
      -DWITH_CUDA=ON \
      -DCUDA_DYNAMIC_LOADING=ON \
      ..
cmake --build . --config Release --target install --parallel 8
```
Sources: [python/tools/prepare_build_environment_windows.sh:53-56]()

## Building Python Wheels

The Python package links against the compiled C++ library.

1. **Set CTranslate2 Root**: Ensure the C++ library is installed and accessible.
2. **Copy Dependencies**: For Windows/macOS, shared libraries (`.dll`/`.dylib`) often need to be copied into the `python/ctranslate2/` directory before building. [python/tools/prepare_build_environment_windows.sh:60-64]()
3. **Run Build**:
```bash
cd python
pip install -r install_requirements.txt
python setup.py bdist_wheel
```
Sources: [docker/Dockerfile:76-78](), [python/tools/prepare_build_environment_windows.sh:60-64]()

## System Architecture Mapping

The following diagram maps high-level build components to their corresponding entities in the source tree.

```mermaid
graph LR
    subgraph "Logic & Dispatch"
        CLI["CLI Tool<br/>(cli/translator.cc)"]
        DISPATCH["CPU Dispatcher<br/>(src/cpu/cpu_isa.cc)"]
        UTILS["System Utils<br/>(src/utils.cc)"]
    end

    subgraph "Build System"
        CMAKEMAIN["CMakeLists.txt"]
        CLICMAKE["cli/CMakeLists.txt"]
        VERSION["python/ctranslate2/version.py"]
    end

    subgraph "External Backends"
        MKL["Intel MKL"]
        DNNL["oneDNN"]
        CUDA["NVIDIA CUDA"]
    end

    CMAKEMAIN -- "Parses Version" --> VERSION
    CMAKEMAIN -- "Configures" --> DISPATCH
    CMAKEMAIN -- "Links" --> MKL
    CMAKEMAIN -- "Links" --> DNNL
    CMAKEMAIN -- "Links" --> CUDA
    CMAKEMAIN -- "Includes" --> CLICMAKE
    CLICMAKE -- "Builds" --> CLI
    UTILS -- "Logs Config" --> DISPATCH
```

Sources: [CMakeLists.txt:10-25](), [CMakeLists.txt:72-82](), [cli/CMakeLists.txt:7-17](), [src/utils.cc:28-46](), [src/cpu/cpu_isa.cc:1-20]()

## Verifying the Build

### Logging System Configuration
After building, you can verify which backends and instruction sets are active by calling `ctranslate2::log_system_config()`. This function logs the detected CPU vendor, supported ISAs (SSE4.1, AVX, AVX2, AVX512, NEON), and the active GEMM backends for different compute types. [src/utils.cc:28-71]()

### Running Tests
If `BUILD_TESTS=ON` was specified:
```bash
./tests/ctranslate2_test tests/data
```
Sources: [.github/workflows/ci.yml:63-73]()

### Profiling
If built with `ENABLE_PROFILING=ON`, the library defines `CT2_ENABLE_PROFILING`, enabling the internal profiler accessible via the `Profiler` class and CLI flags. [CMakeLists.txt:31-34](), [cli/translator.cc:10-25]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile_rocm](docker/Dockerfile_rocm)
- [docker/build_all.sh](docker/build_all.sh)
- [python/tools/prepare_build_environment_linux.sh](python/tools/prepare_build_environment_linux.sh)
- [python/tools/prepare_build_environment_linux_rocm.sh](python/tools/prepare_build_environment_linux_rocm.sh)
- [python/tools/prepare_build_environment_macos.sh](python/tools/prepare_build_environment_macos.sh)
- [python/tools/prepare_build_environment_windows.sh](python/tools/prepare_build_environment_windows.sh)

</details>



## Purpose and Scope

This document describes the Docker containerization strategy for CTranslate2, including multi-stage build architecture, dependency management, runtime configuration, and support for multiple GPU backends (CUDA and ROCm). It covers the structure of official Docker images, build processes, and deployment workflows.

For information about building CTranslate2 from source without Docker, see [Building from Source](#8.1). For details on the CI/CD pipeline that builds and publishes these images, see [CI/CD Pipeline](#8.3).

---

## Multi-Stage Build Architecture

CTranslate2 uses a two-stage Docker build to separate build-time dependencies (compilers, development headers, static libraries) from runtime requirements, minimizing the final image size while maintaining full GPU acceleration capabilities.

**Diagram: Docker Multi-Stage Build Flow (CUDA)**

```mermaid
graph TB
    subgraph "Builder Stage"
        BuilderBase["nvidia/cuda:12.8.1-cudnn-devel-ubuntu22.04<br/>Full development environment"]
        BuildDeps["Build Dependencies<br/>python3-dev, wget, cmake"]
        OneAPI["Intel OneAPI MKL 2025.3<br/>BLAS/LAPACK libraries"]
        OneDNN["oneDNN 3.1.1<br/>Static library build"]
        OpenMPI["OpenMPI 4.1.6<br/>For tensor parallelism"]
        SourceCode["CTranslate2 Source<br/>C++ code + Python bindings"]
        CMakeBuild["CMake Build<br/>-DWITH_CUDA=ON<br/>-DWITH_CUDNN=ON<br/>-DWITH_MKL=ON<br/>-DWITH_DNNL=ON<br/>-DWITH_TENSOR_PARALLEL=ON"]
        Artifacts["Build Artifacts<br/>/opt/ctranslate2/lib/*.so<br/>/opt/ctranslate2/bin/ct2-translator<br/>Python wheel"]
    end
    
    subgraph "Runtime Stage"
        RuntimeBase["nvidia/cuda:12.8.1-base-ubuntu22.04<br/>Minimal CUDA runtime"]
        RuntimeDeps["Runtime Dependencies<br/>libcublas, libcudnn9, libnccl2<br/>libopenmpi3, libgomp1"]
        InstalledCT2["Installed CTranslate2<br/>Libraries + CLI + Python package"]
        Entrypoint["ENTRYPOINT<br/>/opt/ctranslate2/bin/ct2-translator"]
    end
    
    BuilderBase --> BuildDeps
    BuildDeps --> OneAPI
    BuildDeps --> OneDNN
    BuildDeps --> OpenMPI
    OneAPI --> CMakeBuild
    OneDNN --> CMakeBuild
    OpenMPI --> CMakeBuild
    SourceCode --> CMakeBuild
    CMakeBuild --> Artifacts
    
    Artifacts -.->|COPY --from=builder| InstalledCT2
    RuntimeBase --> RuntimeDeps
    RuntimeDeps --> InstalledCT2
    InstalledCT2 --> Entrypoint
```

**Sources:** [docker/Dockerfile:1-106]()

---

## Build Stage Configuration

### Base Image and System Dependencies

The builder stage uses NVIDIA's CUDA development image or AMD's ROCm development image depending on the target backend.

| Component | Version | Purpose |
|-----------|---------|---------|
| CUDA Base | `nvidia/cuda:12.8.1-cudnn-devel-ubuntu22.04` | CUDA 12.8.1 development env [docker/Dockerfile:1]() |
| ROCm Base | `rocm/dev-ubuntu-22.04:${ROCM_VERSION}` | ROCm development env [docker/Dockerfile_rocm:2]() |
| CMake | 3.22.* | Build system [docker/Dockerfile:26]() |

### Mathematical Libraries

The build stage installs Intel OneAPI MKL for optimized CPU operations and builds oneDNN from source.

```mermaid
graph LR
    subgraph "Math Library Installation"
        MKLRepo["Intel APT Repository<br/>apt.repos.intel.com"]
        MKLPackage["intel-oneapi-mkl-devel-2025.3<br/>Full BLAS/LAPACK suite"]
        
        OneDNNSource["oneDNN GitHub Release<br/>v3.1.1 (CUDA) / v3.10.2 (ROCm)"]
        OneDNNBuild["CMake Static Build<br/>-DONEDNN_LIBRARY_TYPE=STATIC<br/>-DONEDNN_ENABLE_WORKLOAD=INFERENCE"]
        OneDNNInstall["Static library<br/>/usr/local/lib/libdnnl.a"]
    end
    
    MKLRepo --> MKLPackage
    OneDNNSource --> OneDNNBuild
    OneDNNBuild --> OneDNNInstall
```

**Sources:** [docker/Dockerfile:14-36](), [docker/Dockerfile_rocm:23-45]()

### Distributed Computing Support

OpenMPI is built from source (version 4.1.6) to enable tensor parallelism across multiple GPUs using MPI communication.

**Sources:** [docker/Dockerfile:38-46](), [docker/Dockerfile_rocm:47-55]()

### CTranslate2 Compilation

The compilation targets different backends via CMake flags:

| Backend | Key CMake Flags |
|---------|-----------------|
| **CUDA** | `-DWITH_CUDA=ON -DWITH_CUDNN=ON -DCUDA_ARCH_LIST="Common"` [docker/Dockerfile:68-70]() |
| **ROCm** | `-DWITH_HIP=ON -DCMAKE_HIP_ARCHITECTURES="gfx1030;..."` [docker/Dockerfile_rocm:76-81]() |

### Python Wheel Generation

After compiling the C++ library, the builder stage creates a Python wheel package that embeds the compiled library:
1. Installs Python build dependencies from `python/install_requirements.txt` [docker/Dockerfile:77]()
2. Runs `python3 setup.py bdist_wheel` [docker/Dockerfile:78]()

---

## ROCm Support

CTranslate2 provides dedicated Docker support for AMD ROCm via `docker/Dockerfile_rocm`.

**Diagram: ROCm Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        ROCmSupport["ROCm Backend Support"]
        HIPCompiler["HIP Compiler"]
        ROCmRuntime["ROCm Runtime"]
    end

    subgraph "Code Entity Space"
        DF_ROCM["docker/Dockerfile_rocm"]
        BUILD_ROCM["docker/build_all.sh"]
        HIP_FLAG["-DWITH_HIP=ON"]
        AMD_CLANG["amdclang++"]
    end

    ROCmSupport --- DF_ROCM
    HIPCompiler --- AMD_CLANG
    ROCmRuntime --- HIP_FLAG
    BUILD_ROCM ---|GPU=rocm| DF_ROCM
```

**Sources:** [docker/Dockerfile_rocm:76-81](), [docker/build_all.sh:47-51]()

---

## Runtime Stage Configuration

### Minimal Base Image

The runtime stage uses minimal base images (e.g., `nvidia/cuda:12.8.1-base-ubuntu22.04`) to reduce image size.

**Required Runtime Dependencies:**
- **CUDA:** `libcublas-12-8`, `libcudnn9-cuda-12`, `libnccl2` [docker/Dockerfile:86-88]()
- **ROCm:** `rocm-hip-libraries` [docker/Dockerfile_rocm:95]()
- **Shared:** `libopenmpi3`, `libgomp1`, `python3-pip` [docker/Dockerfile:89-92]()

### Artifact Installation

The runtime stage copies compiled artifacts from the builder stage:
1. Copies `/opt/ctranslate2` containing `lib/libctranslate2.so` and `bin/ct2-translator`.
2. Installs the generated Python wheel with `pip`.
3. Sets `LD_LIBRARY_PATH` to include `$CTRANSLATE2_ROOT/lib`.

**Sources:** [docker/Dockerfile:98-103](), [docker/Dockerfile_rocm:103-109]()

---

## Build Process and CI Integration

### Build Script (`build_all.sh`)

The `docker/build_all.sh` script automates the creation of images for different backends and versions.

```bash
# Build CUDA image (default)
./docker/build_all.sh 3.24.0 0 cuda

# Build ROCm image
GPU=rocm ./docker/build_all.sh 3.24.0 0 rocm
```

**Sources:** [docker/build_all.sh:21-51]()

### CI/CD Disk Space Management

GitHub Actions runners have limited disk space. The CI workflow includes aggressive cleanup before building Docker images, removing directories like `/opt/hostedtoolcache` and `/usr/share/dotnet`.

**Sources:** [.github/workflows/ci.yml:333-354]()

### Environment Consistency

The Docker build process leverages logic similar to the Python build environment scripts:
- `python/tools/prepare_build_environment_linux.sh` [python/tools/prepare_build_environment_linux.sh:1-77]()
- `python/tools/prepare_build_environment_linux_rocm.sh` [python/tools/prepare_build_environment_linux_rocm.sh:1-80]()

These scripts ensure that the versions of MKL, oneDNN, and OpenMPI used in Docker match those used for standalone Python wheels.

**Sources:** [python/tools/prepare_build_environment_linux.sh:39-62](), [python/tools/prepare_build_environment_linux_rocm.sh:47-69]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [python/tools/prepare_build_environment_linux.sh](python/tools/prepare_build_environment_linux.sh)
- [python/tools/prepare_build_environment_macos.sh](python/tools/prepare_build_environment_macos.sh)
- [python/tools/prepare_build_environment_windows.sh](python/tools/prepare_build_environment_windows.sh)
- [python/tools/prepare_test_environment.sh](python/tools/prepare_test_environment.sh)
- [tests/test.cc](tests/test.cc)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline for CTranslate2. The pipeline automates building, testing, and deploying the library across multiple platforms (Linux, Windows, macOS) and architectures (x86_64, AArch64). It ensures code quality through automated testing and sanitizers while providing consistent release processes for both C++ and Python components.

## Pipeline Overview

The CTranslate2 CI/CD pipeline is implemented using GitHub Actions. It handles the lifecycle from code submission to distribution on PyPI and DockerHub.

Title: CI/CD Workflow Architecture
```mermaid
flowchart TD
    subgraph "Trigger Events"
        push_any["Push to **"]
        push_tag["Push tag (v*)"]
        pull_request["PR to master"]
    end

    subgraph "Build & Test Suite"
        cpp_x86["Build/Test C++ x86_64 (MKL/DNNL)"]
        cpp_asan["Build/Test C++ ASan"]
        cpp_arm["Build/Test C++ ARM64 (OpenBLAS/Ruy)"]
        py_wheels["Build Python Wheels (cibuildwheel)"]
        test_wheels["Test Python Wheels"]
    end

    subgraph "Deployment"
        pypi["Publish to PyPI"]
        docker["Build & Push Docker Images"]
    end

    push_any --> cpp_x86
    push_any --> cpp_asan
    push_any --> cpp_arm
    push_any --> py_wheels
    
    pull_request --> cpp_x86
    pull_request --> cpp_asan
    pull_request --> cpp_arm
    py_wheels --> test_wheels

    test_wheels --> |"on v* tag"| pypi
    cpp_x86 --> |"on v* tag"| docker
```
Sources: [.github/workflows/ci.yml:1-13]()

## Workflow Triggers

The CI pipeline is configured to run on every push to any branch and on pull requests targeting `master`. Official release processes (PyPI and Docker pushes) are restricted to tags matching the `v*` pattern.

| Event Type | Filter | Description |
|------------|--------|-------------|
| `push` | `branches: ["**"]` | Validates every commit across the repository. |
| `push` | `tags: ["v*"]` | Triggers the full release and deployment pipeline. |
| `pull_request` | `branches: ["master"]` | Ensures PRs meet quality standards before merging. |

Sources: [.github/workflows/ci.yml:3-11]()

## C++ Build and Test Matrix

The pipeline validates the core C++ library across various hardware backends and operating systems.

### x86_64 Testing (Intel Backends)
The `build-and-test-cpp-x86_64` job tests two primary Intel-optimized backends on Ubuntu 22.04:
*   **MKL**: Configured with `-DCT2_USE_MKL=1` and `intel-oneapi-mkl-devel`.
*   **DNNL**: Configured with `-DWITH_DNNL=ON`, `-DWITH_MKL=OFF`, and `-DOPENMP_RUNTIME=COMP`.

### ARM64 Testing
The `build-and-test-cpp-arm64` job targets mobile and server-side ARM architectures:
*   **Ubuntu ARM**: Builds `OpenBLAS` from source (v0.3.13) and tests with `WITH_OPENBLAS=ON` and `WITH_RUY=ON`.
*   **macOS ARM**: Uses Apple's `Accelerate` framework with `WITH_RUY=ON` and `OPENMP_RUNTIME=NONE`.

### Memory Safety (AddressSanitizer)
The `build-and-test-cpp-address_sanitizer` job uses `Clang` and `-DENABLE_ADDRESS_SANITIZER=ON` to detect memory leaks and buffer overflows. It runs with `ASAN_OPTIONS=detect_leaks=1`.

Sources: [.github/workflows/ci.yml:14-124](), [.github/workflows/ci.yml:125-182]()

## Python Wheel Building with cibuildwheel

CTranslate2 uses `cibuildwheel` to produce highly optimized Python wheels for multiple platforms.

Title: Python Build Environment Data Flow
```mermaid
flowchart LR
    subgraph "CI Host"
        CIBW["cibuildwheel"]
    end

    subgraph "Build Container / Environment"
        Prep["prepare_build_environment_*.sh"]
        CMake["CMake Build CT2"]
        Setup["setup.py bdist_wheel"]
    end

    CIBW --> Prep
    Prep -->|"Install CUDA/MKL/oneDNN"| CMake
    CMake -->|"Install CT2 to /install"| Setup
    Setup -->|"Output .whl"| Artifacts["GitHub Artifacts"]
```
Sources: [.github/workflows/ci.yml:211-224](), [python/tools/prepare_build_environment_linux.sh:64-72]()

### Environment Preparation Scripts
The build relies on specialized shell scripts to provision dependencies before the wheel is built:
*   **Linux**: `prepare_build_environment_linux.sh` installs CUDA 12.8, cuDNN 9, Intel MKL 2025.3, and builds `oneDNN` and `OpenMPI` from source. It configures CMake with `-DCUDA_DYNAMIC_LOADING=ON` to ensure binary compatibility across GPU drivers.
*   **Windows**: `prepare_build_environment_windows.sh` downloads CUDA and cuDNN installers, installs Intel oneAPI MKL, and builds `oneDNN`. It explicitly copies `ctranslate2.dll`, `libiomp5md.dll`, and `cudnn64_9.dll` into the package directory.
*   **macOS**: `prepare_build_environment_macos.sh` handles `libomp` via Homebrew and builds `oneDNN` for Intel Macs.

Sources: [python/tools/prepare_build_environment_linux.sh:23-61](), [python/tools/prepare_build_environment_windows.sh:6-64](), [python/tools/prepare_build_environment_macos.sh:5-60]()

## Testing and Deployment

### Python Testing
Once wheels are built, the `test-python-wheels` job validates them using `python/tools/prepare_test_environment.sh`. This script installs test requirements from `python/tests/requirements.txt` and downloads model data (Transliteration and OPUS-MT) for integration testing.

Sources: [python/tools/prepare_test_environment.sh:9-22](), [.github/workflows/ci.yml:1152-1184]()

### Docker Deployment
The `docker/Dockerfile` implements a multi-stage build:
1.  **Builder Stage**: Inherits from `nvidia/cuda:12.8.1-cudnn-devel-ubuntu22.04`. It installs MKL, oneDNN, and OpenMPI, then compiles CTranslate2 with `-DWITH_TENSOR_PARALLEL=ON`.
2.  **Final Stage**: Uses `nvidia/cuda:12.8.1-base-ubuntu22.04`. It copies the compiled binaries and installs the Python wheel generated in the builder stage. The entrypoint is set to `ct2-translator`.

Sources: [docker/Dockerfile:1-24](), [docker/Dockerfile:65-71](), [docker/Dockerfile:80-105]()

### PyPI Release
The `publish-on-pypi` job triggers only on version tags. It collects all generated wheels from the build jobs and uses `pypa/gh-action-pypi-publish` to upload them to PyPI.

Sources: [.github/workflows/ci.yml:1231-1250]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/decoding.md](docs/decoding.md)
- [docs/environment_variables.md](docs/environment_variables.md)
- [docs/performance.md](docs/performance.md)
- [include/ctranslate2/decoding.h](include/ctranslate2/decoding.h)
- [include/ctranslate2/translator.h](include/ctranslate2/translator.h)
- [src/cuda/allocator.cc](src/cuda/allocator.cc)
- [src/decoding.cc](src/decoding.cc)
- [src/translator.cc](src/translator.cc)
- [tests/translator_test.cc](tests/translator_test.cc)

</details>



This page documents advanced features in CTranslate2, focusing on four key areas: decoding strategies for controlling generation, batch processing for optimizing throughput, tensor parallelism for scaling to large models, and performance benchmarking for system tuning. These topics build on the core APIs described in [Core Components](#2) and the model representations in [Model Architecture](#3).

## Decoding Strategies

CTranslate2 implements multiple search strategies for sequence generation, controlled through the `DecodingOptions` struct [include/ctranslate2/decoding.h:139-166](). The primary strategies are beam search and greedy search, with additional sampling methods for randomized generation.

### Search Strategy Selection

The `SearchStrategy` interface [include/ctranslate2/decoding.h:32-52]() defines the contract for decoding algorithms. Strategy selection occurs in the `decode` function [src/decoding.cc:1066-1088]():

| Condition | Selected Strategy | Implementation |
|-----------|------------------|----------------|
| `beam_size == 1 && prefix_bias_beta == 0` | Greedy Search | `GreedySearch` [include/ctranslate2/decoding.h:107-136]() |
| `beam_size > 1 || prefix_bias_beta > 0` | Beam Search | `BeamSearch` [include/ctranslate2/decoding.h:54-86]() |

For details, see [Decoding Strategies](#9.1).

### Prefix Biasing and Constraints

Prefix biasing guides generation toward a target prefix via the `BiasedDecoder` [include/ctranslate2/decoding.h:88-104]() when `prefix_bias_beta > 0` [src/decoding.cc:476-482](). This allows for autocompletion and forced translation starts while still permitting the model to diverge if confidence is high [docs/decoding.md:82-115]().

Length constraints are enforced by disabling the end-of-sequence token in `apply_min_length` [src/decoding.cc:384-408]() and forcing termination in `is_last_step` [src/decoding.cc:377-382]().

Sources: [src/decoding.cc:377-408](), [include/ctranslate2/decoding.h:139-166](), [docs/decoding.md:82-115]()

## Batch Processing and Asynchronous Execution

CTranslate2's batch processing system balances throughput and latency through the `ReplicaPool` template and an asynchronous execution model.

### ReplicaPool Architecture

The `Translator` class inherits from `ReplicaPool<models::SequenceToSequenceReplica>` [include/ctranslate2/translator.h:26-28](), which manages a thread pool of model replicas. Each replica runs inference independently on assigned batches.

**Replica to Code Entity Mapping:**

```mermaid
graph TD
    "User API"["Translator::translate_batch_async"] --> "Helper"["ReplicaPoolHelper::post_examples"]
    "Helper" --> "Pool"["ReplicaPool<ReplicaT>::post"]
    "Pool" --> "Queue"["std::queue<Job>"]
    "Queue" --> "Worker"["Worker Thread"]
    "Worker" --> "Replica"["models::SequenceToSequenceReplica"]
    "Replica" --> "Run"["run_translation"]
```

### Synchronous vs Asynchronous APIs

Synchronous methods like `translate_batch` [src/translator.cc:62-73]() are blocking wrappers around `translate_batch_async` [src/translator.cc:15-28](). The asynchronous API returns a `std::future<TranslationResult>` [include/ctranslate2/translator.h:30-34](), allowing users to overlap input processing with model execution.

For details, see [Batch Processing and Asynchronous Execution](#9.2).

Sources: [src/translator.cc:15-73](), [include/ctranslate2/translator.h:26-34](), [include/ctranslate2/replica_pool.h]()

## Tensor Parallelism

Tensor parallelism distributes model weights across multiple GPUs using NCCL, enabling inference on models that exceed single-GPU memory capacity.

### Model Loading and Communication

When `device_index` contains multiple values, the model loader creates multiple replicas and initializes a `NCCLComm` [src/ops/nccl_ops.cc](). Weights are sharded across devices, typically splitting attention projections and FFN layers along their inner or outer dimensions.

**Tensor Parallel Execution Flow:**

```mermaid
sequenceDiagram
    participant B as "Input Batch"
    participant G0 as "GPU 0 (Rank 0)"
    participant G1 as "GPU 1 (Rank 1)"
    participant N as "NCCL AllReduce"
    
    B->>G0: Forward Shard 0
    B->>G1: Forward Shard 1
    G0->>N: partial_result_0
    G1->>N: partial_result_1
    N->>G0: combined_result
    N->>G1: combined_result
```

For details, see [Tensor Parallelism](#9.3).

Sources: [src/ops/nccl_ops.cc](), [include/ctranslate2/models/model.h](), [src/cuda/allocator.cc:125-137]()

## Performance Benchmarking and Profiling

CTranslate2 provides specialized tools and environment variables for tuning system performance across different hardware backends.

### Hardware Optimization

Performance can be tuned using environment variables:
- `CT2_CUDA_ALLOCATOR`: Selects between `cuda_malloc_async` and `cub_caching` [docs/environment_variables.md:16-22]().
- `CT2_FORCE_CPU_ISA`: Forces a specific instruction set (e.g., `AVX512`) [docs/environment_variables.md:54-62]().
- `CT2_PACKED_GEMM`: Enables weight pre-packing for Intel MKL [docs/environment_variables.md:67-70]().

### CPU and GPU Recommendations

For CPU, `int8` quantization and AVX512 are recommended [docs/performance.md:7-8](). For GPU, utilizing Tensor Cores (Compute Capability >= 7.0) and larger batch sizes is critical for throughput [docs/performance.md:15-17]().

For details, see [Performance Benchmarking and Profiling](#9.4).

Sources: [docs/performance.md:1-36](), [docs/environment_variables.md:1-90](), [src/cuda/allocator.cc:144-169]()

---

# Page: Decoding Strategies

# Decoding Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/decoding.md](docs/decoding.md)
- [docs/environment_variables.md](docs/environment_variables.md)
- [docs/performance.md](docs/performance.md)
- [include/ctranslate2/decoding.h](include/ctranslate2/decoding.h)
- [include/ctranslate2/decoding_utils.h](include/ctranslate2/decoding_utils.h)
- [include/ctranslate2/ops/multinomial.h](include/ctranslate2/ops/multinomial.h)
- [include/ctranslate2/translator.h](include/ctranslate2/translator.h)
- [src/cuda/allocator.cc](src/cuda/allocator.cc)
- [src/decoding.cc](src/decoding.cc)
- [src/ops/mean_gpu.cu](src/ops/mean_gpu.cu)
- [src/ops/multinomial.cc](src/ops/multinomial.cc)
- [src/ops/multinomial_cpu.cc](src/ops/multinomial_cpu.cc)
- [src/ops/multinomial_gpu.cu](src/ops/multinomial_gpu.cu)
- [src/sampling.cc](src/sampling.cc)
- [src/translator.cc](src/translator.cc)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/translator_test.cc](tests/translator_test.cc)

</details>



## Purpose and Scope

This document describes the decoding strategies used to generate token sequences from language models in CTranslate2. It covers the core search algorithms (beam search and greedy search), sampling methods, score adjustments (length penalties, coverage penalties), prefix handling mechanisms, and logits processing. These components work together to control how models generate text during translation, text generation, and other sequence-to-sequence tasks.

For information about batch processing and asynchronous execution of decoding operations, see [Batch Processing and Asynchronous Execution](#9.2). For details on how the Translator and Generator classes use these strategies, see [Translator](#2.1) and [Generator](#2.2).

---

## Overview

Decoding in CTranslate2 is the process of generating output token sequences from a trained model. The system supports two primary search strategies:

- **Greedy Search**: Selects the most probable token at each step (beam size = 1).
- **Beam Search**: Maintains multiple candidate hypotheses in parallel (beam size > 1).

Both strategies support various sampling methods, penalties, and constraints to control the generation process. The decoding pipeline processes model logits through a series of transformations before selecting the next tokens.

**Sources:** [include/ctranslate2/decoding.h:1-176](), [src/decoding.cc:1-1227]()

---

## Decoding Pipeline Architecture

The following diagram illustrates the complete decoding pipeline from model output to final hypotheses, mapping the natural language flow to code entities:

```mermaid
graph TB
    Decoder["layers::Decoder<br/>(model forward pass)"]
    State["layers::DecoderState<br/>(cached keys/values)"]
    Logits["StorageView logits<br/>[batch*beam, vocab_size]"]
    
    subgraph "Logits Processing Pipeline"
        DisableMin["apply_min_length()<br/>Disable end tokens"]
        Processors["LogitsProcessor chain<br/>RepetitionPenalty<br/>NoRepeatNgram<br/>SuppressTokens"]
        BiasedDec["BiasedDecoder::decode()<br/>(optional prefix biasing)"]
        LogSoftMax["ops::LogSoftMax<br/>Convert to log probs"]
    end
    
    subgraph "Sampling & Selection"
        AddBeamScores["Add previous beam scores"]
        Sampler["Sampler::operator()<br/>BestSampler / RandomSampler"]
        TopK["ops::TopK<br/>Select top candidates"]
        Unflatten["unflatten_ids()<br/>beam_id + word_id"]
    end
    
    subgraph "Hypothesis Management"
        CheckEOS["Check for EOS tokens"]
        UpdateBeams["Update active beams"]
        Finalize["finalize_hypothesis_score()<br/>Apply length/coverage penalties"]
        Results["std::vector<DecodingResult>"]
    end
    
    Decoder --> Logits
    State -.-> Decoder
    
    Logits --> DisableMin
    DisableMin --> Processors
    Processors --> BiasedDec
    BiasedDec --> LogSoftMax
    LogSoftMax --> AddBeamScores
    
    AddBeamScores --> Sampler
    Sampler --> TopK
    TopK --> Unflatten
    
    Unflatten --> CheckEOS
    CheckEOS --> UpdateBeams
    UpdateBeams --> Results
    CheckEOS --> Finalize
    Finalize --> Results
    
    UpdateBeams -.->|"Next step"| Decoder
```

**Sources:** [src/decoding.cc:424-720](), [src/decoding.cc:732-974](), [src/decoding.cc:263-323]()

---

## SearchStrategy Class Hierarchy

The decoding system uses a strategy pattern to support different search algorithms. The `SearchStrategy` base class provides the interface for both `BeamSearch` and `GreedySearch`.

```mermaid
classDiagram
    class SearchStrategy {
        <<interface>>
        +search(decoder, state, sampler, ...) std::vector~DecodingResult~
    }
    
    class BeamSearch {
        -dim_t _beam_size
        -float _length_penalty
        -float _coverage_penalty
        -float _prefix_bias_beta
        -size_t _max_candidates
        +BeamSearch(beam_size, length_penalty, coverage_penalty, prefix_bias_beta, patience)
        +search() std::vector~DecodingResult~
    }
    
    class GreedySearch {
        -float _length_penalty
        -float _coverage_penalty
        -function callback
        +GreedySearch(length_penalty, coverage_penalty, callback)
        +search() std::vector~DecodingResult~
    }
    
    class BiasedDecoder {
        -StorageView _spare_beam
        -float _prefix_bias_beta
        -vector prefix_ids
        +BiasedDecoder(prefix_bias_beta, prefix_ids)
        +decode(cur_batch_size, step, batch_offset, ...) void
    }
    
    SearchStrategy <|-- BeamSearch
    SearchStrategy <|-- GreedySearch
    BeamSearch ..> BiasedDecoder : uses for prefix biasing
```

The `SearchStrategy` interface at [include/ctranslate2/decoding.h:32-52]() defines the common signature. Both implementations share the same interface but differ in their execution:

| Strategy | Batch Expansion | Hypothesis Tracking | Memory Usage | Best For |
|----------|----------------|---------------------|--------------|----------|
| `GreedySearch` | None (batch_size) | 1 per batch item | Low | Fast inference, sampling |
| `BeamSearch` | batch_size × beam_size | beam_size per batch item | High | High-quality translations |

**Sources:** [include/ctranslate2/decoding.h:32-137](), [src/decoding.cc:411-422](), [src/decoding.cc:723-730]()

---

## Beam Search

### Algorithm Overview

Beam search maintains multiple hypotheses (beams) in parallel, selecting the top-k most probable sequences at each step. The implementation at [src/decoding.cc:424-720]() follows this process:

1.  **Initialization**: The `initialize_beam_scores` function at [src/decoding.cc:84-93]() sets the first beam score to 0 and others to -∞.
2.  **Expansion**: Batches are expanded to accommodate the beam size using `decoder.replicate_state` and `repeat_batch` at [src/decoding.cc:471-474]().
3.  **Logits Processing**: Logits are adjusted for length constraints, suppressed tokens, and repetition penalties at [src/decoding.cc:500-547]().
4.  **Scoring**: Previous beam scores are added to the current log probabilities using `primitives<D>::add_depth_broadcast` at [src/decoding.cc:549-556]().
5.  **Sampling**: The `Sampler` selects the top `beam_size * 2` candidates at [src/decoding.cc:562]().
6.  **State Management**: The `unflatten_ids` function at [src/decoding.cc:95-115]() extracts the original beam index, which is used to reorder the `DecoderState` via `gather_beam_flat` at [src/decoding.cc:15-19]().

**Sources:** [src/decoding.cc:411-720](), [include/ctranslate2/decoding.h:54-86](), [src/decoding.cc:15-19]()

---

## Greedy Search

Greedy search is a simplified decoding strategy that always selects the most probable token at each step.

### Multiple Hypotheses via Sampling

When `num_hypotheses > 1`, greedy search replicates each batch item `num_hypotheses` times at [src/decoding.cc:753-794](). This allows generating multiple diverse outputs using random sampling. After decoding, hypotheses are merged back into a single result per original batch item.

### Step-by-Step Callback

Greedy search supports an optional callback function `_callback` at [include/ctranslate2/decoding.h:135]() that receives `DecodingStepResult` after each token. This result includes the current step, batch ID, token ID, and optional logits or scores [include/ctranslate2/decoding.h:21-29](). The callback is invoked at [src/decoding.cc:925-939]() and can stop decoding by returning `true`.

**Sources:** [include/ctranslate2/decoding.h:21-29](), [src/decoding.cc:732-974]()

---

## Sampling Methods

The `Sampler` interface at [include/ctranslate2/sampling.h]() provides selection strategies. The factory function `make_sampler()` at [src/decoding.cc:1066-1074]() determines the implementation.

### Random Sampling

The `RandomSampler` supports:
- **Top-K**: Samples from the top-k most probable tokens.
- **Top-P (Nucleus)**: Samples from tokens with cumulative probability ≤ p using `ops::TopPMask` at [include/ctranslate2/ops/topp_mask.h]().
- **Temperature**: Scales logits using `logits / temperature` to adjust distribution sharpness.

For GPU execution, the `Multinomial` operation at [src/ops/multinomial_gpu.cu:33-71]() uses a CUDA kernel to sample efficiently.

**Sources:** [src/decoding.cc:1066-1074](), [include/ctranslate2/sampling.h:1-50](), [src/ops/multinomial_gpu.cu:1-95]()

---

## Length and Coverage Penalties

### Length Penalty

Length penalty adjusts the final score to avoid bias against longer sequences. The formula at [src/decoding.cc:189-194]() is:
`final_score = score / length^length_penalty`.

### Coverage Penalty

Coverage penalty at [src/decoding.cc:176-187]() penalizes models that ignore parts of the source text. It uses the attention distribution to ensure each source token receives sufficient focus. It is subtracted from the hypothesis score at [src/decoding.cc:199]().

**Sources:** [src/decoding.cc:176-203]()

---

## Prefix Handling and Biasing

### Hard Prefix Constraint

When a `target_prefix` is provided, `update_sample_with_prefix` at [src/decoding.cc:21-67]() forces the decoder to output the prefix tokens. During these steps, only the first beam is allowed to have a non-zero score [src/decoding.cc:47]().

### Biased Decoding

The `BiasedDecoder` at [src/decoding.cc:256-323]() implements soft biasing. It redistributes probability mass toward the prefix tokens using the `prefix_bias_beta` parameter. The logic at [src/decoding.cc:302-318]() modifies the log probabilities before the selection step.

**Sources:** [src/decoding.cc:21-67](), [src/decoding.cc:256-323](), [include/ctranslate2/decoding.h:88-104]()

---

## Logits Processors

Logits processors are chained to modify the output distribution. The processing chain is built at [src/decoding.cc:1090-1120]().

| Processor | Code Entity | Description |
|-----------|-------------|-------------|
| **Repetition Penalty** | `RepetitionPenalty` | Penalizes already-generated tokens [include/ctranslate2/decoding_utils.h:170](). |
| **N-gram Blocking** | `NoRepeatNgram` | Blocks repeating n-grams of size `no_repeat_ngram_size` [include/ctranslate2/decoding_utils.h:203](). |
| **Token Suppression** | `SuppressTokens` | Masks specific token IDs as -∞ [include/ctranslate2/decoding_utils.h:245](). |

The `DisableTokens` helper at [include/ctranslate2/decoding_utils.h:53-78]() is used by these processors to efficiently mask the `StorageView` logits.

**Sources:** [include/ctranslate2/decoding_utils.h:53-359](), [src/decoding.cc:1090-1120]()

---

# Page: Batch Processing and Asynchronous Execution

# Batch Processing and Asynchronous Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/_static/custom.css](docs/_static/custom.css)
- [docs/_static/favicon.png](docs/_static/favicon.png)
- [docs/conf.py](docs/conf.py)
- [docs/decoding.md](docs/decoding.md)
- [docs/environment_variables.md](docs/environment_variables.md)
- [docs/guides/fairseq.md](docs/guides/fairseq.md)
- [docs/parallel.md](docs/parallel.md)
- [docs/performance.md](docs/performance.md)
- [include/ctranslate2/batch_reader.h](include/ctranslate2/batch_reader.h)
- [include/ctranslate2/devices.h](include/ctranslate2/devices.h)
- [include/ctranslate2/models/language_model.h](include/ctranslate2/models/language_model.h)
- [include/ctranslate2/replica_pool.h](include/ctranslate2/replica_pool.h)
- [include/ctranslate2/thread_pool.h](include/ctranslate2/thread_pool.h)
- [python/ctranslate2/extensions.py](python/ctranslate2/extensions.py)
- [python/tests/test_misc.py](python/tests/test_misc.py)
- [src/batch_reader.cc](src/batch_reader.cc)
- [src/cuda/allocator.cc](src/cuda/allocator.cc)
- [src/cuda/nccl_stub.cc](src/cuda/nccl_stub.cc)
- [src/cuda/random.cu](src/cuda/random.cu)
- [src/cuda/random.h](src/cuda/random.h)
- [src/devices.cc](src/devices.cc)
- [src/thread_pool.cc](src/thread_pool.cc)
- [tests/batching_test.cc](tests/batching_test.cc)

</details>



This page documents the batch management, dynamic batching, and threading models in CTranslate2. It explains how the engine handles concurrent inference requests, optimizes throughput via length-based sorting, and provides both synchronous and asynchronous APIs for high-performance execution.

## Core Batch Concepts

CTranslate2 defines fundamental structures for handling batches of examples during inference, allowing for control over whether batch limits apply to the number of sentences or the total number of tokens.

```mermaid
classDiagram
    class BatchType {
        <<enumeration>>
        Examples
        Tokens
    }
    
    class Example {
        +vector~vector~string~~ streams
        +size_t num_streams()
        +bool empty()
        +size_t length(size_t index)
    }
    
    class Batch {
        +vector~Example~ examples
        +vector~size_t~ example_index
        +size_t num_examples()
        +bool empty()
        +vector~vector~string~~ get_stream(size_t index)
    }
    
    class BatchReader {
        <<abstract>>
        +vector~Example~ get_next(size_t max_batch_size, BatchType batch_type)
        +Example get_next_example()
        +size_t num_examples()
    }
    
    BatchReader --> Example : produces
    Example --> Batch : grouped into
    BatchType --> BatchReader : configures
```

Sources: [include/ctranslate2/batch_reader.h:12-142](), [src/batch_reader.cc:10-16]()

### BatchType and Example Structure
CTranslate2 supports two `BatchType` variants:
- **Examples**: The batch size refers to the number of individual sequences [include/ctranslate2/batch_reader.h:13]().
- **Tokens**: The batch size refers to the total number of tokens across all sequences in the batch [include/ctranslate2/batch_reader.h:14]().

An `Example` encapsulates multiple "streams" of tokens. For sequence-to-sequence models, `streams[0]` is typically the source tokens and `streams[1]` is the target prefix [include/ctranslate2/batch_reader.h:21-34]().

## ReplicaPool and Threading Model

The `ReplicaPool` is the central class for managing parallel inference. It maintains a set of model replicas, each running in its own thread, allowing for concurrent execution across multiple CPU cores or GPUs.

```mermaid
graph TD
    subgraph "ReplicaPool Space"
        RP["ReplicaPool&lt;Replica&gt;"]
        TP["ThreadPool"]
        RW1["ReplicaWorker 1"]
        RW2["ReplicaWorker N"]
    end

    subgraph "Execution Entities"
        M1["Model Replica 1 (Device Index 0)"]
        M2["Model Replica N (Device Index N)"]
    end

    RP --> TP
    TP --> RW1
    TP --> RW2
    RW1 --> M1
    RW2 --> M2

    RP -- "post_batch()" --> TP
    RW1 -- "get_thread_replica()" --> M1
```

Sources: [include/ctranslate2/replica_pool.h:24-154](), [docs/parallel.md:15-31]()

### Threading Configuration
- **Inter-threads**: Controlled by `inter_threads`, this defines the number of parallel replicas (workers) in the pool [docs/parallel.md:21-28](). Each worker runs in its own thread and handles one batch at a time.
- **Intra-threads**: Controlled by `intra_threads`, this defines the number of threads used by a single operation (e.g., a large GEMM) within a replica [docs/parallel.md:5-9]().
- **GPU Replicas**: When multiple `device_index` values are provided, the pool creates one replica per GPU. Replicas on the same device share model weights to save memory [docs/parallel.md:23-31]().

## Batch Optimization: Dynamic Batching and Rebatching

To maximize throughput, CTranslate2 performs "rebatching." When a large set of examples is submitted, the engine sorts them by length to minimize padding within GPU/CPU tensors.

```mermaid
sequenceDiagram
    participant User as "User/Python API"
    participant RP as "ReplicaPool::post_examples"
    participant RB as "rebatch_input()"
    participant Worker as "ReplicaWorker Thread"

    User->>RP: Submit 1000 examples (max_batch_size=32)
    RP->>RB: Request rebatching
    Note over RB: Sort by descending length
    Note over RB: Split into batches of ~32
    RB-->>RP: Return vector of optimized Batches
    loop For each Batch
        RP->>Worker: post_batch(func, promises)
    end
    Worker->>Worker: Execute Model Inference
```

Sources: [src/batch_reader.cc:175-220](), [include/ctranslate2/replica_pool.h:156-189]()

### Rebatching Logic
The `rebatch_input` function [src/batch_reader.cc:175]() implements:
1. **Length Sorting**: Sorts examples from longest to shortest. This ensures that sequences in the same batch have similar lengths, reducing the computational overhead of padding tokens [src/batch_reader.cc:189-199]().
2. **Padding Efficiency**: On CPU, sorting shorter sentences to the end of the batch is more efficient because decoding functions remove finished translations in-place [src/batch_reader.cc:191-193]().

## Synchronous vs. Asynchronous APIs

CTranslate2 provides multiple ways to submit work to the `ReplicaPool`.

### Synchronous Execution
Standard calls like `translator.translate_batch(tokens)` are synchronous. They block the calling thread (while releasing the Python GIL) until the result is ready [docs/parallel.md:40-42]().

### Asynchronous Execution
By setting `asynchronous=True`, the API returns a list of "AsyncResult" objects (futures). This allows the user to queue multiple batches without waiting for the first to finish, maximizing replica utilization [docs/parallel.md:92-101]().

- **Queue Management**: The pool has a `max_queued_batches` limit. If the internal queue is full, even asynchronous calls will block until space becomes available [include/ctranslate2/replica_pool.h:15](), [docs/parallel.md:103-105]().
- **Python Extensions**: The `extensions.py` module adds `*_iterable` methods (e.g., `translate_iterable`) which use a background thread to prefetch and batch data from an iterator while the model is busy [python/ctranslate2/extensions.py:30-77]().

## Hardware Optimization and Device Management

The engine uses `ScopedDeviceSetter` to ensure that worker threads are executing on the correct hardware device (GPU index) before running operations.

| Component | Role | File Reference |
|-----------|------|----------------|
| `ScopedDeviceSetter` | RAII guard that switches the active CUDA device for the current thread and restores it on destruction. | [include/ctranslate2/devices.h:32-53]() |
| `synchronize_device` | Blocks the host until all operations on the specified device are complete. | [src/devices.cc:101-111]() |
| `get_allocator` | Returns a device-specific memory allocator (e.g., `CudaAsyncAllocator` or `CubCachingAllocator`). | [src/cuda/allocator.cc:173-186]() |

Sources: [src/devices.cc:91-111](), [docs/environment_variables.md:16-22]()

## Performance Optimization Summary

1. **Batching**: Prefer `BatchType::Tokens` for consistent memory usage across varying sequence lengths [docs/performance.md:24]().
2. **Threading**: Ensure `inter_threads * intra_threads` does not exceed physical CPU cores [docs/performance.md:10]().
3. **Streaming**: For large datasets, use `translate_iterable` to enable asynchronous batch prefetching and prevent memory bloat [python/ctranslate2/extensions.py:40-48](), [docs/performance.md:9]().
4. **GPU Utilization**: Use larger `max_batch_size` to fully saturate Tensor Cores [docs/performance.md:15-16]().

Sources: [docs/performance.md:1-36](), [python/ctranslate2/extensions.py:130-147]()

---

# Page: Tensor Parallelism

# Tensor Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/_static/custom.css](docs/_static/custom.css)
- [docs/_static/favicon.png](docs/_static/favicon.png)
- [docs/guides/fairseq.md](docs/guides/fairseq.md)
- [docs/parallel.md](docs/parallel.md)
- [include/ctranslate2/devices.h](include/ctranslate2/devices.h)
- [include/ctranslate2/models/model.h](include/ctranslate2/models/model.h)
- [include/ctranslate2/models/transformer.h](include/ctranslate2/models/transformer.h)
- [include/ctranslate2/replica_pool.h](include/ctranslate2/replica_pool.h)
- [src/cuda/nccl_stub.cc](src/cuda/nccl_stub.cc)
- [src/cuda/random.cu](src/cuda/random.cu)
- [src/cuda/random.h](src/cuda/random.h)
- [src/devices.cc](src/devices.cc)
- [src/models/model.cc](src/models/model.cc)
- [src/models/transformer.cc](src/models/transformer.cc)
- [tools/benchmark/README.md](tools/benchmark/README.md)
- [tools/benchmark/benchmark.py](tools/benchmark/benchmark.py)
- [tools/benchmark/opennmt_ende_wmt14/ctranslate2/translate](tools/benchmark/opennmt_ende_wmt14/ctranslate2/translate)
- [tools/benchmark/opennmt_ende_wmt14/opennmt_py/convertv2_v3.py](tools/benchmark/opennmt_ende_wmt14/opennmt_py/convertv2_v3.py)
- [tools/benchmark/opennmt_ende_wmt14/opennmt_py/translate](tools/benchmark/opennmt_ende_wmt14/opennmt_py/translate)
- [tools/benchmark/opennmt_ende_wmt14/opennmt_tf/translate](tools/benchmark/opennmt_ende_wmt14/opennmt_tf/translate)
- [tools/benchmark/opus_mt_ende/ctranslate2/translate](tools/benchmark/opus_mt_ende/ctranslate2/translate)
- [tools/benchmark/requirements.txt](tools/benchmark/requirements.txt)

</details>



This page documents the technical implementation of tensor parallelism in CTranslate2, a technique for distributing large Transformer models across multiple GPUs. Tensor parallelism enables the inference of models that exceed the memory capacity of a single GPU by splitting weight tensors and computation across devices.

## Overview

Tensor parallelism in CTranslate2 allows a single model instance to be partitioned across multiple GPUs. Unlike data parallelism (where each GPU holds a full model copy and processes different batches), tensor parallelism splits individual layers (such as linear projections in attention and FFNs) so that each GPU computes a partial result.

```mermaid
graph TD
    subgraph "Process Coordination Space"
        MPI["MPI (Message Passing Interface)"]
        RANK0["Rank 0 (Master)"]
        RANKN["Rank N (Worker)"]
    end

    subgraph "Code Entity Space"
        MS["ScopedMPISetter"]
        ML["ModelLoader"]
        M["Model Class"]
    end

    MPI --> MS
    RANK0 --> ML
    RANKN --> ML
    ML -->|tensor_parallel=true| M
    MS -->|getNcclComm| M
```

Sources: [include/ctranslate2/models/model.h:37-43](), [include/ctranslate2/devices.h:59-80](), [docs/parallel.md:44-50]()

## Implementation Details

### MPI and NCCL Integration
CTranslate2 utilizes **MPI** for process orchestration and **NCCL** (NVIDIA Collective Communication Library) for high-speed inter-GPU communication. The `ScopedMPISetter` class handles the lifecycle of these environments.

*   **Initialization**: `ScopedMPISetter` initializes MPI, determines the global rank (`my_rank`), total ranks (`n_ranks`), and local rank (`local_rank`) relative to the node [src/devices.cc:141-162]().
*   **Communication**: It establishes a unique NCCL ID on the master rank (rank 0) and broadcasts it to all workers via `MPI_Bcast` to initialize the `ncclComm_t` communicator [src/devices.cc:188-203]().
*   **Finalization**: The `finalize()` method ensures NCCL communicators are destroyed and MPI is shut down correctly [src/devices.cc:206-217]().

### Variable Splitting Strategies
When `tensor_parallel` is enabled during model loading, CTranslate2 identifies and splits specific weight tensors. The `Model` class and its Transformer-specific derivatives manage this logic.

| Component | Splitting Strategy | Code Reference |
| :--- | :--- | :--- |
| **Linear Weights** | Partitioned along the output dimension (Column Parallel) or input dimension (Row Parallel). | [src/models/transformer.cc:44-47]() |
| **Attention Heads** | Heads are distributed across the available GPUs. | [src/models/transformer.cc:36-38]() |
| **Embeddings** | Usually kept intact or partitioned depending on vocabulary size. | [src/models/transformer.cc:46-47]() |

### Data Flow and Synchronization
The inference flow follows the Megatron-LM style approach where communication occurs at the boundaries of parallelized blocks.

```mermaid
sequenceDiagram
    participant R0 as Rank 0 (GPU 0)
    participant RN as Rank N (GPU N)
    
    Note over R0, RN: Layer Input (Identical on all ranks)
    
    R0->>R0: Compute Partial Output (W_part1)
    RN->>RN: Compute Partial Output (W_partN)
    
    Note over R0, RN: Collective Communication (NCCL)
    
    R0-->>RN: ncclAllReduce / AllGather
    RN-->>R0: ncclAllReduce / AllGather
    
    Note over R0, RN: Synchronized Layer Output
```

Sources: [src/cuda/nccl_stub.cc:78-92](), [include/ctranslate2/devices.h:68-70]()

## Configuration and API

### Loading a Parallel Model
Tensor parallelism is activated by passing `tensor_parallel=True` to the `Translator` or `Generator` constructors.

```python
# Python API example
translator = ctranslate2.Translator(
    model_path, 
    device="cuda", 
    tensor_parallel=True
)
```

In the C++ core, this flag is passed to `Model::load` [include/ctranslate2/models/model.h:37-43]().

### Execution Environment
Running a model in tensor parallel mode requires launching the application via `mpirun`.

1.  **Environment Variables**: `OMP_NUM_THREADS` should be set to control intra-op parallelism within each rank [docs/parallel.md:97-98]().
2.  **MPI Launch**:
    ```bash
    mpirun -np <num_gpus> python3 script.py
    ```
3.  **Rank Filtering**: Use `ctranslate2.MpiInfo.getCurRank()` to ensure only the master process performs I/O or printing [docs/parallel.md:75-78]().

Sources: [docs/parallel.md:61-63](), [src/devices.cc:223-225]()

## Key Classes and Functions

### `ScopedMPISetter`
Defined in `include/ctranslate2/devices.h` [59-80](), this class manages the MPI/NCCL context.
*   `getNcclComm()`: Returns the thread-local NCCL communicator for the current rank [src/devices.cc:188-203]().
*   `getCurRank()` / `getNRanks()`: Provides process positioning within the parallel group [src/devices.cc:219-226]().

### `Model` and `TransformerModel`
*   `Model::load()`: Entry point that triggers parallel loading logic if `tensor_parallel` is true [src/models/model.cc:172-176]().
*   `is_linear_weight()`: Helper in `TransformerModel` used to identify candidates for quantization and splitting [src/models/transformer.cc:44-47]().
*   `register_variable()`: Handles the mapping of split variables during initialization [src/models/transformer.cc:55-59]().

### `ReplicaPool`
The `ReplicaPool` supports tensor parallelism by ensuring that each "replica" in the pool understands it is part of a distributed group rather than a standalone instance [include/ctranslate2/replica_pool.h:37-43]().

## Supported Architectures
Tensor parallelism is primarily implemented for Transformer-based models, including:
*   `TransformerModel` (Encoder-Decoder) [src/models/transformer.cc:36-90]()
*   `TransformerDecoderModel` (GPT-style Language Models) [src/models/transformer.cc:97-128]()
*   `TransformerEncoderModel` (BERT-style Models) [src/models/transformer.cc:130-150]()

Sources: [include/ctranslate2/models/transformer.h:11-50](), [docs/parallel.md:44-50]()

---

# Page: Performance Benchmarking and Profiling

# Performance Benchmarking and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/decoding.md](docs/decoding.md)
- [docs/environment_variables.md](docs/environment_variables.md)
- [docs/performance.md](docs/performance.md)
- [docs/requirements.txt](docs/requirements.txt)
- [include/ctranslate2/profiler.h](include/ctranslate2/profiler.h)
- [src/cpu/parallel.cc](src/cpu/parallel.cc)
- [src/cpu/parallel.h](src/cpu/parallel.h)
- [src/cuda/allocator.cc](src/cuda/allocator.cc)
- [src/device_dispatch.h](src/device_dispatch.h)
- [src/profiler.cc](src/profiler.cc)
- [tests/benchmark_ops.cc](tests/benchmark_ops.cc)
- [third_party/BS_thread_pool.hpp](third_party/BS_thread_pool.hpp)
- [tools/benchmark/README.md](tools/benchmark/README.md)
- [tools/benchmark/benchmark.py](tools/benchmark/benchmark.py)
- [tools/benchmark/benchmark_all.py](tools/benchmark/benchmark_all.py)
- [tools/benchmark/opennmt_ende_wmt14/ctranslate2/Dockerfile](tools/benchmark/opennmt_ende_wmt14/ctranslate2/Dockerfile)
- [tools/benchmark/opennmt_ende_wmt14/ctranslate2/translate](tools/benchmark/opennmt_ende_wmt14/ctranslate2/translate)
- [tools/benchmark/opennmt_ende_wmt14/fastertransformer/Dockerfile](tools/benchmark/opennmt_ende_wmt14/fastertransformer/Dockerfile)
- [tools/benchmark/opennmt_ende_wmt14/opennmt_py/Dockerfile](tools/benchmark/opennmt_ende_wmt14/opennmt_py/Dockerfile)
- [tools/benchmark/opennmt_ende_wmt14/opennmt_py/convertv2_v3.py](tools/benchmark/opennmt_ende_wmt14/opennmt_py/convertv2_v3.py)
- [tools/benchmark/opennmt_ende_wmt14/opennmt_py/translate](tools/benchmark/opennmt_ende_wmt14/opennmt_py/translate)
- [tools/benchmark/opennmt_ende_wmt14/opennmt_tf/Dockerfile](tools/benchmark/opennmt_ende_wmt14/opennmt_tf/Dockerfile)
- [tools/benchmark/opennmt_ende_wmt14/opennmt_tf/translate](tools/benchmark/opennmt_ende_wmt14/opennmt_tf/translate)
- [tools/benchmark/opus_mt_ende/ctranslate2/Dockerfile](tools/benchmark/opus_mt_ende/ctranslate2/Dockerfile)
- [tools/benchmark/opus_mt_ende/ctranslate2/translate](tools/benchmark/opus_mt_ende/ctranslate2/translate)
- [tools/benchmark/opus_mt_ende/marian/Dockerfile](tools/benchmark/opus_mt_ende/marian/Dockerfile)
- [tools/benchmark/opus_mt_ende/transformers/Dockerfile](tools/benchmark/opus_mt_ende/transformers/Dockerfile)
- [tools/benchmark/opus_mt_ende/transformers/translate](tools/benchmark/opus_mt_ende/transformers/translate)
- [tools/benchmark/requirements.txt](tools/benchmark/requirements.txt)

</details>



CTranslate2 provides a suite of tools and internal subsystems to measure, analyze, and optimize the performance of Transformer models across different hardware backends. This includes automated benchmarking scripts, C++ operator benchmarks, and a built-in profiler for fine-grained execution analysis.

## Benchmark Tools

The codebase includes high-level Python tools for end-to-end model benchmarking and low-level C++ tools for individual operation performance.

### End-to-End Benchmarking (`tools/benchmark`)
The `tools/benchmark` directory contains a framework for comparing CTranslate2 against other inference engines (e.g., FasterTransformer, Marian, OpenNMT-py/tf) using Docker containers to ensure isolated and reproducible environments [tools/benchmark/benchmark.py:10-132]().

*   **Data Flow**: The benchmark script tokenizes input, monitors resource usage during translation, and calculates BLEU scores for quality verification [tools/benchmark/benchmark.py:135-172]().
*   **Metrics**: It tracks total time, translation time, token throughput, maximum CPU/GPU memory, and BLEU score [tools/benchmark/benchmark.py:174-188]().
*   **Docker Integration**: Benchmarks are defined via Dockerfiles that package the model, the inference engine, and the translation scripts [tools/benchmark/opus_mt_ende/ctranslate2/Dockerfile:1-36]().

### Operator Benchmarking (`tests/benchmark_ops.cc`)
For low-level optimization, the `benchmark_ops` tool measures the latency of specific C++ operations (Ops) on CPU and GPU.

| Op Name | Description | Source |
| :--- | :--- | :--- |
| `gemm` | General Matrix Multiplication (FP32, INT16, INT8) | [tests/benchmark_ops.cc:86-93]() |
| `layer_norm` | Layer Normalization performance | [tests/benchmark_ops.cc:35-46]() |
| `softmax` | Standard and masked SoftMax kernels | [tests/benchmark_ops.cc:48-72]() |
| `quantize` | Floating point to integer quantization | [tests/benchmark_ops.cc:95-101]() |
| `topk` | Top-K selection for decoding | [tests/benchmark_ops.cc:74-84]() |

**Usage**: `benchmark_ops <op> <device> [dtype]` (e.g., `benchmark_ops gemm cuda int8`) [tests/benchmark_ops.cc:132-171]().

## Profiler Subsystem

CTranslate2 includes a built-in profiler that provides a breakdown of time spent in different parts of the model execution.

### Implementation and Usage
The profiler must be enabled at compile time using the CMake flag `-DENABLE_PROFILING=ON` [src/profiler.cc:10-11]().

1.  **Initialization**: Call `ctranslate2::init_profiling(device, num_threads)` to start the global timer and setup data structures [src/profiler.cc:131-133]().
2.  **Instrumentation**: Use the `PROFILE(NAME)` macro or `PROFILE_FUN` to wrap code blocks. This creates a `ScopeProfiler` object [include/ctranslate2/profiler.h:11-30]().
3.  **Data Collection**: `ScopeProfiler` records start time in the constructor and adds the elapsed time to the global `Profiler` instance in the destructor [src/profiler.cc:146-165]().
4.  **Reporting**: `ctranslate2::dump_profiling(std::ostream&)` prints a table showing time in scope, time including callees, and percentage of total time [src/profiler.cc:81-124]().

### Profiler Data Flow
The profiler handles multi-threaded execution by using `thread_local` pointers to track the active scope parent, allowing it to subtract child execution time from the parent's "exclusive" time [src/profiler.cc:68-79, 144]().

**Profiler Entity Relationship**
```mermaid
graph TD
    subgraph "Code Instrumentation"
        A["PROFILE(name)"] --> B["ScopeProfiler Instance"]
    end

    subgraph "Internal State"
        B -- "Constructor" --> C["synchronize_stream()"]
        B -- "Destructor" --> D["Profiler::add_scope_time()"]
        E["Profiler (Global)"] -- "holds" --> F["std::unordered_map&lt;string, ScopeProfile&gt;"]
    end

    subgraph "Output"
        G["dump_profiling()"] -- "sorts & formats" --> H["Stdout/Stream"]
    end

    D -- "Updates" --> F
    F -- "Source for" --> G
```
Sources: [include/ctranslate2/profiler.h:1-36](), [src/profiler.cc:1-168]()

## Tuning and Environment Variables

Performance can be tuned via environment variables that control memory allocation, CPU instruction sets, and backend-specific optimizations.

### GPU Optimization
*   **`CT2_CUDA_ALLOCATOR`**: Selects between `cuda_malloc_async` (default for CUDA 11.2+) or `cub_caching` [docs/environment_variables.md:16-22]().
*   **`CT2_CUDA_CACHING_ALLOCATOR_CONFIG`**: Configures `cub::CachingDeviceAllocator` parameters: `bin_growth`, `min_bin`, `max_bin`, `max_cached_bytes` [src/cuda/allocator.cc:36-58]().
*   **`CT2_CUDA_TRUE_FP16_GEMM`**: Enables/disables pure FP16 accumulation in kernels [docs/environment_variables.md:31-36]().

### CPU Optimization
*   **`CT2_FORCE_CPU_ISA`**: Overrides automatic detection to force `AVX`, `AVX2`, or `AVX512` [docs/environment_variables.md:54-62]().
*   **`CT2_PACKED_GEMM`**: Controls the Intel MKL Packed GEMM API, which pre-packs weights at load time to speed up inference [docs/environment_variables.md:67-70]().
*   **Thread Management**: Use `inter_threads` for parallel request processing and `intra_threads` for parallelizing a single request [docs/performance.md:9-10]().

**Hardware Dispatch Mapping**
```mermaid
graph LR
    subgraph "Hardware Interface"
        A["Environment Variables"] --> B["Device Dispatcher"]
    end

    subgraph "CPU Backends"
        B -- "CT2_USE_MKL" --> C["Intel MKL"]
        B -- "CT2_FORCE_CPU_ISA" --> D["ISA Selection (AVX512/AVX2)"]
    end

    subgraph "GPU Backends"
        B -- "CT2_CUDA_ALLOCATOR" --> E["CudaAsyncAllocator"]
        B -- "CT2_CUDA_ALLOCATOR" --> F["CubCachingAllocator"]
    end
```
Sources: [docs/environment_variables.md:1-90](), [src/cuda/allocator.cc:144-185](), [src/cpu/parallel.h:39-86]()

## Reproducing Benchmark Numbers

To reproduce the benchmark numbers found in the project README:

1.  **Environment**: Use the provided Dockerfiles in `tools/benchmark` to ensure the same library versions (MKL, CUDA, cuDNN) [tools/benchmark/README.md]().
2.  **Model Conversion**: Models must be converted using the appropriate `ct2-*-converter` with quantization flags (e.g., `--quantization int8`) [tools/benchmark/opennmt_ende_wmt14/ctranslate2/Dockerfile:16]().
3.  **Execution**: Run `benchmark_all.py` which iterates through the defined configurations [tools/benchmark/benchmark_all.py]().
4.  **Settings**:
    *   Set `beam_size=1` for maximum throughput [docs/performance.md:21]().
    *   Disable `return_scores` when using `beam_size=1` to skip the final SoftMax [docs/performance.md:22]().
    *   Use `batch_type="tokens"` for consistent hardware utilization [docs/performance.md:24]().

Sources: [docs/performance.md:1-36](), [tools/benchmark/benchmark.py:190-240]()

---

# Page: Glossary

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